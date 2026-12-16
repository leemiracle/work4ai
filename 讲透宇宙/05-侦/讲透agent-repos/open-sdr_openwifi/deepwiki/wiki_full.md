# Page: OpenWiFi Overview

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

# Page: Publications and Research

# Publications and Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/app_notes/csi-fuzzer-implementation.png](doc/app_notes/csi-fuzzer-implementation.png)
- [doc/app_notes/csi-fuzzer-principle.png](doc/app_notes/csi-fuzzer-principle.png)
- [doc/app_notes/csi-fuzzer-system-before-vs-now.png](doc/app_notes/csi-fuzzer-system-before-vs-now.png)
- [doc/cite-openwifi-vtc-paper.md](doc/cite-openwifi-vtc-paper.md)
- [doc/publications.md](doc/publications.md)

</details>



## Purpose and Scope

This page catalogs the academic publications, research projects, and scholarly work enabled by or related to the OpenWiFi platform. It serves as a comprehensive reference for:

- Researchers seeking to cite OpenWiFi in academic work
- Understanding the breadth of research applications
- Identifying specific research areas (TSN/RT-WiFi, CSI sensing, WiFi 6, 5G/6G convergence)
- Exploring master's theses and dissertations using OpenWiFi
- Tracking the academic impact and evolution of the platform

For technical details about specific capabilities mentioned in these publications, see:
- CSI extraction implementation: [5.2](#5.2)
- TSN and real-time features: [6.2](#6.2)
- WiFi 6 OFDMA: [6.3](#6.3)
- Side channel infrastructure: [5](#5)

**Sources:** [doc/publications.md:1-114]()

---

## How to Cite OpenWiFi

### Primary Citation: VTC2020 Paper

For general references to OpenWiFi, cite the foundational VTC2020 paper:

```bibtex
@inproceedings{jiao2020openwifi,
  title={openwifi: a free and open-source IEEE802. 11 SDR implementation on SoC},
  author={Jiao, Xianjun and Liu, Wei and Mehari, Michael and Aslam, Muhammad and Moerman, Ingrid},
  booktitle={2020 IEEE 91st Vehicular Technology Conference (VTC2020-Spring)},
  pages={1--2},
  year={2020},
  organization={IEEE}
}
```

**Paper:** *Xianjun Jiao, et al. openwifi: a free and open-source IEEE802.11 SDR implementation on SoC. VTC2020 spring Antwerp*

PDF: https://www.orca-project.eu/wp-content/uploads/sites/4/2020/03/openwifi-vtc-antwerp-PID1249076.pdf

### Citing the GitHub Repository

For implementation-specific references, cite the GitHub code repository directly with appropriate version/commit information.

**Sources:** [doc/publications.md:7-9](), [doc/cite-openwifi-vtc-paper.md:1-11]()

---

## Research Areas Overview

OpenWiFi has enabled research across four primary domains, each leveraging different aspects of the platform's open architecture.

```mermaid
graph TB
    OpenWiFi["OpenWiFi Platform<br/>Open IEEE 802.11 SDR<br/>github.com/open-sdr/openwifi"]
    
    subgraph "Research Categories"
        Features["Feature Functionality<br/>& System Research<br/>• Protocol implementation<br/>• MIMO (2x2)<br/>• WiFi 6 OFDMA<br/>• System architecture"]
        
        TSN["TSN & Real-Time<br/>Research<br/>• Time synchronization (μs)<br/>• RT-WiFi<br/>• Coordinated Spatial Reuse<br/>• Industrial applications"]
        
        CSI["CSI Sensing &<br/>Security Research<br/>• CSI extraction<br/>• PHY fuzzing<br/>• Location privacy<br/>• Vital sign sensing"]
        
        Cellular["WiFi & Cellular<br/>Convergence<br/>• 5G/6G integration<br/>• O-RAN<br/>• Spectrum sharing<br/>• Private networks"]
    end
    
    subgraph "Platform Capabilities"
        HW["FPGA Hardware<br/>xpu.ko, tx_intf.ko<br/>rx_intf.ko<br/>openofdm_tx/rx.ko"]
        
        Driver["Linux Driver<br/>sdr.ko<br/>mac80211 integration"]
        
        SideCh["Side Channel<br/>side_ch.ko<br/>IQ/CSI capture<br/>UDP streaming"]
        
        Tools["User Tools<br/>sdrctl<br/>side_ch_ctl<br/>Analysis scripts"]
    end
    
    OpenWiFi --> Features
    OpenWiFi --> TSN
    OpenWiFi --> CSI
    OpenWiFi --> Cellular
    
    Features --> HW
    Features --> Driver
    
    TSN --> HW
    TSN --> Driver
    
    CSI --> SideCh
    CSI --> HW
    
    Cellular --> Driver
    Cellular --> HW
    
    HW --> Tools
    Driver --> Tools
    SideCh --> Tools
```

**Sources:** [doc/publications.md:11-16](), [doc/publications.md:17-112]()

---

## Publication Statistics

As of 2025, OpenWiFi has been featured in:

| Category | Count | Key Focus Areas |
|----------|-------|----------------|
| **Feature Functionality & System** | 19 | Protocol implementation, MIMO, OFDMA, system architecture, HLS acceleration |
| **TSN & Real-Time** | 34 | Time synchronization, RT-WiFi, industrial TSN, deterministic networking |
| **CSI Sensing & Security** | 26 | CSI extraction, PHY fuzzing, location privacy, vital sign sensing |
| **WiFi & Cellular Convergence** | 3 | 5G/6G integration, O-RAN, spectrum sharing |
| **Master's Theses** | 6 | MIMO, Viterbi decoder, PHY fuzzing, CSI authorization |
| **PhD Dissertations** | 1 | Interference mitigation in SDR systems |
| **Total Publications** | **80+** | Spanning 2019-2025 |

**Geographic Distribution:** Publications from institutions in Belgium, Netherlands, China, USA, Finland, Italy, Denmark, Germany, Poland, Spain, and Indonesia.

**Funding Acknowledgment:** OpenWiFi was born in the ORCA project (EU's Horizon2020 programme under agreement number 732174).

**Sources:** [doc/publications.md:17-112](), [doc/publications.md:113-114]()

---

## Feature Functionality and System Research

This category covers publications focusing on the core system implementation, protocol features, and architectural innovations.

### Key Publications

| Year | Title | Authors | Venue | Key Contribution |
|------|-------|---------|-------|------------------|
| 2020 | openwifi: a free and open-source IEEE802.11 SDR implementation on SoC | Jiao et al. | VTC2020 Spring | **Foundation paper** - First open SDR on SoC |
| 2021 | Initial 802.11n 2×2 MIMO and diversity (CSD/Combining) | Den Haese | UGent Master's Thesis | MIMO implementation in [openwifi-hw]() |
| 2021 | Novel method for utilizing RF information from IEEE 802.11 frames in SDN | Zanna et al. | MethodsX | RF info extraction via [sdr.ko]() sysfs interface |
| 2022 | Achieving Self-Interference-Free Operation on SDR with Critical TDD Turnaround Time | Havinga et al. | WoWMoM | TX/RX switching optimization |
| 2022 | High-Throughput Open Source Viterbi Decoder | Xi & Zhang | KU Leuven Thesis | Optimized Viterbi in [openofdm_rx]() |
| 2022 | Technology recognition and traffic characterization for wireless technologies in ITS band | Girmay et al. | Vehicular Comm. | Using OpenWiFi for ITS band analysis |
| 2023 | **Accelerating FPGA-Based Wi-Fi Transceiver Design by HLS** | Havinga et al. | FCCM | HLS acceleration for [openofdm_tx/rx]() modules |
| 2023 | Intelligent Spectrum Sharing Between LTE and Wi-Fi using Muted MBSFN Subframes | Girmay et al. | WAMICON | Cross-technology coordination |
| 2023 | Improved TDD operation on SDR platforms towards future wireless standards | Havinga et al. | Computer Comm. | TDD timing improvements in [tx_intf.ko](), [rx_intf.ko]() |
| 2023 | **The Power of LLMs for Wireless Communication System Development** | Du et al. | arXiv | LLM-assisted FPGA development |
| 2024 | Novel hardware efficient design for IEEE 802.11ax compliant OFDMA transceiver | Aslam et al. | Journal | **WiFi 6 OFDMA** implementation in hardware |
| 2024 | FPGA Implementation of SFO for OFDM-based Network Enabled Li-Fi System | Adiono et al. | IEEE ISCAS | Sampling frequency offset correction |
| 2024 | Scalable Full-Stack Real-Time OFDM Baseband Processor for VLC Systems | Adiono et al. | IEEE Access | OFDM baseband adapted from OpenWiFi |
| 2024 | FPGA-based DECT-2020 New Radio Packet Detection | Fagerholm | Aalto Thesis | Packet detection using OpenWiFi techniques |
| 2024 | **LLM for Telecommunications: Survey** | Zhou et al. | IEEE Surveys | References OpenWiFi as LLM development case |
| 2024 | **Experimental Study Towards Efficient Interference Avoidance Using WiFi 6 OFDMA on SDR** | Havinga et al. | IEEE INFOCOM | Sub-20MHz OFDMA experiments |
| 2025 | WiFi 6 Cross-Technology Interference Detection and Mitigation by OFDMA | Havinga et al. | EuCNC & 6G Summit | CTI mitigation with OFDMA |
| 2025 | Target Wake Time in IEEE 802.11 WLANs: Survey | Venkateswaran et al. | Computer Comm. | TWT mechanisms survey |
| 2025 | **Experimental Study of WiFi Joint Transmission with Multiple Openwifi APs** | Chen et al. | IEEE WCNC | Multi-AP coordination |
| 2025 | **Coordinated Spatial Reuse Scheduling with ML in MAPC Networks** | Maksymilian et al. | arXiv | MAC learning for CSR |
| 2025 | DOA System Based on Eight-Channel Circular Array and WiFi | Yu et al. | IoTCIT Conference | Direction of arrival using [side_ch.ko]() |
| 2025 | **Fine-Grained Coordinated OFDMA with Fiber Backhaul (Best Paper)** | Havinga et al. | ACM WiNTECH | White Rabbit + OpenWiFi synchronization |
| 2025 | **Openwifi and sub-20 MHz Co-OFDMA** | Gaeremynck et al. | IEEE 802 WNG SC | Sub-carrier level OFDMA control |
| 2025 | Cross-Technology Interference awareness for multi-user OFDMA scheduling | Havinga et al. | Ad Hoc Networks | CTI-aware scheduling algorithms |
| 2025 | Law: Towards Consistent Low Latency in 802.11 Home Networks | Shen et al. | USENIX NSDI | Latency optimization using OpenWiFi |
| 2025 | **Flexible and Real-Time Interference Mitigation Techniques (PhD Dissertation)** | Havinga | UGent | Comprehensive SDR interference mitigation |

### Research Code Mapping

```mermaid
graph LR
    subgraph "Publications"
        MIMO["MIMO Research<br/>Den Haese 2021"]
        Viterbi["Viterbi Optimization<br/>Xi & Zhang 2022"]
        HLS["HLS Acceleration<br/>Havinga et al. 2023"]
        OFDMA["WiFi 6 OFDMA<br/>Aslam et al. 2024<br/>Havinga et al. 2024-2025"]
        TDD["TDD Improvements<br/>Havinga et al. 2022-2023"]
    end
    
    subgraph "FPGA Modules"
        XPU["xpu.ko<br/>MAC timing control<br/>CSMA/CA"]
        TxIntf["tx_intf.ko<br/>TX interface<br/>PHY header gen"]
        RxIntf["rx_intf.ko<br/>RX interface<br/>Timestamp capture"]
        OfdmTx["openofdm_tx.ko<br/>OFDM modulation<br/>Scrambling"]
        OfdmRx["openofdm_rx.ko<br/>OFDM demodulation<br/>Viterbi decoding"]
    end
    
    subgraph "Driver"
        SdrKo["sdr.ko<br/>ieee80211_ops<br/>TX/RX functions"]
    end
    
    MIMO --> OfdmTx
    MIMO --> OfdmRx
    MIMO --> SdrKo
    
    Viterbi --> OfdmRx
    
    HLS --> OfdmTx
    HLS --> OfdmRx
    
    OFDMA --> XPU
    OFDMA --> TxIntf
    OFDMA --> RxIntf
    OFDMA --> SdrKo
    
    TDD --> TxIntf
    TDD --> RxIntf
    TDD --> XPU
```

**Sources:** [doc/publications.md:17-43]()

---

## TSN and Real-Time Research

Time-Sensitive Networking (TSN) and Real-Time WiFi research represents the largest category, focusing on deterministic latency and microsecond-level time synchronization.

### Key Publications

| Year | Title | Authors | Venue | Key Contribution |
|------|-------|---------|-------|------------------|
| 2021 | **Enabling TSN over IEEE 802.11: Low-overhead Time Synchronization** | Haxhibeqiri et al. | ICIT | Foundation for WiFi TSN with μs sync |
| 2021 | Wireless TSN: When Every Microsecond Counts | Moerman et al. | Microwaves&RF | Industry overview of W-TSN |
| 2021 | High precision time synchronization on WiFi based multi-hop network | Aslam et al. | CNERT | Multi-hop synchronization |
| 2021 | Hardware Efficient Clock Synchronization across WiFi and Ethernet Using PTP | Aslam et al. | IEEE Trans. Ind. Inform. | PTP over WiFi implementation |
| 2021 | Bringing TSN to Wireless Professional Private Networks | Haxhibeqiri et al. | Wireless Personal Comm. | W-TSN for industrial networks |
| 2022 | **RT-WiFi on SDR: Design and Implementation** | Yun et al. | RTAS | **Real-time MAC** in [xpu.ko]() |
| 2022 | Beacon-Based Wireless TSN Association | Avila-Campos et al. | IEEE INFOCOM | Association procedures for W-TSN |
| 2022 | Impactless Beacon-Based Wireless TSN Association | Avila-Campos et al. | IEEE WFCS | Zero-impact association |
| 2022 | Safety-related Applications over Wireless TSN | Haxhibeqiri et al. | IEEE ETFA | Safety-critical W-TSN |
| 2022 | Removing the Wires in TSN | Avila-Campos et al. | FITCE Congress | Wireless TSN architecture |
| 2022 | Periodic Control Traffic Support in W-TSN | Avila-Campos et al. | NoF Conference | Periodic traffic scheduling |
| 2022 | Quality-Aware and Vertical-Tailored Management of W-TSN | Miranda et al. | IEEE IoT Magazine | QoS management |
| 2023 | Just-In-Time Networking Framework for Minimizing Latency | Zhang et al. | IEEE IoT Journal | JIT scheduling framework |
| 2023 | Enabling TSN Management Over Multi-Domain Wired/WiFi Networks | Miranda et al. | IEEE Trans. Network Mgmt. | Multi-domain TSN |
| 2023 | Dynamic traffic classification for high priority traffic in W-TSN | Haxhibeqiri et al. | IEEE WFCS | Traffic prioritization |
| 2023 | Residual Service Time Optimization for legacy W-TSN end nodes | Avila-Campos et al. | WiMob | Legacy device integration |
| 2023 | Towards Functional Safety in Dynamic Distributed Systems | Dahlhaus et al. | J. Mobile Multimedia | Safety in distributed W-TSN |
| 2023 | Comprehensive Survey of Wireless TSN | Zanbour et al. | arXiv | W-TSN state of the art |
| 2024 | **Coordinated Spatial Reuse for WiFi Networks: Centralized Approach** | Haxhibeqiri et al. | IEEE WFCS | **CSR implementation** in [xpu.ko]() |
| 2024 | **Coordinated SR and Restricted TWT for TSN in WiFi 7** | Haxhibeqiri et al. | IEEE Comm. Magazine | WiFi 7 TSN features |
| 2024 | Simulating and Validating openwifi W-TSN in ns-3 | Ozkaya et al. | IEEE WFCS | ns-3 W-TSN simulation |
| 2024 | Impactless association methods for WiFi-based TSN | Avila-Campos et al. | Wireless Networks | Association optimization |
| 2024 | Unlocking Mobility for WiFi-based W-TSN | Avila-Campos et al. | IEEE Access | Mobile W-TSN support |
| 2024 | AN-2597: OFDM-Based HDL Reference Modem Using AD936x | Analog Devices | Application Note | **Official ADI reference** using OpenWiFi |
| 2024 | Survey on IIoT Testbeds for Connectivity Research | Zhang et al. | arXiv | OpenWiFi as IIoT testbed |
| 2025 | High-Precision Wireless Sync: When WiFi meets UWB | Adriaens | IEEE SII | WiFi-UWB synchronization |
| 2025 | Open RIC based Wireless TSN for Industry 5.0 | Dang | TechRxiv | O-RAN controller for W-TSN |
| 2025 | Traffic Pattern-Based Scheduling for Wireless Non-TSN End Nodes | Avila-Campos et al. | IEEE WFCS | Non-TSN device scheduling |
| 2025 | Hybrid TDMA/CSMA Protocol for Time-Sensitive Traffic in Robot Applications | Xu & Zhang | arXiv | Robot control protocols |
| 2025 | Deterministic communications - end-to-end system point of view | Moerman et al. | FNWF Symposium | End-to-end determinism |
| 2025 | Role of wireless in end-to-end Deterministic Connected Systems | Moerman et al. | WCNPS Workshop | Wireless deterministic systems |

### RT-WiFi and TSN Code Architecture

```mermaid
graph TB
    subgraph "TSN Research Areas"
        Sync["Time Synchronization<br/>• PTP over WiFi<br/>• μs-level precision<br/>• Multi-hop sync"]
        
        RTMac["Real-Time MAC<br/>• RT-WiFi RTAS 2022<br/>• Deterministic latency<br/>• Hard real-time"]
        
        CSR["Coordinated Spatial Reuse<br/>• MAPC/TWT<br/>• IEEE WFCS 2024<br/>• WiFi 7 features"]
        
        Safety["Safety-Critical Apps<br/>• Industrial control<br/>• Robot applications<br/>• Functional safety"]
    end
    
    subgraph "Implementation in XPU Module"
        XpuRegs["xpu.ko registers<br/>drv_xpu via sdrctl"]
        
        MacTiming["MAC Timing Control<br/>• DIFS/SIFS<br/>• CW min/max<br/>• NAV management"]
        
        CSMA["CSMA/CA Engine<br/>• Backoff control<br/>• CCA threshold<br/>• LBT configuration"]
        
        TSNLogic["TSN Logic<br/>• Time slots<br/>• Priority queues<br/>• Coordinated TX"]
    end
    
    subgraph "Driver Support"
        SdrConfig["sdr.ko config<br/>• set_lbt_th.sh<br/>• nav_disable.sh<br/>• cw_max_min_cfg.sh"]
        
        SysfsStats["sysfs statistics<br/>• tx_stat_show.sh<br/>• rx_stat_show.sh<br/>• Timing metrics"]
    end
    
    Sync --> XpuRegs
    RTMac --> MacTiming
    RTMac --> CSMA
    CSR --> TSNLogic
    Safety --> RTMac
    
    XpuRegs --> MacTiming
    XpuRegs --> CSMA
    XpuRegs --> TSNLogic
    
    MacTiming --> SdrConfig
    CSMA --> SdrConfig
    TSNLogic --> SdrConfig
    
    XpuRegs --> SysfsStats
```

**Sources:** [doc/publications.md:45-79]()

---

## CSI Sensing and Security Research

Channel State Information (CSI) research leverages OpenWiFi's unique ability to extract raw CSI data and manipulate PHY-layer parameters for sensing and security applications.

### Key Publications

| Year | Title | Authors | Venue | Key Contribution |
|------|-------|---------|-------|------------------|
| 2019 | CSI MURDER Project | Cominelli et al. | ORCA OpenCall | CSI sensing and privacy project |
| 2021 | IEEE 802.11 CSI randomization to preserve location privacy | Cominelli et al. | Computer Networks | CSI obfuscation techniques |
| 2021 | **Openwifi CSI fuzzer for authorized sensing and covert channels** | Jiao et al. | **ACM WiSec** | **CSI fuzzer** using [side_ch.ko]() |
| 2021 | **OWFuzz: WiFi Protocol Fuzzing Tool Based on OpenWiFi** | Cao et al. | **Blackhat Asia** | PHY fuzzing framework |
| 2021 | IEEE 802.11 PHY Fuzzing Using OpenWifi | Heijse | UGent Thesis | PHY-layer fuzzing implementation |
| 2022 | Developing IEEE 802.11 PHY fuzzing capabilities | Devreker | UGent Thesis | Advanced fuzzing techniques |
| 2022 | Cybersecurity: Breaking IEEE 802.11 Devices at PHY Layer | Schuddinck | UGent Thesis | PHY security vulnerabilities |
| 2022 | Design of CSI sensing authorization mechanism | Dejonckheere | UGent Thesis | Authorization for CSI access |
| 2022 | Properties of device-free multi-point CSI localization | Cominelli et al. | Computer Comm. | Multi-point localization |
| 2022 | Integrating CSI Sensing in Wireless Networks: Challenges to Privacy | Lo Cigno et al. | IEEE Network | Privacy challenges |
| 2022 | **AntiSense: Standard-compliant CSI obfuscation** | Lo Cigno et al. | Computer Comm. | CSI privacy mechanism |
| 2023 | Testing and Improving Correctness of WiFi Frame Injection | Vanhoef et al. | ACM WiSec | Frame injection validation |
| 2023 | New Paradigm for Device-free Indoor Localization with Error Vector Spectrum | Liu et al. | PIMRC | Deep learning localization |
| 2022 | Preventing Attacks on Wireless Networks Using SDN OODA Loops | Zanna et al. | Sensors | SDN-based attack prevention |
| 2023 | Practical Covert Wireless Unidirectional Communication in 802.11 | Seong et al. | IEEE IoT Journal | Covert channels |
| 2024 | Deep Learning-based CSI Feedback in WiFi Systems | Qi et al. | arXiv | CSI feedback compression |
| 2023 | WiFi Localization Obfuscation: Implementation in openwifi | Ghiro et al. | Computer Comm. | Obfuscation implementation |
| 2024 | **Monostatic Multi-Target WiFi Breathing Rate Sensing** | Kristensen et al. | IEEE WCNC | **Vital sign sensing** with [side_ch.ko]() |
| 2024 | SDR-Based Monostatic WiFi System with Analog SIC for Sensing | Kristensen et al. | arXiv | Self-interference cancellation |
| 2024 | Wireless sensing with WiFi CSI: Survey | Armenta-Garcia et al. | Computer Comm. | Comprehensive CSI sensing survey |
| 2024 | Privacy Protection in WiFi Sensing via CSI Fuzzing | Zhang et al. | IEEE/ACM SEC | Privacy-preserving fuzzing |
| 2025 | **Single-Input-Multiple-Output WiFi Radar for Vital Signals** | Jiao et al. | IEEE JC&S | SIMO radar implementation |
| 2025 | Communication and Sensing: PHY-Layer Threats to Security and Privacy | Lo Cigno et al. | MDPI Information | Security/privacy survey |
| 2025 | Defeating CSI obfuscation mechanisms | Chu et al. | Computer Networks | Breaking obfuscation |
| 2025 | Integration of Person Identification and Respiratory Monitoring with RIS | Liu et al. | IEEE Sensors | RIS-based sensing |
| 2025 | Privacy-preserving WiFi sensing in WSNs via CSI obfuscation | Chu et al. | Computers & Security | WSN privacy preservation |

### CSI Fuzzer Architecture

```mermaid
graph TB
    subgraph "CSI Fuzzer Research Applications"
        Auth["Authorized Sensing<br/>WiSec 2021"]
        Covert["Covert Channels<br/>IoT Journal 2023"]
        Privacy["Location Privacy<br/>AntiSense 2022"]
        VitalSign["Vital Sign Sensing<br/>WCNC 2024"]
        PhyFuzz["PHY Fuzzing<br/>Blackhat 2021"]
    end
    
    subgraph "Side Channel Module - side_ch.ko"
        CSICapture["CSI Extraction<br/>52 subcarriers<br/>Equalizer output<br/>Freq offset"]
        
        IQCapture["IQ Sample Capture<br/>Up to 8187 samples<br/>Dual antenna<br/>Trigger conditions"]
        
        Filtering["Conditional Capture<br/>Address matching<br/>Frame control filter<br/>Reg 19 config"]
        
        Streaming["UDP Streaming<br/>Port 4000<br/>192.168.10.1<br/>Real-time data"]
    end
    
    subgraph "Control Tools"
        SideChCtl["side_ch_ctl<br/>Configure capture<br/>Trigger setup<br/>Buffer control"]
        
        Python["Python Analysis<br/>iq_capture.py<br/>side_info_display.py<br/>Real-time viz"]
        
        Matlab["MATLAB Scripts<br/>CSI processing<br/>Freq offset calc<br/>Channel response"]
    end
    
    subgraph "Driver Integration"
        DrvTx["drv_tx registers<br/>via sdrctl"]
        DrvRx["drv_rx registers<br/>via sdrctl"]
        SideRegs["Side channel regs<br/>Reg 19, 26-31"]
    end
    
    Auth --> CSICapture
    Covert --> CSICapture
    Privacy --> CSICapture
    VitalSign --> IQCapture
    PhyFuzz --> Filtering
    
    CSICapture --> Streaming
    IQCapture --> Streaming
    Filtering --> CSICapture
    
    Streaming --> SideChCtl
    SideChCtl --> Python
    Python --> Matlab
    
    CSICapture --> SideRegs
    IQCapture --> SideRegs
    Filtering --> SideRegs
    
    DrvTx --> SideRegs
    DrvRx --> SideRegs
```

### CSI Data Flow Example

The following diagram shows how CSI data flows from hardware to research applications:

```mermaid
sequenceDiagram
    participant RxPath as "RX Path (openofdm_rx)"
    participant SideCh as "side_ch.ko"
    participant UDP as "UDP Socket :4000"
    participant Python as "iq_capture.py"
    participant Research as "Research Analysis"
    
    Note over RxPath: Packet received<br/>OFDM demodulation
    RxPath->>SideCh: Equalizer output (52 subcarriers)
    RxPath->>SideCh: IQ samples (up to 8187)
    RxPath->>SideCh: Frequency offset
    
    Note over SideCh: Check filters<br/>(addr, FC, trigger)
    
    alt Capture conditions met
        SideCh->>UDP: Stream CSI/IQ data
        UDP->>Python: Receive packet
        Python->>Python: Parse CSI structure
        Python->>Research: Display/log data
        
        Note over Research: Applications:<br/>- Vital sign sensing<br/>- Localization<br/>- Covert channels<br/>- Privacy analysis
    else Conditions not met
        SideCh->>SideCh: Drop packet
    end
```

**Sources:** [doc/publications.md:80-107](), [doc/app_notes/csi-fuzzer-principle.png:1-1](), [doc/app_notes/csi-fuzzer-implementation.png:1-1]()

---

## WiFi and Cellular 5G/6G Convergence

This emerging research area explores integration between WiFi and cellular technologies, particularly in the context of O-RAN and private networks.

### Key Publications

| Year | Title | Authors | Venue | Key Contribution |
|------|-------|---------|-------|------------------|
| 2022 | **ChARM: NextG Spectrum Sharing Through Data-Driven Real-Time O-RAN Dynamic Control** | Baldesi et al. | INFOCOM | O-RAN integration with OpenWiFi |
| 2023 | Empowering Convergence of WiFi and 5G for Future Private 6G Networks | Arendt et al. | European Wireless | WiFi-5G convergence architecture |
| 2023 | Experimental Evaluation of ACK-based Passive Bandwidth Estimation in Ad Hoc Networks | Wei et al. | ICCC | Bandwidth estimation using [sdr.ko]() ACK timing |

### Convergence Architecture

```mermaid
graph LR
    subgraph "OpenWiFi Platform"
        SdrKo["sdr.ko<br/>mac80211 driver"]
        RFInfo["RF Information<br/>sysfs interface<br/>RSSI, MCS, retries"]
        ACKTiming["ACK Timing<br/>Timestamp data<br/>Bandwidth est"]
    end
    
    subgraph "O-RAN Integration"
        RIC["RAN Intelligent Controller<br/>xApp/rApp<br/>ML-based control"]
        
        E2Interface["E2 Interface<br/>Telemetry<br/>Control commands"]
        
        SpecShare["Spectrum Sharing<br/>Dynamic allocation<br/>ChARM framework"]
    end
    
    subgraph "5G/6G Network"
        gNB["5G gNodeB<br/>NR stack"]
        Core["5G Core<br/>Private network"]
    end
    
    SdrKo --> RFInfo
    SdrKo --> ACKTiming
    
    RFInfo --> E2Interface
    ACKTiming --> E2Interface
    
    E2Interface --> RIC
    RIC --> SpecShare
    
    SpecShare --> SdrKo
    SpecShare --> gNB
    
    gNB --> Core
```

**Sources:** [doc/publications.md:108-112]()

---

## Research Impact Metrics

### Publication Timeline

```mermaid
gantt
    title OpenWiFi Publications by Year
    dateFormat YYYY
    axisFormat %Y
    
    section Feature/System
    VTC Foundation Paper :2020, 2020
    MIMO Thesis :2021, 2021
    HLS Acceleration :2023, 2023
    WiFi 6 OFDMA :2024, 2025
    PhD Dissertation :2025, 2025
    
    section TSN/RT
    TSN Foundation :2021, 2021
    RT-WiFi RTAS :2022, 2022
    CSR & WiFi 7 :2024, 2024
    O-RAN W-TSN :2025, 2025
    
    section CSI/Security
    CSI Fuzzer WiSec :2021, 2021
    OWFuzz Blackhat :2021, 2021
    AntiSense :2022, 2022
    Vital Sign Sensing :2024, 2024
    
    section Cellular
    ChARM O-RAN :2022, 2022
    5G Convergence :2023, 2023
```

### Research Institution Network

| Region | Institutions | Focus Areas |
|--------|-------------|-------------|
| **Belgium** | UGent (IDLab), imec | TSN, CSI, system architecture, primary development |
| **Netherlands** | University of Twente | TSN, real-time systems |
| **China** | KU Leuven, various universities | System optimization, bandwidth estimation |
| **USA** | Northeastern University | O-RAN integration, spectrum sharing |
| **Finland** | Aalto University | DECT-2020 adaptation |
| **Italy** | University of Brescia | CSI privacy and sensing |
| **Denmark** | Various institutions | Vital sign sensing, monostatic radar |
| **Germany** | Various institutions | Functional safety, distributed systems |
| **Poland** | Various institutions | Machine learning for CSR |
| **Indonesia** | ITB | Li-Fi/VLC adaptation |

### Top Cited Research Areas

1. **Time-Sensitive Networking (TSN)**: 34 publications - Most active area
2. **CSI Sensing & Security**: 26 publications - Unique OpenWiFi capability
3. **Feature Implementation**: 19 publications - Core system development
4. **Master's Theses**: 6 - Educational impact
5. **5G/6G Convergence**: 3 publications - Emerging area

### Notable Recognitions

- **Best Paper Award**: Fine-Grained Coordinated OFDMA with Fiber Backhaul (ACM WiNTECH 2025)
- **Industry Reference**: Analog Devices AN-2597 Application Note (2024)
- **Blackhat Arsenal**: OWFuzz WiFi Protocol Fuzzing Tool (2021)
- **ACM WiSec**: CSI Fuzzer publication (2021)
- **IEEE INFOCOM**: Multiple publications on OFDMA and ChARM

**Sources:** [doc/publications.md:17-112]()

---

## Access to Publications

### Open Access Resources

Many publications and theses are available as open access:

- **Master's Theses**: Available via https://github.com/open-sdr/openwifi-hw-img/raw/master/doc_repo/
  - Cedric_Den_Haese_masterproef.pdf (MIMO 2021)
  - Steven_Heijse_masterproef.pdf (PHY Fuzzing 2021)
  - Jasper_Devreker_masterproef.pdf (PHY Fuzzing 2022)
  - Thomas_Schuddinck_masterproef.pdf (Security 2022)
  - Seppe_Dejonckheere_masterproef.pdf (CSI Auth 2022)

- **Conference Papers**: Many available via institutional repositories (handle.net)

- **Code Implementations**: Referenced implementations available at:
  - https://github.com/open-sdr/openwifi (main drivers)
  - https://github.com/open-sdr/openwifi-hw (FPGA designs)
  - https://github.com/alipay/Owfuzz (fuzzing framework)
  - https://github.com/BaimingZhang26213/viterbi_decoder (Viterbi optimization)

### Contributing Research

Researchers using OpenWiFi are encouraged to:
1. Cite the VTC2020 foundation paper
2. Reference specific components used
3. Share implementations via pull requests
4. Sign CLA (Contributor License Agreement) for code contributions

**CLA Requirements**: Individual or Entity CLA must be signed and sent to Filip.Louagie@UGent.be before contributing code.

**Sources:** [doc/publications.md:7-9](), [doc/publications.md:19-87](), [CONTRIBUTING.md:1-10]()

---

## Research Categories Deep Dive

### Time Synchronization Precision

TSN research has achieved microsecond-level synchronization:

| Publication | Year | Sync Precision | Method |
|-------------|------|----------------|--------|
| Haxhibeqiri et al. ICIT | 2021 | **< 1 μs** | Low-overhead TSN sync |
| Aslam et al. IEEE TII | 2021 | Hardware-level | PTP over WiFi & Ethernet |
| Adriaens IEEE SII | 2025 | Sub-μs | WiFi-UWB hybrid sync |

Implementation: Hardware timestamps in [rx_intf.ko]() and [tx_intf.ko]() enable precise timing measurements critical for TSN applications.

### CSI Capture Capabilities

CSI research leverages [side_ch.ko]() capabilities:

| Feature | Specification | Research Use |
|---------|--------------|--------------|
| **Subcarriers** | 52 subcarriers (OFDM) | Channel estimation, localization |
| **IQ Samples** | Up to 8187 samples | Collision detection, vital sign sensing |
| **Frequency Offset** | Real-time measurement | Frequency correction, device fingerprinting |
| **Dual Antenna** | RX0 and RX1 support | MIMO CSI, spatial diversity |
| **Conditional Capture** | Address/FC matching | Selective sensing, authorized access |
| **Streaming** | UDP port 4000 | Real-time analysis, ML training |

### WiFi 6 OFDMA Implementation

Recent OFDMA research (2024-2025) demonstrates:

- **Sub-20 MHz operation**: Resource units smaller than standard 20 MHz channels
- **Multi-user scheduling**: Coordinated transmission to multiple stations
- **Cross-technology interference (CTI)**: Detecting and avoiding interference
- **Fine-grained control**: Per-RU configuration via [sdrctl]() and [xpu.ko]() registers

### PHY Fuzzing Techniques

Security research using OWFuzz and OpenWiFi CSI fuzzer:

1. **PHY Parameter Manipulation**: Modulation, coding rate, power levels
2. **Timing Fuzzing**: SIFS, DIFS, backoff values via [xpu.ko]()
3. **Frame Structure Fuzzing**: PHY header, preamble modifications
4. **CSI Injection**: Manipulated channel state information
5. **Covert Channel Establishment**: Hidden data transmission

**Sources:** [doc/publications.md:45-107]()

---

## Future Research Directions

Based on publication trends (2023-2025), emerging research areas include:

### WiFi 7 and 802.11be

- Multi-Link Operation (MLO)
- Enhanced OFDMA with more RUs
- Target Wake Time (TWT) optimization
- Coordinated Spatial Reuse with machine learning

### Industry 5.0 Applications

- O-RAN integration for WiFi (RIC-based control)
- End-to-end deterministic systems
- Safety-critical wireless control
- Robot coordination with hard real-time requirements

### Advanced Sensing

- Multi-target vital sign monitoring
- Privacy-preserving sensing mechanisms
- Reconfigurable Intelligent Surface (RIS) integration
- Device-free localization with deep learning

### System Optimization

- Large Language Model (LLM) assisted development
- High-Level Synthesis (HLS) for faster FPGA prototyping
- Energy-efficient OFDMA scheduling
- Cross-technology interference mitigation

**Sources:** [doc/publications.md:27-43](), [doc/publications.md:66-79](), [doc/publications.md:96-107]()

---

## Summary

OpenWiFi has established itself as a significant research platform with **80+ publications** spanning system implementation, time-sensitive networking, CSI sensing/security, and cellular convergence. The platform's open architecture and hardware access enable research that would be impossible with commercial WiFi devices.

**Key Research Milestones:**
- 2020: Foundation paper at VTC
- 2021: CSI fuzzer (WiSec), MIMO implementation
- 2022: RT-WiFi (RTAS), AntiSense privacy
- 2023: HLS acceleration (FCCM), TSN standardization
- 2024: WiFi 6 OFDMA (INFOCOM), ADI application note
- 2025: Best paper (WiNTECH), PhD dissertation, O-RAN W-TSN

**Platform Impact:**
- Enables research impossible with commercial WiFi
- Supports both academic research and industrial applications
- Provides reproducible results through open-source implementation
- Facilitates collaboration across international research institutions

For researchers beginning work with OpenWiFi, see [1](#1) for system overview and [4](#4) for configuration tools used in many of these publications.

**Sources:** [doc/publications.md:1-114]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/known_issue/notter.md](doc/known_issue/notter.md)
- [driver/hw_def.h](driver/hw_def.h)
- [driver/sdr.c](driver/sdr.c)
- [driver/sdr.h](driver/sdr.h)
- [driver/tx_intf/tx_intf.c](driver/tx_intf/tx_intf.c)
- [driver/xpu/xpu.c](driver/xpu/xpu.c)

</details>



This page provides a comprehensive overview of the OpenWifi system architecture, detailing the key components and their interactions that enable the Linux mac80211 compatible full-stack IEEE802.11/Wi-Fi implementation based on Software Defined Radio (SDR). For information about specific features and applications, see [Features and Applications](#5). For building and deployment instructions, see [Building and Deployment](#3).

## Overview

The OpenWifi system implements a full IEEE 802.11 protocol stack across five distinct architectural layers, from research applications down to physical RF hardware. This layered architecture enables both standard Wi-Fi operations and advanced research capabilities through direct hardware access.

### Five-Layer Architecture

```mermaid
graph TB
    subgraph Layer1["Layer 1: User Space Applications"]
        hostapd["hostapd<br/>(AP mode)"]
        wpa["wpa_supplicant<br/>(client mode)"]
        sdrctl["sdrctl<br/>(nl80211 control)"]
        scripts["Shell Scripts<br/>(wgd.sh, fosdem.sh, etc.)"]
    end
    
    subgraph Layer2["Layer 2: Linux Kernel Drivers"]
        mac80211["mac80211 subsystem"]
        cfg80211["cfg80211/nl80211"]
        
        subgraph drivers["OpenWifi Drivers"]
            sdr["sdr.ko<br/>(ieee80211_ops)"]
            xpu_ko["xpu.ko"]
            tx_intf_ko["tx_intf.ko"]
            rx_intf_ko["rx_intf.ko"]
            openofdm_tx_ko["openofdm_tx.ko"]
            openofdm_rx_ko["openofdm_rx.ko"]
        end
        
        dma_drv["xilinx_dma.ko"]
    end
    
    subgraph Layer3["Layer 3: FPGA Hardware Modules"]
        xpu_hw["XPU Module<br/>(CSMA/CA MAC)"]
        tx_intf_hw["tx_intf Module<br/>(PHY header, DMA)"]
        rx_intf_hw["rx_intf Module<br/>(timestamp, RSSI)"]
        openofdm_tx_hw["openofdm_tx Module<br/>(modulation)"]
        openofdm_rx_hw["openofdm_rx Module<br/>(demodulation)"]
        pkt_filter["Packet Filter<br/>(FCS check)"]
    end
    
    subgraph Layer4["Layer 4: RF Frontend"]
        ad9361["AD9361<br/>(70MHz-6GHz)"]
    end
    
    subgraph Layer5["Layer 5: Hardware Platform"]
        soc["Xilinx Zynq/ZynqMP SoC<br/>(ARM CPU + FPGA)"]
        antenna["Antennas<br/>(2.4GHz/5GHz)"]
    end
    
    hostapd --> mac80211
    wpa --> mac80211
    sdrctl --> cfg80211
    scripts --> sdr
    
    mac80211 <--> sdr
    cfg80211 --> mac80211
    
    sdr --> xpu_ko
    sdr --> tx_intf_ko
    sdr --> rx_intf_ko
    sdr --> openofdm_tx_ko
    sdr --> openofdm_rx_ko
    sdr --> dma_drv
    
    xpu_ko <--> xpu_hw
    tx_intf_ko <--> tx_intf_hw
    rx_intf_ko <--> rx_intf_hw
    openofdm_tx_ko <--> openofdm_tx_hw
    openofdm_rx_ko <--> openofdm_rx_hw
    
    dma_drv <--> tx_intf_hw
    dma_drv <--> rx_intf_hw
    
    xpu_hw --> tx_intf_hw
    xpu_hw --> rx_intf_hw
    xpu_hw --> pkt_filter
    pkt_filter --> rx_intf_hw
    
    tx_intf_hw --> openofdm_tx_hw
    openofdm_rx_hw --> rx_intf_hw
    
    openofdm_tx_hw --> ad9361
    ad9361 --> openofdm_rx_hw
    
    xpu_hw -.part of.-> soc
    tx_intf_hw -.part of.-> soc
    rx_intf_hw -.part of.-> soc
    ad9361 <--> antenna
```

**Layer 1 (Applications)**: Standard Linux tools (hostapd, wpa_supplicant) and OpenWifi-specific utilities (sdrctl) communicate with the kernel through standard interfaces.

**Layer 2 (Kernel Space)**: The main `sdr.ko` driver implements `ieee80211_ops` [driver/sdr.c:28-48]() to integrate with mac80211. Component drivers (`xpu.ko`, `tx_intf.ko`, `rx_intf.ko`, `openofdm_tx.ko`, `openofdm_rx.ko`) expose hardware APIs [driver/hw_def.h:81-462]().

**Layer 3 (FPGA Logic)**: Hardware modules implement time-critical PHY/MAC functions. The XPU module handles CSMA/CA timing with 10μs SIFS precision [README.md:31]().

**Layer 4 (RF Frontend)**: The AD9361 transceiver provides dual TX/RX channels across 70MHz-6GHz [README.md:29]().

**Layer 5 (Platform)**: Xilinx Zynq (32-bit ARM) or ZynqMP (64-bit ARM) SoCs integrate CPU and FPGA on a single chip.

Sources: [README.md:8-32](), [driver/sdr.c:1-104](), [driver/hw_def.h:1-462](), [doc/README.md:9-12]()

## Software Architecture

The software architecture of OpenWifi is built around the Linux mac80211 subsystem, which provides a standardized interface for Wi-Fi drivers. The OpenWifi driver implements a subset of the APIs defined by `ieee80211_ops` in the Linux kernel to provide Wi-Fi functionality.

### Main Driver (sdr.ko)

The core OpenWifi driver in `sdr.c` implements `struct ieee80211_ops` to integrate with the Linux mac80211 subsystem. Each callback handles specific WiFi stack operations:

**Main Driver Implementation Mapping**

```mermaid
graph LR
    subgraph mac80211["mac80211 Subsystem"]
        ops["struct ieee80211_ops"]
    end
    
    subgraph sdr_c["sdr.c (Main Driver)"]
        tx["openwifi_tx()<br/>TX packet to FPGA"]
        start["openwifi_start()<br/>NIC up"]
        stop["openwifi_stop()<br/>NIC down"]
        config["openwifi_config()<br/>Channel/freq change"]
        bss["openwifi_bss_info_changed()<br/>BSSID, TX power, etc."]
        conf_tx["openwifi_conf_tx()<br/>AIFS, CW_MIN, etc."]
        filter["openwifi_configure_filter()<br/>Frame filtering"]
        rfkill["openwifi_rfkill_poll()<br/>RF status"]
        tsf_ops["openwifi_get/set/reset_tsf()<br/>Timer control"]
        ampdu["openwifi_ampdu_action()<br/>Aggregation"]
        testmode["openwifi_testmode_cmd()<br/>sdrctl interface"]
    end
    
    subgraph priv["struct openwifi_priv"]
        tx_ring["tx_ring[MAX_NUM_SW_QUEUE]<br/>TX buffer descriptors"]
        rx_buf["rx_cyclic_buf<br/>RX DMA buffer"]
        ad9361_phy["ad9361_phy<br/>RF frontend control"]
        rf_ops["rf->set_chan()<br/>Frequency tuning"]
    end
    
    ops --> tx
    ops --> start
    ops --> config
    ops --> bss
    ops --> conf_tx
    ops --> filter
    ops --> rfkill
    ops --> tsf_ops
    ops --> ampdu
    ops --> testmode
    
    tx --> tx_ring
    start --> ad9361_phy
    config --> rf_ops
```

**Key Operations**:

| IEEE 802.11 Operation | OpenWifi Implementation | Purpose |
|----------------------|-------------------------|---------|
| `tx` | `openwifi_tx()` [driver/sdr.c:830-1037]() | Queue packet for transmission via DMA |
| `start` | `openwifi_start()` [driver/sdr.c:1350-1432]() | Initialize hardware, enable interrupts |
| `stop` | `openwifi_stop()` [driver/sdr.c:1434-1463]() | Disable hardware and free resources |
| `config` | `openwifi_config()` [driver/sdr.c:1524-1601]() | Update channel via `ad9361_rf_set_channel()` |
| `bss_info_changed` | `openwifi_bss_info_changed()` [driver/sdr.c:1709-1791]() | Update BSSID, beacon interval, TX power |
| `conf_tx` | `openwifi_conf_tx()` [driver/sdr.c:1603-1643]() | Configure CSMA/CA parameters (CW, AIFS) |
| `configure_filter` | `openwifi_configure_filter()` [driver/sdr.c:1645-1707]() | Set packet filtering rules in XPU |
| `testmode_cmd` | `openwifi_testmode_cmd()` [driver/sdr.c:102]() | Handle sdrctl commands via nl80211 |

The driver maintains state in `struct openwifi_priv` [driver/sdr.h:446-530]() which includes TX/RX rings, RF frontend references, and configuration registers.

Sources: [driver/sdr.c:28-48](), [driver/sdr.c:830-1791](), [driver/sdr.h:446-530](), [doc/README.md:24-48]()

### Component Driver Architecture

Each component driver exposes a hardware API structure that the main driver uses to control the corresponding FPGA module. This design decouples the main driver logic from hardware register access.

**Component Driver API Pattern**

```mermaid
graph TB
    subgraph sdr["sdr.c (Main Driver)"]
        extern_xpu["extern struct xpu_driver_api *xpu_api"]
        extern_tx["extern struct tx_intf_driver_api *tx_intf_api"]
        extern_rx["extern struct rx_intf_driver_api *rx_intf_api"]
        extern_otx["extern struct openofdm_tx_driver_api *openofdm_tx_api"]
        extern_orx["extern struct openofdm_rx_driver_api *openofdm_rx_api"]
    end
    
    subgraph xpu_ko["xpu.ko"]
        xpu_inst["static struct xpu_driver_api<br/>xpu_driver_api_inst"]
        xpu_probe["dev_probe()<br/>Initialize API pointers"]
        xpu_funcs["XPU_REG_*_read/write()<br/>Register access functions"]
        xpu_hw_init["hw_init()<br/>FPGA initialization"]
    end
    
    subgraph tx_intf_ko["tx_intf.ko"]
        tx_inst["static struct tx_intf_driver_api<br/>tx_intf_driver_api_inst"]
        tx_probe["dev_probe()<br/>Initialize API pointers"]
        tx_funcs["TX_INTF_REG_*_read/write()<br/>Register access functions"]
        tx_hw_init["hw_init()<br/>FPGA initialization"]
    end
    
    subgraph rx_intf_ko["rx_intf.ko"]
        rx_inst["static struct rx_intf_driver_api<br/>rx_intf_driver_api_inst"]
        rx_funcs["RX_INTF_REG_*_read/write()<br/>Register access functions"]
    end
    
    subgraph openofdm_tx_ko["openofdm_tx.ko"]
        otx_inst["static struct openofdm_tx_driver_api<br/>openofdm_tx_driver_api_inst"]
        otx_funcs["OPENOFDM_TX_REG_*_read/write()<br/>Register access functions"]
    end
    
    subgraph openofdm_rx_ko["openofdm_rx.ko"]
        orx_inst["static struct openofdm_rx_driver_api<br/>openofdm_rx_driver_api_inst"]
        orx_funcs["OPENOFDM_RX_REG_*_read/write()<br/>Register access functions"]
    end
    
    extern_xpu -.exported.-> xpu_inst
    extern_tx -.exported.-> tx_inst
    extern_rx -.exported.-> rx_inst
    extern_otx -.exported.-> otx_inst
    extern_orx -.exported.-> orx_inst
    
    xpu_probe --> xpu_funcs
    xpu_probe --> xpu_hw_init
    tx_probe --> tx_funcs
    tx_probe --> tx_hw_init
```

**Component Driver Responsibilities**

| Driver | API Structure | Key Functions | Hardware Control |
|--------|--------------|---------------|------------------|
| **xpu.ko** | `struct xpu_driver_api` [driver/hw_def.h:357-462]() | `XPU_REG_FILTER_FLAG_write()` [driver/xpu/xpu.c:81-86]()<br/>`XPU_REG_TSF_LOAD_VAL_write()` [driver/xpu/xpu.c:169-173]() | CSMA/CA timing, frame filtering, TSF timer |
| **tx_intf.ko** | `struct tx_intf_driver_api` [driver/hw_def.h:81-133]() | `TX_INTF_REG_TX_CONFIG_write()` [driver/tx_intf/tx_intf.c:161-163]()<br/>`TX_INTF_REG_PKT_INFO1_read()` [driver/tx_intf/tx_intf.c:111-113]() | TX DMA, PHY header generation, CTS-to-self |
| **rx_intf.ko** | `struct rx_intf_driver_api` [driver/hw_def.h:171-209]() | `RX_INTF_REG_BB_GAIN_write()` [driver/hw_def.h:202]()<br/>`RX_INTF_REG_ANT_SEL_write()` [driver/hw_def.h:203]() | RX DMA, timestamp capture, RSSI measurement |
| **openofdm_tx.ko** | `struct openofdm_tx_driver_api` [driver/hw_def.h:294-303]() | `OPENOFDM_TX_REG_MULTI_RST_write()` [driver/hw_def.h:300]()<br/>`OPENOFDM_TX_REG_INIT_PILOT_STATE_write()` [driver/hw_def.h:301]() | OFDM modulation, scrambler initialization |
| **openofdm_rx.ko** | `struct openofdm_rx_driver_api` [driver/hw_def.h:265-280]() | `OPENOFDM_RX_REG_POWER_THRES_write()` [driver/hw_def.h:275]()<br/>`OPENOFDM_RX_REG_STATE_HISTORY_read()` [driver/hw_def.h:271]() | OFDM demodulation, signal detection, Viterbi decoding |

Each component driver follows this pattern:
1. Define API structure with function pointers in `hw_def.h`
2. Implement register access functions using `ioread32()`/`iowrite32()` [driver/xpu/xpu.c:31-38]()
3. Export API instance via `EXPORT_SYMBOL()` [driver/xpu/xpu.c:275]()
4. Main driver accesses via `extern` declarations [driver/sdr.c:83-87]()

Sources: [driver/hw_def.h:81-462](), [driver/sdr.c:83-87](), [driver/xpu/xpu.c:273-275](), [driver/tx_intf/tx_intf.c:227-229]()

### User Space Interfaces

OpenWifi provides several interfaces for user space applications to interact with the driver:

1. **sdrctl**: A command-line tool that communicates with the driver through the nl80211 testmode command mechanism. It allows users to configure various aspects of the driver behavior.

2. **sysfs Interface**: Provides direct access to driver variables through the Linux sysfs file system.

3. **Standard Linux Wi-Fi Tools**: OpenWifi is compatible with standard Linux Wi-Fi tools like hostapd, wpa_supplicant, iw, and iwconfig.

Sources: [doc/README.md:55-61](), [README.md:138-139]()

## Hardware Architecture

The hardware component of OpenWifi consists of FPGA-based implementations of various modules that handle the PHY and parts of the MAC layer functionality.

### FPGA Modules

The FPGA design includes the following key modules:

```mermaid
graph LR
    subgraph "FPGA Design"
        subgraph "MAC Layer"
            xpu["XPU<br>(Low MAC Controller)"]
        end
        
        subgraph "PHY Layer"
            tx_intf["TX Interface"]
            rx_intf["RX Interface"]
            openofdm_tx["OpenOFDM TX"]
            openofdm_rx["OpenOFDM RX"]
        end
    end
    
    xpu <-->|"Control Signals"| tx_intf
    xpu <-->|"Control Signals"| rx_intf
    tx_intf -->|"I/Q Data"| openofdm_tx
    rx_intf <--|"I/Q Data"| openofdm_rx
    
    openofdm_tx -->|"I/Q Data"| rf["RF Frontend (AD9361)"]
    rf -->|"I/Q Data"| openofdm_rx
```

1. **XPU (Low MAC Controller)**:
   - Implements DCF (CSMA/CA) MAC protocol
   - Manages frame filtering
   - Handles timing synchronization (TSF)
   - Controls transmission and reception timing

2. **TX Interface**:
   - Manages DMA transfers from host to FPGA
   - Handles TX queue management
   - Interfaces with OpenOFDM TX module

3. **RX Interface**:
   - Manages DMA transfers from FPGA to host
   - Provides packet detection
   - Interfaces with OpenOFDM RX module

4. **OpenOFDM TX**:
   - Implements OFDM modulation
   - Generates PHY headers
   - Prepares I/Q samples for transmission

5. **OpenOFDM RX**:
   - Implements OFDM demodulation
   - Decodes PHY headers
   - Processes received I/Q samples

Sources: [driver/hw_def.h:24-448](), [driver/xpu/xpu.c:300-337](), [driver/tx_intf/tx_intf.c:55-68]()

### RF Frontend

The RF frontend is based on the Analog Devices AD9361 transceiver, which provides:

- Dual transmit and receive channels
- Frequency range from 70 MHz to 6 GHz
- Configurable bandwidth (up to 20 MHz in current implementation)
- Integrated frequency synthesis and filtering

The AD9361 is controlled by the driver through SPI and GPIO interfaces, with additional control through the FPGA modules.

Sources: [README.md:26-42](), [driver/sdr.c:233-261]()

## Data Flow

### Transmit Path

The TX data flow demonstrates how packets traverse from Linux mac80211 through the driver layers to the FPGA and RF hardware.

**TX Packet Flow with Code Entities**

```mermaid
sequenceDiagram
    participant mac80211
    participant openwifi_tx
    participant tx_ring
    participant dma_chan
    participant tx_intf_hw
    participant xpu_hw
    participant openofdm_tx_hw
    participant ad9361

    mac80211->>openwifi_tx: ieee80211_ops->tx()
    Note over openwifi_tx: Extract ieee80211_hdr<br/>Get MCS, retry_limit, etc.
    openwifi_tx->>openwifi_tx: tx_intf_api->TX_INTF_REG_TX_CONFIG_write()
    openwifi_tx->>openwifi_tx: tx_intf_api->TX_INTF_REG_PHY_HDR_CONFIG_write()
    openwifi_tx->>tx_ring: Enqueue to tx_ring[queue_idx]<br/>ring->bds[bd_wr_idx]
    openwifi_tx->>dma_chan: dmaengine_prep_slave_single()
    dma_chan->>tx_intf_hw: DMA transfer packet
    tx_intf_hw->>xpu_hw: Signal packet ready
    xpu_hw-->>tx_intf_hw: CSMA/CA grants channel
    tx_intf_hw->>openofdm_tx_hw: Stream packet + PHY header
    openofdm_tx_hw->>ad9361: I/Q samples (20MHz)
    ad9361->>xpu_hw: TX complete signal
    xpu_hw->>openwifi_tx_interrupt: IRQ_TX raised
    Note over openwifi_tx_interrupt: TX_INTF_REG_PKT_INFO1_read()<br/>Get nof_retx, bd_rd_idx
    openwifi_tx_interrupt->>mac80211: ieee80211_tx_status_irqsafe()
```

**TX Path Key Operations**:

1. **Packet Preparation** [driver/sdr.c:830-945]():
   - Parse `struct ieee80211_hdr` to extract addresses, frame control, sequence number
   - Determine MCS, retry limit, and queue assignment
   - Configure FPGA via `tx_intf_api->TX_INTF_REG_TX_CONFIG_write()` [driver/sdr.c:962]()

2. **DMA Transfer** [driver/sdr.c:984-1009]():
   - Map packet buffer with `dma_map_single()` [driver/sdr.c:993]()
   - Store in `tx_ring[queue_idx].bds[bd_wr_idx]` [driver/sdr.c:953-959]()
   - Submit to `priv->tx_chan` DMA channel [driver/sdr.c:1002]()

3. **Hardware TX** (FPGA):
   - TX interface queues packet in `dma_symbol_fifo_size_hw_queue[]` [driver/hw_def.h:79]()
   - XPU implements CSMA/CA: DIFS + random backoff [driver/xpu/xpu.c:399]()
   - OpenOFDM TX generates OFDM symbols (scrambling, encoding, modulation)

4. **TX Completion** [driver/sdr.c:661-799]():
   - Read `TX_INTF_REG_PKT_INFO1/2/3/4` for status [driver/sdr.c:680-682]()
   - Parse `nof_retx`, `blk_ack_bitmap` for ACK status [driver/sdr.c:685-698]()
   - Report via `ieee80211_tx_status_irqsafe()` [driver/sdr.c:823]()

Sources: [driver/sdr.c:661-1037](), [driver/hw_def.h:79](), [driver/xpu/xpu.c:277-403](), [doc/README.md:247-268]()

### Receive Path

The RX data flow shows how received packets are captured, filtered, and delivered to the Linux networking stack.

**RX Packet Flow with Code Entities**

```mermaid
sequenceDiagram
    participant ad9361
    participant openofdm_rx_hw
    participant rx_intf_hw
    participant xpu_hw
    participant rx_cyclic_buf
    participant openwifi_rx_interrupt
    participant ieee80211_rx_irqsafe
    participant mac80211

    ad9361->>openofdm_rx_hw: I/Q samples (20MHz)
    Note over openofdm_rx_hw: sync_short detection<br/>FFT, equalization<br/>Viterbi decoding
    openofdm_rx_hw->>rx_intf_hw: Decoded bytes + metadata
    rx_intf_hw->>xpu_hw: Check filter_flag
    Note over xpu_hw: XPU_REG_FILTER_FLAG<br/>Check FIF_* bits
    xpu_hw-->>rx_intf_hw: Pass/Drop decision
    rx_intf_hw->>rx_cyclic_buf: DMA to priv->rx_cyclic_buf<br/>NUM_RX_BD buffers
    Note over rx_cyclic_buf: Header format:<br/>tsft_low, tsft_high<br/>rssi_half_db, len<br/>rate_idx, fcs_ok
    rx_cyclic_buf->>openwifi_rx_interrupt: IRQ_RX raised
    Note over openwifi_rx_interrupt: Loop NUM_RX_BD buffers<br/>Check pkt_exist_flag
    openwifi_rx_interrupt->>openwifi_rx_interrupt: Parse tsft, rssi, len, rate_idx
    openwifi_rx_interrupt->>openwifi_rx_interrupt: rssi_half_db_to_rssi_dbm()
    openwifi_rx_interrupt->>openwifi_rx_interrupt: dev_alloc_skb(len)
    openwifi_rx_interrupt->>openwifi_rx_interrupt: Fill ieee80211_rx_status
    openwifi_rx_interrupt->>ieee80211_rx_irqsafe: Pass skb + rx_status
    ieee80211_rx_irqsafe->>mac80211: Deliver to network stack
```

**RX Path Key Operations**:

1. **Hardware Reception** (FPGA):
   - OpenOFDM RX detects preamble via `OPENOFDM_RX_REG_POWER_THRES` [driver/hw_def.h:228-250]()
   - Performs FFT, channel estimation, Viterbi decoding
   - RX interface captures timestamp from TSF timer [driver/hw_def.h:280]()

2. **Frame Filtering** [driver/sdr.c:1645-1707]():
   - XPU checks `XPU_REG_FILTER_FLAG` against packet type [driver/hw_def.h:307-313]()
   - Filter bits: `FIF_ALLMULTI`, `FIF_CONTROL`, `FIF_OTHER_BSS`, `UNICAST_FOR_US`, etc. [driver/hw_def.h:308-312]()
   - Configured by `openwifi_configure_filter()` [driver/sdr.c:1645]()

3. **DMA to Host** [driver/sdr.c:395-425]():
   - Setup cyclic DMA via `device_prep_dma_cyclic()` [driver/sdr.c:431]()
   - Uses `priv->rx_cyclic_buf` with `NUM_RX_BD` buffers [driver/sdr.h:138-141]()
   - Each buffer is `RX_BD_BUF_SIZE` (2048 bytes) [driver/sdr.h:144]()

4. **RX Interrupt Processing** [driver/sdr.c:464-659]():
   - Read packet header from `rx_cyclic_buf + i*RX_BD_BUF_SIZE` [driver/sdr.c:484-501]()
   - Extract: `tsft_low/high` (timestamp), `rssi_half_db`, `len`, `rate_idx`, `fcs_ok` [driver/sdr.c:498-518]()
   - Convert RSSI with `rssi_half_db_to_rssi_dbm()` [driver/sdr.c:451-462]()
   - Allocate `skb` and fill `ieee80211_rx_status` [driver/sdr.c:567-598]()
   - Deliver via `ieee80211_rx_irqsafe()` [driver/sdr.c:601]()

Sources: [driver/sdr.c:395-659](), [driver/sdr.h:138-144](), [driver/hw_def.h:228-313](), [doc/README.md:229-245]()

## Key Interfaces

### Driver-to-Hardware Communication

The main driver communicates with the FPGA hardware through memory-mapped registers. Each component driver provides an API to read and write these registers:

| Component | Register Base Address | Key Registers |
|-----------|----------------------|----------------|
| XPU       | Mapped in xpu.c      | XPU_REG_MULTI_RST, XPU_REG_SRC_SEL, XPU_REG_FILTER_FLAG, etc. |
| TX_INTF   | Mapped in tx_intf.c  | TX_INTF_REG_MULTI_RST, TX_INTF_REG_TX_CONFIG, TX_INTF_REG_S_AXIS_FIFO_TH, etc. |
| RX_INTF   | Mapped in rx_intf.c  | RX_INTF_REG_MULTI_RST, RX_INTF_REG_IQ_SRC_SEL, RX_INTF_REG_BB_GAIN, etc. |
| OpenOFDM TX | Mapped in openofdm_tx.c | OPENOFDM_TX_REG_MULTI_RST, OPENOFDM_TX_REG_INIT_PILOT_STATE, etc. |
| OpenOFDM RX | Mapped in openofdm_rx.c | OPENOFDM_RX_REG_MULTI_RST, OPENOFDM_RX_REG_POWER_THRES, etc. |

Sources: [driver/hw_def.h:27-445](), [driver/xpu/xpu.c:31-39](), [driver/tx_intf/tx_intf.c:29-37]()

### DMA Channels

OpenWifi uses DMA (Direct Memory Access) for efficient data transfer between the host and FPGA:

1. **TX DMA Channel**: Used for transmitting packets from the host to the FPGA.
   - Configured in `openwifi_init_tx_ring()` [driver/sdr.c:289-313]()
   - Each TX ring contains multiple buffer descriptors for queueing packets

2. **RX DMA Channel**: Used for receiving packets from the FPGA to the host.
   - Configured in `openwifi_init_rx_ring()` [driver/sdr.c:346-367]()
   - Uses cyclic DMA mode to continuously receive packets

Sources: [driver/sdr.c:289-400]()

### RF Control Interface

The AD9361 RF transceiver is controlled through:

1. **SPI Interface**: For register configuration
   - Controlled by the XPU module in the FPGA
   - Can be disabled/enabled via `XPU_REG_SPI_DISABLE` [driver/hw_def.h:314]()

2. **RF Parameter Settings**:
   - Frequency tuning through `ad9361_rf_set_channel()` [driver/sdr.c:233-261]()
   - TX attenuation control via `ad9361_set_tx_atten()` [driver/sdr.c:55-57]()
   - RF gain control, antenna selection, and other parameters

Sources: [driver/sdr.c:233-261](), [driver/sdr.c:55-57]()

## Configuration Mechanisms

OpenWifi provides several mechanisms for configuring the driver and hardware:

### sdrctl Command Interface

The `sdrctl` tool provides a command-line interface to get and set various parameters:

```
sdrctl dev sdr0 get reg module_name reg_idx
sdrctl dev sdr0 set reg module_name reg_idx reg_value
```

Where `module_name` can be:
- **drv_rx**: Driver RX functionality
- **drv_tx**: Driver TX functionality
- **drv_xpu**: Driver XPU functionality
- **rf**: RF frontend
- **rx_intf**, **tx_intf**, **rx**, **tx**, **xpu**: FPGA modules

Sources: [doc/README.md:62-87]()

### Configuration Registers

Key configuration registers in the system include:

1. **XPU Registers**:
   - `XPU_REG_FILTER_FLAG`: Frame filtering configuration
   - `XPU_REG_MAC_ADDR`: Device MAC address
   - `XPU_REG_CSMA_CFG`: CSMA/CA configuration
   - `XPU_REG_TSF_LOAD_VAL`: TSF timer value

2. **TX Interface Registers**:
   - `TX_INTF_REG_TX_CONFIG`: TX configuration
   - `TX_INTF_REG_BB_GAIN`: Digital gain for TX
   - `TX_INTF_REG_ANT_SEL`: Antenna selection for TX

3. **RX Interface Registers**:
   - `RX_INTF_REG_BB_GAIN`: Digital gain for RX
   - `RX_INTF_REG_ANT_SEL`: Antenna selection for RX

4. **OpenOFDM RX Registers**:
   - `OPENOFDM_RX_REG_POWER_THRES`: Receiver power threshold

Sources: [driver/hw_def.h:27-445](), [doc/README.md:89-227]()

## Conclusion

The OpenWifi system architecture provides a complete, Linux-compatible Wi-Fi implementation using Software Defined Radio technology. The tight integration between the Linux mac80211 subsystem, the OpenWifi driver components, and the FPGA-based hardware enables a flexible and customizable Wi-Fi solution.

The modular design with clear separations between the MAC and PHY functions, as well as between software and hardware components, facilitates maintenance and future extension. The comprehensive configuration interfaces allow for fine-tuning of the system behavior for various use cases, from standard Wi-Fi operations to specialized research applications.

---

# Page: Linux Driver Architecture

# Linux Driver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver/hw_def.h](driver/hw_def.h)
- [driver/sdr.c](driver/sdr.c)
- [driver/sdr.h](driver/sdr.h)
- [driver/tx_intf/tx_intf.c](driver/tx_intf/tx_intf.c)
- [driver/xpu/xpu.c](driver/xpu/xpu.c)

</details>



This document details the architecture of the `sdr.ko` Linux kernel driver, which is the main driver module in OpenWifi. The driver implements the Linux mac80211 interface to provide standard WiFi functionality while coordinating with specialized FPGA hardware modules. For FPGA module details, see page 2.2. For RF frontend integration, see page 2.3.

## Driver Overview

The `sdr.ko` kernel module is built from [driver/sdr.c]() and serves as the primary interface between the Linux mac80211 subsystem and the OpenWifi FPGA hardware. It implements the `ieee80211_ops` structure to provide mac80211 with WiFi functionality and coordinates multiple component drivers that control different FPGA modules.

**Key Roles of sdr.ko:**
- Implements mac80211 callbacks for TX/RX operations
- Manages DMA transfers between CPU memory and FPGA
- Coordinates component drivers (xpu, tx_intf, rx_intf, openofdm_tx, openofdm_rx)
- Handles interrupts for packet transmission and reception
- Interfaces with AD9361 RF transceiver via Linux IIO subsystem
- Provides control interface via nl80211 testmode

**Driver Architecture Overview**

```mermaid
graph TB
    subgraph "Linux Kernel Space"
        mac80211["mac80211<br/>Linux WiFi Stack"]
        nl80211["nl80211<br/>Netlink API"]
        dma_subsys["Xilinx DMA<br/>Subsystem"]
        iio_subsys["IIO Subsystem<br/>ADI AD9361 Driver"]
    end
    
    subgraph "sdr.ko Driver Module"
        ieee80211_ops["ieee80211_ops<br/>Callbacks"]
        priv["struct openwifi_priv<br/>Driver State"]
        tx_int["openwifi_tx_interrupt()<br/>TX Handler"]
        rx_int["openwifi_rx_interrupt()<br/>RX Handler"]
        testmode["openwifi_testmode_cmd()<br/>Control Interface"]
    end
    
    subgraph "Component Driver APIs"
        xpu_api["xpu_api<br/>MAC Controller"]
        tx_intf_api["tx_intf_api<br/>TX Interface"]
        rx_intf_api["rx_intf_api<br/>TX Interface"]
        openofdm_tx_api["openofdm_tx_api<br/>TX OFDM"]
        openofdm_rx_api["openofdm_rx_api<br/>RX OFDM"]
    end
    
    subgraph "FPGA Hardware"
        fpga_modules["XPU, tx_intf, rx_intf<br/>openofdm_tx, openofdm_rx"]
    end
    
    mac80211 --> ieee80211_ops
    nl80211 --> testmode
    ieee80211_ops --> priv
    priv --> tx_int
    priv --> rx_int
    priv --> xpu_api
    priv --> tx_intf_api
    priv --> rx_intf_api
    priv --> openofdm_tx_api
    priv --> openofdm_rx_api
    
    tx_int <--> dma_subsys
    rx_int <--> dma_subsys
    priv <--> iio_subsys
    
    xpu_api --> fpga_modules
    tx_intf_api --> fpga_modules
    rx_intf_api --> fpga_modules
    openofdm_tx_api --> fpga_modules
    openofdm_rx_api --> fpga_modules
```

Sources: [driver/sdr.c:1-103](), [driver/sdr.h:1-55](), [driver/hw_def.h:81-134]()

## mac80211 Integration

The `sdr.ko` driver integrates with Linux mac80211 by implementing the `ieee80211_ops` structure, which defines callback functions that mac80211 invokes for various WiFi operations.

**Key ieee80211_ops Implementations**

| Callback | Function | Description |
|----------|----------|-------------|
| `tx` | `openwifi_tx()` | Transmit a packet |
| `start` | `openwifi_start()` | Initialize hardware and start operations |
| `stop` | `openwifi_stop()` | Stop hardware and clean up |
| `add_interface` | `openwifi_add_interface()` | Add virtual interface (AP/STA) |
| `remove_interface` | `openwifi_remove_interface()` | Remove virtual interface |
| `config` | `openwifi_config()` | Configure channel and power |
| `bss_info_changed` | `openwifi_bss_info_changed()` | Handle BSS parameter changes |
| `conf_tx` | `openwifi_conf_tx()` | Configure TX queue parameters |
| `configure_filter` | `openwifi_configure_filter()` | Set packet filter |
| `rfkill_poll` | `openwifi_rfkill_poll()` | Poll RF kill switch |
| `set_antenna` | `openwifi_set_antenna()` | Configure antenna selection |
| `get_antenna` | `openwifi_get_antenna()` | Query antenna configuration |
| `testmode_cmd` | `openwifi_testmode_cmd()` | Handle testmode commands |

**mac80211 Registration Flow**

```mermaid
sequenceDiagram
    participant kern as Kernel
    participant probe as openwifi_dev_probe()
    participant mac as mac80211
    participant hw as ieee80211_hw
    participant priv as openwifi_priv
    
    kern->>probe: Platform device probe
    probe->>mac: ieee80211_alloc_hw(sizeof(openwifi_priv))
    mac-->>probe: struct ieee80211_hw *
    probe->>hw: hw->wiphy setup
    probe->>hw: Set ieee80211_ops callbacks
    probe->>priv: Initialize driver state
    probe->>priv: Setup component driver APIs
    probe->>mac: ieee80211_register_hw(hw)
    mac-->>probe: Registration complete
```

The driver allocates an `ieee80211_hw` structure with embedded `openwifi_priv` private data, configures hardware capabilities, and registers with mac80211. The `ieee80211_hw` structure pointer is passed to all mac80211 callbacks, providing access to the driver's private state.

Sources: [driver/sdr.c:1912-2028](), [driver/sdr.h:446-531]()

## Driver Data Structures

The driver maintains state through several key data structures defined in [driver/sdr.h]().

**struct openwifi_priv - Main Driver State**

```c
struct openwifi_priv {
    struct platform_device       *pdev;
    struct ieee80211_vif         *vif[MAX_NUM_VIF];
    
    // RF configuration
    const struct openwifi_rf_ops *rf;
    struct ad9361_rf_phy         *ad9361_phy;
    int rx_freq_offset_to_lo_MHz;
    int tx_freq_offset_to_lo_MHz;
    u32 actual_rx_lo;
    u32 actual_tx_lo;
    
    // DMA channels and buffers
    struct dma_chan                *rx_chan;
    struct dma_chan                *tx_chan;
    u8                             *rx_cyclic_buf;
    dma_addr_t                     rx_cyclic_buf_dma_mapping_addr;
    
    // TX ring buffers
    struct openwifi_ring           tx_ring[MAX_NUM_SW_QUEUE];
    
    // Component driver APIs
    // Accessed via extern pointers: xpu_api, tx_intf_api, rx_intf_api, etc.
    
    // Driver configuration
    u32 drv_rx_reg_val[MAX_NUM_DRV_REG];
    u32 drv_tx_reg_val[MAX_NUM_DRV_REG];
    u32 drv_xpu_reg_val[MAX_NUM_DRV_REG];
    
    spinlock_t lock;
};
```

**struct openwifi_ring - TX Ring Management**

```c
struct openwifi_ring {
    struct openwifi_buffer_descriptor *bds;  // Buffer descriptor array
    u32 bd_wr_idx;                           // Write index
    u32 bd_rd_idx;                           // Read index
    int stop_flag;                           // Queue stop state
};
```

**struct openwifi_buffer_descriptor - TX Packet Descriptor**

```c
struct openwifi_buffer_descriptor {
    u8 prio;                      // Priority queue
    u16 len_mpdu;                 // MPDU length
    u16 seq_no;                   // Sequence number
    struct sk_buff *skb_linked;   // Linux socket buffer
    dma_addr_t dma_mapping_addr;  // DMA physical address
};
```

The driver uses `MAX_NUM_SW_QUEUE` (4) software queues mapped to `MAX_NUM_HW_QUEUE` (4) hardware queues in the FPGA. Each queue has `NUM_TX_BD` (64) buffer descriptors organized as a ring buffer.

Sources: [driver/sdr.h:446-531](), [driver/sdr.h:32-53]()

## Component Driver API Structure

The `sdr.ko` driver accesses FPGA modules through component driver APIs. Each component driver exports a global API structure that `sdr.ko` uses to control the corresponding FPGA module.

**Component Driver API Architecture**

```mermaid
graph LR
    subgraph "sdr.c"
        sdr_code["Driver Code"]
    end
    
    subgraph "API Pointers (hw_def.h)"
        xpu_ptr["extern struct xpu_driver_api *xpu_api"]
        tx_ptr["extern struct tx_intf_driver_api *tx_intf_api"]
        rx_ptr["extern struct rx_intf_driver_api *rx_intf_api"]
        otx_ptr["extern struct openofdm_tx_driver_api *openofdm_tx_api"]
        orx_ptr["extern struct openofdm_rx_driver_api *openofdm_rx_api"]
    end
    
    subgraph "Component Drivers"
        xpu_mod["xpu.ko<br/>XPU_REG_*"]
        tx_mod["tx_intf.ko<br/>TX_INTF_REG_*"]
        rx_mod["rx_intf.ko<br/>RX_INTF_REG_*"]
        otx_mod["openofdm_tx.ko<br/>OPENOFDM_TX_REG_*"]
        orx_mod["openofdm_rx.ko<br/>OPENOFDM_RX_REG_*"]
    end
    
    sdr_code --> xpu_ptr
    sdr_code --> tx_ptr
    sdr_code --> rx_ptr
    sdr_code --> otx_ptr
    sdr_code --> orx_ptr
    
    xpu_ptr -.EXPORT_SYMBOL.-> xpu_mod
    tx_ptr -.EXPORT_SYMBOL.-> tx_mod
    rx_ptr -.EXPORT_SYMBOL.-> rx_mod
    otx_ptr -.EXPORT_SYMBOL.-> otx_mod
    orx_ptr -.EXPORT_SYMBOL.-> orx_mod
```

**Component Driver API Structures**

Each API structure defined in [driver/hw_def.h]() provides:
- `hw_init()`: Initialize FPGA module
- `reg_read()`/`reg_write()`: Generic register access
- Module-specific register access functions

| API Structure | Exported By | Purpose |
|---------------|-------------|---------|
| `struct xpu_driver_api` | xpu.ko | MAC control, CSMA/CA, ACK handling |
| `struct tx_intf_driver_api` | tx_intf.ko | TX interface, PHY header, DMA FIFO |
| `struct rx_intf_driver_api` | rx_intf.ko | RX interface, RSSI, timestamp |
| `struct openofdm_tx_driver_api` | openofdm_tx.ko | OFDM modulation |
| `struct openofdm_rx_driver_api` | openofdm_rx.ko | OFDM demodulation |

Example usage in `sdr.c`:
```c
// Set LBT threshold via XPU API
xpu_api->XPU_REG_LBT_TH_write(fpga_lbt_th);

// Configure TX interface antenna
tx_intf_api->TX_INTF_REG_ANT_SEL_write(ant_sel);

// Read packet info after TX
reg_val1 = tx_intf_api->TX_INTF_REG_PKT_INFO1_read();
```

Sources: [driver/sdr.c:82-87](), [driver/hw_def.h:81-463](), [driver/xpu/xpu.c:273-275](), [driver/tx_intf/tx_intf.c:227-229]()

## DMA Operations

The driver uses Xilinx DMA engines for efficient data transfer between CPU memory and FPGA. Two DMA channels are used: one for TX (scatter-gather mode) and one for RX (cyclic mode).

**DMA Channel Setup**

The driver obtains DMA channels during initialization via device tree:

```c
// In openwifi_dev_probe()
priv->tx_chan = dma_request_slave_channel(&pdev->dev, "tx_dma_mm2s");
priv->rx_chan = dma_request_slave_channel(&pdev->dev, "rx_dma_s2mm");
```

**RX DMA: Cyclic Buffer Mode**

For reception, the driver allocates a large cyclic buffer divided into `NUM_RX_BD` (64 or 16) segments of `RX_BD_BUF_SIZE` (2048 bytes) each:

```mermaid
graph LR
    subgraph "RX Cyclic Buffer"
        buf0["Buffer 0<br/>2048 bytes"]
        buf1["Buffer 1<br/>2048 bytes"]
        buf2["Buffer 2<br/>2048 bytes"]
        bufn["Buffer N<br/>2048 bytes"]
    end
    
    subgraph "DMA Engine"
        dma["Xilinx DMA<br/>S2MM Channel"]
    end
    
    subgraph "FPGA"
        fpga_rx["RX Interface<br/>Packet Data"]
    end
    
    fpga_rx -->|Continuous Stream| dma
    dma -->|Write to| buf0
    buf0 --> buf1
    buf1 --> buf2
    buf2 --> bufn
    bufn -.Wrap.-> buf0
```

The RX cyclic buffer is allocated as DMA-coherent memory:

```c
// openwifi_init_rx_ring()
priv->rx_cyclic_buf = dma_alloc_coherent(
    priv->rx_chan->device->dev,
    RX_BD_BUF_SIZE * NUM_RX_BD,
    &priv->rx_cyclic_buf_dma_mapping_addr,
    GFP_KERNEL
);
```

DMA setup for cyclic transfer:

```c
// rx_dma_setup()
priv->rxd = rx_dev->device_prep_dma_cyclic(
    priv->rx_chan,
    priv->rx_cyclic_buf_dma_mapping_addr,
    RX_BD_BUF_SIZE * NUM_RX_BD,  // Total buffer size
    RX_BD_BUF_SIZE,                // Period (segment) size
    DMA_DEV_TO_MEM,
    DMA_CTRL_ACK | DMA_PREP_INTERRUPT
);
```

**TX DMA: Scatter-Gather Mode**

For transmission, each packet is mapped individually when passed from mac80211:

```c
// In openwifi_tx()
dma_mapping_addr = dma_map_single(
    priv->tx_chan->device->dev,
    skb->data,
    skb->len,
    DMA_MEM_TO_DEV
);
```

The TX ring maintains buffer descriptors with DMA addresses. When FPGA signals completion via interrupt, the driver unmaps the DMA buffer:

```c
// In openwifi_tx_interrupt()
dma_unmap_single(
    priv->tx_chan->device->dev,
    ring->bds[ring->bd_rd_idx].dma_mapping_addr,
    skb->len,
    DMA_MEM_TO_DEV
);
```

**TX Ring Buffer Management**

```mermaid
graph TD
    subgraph "TX Ring Structure"
        ring["struct openwifi_ring"]
        bds["Buffer Descriptors<br/>NUM_TX_BD=64"]
        wr_idx["bd_wr_idx<br/>Write Index"]
        rd_idx["bd_rd_idx<br/>Read Index"]
    end
    
    subgraph "Buffer Descriptors"
        bd0["BD[0]<br/>skb, DMA addr"]
        bd1["BD[1]<br/>skb, DMA addr"]
        bd2["BD[2]<br/>skb, DMA addr"]
        bdn["BD[N]<br/>skb, DMA addr"]
    end
    
    ring --> bds
    ring --> wr_idx
    ring --> rd_idx
    bds --> bd0
    bds --> bd1
    bds --> bd2
    bds --> bdn
    
    wr_idx -.Points to.-> bd1
    rd_idx -.Points to.-> bd0
```

The driver manages 4 TX rings (one per priority queue). Each ring has 64 buffer descriptors organized as a circular buffer. The `bd_wr_idx` advances when new packets arrive from mac80211, while `bd_rd_idx` advances when the FPGA signals transmission completion.

Sources: [driver/sdr.c:395-449](), [driver/sdr.c:338-393](), [driver/sdr.h:32-53]()

## TX Interrupt Handling

The `openwifi_tx_interrupt()` function at [driver/sdr.c:661-849]() handles transmission completion notifications from the FPGA.

**TX Interrupt Flow**

```mermaid
sequenceDiagram
    participant fpga as FPGA
    participant irq as IRQ Handler
    participant tx_int as openwifi_tx_interrupt()
    participant ring as TX Ring
    participant mac as mac80211
    
    fpga->>irq: TX completion interrupt
    irq->>tx_int: Call handler
    
    loop For each completed packet
        tx_int->>fpga: Read TX_INTF_REG_PKT_INFO1
        Note over tx_int: Extract retry count,<br/>queue index, etc.
        tx_int->>ring: Get buffer descriptor
        tx_int->>tx_int: Unmap DMA buffer
        tx_int->>tx_int: Parse block ACK bitmap
        tx_int->>tx_int: Determine TX success/failure
        tx_int->>mac: ieee80211_tx_status_irqsafe()
        tx_int->>ring: Mark descriptor free
    end
    
    tx_int->>tx_int: Check queue room
    alt Queue has room
        tx_int->>mac: ieee80211_wake_queue()
    end
```

**TX Packet Information Registers**

The FPGA provides transmission results through registers:

| Register | Field | Description |
|----------|-------|-------------|
| `TX_INTF_REG_PKT_INFO1` | `[3:0]` | Number of retransmissions |
| | `[9:5]` | Last buffer descriptor index read |
| | `[16:15]` | Priority queue |
| | `[27:19]` | Random backoff slot count |
| | `[31:28]` | Contention window exponent |
| `TX_INTF_REG_PKT_INFO2` | `[5:0]` | Packet count in this interrupt |
| | `[17:6]` | Block ACK starting sequence number |
| `TX_INTF_REG_PKT_INFO3/4` | `[63:0]` | Block ACK bitmap (for aggregation) |

**Handling Aggregated Transmissions**

For aggregated (AMPDU) packets, the driver uses the block ACK bitmap to determine which MPDUs succeeded:

```c
// In openwifi_tx_interrupt()
if (use_ht_aggr) {
    start_idx = (seq_no >= blk_ack_ssn) ? 
                (seq_no - blk_ack_ssn) : 
                (seq_no + ((~blk_ack_ssn + 1) & 0x0FFF));
    tx_fail = (((blk_ack_bitmap >> start_idx) & 0x1) == 0);
    
    info->flags |= IEEE80211_TX_STAT_AMPDU;
    info->status.ampdu_len = 1;
    info->status.ampdu_ack_len = (tx_fail == true) ? 0 : 1;
}
```

**Queue Flow Control**

The driver stops mac80211 queues when FPGA FIFOs are full and wakes them when space becomes available:

```c
// Check for room in FPGA queue
dma_fifo_no_room_flag = tx_intf_api->TX_INTF_REG_S_AXIS_FIFO_NO_ROOM_read();
hw_queue_len = tx_intf_api->TX_INTF_REG_QUEUE_FIFO_DATA_COUNT_read();

if (((dma_fifo_no_room_flag >> i) & 1) == 0 && 
    (NUM_TX_BD - ((hw_queue_len >> (i*8)) & 0xFF)) >= RING_ROOM_THRESHOLD) {
    ieee80211_wake_queue(dev, prio);
}
```

Sources: [driver/sdr.c:661-849](), [driver/hw_def.h:36-133]()

## RX Interrupt Handling

The `openwifi_rx_interrupt()` function at [driver/sdr.c:464-659]() processes received packets from the FPGA.

**RX Interrupt Flow**

```mermaid
sequenceDiagram
    participant fpga as FPGA
    participant dma as DMA Engine
    participant buf as RX Cyclic Buffer
    participant irq as IRQ Handler
    participant rx_int as openwifi_rx_interrupt()
    participant mac as mac80211
    
    fpga->>dma: Write packet to memory
    dma->>buf: Fill buffer segment
    Note over buf: Header: tsft, rssi, len, rate<br/>Payload: WiFi packet<br/>Trailer: FCS status
    fpga->>irq: Trigger RX interrupt
    
    irq->>rx_int: Call handler
    
    loop For each filled buffer
        rx_int->>buf: Check pkt_exist_flag
        alt Packet present
            rx_int->>buf: Read packet metadata
            rx_int->>rx_int: Parse rate, length, RSSI
            rx_int->>rx_int: Check FCS status
            rx_int->>rx_int: Allocate skb
            rx_int->>rx_int: Copy packet data to skb
            rx_int->>rx_int: Fill ieee80211_rx_status
            rx_int->>mac: ieee80211_rx_irqsafe(skb)
            rx_int->>buf: Clear pkt_exist_flag
        end
    end
```

**RX Buffer Structure**

Each RX buffer segment contains:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 4 bytes | `tsft_low` | TSF timer low 32 bits |
| 4 | 4 bytes | `tsft_high` | TSF timer high 32 bits |
| 8 | 2 bytes | `rssi_half_db` | RSSI in 0.5 dB units |
| 10 | 2 bytes | `agc_status_and_pkt_exist_flag` | AGC gain + packet present flag |
| 12 | 2 bytes | `len` | Packet length |
| 14 | 2 bytes | `rate_idx` | Rate index + flags |
| 16 | len bytes | Packet data | WiFi frame |
| 16+len-1 | 1 byte | `fcs_ok` | FCS check result + sequence |

**Rate Index Decoding**

The 16-bit `rate_idx` field encodes multiple pieces of information:

```c
rate_idx = (*((u16*)(pdata_tmp + 14)));
ht_flag = ((rate_idx & 0x10) != 0);     // Bit 4: HT mode
short_gi = ((rate_idx & 0x20) != 0);    // Bit 5: Short GI
ht_aggr = (ht_flag & ((rate_idx & 0x40) != 0));      // Bit 6: Aggregation
ht_aggr_last = (ht_flag & ((rate_idx & 0x80) != 0)); // Bit 7: Last in AMPDU
phase_offset = (rate_idx >> 8);         // Bits 15:8: Phase offset
rate_idx = (rate_idx & 0x1F);           // Bits 4:0: Actual rate
```

**RSSI Calculation**

The driver converts raw RSSI values to dBm using frequency-dependent correction:

```c
// rssi_correction_lookup_table()
if (freq_MHz <= 2484) {
    rssi_correction = 153;  // 2.4 GHz correction
} else if (freq_MHz <= 5240) {
    rssi_correction = 145;  // Lower 5 GHz correction
} else {
    rssi_correction = 145;  // Higher 5 GHz correction
}

// rssi_half_db_to_rssi_dbm()
rssi_dbm = (rssi_half_db >> 1) - rssi_correction;
```

**Filling ieee80211_rx_status**

The driver populates the `rx_status` structure for mac80211:

```c
rx_status.antenna = priv->runtime_rx_ant_cfg;
rx_status.rate_idx = wifi_rate_table_mapping[rate_idx];
rx_status.signal = signal;  // RSSI in dBm
rx_status.freq = dev->conf.chandef.chan->center_freq;
rx_status.band = dev->conf.chandef.chan->band;
rx_status.mactime = ((u64)tsft_low) | (((u64)tsft_high) << 32);
rx_status.flag |= RX_FLAG_MACTIME_START;

if (!fcs_ok)
    rx_status.flag |= RX_FLAG_FAILED_FCS_CRC;

if (rate_idx <= 15)
    rx_status.encoding = RX_ENC_LEGACY;
else
    rx_status.encoding = RX_ENC_HT;

if (short_gi)
    rx_status.enc_flags |= RX_ENC_FLAG_SHORT_GI;
```

**Aggregation Handling**

For aggregated frames, the driver tracks AMPDU reference numbers:

```c
if (ht_aggr) {
    rx_status.ampdu_reference = priv->ampdu_reference;
    rx_status.flag |= RX_FLAG_AMPDU_DETAILS | RX_FLAG_AMPDU_LAST_KNOWN;
    if (ht_aggr_last)
        rx_status.flag |= RX_FLAG_AMPDU_IS_LAST;
}

// Increment reference for next AMPDU
if (ht_aggr_last)
    priv->ampdu_reference++;
```

Sources: [driver/sdr.c:464-659](), [driver/sdr.c:172-207]()

## RF Control and Channel Configuration

The driver interfaces with the AD9361 RF transceiver for frequency tuning and gain control. RF operations are abstracted through the `openwifi_rf_ops` structure.

**RF Operations Structure**

```c
struct openwifi_rf_ops {
    char *name;
    void (*set_chan)(struct ieee80211_hw *, struct ieee80211_conf *);
};

const struct openwifi_rf_ops ad9361_rf_ops = {
    .name = "ad9361",
    .set_chan = ad9361_rf_set_channel,
};
```

**Channel Configuration Flow**

```mermaid
sequenceDiagram
    participant mac as mac80211
    participant config as openwifi_config()
    participant rf as ad9361_rf_set_channel()
    participant clk as Linux Clock Framework
    participant ad9361 as AD9361 Driver
    participant priv as Driver State
    participant xpu as XPU Module
    
    mac->>config: Channel change request
    config->>rf: Set new frequency
    
    rf->>rf: Calculate TX/RX LO frequencies
    Note over rf: actual_tx_lo = freq - tx_offset<br/>actual_rx_lo = freq - rx_offset
    
    rf->>clk: clk_set_rate(TX_RFPLL)
    clk->>ad9361: Configure TX synthesizer
    
    rf->>clk: clk_set_rate(RX_RFPLL)
    clk->>ad9361: Configure RX synthesizer
    
    alt Frequency change > 100 MHz
        rf->>rf: ad9361_tx_calibration()
        Note over rf: TX quadrature calibration
    end
    
    rf->>rf: openwifi_rf_rx_update_after_tuning()
    rf->>priv: Update rssi_correction
    rf->>xpu: XPU_REG_LBT_TH_write()
    Note over xpu: Set LBT threshold for new frequency
    rf->>xpu: XPU_REG_BAND_CHANNEL_write()
    Note over xpu: Update band and channel info
```

**Frequency Offset Handling**

OpenWifi uses frequency offsets between the WiFi channel center and the LO frequency. This allows operating in modes like sub-20MHz channels:

```c
// Default offsets
priv->rx_freq_offset_to_lo_MHz = -10;  // RX LO at channel - 10 MHz
priv->tx_freq_offset_to_lo_MHz = -10;  // TX LO at channel - 10 MHz

// Calculate actual LO frequencies
actual_tx_lo = conf->chandef.chan->center_freq - priv->tx_freq_offset_to_lo_MHz;
actual_rx_lo = conf->chandef.chan->center_freq - priv->rx_freq_offset_to_lo_MHz;
```

**TX Calibration**

When frequency changes by more than 100 MHz, TX quadrature calibration is performed:

```c
// ad9361_tx_calibration()
u32 spi_disable = xpu_api->XPU_REG_SPI_DISABLE_read();
xpu_api->XPU_REG_SPI_DISABLE_write(1);  // Disable FPGA SPI temporarily

ad9361_do_calib_run(priv->ad9361_phy, TX_QUAD_CAL, 
                    (int)priv->ad9361_phy->state->last_tx_quad_cal_phase);

xpu_api->XPU_REG_SPI_DISABLE_write(spi_disable);  // Restore SPI state
```

**Dynamic RSSI Correction**

The driver adjusts RSSI correction based on frequency:

```c
// rssi_correction_lookup_table()
int rssi_correction;

if (freq_MHz < 2412) {
    rssi_correction = 153;
} else if (freq_MHz <= 2484) {
    rssi_correction = 153;  // 2.4 GHz band
} else if (freq_MHz <= 5240) {
    rssi_correction = 145;  // Lower 5 GHz
} else if (freq_MHz <= 5320) {
    rssi_correction = 145;
} else {
    rssi_correction = 145;  // Upper 5 GHz
}
```

**LBT Threshold Configuration**

The Listen-Before-Talk threshold is updated for the new frequency:

```c
// In openwifi_rf_rx_update_after_tuning()
auto_lbt_th = rssi_dbm_to_rssi_half_db(-62, priv->rssi_correction);
static_lbt_th = rssi_dbm_to_rssi_half_db(
    -(priv->drv_xpu_reg_val[DRV_XPU_REG_IDX_LBT_TH]), 
    priv->rssi_correction
);

fpga_lbt_th = (priv->drv_xpu_reg_val[DRV_XPU_REG_IDX_LBT_TH] == 0) ? 
              auto_lbt_th : static_lbt_th;

xpu_api->XPU_REG_LBT_TH_write(fpga_lbt_th);
```

Sources: [driver/sdr.c:261-302](), [driver/sdr.c:209-228](), [driver/sdr.c:230-253](), [driver/sdr.h:24-30]()

## Control Interface via nl80211 Testmode

The driver provides a control interface through nl80211 testmode commands, allowing userspace tools like `sdrctl` to configure driver behavior and access FPGA registers.

**Testmode Command Structure**

```mermaid
graph LR
    subgraph "Userspace"
        sdrctl["sdrctl utility"]
    end
    
    subgraph "Kernel"
        nl80211["nl80211"]
        testmode["testmode interface"]
        handler["openwifi_testmode_cmd()"]
    end
    
    subgraph "Register Categories"
        rf["RF Registers<br/>(TX att, RX gain, freq)"]
        drv_xpu["Driver XPU Registers<br/>(LBT threshold, git rev)"]
        drv_tx["Driver TX Registers<br/>(Rate override, ant cfg)"]
        drv_rx["Driver RX Registers<br/>(Demod threshold, ant cfg)"]
        hw_xpu["Hardware XPU Registers<br/>(FPGA MAC control)"]
        hw_tx["Hardware TX Registers<br/>(FPGA TX interface)"]
        hw_rx["Hardware RX Registers<br/>(FPGA RX interface)"]
    end
    
    sdrctl -->|NL80211_CMD_TESTMODE| nl80211
    nl80211 --> testmode
    testmode --> handler
    
    handler --> rf
    handler --> drv_xpu
    handler --> drv_tx
    handler --> drv_rx
    handler --> hw_xpu
    handler --> hw_tx
    handler --> hw_rx
```

**Register Categories**

The testmode interface organizes registers into categories defined by `enum sdrctl_reg_cat` in [driver/sdr.h:81-92]():

| Category | Access | Purpose |
|----------|--------|---------|
| `SDRCTL_REG_CAT_RF` | Driver code | RF transceiver control (frequency, gain, attenuation) |
| `SDRCTL_REG_CAT_DRV_XPU` | Driver state | Driver-managed XPU parameters (LBT threshold) |
| `SDRCTL_REG_CAT_DRV_TX` | Driver state | Driver-managed TX parameters (rate override) |
| `SDRCTL_REG_CAT_DRV_RX` | Driver state | Driver-managed RX parameters (demod threshold) |
| `SDRCTL_REG_CAT_XPU` | FPGA register | Direct XPU hardware register access |
| `SDRCTL_REG_CAT_TX_INTF` | FPGA register | Direct TX interface register access |
| `SDRCTL_REG_CAT_RX_INTF` | FPGA register | Direct RX interface register access |
| `SDRCTL_REG_CAT_TX` | FPGA register | Direct openofdm_tx register access |
| `SDRCTL_REG_CAT_RX` | FPGA register | Direct openofdm_rx register access |

**Command Processing**

The `openwifi_testmode_cmd()` function at [driver/sdrctl_intf.c]() parses commands from userspace:

```c
// Extract register category and index
reg_cat = (u8)((msg_from_user >> 24) & 0xFF);
reg_idx = (u8)((msg_from_user >> 16) & 0xFF);
reg_val = (u32)(msg_from_user & 0xFFFF);

switch (reg_cat) {
    case SDRCTL_REG_CAT_RF:
        // Handle RF control (TX att, RX gain, frequency tuning)
        break;
    case SDRCTL_REG_CAT_DRV_XPU:
        // Handle driver XPU registers
        break;
    case SDRCTL_REG_CAT_XPU:
        // Direct FPGA XPU register access
        xpu_api->XPU_REG_*_read/write();
        break;
    // ... other categories
}
```

**Example: Setting TX Attenuation**

```bash
# Set TX attenuation to 10 dB (10000 mdB)
sdrctl dev wlan0 set reg rf 0 10000

# This translates to:
# reg_cat = SDRCTL_REG_CAT_RF (1)
# reg_idx = RF_TX_REG_IDX_ATT (0)
# reg_val = 10000
```

The driver handles this by calling AD9361 driver functions:

```c
case RF_TX_REG_IDX_ATT:
    priv->rf_reg_val[RF_TX_REG_IDX_ATT] = reg_val;
    ad9361_set_tx_atten(priv->ad9361_phy, reg_val, 
                        true, true, true);
    break;
```

**Driver-Managed vs. Direct Register Access**

- **Driver-managed registers** (`DRV_*` categories): Stored in `priv->drv_*_reg_val[]` arrays and influence driver behavior
- **Direct register access** (hardware categories): Directly read/write FPGA registers via component driver APIs

This separation allows the driver to intercept and validate certain configurations while providing low-level access for debugging and research.

Sources: [driver/sdr.h:81-115](), [driver/sdrctl_intf.c:1-100]()

## Driver Initialization and Lifecycle

The driver lifecycle consists of probe, start/stop operations, and cleanup.

**Probe Sequence**

```mermaid
sequenceDiagram
    participant kern as Kernel
    participant probe as openwifi_dev_probe()
    participant mac as mac80211
    participant priv as openwifi_priv
    participant comp as Component Drivers
    participant hw as FPGA Hardware
    
    kern->>probe: Platform device detected
    
    Note over probe: Allocate ieee80211_hw + openwifi_priv
    probe->>mac: ieee80211_alloc_hw(sizeof(openwifi_priv))
    mac-->>probe: hw pointer
    
    Note over probe: Configure hardware capabilities
    probe->>probe: Set supported bands, rates, channels
    probe->>probe: Set IEEE80211_HW_* flags
    probe->>probe: Set wiphy parameters
    
    Note over probe: Obtain DMA channels
    probe->>kern: dma_request_slave_channel("tx_dma_mm2s")
    probe->>kern: dma_request_slave_channel("rx_dma_s2mm")
    
    Note over probe: Setup RF interface
    probe->>priv: Get AD9361 SPI device
    probe->>priv: ad9361_spi_to_phy()
    
    Note over probe: Initialize memory structures
    probe->>priv: openwifi_init_tx_ring() for each queue
    probe->>priv: openwifi_init_rx_ring()
    
    Note over probe: Register with mac80211
    probe->>mac: ieee80211_register_hw(hw)
    mac-->>probe: Success
    
    Note over probe: Component drivers already probed separately
```

**Start/Stop Operations**

The `openwifi_start()` and `openwifi_stop()` functions control hardware operation:

```c
// openwifi_start() - Called when interface is brought up
static int openwifi_start(struct ieee80211_hw *dev) {
    // 1. Initialize component driver hardware
    xpu_api->hw_init(priv->xpu_cfg);
    tx_intf_api->hw_init(priv->tx_intf_cfg, ...);
    rx_intf_api->hw_init(priv->rx_intf_cfg, ...);
    openofdm_tx_api->hw_init(priv->openofdm_tx_cfg);
    openofdm_rx_api->hw_init(priv->openofdm_rx_cfg);
    
    // 2. Setup DMA
    rx_dma_setup(dev);
    
    // 3. Request interrupts
    request_irq(priv->irq_rx, openwifi_rx_interrupt, ...);
    request_irq(priv->irq_tx, openwifi_tx_interrupt, ...);
    
    // 4. Enable RF
    ad9361_tx_mute(priv->ad9361_phy, 0);
    
    return 0;
}

// openwifi_stop() - Called when interface is brought down
static void openwifi_stop(struct ieee80211_hw *dev) {
    // 1. Mute RF
    ad9361_tx_mute(priv->ad9361_phy, 1);
    
    // 2. Free interrupts
    free_irq(priv->irq_tx, dev);
    free_irq(priv->irq_rx, dev);
    
    // 3. Stop DMA
    dmaengine_terminate_all(priv->rx_chan);
    dmaengine_terminate_all(priv->tx_chan);
    
    // 4. Reset hardware modules
    xpu_api->XPU_REG_MULTI_RST_write(...);
    // ... reset other modules
}
```

**Module Load Order**

The OpenWifi system requires modules to be loaded in a specific order:

1. `xpu.ko` - MAC controller driver
2. `tx_intf.ko` - TX interface driver  
3. `rx_intf.ko` - RX interface driver
4. `openofdm_tx.ko` - TX OFDM driver
5. `openofdm_rx.ko` - RX OFDM driver
6. `sdr.ko` - Main driver (depends on all component drivers)

This order ensures component driver APIs are available when `sdr.ko` initializes. The `wgd.sh` script handles proper module loading and unloading.

Sources: [driver/sdr.c:1912-2200]()

## Summary

The OpenWifi SDR driver provides a complete implementation of the Linux mac80211 interface using a modular architecture of component drivers. The driver manages the data flow between the Linux networking stack and the SDR hardware, handling complex operations such as packet processing, DMA transfers, and RF configuration. The component-based approach allows for clean separation of concerns and modular development of the Wi-Fi processing chain.

Sources: [driver/sdr.c:1-80](driver/sdr.c:1-80), [driver/sdr.h:5-40](driver/sdr.h:5-40)

---

# Page: FPGA Module Design

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [driver/openofdm_rx/openofdm_rx.c](driver/openofdm_rx/openofdm_rx.c)
- [driver/openofdm_tx/openofdm_tx.c](driver/openofdm_tx/openofdm_tx.c)
- [driver/rx_intf/rx_intf.c](driver/rx_intf/rx_intf.c)
- [driver/xilinx_dma/README.md](driver/xilinx_dma/README.md)
- [user_space/sdrctl_src/nl80211.h](user_space/sdrctl_src/nl80211.h)
- [user_space/sdrctl_src/sdrctl.h](user_space/sdrctl_src/sdrctl.h)

</details>



This page explains how OpenWifi integrates with FPGA hardware platforms and the Analog Devices Linux kernel to create a fully functional Wi-Fi system. It covers the hardware architecture, device tree integration, DMA transfers, and RF transceiver interfacing. For information about the software architecture and driver implementation, see [System Architecture](#2) and [SDR Driver Architecture](#2.1).

## Hardware Platform Overview

OpenWifi implements a hybrid hardware/software approach where time-critical Wi-Fi functions are implemented in FPGA hardware while higher-level protocol handling is managed in software. This design provides maximum flexibility for research and development while maintaining real-time performance.

The system supports the following hardware platforms:

| FPGA Board | RF Frontend | Key Features |
|------------|------------|--------------|
| ZC706 | FMCOMMS2/3/4 | High performance, dual-core ARM, large FPGA |
| ZedBoard | FMCOMMS2/3/4 | Lower cost, smaller FPGA |
| ZCU102 | FMCS2 | Latest generation, quad-core ARM, larger FPGA |

The following diagram illustrates the hardware integration architecture:

```mermaid
graph TD
    subgraph "Linux User Space"
        drivers["OpenWifi Drivers"]
        tools["Control & Capture Tools"]
    end
    
    subgraph "Linux Kernel Space"
        mac80211["Linux mac80211 Subsystem"]
        sdr_driver["sdr.c (Main Driver)"]
        xilinx_dma["xilinx_dma.ko (DMA Driver)"]
    end
    
    subgraph "FPGA Hardware"
        tx_intf["tx_intf (TX Interface)"]
        rx_intf["rx_intf (RX Interface)"]
        openofdm_tx["openofdm_tx (Modulation)"]
        openofdm_rx["openofdm_rx (Demodulation)"]
        xpu["xpu (MAC Functions)"]
        side_ch["side_ch (CSI/IQ Capture)"]
    end
    
    subgraph "RF Hardware"
        ad9361["AD9361 RF Transceiver"]
        antennas["Antennas"]
    end
    
    mac80211 <--> sdr_driver
    drivers --> sdr_driver
    tools --> side_ch
    
    sdr_driver <--> xilinx_dma
    xilinx_dma <--> tx_intf
    xilinx_dma <--> rx_intf
    xilinx_dma <--> side_ch
    
    tx_intf --> openofdm_tx
    rx_intf <-- openofdm_rx
    
    openofdm_tx --> ad9361
    ad9361 --> openofdm_rx
    
    ad9361 <--> antennas
    
    xpu <--> tx_intf
    xpu <--> rx_intf
```

Sources: `.gitmodules`, `kernel_boot/boards/zcu102_fmcs2/system.dtb`

## ADI Linux Kernel Integration

OpenWifi uses the Analog Devices Linux kernel to provide hardware support for the AD9361 RF transceiver. The project includes two versions of the ADI Linux kernel as Git submodules:

```
[submodule "adi-linux"]
	path = adi-linux
	url = https://github.com/analogdevicesinc/linux.git
[submodule "adi-linux-64"]
	path = adi-linux-64
	url = https://github.com/analogdevicesinc/linux.git
```

- `adi-linux`: Used for 32-bit systems
- `adi-linux-64`: Used for 64-bit systems

The ADI Linux kernel is a modified version of the standard Linux kernel that includes additional drivers and functionality specifically designed to work with Analog Devices hardware. It provides the necessary interface for configuring the AD9361 RF transceiver parameters such as frequency, bandwidth, sampling rate, and gain settings.

Sources: `.gitmodules`

## Device Tree Integration

Hardware components in OpenWifi are represented in the Linux device tree, which describes the hardware layout to the kernel. The following diagram shows the key components and their relationships in the device tree:

```mermaid
graph TD
    root["Root Node"]
    fpga["fpga-axi@0"]
    sdr["sdr (OpenWifi Node)"]
    dma1["dma@a0000000 (RX/TX DMA)"]
    dma2["dma@a0010000 (Side Channel DMA)"]
    tx["tx_intf@a0060000"]
    rx["rx_intf@a0040000"]
    ofdm_tx["openofdm_tx@a0030000"]
    ofdm_rx["openofdm_rx@a0020000"]
    xpu["xpu@a0070000"]
    side_ch["side_ch@a0050000"]
    ad9361["cf-ad9361-lpc@99020000"]
    
    root --> fpga
    fpga --> sdr
    fpga --> dma1
    fpga --> dma2
    fpga --> tx
    fpga --> rx
    fpga --> ofdm_tx
    fpga --> ofdm_rx
    fpga --> xpu
    fpga --> side_ch
    fpga --> ad9361
    
    sdr -.- rx_dma["rx_dma_s2mm"]
    sdr -.- tx_dma["tx_dma_mm2s"]
    rx_dma --- dma1
    tx_dma --- dma1
```

The device tree binary (DTB) file (e.g., `kernel_boot/boards/zcu102_fmcs2/system.dtb`) contains the hardware description that the Linux kernel uses to initialize and configure hardware components. Each component is assigned a specific address range, interrupt lines, and configuration parameters.

Sources: `kernel_boot/boards/zcu102_fmcs2/system.dtb`

## DMA Integration

The OpenWifi system uses Direct Memory Access (DMA) to efficiently transfer data between the Linux kernel and FPGA hardware without CPU intervention. As noted in the Xilinx DMA driver documentation:

```
We don't maintain our own (modified) xilinx dma driver anymore! The original xilinx dma driver in the Linux kernel tree can be used.
```

The standard Xilinx DMA driver in the Linux kernel provides the interface between software and hardware components. The DMA controller handles two main data paths:

1. TX Path: Data from kernel memory to FPGA TX interface
2. RX Path: Data from FPGA RX interface to kernel memory

Additionally, a separate DMA channel is used for the side channel (CSI/IQ capture) functionality.

The following diagram illustrates the DMA data flow:

```mermaid
sequenceDiagram
    participant SW as "Kernel Driver"
    participant DMA as "Xilinx DMA"
    participant TX as "TX Interface"
    participant RX as "RX Interface"
    participant RF as "AD9361 RF"
    
    Note over SW,RF: Transmit Path
    SW->>DMA: Prepare TX descriptors
    SW->>DMA: Start TX DMA transfer
    DMA->>TX: Transfer packet data
    TX->>RF: Process and send to RF
    
    Note over SW,RF: Receive Path
    RF->>RX: Receive signal
    RX->>DMA: Trigger DMA transfer
    DMA->>SW: Transfer received data
    SW->>SW: Process received packet
```

Sources: `driver/xilinx_dma/README.md`

## FPGA Components

The FPGA implementation includes several hardware components that work together to implement the IEEE 802.11 PHY and low-level MAC functionality:

### TX Path Components

- **TX Interface (`tx_intf`)**: Manages transmit queues, packet scheduling, and interfaces with the DMA system. It handles IEEE 802.11 specific timing requirements and prepares data for the modulator.

- **OFDM TX (`openofdm_tx`)**: Implements the OFDM modulation defined in the IEEE 802.11 standard, including scrambling, encoding, interleaving, mapping, and IFFT processing.

### RX Path Components

- **OFDM RX (`openofdm_rx`)**: Implements OFDM demodulation for IEEE 802.11 signals, including synchronization, channel estimation, FFT processing, de-mapping, de-interleaving, and decoding.

- **RX Interface (`rx_intf`)**: Processes demodulated data, detects valid packets, and prepares them for DMA transfer to the kernel. It also manages receive timestamps and other metadata.

### MAC Components

- **XPU (MAC Processing Unit)**: Implements time-critical MAC functions in hardware, including:
  - Timing synchronization
  - ACK generation and validation
  - NAV (Network Allocation Vector) management
  - CSMA/CA timing and backoff

### Utility Components

- **Side Channel (`side_ch`)**: Captures and processes Channel State Information (CSI) and In-phase/Quadrature (IQ) samples for research applications, such as sensing and localization.

Sources: `kernel_boot/boards/zcu102_fmcs2/system.dtb`

## RF Transceiver Integration

The AD9361 RF transceiver serves as the radio frontend for OpenWifi, performing the conversion between digital baseband signals and analog RF signals. The transceiver is configured and controlled via the ADI Linux kernel drivers.

The AD9361 offers:
- Frequency range: 70 MHz to 6 GHz
- Bandwidth: Up to 56 MHz
- Dual transmit and receive channels
- Integrated synthesizers and filters

The transceiver interfaces with the FPGA via high-speed digital interfaces:
- I/Q data interface for transmit and receive samples
- Control interface for configuration

The configuration parameters for the AD9361 are specified in the device tree under the `cf-ad9361-lpc@99020000` node, including:
- Clock frequencies
- Filter settings
- Gain control modes
- Interface settings

Sources: `kernel_boot/boards/zcu102_fmcs2/system.dtb`, `.gitmodules`

## Data Flow

The complete data flow through the system follows two main paths:

### TX Path (Transmit)

1. User application sends data through the Linux mac80211 interface
2. The OpenWifi SDR driver (`sdr.c`) formats the data and prepares DMA descriptors
3. Xilinx DMA transfers the data to the TX interface in FPGA
4. TX interface queues the packet and schedules transmission based on MAC protocol timing
5. When transmission time arrives, data is sent to the OFDM TX modulator
6. Modulated digital samples are sent to the AD9361 RF transceiver
7. AD9361 converts digital baseband signals to analog RF and transmits through antenna

### RX Path (Receive)

1. AD9361 receives RF signals through antenna and converts to digital baseband
2. Digital samples are sent to the OFDM RX demodulator
3. Demodulator processes the signal and extracts the packet data
4. RX interface validates the packet and prepares it for DMA transfer
5. Xilinx DMA transfers the packet data to kernel memory
6. OpenWifi SDR driver processes the packet and metadata
7. Received data is passed to the Linux mac80211 subsystem and then to user applications

### Side Channel Path (Research Data)

1. RX interface sends raw IQ samples or Channel State Information to the side channel component
2. Side channel component processes and buffers the data
3. DMA transfers the research data to kernel memory
4. User applications can access this data through the `side_ch_ctl` interface for analysis

Sources: `driver/xilinx_dma/README.md`, `kernel_boot/boards/zcu102_fmcs2/system.dtb`

## Hardware-Software Interface

The hardware-software interface is primarily defined by memory-mapped registers and DMA buffer descriptors:

| Component | Interface Type | Description |
|-----------|---------------|-------------|
| TX Interface | Memory-mapped registers | Configure TX parameters, queue control |
| RX Interface | Memory-mapped registers | Configure RX parameters, statistics |
| XPU | Memory-mapped registers | MAC timing configuration, control |
| Side Channel | Memory-mapped registers | Data capture configuration |
| DMA | Buffer descriptors | Define memory regions for transfer |

The driver uses these interfaces to control hardware behavior, configure parameters, and monitor status. The FPGA hardware generates interrupts to notify the software of events such as packet reception or transmission completion.

## Conclusion

The hardware integration in OpenWifi combines FPGA programmable logic with the AD9361 RF transceiver to create a flexible research platform that implements IEEE 802.11 Wi-Fi functionality. By dividing functionality between hardware and software, OpenWifi achieves both real-time performance for critical operations and flexibility for research and development.

For more information on the software architecture that interfaces with this hardware, see [SDR Driver Architecture](#2.1).

---

# Page: RF Frontend Integration

# RF Frontend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [driver/hw_def.h](driver/hw_def.h)
- [driver/sdr.c](driver/sdr.c)
- [driver/sdr.h](driver/sdr.h)
- [driver/tx_intf/tx_intf.c](driver/tx_intf/tx_intf.c)
- [driver/xpu/xpu.c](driver/xpu/xpu.c)
- [kernel_boot/ad9361.patch](kernel_boot/ad9361.patch)
- [kernel_boot/ad9361_conv.patch](kernel_boot/ad9361_conv.patch)
- [kernel_boot/ad9361_private.patch](kernel_boot/ad9361_private.patch)
- [kernel_boot/axi_hdmi_crtc.patch](kernel_boot/axi_hdmi_crtc.patch)
- [kernel_boot/kernel_patch_readme.md](kernel_boot/kernel_patch_readme.md)
- [user_space/prepare_kernel.sh](user_space/prepare_kernel.sh)

</details>



## Purpose and Scope

This document describes the integration of the AD9361 RF transceiver with the OpenWiFi system, including frequency tuning, gain control, calibration procedures, and kernel-level modifications. The AD9361 is a wideband RF transceiver (70 MHz to 6 GHz) that provides the physical radio interface for OpenWiFi.

For FPGA PHY layer processing, see [FPGA Module Design](#2.2). For higher-level driver architecture, see [Linux Driver Architecture](#2.1).

**Sources:** [driver/sdr.c:1-303](), [driver/hw_def.h:1-465]()

## AD9361 Transceiver Architecture

The AD9361 RF transceiver provides dual-channel transmit and receive capabilities. OpenWiFi interfaces with the AD9361 through multiple layers: the ADI kernel driver (`adi-linux`), kernel patches that expose internal APIs, and the OpenWiFi driver that orchestrates RF operations.

```mermaid
graph TB
    subgraph "OpenWiFi Driver (sdr.ko)"
        RFOps["openwifi_rf_ops<br/>ad9361_rf_ops"]
        SetChan["ad9361_rf_set_channel()"]
        TxCal["ad9361_tx_calibration()"]
        RxUpdate["openwifi_rf_rx_update_after_tuning()"]
        RSSICorr["rssi_correction_lookup_table()"]
    end
    
    subgraph "Exposed AD9361 APIs (via patches)"
        SetAtten["ad9361_set_tx_atten()"]
        GetAtten["ad9361_get_tx_atten()"]
        DoCalib["ad9361_do_calib_run()"]
        CtrlOuts["ad9361_ctrl_outs_setup()"]
        TxMute["ad9361_tx_mute()"]
    end
    
    subgraph "AD9361 Kernel Driver (adi-linux)"
        AD9361Phy["ad9361_rf_phy<br/>Main chip structure"]
        ClockAPI["Linux Clock API<br/>TX_RFPLL, RX_RFPLL"]
        SPICtrl["SPI Control<br/>Register access"]
    end
    
    subgraph "Hardware"
        AD9361Chip["AD9361 Chip<br/>70 MHz - 6 GHz"]
        TXLO["TX LO Synthesizer"]
        RXLO["RX LO Synthesizer"]
        TXPath["TX Path<br/>Attenuator, Filters"]
        RXPath["RX Path<br/>AGC, Filters"]
    end
    
    RFOps --> SetChan
    SetChan --> TxCal
    SetChan --> RxUpdate
    RxUpdate --> RSSICorr
    
    SetChan --> ClockAPI
    TxCal --> DoCalib
    SetChan --> SetAtten
    
    ClockAPI --> AD9361Phy
    DoCalib --> AD9361Phy
    SetAtten --> SPICtrl
    CtrlOuts --> SPICtrl
    
    AD9361Phy --> AD9361Chip
    SPICtrl --> AD9361Chip
    
    AD9361Chip --> TXLO
    AD9361Chip --> RXLO
    AD9361Chip --> TXPath
    AD9361Chip --> RXPath
```

**Key Data Structures:**

| Structure | Location | Purpose |
|-----------|----------|---------|
| `openwifi_rf_ops` | [driver/sdr.h:24-30]() | RF operations interface |
| `ad9361_rf_phy` | ADI driver | Main AD9361 chip state |
| `ad9361_rf_phy_state` | ADI driver | Detailed PHY state |
| `ctrl_outs_control` | ADI driver | Control output configuration |

**Sources:** [driver/sdr.c:49-78](), [driver/sdr.c:304-319](), [driver/sdr.h:24-30]()

## Frequency Control and Tuning

Frequency tuning is performed by configuring the TX and RX local oscillator (LO) frequencies independently. OpenWiFi supports frequency offsets to enable sub-20 MHz channel operations and OFDMA.

### Frequency Configuration

The actual LO frequencies differ from the channel center frequency by configurable offsets:

```mermaid
graph LR
    ChanFreq["Channel Center<br/>Frequency<br/>(e.g., 2437 MHz)"]
    TxOffset["tx_freq_offset_to_lo_MHz<br/>(e.g., -10 MHz)"]
    RxOffset["rx_freq_offset_to_lo_MHz<br/>(e.g., -10 MHz)"]
    TxLO["TX LO Frequency<br/>actual_tx_lo"]
    RxLO["RX LO Frequency<br/>actual_rx_lo"]
    
    ChanFreq --> TxLO
    TxOffset --> TxLO
    ChanFreq --> RxLO
    RxOffset --> RxLO
```

### Frequency Tuning Sequence

The `ad9361_rf_set_channel()` function orchestrates frequency changes:

```mermaid
sequenceDiagram
    participant Mac80211
    participant SetChan as ad9361_rf_set_channel()
    participant ClkAPI as Linux Clock API
    participant TxCal as ad9361_tx_calibration()
    participant RxUpdate as openwifi_rf_rx_update_after_tuning()
    participant XPU as XPU Hardware
    
    Mac80211->>SetChan: config->chandef.chan->center_freq
    SetChan->>SetChan: Calculate actual_tx_lo<br/>= center_freq - tx_freq_offset_to_lo_MHz
    SetChan->>SetChan: Calculate actual_rx_lo<br/>= center_freq - rx_freq_offset_to_lo_MHz
    SetChan->>SetChan: Check if frequency changed
    
    alt Frequency Changed
        SetChan->>ClkAPI: clk_set_rate(TX_RFPLL, actual_tx_lo)
        ClkAPI-->>SetChan: TX LO tuned
        SetChan->>ClkAPI: clk_set_rate(RX_RFPLL, actual_rx_lo)
        ClkAPI-->>SetChan: RX LO tuned
        
        SetChan->>SetChan: Calculate diff_tx_lo
        
        alt diff_tx_lo > 100 MHz
            SetChan->>TxCal: Run TX quadrature calibration
            TxCal->>TxCal: Disable FPGA SPI (XPU_REG_SPI_DISABLE)
            TxCal->>TxCal: ad9361_do_calib_run(TX_QUAD_CAL)
            TxCal->>TxCal: Restore FPGA SPI state
        end
        
        SetChan->>RxUpdate: Update RX parameters
        RxUpdate->>RxUpdate: rssi_correction = rssi_correction_lookup_table()
        RxUpdate->>RxUpdate: Calculate LBT threshold
        RxUpdate->>RxUpdate: Calculate receiver RSSI threshold
        RxUpdate->>XPU: XPU_REG_LBT_TH_write()
        RxUpdate->>XPU: XPU_REG_BAND_CHANNEL_write()
    end
```

**Implementation Details:**

The TX LO and RX LO are tuned using the Linux clock framework:

```
clk_set_rate(priv->ad9361_phy->clks[TX_RFPLL], (1000000ull * actual_tx_lo) >> 1);
clk_set_rate(priv->ad9361_phy->clks[RX_RFPLL], (1000000ull * actual_rx_lo) >> 1);
```

The division by 2 (`>> 1`) is required because the AD9361 internally doubles the synthesizer frequency.

**Band Detection:**

| Frequency Range | Band Identifier |
|-----------------|-----------------|
| < 3822 MHz | `BAND_2_4GHZ` |
| ≥ 3822 MHz | `BAND_5_8GHZ` |

The threshold of 3822 MHz is `(5160 + 2484) / 2` to properly classify edge cases.

**Sources:** [driver/sdr.c:261-302](), [driver/sdr.c:177-185](), [driver/hw_def.h:21-33]()

## TX Gain Control and Attenuation

TX power is controlled through the AD9361's digital attenuator, which provides fine-grained power control from 0 to ~90 dB attenuation in 0.25 dB steps (millibel units).

### TX Attenuation Configuration

```mermaid
graph TB
    InitAtt["init_tx_att<br/>Module Parameter<br/>(millibel units)"]
    RFKill["rfkill Interface<br/>Radio On/Off"]
    UserCtl["User Control<br/>via sdrctl"]
    
    SetAtten["ad9361_set_tx_atten()<br/>Exposed API"]
    GetAtten["ad9361_get_tx_atten()<br/>Exposed API"]
    
    AD9361Reg["AD9361 SPI Registers<br/>TX1/TX2 Attenuation"]
    
    AntCfg["Antenna Configuration<br/>tx_intf_cfg"]
    
    InitAtt --> SetAtten
    RFKill --> SetAtten
    UserCtl --> SetAtten
    
    SetAtten --> AntCfg
    AntCfg --> AD9361Reg
    
    AD9361Reg --> GetAtten
    GetAtten --> RFKill
```

### Antenna Selection

The system selects which AD9361 TX channel to control based on antenna configuration:

| TX Interface Mode | AD9361 TX Channel |
|-------------------|-------------------|
| `TX_INTF_BW_20MHZ_AT_0MHZ_ANT0` | TX1 |
| `TX_INTF_BW_20MHZ_AT_N_10MHZ_ANT0` | TX1 |
| `TX_INTF_BW_20MHZ_AT_0MHZ_ANT_BOTH` | TX1 & TX2 |
| Other modes | TX2 |

### RFKill Integration

Radio enable/disable status is determined by TX attenuation level:

```c
if (reg < AD9361_RADIO_OFF_TX_ATT)  // 89750 millidB
    return true;  // Radio ON
return false;     // Radio OFF
```

**Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `AD9361_RADIO_OFF_TX_ATT` | 89750 mdB (~90 dB) | TX attenuation for radio off |
| `AD9361_RADIO_ON_TX_ATT` | 0 mdB | Default TX attenuation for radio on |

**Sources:** [driver/sdr.c:126-163](), [driver/sdr.h:150-155](), [driver/hw_def.h:150-154]()

## RX Gain Control and AGC

RX gain is managed through the AD9361's Automatic Gain Control (AGC) system. OpenWiFi configures AGC parameters and monitors RSSI for packet detection and channel assessment.

### RSSI Correction and Calibration

RSSI values from the AD9361 require frequency-dependent correction for accurate power measurements:

```mermaid
graph TB
    RawRSSI["Raw RSSI<br/>from AD9361<br/>(half-dB units)"]
    
    Lookup["rssi_correction_lookup_table()<br/>Frequency-dependent correction"]
    
    Correction["RSSI Correction Value<br/>(dB)"]
    
    Convert["rssi_half_db_to_rssi_dbm()<br/>Convert to dBm"]
    
    FinalRSSI["Final RSSI<br/>(dBm)"]
    
    LBTTh["LBT Threshold<br/>XPU_REG_LBT_TH"]
    
    RxTh["Receiver Threshold<br/>OPENOFDM_RX_REG_POWER_THRES"]
    
    RawRSSI --> Lookup
    Lookup --> Correction
    RawRSSI --> Convert
    Correction --> Convert
    Convert --> FinalRSSI
    
    Correction --> LBTTh
    Correction --> RxTh
```

**RSSI Correction Table:**

| Frequency Range | Correction (dB) | Notes |
|----------------|-----------------|-------|
| < 2412 MHz | 153 | Below WiFi 2.4 GHz band |
| 2412-2484 MHz | 153 | WiFi 2.4 GHz channels 1-14 |
| 2484-3822 MHz | 153 | Transition range |
| 3822-5240 MHz | 145 | WiFi 5 GHz low band |
| 5240-5320 MHz | 145 | WiFi 5 GHz mid band |
| > 5320 MHz | 145 | WiFi 5 GHz high band |

**RSSI Conversion:**

```c
// Half-dB units to dBm
rssi_dbm = (rssi_half_db >> 1) - rssi_correction;

// dBm to half-dB units  
rssi_half_db = (rssi_correction + rssi_dbm) << 1;
```

### AGC Configuration

The kernel patch adds digital saturation overrange detection support:

```diff
+  ad9361_of_get_bool(iodev, np, "adi,fagc-dig-sat-ovrg-enable",
+      &pdata->gain_ctrl.f_agc_dig_sat_ovrg_en);
```

This enables the AGC to reduce gain when digital saturation is detected, preventing signal clipping.

**Sources:** [driver/sdr.c:172-253](), [driver/sdr.c:451-462](), [kernel_boot/ad9361.patch:33-41]()

## RF Calibration Procedures

The AD9361 requires periodic calibration to maintain optimal TX/RX performance, particularly after large frequency changes.

### TX Quadrature Calibration

TX quadrature calibration corrects IQ imbalance in the transmit path:

```mermaid
sequenceDiagram
    participant Driver as sdr.ko
    participant XPU as XPU Module
    participant CalibAPI as ad9361_do_calib_run()
    participant AD9361 as AD9361 Chip
    
    Driver->>Driver: Calculate diff_tx_lo<br/>(current vs last calibration)
    
    alt diff_tx_lo > 100 MHz
        Driver->>XPU: XPU_REG_SPI_DISABLE_read()
        XPU-->>Driver: Current SPI state
        
        Driver->>XPU: XPU_REG_SPI_DISABLE_write(1)
        Note over XPU: Disable FPGA SPI<br/>to prevent conflicts
        
        Driver->>CalibAPI: ad9361_do_calib_run(TX_QUAD_CAL)
        CalibAPI->>AD9361: Configure calibration
        AD9361->>AD9361: Run TX quad calibration
        AD9361-->>CalibAPI: Calibration complete
        CalibAPI-->>Driver: Result
        
        Driver->>XPU: XPU_REG_SPI_DISABLE_write(original_state)
        Note over XPU: Restore FPGA SPI state
        
        Driver->>Driver: Update last_tx_quad_cal_lo
    end
```

**Calibration Trigger Conditions:**

| Condition | Action |
|-----------|--------|
| Frequency change > 100 MHz | Run TX quadrature calibration |
| Frequency change ≤ 100 MHz | Skip calibration (use existing) |

**Critical: SPI Arbitration**

The FPGA's XPU module shares SPI access with the ARM CPU. During calibration, the FPGA SPI must be disabled to prevent bus conflicts:

```c
spi_disable = xpu_api->XPU_REG_SPI_DISABLE_read();  // Backup
xpu_api->XPU_REG_SPI_DISABLE_write(1);              // Disable FPGA SPI
ad9361_do_calib_run(priv->ad9361_phy, TX_QUAD_CAL, ...);
xpu_api->XPU_REG_SPI_DISABLE_write(spi_disable);    // Restore
```

**Sources:** [driver/sdr.c:209-228](), [driver/sdr.c:295-297](), [driver/xpu/xpu.c:219-222]()

## Kernel Integration and Patches

OpenWiFi requires modifications to the ADI Linux kernel driver to expose internal AD9361 APIs for direct control.

### Applied Kernel Patches

```mermaid
graph TB
    subgraph "Patch Files"
        P1["ad9361.patch<br/>Expose TX/RX APIs"]
        P2["ad9361_private.patch<br/>AGC configuration"]
        P3["ad9361_conv.patch<br/>LVDS timing"]
        P4["axi_hdmi_crtc.patch<br/>DMA compatibility"]
    end
    
    subgraph "ADI Kernel Driver"
        AD9361C["drivers/iio/adc/ad9361.c"]
        AD9361P["drivers/iio/adc/ad9361_private.h"]
        AD9361V["drivers/iio/adc/ad9361_conv.c"]
    end
    
    subgraph "Build Process"
        PrepKern["prepare_kernel.sh"]
        Apply["git apply"]
    end
    
    P1 --> Apply
    P2 --> Apply
    P3 --> Apply
    P4 --> Apply
    
    Apply --> PrepKern
    
    PrepKern --> AD9361C
    PrepKern --> AD9361P
    PrepKern --> AD9361V
    
    subgraph "Exposed APIs"
        E1["ad9361_set_tx_atten()"]
        E2["ad9361_get_tx_atten()"]
        E3["ad9361_do_calib_run()"]
        E4["ad9361_ctrl_outs_setup()"]
    end
    
    AD9361C --> E1
    AD9361C --> E2
    AD9361C --> E3
    AD9361C --> E4
```

### ad9361.patch - API Exposure

This patch exports four critical functions by adding `EXPORT_SYMBOL()` directives:

| Function | Purpose | Export Location |
|----------|---------|-----------------|
| `ad9361_set_tx_atten()` | Set TX attenuation | [kernel_boot/ad9361.patch:9-18]() |
| `ad9361_get_tx_atten()` | Read TX attenuation | [kernel_boot/ad9361.patch:20-29]() |
| `ad9361_do_calib_run()` | Run RF calibration | [kernel_boot/ad9361.patch:63-72]() |
| `ad9361_ctrl_outs_setup()` | Configure control outputs | [kernel_boot/ad9361.patch:46-55]() |

The patch also adds AGC digital saturation configuration:

```diff
+  ad9361_spi_writef(spi, REG_AGC_LOCK_LEVEL, ENABLE_DIG_SAT_OVRG, 
+                    ctrl->f_agc_dig_sat_ovrg_en);
```

### ad9361_private.patch - AGC Enhancement

Adds the `f_agc_dig_sat_ovrg_en` boolean to the `gain_control` structure to enable digital saturation-based gain reduction:

```diff
+  bool f_agc_dig_sat_ovrg_en; /* 0x101:7 Enable digital saturation cause gain decrease */
```

### ad9361_conv.patch - LVDS Timing Workaround

Reduces the maximum LVDS interface test rate from 61.44 Msps to 40 Msps to avoid timing calibration issues on some hardware:

```diff
-  static const unsigned int rates[3] = {25000000U, 40000000U, 61440000U};
+  static const unsigned int rates[3] = {25000000U, 40000000U, 40000000U};
```

**Build Integration:**

The patches are applied during kernel preparation:

```bash
git apply ../kernel_boot/axi_hdmi_crtc.patch
git apply ../kernel_boot/ad9361.patch
git apply ../kernel_boot/ad9361_private.patch
git apply ../kernel_boot/ad9361_conv.patch
```

**Sources:** [kernel_boot/ad9361.patch:1-85](), [kernel_boot/ad9361_private.patch:1-13](), [kernel_boot/ad9361_conv.patch:1-15](), [user_space/prepare_kernel.sh:104-107]()

## Antenna Control

The AD9361 has built-in control outputs that can be configured for antenna switching and RF path control.

### Control Output Configuration

```mermaid
graph LR
    subgraph "Software Control"
        CtrlOut["ctrl_outs_control<br/>Structure"]
        SetupAPI["ad9361_ctrl_outs_setup()"]
    end
    
    subgraph "AD9361 Registers"
        EnMask["REG_CTRL_OUTPUT_ENABLE<br/>Enable mask [7:0]"]
        Pointer["REG_CTRL_OUTPUT_POINTER<br/>Output index"]
    end
    
    subgraph "Physical Outputs"
        Out0["CTRL_OUT[0]<br/>Antenna 0"]
        Out1["CTRL_OUT[1]<br/>Antenna 1"]
        OutN["CTRL_OUT[n]<br/>Other controls"]
    end
    
    CtrlOut --> SetupAPI
    SetupAPI --> Pointer
    SetupAPI --> EnMask
    
    Pointer --> Out0
    Pointer --> Out1
    Pointer --> OutN
    
    EnMask --> Out0
    EnMask --> Out1
    EnMask --> OutN
```

**Control Output Indices:**

| Index | Purpose | Constant |
|-------|---------|----------|
| 0x16 | Antenna 0 control | `AD9361_CTRL_OUT_INDEX_ANT0` |
| 0x17 | Antenna 1 control | `AD9361_CTRL_OUT_INDEX_ANT1` |
| 0xFF | Enable all outputs | `AD9361_CTRL_OUT_EN_MASK` |

**Usage Example:**

```c
struct ctrl_outs_control ctrl_out;
ctrl_out.en_mask = AD9361_CTRL_OUT_EN_MASK;  // Enable all
ctrl_out.index = AD9361_CTRL_OUT_INDEX_ANT0; // Select antenna 0
ad9361_ctrl_outs_setup(phy, &ctrl_out);
```

**Sources:** [driver/sdr.h:152-154](), [kernel_boot/ad9361.patch:46-55]()

## RFSoC Support

OpenWiFi includes preliminary support for AMD RFSoC platforms, which integrate RF converters directly into the FPGA fabric. When compiled with `RFSoC4x2` defined, the AD9361 function calls are stubbed out:

```c
#ifdef RFSoC4x2
int ad9361_do_calib_run(struct ad9361_rf_phy *phy, u32 cal, int arg){return(0);}
int ad9361_set_tx_atten(struct ad9361_rf_phy *phy, u32 atten_mdb, 
                        bool tx1, bool tx2, bool immed){return(0);}
// ... other stubs
#endif
```

The `rfsoc4x2_rf_ops` structure provides a placeholder RF operations interface:

```c
const struct openwifi_rf_ops rfsoc4x2_rf_ops = {
    .name    = "rfsoc4x2",
    .set_chan  = rfsoc_rf_set_channel,
};
```

**Sources:** [driver/sdr.c:69-78](), [driver/sdr.c:312-318](), [driver/sdr.c:255-259]()

## Integration Summary

The RF frontend integration connects multiple system layers:

```mermaid
graph TB
    subgraph "User Space"
        Apps["hostapd/wpa_supplicant"]
        Sdrctl["sdrctl utility"]
        Scripts["RF scripts"]
    end
    
    subgraph "Kernel Space - OpenWiFi"
        SdrDriver["sdr.ko driver"]
        RFOps["openwifi_rf_ops"]
        TuneFunc["Frequency tuning"]
        CalibFunc["Calibration"]
    end
    
    subgraph "Kernel Space - ADI Driver"
        AD9361Drv["AD9361 driver (patched)"]
        ExposedAPI["Exposed APIs"]
        ClockSubsys["Clock subsystem"]
    end
    
    subgraph "Hardware"
        AD9361HW["AD9361 Chip"]
        FPGAXPU["FPGA XPU<br/>(SPI arbiter)"]
    end
    
    Apps --> SdrDriver
    Sdrctl --> SdrDriver
    Scripts --> Sdrctl
    
    SdrDriver --> RFOps
    RFOps --> TuneFunc
    RFOps --> CalibFunc
    
    TuneFunc --> ClockSubsys
    CalibFunc --> ExposedAPI
    TuneFunc --> FPGAXPU
    
    ClockSubsys --> AD9361Drv
    ExposedAPI --> AD9361Drv
    
    AD9361Drv --> AD9361HW
    FPGAXPU --> AD9361HW
```

**Key Integration Points:**

1. **Frequency Control**: Linux clock framework → AD9361 synthesizers
2. **Gain Control**: Exposed API → AD9361 SPI registers
3. **Calibration**: Coordinated between driver and FPGA (SPI arbitration)
4. **RSSI Processing**: Hardware RSSI → Frequency-dependent correction → dBm values
5. **Antenna Switching**: Control outputs → External RF switches

**Sources:** [driver/sdr.c:1-103](), [driver/hw_def.h:1-465](), [kernel_boot/kernel_patch_readme.md:1-9]()

---

# Page: Building and Deployment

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

# Page: Kernel Preparation

# Kernel Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel_boot/ad9361.patch](kernel_boot/ad9361.patch)
- [kernel_boot/ad9361_conv.patch](kernel_boot/ad9361_conv.patch)
- [kernel_boot/ad9361_private.patch](kernel_boot/ad9361_private.patch)
- [kernel_boot/axi_hdmi_crtc.patch](kernel_boot/axi_hdmi_crtc.patch)
- [kernel_boot/kernel_patch_readme.md](kernel_boot/kernel_patch_readme.md)
- [user_space/prepare_kernel.sh](user_space/prepare_kernel.sh)

</details>



## Purpose and Scope

This document explains the kernel build process for OpenWiFi, specifically the `prepare_kernel.sh` script that builds the `adi-linux` kernel with OpenWiFi-specific patches. This covers:

- Script workflow and prerequisites
- Architecture-specific builds (32-bit ARM vs 64-bit ARM64)
- Kernel patches for AD9361 API exposure and hardware compatibility
- Build artifacts and their usage

For information about loading the built kernel onto the SD card, see [SD Card Provisioning](#3.3). For runtime driver loading, see [Runtime Driver Loading](#3.4).

---

## Kernel Build Workflow

The `prepare_kernel.sh` script orchestrates the complete kernel build process, from source checkout to final image generation.

**Workflow Diagram: Kernel Build Process**

```mermaid
flowchart TD
    Start["prepare_kernel.sh execution"] --> ValidateArgs["Validate Arguments<br/>XILINX_DIR, ARCH_BIT"]
    ValidateArgs --> ValidateDirs["Validate Directory Paths<br/>OPENWIFI_DIR, Vitis installation"]
    ValidateDirs --> SetArchVars["Set Architecture Variables<br/>LINUX_KERNEL_SRC_DIR_NAME<br/>ARCH_NAME, CROSS_COMPILE_NAME<br/>IMAGE_TYPE"]
    
    SetArchVars --> GitInit["git submodule init<br/>adi-linux or adi-linux-64"]
    GitInit --> GitReset["git reset --hard"]
    GitReset --> GitUpdate["git submodule update"]
    GitUpdate --> GitCheckout["git checkout 2022_R2<br/>Reset to commit c2f371e014f0"]
    
    GitCheckout --> SourceEnv["source Vitis settings64.sh<br/>export ARCH, CROSS_COMPILE"]
    SourceEnv --> CopyConfig["Copy Kernel Config<br/>kernel_config or kernel_config_zynqmp"]
    
    CopyConfig --> ApplyPatch1["git apply<br/>axi_hdmi_crtc.patch"]
    ApplyPatch1 --> ApplyPatch2["git apply<br/>ad9361.patch"]
    ApplyPatch2 --> ApplyPatch3["git apply<br/>ad9361_private.patch"]
    ApplyPatch3 --> ApplyPatch4["git apply<br/>ad9361_conv.patch"]
    
    ApplyPatch4 --> MakeOld["make oldconfig"]
    MakeOld --> MakePrepare["make prepare<br/>make modules_prepare"]
    MakePrepare --> MakeImage["make -j12 IMAGE_TYPE<br/>uImage or Image"]
    MakeImage --> MakeModules["make modules"]
    MakeModules --> Complete["Build Complete<br/>Output in kernel directory"]
    
    style Start fill:#f9f9f9
    style Complete fill:#f9f9f9
    style ApplyPatch1 fill:#f0f0f0
    style ApplyPatch2 fill:#f0f0f0
    style ApplyPatch3 fill:#f0f0f0
    style ApplyPatch4 fill:#f0f0f0
```

Sources: [user_space/prepare_kernel.sh:1-125]()

---

## Script Prerequisites

The `prepare_kernel.sh` script requires specific tools and directory structure to function correctly.

### Required Arguments

The script takes exactly two arguments:

| Argument | Description | Example |
|----------|-------------|---------|
| `XILINX_DIR` | Root directory of Xilinx Vitis installation | `/tools/Xilinx` |
| `ARCH_BIT` | Target architecture bit width | `32` or `64` |

Example invocation:
```bash
./prepare_kernel.sh /tools/Xilinx 32
```

### Validation Steps

The script performs several validation checks before proceeding:

1. **OpenWiFi Directory Validation** - Verifies `OPENWIFI_DIR/LICENSE` exists [user_space/prepare_kernel.sh:27-32]()
2. **Xilinx Directory Validation** - Verifies `XILINX_DIR/Vitis` exists [user_space/prepare_kernel.sh:34-39]()
3. **Architecture Option Validation** - Ensures `ARCH_OPTION` is either `32` or `64` [user_space/prepare_kernel.sh:41-46]()
4. **Environment File Validation** - Verifies `settings64.sh` exists at expected location [user_space/prepare_kernel.sh:48-56]()

### Required Tools

The build process requires:

- **Xilinx Vitis 2022.2** - Provides cross-compilation toolchain (Note: Vitis, not Vitis_HLS) [user_space/prepare_kernel.sh:8]()
- **ARM Cross-Compiler** - Included in Vitis installation
- **Git** - For submodule management
- **Make** - For kernel build system

Sources: [user_space/prepare_kernel.sh:18-56]()

---

## Architecture-Specific Configuration

OpenWiFi supports two ARM architectures, each requiring different configuration and toolchain settings.

**Architecture Configuration Mapping**

```mermaid
graph LR
    subgraph "32-bit ARM (Zynq-7000)"
        Z32["ARCH_BIT=32"]
        Z32 --> SrcDir32["LINUX_KERNEL_SRC_DIR_NAME<br/>adi-linux"]
        Z32 --> Config32["LINUX_KERNEL_CONFIG_FILE<br/>kernel_config"]
        Z32 --> Arch32["ARCH_NAME<br/>arm"]
        Z32 --> Cross32["CROSS_COMPILE_NAME<br/>arm-linux-gnueabihf-"]
        Z32 --> Image32["IMAGE_TYPE<br/>uImage"]
    end
    
    subgraph "64-bit ARM64 (Zynq UltraScale+)"
        Z64["ARCH_BIT=64"]
        Z64 --> SrcDir64["LINUX_KERNEL_SRC_DIR_NAME<br/>adi-linux-64"]
        Z64 --> Config64["LINUX_KERNEL_CONFIG_FILE<br/>kernel_config_zynqmp"]
        Z64 --> Arch64["ARCH_NAME<br/>arm64"]
        Z64 --> Cross64["CROSS_COMPILE_NAME<br/>aarch64-linux-gnu-"]
        Z64 --> Image64["IMAGE_TYPE<br/>Image"]
    end
```

### Configuration Table

| Parameter | 32-bit (Zynq-7000) | 64-bit (Zynq UltraScale+) |
|-----------|-------------------|---------------------------|
| Kernel Source Directory | `adi-linux` | `adi-linux-64` |
| Config File | `kernel_boot/kernel_config` | `kernel_boot/kernel_config_zynqmp` |
| Architecture | `arm` | `arm64` |
| Cross-Compiler | `arm-linux-gnueabihf-` | `aarch64-linux-gnu-` |
| Image Type | `uImage` (legacy format with U-Boot header) | `Image` (raw kernel image) |
| Load Address | `0x8000` (for uImage) | Not applicable |

### Supported Hardware Platforms

**32-bit Platforms:**
- SDRPI
- ANTSDR (E200/E310)
- ZC706/ZC702/ZED with FMCS2
- ADRV9361-Z7035, ADRV9364-Z7020
- NeptuneSDR

**64-bit Platforms:**
- ZCU102 with FMCS2
- ZCU102 with AD9371

Sources: [user_space/prepare_kernel.sh:58-70]()

---

## Kernel Source Management

The script manages the `adi-linux` kernel as a Git submodule and checks out a specific version for OpenWiFi compatibility.

**Git Submodule Management Flow**

```mermaid
flowchart LR
    Init["git submodule init<br/>Initialize submodule<br/>reference"] --> Reset["git reset --hard<br/>Discard local changes"]
    Reset --> Update["git submodule update<br/>Update to committed<br/>reference"]
    Update --> Fetch["git fetch<br/>Fetch remote updates"]
    Fetch --> Checkout["git checkout 2022_R2<br/>Switch to branch"]
    Checkout --> Pull["git pull origin 2022_R2<br/>Update branch"]
    Pull --> ResetCommit["git reset --hard<br/>c2f371e014f0704be4db02e5014c51ae99477c13<br/>Pin to TSN-compatible commit"]
```

### Version Pinning

The kernel is pinned to a specific commit for stability and TSN (Time-Sensitive Networking) compatibility:

- **Branch**: `2022_R2` from Analog Devices' adi-linux fork
- **Commit**: `c2f371e014f0704be4db02e5014c51ae99477c13`
- **Reason**: This commit includes necessary features for TSN support while maintaining stability [user_space/prepare_kernel.sh:90]()

The script performs a hard reset to this commit to ensure consistency across builds, regardless of local modifications.

### Submodule Directories

Depending on architecture, one of these submodule directories is used:

- **32-bit**: `OPENWIFI_DIR/adi-linux/`
- **64-bit**: `OPENWIFI_DIR/adi-linux-64/`

Sources: [user_space/prepare_kernel.sh:76-91]()

---

## Kernel Patches

OpenWiFi applies four patches to the `adi-linux` kernel to expose RF transceiver APIs and fix hardware compatibility issues.

### Patch Application Sequence

The patches are applied in this order:

1. `axi_hdmi_crtc.patch` - AXI HDMI driver fix
2. `ad9361.patch` - AD9361 API exposure and AGC configuration
3. `ad9361_private.patch` - AD9361 private header extension
4. `ad9361_conv.patch` - AD9361 converter timing adjustment

**Patch Dependency Diagram**

```mermaid
graph TD
    Base["adi-linux kernel<br/>2022_R2 branch<br/>commit c2f371e014f0"]
    
    Base --> Patch1["axi_hdmi_crtc.patch<br/>Comment out VDMA config"]
    Patch1 --> Patch2["ad9361.patch<br/>Export functions<br/>Add AGC register write"]
    Patch2 --> Patch3["ad9361_private.patch<br/>Add f_agc_dig_sat_ovrg_en<br/>to gain_control struct"]
    Patch3 --> Patch4["ad9361_conv.patch<br/>Reduce max calibration rate<br/>61.44MHz → 40MHz"]
    Patch4 --> Patched["Patched Kernel<br/>Ready for build"]
    
    Patched --> Build["make oldconfig<br/>make prepare<br/>make modules_prepare"]
```

Sources: [user_space/prepare_kernel.sh:104-107](), [kernel_boot/kernel_patch_readme.md:1-9]()

---

## Patch Details

### 1. AXI HDMI CRTC Patch

**File**: `kernel_boot/axi_hdmi_crtc.patch`

**Purpose**: Prevents compilation error when Xilinx AXI DMA is enabled [kernel_boot/kernel_patch_readme.md:1]()

**Modification**: Comments out `xilinx_vdma_channel_set_config()` call in HDMI driver

```
// Modified location: drivers/gpu/drm/adi_axi_hdmi/axi_hdmi_crtc.c
- xilinx_vdma_channel_set_config(axi_hdmi_crtc->dma, &vdma_config);
+ // xilinx_vdma_channel_set_config(axi_hdmi_crtc->dma, &vdma_config);
```

This prevents a linker error when the AXI DMA driver is built as a module, as the VDMA channel configuration function is not available in that configuration.

Sources: [kernel_boot/axi_hdmi_crtc.patch:1-14](), [kernel_boot/kernel_patch_readme.md:1]()

---

### 2. AD9361 Driver Patch

**File**: `kernel_boot/ad9361.patch`

**Purpose**: Expose AD9361 RF transceiver control functions to OpenWiFi driver modules and add AGC configuration [kernel_boot/kernel_patch_readme.md:3]()

**Exported Functions**:

| Function | Purpose | Export Location |
|----------|---------|-----------------|
| `ad9361_set_tx_atten()` | Set TX attenuation in millidB | [kernel_boot/ad9361.patch:9-18]() |
| `ad9361_get_tx_atten()` | Read TX attenuation setting | [kernel_boot/ad9361.patch:20-29]() |
| `ad9361_ctrl_outs_setup()` | Configure control output pins | [kernel_boot/ad9361.patch:47-55]() |
| `ad9361_do_calib_run()` | Execute calibration routine | [kernel_boot/ad9361.patch:64-72]() |

**Function Signature Changes**:

Each exported function has its `static` qualifier removed and an `EXPORT_SYMBOL()` macro added:

```c
// Before: static int ad9361_set_tx_atten(...)
// After:  int ad9361_set_tx_atten(...) + EXPORT_SYMBOL(ad9361_set_tx_atten);
```

**AGC Configuration Addition**:

Adds a register write for digital saturation overload configuration in the AGC setup:

```c
// Location: ad9361_gc_setup() in drivers/iio/adc/ad9361.c
ad9361_spi_writef(spi, REG_AGC_LOCK_LEVEL, ENABLE_DIG_SAT_OVRG, 
                  ctrl->f_agc_dig_sat_ovrg_en);
```

This write is inserted at line 3453, configuring the Fast AGC digital saturation overload enable bit based on the device tree setting.

**Device Tree Parsing**:

Adds parsing for the new AGC parameter from device tree:

```c
ad9361_of_get_bool(iodev, np, "adi,fagc-dig-sat-ovrg-enable",
                   &pdata->gain_ctrl.f_agc_dig_sat_ovrg_en);
```

Sources: [kernel_boot/ad9361.patch:1-85](), [kernel_boot/kernel_patch_readme.md:3]()

---

### 3. AD9361 Private Header Patch

**File**: `kernel_boot/ad9361_private.patch`

**Purpose**: Add missing boolean field for AGC digital saturation configuration [kernel_boot/kernel_patch_readme.md:5]()

**Structure Modification**:

Adds `f_agc_dig_sat_ovrg_en` field to `struct gain_control` in `drivers/iio/adc/ad9361_private.h`:

```c
struct gain_control {
    // ... existing fields ...
    
    /* Fast AGC - Lock Level */
+   bool f_agc_dig_sat_ovrg_en; /* 0x101:7 Enable digital saturation cause gain decrease */
    u8 f_agc_lock_level;
    // ... remaining fields ...
};
```

This field corresponds to register `0x101`, bit 7, which enables the digital saturation detector to trigger gain decreases in the Fast AGC algorithm. When enabled, the AGC can respond more quickly to overload conditions.

Sources: [kernel_boot/ad9361_private.patch:1-13](), [kernel_boot/kernel_patch_readme.md:5]()

---

### 4. AD9361 Converter Patch

**File**: `kernel_boot/ad9361_conv.patch`

**Purpose**: Avoid LVDS interface self-timing calibration issues on low-end hardware [kernel_boot/kernel_patch_readme.md:7]()

**Modification**: Reduces maximum calibration rate from 61.44 Msps to 40 Msps

```c
// Location: ad9361_dig_tune_delay() in drivers/iio/adc/ad9361_conv.c
// Before:
static const unsigned int rates[3] = {25000000U, 40000000U, 61440000U};

// After:
static const unsigned int rates[3] = {25000000U, 40000000U, 40000000U};
```

**Rationale**: The 61.44 Msps calibration rate can be problematic on some hardware platforms, particularly:
- Lower-end FPGA boards
- Boards with marginal timing characteristics
- Custom hardware implementations

By capping the maximum rate at 40 Msps, the calibration becomes more reliable across all supported hardware while still covering the WiFi bandwidth requirements (20 MHz channels require ~40 Msps baseband sampling).

Sources: [kernel_boot/ad9361_conv.patch:1-15](), [kernel_boot/kernel_patch_readme.md:7]()

---

## Build Process

After source preparation and patch application, the script executes the kernel build with architecture-specific parameters.

### Environment Configuration

The script sources the Xilinx Vitis environment and exports build variables:

```bash
source $XILINX_DIR/Vitis/2022.2/settings64.sh
export ARCH=$ARCH_NAME        # "arm" or "arm64"
export CROSS_COMPILE=$CROSS_COMPILE_NAME  # Toolchain prefix
```

This configures:
- Cross-compilation toolchain paths
- Xilinx-specific tools (device tree compiler, etc.)
- Library paths for ARM-specific libraries

Sources: [user_space/prepare_kernel.sh:93-95]()

---

### Build Commands

The kernel build proceeds through several stages:

**Build Command Sequence**

```mermaid
flowchart TD
    Config["Copy Config File<br/>cp kernel_config ./.config"] --> OldConfig["make oldconfig<br/>Update config for new kernel"]
    OldConfig --> Prepare["make prepare<br/>Prepare kernel tree"]
    Prepare --> ModPrep["make modules_prepare<br/>Prepare module build"]
    ModPrep --> Image["make -j12 IMAGE_TYPE<br/>UIMAGE_LOADADDR=0x8000<br/>(for uImage only)"]
    Image --> Modules["make modules<br/>Build loadable modules"]
    Modules --> Done["Build Complete"]
```

### Command Details

| Command | Purpose | Output |
|---------|---------|--------|
| `cp $LINUX_KERNEL_CONFIG_FILE ./.config` | Copy OpenWiFi kernel configuration | `.config` file |
| `make oldconfig` | Update config for new kernel version, using defaults for new options | Updated `.config` |
| `make prepare` | Prepare kernel tree for building | Build infrastructure |
| `make modules_prepare` | Prepare module build system | Module build files |
| `make -j12 $IMAGE_TYPE UIMAGE_LOADADDR=0x8000` | Build kernel image with 12 parallel jobs | `arch/arm/boot/uImage` or `arch/arm64/boot/Image` |
| `make modules` | Build all kernel modules (drivers) | `.ko` files in various directories |

**Note on UIMAGE_LOADADDR**: The `0x8000` load address is only used for `uImage` format (32-bit), which includes a U-Boot header with the load address. The 64-bit `Image` format does not require this parameter.

Sources: [user_space/prepare_kernel.sh:101-121]()

---

## Build Artifacts

The kernel build process generates several types of artifacts used in different deployment scenarios.

**Build Output Structure**

```mermaid
graph TB
    subgraph "Kernel Source Directory"
        KernelSrc["adi-linux/ or adi-linux-64/"]
        
        subgraph "Kernel Images"
            Image32["arch/arm/boot/uImage<br/>(32-bit)"]
            Image64["arch/arm64/boot/Image<br/>(64-bit)"]
        end
        
        subgraph "Built-in Drivers"
            VMLinux["vmlinux<br/>Uncompressed kernel<br/>with built-in drivers"]
        end
        
        subgraph "Loadable Modules"
            ModIIO["drivers/iio/adc/<br/>ad9361.ko"]
            ModDMA["drivers/dma/xilinx/<br/>xilinx_dma.ko"]
            ModNet["drivers/net/wireless/"]
            ModOther["Other .ko files<br/>distributed throughout tree"]
        end
    end
    
    subgraph "Deployment Targets"
        SDCard["SD Card<br/>(via update_sdcard.sh)"]
        Network["Network Transfer<br/>(via FTP for updates)"]
    end
    
    Image32 --> SDCard
    Image64 --> SDCard
    ModIIO --> SDCard
    ModDMA --> SDCard
    ModNet --> Network
    
    KernelSrc --> Image32
    KernelSrc --> Image64
    KernelSrc --> VMLinux
    KernelSrc --> ModIIO
    KernelSrc --> ModDMA
    KernelSrc --> ModNet
    KernelSrc --> ModOther
```

### Primary Artifacts

| Artifact | Location | Size | Usage |
|----------|----------|------|-------|
| **uImage** (32-bit) | `adi-linux/arch/arm/boot/uImage` | ~5-8 MB | Booted by U-Boot on Zynq-7000 platforms |
| **Image** (64-bit) | `adi-linux-64/arch/arm64/boot/Image` | ~10-15 MB | Booted by U-Boot on ZynqMP platforms |
| **ad9361.ko** | `drivers/iio/adc/ad9361.ko` | ~500 KB | RF transceiver driver (with OpenWiFi patches) |
| **xilinx_dma.ko** | `drivers/dma/xilinx/xilinx_dma.ko` | ~50 KB | DMA engine for FPGA-CPU data transfer |

### Module Categories

Built kernel modules are organized by subsystem:

- **IIO (Industrial I/O)**: AD9361, AD9371 transceiver drivers
- **DMA**: Xilinx AXI DMA, VDMA controllers  
- **Network**: mac80211 stack components (if built as modules)
- **USB**: USB host/device controllers
- **SPI**: SPI controllers for RF chip configuration
- **GPIO**: GPIO controllers for hardware control

### Usage in Deployment

The build artifacts are consumed by:

1. **SD Card Provisioning** - `update_sdcard.sh` copies kernel image and modules to SD card (see [SD Card Provisioning](#3.3))
2. **Runtime Updates** - Selected modules can be transferred via FTP for driver updates (see [Runtime Driver Loading](#3.4))

Sources: [user_space/prepare_kernel.sh:119-121]()

---

## Common Issues and Solutions

### Build Environment Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Missing Vitis** | `XILINX_DIR is not correct` | Install Xilinx Vitis 2022.2 (not Vitis_HLS) |
| **Wrong environment file** | `settings64.sh is not correct` | Verify Vitis 2022.2 installation path |
| **Architecture mismatch** | Cross-compiler not found | Verify `ARCH_BIT` is 32 or 64 matching target hardware |

### Patch Application Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Patch already applied** | `error: patch already applied` | Run `git reset --hard` in kernel directory before re-running script |
| **Patch context mismatch** | `patch does not apply` | Verify kernel is at commit `c2f371e014f0` on branch `2022_R2` |

### Build Failures

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Out of memory** | Build killed by OOM | Reduce parallel jobs: change `-j12` to `-j4` or `-j2` |
| **Missing dependencies** | `fatal error: xyz.h: No such file` | Install build-essential, libncurses-dev, flex, bison |
| **Compilation errors** | Various syntax errors | Ensure all four patches applied successfully |

Sources: [user_space/prepare_kernel.sh:1-125]()

---

## Integration with Build System

The kernel preparation is one component in the complete OpenWiFi build pipeline.

**Build Pipeline Context**

```mermaid
flowchart LR
    subgraph "Hardware Design"
        Vivado["Vivado Project<br/>FPGA IP design"]
        Vivado --> XSA["system_top.xsa<br/>Hardware export"]
    end
    
    subgraph "Kernel Build (THIS DOCUMENT)"
        PrepKernel["prepare_kernel.sh<br/>Build adi-linux kernel"]
        PrepKernel --> KernelImg["Kernel Image<br/>uImage or Image"]
        PrepKernel --> KernelMod["Kernel Modules<br/>.ko files"]
    end
    
    subgraph "Driver Build"
        MakeAll["make_all.sh<br/>Build OpenWiFi drivers"]
        MakeAll --> Drivers["Driver Modules<br/>sdr.ko, xpu.ko, etc."]
    end
    
    subgraph "Boot Binary"
        BootGen["boot_bin_gen.sh<br/>Generate boot files"]
        XSA --> BootGen
        BootGen --> BootBIN["BOOT.BIN<br/>FSBL + bitstream + U-Boot"]
    end
    
    subgraph "SD Card"
        UpdateSD["update_sdcard.sh<br/>Provision SD card"]
        KernelImg --> UpdateSD
        KernelMod --> UpdateSD
        Drivers --> UpdateSD
        BootBIN --> UpdateSD
        UpdateSD --> SD["Bootable SD Card"]
    end
    
    style PrepKernel fill:#f0f0f0
```

### Related Build Steps

- **Before**: Hardware design must be completed to generate XSA file
- **Parallel**: Driver build (`make_all.sh`) can occur independently 
- **After**: Boot binary generation (`boot_bin_gen.sh`) and SD card provisioning (`update_sdcard.sh`)

For details on the complete workflow, see [Building and Deployment](#3).

Sources: [user_space/prepare_kernel.sh:1-125]()

---

# Page: Boot Binary Generation

# Boot Binary Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel_boot/72113-files.zip](kernel_boot/72113-files.zip)
- [kernel_boot/build_boot_bin.sh](kernel_boot/build_boot_bin.sh)
- [kernel_boot/build_zynqmp_boot_bin.sh](kernel_boot/build_zynqmp_boot_bin.sh)
- [user_space/boot_bin_gen.sh](user_space/boot_bin_gen.sh)

</details>



## Purpose and Scope

This page details the boot binary generation process for OpenWiFi systems, specifically the creation of `BOOT.BIN` files and runtime-loadable FPGA binaries. The boot binary contains all components required to initialize the Xilinx Zynq/ZynqMP System-on-Chip (SoC) from power-on, including the First Stage Boot Loader (FSBL), FPGA bitstream, ARM Trusted Firmware (for ZynqMP), and U-Boot bootloader.

For information about kernel preparation and compilation, see [Kernel Preparation](#3.1). For SD card provisioning and deployment, see [SD Card Provisioning](#3.3). For runtime driver and FPGA image loading, see [Runtime Driver Loading](#3.4).

**Sources:** [user_space/boot_bin_gen.sh:1-96]()

## Boot Binary Generation Workflow

The `boot_bin_gen.sh` script orchestrates the complete boot binary generation process, taking a hardware design specification (XSA file from Vivado) and producing bootable binaries for the target platform.

```mermaid
graph TB
    Input1["Hardware Design<br/>system_top.xsa<br/>(from Vivado)"]
    Input2["Board Name<br/>(antsdr, zc706_fmcs2,<br/>zcu102_fmcs2, etc.)"]
    Input3["Xilinx Tools Path<br/>XILINX_DIR"]
    
    MainScript["boot_bin_gen.sh<br/>Main orchestration script"]
    
    Input1 --> MainScript
    Input2 --> MainScript
    Input3 --> MainScript
    
    BoardCheck{"Board Type<br/>Detection"}
    MainScript --> BoardCheck
    
    ZynqBuild["build_boot_bin.sh<br/>32-bit Zynq-7000"]
    ZynqMPBuild["build_zynqmp_boot_bin.sh<br/>64-bit Zynq UltraScale+"]
    
    BoardCheck -->|"antsdr, zc706_fmcs2,<br/>zed_fmcs2, adrv9361z7035,<br/>adrv9364z7020, sdrpi,<br/>neptunesdr, e310v2"| ZynqBuild
    BoardCheck -->|"zcu102_fmcs2,<br/>zcu102_9371"| ZynqMPBuild
    
    XSCTTool["xsct<br/>Xilinx Software<br/>Command Tool"]
    BootGenTool["bootgen<br/>Boot Image<br/>Generator"]
    
    ZynqBuild --> XSCTTool
    ZynqMPBuild --> XSCTTool
    XSCTTool --> BootGenTool
    
    Output1["BOOT.BIN<br/>Complete boot binary"]
    Output2["system_top.bit.bin<br/>Runtime FPGA reload"]
    Output3["boards/BOARD_NAME/<br/>output_boot_bin/<br/>directory"]
    
    BootGenTool --> Output1
    MainScript --> Output2
    Output1 --> Output3
    Output2 --> Output3
    
    FPGAConv["FPGA Bitstream<br/>Conversion<br/>.bit → .bit.bin"]
    MainScript --> FPGAConv
    FPGAConv --> Output2
```

**Diagram: Boot Binary Generation Workflow**

The script performs the following key operations:

1. **Input Validation** - Verifies XILINX_DIR, BOARD_NAME, and XSA_FILE arguments [user_space/boot_bin_gen.sh:7-50]()
2. **Environment Setup** - Sources Xilinx tools environment [user_space/boot_bin_gen.sh:56]()
3. **Platform Detection** - Determines Zynq vs ZynqMP architecture [user_space/boot_bin_gen.sh:60-72]()
4. **Boot Binary Build** - Invokes platform-specific build script [user_space/boot_bin_gen.sh:61-66]()
5. **Output Organization** - Moves generated files to board-specific directory [user_space/boot_bin_gen.sh:74-76]()
6. **Bitstream Conversion** - Generates .bit.bin for runtime FPGA loading [user_space/boot_bin_gen.sh:86-95]()

**Sources:** [user_space/boot_bin_gen.sh:7-96]()

## Zynq-7000 Boot Binary Components

For 32-bit ARM Cortex-A9 based Zynq-7000 platforms (antsdr, zc706_fmcs2, adrv9361z7035, etc.), the boot binary contains three primary components arranged sequentially.

```mermaid
graph LR
    subgraph "BOOT.BIN Internal Structure (Zynq)"
        FSBL["FSBL<br/>fsbl.elf<br/>First Stage Boot Loader"]
        Bitstream["FPGA Bitstream<br/>system_top.bit<br/>Programmable Logic config"]
        UBoot["U-Boot<br/>u-boot.elf<br/>Secondary bootloader"]
        
        FSBL --> Bitstream
        Bitstream --> UBoot
    end
    
    subgraph "Boot Sequence"
        BootROM["Boot ROM<br/>(in SoC)"]
        OCRAM["On-Chip RAM"]
        DDR["DDR Memory"]
        FPGA_PL["FPGA Fabric<br/>(Programmable Logic)"]
        Kernel["Linux Kernel"]
        
        BootROM -->|"1. Load & execute"| FSBL
        FSBL -->|"2. Initialize"| DDR
        FSBL -->|"3. Configure"| FPGA_PL
        FSBL -->|"4. Load & execute"| UBoot
        UBoot -->|"5. Load & boot"| Kernel
    end
    
    subgraph "Build Process"
        XSA["system_top.xsa<br/>Hardware spec"]
        UBootELF["boards/BOARD/u-boot.elf<br/>Pre-built"]
        
        BuildScript["build_boot_bin.sh"]
        XSCT["xsct tool<br/>Generate FSBL"]
        BifFile["zynq.bif<br/>Boot image format"]
        BootGen["bootgen tool<br/>Create BOOT.BIN"]
        
        XSA --> BuildScript
        UBootELF --> BuildScript
        BuildScript --> XSCT
        XSCT --> FSBL
        XSA --> Bitstream
        BuildScript --> BifFile
        BifFile --> BootGen
        FSBL --> BootGen
        Bitstream --> BootGen
        UBootELF --> BootGen
        BootGen --> FSBL
        BootGen --> Bitstream
        BootGen --> UBoot
    end
```

**Diagram: Zynq-7000 Boot Binary Structure and Build Flow**

The `build_boot_bin.sh` script executes the following steps:

1. **Create Build Workspace** - Initializes `build_boot_bin` and `output_boot_bin` directories [kernel_boot/build_boot_bin.sh:38-40]()

2. **Generate FSBL Project** - Creates TCL script for `xsct` to generate FSBL [kernel_boot/build_boot_bin.sh:46-65]()
   - For .hdf files (pre-2019.2): Uses SDK commands [kernel_boot/build_boot_bin.sh:51-56]()
   - For .xsa files (2019.2+): Uses platform creation commands [kernel_boot/build_boot_bin.sh:60-61]()

3. **Create BIF File** - Generates Boot Image Format specification [kernel_boot/build_boot_bin.sh:67-73]()
   ```
   the_ROM_image:
   {
     [bootloader] fsbl.elf
     system_top.bit
     u-boot.elf
   }
   ```

4. **Build FSBL** - Executes `xsct` with generated TCL script [kernel_boot/build_boot_bin.sh:75-79]()

5. **Generate BOOT.BIN** - Invokes `bootgen` with `-arch zynq` flag [kernel_boot/build_boot_bin.sh:85-89]()

**Sources:** [kernel_boot/build_boot_bin.sh:1-95]()

## ZynqMP Boot Binary Components

For 64-bit ARM Cortex-A53 based Zynq UltraScale+ platforms (zcu102_fmcs2, zcu102_9371), the boot binary requires additional components including ARM Trusted Firmware (ATF) and Power Management Unit Firmware (PMUFW).

```mermaid
graph TB
    subgraph "BOOT.BIN Internal Structure (ZynqMP)"
        FSBL["FSBL<br/>fsbl.elf<br/>First Stage Boot Loader"]
        PMUFW["PMUFW<br/>pmufw.elf<br/>Power Management Unit FW"]
        Bitstream["FPGA Bitstream<br/>system_top.bit<br/>Programmable Logic config"]
        ATF["ARM Trusted Firmware<br/>bl31.elf<br/>EL3 secure monitor"]
        UBoot["U-Boot<br/>u-boot.elf<br/>Bootloader (EL2)"]
        
        FSBL --> PMUFW
        PMUFW --> Bitstream
        Bitstream --> ATF
        ATF --> UBoot
    end
    
    subgraph "Privilege Levels"
        EL3["EL3: Secure Monitor<br/>(bl31.elf)"]
        EL2["EL2: Hypervisor<br/>(u-boot.elf)"]
        EL1["EL1: Kernel<br/>(Linux)"]
        EL0["EL0: User Space"]
        
        EL3 --> EL2
        EL2 --> EL1
        EL1 --> EL0
    end
    
    subgraph "BIF File Configuration"
        BIF["zynq.bif"]
        
        Line1["[bootloader,destination_cpu=a53-0]<br/>fsbl.elf"]
        Line2["[pmufw_image]<br/>pmufw.elf"]
        Line3["[destination_device=pl]<br/>system_top.bit"]
        Line4["[destination_cpu=a53-0,<br/>exception_level=el-3,trustzone]<br/>bl31.elf"]
        Line5["[destination_cpu=a53-0,<br/>exception_level=el-2]<br/>u-boot.elf"]
        
        BIF --> Line1
        BIF --> Line2
        BIF --> Line3
        BIF --> Line4
        BIF --> Line5
    end
```

**Diagram: ZynqMP Boot Binary Structure with ARM Trusted Firmware**

The `build_zynqmp_boot_bin.sh` script handles ZynqMP-specific requirements:

1. **ATF Version Detection** - Determines appropriate ARM Trusted Firmware version based on Xilinx tool version [kernel_boot/build_zynqmp_boot_bin.sh:49-61]()
   - Vitis 2021.1 → xlnx_rebase_v2.4_2021.1
   - Vitis 2021.2 → xilinx-v2021.2
   - Vitis 2022.2 → xilinx-v2022.2
   - Vitis 2023.1 → xilinx-v2023.1

2. **ATF Acquisition** - Three methods supported [kernel_boot/build_zynqmp_boot_bin.sh:66-92]()
   - Directory path: Builds from source with `make CROSS_COMPILE=aarch64-linux-gnu-` [kernel_boot/build_zynqmp_boot_bin.sh:68-74]()
   - "download": Clones from Xilinx GitHub and builds [kernel_boot/build_zynqmp_boot_bin.sh:76-84]()
   - File path: Uses pre-built bl31.elf [kernel_boot/build_zynqmp_boot_bin.sh:86-91]()

3. **FSBL/PMUFW Generation** - Creates platform and generates boot components [kernel_boot/build_zynqmp_boot_bin.sh:104-107]()
   ```tcl
   hsi open_hw_design system_top.xsa
   set cpu_name [lindex [hsi get_cells -filter {IP_TYPE==PROCESSOR}] 0]
   platform create -name hw0 -hw system_top.xsa -os standalone -out ./build/sdk -proc $cpu_name
   platform generate
   ```

4. **BIF File Creation** - Specifies ZynqMP-specific boot sequence [kernel_boot/build_zynqmp_boot_bin.sh:114-121]()

5. **BOOT.BIN Generation** - Invokes `bootgen -arch zynqmp` [kernel_boot/build_zynqmp_boot_bin.sh:134-137]()

**Sources:** [kernel_boot/build_zynqmp_boot_bin.sh:1-147]()

## Component File Locations

The boot binary generation process relies on pre-built U-Boot binaries and board-specific configurations organized in the `kernel_boot/boards/` directory structure.

| Component | Zynq Path | ZynqMP Path | Generated By |
|-----------|-----------|-------------|--------------|
| U-Boot | `boards/BOARD/u-boot.elf` | `boards/BOARD/u-boot_xilinx_zynqmp_zcu102_revA.elf` | Pre-built (external) |
| ATF | N/A | `boards/BOARD/bl31.elf` (optional) | build_zynqmp_boot_bin.sh or downloaded |
| FSBL | Generated | Generated | xsct (from XSA file) |
| PMUFW | N/A | Generated | xsct (from XSA file) |
| Bitstream | Extracted from XSA | Extracted from XSA | Vivado (in XSA) |
| Output | `boards/BOARD/output_boot_bin/` | `boards/BOARD/output_boot_bin/` | bootgen |

**Table: Boot Binary Component Locations by Platform**

**Sources:** [kernel_boot/build_boot_bin.sh:43-44](), [kernel_boot/build_zynqmp_boot_bin.sh:94-96]()

## FPGA Bitstream to Binary Conversion

In addition to generating `BOOT.BIN`, the `boot_bin_gen.sh` script creates a standalone FPGA binary suitable for runtime dynamic reconfiguration through the Linux kernel.

```mermaid
graph LR
    XSA["system_top.xsa<br/>Hardware archive"]
    
    Unzip["unzip command<br/>Extract XSA contents"]
    XSA --> Unzip
    
    BitFile["system_top.bit<br/>FPGA bitstream<br/>(ASCII format)"]
    Unzip --> BitFile
    
    BifFile["fpga_bit_to_bin.bif<br/>Conversion specification"]
    
    BootGen["bootgen<br/>-process_bitstream bin<br/>-arch zynq/zynqmp"]
    
    BitFile --> BootGen
    BifFile --> BootGen
    
    BinFile["system_top.bit.bin<br/>Binary format<br/>(for runtime loading)"]
    BootGen --> BinFile
    
    LoadScript["load_fpga_img.sh<br/>or wgd.sh remote"]
    BinFile --> LoadScript
    
    SysfsNode["/sys/class/fpga_manager/<br/>fpga0/firmware"]
    LoadScript --> SysfsNode
```

**Diagram: FPGA Bitstream Binary Conversion Process**

The conversion process:

1. **Extract Bitstream** - Unzips XSA file to access .bit file [user_space/boot_bin_gen.sh:92]()

2. **Create BIF Specification** - Generates minimal BIF file for bitstream-only conversion [user_space/boot_bin_gen.sh:87-90]()
   ```
   all:
   {
     system_top.bit /* Bitstream file name */
   }
   ```

3. **Convert to Binary** - Invokes `bootgen` with `-process_bitstream bin` flag [user_space/boot_bin_gen.sh:94]()
   - Uses `-arch zynq` or `-arch zynqmp` based on detected platform [user_space/boot_bin_gen.sh:94]()
   - Output file has `.bit.bin` extension [user_space/boot_bin_gen.sh:93]()

4. **Runtime Loading** - The resulting .bit.bin file can be loaded via Linux FPGA Manager subsystem without rebooting [user_space/boot_bin_gen.sh:95]()

This separate binary is necessary because:
- `BOOT.BIN` contains a bitstream in bootgen's custom format (encrypted/compressed)
- Runtime FPGA Manager requires raw binary format
- Allows FPGA reconfiguration without SD card access or reboot

**Sources:** [user_space/boot_bin_gen.sh:80-95]()

## Output Directory Structure

After successful execution, the boot binary generation process produces the following directory structure:

```
kernel_boot/boards/BOARD_NAME/
├── output_boot_bin/
│   ├── BOOT.BIN                    # Complete boot binary (primary output)
│   ├── fsbl.elf                    # First Stage Boot Loader
│   ├── pmufw.elf                   # Power Management Unit FW (ZynqMP only)
│   ├── system_top.bit              # FPGA bitstream (ASCII format)
│   ├── bl31.elf                    # ARM Trusted Firmware (ZynqMP only)
│   ├── u-boot.elf                  # U-Boot bootloader
│   ├── system_top.xsa              # Copy of input hardware spec
│   └── zynq.bif                    # Boot Image Format specification
└── system_top.bit.bin              # Runtime-loadable FPGA binary
```

**Directory Structure: Boot Binary Generation Output**

The `BOOT.BIN` file is copied to the SD card's BOOT partition during the SD card provisioning process (see [SD Card Provisioning](#3.3)). The `.bit.bin` file is deployed to the rootfs for runtime FPGA reconfiguration capabilities.

**Key files for deployment:**
- **BOOT.BIN** → `/media/BOOT/BOOT.BIN` on SD card
- **system_top.bit.bin** → `/lib/firmware/` on rootfs

**Sources:** [user_space/boot_bin_gen.sh:74-76](), [kernel_boot/build_boot_bin.sh:38-40](), [kernel_boot/build_zynqmp_boot_bin.sh:39-40]()

## Supported Board Configurations

The boot binary generation system supports multiple hardware platforms with platform-specific configurations:

| Board Name | Architecture | U-Boot File | Notes |
|------------|-------------|-------------|-------|
| `antsdr` | Zynq-7000 (32-bit) | u-boot.elf | ANTSDR SDR platform |
| `antsdr_e200` | Zynq-7000 (32-bit) | u-boot.elf | ANTSDR E200 variant |
| `e310v2` | Zynq-7000 (32-bit) | u-boot.elf | Ettus E310 v2 |
| `sdrpi` | Zynq-7000 (32-bit) | u-boot.elf | SDR-Pi platform |
| `neptunesdr` | Zynq-7000 (32-bit) | u-boot.elf | Neptune SDR |
| `zc706_fmcs2` | Zynq-7000 (32-bit) | u-boot.elf | Xilinx ZC706 + FMCOMMS2 |
| `zc702_fmcs2` | Zynq-7000 (32-bit) | u-boot.elf | Xilinx ZC702 + FMCOMMS2 |
| `zed_fmcs2` | Zynq-7000 (32-bit) | u-boot.elf | Zedboard + FMCOMMS2 |
| `adrv9361z7035` | Zynq-7000 (32-bit) | u-boot.elf | AD9361 integrated board |
| `adrv9364z7020` | Zynq-7000 (32-bit) | u-boot.elf | AD9364 integrated board |
| `zcu102_fmcs2` | Zynq MP (64-bit) | u-boot_xilinx_zynqmp_zcu102_revA.elf | ZCU102 + FMCOMMS2 |
| `zcu102_9371` | Zynq MP (64-bit) | u-boot_xilinx_zynqmp_zcu102_revA.elf | ZCU102 + AD9371 |

**Table: Supported Hardware Platforms**

Platform detection occurs via string matching in `boot_bin_gen.sh` [user_space/boot_bin_gen.sh:60-72](), which sets:
- `ARCH` variable: "zynq" or "zynqmp"
- `ARCH_BIT` variable: 32 or 64

These variables are used throughout the OpenWiFi build system for architecture-specific compilation and deployment decisions.

**Sources:** [user_space/boot_bin_gen.sh:60-72]()

## Dependencies and Requirements

The boot binary generation process requires specific Xilinx tools and cross-compilation toolchains:

**Xilinx Tools (version 2022.2 expected):**
- `xsct` - Xilinx Software Command Tool for FSBL/PMUFW generation [kernel_boot/build_boot_bin.sh:35-36](), [kernel_boot/build_zynqmp_boot_bin.sh:36]()
- `bootgen` - Boot Image Generator for BOOT.BIN creation [kernel_boot/build_boot_bin.sh:36](), [kernel_boot/build_zynqmp_boot_bin.sh:37]()
- `vitis` - For tool version detection [kernel_boot/build_zynqmp_boot_bin.sh:49]()

**Environment Setup:**
```bash
source /opt/Xilinx/Vitis/2022.2/settings64.sh
```

The script automatically sources the environment file at `$XILINX_DIR/Vitis/2022.2/settings64.sh` [user_space/boot_bin_gen.sh:28-36](), [user_space/boot_bin_gen.sh:56]()

**Cross-Compilation Toolchain (ZynqMP only):**
- `aarch64-linux-gnu-gcc` and related tools for ARM Trusted Firmware compilation [kernel_boot/build_zynqmp_boot_bin.sh:72](), [kernel_boot/build_zynqmp_boot_bin.sh:82]()

**Build Tools:**
- `git` - For downloading ARM Trusted Firmware [kernel_boot/build_zynqmp_boot_bin.sh:77]()
- `make` - For ATF compilation [kernel_boot/build_zynqmp_boot_bin.sh:72]()
- `unzip` - For XSA file extraction [user_space/boot_bin_gen.sh:92]()

**Sources:** [user_space/boot_bin_gen.sh:28-56](), [kernel_boot/build_boot_bin.sh:35-36](), [kernel_boot/build_zynqmp_boot_bin.sh:36-37]()

## Usage Example

Typical invocation of the boot binary generation script:

```bash
cd openwifi/user_space

# For Zynq-7000 platform (e.g., ANTSDR)
./boot_bin_gen.sh /opt/Xilinx antsdr /path/to/openwifi-hw/boards/antsdr/system_top.xsa

# For Zynq UltraScale+ platform (e.g., ZCU102)
./boot_bin_gen.sh /opt/Xilinx zcu102_fmcs2 /path/to/openwifi-hw/boards/zcu102_fmcs2/system_top.xsa
```

**Command-line Arguments:**
1. `XILINX_DIR` - Root directory of Xilinx installation (e.g., `/opt/Xilinx`)
2. `BOARD_NAME` - Board identifier from supported configurations
3. `XSA_FILE` - Path to hardware specification file from Vivado

The script validates all inputs before proceeding [user_space/boot_bin_gen.sh:7-50]() and provides clear error messages if any component is missing or invalid.

**Expected Execution Time:**
- Zynq platforms: 2-5 minutes (FSBL generation + bootgen)
- ZynqMP platforms: 5-15 minutes (includes ATF download/build if needed)

**Sources:** [user_space/boot_bin_gen.sh:7-10]()

## Integration with Build System

The boot binary generation integrates with the broader OpenWiFi build and deployment workflow:

```mermaid
graph TB
    Vivado["Vivado Design<br/>FPGA IP development"]
    XSA["system_top.xsa<br/>Export from Vivado"]
    Vivado --> XSA
    
    BootBinGen["boot_bin_gen.sh<br/>THIS PAGE"]
    XSA --> BootBinGen
    
    BOOTBIN["BOOT.BIN<br/>Boot binary"]
    BitBin["system_top.bit.bin<br/>Runtime FPGA binary"]
    BootBinGen --> BOOTBIN
    BootBinGen --> BitBin
    
    UpdateSD["update_sdcard.sh<br/>SD Card Provisioning<br/>(See page 3.3)"]
    BOOTBIN --> UpdateSD
    BitBin --> UpdateSD
    
    KernelPrep["prepare_kernel.sh<br/>Kernel Preparation<br/>(See page 3.1)"]
    
    KernelImg["Kernel Images<br/>Image/uImage"]
    DriverKO["Driver Modules<br/>*.ko files"]
    KernelPrep --> KernelImg
    KernelPrep --> DriverKO
    
    KernelImg --> UpdateSD
    DriverKO --> UpdateSD
    
    SDCard["Provisioned SD Card<br/>BOOT + rootfs"]
    UpdateSD --> SDCard
    
    Board["Target Board<br/>Boot & Operation"]
    SDCard --> Board
    
    RuntimeUpdate["wgd.sh remote<br/>Runtime Driver Loading<br/>(See page 3.4)"]
    BitBin -.alternative.-> RuntimeUpdate
    DriverKO -.alternative.-> RuntimeUpdate
    RuntimeUpdate -.-> Board
```

**Diagram: Boot Binary Generation in Complete Build System**

The boot binary generation process is typically executed:

1. **After Hardware Design Changes** - When FPGA design is modified in Vivado and new XSA file is generated
2. **During Initial Board Setup** - When setting up a new board type
3. **For Tool Version Updates** - When upgrading Xilinx Vitis/Vivado versions

The generated `BOOT.BIN` is mandatory for any SD card-based boot, while the `.bit.bin` file enables iterative development through runtime FPGA reconfiguration without SD card reprogramming.

**Sources:** [user_space/boot_bin_gen.sh:1-96]()

---

# Page: SD Card Provisioning

# SD Card Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_space/drv_and_fpga_package_gen.sh](user_space/drv_and_fpga_package_gen.sh)
- [user_space/sdcard_boot_update.sh](user_space/sdcard_boot_update.sh)
- [user_space/update_sdcard.sh](user_space/update_sdcard.sh)

</details>



This document explains the `update_sdcard.sh` script, which performs complete SD card provisioning for OpenWiFi-supported hardware platforms. The script creates a bootable SD card with multi-board support, allowing a single SD card to be used across different hardware platforms by organizing board-specific files in separate directories.

## 1. Partition Structure

The provisioned SD card contains two partitions with specific file organizations:

**SD Card Partition Structure**
```mermaid
graph TB
    subgraph "SD_Card"
        boot["BOOT Partition<br/>(FAT32)"]
        rootfs["rootfs Partition<br/>(EXT4)"]
    end
    
    subgraph "BOOT_Partition_Contents"
        boot_openwifi["BOOT/openwifi/"]
        boot_board1["BOOT/openwifi/zed_fmcs2/"]
        boot_board2["BOOT/openwifi/antsdr/"]
        boot_boardN["BOOT/openwifi/...other boards.../"]
        kernel32["BOOT/uImage"]
        kernel64["BOOT/Image"]
        
        board1_boot["BOOT.BIN"]
        board1_dtb["devicetree.dtb"]
        board1_bit["system_top.bit.bin"]
    end
    
    subgraph "rootfs_Partition_Contents"
        root_openwifi["rootfs/root/openwifi/"]
        root_scripts["rootfs/root/openwifi/wgd.sh<br/>fosdem.sh, sdrctl, etc."]
        
        root_boot_backup["rootfs/root/openwifi_BOOT/"]
        
        root_drv32["rootfs/root/openwifi32/"]
        root_drv32_ko["sdr.ko, xpu.ko, tx_intf.ko<br/>rx_intf.ko, openofdm_tx.ko<br/>openofdm_rx.ko, side_ch.ko"]
        
        root_drv64["rootfs/root/openwifi64/"]
        
        root_km32["rootfs/root/kernel_modules32/"]
        root_km32_files["*.ko, Module.symvers<br/>modules.builtin, modules.order"]
        
        root_km64["rootfs/root/kernel_modules64/"]
    end
    
    boot --> boot_openwifi
    boot_openwifi --> boot_board1 & boot_board2 & boot_boardN
    boot_board1 --> board1_boot & board1_dtb & board1_bit
    boot --> kernel32 & kernel64
    
    rootfs --> root_openwifi & root_boot_backup & root_drv32 & root_drv64 & root_km32 & root_km64
    root_openwifi --> root_scripts
    root_drv32 --> root_drv32_ko
    root_km32 --> root_km32_files
```

**BOOT Partition** (`SDCARD_DIR/BOOT/`):
- `BOOT/uImage` - 32-bit ARM kernel image
- `BOOT/Image` - 64-bit ARM kernel image  
- `BOOT/openwifi/<board_name>/BOOT.BIN` - Boot binary per board
- `BOOT/openwifi/<board_name>/devicetree.dtb` or `system.dtb` - Device tree per board
- `BOOT/openwifi/<board_name>/system_top.bit.bin` - FPGA bitstream per board

**rootfs Partition** (`SDCARD_DIR/rootfs/root/`):
- `openwifi/` - User-space scripts and utilities (board-independent)
- `openwifi_BOOT/` - Backup copy of BOOT partition contents
- `openwifi32/` - OpenWiFi driver modules for 32-bit architecture
- `openwifi64/` - OpenWiFi driver modules for 64-bit architecture
- `kernel_modules32/` - All kernel modules for 32-bit builds
- `kernel_modules64/` - All kernel modules for 64-bit builds

Sources: [user_space/update_sdcard.sh:65-82](), [user_space/update_sdcard.sh:102-130](), [user_space/update_sdcard.sh:133-186]()

## 2. Script Overview

The `update_sdcard.sh` script orchestrates the complete SD card provisioning workflow:

**update_sdcard.sh Workflow**
```mermaid
flowchart TD
    start["update_sdcard.sh"]
    
    params["Parse Parameters<br/>OPENWIFI_HW_IMG_DIR<br/>XILINX_DIR<br/>SDCARD_DIR<br/>SKIP_FLAGS<br/>BOARD_NAME_ALL"]
    
    validate["Validate Paths<br/>Check OPENWIFI_DIR/LICENSE<br/>Check XILINX_DIR/Vitis<br/>Check OPENWIFI_HW_IMG_DIR/boards/<br/>Check SDCARD_DIR/BOOT/<br/>Check SDCARD_DIR/rootfs/"]
    
    skip_kernel{"SKIP_KERNEL_BUILD<br/>== 0?"}
    prep_kernel["prepare_kernel.sh 32<br/>prepare_kernel.sh 64"]
    
    skip_boot{"SKIP_BOOT<br/>== 0?"}
    boot_loop["For each board in<br/>BOARD_NAME_ALL"]
    boot_gen["boot_bin_gen.sh"]
    dtc_compile["dtc -I dts -O dtb"]
    copy_boot["Copy to SDCARD_DIR/BOOT/<br/>openwifi/BOARD_NAME/"]
    copy_kernels["Copy uImage and Image<br/>to SDCARD_DIR/BOOT/"]
    
    skip_rootfs{"SKIP_rootfs<br/>== 0?"}
    clean_userspace["git clean -dxf user_space/"]
    copy_scripts["Copy user_space/ to<br/>rootfs/root/openwifi/"]
    backup_boot["Copy BOOT/openwifi/ to<br/>rootfs/root/openwifi_BOOT/"]
    
    arch_loop["For each architecture<br/>32 and 64"]
    make_drivers["make_all.sh ARCH_OPTION"]
    copy_drivers["Copy *.ko to<br/>rootfs/root/openwifiARCH/"]
    copy_kernel_mods["Copy kernel modules to<br/>rootfs/root/kernel_modulesARCH/"]
    
    sync_fs["sync filesystems"]
    umount["umount BOOT and rootfs"]
    
    start --> params --> validate
    validate --> skip_kernel
    skip_kernel -->|Yes| prep_kernel
    skip_kernel -->|No| skip_boot
    prep_kernel --> skip_boot
    
    skip_boot -->|Yes| boot_loop
    boot_loop --> boot_gen --> dtc_compile --> copy_boot
    copy_boot --> boot_loop
    boot_loop --> copy_kernels
    skip_boot -->|No| skip_rootfs
    copy_kernels --> skip_rootfs
    
    skip_rootfs -->|Yes| clean_userspace
    clean_userspace --> copy_scripts --> backup_boot --> arch_loop
    arch_loop --> make_drivers --> copy_drivers --> copy_kernel_mods
    copy_kernel_mods --> arch_loop
    skip_rootfs -->|No| sync_fs
    arch_loop --> sync_fs
    
    sync_fs --> umount
```

Sources: [user_space/update_sdcard.sh:1-199]()

## 3. Command-Line Interface

### 3.1 Basic Usage

```bash
./update_sdcard.sh OPENWIFI_HW_IMG_DIR XILINX_DIR SDCARD_DIR [SKIP_FLAGS] [BOARD_NAMES]
```

**Required Parameters:**
- `OPENWIFI_HW_IMG_DIR` - Path to openwifi-hw-img repository containing board-specific `.xsa` files
- `XILINX_DIR` - Xilinx tool installation directory (must contain `Vitis/` subdirectory)
- `SDCARD_DIR` - Mount point for SD card (must have `BOOT/` and `rootfs/` subdirectories)

**Optional Parameters:**
- `SKIP_FLAGS` - Bitmask to skip processing steps (default: 0)
- `BOARD_NAMES` - Space-separated board list (default: all 11 supported boards)

Sources: [user_space/update_sdcard.sh:10-14]()

### 3.2 Skip Flags

The fourth parameter is a bitmask controlling which operations to skip:

| Bit | Value | Flag Name | Description |
|-----|-------|-----------|-------------|
| 0 | 1 | `SKIP_KERNEL_BUILD` | Skip `prepare_kernel.sh` for both architectures |
| 1 | 2 | `SKIP_BOOT` | Skip BOOT partition provisioning |
| 2 | 4 | `SKIP_rootfs` | Skip rootfs partition provisioning |

**Examples:**
```bash
# Full provisioning (nothing skipped)
./update_sdcard.sh ~/openwifi-hw-img /opt/Xilinx /media/sdcard 0

# Skip kernel build only (flag = 1)
./update_sdcard.sh ~/openwifi-hw-img /opt/Xilinx /media/sdcard 1

# Skip BOOT provisioning only (flag = 2)
./update_sdcard.sh ~/openwifi-hw-img /opt/Xilinx /media/sdcard 2

# Skip kernel build and BOOT provisioning (flag = 1 + 2 = 3)
./update_sdcard.sh ~/openwifi-hw-img /opt/Xilinx /media/sdcard 3

# Skip rootfs only (flag = 4)
./update_sdcard.sh ~/openwifi-hw-img /opt/Xilinx /media/sdcard 4
```

Sources: [user_space/update_sdcard.sh:16-27]()

### 3.3 Board Selection

The fifth parameter specifies which boards to provision. If omitted, all 11 supported boards are processed:

```bash
# Single board
./update_sdcard.sh ~/openwifi-hw-img /opt/Xilinx /media/sdcard 0 "zed_fmcs2"

# Multiple boards
./update_sdcard.sh ~/openwifi-hw-img /opt/Xilinx /media/sdcard 0 "antsdr zcu102_fmcs2"

# All boards (default)
./update_sdcard.sh ~/openwifi-hw-img /opt/Xilinx /media/sdcard 0
```

Default board list: `sdrpi antsdr antsdr_e200 e310v2 zc706_fmcs2 zed_fmcs2 zc702_fmcs2 adrv9361z7035 adrv9364z7020 zcu102_fmcs2 neptunesdr`

Sources: [user_space/update_sdcard.sh:29-33]()

## 4. Multi-Board Support Architecture

A key feature of `update_sdcard.sh` is multi-board support, allowing a single SD card to boot multiple hardware platforms. Board-specific files are organized in per-board subdirectories within `BOOT/openwifi/`.

**Multi-Board Directory Structure**
```mermaid
graph TB
    subgraph "Multi_Board_SD_Card_Layout"
        boot_root["BOOT/"]
        openwifi_dir["BOOT/openwifi/"]
        
        board1["zed_fmcs2/"]
        board2["antsdr/"]
        board3["zcu102_fmcs2/"]
        
        board1_files["BOOT.BIN<br/>devicetree.dtb<br/>system_top.bit.bin"]
        board2_files["BOOT.BIN<br/>devicetree.dtb<br/>system_top.bit.bin"]
        board3_files["BOOT.BIN<br/>system.dtb<br/>system_top.bit.bin"]
        
        shared_kernel32["uImage<br/>(32-bit kernel)"]
        shared_kernel64["Image<br/>(64-bit kernel)"]
    end
    
    boot_root --> openwifi_dir
    boot_root --> shared_kernel32
    boot_root --> shared_kernel64
    
    openwifi_dir --> board1 & board2 & board3
    board1 --> board1_files
    board2 --> board2_files
    board3 --> board3_files
```

### 4.1 BOOT Partition Provisioning

The script provisions the BOOT partition by iterating through each board in `BOARD_NAME_ALL`:

**Per-Board Processing:**
1. Determine device tree filename based on architecture:
   - ZynqMP boards (zcu102_*): `system.dtb`
   - Zynq boards (all others): `devicetree.dtb`

2. Call `boot_bin_gen.sh` for each board to generate BOOT.BIN

3. Compile device tree source (`.dts`) to binary (`.dtb`) using `dtc`

4. Create board-specific directory: `SDCARD_DIR/BOOT/openwifi/<board_name>/`

5. Copy three files to board directory:
   - `BOOT.BIN`
   - `devicetree.dtb` or `system.dtb`
   - `system_top.bit.bin`

6. Copy shared kernel images to BOOT root:
   - `Image` (64-bit) from `adi-linux-64/arch/arm64/boot/Image`
   - `uImage` (32-bit) from `adi-linux/arch/arm/boot/uImage`

Sources: [user_space/update_sdcard.sh:104-130]()

### 4.2 Board Detection at Boot

At runtime, the board loads its specific files from the appropriate subdirectory. The `wgd.sh` script (see page 3.4) handles board detection and loads the correct FPGA bitstream and drivers.

Sources: [user_space/update_sdcard.sh:119-122]()

## 5. Kernel and Driver Provisioning

### 5.1 Dual-Architecture Kernel Build

The script builds Linux kernels for both 32-bit and 64-bit ARM architectures to support all hardware platforms:

**Kernel Build Process:**
```mermaid
graph LR
    prep_kernel["prepare_kernel.sh"]
    
    kernel32_src["adi-linux/<br/>(32-bit)"]
    kernel64_src["adi-linux-64/<br/>(64-bit)"]
    
    kernel32_img["arch/arm/boot/uImage"]
    kernel64_img["arch/arm64/boot/Image"]
    
    boot_part["SDCARD_DIR/BOOT/"]
    
    prep_kernel -->|XILINX_DIR 32| kernel32_src
    prep_kernel -->|XILINX_DIR 64| kernel64_src
    
    kernel32_src --> kernel32_img
    kernel64_src --> kernel64_img
    
    kernel32_img --> boot_part
    kernel64_img --> boot_part
```

The script calls `prepare_kernel.sh` twice if `SKIP_KERNEL_BUILD == 0`:
- `./prepare_kernel.sh $XILINX_DIR 32` - Builds adi-linux (Zynq/32-bit)
- `./prepare_kernel.sh $XILINX_DIR 64` - Builds adi-linux-64 (ZynqMP/64-bit)

Sources: [user_space/update_sdcard.sh:93-99]()

### 5.2 rootfs Provisioning Workflow

The rootfs partition is populated with user-space tools, drivers, and kernel modules for both architectures:

**rootfs Provisioning Steps:**

1. **Clean and copy user-space tools:**
   ```bash
   cd $OPENWIFI_DIR/user_space/
   git clean -dxf ./
   ```
   Copies all scripts (wgd.sh, sdrctl, etc.) to `rootfs/root/openwifi/`

2. **Create BOOT backup:**
   Copies `BOOT/openwifi/` to `rootfs/root/openwifi_BOOT/` for runtime access

3. **Build and install drivers for both architectures:**
   - Iterate through `ARCH_OPTION_ALL="32 64"`
   - For each architecture:
     - Clean driver tree: `git clean -dxf driver/`
     - Build drivers: `./make_all.sh $XILINX_DIR $ARCH_OPTION`
     - Copy OpenWiFi drivers to `rootfs/root/openwifi$ARCH_OPTION/`:
       - sdr.ko
       - xpu.ko
       - tx_intf.ko
       - rx_intf.ko
       - openofdm_tx.ko
       - openofdm_rx.ko
       - side_ch.ko
     - Copy all kernel modules to `rootfs/root/kernel_modules$ARCH_OPTION/`
     - Copy module metadata files:
       - Module.symvers
       - modules.builtin
       - modules.builtin.modinfo
       - modules.order

Sources: [user_space/update_sdcard.sh:136-179]()

### 5.3 Architecture-Specific Directory Mapping

| Directory | Architecture | Contents | Source |
|-----------|-------------|----------|--------|
| `openwifi32/` | 32-bit ARM | OpenWiFi driver modules | driver/ build with ARCH=32 |
| `openwifi64/` | 64-bit ARM | OpenWiFi driver modules | driver/ build with ARCH=64 |
| `kernel_modules32/` | 32-bit ARM | All kernel modules + metadata | adi-linux/ |
| `kernel_modules64/` | 64-bit ARM | All kernel modules + metadata | adi-linux-64/ |

Sources: [user_space/update_sdcard.sh:160-179]()

## 6. Supported Hardware Platforms

The script provisions SD cards for 11 hardware platforms across two architecture families:

| Board Name | Architecture | SoC | Kernel | Device Tree | Notes |
|------------|--------------|-----|--------|-------------|-------|
| sdrpi | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | Low-cost RPi-based |
| antsdr | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | Portable SDR |
| antsdr_e200 | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | Extended range |
| e310v2 | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | USRP E310v2 |
| zc706_fmcs2 | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | Dev board + FMCS2 |
| zed_fmcs2 | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | ZedBoard + FMCS2 |
| zc702_fmcs2 | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | Dev board + FMCS2 |
| adrv9361z7035 | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | AD9361 RF board |
| adrv9364z7020 | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | AD9364 RF board |
| neptunesdr | Zynq-7000 | 32-bit ARM | uImage | devicetree.dtb | Custom board |
| zcu102_fmcs2 | ZynqMP | 64-bit ARM | Image | system.dtb | High-end dev + FMCS2 |

**Architecture Determination Logic:**
```bash
if [ "$BOARD_NAME_TMP" == "zcu102_fmcs2" ] || [ "$BOARD_NAME_TMP" == "zcu102_9371" ]; then
    dtb_filename_tmp="system.dtb"
    dts_filename_tmp="system.dts"
else
    dtb_filename_tmp="devicetree.dtb"
    dts_filename_tmp="devicetree.dts"
    kernel_img_filename_tmp=$OPENWIFI_DIR/$LINUX_KERNEL_SRC_DIR_NAME32/arch/arm/boot/uImage
fi
```

Sources: [user_space/update_sdcard.sh:29](), [user_space/update_sdcard.sh:106-113]()

## 7. Script Validation and Error Handling

The script performs validation before provisioning to prevent errors:

**Validation Sequence:**
```mermaid
flowchart TD
    start["Start Validation"]
    
    check_args["Check argument count<br/>Must be >= 3"]
    parse_skip["Parse SKIP_FLAGS<br/>Extract bit values"]
    parse_boards["Parse BOARD_NAME_ALL<br/>Default or custom list"]
    
    check_openwifi["Check OPENWIFI_DIR/LICENSE<br/>exists"]
    check_xilinx["Check XILINX_DIR/Vitis/<br/>exists"]
    check_hw_img["Check OPENWIFI_HW_IMG_DIR/boards/<br/>exists"]
    
    check_boot["Check SDCARD_DIR/BOOT/<br/>directory exists"]
    clean_boot["Clean BOOT partition:<br/>rm README.txt<br/>rm socfpga_*<br/>rm versal-*"]
    
    check_rootfs["Check SDCARD_DIR/rootfs/<br/>directory exists"]
    
    proceed["Proceed with provisioning"]
    abort["Exit with error"]
    
    start --> check_args
    check_args -->|"< 3 args"| abort
    check_args -->|">= 3 args"| parse_skip
    parse_skip --> parse_boards
    
    parse_boards --> check_openwifi
    check_openwifi -->|Not found| abort
    check_openwifi -->|Found| check_xilinx
    check_xilinx -->|Not found| abort
    check_xilinx -->|Found| check_hw_img
    check_hw_img -->|Not found| abort
    check_hw_img -->|Found| check_boot
    
    check_boot -->|Not found| abort
    check_boot -->|Found| clean_boot
    clean_boot --> check_rootfs
    
    check_rootfs -->|Not found| abort
    check_rootfs -->|Found| proceed
```

**Validation Checks:**

1. **Argument Count:** Minimum 3 required parameters
2. **OpenWiFi Directory:** `OPENWIFI_DIR/LICENSE` must exist
3. **Xilinx Tools:** `XILINX_DIR/Vitis/` must exist
4. **Hardware Images:** `OPENWIFI_HW_IMG_DIR/boards/` must exist
5. **SD Card Mount:** Both `SDCARD_DIR/BOOT/` and `SDCARD_DIR/rootfs/` must exist

The script exits with an error message if any validation fails.

Sources: [user_space/update_sdcard.sh:10-82]()

## 8. Filesystem Synchronization and Unmounting

The script concludes with filesystem operations to ensure data integrity:

**Final Operations:**
```bash
cd $SDCARD_DIR/BOOT
sync
cd $SDCARD_DIR/rootfs
sync

sudo umount $SDCARD_DIR/BOOT/
sudo umount $SDCARD_DIR/rootfs/
```

**Synchronization Process:**
1. Navigate to BOOT partition
2. Execute `sync` to flush filesystem buffers
3. Navigate to rootfs partition  
4. Execute `sync` to flush filesystem buffers
5. Unmount BOOT partition
6. Unmount rootfs partition

The `sync` commands ensure all pending writes complete before unmounting, preventing data corruption.

Sources: [user_space/update_sdcard.sh:190-198]()

## 8. Troubleshooting and Tips

1. **SD Card Partition Structure**:
   - BOOT partition should be FAT32 formatted
   - rootfs partition should be EXT4 formatted

2. **Common Issues**:
   - Ensure adequate space on SD card (at least 8GB recommended)
   - Verify the SD card is properly mounted before running update scripts
   - Check that all file paths (OPENWIFI_HW_IMG_DIR, XILINX_DIR, SDCARD_DIR) are correct
   - Ensure user has proper permissions to read/write to the SD card

3. **SD Card Verification**:
   - After running the update script, verify both BOOT and rootfs partitions contain the expected files
   - Check that BOOT.BIN, device tree, and kernel image are available in the BOOT partition
   - Verify that driver modules are present in the rootfs partition

Sources: [user_space/update_sdcard.sh:65-83]()

---

# Page: Runtime Driver Loading

# Runtime Driver Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_space/fosdem-11ag.sh](user_space/fosdem-11ag.sh)
- [user_space/fosdem.sh](user_space/fosdem.sh)
- [user_space/load_fpga_img.sh](user_space/load_fpga_img.sh)
- [user_space/system_top.bif](user_space/system_top.bif)
- [user_space/wgd.sh](user_space/wgd.sh)

</details>



## Purpose and Scope

This document explains the runtime driver loading mechanism in OpenWiFi, which enables loading kernel modules and FPGA images without system reboot. The primary tool is the `wgd.sh` script, which coordinates the unloading of existing drivers, optional FPGA reconfiguration, and loading of new driver modules in the correct order.

Runtime driver loading is essential for:
- Rapid development iteration without rebooting hardware
- Switching between different FPGA images and driver versions
- Remote updates from development host via FTP
- Testing different configurations with varying test modes

For information about initial system setup and SD card provisioning, see [SD Card Provisioning](#3.3). For post-loading network configuration, see [Network Configuration Scripts](#4.2).

---

## Driver Loading Architecture

The OpenWiFi driver stack consists of multiple kernel modules that must be loaded in a specific dependency order. The system also requires FPGA reconfiguration when switching hardware implementations.

### Module Dependency Structure

```mermaid
graph TB
    subgraph "Prerequisite Modules"
        xilinx_dma["xilinx_dma.ko<br/>DMA engine driver"]
        mac80211["mac80211<br/>Kernel module<br/>(modprobe)"]
    end
    
    subgraph "FPGA Hardware Reconfiguration"
        fpga_mgr["FPGA Manager<br/>/sys/class/fpga_manager/fpga0"]
        bitstream["system_top.bit.bin<br/>FPGA image"]
        rf_reset["AD9361 Reset<br/>SPI unbind/bind"]
    end
    
    subgraph "OpenWiFi Driver Modules (Load Order)"
        tx_intf["tx_intf.ko<br/>TX interface driver"]
        rx_intf["rx_intf.ko<br/>RX interface driver"]
        openofdm_tx["openofdm_tx.ko<br/>TX OFDM driver"]
        openofdm_rx["openofdm_rx.ko<br/>RX OFDM driver"]
        xpu["xpu.ko<br/>MAC controller driver"]
        sdr["sdr.ko<br/>Main WiFi driver<br/>(test_mode parameter)"]
    end
    
    subgraph "Post-Load Configuration"
        rf_init["rf_init_11n.sh<br/>RF initialization"]
        agc_settings["agc_settings.sh<br/>AGC configuration"]
    end
    
    xilinx_dma --> tx_intf
    xilinx_dma --> rx_intf
    mac80211 --> sdr
    
    bitstream --> fpga_mgr
    fpga_mgr --> rf_reset
    rf_reset --> tx_intf
    
    tx_intf --> xpu
    rx_intf --> xpu
    openofdm_tx --> xpu
    openofdm_rx --> xpu
    xpu --> sdr
    
    sdr --> rf_init
    rf_init --> agc_settings
```

**Sources:** [user_space/wgd.sh:70-74](), [user_space/wgd.sh:159-170](), [user_space/load_fpga_img.sh:22-33]()

---

## wgd.sh Script Operation

The `wgd.sh` script is the primary tool for runtime driver loading. It handles multiple loading scenarios through its argument parsing logic.

### Command-Line Interface

| Argument Pattern | Behavior | test_mode Source |
|-----------------|----------|------------------|
| No arguments | Load from current directory | Default: 0 |
| Single number | Load from current directory | Argument value |
| `remote` | Download from FTP and load | 3rd arg or default: 0 |
| `remote <dir>` | Download to `<dir>` and load | 3rd arg or default: 0 |
| `remote <dir> <num>` | Download to `<dir>` and load | Argument value |
| `<directory>` | Load from specified directory | 2nd arg or default: 0 |
| `<file.tar.gz>` | Unpack and load | 2nd arg or default: 0 |

**Sources:** [user_space/wgd.sh:7-20](), [user_space/wgd.sh:80-112]()

### Script Workflow

```mermaid
flowchart TD
    Start["wgd.sh invoked"] --> ParseArgs["Parse Arguments<br/>Lines 80-112"]
    ParseArgs --> SetVars["Set Variables:<br/>TARGET_DIR<br/>DOWNLOAD_FLAG<br/>test_mode"]
    
    SetVars --> CheckTarGz{"Argument is<br/>.tar.gz?"}
    CheckTarGz -->|Yes| UnpackTar["Extract tarball<br/>Lines 94-101<br/>tar -zxvf<br/>Copy .ko and .bit.bin<br/>to TARGET_DIR"]
    CheckTarGz -->|No| CheckRemote{"Argument is<br/>'remote'?"}
    
    CheckRemote -->|Yes| SetDownload["DOWNLOAD_FLAG=1<br/>Line 84"]
    CheckRemote -->|No| CheckDir{"Is directory?"}
    CheckDir -->|Yes| UseDir["TARGET_DIR=argument"]
    CheckDir -->|No| IsNumber{"Is number?"}
    IsNumber -->|Yes| SetTestMode["test_mode=argument<br/>TARGET_DIR=./"]
    
    UnpackTar --> ValidateDir
    SetDownload --> ValidateDir
    UseDir --> ValidateDir
    SetTestMode --> ValidateDir
    
    ValidateDir["Validate TARGET_DIR<br/>Lines 126-133"] --> StopServices["Stop Services:<br/>Lines 137-142<br/>- killall hostapd<br/>- stop dhcpcd<br/>- killall dhcpd<br/>- killall wpa_supplicant<br/>- ifconfig sdr0 down<br/>- rmmod sdr"]
    
    StopServices --> DownloadCheck{"DOWNLOAD_FLAG<br/>== 1?"}
    DownloadCheck -->|Yes| DownloadFPGA["download_module fpga<br/>Line 147<br/>wget from FTP"]
    DownloadCheck -->|No| CheckFPGA
    
    DownloadFPGA --> CheckFPGA{"system_top.bit.bin<br/>exists?"}
    CheckFPGA -->|Yes| LoadFPGA["load_fpga_img.sh<br/>Line 151<br/>Reconfigure FPGA"]
    CheckFPGA -->|No| SkipFPGA["Skip FPGA reload<br/>Line 153"]
    
    LoadFPGA --> RFInit["rf_init_11n.sh<br/>Line 157"]
    SkipFPGA --> RFInit
    
    RFInit --> LoopModules["Loop through modules:<br/>tx_intf, rx_intf,<br/>openofdm_tx, openofdm_rx,<br/>xpu, sdr<br/>Lines 159-170"]
    
    LoopModules --> DownloadMod{"DOWNLOAD_FLAG?"}
    DownloadMod -->|Yes| DownloadKO["download_module<br/>wget .ko from FTP"]
    DownloadMod -->|No| InsertMod
    
    DownloadKO --> InsertMod["insert_check_module<br/>Lines 49-63<br/>- rmmod<br/>- insmod<br/>- checkModule"]
    
    InsertMod --> CheckSuccess{"Module<br/>loaded?"}
    CheckSuccess -->|No| Exit["exit 1"]
    CheckSuccess -->|Yes| NextMod{"More<br/>modules?"}
    
    NextMod -->|Yes| LoopModules
    NextMod -->|No| AGCSettings["agc_settings.sh 1<br/>Line 175"]
    
    AGCSettings --> Complete["Complete"]
```

**Sources:** [user_space/wgd.sh:1-180]()

### Module Loading Functions

The script uses helper functions to modularize the loading process:

**`checkModule()`** [user_space/wgd.sh:22-31]()
- Verifies if a kernel module is loaded using `lsmod`
- Returns 0 if loaded, 1 if not loaded

**`download_module()`** [user_space/wgd.sh:33-47]()
- Downloads modules from FTP server at `192.168.10.1`
- Special handling for `fpga` (downloads `system_top.bit.bin`)
- Driver modules downloaded from `/driver/<module>/<module>.ko` except `sdr.ko` from `/driver/sdr.ko`

**`insert_check_module()`** [user_space/wgd.sh:49-63]()
- Removes existing module with `rmmod`
- Inserts new module with `insmod`
- For `sdr.ko`, passes `test_mode` parameter
- Verifies successful loading and exits on failure

**Sources:** [user_space/wgd.sh:22-63]()

---

## FPGA Image Loading

The `load_fpga_img.sh` script handles FPGA reconfiguration through the Linux FPGA Manager framework. This script is called by `wgd.sh` when a bitstream file is present.

### FPGA Loading Process

```mermaid
flowchart TD
    Start["load_fpga_img.sh"] --> GetFilename["Get FPGA image filename<br/>Lines 8-12<br/>Default: system_top.bit.bin"]
    
    GetFilename --> DetectPlatform["Detect platform type<br/>Line 14<br/>/proc/device-tree/compatible"]
    
    DetectPlatform --> UnloadDrivers["Unload Drivers:<br/>Lines 22-32<br/>- ifconfig sdr0 down<br/>- rmmod sdr<br/>- rmmod openofdm_rx<br/>- rmmod openofdm_tx<br/>- rmmod rx_intf<br/>- rmmod tx_intf<br/>- rmmod xpu"]
    
    UnloadDrivers --> CheckBitstream{"Bitstream file<br/>exists?"}
    
    CheckBitstream -->|Yes| ConfigFPGA["Configure FPGA Manager:<br/>Lines 37-40<br/>1. echo 0 > flags<br/>2. Copy to /lib/firmware/<br/>3. echo filename > firmware"]
    CheckBitstream -->|No| SkipLoad["Skip FPGA load"]
    
    ConfigFPGA --> SetDevNames["Set device names based<br/>on platform:<br/>Lines 48-56<br/>Zynq-7000 vs ZynqMP"]
    SkipLoad --> SetDevNames
    
    SetDevNames --> WaitSPI["Wait for SPI device<br/>Lines 58-62"]
    
    WaitSPI --> UnbindSPI["Unbind/Bind AD9361 SPI<br/>Lines 63-65<br/>spi0.0 or spi1.0"]
    
    UnbindSPI --> WaitADC["Wait for ADC device<br/>Lines 76-80"]
    
    WaitADC --> UnbindADC["Unbind/Bind cf_axi_adc<br/>Lines 81-83<br/>ADC_DEVNAME"]
    
    UnbindADC --> Complete["Complete<br/>RF ready for re-init"]
```

**Sources:** [user_space/load_fpga_img.sh:1-88]()

### Platform-Specific Device Names

The script detects the platform type and sets appropriate device names for AD9361 reset:

| Platform | SPI Device | DDS Device | ADC Device |
|----------|-----------|------------|------------|
| Zynq-7000 (`xlnx,zynq-7000`) | `spi0.0` | `79024000.cf-ad9361-dds-core-lpc` | `79020000.cf-ad9361-lpc` |
| ZynqMP (other) | `spi1.0` | `99024000.cf-ad9361-dds-core-lpc` | `99020000.cf-ad9361-lpc` |

**Sources:** [user_space/load_fpga_img.sh:48-56]()

### FPGA Manager Interface

The Linux FPGA Manager is controlled through sysfs:

1. **Set flags** [user_space/load_fpga_img.sh:37](): `echo 0 > /sys/class/fpga_manager/fpga0/flags`
2. **Copy bitstream** [user_space/load_fpga_img.sh:39](): `cp $fpga_img_filename /lib/firmware/`
3. **Trigger load** [user_space/load_fpga_img.sh:40](): `echo $fpga_img_filename_core > /sys/class/fpga_manager/fpga0/firmware`

The FPGA Manager handles the partial reconfiguration, updating the programmable logic while the processing system continues running.

**Sources:** [user_space/load_fpga_img.sh:36-41]()

---

## Remote Update Workflow

The remote update feature enables development iterations without SD card reprogramming. The host development machine runs an FTP server, and the target board downloads updated files.

### FTP Server Structure

```mermaid
graph LR
    subgraph "Development Host: 192.168.10.1"
        FTPRoot["FTP Root Directory"]
        DriverDir["driver/<br/>sdr.ko<br/>tx_intf/, rx_intf/, etc."]
        UserSpaceDir["user_space/<br/>system_top.bit.bin"]
    end
    
    subgraph "Target Board"
        WgdScript["wgd.sh remote"]
        TargetDir["TARGET_DIR/<br/>Downloaded files"]
        LoadedMods["Loaded Modules"]
    end
    
    DriverDir --> WgdScript
    UserSpaceDir --> WgdScript
    WgdScript --> TargetDir
    TargetDir --> LoadedMods
    
    FTPRoot --> DriverDir
    FTPRoot --> UserSpaceDir
```

**Sources:** [user_space/wgd.sh:38-44]()

### Download Paths

The `download_module()` function constructs FTP URLs based on module type:

- **FPGA image**: `ftp://192.168.10.1/user_space/system_top.bit.bin` [user_space/wgd.sh:38]()
- **sdr.ko**: `ftp://192.168.10.1/driver/sdr.ko` [user_space/wgd.sh:41]()
- **Other drivers**: `ftp://192.168.10.1/driver/<module>/<module>.ko` [user_space/wgd.sh:43]()

### Remote Update Sequence

```mermaid
sequenceDiagram
    participant User
    participant Board as "Target Board<br/>wgd.sh"
    participant FTP as "FTP Server<br/>192.168.10.1"
    participant FPGA as "FPGA Manager"
    participant Kernel as "Kernel"
    
    User->>Board: wgd.sh remote <dir> <test_mode>
    Board->>Board: Set DOWNLOAD_FLAG=1
    Board->>Board: Stop hostapd, dhcpcd, etc.
    Board->>Board: rmmod sdr
    
    Board->>FTP: wget system_top.bit.bin
    FTP-->>Board: bitstream file
    Board->>Board: sync
    
    Board->>FPGA: load_fpga_img.sh
    FPGA->>FPGA: Reconfigure PL
    FPGA->>Kernel: Reset AD9361 drivers
    
    loop For each module
        Board->>FTP: wget <module>.ko
        FTP-->>Board: .ko file
        Board->>Board: sync
        Board->>Kernel: rmmod <module>
        Board->>Kernel: insmod <module>.ko
        Board->>Board: Verify with lsmod
    end
    
    Board->>Board: rf_init_11n.sh
    Board->>Board: agc_settings.sh 1
    Board-->>User: Complete
```

**Sources:** [user_space/wgd.sh:83-90](), [user_space/wgd.sh:146-170]()

---

## Test Mode Parameter

The `test_mode` parameter is passed only to `sdr.ko` during module insertion [user_space/wgd.sh:54](), [user_space/wgd.sh:165-166](). This parameter controls driver behavior for testing and debugging.

### Test Mode Usage

```bash
# Load with default test_mode=0
./wgd.sh

# Load with test_mode=1
./wgd.sh 1

# Remote load with test_mode=2
./wgd.sh remote target_dir 2

# Load from directory with test_mode=3
./wgd.sh /path/to/drivers 3

# Unpack tarball with test_mode=4
./wgd.sh drv_and_fpga.tar.gz 4
```

The `test_mode` value is a bitmask interpreted by `sdr.ko`. The script also calculates `tx_offset_tuning_enable` based on `test_mode` [user_space/wgd.sh:118-124](), though this is currently disabled in the code.

**Sources:** [user_space/wgd.sh:78](), [user_space/wgd.sh:109-111](), [user_space/wgd.sh:118-124]()

---

## Tarball Deployment

The script supports deployment from compressed tarballs, typically generated by `drv_and_fpga_package_gen.sh`.

### Tarball Processing

When a `.tar.gz` file is provided as the first argument [user_space/wgd.sh:92-101]():

1. **Extract target directory**: Strip `.tar.gz` extension from filename
2. **Create directory**: `mkdir -p $TARGET_DIR`
3. **Clear existing files**: `rm -rf $TARGET_DIR/*`
4. **Extract archive**: `tar -zxvf $1 -C $TARGET_DIR`
5. **Flatten structure**: Use `find` to copy all `.ko` and `.bit.bin` files to `$TARGET_DIR` root
6. **Load normally**: Proceed with standard loading sequence

This flattening step ensures that regardless of the tarball's internal directory structure, all kernel modules and the FPGA image are accessible at the target directory root.

**Sources:** [user_space/wgd.sh:92-101]()

---

## Integration with Network Configuration

The driver loading scripts are often called from network setup scripts that establish WiFi operation modes.

### fosdem.sh Example

```mermaid
flowchart LR
    Start["fosdem.sh"] --> Kill["killall hostapd<br/>killall webfsd<br/>Lines 14-15"]
    Kill --> CdDir["cd ~/openwifi<br/>Line 17"]
    CdDir --> IfConfig["ifconfig sdr0 192.168.13.1<br/>Line 20"]
    IfConfig --> DHCP["Restart DHCP server<br/>Lines 21-23"]
    DHCP --> Hostapd["hostapd hostapd-openwifi.conf &<br/>Line 24"]
    Hostapd --> WebServer["Start webfsd<br/>Lines 26-27"]
    WebServer --> Route["route add default gw 192.168.10.1<br/>Line 28"]
    Route --> AGC["agc_settings.sh 1<br/>Line 30"]
```

The commented-out lines [user_space/fosdem.sh:7-12](), [user_space/fosdem.sh:18-19]() show that `wgd.sh` was previously called from within these scripts, but the current pattern separates driver loading from network configuration, allowing users to load drivers once and then run different network configurations.

**Sources:** [user_space/fosdem.sh:1-31](), [user_space/fosdem-11ag.sh:1-31]()

---

## Pre-Loading Services Management

Before loading new drivers, `wgd.sh` ensures clean system state by stopping network services and interfaces that may be using the existing driver [user_space/wgd.sh:137-144]():

1. **hostapd**: WiFi Access Point daemon
2. **dhcpcd**: DHCP client service (prevents secondary IP assignment to sdr0)
3. **dhcpd**: DHCP server daemon
4. **wpa_supplicant**: WiFi client authentication
5. **sdr0 interface**: Bring down the WiFi interface
6. **sdr module**: Unload the main driver

This sequence prevents conflicts during driver reload and ensures proper cleanup of existing connections.

**Sources:** [user_space/wgd.sh:137-144]()

---

## Post-Loading Configuration

After all drivers are loaded, two critical configuration steps execute:

### RF Initialization

The `rf_init_11n.sh` script [user_space/wgd.sh:157]() configures the AD9361 RF transceiver for 802.11n operation. This includes:
- Setting TX/RX frequencies
- Configuring sample rates
- Initializing gain tables
- Setting bandwidth filters

### AGC Configuration

The `agc_settings.sh` script [user_space/wgd.sh:175]() configures the Automatic Gain Control parameters. The argument `1` enables standard AGC mode.

**Sources:** [user_space/wgd.sh:157](), [user_space/wgd.sh:175]()

---

## Common Usage Patterns

### Development Iteration

```bash
# Initial load from current directory
cd ~/openwifi
./wgd.sh

# After building new drivers on development host
./wgd.sh remote test_build 1

# Load specific FPGA image
./wgd.sh remote custom_fpga_dir 0
```

### Production Deployment

```bash
# Deploy from pre-packaged tarball
./wgd.sh drv_and_fpga_20231215.tar.gz

# Load with production test_mode
./wgd.sh production_drivers 0
```

### Debug Configuration

```bash
# Load with specific test_mode for debugging
./wgd.sh 7

# Load from custom build directory
./wgd.sh /mnt/usb/debug_build 15
```

**Sources:** [user_space/wgd.sh:7-20]()

---

# Page: Configuration and Control

# User Tools and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/app_notes/driver_stat.md](doc/app_notes/driver_stat.md)
- [doc/app_notes/frequent_trick.md](doc/app_notes/frequent_trick.md)
- [doc/app_notes/perf_counter.md](doc/app_notes/perf_counter.md)
- [doc/known_issue/notter.md](doc/known_issue/notter.md)
- [user_space/set_lbt_th.sh](user_space/set_lbt_th.sh)

</details>



This document introduces the command-line tools and interfaces available for controlling and interacting with the OpenWifi system. It covers control utilities, packet injection tools, monitoring interfaces, and various configuration scripts that enable users to manipulate the OpenWifi platform. For information about CSI and IQ data visualization specifically, see [CSI and IQ Data Visualization](#4.2). For access point configuration details, see [Access Point Configuration](#4.3).

## Overview of User Interface Architecture

OpenWifi provides several layers of user interfaces to control and monitor the system, ranging from low-level register access to high-level network configuration tools.

```mermaid
graph TD
    subgraph "User Space Tools"
        sdrctl["sdrctl<br>(Main Control Tool)"]
        conf_scripts["Configuration Scripts<br>set_lbt_th.sh, nav_disable.sh, etc."]
        inject["inject_80211<br>(Packet Injection)"]
        side_ch_ctl["side_ch_ctl<br>(CSI/IQ Capture Control)"]
        vis_tools["Visualization Tools<br>side_info_display.py,<br>iq_capture.py"]
        net_conf["Network Configuration<br>fosdem.sh, wpa_connect.sh"]
        stat_tools["Statistics Tools<br>tx_stat_show.sh, rx_stat_show.sh"]
    end
    
    subgraph "Kernel Space Components"
        sdr_driver["sdr.ko<br>(Main Driver)"]
        side_ch["side_ch.ko<br>(CSI/IQ Module)"]
        mac80211["Linux mac80211<br>Subsystem"]
    end
    
    subgraph "Hardware Layer"
        fpga["FPGA Hardware Modules"]
        rf["RF Transceiver<br>(AD9361)"]
    end
    
    sdrctl -->|"Register Access"| sdr_driver
    conf_scripts -->|"Configure via sdrctl"| sdrctl
    inject -->|"Packet Injection"| mac80211
    side_ch_ctl -->|"Control"| side_ch
    vis_tools -->|"Read Data"| side_ch
    net_conf -->|"Configure"| mac80211
    stat_tools -->|"Read Statistics"| sdr_driver
    
    sdr_driver -->|"Control"| fpga
    side_ch -->|"Data Access"| fpga
    mac80211 -->|"Frame Processing"| sdr_driver
    
    fpga -->|"Signal Processing"| rf
```

Sources: [user_space/inject_80211/inject_80211.c](), [doc/app_notes/perf_counter.md](), [doc/app_notes/frequent_trick.md]()

## Main Control Interfaces

### sdrctl Tool

`sdrctl` is the primary control interface for accessing and modifying driver and FPGA registers. It allows direct manipulation of hardware settings through a command-line interface.

**Basic Usage Patterns:**

```
# Read a register value
./sdrctl dev sdr0 get reg [module] [register_index]

# Write a value to a register
./sdrctl dev sdr0 set reg [module] [register_index] [value]
```

Where `[module]` can be one of: xpu, tx_intf, rx_intf, openofdm_tx, openofdm_rx, drv_tx, drv_rx, drv_xpu, rf.

Sources: [doc/app_notes/frequent_trick.md:14-18]()

### Configuration Scripts

OpenWifi provides numerous shell scripts that simplify common configuration tasks by abstracting the underlying register operations.

**Common Configuration Scripts:**

| Script Name | Purpose | Example Usage |
|-------------|---------|---------------|
| set_lbt_th.sh | Set Listen-Before-Talk threshold | `./set_lbt_th.sh 70` |
| nav_disable.sh | Enable/disable NAV | `./nav_disable.sh 1` |
| difs_disable.sh | Enable/disable DIFS | `./difs_disable.sh 1` |
| eifs_disable.sh | Enable/disable EIFS | `./eifs_disable.sh 1` |
| cw_disable.sh | Enable/disable contention window | `./cw_disable.sh 1` |
| set_rx_gain_manual.sh | Manual RX gain control | `./set_rx_gain_manual.sh 30` |
| set_tx_port.sh | Control TX port | `./set_tx_port.sh 1` |
| set_restrict_freq.sh | Restrict operating frequency | `./set_restrict_freq.sh 5220` |

Sources: [doc/app_notes/frequent_trick.md:1-182](), [user_space/set_lbt_th.sh]()

## Packet Manipulation Tools

### inject_80211 Tool

The `inject_80211` tool allows users to inject custom 802.11 packets into the network, which is useful for testing, fuzzing, and performance measurement.

```mermaid
graph LR
    subgraph "inject_80211 Tool"
        cmd["Command Line<br>Parameters"]
        pkt_gen["Packet Generator"]
        radio_header["Radiotap Header<br>Construction"]
        ieee_header["IEEE 802.11 Header<br>Construction"]
        payload["Payload<br>Generation"]
    end
    
    subgraph "System Integration"
        pcap["pcap Library"]
        mon_if["Monitor Interface<br>(sdr0/mon0)"]
        mac["mac80211<br>Subsystem"]
        driver["sdr.ko Driver"]
        fpga["FPGA<br>Transmitter"]
    end
    
    cmd --> pkt_gen
    pkt_gen --> radio_header
    pkt_gen --> ieee_header
    pkt_gen --> payload
    
    radio_header --> pcap
    ieee_header --> pcap
    payload --> pcap
    
    pcap --> mon_if
    mon_if --> mac
    mac --> driver
    driver --> fpga
```

**Basic Usage:**

```
# Setup monitor interface
iw dev sdr0 interface add mon0 type monitor && ifconfig mon0 up

# Inject packets
./inject_80211 -m n -r 0 -n 10 -s 64 mon0
```

**Key Parameters:**

| Parameter | Description | Example |
|-----------|-------------|---------|
| -m/--hw_mode | Hardware operation mode (a,g,n) | -m n |
| -r/--rate_index | Rate/MCS index (0-7) | -r 0 |
| -t/--packet_type | Packet type (m/c/d/r) | -t d |
| -e/--sub_type | Sub-type (hex value) | -e 0 |
| -a/--addr1 | Last byte of addr1 (hex) | -a 11 |
| -n/--num_packets | Number of packets | -n 10 |
| -s/--payload_size | Payload size in bytes | -s 64 |

The tool supports different types of frames:
- Management frames (Beacon, Disassociation, Authentication, etc.)
- Control frames (RTS, CTS, ACK, etc.)
- Data frames (Data, QoS-Data, etc.)

Sources: [user_space/inject_80211/inject_80211.c:152-372](), [doc/app_notes/inject_80211.md:7-167]()

## Data Acquisition Interfaces

### side_ch_ctl Tool

The `side_ch_ctl` tool provides an interface to the side channel module, which is used for capturing Channel State Information (CSI) and I/Q samples from the radio.

**Basic Usage:**

```
# Load the side channel module
insmod side_ch.ko

# Write to register
./side_ch_ctl whX dY  # X=register index, Y=decimal value
./side_ch_ctl whX hY  # X=register index, Y=hex value

# Read from register
./side_ch_ctl rhX     # X=register index
```

**Performance Counter Access:**

The side channel module provides access to performance counters that track various system events:

| Register | Event (when source selection bit = 0) | Event (when source selection bit = 1) |
|----------|--------------------------------------|--------------------------------------|
| 26 | short_preamble_detected | phy_tx_start |
| 27 | long_preamble_detected | phy_tx_done |
| 28 | pkt_header_valid_strobe | rssi_above_th |
| 29 | pkt_header_valid_strobe&pkt_header_valid | gain_change |
| 30 | ((fcs_in_strobe&addr2_match)&pkt_for_me)&is_data | agc_lock |
| 31 | (((fcs_in_strobe&fcs_ok)&addr2_match)&pkt_for_me)&is_data | tx_pkt_need_ack |

Sources: [doc/app_notes/perf_counter.md:8-65]()

## Statistics and Monitoring Tools

OpenWifi provides comprehensive statistics at the driver level through Linux sysfs interfaces. These statistics provide insights into system performance, packet transmission/reception rates, and error conditions.

**Statistics Control Scripts:**

| Script | Purpose | Example |
|--------|---------|---------|
| stat_enable.sh | Enable/disable statistics | `./stat_enable.sh` |
| tx_stat_show.sh | Display TX statistics | `./tx_stat_show.sh` |
| rx_stat_show.sh | Display RX statistics | `./rx_stat_show.sh` |
| rx_gain_show.sh | Display RX gain values | `./rx_gain_show.sh` |
| set_rx_target_sender_mac_addr.sh | Filter stats by peer MAC | `./set_rx_target_sender_mac_addr.sh c83caf93` |

**Available Statistics Categories:**

1. **TX Statistics**
   - Success/failure counts for data and management packets
   - Retransmission statistics
   - MCS (Modulation and Coding Scheme) usage

2. **RX Statistics**
   - Packet counts by type (data, management, ACK)
   - FCS success/failure counts
   - MCS and AGC gain values

3. **Queue Statistics**
   - Queue utilization for different priority levels
   - Queue stop and wakeup events

```mermaid
graph TD
    subgraph "Statistics Access Flow"
        user["User Command<br>Script Execution"]
        script["Statistics Script<br>tx_stat_show.sh, rx_stat_show.sh"]
        sysfs["Linux sysfs<br>Interface"]
        driver["Driver Statistics<br>Variables"]
        fpga_counter["FPGA<br>Counters"]
    end
    
    user -->|"Execute"| script
    script -->|"Read from"| sysfs
    sysfs -->|"Expose"| driver
    driver -->|"Update from"| fpga_counter
    script -->|"Process and<br>Display"| user
    
    subgraph "Statistics Categories"
        tx["TX Statistics"]
        rx["RX Statistics"]
        queue["Queue Statistics"]
        gain["Gain Statistics"]
    end
    
    driver --> tx
    driver --> rx
    driver --> queue
    driver --> gain
```

Sources: [doc/app_notes/driver_stat.md:1-137]()

## System Control Examples

Here are practical examples of common operations using the OpenWifi user tools:

### Configuring Radio Parameters

```
# Set Listen-Before-Talk threshold to -70dBm
./set_lbt_th.sh 70

# Set manual RX gain to 30dB
./set_rx_gain_manual.sh 30

# Return to automatic gain control
./set_rx_gain_auto.sh

# Restrict operating frequency to 5220MHz
./set_restrict_freq.sh 5220
```

### MAC Layer Configuration

```
# Disable Network Allocation Vector (NAV)
./nav_disable.sh 1

# Disable DIFS waiting period
./difs_disable.sh 1

# Disable contention window
./cw_disable.sh 1

# Configure contention window max/min values
./cw_max_min_cfg.sh b5654332
```

### Performance Monitoring

```
# Enable driver statistics
./stat_enable.sh

# Show TX statistics
./tx_stat_show.sh

# Show RX statistics
./rx_stat_show.sh

# Filter statistics for a specific peer (MAC: 00:80:c8:3c:af:93)
./set_rx_target_sender_mac_addr.sh c83caf93
```

### Packet Injection

```
# Setup monitor interface
iw dev sdr0 interface add mon0 type monitor && ifconfig mon0 up

# Inject 10 802.11n packets at 6.5Mbps with 64-byte payload
./inject_80211 -m n -r 0 -n 10 -s 64 mon0

# Inject management frames (beacons)
./inject_80211 -m n -r 0 -t m -e 8 -n 10 mon0

# Inject control frames (ACK)
./inject_80211 -m n -r 0 -t c -e D -n 10 mon0
```

Sources: [doc/app_notes/frequent_trick.md:18-246](), [doc/app_notes/inject_80211.md:96-107](), [doc/app_notes/driver_stat.md:9-52]()

## Command Reference Table

This comprehensive table lists the primary user tools and their functions:

| Tool/Script | Category | Purpose | Example |
|-------------|----------|---------|---------|
| sdrctl | Control | Access/modify registers | `./sdrctl dev sdr0 set reg xpu 11 9` |
| inject_80211 | Packet Injection | Inject custom 802.11 packets | `./inject_80211 -m n -r 0 -n 10 -s 64 mon0` |
| side_ch_ctl | Data Acquisition | Control CSI/IQ capture | `./side_ch_ctl rhX` |
| set_lbt_th.sh | Configuration | Set LBT threshold | `./set_lbt_th.sh 70` |
| nav_disable.sh | Configuration | Enable/disable NAV | `./nav_disable.sh 1` |
| set_rx_gain_manual.sh | Configuration | Set manual RX gain | `./set_rx_gain_manual.sh 30` |
| set_tx_port.sh | Configuration | Control TX port | `./set_tx_port.sh 1` |
| set_restrict_freq.sh | Configuration | Restrict frequency | `./set_restrict_freq.sh 5220` |
| stat_enable.sh | Statistics | Enable driver statistics | `./stat_enable.sh` |
| tx_stat_show.sh | Statistics | Show TX statistics | `./tx_stat_show.sh` |
| rx_stat_show.sh | Statistics | Show RX statistics | `./rx_stat_show.sh` |
| set_rx_target_sender_mac_addr.sh | Statistics | Filter stats by peer | `./set_rx_target_sender_mac_addr.sh c83caf93` |

Sources: Combined from all provided files

## Summary

The OpenWifi platform provides a rich set of user tools and interfaces that enable comprehensive control, monitoring, and testing of the wireless system. From low-level register manipulation to high-level network configuration, these tools provide flexibility for both normal operation and experimental research.

For more detailed information on specific tools, refer to the following wiki pages:
- [Packet Injection Tool](#4.1) - Detailed usage of the inject_80211 tool
- [CSI and IQ Data Visualization](#4.2) - How to capture and visualize CSI/IQ data
- [Access Point Configuration](#4.3) - Guide for configuring OpenWifi as an access point or client

---

# Page: sdrctl Control Utility

# sdrctl Control Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/app_notes/driver_stat.md](doc/app_notes/driver_stat.md)
- [doc/app_notes/frequent_trick.md](doc/app_notes/frequent_trick.md)
- [doc/app_notes/perf_counter.md](doc/app_notes/perf_counter.md)
- [doc/known_issue/notter.md](doc/known_issue/notter.md)
- [driver/openofdm_rx/openofdm_rx.c](driver/openofdm_rx/openofdm_rx.c)
- [driver/openofdm_tx/openofdm_tx.c](driver/openofdm_tx/openofdm_tx.c)
- [driver/rx_intf/rx_intf.c](driver/rx_intf/rx_intf.c)
- [user_space/sdrctl_src/nl80211.h](user_space/sdrctl_src/nl80211.h)
- [user_space/sdrctl_src/sdrctl.h](user_space/sdrctl_src/sdrctl.h)
- [user_space/set_lbt_th.sh](user_space/set_lbt_th.sh)

</details>



## Purpose and Scope

The `sdrctl` utility is a user-space control program that provides direct access to OpenWiFi driver and FPGA hardware registers through the Linux nl80211 testmode interface. It enables runtime configuration of RF parameters, MAC timing, packet filtering, and other low-level hardware settings that are not exposed through standard WiFi tools.

This page documents the `sdrctl` command structure, register interface, and common operations. For network-level configuration scripts that use `sdrctl`, see [Network Configuration Scripts](#4.2). For monitoring statistics through sysfs, see [Statistics and Monitoring](#4.3).

## Architecture and Communication Path

The `sdrctl` utility operates as a bridge between user commands and the OpenWiFi kernel driver, using the nl80211 testmode mechanism to bypass normal WiFi control paths and access hardware directly.

**Communication Flow from User Command to Hardware**

```mermaid
graph TB
    User["User Command<br/>sdrctl dev sdr0 set reg xpu 8 166"]
    SdrctlBin["sdrctl Binary<br/>user_space/sdrctl_src/"]
    NlSocket["Netlink Socket<br/>NL80211_CMD_TESTMODE"]
    Nl80211["nl80211 Subsystem<br/>Linux Kernel"]
    Cfg80211["cfg80211 Subsystem"]
    Mac80211["mac80211 Subsystem"]
    
    OpenwifiDriver["openwifi_testmode_cmd()<br/>driver/sdrctl_intf.c"]
    
    ModuleAPI["Module APIs<br/>xpu_api, tx_intf_api, etc."]
    
    FPGA["FPGA Registers<br/>XPU, TX_INTF, RX_INTF<br/>openofdm_tx, openofdm_rx"]
    
    User --> SdrctlBin
    SdrctlBin --> NlSocket
    NlSocket --> Nl80211
    Nl80211 --> Cfg80211
    Cfg80211 --> Mac80211
    Mac80211 --> OpenwifiDriver
    OpenwifiDriver --> ModuleAPI
    ModuleAPI --> FPGA
```

Sources: [driver/sdr.c:3500-3800](), [doc/README.md:59]()

**sdrctl Implementation Components**

```mermaid
graph LR
    subgraph "User Space"
        Main["main()<br/>sdrctl.c"]
        Handler["handle_testmode()<br/>testmode.c"]
        NlMsg["nl_msg Construction"]
    end
    
    subgraph "Kernel Space"
        TestmodeCmd["openwifi_testmode_cmd()<br/>sdrctl_intf.c"]
        
        GetReg["openwifi_testmode_reg_get()"]
        SetReg["openwifi_testmode_reg_set()"]
        GetParam["openwifi_testmode_para_get()"]
        SetParam["openwifi_testmode_para_set()"]
    end
    
    subgraph "Hardware Modules"
        XPU["xpu_api"]
        TxIntf["tx_intf_api"]
        RxIntf["rx_intf_api"]
        OfdmTx["openofdm_tx_api"]
        OfdmRx["openofdm_rx_api"]
        RF["AD9361 RF Control"]
    end
    
    Main --> Handler
    Handler --> NlMsg
    NlMsg --> TestmodeCmd
    
    TestmodeCmd --> GetReg
    TestmodeCmd --> SetReg
    TestmodeCmd --> GetParam
    TestmodeCmd --> SetParam
    
    GetReg --> XPU
    GetReg --> TxIntf
    GetReg --> RxIntf
    GetReg --> OfdmTx
    GetReg --> OfdmRx
    GetReg --> RF
    
    SetReg --> XPU
    SetReg --> TxIntf
    SetReg --> RxIntf
    SetReg --> OfdmTx
    SetReg --> OfdmRx
    SetReg --> RF
```

Sources: [user_space/sdrctl_src/](), [driver/sdrctl_intf.c:1-600]()

## Command Syntax and Structure

### Basic Command Format

The `sdrctl` utility follows a consistent syntax for all operations:

```bash
# Register access
sdrctl dev <device> get reg <module_name> <reg_idx>
sdrctl dev <device> set reg <module_name> <reg_idx> <value>

# Parameter access
sdrctl dev <device> get <para_name>
sdrctl dev <device> set <para_name> <value> [value2]
```

The device name is always `sdr0` for the OpenWiFi network interface.

Sources: [doc/README.md:62-86]()

### Parameter-Based Commands

Parameter commands provide high-level access to time-slicing and TSF control:

| Parameter | Direction | Values | Description |
|-----------|-----------|--------|-------------|
| `slice_idx` | get/set | 0-3 (4 to sync) | Select time slice for configuration |
| `addr` | set | 32-bit hex | Target MAC address for slice (e.g., b94cb1c1 for 6c:fd:b9:4c:b1:c1) |
| `slice_total` | set | microseconds | Slice cycle length (e.g., 49999 for 50ms) |
| `slice_start` | set | microseconds | Slice start time in cycle |
| `slice_end` | set | microseconds | Slice end time in cycle |
| `tsf` | set | high32 low32 | Set TSF timer value (decimal) |

**Example: Time Slice Configuration**
```bash
# Configure slice 0 for specific MAC address
./sdrctl dev sdr0 set slice_idx 0
./sdrctl dev sdr0 set addr b94cb1c1
./sdrctl dev sdr0 set slice_total 49999
./sdrctl dev sdr0 set slice_start 10000
./sdrctl dev sdr0 set slice_end 39999
# Synchronize all slices
./sdrctl dev sdr0 set slice_idx 4
```

Sources: [doc/README.md:66-73]()

## Module Register Interface

The OpenWiFi system exposes registers from multiple hardware and driver modules through `sdrctl`. Each module has a specific namespace and set of registers.

### Module Categories

**Module Namespace Mapping**

```mermaid
graph TB
    subgraph "Driver-Level Modules"
        DrvRx["drv_rx<br/>Driver RX control<br/>sdr.c: drv_rx_reg_val"]
        DrvTx["drv_tx<br/>Driver TX control<br/>sdr.c: drv_tx_reg_val"]
        DrvXpu["drv_xpu<br/>Driver XPU control<br/>sdr.c: drv_xpu_reg_val"]
        DrvRf["rf<br/>RF frontend<br/>sdr.c: rf_reg_val"]
    end
    
    subgraph "FPGA Hardware Modules"
        RxIntf["rx_intf<br/>RX Interface<br/>rx_intf.v: slv_regX"]
        TxIntf["tx_intf<br/>TX Interface<br/>tx_intf.v: slv_regX"]
        Rx["rx<br/>openofdm_rx<br/>openofdm_rx.v: slv_regX"]
        Tx["tx<br/>openofdm_tx<br/>openofdm_tx.v: slv_regX"]
        Xpu["xpu<br/>MAC Controller<br/>xpu.v: slv_regX"]
    end
    
    SdrCtl["sdrctl dev sdr0<br/>get/set reg MODULE REG"]
    
    SdrCtl --> DrvRx
    SdrCtl --> DrvTx
    SdrCtl --> DrvXpu
    SdrCtl --> DrvRf
    SdrCtl --> RxIntf
    SdrCtl --> TxIntf
    SdrCtl --> Rx
    SdrCtl --> Tx
    SdrCtl --> Xpu
```

Sources: [doc/README.md:80-85](), [driver/hw_def.h:1-200]()

### Driver-Level Register Modules

#### drv_rx Module

Driver-level receive path control. Register values are defined in `drv_rx_reg_val` array.

| Register | Name | Value Range | Description |
|----------|------|-------------|-------------|
| 0 | RX_SENSITIVITY | 1-127 | Receiver action threshold in -NdBm (signal strength below this won't trigger demodulation) |
| 4 | RX_ANTENNA | 0-1 | RX antenna selection (0: rx1, 1: rx2) |
| 7 | RX_DEBUG_PRINT | Bitmask | dmesg print control: bit0=error, bit1=unicast, bit2=broadcast, bit3=queue |

**Example: Set receiver sensitivity to -70dBm**
```bash
./sdrctl dev sdr0 set reg drv_rx 0 70
```

Sources: [doc/README.md:90-95](), [driver/sdr.c:500-600]()

#### drv_tx Module

Driver-level transmit path control. Register values are defined in `drv_tx_reg_val` array.

| Register | Name | Values | Description |
|----------|------|--------|-------------|
| 0 | TX_RATE_NON_HT | 0, 4-11 | Override non-HT rate: 0=auto, 4=6M, 5=9M, 6=12M, 7=18M, 8=24M, 9=36M, 10=48M, 11=54M |
| 1 | TX_RATE_HT | 0, 4-11, 20-27 | Override HT rate: 0=auto, 4-11=MCS0-7, +16 for short GI |
| 2 | TX_RATE_VHT | - | Not implemented |
| 3 | TX_RATE_HE | - | Not implemented |
| 4 | TX_ANTENNA | 0-1 | TX antenna selection (0: tx1, 1: tx2) |
| 7 | TX_DEBUG_PRINT | Bitmask | dmesg print control (same bits as drv_rx) |

**Example: Force MCS7 with short GI**
```bash
./sdrctl dev sdr0 set reg drv_tx 1 27
```

Sources: [doc/README.md:100-107](), [driver/sdr.c:600-700]()

#### drv_xpu Module

Driver-level XPU (MAC controller) management.

| Register | Name | Description |
|----------|------|-------------|
| 0 | LBT_THRESHOLD | CCA/LBT threshold: 0=auto by AD9361, N=-NdBm fixed |
| 7 | GIT_REVISION | Git revision when driver was built (read-only, hex) |

**Example: Set CCA threshold to -62dBm**
```bash
./sdrctl dev sdr0 set reg drv_xpu 0 62
```

Sources: [doc/README.md:111-114](), [user_space/set_lbt_th.sh:1-19]()

#### rf Module

AD9361 RF transceiver control.

| Register | Name | Value Format | Description |
|----------|------|--------------|-------------|
| 0 | TX_ATTENUATION | dB × 1000 | TX attenuation (e.g., 3000 = 3dB) |
| 1 | TX_FREQUENCY | MHz | TX frequency override (e.g., 5000 = 5GHz) |
| 5 | RX_FREQUENCY | MHz | RX frequency override (e.g., 4000 = 4GHz) |

**Example: Set TX power attenuation to 20dB**
```bash
./sdrctl dev sdr0 set reg rf 0 20000
```

Sources: [doc/README.md:118-122]()

### FPGA Hardware Module Registers

#### rx_intf Module

RX interface controls DMA, gain, antenna selection, and timing for received packets.

| Register | Key Registers | Description |
|----------|---------------|-------------|
| 0 | MULTI_RST | Reset control for sub-modules (bitmask) |
| 2 | INTERRUPT_CTRL | 0x100=disable interrupt, 0=enable |
| 3 | LOOPBACK_SRC | 0x100=from tx_intf, 0=from AD9361 ADC |
| 11 | BB_GAIN | Digital IQ gain (number of bits to shift left, default 4) |
| 13 | INTR_DELAY | Delay from RX DMA complete to interrupt in 0.1us units |
| 16 | ANT_SEL | Antenna selection (0: ant0, 1: ant1) |

**Example: Select antenna 1 for RX**
```bash
./sdrctl dev sdr0 set reg rx_intf 16 1
```

Sources: [doc/README.md:126-143](), [driver/rx_intf/rx_intf.c:1-450]()

#### tx_intf Module

TX interface controls packet transmission, CTS-to-Self, antenna, and DMA.

| Register | Key Functions | Description |
|----------|---------------|-------------|
| 0 | MULTI_RST | Reset control for sub-modules |
| 4 | CTS_TO_SELF | bit31: enable, bit30: rate mode, bit23-8: duration, bit7-4: manual rate |
| 6 | SIFS_DELAY | Unit 0.1us; bit13-0: 2.4GHz, bit29-16: 5GHz |
| 11 | FIFO_THRESHOLD | Threshold for queue almost full flag |
| 13 | BB_GAIN | TX digital gain before DAC (bit shift) |
| 16 | ANT_SEL_CDD | bit1: antenna (0/1), bit4: CDD enable (1=simple CDD with 1-sample delay) |
| 21 | FIFO_STATUS | Queue almost full flags (4 bits for 4 queues, read-only) |
| 22-25 | TX_STATUS | Per-packet status after transmission (CW, retries, block ACK info) |
| 26 | QUEUE_LEN | Runtime length of all 4 queues (7 bits each) |

**Example: Enable simple CDD (cyclic delay diversity)**
```bash
./sdrctl dev sdr0 set reg tx_intf 16 18  # bit4=1, bit1=0 for ant0
```

Sources: [doc/README.md:146-171](), [driver/tx_intf/tx_intf.c:1-500]()

#### rx Module (openofdm_rx)

OFDM receiver hardware control in the FPGA.

| Register | Function | Description |
|----------|----------|-------------|
| 0 | MULTI_RST | Reset control for demodulator sub-modules |
| 1 | MISC_SETTINGS | bit0: force smoothing, bit4: disable smoothing, bit8: sync sensitivity, bit12-13: watchdog control |
| 2 | THRESHOLDS | bit10-0: power trigger (rssi_half_db), bit23-16: DC detection threshold |
| 3 | MIN_PLATEAU | Minimum plateau for short preamble detection |
| 4 | DECODING_CONFIG | bit0: soft decoding, bit15-12: min length threshold, bit31-16: max length threshold |
| 5 | FFT_WIN_SHIFT | bit3-0: FFT window shift (default 4), bit9-4: small EQ monitor threshold |
| 17 | WATCHDOG_SEL | Select watchdog event counter: 0=phase_offset, 1=small_eq, 2=DC, 3=short_pkt, 4=long_pkt |
| 18 | PHASE_OFFSET_TH | Watchdog threshold for sync_short phase offset (frequency offset) |
| 19 | PHASE_OFFSET_OV | bit31: enable override, bit15-0: override value (signed) |
| 20 | STATE_HISTORY | PHY RX state history (read-only; constant 3 = Viterbi halted) |
| 30 | EVENT_COUNTER | Watchdog event counter (selected by reg 17, write to clear) |
| 31 | GIT_REVISION | Git revision of openofdm_rx build (read-only, hex) |

**Example: Read current RX state**
```bash
./sdrctl dev sdr0 get reg rx 20
```

Sources: [doc/README.md:174-189](), [driver/openofdm_rx/openofdm_rx.c:1-202]()

#### tx Module (openofdm_tx)

OFDM transmitter hardware control in the FPGA.

| Register | Function | Description |
|----------|----------|-------------|
| 0 | MULTI_RST | Reset control for modulator sub-modules |
| 1 | PILOT_SCRAMBLER | Pilot scrambler initial state (7 bits, default 0x7F) |
| 2 | DATA_SCRAMBLER | Data scrambler initial state (7 bits, default 0x7F) |

Sources: [doc/README.md:192-197](), [driver/openofdm_tx/openofdm_tx.c:1-172]()

#### xpu Module

MAC controller (XPU) manages CSMA/CA timing, packet filtering, ACK generation, and TSF timer.

| Register | Critical Functions | Description |
|----------|-------------------|-------------|
| 0 | MULTI_RST | Reset control for XPU sub-modules |
| 1 | RX_TX_CONFIG | bit0: auto/manual RX IQ mute during TX, bit2: disable packet filtering |
| 2-3 | TSF_WRITE | bit31 of reg3: falling edge triggers TSF reload from reg2+reg3[30:0] |
| 4 | BAND_CHANNEL | Band, channel (MHz), and ERP short slot setting |
| 5 | DIFS_BACKOFF | bit7-0: DIFS advance (us), bit15-8: backoff advance (us), bit31-16: abnormal length threshold |
| 6 | CSMA_CTRL | bit31: NAV disable, bit30: DIFS disable, bit29: EIFS disable, bit28: dynamic CW disable, bit19-16: forced CW |
| 7 | RSSI_DELAY | bit26-16: RSSI offset for Linux, bit6-0: AD9361 gpio/gain delay sync |
| 8 | CCA_THRESHOLD | RSSI threshold for CCA in rssi_half_db units |
| 9 | MAC_TIMING | bit31: manual mode, various timing values when manual (SIFS, slot, preamble time) |
| 10 | BB_RF_DELAY | Unit 0.1us; multiple RF timing parameters |
| 11 | ACK_RETX_CTRL | bit4: disable ACK TX, bit5: disable ACK RX, bit3-0: max retransmissions |
| 12 | AMPDU_CTRL | bit0: AMPDU start, bit4-1: TID, bit31: TID enable |
| 13 | SPI_CTRL | 1=disable SPI (TX RF always on), 0=enable SPI control |
| 16-17 | ACK_TIMEOUT | Timeout settings for 2.4GHz (reg16) and 5GHz (reg17) |
| 18 | ACK_DELAY | ACK sending delay for both bands (unit 0.1us) |
| 19 | CW_CONFIG | CW min/max for all 4 queues (4 bits each) |
| 20-22 | SLICE_CONFIG | Queue-based time slicing: total/start/end times |
| 27 | PKT_FILTER | Packet filter configuration (bit13-0: pass, bit24-16: drop) |
| 28-29 | BSSID_FILTER | BSSID for packet filtering (low 32, high 16) |
| 30-31 | MAC_ADDR | Self MAC address (low 32, high 16) |
| 57 | RSSI_STATE | Current RSSI and CSMA states (read-only) |
| 58-59 | TSF_READ | Current TSF timer value (low 32, high 32, read-only) |
| 62 | ADDR2_READ | addr2 field from last RX packet (bits 47-16, read-only) |
| 63 | GIT_REVISION | Git revision of XPU build (read-only, hex) |

**Example: Disable NAV and DIFS**
```bash
./sdrctl dev sdr0 set reg xpu 6 0xC0000000
```

Sources: [doc/README.md:201-235](), [driver/xpu/xpu.c:1-500]()

## Common Configuration Operations

The following table shows frequently used `sdrctl` operations and their corresponding scripts:

| Operation | Command Example | Script |
|-----------|----------------|--------|
| Set CCA threshold | `./sdrctl dev sdr0 set reg drv_xpu 0 62` | set_lbt_th.sh |
| Disable ACK TX | `./sdrctl dev sdr0 set reg xpu 11 16` | - |
| Force TX rate | `./sdrctl dev sdr0 set reg drv_tx 0 11` (54M) | - |
| Select antenna | `./sdrctl dev sdr0 set reg drv_tx 4 1` (tx1) | - |
| Set TX power | `./sdrctl dev sdr0 set reg rf 0 20000` (20dB atten) | - |
| Read TSF timer | `./sdrctl dev sdr0 get reg xpu 58; get reg xpu 59` | - |
| Disable NAV | `./sdrctl dev sdr0 set reg xpu 6 0x80000000` | nav_disable.sh 1 |
| Check RX state | `./sdrctl dev sdr0 get reg rx 20` | - |

**Register Access Pattern in Code**

```mermaid
graph LR
    Script["Shell Script<br/>set_lbt_th.sh"]
    SdrCtl["sdrctl Binary"]
    TestMode["openwifi_testmode_cmd()<br/>sdrctl_intf.c:200-400"]
    
    subgraph "Module Selection"
        CheckMod["strcmp module_name"]
        DrvXpu["drv_xpu branch"]
        Xpu["xpu branch"]
        TxIntf["tx_intf branch"]
    end
    
    subgraph "Register Operation"
        GetVal["Read drv_xpu_reg_val[idx]"]
        SetVal["Write drv_xpu_reg_val[idx]"]
        CallAPI["xpu_api->XPU_REG_*_write()"]
    end
    
    FPGA["FPGA Register<br/>xpu.v: slv_reg8"]
    
    Script --> SdrCtl
    SdrCtl --> TestMode
    TestMode --> CheckMod
    CheckMod --> DrvXpu
    CheckMod --> Xpu
    CheckMod --> TxIntf
    
    DrvXpu --> GetVal
    DrvXpu --> SetVal
    SetVal --> CallAPI
    CallAPI --> FPGA
```

Sources: [user_space/set_lbt_th.sh:1-19](), [driver/sdrctl_intf.c:1-800]()

### Typical Use Cases

**1. Adjusting Receiver Sensitivity**
```bash
# Set threshold to -70dBm (ignore signals weaker than this)
./sdrctl dev sdr0 set reg drv_rx 0 70
```

**2. Manual Antenna Selection**
```bash
# Use TX antenna 1 and RX antenna 1
./sdrctl dev sdr0 set reg drv_tx 4 1
./sdrctl dev sdr0 set reg drv_rx 4 1
```

**3. Disable MAC-Level Features**
```bash
# Disable both ACK TX and RX (useful for monitor mode)
./sdrctl dev sdr0 set reg xpu 11 48  # bit4=1, bit5=1
```

**4. Override Transmission Rate**
```bash
# Force all packets to 54Mbps non-HT
./sdrctl dev sdr0 set reg drv_tx 0 11
# Back to automatic rate control
./sdrctl dev sdr0 set reg drv_tx 0 0
```

**5. Reading Diagnostic Information**
```bash
# Check current CCA threshold
./sdrctl dev sdr0 get reg xpu 8
# Check RX state history (detect Viterbi halt)
./sdrctl dev sdr0 get reg rx 20
# Read TSF timer (requires two reads: low then high)
./sdrctl dev sdr0 get reg xpu 58
./sdrctl dev sdr0 get reg xpu 59
```

Sources: [doc/app_notes/frequent_trick.md:1-295]()

## Implementation Details

### Kernel Driver Handler

The `openwifi_testmode_cmd()` function in `sdrctl_intf.c` dispatches commands based on attributes in the nl80211 message:

**Handler Dispatch Logic**

```mermaid
graph TD
    Entry["openwifi_testmode_cmd()"]
    ParseAttr["Parse NLA_STRING and NLA_U32 attributes"]
    
    CheckCmd["Check command type"]
    
    GetReg["NLA_STRING = 'get_reg'<br/>openwifi_testmode_reg_get()"]
    SetReg["NLA_STRING = 'set_reg'<br/>openwifi_testmode_reg_set()"]
    GetPara["NLA_STRING = 'get_para'<br/>openwifi_testmode_para_get()"]
    SetPara["NLA_STRING = 'set_para'<br/>openwifi_testmode_para_set()"]
    
    ModuleSwitch["Switch on module name<br/>'drv_rx', 'drv_tx', 'xpu', etc."]
    
    ReadArray["Read from drv_*_reg_val array"]
    WriteArray["Write to drv_*_reg_val array"]
    CallAPI["Call *_api->REG_write/read()"]
    
    Entry --> ParseAttr
    ParseAttr --> CheckCmd
    CheckCmd --> GetReg
    CheckCmd --> SetReg
    CheckCmd --> GetPara
    CheckCmd --> SetPara
    
    GetReg --> ModuleSwitch
    SetReg --> ModuleSwitch
    
    ModuleSwitch --> ReadArray
    ModuleSwitch --> WriteArray
    ModuleSwitch --> CallAPI
```

Sources: [driver/sdrctl_intf.c:200-800]()

### Register Abstraction Layers

OpenWiFi maintains two layers of registers for some modules:

1. **Driver-level registers** (`drv_rx_reg_val`, `drv_tx_reg_val`, `drv_xpu_reg_val`, `rf_reg_val`): Arrays in the driver that cache values and may trigger side effects when written
2. **Hardware-level registers** (accessed via `*_api` function pointers): Direct FPGA register access through memory-mapped I/O

**Example: LBT Threshold Setting**

When setting the LBT threshold via `drv_xpu` register 0:
- Value 0: Triggers automatic threshold calculation by `ad9361_rf_set_channel()`
- Value N: Sets fixed threshold of -NdBm and disables automatic updates

This differs from direct access to `xpu` register 8, which simply writes the raw rssi_half_db value to hardware without any interpretation.

Sources: [driver/sdr.c:2000-2200](), [doc/README.md:111-114]()

### Error Handling and Validation

The driver performs validation on register writes:
- Module name must match one of the recognized modules
- Register index must be within valid range for that module
- Some registers are read-only and reject write attempts
- Invalid values may be clamped or rejected based on hardware constraints

When using `sdrctl`, check `dmesg` output for error messages if a command appears to have no effect.

Sources: [driver/sdrctl_intf.c:300-800]()

---

# Page: Network Configuration Scripts

# Network Configuration Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_space/fosdem-11ag.sh](user_space/fosdem-11ag.sh)
- [user_space/fosdem.sh](user_space/fosdem.sh)
- [user_space/load_fpga_img.sh](user_space/load_fpga_img.sh)
- [user_space/system_top.bif](user_space/system_top.bif)
- [user_space/wgd.sh](user_space/wgd.sh)

</details>



This document explains the network configuration scripts provided by OpenWifi for setting up different operational modes including Access Point (AP), client (STA), monitor, and ad-hoc modes. These scripts automate the configuration of network interfaces, integration with standard Linux WiFi tools (hostapd, wpa_supplicant), and network service setup.

## Overview

OpenWifi provides shell scripts that configure the system for different network modes. These scripts handle interface configuration, start/stop of network services, and integration with the Linux mac80211 subsystem. The primary scripts are `fosdem.sh` and `fosdem-11ag.sh` for AP mode, with manual procedures available for client and monitor modes.
</thinking>

The scripts coordinate multiple components:
- Network interface configuration (`ifconfig`, `iw`)
- Standard Linux WiFi daemons (hostapd for AP, wpa_supplicant for client)
- Network services (DHCP server/client, routing)
- OpenWifi driver settings (AGC, RF parameters)

**Network Configuration Script Workflow**

```mermaid
graph TD
    PreReq["Prerequisites:<br/>Driver loaded via wgd.sh<br/>RF initialized via rf_init_11n.sh"]
    
    PreReq --> APMode["AP Mode:<br/>fosdem.sh or<br/>fosdem-11ag.sh"]
    PreReq --> ClientMode["Client Mode:<br/>Manual wpa_supplicant<br/>configuration"]
    PreReq --> MonitorMode["Monitor Mode:<br/>monitor_ch.sh<br/>iw dev sdr0 set type monitor"]
    
    APMode --> APConfig["Configure sdr0:<br/>ifconfig sdr0 192.168.13.1"]
    APConfig --> APDhcp["Start DHCP server:<br/>service isc-dhcp-server restart"]
    APDhcp --> APHostapd["Start hostapd:<br/>hostapd hostapd-openwifi.conf"]
    APHostapd --> APWeb["Start webserver:<br/>webfsd -F -p 80"]
    APWeb --> APRoute["Add default route:<br/>route add default gw 192.168.10.1"]
    APRoute --> APAGC["Configure AGC:<br/>./agc_settings.sh 1"]
    
    ClientMode --> ClientUp["Bring up interface:<br/>ifconfig sdr0 up"]
    ClientUp --> ClientScan["Scan networks:<br/>iwlist sdr0 scan"]
    ClientScan --> ClientWPA["Connect:<br/>wpa_supplicant -i sdr0 -c wpa-openwifi.conf"]
    ClientWPA --> ClientDHCP["Get IP:<br/>dhclient sdr0"]
    
    MonitorMode --> MonConfig["Set monitor mode:<br/>iw dev sdr0 set type monitor"]
    MonConfig --> MonChannel["Set channel:<br/>iw dev sdr0 set channel 36"]
```

Sources: [user_space/fosdem.sh:1-31](), [user_space/fosdem-11ag.sh:1-31]()

## Access Point Mode

### AP Configuration Scripts

OpenWifi provides two AP setup scripts:

| Script | Configuration File | Description |
|--------|-------------------|-------------|
| `fosdem.sh` | `hostapd-openwifi.conf` | 802.11n AP mode (HT enabled) |
| `fosdem-11ag.sh` | `hostapd-openwifi-11ag.conf` | 802.11a/g legacy mode (HT disabled) |

Both scripts follow the same workflow but use different hostapd configuration files for different PHY capabilities.

**fosdem.sh Script Flow**

```mermaid
sequenceDiagram
    participant User
    participant fosdem.sh
    participant NetworkMgr as "Network Services"
    participant Hostapd as "hostapd"
    participant WebServer as "webfsd"
    
    User->>fosdem.sh: Execute ./fosdem.sh
    fosdem.sh->>NetworkMgr: killall hostapd, webfsd
    fosdem.sh->>fosdem.sh: ifconfig sdr0 192.168.13.1
    fosdem.sh->>NetworkMgr: rm /var/run/dhcpd.pid
    fosdem.sh->>NetworkMgr: service isc-dhcp-server restart
    fosdem.sh->>Hostapd: hostapd hostapd-openwifi.conf &
    fosdem.sh->>WebServer: webfsd -F -p 80 -f index.html &
    fosdem.sh->>fosdem.sh: route add default gw 192.168.10.1
    fosdem.sh->>fosdem.sh: ./agc_settings.sh 1
```

Sources: [user_space/fosdem.sh:14-30](), [user_space/fosdem-11ag.sh:14-30]()

### Hostapd Configuration Files

The hostapd configuration files define AP parameters:

**hostapd-openwifi.conf (802.11n mode)**:
- Interface: `sdr0`
- Driver: `nl80211`
- SSID: `openwifi`
- Mode: `hw_mode=a` (5GHz)
- Channel: 36
- 802.11n enabled: `ieee80211n=1`, `require_ht=1`

**hostapd-openwifi-11ag.conf (legacy mode)**:
- Same base configuration
- 802.11n disabled for compatibility with older devices

Security parameters (WPA/WPA2) are commented out by default but can be enabled by uncommenting the relevant lines.

Sources: [user_space/fosdem.sh:24](), [user_space/fosdem-11ag.sh:24]()

### AP Script Operations

Both AP scripts perform these operations in sequence:

1. **Stop conflicting services** ([user_space/fosdem.sh:14-15]()):
   ```bash
   killall hostapd
   killall webfsd
   ```

2. **Configure IP address** ([user_space/fosdem.sh:20]()):
   ```bash
   ifconfig sdr0 192.168.13.1
   ```

3. **Restart DHCP server** ([user_space/fosdem.sh:21-23]()):
   ```bash
   rm /var/run/dhcpd.pid
   service isc-dhcp-server restart
   ```

4. **Start hostapd** ([user_space/fosdem.sh:24]()):
   ```bash
   hostapd hostapd-openwifi.conf &
   ```

5. **Start web server** ([user_space/fosdem.sh:26-27]()):
   ```bash
   cd webserver
   webfsd -F -p 80 -f index.html &
   ```

6. **Configure routing** ([user_space/fosdem.sh:28]()):
   ```bash
   route add default gw 192.168.10.1
   ```

7. **Set AGC parameters** ([user_space/fosdem.sh:30]()):
   ```bash
   ./agc_settings.sh 1
   ```

Sources: [user_space/fosdem.sh:14-30]()

## Client (Station) Mode

Client mode configuration requires manual setup using standard Linux WiFi tools. The process involves bringing up the interface, scanning for networks, and connecting using wpa_supplicant.

**Client Mode Configuration Steps**

```mermaid
graph LR
    LoadDriver["Load driver:<br/>./wgd.sh"] --> BringUp["Bring up interface:<br/>ifconfig sdr0 up"]
    BringUp --> Scan["Scan networks:<br/>iwlist sdr0 scan"]
    Scan --> Connect["Connect:<br/>wpa_supplicant -i sdr0<br/>-c wpa-openwifi.conf"]
    Connect --> GetIP["Obtain IP:<br/>dhclient sdr0"]
    GetIP --> Verify["Verify:<br/>ping AP_IP"]
```

### Client Configuration Procedure

1. **Load the OpenWifi driver** (see page 3.4):
   ```bash
   cd ~/openwifi
   ./wgd.sh
   ```

2. **Bring up the interface**:
   ```bash
   ifconfig sdr0 up
   ```

3. **Scan for available networks**:
   ```bash
   iwlist sdr0 scan
   ```

4. **Connect using wpa_supplicant**:
   ```bash
   wpa_supplicant -i sdr0 -c wpa-openwifi.conf
   ```

5. **Obtain IP address**:
   ```bash
   dhclient sdr0
   ```

6. **Verify connectivity**:
   ```bash
   ping <AP_IP_address>
   ```

The `wpa-openwifi.conf` file should contain the network credentials:
```
network={
    ssid="openwifi"
    psk="passphrase"
}
```

Sources: Standard Linux WiFi configuration procedures

## Monitor Mode

Monitor mode enables passive packet capture without associating to a network. This mode is useful for network analysis, packet inspection, and research applications.

### Monitor Mode Setup

1. **Bring down the interface**:
   ```bash
   ifconfig sdr0 down
   ```

2. **Set monitor mode**:
   ```bash
   iw dev sdr0 set type monitor
   ```

3. **Bring up the interface**:
   ```bash
   ifconfig sdr0 up
   ```

4. **Set channel**:
   ```bash
   iw dev sdr0 set channel 36
   ```

5. **Capture packets**:
   ```bash
   tcpdump -i sdr0
   ```

The `monitor_ch.sh` script (referenced in the table of contents) automates this process for common channel configurations.

Sources: Standard Linux monitor mode procedures

## Ad-hoc Mode

Ad-hoc mode (IBSS - Independent Basic Service Set) allows direct peer-to-peer connections without an access point.

### Ad-hoc Configuration

1. **Set ad-hoc mode**:
   ```bash
   iw dev sdr0 set type ibss
   ```

2. **Configure IP address**:
   ```bash
   ifconfig sdr0 192.168.13.x
   ```

3. **Join ad-hoc network**:
   ```bash
   iw dev sdr0 ibss join <network_name> 2412
   ```

Where `2412` is the frequency in MHz (channel 1 in 2.4GHz band).

Sources: Standard Linux ad-hoc configuration procedures

## Network Services Integration

### DHCP Server Configuration

The AP scripts automatically configure and start the ISC DHCP server for IP address assignment to clients.

**DHCP Server Operations** ([user_space/fosdem.sh:21-23]()):
```bash
rm /var/run/dhcpd.pid        # Remove stale PID file
service isc-dhcp-server restart
```

The DHCP server configuration (typically in `/etc/dhcp/dhcpd.conf`) should define a subnet matching the AP IP address (192.168.13.1).

### Web Server

Both AP scripts start a lightweight web server using `webfsd`:

**webfsd Configuration** ([user_space/fosdem.sh:26-27]()):
```bash
cd webserver
webfsd -F -p 80 -f index.html &
```

Parameters:
- `-F`: Run in foreground
- `-p 80`: Listen on port 80
- `-f index.html`: Default file

This provides a simple HTTP interface for status monitoring or file serving.

### Routing Configuration

The scripts add a default route to enable internet connectivity through the host system:

**Default Route Setup** ([user_space/fosdem.sh:28]()):
```bash
route add default gw 192.168.10.1
```

This assumes the host system (192.168.10.1) provides internet connectivity via Ethernet or another interface.

Sources: [user_space/fosdem.sh:21-28]()

## Testing Multi-Board Configurations

**Two-Board AP-Client Test Setup**

```mermaid
graph TB
    subgraph "Board 1: Access Point"
        AP_Script["fosdem.sh script"]
        AP_Hostapd["hostapd daemon<br/>hostapd-openwifi.conf"]
        AP_DHCP["isc-dhcp-server<br/>192.168.13.0/24 subnet"]
        AP_Iface["sdr0 interface<br/>192.168.13.1"]
        AP_Beacon["Beacon transmission<br/>Check: cat /proc/interrupts<br/>sdr,tx_itrpt1 increases"]
        
        AP_Script --> AP_Iface
        AP_Script --> AP_DHCP
        AP_Script --> AP_Hostapd
        AP_Hostapd --> AP_Beacon
    end
    
    subgraph "Board 2: Client"
        Client_Driver["wgd.sh<br/>Load drivers"]
        Client_Iface["ifconfig sdr0 up"]
        Client_Scan["iwlist sdr0 scan"]
        Client_WPA["wpa_supplicant<br/>-i sdr0 -c wpa-openwifi.conf"]
        Client_DHCP["dhclient sdr0<br/>Get IP from AP"]
        Client_Ping["ping 192.168.13.1<br/>Verify connectivity"]
        
        Client_Driver --> Client_Iface
        Client_Iface --> Client_Scan
        Client_Scan --> Client_WPA
        Client_WPA --> Client_DHCP
        Client_DHCP --> Client_Ping
    end
    
    AP_Beacon -.Wireless Link.-> Client_Scan
    AP_DHCP -.DHCP Response.-> Client_DHCP
```

### AP Board Verification

1. **Check hostapd is running**:
   ```bash
   ps aux | grep hostapd
   ```

2. **Verify beacon transmission**:
   ```bash
   cat /proc/interrupts | grep sdr,tx_itrpt1
   ```
   The interrupt count should increase regularly (typically every 100ms for beacons).

3. **Monitor for client associations**:
   ```bash
   iw dev sdr0 station dump
   ```

### Client Board Steps

1. **Load driver and initialize**:
   ```bash
   cd ~/openwifi
   ./wgd.sh
   ```

2. **Bring up interface and scan**:
   ```bash
   ifconfig sdr0 up
   iwlist sdr0 scan | grep openwifi
   ```

3. **Connect to AP**:
   ```bash
   wpa_supplicant -i sdr0 -c wpa-openwifi.conf
   ```

4. **Obtain IP and verify**:
   ```bash
   dhclient sdr0
   ping 192.168.13.1
   ```

Sources: Standard OpenWifi testing procedures

## Common Network Operations

### Interface Configuration

Standard Linux network tools operate on the `sdr0` interface:

| Command | Purpose |
|---------|---------|
| `ifconfig sdr0 up/down` | Bring interface up or down |
| `ifconfig sdr0 <IP>` | Assign IP address |
| `iw dev sdr0 info` | Display interface information |
| `iw dev sdr0 scan` | Scan for networks |
| `iw dev sdr0 set type <mode>` | Change interface type (managed/monitor/ibss) |
| `iw dev sdr0 set channel <ch>` | Set operating channel |

### Network Service Management

**Stop conflicting services** (from [user_space/fosdem.sh:137-142]()):
```bash
killall hostapd
sudo service dhcpcd stop    # DHCP client
killall dhcpd               # DHCP daemon
killall wpa_supplicant
```

These commands ensure clean state before configuring a new network mode.

### Driver Reload Sequence

The `wgd.sh` script (see page 3.4) includes network service cleanup before reloading drivers:

**Service Cleanup** ([user_space/wgd.sh:137-142]()):
1. Kill hostapd processes
2. Stop DHCP client service (dhcpcd)
3. Kill DHCP server daemon
4. Kill wpa_supplicant processes
5. Bring down sdr0 interface
6. Unload sdr.ko module

This sequence ensures proper driver reload without interference from running network services.

Sources: [user_space/wgd.sh:137-144](), [user_space/fosdem.sh:14-15]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| AP not visible in scan | hostapd not running or failed to start | Check `ps aux \| grep hostapd` and hostapd log output |
| Beacon not transmitting | Driver not loaded or FPGA not programmed | Verify `cat /proc/interrupts \| grep tx_itrpt1` shows increasing count |
| Client cannot associate | Low signal strength or antenna placement | Reduce distance, adjust antennas orthogonally |
| No IP address assigned | DHCP server not running | Check `service isc-dhcp-server status` |
| Interface not found | Driver load failed | Check `dmesg \| grep sdr` for errors |

### RF Considerations

- **Low TX Power in 5GHz**: ADRV9361Z7035 boards have limited 5GHz TX power. Use closer positioning or lower frequencies.
- **Antenna Isolation**: Position TX and RX antennas vertically/orthogonally to reduce direct coupling.
- **AGC Settings**: Ensure `agc_settings.sh 1` runs after configuration changes.

Sources: General OpenWiFi troubleshooting experience

## Advanced Configuration

### Driver Modifications

OpenWifi includes a patch for the nl80211 driver that disables 11b rates during connections to improve performance:

```
nl80211_disable_11b_rates(drv, drv->ifindex, 1);
```

This modification is applied during AP mode setup and client connections.

Sources: [user_space/driver_nl80211.patch:1-20]()

### Hardware Communication

The system uses the Xilinx DMA driver to facilitate data transfer between the software layers and the hardware. The DMA controller handles the transmission and reception of frames between system memory and the FPGA.

Sources: [driver/xilinx_dma/xilinx_dma.c:1-2921]()

## Conclusion

The OpenWifi access point configuration provides standard 802.11 AP functionality through integration with hostapd. The setup process is streamlined through scripts like `fosdem.sh`, allowing for quick deployment and testing of wireless networks. Advanced users can modify the configuration files to customize the AP behavior according to their requirements.

---

# Page: Statistics and Monitoring

# Statistics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/app_notes/driver_stat.md](doc/app_notes/driver_stat.md)
- [doc/app_notes/frequent_trick.md](doc/app_notes/frequent_trick.md)
- [doc/app_notes/perf_counter.md](doc/app_notes/perf_counter.md)
- [user_space/set_lbt_th.sh](user_space/set_lbt_th.sh)

</details>



This page describes the comprehensive monitoring infrastructure available in OpenWiFi for tracking system performance and debugging issues. OpenWiFi provides statistics at two levels: **driver-level statistics** exposed through Linux sysfs for packet-level metrics, and **FPGA-level performance counters** for low-level PHY/MAC events. This separation enables both high-level performance analysis (throughput, error rates) and detailed signal processing diagnostics.

For control and configuration operations, see [sdrctl Control Utility](#4.1). For raw IQ and CSI capture capabilities, see [Side Channel Infrastructure](#5).

## Monitoring Architecture

The OpenWiFi monitoring system operates at multiple layers with different access mechanisms and purposes:

```mermaid
graph TB
    subgraph "User Space"
        User["User / Researcher"]
        StatScripts["Statistics Scripts<br/>- tx_stat_show.sh<br/>- rx_stat_show.sh<br/>- tx_prio_queue_show.sh<br/>- rx_gain_show.sh"]
        SideChCtl["side_ch_ctl<br/>FPGA counter access"]
        StatusScripts["Status Scripts<br/>- set_lbt_th.sh<br/>- cw_max_min_cfg.sh"]
    end
    
    subgraph "Kernel Space - Statistics Collection"
        SysfsIntf["Sysfs Interface<br/>/sys/devices/.../sdr/"]
        SdrDriver["sdr.ko Driver<br/>Statistics Variables"]
        SideChDriver["side_ch.ko Driver<br/>Counter Register Access"]
    end
    
    subgraph "FPGA Hardware - Event Sources"
        DriverStats["Driver Statistics<br/>Packet counters<br/>MCS tracking<br/>AGC gain values"]
        SideChRegs["Side Channel Registers 26-31<br/>PHY TX/RX event counters<br/>Configurable sources via reg 19"]
        OpenOFDMRxRegs["openofdm_rx Registers<br/>Watchdog event counters<br/>Signal quality metrics"]
        XPURegs["XPU/TX/RX Interface Registers<br/>MAC state<br/>Queue status<br/>Timing parameters"]
    end
    
    User --> StatScripts
    User --> SideChCtl
    User --> StatusScripts
    
    StatScripts --> SysfsIntf
    StatusScripts --> SdrDriver
    SideChCtl --> SideChDriver
    
    SysfsIntf --> SdrDriver
    SdrDriver --> DriverStats
    SideChDriver --> SideChRegs
    SideChDriver --> OpenOFDMRxRegs
    
    DriverStats -.reported by.-> SdrDriver
    
    style SysfsIntf fill:#f9f9f9
    style SideChRegs fill:#f9f9f9
    style StatScripts fill:#f9f9f9
```

**Sources:** [doc/app_notes/driver_stat.md:1-141](), [doc/app_notes/perf_counter.md:1-90]()

## Driver-Level Statistics via Sysfs

The primary interface for packet-level statistics is the Linux sysfs filesystem. The driver maintains comprehensive counters for transmitted and received packets, which are updated in real-time during `openwifi_tx_interrupt()` and `openwifi_rx_interrupt()`.

### Sysfs Location

Statistics files are located at platform-dependent paths:

**ZCU102 (ZynqMP):**
```
/sys/devices/platform/fpga-axi@0/fpga-axi@0:sdr/
```

**Other boards (Zynq-7000):**
```
/sys/devices/soc0/fpga-axi@0/fpga-axi@0:sdr/
```

Each statistic is exposed as a readable text file that can be accessed via standard shell commands (`cat`, `echo`).

**Sources:** [doc/app_notes/driver_stat.md:58-67]()

### Enabling and Accessing Statistics

Statistics collection must be explicitly enabled after the driver is loaded:

```bash
# Enable statistics collection
./stat_enable.sh

# View TX statistics
./tx_stat_show.sh

# View RX statistics  
./rx_stat_show.sh

# View priority queue statistics
./tx_prio_queue_show.sh

# View AGC gain statistics
./rx_gain_show.sh

# Clear statistics counters
./tx_stat_show.sh clear
./rx_stat_show.sh clear

# Disable statistics collection
./stat_enable.sh 0
```

**Sources:** [doc/app_notes/driver_stat.md:9-56]()

### Transmission Statistics

The driver tracks detailed TX packet outcomes, including retransmission attempts and success/failure rates. Statistics are recorded in `openwifi_tx_interrupt()` after the FPGA MAC completes each transmission attempt.

```mermaid
graph LR
    subgraph "TX Path"
        App["Application"] --> Mac80211["mac80211"]
        Mac80211 --> OpenwifiTx["openwifi_tx()"]
        OpenwifiTx --> FPGA["FPGA XPU MAC"]
        FPGA --> TxInterrupt["openwifi_tx_interrupt()"]
    end
    
    subgraph "Statistics Variables in sdr.c"
        TxInterrupt --> DataPktTotal["tx_data_pkt_need_ack_num_total<br/>tx_data_pkt_need_ack_num_total_fail"]
        TxInterrupt --> DataPktRetx["tx_data_pkt_need_ack_num_retx[8]<br/>tx_data_pkt_need_ack_num_retx_fail[8]"]
        TxInterrupt --> DataPktMCS["tx_data_pkt_mcs_realtime[16]<br/>tx_data_pkt_fail_mcs_realtime[16]"]
        TxInterrupt --> MgmtPktTotal["tx_mgmt_pkt_need_ack_num_total<br/>tx_mgmt_pkt_need_ack_num_total_fail"]
        TxInterrupt --> MgmtPktRetx["tx_mgmt_pkt_need_ack_num_retx[8]<br/>tx_mgmt_pkt_need_ack_num_retx_fail[8]"]
        TxInterrupt --> MgmtPktMCS["tx_mgmt_pkt_mcs_realtime[16]<br/>tx_mgmt_pkt_fail_mcs_realtime[16]"]
    end
    
    subgraph "Sysfs Files"
        DataPktTotal --> SysfsData["tx_data_pkt_need_ack_num_total<br/>tx_data_pkt_need_ack_num_total_fail"]
        DataPktRetx --> SysfsDataRetx["tx_data_pkt_need_ack_num_retx<br/>tx_data_pkt_need_ack_num_retx_fail"]
        DataPktMCS --> SysfsDataMCS["tx_data_pkt_mcs_realtime<br/>tx_data_pkt_fail_mcs_realtime"]
        MgmtPktTotal --> SysfsMgmt["tx_mgmt_pkt_need_ack_num_total<br/>tx_mgmt_pkt_need_ack_num_total_fail"]
        MgmtPktRetx --> SysfsMgmtRetx["tx_mgmt_pkt_need_ack_num_retx<br/>tx_mgmt_pkt_need_ack_num_retx_fail"]
        MgmtPktMCS --> SysfsMgmtMCS["tx_mgmt_pkt_mcs_realtime<br/>tx_mgmt_pkt_fail_mcs_realtime"]
    end
```

#### TX Statistics Variables

The following table lists all TX statistics exposed via sysfs. All variables are defined and updated in `sdr.c`:

| Sysfs File | Updated In | Meaning |
|------------|------------|---------|
| `tx_data_pkt_need_ack_num_total` | `openwifi_tx_interrupt()` | Total data packets transmitted (success + failure) |
| `tx_data_pkt_need_ack_num_total_fail` | `openwifi_tx_interrupt()` | Data packets that failed (no ACK received) |
| `tx_data_pkt_need_ack_num_retx` | `openwifi_tx_interrupt()` | Data packets by retransmission count (8 bins: 0-7 retries) |
| `tx_data_pkt_need_ack_num_retx_fail` | `openwifi_tx_interrupt()` | Failed data packets by retransmission count |
| `tx_data_pkt_mcs_realtime` | `openwifi_tx_interrupt()` | Data packet count by MCS (16 bins, units: 10*Mbps) |
| `tx_data_pkt_fail_mcs_realtime` | `openwifi_tx_interrupt()` | Failed data packet count by MCS |
| `tx_mgmt_pkt_need_ack_num_total` | `openwifi_tx_interrupt()` | Total management packets transmitted |
| `tx_mgmt_pkt_need_ack_num_total_fail` | `openwifi_tx_interrupt()` | Management packets that failed |
| `tx_mgmt_pkt_need_ack_num_retx` | `openwifi_tx_interrupt()` | Management packets by retransmission count |
| `tx_mgmt_pkt_need_ack_num_retx_fail` | `openwifi_tx_interrupt()` | Failed management packets by retransmission count |
| `tx_mgmt_pkt_mcs_realtime` | `openwifi_tx_interrupt()` | Management packet count by MCS |
| `tx_mgmt_pkt_fail_mcs_realtime` | `openwifi_tx_interrupt()` | Failed management packet count by MCS |

**Sources:** [doc/app_notes/driver_stat.md:73-88]()

### Reception Statistics

RX statistics track packet reception quality, including FCS validation results and AGC gain values. Statistics are collected in `openwifi_rx_interrupt()` as packets are transferred from FPGA to the driver via DMA.

#### RX Statistics Variables

| Sysfs File | Updated In | Meaning |
|------------|------------|---------|
| `rx_data_pkt_num_total` | `openwifi_rx_interrupt()` | Total data packets received (FCS OK + FCS fail) |
| `rx_data_pkt_num_fail` | `openwifi_rx_interrupt()` | Data packets with FCS errors |
| `rx_mgmt_pkt_num_total` | `openwifi_rx_interrupt()` | Total management packets received |
| `rx_mgmt_pkt_num_fail` | `openwifi_rx_interrupt()` | Management packets with FCS errors |
| `rx_ack_pkt_num_total` | `openwifi_rx_interrupt()` | Total ACK packets received |
| `rx_ack_pkt_num_fail` | `openwifi_rx_interrupt()` | ACK packets with FCS errors |
| `rx_data_pkt_mcs_realtime` | `openwifi_rx_interrupt()` | Data packet count by MCS (16 bins, units: 10*Mbps) |
| `rx_data_pkt_fail_mcs_realtime` | `openwifi_rx_interrupt()` | Failed data packet count by MCS |
| `rx_mgmt_pkt_mcs_realtime` | `openwifi_rx_interrupt()` | Management packet count by MCS |
| `rx_mgmt_pkt_fail_mcs_realtime` | `openwifi_rx_interrupt()` | Failed management packet count by MCS |
| `rx_ack_pkt_mcs_realtime` | `openwifi_rx_interrupt()` | ACK packet count by MCS |
| `rx_data_ok_agc_gain_value_realtime` | `openwifi_rx_interrupt()` | AGC gain values for data packets with FCS OK |
| `rx_data_fail_agc_gain_value_realtime` | `openwifi_rx_interrupt()` | AGC gain values for data packets with FCS errors |
| `rx_mgmt_ok_agc_gain_value_realtime` | `openwifi_rx_interrupt()` | AGC gain values for management packets with FCS OK |
| `rx_mgmt_fail_agc_gain_value_realtime` | `openwifi_rx_interrupt()` | AGC gain values for management packets with FCS errors |
| `rx_ack_ok_agc_gain_value_realtime` | `openwifi_rx_interrupt()` | AGC gain values for ACK packets with FCS OK |

**Note:** AGC gain values reported are **14 dB higher** than `set_rx_gain_manual.sh` settings at 5220MHz, and **5 dB higher** at 2.4GHz, due to internal calibration offsets.

**Sources:** [doc/app_notes/driver_stat.md:109-140]()

### Filtering Statistics by Peer MAC Address

To focus statistics on a specific peer node (useful for link quality analysis), set the target MAC address:

```bash
# Filter statistics for peer with MAC 00:80:c8:3c:af:93
./set_rx_target_sender_mac_addr.sh c83caf93

# Show statistics for all peers (disable filtering)
./set_rx_target_sender_mac_addr.sh 0

# Display current filter setting
./set_rx_target_sender_mac_addr.sh
```

By default, ACK packets are excluded from RX statistics. To include them:

```bash
# Enable ACK packet statistics
./set_rx_monitor_all.sh

# Disable ACK packet statistics
./set_rx_monitor_all.sh 0
```

**Sources:** [doc/app_notes/driver_stat.md:32-52]()

### Priority Queue Statistics

OpenWiFi maintains separate statistics for each Linux priority queue and corresponding FPGA queue. The `tx_prio_queue_show.sh` script displays 4 rows (one per priority/queue), with 12 elements per row.

#### Priority Queue Element Definitions

| Element | Meaning |
|---------|---------|
| `tx_prio_num` | Packets from Linux priority N entering `openwifi_tx()` |
| `tx_prio_interrupt_num` | Packets from Linux priority N recorded in `openwifi_tx_interrupt()` |
| `tx_prio_stop0_fake_num` | Priority N queue stop attempts (1st check in `openwifi_tx()`), false alarm |
| `tx_prio_stop0_real_num` | Priority N queue stop attempts (1st check), actual stop |
| `tx_prio_stop1_num` | Priority N queue stopped (2nd check in `openwifi_tx()`) |
| `tx_prio_wakeup_num` | Priority N queue woken up in `openwifi_tx_interrupt()` |
| `tx_queue_num` | Packets to FPGA queue N entering `openwifi_tx()` |
| `tx_queue_interrupt_num` | Packets for FPGA queue N recorded in `openwifi_tx_interrupt()` |
| `tx_queue_stop0_fake_num` | FPGA queue N stop attempts (1st check), false alarm |
| `tx_queue_stop0_real_num` | FPGA queue N stop attempts (1st check), actual stop |
| `tx_queue_stop1_num` | FPGA queue N stopped (2nd check) |
| `tx_queue_wakeup_num` | FPGA queue N woken up in `openwifi_tx_interrupt()` |

**Sources:** [doc/app_notes/driver_stat.md:90-107]()

### Packet Error Rate Calculation

The `rx_stat_show.sh` script can calculate Packet Error Rate (PER) if provided with the number of packets transmitted by the peer:

```bash
# Calculate PER assuming peer sent 30000 packets
./rx_stat_show.sh 30000
```

PER is computed as: `PER = (packets_sent - rx_data_pkt_num_total) / packets_sent`

**Sources:** [doc/app_notes/driver_stat.md:28-31]()

## FPGA Performance Counters

The `side_ch.ko` module provides access to low-level FPGA event counters for detailed PHY/MAC analysis. These counters track events at the signal processing level, including preamble detection, FCS validation, and transmit/receive state transitions.

### Side Channel Module Loading

```bash
# Load side channel module for counter access
insmod side_ch.ko
```

### PHY RX/TX Event Counters (Registers 26-31)

Six configurable counters (registers 26-31) can monitor different PHY events. Each counter has **two selectable event sources**, chosen via bits in register 19.

```mermaid
graph TB
    subgraph "Event Sources in FPGA"
        ShortPreamble["short_preamble_detected<br/>PHY RX sync"]
        LongPreamble["long_preamble_detected<br/>PHY RX lock"]
        HeaderValid["pkt_header_valid_strobe<br/>Header decoded"]
        HeaderOK["pkt_header_valid_strobe &<br/>pkt_header_valid<br/>Header CRC OK"]
        FCSData["fcs_in_strobe & addr2_match &<br/>pkt_for_me & is_data<br/>Data frame received"]
        FCSDataOK["fcs_in_strobe & fcs_ok &<br/>addr2_match & pkt_for_me &<br/>is_data<br/>Data frame FCS OK"]
        PhyTxStart["phy_tx_start<br/>TX started"]
        PhyTxDone["phy_tx_done<br/>TX completed"]
        RSSIHigh["rssi_above_th<br/>Signal strength threshold"]
        GainChange["gain_change<br/>AGC adjustment"]
        AGCLock["agc_lock<br/>AGC converged"]
        TxAck["tx_pkt_need_ack<br/>Packet requires ACK"]
    end
    
    subgraph "Register 19 Selection Bits"
        Reg19_0["reg19[0]<br/>Select counter 26 source"]
        Reg19_4["reg19[4]<br/>Select counter 27 source"]
        Reg19_8["reg19[8]<br/>Select counter 28 source"]
        Reg19_12["reg19[12]<br/>Select counter 29 source"]
        Reg19_16["reg19[16]<br/>Select counter 30 source"]
        Reg19_20["reg19[20]<br/>Select counter 31 source"]
    end
    
    subgraph "Counter Registers"
        Counter26["Register 26"]
        Counter27["Register 27"]
        Counter28["Register 28"]
        Counter29["Register 29"]
        Counter30["Register 30"]
        Counter31["Register 31"]
    end
    
    Reg19_0 -.0.-> ShortPreamble
    Reg19_0 -.1.-> PhyTxStart
    ShortPreamble --> Counter26
    PhyTxStart --> Counter26
    
    Reg19_4 -.0.-> LongPreamble
    Reg19_4 -.1.-> PhyTxDone
    LongPreamble --> Counter27
    PhyTxDone --> Counter27
    
    Reg19_8 -.0.-> HeaderValid
    Reg19_8 -.1.-> RSSIHigh
    HeaderValid --> Counter28
    RSSIHigh --> Counter28
    
    Reg19_12 -.0.-> HeaderOK
    Reg19_12 -.1.-> GainChange
    HeaderOK --> Counter29
    GainChange --> Counter29
    
    Reg19_16 -.0.-> FCSData
    Reg19_16 -.1.-> AGCLock
    FCSData --> Counter30
    AGCLock --> Counter30
    
    Reg19_20 -.0.-> FCSDataOK
    Reg19_20 -.1.-> TxAck
    FCSDataOK --> Counter31
    TxAck --> Counter31
```

#### Counter Event Source Mapping

| Register | reg19 Selection Bit | Value 0 Event | Value 1 Event |
|----------|---------------------|---------------|---------------|
| 26 | `reg19[0]` | `short_preamble_detected` | `phy_tx_start` |
| 27 | `reg19[4]` | `long_preamble_detected` | `phy_tx_done` |
| 28 | `reg19[8]` | `pkt_header_valid_strobe` | `rssi_above_th` |
| 29 | `reg19[12]` | `pkt_header_valid_strobe & pkt_header_valid` | `gain_change` |
| 30 | `reg19[16]` | `fcs_in_strobe & addr2_match & pkt_for_me & is_data` | `agc_lock` |
| 31 | `reg19[20]` | `fcs_in_strobe & fcs_ok & addr2_match & pkt_for_me & is_data` | `tx_pkt_need_ack` |

**Event Signal Definitions:**
- `fcs_in_strobe`: Decoding completed (FCS computed)
- `fcs_ok`: FCS validation result (1=correct, 0=error)
- `addr2_match`: Packet source address (addr2) matches configured target
- `pkt_for_me`: Packet destination address (addr1) matches self MAC
- `is_data`: Packet type is data frame

**Sources:** [doc/app_notes/perf_counter.md:34-79]()

### Accessing Performance Counters

Commands are issued via the `side_ch_ctl` utility:

```bash
# Write to register X with decimal value Y
./side_ch_ctl whXdY

# Write to register X with hex value Y (useful for MAC addresses)
./side_ch_ctl whXhY

# Read from register X
./side_ch_ctl rhX

# Reset counter (write any value to registers 26-31)
./side_ch_ctl wh26d0
```

#### Configuration Registers

| Register | Purpose | Notes |
|----------|---------|-------|
| 7 | addr2 target value (32-bit) | For filtering events by source MAC. Example: for `6c:fd:b9:4c:b1:c1`, write `b94cb1c1` |
| 9 | RSSI threshold for `rssi_above_th` event | Check `rssi_half_db_to_rssi_dbm()` in `sdr.c` for dBm conversion |
| 19 | Event source selection (6 bits) | Bits [0,4,8,12,16,20] control counters 26-31 respectively |

**Note:** Register 62 of `xpu` module contains recently captured addr2 values from received packets, useful for determining filter settings.

**Sources:** [doc/app_notes/perf_counter.md:40-86]()

### OpenOFDM RX Watchdog Counters

The `openofdm_rx` module includes a `signal_watchdog` block that detects abnormal signal conditions early to prevent the receiver from wasting resources on invalid packets. Five types of watchdog events are tracked:

| Event Type | Register 17 Value | Description |
|------------|-------------------|-------------|
| Phase offset too large | 0 | `sync_short` phase offset exceeds threshold (sync failure) |
| Equalizer output low | 1 | Too many small equalizer output values (weak signal/interference) |
| DC/slow sine wave | 2 | DC component or slow-varying sine wave detected (not WiFi) |
| Packet too short | 3 | Packet length below minimum (malformed) |
| Packet too long | 4 | Packet length exceeds maximum (malformed) |

#### Accessing Watchdog Counters

```bash
# Select event type (0-4)
sdrctl dev sdr0 set reg rx 17 <event_type>

# Read counter for selected event
sdrctl dev sdr0 get reg rx 30

# Clear counter (write any value to register 30)
sdrctl dev sdr0 set reg rx 30 0
```

These counters help diagnose receiver issues: high counts indicate the channel has significant interference or the receiver sensitivity may need adjustment (see [Receiver sensitivity control](#receiver-sensitivity-control)).

**Sources:** [doc/app_notes/perf_counter.md:12-32]()

## Configuration Status Monitoring

Several scripts provide read/write access to operational parameters, allowing both configuration and status verification.

### LBT/CCA Threshold Monitoring

The Listen-Before-Talk (LBT) threshold determines when the channel is considered clear for transmission. The driver automatically adjusts this threshold based on channel calibration, but it can be overridden for testing.

```bash
# Display current LBT threshold in FPGA
./set_lbt_th.sh
dmesg

# Example output:
# "sdr,sdr FPGA LBT threshold 166(-62dBm). The last_auto_fpga_lbt_th 166(-62dBm). rssi corr 145"

# Override to -70dBm (disables automatic control)
./set_lbt_th.sh 70

# Restore automatic control
./set_lbt_th.sh 0

# Disable CCA (always idle) by setting very strong threshold
./set_lbt_th.sh 1
```

The threshold value conversion to dBm is handled by `rssi_half_db_to_rssi_dbm()` and `rssi_dbm_to_rssi_half_db()` in [sdr.c]().

**Sources:** [doc/app_notes/frequent_trick.md:18-45](), [user_space/set_lbt_th.sh:1-19]()

### Contention Window Monitoring

Check and override CSMA/CA contention window settings:

```bash
# Display current CW max/min for all queues
./cw_max_min_cfg.sh

# Example output:
# "FPGA cw max min for q3 to q0: 1023 15; 63 15; 15 7; 7 3"
# "FPGA cw max min for q3 to q0: a4644332"

# Override CW values (hex encoding: q3=b5, q2=65, q1=43, q0=32)
./cw_max_min_cfg.sh b5654332

# Return control to Linux (requires driver reload to restore values)
./cw_max_min_cfg.sh 0
```

The hex encoding uses logarithmic representation: hex `a4` → `10` and `4` → `(2^10)-1=1023` and `(2^4)-1=15`.

**Sources:** [doc/app_notes/frequent_trick.md:112-140]()

### MAC Timing Parameter Status

Check NAV/DIFS/EIFS/CW enable/disable status:

```bash
# Check current status (no output = enabled)
./nav_disable.sh
./difs_disable.sh
./eifs_disable.sh
./cw_disable.sh

# Disable (bypass timing constraints for testing)
./nav_disable.sh 1
./difs_disable.sh 1
./eifs_disable.sh 1
./cw_disable.sh 1

# Enable (restore normal MAC timing)
./nav_disable.sh 0
./difs_disable.sh 0
./eifs_disable.sh 0
./cw_disable.sh 0
```

When disabled: NAV is always zero, DIFS/EIFS waits are bypassed, and CW is fixed to zero (no backoff).

**Sources:** [doc/app_notes/frequent_trick.md:88-110]()

### RX Gain Monitoring

When using automatic gain control (AGC), monitor actual gain values:

```bash
# Enable statistics collection
./stat_enable.sh

# Display AGC gain for received packets
./rx_gain_show.sh
```

The `rx_gain_show.sh` output shows AGC gain values with frequency-dependent offsets:
- **+14 dB** at 5220MHz (5 GHz band)
- **+5 dB** at 2.4 GHz band

These offsets must be subtracted when manually setting gain via `set_rx_gain_manual.sh`. For example, if AGC reports 34 dB at 5220MHz for good packet reception, set manual gain to:
```bash
./set_rx_gain_manual.sh 20  # 34 - 14 = 20
```

**Sources:** [doc/app_notes/frequent_trick.md:154-170](), [doc/app_notes/driver_stat.md:130-140]()

### Receiver Sensitivity Control

Monitor and adjust receiver sensitivity threshold:

```bash
# Set receiver to ignore signals below -70dBm
./sdrctl dev sdr0 set reg drv_rx 0 70

# Read current threshold
./sdrctl dev sdr0 get reg drv_rx 0
```

This prevents the receiver from attempting to decode weak background signals that could interfere with target communications. Useful when high watchdog counts indicate excessive false triggering.

**Sources:** [doc/app_notes/frequent_trick.md:241-246]()

## Monitoring Workflow Examples

### Link Quality Analysis

```bash
# 1. Enable statistics
./stat_enable.sh

# 2. Filter statistics for specific peer (MAC: 00:80:c8:3c:af:93)
./set_rx_target_sender_mac_addr.sh c83caf93

# 3. Run traffic test and monitor
./tx_stat_show.sh  # Check TX success rate
./rx_stat_show.sh  # Check RX FCS error rate
./rx_gain_show.sh  # Verify AGC gain stability

# 4. Calculate PER (assume peer sent 10000 packets)
./rx_stat_show.sh 10000

# 5. Check retransmission distribution
./tx_stat_show.sh | grep retx

# 6. Disable filtering and clear
./set_rx_target_sender_mac_addr.sh 0
./tx_stat_show.sh clear
./rx_stat_show.sh clear
```

### PHY Event Monitoring

```bash
# 1. Load side channel module
insmod side_ch.ko

# 2. Configure addr2 filter for peer MAC (last 32 bits)
./side_ch_ctl wh7hb94cb1c1  # For MAC 6c:fd:b9:4c:b1:c1

# 3. Select counter 31 for successful data frames (reg19[20]=0)
./side_ch_ctl rh19  # Read current value
# Assume reg19=0x000000, set bit 20 to 0 (already 0)

# 4. Reset and monitor counter 31
./side_ch_ctl wh31d0
./side_ch_ctl rh31
# ... wait for traffic ...
./side_ch_ctl rh31  # Read packet count

# 5. Switch to TX packet count (reg19[20]=1)
./side_ch_ctl wh19d1048576  # Set bit 20 (2^20)
./side_ch_ctl wh31d0
./side_ch_ctl rh31  # Now counts tx_pkt_need_ack
```

### Watchdog Event Analysis

```bash
# Check for DC/interference issues
sdrctl dev sdr0 set reg rx 17 2  # Select DC/sine detection
sdrctl dev sdr0 get reg rx 30    # Read counter

# Check for phase sync issues
sdrctl dev sdr0 set reg rx 17 0  # Select phase offset events
sdrctl dev sdr0 get reg rx 30

# Check for malformed packets
sdrctl dev sdr0 set reg rx 17 3  # Packet too short
sdrctl dev sdr0 get reg rx 30
sdrctl dev sdr0 set reg rx 17 4  # Packet too long
sdrctl dev sdr0 get reg rx 30

# If counts are high, increase RX sensitivity threshold
./sdrctl dev sdr0 set reg drv_rx 0 70  # Ignore below -70dBm
```

**Sources:** [doc/app_notes/driver_stat.md:28-56](), [doc/app_notes/perf_counter.md:40-86]()

---

# Page: Side Channel Infrastructure

# Side Channel Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/app_notes/README.md](doc/app_notes/README.md)
- [doc/app_notes/csi.md](doc/app_notes/csi.md)
- [doc/app_notes/iq.md](doc/app_notes/iq.md)
- [doc/app_notes/iq_2ant.md](doc/app_notes/iq_2ant.md)
- [doc/known_issue/notter.md](doc/known_issue/notter.md)

</details>



The side channel infrastructure is a parallel data collection system in OpenWiFi that provides direct access to raw physical layer information including IQ samples and Channel State Information (CSI). This infrastructure operates independently of the normal WiFi packet processing path, allowing researchers to extract detailed signal characteristics without interfering with standard WiFi operations.

The side channel consists of three primary components: the `side_ch.ko` kernel module that interfaces with FPGA hardware, the `side_ch_ctl` user-space control utility, and data analysis tools for real-time visualization and offline processing.
</old_str>

<old_str>
## Driver Module (side_ch.ko)

The `side_ch.ko` kernel module is implemented in [driver/side_ch/side_ch.c]() and serves as the bridge between FPGA hardware and user space. It manages DMA buffers, provides device file interface, and controls the side channel hardware registers.

**Driver Module Components and Functions**

```mermaid
graph TB
    subgraph "side_ch.ko Module"
        init["side_ch_init()<br/>Module Initialization"]
        probe["side_ch_probe()<br/>Device Probing"]
        file_ops["File Operations<br/>side_ch_fops"]
        open_func["side_ch_open()"]
        write_func["side_ch_write()<br/>Control Commands"]
        read_func["side_ch_read()<br/>Data Transfer"]
        release_func["side_ch_release()"]
        dma_mgmt["DMA Management<br/>side_ch_ring_init()"]
    end
    
    subgraph "Hardware Interface"
        reg_ops["Register Operations<br/>side_ch_hw_init()"]
        dma_hw["DMA Hardware<br/>xilinx_dma"]
    end
    
    init --> probe
    probe --> file_ops
    probe --> dma_mgmt
    probe --> reg_ops
    
    file_ops --> open_func
    file_ops --> write_func
    file_ops --> read_func
    file_ops --> release_func
    
    dma_mgmt --> dma_hw
    reg_ops --> dma_hw
```

Sources: [driver/side_ch/side_ch.c:547-603](), [driver/side_ch/side_ch.c:459-518]()

### Key Driver Functions

The driver implements several critical functions:

| Function | Purpose | Location |
|----------|---------|----------|
| `side_ch_init()` | Module initialization, device registration | [driver/side_ch/side_ch.c:547-565]() |
| `side_ch_probe()` | Device probing, resource allocation | [driver/side_ch/side_ch.c:459-518]() |
| `side_ch_open()` | Open device file, allocate user context | [driver/side_ch/side_ch.c:347-369]() |
| `side_ch_write()` | Process control commands from user space | [driver/side_ch/side_ch.c:371-396]() |
| `side_ch_read()` | Transfer captured data to user space | [driver/side_ch/side_ch.c:398-439]() |
| `side_ch_ring_init()` | Initialize DMA ring buffer | [driver/side_ch/side_ch.c:159-193]() |

Sources: [driver/side_ch/side_ch.c:347-565]()

### Module Parameters

The driver behavior is configured via module parameters at load time:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_eq_init` | int | 8 | Number of equalizer groups to capture (0-8) in CSI mode |
| `iq_len_init` | int | -1 | IQ sample length. If set (1-8187), enables IQ mode; otherwise CSI mode |

Sources: [driver/side_ch/side_ch.c:41-58]()

Example module loading:
```bash
# Load in CSI mode with 3 equalizer groups
insmod side_ch.ko num_eq_init=3

# Load in IQ mode with 4095 samples (for smaller FPGAs)
insmod side_ch.ko iq_len_init=4095

# Load in IQ mode with 8187 samples (for larger FPGAs)
insmod side_ch.ko iq_len_init=8187
```
</old_str>
<new_str>
## Architecture Overview

The side channel infrastructure operates as a separate data path from normal WiFi packet processing. It captures raw physical layer data from the FPGA receiver and transmitter blocks, transfers it to Linux via DMA, and streams it to user space applications via UDP.

**High-Level Side Channel Architecture**

```mermaid
graph TB
    subgraph "FPGA Hardware"
        rx_intf["rx_intf Module<br/>RX Interface"]
        tx_intf["tx_intf Module<br/>TX Interface"]
        openofdm_rx["openofdm_rx Module<br/>OFDM Demodulator"]
        side_ch_hw["Side Channel Logic<br/>IQ/CSI Collection"]
    end
    
    subgraph "Linux Kernel"
        side_ch_ko["side_ch.ko<br/>Kernel Module"]
        dma_buf["DMA Buffers<br/>Ring Buffer"]
    end
    
    subgraph "User Space"
        side_ch_ctl_prog["side_ch_ctl<br/>Control Program"]
        udp_socket["UDP Socket<br/>192.168.10.1:4000"]
        python_tools["Python Tools<br/>iq_capture.py<br/>side_info_display.py"]
        matlab_tools["MATLAB Scripts<br/>test_iq_file_display.m<br/>test_side_info_file_display.m"]
    end
    
    rx_intf -->|"RX IQ/RSSI/AGC"| side_ch_hw
    tx_intf -->|"TX IQ Loopback"| side_ch_hw
    openofdm_rx -->|"CSI/Equalizer"| side_ch_hw
    side_ch_hw -->|"DMA Transfers"| dma_buf
    dma_buf <-->|"Read/Config"| side_ch_ko
    side_ch_ctl_prog <-->|"ioctl/write/read"| side_ch_ko
    side_ch_ctl_prog -->|"Stream Data"| udp_socket
    udp_socket --> python_tools
    udp_socket --> matlab_tools
```

Sources: [driver/side_ch/side_ch.c:41-58](), [doc/app_notes/csi.md:44-49](), [doc/app_notes/iq.md:66-68]()

The side channel can operate in two primary modes:
- **CSI Mode**: Captures Channel State Information including frequency offset, channel response, and equalizer outputs for each received packet
- **IQ Mode**: Captures raw In-phase/Quadrature samples with configurable trigger conditions and capture length

These modes are mutually exclusive and selected at module load time.

## Core Features

OpenWifi extends beyond standard Wi-Fi implementations by providing direct access to physical layer information and offering flexible configuration options that are typically unavailable in commercial Wi-Fi hardware.

```mermaid
flowchart TD
    subgraph "Key Features"
        csi["CSI Capability<br>(Channel State Information)"]
        iq["IQ Sampling<br>and Analysis"]
        packet["Flexible Packet<br>Processing"]
        network["Versatile Network<br>Configurations"]
        side_ch["Side Channel<br>Infrastructure"]
    end

    subgraph "Applications"
        sensing["CSI-based Sensing"]
        radar["Wi-Fi Radar"]
        signal_analysis["RF Signal Analysis"]
        research["Wireless Research"]
        custom_proto["Custom Protocol<br>Implementation"]
    end

    csi --> sensing
    csi --> radar
    csi --> research
    iq --> signal_analysis
    iq --> research
    packet --> custom_proto
    packet --> research
    network --> custom_proto
    side_ch --> csi
    side_ch --> iq
```

Sources: [doc/app_notes/csi.md:7-11](), [driver/side_ch/side_ch.c:45-47]()

## Control Interface (side_ch_ctl)

The `side_ch_ctl` program is a user-space utility implemented in [user_space/side_ch_ctl_src/side_ch_ctl.c]() that configures and controls the side channel infrastructure. It communicates with the kernel module via file operations and streams captured data to the network.

**side_ch_ctl Command Interface**

```mermaid
graph LR
    subgraph "User Commands"
        cmd_write["Write Command<br/>wh<reg>h<val><br/>wh<reg>d<val>"]
        cmd_read["Read Command<br/>rh<reg>"]
        cmd_get["Get Data<br/>g<interval_ms>"]
    end
    
    subgraph "side_ch_ctl Process"
        parse["Command Parser<br/>parse_cmd()"]
        hw_reg["Register Access<br/>reg_read_write()"]
        data_loop["Data Loop<br/>side_ch_ctl_main_loop()"]
    end
    
    subgraph "Kernel Interface"
        dev_file["/dev/side_ch<br/>Character Device"]
        write_op["write() syscall"]
        read_op["read() syscall"]
    end
    
    subgraph "Network Output"
        udp_sock["UDP Socket<br/>192.168.10.1:4000"]
    end
    
    cmd_write --> parse
    cmd_read --> parse
    cmd_get --> parse
    
    parse --> hw_reg
    parse --> data_loop
    
    hw_reg --> write_op
    hw_reg --> read_op
    
    write_op --> dev_file
    read_op --> dev_file
    
    data_loop --> read_op
    data_loop --> udp_sock
```

Sources: [user_space/side_ch_ctl_src/side_ch_ctl.c:268-275](), [user_space/side_ch_ctl_src/side_ch_ctl.c:397-413]()

### Command Syntax

The `side_ch_ctl` utility uses a simple command syntax:

| Command Format | Description | Example |
|----------------|-------------|---------|
| `wh<reg>h<val>` | Write hex value to register | `wh3h01` - Enable IQ capture |
| `wh<reg>d<val>` | Write decimal value to register | `wh8d0` - Set trigger condition 0 |
| `rh<reg>` | Read register value | `rh23` - Read performance counter |
| `g<interval>` | Capture data every interval ms | `g100` - Capture every 100ms |
| `g` | Capture with default 100ms interval | `g` - Start default capture |

Sources: [user_space/side_ch_ctl_src/side_ch_ctl.c:268-292]()

## Hardware Register Interface

The side channel hardware is controlled via memory-mapped registers accessed through the kernel module. These registers are defined in [driver/side_ch/side_ch.h]() and control capture behavior, trigger conditions, and data sources.

**Key Side Channel Registers**

| Register Index | Name | Function | Valid Values |
|----------------|------|----------|--------------|
| 1 | CONFIG | Enable/disable filtering, matching modes | bit0-11: 0x001 base, bit12: FC match, bit13: addr1 match, bit14: addr2 match |
| 3 | IQ_CAPTURE | Enable IQ capture, select data source | bit0: enable, bit4-7: source selection |
| 5 | FC_TARGET | Frame Control match target | 16-bit FC value |
| 6 | ADDR1_TARGET | Target address (addr1) match | Low 32-bits of MAC address |
| 7 | ADDR2_TARGET | Source address (addr2) match | Low 32-bits of MAC address |
| 8 | IQ_TRIGGER | IQ capture trigger condition | 0-31 (see trigger table) |
| 9 | RSSI_TH | RSSI threshold for trigger | 0-2047 (half dB units) |
| 10 | GAIN_TH | AGC gain threshold for trigger | 0-127 |
| 11 | PRE_TRIGGER_LEN | Pre-trigger sample count | 0-8190 (0-4094 for small FPGAs) |
| 19 | IQ_LEN | IQ samples per capture | Read-only, set at module load |
| 26-31 | Performance Counters | Various event counters | Read-only counters |

Sources: [driver/side_ch/side_ch.h:18-32](), [doc/app_notes/iq.md:82-96](), [doc/app_notes/csi.md:60-98]()

### IQ Data Source Selection (Register 3)

The IQ capture can select from multiple data sources in the FPGA:

| Source Value | Description | Use Case |
|--------------|-------------|----------|
| 0x01 | Single antenna RX IQ from rx_intf | Standard RX signal capture |
| 0x11 | Dual antenna RX IQ (rx0 + rx1) | Collision detection, diversity capture |
| 0x02 | TX IQ from openofdm_tx (triggered) | TX signal verification |
| 0x03 | TX IQ from openofdm_tx (free run) | Continuous TX monitoring |
| 0x04 | TX IQ from tx_intf (triggered) | TX interface debugging |
| 0x05 | TX IQ from tx_intf (free run) | Continuous TX interface monitoring |

Sources: [doc/app_notes/iq_2ant.md:73-97](), [driver/side_ch/side_ch.c:95-118]()

## Data Flow and DMA Architecture

The side channel uses a ring buffer DMA architecture to efficiently transfer data from FPGA to user space without copying overhead.

**Side Channel DMA Data Flow**

```mermaid
graph TB
    subgraph "FPGA Side"
        capture_logic["Capture Logic<br/>Triggered by condition"]
        fpga_fifo["FPGA FIFO<br/>Buffered data"]
        dma_hw["DMA Controller<br/>xilinx_dma"]
    end
    
    subgraph "Linux Kernel"
        dma_buf["DMA Ring Buffer<br/>side_ch_ring_init()"]
        ring_desc["Ring Descriptors<br/>NUM_RX_BDS (32 buffers)"]
        buf_ready["Buffer Ready<br/>Interrupt Handler"]
    end
    
    subgraph "side_ch_ctl Process"
        read_call["read() System Call"]
        buf_copy["Copy to User Space"]
        udp_send["UDP Transmit<br/>sendto() to 192.168.10.1"]
    end
    
    subgraph "Remote Computer"
        udp_recv["UDP Receive<br/>Port 4000"]
        python_proc["Python Processing<br/>iq_capture.py<br/>side_info_display.py"]
    end
    
    capture_logic --> fpga_fifo
    fpga_fifo --> dma_hw
    dma_hw -->|"DMA Transfer"| dma_buf
    dma_buf --> ring_desc
    ring_desc --> buf_ready
    buf_ready --> read_call
    read_call --> buf_copy
    buf_copy --> udp_send
    udp_send --> udp_recv
    udp_recv --> python_proc
```

Sources: [driver/side_ch/side_ch.c:159-193](), [driver/side_ch/side_ch.c:398-439](), [user_space/side_ch_ctl_src/side_ch_ctl.c:397-413]()

### DMA Ring Buffer Structure

The driver allocates a ring buffer with 32 descriptors (`NUM_RX_BDS`), each capable of holding one capture event:

```c
#define NUM_RX_BDS 32  // Number of buffer descriptors
```

Each buffer descriptor points to a memory region sized according to the capture mode:
- **CSI Mode**: Header (2×64bit) + CSI data (56×64bit) + Equalizer data (num_eq × 52×64bit)
- **IQ Mode**: Timestamp (64bit) + IQ samples (iq_len × 64bit)

Sources: [driver/side_ch/side_ch.c:34-37](), [driver/side_ch/side_ch.h:8-11]()

## Operating Modes

The side channel infrastructure supports two mutually exclusive operating modes, selected at module load time.

### CSI Mode (Default)

When loaded without the `iq_len_init` parameter (or with `iq_len_init=-1`), the module operates in CSI mode. This mode captures channel state information including frequency offset, channel response, and equalizer outputs for each received packet.

**CSI Mode Configuration:**
```bash
# Load with default 8 equalizer groups
insmod side_ch.ko

# Load with 3 equalizer groups
insmod side_ch.ko num_eq_init=3
```

The CSI mode supports conditional capture based on Frame Control, addr1, and addr2 matching. Detailed CSI operation is covered in [IQ Sample Capture](#5.1) and [CSI Extraction and Analysis](#5.2).

Sources: [driver/side_ch/side_ch.c:41-58](), [doc/app_notes/csi.md:12-43]()

### IQ Capture Mode

When loaded with `iq_len_init` set to a positive value (1-8187, or 1-4095 for smaller FPGAs), the module operates in IQ mode. This mode captures raw In-phase and Quadrature samples with configurable trigger conditions.

**IQ Mode Configuration:**
```bash
# Load for large FPGA (z7035, ZynqMP)
insmod side_ch.ko iq_len_init=8187

# Load for small FPGA (z7020)
insmod side_ch.ko iq_len_init=4095

# Load with custom length
insmod side_ch.ko iq_len_init=1500
```

The IQ mode supports 32 different trigger conditions including RSSI thresholds, AGC events, packet events, and TX/RX state transitions. Detailed IQ operation is covered in [IQ Sample Capture](#5.1).

Sources: [driver/side_ch/side_ch.c:41-58](), [doc/app_notes/iq.md:1-90]()

## Typical Usage Patterns

The side channel infrastructure follows common usage patterns regardless of the specific application.

### Basic Workflow

**Standard Side Channel Operation Flow**

```mermaid
graph TB
    subgraph "Setup Phase"
        boot["Boot SDR Board"]
        network["Setup Network<br/>fosdem.sh or monitor_ch.sh"]
        load_mod["Load Module<br/>insmod side_ch.ko"]
    end
    
    subgraph "Configuration Phase"
        config_regs["Configure Registers<br/>side_ch_ctl wh commands"]
        enable["Enable Capture<br/>side_ch_ctl wh3h01"]
    end
    
    subgraph "Capture Phase"
        start_cap["Start Capture<br/>side_ch_ctl g"]
        stream_data["Data Streaming<br/>UDP to PC"]
    end
    
    subgraph "Analysis Phase"
        visualize["Real-time Display<br/>Python scripts"]
        store["Store to File<br/>.txt files"]
        offline["Offline Analysis<br/>MATLAB scripts"]
    end
    
    boot --> network
    network --> load_mod
    load_mod --> config_regs
    config_regs --> enable
    enable --> start_cap
    start_cap --> stream_data
    stream_data --> visualize
    stream_data --> store
    store --> offline
```

Sources: [doc/app_notes/csi.md:12-43](), [doc/app_notes/iq.md:24-64]()

### Common Configuration Examples

**Example 1: CSI Capture from Specific Device**
```bash
# On SDR board
cd openwifi
./monitor_ch.sh sdr0 44
insmod side_ch.ko
./side_ch_ctl wh1h4001        # Enable addr2 (source) matching
./side_ch_ctl wh7h01ece28f    # Set target MAC address
./side_ch_ctl g               # Start capture

# On PC
python3 side_info_display.py
```

**Example 2: IQ Capture on High RSSI**
```bash
# On SDR board
insmod side_ch.ko iq_len_init=8187
./side_ch_ctl wh11d4000       # Set pre-trigger length
./side_ch_ctl wh8d10          # Trigger: RSSI above threshold
./side_ch_ctl wh9d300         # Set RSSI threshold
./side_ch_ctl wh3h01          # Enable IQ capture
./side_ch_ctl g

# On PC
python3 iq_capture.py
```

**Example 3: Dual Antenna Collision Detection**
```bash
# On SDR board (requires dual RX hardware)
insmod side_ch.ko iq_len_init=8187
./side_ch_ctl wh11d2000       # Set pre-trigger length
./side_ch_ctl wh8d29          # Trigger: TX + RX1 high IQ
./side_ch_ctl wh9d2500        # Set IQ amplitude threshold
./side_ch_ctl wh3h11          # Enable dual antenna capture
./side_ch_ctl g

# On PC
python3 iq_capture_2ant.py
```

Sources: [doc/app_notes/csi.md:61-69](), [doc/app_notes/iq.md:82-159](), [doc/app_notes/iq_2ant.md:18-72]()

## Building the Side Channel Components

The side channel infrastructure requires building both kernel module and user-space tools.

**Building side_ch.ko:**
```bash
cd $OPENWIFI_DIR/driver/side_ch
./make_driver.sh $OPENWIFI_DIR $XILINX_DIR 32  # For Zynq-7000
./make_driver.sh $OPENWIFI_DIR $XILINX_DIR 64  # For Zynq MPSoC
```

**Building side_ch_ctl (on board):**
```bash
cd ~/openwifi/side_ch_ctl_src
gcc -o side_ch_ctl side_ch_ctl.c
```

Sources: [driver/side_ch/make_driver.sh:12-62](), [doc/app_notes/iq.md:219-229](), [doc/app_notes/csi.md:118-127]()

## Summary

The side channel infrastructure provides a powerful mechanism for extracting raw physical layer information from the OpenWiFi SDR platform. By operating in parallel with normal WiFi operations, it enables detailed signal analysis, channel characterization, and research applications without interfering with standard network functionality.

Key aspects of the side channel infrastructure:

- **Dual Modes**: CSI mode for channel state analysis and IQ mode for raw signal capture
- **Flexible Triggering**: 32 different trigger conditions for IQ capture, conditional matching for CSI
- **Efficient Transfer**: DMA-based ring buffer architecture with UDP streaming to remote analysis systems
- **Simple Interface**: Command-line control utility and Python/MATLAB analysis tools

For detailed information on specific capabilities, see:
- [IQ Sample Capture](#5.1) - IQ capture modes, trigger conditions, dual antenna operation
- [CSI Extraction and Analysis](#5.2) - CSI data format, conditional capture, frequency offset
- [Data Visualization Tools](#5.3) - Python and MATLAB scripts for analysis and visualization

Sources: [driver/side_ch/side_ch.c:41-603](), [doc/app_notes/iq.md:1-241](), [doc/app_notes/csi.md:1-138]()

## Compilation and Setup

### Building the Side Channel Driver

To use the CSI and IQ sampling features, the side channel driver must be compiled and installed:

```mermaid
flowchart LR
    subgraph "Build Process"
        make_driver["make_driver.sh<br>Script"]
        xilinx["Xilinx<br>Tools"]
        kernel["Linux Kernel<br>Source"]
    end
    
    subgraph "Outputs"
        side_ch_ko["side_ch.ko<br>Kernel Module"]
        side_ch_ctl["side_ch_ctl<br>User Tool"]
    end
    
    make_driver -->|"Compile Driver"| side_ch_ko
    xilinx -->|"Provide Build<br>Environment"| make_driver
    kernel -->|"Provide Kernel<br>Headers"| make_driver
    
    side_ch_ko -->|"insmod"| runtime
    side_ch_ctl -->|"Run"| runtime
    
    runtime["Runtime<br>Usage"]
```

Sources: [driver/side_ch/make_driver.sh:12-62]()

## Summary

OpenWifi's unique features enable a wide range of applications beyond standard Wi-Fi functionality. The ability to access detailed physical layer information through CSI and IQ sampling, combined with flexible network configuration options, makes OpenWifi an ideal platform for wireless research, signal analysis, sensing applications, and customized wireless solutions.

The side channel infrastructure provides a robust mechanism for extracting and analyzing physical layer information, while integration with standard tools allows researchers and developers to quickly visualize and process this data for various applications.

---

# Page: IQ Sample Capture

# IQ Sample Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/app_notes/README.md](doc/app_notes/README.md)
- [doc/app_notes/csi.md](doc/app_notes/csi.md)
- [doc/app_notes/iq.md](doc/app_notes/iq.md)
- [doc/app_notes/iq_2ant.md](doc/app_notes/iq_2ant.md)
- [user_space/side_ch_ctl_src/iq_capture.py](user_space/side_ch_ctl_src/iq_capture.py)
- [user_space/side_ch_ctl_src/iq_capture_2ant.py](user_space/side_ch_ctl_src/iq_capture_2ant.py)
- [user_space/side_ch_ctl_src/side_info_display.py](user_space/side_ch_ctl_src/side_info_display.py)
- [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m](user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m)
- [user_space/side_ch_ctl_src/test_side_info_file_display.m](user_space/side_ch_ctl_src/test_side_info_file_display.m)

</details>



## Purpose and Scope

This document describes the IQ sample capture infrastructure in OpenWiFi, which enables capture of raw in-phase/quadrature (IQ) samples from the RF receiver and transmitter for research, debugging, and analysis purposes. The IQ capture feature provides access to baseband samples with configurable trigger conditions, sample lengths, and antenna configurations.

For Channel State Information (CSI) extraction and analysis, see [CSI Extraction and Analysis](#5.2). For general side channel infrastructure overview, see [Side Channel Infrastructure](#5). For data visualization tools and real-time display, see [Data Visualization Tools](#5.3).

## Overview

The IQ capture feature extends beyond basic sample collection by providing:

- **Flexible trigger conditions**: 32 different trigger options including FCS checksum results, preamble detection, AGC events, RSSI thresholds, TX state changes, and address matching
- **Dual antenna support**: Coherent capture from both RX antennas (RX0 and RX1) for collision detection and multi-antenna analysis
- **TX loopback capture**: Ability to capture transmitted IQ samples for baseband transmitter validation
- **Extended metadata**: Each capture includes timestamp, AGC gain/lock status, RSSI, and various internal state signals
- **Configurable capture length**: 1-8187 samples per trigger (1-4095 for smaller FPGAs)
- **Pre-trigger history**: Capture samples before the trigger event occurred

The feature operates through the `side_ch.ko` kernel module and streams data to user space via UDP for real-time visualization and offline analysis.

Sources: [doc/app_notes/iq.md:1-241](), [doc/app_notes/README.md:14-16]()

## System Architecture

### IQ Capture Data Flow

```mermaid
graph TB
    subgraph "FPGA Hardware"
        RxPath["RX Path<br/>(openofdm_rx)"]
        TxPath["TX Path<br/>(openofdm_tx, tx_intf)"]
        SideChHW["side_ch_control.v<br/>IQ capture logic"]
        TriggerLogic["Trigger Logic<br/>32 conditions"]
        FIFOPre["Pre-trigger FIFO<br/>4096/8192 depth"]
        FIFOPost["Post-trigger FIFO"]
        DMAEngine["AXI DMA Engine"]
        
        RxPath -->|"rx_iq0, rx_iq1"| SideChHW
        TxPath -->|"tx_iq0, tx_intf_iq"| SideChHW
        SideChHW -->|"AGC gain"| TriggerLogic
        SideChHW -->|"RSSI"| TriggerLogic
        SideChHW -->|"FCS result"| TriggerLogic
        SideChHW -->|"preamble detect"| TriggerLogic
        
        TriggerLogic -->|"iq_trigger"| FIFOPre
        FIFOPre --> FIFOPost
        FIFOPost --> DMAEngine
    end
    
    subgraph "Kernel Space"
        SideChDriver["side_ch.ko<br/>Side channel driver"]
        DMADriver["xilinx_dma.ko"]
        UDPStack["UDP/IP Stack"]
        
        DMAEngine -->|"DMA transfer"| DMADriver
        DMADriver -->|"iq_data"| SideChDriver
        SideChDriver -->|"UDP packets"| UDPStack
    end
    
    subgraph "User Space"
        SideChCtl["side_ch_ctl<br/>Control utility"]
        IQCapture["iq_capture.py<br/>Real-time display"]
        IQCapture2Ant["iq_capture_2ant.py<br/>Dual antenna display"]
        MatlabScript["test_iq_file_display.m<br/>Offline analysis"]
        
        SideChCtl -->|"register write"| SideChDriver
        UDPStack -->|"UDP :4000"| IQCapture
        UDPStack -->|"UDP :4000"| IQCapture2Ant
        IQCapture -->|"iq.txt"| MatlabScript
    end
    
    subgraph "Configuration Flow"
        User["User Commands"]
        User -->|"insmod side_ch.ko iq_len_init=N"| SideChDriver
        User -->|"./side_ch_ctl wh8dY"| SideChCtl
        User -->|"./side_ch_ctl wh11dY"| SideChCtl
        User -->|"./side_ch_ctl g"| SideChCtl
    end
```

**IQ Capture Data Flow Architecture**

The architecture consists of three layers. In the FPGA, the `side_ch_control.v` module continuously stores IQ samples in a circular pre-trigger FIFO. When a trigger condition is met, it captures the pre-trigger history plus additional samples into a post-trigger FIFO, then transfers the data via DMA. The kernel module `side_ch.ko` receives DMA interrupts, packetizes the data with metadata, and transmits it via UDP to user space tools on port 4000. User space tools (`iq_capture.py`, `iq_capture_2ant.py`) provide real-time visualization, while MATLAB scripts enable offline analysis.

Sources: [doc/app_notes/iq.md:65-80](), [user_space/side_ch_ctl_src/iq_capture.py:83-137]()

## IQ Data Format

### Single Antenna Mode

Each IQ capture consists of a 64-bit timestamp followed by `iq_len` IQ samples, where each sample is encoded in 64 bits (4 × 16-bit words):

```mermaid
graph LR
    subgraph "Single IQ Capture Packet"
        TS["Timestamp<br/>64-bit TSF value"]
        IQ1["IQ Sample 1<br/>4×16-bit words"]
        IQ2["IQ Sample 2<br/>4×16-bit words"]
        IQN["IQ Sample N<br/>4×16-bit words"]
        
        TS --> IQ1
        IQ1 --> IQ2
        IQ2 -.-> IQN
    end
    
    subgraph "IQ Sample Structure (64 bits)"
        I["Word 0:<br/>I value<br/>(int16)"]
        Q["Word 1:<br/>Q value<br/>(int16)"]
        AGC["Word 2:<br/>bit15: ch_idle<br/>bit7: AGC lock<br/>bit6-0: AGC gain"]
        RSSI["Word 3:<br/>bit15: demod<br/>bit14: tx_rf<br/>bit13: fcs_ok<br/>bit10-0: RSSI"]
        
        I --> Q
        Q --> AGC
        AGC --> RSSI
    end
```

**IQ Sample Data Format**

| Field | Size | Description |
|-------|------|-------------|
| Timestamp | 64-bit | TSF timer value when trigger condition met |
| I value | 16-bit signed | In-phase component from selected antenna |
| Q value | 16-bit signed | Quadrature component from selected antenna |
| AGC gain | 7-bit | AD9361 AGC gain value (0-127) |
| AGC lock | 1-bit | AGC lock status (bit 7 of word 2) |
| ch_idle | 1-bit | Channel idle indicator (bit 15 of word 2) |
| RSSI | 11-bit | Uncalibrated RSSI in half-dB units (bits 10-0 of word 3) |
| fcs_ok | 1-bit | FCS checksum pass/fail (bit 13 of word 3) |
| tx_rf | 1-bit | TX RF ongoing indicator (bit 14 of word 3) |
| demod | 1-bit | Demodulation ongoing indicator (bit 15 of word 3) |

Sources: [doc/app_notes/iq.md:69-79](), [user_space/side_ch_ctl_src/iq_capture.py:58-81]()

### Dual Antenna Mode

In dual antenna mode, both RX0 and RX1 IQ samples are captured coherently. The format changes to include both antennas:

| Field | Size | Description |
|-------|------|-------------|
| Timestamp | 64-bit | TSF timer value when trigger condition met |
| RX0 I value | 16-bit signed | In-phase from main antenna (word 0) |
| RX0 Q value | 16-bit signed | Quadrature from main antenna (word 1) |
| RX1 I value | 16-bit signed | In-phase from monitoring antenna (word 2) |
| RX1 Q value | 16-bit signed | Quadrature from monitoring antenna (word 3) |

This mode is enabled by `./side_ch_ctl wh3h11` and is primarily used for collision detection by monitoring both antennas simultaneously.

Sources: [doc/app_notes/iq_2ant.md:1-119](), [user_space/side_ch_ctl_src/iq_capture_2ant.py:32-50]()

## Trigger Conditions

### Trigger Condition Table

The IQ capture trigger condition is configured via `side_ch_ctl wh8dY` where Y specifies the trigger mode:

| Value | Trigger Condition | Use Case |
|-------|------------------|----------|
| 0 | FCS checksum result (pass or fail), or free run | General packet capture |
| 1 | FCS checksum pass only | Valid packet capture |
| 2 | FCS checksum fail only | Error analysis |
| 3 | TX IQ becomes non-zero (first output) | TX baseband validation |
| 4 | SIGNAL field checksum pass | Valid OFDM symbol capture |
| 5 | SIGNAL field checksum fail | SIGNAL field error analysis |
| 6 | SIGNAL field result, HT packet | 802.11n packet capture |
| 7 | SIGNAL field result, non-HT packet | Legacy 802.11a/g capture |
| 8 | Long preamble detected | Packet start detection |
| 9 | Short preamble detected | Alternative packet detection |
| 10 | RSSI above threshold | Signal strength triggered |
| 11 | RSSI below threshold | Low signal analysis |
| 12 | AGC unlock event | AGC behavior analysis |
| 13 | AGC lock event | AGC convergence study |
| 14 | AGC gain above threshold | Gain-based triggering |
| 15 | AGC gain below threshold | Low gain scenarios |
| 16 | TX control state hit | Specific MAC state capture |
| 17 | phy_tx_done signal | TX completion |
| 18 | TX baseband start | TX baseband onset |
| 19 | TX baseband end | TX baseband completion |
| 20 | TX RF start | TX RF onset |
| 21 | TX RF end | TX RF completion |
| 22 | TX started (packet needs ACK) | ACK-required TX start |
| 23 | TX done (packet needs ACK) | ACK timing measurement |
| 24 | TX state and phy_type match | Specific packet type in specific state |
| 25 | addr1 and/or addr2 match | Address-filtered capture |
| 26 | TX RF start (packet needs ACK) | ACK TX RF timing |
| 27 | TX RF end (packet needs ACK) | ACK TX RF completion |
| 28 | TX baseband with collision (RX1 IQ above threshold) | Collision detection |
| 29 | TX RF with collision (RX1 IQ above threshold) | RF-level collision |
| 30 | TX start with collision | TX initiation collision |
| 31 | TX start (needs ACK) with collision | ACK-required TX collision |

Sources: [doc/app_notes/iq.md:91-131]()

### Trigger Configuration Flow

```mermaid
graph TB
    subgraph "Basic Trigger Setup"
        InsertModule["insmod side_ch.ko<br/>iq_len_init=8187"]
        SetPreTrig["side_ch_ctl wh11d4094<br/>Set pre_trigger_len"]
        SetTrigCond["side_ch_ctl wh8d23<br/>Set trigger condition"]
        EnableCapture["side_ch_ctl g<br/>Start capture loop"]
        
        InsertModule --> SetPreTrig
        SetPreTrig --> SetTrigCond
        SetTrigCond --> EnableCapture
    end
    
    subgraph "Address Match Trigger (25)"
        EnableAddrMatch["side_ch_ctl wh1h6001<br/>Enable addr1/addr2 match"]
        SetAddr1["side_ch_ctl wh6hXXXXXXXX<br/>Set addr1 target"]
        SetAddr2["side_ch_ctl wh7hXXXXXXXX<br/>Set addr2 target"]
        SetTrig25["side_ch_ctl wh8d25<br/>Trigger on address match"]
        
        EnableAddrMatch --> SetAddr1
        SetAddr1 --> SetAddr2
        SetAddr2 --> SetTrig25
    end
    
    subgraph "Threshold Triggers (10-15)"
        SetRSSIThresh["side_ch_ctl wh9dY<br/>Set RSSI threshold<br/>(0-2047)"]
        SetAGCThresh["side_ch_ctl wh10dY<br/>Set AGC gain threshold<br/>(0-127)"]
        SetTrigRSSI["side_ch_ctl wh8d10<br/>RSSI above threshold"]
        SetTrigAGC["side_ch_ctl wh8d14<br/>AGC gain above threshold"]
        
        SetRSSIThresh --> SetTrigRSSI
        SetAGCThresh --> SetTrigAGC
    end
    
    subgraph "TX State Trigger (16, 24)"
        SetTXState["side_ch_ctl wh5h230<br/>Set target tx_control_state<br/>and phy_type"]
        SetTrig16["side_ch_ctl wh8d16<br/>Trigger on state hit"]
        
        SetTXState --> SetTrig16
    end
    
    subgraph "Free Running Mode"
        SetTrig0["side_ch_ctl wh8d0"]
        EnableFree["side_ch_ctl wh5d1<br/>Enable free run bit"]
        
        SetTrig0 --> EnableFree
    end
```

**Trigger Condition Configuration Workflows**

Different trigger conditions require different configuration sequences. Basic triggers only need the trigger condition value. Address-based triggers (condition 25) require configuring address match targets and enabling match flags. Threshold-based triggers (10-15) require setting RSSI or AGC thresholds. TX state triggers (16, 24) require specifying target MAC states. Free running mode requires both trigger condition 0 and enabling the free run bit in register 5.

Sources: [doc/app_notes/iq.md:81-160]()

## Configuration Parameters

### Register Map

The IQ capture feature is configured through the `side_ch_ctl` utility which writes to hardware registers:

| Command | Register | Field | Range | Description |
|---------|----------|-------|-------|-------------|
| `wh3hY` | 3 | iq_src_sel | 0x00-0x11 | IQ source selection and dual antenna enable |
| `wh5hY` | 5 | multi_func | 0x000-0x3FF | Free run bit, TX state target, phy_type |
| `wh6hY` | 6 | addr1_target | 32-bit | Target MAC address 1 (last 32 bits) |
| `wh7hY` | 7 | addr2_target | 32-bit | Source MAC address 2 (last 32 bits) |
| `wh8dY` | 8 | trigger_cond | 0-31 | Trigger condition selection |
| `wh9dY` | 9 | rssi_th | 0-2047 | RSSI threshold (half-dB) |
| `wh10dY` | 10 | agc_gain_th | 0-127 | AGC gain threshold |
| `wh11dY` | 11 | pre_trigger_len | 0-8190 | Pre-trigger sample count (0-4094 for small FPGA) |

### IQ Source Selection (Register 3)

Register 3 controls IQ source and dual antenna mode:

| Value | Mode | IQ0 Source | IQ1 Source | Purpose |
|-------|------|------------|------------|---------|
| 0x01 | Single antenna RX | rx_iq0 (main) | N/A | Normal RX capture |
| 0x11 | Dual antenna RX | rx_iq0 (main) | rx_iq1 (monitor) | Collision detection |
| 0x02 | Single antenna TX | openofdm_tx | N/A | TX baseband loopback (trigger mode) |
| 0x03 | Single antenna TX | openofdm_tx | N/A | TX baseband loopback (free run) |
| 0x04 | Single antenna TX | tx_intf | N/A | TX interface loopback (trigger mode) |
| 0x05 | Single antenna TX | tx_intf | N/A | TX interface loopback (free run) |

The most common configurations:
- **RX capture**: `./side_ch_ctl wh3h01` (default, enabled by starting capture without explicit source selection)
- **Dual antenna**: `./side_ch_ctl wh3h11`
- **TX loopback**: `./side_ch_ctl wh5h2` or `./side_ch_ctl wh5h4`

Sources: [doc/app_notes/iq.md:81-160](), [doc/app_notes/iq_2ant.md:73-118]()

### Sample Length Configuration

The `iq_len` parameter defines the number of IQ samples captured per trigger event. It must be set when loading the kernel module and cannot be changed without reloading:

```bash
insmod side_ch.ko iq_len_init=8187
```

**Constraints:**
- Maximum for large FPGA (7035, etc.): 8187 samples (limited by UDP packet size: `(65507/8)-1 = 8187`)
- Maximum for small FPGA (7020): 4095 samples (limited by FPGA FIFO depth)
- Minimum: 1 sample

The `iq_len` value must be consistently used across all tools:
- Kernel module: `iq_len_init` parameter
- Python scripts: command line argument (e.g., `python3 iq_capture.py 8187`)
- MATLAB scripts: `iq_len` variable in script

Sources: [doc/app_notes/iq.md:206-218]()

### Pre-Trigger Length

The pre-trigger length specifies how many samples before the trigger event are captured:

```bash
./side_ch_ctl wh11d4094
```

- Range for large FPGA: 0-8190
- Range for small FPGA: 0-4094
- Typical use: Set large value (e.g., 4094) to capture history before trigger, or small value (e.g., 1) to focus on post-trigger events

The pre-trigger mechanism works by continuously storing samples in a circular FIFO. When triggered, the FIFO contents (history) plus additional samples are captured.

Sources: [doc/app_notes/iq.md:84-90]()

### Capture Interval

The `side_ch_ctl g` command continuously captures IQ data with a default 100ms interval. To modify:

```bash
./side_ch_ctl gN
```

Where N is the interval in milliseconds (e.g., `g1` for 1ms, `g1000` for 1 second).

For single-shot capture or external control timing, use `g0` to capture once without automatic repetition.

Sources: [doc/app_notes/iq.md:155-159]()

## Capture Modes and Use Cases

### Single Antenna RX Capture

The default mode captures IQ samples from the main RX antenna based on configured trigger conditions.

**Basic setup:**
```bash
cd openwifi
./wgd.sh
./monitor_ch.sh sdr0 11
insmod side_ch.ko iq_len_init=8187
./side_ch_ctl wh11d4094      # Set pre-trigger length
./side_ch_ctl wh8d0           # Trigger on FCS result
./side_ch_ctl g               # Start capture
```

**On host PC:**
```bash
python3 iq_capture.py 8187
```

This displays three real-time figures:
1. I/Q samples with overlaid state indicators (fcs_ok, demod, tx_rf, ch_idle)
2. AGC gain value and lock status
3. RSSI (uncalibrated, half-dB units)

All data is simultaneously written to `iq.txt` for offline analysis.

Sources: [doc/app_notes/iq.md:24-64]()

### Dual Antenna Collision Capture

Dual antenna mode enables detection of collisions by monitoring both RX antennas simultaneously. The main antenna (RX0) is used for communication, while the monitoring antenna (RX1) is placed near the peer WiFi node to detect simultaneous transmissions.

**Setup procedure:**

1. **Configure RX1 AGC and gain** (in `rf_init.sh`):
```bash
echo manual > in_voltage1_gain_control_mode
echo 20 > in_voltage1_hardwaregain
```

2. **Load side channel module:**
```bash
insmod side_ch.ko iq_len_init=8187
./side_ch_ctl wh11d2000       # Small pre-trigger to see post-trigger events
```

3. **Enable dual antenna capture and set collision trigger:**
```bash
./side_ch_ctl wh3h11          # Enable dual antenna mode
./side_ch_ctl wh8d23          # Trigger on TX done
./side_ch_ctl g               # Start capture
```

4. **Analyze RX1 amplitude to determine collision threshold:**
   - Run `python3 iq_capture_2ant.py` on host PC
   - Observe the 3rd column (RX1 max amplitude) in terminal output
   - Small values indicate noise, large values indicate peer transmission
   - Determine threshold significantly above noise

5. **Set collision detection trigger:**
```bash
./side_ch_ctl wh8d29          # Trigger condition 29: TX RF + RX1 IQ above threshold
./side_ch_ctl wh9d2500        # Set threshold (example: 2500)
./side_ch_ctl g
```

Now captures occur when both local TX is active AND peer transmission is detected, indicating a collision.

Sources: [doc/app_notes/iq_2ant.md:18-71]()

### TX Loopback Capture

TX loopback enables capture of transmitted baseband IQ samples for validating the transmitter chain. This requires a scenario where TX occurs (e.g., AP beacon transmission or packet injection).

**Trigger mode (captures specific packets):**
```bash
cd openwifi
./fosdem.sh                   # Setup AP mode for beacons
insmod side_ch.ko iq_len_init=511
./side_ch_ctl wh11d1          # Capture mostly post-trigger
./side_ch_ctl wh8d17          # Trigger on phy_tx_done
./side_ch_ctl wh5h2           # IQ source: openofdm_tx core
./side_ch_ctl wh3h11          # Enable capture
./side_ch_ctl g1              # 1ms interval
```

**Free running mode (continuous capture):**
```bash
insmod side_ch.ko iq_len_init=511
./side_ch_ctl wh11d1
./side_ch_ctl wh8d0           # Trigger condition 0 for free run
./side_ch_ctl wh5h3           # IQ source: openofdm_tx (free run variant)
./side_ch_ctl wh3h11
./side_ch_ctl g1
```

**On host PC:**
```bash
python3 iq_capture_2ant.py 511
```

Note: By default, RX baseband is muted during TX. To capture self-TX via RX path:
```bash
./sdrctl dev sdr0 set reg xpu 1 1
```

Sources: [doc/app_notes/iq_2ant.md:73-118](), [doc/app_notes/iq.md:10]()

### ACK Timing Verification

IQ capture can precisely measure ACK timing by capturing the gap between packet reception and ACK transmission.

**Measurement scenario:**
1. **Setup RX ACK timing measurement:**
```bash
insmod side_ch.ko iq_len_init=8187
./side_ch_ctl wh11d5074       # Pre-trigger captures the received packet
./side_ch_ctl wh8d6           # Trigger on RECV_ACK state
./side_ch_ctl g
```

2. **Setup TX ACK timing measurement:**
```bash
./side_ch_ctl wh11d4097
./side_ch_ctl wh8d2           # Trigger on SEND_DFL_ACK state (or 3 for SEND_BLK_ACK)
./side_ch_ctl g
```

**Offline analysis (MATLAB):**
```matlab
test_iq_file_ack_timing_display(8187, 1)
```

The MATLAB script [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:1-190]() analyzes the IQ samples to extract the gap between packet end and ACK start using power-based detection. It identifies:
- `rx_ack_gap_us`: Time between received packet end and ACK reception start
- `tx_ack_gap_us`: Time between transmitted packet end and ACK transmission start

The script automatically detects packet boundaries by computing power ratios in sliding windows and identifying the gap region where power drops significantly.

Sources: [doc/app_notes/README.md:15](), [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:1-190]()

### Frequency Offset Estimation

The IQ capture includes FPGA-based frequency offset estimation. The script `iq_capture_freq_offset.py` compares FPGA estimates with floating-point Python calculations.

**Setup for frequency offset analysis:**
```bash
insmod side_ch.ko iq_len_init=1500
./side_ch_ctl wh11d1497       # Capture mostly preamble
./side_ch_ctl wh7h635c982f    # Set peer MAC address
./side_ch_ctl wh6h44332236    # Set self MAC address
./side_ch_ctl wh1h6001        # Enable MAC address match
./side_ch_ctl wh8d25          # Trigger on address match
./side_ch_ctl g0              # Single capture
```

**Or use preamble detection in clean channel:**
```bash
./side_ch_ctl wh11d1497
./side_ch_ctl wh8d8           # Trigger on long preamble
./side_ch_ctl g0
```

**On host PC:**
```bash
python3 iq_capture_freq_offset.py 1500
```

The script displays phase offset values from both FPGA and Python algorithms. If significantly different, the FPGA frequency estimation module can be overridden using `receiver_phase_offset_override.sh` with Python-computed values.

**Note:** For 802.11ax testing, change `LUT_SIZE` in `iq_capture_freq_offset.py` according to the HE packet structure.

Sources: [doc/app_notes/iq.md:161-188]()

## User Space Tools

### side_ch_ctl Control Utility

The `side_ch_ctl` program [user_space/side_ch_ctl_src/side_ch_ctl.c]() provides the primary interface for configuring IQ capture. It communicates with the kernel module `side_ch.ko` through ioctl calls.

**Command syntax:**
```bash
./side_ch_ctl whXhY   # Write hex value Y to register X
./side_ch_ctl whXdY   # Write decimal value Y to register X
./side_ch_ctl gN      # Start capture loop with N ms interval
```

**Compilation:**
```bash
gcc -o side_ch_ctl side_ch_ctl.c
```

The utility must be compiled on the target board with the correct architecture (ARM 32-bit for Zynq-7000 or ARM 64-bit for ZynqMP).

Sources: [doc/app_notes/iq.md:219-228](), [doc/app_notes/csi.md:124-127]()

### iq_capture.py - Single Antenna Visualization

The `iq_capture.py` script [user_space/side_ch_ctl_src/iq_capture.py:1-138]() provides real-time visualization of single-antenna IQ captures.

**Key functions:**
- `parse_iq(iq, iq_len)`: Parses UDP packet into timestamp, IQ samples, AGC gain, RSSI, and state flags
  - Returns: `timestamp`, `iq_capture`, `agc_gain`, `rssi_half_db`, `ch_idle`, `demod`, `tx_rf`, `fcs_ok`
- `display_iq(...)`: Creates three matplotlib figures with real-time updates
  - Figure 0: I/Q samples with state overlays
  - Figure 1: AGC gain and lock status
  - Figure 2: RSSI (uncalibrated)

**Usage:**
```bash
python3 iq_capture.py [iq_len]
```

The script listens on UDP port 4000, parses incoming packets, displays real-time figures, and writes all data to `iq.txt`.

**Dependencies:**
- numpy
- matplotlib
- python3-tk

Sources: [user_space/side_ch_ctl_src/iq_capture.py:1-138]()

### iq_capture_2ant.py - Dual Antenna Visualization

The `iq_capture_2ant.py` script [user_space/side_ch_ctl_src/iq_capture_2ant.py:1-109]() handles dual-antenna capture mode.

**Key functions:**
- `parse_iq(iq, iq_len)`: Extracts timestamp, RX0 IQ, and RX1 IQ from dual-antenna packets
- `display_iq(iq0_capture, iq1_capture)`: Creates figure with two subplots showing both antennas

**Usage:**
```bash
python3 iq_capture_2ant.py [iq_len]
```

The terminal output prints timestamp and maximum IQ amplitude from both antennas, which is critical for determining collision detection thresholds.

**Output format:**
```
[timestamp] [RX0_max_amplitude] [RX1_max_amplitude]
```

All data is written to `iq_2ant.txt`.

Sources: [user_space/side_ch_ctl_src/iq_capture_2ant.py:1-109]()

### MATLAB Analysis Scripts

#### test_iq_file_display.m

Basic offline IQ analysis script that reads `iq.txt` and generates figures:

```matlab
test_iq_file_display(iq_len)
```

Displays:
- Timestamp plot (TSF values)
- RSSI plot
- I/Q samples
- AGC gain and lock status

Saves IQ capture to `.mat` file for further processing.

#### test_iq_file_ack_timing_display.m

Advanced script [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:1-190]() for ACK timing analysis:

```matlab
timestamp = test_iq_file_ack_timing_display(iq_len, idx_ack_show)
```

**Parameters:**
- `iq_len`: Number of IQ samples per capture (default: 8187)
- `idx_ack_show`: Which capture index to display in detail (default: 1)

**Outputs:**
- RX/TX ACK gap measurements in microseconds
- Plots showing packet gaps, control states, frame types
- Mean ACK gap statistics across all captures

**Key algorithm** [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:154-190]():
- Uses power ratio in sliding windows to detect packet boundaries
- Identifies gap start where power ratio exceeds threshold (e.g., 100x)
- Identifies gap end where power ratio falls below inverse threshold (1/100)
- Converts sample indices to microseconds (20 Msps → 50ns per sample)

Sources: [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:1-190]()

## Integration with Other Modes

The IQ capture infrastructure operates independently of the WiFi operational mode. After establishing communication in AP, client, or ad-hoc mode, IQ capture can be activated without disrupting the connection.

**Example for AP mode:**
```bash
./fosdem.sh                   # Setup AP
# Wait for client connection
insmod side_ch.ko iq_len_init=8187
./side_ch_ctl wh8d1           # Trigger on valid packets
./side_ch_ctl g
```

**Example for ad-hoc mode:**
```bash
./ad-hoc.sh sdr0 44 1234      # Setup ad-hoc network
# Wait for peer connection
insmod side_ch.ko iq_len_init=8187
./side_ch_ctl wh8d1
./side_ch_ctl g
```

The IQ capture continues to operate as long as the `side_ch.ko` module is loaded and traffic flows through the system.

Sources: [doc/app_notes/iq.md:230-232]()

## Packet-IQ Timestamp Correlation

To correlate IQ captures with WiFi packets captured by tcpdump/Wireshark, use the timestamp field as the common identifier.

**Procedure:**

1. **Start packet capture:**
```bash
tcpdump -i sdr0 -w capture.pcap
```

2. **Start IQ capture:**
```bash
./side_ch_ctl g
python3 iq_capture.py
```

3. **Correlate timestamps:**
   - IQ capture timestamp: 64-bit TSF timer value (printed by Python script)
   - Packet capture timestamp: TSF value shown in Wireshark or tcpdump with appropriate display filter

**Important notes:**
- The IQ timestamp marks when the trigger condition was met, which may differ from packet start time depending on trigger type and pre-trigger length
- Both timestamps share the same time base (TSF timer, incremented at 1 MHz)
- For accurate correlation, understand the temporal relationship between trigger event and packet boundaries

**Example correlation workflow:**
- Trigger condition 23 (TX done, needs ACK): Timestamp occurs at end of TX
- Trigger condition 8 (long preamble detected): Timestamp occurs at preamble detection
- Pre-trigger length affects the temporal relationship between captured IQ samples and trigger timestamp

Sources: [doc/app_notes/iq.md:233-241]()

## Driver Implementation

The IQ capture functionality is implemented in the `side_ch.ko` kernel module, which provides:

**Key responsibilities:**
- DMA configuration for receiving IQ data from FPGA
- UDP socket creation and packet transmission to user space
- Hardware register interface for configuration
- Buffer management for IQ samples

**Build procedure:**
```bash
$OPENWIFI_DIR/driver/side_ch/make_driver.sh $OPENWIFI_DIR $XILINX_DIR ARCH_BIT
```

Where `ARCH_BIT` is:
- 32 for Zynq-7000 (SDRPI, ANTSDR, ZC706, ADRV9364Z7020, etc.)
- 64 for Zynq UltraScale+ (ZCU102, ZCU102+FMCS2, etc.)

**Module parameters:**
- `iq_len_init`: Sets IQ sample count per capture (required for IQ mode)
- `num_eq_init`: Sets equalizer output count (for CSI mode, see [CSI Extraction and Analysis](#5.2))

**Note:** Only one mode (IQ or CSI) can be active. Loading with `iq_len_init` enables IQ mode; loading without parameters or with `num_eq_init` enables CSI mode.

Sources: [doc/app_notes/iq.md:219-228](), [doc/app_notes/csi.md:118-127]()

---

# Page: CSI Extraction and Analysis

# CSI Extraction and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/app_notes/README.md](doc/app_notes/README.md)
- [doc/app_notes/csi.md](doc/app_notes/csi.md)
- [doc/app_notes/iq.md](doc/app_notes/iq.md)
- [doc/app_notes/iq_2ant.md](doc/app_notes/iq_2ant.md)
- [user_space/side_ch_ctl_src/iq_capture.py](user_space/side_ch_ctl_src/iq_capture.py)
- [user_space/side_ch_ctl_src/iq_capture_2ant.py](user_space/side_ch_ctl_src/iq_capture_2ant.py)
- [user_space/side_ch_ctl_src/side_info_display.py](user_space/side_ch_ctl_src/side_info_display.py)
- [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m](user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m)
- [user_space/side_ch_ctl_src/test_side_info_file_display.m](user_space/side_ch_ctl_src/test_side_info_file_display.m)

</details>



This page documents the Channel State Information (CSI) extraction capabilities in OpenWifi. The platform extends traditional CSI to include "Chip State Information," providing detailed PHY layer state including frequency offset estimation, channel response per subcarrier, and equalizer constellation outputs. For raw IQ sample capture instead of processed CSI data, see page 5.1.

## CSI Extraction Architecture

CSI extraction is implemented through the side channel infrastructure that extracts processed PHY layer information from the FPGA OpenOFDM receiver pipeline. Unlike IQ capture which captures raw time-domain samples, CSI capture obtains frequency-domain channel estimates and demodulated equalizer outputs.

**CSI Data Flow Diagram**

```mermaid
graph TB
    subgraph "FPGA - openofdm_rx"
        RxIQ["RX IQ Samples"]
        FFT["FFT / Demod"]
        ChEst["Channel Estimator"]
        Equalizer["Equalizer"]
        Viterbi["Viterbi Decoder"]
    end
    
    subgraph "FPGA - side_ch_control.v"
        FreqOffset["freq_offset_i"]
        CSIData["csi_valid + data"]
        EqData["equalizer_out"]
        Packer["side_info Packer"]
        FIFO["side_ch_fifo"]
    end
    
    subgraph "Kernel - side_ch.ko"
        DMA["xilinx_dma Read"]
        Buffer["Ring Buffer"]
        UDPSend["UDP Socket"]
    end
    
    subgraph "User Space"
        SideChCtl["side_ch_ctl"]
        Python["side_info_display.py"]
        MATLAB["test_side_info_file_display.m"]
    end
    
    RxIQ --> FFT
    FFT --> ChEst
    ChEst --> CSIData
    ChEst --> FreqOffset
    FFT --> Equalizer
    Equalizer --> EqData
    
    FreqOffset --> Packer
    CSIData --> Packer
    EqData --> Packer
    Packer --> FIFO
    FIFO --> DMA
    
    DMA --> Buffer
    Buffer --> UDPSend
    UDPSend --> SideChCtl
    SideChCtl --> Python
    Python --> MATLAB
```

The CSI data originates from three sources within the OpenOFDM receiver:
- **freq_offset_i**: Frequency offset estimated during preamble detection
- **csi_valid + csi**: Channel response for each of 56 subcarriers from channel estimator
- **equalizer_out**: Equalized constellation points from the equalizer

Sources: [doc/app_notes/csi.md:44-49](), [user_space/side_ch_ctl_src/side_info_display.py:107-139]()

## CSI Packet Format

Each CSI capture produces a packet containing timestamp, frequency offset, channel state information for all subcarriers, and optionally equalizer constellation outputs.

**CSI Packet Structure**

| Field | Size | Description |
|-------|------|-------------|
| timestamp | 64 bits | TSF timer value at packet reception |
| freq_offset | 64 bits (16 used) | Estimated frequency offset in Hz |
| CSI[0..55] | 56 × 64 bits | Complex channel response (I/Q) per subcarrier |
| equalizer[0..n×52-1] | n×52 × 64 bits | Equalized constellation points (n configurable 0-8) |

**Detailed Field Descriptions:**

- **timestamp**: 64-bit unsigned integer matching the TSF (Time Synchronization Function) timer. This value is identical to timestamps reported by tcpdump/wireshark, enabling correlation between CSI data and packet captures.

- **freq_offset**: Signed 16-bit value in the first word, calculated as `(20e6 × int16_value / 512) / (2π)` Hz. The remaining 48 bits are reserved.

- **CSI**: 56 complex values (I and Q each 16-bit signed integers) representing the channel frequency response. Subcarrier ordering: DC is at index 28, with indices [0-27] representing negative frequencies and [28-55] representing DC and positive frequencies. The python and MATLAB parsers reorder this to place DC in the center.

- **equalizer**: For each OFDM symbol, up to 8 sets of 52 equalized constellation points. Non-HT packets have 48 data subcarriers; 4 padding values of `{32767, 32767}` are inserted to reach 52. Values of `{32767, 32767}` should be filtered out during analysis.

**Packet Structure Diagram**

```mermaid
graph LR
    Packet["CSI Packet"]
    Header["Header<br/>(2 × 64-bit)"]
    CSI["CSI Array<br/>(56 × 64-bit)"]
    EQ["Equalizer Array<br/>(num_eq × 52 × 64-bit)"]
    
    Packet --> Header
    Packet --> CSI
    Packet --> EQ
    
    Header --> TS["timestamp<br/>(64-bit TSF)"]
    Header --> FO["freq_offset<br/>(16-bit signed + 48-bit reserved)"]
    
    CSI --> SubC["Per subcarrier:<br/>I (16-bit) + Q (16-bit)<br/>+ 32-bit reserved"]
    
    EQ --> EqSym["Per symbol × 52:<br/>I (16-bit) + Q (16-bit)<br/>+ 32-bit reserved"]
```

Sources: [doc/app_notes/csi.md:47-56](), [user_space/side_ch_ctl_src/side_info_display.py:107-139](), [user_space/side_ch_ctl_src/test_side_info_file_display.m:1-61]()

## Frequency Offset Measurement

The frequency offset field reports the carrier frequency offset estimated by the OpenOFDM receiver during preamble detection. This value represents the difference between the transmitter and receiver local oscillators.

**Frequency Offset Calculation**

The raw frequency offset value from FPGA is a signed 16-bit integer representing phase increment per sample. The conversion to Hz is:

```
freq_offset_hz = (20e6 × int16_value / 512) / (2π)
```

Where:
- `20e6` is the sample rate (20 MHz)
- `512` is the phase accumulator resolution
- `int16_value` is the signed 16-bit value from FPGA
- Division by `2π` converts radians/sample to Hz

**Validation Against Python Algorithm**

The script `iq_capture_freq_offset.py` compares the FPGA's frequency offset estimation against a floating-point Python algorithm applied to captured IQ samples. To validate:

```bash
# On board - capture long preamble with address matching
insmod side_ch.ko iq_len_init=1500
./side_ch_ctl wh11d1497
./side_ch_ctl wh7h635c982f  # Peer MAC last 32 bits
./side_ch_ctl wh6h44332236  # Self MAC last 32 bits
./side_ch_ctl wh1h6001      # Enable address matching
./side_ch_ctl wh8d25        # Trigger on address match
./side_ch_ctl g0

# On host PC
python3 iq_capture_freq_offset.py 1500
```

If the FPGA and Python estimates differ significantly, the FPGA estimation module can be overridden using `receiver_phase_offset_override.sh`.

Sources: [doc/app_notes/iq.md:161-189](), [user_space/side_ch_ctl_src/side_info_display.py:118]()

## Channel State Information (CSI)

The CSI array contains the complex channel frequency response estimated during packet reception. For 802.11a/g/n, this includes 56 subcarriers covering the 20 MHz channel bandwidth.

**Subcarrier Mapping**

| Index Range | Content | Description |
|-------------|---------|-------------|
| 0-27 | Negative frequencies | Subcarriers below DC |
| 28 | DC | Center frequency (typically nulled) |
| 29-55 | Positive frequencies | Subcarriers above DC |

The Python and MATLAB parsers reorder the data to place DC at the center for easier visualization and analysis. This is done by the operation: `csi = [csi[29:end,:]; csi[1:28,:]]` in MATLAB.

**CSI Interpretation**

Each CSI value is a complex number `H[k] = I[k] + j×Q[k]` representing:
- **Magnitude**: `|H[k]|` indicates the channel gain at subcarrier k
- **Phase**: `∠H[k]` indicates the phase shift at subcarrier k

The magnitude reflects path loss, fading, and multipath effects. The phase carries timing and distance information, useful for sensing applications.

**Phase Unwrapping**

For phase analysis, unwrapping is essential to remove 2π discontinuities:

```matlab
unwrap_phase = unwrap(angle(csi[:,packet_idx]))
mid_phase = unwrap_phase[len(unwrap_phase)//2-1]
unwrap_phase = unwrap_phase - mid_phase  % Remove linear phase
```

The linear phase removal centers the phase response around the DC subcarrier, eliminating timing offset effects.

Sources: [user_space/side_ch_ctl_src/side_info_display.py:63-68](), [user_space/side_ch_ctl_src/test_side_info_file_display.m:44-49]()

## Equalizer Outputs

The equalizer outputs provide the demodulated constellation points after channel equalization. These are the actual symbol values before Viterbi decoding.

**Equalizer Configuration**

The number of equalizer outputs per packet is configured via the `num_eq_init` parameter when loading the side_ch module:

```bash
insmod side_ch.ko num_eq_init=3  # Capture first 3 OFDM symbols
```

Valid range: 0-8 symbols per packet. Setting `num_eq_init=0` captures only CSI and frequency offset without equalizer data.

**Data Structure**

Each equalizer set contains 52 complex values:
- **Non-HT (802.11a/g)**: 48 data subcarriers + 4 padding values `{32767, 32767}`
- **HT (802.11n)**: Full 52 data subcarriers

**Constellation Analysis**

The equalizer outputs show the received constellation before forward error correction. Ideal BPSK/QPSK/16-QAM/64-QAM constellation points indicate:
- **Clean signal**: Points cluster tightly around ideal locations
- **Noisy signal**: Points scattered around ideal locations
- **Interference**: Points show systematic distortion

**Filtering Padding Values**

When processing equalizer data, filter out padding values:

```python
equalizer[equalizer == 32767+32767*1j] = np.nan
```

Or in MATLAB:
```matlab
equalizer(equalizer == 32767+1i*32767) = NaN;
```

Sources: [doc/app_notes/csi.md:105-116](), [user_space/side_ch_ctl_src/side_info_display.py:30-50](), [user_space/side_ch_ctl_src/test_side_info_file_display.m:42-53]()

## Conditional CSI Capture

CSI capture can be configured to trigger only on packets matching specific conditions: Frame Control (FC), destination address (addr1), or source address (addr2). This enables selective capture for specific traffic flows or packet types.

**Conditional Capture Register Map**

| Register | Function | Format |
|----------|----------|--------|
| wh1 | Enable/disable conditions | bit14: addr2, bit13: addr1, bit12: FC, bit11-0: must be 0x001 |
| wh5 | FC match target | 16-bit FC value |
| wh6 | addr1 match target | Last 32 bits of MAC address |
| wh7 | addr2 match target | Last 32 bits of MAC address |

**Configuration Examples**

```bash
# Example 1: Capture only from specific source (MAC: 56:5b:01:ec:e2:8f)
./side_ch_ctl wh1h4001      # Enable addr2 match (bit14=1)
./side_ch_ctl wh7h01ece28f  # Set addr2 target (last 32 bits)
./side_ch_ctl g             # Start capture

# Example 2: Capture specific frame type (Data frames, FC=0x0008)
./side_ch_ctl wh1h1001      # Enable FC match (bit12=1)
./side_ch_ctl wh5h0008      # Set FC target value
./side_ch_ctl g

# Example 3: Capture from specific source to specific destination
./side_ch_ctl wh1h6001      # Enable both addr1 and addr2 (bit13=1, bit14=1)
./side_ch_ctl wh6h44332236  # Set addr1 target
./side_ch_ctl wh7h01ece28f  # Set addr2 target
./side_ch_ctl g

# Example 4: Disable conditional capture (all packets)
./side_ch_ctl wh1h0001      # Disable all matching
./side_ch_ctl g
```

**Address Matching Details**

MAC addresses in 802.11 frames are 48 bits (6 bytes). The matching logic uses only the last 32 bits for efficiency:
- Full MAC: `56:5b:01:ec:e2:8f`
- Last 32 bits: `01:ec:e2:8f` → `0x01ece28f`

This provides sufficient uniqueness for most scenarios while reducing hardware resources.

**Frame Control (FC) Field**

The FC field is the first 16 bits of an 802.11 MAC header:

| FC Value | Frame Type | Description |
|----------|------------|-------------|
| 0x0008 | Data | Data frame |
| 0x0048 | Data-QoS | QoS Data frame |
| 0x00d4 | Control-ACK | ACK frame |
| 0x0080 | Management-Beacon | Beacon frame |

**Conditional Capture Diagram**

```mermaid
graph TB
    Packet["Incoming Packet"]
    FCCheck["FC Match?"]
    Addr1Check["addr1 Match?"]
    Addr2Check["addr2 Match?"]
    Capture["Capture CSI"]
    Discard["Discard"]
    
    Packet --> FCCheck
    FCCheck -->|"Enabled & Match"| Addr1Check
    FCCheck -->|"Disabled"| Addr1Check
    FCCheck -->|"Enabled & No Match"| Discard
    
    Addr1Check -->|"Enabled & Match"| Addr2Check
    Addr1Check -->|"Disabled"| Addr2Check
    Addr1Check -->|"Enabled & No Match"| Discard
    
    Addr2Check -->|"Enabled & Match"| Capture
    Addr2Check -->|"Disabled"| Capture
    Addr2Check -->|"Enabled & No Match"| Discard
```

Sources: [doc/app_notes/csi.md:58-98](), [doc/app_notes/iq.md:167-176]()

## Quick Start: Basic CSI Capture

To quickly set up CSI capture and visualization:

**On the SDR Board:**

```bash
cd openwifi
./wgd.sh                      # Load drivers and FPGA image
./monitor_ch.sh sdr0 11       # Set monitor mode on channel 11
insmod side_ch.ko             # Load side channel module (default CSI mode)
./side_ch_ctl g               # Start CSI capture (100ms interval)
```

You should see output like:
```
loop 64 side info count 61
loop 128 side info count 99
...
```

The increasing "side info count" indicates CSI packets are being captured and transmitted.

**On the Host Computer (192.168.10.1):**

```bash
cd openwifi/user_space/side_ch_ctl_src
python3 side_info_display.py
```

This displays three real-time plots:
1. **Frequency offset** over time (Hz)
2. **CSI amplitude and phase** per subcarrier
3. **Equalizer constellation** diagram

All data is also saved to `side_info.txt` for offline analysis with the MATLAB script `test_side_info_file_display.m`.

**Adjusting Capture Interval:**

```bash
./side_ch_ctl g400  # Capture every 400ms instead of default 100ms
```

The interval is specified in milliseconds.

Sources: [doc/app_notes/csi.md:12-42]()

## CSI vs IQ Capture Modes

The side_ch module operates in one of two mutually exclusive modes:

| Mode | Activation | Data Type | Use Case |
|------|-----------|-----------|----------|
| CSI Mode | `insmod side_ch.ko` (default) | Processed frequency-domain data | Channel analysis, sensing |
| IQ Mode | `insmod side_ch.ko iq_len_init=N` | Raw time-domain samples | Signal analysis, debugging |

**Mode Selection:**

```bash
# CSI Mode (default)
insmod side_ch.ko
insmod side_ch.ko num_eq_init=5  # CSI with 5 equalizer symbols

# IQ Mode (see page 5.1 for details)
insmod side_ch.ko iq_len_init=8187  # Switch to IQ capture
```

The mode is determined at module load time and cannot be changed without reloading the module.

Sources: [doc/app_notes/csi.md:105-116](), [doc/app_notes/iq.md:206-218]()

## Offline Analysis with MATLAB

The MATLAB script `test_side_info_file_display.m` provides comprehensive offline analysis of captured CSI data.

**Basic Usage:**

```matlab
% Load and analyze with default parameters (num_eq=8)
[timestamp, csi, freq_offset, equalizer] = test_side_info_file_display();

% Specify custom num_eq and different file
[timestamp, csi, freq_offset, equalizer] = test_side_info_file_display(3, 'my_data.txt');

% Analyze a specific packet (index 50)
[timestamp, csi, freq_offset, equalizer] = test_side_info_file_display(8, 'side_info.txt', 50);
```

**Generated Plots:**

1. **CSI Amplitude and Phase**: All packets, all subcarriers
2. **Equalizer Constellation**: Scatter plot of all equalized symbols
3. **Timestamp**: TSF timer progression
4. **Frequency Offset**: Per-packet frequency offset in Hz
5. **Single Packet Detail**: CSI amplitude and phase for specified packet

**Data Extraction:**

The function returns structured data for custom analysis:

```matlab
timestamp      % uint64 array: TSF values
csi            % complex matrix: 56 subcarriers × num_packets
freq_offset    % double array: frequency offset in Hz per packet
equalizer      % complex matrix: (num_eq×52) × num_packets
```

**CSI Processing Example:**

```matlab
% Calculate average channel response
avg_csi = mean(abs(csi), 2);

% Detect frequency-selective fading
fading_depth = max(avg_csi) - min(avg_csi);

% Extract phase slope (proportional to delay)
unwrapped_phase = unwrap(angle(csi(:,1)));
delay_estimate = polyfit(1:56, unwrapped_phase', 1);
```

Sources: [user_space/side_ch_ctl_src/test_side_info_file_display.m:1-61]()

## Integration with WiFi Packet Capture

CSI data can be correlated with WiFi packet captures to associate channel state with specific frames. The timestamp field in CSI data matches the TSF timer used by packet capture tools.

**Simultaneous Capture Setup:**

```bash
# Terminal 1: Start packet capture
tcpdump -i sdr0 -w packets.pcap

# Terminal 2: Start CSI capture
insmod side_ch.ko
./side_ch_ctl g
```

**Timestamp Correlation:**

The CSI timestamp is the 64-bit TSF timer value at the moment of packet reception. This is the same timestamp visible in:
- tcpdump radiotap headers
- Wireshark packet details
- dmesg kernel logs from the sdr driver

**Correlation Example:**

```python
import pyshark
import numpy as np

# Load CSI data
csi_data = np.loadtxt('side_info.txt')
csi_timestamps = extract_timestamps(csi_data)

# Load packet capture
cap = pyshark.FileCapture('packets.pcap')

# Match by timestamp
for packet in cap:
    tsf = int(packet.radiotap.tsft)  # TSF from radiotap
    matching_csi = csi_timestamps[csi_timestamps == tsf]
    if len(matching_csi) > 0:
        print(f"Packet {packet.number} has CSI data")
```

**Discussion Thread:**

For detailed examples and community solutions, see: https://github.com/open-sdr/openwifi/discussions/344

Sources: [doc/app_notes/csi.md:132-137](), [doc/app_notes/iq.md:233-241]()

## Running CSI in Non-Monitor Modes

CSI capture works in all operational modes, not just monitor mode. This enables passive sensing during active network operation.

**AP Mode with CSI:**

```bash
./fosdem.sh              # Configure as AP
insmod side_ch.ko        # Enable CSI capture
./side_ch_ctl g          # Start capturing
```

**Client Mode with CSI:**

```bash
# Configure client mode (connect to AP)
./wgd.sh
iwconfig sdr0 essid "MyNetwork"
wpa_supplicant ...

# Enable CSI capture
insmod side_ch.ko
./side_ch_ctl g
```

**Ad-hoc Mode with CSI:**

```bash
./wgd.sh
iwconfig sdr0 mode ad-hoc
iwconfig sdr0 essid "adhoc-net"
insmod side_ch.ko
./side_ch_ctl g
```

The CSI capture runs independently of the MAC layer, extracting PHY information regardless of the operational mode.

Sources: [doc/app_notes/csi.md:129-131](), [doc/app_notes/iq.md:230-232]()

## Technical Implementation Details

The side channel driver (`side_ch.ko`) interfaces with the FPGA through DMA (Direct Memory Access) to efficiently transfer CSI data. The key components include:

| Component | Function |
|-----------|----------|
| `side_ch.ko` | Kernel module that extracts CSI/IQ data via DMA |
| `side_ch_ctl` | User space utility for controlling the kernel module |
| `SIDE_CH_REG_*` | Register definitions for configuring CSI capture |
| `get_side_info()` | Core function that retrieves CSI data from hardware |

The driver provides configuration registers to control:
- CSI vs. IQ capture mode
- Number of equalizer outputs
- Frame matching conditions
- RSSI and gain thresholds
- Pre-trigger length for IQ capture

Sources: [driver/side_ch/side_ch.c:347-431](), [driver/side_ch/side_ch.h:15-29]()

---

# Page: Data Visualization Tools

# Data Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_space/side_ch_ctl_src/iq_capture.py](user_space/side_ch_ctl_src/iq_capture.py)
- [user_space/side_ch_ctl_src/iq_capture_2ant.py](user_space/side_ch_ctl_src/iq_capture_2ant.py)
- [user_space/side_ch_ctl_src/side_info_display.py](user_space/side_ch_ctl_src/side_info_display.py)
- [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m](user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m)
- [user_space/side_ch_ctl_src/test_side_info_file_display.m](user_space/side_ch_ctl_src/test_side_info_file_display.m)

</details>



## Purpose and Scope

This document describes the user-space visualization and analysis tools that process data captured by the side channel infrastructure. These tools receive IQ samples, CSI measurements, and equalizer outputs from the `side_ch.ko` driver and provide both real-time visualization and offline analysis capabilities.

For information about configuring side channel capture modes and trigger conditions, see [IQ Sample Capture](#5.1) and [CSI Extraction and Analysis](#5.2). For control of the side channel driver, refer to [Configuration and Control](#4).

## Tool Architecture

The visualization ecosystem consists of two categories of tools: real-time Python scripts that receive UDP streams from the FPGA, and offline MATLAB scripts that perform detailed analysis on saved data files.

**Data Flow Architecture**

```mermaid
graph TB
    subgraph "FPGA Hardware"
        SideChHW["side_ch hardware<br/>IQ/CSI capture"]
    end
    
    subgraph "Kernel Space"
        SideChDrv["side_ch.ko driver<br/>DMA reception"]
    end
    
    subgraph "Network Layer"
        UDP["UDP Socket<br/>192.168.10.1:4000<br/>MAX 65507 bytes"]
    end
    
    subgraph "Real-Time Python Tools"
        IQCapture["iq_capture.py<br/>Single antenna IQ<br/>AGC/RSSI/signals"]
        IQCapture2Ant["iq_capture_2ant.py<br/>Dual antenna IQ<br/>MIMO/diversity"]
        SideInfo["side_info_display.py<br/>CSI/Freq offset<br/>Equalizer constellation"]
    end
    
    subgraph "Data Storage"
        IQFile["iq.txt<br/>Raw IQ samples"]
        IQ2AntFile["iq_2ant.txt<br/>Dual antenna IQ"]
        SideInfoFile["side_info.txt<br/>CSI/equalizer data"]
    end
    
    subgraph "Offline MATLAB Tools"
        ACKTiming["test_iq_file_ack_timing_display.m<br/>ACK gap analysis<br/>MAC timing validation"]
        SideInfoMAT["test_side_info_file_display.m<br/>CSI phase/amplitude<br/>Freq offset trends"]
    end
    
    SideChHW --> SideChDrv
    SideChDrv --> UDP
    
    UDP --> IQCapture
    UDP --> IQCapture2Ant
    UDP --> SideInfo
    
    IQCapture --> IQFile
    IQCapture2Ant --> IQ2AntFile
    SideInfo --> SideInfoFile
    
    IQFile --> ACKTiming
    SideInfoFile --> SideInfoMAT
    
    style UDP fill:#f9f9f9
    style IQCapture fill:#f9f9f9
    style SideInfo fill:#f9f9f9
```

Sources: [user_space/side_ch_ctl_src/iq_capture.py:1-138](), [user_space/side_ch_ctl_src/side_info_display.py:1-204](), [user_space/side_ch_ctl_src/iq_capture_2ant.py:1-109]()

## Real-Time Python Visualization Tools

### iq_capture.py - Single Antenna IQ Display

The `iq_capture.py` script provides real-time visualization of IQ samples from a single receive antenna, along with AGC gain, RSSI measurements, and FPGA internal signal states.

**Tool Capabilities**

| Feature | Description | Figure ID |
|---------|-------------|-----------|
| IQ Waveforms | Displays real and imaginary components | Figure 0 |
| Signal States | Shows `fcs_ok`, `demod`, `tx_rf`, `ch_idle` | Figure 0 overlay |
| AGC Tracking | Gain value and lock status | Figure 1 |
| RSSI Monitoring | Uncalibrated RSSI in half-dB units | Figure 2 |
| Data Logging | Saves all samples to `iq.txt` | File I/O |

**Invocation Syntax**

```bash
# Default: 8187 samples (maximum UDP payload)
python3 iq_capture.py

# Custom sample length
python3 iq_capture.py 4096
```

The script listens on UDP port 4000 and automatically parses the data format transmitted by `side_ch.ko`. The maximum IQ length is limited to 8187 samples due to UDP payload constraints: `(65507/8)-1 = 8187` [user_space/side_ch_ctl_src/iq_capture.py:94-103]().

**Data Parsing Implementation**

The `parse_iq()` function extracts multiple data streams from the 64-bit DMA symbols:

```mermaid
graph LR
    subgraph "DMA Symbol Format (64 bits)"
        TS["Timestamp<br/>64 bits<br/>(symbol 0)"]
        IQ_I["I sample<br/>16 bits"]
        IQ_Q["Q sample<br/>16 bits"]
        AGC["AGC info<br/>16 bits"]
        RSSI["RSSI + flags<br/>16 bits"]
    end
    
    subgraph "Extracted Fields"
        TSF["timestamp<br/>64-bit TSF"]
        IQSamp["iq_capture<br/>complex int16"]
        AGCGain["agc_gain<br/>7-bit value"]
        AGCLock["agc_gain lock<br/>bit 7"]
        RSSIVal["rssi_half_db<br/>11 bits [10:0]"]
        ChIdle["ch_idle<br/>bit 15"]
        Demod["demod<br/>bit 15"]
        TxRF["tx_rf<br/>bit 14"]
        FcsOK["fcs_ok<br/>bit 13"]
    end
    
    TS --> TSF
    IQ_I --> IQSamp
    IQ_Q --> IQSamp
    AGC --> AGCGain
    AGC --> AGCLock
    RSSI --> RSSIVal
    AGC --> ChIdle
    RSSI --> Demod
    RSSI --> TxRF
    RSSI --> FcsOK
```

Sources: [user_space/side_ch_ctl_src/iq_capture.py:58-81]()

The bitfield extraction is performed using numpy bitwise operations:
- `agc_gain`: Bits [7:0] from word 3, where bit 7 indicates lock status [user_space/side_ch_ctl_src/iq_capture.py:68]()
- `rssi_half_db`: Bits [10:0] from word 4 [user_space/side_ch_ctl_src/iq_capture.py:69]()
- `ch_idle`: Bit 15 from word 3 [user_space/side_ch_ctl_src/iq_capture.py:72]()
- `demod`: Bit 15 from word 4 [user_space/side_ch_ctl_src/iq_capture.py:73]()
- `tx_rf`: Bit 14 from word 4 [user_space/side_ch_ctl_src/iq_capture.py:74]()
- `fcs_ok`: Bit 13 from word 4 [user_space/side_ch_ctl_src/iq_capture.py:75]()

**Display Implementation**

The `display_iq()` function creates three matplotlib figures with real-time updates [user_space/side_ch_ctl_src/iq_capture.py:13-56]():

1. **IQ Capture Plot**: Blue line for I component, red line for Q component, with overlaid digital signals showing packet processing states
2. **AGC Gain Plot**: Gain value (0-127) and lock status (0 or 80) to indicate AGC convergence
3. **RSSI Plot**: Uncalibrated RSSI values ranging from 100-270 in half-dB units

Sources: [user_space/side_ch_ctl_src/iq_capture.py:13-56](), [user_space/side_ch_ctl_src/iq_capture.py:83-137]()

### side_info_display.py - CSI and Equalizer Visualization

The `side_info_display.py` script displays channel state information (CSI), frequency offset, and equalizer constellation points in real-time.

**Tool Capabilities**

| Feature | Description | Figure ID |
|---------|-------------|-----------|
| Frequency Offset | Rolling window of last 256 packets | Figure 0 |
| CSI Magnitude | Amplitude across 56 subcarriers | Figure 1 upper |
| CSI Phase | Unwrapped phase (normalized to midpoint) | Figure 1 lower |
| Equalizer Constellation | I/Q scatter plot of equalized symbols | Figure 2 |
| CSI Waterfall | Time evolution of CSI (optional) | Figure 3 |

**Invocation Syntax**

```bash
# CSI only (num_eq = 8 equalizer symbols per OFDM symbol)
python3 side_info_display.py

# Custom equalizer count
python3 side_info_display.py 16

# Enable waterfall display
python3 side_info_display.py 8 1
```

The `num_eq` parameter specifies how many OFDM symbols of equalizer output to capture per packet [user_space/side_ch_ctl_src/side_info_display.py:154-160]().

**CSI Data Format Constants**

The script defines packet structure constants aligned with the FPGA implementation [user_space/side_ch_ctl_src/side_info_display.py:148-152]():

```
MAX_NUM_DMA_SYMBOL = 8192
CSI_LEN = 56           # 52 subcarriers + 4 padding for 802.11a/g/n
EQUALIZER_LEN = 52     # Non-HT: 48 data + 4 pilots
HEADER_LEN = 2         # timestamp + freq_offset
```

**Parsing CSI and Equalizer Data**

The `parse_side_info()` function extracts CSI and equalizer data from UDP packets [user_space/side_ch_ctl_src/side_info_display.py:107-139]():

```mermaid
graph TB
    subgraph "UDP Packet Structure"
        Header["Header (2 symbols)<br/>- Timestamp (64-bit)<br/>- Freq offset (16-bit)"]
        CSI["CSI (56 symbols)<br/>52 subcarriers<br/>+ 4 padding"]
        Equalizer["Equalizer (num_eq * 52 symbols)<br/>Equalized constellation"]
    end
    
    subgraph "Processing Steps"
        Reshape["Reshape to<br/>[num_trans, num_int16_per_trans]"]
        ExtractTS["Extract timestamp<br/>4 uint16 → uint64"]
        ExtractFO["Extract freq_offset<br/>int16 → Hz<br/>(20e6 * val / 512) / (2*pi)"]
        ExtractCSI["Extract CSI<br/>Rearrange subcarriers<br/>FFT shift"]
        ExtractEQ["Extract equalizer<br/>Filter invalid (32767+32767j)"]
    end
    
    Header --> ExtractTS
    Header --> ExtractFO
    CSI --> ExtractCSI
    Equalizer --> ExtractEQ
    
    Reshape --> ExtractTS
    Reshape --> ExtractFO
    Reshape --> ExtractCSI
    Reshape --> ExtractEQ
```

Sources: [user_space/side_ch_ctl_src/side_info_display.py:107-139]()

The CSI subcarriers are reordered to place DC at the center: the upper half and lower half are swapped [user_space/side_ch_ctl_src/side_info_display.py:132-134](). Invalid equalizer symbols (marked as `32767+32767j`) are filtered out before display [user_space/side_ch_ctl_src/side_info_display.py:33]().

**Phase Unwrapping and Normalization**

The CSI phase display uses numpy's `unwrap()` function to remove 2π discontinuities, then normalizes all subcarriers relative to the midpoint phase [user_space/side_ch_ctl_src/side_info_display.py:63-68]():

```
unwrap_phase[:,ci] = np.unwrap(np.angle(csi_for_plot[:,ci]))
mid_phase[ci] = unwrap_phase[csi_for_plot.shape[0]//2-1,ci]
plot(unwrap_phase - mid_phase)
```

This normalization removes linear phase shifts caused by timing offsets, making it easier to visualize the channel's frequency-selective fading characteristics.

**Waterfall Display Mode**

When invoked with a third argument, the script maintains a 64-packet rolling window and displays CSI evolution over time using `imshow()` [user_space/side_ch_ctl_src/side_info_display.py:71-96](). The waterfall shows both amplitude and phase in separate subplots.

Sources: [user_space/side_ch_ctl_src/side_info_display.py:1-204]()

### iq_capture_2ant.py - Dual Antenna IQ Display

The `iq_capture_2ant.py` script captures IQ samples from both RX0 and RX1 antennas simultaneously, useful for MIMO and diversity experiments.

**Tool Capabilities**

- Displays IQ waveforms from both receive antennas in separate subplots
- Logs data to `iq_2ant.txt` for offline analysis
- Reports maximum IQ values per capture for clipping detection
- Supports up to 8187 samples per antenna

**Data Structure**

Each DMA symbol contains IQ data for both antennas [user_space/side_ch_ctl_src/iq_capture_2ant.py:32-50]():

```
Symbol 0: Timestamp (64 bits)
Symbol 1-N: 
  - Word 0: RX0 I (int16)
  - Word 1: RX0 Q (int16)
  - Word 2: RX1 I (int16)
  - Word 3: RX1 Q (int16)
```

The parsing function extracts both antenna streams and transposes them for plotting [user_space/side_ch_ctl_src/iq_capture_2ant.py:40-48]().

Sources: [user_space/side_ch_ctl_src/iq_capture_2ant.py:1-109]()

## Offline MATLAB Analysis Tools

### test_iq_file_ack_timing_display.m - ACK Timing Analysis

This MATLAB function analyzes saved IQ captures to measure precise MAC timing, particularly the SIFS (Short Interframe Space) between data packets and ACKs.

**Function Signature**

```matlab
timestamp = test_iq_file_ack_timing_display(iq_len, idx_ack_show)
```

Parameters:
- `iq_len`: Number of IQ samples per capture (default: 8187)
- `idx_ack_show`: Which capture index to display in detail (default: 1)

**ACK Detection Algorithm**

The script searches for ACK events by examining the `tx_control_state` field embedded in the IQ captures [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:76-95]():

```mermaid
graph TB
    subgraph "RX ACK Detection"
        SearchRX["Search around sample 4096<br/>for tx_control_state == 6<br/>(RECV_ACK)"]
        FallbackRX["If not found, search for<br/>state == 5<br/>(RECV_ACK_WAIT_SIG_VALID)"]
        ExtractRXGap["Extract IQ window<br/>iq_sp to iq_ep<br/>Call extract_gap_from_iq_of_two_pkts()"]
    end
    
    subgraph "TX ACK Detection"
        SearchTX["Search around sample 4096<br/>for tx_control_state == 2<br/>(SEND_DFL_ACK)"]
        FallbackTX["If not found, search for<br/>state == 3<br/>(SEND_BLK_ACK)"]
        ExtractTXGap["Extract IQ window<br/>Call extract_gap_from_iq_of_two_pkts()"]
    end
    
    SearchRX --> FallbackRX
    FallbackRX --> ExtractRXGap
    SearchTX --> FallbackTX
    FallbackTX --> ExtractTXGap
```

Sources: [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:76-119]()

**Gap Extraction Algorithm**

The `extract_gap_from_iq_of_two_pkts()` helper function measures the time gap between two packets by analyzing power variations [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:154-190]():

1. Calculate rolling power sum over 17-sample windows (approximately 1 μs at 20 MHz)
2. Compute power ratio between "before" and "after" windows
3. Find gap start where ratio exceeds 100 (strong signal → weak signal)
4. Find gap end where ratio drops below 1/100 (weak signal → strong signal)
5. Convert sample count to microseconds: `gap_us = (gap_ep - gap_sp) / 20`

**Visualization Outputs**

The function generates multiple figures:

| Figure | Content | Purpose |
|--------|---------|---------|
| Timestamp plot | TSF values vs packet index | Verify capture timing |
| RSSI plot | Uncalibrated RSSI | Signal strength trends |
| IQ + Control | IQ waveform with overlaid control states | Detailed timing visualization |
| AGC plots | Lock status and gain value | AGC behavior analysis |
| RX ACK GAP | Gap duration across all captures | SIFS compliance checking |
| TX ACK GAP | Gap duration for transmitted ACKs | Turnaround time validation |

The mean gap values are overlaid on the scatter plots to show average timing performance [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:146-149]().

Sources: [user_space/side_ch_ctl_src/test_iq_file_ack_timing_display.m:1-190]()

### test_side_info_file_display.m - CSI Analysis

This MATLAB function performs offline analysis of CSI and equalizer data saved by `side_info_display.py`.

**Function Signature**

```matlab
[timestamp, csi, freq_offset, equalizer_out] = test_side_info_file_display(num_eq, side_info_filename, idx_to_check)
```

Parameters:
- `num_eq`: Number of equalizer symbols per OFDM symbol (default: 8)
- `side_info_filename`: Input file path (default: `'side_info.txt'`)
- `idx_to_check`: Specific capture index to display (default: 1)

**Data Loading and Reshaping**

The function loads the text file and reshapes it to extract structured fields [user_space/side_ch_ctl_src/test_side_info_file_display.m:18-40]():

```
num_data_in_each_side_info = 2 + 56 + num_eq*52
```

Each side info capture contains:
- 2 DMA symbols for header (timestamp + freq_offset)
- 56 DMA symbols for CSI
- `num_eq * 52` DMA symbols for equalizer output

**CSI Subcarrier Reordering**

Similar to the Python script, the MATLAB function reorders CSI subcarriers to place DC at the center [user_space/side_ch_ctl_src/test_side_info_file_display.m:44]():

```matlab
csi = [csi(29:end,:); csi(1:28,:)];
```

This FFT shift operation moves subcarriers 29-56 to the beginning and subcarriers 1-28 to the end, creating a natural frequency ordering from -26 to +26.

**Visualization Outputs**

The function generates multiple plots:

1. **CSI Amplitude and Phase**: All captures overlaid to show variation
2. **Equalizer Constellation**: Scatter plot after removing invalid symbols (`32767+32767j`)
3. **Timestamp Plot**: TSF values across packets to verify capture sequence
4. **Frequency Offset**: Trend over time in Hz
5. **Single Capture Detail**: Focused view of one specific capture

Sources: [user_space/side_ch_ctl_src/test_side_info_file_display.m:1-61]()

## UDP Network Configuration

All real-time Python tools share a common network configuration that must match the side channel driver settings.

**Network Parameters**

```python
UDP_IP = "192.168.10.1"    # Local IP to listen
UDP_PORT = 4000            # Local port to listen
SO_RCVBUF = 464            # Minimum for low latency (CSI-only packets)
MAX_NUM_DMA_SYMBOL = 8192  # Maximum FPGA transfer size
```

Sources: [user_space/side_ch_ctl_src/iq_capture.py:83-91](), [user_space/side_ch_ctl_src/side_info_display.py:141-149]()

The receive buffer size is set to 464 bytes for low-latency operation when capturing only CSI data. This forces the kernel to deliver packets immediately rather than buffering them [user_space/side_ch_ctl_src/iq_capture.py:88]().

**Maximum Transfer Sizes**

The UDP payload limit constrains the maximum capture size:

| Data Type | Formula | Maximum |
|-----------|---------|---------|
| IQ Samples | `(65507 / 8) - 1` | 8187 samples |
| CSI + Equalizer | `(65507 / 8) - HEADER_LEN - CSI_LEN` | Variable |

For IQ captures, each sample requires 8 bytes (64-bit DMA symbol), and one symbol is reserved for the timestamp header [user_space/side_ch_ctl_src/iq_capture.py:101-103]().

## Common Usage Patterns

### Real-Time Monitoring Workflow

```mermaid
graph LR
    subgraph "Setup Phase"
        LoadDriver["Load side_ch.ko<br/>via wgd.sh"]
        Configure["Configure capture<br/>via side_ch_ctl"]
    end
    
    subgraph "Capture Phase"
        StartPython["Start Python tool<br/>python3 *.py"]
        TriggerCapture["Trigger capture<br/>Send/receive packets"]
        ViewRealtime["View real-time<br/>matplotlib display"]
    end
    
    subgraph "Analysis Phase"
        StopPython["Stop Python tool<br/>Ctrl+C"]
        LoadMATLAB["Load data file<br/>in MATLAB"]
        RunAnalysis["Run analysis<br/>function"]
    end
    
    LoadDriver --> Configure
    Configure --> StartPython
    StartPython --> TriggerCapture
    TriggerCapture --> ViewRealtime
    ViewRealtime --> StopPython
    StopPython --> LoadMATLAB
    LoadMATLAB --> RunAnalysis
```

**Example: ACK Timing Measurement**

1. Configure IQ capture with appropriate trigger (see [IQ Sample Capture](#5.1))
2. Start `iq_capture.py` with desired sample length
3. Generate traffic to trigger captures
4. Stop script after collecting sufficient samples
5. Run MATLAB analysis: `test_iq_file_ack_timing_display(8187, 1)`

**Example: CSI-Based Sensing**

1. Configure CSI capture with address/FC filtering (see [CSI Extraction and Analysis](#5.2))
2. Start `side_info_display.py 8 1` for waterfall mode
3. Observe CSI variations in real-time as environment changes
4. Analyze saved `side_info.txt` with MATLAB for detailed processing

### Data File Management

Each Python tool creates a text file in the current directory:

| Tool | Output File | Format | Overwrite Behavior |
|------|-------------|--------|-------------------|
| `iq_capture.py` | `iq.txt` | Raw uint16 values | Deleted on start [user_space/side_ch_ctl_src/iq_capture.py:108-110]() |
| `iq_capture_2ant.py` | `iq_2ant.txt` | Raw uint16 values | Deleted on start [user_space/side_ch_ctl_src/iq_capture_2ant.py:77-79]() |
| `side_info_display.py` | `side_info.txt` | Raw uint16 values | Deleted on start [user_space/side_ch_ctl_src/side_info_display.py:172-174]() |

The files contain raw numpy arrays saved with `np.savetxt()`, preserving the exact bit-level representation received from the FPGA. This allows precise offline analysis without any data conversion artifacts.

Sources: All user_space/side_ch_ctl_src/*.py files

---

# Page: Research Capabilities

# Research Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/app_notes/csi-fuzzer-implementation.png](doc/app_notes/csi-fuzzer-implementation.png)
- [doc/app_notes/csi-fuzzer-principle.png](doc/app_notes/csi-fuzzer-principle.png)
- [doc/app_notes/csi-fuzzer-system-before-vs-now.png](doc/app_notes/csi-fuzzer-system-before-vs-now.png)
- [doc/cite-openwifi-vtc-paper.md](doc/cite-openwifi-vtc-paper.md)
- [doc/publications.md](doc/publications.md)

</details>



## Purpose and Scope

This document describes the advanced research capabilities enabled by OpenWiFi's open-source architecture and direct hardware access. OpenWiFi serves as a research platform for wireless communications, allowing researchers to implement, test, and validate novel protocols and algorithms at the PHY and MAC layers. The platform has produced 60+ academic publications across multiple research domains since its inception.

For information about the side channel infrastructure used to capture IQ samples and CSI data, see [Side Channel Infrastructure](#5). For details on building and deploying the system, see [Building and Deployment](#3). For configuration tools used in research scenarios, see [Configuration and Control](#4).

## Research Domains

OpenWiFi's architecture enables research across four primary domains:

```mermaid
graph TB
    subgraph "OpenWiFi Research Platform"
        Core["OpenWiFi Core<br/>IEEE 802.11a/g/n<br/>FPGA + Linux Driver"]
    end
    
    subgraph "CSI & Security Research"
        CSIFuzz["CSI Fuzzer<br/>Authorized Sensing<br/>Covert Channels"]
        Privacy["Location Privacy<br/>AntiSense<br/>CSI Obfuscation"]
        PHYFuzz["PHY Layer Fuzzing<br/>OWFuzz"]
    end
    
    subgraph "TSN & Real-Time"
        TimeSync["Time Synchronization<br/>μs-level precision<br/>PTP over WiFi"]
        RTWiFi["RT-WiFi<br/>Deterministic latency<br/>Hard real-time"]
        CSR["Coordinated Spatial Reuse<br/>MAPC, TWT"]
    end
    
    subgraph "Advanced WiFi Features"
        MIMO["802.11n MIMO<br/>2x2, CSD, Diversity<br/>MCS 0-15"]
        OFDMA["802.11ax OFDMA<br/>Sub-20MHz<br/>Multi-user"]
        MLO["802.11be MLO<br/>Multi-Link Operation"]
    end
    
    subgraph "Network Convergence"
        FiveG["5G/6G Integration<br/>O-RAN<br/>Spectrum Sharing"]
        SDN["SDN Integration<br/>RF Info Extraction"]
    end
    
    Core --> CSIFuzz
    Core --> Privacy
    Core --> PHYFuzz
    Core --> TimeSync
    Core --> RTWiFi
    Core --> CSR
    Core --> MIMO
    Core --> OFDMA
    Core --> MLO
    Core --> FiveG
    Core --> SDN
    
    CSIFuzz -.produces.-> ResearchOutput["60+ Publications<br/>Multiple Theses<br/>Open-Source Tools"]
    TimeSync -.produces.-> ResearchOutput
    MIMO -.produces.-> ResearchOutput
    FiveG -.produces.-> ResearchOutput
```

**Sources:** [doc/publications.md:11-112]()

## CSI-Based Sensing and Security Research

### CSI Extraction Infrastructure

OpenWiFi provides comprehensive CSI (Channel State Information) extraction capabilities through the side channel infrastructure. The system captures 52 subcarrier channel responses for each received packet, enabling research in wireless sensing, security, and location tracking.

```mermaid
graph LR
    subgraph "RX Path"
        OFDMRx["openofdm_rx<br/>Viterbi Decoder"]
        Equalizer["Channel Equalizer<br/>52 subcarriers"]
    end
    
    subgraph "Side Channel Module"
        SideChHW["side_ch FPGA<br/>Registers 19-31"]
        CSIBuf["CSI Buffer<br/>52 x I/Q pairs"]
        PerfCtrs["Performance Counters<br/>Regs 26-31"]
    end
    
    subgraph "Kernel Driver"
        SideChKO["side_ch.ko<br/>Character Device"]
    end
    
    subgraph "User Space"
        SideChCtl["side_ch_ctl<br/>Configuration Utility"]
        IQCapture["iq_capture.py<br/>UDP listener :4000"]
        MATLAB["MATLAB Scripts<br/>CSI Processing"]
    end
    
    OFDMRx --> Equalizer
    Equalizer --> CSIBuf
    CSIBuf --> SideChHW
    PerfCtrs --> SideChHW
    SideChHW --> SideChKO
    SideChKO --> IQCapture
    SideChCtl --> SideChKO
    IQCapture --> MATLAB
```

**Sources:** [doc/publications.md:80-107](), System Architecture Diagram 1, Diagram 3

### CSI Fuzzer and Authorized Sensing

The CSI fuzzer implements a framework for controlled CSI manipulation and authorized sensing research. This enables investigation of both security vulnerabilities and privacy-preserving mechanisms.

**Key Publications:**
- "Openwifi CSI fuzzer for authorized sensing and covert channels" (ACM WiSec 2021)
- "OWFuzz: WiFi Protocol Fuzzing Tool Based on OpenWiFi" (Blackhat Asia 2021)

**Implementation Components:**

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| CSI Capture | Extract 52-subcarrier CSI | `side_ch` FPGA module, registers 19-25 |
| Conditional Capture | Address/FC filtering | `side_ch` register 19 configuration |
| Fuzzing Engine | Inject modified CSI | Driver-level packet manipulation |
| Performance Monitoring | Track sensing metrics | `side_ch` registers 26-31 |

```mermaid
graph TB
    subgraph "CSI Fuzzer Architecture"
        App["Research Application<br/>Sensing Algorithm"]
        Fuzzer["CSI Fuzzer Control"]
        
        subgraph "OpenWiFi Stack"
            Driver["sdr.ko<br/>Packet TX/RX"]
            SideCh["side_ch.ko<br/>CSI Extraction"]
        end
        
        subgraph "FPGA"
            XPU["XPU Module<br/>MAC Control"]
            TxPath["TX Path<br/>Packet Injection"]
            RxPath["RX Path<br/>CSI Capture"]
        end
        
        RF["AD9361 RF<br/>2.4/5 GHz"]
    end
    
    App --> Fuzzer
    Fuzzer --> Driver
    Fuzzer --> SideCh
    Driver --> XPU
    XPU --> TxPath
    XPU --> RxPath
    SideCh --> RxPath
    TxPath --> RF
    RF --> RxPath
    
    RxPath -.CSI data.-> SideCh
    SideCh -.UDP :4000.-> App
```

**Sources:** [doc/publications.md:83-92](), [doc/app_notes/csi-fuzzer-principle.png](), [doc/app_notes/csi-fuzzer-implementation.png]()

### Location Privacy and AntiSense

OpenWiFi has been used to develop CSI obfuscation mechanisms that prevent unauthorized location tracking while maintaining communication functionality.

**Key Research Areas:**
- Device-free localization and countermeasures
- CSI randomization for location privacy
- Standard-compliant obfuscation (AntiSense)
- Multi-point CSI localization attacks

**Example Implementation:** The AntiSense mechanism modifies CSI patterns at the PHY layer through controlled phase and amplitude adjustments in the FPGA's TX path, preventing passive location tracking without disrupting communication.

**Sources:** [doc/publications.md:82-106]()

## Time-Sensitive Networking and Real-Time WiFi

### High-Precision Time Synchronization

OpenWiFi implements microsecond-level time synchronization enabling deterministic wireless communication for industrial applications.

```mermaid
graph TB
    subgraph "Time Synchronization Architecture"
        PTP["PTP Master<br/>Ethernet/Fiber"]
        
        subgraph "OpenWiFi Node"
            TSN["TSN Stack<br/>gPTP"]
            Driver["sdr.ko Driver<br/>Timestamp Capture"]
            
            subgraph "FPGA Timing"
                XPU["XPU Module<br/>MAC Timing"]
                RxIntf["rx_intf<br/>RX Timestamp<br/>Reg 8"]
                TxIntf["tx_intf<br/>TX Timestamp"]
            end
        end
        
        Wireless["Wireless TSN Clients<br/>Synchronized Nodes"]
    end
    
    PTP --> TSN
    TSN --> Driver
    Driver --> XPU
    XPU --> RxIntf
    XPU --> TxIntf
    Driver -.sync packets.-> Wireless
    RxIntf -.μs timestamps.-> Driver
```

**Timing Precision:**
- Packet TX/RX timestamping: < 1 μs accuracy
- Clock synchronization: < 10 μs across network
- Jitter control: < 5 μs for hard real-time traffic

**Key Publications:**
- "Enabling TSN over IEEE 802.11: Low-overhead Time Synchronization for Wi-Fi Clients" (ICIT 2021)
- "Hardware Efficient Clock Synchronization across Wi-Fi and Ethernet Based Network Using PTP" (IEEE TII 2021)

**Sources:** [doc/publications.md:45-79](), System Architecture Diagram 3

### RT-WiFi: Real-Time Wireless

RT-WiFi extends OpenWiFi with deterministic latency guarantees for safety-critical applications including industrial control and robot coordination.

**Implementation Features:**

| Feature | Implementation | FPGA Component |
|---------|---------------|----------------|
| Guaranteed Latency | Hard deadline scheduling | `xpu` module timing control |
| TDMA Slots | Time-division access | `xpu` registers 0-7 (CW, DIFS) |
| Traffic Prioritization | Queue management | Driver TX queue mapping |
| Collision Avoidance | Enhanced CSMA/CA | `xpu` CCA threshold tuning |

**Configuration Example:**
- `set_lbt_th.sh` adjusts CCA threshold for deterministic channel access
- `cw_max_min_cfg.sh` configures contention window for priority traffic
- `nav_disable.sh` disables NAV for reduced latency in controlled environments

**Sources:** [doc/publications.md:54-78](), System Architecture Diagram 6

### Coordinated Spatial Reuse

OpenWiFi supports research in coordinated spatial reuse (CSR) mechanisms for WiFi 7, including Multi-AP Coordination (MAPC) and Target Wake Time (TWT).

**Key Capabilities:**
- Centralized AP coordination
- Dynamic BSS color assignment
- Restricted TWT for time-sensitive applications
- Multi-Armed Bandit scheduling algorithms

**Sources:** [doc/publications.md:37-78]()

## Advanced WiFi Feature Research

### MIMO Support (802.11n)

OpenWiFi implements 2×2 MIMO with cyclic shift diversity (CSD) and combining, supporting MCS 0-15.

```mermaid
graph LR
    subgraph "MIMO TX Path"
        MacData["mac80211<br/>TX Data"]
        SdrTx["sdr.ko<br/>openwifi_tx()"]
        
        subgraph "FPGA TX"
            TxIntf1["tx_intf<br/>Antenna 0"]
            TxIntf2["tx_intf<br/>Antenna 1"]
            CSD["Cyclic Shift<br/>Diversity"]
        end
        
        RF1["AD9361 TX0"]
        RF2["AD9361 TX1"]
    end
    
    subgraph "MIMO RX Path"
        RF3["AD9361 RX0"]
        RF4["AD9361 RX1"]
        
        subgraph "FPGA RX"
            RxIntf1["rx_intf<br/>Antenna 0"]
            RxIntf2["rx_intf<br/>Antenna 1"]
            Combine["Diversity<br/>Combining"]
        end
        
        SdrRx["sdr.ko<br/>openwifi_rx_interrupt()"]
        MacRx["mac80211<br/>RX Processing"]
    end
    
    MacData --> SdrTx
    SdrTx --> TxIntf1
    SdrTx --> TxIntf2
    TxIntf1 --> CSD
    TxIntf2 --> CSD
    CSD --> RF1
    CSD --> RF2
    
    RF3 --> RxIntf1
    RF4 --> RxIntf2
    RxIntf1 --> Combine
    RxIntf2 --> Combine
    Combine --> SdrRx
    SdrRx --> MacRx
```

**Key Publication:** "The initial 802.11n 2×2 MIMO and diversity (CSD/Combining) work" (UGent Master Thesis 2021)

**Sources:** [doc/publications.md:19](), System Architecture Diagram 1

### WiFi 6 OFDMA Research

OpenWiFi supports experimental WiFi 6 OFDMA features, including sub-20MHz operation and multi-user scheduling.

**Research Contributions:**
- Cross-technology interference detection and mitigation
- Fine-grained coordinated OFDMA with fiber backhaul
- Efficient interference avoidance using OFDMA
- Sub-20MHz Co-OFDMA implementation

**Implementation Notes:**
- OFDMA scheduling implemented in mac80211 layer
- Resource unit (RU) allocation via driver extensions
- Sub-carrier mapping in `openofdm_tx` FPGA module
- Multi-user PHY header generation in `tx_intf`

**Key Publications:**
- "Experimental Study Towards Efficient Interference Avoidance Using Wi-Fi 6 OFDMA on SDR" (IEEE INFOCOM 2024)
- "Fine-Grained Coordinated OFDMA With Fiber Backhaul Enabled by openwifi and White Rabbit" (ACM WiNTECH 2025)

**Sources:** [doc/publications.md:28-41](), System Architecture Diagram 1

### WiFi 6E and WiFi 7 Features

OpenWiFi serves as an experimental platform for next-generation WiFi standards:

- **Multi-Link Operation (MLO):** Framework for 802.11be MLO research
- **320 MHz Bandwidth:** Hardware support via AD9361 tuning
- **Enhanced MIMO:** Up to 4×4 MIMO on ZCU102 platforms
- **Preamble Puncturing:** Flexible spectrum utilization

**Sources:** [doc/publications.md:36-43]()

## Network Convergence Research

### 5G/6G and WiFi Integration

OpenWiFi enables research in converged wireless networks, particularly integration with O-RAN architecture and 5G systems.

**Research Areas:**
- Spectrum sharing between WiFi and cellular
- Private 5G networks with WiFi offload
- O-RAN xApp development using WiFi CSI
- Cross-technology resource allocation

**Example System:**
```mermaid
graph TB
    subgraph "O-RAN Integration"
        RIC["O-RAN RIC<br/>xApps"]
        Controller["ChARM Controller<br/>Dynamic Spectrum"]
    end
    
    subgraph "WiFi Network"
        AP1["OpenWiFi AP 1<br/>CSI Reports"]
        AP2["OpenWiFi AP 2<br/>CSI Reports"]
        STA["WiFi Clients"]
    end
    
    subgraph "5G Network"
        gNB["5G gNodeB<br/>Shared Spectrum"]
        UE["5G UE"]
    end
    
    RIC --> Controller
    Controller --> AP1
    Controller --> AP2
    Controller --> gNB
    
    AP1 --> STA
    AP2 --> STA
    gNB --> UE
    
    AP1 -.RF info.-> RIC
    AP2 -.RF info.-> RIC
```

**Key Publications:**
- "ChARM: NextG Spectrum Sharing Through Data-Driven Real-Time O-RAN Dynamic Control" (INFOCOM 2022)
- "Empowering the Convergence of Wi-Fi and 5G for Future Private 6G Networks" (EW 2023)

**Sources:** [doc/publications.md:108-112]()

### SDN Integration

OpenWiFi extracts RF information for SDN controllers, enabling programmable wireless network management.

**Capabilities:**
- Per-packet RSSI and MCS extraction via sysfs
- Real-time CSI streaming to SDN applications
- Dynamic rate control based on channel conditions
- OODA loop implementation for security

**Key Publication:** "A novel method for utilizing RF information from IEEE 802.11 frames in Software Defined Networks" (MethodsX 2021)

**Sources:** [doc/publications.md:20](), System Architecture Diagram 6

## Low-Level Analysis and Debugging

### IQ Sample Capture

OpenWiFi captures raw IQ samples for deep signal analysis and PHY-layer validation.

**Capture Modes:**

| Mode | Samples | Antennas | Use Case |
|------|---------|----------|----------|
| Single | Up to 8187 | 1 (RX0 or RX1) | TX loopback analysis |
| Dual | Up to 8187 | 2 (RX0 and RX1) | MIMO debugging |
| Triggered | Variable | 1 or 2 | Collision detection |

**Analysis Capabilities:**
- ACK timing measurement (μs precision)
- Frequency offset estimation
- Phase noise characterization
- Collision detection via concurrent RX

**Tools:**
- `side_ch_ctl`: Configure capture parameters (register 19)
- `iq_capture.py`: Real-time IQ visualization
- `side_info_display.py`: Multi-parameter display
- MATLAB scripts: Offline signal processing

**Sources:** [doc/publications.md:1-112](), System Architecture Diagrams 3 and 6

### ACK Timing Analysis

OpenWiFi enables precise ACK timing measurements for MAC protocol validation and performance optimization.

**Measurement Process:**
1. Configure IQ capture trigger for ACK frames
2. Capture TX packet and ACK response samples
3. Analyze timing offset in captured IQ data
4. Validate SIFS, slot time, and backoff behavior

**Validation Results:**
- SIFS accuracy: < 1 μs deviation from standard
- ACK processing delay: Measured vs. specified
- Contention window verification: Statistical analysis

**Sources:** [doc/publications.md:23-43]()

## Development Tools and Acceleration

### FPGA High-Level Synthesis

OpenWiFi development has been accelerated using HLS (High-Level Synthesis) for FPGA components.

**HLS Implementations:**
- Viterbi decoder optimization (2022 KU Leuven thesis)
- OFDM modulation/demodulation
- Channel estimation blocks
- Packet detection algorithms

**Key Publication:** "Accelerating FPGA-Based Wi-Fi Transceiver Design and Prototyping by High-Level Synthesis" (FCCM 2023)

**Sources:** [doc/publications.md:22-24]()

### LLM-Assisted Development

OpenWiFi has explored using Large Language Models for SDR development tasks.

**Applications:**
- FPGA code generation and optimization
- Driver debugging assistance
- Documentation generation
- Protocol implementation

**Key Publication:** "The Power of Large Language Models for Wireless Communication System Development: A Case Study on FPGA Platforms" (arXiv 2023)

**Sources:** [doc/publications.md:27-32]()

## Academic Output and Citations

### Citation Information

OpenWiFi should be cited using the VTC2020 paper:

```bibtex
@inproceedings{jiao2020openwifi,
  title={openwifi: a free and open-source IEEE802. 11 SDR implementation on SoC},
  author={Jiao, Xianjun and Liu, Wei and Mehari, Michael and Aslam, Muhammad and Moerman, Ingrid},
  booktitle={2020 IEEE 91st Vehicular Technology Conference (VTC2020-Spring)},
  pages={1--2},
  year={2020},
  organization={IEEE}
}
```

**Sources:** [doc/cite-openwifi-vtc-paper.md:1-11]()

### Publication Statistics

As of 2025, OpenWiFi has enabled:

- **60+ peer-reviewed publications** across IEEE, ACM, Elsevier venues
- **10+ master's theses** from universities including UGent, KU Leuven, Aalto
- **Multiple conference best papers** (ACM WiNTECH 2025)
- **Industry recognition** (Blackhat Asia 2021)
- **Standards contributions** (IEEE 802.11 Working Group presentations)

**Research Categories:**

| Category | Publications | Key Venues |
|----------|--------------|------------|
| Feature & System | 20+ | VTC, INFOCOM, WCNC |
| TSN & Real-Time | 25+ | ICIT, WFCS, IEEE TII |
| CSI & Security | 15+ | WiSec, Sensors, WCNC |
| 5G/6G Convergence | 5+ | INFOCOM, EuCNC |

**Sources:** [doc/publications.md:1-112]()

### Research Community

OpenWiFi originated from the ORCA project (EU Horizon 2020, agreement 732174) and continues to support academic research through:

- Open-source code releases on GitHub
- Regular updates incorporating research contributions
- Integration with ns-3 simulator for validation
- Community support for researchers

**Contributing Institutions:**
- Ghent University (Belgium)
- KU Leuven (Belgium)
- University of Brescia (Italy)
- Northeastern University (USA)
- Aalto University (Finland)
- Multiple Chinese universities

**Sources:** [doc/publications.md:113](), [CONTRIBUTING.md:1-10]()

## Research Platform Configuration

### Enabling Research Features

Research capabilities are enabled through specific configuration:

**CSI Capture:**
```bash
# Configure CSI extraction
side_ch_ctl dev side_ch set reg19 0x00000001  # Enable CSI capture
side_ch_ctl dev side_ch set reg19 0x00010001  # Enable with address filter
```

**RT-WiFi Configuration:**
```bash
# Configure for deterministic latency
./set_lbt_th.sh 200                           # CCA threshold for channel access
./cw_max_min_cfg.sh 0 3 4                     # Contention window AC_VO: CWmin=3, CWmax=7
./nav_disable.sh                              # Disable NAV for controlled environment
```

**MIMO Setup:**
```bash
# Enable 2x2 MIMO mode
sdrctl dev sdr0 set reg drv_rx 18 0x3         # Enable both RX antennas
sdrctl dev sdr0 set reg drv_tx 18 0x3         # Enable both TX antennas
```

**Sources:** System Architecture Diagrams 3 and 6, [doc/publications.md:1-112]()

### Performance Monitoring

Research experiments can monitor real-time performance via sysfs:

```bash
# View TX/RX statistics
cat /sys/devices/platform/*/sdr/pkt_intf/tx_pkt_count
cat /sys/devices/platform/*/sdr/pkt_intf/rx_pkt_count

# View side channel performance counters (via side_ch_ctl)
side_ch_ctl dev side_ch get reg26    # Counter 0
side_ch_ctl dev side_ch get reg27    # Counter 1
```

**Available Metrics:**
- Packet counts (TX/RX successful/failed)
- MCS distribution
- RSSI per packet
- FCS error rate
- CSI capture statistics
- IQ sample buffer status

**Sources:** System Architecture Diagrams 3 and 6

---

# Page: CSI Fuzzer and Security Research

# CSI Fuzzer and Security Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/app_notes/csi-fuzzer-implementation.png](doc/app_notes/csi-fuzzer-implementation.png)
- [doc/app_notes/csi-fuzzer-principle.png](doc/app_notes/csi-fuzzer-principle.png)
- [doc/app_notes/csi-fuzzer-system-before-vs-now.png](doc/app_notes/csi-fuzzer-system-before-vs-now.png)
- [doc/cite-openwifi-vtc-paper.md](doc/cite-openwifi-vtc-paper.md)
- [doc/publications.md](doc/publications.md)

</details>



## Purpose and Scope

This page documents the Channel State Information (CSI) fuzzing and security research capabilities of OpenWiFi. The CSI fuzzer enables authorized sensing, covert channel communication, PHY layer protocol fuzzing, and privacy protection mechanisms. These features support academic research in wireless security, sensing applications, and privacy-preserving techniques.

For information about basic CSI capture mechanics and visualization tools, see [CSI Extraction and Analysis](#5.2). For IQ sample capture capabilities, see [IQ Sample Capture](#5.1).

Sources: [doc/publications.md:80-106]()

## CSI Extraction Fundamentals

Channel State Information (CSI) represents the channel properties of a wireless communication link. In OFDM systems like 802.11, CSI consists of complex channel coefficients for each subcarrier, capturing amplitude and phase information that reflects multipath propagation effects.

OpenWiFi extracts CSI during normal packet reception using the side channel infrastructure. The CSI data includes:

- **52 subcarrier coefficients** for 802.11a/g/n 20 MHz channels
- **Complex values** (real and imaginary components) per subcarrier
- **Equalizer outputs** from the OFDM demodulation process
- **Timestamp and RSSI metadata** for each captured frame

The CSI extraction occurs in the FPGA's OpenOFDM RX module during channel equalization. The `side_ch.ko` driver module provides access to this data through DMA transfers and UDP streaming to user-space analysis tools.

Sources: [doc/publications.md:80-106]()

## CSI Fuzzer Architecture

The CSI fuzzer modifies the physical layer behavior to enable controlled manipulation of transmitted signals and captured CSI data. This allows researchers to explore authorized sensing, covert communication, and security vulnerabilities.

```mermaid
graph TB
    subgraph "User Space Applications"
        Fuzzer["CSI Fuzzer Control<br/>Python/C++ tools"]
        Analysis["Analysis Scripts<br/>iq_capture.py<br/>side_info_display.py"]
        Research["Research Applications<br/>- Authorized sensing<br/>- Covert channels<br/>- PHY fuzzing"]
    end
    
    subgraph "Kernel Drivers"
        SdrDriver["sdr.ko<br/>Main WiFi driver"]
        SideChDriver["side_ch.ko<br/>Side channel driver"]
        TxIntfDriver["tx_intf.ko<br/>TX interface driver"]
    end
    
    subgraph "FPGA Hardware"
        XPU["XPU Module<br/>MAC controller"]
        TxIntf["TX Interface<br/>PHY header generation<br/>Parameter control"]
        RxIntf["RX Interface<br/>CSI capture<br/>Timestamp"]
        OFDMTx["OpenOFDM TX<br/>Modulation<br/>Scrambler seed control"]
        OFDMRx["OpenOFDM RX<br/>Demodulation<br/>Channel estimation<br/>Equalizer"]
        SideCh["Side Channel Module<br/>CSI extraction<br/>IQ capture<br/>Configurable triggers"]
    end
    
    subgraph "Configuration Points"
        TxParams["TX Parameters<br/>- Power level<br/>- Rate/MCS<br/>- Scrambler seed<br/>- Preamble type"]
        RxParams["RX Parameters<br/>- AGC settings<br/>- Filter config<br/>- Capture triggers"]
        CSIParams["CSI Capture<br/>- Subcarrier selection<br/>- Address filtering<br/>- Frame type matching"]
    end
    
    Fuzzer --> SdrDriver
    Fuzzer --> SideChDriver
    Analysis --> SideChDriver
    Research --> Fuzzer
    
    SdrDriver --> TxIntfDriver
    SdrDriver --> XPU
    SideChDriver --> SideCh
    
    TxIntfDriver --> TxIntf
    TxIntf --> OFDMTx
    OFDMTx --> TxParams
    
    RxIntf --> OFDMRx
    OFDMRx --> SideCh
    RxIntf --> RxParams
    SideCh --> CSIParams
    
    SideCh -.CSI/IQ data.-> SideChDriver
    
    style Fuzzer fill:#f9f9f9
    style SideCh fill:#f9f9f9
    style CSIParams fill:#f9f9f9
```

**CSI Fuzzer System Architecture**: Control flow from user-space fuzzer applications through kernel drivers to FPGA hardware modules, showing configuration points for TX/RX parameter manipulation and CSI capture.

The CSI fuzzer operates by:

1. **Controlled TX manipulation** - Modifying scrambler seeds, power levels, rates, and preamble formats through `sdr.ko` register access
2. **Selective CSI capture** - Configuring the side channel module to capture CSI based on address, frame type, or custom trigger conditions
3. **Real-time feedback** - Streaming captured CSI via UDP for immediate analysis and adaptive fuzzing strategies
4. **PHY parameter variation** - Systematically exploring the PHY parameter space to identify security vulnerabilities or enable sensing applications

Sources: [doc/publications.md:83-88]()

## Authorized Sensing Applications

Authorized sensing uses CSI manipulation and capture for legitimate monitoring applications with user consent. OpenWiFi's CSI fuzzer enables several sensing modalities:

### Vital Sign Detection

Breathing rate and heart rate can be detected from CSI variations caused by chest movement. The approach involves:

- **Continuous CSI capture** from known transmitter-receiver pairs
- **Phase analysis** across subcarriers to detect periodic motion
- **Signal processing** to extract respiratory and cardiac frequencies (0.1-2 Hz range)

OpenWiFi has been used in monostatic (self-interference cancellation) and multi-target sensing configurations, achieving breathing rate detection with sub-breath accuracy.

### Device-Free Localization

CSI fingerprinting enables location estimation without requiring target devices to transmit:

- **CSI database construction** by collecting CSI at known positions
- **Multi-link CSI** from multiple TX-RX pairs for improved accuracy
- **Machine learning classifiers** trained on CSI amplitude/phase patterns

The system can distinguish locations within the same room, though privacy concerns necessitate obfuscation mechanisms (see AntiSense below).

### Movement and Activity Recognition

CSI sensitivity to environmental changes enables detection of:

- **Human presence and movement** through multipath variations
- **Activity classification** (walking, sitting, gesturing) using temporal CSI patterns
- **Multi-person scenarios** by analyzing CSI correlation across subcarriers

Sources: [doc/publications.md:98-99](), [doc/publications.md:102](), [doc/publications.md:105]()

## Covert Channel Communication

The CSI fuzzer enables covert channel research by embedding information in PHY layer parameters that do not violate 802.11 protocol specifications but create detectable CSI variations.

### CSI-Based Covert Channels

Information can be transmitted covertly by modulating:

- **Scrambler seed selection** - Different seeds produce different but valid OFDM symbols with distinct CSI signatures
- **Power distribution across subcarriers** - Subtle power adjustments detectable in CSI but compliant with spectral masks
- **Preamble/pilot variations** - Exploiting permitted variations in training sequences

A colluding receiver extracts the covert message from CSI rather than demodulated data. This approach:

- **Evades conventional monitoring** - Protocol analyzers see valid 802.11 frames
- **Provides plausible deniability** - PHY variations appear as normal channel effects
- **Requires authorized receiver** - Only devices extracting CSI can detect the covert channel

### Practical Implementation

The OpenWiFi CSI fuzzer implements covert channels by:

1. **TX-side encoding** - Mapping covert bits to scrambler seed or other PHY parameter choices
2. **Frame transmission** - Normal 802.11 frame transmission with manipulated PHY parameters
3. **RX-side CSI capture** - Colluding receiver captures CSI using side channel infrastructure
4. **Decoding** - Pattern recognition or correlation-based detection extracts covert bits

Demonstrated covert channel capacities reach several hundred bits per second in controlled environments, sufficient for low-rate signaling applications.

Sources: [doc/publications.md:83](), [doc/publications.md:95]()

## PHY Layer Fuzzing and OWFuzz

### OWFuzz Framework

OWFuzz is a WiFi protocol fuzzing tool built on OpenWiFi, enabling systematic exploration of PHY layer implementations for security vulnerabilities. Unlike traditional WiFi fuzzers that operate at higher protocol layers, OWFuzz manipulates the physical layer directly.

```mermaid
graph TB
    subgraph "Fuzzing Control"
        FuzzEngine["Fuzzing Engine<br/>- Mutation strategies<br/>- Coverage tracking<br/>- Crash detection"]
        TestCases["Test Case Generator<br/>- PHY parameter space<br/>- Invalid configurations<br/>- Edge cases"]
        Monitor["Monitor<br/>- Target device response<br/>- Error conditions<br/>- State tracking"]
    end
    
    subgraph "OpenWiFi TX Chain"
        PHYConfig["PHY Configuration<br/>sdrctl commands"]
        TXDriver["tx_intf.ko driver<br/>Register manipulation"]
        OFDMTxMod["OpenOFDM TX<br/>Waveform generation"]
    end
    
    subgraph "Target Device"
        TargetRX["Target RX Chain<br/>Commercial WiFi device"]
        TargetMAC["Target MAC<br/>Frame processing"]
        Vulnerability["Vulnerability<br/>- Crash<br/>- Hang<br/>- Memory corruption<br/>- Undefined behavior"]
    end
    
    subgraph "Feedback Loop"
        Response["Response Capture<br/>- ACKs/responses<br/>- CSI anomalies<br/>- Timing deviations"]
        Coverage["Coverage Analysis<br/>- Code paths explored<br/>- State transitions"]
    end
    
    FuzzEngine --> TestCases
    TestCases --> PHYConfig
    PHYConfig --> TXDriver
    TXDriver --> OFDMTxMod
    
    OFDMTxMod -.Fuzzed frames.-> TargetRX
    TargetRX --> TargetMAC
    TargetMAC --> Vulnerability
    
    TargetMAC -.Response/crash.-> Response
    Response --> Monitor
    Monitor --> Coverage
    Coverage --> FuzzEngine
    
    style Vulnerability fill:#f9f9f9
    style FuzzEngine fill:#f9f9f9
```

**OWFuzz PHY Layer Fuzzing Architecture**: Systematic mutation of PHY parameters and monitoring of target device responses to discover security vulnerabilities.

### Fuzzing Capabilities

OWFuzz enables mutation of:

- **OFDM symbol parameters** - Subcarrier modulation, pilot patterns, guard intervals
- **Preamble and header fields** - SIGNAL field bits, service field, CRC values
- **Timing parameters** - Symbol duration, inter-frame spacing, slot timing
- **Invalid configurations** - Reserved MCS values, illegal rate combinations, malformed headers

### Research Outcomes

Security research using OpenWiFi's PHY fuzzing capabilities has identified:

- **Frame injection correctness issues** - Subtle timing and parameter errors in commercial devices
- **Parser vulnerabilities** - Edge cases in PHY header processing causing crashes or hangs
- **Side-channel leakage** - Unintended CSI variations revealing internal device state

Multiple master's theses (2021-2022) at UGent explored PHY fuzzing, documenting vulnerabilities in commercial 802.11 implementations and developing improved fuzzing methodologies.

Sources: [doc/publications.md:84-88](), [doc/publications.md:92]()

## Location Privacy and AntiSense

### Privacy Threats from CSI

Device-free WiFi sensing poses significant privacy risks:

- **Location tracking** - CSI fingerprinting reveals occupant positions without their knowledge or consent
- **Activity monitoring** - Movement patterns and activities detectable through multipath analysis
- **Multi-point localization** - Multiple access points enable triangulation with room-level accuracy
- **Persistent surveillance** - Continuous CSI collection enables long-term tracking

These threats exist even when users do not actively transmit, as they affect ambient WiFi signals from infrastructure devices.

### AntiSense: CSI Obfuscation

AntiSense is a standard-compliant mechanism for obfuscating CSI to prevent unauthorized sensing, implemented using OpenWiFi's PHY control capabilities.

#### Operating Principle

AntiSense randomizes the wireless channel characteristics perceived by potential eavesdroppers while maintaining communication integrity for authorized receivers:

```mermaid
graph LR
    subgraph "Normal Operation"
        NormalTX["Transmitter<br/>Fixed PHY params"]
        NormalChannel["Wireless Channel<br/>Stable CSI"]
        NormalRX["Receiver<br/>Predictable CSI"]
        Eavesdropper1["Eavesdropper<br/>Stable CSI fingerprints"]
    end
    
    subgraph "AntiSense Operation"
        AntiSenseTX["Transmitter<br/>Randomized PHY params<br/>- Variable scrambler<br/>- Power variations<br/>- Antenna switching"]
        AntiSenseChannel["Wireless Channel<br/>Randomized CSI"]
        AntiSenseRX["Authorized Receiver<br/>Demodulates correctly"]
        Eavesdropper2["Eavesdropper<br/>Unstable CSI<br/>Fingerprint failure"]
    end
    
    NormalTX --> NormalChannel
    NormalChannel --> NormalRX
    NormalChannel -.CSI leakage.-> Eavesdropper1
    
    AntiSenseTX --> AntiSenseChannel
    AntiSenseChannel --> AntiSenseRX
    AntiSenseChannel -.Obfuscated CSI.-> Eavesdropper2
    
    style Eavesdropper1 fill:#f9f9f9
    style Eavesdropper2 fill:#f9f9f9
    style AntiSenseTX fill:#f9f9f9
```

**AntiSense Privacy Protection**: Comparison of normal operation (stable CSI enables tracking) versus AntiSense operation (randomized PHY parameters obfuscate CSI while maintaining communication).

#### Implementation Mechanisms

AntiSense leverages OpenWiFi's PHY control to randomize:

1. **Scrambler seed variation** - Each frame uses a different seed, changing the transmitted waveform while maintaining correct demodulation
2. **Transmit power modulation** - Frame-to-frame power variations within regulatory limits alter signal strength patterns
3. **Antenna diversity** - Alternating between TX antennas changes multipath characteristics
4. **Rate adaptation** - Varying MCS selection modifies subcarrier modulation and CSI appearance

These variations make CSI fingerprinting unreliable for location tracking while preserving:
- **Protocol compliance** - All modifications use permitted 802.11 PHY options
- **Communication reliability** - Receivers demodulate frames correctly regardless of parameter choices
- **Throughput** - Performance impact minimized through careful parameter selection

#### Effectiveness

Research demonstrates AntiSense effectiveness against:

- **Single-point localization** - CSI randomization prevents stable fingerprint collection
- **Multi-point localization** - Coordinated randomization across multiple APs defeats triangulation
- **Temporal tracking** - Continuous randomization prevents pattern recognition over time

However, sophisticated attackers may attempt to defeat CSI obfuscation through advanced signal processing or machine learning techniques, requiring ongoing research into stronger obfuscation methods.

Sources: [doc/publications.md:82](), [doc/publications.md:89-91](), [doc/publications.md:97](), [doc/publications.md:103](), [doc/publications.md:104](), [doc/publications.md:106]()

## Implementation and Configuration

### Code Components

The CSI fuzzer functionality spans multiple layers:

| Component | Location | Function |
|-----------|----------|----------|
| Main WiFi driver | `sdr.ko` | TX/RX parameter control via register access |
| Side channel driver | `side_ch.ko` | CSI capture and streaming infrastructure |
| TX interface driver | `tx_intf.ko` | PHY header generation, scrambler seed control |
| FPGA side channel | Hardware IP | CSI extraction from equalizer outputs |
| Control utility | `sdrctl` | User-space register manipulation |
| Python tools | `iq_capture.py`, `side_info_display.py` | CSI capture and analysis |

Sources: [doc/publications.md:80-106]()

### Fuzzing Configuration

Researchers configure CSI fuzzing through multiple interfaces:

**Register-level control** via `sdrctl`:
- `sdrctl dev sdr0 set reg drv_tx <address> <value>` - TX parameter manipulation
- `sdrctl dev sdr0 set reg drv_rx <address> <value>` - RX parameter configuration
- `sdrctl dev sdr0 set reg xpu <address> <value>` - MAC timing control

**Side channel configuration** via `side_ch_ctl`:
- Trigger condition setup (address matching, frame type filtering)
- Capture length and buffer configuration
- UDP streaming destination

**Python scripting**:
- Automated fuzzing campaigns with parameter sweeps
- Real-time CSI analysis and feedback
- Statistical analysis of captured data

### Example Research Workflow

A typical CSI fuzzing experiment follows this workflow:

1. **Configure capture** - Set up side channel triggers for target frame types
2. **Parameter sweep** - Systematically vary scrambler seeds, rates, or power levels
3. **Transmit frames** - Send test frames with modified PHY parameters
4. **Capture CSI** - Record CSI from colluding receiver or target device responses
5. **Analyze results** - Process CSI data to detect covert channel capacity, sensing accuracy, or vulnerabilities
6. **Iterate** - Refine parameter choices based on findings

Sources: [doc/publications.md:83-88]()

## Academic Publications

The OpenWiFi CSI fuzzer has enabled significant academic research:

### Key Publications

**CSI Fuzzer and Covert Channels**:
- *Openwifi CSI fuzzer for authorized sensing and covert channels* (ACM WiSec 2021) - Primary CSI fuzzer paper
- *Practical Covert Wireless Unidirectional Communication in IEEE 802.11 Environment* (IEEE IoT Journal 2023) - Covert channel implementation

**PHY Layer Security**:
- *OWFuzz: WiFi Protocol Fuzzing Tool Based on OpenWiFi* (Blackhat Asia 2021) - PHY fuzzing framework
- *Testing and Improving the Correctness of Wi-Fi Frame Injection* (ACM WiSec 2023) - Frame injection security

**Location Privacy**:
- *IEEE 802.11 CSI randomization to preserve location privacy* (Elsevier Computer Networks 2021) - Privacy threat analysis
- *AntiSense: Standard-compliant CSI obfuscation against unauthorized Wi-Fi sensing* (Elsevier Computer Communications 2022) - Privacy protection mechanism
- *Wi-Fi Localization Obfuscation: An implementation in openwifi* (Elsevier Computer Communications 2023) - Obfuscation implementation

**Sensing Applications**:
- *Monostatic Multi-Target Wi-Fi-Based Breathing Rate Sensing Using Openwifi* (IEEE WCNC 2024) - Vital sign sensing
- *Single-Input-Multiple-Output Wi-Fi Radar for Vital Signal Sensing and Device Tracking* (IEEE JC&S 2025) - SIMO radar sensing
- *Defeating CSI obfuscation mechanisms* (Computer Networks 2025) - Adversarial sensing research

### Master's Theses

Several master's theses explored CSI fuzzing and security:
- *IEEE 802.11 Physical Layer Fuzzing Using OpenWifi* (Steven Heijse, UGent 2021)
- *Developing IEEE 802.11 PHY fuzzing capabilities* (Jasper Devreker, UGent 2022)
- *Cybersecurity: Breaking IEEE 802.11 Devices at the Physical Layer* (Thomas Schuddinck, UGent 2022)
- *The design of a CSI sensing authorisation mechanism* (Seppe Dejonckheere, UGent 2022)

Sources: [doc/publications.md:80-106]()

## Research Guidelines

### Ethical Considerations

CSI fuzzing and security research using OpenWiFi must follow responsible disclosure practices:

- **Authorized testing only** - Obtain explicit permission before fuzzing production devices
- **Controlled environments** - Conduct research in isolated testbeds to avoid interfering with operational networks
- **Privacy protection** - Implement AntiSense or equivalent measures when deploying sensing systems
- **Vulnerability disclosure** - Report discovered vulnerabilities to vendors through coordinated disclosure processes

### Contributing Research

Researchers using OpenWiFi's CSI fuzzer capabilities are encouraged to:

1. **Cite OpenWiFi** - Reference the VTC2020 paper and relevant security papers (see [doc/cite-openwifi-vtc-paper.md]())
2. **Share findings** - Contribute tools, scripts, and results back to the community
3. **Document vulnerabilities** - Help improve WiFi security through responsible disclosure
4. **Collaborate** - Engage with the OpenWiFi research community through GitHub and publications

### Sign the CLA

Contributors must sign the Contributor License Agreement before submitting code or documentation improvements (see [CONTRIBUTING.md]()).

Sources: [doc/publications.md:1-11](), [CONTRIBUTING.md:1-10]()

---

# Page: TSN and Real-Time WiFi

# TSN and Real-Time WiFi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/app_notes/csi-fuzzer-implementation.png](doc/app_notes/csi-fuzzer-implementation.png)
- [doc/app_notes/csi-fuzzer-principle.png](doc/app_notes/csi-fuzzer-principle.png)
- [doc/app_notes/csi-fuzzer-system-before-vs-now.png](doc/app_notes/csi-fuzzer-system-before-vs-now.png)
- [doc/cite-openwifi-vtc-paper.md](doc/cite-openwifi-vtc-paper.md)
- [doc/publications.md](doc/publications.md)

</details>



## Purpose and Scope

This page documents OpenWiFi's Time-Sensitive Networking (TSN) and Real-Time WiFi capabilities, which enable deterministic, low-latency wireless communication with microsecond-level time synchronization. These features support industrial applications requiring hard real-time guarantees, including factory automation, robot control, and safety-critical systems.

OpenWiFi's open architecture provides direct access to MAC timing parameters and hardware timestamps, making it a research platform for developing and validating wireless TSN protocols. For standard WiFi 6 features like OFDMA, see [Advanced WiFi Features](#6.3). For low-level signal analysis capabilities, see [IQ Sample Capture](#5.1).

## Key Capabilities

OpenWiFi enables TSN and real-time communication through:

| Capability | Description | Accuracy/Performance |
|------------|-------------|---------------------|
| **Time Synchronization** | PTP-based clock synchronization over WiFi | Microsecond-level precision |
| **Timestamp Capture** | Hardware timestamping of TX/RX events | Sub-microsecond resolution |
| **Deterministic MAC** | Predictable channel access timing | Configurable CSMA/CA parameters |
| **Coordinated Spatial Reuse** | Centralized interference management | Improved channel utilization |
| **Beacon-Based Association** | Low-overhead TSN node joining | Minimal traffic disruption |
| **Traffic Scheduling** | Priority-based packet scheduling | Support for TWT and restricted access |

**Sources:** [doc/publications.md:45-78]()

## System Architecture for Time-Sensitive Operation

```mermaid
graph TB
    subgraph "Application Layer"
        RobotControl["Robot Control<br/>Safety-Critical Apps"]
        TSNClient["TSN Client<br/>gPTP / PTP"]
        IndustrialIO["Industrial I/O<br/>Deterministic Sensing"]
    end
    
    subgraph "Linux Kernel Space"
        Mac80211TSN["mac80211<br/>Priority Queues<br/>TSN Extensions"]
        SdrDriver["sdr.ko<br/>Timestamp Management<br/>Precise TX Scheduling"]
        PTClock["PTP Clock<br/>Hardware Sync"]
    end
    
    subgraph "FPGA Hardware - Time-Critical Path"
        XPU["XPU MAC Controller<br/>CSMA/CA Timing<br/>Beacon Generation<br/>NAV Management"]
        TxIntf["TX Interface<br/>TX Timestamp Capture<br/>Precise Packet Launch<br/>Queue Management"]
        RxIntf["RX Interface<br/>RX Timestamp Capture<br/>RSSI Measurement<br/>Packet Filtering"]
        TimingRegs["Timing Registers<br/>DIFS, SIFS, CW<br/>Slot Time, ACK Timeout"]
    end
    
    subgraph "Coordination & Control"
        CentralController["Central TSN Controller<br/>Network Coordinator<br/>Spatial Reuse Manager"]
        ConfigScripts["Configuration Scripts<br/>set_lbt_th.sh<br/>nav_disable.sh<br/>cw_max_min_cfg.sh"]
    end
    
    RobotControl --> TSNClient
    TSNClient --> Mac80211TSN
    IndustrialIO --> Mac80211TSN
    
    Mac80211TSN --> SdrDriver
    SdrDriver --> PTClock
    SdrDriver --> XPU
    SdrDriver --> TxIntf
    SdrDriver --> RxIntf
    
    XPU --> TimingRegs
    TxIntf --> TimingRegs
    RxIntf --> TimingRegs
    
    XPU --> TxIntf
    XPU --> RxIntf
    
    CentralController -.coordinates.-> XPU
    ConfigScripts --> SdrDriver
    ConfigScripts --> TimingRegs
    
    style XPU fill:#e1e1ff
    style TimingRegs fill:#ffe1e1
    style TSNClient fill:#e1ffe1
```

The TSN architecture leverages OpenWiFi's FPGA-based MAC implementation for precise timing control. The XPU module manages CSMA/CA parameters with hardware-level accuracy, while the TX and RX interfaces capture timestamps at the physical layer. This hardware precision enables microsecond-level synchronization required for industrial TSN applications.

**Sources:** [doc/publications.md:45-78]()

## Time Synchronization Mechanisms

### Hardware Timestamp Capture

OpenWiFi provides precise timestamp capture through dedicated FPGA registers in the RX and TX interfaces. These timestamps are essential for PTP synchronization and latency measurement.

```mermaid
graph LR
    subgraph "TX Path Timing"
        TxPacket["TX Packet<br/>from mac80211"]
        TxDMA["DMA Transfer<br/>to FPGA"]
        TxQueue["TX Queue<br/>in tx_intf"]
        TxLaunch["Packet Launch<br/>by XPU"]
        TxTimestamp["TX Timestamp<br/>Register Capture"]
    end
    
    subgraph "RX Path Timing"
        RxAir["Packet from Air"]
        RxDemod["OFDM RX<br/>Demodulation"]
        RxTimestamp["RX Timestamp<br/>Register Capture"]
        RxFilter["Packet Filter<br/>FCS Check"]
        RxDMA["DMA to Linux"]
    end
    
    subgraph "PTP Synchronization"
        PTClock["PTP Clock"]
        SyncCalc["Sync Calculation<br/>Offset & Drift"]
        ClockAdj["Clock Adjustment"]
    end
    
    TxPacket --> TxDMA --> TxQueue --> TxLaunch --> TxTimestamp
    RxAir --> RxDemod --> RxTimestamp --> RxFilter --> RxDMA
    
    TxTimestamp --> PTClock
    RxTimestamp --> PTClock
    PTClock --> SyncCalc --> ClockAdj --> PTClock
    
    style TxTimestamp fill:#ffe1e1
    style RxTimestamp fill:#ffe1e1
    style PTClock fill:#e1ffe1
```

The RX interface captures timestamps at the preamble detection point, providing sub-microsecond accuracy. The TX interface records the actual transmission time after CSMA/CA channel access completes. These hardware timestamps bypass kernel processing delays that would introduce jitter.

**Sources:** [doc/publications.md:46-54]()

### PTP Over WiFi Implementation

OpenWiFi supports Precision Time Protocol (PTP) synchronization over WiFi, enabling integration with wired TSN networks. The implementation achieves:

| Parameter | Typical Value | Notes |
|-----------|---------------|-------|
| Sync Interval | 1-10 ms | Configurable based on application |
| Timestamp Resolution | < 1 μs | Hardware-captured at PHY layer |
| Sync Accuracy | 1-5 μs | Depends on network conditions |
| Drift Compensation | Continuous | Hardware PTP clock adjustment |

The synchronization process uses hardware timestamps from the RX interface to eliminate software processing jitter. Clock offset and drift are calculated in the kernel driver and applied to the hardware PTP clock.

**Sources:** [doc/publications.md:48-54]()

## RT-WiFi: Deterministic Latency

RT-WiFi extends OpenWiFi with mechanisms for deterministic latency guarantees, essential for real-time control applications.

### MAC Timing Control

The XPU module provides fine-grained control over CSMA/CA parameters:

```mermaid
graph TB
    subgraph "CSMA/CA Parameters"
        DIFS["DIFS<br/>Distributed IFS<br/>Configurable via sdrctl"]
        SIFS["SIFS<br/>Short IFS<br/>Hardware Fixed"]
        SlotTime["Slot Time<br/>Backoff Granularity<br/>Configurable"]
        CW["Contention Window<br/>CW_min, CW_max<br/>Per-Queue Config"]
    end
    
    subgraph "Channel Access Control"
        LBT["Listen Before Talk<br/>CCA Threshold<br/>set_lbt_th.sh"]
        NAV["NAV Management<br/>Virtual Carrier Sense<br/>nav_disable.sh"]
        Backoff["Backoff Algorithm<br/>Random Selection<br/>from CW"]
    end
    
    subgraph "Priority Mechanisms"
        AIFS["AIFS per AC<br/>AC_VO, AC_VI<br/>AC_BE, AC_BK"]
        TxOP["TXOP Limit<br/>Burst Transmission<br/>Time Limit"]
        QueueMgmt["Queue Management<br/>Strict Priority<br/>or WFQ"]
    end
    
    DIFS --> Backoff
    SlotTime --> Backoff
    CW --> Backoff
    
    LBT --> Backoff
    NAV --> Backoff
    
    AIFS --> QueueMgmt
    TxOP --> QueueMgmt
    
    Backoff --> QueueMgmt
    
    style CW fill:#ffe1e1
    style LBT fill:#e1e1ff
    style AIFS fill:#e1ffe1
```

These parameters can be tuned using control scripts:
- `set_lbt_th.sh` - Adjust CCA threshold for aggressive channel access
- `nav_disable.sh` - Disable NAV for controlled environments
- `cw_max_min_cfg.sh` - Set contention window per access category

**Sources:** [doc/publications.md:54-63]()

### Deterministic Channel Access

For RT-WiFi operation, several techniques reduce latency variability:

| Technique | Implementation | Effect |
|-----------|----------------|--------|
| **CW Reduction** | Set CW_min=0, CW_max=0 for high-priority traffic | Eliminates random backoff |
| **AIFS Adjustment** | Reduce AIFS for voice/video queues | Earlier channel access |
| **NAV Override** | Disable NAV in single-BSS scenarios | Remove virtual sensing delay |
| **CCA Threshold** | Lower threshold for aggressive access | Faster channel acquisition |
| **TWT Scheduling** | Target Wake Time for coordinated access | Collision-free transmission |

These configurations transform CSMA/CA from probabilistic to near-deterministic behavior in controlled environments.

**Sources:** [doc/publications.md:54-78]()

## Coordinated Spatial Reuse

Coordinated Spatial Reuse (CSR) is a centralized approach to managing interference in dense wireless TSN networks, enabling multiple concurrent transmissions.

### MAPC Architecture

Multi-AP Coordination (MAPC) provides centralized control over spatial reuse decisions:

```mermaid
graph TB
    subgraph "Central Coordinator"
        MAPCCtrl["MAPC Controller<br/>Centralized Scheduler"]
        SpatialMap["Spatial Interference Map<br/>RSSI Matrix"]
        Schedule["Transmission Schedule<br/>Time/Frequency/Space"]
    end
    
    subgraph "Access Point 1"
        AP1["AP1 openwifi"]
        AP1CSI["CSI/RSSI<br/>Measurement"]
        AP1TxCtrl["TX Control<br/>Power/Timing"]
    end
    
    subgraph "Access Point 2"
        AP2["AP2 openwifi"]
        AP2CSI["CSI/RSSI<br/>Measurement"]
        AP2TxCtrl["TX Control<br/>Power/Timing"]
    end
    
    subgraph "Access Point 3"
        AP3["AP3 openwifi"]
        AP3CSI["CSI/RSSI<br/>Measurement"]
        AP3TxCtrl["TX Control<br/>Power/Timing"]
    end
    
    subgraph "Wireless TSN Stations"
        STA1["Station 1<br/>Robot Controller"]
        STA2["Station 2<br/>Sensor Node"]
        STA3["Station 3<br/>Actuator"]
    end
    
    AP1CSI --> MAPCCtrl
    AP2CSI --> MAPCCtrl
    AP3CSI --> MAPCCtrl
    
    MAPCCtrl --> SpatialMap --> Schedule
    
    Schedule --> AP1TxCtrl
    Schedule --> AP2TxCtrl
    Schedule --> AP3TxCtrl
    
    AP1 --- STA1
    AP2 --- STA2
    AP3 --- STA3
    
    style MAPCCtrl fill:#e1ffe1
    style Schedule fill:#ffe1e1
    style SpatialMap fill:#e1e1ff
```

The MAPC controller collects channel state information from all APs, builds an interference map, and generates transmission schedules that maximize spatial reuse while guaranteeing interference constraints for TSN flows.

**Sources:** [doc/publications.md:66-67]()

### CSR with Restricted TWT

Target Wake Time (TWT) restricts channel access to scheduled stations:

| TWT Parameter | Purpose | TSN Benefit |
|---------------|---------|-------------|
| **Service Period** | Define transmission window | Collision-free deterministic access |
| **Wake Interval** | Periodicity of access | Synchronized with control loop timing |
| **Restricted TWT** | Limit access to scheduled STAs | Eliminate contention from non-TSN traffic |
| **Broadcast TWT** | Shared schedule for multiple STAs | Coordinated multi-robot scenarios |

In restricted TWT mode, only explicitly scheduled stations may transmit during designated periods, eliminating CSMA/CA contention and providing deterministic latency.

**Sources:** [doc/publications.md:67-78]()

## Beacon-Based TSN Association

Standard WiFi association procedures introduce unpredictable delays unacceptable for TSN operation. OpenWiFi implements low-overhead beacon-based association:

```mermaid
sequenceDiagram
    participant STA as "TSN Station"
    participant AP as "OpenWiFi AP"
    participant Ctrl as "TSN Controller"
    
    Note over STA,Ctrl: Pre-Association Phase
    STA->>AP: Listen for Beacon
    AP->>STA: Beacon (TSN Capabilities)
    
    Note over STA,Ctrl: Fast Association
    STA->>AP: Association Request (TSN Params)
    AP->>Ctrl: Reserve TSN Resources
    Ctrl->>AP: Resource Allocation
    AP->>STA: Association Response (Schedule)
    
    Note over STA,Ctrl: Impactless Operation
    STA->>AP: Data Transmission (Scheduled)
    AP->>STA: Data Transmission (Scheduled)
    
    Note over STA,AP: No traffic disruption<br/>to existing TSN flows
```

The beacon carries TSN-specific information elements including:
- Available TSN service periods
- Synchronization information
- QoS capabilities
- Restricted TWT schedules

The association procedure completes within a few beacon intervals without disrupting existing TSN traffic flows.

**Sources:** [doc/publications.md:55-57](), [doc/publications.md:69-70]()

## Industrial Applications

### Safety-Critical Requirements

OpenWiFi's TSN capabilities enable wireless operation in safety-critical industrial scenarios:

| Application | Latency Requirement | Reliability | Synchronization |
|-------------|---------------------|-------------|-----------------|
| **Robot Control** | < 1 ms cycle time | 99.9999% (SIL 3) | μs-level sync |
| **Motion Control** | 250 μs - 1 ms | 99.999% | Sub-ms sync |
| **Process Control** | 10-100 ms | 99.99% | ms-level sync |
| **Safety Monitoring** | < 10 ms | 99.9999% (SIL 3) | μs-level sync |
| **AGV Coordination** | 10-50 ms | 99.999% | cm-level positioning |

**Sources:** [doc/publications.md:57-58](), [doc/publications.md:64-65]()

### Example: Multi-Robot Coordination

```mermaid
graph TB
    subgraph "Factory Floor - Coordinated Robot Control"
        Robot1["Robot 1<br/>Welding Arm<br/>1ms cycle"]
        Robot2["Robot 2<br/>Assembly Arm<br/>1ms cycle"]
        Robot3["Robot 3<br/>Transport AGV<br/>10ms cycle"]
        Sensor["Vision Sensor<br/>30 FPS stream"]
    end
    
    subgraph "Wireless TSN Network"
        AP1["OpenWiFi AP 1<br/>CSR Enabled"]
        AP2["OpenWiFi AP 2<br/>CSR Enabled"]
    end
    
    subgraph "Control Infrastructure"
        PLC["Industrial PLC<br/>Wired TSN"]
        Coord["MAPC Coordinator<br/>Central Scheduler"]
        Gateway["TSN Gateway<br/>Wired/Wireless Bridge"]
    end
    
    Robot1 -.1ms sync.-> AP1
    Robot2 -.1ms sync.-> AP1
    Robot3 -.10ms sync.-> AP2
    Sensor -.30Hz stream.-> AP2
    
    AP1 --- Coord
    AP2 --- Coord
    
    Coord --> Gateway
    Gateway --> PLC
    
    style Coord fill:#e1ffe1
    style AP1 fill:#ffe1e1
    style AP2 fill:#ffe1e1
```

In this scenario:
- Robots 1 and 2 require 1ms control cycles with deterministic latency
- CSR allows concurrent transmissions from different spatial locations
- MAPC coordinator ensures interference-free operation
- Wired TSN backbone provides guaranteed backhaul
- Vision sensor shares channel without impacting critical control loops

**Sources:** [doc/publications.md:57-58](), [doc/publications.md:74-78]()

## Configuration and Tuning

### MAC Timing Parameter Configuration

The `sdrctl` utility provides access to timing registers through the nl80211 testmode interface:

| Register | Parameter | Script | Typical RT Value |
|----------|-----------|--------|------------------|
| `drv_xpu 1` | DIFS | Manual | 28 μs (802.11a) |
| `drv_xpu 2` | SIFS | Fixed | 10 μs (hardware) |
| `drv_xpu 3` | Slot Time | Manual | 9 μs |
| `drv_xpu 8` | CW min | `cw_max_min_cfg.sh` | 0 (no backoff) |
| `drv_xpu 9` | CW max | `cw_max_min_cfg.sh` | 0 (no backoff) |
| `drv_rx 19` | CCA Threshold | `set_lbt_th.sh` | -62 dBm (aggressive) |

Example configuration for RT-WiFi:
```bash
# Disable NAV for controlled single-BSS environment
./nav_disable.sh

# Set aggressive CCA threshold
./set_lbt_th.sh -62

# Eliminate backoff for high-priority queue
./cw_max_min_cfg.sh 0 0 0  # AC_VO: CW_min=0, CW_max=0
```

**Sources:** [doc/publications.md:54-78]()

### Synchronization Configuration

PTP synchronization requires:
1. Hardware timestamp capture enabled in RX/TX interfaces
2. PTP daemon (e.g., `linuxptp`) configured for WiFi interface
3. OpenWiFi driver configured to expose hardware timestamps
4. Beacon timing aligned with PTP sync intervals

The synchronization accuracy depends on:
- Channel conditions (SNR, interference)
- Packet loss rate affecting sync message delivery
- Processing jitter in timestamp capture
- Crystal oscillator stability

**Sources:** [doc/publications.md:48-54]()

## Performance Characteristics

### Timing Accuracy

| Metric | Achieved Performance | Measurement Method |
|--------|---------------------|-------------------|
| **Time Sync Accuracy** | 1-5 μs typical | PTP offset measurement |
| **Timestamp Resolution** | < 1 μs | Hardware counter resolution |
| **Latency (End-to-End)** | 200 μs - 2 ms | Application-level measurement |
| **Jitter (P99)** | < 100 μs | Statistical analysis over 10k packets |
| **Packet Loss (TSN)** | < 10^-6 | In controlled environment with CSR |

### Scalability

OpenWiFi TSN networks scale based on:
- Number of concurrent TSN flows per AP: 10-20 deterministic flows
- Number of APs under MAPC coordination: Tested with 5+ APs
- Sync domain size: Limited by beacon reachability
- Geographic coverage: Extended through TSN gateway bridging

**Sources:** [doc/publications.md:45-78]()

## Integration with Wired TSN

OpenWiFi bridges wireless and wired TSN domains:

```mermaid
graph LR
    subgraph "Wired TSN Domain"
        TSNSwitch["TSN Switch<br/>802.1Qbv TAS<br/>802.1AS gPTP"]
        WiredPLC["Industrial PLC"]
        WiredSensor["Wired Sensors"]
    end
    
    subgraph "TSN Gateway"
        GW["OpenWiFi Gateway<br/>Dual Interface<br/>Time Translation"]
        TxScheduler["TX Scheduler<br/>Wired-to-Wireless<br/>Buffer Management"]
        RxScheduler["RX Scheduler<br/>Wireless-to-Wired<br/>Queue Mapping"]
    end
    
    subgraph "Wireless TSN Domain"
        WifiAP["OpenWiFi AP<br/>TWT Scheduler"]
        WirelessRobot["Wireless Robot"]
        WirelessAGV["Wireless AGV"]
    end
    
    TSNSwitch <--> GW
    WiredPLC --- TSNSwitch
    WiredSensor --- TSNSwitch
    
    GW <--> TxScheduler
    GW <--> RxScheduler
    
    TxScheduler <--> WifiAP
    RxScheduler <--> WifiAP
    
    WifiAP --- WirelessRobot
    WifiAP --- WirelessAGV
    
    style GW fill:#e1ffe1
    style TSNSwitch fill:#ffe1e1
    style WifiAP fill:#e1e1ff
```

The gateway performs:
- Time domain translation (802.1AS ↔ PTP over WiFi)
- Schedule alignment (802.1Qbv TAS ↔ TWT)
- QoS mapping (Priority Code Point ↔ WiFi AC)
- Buffer management for latency compensation

**Sources:** [doc/publications.md:61-62]()

## Research Publications and References

OpenWiFi's TSN and RT-WiFi capabilities have enabled extensive academic research:

### Core TSN Papers
- **Time Synchronization**: Jetmir Haxhibeqiri et al., "Enabling TSN over IEEE 802.11: Low-overhead Time Synchronization for Wi-Fi Clients," ICIT2021 - Demonstrates microsecond-level PTP synchronization over WiFi using OpenWiFi hardware timestamps

- **RT-WiFi Implementation**: Zelin Yun et al., "RT-WiFi on Software-Defined Radio: Design and Implementation," RTAS 2022 - Presents complete RT-WiFi system with deterministic latency guarantees

- **Beacon-Based Association**: Pablo Avila-Campos et al., "Beacon-Based Wireless TSN Association," IEEE INFOCOM 2022 - Impactless association procedure for TSN networks

### Advanced Features
- **Coordinated Spatial Reuse**: Jetmir Haxhibeqiri et al., "Coordinated Spatial Reuse for WiFi Networks: A Centralized Approach," IEEE WFCS 2024 - MAPC architecture for interference management

- **TWT for TSN**: Jetmir Haxhibeqiri et al., "Coordinated SR and Restricted TWT for Time Sensitive Applications in WiFi 7 Networks," IEEE Communications Magazine 2024 - Integration of TWT with CSR

- **Safety Applications**: Jetmir Haxhibeqiri et al., "Safety-related Applications over Wireless Time-Sensitive Networks," IEEE ETFA 2022 - Industrial safety-critical use cases

### Hardware Integration
- **PTP Hardware Support**: Muhammad Aslam et al., "Hardware Efficient Clock Synchronization across Wi-Fi and Ethernet Based Network Using PTP," IEEE Transactions on Industrial Informatics 2021 - FPGA-accelerated PTP implementation

- **Multi-Domain TSN**: Gilson Miranda et al., "Enabling Time-Sensitive Network Management Over Multi-Domain Wired/Wi-Fi Networks," IEEE Transactions on Network and Service Management 2023 - End-to-end TSN management

**Sources:** [doc/publications.md:45-78]()

---

*This page documents research-level capabilities. Some features may require custom configurations, FPGA modifications, or coordination with external TSN controllers. Refer to the cited publications for detailed implementation specifications.*

---

# Page: Advanced WiFi Features

# Advanced WiFi Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/app_notes/csi-fuzzer-implementation.png](doc/app_notes/csi-fuzzer-implementation.png)
- [doc/app_notes/csi-fuzzer-principle.png](doc/app_notes/csi-fuzzer-principle.png)
- [doc/app_notes/csi-fuzzer-system-before-vs-now.png](doc/app_notes/csi-fuzzer-system-before-vs-now.png)
- [doc/cite-openwifi-vtc-paper.md](doc/cite-openwifi-vtc-paper.md)
- [doc/publications.md](doc/publications.md)

</details>



## Purpose and Scope

This page documents the advanced IEEE 802.11 features beyond the baseline 802.11a/g support that OpenWiFi provides. These include MIMO capabilities (802.11n), OFDMA multi-user transmission (802.11ax/WiFi 6), coordinated spatial reuse, and experimental WiFi 7 features. For CSI-based sensing and security research, see [CSI Fuzzer and Security Research](#6.1). For time-sensitive networking features, see [TSN and Real-Time WiFi](#6.2).

The OpenWiFi platform's open architecture and direct FPGA hardware access enable implementation and research on advanced PHY/MAC layer features that are difficult to modify in commercial WiFi devices.

Sources: [doc/publications.md:1-112]()

---

## 802.11n MIMO Support

### Overview

OpenWiFi supports 2x2 MIMO operation with multiple diversity and beamforming techniques. The initial MIMO implementation was developed in a 2021 master's thesis and supports all MCS rates (0-15) for 802.11n operation.

### MIMO Architecture

```mermaid
graph TB
    subgraph "Transmit Path - Dual Antenna"
        TxData["TX Data<br/>from mac80211"]
        SpatialMap["Spatial Mapping<br/>MIMO Encoder"]
        CSD["Cyclic Shift Diversity<br/>Phase rotation"]
        OFDM_TX0["OpenOFDM TX 0<br/>Antenna 0 chain"]
        OFDM_TX1["OpenOFDM TX 1<br/>Antenna 1 chain"]
        AD9361_TX0["AD9361 TX0"]
        AD9361_TX1["AD9361 TX1"]
        ANT0["Antenna 0<br/>2.4/5 GHz"]
        ANT1["Antenna 1<br/>2.4/5 GHz"]
    end
    
    subgraph "Receive Path - Dual Antenna"
        ANT0_RX["Antenna 0<br/>2.4/5 GHz"]
        ANT1_RX["Antenna 1<br/>2.4/5 GHz"]
        AD9361_RX0["AD9361 RX0"]
        AD9361_RX1["AD9361 RX1"]
        OFDM_RX0["OpenOFDM RX 0<br/>Antenna 0 chain"]
        OFDM_RX1["OpenOFDM RX 1<br/>Antenna 1 chain"]
        ChannelEst["Channel Estimation<br/>Per-antenna CSI"]
        Combining["Diversity Combining<br/>MRC/Selection"]
        RxData["RX Data<br/>to mac80211"]
    end
    
    subgraph "MIMO Control"
        MCSSelect["MCS Selection<br/>0-15 rates"]
        AntConfig["Antenna Config<br/>SISO/MIMO mode"]
    end
    
    TxData --> SpatialMap
    SpatialMap --> CSD
    CSD --> OFDM_TX0
    CSD --> OFDM_TX1
    OFDM_TX0 --> AD9361_TX0
    OFDM_TX1 --> AD9361_TX1
    AD9361_TX0 --> ANT0
    AD9361_TX1 --> ANT1
    
    ANT0_RX --> AD9361_RX0
    ANT1_RX --> AD9361_RX1
    AD9361_RX0 --> OFDM_RX0
    AD9361_RX1 --> OFDM_RX1
    OFDM_RX0 --> ChannelEst
    OFDM_RX1 --> ChannelEst
    ChannelEst --> Combining
    Combining --> RxData
    
    MCSSelect --> SpatialMap
    AntConfig --> SpatialMap
    AntConfig --> Combining
```

**MIMO Architecture**: Dual transmit/receive chains with spatial processing

Sources: [doc/publications.md:19]()

### Supported MIMO Features

| Feature | Description | Status |
|---------|-------------|--------|
| **2x2 Spatial Streams** | Two independent spatial streams | Implemented |
| **Cyclic Shift Diversity (CSD)** | Phase rotation for transmit diversity | Implemented |
| **Maximal Ratio Combining (MRC)** | Optimal receive diversity combining | Implemented |
| **MCS 0-15** | All 802.11n rates (6.5 Mbps - 144.4 Mbps @ 20MHz) | Supported |
| **Beamforming** | Transmit beamforming with CSI feedback | Research stage |

Sources: [doc/publications.md:19]()

### MIMO Configuration

MIMO mode is configured through the OpenWiFi driver and FPGA registers. The AD9361 transceiver provides dual independent RF chains (RX0/RX1, TX0/TX1) that feed the dual OpenOFDM modulators in the FPGA.

```mermaid
graph LR
    subgraph "Configuration Path"
        User["User/Application"]
        Sdrctl["sdrctl utility<br/>nl80211 commands"]
        SdrDriver["sdr.ko driver"]
        OFDMTxDrv["openofdm_tx.ko"]
        OFDMRxDrv["openofdm_rx.ko"]
        FPGA["FPGA MIMO<br/>Modules"]
    end
    
    User -->|"Set MCS rate"| Sdrctl
    User -->|"Antenna config"| Sdrctl
    Sdrctl --> SdrDriver
    SdrDriver --> OFDMTxDrv
    SdrDriver --> OFDMRxDrv
    OFDMTxDrv --> FPGA
    OFDMRxDrv --> FPGA
```

**MIMO Configuration Flow**: Setting spatial stream and antenna parameters

Sources: [doc/publications.md:19]()

---

## WiFi 6 OFDMA (802.11ax)

### Overview

OpenWiFi has been extended to support WiFi 6 Orthogonal Frequency-Division Multiple Access (OFDMA), enabling multi-user transmission where different subcarrier Resource Units (RUs) are allocated to different stations simultaneously. This enables better spectrum efficiency and reduced latency in dense deployments.

### OFDMA Architecture

```mermaid
graph TB
    subgraph "Downlink OFDMA Transmission"
        Scheduler["Multi-User<br/>Scheduler"]
        RU_Alloc["Resource Unit<br/>Allocator"]
        
        subgraph "Parallel User Encoding"
            User1_Enc["User 1 Encoder<br/>RU allocation"]
            User2_Enc["User 2 Encoder<br/>RU allocation"]
            User3_Enc["User 3 Encoder<br/>RU allocation"]
            User4_Enc["User 4 Encoder<br/>RU allocation"]
        end
        
        OFDM_Mux["OFDMA Multiplexer<br/>Subcarrier mapping"]
        IFFT["IFFT<br/>OFDM symbol generation"]
        TX_Path["TX Path<br/>RF transmission"]
    end
    
    subgraph "Resource Unit Types"
        RU26["26-tone RU<br/>Small allocation"]
        RU52["52-tone RU<br/>Medium allocation"]
        RU106["106-tone RU<br/>Large allocation"]
        RU242["242-tone RU<br/>Full 20MHz"]
    end
    
    subgraph "Uplink OFDMA Reception"
        RX_Path["RX Path<br/>RF reception"]
        FFT["FFT<br/>Subcarrier extraction"]
        RU_Demux["OFDMA Demultiplexer<br/>RU separation"]
        
        subgraph "Parallel User Decoding"
            User1_Dec["User 1 Decoder"]
            User2_Dec["User 2 Decoder"]
            User3_Dec["User 3 Decoder"]
            User4_Dec["User 4 Decoder"]
        end
    end
    
    Scheduler --> RU_Alloc
    RU_Alloc --> User1_Enc
    RU_Alloc --> User2_Enc
    RU_Alloc --> User3_Enc
    RU_Alloc --> User4_Enc
    
    User1_Enc --> OFDM_Mux
    User2_Enc --> OFDM_Mux
    User3_Enc --> OFDM_Mux
    User4_Enc --> OFDM_Mux
    
    OFDM_Mux --> IFFT
    IFFT --> TX_Path
    
    RX_Path --> FFT
    FFT --> RU_Demux
    RU_Demux --> User1_Dec
    RU_Demux --> User2_Dec
    RU_Demux --> User3_Dec
    RU_Demux --> User4_Dec
    
    RU26 -.example.-> RU_Alloc
    RU52 -.example.-> RU_Alloc
    RU106 -.example.-> RU_Alloc
    RU242 -.example.-> RU_Alloc
```

**WiFi 6 OFDMA Architecture**: Multi-user frequency-domain multiplexing with resource unit allocation

Sources: [doc/publications.md:28,33-34,40-41]()

### OFDMA Implementation Details

The OFDMA implementation extends the OpenOFDM transmitter/receiver modules in the FPGA to support sub-channel operation and parallel user processing.

| Component | Function | Implementation |
|-----------|----------|----------------|
| **RU Allocator** | Assigns frequency resources to users | Software scheduler |
| **Sub-channel Encoder** | Encodes data for assigned RUs | Hardware FPGA logic |
| **OFDMA Multiplexer** | Combines multiple user signals | FPGA subcarrier mapping |
| **Trigger Frame Generator** | Coordinates uplink OFDMA | MAC layer extension |
| **Multi-user Decoder** | Separates and decodes RUs | Hardware parallel processing |

Sources: [doc/publications.md:28]()

### Sub-20MHz Operation

A novel contribution of OpenWiFi's OFDMA implementation is support for sub-20MHz channel operation, enabling more flexible spectrum usage and interference mitigation.

```mermaid
graph TB
    subgraph "Standard 20MHz Channel"
        Full20["20 MHz<br/>242 subcarriers<br/>Standard WiFi 6"]
    end
    
    subgraph "Sub-20MHz Fragmentation"
        Sub10_1["10 MHz<br/>RU 1<br/>121 subcarriers"]
        Sub10_2["10 MHz<br/>RU 2<br/>121 subcarriers"]
        
        Sub5_1["5 MHz<br/>RU 1"]
        Sub5_2["5 MHz<br/>RU 2"]
        Sub5_3["5 MHz<br/>RU 3"]
        Sub5_4["5 MHz<br/>RU 4"]
    end
    
    subgraph "Use Cases"
        IoT["IoT Devices<br/>Low bandwidth"]
        Interference["Interference<br/>Avoidance"]
        Coexist["5G Coexistence<br/>Spectrum sharing"]
    end
    
    Full20 --> Sub10_1
    Full20 --> Sub10_2
    
    Sub10_1 --> Sub5_1
    Sub10_1 --> Sub5_2
    Sub10_2 --> Sub5_3
    Sub10_2 --> Sub5_4
    
    Sub5_1 -.use case.-> IoT
    Sub5_2 -.use case.-> Interference
    Sub5_3 -.use case.-> Coexist
```

**Sub-20MHz OFDMA**: Flexible bandwidth allocation below standard 20MHz channels

Sources: [doc/publications.md:40]()

### Cross-Technology Interference Mitigation

The OFDMA implementation includes interference detection and mitigation capabilities, particularly for coexistence with LTE and 5G systems in shared spectrum.

```mermaid
graph LR
    subgraph "Interference Detection"
        Spectrum["Spectrum<br/>Sensing"]
        Detect["Interference<br/>Detector"]
        Classify["Technology<br/>Classifier"]
    end
    
    subgraph "OFDMA Scheduler"
        RU_Avoid["RU Avoidance<br/>Logic"]
        Dynamic["Dynamic RU<br/>Allocation"]
        Schedule["User<br/>Scheduling"]
    end
    
    subgraph "Transmission"
        OFDMA_TX["OFDMA TX<br/>Clean RUs"]
        Monitor["Performance<br/>Monitoring"]
        Adapt["Adaptive<br/>Adjustment"]
    end
    
    Spectrum --> Detect
    Detect --> Classify
    Classify -->|"Interfered RUs"| RU_Avoid
    RU_Avoid --> Dynamic
    Dynamic --> Schedule
    Schedule --> OFDMA_TX
    OFDMA_TX --> Monitor
    Monitor --> Adapt
    Adapt -->|"Feedback"| Dynamic
```

**Cross-Technology Interference Mitigation**: Adaptive OFDMA scheduling to avoid interference

Sources: [doc/publications.md:34,41]()

---

## Coordinated Spatial Reuse

### Overview

Coordinated Spatial Reuse (CSR) is an advanced WiFi 6/7 feature that enables multiple Access Points to coordinate their transmissions to maximize spatial reuse while minimizing interference. OpenWiFi's centralized architecture makes it particularly suitable for implementing Multi-AP Coordination Protocol (MAPC) features.

### CSR Architecture

```mermaid
graph TB
    subgraph "Centralized Controller"
        Controller["Coordination<br/>Controller"]
        Topo["Network<br/>Topology"]
        Opt["Optimization<br/>Engine"]
        Schedule["Spatial Reuse<br/>Scheduler"]
    end
    
    subgraph "AP Group"
        AP1["OpenWiFi AP 1<br/>Channel A"]
        AP2["OpenWiFi AP 2<br/>Channel A"]
        AP3["OpenWiFi AP 3<br/>Channel A"]
    end
    
    subgraph "Client Stations"
        STA1["Station 1"]
        STA2["Station 2"]
        STA3["Station 3"]
        STA4["Station 4"]
        STA5["Station 5"]
        STA6["Station 6"]
    end
    
    subgraph "Coordination Mechanisms"
        TWT["Target Wake Time<br/>Sleep scheduling"]
        PowerCtrl["Power Control<br/>OBSS management"]
        TimeSlot["Time Slotting<br/>Conflict avoidance"]
    end
    
    Controller --> Topo
    Topo --> Opt
    Opt --> Schedule
    
    Schedule -->|"Coordination msgs"| AP1
    Schedule -->|"Coordination msgs"| AP2
    Schedule -->|"Coordination msgs"| AP3
    
    AP1 --> STA1
    AP1 --> STA2
    AP2 --> STA3
    AP2 --> STA4
    AP3 --> STA5
    AP3 --> STA6
    
    Schedule --> TWT
    Schedule --> PowerCtrl
    Schedule --> TimeSlot
    
    TWT -.controls.-> AP1
    PowerCtrl -.controls.-> AP2
    TimeSlot -.controls.-> AP3
```

**Coordinated Spatial Reuse Architecture**: Multi-AP coordination for optimized spectrum usage

Sources: [doc/publications.md:37,66-67]()

### Target Wake Time (TWT)

Target Wake Time is a power-saving mechanism in WiFi 6 that also enables better coordination by scheduling station wake/sleep cycles to reduce contention.

| TWT Feature | Description | Implementation |
|-------------|-------------|----------------|
| **Individual TWT** | Per-station wake scheduling | Supported |
| **Broadcast TWT** | Group wake scheduling | Supported |
| **Restricted TWT** | Access-controlled wake periods | Research stage |
| **TWT-MAPC Integration** | Coordinated wake scheduling across APs | Experimental |

Sources: [doc/publications.md:35,67]()

### Multi-Armed Bandit Scheduling

Recent research has applied machine learning to CSR scheduling, using multi-armed bandit algorithms to learn optimal spatial reuse patterns.

```mermaid
graph LR
    subgraph "Learning System"
        State["Network State<br/>Traffic, interference"]
        MAB["Multi-Armed Bandit<br/>Scheduler"]
        Action["Schedule Action<br/>AP/RU/power selection"]
    end
    
    subgraph "Environment"
        Network["WiFi Network<br/>Multiple APs"]
        Metric["Performance Metrics<br/>Throughput, latency"]
        Reward["Reward Signal<br/>Objective function"]
    end
    
    State --> MAB
    MAB --> Action
    Action --> Network
    Network --> Metric
    Metric --> Reward
    Reward -->|"Learning feedback"| MAB
```

**Machine Learning CSR**: Multi-armed bandit approach to coordinated scheduling

Sources: [doc/publications.md:37]()

---

## WiFi 7 Extensions (802.11be)

### Multi-Link Operation (MLO)

WiFi 7's Multi-Link Operation is an area of active research in OpenWiFi. MLO enables a device to simultaneously use multiple frequency bands (2.4 GHz, 5 GHz, 6 GHz) for increased throughput and reliability.

### MLO Concept

```mermaid
graph TB
    subgraph "WiFi 7 MLO Station"
        App["Application<br/>Data flow"]
        MLO_MAC["MLO MAC Layer<br/>Link aggregation"]
        
        subgraph "Multiple Links"
            Link1["Link 1<br/>2.4 GHz"]
            Link2["Link 2<br/>5 GHz Low"]
            Link3["Link 3<br/>5 GHz High"]
        end
        
        Sched["Multi-Link<br/>Scheduler"]
    end
    
    subgraph "WiFi 7 MLO AP"
        AP_MLO["MLO MAC Layer"]
        AP_L1["AP Link 1<br/>2.4 GHz"]
        AP_L2["AP Link 2<br/>5 GHz Low"]
        AP_L3["AP Link 3<br/>5 GHz High"]
    end
    
    subgraph "MLO Features"
        SimTX["Simultaneous TX<br/>Multiple bands"]
        Fallback["Link Fallback<br/>Reliability"]
        LoadBal["Load Balancing<br/>Throughput"]
    end
    
    App --> MLO_MAC
    MLO_MAC --> Sched
    Sched --> Link1
    Sched --> Link2
    Sched --> Link3
    
    Link1 -.wireless.-> AP_L1
    Link2 -.wireless.-> AP_L2
    Link3 -.wireless.-> AP_L3
    
    AP_L1 --> AP_MLO
    AP_L2 --> AP_MLO
    AP_L3 --> AP_MLO
    
    Sched --> SimTX
    Sched --> Fallback
    Sched --> LoadBal
```

**WiFi 7 Multi-Link Operation**: Simultaneous multi-band operation for enhanced performance

Sources: [doc/publications.md:11]()

### Joint Transmission

Recent work has demonstrated joint transmission with multiple OpenWiFi APs, where multiple access points transmit to the same client simultaneously for increased reliability and throughput.

```mermaid
graph TB
    subgraph "Joint Transmission Setup"
        Sync["Time Synchronization<br/>μs-level precision"]
        APCoord["AP Coordinator<br/>Transmission timing"]
        
        subgraph "Coordinated APs"
            AP_A["OpenWiFi AP A"]
            AP_B["OpenWiFi AP B"]
            AP_C["OpenWiFi AP C"]
        end
        
        Client["Client Station<br/>Diversity combining"]
    end
    
    subgraph "Synchronization Infrastructure"
        PTP["PTP/White Rabbit<br/>Network timing"]
        Backhaul["Fiber Backhaul<br/>Coordination channel"]
    end
    
    Sync --> APCoord
    APCoord -->|"Coordinated TX"| AP_A
    APCoord -->|"Coordinated TX"| AP_B
    APCoord -->|"Coordinated TX"| AP_C
    
    AP_A -.same packet.-> Client
    AP_B -.same packet.-> Client
    AP_C -.same packet.-> Client
    
    PTP --> Sync
    Backhaul --> APCoord
```

**Joint Transmission**: Multiple APs transmitting synchronously to same client

Sources: [doc/publications.md:36,39]()

---

## Feature Comparison Matrix

| Feature | Standard | Status | Hardware Requirements | Research Publications |
|---------|----------|--------|----------------------|----------------------|
| **2x2 MIMO** | 802.11n | Production | Dual RF chains | Den Haese 2021 |
| **CSD/Diversity** | 802.11n | Production | Dual antennas | Den Haese 2021 |
| **MCS 0-15** | 802.11n | Production | Standard FPGA | Den Haese 2021 |
| **OFDMA TX/RX** | 802.11ax | Experimental | Modified FPGA | Aslam 2024, Havinga 2024 |
| **Sub-20MHz OFDMA** | Extension | Experimental | Modified FPGA | Gaeremynck 2025 |
| **Coordinated SR** | 802.11be | Research | Multiple APs | Haxhibeqiri 2024 |
| **TWT** | 802.11ax | Research | Standard FPGA | Multiple papers |
| **Restricted TWT** | 802.11be | Research | Standard FPGA | Haxhibeqiri 2024 |
| **MAPC** | 802.11be | Research | Multiple APs, coordination | Multiple papers |
| **MLO** | 802.11be | Future work | Multi-band hardware | Concept stage |
| **Joint TX** | Extension | Experimental | Multiple APs, precise sync | Chen 2025 |

Sources: [doc/publications.md:1-112]()

---

## Implementation Considerations

### Hardware Platform Requirements

Different advanced features have varying hardware requirements:

```mermaid
graph TB
    subgraph "Basic MIMO - 802.11n"
        HW_MIMO["Dual RF Chains<br/>AD9361 RX0/RX1, TX0/TX1"]
        FPGA_MIMO["Dual OFDM Modules<br/>Standard openwifi-hw"]
    end
    
    subgraph "OFDMA - 802.11ax"
        HW_OFDMA["Single/Dual RF<br/>Standard AD9361"]
        FPGA_OFDMA["Modified OFDM<br/>RU multiplexing logic"]
        SW_OFDMA["Extended Driver<br/>Multi-user scheduler"]
    end
    
    subgraph "Multi-AP Features"
        HW_MAPC["Multiple Boards<br/>2+ OpenWiFi APs"]
        Sync_MAPC["Synchronization<br/>PTP/White Rabbit"]
        Backhaul_MAPC["Coordination Link<br/>Ethernet/fiber"]
    end
    
    subgraph "MLO - WiFi 7"
        HW_MLO["Multi-Band RF<br/>2.4/5/6 GHz"]
        FPGA_MLO["Multi-Link Logic<br/>Future FPGA design"]
        SW_MLO["MLO MAC<br/>Link aggregation"]
    end
    
    HW_MIMO --> FPGA_MIMO
    HW_OFDMA --> FPGA_OFDMA
    FPGA_OFDMA --> SW_OFDMA
    
    HW_MAPC --> Sync_MAPC
    Sync_MAPC --> Backhaul_MAPC
    
    HW_MLO --> FPGA_MLO
    FPGA_MLO --> SW_MLO
```

**Hardware Platform Requirements**: Different features need different hardware configurations

Sources: [doc/publications.md:1-112]()

### Performance Characteristics

| Feature | Typical Throughput | Latency Impact | Complexity |
|---------|-------------------|----------------|-----------|
| **SISO Baseline** | 54 Mbps (802.11a/g) | Baseline | Low |
| **2x2 MIMO** | 144 Mbps (MCS 15) | +10% overhead | Medium |
| **OFDMA 4-user** | 4x ~36 Mbps parallel | -30% latency | High |
| **Coordinated SR** | 2-3x area capacity | Variable | Very High |
| **Joint TX** | +6 dB link budget | +sync overhead | Very High |

Sources: [doc/publications.md:33-34,36,39,66-67]()

---

## Research and Development Status

### Current Production Features

- **802.11n MIMO**: Fully implemented and tested in production environments
- **MCS rate selection**: All 802.11n rates supported with automatic/manual selection

### Experimental Features

- **WiFi 6 OFDMA**: Working prototype with hardware-efficient design
- **Sub-20MHz operation**: Demonstrated for interference avoidance
- **Cross-technology interference mitigation**: Experimental OFDMA scheduling

### Active Research Areas

- **Coordinated Spatial Reuse**: Machine learning approaches to multi-AP scheduling
- **TWT extensions**: Integration with MAPC for coordinated power saving
- **Joint transmission**: Multi-AP synchronized transmission with fiber backhaul

### Future Work

- **WiFi 7 MLO**: Conceptual design, requires multi-band hardware platform
- **Enhanced OFDMA**: More efficient resource allocation algorithms
- **Distributed CSR**: Decentralized coordination without central controller

Sources: [doc/publications.md:1-112]()

---

## Related Publications

The advanced WiFi features in OpenWiFi have resulted in numerous academic publications:

### MIMO and Physical Layer
- Cedric Den Haese, "The initial 802.11n 2*2 MIMO and diversity (CSD/Combining) work," UGent Master Thesis, 2021

### WiFi 6 OFDMA
- Muhammad Aslam et al., "A novel hardware efficient design for IEEE 802.11ax compliant OFDMA transceiver," 2024
- Thijs Havinga et al., "Experimental Study Towards Efficient Interference Avoidance Using Wi-Fi 6 OFDMA on SDR," IEEE INFOCOM 2024
- Thijs Havinga et al., "Wi-Fi 6 Cross-Technology Interference Detection and Mitigation by OFDMA," EuCNC 2025
- Robbe Gaeremynck et al., "Openwifi and sub-20 MHz Co-OFDMA," IEEE 802 Plenary 2025

### Coordinated Spatial Reuse
- Jetmir Haxhibeqiri et al., "Coordinated Spatial Reuse for WiFi Networks: A Centralized Approach," IEEE WFCS 2024
- Jetmir Haxhibeqiri et al., "Coordinated SR and Restricted TWT for Time Sensitive Applications in WiFi 7 Networks," IEEE Communications Magazine 2024
- Maksymilian et al., "Coordinated Spatial Reuse Scheduling With Machine Learning in IEEE 802.11 MAPC Networks," arXiv 2025

### Multi-AP Coordination
- Baiheng Chen et al., "An Experimental Study of Wi-Fi Joint Transmission With Multiple Openwifi Access Points," IEEE WCNC 2025
- Thijs et al., "Fine-Grained Coordinated OFDMA With Fiber Backhaul Enabled by openwifi and White Rabbit," Best paper award, ACM WiNTECH 2025

### Standards Contributions
- Target Wake Time survey: Shyam Krishnan Venkateswaran et al., "Target wake time in IEEE 802.11 WLANs: Survey, challenges, and opportunities," Computer Communications 2025

Sources: [doc/publications.md:19,28,33-37,39-40,66-67]()

---

## Configuration and Control

### Enabling MIMO Features

MIMO features are configured through the standard OpenWiFi control interfaces. See [sdrctl Control Utility](#4.1) for detailed register access methods.

### OFDMA Configuration

OFDMA features require both driver-level and FPGA-level configuration. The multi-user scheduler operates in the driver, coordinating with hardware resource allocation in the FPGA.

### Multi-AP Coordination Setup

Coordinated spatial reuse features require:
1. Multiple OpenWiFi AP devices on the same network
2. Precise time synchronization (PTP or White Rabbit)
3. Coordination controller software for centralized scheduling
4. Low-latency backhaul network for coordination messages

For detailed setup instructions for TSN synchronization infrastructure used in multi-AP coordination, see [TSN and Real-Time WiFi](#6.2).

Sources: [doc/publications.md:36,39,66-67]()
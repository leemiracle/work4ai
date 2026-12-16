<!-- source: DeepWiki mcp.deepwiki.com · repo open-sdr/openwifi · page 2 System Architecture · fetched 2026-11-19 -->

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


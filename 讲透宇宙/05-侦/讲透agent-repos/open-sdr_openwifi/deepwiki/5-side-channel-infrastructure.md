<!-- source: DeepWiki mcp.deepwiki.com · repo open-sdr/openwifi · page 5 Side Channel Infrastructure · fetched 2026-11-19 -->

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


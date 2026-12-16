<!-- source: DeepWiki mcp.deepwiki.com · repo open-sdr/openwifi · page 4 Configuration and Control · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo open-sdr/openwifi · page 6 Research Capabilities · fetched 2026-11-19 -->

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


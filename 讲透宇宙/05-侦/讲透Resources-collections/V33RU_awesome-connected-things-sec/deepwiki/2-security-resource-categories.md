<!-- source: DeepWiki mcp.deepwiki.com · repo V33RU/awesome-connected-things-sec · page 2 Security Resource Categories · fetched 2026-11-16 -->

# Security Resource Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the 13 top-level content categories in the `awesome-connected-things-sec` repository. Each category maps to a dedicated section in [README.md]() and links to one or more sub-pages in this wiki. The categories collectively cover the full attack surface of connected devices — from silicon to cloud.

For a high-level introduction to the repository itself, see page [1](#1). For the external curated list index, see page [3](#3). For contribution guidelines, see page [4](#4).

---

## Category Overview

The repository organizes 900+ external resources across 13 top-level sections, each defined as a `##`-level heading in [README.md:52-242]().

**Category summary table:**

| # | Category | README Anchor | Sub-pages | Key Sub-sections |
|---|----------|--------------|-----------|-----------------|
| 2.1 | Hardware Attacks | `#hardware-attacks` | [2.1](#2.1) | UART, JTAG, SWD, SPI, I2C, eMMC, TPM, Side-Channel, PCIe/DMA |
| 2.2 | Wireless Protocols | `#wireless-protocols` | [2.2](#2.2) | BLE, Zigbee, LoRa, Matter, Cellular, NFC/RFID, Wi-Fi, USB, UWB, TETRA |
| 2.3 | Firmware Security | `#firmware-security` | [2.3](#2.3) | Extraction, Static Analysis, Emulation, RTOS, RE Tools, Secure Boot, UEFI |
| 2.4 | Network and Web Protocols | `#network-and-web-protocols` | [2.4](#2.4) | MQTT, CoAP, IoT Protocols Overview |
| 2.5 | Cloud and Backend Security | `#cloud-and-backend-security` | [2.5](#2.5) | AWS IoT, Firebase/Cloud Misconfigs |
| 2.6 | Mobile Application Security | `#mobile-application-security` | [2.6](#2.6) | Android, Android Kernel, Android Scudo, iOS |
| 2.7 | Industrial and Automotive | `#industrial-and-automotive` | [2.7](#2.7), [2.7.1](#2.7.1), [2.7.2](#2.7.2) | ICS/SCADA, Automotive Security, EV Chargers |
| 2.8 | Payment Systems | `#payment-systems` | [2.8](#2.8) | ATM Hacking, Payment Village |
| 2.9 | Tools and Utilities | `#tools` | [2.9](#2.9) | Hardware Tools, Software Tools, Fuzzing, Pentesting OSes, Search Engines |
| 2.10 | Defensive Security | `#defensive-security` | [2.10](#2.10) | Threat Modeling (STRIDE), Secure Development, Incident Response |
| 2.11 | Learning Resources | `#learning-resources` | [2.11](#2.11) | Training, Cheatsheets, YouTube, Books |
| 2.12 | Labs and CTFs | `#labs-and-ctfs` | [2.12](#2.12) | Vulnerable Apps, CTF Competitions, Lab Setup |
| 2.13 | Research and Community | `#research-and-community` | [2.13](#2.13) | Blogs, Communities, Device Research, TrustZone, Pwn2Own |

Sources: [README.md:52-242]()

---

## Structural Map

The diagram below maps the 13 categories to their immediate sub-sections as they appear in [README.md]().

**README.md Category Structure**

```mermaid
graph TD
    README["README.md\n## sections (13 categories)"]

    README --> HW["## Hardware Attacks\n#hardware-attacks"]
    README --> WP["## Wireless Protocols\n#wireless-protocols"]
    README --> FW["## Firmware Security\n#firmware-security"]
    README --> NW["## Network and Web Protocols\n#network-and-web-protocols"]
    README --> CL["## Cloud and Backend Security\n#cloud-and-backend-security"]
    README --> MB["## Mobile Application Security\n#mobile-application-security"]
    README --> IA["## Industrial and Automotive\n#industrial-and-automotive"]
    README --> PAY["## Payment Systems\n#payment-systems"]
    README --> TL["## Tools\n#tools"]
    README --> DEF["## Defensive Security\n#defensive-security"]
    README --> LR["## Learning Resources\n#learning-resources"]
    README --> LAB["## Labs and CTFs\n#labs-and-ctfs"]
    README --> RC["## Research and Community\n#research-and-community"]

    HW --> HW1["### Fundamentals\n### Interface Attacks\n### Memory Extraction\n### Side-Channel and Fault Injection\n### PCIe and DMA Attacks"]
    WP --> WP1["### RF Fundamentals\n### Bluetooth / BLE\n### Zigbee / Z-Wave\n### LoRa / LoRaWAN\n### Matter / Thread\n### Cellular\n### NFC/RFID\n### DECT / Wi-Fi / USB / UWB / TETRA"]
    FW --> FW1["### Fundamentals\n### Extraction\n### Static Analysis Tools\n### Dynamic Analysis and Emulation\n### OTA Update Security\n### RTOS Security\n### Reverse Engineering Tools\n### ARM Exploitation\n### Secure Boot\n### UEFI Security\n### Router Firmware Analysis"]
    NW --> NW1["### MQTT\n### CoAP\n### IoT Protocols Overview"]
    CL --> CL1["### AWS IoT Security\n### Firebase / Cloud Misconfigurations"]
    MB --> MB1["### Android\n### iOS"]
    IA --> IA1["### ICS/SCADA\n### Automotive Security\n### EV Chargers"]
    PAY --> PAY1["### ATM Hacking\n### Payment Village"]
    TL --> TL1["### Hardware Tools\n### Software Tools\n### Fuzzing Tools\n### Pentesting Operating Systems\n### Search Engines"]
    DEF --> DEF1["### Threat Modeling\n### Secure Development\n### Incident Response"]
    LR --> LR1["### Training Platforms\n### Cheatsheets\n### Vulnerability Guides\n### YouTube Channels\n### Books"]
    LAB --> LAB1["### Vulnerable Applications\n### CTF Competitions\n### Continuous Learning Platforms\n### Lab Setup"]
    RC --> RC1["### Technical Research\n### Blogs\n### Community Platforms\n### Villages\n### Device-Specific Research\n### TrustZone and TEE Research\n### Pwn2Own Research"]
```

Sources: [README.md:52-242]()

---

## Cross-Category Relationship Model

The categories are not independent — resources in one category often depend on or lead into another. The diagram below shows the primary dependency and flow relationships between categories.

**Inter-Category Flow for a Device Security Assessment**

```mermaid
flowchart LR
    HW["2.1 Hardware Attacks\nUART/JTAG/SWD/SPI/eMMC"]
    FW["2.3 Firmware Security\nExtraction / RE / Emulation"]
    WP["2.2 Wireless Protocols\nBLE/Zigbee/LoRa/Wi-Fi"]
    NW["2.4 Network Protocols\nMQTT/CoAP"]
    CL["2.5 Cloud Backend\nAWS IoT/Firebase"]
    MB["2.6 Mobile Apps\nAndroid/iOS"]
    IA["2.7 Industrial/Automotive\nICS/SCADA/CAN/EV"]
    PAY["2.8 Payment Systems\nATM/POS"]
    TL["2.9 Tools\nHW tools/SW tools/Fuzzing"]
    DEF["2.10 Defensive Security\nSTRIDE/OWASP IoT/IR"]
    LR["2.11 Learning Resources\nBooks/Training/YouTube"]
    LAB["2.12 Labs and CTFs\nDVID/IoTGoat/BLE CTF"]
    RC["2.13 Research and Community\nBlogs/Villages/Pwn2Own"]

    HW -->|"physical access\nyields firmware"| FW
    FW -->|"binary reveals\nprotocol logic"| NW
    FW -->|"binary reveals\nwireless stack"| WP
    NW -->|"device talks to"| CL
    MB -->|"companion app\ntalks to"| CL
    MB -->|"app controls device\nvia BLE/Wi-Fi"| WP
    IA -->|"OT devices run"| FW
    IA -->|"OT networks use"| NW
    PAY -->|"terminals run"| FW
    TL -->|"enables all attack\ncategories"| HW
    TL -->|"enables all attack\ncategories"| WP
    TL -->|"enables all attack\ncategories"| FW
    DEF -->|"mitigates risks\nfound in"| HW
    DEF -->|"mitigates risks\nfound in"| FW
    DEF -->|"mitigates risks\nfound in"| NW
    LR -->|"supports skill\ndevelopment for"| LAB
    LAB -->|"practical training\nfor"| RC
    RC -->|"advances knowledge\nacross"| HW
```

Sources: [README.md:244-1620]()

---

## Category Descriptions

### 2.1 — Hardware Attacks

Covers physical attacks on device hardware. Resources are organized around debug interfaces that expose device internals: `UART`, `JTAG`, `SWD`, `SPI`, and `I2C`. Also includes memory extraction via `eMMC`, TPM security, and advanced attack classes: side-channel analysis (power analysis, EM), glitching/fault injection, and PCIe/DMA attacks.

The canonical hardware compromise path referenced in the repository's own animated tagline is: `UART → JTAG → SWD → Firmware → Root`.

See page [2.1](#2.1) for full detail.

Sources: [README.md:244-362]()

---

### 2.2 — Wireless Protocols

Covers RF fundamentals and the security of every major wireless protocol used by connected devices. Sub-sections map to distinct protocol families:

| Protocol | README sub-section anchor |
|----------|--------------------------|
| Bluetooth / BLE | `#bluetooth--ble` |
| Zigbee / Z-Wave | `#zigbee--z-wave` |
| LoRa / LoRaWAN | `#lora--lorawan` |
| Matter / Thread | `#matter--thread` |
| Cellular (GSM/LTE/5G) | `#cellular-gsmlte5g` |
| NFC / RFID | `#nfcrfid` |
| DECT | `#dect-digital-enhanced-cordless-telecommunications` |
| Wi-Fi | `#wi-fi` |
| USB | `#usb` |
| UWB | `#uwb-ultra-wideband` |
| TETRA | `#tetra` |

See page [2.2](#2.2) for full detail.

Sources: [README.md:364-614]()

---

### 2.3 — Firmware Security

The largest category. Covers the full firmware lifecycle from extraction to exploitation. Key tool families referenced:

- **Static analysis**: `EMBA`, `FACT_core`, `binwalk` (v3), `firmwalker`, `unblob`, `Checksec.sh`
- **Dynamic analysis / emulation**: `firmadyne`, `firmAE`, `QEMU`, `qiling`, `unicorn-engine`, `avatar2`, `FirmWire`
- **Reverse engineering**: `ghidra`, `IDA Pro`, `radare2`, `cutter`, `Binary Ninja`, `frida`, `angr`
- **RTOS**: Zephyr RTOS, FreeRTOS
- **Secure boot bypass** sub-section covers ESP32, Amlogic, Silicon Labs, Google Nest Hub, and others

See page [2.3](#2.3) for full detail.

Sources: [README.md:617-872]()

---

### 2.4 — Network and Web Protocols

Covers IoT application-layer protocol security. Sub-sections:

- **MQTT**: fundamentals, exploitation (broker misconfigs, CVEs), tools (`Mosquitto`, `MQTT Explorer`, `mqtt-pwn`), and malware use of MQTT for C2 (WailingCrab)
- **CoAP**: RFC specifications, security tooling (`libcoap`, `Copper`, `Scapy CoAP Plugin`), and research
- **IoT Protocols Overview**: general OWASP and industry references

See page [2.4](#2.4) for full detail.

Sources: [README.md:873-964]()

---

### 2.5 — Cloud and Backend Security

Covers cloud infrastructure as it relates to connected device backends:

- **AWS IoT**: pentesting methodology, tools (`Pacu`, `ScoutSuite`, `Prowler`, `CloudFox`, `S3Scanner`)
- **Firebase / Cloud Misconfigurations**: misconfigured database exposure, security rules testing

See page [2.5](#2.5) for full detail.

Sources: [README.md:965-1000]()

---

### 2.6 — Mobile Application Security

Covers companion and management app security for connected devices:

- **Android**: reverse engineering (`AndroidAppRE`), kernel exploitation (CVE-2023-20938, Qualcomm TrustZone), and the `Scudo` hardened allocator
- **iOS**: pentesting guide, OWASP MSTG, kernel exploit primitives, and USB Restricted Mode bypass (CVE-2025-24200)

See page [2.6](#2.6) for full detail.

Sources: [README.md:1002-1045]()

---

### 2.7 — Industrial and Automotive

Parent category for three distinct but related sub-domains, each with a dedicated sub-page:

| Sub-domain | README anchor | Dedicated doc | Wiki page |
|------------|--------------|---------------|-----------|
| ICS/SCADA | `#icsscada` | `docs/ICS/Industrial-Control-Systems.md` | [2.7.1](#2.7.1) |
| Automotive Security | `#automotive-security` | `docs/Automotive/automotive-security.md` | [2.7.2](#2.7.2) |
| EV Chargers | `#ev-chargers` | *(inline in README)* | [2.7](#2.7) |

The ICS and Automotive sections each have dedicated long-form documents in `docs/`. The README entries for these sections serve as entry points that link out to those files.

See pages [2.7](#2.7), [2.7.1](#2.7.1), and [2.7.2](#2.7.2) for full detail.

Sources: [README.md:1046-1079]()

---

### 2.8 — Payment Systems

Covers security research on payment infrastructure hardware and communities:

- **ATM Hacking**: classic talks (Barnaby Jack jackpotting), modern ATM pentest methodologies
- **Payment Village**: `paymentvillage.org` — DEF CON-affiliated community

See page [2.8](#2.8) for full detail.

Sources: [README.md:1081-1094]()

---

### 2.9 — Tools and Utilities

A curated tooling reference organized by function:

| Sub-section | Key items |
|-------------|-----------|
| Hardware Tools (multi-purpose) | `Bus Pirate`, `JTAGulator`, `Flipper Zero`, `HackRF`, `RTL-SDR`, `Saleae` logic analyzer |
| Debug Adapters | `ST-Link`, `Segger J-Link`, `Black Magic Probe` |
| Software / Exploitation Frameworks | `BlueSploit`, `RouterSploit`, `Expliot`, `PENIOT`, `Firmware Analysis Toolkit (FAT)` |
| Fuzzing Tools | `AFL++`, `Boofuzz`, `Syzkaller`, `LibAFL`, `FIRM-AFL` |
| Pentesting OSes | `AttifyOS`, `EmbedOS`, `Dragon OS`, `Sigint OS` |
| Search Engines | `Shodan`, `Censys`, `ZoomEye`, `BinaryEdge`, `FCC ID Database` |

See page [2.9](#2.9) for full detail.

Sources: [README.md:1096-1218]()

---

### 2.10 — Defensive Security

Covers threat mitigation and secure development for connected device environments:

- **Threat Modeling**: STRIDE framework, IoT-specific STRIDE applications (smart home, healthcare, agriculture)
- **Secure Development**: `OWASP IoT Top 10`, `ETSI EN 303 645`, `NIST IoT Cybersecurity Framework`, compiler hardening, Linux hardening, Docker hardening
- **Incident Response**: IoT forensics, embedded device forensics

See page [2.10](#2.10) for full detail.

Sources: [README.md:1219-1263]()

---

### 2.11 — Learning Resources

Structured set of learning materials organized by format:

| Format | Examples |
|--------|----------|
| Training platforms | `OpenSecurityTraining2`, `cryptopals` |
| Cheatsheets | `hw_hacking_cheatsheet`, `PentestHardware`, `nmap_tutorial` |
| YouTube channels | Joe Grand, LiveOverflow, EEVBlog, Ghidra Ninja, Binary Adventure |
| Books | *The Hardware Hacking Handbook*, *Practical IoT Hacking*, *Practical Binary Analysis*, *Fuzzing Against the Machine* |
| Vulnerability guides | `OWASP IoT Top 10 2018 Mapping`, `IOT_Vul` CVE/PoC list |

See page [2.11](#2.11) for full detail.

Sources: [README.md:1265-1365]()

---

### 2.12 — Labs and CTFs

Hands-on practice environments:

| Type | Examples |
|------|---------|
| Vulnerable IoT apps | `DVID`, `IoTGoat`, `DVRF`, `IoT-vulhub` |
| BLE / Wireless labs | `BLE CTF`, `Microcorruption` |
| Hardware CTFs | `RHme-2016`, `RHme-2017`, `Damn Vulnerable Safe` |
| Industrial labs | `Damn Vulnerable Chemical Process`, `Damn Vulnerable SS7 Network` |
| ARM CTFs | `ARM-X CTF`, `Azeria Labs ARM Challenges` |
| Continuous platforms | `Hack The Box`, `Root Me`, `CTFtime` |

See page [2.12](#2.12) for full detail.

Sources: [README.md:1366-1438]()

---

### 2.13 — Research and Community

Aggregates ongoing research outputs and community entry points:

- **Blogs**: 50+ security research blogs including `voidstarsec`, `wrongbaud`, `limitedresults`, `raelize.com`, `starlabs.sg`, `quarkslab.com`, `synacktiv.com`
- **Community platforms**: `IoTSecurity101` Telegram/Reddit/Discord, `Hardware Hacking Telegram`
- **Villages**: `IoT Village`, `RF Hackers`, `Car Hacking Village` (cross-reference to [2.7.2](#2.7.2)), `ICS Village` (cross-reference to [2.7.1](#2.7.1))
- **Device-specific research**: dedicated sub-sections for cameras, smart home, smart speakers, printers, drones, kitchen appliances, NAS devices, game consoles, phones/tablets
- **TrustZone and TEE Research**: ARM TrustZone, Samsung TrustZone, Qualcomm TrustZone
- **Pwn2Own Research**: SOHO, automotive, IoT Village writeups

See page [2.13](#2.13) for full detail.

Sources: [README.md:1440-1615]()

---

## Attack Surface Coverage Map

The diagram below maps the 13 categories to the connected device attack surface layers they address, using the terminology from [README.md]().

**Category-to-Attack-Surface Mapping**

```mermaid
graph LR
    subgraph "Physical Layer"
        HW["2.1 Hardware Attacks\nUART/JTAG/SWD/eMMC/TPM\nside-channel/glitching/DMA"]
    end

    subgraph "Firmware Layer"
        FW["2.3 Firmware Security\nbinwalk/FACT/firmadyne\nGhidra/IDA/Radare2\nSecureBoot/UEFI/RTOS"]
    end

    subgraph "Communication Layer"
        WP["2.2 Wireless Protocols\nBLE/Zigbee/LoRa/Wi-Fi\nCellular/NFC/TETRA/UWB"]
        NW["2.4 Network Protocols\nMQTT/CoAP"]
    end

    subgraph "Application/OS Layer"
        MB["2.6 Mobile Apps\nAndroid/iOS/Scudo"]
        FW
    end

    subgraph "Backend/Cloud Layer"
        CL["2.5 Cloud and Backend\nAWS IoT/Firebase"]
    end

    subgraph "Domain-Specific"
        IA["2.7 Industrial and Automotive\nICS-SCADA/CAN/EV chargers\ndocs/ICS/ docs/Automotive/"]
        PAY["2.8 Payment Systems\nATM/POS"]
    end

    subgraph "Support Categories"
        TL["2.9 Tools\nAttifyOS/RouterSploit/Shodan\nBus Pirate/HackRF/Flipper Zero"]
        DEF["2.10 Defensive Security\nSTRIDE/OWASP IoT Top 10\nETSI EN 303 645"]
        LR["2.11 Learning Resources\nBooks/YouTube/Training"]
        LAB["2.12 Labs and CTFs\nDVID/IoTGoat/BLE CTF"]
        RC["2.13 Research and Community\nBlogs/Villages/Pwn2Own"]
    end

    HW --> FW
    WP --> NW
    NW --> CL
    MB --> CL
    IA --> FW
    IA --> NW
    PAY --> FW
    TL -.->|"supports"| HW
    TL -.->|"supports"| WP
    TL -.->|"supports"| FW
    DEF -.->|"mitigates"| FW
    DEF -.->|"mitigates"| NW
    LR -.->|"teaches"| LAB
    RC -.->|"informs"| HW
    RC -.->|"informs"| FW
```

Sources: [README.md:52-242](), [README.md:244-1620]()

---


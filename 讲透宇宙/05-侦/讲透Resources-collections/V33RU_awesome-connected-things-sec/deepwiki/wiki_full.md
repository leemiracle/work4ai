# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/test.md](docs/test.md)

</details>



This page describes the purpose, scope, structure, and audience of the **awesome-connected-things-sec** repository. It covers the top-level organization of the project and how the main files relate to each other. For details on individual resource categories, see [Security Resource Categories](#2). For information about contributing, see [Contributing](#4). For the Jekyll site configuration, see [Site Configuration](#5).

---

## What This Repository Is

`awesome-connected-things-sec` is a community-maintained index of 900+ external security resources covering the full spectrum of "connected things" security: IoT devices, embedded systems, industrial control systems, and automotive platforms.

It follows the [awesome list](https://awesome.re) convention: a curated, categorized collection of links to external articles, tools, papers, GitHub repositories, conference talks, and books — rather than containing original code or tooling itself.

The repository's own tagline, visible in [README.md:18](), encodes the canonical hardware compromise path the collection is built around:

```
UART → JTAG → SWD → Firmware → Root
```

This progression — from physical debug port access to full device control — serves as the organizing metaphor for the hardware attack resources.

Sources: [README.md:1-19]()

---

## Primary Entry Point

The entire resource collection lives in a single file:

**`README.md`** — Contains all 900+ curated links organized under 13 top-level sections and their subsections. Every section uses GitHub Markdown anchors as navigation targets (e.g., `#hardware-attacks`, `#firmware-security`, `#tools`).

Two supplementary documents extend specific domains into standalone guides:

| File | Purpose |
|---|---|
| `docs/ICS/Industrial-Control-Systems.md` | Full ICS/SCADA security guide with attack history, CVEs, malware, and compliance standards |
| `docs/Automotive/automotive-security.md` | Automotive security guide covering car hacking history from 1990s through 2025 |
| `docs/awesome-collection.md` | Master index of 20+ other "awesome lists" across IoT, firmware, radio, automotive, and ICS domains |
| `CONTRIBUTING.md` | Fork-clone-branch-PR workflow and contribution guidelines |

The `docs/test.md` file mirrors the `README.md` navigation structure and appears to be a UI/theme experiment.

Sources: [README.md:1-50](), [docs/test.md:1-53]()

---

## Repository File Structure

**Repository file relationships**

```mermaid
graph TD
    README["README.md\n(Primary resource index,\n900+ links, 13 sections)"]
    ICS["docs/ICS/\nIndustrial-Control-Systems.md"]
    AUTO["docs/Automotive/\nautomotive-security.md"]
    AWESOME["docs/awesome-collection.md"]
    CONTRIB["CONTRIBUTING.md"]
    CONFIG["_config.yml\n(jekyll-theme-hacker)"]
    GH_CONFIG[".github/_config.yml\n(jekyll-theme-midnight)"]
    TEST["docs/test.md\n(UI experiment)"]

    README -->|"ICS badge link"| ICS
    README -->|"AUTO badge link"| AUTO
    README -->|"AWESOME badge link"| AWESOME
    README -->|"CONTRIBUTE badge link"| CONTRIB
    TEST -->|"mirrors navigation of"| README
    CONFIG -->|"renders"| README
    GH_CONFIG -->|"alternate theme for"| README
```

Sources: [README.md:24-28](), [docs/test.md:21-25](), [_config.yml](), [.github/_config.yml]()

---

## Content Organization

`README.md` organizes all resources into 13 top-level sections. Each section uses a `##` heading that doubles as an anchor target.

| # | Section Anchor | Domain |
|---|---|---|
| 1 | `#hardware-attacks` | UART, JTAG, SWD, SPI, I2C, eMMC, side-channel, PCIe/DMA |
| 2 | `#wireless-protocols` | BLE, Zigbee, Z-Wave, LoRa, Matter, Cellular, NFC, Wi-Fi, USB, UWB, TETRA |
| 3 | `#firmware-security` | Extraction, static/dynamic analysis, RTOS, RE tools, secure boot, UEFI |
| 4 | `#network-and-web-protocols` | MQTT, CoAP, IoT protocol overviews |
| 5 | `#cloud-and-backend-security` | AWS IoT, Firebase, cloud misconfiguration |
| 6 | `#mobile-application-security` | Android (kernel, Scudo allocator), iOS |
| 7 | `#industrial-and-automotive` | ICS/SCADA, Automotive/CAN, EV chargers |
| 8 | `#payment-systems` | ATM hacking, Payment Village |
| 9 | `#tools` | Hardware tools, software tools, fuzzing, pentesting OSes, search engines |
| 10 | `#defensive-security` | Threat modeling (STRIDE), secure development (OWASP IoT Top 10, ETSI EN 303 645), incident response |
| 11 | `#learning-resources` | Training platforms, cheatsheets, books, YouTube channels |
| 12 | `#labs-and-ctfs` | Vulnerable apps, CTF competitions, lab setups |
| 13 | `#research-and-community` | Blogs, research groups, device-specific research, researchers to follow |

Sources: [README.md:52-243]()

---

## Hardware Attack Progression

The repository's animated tagline in [README.md:18]() represents the primary hardware attack path its resources address. This is the sequence a researcher follows when physically compromising a device:

**Hardware compromise path encoded in README.md tagline**

```mermaid
flowchart LR
    UART["UART\n(serial console\nvia debug port)"]
    JTAG["JTAG\n(hardware debug\nbus for ICs)"]
    SWD["SWD\n(2-pin ARM\ndebug interface)"]
    FW["Firmware\n(extract, analyze,\nor modify)"]
    ROOT["Root\n(full device\ncontrol)"]

    UART -->|"physical access"| JTAG
    JTAG -->|"debug interface"| SWD
    SWD -->|"memory dump"| FW
    FW -->|"exploit or reflash"| ROOT
```

Sources: [README.md:18](), [README.md:244-362]()

---

## Dedicated Sub-Documents

Two sections in `README.md` — ICS/SCADA and Automotive — link out to full standalone guides rather than containing resources inline:

**`#icsscada`** at [README.md:1048-1058]() links to `docs/ICS/Industrial-Control-Systems.md`, which covers:
- Core components: SCADA, DCS, PLC, HMI, RTU
- Industrial protocols: Modbus, DNP3, OPC UA
- Historical attacks: Stuxnet, Ukraine power grid, Colonial Pipeline
- Malware: Triton/Trisis, Industroyer, INCONTROLLER, FrostyGoop
- Standards: NIST SP 800-82, ISA/IEC 62443

**`#automotive-security`** at [README.md:1059-1072]() links to `docs/Automotive/automotive-security.md`, which covers:
- History of car hacking (1990s–2025)
- Attack surfaces: OBD ports, CAN bus, telematics APIs
- Tools: ELM327, CANtact, python-can
- Standards: ISO/SAE 21434, UNECE WP.29 R155/R156

For full documentation of these sub-domains, see [ICS and SCADA Security](#2.7.1) and [Automotive Security](#2.7.2).

Sources: [README.md:1046-1078]()

---

## Audience

The repository is primarily aimed at:

- **Security researchers** investigating IoT and embedded device vulnerabilities
- **Penetration testers** working on connected device engagements
- **Firmware reverse engineers** analyzing device software
- **ICS/OT security professionals** assessing industrial environments
- **Students and learners** entering the hardware/embedded security field

The collection spans from introductory tutorials (e.g., "Intro to Hardware Hacking") to advanced exploit development writeups (e.g., Pwn2Own research, kernel exploits), making it suitable across experience levels.

Sources: [README.md:1-50](), [README.md:1265-1365]()

---

## Community

The project is associated with the **IoT Security Research Group (IOTSRG)**. Community channels are linked directly from the top of `README.md`:

| Platform | Link target |
|---|---|
| Telegram | `https://t.me/iotsrg` |
| Discord | `https://discord.gg/EH9dxT9` |
| Twitter | `https://twitter.com/v33riot` |
| LinkedIn | `www.linkedin.com/in/veeraiot` |

The repository is maintained by **Mr-IoT / v33ru** (primary maintainer) and **Mohammed Saqeeb Shariff / mdsaqeeb**. Community contribution is handled through a standard fork-PR workflow; see [Contributing](#4) for the full process.

Sources: [README.md:43-48](), [CONTRIBUTING.md]()

---

## Resource Category Map

**README.md section anchors mapped to content domains**

```mermaid
graph TD
    RM["README.md"]

    RM --> HW["#hardware-attacks\nUART, JTAG, SWD,\nSPI, I2C, eMMC,\nside-channel, PCIe"]
    RM --> WP["#wireless-protocols\nBLE, Zigbee, LoRa,\nMatter, GSM/LTE/5G,\nNFC, Wi-Fi, UWB"]
    RM --> FW["#firmware-security\nExtraction, EMBA, FACT,\nFirmadyne, QEMU, Ghidra,\nRTOS, secure boot"]
    RM --> NW["#network-and-web-protocols\nMQTT, CoAP"]
    RM --> CL["#cloud-and-backend-security\nAWS IoT, Firebase"]
    RM --> MB["#mobile-application-security\nAndroid, iOS"]
    RM --> IA["#industrial-and-automotive\nICS/SCADA, CAN,\nEV chargers"]
    RM --> PAY["#payment-systems\nATM hacking"]
    RM --> TL["#tools\nBus Pirate, HackRF,\nFlipper Zero, AttifyOS,\nShodan, AFL"]
    RM --> DEF["#defensive-security\nSTRIDE, OWASP IoT\nTop 10, ETSI EN 303 645"]
    RM --> LR["#learning-resources\nBooks, YouTube,\ntraining platforms"]
    RM --> LAB["#labs-and-ctfs\nDVID, IoTGoat,\nBLE CTF, RHme"]
    RM --> RC["#research-and-community\nBlogs, researchers,\ndevice-specific research"]

    IA -->|"links to"| ICS_DOC["docs/ICS/\nIndustrial-Control-Systems.md"]
    IA -->|"links to"| AUTO_DOC["docs/Automotive/\nautomotive-security.md"]
```

Sources: [README.md:52-243](), [README.md:1046-1078]()

---

# Page: Security Resource Categories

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

# Page: Hardware Attacks

# Hardware Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the hardware attack resource category in the `awesome-connected-things-sec` repository. It covers physical access techniques for compromising embedded and IoT devices: debug interface enumeration and exploitation (UART, JTAG, SWD, SPI, I2C, TPM), non-volatile memory extraction (eMMC), side-channel analysis (power analysis), fault injection (voltage/clock glitching), and bus-level attacks (PCIe/DMA).

This page does not cover firmware analysis performed after extraction — see [Firmware Security](#2.3) for that. For tools used during hardware attacks (Bus Pirate, JTAGulator, ChipWhisperer, etc.), see [Tools and Utilities](#2.9).

---

## Overview: The Hardware Attack Chain

The repository's canonical device compromise path is expressed in the animated tagline:

**`UART → JTAG → SWD → Firmware → Root`**

This represents the sequential escalation from physical debug interface discovery through to full device control.

**Diagram: Hardware Attack Progression**

```mermaid
flowchart LR
    P["Physical\nAccess\nto Device"] --> UART["UART\nSerial Console\nDebug Port"]
    P --> SPI["SPI\nFlash Memory\nInterface"]
    P --> I2C["I2C\nSensor/Config\nBus"]
    UART --> JTAG["JTAG\nHardware Debug\nBus"]
    JTAG --> SWD["SWD\n2-pin ARM\nDebug Interface"]
    SWD --> MEM["Memory\nDump via\nDebug Probe"]
    SPI --> MEM
    MEM --> FW["Firmware\nExtracted\nBinary"]
    FW --> ROOT["Root\nFull Device\nControl"]
    P --> SC["Side-Channel\nPower Analysis\nGlitching"]
    SC --> ROOT
    P --> DMA["PCIe/DMA\nDirect Memory\nAccess"]
    DMA --> ROOT
```

Sources: [README.md:244-361]()

---

## Fundamentals

The fundamentals section ([README.md:246-252]()) provides entry points for understanding hardware hacking methodology before targeting specific interfaces:

| Resource Type | Description |
|---|---|
| IoT hardware components | PCB layouts, SoC types, connectors used in typical IoT devices |
| Firmware dumping intro | First steps: physical access, identifying test points |
| Hardware toolkits | What physical tools are needed for analysis |
| Offensive exploitation | Moving from hardware access to code execution |

Key starting points from the repository:

- **Intro to Hardware Hacking - Dumping Your First Firmware** — practical first steps
- **Hardware Toolkits for IoT Security Analysis** (DEF CON NN slides) — equipment overview
- **Hardware Hacking for IoT Devices - Offensive IoT Exploitation** (InfoSec Institute) — methodology

Sources: [README.md:246-252]()

---

## Interface Attacks

### UART

UART (Universal Asynchronous Receiver/Transmitter) is the most commonly exposed debug interface on IoT devices. It typically provides a serial shell, often with root access, through unpopulated header pins on the PCB.

**Diagram: UART Attack Workflow**

```mermaid
flowchart TD
    PCB["PCB Inspection"] --> PINS["Identify Test Points\n(TX, RX, GND, VCC)"]
    PINS --> BAUD["Determine Baud Rate\n(common: 115200, 9600, 57600)"]
    BAUD --> CONNECT["Connect USB-UART Adapter\n(FTDI, CP2102)"]
    CONNECT --> TERMINAL["Open Serial Terminal\n(minicom, screen, picocom)"]
    TERMINAL --> SHELL["Observe Boot Output\nor Drop to Shell"]
    SHELL --> UBOOT["Interrupt U-Boot\nfor Firmware Extraction"]
```

Resources in the repository ([README.md:257-267]()):

| Resource | Focus |
|---|---|
| Reverse Engineering Serial Ports (devttys0) | Identifying TX/RX pins using oscilloscope or multimeter |
| Intro to Embedded RE: UART Discovery and Firmware Extraction via UBoot | U-Boot shell exploitation |
| Accessing and Dumping Firmware Through UART (CyberArk) | Full walkthrough on a real device |
| `UARTBruteForcer` (GitHub: FireFart) | Automated baud rate brute-forcing tool |
| `uart-exploiter` (GitHub: exploitsecurity.io) | Post-connection exploitation utility |

Sources: [README.md:256-267]()

---

### JTAG

JTAG (Joint Test Action Group, IEEE 1149.1) is a hardware debug standard that provides boundary-scan and full CPU debug access. It exposes a Test Access Port (TAP) with signals `TDI`, `TDO`, `TCK`, `TMS`, and optionally `TRST`.

**Diagram: JTAG Interface and Toolchain**

```mermaid
flowchart LR
    DEVICE["Target Device\n(TDI, TDO, TCK, TMS)"] --> PROBE["Debug Probe\n(Bus Pirate, J-Link,\nBlack Magic Probe)"]
    PROBE --> OPENOCD["OpenOCD\nOpen On-Chip Debugger"]
    OPENOCD --> GDB["GDB\nSource-Level Debugging"]
    OPENOCD --> DUMP["Memory Dump\nFirmware Extraction"]
    PROBE2["JTAGulator"] --> SCAN["Pin Identification\nfrom Unknown PCB"]
    SCAN --> DEVICE
```

Resources ([README.md:269-277]()):

| Resource | Notes |
|---|---|
| Hardware Hacking 101: Introduction to JTAG (River Loop Security) | Pin identification and TAP discovery |
| Bus Pirate JTAG Connections with OpenOCD (Kudelski) | Practical setup guide |
| Extracting Firmware from External Memory via JTAG (YouTube) | Video walkthrough |
| Hitchhacker's Guide to iPhone Lightning and JTAG Hacking (DEF CON 30) | Advanced case study |
| Debugging AVR Microcontrollers Through JTAG | AVR-specific workflow with Atmel-ICE and GDB |

Sources: [README.md:269-277]()

---

### SWD (Serial Wire Debug)

SWD is ARM's 2-pin alternative to JTAG, using `SWDIO` (data) and `SWDCLK` (clock). It is the dominant debug interface on ARM Cortex-M microcontrollers. Debug probes like ST-Link, J-Link, and Black Magic Probe support SWD natively.

Resources ([README.md:279-286]()):

| Resource | Notes |
|---|---|
| SWD Protocol Overview (HardBreak Wiki) | Protocol mechanics and attack surface |
| Unveiling Vulnerabilities: Exploring SWD Attack Surface (RedFox) | Practical attack scenarios |
| Introduction to ARM SWD Protocol (ARM docs) | Official protocol specification |
| `LibSWD` (GitHub: cederom) | Open-source SWD library for custom tooling |

Sources: [README.md:279-286]()

---

### SPI

SPI (Serial Peripheral Interface) is used to communicate with NOR and NAND flash chips that hold firmware. Direct chip access with a clip-on SOIC probe allows firmware extraction without desoldering.

**Diagram: SPI Flash Extraction**

```mermaid
flowchart LR
    CHIP["SPI Flash Chip\n(NOR/NAND)"] --> CLIP["SOIC-8 Clip\nor Direct Probing"]
    CLIP --> BUSPIRATE["Bus Pirate\nor Dedicated Programmer"]
    BUSPIRATE --> FLASHROM["flashrom\nor custom scripts"]
    FLASHROM --> BIN["raw firmware.bin"]
    BIN --> BINWALK["binwalk / unblob\n(Firmware Security workflow)"]
```

Notable resource: **TPM 2.0: Extracting Bitlocker Keys Through SPI** ([README.md:295]()) — demonstrates how SPI bus sniffing on the TPM interface can recover encryption keys.

Resources ([README.md:288-295]()):

| Resource | Notes |
|---|---|
| Hardware Hacking 101: Identifying and Dumping eMMC Flash (River Loop) | SPI and eMMC comparison |
| Dumping Firmware from Router Using Bus Pirate - SPI (IoT Pentest) | Step-by-step guide |
| Extracting Flash Memory over SPI (Akimbo Core) | Circuit-level explanation |
| Extracting Firmware from Embedded Devices (SPI NOR Flash) (YouTube) | Video demo |

Sources: [README.md:288-295]()

---

### I2C

I2C (Inter-Integrated Circuit) is a two-wire bus (`SDA`, `SCL`) used for sensors, EEPROMs, and configuration chips. While less commonly exploited than SPI or UART, it can expose configuration data and persistent secrets.

Resources ([README.md:297-303]()):

| Resource | Notes |
|---|---|
| IoT Security Part 16: Hardware Attack Surface I2C (Payatu) | Fundamentals and threat model |
| I2C Exploitation - HackTricks | Hands-on exploitation notes |
| Non-invasive I2C Hardware Trojan Attack Vector (PDF, HAL) | Academic treatment of I2C trojans |
| Hardware Hacking: I2C Injection with Bus Pirate (RockFish) | Injecting malicious I2C traffic |

Sources: [README.md:297-303]()

---

### TPM (Trusted Platform Module)

The TPM is a dedicated security chip that stores cryptographic keys. The repository includes resources on bypassing TPM protections, particularly by sniffing the SPI bus between the TPM and host CPU during boot.

Resources ([README.md:305-308]()):

| Resource | Notes |
|---|---|
| Introduction to TPM (Sergio Prado's blog) | Architecture and key storage overview |
| Trusted Platform Module Security Defeated in 30 Minutes (Ars Technica) | SPI bus sniffing to extract BitLocker keys |

Sources: [README.md:305-308]()

---

## Memory Extraction

### eMMC

eMMC (embedded MultiMediaCard) is NAND flash storage soldered directly to the PCB, used for OS and firmware storage in more capable devices. Extraction may require desoldering or using the eMMC's own debug/test modes.

The RPMB (Replay Protected Memory Block) partition within eMMC is a particularly sensitive region used for secure key storage.

Resources ([README.md:310-318]()):

| Resource | Notes |
|---|---|
| eMMC Protocol (Prodigy Techno) | Protocol fundamentals |
| RPMB: A Secret Place Inside the eMMC (Sergio Prado) | RPMB security properties and attack surface |
| eMMC Data Recovery from Damaged Smartphone (Dangerous Payload) | Physical recovery techniques |
| Unleash Your Smart-Home Devices: Vacuum Cleaning Robot Hacking (34C3) | Full device compromise via eMMC extraction |
| Hands-On IoT Hacking: Rapid7 at DEF CON 30 | Real-world eMMC extraction workshop |

Sources: [README.md:310-318]()

---

## Side-Channel and Fault Injection

Side-channel attacks exploit physical properties of a device (power consumption, electromagnetic emissions, timing) rather than logical vulnerabilities. Fault injection deliberately introduces hardware errors (voltage or clock glitches) to alter program execution.

**Diagram: Side-Channel and Fault Injection Taxonomy**

```mermaid
graph TD
    PHYS["Physical Attack\nSurface"] --> SC["Side-Channel\nAnalysis"]
    PHYS --> FI["Fault Injection"]
    SC --> SPA["Simple Power Analysis\n(SPA)"]
    SC --> DPA["Differential Power Analysis\n(DPA)"]
    SC --> EM["EM Analysis"]
    SC --> TIMING["Timing Analysis"]
    FI --> VG["Voltage Glitching\n(crowbar circuits)"]
    FI --> CG["Clock Glitching"]
    FI --> LASER["Laser Fault Injection"]
    FI --> NAND["NAND Glitching"]
    DPA --> CW["ChipWhisperer\nToolchain"]
    VG --> CW
    VG --> ICESTICK["iCEstick Glitcher"]
    VG --> STM32["STM32 Targets\n(SecGlitcher)"]
```

Sources: [README.md:320-353]()

---

### Fundamentals

Resources ([README.md:322-326]()):

| Resource | Notes |
|---|---|
| Side Channel Attacks - Yifan Lu | Introductory overview |
| Attacks on Implementations of Secure Systems (GitHub: Yossioren) | Course textbook / lecture notes |
| Fuzzing, Binary Analysis, IoT Security Collection (GitHub: 0xricksanchez) | Paper collection including side-channel research |

Sources: [README.md:322-326]()

---

### Glitching Attacks

Voltage glitching injects a brief power disruption to cause CPU errors — skipping instructions, disabling security checks, or corrupting register state. Clock glitching achieves similar effects by manipulating the system clock.

Resources ([README.md:328-339]()):

| Resource | Target / Technique |
|---|---|
| NAND Glitching Attack on Wink Hub | NAND chip-level glitch for root access |
| Voltage Glitching with Crowbars Tutorial (NewAE Wiki) | `CW305` board, crowbar circuit |
| Voltage Glitching Attack using iCEstick Glitcher (YouTube) | FPGA-based glitching |
| FPGA Glitching and Side Channel Attacks - Samy Kamkar (YouTube) | FPGA tooling, accessible intro |
| Hardware Power Glitch Attack - rhme2 (YouTube) | CTF challenge walkthrough |
| Keys in Flash - Glitching AES Keys from Arduino | Extracting AES keys via voltage fault |
| Implementing Practical Electrical Glitching Attacks (Black Hat EU 2015) | Methodology paper |
| How to Voltage Fault Injection (Synacktiv) | Step-by-step practical guide |
| SecGlitcher Part 1 - STM32 Microcontrollers (SEC Consult) | Reproducible glitching on `STM32` |
| STM32L05 Voltage Glitching (SySS) | Target-specific analysis |

Sources: [README.md:328-339]()

---

### Power Analysis

Power analysis measures fluctuations in current draw during cryptographic operations to recover secret keys.

Resources ([README.md:341-345]()):

| Resource | Notes |
|---|---|
| Breaking AES with ChipWhisperer (YouTube) | Differential power analysis (DPA) demonstration |
| ChipWhisperer Wiki (NewAE) | Full documentation for the `ChipWhisperer` toolchain |
| Rowhammer Bit Flips to Steal Crypto Keys (Ars Technica) | DRAM-level fault induction leading to key recovery |

The **ChipWhisperer** platform is the primary open-source hardware and software ecosystem referenced for both power analysis and voltage glitching.

Sources: [README.md:341-345]()

---

### Other Microcontrollers

Resources targeting specific SoCs and bootrom extraction ([README.md:347-353]()):

| Resource | Target |
|---|---|
| Dumping the Amlogic A113X Bootrom (haxx.in) | Amlogic A113X bootrom extraction |
| Retreading The AMLogic A113X TrustZone Exploit Process | TrustZone on Amlogic |
| Reverse Engineering an Unknown Microcontroller (dmitry.gr) | Undocumented MCU reverse engineering |
| Hacking Microcontroller Firmware Through a USB (Kaspersky) | USB-based firmware access |
| There's A Hole In Your SoC: Glitching The MediaTek BootROM (NCC Group) | `MediaTek` bootrom via glitching |

Sources: [README.md:347-353]()

---

## PCIe and DMA Attacks

PCIe (Peripheral Component Interconnect Express) allows DMA (Direct Memory Access), which peripherals can use to read and write system RAM without CPU involvement. A malicious or compromised PCIe device can bypass OS-level memory protections.

Resources ([README.md:355-359]()):

| Resource | Notes |
|---|---|
| A Practical Tutorial on PCIe for Total Beginners on Windows - Part 1 | PCIe architecture basics for security researchers |
| A Practical Tutorial on PCIe for Total Beginners on Windows - Part 2 | DMA, MMIO, and TLP (Transaction Layer Packets) |
| PCIe DMA Attack against a Secured Jetson Nano (CVE-2022-21819) | Real-world CVE: DMA attack bypassing IOMMU on Nvidia Jetson Nano |

**CVE-2022-21819** is the only specific CVE cited in this section, covering a DMA attack path on a secured Jetson Nano platform.

Sources: [README.md:355-359]()

---

## Interface Comparison

| Interface | Pins | Primary Use | Typical Attack Goal |
|---|---|---|---|
| UART | TX, RX, GND | Serial debug console | Shell access, U-Boot interrupt |
| JTAG | TDI, TDO, TCK, TMS, TRST | Full CPU debug | Memory dump, breakpoints, firmware extraction |
| SWD | SWDIO, SWDCLK | ARM Cortex-M debug | Same as JTAG, 2-pin form factor |
| SPI | MOSI, MISO, CLK, CS | Flash memory bus | Firmware read/write |
| I2C | SDA, SCL | Sensor/EEPROM bus | Config data, persistent secrets |
| TPM (via SPI) | SPI bus to host | Trusted key storage | Bitlocker key extraction via bus sniffing |
| eMMC | Multiple (CMD, CLK, D0–D7) | Main storage | Full OS/firmware extraction |

Sources: [README.md:254-318]()

---

## Toolchain Summary

**Diagram: Hardware Attack Tools Mapped to Interfaces**

```mermaid
graph LR
    subgraph "Debug Probes"
        BP["Bus Pirate"]
        JLINK["Segger J-Link"]
        STLINK["ST-Link"]
        BMP["Black Magic Probe"]
    end
    subgraph "Identification"
        JTAGULATOR["JTAGulator"]
        LOGIC["Saleae Logic Analyzer"]
    end
    subgraph "Side-Channel / Glitch"
        CW["ChipWhisperer\n(NewAE)"]
        ICESTICK["iCEstick\nGlitcher"]
        FPGA["FPGA-based\nGlitcher"]
    end
    subgraph "Interfaces"
        UART_IF["UART"]
        JTAG_IF["JTAG"]
        SWD_IF["SWD"]
        SPI_IF["SPI"]
        I2C_IF["I2C"]
    end
    BP --> UART_IF
    BP --> JTAG_IF
    BP --> SPI_IF
    BP --> I2C_IF
    JLINK --> JTAG_IF
    JLINK --> SWD_IF
    STLINK --> SWD_IF
    BMP --> SWD_IF
    BMP --> JTAG_IF
    JTAGULATOR --> JTAG_IF
    LOGIC --> UART_IF
    LOGIC --> SPI_IF
    LOGIC --> I2C_IF
    CW --> SCA["Power Analysis\nVoltage Glitching"]
    ICESTICK --> SCA
    FPGA --> SCA
```

Sources: [README.md:1096-1118](), [README.md:341-345](), [README.md:328-339]()

---

## Related Pages

- For firmware analysis after extraction: see [Firmware Security](#2.3)
- For hardware tools (Bus Pirate, JTAGulator, ChipWhisperer, J-Link): see [Tools and Utilities](#2.9)
- For hardware CTF challenges and lab environments: see [Labs and CTFs](#2.12)
- For books on hardware hacking: see [Learning Resources](#2.11)
- For ICS/SCADA physical hardware security: see [ICS and SCADA Security](#2.7.1)

---

# Page: Wireless Protocols

# Wireless Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Wireless Protocols** resource category in the `awesome-connected-things-sec` repository ([README.md:364-613]()). It covers RF fundamentals, protocol-specific security research, named vulnerability families, exploitation techniques, and testing tools for twelve wireless and short-range protocol families used in IoT and embedded systems.

For network and application-layer IoT protocol security (MQTT, CoAP), see [Network and Web Protocols](#2.4). For physical hardware debug interface attacks (UART, JTAG, SPI, I2C), see [Hardware Attacks](#2.1). For standalone RF testing hardware such as `HackRF`, `RTL-SDR`, and Flipper Zero, see [Tools and Utilities](#2.9).

---

## Protocol Reference

| Protocol | Frequency Band | Range | Primary IoT Use | Key Attack Vectors |
|---|---|---|---|---|
| Bluetooth Classic | 2.4 GHz | 10–100 m | Audio, file transfer | LMP implementation bugs (BrakTooth) |
| BLE | 2.4 GHz | 10–100 m | Sensors, locks, wearables | GATT access control, legacy pairing, relay |
| Zigbee | 2.4 / 868 / 915 MHz | 10–100 m | Smart home mesh | Network key theft, selective jamming |
| Z-Wave | 868 / 915 MHz | ~30 m | Home automation | S0 key extraction, replay |
| LoRa / LoRaWAN | 433 / 868 / 915 MHz | km-scale | Wide-area LPWAN sensors | Session key cracking, frame counter replay |
| Matter / Thread | 2.4 GHz (802.15.4) | 10–100 m | Smart home interop | Commissioning trust model abuse |
| GSM | 850–1900 MHz | km-scale | Legacy cellular | Rogue BTS, IMSI catching |
| LTE | 700–2700 MHz | km-scale | Mobile broadband | ALTER layer-2 MitM, traffic interception |
| 5G NR | Sub-6 GHz / mmWave | varies | Next-gen mobile | Baseband fuzzing (5Ghoul) |
| NFC / RFID | 13.56 MHz / varies | <10 cm (NFC) | Access control, payments | Relay, cloning, EMV attacks |
| DECT | 1.88–1.9 GHz | ~50 m | Cordless telephony | Unencrypted traffic interception |
| Wi-Fi (802.11) | 2.4 / 5 GHz | ~100 m | LAN access | Frame injection, chipset driver RCE |
| USB | Wired | N/A | Peripheral bus | BadUSB, HID spoofing |
| UWB | 3.1–10.6 GHz | 10–100 m | Precision ranging / RTLS | Spoofing, replay |
| TETRA | 380–400 MHz | km-scale | Public safety radio | TEA1 cipher weakness, interception |

Sources: [README.md:364-613]()

---

## Section Structure

**Diagram: Wireless Protocols Section Hierarchy in README.md**

```mermaid
graph TD
    WP["Wireless Protocols"]

    WP --> RF["RF Fundamentals"]
    WP --> BT["Bluetooth / BLE"]
    WP --> ZB["Zigbee / Z-Wave"]
    WP --> LR["LoRa / LoRaWAN"]
    WP --> MT["Matter / Thread"]
    WP --> CELL["Cellular GSM/LTE/5G"]
    WP --> NFC["NFC / RFID"]
    WP --> DECT["DECT"]
    WP --> WIFI["Wi-Fi"]
    WP --> USB["USB"]
    WP --> UWB["UWB"]
    WP --> TETRA["TETRA"]

    BT --> BT1["Fundamentals"]
    BT --> BT2["Exploitation Techniques"]
    BT --> BT3["Vulnerability Research"]
    BT --> BT4["Conference Talks"]
    BT --> BT5["Tools - Software"]
    BT --> BT6["Tools - Hardware"]
    BT --> BT7["Case Study: Coffee Machines"]

    ZB --> ZB1["Fundamentals"]
    ZB --> ZB2["Exploitation"]
    ZB --> ZB3["Tools - Software"]
    ZB --> ZB4["Tools - Hardware"]

    LR --> LR1["Fundamentals"]
    LR --> LR2["Exploitation"]
    LR --> LR3["Tools"]

    MT --> MT1["Fundamentals"]
    MT --> MT2["Security Research"]

    CELL --> C1["Fundamentals"]
    CELL --> C2["Exploitation"]
    CELL --> C3["Tools"]

    WIFI --> W1["Protocol Vulnerabilities"]
    WIFI --> W2["Exploitation"]
    WIFI --> W3["Reverse Engineering WiFi"]
```

Sources: [README.md:69-104]()

---

## RF Fundamentals

[README.md:366-378]() provides foundational SDR and radio knowledge applicable across all protocol work in this category.

**Key resources:**

- **Complete SDR Course**: Michael Ossmann's SDR course using `HackRF` hardware (Great Scott Gadgets)
- **`SDR-Notes`** (`notpike/SDR-Notes`): Overview of radio IoT protocols with practical notes
- **GNU Radio**: Introduction to GNU Radio Companion (GRC) and flow graph creation
- **RTL-SDR**: Analyzing 433 MHz transmitters, frequency scanning with `freqwatch`, replay attacks via `rpitx` on Raspberry Pi
- **Signal reversal**: Reversing unknown RF signals — documented with a car key fob signal as a worked example
- **CTF**: GRCON 2021 Capture the Signal challenge write-up

SDR skills introduced here are directly applied to LoRa signal analysis, Zigbee packet capture with USRP, and cellular protocol research in subsequent sub-sections.

Sources: [README.md:366-378]()

---

## Bluetooth / BLE

The largest sub-section in Wireless Protocols. Bluetooth Classic and BLE share the 2.4 GHz band and many baseband/HCI attack surfaces, while GATT-layer attacks are BLE-specific.

Sources: [README.md:379-458]()

### Protocol Variants

| Variant | Stack Layer of Interest | Typical Test Target |
|---|---|---|
| Bluetooth Classic | LMP (Link Manager Protocol) | Headsets, speakers, automotive |
| BLE | GATT / ATT characteristics | Smart locks, wearables, sensors |
| Both | HCI, baseband, SoC firmware | Kernel drivers, embedded SoC chips |

### Named Vulnerability Research

The repository documents six named Bluetooth vulnerability families:

| Vulnerability | Scope | CVE(s) | PoC / Tool |
|---|---|---|---|
| **SweynTooth** | BLE SoC firmware bugs across 11+ vendors | Multiple | `sweyntooth_bluetooth_low_energy_attacks` |
| **BrakTooth** | Bluetooth Classic LMP crashes and RCE | Multiple | `braktooth_esp32_bluetooth_classic_attacks` |
| **BLUFFS** | Forward/future secrecy bypass | CVE-2023-24023 | `francozappa/bluffs` |
| **BleedingTooth** | Linux kernel Bluetooth zero-click RCE | Multiple | Google Project Zero PoC |
| **NorEC** | BLE encryption stripped via Nordic nRF SDK bug | CVE-2020-15509 | — |
| **AirDrop Leak** | BLE advertisement sniffing from Apple devices | — | `hexway/apple_bleee` |

Sources: [README.md:406-415]()

### Exploitation Patterns

- **GATT characteristic abuse**: Unauthenticated read/write to GATT characteristics. Documented targets include August Smart Lock, MiBand 3, BLE-controlled massagers, and MojoBox.
- **BLE MitM proxy**: `GATTacker` and `BtleJuice` act as transparent BLE proxies, relaying and modifying traffic between a central and peripheral.
- **Relay attack**: Extending proximity beyond design intent. Documented against Tesla (NFC/BLE key) and generic BLE (`rollingpwn/BLE-Relay-Attack`).
- **Legacy pairing crack**: `crackle` recovers BLE session keys from captured exchanges when LE Legacy Just Works or OOB pairing was used.
- **Denial of Service**: Flipper Zero-based DoS against unusual BLE peripheral targets.
- **Smart lighting CVE**: CVE-2022-47758 — documented arbitrary control of BLE-connected smart bulbs.

Sources: [README.md:391-415]()

### Software Tools

**Diagram: BLE/Bluetooth Software Tool Ecosystem — Function Category to GitHub Project Name**

```mermaid
graph LR
    ENUM["Enumeration"]
    MITM["MitM / Proxy"]
    SNIFF["Sniffing"]
    EXPLOIT["Exploitation PoC"]
    CRACK["Crypto Attack"]

    ENUM --> bluing["bluing"]
    ENUM --> BlueToolkit["BlueToolkit"]
    ENUM --> hcitool["hcitool + bluez"]
    ENUM --> gattool["gatt-tool"]

    MITM --> btproxy["btproxy"]
    MITM --> BtleJuice["BtleJuice"]
    MITM --> GATTacker["GATTacker"]
    MITM --> bettercap["bettercap"]

    SNIFF --> BTLEjack["BTLEjack"]
    SNIFF --> ice9["ice9-bluetooth-sniffer"]
    SNIFF --> InternalBlue["InternalBlue"]
    SNIFF --> esp32sniffer["esp32_bluetooth_classic_sniffer"]

    EXPLOIT --> braktooth["braktooth_esp32_bluetooth_classic_attacks"]
    EXPLOIT --> sweyntooth["sweyntooth_bluetooth_low_energy_attacks"]
    EXPLOIT --> DEDSEC["DEDSEC_Bluetooth_exploit"]

    CRACK --> crackle["crackle"]
```

Sources: [README.md:422-438]()

### Hardware Tools

| Device | Role |
|---|---|
| `Ubertooth One` (`greatscottgadgets/ubertooth`) | Open-source Bluetooth Classic and BLE sniffing |
| `nRF52840 Dongle` | BLE development, scanning, and passive sniffing |
| `ESP32` | Platform for `braktooth` PoC and BLE testing |
| `CSR 4.0 Dongle` | General-purpose BLE host adapter |
| `Sena UD100` | Long-range USB Class 1 Bluetooth adapter |

Sources: [README.md:440-448]()

### Case Study: Hacking Bluetooth Coffee Machines

A three-part blog series (`grack.com`) documents full GATT reverse engineering and exploitation of a Bluetooth-controlled coffee machine, ending with triggering coffee brewing via a GitHub Actions CI workflow. It is included as a worked example of BLE GATT enumeration and characteristic abuse methodology.

Sources: [README.md:454-458]()

---

## Zigbee / Z-Wave

Zigbee (IEEE 802.15.4) and Z-Wave are low-power mesh protocols used in smart home devices. They share similar key-management threat models and are covered together.

### Security Issues

| Issue | Protocol | Detail |
|---|---|---|
| Network key exposure | Zigbee | A single network key is shared across all devices; compromise of one exposes all traffic |
| Touchlink attack | Zigbee (ZLL) | ZLL profile allows rogue commissioning via unauthenticated touchlink |
| Selective jamming | Zigbee | Reactive jamming using GNU Radio at sub-ms reaction time, documented by bastibl |
| S0 security weakness | Z-Wave | Legacy S0 mode uses a poorly derived network key; S2 is required for adequate security |
| Replay | Both | Insufficient frame counter enforcement allows captured frame replay |

Sources: [README.md:460-488]()

### Software Tools

**Diagram: Zigbee/Z-Wave Security Tasks to GitHub Project Names**

```mermaid
graph LR
    TASK["Zigbee / Z-Wave Security"]

    TASK --> CAP["Packet Capture"]
    TASK --> INJ["Injection / Replay"]
    TASK --> ANAL["Analysis"]
    TASK --> ATCK["Active Attack"]

    CAP --> Killerbee["Killerbee"]
    CAP --> zigbear["zigbear"]

    INJ --> Killerbee
    INJ --> ZigDiggity["ZigDiggity"]

    ANAL --> Zigator["Zigator"]
    ANAL --> Killerbee

    ATCK --> Z3sec["Z3sec"]
    ATCK --> ZigDiggity
```

| Tool | Repo | Primary Function |
|---|---|---|
| `Killerbee` | `riverloopsec/killerbee` | Packet capture, injection, and replay |
| `ZigDiggity` | `BishopFox/zigdiggity` | Zigbee security assessment framework |
| `Zigator` | `akestoridis/zigator` | Academic security analysis and visualization |
| `Z3sec` | `IoTsec/Z3sec` | ZLL touchlink commissioning attacks |
| `zigbear` | `philippnormann/zigbear` | Sniffing and injection |

### Hardware Tools

| Device | Role |
|---|---|
| `ApiMote` | RiverLoop Security's primary Zigbee capture platform; used with `Killerbee` |
| `RaspBee` | Raspberry Pi Zigbee shield (dresden elektronik) |
| `ATUSB IEEE 802.15.4` | USB 802.15.4 adapter (sysmocom) |
| `USRP` | SDR platform for GNU Radio-based Zigbee research |

Sources: [README.md:475-488]()

---

## LoRa / LoRaWAN

LoRa is Semtech's proprietary chirp-spread-spectrum physical layer; LoRaWAN is the MAC and network-layer protocol stack built on top. Deployed in LPWAN scenarios: smart metering, city infrastructure, agriculture sensors.

### Security Concerns

| Issue | Detail |
|---|---|
| Static ABP session keys | Activation By Personalization stores `NwkSKey` and `AppSKey` in device flash; physical extraction reveals keys |
| AppKey brute force | OTAA derives session keys from `AppKey`; a weak or leaked `AppKey` allows session reconstruction |
| Frame counter reset | LoRaWAN v1.0 replay protection relies on counters that reset on device reboot, enabling replay |
| Downlink injection | An attacker within RF range can inject downlink messages if session keys are known |

Sources: [README.md:490-513]()

### Tools

| Tool | Repo | Function |
|---|---|---|
| `LAF` | `IOActive/laf` | LoRaWAN Auditing Framework — session key analysis and attack scripting |
| `ChirpOTLE` | `seemoo-lab/chirpotle` | Security testing framework for LoRaWAN network assessments |
| `LoRa_Craft` | `PentHertz/LoRa_Craft` | LoRa packet interception and crafting |

Sources: [README.md:494-513]()

---

## Matter / Thread

Matter is an application-layer smart home interoperability standard (CSA). Thread is the IP-based IEEE 802.15.4 mesh networking layer it commonly runs over.

### Security Research Covered

- **NDSS 2024 paper**: "Security Vulnerabilities and Attack Scenarios in Smart Home with Matter" — systematic analysis of Matter attack surfaces
- **Nozomi Networks research**: "Trust Matters: Uncovering Vulnerabilities in the Matter Protocol" — documents vulnerabilities in the Matter commissioning and trust-establishment flow
- **Matter over Thread Security** (Sensereo): Analysis of the Thread border router as a fabric attack surface

The **Matter commissioning process** (PIN-based pairing with Device Attestation Certificate verification) is the primary security boundary. Flaws in commissioning allow rogue devices to join a fabric or steal control of existing devices.

Sources: [README.md:515-531]()

---

## Cellular (GSM / LTE / 5G)

Three mobile generations are covered, each with a distinct attack surface.

### GSM (2G)

- Rogue Base Transceiver Station (BTS) construction with `USRP B200` and OpenBTS or Osmocom
- IMSI catching via false base station
- A5/1 cipher weaknesses (still present in some regional deployments)

### LTE (4G)

- **ALTER attack** (`alter-attack.net`): Layer-2 MitM without breaking AES-128-CTR — allows DNS and URL redirection on active LTE connections
- **`LTESniffer`** (`SysSec-KAIST/LTESniffer`): Passive tool for sniffing both LTE uplink and downlink traffic

### 5G NR

- **`5ghoul-5g-nr-attacks`** (`asset-group/5ghoul-5g-nr-attacks`): Fuzzing framework that identified 14 vulnerabilities in 5G NR baseband implementations across Qualcomm and MediaTek chipsets, including DoS and downgrade attacks
- **CSN.1 exploitation** (`labs.taszk.io`): Exploiting ASN.1/CSN.1 parsing bugs in MediaTek baseband firmware

### SS7 / SIGTRAN

SS7 vulnerabilities affect call routing, SMS interception, and location tracking across all cellular generations:

- **`SigPloit`** (`SigPloiter/SigPloit`): SS7 / Diameter / GTP pentesting framework
- **`ss7MAPer`**: SS7 MAP attack toolkit
- Case study from nullcon 2017 SS7/SIGTRAN assessment included

Sources: [README.md:533-561]()

### Cellular Tools

| Tool | Repo | Protocol | Function |
|---|---|---|---|
| `SigPloit` | `SigPloiter/SigPloit` | SS7 / Diameter / GTP | Signaling exploitation framework |
| `LTESniffer` | `SysSec-KAIST/LTESniffer` | LTE | Passive uplink/downlink traffic capture |
| `5ghoul-5g-nr-attacks` | `asset-group/5ghoul-5g-nr-attacks` | 5G NR | Protocol fuzzing and attack PoC |
| `ss7MAPer` | — | SS7 | MAP protocol pentesting toolkit |
| `USRP B200` | Ettus Research | GSM / LTE / Multi | SDR hardware platform |

Sources: [README.md:533-561]()

---

## NFC / RFID

The NFC/RFID sub-section ([README.md:563-567]()) is intentionally brief and points to external curated resources:

- **`doegox/awesome-rfid-talks`**: Community-curated list of RFID and NFC security conference presentations
- **RFID Discord**: Community server for RFID/NFC security practitioners
- **SoK: Security of EMV Contactless Payment Systems** (arXiv:2504.12812): Academic systematization covering relay attacks, skimming, and cryptographic weaknesses in EMV contactless payments

NFC relay attacks are also documented in the BLE sub-section (NFC relay on Tesla Model Y, [README.md:405]()).

Sources: [README.md:563-567]()

---

## DECT

DECT (Digital Enhanced Cordless Telecommunications) operates at 1.88–1.9 GHz and is the standard for cordless landline phones.

The repository's coverage ([README.md:568-572]()) consists of three video resources:

1. Real-time interception of a DECT cordless telephone call
2. Eavesdropping on unencrypted DECT voice traffic
3. In-depth walkthrough of DECT frame structure and voice traffic decoding

The primary documented risk is that many deployed DECT handsets do not enable the protocol's optional encryption, leaving voice traffic trivially interceptable within RF range.

Sources: [README.md:568-572]()

---

## Wi-Fi

The Wi-Fi section ([README.md:576-600]()) covers three distinct areas: protocol-layer vulnerabilities, chipset driver exploitation, and Wi-Fi firmware reverse engineering.

### Protocol Vulnerabilities

| Research | Publication | Finding |
|---|---|---|
| Framing Frames | USENIX Security 2023 | Wi-Fi frame queue manipulation bypasses WPA2/WPA3 encryption |
| Wi-Fi ICMP Redirects | IEEE S&P 2023 | MitM on WPA networks without a rogue AP using ICMP redirect injection |
| WPAxFuzz | MDPI 2022 | Fuzzing Wi-Fi implementations for protocol conformance bugs |
| Mesh Network AC | CCS 2024 | Breaking access control in home wireless mesh networks |

Sources: [README.md:578-583]()

### Chipset Exploitation

Google Project Zero's three-part over-the-air series exploits the Broadcom Wi-Fi chipset (`bcmdhd` / `brcmfmac` driver) on Android and iOS, attacking the Wi-Fi firmware directly from RF:

- Parts 1 & 2: Broadcom `bcmdhd` on Android
- Part 3: Apple iOS Wi-Fi stack (`brcmfmac`)
- Quarkslab: Reverse engineering Broadcom wireless chipsets

Also covered:
- Qualcomm WLAN and modem over-the-air exploitation (Black Hat USA 2019)
- `CVE-2024-30078`: Windows Wi-Fi driver RCE
- MT02 Wi-Fi repeater rooted via SSID name injection (two-part series, 2025)

Sources: [README.md:585-594]()

### Reverse Engineering Wi-Fi Firmware

| Research | SoC Target | Output |
|---|---|---|
| `lupyuen.github.io` | RISC-V BL602 | Full Wi-Fi driver reverse-engineering documentation |
| Zeus UGent (part 1) | ESP32 | Open-source MAC layer derived from RE |
| Zeus UGent (part 2) | ESP32 | RX path RE; documented register maps |

The Zeus UGent ESP32 research produced a functional open-source replacement for portions of the proprietary ESP32 Wi-Fi MAC layer (`open-source-esp32-wifi-mac`).

Sources: [README.md:596-600]()

---

## USB

[README.md:601-605]() covers three resources:

| Resource | Key Topic |
|---|---|
| Hackaday USB-C intro for hackers | USB-C power delivery negotiation, SBU lines, USB4 security model |
| `cve-2024-0230` (`skysafe/reblog`) | Bluetooth-connected keyboard HID spoofing via

---

**Note: This wiki page content was truncated due to reaching the token limit.**

---

# Page: Firmware Security

# Firmware Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the firmware security resource category in the `awesome-connected-things-sec` repository. It covers the full lifecycle of firmware security work: extracting firmware from physical devices, analyzing it statically and dynamically, reverse engineering binaries, attacking the update and boot mechanisms, and studying RTOS environments.

This page focuses purely on firmware internals and binary analysis. For hardware-level extraction prerequisites (UART, JTAG, SWD, SPI), see [Hardware Attacks](#2.1). For network-facing attack surfaces after firmware compromise, see [Network and Web Protocols](#2.4). For lab environments to practice these techniques, see [Labs and CTFs](#2.12).

---

## Overview

Firmware security sits at the center of the device compromise path described by the repository's own tagline:

**Firmware Attack Lifecycle**

```mermaid
flowchart LR
    HW["Hardware Interface\n(UART / JTAG / SWD / SPI)"]
    EX["Firmware Extraction\n(binwalk / unblob / dd)"]
    SA["Static Analysis\n(EMBA / FACT / Firmwalker)"]
    DA["Dynamic Analysis\n(Firmadyne / FirmAE / QEMU)"]
    RE["Reverse Engineering\n(Ghidra / IDA Pro / Radare2)"]
    EXP["Exploitation\n(ROP chains / ARM exploit)"]
    ROOT["Root / Persistence"]

    HW --> EX
    EX --> SA
    SA --> RE
    EX --> DA
    DA --> RE
    RE --> EXP
    EXP --> ROOT
```

Sources: [README.md:617-872]()

---

## Sub-Category Map

The Firmware Security section of the repository organizes resources across these sub-categories:

| Sub-Category | Key Tools / Topics |
|---|---|
| Fundamentals | OWASP FSTM, ISVS |
| Extraction | SPI flash dump, UART/U-Boot, `binwalk` |
| Static Analysis | `EMBA`, `FACT`, `Binwalk v3`, `Firmwalker`, `unblob`, `Checksec.sh` |
| Dynamic Analysis & Emulation | `Firmadyne`, `FirmAE`, `QEMU`, `Qiling`, `Unicorn`, `Avatar2` |
| OTA Update Security | Secure update chains, key management |
| RTOS Security | Zephyr, FreeRTOS, MCUboot |
| Reverse Engineering | `Ghidra`, `IDA Pro`, `Radare2`, `Binary Ninja`, `Frida` |
| ARM Exploitation | ROP, AArch64 assembly, DVAR |
| Secure Boot | Development, bypass via fault injection |
| UEFI Security | `fwhunt-scan`, LogoFAIL, PixieFail |
| Symlink Attacks | Zip Slip |
| Router Firmware Analysis | Netgear, TP-Link, Cisco |

Sources: [README.md:617-872]()

---

## Firmware Extraction

Firmware extraction is the first step and depends heavily on the available physical interface. The approach varies by hardware access level.

**Extraction Method Decision Tree**

```mermaid
flowchart TD
    START["Device in hand"]
    UART["UART available?"]
    UBOOT["U-Boot shell accessible?"]
    SPI["SPI flash chip accessible?"]
    JTAG["JTAG / SWD available?"]
    OTA["OTA update available?"]

    UART_METHOD["Boot dump via U-Boot\ntftpboot / loady"]
    SPI_METHOD["Direct flash read\n(Bus Pirate / flashrom)"]
    JTAG_METHOD["Memory dump via\nOpenOCD / J-Link"]
    OTA_METHOD["Download from vendor CDN\nfirmware.center"]
    DECRYPT["Decrypt if encrypted\n(key from device RAM or NVM)"]

    START --> UART
    UART -- Yes --> UBOOT
    UART -- No --> SPI
    UBOOT -- Yes --> UART_METHOD
    UBOOT -- No --> SPI
    SPI -- Yes --> SPI_METHOD
    SPI -- No --> JTAG
    JTAG -- Yes --> JTAG_METHOD
    JTAG -- No --> OTA
    OTA -- Yes --> OTA_METHOD
    UART_METHOD --> DECRYPT
    SPI_METHOD --> DECRYPT
    JTAG_METHOD --> DECRYPT
    OTA_METHOD --> DECRYPT
```

Sources: [README.md:626-633]()

Key extraction resources in the repository:

- **Router teardown walkthrough**: UART discovery followed by SPI flash extraction
- **BasicFUN series**: SPI flash extraction and subsequent ROM analysis / reflashing
- **firmware.center**: Public repository of downloadable firmware samples for offline analysis
- **U-Boot UART extraction**: Covers `loady` and `tftpboot` approaches from the U-Boot shell

---

## Static Analysis Tools

Static analysis tools operate on firmware images without executing them. The repository curates the following:

**Static Analysis Tool Relationships**

```mermaid
graph TD
    IMAGE["Firmware Image\n(.bin / .img / .tar)"]

    IMAGE --> UNPACK["Unpacking\n(binwalk / unblob / Firmware-Mod-Kit)"]
    UNPACK --> FS["Extracted Filesystem\n(squashfs / jffs2 / cramfs)"]
    FS --> WALK["File Walking\n(Firmwalker / fwanalyzer / fchk)"]
    FS --> TAINT["Taint / Data Flow\n(QueryX / BINSEC)"]
    FS --> SEC["Binary Hardening Check\n(checksec.sh)"]
    FS --> GRAPH["Call Graph / CFG\n(FirmGraph)"]

    IMAGE --> SUITE["Full-Suite Scanners\n(EMBA / FACT / ByteSweep)"]
    SUITE --> REPORT["Vulnerability Report"]

    IMAGE --> UEFIFW["UEFI-Specific\n(fwhunt-scan)"]
    UEFIFW --> UEFI_REPORT["UEFI Vuln Report"]
```

Sources: [README.md:634-649]()

| Tool | Repository / Reference | Purpose |
|---|---|---|
| `Binwalk v3` | `ReFirmLabs/binwalk` (binwalkv3 branch) | Signature-based unpacking |
| `unblob` | `onekey-sec/unblob` | Extraction framework, successor approach |
| `EMBA` | Medium writeup (p4cx) | Embedded Linux firmware analyzer |
| `FACT` | `fkie-cad/FACT_core` | Full analysis suite with web UI |
| `Firmwalker` | `craigz28/firmwalker` | Script-based file search (passwords, keys, URLs) |
| `fwanalyzer` | `cruise-automation/fwanalyzer` | Policy-based filesystem checks |
| `fwhunt-scan` | `binarly-io/fwhunt-scan` | UEFI-specific vulnerability scanning |
| `QueryX` | `RiS3-Lab/QueryX` | Static taint tracking |
| `FirmGraph` | `ucsb-seclab/firmgraph` | Cross-binary call graph construction |
| `BINSEC` | `binsec/binsec` | Binary-level formal analysis |
| `Checksec.sh` | `slimm609/checksec.sh` | Binary hardening flag check (NX, PIE, RELRO) |
| `fchk` | `IOActive/fchk` | Security configuration checks |
| `ByteSweep` | GitLab: `bytesweep/bytesweep` | Security analysis with web UI |
| `Firmware-Mod-Kit` | Google Code Archive | Repack/modify firmware images |

Sources: [README.md:634-649]()

---

## Dynamic Analysis and Emulation

Dynamic analysis runs firmware (or components of it) in an emulated environment. This enables runtime vulnerability discovery, network interaction, and fuzzing.

**Emulation Tool Stack**

```mermaid
graph TD
    TARGET["Target Firmware\n(MIPS / ARM / x86)"]

    TARGET --> FULL["Full-System Emulation\n(Firmadyne / FirmAE)"]
    TARGET --> PROC["Process-Level Emulation\n(Qiling / Unicorn Engine)"]
    TARGET --> SYMEX["Symbolic Execution\n(S2E / SymQEMU / Angr)"]
    TARGET --> SPEC["Specialized Emulators\n(FirmWire / HALucinator / Avatar2)"]

    FULL --> QEMU["QEMU Backend\n(ARM / MIPS / x86 / PPC)"]
    PROC --> UNICORN["unicorn-engine\n(CPU emulation only)"]
    SYMEX --> S2E_BACK["S2E\n(selective symbolic exec)"]
    SPEC --> FW["FirmWire\n(baseband firmware)"]
    SPEC --> HAL["HALucinator\n(HAL-level abstraction)"]
    SPEC --> AV2["Avatar2\n(multi-target orchestration)"]

    QEMU --> PANDA["PANDA\n(record / replay / analysis)"]
    QEMU --> RENODE["Renode\n(embedded systems)"]
    QEMU --> BOCHS["Bochs\n(x86 only)"]
```

Sources: [README.md:650-684]()

| Tool | Repository | Best For |
|---|---|---|
| `Firmadyne` | `firmadyne/firmadyne` | Automated Linux-based router firmware emulation |
| `FirmAE` | `firmadyne/firmAE` | Improved Firmadyne with higher emulation rate |
| `QEMU` | qemu.org | General-purpose multi-arch emulation |
| `Qiling` | `qilingframework/qiling` | Process-level, cross-arch, supports syscall hooking |
| `Unicorn Engine` | `unicorn-engine/unicorn` | Lightweight CPU emulation (no OS) |
| `Avatar2` | `avatartwo/avatar2` | Orchestrates multiple emulators + real hardware |
| `PANDA` | `panda-re/panda` | Record/replay with dynamic analysis plugins |
| `Renode` | `renode/renode` | Embedded systems with peripheral modeling |
| `HALucinator` | `ucsb-seclab/HALucinator` | Firmware emulation via HAL function replacement |
| `FirmWire` | `FirmWire/FirmWire` | Baseband firmware (MediaTek, Shannon) |
| `S2E` | `S2E/s2e` | Selective symbolic execution on binaries |
| `SymQEMU` | `weiwei1116/symqemu` | QEMU-based symbolic execution |
| `Bochs` | `bochs-dev-team/bochs` | x86/x86-64 emulation |

Sources: [README.md:650-684]()

Emulation tutorials in the repository cover: QEMU with ARM router firmware (Azeria Labs methodology), cross-debugging ARM/MIPS with GDB, Buildroot-based rootfs construction (`QEMU + Buildroot 101`), and Qiling-based firmware vulnerability simulation.

---

## OTA Update Security

OTA (Over-The-Air) update mechanisms are a significant attack surface in connected devices.

**OTA Security Considerations**

```mermaid
flowchart LR
    SERVER["Update Server\n(vendor CDN)"]
    CHANNEL["Delivery Channel\n(HTTP / HTTPS / MQTT)"]
    DEVICE["Device\n(bootloader / update agent)"]
    VERIFY["Signature Verification\n(RSA / ECDSA)"]
    FLASH["Flash Write\n(bootloader protected region)"]

    SERVER --> CHANNEL
    CHANNEL --> DEVICE
    DEVICE --> VERIFY
    VERIFY -- "Valid" --> FLASH
    VERIFY -- "Invalid / Missing" --> VULN["Vulnerable:\nRollback / Unsigned Image accepted"]

    CHANNEL -- "Intercepted" --> MITM["MitM:\nDowngrade / Tampered image"]
```

Sources: [README.md:685-700]()

| Attack Vector | Description |
|---|---|
| Missing signature verification | Device flashes any image presented over OTA channel |
| Rollback attacks | Device accepts older, vulnerable firmware versions |
| MitM on update channel | HTTP or weakly-pinned HTTPS allows image substitution |
| Key extraction | OTA keys stored in plaintext in flash or RAM |
| Insecure boot chain | OTA image accepted even when secure boot is disabled |

---

## RTOS Security

Real-Time Operating Systems are common in embedded devices and have their own vulnerability classes distinct from general-purpose OS security.

### Zephyr RTOS

Resources cover:
- Official Zephyr vulnerability disclosure list (`docs.zephyrproject.org/latest/security/vulnerabilities.html`)
- NCC Group's security assessment of Zephyr and MCUboot (26 vulnerabilities found)
- MCUboot integration security (the standard bootloader for Zephyr)

Key concern: Zephyr and MCUboot are widely deployed in IoT devices, and the NCC Group audit revealed vulnerabilities affecting memory safety, cryptographic operations, and privilege separation.

### FreeRTOS

Resources cover:
- 13 vulnerabilities in the FreeRTOS TCP/IP stack (`freertos.org` ecosystem)
- Memory corruption exploitation (`exploiting_memory_corruption` - ShmooCon proceedings)
- RTOS security formal analysis (USENIX 2025 paper)
- AWS FreeRTOS cloud integration vulnerabilities
- Dynamic vulnerability patching for RTOS environments

---

## Reverse Engineering Tools

**Reverse Engineering Tool Ecosystem**

```mermaid
graph TD
    BINARY["Target Binary\n(ARM / MIPS / x86 ELF)"]

    BINARY --> DISASM["Disassemblers / Decompilers"]
    BINARY --> DEBUGGERS["Debuggers"]
    BINARY --> DYNAMIC["Dynamic Instrumentation"]
    BINARY --> DIFF["Binary Diffing"]
    BINARY --> ANALYSIS["Symbolic Analysis"]

    DISASM --> GHIDRA["Ghidra\n(NSA / open source)"]
    DISASM --> IDA["IDA Pro\n(Hex-Rays)"]
    DISASM --> R2["Radare2\n(rada.re)"]
    DISASM --> CUTTER["Cutter\n(rizinorg/cutter GUI for r2)"]
    DISASM --> BINJA["Binary Ninja\n(binary.ninja)"]
    DISASM --> HOPPER["Hopper\n(hopperapp.com)"]
    DISASM --> RETDEC["RetDec\n(avast/retdec)"]
    DISASM --> REVNG["rev.ng\n(open-source decompiler)"]

    DEBUGGERS --> GDB["GDB\n(gnu.org/software/gdb)"]
    DEBUGGERS --> OLLY["OllyDbg"]
    DEBUGGERS --> X64DBG["x64dbg"]
    DEBUGGERS --> IMMUNITY["Immunity Debugger"]
    DEBUGGERS --> RETSYNC["Ret-sync\n(bootleg/ret-sync)"]

    DYNAMIC --> FRIDA["Frida\n(frida/frida)"]

    DIFF --> DIAPHORA["Diaphora\n(joxeankoret/diaphora)"]
    DIFF --> GHIDRIFF["Ghidriff\n(clearbluejar/ghidriff)"]

    ANALYSIS --> ANGR["Angr\n(angr/angr)"]
```

Sources: [README.md:721-743]()

### Ghidra Extensions

The repository specifically documents Ghidra's extensibility:

| Extension / Feature | Purpose |
|---|---|
| `GhidraClass/Debugger` | Official Ghidra debugger integration course materials |
| `Ghidriff` | Cross-binary diffing engine built on Ghidra API |
| `pyghidra-mcp` | Headless Ghidra MCP server for multi-binary project analysis |
| Custom ISA modules | Adding `nanoMIPS` and other non-standard architectures |
| `Binary Ninja API` | Detect use-after-free patterns via scripted analysis |
| Semgrep integration | Automating binary vulnerability discovery via Ghidra + Semgrep |

Sources: [README.md:753-762]()

---

## ARM Exploitation

ARM is the dominant architecture in IoT and embedded firmware. Resources in this sub-category cover:

| Resource Type | Details |
|---|---|
| Tutorial series | Azeria Labs ARM tutorials (covers assembly, stack layout, ROP) |
| ARM64 / AArch64 | Full beginner assembly tutorial, memory and paging, PAC bypass |
| Practice targets | DVAR (Damn Vulnerable ARM Router), `exploit.education` challenges |
| PDF reference | `ARM Exploitation for IoT` (Exploit-DB document 43906) |
| ROP focus | `We are ARMed no more ROPpery Here` (PAC pointer authentication bypass) |
| 8ksec series | ARM64 reversing and exploitation parts 1-10 |

**ARM Exploitation Technique Ladder**

```mermaid
flowchart TD
    A1["ARM Assembly Basics\n(registers, calling convention)"]
    A2["Stack Layout\n(saved LR, frame pointer)"]
    A3["Buffer Overflow\n(stack smashing)"]
    A4["Return-Oriented Programming\n(ROP chain construction)"]
    A5["PAC Bypass\n(CVE / glitching)"]
    A6["Heap Exploitation\n(tcache / custom allocators)"]

    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A5
    A3 --> A6
```

Online assembler tools referenced: `AZM` (Azeria Labs ARM assembler), `onlinedisassembler.com`, `Compiler Explorer` (godbolt.org).

Sources: [README.md:764-781]()

---

## Secure Boot

### Secure Boot Development

One resource is listed for bootloader development from first principles: "Writing a Bootloader" (3zanders.co.uk). This establishes the foundation before studying bypasses.

### Secure Boot Bypass Techniques

**Secure Boot Bypass Method Map**

```mermaid
graph TD
    SB["Secure Boot\n(target)"]

    SB --> FAULT["Fault Injection / Glitching\n(voltage / clock / EM)"]
    SB --> SYMLINK["Symlink Attack\n(filesystem race condition)"]
    SB --> VULN["Software Vulnerability\n(U-Boot / bootloader bug)"]
    SB --> KEYLEAK["Key Extraction\n(flash / RAM dump)"]

    FAULT --> ESP32_GLITCH["ESP32 Secure Boot Bypass\n(CVE-2020-13629)"]
    FAULT --> AMLOGIC["Amlogic S905 BootROM Bypass"]
    FAULT --> GOOGLE_NEST["Google Nest Hub 2nd Gen\n(fault injection to Ubuntu)"]
    FAULT --> BH_EU["BlackHat EU 2016\n(generic fault injection paper)"]

    SYMLINK --> ANVILSEC["Defeating Secure Boot\nwith Symlink Attacks"]

    VULN --> UBOOT_DFU["U-Boot USB DFU\n(CVE-2022-2347)"]
    VULN --> SILABS["Silicon Labs Gecko\nSecure Boot Break"]
    VULN --> DELL["Dell BIOSDisconnect\n(BIOS update vuln)"]
    VULN --> PS4["PS4 Secure Boot\n(fail0verflow)"]

    KEYLEAK --> ESP32_KEYS["ESP32 Flash Encryption\n+ Secure Boot Key Extraction"]
    KEYLEAK --> WIN_SB["Windows SecureBoot\nRemote Attack Surfaces\n(BlackHat USA 2025)"]
```

Sources: [README.md:786-803](), [README.md:867-871]()

Key CVEs and writeups:

| Target | CVE / Reference | Method |
|---|---|---|
| ESP32 | CVE-2020-13629 | Encrypted secure boot bypass |
| ESP32 (keys) | — | Flash encryption + secure boot key extraction |
| U-Boot USB DFU | CVE-2022-2347 | Unchecked download size in DFU mode |
| Amlogic S905 | — | BootROM bypass via not-so-secure boot |
| Silicon Labs Gecko | — | Secure boot chain break |
| Dell BIOS | BIOSDisconnect | BIOS update mechanism vulnerability |
| Google Nest Hub 2nd Gen | — | Fault injection to run unsigned OS |

---

## UEFI Security

UEFI firmware has its own analysis toolchain and vulnerability classes.

| Resource | Organization / Researcher | Topic |
|---|---|---|
| Symbolic execution for UEFI vulns | Binarly | Automated UEFI analysis |
| HP Enterprise UEFI vulns | Binarly | 6 high-severity findings |
| Emulating and exploiting UEFI | margin.re | UEFI emulation + exploitation |
| LogoFAIL PoC | Binarly | Integer overflow → arbitrary code exec via logo parsing |
| PixieFail | Quarkslab | 9 vulns in Tianocore EDK II IPv6 network stack |
| EDK II exploitation | Quarkslab | Unimpressive bug → fun exploitation |
| Hydroph0bia | coderush.me | SecureBoot bypass for Insyde H2O |
| Cross-silicon UEFI exploitation | Binarly | UEFI dark side deep-dive |
| `fwhunt-scan` | `binarly-io/fwhunt-scan` | Static UEFI firmware scanning tool |

Sources: [README.md:804-813]()

---

## Symlink Attacks

The repository includes one canonical reference: the **Zip Slip vulnerability** (Snyk Security research). Zip Slip is a directory traversal attack exploitable during firmware extraction or update unpacking, where a crafted archive causes a file write to an arbitrary path outside the extraction directory. In an OTA update or firmware unpacking context, this can overwrite system files or bypass secure boot protections.

Sources: [README.md:815-818]()

---

## Router Firmware Analysis

The router firmware section provides a case-study-oriented learning path using real devices.

**Router Firmware Analysis Workflow (from repository resources)**

```mermaid
flowchart LR
    TEARDOWN["1. Physical Teardown\nComponent identification\nPort discovery"]
    DUMP["2. Firmware Dump\nSPI flash / UART / OTA"]
    UNPACK["3. Unpack Firmware\nbinwalk / unblob"]
    STATIC["4. Static Analysis\nFirmwalker / strings / grep"]
    DYNAMIC["5. Dynamic Analysis\nFirmadyne / FirmAE / QEMU"]
    EXPLOIT["6. Exploit Development\nROP / command injection / BOF"]
    REPORT["7. Report / CVE"]

    TEARDOWN --> DUMP
    DUMP --> UNPACK
    UNPACK --> STATIC
    STATIC --> DYNAMIC
    DYNAMIC --> EXPLOIT
    EXPLOIT --> REPORT
```

Sources: [README.md:821-829]()

The "Journey into IoT" series (security.humanativaspa.it) covers an unknown Chinese alarm across four parts: component identification, firmware dump and analysis, radio communications, and internal communications — demonstrating the full analysis methodology.

---

## Router Exploitation

The repository catalogs router exploitation resources by vendor:

### General Router Exploitation

| Writeup | Target | Technique |
|---|---|---|
| Asus Routers n-days | Asus router series | Unauthenticated n-day chain |
| MikroTik Limelight | MikroTik RouterOS | Protocol reverse engineering |
| CVE-2023-30799 | MikroTik RouterOS | Foisted exploit |
| Xiaomi WiFi routers | Xiaomi | Rooting via firmware analysis |
| Route to Safety | Multiple | Common router pitfalls |
| ROPing to RCE | Multiple | ROP chain on MIPS router |
| Tenda AC8v4 ROP | Tenda AC8v4 | ROP chain from scratch |
| PwnAgent (CVE) | Netgear RAX | WAN-side RCE, one-click |
| CVE-2024-54887 | TP-Link | Full reverse + exploit |
| CVE-2025-9961 | TP-Link AX10 | Zero-day exploitation |
| FiberGateway GR241AG | GR241AG | Full exploit chain |
| Blackbox fuzzing | TP-Link TL-WR902AC | Fuzzing-based discovery |
| Tapo C200 Rev.5 | TP-Link Tapo C200 | Rooting via firmware |

Sources: [README.md:831-846]()

### Netgear Series

| Writeup | Target | Topic |
|---|---|---|
| Orbi series (3 parts) | Netgear Orbi | UART access → SOAP API crashes → CVE-2020-27861 nday |
| RAX30 bugs | Netgear RAX30 | Pre-Pwn2Own Toronto 2022 vulnerability chain |
| PwnAgent | Netgear RAX series | WAN-side one-click RCE |
| Puckungfu 2 | Netgear (WAN) | Command injection |

Sources: [README.md:848-853]()

### TP-Link Series

| Writeup | Target | Topic |
|---|---|---|
| TDDP Buffer Overflow | TP-Link (TDDP) | BOF via proprietary debug protocol |
| Pwn2Own Tokyo 2020 | TP-Link AC1750 | Full exploit chain |
| CVE-2021-4045 | Tapo C200 camera | Unauthenticated RCE |

Sources: [README.md:855-859]()

### Cisco Series

| Writeup | Target | Topic |
|---|---|---|
| Patch diff RV110W | Cisco RV110W | Ghetto patch diffing methodology |
| CVE-2024-20356 | Cisco appliance | Jailbreak to run DOOM |
| RV340 SSL VPN RCE | Cisco RV340 | Flashback exploit chain |

Sources: [README.md:861-865]()

---

## Relationships to Other Repository Sections

The Firmware Security category overlaps with several adjacent sections in the repository:

```mermaid
graph LR
    FW["Firmware Security\n(section 2.3)"]

    HW["Hardware Attacks\n(section 2.1)\nProvides physical access\nfor firmware extraction"]
    TOOLS["Tools Section\n(section 2.9)\nFirmware Analysis Toolkit (FAT)\nSamsung Firmware Magic"]
    LABS["Labs and CTFs\n(section 2.12)\nDVRF / IoTGoat / ARM-X CTF\nEmulate to Exploitate"]
    LEARN["Learning Resources\n(section 2.11)\nFirmware and RE books\nGhidra RE book"]
    DEF["Defensive Security\n(section 2.10)\nCompiler hardening\nEmbedded Linux hardening"]
    AUTO["Automotive\n(section 2.7.2)\nECU firmware recovery\nSecOC key extraction"]

    HW --> FW
    FW --> TOOLS
    FW --> LABS
    FW --> LEARN
    FW --> DEF
    FW --> AUTO
```

Sources: [README.md:105-133](), [README.md:166-177](), [README.md:208-222]()

---

# Page: Network and Web Protocols

# Network and Web Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the curated resources in the **Network and Web Protocols** section of `awesome-connected-things-sec`. It covers IoT-specific application-layer and network-layer protocols — primarily MQTT and CoAP — including their security posture, known vulnerabilities, exploitation techniques, and tooling.

This page does not cover RF-layer or physical wireless protocols (Bluetooth, Zigbee, LoRa, Wi-Fi, etc.); for those, see [Wireless Protocols](#2.2). For industrial network protocols (Modbus, DNP3, OPC UA), see [ICS and SCADA Security](#2.7.1). For cloud-backend transport security, see [Cloud and Backend Security](#2.5).

---

## Overview

IoT devices frequently use lightweight application-layer protocols designed for constrained networks and low-power hardware. The repository focuses on two dominant IoT messaging protocols:

| Protocol | Transport | Default Port | Security Layer | Primary Use |
|---|---|---|---|---|
| MQTT | TCP | 1883 (plain), 8883 (TLS) | Optional TLS + auth | Pub/sub messaging, telemetry |
| CoAP | UDP | 5683 (plain), 5684 (DTLS) | Optional DTLS/OSCORE | RESTful constrained devices |

Both protocols have a history of misconfiguration and weak authentication defaults in deployed IoT systems.

**Protocol stack context diagram:**

```mermaid
graph TD
    AppMQTT["MQTT\n(Publish/Subscribe)"]
    AppCoAP["CoAP\n(RESTful)"]
    TLS["TLS / DTLS\n(optional)"]
    TCP["TCP"]
    UDP["UDP"]
    IP["IP / 6LoWPAN"]
    PHY["Physical Layer\n(Wi-Fi, Ethernet, LoRa, Zigbee, etc.)"]

    AppMQTT --> TLS
    AppCoAP --> TLS
    TLS --> TCP
    TLS --> UDP
    TCP --> IP
    UDP --> IP
    IP --> PHY
```

Sources: [README.md:873-964]()

---

## MQTT

### Protocol Fundamentals

MQTT (Message Queuing Telemetry Transport) is a pub/sub protocol operating over TCP. Devices (clients) publish messages to a **broker** on named **topics**; other clients subscribe to topics to receive messages.

Key structural elements:

| Element | Description |
|---|---|
| Broker | Central message router (e.g., Mosquitto, HiveMQ) |
| Topic | Hierarchical string path (`home/sensor/temperature`) |
| QoS 0/1/2 | Fire-and-forget / at-least-once / exactly-once delivery |
| Retained message | Broker stores last message per topic for new subscribers |
| Will message | Broker-sent message on unexpected client disconnect |
| Client ID | Unique identifier per connection |

The packet structure is documented at the resource linked at [README.md:885]().

### Security Model and Attack Surface

MQTT's authentication model is optional and minimal: a username/password pair sent in plaintext unless TLS is configured. Many broker deployments are exposed publicly with no authentication.

**MQTT broker attack surface diagram:**

```mermaid
graph LR
    Client1["IoT Device\n(Publisher)"]
    Client2["App / Subscriber"]
    Broker["MQTT Broker\n(Mosquitto / HiveMQ)"]
    Attacker["Attacker"]

    Client1 -->|"PUBLISH topic/data"| Broker
    Broker -->|"PUBLISH topic/data"| Client2
    Attacker -->|"CONNECT anonymous"| Broker
    Attacker -->|"SUBSCRIBE #"| Broker
    Attacker -->|"PUBLISH malicious payload"| Broker
    Attacker -->|"Brute-force credentials"| Broker
```

Common attack vectors:

- **Unauthenticated broker access** — brokers exposed on port 1883 with no password
- **Wildcard subscription (`#`)** — a single subscriber receives all topics
- **Topic injection** — malicious publish to control topics
- **Retained message poisoning** — attacker overwrites retained messages read by legitimate subscribers
- **RCE via malformed packets** — broker crashes or executes code on crafted input

Sources: [README.md:873-922]()

### Known CVEs

The following CVEs are catalogued directly in the repository ([README.md:894-899]()):

| CVE | CVSS | Description |
|---|---|---|
| CVE-2023-3028 | 9.8 | Insufficient authentication in MQTT broker |
| CVE-2020-13849 | 7.5 | DoS via malformed packet |
| CVE-2019-5432 | 7.5 | Malformed packet causes broker crash |
| CVE-2021-0229 | 5.3 | Uncontrolled resource consumption |

### Tools

| Tool | Type | Purpose |
|---|---|---|
| `mosquitto` | Broker | Open-source MQTT broker; reference implementation |
| HiveMQ | Broker | Enterprise broker with web UI |
| MQTT Explorer | GUI client | Topic tree visualization and message inspection |
| `nmap` MQTT library | Scanner | Service detection and fingerprinting (`nmap.org/nsedoc/lib/mqtt.html`) |
| IoXY | Proxy | MQTT intercepting proxy for traffic analysis |
| MQTT-PWN | Framework | Offensive MQTT toolkit |

The `nmap` MQTT NSE library ([README.md:906]()) enables port 1883/8883 detection and broker fingerprinting during reconnaissance.

### Exploitation and Malware Usage

- **MQTT-PWN**: documented pentesting framework for MQTT broker enumeration and exploitation ([README.md:882]())
- **IoXY**: MQTT intercepting proxy for man-in-the-middle analysis ([README.md:881]())
- **WailingCrab malware**: real-world malware documented in the repository that uses MQTT as its C2 channel, exploiting the protocol's firewall traversal characteristics ([README.md:920-921]())

Sources: [README.md:873-922]()

---

## CoAP

### Protocol Fundamentals

CoAP (Constrained Application Protocol) is a RESTful protocol designed for constrained nodes and networks (RFC 7252). It maps HTTP methods (GET, POST, PUT, DELETE) onto UDP, making it suitable for 6LoWPAN and other low-power mesh networks.

Key properties:

| Feature | Detail |
|---|---|
| Transport | UDP (default); TCP via RFC 8323 |
| Message types | CON (confirmable), NON, ACK, RST |
| Security | DTLS (RFC 7252), OSCORE (RFC 8613) |
| Resource discovery | `/.well-known/core` endpoint |
| Observe option | Pub/sub-like streaming over CoAP |
| Header compression | SCHC (RFC 8824) for LPWAN |

### Security Model and Attack Surface

DTLS is optional in most CoAP deployments. The protocol's use of UDP makes it susceptible to amplification attacks, and the Observe extension creates persistent notification streams that can be hijacked.

**CoAP request/response model and attack surface:**

```mermaid
graph LR
    CoAPClient["CoAP Client\n(sensor/device)"]
    CoAPServer["CoAP Server\n(resource directory)"]
    Attacker["Attacker"]

    CoAPClient -->|"GET /.well-known/core"| CoAPServer
    CoAPClient -->|"PUT /actuator/state"| CoAPServer
    CoAPServer -->|"2.05 Content"| CoAPClient

    Attacker -->|"Spoofed source UDP\n(amplification)"| CoAPServer
    Attacker -->|"GET /resource observe=0\n(subscribe without auth)"| CoAPServer
    Attacker -->|"Malformed CoAP packet\n(fuzzing)"| CoAPServer
```

Attack categories documented in the repository:

- **Amplification / DDoS**: UDP-based, CoAP responses are larger than requests; spoofed source address redirects flood to victim
- **Unauthenticated resource access**: no DTLS configured, open GET/PUT on actuator endpoints
- **Observe stream hijacking**: attacker subscribes to notifications on resource updates
- **Protocol fuzzing**: malformed packets crashing constrained device stacks (Peach Fuzzer listed at [README.md:942]())

### Specifications Referenced

| Document | Description |
|---|---|
| RFC 7252 | Core CoAP specification |
| RFC 8323 | CoAP over TCP, TLS, WebSockets |
| RFC 8613 (OSCORE) | Object Security for Constrained RESTful Environments |
| RFC 8824 (SCHC) | Static Context Header Compression |
| IETF draft (IoT security protocol comparison) | Compares MQTT, CoAP, LwM2M security properties |

Sources: [README.md:924-956]()

### Tools

**Software tools:**

| Tool | Role |
|---|---|
| `coap` NSE (Nmap) | CoAP service discovery and resource listing |
| Copper (Firefox plugin) | Browser-based CoAP interaction |
| `libcoap` CLI | Command-line CoAP client/server library |
| Scapy CoAP plugin | Packet crafting and fuzzing |
| Eclipse Californium | Java-based CoAP framework for testing |
| Peach Fuzzer | Protocol fuzzing against CoAP stacks |

**Hardware platforms used in CoAP research:**

| Platform | Relevance |
|---|---|
| Raspberry Pi / Arduino + 6LoWPAN | Common testbed for constrained CoAP nodes |
| Zolertia | Dedicated IoT research boards with CoAP support |
| OpenMote | 802.15.4 hardware for 6LoWPAN/CoAP testing |
| Nordic Boards (nRF series) | Low-power SoCs used in CoAP deployments |

Sources: [README.md:935-956]()

---

## IoT Protocols Overview

The repository also links general IoT protocol overviews that span both MQTT and CoAP alongside other application protocols:

| Resource | Focus |
|---|---|
| Postscapes IoT Protocols Overview | Survey of protocol landscape |
| OWASP IoT Attack Surface Areas | Attack surface taxonomy including network protocols |
| Attacking IoT Devices from Web Perspective | Web/network interface exploitation |
| Awesome Industrial Protocols (Orange Cyberdefense) | Industrial protocol security (links to ICS domain) |

The OWASP IoT Attack Surface resource ([README.md:960]()) is particularly relevant as it maps network protocol weaknesses into the broader IoT attack surface model.

Sources: [README.md:957-964]()

---

## Protocol Comparison: Security Properties

```mermaid
graph TD
    MQTT["MQTT"]
    CoAP["CoAP"]

    MQTT_auth["Authentication:\nUsername/password (optional)"]
    MQTT_enc["Encryption:\nTLS on port 8883 (optional)"]
    MQTT_transport["Transport: TCP"]
    MQTT_threat["Threats:\nBroker exposure, wildcard subscribe,\nC2 abuse (WailingCrab)"]

    CoAP_auth["Authentication:\nDTLS pre-shared key or cert (optional)"]
    CoAP_enc["Encryption:\nDTLS / OSCORE (optional)"]
    CoAP_transport["Transport: UDP (primary)"]
    CoAP_threat["Threats:\nAmplification DDoS,\nunauthenticated PUT,\nobserve hijack"]

    MQTT --> MQTT_auth
    MQTT --> MQTT_enc
    MQTT --> MQTT_transport
    MQTT --> MQTT_threat

    CoAP --> CoAP_auth
    CoAP --> CoAP_enc
    CoAP --> CoAP_transport
    CoAP --> CoAP_threat
```

Sources: [README.md:873-964]()

---

## Resource Summary by Sub-category

| Sub-category | Entry count | Key items |
|---|---|---|
| MQTT Fundamentals | 6 | HiveMQ blog, Payatu broker security 101, packet structure guide |
| MQTT Security/Exploitation | 4 | Smart home hacks, Sesame lock pentest, Exploit-DB entries |
| MQTT Known CVEs | 4 | CVE-2023-3028 (CVSS 9.8), CVE-2020-13849 (CVSS 7.5) |
| MQTT Tools | 5 | Mosquitto, MQTT Explorer, Nmap lib |
| MQTT Applications | 6 | V2V cars, doorbell hack, Kubernetes/Kafka demo |
| MQTT Malware Research | 3 | WailingCrab C2 |
| CoAP Specifications | 4 | RFC 8323, RFC 8613, RFC 8824, IETF comparison draft |
| CoAP Software Tools | 6 | libcoap, Scapy, Californium, Nmap NSE, Copper, Peach |
| CoAP Hardware Platforms | 4 | Raspberry Pi, Zolertia, OpenMote, Nordic |
| CoAP Research/Tutorials | 3 | SpectralOps top issues, pentest lab guide, CoAP exposure study |
| IoT Protocols Overview | 4 | OWASP attack surface, Postscapes overview |

Sources: [README.md:873-964]()

---

# Page: Cloud and Backend Security

# Cloud and Backend Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the Cloud and Backend Security resource category in the **awesome-connected-things-sec** repository. It covers security testing and misconfiguration analysis for cloud platforms that serve as backends to connected devices — specifically AWS IoT infrastructure and Firebase/general cloud services.

This page focuses on the *cloud-side* of IoT security: the servers, APIs, storage buckets, and managed services that IoT devices communicate with. For the *device-side* network protocols those devices use to communicate (MQTT, CoAP), see [Network and Web Protocols](#2.4). For mobile application clients that also connect to these backends, see [Mobile Application Security](#2.6).

---

## Cloud Backend in the IoT Attack Surface

IoT devices rarely operate in isolation. Each device connects to a cloud backend for telemetry, remote control, and firmware updates. Vulnerabilities in these backends can affect every device in a fleet simultaneously, making cloud misconfiguration a high-leverage attack vector.

**IoT Cloud Attack Surface Overview**

```mermaid
graph TD
    D["IoT Device"] -->|"TLS / MQTT / HTTPS"| GW["Cloud Gateway\n(AWS IoT Core / Firebase)"]
    GW --> S3["S3 Buckets\n(firmware, logs)"]
    GW --> IAM["IAM Roles\n& Policies"]
    GW --> SEC["AWS Secrets Manager\n/ Parameter Store"]
    GW --> DB["Firebase Realtime DB\n/ Firestore"]
    
    ATTACKER["Attacker"] -->|"enumerate"| S3
    ATTACKER -->|"escalate"| IAM
    ATTACKER -->|"leak credentials"| SEC
    ATTACKER -->|"unauthenticated read/write"| DB

    TOOL1["S3Scanner"] -.->|"discovers exposed buckets"| S3
    TOOL2["Pacu"] -.->|"exploits IAM misconfigs"| IAM
    TOOL3["CloudFox"] -.->|"maps attack paths"| IAM
    TOOL4["ScoutSuite / Prowler"] -.->|"audits all services"| GW
```

Sources: [README.md:965-999]()

---

## AWS IoT Security

The repository curates resources across three areas of AWS IoT security: foundational methodology, offensive tools, and known vulnerability classes.

### Fundamentals

These resources cover the methodology for approaching an AWS-backed IoT deployment as a penetration tester.

| Resource | Focus |
|---|---|
| AWS Penetration Testing Policy | Official AWS policy on what testing is permitted |
| Comprehensive AWS Pentesting Guide (BreachLock) | Full methodology reference |
| AWS Pentest Methodology (MorattiSec) | Practitioner workflow |
| AWS Penetration Testing Methodology (Rootshell) | Guidelines and scoping |
| AWS Penetration Testing Techniques 2025 (DeepStrike) | Current techniques |
| AWS Nitro Enclaves (Trail of Bits) | Enclave attestation security notes |

Sources: [README.md:976-981]()

The standard AWS IoT penetration test methodology follows this general sequence:

**AWS IoT Pentest Workflow**

```mermaid
flowchart LR
    RECON["Reconnaissance\n(Shodan, Censys,\nS3Scanner)"]
    ENUM["Enumeration\n(CloudFox, AWS CLI,\nScoutSuite)"]
    EXPLOIT["Exploitation\n(Pacu modules,\nPayloadsAllTheThings)"]
    PIVOT["Pivot\n(IAM escalation,\ncross-service access)"]
    REPORT["Reporting\n(Prowler findings,\naudit trail)"]

    RECON --> ENUM --> EXPLOIT --> PIVOT --> REPORT
```

Sources: [README.md:976-993]()

### Tools

The repository catalogs both offensive exploitation frameworks and defensive auditing tools relevant to AWS IoT environments.

**AWS IoT Security Tool Ecosystem**

```mermaid
graph TD
    subgraph "Offensive Tools"
        PACU["Pacu\n(RhinoSecurityLabs/pacu)\nAWS exploitation framework"]
        CLOUDFOX["CloudFox\n(BishopFox/cloudfox)\nAttack path discovery"]
        S3SCAN["S3Scanner\n(sa7mon/S3Scanner)\nPublic bucket discovery"]
        PAT["PayloadsAllTheThings\nAWS Pentest module"]
        CFOXABLE["Cloudfoxable\n(BishopFox/cloudfoxable)\nVulnerable lab environment"]
    end

    subgraph "Audit / Defensive Tools"
        SCOUT["ScoutSuite\n(nccgroup/ScoutSuite)\nMulti-cloud auditing"]
        PROWLER["Prowler\n(prowler-cloud/prowler)\nCIS benchmark checks"]
    end

    subgraph "AWS Services Targeted"
        S3["S3"]
        IAM["IAM"]
        IOT["AWS IoT Core"]
        LAMBDA["Lambda / API GW"]
    end

    PACU -->|"exploits"| IAM
    PACU -->|"exploits"| LAMBDA
    CLOUDFOX -->|"maps paths in"| IAM
    S3SCAN -->|"enumerates"| S3
    PAT -->|"payloads for"| IAM
    PAT -->|"payloads for"| S3
    CFOXABLE -->|"trains on"| IAM

    SCOUT -->|"audits"| S3
    SCOUT -->|"audits"| IAM
    SCOUT -->|"audits"| IOT
    PROWLER -->|"audits"| S3
    PROWLER -->|"audits"| IAM
```

Sources: [README.md:983-988](), [README.md:972-974]()

| Tool | Repository / Source | Primary Function |
|---|---|---|
| `Pacu` | `RhinoSecurityLabs/pacu` | Modular AWS exploitation framework; IAM privilege escalation, S3 enumeration |
| `ScoutSuite` | `nccgroup/ScoutSuite` | Multi-cloud security auditing; produces risk-scored HTML reports |
| `Prowler` | `prowler-cloud/prowler` | CIS benchmark and AWS security best-practice checks |
| `CloudFox` | `BishopFox/cloudfox` | Discovers exploitable attack paths in cloud environments |
| `S3Scanner` | `sa7mon/S3Scanner` | Discovers and tests public/misconfigured S3 buckets |
| `Cloudfoxable` | `BishopFox/cloudfoxable` | Intentionally vulnerable AWS lab for practice |
| `PayloadsAllTheThings` | `swisskyrepo/PayloadsAllTheThings` | AWS pentest payload cheatsheet (`Cloud - AWS Pentest.md`) |

Sources: [README.md:972-974](), [README.md:983-993]()

### Vulnerabilities and Common Issues

The repository links to resources covering known AWS IoT vulnerability classes, including:

- **Overly permissive IAM policies** — device certificates or Lambda execution roles granted excessive permissions
- **Public S3 buckets** — firmware images, configuration files, or logs exposed without authentication
- **Hardcoded credentials** — device firmware embedding AWS access keys discoverable via static analysis
- **AWS FreeRTOS vulnerabilities** — CVEs in the AWS-managed RTOS SDK (cross-referenced in the [Firmware Security](#2.3) section)
- **Nitro Enclave attestation issues** — documented in the Trail of Bits analysis of AWS Nitro Enclaves

Sources: [README.md:990-993](), [README.md:971]()

---

## Firebase / Cloud Misconfigurations

The repository includes resources specific to Firebase, which is commonly used as a backend for consumer IoT devices and mobile companions.

| Resource | Focus |
|---|---|
| Firebase Security Rules Testing (official docs) | Unit-testing security rules before deployment |
| Misconfigured Firebase Databases (Comparitech) | Real-world impact of open Firebase databases |

Sources: [README.md:995-998]()

### Firebase Misconfiguration Pattern

The most common Firebase vulnerability pattern in IoT contexts is an unauthenticated read or write on the Realtime Database or Firestore, caused by overly permissive security rules.

**Firebase Misconfiguration: From Device to Exposed Data**

```mermaid
flowchart TD
    DEV["IoT Device\n(sends sensor data)"]
    APP["Mobile App\n(reads device state)"]
    FB["Firebase Realtime DB\n/ Firestore"]
    RULES["Security Rules\n(.read: true / .write: true)"]
    
    DEV -->|"REST / SDK write"| FB
    APP -->|"SDK read"| FB
    FB -->|"evaluated against"| RULES
    
    ATTACKER["Attacker"]
    ATTACKER -->|"discovers endpoint\nvia APK decompilation\nor network sniff"| FB
    ATTACKER -->|"unauthenticated GET /.json"| FB
    FB -->|"returns all data\n(no auth required)"| ATTACKER
```

Sources: [README.md:995-998]()

The Firebase security rule that produces this vulnerability is a `.read: true` or `.write: true` rule at the root of the database. The linked Comparitech research documents real-world cases where IoT device data — including location, sensor readings, and user PII — was exposed this way.

---

## Relationship to Other Categories

Cloud and backend security intersects with several other categories in the repository:

| Related Category | Connection |
|---|---|
| [Network and Web Protocols](#2.4) | Device-to-cloud protocol security (MQTT, CoAP, HTTPS) |
| [Mobile Application Security](#2.6) | Mobile apps share the same Firebase/AWS backend; APK analysis can expose cloud credentials |
| [Firmware Security](#2.3) | Firmware static analysis can reveal hardcoded AWS keys or Firebase URLs |
| [Tools and Utilities](#2.9) | Search engines (Shodan, Censys) discover exposed cloud endpoints |
| [Defensive Security](#2.10) | OWASP IoT Top 10 includes insecure cloud interfaces as a top risk item |

Sources: [README.md:148-153](), [README.md:154-158](), [README.md:105-133]()

---

# Page: Mobile Application Security

# Mobile Application Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers mobile application security resources curated in the repository, specifically as they relate to the connected-things security domain. Mobile applications are commonly the control plane for IoT devices — they serve as the interface to Bluetooth, Wi-Fi, cloud, and on-device APIs. The resources here address both platform-level security (Android kernel, iOS kernel) and application-level concerns (reverse engineering, pentesting, traffic interception).

This page focuses on Android and iOS platforms. For cloud backend concerns that mobile apps interact with, see [Cloud and Backend Security](#2.5). For Bluetooth and BLE tooling that pairs with mobile apps, see [Wireless Protocols](#2.2). For TrustZone/TEE research that intersects with mobile kernel security, see [Research and Community](#2.13).

---

## Why Mobile Security Belongs in Connected-Things Security

Mobile apps are a primary attack surface in the IoT ecosystem. A device may have a hardened firmware but expose sensitive operations through a poorly secured companion app. Attack paths include:

- Extracting hardcoded credentials or API keys from the APK
- Intercepting traffic between the app and a cloud backend or local device
- Exploiting the platform kernel to escalate privilege and access app sandboxes
- Abusing Bluetooth or NFC stacks via the mobile platform

**Diagram: Mobile App as Attack Surface in IoT Ecosystem**

```mermaid
flowchart TD
    APP["Mobile App (APK / IPA)"]
    BLE["BLE / NFC / Wi-Fi Stack"]
    CLOUD["Cloud Backend (AWS IoT, Firebase)"]
    DEVICE["IoT Device Firmware"]
    KERNEL["Platform Kernel (Android / iOS)"]

    APP -->|"GATT calls / HID reports"| BLE
    APP -->|"HTTPS / MQTT / CoAP"| CLOUD
    CLOUD -->|"OTA updates / commands"| DEVICE
    BLE -->|"Direct device control"| DEVICE
    APP -->|"System calls / binder IPC"| KERNEL

    subgraph "Attack Vectors"
        AV1["APK Reverse Engineering\n(Ghidra, jadx)"]
        AV2["Traffic Interception\n(Frida, Burp Suite)"]
        AV3["Kernel Exploitation\n(CVE-2023-20938)"]
    end

    AV1 -.->|"targets"| APP
    AV2 -.->|"targets"| APP
    AV3 -.->|"targets"| KERNEL
```

Sources: [README.md:1002-1045]()

---

## Android

### General Android Pentesting

The repository groups Android resources into foundational reverse engineering and pentesting references and more advanced kernel and allocator topics.

| Resource Type | Description |
|---|---|
| App RE fundamentals | Static and dynamic analysis of APKs, deobfuscation of ARM64 strings |
| Forensics | Android 14 forensic artifact structure and locations |
| Fuzzing | Fuzzing Android native components (JNI code, native libraries) |
| Traffic interception | Intercepting HTTPS in Flutter-based apps using `Frida` |
| Game hacking | Memory manipulation in Android games as a demonstration of process introspection |

Key tools referenced in this section:

- **`Ghidra`** — deobfuscating ARM64 strings in Android binaries ([README.md:1012]())
- **`Frida`** — dynamic instrumentation for HTTPS interception, including Flutter certificate pinning bypass ([README.md:1015]())
- **`Qiling`** — emulating Android native libraries ([README.md:684]())

**Diagram: Android App Analysis Workflow**

```mermaid
flowchart LR
    APK["APK File"]
    JADX["jadx\n(Java decompilation)"]
    GHIDRA["Ghidra\n(native .so analysis)"]
    FRIDA["Frida\n(dynamic instrumentation)"]
    QILING["Qiling\n(native lib emulation)"]
    FINDINGS["Hardcoded keys,\nAPI endpoints,\nlogic bugs"]

    APK --> JADX
    APK --> GHIDRA
    APK --> FRIDA
    APK --> QILING
    JADX --> FINDINGS
    GHIDRA --> FINDINGS
    FRIDA --> FINDINGS
    QILING --> FINDINGS
```

Sources: [README.md:1004-1015]()

---

### Android Kernel Exploitation

This is the most technically deep subsection. It maps to specific subsystems of the Android kernel and specific CVEs.

#### Binder IPC

The Android `Binder` IPC driver is a historically significant attack surface. Resources cover:

- **CVE-2023-20938** — a `Binder` vulnerability with full analysis and exploitation write-up ([README.md:1019]())
- **Binder fuzzing** — methodology for fuzzing the `Binder` interface using `syzkaller` and custom harnesses ([README.md:1027]())

The `Binder` driver (`drivers/android/binder.c` in the Linux kernel) mediates all cross-process communication on Android. Vulnerabilities here can allow privilege escalation from a compromised app to the kernel.

#### Qualcomm Components

Qualcomm-specific attack surfaces are prominently represented:

| Component | CVE / Resource | Description |
|---|---|---|
| `TrustZone` | — | Attacking Android kernel via `QSEE` / Qualcomm TrustZone to gain kernel code execution |
| `DSP Driver` | — | Unexpectedly exploitable paths in the Qualcomm DSP driver |
| `GPU Driver` | GPUAF | Two methods for rooting Qualcomm-based Android phones via GPU attack |
| `Drivers (general)` | — | Google Project Zero research on Android driver attack surfaces |

Sources: [README.md:1019-1027]()

#### Modern Exploit Techniques

| Resource | Key Concept |
|---|---|
| In-the-wild Android exploit analysis (Project Zero) | How real-world attackers chain vulnerabilities |
| Exploiting Android's Hardened Memory Allocator (`Scudo`) | Bypassing `Scudo` mitigations |
| MTE (Memory Tagging Extension) bypass | CVE-2025-0072, bypassing hardware memory tagging on Pixel 8 |

**Diagram: Android Kernel Attack Surface Components**

```mermaid
graph TD
    KERNEL["Android Linux Kernel"]

    BINDER["Binder IPC Driver\n(drivers/android/binder.c)"]
    GPU["Qualcomm GPU Driver\n(GPUAF research)"]
    DSP["Qualcomm DSP Driver\n(Hexagon DSP)"]
    TZ["Qualcomm TrustZone\n(QSEE / EL3)"]
    DRIVER["Generic Android Drivers\n(Project Zero research)"]

    KERNEL --> BINDER
    KERNEL --> GPU
    KERNEL --> DSP
    KERNEL --> DRIVER
    KERNEL --> TZ

    CVE1["CVE-2023-20938\n(Binder use-after-free)"]
    GPUAF_RES["GPUAF\n(GPU-based rooting)"]
    DSP_RES["DSP Driver\n(unexpected exploit path)"]

    BINDER -.->|"covered by"| CVE1
    GPU -.->|"covered by"| GPUAF_RES
    DSP -.->|"covered by"| DSP_RES
```

Sources: [README.md:1016-1027]()

---

### Android Scudo Allocator

`Scudo` is Android's hardened userspace memory allocator, enabled by default in Android for `malloc`/`free` operations. It replaces `jemalloc` for security-sensitive allocations and includes mitigations such as chunk header integrity checks, quarantine, and randomized allocation.

The repository groups three resources specifically on `Scudo`:

| Resource | Focus |
|---|---|
| `Android: Scudo` (Technologeeks) | Introductory overview of `Scudo` internals |
| `Behind the Shield: Unmasking Scudo's Defenses` (Synacktiv) | Detailed analysis of `Scudo`'s defensive mechanisms and their weaknesses |
| `scudo Hardened Allocator — Unofficial Internals Documentation` (L3Harris) | In-depth unofficial documentation of `Scudo` implementation |

Understanding `Scudo` is a prerequisite for writing heap exploit primitives on modern Android. The USENIX WOOT 2024 paper referenced at [README.md:1023]() specifically covers exploiting Android's hardened memory allocator.

**Diagram: Scudo Allocator in the Android Memory Allocation Stack**

```mermaid
flowchart TD
    APP_CODE["Application / JNI Code"]
    LIBC["Bionic libc\n(malloc / free)"]
    SCUDO["Scudo Allocator\n(libscudo)"]
    KERNEL_MEM["Kernel Memory Management\n(mmap / brk)"]

    APP_CODE -->|"malloc() call"| LIBC
    LIBC -->|"delegates to"| SCUDO
    SCUDO -->|"mmap for large chunks"| KERNEL_MEM

    subgraph "Scudo Mitigations"
        M1["Chunk header integrity check"]
        M2["Quarantine (delayed free)"]
        M3["Randomized allocation order"]
        M4["Guard pages"]
    end

    SCUDO --- M1
    SCUDO --- M2
    SCUDO --- M3
    SCUDO --- M4
```

Sources: [README.md:1029-1033]()

---

## iOS

The iOS subsection covers both application-layer pentesting and kernel-level exploitation.

### Application-Layer Pentesting

| Resource | Description |
|---|---|
| iOS Pentesting Guide (Security Innovation) | Comprehensive guide covering data storage, traffic analysis, binary analysis |
| OWASP Mobile Security Testing Guide (MSTG) | Platform-agnostic methodology covering iOS and Android test cases |

The OWASP MSTG is the primary methodology reference for both platforms — it is referenced under iOS but applies to Android pentesting as well.

### iOS Kernel Exploitation

The iOS kernel exploitation resources reflect current research areas:

| Resource | Technique / Target |
|---|---|
| iOS kernel panic log analysis (8ksec) | Extracting crash information from `panic.ips` logs |
| Blasting Past iOS 18 | iOS 18 kernel exploitation technique |
| Emulating an iPhone in `QEMU` | Running iOS 14 in `QEMU` for analysis |
| CVE-2025-24200 — USB Restricted Mode bypass | First public analysis of Apple's USB Restricted Mode bypass (Quarkslab) |
| UNIX pipes for iOS kernel exploit primitives | Using `pipe` file descriptors as exploit primitives in the XNU kernel |

Sources: [README.md:1035-1045]()

**Diagram: iOS Security Research Toolchain and Targets**

```mermaid
flowchart TD
    TARGET_APP["iOS Application\n(IPA)"]
    TARGET_KERNEL["XNU Kernel"]
    TARGET_HW["Hardware Interface\n(USB Restricted Mode)"]

    TOOL_QEMU["QEMU\n(iOS 14 emulation)"]
    TOOL_FRIDA["Frida\n(dynamic instrumentation)"]
    TOOL_OWASP["OWASP MSTG\n(methodology)"]

    TARGET_APP -->|"analyzed with"| TOOL_FRIDA
    TARGET_APP -->|"tested against"| TOOL_OWASP
    TARGET_KERNEL -->|"emulated in"| TOOL_QEMU

    KERNEL_PRIM["UNIX pipe primitives\n(exploit primitives in XNU)"]
    CVE_USB["CVE-2025-24200\n(USB Restricted Mode bypass)"]
    IOS18["iOS 18 kernel\n(Blasting Past iOS 18)"]

    TARGET_KERNEL -.->|"exploited via"| KERNEL_PRIM
    TARGET_HW -.->|"bypassed by"| CVE_USB
    TARGET_KERNEL -.->|"targeted by"| IOS18
```

Sources: [README.md:1035-1045]()

---

## Cross-Platform Resources

The OWASP Mobile Security Testing Guide is the canonical cross-platform methodology reference and covers:

- Data storage security (keychain, SharedPreferences, SQLite)
- Cryptography verification
- Network communication testing
- Platform interaction (IPC, custom URL schemes)
- Anti-tampering and anti-reversing controls

It is listed under iOS in the repository ([README.md:1038]()) but applies equally to Android engagements.

---

## Resource Summary

| Category | Platform | Sub-topic | Notable Resources |
|---|---|---|---|
| App Reverse Engineering | Android | Static analysis | Android App RE 101, Ghidra ARM64 deobfuscation |
| Traffic Interception | Android | Dynamic analysis | Frida + Flutter HTTPS interception |
| Native Component Fuzzing | Android | Fuzzing | Introduction to Fuzzing Android Native Components |
| Forensics | Android | Artifact analysis | Android 14 Forensics |
| Kernel Exploitation | Android | Binder IPC | CVE-2023-20938, Binder Fuzzing |
| Kernel Exploitation | Android | Qualcomm | DSP driver, GPU (GPUAF), TrustZone |
| Heap Exploitation | Android | Scudo allocator | Synacktiv Scudo analysis, L3Harris documentation |
| Pentesting Methodology | iOS | App layer | iOS Pentesting Guide, OWASP MSTG |
| Kernel Exploitation | iOS | XNU | CVE-2025-24200, UNIX pipe primitives |
| Emulation | iOS | System emulation | QEMU-based iOS 14 emulation |

Sources: [README.md:1002-1045]()

---

# Page: Industrial and Automotive

# Industrial and Automotive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Automotive/automotive-security.md](docs/Automotive/automotive-security.md)
- [docs/ICS/Industrial-Control-Systems.md](docs/ICS/Industrial-Control-Systems.md)

</details>



This page covers the **Industrial and Automotive** security category as represented in the repository. It introduces the three sub-domains under this category—ICS/SCADA, automotive (CAN bus / ECU), and EV charger security—describes their scope, and maps them to the dedicated documentation files in the repository.

For detailed coverage of ICS and SCADA systems, see page [2.7.1](#2.7.1). For comprehensive automotive security resources, see page [2.7.2](#2.7.2). For tools used across both domains, see [2.9](#2.9). For defensive standards applicable to OT/ICS environments, see [2.10](#2.10).

---

## Domain Overview

The Industrial and Automotive category is distinct from general IoT security in that it covers **operational technology (OT)** environments where compromise carries physical-world consequences: power outages, pipeline shutdowns, vehicle control loss, and physical destruction of infrastructure.

The repository organizes this domain into three sub-areas:

| Sub-domain | Primary File | README Anchor | Key Concern |
|---|---|---|---|
| ICS / SCADA | `docs/ICS/Industrial-Control-Systems.md` | `#icsscada` | Critical infrastructure: power, water, oil & gas |
| Automotive / CAN | `docs/Automotive/automotive-security.md` | `#automotive-security` | Vehicle networks, ECUs, telematics APIs |
| EV Chargers | *(inline in README.md)* | `#ev-chargers` | Charging infrastructure attack surface |

Sources: [README.md:159-162](), [docs/ICS/Industrial-Control-Systems.md:1-5](), [docs/Automotive/automotive-security.md:1-4]()

---

## Repository Structure for This Domain

**Diagram: File and Section Structure for Industrial and Automotive**

```mermaid
graph TD
    README["README.md\n#industrial-and-automotive"]

    README --> ICS_SEC["#icsscada\n(inline resource list)"]
    README --> AUTO_SEC["#automotive-security\n(inline resource list)"]
    README --> EV_SEC["#ev-chargers\n(inline resource list)"]

    ICS_BADGE["ICS Badge\n(top of README.md)"] --> ICS_DOC
    AUTO_BADGE["AUTO Badge\n(top of README.md)"] --> AUTO_DOC

    ICS_DOC["docs/ICS/\nIndustrial-Control-Systems.md"]
    AUTO_DOC["docs/Automotive/\nautomotive-security.md"]

    ICS_DOC --> ICS_OVERVIEW["Overview\nKey ICS Components\nCurrent Challenges"]
    ICS_DOC --> ICS_ATTACKS["Attack Vectors\nNotable Incidents\nMalware Catalog"]
    ICS_DOC --> ICS_CVE["Critical CVEs\n2024-2025"]
    ICS_DOC --> ICS_BEST["Best Practices\nCompliance Standards"]
    ICS_DOC --> ICS_RESOURCES["Ultimate ICS\nResource Links"]

    AUTO_DOC --> AUTO_HISTORY["History 1990s-2025\nTimeline of Milestones"]
    AUTO_DOC --> AUTO_STANDARDS["International Standards\nRegional Table"]
    AUTO_DOC --> AUTO_TOOLS["Tools and Platforms\nHardware and Software"]
    AUTO_DOC --> AUTO_COMMUNITY["Communities and Events\nASRG, DEF CON CHV"]
    AUTO_DOC --> AUTO_THREATS["New and Emerging Threats\nAI, Supply Chain, EV"]
```

Sources: [README.md:23-28](), [README.md:159-162](), [docs/ICS/Industrial-Control-Systems.md:7-19](), [docs/Automotive/automotive-security.md:7-18]()

---

## ICS / SCADA

ICS and SCADA systems control physical processes in critical infrastructure. The repository dedicates `docs/ICS/Industrial-Control-Systems.md` to this sub-domain. A brief summary of what it covers:

**Core Components Documented**

| Component | Abbreviation | Role |
|---|---|---|
| Supervisory Control and Data Acquisition | SCADA | Central monitoring and control |
| Distributed Control System | DCS | Localized process automation |
| Programmable Logic Controller | PLC | Device-level control execution |
| Human Machine Interface | HMI | Operator interaction layer |
| Remote Terminal Unit | RTU | Field data acquisition |

**Industrial Protocols Covered:** Modbus, DNP3, OPC UA, Siemens S7, Profibus

**Notable Incidents Referenced**

| Incident | Year | Impact |
|---|---|---|
| Stuxnet | 2010 | Sabotaged Iran nuclear centrifuges via Siemens PLCs |
| Ukraine Power Grid | 2015 | 200,000+ residents lost power via Industroyer malware |
| Triton / Trisis | 2017 | Attacked Schneider Triconex safety systems |
| Colonial Pipeline | 2021 | Major US East Coast fuel disruption via ransomware |
| FrostyGoop | 2024–25 | Ukraine heating infrastructure sabotage |

**Compliance Standards Cited:** NIST SP 800-82, ISA/IEC 62443, ANSI/ISA 99, CISA guidance

For full detail, see page [2.7.1](#2.7.1).

Sources: [docs/ICS/Industrial-Control-Systems.md:32-97](), [docs/ICS/Industrial-Control-Systems.md:113-130]()

---

## Automotive Security

The automotive sub-domain tracks the evolution of vehicle hacking from early OBD-port access through modern cloud API and AI threats. The repository dedicates `docs/Automotive/automotive-security.md` to this sub-domain.

**Attack Surface Categories**

| Surface | Examples |
|---|---|
| In-vehicle network | CAN bus, OBD-II port, ECU firmware |
| Wireless / short-range | Bluetooth, NFC relay attacks, UWB keyless entry |
| Telematics / remote | Cellular-connected APIs (Kia, Tesla, Nissan) |
| Mobile and cloud | Mobile companion apps, backend API misconfigurations |
| Supply chain | Software dependencies, third-party ECU vendors |
| EV infrastructure | Charging station protocols, OCPP, Wallbox firmware |

**Key Hardware Tools Referenced**

| Tool | Repository / Link |
|---|---|
| `ELM327` | OBD-II USB adapter for CAN access |
| `CANtact` | Open-source CAN interface |
| `CANPico` | Raspberry Pi Pico-based CAN tool |
| `Macchina M2` | Automotive interface board |
| `Nano-CAN` | `github.com/mintynet/nano-can` |

**Key Software Tools Referenced**

| Tool | Type |
|---|---|
| `can-utils` | Linux CAN socket utilities |
| `ICSim` | Instrument Cluster Simulator for CAN practice |
| `UDSim` | UDS protocol simulator |
| `python-can` | Python CAN bus library |
| `CANalyse 2.0` | CAN traffic analysis |
| `CANToolz` | CAN bus exploitation framework |

**International Standards Table (excerpt)**

| Region | Standard |
|---|---|
| Global | ISO/SAE 21434, UNECE WP.29 R155/R156 |
| United States | SAE J3061, NHTSA Best Practices, Auto-ISAC |
| EU | UNECE WP.29, GDPR, ENISA Guidance |
| Japan | JASO TP18004 |
| China | GB/T 38629-2020, GB/T 37292-2018 |

For full detail, see page [2.7.2](#2.7.2).

Sources: [docs/Automotive/automotive-security.md:22-66](), [docs/Automotive/automotive-security.md:153-184](), [docs/Automotive/automotive-security.md:70-82]()

---

## EV Chargers

EV charger security is listed as a third sub-area in the README under `#ev-chargers`. It does not currently have a dedicated documentation file, unlike the ICS and Automotive sub-domains. Resources on EV charging security appear inline in `README.md` and as an emerging threat category in `docs/Automotive/automotive-security.md`.

Key themes referenced:
- Vulnerabilities in charging station firmware and communication protocols
- Exploitation of the **OCPP** (Open Charge Point Protocol) layer
- The Tesla Wall Connector exploit as a documented example of EV charger attack
- General EV infrastructure as part of the broader automotive attack surface

Sources: [README.md:159-162](), [docs/Automotive/automotive-security.md:210-216]()

---

## Sub-domain Relationship Diagram

**Diagram: Industrial and Automotive Sub-domain Mapping to Repository Resources**

```mermaid
graph LR
    IA["README.md\n#industrial-and-automotive"]

    IA --> SCADA["#icsscada"]
    IA --> AUTO["#automotive-security"]
    IA --> EV["#ev-chargers"]

    SCADA --> ICS_DOC["docs/ICS/\nIndustrial-Control-Systems.md"]
    AUTO --> AUTO_DOC["docs/Automotive/\nautomotive-security.md"]
    EV --> AUTO_DOC
    EV --> INLINE["Inline in README.md\n(no dedicated doc file)"]

    ICS_DOC --> PROTOCOLS["Modbus\nDNP3\nOPC UA\nSiemens S7"]
    ICS_DOC --> MALWARE["Stuxnet\nTriton\nIndustroyer\nFrostyGoop\nINTROCONTROLLER"]
    ICS_DOC --> STANDARDS_ICS["NIST SP 800-82\nISA/IEC 62443"]

    AUTO_DOC --> CAN["CAN bus\nOBD-II\nECU firmware"]
    AUTO_DOC --> TOOLS["can-utils\nICSim\nCANtact\nELM327"]
    AUTO_DOC --> STANDARDS_AUTO["ISO/SAE 21434\nUNECE WP.29\nSAE J3061"]
    AUTO_DOC --> COMMUNITY["ASRG\nDEF CON Car Hacking Village\nAuto-ISAC\nPwn2Own Automotive"]
```

Sources: [README.md:159-162](), [README.md:23-28](), [docs/ICS/Industrial-Control-Systems.md:1-45](), [docs/Automotive/automotive-security.md:1-67]()

---

## Threat Landscape Comparison

**Diagram: Attack Chain Comparison — ICS vs Automotive**

```mermaid
flowchart TD
    subgraph "ICS/SCADA Attack Chain"
        ICS1["IT Network\nspear-phishing\nVPN exploit"]
        ICS2["IT/OT Boundary\nfirewall bypass\njump host"]
        ICS3["HMI / Engineering\nWorkstation"]
        ICS4["PLC / RTU\nModbus DNP3 S7"]
        ICS5["Physical Process\npower water gas"]
        ICS1 --> ICS2 --> ICS3 --> ICS4 --> ICS5
    end

    subgraph "Automotive Attack Chain"
        A1["Remote Surface\ntelematics API\ncellular Bluetooth"]
        A2["Infotainment / TCU\nAndroid AUTOSAR"]
        A3["CAN Bus\nOBD-II port"]
        A4["ECU / BCM\nfirmware flash"]
        A5["Physical Systems\nbrakes steering engine"]
        A1 --> A2 --> A3 --> A4 --> A5
    end
```

Sources: [docs/ICS/Industrial-Control-Systems.md:57-69](), [docs/Automotive/automotive-security.md:39-65]()

---

## Where to Go Next

| Topic | Page |
|---|---|
| ICS/SCADA — full component breakdown, CVEs, malware catalog, standards | [2.7.1](#2.7.1) |
| Automotive — full history, CAN tools, standards table, communities | [2.7.2](#2.7.2) |
| Hardware tools used in OT/ICS and automotive contexts | [2.9](#2.9) |
| Defensive standards including threat modeling and secure development | [2.10](#2.10) |
| Lab environments for ICS and automotive practice | [2.12](#2.12) |

---

# Page: ICS and SCADA Security

# ICS and SCADA Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ICS/Industrial-Control-Systems.md](docs/ICS/Industrial-Control-Systems.md)
- [docs/awesome-collection.md](docs/awesome-collection.md)

</details>



This page documents Industrial Control Systems (ICS) and SCADA security as covered in this repository. It covers system architecture, known attack vectors, notable incidents, critical CVEs, ICS-specific malware, defensive standards, and curated external resources. The primary dedicated reference file is [docs/ICS/Industrial-Control-Systems.md]().

For the broader industrial and automotive domain context, see page [2.7](#2.7). For automotive-specific content (CAN bus, ECU, OBD), see page [2.7.2](#2.7.2).

---

## ICS Architecture and Core Components

ICS environments consist of layered systems that monitor and control physical processes. The components defined in [docs/ICS/Industrial-Control-Systems.md:34-39]() form the operational stack:

| Component | Full Name | Role |
|-----------|-----------|------|
| **SCADA** | Supervisory Control and Data Acquisition | Central monitoring and control of distributed field devices |
| **DCS** | Distributed Control System | Local control loops across production processes |
| **PLC** | Programmable Logic Controller | Field-level automation of discrete physical processes |
| **HMI** | Human Machine Interface | Operator-facing display and control panel for the system |
| **RTU** | Remote Terminal Unit | Remote field device that interfaces sensors/actuators to SCADA |

Industrial communication protocols used between these components:

| Protocol | Description |
|----------|-------------|
| `Modbus` | Serial/TCP protocol; no authentication by design |
| `DNP3` | Telecontrol protocol used in utilities |
| `OPC UA` | Platform-neutral service-oriented protocol |
| `Siemens S7` | Proprietary protocol for Siemens SIMATIC PLCs |
| `Profibus` | Process field bus for automation |

Sources: [docs/ICS/Industrial-Control-Systems.md:34-39]()

---

**Diagram: ICS Purdue Model — Component Relationships**

```mermaid
graph TD
  L4["Level 4: Enterprise IT\n(ERP, Business Systems)"]
  L35["Level 3.5: DMZ / Demilitarized Zone"]
  L3["Level 3: Operations / Site Control\n(Historian, Patch Mgmt)"]
  L2["Level 2: Area Supervisory Control\n(SCADA, DCS, HMI)"]
  L1["Level 1: Basic Control\n(PLC, RTU)"]
  L0["Level 0: Physical Process\n(Sensors, Actuators, Field Devices)"]

  L4 -->|"IT/OT boundary"| L35
  L35 --> L3
  L3 -->|"Industrial DMZ"| L2
  L2 -->|"Modbus / DNP3 / S7 / Profibus"| L1
  L1 -->|"Analog / Digital signals"| L0
```

Sources: [docs/ICS/Industrial-Control-Systems.md:22-39]()

---

## Current ICS Security Challenges

The following challenges are documented in [docs/ICS/Industrial-Control-Systems.md:43-52]():

- **Legacy devices** — No modern authentication or encryption; many ship with default credentials
- **Maximum availability priority** — Downtime is operationally unacceptable, making patching difficult
- **Insecure protocols** — `Modbus`, `DNP3`, and others have no built-in authentication or integrity checking
- **IT/OT convergence** — Connecting OT to corporate IT networks expands the attack surface significantly
- **Internet exposure** — Over 100,000 ICS devices were discovered on Shodan in 2024
- **Supply chain risks** — Third-party software and hardware components introduce unreviewed vulnerabilities
- **Human factors** — Misconfiguration, lack of training, and accidental insider actions

Sources: [docs/ICS/Industrial-Control-Systems.md:43-52]()

---

## Attack Vectors and Notable Incidents

[docs/ICS/Industrial-Control-Systems.md:57-69]() documents the following historical and modern incidents:

| Incident | Year | Impact |
|----------|------|--------|
| **Stuxnet** | 2010 | Sabotaged Iran's nuclear centrifuges by reprogramming Siemens S7 PLCs |
| **Maroochy Water Breach** | 2000 | Insider manipulated SCADA to release untreated sewage |
| **Ukraine Power Grid Attack** | 2015 | Malware (`Industroyer`) cut power to 200,000+ residents |
| **Triton/Trisis** | 2017 | Targeted Schneider Electric Triconex Safety Instrumented System (SIS) |
| **Colonial Pipeline Ransomware** | 2021 | Ransomware forced shutdown of the largest US fuel pipeline |
| **Ransomhub (Spain SCADA)** | 2024 | Locked out bioenergy SCADA, encrypted 400+ GB |
| **Fuxnet / FrostyGoop** | 2024–2025 | Sensor disruption (Russia gas/water) and Ukraine heating sabotage |
| **US/UK Water Utility PLC Hacks** | 2023–2024 | Iran-affiliated groups and hacktivists targeted exposed PLCs causing real outages |

Sources: [docs/ICS/Industrial-Control-Systems.md:57-69]()

---

**Diagram: ICS Attack Progression — From Initial Access to Physical Impact**

```mermaid
flowchart LR
  IA["Initial Access\n(Phishing, VPN vuln,\nUSB drop, Supply chain)"]
  LAT["Lateral Movement\n(IT network pivot,\nDMZ traversal)"]
  OT["OT Network Access\n(SCADA/DCS reach)"]
  DISC["ICS Reconnaissance\n(Protocol scan: Modbus,\nDNP3, S7, OPC UA)"]
  EXEC["Payload Execution\n(PLC reprogramming,\nHMI manipulation,\nSIS sabotage)"]
  PHYS["Physical Impact\n(Outage, equipment\ndamage, safety failure)"]

  IA --> LAT
  LAT --> OT
  OT --> DISC
  DISC --> EXEC
  EXEC --> PHYS
```

Sources: [docs/ICS/Industrial-Control-Systems.md:57-69]()

---

## Critical ICS Vulnerabilities (2024–2025)

From [docs/ICS/Industrial-Control-Systems.md:74-85]():

| Vendor | Product | CVE / Advisory | CVSS | Impact |
|--------|---------|----------------|------|--------|
| Siemens | TeleControl Server Basic SQL | `CVE-2025-40312` / `CVE-2025-40313` | — | SQL injection, remote access |
| Siemens | Industrial Edge Management | `CVE-2024-45032` | **10.0** | Unauthenticated remote code execution |
| Schneider Electric | Modicon M580 PLCs | `ICSA-25-035-04` | — | Remote code execution, persistence |
| ABB | MV Drives | `ICSA-25-112-04` | — | Privilege escalation |
| Viessmann | Vitogate 300 Climate Controller | Public PoC | — | Internet-exposed, RCE |
| Schneider Electric | Wiser Home WHC-5918A | `ICSA-25-112-03` | — | Unauthenticated remote control |

The live vulnerability feed is maintained at [CISA ICS-CERT Advisories](https://www.cisa.gov/news-events/cybersecurity-advisories?field_advisory_type_target_id=59136) (referenced at [docs/ICS/Industrial-Control-Systems.md:85]()).

Sources: [docs/ICS/Industrial-Control-Systems.md:74-85]()

---

## Infamous ICS-Targeted Malware

[docs/ICS/Industrial-Control-Systems.md:89-97]() catalogs the major malware families that specifically target industrial environments:

| Malware | Year | Target | Capability |
|---------|------|--------|------------|
| **Stuxnet** | 2010 | Siemens S7-315/S7-417 PLCs | PLC logic modification to destroy centrifuges |
| **Industroyer / CrashOverride** | 2016 | Ukrainian power grid | Native ICS protocol support (`IEC 104`, `IEC 101`, `GOOSE`, `OPC DA`) |
| **Triton / Trisis** | 2017 | Schneider Triconex SIS controllers | Safety system sabotage via `TriStation` protocol |
| **EKANS / Snake** | 2020 | OT processes broadly | Ransomware with ICS service/process kill list |
| **INCONTROLLER** | 2022 | Omron / Schneider PLCs | Modular state-sponsored toolkit for PLC manipulation |
| **Fuxnet** | 2024 | Russia gas/water sensors | Sensor data disruption and process interference |
| **FrostyGoop** | 2024 | Ukraine district heating (Lviv) | `Modbus TCP` commands to manipulate ENCO controllers |

Sources: [docs/ICS/Industrial-Control-Systems.md:89-97]()

---

**Diagram: ICS Malware Taxonomy — Capability Classification**

```mermaid
graph TD
  ICSMAL["ICS-Targeted Malware"]

  ICSMAL --> PLCMAL["PLC Logic Manipulation"]
  ICSMAL --> SISMAL["Safety System Attack"]
  ICSMAL --> GRIDMAL["Grid Protocol Abuse"]
  ICSMAL --> RW["Ransomware with OT Kill List"]
  ICSMAL --> SENSOR["Sensor / RTU Disruption"]

  PLCMAL --> Stuxnet["Stuxnet\n(Siemens S7 / Simatic Step 7)"]
  PLCMAL --> INCONTROLLER["INCONTROLLER\n(Omron / Schneider PLC)"]

  SISMAL --> Triton["Triton / Trisis\n(Schneider Triconex SIS\nvia TriStation protocol)"]

  GRIDMAL --> Industroyer["Industroyer / CrashOverride\n(IEC 101, IEC 104,\nGOOSE, OPC DA)"]

  RW --> EKANS["EKANS / Snake\n(OT process termination\nbefore encryption)"]

  SENSOR --> Fuxnet["Fuxnet\n(Gas/water sensor nodes)"]
  SENSOR --> FrostyGoop["FrostyGoop\n(Modbus TCP to ENCO controllers)"]
```

Sources: [docs/ICS/Industrial-Control-Systems.md:89-97]()

---

## Ransomware and Targeted OT Attacks

From [docs/ICS/Industrial-Control-Systems.md:100-109]():

- Ransomware targeting OT increased **46% in 2025** (Honeywell 2025 OT Threat Report)
- Groups actively targeting OT: `Cl0p`, `Ransomhub`, and ransomware-as-a-service (RaaS) operators
- **Manufacturing** accounts for approximately two-thirds of ICS ransomware victims (Dragos 2024 Year-in-Review)

**Primary OT attack vectors:**

| Vector | Description |
|--------|-------------|
| USB devices | Removable media used to air-gap cross; tracked by Proofpoint 2024 |
| RaaS (Ransomware-as-a-Service) | Commoditized access to OT-aware payloads |
| Supply chain compromise | Malicious components in vendor software/hardware |
| Initial Access Brokers (IABs) | Persistent access to OT networks sold on criminal markets |

Sources: [docs/ICS/Industrial-Control-Systems.md:100-109]()

---

## ICS Security Best Practices and Standards

Practices documented in [docs/ICS/Industrial-Control-Systems.md:113-128]():

**Technical Controls:**

- Segment OT/ICS from IT networks using air gaps, VLANs, or strict firewall rules
- Remove or restrict legacy insecure protocols (`Telnet`, `FTP`)
- Enforce strong authentication; eliminate all default credentials
- Deploy asset inventory and network baseline monitoring to detect anomalies
- Require MFA and VPN for all remote access to ICS

**Operational Controls:**

- Maintain periodic assessment and managed patching schedules aligned to vendor advisories
- Enforce physical access controls to ICS equipment
- Establish incident response plans and tested backup/recovery procedures
- Deliver security training to all OT/engineering staff

**Compliance Standards:**

| Standard | Scope |
|----------|-------|
| `NIST SP 800-82` | NIST Guide to Industrial Control Systems Security |
| `ISA/IEC 62443` | Series for industrial automation and control system security |
| `ANSI/ISA-99` | Legacy designation for ISA/IEC 62443 framework |
| CISA guidance | US government ICS advisories and binding operational directives |

Sources: [docs/ICS/Industrial-Control-Systems.md:113-128]()

---

**Diagram: ICS Defense Layers — Standards and Controls Mapping**

```mermaid
graph LR
  subgraph "Compliance Frameworks"
    NIST["NIST SP 800-82\n(ICS Security Guide)"]
    ISA62443["ISA/IEC 62443\n(IACS Security Standard)"]
    CISA["CISA BOD 22-01\n(Binding Operational Directive)"]
  end

  subgraph "Defense Controls"
    SEG["Network Segmentation\n(Air gap / VLAN / Firewall)"]
    AUTH["Strong Authentication\n(No default creds, MFA, VPN)"]
    MONITOR["Asset Inventory &\nAnomaly Detection"]
    PATCH["Managed Patching\n(Vendor advisory tracking)"]
    IR["Incident Response Plan\n(+ Backup / Recovery)"]
    PHYS["Physical Access Controls"]
  end

  NIST --> SEG
  NIST --> AUTH
  NIST --> MONITOR
  ISA62443 --> SEG
  ISA62443 --> PATCH
  ISA62443 --> AUTH
  CISA --> IR
  CISA --> PATCH
  CISA --> MONITOR
```

Sources: [docs/ICS/Industrial-Control-Systems.md:113-128]()

---

## Recent Research and Conference Insights

From [docs/ICS/Industrial-Control-Systems.md:133-139]():

- **Geopolitical factors** are driving ICS attacks: Ukraine conflict and US-China tensions are correlated with increased ICS targeting (JPCERT 2025 ICS Security Conference)
- **Malware reuse** dominates: Most active campaigns repurpose existing tools rather than deploying novel ICS malware
- **SEC Form 8-K** and new CISA reporting rules have improved incident disclosure transparency
- Manufacturing organizations are consistently the most targeted sector (Dragos 2024, Honeywell 2025)

Sources: [docs/ICS/Industrial-Control-Systems.md:133-139]()

---

## Curated External Resources

The following resources are compiled in [docs/ICS/Industrial-Control-Systems.md:142-158]() and referenced in the `README.md` ICS/SCADA section [README.md:159-161]():

**Authoritative References:**

| Source | Content |
|--------|---------|
| CISA ICS/SCADA Security Hub | Advisories, guidance, and incident response resources |
| CISA ICS Advisories feed | Real-time CVE and advisory feed for ICS products |
| Dragos ICS Threat Reports | Annual Year-in-Review (YIR), threat group profiles |
| Honeywell OT Threat Report 2025 | OT ransomware trends and statistics |
| Cyble Weekly ICS Vulnerabilities | Weekly product vulnerability summaries |
| Aon: Common ICS Attacks and Vulnerabilities | Attack taxonomy and case studies |
| SANS ICS Whitepapers | Academic and practitioner white papers |
| JPCERT/CC ICS Security Conference | Japanese CERT's annual ICS security conference insights |
| Check Point ICS Security Hub | Vendor overview and attack analysis |

**Standards Documents:**

| Document | URL Referenced In |
|----------|-------------------|
| NIST SP 800-82 | [docs/ICS/Industrial-Control-Systems.md:125]() |
| ISA/IEC 62443 Series | [docs/ICS/Industrial-Control-Systems.md:126]() |
| ANSI/ISA-99 | [docs/ICS/Industrial-Control-Systems.md:127]() |

**Collections:**

- `awesome-industrial-control-system-security` — curated ICS security resources list (referenced in `docs/awesome-collection.md` [docs/awesome-collection.md:52]())
- `ICS-Security-Products` — list of ICS security products (referenced in `docs/awesome-collection.md` [docs/awesome-collection.md:53]())
- `Awesome Industrial Protocols` — referenced in `README.md` [README.md:964]()

Sources: [docs/ICS/Industrial-Control-Systems.md:142-158](), [README.md:159-161](), [docs/awesome-collection.md:51-54]()

---

# Page: Automotive Security

# Automotive Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Automotive/automotive-security.md](docs/Automotive/automotive-security.md)
- [docs/awesome-collection.md](docs/awesome-collection.md)

</details>



This page documents the automotive security domain as covered in `docs/Automotive/automotive-security.md` and the `README.md` automotive section. It covers the history of car hacking research, the principal attack surfaces on modern vehicles, hardware and software tools used in automotive security research, international regulatory standards, active research communities, and emerging threat categories.

For coverage of industrial control systems security (ICS/SCADA, PLCs, Modbus, DNP3), see page [2.7.1](#2.7.1). For EV charger-specific resources listed in the main README, see the parent page [2.7](#2.7).

---

## Historical Overview

Automotive security research spans roughly three decades, evolving from wired physical access to fully remote, API-level exploitation. The timeline below reflects the periodization used in `docs/Automotive/automotive-security.md`.

**Timeline of Automotive Security Milestones**

```mermaid
timeline
    title "Automotive Security Research Timeline"
    section "1990s–2000s"
        "OBD port introduction" : "CAN bus standardized (1991)"
        "Wired access to ECUs" : "Proprietary, isolated systems"
    section "2010–2014"
        "Chevy Malibu remote hack (Wired, 2011)" : "Miller & Valasek: Ford Escape / Toyota Prius (2013)"
        "ELM327 USB adapters" : "can-utils released"
    section "2015–2018"
        "Jeep Cherokee UConnect (full remote takeover, 1M recall)" : "Tesla, BMW ConnectedDrive, Nissan Leaf attacked"
        "ICSim released" : "DEF CON Car Hacking Village founded"
    section "2019–2021"
        "python-can, Scapy/CAN widely adopted" : "Open Garages centralizes tutorials"
        "Software-centric vehicles" : "Remote exploitation common"
    section "2022–2025"
        "Telematics API mass exploitation (Kia, Acura, BMW, Tesla)" : "Nano-CAN, CANPico, M2 tooling"
        "ISO/SAE 21434 enforcement" : "Pwn2Own Automotive launched"
```

Sources: [docs/Automotive/automotive-security.md:22-65]()

---

## Attack Surface Map

Modern vehicles expose multiple attack surfaces across physical, wireless, and cloud layers. The following diagram maps these surfaces to the specific tools and techniques used to attack them.

**Automotive Attack Surface and Corresponding Tools**

```mermaid
graph TD
    subgraph "Physical Layer"
        OBD["OBD-II Port\n(ELM327, USBtin, USB2CAN)"]
        CAN["CAN Bus\n(can-utils, CANtact, CANPico, Nano-CAN, Macchina M2)"]
        ECU["ECU / Firmware\n(UDSim, pq-flasher)"]
    end

    subgraph "Wireless Layer"
        RF["Keyless Entry / UWB\n(UWBAD relay attack)"]
        BT["Bluetooth / BLE\n(Classic remote attacks)"]
        CELL["Cellular Telematics\n(J1939 bus, remote exploits)"]
    end

    subgraph "Application Layer"
        TELE["Telematics APIs\n(Kia, Tesla, BMW, Nissan, Skoda)"]
        APP["Mobile App\n(OEM companion apps)"]
        CLOUD["Cloud Backend\n(API endpoints)"]
    end

    OBD --> CAN
    CAN --> ECU
    RF --> CAN
    BT --> CAN
    CELL --> TELE
    TELE --> CLOUD
    APP --> CLOUD
    CLOUD --> TELE
```

Sources: [docs/Automotive/automotive-security.md:59-65](), [docs/Automotive/automotive-security.md:130-132]()

---

## Landmark Incidents

| Year | Incident | Impact |
|------|----------|--------|
| 2011 | Chevy Malibu remote hack | Proof-of-concept over Bluetooth/cellular |
| 2013 | Miller & Valasek — Ford Escape / Toyota Prius | Steering, acceleration, GPS spoofing via physical CAN |
| 2015 | Jeep Cherokee UConnect (`uconnect`) | Full remote takeover via cellular; ~1.4M vehicle recall |
| 2015 | BMW ConnectedDrive | Remote door unlock on 2.2M vehicles |
| 2015 | Nissan Leaf | Climate control via unauthenticated REST API |
| 2016 | Tesla Model S | Remote brake control via `can-utils`-style CAN injection |
| 2019–2022 | Škoda Mobile App, Kia API | Telematics API bugs exposing location, remote start |
| 2022+ | Tesla Wall Connector | Exploit via charge port connector (Synacktiv) |

Sources: [docs/Automotive/automotive-security.md:40-65]()

---

## Hardware Tools

The following hardware interfaces are used for automotive security research. Each tool maps to a specific connectivity role.

**Hardware Tool Taxonomy**

```mermaid
graph LR
    subgraph "CAN Interface Devices"
        ELM327["ELM327\n(OBD-II USB/BT dongle)"]
        CANtact["CANtact\n(linklayer/cantact)"]
        CANPico["CANPico\n(canislabs/canpico)"]
        M2["Macchina M2\n(macchina.cc)"]
        NanoCAN["Nano-CAN\n(mintynet/nano-can)"]
        USBtin["USBtin\n(fischl.de/usbtin)"]
        USB2CAN["USB2CAN\n(8devices)"]
    end

    subgraph "OBD Kill / Badge"
        OBDKILL["OBD-KILL\n(intrepidcs CHV badge)"]
    end

    ELM327 -->|"reads/writes OBD-II PIDs"| CANBUS["Vehicle CAN Bus"]
    CANtact -->|"open hardware CAN-USB"| CANBUS
    CANPico -->|"RP2040 based CAN"| CANBUS
    M2 -->|"Arduino-compatible gateway"| CANBUS
    NanoCAN -->|"minimal CAN injector"| CANBUS
    USBtin -->|"USB-CAN bridge"| CANBUS
    USB2CAN -->|"USB-CAN adapter"| CANBUS
    OBDKILL -->|"denial-of-service / badge"| CANBUS
```

Sources: [docs/Automotive/automotive-security.md:153-163]()

---

## Software Tools and Libraries

**Software Tool Reference**

```mermaid
graph TD
    subgraph "can-utils (linux-can/can-utils)"
        candump["candump\n(capture CAN frames)"]
        cansend["cansend\n(inject CAN frames)"]
        cangen["cangen\n(generate random traffic)"]
        canplayer["canplayer\n(replay captures)"]
    end

    subgraph "Simulation"
        ICSim["ICSim\n(zombieCraig/ICSim)\nInstrument Cluster Simulator"]
        UDSim["UDSim\n(zombieCraig/UDSim)\nUDS protocol simulator"]
    end

    subgraph "Analysis Tools"
        CANalyse["CANalyse 2.0\n(canalyse/CANalyse-2.0)"]
        CANToolz["CANToolz\n(eik00d/CANToolz)"]
        CANalyzat0r["CANalyzat0r\n(schutzwerk/CANalyzat0r)"]
    end

    subgraph "Libraries"
        pythoncan["python-can\n(pypi: python-can)"]
        scapycan["Scapy CAN Layer\n(secdev/scapy)"]
    end

    subgraph "Specialized"
        pqflasher["pq-flasher\n(I-CAN-hack/pq-flasher)\nVW/Audi ECU flash"]
        Carpunk["Carpunk\n(souravbaghz/Carpunk)"]
    end

    pythoncan --> CANalyse
    pythoncan --> CANToolz
    candump -->|"log files fed into"| CANalyse
    ICSim -->|"virtual CAN interface\nvcan0"| candump
```

Sources: [docs/Automotive/automotive-security.md:165-183]()

---

## Key Tool Repository References

| Tool | Repository / Source | Role |
|------|--------------------|----|
| `can-utils` | `github.com/linux-can/can-utils` | Low-level CAN frame send/receive/replay |
| `ICSim` | `github.com/zombieCraig/ICSim` | Instrument cluster simulation over virtual CAN |
| `UDSim` | `github.com/zombieCraig/UDSim` | UDS (ISO 14229) protocol simulation |
| `python-can` | `pypi.org/project/python-can/` | Python library for CAN bus access |
| `Scapy CAN Layer` | `secdev/scapy` | Packet crafting/dissection for CAN |
| `CANalyse 2.0` | `github.com/canalyse/CANalyse-2.0` | CAN traffic analysis |
| `CANToolz` | `github.com/eik00d/CANToolz` | Modular CAN attack framework |
| `CANalyzat0r` | `github.com/schutzwerk/CANalyzat0r` | Qt-based CAN analysis |
| `Nano-CAN` | `github.com/mintynet/nano-can` | Minimal CAN injection device |
| `CANtact` | `linklayer.github.io/cantact/` | Open hardware CAN interface |
| `CANPico` | `canislabs.com/canpico/` | Raspberry Pi Pico CAN interface |
| `Macchina M2` | `macchina.cc` | Arduino-based OBD-II gateway |
| `pq-flasher` | `github.com/I-CAN-hack/pq-flasher` | VW/Audi ECU flashing |
| `Carpunk` | `github.com/souravbaghz/Carpunk` | CAN bus attack toolkit |

Sources: [docs/Automotive/automotive-security.md:153-183]()

---

## Standards and Regulations

The following table mirrors the regional standards structure documented in `docs/Automotive/automotive-security.md`.

| Region | Key Standards / Regulations | Regulatory Bodies |
|--------|----------------------------|--------------------|
| **Global** | ISO/SAE 21434 (Cybersecurity Engineering), UNECE WP.29 R155/R156 | ISO, SAE, UNECE. Adopted by most OEMs. |
| **United States** | SAE J3061, NHTSA Cybersecurity Best Practices, Auto-ISAC Best Practices, NIST 800 Series | NHTSA, SAE, Auto-ISAC, NIST. J3061 precedes ISO/SAE 21434. |
| **EU** | UNECE WP.29 R155/R156, GDPR, ENISA Guidance | UNECE, European Commission, ENISA |
| **Japan** | UNECE WP.29, JASO TP18004 | JAMA, JASO, MLIT |
| **China** | GB/T 38629-2020, GB/T 37292-2018 | MIIT, CCC. Required for type approvals. |
| **South Korea** | UNECE WP.29, KATRI Guidance | KATRI, MOLIT |
| **UK** | UNECE WP.29, DCMS Code of Practice, NCSC Guidance | DVSA, DCMS, NCSC |
| **Australia** | UNECE WP.29, ACSC Guidance | Dept. of Infrastructure, ACSC |
| **Germany** | IT Security Catalogue (BNetzA), UNECE WP.29 | BNetzA |

**Standards Hierarchy**

```mermaid
graph TD
    UNECE["UNECE WP.29 R155/R156\n(Global Homologation)"]
    ISO21434["ISO/SAE 21434\n(Cybersecurity Engineering Process)"]
    J3061["SAE J3061\n(US Precursor to ISO/SAE 21434)"]
    NHTSA["NHTSA Best Practices\n(US Voluntary)"]
    AutoISAC["Auto-ISAC Best Practices\n(US Industry)"]
    JASO["JASO TP18004\n(Japan)"]
    GBT["GB/T 38629-2020\n(China)"]
    DCMS["DCMS Code of Practice\n(UK)"]
    ENISA["ENISA Guidance\n(EU)"]

    UNECE --> ISO21434
    ISO21434 --> J3061
    ISO21434 --> NHTSA
    ISO21434 --> JASO
    ISO21434 --> GBT
    ISO21434 --> DCMS
    UNECE --> ENISA
    NHTSA --> AutoISAC
```

Sources: [docs/Automotive/automotive-security.md:69-82]()

---

## Communities and Events

| Community / Event | Type | Description |
|-------------------|------|-------------|
| DEF CON Car Hacking Village (`carhackingvillage.com`) | Conference / CTF | Annual hands-on hacking events; global reach |
| ASRG (`asrg.io`) | Research group | Automotive Security Research Group; global chapters |
| Open Garages (`github.com/openGarages`) | Forum / Repo | Tutorials, datasets, simulation kits |
| Auto-ISAC (`automotiveisac.com`) | Industry ISAC | Threat intelligence sharing; published best practices |
| Car Hacking Village @ DefCamp | Conference | European CTF and research venue |
| Pwn2Own Automotive | Bug bounty event | Live exploitation contest targeting production vehicles |
| escar Europe | Academic conference | Embedded Security in Cars; peer-reviewed papers |

Sources: [docs/Automotive/automotive-security.md:134-142]()

---

## Research Resources

| Resource | Type | Notes |
|----------|------|-------|
| *The Car Hacker's Handbook* (Craig Smith, No Starch Press) | Book | Foundational reference; covers CAN, UDS, fuzzing |
| *Hacking Connected Cars* | Book | Techniques and procedures |
| ASRG YouTube | Video | Conference talks and tutorials |
| Car Hacking Village YouTube | Video | DEF CON session recordings |
| CANisLabs Blog (`kentindell.github.io`) | Blog | CAN protocol internals |
| CANBusHack Blog (`canbushack.com/blog/`) | Blog | Practical CAN security |
| Upstream Security Global Automotive Cybersecurity Report | Annual survey | Industry-wide trends and statistics |
| VicOne Automotive Zero-Day Database | Vulnerability tracking | Live CVE and 0-day tracking |
| arXiv UWBAD paper (`arxiv.org/abs/2407.00682`) | Research paper | UWB keyless entry relay attacks |
| arXiv SAE J1939 attacks (`arxiv.org/abs/2406.00810`) | Research paper | Heavy-duty transport CAN attacks |
| ScienceDirect HD vehicle security review | Research paper | Heavy vehicle vulnerability review |
| MDPI Sensors SDV survey | Research survey | Software-Defined Vehicle security frameworks |

Sources: [docs/Automotive/automotive-security.md:85-105]()

---

## Emerging and Modern Threats

The section `docs/Automotive/automotive-security.md` at [docs/Automotive/automotive-security.md:210-217]() identifies five active emerging threat categories:

```mermaid
graph LR
    subgraph "Emerging Threats (2022–2025)"
        AI["AI Security and\nPrompt Injection\n(LLM-equipped vehicles)"]
        SUPPLY["Automotive Software\nSupply Chain Security\n(FOSSA, GitGuardian)"]
        TELE["Connected Mobility and\nTelematics API Security\n(Kia, Tesla, BMW bugs)"]
        EV["EV Charging Infrastructure\nVulnerabilities\n(Tesla Wall Connector)"]
        RANSOM["Ransomware and\nData Breach Response\n(OEM / supplier targeting)"]
    end
```

**Supply chain tooling** cited in the repository includes:
- `FOSSA` (`fossa.com/industries/manufacturing-autos/`) — open-source license and vulnerability scanning for automotive software
- `GitGuardian` (`gitguardian.com/industries/automotive`) — secrets detection in automotive codebases

**EV-specific** research is further documented in the EV Chargers section of the repository (see [README.md:162]()) and the parent page [2.7](#2.7).

Sources: [docs/Automotive/automotive-security.md:210-223]()

---

## Getting Started

The `docs/Automotive/automotive-security.md` document provides a direct onboarding path at [docs/Automotive/automotive-security.md:109-114]():

1. **Read** — *The Car Hacker's Handbook* for foundational CAN/ECU/UDS knowledge.
2. **Practice** — Use `ICSim` on a virtual CAN interface (`vcan0`), or connect `ELM327` / `CANtact` to a physical test bench.
3. **Engage** — Join ASRG chapters, Open Garages GitHub, and attend DEF CON Car Hacking Village.
4. **Stay current** — Monitor Upstream Reports, VicOne zero-day database, and arXiv automotive security papers.

The `Awesome Vehicle Security` list (`github.com/jaredthecoder/awesome-vehicle-security`) and `wtsxDev/Vehicle-Security` are listed as curated entry points under the Lists & Platforms section at [docs/Automotive/automotive-security.md:177-183]().

For the broader curated index of automotive-adjacent awesome lists (including `awesome-canbus`, `awesome-linbus`, `awesome-automotive-can-id`), see the Awesome Collection index at page [3](#3).

Sources: [docs/Automotive/automotive-security.md:109-114](), [docs/Automotive/automotive-security.md:177-183](), [docs/awesome-collection.md:43-48]()

---

# Page: Payment Systems Security

# Payment Systems Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the payment systems security resources catalogued in the repository, covering two sub-topics: ATM penetration testing and the Payment Village community. The scope is intentionally narrow — the repository treats payment systems as a distinct embedded/hardware security domain rather than as a general financial security or web application security topic.

For NFC and RFID-based contactless payment security (including EMV protocol research), see [Wireless Protocols (2.2)](#2.2). For physical hardware attack techniques that apply broadly to payment terminals and ATMs, see [Hardware Attacks (2.1)](#2.1).

---

## Repository Structure for This Section

**Diagram: Payment Systems in `README.md` Section Hierarchy**

```mermaid
graph TD
    README["README.md"]
    TOC_PAY["TOC: Payment Systems\nlines 163-165"]
    SEC_PAY["## Payment Systems\nline 1081"]
    SEC_ATM["### ATM Hacking\nline 1083"]
    SEC_PV["### Payment Village\nline 1090"]
    R1["Introduction to ATM Penetration Testing\nline 1085"]
    R2["Pwning ATMs for Fun and Profit\nline 1086"]
    R3["Jackpotting ATMs Redux - Barnaby Jack\nline 1087"]
    R4["Root Shell on Credit Card Terminal\nline 1088"]
    R5["Payment Village\nline 1092"]
    NFC["### NFC/RFID\nline 563"]
    EMV["SoK: Security of EMV Contactless Payment Systems\nline 567"]

    README --> TOC_PAY
    README --> SEC_PAY
    SEC_PAY --> SEC_ATM
    SEC_PAY --> SEC_PV
    SEC_ATM --> R1
    SEC_ATM --> R2
    SEC_ATM --> R3
    SEC_ATM --> R4
    SEC_PV --> R5
    README --> NFC
    NFC --> EMV
```

Sources: [README.md:163-165](), [README.md:1081-1093](), [README.md:563-567]()

---

## ATM Hacking

The ATM hacking sub-section ([README.md:1083-1088]()) focuses on penetration testing and exploitation of automated teller machines. ATMs are embedded systems running general-purpose operating systems (typically Windows Embedded or Windows 10 IoT), and they expose attack surfaces at the hardware, OS, application, and network layers.

The canonical attack class documented here is **jackpotting** — forcing an ATM to dispense cash without authorization. Barnaby Jack's 2010 presentation is cited as the foundational reference, demonstrating both black-box and network-based jackpotting techniques.

### ATM Attack Surface Overview

**Diagram: ATM System Layers and Attack Entry Points**

```mermaid
graph LR
    subgraph "Physical Layer"
        DISP["Cash Dispenser\nHardware Module"]
        PIN["PIN Pad\nEPP Module"]
        CARD["Card Reader\nICR/MCR"]
    end

    subgraph "Application Layer"
        XFS["XFS/CEN\nMiddleware"]
        APP["ATM Application\nNCR/Wincor/Diebold"]
    end

    subgraph "OS Layer"
        OS["Windows Embedded\nor Windows 10 IoT"]
    end

    subgraph "Network Layer"
        NET["TCP/IP\nBank Backend"]
        HSM["Hardware Security\nModule"]
    end

    subgraph "Attack Vectors"
        JACKPOT["Jackpotting\nBlack-box / Network"]
        USB_ATK["USB Malware\nDirect OS Compromise"]
        NETMAN["Network MITM\nTransaction Intercept"]
        TERM_ATK["Terminal RCE\nRoot Shell"]
    end

    DISP --> XFS
    PIN --> XFS
    CARD --> XFS
    XFS --> APP
    APP --> OS
    OS --> NET
    NET --> HSM

    JACKPOT -.->|"targets"| XFS
    USB_ATK -.->|"targets"| OS
    NETMAN -.->|"targets"| NET
    TERM_ATK -.->|"targets"| APP
```

Sources: [README.md:1083-1088]()

### Resource Summary

| Resource | Format | Topic |
|---|---|---|
| Introduction to ATM Penetration Testing | Video | ATM pentest methodology overview |
| Pwning ATMs for Fun and Profit | Video | Exploitation techniques |
| Jackpotting ATMs Redux — Barnaby Jack | Video | Black-box and network jackpotting |
| Root Shell on Credit Card Terminal | Article | Yomani payment terminal exploitation |

Sources: [README.md:1085-1088]()

### Credit Card Terminal Research

The `Root Shell on Credit Card Terminal` resource ([README.md:1088]()) documents a real-world compromise of the Yomani credit card terminal. This is distinct from ATM research — it targets point-of-sale (POS) hardware directly, demonstrating that embedded Linux terminals used in retail payment can be exploited for a root shell. Techniques from the [Firmware Security (2.3)](#2.3) and [Hardware Attacks (2.1)](#2.1) categories directly apply here.

---

## Payment Village

The Payment Village ([README.md:1090-1092]()) is a security conference community (affiliated with DEF CON) that runs CTF challenges, workshops, and talks focused on payment technology security. It parallels other "villages" in the repository's community landscape, such as the ICS Village and Car Hacking Village referenced in [Industrial and Automotive (2.7)](#2.7).

**Diagram: Payment Village in the Repository's Community Ecosystem**

```mermaid
graph TD
    subgraph "README.md: ## Research and Community"
        VILLAGES["### Villages\nlines 1509-1512"]
        IOT_V["IoT Village\niotvillage.org"]
        RF_V["RF Hackers\nrfhackers.com"]
    end

    subgraph "README.md: ## Payment Systems"
        PV["### Payment Village\nline 1090"]
        PV_LINK["paymentvillage.org\nline 1092"]
    end

    subgraph "README.md: ## Industrial and Automotive"
        ICS_V["ICS Village\nicsvillage.com"]
        CAR_V["Car Hacking Village\ncarhackingvillage.com"]
    end

    PV --> PV_LINK
    VILLAGES --> IOT_V
    VILLAGES --> RF_V
    ICS_V -.->|"same village model"| PV_LINK
    CAR_V -.->|"same village model"| PV_LINK
```

Sources: [README.md:1090-1092](), [README.md:1509-1512](), [README.md:1059-1063]()

---

## Relationship to Other Security Domains

Payment system security overlaps with several other categories in the repository. The diagram below maps those overlaps to specific `README.md` sections.

**Diagram: Payment Security Cross-Domain Dependencies**

```mermaid
graph TD
    PAY["## Payment Systems\nlines 1081-1093"]

    HW["## Hardware Attacks\nUART / JTAG / SWD\nlines 244-361"]
    FW["## Firmware Security\nlines 617-872"]
    NFC["### NFC/RFID\nlines 563-567"]
    MOB["## Mobile Application Security\nlines 1002-1044"]

    PAY_ATM["### ATM Hacking\nlines 1083-1088"]
    PAY_PV["### Payment Village\nlines 1090-1092"]

    PAY --> PAY_ATM
    PAY --> PAY_PV

    PAY_ATM -.->|"ATM hardware debug\ninterfaces"| HW
    PAY_ATM -.->|"ATM firmware\nextraction and RE"| FW
    NFC -.->|"EMV contactless\nprotocol security"| PAY
    MOB -.->|"mobile payment\napp security"| PAY
```

Sources: [README.md:163-165](), [README.md:1081-1093](), [README.md:563-567](), [README.md:244-244](), [README.md:617-617](), [README.md:1002-1002]()

### EMV and Contactless Payment

The NFC/RFID section ([README.md:567]()) includes a link to *SoK: Security of EMV Contactless Payment Systems*, which covers the protocol-level security of chip-and-tap payment standards. This resource is not grouped under `## Payment Systems` in the repository but is the primary academic reference for contactless payment security. Techniques from `### NFC/RFID` ([README.md:563-567]()) — including relay attacks and card cloning — apply directly to contactless payment terminals.

---

## Scope Boundaries

| Topic | Covered in This Section | Covered Elsewhere |
|---|---|---|
| ATM jackpotting | ✅ `### ATM Hacking` | — |
| Credit card terminal exploitation | ✅ `### ATM Hacking` | — |
| EMV contactless protocol | ❌ | `### NFC/RFID` ([2.2](#2.2)) |
| Mobile payment app pentesting | ❌ | `## Mobile Application Security` ([2.6](#2.6)) |
| Payment hardware debug interfaces | ❌ | `## Hardware Attacks` ([2.1](#2.1)) |
| Payment firmware extraction | ❌ | `## Firmware Security` ([2.3](#2.3)) |
| Conference/community | ✅ `### Payment Village` | `### Villages` in Research and Community ([2.13](#2.13)) |

Sources: [README.md:163-165](), [README.md:1081-1093](), [README.md:563-567]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the curated tools section of the repository, which is found under the `## Tools` section of [README.md:1096-1218](). It covers hardware tools for physical device interaction, software exploitation and analysis frameworks, fuzzing tools, purpose-built pentesting operating systems, and search engines for device discovery.

This section is about *tooling* rather than technique. For technique-level guidance on how these tools are applied, see the relevant category pages: hardware technique context is in page 2.1 (Hardware Attacks), firmware analysis tools in page 2.3 (Firmware Security), and wireless protocol tools in page 2.2 (Wireless Protocols).

---

## Overview

The Tools section is organized into five top-level subcategories in the README:

| Subcategory | README Anchor | Line Range |
|---|---|---|
| Hardware Tools | `#hardware-tools` | [README.md:1098-1139]() |
| Software Tools | `#software-tools` | [README.md:1141-1158]() |
| Fuzzing Tools | `#fuzzing-tools` | [README.md:1160-1191]() |
| Pentesting Operating Systems | `#pentesting-operating-systems` | [README.md:1193-1203]() |
| Search Engines | `#search-engines` | [README.md:1204-1218]() |

**Tool taxonomy diagram** — mapping README section structure to specific tools:

```mermaid
graph TD
    T["README.md ## Tools"]

    T --> HW["### Hardware Tools"]
    T --> SW["### Software Tools"]
    T --> FZ["### Fuzzing Tools"]
    T --> OS["### Pentesting Operating Systems"]
    T --> SE["### Search Engines"]

    HW --> HW_MP["#### Multi-Purpose\nJTAGulator, Logic Analyzer, EEPROM Reader"]
    HW --> HW_DBG["#### Debug Adapters\nST-Link, J-Link, FTDI, Black Magic Probe"]
    HW --> HW_SDR["#### RF/SDR\nHackRF, RTL-SDR"]
    HW --> HW_USB["#### USB\nFaceDancer21, RfCat, NullSec Ducky Payloads"]
    HW --> HW_FZ["#### Flipper Zero\nNullSec Flipper Suite, PineFlip"]
    HW --> HW_H5["#### Hak5\nHak5 Field Kits, NullSec Pineapple Suite"]

    SW --> SW_EX["#### Exploitation Frameworks\nBlueSploit, RouterSploit, Expliot, FAT, PENIOT"]
    SW --> SW_FW["#### Firmware Analysis\nSamsung Firmware Magic"]

    FZ --> FZ_F["#### Fundamentals"]
    FZ --> FZ_I["#### IoT-Specific Fuzzing\nFIRM-AFL, Snipuzz, Fuzzowski"]
    FZ --> FZ_T["#### Tools\nAFL++, Boofuzz, Syzkaller, Frankenstein"]

    OS --> OS_ITEMS["AttifyOS, EmbedOS, IoT-PTv OS\nDragon OS, Skywave Linux, Sigint OS"]

    SE --> SE_ITEMS["Shodan, Censys, ZoomEye\nBinaryEdge, FCC ID Database, Wigle"]
```

Sources: [README.md:1096-1218]()

---

## Hardware Tools

Hardware tools span four use cases: multi-purpose bus probing, debug interface adapters, RF/SDR, and USB attack platforms. The repository lists these across several sub-sections.

**Hardware tool–to–interface mapping diagram** — maps each physical tool to the debug interfaces and attack types it supports:

```mermaid
graph LR
    BP["Bus Pirate\nsparkfun.com/12942"]
    JTG["JTAGulator\nadafruit.com/1550"]
    SL["Logic Analyzer\nsaleae.com"]
    STL["ST-Link\nst.com/stlinkv2"]
    JLK["Segger J-Link\nsegger.com"]
    BMP["Black Magic Probe\nblack-magic.org"]
    FTDI["FTDI Adapters\nftdichip.com"]
    HRF["HackRF\ngreatscottgadgets.com/hackrf"]
    RTLSDR["RTL-SDR\nrtl-sdr.com"]
    FD21["FaceDancer21\nint3.cc/facedancer21"]
    RFC["RfCat\nint3.cc/rfcat"]
    FPZ["Flipper Zero\nflipperzero.one"]
    SHK["The Shikra\nint3.cc/shikra"]
    ABG["Attify Badge\nattify-store.com"]
    EEPROM["EEPROM Reader/SOIC Cable\nsparkfun.com/13153"]

    BP -->|"SPI, I2C, UART, JTAG"| INT["Physical Bus Interfaces"]
    JTG -->|"JTAG pin identification"| INT
    SL -->|"signal capture"| INT
    STL -->|"SWD, JTAG"| DBG["Debug Interfaces"]
    JLK -->|"SWD, JTAG, ARM"| DBG
    BMP -->|"SWD, JTAG"| DBG
    FTDI -->|"UART, SPI"| INT
    HRF -->|"TX/RX 1 MHz–6 GHz"| RF["RF / SDR"]
    RTLSDR -->|"RX only, 25 MHz–1.7 GHz"| RF
    FD21 -->|"USB host emulation"| USB["USB Attack"]
    RFC -->|"Sub-GHz ISM bands"| RF
    FPZ -->|"Sub-GHz, NFC, RFID, IR, BLE, BadUSB"| RF
    SHK -->|"USB to serial, JTAG, SPI, I2C"| INT
    ABG -->|"UART, JTAG, SPI, I2C"| INT
    EEPROM -->|"SPI flash read"| INT
```

Sources: [README.md:1098-1139]()

### Multi-Purpose Tools

| Tool | Primary Function | Notes |
|---|---|---|
| Bus Pirate | Universal bus probe | SPI, I2C, UART, JTAG, 1-Wire; listed at [README.md:1100-1101]() |
| JTAGulator | JTAG/UART pin identification | Scans 24 channels to find JTAG/UART pinouts |
| Logic Analyzer (Saleae) | Signal capture/decode | Protocol decode for SPI, I2C, UART, CAN, etc. |
| EEPROM Reader/SOIC Cable | SPI flash extraction | Clip-on read from in-circuit flash chips |
| Attify Badge | Multipurpose IoT interface | UART, JTAG, SPI, I2C in one USB device |
| The Shikra | USB to UART/JTAG/SPI/I2C | Commercial device for hardware pentesting |

### Debug Adapters

| Adapter | Target Interface | Use Case |
|---|---|---|
| ST-Link v2 | SWD, JTAG | STM32, STM8 microcontrollers |
| Segger J-Link | SWD, JTAG | Wide ARM Cortex-M/A/R support, ITM trace |
| FTDI-based Adapters | UART, SPI, I2C via bitbang | Low-cost serial and bus access |
| Black Magic Probe | SWD, JTAG | Open source, embeds GDB server on-device |

### RF/SDR Tools

| Tool | Frequency Range | TX/RX | Primary Use |
|---|---|---|---|
| HackRF | 1 MHz–6 GHz | TX + RX | Full-spectrum RF analysis, replay attacks |
| RTL-SDR | 25 MHz–1.7 GHz | RX only | Passive monitoring, 433 MHz, GSM, ADS-B |
| RfCat | Sub-GHz ISM bands | TX + RX | 315/433/868/915 MHz protocol research |

### USB Attack Hardware

- **FaceDancer21**: Emulates USB devices from Python. Useful for USB fuzzing and HID attacks ([README.md:1126]()).
- **NullSec Ducky Payloads** (`github.com/bad-antics/nullsec-ducky-payloads`): Rubber Ducky BadUSB payloads for credential extraction, reverse shells, and recon across Windows, macOS, Linux ([README.md:1128]()).

### Flipper Zero Ecosystem

The Flipper Zero has two companion tools listed in the repository ([README.md:1131-1134]()):

| Tool | GitHub | Purpose |
|---|---|---|
| NullSec Flipper Suite | `bad-antics/nullsec-flipper-suite` | RF analysis, RFID/NFC cloning, BadUSB, IR, wireless pentesting payloads |
| PineFlip | `bad-antics/pineflip` | Linux companion app with GTK4/libadwaita: screen mirror, file manager, firmware management |

### Hak5 Tools

| Tool | GitHub | Purpose |
|---|---|---|
| Hak5 Field Kits | `hakshop.com` | WiFi Pineapple, Bash Bunny, Shark Jack physical kits |
| NullSec Pineapple Suite | `bad-antics/nullsec-pineapple-suite` | 60+ WiFi Pineapple payloads: deauth, evil twin, handshake capture, PMKID, network recon |

Sources: [README.md:1098-1139]()

---

## Software Tools

### Exploitation Frameworks

The repository lists eleven exploitation frameworks under `#### Exploitation Frameworks` ([README.md:1142-1154]()):

**Software framework taxonomy diagram** — maps framework names to their targets:

```mermaid
graph TD
    FW["#### Exploitation Frameworks\nREADME.md:1142"]

    FW --> BLE_T["Bluetooth / BLE Target"]
    FW --> IOT_T["General IoT Target"]
    FW --> ICS_T["Industrial Target"]
    FW --> HW_T["Hardware Analysis"]
    FW --> FW_T["Firmware Target"]
    FW --> NET_T["Network / Router Target"]
    FW --> PRINT_T["Printer Target"]

    BLE_T --> BS["BlueSploit\ngithub.com/V33RU/bluesploit"]
    IOT_T --> ISF2["IoTSecFuzz\ngitlab.com/invuls/iot-projects/iotsecfuzz"]
    IOT_T --> PEN["PENIOT\ngithub.com/yakuza8/peniot"]
    IOT_T --> EXP["Expliot Framework\ngitlab.com/expliot_framework/expliot"]
    IOT_T --> HPW["HomePwn\ngithub.com/ElevenPaths/HomePWN"]
    ICS_T --> ISFF["ISF - Industrial Security Framework\ngithub.com/w3h/isf"]
    HW_T --> HAL["HAL - Hardware Analyzer\ngithub.com/emsec/hal"]
    FW_T --> FAT["Firmware Analysis Toolkit FAT\ngithub.com/attify/firmware-analysis-toolkit"]
    FW_T --> SHB["Shambles\nboschko.ca/shambles"]
    NET_T --> RS["RouterSploit\ngithub.com/threat9/routersploit"]
    PRINT_T --> PRET["PRET - Printer Exploitation Toolkit\ngithub.com/RUB-NDS/PRET"]
```

| Framework | GitHub / Source | Primary Target |
|---|---|---|
| `BlueSploit` | `V33RU/bluesploit` | Bluetooth/BLE exploitation |
| `IoTSecFuzz` | `invuls/iot-projects/iotsecfuzz` | General IoT protocol fuzzing and testing |
| `PENIOT` | `yakuza8/peniot` | IoT protocol pentesting (MQTT, CoAP, AMQP, BLE) |
| `ISF` (Industrial Security Framework) | `w3h/isf` | ICS/SCADA protocol attacks |
| `HAL` (Hardware Analyzer) | `emsec/hal` | Gate-level netlist analysis of hardware designs |
| `PRET` (Printer Exploitation Toolkit) | `RUB-NDS/PRET` | Printer-specific attacks (PJL, PCL, PostScript) |
| `Expliot Framework` | `expliot_framework/expliot` | IoT protocol testing framework |
| `RouterSploit` | `threat9/routersploit` | Router exploitation modules (Metasploit-style) |
| `HomePwn` | `ElevenPaths/HomePWN` | Smart home device discovery and exploitation |
| `FAT` (Firmware Analysis Toolkit) | `attify/firmware-analysis-toolkit` | Automated firmware emulation and analysis |
| `Shambles` | `boschko.ca/shambles` | Next-generation IoT reverse engineering |

### Firmware Analysis

| Tool | GitHub | Purpose |
|---|---|---|
| `Samsung Firmware Magic` | `chrivers/samsung-firmware-magic` | Decrypt and unpack Samsung firmware images |

Sources: [README.md:1141-1158]()

---

## Fuzzing Tools

The fuzzing subsection ([README.md:1160-1191]()) is split into general fuzzing fundamentals, IoT-specific techniques, and concrete tools.

**Fuzzing tool ecosystem diagram**:

```mermaid
graph TD
    FZ["### Fuzzing Tools\nREADME.md:1160"]

    FZ --> GEN["General Fuzzers"]
    FZ --> IOT["IoT-Specific"]
    FZ --> KERN["Kernel Fuzzers"]
    FZ --> NET["Network Protocol Fuzzers"]
    FZ --> FW["Firmware Fuzzers"]

    GEN --> AFL["AFL++ / AFL\ngithub.com/mykter/afl-training"]
    GEN --> LIBF["LibAFL\natredis.com workshop"]
    GEN --> DRM["Dr. Memory\ngithub.com/DynamoRIO/drmemory"]

    KERN --> SYZ["Syzkaller\ngithub.com/google/syzkaller"]

    NET --> BOO["Boofuzz\ngithub.com/jtpereyda/boofuzz"]
    NET --> FUZZ["Fuzzowski\nhakin9.org/fuzzowski"]

    FW --> FIRMAFL["FIRM-AFL: High-Throughput IoT Firmware Fuzzing\nusenixsecurity19"]
    FW --> SNI["Snipuzz: Black-box Fuzzing\narxiv 2105.05445"]
    FW --> FRANK["Frankenstein: Broadcom/Cypress Firmware Emulation\ngithub.com/seemoo-lab/frankenstein"]
    FW --> ICICLE["Icicle: Grey-Box Firmware Fuzzing\narxiv 2301.13346"]

    IOT --> FIRM_AFL2["FIRM-AFL"]
    IOT --> SNI2["Snipuzz"]
    IOT --> AWEF["Awesome Embedded Fuzzing\ngithub.com/andreia-oca/awesome-embedded-fuzzing"]
```

### Fuzzing Tool Reference Table

| Tool | Type | Target | Source |
|---|---|---|---|
| `AFL++` / AFL | Coverage-guided fuzzer | Binaries, native code | `mykter/afl-training` exercises |
| `Boofuzz` | Network protocol fuzzer | TCP/UDP protocol state machines | `jtpereyda/boofuzz` |
| `Syzkaller` | Kernel syscall fuzzer | Linux kernel | `google/syzkaller` |
| `Dr. Memory` | Memory debugger/fuzzer | Binaries (Windows/Linux) | `DynamoRIO/drmemory` |
| `Frankenstein` | Broadcom/Cypress BT firmware emulator | Bluetooth firmware fuzzing | `seemoo-lab/frankenstein` |
| `FIRM-AFL` | Full-system fuzzer | IoT firmware via QEMU | USENIX Security 2019 paper |
| `Snipuzz` | Black-box fuzzer | IoT firmware via network responses | arXiv:2105.05445 |
| `Fuzzowski` | Network protocol fuzzer | ICS and IoT protocols | hakin9.org |
| `LibAFL` | Fuzzing framework | Custom fuzz harnesses in Rust | atredis.com workshop |
| `parking-game-fuzzer` | Example fuzzer | Demonstration target | `addisoncrump/parking-game-fuzzer` |

### IoT-Specific Fuzzing Resources

The `#### IoT-Specific Fuzzing` subsection ([README.md:1177-1185]()) includes:

- **Fuzzing ICS Protocols**: Methodology for applying fuzzing to Modbus, DNP3 and other ICS protocols.
- **FIRM-AFL**: Augments QEMU-based IoT firmware emulation with AFL++ coverage feedback for higher throughput than pure black-box approaches.
- **Snipuzz**: Infers protocol format from device responses, enabling black-box fuzzing without source access.
- **Awesome Embedded Fuzzing** (`andreia-oca/awesome-embedded-fuzzing`): Curated list of embedded fuzzing papers and tools.

Sources: [README.md:1160-1191]()

---

## Pentesting Operating Systems

Purpose-built OS distributions pre-configured for specific IoT/embedded/RF research workflows ([README.md:1193-1203]()):

| OS | GitHub / Source | Primary Focus |
|---|---|---|
| `AttifyOS` | `adi0x90/attifyos` | General IoT pentesting; includes Firmwalker, Binwalk, Firmadyne, RouterSploit |
| `IoT Penetration Testing OS v1` | `IoT-PTv` | IoT pentesting toolkit collection |
| `EmbedOS` | `scriptingxss/EmbedOS` | Embedded device security testing |
| `Sigint OS` | `sigintos.com` | LTE IMSI catcher and cellular interception |
| `Instant GNU Radio OS` | `bastibl/instant-gnuradio` | SDR/GNU Radio environment, quick-start |
| `Dragon OS` | `rtl-sdr.com/dragonos` | Debian-based; RTL-SDR, SDR# and open-source SDR tools |
| `Skywave Linux` | `skywavelinux.com` | SDR, HF/VHF/UHF radio monitoring |
| `Zephyr RTOS` | `zephyrproject.org` | Embedded RTOS for target development and testing |
| `Ubuntu LTS` | `ubuntu.com` | General base; used for custom IoT lab environments |

**OS selection guide by use case:**

```mermaid
flowchart TD
    NEED["What is the primary use case?"]

    NEED --> IOT_PEN["IoT Device Pentesting"]
    NEED --> RF_SDR["RF / SDR Work"]
    NEED --> CELL["Cellular / LTE"]
    NEED --> EMBED["Embedded / RTOS Dev"]

    IOT_PEN --> ATTIFY["AttifyOS\nadi0x90/attifyos\n(Firmadyne, Binwalk, RouterSploit pre-installed)"]
    IOT_PEN --> EMBEDOS["EmbedOS\nscriptingxss/EmbedOS"]
    IOT_PEN --> IOTPTV["IoT-PTv OS\nIoT-PTv/IoT-Lab-Setup"]

    RF_SDR --> DRAGON["Dragon OS\nDebian + RTL-SDR stack"]
    RF_SDR --> SKYWAVE["Skywave Linux\nHF/VHF/UHF focus"]
    RF_SDR --> GNURADIO["Instant GNU Radio OS\nbastibl/instant-gnuradio"]

    CELL --> SIGINT["Sigint OS\nsigintos.com - IMSI catcher"]

    EMBED --> ZEPHYR["Zephyr RTOS\nzephyrproject.org"]
    EMBED --> UBUNTU["Ubuntu LTS\nubuntu.com - manual setup"]
```

Sources: [README.md:1193-1203]()

---

## Search Engines for Device Discovery

The `### Search Engines` subsection ([README.md:1204-1218]()) curates twelve services for discovering internet-exposed devices, infrastructure, and open-source intelligence.

| Engine | URL | Discovery Focus |
|---|---|---|
| Shodan | `shodan.io` | Internet-connected devices by banner, port, service, OS |
| Censys | `censys.io` | TLS certificates, banners, full-IPv4 scan data |
| ZoomEye | `zoomeye.org` | Chinese-language device and service discovery |
| BinaryEdge | `binaryedge.io` | Real-time internet scan data with API |
| Thingful | `thingful.net` | IoT-specific device search engine |
| Wigle | `wigle.net` | Wi-Fi and Bluetooth device geolocation database |
| Hunter.io | `hunter.io` | Email/contact OSINT for organizations |
| BuiltWith | `builtwith.com` | Web technology fingerprinting |
| NetDB | `stamparm/NetDB` | Open-source network OSINT tool |
| Recon-ng | `lanmaster53/recon-ng` | Modular OSINT framework with web-recon modules |
| PublicWWW | `publicwww.com` | Web source code search |
| FCC ID Database | `fccid.io` | FCC device certifications; reveals hardware internals, manuals, test reports |

> **Note on FCC ID Database**: `fccid.io` is particularly useful in IoT research because FCC certification submissions often include internal photos, test reports, and block diagrams that reveal hardware components, antenna types, and chipsets before a device is physically disassembled.

**Search engine use case mapping:**

```mermaid
graph TD
    RECON["Reconnaissance Phase"]

    RECON --> DEVICE["Device Discovery\n(exposed services)"]
    RECON --> HW_ID["Hardware Identification"]
    RECON --> WIFI_LOC["Wireless Geolocation"]
    RECON --> OSINT["Org / Contact OSINT"]
    RECON --> WEB_TECH["Web Technology Fingerprint"]

    DEVICE --> SHD["Shodan\nshodan.io"]
    DEVICE --> CEN["Censys\ncensys.io"]
    DEVICE --> ZE["ZoomEye\nzoomeye.org"]
    DEVICE --> BE["BinaryEdge\nbinaryedge.io"]
    DEVICE --> THG["Thingful\nthingful.net - IoT specific"]

    HW_ID --> FCC["FCC ID Database\nfccid.io"]

    WIFI_LOC --> WIG["Wigle\nwigle.net"]

    OSINT --> HNT["Hunter.io\nhunter.io"]
    OSINT --> RENG["Recon-ng\nlanmaster53/recon-ng"]

    WEB_TECH --> BW["BuiltWith\nbuiltwith.com"]
    WEB_TECH --> PWWW["PublicWWW\npublicwww.com"]
```

Sources: [README.md:1204-1218]()

---

## Cross-Category Tool Reference

The following diagram shows how tools in this section map to the hardware attack chain defined in the repository's core methodology (UART → JTAG → SWD → Firmware → Root):

```mermaid
flowchart LR
    UART["UART Access"]
    JTAG["JTAG Debug"]
    SWD["SWD Access"]
    FW["Firmware Extraction"]
    ROOT["Root / Code Exec"]

    UART -->|"Bus Pirate, FTDI Adapters\nAttify Badge, The Shikra"| JTAG
    JTAG -->|"JTAGulator pin scan\nST-Link, Segger J-Link\nBlack Magic Probe"| SWD
    SWD -->|"OpenOCD + J-Link\nBlack Magic Probe GDB server"| FW
    FW -->|"Binwalk, FAT firmware-analysis-toolkit\nFirmadyne, QEMU emulation"| ROOT
    ROOT -->|"RouterSploit, Expliot Framework\nBlueSploit for BLE targets"| RESULT["Post-Exploitation"]

    FW2["RF Targets\n(HackRF, RTL-SDR, Flipper Zero)"] -.->|"Parallel path"| ROOT
    FW3["USB Targets\n(FaceDancer21, Rubber Ducky)"] -.->|"Parallel path"| ROOT
```

Sources: [README.md:1096-1218](), [README.md:18]()

---

# Page: Defensive Security

# Defensive Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Defensive Security** category of the `awesome-connected-things-sec` repository. It covers resources for building, verifying, and maintaining security in connected device systems rather than attacking them. The three sub-categories are: threat modeling frameworks, secure development guidelines and standards, and incident response practices for connected device environments.

This page is focused on the *defender's perspective*. For offensive techniques and tooling, see the other sections under page [2](). For ICS/OT-specific defensive standards (ISA/IEC 62443, NIST SP 800-82), see page [2.7.1]().

---

## Repository Structure

The Defensive Security section occupies [README.md:1219-1262]() and is organized into three sub-sections, each linking to external resources.

**Diagram: Defensive Security Section Hierarchy in `README.md`**

```mermaid
graph TD
    DS["#defensive-security\nREADME.md:1219"]
    TM["#threat-modeling\nREADME.md:1221"]
    STRIDE["#stride-framework\nREADME.md:1226"]
    IOT_TM["#iot-specific-threat-modeling\nREADME.md:1232"]
    SD["#secure-development\nREADME.md:1239"]
    GS["#guidelines-and-standards\nREADME.md:1250"]
    HG["#hardening-guides\nREADME.md:1253"]
    IR["#incident-response\nREADME.md:1258"]

    DS --> TM
    DS --> SD
    DS --> IR
    TM --> STRIDE
    TM --> IOT_TM
    SD --> GS
    SD --> HG
```

Sources: [README.md:1219-1262]()

---

## Threat Modeling

Threat modeling in connected device security involves systematically identifying assets, attack vectors, and mitigations during design. The repository curates two resource groups: general STRIDE framework references and IoT-domain-specific applications of STRIDE.

### STRIDE Framework

STRIDE is a mnemonic for six threat categories: **S**poofing, **T**ampering, **R**epudiation, **I**nformation Disclosure, **D**enial of Service, **E**levation of Privilege. Resources in this sub-section [README.md:1226-1231]() cover the framework definition and its integration with MITRE ATT&CK.

| STRIDE Category | Relevance to Connected Devices |
|---|---|
| Spoofing | Device identity fraud, rogue firmware updates, fake base stations |
| Tampering | Firmware modification, hardware fault injection, CAN bus injection |
| Repudiation | Missing audit logs in embedded systems, OTA update logs |
| Information Disclosure | Plaintext protocols (MQTT without TLS), debug interface exposure |
| Denial of Service | Protocol fuzzing (CoAP, MQTT), RF jamming, power glitching |
| Elevation of Privilege | Secure boot bypass, JTAG access, kernel exploitation |

Key references at [README.md:1228-1230]():
- STRIDE in Threat Modeling — Security Compass
- Threat Modeling with ATT&CK — MITRE CTID
- Threat Modeling definition — Fortinet

### IoT-Specific Threat Modeling

Resources at [README.md:1233-1237]() apply STRIDE to concrete IoT verticals. These are academic and industry papers rather than generic methodology guides.

| Domain | Resource Type |
|---|---|
| Smart Home | Journal article applying STRIDE to home automation |
| Smart Solar Energy Systems | MDPI open-access paper |
| IoT Healthcare Systems | ResearchGate publication |
| IoT Agriculture | IEEE publication |

A general starting point is the OWASP Threat Modeling Process ([README.md:1224]()) and the STRIDE-based paper on IoT Precision Agriculture ([README.md:1225]()).

**Diagram: STRIDE Categories Mapped to Repository Attack Domains**

```mermaid
graph LR
    subgraph "STRIDE"
        S["Spoofing"]
        T["Tampering"]
        R["Repudiation"]
        I["Information Disclosure"]
        D["Denial of Service"]
        E["Elevation of Privilege"]
    end

    subgraph "README.md Attack Sections"
        HW["#hardware-attacks"]
        WP["#wireless-protocols"]
        FW["#firmware-security"]
        NW["#network-and-web-protocols"]
        CL["#cloud-and-backend-security"]
        MB["#mobile-application-security"]
    end

    S --> WP
    S --> CL
    T --> HW
    T --> FW
    T --> NW
    R --> CL
    I --> WP
    I --> NW
    I --> HW
    D --> WP
    D --> NW
    E --> HW
    E --> FW
    E --> MB
```

Sources: [README.md:1221-1237]()

---

## Secure Development

This section [README.md:1239-1256]() collects standards, guidelines, and hardening references that development teams can apply during and after device design. The resources span protocol standards, operating system hardening, and container security.

### Guidelines and Standards

Core standards referenced at [README.md:1241-1251]():

| Standard / Resource | Scope | Location |
|---|---|---|
| **OWASP IoT Top 10** | Ten most critical IoT security risks | [README.md:1241]() |
| **ETSI EN 303 645** | Consumer IoT baseline security standard (EU) | [README.md:1242]() |
| **NIST IoT Cybersecurity Framework** | US federal guidance for IoT manufacturers and operators | [README.md:1250]() |
| Compiler Options Hardening Guide (C/C++) | OpenSSF guide for safe compiler flags | [README.md:1243]() |
| Linux Hardening Guide | madaidans-insecurities.github.io | [README.md:1244]() |
| Docker Security – Step-by-Step Hardening | Container hardening | [README.md:1245]() |
| How To Secure A Linux Server | Server baseline hardening | [README.md:1246]() |

The OWASP IoT Top 10 is the most frequently cross-referenced standard in the repository. It appears both here and in the Learning Resources section under Vulnerability Guides ([README.md:1280-1282]()).

### Hardening Guides

Hardening references at [README.md:1253-1256]() are environment-specific:

| Target Environment | Resource | Notes |
|---|---|---|
| General IoT Devices | CISA IoT Security Guidance (PDF) | Government publication |
| Embedded Linux | embeddedsecurity.io | Covers kernel config, filesystem hardening |
| Zephyr RTOS | docs.zephyrproject.org/latest/security | Official Zephyr documentation |

**Diagram: Secure Development Resource Classification by Target Layer**

```mermaid
graph TD
    subgraph "Standards Layer"
        OWASP["OWASP IoT Top 10\nREADME.md:1241"]
        ETSI["ETSI EN 303 645\nREADME.md:1242"]
        NIST["NIST IoT Cybersecurity Framework\nREADME.md:1250"]
    end

    subgraph "OS / Platform Layer"
        LINUX["Linux Hardening Guide\nREADME.md:1244"]
        EMBEDLINUX["Embedded Linux Hardening\n(embeddedsecurity.io)\nREADME.md:1255"]
        ZEPHYR["Zephyr RTOS Security Features\nREADME.md:1256"]
        DOCKER["Docker Security Hardening\nREADME.md:1245"]
    end

    subgraph "Toolchain Layer"
        COMPILER["Compiler Options Hardening Guide\n(OpenSSF)\nREADME.md:1243"]
    end

    subgraph "Deployment Layer"
        CISA["CISA IoT Security Guidance\nREADME.md:1254"]
    end

    OWASP --> EMBEDLINUX
    ETSI --> CISA
    NIST --> CISA
    LINUX --> EMBEDLINUX
    LINUX --> DOCKER
```

Sources: [README.md:1239-1256]()

---

## Incident Response

The repository lists two resources for IoT and embedded device forensics at [README.md:1259-1261]():

| Resource | Publisher | Focus |
|---|---|---|
| IoT Forensics and Incident Response | SANS (White Paper 38505) | IR process, evidence collection from IoT devices |
| Embedded Device Forensics | ScienceDirect (journal article) | Academic treatment of forensic methods on embedded hardware |

These resources cover post-compromise analysis rather than live detection or prevention. Connected device IR has specific constraints not present in traditional IT IR:

- Devices often lack persistent logging.
- Storage may be read-only or wear-leveled flash (eMMC, NAND).
- Network captures may be the primary evidence source.
- Firmware images must often be extracted physically (see page [2.1]() for hardware extraction techniques).

For malware-specific incident analysis in ICS/OT environments (Triton, Industroyer, FrostyGoop), see page [2.7.1]().

---

## Relationship to Other Repository Sections

The Defensive Security section is intentionally complementary to the offensive-focused sections. The table below maps each defensive sub-section to the attack categories it most directly mitigates.

| Defensive Resource | Primary Attack Sections Addressed |
|---|---|
| STRIDE Threat Modeling | All sections — applied at design time |
| OWASP IoT Top 10 | [2.3 Firmware Security](), [2.4 Network/Web Protocols](), [2.5 Cloud Security]() |
| ETSI EN 303 645 | [2.3 Firmware Security](), [2.4 Network/Web Protocols]() |
| NIST IoT Cybersecurity Framework | [2.7.1 ICS/SCADA](), general IoT |
| Compiler Hardening Guide | [2.3 Firmware Security](), [2.1 Hardware Attacks]() |
| Embedded Linux / Zephyr Hardening | [2.3 Firmware Security]() (RTOS Security sub-section) |
| CISA IoT Security Guidance | [2.4 Network/Web Protocols](), [2.5 Cloud Security]() |
| IoT Forensics / Incident Response | [2.7.1 ICS/SCADA](), [2.3 Firmware Security]() |

Sources: [README.md:1219-1262](), [README.md:184-191]()

---

# Page: Learning Resources

# Learning Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Learning Resources** section of the `awesome-connected-things-sec` repository. It covers structured educational content: training platforms, reference cheatsheets, vulnerability guides, pentesting methodologies, video channels, and books organized by topic domain.

This section is distinct from hands-on practice material — for lab environments and CTF challenges see [Labs and CTFs](#2.12), and for active research communities and blogs see [Research and Community](#2.13). For defensive standards and frameworks see [Defensive Security](#2.10).

---

## Overview

The Learning Resources section is defined in [README.md:1265-1364]() and is broken into seven subsections:

| Subsection | Primary Use |
|---|---|
| Training Platforms | Interactive or structured courses |
| Cheatsheets | Quick-reference command and technique summaries |
| Vulnerability Guides | Mappings of known IoT/embedded vulnerability classes |
| Pentesting Guides | Methodology guides for specific targets or tools |
| YouTube Channels | Video-based tutorials and research walkthroughs |
| Books | Long-form reference texts by domain |
| IoT Series | Multi-part blog/article series |

**Taxonomy diagram: README.md section anchors for Learning Resources**

```mermaid
graph TD
    LR["## Learning Resources\nREADME.md:1265"]

    LR --> TP["### Training Platforms\n:1267"]
    LR --> CS["### Cheatsheets\n:1272"]
    LR --> VG["### Vulnerability Guides\n:1278"]
    LR --> PG["### Pentesting Guides\n:1285"]
    LR --> YT["### YouTube Channels\n:1291"]
    LR --> BK["### Books\n:1306"]
    LR --> IS["### IoT Series\n:1361"]

    BK --> BK_HW["#### Hardware Hacking\n:1308"]
    BK --> BK_FW["#### Firmware and RE\n:1322"]
    BK --> BK_IoT["#### IoT Security\n:1329"]
    BK --> BK_RF["#### Wireless and RF\n:1336"]
    BK --> BK_EM["#### Embedded and Mobile\n:1341"]
    BK --> BK_NFC["#### NFC/RFID\n:1345"]
    BK --> BK_ICS["#### Industrial and General\n:1350"]
    BK --> BK_WP["#### White Papers and Reports\n:1355"]
```

Sources: [README.md:1265-1364]()

---

## Training Platforms

[README.md:1268-1270]()

Two dedicated training platforms are listed:

| Platform | Focus |
|---|---|
| OpenSecurityTraining2 (`p.ost2.fyi/courses`) | Structured low-level security courses covering architecture, exploitation, and analysis |
| cryptopals (`cryptopals.com`) | Hands-on cryptographic attack challenges, relevant to protocol and firmware crypto weaknesses |

These platforms complement the repository's emphasis on firmware analysis, hardware attack chains, and wireless protocol exploitation by providing foundational skill-building.

Sources: [README.md:1268-1270]()

---

## Cheatsheets

[README.md:1272-1277]()

Five quick-reference resources are listed, ranging from hardware-specific to general pentest tooling:

| Resource | Scope |
|---|---|
| `hw_hacking_cheatsheet` (GitHub: arunmagesh) | Physical hardware hacking techniques |
| `nmap_tutorial` (GitHub: gnebbia) | Nmap command reference |
| `PentestHardware` (GitHub: unprovable) | Hardware pentesting handbook |
| THC Tips, Tricks & Hacks (`thc-tips-tricks-hacks-cheat-sheet`) | General hacker utility commands |
| Cross Cache Attack CheatSheet | Kernel exploitation technique reference |

The hardware and embedded focus of several of these aligns directly with the [Hardware Attacks](#2.1) and [Firmware Security](#2.3) categories.

Sources: [README.md:1272-1277]()

---

## Vulnerability Guides

[README.md:1279-1284]()

These resources provide structured mappings of known vulnerability classes for IoT and embedded systems:

| Resource | Content |
|---|---|
| OWASP IoT Top 10 2018 Mapping (`scriptingxss.gitbook.io`) | Maps OWASP IoT Top 10 categories to real-world examples |
| Reflecting on OWASP IoT Top 10 (embedi.org) | Critical review and expansion of the OWASP list |
| CVE North Stars (`cve-north-stars.github.io`) | Guidance on navigating and prioritizing CVEs |
| `IOT_Vul` (GitHub: z1r00) | Curated list of IoT CVEs with proof-of-concept code |
| Linux Privilege Escalation (tbhaxor.com) | Post-exploitation techniques relevant to embedded Linux devices |

The OWASP IoT Top 10 resources connect directly to the secure development guidelines covered in [Defensive Security](#2.10).

Sources: [README.md:1279-1284]()

---

## Pentesting Guides

[README.md:1285-1289]()

| Resource | Scope |
|---|---|
| Shodan Pentesting Guide (turgensec.com) | Using Shodan for device discovery and attack surface enumeration |
| Modern Vulnerability Research on Embedded Systems (`breaking-bits.gitbook.io`) | Contemporary approaches to embedded vulnerability discovery |
| `Awesome-Embedded-Systems-Vulnerability-Research` (GitHub: IamAlch3mist) | Curated list of embedded vulnerability research resources |

The Shodan guide complements the [Search Engines](#2.9) subsection under Tools. The embedded vulnerability research links reinforce the methodology behind [Firmware Security](#2.3) and [Hardware Attacks](#2.1).

Sources: [README.md:1285-1289]()

---

## YouTube Channels

[README.md:1291-1305]()

Thirteen channels are listed, covering hardware reverse engineering, firmware analysis, binary exploitation, and general electronics:

| Channel | Primary Focus |
|---|---|
| Joe Grand | Hardware hacking, chip reverse engineering |
| LiveOverflow | CTF walkthroughs, binary exploitation |
| Binary Adventure | Embedded/binary analysis |
| EEVBlog | Electronics fundamentals, teardowns |
| Craig Smith | Automotive security, CAN bus |
| IoTSecurity101 | IoT-specific security topics |
| Besim ALTINOK | IoT pentest series |
| Ghidra Ninja | Ghidra reverse engineering workflows |
| Cyber Gibbons | Embedded device security |
| Scanline | Hardware and radio topics |
| Aaron Christophel | Embedded firmware analysis |
| Valerio Di Giampietro | Hardware hacking projects |
| Gamozo Labs | Printer hacking and exploitation |

Craig Smith's channel pairs directly with the [Automotive Security](#2.7.2) content. Ghidra Ninja complements the Ghidra tooling covered in [Firmware Security](#2.3).

Sources: [README.md:1291-1305]()

---

## Books

[README.md:1306-1358]()

Books are organized into eight domain-specific subcategories. The diagram below maps each subcategory to the corresponding technical domain sections in the repository.

**Diagram: Book subcategories mapped to repository technical domains**

```mermaid
graph LR
    BK["Books\nREADME.md:1306"]

    BK --> HW["Hardware Hacking\n:1308-1321"]
    BK --> FW["Firmware and RE\n:1322-1328"]
    BK --> IoT["IoT Security\n:1329-1334"]
    BK --> RF["Wireless and RF\n:1336-1339"]
    BK --> EM["Embedded and Mobile\n:1341-1343"]
    BK --> NFC["NFC/RFID\n:1345-1348"]
    BK --> ICS["Industrial and General\n:1350-1353"]
    BK --> WP["White Papers\n:1355-1357"]

    HW --> SEC21["wiki: 2.1\nHardware Attacks"]
    FW --> SEC23["wiki: 2.3\nFirmware Security"]
    IoT --> SEC24["wiki: 2.4\nNetwork/Web Protocols"]
    RF --> SEC22["wiki: 2.2\nWireless Protocols"]
    NFC --> SEC22
    EM --> SEC26["wiki: 2.6\nMobile App Security"]
    ICS --> SEC271["wiki: 2.7.1\nICS/SCADA"]
    WP --> SEC21
```

Sources: [README.md:1306-1358]()

### Hardware Hacking Books

[README.md:1308-1321]()

| Title | Author(s) | Year |
|---|---|---|
| The Hardware Hacking Handbook | Jasper van Woudenberg & Colin O'Flynn | 2021 |
| Practical Hardware Pentesting | Jean-Georges Valle | 2021 |
| Practical Hardware Pentesting 2nd Ed. | Jean-Georges Valle | 2023 |
| Hardware Hacking: Have Fun While Voiding Your Warranty | Joe Grand | 2004 |
| Hacking the Xbox | Andrew "bunnie" Huang | 2013 |
| The Art of PCB Reverse Engineering | Keng Tiong | 2015 |
| Manual PCB-RE: The Essentials | Keng Tiong | 2021 |
| Hardware Security Training, Hands-on! | — | 2023 |
| Hardware Security: Challenges and Solutions | Ashutosh Mishra | 2025 |
| Mastering Hardware Hacking | — | 2025 |
| Microcontroller Exploits | — | 2024 |
| `ultimate-hardware-hacking-gear-guide` (GitHub: jcldf) | — | — |

### Firmware and Reverse Engineering Books

[README.md:1322-1328]()

| Title | Author(s) | Year |
|---|---|---|
| The Firmware Handbook | Jack Ganssle | 2004 |
| Learning Linux Binary Analysis | Ryan O'Neill | 2016 |
| Fuzzing Against the Machine | — | 2023 |
| Ghidra Software Reverse Engineering 2nd Ed. | — | 2025 |
| The Definitive Handbook on Reverse Engineering Tools | — | 2025 |

### IoT Security Books

[README.md:1329-1334]()

| Title | Author(s) | Year |
|---|---|---|
| Abusing the Internet of Things | Nitesh Dhanjani | 2015 |
| IoT Penetration Testing Cookbook | Aaron Guzman & Aditya Gupta | 2017 |
| Practical IoT Hacking: The Definitive Guide | — | 2021 |
| PatrIoT: Practical and Agile Threat Research for IoT | — | 2022 |

### Wireless and RF Books

[README.md:1336-1339]()

| Title | Author(s) | Year |
|---|---|---|
| Inside Radio: An Attack and Defense Guide | Qing Yang, Lin Huang | 2018 |
| Hack the Airwaves: Advanced BLE Exploitation | — | 2023 |

### Embedded and Mobile Books

[README.md:1341-1343]()

| Title | Author(s) | Year |
|---|---|---|
| Linksys WRT54G Ultimate Hacking | Paul Asadoorian | 2007 |

### NFC/RFID Books

[README.md:1345-1348]()

| Title | Author(s) | Year |
|---|---|---|
| Near Field Communication (NFC): From Theory to Practice | — | 2012 |
| Security Issues in Mobile NFC Devices | Michael Roland | 2024 |

### Industrial and General Security Books

[README.md:1350-1353]()

| Title | Author(s) | Year |
|---|---|---|
| Gray Hat Hacking 5th Edition | — | 2018 |
| Black Hat Python 2nd Edition | — | 2021 |

### White Papers and Reports

[README.md:1355-1357]()

| Title | Publisher | Year |
|---|---|---|
| State of Silicon Chip Hacking | IOActive | 2025 |

---

## IoT Series

[README.md:1361-1364]()

Two multi-part article series are included:

| Series | Source | Content |
|---|---|---|
| IoT Series I–IV | artresilia.com | Broad introduction to IoT security across four installments |
| Intro to Embedded RE Series | voidstarsec.com | Hands-on embedded reverse engineering, starting from hardware identification |

The voidstarsec Intro to Embedded RE series directly complements the UART and JTAG resources listed in [Hardware Attacks](#2.1) and the firmware extraction content in [Firmware Security](#2.3).

Sources: [README.md:1361-1364]()

---

## Coverage Map

The diagram below shows how the seven learning resource subsections relate to the broader technical domain coverage of the repository. This maps README.md anchors to wiki section IDs.

**Diagram: Learning resource types and their domain coverage relationships**

```mermaid
flowchart TD
    TP["Training Platforms\n(README.md:1268)"]
    CS["Cheatsheets\n(README.md:1272)"]
    VG["Vulnerability Guides\n(README.md:1279)"]
    PG["Pentesting Guides\n(README.md:1285)"]
    YT["YouTube Channels\n(README.md:1291)"]
    BK["Books\n(README.md:1306)"]
    IS["IoT Series\n(README.md:1361)"]

    TP --> D_FW["Firmware Analysis\n(wiki 2.3)"]
    TP --> D_CRY["Cryptography\nfoundations"]

    CS --> D_HW["Hardware Attacks\n(wiki 2.1)"]
    CS --> D_NW["Network Scanning\n(wiki 2.4 / 2.9)"]

    VG --> D_OWASP["OWASP IoT Top 10\n(wiki 2.10)"]
    VG --> D_CVE["CVE Databases"]

    PG --> D_SHODAN["Shodan\n(wiki 2.9)"]
    PG --> D_EMB["Embedded Research\n(wiki 2.1 / 2.3)"]

    YT --> D_HW
    YT --> D_FW
    YT --> D_AUT["Automotive\n(wiki 2.7.2)"]
    YT --> D_GHI["Ghidra tooling\n(wiki 2.3)"]

    BK --> D_HW
    BK --> D_FW
    BK --> D_WL["Wireless\n(wiki 2.2)"]
    BK --> D_ICS["ICS/SCADA\n(wiki 2.7.1)"]
    BK --> D_NFC["NFC/RFID\n(wiki 2.2)"]
    BK --> D_MOB["Mobile\n(wiki 2.6)"]

    IS --> D_HW
    IS --> D_FW
```

Sources: [README.md:1265-1364]()

---

# Page: Labs and CTFs

# Labs and CTFs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the hands-on practice resources curated in the repository: intentionally vulnerable applications, Capture The Flag competitions, continuous learning platforms, and lab setup guides. These resources are aimed at practitioners who want to apply skills covered across all other security domains in this repository.

For conceptual background on the security domains these labs exercise (firmware, hardware, wireless, etc.), see the parent page [Security Resource Categories](#2). For tools used in lab environments, see [Tools and Utilities](#2.9).

---

## Overview

The repository's Labs and CTFs section is organized into four distinct sub-categories:

| Sub-category | Purpose |
|---|---|
| Vulnerable Applications | Intentionally flawed targets for offline practice |
| CTF Competitions | Time-bounded challenge events and archived challenge sets |
| Continuous Learning Platforms | Online gamified environments for ongoing skill development |
| Lab Setup | Infrastructure guides for building a personal IoT security lab |

**Diagram: Labs and CTFs Section Structure**

```mermaid
graph TD
  LABSCTFS["Labs and CTFs\n(README.md line 1366)"]

  LABSCTFS --> VULN["Vulnerable Applications"]
  LABSCTFS --> CTF["CTF Competitions"]
  LABSCTFS --> CLP["Continuous Learning Platforms"]
  LABSCTFS --> SETUP["Lab Setup"]

  VULN --> IoT["IoT\n(empty subsection)"]
  VULN --> RF["Router/Firmware\n(empty subsection)"]
  VULN --> HW["Hardware"]
  VULN --> WL["Wireless\n(empty subsection)"]
  VULN --> IND["Industrial"]
  VULN --> VOIP["VoIP"]

  HW --> DVID["DVID"]
  HW --> IoTGoat["IoTGoat"]
  HW --> DVRF["DVRF"]
  HW --> BLE_CTF["BLE CTF"]
  HW --> Microcorruption["Microcorruption"]
  HW --> ARMX["ARM-X CTF"]
  HW --> HW101["Hardware Hacking 101"]
  HW --> DVSafe["Damn Vulnerable Safe"]
  HW --> DVPi["Sticky Fingers DV-Pi"]

  IND --> DVCP["Damn Vulnerable Chemical Process"]
  IND --> DVSS7["Damn Vulnerable SS7 Network"]

  VOIP --> VulnVoIP["Hacklab VulnVoIP"]

  CTF --> RHme["RHme Series 2015-2017"]
  CTF --> IVctf["IoT Village CTF"]
  CTF --> IoTSecCTF["IoTSec CTF"]
  CTF --> EmulateExp["Emulate to Exploitate"]
  CTF --> AzeriaARM["Azeria Labs ARM Challenges"]

  CLP --> HTB["Hack The Box"]
  CLP --> RootMe["Root Me"]
  CLP --> Pwnable["Pwnable.kr"]
  CLP --> CTFtime["CTFtime"]

  SETUP --> IoTPTv["IoT Lab Setup Guide"]
  SETUP --> RAT["Router Analysis Toolkit"]
  SETUP --> WebThings["Webthings Gateway"]
```

Sources: [README.md:1366-1437]()

---

## Vulnerable Applications

Vulnerable applications are software and firmware targets that contain deliberate security flaws. They allow practitioners to exercise attack techniques in a legal, controlled environment without needing physical hardware in all cases.

> **Note:** The `IoT`, `Router/Firmware`, and `Wireless` subsections exist in the README structure but currently contain no entries. See [README.md:1377-1392]().

### General Listing

These resources appear directly under the `Vulnerable Applications` heading before any sub-category grouping:

| Resource | Type | Description |
|---|---|---|
| `DVID` (Damn Vulnerable IoT Device) | Firmware/hardware | Full IoT device with deliberate flaws across hardware and firmware layers |
| `IoTGoat` | Firmware | Vulnerable OpenWrt firmware image for router firmware analysis practice |
| `IoT-vulhub` | Firmware | Collection of IoT firmware with known CVE reproductions |
| `DVRF` (Damn Vulnerable Router Firmware) | Firmware | Purpose-built vulnerable MIPS router firmware for binary exploitation |
| `BLE CTF` | Wireless | A BLE CTF flag challenge requiring GATT-based interaction |
| `Microcorruption` | Embedded/Firmware | Browser-based MSP430 assembly debugger with embedded CTF challenges |
| `ARM-X CTF` | ARM exploitation | QEMU-based ARM firmware lab environment |

Sources: [README.md:1370-1376]()

### Hardware Sub-category

| Resource | Description |
|---|---|
| `Hardware Hacking 101` (GitHub: `rdomanski/hardware_hacking`) | Introductory hardware hacking exercises |
| `Damn Vulnerable Safe` | Physical/logical safe with intentional vulnerabilities |
| `Sticky Fingers DV-Pi` | Raspberry Pi-based vulnerable device |

Sources: [README.md:1383-1388]()

### Industrial Sub-category

| Resource | Description |
|---|---|
| `Damn Vulnerable Chemical Process` | Simulated industrial chemical process with exploitable control logic |
| `Damn Vulnerable SS7 Network` | Telecom signaling network simulation with SS7 vulnerabilities |

Sources: [README.md:1394-1396]()

### VoIP Sub-category

| Resource | Description |
|---|---|
| `Hacklab VulnVoIP` (VulnHub) | VulnHub VM with VoIP attack surface |

Sources: [README.md:1399]()

---

## CTF Competitions

CTF competitions provide time-bounded challenges or archived challenge sets. The hardware and embedded CTFs are particularly relevant to the domain this repository covers.

**Diagram: CTF Resource Mapping by Domain**

```mermaid
graph LR
  CTF_ROOT["CTF Competitions"]

  CTF_ROOT --> HW_CTF["Hardware CTFs"]
  CTF_ROOT --> IoT_CTF["IoT CTFs"]
  CTF_ROOT --> EFW_CTF["Embedded/Firmware CTFs"]
  CTF_ROOT --> ARM_CTF["ARM CTFs"]

  HW_CTF --> RHme2015["RHme-2015\ngithub.com/Riscure/RHme-2015"]
  HW_CTF --> RHme2016["RHme-2016\ngithub.com/Riscure/Rhme-2016"]
  HW_CTF --> RHme2017["RHme-2017\ngithub.com/Riscure/Rhme-2017"]

  IoT_CTF --> IVctf["IoT Village CTF\niotvillage.org"]
  IoT_CTF --> IoTSecCTF["IoTSec CTF\nctf.iotsec.io"]

  EFW_CTF --> EmulateExp["Emulate to Exploitate\nexploitthis.ctfd.io"]

  ARM_CTF --> Azeria["Azeria Labs ARM Challenges\nazeria-labs.com"]
```

Sources: [README.md:1401-1424]()

### Hardware CTFs

The **RHme series** (Riscure Hardware Me) are physical hardware CTF challenges that ran from 2015 to 2017. Participants receive a microcontroller board and solve challenges involving side-channel attacks, fault injection, and firmware reverse engineering.

| Event | Archive |
|---|---|
| RHme 2015 | `github.com/Riscure/RHme-2015` |
| RHme 2016 | `github.com/Riscure/Rhme-2016` |
| RHme 2017 | `github.com/Riscure/Rhme-2017` |

The parent entry at [README.md:1403]() points to the 2015 archive and notes the series ran 2015–2017.

### IoT CTFs

| Event | Notes |
|---|---|
| IoT Village CTF | Runs at DEF CON; covers IoT device exploitation |
| IoTSec CTF | Online CTF platform at `ctf.iotsec.io` |

### Embedded / Firmware CTFs

| Event | Platform | Notes |
|---|---|---|
| Emulate to Exploitate | CTFd (`exploitthis.ctfd.io`) | Firmware emulation and exploitation challenges |

### ARM CTFs

| Resource | Notes |
|---|---|
| Azeria Labs ARM Challenges | Hands-on ARM assembly writing challenges; complements the ARM exploitation resources in [Firmware Security](#2.3) |

---

## Continuous Learning Platforms

These are general-purpose online platforms with relevant embedded, binary exploitation, and hardware challenges. They provide structured progression outside of scheduled CTF events.

| Platform | Focus Area Relevance |
|---|---|
| `Hack The Box` | Binary exploitation, reverse engineering, IoT machines |
| `Root Me` | Hardware, firmware, radio, network challenges |
| `Pwnable.kr` | Binary exploitation and low-level programming |
| `CTFtime` | Aggregator of upcoming and past CTF events with team scoreboards |

Sources: [README.md:1427-1430]()

---

## Lab Setup

Lab setup resources provide infrastructure guides for building an isolated environment to test IoT devices safely.

| Resource | Description |
|---|---|
| `IoT Lab Setup Guide` (`github.com/IoT-PTv/IoT-Lab-Setup`) | Step-by-step guide for configuring a full IoT pentesting lab |
| `Router Analysis Toolkit` (`github.com/0x6d696368/RouterAnalysisToolkit`) | Scripts and guides for router firmware analysis environments |
| `Webthings Gateway` (Raspberry Pi) | Mozilla's IoT gateway for building a smart home lab environment |

Sources: [README.md:1434-1437]()

---

## Skill Progression Map

The following diagram maps the vulnerable application and CTF resources to the security skills they develop, cross-referencing the relevant wiki sections.

**Diagram: Vulnerable Application to Skill Domain Mapping**

```mermaid
graph LR
  DVID["DVID\n(Damn Vulnerable IoT Device)"] --> HW_SKILL["Hardware Attacks\n(see 2.1)"]
  DVID --> FW_SKILL["Firmware Security\n(see 2.3)"]

  IoTGoat["IoTGoat\n(OpenWrt firmware)"] --> FW_SKILL
  DVRF["DVRF\n(MIPS router firmware)"] --> FW_SKILL
  DVRF --> ARM_SKILL["ARM/MIPS Exploitation"]

  BLE_CTF["BLE CTF"] --> WL_SKILL["Wireless Protocols\n(see 2.2)"]

  Microcorruption["Microcorruption\n(MSP430 debugger)"] --> FW_SKILL
  Microcorruption --> ARM_SKILL

  ARMX["ARM-X CTF\n(QEMU)"] --> ARM_SKILL
  ARMX --> FW_SKILL

  RHme["RHme Series"] --> SCA["Side-Channel Attacks\n(see 2.1)"]
  RHme --> HW_SKILL

  DVCP["Damn Vulnerable\nChemical Process"] --> ICS_SKILL["ICS/SCADA\n(see 2.7.1)"]
  DVSS7["Damn Vulnerable\nSS7 Network"] --> CEL_SKILL["Cellular Security\n(see 2.2)"]

  VulnVoIP["Hacklab VulnVoIP"] --> NW_SKILL["Network Protocols\n(see 2.4)"]

  EmulateExp["Emulate to Exploitate\n(exploitthis.ctfd.io)"] --> FW_SKILL

  HTB["Hack The Box"] --> FW_SKILL
  HTB --> ARM_SKILL
  RootMe["Root Me"] --> HW_SKILL
  RootMe --> WL_SKILL
  Pwnable["Pwnable.kr"] --> ARM_SKILL
```

Sources: [README.md:1366-1437]()

---

## Summary Table

| Resource | Category | Domain | Requires Hardware |
|---|---|---|---|
| DVID | Vulnerable App | IoT / Hardware | Yes |
| IoTGoat | Vulnerable App | Router / Firmware | No (QEMU) |
| IoT-vulhub | Vulnerable App | Firmware / CVEs | No |
| DVRF | Vulnerable App | Router / Firmware | No (QEMU) |
| BLE CTF | Vulnerable App | Wireless (BLE) | Yes (BLE dongle) |
| Microcorruption | Vulnerable App | Embedded | No (browser) |
| ARM-X CTF | Vulnerable App | ARM Firmware | No (QEMU) |
| Hardware Hacking 101 | Vulnerable App | Hardware | Yes |
| Damn Vulnerable Safe | Vulnerable App | Hardware | Yes |
| Sticky Fingers DV-Pi | Vulnerable App | Hardware | Yes (RPi) |
| Damn Vulnerable Chemical Process | Vulnerable App | ICS / SCADA | No |
| Damn Vulnerable SS7 Network | Vulnerable App | Cellular / SS7 | No |
| Hacklab VulnVoIP | Vulnerable App | VoIP / Network | No (VM) |
| RHme Series (2015–2017) | CTF | Hardware / Side-Channel | Yes |
| IoT Village CTF | CTF | IoT | Mixed |
| IoTSec CTF | CTF | IoT | No |
| Emulate to Exploitate | CTF | Firmware Emulation | No |
| Azeria Labs ARM Challenges | CTF | ARM Assembly | No |
| Hack The Box | Learning Platform | Mixed | No |
| Root Me | Learning Platform | Mixed | No |
| Pwnable.kr | Learning Platform | Binary Exploitation | No |
| CTFtime | Aggregator | All | Varies |
| IoT Lab Setup Guide | Lab Setup | Infrastructure | Yes |
| Router Analysis Toolkit | Lab Setup | Router Firmware | Yes |
| Webthings Gateway | Lab Setup | Smart Home | Yes (RPi) |

Sources: [README.md:1366-1437]()

---

# Page: Research and Community

# Research and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Research and Community** section of the `awesome-connected-things-sec` repository. It covers curated links to security research blogs, community gathering platforms, named researchers, device-specific vulnerability write-ups, TrustZone/TEE research, and Pwn2Own disclosures.

This section is distinct from [Learning Resources (2.11)](#2.11), which covers training platforms, books, and courses. It is also distinct from [Labs and CTFs (2.12)](#2.12), which covers hands-on practice environments. This section focuses on real-world published research, practitioner blogs, and collaborative community spaces.

---

## Section Structure

The `## Research and Community` heading appears at [README.md:1440]() and contains eight named subsections through to [README.md:1615]().

**Diagram: README.md anchor hierarchy for Research and Community**

```mermaid
graph TD
    RC["## Research and Community\nline 1440"]
    TR["### Technical Research\nline 1442"]
    BL["### Blogs\nline 1452"]
    CP["### Community Platforms\nline 1503"]
    VL["### Villages\nline 1509"]
    RF["### Researchers to Follow\nline 1514"]
    DS["### Device-Specific Research\nline 1534"]
    TZ["### TrustZone and TEE Research\nline 1600"]
    P2["### Pwn2Own Research\nline 1610"]

    RC --> TR
    RC --> BL
    RC --> CP
    RC --> VL
    RC --> RF
    RC --> DS
    RC --> TZ
    RC --> P2

    DS --> CAM["#### Cameras\nline 1536"]
    DS --> SH["#### Smart Home Devices\nline 1545"]
    DS --> SP["#### Smart Speakers\nline 1552"]
    DS --> PR["#### Printers\nline 1559"]
    DS --> DR["#### Drones\nline 1566"]
    DS --> KA["#### Kitchen Appliances\nline 1573"]
    DS --> NAS["#### NAS Devices\nline 1578"]
    DS --> GC["#### Game Consoles\nline 1583"]
    DS --> PT["#### Phones/Tablets\nline 1590"]
```

Sources: [README.md:1440-1615]()

---

## Technical Research

[README.md:1442-1450]() lists general-interest device security write-ups not tied to a specific protocol or attack class. These tend to be end-to-end device analyses.

| Resource | Subject |
|---|---|
| Dropcam Hacking (DEF CON 22) | IP camera firmware and cloud |
| Lenovo Watch X Privacy Issues | Wearable data exposure |
| Smart Scale Privacy Issues | IoT appliance data leakage |
| Besder IP Camera Security Analysis | Full camera security investigation |
| Smart Lock Vulnerabilities | BLE smart lock attack surface |
| LED Light Hacking | Smart lighting exploitation |
| PS4 Jailbreak Status | Console security overview |

Sources: [README.md:1442-1450]()

---

## Blogs

[README.md:1452-1502]() lists 50+ practitioner blogs. The list spans hardware, firmware, radio, and mobile security.

**Diagram: Blog entries mapped to README.md identifiers**

```mermaid
graph LR
    subgraph "Hardware / Firmware Focus"
        VoidstarSec["Voidstarsec\nvoidstarsec.com/blog/"]
        wrongbaud["wrongbaud\nwrongbaud.github.io"]
        LimitedResults["LimitedResults\nlimitedresults.com"]
        Raelize["Raelize\nraelize.com/blog"]
        HardBreakWiki["HardBreakWiki\nhardbreak.wiki"]
        FirmwareRE["Firmware.RE\nfirmware.re"]
    end

    subgraph "IoT / Protocol Focus"
        IotPentest["IoT Pentest\niotpentest.com"]
        PayatuBlog["Payatu Blog\npayatu.com/blog"]
        AttifyBlog["Attify Blog\nblog.attify.com"]
        EmbeddedBits["Embedded Bits\nembeddedbits.org"]
        FirmwareAnalysis["Firmware Analysis\nfwanalysis.blogspot.com"]
    end

    subgraph "Advanced Research Orgs"
        Team82["Team82\nclaroty.com/team82"]
        Quarkslab["Quarkslab\nblog.quarkslab.com"]
        Synacktiv["Synacktiv\nsynacktiv.com/publications"]
        NozomiNetworks["Nozomi Networks\nnozominetworks.com/blog"]
        Starlabs["Starlabs\nstarlabs.sg/blog"]
        Ksec8["8ksec\n8ksec.io"]
    end
```

Sources: [README.md:1452-1502]()

### Notable Blog Entries

A non-exhaustive categorized sample:

| Blog | Notable Focus |
|---|---|
| `Team82` (claroty.com/team82) | OT/IoT vulnerability research |
| `Voidstarsec` | Embedded RE, hardware debug interfaces |
| `wrongbaud` | Router teardowns, SPI/UART extraction |
| `Raelize` | Fault injection, secure boot attacks |
| `Quarkslab` | Firmware emulation, UEFI, TEE |
| `Synacktiv` | Pwn2Own write-ups, automotive, TEE |
| `Limited Results` | ESP32 secure boot, flash encryption |
| `8ksec` | ARM64 exploitation, iOS/Android |
| `Starlabs` | Router and device exploitation |
| `Nozomi Networks` | OT/IoT, drone, UWB research |
| `Fail0verflow` | Console hacking, secure boot |
| `HardBreak Wiki` | Hardware interface reference |
| `Payatu Blog` | IoT pentesting methodology |

Sources: [README.md:1452-1502]()

---

## Community Platforms

[README.md:1503-1512]() lists the active community channels. These overlap with the top-level community badges at [README.md:43-48]().

**Diagram: Community platform identifiers as they appear in README.md**

```mermaid
graph TD
    subgraph "Telegram"
        TG1["t.me/iotsecurity1011\nIoTSecurity101"]
        TG2["t.me/hardwareHackingBrasil\nHardware Hacking Brasil"]
        TG3["t.me/iotsrg\nIoT Security Research Group\n(top-level badge)"]
    end

    subgraph "Discord"
        DC1["discord.gg/EH9dxT9\nIoTSecurity101 Discord"]
    end

    subgraph "Reddit"
        RD1["r/IoTSecurity101\nIoTSecurity101 Subreddit"]
    end

    subgraph "Villages"
        V1["iotvillage.org\nIoT Village"]
        V2["rfhackers.com\nRF Hackers"]
    end
```

Sources: [README.md:1503-1512](), [README.md:43-48]()

| Platform | Handle / URL | Scope |
|---|---|---|
| Telegram | `t.me/iotsecurity1011` | General IoT security |
| Telegram | `t.me/hardwareHackingBrasil` | Hardware hacking (Portuguese) |
| Telegram | `t.me/iotsrg` | IoT Security Research Group (repo owner) |
| Discord | `discord.gg/EH9dxT9` | IoTSecurity101 |
| Reddit | `r/IoTSecurity101` | General discussion |
| IoT Village | `iotvillage.org` | DEF CON conference community |
| RF Hackers | `rfhackers.com` | Radio frequency security |

Sources: [README.md:1503-1512]()

---

## Researchers to Follow

[README.md:1514-1530]() lists fifteen individual researchers with their Twitter or LinkedIn handles.

| Handle | Platform | Known For |
|---|---|---|
| `@jilles_com` | Twitter | Embedded/hardware |
| `@securelyfitz` | Twitter | Hardware security (Joe Fitz) |
| `@aseemjakhar` | Twitter | IoT pentesting (Attify) |
| `@cybergibbons` | Twitter | IoT analysis |
| `@jzvw` | Twitter | Side-channel (Jasper) |
| `@eevblog` | Twitter | Electronics (Dave Jones) |
| `@bunniestudios` | Twitter | Hardware hacking (bunnie) |
| `@drakylar` | Twitter | Firmware (Ilya Shaposhnikov) |
| `@LargeCardinal` | Twitter | Hardware (Mark C.) |
| `@scriptingxss` | Twitter | OWASP IoT, firmware (Aaron Guzman) |
| `@YashinMehaboobe` | Twitter | IoT security |
| `marunmagesh` | LinkedIn | BLE reverse engineering |
| `@v33riot` | Twitter | Repo maintainer (Mr-IoT) |
| `@qkaiser` | Twitter | Router/firmware (QKaiser) |
| `@9lyph` | Twitter | Hardware security |

Sources: [README.md:1514-1530]()

---

## Device-Specific Research

[README.md:1534-1598]() organizes published research by device category. This is a cross-cutting view: the same techniques (firmware extraction, BLE reversing, kernel exploitation) appear across categories, but anchored to specific real-world products.

**Diagram: Device research categories and representative research entries from README.md**

```mermaid
graph TD
    DS["### Device-Specific Research\nREADME.md:1534"]

    DS --> CAM["#### Cameras"]
    DS --> SHD["#### Smart Home Devices"]
    DS --> SSP["#### Smart Speakers"]
    DS --> PRT["#### Printers"]
    DS --> DRN["#### Drones"]
    DS --> KIT["#### Kitchen Appliances"]
    DS --> NAS["#### NAS Devices"]
    DS --> GCN["#### Game Consoles"]
    DS --> PHN["#### Phones/Tablets"]

    CAM --> C1["Synology BC500\nclaroty Team82"]
    CAM --> C2["Tapo TC60\nMedium writeup"]
    CAM --> C3["Ubiquiti AI Bullet\nPwn2Own Ireland 2024"]

    SHD --> S1["Home Assistant RCE\nPwnassistant - elttam"]
    SHD --> S2["Sonoff Firmware Extraction"]

    SSP --> SP1["Google Home wiretap\n$100k bug"]
    SSP --> SP2["Sonos ONE\nHITB 2023"]
    SSP --> SP3["Sonos OTA RCE\nnccgroup BH-US24"]

    PRT --> P1["Brother labelmaker\nsdomi"]
    PRT --> P2["Canon imageCLASS MF656Cdw\nPwn2Own Ireland 2024"]

    DRN --> D1["DJI Mavic 3\nNozomi Networks parts 1-2"]

    NAS --> N1["Synology DS920+\nTeam82"]
    NAS --> N2["WD PR4100 RCE\nFlashback"]

    GCN --> G1["PS4/PS5 via game save\nmast1c0re"]
    GCN --> G2["Steam Deck 1-byte\nQuarkslab"]

    PHN --> PH1["Pixel 6 Bootloader\neshard"]
    PHN --> PH2["Starlink User Terminal\nQuarkslab"]
```

Sources: [README.md:1534-1598]()

### Camera Research

| Target | Source | Key Technique |
|---|---|---|
| ARLO | Synacktiv | Firmware analysis |
| Tapo TC60 | Medium writeup | BLE/firmware |
| Hive IP Camera | Boredpentester | Root access |
| Synology BC500 | Claroty Team82 | WAN-to-LAN pivot |
| Axis cameras | Claroty Team82 | Network exposure |
| Ubiquiti AI Bullet | Compass Security | Pwn2Own Ireland 2024 |

Sources: [README.md:1536-1543]()

### Smart Speaker Research

| Target | Source | Key Technique |
|---|---|---|
| Google Home | downrightnifty.me | Remote wiretap via local API |
| Sonos ONE | HITB 2023 (Peter Geissler) | Firmware secrets |
| Sonos (BH-US24) | NCC Group | Over-the-air kernel RCE |
| Sonos (Pwn2Own SOHO 2024) | ret2.io | Zero-Fi shell exploit chain |

Sources: [README.md:1552-1557]()

### NAS Device Research

| Target | Source | Key Technique |
|---|---|---|
| Synology DS920+ | Claroty Team82 | Cloud connectivity abuse |
| WD PR4100 | Flashback.sh | RCE via web interface |
| Synology TC500 | infosectcbr.com.au | Pwn2Own Ireland 2024 |

Sources: [README.md:1578-1581]()

### Phone/Tablet Research

| Target | Source | Key Technique |
|---|---|---|
| Pixel 6 Bootloader | eshard | Bootloader chain analysis |
| Pixel 6 Pro (Solo) | Starlabs | Single-bug kernel exploit |
| Pixel 8 MTE kernel | GitHub Security | MTE bypass, kernel RCE |
| MTE bypass CVE-2025-0072 | GitHub Security | Memory tagging bypass |
| Pixel 8 KGDB | xairy.io | Kernel debugging via KGDB |
| Starlink terminal | Quarkslab | Firmware reverse engineering |

Sources: [README.md:1590-1598]()

---

## TrustZone and TEE Research

[README.md:1600-1608]() collects ARM TrustZone and Trusted Execution Environment research. This area frequently appears in phone/tablet and IoT SoC exploitation chains.

| Resource | Target / Scope |
|---|---|
| ARM TrustZone pivoting (thalium.re) | Secure world entry |
| TEE-reversing (enovella, GitHub) | General TEE reversing reference |
| Samsung TrustZone deep dive parts 1–3 (Quarkslab) | Samsung Kinibi TEE |
| Xiaomi TEE (Checkpoint) | Qualcomm QTEE |
| Kinibi TEE TA exploitation (Synacktiv) | Trusted Application RCE |
| Samsung H-Arx Hypervisor (dayzerosec) | Hypervisor reversing |
| EL3vated Privileges: Google WiFi Pro (Raelize) | Glitch from root to EL3 |

Sources: [README.md:1600-1608]()

---

## Pwn2Own Research

[README.md:1610-1614]() aggregates write-ups from the Pwn2Own competition series focused on SOHO and IoT targets.

| Write-up | Event | Authors / Source |
|---|---|---|
| SOHO Hacking at Pwn2Own (HITB 2023) | Pwn2Own Toronto | Hudson & Plaskett |
| Pwn2Own Toronto 2023 Parts 1–5 | Pwn2Own Toronto 2023 | Compass Security |
| WAN-to-LAN Exploit Showcase | Pwn2Own | Claroty Team82 |

Additional Pwn2Own write-ups appear in Device-Specific Research under Cameras ([README.md:1543]()), Printers ([README.md:1563]()), NAS ([README.md:1581]()), Smart Speakers ([README.md:1557]()) and EV Chargers ([README.md:1075-1077]()).

Sources: [README.md:1610-1614]()

---

## Relationship to Other Sections

The Research and Community section is the terminal section of the repository's content and draws on research that validates every other category.

**Diagram: Research and Community cross-references to other README.md sections**

```mermaid
graph LR
    RC["## Research and Community\nREADME.md:1440"]

    RC -->|"device write-ups reference"| FW["## Firmware Security\nREADME.md:617"]
    RC -->|"BLE/NFC device research"| WP["## Wireless Protocols\nREADME.md:364"]
    RC -->|"TrustZone/TEE overlaps"| MB["## Mobile Application Security\nREADME.md:1002"]
    RC -->|"Pwn2Own EV chargers"| IA["## Industrial and Automotive\nREADME.md:1046"]
    RC -->|"blog links supplement"| LR["## Learning Resources\nREADME.md:1265"]
    RC -->|"community channels echo"| TOP["Top-level community badges\nREADME.md:43-48"]
```

Sources: [README.md:1440-1615](), [README.md:43-48]()

---

# Page: Awesome Collection Index

# Awesome Collection Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/awesome-collection.md](docs/awesome-collection.md)

</details>



## Purpose and Scope

`docs/awesome-collection.md` is a meta-index of external "awesome" lists. It does not contain inline resources; instead, it links outward to 37 community-maintained GitHub repositories across 14 security and engineering domains. The file follows the standard [Awesome List](https://awesome.re) format.

This page covers the structure and contents of `docs/awesome-collection.md`. For the repository's own inline curated resources (900+ entries), see [Security Resource Categories](#2). For the in-repo automotive deep-dive, see [Automotive Security](#2.7.2). For the in-repo ICS guide, see [ICS and SCADA Security](#2.7.1).

---

## File Placement and Entry Point

`docs/awesome-collection.md` is reached via the `📚 AWESOME COLLECTION` badge in `README.md` at [README.md:26](). The file's IoT section also contains a self-referential link back to the parent repository at [docs/awesome-collection.md:25]().

**Diagram: File Cross-References**

```mermaid
flowchart TD
    README_FILE["README.md"]
    AWESOME_FILE["docs/awesome-collection.md"]
    TEST_FILE["docs/test.md"]
    ICS_FILE["docs/ICS/Industrial-Control-Systems.md"]
    AUTO_FILE["docs/Automotive/automotive-security.md"]
    CONTRIB_FILE["CONTRIBUTING.md"]

    README_FILE -->|"AWESOME badge line 26"| AWESOME_FILE
    README_FILE -->|"ICS badge line 24"| ICS_FILE
    README_FILE -->|"AUTO badge line 25"| AUTO_FILE
    README_FILE -->|"CONTRIBUTE badge line 27"| CONTRIB_FILE
    AWESOME_FILE -->|"self-link at line 25"| README_FILE
    TEST_FILE -->|"mirrors badge navigation"| AWESOME_FILE
```

Sources: [README.md:24-28](), [docs/awesome-collection.md:1-6](), [docs/awesome-collection.md:25]()

---

## Domain Sections

The file's table of contents ([docs/awesome-collection.md:7-21]()) defines 13 anchored sections. A 14th section (`Cellular-5G-Security`) appears after the TOC body without a corresponding TOC entry.

| # | Section | File Anchor | Entry Count |
|---|---------|-------------|------------|
| 1 | IoT | `#-iot` | 5 |
| 2 | Firmware & Binaries | `#-firmware--binaries` | 6 |
| 3 | Automotive Zone | `#-automotive-zone` | 4 |
| 4 | Industrial | `#-industrial` | 2 |
| 5 | Radio | `#-radio` | 5 |
| 6 | Reverse Engineering | `#-reverse-engineering` | 1 |
| 7 | Search Engines | `#-search-engines` | 3 |
| 8 | Hardware Hacking & Analysis | `#-hardware-hacking--analysis` | 3 |
| 9 | Protocol Specific | `#-protocol-specific` | 3 |
| 10 | Simulation & Testbeds | `#-simulation--testbeds` | 1 |
| 11 | Standards & Compliance | `#-standards--compliance` | 1 |
| 12 | RFID & NFC | `#-rfid--nfc` | 2 |
| 13 | Awesome Flipper Zero Lists | `#-awesome-flipper-zero-lists` | 1 |
| 14 | Cellular-5G-Security | *(no TOC anchor)* | 1 |

**Total: 37 external entries across 14 domains**

Sources: [docs/awesome-collection.md:7-21](), [docs/awesome-collection.md:24-114]()

**Diagram: Domain Structure of docs/awesome-collection.md**

```mermaid
flowchart LR
    ROOT["docs/awesome-collection.md"]

    D1["IoT (5)"]
    D2["Firmware and Binaries (6)"]
    D3["Automotive Zone (4)"]
    D4["Industrial (2)"]
    D5["Radio (5)"]
    D6["Reverse Engineering (1)"]
    D7["Search Engines (3)"]
    D8["Hardware Hacking and Analysis (3)"]
    D9["Protocol Specific (3)"]
    D10["Simulation and Testbeds (1)"]
    D11["Standards and Compliance (1)"]
    D12["RFID and NFC (2)"]
    D13["Flipper Zero (1)"]
    D14["Cellular 5G Security (1)"]

    ROOT --> D1
    ROOT --> D2
    ROOT --> D3
    ROOT --> D4
    ROOT --> D5
    ROOT --> D6
    ROOT --> D7
    ROOT --> D8
    ROOT --> D9
    ROOT --> D10
    ROOT --> D11
    ROOT --> D12
    ROOT --> D13
    ROOT --> D14
```

Sources: [docs/awesome-collection.md:24-114]()

---

## Repository Index by Domain

**Diagram: External Repository Identifiers by Domain**

This diagram maps key GitHub repository paths as they appear in `docs/awesome-collection.md` to their domain groupings.

```mermaid
flowchart TD
    FILE["docs/awesome-collection.md"]

    subgraph "IoT lines 24-30"
        IOT_SELF["V33RU/awesome-connected-things-sec"]
        IOT_BT["engn33r/awesome-bluetooth-security"]
        IOT_EMB["fkie-cad/awesome-embedded-and-iot-security"]
        IOT_HACKS["nebgnahz/awesome-iot-hacks"]
    end

    subgraph "Automotive lines 43-49"
        AUTO_VEH["jaredthecoder/awesome-vehicle-security"]
        AUTO_CAN["iDoka/awesome-canbus"]
        AUTO_LIN["iDoka/awesome-linbus"]
        AUTO_CANID["iDoka/awesome-automotive-can-id"]
    end

    subgraph "Firmware lines 33-40"
        FW_OWASP["scriptingxss/firmware-security-testing-methodology"]
        FW_FUZZING["andreia-oca/awesome-embedded-fuzzing"]
        FW_SEC["PreOS-Security/awesome-firmware-security"]
        FW_EMB["iDoka/awesome-embedded-software"]
    end

    subgraph "Radio lines 57-63"
        RAD_CELL["W00t3k/Awesome-Cellular-Hacking"]
        RAD_GNU["ysk256/awesome-gnuradio"]
        RAD_URH["jopohl/urh"]
    end

    subgraph "Protocol Specific lines 85-90"
        PROTO_ZB["hobbyquaker/awesome-zigbee"]
        PROTO_LORA["Lora-net/LoRaMac-node"]
        PROTO_MQTT["hobbyquaker/awesome-mqtt"]
    end

    FILE --> IOT_SELF
    FILE --> IOT_BT
    FILE --> IOT_EMB
    FILE --> IOT_HACKS
    FILE --> AUTO_VEH
    FILE --> AUTO_CAN
    FILE --> AUTO_LIN
    FILE --> AUTO_CANID
    FILE --> FW_OWASP
    FILE --> FW_FUZZING
    FILE --> FW_SEC
    FILE --> FW_EMB
    FILE --> RAD_CELL
    FILE --> RAD_GNU
    FILE --> RAD_URH
    FILE --> PROTO_ZB
    FILE --> PROTO_LORA
    FILE --> PROTO_MQTT
```

Sources: [docs/awesome-collection.md:24-90]()

---

### IoT

[docs/awesome-collection.md:24-30]()

General IoT and embedded security collections. The first entry is a self-link to the host repository.

| Repository Identifier | Notes |
|-----------------------|-------|
| `V33RU/awesome-connected-things-sec` | Self-referential link back to this repository |
| `engn33r/awesome-bluetooth-security` | Bluetooth and BLE security research |
| `fkie-cad/awesome-embedded-and-iot-security` | Fraunhofer FKIE embedded and IoT security index |
| `nebgnahz/awesome-iot-hacks` | Documented real-world IoT device hacks |
| `phodal.github.io/awesome-iot` | General IoT development resources |

---

### Firmware & Binaries

[docs/awesome-collection.md:33-40]()

Firmware analysis methodologies, embedded fuzzing, and binary tooling.

| Repository Identifier | Notes |
|-----------------------|-------|
| `scriptingxss/firmware-security-testing-methodology` | OWASP firmware security testing methodology gitbook |
| `andreia-oca/awesome-embedded-fuzzing` | Embedded-specific fuzzing tools and research |
| `nhivp/Awesome-Embedded` | Embedded systems engineering resources |
| `CaledoniaProject/awesome-opensource-security` *(firmware-tools.md)* | Open source firmware analysis tools subset |
| `PreOS-Security/awesome-firmware-security` | Firmware security tools and audit resources |
| `iDoka/awesome-embedded-software` | Embedded software libraries and frameworks |

---

### Automotive Zone

[docs/awesome-collection.md:43-49]()

CAN bus, LIN bus, and vehicle security. For the repository's own automotive narrative (1990s–2025 car hacking history, tools, standards), see [Automotive Security](#2.7.2).

| Repository Identifier | Coverage |
|-----------------------|---------|
| `jaredthecoder/awesome-vehicle-security` | Vehicle security tools, papers, communities |
| `iDoka/awesome-canbus` | CAN bus hardware, software, and protocol resources |
| `iDoka/awesome-linbus` | LIN bus tools and resources |
| `iDoka/awesome-automotive-can-id` | Automotive CAN ID databases for reverse engineering |

---

### Industrial

[docs/awesome-collection.md:51-55]()

ICS and OT security. For the repository's own ICS narrative (Stuxnet, Triton, CVEs, standards), see [ICS and SCADA Security](#2.7.1).

| Repository Identifier | Coverage |
|-----------------------|---------|
| `hslatman/awesome-industrial-control-system-security` | ICS/SCADA security tools, vulnerabilities, and research |
| `S3cur1tyH4ggis/ICS-Security-Products` | Commercial ICS security product catalog |

---

### Radio

[docs/awesome-collection.md:57-63]()

SDR, cellular hacking, GNU Radio, and general radio engineering.

| Repository Identifier | Coverage |
|-----------------------|---------|
| `W00t3k/Awesome-Cellular-Hacking` | GSM/LTE/5G security research and tools |
| `kyleterry/awesome-radio` | General radio engineering resources |
| `ebu/awesome-broadcasting` | Broadcasting technology (EBU-maintained) |
| `ysk256/awesome-gnuradio` | GNU Radio plugins, tutorials, and modules |
| `jopohl/urh` | Universal Radio Hacker — signal analysis and protocol reversing tool |

---

### Reverse Engineering

[docs/awesome-collection.md:66-69]()

| Repository Identifier | Coverage |
|-----------------------|---------|
| `mytechnotalent/Reverse-Engineering` | Comprehensive reverse engineering tutorial series |

---

### Search Engines

[docs/awesome-collection.md:71-75]()

Resources for device discovery search engines used in recon and asset enumeration. See also [Tools and Utilities](#2.9) for Shodan and Censys in the main resource list.

| Identifier | Coverage |
|-----------|---------|
| Shodan Pentesting Guide (turgensec community) | Practical Shodan usage for pentesters |
| `jakejarvis/awesome-shodan-queries` | Curated Shodan search query collection |
| `edoardottt/awesome-hacker-search-engines` | Aggregated list of OSINT and hacker search engines |

---

### Hardware Hacking & Analysis

[docs/awesome-collection.md:78-83]()

| Repository Identifier | Coverage |
|-----------------------|---------|
| `m3y54m/Embedded-Engineering-Roadmap` | Learning roadmap for embedded systems engineering |
| `darapti/awesome-hardware-hacking` | Hardware hacking techniques and tool references |
| `paulveillard/awesome-hardware-security` | Hardware security research and tools |

---

### Protocol Specific

[docs/awesome-collection.md:85-90]()

Covers three wireless/IoT protocol domains. Inline security resources for these protocols also appear in [Wireless Protocols](#2.2) and [Network and Web Protocols](#2.4).

| Repository Identifier | Protocol |
|-----------------------|---------|
| `hobbyquaker/awesome-zigbee` | Zigbee |
| `Lora-net/LoRaMac-node#resources` | LoRa / LoRaWAN |
| `hobbyquaker/awesome-mqtt` | MQTT |

---

### Simulation & Testbeds

[docs/awesome-collection.md:92-95]()

| Repository Identifier | Coverage |
|-----------------------|---------|
| `rho-ai/awesome-iot-testbeds` | IoT simulation environments and physical testbed setups |

---

### Standards & Compliance

[docs/awesome-collection.md:97-100]()

| Repository Identifier | Coverage |
|-----------------------|---------|
| `standardnotes/awesome-security-standards` | Security standards and compliance framework references |

---

### RFID & NFC

[docs/awesome-collection.md:102-106]()

| Repository Identifier | Coverage |
|-----------------------|---------|
| `doegox/awesome-rfid-talks` | Conference and research talks on RFID security |
| `blasquezmartin/awesome-nfc` | NFC security tools and resources |

---

### Awesome Flipper Zero Lists

[docs/awesome-collection.md:108-111]()

| Repository Identifier | Coverage |
|-----------------------|---------|
| `djsime1/awesome-flipperzero` | Flipper Zero firmware, plugins, payloads, and third-party apps |

---

### Cellular-5G-Security

[docs/awesome-collection.md:112-114]()

This section has no entry in the file's table of contents ([docs/awesome-collection.md:7-21]()). It appears as a trailing `##`-level heading at the bottom of the file.

| Repository Identifier | Coverage |
|-----------------------|---------|
| `onehouwong/Cellular-Security-Papers` | Academic and research papers on cellular network security |

---

## Relationship to Main README Categories

Several domains in `docs/awesome-collection.md` correspond directly to sections in `README.md`. The table below maps file sections to their inline counterparts.

| `docs/awesome-collection.md` Section | Counterpart in `README.md` | Wiki Page |
|--------------------------------------|--------------------------|-----------|
| `#-iot` | `## Industrial and Automotive`, `## Firmware Security`, etc. | [Security Resource Categories](#2) |
| `#-firmware--binaries` | `## Firmware Security` | [Firmware Security](#2.3) |
| `#-automotive-zone` | `### Automotive Security` + `docs/Automotive/automotive-security.md` | [Automotive Security](#2.7.2) |
| `#-industrial` | `### ICS/SCADA` + `docs/ICS/Industrial-Control-Systems.md` | [ICS and SCADA Security](#2.7.1) |
| `#-radio` | `### Cellular (GSM/LTE/5G)`, `### NFC/RFID` | [Wireless Protocols](#2.2) |
| `#-protocol-specific` | `### Zigbee / Z-Wave`, `### LoRa / LoRaWAN`, `### MQTT` | [Wireless Protocols](#2.2), [Network and Web Protocols](#2.4) |
| `#-hardware-hacking--analysis` | `## Hardware Attacks` | [Hardware Attacks](#2.1) |
| `#-search-engines` | `### Search Engines` | [Tools and Utilities](#2.9) |
| `#-rfid--nfc` | `### NFC/RFID` | [Wireless Protocols](#2.2) |

Sources: [docs/awesome-collection.md:7-114](), [README.md:54-242]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the process for contributing to the `awesome-connected-things-sec` repository: the full fork-to-PR workflow, branch and commit naming conventions, the maintainer review process, the core team, and the MIT license terms under which the repository is published. For background on what the repository contains, see page [1](#1). For details on the resource categories you might be adding to, see page [2](#2).

---

## Contribution Workflow

All contributions follow a standard fork-based GitHub workflow. The authoritative source for these steps is [CONTRIBUTING.md:8-17]().

**Step-by-step:**

| Step | Action |
|------|--------|
| 1 | Fork the repository on GitHub |
| 2 | Clone your fork to your local environment |
| 3 | Create a descriptive branch (see naming conventions below) |
| 4 | Make changes to `README.md` or files under `docs/` |
| 5 | Write a clear commit message (see format below) |
| 6 | Push your branch and open a Pull Request |

**Contribution Workflow Diagram**

```mermaid
flowchart TD
    FORK["Fork repository\ngithub.com/V33RU/awesome-connected-things-sec"]
    CLONE["git clone <your-fork>"]
    BRANCH["git checkout -b <branch-name>"]
    EDIT["Edit files:\nREADME.md\ndocs/ICS/Industrial-Control-Systems.md\ndocs/Automotive/automotive-security.md\ndocs/awesome-collection.md"]
    COMMIT["git commit -m '<type>: <description>'"]
    PUSH["git push origin <branch-name>"]
    PR["Open Pull Request\nagainst master branch"]
    REVIEW["Maintainer Review\n(Mr-IoT / mdsaqeeb)"]
    MERGED["Merged into master"]

    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> EDIT
    EDIT --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    REVIEW -->|"Approved"| MERGED
    REVIEW -->|"Changes requested"| EDIT
```

Sources: [CONTRIBUTING.md:8-17]()

---

## Branch Naming Conventions

Branches should have a prefix describing the type of change, followed by a short slug describing what changed. Examples are given in [CONTRIBUTING.md:11-12]().

| Prefix | Purpose | Example |
|--------|---------|---------|
| `add/` | Add a new resource or section | `add/new-bluetooth-resource` |
| `fix/` | Fix a broken link or typo | `fix/broken-link` |
| `update/` | Update or improve an existing entry | `update/firmware-section` |

---

## Commit Message Format

Commit messages follow a `<type>: <description>` pattern. This is documented in [CONTRIBUTING.md:14-15]().

| Type | When to use | Example |
|------|------------|---------|
| `fix` | Correcting a broken or outdated link | `fix: update dead link in zigbee section` |
| `docs` | Adding or improving a resource entry | `docs: add BLE reversing resource` |

---

## Files That May Be Changed

The following diagram maps contribution categories to the specific files in the repository they affect.

**Contributor Change Targets**

```mermaid
flowchart LR
    CONTRIB["Contributor Change"]

    CONTRIB --> README["README.md\n(primary resource list,\n900+ entries across 13 sections)"]
    CONTRIB --> ICS["docs/ICS/Industrial-Control-Systems.md\n(ICS/SCADA guide)"]
    CONTRIB --> AUTO["docs/Automotive/automotive-security.md\n(Automotive security guide)"]
    CONTRIB --> AWESOME["docs/awesome-collection.md\n(Curated list index)"]
    CONTRIB --> CONTRIB_MD["CONTRIBUTING.md\n(contribution guidelines themselves)"]

    README --> SEC1["Hardware Attacks section"]
    README --> SEC2["Wireless Protocols section"]
    README --> SEC3["Firmware Security section"]
    README --> SEC4["13 total top-level sections"]
```

Sources: [README.md:241-242](), [CONTRIBUTING.md:1-17]()

---

## Review Process

Once a Pull Request is submitted, a maintainer reviews it before it is merged. The review criteria are described in [CONTRIBUTING.md:22-27]().

- A maintainer inspects the PR for formatting consistency, duplicate entries, link quality, and appropriate section placement.
- You may receive a request for small changes before approval.
- On approval, the PR is merged into the `master` branch.

All contributors are expected to be respectful, professional, and collaborative. The repository follows a Code of Conduct referenced in [CONTRIBUTING.md:27]().

---

## Core Team

The current maintainers responsible for reviewing and merging contributions are listed in [CONTRIBUTING.md:32-36]().

| GitHub Handle | Role | LinkedIn |
|---------------|------|----------|
| [Mr-IoT](https://github.com/v33ru) | Project Lead | linkedin.com/in/veeraiot |
| [Mohammed Saqeeb Shariff](https://github.com/mdsaqeeb) | Core Member | linkedin.com/in/mdsaqeeb |

**Maintainer and Contributor Relationship**

```mermaid
flowchart TD
    CONTRIBUTOR["Community Contributor"]
    GITHUB["GitHub Pull Request\nagainst master branch"]
    LEAD["Mr-IoT (v33ru)\nProject Lead"]
    CORE["mdsaqeeb\nCore Member"]
    MASTER["master branch\nREADME.md / docs/"]

    CONTRIBUTOR -->|"opens PR"| GITHUB
    GITHUB -->|"reviewed by"| LEAD
    GITHUB -->|"reviewed by"| CORE
    LEAD -->|"merges"| MASTER
    CORE -->|"merges"| MASTER
```

Sources: [CONTRIBUTING.md:32-36]()

---

## Contributor Acknowledgements

Contributors who have submitted accepted changes are listed in [CONTRIBUTING.md:44-56](). Current acknowledged contributors:

| # | Contributor |
|---|-------------|
| 1 | Besim ALTINOK ([besimaltnok](https://github.com/besimaltnok)) |
| 2 | David Sopas ([dsopas](https://github.com/dsopas)) |
| 3 | Josiah Bruner ([JosiahOne](https://github.com/JosiahOne)) |
| 4 | Thomas ([thom-s](https://github.com/thom-s)) |
| 5 | Ajmal Aboobacker ([B3EF](https://github.com/B3EF)) |
| 6 | RDxR10 ([RDxR10](https://github.com/RDxR10)) |
| 7 | 9lyph ([9lyph](https://github.com/9lyph)) |
| 8 | Naimul Islam ([NaimulIslam9m](https://github.com/NaimulIslam9m)) |
| 9 | beyefendi ([beyefendi](https://github.com/beyefendi)) |
| 10 | Kartheek Lade ([KartheekLade](https://github.com/KartheekLade)) |

Submitting an accepted contribution gets you added to this list. See [CONTRIBUTING.md:57]().

Sources: [CONTRIBUTING.md:42-57]()

---

## License

The repository is published under the MIT License. The full text is in [LICENSE:1-21]().

Key terms:

| Term | Detail |
|------|--------|
| License type | MIT |
| Copyright holder | Mr-IoT (2023) |
| Permissions | Use, copy, modify, merge, publish, distribute, sublicense, sell |
| Condition | Copyright notice and permission notice must be included in all copies |
| Warranty | None — provided "as is" without warranty of any kind |

The MIT License is a permissive open-source license. It imposes no restrictions on using the curated content or derivative works, provided the copyright notice in [LICENSE:3]() is preserved.

Sources: [LICENSE:1-21]()

---

# Page: Site Configuration

# Site Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/_config.yml](.github/_config.yml)
- [_config.yml](_config.yml)

</details>



This page documents the Jekyll-based GitHub Pages configuration for the `awesome-connected-things-sec` repository. It covers the two `_config.yml` files, their metadata fields, theme choices, and how they relate to rendering the repository content as a website. For information about the content structure that is rendered by this site, see the Overview page ([1](#1)) and Security Resource Categories ([2](#2)).

---

## Jekyll and GitHub Pages

The repository uses [Jekyll](https://jekyllrb.com/) via GitHub Pages to render `README.md` and the other Markdown documents as a static website. No custom build pipeline exists — GitHub Pages picks up `_config.yml` automatically from the repository root and applies the specified theme and metadata.

---

## Configuration Files

There are two `_config.yml` files in the repository. They serve different rendering contexts and specify different themes.

**Configuration file comparison:**

| Field | `_config.yml` (root) | `.github/_config.yml` |
|---|---|---|
| `title` | `IoT Security Research Group` | `Midnight theme` |
| `description` | `Curated list` | `Midnight is a theme for GitHub Pages.` |
| `show_downloads` | `true` | `true` |
| `google_analytics` | *(empty)* | *(empty)* |
| `theme` | `jekyll-theme-hacker` | `jekyll-theme-midnight` |

Sources: [_config.yml:1-5](), [.github/_config.yml:1-5]()

---

### Root Config: `_config.yml`

[_config.yml:1-5]()

This is the primary configuration file. GitHub Pages reads this file from the repository root when serving the main GitHub Pages site.

| Field | Value | Effect |
|---|---|---|
| `title` | `IoT Security Research Group` | Sets the browser tab title and site header |
| `description` | `Curated list` | Subtitle shown in the site header |
| `show_downloads` | `true` | Displays `.zip` / `.tar.gz` download buttons for the repo |
| `google_analytics` | *(empty)* | Analytics tracking is present as a field but not active |
| `theme` | `jekyll-theme-hacker` | Applies the [Hacker theme](https://github.com/pages-themes/hacker): dark background, green monospace text |

Sources: [_config.yml:1-5]()

---

### Alternate Config: `.github/_config.yml`

[.github/_config.yml:1-5]()

This file is stored inside the `.github/` directory. It applies the `jekyll-theme-midnight` theme — a dark blue theme — and carries a placeholder `title` and `description` that appear to be leftover from theme scaffolding rather than intentional site identity.

| Field | Value | Notes |
|---|---|---|
| `title` | `Midnight theme` | Placeholder title, not the project identity |
| `description` | `Midnight is a theme for GitHub Pages.` | Default boilerplate from the theme |
| `show_downloads` | `true` | Consistent with the root config |
| `google_analytics` | *(empty)* | Not active |
| `theme` | `jekyll-theme-midnight` | Dark blue/slate Jekyll theme |

This file is referenced by `docs/test.md`, which functions as an alternate UI experiment mirroring the navigation structure of `README.md`. See Diagram 1 in the repository file structure overview.

Sources: [.github/_config.yml:1-5]()

---

## Configuration Structure Diagram

The following diagram maps both configuration files to the fields they define and the themes they apply.

**Diagram: Jekyll Config File Relationships**

```mermaid
graph TD
    ROOTCFG["_config.yml"]
    GHCFG[".github/_config.yml"]

    ROOTCFG --> R_TITLE["title: \"IoT Security Research Group\""]
    ROOTCFG --> R_DESC["description: \"Curated list\""]
    ROOTCFG --> R_DL["show_downloads: true"]
    ROOTCFG --> R_GA["google_analytics: (empty)"]
    ROOTCFG --> R_THEME["theme: jekyll-theme-hacker"]

    GHCFG --> G_TITLE["title: \"Midnight theme\""]
    GHCFG --> G_DESC["description: \"Midnight is a theme for GitHub Pages.\""]
    GHCFG --> G_DL["show_downloads: true"]
    GHCFG --> G_GA["google_analytics: (empty)"]
    GHCFG --> G_THEME["theme: jekyll-theme-midnight"]

    R_THEME --> HACKER["jekyll-theme-hacker\n(dark, green monospace)"]
    G_THEME --> MIDNIGHT["jekyll-theme-midnight\n(dark blue/slate)"]
```

Sources: [_config.yml:1-5](), [.github/_config.yml:1-5]()

---

## Rendering Flow Diagram

This diagram shows which files each config applies to and how content flows to the rendered site.

**Diagram: Config-to-Content Rendering Path**

```mermaid
flowchart TD
    README["README.md\n(primary content)"]
    DOCS["docs/\n(ICS, Automotive, Awesome, Contributing)"]
    TESTMD["docs/test.md\n(alternate UI experiment)"]

    ROOTCFG["_config.yml\ntheme: jekyll-theme-hacker\ntitle: IoT Security Research Group"]
    GHCFG[".github/_config.yml\ntheme: jekyll-theme-midnight\ntitle: Midnight theme"]

    ROOTCFG -->|"configures rendering of"| README
    ROOTCFG -->|"configures rendering of"| DOCS
    GHCFG -->|"alternate config for"| TESTMD

    README -->|"rendered via jekyll-theme-hacker"| MAINSITE["Main GitHub Pages site\n(dark green monospace)"]
    TESTMD -->|"rendered via jekyll-theme-midnight"| ALTSITE["Alternate theme preview\n(dark blue/slate)"]
```

Sources: [_config.yml:1-5](), [.github/_config.yml:1-5]()

---

## Site Identity

The `title` field in `_config.yml` is `IoT Security Research Group` [_config.yml:1](). This is the identity the project presents in the rendered site header. It aligns with the repository's stated goal of being a research-grade curated resource list for security professionals working on connected device security, maintained by the core team (see Contributing page [4](#4)).

The `description` field is set to `Curated list` [_config.yml:2](), which is intentionally brief. The actual detailed description of the project scope lives in `README.md`.

---

## Field Reference

| Jekyll Field | Purpose | Defined In |
|---|---|---|
| `title` | Site/page title rendered in the theme header | `_config.yml`, `.github/_config.yml` |
| `description` | Subtitle shown below the title in supported themes | `_config.yml`, `.github/_config.yml` |
| `show_downloads` | Adds download buttons (`.zip`, `.tar.gz`) to the site | `_config.yml`, `.github/_config.yml` |
| `google_analytics` | Tracking ID for Google Analytics (empty = disabled) | `_config.yml`, `.github/_config.yml` |
| `theme` | Jekyll theme gem to apply for site layout/styling | `_config.yml`, `.github/_config.yml` |

Sources: [_config.yml:1-5](), [.github/_config.yml:1-5]()
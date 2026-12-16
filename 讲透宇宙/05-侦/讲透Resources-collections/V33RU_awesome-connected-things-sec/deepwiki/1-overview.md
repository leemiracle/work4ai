<!-- source: DeepWiki mcp.deepwiki.com · repo V33RU/awesome-connected-things-sec · page 1 Overview · fetched 2026-11-16 -->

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


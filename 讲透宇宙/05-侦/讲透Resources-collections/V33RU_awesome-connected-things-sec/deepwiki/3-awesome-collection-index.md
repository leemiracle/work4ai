<!-- source: DeepWiki mcp.deepwiki.com · repo V33RU/awesome-connected-things-sec · page 3 Awesome Collection Index · fetched 2026-11-16 -->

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


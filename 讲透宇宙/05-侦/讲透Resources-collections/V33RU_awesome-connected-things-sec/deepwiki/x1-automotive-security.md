<!-- source: DeepWiki mcp.deepwiki.com · repo V33RU/awesome-connected-things-sec · extra page Automotive Security · fetched 2026-11-16 -->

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


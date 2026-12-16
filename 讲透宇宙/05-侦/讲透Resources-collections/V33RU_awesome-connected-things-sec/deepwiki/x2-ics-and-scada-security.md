<!-- source: DeepWiki mcp.deepwiki.com · repo V33RU/awesome-connected-things-sec · extra page ICS and SCADA Security · fetched 2026-11-16 -->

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


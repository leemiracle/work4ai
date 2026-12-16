<!-- source: DeepWiki mcp.deepwiki.com · repo tigard-tools/tigard · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tigard.kicad_pcb](tigard.kicad_pcb)
- [tigard.lib](tigard.lib)
- [tigard.sch](tigard.sch)

</details>



## Purpose and Scope

This page provides technical definitions for hardware protocols, electrical concepts, board features, and KiCad design terminology referenced across the Tigard repository. Each term is contextualized with its architectural role in the hardware design and linked to the corresponding source files in the repository.

---

## Hardware and Protocol Terms

### FT2232H
The **FT2232H** is a high-speed USB 2.0 to dual-channel UART/MPSSE integrated circuit manufactured by FTDI. In Tigard, it acts as the primary bridge controller, providing two independent channels: Channel A is dedicated to general-purpose synchronous/asynchronous protocols via the MPSSE engine, and Channel B is dedicated to asynchronous UART communication (`[README.md:52]`).

### MPSSE
The **Multi-Protocol Synchronous Serial Engine (MPSSE)** is a dedicated hardware block inside the FT2232H chip that facilitates synchronous serial protocols such as SPI, I2C, JTAG, and SMBus via hardware state machines rather than bit-banging (`[README.md:41-42]`).

### VTGT / VREF
**VTGT** (Target Voltage) and **VREF** (Reference Voltage) are power nets that supply the B-side of the level shifters and interface with external target systems (`[tigard.kicad_pcb:188-190]`, `[tigard.lib:157-200]`). Depending on the position of the voltage selector switch, VTGT either sources power from Tigard's onboard regulators (`+1V8`, `+3V3`, `+5V`) to power an unpowered target, or accepts voltage from a powered target to set the operating threshold (`[README.md:77-84]`).

```mermaid
graph TD
    sub5["Code Entity Space"]
    VTGT_NET["VTGT Net [tigard.kicad_pcb:189]"]
    VREF_NET["VREF Net [tigard.kicad_pcb:180]"]
    LDO_18["AP7365-18 [tigard.lib:4-21]"]
    LDO_33["AP7365-33 [tigard.lib:23-40]"]
    
    VTGT_NET -->|"Selected via Voltage Switch"| LDO_18
    VTGT_NET -->|"Selected via Voltage Switch"| LDO_33
    VREF_NET -->|"Level Shifter VCCB"| VTGT_NET

    style VTGT_NET fill:#fff,stroke:#000,stroke-width:1px
    style VREF_NET fill:#fff,stroke:#000,stroke-width:1px
    style LDO_18 fill:#fff,stroke:#000,stroke-width:1px
    style LDO_33 fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [README.md:75-84](), [tigard.kicad_pcb:188-190](), [tigard.lib:4-40]()*

### COPI / CIPO
**COPI** (Controller Out Peripheral In) and **CIPO** (Controller In Peripheral Out) are modern terminology replacements for MOSI and MISO in SPI serial communication buses, representing data lines flowing from the controller to the peripheral and vice versa (`[tigard.kicad_pcb:186-187]`).

### Level Shifter
A **Level Shifter** is a bidirectional voltage translator IC (`SN74LVC8T245`) that allows communication between devices operating at different voltage thresholds (e.g., Tigard's internal 3.3V logic and a target system operating anywhere from 1.8V to 5.5V) (`[README.md:53]`, `[tigard.lib:54-88]`).

```mermaid
graph TD
    sub6["Code Entity Space"]
    LVC["SN74LVC8T245 [tigard.lib:54-88]"]
    VCCA["VCCA [tigard.lib:63]"]
    VCCB["VCCB [tigard.lib:78-79]"]
    A_SIDE["A1-A8 [tigard.lib:64,80-86]"]
    B_SIDE["B1-B8 [tigard.lib:68-73]"]

    VCCA -->|"Internal 3.3V Power"| LVC
    VCCB -->|"VTGT Reference Power"| LVC
    A_SIDE -->|"FT2232H Side"| LVC
    B_SIDE -->|"Target Header Side"| LVC

    style LVC fill:#fff,stroke:#000,stroke-width:1px
    style VCCA fill:#fff,stroke:#000,stroke-width:1px
    style VCCB fill:#fff,stroke:#000,stroke-width:1px
    style A_SIDE fill:#fff,stroke:#000,stroke-width:1px
    style B_SIDE fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [README.md:53](), [tigard.lib:54-88]()*

### LDO
**Low-Dropout (LDO) Linear Regulator**: Onboard voltage regulators (`AP7365-18` for 1.8V and `AP7365-33` for 3.3V) that step down the USB VBUS or 5V rail to power internal logic and target supply options (`[README.md:54]`, `[tigard.lib:4-40]`).

### DP4T
**Double-Pole Four-Throw**: A multi-position slide switch used as Tigard's mode switch to reroute I/O signal paths between SPI/JTAG and I2C/SWD configurations (`[README.md:55]`, `[tigard.lib:90-126]`).

### Qwiic / Cortex Header / Tails / Stripes / Dens
* **Qwiic**: A 4-pin I2C connector standard using a 1mm pitch JST-SH connector.
* **Cortex Header**: A standard 10-pin (2x5) 0.05" pitch ARM Cortex Debug connector supporting JTAG and SWD (`[README.md:23-25]`).
* **Tails / Stripes**: User accessories and color-coded ribbon cables or pin headers used to hook up target systems (`[README.md:30]`).
* **Dens**: Custom 3D-printable or laser-cut cases designed to house the Tigard hardware (`[README.md:31]`).

---

## KiCad Design Terminology

### Netclass
A **Netclass** defines a collection of design rules (such as default trace clearance, trace width, via dimensions, and differential pair gaps) applied to specific net groups in the layout (`[tigard.kicad_pcb:195-203]`).

### Footprint
A **Footprint** is the physical copper pad and silkscreen layout on a PCB that matches the pin layout of a specific electronic component package (`[tigard.kicad_pcb:8]`).

### Zone
A **Zone** is a filled copper polygon area on a PCB layer used for power distribution (e.g., `GND`, `PWR`) and electromagnetic shielding (`[tigard.kicad_pcb:7]`).

### Courtyard (`F.CrtYd` / `B.CrtYd`)
The **Courtyard** layer defines the boundary exclusion area around a footprint. It ensures that components are placed with sufficient mechanical clearance to prevent physical collisions during automated assembly (`[tigard.kicad_pcb:40-41]`).

### F.Cu
**Front Copper (`F.Cu`)** is the primary top-layer copper plane used for signal routing and component land connections in multilayer PCB stacks (`[tigard.kicad_pcb:22]`).

### Edge.Cuts
**Edge.Cuts** is the dedicated mechanical layer in KiCad where board outlines, slot cuts, and physical board dimensions are drawn for fabrication (`[tigard.kicad_pcb:44]`).

---
*Sources: [tigard.kicad_pcb:1-250](), [README.md:1-160](), [tigard.lib:1-202]()*
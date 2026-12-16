<!-- source: DeepWiki mcp.deepwiki.com · repo tigard-tools/tigard · page 2 Hardware Design · fetched 2026-11-16 -->

# Hardware Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard.kicad_pcb](tigard.kicad_pcb)
- [tigard.sch](tigard.sch)

</details>



## Purpose and Scope
This page provides a high-level overview of the hardware design for the Tigard multi-protocol hardware hacking interface. The electrical design encompasses the schematic entry, multi-layer PCB layout, and custom symbol/footprint libraries managed via KiCad. 

As a parent page, this overview summarizes the core electrical subsystems—including USB-C connectivity, LDO power regulation, the FT2232HQ USB-to-serial/MPSSE engine, and level shifting—while deferring granular design specifics to dedicated child pages.

Sources: `tigard.sch:1-15`, `tigard.kicad_pcb:1-20`

---

## Hardware Architecture Overview

The following diagram illustrates the relationship between the major hardware subsystems defined in the KiCad project files (`tigard.sch` and `tigard.kicad_pcb`), bridging natural language functional blocks to their underlying file entities and nets.

```mermaid
graph TD
    subgraph "Schematic Entry (tigard.sch)"
        USB["USB-C Receptacle (J1)"] -->|"/VBUS, /USB_DP, /USB_DN"| LDO["LDO Regulators (U1, U2)"]
        LDO -->|"+1V8, +3V3, +5V"| FT["FT2232HQ Bridge"]
        FT -->|"/BD0-/BD7, /AD0-@AD6"| Shifters["Level Shifters"]
        Shifters -->|"/VTARGET, VREF"| Headers["Target Connectors"]
    end

    subgraph "PCB Implementation (tigard.kicad_pcb)"
        Layers["4-Layer Stackup (F.Cu, GND, PWR, B.Cu)"]
        Nets["Net Classes & Routing (tigard.kicad_pcb:108-194)"]
        Footprints["Modules & Placement (tigard.kicad_pcb:8)"]
    end

    USB -.-> Footprints
    FT -.-> Nets
```
Sources: `tigard.sch:1-257`, `tigard.kicad_pcb:1-270`

---

## 2.1. Schematic (`tigard.sch`)

The schematic entry captures the complete circuit topology of Tigard across a single-sheet KiCad design (`tigard.sch`). It integrates USB power conditioning, dual-voltage LDO regulation (+1.8V and +3.3V), the FT2232HQ controller, configuration EEPROM, and bidirectional level shifters.

For detailed subsystem-by-subsystem breakdowns, see [Schematic (tigard.sch)](#2.1).

Sources: `tigard.sch:1-15`

### 2.1.1. Power and USB Subsystem
The power subsystem handles VBUS filtering from the USB-C receptacle (`J1`), configuring CC resistors (`R1`, `R2`) for power role detection [tigard.sch:33-59], and generating stable rails via AP7365 LDO regulators (`U1` for +1.8V and `U2` for +3.3V) [tigard.sch:83-95, 204-216]. Nets such as `VTARGET` and `VREF` distribute voltages to target interfaces.

Sources: `tigard.sch:17-257`

### 2.1.2. Level Shifting and Signal Routing
To interface safely with target devices operating at various logic levels (1.8V to 5.5V), Tigard utilizes SN74LVC8T245 translators. Direction and output enable control lines, combined via mode switches, route signals from the FT2232HQ MPSSE channels through to the logic analyzer (LA) ports and expansion pin headers.

Sources: `tigard.sch:1-257`

---

## 2.2. PCB Layout (`tigard.kicad_pcb`)

The physical board layout is defined in `tigard.kicad_pcb`, utilizing a 4-layer stackup optimized for signal integrity and power distribution. 

```mermaid
graph LR
    subgraph "Stackup (tigard.kicad_pcb:21-44)"
        L1["F.Cu (Signal)"]
        L2["GND (Power Plane)"]
        L3["PWR (Power Plane)"]
        L4["B.Cu (Signal)"]
    end
    
    subgraph "Routing & Zones"
        Nets["86 Nets (tigard.kicad_pcb:9)"]
        Tracks["971 Tracks (tigard.kicad_pcb:6)"]
        Modules["92 Modules/Footprints (tigard.kicad_pcb:8)"]
    end

    L1 --- Nets
    L2 --- Nets
    L3 --- Nets
    L4 --- Nets
```
Sources: `tigard.kicad_pcb:1-44`

The design features controlled differential pair routing for USB lines (`/USB_DP`, `/USB_DN`), optimized footprint placement for thermal dissipation under IC packages, and comprehensive ground/power planes (`GND`, `+5V`, `+3V3`, `+1V8`). The board outline is constrained by the `Edge.Cuts` layer [tigard.kicad_pcb:38].

For detailed trace width rules, netclasses, and manufacturing outputs, see [PCB Layout (tigard.kicad_pcb)](#2.2).

Sources: `tigard.kicad_pcb:1-11159`

---

## 2.3. Symbol Libraries (`tigard.lib`, `tigard-cache.lib`, `tigard.dcm`)

Custom schematic symbols, cached component states, and metadata definitions are housed in the project's library files. These files link the schematic representations to specific manufacturer part numbers (MPNs), LCSC component IDs, and footprint associations.

For details on symbol structure, documentation entries, and cache management, see [Symbol Libraries (tigard.lib, tigard-cache.lib, tigard.dcm)](#2.3).

Sources: `tigard.sch:16-257`

---


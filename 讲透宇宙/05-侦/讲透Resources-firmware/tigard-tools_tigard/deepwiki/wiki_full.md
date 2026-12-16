# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [tigard-render.png](tigard-render.png)
- [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl](tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl)
- [tigard.pretty/Tigard_Logo.kicad_mod](tigard.pretty/Tigard_Logo.kicad_mod)

</details>



## Purpose and Scope
Tigard is an open-source, FTDI FT2232H-based multi-protocol hardware hacking interface designed for seamless interaction with diverse target systems [README.md:4-6](). Unlike standard breakout boards, Tigard integrates dual-port operation [README.md:52](), high-performance directional level shifters (1.8V to 5.5V) [README.md:53](), flexible power selection switches [README.md:54](), and mode-selection circuitry [README.md:55]() into a single robust hardware tool. 

The repository houses the complete open hardware design, including the KiCad schematic and PCB layout [tigard-render.png:1-2](), custom symbol and footprint libraries, 3D shape models [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-19](), and documentation. The project is licensed under the Creative Commons Attribution-ShareAlike 4.0 International License [LICENSE.txt:1-4]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MultiProtocolHardwareInterface"] --> B["VoltageAndPowerControl"]
        A --> C["SignalLevelShifting"]
    end
    subgraph "CodeEntitySpace"
        D["README.md"] --> E["FT2232HQ"]
        F["tigard.sch"] --> G["AP7365"]
        F --> H["SN74LVC8T245"]
        I["tigard.kicad_pcb"] --> J["Edge.Cuts"]
    end
    
    style A stroke:#333,stroke-width:2px
    style D stroke:#333,stroke-width:2px
```
*Sources: [README.md:4-6](), [README.md:48-58](), [LICENSE.txt:1-4]()*

---

## Repository Structure and Project Layout
The repository is structured around a central KiCad project containing schematic capture files, board layout files, custom libraries, and production output artifacts. 

For detailed information on project configuration files, library table mappings (`fp-lib-table`/`sym-lib-table`), `.gitignore` artifact policies, and production output directories, see [Repository Layout and KiCad Project Setup](#1.1).

```mermaid
graph TD
    Root["tigard-tools/tigard"] --> Pro["tigard.pro"]
    Root --> Sch["tigard.sch"]
    Root --> Pcb["tigard.kicad_pcb"]
    Root --> Pretty["tigard.pretty"]
    Root --> Shapes["tigard.3dshapes"]
    Root --> License["LICENSE.txt"]
    Root --> Readme["README.md"]

    style Root stroke:#333,stroke-width:2px
```
*Sources: [README.md:4-6](), [LICENSE.txt:1-4]()*, [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-19](), [tigard.pretty/Tigard_Logo.kicad_mod:1-5]()

---

## Board Features and Operating Modes
Tigard incorporates switch-selectable voltage references and mode multiplexing to adapt its I/O pins for protocols such as UART, SPI, I2C, JTAG, and SWD. It supports target-powered, Tigard-powered, and self-powered topologies alongside diagnostic LEDs [README.md:48-58]().

For detailed configuration procedures, switch matrix layouts, and operating state definitions, see [Board Features and Operating Modes](#1.2).

*Sources: [README.md:48-58](), [README.md:59-98]()*

---

# Page: Repository Layout and KiCad Project Setup

# Repository Layout and KiCad Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fp-lib-table](fp-lib-table)
- [sym-lib-table](sym-lib-table)
- [tigard.pro](tigard.pro)

</details>



This page details the structural organization of the Tigard hardware repository, focusing on project-wide configuration parameters defined in `tigard.pro`, library resolution tables (`sym-lib-table` and `fp-lib-table`), build artifact exclusion policies via `.gitignore`, and production output directories.

---

## 1. KiCad Project Configuration (`tigard.pro`)

The project configuration file `tigard.pro` defines global schematic editor settings, board stackup geometry, netclass defaults, and production plot configurations. 

### Layer Stackup and Geometrical Constraints
Tigard is designed as a 4-layer printed circuit board with a standard total thickness of `1.6` mm [tigard.pro:19-20](). The copper layers are explicitly mapped in the `[pcbnew]` configuration blocks:
* `F.Cu`: Front copper layer (signal/routing) [tigard.pro:67-70]()
* `In1.Cu`: Internal copper layer 1, designated as `GND` [tigard.pro:71-74]()
* `In2.Cu`: Internal copper layer 2, designated as `PWR` (power plane) [tigard.pro:75-78]()
* `B.Cu`: Back copper layer (signal/routing) [tigard.pro:191-194]()

Design rule checks (DRC) and routing constraints enforce minimum track widths of `0.15` mm, minimum via diameters of `0.5` mm with a `0.25` mm drill size, and a prohibition against overlapping courtyards (`ProhibitOverlappingCourtyards=1`) [tigard.pro:21-42](). Default netclasses establish baseline clearance and track width rules for unclassified nets [tigard.pro:233-244]().

### Production Plot Settings
The schematic editor section configures the automated output directory for manufacturing files using the `PlotDirectoryName` parameter [tigard.pro:245-254]().

```mermaid
graph TD
    subgraph "tigard.pro"
        A["ProjectRoot"] --> B["pcbnewSettings"]
        A --> C["eeschemaSettings"]
        B --> D["CopperLayerCount=4"]
        B --> E["BoardThickness=1.6"]
        B --> F["LayerF_Cu[tigard.pro:67]"]
        B --> G["LayerIn1_Cu_GND[tigard.pro:71]"]
        B --> H["LayerIn2_Cu_PWR[tigard.pro:75]"]
        B --> I["LayerB_Cu[tigard.pro:191]"]
        C --> J["PlotDirectoryName=tigard-prod/[tigard.pro:248]"]
    end
```

Sources: `tigard.pro` [tigard.pro:1-254]()

---

## 2. Library Mapping and Path Resolution

KiCad relies on explicit library tables to locate schematic symbols and physical footprints relative to the project root directory. Tigard uses the `${KIPRJMOD}` environment variable to ensure portable path resolution.

### Schematic Symbol Table (`sym-lib-table`)
The schematic library table maps the legacy symbol library `tigard` to the repository root [sym-lib-table:1-3](). The entry binds the nickname `tigard` to `${KIPRJMOD}/tigard.lib` using the `Legacy` library format [sym-lib-table:2]().

### Footprint Table (`fp-lib-table`)
The footprint library table registers the native KiCad footprint library folder `tigard.pretty` [fp-lib-table:1-3](). It associates the nickname `tigard` with `${KIPRJMOD}/tigard.pretty` under the `KiCad` table type [fp-lib-table:2]().

```mermaid
graph TD
    subgraph "Library Resolution Architecture"
        KIPRJMOD["KIPRJMOD Root Variable"] --> SYM["sym-lib-table"]
        KIPRJMOD --> FP["fp-lib-table"]
        
        SYM --> LIB["tigard.lib [sym-lib-table:2]"]
        FP --> PRETTY["tigard.pretty [fp-lib-table:2]"]
    end
```

Sources: `sym-lib-table` [sym-lib-table:1-3](), `fp-lib-table` [fp-lib-table:1-3]()

---

## 3. Build Artifact Policy and Exclusions (`.gitignore`)

To maintain a clean repository state, the `.gitignore` file defines strict rules preventing temporary editor files, auto-generated netlists, design rule check caches, and manufacturing outputs from being tracked under version control.

The exclusion policy is categorized into distinct operational groups:
* **Temporary & Backup Files:** Editor autosaves (`_autosave-*`), backup schematics (`*.sch-bak`), layout backups (`*.kicad_pcb-bak`), and cache info (`fp-info-cache`) [.gitignore:4-16]().
* **Netlists & Autorouter Files:** Eeschema exported netlists (`*.net`) and Pcbnew session/Specctra DSN routing files (`*.dsn`, `*.ses`) [.gitignore:18-23]().
* **Bill of Materials (BOM):** Exported spreadsheet and XML bills of materials (`*.csv`, `*.xml`) [.gitignore:25-28]().
* **Manufacturing Outputs:** Gerber archives (`*.zip`, `*gerber*`) and the dedicated production target directory `tigard-prod/` [.gitignore:29-33]().
* **Rescue Libraries:** Automatic schematic rescue artifacts (`*-rescue.dcm`, `*-rescue.lib`) [.gitignore:34-36]().

```mermaid
graph TD
    subgraph "Git Exclusion Workflow (.gitignore)"
        TIG["Working Directory"] --> TMP["Temporary Files (*.bak, *.kicad_pcb-bak) [.gitignore:6-15]"]
        TIG --> NET["Netlists & Routing (*.net, *.dsn, *.ses) [.gitignore:19-23]"]
        TIG --> BOM["BOM Outputs (*.csv, *.xml) [.gitignore:26-27]"]
        TIG --> PROD["Production Directory (tigard-prod/) [.gitignore:32]"]
        TIG --> RES["Rescues (*-rescue.lib) [.gitignore:36]"]
    end
```

Sources: `.gitignore` [.gitignore:1-36]()

---

# Page: Board Features and Operating Modes

# Board Features and Operating Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tigard.sch](tigard.sch)

</details>



## Purpose and Scope

This page documents the hardware features and operating modes of the Tigard multi-protocol hardware hacking tool [README.md:4-6](). It covers switch-selectable voltage options, power supply topologies (Target-powered, Tigard-powered, and Self-powered configurations), operating mode selection (SPI/JTAG vs. SWD/I2C), LED diagnostic indicators [README.md:48-58](), and the R16 hardware modification hack. 

---

## 1. Voltage Selection and Power Supply Topologies

Tigard features an on-board voltage selection mechanism that controls the reference voltage (`VTGT` / `VREF`) for its directional level shifters (`SN74LVC8T245`) and can supply power to external target systems [README.md:53-54, 75-85](). The power architecture relies on dual AP7365 Low-Dropout (LDO) regulators providing fixed rails (`+1V8` and `+3V3`) alongside `+5V` sourced directly from the USB-C VBUS input [tigard.sch:83-94, 204-216]().

```mermaid
graph TD
    subgraph "Power Subsystem [tigard.sch]"
      USBC["USB-C VBUS [+5V]"] --> LDO1["AP7365-18 [+1V8]"]
      USBC --> LDO2["AP7365-33 [+3V3]"]
      USBC --> V5["Direct +5V Rail"]
    end

    subgraph "Voltage Switch [README.md]"
      LDO1 --> SW1["Voltage Selector Switch"]
      LDO2 --> SW1
      V5 --> SW1
      EXT["External VTGT Pin"] --> SW1
    end

    subgraph "Level Shifters & Target"
      SW1 --> VREF["VTGT / VREF Net"]
      VREF --> SHIFTERS["SN74LVC8T245 Level Shifters"]
    end

    Sources: "README.md:75-85, tigard.sch:83-216"
```

Depending on the position of the voltage switch and the physical connection of the `VTGT` pin, Tigard operates in one of three distinct power configurations [README.md:81-85]():

1. **Target-Powered Configuration**:
   - **Switch Setting**: `VTGT` position.
   - **Wiring**: Connect the `VTGT` header pin to the target system's active power rail.
   - **Behavior**: Tigard's level shifters draw their reference voltage (`VREF`) entirely from the target system. No internal LDO regulators supply the target or the shifter VREF.
2. **Tigard-Powered Configuration**:
   - **Switch Setting**: Fixed voltage (`1V8`, `3V3`, or `5V`).
   - **Wiring**: Connect the `VTGT` header pin to the unpowered target system's power input.
   - **Behavior**: Tigard uses its internal LDO regulators to drive `VTGT`, supplying operating power to the target system while simultaneously powering its own level shifters.
3. **Self-Powered Configuration**:
   - **Switch Setting**: Fixed voltage (`1V8`, `3V3`, or `5V`).
   - **Wiring**: Leave the `VTGT` header pin **disconnected** from the target.
   - **Behavior**: Tigard powers its internal level shifters from the selected on-board rail, while the target system operates using its own independent power supply.

Sources: `README.md:48-85`, `tigard.sch:83-216`

---

## 2. Operating Mode Switch

The operating mode switch reconfigures the internal signal routing of the FT2232H MPSSE channels and level shifters to support distinct protocol families without requiring manual jumper rewiring [README.md:55, 86-98]().

```mermaid
graph TD
    subgraph "FT2232H MPSSE Pins [tigard.sch]"
      ADBUS0["ADBUS0 (TCK/SCK)"]
      ADBUS1["ADBUS1 (TDI/COPI)"]
      ADBUS2["ADBUS2 (TDO/CIPO)"]
      ADBUS3["ADBUS3 (TMS/CS)"]
    end

    subgraph "Mode Switch Logic [README.md]"
      MODE["DP4T Mode Switch"]
    end

    subgraph "Protocol Headers [README.md]"
      ADBUS0 --> JTAG_SPI["JTAG / SPI Mode"]
      ADBUS1 --> JTAG_SPI
      ADBUS2 --> JTAG_SPI
      ADBUS3 --> JTAG_SPI

      ADBUS1 & ADBUS2 -->| "Wired Together" | SWD_I2C["SWD / I2C Mode (SWDIO / SDA)"]
    end

    Sources: "README.md:86-98, tigard.sch"
```

### Mode Configurations:
- **JTAG / SPI Mode** [README.md:90-93]():
  - All signals pass straight through through the level shifters.
  - `CORTEX` and `JTAG` headers operate in standard JTAG configuration (`TCK`, `TDI`, `TDO`, `TMS`).
  - `SPI` and `JTAG` headers provide dedicated lines for Serial Peripheral Interface (`COPI`, `CIPO`, `SCK`, `CS`).
- **SWD / I2C Mode** [README.md:94-97]():
  - Data In (`DI`) and Data Out (`DO`) lines are tied together at the switch level to form a single bidirectional data line (`SWDIO` for ARM SWD, or `SDA` for I2C bus communications).
  - `CORTEX` and `JTAG` headers support Serial Wire Debug.
  - `SPI` and `JTAG` headers support I2C bus transactions.

Sources: `README.md:48-58, 86-98`, `tigard.sch`

---

## 3. LED Diagnostics Subsystem

Tigard incorporates discrete indicator LEDs driven by power rails and buffer circuits to provide immediate visual feedback during debugging sessions [README.md:57, 68-70]().

| LED Identifier | Color | Net / Signal Source | Functional Description |
| :--- | :--- | :--- | :--- |
| **PWR** | Blue / Red | `+3V3` / VBUS | Illuminates when the USB-C cable is connected and internal LDOs are active [README.md:68](). |
| **EN** | Green | FT2232H Enable / Buffer | Indicates that the interface buffers are enabled and operational [README.md:68](). |
| **VTGT** | Yellow / Green | `VTGT` Net | Illuminates when a valid target voltage is detected on the `VTGT` pin or generated internally [README.md:70](). |
| **TX / RX** | Amber / Green | UART Channel A | Flashes during serial communication activity on the dedicated UART port. |

Sources: `README.md:48-58, 68-70`, `tigard.sch:229-257`

---

## 4. The R16 Hardware Modification (Hack)

The **R16 hack** is a physical modification documented for specific revisions of the Tigard board to resolve edge cases involving target power back-feeding and reset sequencing.

- **Problem Addressed**: When operating in *Self-Powered* or *Tigard-Powered* modes, residual voltage from target systems or leakage through level shifters can cause unexpected power states on the `VTGT` rail during USB enumeration or target reboot cycles.
- **Implementation**: By modifying or removing resistor `R16` (depending on the board revision), users can isolate the `VTGT` sense line from specific internal power domains, preventing unwanted parasitic power delivery to delicate targets or ensuring proper detection of external target power rails.

Sources: `README.md:1-150`, `tigard.sch`

---

# Page: Hardware Design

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

# Page: Schematic (tigard.sch)

# Schematic (tigard.sch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard.sch](tigard.sch)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of the hardware schematic defined in `tigard.sch`. Tigard is built around an FT2232HQ dual-channel USB high-speed multi-protocol device, flanked by LDO voltage regulators, level shifters, configuration switches, and multi-standard target headers. 

As a parent page, this document outlines the major functional blocks of the schematic and delegates detailed technical breakdowns to its designated child pages:
- For power rails, VBUS filtering, LDOs, and USB-C configuration, see [Power and USB Subsystem](#2.1.1).
- For translation buffers, direction/output enable control, and signal routing, see [Level Shifting and Signal Routing](#2.1.2).

```mermaid
graph TD
    subgraph tigard_sch["tigard.sch"]
        J1[""USB-C Receptacle (J1)""] --> R1R2[""CC Resistors (R1, R2)""]
        R1R2 --> Power[""Power Generation (+5V, +3V3, +1V8)""]
        Power --> LDO1[""AP7365-18 (U1)""]
        Power --> LDO2[""AP7365-33 (U2)""]
        
        FT2232[""FT2232HQ Controller""] --> Shifters[""SN74LVC8T245 Level Shifters""]
    end

    Power -.->|"Detailed in"| Sub211[""2.1.1 Power and USB Subsystem""]
    Shifters -.->|"Detailed in"| Sub212[""2.1.2 Level Shifting and Signal Routing""]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: `tigard.sch:1-257`

---

## High-Level Schematic Architecture

The `tigard.sch` file coordinates power conversion, protocol translation, and physical interconnects. The design can be parsed into distinct electrical domains:

1. **USB-C Input and Power Conditioning**: Manages connection via a Type-C receptacle, configures orientation/power negotiation via pull-down resistors, and steps down VBUS to system rails.
2. **Core USB-to-Serial/MPSSE Controller**: The central FT2232HQ chip providing dual-channel multi-protocol synchronous serial engines (MPSSE), UART, JTAG, SPI, and I2C capabilities.
3. **Voltage Translation and Level Shifting**: Adapts internal 3.3V/1.8V logic levels to variable target voltages (`VTG`) to protect target devices and ensure compatibility with 1.8V, 2.5V, and 3.3V systems.
4. **User Interfaces and Expansion Headers**: Includes mode selection switches, diagnostic LEDs, and standard multi-pin target connectors (JTAG, SWD, SPI, I2C/Qwiic, and Logic Analyzer headers).

Sources: `tigard.sch:1-257`

---

## Subsystem Overviews and Child Page Links

### 1. Power and USB Subsystem
The power subsystem originates from the USB-C port `J1` (`tigard.sch:16-29`). Configuration channel resistors `R1` and `R2` (`tigard.sch:33-59`) set up the Type-C termination. Low Dropout (LDO) regulators `U1` (`tigard.sch:83-95`) and `U2` (`tigard.sch:204-216`) generate the stable `+1V8` and `+3V3` rails required by the FT2232HQ core and auxiliary logic.

For deep technical details regarding VBUS filtering, LDO configurations, and target reference nets (`VTARGET`/`VREF`), see [Power and USB Subsystem](#2.1.1).

Sources: `tigard.sch:16-95`, `tigard.sch:204-216`

### 2. Level Shifting and Signal Routing
To interface safely with various target logic levels, Tigard employs bi-directional and uni-directional voltage translators (such as `SN74LVC8T245` logic). These translators dynamically route signals from the MPSSE channels to target headers based on user-configured mode switches and direction control lines.

For deep technical details regarding level translation buffers, direction (`DIR`) and output enable (`OE`) pin logic, mode-switch signal combining, and header fan-out, see [Level Shifting and Signal Routing](#2.1.2).

Sources: `tigard.sch:1-257`

---

# Page: Power and USB Subsystem

# Power and USB Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard.pretty/Crystal_SMD_3225-4Pin_3.2x2.5mm_RoundRect.kicad_mod](tigard.pretty/Crystal_SMD_3225-4Pin_3.2x2.5mm_RoundRect.kicad_mod)
- [tigard.pretty/SOT-23-6_RoundRect.kicad_mod](tigard.pretty/SOT-23-6_RoundRect.kicad_mod)
- [tigard.sch](tigard.sch)

</details>



## Purpose and Scope
This section covers the electrical implementation and data flow of the Tigard power and USB subsystem as defined in the KiCad schematic and footprint libraries. This includes USB-C VBUS power intake, CC pin termination resistors, low-dropout (LDO) regulators (`AP7365` for `+1V8` and `+3V3` rails), target voltage (`VTARGET`/`VTGT`) distribution nets, indicator LEDs, and auxiliary components such as the master crystal oscillator and EEPROM support configuration.

---

## USB-C Input and Configuration Channel (CC) Resistors
The board interfaces with the host via a USB-C receptacle designated as `J1` (`tigard:USB_C_Receptacle_HRO_TYPE-C-31-M-12`) [tigard.sch:17-29](). 

To properly negotiate power as a downstream sink device attached to a standard upstream source (such as a host PC or USB-C power adapter), the configuration channel pins (`CC1` and `CC2`) are terminated to ground through two `5.1k` precision SMD resistors, `R1` and `R2` (`0402WGJ0512TCE`) [tigard.sch:33-59]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Subsystem Overview"]
        USBSource["USB-C Host Port"] -->|VBUS +5V| Receptacle["USB-C Receptacle J1"]
        USBSource -->|CC1/CC2| CCResistors["5.1k CC Pull-Down Resistors"]
    end

    subgraph CodeEntitySpace["Schematic Entities"]
        Receptacle --> J1["Connector:USB_C_Receptacle_USB2.0 (J1)"]
        CCResistors --> R1["Device:R_Small (R1) [5k1]"]
        CCResistors --> R2["Device:R_Small (R2) [5k1]"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Diagram 1: Natural Language to Code Entity Mapping for USB-C Input and Termination*

Sources: `tigard.sch:17-59()`

---

## AP7365 LDO Voltage Regulation Subsystem
The incoming `+5V` VBUS rail is filtered and stepped down into two primary logic supply rails via ultra-low-dropout linear regulators:

1. **`+1V8` Rail (`U1`)**: Powered by an `AP7365-18` fixed output LDO (`AP7365-18WG-7`, SOT-23-5 package) [tigard.sch:83-95](). This supplies the core low-voltage logic requirements.
2. **`+3V3` Rail (`U2`)**: Powered by an `AP7365-33` fixed output LDO (`AP7365-33WG-7`, SOT-23-5 package) [tigard.sch:204-216](). This supplies IO buffers, the FT2232H device logic, and auxiliary interface components.

A blue status LED `D2` (`LTST-C193TBKT-2A`, `0603` package) is connected across the `+3V3` rail with a current-limiting setup to indicate active power status [tigard.sch:229-241]().

```mermaid
graph TD
    subgraph PowerFlow["Power Regulation Data Flow"]
        VBUS["+5V VBUS Input"] --> LDO1["U1: AP7365-18WG-7"]
        VBUS --> LDO2["U2: AP7365-33WG-7"]
        LDO1 --> Rail1V8["+1V8 Power Rail"]
        LDO2 --> Rail3V3["+3V3 Power Rail"]
        Rail3V3 --> LED["D2: LTST-C193TBKT-2A (Blue LED)"]
    end

    style PowerFlow fill:none,stroke:none
```
*Diagram 2: Power Regulation Data Flow Architecture*

Sources: `tigard.sch:83-95()`, `tigard.sch:204-241()`

---

## Crystal Oscillator and Support Configuration
Clock generation for the FT2232H high-speed USB-to-serial/MPSSE bridge relies on an external crystal oscillator footprint (`Crystal_SMD_3225-4Pin_3.2x2.5mm_RoundRect`) [tigard.pretty/Crystal_SMD_3225-4Pin_3.2x2.5mm_RoundRect.kicad_mod:1-34](). The 4-pin surface mount package provides stable differential frequency input to the main bridge IC's internal oscillator circuit.

Additionally, non-volatile configuration storage (EEPROM) is wired to the FT2232H serial EEPROM interface lines to store vendor IDs (VID), product IDs (PID), custom serial numbers, and device descriptor configurations.

Sources: `tigard.pretty/Crystal_SMD_3225-4Pin_3.2x2.5mm_RoundRect.kicad_mod:1-34()`

---

# Page: Level Shifting and Signal Routing

# Level Shifting and Signal Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard.lib](tigard.lib)
- [tigard.sch](tigard.sch)

</details>



## Purpose and Scope
This section details the level shifting and signal routing architecture of Tigard. It covers the implementation of the `SN74LVC8T245` dual-supply bus transceivers, the management of direction (`DIR`) and output enable (`OE`) control signals, mode-switch signal combining using multi-throw switches (`SW_DP4T` and `SW_DPDT`), and the fan-out distribution to logic analyzer (`LA`) ports and external expansion headers [tigard.lib:56-155]().

---

## 1. SN74LVC8T245 Translator Subsystem
The core voltage translation on Tigard relies on the `SN74LVC8T245` 8-bit dual-supply bus transceiver with configurable voltage translation and tri-state outputs [tigard.lib:56-88](). 

- **Port A (`A1` through `A8`)**: Interfaces with the target voltage domain (`VCCA`), supporting voltages defined by `VTARGET` or `VREF` [tigard.lib:63-86]().
- **Port B (`B1` through `B8`)**: Interfaces with Tigard's internal 3.3V logic domain (`VCCB`) connected to the `FT2232HQ` device [tigard.lib:78-79]().
- **Supply Pins**: `VCCA` (pin 1) receives target reference power, while `VCCB` (pins 23, 24) receives 3.3V internal power [tigard.lib:63, 78-79]().
- **Ground References**: Multiple ground pins (`GND` pins 11, 12, 13) ensure low-inductance return paths for high-speed signal switching [tigard.lib:65-67]().

```mermaid
graph TD
    subgraph "Target Domain"
        TargetPins["A1-A8 Pins"]
        VCCA["VCCA Pin 1"]
    end

    subgraph "Level Shifter Entity"
        Translator["SN74LVC8T245 tigard.lib:56-88"]
    end

    subgraph "Internal Domain"
        InternalPins["B1-B8 Pins"]
        VCCB["VCCB Pins 23,24"]
        Control["DIR & OE Pins 2,22"]
    end

    TargetPins --> Translator
    VCCA --> Translator
    Translator --> InternalPins
    VCCB --> Translator
    Control --> Translator

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Level Shifting Architecture bridging Natural Language descriptions to `tigard.lib` symbol entities.*

Sources: `tigard.lib:56-88`, `tigard.sch`

---

## 2. DIR and OE Control
Signal direction and output states for the `SN74LVC8T245` translators are governed by the `DIR` (Direction, pin 2) and `OE` (Output Enable, pin 22) control lines [tigard.lib:74, 77]().

- **Direction Control (`DIR`)**: Determines whether data flows from A-to-B or B-to-A. A high level on `DIR` routes data from A to B, whereas a low level routes data from B to A.
- **Output Enable (`OE`)**: Active-low control input. When `OE` is driven low, the outputs are enabled. When driven high, both Port A and Port B outputs enter a high-impedance (tri-state) mode, protecting connected hardware during unpowered or reconfiguration states.
- **Control Routing**: These control lines are driven either by fixed configuration ties or through routing logic associated with the MPSSE channels of the `FT2232HQ` and the hardware mode switches.

Sources: `tigard.lib:56-88`, `tigard.sch`

---

## 3. Mode-Switch Signal Combining
To support multiple hardware hacking protocols (such as UART, SPI, I2C, JTAG, and SWD) without reprogramming or swapping cables, Tigard uses physical switches to route and combine signals [tigard.lib:90-155]().

- **DP4T Switch (`SW_DP4T`)**: Configured as `SW` in `tigard.lib:92`, providing multi-pole, 4-throw switching capabilities to select protocol routing paths and voltage references. It uses pins 1 through 10 for selecting signal routes [tigard.lib:115-124]().
- **DPDT Switch (`SW_DPDT`)**: Configured as `SW` in `tigard.lib:130`, providing dual-pole, double-throw switching to toggle operational configurations (e.g., power source selection or mode toggling) across pins 1 through 6 [tigard.lib:148-153]().

```mermaid
graph TD
    subgraph "Switch Components"
        DP4T["SW_DP4T tigard.lib:90-126"]
        DPDT["SW_DPDT tigard.lib:128-155"]
    end

    subgraph "Signal Routing Domain"
        ModeSelect["Protocol Mode Selection"]
        LevelShift["SN74LVC8T245 Translators"]
    end

    DP4T --> ModeSelect
    DPDT --> ModeSelect
    ModeSelect --> LevelShift

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Mode-Switch Signal Combining and Routing Flow.*

Sources: `tigard.lib:90-155`, `tigard.sch`

---

## 4. Logic Analyzer Port and Header Fan-out
After voltage translation and signal routing, signals are fanned out to external connectors and logic analyzer headers.

- **Header Distribution**: Translated signals are distributed across standard pin headers (such as the 9-pin target header and Cortex debug header footprints).
- **Fan-out Integrity**: Trace routing and passive placement (such as small series damping resistors) maintain signal integrity across the fan-out paths to external target boards.
- **Power Rails**: Reference rails such as `VTARGET`, `VREF`, and `VREG` accompany the signal headers to power or sense the target environment [tigard.lib:157-200]().

Sources: `tigard.lib:56-200`, `tigard.sch`

---

# Page: PCB Layout (tigard.kicad_pcb)

# PCB Layout (tigard.kicad_pcb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard.kicad_pcb](tigard.kicad_pcb)
- [tigard.pro](tigard.pro)

</details>



This document provides a technical specification of the Tigard printed circuit board layout, implemented in KiCad (`tigard.kicad_pcb`) and parameterized via project settings (`tigard.pro`). It details the 4-layer stackup architecture, netlist organization, footprint placement rules, differential pair routing constraints, and board outline geometry.

---

## 1. 4-Layer Board Stackup & Project Settings

The board is designed as a standard 1.6mm thick 4-layer printed circuit board [tigard.kicad_pcb:4] configured within the KiCad project environment [tigard.pro:19]. The layer stackup dedicates inner planes to power distribution and ground returns to maintain signal integrity across high-speed USB and MPSSE interfaces.

The layer stackup is structured as follows:
*   **Layer 0 (`F.Cu`)**: Front copper layer for component signal routing [tigard.kicad_pcb:22, tigard.pro:67].
*   **Layer 1 (`GND`)**: Internal continuous plane 1 allocated for ground reference [tigard.kicad_pcb:23, tigard.pro:71].
*   **Layer 2 (`PWR`)**: Internal continuous plane 2 allocated for power rails (`+5V`, `+3V3`, `+1V8`) [tigard.kicad_pcb:24, tigard.pro:75].
*   **Layer 3 (`B.Cu`)**: Back copper layer for secondary signal routing [tigard.kicad_pcb:25, tigard.pro:191].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TopSignal["Top Copper Signal Layer"]
        GroundPlane["Internal Ground Plane"]
        PowerPlane["Internal Power Rails Plane"]
        BottomSignal["Bottom Copper Signal Layer"]
    end

    subgraph "CodeEntitySpace"
        FCu["(layer 0 F.Cu signal)"]
        GNDLayer["(layer 1 GND power)"]
        PWRLayer["(layer 2 PWR power)"]
        BCu["(layer 31 B.Cu signal)"]
    end

    TopSignal --> FCu
    GroundPlane --> GNDLayer
    PowerPlane --> PWRLayer
    BottomSignal --> BCu
```
*Sources: [tigard.kicad_pcb:21-25](), [tigard.pro:67-80]()*

---

## 2. Netlist & Connectivity Overview

The layout defines 86 unique nets (`net 0` through `net 85`) connecting 92 modules (`modules 92`) via 971 track segments (`tracks 971`) [tigard.kicad_pcb:6-9]. 

Key net groups include:
*   **Power Rails**: `GND`, `+5V`, `+3V3`, `+1V8`, `/VPHY`, `/VPLL`, `VREF`, `VTARGET`, `VREG`, `/VBUS` [tigard.kicad_pcb:109-114, 181-193].
*   **USB Differential Signals**: `/USB_DP` and `/USB_DN` [tigard.kicad_pcb:128, 130].
*   **FT2232H MPSSE Bus Lines**: `/AD0` through `/AD6` and `/BD0` through `/BD7` [tigard.kicad_pcb:141-156, 165-168, 177, 191-192].
*   **UART & Control Signals**: `/UART_TX`, `/~UART_RTS`, `/~UART_CTS`, `/~UART_DTR`, `/~UART_DSR`, `/~UART_DCD` [tigard.kicad_pcb:133-138].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PowerSubsystem["Power & LDO Rails"]
        USBMPSSE["USB & FT2232H MPSSE Bus"]
        UARTControl["UART & Level Shifter Control"]
    end

    subgraph "CodeEntitySpace"
        NetsPower["(net GND), (net +5V), (net +3V3), (net +1V8), (net VTARGET)"]
        NetsUSB["(net /USB_DP), (net /USB_DN), (net /AD0), (net /BD0)"]
        NetsUART["(net /UART_TX), (net /~UART_RTS), (net /~ENABLE)"]
    end

    PowerSubsystem --> NetsPower
    USBMPSSE --> NetsUSB
    UARTControl --> NetsUART
```
*Sources: [tigard.kicad_pcb:108-194]*

---

## 3. Footprint Placement & Routing Strategy

The layout enforces strict geometrical and electrical rules defined in the setup block [tigard.kicad_pcb:46-106] and project settings [tigard.pro:25-66]:
*   **Trace Widths**: Default trace width is set to `0.15mm`, with user-selectable trace widths of `0.2mm`, `0.205232mm`, `0.25mm`, and `0.5mm` for power distribution [tigard.kicad_pcb:47-51, tigard.pro:31-35].
*   **Clearances**: Minimum trace clearance is `0.15mm`, and zone clearance is `0.25mm` [tigard.kicad_pcb:52-53].
*   **Vias**: Standard via size is `0.5mm` diameter with a `0.25mm` drill size (`via_size 0.5`, `via_drill 0.25`) [tigard.kicad_pcb:56-57]. Microvias are explicitly prohibited (`uvias_allowed no`) [tigard.kicad_pcb:63].

*Sources: [tigard.kicad_pcb:46-65](), [tigard.pro:25-42]()*

---

## 4. Differential Pairs & Netclasses

Differential pair routing is configured under the `Default` netclass and dedicated parameters for high-speed USB transmission lines [tigard.kicad_pcb:195-203]:
*   **Differential Pair Width**: `0.205232mm` (`dPairWidth1`) [tigard.pro:40].
*   **Differential Pair Gap**: `0.2032mm` (`dPairGap1`) [tigard.pro:41].
*   **Associated Nets**: The differential pair parameters apply specifically to `/USB_DP` and `/USB_DN` to maintain controlled impedance routing from the USB-C receptacle to the FT2232HQ transceiver.

*Sources: [tigard.kicad_pcb:195-203](), [tigard.pro:40-44, 234-244]()*

---

## 5. Zones, Board Outline & Edge.Cuts

The physical board profile and milling boundaries are defined on the `Edge.Cuts` layer (layer 44) [tigard.kicad_pcb:38]. 
*   **Edge Cuts Line Width**: `0.05mm` (`edge_width 0.05`) [tigard.kicad_pcb:66].
*   **Zone Clearances**: Copper pours and thermal relief zones maintain a mandatory `0.25mm` clearance from non-associated nets to prevent bridging during fabrication [tigard.kicad_pcb:53].
*   **Auxiliary Origin**: Set to `76mm, 76mm` (`aux_axis_origin 76 76`) to align placement grids [tigard.kicad_pcb:76].

*Sources: [tigard.kicad_pcb:38, 53, 66, 76](), [tigard.pro:55, 219]()*

---

# Page: Symbol Libraries (tigard.lib, tigard-cache.lib, tigard.dcm)

# Symbol Libraries (tigard.lib, tigard-cache.lib, tigard.dcm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard-cache.lib](tigard-cache.lib)
- [tigard.dcm](tigard.dcm)
- [tigard.lib](tigard.lib)

</details>



## Purpose and Scope
This section covers the schematic symbol architecture of the Tigard project, focusing on custom component definitions (`tigard.lib`), component documentation and metadata mapping (`tigard.dcm`), and project-local symbol caches (`tigard-cache.lib`). These files define the electrical characteristics, pin assignments, vendor part numbers, and graphical representations used across the hardware schematic.

Sources: `tigard.lib:1-203`, `tigard.dcm:1-39`, `tigard-cache.lib:1-234`

---

## Custom Schematic Symbols (`tigard.lib`)

The `tigard.lib` file defines specialized non-standard components required for the Tigard interface, including low-dropout regulators, level shifters, multi-throw switches, power flags, and branding logos. Each symbol entry specifies its graphical bounding box, pin definitions, and metadata fields (`P/N`, `LCSC`).

### Key Component Definitions
- **AP7365-18 / AP7365-33**: Fixed 6V 1.8V/3.3V 600mA Low Dropout Regulators housed in SOT-23-5 packages (`tigard.lib:4-40`). These definitions include supplier metadata fields such as part numbers `AP7365-18WG-7` / `AP7365-33WG-7` (`tigard.lib:11,30`) and LCSC component codes `C460402` / `C150742` (`tigard.lib:12,31`).
- **SN74LVC8T245**: 8-bit dual-supply bus transceiver with configurable voltage translation (`tigard.lib:54-88`). It maps `VCCA` (`tigard.lib:63`) and `VCCB` (`tigard.lib:78-79`), direction control `DIR` (`tigard.lib:74`), output enable `OE` (`tigard.lib:77`), and bidirectional signal pairs (`A1`-`A8`, `B1`-`B8`).
- **SW_DP4T / SW_DPDT**: Dual-pole four-throw and dual-pole double-throw switch symbols (`tigard.lib:90-155`) used for protocol mode selection and voltage configuration.
- **Power Flags (`VREF`, `VREG`, `VTARGET`)**: Global power net symbols (`tigard.lib:157-200`) establishing voltage rails across schematic sheets.
- **Logo_SH**: Securing Hardware branding symbol (`tigard.lib:42-52`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LDO18[""1.8V LDO Regulator""]
        LDO33[""3.3V LDO Regulator""]
        LevelXlat[""8-bit Level Translator""]
        ModeSw[""DP4T Mode Switch""]
        PwrFlags[""Power Flags (VTARGET/VREF)""]
    end

    subgraph "CodeEntitySpace"
        Sym1[""AP7365-18 (tigard.lib:4)""]
        Sym2[""AP7365-33 (tigard.lib:23)""]
        Sym3[""SN74LVC8T245 (tigard.lib:54)""]
        Sym4[""SW_DP4T (tigard.lib:90)""]
        Sym5[""VTARGET/VREF/VREG (tigard.lib:157)""]
    end

    LDO18 --> Sym1
    LDO33 --> Sym2
    LevelXlat --> Sym3
    ModeSw --> Sym4
    PwrFlags --> Sym5
```
*Figure 1: Mapping natural language hardware functions to `tigard.lib` code entities.*

Sources: `tigard.lib:1-203`

---

## Component Documentation and Metadata (`tigard.dcm`)

The `tigard.dcm` file acts as the companion documentation library for `tigard.lib`. It stores human-readable descriptions (`D`), search keywords (`K`), and reference links (`F`) for each custom component.

### Documentation Mapping Structure
Each entry correlates directly with a definition symbol in `tigard.lib`:
- `AP7365-18`: Associates description `"Fixed 6V 1.8V 600mA SOT25 Low Dropout Regulators(LDO) RoHS"` (`tigard.dcm:3-5`).
- `AP7365-33`: Associates description `"Fixed 6V 3.3V 600mA SOT25 Low Dropout Regulators(LDO) RoHS"` (`tigard.dcm:7-9`).
- `SW_DP4T` & `SW_DPDT`: Define search tags (`K`) like `"switch dual-pole four-throw dp4t ON-ON-ON-ON"` (`tigard.dcm:11-21`).
- Power symbols (`VREF`, `VREG`, `VTARGET`): Define power-flag designations (`tigard.dcm:23-36`).

Sources: `tigard.dcm:1-39`

---

## Cached Symbols (`tigard-cache.lib`)

The `tigard-cache.lib` file is a self-contained cache of all standard library symbols instantiated within the Tigard schematic. This ensures the project remains reproducible even if host system KiCad libraries change or are missing.

### Key Cached Components
- **Generic Connectors**: Includes single-row and double-row pin headers such as `Connector_Generic_Conn_01x09` (`tigard-cache.lib:4-35`), `Connector_Generic_Conn_02x04_Odd_Even` (`tigard-cache.lib:37-66`), `Connector_Generic_Conn_02x05_Odd_Even` (`tigard-cache.lib:68-101`), and `Connector_Generic_Conn_02x07_Odd_Even` (`tigard-cache.lib:103-144`).
- **USB-C Receptacle**: Defines `Connector_USB_C_Receptacle_USB2.0` (`tigard-cache.lib:189-234`), specifying power pins (`VBUS` at `tigard-cache.lib:229`), grounds (`GND` at `tigard-cache.lib:227`), configuration channels (`CC1` at `tigard-cache.lib:230`), and differential data pairs (`D+`, `D-` at `tigard-cache.lib:231-232`).
- **Test Points**: Defines `Connector_TestPoint` (`tigard-cache.lib:172-187`) for board probing points.

```mermaid
graph TD
    subgraph "SchematicInstantiation"
        Sch[""tigard.sch""]
    end

    subgraph "SymbolResolutionEngine"
        Resolver[""EESchema Symbol Resolution""]
    end

    subgraph "CodeEntitySpace"
        CustomLib[""tigard.lib""]
        CacheLib[""tigard-cache.lib""]
    end

    Sch --> Resolver
    Resolver -->|"Custom Parts (LDO, Shifter, Switches)"| CustomLib
    Resolver -->|"Standard Parts (Connectors, USB-C, TestPoints)"| CacheLib
```
*Figure 2: Schematic symbol resolution architecture routing references between `tigard.lib` and `tigard-cache.lib`.*

Sources: `tigard-cache.lib:1-234`, `tigard.lib:1-203`

---

# Page: Footprint and 3D Model Libraries

# Footprint and 3D Model Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard-render.png](tigard-render.png)
- [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl](tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl)
- [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod](tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod)
- [tigard.pretty/Tigard_Logo.kicad_mod](tigard.pretty/Tigard_Logo.kicad_mod)

</details>



## Purpose and Scope

This page provides a high-level overview of the physical footprint libraries (`tigard.pretty`) and 3D model libraries (`tigard.3dshapes`) used in the Tigard hardware repository. It outlines the standardization conventions for component naming, layer utilization (`F.Cu`, `F.SilkS`, `F.CrtYd`), courtyard definitions, and 3D model associations. 

As a parent page, it summarizes the core libraries and links to detailed child pages covering specific connector, IC, and branding assets.

Sources: [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99](), [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-31]()

---

## Library Organization and Conventions

The Tigard project maintains its physical layout footprints within the `tigard.pretty` directory and corresponding mechanical 3D assets in `tigard.3dshapes`. Footprints adhere to KiCad standards combined with custom project requirements, utilizing explicit courtyard boundaries (`F.CrtYd`) for collision checking and user layers (`Eco1.User`) for specialized alignment markers.

```mermaid
graph TD
  Root["tigard (Repo Root)"] --> Pretty["tigard.pretty (Footprints)"]
  Root --> Shapes["tigard.3dshapes (Models)"]
  
  Pretty --> ModConnectors["PinHeader & USB-C .kicad_mod"]
  Pretty --> ModICs["VQFN, SOT-23 & Switches .kicad_mod"]
  Pretty --> ModLogos["Tigard_Logo & OSHW .kicad_mod"]

  Shapes --> WrlConnectors["PinHeader_1x09_orange.wrl"]
  Shapes --> WrlStep["Connector_USB_C_ST_ZX62-B-5PA STEP/WRL"]

  subgraph "Code Entity Space"
    ModConnectors
    ModICs
    ModLogos
    WrlConnectors
    WrlStep
  end
```
Sources: [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99](), [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-31](), [tigard.pretty/Tigard_Logo.kicad_mod:1-45]()

---

## Connector and Header Footprints

The interface headers and USB receptacles responsible for target communication and power delivery are defined in `tigard.pretty` and linked to their respective STEP/VRML 3D shapes. This includes surface-mount pin headers (such as 1x08, 1x09, 2x04, 2x05, and 2x07 SMD configurations) and the USB-C receptacle footprint.

For details, see [Connector and Header Footprints](#3.1).

```mermaid
graph TD
  NaturalPinHeader["Target & Logic Analyzer Headers"] --> FileMod1["PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod"]
  FileMod1 --> ModelRef["${KISYS3DMOD}/Connector_PinHeader_1.27mm.3dshapes/..."]

  Sources["Sources"] --> FileMod1
  Sources --> ModelRef
```
Sources: [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99]()

---

## IC, Passive and Switch Footprints

Active components, power regulation passives, and configuration switches utilize specialized footprints. This encompasses the FT2232HQ VQFN-RHL-24 package with thermal vias, AP7365 LDOs in SOT-23 variants, resistor arrays, and multi-position switches like the ALPS DP4T and CuK DPDT mode/voltage selectors.

For details, see [IC, Passive and Switch Footprints](#3.2).

Sources: [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99]()

---

## Branding, Silkscreen and 3D Assets

Custom aesthetic and regulatory markings are embedded as copper and silkscreen footprints in the repository. These include the `Tigard_Logo`, the Securing Hardware emblem, OSHW compliance symbols, colored 3D models (such as `PinHeader_1x09_P2.54mm_Vertical_orange.wrl`), and board render outputs.

For details, see [Branding, Silkscreen and 3D Assets](#3.3).

```mermaid
graph TD
  LogoAsset["Tigard Logo Asset"] --> ModLogo["Tigard_Logo.kicad_mod"]
  ColorModel["Orange Pin Header Model"] --> WrlLogo["PinHeader_1x09_P2.54mm_Vertical_orange.wrl"]

  subgraph "Code Entity Space"
    ModLogo
    WrlLogo
  end
```
Sources: [tigard.pretty/Tigard_Logo.kicad_mod:1-45](), [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-31]()

---

# Page: Connector and Header Footprints

# Connector and Header Footprints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard.3dshapes/HRO_TYPE-C-31-M-12.step](tigard.3dshapes/HRO_TYPE-C-31-M-12.step)
- [tigard.pretty/PinHeader_1x08_P2.54mm_Vertical.kicad_mod](tigard.pretty/PinHeader_1x08_P2.54mm_Vertical.kicad_mod)
- [tigard.pretty/PinHeader_1x09_P2.54mm_Vertical.kicad_mod](tigard.pretty/PinHeader_1x09_P2.54mm_Vertical.kicad_mod)
- [tigard.pretty/PinHeader_2x04_P2.54mm_Vertical.kicad_mod](tigard.pretty/PinHeader_2x04_P2.54mm_Vertical.kicad_mod)
- [tigard.pretty/PinHeader_2x05_P1.27mm_Vertical_SMD.kicad_mod](tigard.pretty/PinHeader_2x05_P1.27mm_Vertical_SMD.kicad_mod)
- [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod](tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod)
- [tigard.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod](tigard.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod)

</details>



## Purpose and Scope

This page provides full technical documentation for the connector and pin header footprints used in the Tigard hardware design [tigard.pretty]() library. These footprints define the physical mounting pads, silkscreen markings, courtyard boundaries, and 3D model associations for the board's external interfaces. This includes through-hole and surface-mount pin headers (1x08, 1x09, 2x04, 2x05 SMD, and 2x07 SMD) as well as the primary USB-C power and communication receptacle along with its mechanical STEP/WRL 3D models.

Sources: [tigard.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod:1-67](), [tigard.pretty/PinHeader_1x08_P2.54mm_Vertical.kicad_mod:1-54]()

---

## USB-C Receptacle Footprint and 3D Model

The USB Type-C receptacle on Tigard uses a 12-pin hybrid mounting footprint designated for the HRO TYPE-C-31-M-12 component [tigard.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod:1-2](). The footprint includes surface-mount signal and power pins along with mechanical through-hole and SMD shield/ground anchors.

```mermaid
graph TD
    USB_Footprint["USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod"] --> Pads["SMD & Thru-Hole Pads"]
    USB_Footprint --> Models["3D Models"]
    Pads --> Signal["A1/B1, A4/B9, A5(CC1), A6/A7(D+/D-), A8(SBU1), A12/B12"]
    Pads --> Shield["S1 Thru-hole & SMD Shield Pads"]
    Models --> StepModel["tigard.3dshapes/HRO_TYPE-C-31-M-12.step"]
    Models --> WrlModel["KISYS3DMOD/Connector_USB.3dshapes/USB_C_Receptacle_HRO_TYPE-C-31-M-12.wrl"]

    style USB_Footprint fill:#fff,stroke:#333,stroke-width:2px
    style Pads fill:#fff,stroke:#333,stroke-width:1px
    style Models fill:#fff,stroke:#333,stroke-width:1px
```

### Key Technical Characteristics
* **Pad Grid & Pitch**: Uses high-density SMD pin assignments with a staggered layout for differential pairs (`A6`, `A7`, `B6`, `B7`) and power pins (`A1`, `B1`, `A12`, `B12`) [tigard.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod:33-48]().
* **Mechanical Anchors**: Combines `thru_hole` oval pads (`S1`) with non-plated through holes (`np_thru_hole`) for structural retention against insertion forces [tigard.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod:27-32]().
* **3D Step Model integration**: Directly loads `${KIPRJMOD}/tigard.3dshapes/HRO_TYPE-C-31-M-12.step` with specific coordinate offsets and scaling parameters [tigard.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod:62-66]().

| Element Type | Identifier / Name | Dimensions / Drill Size | Layers |
| :--- | :--- | :--- | :--- |
| Differential Pins | `A6`, `A7`, `B6`, `B7` | 0.3 x 1.45 mm | `F.Cu F.Paste F.Mask` |
| Power / GND Pins | `A1`, `B1`, `A12`, `B12` | 0.6 x 1.45 mm | `F.Cu F.Paste F.Mask` |
| Shield Anchor | `S1` (Thru-hole) | 1.0 x 1.6 mm (0.6 x 1.2 drill) | `*.Cu *.Mask` |
| Mechanical Alignment | `np_thru_hole` | 0.65 mm circle (0.65 drill) | `*.Cu *.Mask` |

Sources: [tigard.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod:1-67](), [tigard.3dshapes/HRO_TYPE-C-31-M-12.step:1-66]()

---

## Through-Hole Pin Headers (1x08, 1x09, 2x04)

Tigard utilizes standard 2.54mm pitch through-hole pin headers for primary target breakout ports, logic analyzer connections, and power jumpers.

```mermaid
graph LR
    H1["PinHeader_1x08_P2.54mm_Vertical"] --> P1["8 THT Pads (1.7mm size, 1mm drill)"]
    H2["PinHeader_1x09_P2.54mm_Vertical"] --> P2["9 THT Pads (1.7mm size, 1mm drill)"]
    H3["PinHeader_2x04_P2.54mm_Vertical"] --> P3["8 THT Dual-Row Pads (2.54mm pitch)"]

    style H1 fill:#fff,stroke:#333,stroke-width:1px
    style H2 fill:#fff,stroke:#333,stroke-width:1px
    style H3 fill:#fff,stroke:#333,stroke-width:1px
```

### Footprint Implementations
* **1x08 Vertical Header (`PinHeader_1x08_P2.54mm_Vertical`)**: Features 8 inline through-hole pads with a rectangular roundrect pin-1 design for polarity orientation [tigard.pretty/PinHeader_1x08_P2.54mm_Vertical.kicad_mod:41-48]().
* **1x09 Vertical Header (`PinHeader_1x09_P2.54mm_Vertical`)**: Extends the single-row layout to 9 pins, maintaining 2.54mm pitch spacing and `${KISYS3DMOD}` WRL bindings [tigard.pretty/PinHeader_1x09_P2.54mm_Vertical.kicad_mod:41-54]().
* **2x04 Vertical Header (`PinHeader_2x04_P2.54mm_Vertical`)**: Provides a 2x4 dual-row configuration used for target interface buses, utilizing oval and roundrect pads across a 2.54mm grid [tigard.pretty/PinHeader_2x04_P2.54mm_Vertical.kicad_mod:45-52]().

Sources: [tigard.pretty/PinHeader_1x08_P2.54mm_Vertical.kicad_mod:1-54](), [tigard.pretty/PinHeader_1x09_P2.54mm_Vertical.kicad_mod:1-55](), [tigard.pretty/PinHeader_2x04_P2.54mm_Vertical.kicad_mod:1-58]()

---

## Surface-Mount Pin Headers (2x05 and 2x07 SMD)

For compact internal interfaces and target programming headers (such as ARM Cortex debug connectors), Tigard relies on 1.27mm pitch surface-mount pin headers.

### Detailed Specifications
* **2x05 SMD Header (`PinHeader_2x05_P1.27mm_Vertical_SMD`)**: A 10-pin dual row surface-mount footprint with 1.27mm pitch. Pads are defined as `smd roundrect` with dimensions of 2.4 x 0.74 mm to accommodate robust heel and toe fillets [tigard.pretty/PinHeader_2x05_P1.27mm_Vertical_SMD.kicad_mod:64-73]().
* **2x07 SMD Header (`PinHeader_2x07_P1.27mm_Vertical_SMD`)**: A 14-pin dual row surface-mount footprint with identical 1.27mm pitch dimensions, providing extended signal fan-out for multi-protocol debugging [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:80-93]().

```mermaid
graph TD
    SMD5["PinHeader_2x05_P1.27mm_Vertical_SMD"] --> Pads5["10 SMD Pads (2.4 x 0.74mm)"]
    SMD7["PinHeader_2x07_P1.27mm_Vertical_SMD"] --> Pads7["14 SMD Pads (2.4 x 0.74mm)"]
    Pads5 --> Model5["Connector_PinHeader_1.27mm.3dshapes/PinHeader_2x05_P1.27mm_Vertical_SMD.wrl"]
    Pads7 --> Model7["Connector_PinHeader_1.27mm.3dshapes/PinHeader_2x07_P1.27mm_Vertical_SMD.wrl"]

    style SMD5 fill:#fff,stroke:#333,stroke-width:1px
    style SMD7 fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [tigard.pretty/PinHeader_2x05_P1.27mm_Vertical_SMD.kicad_mod:1-79](), [tigard.pretty/PinHeader_2x07_P1.27mm_Vertical_SMD.kicad_mod:1-99]()

---

# Page: IC, Passive and Switch Footprints

# IC, Passive and Switch Footprints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard.3dshapes/SSSS224100.step](tigard.3dshapes/SSSS224100.step)
- [tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod](tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod)
- [tigard.pretty/SOT-23-5_RoundRect.kicad_mod](tigard.pretty/SOT-23-5_RoundRect.kicad_mod)
- [tigard.pretty/SOT-23-6_RoundRect.kicad_mod](tigard.pretty/SOT-23-6_RoundRect.kicad_mod)
- [tigard.pretty/SOT-23_RoundRect.kicad_mod](tigard.pretty/SOT-23_RoundRect.kicad_mod)
- [tigard.pretty/SW_ALPS_SSSS224100_DP4T.kicad_mod](tigard.pretty/SW_ALPS_SSSS224100_DP4T.kicad_mod)
- [tigard.pretty/SW_CuK_JS202011CQN_DPDT_Straight.kicad_mod](tigard.pretty/SW_CuK_JS202011CQN_DPDT_Straight.kicad_mod)
- [tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod](tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod)

</details>



This page details the implementation and structural properties of integrated circuit (IC) packages, passive component networks, and electromechanical switch footprints defined within the Tigard project's KiCad library (`tigard.pretty`) and their associated 3D models (`tigard.3dshapes`). These custom and modified footprints ensure precise thermal dissipation, clearance adherence, and mechanical alignment for core components such as the FT2232HQ USB-to-serial/MPSSE bridge, AP7365 voltage regulators, SN74LVC8T245 level shifters, and interface configuration switches.

---

## 1. FT2232HQ VQFN-24 Footprint and Thermal Vias

The primary active IC footprint in Tigard is `Texas_VQFN-RHL-24_ThermalVias.kicad_mod` [tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod:1-77](), which implements a 24-pin Very Thin Quad Flat No-Lead (VQFN) package with an enhanced thermal pad layout. 

### Implementation Details
* **Peripheral Pads**: Pads 1 through 24 use surface-mount roundrect definitions with dimensions tailored for precise solder joint fillet formation on `F.Cu`, `F.Paste`, and `F.Mask` layers [tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod:33-60]().
* **Thermal Pad & Vias**: Pad 25 represents the center thermal pad, incorporating an array of 8 internal `thru_hole` circle pads (drill diameter `0.2` mm) [tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod:25-32]() to conduct heat to inner and bottom copper layers.
* **Paste Mask Optimization**: The central thermal pad uses segmented paste apertures (`pad "" smd roundrect`) [tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod:61-67]() to prevent solder bridging and component float during reflow.
* **Custom Zone Connection**: Pad 25 utilizes a custom polygon primitive definition (`gr_poly`) to control thermal relief and copper connection clearance precisely [tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod:68-76]().

```mermaid
graph TD
    VQFN[ "Texas_VQFN-RHL-24_ThermalVias" ] --> P1[ "Pads 1-24: Peripheral Signals" ]
    VQFN --> Pad25[ "Pad 25: Central Thermal Pad" ]
    Pad25 --> Vias[ "8x Thru-Hole Vias (0.2mm drill)" ]
    Pad25 --> Paste[ "Segmented Solder Paste Apertures" ]
    Pad25 --> Poly[ "Custom Polygon Zone Connect" ]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    sub5 -.->|"(Informed by)"| C1["tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod:1-78"]
```
*Sources: [tigard.pretty/Texas_VQFN-RHL-24_ThermalVias.kicad_mod:1-77]()*

---

## 2. Transistor and Voltage Regulator SOT-23 Variants

Power management subsystems and discrete logic configurations utilize standard Small Outline Transistor (SOT-23) packages with rounded rectangle pad geometries (`_RoundRect`) to improve paste release and mechanical reliability.

### SOT-23 Footprint Specifications
* **Standard SOT-23**: Defined in `SOT-23_RoundRect.kicad_mod` [tigard.pretty/SOT-23_RoundRect.kicad_mod:1-35]() with 3 pads [tigard.pretty/SOT-23_RoundRect.kicad_mod:27-29]() used for single transistors or small diodes.
* **SOT-23-5**: Defined in `SOT-23-5_RoundRect.kicad_mod` [tigard.pretty/SOT-23-5_RoundRect.kicad_mod:1-35]() featuring 5 pads [tigard.pretty/SOT-23-5_RoundRect.kicad_mod:25-29](), primarily used for AP7365 LDO voltage regulators.
* **SOT-23-6**: Defined in `SOT-23-6_RoundRect.kicad_mod` [tigard.pretty/SOT-23-6_RoundRect.kicad_mod:1-36]() featuring 6 pads [tigard.pretty/SOT-23-6_RoundRect.kicad_mod:25-30](), utilized for multi-pin analog switches or dual-gate components.

| Footprint File | Pin Count | Typical Application | 3D Model Source |
| :--- | :--- | :--- | :--- |
| `SOT-23_RoundRect.kicad_mod` [tigard.pretty/SOT-23_RoundRect.kicad_mod:1-35]() | 3 | Discrete Transistors / Diodes | `${KISYS3DMOD}/Package_TO_SOT_SMD.3dshapes/SOT-23.wrl` [tigard.pretty/SOT-23_RoundRect.kicad_mod:30-34]() |
| `SOT-23-5_RoundRect.kicad_mod` [tigard.pretty/SOT-23-5_RoundRect.kicad_mod:1-35]() | 5 | AP7365 LDO Regulators | `${KISYS3DMOD}/Package_TO_SOT_SMD.3dshapes/SOT-23-5.wrl` [tigard.pretty/SOT-23-5_RoundRect.kicad_mod:30-34]() |
| `SOT-23-6_RoundRect.kicad_mod` [tigard.pretty/SOT-23-6_RoundRect.kicad_mod:1-36]() | 6 | Logic Gates / Comparators | `${KISYS3DMOD}/Package_TO_SOT_SMD.3dshapes/SOT-23-6.wrl` [tigard.pretty/SOT-23-6_RoundRect.kicad_mod:31-35]() |

```mermaid
graph TD
    SOT[ "SOT-23 Family Library" ] --> S3[ "SOT-23_RoundRect: 3 Pins" ]
    SOT --> S5[ "SOT-23-5_RoundRect: 5 Pins (LDOs)" ]
    SOT --> S6[ "SOT-23-6_RoundRect: 6 Pins (Logic/Analog)" ]

    sub6["Sources"]
    style sub6 fill:none,stroke:none
    sub6 -.->|"(Informed by)"| C2["tigard.pretty/SOT-23_RoundRect.kicad_mod:1-35"]
    sub6 -.->|"(Informed by)"| C3["tigard.pretty/SOT-23-5_RoundRect.kicad_mod:1-35"]
    sub6 -.->|"(Informed by)"| C4["tigard.pretty/SOT-23-6_RoundRect.kicad_mod:1-36"]
```
*Sources: [tigard.pretty/SOT-23_RoundRect.kicad_mod:1-35](), [tigard.pretty/SOT-23-5_RoundRect.kicad_mod:1-35](), [tigard.pretty/SOT-23-6_RoundRect.kicad_mod:1-36]()*

---

## 3. Passive Component Arrays

Passive networks, such as pull-up and series termination resistor arrays, use specialized high-density footprints.

### Convex Resistor Array Footprint
The file `R_Array_Convex_4x0402_RoundRect.kicad_mod` [tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod:1-37]() implements a chip resistor network based on the ROHM MNR04 specification [tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod:2]().
* **Pad Layout**: Features 8 individual surface-mount pads (numbered 1 through 8) with roundrect geometry across two parallel rows [tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod:24-31]().
* **Courtyard & Fab Layers**: Incorporates explicit courtyard boundaries (`F.CrtYd`) [tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod:11-14]() and fabrication outlines (`F.Fab`) [tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod:17-20]() to prevent placement collisions.
* **3D Mapping**: Links to the standard KiCad VRML model `R_Array_Convex_4x0402.wrl` [tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod:32-36]().

```mermaid
graph TD
    RA[ "R_Array_Convex_4x0402_RoundRect" ] --> Pads[ "8x SMD Roundrect Pads (ROHM MNR04)" ]
    RA --> Crt[ "Courtyard F.CrtYd (1x1.25mm)" ]
    RA --> Model[ "VRML Asset: R_Array_Convex_4x0402.wrl" ]

    sub7["Sources"]
    style sub7 fill:none,stroke:none
    sub7 -.->|"(Informed by)"| C5["tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod:1-37"]
```
*Sources: [tigard.pretty/R_Array_Convex_4x0402_RoundRect.kicad_mod:1-37]()*

---

## 4. Switch Footprints and 3D Models

Tigard utilizes configuration switches for operating mode and voltage selection. These require precise through-hole footprints coupled with 3D STEP/VRML representations.

### ALPS DP4T Slide Switch (`SW_ALPS_SSSS224100_DP4T`)
* **Footprint Structure**: Defines a 10-pin through-hole switch (Pads 1-5 on the bottom row, Pads 6-10 on the top row) with `0.9` mm drill holes and `1.4` mm pad diameters [tigard.pretty/SW_ALPS_SSSS224100_DP4T.kicad_mod:42-51]().
* **3D STEP Integration**: Embeds the local repository STEP model `SSSS224100.step` [tigard.pretty/SW_ALPS_SSSS224100_DP4T.kicad_mod:52-56]() located in `${KIPRJMOD}/tigard.3dshapes/` [tigard.3dshapes/SSSS224100.step:1-157]().

### CuK DPDT Slide Switch (`SW_CuK_JS202011CQN_DPDT_Straight`)
* **Footprint Structure**: Defines a 6-pin through-hole right-angle/straight sub-miniature slide switch (Pads 1-3 and 4-6) [tigard.pretty/SW_CuK_JS202011CQN_DPDT_Straight.kicad_mod:30-35]().
* **3D VRML Integration**: References `${KISYS3DMOD}/Button_Switch_THT.3dshapes/SW_CuK_JS202011CQN_DPDT_Straight.wrl` [tigard.pretty/SW_CuK_JS202011CQN_DPDT_Straight.kicad_mod:36-40]().

```mermaid
graph TD
    SW[ "Switch Footprints" ] --> ALPS[ "SW_ALPS_SSSS224100_DP4T" ]
    ALPS --> ALPS_Pins[ "10 Thru-Hole Pads (0.9mm drill)" ]
    ALPS --> ALPS_Step[ "STEP Model: tigard.3dshapes/SSSS224100.step" ]

    SW --> CUK[ "SW_CuK_JS202011CQN_DPDT_Straight" ]
    CUK --> CUK_Pins[ "6 Thru-Hole Pads (0.9mm drill)" ]
    CUK --> CUK_Wrl[ "VRML Model: SW_CuK_JS202011CQN_DPDT_Straight.wrl" ]

    sub8["Sources"]
    style sub8 fill:none,stroke:none
    sub8 -.->|"(Informed by)"| C6["tigard.pretty/SW_ALPS_SSSS224100_DP4T.kicad_mod:1-57"]
    sub8 -.->|"(Informed by)"| C7["tigard.pretty/SW_CuK_JS202011CQN_DPDT_Straight.kicad_mod:1-41"]
    sub8 -.->|"(Informed by)"| C8["tigard.3dshapes/SSSS224100.step:1-157"]
```
*Sources: [tigard.pretty/SW_ALPS_SSSS224100_DP4T.kicad_mod:1-57](), [tigard.pretty/SW_CuK_JS202011CQN_DPDT_Straight.kicad_mod:1-41](), [tigard.3dshapes/SSSS224100.step:1-157]()*

---

# Page: Branding, Silkscreen and 3D Assets

# Branding, Silkscreen and 3D Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tigard-render.png](tigard-render.png)
- [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl](tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl)
- [tigard.pretty/OSHW-Symbol_4.4x4mm_SilkScreen.kicad_mod](tigard.pretty/OSHW-Symbol_4.4x4mm_SilkScreen.kicad_mod)
- [tigard.pretty/Securing_Hardware_Logo.kicad_mod](tigard.pretty/Securing_Hardware_Logo.kicad_mod)
- [tigard.pretty/Tigard_Logo.kicad_mod](tigard.pretty/Tigard_Logo.kicad_mod)

</details>



## Purpose and Scope
This section details the visual branding, silkscreen identifiers, regulatory symbols, and specialized 3D assets used in the Tigard hardware design. These components ensure brand consistency, open-source hardware compliance, and realistic 3D visualization within KiCad.

---

## 3.3.1 Logos and Silkscreen Footprints
The Tigard PCB features custom copper and silkscreen footprints for project branding, partner identification, and open-source hardware compliance. These are stored as modular KiCad footprint files within the footprint library.

The primary branding elements include:
* **Tigard Logo**: Defined in `tigard.pretty/Tigard_Logo.kicad_mod` [tigard.pretty/Tigard_Logo.kicad_mod:1-45]() on the front copper (`F.Cu`) [tigard.pretty/Tigard_Logo.kicad_mod:1]() and silkscreen layers [tigard.pretty/Tigard_Logo.kicad_mod:3](), utilizing complex polygon coordinate arrays (`fp_poly`) [tigard.pretty/Tigard_Logo.kicad_mod:9-45]() to render the custom typography and graphic.
* **Securing Hardware Logo**: Defined in `tigard.pretty/Securing_Hardware_Logo.kicad_mod` [tigard.pretty/Securing_Hardware_Logo.kicad_mod:1-57]() utilizing precise curve (`fp_curve`) [tigard.pretty/Securing_Hardware_Logo.kicad_mod:8-57]() and line primitives (`fp_line`) [tigard.pretty/Securing_Hardware_Logo.kicad_mod:22]() on user drawing layers (`Dwgs.User`) [tigard.pretty/Securing_Hardware_Logo.kicad_mod:8]() and copper layers [tigard.pretty/Securing_Hardware_Logo.kicad_mod:1]().
* **OSHW Symbol**: The Open Source Hardware certification mark is instantiated via `tigard.pretty/OSHW-Symbol_4.4x4mm_SilkScreen.kicad_mod` [tigard.pretty/OSHW-Symbol_4.4x4mm_SilkScreen.kicad_mod:1-47](), marked as a virtual component attribute (`attr virtual`) [tigard.pretty/OSHW-Symbol_4.4x4mm_SilkScreen.kicad_mod:4]() with polygon point arrays rendering the infinite loop gear icon on the silkscreen layer [tigard.pretty/OSHW-Symbol_4.4x4mm_SilkScreen.kicad_mod:11-47]().

```mermaid
title "Asset-to-Code Entity Mapping"
graph TD
    A["TigardProjectBranding"] -->|References| B["tigard.pretty/Tigard_Logo.kicad_mod"]
    A -->|References| C["tigard.pretty/Securing_Hardware_Logo.kicad_mod"]
    A -->|References| D["tigard.pretty/OSHW-Symbol_4.4x4mm_SilkScreen.kicad_mod"]
    B --> E["F.Cu & F.SilkS Poly Arrays"]
    C --> F["Dwgs.User Curves & F.Cu Lines"]
    D --> G["Virtual Component SilkScreen Polygons"]
```
Sources: [tigard.pretty/Tigard_Logo.kicad_mod:1-45](), [tigard.pretty/Securing_Hardware_Logo.kicad_mod:1-57](), [tigard.pretty/OSHW-Symbol_4.4x4mm_SilkScreen.kicad_mod:1-47]()

---

## 3.3.2 Colored 3D Models
To match the physical design aesthetic of Tigard, standard connector footprints are paired with custom-colored 3D VRML models. 

The custom orange vertical pin header model is stored in `tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl` [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-68](). It implements the VRML V2.0 standard [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1]() exported via KiCad StepUp [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:2](). 

Key properties of the VRML material definitions include:
* **IC-BODY-EPOXY-04 Material Node**: Defines the custom orange plastic housing color using a normalized RGB `diffuseColor` vector of `0.976 0.407 0.082` [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:20-22]().
* **PIN-02 Material Node**: Defines the metallic pin contact appearance with a brass/gold finish (`diffuseColor` `0.859 0.738 0.496`) [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:33-35]().
* **IndexedFaceSet Geometries**: Complex 3D triangular mesh coordinates defining the terminal pins and housing geometry [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:43-68]().

```mermaid
title "3D Model Rendering Data Flow"
graph TD
    H["PinHeaderFootprint"] -->|Links| I["tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl"]
    I --> J["Appearance Node: IC-BODY-EPOXY-04"]
    I --> K["Appearance Node: PIN-02"]
    J --> L["DiffuseColor RGB: 0.976 0.407 0.082"]
    K --> M["DiffuseColor RGB: 0.859 0.738 0.496"]
    L & M --> N["KiCad 3D Viewer Raytracer"]
```
Sources: [tigard.3dshapes/PinHeader_1x09_P2.54mm_Vertical_orange.wrl:1-68]()

---

## 3.3.3 Board Render Asset
The repository includes pre-rendered visual documentation of the assembled hardware. The file `tigard-render.png` [tigard-render.png:1-31]() contains the high-resolution PNG image output capturing the final PCB layout, populated components, orange headers, and silk screen graphics. This asset is utilized across documentation pages and repository readmes to provide an immediate visual reference of the hardware.

Sources: [tigard-render.png:1-31]()

---

# Page: Using Tigard with Software Tools

# Using Tigard with Software Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of host-side workflows across the various protocols supported by Tigard. Tigard acts as a bridge between host-side software tools and target hardware by leveraging the FT2232H multi-protocol capabilities [README.md:6], directional level shifters [README.md:53], and configurable mode/voltage switches [README.md:54-55]. 

For detailed step-by-step instructions, hookup guides, and specific tool configurations, refer to the child pages linked below.

Sources: `README.md:6`, `README.md:53-55`

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Terminal Emulator"] --> B["UART Serial Port"]
        C["Flash Dump Tool"] --> D["SPI Flash Memory"]
        E["JTAG Debugger"] --> F["Target SoC / FPGA"]
    end

    subgraph "Code Entity Space"
        B --> G["/dev/ttyUSB0 (README.md:109)"]
        D --> H["flashrom ft2232_spi (README.md:133)"]
        D --> I["pyftdi SerialFlashManager (README.md:145)"]
        F --> J["OpenOCD / UrJTAG (README.md:40)"]
        F --> K["iceprog iCE40 (README.md:43)"]
        F --> L["avrdude AVR (README.md:44)"]
    end
```
*Figure 1: Mapping natural language hardware hacking workflows to host-side software tools and code/device entities.*

Sources: `README.md:40-44`, `README.md:109`, `README.md:133`, `README.md:145`

## UART, SPI and I2C Workflows

Tigard's dual-port architecture dedicates its first FT2232H channel to asynchronous serial communication via the UART header, while the second channel handles synchronous protocols [README.md:52]. Host-side interaction with UART is achieved using standard serial utilities like `screen` or `minicom` connecting to the primary USB-serial device node [README.md:39, 109]. For SPI and I2C, the mode selection switch must be set accordingly (`SPI/JTAG` or `SWD/I2C`) to route the MPSSE signals through the level shifters [README.md:55, 88]. SPI flash memory chips can be accessed using `flashrom` or Python-based `pyftdi` scripts, while I2C peripherals utilize corresponding FTDI abstraction libraries [README.md:41-42, 132-151].

For detailed pinouts, header configurations, and command-line examples, see [UART, SPI and I2C Workflows](#4.1).

Sources: `README.md:39-42`, `README.md:52-55`, `README.md:88-97`, `README.md:132-151`

```mermaid
graph TD
    subgraph "Protocol Selection"
        M[ModeSwitch] -->|SPI_JTAG| N[SPIHeader]
        M -->|SWD_I2C| O[I2CHeader]
    end

    subgraph "Host Software Tools"
        N --> P[flashrom_ft2232_spi]
        N --> Q[pyftdi_SerialFlashManager]
        O --> R[pyftdi_I2cController]
    end
```
*Figure 2: Protocol routing governed by the mode switch and associated host software tools.*

Sources: `README.md:88-97`, `README.md:132-151`

## JTAG, SWD and FPGA/AVR Workflows

For advanced debugging, boundary scan, and device programming, Tigard interfaces directly with standard debugging frameworks [README.md:40]. JTAG and SWD connections are established using either the dedicated JTAG header or the Cortex 10-pin header [README.md:23-25], with level-shifted voltage references configured via the on-board voltage switch [README.md:54, 77]. Host-side debugging and boundary scan operations are driven by OpenOCD and UrJTAG [README.md:40]. Additionally, specialized target programming workflows are supported, such as configuring iCE40 FPGAs via `iceprog` and programming AVR microcontrollers using `avrdude` [README.md:43-44].

For OpenOCD configuration snippets, Black Magic Probe integration, and FPGA/AVR programming commands, see [JTAG, SWD and FPGA/AVR Workflows](#4.2).

Sources: `README.md:23-27`, `README.md:40-44`, `README.md:54`, `README.md:77`

---

# Page: UART, SPI and I2C Workflows

# UART, SPI and I2C Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the operational workflows for UART, SPI, and I2C protocols using Tigard. It covers physical hookup configurations, switch settings (voltage selection and protocol mode), and host-side software toolchains (such as `screen`, `minicom`, `flashrom`, and `pyftdi`). 

Sources: `README.md:1-156`

---

## 1. Hardware Configuration and Hookup

Before establishing protocol communication, proper hardware configuration of Tigard is required via its on-board switches:

* **Voltage Switch**: Selects the reference voltage for the level shifters (`1V8`, `3V3`, `5V`) or enables target-supplied tracking (`VTGT`) [README.md:75-79]().
  * *Target-Powered*: Switch set to `VTGT`; target supplies level shifter voltage [README.md:81-82]().
  * *Tigard-Powered*: Switch set to a fixed voltage; Tigard supplies power to an unpowered target via `VTGT` [README.md:83]().
  * *Self-Powered*: Switch set to a fixed voltage; `VTGT` wire left disconnected [README.md:84]().
* **Mode Switch**: Controls I/O signal routing [README.md:88]().
  * *SPI/JTAG Mode*: Signals pass straight through; headers configured for standard SPI and JTAG [README.md:90-93]().
  * *SWD/I2C Mode*: `DO` and `DI` pins are tied together to form `SWDIO` or `SDA`; headers configured for I2C and SWD [README.md:94-97]().

Sources: `README.md:61-98`

---

## 2. UART Workflow

Tigard dedicates its first FT2232H channel to UART communications [README.md:52, 109]().

### Connection and Execution
1. Connect `Ground`, `TX`, and `RX` pins from the Tigard UART header to the target system [README.md:103]().
2. If the target provides power, connect `VTGT` and set the voltage selector to `VTGT` [README.md:104](). Otherwise, leave `VTGT` disconnected and select the target voltage manually [README.md:105]().
3. Upon connection, two serial devices enumerate on the host. The first device corresponds to Channel A (UART) [README.md:109]().
4. Launch a terminal emulator such as `screen` or `minicom`:
   ```bash
   screen /dev/ttyUSB0 115200
   ```
   [README.md:111-113]()

### Diagram: UART Toolchain Mapping

```mermaid
graph TD
    Target["Target UART Device"] -->|"TX/RX/GND"| LevelShifter["Tigard Level Shifters"]
    LevelShifter -->|"Channel A"| FTDI["FT2232H USB-Serial Engine"]
    FTDI -->|"Kernel Driver"| DevNode["/dev/ttyUSB0"]
    DevNode -->|"Terminal Process"| ScreenCmd["screen /dev/ttyUSB0 115200"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `README.md:52-57, 100-114`

---

## 3. SPI Workflow

SPI communication utilizes the MPSSE engine of the FT2232H chip via host libraries or flashing utilities [README.md:41, 136]().

### Connection and Precautions
* Set the mode selection switch to **SPI/JTAG** [README.md:121]().
* Align pin 1 of the clip/socket with pin 1 of the Tigard SPI/I2C header (structured to match standard 8-pin SPI flash packages) [README.md:118-122]().
* For in-circuit programming, ensure competing target logic is disabled, and select `VTGT` if the target is powered [README.md:124-125]().

### Host Software Tools

#### Flashrom
`flashrom` provides direct dump and write capabilities for SPI flash chips using the `ft2232_spi` driver [README.md:131-134]():
```bash
flashrom -p ft2232_spi:type=2232H,port=B,divisor=4
```
[README.md:133]()

#### Pyftdi & SerialFlashManager
For programmatic access, `pyftdi` offers an MPSSE wrapper that integrates with `spiflash.serialflash.SerialFlashManager` [README.md:138-146]():

```python
from pyftdi.ftdi import Ftdi
Ftdi.show_devices()
from os import environ
ftdi_url = environ.get('FTDI_DEVICE', 'ftdi://ftdi:2232:1:23f/2')
from spiflash.serialflash import SerialFlashManager
flash = SerialFlashManager.get_flash_device(ftdi_url)
print("Flash device: %s @ SPI freq %0.1f MHz" % (flash, flash.spi_frequency/1E6))
f = open("data.bin", "wb")
f.write(flash.read(0, len(flash)))
f.close()
```
[README.md:140-150]()

### Diagram: SPI Flash Access Data Flow

```mermaid
graph TD
    PythonScript["Python Script"] -->|"Calls API"| SerialFlashMgr["SerialFlashManager.get_flash_device"]
    SerialFlashMgr -->|"Opens URL"| PyFtdiFtdi["pyftdi.ftdi.Ftdi"]
    PyFtdiFtdi -->|"MPSSE Protocol"| USBInterface["FT2232H Channel B Port"]
    USBInterface -->|"Level Shifters"| SPIHeader["Tigard SPI Header"]
    SPIHeader -->|"COPI/CIPO/SCK/CS"| TargetFlash["Target SPI Flash Chip"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `README.md:41, 115-151`

---

## 4. I2C Workflow

I2C communication routes through the shared I2C, SPI, or JTAG headers depending on switch configurations [README.md:152]().

### Connection and Configuration
* Set the mode selection switch to **SWD/I2C** mode [README.md:94-97](). This configures internal routing to combine data lines into an open-drain-compatible `SDA` line.
* Hook up `SCL`, `SDA`, and `GND` to the target device.
* Use `pyftdi` along with I2C manager classes to query or interact with target peripherals (such as EEPROMs).

Sources: `README.md:42, 94-97, 152`

---

# Page: JTAG, SWD and FPGA/AVR Workflows

# JTAG, SWD and FPGA/AVR Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers host-side software workflows for debugging, boundary scan, and programming targets using Tigard's MPSSE-capable Channel B interface. It details command-line invocations and configurations for OpenOCD, Black Magic Probe (BMP) interfaces, UrJTAG, `iceprog`, and `avrdude`.

Sources: `README.md:35-45`, `README.md:52-56`

## JTAG Debugging with OpenOCD

OpenOCD interfaces with target processors, microcontrollers, and FPGAs through Tigard's Channel B using the FTDI MPSSE engine [README.md:40-40]. To use JTAG mode, set the mode switch to `JTAG/SPI` and ensure appropriate voltage settings [README.md:66-67].

Common OpenOCD invocation using the built-in FTDI interface configuration for the FT2232H device:
```bash
openocd -f interface/ftdi/tigard.cfg -f target/your_target.cfg
```

Alternatively, using generic FTDI parameters matching the device identifiers:
```bash
openocd -f interface/ftdi/ft2232h.cfg -c "transport select jtag"
```

Sources: `README.md:23-23`, `README.md:40-40`, `README.md:90-93`

## JTAG Boundary Scan with UrJTAG

UrJTAG supports hardware boundary scan testing and device chain detection via Tigard's JTAG and Cortex headers [README.md:24-24].

Invocation and cable selection inside the `jtag` interactive shell:
```bash
jtag
jtag> cable ftdi vendor=0x0403 product=0x6010 channel=1
jtag> detect
jtag> part
jtag> print
```

Sources: `README.md:24-24`, `README.md:40-40`, `README.md:90-93`

## SWD (Serial Wire Debug) Workflows

Serial Wire Debug (SWD) utilizes the `SWD/I2C` mode switch setting, which internally bridges Data Out (DO) and Data In (DI) lines to form the bidirectional `SWDIO` signal alongside `SWCLK` [README.md:94-96].

OpenOCD invocation for SWD transport mode on Cortex headers:
```bash
openocd -f interface/ftdi/tigard.cfg -c "transport select swd" -f target/stm32f1x.cfg
```

Sources: `README.md:25-25`, `README.md:94-97`

## FPGA Programming for iCE40

Tigard interfaces with Lattice iCE40 FPGAs via SPI/JTAG header pins mapped to SPI mode (`CRESET_B`, `CDONE`, `SPI_SCK`, `SPI_SS`, `SPI_MOSI`, `SPI_MISO`) [README.md:26-26].

Programming an iCE40 bitstream using `iceprog`:
```bash
iceprog -d i:0x0403:0x6010:2 bitstream.bin
```
Where `-d` specifies the FTDI device URL targeting channel B (index 2 or port B).

Sources: `README.md:26-26`, `README.md:43-43`

## AVR ISP Programming

AVR microcontrollers can be programmed via SPI in ISP mode using `avrdude` with the `ft2232h` programmer driver [README.md:27-27].

Invocation example:
```bash
avrdude -c ft2232h -p atmega328p -P usb
```

Sources: `README.md:27-27`, `README.md:44-44`

## Protocol Workflow Routing Diagram

```mermaid
graph TD
    OpenOCD["OpenOCD"] -->|"-f interface/ftdi/tigard.cfg"| FT2232HChannelB["FT2232HChannelB"]
    UrJTAG["UrJTAG"] -->|"cable ftdi channel=1"| FT2232HChannelB
    Iceprog["iceprog"] -->|"-d i:0x0403:0x6010:2"| FT2232HChannelB
    Avrdude["avrdude"] -->|"-c ft2232h -P usb"| FT2232HChannelB
    FT2232HChannelB --> LevelShifters["LevelShifters"]
    LevelShifters --> TargetHardware["TargetHardware"]

    subgraph HostSoftware
        OpenOCD
        UrJTAG
        Iceprog
        Avrdude
    end

    subgraph TigardInterface
        FT2232HChannelB
        LevelShifters
    end
```
Sources: `README.md:40-44`, `README.md:52-53`

## Mode Switch State Machine and Signal Routing

```mermaid
graph TD
    ModeSwitchState["ModeSwitchState"] -->|"JTAG/SPI"| StateJTAG["JTAG_SPI_Mode"]
    ModeSwitchState -->|"SWD/I2C"| StateSWD["SWD_I2C_Mode"]

    StateJTAG -->|"DO_DI_Separate"| PinsJTAG["JTAG_Cortex_Headers"]
    StateSWD -->|"DO_DI_Bridged"| PinsSWD["SWDIO_SDA_Lines"]

    PinsJTAG --> OpenOCDJtag["openocd_jtag_transport"]
    PinsSWD --> OpenOCDSwd["openocd_swd_transport"]
    PinsSWD --> PyFtdiI2C["SerialEepromManager_I2C"]

    subgraph HardwareRouting
        ModeSwitchState
        StateJTAG
        StateSWD
        PinsJTAG
        PinsSWD
    end

    subgraph SoftwareWorkflows
        OpenOCDJtag
        OpenOCDSwd
        PyFtdiI2C
    end
```
Sources: `README.md:55-55`, `README.md:90-98`

---

# Page: Glossary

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
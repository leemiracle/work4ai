<!-- source: DeepWiki mcp.deepwiki.com · repo tigard-tools/tigard · extra page Level Shifting and Signal Routing · fetched 2026-11-16 -->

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


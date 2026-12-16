<!-- source: DeepWiki mcp.deepwiki.com · repo tigard-tools/tigard · extra page Power and USB Subsystem · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 2 Hardware Architecture · fetched 2026-11-16 -->

# Hardware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hardware/boards/glasgow/fp-lib-table](hardware/boards/glasgow/fp-lib-table)
- [hardware/boards/glasgow/glasgow-cache.lib](hardware/boards/glasgow/glasgow-cache.lib)
- [hardware/boards/glasgow/glasgow.kicad_pcb](hardware/boards/glasgow/glasgow.kicad_pcb)
- [hardware/boards/glasgow/revA/mouser_bom.txt](hardware/boards/glasgow/revA/mouser_bom.txt)
- [hardware/boards/glasgow/revA/schematics.pdf](hardware/boards/glasgow/revA/schematics.pdf)
- [hardware/footprints/Glasgow.pretty/DFN-6-1EP_2x2mm_P0.65mm_EP1x1.6mm_ThermalVias.kicad_mod](hardware/footprints/Glasgow.pretty/DFN-6-1EP_2x2mm_P0.65mm_EP1x1.6mm_ThermalVias.kicad_mod)
- [hardware/footprints/Glasgow.pretty/SOT-23.kicad_mod](hardware/footprints/Glasgow.pretty/SOT-23.kicad_mod)
- [hardware/symbols/Glasgow.dcm](hardware/symbols/Glasgow.dcm)
- [hardware/symbols/Glasgow.lib](hardware/symbols/Glasgow.lib)

</details>



This document describes the Glasgow Interface Explorer's physical hardware design, including the printed circuit board (PCB) layout, component selection, power management, and I/O voltage configuration systems. The hardware provides the foundation for the firmware and gateware layers described in [Firmware Layer](#3) and [Gateware Architecture](#5).

For information about the software interface to the hardware, see [Hardware Assembly and Communication](#4.3).

## Board Overview

The Glasgow Interface Explorer uses a 4-layer PCB design designated as **revision C3**. The board implements a three-chip architecture centered around a USB microcontroller (FX2), an FPGA (iCE40), and dual independent I/O banks with configurable voltage levels from 1.8V to 5V.

**Key Board Specifications:**
- **PCB Layers:** 4 layers (F.Cu, In1.Cu [power], In2.Cu [power], B.Cu)
- **Board Thickness:** 1.6mm
- **Stackup:** FR4 core and prepreg dielectric (εr = 4.5)
- **Dimensions:** Approximately 72mm × 48mm (based on component placement)

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:1-142]()

## Main Controller ICs

The hardware architecture revolves around three primary integrated circuits that form the core functionality:

```mermaid
graph TB
    subgraph "USB Interface - U1"
        FX2["CY7C68013A-56LTXC<br/>FX2LP USB Controller<br/>8051 @ 48MHz<br/>16KB RAM"]
    end
    
    subgraph "Reconfigurable Logic - U30"
        FPGA["ICE40HX8K-BG121<br/>Lattice FPGA<br/>7680 LUTs<br/>128KB BRAM"]
    end
    
    subgraph "I/O Bank Control"
        IOA["PCA6408APW (U5)<br/>Port A Expander<br/>8-bit I2C GPIO"]
        IOB["PCA6408APW (U19)<br/>Port B Expander<br/>8-bit I2C GPIO"]
    end
    
    subgraph "Configuration Storage"
        EEPROM_FX2["CAT24C256 (U2)<br/>32KB I2C EEPROM<br/>FX2 Configuration"]
        EEPROM_FPGA["CAT24M01 (U3)<br/>128KB I2C EEPROM<br/>FPGA Bitstream"]
    end
    
    PC[/"USB Host PC"/] -->|"USB 2.0"| FX2
    FX2 <-->|"16-bit Parallel Bus<br/>FLAGA/B/C/D, RD, WR, OE"| FPGA
    FX2 <-->|"I2C (SDA, SCL)"| IOA
    FX2 <-->|"I2C (SDA, SCL)"| IOB
    FX2 <-->|"I2C (SDA, SCL)"| EEPROM_FX2
    FX2 <-->|"I2C (SDA, SCL)"| EEPROM_FPGA
    FX2 -->|"FPGA_RESET"| FPGA
    FPGA -->|"FPGA_DONE"| FX2
    
    IOA -->|"8 GPIO Signals"| PortA["Port A Connector (J2)"]
    IOB -->|"8 GPIO Signals"| PortB["Port B Connector (J3)"]
```

**Sources:** [hardware/boards/glasgow/glasgow-cache.lib:1-30](), [hardware/boards/glasgow/glasgow.kicad_pcb:143-400]()

### FX2 USB Microcontroller (U1)

The Cypress CY7C68013A-56LTXC serves as the USB interface and system controller:
- **Part Number:** CY7C68013A-56LTXC (56-pin SSOP)
- **Processor:** 8051 core running at 48MHz
- **USB:** USB 2.0 High Speed (480 Mbps)
- **Interface:** 16-bit parallel slave FIFO interface to FPGA
- **I2C Master:** Controls all peripherals via shared I2C bus
- **Clock Source:** 24MHz crystal (Y1) with internal PLL

**Sources:** [hardware/boards/glasgow/glasgow-cache.lib:727]()

### iCE40 FPGA (U30)

The Lattice ICE40HX8K-BG121 provides reconfigurable digital logic:
- **Part Number:** ICE40HX8K-BG121 (121-ball BGA, 9.0 × 9.0mm)
- **Logic Resources:** 7,680 LUTs, 960 flip-flops
- **Block RAM:** 128 Kbits (16KB)
- **PLLs:** 2 × PLL blocks (GNDPLL0/1, VCCPLL0/1)
- **I/O Banks:** 4 banks (IOT, IOR, IOB, IOL) with independent VCCIO
- **Configuration:** SPI slave mode or I2C slave mode

**Sources:** [hardware/boards/glasgow/glasgow-cache.lib:609-746](), [hardware/boards/glasgow/glasgow.kicad_pcb:233-241]()

### I/O Port Expanders (U5, U19)

Two PCA6408APW I2C GPIO expanders control the I/O bank direction and enables:
- **Part Number:** PCA6408APW (16-pin TSSOP)
- **Function:** 8-bit bidirectional I/O ports with I2C interface
- **Address:** Configurable via ADDR pin
- **Features:** Interrupt output (~INT), reset input (~RESET)
- **U5:** Port A control signals (QA0-QA7, DA0-DA7)
- **U19:** Port B control signals (QB0-QB7, DB0-DB7)

**Sources:** [hardware/boards/glasgow/glasgow-cache.lib:748-777](), [hardware/symbols/Glasgow.dcm:15-19]()

## Power Architecture

The Glasgow board implements a multi-rail power distribution system with independent regulation for each subsystem:

```mermaid
graph TB
    subgraph "Power Input"
        VBUS["+5V from USB<br/>(VBUS)"]
    end
    
    subgraph "Primary Regulators"
        LDO_3V3["TLV755P (U14)<br/>3.3V @ 500mA<br/>Main Logic"]
        LDO_1V2["TLV755P (U31)<br/>1.2V @ 500mA<br/>FPGA Core"]
    end
    
    subgraph "Powered Rails"
        V3V3["+3V3<br/>FX2, I2C Peripherals<br/>FPGA I/O Banks"]
        V1V2["+1V2<br/>FPGA VCC Core"]
        VCCPLL0["VCCPLL0<br/>FPGA PLL0"]
        VCCPLL1["VCCPLL1<br/>FPGA PLL1"]
    end
    
    subgraph "I/O Bank Power"
        DAC_A["DAC081C (U10)<br/>Port A Voltage<br/>1.8V - 5V"]
        DAC_B["DAC081C (U13)<br/>Port B Voltage<br/>1.8V - 5V"]
        VIOA["VIOA<br/>Port A I/O Level"]
        VIOB["VIOB<br/>Port B I/O Level"]
    end
    
    subgraph "Monitoring"
        ADC_A["INA233 (U12)<br/>Port A Monitor<br/>Voltage/Current"]
        ADC_B["INA233 (U21)<br/>Port B Monitor<br/>Voltage/Current"]
    end
    
    VBUS --> LDO_3V3
    VBUS --> LDO_1V2
    VBUS --> DAC_A
    VBUS --> DAC_B
    
    LDO_3V3 --> V3V3
    LDO_1V2 --> V1V2
    
    V3V3 --> VCCPLL0
    V3V3 --> VCCPLL1
    
    DAC_A -->|"Analog Output"| VIOA
    DAC_B -->|"Analog Output"| VIOB
    
    VIOA --> ADC_A
    VIOB --> ADC_B
    
    ADC_A -->|"I2C Alerts"| FX2_I2C["FX2 I2C Bus<br/>~ALERT Pin"]
    ADC_B -->|"I2C Alerts"| FX2_I2C
```

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:145-232](), [hardware/boards/glasgow/revA/mouser_bom.txt:1-35]()

### Primary Power Rails

| Rail | Regulator | Part Number | Output Current | Consumers |
|------|-----------|-------------|----------------|-----------|
| +3V3 | U14 | TLV75533PDRVR | 500mA | FX2 (U1), I2C devices, FPGA I/O banks |
| +1V2 | U31 | TLV75512PDRVR | 500mA | FPGA core (U30 VCC) |
| VCCPLL0/1 | - | Ferrite bead filtered | - | FPGA PLL blocks |

**Sources:** [hardware/symbols/Glasgow.lib:338-358](), [hardware/boards/glasgow/glasgow.kicad_pcb:231-232]()

### I/O Bank Voltage Control

Each I/O bank (Port A and Port B) has independent programmable voltage control:

- **DACs:** DAC081C081CIMK (U10, U13) - 8-bit I2C DACs in SOT-23-6 package
- **Output Range:** Configurable from ~1.8V to 5.0V
- **Control:** I2C interface from FX2 with 256 steps resolution
- **Address:** Configurable via ADR0 pin for dual-DAC operation

The DAC output voltage is calculated as:
```
VOUT = (Code / 256) × VREF
```
where VREF is typically the supply voltage.

**Sources:** [hardware/boards/glasgow/glasgow-cache.lib:30-50](), [hardware/boards/glasgow/revA/mouser_bom.txt:31]()

### Power Monitoring

Two INA233 power monitors provide real-time voltage and current measurement:

- **Part Number:** INA233 (U12, U21) - Digital Power Monitor in VSSOP-10
- **Measurements:** Bus voltage, shunt voltage (current), power
- **Interface:** I2C with SMBus Alert capability
- **Alert Output:** ~ALERT pin signals over-current or over-voltage conditions to FX2
- **Shunt Resistor:** High-side current sense configuration

**Features:**
- 12-bit ADC resolution
- Programmable alert thresholds
- Automatic averaging and filtering
- Addresses: Configurable via A0/A1 pins

**Sources:** [hardware/boards/glasgow/glasgow-cache.lib:4-28](), [hardware/boards/glasgow/glasgow.kicad_pcb:170-171]()

## I/O Bank Architecture

The Glasgow hardware provides two independent 8-bit I/O banks (Port A and Port B) with sophisticated level shifting and protection:

```mermaid
graph LR
    subgraph "Port A I/O Bank"
        FPGA_A["FPGA U30<br/>Bank IOL/IOT<br/>8 GPIO Pins"]
        PCA_A["PCA6408A (U5)<br/>Direction Control<br/>QA0-QA7"]
        BUF_A["Level Shifter<br/>Buffer Array<br/>VIOA Powered"]
        TVS_A["SP3012-06UTG (D21)<br/>ESD Protection<br/>6 Channels"]
        CONN_A["J2: Port A<br/>20-pin Connector<br/>8 GPIO + GND"]
    end
    
    subgraph "Port B I/O Bank"
        FPGA_B["FPGA U30<br/>Bank IOR/IOB<br/>8 GPIO Pins"]
        PCA_B["PCA6408A (U19)<br/>Direction Control<br/>QB0-QB7"]
        BUF_B["Level Shifter<br/>Buffer Array<br/>VIOB Powered"]
        TVS_B["SP3012-06UTG (D23)<br/>ESD Protection<br/>6 Channels"]
        CONN_B["J3: Port B<br/>20-pin Connector<br/>8 GPIO + GND"]
    end
    
    FPGA_A -->|"Z0-Z7 Signals"| BUF_A
    PCA_A -->|"Direction Ctrl"| BUF_A
    BUF_A -->|"Y0-Y7 Buffered"| TVS_A
    TVS_A --> CONN_A
    
    FPGA_B -->|"Z0-Z7 Signals"| BUF_B
    PCA_B -->|"Direction Ctrl"| BUF_B
    BUF_B -->|"Y0-Y7 Buffered"| TVS_B
    TVS_B --> CONN_B
    
    DAC_A_OUT["DAC U10<br/>VDAC Output"] -.->|"Voltage Ref"| BUF_A
    DAC_B_OUT["DAC U13<br/>VDAC Output"] -.->|"Voltage Ref"| BUF_B
```

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:57-88](), [hardware/boards/glasgow/glasgow.kicad_pcb:207-367]()

### I/O Buffer Signal Flow

Each I/O bank implements the following signal chain:

1. **FPGA Signals:** Z0-Z12 (differential pairs on FPGA side)
2. **Buffer Control:** PCA6408A GPIO expander controls direction and output enable
3. **Level Translation:** Voltage-referenced buffers translate between FPGA I/O voltage (typically 3.3V) and target voltage (VIOA or VIOB)
4. **Protection:** SP3012-06UTG TVS diode arrays clamp ESD transients
5. **External Pins:** P0-P7 presented on 20-pin connector

**Signal Naming Convention:**
- **Z pins:** FPGA-side signals (internal, 3.3V levels)
- **Y pins:** Buffer output signals (internal, VIOA/VIOB levels)
- **P pins:** External connector pins (user-accessible)
- **Q/D pins:** PCA6408A control signals

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:57-88](), [hardware/boards/glasgow/glasgow.kicad_pcb:207-230]()

### Port Pinout

Both Port A (J2) and Port B (J3) use identical 20-pin 0.1" (2.54mm) pitch connectors:

| Pin | Port A | Port B | Description |
|-----|--------|--------|-------------|
| 1 | P0 | P0 | GPIO Bit 0 |
| 2 | GND | GND | Ground |
| 3 | P1 | P1 | GPIO Bit 1 |
| 4 | GND | GND | Ground |
| 5 | P2 | P2 | GPIO Bit 2 |
| 6 | GND | GND | Ground |
| 7 | P3 | P3 | GPIO Bit 3 |
| 8 | GND | GND | Ground |
| 9 | P4 | P4 | GPIO Bit 4 |
| 10 | GND | GND | Ground |
| 11 | P5 | P5 | GPIO Bit 5 |
| 12 | GND | GND | Ground |
| 13 | P6 | P6 | GPIO Bit 6 |
| 14 | GND | GND | Ground |
| 15 | P7 | P7 | GPIO Bit 7 |
| 16 | GND | GND | Ground |
| 17-18 | VIOA | VIOB | I/O voltage reference (output) |
| 19-20 | NC | NC | Not connected |

**Connector Part Number:** Sullins GRPB102VWVN-RC (or equivalent 2×10 0.1" header)

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:206-373]()

## ESD Protection and Signal Integrity

### TVS Diode Arrays

Two Littelfuse SP3012-06UTG TVS diode arrays provide comprehensive ESD protection:

- **Part Number:** SP3012-06UTG (D21, D23)
- **Package:** UDFN-14 (3.5 × 1.35mm, 0.5mm pitch)
- **Channels:** 6 differential I/O pairs
- **Standoff Voltage:** Up to 5V
- **Clamping Voltage:** Low capacitance for high-speed signals
- **Protection Level:** IEC 61000-4-2 (ESD), IEC 61000-4-4 (EFT)

Each array protects 6 of the 8 GPIO pins per port. The protection scheme:
- Pin-to-ground clamping via steering diodes
- Bidirectional protection (can withstand positive or negative ESD strikes)
- Low capacitance (~0.5pF) to preserve signal integrity at high frequencies

**Sources:** [hardware/boards/glasgow/glasgow-cache.lib:779-891](), [hardware/symbols/Glasgow.dcm:21-25]()

### Signal Routing Considerations

The PCB layout implements several signal integrity features:

- **Differential Pairs:** FPGA I/O signals routed as Z0_P/Z0_N pairs where applicable
- **Ground Planes:** Internal layers In1.Cu and In2.Cu serve as power/ground planes
- **Decoupling:** Multiple 100nF capacitors (C0402) placed near each IC
- **Controlled Impedance:** USB differential pairs (USB_P, USB_N) routed with controlled 90Ω differential impedance

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:14-35](), [hardware/boards/glasgow/glasgow.kicad_pcb:114-370]()

## USB Interface

### USB Type-C Connector

The board uses a USB Type-C receptacle (J1) for host connection:

- **Connector:** USB Type-C receptacle, USB 2.0 compatible
- **Signals Used:** VBUS, D+, D-, GND, CC1, CC2
- **Power:** 5V from VBUS, current limit depends on USB negotiation
- **Orientation Detection:** CC resistors for USB Type-C plug orientation
- **Shield:** Connected to dedicated SHLD net for EMI suppression

**Pin Usage:**
- A4/A9/B4/B9: VBUS (+5V power)
- A5: CC1 (configuration channel)
- B5: CC2 (configuration channel)
- A6/B6: D+ (USB data positive)
- A7/B7: D- (USB data negative)
- A1/A12/B1/B12: GND
- S1: Shield (connected to chassis/case ground)

**Sources:** [hardware/boards/glasgow/glasgow-cache.lib:298-354](), [hardware/boards/glasgow/glasgow.kicad_pcb:143-189]()

### USB Signal Conditioning

The USB differential pair routing includes:
- **Termination:** Series resistors (R12, R13 - 27Ω) for impedance matching
- **ESD Protection:** Dedicated ESD diodes on USB data lines
- **Common Mode Filtering:** Ferrite bead (F1) on VBUS for noise suppression
- **Decoupling:** 4.7µF capacitor on VBUS near connector

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:143-189]()

## System Control Signals

### Critical Control Lines

| Signal | Source | Destination | Function |
|--------|--------|-------------|----------|
| ~CY_RESET | Reset circuit | FX2 (U1) | FX2 microcontroller reset |
| ~FPGA_RESET | FX2 (U1) | FPGA (U30) | FPGA reset control |
| FPGA_DONE | FPGA (U30) | FX2 (U1) | FPGA configuration complete |
| ~CRESET | External | FPGA (U30) | FPGA hard reset |
| SDA/SCL | FX2 (U1) | All I2C devices | I2C bus master lines |
| ~ALERT | INA233 (U12/U21) | FX2 (U1) | Power monitor alert |
| CLKREF | Crystal (Y1) | FX2 (U1) | 24MHz reference clock |
| CLKIF | FX2 (U1) | FPGA (U30) | 48MHz interface clock |

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:143-205]()

### I2C Bus Topology

All peripherals share a common I2C bus (SDA, SCL) mastered by the FX2:

```mermaid
graph TB
    FX2_I2C["FX2 U1<br/>I2C Master<br/>400 kHz"]
    
    FX2_I2C <--> EEPROM2["U2: CAT24C256<br/>FX2 Config EEPROM<br/>I2C Addr: 0x50"]
    FX2_I2C <--> EEPROM3["U3: CAT24M01<br/>FPGA Bitstream EEPROM<br/>I2C Addr: 0x51"]
    FX2_I2C <--> PCA5["U5: PCA6408A<br/>Port A GPIO Expander<br/>I2C Addr: 0x20"]
    FX2_I2C <--> DAC10["U10: DAC081C<br/>Port A Voltage DAC<br/>I2C Addr: 0x0C"]
    FX2_I2C <--> INA12["U12: INA233<br/>Port A Power Monitor<br/>I2C Addr: 0x40"]
    FX2_I2C <--> DAC13["U13: DAC081C<br/>Port B Voltage DAC<br/>I2C Addr: 0x0D"]
    FX2_I2C <--> PCA19["U19: PCA6408A<br/>Port B GPIO Expander<br/>I2C Addr: 0x21"]
    FX2_I2C <--> INA21["U21: INA233<br/>Port B Power Monitor<br/>I2C Addr: 0x41"]
    FX2_I2C <--> FPGA_I2C["U30: FPGA I2C Target<br/>Register Access<br/>I2C Addr: Variable"]
```

**Pull-up Resistors:**
- SDA: 2.2kΩ to +3V3 (R1)
- SCL: 2.2kΩ to +3V3 (R2)

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:143-205](), [hardware/boards/glasgow/revA/mouser_bom.txt:16]()

## Status Indicators

The board includes five LEDs for system status indication:

| LED | Designator | Color | Function |
|-----|------------|-------|----------|
| LED_CY | D1 | Green | FX2 activity/heartbeat |
| LED_ACT | D2 | Green | General activity indicator |
| LED_ERR | D3 | Red | Error condition |
| LED_FPGA | D4 | Yellow | FPGA status |
| Power | D5 | Red | +3V3 power indicator |

Each LED is driven through a current-limiting resistor (typically 680Ω for green/yellow, 390Ω for red) from GPIO pins or power rails.

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:160-169](), [hardware/boards/glasgow/revA/mouser_bom.txt:22-24]()

## PCB Stackup and Mechanical

### Layer Stackup

The 4-layer PCB stackup from top to bottom:

| Layer | Name | Type | Thickness | Function |
|-------|------|------|-----------|----------|
| 1 | F.Cu | Signal | 35µm | Top component layer, signal routing |
| 2 | In1.Cu | Power | 35µm | Power plane (+3V3, +5V) |
| 3 | In2.Cu | Power | 35µm | Ground plane (GND) |
| 4 | B.Cu | Signal | 35µm | Bottom signal routing |

**Dielectric:**
- Core material: FR4 (0.48mm thickness between layers)
- Prepreg: FR4 (0.48mm thickness)
- Total board thickness: 1.6mm

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:36-101]()

### Manufacturing Files

The design includes gerber output configuration for revC3:

- **Output Directory:** `revC3/`
- **Soldermask:** White (specified in stackup)
- **Silkscreen:** Black (specified in stackup)
- **Copper Weight:** 1oz (35µm standard)
- **Surface Finish:** None specified (typically HASL or ENIG)

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:105-141]()

### Fiducials and Assembly

Two fiducial markers aid automated assembly:

- **FID1:** Located at (58mm, 118.5mm)
- **FID2:** Located at (122mm, 72.5mm)
- **Specification:** 0.75mm bare copper, 1.5mm soldermask opening (Level B)

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:643-861]()

### Test Points

The board includes test points for critical signals:

- **TP4:** SDA (I2C data line)
- **TP5:** SCL (I2C clock line)
- **TP6:** CLKREF (24MHz reference clock)
- **Type:** 1.0mm diameter SMD pads

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:395-641]()

## Component Summary

### Major ICs by Designator

| Designator | Part Number | Package | Function |
|------------|-------------|---------|----------|
| U1 | CY7C68013A-56LTXC | SSOP-56 | FX2 USB Microcontroller |
| U2 | CAT24C256WI-GT3 | SOIC-8 | 32KB EEPROM (FX2 config) |
| U3 | CAT24M01WI-GT3 | SOIC-8 | 128KB EEPROM (FPGA bitstream) |
| U5 | PCA6408APW | TSSOP-16 | Port A GPIO Expander |
| U10 | DAC081C081CIMK | SOT-23-6 | Port A Voltage DAC |
| U12 | INA233 | VSSOP-10 | Port A Power Monitor |
| U13 | DAC081C081CIMK | SOT-23-6 | Port B Voltage DAC |
| U14 | TLV75533PDRVR | DFN-6 | 3.3V LDO Regulator |
| U19 | PCA6408APW | TSSOP-16 | Port B GPIO Expander |
| U21 | INA233 | VSSOP-10 | Port B Power Monitor |
| U30 | ICE40HX8K-BG121 | BGA-121 | iCE40 FPGA |
| U31 | TLV75512PDRVR | DFN-6 | 1.2V LDO Regulator |

**Sources:** [hardware/boards/glasgow/revA/mouser_bom.txt:1-35](), [hardware/boards/glasgow/glasgow-cache.lib:1-920]()

### Passive Component Summary

- **Capacitors:** Primarily 100nF (0402) for decoupling, larger values (4.7µF, 47µF) for power supply filtering
- **Resistors:** 0402 and 0603 packages, values range from 2.2Ω to 100kΩ
- **Crystal:** 24MHz (Y1) for FX2 clock source
- **Ferrite Bead:** USB VBUS filtering (F1)

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:863-1540](), [hardware/boards/glasgow/revA/mouser_bom.txt:6-33]()

---


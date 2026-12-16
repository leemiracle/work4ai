<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/ubertooth · page 2 Hardware · fetched 2026-11-16 -->

# Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hardware/broccoli/README](hardware/broccoli/README)
- [hardware/broccoli/broccoli](hardware/broccoli/broccoli)
- [hardware/broccoli/broccoli-cache.lib](hardware/broccoli/broccoli-cache.lib)
- [hardware/broccoli/broccoli.brd](hardware/broccoli/broccoli.brd)
- [hardware/broccoli/broccoli.cmp](hardware/broccoli/broccoli.cmp)
- [hardware/broccoli/broccoli.net](hardware/broccoli/broccoli.net)
- [hardware/broccoli/broccoli.pro](hardware/broccoli/broccoli.pro)
- [hardware/broccoli/broccoli.sch](hardware/broccoli/broccoli.sch)
- [hardware/kicad/ubertooth-symbols.dcm](hardware/kicad/ubertooth-symbols.dcm)
- [hardware/kicad/ubertooth-symbols.lib](hardware/kicad/ubertooth-symbols.lib)
- [hardware/kicad/ubertooth.mdc](hardware/kicad/ubertooth.mdc)
- [hardware/kicad/ubertooth.mod](hardware/kicad/ubertooth.mod)
- [hardware/ubertooth-one/ubertooth-one-cache.lib](hardware/ubertooth-one/ubertooth-one-cache.lib)
- [hardware/ubertooth-one/ubertooth-one.brd](hardware/ubertooth-one/ubertooth-one.brd)
- [hardware/ubertooth-one/ubertooth-one.cmp](hardware/ubertooth-one/ubertooth-one.cmp)
- [hardware/ubertooth-one/ubertooth-one.net](hardware/ubertooth-one/ubertooth-one.net)
- [hardware/ubertooth-one/ubertooth-one.pro](hardware/ubertooth-one/ubertooth-one.pro)
- [hardware/ubertooth-one/ubertooth-one.sch](hardware/ubertooth-one/ubertooth-one.sch)

</details>



This section covers the open-source hardware designs that comprise the Ubertooth project's physical devices. The hardware layer provides the radio frequency capabilities and embedded processing platforms necessary for Bluetooth protocol analysis and experimentation.

For information about the firmware that runs on these hardware designs, see [Firmware](#3). For details about host software that communicates with the hardware, see [Host Software](#4).

## Hardware Design Overview

The Ubertooth project includes several complementary hardware designs, each serving different roles in Bluetooth research and development:

```mermaid
graph TB
    subgraph "Primary Hardware"
        UB1["ubertooth-one<br/>Main Analysis Platform"]
        UB0["ubertooth-zero<br/>Minimal Design"]
    end
    
    subgraph "Development Hardware" 
        BROCCOLI["broccoli<br/>Development Board"]
        POGOPROG["pogoprog<br/>USB Programming Adapter"]
    end
    
    subgraph "Core Components"
        LPC["LPC175X<br/>ARM Cortex-M3<br/>Microcontroller"]
        CC2400["CC2400<br/>2.4GHz Transceiver"]
        CC2591["CC2591<br/>RF Front-End"]
    end
    
    UB1 --> LPC
    UB1 --> CC2400
    UB1 --> CC2591
    
    UB0 --> LPC
    UB0 --> CC2400
    
    POGOPROG -.-> UB1
    POGOPROG -.-> UB0
    BROCCOLI -.-> LPC
```

Sources: [hardware/ubertooth-one/ubertooth-one.sch:1-2000](), [hardware/broccoli/broccoli.sch:1-500](), [hardware/kicad/ubertooth-symbols.lib:117-160]()

## Ubertooth One Hardware Architecture

Ubertooth One represents the primary hardware platform for Bluetooth analysis. The design centers around three key integrated circuits that provide comprehensive radio frequency and digital processing capabilities:

```mermaid
graph LR
    subgraph "USB Interface"
        USB["USB-DEVICE<br/>J1"]
        USBCONN["USB_CONNECT<br/>Pin 49"]
    end
    
    subgraph "LPC175X Microcontroller"
        ARM["ARM Cortex-M3<br/>Core"]
        USBCTRL["USB Controller"]
        SPI["SPI Interface"]
        GPIO["GPIO Pins"]
    end
    
    subgraph "CC2400 Radio"
        RADIO["2.4GHz Transceiver"]
        XTAL["16MHz Crystal<br/>X1"]
        SPICTRL["SPI Control"]
    end
    
    subgraph "CC2591 RF Frontend"
        PA["Power Amplifier"]
        LNA["Low Noise Amplifier"]
        RFSWITCH["TX/RX Switch"]
    end
    
    subgraph "Antenna Interface"
        SMA["SMA Connector<br/>P1"]
        MATCHING["Matching Network<br/>L1,L2,C1,C3,C5"]
    end
    
    USB --> USBCTRL
    USBCTRL --> ARM
    ARM --> SPI
    SPI --> SPICTRL
    SPICTRL --> RADIO
    RADIO --> RFSWITCH
    RFSWITCH --> PA
    RFSWITCH --> LNA
    PA --> MATCHING
    LNA --> MATCHING
    MATCHING --> SMA
    
    ARM --> GPIO
    GPIO --> USBCONN
```

Sources: [hardware/ubertooth-one/ubertooth-one.sch:614-1194](), [hardware/ubertooth-one/ubertooth-one.brd:444-488]()

### Key Hardware Components

The Ubertooth One PCB integrates the following primary components:

| Component | Part Number | Function | Package |
|-----------|-------------|----------|---------|
| Microcontroller | LPC175X | ARM Cortex-M3 processor, USB interface | LQFP80 |
| Radio Transceiver | CC2400 | 2.4GHz ISM band transceiver | QFN48 |
| RF Front-End | CC2591 | RF power amplifier and LNA | VQFN16 |
| Crystal Oscillator | ABMM2 | 16MHz reference for CC2400 | SMD |
| USB Connector | USB-DEVICE | USB 2.0 interface | Through-hole |
| Antenna Connector | SMA-EDGE | 50Ω RF interface | Edge-mount SMA |

Sources: [hardware/ubertooth-one/ubertooth-one.cmp:1-200](), [hardware/kicad/ubertooth.mod:133-712]()

### Power and Signal Distribution

The hardware implements multiple power domains and careful signal routing for optimal RF performance:

```mermaid
graph TD
    subgraph "Power Distribution"
        VBUS["/VBUS<br/>USB 5V Input"]
        REG33["3V3D Regulator"]
        REG18["+1.8V Regulator"]
        
        VBUS --> REG33
        REG33 --> REG18
    end
    
    subgraph "Digital Power"
        VDD33["3V3D<br/>Digital 3.3V"]
        VDD18["+1.8V<br/>Low Voltage"]
    end
    
    subgraph "Analog Power"
        AVDD["CC2400 Analog<br/>Multiple Rails"]
        RFVDD["CC2591 RF Power"]
    end
    
    subgraph "Control Signals"
        CSN["/CSn<br/>SPI Chip Select"]
        SCLK["/SCLK<br/>SPI Clock"]
        SI["/SI<br/>SPI MOSI"]
        SO["/SO<br/>SPI MISO"]
        
        EN["/EN<br/>CC2591 Enable"]
        HGM["/HGM<br/>High Gain Mode"]
    end
    
    REG33 --> VDD33
    REG18 --> VDD18
    VDD33 --> AVDD
    VDD33 --> RFVDD
    
    VDD33 --> CSN
    VDD33 --> SCLK
    VDD33 --> SI
    VDD33 --> SO
    VDD33 --> EN
    VDD33 --> HGM
```

Sources: [hardware/ubertooth-one/ubertooth-one.sch:75-154](), [hardware/ubertooth-one/ubertooth-one.brd:78-443]()

## Development and Programming Hardware

### Broccoli Development Board

The Broccoli board serves as a comprehensive development platform, providing expanded I/O capabilities and additional interfaces for experimentation:

```mermaid
graph TB
    subgraph "Broccoli Features"
        MCU["LPC1343<br/>ARM Cortex-M3"]
        BATTERY["Battery Holder<br/>CR2032"]
        LEDS["Status LEDs<br/>Multiple Colors"]
        SWITCHES["User Switches"]
        HEADERS["Expansion Headers<br/>GPIO Access"]
        TESTPADS["Test Points<br/>Debug Access"]
    end
    
    subgraph "Power Management"
        BATPOWER["Battery Power"]
        USBPOWER["USB Power"]
        REGULATOR["Voltage Regulation"]
        PWRSWITCH["Power Selection"]
    end
    
    BATTERY --> BATPOWER
    USB --> USBPOWER
    BATPOWER --> PWRSWITCH
    USBPOWER --> PWRSWITCH
    PWRSWITCH --> REGULATOR
    REGULATOR --> MCU
    
    MCU --> LEDS
    MCU --> SWITCHES
    MCU --> HEADERS
    MCU --> TESTPADS
```

Sources: [hardware/broccoli/broccoli.sch:1-300](), [hardware/broccoli/broccoli.brd:503-700]()

### Programming Interface

Both hardware designs include standardized programming interfaces for firmware development:

| Interface | Connector | Signals | Purpose |
|-----------|-----------|---------|---------|
| PROGRAM | 6-pin edge | GND, ISP, NC, P2.10, P0.1, RESET | In-System Programming |
| EXPAND | 3x2 header | GPIO, Power, Ground | General Purpose I/O |
| Test Pads | SMD pads | Various signals | Debug and measurement |

Sources: [hardware/ubertooth-one/ubertooth-one.brd:520-571](), [hardware/ubertooth-one/ubertooth-one.sch:1195-1257]()

## Hardware Design Files and Tools

The Ubertooth hardware designs are created using KiCad, an open-source electronic design automation suite. The design files are organized as follows:

### File Structure

```mermaid
graph TD
    subgraph "ubertooth-one/"
        SCH1["ubertooth-one.sch<br/>Schematic"]
        BRD1["ubertooth-one.brd<br/>PCB Layout"]
        PRO1["ubertooth-one.pro<br/>Project File"]
        NET1["ubertooth-one.net<br/>Netlist"]
        CMP1["ubertooth-one.cmp<br/>Component List"]
    end
    
    subgraph "broccoli/"
        SCH2["broccoli.sch<br/>Schematic"]
        BRD2["broccoli.brd<br/>PCB Layout"]
        PRO2["broccoli.pro<br/>Project File"]
        NET2["broccoli.net<br/>Netlist"]
        CMP2["broccoli.cmp<br/>Component List"]
    end
    
    subgraph "kicad/"
        LIB["ubertooth-symbols.lib<br/>Schematic Symbols"]
        MOD["ubertooth.mod<br/>PCB Footprints"]
        DCM["ubertooth-symbols.dcm<br/>Documentation"]
    end
    
    SCH1 --> LIB
    SCH2 --> LIB
    BRD1 --> MOD
    BRD2 --> MOD
```

Sources: [hardware/ubertooth-one/ubertooth-one.pro:1-104](), [hardware/broccoli/broccoli.pro:1-50](), [hardware/kicad/ubertooth.mod:1-57]()

### Custom Component Libraries

The project maintains custom KiCad libraries containing specialized components:

**Schematic Symbols (`ubertooth-symbols.lib`):**
- `CC2400` - 2.4GHz transceiver (48-pin QFN)
- `CC2591` - RF front-end amplifier (16-pin VQFN)  
- `LPC1343` - ARM Cortex-M3 microcontroller (48-pin LQFP)
- `LPC175X` - ARM Cortex-M3 microcontroller (80-pin LQFP)

**PCB Footprints (`ubertooth.mod`):**
- `QFN48` - 7x7mm QFN package for CC2400
- `LQFP80` - 14x14mm LQFP package for LPC175X
- `SMA-EDGE` - Edge-mount SMA connector
- `100MIL-HEADER-1x6-EDGE` - Programming header

Sources: [hardware/kicad/ubertooth-symbols.lib:117-160](), [hardware/kicad/ubertooth.mod:133-712](), [hardware/kicad/ubertooth.mod:977-1028]()

## RF Design Considerations

The Ubertooth One hardware implements careful RF design practices for optimal 2.4GHz performance:

### Impedance Matching Network

The antenna interface includes a Pi-network matching circuit to ensure proper 50Ω impedance matching:

| Component | Value | Function |
|-----------|-------|----------|
| L1 | 3nH | Series inductance |
| L2 | 2n2 | Shunt inductance |
| C1 | 2p2 | Shunt capacitance |
| C3 | 1pF | Series capacitance |
| C5 | 6p8 | Tuning capacitance |

Sources: [hardware/ubertooth-one/ubertooth-one.cmp:1-50](), [hardware/ubertooth-one/ubertooth-one.sch:1819-1848]()

### PCB Layout Guidelines

The PCB layout follows RF best practices:
- Ground plane coverage for EMI shielding
- Controlled impedance traces for RF signals  
- Via stitching between ground planes
- Component placement to minimize coupling
- Separate analog and digital power domains

Sources: [hardware/ubertooth-one/ubertooth-one.brd:32-72](), [hardware/ubertooth-one/ubertooth-one.brd:1149-1350]()

---


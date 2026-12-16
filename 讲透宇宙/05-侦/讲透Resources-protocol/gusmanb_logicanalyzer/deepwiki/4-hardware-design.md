<!-- source: DeepWiki mcp.deepwiki.com · repo gusmanb/logicanalyzer · page 4 Hardware Design · fetched 2026-11-16 -->

# Hardware Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/design-info/physical-layout.design](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/design-info/physical-layout.design)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/fp-lib-table](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/fp-lib-table)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design-backups/jitx-design-2024-09-26_214040.zip](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design-backups/jitx-design-2024-09-26_214040.zip)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pcb](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pcb)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pro](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pro)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza](Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783](Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783)

</details>



This document provides a detailed overview of the logic analyzer's hardware architecture, key components, and design considerations. It explains the physical design of the PCB, signal paths, and component interactions that enable high-speed digital signal capture. For information about the firmware that runs on this hardware, see [Firmware Architecture](#3).

## Overview

The Logic Analyzer hardware is built around a Raspberry Pi Pico microcontroller combined with level shifters and supporting circuitry to enable high-speed digital signal capture with adjustable voltage thresholds. The hardware supports up to 24 input channels with configurable reference voltage, external triggering capabilities, and the option to chain multiple units together for expanded channel count.

```mermaid
graph TD
    subgraph "Main Components"
        U7["Raspberry Pi Pico"]
        LS["Level Shifters (6× TXU0104PWR)"]
        J1["Reference Voltage Selector"]
        J2["Input Connector (24 channels)"]
        J3J4["External Trigger Connectors"]
    end
    
    subgraph "Signal Path"
        InputSignals["Input Signals"] --> J2
        J2 --> LS
        LS --> U7
        U7 --> PIO["PIO State Machines"]
        PIO --> Memory["Capture Buffer"]
    end
    
    subgraph "Power & Reference"
        VREF["Reference Voltage"]
        PWR["Power Supply (3.3V/5V)"]
    end
    
    J1 --> VREF
    VREF --> LS
    PWR --> U7
    PWR --> LS
    J3J4 <--> U7
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:56-83]()

## Board Specifications

The logic analyzer PCB has the following specifications:

- **Dimensions**: 55.5mm × 65.0mm with 0.25mm rounded corners
- **PCB Structure**: 4-layer board (Top, Inner1, Inner2, Bottom)
- **Signal Traces**:
  - Width: 0.13mm
  - Clearance: 0.1mm
  - Maximum signal skew: 50 picoseconds (to ensure timing accuracy)

The board design optimizes signal integrity while maintaining a compact form factor suitable for desktop use.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:11-25](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:101-102]()

## Key Components

### Raspberry Pi Pico

The Raspberry Pi Pico (component U7) is the central processing unit of the logic analyzer. It features:

- RP2040 dual-core ARM Cortex M0+ processor
- Programmable I/O (PIO) state machines for high-speed sampling
- DMA controllers for efficient data movement
- USB connectivity for host communication
- 24 GPIO pins used for signal capture

The Pico's PIO modules enable precise, hardware-timed capture of multiple digital signals with minimal CPU intervention.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:56]()

### Level Shifters

The design incorporates six TXU0104PWR level shifters from Texas Instruments. These bidirectional voltage-level translators perform two critical functions:

1. Convert input signals at various voltages to the 3.3V logic levels used by the Raspberry Pi Pico
2. Protect the Pico from potentially damaging higher input voltages

Each level shifter handles 4 signals, enabling the total 24-channel capacity of the analyzer.

```mermaid
graph TD
    subgraph "Input Channels"
        DIN1["DIN1-DIN4"]
        DIN2["DIN5-DIN8"]
        DIN3["DIN9-DIN12"]
        DIN4["DIN13-DIN16"]
        DIN5["DIN17-DIN20"]
        DIN6["DIN21-DIN24"]
    end
    
    subgraph "Level Shifters"
        LS0["TXU0104PWR #0"]
        LS1["TXU0104PWR #1"]
        LS2["TXU0104PWR #2"]
        LS3["TXU0104PWR #3"]
        LS4["TXU0104PWR #4"]
        LS5["TXU0104PWR #5"]
    end
    
    subgraph "Pico GPIO Pins"
        GP1["GP2-GP5"]
        GP2["GP6-GP9"]
        GP3["GP10-GP13"]
        GP4["GP14-GP17"]
        GP5["GP18-GP21"]
        GP6["GP22-GP26"]
    end
    
    DIN1 --> LS0
    DIN2 --> LS1
    DIN3 --> LS2
    DIN4 --> LS3
    DIN5 --> LS4
    DIN6 --> LS5
    
    LS0 --> GP1
    LS1 --> GP2
    LS2 --> GP3
    LS3 --> GP4
    LS4 --> GP5
    LS5 --> GP6
    
    VREF["Reference Voltage"] --> LS0
    VREF --> LS1
    VREF --> LS2
    VREF --> LS3
    VREF --> LS4
    VREF --> LS5
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:33-53](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:104-162]()

### Connectors

The logic analyzer features several connectors:

| Designator | Part Number     | Function                          |
|------------|-----------------|-----------------------------------|
| J1         | SK13D07VG5      | Reference voltage selection switch |
| J2         | C97095          | 32-pin main signal input connector |
| J3         | PM254-1-03-W-8.5| External trigger input            |
| J4         | DZ254W-11-03-65 | External trigger output           |

The J2 connector provides the interface for all 24 input channels and power connections. J3 and J4 enable trigger chaining between multiple units.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:59-62](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783:1-20]()

### Signal Channel Routing

The 24 input channels are carefully routed from the J2 connector through the level shifters to the Raspberry Pi Pico's GPIO pins with specific attention to timing constraints:

1. Each input channel (DIN1-DIN24) connects to a pin on the J2 connector
2. Signals pass through the TXU0104PWR level shifters
3. Level-shifted signals (DOUT1-DOUT24) connect to the Pico's GPIO pins (GP2-GP26)

The PCB layout enforces timing constraints to limit signal skew between channels to 50 picoseconds, ensuring accurate relative timing measurements.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:104-162](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:124-133]()

## Reference Voltage System

One key feature of the logic analyzer is its configurable reference voltage system:

```mermaid
graph LR
    subgraph "Reference Selection"
        J1["J1 Selector Switch"]
        J1p1["J1.p1: Position 1"]
        J1p2["J1.p2: Position 2"]
        J1p3["J1.p3: Position 3"]
    end
    
    subgraph "Voltage Sources"
        EXT_VREF["External VREF (J2.p3)"]
        POWER_3V3["3.3V Supply"]
        POWER_5V["5V Supply"]
    end
    
    subgraph "Level Shifters"
        LS_VCCA["Level Shifter VCCA Pins"]
    end
    
    J1p1 --> EXT_VREF
    J1p2 --> VREF["VREF Network"]
    J1p3 --> POWER_3V3
    
    VREF --> LS_VCCA
```

The reference voltage selection allows:
- Using 3.3V as the logic threshold
- Using 5V as the logic threshold
- Using an external reference voltage supplied via J2.p3

This flexibility enables the analyzer to work with different logic families (3.3V, 5V, 1.8V, etc.) without modification.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:72-76]()

## Trigger System

The logic analyzer includes a versatile triggering system that supports both internal pattern-based triggering and external trigger signals.

```mermaid
graph TD
    subgraph "External Connections"
        J2p4["J2.p4: External Trigger Input"]
        J3p1["J3.p1: Trigger Chain Input"]
        J4p1["J4.p1: Trigger Chain Output"]
    end
    
    subgraph "Trigger Components"
        D1["D1: LL4148 Diode"]
        R1["R1: 8.2kΩ Pull-up"]
        R2["R2: 100kΩ Pull-down"]
    end
    
    subgraph "Pico Connections"
        GP0["GP0"]
        GP1["GP1"]
    end
    
    J2p4 --> D1
    D1 --> EXT_CHAIN["EXT_CHAIN Network"]
    J3p1 --> EXT_CHAIN
    EXT_CHAIN --> J4p1
    
    EXT_CHAIN --> GP0
    GP0 --> GP1
    
    EXT_CHAIN --> R1
    R1 --> PWR3V3["3.3V"]
    
    J2p4 --> R2
    R2 --> GND["Ground"]
```

This circuit enables several triggering options:
1. Internal trigger from the Pico based on captured data patterns
2. External trigger via the J2.p4 input
3. Daisy-chaining multiple units via J3 (input) and J4 (output)

The diode D1 prevents backflow, while the resistors provide appropriate pull-up/pull-down for reliable signal detection.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:65-69](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:88-92]()

## Power Distribution

The logic analyzer has two primary power domains:

1. **3.3V Domain**:
   - Powers the Raspberry Pi Pico
   - Provides logic-side power to all level shifters (VCCB pins)
   - Available on J1.p3, J2.p7, J2.p8

2. **5V Domain**:
   - Connected to the Pico's VBUS
   - Available on J1.p4, J2.p5, J2.p6

Each level shifter has a 100nF decoupling capacitor on both the VCCA and VCCB sides to reduce power supply noise and ensure reliable operation.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:79-81](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:95-99]()

## PCB Layout Design

The PCB layout is organized to optimize signal integrity and usability:

```mermaid
graph TD
    subgraph "Top View Layout"
        J2["Input Connector J2\n(Right Edge)"]
        LS["Level Shifters\n(Center)"]
        PICO["Raspberry Pi Pico\n(Left)"]
        TRIG["Trigger Circuit\n(Bottom Left)"]
        J1["VREF Switch J1\n(Top Left)"]
        J3J4["Trigger Chain J3/J4\n(Bottom)"]
    end
    
    J2 --> LS
    LS --> PICO
    J1 --> LS
    J3J4 --> TRIG
    TRIG --> PICO
```

Key layout considerations include:
- Short, direct traces between input connector and level shifters
- Careful trace length matching to maintain signal timing
- Ground planes for signal integrity and noise reduction
- Easily accessible connectors for test probes and external triggers

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pcb:187-1350]()

## Signal Integrity Features

Several design features ensure the accuracy of captured signals:

1. **Controlled impedance traces** for all data lines
2. **Dedicated routing structures** for capture data lines with specific width and clearance requirements
3. **Careful trace length matching** to minimize timing skew between channels
4. **Timing constraints** that limit channel-to-channel skew to 50 picoseconds
5. **Decoupling capacitors** on all level shifters

These design elements work together to provide reliable signal capture even at high sampling rates.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:13-25](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:95-99](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:101-133]()

## Expansion Capabilities

The hardware supports expanding beyond the 24 channels of a single unit through:

1. **Trigger Chaining**: Multiple logic analyzers can be synchronized via the J3 and J4 connectors
2. **External Reference Sharing**: Common voltage reference can be shared between units
3. **Software Coordination**: The [MultiAnalyzerDriver](#2.3) in the software can coordinate multiple units

This expansion capability allows the system to scale to handle more complex digital systems with higher channel counts.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:88-92]()

## Design Considerations and Trade-offs

Several key trade-offs were made in the hardware design:

1. **Channel Count vs. Board Size**: The 24-channel design balances analysis capability with PCB size constraints
2. **Input Protection**: Level shifters provide protection while maintaining signal integrity
3. **Sample Rate vs. Channel Count**: Higher channel counts require sharing PIO resources, which affects maximum sample rates
4. **Power Consumption**: Balancing performance with power requirements for USB-powered operation

These trade-offs result in a versatile, portable logic analyzer capable of analyzing a wide range of digital systems while remaining cost-effective and easy to use.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:33-162]()

---


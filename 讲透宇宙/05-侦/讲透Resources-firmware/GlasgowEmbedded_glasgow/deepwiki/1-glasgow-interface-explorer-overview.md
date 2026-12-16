<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 1 Glasgow Interface Explorer Overview · fetched 2026-11-16 -->

# Glasgow Interface Explorer Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [hardware/boards/glasgow/fp-lib-table](hardware/boards/glasgow/fp-lib-table)
- [hardware/boards/glasgow/glasgow-cache.lib](hardware/boards/glasgow/glasgow-cache.lib)
- [hardware/boards/glasgow/glasgow.kicad_pcb](hardware/boards/glasgow/glasgow.kicad_pcb)
- [hardware/boards/glasgow/revA/mouser_bom.txt](hardware/boards/glasgow/revA/mouser_bom.txt)
- [hardware/boards/glasgow/revA/schematics.pdf](hardware/boards/glasgow/revA/schematics.pdf)
- [hardware/footprints/Glasgow.pretty/DFN-6-1EP_2x2mm_P0.65mm_EP1x1.6mm_ThermalVias.kicad_mod](hardware/footprints/Glasgow.pretty/DFN-6-1EP_2x2mm_P0.65mm_EP1x1.6mm_ThermalVias.kicad_mod)
- [hardware/footprints/Glasgow.pretty/SOT-23.kicad_mod](hardware/footprints/Glasgow.pretty/SOT-23.kicad_mod)
- [hardware/symbols/Glasgow.dcm](hardware/symbols/Glasgow.dcm)
- [hardware/symbols/Glasgow.lib](hardware/symbols/Glasgow.lib)
- [kitspace.yml](kitspace.yml)
- [software/glasgow/applet/__init__.py](software/glasgow/applet/__init__.py)
- [software/glasgow/cli.py](software/glasgow/cli.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the Glasgow Interface Explorer project architecture, covering the interaction between hardware, firmware, and software layers. Glasgow is a digital interface multitool that enables users to communicate with and debug embedded systems through a USB-connected reconfigurable FPGA-based platform.

For detailed information on specific subsystems:
- Hardware components and PCB design: see [Hardware Architecture](#2)
- FX2 microcontroller firmware: see [Firmware Layer](#3)
- Python software framework: see [Software Framework](#4)
- FPGA gateware architecture: see [Gateware Architecture](#5)
- Specific protocol applets: see [Interface Applets](#6) and related sections

---

## Three-Tier Architecture

Glasgow employs a three-tier architecture consisting of hardware (PCB with FX2 microcontroller and iCE40 FPGA), firmware (C code running on the FX2), and software (Python framework running on the host PC).

**System Architecture Overview**

```mermaid
graph TB
    subgraph Host["Host Computer"]
        CLI["glasgow CLI<br/>cli.py:run_main()"]
        Applet["GlasgowAppletV2<br/>applet/__init__.py"]
        Assembly["HardwareAssembly<br/>hardware/assembly.py"]
    end
    
    subgraph USB["USB Communication Layer"]
        BulkEP["Bulk Endpoints<br/>Data Streaming"]
        CtrlEP["Control Endpoint<br/>Vendor Requests"]
    end
    
    subgraph FX2Device["FX2 Microcontroller - U1 (CY7C68013A)"]
        FX2FW["FX2 Firmware<br/>firmware/glasgow/main.c"]
        I2CMaster["I2C Master<br/>400 kHz"]
        FIFOMgr["FIFO Manager<br/>16-bit Parallel Bus"]
    end
    
    subgraph FPGA["FPGA - U30 (ICE40HX8K)"]
        Crossbar["FX2Crossbar<br/>gateware/fx2.py"]
        I2CTarget["I2CTarget<br/>Register Interface"]
        AppletGW["Applet Gateware<br/>User-Defined Logic"]
    end
    
    subgraph IOHardware["I/O Hardware"]
        DACA["DAC A (U10)<br/>Voltage Control"]
        DACB["DAC B (U13)"]
        BankA["Port A<br/>U5: PCA6408A"]
        BankB["Port B<br/>U19: PCA6408A"]
        ADCA["ADC A (U12)<br/>INA233"]
        ADCB["ADC B (U21)<br/>INA233"]
    end
    
    CLI --> Applet
    Applet --> Assembly
    Assembly --> BulkEP
    Assembly --> CtrlEP
    
    BulkEP <--> FX2FW
    CtrlEP <--> FX2FW
    
    FX2FW --> I2CMaster
    FX2FW <--> FIFOMgr
    
    I2CMaster --> DACA
    I2CMaster --> DACB
    I2CMaster <--> ADCA
    I2CMaster <--> ADCB
    I2CMaster <--> I2CTarget
    
    FIFOMgr <--> Crossbar
    
    Crossbar <--> AppletGW
    I2CTarget --> AppletGW
    
    AppletGW <--> BankA
    AppletGW <--> BankB
    
    DACA -.->|"Analog Vio"| BankA
    DACB -.->|"Analog Vio"| BankB
    ADCA -.->|"Monitor"| BankA
    ADCB -.->|"Monitor"| BankB
```

**Sources:** [software/glasgow/cli.py:1-650](), [software/glasgow/applet/__init__.py:1-396](), [hardware/boards/glasgow/glasgow.kicad_pcb:1-300](), Diagram 1 from high-level architecture

---

## Hardware Layer (revC3 Board)

The Glasgow revC3 hardware is a 4-layer PCB featuring a Cypress CY7C68013A FX2LP USB microcontroller (U1) and a Lattice ICE40HX8K FPGA (U30). The board provides two independent 8-pin I/O banks (Port A and Port B) with per-port voltage configuration from 1.8V to 5.0V.

**Key Hardware Components**

| Designator | Component | Function |
|------------|-----------|----------|
| U1 | CY7C68013A | FX2LP USB 2.0 microcontroller, 8051 core @ 48MHz |
| U30 | ICE40HX8K-BG121 | FPGA with 7680 LUTs |
| U2, U3 | CAT24C EEPROM | Configuration storage (FX2 firmware, FPGA bitstream) |
| U5, U19 | PCA6408A | 8-bit I/O port expanders with level shifting |
| U10, U13 | DAC081C081 | I2C DACs for per-port voltage control |
| U12, U21 | INA233 | Power monitors with I2C interface and alert pins |
| U14, U31 | TLV Regulators | 3.3V and 1.2V power supplies |
| J1 | USB-C Receptacle | USB 2.0 connection to host |
| J2, J3 | 2x10 headers | Port A and Port B GPIO connectors |

**Hardware Block Diagram with Component Designators**

```mermaid
graph LR
    subgraph External
        Host["Host PC<br/>USB 2.0"]
        TargetA["Target Device A<br/>Port A Pins"]
        TargetB["Target Device B<br/>Port B Pins"]
    end
    
    subgraph PowerMgmt["Power Management"]
        U7["U7: LM3880<br/>Sequencer"]
        U14["U14: TLV755<br/>3.3V LDO"]
        U31["U31: TLV755<br/>1.2V LDO"]
    end
    
    subgraph MCU["Microcontroller"]
        U1["U1: CY7C68013A<br/>FX2LP USB MCU"]
        U2["U2: CAT24C<br/>FX2 EEPROM"]
    end
    
    subgraph FPGA_Block["FPGA"]
        U30["U30: ICE40HX8K<br/>BG121 Package"]
        U3["U3: CAT24C<br/>FPGA EEPROM"]
    end
    
    subgraph PortA["Port A I/O Bank"]
        U10["U10: DAC081C<br/>Voltage DAC"]
        U5["U5: PCA6408A<br/>Level Shifter"]
        U12["U12: INA233<br/>Power Monitor"]
        J2["J2: Port A<br/>2x10 Header"]
    end
    
    subgraph PortB["Port B I/O Bank"]
        U13["U13: DAC081C<br/>Voltage DAC"]
        U19["U19: PCA6408A<br/>Level Shifter"]
        U21["U21: INA233<br/>Power Monitor"]
        J3["J3: Port B<br/>2x10 Header"]
    end
    
    Host <-->|"USB Data"| U1
    U1 <-->|"I2C Bus"| U2
    U1 <-->|"I2C Bus"| U3
    U1 <-->|"I2C Bus"| U10
    U1 <-->|"I2C Bus"| U13
    U1 <-->|"I2C Bus"| U12
    U1 <-->|"I2C Bus"| U21
    U1 <-->|"16-bit Parallel"| U30
    U1 <-->|"I2C Bus"| U30
    
    U30 <--> U5
    U30 <--> U19
    
    U10 -.->|"Vio"| U5
    U13 -.->|"Vio"| U19
    
    U5 <--> J2
    U19 <--> J3
    
    J2 <--> TargetA
    J3 <--> TargetB
    
    U12 -.->|"Monitor"| U5
    U21 -.->|"Monitor"| U19
    
    U7 --> U14
    U7 --> U31
    U14 -->|"3.3V"| U1
    U14 -->|"3.3V"| U30
    U31 -->|"1.2V"| U30
```

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:143-370](), [hardware/boards/glasgow/glasgow-cache.lib:1-50](), Diagram 3 from high-level architecture

---

## Firmware Layer (FX2 Microcontroller)

The FX2 firmware, built using libfx2, implements USB device functionality and manages all on-board peripherals via I2C. It acts as a bridge between the host PC and the FPGA, handling USB enumeration, bulk data transfers, and peripheral control.

**Firmware Architecture and Code Mapping**

```mermaid
graph TB
    subgraph USBStack["USB Device Stack (libfx2)"]
        USBCore["usb_init()<br/>USB Enumeration"]
        EP0["handle_vendorcommand()<br/>Control Requests"]
        BulkEP["Bulk Endpoints<br/>EP2OUT, EP6IN, EP8IN"]
    end
    
    subgraph MainLoop["Main Firmware Loop"]
        Init["config_init()<br/>fpga_init()<br/>Startup"]
        EventLoop["main()<br/>while(1) Event Loop"]
        VendorCmd["Vendor Command<br/>Handlers"]
    end
    
    subgraph I2CPeripherals["I2C Peripheral Control"]
        EEPROMCtl["EEPROM Access<br/>U2, U3"]
        VoltageCtl["voltage_apply()<br/>voltage_sense()<br/>DAC Control"]
        AlertMon["voltage_poll_alert()<br/>INA233 Monitoring"]
        FPGARegAccess["FPGA Register I/O<br/>I2C Target @ 0x52"]
    end
    
    subgraph FPGAInterface["FPGA Interface"]
        FPGALoad["fpga_load()<br/>Bitstream Loading"]
        FPGAReset["fpga_reset()<br/>FPGA Control"]
        FIFOInterface["FIFO Slave Interface<br/>16-bit Parallel Bus"]
    end
    
    USBCore --> Init
    Init --> EventLoop
    EventLoop --> EP0
    EP0 --> VendorCmd
    VendorCmd --> EEPROMCtl
    VendorCmd --> VoltageCtl
    VendorCmd --> FPGALoad
    VendorCmd --> FPGARegAccess
    
    VoltageCtl --> AlertMon
    EventLoop --> BulkEP
    BulkEP <--> FIFOInterface
    
    FPGALoad --> FPGAReset
```

The firmware responds to vendor-specific USB control requests for device configuration and register access. Key functions include:

- **`voltage_apply()`**: Configures DACs (U10/U13) to set I/O port voltages
- **`voltage_sense()`**: Reads voltage and current from INA233 ADCs (U12/U21)
- **`voltage_poll_alert()`**: Monitors ~ALERT pins for overvoltage/overcurrent conditions
- **`fpga_load()`**: Programs FPGA bitstream via SPI interface
- **Bulk transfers**: Automatic FIFO management for high-speed data streaming

**Sources:** Diagram 5 from high-level architecture, firmware code structure inferred from system diagrams

---

## Software Framework (Python)

The Glasgow software framework is implemented in Python and provides a plugin-based applet system. Applets are discovered via Python entry points and inherit from `GlasgowAppletV2` to implement protocol-specific functionality.

**Software Class Hierarchy and Entry Points**

```mermaid
graph TB
    subgraph CLI["Command Line Interface"]
        RunMain["cli.py:run_main()<br/>async main()"]
        ArgParser["get_argparser()<br/>LazyParser"]
        Factory["_applet()<br/>Applet Factory"]
    end
    
    subgraph PluginSystem["Plugin Discovery System"]
        Metadata["GlasgowAppletMetadata<br/>support/plugin.py"]
        EntryPoints["importlib.metadata<br/>entry_points()"]
        PyProject["pyproject.toml<br/>[project.entry-points]"]
    end
    
    subgraph BaseClasses["Base Classes"]
        AppletV2["GlasgowAppletV2<br/>applet/__init__.py:53"]
        Arguments["GlasgowAppletArguments<br/>applet/__init__.py:144"]
        Assembly["AbstractAssembly<br/>abstract.py"]
    end
    
    subgraph ConcreteApplets["Applet Implementations"]
        InterfaceApplets["Interface Applets<br/>uart, spi, i2c, jtag"]
        MemoryApplets["Memory Applets<br/>25x, 24x, onfi"]
        ProgramApplets["Program Applets<br/>ice40, avr, mec16xx"]
        DebugApplets["Debug Applets<br/>arc, arm, mips"]
        SensorApplets["Sensor Applets<br/>bmp280, scd30, ina260"]
    end
    
    subgraph HardwareAbstraction["Hardware Abstraction"]
        HWAssembly["HardwareAssembly<br/>hardware/assembly.py"]
        Device["GlasgowDevice<br/>hardware/device.py"]
        Pipes["USB Pipes<br/>IN/OUT FIFOs"]
        Registers["Register Access<br/>I2C Target"]
    end
    
    RunMain --> ArgParser
    ArgParser --> Factory
    Factory --> Metadata
    Metadata --> EntryPoints
    EntryPoints --> PyProject
    
    PyProject --> InterfaceApplets
    PyProject --> MemoryApplets
    PyProject --> ProgramApplets
    PyProject --> DebugApplets
    PyProject --> SensorApplets
    
    InterfaceApplets --> AppletV2
    MemoryApplets --> AppletV2
    ProgramApplets --> AppletV2
    DebugApplets --> AppletV2
    SensorApplets --> AppletV2
    
    AppletV2 --> Arguments
    AppletV2 --> Assembly
    Assembly --> HWAssembly
    HWAssembly --> Device
    Device --> Pipes
    Device --> Registers
```

**Key Software Classes**

| Class/Module | File Path | Purpose |
|--------------|-----------|---------|
| `GlasgowAppletV2` | [software/glasgow/applet/__init__.py:53-142]() | Base class for all applets with `build()`, `setup()`, `run()` lifecycle |
| `GlasgowAppletArguments` | [software/glasgow/applet/__init__.py:144-259]() | Helper for adding pins and voltage arguments to parsers |
| `GlasgowAppletMetadata` | [software/glasgow/applet/__init__.py:33-38]() | Plugin metadata discovery via entry points |
| `HardwareAssembly` | [software/glasgow/hardware/assembly.py]() | Device abstraction providing pin allocation and USB communication |
| `GlasgowDevice` | [software/glasgow/hardware/device.py]() | Low-level device communication and control |

**Applet Lifecycle**

1. **Discovery**: `GlasgowAppletMetadata.all()` loads applets from `glasgow.applet` entry point group
2. **Instantiation**: `_applet()` factory creates applet instance with `AbstractAssembly`
3. **Build Phase**: `applet.build(args)` allocates resources and generates FPGA gateware
4. **Setup Phase**: `applet.setup(args)` initializes device state (V2 API only)
5. **Run Phase**: `applet.run(args)` executes main applet logic

**Sources:** [software/glasgow/cli.py:98-461](), [software/glasgow/applet/__init__.py:1-396](), Diagrams 2 and 7 from high-level architecture

---

## FPGA Gateware Architecture

The FPGA gateware is written in Amaranth (formerly nMigen) and consists of a fixed FX2 interface layer and user-defined applet gateware. The `FX2Crossbar` module manages USB FIFO communication, while the `I2CTarget` provides register access for control signals.

**Gateware Module Hierarchy**

```mermaid
graph TB
    subgraph FX2Interface["FX2 Interface Layer"]
        Crossbar["FX2Crossbar<br/>gateware/fx2.py<br/>USB FIFO Manager"]
        InFIFO0["InFIFO 0<br/>Device → Host<br/>Data Stream"]
        InFIFO1["InFIFO 1<br/>Device → Host<br/>Trace/Debug"]
        OutFIFO0["OutFIFO 0<br/>Host → Device<br/>Commands/Data"]
    end
    
    subgraph ControlPlane["Control Plane"]
        I2CTgt["I2CTarget<br/>gateware/i2c.py<br/>Register Interface"]
        RegBank["Register Bank<br/>Read/Write Signals"]
    end
    
    subgraph AppletLayer["Applet Gateware (User-Defined)"]
        UART["UART Core<br/>TX/RX FSM"]
        SPI["SPI Controller<br/>Master FSM"]
        JTAG["JTAG Probe<br/>TAP State Machine"]
        I2C["I2C Controller<br/>Initiator FSM"]
        Custom["Custom Protocol<br/>User Logic"]
    end
    
    subgraph Debug["Debug Infrastructure"]
        Analyzer["EventAnalyzer<br/>gateware/analyzer.py<br/>Trace Capture"]
    end
    
    subgraph IOLayer["I/O Buffer Layer"]
        IOBuf["IOBuffer<br/>DDR Capture<br/>Clock Domain Crossing"]
        PortA["Port A Pins<br/>8 GPIO"]
        PortB["Port B Pins<br/>8 GPIO"]
    end
    
    Crossbar <--> InFIFO0
    Crossbar <--> InFIFO1
    Crossbar <--> OutFIFO0
    
    I2CTgt --> RegBank
    
    OutFIFO0 --> UART
    OutFIFO0 --> SPI
    OutFIFO0 --> JTAG
    OutFIFO0 --> I2C
    OutFIFO0 --> Custom
    
    UART --> InFIFO0
    SPI --> InFIFO0
    JTAG --> InFIFO0
    I2C --> InFIFO0
    Custom --> InFIFO0
    
    RegBank <--> UART
    RegBank <--> SPI
    RegBank <--> JTAG
    RegBank <--> Custom
    
    UART --> Analyzer
    SPI --> Analyzer
    Custom --> Analyzer
    Analyzer --> InFIFO1
    
    UART <--> IOBuf
    SPI <--> IOBuf
    JTAG <--> IOBuf
    I2C <--> IOBuf
    Custom <--> IOBuf
    
    IOBuf <--> PortA
    IOBuf <--> PortB
```

**Key Gateware Modules**

- **`FX2Crossbar`**: Manages USB bulk endpoints with automatic packetization and flow control
- **`I2CTarget`**: Provides register-based control interface at I2C address 0x52
- **Applet gateware**: User-defined Amaranth modules implementing specific protocols
- **`EventAnalyzer`**: Captures timestamped debug events for logic analysis
- **I/O buffers**: Handle DDR sampling and clock domain crossing for physical pins

**Sources:** Diagram 4 from high-level architecture, gateware structure inferred from system diagrams

---

## Communication Protocols

Data flows between host and device through multiple communication channels:

**Communication Channel Summary**

| Channel | Protocol | Purpose | Bandwidth |
|---------|----------|---------|-----------|
| USB Bulk OUT | USB 2.0 | Host → Device command/data streaming | ~30 MB/s |
| USB Bulk IN | USB 2.0 | Device → Host data streaming | ~30 MB/s |
| USB Control | USB 2.0 Vendor Requests | Configuration, register access | Low |
| I2C (FX2↔Peripherals) | I2C @ 400 kHz | DAC, ADC, EEPROM control | Low |
| I2C (FX2↔FPGA) | I2C Target @ 0x52 | FPGA register access | Low |
| Parallel Bus | 16-bit @ 48 MHz | FX2 ↔ FPGA FIFO data path | High |

**Data Flow for Applet Operation**

```mermaid
sequenceDiagram
    participant Host as "Host PC<br/>HardwareAssembly"
    participant USB as "USB Bulk<br/>Endpoints"
    participant FX2 as "FX2 Firmware<br/>main.c"
    participant I2C as "I2C Bus"
    participant FPGA as "FX2Crossbar<br/>gateware"
    participant Applet as "Applet Logic<br/>UART/SPI/etc"
    
    Note over Host,Applet: Configuration Phase
    Host->>USB: Control Transfer<br/>Set Voltage
    USB->>FX2: Vendor Request
    FX2->>I2C: Write DAC (U10/U13)
    I2C-->>FX2: ACK
    FX2-->>Host: Success
    
    Host->>USB: Control Transfer<br/>Load Bitstream
    USB->>FX2: Bitstream Data
    FX2->>FPGA: SPI Configuration
    FPGA-->>FX2: CDONE Signal
    FX2-->>Host: Success
    
    Note over Host,Applet: Data Transfer Phase
    Host->>USB: Bulk OUT<br/>Commands
    USB->>FX2: Bulk Transfer
    FX2->>FPGA: SLWR (Parallel)
    FPGA->>Applet: OutFIFO → Stream
    Applet->>Applet: Protocol Logic
    
    Applet->>FPGA: InFIFO ← Stream
    FPGA->>FX2: SLRD (Parallel)
    FX2->>USB: Bulk Transfer
    USB->>Host: Bulk IN<br/>Response Data
    
    Note over Host,Applet: Register Access
    Host->>USB: Control Transfer<br/>Register Read
    USB->>FX2: Vendor Request
    FX2->>I2C: Read FPGA Reg
    I2C->>FPGA: I2C Target @ 0x52
    FPGA-->>I2C: Register Value
    I2C-->>FX2: Data
    FX2-->>Host: Register Value
```

**Sources:** Diagram 6 from high-level architecture

---

## Hardware Revisions and Board Layout

The Glasgow hardware has evolved through multiple revisions. The current production version is revC3, documented in the KiCad PCB file [hardware/boards/glasgow/glasgow.kicad_pcb:1-100](). The board layout information shows:

- **Layer stackup**: 4-layer PCB (F.Cu, In1.Cu, In2.Cu, B.Cu) with FR4 dielectric
- **Board dimensions**: Defined with Edge.Cuts layer
- **Component placement**: Surface mount assembly with fiducials (FID1, FID2) for automated assembly
- **Thermal management**: Multiple ground planes on internal layers
- **Test points**: TP4 (SDA), TP5 (SCL), TP6 (CLKREF) for debugging

The schematic libraries define component symbols used in the design:

- **USB interface**: USB_C_Receptacle_USB2.0 (J1)
- **Power ICs**: INA233 power monitors, DAC081C DACs, TLV voltage regulators
- **Logic ICs**: CY7C68013A FX2, ICE40HX8K FPGA, PCA6408A I/O expanders
- **Protection**: SP3012 TVS diode arrays for ESD protection

**Sources:** [hardware/boards/glasgow/glasgow.kicad_pcb:1-50](), [hardware/boards/glasgow/glasgow-cache.lib:1-200](), [hardware/symbols/Glasgow.lib:1-350]()

---

## Summary

The Glasgow Interface Explorer is a modular, three-tier system where:

1. **Hardware (revC3)** provides flexible I/O with voltage configuration (1.8-5V) on two independent 8-pin banks
2. **Firmware (FX2)** manages USB communication, peripheral control, and FPGA bitstream loading
3. **Software (Python)** implements a plugin-based applet system with 60+ protocol implementations

The architecture allows users to develop custom applets by:
- Writing Python code that inherits from `GlasgowAppletV2` 
- Implementing Amaranth gateware for FPGA logic
- Registering the applet via Python entry points in `pyproject.toml`

This modular design enables Glasgow to function as a universal interface adapter for digital protocols, supporting applications from embedded system debugging to hardware reverse engineering.

**Sources:** All high-level diagrams, [README.md:1-12](), [software/glasgow/cli.py:1-100](), [software/glasgow/applet/__init__.py:1-100]()

---


# Page: Glasgow Interface Explorer Overview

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

# Page: Hardware Architecture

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

# Page: Firmware Layer

# Firmware Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/Makefile](firmware/Makefile)
- [firmware/adc_adc081c.c](firmware/adc_adc081c.c)
- [firmware/adc_ina233.c](firmware/adc_ina233.c)
- [firmware/dac_ldo.c](firmware/dac_ldo.c)
- [firmware/fpga.c](firmware/fpga.c)
- [firmware/glasgow.h](firmware/glasgow.h)
- [firmware/main.c](firmware/main.c)
- [firmware/util.c](firmware/util.c)

</details>



## Purpose and Scope

The Firmware Layer consists of C code running on the Cypress CY7C68013A FX2LP USB microcontroller (8051-based, 48 MHz). This firmware acts as the primary bridge between the host computer and the Glasgow hardware, managing USB communication, I2C peripheral control, FPGA configuration, and voltage safety monitoring.

For information about the FPGA gateware that runs on the iCE40 FPGA, see [Gateware Architecture](#5). For information about the Python software that communicates with this firmware over USB, see [Hardware Assembly and Communication](#4.3).

**Sources**: [firmware/main.c:1-1056](), [firmware/glasgow.h:1-196]()

---

## Firmware Architecture Overview

```mermaid
graph TB
    subgraph "Host Computer"
        Python["Python Software<br/>HardwareAssembly"]
    end
    
    subgraph "FX2 Microcontroller - firmware/main.c"
        USB["USB Stack<br/>usb_device<br/>usb_configs<br/>usb_descriptor_set"]
        MainLoop["Main Event Loop<br/>main()"]
        SetupHandler["Setup Request Handler<br/>handle_pending_usb_setup()"]
        AlertHandler["Alert Handler<br/>handle_pending_alert()"]
        
        MainLoop --> SetupHandler
        MainLoop --> AlertHandler
    end
    
    subgraph "Peripheral Control APIs"
        FPGAAPI["FPGA API<br/>fpga_init()<br/>fpga_reset()<br/>fpga_load()<br/>fpga_start()"]
        DACAPI["DAC/LDO API<br/>iobuf_set_voltage()<br/>iobuf_enable()"]
        ADCAPI["ADC API<br/>iobuf_measure_voltage_*()<br/>iobuf_poll_alert_*()"]
        PULLAPI["Pull API<br/>iobuf_set_pull()"]
    end
    
    subgraph "I2C Bus (400 kHz)"
        EEPROM_FX2["FX2 EEPROM<br/>I2C_ADDR_FX2_MEM<br/>Config + Bitstream"]
        EEPROM_ICE["FPGA EEPROM<br/>I2C_ADDR_ICE_MEM<br/>Bitstream"]
        DAC_A["DAC Port A<br/>I2C_ADDR_IOA_DAC_*"]
        DAC_B["DAC Port B<br/>I2C_ADDR_IOB_DAC"]
        ADC_A["ADC Port A<br/>INA233/ADC081C"]
        ADC_B["ADC Port B<br/>INA233/ADC081C"]
        FPGA_I2C["FPGA I2C Target<br/>I2C_ADDR_FPGA<br/>Register Access"]
        PULL_A["Pull Resistors A<br/>I2C_ADDR_IOA_PULL"]
        PULL_B["Pull Resistors B<br/>I2C_ADDR_IOB_PULL"]
    end
    
    subgraph "FPGA"
        FPGACore["iCE40 FPGA<br/>Configuration Pins"]
        FPGAReg["Register Interface"]
    end
    
    subgraph "Hardware Control"
        LEDs["Status LEDs<br/>IO_LED_FX2<br/>IO_LED_ICE<br/>IO_LED_ACT<br/>IO_LED_ERR"]
        LDOs["LDO Enable Pins<br/>IO_ENVA<br/>IO_ENVB"]
        AlertPin["Alert Pin<br/>IO_ALERT_N<br/>INT0 Interrupt"]
    end
    
    Python <-->|"USB Bulk & Control<br/>Transfers"| USB
    USB --> MainLoop
    SetupHandler --> FPGAAPI
    SetupHandler --> DACAPI
    SetupHandler --> ADCAPI
    SetupHandler --> PULLAPI
    
    FPGAAPI <-->|"I2C + SPI<br/>Configuration"| EEPROM_FX2
    FPGAAPI <-->|"I2C + SPI<br/>Configuration"| EEPROM_ICE
    FPGAAPI -->|"SPI + Control Pins"| FPGACore
    FPGAAPI <-->|"I2C"| FPGA_I2C
    
    DACAPI <-->|"I2C"| DAC_A
    DACAPI <-->|"I2C"| DAC_B
    DACAPI --> LDOs
    
    ADCAPI <-->|"I2C"| ADC_A
    ADCAPI <-->|"I2C"| ADC_B
    
    PULLAPI <-->|"I2C"| PULL_A
    PULLAPI <-->|"I2C"| PULL_B
    
    AlertPin -.->|"Interrupt"| AlertHandler
    ADC_A -.->|"~ALERT"| AlertPin
    ADC_B -.->|"~ALERT"| AlertPin
    
    AlertHandler --> DACAPI
    
    MainLoop --> LEDs
    FPGAAPI --> LEDs
    
    FPGACore <--> FPGAReg
    FPGA_I2C <--> FPGAReg
```

**Diagram: Firmware Architecture and Component Relationships**

The firmware operates as a USB device implementing a vendor-specific interface. It services USB control requests synchronously in the main loop while managing I2C peripherals and monitoring voltage alerts through interrupt-driven mechanisms. The design prioritizes safety: voltage alerts trigger immediate hardware shutdown via interrupt handlers.

**Sources**: [firmware/main.c:1-1056](), [firmware/glasgow.h:1-196](), [firmware/fpga.c:1-223](), [firmware/dac_ldo.c:1-174]()

---

## USB Device Implementation

### USB Descriptors and Configurations

The firmware implements a USB 2.0 High-Speed device with vendor-specific class. It presents two alternate configurations to support different streaming scenarios:

| Configuration | Interfaces | Endpoints | Use Case |
|--------------|------------|-----------|----------|
| **Config 1** (4-pipe) | 4 interfaces, each with alt 0 (disabled) and alt 1 (enabled) | EP2OUT, EP4OUT, EP6IN, EP8IN | Full duplex with analyzer |
| **Config 2** (2-pipe) | 2 interfaces, each with alt 0 (disabled) and alt 1 (enabled) | EP2OUT, EP6IN | Basic bidirectional streaming |

```mermaid
graph TB
    subgraph "USB Device Structure - main.c:20-184"
        Device["usb_device<br/>VID: 0x20b7 (QIHW)<br/>PID: 0x9db1 (Glasgow)<br/>bcdDevice: API_LEVEL << 8 | HW_REV"]
        
        Config1["usb_config_4_pipes<br/>bConfigurationValue: 1<br/>4 Interfaces"]
        Config2["usb_config_2_pipes<br/>bConfigurationValue: 2<br/>2 Interfaces"]
        
        Device --> Config1
        Device --> Config2
        
        Config1 --> IF0_4P["Interface 0<br/>Alt 0: Disabled<br/>Alt 1: EP2OUT"]
        Config1 --> IF1_4P["Interface 1<br/>Alt 0: Disabled<br/>Alt 1: EP4OUT"]
        Config1 --> IF2_4P["Interface 2<br/>Alt 0: Disabled<br/>Alt 1: EP6IN"]
        Config1 --> IF3_4P["Interface 3<br/>Alt 0: Disabled<br/>Alt 1: EP8IN"]
        
        Config2 --> IF0_2P["Interface 0<br/>Alt 0: Disabled<br/>Alt 1: EP2OUT"]
        Config2 --> IF1_2P["Interface 1<br/>Alt 0: Disabled<br/>Alt 1: EP6IN"]
    end
    
    subgraph "Endpoint Properties - main.c:78-96"
        EP2["EP2OUT<br/>Bulk, 512 bytes"]
        EP4["EP4OUT<br/>Bulk, 512 bytes"]
        EP6["EP6IN<br/>Bulk, 512 bytes"]
        EP8["EP8IN<br/>Bulk, 512 bytes"]
    end
    
    IF0_4P -.-> EP2
    IF1_4P -.-> EP4
    IF2_4P -.-> EP6
    IF3_4P -.-> EP8
    
    IF0_2P -.-> EP2
    IF1_2P -.-> EP6
```

**Diagram: USB Descriptor Hierarchy**

The device descriptor's `bcdDevice` field encodes both the firmware API level (high byte) and hardware revision (low byte), allowing software to detect compatibility. Serial numbers follow the format `XX-XXXXXXXXXXXXXXXX` where the first two characters indicate hardware revision (e.g., `C3` for revC3).

**Sources**: [firmware/main.c:20-184](), [firmware/glasgow.h:12-32]()

### Vendor Command Interface

The firmware implements 16 vendor-specific USB control requests for device configuration and data access:

| Request | Code | Direction | Purpose |
|---------|------|-----------|---------|
| `USB_REQ_EEPROM` | 0x10 | IN/OUT | Read/write EEPROM (FX2, FPGA, bitstream tail) |
| `USB_REQ_FPGA_CFG` | 0x11 | OUT | Download FPGA bitstream chunks |
| `USB_REQ_STATUS` | 0x12 | IN | Read status register (error, FPGA ready, alert) |
| `USB_REQ_REGISTER` | 0x13 | IN/OUT | Access FPGA registers via I2C |
| `USB_REQ_IO_VOLT` | 0x14 | IN/OUT | Set/get port voltage (DAC control) |
| `USB_REQ_SENSE_VOLT` | 0x15 | IN | Measure actual port voltage (ADC) |
| `USB_REQ_ALERT_VOLT` | 0x16 | IN/OUT | Set/get voltage alert thresholds |
| `USB_REQ_POLL_ALERT` | 0x17 | IN | Check which ports triggered alerts |
| `USB_REQ_BITSTREAM_ID` | 0x18 | IN/OUT | Get/set bitstream identifier |
| `USB_REQ_IOBUF_ENABLE` | 0x19 | OUT | Enable/disable I/O buffers (revAB only) |
| `USB_REQ_LIMIT_VOLT` | 0x1A | IN/OUT | Set/get voltage limits (safety) |
| `USB_REQ_PULL` | 0x1B | IN/OUT | Configure pull resistors (revC0+) |
| `USB_REQ_TEST_LEDS` | 0x1C | OUT | Enter LED test mode |

```mermaid
sequenceDiagram
    participant Host as "Host Software"
    participant USB as "USB Stack"
    participant Handler as "handle_pending_usb_setup()"
    participant I2C as "I2C Bus"
    participant HW as "Hardware"
    
    Note over Host,HW: Example: Set Port A Voltage to 3.3V
    
    Host->>USB: Control OUT<br/>USB_REQ_IO_VOLT<br/>wIndex=IO_BUF_A<br/>wValue=0, wLength=2<br/>Data: [3300 mV]
    USB->>Handler: pending_setup = true
    Handler->>Handler: Check wIndex mask
    Handler->>Handler: Verify <= voltage_limit
    Handler->>Handler: Calculate DAC code word
    Handler->>I2C: Write to I2C_ADDR_IOA_DAC
    Handler->>HW: Set IO_ENVA = 1 (enable LDO)
    Handler->>USB: ACK_EP0()
    USB-->>Host: Success
    
    Note over Host,HW: Example: Read FPGA Register
    
    Host->>USB: Control IN<br/>USB_REQ_REGISTER<br/>wValue=0x01 (FPGA_REG_PIPE_RST)<br/>wLength=1
    USB->>Handler: pending_setup = true
    Handler->>Handler: fpga_reg_select(0x01)
    Handler->>I2C: I2C START<br/>addr=I2C_ADDR_FPGA<br/>write reg address
    Handler->>I2C: I2C RESTART<br/>read 1 byte
    Handler->>Handler: fpga_reg_read(EP0BUF, 1)
    Handler->>USB: SETUP_EP0_IN_BUF(1)
    USB-->>Host: Register value
    
    Note over Host,HW: Example: Alert Triggered
    
    HW->>Handler: INT0 interrupt<br/>IO_ALERT_N asserted
    Handler->>Handler: isr_IE0()<br/>armed_alert = false
    Handler->>Handler: handle_pending_alert()
    Handler->>I2C: Poll ADCs for alert status
    Handler->>Handler: iobuf_set_voltage(mask, 0)
    Handler->>HW: Disable LDO(s)
    Handler->>Handler: status |= ST_ALERT
    Handler->>HW: IO_LED_ERR = 1
```

**Diagram: Vendor Command Processing Flow**

The `handle_pending_usb_setup()` function at [firmware/main.c:443-871]() implements a large switch statement processing these requests. The `pending_setup` flag synchronizes between the USB interrupt handler and the main loop, allowing time-consuming operations (like EEPROM writes) to execute without blocking interrupts.

**Sources**: [firmware/main.c:301-326](), [firmware/main.c:377-384](), [firmware/main.c:443-871]()

---

## Main Event Loop and Initialization

### Initialization Sequence

```mermaid
graph TB
    Start["main() Entry"] --> ClockConfig["Configure CPU<br/>CPUCS = CLKOE|CLKSPD1<br/>48 MHz, CLKOUT enabled"]
    ClockConfig --> I2CSpeed["Set I2C Speed<br/>I2CTL = 400KHZ"]
    I2CSpeed --> ConfigInit["config_init()<br/>Load glasgow_config<br/>from EEPROM"]
    ConfigInit --> DescInit["descriptors_init()<br/>Populate USB strings<br/>Set bcdDevice"]
    DescInit --> DACInit["iobuf_init_dac_ldo()<br/>Configure DAC pins<br/>Enable buffers (revAB)"]
    DACInit --> ADCCheck{"Hardware<br/>Revision?"}
    
    ADCCheck -->|"revC2+"| ADCInitNew["iobuf_init_adc_ina233()<br/>Configure INA233 ADCs<br/>Mask all alerts"]
    ADCCheck -->|"Earlier"| ADCInitOld["iobuf_init_adc_adc081c()<br/>Configure ADC081C<br/>Set up INT0 interrupt"]
    
    ADCInitNew --> FPGAInit
    ADCInitOld --> FPGAInit["fpga_init()<br/>Set up FPGA control pins"]
    
    FPGAInit --> FIFOInit["fifo_init()<br/>Configure FX2 FIFOs<br/>Disable EP1IN/OUT"]
    FIFOInit --> LEDInit["Configure LEDs<br/>OED setup<br/>IO_LED_FX2 = 1"]
    LEDInit --> TimerInit["Setup Timer 2<br/>For ACT LED pulsing"]
    TimerInit --> EPIntr["Enable EP interrupts<br/>For ACT LED trigger"]
    EPIntr --> AlertArm["Arm alert interrupt<br/>armed_alert = true<br/>EX0 = true"]
    AlertArm --> BitstreamCheck{"Bitstream in<br/>EEPROM?"}
    
    BitstreamCheck -->|"Yes<br/>size > 0"| LoadBS["Load bitstream<br/>from EEPROM<br/>fpga_reset()<br/>fpga_load() chunks<br/>fpga_start()"]
    BitstreamCheck -->|"No"| USBInit
    LoadBS --> USBInit["usb_init(reconnect=true)<br/>Enumerate on USB"]
    
    USBInit --> MainLoop["Enter Main Loop"]
```

**Diagram: Firmware Initialization Flow**

The `config_init()` function at [firmware/main.c:233-258]() loads the `glasgow_config` structure from EEPROM. This contains critical device information including hardware revision, serial number, voltage limits, and bitstream size. If the configuration is corrupted (indicated by an invalid load command at address 0), it loads safe defaults to prevent the device from hanging during enumeration.

**Sources**: [firmware/main.c:940-1025](), [firmware/main.c:233-258](), [firmware/main.c:265-299]()

### Main Event Loop Structure

```mermaid
graph LR
    Loop["while(1)"] --> CheckSetup{"pending_setup?"}
    CheckSetup -->|"Yes"| HandleSetup["handle_pending_usb_setup()"]
    CheckSetup -->|"No"| CheckAlert
    HandleSetup --> CheckAlert
    
    CheckAlert{"!armed_alert?"}
    CheckAlert -->|"Yes"| HandleAlert["handle_pending_alert()"]
    CheckAlert -->|"No"| CheckAddr
    HandleAlert --> CheckAddr
    
    CheckAddr{"test_leds?"}
    CheckAddr -->|"No"| AddrCheck{"FNADDR == 0?"}
    CheckAddr -->|"Yes"| Loop
    
    AddrCheck -->|"Yes<br/>Not enumerated"| Breathe["Breathe FX2 LED<br/>Based on USB frame counter"]
    AddrCheck -->|"No<br/>Enumerated"| Solid["FX2 LED solid on"]
    
    Breathe --> Loop
    Solid --> Loop
```

**Diagram: Main Event Loop Logic**

The main loop at [firmware/main.c:1027-1054]() processes two types of deferred work: USB setup requests and voltage alerts. Both are triggered by interrupts but processed in the main loop to avoid blocking interrupt handlers. The loop also implements a helpful diagnostic: if the device hasn't been assigned a USB address (`FNADDR == 0`), it slowly "breathes" the FX2 LED to indicate a potential power-only USB cable issue.

**Sources**: [firmware/main.c:1027-1054](), [firmware/main.c:370-384]()

---

## I2C Peripheral Management

The firmware communicates with multiple I2C devices at 400 kHz using the libfx2 I2C primitives. All I2C addresses are 7-bit unshifted values defined in [firmware/glasgow.h:77-91]().

### I2C Device Map

| Device | Address | Purpose | Revisions |
|--------|---------|---------|-----------|
| `I2C_ADDR_FX2_MEM` (0x51) | 0b1010001 | FX2 EEPROM: config, bitstream tail | All |
| `I2C_ADDR_ICE_MEM` (0x52) | 0b1010010 | FPGA bitstream EEPROM | All |
| `I2C_ADDR_ICE_MEM + 1` (0x53) | 0b1010011 | FPGA bitstream EEPROM (upper half) | All |
| `I2C_ADDR_IOA_DAC_REVBC12` (0x0C) | 0b0001100 | Port A DAC | revB, revC1-C2 |
| `I2C_ADDR_IOA_DAC_REVC3` (0x0E) | 0b0001110 | Port A DAC | revC3 |
| `I2C_ADDR_IOB_DAC` (0x0D) | 0b0001101 | Port B DAC | All |
| `I2C_ADDR_ALL_DAC` (0x48) | 0b1001000 | Broadcast address for both DACs | All |
| `I2C_ADDR_IOA_ADC_ADC081C` (0x54) | 0b1010100 | Port A voltage monitor | revA-C1 |
| `I2C_ADDR_IOB_ADC_ADC081C` (0x55) | 0b1010101 | Port B voltage monitor | revA-C1 |
| `I2C_ADDR_IOA_ADC_INA233` (0x40) | 0b1000000 | Port A power monitor | revC2+ |
| `I2C_ADDR_IOB_ADC_INA233` (0x41) | 0b1000001 | Port B power monitor | revC2+ |
| `I2C_ADDR_IOA_PULL` (0x20) | 0b0100000 | Port A pull resistors | revC0+ |
| `I2C_ADDR_IOB_PULL` (0x21) | 0b0100001 | Port B pull resistors | revC0+ |
| `I2C_ADDR_FPGA` (0x08) | 0b0001000 | FPGA I2C target (register access) | All |

### Utility Functions for Register Access

The firmware provides two helper functions at [firmware/util.c:5-42]() for standardized I2C register read/write operations:

```c
bool i2c_reg8_read(uint8_t addr, uint8_t reg, 
                   __pdata uint8_t *value, uint8_t length);
bool i2c_reg8_write(uint8_t addr, uint8_t reg,
                    __pdata const uint8_t *value, uint8_t length);
```

These functions handle the common pattern of writing a register address followed by reading or writing data, with proper I2C START/STOP conditions. The `length = 0` case in `i2c_reg8_write()` supports "send byte" commands per PMBus specification, used for commands like `INA233_REG_RESTORE_DEFAULT_ALL`.

**Sources**: [firmware/util.c:5-42](), [firmware/glasgow.h:77-91]()

---

## FPGA Management

### FPGA Control Interface

```mermaid
graph TB
    subgraph "FPGA API - fpga.c"
        Init["fpga_init()<br/>Configure control pins<br/>Read initial CDONE status"]
        Reset["fpga_reset()<br/>1. Disable Vio (revC)<br/>2. Assert CRESET<br/>3. Enable SPI pins<br/>4. Wait 1200 µs"]
        Load["fpga_load(data, len)<br/>Shift bitstream via SPI<br/>6 MHz SCLK"]
        Start["fpga_start()<br/>1. Clock 49 extra cycles<br/>2. Enable IFCONFIG<br/>3. Check CDONE"]
        RegSel["fpga_reg_select(addr)<br/>I2C write register address"]
        RegRd["fpga_reg_read(buf, len)<br/>I2C read register value"]
        RegWr["fpga_reg_write(buf, len)<br/>I2C write register value"]
        PipeRst["fpga_pipe_rst(set, clr)<br/>Control pipe reset register"]
    end
    
    subgraph "Hardware Signals"
        CRESET["CRESET Pin<br/>PINA_CRESET_N_REVC (revC)<br/>PIND_CRESET_N_REVAB (revAB)"]
        CDONE["CDONE Pin<br/>PINA_CDONE<br/>Config complete indicator"]
        SPI["SPI Pins<br/>PINB_SCK<br/>PINB_SS_N<br/>PINB_SI"]
        I2C_FPGA["I2C to FPGA<br/>I2C_ADDR_FPGA<br/>Register access"]
        LED_ICE["ICE LED<br/>PIND_LED_ICE<br/>Indicates FPGA ready"]
    end
    
    Init --> CDONE
    Init --> LED_ICE
    
    Reset --> CRESET
    Reset --> SPI
    
    Load --> SPI
    
    Start --> CDONE
    Start --> LED_ICE
    
    RegSel --> I2C_FPGA
    RegRd --> I2C_FPGA
    RegWr --> I2C_FPGA
    PipeRst --> RegSel
    PipeRst --> RegWr
```

**Diagram: FPGA Control Functions and Hardware Interface**

### Configuration Loading Sequence

The FPGA configuration process at [firmware/fpga.c:26-163]() follows the iCE40 SPI slave configuration protocol:

1. **Reset Phase** (`fpga_reset()`):
   - On revC, disable voltage outputs first to prevent damage from FPGA pull-ups (wait 250ms for discharge)
   - Assert CRESET_N low for 1 µs minimum
   - Deassert CRESET_N and wait 1200 µs for FPGA initialization (HX8K requirement)
   - Disable FIFO bus to prevent spurious data
   - Enable SPI pins (SCK, SS_N, SI) as outputs

2. **Loading Phase** (`fpga_load()`):
   - Bitstream transferred in chunks via bit-banged SPI at ~6 MHz
   - Assembly code at [firmware/fpga.c:96-126]() uses autopointer for efficient buffer traversal
   - Each bit takes 8 CPU cycles (2c each for: clear SCK, load bit to C, move to SI, set SCK)

3. **Startup Phase** (`fpga_start()`):
   - Clock an additional 49 cycles to complete configuration
   - Tristate SPI pins (FPGA may drive them now)
   - Enable FX2-FPGA interface clock and FIFO bus via `IFCONFIG`
   - Check CDONE signal to verify successful configuration
   - Initialize pipe reset register shadow to 0b1111

The firmware can automatically load a bitstream from EEPROM on boot if `glasgow_config.bitstream_size > 0`. This spans up to three I2C address spaces: the main FPGA EEPROM (`I2C_ADDR_ICE_MEM`, 64KB), its upper bank (`I2C_ADDR_ICE_MEM + 1`, 64KB), and a tail region in the FX2 EEPROM at 0x7000 to accommodate the HX8K's ~135KB bitstream size.

**Sources**: [firmware/fpga.c:8-163](), [firmware/main.c:983-1022]()

### FPGA Register Access

Register access uses the FPGA's I2C target interface at address `I2C_ADDR_FPGA` (0x08):

```mermaid
sequenceDiagram
    participant FW as "Firmware"
    participant I2C as "I2C Bus"
    participant FPGA as "FPGA I2C Target"
    participant Reg as "Register File"
    
    Note over FW,Reg: Write Operation
    FW->>FW: fpga_reg_select(0x01)
    FW->>I2C: START + addr(0x08) + W
    FW->>I2C: Write reg address (0x01)
    I2C->>FPGA: Register pointer = 0x01
    FW->>FW: fpga_reg_write(data, len)
    FW->>I2C: Write data bytes
    I2C->>FPGA: Data bytes
    FPGA->>Reg: Write to register 0x01
    FW->>I2C: STOP
    
    Note over FW,Reg: Read Operation
    FW->>FW: fpga_reg_select(0x00)
    FW->>I2C: START + addr(0x08) + W
    FW->>I2C: Write reg address (0x00)
    I2C->>FPGA: Register pointer = 0x00
    FW->>FW: fpga_reg_read(buf, len)
    FW->>I2C: START + addr(0x08) + R
    FPGA->>Reg: Read from register 0x00
    Reg->>FPGA: Register value
    FPGA->>I2C: Data bytes
    I2C->>FW: Data bytes
    FW->>I2C: STOP
```

**Diagram: FPGA Register Access Protocol**

Two registers are currently defined at [firmware/glasgow.h:104-108]():
- `FPGA_REG_HEALTH (0x00)`: Reserved for health monitoring
- `FPGA_REG_PIPE_RST (0x01)`: Controls pipe reset state (4 bits, one per endpoint pair)

The `fpga_pipe_rst()` function at [firmware/fpga.c:201-222]() maintains a shadow register to enable atomic set/clear operations without read-modify-write cycles, critical during USB interface state changes.

**Sources**: [firmware/fpga.c:165-222](), [firmware/glasgow.h:104-108]()

---

## Voltage Management System

### DAC Control and LDO Management

The voltage output system uses I2C DACs (MCP4728 or similar) to control adjustable LDOs:

```mermaid
graph TB
    subgraph "Voltage Control Flow - dac_ldo.c"
        SetReq["iobuf_set_voltage(mask, millivolts)"]
        CheckLimit["Check against<br/>voltage_limit[0/1]"]
        CalcCode["Calculate DAC code<br/>code = 254<<4 - ((mV-1650)>>4)*269>>4"]
        SelectDAC["Select DAC address<br/>based on mask"]
        WriteI2C["I2C write to DAC"]
        EnableLDO["Set IO_ENVA/IO_ENVB"]
        
        SetReq --> CheckLimit
        CheckLimit -->|"Valid"| CalcCode
        CheckLimit -->|"Exceeds limit"| ReturnFalse["Return false"]
        CalcCode --> SelectDAC
        SelectDAC --> WriteI2C
        WriteI2C --> EnableLDO
    end
    
    subgraph "DAC Addressing"
        MaskA["IO_BUF_A (0x01)"]
        MaskB["IO_BUF_B (0x02)"]
        MaskAll["IO_BUF_ALL (0x03)"]
        
        MaskA --> DACA["I2C_ADDR_IOA_DAC_*<br/>Port A DAC"]
        MaskB --> DACB["I2C_ADDR_IOB_DAC<br/>Port B DAC"]
        MaskAll --> DACBcast["I2C_ADDR_ALL_DAC<br/>Broadcast address"]
    end
    
    subgraph "LDO Control - Hardware"
        LDO_A["LDO A Enable<br/>IO_ENVA (PIND_ENVA)"]
        LDO_B["LDO B Enable<br/>IO_ENVB (PIND_ENVB)"]
    end
    
    DACA -.-> LDO_A
    DACB -.-> LDO_B
    DACBcast -.-> LDO_A
    DACBcast -.-> LDO_B
```

**Diagram: Voltage Setting Architecture**

The voltage formula at [firmware/dac_ldo.c:82-83]() implements the transfer function:
```
DAC_code = (254 << 4) - (((millivolts - 1650) >> 4) * 269) >> 4
```

This maps voltages linearly from 1650 mV to 5500 mV across the 12-bit DAC range with a slope of -15.2 mV/LSB. The DAC outputs control adjustable LDOs that provide the actual port voltages.

The `iobuf_set_voltage_limit()` function at [firmware/dac_ldo.c:136-173]() implements a safety mechanism: it first reduces the current voltage if it exceeds the new limit, then stores the limit in `glasgow_config.voltage_limit[]`, which is persisted to EEPROM. This prevents accidentally applying dangerous voltages to sensitive devices.

**Sources**: [firmware/dac_ldo.c:56-134](), [firmware/dac_ldo.c:136-173]()

### ADC Voltage Monitoring

Two ADC implementations exist for different hardware revisions:

#### ADC081C (revA through revC1)

```mermaid
graph TB
    subgraph "ADC081C Interface - adc_adc081c.c"
        Init081["iobuf_init_adc_adc081c()<br/>Enable INT0 level interrupt"]
        Measure081["iobuf_measure_voltage_adc081c()<br/>Read ADC081_REG_CONV_RESULT"]
        SetAlert081["iobuf_set_alert_adc081c()<br/>Configure LOW/HIGH_LIMIT<br/>Enable ALERT_PIN_EN"]
        PollAlert081["iobuf_poll_alert_adc081c()<br/>Read ALERT_STATUS<br/>Clear/re-arm alert"]
    end
    
    subgraph "Alert Mechanism"
        AlertPin081["IO_ALERT_N pin<br/>Active low<br/>OR of both ADCs"]
        INT0["INT0 Interrupt<br/>Level triggered"]
        MainLoop081["Main loop checks<br/>!armed_alert"]
    end
    
    subgraph "ADC081C Registers"
        ConvRes["0x0: CONV_RESULT<br/>12-bit voltage reading"]
        AlertStat["0x1: ALERT_STATUS<br/>UNDER/OVER_RANGE bits"]
        Config["0x2: CONFIGURATION<br/>Alert enable, sample rate"]
        LowLim["0x3: LOW_LIMIT<br/>Under-voltage threshold"]
        HighLim["0x4: HIGH_LIMIT<br/>Over-voltage threshold"]
    end
    
    SetAlert081 --> LowLim
    SetAlert081 --> HighLim
    SetAlert081 --> Config
    
    AlertPin081 --> INT0
    INT0 -.->|"Sets armed_alert=false"| MainLoop081
    MainLoop081 --> PollAlert081
    PollAlert081 --> AlertStat
```

**Diagram: ADC081C Monitoring System**

The ADC081C uses an 8-bit resolution with a 6.6V reference range. The conversion formula at [firmware/adc_adc081c.c:44-50]() is:
```
millivolts = (code_word >> 4) * 259 / 10
// Where code_word is 12-bit with only upper 8 bits significant
```

Alert hysteresis is fixed by the ADC's internal `ADC081_REG_HYSTERESIS` register.

**Sources**: [firmware/adc_adc081c.c:1-183]()

#### INA233 (revC2 and later)

```mermaid
graph TB
    subgraph "INA233 Interface - adc_ina233.c"
        InitINA["iobuf_init_adc_ina233()<br/>Reset both INA233s<br/>Mask all alerts<br/>Clear status cache"]
        ResetINA["iobuf_reset_ina233(addr)<br/>RESTORE_DEFAULT_ALL<br/>Set MFR_ALERT_MASK=0xFF"]
        MeasureINA["iobuf_measure_voltage_ina233()<br/>Read INA233_REG_READ_VIN"]
        SetAlertINA["iobuf_set_alert_ina233()<br/>Set VIN_UV/OV_WARN_LIMIT<br/>Unmask alert bits<br/>CLEAR_FAULTS"]
        PollINA["iobuf_poll_alert_ina233()<br/>Read STATUS_MFR_SPECIFIC<br/>Update status_cache"]
        ClearINA["iobuf_clear_alert_ina233()<br/>Read current limits<br/>Reset INA233<br/>Restore limits"]
    end
    
    subgraph "INA233 Status Cache"
        Cache["ina233_status_cache[2]<br/>Firmware-maintained<br/>Survives INA233 reset"]
        ReadCache["iobuf_read_alert_cache_ina233()<br/>Return cached status<br/>No I2C access"]
    end
    
    subgraph "Alert Handling Difference"
        HWDisable["On revC2+<br/>~ALERT disables Vreg<br/>in hardware"]
        NeedReset["Must reset INA233<br/>to clear ~ALERT<br/>Not just CLEAR_FAULTS"]
    end
    
    InitINA --> ResetINA
    SetAlertINA -.->|"Configures"| MeasureINA
    
    PollINA --> Cache
    Cache --> ReadCache
    
    ClearINA --> ResetINA
    
    HWDisable -.-> NeedReset
    NeedReset -.-> ClearINA
```

**Diagram: INA233 Monitoring System**

The INA233 provides 16-bit voltage measurements with 1.25 mV/LSB resolution (40.96V full scale). The conversion at [firmware/adc_ina233.c:79-86]() is:
```
millivolts = (code_dword * 5) / 4
// Where code_dword is 16-bit LSB-first
```

The INA233 implementation has a critical architectural difference: clearing the `~ALERT` line requires a full `RESTORE_DEFAULT_ALL` command, not just `CLEAR_FAULTS`. This necessitates the `ina233_status_cache` array at [firmware/adc_ina233.c:35]() to preserve alert information across resets. The sequence is:
1. `iobuf_poll_alert_ina233()` reads and caches status
2. Firmware disables LDO
3. `iobuf_clear_alert_ina233()` resets INA233 (clears `~ALERT`)
4. Restore alert limits from saved values

On revC2+, the `~ALERT` line directly disables the LDO in hardware (see hardware schematic), providing a failsafe even if firmware is unresponsive.

**Sources**: [firmware/adc_ina233.c:1-275]()

### Alert Interrupt Handling

```mermaid
sequenceDiagram
    participant ADC as "INA233/ADC081C"
    participant Pin as "IO_ALERT_N Pin"
    participant ISR as "isr_IE0()"
    participant Main as "main() loop"
    participant Handler as "handle_pending_alert()"
    participant DAC as "DAC/LDO"
    participant Status as "Status Register"
    participant LED as "ERR LED"
    
    Note over ADC,LED: Normal Operation
    ADC->>ADC: Voltage exceeds threshold
    ADC->>Pin: Pull ~ALERT low
    Pin->>ISR: INT0 interrupt triggered
    ISR->>ISR: armed_alert = false<br/>(Disable interrupt)
    
    Note over Main,Handler: Main Loop Processing
    Main->>Main: Check !armed_alert
    Main->>Handler: handle_pending_alert()
    Handler->>Status: status |= ST_ALERT
    Handler->>LED: IO_LED_ERR = 1
    Handler->>ADC: Poll for alert source<br/>iobuf_poll_alert_*()
    ADC-->>Handler: mask (which ports)
    
    Note over Handler,DAC: Emergency Shutdown
    Handler->>Handler: millivolts = 0
    Handler->>DAC: iobuf_set_voltage(mask, 0)
    DAC->>DAC: Disable LDO(s) immediately
    
    Note over Handler,Pin: Clear Alert Line
    Handler->>ADC: iobuf_clear_alert_*(mask)
    ADC->>Pin: Release ~ALERT high
    Pin->>ISR: Line goes high
    Handler->>ISR: armed_alert = true<br/>(Re-enable interrupt)
    
    Note over Main,LED: Host Polling
    Main->>Status: Read USB_REQ_STATUS
    Status-->>Main: ST_ALERT bit set
    Main->>LED: Check USB_REQ_POLL_ALERT
    LED-->>Main: Affected port mask
    LED->>Status: status &= ~ST_ALERT
    LED->>LED: IO_LED_ERR = 0
```

**Diagram: Voltage Alert Handling Flow**

The interrupt service routine `isr_IE0()` at [firmware/main.c:878-882]() is deliberately minimal: it only disables the interrupt by clearing `armed_alert` (which aliases to `EX0`). This prevents interrupt storms from the level-triggered `~ALERT` line. All actual processing occurs in `handle_pending_alert()` at [firmware/main.c:884-914](), which:

1. Sets `ST_ALERT` status bit and lights ERR LED
2. Polls ADCs to determine which ports triggered
3. **Immediately disables voltage** to those ports (safety critical)
4. Clears the `~ALERT` line (device-specific method)
5. Re-enables the interrupt (`armed_alert = true`)

The status bit is cleared when the host reads `USB_REQ_STATUS`, and the cached alert information is cleared when the host reads `USB_REQ_POLL_ALERT`. This self-clearing latch design provides fast error indication (LED lights immediately) without blocking USB control transfers with timeouts.

**Sources**: [firmware/main.c:878-914](), [firmware/main.c:328-368]()

---

## Configuration Storage

The `glasgow_config` structure at [firmware/glasgow.h:125-133]() occupies the last 64 bytes of FX2 SRAM (0x3FC0-0x3FFF) and is mirrored in EEPROM at offset 8+4:

```c
struct glasgow_config {
  uint8_t   revision;                              // +0: Hardware revision byte
  char      serial[16];                            // +1: Serial number ASCII
  uint32_t  bitstream_size;                        // +17: Size of FPGA bitstream
  char      bitstream_id[16];                      // +21: Current bitstream identifier
  uint16_t  voltage_limit[2];                      // +37: Port A/B voltage limits (mV)
  char      manufacturer[22];                      // +41: Manufacturer string override
  uint8_t   flags;                                 // +63: Configuration flags
};
```

| Offset | Field | Size | Purpose |
|--------|-------|------|---------|
| 0 | `revision` | 1 | Hardware revision (e.g., `0x33` = revC3) |
| 1 | `serial` | 16 | Serial number (16 hex digits) |
| 17 | `bitstream_size` | 4 | Size of bitstream in EEPROM (0 = none) |
| 21 | `bitstream_id` | 16 | Identifier of loaded bitstream |
| 37 | `voltage_limit` | 4 | Maximum allowed voltage per port (mV) |
| 41 | `manufacturer` | 22 | Custom manufacturer string (optional) |
| 63 | `flags` | 1 | `CONFIG_FLAG_MODIFIED_DESIGN` (0x01) |

The EEPROM layout uses three distinct load mechanisms detected by the byte at address 0:
- **0xC2**: C2 load with firmware - automatically loads config at offset 8+4
- **0xC0**: C0 load factory-programmed - requires explicit config load
- **0xFF** or other: Invalid/blank - loads safe defaults

The `bitstream_id` field is volatile (not stored in EEPROM) and is set by the host when completing a bitstream download via `USB_REQ_BITSTREAM_ID`. This allows software to verify the currently-loaded gateware matches expectations.

The `voltage_limit` fields are written back to EEPROM at [firmware/main.c:764-771]() when modified via `USB_REQ_LIMIT_VOLT`, using a 64-byte page write operation with 5ms timeout. These limits are enforced in `iobuf_set_voltage()` at [firmware/dac_ldo.c:67-68]() for all voltage set operations.

**Sources**: [firmware/glasgow.h:125-133](), [firmware/main.c:233-258](), [firmware/main.c:746-775]()

---

## Status Register and LED Control

### Status Register Bits

The 8-bit status register at [firmware/main.c:345]() provides device state to the host:

| Bit | Name | Meaning |
|-----|------|---------|
| 0 | `ST_ERROR` | Error condition occurred (self-clearing on read) |
| 1 | `ST_FPGA_RDY` | FPGA configuration complete (`CDONE` asserted) |
| 2 | `ST_ALERT` | Voltage alert triggered (self-clearing on poll) |

The `ST_ERROR` bit uses a self-clearing latch pattern: when an error occurs (e.g., I2C communication failure), `latch_status_bit(ST_ERROR)` sets the bit and lights the ERR LED. When the host reads `USB_REQ_STATUS`, `reset_status_bit(ST_ERROR)` clears the bit and turns off the LED. This provides immediate visual feedback while avoiding USB timeouts from stalled transfers.

### LED Functions

Four LEDs indicate device state:

| LED | Signal | Purpose |
|-----|--------|---------|
| **FX2** | `IO_LED_FX2` | USB enumeration status |
| **ICE** | `IO_LED_ICE` | FPGA configuration status (follows `CDONE`) |
| **ACT** | `IO_LED_ACT` | USB activity indicator |
| **ERR** | `IO_LED_ERR` | Error or alert condition |

The FX2 LED implements a "breathing" pattern at [firmware/main.c:1040-1048]() when the device lacks a USB address (`FNADDR == 0`), indicating potential power-only cable issues:
```c
switch (USBFRAMEH >> 1) {
  case 0b00: IO_LED_FX2 = 1; break;  // On
  case 0b10: IO_LED_FX2 = 0; break;  // Off
  case 0b01:
  case 0b11: IO_LED_FX2 ^= 1; break; // Toggle
}
```

The ACT LED pulses on any endpoint activity using Timer 2. Each USB transaction triggers `isr_EPn()` at [firmware/main.c:923-931](), which starts Timer 2 to turn on the LED. The timer ISR at [firmware/main.c:916-921]() turns it off after ~16ms, creating a visible pulse for brief transactions.

LED test mode (`USB_REQ_TEST_LEDS`) at [firmware/main.c:809-823]() directly controls all four LEDs from `wIndex` bits, disabling automatic control until device reset.

**Sources**: [firmware/main.c:328-368](), [firmware/main.c:916-931](), [firmware/main.c:1040-1053]()

---

## Build System and Versioning

The firmware uses libfx2 and SDCC with custom build rules defined in [firmware/Makefile:1-38]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `CODE_SIZE` | 0x3e00 (15.5 KB) | Leave room for configuration block |
| `XRAM_SIZE` | 0x01c0 (448 bytes) | External RAM below config area |
| `CONF_SIZE` | 0x0040 (64 bytes) | Reserved for `glasgow_config` at 0x3FC0 |
| `MODEL` | medium | SDCC memory model (allows > 256 byte functions) |

The Git revision is embedded in USB descriptors through a two-stage process:
1. `GIT_REV_SHORT` is computed during makefile evaluation at [firmware/Makefile:29]()
2. A temporary `.version.h` is generated and atomically moved to `version.h` only if changed
3. The revision appears in the product string: `"Glasgow Interface Explorer (git xxxxxxxx)"`

This ensures firmware can be correlated to source code when debugging issues reported by users. If building in a clean environment (e.g., for distribution), set `GIT_REV_SHORT=<commit>` explicitly to ensure reproducible builds.

The firmware defines API level `CUR_API_LEVEL = 0x04` at [firmware/glasgow.h:31](), which is encoded in the high byte of `bcdDevice`. The Python software checks this to ensure firmware-software compatibility.

**Sources**: [firmware/Makefile:1-38](), [firmware/main.c:14-18](), [firmware/main.c:271]()

---

# Page: Software Framework

# Software Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/abstract.py](software/glasgow/abstract.py)
- [software/glasgow/applet/__init__.py](software/glasgow/applet/__init__.py)
- [software/glasgow/cli.py](software/glasgow/cli.py)
- [software/glasgow/hardware/assembly.py](software/glasgow/hardware/assembly.py)
- [software/glasgow/legacy.py](software/glasgow/legacy.py)
- [software/glasgow/simulation/assembly.py](software/glasgow/simulation/assembly.py)

</details>



The Glasgow software framework provides the core architecture for building specialized interface applets that communicate with target hardware through the Glasgow device. This framework encompasses the plugin system for applet discovery, hardware abstraction layers that support both real devices and simulation, and the communication infrastructure for data transfer and control.

For information about specific applets that implement communication protocols, see [Interface Applets](#5). For details about the command-line interface that uses this framework, see [Command Line Interface](#4.1).

## System Architecture Overview

The software framework implements a layered architecture that abstracts hardware details while providing efficient communication channels:

```mermaid
graph TD
    subgraph "Plugin Discovery"
        EP["Entry Points<br/>glasgow.applet.*"]
        PMeta["PluginMetadata<br/>GROUP_NAME"]
        OOT["Out-of-Tree<br/>External Plugins"]
    end
    
    subgraph "Applet Framework"
        GAV2["GlasgowAppletV2<br/>Base Class"]
        GAArgs["GlasgowAppletArguments<br/>Pin/Voltage Args"]
        GATool["GlasgowAppletTool<br/>Offline Tools"]
    end
    
    subgraph "Abstract Layer"
        AbstractAsm["AbstractAssembly<br/>Common Interface"]
        AbstractPipes["AbstractInPipe<br/>AbstractOutPipe<br/>AbstractInOutPipe"]
        AbstractRegs["AbstractRORegister<br/>AbstractRWRegister"]
    end
    
    subgraph "Hardware Implementation"
        HWAsm["HardwareAssembly<br/>Real Device"]
        HWPipes["HardwareInPipe<br/>HardwareOutPipe<br/>HardwareInOutPipe"]
        HWRegs["HardwareRORegister<br/>HardwareRWRegister"]
    end
    
    subgraph "Simulation Implementation"
        SimAsm["SimulationAssembly<br/>Testing"]
        SimPipes["SimulationPipe<br/>Combined I/O"]
        SimRegs["SimulationRORegister<br/>SimulationRWRegister"]
    end
    
    subgraph "Communication Support"
        TQ["TaskQueue<br/>Async Pipeline"]
        CFIFO["ChunkedFIFO<br/>Zero-Copy Buffer"]
        Legacy["DeprecatedTarget<br/>DeprecatedMultiplexer"]
    end
    
    EP --> PMeta
    OOT --> PMeta
    PMeta --> GAV2
    GAV2 --> GAArgs
    GAV2 --> AbstractAsm
    
    AbstractAsm --> HWAsm
    AbstractAsm --> SimAsm
    AbstractPipes --> HWPipes
    AbstractPipes --> SimPipes
    AbstractRegs --> HWRegs
    AbstractRegs --> SimRegs
    
    HWPipes --> TQ
    HWPipes --> CFIFO
    GAV2 -.-> GATool
    GAV2 -.-> Legacy
    
    style EP fill:#e1f5fe
    style GAV2 fill:#f3e5f5
    style AbstractAsm fill:#e8f5e8
    style TQ fill:#fff3e0
```

**Sources:** [software/glasgow/applet/__init__.py:1-396](), [software/glasgow/abstract.py:1-352](), [software/glasgow/hardware/assembly.py:1-823](), [software/glasgow/simulation/assembly.py:1-267]()

## Applet Plugin System

The framework uses Python entry points for dynamic applet discovery and loading:

### Plugin Discovery Architecture

```mermaid
graph LR
    subgraph "Entry Point Groups"
        AppletEP["glasgow.applet<br/>Main Applets"]
        ToolEP["glasgow.applet.tool<br/>Offline Tools"]
    end
    
    subgraph "Metadata Classes"
        GAMeta["GlasgowAppletMetadata<br/>GROUP_NAME='glasgow.applet'"]
        GATMeta["GlasgowAppletToolMetadata<br/>GROUP_NAME='glasgow.applet.tool'"]
    end
    
    subgraph "Base Classes"
        GAV2Base["GlasgowAppletV2<br/>preview, help, description<br/>required_revision"]
        GAToolBase["GlasgowAppletTool<br/>applet parameter"]
    end
    
    AppletEP --> GAMeta
    ToolEP --> GATMeta
    GAMeta --> GAV2Base
    GATMeta --> GAToolBase
    
    GAV2Base --> |"build()"| Assembly["AbstractAssembly"]
    GAV2Base --> |"setup()"| Device["Setup Phase"]
    GAV2Base --> |"run()"| Runtime["Runtime Phase"]
    GAV2Base --> |"repl()"| REPL["Interactive Mode"]
```

### Applet Lifecycle

The `GlasgowAppletV2` class defines the standard applet lifecycle:

| Phase | Method | Purpose |
|-------|--------|---------|
| Build | `add_build_arguments()` | Define build-time arguments |
| Build | `build()` | Configure hardware assembly |
| Setup | `add_setup_arguments()` | Define setup arguments |
| Setup | `setup()` | Initialize applet state |
| Runtime | `add_run_arguments()` | Define runtime arguments |
| Runtime | `run()` / `repl()` / `script()` | Execute applet functionality |

**Sources:** [software/glasgow/applet/__init__.py:32-141](), [software/glasgow/support/plugin.py]()

## Hardware Abstraction Layer

The abstract assembly pattern enables applets to work with both real hardware and simulation without code changes:

### Assembly Architecture

```mermaid
graph TD
    subgraph "Abstract Interface"
        AA["AbstractAssembly<br/>sys_clk_period<br/>DEFAULT_FIFO_DEPTH=512"]
        APin["add_platform_pin()<br/>add_port()<br/>add_port_group()"]
        APipe["add_in_pipe()<br/>add_out_pipe()<br/>add_inout_pipe()"]
        AReg["add_ro_register()<br/>add_rw_register()<br/>add_clock_divisor()"]
    end
    
    subgraph "Hardware Implementation"
        HA["HardwareAssembly<br/>_HEALTH_ADDR=0x00<br/>_PIPE_RST_ADDR=0x01"]
        HPin["GlasgowPin → io.PortLike<br/>FXMA108BQX Buffers"]
        HPipe["HardwareInPipe<br/>HardwareOutPipe<br/>USB Bulk Transfers"]
        HReg["I2CRegisters<br/>HardwareRWRegister"]
    end
    
    subgraph "Simulation Implementation"
        SA["SimulationAssembly<br/>sys_clk_period=1/1000000"]
        SPin["io.SimulationPort<br/>Jumper Connections"]
        SPipe["SimulationPipe<br/>bytearray Buffers"]
        SReg["Signal Direct Access<br/>ctx.get()/ctx.set()"]
    end
    
    AA --> APin
    AA --> APipe
    AA --> AReg
    
    APin --> HPin
    APin --> SPin
    APipe --> HPipe
    APipe --> SPipe
    AReg --> HReg
    AReg --> SReg
    
    HA --> |"artifact()"| GBP["GlasgowBuildPlan<br/>Bitstream Generation"]
    SA --> |"run()"| Sim["Amaranth Simulator<br/>VCD Output"]
```

### Pin and Port Management

The framework provides flexible pin assignment through `GlasgowPin` parsing and `GlasgowAppletArguments`:

```mermaid
graph LR
    subgraph "Pin Specification"
        PinStr["Pin String<br/>'A0,B1:3,A7#'"]
        PinParse["GlasgowPin.parse()<br/>port, number, invert"]
        PinObj["GlasgowPin Objects<br/>A0, B1, B2, B3, A7#"]
    end
    
    subgraph "Argument Processing"
        GAArgs["GlasgowAppletArguments<br/>add_pins_argument()"]
        VoltArgs["add_voltage_argument()<br/>GlasgowVio.parse()"]
        FreePins["_free_pins<br/>Auto-allocation"]
    end
    
    subgraph "Hardware Mapping"
        PlatPin["Platform Pin<br/>glasgow_pins"]
        IOPort["io.PortLike<br/>Amaranth I/O"]
        Buffers["Level Translation<br/>Pull Resistors"]
    end
    
    PinStr --> PinParse
    PinParse --> PinObj
    PinObj --> GAArgs
    GAArgs --> VoltArgs
    GAArgs --> FreePins
    
    GAArgs --> PlatPin
    PlatPin --> IOPort
    IOPort --> Buffers
```

**Sources:** [software/glasgow/abstract.py:99-352](), [software/glasgow/hardware/assembly.py:449-823](), [software/glasgow/simulation/assembly.py:90-267]()

## Communication Infrastructure

The framework provides high-performance, async communication channels through pipes and registers:

### Pipe Architecture

```mermaid
graph TD
    subgraph "Abstract Pipes"
        AIP["AbstractInPipe<br/>recv(), recv_until()<br/>readable property"]
        AOP["AbstractOutPipe<br/>send(), flush()<br/>writable property"]
        AIOP["AbstractInOutPipe<br/>Combined Interface"]
    end
    
    subgraph "Hardware Pipes"
        HIP["HardwareInPipe<br/>_in_buffer_size<br/>_in_tasks: TaskQueue"]
        HOP["HardwareOutPipe<br/>_out_buffer_size<br/>_out_tasks: TaskQueue"]
        HIOP["HardwareInOutPipe<br/>Dual Interface"]
    end
    
    subgraph "USB Layer"
        USB["USB Bulk Transfers<br/>_packets_per_xfer=128<br/>_xfers_per_queue=32"]
        FIFO["ChunkedFIFO<br/>Zero-copy Buffering"]
        TQ["TaskQueue<br/>Pipelined Operations"]
    end
    
    subgraph "Simulation Pipes"
        SP["SimulationPipe<br/>_i_buffer, _o_buffer<br/>bytearray Storage"]
        ST["stream_get(), stream_put()<br/>Amaranth Stream Interface"]
    end
    
    AIP --> HIP
    AOP --> HOP
    AIOP --> HIOP
    
    HIP --> USB
    HOP --> USB
    USB --> FIFO
    USB --> TQ
    
    AIP --> SP
    AOP --> SP
    SP --> ST
```

### Register System

Hardware control is managed through I2C registers with async access patterns:

```mermaid
graph LR
    subgraph "Abstract Registers"
        ARO["AbstractRORegister<br/>get(), shape"]
        ARW["AbstractRWRegister<br/>set(), __await__()"]
    end
    
    subgraph "Hardware Registers"
        HRO["HardwareRORegister<br/>I2C Read Access"]
        HRW["HardwareRWRegister<br/>I2C Write Access"]
        I2CRegs["I2CRegisters<br/>Address Mapping"]
    end
    
    subgraph "Special Registers"
        Health["HEALTH_ADDR=0x00<br/>0xa5 Constant"]
        PipeRst["PIPE_RST_ADDR=0x01<br/>Per-Endpoint Reset"]
        ClkDiv["ClockDivisor<br/>Frequency Control"]
    end
    
    ARO --> HRO
    ARW --> HRW
    HRO --> I2CRegs
    HRW --> I2CRegs
    
    I2CRegs --> Health
    I2CRegs --> PipeRst
    ARW --> ClkDiv
```

**Sources:** [software/glasgow/hardware/assembly.py:87-447](), [software/glasgow/support/task_queue.py:1-115](), [software/glasgow/support/chunked_fifo.py:1-128]()

## Async Operation Management

The `TaskQueue` class provides efficient pipelining for high-throughput operations:

| Method | Purpose |
|--------|---------|
| `submit(coro)` | Queue async operation |
| `wait_one()` | Wait for next completion |
| `wait_all()` | Wait for all completions |
| `cancel()` | Cancel all operations |
| `poll()` | Check for completed tasks |

The `ChunkedFIFO` enables zero-copy buffering with these key features:

- Discontiguous storage without data copying
- `read()` and `read_until()` methods for flexible consumption
- Automatic memory view management
- Statistics tracking for performance analysis

**Sources:** [software/glasgow/support/task_queue.py:9-115](), [software/glasgow/support/chunked_fifo.py:7-128]()

## Legacy Compatibility

The framework maintains backward compatibility through deprecated wrapper classes:

```mermaid
graph LR
    subgraph "Legacy Interface"
        DT["DeprecatedTarget<br/>platform, sys_clk_freq"]
        DR["DeprecatedRegisters<br/>add_ro(), add_rw()"]
        DM["DeprecatedMultiplexer<br/>claim_interface()"]
    end
    
    subgraph "Legacy Pipes"
        DMI["DeprecatedMultiplexerInterface<br/>get_in_fifo(), get_out_fifo()"]
        DDI["DeprecatedDemultiplexerInterface<br/>read(), write(), flush()"]
        FRP["DeprecatedFIFOReadPort<br/>r_data, r_rdy, r_en"]
        FWP["DeprecatedFIFOWritePort<br/>w_data, w_en, w_rdy"]
    end
    
    subgraph "Modern Framework"
        AA["AbstractAssembly<br/>Current API"]
        Pipes["Modern Pipe Classes"]
    end
    
    DT --> DR
    DT --> DM
    DM --> DMI
    DMI --> FRP
    DMI --> FWP
    DMI --> DDI
    
    DT -.-> AA
    FRP -.-> Pipes
    FWP -.-> Pipes
```

Legacy applets using the old API are automatically wrapped to work with the modern framework while maintaining their original interface contracts.

**Sources:** [software/glasgow/legacy.py:1-279](), [software/glasgow/applet/_legacy.py]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/__init__.py](software/glasgow/applet/__init__.py)
- [software/glasgow/cli.py](software/glasgow/cli.py)

</details>



This document covers the Glasgow Interface Explorer's command-line interface (CLI), which serves as the primary user interface for device interaction, applet execution, and system management. The CLI provides a comprehensive set of commands for device configuration, applet development, firmware programming, and hardware testing.

For information about the underlying applet system architecture, see [Applet System Architecture](#4.2). For details about device communication protocols, see [Device Communication Layer](#4.3).

## CLI Architecture Overview

The Glasgow CLI is built around a hierarchical command structure implemented in `argparse` with lazy loading of applet-specific argument parsers. The system supports multiple execution modes and provides extensive logging and error handling capabilities.

```mermaid
graph TD
    CLI["glasgow CLI Entry Point"] --> ArgParser["get_argparser()"]
    ArgParser --> MainCmd["Main Commands"]
    ArgParser --> AppletCmd["Applet Commands"]
    
    MainCmd --> Voltage["voltage"]
    MainCmd --> Safe["safe"] 
    MainCmd --> VoltageLimit["voltage-limit"]
    MainCmd --> Flash["flash"]
    MainCmd --> Factory["factory"]
    MainCmd --> List["list"]
    
    AppletCmd --> Run["run"]
    AppletCmd --> Repl["repl"]
    AppletCmd --> Script["script"]
    AppletCmd --> Multi["multi"]
    AppletCmd --> Build["build"]
    AppletCmd --> Test["test"]
    AppletCmd --> Tool["tool"]
    
    Run --> AppletExec["_applet()"]
    Repl --> AppletExec
    Script --> AppletExec
    Multi --> AppletExec
    Build --> AppletExec
    
    AppletExec --> GlasgowAppletV2["GlasgowAppletV2"]
    AppletExec --> GlasgowApplet["GlasgowApplet (Legacy)"]
    
    MainCmd --> DeviceOps["Device Operations"]
    AppletCmd --> AppletOps["Applet Operations"]
    
    DeviceOps --> GlasgowDevice["GlasgowDevice"]
    AppletOps --> HardwareAssembly["HardwareAssembly"]
```

Sources: [software/glasgow/cli.py:100-462](), [software/glasgow/cli.py:589-1048]()

## Command Structure and Argument Parsing

The CLI uses a sophisticated argument parsing system with lazy loading to handle the large number of available applets efficiently. The parser is constructed dynamically based on available applets and their capabilities.

### Core Parsing Components

```mermaid
graph LR
    CreateArgParser["create_argparser()"] --> LazyParser["LazyParser Class"]
    LazyParser --> BuildFuncs["build_funcs[]"]
    BuildFuncs --> AddAppletArg["add_applet_arg()"]
    AddAppletArg --> AppletDiscovery["GlasgowAppletMetadata.all()"]
    AppletDiscovery --> AppletParsers["Individual Applet Parsers"]
    
    LazyParser --> ParseArgs["parse_args()"]
    ParseArgs --> BuildExecution["build()"]
    BuildExecution --> FinalParser["Complete Argument Parser"]
```

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `LazyParser` | Defers applet parser construction until needed | [software/glasgow/cli.py:129-158]() |
| `add_applet_arg()` | Dynamically creates applet subparsers | [software/glasgow/cli.py:184-253]() |
| `TextHelpFormatter` | Custom help text formatting with terminal width detection | [software/glasgow/cli.py:41-79]() |
| `add_build_func()` | Registers parser construction callbacks | [software/glasgow/cli.py:136-137]() |

Sources: [software/glasgow/cli.py:100-158](), [software/glasgow/cli.py:184-274]()

### Global Arguments

The CLI provides several global arguments that apply to all commands:

```bash
glasgow [OPTIONS] COMMAND [ARGS...]
```

| Argument | Purpose | Default |
|----------|---------|---------|
| `-V, --version` | Display version information | - |
| `-v, --verbose` | Increase logging verbosity | 0 |
| `-q, --quiet` | Decrease logging verbosity | 0 |
| `-L, --log-file FILE` | Save logs to file | - |
| `-F, --filter-log FILTER` | Filter log messages | - |
| `--no-shorten` | Disable log sequence shortening | False |
| `--statistics` | Show performance counters | False |
| `--serial SERIAL` | Target specific device | - |

Sources: [software/glasgow/cli.py:103-124](), [software/glasgow/cli.py:291-293]()

## Device Management Commands

### Voltage Control

The voltage management system provides precise control over I/O port voltages with safety monitoring and alert capabilities.

```mermaid
graph TD
    VoltageCmd["glasgow voltage"] --> ParsePorts["Parse PORTS argument"]
    ParsePorts --> VoltageArg{"Voltage specified?"}
    
    VoltageArg -->|Yes| SetVoltage["device.set_voltage()"]
    VoltageArg -->|No| ReadVoltage["Read current voltages"]
    
    SetVoltage --> ResetAlert["device.reset_alert()"]
    ResetAlert --> PollAlert["device.poll_alert()"]
    PollAlert --> CheckAlert{"--alert flag?"}
    
    CheckAlert -->|Yes| SetAlertTol["device.set_alert_tolerance()"]
    CheckAlert -->|No| DisplayStatus["Display voltage status"]
    SetAlertTol --> DisplayStatus
    
    ReadVoltage --> DisplayStatus
    DisplayStatus --> VoltageTable["Port | Vio | Vlimit | Vsense | Range"]
```

**Usage Examples:**
```bash
# Query all port voltages
glasgow voltage

# Set port A to 3.3V with alert monitoring
glasgow voltage A 3.3 --alert --tolerance 5

# Set both ports to 5V
glasgow voltage AB 5.0
```

Sources: [software/glasgow/cli.py:603-628](), [software/glasgow/cli.py:308-319]()

### Safety and Voltage Limiting

```bash
# Emergency safety - turn off all voltages
glasgow safe

# Set voltage limits as safety mechanism
glasgow voltage-limit AB 3.3
```

The `safe` command immediately disables all I/O port voltage regulators and clears any pending alerts, providing an emergency shutdown mechanism.

Sources: [software/glasgow/cli.py:630-634](), [software/glasgow/cli.py:636-645](), [software/glasgow/cli.py:321-330]()

## Applet Execution Modes

The CLI supports multiple modes for executing applets, each optimized for different use cases and development workflows.

### Run Mode - Interactive Execution

```mermaid
graph TD
    RunCmd["glasgow run APPLET"] --> LoadApplet["_applet()"]
    LoadApplet --> AppletType{"Applet Type?"}
    
    AppletType -->|V2| BuildV2["applet.build()"]
    AppletType -->|Legacy| BuildLegacy["applet.build(target)"]
    
    BuildV2 --> SetupV2["applet.setup()"]
    BuildLegacy --> RunLegacy["applet.run(device)"]
    
    SetupV2 --> RunV2["applet.run()"]
    RunLegacy --> InteractLegacy["applet.interact()"]
    
    RunV2 --> HandleSIGINT["Handle Ctrl+C"]
    InteractLegacy --> HandleSIGINT
    HandleSIGINT --> Cleanup["assembly.stop()"]
```

**Usage:**
```bash
# Run UART applet interactively
glasgow run uart --pins-tx 0 --pins-rx 1 --baudrate 115200

# Use prebuilt bitstream
glasgow run --prebuilt uart --pins-tx 0 --pins-rx 1
```

Sources: [software/glasgow/cli.py:647-729](), [software/glasgow/cli.py:345-349]()

### REPL Mode - Programming Interface

REPL mode provides an interactive Python environment with the applet interface available for programmatic control.

```bash
# Open REPL with SPI applet loaded
glasgow repl spi --pins-sck 0 --pins-mosi 1 --pins-miso 2
```

The REPL environment includes:
- `iface` - The applet interface object
- `device` - The Glasgow device object
- `args` - Parsed command-line arguments

Sources: [software/glasgow/cli.py:662-684](), [software/glasgow/cli.py:351-355]()

### Script Mode - Automated Execution

Script mode allows execution of Python scripts with access to the applet programming interface.

```bash
# Execute script file
glasgow script spi --pins-sck 0 script.py -- arg1 arg2

# Execute inline command
glasgow script spi -c "print(await iface.transfer([0x9f]))"
```

The script environment provides the same objects as REPL mode, with support for top-level `await` expressions.

Sources: [software/glasgow/cli.py:675-703](), [software/glasgow/cli.py:357-368]()

## Advanced Operations

### Multi-Applet Mode

The experimental multi-applet mode allows running multiple applets simultaneously on the same device.

```mermaid
graph TD
    MultiCmd["glasgow multi"] --> ParseApplets["Parse applet definitions"]
    ParseApplets --> SplitArgs["Split on '++' separator"]
    SplitArgs --> AppletLoop["For each applet"]
    
    AppletLoop --> ValidateV2{"V2 API only?"}
    ValidateV2 -->|No| Error["Error: V2 required"]  
    ValidateV2 -->|Yes| BuildApplet["Build applet"]
    
    BuildApplet --> SetupAll["Setup all applets"]
    SetupAll --> RunConcurrent["Run applets concurrently"]
    RunConcurrent --> TaskGroup["asyncio.TaskGroup"]
```

**Usage:**
```bash
glasgow multi uart --pins-tx 0 --pins-rx 1 ++ spi --pins-sck 2 --pins-mosi 3
```

Sources: [software/glasgow/cli.py:731-808]()

### Build System Integration

The build command generates various artifacts for applet development and distribution.

```bash
# Generate bitstream
glasgow build --rev C3 spi --pins-sck 0 -t bitstream -f spi.bin

# Generate RTLIL for analysis  
glasgow build --rev C3 uart -t rtlil -f uart.il

# Create development archive
glasgow build --rev C3 memory-25x -t archive
```

| Artifact Type | Extension | Purpose |
|---------------|-----------|---------|
| `bitstream` | `.bin` | FPGA configuration binary |
| `rtlil` | `.il` | Intermediate representation for analysis |
| `archive` | `.zip` | Complete development package |

Sources: [software/glasgow/cli.py:923-938](), [software/glasgow/cli.py:403-416]()

### Testing Framework

The CLI provides integrated testing capabilities for applet development.

```bash
# Run all tests for an applet
glasgow test memory-25x

# Run specific test cases
glasgow test memory-25x TestCase.test_method
```

The testing system uses Python's `unittest` framework with specialized result handling for hardware testing scenarios.

Sources: [software/glasgow/cli.py:940-961](), [software/glasgow/cli.py:418-421]()

## Error Handling and Logging

The CLI implements comprehensive error handling with categorized exit codes and detailed logging capabilities.

```mermaid
graph TD
    MainExecution["main()"] --> TryBlock["try/except blocks"]
    
    TryBlock --> DeviceError["GlasgowDeviceError"]
    TryBlock --> BuildError["GatewareBuildError"] 
    TryBlock --> PluginError["PluginRequirementsUnmet"]
    TryBlock --> ToolchainError["ToolchainNotFound"]
    TryBlock --> KeyboardInt["KeyboardInterrupt"]
    
    DeviceError --> ExitCode1["Exit Code 1"]
    BuildError --> ExitCode2["Exit Code 2"]
    PluginError --> ExitCode3["Exit Code 3"]
    ToolchainError --> ExitCode3
    KeyboardInt --> ExitCode130["Exit Code 130"]
    
    MainExecution --> LoggingSetup["Logging Configuration"]
    LoggingSetup --> TermFormatter["TerminalFormatter"]
    LoggingSetup --> FileHandler["File Logging"]
    LoggingSetup --> SubjectFilter["Subject Filtering"]
```

### Logging Configuration

The logging system provides flexible verbosity control and output formatting:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `TerminalFormatter` | Colored terminal output | [software/glasgow/cli.py:484-508]() |
| `SubjectFilter` | Selective log level promotion | [software/glasgow/cli.py:511-521]() |
| Verbosity Control | Dynamic log level adjustment | [software/glasgow/cli.py:549-560]() |

### Exit Codes

| Code | Category | Description |
|------|----------|-------------|
| 0 | Success | Normal completion |
| 1 | Device Error | Hardware communication failure |
| 2 | Build Error | Gateware compilation failure |
| 3 | Environment Error | Missing dependencies or tools |
| 130 | Interrupt | User interruption (Ctrl+C) |

Sources: [software/glasgow/cli.py:1010-1037](), [software/glasgow/cli.py:524-560]()

## Entry Points and Execution

The CLI provides multiple entry points for different execution contexts:

```python
# Package installation entry point
def run_main():
    exit(asyncio.new_event_loop().run_until_complete(main()))

# Module execution entry point  
if __name__ == "__main__":
    run_main()
```

The main execution flow uses asyncio for concurrent operations and proper signal handling:

```mermaid
graph TD
    EntryPoint["Entry Point"] --> CreateLogger["create_logger()"]
    CreateLogger --> ParseArgs["parse_args()"]
    ParseArgs --> ConfigLogger["configure_logger()"]
    
    ConfigLogger --> ActionSwitch{"Action Type"}
    ActionSwitch --> DeviceRequired["Device Required Actions"]
    ActionSwitch --> Standalone["Standalone Actions"]
    
    DeviceRequired --> CreateDevice["GlasgowDevice()"]
    DeviceRequired --> CreateAssembly["HardwareAssembly()"]
    
    CreateAssembly --> ExecuteAction["Execute Command"]
    Standalone --> ExecuteAction
    
    ExecuteAction --> GCFreeze["gc_freeze()"]
    GCFreeze --> TaskGroup["asyncio.TaskGroup"]
    TaskGroup --> SIGINTHandler["Signal Handling"]
    SIGINTHandler --> Cleanup["Device Cleanup"]
```

Sources: [software/glasgow/cli.py:1041-1048](), [software/glasgow/cli.py:589-1038](), [software/glasgow/cli.py:563-575]()

---

# Page: Plugin and Applet System

# Plugin and Applet System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/out_of_tree/.gitignore](examples/out_of_tree/.gitignore)
- [examples/out_of_tree/README.md](examples/out_of_tree/README.md)
- [examples/out_of_tree/glasgowcontrib/applet/exampleoot/__init__.py](examples/out_of_tree/glasgowcontrib/applet/exampleoot/__init__.py)
- [examples/out_of_tree/pyproject.toml](examples/out_of_tree/pyproject.toml)
- [software/glasgow/applet/__init__.py](software/glasgow/applet/__init__.py)
- [software/glasgow/cli.py](software/glasgow/cli.py)
- [software/glasgow/support/plugin.py](software/glasgow/support/plugin.py)
- [software/glasgow/support/usb/webusb.py](software/glasgow/support/usb/webusb.py)
- [software/pdm.min.lock](software/pdm.min.lock)
- [software/pyproject.toml](software/pyproject.toml)
- [software/ruff.toml](software/ruff.toml)

</details>



## Purpose and Scope

This document describes the plugin architecture that enables Glasgow to discover, load, and execute applets. It covers the entry point registration system, metadata handling, applet lifecycle management, and support for out-of-tree applets. 

For information about specific applet implementations, see [Interface Applets](#6), [Memory Device Applets](#7), [Programming Applets](#8), [Debug Applets](#9), [Sensor and Measurement Applets](#10), and [Display, Audio, and Video Applets](#11). For details about how applets interact with hardware, see [Hardware Assembly and Communication](#4.3). For the command-line interface that invokes applets, see [Command Line Interface](#4.1).

## Plugin Architecture Overview

The Glasgow plugin system uses Python's entry point mechanism to discover and load applets dynamically. This allows applets to be defined in-tree (within the Glasgow package) or out-of-tree (in separate packages) while maintaining a consistent loading and execution model.

```mermaid
graph TB
    subgraph "Registration (pyproject.toml)"
        EntryPoints["[project.entry-points]<br/>glasgow.applet<br/>glasgow.applet.tool"]
    end
    
    subgraph "Discovery Layer"
        ImportlibMetadata["importlib.metadata<br/>entry_points()"]
        PluginMetadata["PluginMetadata<br/>Base Class"]
        AppletMetadata["GlasgowAppletMetadata<br/>GROUP_NAME='glasgow.applet'"]
        ToolMetadata["GlasgowAppletToolMetadata<br/>GROUP_NAME='glasgow.applet.tool'"]
    end
    
    subgraph "Validation"
        RequirementCheck["Requirement Checking<br/>packaging.requirements"]
        LoadableCheck["Loadable Check<br/>out-of-tree validation"]
    end
    
    subgraph "Applet Classes"
        AppletV2["GlasgowAppletV2<br/>build() setup() run()"]
        AppletLegacy["GlasgowApplet<br/>(deprecated)"]
        AppletTool["GlasgowAppletTool"]
    end
    
    subgraph "CLI Integration"
        CLIMain["cli.py:get_argparser()"]
        AppletExec["cli.py:_applet()"]
    end
    
    EntryPoints --> ImportlibMetadata
    ImportlibMetadata --> PluginMetadata
    PluginMetadata --> AppletMetadata
    PluginMetadata --> ToolMetadata
    
    AppletMetadata --> RequirementCheck
    AppletMetadata --> LoadableCheck
    
    LoadableCheck --> AppletV2
    LoadableCheck --> AppletLegacy
    ToolMetadata --> AppletTool
    
    CLIMain --> AppletMetadata
    CLIMain --> ToolMetadata
    AppletExec --> AppletV2
    AppletExec --> AppletLegacy
```

**Sources:** [software/glasgow/support/plugin.py:73-107](), [software/glasgow/applet/__init__.py:33-46](), [software/glasgow/cli.py:98-460]()

## Entry Point Registration

Applets are registered using Python's entry point system in the `pyproject.toml` file. Glasgow defines two entry point groups:

| Entry Point Group | Purpose | Base Class |
|-------------------|---------|------------|
| `glasgow.applet` | Main applet implementations | `GlasgowAppletV2` or `GlasgowApplet` |
| `glasgow.applet.tool` | Offline tools provided by applets | `GlasgowAppletTool` |

### In-Tree Applet Registration

The Glasgow package registers built-in applets in its `pyproject.toml`:

```toml
[project.entry-points."glasgow.applet"]
uart = "glasgow.applet.interface.uart:UARTApplet"
spi-controller = "glasgow.applet.interface.spi_controller:SPIControllerApplet"
memory-25x = "glasgow.applet.memory._25x:Memory25xApplet"
# ... 60+ applets total
```

The format is `handle = "module.path:ClassName"`. Some entries may specify optional dependencies:

```toml
audio-yamaha-opx = "glasgow.applet.audio.yamaha_opx:AudioYamahaOPxApplet [http]"
```

This indicates the applet requires packages from the `[project.optional-dependencies.http]` group.

**Sources:** [software/pyproject.toml:86-162]()

### Out-of-Tree Applet Registration

External packages can provide applets by declaring the same entry point group. The package must use PEP 420 namespace packages (no `__init__.py` in `glasgowcontrib/` or `glasgowcontrib/applet/`):

```toml
[project]
name = "glasgowcontrib-applet-exampleoot"

[project.entry-points."glasgow.applet"]
exampleoot = "glasgowcontrib.applet.exampleoot:ExampleOOTApplet"
```

Out-of-tree applets require the environment variable `GLASGOW_OUT_OF_TREE_APPLETS=I-am-okay-with-breaking-changes` to load, as the applet API is not stable.

**Sources:** [examples/out_of_tree/pyproject.toml:1-20](), [examples/out_of_tree/README.md:1-21]()

## Plugin Discovery and Loading

The plugin discovery system uses `importlib.metadata` to find registered entry points and wraps them in metadata objects that track requirements, availability, and loading state.

```mermaid
graph TB
    subgraph "Discovery Phase"
        EntryPointQuery["importlib.metadata<br/>entry_points(group='glasgow.applet')"]
        FilterLoadable["PluginMetadata._loadable()<br/>Check dist_name and env var"]
        CreateMetadata["PluginMetadata.__init__()<br/>Extract module, cls_name, requirements"]
    end
    
    subgraph "Validation Phase"
        ParseRequirements["_requirements_for_optional_dependencies()<br/>Extract [extras] from entry point"]
        CheckInstalled["_unmet_requirements_in()<br/>Check importlib.metadata.version()"]
        CheckVersion["requirement.specifier.contains(version)"]
    end
    
    subgraph "Loading Phase"
        LoadClass["entry_point.load()<br/>Import and return class"]
        ExtractMetadata["Extract .help and .description<br/>from loaded class"]
        CatchErrors["Catch exceptions<br/>Store error message"]
    end
    
    subgraph "Result States"
        Available["available=True<br/>loadable=True"]
        MissingReqs["available=False<br/>unmet_requirements set"]
        LoadError["available=True<br/>loadable=False"]
    end
    
    EntryPointQuery --> FilterLoadable
    FilterLoadable -->|in-tree or env var set| CreateMetadata
    FilterLoadable -->|out-of-tree without env var| Excluded["Excluded from results"]
    
    CreateMetadata --> ParseRequirements
    ParseRequirements --> CheckInstalled
    CheckInstalled --> CheckVersion
    
    CheckVersion -->|all satisfied| LoadClass
    CheckVersion -->|missing/wrong version| MissingReqs
    
    LoadClass -->|success| ExtractMetadata
    LoadClass -->|exception| CatchErrors
    
    ExtractMetadata --> Available
    CatchErrors --> LoadError
```

**Sources:** [software/glasgow/support/plugin.py:82-107](), [software/glasgow/support/plugin.py:16-43](), [software/glasgow/support/plugin.py:108-165]()

### Discovery Process Detail

The `PluginMetadata.all()` class method returns a dictionary of all available plugins:

1. **Query Entry Points**: Call `importlib.metadata.entry_points(group=cls.GROUP_NAME)` to get all registered entry points
2. **Filter Loadable**: Check each entry point with `_loadable()`:
   - Always load if `dist.name == "glasgow"` (in-tree)
   - Load out-of-tree if `GLASGOW_OUT_OF_TREE_APPLETS=I-am-okay-with-breaking-changes`
   - Skip others and issue warning for out-of-tree without environment variable
3. **Create Metadata**: Wrap each loadable entry point in a `PluginMetadata` instance
4. **Return Dictionary**: Map entry point names to metadata objects

**Sources:** [software/glasgow/support/plugin.py:100-106](), [software/glasgow/support/plugin.py:82-93]()

### Requirement Validation

When a `PluginMetadata` object is created, it validates optional dependencies:

1. **Extract Optional Dependencies**: Parse the entry point's `extras` field (e.g., `[http]`)
2. **Find Requirements**: Look up requirements from the distribution's `requires` field that match the extras
3. **Check Installation**: For each requirement, verify the package is installed via `importlib.metadata.version()`
4. **Check Version**: Verify the installed version satisfies the requirement's version specifier
5. **Store Unmet**: Track any missing or wrong-version requirements in `unmet_requirements` property

If requirements are unmet, the plugin's `synopsis` and `description` are updated to show installation instructions.

**Sources:** [software/glasgow/support/plugin.py:16-42](), [software/glasgow/support/plugin.py:108-146]()

## Applet Metadata System

The `GlasgowAppletMetadata` class extends `PluginMetadata` to provide applet-specific discovery functionality:

| Property | Type | Description |
|----------|------|-------------|
| `handle` | `str` | Command-line name (e.g., `"uart"`, `"memory-25x"`) |
| `module` | `str` | Python module path (e.g., `"glasgow.applet.interface.uart"`) |
| `cls_name` | `str` | Class name within module (e.g., `"UARTApplet"`) |
| `dist_name` | `str` | Distribution package name (e.g., `"glasgow"`) |
| `requirements` | `set` | Set of `packaging.requirements.Requirement` objects |
| `synopsis` | `str` | Short help text from `AppletClass.help` |
| `description` | `str` | Long description from `AppletClass.description` |
| `available` | `bool` | `True` if all requirements are met |
| `loadable` | `bool` | `True` if class loaded without exception |
| `unmet_requirements` | `set` | Set of unsatisfied requirements |

**Sources:** [software/glasgow/applet/__init__.py:33-46](), [software/glasgow/support/plugin.py:73-168]()

### Metadata States

A plugin can be in one of three states:

```mermaid
stateDiagram-v2
    [*] --> Discovered: entry_points()
    
    Discovered --> Unavailable: unmet_requirements
    Discovered --> Unloadable: load() raised exception
    Discovered --> Available: all requirements met, loaded successfully
    
    Unavailable --> [*]: User must install dependencies
    Unloadable --> [*]: Code has import/syntax error
    Available --> Loaded: metadata.load() returns class
    
    note right of Unavailable
        available=False
        loadable=False
        synopsis shows install command
    end note
    
    note right of Unloadable
        available=True
        loadable=False
        synopsis shows error
    end note
    
    note right of Available
        available=True
        loadable=True
        synopsis from class.help
    end note
```

**Sources:** [software/glasgow/support/plugin.py:147-158]()

## Applet Base Classes and Lifecycle

The Glasgow V2 applet API defines a three-phase lifecycle: build (gateware construction), setup (hardware initialization), and run (interactive operation).

```mermaid
graph LR
    subgraph "Class Hierarchy"
        AbstractApplet["GlasgowAppletV2<br/>(abstract base)"]
        ConcreteApplet["Concrete Applet<br/>(e.g. UARTApplet)"]
        AbstractApplet --> ConcreteApplet
    end
    
    subgraph "Lifecycle Phases"
        Build["build(args)<br/>Construct gateware<br/>Configure pins/voltage"]
        Setup["setup(args)<br/>Program FPGA<br/>Initialize hardware"]
        Run["run(args)<br/>Main operation<br/>User interaction"]
        REPL["repl(args)<br/>Interactive console<br/>Access interfaces"]
        Script["script(args, code)<br/>Execute Python code<br/>Access interfaces"]
    end
    
    subgraph "Argument Handling"
        BuildArgs["add_build_arguments(parser, access)<br/>Define hardware config"]
        SetupArgs["add_setup_arguments(parser)<br/>Define init params"]
        RunArgs["add_run_arguments(parser)<br/>Define runtime options"]
    end
    
    ConcreteApplet -.->|"override"| BuildArgs
    ConcreteApplet -.->|"override"| SetupArgs
    ConcreteApplet -.->|"override"| RunArgs
    
    BuildArgs --> Build
    SetupArgs --> Setup
    RunArgs --> Run
    
    Setup --> Run
    Setup --> REPL
    Setup --> Script
```

**Sources:** [software/glasgow/applet/__init__.py:53-141]()

### GlasgowAppletV2 Base Class

All modern applets inherit from `GlasgowAppletV2`, an abstract base class that defines:

**Class Attributes:**
- `preview` (`bool`): If `True`, warns user about preview quality
- `help` (`str`): Short synopsis displayed in `glasgow --help`
- `description` (`str`): Long description for `glasgow run <applet> --help`
- `required_revision` (`str`): Minimum board revision (e.g., `"A0"`, `"C0"`)

**Constructor:**
- `__init__(self, assembly: AbstractAssembly)`: Receives `HardwareAssembly` or `SimulationAssembly` instance
- Issues warnings if `preview=True` or board revision is insufficient

**Lifecycle Methods:**
```python
@abstractmethod
def build(self, args):
    """Phase 1: Construct gateware and configure hardware resources"""
    
async def setup(self, args):
    """Phase 2: Initialize hardware after FPGA programming (optional override)"""
    
async def run(self, args):
    """Phase 3: Main interactive operation (override for 'glasgow run')"""
    
async def repl(self, args):
    """Alternative to run: Open interactive Python console (default implementation provided)"""
    
async def script(self, args, code):
    """Alternative to run: Execute Python code (default implementation provided)"""
```

**Argument Registration:**
```python
@classmethod
def add_build_arguments(cls, parser, access):
    """Define arguments for hardware configuration (pin assignments, voltage)"""
    
@classmethod
def add_setup_arguments(cls, parser):
    """Define arguments for initialization parameters (optional)"""
    
@classmethod
def add_run_arguments(cls, parser):
    """Define arguments for runtime operation (optional)"""
```

**Sources:** [software/glasgow/applet/__init__.py:53-141]()

### Lifecycle Execution Flow

The CLI coordinates applet lifecycle execution:

1. **Discovery and Parsing** (in `cli.py:get_argparser()`):
   - Discover all applets via `GlasgowAppletMetadata.all()`
   - Create subparsers for each applet
   - Register argument groups by calling `add_*_arguments()` class methods

2. **Build Phase** (in `cli.py:_applet()`):
   - Instantiate applet class with `HardwareAssembly`
   - Call `applet.build(args)`
   - Applet configures pins, voltage, gateware using `assembly` methods

3. **Start Hardware** (in `cli.py:main()`):
   - Call `await assembly.start(device)` to program FPGA and configure I/O

4. **Setup Phase** (in `cli.py:main()`):
   - Call `await applet.setup(args)`
   - Applet performs any hardware initialization sequences

5. **Run Phase** (in `cli.py:main()`):
   - For `glasgow run`: Call `await applet.run(args)`, which typically runs until Ctrl+C
   - For `glasgow repl`: Call `await applet.repl(args)` for interactive console
   - For `glasgow script`: Call `await applet.script(args, code)` to execute user code

**Sources:** [software/glasgow/cli.py:464-736]()

## Applet Arguments System

The `GlasgowAppletArguments` class provides specialized argument parsing for applet-specific needs, particularly pin assignment and voltage configuration.

```mermaid
graph TB
    subgraph "GlasgowAppletArguments"
        Init["__init__(applet_name)<br/>_free_pins = ['A0', 'A1', ..., 'B7']"]
        
        AddPins["add_pins_argument(parser, name, ...)<br/>Parse pin specifications"]
        AddVoltage["add_voltage_argument(parser)<br/>Parse voltage specifications"]
    end
    
    subgraph "Pin Argument Types"
        SinglePin["Single Pin<br/>--pin A0<br/>Returns: GlasgowPin"]
        OptionalPin["Optional Pin<br/>--pin (A0)<br/>Returns: GlasgowPin or None"]
        MultiplePins["Multiple Pins<br/>--pins A0,A1,A2<br/>Returns: tuple[GlasgowPin]"]
        RangedPins["Ranged Width<br/>width=range(1,5)<br/>Accepts 1-4 pins"]
    end
    
    subgraph "Voltage Argument"
        VoltageSpec["Voltage Specification<br/>-V '3.3' or 'A=5.0,B=3.3'<br/>Returns: dict[str, float]"]
    end
    
    subgraph "Auto-Allocation"
        FreePool["Free Pin Pool<br/>Tracks unallocated pins"]
        DefaultTrue["default=True<br/>Auto-allocate from pool"]
        PinConsumption["Pin allocated when<br/>default=True used"]
    end
    
    Init --> AddPins
    Init --> AddVoltage
    
    AddPins --> SinglePin
    AddPins --> OptionalPin
    AddPins --> MultiplePins
    AddPins --> RangedPins
    
    AddVoltage --> VoltageSpec
    
    AddPins -.->|"if default=True"| FreePool
    FreePool --> DefaultTrue
    DefaultTrue --> PinConsumption
```

**Sources:** [software/glasgow/applet/__init__.py:144-259]()

### Pin Argument Syntax

The `add_pins_argument()` method supports several usage patterns:

**Single Required Pin:**
```python
access.add_pins_argument(parser, "mosi", required=True)
# Command line: --mosi A0
# Result: args.mosi = GlasgowPin('A', 0)
```

**Single Optional Pin:**
```python
access.add_pins_argument(parser, "cs")
# Command line: --cs A5  or omitted
# Result: args.cs = GlasgowPin('A', 5)  or None
```

**Fixed-Width Pin Group:**
```python
access.add_pins_argument(parser, "data", width=8, required=True)
# Command line: --data A0,A1,A2,A3,A4,A5,A6,A7
# Result: args.data = (GlasgowPin('A', 0), ..., GlasgowPin('A', 7))
```

**Variable-Width Pin Group:**
```python
access.add_pins_argument(parser, "addr", width=range(1, 17))
# Command line: --addr A0,A1,A2  (1-16 pins accepted)
# Result: args.addr = (GlasgowPin('A', 0), GlasgowPin('A', 1), GlasgowPin('A', 2))
```

**Auto-Allocated Pins:**
```python
access.add_pins_argument(parser, "sck", default=True)
# If user doesn't specify, allocates next free pin from pool
# Result: args.sck = GlasgowPin('A', 0)  (if first pin)
```

**Sources:** [software/glasgow/applet/__init__.py:152-245]()

### Voltage Argument Syntax

The `add_voltage_argument()` method accepts several formats:

```python
# Single voltage for all ports
-V 3.3

# Per-port voltages
-V A=5.0,B=3.3

# Sense voltage on port (don't drive)
-V A=SA
```

The method uses `GlasgowVio.parse()` to convert strings into a dictionary mapping port names to voltages.

**Sources:** [software/glasgow/applet/__init__.py:247-252]()

### Argument Validation

The `GlasgowAppletArguments` class validates arguments and provides helpful error messages:

- Pin specifications are parsed via `GlasgowPin.parse()` from the `abstract` module
- Invalid pin names (e.g., `C0`, `A8`) raise `argparse.ArgumentTypeError`
- Pin count mismatches for width constraints raise descriptive errors
- Help text automatically includes defaults and constraints

**Sources:** [software/glasgow/applet/__init__.py:149-245]()

## Applet Tools

Some applets provide offline tools that don't require hardware. These are registered separately and invoked via `glasgow tool <tool-name>`.

```mermaid
graph TB
    subgraph "Tool Registration"
        ToolEntryPoints["[project.entry-points]<br/>glasgow.applet.tool"]
        ToolMetadata["GlasgowAppletToolMetadata<br/>GROUP_NAME='glasgow.applet.tool'"]
    end
    
    subgraph "Tool Base Class"
        ToolInit["GlasgowAppletTool<br/>__init_subclass__(applet=...)<br/>Binds to parent applet"]
        ToolArgs["add_arguments(parser)<br/>Define tool-specific args"]
        ToolRun["async run(args)<br/>Execute tool logic"]
    end
    
    subgraph "Examples"
        Memory25x["memory-25x tool<br/>Decode SPI flash dumps"]
        MemoryPROM["memory-prom tool<br/>Analyze PROM dumps"]
        MemoryFloppy["memory-floppy tool<br/>Process floppy images"]
    end
    
    ToolEntryPoints --> ToolMetadata
    ToolMetadata --> ToolInit
    ToolInit --> ToolArgs
    ToolInit --> ToolRun
    
    ToolInit -.->|"example"| Memory25x
    ToolInit -.->|"example"| MemoryPROM
    ToolInit -.->|"example"| MemoryFloppy
```

**Sources:** [software/glasgow/applet/__init__.py:261-278](), [software/pyproject.toml:163-169]()

### Tool Implementation

Tools are classes that inherit from `GlasgowAppletTool` and use a special `__init_subclass__` hook to associate with their parent applet:

```python
class MyAppletTool(GlasgowAppletTool, applet=MyApplet):
    help = "tool description"
    description = "detailed help text"
    
    @classmethod
    def add_arguments(cls, parser):
        parser.add_argument("input_file", type=argparse.FileType("rb"))
        # ...
    
    async def run(self, args):
        # Tool logic here
        pass
```

The `applet=MyApplet` parameter in the class definition automatically sets `cls.logger` to the parent applet's logger.

**Sources:** [software/glasgow/applet/__init__.py:261-278]()

### Tool Discovery

Tools are discovered via `GlasgowAppletToolMetadata.all()` using the `glasgow.applet.tool` entry point group. The CLI creates a separate subparser for tools under `glasgow tool`.

**Sources:** [software/glasgow/cli.py:253-271](), [software/glasgow/cli.py:817-823]()

## Out-of-Tree Applet Support

Glasgow provides experimental support for applets distributed in separate Python packages. This allows community contributions without modifying the core Glasgow repository.

### Package Structure

Out-of-tree applets must use PEP 420 namespace packages. The directory structure should be:

```
package-name/
├── pyproject.toml
└── glasgowcontrib/
    └── applet/
        └── myapplet/
            └── __init__.py  (contains MyApplet class)
```

**Critical**: Do NOT include `__init__.py` in `glasgowcontrib/` or `glasgowcontrib/applet/`. These are namespace packages that allow multiple packages to contribute to the same namespace.

**Sources:** [examples/out_of_tree/README.md:20-20]()

### Installation

With pipx (recommended for Glasgow):
```bash
pipx inject glasgow ./path/to/package
```

With pip in a virtual environment:
```bash
pip install ./path/to/package
```

**Sources:** [examples/out_of_tree/README.md:5-9]()

### Environment Variable Requirement

Out-of-tree applets require explicit opt-in due to the unstable API:

```bash
export GLASGOW_OUT_OF_TREE_APPLETS=I-am-okay-with-breaking-changes
glasgow run myapplet
```

Without this environment variable, the applet will not be discovered. When it is set, Glasgow logs a warning:

```
W: g.support.plugin: loading out-of-tree plugin 'package-name'; 
   plugin API is currently unstable and subject to change without warning
```

**Sources:** [software/glasgow/support/plugin.py:87-91](), [examples/out_of_tree/README.md:12-18]()

### Loadability Check

The `PluginMetadata._loadable()` class method determines if an entry point should be loaded:

1. **In-Tree Check**: If `entry_point.dist.name == "glasgow"`, always load
2. **Environment Variable Check**: If `GLASGOW_OUT_OF_TREE_APPLETS=I-am-okay-with-breaking-changes`, load with warning
3. **Rejection**: Otherwise, silently exclude from discovery

This prevents accidental breakage of external applets when Glasgow's internal APIs change.

**Sources:** [software/glasgow/support/plugin.py:82-93]()

## Dependency Management

The plugin system integrates with Python's packaging system to handle optional dependencies and provide clear installation instructions when requirements are missing.

### Optional Dependency Groups

Glasgow defines optional dependency groups in `pyproject.toml`:

```toml
[project.optional-dependencies]
builtin-toolchain = ["amaranth-yosys", "yowasp-runtime>=1.42", ...]
http = ["aiohttp>=3.9.0,<3.12.0", "aiohttp-remotes>=1.2,<2"]
numpy = ["numpy~=2.2", "matplotlib~=3.10"]
```

Applets can declare they require an optional dependency group:

```toml
[project.entry-points."glasgow.applet"]
audio-yamaha-opx = "glasgow.applet.audio.yamaha_opx:AudioYamahaOPxApplet [http]"
memory-floppy = "glasgow.applet.memory.floppy:MemoryFloppyAppletTool [numpy]"
```

**Sources:** [software/pyproject.toml:58-81](), [software/pyproject.toml:154-166]()

### Requirement Validation Process

```mermaid
graph TB
    subgraph "Parse Requirements"
        EntryPoint["Entry Point<br/>'MyApplet [http]'"]
        ExtractExtras["Extract extras=['http']"]
        ParseDistReqs["Parse distribution.requires"]
        FilterByExtra["Filter requirements where<br/>marker.evaluate({'extra': 'http'})"]
    end
    
    subgraph "Check Installation"
        ForEach["For each requirement"]
        GetVersion["importlib.metadata.version(name)"]
        CheckVersion["specifier.contains(version)"]
        TrackUnmet["Add to unmet_requirements"]
    end
    
    subgraph "Generate User Feedback"
        UnmetEmpty{"unmet_requirements<br/>empty?"}
        SuccessSynopsis["synopsis = class.help<br/>available = True"]
        FailSynopsis["synopsis = '/!\\ unavailable...'<br/>description shows install command"]
    end
    
    EntryPoint --> ExtractExtras
    ExtractExtras --> ParseDistReqs
    ParseDistReqs --> FilterByExtra
    FilterByExtra --> ForEach
    
    ForEach --> GetVersion
    GetVersion -->|"PackageNotFoundError"| TrackUnmet
    GetVersion -->|"version found"| CheckVersion
    CheckVersion -->|"not satisfied"| TrackUnmet
    CheckVersion -->|"satisfied"| ForEach
    
    TrackUnmet --> UnmetEmpty
    ForEach --> UnmetEmpty
    
    UnmetEmpty -->|"yes"| SuccessSynopsis
    UnmetEmpty -->|"no"| FailSynopsis
```

**Sources:** [software/glasgow/support/plugin.py:16-53](), [software/glasgow/support/plugin.py:108-146]()

### Installation Command Generation

When requirements are unmet, the system generates installation commands appropriate to the user's environment:

1. **Detect Environment**:
   - Check for `pipx_metadata.json` in Python's data directory → pipx installation
   - Check for `pyvenv.cfg` → virtual environment
   - Otherwise → user installation

2. **Generate Command**:
   - pipx: `pipx inject glasgow 'requirement1' 'requirement2'`
   - venv: `pip install 'requirement1' 'requirement2'`
   - user: `pip install --user 'requirement1' 'requirement2'`

3. **Display in Help**:
   - Short form in `glasgow --help` applet list
   - Long form in `glasgow run <applet> --help` with full explanation

**Sources:** [software/glasgow/support/plugin.py:45-52](), [software/glasgow/support/plugin.py:136-145]()

### CI Testing with Multiple Dependency Versions

The CI system tests Glasgow with both minimal and latest dependency versions:

- **Minimal**: Uses `pdm.min.lock`, generated with `--strategy direct_minimal_versions`
- **Latest**: Uses `pdm.lock`, generated with default strategy

This ensures Glasgow works across its entire supported dependency version range.

**Sources:** [.github/workflows/main.yml:32-109](), [software/pyproject.toml:184-186]()

---

# Page: Hardware Assembly and Communication

# Hardware Assembly and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/abstract.py](software/glasgow/abstract.py)
- [software/glasgow/gateware/analyzer.py](software/glasgow/gateware/analyzer.py)
- [software/glasgow/gateware/fx2_crossbar.py](software/glasgow/gateware/fx2_crossbar.py)
- [software/glasgow/hardware/assembly.py](software/glasgow/hardware/assembly.py)
- [software/glasgow/legacy.py](software/glasgow/legacy.py)
- [software/glasgow/simulation/assembly.py](software/glasgow/simulation/assembly.py)

</details>



## Overview

The Hardware Assembly layer provides the core abstraction between applet gateware/software and the physical Glasgow hardware. The `HardwareAssembly` class manages FPGA configuration, USB communication pipes, register access, pin allocation, and voltage control. It implements the `AbstractAssembly` interface, which also has a `SimulationAssembly` implementation for testing applets without physical hardware.

This layer handles:
- **Pin allocation and configuration** - Managing GPIO pins across ports A and B
- **USB pipe management** - Bidirectional data streaming via IN/OUT FIFOs
- **Register access** - I2C-based control/status register interface to FPGA
- **Voltage control** - Configurable I/O voltage per port (1.8V - 5V)
- **Gateware integration** - Building and loading FPGA bitstreams
- **Simulation support** - Testing applets without hardware

The assembly layer bridges the gap between high-level applet code and low-level hardware primitives, providing a consistent interface regardless of whether the target is real hardware or simulation.

## TaskQueue System

The `TaskQueue` class serves as the foundation for managing asynchronous operations in Glasgow's communication layer. It addresses the critical challenge of maintaining low-latency communication while preventing buffer overflows in real-time data acquisition scenarios.

### Core Architecture

The `TaskQueue` manages asyncio tasks using a two-stage system: live tasks currently executing and completed tasks awaiting result processing.

```mermaid
graph TD
    subgraph "TaskQueue Internal State"
        Live["_live: set()"]
        Done["_done: deque()"]
        WaitTime["_wait_time: float"]
        WaitCount["_wait_count: int"]
    end
    
    subgraph "Task Lifecycle"
        Submit["submit(coro)"]
        Callback["_callback(future)"]
        Poll["poll()"]
        WaitOne["wait_one()"]
        WaitAll["wait_all()"]
    end
    
    subgraph "AsyncIO Integration"
        EnsureFuture["asyncio.ensure_future()"]
        AddCallback["future.add_done_callback()"]
        Wait["asyncio.wait()"]
    end
    
    Submit --> EnsureFuture
    EnsureFuture --> Live
    EnsureFuture --> AddCallback
    AddCallback --> Callback
    Callback --> Done
    
    Poll --> Done
    WaitOne --> Wait
    WaitOne --> Poll
    WaitAll --> Wait
    WaitAll --> Poll
    
    Wait --> WaitTime
    Wait --> WaitCount
```

Sources: [software/glasgow/support/task_queue.py:1-115]()

### Task Submission and Management

The `TaskQueue.submit()` method wraps coroutines in asyncio futures and tracks them through completion:

| Method | Purpose | Usage Pattern |
|--------|---------|---------------|
| `submit(coro)` | Queue a coroutine for execution | Submit read/write operations |
| `poll()` | Process completed tasks | Called regularly to propagate exceptions |
| `wait_one()` | Wait for at least one task completion | Blocking wait for next result |
| `wait_all()` | Wait for all pending tasks | Cleanup and synchronization |
| `cancel()` | Cancel all tasks and cleanup | Error handling and shutdown |

The task callback mechanism automatically moves completed futures from the live set to the done queue [software/glasgow/support/task_queue.py:25-27]().

### Low-Latency Pipeline Management

The `TaskQueue` is specifically designed for scenarios requiring continuous data flow without buffer overflow:

```mermaid
graph LR
    subgraph "Traditional Approach"
        SingleRead["Single Large Read"] --> BufferOverflow["Buffer Overflow Risk"]
        SmallLoop["Small Reads in Loop"] --> RuntimeDelay["Runtime Delays"]
    end
    
    subgraph "TaskQueue Approach"
        PipelineSubmit["Pipeline Multiple Small Reads"]
        ImmediateResubmit["Immediate Resubmission"]
        ContinuousFlow["Continuous Data Flow"]
        
        PipelineSubmit --> ImmediateResubmit
        ImmediateResubmit --> ContinuousFlow
    end
    
    subgraph "Benefits"
        LowLatency["Low Latency"]
        NoOverflow["No Buffer Overflow"]
        RealTimeCapable["Real-time Capable"]
    end
    
    ContinuousFlow --> LowLatency
    ContinuousFlow --> NoOverflow
    ContinuousFlow --> RealTimeCapable
```

Sources: [software/glasgow/support/task_queue.py:10-18]()

### Performance Monitoring

The `TaskQueue` provides built-in performance metrics for monitoring communication efficiency:

- `total_wait_time`: Accumulated time spent waiting for task completion [software/glasgow/support/task_queue.py:106-108]()
- `total_wait_count`: Number of blocking wait operations [software/glasgow/support/task_queue.py:111-114]()

These metrics help identify communication bottlenecks and optimize data pipeline performance.

## Async Operation Management

The Device Communication Layer leverages Python's asyncio framework to manage concurrent hardware operations efficiently. The system uses cooperative multitasking to handle multiple simultaneous communications without blocking.

### Exception Propagation

Exception handling in the `TaskQueue` ensures that hardware communication errors are properly propagated to calling code:

```mermaid
graph TD
    subgraph "Exception Flow"
        TaskException["Task Raises Exception"]
        CallbackCapture["_callback() Captures"]
        DoneQueue["Added to _done Queue"]
        PollProcess["poll() Processes"]
        ExceptionRaise["Exception Re-raised"]
    end
    
    subgraph "Cancellation Handling"
        CancelRequest["cancel() Called"]
        TaskCancel["Tasks Cancelled"]
        WaitCompletion["Wait for Completion"]
        FirstException["First Exception Saved"]
        CleanupOthers["Other Exceptions Consumed"]
    end
    
    TaskException --> CallbackCapture
    CallbackCapture --> DoneQueue
    DoneQueue --> PollProcess
    PollProcess --> ExceptionRaise
    
    CancelRequest --> TaskCancel
    TaskCancel --> WaitCompletion
    WaitCompletion --> FirstException
    FirstException --> CleanupOthers
```

Sources: [software/glasgow/support/task_queue.py:38-59](), [software/glasgow/support/task_queue.py:68-72]()

### Memory Management

The `TaskQueue` implements proper cleanup to prevent memory leaks in long-running operations. The `poll()` method must be called regularly to process completed tasks and free associated resources [software/glasgow/support/task_queue.py:61-72]().

## Communication Abstractions

The Device Communication Layer provides abstractions that isolate applets from low-level USB communication details. While the specific implementation details reside in lower layers, this layer manages the async interfaces and data flow coordination.

### Data Pipeline Architecture

```mermaid
graph TB
    subgraph "Applet Layer"
        AppletRead["Applet Read Request"]
        AppletWrite["Applet Write Request"]
        AppletCallback["Applet Callback"]
    end
    
    subgraph "TaskQueue Management"
        SubmitRead["submit(read_coro)"]
        SubmitWrite["submit(write_coro)"]
        WaitResults["wait_one() / poll()"]
    end
    
    subgraph "Device Abstraction"
        DeviceAPI["GlasgowDevice API"]
        USBAbstraction["USB Communication"]
        HardwareBuffer["Hardware Buffers"]
    end
    
    AppletRead --> SubmitRead
    AppletWrite --> SubmitWrite
    SubmitRead --> DeviceAPI
    SubmitWrite --> DeviceAPI
    DeviceAPI --> USBAbstraction
    USBAbstraction --> HardwareBuffer
    
    HardwareBuffer --> USBAbstraction
    USBAbstraction --> DeviceAPI
    DeviceAPI --> WaitResults
    WaitResults --> AppletCallback
```

Sources: [software/glasgow/support/task_queue.py:29-36]()

### Async Context Management

The communication layer ensures proper resource cleanup through async context managers and cancellation support. The `TaskQueue.cancel()` method provides coordinated shutdown of all pending operations [software/glasgow/support/task_queue.py:38-59]().

## Integration with Applet System

The Device Communication Layer serves as the bridge between high-level applet logic and hardware communication primitives. Applets use the `TaskQueue` to manage multiple concurrent operations such as:

- Continuous data streaming from hardware buffers
- Simultaneous read/write operations on different channels  
- Pipelined command sequences with dependency management
- Real-time protocol analysis with minimal latency

The queue's boolean and length operators enable applets to monitor communication state and adjust their behavior accordingly [software/glasgow/support/task_queue.py:97-103]().

Sources: [software/glasgow/support/task_queue.py:1-115]()

---

# Page: Gateware Architecture

# Gateware and Hardware Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/src/applets/interface/i2c_controller.rst](docs/manual/src/applets/interface/i2c_controller.rst)
- [software/glasgow/applet/interface/i2c_controller/__init__.py](software/glasgow/applet/interface/i2c_controller/__init__.py)
- [software/glasgow/applet/interface/i2c_controller/test.py](software/glasgow/applet/interface/i2c_controller/test.py)
- [software/glasgow/applet/interface/uart/__init__.py](software/glasgow/applet/interface/uart/__init__.py)
- [software/glasgow/gateware/__init__.py](software/glasgow/gateware/__init__.py)
- [software/glasgow/gateware/analyzer.py](software/glasgow/gateware/analyzer.py)
- [software/glasgow/gateware/fx2_crossbar.py](software/glasgow/gateware/fx2_crossbar.py)
- [software/glasgow/gateware/i2c.py](software/glasgow/gateware/i2c.py)
- [software/glasgow/gateware/uart.py](software/glasgow/gateware/uart.py)

</details>



This page documents the FPGA gateware components, event analysis systems, trace decoders, and hardware abstraction layers that bridge between Glasgow's software framework and physical hardware. The gateware is implemented using Amaranth HDL and provides real-time event processing, hardware register access, and data streaming capabilities.

For information about applet-level hardware abstractions and assembly patterns, see [Applet System Architecture](#4.2). For details about the underlying FX2 firmware and USB communication, see [Firmware Layer](#3).

## Event Analysis System Architecture

The Glasgow gateware includes a sophisticated event analysis system designed to observe parallel, bursty processes in real-time while gracefully handling continuous event streams through throttling mechanisms.

### Event Analysis Components

```mermaid
graph TD
    subgraph "Event Analysis Gateware"
        EventSource[EventSource<br/>"Individual event generator"]
        EventAnalyzer[EventAnalyzer<br/>"Real-time event processor"]  
        OutputFIFO[output_fifo<br/>"8-bit output stream"]
    end
    
    subgraph "Event Processing Pipeline"
        EventFIFO[event_fifo<br/>"SyncFIFOBuffered"]
        DelayFIFO[delay_fifo<br/>"Timestamp compression"]
        DataFIFOs[event_data_fifos<br/>"Per-source data storage"]
    end
    
    subgraph "Flow Control"
        ThrottleCtrl[throttle_control<br/>"FIFO level monitoring"]
        PriorityEncoder[_PriorityEncoder<br/>"Event arbitration"]
        PriorityDecoder[_PriorityDecoder<br/>"Event selection"]
    end
    
    subgraph "Host Software"
        TraceDecoder[TraceDecoder<br/>"Stream parser"]
        EventTimeline[event_timeline<br/>"Timestamped events"]
    end
    
    EventSource --> EventAnalyzer
    EventAnalyzer --> EventFIFO
    EventAnalyzer --> DelayFIFO  
    EventAnalyzer --> DataFIFOs
    EventAnalyzer --> ThrottleCtrl
    EventAnalyzer --> PriorityEncoder
    EventAnalyzer --> PriorityDecoder
    EventAnalyzer --> OutputFIFO
    OutputFIFO --> TraceDecoder
    TraceDecoder --> EventTimeline
```

The `EventAnalyzer` class implements a resource-efficient design that separates event occurrence from event data, using timestamp compression to minimize FIFO usage. Events are only stored when they occur, with delay counters tracking time between events.

Sources: [software/glasgow/gateware/analyzer.py:91-371]()

### Event Source Configuration

```mermaid
graph LR
    subgraph "EventSource Configuration"
        SourceConfig[EventSource<br/>name, kind, width, fields]
        ChangeEvents[kind="change"<br/>"State transitions"]
        StrobeEvents[kind="strobe"<br/>"Pulse events"]
        FieldMapping[fields<br/>"Data field definitions"]
    end
    
    subgraph "Data Storage"
        ZeroWidth[width=0<br/>"No data storage"]
        DataFIFO[SyncFIFOBuffered<br/>"width × depth"]
        DepthCalc[_depth_for_width<br/>"Optimized FIFO sizing"]
    end
    
    SourceConfig --> ChangeEvents
    SourceConfig --> StrobeEvents
    SourceConfig --> FieldMapping
    SourceConfig --> ZeroWidth
    SourceConfig --> DataFIFO
    DataFIFO --> DepthCalc
```

Event sources support two kinds of events: `"change"` events that capture state transitions and `"strobe"` events that mark discrete occurrences. The system automatically sizes data FIFOs based on width requirements to efficiently use block RAM resources.

Sources: [software/glasgow/gateware/analyzer.py:58-89](), [software/glasgow/gateware/analyzer.py:114-126]()

### Trace Protocol and Decoding  

The event analyzer outputs a compressed binary protocol that encodes timestamps, events, and flow control information:

| Report Type | Encoding | Purpose |
|-------------|----------|---------|
| `REPORT_DELAY` | `0b10xxxxxx` | Timestamp delta (7-bit segments) |
| `REPORT_EVENT` | `0b01xxxxxx` | Event occurrence + source ID |
| `REPORT_SPECIAL` | `0b00xxxxxx` | Control messages (throttle, done, overrun) |

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> DELAY: delay_bytes
    DELAY --> DELAY: more_delay_bytes
    DELAY --> EVENT: event_byte
    DELAY --> SPECIAL: throttle/done/overrun
    EVENT --> EVENT_DATA: has_event_data
    EVENT_DATA --> EVENT_DATA: more_data_bytes
    EVENT_DATA --> IDLE: data_complete
    EVENT --> IDLE: no_data
    SPECIAL --> IDLE: control_processed
    IDLE --> DONE: special_done
    DELAY --> OVERRUN: special_overrun
```

The `TraceDecoder` class parses this protocol incrementally, maintaining state across data chunks and reconstructing absolute timestamps from compressed deltas.

Sources: [software/glasgow/gateware/analyzer.py:10-20](), [software/glasgow/gateware/analyzer.py:378-515]()

## Hardware Device Abstraction

The `GlasgowDevice` class provides the primary hardware abstraction layer, managing USB communication, FPGA configuration, and hardware control functions.

### Device Communication Stack

```mermaid
graph TD
    subgraph "Python Application Layer"
        AppletCode[Applet Code<br/>"User applications"]
        DeviceAPI[GlasgowDevice<br/>"Hardware abstraction"]
    end
    
    subgraph "USB Communication"
        ControlTransfers[control_read/write<br/>"Configuration & registers"]
        BulkTransfers[bulk_read/write<br/>"Data streaming"]
        TransferQueue[_do_transfer<br/>"Async USB operations"]
    end
    
    subgraph "Hardware Control"
        FPGAConfig[download_bitstream<br/>"FPGA configuration"]
        RegisterAccess[read/write_register<br/>"FPGA register I/O"]
        VoltageControl[set_voltage/measure_voltage<br/>"I/O voltage management"]
        EEPROMAccess[read/write_eeprom<br/>"Configuration storage"]
    end
    
    subgraph "USB Device Management"
        DeviceEnum[_enumerate_devices<br/>"Device discovery"]
        FirmwareLoad[firmware_data<br/>"FX2 firmware upload"]
        PollerThread[_PollerThread<br/>"Event handling"]
    end
    
    AppletCode --> DeviceAPI
    DeviceAPI --> ControlTransfers
    DeviceAPI --> BulkTransfers
    ControlTransfers --> TransferQueue
    BulkTransfers --> TransferQueue
    DeviceAPI --> FPGAConfig
    DeviceAPI --> RegisterAccess
    DeviceAPI --> VoltageControl
    DeviceAPI --> EEPROMAccess
    DeviceAPI --> DeviceEnum
    DeviceAPI --> FirmwareLoad
    DeviceAPI --> PollerThread
```

The device abstraction handles automatic firmware loading, device enumeration, and provides async-friendly interfaces for all hardware operations.

Sources: [software/glasgow/hardware/device.py:79-700]()

### FPGA Configuration and Register Access

```mermaid
graph LR
    subgraph "FPGA Management"
        BitstreamDownload[download_bitstream<br/>"REQ_FPGA_CFG"]
        BitstreamID[bitstream_id<br/>"REQ_BITSTREAM_ID"] 
        HealthCheck[magic_check<br/>"Register 0x00 = 0xa5"]
    end
    
    subgraph "Register Interface"
        RegisterRead[read_register<br/>"REQ_REGISTER"]
        RegisterWrite[write_register<br/>"REQ_REGISTER"]
        StatusCheck[_status<br/>"REQ_STATUS"]
    end
    
    subgraph "Status Flags"
        FPGA_RDY[ST_FPGA_RDY<br/>"FPGA configured"]
        ST_ERROR[ST_ERROR<br/>"Operation error"]
        ST_ALERT[ST_ALERT<br/>"Voltage alert"]
    end
    
    BitstreamDownload --> BitstreamID
    BitstreamID --> HealthCheck
    RegisterRead --> StatusCheck
    RegisterWrite --> StatusCheck
    StatusCheck --> FPGA_RDY
    StatusCheck --> ST_ERROR
    StatusCheck --> ST_ALERT
```

FPGA configuration includes automatic health checking through a magic number read from register 0x00, ensuring proper configuration and I2C bus functionality.

Sources: [software/glasgow/hardware/device.py:464-490](), [software/glasgow/hardware/device.py:681-699]()

## FIFO and Data Flow Management

The FX2 firmware provides FIFO management for data streaming between the FPGA and host, with configurable endpoint assignments and buffering strategies.

### FX2 FIFO Configuration  

```mermaid
graph TD
    subgraph "FIFO Initialization"
        FIFOInit[fifo_init<br/>"Basic FIFO setup"]
        PinConfig[FIFOPINPOLAR/PINFLAGSAB<br/>"Control signal polarity"]
        BusWidth[8-bit_bus<br/>"EP2/4/6/8FIFOCFG"]
    end
    
    subgraph "Endpoint Configuration"
        EP2OUT[EP2CFG<br/>"OUT BULK 512B"]
        EP4OUT[EP4CFG<br/>"OUT BULK 512B"]  
        EP6IN[EP6CFG<br/>"IN BULK 512B"]
        EP8IN[EP8CFG<br/>"IN BULK 512B"]
    end
    
    subgraph "Buffering Strategy"
        TwoEP[two_ep=true<br/>"EP2/6 quad buffered"]
        FourEP[two_ep=false<br/>"All endpoints double buffered"]
        BufferReset[fifo_reset<br/>"Manual FIFO clearing"]
    end
    
    FIFOInit --> PinConfig
    FIFOInit --> BusWidth
    FIFOInit --> EP2OUT
    FIFOInit --> EP4OUT  
    FIFOInit --> EP6IN
    FIFOInit --> EP8IN
    EP2OUT --> TwoEP
    EP6IN --> TwoEP
    EP4OUT --> FourEP
    EP8IN --> FourEP
    TwoEP --> BufferReset
    FourEP --> BufferReset
```

The firmware supports two operational modes: two-endpoint mode with quad buffering for high-throughput applications, and four-endpoint mode with double buffering for complex protocols requiring multiple data channels.

Sources: [firmware/fifo.c:5-39](), [firmware/fifo.c:41-77](), [firmware/fifo.c:79-136]()

### FIFO Reset and Flow Control

| Endpoint | Direction | Buffer Mode | Flag Assignment |
|----------|-----------|-------------|-----------------|
| EP2 | OUT | Double/Quad | FLAGA (~EF) |
| EP4 | OUT | Double | FLAGB (~EF) |  
| EP6 | IN | Double/Quad | FLAGC (~FF) |
| EP8 | IN | Double | FLAGD (~FF) |

The reset procedure ensures proper FIFO state by clearing all buffers and configuring flow control flags. The `_AUTOOUT` and `_ZEROLENIN` modes enable automatic packet handling for streaming applications.

Sources: [firmware/fifo.c:79-136]()

## Hardware Assembly Pattern

Glasgow uses an abstract assembly pattern to provide consistent interfaces for both real hardware and simulation environments, enabling comprehensive testing without physical devices.

```mermaid
graph TD
    subgraph "Abstract Assembly Interface"
        AbstractAssembly[AbstractAssembly<br/>"Common interface"]
        ResourceAllocation[resource_allocation<br/>"Pin and peripheral management"]
        SignalBinding[signal_binding<br/>"HDL signal connections"]
    end
    
    subgraph "Hardware Implementation"
        HardwareAssembly[HardwareAssembly<br/>"Real device backend"]
        GlasgowDevice[GlasgowDevice<br/>"USB device interface"]
        FPGABitstream[bitstream_generation<br/>"Amaranth synthesis"]
    end
    
    subgraph "Simulation Implementation"  
        SimulationAssembly[SimulationAssembly<br/>"Testing backend"]
        VirtualDevice[virtual_device<br/>"Simulated hardware"]
        TestBench[test_bench<br/>"HDL simulation"]
    end
    
    AbstractAssembly --> ResourceAllocation
    AbstractAssembly --> SignalBinding
    AbstractAssembly --> HardwareAssembly
    AbstractAssembly --> SimulationAssembly
    HardwareAssembly --> GlasgowDevice
    HardwareAssembly --> FPGABitstream
    SimulationAssembly --> VirtualDevice
    SimulationAssembly --> TestBench
```

This pattern allows applets to be developed and tested using identical interfaces, with the assembly implementation handling the differences between hardware and simulation environments.

Sources: References to assembly patterns appear throughout the system architecture diagrams

## Integration with Amaranth HDL

The gateware components are implemented using Amaranth HDL, providing a Python-based hardware description language that integrates naturally with Glasgow's software framework. The `EventAnalyzer` demonstrates advanced HDL patterns including:

- **Finite State Machines**: Complex serialization state machine for trace output
- **FIFO Management**: Automatic depth calculation and throttling based on utilization  
- **Priority Encoding**: Hardware-efficient event arbitration using priority encoders
- **Resource Optimization**: Block RAM usage optimization through strategic FIFO sizing

The gateware provides the critical bridge between Glasgow's high-level Python applet framework and the low-level FPGA hardware, enabling real-time signal processing and protocol implementation while maintaining the flexibility needed for a universal digital interface tool.

Sources: [software/glasgow/gateware/analyzer.py:1-515]()

---

# Page: FX2 Crossbar and USB Interface

# FX2 Crossbar and USB Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/gateware/analyzer.py](software/glasgow/gateware/analyzer.py)
- [software/glasgow/gateware/fx2_crossbar.py](software/glasgow/gateware/fx2_crossbar.py)

</details>



## Purpose and Scope

This document describes the `FX2Crossbar` gateware component, which provides the interface between the FX2 microcontroller's USB endpoints and FPGA-side FIFOs. The crossbar manages up to four USB endpoints (two OUT, two IN), handles packetization, compensates for timing pipelining, and implements flow control to maintain high-speed USB data transfer.

For information about the FX2 firmware that configures USB endpoints and manages the physical USB connection, see [Firmware Layer](#3). For details on how applet gateware uses the FIFOs provided by the crossbar, see [Gateware Architecture](#5). For trace capture and debugging, see [Event Analyzer and Trace Capture](#5.2).

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:1-152]()

## System Overview

The FX2Crossbar coordinates data transfers between the FX2 microcontroller's synchronous parallel FIFO interface and FPGA-side stream interfaces. The FX2 microcontroller can only access one FIFO at a time, so the crossbar implements round-robin arbitration to maximize throughput when multiple data streams are active.

```mermaid
graph TB
    subgraph "FX2 Microcontroller"
        USB["USB Bulk Endpoints<br/>EP2OUT, EP4OUT<br/>EP6IN, EP8IN"]
    end
    
    subgraph "Physical Interface - _FX2Bus"
        ParallelBus["16-bit Parallel Bus<br/>SLRD, SLWR, PKTEND<br/>FIFOADR[1:0]<br/>FLAG[3:0]"]
    end
    
    subgraph "FX2Crossbar Component"
        RoundRobin["Round-Robin FSM<br/>SWITCH → DRIVE → SETUP → XFER"]
        INLogic["IN FIFO Logic<br/>Level Tracking<br/>ZLP Generation"]
        OUTLogic["OUT FIFO Logic<br/>Skid Buffering<br/>Pipeline Compensation"]
    end
    
    subgraph "FPGA-Side FIFOs"
        INFIFO0["_INFIFO[0]<br/>EP6IN"]
        INFIFO1["_INFIFO[1]<br/>EP8IN"]
        OUTFIFO0["_OUTFIFO[0]<br/>EP2OUT"]
        OUTFIFO1["_OUTFIFO[1]<br/>EP4OUT"]
    end
    
    subgraph "Applet Gateware"
        AppletStreams["Stream Interfaces<br/>in_eps[0..1].data<br/>out_eps[0..1].data"]
    end
    
    USB <--> ParallelBus
    ParallelBus <--> RoundRobin
    RoundRobin --> INLogic
    RoundRobin --> OUTLogic
    INLogic <--> INFIFO0
    INLogic <--> INFIFO1
    OUTLogic <--> OUTFIFO0
    OUTLogic <--> OUTFIFO1
    INFIFO0 <--> AppletStreams
    INFIFO1 <--> AppletStreams
    OUTFIFO0 <--> AppletStreams
    OUTFIFO1 <--> AppletStreams
```

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:1-152]()

## Component Architecture

The FX2Crossbar is implemented as a hierarchical set of components:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `FX2Crossbar` | Top-level coordinator | Round-robin arbitration, FSM control |
| `_INFIFO` | IN endpoint management | Level tracking, flush control, ZLP generation |
| `_OUTFIFO` | OUT endpoint management | Skid buffer (depth=3) for pipeline compensation |
| `_FX2Bus` | Physical interface | DDR input capture, 3-cycle pipeline delay |

```mermaid
graph TB
    FX2Crossbar["FX2Crossbar<br/>(wiring.Component)"]
    
    FX2Crossbar --> Bus["_FX2Bus<br/>Physical Interface"]
    FX2Crossbar --> IN0["_INFIFO[0]<br/>ResetInserter"]
    FX2Crossbar --> IN1["_INFIFO[1]<br/>ResetInserter"]
    FX2Crossbar --> OUT0["_OUTFIFO[0]<br/>ResetInserter"]
    FX2Crossbar --> OUT1["_OUTFIFO[1]<br/>ResetInserter"]
    
    IN0 --> INLogic["stream.Signature(8)<br/>w, r interfaces<br/>flush, queued<br/>complete, pending"]
    IN1 --> INLogic
    
    OUT0 --> OUTLogic["SkidBuffer<br/>depth=3<br/>stream.Signature(8)"]
    OUT1 --> OUTLogic
    
    Bus --> BusSignals["fifoadr: In(2)<br/>data: Buffer(io, 8)<br/>sloe, slrd, slwr, pend: In(1)<br/>flag: Out(4)<br/>addr_p, slrd_p: Out(2, 1)<br/>nrdy_i, nrdy_o: In/Out(4)"]
```

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:158-239](), [software/glasgow/gateware/fx2_crossbar.py:241-312](), [software/glasgow/gateware/fx2_crossbar.py:314-337]()

## Timing and Pipelining Compensation

The FX2-to-FPGA interface introduces timing challenges due to the need for registered I/O and the mismatch between FX2 output timing and iCE40 input capture windows.

### Pipeline Stages

```mermaid
graph LR
    subgraph "Cycle 0"
        FX2_Out["FX2 Outputs<br/>FIFODATA, FLAG"]
    end
    
    subgraph "Cycle 1"
        DDR_Capture["DDR Capture<br/>(negedge)"]
    end
    
    subgraph "Cycle 2"
        Fabric_Reg["Fabric Register"]
    end
    
    subgraph "Cycle 3"
        FPGA_Logic["FPGA Logic<br/>Sees Data"]
    end
    
    FX2_Out --> DDR_Capture
    DDR_Capture --> Fabric_Reg
    Fabric_Reg --> FPGA_Logic
```

The system compensates for this 3-cycle latency differently for IN and OUT directions:

| Direction | Latency Impact | Compensation Strategy |
|-----------|---------------|----------------------|
| **IN (Device→Host)** | Full flag arrives late; could cause overflow | Track FIFO level on FPGA with counter (`queued` signal) |
| **OUT (Host→Device)** | Read strobe deasserts late; extra bytes captured | Use 3-deep skid buffer to absorb spurious reads |

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:10-76]()

### Physical Bus Interface Implementation

The `_FX2Bus` component implements DDR input capture on the negative clock edge to match FX2 timing requirements:

```mermaid
graph TB
    subgraph "FX2 Pads"
        FIFOADR["pads.fifoadr"]
        SLOE["pads.sloe"]
        SLRD["pads.slrd"]
        SLWR["pads.slwr"]
        PKTEND["pads.pktend"]
        FD["pads.fd (bidirectional)"]
        FLAG["pads.flag"]
    end
    
    subgraph "IO Buffers"
        FFBuf_FIFOADR["FFBuffer('o')<br/>SDR Output"]
        FFBuf_SLOE["FFBuffer('o')"]
        FFBuf_SLRD["FFBuffer('o')"]
        FFBuf_SLWR["FFBuffer('o')"]
        FFBuf_PKTEND["FFBuffer('o')"]
        DDRBuf_FD["DDRBuffer('io')<br/>DDR Bidirectional"]
        DDRBuf_FLAG["DDRBuffer('i')<br/>DDR Input<br/>negedge capture"]
    end
    
    subgraph "Internal Signals"
        addr["addr: In(2)"]
        sloe["sloe: In(1)"]
        slrd["slrd: In(1)"]
        slwr["slwr: In(1)"]
        pend["pend: In(1)"]
        data["data: Buffer.Signature"]
        flag["flag: Out(4)"]
        addr_p["addr_p: Out(2)<br/>3-cycle delayed"]
        slrd_p["slrd_p: Out(1)<br/>3-cycle delayed"]
    end
    
    FIFOADR --> FFBuf_FIFOADR
    SLOE --> FFBuf_SLOE
    SLRD --> FFBuf_SLRD
    SLWR --> FFBuf_SLWR
    PKTEND --> FFBuf_PKTEND
    FD <--> DDRBuf_FD
    FLAG --> DDRBuf_FLAG
    
    FFBuf_FIFOADR --> addr
    FFBuf_SLOE --> sloe
    FFBuf_SLRD --> slrd
    FFBuf_SLWR --> slwr
    FFBuf_PKTEND --> pend
    DDRBuf_FD --> data
    DDRBuf_FLAG --> flag
    
    addr --> addr_p
    slrd --> slrd_p
```

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:265-311]()

## IN FIFO Management

The `_INFIFO` component manages device-to-host (IN) data transfers with precise tracking of FX2-side buffer state to generate optimal USB packets.

### IN FIFO State Tracking

```mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> Accumulating: r.valid & r.ready
    Accumulating --> Accumulating: r.valid & r.ready<br/>queued++
    Accumulating --> Complete: queued >= 512
    Complete --> Flushing: flushed signal
    Accumulating --> Pending: flush | timeout
    Pending --> Flushing: flushed signal
    Flushing --> Empty: queued < 512
    Flushing --> ZLP_Pending: queued == 512
    ZLP_Pending --> ZLP_Flushing: flushed signal
    ZLP_Flushing --> Empty
```

| Signal | Type | Purpose |
|--------|------|---------|
| `w`, `r` | `stream.Signature(8)` | Standard stream interfaces |
| `flush` | `In(1)` | Request to send incomplete packet |
| `queued` | `Out(range(513))` | Number of bytes in FX2-side buffer |
| `complete` | `Out(1)` | Set when 512 bytes accumulated (full packet) |
| `pending` | `Out(1)` | Set when incomplete packet ready to send |
| `flushed` | `In(1)` | Acknowledgment that PKTEND was asserted |

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:158-212]()

### Automatic Flush Timer

The IN FIFO includes an automatic flush mechanism to prevent data from sitting in hardware buffers indefinitely:

```python
# Flush after 125 µs (one USB microframe) of inactivity
timer = Signal(16, init=int(125e-6 * platform.default_clk_frequency))
```

This ensures that incomplete packets are sent promptly, improving perceived latency while still prioritizing maximum-length packets for throughput.

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:186-193]()

## OUT FIFO Management

The `_OUTFIFO` component manages host-to-device (OUT) data transfers using a skid buffer to handle the 3-cycle pipeline latency.

### Skid Buffer Architecture

```mermaid
graph LR
    subgraph "OUT Pipeline"
        FX2["FX2 FIFO"]
        Delay3["3-Cycle<br/>Pipeline<br/>Delay"]
        SkidBuf["SkidBuffer<br/>depth=3"]
        MainFIFO["Applet FIFO<br/>(external)"]
    end
    
    FX2 -->|"SLRD asserted"| Delay3
    Delay3 -->|"w.valid<br/>w.payload"| SkidBuf
    SkidBuf -->|"absorbed<br/>spurious<br/>writes"| MainFIFO
    
    MainFIFO -.->|"w.ready<br/>(late by 3 cycles)"| FX2
```

The skid buffer absorbs up to 3 bytes that may arrive after the FPGA deasserts the read strobe. This is necessary because:

1. The FPGA observes `flag` (empty status) 3 cycles after FX2 outputs it
2. When the applet FIFO becomes full, the FPGA deasserts `slrd`
3. But this deasserted `slrd` takes 3 cycles to take effect at the FX2
4. During those 3 cycles, up to 3 more bytes arrive

**Note:** The `_OUTFIFO.w` interface does **not** conform to standard stream invariants. The `w.valid` signal may be asserted even when `w.ready` is low (within the skid buffer depth), but writes will not be lost.

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:215-238]()

## Packetization and Zero-Length Packets

USB bulk transfers are inherently packet-oriented, but FPGA FIFOs provide byte streams without packet boundaries. The crossbar must intelligently insert packet boundaries to maximize throughput.

### Packet Size Considerations

| Packet Size | Effect on Performance | Host OS Behavior |
|-------------|----------------------|------------------|
| 512 bytes (maximum) | Optimal USB throughput | OS holds buffer, waiting for more data |
| < 512 bytes | Signals end of transfer | OS returns buffer to application immediately |
| 511 bytes repeatedly | **Severely degraded** | Only 1 packet per queued buffer instead of 16 |

### Zero-Length Packet (ZLP) Generation

When a transfer ends with exactly 512 bytes, the crossbar must send a zero-length packet to signal completion:

```mermaid
sequenceDiagram
    participant App as Applet
    participant FIFO as _INFIFO
    participant XBar as FX2Crossbar FSM
    participant FX2 as FX2 Hardware
    
    App->>FIFO: Write 512 bytes
    Note over FIFO: queued == 512<br/>complete == 1
    XBar->>FX2: SLWR (512 bytes)
    XBar->>FX2: PKTEND
    Note over FIFO: flushed == 1<br/>queued = 0<br/>pending still 1
    Note over App: No more data
    XBar->>FX2: PKTEND (ZLP)
    Note over FIFO: flushed == 1<br/>pending = 0
```

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:82-117](), [software/glasgow/gateware/fx2_crossbar.py:196-210]()

## Crossbar FSM and Data Flow

The main `FX2Crossbar` component implements a finite state machine that coordinates access to the four FX2 FIFOs in a round-robin fashion.

### FSM States

```mermaid
stateDiagram-v2
    [*] --> SWITCH
    SWITCH --> DRIVE: rdy != 0
    SWITCH --> SWITCH: rdy == 0
    DRIVE --> SETUP
    SETUP --> IN_XFER: addr[1] == 1
    SETUP --> OUT_XFER: addr[1] == 0
    
    IN_XFER --> IN_XFER: complete == 0 && r.valid
    IN_XFER --> SWITCH: complete || pending
    IN_XFER --> SWITCH: !r.valid && !pending
    
    OUT_XFER --> OUT_XFER: flag && w.ready
    OUT_XFER --> SWITCH: !flag || !w.ready
```

| State | Duration | Purpose |
|-------|----------|---------|
| **SWITCH** | 1 cycle | Calculate next FIFO address using round-robin algorithm; set `addr` |
| **DRIVE** | 1 cycle | Assert `sloe` (for OUT) or `data.oe` (for IN); satisfies setup timing |
| **SETUP** | 1 cycle | Allow signals to propagate; satisfies FIFOADR→FLAG setup time |
| **IN-XFER** | Variable | Assert `slwr` while data available; assert `pend` when done |
| **OUT-XFER** | Variable | Assert `slrd` while FIFO not empty and applet ready |

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:384-433]()

### Round-Robin Arbitration

The crossbar uses a combinatorial lookup table to determine the next FIFO address based on the current address and which FIFOs are ready:

```python
# Calculate next ready FIFO in round robin
cases = {}
with m.Switch(Cat(rdy, bus.addr)):
    for addr_v in range(4):          # Current address
        for rdy_v in range(16):      # Ready flags
            for offset in range(4):  # Try offsets 0..3
                addr_n = (addr_v + offset) % 4
                if rdy_v & (1 << addr_n):
                    break            # Found ready FIFO
            else:
                addr_n = (addr_v + 1) % 4  # Default: next address
            with m.Case(rdy_v | (addr_v << 4)):
                m.d.sync += bus.addr.eq(addr_n)
```

The `rdy` signal combines hardware flags with software ready indicators:

```python
rdy = Cat([fifo.w.ready                for fifo in out_fifos] +  # OUT: applet ready
          [fifo.r.valid | fifo.pending for fifo in  in_fifos]) &  # IN: data or ZLP
      bus.flag &       # FX2 hardware flags
      ~bus.nrdy_o      # Pipeline invalidation
```

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:354-403]()

## Signal Timing and Pipeline Delay

The crossbar maintains several sets of delayed control signals to properly synchronize with the pipelined data path:

### Pipeline Delay Signals

```mermaid
graph LR
    subgraph "Cycle N"
        addr_N["addr<br/>(FIFOADR output)"]
        slrd_N["slrd<br/>(SLRD output)"]
        nrdy_i_N["nrdy_i<br/>(invalidation request)"]
    end
    
    subgraph "Cycle N+1"
        addr_N1["addr_r<br/>(registered)"]
        slrd_N1["slrd_r"]
        nrdy_r_N1["nrdy_r"]
    end
    
    subgraph "Cycle N+2"
        addr_N2["addr_p<br/>(pipelined)"]
        slrd_N2["slrd_p"]
        nrdy_o_N2["nrdy_o<br/>(invalidation output)"]
    end
    
    addr_N --> addr_N1
    addr_N1 --> addr_N2
    slrd_N --> slrd_N1
    slrd_N1 --> slrd_N2
    nrdy_i_N --> nrdy_r_N1
    nrdy_r_N1 --> nrdy_o_N2
```

The `nrdy_i` / `nrdy_o` signals implement "flag invalidation": when an operation is in flight that may change a flag state, the corresponding flag bit is artificially negated until the operation completes. This prevents the FSM from making incorrect decisions based on stale flag values.

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:298-309](), [software/glasgow/gateware/fx2_crossbar.py:253-258]()

## Interface Signatures

The `FX2Crossbar` component exposes endpoint interfaces compatible with Amaranth stream signatures:

### IN Endpoint Signature

```python
in_eps: Out(wiring.Signature({
    "data":  In(stream.Signature(8)),   # Write interface for applet
    "flush": In(1),                     # Request packet flush
    "reset": In(1, init=1),             # Reset FIFO state
})).array(2)
```

### OUT Endpoint Signature

```python
out_eps: Out(wiring.Signature({
    "data":  Out(stream.Signature(8)),  # Read interface for applet
    "reset": In(1, init=1),             # Reset FIFO state
})).array(2)
```

The `reset` signals allow applets to reset FIFO state when switching USB configurations or interface altsettings. This is necessary because the FX2 firmware may purge its FIFOs, which would desynchronize the level counters.

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:323-331](), [software/glasgow/gateware/fx2_crossbar.py:343-352]()

## FX2 Synchronous FIFO Timings

The crossbar design is constrained by the CY7C68013A FX2 synchronous FIFO interface timings:

| Signal | Setup Time (ns) | Hold Time (ns) | Notes |
|--------|----------------|----------------|-------|
| **SLRD** | 12.7 | 3.7 | External IFCLK mode |
| **SLWR** | 12.1 | 3.6 | External IFCLK mode |
| **PKTEND** | 8.6 | 2.5 | External IFCLK mode |
| **FIFOADR** | 25.0 | 10.0 | Requires 2-cycle setup |
| **FIFODATA (write)** | 3.2 | 4.5 | From FPGA to FX2 |

| Signal | Propagation Delay (ns) | Notes |
|--------|------------------------|-------|
| **IFCLK→FLAG** | 13.5 | External IFCLK mode |
| **IFCLK→FIFODATA (read)** | 15.0 | From FX2 to FPGA |
| **SLOE→FIFODATA** | 10.5 | Output enable to data valid |
| **FIFOADR→FLAG** | 10.7 | Address to flag valid |
| **FIFOADR→FIFODATA** | 14.3 | Address to data valid |

The minimum IFCLK period is 20.83 ns (48 MHz). The Glasgow design typically runs at 30 MHz (33.33 ns period) for additional timing margin.

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:118-143]()

## Usage Example

Applet gateware connects to the crossbar endpoints like this:

```python
# In applet build() method:
fx2_crossbar = FX2Crossbar(pads=platform.request("fx2"))
m.submodules.fx2_crossbar = fx2_crossbar

# Connect IN endpoint (device to host)
connect(m, my_tx_stream, flipped(fx2_crossbar.in_eps[0].data))
m.d.comb += fx2_crossbar.in_eps[0].flush.eq(my_flush_signal)

# Connect OUT endpoint (host to device)
connect(m, fx2_crossbar.out_eps[0].data, my_rx_stream)

# Reset on configuration change
m.d.comb += [
    fx2_crossbar.in_eps[0].reset.eq(config_reset),
    fx2_crossbar.out_eps[0].reset.eq(config_reset),
]
```

The crossbar handles all timing, arbitration, and packetization automatically. Applets only need to provide valid stream data and optionally assert flush signals when appropriate.

**Sources:** [software/glasgow/gateware/fx2_crossbar.py:314-434]()

---

# Page: Event Analyzer and Trace Capture

# Event Analyzer and Trace Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/gateware/analyzer.py](software/glasgow/gateware/analyzer.py)
- [software/glasgow/gateware/fx2_crossbar.py](software/glasgow/gateware/fx2_crossbar.py)

</details>



## Purpose and Scope

The Event Analyzer is a gateware subsystem that captures timestamped digital events from applet logic in real-time and serializes them for transmission to the host. It provides logic analysis capabilities by recording state changes and strobe events from multiple parallel sources, encoding them efficiently with relative timestamps, and handling high burst rates through adaptive throttling. This page documents the `EventAnalyzer` gateware component, its serialization protocol, and the `TraceDecoder` Python class for post-processing.

For information about the overall FPGA gateware architecture and how the analyzer integrates with the FX2 crossbar, see [Gateware Architecture](#5). For information about the logic analyzer applet that exposes this functionality to users, see [Logic Analyzer Applet](#6.4).

## Architecture Overview

The Event Analyzer separates event occurrence from event data to efficiently utilize block RAM resources. Instead of storing full timestamps and event data together, it maintains three separate FIFO structures: an event FIFO recording which events occurred, per-event data FIFOs storing payloads, and a delay FIFO storing relative timestamps between events. This architecture allows only cycles with events to consume FIFO space.

### System Block Diagram

```mermaid
graph TB
    subgraph "Applet Gateware"
        Source1["EventSource 0<br/>data, trigger"]
        Source2["EventSource 1<br/>data, trigger"]
        SourceN["EventSource N<br/>data, trigger"]
    end
    
    subgraph "EventAnalyzer"
        EventFIFO["Event FIFO<br/>n+1 bits wide<br/>tracks occurrence"]
        DelayFIFO["Delay FIFO<br/>delay_width bits<br/>relative timestamps"]
        DataFIFO0["Data FIFO 0<br/>width_0 bits"]
        DataFIFO1["Data FIFO 1<br/>width_1 bits"]
        DataFIFON["Data FIFO N<br/>width_N bits"]
        
        Serializer["Serializer FSM<br/>WAIT-EVENT → REPORT-DELAY<br/>→ REPORT-EVENT → REPORT-DATA"]
        
        ThrottleLogic["Throttle Logic<br/>Hysteresis: 75% on, 25% off"]
        OverrunDetect["Overrun Detection<br/>Trips at depth-2"]
    end
    
    subgraph "Output"
        OutputFIFO["Output FIFO<br/>8-bit stream<br/>to FX2"]
    end
    
    Source1 --> EventFIFO
    Source2 --> EventFIFO
    SourceN --> EventFIFO
    
    Source1 --> DataFIFO0
    Source2 --> DataFIFO1
    SourceN --> DataFIFON
    
    EventFIFO --> Serializer
    DelayFIFO --> Serializer
    DataFIFO0 --> Serializer
    DataFIFO1 --> Serializer
    DataFIFON --> Serializer
    
    Serializer --> OutputFIFO
    
    EventFIFO --> ThrottleLogic
    DataFIFO0 --> ThrottleLogic
    DataFIFO1 --> ThrottleLogic
    DataFIFON --> ThrottleLogic
    
    EventFIFO --> OverrunDetect
    DataFIFO0 --> OverrunDetect
    DataFIFO1 --> OverrunDetect
    DataFIFON --> OverrunDetect
    
    ThrottleLogic -.->|"throttle signal"| Applet["Applet Logic"]
    OverrunDetect -.->|"overrun flag"| Serializer
```

**Sources:** [software/glasgow/gateware/analyzer.py:91-111]()

### Component Responsibilities

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `EventAnalyzer` | [software/glasgow/gateware/analyzer.py:91-372]() | Top-level gateware module coordinating event capture and serialization |
| `EventSource` | [software/glasgow/gateware/analyzer.py:58-89]() | Per-source gateware for data capture with trigger signal |
| `_PriorityEncoder` | [software/glasgow/gateware/analyzer.py:22-36]() | Selects highest-priority pending event for serialization |
| `_PriorityDecoder` | [software/glasgow/gateware/analyzer.py:39-55]() | Converts event index to one-hot mask for dequeuing |
| `TraceDecoder` | [software/glasgow/gateware/analyzer.py:378-511]() | Python-side decoder for serialized trace format |

**Sources:** [software/glasgow/gateware/analyzer.py:1-511]()

## Event Source Registration

Event sources are registered with the analyzer during applet gateware build using the `add_event_source()` method. Each source has a name, kind, width, optional field structure, and FIFO depth.

### Event Source Types

Event sources support two kinds of observation:

| Kind | Description | Use Case |
|------|-------------|----------|
| `"change"` | Captures data when value changes | State machines, bus signals |
| `"strobe"` | Captures data on trigger pulse | Transaction completion, decoded packets |

An event source with `width=0` records only occurrence (strobe without data).

### Data Structure

```mermaid
graph LR
    subgraph "EventSource Attributes"
        Name["name: str<br/>Identifier for decoder"]
        Kind["kind: 'change' or 'strobe'<br/>Trigger behavior"]
        Width["width: int<br/>Data payload bits"]
        Fields["fields: list[tuple]<br/>Optional field structure"]
        Depth["depth: int<br/>FIFO entries"]
    end
    
    subgraph "EventSource Signals"
        Data["data: Signal(width)<br/>Payload to capture"]
        Trigger["trigger: Signal()<br/>Capture strobe"]
        DataFIFO["data_fifo: SyncFIFOBuffered<br/>Internal storage"]
    end
    
    Name -.-> Data
    Kind -.-> Trigger
    Width -.-> Data
    Width -.-> DataFIFO
    Depth -.-> DataFIFO
```

**Sources:** [software/glasgow/gateware/analyzer.py:58-89](), [software/glasgow/gateware/analyzer.py:139-145]()

### Field Decomposition

Event sources may specify a `fields` parameter to decompose wide data values into named fields during decoding. For example, a UART event source with 9-bit data might specify:

```python
fields=[("data", 8), ("parity", 1)]
```

The decoder will emit separate `data-uart` and `parity-uart` events instead of a single 9-bit value.

**Sources:** [software/glasgow/gateware/analyzer.py:59-66](), [software/glasgow/gateware/analyzer.py:469-476]()

### Automatic Depth Calculation

If no depth is specified, the analyzer calculates an appropriate FIFO depth based on data width using `_depth_for_width()`:

| Width (bits) | FIFO Depth (entries) |
|--------------|---------------------|
| 0 | 0 |
| 1-2 | 2048 |
| 3-4 | 1024 |
| 5-8 | 512 |
| 9+ | 256 |

This balances BRAM utilization: narrower events get deeper FIFOs, wider events get shallower FIFOs.

**Sources:** [software/glasgow/gateware/analyzer.py:113-124]()

## FIFO Management and Throttling

The analyzer manages multiple FIFO structures to buffer events during transmission to the host. When FIFOs approach capacity, the analyzer asserts a `throttle` signal that synchronous applets can use to pause operation.

### FIFO Architecture

```mermaid
graph TB
    subgraph "Event Recording (Combinatorial)"
        Triggers["Any trigger active?"]
        EdgeDetect["Throttle edge?"]
        Timer["Delay timer"]
    end
    
    subgraph "FIFO Array"
        EventFIFO["Event FIFO<br/>SyncFIFOBuffered<br/>width: 1 + num_sources<br/>depth: event_depth"]
        DelayFIFO["Delay FIFO<br/>SyncFIFOBuffered<br/>width: delay_width<br/>depth: event_depth"]
        
        Data0["Data FIFO 0<br/>width: source[0].width"]
        Data1["Data FIFO 1<br/>width: source[1].width"]
        DataN["Data FIFO N<br/>width: source[N].width"]
    end
    
    subgraph "Control Signals"
        WatermarkHi["Level ≥ 75% depth?"]
        WatermarkLo["Level < 25% depth?"]
        Overrun["Level = depth - 2?"]
    end
    
    Triggers -->|"w_en"| EventFIFO
    EdgeDetect -->|"w_en"| EventFIFO
    Timer -->|"w_data"| DelayFIFO
    Triggers -->|"w_en"| DelayFIFO
    
    Triggers -->|"per-source"| Data0
    Triggers -->|"per-source"| Data1
    Triggers -->|"per-source"| DataN
    
    EventFIFO --> WatermarkHi
    Data0 --> WatermarkHi
    Data1 --> WatermarkHi
    DataN --> WatermarkHi
    
    EventFIFO --> WatermarkLo
    Data0 --> WatermarkLo
    Data1 --> WatermarkLo
    DataN --> WatermarkLo
    
    EventFIFO --> Overrun
    Data0 --> Overrun
    Data1 --> Overrun
    DataN --> Overrun
    
    WatermarkHi -->|"OR"| ThrottleOn["throttle_on"]
    WatermarkLo -->|"AND"| ThrottleOff["throttle_off"]
    Overrun -->|"OR"| OverrunTrip["overrun_trip"]
```

**Sources:** [software/glasgow/gateware/analyzer.py:153-230]()

### Throttling with Hysteresis

The analyzer implements hysteresis to prevent throttle oscillation:

1. **Throttle Asserted** when any FIFO reaches 75% capacity (or 50% for FIFOs with depth ≤ 4)
2. **Throttle Deasserted** when all FIFOs drop below 25% capacity (or 50% for shallow FIFOs)

This prevents rapid toggling when FIFO levels hover near a threshold. Throttle edges are recorded as special events in the trace.

**Sources:** [software/glasgow/gateware/analyzer.py:216-223]()

### Overrun Detection

If any FIFO reaches `depth - 2` entries, an overrun condition is triggered. This trips before an actual overflow, allowing the analyzer to flush pending events and emit an `OVERRUN` marker. After overrun, the analyzer enters a terminal state and stops recording.

**Sources:** [software/glasgow/gateware/analyzer.py:225-230]()

### Delay Timer Overflow

The delay timer increments on every cycle without events. If it reaches `(1 << delay_width) - 2`, the analyzer forces a delay FIFO write to prevent timestamp overflow. The maximum representable delay is `(1 << delay_width) - 2`.

**Sources:** [software/glasgow/gateware/analyzer.py:196-208]()

## Serialization Protocol

The analyzer serializes events into 8-bit octets using a variable-length encoding that efficiently represents sparse events and compresses delays.

### Protocol Format

```mermaid
graph TB
    subgraph "Octet Types (by bit pattern)"
        Delay["REPORT_DELAY: 1xxxxxxx<br/>Lower 7 bits: delay septet<br/>Multi-octet: MSB first"]
        Event["REPORT_EVENT: 01xxxxxx<br/>Lower 6 bits: event index<br/>Followed by 0-4 data octets"]
        Special["REPORT_SPECIAL: 00xxxxxx<br/>Lower 6 bits: special code"]
    end
    
    subgraph "Special Codes"
        Done["DONE: 00000000<br/>Trace complete"]
        Overrun["OVERRUN: 00000001<br/>FIFO overflow"]
        Throttle["THROTTLE: 00000010<br/>Throttle asserted"]
        Dethrottle["DETHROTTLE: 00000011<br/>Throttle deasserted"]
    end
    
    Event -.->|"if width > 0"| DataOctets["Data Octets<br/>MSB first, 1-4 octets"]
```

**Sources:** [software/glasgow/gateware/analyzer.py:10-19]()

### Delay Encoding

Delays are encoded as multi-septet (7-bit) values, MSB first. Each septet has bit 7 set to indicate continuation:

```
Delay 0-127:       1xxxxxxx
Delay 128-16383:   1xxxxxxx 1xxxxxxx
Delay 16384-...:   1xxxxxxx 1xxxxxxx 1xxxxxxx ...
```

A delay of `(1 << delay_width) - 1` indicates an overrun occurred during that delay period.

**Sources:** [software/glasgow/gateware/analyzer.py:242-293]()

### Serializer State Machine

The serializer FSM coordinates reading from the event, delay, and data FIFOs and emitting protocol octets:

```mermaid
stateDiagram-v2
    [*] --> WAIT_EVENT
    
    WAIT_EVENT --> REPORT_DELAY : delay_fifo.r_rdy or<br/>event_fifo.r_rdy or<br/>done
    
    REPORT_DELAY --> REPORT_DELAY_5 : delay >= 128^4
    REPORT_DELAY --> REPORT_DELAY_4 : delay >= 128^3
    REPORT_DELAY --> REPORT_DELAY_3 : delay >= 128^2
    REPORT_DELAY --> REPORT_DELAY_2 : delay >= 128^1
    REPORT_DELAY --> REPORT_DELAY_1 : delay < 128
    
    REPORT_DELAY_5 --> REPORT_DELAY_4
    REPORT_DELAY_4 --> REPORT_DELAY_3
    REPORT_DELAY_3 --> REPORT_DELAY_2
    REPORT_DELAY_2 --> REPORT_DELAY_1
    
    REPORT_DELAY_1 --> REPORT_OVERRUN : rep_overrun
    REPORT_DELAY_1 --> REPORT_THROTTLE : throttle edge
    REPORT_DELAY_1 --> REPORT_EVENT : event pending
    REPORT_DELAY_1 --> REPORT_DONE : done
    REPORT_DELAY_1 --> WAIT_EVENT : otherwise
    
    REPORT_THROTTLE --> REPORT_EVENT : event pending
    REPORT_THROTTLE --> WAIT_EVENT : no event
    
    REPORT_EVENT --> REPORT_EVENT_DATA_4 : width > 24
    REPORT_EVENT --> REPORT_EVENT_DATA_3 : width > 16
    REPORT_EVENT --> REPORT_EVENT_DATA_2 : width > 8
    REPORT_EVENT --> REPORT_EVENT_DATA_1 : width > 0
    REPORT_EVENT --> REPORT_EVENT : more events
    REPORT_EVENT --> WAIT_EVENT : no more events
    
    REPORT_EVENT_DATA_4 --> REPORT_EVENT_DATA_3
    REPORT_EVENT_DATA_3 --> REPORT_EVENT_DATA_2
    REPORT_EVENT_DATA_2 --> REPORT_EVENT_DATA_1
    REPORT_EVENT_DATA_1 --> REPORT_EVENT : more events
    REPORT_EVENT_DATA_1 --> WAIT_EVENT : no more events
    
    REPORT_DONE --> DONE
    DONE --> WAIT_EVENT : not done
    DONE --> DONE : done
    
    REPORT_OVERRUN --> OVERRUN
    OVERRUN --> OVERRUN : terminal
```

**Sources:** [software/glasgow/gateware/analyzer.py:244-370]()

### Priority Encoding

When multiple events occur simultaneously, they are serialized in priority order (event 0 first, then event 1, etc.). The `_PriorityEncoder` selects the highest-priority pending event, and the `_PriorityDecoder` generates a one-hot mask to clear that event from the pending bitmap.

**Sources:** [software/glasgow/gateware/analyzer.py:22-55](), [software/glasgow/gateware/analyzer.py:233-238]()

## Python TraceDecoder

The `TraceDecoder` class reconstructs timestamped events from the serialized octet stream. It maintains a timeline of `(timestamp, event_dict)` tuples.

### Decoder State Machine

```mermaid
stateDiagram-v2
    [*] --> IDLE
    
    IDLE --> DELAY : REPORT_DELAY
    IDLE --> EVENT : REPORT_EVENT
    
    DELAY --> DELAY : REPORT_DELAY<br/>(accumulate)
    DELAY --> EVENT : REPORT_EVENT
    DELAY --> IDLE : SPECIAL_THROTTLE/<br/>DETHROTTLE
    DELAY --> DONE : SPECIAL_DONE
    DELAY --> OVERRUN : SPECIAL_OVERRUN
    
    EVENT --> EVENT : data octets
    EVENT --> IDLE : complete
    
    DONE --> [*]
    OVERRUN --> [*]
```

**Sources:** [software/glasgow/gateware/analyzer.py:389-511]()

### Decoding Example

For a trace with two event sources (UART RX and TX), the decoder processes:

```
Input:  81 40 48 41 65
        ^  ^  ^  ^  ^
        |  |  |  |  |
        |  |  |  |  +-- Event 1 data: 0x65 ('e')
        |  |  |  +----- Event 0 data: 0x48 ('H')
        |  |  +-------- Event 0 index (UART RX)
        |  +----------- Event 1 index (UART TX)
        +-------------- Delay: 1 cycle

Timeline:
  (1, {'uart-rx': 0x48})
  (1, {'uart-tx': 0x65})
```

**Sources:** [software/glasgow/gateware/analyzer.py:424-494]()

### Timestamp Modes

The decoder supports two timestamp modes:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `absolute_timestamps=True` | Accumulates delays, emits absolute time | Long captures, VCD export |
| `absolute_timestamps=False` | Emits delay since last event | Protocol analysis, relative timing |

**Sources:** [software/glasgow/gateware/analyzer.py:385-422]()

### API Methods

| Method | Purpose |
|--------|---------|
| `events()` | Returns iterator of `(name, kind, width)` tuples for all possible events |
| `process(data)` | Incrementally parses a chunk of trace data |
| `flush(pending=False)` | Returns accumulated timeline and resets decoder |
| `is_done()` | Returns `True` if decoder reached DONE or OVERRUN state |

**Sources:** [software/glasgow/gateware/analyzer.py:399-510]()

## Integration with Applets

Applets integrate the analyzer by instantiating event sources during `build()` and connecting them to internal signals.

### Typical Integration Pattern

```mermaid
graph TB
    subgraph "Applet.build()"
        CreateAnalyzer["analyzer = self.mux.add_analyzer()<br/>(if requested)"]
        AddSources["rx_src = analyzer.add_event_source()<br/>tx_src = analyzer.add_event_source()"]
    end
    
    subgraph "Applet Gateware"
        Logic["Protocol Logic<br/>UART, SPI, etc."]
        ConnectSignals["m.d.comb += [<br/>  rx_src.data.eq(rx_data),<br/>  rx_src.trigger.eq(rx_valid),<br/>  tx_src.data.eq(tx_data),<br/>  tx_src.trigger.eq(tx_strobe)<br/>]"]
        
        CheckThrottle["if analyzer:<br/>  m.d.comb += [<br/>    tx_ready.eq(~analyzer.throttle)<br/>  ]"]
    end
    
    CreateAnalyzer --> AddSources
    AddSources --> ConnectSignals
    ConnectSignals --> CheckThrottle
    CheckThrottle --> Logic
```

**Sources:** Referenced by applets throughout the codebase; protocol defined in [software/glasgow/gateware/analyzer.py:91-145]()

### Throttle Handling

Synchronous applets (those with no external timing constraints) should respect the `analyzer.throttle` signal by pausing state machines or deasserting `ready` signals. This prevents event loss during high-burst periods.

Asynchronous applets (e.g., UART at fixed baud rate) cannot be throttled and may experience overrun if sustained event rates exceed USB bandwidth.

**Sources:** [software/glasgow/gateware/analyzer.py:91-99]()

### Output FIFO Connection

The analyzer requires an 8-bit output FIFO, typically provided by an IN endpoint from the FX2 crossbar:

```python
analyzer = EventAnalyzer(output_fifo=self.mux.get_in_fifo())
```

The analyzer expects `output_fifo` to implement a stream interface with `w_data`, `w_en`, `w_rdy` signals, and optionally a `flush` signal for packet boundaries.

**Sources:** [software/glasgow/gateware/analyzer.py:126-129](), [software/glasgow/gateware/analyzer.py:351-358]()

### Resource Utilization

The analyzer's resource usage depends on the number of event sources and their widths:

- **Event FIFO:** `depth × (1 + num_sources)` bits
- **Delay FIFO:** `depth × delay_width` bits  
- **Data FIFOs:** `depth_n × width_n` bits per source
- **Logic:** Priority encoder, serializer FSM, FIFO controllers

For a typical configuration with 4 event sources (widths 8, 8, 16, 0), event_depth=512, delay_width=16:
- Event FIFO: 512 × 5 = 2560 bits (2.5 Kbit)
- Delay FIFO: 512 × 16 = 8192 bits (8 Kbit)
- Data FIFOs: 512×8 + 512×8 + 512×16 + 0 = 16384 bits (16 Kbit)
- **Total:** ~26.5 Kbit of block RAM

**Sources:** [software/glasgow/gateware/analyzer.py:113-124](), [software/glasgow/gateware/analyzer.py:179-196]()

---

# Page: Interface Applets

# Interface Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/src/applets/interface/i2c_controller.rst](docs/manual/src/applets/interface/i2c_controller.rst)
- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/interface/i2c_controller/__init__.py](software/glasgow/applet/interface/i2c_controller/__init__.py)
- [software/glasgow/applet/interface/i2c_controller/test.py](software/glasgow/applet/interface/i2c_controller/test.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/interface/uart/__init__.py](software/glasgow/applet/interface/uart/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)
- [software/glasgow/gateware/__init__.py](software/glasgow/gateware/__init__.py)
- [software/glasgow/gateware/i2c.py](software/glasgow/gateware/i2c.py)
- [software/glasgow/gateware/uart.py](software/glasgow/gateware/uart.py)

</details>



Interface applets implement standard communication protocols and provide analysis capabilities for digital interfaces. These applets enable the Glasgow Interface Explorer to communicate with target devices using protocols like UART, I2C, SPI, and QSPI, as well as capture and analyze traffic on these buses.

For memory device programming capabilities, see [Memory and Programming Applets](#6). For debugging interfaces and protocol support, see [Debug and Protocol Support](#7). For specialized audio and display interfaces, see [Specialized Applets](#8).

## Overview

Interface applets serve two primary functions within the Glasgow ecosystem:

1. **Protocol Implementation**: Providing active communication interfaces that can initiate transactions on standard buses (UART, I2C, SPI)
2. **Protocol Analysis**: Capturing and decoding traffic on communication buses for debugging and reverse engineering

All interface applets inherit from `GlasgowAppletV2` and follow the standard applet lifecycle of build, setup, and run phases. They leverage both software interfaces and underlying FPGA gateware to achieve high-speed, real-time protocol handling.

## Architecture Overview

Interface applets are built on a layered architecture that separates protocol logic from hardware abstraction:

```mermaid
graph TD
    subgraph "Python Application Layer"
        UARTApplet["UARTApplet"]
        SPIAnalyzerApplet["SPIAnalyzerApplet"]
        QSPIAnalyzerApplet["QSPIAnalyzerApplet"]
    end
    
    subgraph "Interface Layer"
        UARTInterface["UARTInterface"]
        SPIAnalyzerInterface["SPIAnalyzerInterface"]
        QSPIAnalyzerInterface["QSPIAnalyzerInterface"]
    end
    
    subgraph "Component Layer"
        UARTComponent["UARTComponent"]
        SPIAnalyzerComponent["SPIAnalyzerComponent"]
        QSPIAnalyzerComponent["QSPIAnalyzerComponent"]
    end
    
    subgraph "Gateware Layer"
        UART["UART"]
        UARTAutoBaud["UARTAutoBaud"]
        SPIAnalyzerFrontend["SPIAnalyzerFrontend"]
        QSPIAnalyzerFrontend["QSPIAnalyzerFrontend"]
    end
    
    subgraph "Hardware Abstraction"
        AbstractAssembly["AbstractAssembly"]
        Pipes["Data Pipes"]
        Registers["Hardware Registers"]
    end
    
    UARTApplet --> UARTInterface
    SPIAnalyzerApplet --> SPIAnalyzerInterface
    QSPIAnalyzerApplet --> QSPIAnalyzerInterface
    
    UARTInterface --> UARTComponent
    SPIAnalyzerInterface --> SPIAnalyzerComponent
    QSPIAnalyzerInterface --> QSPIAnalyzerComponent
    
    UARTComponent --> UART
    UARTComponent --> UARTAutoBaud
    SPIAnalyzerComponent --> SPIAnalyzerFrontend
    QSPIAnalyzerComponent --> QSPIAnalyzerFrontend
    
    UARTInterface --> AbstractAssembly
    SPIAnalyzerInterface --> AbstractAssembly
    QSPIAnalyzerInterface --> AbstractAssembly
    
    AbstractAssembly --> Pipes
    AbstractAssembly --> Registers
```

**Architecture Layers**:
- **Applet Layer**: User-facing command-line interface and operation modes
- **Interface Layer**: High-level protocol APIs with async/await support
- **Component Layer**: Amaranth HDL components that implement protocol logic
- **Gateware Layer**: Low-level hardware description for FPGA implementation

Sources: [software/glasgow/applet/interface/uart/__init__.py:255-428](), [software/glasgow/applet/interface/spi_analyzer/__init__.py:216-290](), [software/glasgow/applet/interface/qspi_analyzer/__init__.py:206-277]()

## Communication Protocol Implementation

### UART Implementation

The UART applet provides full-duplex asynchronous serial communication with automatic baud rate detection:

```mermaid
graph LR
    subgraph "UART Data Flow"
        PythonAPI["Python API<br/>UARTInterface"]
        Component["UARTComponent"]
        Gateware["UART Gateware"]
        AutoBaud["UARTAutoBaud"]
        Hardware["Physical Pins"]
    end
    
    subgraph "Control Registers"
        ManualCyc["manual_cyc"]
        UseAuto["use_auto"]
        BitCyc["bit_cyc"]
        RxErrors["rx_errors"]
    end
    
    PythonAPI -->|"read/write"| Component
    Component --> Gateware
    Component --> AutoBaud
    Gateware --> Hardware
    AutoBaud -->|"baud detection"| Gateware
    
    Component --> ManualCyc
    Component --> UseAuto
    Component --> BitCyc
    Component --> RxErrors
    
    ManualCyc -->|"manual baud"| Gateware
    UseAuto -->|"auto enable"| Component
    BitCyc -->|"current rate"| PythonAPI
    RxErrors -->|"error count"| PythonAPI
```

Key features of the UART implementation:

- **Automatic Baud Rate Detection**: The `UARTAutoBaud` component analyzes incoming bit patterns to determine baud rate automatically
- **Configurable Parameters**: Supports any baud rate, 8 data bits, 1 stop bit, and configurable parity (none, odd, even, zero, one)
- **Error Handling**: Tracks frame errors, parity errors, and overflow conditions
- **Multiple Operation Modes**: TTY, PTY, and socket connectivity options

Sources: [software/glasgow/applet/interface/uart/__init__.py:17-146](), [software/glasgow/gateware/uart.py:43-259]()

### Protocol Analysis Architecture

SPI and QSPI analyzer applets use a specialized frontend architecture for high-speed capture:

```mermaid
graph TD
    subgraph "Analysis Frontend"
        ClockDomain["SCK Clock Domain<br/>cd_spi/cd_qspi"]
        FifoDomain["FIFO Domain<br/>cd_fifo"]
        SyncDomain["Sync Domain<br/>System Clock"]
    end
    
    subgraph "Data Capture Pipeline"
        Frontend["Analyzer Frontend<br/>SPIAnalyzerFrontend"]
        AsyncFIFO["AsyncQueue<br/>CDC FIFO"]
        Encoder["COBS Encoder<br/>Stream Encoding"]
        OutputPipe["Output Pipe<br/>to Host"]
    end
    
    subgraph "Signal Processing"
        BufferCS["CS Buffer"]
        BufferSCK["SCK Buffer"]
        BufferData["Data Buffers"]
        ShiftReg["Shift Registers"]
    end
    
    BufferCS --> ClockDomain
    BufferSCK --> ClockDomain
    BufferData --> ClockDomain
    
    ClockDomain --> ShiftReg
    ShiftReg --> Frontend
    Frontend --> AsyncFIFO
    AsyncFIFO --> Encoder
    Encoder --> OutputPipe
    
    FifoDomain -->|"Reset-less"| AsyncFIFO
    ClockDomain -->|"CS# Reset"| Frontend
    SyncDomain --> Encoder
```

The analyzer frontend uses several clock domains to achieve high-speed capture:

- **Protocol Clock Domain**: Driven by the target's SCK signal for synchronous capture
- **FIFO Clock Domain**: Reset-less domain to preserve data during CS# transitions  
- **System Clock Domain**: For data processing and host communication

Sources: [software/glasgow/applet/interface/spi_analyzer/__init__.py:23-118](), [software/glasgow/applet/interface/qspi_analyzer/__init__.py:23-121]()

## Core Gateware Components

### I2C Protocol Engine

The I2C gateware provides both initiator and target implementations:

| Component | Function | Key Features |
|-----------|----------|--------------|
| `I2CBus` | Bus condition detection | Start/stop detection, sampling/setup strobes |
| `I2CInitiator` | Master functionality | Clock generation, clock stretching support |
| `I2CTarget` | Slave functionality | Address matching, automatic ACK/NAK |

The I2C implementation includes sophisticated state machines for protocol compliance:

Sources: [software/glasgow/gateware/i2c.py:11-437]()

### Clock Generation and Timing

The `ClockGen` component provides flexible clock generation for protocol timing:

```mermaid
graph LR
    subgraph "Clock Generation"
        InputClock["System Clock"]
        Calculator["ClockGen.calculate()"]
        Generator["ClockGen Component"]
        OutputSignals["clk, stb_r, stb_f"]
    end
    
    subgraph "Timing Parameters"
        InputHz["input_hz"]
        OutputHz["output_hz"]
        MaxDeviation["max_deviation_ppm"]
        CycleCount["cyc"]
    end
    
    InputClock --> Generator
    Calculator --> CycleCount
    CycleCount --> Generator
    Generator --> OutputSignals
    
    InputHz --> Calculator
    OutputHz --> Calculator
    MaxDeviation --> Calculator
```

The clock generator handles three special cases:
- **100% Input Frequency** (`cyc = 0`): Direct wire connection
- **50% Input Frequency** (`cyc = 1`): Simple flip-flop divider  
- **General Case** (`cyc >= 2`): Counter-based implementation

Sources: [software/glasgow/gateware/clockgen.py:7-160]()

### Register Interface System

The register system provides I2C-accessible configuration and status registers:

| Register Type | Access | Usage |
|---------------|--------|-------|
| Read-Only | `add_ro()` | Status monitoring, measurements |
| Read-Write | `add_rw()` | Configuration parameters |
| Existing | `add_existing_rw()` | External signal integration |

The `I2CRegisters` class implements register access with endianness handling - read operations use little-endian while write operations use big-endian to optimize hardware implementation.

Sources: [software/glasgow/gateware/registers.py:7-113]()

## Interface Applet Operations

### Data Transfer Patterns

Interface applets implement common data transfer patterns:

**Streaming Operations**:
- `read(length)` - Read specified number of bytes
- `read_all()` - Read all available buffered data
- `write(data)` - Buffer data for transmission
- `flush()` - Force transmission of buffered data

**Protocol-Specific Operations**:
- `set_baud(rate)` - Configure UART baud rate
- `use_auto_baud()` - Enable automatic baud detection
- `capture()` - Capture complete protocol transactions (analyzers)

Sources: [software/glasgow/applet/interface/uart/__init__.py:188-253](), [software/glasgow/applet/interface/spi_analyzer/__init__.py:208-214]()

### Operation Modes

Interface applets support multiple operation modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| `run` | Default streaming mode | Basic protocol communication |
| `tty` | Terminal interface | Interactive device communication |
| `pty` | Pseudo-terminal | Integration with terminal applications |
| `socket` | Network interface | Remote access and automation |
| `repl` | Interactive Python | Advanced scripting and debugging |

Sources: [software/glasgow/applet/interface/uart/__init__.py:303-423]()

## Testing and Validation

Interface applets include comprehensive test suites using the simulation framework:

```mermaid
graph LR
    subgraph "Test Architecture"
        TestCase["GlasgowAppletV2TestCase"]
        SimAssembly["SimulationAssembly"]
        TestBench["Protocol Testbench"]
        VCDOutput["VCD Waveforms"]
    end
    
    subgraph "Test Categories"
        SynthesisTest["synthesis_test"]
        SimulationTest["simulation_test"]
        InterfaceTest["Interface Testing"]
    end
    
    TestCase --> SimAssembly
    SimAssembly --> TestBench
    TestBench --> VCDOutput
    
    SynthesisTest --> TestCase
    SimulationTest --> TestCase
    InterfaceTest --> TestCase
```

Test implementations validate both gateware behavior and Python interface functionality using realistic protocol transactions.

Sources: [software/glasgow/applet/interface/spi_analyzer/test.py:17-94](), [software/glasgow/applet/interface/qspi_analyzer/test.py:17-117](), [software/tests/gateware/test_uart.py:9-195](), [software/tests/gateware/test_i2c.py:10-494]()

---

# Page: JTAG Interface System

# JTAG Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)

</details>



## Purpose and Scope

The JTAG Interface System provides comprehensive support for JTAG (Joint Test Action Group) protocol operations within the Glasgow framework. This system enables boundary scan testing, device programming, debugging, and hardware analysis through standardized JTAG TAP (Test Access Port) interfaces. The system includes probe functionality, pinout detection, OpenOCD integration, and SVF test vector execution capabilities.

For information about debug protocols that utilize JTAG as transport (ARM, MIPS, ARC), see [Debug Applets](#7.1). For FPGA programming applets that use JTAG, see [FPGA and Hardware Programming](#6.2).

## JTAG System Architecture

The JTAG interface system is organized into multiple specialized applets that build upon shared infrastructure:

```mermaid
graph TB
    subgraph "JTAG Applet Layer"
        JTAGProbeApplet["JTAGProbeApplet<br/>Core JTAG Operations"]
        JTAGOpenOCDApplet["JTAGOpenOCDApplet<br/>OpenOCD Integration"]
        JTAGPinoutApplet["JTAGPinoutApplet<br/>Pin Discovery"]
        JTAGSVFApplet["JTAGSVFApplet<br/>SVF Test Vectors"]
    end
    
    subgraph "Interface Layer"
        JTAGProbeInterface["JTAGProbeInterface<br/>High-level JTAG Operations"]
        TAPInterface["TAPInterface<br/>Individual TAP Control"]
        SVFInterface["SVFInterface<br/>SVF Command Processing"]
        JTAGPinoutInterface["JTAGPinoutInterface<br/>Pin Control & Detection"]
    end
    
    subgraph "Hardware Abstraction"
        JTAGProbeSubtarget["JTAGProbeSubtarget<br/>FPGA Integration"]
        JTAGProbeDriver["JTAGProbeDriver<br/>Command Processing"]
        JTAGProbeAdapter["JTAGProbeAdapter<br/>Signal Timing"]
        JTAGProbeBus["JTAGProbeBus<br/>Pin Control"]
    end
    
    subgraph "JTAG State Machine"
        JTAGState["JTAGState Enum<br/>IEEE 1149.1 States"]
        JTAG_TRANSITIONS["JTAG_TRANSITIONS<br/>State Transition Map"]
    end
    
    subgraph "External Integration"
        DebugApplets["Debug Applets<br/>MIPS, ARC, ARM"]
        ProgrammingApplets["Programming Applets<br/>XC9500XL, ICE40"]
        OpenOCD["OpenOCD Software<br/>Remote Bitbang Protocol"]
    end
    
    JTAGProbeApplet --> JTAGProbeInterface
    JTAGOpenOCDApplet --> JTAGOpenOCDComponent
    JTAGPinoutApplet --> JTAGPinoutInterface
    JTAGSVFApplet --> SVFInterface
    
    JTAGProbeInterface --> JTAGProbeSubtarget
    JTAGProbeInterface --> TAPInterface
    SVFInterface --> JTAGProbeInterface
    
    JTAGProbeSubtarget --> JTAGProbeDriver
    JTAGProbeSubtarget --> JTAGProbeAdapter
    JTAGProbeSubtarget --> JTAGProbeBus
    
    JTAGProbeInterface --> JTAGState
    JTAGProbeInterface --> JTAG_TRANSITIONS
    
    DebugApplets --> JTAGProbeApplet
    ProgrammingApplets --> JTAGProbeApplet
    OpenOCD --> JTAGOpenOCDApplet
```

Sources: [software/glasgow/applet/interface/jtag_probe/__init__.py:1-1000](), [software/glasgow/applet/interface/jtag_openocd/__init__.py:1-160](), [software/glasgow/applet/interface/jtag_pinout/__init__.py:1-451](), [software/glasgow/applet/interface/jtag_svf/__init__.py:1-302]()

## Core JTAG Infrastructure

### JTAG State Machine Implementation

The system implements the complete IEEE 1149.1 JTAG state machine with precise state tracking and transition validation:

```mermaid
stateDiagram-v2
    [*] --> UNKNOWN
    UNKNOWN --> RESET
    RESET --> IDLE
    RESET --> RESET
    
    IDLE --> IDLE
    IDLE --> DRSELECT
    
    DRSELECT --> DRCAPTURE
    DRSELECT --> IRSELECT
    
    DRCAPTURE --> DRSHIFT
    DRCAPTURE --> DREXIT1
    
    DRSHIFT --> DRSHIFT
    DRSHIFT --> DREXIT1
    
    DREXIT1 --> DRPAUSE
    DREXIT1 --> DRUPDATE
    
    DRPAUSE --> DRPAUSE
    DRPAUSE --> DREXIT2
    
    DREXIT2 --> DRSHIFT
    DREXIT2 --> DRUPDATE
    
    DRUPDATE --> IDLE
    DRUPDATE --> DRSELECT
    
    IRSELECT --> IRCAPTURE
    IRSELECT --> RESET
    
    IRCAPTURE --> IRSHIFT
    IRCAPTURE --> IREXIT1
    
    IRSHIFT --> IRSHIFT
    IRSHIFT --> IREXIT1
    
    IREXIT1 --> IRPAUSE
    IREXIT1 --> IRUPDATE
    
    IRPAUSE --> IRPAUSE
    IRPAUSE --> IREXIT2
    
    IREXIT2 --> IRSHIFT
    IREXIT2 --> IRUPDATE
    
    IRUPDATE --> IDLE
    IRUPDATE --> DRSELECT
```

The `JTAGState` enum defines all IEEE 1149.1 states with both SVF and IEEE naming conventions, while `JTAG_TRANSITIONS` provides the complete state transition matrix for validation and path planning.

Sources: [software/glasgow/applet/interface/jtag_probe/__init__.py:37-75]()

### Hardware Abstraction Components

The JTAG hardware abstraction consists of layered components that translate high-level operations into FPGA gateware commands:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `JTAGProbeBus` | Pin-level signal control | `elaborate()` - Creates I/O buffers for TCK, TMS, TDI, TDO, TRST |
| `JTAGProbeAdapter` | Signal timing and clock generation | `elaborate()` - Implements TCK generation with configurable period |
| `JTAGProbeDriver` | Command processing and FIFO management | `elaborate()` - Processes shift commands and auxiliary operations |
| `JTAGProbeSubtarget` | Complete FPGA integration | `elaborate()` - Combines all components with FIFO interfaces |

Sources: [software/glasgow/applet/interface/jtag_probe/__init__.py:78-302]()

### JTAG Interface Operations

The `JTAGProbeInterface` class provides the primary API for JTAG operations, implementing both low-level primitives and high-level register manipulation:

```mermaid
graph LR
    subgraph "Low-Level Operations"
        shift_tms["shift_tms()<br/>TMS sequence control"]
        shift_tdio["shift_tdio()<br/>Bidirectional data shift"]
        shift_tdi["shift_tdi()<br/>Data output only"]
        shift_tdo["shift_tdo()<br/>Data input only"]
        pulse_tck["pulse_tck()<br/>Clock generation"]
    end
    
    subgraph "State Management"
        enter_state["enter_*_state()<br/>State transitions"]
        traverse_path["traverse_state_path()<br/>Custom paths"]
        test_reset["test_reset()<br/>TAP reset"]
    end
    
    subgraph "Register Operations"
        exchange_ir["exchange_ir()<br/>Instruction register"]
        exchange_dr["exchange_dr()<br/>Data register"]
        read_ir["read_ir()<br/>IR read"]
        write_ir["write_ir()<br/>IR write"]
        read_dr["read_dr()<br/>DR read"]
        write_dr["write_dr()<br/>DR write"]
    end
    
    subgraph "Chain Analysis"
        scan_ir["scan_ir()<br/>IR chain length"]
        scan_dr["scan_dr()<br/>DR chain length"]
        interrogate_dr["interrogate_dr()<br/>IDCODE extraction"]
        interrogate_ir["interrogate_ir()<br/>IR boundary detection"]
        select_tap["select_tap()<br/>TAP isolation"]
    end
    
    enter_state --> shift_tms
    exchange_ir --> enter_state
    exchange_ir --> shift_tdio
    scan_ir --> shift_tdio
    select_tap --> scan_dr
    select_tap --> interrogate_dr
```

Sources: [software/glasgow/applet/interface/jtag_probe/__init__.py:315-914]()

## JTAG Applet Implementations

### JTAG Probe Applet

The `JTAGProbeApplet` serves as the foundation for all JTAG operations, providing direct access to JTAG chains and individual TAPs. It supports configurable pin assignments, clock frequencies, and auxiliary signals including TRST#.

Key features:
- Configurable TCK frequency (default 100 kHz)
- Support for TRST# signal with tri-state control
- Automatic TAP chain discovery and analysis
- Individual TAP selection and isolation
- Comprehensive register scan capabilities

Sources: [software/glasgow/applet/interface/jtag_probe/__init__.py:1147-1387]()

### JTAG Pinout Detection Applet

The `JTAGPinoutApplet` automatically discovers JTAG pin assignments from a set of candidate pins through systematic probing:

```mermaid
graph TD
    detect_pulls["detect_pulls()<br/>Identify pull resistors"]
    detect_tdo["detect_tdo()<br/>Find TDO candidates"]
    detect_tdi["detect_tdi()<br/>Validate TDI/TDO pairs"]
    detect_trst["detect_trst()<br/>Optional TRST# detection"]
    
    detect_pulls --> detect_tdo
    detect_tdo --> detect_tdi
    detect_tdi --> detect_trst
    
    subgraph "Detection Strategy"
        enter_shift_ir["enter_shift_ir()<br/>Initialize scan chain"]
        strobe_tck["strobe_tck()<br/>Clock manipulation"]
        pattern_match["Pattern correlation<br/>Random data verification"]
    end
    
    detect_tdo --> enter_shift_ir
    detect_tdi --> pattern_match
```

The detection process analyzes pin behavior under controlled stimulus to identify JTAG signal functions, supporting 4-16 pin configurations with automatic TRST# detection.

Sources: [software/glasgow/applet/interface/jtag_pinout/__init__.py:172-451]()

### OpenOCD Integration Applet

The `JTAGOpenOCDApplet` implements the OpenOCD remote bitbang protocol, enabling direct integration with OpenOCD debugging software:

| Command | Function | Implementation |
|---------|----------|----------------|
| `0-7` | Set TCK, TMS, TDI states | Direct signal control with timing |
| `R` | Sample TDO | Immediate read operation |
| `r,s,t,u` | Reset control (TRST#, SRST#) | Optional signal support |
| `B,b` | LED blink control | Visual feedback |
| `Z,z` | Sleep operations | Microsecond timing |

Sources: [software/glasgow/applet/interface/jtag_openocd/__init__.py:14-160]()

### SVF Test Vector Applet

The `JTAGSVFApplet` executes Serial Vector Format (SVF) test files, providing industry-standard test vector compatibility:

```mermaid
graph LR
    subgraph "SVF Commands"
        SIR["SIR<br/>Shift IR"]
        SDR["SDR<br/>Shift DR"]
        STATE["STATE<br/>State transitions"]
        RUNTEST["RUNTEST<br/>Clock cycles"]
        FREQUENCY["FREQUENCY<br/>Clock control"]
        TRST["TRST<br/>Reset control"]
    end
    
    subgraph "SVF Processing"
        SVFParser["SVFParser<br/>Command parsing"]
        SVFInterface["SVFInterface<br/>Command execution"]
        SVFOperation["SVFOperation<br/>Data management"]
    end
    
    SIR --> SVFInterface
    SDR --> SVFInterface
    STATE --> SVFInterface
    SVFParser --> SVFInterface
    SVFInterface --> SVFOperation
```

The implementation supports most SVF features including header/trailer operations, state path management, and timing constraints, with limitations on PIO operations.

Sources: [software/glasgow/applet/interface/jtag_svf/__init__.py:46-302]()

## TAP Chain Management

### Multi-TAP Chain Support

The system provides sophisticated support for JTAG chains containing multiple TAPs through the `TAPInterface` class:

```mermaid
graph TB
    subgraph "Chain Discovery"
        scan_reset_dr_ir["scan_reset_dr_ir()<br/>Capture reset values"]
        interrogate_dr["interrogate_dr()<br/>Extract IDCODE/BYPASS"]
        interrogate_ir["interrogate_ir()<br/>Determine IR lengths"]
    end
    
    subgraph "TAP Isolation"
        TAPInterface["TAPInterface<br/>Individual TAP control"]
        ir_prefix["IR prefix padding"]
        ir_suffix["IR suffix padding"]
        dr_prefix["DR prefix padding"]
        dr_suffix["DR suffix padding"]
    end
    
    subgraph "Chain Layout"
        TAP0["TAP 0<br/>Closest to TDI"]
        TAP1["TAP 1<br/>Middle device"]
        TAP2["TAP 2<br/>Closest to TDO"]
    end
    
    scan_reset_dr_ir --> interrogate_dr
    interrogate_dr --> interrogate_ir
    interrogate_ir --> TAPInterface
    
    TAPInterface --> TAP0
    TAPInterface --> TAP1
    TAPInterface --> TAP2
```

Each `TAPInterface` instance automatically handles prefix/suffix padding to isolate operations to a specific TAP within the chain, enabling transparent single-TAP semantics regardless of chain complexity.

Sources: [software/glasgow/applet/interface/jtag_probe/__init__.py:916-971]()

## Integration with Debug and Programming Systems

### Debug Applet Integration

The JTAG system serves as the transport layer for various debug architectures:

| Debug System | Applet | JTAG Usage |
|-------------|---------|------------|
| MIPS EJTAG | `DebugMIPSApplet` | PrAcc protocol implementation |
| ARC Debug | `DebugARCApplet` | Memory/register access |
| ARM Debug | Various | SWD and JTAG transport |

Sources: [software/glasgow/applet/debug/mips/__init__.py:15-16](), [software/glasgow/applet/debug/arc/__init__.py:25-26]()

### Programming Applet Integration

JTAG programming capabilities support various device families:

```mermaid
graph LR
    subgraph "Programming Targets"
        XC9500XL["XC9500XL CPLD<br/>Xilinx programming"]
        ICE40["iCE40 FPGA<br/>SRAM configuration"]
        SPARTAN6["Spartan-6<br/>JTAG programming"]
    end
    
    subgraph "Programming Operations"
        BlankCheck["blank_check()<br/>Device state verification"]
        BulkErase["bulk_erase()<br/>Full device erase"]
        Program["program()<br/>Bitstream loading"]
        Verify["verify()<br/>Readback verification"]
    end
    
    XC9500XL --> BlankCheck
    XC9500XL --> BulkErase
    ICE40 --> Program
    SPARTAN6 --> Verify
```

Sources: [software/glasgow/applet/program/xc9500xl/__init__.py:1-50]()

## Usage Patterns

### Basic JTAG Operations

```python
# Initialize JTAG probe
jtag_iface = await JTAGProbeApplet.run(device, args)

# Reset and identify chain
await jtag_iface.test_reset()
idcode = await jtag_iface.read_dr(32)

# Scan chain structure
ir_length = await jtag_iface.scan_ir_length()
dr_value, ir_value = await jtag_iface.scan_reset_dr_ir()

# Select specific TAP in chain
tap_iface = await jtag_iface.select_tap(0)
```

### OpenOCD Integration

```bash
# Start Glasgow OpenOCD server
glasgow run jtag-openocd -V 3.3 tcp:localhost:2222

# Connect OpenOCD
openocd -c 'adapter driver remote_bitbang; transport select jtag' \
        -c 'remote_bitbang port 2222' \
        -c 'reset_config none'
```

### Automatic Pinout Detection

```bash
# Detect JTAG pins on port A
glasgow run jtag-pinout -V 3.3 --pins A0:7

# Results provide arguments for jtag-probe
glasgow run jtag-probe -V 3.3 --tck A0 --tms A1 --tdi A2 --tdo A3
```

Sources: [docs/manual/src/use/basic.rst:1-181](), [docs/manual/src/use/repl-script.rst:1-210]()

---

# Page: Serial Communication Protocols

# Serial Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/manual/src/applets/interface/i2c_controller.rst](docs/manual/src/applets/interface/i2c_controller.rst)
- [software/glasgow/applet/display/pdi/__init__.py](software/glasgow/applet/display/pdi/__init__.py)
- [software/glasgow/applet/interface/i2c_controller/__init__.py](software/glasgow/applet/interface/i2c_controller/__init__.py)
- [software/glasgow/applet/interface/i2c_controller/test.py](software/glasgow/applet/interface/i2c_controller/test.py)
- [software/glasgow/applet/interface/qspi_controller/__init__.py](software/glasgow/applet/interface/qspi_controller/__init__.py)
- [software/glasgow/applet/interface/spi_controller/__init__.py](software/glasgow/applet/interface/spi_controller/__init__.py)
- [software/glasgow/applet/interface/uart/__init__.py](software/glasgow/applet/interface/uart/__init__.py)
- [software/glasgow/applet/memory/_25x/__init__.py](software/glasgow/applet/memory/_25x/__init__.py)
- [software/glasgow/applet/program/avr/spi/__init__.py](software/glasgow/applet/program/avr/spi/__init__.py)
- [software/glasgow/applet/program/ice40_sram/__init__.py](software/glasgow/applet/program/ice40_sram/__init__.py)
- [software/glasgow/applet/program/nrf24lx1/__init__.py](software/glasgow/applet/program/nrf24lx1/__init__.py)
- [software/glasgow/applet/radio/nrf24l01/__init__.py](software/glasgow/applet/radio/nrf24l01/__init__.py)
- [software/glasgow/gateware/__init__.py](software/glasgow/gateware/__init__.py)
- [software/glasgow/gateware/i2c.py](software/glasgow/gateware/i2c.py)
- [software/glasgow/gateware/uart.py](software/glasgow/gateware/uart.py)

</details>



This page documents the serial communication protocol implementations in Glasgow: UART, SPI, QSPI, and I²C. These applets provide controller (master) interfaces for communicating with external devices using standard serial protocols.

For JTAG and other specialized debug protocols, see [JTAG Interface System](#6.1). For PS/2 and other specialized protocols, see [Specialized Interface Protocols](#6.3). For logic analysis without active protocol participation, see [Logic Analyzer Applet](#6.4).

## Protocol Overview

Glasgow implements four primary serial communication protocols:

| Protocol | Lines | Speed | Addressing | Clock Stretching | Multi-Master |
|----------|-------|-------|------------|-----------------|--------------|
| UART | 2 (TX, RX) | Software configurable | No | N/A | N/A |
| SPI | 4 (CS, SCK, COPI, CIPO) | Software configurable | Chip Select | No | No |
| QSPI | 6 (CS, SCK, IO0-3) | Software configurable | Chip Select | No | No |
| I²C | 2 (SCL, SDA) | Software configurable | 7-bit address | Yes | Yes |

All protocols use a three-layer architecture:

```mermaid
graph TB
    subgraph "Python Layer"
        Interface["Interface Classes<br/>UARTInterface<br/>SPIControllerInterface<br/>QSPIControllerInterface<br/>I2CControllerInterface"]
        Pipe["USB Pipes<br/>add_inout_pipe()"]
        Clock["Clock Divisors<br/>add_clock_divisor()"]
    end
    
    subgraph "Gateware Layer"
        Component["Amaranth Components<br/>UARTComponent<br/>SPIControllerComponent<br/>QSPIControllerComponent<br/>I2CControllerComponent"]
        Core["Protocol Cores<br/>UART<br/>spi.Controller<br/>qspi.Controller<br/>I2CInitiator"]
        Streams["Stream Interfaces<br/>i_stream/o_stream"]
    end
    
    subgraph "Hardware Layer"
        IOBuffers["I/O Buffers<br/>DDR Capture<br/>CDC Sync"]
        Pins["Port Groups<br/>tx/rx<br/>cs/sck/copi/cipo<br/>scl/sda"]
    end
    
    Interface --> Pipe
    Interface --> Clock
    Pipe <--> Streams
    Clock --> Component
    Component --> Core
    Core --> IOBuffers
    IOBuffers <--> Pins
    
    style Interface fill:#e1f5ff
    style Component fill:#ffe1e1
    style Core fill:#e1ffe1
```

**Architecture Pattern**: All serial protocol applets follow a consistent structure where the Python `Interface` class manages USB communication via pipes, the Amaranth `Component` decodes commands from the stream, and the protocol `Core` implements the physical layer timing.

**Sources**: [software/glasgow/applet/interface/uart/__init__.py:152-306](), [software/glasgow/applet/interface/spi_controller/__init__.py:140-246](), [software/glasgow/applet/interface/qspi_controller/__init__.py:134-238](), [software/glasgow/applet/interface/i2c_controller/__init__.py:143-364]()

---

## UART Implementation

### Gateware Architecture

The UART implementation consists of three main components:

```mermaid
graph LR
    subgraph "UARTComponent"
        AutoBaud["UARTAutoBaud<br/>seq_size=32<br/>cyc output"]
        UART_Core["UART<br/>bit_cyc register<br/>tx/rx state machines"]
        MuxLogic["Mux Logic<br/>use_auto signal<br/>error counters"]
    end
    
    subgraph "Inputs"
        i_stream["i_stream<br/>TX data"]
        use_auto["use_auto"]
        manual_cyc["manual_cyc"]
    end
    
    subgraph "Outputs"
        o_stream["o_stream<br/>RX data"]
        auto_cyc["auto_cyc"]
        bit_cyc["bit_cyc"]
        rx_errors["rx_errors counter"]
        rx_overflow["rx_overflow counter"]
    end
    
    i_stream --> UART_Core
    use_auto --> MuxLogic
    manual_cyc --> MuxLogic
    
    AutoBaud --> MuxLogic
    MuxLogic --> UART_Core
    UART_Core --> o_stream
    AutoBaud --> auto_cyc
    MuxLogic --> bit_cyc
    UART_Core --> rx_errors
    UART_Core --> rx_overflow
    
    style AutoBaud fill:#ffe1e1
    style UART_Core fill:#e1ffe1
```

**Automatic Baud Rate Detection**: The `UARTAutoBaud` component [software/glasgow/applet/interface/uart/__init__.py:18-92]() implements a training algorithm that measures the shortest pulse width in a 32-edge sequence. This pulse width represents one bit time and is used to calculate the baud rate. The algorithm is consulted only when frame or parity errors occur [software/glasgow/applet/interface/uart/__init__.py:128-132]().

**Sources**: [software/glasgow/applet/interface/uart/__init__.py:95-149](), [software/glasgow/gateware/uart.py:43-259]()

### Python Interface

```mermaid
graph TB
    subgraph "UARTInterface Methods"
        set_baud["set_baud(baud)<br/>Calculate manual_cyc<br/>Disable auto mode"]
        use_auto_baud["use_auto_baud()<br/>Enable auto mode"]
        read["read(length, flush)<br/>Buffered receive"]
        read_all["read_all(flush)<br/>Drain buffer"]
        read_until["read_until(trailer)<br/>Pattern matching"]
        write["write(data, flush)<br/>Buffered transmit"]
        flush["flush()<br/>Force transmission"]
        monitor["monitor(interval)<br/>Error logging loop"]
    end
    
    subgraph "Register Access"
        use_auto_reg["_use_auto<br/>RW register"]
        manual_cyc_reg["_manual_cyc<br/>RW register"]
        auto_cyc_reg["_auto_cyc<br/>RO register"]
        bit_cyc_reg["_bit_cyc<br/>RO register"]
        rx_errors_reg["_rx_errors<br/>RO register"]
        rx_overflow_reg["_rx_overflow<br/>RO register"]
    end
    
    set_baud --> manual_cyc_reg
    set_baud --> use_auto_reg
    use_auto_baud --> use_auto_reg
    monitor --> bit_cyc_reg
    monitor --> rx_errors_reg
    monitor --> rx_overflow_reg
    
    style set_baud fill:#e1f5ff
    style monitor fill:#fff4e1
```

**Key Methods**:
- `set_baud(baud)` [software/glasgow/applet/interface/uart/__init__.py:182-190](): Calculates the clock cycle count for the desired baud rate using `round(1 / (baud * sys_clk_period))`
- `use_auto_baud()` [software/glasgow/applet/interface/uart/__init__.py:192-194](): Enables automatic baud rate detection on frame errors
- `read_until(trailer)` [software/glasgow/applet/interface/uart/__init__.py:221-229](): Implements pattern matching for protocol delimiters
- `monitor()` [software/glasgow/applet/interface/uart/__init__.py:246-271](): Background task that logs baud rate changes and error counters

**Sources**: [software/glasgow/applet/interface/uart/__init__.py:152-272]()

### UART Applet Usage

The `UARTApplet` provides three operational modes:

| Mode | Description | File Descriptor |
|------|-------------|----------------|
| `tty` | Connect to stdin/stdout | `sys.stdin` / `sys.stdout` |
| `pty` | Create pseudo-terminal | `pty.openpty()` |
| `socket` | TCP/Unix socket server | `ServerEndpoint` |

**TTY Mode Features**: When stdin is a TTY, the applet enters raw mode (disables echo, canonical input) and implements a two-character escape sequence `~.` to exit gracefully [software/glasgow/applet/interface/uart/__init__.py:374-396]().

**Sources**: [software/glasgow/applet/interface/uart/__init__.py:274-441]()

---

## SPI/QSPI Implementation

### Command Protocol

SPI and QSPI controllers use a packet-based command protocol:

```mermaid
graph TB
    subgraph "Command Types"
        Select["Select<br/>cmd=0x0_<br/>chip index"]
        Transfer["Transfer<br/>cmd=0x1_<br/>mode | count | data"]
        Delay["Delay<br/>cmd=0x2_<br/>count in µs"]
        Sync["Sync<br/>cmd=0x3_<br/>barrier"]
    end
    
    subgraph "Transfer Modes"
        Put["Put<br/>Write only"]
        Get["Get<br/>Read only"]
        Swap["Swap<br/>Full duplex"]
        Dummy["Dummy<br/>Clock cycles"]
    end
    
    subgraph "QSPI Extensions"
        PutX1["PutX1<br/>1-bit write"]
        PutX2["PutX2<br/>2-bit write"]
        PutX4["PutX4<br/>4-bit write"]
        GetX1["GetX1<br/>1-bit read"]
        GetX2["GetX2<br/>2-bit read"]
        GetX4["GetX4<br/>4-bit read"]
    end
    
    Transfer --> Put
    Transfer --> Get
    Transfer --> Swap
    Transfer --> Dummy
    
    Transfer -.QSPI.-> PutX1
    Transfer -.QSPI.-> PutX2
    Transfer -.QSPI.-> PutX4
    Transfer -.QSPI.-> GetX1
    Transfer -.QSPI.-> GetX2
    Transfer -.QSPI.-> GetX4
    
    style Transfer fill:#e1f5ff
    style PutX4 fill:#ffe1e1
```

**Command Encoding**: Commands are sent as a single byte with the upper 4 bits containing the command type (`SPICommand` enum) and the lower 4 bits containing mode or chip index [software/glasgow/applet/interface/spi_controller/__init__.py:19-24]().

**Sources**: [software/glasgow/applet/interface/spi_controller/__init__.py:26-137](), [software/glasgow/applet/interface/qspi_controller/__init__.py:26-131]()

### SPI Controller State Machine

```mermaid
stateDiagram-v2
    [*] --> ReadCommand
    
    ReadCommand --> ReadCommand: Select
    ReadCommand --> ReadCount0: Transfer/Delay
    ReadCommand --> Sync: Sync
    
    ReadCount0 --> ReadCount8
    ReadCount8 --> Transfer: Transfer
    ReadCount8 --> Delay: Delay
    
    Transfer --> Transfer: count > 0
    Transfer --> ReadCommand: count = 0
    
    Delay --> Delay: timer > 0
    Delay --> ReadCommand: timer = 0
    
    Sync --> ReadCommand: o_stream.ready
    
    note right of ReadCommand
        Decode command byte
        Extract chip/mode
    end note
    
    note right of Transfer
        Put: consume i_stream
        Get: produce o_stream
        Swap: both
    end note
    
    note right of Delay
        Timer = us_cycles
        Decrement per clock
    end note
```

**State Machine Logic**: The controller FSM [software/glasgow/applet/interface/spi_controller/__init__.py:64-136]() decodes commands, manages byte counts, and coordinates data transfer between USB streams and the SPI controller core. The `is_put` and `is_get` signals control stream handshaking [software/glasgow/applet/interface/spi_controller/__init__.py:59-60]().

**Sources**: [software/glasgow/applet/interface/spi_controller/__init__.py:26-137]()

### Python Interface Pattern

```mermaid
graph TB
    subgraph "Context Manager Pattern"
        select["async with select(index)<br/>Assert CS#"]
        operations["write()<br/>read()<br/>exchange()<br/>dummy()"]
        deselect["Exit context<br/>Deassert CS#"]
    end
    
    subgraph "Synchronization"
        flush["flush()<br/>Send queued data"]
        sync["synchronize()<br/>Round-trip barrier"]
    end
    
    subgraph "Clock Control"
        clock_div["clock: ClockDivisor<br/>set_frequency(Hz)"]
    end
    
    select --> operations
    operations --> deselect
    operations --> flush
    flush --> sync
    
    style select fill:#e1f5ff
    style sync fill:#ffe1e1
```

**Chip Select Management**: The `select()` async context manager [software/glasgow/applet/interface/spi_controller/__init__.py:171-187]() ensures CS# is asserted only during the transaction and automatically deasserted on exit. A dummy transfer forces CS# high after deselection [software/glasgow/applet/interface/spi_controller/__init__.py:183-186]().

**Chunking**: Both interfaces implement `_chunked()` [software/glasgow/applet/interface/spi_controller/__init__.py:165-169]() to split large transfers into 64KB blocks, matching the 16-bit count field in the command protocol.

**Sources**: [software/glasgow/applet/interface/spi_controller/__init__.py:140-246](), [software/glasgow/applet/interface/qspi_controller/__init__.py:134-238]()

### Usage Example from Memory Applet

The 25-series Flash memory applet demonstrates typical SPI usage patterns:

```mermaid
sequenceDiagram
    participant App as Memory25xInterface
    participant SPI as SPIControllerInterface
    participant Flash as 25x Flash IC
    
    Note over App,Flash: Read Operation
    App->>SPI: async with select()
    SPI->>Flash: CS# = 0
    App->>SPI: write([0x03, addr_h, addr_m, addr_l])
    SPI->>Flash: Command + Address
    App->>SPI: read(length)
    Flash->>SPI: Data bytes
    SPI->>App: data
    App->>SPI: exit select()
    SPI->>Flash: CS# = 1
    
    Note over App,Flash: Program Operation
    App->>SPI: async with select()
    App->>SPI: write([0x02, addr, ...data])
    App->>SPI: exit select()
    App->>App: poll status until WIP=0
```

**Command Structure**: Flash memory commands follow the pattern: opcode byte, optional address bytes, optional dummy cycles, then data [software/glasgow/applet/memory/_25x/__init__.py:49-62]().

**Sources**: [software/glasgow/applet/memory/_25x/__init__.py:39-227]()

---

## I²C Implementation

### Gateware Components

```mermaid
graph TB
    subgraph "I2CBus - Physical Layer"
        Sync["FFSynchronizer<br/>SCL/SDA input"]
        Detect["Edge Detection<br/>start/stop/sample/setup"]
    end
    
    subgraph "I2CInitiator - Master"
        Divisor["divisor register<br/>period_cyc / 4"]
        Timer["Timer + Strobe<br/>4 phases per bit"]
        FSM["Transfer FSM<br/>start/stop/write/read"]
        Stretch["Clock Stretch<br/>Monitor scl_i"]
    end
    
    subgraph "I2CTarget - Slave"
        AddrMatch["Address Match<br/>7-bit compare"]
        ShiftReg["Shift Registers<br/>shreg_i/shreg_o"]
        StateMachine["State Machine<br/>IDLE/START/ADDR/DATA/ACK"]
    end
    
    Sync --> Detect
    Detect --> FSM
    Detect --> StateMachine
    
    Divisor --> Timer
    Timer --> FSM
    FSM --> Stretch
    
    AddrMatch --> StateMachine
    StateMachine --> ShiftReg
    
    style FSM fill:#e1f5ff
    style StateMachine fill:#ffe1e1
```

**Bus Conditions**: The `I2CBus` component [software/glasgow/gateware/i2c.py:13-61]() detects four bus conditions:
- `start`: SCL high, SDA falling
- `stop`: SCL high, SDA rising
- `sample`: SCL rising edge (read data)
- `setup`: SCL falling edge (change data)

**Clock Stretching**: The `I2CInitiator` supports clock stretching by monitoring `scl_i` and pausing the timer when SCL is held low by the target [software/glasgow/gateware/i2c.py:134-136]().

**Sources**: [software/glasgow/gateware/i2c.py:13-256]()

### Initiator State Machine Detail

```mermaid
stateDiagram-v2
    [*] --> IDLE
    
    IDLE --> START_SCL_L: start
    IDLE --> STOP_SCL_L: stop
    IDLE --> WRITE_DATA_SCL_L: write
    IDLE --> READ_DATA_SCL_L: read
    
    START_SCL_L --> START_SDA_H
    START_SDA_H --> START_SCL_H
    START_SCL_H --> START_SDA_L
    START_SDA_L --> IDLE
    
    WRITE_DATA_SCL_L --> WRITE_DATA_SDA_X
    WRITE_DATA_SDA_X --> WRITE_DATA_SCL_H
    WRITE_DATA_SCL_H --> WRITE_DATA_SDA_N
    WRITE_DATA_SDA_N --> WRITE_DATA_SCL_L: bitno<7
    WRITE_DATA_SDA_N --> WRITE_ACK_SCL_L: bitno=7
    
    WRITE_ACK_SCL_L --> WRITE_ACK_SDA_H
    WRITE_ACK_SDA_H --> WRITE_ACK_SCL_H
    WRITE_ACK_SCL_H --> WRITE_ACK_SDA_N
    WRITE_ACK_SDA_N --> IDLE
    
    READ_DATA_SCL_L --> READ_DATA_SDA_H
    READ_DATA_SDA_H --> READ_DATA_SCL_H
    READ_DATA_SCL_H --> READ_DATA_SDA_N
    READ_DATA_SDA_N --> READ_DATA_SCL_L: bitno<7
    READ_DATA_SDA_N --> READ_ACK_SCL_L: bitno=7
    
    READ_ACK_SCL_L --> READ_ACK_SDA_X
    READ_ACK_SDA_X --> READ_ACK_SCL_H
    READ_ACK_SCL_H --> READ_ACK_SDA_N
    READ_ACK_SDA_N --> IDLE
    
    STOP_SCL_L --> STOP_SDA_L
    STOP_SDA_L --> STOP_SCL_H
    STOP_SCL_H --> STOP_SDA_H
    STOP_SDA_H --> IDLE
```

**Timing Control**: Each state transition is gated by the `stb` signal generated by the timer. States are organized into groups: `scl_l` (drive SCL low), `scl_h` (release SCL and wait for clock stretch), and `stb_x` (wait for strobe) [software/glasgow/gateware/i2c.py:145-254]().

**Sources**: [software/glasgow/gateware/i2c.py:64-256]()

### I²C Controller Interface

```mermaid
graph TB
    subgraph "High-Level API"
        write["write(address, data)<br/>Single write transaction"]
        read["read(address, count)<br/>Single read transaction"]
        ping["ping(address)<br/>Address probe"]
        scan["scan(addresses)<br/>Bus enumeration"]
        device_id["device_id(address)<br/>Standard Device ID"]
    end
    
    subgraph "Transaction Context"
        transaction["async with transaction()<br/>Multi-operation sequence"]
        multi_write["write() # no stop"]
        rep_start["read() # repeated start"]
        final_stop["exit # stop"]
    end
    
    subgraph "Low-Level Commands"
        do_start["_do_start()<br/>START condition"]
        do_addr["_do_addr(addr, read)<br/>Address byte"]
        do_write["_do_write(data)<br/>Data bytes + ACK check"]
        do_read["_do_read(count)<br/>Data bytes + ACK gen"]
        do_stop["_do_stop()<br/>STOP condition"]
    end
    
    write --> do_start
    write --> do_addr
    write --> do_write
    write --> do_stop
    
    read --> do_start
    read --> do_addr
    read --> do_read
    read --> do_stop
    
    transaction --> multi_write
    multi_write --> rep_start
    rep_start --> final_stop
    
    style transaction fill:#e1f5ff
    style do_start fill:#ffe1e1
```

**Transaction Management**: The `transaction()` context manager [software/glasgow/applet/interface/i2c_controller/__init__.py:239-270]() sets the `_multi` flag, which prevents individual `write()` and `read()` calls from generating STOP conditions. This enables complex transaction patterns like EEPROM random reads: `S ADDR W DATA Sr ADDR R DATA P`.

**Command Encoding**: I²C operations are encoded as single-byte commands (`_Command` enum) with 16-bit counts for write/read lengths [software/glasgow/applet/interface/i2c_controller/__init__.py:26-30]().

**Error Handling**: All operations that expect acknowledgement raise `I2CNotAcknowledged` if NACK is received [software/glasgow/applet/interface/i2c_controller/__init__.py:22-23]().

**Sources**: [software/glasgow/applet/interface/i2c_controller/__init__.py:33-364]()

### I²C Transaction Examples

```mermaid
sequenceDiagram
    participant App as User Code
    participant Iface as I2CControllerInterface
    participant Bus as I²C Bus
    
    Note over App,Bus: Simple Write
    App->>Iface: write(0x50, [0xAA, 0xBB])
    Iface->>Bus: S
    Iface->>Bus: 0xA0 (addr<<1 | 0)
    Bus->>Iface: ACK
    Iface->>Bus: 0xAA
    Bus->>Iface: ACK
    Iface->>Bus: 0xBB
    Bus->>Iface: ACK
    Iface->>Bus: P
    
    Note over App,Bus: EEPROM Random Read
    App->>Iface: async with transaction()
    App->>Iface: write(0x50, [0x00])
    Iface->>Bus: S 0xA0 W 0x00 A
    App->>Iface: read(0x50, 2)
    Iface->>Bus: Sr 0xA1 R D1 A D2 nA
    App->>Iface: exit transaction()
    Iface->>Bus: P
    
    Note over App,Bus: Address Scan
    App->>Iface: scan()
    loop For each address
        Iface->>Bus: S ADDR W
        alt ACK
            Bus->>Iface: ACK
            Iface->>Bus: P
        else NACK
            Bus->>Iface: NACK
            Note over Iface: Continue scan
        end
    end
```

**Device ID Command**: The standard Device ID retrieval [software/glasgow/applet/interface/i2c_controller/__init__.py:342-363]() uses reserved address `0b1111_100` and returns a 3-byte identifier containing manufacturer ID, part identifier, and revision.

**Sources**: [software/glasgow/applet/interface/i2c_controller/__init__.py:225-364]()

---

## Common Interface Patterns

### Clock Divisor Management

All serial protocols expose a `ClockDivisor` object for runtime frequency control:

```mermaid
graph LR
    subgraph "Clock Configuration"
        Freq["set_frequency(hz)<br/>Calculate divisor"]
        Period["ref_period<br/>Base clock period"]
        Divisor["divisor register<br/>Written to gateware"]
    end
    
    subgraph "Protocol-Specific Scaling"
        UART_Scale["UART: bit_cyc = divisor"]
        SPI_Scale["SPI: period_cyc = divisor * 2"]
        I2C_Scale["I²C: bit_cyc = divisor * 4"]
    end
    
    Freq --> Period
    Period --> Divisor
    Divisor --> UART_Scale
    Divisor --> SPI_Scale
    Divisor --> I2C_Scale
    
    style Freq fill:#e1f5ff
```

**Reference Periods**:
- UART: `sys_clk_period` [software/glasgow/applet/interface/uart/__init__.py:169]()
- SPI/QSPI: `sys_clk_period` [software/glasgow/applet/interface/spi_controller/__init__.py:154]()
- I²C: `sys_clk_period * 4` (four phases per bit) [software/glasgow/applet/interface/i2c_controller/__init__.py:154]()

**Sources**: [software/glasgow/abstract/__init__.py](), [software/glasgow/applet/interface/uart/__init__.py:169](), [software/glasgow/applet/interface/spi_controller/__init__.py:153-154](), [software/glasgow/applet/interface/i2c_controller/__init__.py:153-154]()

### Stream-Based Command Processing

All protocol controllers use the stream-based command pattern:

| Component | Command Input | Data Output | Synchronization |
|-----------|--------------|-------------|-----------------|
| `UARTComponent` | None (direct streaming) | `o_stream` | Implicit via ready/valid |
| `SPIControllerComponent` | `i_stream` (commands) | `o_stream` (results) | Sync command |
| `QSPIControllerComponent` | `i_stream` (commands) | `o_stream` (results) | Sync command |
| `I2CControllerComponent` | `i_stream` (commands) | `o_stream` (status/data) | Implicit via FSM |

**Backpressure Handling**: All components implement proper stream backpressure using `valid` and `ready` signals to prevent data loss during USB latency [software/glasgow/applet/interface/spi_controller/__init__.py:100-121]().

**Sources**: [software/glasgow/applet/interface/uart/__init__.py:95-149](), [software/glasgow/applet/interface/spi_controller/__init__.py:26-137](), [software/glasgow/applet/interface/qspi_controller/__init__.py:26-131](), [software/glasgow/applet/interface/i2c_controller/__init__.py:33-140]()

### Pin Configuration and Pulls

Serial interfaces require specific pull resistor configurations:

```mermaid
graph TB
    subgraph "UART Configuration"
        UART_RX["RX pin<br/>use_pulls: high<br/>Idle state = 1"]
        UART_TX["TX pin<br/>Buffer output<br/>Init state = 1"]
    end
    
    subgraph "SPI Configuration"
        SPI_CS["CS pin<br/>Output only<br/>Active low"]
        SPI_SCK["SCK pin<br/>Output only<br/>Mode dependent"]
        SPI_COPI["COPI pin<br/>Output only"]
        SPI_CIPO["CIPO pin<br/>Input only"]
    end
    
    subgraph "QSPI Configuration"
        QSPI_IO["IO[3:0] pins<br/>use_pulls: high<br/>WP#/HOLD# default high"]
    end
    
    subgraph "I²C Configuration"
        I2C_SCL["SCL pin<br/>use_pulls: high<br/>Open-drain"]
        I2C_SDA["SDA pin<br/>use_pulls: high<br/>Open-drain"]
    end
    
    style QSPI_IO fill:#ffe1e1
    style I2C_SCL fill:#e1f5ff
    style I2C_SDA fill:#e1f5ff
```

**I²C Pull Configuration**: The I²C interface explicitly requests pull-up resistors on both SCL and SDA [software/glasgow/applet/interface/i2c_controller/__init__.py:149](). This is required for proper open-drain operation.

**QSPI Pull Configuration**: The QSPI interface pulls IO[2:3] high to keep WP# (Write Protect) and HOLD# inactive by default [software/glasgow/applet/interface/qspi_controller/__init__.py:140]().

**Sources**: [software/glasgow/applet/interface/uart/__init__.py:159-160](), [software/glasgow/applet/interface/spi_controller/__init__.py:149](), [software/glasgow/applet/interface/qspi_controller/__init__.py:139-140](), [software/glasgow/applet/interface/i2c_controller/__init__.py:149]()

---

# Page: Specialized Interface Protocols

# Specialized Interface Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/display/hd44780/__init__.py](software/glasgow/applet/display/hd44780/__init__.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/interface/ps2_host/__init__.py](software/glasgow/applet/interface/ps2_host/__init__.py)
- [software/glasgow/applet/interface/sbw_probe/__init__.py](software/glasgow/applet/interface/sbw_probe/__init__.py)
- [software/glasgow/applet/memory/floppy/__init__.py](software/glasgow/applet/memory/floppy/__init__.py)
- [software/glasgow/applet/memory/floppy/mfm.py](software/glasgow/applet/memory/floppy/mfm.py)
- [software/glasgow/applet/memory/onfi/__init__.py](software/glasgow/applet/memory/onfi/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)
- [software/glasgow/applet/sensor/hx711/__init__.py](software/glasgow/applet/sensor/hx711/__init__.py)
- [software/glasgow/applet/sensor/mouse_ps2/__init__.py](software/glasgow/applet/sensor/mouse_ps2/__init__.py)
- [software/glasgow/applet/video/hub75_output/__init__.py](software/glasgow/applet/video/hub75_output/__init__.py)
- [software/glasgow/applet/video/rgb_input/__init__.py](software/glasgow/applet/video/rgb_input/__init__.py)

</details>



## Purpose and Scope

This page documents specialized interface protocol implementations that provide generic communication capabilities beyond the common serial protocols (UART, SPI, I2C) covered in [Serial Communication Protocols](#6.2). These protocols include:

- **PS/2 Host Interface**: Bidirectional serial protocol for keyboards and auxiliary devices
- **Spy-Bi-Wire (SBW)**: Two-wire JTAG adaptation for MSP430 microcontrollers

For JTAG probe functionality, see [JTAG Interface System](#6.1). For device-specific implementations that use these protocols (e.g., PS/2 mouse sensor), refer to the respective device applet categories.

---

## PS/2 Host Interface

The PS/2 host interface implements the IBM PS/2 protocol for communicating with keyboards, mice, and other auxiliary devices. The protocol uses a bidirectional serial interface with device-generated clock and provides deterministic, host-initiated communication.

### Physical Layer Architecture

```mermaid
graph TB
    subgraph "PS/2 Physical Bus"
        CLK["Clock Line<br/>(Device-Generated)"]
        DATA["Data Line<br/>(Bidirectional)"]
        RST["Reset Line<br/>(Optional)"]
    end
    
    subgraph "PS2Bus Gateware"
        ClkBuf["clock_buffer<br/>io.Buffer('io')"]
        DataBuf["data_buffer<br/>io.Buffer('io')"]
        RstBuf["reset_buffer<br/>io.Buffer('o')"]
        ClkSync["FFSynchronizer<br/>(clock_i)"]
        DataSync["FFSynchronizer<br/>(data_i)"]
        EdgeDet["Edge Detector<br/>(falling, rising)"]
    end
    
    subgraph "Controller Signals"
        ClkOut["clock_o<br/>(inhibit control)"]
        DataOut["data_o<br/>(TX data)"]
        ClkIn["clock_i<br/>(synchronized)"]
        DataIn["data_i<br/>(synchronized)"]
        Fall["falling<br/>(sample point)"]
        Rise["rising<br/>(shift point)"]
    end
    
    CLK --> ClkBuf
    DATA --> DataBuf
    RST --> RstBuf
    
    ClkBuf --> ClkSync
    DataBuf --> DataSync
    
    ClkSync --> ClkIn
    DataSync --> DataIn
    ClkSync --> EdgeDet
    
    ClkOut --> ClkBuf
    DataOut --> DataBuf
    
    EdgeDet --> Fall
    EdgeDet --> Rise
```

**Sources**: [software/glasgow/applet/interface/ps2_host/__init__.py:95-136]()

The physical layer uses **asynchronous clock-data signaling** where the device generates clock pulses and data is sampled during the clock low half-period. Unlike synchronous protocols, PS/2 sample points are phase-shifted 90° from clock edges, similar to I²C timing requirements.

**Key Characteristics**:
- **Clock inhibition**: Host can force clock low to prevent device transmission
- **Bidirectional data**: Single data line with turnaround protocol
- **Open-drain logic**: Pull-up resistors required, active = 0V, inactive = 5V
- **Frame structure**: 11 bits (start, 8 data, parity, stop)

### Protocol Frame Structure

| Bit Position | Purpose | Value |
|--------------|---------|-------|
| 0 | Start bit | Always 0 |
| 1-8 | Data byte | LSB first |
| 9 | Parity bit | Odd parity |
| 10 | Stop bit | Always 1 |

The frame is validated by `_verify_frame()` which checks start=0, stop=1, and correct odd parity. Frame preparation uses `_prepare_frame()` to compute parity automatically.

**Sources**: [software/glasgow/applet/interface/ps2_host/__init__.py:70-93]()

### Gateware State Machine

```mermaid
stateDiagram-v2
    [*] --> IDLE
    
    IDLE --> IDLE: en=0 (inhibit clock)
    IDLE --> SEND_BIT: en=1, i_valid=1
    IDLE --> RECV_BIT: en=1, i_valid=0
    
    SEND_BIT --> SEND_BIT: bitno < 12
    SEND_BIT --> RECV_BIT: bitno = 12 (after ack)
    SEND_BIT --> IDLE: en=0
    
    RECV_BIT --> RECV_BIT: bitno < 11
    RECV_BIT --> IDLE: bitno = 11
    RECV_BIT --> IDLE: en=0
    
    note right of SEND_BIT
        Host transmits:
        - Setup data on falling edge
        - Shift on rising edge
        - Bit 11 is device ACK
    end note
    
    note right of RECV_BIT
        Host receives:
        - Sample data on falling edge
        - Shift on falling edge
        - Validate frame on complete
    end note
```

The `PS2HostController` FSM manages bidirectional communication with these key features:

1. **Host Transmit**: Sets up data before falling edge, reads device acknowledgment (line control bit) after 11 bits
2. **Host Receive**: Samples data on falling clock edge, validates frame structure
3. **Clock Control**: Can inhibit communication by holding clock low

**Sources**: [software/glasgow/applet/interface/ps2_host/__init__.py:139-226]()

### Command Processing Architecture

The `PS2HostSubtarget` implements a command processor that manages communication sequences:

```mermaid
graph LR
    subgraph "Command Structure"
        Cmd["Command Byte<br/>bit[7]: has data<br/>bit[6:0]: response count"]
        Data["Data Byte<br/>(if bit[7]=1)"]
    end
    
    subgraph "Response Structure"
        LineAck["Line Acknowledge<br/>(1 byte)"]
        CmdAck["Command ACK<br/>(FA/FE/FC/FD)"]
        Result["Result Data<br/>(count bytes)"]
        Error["Error Indicator<br/>(parity error pos)"]
    end
    
    subgraph "State Machine Flow"
        RecvCmd["RECV-COMMAND"]
        WriteCmd["WRITE-BYTE<br/>WRITE-WAIT<br/>WRITE-CHECK"]
        ReadCmd["READ-WAIT<br/>READ-BYTE"]
        SendErr["SEND-ERROR"]
        Inhibit["INHIBIT<br/>INHIBIT-WAIT"]
    end
    
    Cmd --> RecvCmd
    Data --> WriteCmd
    
    RecvCmd --> WriteCmd
    RecvCmd --> ReadCmd
    
    WriteCmd --> LineAck
    WriteCmd --> ReadCmd
    WriteCmd --> Inhibit
    
    ReadCmd --> CmdAck
    ReadCmd --> Result
    ReadCmd --> SendErr
    
    SendErr --> Error
    SendErr --> Inhibit
    
    Inhibit --> RecvCmd
```

**Command Processing**:
- **Write sequence**: Send command byte, receive line ACK, then optional response bytes
- **Read sequence**: Receive response bytes with parity checking
- **Error handling**: Track first parity error position, send error byte
- **Inhibit period**: Wait after each transaction to allow device to stabilize

**Sources**: [software/glasgow/applet/interface/ps2_host/__init__.py:228-327]()

### Software Interface API

The `PS2HostInterface` provides high-level command abstraction:

```python
async def send_command(self, cmd, ret=0):
    """
    Send command and receive response
    
    Args:
        cmd: Command byte (0x00-0xFF)
        ret: Number of response bytes expected (0-126)
    
    Returns:
        tuple: (cmd_ack, *result_bytes)
    
    Raises:
        PS2HostError: On NAK or parity error
    """
```

**Key Methods**:
- `send_command()`: Synchronous command-response transaction
- Internal command framing: `[0x80|(ret+1), cmd]` → `[line_ack, cmd_ack, *result, error]`
- ACK values: `0xFA` = ACK, `0xFE`/`0xFC`/`0xFD` = NAK/error

**Sources**: [software/glasgow/applet/interface/ps2_host/__init__.py:333-368]()

### Protocol Notes and Design Decisions

The PS/2 implementation addresses several protocol ambiguities:

| Issue | Standard Approach | Glasgow Approach | Rationale |
|-------|-------------------|------------------|-----------|
| Frame boundaries | Not explicit | Host-initiated only | Prevents buffering ambiguity |
| Unsolicited packets | Device can send anytime | Dropped when not polling | Deterministic communication |
| Response length | Not always known | Specified per command | Avoids truncation issues |
| Clock generation | Device-controlled | Host can inhibit | Flow control mechanism |

The implementation treats PS/2 as **packet-oriented** rather than byte-oriented, with each transaction being atomic. This contrasts with the Intel 8042 controller approach which encapsulates protocol handling internally.

**Sources**: [software/glasgow/applet/interface/ps2_host/__init__.py:1-61]()

---

## Spy-Bi-Wire (SBW) Probe Interface

Spy-Bi-Wire is a two-wire JTAG adaptation used by Texas Instruments MSP430 microcontrollers. It multiplexes JTAG's four signals (TMS, TDI, TDO, TCK) onto two wires (SBWTCK and SBWTDIO), enabling debugging through the same pins used for application I/O.

### SBW vs. Standard JTAG Mapping

```mermaid
graph TB
    subgraph "Standard JTAG (4-wire)"
        TCK["TCK<br/>(Clock)"]
        TMS["TMS<br/>(Mode Select)"]
        TDI["TDI<br/>(Data In)"]
        TDO["TDO<br/>(Data Out)"]
    end
    
    subgraph "Spy-Bi-Wire (2-wire)"
        SBWTCK["SBWTCK<br/>(Clock + Sync)"]
        SBWTDIO["SBWTDIO<br/>(Bidirectional Data)"]
    end
    
    subgraph "Time Slot Structure"
        Slot1["Slot 1:<br/>TMS bit"]
        Slot2["Slot 2:<br/>TDI bit"]
        Slot3["Slot 3:<br/>TDO bit"]
    end
    
    TCK -.->|"Clock edges"| SBWTCK
    TMS -.->|"1st data slot"| Slot1
    TDI -.->|"2nd data slot"| Slot2
    TDO -.->|"3rd data slot"| Slot3
    
    Slot1 --> SBWTDIO
    Slot2 --> SBWTDIO
    Slot3 --> SBWTDIO
    
    SBWTCK -.->|"Phase control"| Slot1
    SBWTCK -.->|"Phase control"| Slot2
    SBWTCK -.->|"Phase control"| Slot3
```

Each JTAG bit transmission requires **three time slots** on SBWTDIO, synchronized by SBWTCK edges. The protocol maintains JTAG TAP state machine semantics while reducing pin count from 4 to 2.

**Sources**: [software/glasgow/applet/interface/sbw_probe/__init__.py:1-18]()

### SBW Protocol Timing

The SBW protocol uses a precise time-slotted structure where each JTAG operation consists of three phases:

| Phase | SBWTCK | SBWTDIO | Duration | Purpose |
|-------|--------|---------|----------|---------|
| TMS | Low → High → Low | Host drives TMS | half_cyc × 2 | TAP state transition |
| TDI/TCLK | Low → High → Low | Host drives TDI or TCLK | half_cyc × 2 | Data/clock to device |
| TDO | Low → High → Low | Device drives TDO | half_cyc × 2 | Data from device |

The timing is controlled by `period_cyc` which defines one complete SBWTCK cycle. Critical timing constraints:
- **half_cyc**: Half-period for SBWTCK high/low phases
- **quart_cyc**: Quarter-period for TCLK synchronization points
- TDI and TDO turnaround requires explicit bus direction control

**Sources**: [software/glasgow/applet/interface/sbw_probe/__init__.py:71-98]()

### Gateware Architecture

```mermaid
graph TB
    subgraph "Controller Infrastructure"
        Words["i_words<br/>(JTAG commands)"]
        OutWords["o_words<br/>(JTAG responses)"]
    end
    
    subgraph "SpyBiWireProbeController"
        Enframer["Enframer<br/>(words → frames)"]
        Frontend["Frontend<br/>(SBW timing)"]
        Deframer["Deframer<br/>(frames → words)"]
        TCLKLogic["TCLK Management<br/>(level/latch/toggle)"]
    end
    
    subgraph "Frame Processing"
        OutFrame["OutputFrame<br/>(tms, tdi, tdo_en, last)"]
        InFrame["InputFrame<br/>(tdo, last)"]
    end
    
    subgraph "Physical Layer"
        SBWTCK["SBWTCK Pin<br/>(clock out)"]
        SBWTDIO["SBWTDIO Pin<br/>(bidirectional)"]
    end
    
    Words --> Enframer
    Enframer --> OutFrame
    OutFrame --> Frontend
    
    Frontend --> SBWTCK
    Frontend --> SBWTDIO
    SBWTDIO --> Frontend
    
    Frontend --> InFrame
    InFrame --> Deframer
    Deframer --> OutWords
    
    TCLKLogic --> Frontend
```

**Key Components**:

1. **Enframer** ([sbw_probe/__init__.py:32-69]()): Converts JTAG word commands to bit-level frames
   - Extracts bits from `words.p.data` based on `words.p.size`
   - Sets `tms`, `tdi`, `tdo_en` based on `words.p.mode` (ShiftTMS/ShiftTDI/ShiftTDIO)
   - Handles TDI idle state (drives high per IEEE 1149.1)

2. **Frontend** ([sbw_probe/__init__.py:71-210]()): Implements SBW timing protocol
   - Manages three-slot transmission sequence
   - Controls SBWTCK generation and SBWTDIO direction
   - Synchronizes TCLK signal with TDI slots

3. **Deframer** ([sbw_probe/__init__.py:212-242]()): Reconstructs JTAG words from bit frames
   - Accumulates TDO bits into bytes
   - Generates word-complete strobes

**Sources**: [software/glasgow/applet/interface/sbw_probe/__init__.py:32-242]()

### SBW Entry Sequence and Reset

The Frontend implements the MSP430 SBW entry sequence as specified in "JTAG Access Entry Sequences (for Devices That Support SBW)":

```mermaid
stateDiagram-v2
    [*] --> RESET_1
    
    RESET_1 --> RESET_2: SBWTCK: 0→1 after half_cyc
    RESET_2 --> RESET_3: SBWTCK: 1→0 after half_cyc
    RESET_3 --> IDLE: SBWTCK: 0→1
    
    IDLE --> TMS_HOLD: o_stream.valid & enabled
    
    TMS_HOLD --> TDI_SETUP: timer = 0
    TDI_SETUP --> TDI_HOLD: timer = 0
    TDI_HOLD --> TDO_TURNAROUND: timer = 0
    
    TDO_TURNAROUND --> TDO_SETUP: timer = 0
    TDO_SETUP --> TDO_CAPTURE: timer = 0
    TDO_CAPTURE --> TDO_RETURN: tdo_en
    TDO_CAPTURE --> IDLE: ~tdo_en
    
    TDO_RETURN --> IDLE: i_stream.ready
    
    note right of RESET_1
        SBW entry sequence:
        Generate initial SBWTCK
        pulses to sync device
    end note
    
    note right of TMS_HOLD
        Three time slots per bit:
        1. TMS transmission
        2. TDI/TCLK transmission
        3. TDO reception
    end note
```

**Reset Requirements**:
- Device must be held in reset (SBWTCK low) for >100 µs before entry sequence
- Loss of synchronization requires complete reset and re-entry
- Cannot recover from mid-transaction errors without full reset

**Sources**: [software/glasgow/applet/interface/sbw_probe/__init__.py:115-209]()

### TCLK Synchronization

SBW provides special handling for the **TCLK** signal used by MSP430 for instruction execution timing:

```mermaid
graph LR
    subgraph "TCLK Control Signals"
        Level["tclk_level<br/>(new TCLK value)"]
        Latch["tclk_latch<br/>(load level)"]
        Toggle["tclk_toggle<br/>(invert TCLK)"]
        Current["tclk<br/>(current state)"]
    end
    
    subgraph "TDI Slot Timing"
        TDISetup["TDI-SETUP<br/>(quart_cyc)"]
        TDIHold["TDI-HOLD<br/>(quart_cyc)"]
    end
    
    Level --> Latch
    Latch --> Current
    Toggle --> Current
    
    Current --> TDISetup
    Current --> TDIHold
    
    TDISetup -.->|"Drive SBWTDIO"| TCLK["TCLK on SBWTDIO<br/>(instead of TDI)"]
    TDIHold -.->|"Drive SBWTDIO"| TCLK
```

**TCLK Operation Modes**:
- **Normal TDI**: SBWTDIO carries TDI data bit
- **TCLK Latch**: Load `tclk_level` into `tclk`, drive on SBWTDIO at quarter-cycle points
- **TCLK Toggle**: Invert `tclk`, drive on SBWTDIO at quarter-cycle points

This allows precise control of MSP430 instruction execution during debugging, synchronized with JTAG operations.

**Sources**: [software/glasgow/applet/interface/sbw_probe/__init__.py:152-177]()

### Integration with JTAG Infrastructure

The SBW probe reuses Glasgow's JTAG infrastructure by acting as a **transport layer adapter**:

```mermaid
graph TB
    subgraph "Application Layer"
        JTAGApp["JTAG Applications<br/>(SVF playback, debugging)"]
    end
    
    subgraph "JTAG Protocol Layer"
        BaseIface["BaseJTAGProbeInterface<br/>(TAP state machine)"]
        Driver["JTAGProbeDriver<br/>(command encoding)"]
    end
    
    subgraph "Transport Layer"
        StdJTAG["Standard JTAG<br/>(4-wire)"]
        SBWCtrl["SpyBiWireProbeController<br/>(2-wire)"]
    end
    
    subgraph "Physical Layer"
        GPIO["GPIO Pins<br/>(TMS/TDI/TDO/TCK)"]
        SBW["SBW Pins<br/>(SBWTCK/SBWTDIO)"]
    end
    
    JTAGApp --> BaseIface
    BaseIface --> Driver
    
    Driver --> StdJTAG
    Driver --> SBWCtrl
    
    StdJTAG --> GPIO
    SBWCtrl --> SBW
    
    style SBWCtrl fill:#f9f9f9
    style StdJTAG fill:#f9f9f9
```

**Reused Components**:
- `BaseJTAGProbeInterface`: High-level JTAG operations (state transitions, DR/IR access)
- `JTAGProbeDriver`: Command stream encoding (ShiftTDI/ShiftTDO/ShiftTMS)
- `Controller.i_words_signature()`: Standard command/response word format

**SBW-Specific Extensions**:
- Auxiliary signals for TCLK control (`BIT_AUX_TCLK_*`)
- Modified `SpyBiWireProbeComponent` replacing standard `JTAGProbeComponent`
- Same software API, different gateware backend

**Sources**: [software/glasgow/applet/interface/sbw_probe/__init__.py:244-321](), [software/glasgow/applet/interface/jtag_probe/__init__.py:102-306]()

### SBW Applet Configuration

The `SpyBiWireProbeApplet` extends `JTAGProbeApplet` with MSP430-specific configuration:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--pin-sbwtck` | Required | SBWTCK clock pin |
| `--pin-sbwtdio` | Required | SBWTDIO data pin |
| `--pin-tclk` | Optional | Direct TCLK output (if available) |
| `--frequency` | 100 kHz | SBW clock frequency |

The applet provides the same high-level API as standard JTAG probe but uses the 2-wire transport layer. Applications using `BaseJTAGProbeInterface` work transparently with SBW.

**Sources**: [software/glasgow/applet/interface/sbw_probe/__init__.py:244-321]()

---

## Summary

Both specialized protocols demonstrate Glasgow's layered architecture:

- **PS/2**: Complete physical-to-application implementation with deterministic packet handling
- **SBW**: Transport layer adaptation that maintains JTAG semantics over 2-wire interface

These protocols showcase Glasgow's flexibility in implementing specialized interfaces while maintaining clean abstraction boundaries and code reuse through base classes (`PS2HostApplet`, `BaseJTAGProbeInterface`) and modular gateware components.

---

# Page: Logic Analyzer Applet

# Logic Analyzer Applet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/control/tps6598x/__init__.py](software/glasgow/applet/control/tps6598x/__init__.py)
- [software/glasgow/applet/interface/analyzer/__init__.py](software/glasgow/applet/interface/analyzer/__init__.py)
- [software/glasgow/applet/interface/i2c_target/__init__.py](software/glasgow/applet/interface/i2c_target/__init__.py)
- [software/glasgow/applet/memory/_24x/__init__.py](software/glasgow/applet/memory/_24x/__init__.py)
- [software/glasgow/applet/program/stusb4500_nvm/__init__.py](software/glasgow/applet/program/stusb4500_nvm/__init__.py)
- [software/glasgow/applet/sensor/bmx280/__init__.py](software/glasgow/applet/sensor/bmx280/__init__.py)
- [software/glasgow/applet/sensor/ina260/__init__.py](software/glasgow/applet/sensor/ina260/__init__.py)
- [software/glasgow/applet/sensor/scd30/__init__.py](software/glasgow/applet/sensor/scd30/__init__.py)
- [software/glasgow/applet/sensor/sen5x/__init__.py](software/glasgow/applet/sensor/sen5x/__init__.py)
- [software/glasgow/gateware/analyzer.py](software/glasgow/gateware/analyzer.py)
- [software/glasgow/gateware/fx2_crossbar.py](software/glasgow/gateware/fx2_crossbar.py)

</details>



The logic analyzer applet captures digital waveforms from up to 16 GPIO pins and exports them to Value Change Dump (VCD) format. Unlike traditional logic analyzers that sample continuously at a fixed rate, Glasgow's analyzer uses an event-based architecture that records only signal changes, enabling efficient capture of high-speed signals with precise timestamps.

## Overview

The analyzer applet integrates the `EventAnalyzer` gateware component (documented in [Event Analyzer and Trace Capture](#5.2)) with pin monitoring logic and VCD file generation. Key characteristics:

| Feature | Specification |
|---------|--------------|
| Input pins | 1-16 GPIO pins (configurable) |
| Trigger | Change-detection on any pin |
| Timestamp precision | 1 system clock cycle (~10 ns @ 100 MHz) |
| Output format | VCD (Value Change Dump) |
| Minimum revision | revC0 (requires iCE40HX FPGA) |

The applet is implemented in [software/glasgow/applet/interface/analyzer/__init__.py]() and leverages the `EventAnalyzer` gateware from [software/glasgow/gateware/analyzer.py]().

Sources: [software/glasgow/applet/interface/analyzer/__init__.py:48-54](), [software/glasgow/applet/interface/analyzer/__init__.py:12-36]()

## System Architecture

### Component Stack

**Component Hierarchy:**
```mermaid
graph TD
    subgraph "Python Layer"
        AnalyzerApplet["AnalyzerApplet<br/>GlasgowApplet"]
        AnalyzerInterface["AnalyzerInterface<br/>Trace Processing"]
        VCDWriter["VCDWriter<br/>vcd module"]
    end
    
    subgraph "Gateware Layer"
        AnalyzerSubtarget["AnalyzerSubtarget<br/>Elaboratable"]
        EventAnalyzer["EventAnalyzer<br/>gateware.analyzer"]
        EventSource["EventSource<br/>'pin' event"]
    end
    
    subgraph "Hardware Layer"
        IOBuffer["io.Buffer<br/>Pin Capture"]
        FFSynchronizer["FFSynchronizer<br/>CDC"]
        InFIFO["in_fifo<br/>USB Transfer"]
    end
    
    subgraph "Decoder"
        TraceDecoder["TraceDecoder<br/>Binary Parser"]
    end
    
    AnalyzerApplet -->|instantiates| AnalyzerInterface
    AnalyzerApplet -->|builds| AnalyzerSubtarget
    AnalyzerInterface -->|uses| TraceDecoder
    AnalyzerInterface -->|reads from| InFIFO
    AnalyzerApplet -->|writes to| VCDWriter
    
    AnalyzerSubtarget -->|contains| EventAnalyzer
    EventAnalyzer -->|manages| EventSource
    EventAnalyzer -->|outputs to| InFIFO
    
    AnalyzerSubtarget -->|reads| IOBuffer
    IOBuffer -->|synchronizes via| FFSynchronizer
    FFSynchronizer -->|feeds| EventSource
    
    TraceDecoder -->|decodes from| EventAnalyzer
```

The analyzer follows Glasgow's standard applet pattern with three layers:
1. **Python layer**: CLI integration, VCD generation, event timeline management
2. **Gateware layer**: Event capture, timestamp encoding, FIFO management
3. **Hardware layer**: Pin I/O buffers, clock domain crossing

Sources: [software/glasgow/applet/interface/analyzer/__init__.py:12-35](), [software/glasgow/applet/interface/analyzer/__init__.py:38-46](), [software/glasgow/applet/interface/analyzer/__init__.py:48-96]()

### Signal Capture Pipeline

**Pin Monitoring Logic (`AnalyzerSubtarget`):**
```mermaid
graph LR
    subgraph "Pin Input"
        Pads["ports.i<br/>Physical Pins"]
        IOBuf["io.Buffer<br/>Pin Buffer"]
    end
    
    subgraph "Synchronization"
        FFSync["FFSynchronizer<br/>CDC to sync domain"]
        pins_i["pins_i<br/>Synchronized Value"]
        pins_r["pins_r<br/>Previous Value"]
    end
    
    subgraph "Change Detection"
        Compare["pins_i != pins_r"]
        Trigger["event_source.trigger"]
        Data["event_source.data"]
    end
    
    subgraph "Event Recording"
        EventSrc["EventSource 'pin'<br/>change kind<br/>width=pin_count"]
        Analyzer["EventAnalyzer<br/>Timestamp & Encode"]
    end
    
    Pads --> IOBuf
    IOBuf --> FFSync
    FFSync --> pins_i
    pins_i --> Compare
    pins_r --> Compare
    Compare --> Trigger
    pins_i --> Data
    Trigger --> EventSrc
    Data --> EventSrc
    EventSrc --> Analyzer
```

The subtarget implements edge-detection logic:
1. Pins are read through `io.Buffer` for proper I/O timing
2. `FFSynchronizer` transfers pin values to system clock domain
3. Comparison with previous value (`pins_r`) detects changes
4. On change, `event_source.trigger` is asserted with current `pins_i` value
5. `EventAnalyzer` records the event with precise timestamp

Sources: [software/glasgow/applet/interface/analyzer/__init__.py:12-35](), [software/glasgow/gateware/analyzer.py:58-89]()

## Event Analyzer Gateware

### EventSource and EventAnalyzer

The `EventAnalyzer` gateware (from [software/glasgow/gateware/analyzer.py]()) provides the core event capture infrastructure used by the analyzer applet:

**Event Source Registration:**
```mermaid
graph TD
    subgraph "EventSource Configuration"
        ESConfig["EventSource Parameters"]
        Name["name='pin'"]
        Kind["kind='change'"]
        Width["width=pin_count"]
        Fields["fields=()"]
        Depth["depth=auto-calculated"]
    end
    
    subgraph "EventSource Signals"
        DataSig["data: Signal(width)<br/>Current pin values"]
        TriggerSig["trigger: Signal()<br/>Asserted on change"]
        DataFIFO["data_fifo<br/>SyncFIFOBuffered"]
    end
    
    subgraph "EventAnalyzer Integration"
        RegisterES["analyzer.add_event_source()"]
        EventFIFO["event_fifo<br/>Records which events fired"]
        DelayFIFO["delay_fifo<br/>Timestamps between events"]
        Serializer["Serialization FSM<br/>Encode to output_fifo"]
    end
    
    Name --> ESConfig
    Kind --> ESConfig
    Width --> ESConfig
    Fields --> ESConfig
    Depth --> ESConfig
    
    ESConfig --> RegisterES
    DataSig --> DataFIFO
    TriggerSig --> EventFIFO
    RegisterES --> EventFIFO
    EventFIFO --> Serializer
    DataFIFO --> Serializer
    DelayFIFO --> Serializer
```

For the analyzer applet, a single `EventSource` named `"pin"` is registered with:
- `kind="change"`: Records events when pin values change
- `width=len(ports.i)`: Data width matches number of monitored pins
- `fields=()`: No field decomposition, all pins recorded as single value

Sources: [software/glasgow/applet/interface/analyzer/__init__.py:18](), [software/glasgow/gateware/analyzer.py:58-89](), [software/glasgow/gateware/analyzer.py:139-145]()

### Efficient Timestamp Encoding

**Delay Timer and FIFO Architecture:**
```mermaid
graph LR
    subgraph "Timestamp Generation"
        DelayTimer["delay_timer<br/>Signal(delay_width)<br/>Free-running counter"]
        EventDetect["Event detected<br/>trigger OR throttle_edge"]
        TimerReset["Reset timer on event"]
    end
    
    subgraph "FIFO Storage"
        EventFIFO["event_fifo<br/>width=1+num_sources<br/>Records which events"]
        DelayFIFO["delay_fifo<br/>width=delay_width<br/>Time since last event"]
        DataFIFOs["data_fifo[N]<br/>Per-EventSource<br/>Event data values"]
    end
    
    subgraph "Write Coordination"
        WriteCondition["event_fifo.w_en =<br/>any_trigger | throttle_edge"]
        DelayWrite["delay_fifo.w_data =<br/>delay_timer value"]
        MaxDelay["Also write if<br/>delay_timer == max"]
    end
    
    DelayTimer --> DelayWrite
    EventDetect --> TimerReset
    EventDetect --> WriteCondition
    WriteCondition --> EventFIFO
    WriteCondition --> DelayFIFO
    MaxDelay --> DelayFIFO
```

The analyzer uses a delta-time encoding scheme:
- `delay_timer` increments every clock cycle when no events occur
- When an event occurs, the current `delay_timer` value is written to `delay_fifo`
- Timer is reset after each event write
- If timer reaches maximum (`delay_max`), a delay entry is force-written to prevent overflow
- This encoding stores only cycles between events, not absolute timestamps

Sources: [software/glasgow/gateware/analyzer.py:197-208](), [software/glasgow/gateware/analyzer.py:137]()

### Serialization Protocol

**Output Encoding FSM:**
```mermaid
stateDiagram-v2
    [*] --> WAIT_EVENT
    WAIT_EVENT --> REPORT_DELAY : delay_fifo.r_rdy OR event_fifo.r_rdy
    WAIT_EVENT --> REPORT_DELAY : done asserted
    
    REPORT_DELAY --> REPORT_DELAY_5 : delay >= 128^4
    REPORT_DELAY --> REPORT_DELAY_4 : delay >= 128^3
    REPORT_DELAY --> REPORT_DELAY_3 : delay >= 128^2
    REPORT_DELAY --> REPORT_DELAY_2 : delay >= 128^1
    REPORT_DELAY --> REPORT_DELAY_1 : delay < 128
    
    REPORT_DELAY_5 --> REPORT_DELAY_4
    REPORT_DELAY_4 --> REPORT_DELAY_3
    REPORT_DELAY_3 --> REPORT_DELAY_2
    REPORT_DELAY_2 --> REPORT_DELAY_1
    REPORT_DELAY_1 --> REPORT_OVERRUN : overrun detected
    REPORT_DELAY_1 --> REPORT_THROTTLE : throttle changed
    REPORT_DELAY_1 --> REPORT_EVENT : event pending
    REPORT_DELAY_1 --> REPORT_DONE : done asserted
    REPORT_DELAY_1 --> WAIT_EVENT : no more data
    
    REPORT_THROTTLE --> REPORT_EVENT : events remain
    REPORT_THROTTLE --> WAIT_EVENT : no events
    
    REPORT_EVENT --> REPORT_EVENT_DATA_4 : width > 24 bits
    REPORT_EVENT --> REPORT_EVENT_DATA_3 : width > 16 bits
    REPORT_EVENT --> REPORT_EVENT_DATA_2 : width > 8 bits
    REPORT_EVENT --> REPORT_EVENT_DATA_1 : width > 0 bits
    REPORT_EVENT --> WAIT_EVENT : width == 0
    
    REPORT_EVENT_DATA_4 --> REPORT_EVENT_DATA_3
    REPORT_EVENT_DATA_3 --> REPORT_EVENT_DATA_2
    REPORT_EVENT_DATA_2 --> REPORT_EVENT_DATA_1
    REPORT_EVENT_DATA_1 --> REPORT_EVENT : more events
    REPORT_EVENT_DATA_1 --> WAIT_EVENT : no more events
    
    REPORT_DONE --> DONE
    REPORT_OVERRUN --> OVERRUN
    DONE --> WAIT_EVENT : done deasserted
    OVERRUN --> OVERRUN : stuck in overrun
```

The serializer FSM reads from the three FIFO types and encodes them into a byte stream with the following protocol (defined in [software/glasgow/gateware/analyzer.py:10-19]()):

| Byte Format | Meaning | Encoding |
|-------------|---------|----------|
| `0b1xxxxxxx` | Delay septet (7 bits) | `REPORT_DELAY \| (delay & 0x7F)` |
| `0b01xxxxxx` | Event index (6 bits) | `REPORT_EVENT \| event_index` |
| `0b00000000` | Done marker | `REPORT_SPECIAL \| SPECIAL_DONE` |
| `0b00000001` | Overrun error | `REPORT_SPECIAL \| SPECIAL_OVERRUN` |
| `0b00000010` | Throttle on | `REPORT_SPECIAL \| SPECIAL_THROTTLE` |
| `0b00000011` | Throttle off | `REPORT_SPECIAL \| SPECIAL_DETHROTTLE` |

Delays are encoded as multi-byte sequences, with each byte containing 7 bits of delay value (MSB first).

Sources: [software/glasgow/gateware/analyzer.py:10-19](), [software/glasgow/gateware/analyzer.py:244-370]()

## Trace Decoding and Processing

### TraceDecoder State Machine

The `TraceDecoder` class (from [software/glasgow/gateware/analyzer.py:378-511]()) processes the encoded byte stream from the `EventAnalyzer`:

**Decoder State Transitions:**
```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> DELAY : is_delay
    IDLE --> EVENT : is_event
    
    DELAY --> DELAY : is_delay (accumulate)
    DELAY --> IDLE : is_event (flush timestamp)
    DELAY --> DONE : SPECIAL_DONE
    DELAY --> OVERRUN : SPECIAL_OVERRUN
    DELAY --> IDLE : SPECIAL_THROTTLE/DETHROTTLE (flush)
    
    EVENT --> EVENT : data bytes remain
    EVENT --> IDLE : all data bytes read
```

The decoder maintains:
- `_timestamp`: Current timeline position (absolute or relative)
- `_delay`: Accumulated delay value from DELAY bytes
- `_event_src`: Currently decoding event source
- `_event_data`: Accumulated event data bytes
- `_pending`: OrderedDict of events at current timestamp
- `_timeline`: List of (timestamp, events) tuples

**Timestamp Reconstruction:**
| Mode | Behavior | `_timestamp` Update |
|------|----------|---------------------|
| `absolute_timestamps=True` | Cumulative timeline | `_timestamp += _delay` |
| `absolute_timestamps=False` | Relative intervals | `_timestamp = _delay` |

Sources: [software/glasgow/gateware/analyzer.py:378-423](), [software/glasgow/gateware/analyzer.py:410-422]()

### AnalyzerInterface Read Path

**Data Flow Through Interface:**
```mermaid
graph LR
    subgraph "Hardware"
        EventAnalyzer["EventAnalyzer<br/>Gateware"]
        InFIFO["in_fifo<br/>USB Endpoint"]
    end
    
    subgraph "AnalyzerInterface"
        Lower["lower<br/>iface from demux"]
        Decoder["TraceDecoder<br/>Binary parser"]
        Read["async read()<br/>Returns timeline"]
    end
    
    subgraph "Output"
        Timeline["List of<br/>(timestamp, events)"]
        OverrunMarker["'overrun' marker"]
    end
    
    EventAnalyzer -->|writes bytes| InFIFO
    InFIFO -->|lower.read()| Lower
    Lower -->|raw bytes| Decoder
    Decoder -->|decoder.process()| Timeline
    Decoder -->|decoder.flush()| Timeline
    Read --> Timeline
    Timeline --> OverrunMarker
```

The `AnalyzerInterface.read()` method:
1. Calls `self.lower.read()` to fetch raw bytes from USB IN FIFO
2. Passes bytes to `self.decoder.process()` for decoding
3. Calls `self.decoder.flush()` to retrieve completed events
4. Returns list of `(timestamp, events)` tuples

Events are represented as:
- Regular events: `OrderedDict` mapping event names to values (e.g., `{"pin": 0x5A}`)
- Throttle events: `{"throttle": 1}` or `{"throttle": 0}`
- Overrun: Special string `"overrun"` instead of dict

Sources: [software/glasgow/applet/interface/analyzer/__init__.py:38-46](), [software/glasgow/gateware/analyzer.py:424-507]()

## VCD Output Generation

### VCD Writer Integration

The `interact()` method in `AnalyzerApplet` processes the decoded timeline and generates a VCD file:

**VCD Generation Pipeline:**
```mermaid
graph TD
    subgraph "Timeline Processing"
        ReadLoop["while not overrun:<br/>await iface.read()"]
        Timeline["(cycle, events)<br/>Iterator"]
        EventCheck["events == 'overrun'?"]
    end
    
    subgraph "VCD Writer Setup"
        VCDInit["VCDWriter(file)<br/>timescale='1 ns'"]
        RegisterVars["register_var()<br/>per pin"]
        Signals["List of signal vars"]
    end
    
    subgraph "Value Changes"
        CalcTime["timestamp = cycle * 1e9<br/>/ sample_freq"]
        ExtractPin["if 'pin' in events"]
        BitIterate["for bit, signal<br/>in enumerate(signals)"]
        WriteChange["vcd_writer.change()<br/>(signal, timestamp, value)"]
    end
    
    subgraph "Overrun Handling"
        SetX["vcd_writer.change()<br/>(signal, timestamp, 'x')"]
        Close["vcd_writer.close()"]
    end
    
    ReadLoop --> Timeline
    Timeline --> EventCheck
    EventCheck -->|No| CalcTime
    EventCheck -->|Yes| SetX
    CalcTime --> ExtractPin
    ExtractPin --> BitIterate
    BitIterate --> WriteChange
    WriteChange --> ReadLoop
    SetX --> Close
    
    VCDInit --> RegisterVars
    RegisterVars --> Signals
    Signals --> WriteChange
```

Key implementation details:
- Timescale: 1 nanosecond per VCD time unit
- Timestamp conversion: `cycle * 1_000_000_000 // self._sample_freq`
- Pin naming: Uses `--pin-names` argument if provided, otherwise `pin[N]`
- Overrun handling: All signals set to `'x'` (unknown) on FIFO overrun

Sources: [software/glasgow/applet/interface/analyzer/__init__.py:104-139](), [software/glasgow/applet/interface/analyzer/__init__.py:60-63]()

### Pin Configuration

**Build-Time Arguments:**
| Argument | Type | Description |
|----------|------|-------------|
| `-i` / `--pin-i` | Pin range | Input pins to monitor (1-16 pins) |
| `--pin-names` | String | Comma-separated pin names for VCD |

**Run-Time Arguments:**
| Argument | Type | Description |
|----------|------|-------------|
| `--pull-ups` | Boolean | Enable pull-ups on all monitored pins |
| `--pull-downs` | Boolean | Enable pull-downs on all monitored pins |
| `file` | File path | Output VCD file path |

Example usage:
```bash
# Monitor 8 pins with custom names
glasgow run analyzer -i 0:7 --pin-names "D0,D1,D2,D3,D4,D5,D6,D7" \
    --pull-ups trace.vcd

# Monitor 16 pins with default names
glasgow run analyzer -i 0:15 --pull-downs capture.vcd
```

Sources: [software/glasgow/applet/interface/analyzer/__init__.py:56-63](), [software/glasgow/applet/interface/analyzer/__init__.py:76-85](), [software/glasgow/applet/interface/analyzer/__init__.py:99-102]()

## Output Formats and Integration

### File Format Specifications

**SPI Analyzer CSV Format:**
- Single CS#: `<COPI>,<CIPO>` per line
- Multiple CS#: `<CS>,<COPI>,<CIPO>` per line
- Hexadecimal byte sequences (MSB to LSB)

**QSPI Analyzer Hex Format:**
- `<DATA>` per line
- Hexadecimal nibble sequences
- 4 bits per sample: HOLD#, WP#, CIPO, COPI (MSB to LSB)

### Integration with Memory Tools

Both analyzers integrate with the `memory-25x` tool for SPI Flash analysis:
- SPI analyzer output can be directly processed by `memory-25x`
- QSPI analyzer supports quad-IO flash commands
- Choose SPI analyzer for standard commands to reduce overflow likelihood

Sources: [software/glasgow/applet/interface/spi_analyzer/__init__.py:232-242](), [software/glasgow/applet/interface/qspi_analyzer/__init__.py:225-232](), [software/glasgow/applet/interface/spi_analyzer/__init__.py:272-284](), [software/glasgow/applet/interface/qspi_analyzer/__init__.py:262-271]()

---

# Page: Memory Device Applets

# Memory and Programming Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/display/hd44780/__init__.py](software/glasgow/applet/display/hd44780/__init__.py)
- [software/glasgow/applet/display/pdi/__init__.py](software/glasgow/applet/display/pdi/__init__.py)
- [software/glasgow/applet/interface/ps2_host/__init__.py](software/glasgow/applet/interface/ps2_host/__init__.py)
- [software/glasgow/applet/interface/qspi_controller/__init__.py](software/glasgow/applet/interface/qspi_controller/__init__.py)
- [software/glasgow/applet/interface/sbw_probe/__init__.py](software/glasgow/applet/interface/sbw_probe/__init__.py)
- [software/glasgow/applet/interface/spi_controller/__init__.py](software/glasgow/applet/interface/spi_controller/__init__.py)
- [software/glasgow/applet/memory/_25x/__init__.py](software/glasgow/applet/memory/_25x/__init__.py)
- [software/glasgow/applet/memory/floppy/__init__.py](software/glasgow/applet/memory/floppy/__init__.py)
- [software/glasgow/applet/memory/floppy/mfm.py](software/glasgow/applet/memory/floppy/mfm.py)
- [software/glasgow/applet/memory/onfi/__init__.py](software/glasgow/applet/memory/onfi/__init__.py)
- [software/glasgow/applet/program/avr/spi/__init__.py](software/glasgow/applet/program/avr/spi/__init__.py)
- [software/glasgow/applet/program/ice40_sram/__init__.py](software/glasgow/applet/program/ice40_sram/__init__.py)
- [software/glasgow/applet/program/nrf24lx1/__init__.py](software/glasgow/applet/program/nrf24lx1/__init__.py)
- [software/glasgow/applet/radio/nrf24l01/__init__.py](software/glasgow/applet/radio/nrf24l01/__init__.py)
- [software/glasgow/applet/sensor/hx711/__init__.py](software/glasgow/applet/sensor/hx711/__init__.py)
- [software/glasgow/applet/sensor/mouse_ps2/__init__.py](software/glasgow/applet/sensor/mouse_ps2/__init__.py)
- [software/glasgow/applet/video/hub75_output/__init__.py](software/glasgow/applet/video/hub75_output/__init__.py)
- [software/glasgow/applet/video/rgb_input/__init__.py](software/glasgow/applet/video/rgb_input/__init__.py)

</details>



This section covers Glasgow applets specifically designed for interfacing with memory devices and programming various types of hardware including microcontrollers, FPGAs, and memory chips. These applets provide direct read/write access to memory contents and support programming workflows for embedded systems development.

For protocol analysis and communication interfaces, see [Interface Applets](#5). For debugging capabilities and protocol implementations, see [Debug and Protocol Support](#7).

## Overview

Memory and programming applets fall into two primary categories:

- **Memory Device Applets**: Interface with various memory technologies including SPI Flash, NAND Flash, and magnetic storage
- **Programming Applets**: Program firmware into microcontrollers, FPGAs, and other programmable devices

These applets typically build upon lower-level interface applets like SPI and QSPI controllers to implement device-specific protocols and programming sequences.

## Memory Device Applets

### 25-Series SPI Flash Memory

The `Memory25xApplet` provides comprehensive support for 25-series SPI Flash memories, which are widely used in embedded systems for code storage and data persistence.

```mermaid
graph TD
    Memory25xApplet["Memory25xApplet"] --> QSPIControllerInterface["QSPIControllerInterface"]
    Memory25xApplet --> Memory25xInterface["Memory25xInterface"]
    Memory25xInterface --> Device["SPI Flash Device"]
    
    Memory25xApplet --> Operations["Operations"]
    Operations --> Identify["identify"]
    Operations --> Read["read/fast-read"]
    Operations --> Program["program/erase-program"]
    Operations --> Erase["erase-sector/erase-block/erase-chip"]
    Operations --> Protect["protect"]
    Operations --> Verify["verify"]
    
    Memory25xInterface --> Commands["SPI Commands"]
    Commands --> cmd03["0x03 (Read Data)"]
    Commands --> cmd0B["0x0B (Fast Read)"]
    Commands --> cmd9F["0x9F (Read JEDEC ID)"]
    Commands --> cmd02["0x02 (Page Program)"]
    Commands --> cmd20["0x20 (Sector Erase)"]
```

**Core Components:**
- `Memory25xApplet`: Main applet class extending `GlasgowAppletV2`
- `Memory25xInterface`: Protocol implementation for 25-series commands
- `Memory25xSFDPParser`: SFDP (Serial Flash Discoverable Parameters) parser for device identification

**Key Features:**
- JEDEC manufacturer/device ID detection
- SFDP parameter parsing for automatic device configuration
- Multiple read modes (standard, fast, dual, quad)
- Sector, block, and chip erase operations
- Page programming with automatic alignment
- Block protection management
- Data verification

Sources: [software/glasgow/applet/memory/_25x/__init__.py:1-512]()

### ONFI NAND Flash Memory

The `MemoryONFIApplet` implements support for ONFI-compliant NAND Flash memories, providing both compliant and gracefully degraded operation for non-compliant devices.

```mermaid
graph TD
    MemoryONFIApplet["MemoryONFIApplet"] --> ONFIInterface["ONFIInterface"]
    MemoryONFIApplet --> MemoryONFISubtarget["MemoryONFISubtarget"]
    MemoryONFISubtarget --> MemoryONFIBus["MemoryONFIBus"]
    
    ONFIInterface --> Commands["NAND Commands"]
    Commands --> Reset["0xFF (Reset)"]
    Commands --> ReadID["0x90 (Read ID)"]
    Commands --> ReadStatus["0x70 (Read Status)"]
    Commands --> ReadPage["0x00/0x30 (Read Page)"]
    Commands --> ProgramPage["0x80/0x10 (Program Page)"]
    Commands --> EraseBlock["0x60/0xD0 (Erase Block)"]
    Commands --> ReadParam["0xEC (Read Parameter Page)"]
    
    MemoryONFIBus --> Signals["Physical Signals"]
    Signals --> IO["IO[7:0]"]
    Signals --> CLE["CLE"]
    Signals --> ALE["ALE"] 
    Signals --> RE["RE#"]
    Signals --> WE["WE#"]
    Signals --> CE["CE#[3:0]"]
    Signals --> RB["R/B#"]
```

**Memory Organization:**
- **Pages**: Smallest programmable unit (data + spare area)
- **Blocks**: Smallest erasable unit (multiple pages)
- **LUNs**: Logical units (physical dice)
- **Targets**: Multiple LUNs sharing electrical connections

**Protocol Implementation:**
- Asynchronous NAND interface timing
- Multi-chip support (up to 4 CE# signals)
- ONFI parameter page parsing
- Bad block management awareness

Sources: [software/glasgow/applet/memory/onfi/__init__.py:1-653]()

### Floppy Disk Interface

The `MemoryFloppyApplet` implements the IBM/Shugart floppy drive interface, supporting both 5.25" and 3.5" drives with MFM encoding.

```mermaid
graph TD
    MemoryFloppyApplet["MemoryFloppyApplet"] --> ShugartFloppyInterface["ShugartFloppyInterface"]
    MemoryFloppyApplet --> ShugartFloppySubtarget["ShugartFloppySubtarget"]
    ShugartFloppySubtarget --> ShugartFloppyBus["ShugartFloppyBus"]
    
    ShugartFloppyInterface --> Operations["Drive Operations"]
    Operations --> Start["start (motor on)"]
    Operations --> Stop["stop (motor off)"]
    Operations --> Seek["seek_track"]
    Operations --> Measure["measure_track"]
    Operations --> ReadRaw["read_track_raw"]
    
    ShugartFloppyBus --> Signals["Shugart Bus Signals"]
    Signals --> MOTEA["MOTEA (Motor Enable A)"]
    Signals --> DRVS["DRVSA/DRVSB (Drive Select)"]
    Signals --> DIR["DIR (Head Direction)"]
    Signals --> STEP["STEP (Head Step)"]
    Signals --> TRK00["TRK00 (Track 0)"]
    Signals --> RDATA["RDATA (Read Data)"]
    Signals --> WDATA["WDATA (Write Data)"]
    Signals --> INDEX["INDEX (Index Pulse)"]
    
    MemoryFloppyApplet --> MFMDecoding["MFM Decoding"]
    MFMDecoding --> SoftwareMFMDecoder["SoftwareMFMDecoder"]
    MFMDecoding --> PLLLock["PLL Lock & Clock Recovery"]
    MFMDecoding --> Demodulation["Bit Demodulation"]
```

**Key Features:**
- TTL-level Shugart bus interface
- Motor control and head positioning
- Track-to-track seek operations
- Raw flux transition capture
- MFM demodulation and sector extraction
- IBM System 34 track format support

**Tool Support:**
- `MemoryFloppyAppletTool`: Raw image processing and analysis
- Histogram analysis of transition periods
- Track indexing and sector extraction
- Linear disk image generation

Sources: [software/glasgow/applet/memory/floppy/__init__.py:1-1109](), [software/glasgow/applet/memory/floppy/mfm.py:1-137]()

## Programming Applets

### FPGA Programming

#### iCE40 SRAM Programming

The `ProgramICE40SRAMApplet` programs volatile bitstream memory in iCE40 FPGAs using the SPI slave configuration interface.

```mermaid
graph TD
    ProgramICE40SRAMApplet["ProgramICE40SRAMApplet"] --> SPIControllerApplet["SPIControllerApplet"]
    ProgramICE40SRAMApplet --> ProgramICE40SRAMInterface["ProgramICE40SRAMInterface"]
    ProgramICE40SRAMApplet --> ProgramICE40SRAMSubtarget["ProgramICE40SRAMSubtarget"]
    
    ProgramICE40SRAMInterface --> Sequence["Programming Sequence"]
    Sequence --> Reset1["Assert RESET (SSn low)"]
    Sequence --> Reset2["Pulse RESET"]
    Sequence --> Delay["Wait 1.2ms"]
    Sequence --> Bitstream["Write Bitstream"]
    Sequence --> Dummy["Send 128 dummy bits"]
    
    ProgramICE40SRAMSubtarget --> Controls["Control Signals"]
    Controls --> SCK["SCK (Serial Clock)"]
    Controls --> CS["CS# (Chip Select)"]
    Controls --> COPI["COPI (Serial Data)"]
    Controls --> RESET["RESET# (Configuration Reset)"]
    Controls --> DONE["DONE (Configuration Status)"]
```

**Programming Flow:**
1. Assert reset while holding SSn low
2. Wait for internal oscillator stability (1.2ms minimum)
3. Stream bitstream data
4. Provide dummy clocks for internal processing
5. Monitor DONE signal for completion

Sources: [software/glasgow/applet/program/ice40_sram/__init__.py:1-141]()

#### iCE40 Flash Programming

The `ProgramICE40FlashApplet` programs the 25-series Flash memories used for iCE40 FPGA configuration, extending the basic 25x memory functionality.

```mermaid
graph TD
    ProgramICE40FlashApplet["ProgramICE40FlashApplet"] --> Memory25xApplet["Memory25xApplet"]
    ProgramICE40FlashApplet --> ProgramICE40FlashComponent["ProgramICE40FlashComponent"]
    
    ProgramICE40FlashComponent --> FPGA_RESET["FPGA RESET#"]
    ProgramICE40FlashComponent --> FPGA_DONE["FPGA CDONE"]
    
    FlashProgramming["Flash Programming Flow"] --> Assert["Assert FPGA Reset"]
    FlashProgramming --> Program["Program Flash Memory"]
    FlashProgramming --> Release["Release FPGA Reset"]
    FlashProgramming --> Monitor["Monitor CDONE"]
```

**Enhanced Features:**
- FPGA reset assertion during programming
- CDONE monitoring for configuration verification
- Automatic configuration verification after programming

Sources: [software/glasgow/applet/program/ice40_flash/__init__.py:1-79]()

### Microcontroller Programming

#### MEC16xx Embedded Controller

The `ProgramMEC16xxApplet` provides comprehensive programming support for Microchip MEC16xx embedded controllers via JTAG.

```mermaid
graph TD
    ProgramMEC16xxApplet["ProgramMEC16xxApplet"] --> DebugARCApplet["DebugARCApplet"] 
    ProgramMEC16xxApplet --> MEC16xxInterface["MEC16xxInterface"]
    
    MEC16xxInterface --> Operations["Operations"]
    Operations --> FlashOps["Flash Operations"]
    Operations --> EEPROMOps["EEPROM Operations"]
    Operations --> SecurityOps["Security Operations"]
    
    FlashOps --> FlashRead["read_flash/read_flash_burst"]
    FlashOps --> FlashErase["erase_flash/erase_flash_range"]
    FlashOps --> FlashProgram["program_flash"]
    FlashOps --> FlashEnable["enable_flash_access"]
    
    EEPROMOps --> EEPROMRead["read_eeprom"]
    EEPROMOps --> EEPROMErase["erase_eeprom"]
    EEPROMOps --> EEPROMProgram["program_eeprom"]
    EEPROMOps --> EEPROMUnlock["unlock_eeprom"]
    
    SecurityOps --> EmergencyErase["emergency_mass_erase"]
    SecurityOps --> TestLock["test_lock_data_block/test_lock_boot_block"]
    SecurityOps --> ResetHalt["reset_quick_halt"]
```

**Memory Regions:**
- **Flash**: Up to 256KiB main program memory
- **EEPROM**: 2KiB embedded non-volatile storage
- **Info Page**: Device-specific configuration data

**Security Features:**
- Boot block and data block protection
- Emergency mass erase functionality
- EEPROM password protection
- Read protection mechanisms

**Programming Operations:**
- Burst and single-word read modes
- Page-based programming (2KiB pages)
- Selective erase operations
- Protection status verification

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:1-681]()

#### nRF24Lx1 RF Microcontroller

The `ProgramNRF24Lx1Applet` supports programming nRF24LE1 and nRF24LU1+ RF microcontrollers using their SPI-based programming interface.

```mermaid
graph TD
    ProgramNRF24Lx1Applet["ProgramNRF24Lx1Applet"] --> ProgramNRF24Lx1Interface["ProgramNRF24Lx1Interface"]
    ProgramNRF24Lx1Applet --> ProgramNRF24Lx1Subtarget["ProgramNRF24Lx1Subtarget"]
    
    ProgramNRF24Lx1Interface --> DeviceTypes["Device Types"]
    DeviceTypes --> LE1["nRF24LE1 (16K)"]
    DeviceTypes --> LU1p16k["nRF24LU1+ 16K"]
    DeviceTypes --> LU1p32k["nRF24LU1+ 32K"]
    
    ProgramNRF24Lx1Interface --> MemoryMap["Memory Mapping"]
    MemoryMap --> CodeArea["Code Area"]
    MemoryMap --> NVData["NV Data Area"]
    MemoryMap --> InfoPage["Info Page"]
    
    ProgramNRF24Lx1Interface --> Commands["SPI Commands"]
    Commands --> ReadStatus["0x05 (Read Status)"]
    Commands --> WriteEnable["0x06 (Write Enable)"]
    Commands --> Read["0x03 (Read)"]
    Commands --> Program["0x02 (Program)"]
    Commands --> ErasePage["0x52 (Erase Page)"]
    Commands --> EraseAll["0x62 (Erase All)"]
    Commands --> ReadUnprotected["0x89 (Read Unprotected Pages)"]
```

**Device Variants:**
- **nRF24LE1**: 16KiB code space
- **nRF24LU1+ 16K**: 15KiB code space + NV data
- **nRF24LU1+ 32K**: 31KiB code space + NV data

**Programming Features:**
- Intel HEX file format support
- Page-based erase operations
- Read protection mechanisms
- Info page backup and restore
- Debug interface enable/disable

Sources: [software/glasgow/applet/program/nrf24lx1/__init__.py:1-379]()

## Supporting Infrastructure

### QSPI Controller Interface

The `QSPIControllerInterface` provides the foundation for multi-mode SPI communication used by many memory applets.

```mermaid
graph TD
    QSPIControllerInterface["QSPIControllerInterface"] --> QSPIControllerComponent["QSPIControllerComponent"]
    QSPIControllerComponent --> QSPIController["qspi.Controller"]
    
    QSPIControllerInterface --> Modes["Transfer Modes"]
    Modes --> SPI["SPI (COPI/CIPO)"]
    Modes --> DualSPI["Dual-SPI (IO0/IO1)"]
    Modes --> QuadSPI["Quad-SPI (IO0/IO1/IO2/IO3)"]
    Modes --> QPI["QPI (All commands via IO)"]
    
    QSPIControllerInterface --> Operations["Operations"]
    Operations --> Select["select/deselect"]
    Operations --> Exchange["exchange"]
    Operations --> Write["write (1x/2x/4x)"]
    Operations --> Read["read (1x/2x/4x)"]
    Operations --> Dummy["dummy"]
    Operations --> Delay["delay_us/delay_ms"]
    Operations --> Sync["synchronize"]
```

**Protocol Support:**
- Clock divisor configuration
- Multi-chip select (up to 8 devices)
- Variable transfer widths (1x, 2x, 4x)
- Dummy cycle insertion
- Precise timing control

Sources: [software/glasgow/applet/interface/qspi_controller/__init__.py:1-300]()

### Memory Decode Tools

#### 25x Decode Tool

The `Memory25xAppletTool` provides analysis capabilities for captured SPI transactions with 25-series Flash memories.

```mermaid
graph TD
    Memory25xDecoder["Memory25xDecoder"] --> TraceTypes["Trace Types"]
    TraceTypes --> SPITrace["Memory25xSPITrace"]
    TraceTypes --> QSPITrace["Memory25xQSPITrace"]
    
    Memory25xDecoder --> MemoryImages["Memory Images"]
    MemoryImages --> DataImage["Data Memory Image"]
    MemoryImages --> SFDPImage["SFDP Memory Image"]
    MemoryImages --> UIDImage["UID Memory Image"]
    
    Memory25xDecoder --> Commands["Supported Commands"]
    Commands --> ReadCmds["0x03/0x0B (Read/Fast Read)"]
    Commands --> QuadCmds["0x3B/0x6B/0xBB/0xEB (Quad modes)"]
    Commands --> IDCmds["0x9F (JEDEC ID), 0x4B (UID)"]
    Commands --> SFDPCmd["0x5A (Read SFDP)"]
    Commands --> ModeCmds["0xB7/0xE9 (4-byte mode)"]
```

**Decode Capabilities:**
- SPI and QSPI transaction parsing
- Memory image reconstruction
- Address mode tracking (3-byte/4-byte)
- JEDEC ID extraction
- SFDP parameter extraction

Sources: [software/glasgow/applet/memory/_25x/decode.py:1-457]()

## Integration with Glasgow Framework

All memory and programming applets integrate with the Glasgow framework through consistent patterns:

```mermaid
graph TD
    GlasgowAppletV2["GlasgowAppletV2"] --> Memory25xApplet["Memory25xApplet"]
    GlasgowApplet["GlasgowApplet"] --> MemoryONFIApplet["MemoryONFIApplet"]
    GlasgowApplet --> MemoryFloppyApplet["MemoryFloppyApplet"]
    GlasgowApplet --> ProgramNRF24Lx1Applet["ProgramNRF24Lx1Applet"]
    
    SPIControllerApplet["SPIControllerApplet"] --> ProgramICE40SRAMApplet["ProgramICE40SRAMApplet"]
    Memory25xApplet --> ProgramICE40FlashApplet["ProgramICE40FlashApplet"]
    DebugARCApplet["DebugARCApplet"] --> ProgramMEC16xxApplet["ProgramMEC16xxApplet"]
    
    Framework["Framework Integration"] --> BuildArgs["add_build_arguments"]
    Framework --> RunArgs["add_run_arguments"]
    Framework --> InteractArgs["add_interact_arguments"]
    Framework --> Assembly["Hardware Assembly"]
    Framework --> Testing["Test Cases"]
```

**Common Patterns:**
- Hardware abstraction through `Assembly` classes
- Argument parsing for build/run/interact phases
- Interface classes for protocol implementation
- Subtarget classes for gateware implementation
- Tool classes for offline analysis

Sources: Multiple applet files following Glasgow framework conventions

---

# Page: Serial Flash and EEPROM

# Serial Flash and EEPROM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/control/tps6598x/__init__.py](software/glasgow/applet/control/tps6598x/__init__.py)
- [software/glasgow/applet/display/pdi/__init__.py](software/glasgow/applet/display/pdi/__init__.py)
- [software/glasgow/applet/interface/analyzer/__init__.py](software/glasgow/applet/interface/analyzer/__init__.py)
- [software/glasgow/applet/interface/i2c_target/__init__.py](software/glasgow/applet/interface/i2c_target/__init__.py)
- [software/glasgow/applet/interface/qspi_controller/__init__.py](software/glasgow/applet/interface/qspi_controller/__init__.py)
- [software/glasgow/applet/interface/spi_controller/__init__.py](software/glasgow/applet/interface/spi_controller/__init__.py)
- [software/glasgow/applet/memory/_24x/__init__.py](software/glasgow/applet/memory/_24x/__init__.py)
- [software/glasgow/applet/memory/_25x/__init__.py](software/glasgow/applet/memory/_25x/__init__.py)
- [software/glasgow/applet/program/avr/spi/__init__.py](software/glasgow/applet/program/avr/spi/__init__.py)
- [software/glasgow/applet/program/ice40_sram/__init__.py](software/glasgow/applet/program/ice40_sram/__init__.py)
- [software/glasgow/applet/program/nrf24lx1/__init__.py](software/glasgow/applet/program/nrf24lx1/__init__.py)
- [software/glasgow/applet/program/stusb4500_nvm/__init__.py](software/glasgow/applet/program/stusb4500_nvm/__init__.py)
- [software/glasgow/applet/radio/nrf24l01/__init__.py](software/glasgow/applet/radio/nrf24l01/__init__.py)
- [software/glasgow/applet/sensor/bmx280/__init__.py](software/glasgow/applet/sensor/bmx280/__init__.py)
- [software/glasgow/applet/sensor/ina260/__init__.py](software/glasgow/applet/sensor/ina260/__init__.py)
- [software/glasgow/applet/sensor/scd30/__init__.py](software/glasgow/applet/sensor/scd30/__init__.py)
- [software/glasgow/applet/sensor/sen5x/__init__.py](software/glasgow/applet/sensor/sen5x/__init__.py)

</details>



This document covers Glasgow's support for two common non-volatile memory types: 25-series SPI/QSPI Flash memories and 24-series I²C EEPROMs. These memories are ubiquitous in embedded systems for firmware storage, configuration data, and small data logging applications.

For other memory device types, see [Parallel Memory and Specialized Storage](#7.2). For FPGA programming, see [FPGA and CPLD Programming](#8.1).

## Overview

Glasgow provides two dedicated applets for serial memory devices:

| Memory Type | Applet | Interface | Typical Sizes | Common Uses |
|-------------|---------|-----------|---------------|-------------|
| 25-series SPI Flash | `memory-25x` | SPI/QSPI | 512KB - 128MB | Firmware storage, bootloaders |
| 24-series I²C EEPROM | `memory-24x` | I²C | 1KB - 256KB | Configuration data, small data logs |

Both applets support identification, reading, writing, and verification operations with device-specific optimizations for performance and reliability.

Sources: [software/glasgow/applet/memory/_25x/__init__.py:229-263](), [software/glasgow/applet/memory/_24x/__init__.py:117-155]()

## Architecture Overview

**Serial Flash and EEPROM System Architecture**

```mermaid
graph TB
    CLI["glasgow CLI"]
    
    subgraph "Applets"
        M25X["Memory25xApplet"]
        M24X["Memory24xApplet"]
    end
    
    subgraph "Protocol Interfaces"
        M25X_IF["Memory25xInterface"]
        M24X_IF["Memory24xInterface"]
        QSPI["QSPIControllerInterface"]
        I2C["I2CControllerInterface"]
    end
    
    subgraph "Gateware Components"
        QSPI_CTRL["QSPIControllerComponent"]
        I2C_CTRL["I2CControllerComponent"]
    end
    
    subgraph "Hardware"
        SPI_BUS["SPI/QSPI Bus<br/>CS#, SCK, IO[3:0]"]
        I2C_BUS["I²C Bus<br/>SCL, SDA"]
    end
    
    subgraph "Memory Devices"
        FLASH["25-series Flash<br/>Winbond, Macronix,<br/>Microchip, etc."]
        EEPROM["24-series EEPROM<br/>Microchip, Atmel,<br/>etc."]
    end
    
    CLI --> M25X
    CLI --> M24X
    
    M25X --> M25X_IF
    M24X --> M24X_IF
    
    M25X_IF --> QSPI
    M24X_IF --> I2C
    
    QSPI --> QSPI_CTRL
    I2C --> I2C_CTRL
    
    QSPI_CTRL --> SPI_BUS
    I2C_CTRL --> I2C_BUS
    
    SPI_BUS --> FLASH
    I2C_BUS --> EEPROM
```

Sources: [software/glasgow/applet/memory/_25x/__init__.py:229-278](), [software/glasgow/applet/memory/_24x/__init__.py:117-183](), [software/glasgow/applet/interface/qspi_controller/__init__.py:134-238](), [software/glasgow/applet/interface/i2c_controller/__init__.py]()

## 25-series SPI Flash Memories

The `Memory25xApplet` provides comprehensive support for 25-series SPI Flash memories, which are used in millions of embedded devices for firmware storage and configuration data.

### Device Support

The applet implements the de facto standard 25-series command set, supporting hundreds of compatible devices including:

- **Winbond**: W25Q32, W25Q64, W25Q128, W25Q256
- **Macronix**: MX25L3205D, MX25L6405D, MX25L12805D
- **Microchip**: 25LC320, 25LC640, SST25VF016B
- **ISSI**: IS25LP064, IS25WP128
- **GigaDevice**: GD25Q32, GD25Q64

The applet automatically detects device capabilities via JEDEC ID commands and SFDP (Serial Flash Discoverable Parameters) when available.

Sources: [software/glasgow/applet/memory/_25x/__init__.py:229-263]()

### Memory25xInterface Architecture

**Memory25xInterface Implementation**

```mermaid
graph TB
    M25X_IF["Memory25xInterface"]
    QSPI["QSPIControllerInterface"]
    
    subgraph "High-Level Operations"
        READ_IDENT["read_device_id()<br/>read_manufacturer_device_id()<br/>read_manufacturer_long_device_id()"]
        READ_OPS["read(address, length)<br/>fast_read(address, length)<br/>read_sfdp(address, length)"]
        WRITE_OPS["page_program(address, data)<br/>program(address, data, page_size)<br/>erase_program(address, data, ...)"]
        ERASE_OPS["sector_erase(address)<br/>block_erase(address)<br/>chip_erase()"]
        STATUS_OPS["read_status()<br/>write_status(status)<br/>write_enable()<br/>write_disable()"]
    end
    
    subgraph "Command Layer"
        CMD_EXEC["_command(cmd, arg, dummy, ret)"]
        READ_CMD["_read_command(address, length, ...)"]
        ADDR_FMT["_format_addr(addr)"]
        WIP_CHECK["write_in_progress()"]
    end
    
    subgraph "QSPI Transport"
        SELECT["qspi.select()"]
        WRITE["qspi.write(octets)"]
        READ["qspi.read(count)"]
        DUMMY["qspi.dummy(count)"]
    end
    
    M25X_IF --> READ_IDENT
    M25X_IF --> READ_OPS
    M25X_IF --> WRITE_OPS
    M25X_IF --> ERASE_OPS
    M25X_IF --> STATUS_OPS
    
    READ_IDENT --> CMD_EXEC
    READ_OPS --> READ_CMD
    WRITE_OPS --> CMD_EXEC
    WRITE_OPS --> WIP_CHECK
    ERASE_OPS --> CMD_EXEC
    ERASE_OPS --> WIP_CHECK
    STATUS_OPS --> CMD_EXEC
    
    READ_CMD --> CMD_EXEC
    CMD_EXEC --> ADDR_FMT
    
    CMD_EXEC --> SELECT
    SELECT --> WRITE
    SELECT --> READ
    SELECT --> DUMMY
    
    QSPI --> M25X_IF
```

Sources: [software/glasgow/applet/memory/_25x/__init__.py:39-218]()

### Command Set

The `Memory25xInterface` class implements the standard 25-series command set:

| Command | Code | Arguments | Returns | Method |
|---------|------|-----------|---------|--------|
| Read Data | `0x03` | 24-bit address | N bytes data | `read(address, length)` |
| Fast Read | `0x0B` | 24-bit address + 8 dummy bits | N bytes data | `fast_read(address, length)` |
| Read SFDP | `0x5A` | 24-bit address + 8 dummy bits | N bytes SFDP data | `read_sfdp(address, length)` |
| Release from Deep Power-Down | `0xAB` | 24 dummy bits | 1 byte device ID | `wakeup()` / `read_device_id()` |
| Manufacturer/Device ID (8-bit) | `0x90` | 24 dummy bits | 2 bytes (mfg, device) | `read_manufacturer_device_id()` |
| JEDEC ID | `0x9F` | None | 3 bytes (mfg, dev16) | `read_manufacturer_long_device_id()` |
| Write Enable | `0x06` | None | None | `write_enable()` |
| Write Disable | `0x04` | None | None | `write_disable()` |
| Read Status Register | `0x05` | None | 1 byte status | `read_status()` |
| Write Status Register | `0x01` | 1 byte status | None | `write_status(status)` |
| Page Program | `0x02` | 24-bit address + data | None | `page_program(address, data)` |
| Sector Erase (4KB) | `0x20` | 24-bit address | None | `sector_erase(address)` |
| Block Erase (32KB) | `0x52` | 24-bit address | None | `block_erase(address)` |
| Chip Erase | `0x60` | None | None | `chip_erase()` |
| Deep Power-Down | `0xB9` | None | None | `deep_sleep()` |

Sources: [software/glasgow/applet/memory/_25x/__init__.py:64-172]()

### Status Register

The status register (read via `0x05`, written via `0x01`) contains important device state:

| Bit | Symbol | Description |
|-----|--------|-------------|
| 0 | `WIP` | Write In Progress - set during write/erase operations |
| 1 | `WEL` | Write Enable Latch - must be set before write/erase |
| 2-5 | `BP[3:0]` | Block Protection bits - control write protection |
| 6 | `CP` | Complement Protect (device-specific) |
| 7 | `SRP` | Status Register Protect (device-specific) |

The `write_in_progress()` method polls the `WIP` bit to determine when operations complete. All write and erase operations automatically wait for completion before returning.

Sources: [software/glasgow/applet/memory/_25x/__init__.py:32-36](), [software/glasgow/applet/memory/_25x/__init__.py:136-150]()

### SFDP Support

The applet includes `Memory25xSFDPParser` for parsing Serial Flash Discoverable Parameters, enabling automatic device configuration:

```python
sfdp = await Memory25xSFDPParser(m25x_iface)
# Provides density, sector size, page size, erase commands, etc.
```

The SFDP data is read from a standardized address space starting at `0x000000` using command `0x5A` with one dummy byte.

Sources: [software/glasgow/applet/memory/_25x/__init__.py:220-227](), [software/glasgow/applet/memory/_25x/__init__.py:430-436]()

### Programming Operations

**High-Level Programming Methods**

```mermaid
graph TB
    subgraph "Programming API"
        PROG["program(address, data, page_size)"]
        ERASE_PROG["erase_program(address, data,<br/>sector_size, page_size)"]
    end
    
    subgraph "Program Implementation"
        PAGE_LOOP["For each page:"]
        WR_EN["write_enable()"]
        PAGE_PROG["page_program(address, chunk)"]
        WAIT["wait for WIP=0"]
    end
    
    subgraph "Erase-Program Implementation"
        SECTOR_LOOP["For each sector:"]
        READ_OLD["read(sector_start, sector_size)"]
        MERGE["Merge old data with new"]
        ERASE["write_enable()<br/>sector_erase(sector_start)<br/>wait for WIP=0"]
        PROG_SECTOR["program(sector_start,<br/>merged_data, page_size)"]
    end
    
    PROG --> PAGE_LOOP
    PAGE_LOOP --> WR_EN
    WR_EN --> PAGE_PROG
    PAGE_PROG --> WAIT
    
    ERASE_PROG --> SECTOR_LOOP
    SECTOR_LOOP --> READ_OLD
    READ_OLD --> MERGE
    MERGE --> ERASE
    ERASE --> PROG_SECTOR
    PROG_SECTOR --> SECTOR_LOOP
```

Sources: [software/glasgow/applet/memory/_25x/__init__.py:173-188](), [software/glasgow/applet/memory/_25x/__init__.py:190-217]()

The `program()` method handles page-aligned writes, automatically splitting data across page boundaries. The `erase_program()` method implements read-modify-write for partial sector updates, preserving unmodified data within each sector.

### CLI Operations

The applet provides these command-line operations:

- `identify` - Read JEDEC ID and SFDP parameters
- `read ADDRESS LENGTH` - Read memory to file or stdout
- `fast-read ADDRESS LENGTH` - High-speed read with dummy cycles
- `program-page ADDRESS --data DATA` - Program single page
- `program ADDRESS --page-size SIZE --data DATA` - Program multiple pages
- `erase-sector ADDRESS [ADDRESS ...]` - Erase 4KB sectors
- `erase-block ADDRESS [ADDRESS ...]` - Erase 32KB blocks  
- `erase-chip` - Erase entire chip
- `erase-program ADDRESS --sector-size SIZE --page-size SIZE --data DATA` - RMW programming
- `protect [BITS]` - Query or set block protection bits
- `verify ADDRESS --data DATA` - Verify programmed data

Sources: [software/glasgow/applet/memory/_25x/__init__.py:289-384](), [software/glasgow/applet/memory/_25x/__init__.py:395-507]()

## NAND Flash Memory Programming (ONFI)

The `MemoryONFIApplet` implements the Open NAND Flash Interface (ONFI) specification for programming parallel NAND Flash memories.

### ONFI Interface Architecture

```mermaid
graph TB
    subgraph "ONFI Memory System"
        ONFI_APP["MemoryONFIApplet"]
        ONFI_IFACE["ONFIInterface"]
        
        subgraph "ONFI Commands"
            READ_CMD["read(row, column, length)"]
            PROG_CMD["program(row, chunks)"]
            ERASE_CMD["erase(row)"]
            ID_CMD["read_jedec_id()<br/>read_parameter_page()"]
        end
        
        subgraph "Low-Level Protocol"
            DO_CMD["_do(command, address, wait)"]
            DO_READ["_do_read(command, address, wait, length)"]
            DO_WRITE["_do_write(command, address, wait, data)"]
        end
        
        subgraph "Hardware Control"
            BUS_CTRL["MemoryONFIBus"]
            SIGNALS["CE#, CLE, ALE, RE#, WE#, R/B#"]
            IO_BUS["8-bit I/O Bus"]
        end
        
        subgraph "Memory Organization"
            PAGES["Pages (2KB-8KB + spare)"]
            BLOCKS["Blocks (64-256 pages)"]
            LUNS["LUNs (Logical Units)"]
        end
    end
    
    ONFI_APP --> ONFI_IFACE
    ONFI_IFACE --> READ_CMD
    ONFI_IFACE --> PROG_CMD
    ONFI_IFACE --> ERASE_CMD
    ONFI_IFACE --> ID_CMD
    
    READ_CMD --> DO_READ
    PROG_CMD --> DO_WRITE
    ERASE_CMD --> DO_CMD
    
    DO_CMD --> BUS_CTRL
    DO_READ --> BUS_CTRL
    DO_WRITE --> BUS_CTRL
    
    BUS_CTRL --> SIGNALS
    BUS_CTRL --> IO_BUS
    
    IO_BUS --> PAGES
    PAGES --> BLOCKS
    BLOCKS --> LUNS
```

### ONFI Command Set

The implementation supports essential ONFI commands for device operation:

| Command | Code | Function | Method |
|---------|------|----------|---------|
| Reset | 0xFF | Reset device to known state | `reset()` |
| Read ID | 0x90 | Read manufacturer/device ID | `read_jedec_id()` |
| Read Parameter Page | 0xEC | Read ONFI parameter page | `read_parameter_page()` |
| Read | 0x00/0x30 | Read page data | `read(row, column, length)` |
| Program | 0x80/0x10 | Program page data | `program(row, chunks)` |
| Block Erase | 0x60/0xD0 | Erase block | `erase(row)` |
| Read Status | 0x70 | Read operation status | `read_status()` |

Sources: [software/glasgow/applet/memory/onfi/__init__.py:272-403](), [software/glasgow/applet/memory/onfi/__init__.py:405-435]()

## Floppy Disk Interface

The `MemoryFloppyApplet` implements the Shugart floppy disk interface for reading IBM PC-compatible floppy disks.

### Floppy Interface Protocol Stack

```mermaid
graph TB
    subgraph "Floppy Disk System"
        FLOPPY_APP["MemoryFloppyApplet"]
        FLOPPY_IFACE["ShugartFloppyInterface"]
        
        subgraph "High-Level Operations"
            START_STOP["start() / stop()"]
            SEEK["seek_track(track)"]
            MEASURE["measure_track()"]
            READ_RAW["read_track_raw(redundancy)"]
        end
        
        subgraph "Drive Control"
            TRACK_OPS["CMD_TRK0, CMD_TRK"]
            MOTOR_OPS["CMD_START, CMD_STOP"]
            READ_OPS["CMD_READ_RAW, CMD_MEAS"]
        end
        
        subgraph "Hardware Signals"
            SHUGART_BUS["ShugartFloppyBus"]
            DRIVE_SIGS["DRVS, MOTE (drive select)"]
            HEAD_SIGS["STEP, DIR, TRK00"]
            DATA_SIGS["RDATA, WDATA, WGATE"]
            STATUS_SIGS["INDEX, RDY, WPT"]
        end
        
        subgraph "MFM Data Processing"
            MFM_DECODER["SoftwareMFMDecoder"]
            EDGE_DETECT["edges(bytestream)"]
            BIT_DECODE["bits(bytestream)"]
            PLL_LOCK["lock(bitstream)"]
        end
    end
    
    FLOPPY_APP --> FLOPPY_IFACE
    FLOPPY_IFACE --> START_STOP
    FLOPPY_IFACE --> SEEK
    FLOPPY_IFACE --> MEASURE
    FLOPPY_IFACE --> READ_RAW
    
    START_STOP --> MOTOR_OPS
    SEEK --> TRACK_OPS
    READ_RAW --> READ_OPS
    
    TRACK_OPS --> SHUGART_BUS
    MOTOR_OPS --> SHUGART_BUS
    READ_OPS --> SHUGART_BUS
    
    SHUGART_BUS --> DRIVE_SIGS
    SHUGART_BUS --> HEAD_SIGS
    SHUGART_BUS --> DATA_SIGS
    SHUGART_BUS --> STATUS_SIGS
    
    DATA_SIGS --> MFM_DECODER
    MFM_DECODER --> EDGE_DETECT
    MFM_DECODER --> BIT_DECODE
    MFM_DECODER --> PLL_LOCK
```

### Floppy Disk Format Support

The applet handles IBM PC floppy disk formats with MFM encoding:

- **Track Structure**: Gap bytes (0x4E), sync bytes (0x00), data packets with CRC
- **Header Packets**: Track/sector identification with format `K.A1 K.A1 K.A1 FE cn hn sn sz ch cl`
- **Data Packets**: Sector data with format `K.A1 K.A1 K.A1 FB dd... ch cl`
- **MFM Decoding**: Software PLL for clock recovery and bit stream demodulation

Sources: [software/glasgow/applet/memory/floppy/__init__.py:612-637](), [software/glasgow/applet/memory/floppy/__init__.py:558-610](), [software/glasgow/applet/memory/floppy/mfm.py:7-82]()

## Embedded Controller Programming

### MEC16xx Microcontroller Programming

The `ProgramMEC16xxApplet` programs Microchip MEC16xx embedded controllers via JTAG interface.

```mermaid
graph TB
    subgraph "MEC16xx Programming System"
        MEC_APP["ProgramMEC16xxApplet"]
        MEC_IFACE["MEC16xxInterface"]
        ARC_DEBUG["DebugARCApplet"]
        
        subgraph "Flash Operations"
            FLASH_READ["read_flash(address, count)"]
            FLASH_PROG["program_flash(address, words)"]
            FLASH_ERASE["erase_flash(address)"]
            EMERGENCY["emergency_mass_erase()"]
        end
        
        subgraph "EEPROM Operations"
            EEPROM_READ["read_eeprom(address, count)"]
            EEPROM_PROG["program_eeprom(address, bytes)"]
            EEPROM_ERASE["erase_eeprom(address)"]
            EEPROM_UNLOCK["unlock_eeprom(password)"]
        end
        
        subgraph "Flash Controller Registers"
            FLASH_CMD["Flash_Command"]
            FLASH_ADDR["Flash_Address"]
            FLASH_DATA["Flash_Data"]
            FLASH_STATUS["Flash_Status"]
        end
        
        subgraph "JTAG Interface"
            TAP_IFACE["JTAG TAP Interface"]
            RESET_TEST["IR_RESET_TEST / DR_RESET_TEST"]
            CPU_HALT["CPU Halt Control"]
        end
    end
    
    MEC_APP --> MEC_IFACE
    MEC_IFACE --> ARC_DEBUG
    
    MEC_IFACE --> FLASH_READ
    MEC_IFACE --> FLASH_PROG
    MEC_IFACE --> FLASH_ERASE
    MEC_IFACE --> EMERGENCY
    
    MEC_IFACE --> EEPROM_READ
    MEC_IFACE --> EEPROM_PROG
    MEC_IFACE --> EEPROM_ERASE
    MEC_IFACE --> EEPROM_UNLOCK
    
    FLASH_READ --> FLASH_CMD
    FLASH_PROG --> FLASH_CMD
    FLASH_ERASE --> FLASH_CMD
    
    FLASH_CMD --> FLASH_ADDR
    FLASH_CMD --> FLASH_DATA
    FLASH_CMD --> FLASH_STATUS
    
    ARC_DEBUG --> TAP_IFACE
    EMERGENCY --> RESET_TEST
    TAP_IFACE --> CPU_HALT
```

### nRF24Lx1 RF Microcontroller Programming

The `ProgramNRF24Lx1Applet` programs Nordic nRF24LE1 and nRF24LU1+ RF microcontrollers via SPI interface.

Key features include:
- **Memory Layout Support**: Different memory maps for LE1, LU1p16k, and LU1p32k variants
- **Program/Erase Operations**: Page-based programming with automatic verification
- **Protection Control**: Read protection disable and debug enable functionality
- **Intel HEX Support**: Firmware loading from standard Intel HEX format files

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:30-402](), [software/glasgow/applet/program/nrf24lx1/__init__.py:176-181](), [software/glasgow/applet/program/nrf24lx1/__init__.py:78-174]()

## Memory Analysis and Decoding Tools

The memory applets include sophisticated tools for analyzing captured memory transactions and extracting data.

### 25x Flash Memory Decoder

The `Memory25xDecoder` class provides transaction analysis for SPI Flash communications:

```mermaid
graph TB
    subgraph "Memory25x Decoder System"
        DECODER["Memory25xDecoder"]
        
        subgraph "Input Traces"
            SPI_TRACE["Memory25xSPITrace<br/>COPI/CIPO data"]
            QSPI_TRACE["Memory25xQSPITrace<br/>4-bit I/O data"]
        end
        
        subgraph "Command Decoding"
            CMD_03["0x03: Read Data"]
            CMD_0B["0x0B: Fast Read"]
            CMD_9F["0x9F: Read JEDEC ID"]
            CMD_5A["0x5A: Read SFDP"]
            CMD_4B["0x4B: Read Unique ID"]
            ADDR_MODES["3-byte / 4-byte addressing"]
        end
        
        subgraph "Memory Images"
            DATA_IMG["MemoryImage (data)"]
            SFDP_IMG["MemoryImage (SFDP)"]
            UID_IMG["MemoryImage (Unique ID)"]
            MASK_FILES["Mask files for coverage"]
        end
        
        subgraph "Analysis Features"
            JEDEC_ID["JEDEC ID extraction"]
            SFDP_PARSE["SFDP parameter parsing"]
            UNKNOWN_CMDS["Unknown command tracking"]
        end
    end
    
    DECODER --> SPI_TRACE
    DECODER --> QSPI_TRACE
    
    SPI_TRACE --> CMD_03
    SPI_TRACE --> CMD_0B
    SPI_TRACE --> CMD_9F
    SPI_TRACE --> CMD_5A
    
    QSPI_TRACE --> CMD_03
    QSPI_TRACE --> CMD_0B
    
    CMD_03 --> DATA_IMG
    CMD_0B --> DATA_IMG
    CMD_5A --> SFDP_IMG
    CMD_4B --> UID_IMG
    
    CMD_9F --> JEDEC_ID
    SFDP_IMG --> SFDP_PARSE
    
    DECODER --> ADDR_MODES
    DECODER --> UNKNOWN_CMDS
    
    DATA_IMG --> MASK_FILES
    SFDP_IMG --> MASK_FILES
    UID_IMG --> MASK_FILES
```

### Memory Image Management

The `MemoryImage` class provides unified handling of extracted memory data:

- **Dynamic Sizing**: Automatic expansion for variable-size memories
- **Wrap-around Support**: Circular addressing for fixed-size regions
- **Coverage Tracking**: Mask files indicating which bytes were observed
- **Export Capabilities**: Binary data and mask file generation

Sources: [software/glasgow/applet/memory/_25x/decode.py:18-77](), [software/glasgow/applet/memory/_25x/decode.py:198-373](), [software/glasgow/applet/memory/_25x/decode.py:375-411]()

---

# Page: Parallel Memory and Specialized Storage

# Parallel Memory and Specialized Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/audio/yamaha_opx/__init__.py](software/glasgow/applet/audio/yamaha_opx/__init__.py)
- [software/glasgow/applet/audio/yamaha_opx/index.html](software/glasgow/applet/audio/yamaha_opx/index.html)
- [software/glasgow/applet/display/hd44780/__init__.py](software/glasgow/applet/display/hd44780/__init__.py)
- [software/glasgow/applet/interface/jtag_pinout/__init__.py](software/glasgow/applet/interface/jtag_pinout/__init__.py)
- [software/glasgow/applet/interface/ps2_host/__init__.py](software/glasgow/applet/interface/ps2_host/__init__.py)
- [software/glasgow/applet/interface/sbw_probe/__init__.py](software/glasgow/applet/interface/sbw_probe/__init__.py)
- [software/glasgow/applet/internal/benchmark/__init__.py](software/glasgow/applet/internal/benchmark/__init__.py)
- [software/glasgow/applet/internal/selftest/__init__.py](software/glasgow/applet/internal/selftest/__init__.py)
- [software/glasgow/applet/memory/floppy/__init__.py](software/glasgow/applet/memory/floppy/__init__.py)
- [software/glasgow/applet/memory/floppy/mfm.py](software/glasgow/applet/memory/floppy/mfm.py)
- [software/glasgow/applet/memory/onfi/__init__.py](software/glasgow/applet/memory/onfi/__init__.py)
- [software/glasgow/applet/memory/prom/__init__.py](software/glasgow/applet/memory/prom/__init__.py)
- [software/glasgow/applet/program/m16c/__init__.py](software/glasgow/applet/program/m16c/__init__.py)
- [software/glasgow/applet/sensor/hx711/__init__.py](software/glasgow/applet/sensor/hx711/__init__.py)
- [software/glasgow/applet/sensor/mouse_ps2/__init__.py](software/glasgow/applet/sensor/mouse_ps2/__init__.py)
- [software/glasgow/applet/video/hub75_output/__init__.py](software/glasgow/applet/video/hub75_output/__init__.py)
- [software/glasgow/applet/video/rgb_input/__init__.py](software/glasgow/applet/video/rgb_input/__init__.py)
- [software/glasgow/database/jedec.py](software/glasgow/database/jedec.py)
- [software/glasgow/protocol/bsdl.py](software/glasgow/protocol/bsdl.py)

</details>



This page documents the Glasgow applets for parallel memory devices and specialized storage systems. These applets provide interfaces for reading, writing, and analyzing memory devices that use parallel address/data buses (PROM, EPROM, EEPROM, Flash) or specialized analog interfaces (floppy disk drives).

For serial memory devices (SPI Flash, I²C EEPROM), see [Serial Flash and EEPROM](#7.1). For device programming via JTAG or proprietary protocols, see [Programming Applets](#8).

## Overview

The parallel memory and specialized storage applets handle three distinct categories of devices:

1. **Parallel ROM/PROM/EPROM/EEPROM/Flash** - Directly addressable memories with parallel address and data buses, typically in 27x/28x/29x series packages
2. **ONFI NAND Flash** - Page-oriented NAND Flash memories using the ONFI asynchronous parallel interface
3. **Floppy Disk Drives** - Magnetic storage devices using the Shugart interface with analog flux detection and MFM encoding

Each category requires fundamentally different gateware architectures due to their distinct electrical interfaces and timing requirements.

## Applet Architecture

```mermaid
graph TB
    subgraph "Python Application Layer"
        PROMIface["MemoryPROMInterface<br/>Data class, health checks"]
        ONFIIface["ONFIInterface<br/>Command abstraction"]
        FloppyIface["ShugartFloppyInterface<br/>Track operations"]
        MFMDecoder["SoftwareMFMDecoder<br/>PLL-based demodulation"]
    end
    
    subgraph "USB Communication"
        Pipes["USB Pipes<br/>IN/OUT FIFOs"]
        Registers["Control Registers<br/>bit_cyc, control signals"]
    end
    
    subgraph "FPGA Gateware - Memory Control FSMs"
        PROMSub["MemoryPROMSubtarget<br/>Command buffer, seek/read/write"]
        ONFISub["MemoryONFISubtarget<br/>Control/address/data cycles"]
        FloppySub["ShugartFloppySubtarget<br/>Motor, head, flux timing"]
    end
    
    subgraph "FPGA Gateware - Bus Drivers"
        PROMBus["MemoryPROMBus<br/>Address shift register<br/>Data tristate buffers"]
        ONFIBus["MemoryONFIBus<br/>CE/CLE/ALE/RE/WE<br/>Bidirectional I/O"]
        FloppyBus["ShugartFloppyBus<br/>TTL-level signals<br/>Edge detection"]
    end
    
    subgraph "Physical Hardware"
        PROM["27x/28x/29x Memory<br/>Parallel address/data"]
        NAND["NAND Flash Die<br/>ONFI interface"]
        Floppy["3.5/5.25 Drive<br/>Shugart connector"]
    end
    
    PROMIface --> Pipes
    ONFIIface --> Pipes
    FloppyIface --> Pipes
    FloppyIface --> MFMDecoder
    
    Pipes --> PROMSub
    Pipes --> ONFISub
    Pipes --> FloppySub
    
    Registers --> PROMSub
    Registers --> FloppySub
    
    PROMSub --> PROMBus
    ONFISub --> ONFIBus
    FloppySub --> FloppyBus
    
    PROMBus --> PROM
    ONFIBus --> NAND
    FloppyBus --> Floppy
```

**Purpose**: Shows the three-layer architecture (Python interface, gateware control, bus drivers) common to all parallel memory applets, with distinct implementations for each storage type.

**Sources**: 
- [software/glasgow/applet/memory/prom/__init__.py:1-100]()
- [software/glasgow/applet/memory/onfi/__init__.py:1-150]()
- [software/glasgow/applet/memory/floppy/__init__.py:1-400]()

## Parallel PROM/EPROM Applet

The PROM applet (`MemoryPROMApplet`) supports reading and writing parallel memories with 27x/28x/29x series compatibility. It handles memories from 1 Kbit to several megabits with flexible addressing schemes.

### Address Space Management

```mermaid
graph LR
    subgraph "Address Word Splitting"
        FullAddr["Full Address<br/>args.a_bits total"]
        LowBits["Low Bits<br/>len(args.a)"]
        HighBits["High Bits<br/>a_bits - len(args.a)"]
    end
    
    subgraph "Direct Output"
        DirectPins["GPIO Pins<br/>ports.a[0:N]"]
    end
    
    subgraph "Shift Register Chain"
        ShiftClock["a_clk pin<br/>SIPO clock"]
        ShiftData["a_si pin<br/>Serial input"]
        ShiftLatch["a_lat pin<br/>Optional latch"]
        SR1["74HC164 #1"]
        SR2["74HC164 #2"]
        SRN["74HC164 #N"]
    end
    
    FullAddr --> LowBits
    FullAddr --> HighBits
    
    LowBits --> DirectPins
    
    HighBits --> ShiftClock
    HighBits --> ShiftData
    
    ShiftClock --> SR1
    ShiftData --> SR1
    SR1 --> SR2
    SR2 --> SRN
    ShiftLatch --> SRN
    
    DirectPins --> Memory["Memory IC<br/>Address pins A0-AN"]
    SRN --> Memory
```

**Purpose**: Illustrates the hybrid addressing scheme where low address bits drive GPIO pins directly while high address bits are shifted through serial-to-parallel converters, enabling support for large address spaces with limited GPIO.

The address splitting logic is implemented in [software/glasgow/applet/memory/prom/__init__.py:58-128](). The `MemoryPROMBus` class manages both direct GPIO output and shift register timing:

- **Direct addressing**: Low bits output directly to `ports.a` 
- **Indirect addressing**: High bits shifted out via `ports.a_clk` and `ports.a_si` at configurable `sh_freq` (default 12 MHz)
- **Shift timing**: FSM states `READY`, `SHIFT`, `LATCH-1`, `LATCH-2` control the shift register cycle
- **Ready signal**: `bus.rdy` indicates address is stable and memory can be accessed

**Sources**:
- [software/glasgow/applet/memory/prom/__init__.py:20-133]()
- [software/glasgow/applet/memory/prom/__init__.py:481-540]()

### Command Processing and Buffering

```mermaid
stateDiagram-v2
    [*] --> COMMAND
    
    COMMAND --> QUEUE_RECV: QUEUE
    COMMAND --> SEEK_RECV: SEEK
    COMMAND --> SEEK_WAIT: INCR
    COMMAND --> READ_PULSE: READ
    COMMAND --> WRITE_RECV: WRITE
    COMMAND --> POLL_PULSE: POLL
    
    QUEUE_RECV --> QUEUE_RECV: Buffer commands
    QUEUE_RECV --> COMMAND: RUN escape
    
    SEEK_RECV --> SEEK_RECV: Read address bytes
    SEEK_RECV --> SEEK_WAIT: Complete
    SEEK_WAIT --> COMMAND: bus.rdy
    
    READ_PULSE --> READ_CYCLE: Setup OE
    READ_CYCLE --> READ_SEND: Timer complete
    READ_SEND --> READ_SEND: Send bytes
    READ_SEND --> COMMAND: Complete
    
    WRITE_RECV --> WRITE_RECV: Read data bytes
    WRITE_RECV --> WRITE_CYCLE: Setup WE
    WRITE_CYCLE --> WRITE_HOLD: Timer complete
    WRITE_HOLD --> COMMAND: Hold time elapsed
    
    POLL_PULSE --> POLL_CYCLE: Setup OE
    POLL_CYCLE --> POLL_CYCLE: q != dq_latch
    POLL_CYCLE --> COMMAND: q == dq_latch
```

**Purpose**: Shows the FSM in `MemoryPROMSubtarget` that processes commands from the host. The QUEUE mechanism enables deterministic page writes by buffering all write commands before execution.

The command protocol is defined by the `_Command` enum in [software/glasgow/applet/memory/prom/__init__.py:135-143]():

- **QUEUE/RUN**: Buffer writes to achieve deterministic timing for page programming
- **SEEK**: Set address to arbitrary location (sends `a_bytes` over FIFO)
- **INCR**: Increment address (for burst operations)
- **READ**: Read data at current address (waits `read_cycle_cyc` + FFSynchronizer latency)
- **WRITE**: Write data at current address (asserts WE for `write_cycle_cyc`, holds for `write_hold_cyc`)
- **POLL**: Monitor DQ lines until they match last written value (EEPROM ready detection)

The buffering system uses a 1024-byte `SyncFIFOBuffered` at [software/glasgow/applet/memory/prom/__init__.py:165](). The `cmd_fifo` selector in [software/glasgow/applet/memory/prom/__init__.py:175]() switches between `out_fifo` (direct from host) and `buf_fifo` (buffered commands) based on `buf_fifo.r_rdy`.

**Sources**:
- [software/glasgow/applet/memory/prom/__init__.py:135-311]()
- [software/glasgow/applet/memory/prom/__init__.py:421-455]()

### Health Check System

The PROM applet includes a unique health assessment system for floating-gate memories (EPROM/EEPROM/Flash) that can detect charge decay and predict data retention issues.

```mermaid
graph TB
    subgraph "Health Check Process"
        Read1["read() at Vio"]
        ReadShuf["read_shuffled()<br/>Random access pattern"]
        Compare["difference() comparison"]
        Analyze["Analyze bit flips<br/>Address patterns"]
    end
    
    subgraph "Voltage Sweep"
        V1["Read at nominal Vio"]
        V2["Read at Vio - delta"]
        V3["Read at Vio - 2*delta"]
        VN["Read at threshold"]
    end
    
    subgraph "Decay Detection"
        StuckBits["Stuck bits<br/>Always wrong"]
        MarginBits["Marginal bits<br/>Voltage-dependent"]
        Distribution["Error distribution<br/>vs address"]
    end
    
    Read1 --> ReadShuf
    ReadShuf --> Compare
    Compare --> Analyze
    
    V1 --> V2
    V2 --> V3
    V3 --> VN
    
    Analyze --> StuckBits
    Analyze --> MarginBits
    Analyze --> Distribution
    
    MarginBits --> Report["Health report:<br/>margin estimate,<br/>suggested Vio"]
```

**Purpose**: Illustrates the multi-stage health check process that detects bit errors at various voltage margins to estimate remaining data retention.

The health check is implemented in the `_interact_health` method starting at [software/glasgow/applet/memory/prom/__init__.py:756](). Key operations:

1. **Initial read**: Read entire memory at nominal voltage to establish golden data
2. **Shuffled read**: Re-read with randomized access pattern to detect refresh-dependent failures
3. **Voltage sweep**: Read at progressively lower voltages from `range[1]` to `range[0]` 
4. **Error analysis**: 
   - Compute differences with `Data.difference()` method
   - Track which bits fail at which voltages
   - Distinguish stuck bits (always wrong) from marginal bits (voltage-dependent)
5. **Reporting**: Generate health metrics including estimated read margin and suggested operating voltage

The shuffled read at [software/glasgow/applet/memory/prom/__init__.py:397-419]() uses `random.shuffle()` to access addresses in random order, detecting cells that require specific access patterns to read correctly (a sign of degradation).

**Sources**:
- [software/glasgow/applet/memory/prom/__init__.py:314-419]()
- [software/glasgow/applet/memory/prom/__init__.py:756-858]()

## ONFI NAND Flash Applet

The ONFI applet (`MemoryONFIApplet`) implements the Open NAND Flash Interface specification for reading and writing page-oriented NAND Flash memories. It supports the asynchronous interface defined in ONFI 1.0 with graceful degradation for non-compliant devices.

### Memory Organization Model

ONFI NAND Flash has a hierarchical organization optimized for parallel programming and block erasure:

**Page** → **Block** → **LUN** → **Target** → **Package**

- **Page**: Minimum program unit (e.g., 4096 data + 224 spare bytes)
- **Block**: Minimum erase unit (typically 64-256 pages)
- **LUN** (Logical Unit): Physical die with independent command decoder
- **Target**: One or more LUNs sharing electrical connections (CE# selects target)
- **Package**: One or more targets in same encapsulation

Addressing uses row (page/block/LUN index) and column (byte within page) coordinates. The address space is linear with no gaps between pages. See detailed explanation in [software/glasgow/applet/memory/onfi/__init__.py:1-76]().

### Bus Protocol and Command Flow

```mermaid
sequenceDiagram
    participant Host as "Python<br/>ONFIInterface"
    participant USB as "USB FIFOs"
    participant Gateware as "MemoryONFISubtarget"
    participant Bus as "MemoryONFIBus"
    participant NAND as "NAND Flash Die"
    
    Note over Host,NAND: Command Phase
    Host->>USB: CMD_CONTROL(CE|CLE)
    Host->>USB: CMD_WRITE[command_byte]
    USB->>Gateware: Command byte arrives
    Gateware->>Bus: ce=1, cle=1, doe=1
    Gateware->>Bus: we=1 (pulse)
    Bus->>NAND: Command latched on WE↑
    
    Note over Host,NAND: Address Phase
    Host->>USB: CMD_CONTROL(CE|ALE)
    Host->>USB: CMD_WRITE[addr_bytes]
    Gateware->>Bus: ce=1, ale=1, doe=1
    Gateware->>Bus: we=1 (multiple pulses)
    Bus->>NAND: Address bytes latched
    
    Note over Host,NAND: Data Read Phase
    Host->>USB: CMD_CONTROL(CE)
    Host->>USB: CMD_READ[length]
    Host->>USB: CMD_WAIT
    Gateware->>Bus: ce=1, re=1 (pulse)
    Bus->>NAND: RE↓ triggers output
    Gateware->>Bus: Sample di on RE↑
    Gateware->>USB: Data to IN FIFO
    USB->>Host: Data received
    
    Note over Host,NAND: R/B Wait
    Gateware->>Bus: Monitor rdy signal
    Bus->>NAND: R/B# pin via FFSynchronizer
    Gateware->>Gateware: Wait for rdy=1
```

**Purpose**: Shows the command/address/data cycle structure of the ONFI protocol with explicit control of CE#, CLE, ALE, RE#, WE# signals. The R/B# (Ready/Busy) pin provides completion status for long operations.

The protocol is implemented in `MemoryONFISubtarget` FSM at [software/glasgow/applet/memory/onfi/__init__.py:149-261](). Key states:

- **RECV-COMMAND**: Decode command type from host
- **RECV-CONTROL**: Set CE, CLE, ALE based on control byte
- **RECV-DATA/SEND-DATA**: Transfer data with WE/RE strobes
- **ONFI-SETUP**: Insert `wait_cyc` timing delays (currently 3 cycles)
- **ONFI-WRITE-HOLD/ONFI-READ-HOLD**: Pulse width control
- **WAIT-LOOP**: Poll `bus.rdy` signal until operation completes

The command constants are defined at [software/glasgow/applet/memory/onfi/__init__.py:91-99]():
- `CMD_SELECT`: Choose CE# line (0-3)
- `CMD_CONTROL`: Set `BIT_CE`, `BIT_CLE`, `BIT_ALE`
- `CMD_WRITE/READ`: Transfer data bytes
- `CMD_WAIT`: Wait for R/B# ready

**Sources**:
- [software/glasgow/applet/memory/onfi/__init__.py:91-261]()
- [software/glasgow/applet/memory/onfi/__init__.py:298-401]()

### Page Read and Program Operations

The `ONFIInterface` class wraps low-level bus operations into page-oriented commands:

```python
# Read page: Command 0x00, 5-byte address, Command 0x30, wait, data transfer
async def read(self, row, column, length):
    await self._do(command=0x00, address=[col_lo, col_hi, row_lo, row_mid, row_hi])
    return await self._do_read(command=0x30, wait=True, length=length)

# Program page: Command 0x80, 5-byte address, data chunks, Command 0x10, wait, status check
async def program(self, row, chunks):
    await self._do_write(command=0x80, address=[0, 0, row_lo, row_mid, row_hi])
    for (column, data) in chunks:
        await self._do_write(command=0x85, address=[col_lo, col_hi], data=data)
    await self._do(command=0x10, wait=True)
    return (await self.read_status() & BIT_STATUS_FAIL) == 0
```

The implementation is at [software/glasgow/applet/memory/onfi/__init__.py:361-401](). Multiple chunks in a single program operation enable random cache programming within a page.

**Sources**:
- [software/glasgow/applet/memory/onfi/__init__.py:271-401]()

## Floppy Disk Drive Applet

The floppy applet (`MemoryFloppyApplet`) interfaces with 3.5" and 5.25" floppy disk drives using the Shugart bus (34-pin IDC interface). It captures raw flux transitions and decodes MFM-encoded data.

### Physical Layer: Shugart Bus

The Shugart bus is a TTL-level parallel interface with active-low signals. Key characteristics from [software/glasgow/applet/memory/floppy/__init__.py:17-104]():

- **Inverted logic**: Active = 0V, Inactive = 5V (inherent to TTL open-collector design)
- **Drive select**: DRVSA/DRVSB pins, typically jumpered to DRVSB
- **Motor control**: MOTEA/MOTEB pins (250ms spin-up time required)
- **Head positioning**: DIR (direction), STEP (pulse), TRK00 (at track 0)
- **Data transfer**: RDATA (flux changes from drive), WDATA (flux changes to drive), WGATE (write enable)
- **Status**: INDEX (once per revolution), RDY (drive ready), WPT (write protect)

```mermaid
graph LR
    subgraph "Control Signals (Host → Drive)"
        DRVS["DRVSA/DRVSB<br/>Drive select"]
        MOTE["MOTEA/MOTEB<br/>Motor enable"]
        DIR["DIR<br/>Head direction"]
        STEP["STEP<br/>Head step pulse"]
        SIDE["SIDE1<br/>Head select"]
        WDATA["WDATA<br/>Write flux"]
        WGATE["WGATE<br/>Write enable"]
    end
    
    subgraph "Status Signals (Drive → Host)"
        INDEX["INDEX<br/>Once per rotation"]
        TRK00["TRK00<br/>Head at track 0"]
        WPT["WPT<br/>Write protected"]
        RDATA["RDATA<br/>Read flux"]
        RDY["RDY<br/>Drive ready"]
    end
    
    subgraph "Drive Mechanics"
        Motor["Spindle Motor<br/>300 RPM"]
        Head["R/W Head<br/>Track 0-79"]
        Sensor["Index Sensor<br/>Hall effect"]
    end
    
    DRVS --> Drive[3.5" or 5.25" Drive]
    MOTE --> Motor
    DIR --> Head
    STEP --> Head
    SIDE --> Head
    
    Drive --> INDEX
    Sensor --> INDEX
    Drive --> TRK00
    Drive --> RDATA
    Head --> RDATA
    Drive --> RDY
    Drive --> WPT
```

**Purpose**: Shows the bidirectional control/status signals of the Shugart bus and their connection to drive mechanics. All signals use TTL levels with active-low polarity.

The bus driver `ShugartFloppyBus` at [software/glasgow/applet/memory/floppy/__init__.py:311-374]() handles:

- **Polarity inversion**: All `io.Buffer` instances use `~ports.signal` to invert active-low TTL
- **Edge detection**: `index_e` and `rdata_e` detect falling edges via registered comparison
- **Clock domain crossing**: `FFSynchronizer` for asynchronous inputs (INDEX, TRK00, WPT, RDATA, DSKCHG)

**Sources**:
- [software/glasgow/applet/memory/floppy/__init__.py:17-104]()
- [software/glasgow/applet/memory/floppy/__init__.py:311-374]()

### Flux Reading and Timing

The `ShugartFloppySubtarget` FSM manages motor control, head positioning, and raw flux capture:

```mermaid
stateDiagram-v2
    [*] --> RECV_COMMAND
    
    RECV_COMMAND --> PARSE_COMMAND: out_fifo.r_rdy
    
    PARSE_COMMAND --> RECV_COMMAND: CMD_START/STOP/SYNC
    PARSE_COMMAND --> TRACK_STEP: CMD_TRK0/TRK
    PARSE_COMMAND --> MEASURE: CMD_MEAS
    PARSE_COMMAND --> READ_RAW_SYNC: CMD_READ_RAW
    
    TRACK_STEP --> TRACK_HOLD: step pulse
    TRACK_HOLD --> TRACK_STEP: step period
    TRACK_STEP --> RECV_COMMAND: at target
    
    MEASURE --> MEASURE: count cycles
    MEASURE --> MEASURE_SEND: index_e
    MEASURE_SEND --> RECV_COMMAND: sent 3 bytes
    
    READ_RAW_SYNC --> READ_RAW_SEND_DATA: index_e
    READ_RAW_SEND_DATA --> READ_RAW_SEND_TRAILER: rotations complete
    READ_RAW_SEND_DATA --> READ_RAW_SEND_DATA: rdata_e or timeout
    READ_RAW_SEND_TRAILER --> RECV_COMMAND: trailer sent
```

**Purpose**: Shows the command processing FSM with track positioning, speed measurement, and raw flux capture states.

The flux capture mechanism at [software/glasgow/applet/memory/floppy/__init__.py:523-550]() encodes pulse timing as byte streams:

- **Pulse event**: `rdata_e` triggers transmission of `rdata_cyc` (time since last pulse)
- **Timeout**: If 254 cycles elapse without pulse, send `0xfd` and continue counting
- **Encoding**: Each byte represents cycles between pulses (0-253 = pulse spacing, 254 = continue, 255 = trailer)
- **Overflow detection**: If `in_fifo` is not ready, set `rdata_ovf` and abort

Example: A sequence of pulses at T=0, T=50, T=310 encodes as `[50, 254, 6, ...]` (254 means "add 254 more" for the 310-cycle gap).

**Sources**:
- [software/glasgow/applet/memory/floppy/__init__.py:377-552]()

### MFM Decoding Pipeline

MFM (Modified Frequency Modulation) is a 1b→2b line code used on IBM PC floppies. The decoding process involves PLL-based clock recovery and bitstream synchronization.

```mermaid
graph TB
    subgraph "Raw Capture"
        Flux["Raw flux bytestream<br/>rdata_cyc values"]
    end
    
    subgraph "Edge Stream"
        Edges["edges() generator<br/>Accumulate edge lengths"]
        Bits["bits() generator<br/>1 = edge, 0 = no edge"]
    end
    
    subgraph "Clock Recovery"
        PLL["lock() with NCO<br/>nco_period, nco_phase<br/>pll_error, pll_feedbk"]
        Chips["Chip stream<br/>1-bit samples"]
    end
    
    subgraph "Demodulation"
        Sync["Comma detection<br/>K.A1: 0100 0100 1000 1001"]
        Decode["MFM decode<br/>01→1, 10→0, 00→0"]
        Bytes["Byte stream<br/>(synced, data)"]
    end
    
    Flux --> Edges
    Edges --> Bits
    Bits --> PLL
    PLL --> Chips
    Chips --> Sync
    Sync --> Decode
    Decode --> Bytes
```

**Purpose**: Shows the multi-stage pipeline from raw flux timing to decoded bytes, including the PLL clock recovery essential for reading variable-speed media.

The `SoftwareMFMDecoder` class in [software/glasgow/applet/memory/floppy/mfm.py]() implements:

1. **edges()**: Convert byte encoding to edge lengths ([mfm.py:16-23]())
2. **bits()**: Convert edge encoding to binary bitstream ([mfm.py:25-32]())
3. **lock()**: NCO-based PLL with proportional feedback ([mfm.py:41-81]())
   - `nco_period`: Bit cell period (auto-adjusted)
   - `nco_phase`: Current phase within bit cell
   - `pll_error`: Phase error at edge detection
   - `pll_feedbk`: Proportional correction term
4. **demodulate()**: Synchronize on K.A1 comma and decode MFM ([mfm.py:83-119]())

MFM encoding rules from [software/glasgow/applet/memory/floppy/__init__.py:145-174]():
- Data bit 1 → chip pattern `01`
- Data bit 0 after 1 → chip pattern `00`
- Data bit 0 after 0 → chip pattern `10`
- K.A1 comma: `01 00 01 00 10 00 10 01` (violation after bit 4)

The comma detection is critical because normal MFM-encoded data will never produce the K.A1 pattern, even 180° out of phase. The demodulator uses a 64-chip sliding window to search for the sync pattern.

**Sources**:
- [software/glasgow/applet/memory/floppy/__init__.py:118-296]()
- [software/glasgow/applet/memory/floppy/mfm.py:1-119]()

## Command Protocol Summary

Each applet defines its own command protocol optimized for the storage device characteristics:

| Applet | Commands | Key Features |
|--------|----------|--------------|
| **PROM** | QUEUE, RUN, SEEK, INCR, READ, WRITE, POLL | Buffered writes for page programming, address increment for bursts, ready polling |
| **ONFI** | SELECT, CONTROL, WRITE, READ, WAIT | Explicit CE/CLE/ALE control, R/B# status polling, multi-chunk page programming |
| **Floppy** | START, STOP, TRK0, TRK, MEAS, READ_RAW | Motor control, head positioning with timing constraints, raw flux capture |

Each command set reflects the physical constraints:
- PROM requires deterministic write timing (buffering)
- ONFI requires precise control signal sequencing
- Floppy requires mechanical settling times (250ms motor, 15ms head)

**Sources**:
- [software/glasgow/applet/memory/prom/__init__.py:135-143]()
- [software/glasgow/applet/memory/onfi/__init__.py:91-99]()
- [software/glasgow/applet/memory/floppy/__init__.py:377-384]()

---

# Page: Programming Applets

# Programming Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/display/pdi/__init__.py](software/glasgow/applet/display/pdi/__init__.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/interface/qspi_controller/__init__.py](software/glasgow/applet/interface/qspi_controller/__init__.py)
- [software/glasgow/applet/interface/spi_controller/__init__.py](software/glasgow/applet/interface/spi_controller/__init__.py)
- [software/glasgow/applet/memory/_25x/__init__.py](software/glasgow/applet/memory/_25x/__init__.py)
- [software/glasgow/applet/program/avr/spi/__init__.py](software/glasgow/applet/program/avr/spi/__init__.py)
- [software/glasgow/applet/program/ice40_sram/__init__.py](software/glasgow/applet/program/ice40_sram/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/nrf24lx1/__init__.py](software/glasgow/applet/program/nrf24lx1/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)
- [software/glasgow/applet/radio/nrf24l01/__init__.py](software/glasgow/applet/radio/nrf24l01/__init__.py)

</details>



This document describes the architecture and implementation of programming applets within the Glasgow Interface Explorer. Programming applets enable reading, erasing, and programming non-volatile memory in FPGAs, CPLDs, and microcontrollers via various interfaces.

For general applet system documentation, see [Plugin and Applet System](#4.2). For debug interfaces, see [Debug Applets](#9). For memory device applets (Flash, EEPROM), see [Memory Device Applets](#7).

## Overview and Architecture

Programming applets implement device-specific protocols for programming integrated circuits. They typically compose lower-level interface applets (JTAG, SPI) with device-specific programming algorithms and safety features.

### System Architecture

```mermaid
graph TB
    subgraph "User Layer"
        CLI["CLI Commands<br/>read, program, erase, verify"]
    end
    
    subgraph "Programming Applet Layer"
        ProgramMEC["ProgramMEC16xxApplet"]
        ProgramICE40["ProgramICE40SRAMApplet"]
        ProgramAVR["ProgramAVRSPIApplet"]
        ProgramNRF["ProgramNRF24Lx1Applet"]
        ProgramXPLA["ProgramXPLA3Applet"]
    end
    
    subgraph "Interface Layer"
        MEC16xxIface["MEC16xxInterface"]
        ICE40Iface["ICE40SRAMInterface"]
        AVRIface["ProgramAVRSPIInterface"]
        NRFIface["ProgramNRF24Lx1Interface"]
        XPLAIface["XPLA3Interface"]
    end
    
    subgraph "Protocol Layer"
        DebugARC["ARCDebugInterface"]
        SPICtrl["SPIControllerInterface"]
        JTAGProbe["JTAGProbeInterface"]
    end
    
    subgraph "Underlying Applets"
        DebugARCApplet["DebugARCApplet<br/>JTAG-based"]
        SPIApplet["SPIControllerApplet"]
        JTAGApplet["JTAGProbeApplet"]
    end
    
    CLI --> ProgramMEC
    CLI --> ProgramICE40
    CLI --> ProgramAVR
    CLI --> ProgramNRF
    CLI --> ProgramXPLA
    
    ProgramMEC --> MEC16xxIface
    ProgramICE40 --> ICE40Iface
    ProgramAVR --> AVRIface
    ProgramNRF --> NRFIface
    ProgramXPLA --> XPLAIface
    
    MEC16xxIface --> DebugARC
    ICE40Iface --> SPICtrl
    AVRIface --> SPICtrl
    NRFIface --> SPICtrl
    XPLAIface --> JTAGProbe
    
    DebugARC --> DebugARCApplet
    SPICtrl --> SPIApplet
    JTAGProbe --> JTAGApplet
```

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:1-172](), [software/glasgow/applet/program/ice40_sram/__init__.py:1-139](), [software/glasgow/applet/program/avr/spi/__init__.py:1-275](), [software/glasgow/applet/program/nrf24lx1/__init__.py:1-237](), [software/glasgow/applet/program/xpla3/__init__.py:1-287]()

### Common Applet Lifecycle

Programming applets follow the standard Glasgow applet lifecycle with specialized operations:

| Phase | Common Operations |
|-------|------------------|
| `build()` | Configure interface applets (SPI, JTAG), allocate pins |
| `setup()` | Initialize communication (clock frequency, voltage levels) |
| `run()` | Execute programming operation (identify, read, erase, program, verify) |

Sources: [software/glasgow/applet/program/ice40_sram/__init__.py:100-133](), [software/glasgow/applet/program/avr/spi/__init__.py:224-270]()

## Interface-Based Design Pattern

Programming applets follow a consistent two-layer architecture: a device-specific interface class implementing protocol details, and an applet class providing CLI integration.

### Interface Layer Structure

```mermaid
graph TB
    subgraph "Interface Classes"
        BaseIface["Device Interface<br/>device-specific protocol"]
        Operations["Core Operations<br/>- identify<br/>- read<br/>- program<br/>- erase<br/>- verify"]
    end
    
    subgraph "Lower Level"
        Transport["Transport Interface<br/>SPIControllerInterface<br/>JTAGProbeInterface<br/>ARCDebugInterface"]
    end
    
    subgraph "Safety Features"
        Protection["Protection Checks<br/>- read protection<br/>- write protection<br/>- voltage monitoring"]
    end
    
    BaseIface --> Operations
    BaseIface --> Transport
    BaseIface --> Protection
```

**Key Interface Classes:**

| Interface | Device Type | Transport | Key Features |
|-----------|-------------|-----------|--------------|
| `MEC16xxInterface` | Microchip MEC16xx EC | ARC debug via JTAG | Flash/EEPROM access, protection |
| `ICE40SRAMInterface` | Lattice iCE40 FPGA | SPI | Bitstream loading, CDONE monitoring |
| `ProgramAVRSPIInterface` | Atmel AVR MCU | SPI | ISP protocol, fuse programming |
| `ProgramNRF24Lx1Interface` | Nordic nRF24 MCU | SPI | Page programming, read protection |
| `XPLA3Interface` | Xilinx XPLA3 CPLD | JTAG | MISR-based verification |

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:30-403](), [software/glasgow/applet/program/ice40_sram/__init__.py:22-91](), [software/glasgow/applet/program/avr/spi/__init__.py:35-201](), [software/glasgow/applet/program/nrf24lx1/__init__.py:78-176](), [software/glasgow/applet/program/xpla3/__init__.py:137-260]()

## FPGA and CPLD Programming

### iCE40 FPGA Programming (SPI-Based)

The `ProgramICE40SRAMApplet` programs Lattice iCE40 FPGAs via SPI into volatile SRAM configuration memory.

```mermaid
graph LR
    subgraph "ICE40SRAMInterface"
        Init["Initialization<br/>assert CS#<br/>pulse RESET#"]
        Program["Programming<br/>write bitstream<br/>send dummy bits"]
        Verify["Verification<br/>check CDONE pin"]
    end
    
    subgraph "SPIControllerInterface"
        Select["select()"]
        Write["write()"]
        Dummy["dummy()"]
    end
    
    subgraph "GPIOInterface"
        Reset["RESET# control"]
        Done["CDONE monitoring"]
    end
    
    Init --> Select
    Init --> Reset
    Program --> Write
    Program --> Dummy
    Verify --> Done
```

**Programming Sequence:**
1. Assert CS# and pulse RESET# while holding CS# low
2. Wait 1.2 ms (configuration delay)
3. Write bitstream via SPI
4. Send ≥128 dummy bits
5. Poll CDONE pin (optional, up to 100 ms)

Sources: [software/glasgow/applet/program/ice40_sram/__init__.py:47-91]()

**Key Methods:**

- `load(bitstream)` - Load bitstream into SRAM configuration memory
- `clock` property - Access to SCK clock divisor for frequency control

Sources: [software/glasgow/applet/program/ice40_sram/__init__.py:47-91]()

### XPLA3 CPLD Programming (JTAG-Based)

The `ProgramXPLA3Applet` programs Xilinx XPLA3 CPLDs via JTAG using a MISR (Multiple Input Signature Register) interface.

```mermaid
graph TB
    subgraph "XPLA3Interface"
        Identify["identify()<br/>read IDCODE<br/>determine device"]
        Enable["isp_enable()<br/>enter ISP mode"]
        Read["read()<br/>MISR verification"]
        Program["program()<br/>MISR writes"]
        Erase["erase()<br/>bulk erase"]
    end
    
    subgraph "Bitstream Processing"
        JESD3["JESD3Parser<br/>parse JED file"]
        Bitstream["XPLA3Bitstream<br/>row/plane/col<br/>representation"]
        Fuses["jed_bits()<br/>fuse mapping"]
    end
    
    subgraph "JTAGProbeInterface"
        IR["write_ir()<br/>ISP commands"]
        DR["exchange_dr()<br/>MISR data"]
        RTI["run_test_idle()<br/>timing delays"]
    end
    
    Identify --> IR
    Enable --> IR
    Read --> DR
    Read --> RTI
    Program --> DR
    Program --> RTI
    Erase --> IR
    Erase --> RTI
    
    JESD3 --> Bitstream
    Bitstream --> Fuses
    Fuses --> Program
    Read --> Bitstream
```

**MISR Protocol:**
- MISR encodes row, plane, and data
- Each DR transaction transfers one row
- Gray code encoding on row bits: `row ^ (row >> 1)`
- Bitstream organized as 2 planes × multiple rows × configurable columns

Sources: [software/glasgow/applet/program/xpla3/__init__.py:137-260](), [software/glasgow/applet/program/xpla3/__init__.py:17-77]()

**JTAG Instruction Register Commands:**

| IR Value | Command | Purpose | Timing |
|----------|---------|---------|--------|
| `ISP_ENABLE` | Enable ISP | Enter programming mode | 1 TCK |
| `ISP_EOTF` | Enable on-the-fly | Runtime reconfiguration | 1 TCK |
| `ISP_INIT` | Initialize | Reset state machine | 200 µs |
| `ISP_VERIFY` | Read verify | Read from non-volatile | 100 µs/row |
| `ISP_READ` | Read SRAM | Read from SRAM | 100 µs/row |
| `ISP_PROGRAM` | Program | Write to non-volatile | 10 ms/row |
| `ISP_WRITE` | Write SRAM | Write to SRAM | 100 µs/row |
| `ISP_ERASE` | Bulk erase | Erase device | 100 ms |
| `ISP_DISABLE` | Disable ISP | Exit programming mode | 100 µs |

Sources: [software/glasgow/applet/program/xpla3/__init__.py:176-260]()

## Microcontroller Programming

### AVR Programming (SPI-Based ISP)

The `ProgramAVRSPIApplet` implements the AVR In-System Programming (ISP) protocol over SPI.

```mermaid
graph TB
    subgraph "ProgramAVRSPIInterface"
        Enable["programming_enable()<br/>assert RESET#<br/>synchronization"]
        Signature["read_signature()<br/>device identification"]
        Flash["Flash Operations<br/>read/program/verify"]
        EEPROM["EEPROM Operations<br/>page-based access"]
        Fuses["Fuse/Lock Bits<br/>configuration"]
    end
    
    subgraph "Command Structure"
        Cmd["4-byte SPI command<br/>[cmd|addr_h|addr_l|data]"]
        Sync["Synchronization<br/>echo byte check"]
    end
    
    subgraph "Page Buffer"
        Load["load_program_memory_page()<br/>fill page buffer"]
        Write["write_program_memory_page()<br/>commit to flash"]
    end
    
    Enable --> Cmd
    Enable --> Sync
    Signature --> Cmd
    Flash --> Load
    Flash --> Write
    EEPROM --> Load
    EEPROM --> Write
    Fuses --> Cmd
```

**Programming Enable Sequence:**
1. Assert RESET# to enter programming mode
2. Send sync command: `[0xAC, 0x53, 0x00, 0x00]`
3. Verify echo byte is `0x53`
4. Device ready for programming commands

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:55-71]()

**Command Format:**
- All commands are 4 bytes
- Bit patterns encode operation type
- Address may span bytes 2-3 (word addressing for flash)
- Extended address byte for >128 KB devices

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:44-200]()

**Flash Programming:**
- Page-based architecture (page size device-specific)
- Load page buffer with `load_program_memory_page()`
- Commit entire page with `write_program_memory_page()`
- Poll busy flag or use erase time for completion
- Extended address byte for large memories (>128 KB)

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:136-170]()

### nRF24Lx1 Programming (SPI-Based)

The `ProgramNRF24Lx1Applet` programs Nordic nRF24LE1/LU1+ RF microcontrollers via SPI.

```mermaid
graph TB
    subgraph "ProgramNRF24Lx1Interface"
        Reset["reset_program()<br/>PROG=1, pulse RESET"]
        Commands["SPI Commands<br/>0x05: RDSR<br/>0x06: WREN<br/>0x03: READ<br/>0x02: PROGRAM<br/>0x52: ERASE_PAGE<br/>0x62: ERASE_ALL"]
        FSR["FSR Register<br/>WEN, RDYN, INFEN bits"]
    end
    
    subgraph "Memory Map"
        Code["Code Memory<br/>16K or 32K"]
        NVData["NV Data<br/>1 KB"]
        Info["Info Page<br/>512 B"]
    end
    
    subgraph "Protection"
        Unprotect["read_unprotected_pages()<br/>0x89 command"]
        DisableRead["disable_read()<br/>0x85 command"]
        EnableDebug["enable_debug()<br/>0x86 command"]
    end
    
    Reset --> Commands
    Commands --> FSR
    Commands --> Code
    Commands --> NVData
    Commands --> Info
    FSR --> Unprotect
    Unprotect --> DisableRead
    Unprotect --> EnableDebug
```

**Memory Maps:**

| Device | Code Size | NV Data Offset | Info Page Offset |
|--------|-----------|----------------|------------------|
| nRF24LE1 | 16 KB | 0xFC00 | 0x10000 |
| nRF24LU1+ (16K) | 15 KB | 0x7C00 | 0x10000 |
| nRF24LU1+ (32K) | 31 KB | 0x7C00 | 0x10000 |

Sources: [software/glasgow/applet/program/nrf24lx1/__init__.py:27-43]()

**FSR (Flash Status Register) Bits:**

| Bit | Name | Description |
|-----|------|-------------|
| 7 | ENDEBUG | Enable debug mode |
| 6 | STP | Stop program execution |
| 5 | WEN | Write enable latch |
| 4 | RDYN | Ready (inverted) |
| 3 | INFEN | Info page enable |
| 2 | RDISMB | Read disable (MainBlock) |

Sources: [software/glasgow/applet/program/nrf24lx1/__init__.py:46-51]()

**Programming Flow:**
1. Enter programming mode: `reset_program()`
2. Check presence: `check_presence()` (verify WEN bit sets)
3. Enable writes: `write_enable()`
4. Program data: `program(address, data)`
5. Wait for completion: poll `read_status()` until RDYN clear
6. Exit: `reset_application()`

Sources: [software/glasgow/applet/program/nrf24lx1/__init__.py:95-175]()

### MEC16xx Programming (JTAG-Based ARC Debug)

The `ProgramMEC16xxApplet` programs Microchip MEC16xx embedded controllers via ARC debug interface over JTAG.

```mermaid
graph TB
    subgraph "MEC16xxInterface"
        Init["Initialization<br/>identify ARC6xx<br/>halt CPU"]
        Flash["Flash Controller<br/>Flash_Command<br/>Flash_Address<br/>Flash_Data<br/>Flash_Status"]
        EEPROM["EEPROM Controller<br/>EEPROM_Command<br/>EEPROM_Address<br/>EEPROM_Data<br/>EEPROM_Status"]
        Emergency["Emergency Erase<br/>special JTAG sequence"]
    end
    
    subgraph "ARCDebugInterface"
        Read["read(address, space)<br/>memory/core/aux spaces"]
        Write["write(address, data, space)"]
        Halt["set_halted(halted)<br/>force_halt()"]
    end
    
    subgraph "Flash Operations"
        Clean["_flash_clean_start()<br/>enable Reg_Ctl<br/>clear errors"]
        Command["_flash_command(mode)<br/>Standby/Read/Program/Erase"]
        Wait["_flash_wait_for_not_busy()<br/>poll Flash_Status"]
    end
    
    Init --> Halt
    Init --> Read
    Flash --> Clean
    Flash --> Command
    Flash --> Wait
    Flash --> Read
    Flash --> Write
    EEPROM --> Read
    EEPROM --> Write
    Emergency --> Write
```

**Flash Controller Registers:**

| Register | Address | Fields |
|----------|---------|--------|
| Flash_Config | 0x280400 | Reg_Ctl_En, Data_Protect, Boot_Protect_En |
| Flash_Command | 0x280404 | Reg_Ctl, Flash_Mode, Burst |
| Flash_Status | 0x280408 | Busy, Data_Full, Boot_Block, Data_Block, errors |
| Flash_Address | 0x28040C | 18-bit address |
| Flash_Data | 0x280410 | 32-bit data |

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:155-250]()

**Flash Modes:**

| Mode | Value | Purpose | Timing |
|------|-------|---------|--------|
| Standby | 0 | Idle state | - |
| Read | 1 | Read flash | per access |
| Program | 2 | Program flash | ~10 ms |
| Erase | 3 | Erase page (2 KB) | ~10 ms |

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:164-184]()

**Protection Features:**
- **Boot Block Protection**: Lower 4 KB of flash
- **Data Block Protection**: Upper 4 KB of flash
- Protected regions cannot be read/written via normal commands
- Emergency mass erase bypasses protection (erases both flash and EEPROM)

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:554-594]()

**Emergency Mass Erase Sequence:**
1. Write to RESET_TEST IR
2. Manipulate VTR_POR, VCC_POR, ME, POR_EN bits in specific sequence
3. Wait ≥1 second for completion
4. Restores normal operation state
5. May require power cycle on some devices

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:54-110]()

**EEPROM Controller:**
- 2 KB embedded EEPROM (MEC1663)
- Similar register structure to flash controller
- Support for page (8-byte) and full erase
- Password-based unlock mechanism
- Read blocking feature

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:299-403]()

## Common Operations

### Device Identification

All programming applets support device identification to verify correct device type before operations.

```mermaid
graph LR
    subgraph "Identification Methods"
        IDCODE["JTAG IDCODE<br/>read DR in<br/>Test-Logic-Reset"]
        Signature["Signature Bytes<br/>device-specific<br/>read command"]
        Electronic["Electronic Signature<br/>legacy method"]
    end
    
    subgraph "Device Database"
        Match["Device Lookup<br/>manufacturer ID<br/>part ID<br/>device features"]
    end
    
    IDCODE --> Match
    Signature --> Match
    Electronic --> Match
```

**Identification Examples:**

| Applet | Method | Example |
|--------|--------|---------|
| XPLA3 | JTAG IDCODE | `0x09604093` → XC2C64A |
| AVR | Signature bytes | `[0x1E, 0x95, 0x87]` → ATmega32U4 |
| MEC16xx | JTAG IDCODE + ARC type | ARC6xx identification |
| nRF24Lx1 | Implicit | Based on memory map configuration |

Sources: [software/glasgow/applet/program/xpla3/__init__.py:137-174](), [software/glasgow/applet/program/avr/spi/__init__.py:82-88](), [software/glasgow/applet/program/mec16xx/__init__.py:36-42]()

### Read Operations

Read operations retrieve memory contents, typically for backup or verification.

**Read Types:**

| Type | Granularity | Use Case |
|------|-------------|----------|
| Full device | Entire memory space | Backup, cloning |
| Partial | Address range | Inspect specific regions |
| Fuse bits | Configuration | Device settings |
| Info page | Special region | Calibration, OTP data |

**Common Pattern:**
```python
# Typical read flow (pseudocode from interface classes)
async def read_memory(address, length):
    await enable_access()
    data = []
    for offset in range(length):
        word = await read_word(address + offset)
        data.append(word)
    await disable_access()
    return data
```

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:207-250](), [software/glasgow/applet/program/avr/spi/__init__.py:145-151]()

### Erase Operations

Erase operations prepare memory for programming.

**Erase Granularities:**

| Granularity | Size | Applets |
|-------------|------|---------|
| Chip/Bulk | Entire device | All |
| Block | Device-specific (e.g., 32 KB) | Flash memories |
| Page | Device-specific (e.g., 2 KB) | Most devices |
| Sector | Device-specific (e.g., 4 KB) | CPLD configuration |

**Safety Considerations:**
- Erase time varies significantly (100 µs to 100 ms)
- Some devices have protected regions
- Emergency erase may bypass protection
- Info pages typically require explicit flag

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:197-200](), [software/glasgow/applet/program/mec16xx/__init__.py:277-288](), [software/glasgow/applet/program/xpla3/__init__.py:255-259]()

### Program Operations

Program operations write data to non-volatile memory.

```mermaid
graph TB
    subgraph "Programming Flow"
        Check["Check Protection<br/>verify not write-protected"]
        Erase["Erase<br/>if required"]
        Load["Load Data<br/>page buffer or direct"]
        Commit["Commit<br/>program operation"]
        Wait["Wait Complete<br/>poll busy flag"]
        Verify["Verify<br/>read back and compare"]
    end
    
    Check --> Erase
    Erase --> Load
    Load --> Commit
    Commit --> Wait
    Wait --> Verify
```

**Page-Based Programming (AVR, nRF24):**
1. Load data into page buffer (multiple load commands)
2. Commit entire page (single program command)
3. Wait for completion
4. Move to next page

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:153-169](), [software/glasgow/applet/program/nrf24lx1/__init__.py:152-155]()

**Direct Programming (MEC16xx Flash):**
1. Clean start: enable register access, clear errors
2. Set flash command to Program mode
3. Write address and data registers
4. Wait for not busy
5. Return to Standby mode

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:289-297]()

### Verify Operations

Verify operations ensure programmed data matches expected values.

**Verification Methods:**

| Method | Description | Applets |
|--------|-------------|---------|
| Read-back | Read and compare in Python | Most applets |
| MISR signature | Hardware signature check | XPLA3 |
| Redundant read | Multiple reads with majority vote | MEC16xx (workaround) |

**MEC16xx Read Glitch Workaround:**
Due to silicon bugs, the MEC16xx applet performs multiple reads and uses majority voting:

```python
# Three consecutive reads
data_1 = await read_flash_data()
data_2 = await read_flash_data()
data_3 = await read_flash_data()

# Select by majority
if data_1 == data_2: return data_1
elif data_2 == data_3: return data_2
elif data_1 == data_3: return data_3
else: raise error
```

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:221-246]()

## Safety Features and Protection

### Voltage Monitoring

Programming applets rely on the hardware assembly's voltage management (see [Hardware Architecture](#2)):

- Port voltage configuration via DACs
- Voltage monitoring via INA233 ADCs
- Alert handling for out-of-range voltages
- Automatic output disable on voltage errors

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:1-42]()

### Write Protection

Most programming applets implement protection checks:

**AVR Lock Bits:**
- 6-bit lock byte controls read/write protection
- Separate bits for application and bootloader sections
- Lock bits can only be cleared by chip erase

**nRF24Lx1 Read Protection:**
- `read_unprotected_pages()` command returns bitmap
- `disable_read()` enables read protection
- Only emergency erase can remove protection

**MEC16xx Protection:**
- Boot Block protection (lower 4 KB)
- Data Block protection (upper 4 KB)
- Status register bits indicate protection state
- Emergency erase bypasses protection

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:117-129](), [software/glasgow/applet/program/nrf24lx1/__init__.py:164-175](), [software/glasgow/applet/program/mec16xx/__init__.py:554-594]()

### Tri-State During Non-Programming

Several applets tri-state programming interface when not active:

**AVR SPI Applet:**
- `bus.oe` controlled by `dut_reset` signal
- Programming interface tristated when RESET# deasserted
- Enables in-circuit programming without interfering with device operation

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:15-32]()

## File Format Support

Programming applets support various file formats for bitstream/firmware interchange.

### Intel HEX Format

Used by AVR and nRF24Lx1 applets for firmware representation.

**Features:**
- Text-based format
- Address-based record structure
- Checksums for error detection
- Support for non-contiguous memory regions

**Record Types:**
- `00`: Data record
- `01`: End of file
- `02`: Extended segment address
- `04`: Extended linear address
- `05`: Start linear address

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:1-275](), [software/glasgow/applet/program/nrf24lx1/__init__.py:1-481]()

### JEDEC JESD3 Format

Used by XPLA3 applet for CPLD configuration.

**Structure:**
- Fuse map representation
- Device identification
- UES (User Electronic Signature) field
- Checksums

**JESD3Parser Operations:**
- Parse fuse list
- Extract device information
- Handle default fuse states
- Emit JESD3 format

Sources: [software/glasgow/applet/program/xpla3/__init__.py:1-444]()

### Binary Bitstream

Used by iCE40 applet for FPGA configuration.

**Format:**
- Raw binary bitstream
- Device-specific format
- No metadata in file
- Direct SPI transfer

Sources: [software/glasgow/applet/program/ice40_sram/__init__.py:126-133]()

## Timing and Performance

### Clock Frequency Configuration

Programming applets typically allow clock frequency configuration:

| Applet | Default Frequency | Typical Range | Notes |
|--------|------------------|---------------|-------|
| AVR SPI | 100 kHz | 100-4000 kHz | Limited by device Fosc/4 |
| nRF24Lx1 | 1 MHz | 100-4000 kHz | SPI protocol |
| iCE40 | 12 MHz | 1-25 MHz | Fast SPI supported |
| XPLA3 | User-specified | 100-4000 kHz | JTAG TCK frequency |
| MEC16xx | User-specified | 1000-4000 kHz | Min 1 MHz per datasheet |

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:232-234](), [software/glasgow/applet/program/nrf24lx1/__init__.py:197-199](), [software/glasgow/applet/program/ice40_sram/__init__.py:118-120]()

### Programming Time Estimates

**Typical Times:**

| Operation | Device | Time |
|-----------|--------|------|
| Chip erase | AVR | 9-10 ms |
| Page program | AVR | 4.5 ms |
| Flash read | MEC16xx (192 KB) | Minutes (non-burst) |
| Flash program | MEC16xx page (2 KB) | ~10 ms per page |
| EEPROM program | nRF24Lx1 | ~10 ms per operation |
| Bitstream load | iCE40 | <100 ms |

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:42-43](), [software/glasgow/applet/program/mec16xx/__init__.py:614-617]()

## Error Handling

Programming applets implement comprehensive error detection:

### Device Communication Errors

- **Synchronization Failure**: AVR echo byte mismatch
- **Busy Timeout**: Flash operation doesn't complete
- **Status Error Bits**: Flash_Status Busy_Err, CMD_Err, Protect_Err

### Protection Violations

- **Read Protection**: Device blocks read operations
- **Write Protection**: Protected region prevents programming
- **Lock Bit Set**: Device configuration prevents access

### Verification Failures

- **Mismatch Detection**: Report first differing address and bytes
- **MISR Failure**: Signature verification failed (XPLA3)
- **Glitch Detection**: Multiple reads disagree (MEC16xx)

Sources: [software/glasgow/applet/program/avr/spi/__init__.py:62-65](), [software/glasgow/applet/program/mec16xx/__init__.py:185-194](), [software/glasgow/applet/program/xpla3/__init__.py:131-134]()

## Implementation Notes

### Inheritance Patterns

```mermaid
graph TB
    GlasgowAppletV2["GlasgowAppletV2"]
    GlasgowApplet["GlasgowApplet<br/>(legacy)"]
    JTAGProbeApplet["JTAGProbeApplet"]
    DebugARCApplet["DebugARCApplet"]
    
    GlasgowAppletV2 --> ProgramICE40["ProgramICE40SRAMApplet"]
    GlasgowApplet --> ProgramAVR["ProgramAVRApplet"]
    GlasgowApplet --> ProgramNRF["ProgramNRF24Lx1Applet"]
    JTAGProbeApplet --> ProgramXPLA["ProgramXPLA3Applet"]
    DebugARCApplet --> ProgramMEC["ProgramMEC16xxApplet"]
    
    GlasgowAppletV2 --> JTAGProbeApplet
    JTAGProbeApplet --> DebugARCApplet
```

**Base Class Selection:**
- `GlasgowAppletV2`: Modern API with assembly-based hardware management
- `GlasgowApplet`: Legacy API with target/subtarget pattern
- `JTAGProbeApplet`: Adds JTAG infrastructure with TAP interface
- `DebugARCApplet`: Adds ARC processor debug capabilities

Sources: [software/glasgow/applet/program/ice40_sram/__init__.py:93-139](), [software/glasgow/applet/program/xpla3/__init__.py:262-444](), [software/glasgow/applet/program/mec16xx/__init__.py:405-438]()

### Asynchronous Operation

All programming applets use `async`/`await` for I/O operations:

- `await interface.command()` for hardware communication
- `await asyncio.sleep()` for timing delays
- `async with interface.select()` for chip select management

This enables efficient concurrency and timeout handling.

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:47-52](), [software/glasgow/applet/program/ice40_sram/__init__.py:47-91]()

### Logging

Programming applets use hierarchical logging:

```python
self._level = logging.DEBUG if self._logger.name == __name__ else logging.TRACE
self._logger.log(self._level, "Device: " + message, *args)
```

- Module-level logger receives DEBUG
- Other contexts receive TRACE
- Enables detailed debugging without overwhelming output

Sources: [software/glasgow/applet/program/mec16xx/__init__.py:33-45](), [software/glasgow/applet/program/avr/spi/__init__.py:37-45]()

---

# Page: FPGA and CPLD Programming

# FPGA and CPLD Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/display/pdi/__init__.py](software/glasgow/applet/display/pdi/__init__.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/interface/qspi_controller/__init__.py](software/glasgow/applet/interface/qspi_controller/__init__.py)
- [software/glasgow/applet/interface/spi_controller/__init__.py](software/glasgow/applet/interface/spi_controller/__init__.py)
- [software/glasgow/applet/memory/_25x/__init__.py](software/glasgow/applet/memory/_25x/__init__.py)
- [software/glasgow/applet/program/avr/spi/__init__.py](software/glasgow/applet/program/avr/spi/__init__.py)
- [software/glasgow/applet/program/ice40_sram/__init__.py](software/glasgow/applet/program/ice40_sram/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/nrf24lx1/__init__.py](software/glasgow/applet/program/nrf24lx1/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)
- [software/glasgow/applet/radio/nrf24l01/__init__.py](software/glasgow/applet/radio/nrf24l01/__init__.py)

</details>



This page documents the applets and interfaces for programming Field-Programmable Gate Arrays (FPGAs) and Complex Programmable Logic Devices (CPLDs) via various protocols. The Glasgow Interface Explorer supports programming Lattice iCE40 FPGAs via SPI and Xilinx XPLA3 CPLDs via JTAG.

For microcontroller programming (AVR, nRF24, MEC16xx, etc.), see [Microcontroller Programming](#8.2). For general JTAG interface operations without programming, see [JTAG Interface System](#6.1).

## Programming Applet Architecture

Glasgow's FPGA/CPLD programming applets follow a layered architecture where high-level applet classes provide CLI interfaces and workflow management, mid-level interface classes handle device-specific protocols, and low-level controller interfaces manage physical communication.

```mermaid
graph TB
    subgraph "Base Classes"
        GlasgowAppletV2["GlasgowAppletV2<br/>(base applet)"]
        JTAGProbeApplet["JTAGProbeApplet<br/>(JTAG-based applets)"]
    end
    
    subgraph "FPGA Programming Applets"
        ProgramICE40["ProgramICE40SRAMApplet<br/>CLI and workflow"]
        ICE40Interface["ICE40SRAMInterface<br/>device protocol"]
        SPIController["SPIControllerInterface<br/>physical communication"]
    end
    
    subgraph "CPLD Programming Applets"
        ProgramXPLA3["ProgramXPLA3Applet<br/>CLI and workflow"]
        XPLA3Interface["XPLA3Interface<br/>device protocol"]
        JTAGInterface["JTAGProbeInterface<br/>JTAG operations"]
    end
    
    subgraph "SVF Playback"
        JTAGSVFApplet["JTAGSVFApplet<br/>SVF file execution"]
        SVFInterface["SVFInterface<br/>SVF command handler"]
        SVFParser["SVFParser<br/>file parsing"]
    end
    
    subgraph "Common Infrastructure"
        SPIComponent["SPIControllerComponent<br/>gateware"]
        JTAGDriver["JTAGProbeDriver<br/>gateware"]
    end
    
    GlasgowAppletV2 --> ProgramICE40
    GlasgowAppletV2 --> JTAGProbeApplet
    JTAGProbeApplet --> ProgramXPLA3
    JTAGProbeApplet --> JTAGSVFApplet
    
    ProgramICE40 --> ICE40Interface
    ICE40Interface --> SPIController
    SPIController --> SPIComponent
    
    ProgramXPLA3 --> XPLA3Interface
    XPLA3Interface --> JTAGInterface
    
    JTAGSVFApplet --> SVFInterface
    SVFInterface --> JTAGInterface
    JTAGInterface --> JTAGDriver
    
    SVFParser --> SVFInterface
```

**Sources:**
- [software/glasgow/applet/program/ice40_sram/__init__.py:93-139]()
- [software/glasgow/applet/program/xpla3/__init__.py:262-287]()
- [software/glasgow/applet/interface/jtag_svf/__init__.py:270-305]()
- [software/glasgow/applet/interface/jtag_probe/__init__.py:36-38]()

## iCE40 FPGA Programming (SPI-Based)

The `ProgramICE40SRAMApplet` programs Lattice iCE40 FPGAs by loading bitstreams into volatile configuration SRAM via SPI. The programming interface is implemented in `ICE40SRAMInterface`, which manages the SPI communication and FPGA reset sequence.

### ICE40 Programming Interface

| Component | Purpose |
|-----------|---------|
| `ICE40SRAMInterface` | High-level bitstream loading interface |
| `SPIControllerInterface` | SPI transaction management |
| `GPIOInterface` | Control of RESET# pin |
| `clock` property | SCK frequency configuration |

The interface requires four mandatory signals (CS#, SCK, COPI, RESET#) and one optional signal (CDONE) for configuration verification.

```mermaid
graph LR
    subgraph "Host Software"
        AppletRun["ProgramICE40SRAMApplet.run()"]
        BitstreamFile["bitstream file"]
    end
    
    subgraph "ICE40SRAMInterface"
        LoadMethod["load(bitstream)"]
        ClockConfig["clock.set_frequency()"]
    end
    
    subgraph "Lower Interfaces"
        SPIIface["SPIControllerInterface"]
        ResetGPIO["GPIOInterface (reset)"]
        DoneGPIO["GPIOInterface (done)"]
    end
    
    subgraph "Physical Signals"
        CSPin["CS# pin"]
        SCKPin["SCK pin"]
        COPIPin["COPI pin"]
        ResetPin["RESET# pin"]
        DonePin["CDONE pin"]
    end
    
    subgraph "iCE40 FPGA"
        ConfigLogic["Configuration Logic"]
        SRAM["Configuration SRAM"]
    end
    
    BitstreamFile --> AppletRun
    AppletRun --> LoadMethod
    AppletRun --> ClockConfig
    
    LoadMethod --> SPIIface
    LoadMethod --> ResetGPIO
    LoadMethod --> DoneGPIO
    
    SPIIface --> CSPin
    SPIIface --> SCKPin
    SPIIface --> COPIPin
    ResetGPIO --> ResetPin
    DoneGPIO --> DonePin
    
    CSPin --> ConfigLogic
    SCKPin --> ConfigLogic
    COPIPin --> ConfigLogic
    ResetPin --> ConfigLogic
    DonePin --> ConfigLogic
    
    ConfigLogic --> SRAM
```

**Sources:**
- [software/glasgow/applet/program/ice40_sram/__init__.py:22-91]()
- [software/glasgow/applet/interface/spi_controller/__init__.py:140-245]()
- [software/glasgow/applet/control/gpio/__init__.py]()

### Programming Sequence

The `ICE40SRAMInterface.load()` method implements the iCE40 configuration sequence as specified in the Lattice programming documentation:

```mermaid
sequenceDiagram
    participant App as ProgramICE40SRAMApplet
    participant Iface as ICE40SRAMInterface
    participant SPI as SPIControllerInterface
    participant Reset as GPIOInterface
    participant FPGA as iCE40 Device
    
    App->>Iface: load(bitstream)
    
    Note over Iface,SPI: 1. Enter Programming Mode
    Iface->>SPI: select() (assert CS#)
    Iface->>SPI: dummy(1)
    
    Note over Iface,Reset: 2. Reset FPGA
    Iface->>Reset: output(0, True) (assert RESET#)
    Iface->>Reset: output(0, False) (deassert RESET#)
    
    Note over Iface,SPI: 3. Wait for Initialization
    Iface->>SPI: delay_us(1200)
    
    Note over Iface,SPI: 4. Shift Bitstream
    Iface->>SPI: write(bitstream)
    SPI->>FPGA: bitstream data
    
    Note over Iface,SPI: 5. Dummy Clocks
    Iface->>SPI: dummy(128)
    
    Note over Iface,FPGA: 6. Verify CDONE
    loop Poll for 100ms
        Iface->>FPGA: check CDONE pin
        FPGA-->>Iface: CDONE state
    end
    
    alt CDONE asserted
        Iface-->>App: Success
    else CDONE timeout
        Iface-->>App: ICE40SRAMError
    end
```

**Sources:**
- [software/glasgow/applet/program/ice40_sram/__init__.py:47-91]()

### Pin Assignment

The default pin assignment for iCE40 programming follows the standard ICSP (In-Circuit Serial Programming) layout:

| Signal | Default Pin | Direction | Purpose |
|--------|-------------|-----------|---------|
| CS# | A5 | Output | Chip select |
| SCK | A1 | Output | Serial clock |
| COPI | A2 | Output | Controller Out, Peripheral In |
| RESET# | Required | Output | Configuration reset |
| CDONE | Optional | Input | Configuration done indicator |

**Sources:**
- [software/glasgow/applet/program/ice40_sram/__init__.py:100-108]()

## XPLA3 CPLD Programming (JTAG-Based)

The `ProgramXPLA3Applet` programs Xilinx XPLA3-series CPLDs via JTAG. Unlike the iCE40's simple SPI protocol, XPLA3 programming uses JTAG instruction/data register operations with device-specific encoding via the MISR (Multiple Input Signature Register).

### XPLA3 Architecture

```mermaid
graph TB
    subgraph "Applet Layer"
        ProgramXPLA3["ProgramXPLA3Applet"]
        Operations["program, erase,<br/>verify, read"]
    end
    
    subgraph "XPLA3Interface"
        Identify["identify()"]
        ISPEnable["isp_enable()"]
        Program["program(bs)"]
        Erase["erase()"]
        Read["read()"]
        Verify["verify(bs)"]
    end
    
    subgraph "Bitstream Handling"
        XPLA3Bitstream["XPLA3Bitstream"]
        JEDParser["JESD3Parser"]
        JEDEmitter["JESD3Emitter"]
        FuseLayout["jed_bits() generator"]
    end
    
    subgraph "JTAG Layer"
        JTAGIface["JTAGProbeInterface"]
        IRCommands["IR_ISP_ENABLE<br/>IR_ISP_PROGRAM<br/>IR_ISP_VERIFY<br/>IR_ISP_ERASE"]
        DROperations["DR_MISR exchange"]
    end
    
    subgraph "Device Database"
        DeviceDB["devices_by_idcode"]
        DeviceSpecs["fb_rows, fb_cols,<br/>bs_cols, io_mcs"]
    end
    
    ProgramXPLA3 --> Operations
    Operations --> Identify
    Operations --> ISPEnable
    Operations --> Program
    Operations --> Erase
    Operations --> Read
    
    Identify --> JTAGIface
    Identify --> DeviceDB
    
    Program --> XPLA3Bitstream
    Read --> XPLA3Bitstream
    
    XPLA3Bitstream --> FuseLayout
    XPLA3Bitstream --> JEDParser
    XPLA3Bitstream --> JEDEmitter
    
    ISPEnable --> IRCommands
    Program --> DROperations
    Erase --> IRCommands
    Read --> DROperations
    
    IRCommands --> JTAGIface
    DROperations --> JTAGIface
    
    DeviceDB --> DeviceSpecs
```

**Sources:**
- [software/glasgow/applet/program/xpla3/__init__.py:137-260]()
- [software/glasgow/applet/program/xpla3/__init__.py:79-128]()
- [software/glasgow/applet/program/xpla3/__init__.py:17-77]()

### XPLA3 Bitstream Format

XPLA3 devices use a three-dimensional bitstream organization: `data[row][plane][col]`. The `XPLA3Bitstream` class manages this structure and provides conversion to/from JESD3 fuse format.

| Component | Description |
|-----------|-------------|
| Rows | `fb_rows * 52 + 2` total rows |
| Planes | 2 planes per row (0 and 1) |
| Columns | `bs_cols` columns (device-dependent) |
| Fuses | Sequential fuse mapping via `jed_bits()` |

The `jed_bits()` generator function at [software/glasgow/applet/program/xpla3/__init__.py:17-77]() defines the mapping between linear fuse addresses (used in JESD3 files) and three-dimensional bitstream coordinates. This mapping encodes:

- IMUX (Input Multiplexer) configuration: 40 IMUXs × `imux_width` bits per function block
- PLA AND array: 48 product terms × 40 IMUX inputs × 2 polarities
- PLA OR array: 48 product terms × 16 macrocells
- Per-macrocell configuration: Different layouts for I/O vs. buried macrocells
- Global control bits

**Sources:**
- [software/glasgow/applet/program/xpla3/__init__.py:79-135]()
- [software/glasgow/applet/program/xpla3/__init__.py:17-77]()

### JTAG Programming Operations

```mermaid
sequenceDiagram
    participant CLI as glasgow run
    participant Applet as ProgramXPLA3Applet
    participant XPLA3 as XPLA3Interface
    participant JTAG as JTAGProbeInterface
    participant Device as XPLA3 CPLD
    
    Note over CLI,Device: Identification Phase
    CLI->>Applet: run(args)
    Applet->>XPLA3: identify()
    XPLA3->>JTAG: test_reset()
    XPLA3->>JTAG: read_dr(32)
    JTAG->>Device: shift IDCODE
    Device-->>JTAG: idcode_bits
    JTAG-->>XPLA3: DR_IDCODE
    XPLA3-->>Applet: idcode, device
    
    Note over CLI,Device: Programming Phase
    Applet->>XPLA3: isp_enable()
    XPLA3->>JTAG: write_ir(IR_ISP_ENABLE)
    XPLA3->>JTAG: run_test_idle(1)
    
    Applet->>XPLA3: erase()
    XPLA3->>JTAG: write_ir(IR_ISP_ERASE)
    XPLA3->>JTAG: write_dr("")
    XPLA3->>JTAG: run_test_idle(100ms)
    
    Applet->>XPLA3: program(bitstream)
    XPLA3->>JTAG: write_ir(IR_ISP_PROGRAM)
    loop For each plane and row
        XPLA3->>JTAG: write_dr(MISR data)
        JTAG->>Device: shift bitstream row
        XPLA3->>JTAG: run_test_idle(10ms)
    end
    
    Note over CLI,Device: Verification Phase
    Applet->>XPLA3: read()
    XPLA3->>JTAG: write_ir(IR_ISP_VERIFY)
    loop For each plane and row
        XPLA3->>JTAG: exchange_dr(MISR)
        JTAG->>Device: request row data
        Device-->>JTAG: row data via MISR
        XPLA3->>XPLA3: store in bitstream
    end
    XPLA3-->>Applet: XPLA3Bitstream
    
    Applet->>XPLA3: isp_disable()
    XPLA3->>JTAG: write_ir(IR_ISP_DISABLE)
```

**Sources:**
- [software/glasgow/applet/program/xpla3/__init__.py:175-260]()
- [software/glasgow/applet/program/xpla3/__init__.py:262-287]()

### MISR (Multiple Input Signature Register)

The XPLA3 uses a MISR-based protocol for bitstream transfer. The `_misr()` method at [software/glasgow/applet/program/xpla3/__init__.py:152-159]() constructs MISR data register values that encode:

- Row address (with Gray code transformation: `row ^ (row >> 1)`)
- Plane selector (0 or 1)
- Bitstream data (bit-reversed for correct shifting order)

The MISR allows efficient serial access to the device's configuration memory while providing built-in error detection.

**Sources:**
- [software/glasgow/applet/program/xpla3/__init__.py:152-159]()

## JTAG Infrastructure for Programming

Both XPLA3 programming and SVF playback utilize the JTAG infrastructure provided by `JTAGProbeApplet` and `JTAGProbeInterface`. This infrastructure implements IEEE 1149.1 TAP (Test Access Port) state machine operations.

### JTAG State Machine

```mermaid
stateDiagram-v2
    [*] --> RESET: Power-on or<br/>5× TMS=1
    RESET --> IDLE: TMS=0
    
    IDLE --> DRSELECT: TMS=1
    IDLE --> IDLE: TMS=0
    
    DRSELECT --> DRCAPTURE: TMS=0
    DRSELECT --> IRSELECT: TMS=1
    
    DRCAPTURE --> DRSHIFT: TMS=0
    DRCAPTURE --> DREXIT1: TMS=1
    
    DRSHIFT --> DRSHIFT: TMS=0
    DRSHIFT --> DREXIT1: TMS=1
    
    DREXIT1 --> DRPAUSE: TMS=0
    DREXIT1 --> DRUPDATE: TMS=1
    
    DRPAUSE --> DRPAUSE: TMS=0
    DRPAUSE --> DREXIT2: TMS=1
    
    DREXIT2 --> DRSHIFT: TMS=0
    DREXIT2 --> DRUPDATE: TMS=1
    
    DRUPDATE --> IDLE: TMS=0
    DRUPDATE --> DRSELECT: TMS=1
    
    IRSELECT --> IRCAPTURE: TMS=0
    IRSELECT --> RESET: TMS=1
    
    IRCAPTURE --> IRSHIFT: TMS=0
    IRCAPTURE --> IREXIT1: TMS=1
    
    IRSHIFT --> IRSHIFT: TMS=0
    IRSHIFT --> IREXIT1: TMS=1
    
    IREXIT1 --> IRPAUSE: TMS=0
    IREXIT1 --> IRUPDATE: TMS=1
    
    IRPAUSE --> IRPAUSE: TMS=0
    IRPAUSE --> IREXIT2: TMS=1
    
    IREXIT2 --> IRSHIFT: TMS=0
    IREXIT2 --> IRUPDATE: TMS=1
    
    IRUPDATE --> IDLE: TMS=0
    IRUPDATE --> DRSELECT: TMS=1
```

**Sources:**
- [software/glasgow/applet/interface/jtag_probe/__init__.py:41-79]()

### JTAGProbeInterface Operations

The `JTAGProbeInterface` class provides two levels of operations:

**Low-level operations** (direct TAP control):
- `shift_tms(tms_bits)` - Shift TMS sequence
- `shift_tdio(tdi_bits, last=True)` - Shift data with capture
- `shift_tdi(tdi_bits, last=True)` - Shift data without capture
- `shift_tdo(count, last=True)` - Capture data without shifting input
- `pulse_tck(count)` - Generate clock pulses in IDLE/PAUSE states

**High-level operations** (register access):
- `write_ir(data)` - Write instruction register
- `read_ir(count)` - Read instruction register
- `exchange_ir(data)` - Write and capture instruction register
- `write_dr(data)` - Write data register
- `read_dr(count)` - Read data register
- `exchange_dr(data)` - Write and capture data register

**Sources:**
- [software/glasgow/applet/interface/jtag_probe/__init__.py:340-485]()
- [software/glasgow/applet/interface/jtag_probe/__init__.py:650-753]()

### JTAG Gateware Driver

```mermaid
graph TB
    subgraph "Python Host"
        JTAGIface["JTAGProbeInterface"]
        Commands["Command encoding:<br/>RunTCK, ShiftTDI,<br/>ShiftTDO, ShiftTDIO,<br/>ShiftTMS"]
    end
    
    subgraph "FPGA Gateware"
        Driver["JTAGProbeDriver"]
        FSM["Command FSM"]
        Controller["JTAG Controller"]
    end
    
    subgraph "JTAG Signals"
        TCK["TCK (clock)"]
        TMS["TMS (mode)"]
        TDI["TDI (data in)"]
        TDO["TDO (data out)"]
        TRST["TRST# (reset)"]
    end
    
    JTAGIface --> Commands
    Commands -->|i_stream| Driver
    Driver -->|o_stream| JTAGIface
    
    Driver --> FSM
    FSM --> Controller
    
    Controller --> TCK
    Controller --> TMS
    Controller --> TDI
    TDO --> Controller
    Driver --> TRST
    
    FSM -->|"RECV-COMMAND<br/>RECV-COUNT<br/>SHIFT<br/>DELAY"| FSM
```

The `JTAGProbeDriver` at [software/glasgow/applet/interface/jtag_probe/__init__.py:102-271]() implements a command-based protocol where the host sends structured commands (command byte + count + optional data) and the driver executes JTAG operations via the `Controller` module.

**Sources:**
- [software/glasgow/applet/interface/jtag_probe/__init__.py:102-271]()
- [software/glasgow/applet/interface/jtag_probe/__init__.py:274-305]()

## SVF (Serial Vector Format) Playback

The `JTAGSVFApplet` executes SVF test vectors, which are commonly used for CPLD/FPGA programming and boundary scan testing. The `SVFInterface` class implements the `SVFEventHandler` protocol to process parsed SVF commands.

### SVF Command Processing

| SVF Command | Purpose | Implementation |
|-------------|---------|----------------|
| `FREQUENCY` | Set TCK frequency | `svf_frequency()` - configures JTAG clock |
| `TRST` | Control TRST# pin | `svf_trst()` - manages reset state |
| `STATE` | Navigate TAP states | `svf_state()` - uses path computation |
| `SIR` | Shift instruction register | `svf_sir()` - with HIR/TIR padding |
| `SDR` | Shift data register | `svf_sdr()` - with HDR/TDR padding |
| `RUNTEST` | Run-Test/Idle cycles | `svf_runtest()` - timing control |
| `HIR/TIR/HDR/TDR` | Set scan chain padding | Header/trailer operations |
| `ENDIR/ENDDR` | Set end states | Configure idle states |

The `SVFOperation` class at [software/glasgow/applet/interface/jtag_svf/__init__.py:20-42]() encapsulates TDI data, TDO expected values, and comparison masks for verification.

**Sources:**
- [software/glasgow/applet/interface/jtag_svf/__init__.py:44-268]()
- [software/glasgow/applet/interface/jtag_svf/__init__.py:20-42]()

### SVF State Path Computation

SVF files may specify explicit state paths or rely on default paths. The `svf_state()` method at [software/glasgow/applet/interface/jtag_svf/__init__.py:109-203]() implements a state transition table for common state-to-state paths, ensuring compliance with the SVF specification's state sequencing requirements.

**Sources:**
- [software/glasgow/applet/interface/jtag_svf/__init__.py:109-203]()

## Common Programming Patterns

### Applet Lifecycle

All programming applets follow this lifecycle:

1. **Build phase** (`build()`): Construct gateware, allocate pins and resources
2. **Setup phase** (`setup()`): Configure clock frequencies, initialize interfaces
3. **Run phase** (`run()`): Execute programming operations based on CLI arguments

```mermaid
graph LR
    subgraph "Lifecycle Phases"
        Build["build(args)"]
        Setup["setup(args)"]
        Run["run(args)"]
    end
    
    Build -->|"add_submodule()<br/>add_port_group()<br/>add_inout_pipe()"| Setup
    Setup -->|"clock.set_frequency()<br/>interface creation"| Run
    Run -->|"identify()<br/>program()<br/>verify()"| Complete["Complete"]
```

**Sources:**
- [software/glasgow/applet/program/ice40_sram/__init__.py:109-133]()
- [software/glasgow/applet/program/xpla3/__init__.py:279-287]()

### Error Handling

Programming applets define custom exception types derived from `GlasgowAppletError`:

| Exception | Applet | Usage |
|-----------|--------|-------|
| `ICE40SRAMError` | ice40_sram | CDONE timeout, configuration failure |
| `GlasgowAppletError` | xpla3 | Bitstream verification failure, fuse count mismatch, read protection |
| `SVFError` | jtag_svf | Unsupported commands, TDO mismatch |
| `JTAGProbeError` | jtag_probe | State transition errors, TRST control issues |

**Sources:**
- [software/glasgow/applet/program/ice40_sram/__init__.py:18-20]()
- [software/glasgow/applet/interface/jtag_svf/__init__.py:16-18]()
- [software/glasgow/applet/interface/jtag_probe/__init__.py:308-317]()

### Clock Configuration

All programming interfaces expose a `clock` property of type `ClockDivisor` that allows frequency configuration:

```python
# From ICE40SRAMInterface
@property
def clock(self) -> ClockDivisor:
    return self._spi_iface.clock

# Usage in applet
await self.ice40_iface.clock.set_frequency(args.frequency * 1000)
```

The clock divisor is implemented by the underlying controller (SPI or JTAG) and configures the gateware's clock generation logic.

**Sources:**
- [software/glasgow/applet/program/ice40_sram/__init__.py:42-46]()
- [software/glasgow/applet/interface/spi_controller/__init__.py:161-163]()

---

# Page: Microcontroller Programming

# Microcontroller Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/audio/yamaha_opx/__init__.py](software/glasgow/applet/audio/yamaha_opx/__init__.py)
- [software/glasgow/applet/audio/yamaha_opx/index.html](software/glasgow/applet/audio/yamaha_opx/index.html)
- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/display/pdi/__init__.py](software/glasgow/applet/display/pdi/__init__.py)
- [software/glasgow/applet/interface/jtag_pinout/__init__.py](software/glasgow/applet/interface/jtag_pinout/__init__.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/interface/qspi_controller/__init__.py](software/glasgow/applet/interface/qspi_controller/__init__.py)
- [software/glasgow/applet/interface/spi_controller/__init__.py](software/glasgow/applet/interface/spi_controller/__init__.py)
- [software/glasgow/applet/internal/benchmark/__init__.py](software/glasgow/applet/internal/benchmark/__init__.py)
- [software/glasgow/applet/internal/selftest/__init__.py](software/glasgow/applet/internal/selftest/__init__.py)
- [software/glasgow/applet/memory/_25x/__init__.py](software/glasgow/applet/memory/_25x/__init__.py)
- [software/glasgow/applet/memory/prom/__init__.py](software/glasgow/applet/memory/prom/__init__.py)
- [software/glasgow/applet/program/avr/spi/__init__.py](software/glasgow/applet/program/avr/spi/__init__.py)
- [software/glasgow/applet/program/ice40_sram/__init__.py](software/glasgow/applet/program/ice40_sram/__init__.py)
- [software/glasgow/applet/program/m16c/__init__.py](software/glasgow/applet/program/m16c/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/nrf24lx1/__init__.py](software/glasgow/applet/program/nrf24lx1/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)
- [software/glasgow/applet/radio/nrf24l01/__init__.py](software/glasgow/applet/radio/nrf24l01/__init__.py)
- [software/glasgow/database/jedec.py](software/glasgow/database/jedec.py)
- [software/glasgow/protocol/bsdl.py](software/glasgow/protocol/bsdl.py)

</details>



This page documents the Glasgow applets for programming microcontrollers via various protocols. These applets provide interfaces to read device signatures, erase memory, program flash and EEPROM, and verify programming operations for specific microcontroller families.

For FPGA and CPLD programming, see [FPGA and CPLD Programming](#8.1). For debugging microcontrollers via JTAG/SWD interfaces, see [Debug Applets](#9).

## Purpose and Scope

The microcontroller programming applets implement vendor-specific programming protocols for:
- **AVR microcontrollers** via ISP (In-System Programming) using SPI
- **Renesas M16C** microcontrollers via UART bootloader
- **Microchip MEC16xx** embedded controllers via JTAG (ARC-based)
- **Nordic nRF24LE1/LU1+** RF microcontrollers via SPI programming mode

Each applet handles the low-level protocol details, timing requirements, and command sequences required by the specific microcontroller family.

## Applet Architecture Overview

```mermaid
graph TB
    subgraph "Base Classes"
        GlasgowApplet["GlasgowApplet<br/>Base Applet"]
        GlasgowAppletV2["GlasgowAppletV2<br/>Modern API"]
        DebugARCApplet["DebugARCApplet<br/>JTAG Debug Base"]
    end
    
    subgraph "Programming Applets"
        AVRApplet["ProgramAVRSPIApplet<br/>AVR ISP"]
        M16CApplet["ProgramM16CApplet<br/>M16C Bootloader"]
        MEC16xxApplet["ProgramMEC16xxApplet<br/>MEC16xx JTAG"]
        NRF24Applet["ProgramNRF24Lx1Applet<br/>nRF24 SPI"]
    end
    
    subgraph "Interface Layer"
        AVRInterface["ProgramAVRSPIInterface<br/>SPI Commands"]
        M16CInterface["ProgramM16CInterface<br/>UART Commands"]
        MEC16xxInterface["MEC16xxInterface<br/>Flash/EEPROM Access"]
        NRF24Interface["ProgramNRF24Lx1Interface<br/>SPI Flash Commands"]
    end
    
    subgraph "Communication Protocols"
        SPICtrl["SPIControllerInterface<br/>SPI Bus"]
        UARTCtrl["UARTInterface<br/>Serial Port"]
        JTAGProbe["JTAGProbeInterface<br/>JTAG TAP"]
        ARCDebug["ARCDebugInterface<br/>ARC Memory Access"]
    end
    
    subgraph "Hardware Subtargets"
        AVRSubtarget["ProgramAVRSPISubtarget<br/>Reset Control"]
        M16CSubtarget["ProgramM16CSubtarget<br/>Mode Pins"]
        NRF24Subtarget["ProgramNRF24Lx1Subtarget<br/>PROG/RESET Pins"]
    end
    
    GlasgowApplet --> AVRApplet
    GlasgowApplet --> M16CApplet
    GlasgowApplet --> NRF24Applet
    DebugARCApplet --> MEC16xxApplet
    
    AVRApplet --> AVRInterface
    M16CApplet --> M16CInterface
    MEC16xxApplet --> MEC16xxInterface
    NRF24Applet --> NRF24Interface
    
    AVRInterface --> SPICtrl
    M16CInterface --> UARTCtrl
    MEC16xxInterface --> ARCDebug
    NRF24Interface --> SPICtrl
    
    ARCDebug --> JTAGProbe
    
    AVRApplet --> AVRSubtarget
    M16CApplet --> M16CSubtarget
    NRF24Applet --> NRF24Subtarget
```

**Sources:** [software/glasgow/applet/program/avr/spi/__init__.py:1-300](), [software/glasgow/applet/program/m16c/__init__.py:1-500](), [software/glasgow/applet/program/mec16xx/__init__.py:1-500](), [software/glasgow/applet/program/nrf24lx1/__init__.py:1-300]()

## Common Programming Patterns

All microcontroller programming applets follow similar structural patterns:

| Component | Purpose | Common Methods |
|-----------|---------|----------------|
| **Applet Class** | CLI integration, argument parsing | `add_build_arguments()`, `build()`, `add_run_arguments()`, `run()` |
| **Interface Class** | High-level programming operations | `read_signature()`, `erase()`, `program()`, `verify()` |
| **Subtarget Class** | FPGA gateware for control signals | `elaborate()` - implements control logic |
| **Communication Layer** | Protocol-specific transport | `read()`, `write()`, `exchange()` |

The typical programming flow:
1. Enter programming mode (assert control pins, send activation sequence)
2. Read device signature/ID to verify connection
3. Erase memory (chip erase or sector erase)
4. Program flash/EEPROM in pages or sectors
5. Verify programmed data
6. Exit programming mode (release control pins)

**Sources:** [software/glasgow/applet/program/avr/spi/__init__.py:35-60](), [software/glasgow/applet/program/m16c/__init__.py:100-250](), [software/glasgow/applet/program/mec16xx/__init__.py:30-110](), [software/glasgow/applet/program/nrf24lx1/__init__.py:78-150]()

## AVR ISP Programming (SPI)

The AVR programming applet implements the In-System Programming (ISP) protocol used by Atmel/Microchip AVR microcontrollers.

### AVR Programming Architecture

```mermaid
graph TB
    subgraph "Host Layer"
        CLI["glasgow run program-avr-spi"]
        Commands["Commands:<br/>read-signature<br/>read-fuse<br/>program-flash<br/>program-eeprom"]
    end
    
    subgraph "Python Interface"
        AVRInterface["ProgramAVRSPIInterface"]
        Methods["read_signature()<br/>read_fuse_bits()<br/>read_lock_bits()<br/>chip_erase()<br/>program_flash_page()<br/>program_eeprom_byte()"]
    end
    
    subgraph "SPI Protocol"
        SPIInterface["SPIControllerInterface"]
        AVRCommands["AVR SPI Commands:<br/>0x30 READ_SIGNATURE<br/>0x50 READ_FUSE<br/>0xAC CHIP_ERASE<br/>0x40 PROGRAM_FLASH"]
    end
    
    subgraph "FPGA Gateware"
        AVRSubtarget["ProgramAVRSPISubtarget"]
        ResetControl["RESET Pin Control<br/>dut_reset signal"]
        SPIController["SPIControllerSubtarget<br/>SPI bus operations"]
    end
    
    subgraph "Hardware Pins"
        RESET["RESET (active low)"]
        SCK["SCK (clock)"]
        MOSI["MOSI (COPI)"]
        MISO["MISO (CIPO)"]
    end
    
    CLI --> Commands
    Commands --> AVRInterface
    AVRInterface --> Methods
    Methods --> SPIInterface
    SPIInterface --> AVRCommands
    
    AVRInterface --> AVRSubtarget
    AVRSubtarget --> ResetControl
    AVRSubtarget --> SPIController
    
    ResetControl --> RESET
    SPIController --> SCK
    SPIController --> MOSI
    SPIController --> MISO
```

**Sources:** [software/glasgow/applet/program/avr/spi/__init__.py:1-150]()

### AVR Programming Protocol

The AVR ISP protocol uses SPI with the target held in reset. The programming enable sequence is:

1. Assert RESET (pull low)
2. Wait for synchronization
3. Send programming enable command: `0xAC 0x53 0x00 0x00`
4. Check response byte (should be `0x53`)

Key operations implemented in `ProgramAVRSPIInterface`:

| Operation | Method | SPI Command Sequence |
|-----------|--------|---------------------|
| Read Signature | `read_signature()` | `0x30 0x00 addr 0x00` |
| Read Fuse Bits | `read_fuse_bits()` | `0x50 0x00 0x00 0x00` (low)<br>`0x58 0x08 0x00 0x00` (high)<br>`0x50 0x08 0x00 0x00` (extended) |
| Read Lock Bits | `read_lock_bits()` | `0x58 0x00 0x00 0x00` |
| Chip Erase | `chip_erase()` | `0xAC 0x80 0x00 0x00` |
| Program Flash | `program_flash_page()` | Load page buffer, then write page |
| Program EEPROM | `program_eeprom_byte()` | `0xC0 addr_h addr_l data` |

The subtarget implementation in `ProgramAVRSPISubtarget` ensures the SPI bus is only driven when RESET is asserted, preventing bus contention with the running AVR firmware.

**Sources:** [software/glasgow/applet/program/avr/spi/__init__.py:35-300]()

## M16C Bootloader Programming (UART)

The M16C programming applet implements the UART-based bootloader protocol used by Renesas M16C microcontrollers.

### M16C Programming Flow

```mermaid
sequenceDiagram
    participant Host as "ProgramM16CInterface"
    participant UART as "UARTInterface<br/>Serial Port"
    participant MCU as "M16C Bootloader"
    participant Flash as "Flash Memory"
    
    Note over Host,MCU: Enter Programming Mode
    Host->>MCU: Enter boot mode (CNVss pin)
    Host->>MCU: Reset pulse
    Host->>MCU: Autobaud sequence (0x00)
    MCU-->>Host: ACK
    
    Note over Host,MCU: Version Check
    Host->>UART: VERSION_READ command
    UART->>MCU: Send command
    MCU-->>UART: Version data
    UART-->>Host: Parse version
    
    Note over Host,MCU: Memory Operations
    Host->>UART: PAGE_READ(address)
    UART->>MCU: Read request
    MCU->>Flash: Read page
    Flash-->>MCU: Page data
    MCU-->>UART: Data + checksum
    UART-->>Host: Verify checksum
    
    Host->>UART: BLOCK_ERASE(address)
    UART->>MCU: Erase command
    MCU->>Flash: Erase block
    Flash-->>MCU: Complete
    MCU-->>UART: ACK
    
    Host->>UART: PAGE_PROGRAM(address, data)
    UART->>MCU: Program command + data
    MCU->>Flash: Write page
    Flash-->>MCU: Complete
    MCU-->>UART: ACK
```

**Sources:** [software/glasgow/applet/program/m16c/__init__.py:100-400]()

### M16C Command Protocol

The M16C bootloader supports two serial modes:

| Mode | Description | Clock Source | Configuration |
|------|-------------|--------------|---------------|
| Mode 0 | Asynchronous | Internal oscillator | Standard UART |
| Mode 1 | Synchronous | External clock | SPI-like with CLK pin |

Key commands defined in `Command` enum:

```python
class Command(enum.IntEnum):
    PAGE_READ     = 0xff
    PAGE_PROGRAM  = 0x41
    BLOCK_ERASE   = 0x20
    ERASE_ALL     = 0xa7
    READ_STATUS   = 0x70
    CLEAR_STATUS  = 0x50
    ...
```

The `ProgramM16CInterface` class implements:
- **Autobaud**: Sends `0x00` byte for the MCU to detect baud rate
- **Checksum validation**: All data transfers include checksums
- **Page programming**: 256-byte pages with automatic address increment
- **Block erase**: Erase operations on block boundaries
- **Status checking**: Monitor BUSY pin or read status register

The subtarget `ProgramM16CSubtarget` manages control pins:
- `dut_cnvss`: Enters boot mode when pulled low during reset
- `dut_busy`: Optional status indicator (some MCUs only)

**Sources:** [software/glasgow/applet/program/m16c/__init__.py:1-700]()

## MEC16xx JTAG Programming

The MEC16xx programming applet programs Microchip MEC16xx embedded controllers via JTAG using the ARC debug interface.

### MEC16xx Programming Architecture

```mermaid
graph TB
    subgraph "High-Level Interface"
        MEC16xxInterface["MEC16xxInterface"]
        FlashOps["Flash Operations:<br/>read_flash()<br/>erase_flash()<br/>program_flash()"]
        EEPROMOps["EEPROM Operations:<br/>read_eeprom()<br/>erase_eeprom()<br/>program_eeprom()"]
        EmergencyErase["emergency_mass_erase()"]
    end
    
    subgraph "ARC Debug Layer"
        ARCDebugInterface["ARCDebugInterface<br/>(from debug.arc)"]
        MemoryAccess["read(addr, space)<br/>write(addr, data, space)"]
        CPUControl["set_halted()<br/>force_halt()"]
    end
    
    subgraph "Flash Controller Registers"
        FlashCommand["Flash_Command<br/>MMIO: 0x40002xxx"]
        FlashStatus["Flash_Status<br/>Busy, Errors"]
        FlashAddress["Flash_Address"]
        FlashData["Flash_Data"]
        FlashConfig["Flash_Config<br/>Reg_Ctl_En, Boot_Protect"]
    end
    
    subgraph "EEPROM Controller Registers"
        EEPROMCommand["EEPROM_Command"]
        EEPROMStatus["EEPROM_Status"]
        EEPROMAddress["EEPROM_Address"]
        EEPROMData["EEPROM_Data"]
    end
    
    subgraph "JTAG Layer"
        JTAGProbe["JTAGProbeInterface"]
        JTAG_IR["IR: RESET_TEST<br/>for emergency erase"]
        JTAG_DR["DR: Reset control bits<br/>VTR_POR, ME, POR_EN"]
    end
    
    MEC16xxInterface --> FlashOps
    MEC16xxInterface --> EEPROMOps
    MEC16xxInterface --> EmergencyErase
    
    FlashOps --> ARCDebugInterface
    EEPROMOps --> ARCDebugInterface
    EmergencyErase --> JTAGProbe
    
    ARCDebugInterface --> MemoryAccess
    ARCDebugInterface --> CPUControl
    
    MemoryAccess --> FlashCommand
    MemoryAccess --> FlashStatus
    MemoryAccess --> FlashAddress
    MemoryAccess --> FlashData
    MemoryAccess --> FlashConfig
    
    MemoryAccess --> EEPROMCommand
    MemoryAccess --> EEPROMStatus
    MemoryAccess --> EEPROMAddress
    MemoryAccess --> EEPROMData
    
    EmergencyErase --> JTAG_IR
    EmergencyErase --> JTAG_DR
```

**Sources:** [software/glasgow/applet/program/mec16xx/__init__.py:30-400]()

### MEC16xx Flash Controller Protocol

The MEC16xx has an integrated flash controller accessed via memory-mapped registers. The programming sequence:

1. **Halt CPU**: `await self.lower.set_halted(True)` to prevent firmware interference
2. **Enable flash access**: Write to `Flash_Config` register to enable `Reg_Ctl`
3. **Execute flash command**: Write to `Flash_Command` register
4. **Poll for completion**: Read `Flash_Status` until `Busy` bit clears
5. **Check errors**: Verify `Busy_Err`, `CMD_Err`, `Protect_Err` bits are clear

Flash controller commands implemented:

| Operation | Flash Mode | Register Sequence |
|-----------|-----------|-------------------|
| Read | `Flash_Mode_Read` | Set address → Set mode → Read data |
| Program | `Flash_Mode_Program` | Set mode → Write data (burst) → Wait |
| Erase | `Flash_Mode_Erase` | Set address → Set mode → Wait |
| Standby | `Flash_Mode_Standby` | Set mode (cleanup) |

The `MEC16xxInterface` includes workarounds for silicon bugs:
- **Read glitches**: Some reads return incorrect data; implement 3-way majority voting
- **Burst mode issues**: Avoid protected regions at end of flash to prevent errors

### Emergency Mass Erase Sequence

The emergency erase is a special JTAG sequence that erases both flash and EEPROM even if boot code is corrupted:

```python
async def emergency_mass_erase(self):
    tap_iface = self.lower.lower
    
    # Initialize POR bits (active-low)
    await tap_iface.write_ir(IR_RESET_TEST)
    dr_reset_test = DR_RESET_TEST(VTR_POR=1, VCC_POR=1)
    await tap_iface.write_dr(dr_reset_test.to_bits())
    
    # Enable POR control
    dr_reset_test.POR_EN = 1
    await tap_iface.write_dr(dr_reset_test.to_bits())
    
    # Trigger mass erase sequence
    dr_reset_test.VTR_POR = 0
    dr_reset_test.ME = 1
    dr_reset_test.VTR_POR = 1
    # ... continue sequence
```

This sequence manipulates power-on-reset control bits via JTAG to trigger the internal mass erase mechanism.

**Sources:** [software/glasgow/applet/program/mec16xx/__init__.py:54-110](), [software/glasgow/applet/program/mec16xx/__init__.py:155-298]()

## nRF24Lx1 SPI Programming

The nRF24Lx1 applet programs Nordic Semiconductor nRF24LE1/LU1+ RF microcontrollers via SPI in programming mode.

### nRF24Lx1 Programming Registers

```mermaid
graph LR
    subgraph "Host Commands"
        ReadFSR["Read FSR<br/>Flash Status"]
        ReadMainB["Read MAINB<br/>Main Block"]
        ReadInfoB["Read INFOB<br/>Info Block"]
        WriteProg["PROGRAM<br/>Write Flash"]
        EraseAll["ERASE ALL<br/>Chip Erase"]
        EraseMain["ERASE MAINB<br/>Main Erase"]
    end
    
    subgraph "SPI Commands (OP Codes)"
        CMD_WREN["WREN (0x06)<br/>Write Enable"]
        CMD_WRDI["WRDI (0x04)<br/>Write Disable"]
        CMD_RDSR["RDSR (0x05)<br/>Read Status"]
        CMD_PROGRAM["PROGRAM (0x02)"]
        CMD_ERASE["ERASE (0x52/0x62)"]
        CMD_READ["READ (0x03)"]
    end
    
    subgraph "Flash Status Register (FSR)"
        FSR_ENDEBUG["ENDEBUG (bit 7)<br/>Debug Enable"]
        FSR_STP["STP (bit 6)<br/>Enable NVM"]
        FSR_WEN["WEN (bit 5)<br/>Write Enable"]
        FSR_RDYN["RDYN (bit 4)<br/>Ready"]
        FSR_INFEN["INFEN (bit 3)<br/>InfoPage Access"]
    end
    
    ReadFSR --> CMD_RDSR
    ReadMainB --> CMD_READ
    ReadInfoB --> CMD_READ
    WriteProg --> CMD_PROGRAM
    EraseAll --> CMD_ERASE
    
    CMD_RDSR --> FSR_ENDEBUG
    CMD_RDSR --> FSR_STP
    CMD_RDSR --> FSR_WEN
    CMD_RDSR --> FSR_RDYN
    CMD_RDSR --> FSR_INFEN
```

**Sources:** [software/glasgow/applet/program/nrf24lx1/__init__.py:1-250]()

### nRF24Lx1 Memory Map

The nRF24Lx1 devices have different memory organizations depending on the variant:

| Device | Code Size | NV Data Size | Info Page Size |
|--------|-----------|--------------|----------------|
| nRF24LE1 | 16 KB (0x0000-0x3FFF) | 1 KB (0xFC00-0xFFFF) | 512 B (0x10000-0x101FF) |
| nRF24LU1p (16K) | 15 KB (0x0000-0x3BFF) | 1 KB (0x7C00-0x7FFF) | 512 B (0x10000-0x101FF) |
| nRF24LU1p (32K) | 31 KB (0x0000-0x7BFF) | 1 KB (0x7C00-0x7FFF) | 512 B (0x10000-0x101FF) |

Memory areas are defined in `_MemoryArea` namedtuples with SPI and memory address mappings.

### nRF24Lx1 Programming Sequence

The `ProgramNRF24Lx1Interface` implements the programming protocol:

1. **Enter programming mode**: Assert PROG pin, pulse RESET
   ```python
   async def reset_program(self):
       await self._device.write_register(self._addr_dut_prog, 1)
       await self._reset()
       await self.lower.delay_us(1500)
   ```

2. **Enable programming**: Set FSR bits
   ```python
   await self.write_enable()  # Set WEN bit
   await self.enable_nvm()    # Set STP bit
   ```

3. **Erase flash**: Chip erase or block erase
   ```python
   async def erase_mainb(self):
       await self._command([0x62])  # ERASE MAINB command
       await self._wait_ready()
   ```

4. **Program pages**: Write 512-byte pages
   ```python
   async def program(self, address, data):
       await self._command([0x02, (address >> 8) & 0xff, address & 0xff])
       for byte in data:
           await self._command([byte])
       await self._wait_ready()
   ```

5. **Exit programming mode**: Release PROG and RESET pins

The subtarget `ProgramNRF24Lx1Subtarget` manages the PROG and RESET control pins and enables the SPI bus only when PROG is asserted.

**Sources:** [software/glasgow/applet/program/nrf24lx1/__init__.py:78-450]()

## Comparison of Programming Methods

| Feature | AVR ISP | M16C Bootloader | MEC16xx JTAG | nRF24Lx1 SPI |
|---------|---------|-----------------|--------------|--------------|
| **Physical Interface** | SPI | UART/Sync Serial | JTAG (4-pin) | SPI |
| **Entry Method** | RESET + SPI enable | Boot pin + autobaud | JTAG halt | PROG + RESET pins |
| **Memory Access** | Command-based | Page read/write | MMIO registers | Command-based |
| **Erase Granularity** | Chip or page | Block (varies) | Page (2KB) | Chip or main block |
| **Verification** | Read-back | Checksum | Read-back | Read-back |
| **Special Features** | Fuse bits, lock bits | Multiple modes | Emergency erase, EEPROM | InfoPage access |
| **Typical Speed** | ~10 KB/s | ~5-20 KB/s | ~2-5 KB/s | ~8 KB/s |

**Sources:** [software/glasgow/applet/program/avr/spi/__init__.py](), [software/glasgow/applet/program/m16c/__init__.py](), [software/glasgow/applet/program/mec16xx/__init__.py](), [software/glasgow/applet/program/nrf24lx1/__init__.py]()

## CLI Usage Examples

Each applet provides similar CLI interfaces for common operations:

**AVR Programming:**
```bash
glasgow run program-avr-spi --voltage 5.0 --pin-reset 0 read-signature
glasgow run program-avr-spi --voltage 5.0 program-flash program.hex
```

**M16C Programming:**
```bash
glasgow run program-m16c --voltage 3.3 identify
glasgow run program-m16c --voltage 3.3 program-flash firmware.bin
```

**MEC16xx Programming:**
```bash
glasgow run program-mec16xx --voltage 1.8 read-flash -f dump.bin
glasgow run program-mec16xx --voltage 1.8 program-flash firmware.bin
glasgow run program-mec16xx --voltage 1.8 emergency-erase
```

**nRF24Lx1 Programming:**
```bash
glasgow run program-nrf24lx1 --voltage 3.3 read-flash -f dump.bin
glasgow run program-nrf24lx1 --voltage 3.3 program-flash program.bin
```

All applets support common operations: reading device info, dumping flash to file, programming from file, and verification.

**Sources:** [software/glasgow/applet/program/avr/spi/__init__.py:220-300](), [software/glasgow/applet/program/m16c/__init__.py:600-700](), [software/glasgow/applet/program/mec16xx/__init__.py:400-500](), [software/glasgow/applet/program/nrf24lx1/__init__.py:350-450]()

---

# Page: Debug Applets

# Debug Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/debug/arc/__init__.py](software/glasgow/applet/debug/arc/__init__.py)
- [software/glasgow/applet/debug/mips/__init__.py](software/glasgow/applet/debug/mips/__init__.py)
- [software/glasgow/applet/interface/jtag_probe/__init__.py](software/glasgow/applet/interface/jtag_probe/__init__.py)
- [software/glasgow/applet/interface/jtag_svf/__init__.py](software/glasgow/applet/interface/jtag_svf/__init__.py)
- [software/glasgow/applet/program/mec16xx/__init__.py](software/glasgow/applet/program/mec16xx/__init__.py)
- [software/glasgow/applet/program/xpla3/__init__.py](software/glasgow/applet/program/xpla3/__init__.py)

</details>



Debug applets provide processor debugging capabilities for ARM, MIPS, and ARC architectures via hardware debug interfaces (JTAG, SWD, EJTAG). These applets implement GDB Remote Serial Protocol servers, allowing standard debuggers like GDB to connect to and control target processors through Glasgow.

## Overview

Glasgow's debug applets bridge hardware debug interfaces (JTAG/SWD) with software debug protocols (GDB Remote), enabling:

- **Processor Control**: Halt, continue, single-step execution
- **Register Access**: Read/write CPU and coprocessor registers
- **Memory Operations**: Read/write physical and virtual memory
- **Breakpoint Management**: Hardware instruction/data breakpoints and software breakpoints
- **GDB Integration**: Full GDB Remote Serial Protocol implementation for native debugger support

Each debug applet consists of:
1. Low-level hardware interface (JTAG/SWD communication)
2. Debug architecture implementation (ARM CoreSight, MIPS EJTAG, ARC JTAG)
3. GDB Remote Protocol server
4. Processor-specific control logic

## Architecture

**Debug Applet Layering**

```mermaid
graph TD
    GDBClient["GDB Client"]
    GDBRemote["GDBRemote Abstract Base<br/>protocol/gdb_remote.py"]
    DebugApplet["Debug Applet<br/>DebugARCApplet<br/>DebugMIPSApplet"]
    DebugInterface["Debug Interface<br/>ARCDebugInterface<br/>EJTAGDebugInterface"]
    JTAGProbe["JTAG Probe<br/>JTAGProbeInterface<br/>BaseJTAGProbeInterface"]
    JTAGGateware["JTAG Gateware<br/>Controller<br/>JTAGProbeDriver"]
    Target["Target Processor<br/>ARC/MIPS/ARM"]
    
    GDBClient -->|"GDB Protocol<br/>TCP/Unix Socket"| GDBRemote
    GDBRemote -->|"target_*() methods"| DebugInterface
    DebugApplet -->|"contains"| DebugInterface
    DebugInterface -->|"JTAG commands"| JTAGProbe
    JTAGProbe -->|"USB pipes"| JTAGGateware
    JTAGGateware -->|"TCK/TMS/TDI/TDO"| Target
```

Debug applets inherit from `JTAGProbeApplet` to access JTAG hardware, then layer processor-specific debug logic and GDB protocol handling on top. The `GDBRemote` abstract base class defines the interface between GDB clients and target implementations.

Sources: [software/glasgow/applet/debug/arc/__init__.py:1-172](), [software/glasgow/applet/debug/mips/__init__.py:1-50](), [software/glasgow/applet/interface/jtag_probe/__init__.py:1-100]()

## Debug ARC Applet

The `DebugARCApplet` provides debugging support for ARC processors via JTAG. It uses the ARC JTAG interface to access processor memory, core registers, and auxiliary registers.

**ARC Debug Interface Components**

```mermaid
graph TD
    DebugARCApplet["DebugARCApplet<br/>applet/debug/arc"]
    ARCDebugInterface["ARCDebugInterface"]
    JTAGProbeInterface["JTAGProbeInterface<br/>TAP operations"]
    
    identify["identify()<br/>Read IDCODE"]
    read["read(address, space)<br/>memory/core/aux"]
    write["write(address, data, space)<br/>memory/core/aux"]
    is_halted["is_halted()"]
    force_halt["force_halt()"]
    set_halted["set_halted(halted)"]
    
    wait_txn["_wait_txn()<br/>Poll DR_STATUS"]
    
    DebugARCApplet -->|"creates"| ARCDebugInterface
    ARCDebugInterface -->|"uses"| JTAGProbeInterface
    ARCDebugInterface --> identify
    ARCDebugInterface --> read
    ARCDebugInterface --> write
    ARCDebugInterface --> is_halted
    ARCDebugInterface --> force_halt
    ARCDebugInterface --> set_halted
    read --> wait_txn
    write --> wait_txn
```

The ARC debug interface performs transactions by:
1. Writing address to `IR_ADDRESS` / `DR_ADDRESS`
2. Writing command to `IR_TXN_COMMAND` / `DR_TXN_COMMAND`
3. Pulsing TCK in Run-Test/Idle state (required by ARC JTAG)
4. Polling `IR_STATUS` / `DR_STATUS` until `RD` bit is set
5. Reading data from `IR_DATA` / `DR_DATA`

ARC JTAG requires that all transactions are initiated by a TCK pulse in Run-Test/Idle state.

Sources: [software/glasgow/applet/debug/arc/__init__.py:1-172]()

## Debug MIPS Applet

The `DebugMIPSApplet` implements MIPS EJTAG debugging with full GDB server support. It uses the PrAcc (Processor Access) mechanism to execute code on the target processor while halted.

**MIPS EJTAG Debug Architecture**

```mermaid
graph TD
    DebugMIPSApplet["DebugMIPSApplet<br/>applet/debug/mips"]
    EJTAGDebugInterface["EJTAGDebugInterface<br/>implements GDBRemote"]
    JTAGProbeInterface["JTAGProbeInterface"]
    
    subgraph "EJTAG Registers"
        IR_IMPCODE["IR_IMPCODE<br/>Device info"]
        IR_CONTROL["IR_CONTROL<br/>Debug control"]
        IR_ADDRESS["IR_ADDRESS<br/>PrAcc address"]
        IR_DATA["IR_DATA<br/>PrAcc data"]
    end
    
    subgraph "PrAcc Operations"
        exec_pracc["_exec_pracc()<br/>Execute code in DMSEG"]
        pracc_read_word["_pracc_read_word()"]
        pracc_write_word["_pracc_write_word()"]
        pracc_read_memory["_pracc_read_memory()"]
        pracc_write_memory["_pracc_write_memory()"]
        pracc_get_registers["_pracc_get_registers()"]
        pracc_set_registers["_pracc_set_registers()"]
    end
    
    subgraph "GDB Target Methods"
        target_stop["target_stop()"]
        target_continue["target_continue()"]
        target_single_step["target_single_step()"]
        target_set_software_breakpt["target_set_software_breakpt()"]
        target_set_instr_breakpt["target_set_instr_breakpt()"]
        target_read_memory["target_read_memory()"]
        target_write_memory["target_write_memory()"]
    end
    
    DebugMIPSApplet --> EJTAGDebugInterface
    EJTAGDebugInterface --> JTAGProbeInterface
    EJTAGDebugInterface --> IR_IMPCODE
    EJTAGDebugInterface --> IR_CONTROL
    EJTAGDebugInterface --> IR_ADDRESS
    EJTAGDebugInterface --> IR_DATA
    
    exec_pracc --> pracc_read_word
    exec_pracc --> pracc_write_word
    exec_pracc --> pracc_read_memory
    exec_pracc --> pracc_write_memory
    exec_pracc --> pracc_get_registers
    exec_pracc --> pracc_set_registers
    
    target_stop --> exec_pracc
    target_continue --> exec_pracc
    target_read_memory --> pracc_read_memory
    target_write_memory --> pracc_write_memory
```

**PrAcc (Processor Access) Mechanism**

The EJTAG PrAcc mechanism allows the debugger to execute arbitrary code on the target while in debug mode:

1. Target enters debug mode (halt)
2. Debugger writes code to DMSEG (0xFF200200) via JTAG
3. Target fetches instructions from DMSEG via PrAcc handshake:
   - Target asserts `PrAcc` in `DR_CONTROL`
   - Target presents address in `DR_ADDRESS`
   - Debugger provides instruction/data via `DR_DATA`
   - Debugger clears `PrAcc` to complete transaction
4. Code can access registers, memory, CP0 registers
5. Code branches back to start to suspend in debug mode

This mechanism enables all debug operations: reading/writing registers and memory, single-stepping, cache synchronization, etc.

Sources: [software/glasgow/applet/debug/mips/__init__.py:1-830]()

## Breakpoint Management

Debug applets support both software and hardware breakpoints with architecture-specific implementations.

**Software Breakpoints**

Software breakpoints replace instructions with trap instructions:

| Architecture | Trap Instruction | Saved Value |
|--------------|------------------|-------------|
| MIPS | `SDBBP` (0x0000003F) | Original 32-bit instruction |
| ARM | `BKPT` | Original instruction |
| ARC | Breakpoint instruction | Original instruction |

**Software Breakpoint Flow (MIPS Example)**

```mermaid
sequenceDiagram
    participant GDB
    participant EJTAGDebugInterface
    participant Target as "MIPS Processor"
    
    GDB->>EJTAGDebugInterface: target_set_software_breakpt(0x80001234)
    EJTAGDebugInterface->>Target: Read instruction at 0x80001234
    Target-->>EJTAGDebugInterface: 0x24020005 (addiu v0, zero, 5)
    EJTAGDebugInterface->>EJTAGDebugInterface: Save 0x24020005 in _softw_brkpts[0x80001234]
    EJTAGDebugInterface->>Target: Write SDBBP (0x0000003F) to 0x80001234
    EJTAGDebugInterface->>Target: Sync I-cache for 0x80001234
    EJTAGDebugInterface-->>GDB: OK
    
    Note over Target: Program continues, hits breakpoint
    Target->>EJTAGDebugInterface: SDBBP trap → debug mode
    
    GDB->>EJTAGDebugInterface: target_clear_software_breakpt(0x80001234)
    EJTAGDebugInterface->>Target: Write 0x24020005 to 0x80001234
    EJTAGDebugInterface->>Target: Sync I-cache for 0x80001234
    EJTAGDebugInterface->>EJTAGDebugInterface: Delete _softw_brkpts[0x80001234]
    EJTAGDebugInterface-->>GDB: OK
```

**Hardware Breakpoints (MIPS EJTAG)**

MIPS EJTAG provides instruction breakpoint registers in the DRSEG (Debug Register Segment):
- `DRSEG_IBS`: Breakpoint status (number of breakpoints available)
- `DRSEG_IBAn`: Breakpoint address registers
- `DRSEG_IBCn`: Breakpoint control registers
- `DRSEG_IBMn`: Breakpoint mask registers

Hardware breakpoints don't modify code, making them suitable for ROM or shared code.

Sources: [software/glasgow/applet/debug/mips/__init__.py:715-756]()

## Processor Control

Debug applets provide consistent processor control operations through the GDB Remote Protocol interface.

**Processor States**

```mermaid
stateDiagram-v2
    [*] --> Probe: Initial connection
    Probe --> Running: _probe() complete
    Running --> Interrupted: Debug interrupt
    Interrupted --> Stopped: Enter debug mode
    Stopped --> PrAcc: Execute code
    PrAcc --> Stopped: Code complete
    Stopped --> Running: Debug return
    Running --> [*]: Detach
```

**Control Operations (MIPS Example)**

| Operation | GDB Command | Implementation |
|-----------|-------------|----------------|
| Stop | Ctrl+C | `target_stop()` → `_ejtag_debug_interrupt()` → Assert `EjtagBrk` in `DR_CONTROL` |
| Continue | `c` | `target_continue()` → `_pracc_debug_return()` → Execute `DERET` instruction |
| Single Step | `s` | `target_single_step()` → Set `SSt` bit in `CP0_Debug` → `DERET` → Clear `SSt` |
| Get Registers | `g` | `target_get_registers()` → `_pracc_get_registers()` → Execute save sequence via PrAcc |
| Set Register | `P` | `target_set_register(n, val)` → `_pracc_set_gpr(n, val)` → Execute load sequence |

**Single-Step Implementation**

Single-stepping is implemented by setting the `SSt` (Single Step) bit in the `CP0_Debug` register before returning from debug mode:

1. Read `CP0_Debug` register
2. Set `SSt` bit (bit 8)
3. Write back `CP0_Debug`
4. Execute `DERET` to return to program execution
5. Processor executes one instruction
6. Processor automatically re-enters debug mode
7. Clear `SSt` bit

This mechanism is architecture-specific; not all MIPS processors support single-stepping (indicated by `NoSSt` bit in `CP0_Debug`).

Sources: [software/glasgow/applet/debug/mips/__init__.py:336-359](), [software/glasgow/applet/debug/mips/__init__.py:678-700]()

## GDB Server Integration

All debug applets implement the `GDBRemote` abstract base class to provide GDB server functionality. The applet's `run()` method typically calls `gdb_run()` to start the GDB server.

**GDB Remote Protocol Mapping**

| GDB Command | Method | Description |
|-------------|--------|-------------|
| `?` | - | Return last signal (S05 = SIGTRAP) |
| `g` | `target_get_registers()` | Read all registers as hex string |
| `G` | `target_set_registers()` | Write all registers from hex string |
| `p`*n* | `target_get_register(n)` | Read single register |
| `P`*n*`=`*val* | `target_set_register(n, val)` | Write single register |
| `m`*addr*`,`*len* | `target_read_memory(addr, len)` | Read memory |
| `M`*addr*`,`*len*`:data` | `target_write_memory(addr, data)` | Write memory |
| `Z0,`*addr*`,`*kind* | `target_set_software_breakpt()` | Set software breakpoint |
| `z0,`*addr*`,`*kind* | `target_clear_software_breakpt()` | Clear software breakpoint |
| `Z1,`*addr*`,`*kind* | `target_set_instr_breakpt()` | Set hardware breakpoint |
| `z1,`*addr*`,`*kind* | `target_clear_instr_breakpt()` | Clear hardware breakpoint |
| `c` | `target_continue()` | Continue execution |
| `s` | `target_single_step()` | Single step |
| `qSupported` | `target_features()` | Query supported features |
| `qXfer:features:read` | - | Send target XML description |

**Register Format**

Registers are returned as concatenated hex bytes in target byte order. For MIPS (big-endian, 32-bit):

```
Registers: $0-$31 (32 GPRs), sr (CP0.Status), lo, hi, bad (CP0.BadVAddr), cause (CP0.Cause), pc (CP0.DEPC)
Format: 38 words × 8 hex digits = 304 hex characters
Example: "00000000000000020000000000000000..." (152 bytes for 32-bit, 304 bytes for 64-bit)
```

Sources: [software/glasgow/applet/debug/mips/__init__.py:667-670](), [software/glasgow/applet/debug/mips/__init__.py:758-797]()

## Protocol Server Implementations

Glasgow provides server implementations for various protocols:

```mermaid
graph LR
    subgraph "Protocol Servers"
        NBDServer["NBDServer<br/>Network Block Device"]
        GDBServer["GDB Remote Server<br/>GDBRemote.gdb_run()"]
    end
    
    subgraph "Server Operations"
        Handshake["Protocol Handshake"]
        CommandLoop["Command Processing Loop"]
        DataTransfer["Data Transfer Operations"]
    end
    
    subgraph "Client Communication"
        ServerEndpoint2["ServerEndpoint<br/>Connection Management"]
        ProtocolFraming["Protocol Framing<br/>Message Parsing"]
    end
    
    NBDServer --> Handshake
    GDBServer --> Handshake
    Handshake --> CommandLoop
    CommandLoop --> DataTransfer
    
    NBDServer --> ServerEndpoint2
    GDBServer --> ServerEndpoint2
    ServerEndpoint2 --> ProtocolFraming
```

Sources: [software/glasgow/protocol/nbd.py:88-266](), [software/glasgow/protocol/gdb_remote.py:116-207]()

These protocol servers handle client connections, implement protocol-specific handshaking and command processing, and provide abstraction layers for accessing underlying hardware or emulated devices.

---

# Page: Sensor and Measurement Applets

# Sensor and Measurement Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/audio/yamaha_opx/__init__.py](software/glasgow/applet/audio/yamaha_opx/__init__.py)
- [software/glasgow/applet/audio/yamaha_opx/index.html](software/glasgow/applet/audio/yamaha_opx/index.html)
- [software/glasgow/applet/control/tps6598x/__init__.py](software/glasgow/applet/control/tps6598x/__init__.py)
- [software/glasgow/applet/interface/analyzer/__init__.py](software/glasgow/applet/interface/analyzer/__init__.py)
- [software/glasgow/applet/interface/i2c_target/__init__.py](software/glasgow/applet/interface/i2c_target/__init__.py)
- [software/glasgow/applet/interface/jtag_pinout/__init__.py](software/glasgow/applet/interface/jtag_pinout/__init__.py)
- [software/glasgow/applet/internal/benchmark/__init__.py](software/glasgow/applet/internal/benchmark/__init__.py)
- [software/glasgow/applet/internal/selftest/__init__.py](software/glasgow/applet/internal/selftest/__init__.py)
- [software/glasgow/applet/memory/_24x/__init__.py](software/glasgow/applet/memory/_24x/__init__.py)
- [software/glasgow/applet/memory/prom/__init__.py](software/glasgow/applet/memory/prom/__init__.py)
- [software/glasgow/applet/program/m16c/__init__.py](software/glasgow/applet/program/m16c/__init__.py)
- [software/glasgow/applet/program/stusb4500_nvm/__init__.py](software/glasgow/applet/program/stusb4500_nvm/__init__.py)
- [software/glasgow/applet/sensor/bmx280/__init__.py](software/glasgow/applet/sensor/bmx280/__init__.py)
- [software/glasgow/applet/sensor/ina260/__init__.py](software/glasgow/applet/sensor/ina260/__init__.py)
- [software/glasgow/applet/sensor/scd30/__init__.py](software/glasgow/applet/sensor/scd30/__init__.py)
- [software/glasgow/applet/sensor/sen5x/__init__.py](software/glasgow/applet/sensor/sen5x/__init__.py)
- [software/glasgow/database/jedec.py](software/glasgow/database/jedec.py)
- [software/glasgow/protocol/bsdl.py](software/glasgow/protocol/bsdl.py)

</details>



## Purpose and Scope

This page documents Glasgow's sensor and measurement applets, which enable reading environmental conditions and electrical parameters from external sensor devices. These applets communicate with sensor ICs over I²C to acquire measurements such as temperature, pressure, humidity, CO₂ concentration, air quality (particulate matter, VOC, NOx), and electrical power parameters (voltage, current, power).

For programming and memory operations, see [Memory Device Applets](#7). For general interface protocols, see [Interface Applets](#6).

---

## Overview

Sensor applets follow a consistent architecture pattern built on the I²C controller interface. Each applet consists of:

1. **Device-specific interface class** - Handles register access, data parsing, and CRC verification
2. **Measurement data structures** - Type-safe containers for sensor readings
3. **Applet class** - Integrates with Glasgow framework and provides CLI operations
4. **Data logging support** - Real-time streaming to CSV/JSON via `DataLogger`

```mermaid
graph TB
    subgraph "User Layer"
        CLI["glasgow CLI<br/>sensor-* commands"]
    end
    
    subgraph "Applet Layer"
        SCD30["SensorSCD30Applet"]
        BMx280["SensorBMx280Applet"]
        SEN5x["SensorSEN5xApplet"]
        INA260["SensorINA260Applet"]
    end
    
    subgraph "Interface Layer"
        SCD30Iface["SCD30I2CInterface"]
        BMx280Iface["BMx280Interface"]
        SEN5xIface["SEN5xI2CInterface"]
        INA260Iface["INA260I2CInterface"]
    end
    
    subgraph "Protocol Layer"
        I2CController["I2CControllerInterface"]
        DataLogger["DataLogger"]
    end
    
    subgraph "Hardware Layer"
        I2CGateware["I2C Gateware<br/>SCL/SDA"]
    end
    
    CLI --> SCD30
    CLI --> BMx280
    CLI --> SEN5x
    CLI --> INA260
    
    SCD30 --> SCD30Iface
    BMx280 --> BMx280Iface
    SEN5x --> SEN5xIface
    INA260 --> INA260Iface
    
    SCD30Iface --> I2CController
    BMx280Iface --> I2CController
    SEN5xIface --> I2CController
    INA260Iface --> I2CController
    
    SCD30 --> DataLogger
    BMx280 --> DataLogger
    SEN5x --> DataLogger
    INA260 --> DataLogger
    
    I2CController --> I2CGateware
    
    style I2CController fill:#ffe1e1
    style DataLogger fill:#e1ffe1
```

**Diagram: Sensor Applet Architecture**

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:1-321](), [software/glasgow/applet/sensor/bmx280/__init__.py:1-424](), [software/glasgow/applet/sensor/sen5x/__init__.py:1-210](), [software/glasgow/applet/sensor/ina260/__init__.py:1-150]()

---

## Environmental Sensor Applets

### SCD30 - CO₂, Humidity, and Temperature

The `SensorSCD30Applet` interfaces with Sensirion SCD30 NDIR CO₂ sensors to measure carbon dioxide concentration, relative humidity, and temperature.

#### Interface Class: `SCD30I2CInterface`

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `firmware_version()` | - | `tuple[int, int]` | Read firmware major/minor version |
| `start_measurement()` | `pressure_mbar: int \| None` | - | Begin continuous measurement with optional pressure compensation |
| `stop_measurement()` | - | - | Stop continuous measurement |
| `is_data_ready()` | - | `bool` | Check if new measurement is available |
| `read_measurement()` | - | `SCD30Measurement` | Read CO₂ (ppm), temperature (°C), humidity (%) |
| `set_measurement_interval()` | `interval_s: int` | - | Set measurement interval (2-1800 seconds) |
| `set_auto_self_calibration()` | `enabled: bool` | - | Enable/disable automatic baseline correction |
| `set_forced_calibration()` | `co2_ppm: int` | - | Force calibration to known CO₂ level (400-2000 ppm) |
| `set_temperature_offset()` | `temp_degC: float` | - | Set temperature offset for self-heating compensation |
| `set_altitude_compensation()` | `altitude_m: int` | - | Set altitude for pressure compensation |

**Measurement Data Structure:**

```python
@dataclass
class SCD30Measurement:
    co2_ppm: float      # CO₂ concentration in parts per million
    temp_degC: float    # Temperature in degrees Celsius
    rh_pct: float       # Relative humidity in percent
```

#### Protocol Details

The SCD30 uses I²C at address `0x61` with a maximum clock rate of 50 kHz (recommended) to 100 kHz. All multi-byte values are big-endian. Data integrity is protected by CRC-8 (polynomial 0x31, initial value 0xFF) on each 16-bit word.

```mermaid
sequenceDiagram
    participant Host as SCD30I2CInterface
    participant I2C as I²C Bus
    participant SCD30 as SCD30 Sensor
    
    Host->>I2C: Write [0x0010] (START_MEASURE)
    I2C->>SCD30: Command + Args
    
    loop Every measurement_interval
        Host->>I2C: Write [0x0202] (DATA_READY)
        I2C->>SCD30: Query
        SCD30->>I2C: [ready_flag]
        I2C->>Host: ready=True/False
        
        alt Data Ready
            Host->>I2C: Write [0x0300] (READ_MEASURE)
            I2C->>SCD30: Command
            SCD30->>I2C: [data[0:2], crc, data[2:4], crc, ...]
            I2C->>Host: 18 bytes (6 words with CRC)
            Host->>Host: Verify CRC, unpack floats
        end
    end
```

**Diagram: SCD30 Measurement Flow**

#### CLI Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| `calibrate` | View/modify calibration parameters | `glasgow run sensor-scd30 calibrate --auto-calibration` |
| `start` | Begin measurements | `glasgow run sensor-scd30 start 1013` |
| `stop` | Stop measurements | `glasgow run sensor-scd30 stop` |
| `measure` | Read one sample | `glasgow run sensor-scd30 measure` |
| `log` | Continuous logging to file | `glasgow run sensor-scd30 log --csv data.csv` |

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:47-321]()

---

### BMx280 - Pressure, Temperature, and Humidity

The `SensorBMx280Applet` supports Bosch BMP280 (pressure/temperature) and BME280 (adds humidity) environmental sensors with configurable oversampling and filtering.

#### Interface Class: `BMx280Interface`

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `identify()` | - | `"BMP280" \| "BME280"` | Read chip ID and determine model |
| `reset()` | - | - | Soft reset the sensor |
| `configure()` | Multiple options | - | Set oversampling, IIR filter, standby time |
| `measure_once()` | - | `BMx280Measurement` | Force single measurement |
| `read_measurement()` | - | `BMx280Measurement` | Read from sensor (must be in normal mode) |

**Configuration Parameters:**

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `mode` | `str` | `"sleep"`, `"force"`, `"normal"` | Operating mode |
| `osrs_temp` | `int` | `0, 1, 2, 4, 8, 16` | Temperature oversampling (0=skip) |
| `osrs_press` | `int` | `0, 1, 2, 4, 8, 16` | Pressure oversampling (0=skip) |
| `osrs_hum` | `int` | `0, 1, 2, 4, 8, 16` | Humidity oversampling (0=skip, BME280 only) |
| `filter` | `int` | `0, 2, 4, 8, 16` | IIR filter coefficient (0=off) |
| `t_standby` | `float` | `0.5ms` to `4s` | Standby time in normal mode |

**Measurement Data Structure:**

```python
@dataclass
class BMx280Measurement:
    press_pa: float      # Pressure in pascals
    temp_degC: float     # Temperature in degrees Celsius
    hum_pct: float | None  # Humidity in percent (BME280 only)
```

#### Compensation Algorithm

The BMx280 sensors store calibration parameters in non-volatile memory that must be read once and applied to raw ADC values. The compensation formulas use integer arithmetic for efficiency:

1. **Temperature compensation** produces `t_fine`, an intermediate value used by pressure and humidity
2. **Pressure compensation** requires `t_fine` from temperature
3. **Humidity compensation** (BME280 only) also requires `t_fine`

The interface handles all compensation internally, returning calibrated SI units.

```mermaid
graph LR
    subgraph "Sensor Registers"
        CAL["Calibration Data<br/>T1-T3, P1-P9, H1-H6"]
        RAW["Raw ADC Values<br/>press_adc, temp_adc, hum_adc"]
    end
    
    subgraph "Compensation Pipeline"
        TEMP["Temperature<br/>Compensation<br/>→ t_fine, temp_degC"]
        PRESS["Pressure<br/>Compensation<br/>→ press_pa"]
        HUM["Humidity<br/>Compensation<br/>→ hum_pct"]
    end
    
    CAL --> TEMP
    CAL --> PRESS
    CAL --> HUM
    RAW --> TEMP
    RAW --> PRESS
    RAW --> HUM
    
    TEMP -->|t_fine| PRESS
    TEMP -->|t_fine| HUM
```

**Diagram: BMx280 Compensation Pipeline**

Sources: [software/glasgow/applet/sensor/bmx280/__init__.py:155-424]()

---

### SEN5x - Multi-Parameter Air Quality Sensor

The `SensorSEN5xApplet` interfaces with Sensirion SEN5x all-in-one environmental nodes measuring particulate matter (PM1.0, PM2.5, PM4.0, PM10), VOC index, NOx index, humidity, and temperature.

#### Interface Class: `SEN5xI2CInterface`

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `product_name()` | - | `str` | Read product name (e.g., "SEN54", "SEN55") |
| `serial_number()` | - | `str` | Read unique serial number |
| `firmware_version()` | - | `int` | Read firmware version number |
| `start_measurement()` | - | - | Begin continuous measurement |
| `stop_measurement()` | - | - | Stop continuous measurement |
| `is_data_ready()` | - | `bool` | Check if new measurement is available |
| `read_measurement()` | - | `SEN5xMeasurement` | Read all sensor values |

**Measurement Data Structure:**

```python
@dataclass
class SEN5xMeasurement:
    pm1_0: float       # PM1.0 in µg/m³
    pm2_5: float       # PM2.5 in µg/m³
    pm4_0: float       # PM4.0 in µg/m³
    pm10: float        # PM10 in µg/m³
    rh_pct: float      # Relative humidity in %
    temp_degC: float   # Temperature in °C
    voc_index: float   # VOC index (1-500, 100=typical)
    nox_index: float   # NOx index (1-500, 100=typical)
```

#### Protocol Details

The SEN5x uses I²C at address `0x69` with CRC-8 verification identical to SCD30. Commands require a 20ms delay before reading results. Measurements are provided as scaled integers that the interface converts to floating-point SI units.

| Measurement | Raw Type | Scale Factor | Final Unit |
|-------------|----------|--------------|------------|
| PM values | `uint16` | ÷10 | µg/m³ |
| Humidity | `int16` | ÷100 | % |
| Temperature | `int16` | ÷200 | °C |
| VOC/NOx Index | `int16` | ÷10 | index value |

Sources: [software/glasgow/applet/sensor/sen5x/__init__.py:49-210]()

---

## Power Measurement Applet

### INA260 - Precision Power Monitor

The `SensorINA260Applet` interfaces with Texas Instruments INA260 current/power monitors, which integrate a shunt resistor to measure voltage, current, and power with high accuracy.

#### Interface Class: `INA260I2CInterface`

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `identify()` | - | - | Verify vendor ID (0x5449) and product ID (0x2270) |
| `get_voltage()` | - | `float` | Read bus voltage in volts |
| `get_current()` | - | `float` | Read current in amperes (can be negative) |
| `get_power()` | - | `float` | Read power in watts |

**Register Map:**

| Register | Address | Type | Resolution | Range |
|----------|---------|------|------------|-------|
| `REG_VOLTAGE` | `0x02` | `uint16` | 1.25 mV/LSB | 0-40.96 V |
| `REG_CURRENT` | `0x01` | `int16` | 1.25 mA/LSB | ±20.48 A |
| `REG_POWER` | `0x03` | `uint16` | 10 mW/LSB | 0-419.4 W |

#### Hardware Considerations

The INA260 includes an internal 2 mΩ shunt resistor and measures both bus voltage and voltage across the shunt. Current is derived from shunt voltage, and power is calculated as V×I by the device. The I²C address is configurable via A0/A1 pins (default `0x40`, range `0x40-0x4F`).

```mermaid
graph LR
    VIN["V+ Input"]
    INA260["INA260<br/>Internal 2mΩ Shunt"]
    VOUT["V+ Output<br/>(to load)"]
    I2C["I²C Interface<br/>SCL/SDA"]
    
    VIN --> INA260
    INA260 --> VOUT
    INA260 --> I2C
    
    INA260 -.->|Measures| VBUS["Bus Voltage"]
    INA260 -.->|Measures| VSHUNT["Shunt Voltage"]
    INA260 -.->|Calculates| CURRENT["Current = V_shunt / 2mΩ"]
    INA260 -.->|Calculates| POWER["Power = V_bus × I"]
```

**Diagram: INA260 Measurement Topology**

Sources: [software/glasgow/applet/sensor/ina260/__init__.py:1-150]()

---

## Data Logging

All sensor applets integrate with the `DataLogger` utility to support continuous measurement streaming to CSV or JSON files with automatic error handling and timestamp generation.

### DataLogger Integration Pattern

```python
# From sensor applet run() method:
data_logger = await DataLogger(self.logger, args, 
    field_names=dict(co2="CO₂(ppm)", t="T(°C)", rh="RH(%)"))

while True:
    try:
        sample = await sensor_iface.read_measurement()
        fields = dict(co2=sample.co2_ppm, t=sample.temp_degC, rh=sample.rh_pct)
        await data_logger.report_data(fields)
    except SensorError as error:
        await data_logger.report_error(str(error), exception=error)
```

### Common CLI Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--csv FILE` | File path | Write CSV format with header row |
| `--json FILE` | File path | Write JSON format (one object per line) |
| `--timestamp` | Flag | Include timestamp column (ISO 8601 format) |
| `--interval SECONDS` | Float | Override default measurement interval |

**Example CSV Output (SCD30):**

```
timestamp,CO₂(ppm),T(°C),RH(%)
2024-01-15T10:30:00.123Z,412.5,22.3,45.2
2024-01-15T10:30:02.456Z,413.1,22.4,45.1
```

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:295-316](), [software/glasgow/applet/sensor/bmx280/__init__.py:401-424](), [software/glasgow/applet/sensor/sen5x/__init__.py:183-210]()

---

## I²C Interface Details

All sensor applets use `I2CControllerInterface` from [Interface Applets](#6.2) as their communication layer. Key configuration parameters:

| Parameter | Typical Value | Notes |
|-----------|---------------|-------|
| Clock Frequency | 50-400 kHz | SCD30 requires ≤100 kHz, others support 400 kHz |
| Clock Stretching | Supported | Required by SCD30, optional for others |
| Pull-ups | External required | Typically 4.7kΩ to 10kΩ |
| Voltage Level | 1.8V - 5V | Configure via `--voltage` argument |

### Sensor I²C Addresses

| Sensor | Default Address | Configurable | Address Range |
|--------|----------------|--------------|---------------|
| SCD30 | `0x61` | No | Fixed |
| BMP280 | `0x76` or `0x77` | Via SDO pin | 2 options |
| BME280 | `0x76` or `0x77` | Via SDO pin | 2 options |
| SEN5x | `0x69` | No | Fixed |
| INA260 | `0x40` | Via A0/A1 pins | `0x40-0x4F` (16 options) |

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:47-51](), [software/glasgow/applet/sensor/ina260/__init__.py:11-36]()

---

## Error Handling

Each sensor applet defines a specific exception class derived from `GlasgowAppletError`:

| Exception Class | Raised By | Common Causes |
|----------------|-----------|---------------|
| `SCD30Error` | `SCD30I2CInterface` | CRC failure, timeout, invalid command |
| `BMx280Error` | `BMx280Interface` | Wrong chip ID, I²C NACK |
| `SEN5xError` | `SEN5xI2CInterface` | CRC failure, invalid product |
| `INA260Error` | `INA260I2CInterface` | Wrong vendor/product ID, I²C NACK |

### CRC Verification

SCD30 and SEN5x use CRC-8 with polynomial 0x31 (NRSC-5), initial value 0xFF, no final XOR. The verification is automatic in the interface classes:

```python
# From SCD30I2CInterface._read_raw():
for index, (chunk, crc) in enumerate(struct.iter_unpack(">2sB", crc_data)):
    if self._crc(chunk) != crc:
        raise SCD30Error(f"CRC failed on word {index}")
```

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:59-71](), [software/glasgow/applet/sensor/sen5x/__init__.py:61-76]()

---

## Typical Usage Workflows

### Environmental Monitoring Station

```bash
# Configure CO₂ sensor with altitude compensation
glasgow run sensor-scd30 calibrate --altitude-compensation 100

# Start measurement with ambient pressure compensation (1013 mbar)
glasgow run sensor-scd30 start 1013

# Log data continuously
glasgow run sensor-scd30 log --csv environment.csv --timestamp
```

### Power Supply Characterization

```bash
# Monitor power consumption in real-time
glasgow run sensor-ina260 log --csv power.csv --timestamp

# Output columns: timestamp, voltage(V), current(A), power(W)
```

### Air Quality Monitoring

```bash
# Start SEN5x measurement
glasgow run sensor-sen5x start

# Log all parameters (PM, VOC, NOx, RH, T)
glasgow run sensor-sen5x log --json airquality.json
```

Sources: [software/glasgow/applet/sensor/scd30/__init__.py:253-316](), [software/glasgow/applet/sensor/ina260/__init__.py:102-150](), [software/glasgow/applet/sensor/sen5x/__init__.py:161-210]()

---

# Page: Display, Audio, and Video Applets

# Display, Audio, and Video Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/audio/yamaha_opx/__init__.py](software/glasgow/applet/audio/yamaha_opx/__init__.py)
- [software/glasgow/applet/audio/yamaha_opx/index.html](software/glasgow/applet/audio/yamaha_opx/index.html)
- [software/glasgow/applet/display/hd44780/__init__.py](software/glasgow/applet/display/hd44780/__init__.py)
- [software/glasgow/applet/interface/jtag_pinout/__init__.py](software/glasgow/applet/interface/jtag_pinout/__init__.py)
- [software/glasgow/applet/interface/ps2_host/__init__.py](software/glasgow/applet/interface/ps2_host/__init__.py)
- [software/glasgow/applet/interface/sbw_probe/__init__.py](software/glasgow/applet/interface/sbw_probe/__init__.py)
- [software/glasgow/applet/internal/benchmark/__init__.py](software/glasgow/applet/internal/benchmark/__init__.py)
- [software/glasgow/applet/internal/selftest/__init__.py](software/glasgow/applet/internal/selftest/__init__.py)
- [software/glasgow/applet/memory/floppy/__init__.py](software/glasgow/applet/memory/floppy/__init__.py)
- [software/glasgow/applet/memory/floppy/mfm.py](software/glasgow/applet/memory/floppy/mfm.py)
- [software/glasgow/applet/memory/onfi/__init__.py](software/glasgow/applet/memory/onfi/__init__.py)
- [software/glasgow/applet/memory/prom/__init__.py](software/glasgow/applet/memory/prom/__init__.py)
- [software/glasgow/applet/program/m16c/__init__.py](software/glasgow/applet/program/m16c/__init__.py)
- [software/glasgow/applet/sensor/hx711/__init__.py](software/glasgow/applet/sensor/hx711/__init__.py)
- [software/glasgow/applet/sensor/mouse_ps2/__init__.py](software/glasgow/applet/sensor/mouse_ps2/__init__.py)
- [software/glasgow/applet/video/hub75_output/__init__.py](software/glasgow/applet/video/hub75_output/__init__.py)
- [software/glasgow/applet/video/rgb_input/__init__.py](software/glasgow/applet/video/rgb_input/__init__.py)
- [software/glasgow/database/jedec.py](software/glasgow/database/jedec.py)
- [software/glasgow/protocol/bsdl.py](software/glasgow/protocol/bsdl.py)

</details>



## Overview

This page documents Glasgow applets for controlling displays, synthesizing audio, and capturing/generating video signals. These applets interface with character LCDs, e-paper displays, LED matrices, retro audio synthesizers, and video capture hardware. They demonstrate Glasgow's capability to handle real-time multimedia data streams and complex timing-sensitive protocols.

For general protocol interface applets (UART, SPI, I2C, etc.), see [Interface Applets](#6). For sensor data acquisition, see [Sensor and Measurement Applets](#10).

The display, audio, and video applets share common architectural patterns:
- **Gateware subtargets** handle real-time signal generation and capture
- **Host interfaces** provide Python APIs for control and data streaming  
- **Format conversion** between hardware protocols and standard formats (VGM, image files, etc.)
- **Web interfaces** for interactive use cases (audio playback)

## Applet Categories

The following applets are implemented in this category:

| Category | Applet | Hardware | Key Features |
|----------|---------|----------|--------------|
| Display | HD44780 | Character LCD | Asynchronous parallel bus, 4/8-bit modes |
| Display | PDI | E-paper display | SPI-based update protocol |
| Audio | Yamaha OPx | FM synthesizers | VGM playback, multiple chip support |
| Video | HUB75 | LED matrices | Row-scanning output, pattern generation |
| Video | RGB Input | Parallel RGB | Frame capture, synchronization |
| Video | WS2812 | Addressable LEDs | Serial RGB protocol |
| Video | VGA | Analog video | Not documented here |

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:137-156](), [software/glasgow/applet/display/hd44780/__init__.py:1-10](), [software/glasgow/applet/video/hub75_output/__init__.py:1-7](), [software/glasgow/applet/video/rgb_input/__init__.py:1-8]()

---

## Display Applets

### HD44780 Character LCD Driver

The HD44780 applet interfaces with character LCD modules using the ubiquitous Hitachi HD44780 controller. These displays are found in embedded systems, test equipment, and hobbyist projects.

#### Hardware Interface

The HD44780 uses an asynchronous parallel interface with the following signals:

```mermaid
graph LR
    subgraph "Glasgow I/O"
        RS["RS (Register Select)"]
        RW["RW (Read/Write)"]
        E["E (Enable)"]
        D["D[3:0] or D[7:0]<br/>(Data Bus)"]
    end
    
    subgraph "HD44780 Controller"
        RegDec["Register Decoder"]
        BusyFlag["Busy Flag<br/>Logic"]
        DDRAM["DDRAM<br/>(Display Data)"]
        CGRAM["CGRAM<br/>(Custom Chars)"]
    end
    
    RS --> RegDec
    RW --> RegDec
    E --> RegDec
    D <--> RegDec
    
    RegDec --> BusyFlag
    RegDec --> DDRAM
    RegDec --> CGRAM
```

**HD44780 Signal Protocol**
- **RS=0**: Command register access
- **RS=1**: Data register access
- **RW=0**: Write operation
- **RW=1**: Read operation (busy flag polling)
- **E**: Active-high strobe (data valid on falling edge)

Sources: [software/glasgow/applet/display/hd44780/__init__.py:1-10]()

#### Gateware Architecture

```mermaid
graph TB
    subgraph "HD44780Subtarget"
        FSM["Command FSM"]
        OutFIFO["OUT FIFO<br/>(Commands from Host)"]
        InFIFO["IN FIFO<br/>(Responses to Host)"]
        
        Timers["Timing Counters<br/>rx_setup_cyc<br/>e_pulse_cyc<br/>e_hold_cyc"]
        
        BusLogic["Bus Control Logic"]
    end
    
    subgraph "I/O Buffers"
        RSBuf["io.Buffer RS"]
        RWBuf["io.Buffer RW"]
        EBuf["io.Buffer E"]
        DBuf["io.Buffer D (bidir)"]
    end
    
    OutFIFO --> FSM
    FSM --> InFIFO
    FSM --> Timers
    FSM --> BusLogic
    
    BusLogic --> RSBuf
    BusLogic --> RWBuf
    BusLogic --> EBuf
    BusLogic <--> DBuf
```

**Key Gateware Components**:
- `HD44780Subtarget` [61-136](): Main gateware module with FSM
- Timing parameters [80-85](): `rx_setup_cyc` (60ns), `e_pulse_cyc` (500ns), `e_hold_cyc` (10ns)
- Transfer modes [21-31](): `XFER_COMMAND`, `XFER_WRITE`, `XFER_READ`, `XFER_POLL`, `XFER_INIT`
- Busy flag polling [105-133](): Monitors BF bit on falling E edge

The FSM implements the complete HD44780 bus protocol:
1. **RECV-COMMAND**: Reads transfer type from OUT FIFO
2. **WAIT**: Implements required setup/hold delays
3. **WRITE-BYTE-HI/LO**: Writes data in 4-bit mode nibbles
4. **READ-BYTE**: Polls busy flag or reads data
5. **SEND-BYTE**: Returns read data to IN FIFO

Sources: [software/glasgow/applet/display/hd44780/__init__.py:61-136]()

#### Host Interface API

```mermaid
graph LR
    subgraph "HD44780Interface"
        Init["__init__"]
        Write["write"]
        Read["read"]
        Clear["clear"]
        Home["home"]
        Print["print"]
    end
    
    subgraph "Command Methods"
        SetCursorPos["set_cursor_pos"]
        SetCursorVisible["set_cursor_visible"]
        SetDisplayVisible["set_display_visible"]
        DefineChar["define_char"]
    end
    
    Init --> Write
    Write --> Read
    
    Clear --> Write
    Home --> Write
    Print --> Write
    SetCursorPos --> Write
    SetCursorVisible --> Write
    SetDisplayVisible --> Write
    DefineChar --> Write
```

**Key Interface Methods**:
- `write(data, rs)` [141-150](): Low-level write with register select
- `read(rs)` [152-159](): Low-level read with busy flag handling
- `clear()` [161-163](): Clear display command
- `home()` [165-167](): Move cursor to home position
- `set_cursor_pos(x, y)` [177-186](): Position cursor at (x,y)
- `print(s)` [206-209](): Write string to display
- `define_char(index, data)` [235-244](): Program custom characters

The interface supports both 4-bit and 8-bit modes, 1-line and 2-line displays, and 5x8 or 5x10 character fonts.

Sources: [software/glasgow/applet/display/hd44780/__init__.py:139-254]()

#### Applet Commands

The `DisplayHD44780Applet` provides CLI commands:

| Command | Description |
|---------|-------------|
| `print` | Display text string |
| `input` | Interactive text input |
| `stress` | Stress test display updates |
| `custom-char` | Define custom character glyphs |

Sources: [software/glasgow/applet/display/hd44780/__init__.py:257-425]()

---

## Audio Applets

### Yamaha OPx FM Synthesizer

The Yamaha OPx applet interfaces with vintage FM synthesis chips used in sound cards, arcade machines, and synthesizers. It supports multiple Yamaha OPL/OPM chip families and plays VGM (Video Game Music) files.

#### Supported Chips

| Chip | Name | Channels | Features |
|------|------|----------|----------|
| YM3526 | OPL | 1 (mono) | 9 channels, 2 operators |
| YM3812 | OPL2 | 1 (mono) | 9 channels, waveform select |
| YMF262 | OPL3 | 2 (stereo) | 18 channels, 4 operators |
| YM2151 | OPM | 2 (stereo) | 8 channels, LFO |

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:595-767]()

#### Hardware Architecture

```mermaid
graph TB
    subgraph "YamahaOPxSubtarget"
        CPUFSM["CPU Bus FSM"]
        DACFSM["DAC Capture FSM"]
        
        OutFIFO["OUT FIFO<br/>(Commands)"]
        InFIFO["IN FIFO<br/>(Audio Samples)"]
    end
    
    subgraph "YamahaCPUBus"
        ClkGen["Clock Generator<br/>(master_cyc)"]
        ABuf["Address Buffer<br/>(A[1:0])"]
        DBuf["Data Buffer (bidir)<br/>(D[7:0])"]
        RDBuf["~RD Buffer"]
        WRBuf["~WR Buffer"]
        CSBuf["~CS Buffer"]
        ICBuf["~IC Buffer (reset)"]
    end
    
    subgraph "YamahaDACBus"
        SYFF["FFSynchronizer<br/>(clk_sy)"]
        SHFF["FFSynchronizer<br/>(sh)"]
        MOFF["FFSynchronizer<br/>(mo)"]
        
        Decoder["Sample Decoder<br/>(13-bit float → 16-bit)"]
    end
    
    subgraph "Yamaha Chip"
        Registers["Register File<br/>(Bucket Brigade)"]
        Operators["Operator Engine"]
        DACOut["Serial DAC<br/>(YM3014B)"]
    end
    
    OutFIFO --> CPUFSM
    CPUFSM --> ClkGen
    CPUFSM --> ABuf
    CPUFSM --> DBuf
    CPUFSM --> RDBuf
    CPUFSM --> WRBuf
    CPUFSM --> CSBuf
    CPUFSM --> ICBuf
    
    ClkGen --> Registers
    ABuf --> Registers
    DBuf --> Registers
    RDBuf --> Registers
    WRBuf --> Registers
    
    Registers --> Operators
    Operators --> DACOut
    
    DACOut --> SYFF
    DACOut --> SHFF
    DACOut --> MOFF
    
    SYFF --> DACFSM
    SHFF --> DACFSM
    MOFF --> DACFSM
    DACFSM --> Decoder
    Decoder --> InFIFO
```

**CPU Bus Protocol** [158-209]():
- **A[1:0]**: Address lines (selects register address/data)
- **D[7:0]**: Bidirectional data bus
- **~RD/~WR**: Active-low read/write strobes
- **~CS**: Active-low chip select
- **clk_m**: Master clock (3.58 MHz typical)

**DAC Bus Protocol** [211-248]():
- **clk_sy**: Sample clock (49.7 kHz for OPL2)
- **sh**: Sample-and-hold strobe (marks sample boundaries)
- **mo**: Serial data output (LSB first)
- Format: 13-bit floating point (3-bit exponent, 9-bit mantissa, 1-bit sign)

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:158-248](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:257-390]()

#### Sample Format and Decoding

The Yamaha DAC uses a proprietary 13-bit floating-point format transmitted serially:

```
Bit Position:  15 14 13 12 11 10  9  8  7  6  5  4  3  2  1  0
Format:        E2 E1 E0  S M8 M7 M6 M5 M4 M3 M2 M1 M0  0  0  0
               └─Exp─┘  │ └────────Mantissa────────┘  └─Pad──┘
                        └── Sign
```

The decoder [580-593]() converts this to unsigned 16-bit PCM:
```python
V = {S, {{7{~S}}, M, 7'b0000000}[E+:15]}
```

This format provides 16-bit dynamic range with only 13 bits transmitted per sample.

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:26-46](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:573-593]()

#### Register Timing and Latency

Yamaha chips implement register files as shift registers (bucket brigade devices) rather than multiport RAM. This introduces write latency:

| Chip | Address Latency | Data Latency | Sample Period |
|------|----------------|--------------|---------------|
| OPL/OPL2 | 12 master clocks | 84 master clocks | 72 master clocks |
| OPL3 | 144 master clocks | 144 master clocks | 288 master clocks |
| OPM | 12 master clocks | 68 master clocks | 64 master clocks |

The `write_register()` method [495-518]() accounts for this latency using instant write mode: earlier writes "borrow" time from later delays, compensating for the physical write duration.

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:75-95](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:495-518](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:605-743]()

#### VGM File Playback

```mermaid
graph TB
    subgraph "VGM File Format"
        Header["VGM Header<br/>(Clock Rates)"]
        Commands["Command Stream"]
        Wait["Wait Commands"]
    end
    
    subgraph "YamahaVGMStreamPlayer"
        Reader["VGMStreamReader"]
        Player["Command Parser"]
        Recorder["Sample Recorder"]
    end
    
    subgraph "YamahaOPxInterface"
        WriteReg["write_register"]
        WaitClk["wait_clocks"]
        ReadSamples["read_samples"]
    end
    
    subgraph "Web Interface"
        HTTP["HTTP Server"]
        WebSocket["WebSocket Streams"]
        Queue["Sample Queue"]
    end
    
    Header --> Reader
    Commands --> Player
    Wait --> Player
    
    Reader --> Player
    Player --> WriteReg
    Player --> WaitClk
    Player --> Recorder
    
    Recorder --> ReadSamples
    ReadSamples --> Queue
    Queue --> WebSocket
    WebSocket --> HTTP
```

The VGM player [769-818]() implements:
- **Command dispatch**: Routes chip-specific writes (ym2151_write, ym3812_write, etc.)
- **Timing compensation**: Adjusts VGM delays for physical write latency
- **Sample recording**: Captures audio output during playback
- **Web streaming**: Serves audio via WebSocket to browser clients

The web interface [820-1030]() provides:
- HTML5 audio player interface
- VGM file upload (local files or URLs)
- Real-time streaming with queue management
- Chip compatibility detection

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:769-818](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:820-1030]()

#### Chip Compatibility and Feature Levels

The OPx interface hierarchy provides chip-specific features:

```mermaid
graph TB
    Base["YamahaOPxInterface<br/>(Abstract Base)"]
    
    OPL["YamahaOPLInterface<br/>(YM3526)"]
    OPL2["YamahaOPL2Interface<br/>(YM3812)"]
    OPL3["YamahaOPL3Interface<br/>(YMF262)"]
    OPM["YamahaOPMInterface<br/>(YM2151)"]
    
    Base --> OPL
    OPL --> OPL2
    OPL2 --> OPL3
    Base --> OPM
    
    OPL -.->|"Feature Level 1"| OPLReg["Basic OPL Registers"]
    OPL2 -.->|"Feature Level 2"| WaveSelect["Waveform Select<br/>(0xE0-0xF5)"]
    OPL3 -.->|"Feature Level 3"| Stereo["4-Op Mode<br/>OPL3 Registers"]
```

Feature levels [441-487]():
- **Level 1**: Basic OPL functionality
- **Level 2**: OPL2 waveform selection (register 0x01 bit 5)
- **Level 3**: OPL3 stereo and 4-operator modes (register 0x105 bit 0)

The interface automatically enables higher feature levels when detecting their use, and can reset chips to baseline compatibility modes.

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:392-551](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:595-767]()

---

## Video Applets

### HUB75 LED Matrix Output

The HUB75 applet drives LED matrix panels using the common HUB75 protocol. These panels are used in large displays, scoreboards, and video walls.

#### HUB75 Protocol

```mermaid
graph LR
    subgraph "HUB75 Signals"
        RGB1["RGB1[2:0]<br/>(Top Half)"]
        RGB2["RGB2[2:0]<br/>(Bottom Half)"]
        ADDR["ADDR[n:0]<br/>(Row Select)"]
        CLK["CLK<br/>(Shift Clock)"]
        LAT["LAT<br/>(Latch)"]
        OE["~OE<br/>(Output Enable)"]
    end
    
    subgraph "LED Panel"
        ShiftReg["Shift Registers<br/>(per row)"]
        RowDec["Row Decoder"]
        LEDArray["LED Array<br/>(multiplexed)"]
    end
    
    RGB1 --> ShiftReg
    RGB2 --> ShiftReg
    CLK --> ShiftReg
    LAT --> ShiftReg
    ADDR --> RowDec
    OE --> LEDArray
    
    ShiftReg --> LEDArray
    RowDec --> LEDArray
```

**Scanning Sequence**:
1. Select row with ADDR lines
2. Shift pixel data for top/bottom halves via RGB1/RGB2
3. Clock data into shift registers with CLK
4. Latch data with LAT strobe
5. Enable output with ~OE
6. Repeat for next row

Sources: [software/glasgow/applet/video/hub75_output/__init__.py:8-38]()

#### Gateware Implementation

```mermaid
graph TB
    subgraph "VideoHub75OutputSubtarget"
        FSM["Output FSM"]
        PixGen["Pixel Generator<br/>(Test Pattern)"]
        Counter["Column Counter"]
        RowReg["Row Register"]
    end
    
    subgraph "VideoHub75Output"
        RGB1Buf["RGB1 Buffer"]
        RGB2Buf["RGB2 Buffer"]
        AddrBuf["Addr Buffer"]
        ClkBuf["Clk Buffer"]
        LatBuf["Lat Buffer"]
        OEBuf["~OE Buffer"]
    end
    
    FSM --> Counter
    FSM --> RowReg
    Counter --> PixGen
    RowReg --> PixGen
    PixGen --> FSM
    
    FSM --> RGB1Buf
    FSM --> RGB2Buf
    FSM --> AddrBuf
    FSM --> ClkBuf
    FSM --> LatBuf
    FSM --> OEBuf
```

**FSM States** [68-140]():
1. **ROW-SHIFT**: Shift pixel data for entire row
2. **ROW-LATCH**: Latch data into display
3. **ROW-BLANK**: Disable output during row change
4. **ROW-EXPOSE**: Enable output for timed exposure
5. **FRAME-BLANK**: Frame blanking interval

The built-in test pattern generator [50-51]() creates a gradient based on X and Y coordinates.

Sources: [software/glasgow/applet/video/hub75_output/__init__.py:41-142]()

### RGB Video Input

The RGB input applet captures parallel RGB video with an external pixel clock. It's useful for capturing retro computer video output or custom video sources.

#### Input Interface

```mermaid
graph LR
    subgraph "Video Source"
        RGBOUT["R[4:0], G[4:0], B[4:0]<br/>(15-bit RGB)"]
        DCKOUT["DCK<br/>(Pixel Clock)"]
    end
    
    subgraph "VideoRGBInputSubtarget"
        FFSync["FFSynchronizer<br/>(CDC)"]
        EdgeDet["Edge Detector<br/>(DCK)"]
        CaptureFSM["Capture FSM"]
        FrameBuf["Frame Buffer"]
    end
    
    subgraph "Host"
        InFIFO["IN FIFO"]
        ImageFile["PNG/Raw File"]
    end
    
    RGBOUT --> FFSync
    DCKOUT --> FFSync
    FFSync --> EdgeDet
    EdgeDet --> CaptureFSM
    FFSync --> CaptureFSM
    CaptureFSM --> FrameBuf
    FrameBuf --> InFIFO
    InFIFO --> ImageFile
```

**Capture Process** [69-120]():
1. **CAPTURE-ROW**: Capture pixels on DCK rising edges
2. Count rows and columns
3. Send complete frames to host
4. Track frame numbers and overflow conditions

The applet supports configurable resolution and vertical blanking intervals. Output can be saved as PNG or raw RGB files.

Sources: [software/glasgow/applet/video/rgb_input/__init__.py:10-122]()

#### Image Format Conversion

The applet interface [147-220]() provides:
- **Pillow integration**: Convert captured frames to PNG using PIL
- **Raw output**: Save 15-bit RGB555 data directly
- **Frame streaming**: Continuous capture mode
- **Overflow detection**: Alerts on FIFO overrun

Example usage pattern:
```python
# Capture single frame
frame_data = await iface.capture_frame()

# Convert to image
from PIL import Image
img = Image.frombytes('RGB', (width, height), frame_data)
img.save('output.png')
```

Sources: [software/glasgow/applet/video/rgb_input/__init__.py:125-220]()

---

## Common Patterns

### Timing-Critical Gateware

All display, audio, and video applets share timing-critical gateware patterns:

1. **Clock Domain Crossing**: FFSynchronizer for external signals
2. **Precise Timing**: Counters for protocol timing (setup, hold, pulse widths)
3. **FSM-Based Control**: State machines for protocol sequences
4. **FIFO Buffering**: Decouple host and hardware timing

### Data Streaming Architecture

```mermaid
graph TB
    Host["Python Host"]
    OutFIFO["OUT FIFO<br/>(Commands)"]
    InFIFO["IN FIFO<br/>(Data)"]
    Gateware["Gateware FSM"]
    Hardware["External Hardware"]
    
    Host -->|"write()"| OutFIFO
    OutFIFO -->|"r_data, r_rdy"| Gateware
    Gateware -->|"w_data, w_en"| InFIFO
    InFIFO -->|"read()"| Host
    
    Gateware <-->|"Protocol Signals"| Hardware
```

This architecture allows:
- **Asynchronous operation**: Host timing independent of hardware
- **Flow control**: FIFOs prevent data loss
- **Buffering**: Compensates for USB latency
- **Error detection**: Overflow flags on saturation

Sources: [software/glasgow/applet/display/hd44780/__init__.py:61-136](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:257-390](), [software/glasgow/applet/video/rgb_input/__init__.py:10-122]()

### Real-Time Requirements

| Applet | Critical Timing | Typical Rate | Buffer Size |
|--------|----------------|--------------|-------------|
| HD44780 | 500ns E pulse | ~100 Hz updates | 512 bytes |
| Yamaha OPx | 12-84 clock cycles | 49.7 kHz audio | 4 KB |
| HUB75 | Row scan rate | 60 Hz refresh | N/A (pattern gen) |
| RGB Input | Pixel clock | 25 MHz typical | 16 KB |

The gateware handles real-time constraints, while Python provides higher-level control and data processing.

Sources: [software/glasgow/applet/display/hd44780/__init__.py:80-85](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:605-743](), [software/glasgow/applet/video/rgb_input/__init__.py:10-220]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/out_of_tree/.gitignore](examples/out_of_tree/.gitignore)
- [examples/out_of_tree/README.md](examples/out_of_tree/README.md)
- [examples/out_of_tree/glasgowcontrib/applet/exampleoot/__init__.py](examples/out_of_tree/glasgowcontrib/applet/exampleoot/__init__.py)
- [examples/out_of_tree/pyproject.toml](examples/out_of_tree/pyproject.toml)
- [software/glasgow/abstract.py](software/glasgow/abstract.py)
- [software/glasgow/hardware/assembly.py](software/glasgow/hardware/assembly.py)
- [software/glasgow/legacy.py](software/glasgow/legacy.py)
- [software/glasgow/simulation/assembly.py](software/glasgow/simulation/assembly.py)
- [software/glasgow/support/plugin.py](software/glasgow/support/plugin.py)
- [software/glasgow/support/usb/webusb.py](software/glasgow/support/usb/webusb.py)
- [software/pdm.min.lock](software/pdm.min.lock)
- [software/pyproject.toml](software/pyproject.toml)
- [software/ruff.toml](software/ruff.toml)

</details>



This document describes the development environment setup for the Glasgow Interface Explorer project, including dependency management, build system configuration, continuous integration pipeline, code quality tooling, and testing infrastructure. For information about the software framework architecture and applet development, see [Software Framework](#4).

## Scope and Organization

The Glasgow development environment uses modern Python tooling to ensure consistent builds, enforce code quality, and facilitate both in-tree and out-of-tree development. The project is structured as a Python package with FPGA gateware synthesis capabilities, automated testing, and a plugin system for extensibility.

**Key Development Tools:**
- **PDM** (Python Development Master) for dependency management and build orchestration
- **Ruff** for code linting and formatting checks
- **Pre-commit** for automated code quality enforcement
- **GitHub Actions** for continuous integration and deployment
- **Python unittest** for test execution

Sources: [software/pyproject.toml:1-187](), [.github/workflows/main.yml:1-251](), [.pre-commit-config.yaml:1-37]()

---

## Dependency Management Architecture

```mermaid
graph TB
    subgraph "Project Configuration"
        pyproject["pyproject.toml<br/>[project] section"]
        build_sys["[build-system]<br/>PDM Backend"]
        pdm_cfg["[tool.pdm.*]<br/>PDM Configuration"]
    end
    
    subgraph "Dependency Groups"
        core["Core Dependencies<br/>amaranth, fx2, libusb1<br/>packaging, platformdirs"]
        toolchain["builtin-toolchain<br/>amaranth-yosys<br/>yowasp-yosys<br/>yowasp-nextpnr-ice40"]
        http["http<br/>aiohttp<br/>aiohttp-remotes"]
        numpy["numpy<br/>numpy, matplotlib"]
    end
    
    subgraph "Lock Files"
        min_lock["pdm.min.lock<br/>Minimal Versions<br/>direct_minimal_versions"]
        full_lock["pdm.lock<br/>Latest Versions<br/>full resolution"]
    end
    
    subgraph "Entry Points"
        cli_ep["[project.scripts]<br/>glasgow = glasgow.cli:run_main"]
        applet_ep["[project.entry-points.'glasgow.applet']<br/>60+ applet registrations"]
        tool_ep["[project.entry-points.'glasgow.applet.tool']<br/>Tool registrations"]
    end
    
    pyproject --> core
    pyproject --> toolchain
    pyproject --> http
    pyproject --> numpy
    
    core --> min_lock
    core --> full_lock
    toolchain --> min_lock
    toolchain --> full_lock
    
    pyproject --> cli_ep
    pyproject --> applet_ep
    pyproject --> tool_ep
    
    pdm_cfg --> min_lock
    pdm_cfg --> full_lock
    build_sys --> pyproject
```

**Dependency Management with PDM**

Glasgow uses PDM for dependency management and build orchestration. The `pyproject.toml` file defines all dependencies with explicit version constraints and rationale comments.

| Dependency Group | Purpose | Optional |
|-----------------|---------|----------|
| Core | Essential runtime dependencies | No |
| `builtin-toolchain` | YoWASP FPGA synthesis tools | Yes |
| `http` | HTTP server for web-based applets | Yes |
| `numpy` | Numerical processing for data visualization | Yes |

**Core Dependencies:**
- `amaranth>=0.5.8,<0.6` - Hardware description language (SemVer)
- `fx2>=0.11,<1` - FX2 microcontroller support (SemVer)
- `libusb1>=3.3.0` - USB device communication
- `packaging>=23.0` - Plugin system version parsing (CalVer)
- `platformdirs>=3.0.0,<5` - Platform-specific cache directories
- `typing_extensions>=4.8,<5` - Typing features for older Python versions

**Lock File Strategy:**

The project maintains two lock files to ensure compatibility across Python versions and dependency ranges:
- `pdm.min.lock` - Generated with `direct_minimal_versions` strategy, tests minimum supported versions
- `pdm.lock` - Generated with default resolution, tests latest compatible versions

Sources: [software/pyproject.toml:21-81](), [software/pdm.min.lock:1-8](), [.github/workflows/main.yml:48-51]()

---

## Build System Configuration

```mermaid
graph LR
    subgraph "Build Configuration"
        scm_version["[tool.pdm.version]<br/>source = 'scm'<br/>Git-based versioning"]
        backend["[build-system]<br/>requires = ['pdm-backend']<br/>build-backend = 'pdm.backend'"]
        dynamic["[project]<br/>dynamic = ['version']"]
    end
    
    subgraph "PDM Scripts"
        update_lock["update-pdm.min.lock<br/>pdm lock -L pdm.min.lock<br/>-S direct_minimal_versions"]
        test["test<br/>python -m unittest"]
    end
    
    subgraph "Build Outputs"
        wheel["glasgow-0.1.dev0-py3-none-any.whl<br/>Python wheel distribution"]
        sdist["glasgow-0.1.dev0.tar.gz<br/>Source distribution"]
    end
    
    scm_version --> dynamic
    backend --> wheel
    backend --> sdist
    
    update_lock --> pdm.min.lock
    test --> unittest
    
    dynamic --> wheel
```

**Version Management**

Glasgow uses SCM (Source Control Management) versioning, extracting version information from Git tags. This is configured in `[tool.pdm.version]` with `source = "scm"`, which dynamically generates version strings based on the current Git state.

**Build Backend**

The project uses `pdm-backend` as its PEP 517 build backend. This provides:
- Automatic SCM version injection
- Entry point processing for CLI and plugin system
- Wheel and source distribution generation

**Custom PDM Scripts:**

Two custom scripts are defined in `[tool.pdm.scripts]`:
- `update-pdm.min.lock` - Regenerates the minimal version lock file
- `test` - Runs the unittest test suite

Sources: [software/pyproject.toml:1-187](), [.github/workflows/main.yml:178-183]()

---

## Continuous Integration Pipeline

```mermaid
graph TB
    subgraph "Trigger Events"
        push["push"]
        pr["pull_request"]
        merge["merge_group"]
    end
    
    subgraph "Parallel Jobs"
        lint["lint-software<br/>ruff-action@v3<br/>check --ignore-noqa"]
        
        test["test-software<br/>Matrix:<br/>- Python 3.11-3.15<br/>- deps: minimal/latest<br/>- OS: ubuntu-24.04"]
        
        firmware["build-firmware<br/>Build FX2 firmware<br/>./deploy-firmware.sh"]
        
        manual["build-manual<br/>Sphinx documentation<br/>pdm run build"]
    end
    
    subgraph "Test Workflow Details"
        cache_glasgow["Cache: Glasgow build products<br/>~/.cache/GlasgowEmbedded"]
        cache_pdm["Cache: PDM packages<br/>~/.cache/pdm"]
        cache_venv["Cache: Virtual environment"]
        cache_yowasp["Cache: YoWASP WASM<br/>~/.cache/YoWASP"]
        
        lock_gen["pdm lock<br/>Generate lockfile"]
        lock_verify["git diff --exit-code<br/>Verify pdm.min.lock"]
        
        install["pdm sync<br/>Install dependencies"]
        
        run_help["pdm run glasgow --help"]
        run_build["pdm run glasgow build<br/>--rev C3 uart"]
        run_test["pdm run test --verbose"]
    end
    
    subgraph "Deployment"
        publish["publish-manual<br/>GitHub Pages<br/>pages/ branch"]
        inject_wheel["Inject wheel to<br/>pages/latest/dist/"]
    end
    
    push --> lint
    pr --> lint
    merge --> lint
    
    push --> test
    pr --> test
    merge --> test
    
    push --> firmware
    pr --> firmware
    
    push --> manual
    pr --> manual
    
    test --> cache_glasgow
    test --> cache_pdm
    test --> cache_venv
    test --> cache_yowasp
    
    cache_glasgow --> lock_gen
    lock_gen --> lock_verify
    lock_verify --> install
    install --> run_help
    run_help --> run_build
    run_build --> run_test
    
    manual --> publish
    manual --> inject_wheel
```

**CI/CD Workflow Structure**

The `.github/workflows/main.yml` file defines a comprehensive CI pipeline with four primary jobs that run in parallel:

**Job 1: `lint-software`**
- Runs `astral-sh/ruff-action@v3`
- Checks code style with `--ignore-noqa` flag (ignoring `noqa:` directives)
- Runs on all push, pull request, and merge group events

**Job 2: `test-software`**
- Matrix testing across multiple configurations:
  - Python versions: 3.11.x, 3.12.x, 3.13.x, 3.14.x, pypy-3.11
  - Dependency versions: minimal (pdm.min.lock), latest (pdm.lock)
  - Development versions: 3.15-dev (allowed to fail)
- Implements four-layer caching strategy:
  - Glasgow build products: `~/.cache/GlasgowEmbedded`
  - PDM package data: `~/.cache/pdm`
  - Virtual environment: Platform-specific
  - YoWASP WebAssembly binaries: `~/.cache/YoWASP`
- Executes three validation steps:
  1. `glasgow --help` - Verifies CLI loads
  2. `glasgow build --rev C3 uart` - Tests bitstream generation
  3. `python -m unittest` - Runs test suite

**Job 3: `build-firmware`**
- Builds FX2 microcontroller firmware
- Executes `./deploy-firmware.sh` script
- Verifies generated firmware matches checked-in version

**Job 4: `build-manual`**
- Builds Sphinx documentation
- Uploads artifact for deployment
- Publishes to GitHub Pages on main branch

Sources: [.github/workflows/main.yml:1-251]()

---

## Code Quality Infrastructure

```mermaid
graph TB
    subgraph "Ruff Configuration"
        ruff_toml["ruff.toml<br/>Line length: 100<br/>Target: py311"]
        
        select["Selected Rules:<br/>W* - Whitespace<br/>E* - Pycodestyle errors<br/>F* - Pyflakes<br/>B* - Bugbear<br/>UP* - Pyupgrade<br/>RUF* - Ruff-specific<br/>PLE* - Pylint errors"]
        
        ignore["Ignored Rules:<br/>PLE0605 - invalid-all-format"]
        
        fixes["Auto-fixable:<br/>E - Pycodestyle<br/>F401 - unused-import<br/>C4 - Comprehensions<br/>UP - Pyupgrade"]
        
        unfixable["Never Auto-fix:<br/>F523 - format-extra-args<br/>B033 - duplicate-value<br/>RUF017 - quadratic-summation"]
    end
    
    subgraph "Pre-commit Hooks"
        pc_yaml[".pre-commit-config.yaml<br/>files: software/"]
        
        pre_commit_hooks["pre-commit-hooks@v6.0.0<br/>- check-merge-conflict<br/>- check-ast<br/>- check-toml<br/>- end-of-file-fixer<br/>- trailing-whitespace"]
        
        ruff_fix["ruff-check (ruff-fix)<br/>--ignore-noqa --fix-only<br/>Auto-fix issues"]
        
        ruff_annotate["ruff-check (ruff-annotate)<br/>--ignore-noqa<br/>Report unfixable"]
    end
    
    subgraph "CI Integration"
        gh_ruff["GitHub Actions<br/>ruff-action@v3<br/>check --ignore-noqa<br/>--fix --no-show-fixes"]
        
        ci_skip["pre-commit.ci<br/>skip: ruff-annotate"]
    end
    
    ruff_toml --> select
    ruff_toml --> ignore
    ruff_toml --> fixes
    ruff_toml --> unfixable
    
    pc_yaml --> pre_commit_hooks
    pc_yaml --> ruff_fix
    pc_yaml --> ruff_annotate
    
    ruff_fix --> ci_skip
    gh_ruff --> select
```

**Ruff Configuration**

Ruff is configured in `software/ruff.toml` with a conservative, opinionated ruleset. The configuration philosophy explicitly rejects `noqa:` directives:

> "I (Catherine) do not believe in `noqa:` directives: they pollute the codebase with noise and allow false positives to proliferate in tooling. These directives are disabled on CI."

**Configuration Parameters:**
- `src = ["glasgow", "tests"]` - Source directories
- `line-length = 100` - Maximum line length
- `target-version = "py311"` - Minimum Python version

**Selected Rule Categories:**

| Category | Examples | Purpose |
|----------|----------|---------|
| W* | W191, W291, W292 | Whitespace issues |
| E* | E101, E302, E501 | PEP 8 errors |
| F* | F401, F6*, F7* | Pyflakes checks |
| B* | B005, B023, B024 | Flake8-bugbear patterns |
| UP* | All UP rules | Pyupgrade modernization |
| RUF* | RUF006, RUF027 | Ruff-specific checks |

**Auto-fix Strategy:**

Rules are classified into three categories:
1. **Auto-fixable** - Applied by pre-commit and CI (E*, F401, C4*, UP*, PERF*)
2. **Unfixable** - Must be manually corrected (F523, B033, RUF017)
3. **Extended Safe Fixes** - Conservative auto-fixes that preserve semantics

**Per-File Overrides:**
- `glasgow/arch/*` - Allow compact formatting (ignore E302, E305)
- `glasgow/database/*` - Allow long lines (ignore E501)
- `glasgow/applet/__init__.py`, `glasgow/gateware/ports.py` - Allow late imports (ignore E402)

Sources: [software/ruff.toml:1-205](), [.pre-commit-config.yaml:1-37]()

---

## Pre-commit Hook Configuration

**Hook Execution Model**

The pre-commit configuration uses a dual-ruff-hook strategy:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PC as Pre-commit
    participant Fix as ruff-fix hook
    participant Ann as ruff-annotate hook
    participant CI as GitHub Actions
    
    Dev->>PC: git commit
    PC->>Fix: Run with --fix-only
    Fix->>Fix: Auto-fix issues
    Fix-->>PC: Modified files
    PC->>Ann: Run with --ignore-noqa
    Ann->>Ann: Check unfixable issues
    Ann-->>PC: Report violations
    
    alt Violations found
        PC-->>Dev: Commit blocked
    else No violations
        PC-->>Dev: Commit succeeds
    end
    
    Dev->>CI: git push
    CI->>CI: Run ruff-action
    CI->>CI: check --ignore-noqa
    
    alt Issues found
        CI-->>Dev: CI fails
    else Clean
        CI-->>Dev: CI passes
    end
```

**Hook 1: `ruff-fix` (id: ruff-check, alias: ruff-fix)**
- Args: `[--ignore-noqa, --fix-only]`
- Purpose: Automatically fix all auto-fixable issues
- Behavior: Modifies files in place

**Hook 2: `ruff-annotate` (id: ruff-check, alias: ruff-annotate)**
- Args: `[--ignore-noqa]`
- Purpose: Report issues that cannot be auto-fixed
- Behavior: Blocks commit if violations found
- CI Skip: `skip: [ruff-annotate]` - pre-commit.ci only runs fixes

**Standard Pre-commit Hooks:**
- `check-merge-conflict` - Detects merge conflict markers
- `check-ast` - Validates Python syntax
- `check-toml` - Validates TOML file syntax
- `end-of-file-fixer` - Ensures files end with newline
- `trailing-whitespace` - Removes trailing whitespace

Sources: [.pre-commit-config.yaml:1-37](), [.github/workflows/main.yml:14-19]()

---

## Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Entry Points"
        pdm_test["pdm run test<br/>python -m unittest"]
        direct["python -m unittest<br/>discover"]
        ci_test["CI: pdm run test --verbose"]
    end
    
    subgraph "Test Discovery"
        unittest["unittest.TestLoader<br/>discover()"]
        pattern["pattern: test*.py"]
        top_level["top_level_dir: software/"]
    end
    
    subgraph "Test Types"
        unit["Unit Tests<br/>Individual components"]
        integration["Integration Tests<br/>Applet functionality"]
        hardware["Hardware Tests<br/>HardwareAssembly"]
        simulation["Simulation Tests<br/>SimulationAssembly"]
    end
    
    subgraph "Test Infrastructure Classes"
        abstract_asm["AbstractAssembly<br/>Base interface"]
        hw_asm["HardwareAssembly<br/>USB device interaction"]
        sim_asm["SimulationAssembly<br/>Amaranth simulator"]
        
        hw_pipe["HardwareInPipe<br/>HardwareOutPipe<br/>USB bulk transfers"]
        sim_pipe["SimulationPipe<br/>Bytearray buffers"]
        
        hw_reg["HardwareRORegister<br/>HardwareRWRegister<br/>I2C register access"]
        sim_reg["SimulationRORegister<br/>SimulationRWRegister<br/>Direct signal access"]
    end
    
    pdm_test --> unittest
    direct --> unittest
    ci_test --> unittest
    
    unittest --> pattern
    pattern --> unit
    pattern --> integration
    pattern --> hardware
    pattern --> simulation
    
    hardware --> hw_asm
    simulation --> sim_asm
    
    hw_asm --> hw_pipe
    hw_asm --> hw_reg
    
    sim_asm --> sim_pipe
    sim_asm --> sim_reg
    
    abstract_asm --> hw_asm
    abstract_asm --> sim_asm
```

**Test Execution**

Glasgow uses Python's built-in `unittest` framework for testing. Tests are discovered automatically using the standard pattern `test*.py` in the source tree.

**Testing Command:**
```
pdm run test        # Short form (defined in pyproject.toml)
python -m unittest  # Direct invocation
```

**Assembly Abstraction for Testing**

The `AbstractAssembly` class provides a common interface that allows applets to be tested in both hardware and simulation modes without modification:

| Method | Hardware Implementation | Simulation Implementation |
|--------|------------------------|--------------------------|
| `add_in_pipe()` | `HardwareInPipe` with USB bulk reads | `SimulationPipe` with bytearray buffer |
| `add_out_pipe()` | `HardwareOutPipe` with USB bulk writes | `SimulationPipe` with bytearray buffer |
| `add_ro_register()` | `HardwareRORegister` with I2C reads | `SimulationRORegister` with signal access |
| `add_rw_register()` | `HardwareRWRegister` with I2C writes | `SimulationRWRegister` with signal access |
| `sys_clk_period` | Real hardware clock (1/48MHz) | Simulation clock (1/1MHz) |

**SimulationAssembly Features:**

The `SimulationAssembly` class ([software/glasgow/simulation/assembly.py:89-254]()) provides:
- Amaranth simulator integration
- Pin connectivity simulation via jumpers
- Automatic testbench generation for pipes
- VCD waveform output support
- Fast simulation clock (1 MHz) for test performance

**Key Simulation Methods:**
- `add_testbench(constructor, *, background=False)` - Adds custom testbenches
- `connect_pins(*pin_names)` - Creates electrical jumpers between pins
- `run(fn, *, vcd_file=None, gtkw_file=None)` - Executes simulation

Sources: [software/pyproject.toml:186](), [software/glasgow/abstract.py:268-377](), [software/glasgow/simulation/assembly.py:89-254](), [.github/workflows/main.yml:104-109]()

---

## Plugin System Architecture

```mermaid
graph TB
    subgraph "Entry Point Groups"
        applet_group["glasgow.applet<br/>60+ registered applets"]
        tool_group["glasgow.applet.tool<br/>Tool subcommands"]
    end
    
    subgraph "Plugin Discovery"
        metadata_all["importlib.metadata<br/>entry_points(group=GROUP_NAME)"]
        metadata_get["entry_points(group=..., name=handle)"]
        
        loadable_check["PluginMetadata._loadable()<br/>Check dist_name == 'glasgow'<br/>or GLASGOW_OUT_OF_TREE_APPLETS"]
    end
    
    subgraph "Plugin Loading"
        plugin_meta["PluginMetadata<br/>- handle<br/>- module<br/>- cls_name<br/>- requirements"]
        
        check_deps["Check unmet_requirements<br/>_unmet_requirements_in()"]
        
        load_class["entry_point.load()<br/>Import and return class"]
    end
    
    subgraph "Exception Handling"
        req_unmet["PluginRequirementsUnmet<br/>Missing dependencies"]
        load_error["PluginLoadError<br/>Import exception"]
        
        fallback_synopsis["synopsis =<br/>'unavailable due to...'"]
    end
    
    subgraph "Entry Point Examples"
        ep_uart["uart =<br/>glasgow.applet.interface.uart:UARTApplet"]
        ep_spi["spi-controller =<br/>glasgow.applet.interface.spi_controller:SPIControllerApplet"]
        ep_memory25x["memory-25x =<br/>glasgow.applet.memory._25x:Memory25xApplet"]
    end
    
    applet_group --> metadata_all
    tool_group --> metadata_all
    
    metadata_all --> loadable_check
    metadata_get --> loadable_check
    
    loadable_check --> plugin_meta
    
    plugin_meta --> check_deps
    
    check_deps -->|No unmet deps| load_class
    check_deps -->|Unmet deps| req_unmet
    
    load_class -->|Success| plugin_meta
    load_class -->|Exception| load_error
    
    req_unmet --> fallback_synopsis
    load_error --> fallback_synopsis
    
    ep_uart --> applet_group
    ep_spi --> applet_group
    ep_memory25x --> applet_group
```

**Plugin Registration**

Glasgow uses Python entry points for plugin registration. Entry points are declared in `[project.entry-points."<group>"]` sections of `pyproject.toml`:

**Applet Entry Points:**
```toml
[project.entry-points."glasgow.applet"]
uart = "glasgow.applet.interface.uart:UARTApplet"
spi-controller = "glasgow.applet.interface.spi_controller:SPIControllerApplet"
memory-25x = "glasgow.applet.memory._25x:Memory25xApplet"
```

**Tool Entry Points:**
```toml
[project.entry-points."glasgow.applet.tool"]
memory-25x = "glasgow.applet.memory._25x.decode:Memory25xAppletTool"
memory-floppy = "glasgow.applet.memory.floppy:MemoryFloppyAppletTool [numpy]"
```

**PluginMetadata Class**

The `PluginMetadata` class ([software/glasgow/support/plugin.py:73-168]()) handles plugin discovery, dependency checking, and loading:

**Key Methods:**
- `PluginMetadata.all()` - Returns dictionary of all loadable plugins
- `PluginMetadata.get(handle)` - Loads specific plugin by handle
- `_loadable(entry_point)` - Checks if plugin is in-tree or out-of-tree allowed

**Dependency Resolution:**

The plugin system automatically extracts optional dependencies from entry point extras syntax:
```toml
audio-yamaha-opx = "glasgow.applet.audio.yamaha_opx:AudioYamahaOPxApplet [http]"
```

This declares that the `audio-yamaha-opx` applet requires the `http` optional dependency group.

**Dependency Checking Flow:**
1. Extract requirements from `entry_point.extras` using `_requirements_for_optional_dependencies()`
2. Check installed packages with `importlib.metadata.version()`
3. Verify version constraints with `requirement.specifier.contains(version)`
4. Generate install command with `_install_command_for_requirements()`

**Error Handling:**

Plugins that fail to load remain discoverable but display error information:
- `PluginRequirementsUnmet` - Missing dependencies, shows install command
- `PluginLoadError` - Import exception, shows full traceback
- Fallback `synopsis` and `description` explain the error

Sources: [software/pyproject.toml:86-170](), [software/glasgow/support/plugin.py:1-168]()

---

## Out-of-Tree Plugin Development

```mermaid
graph TB
    subgraph "Out-of-Tree Package Structure"
        oot_proj["pyproject.toml<br/>name = 'glasgowcontrib-applet-*'<br/>requires-python = '~=3.11'<br/>dependencies = ['glasgow']"]
        
        oot_ep["[project.entry-points.'glasgow.applet']<br/>exampleoot = 'glasgowcontrib.applet.exampleoot:ExampleOOTApplet'"]
        
        oot_build["[tool.pdm.build]<br/>includes = ['glasgowcontrib']"]
        
        namespace["glasgowcontrib/<br/>├── applet/<br/>│   └── exampleoot/<br/>│       └── __init__.py<br/>PEP 420 namespace (no __init__.py at top)"]
    end
    
    subgraph "Installation Methods"
        pipx["pipx inject glasgow ./path<br/>Add to Glasgow's isolated env"]
        pip_venv["pip install ./path<br/>Install in virtual environment"]
        pip_user["pip install --user ./path<br/>Install in user site-packages"]
    end
    
    subgraph "Runtime Requirements"
        env_var["Environment Variable:<br/>GLASGOW_OUT_OF_TREE_APPLETS=<br/>I-am-okay-with-breaking-changes"]
        
        warning["Logger Warning:<br/>'loading out-of-tree plugin...<br/>plugin API is currently unstable'"]
        
        loadable["PluginMetadata._loadable()<br/>Check dist_name != 'glasgow'<br/>and environment variable"]
    end
    
    subgraph "Discovery and Loading"
        discover["importlib.metadata.entry_points()<br/>group='glasgow.applet'"]
        
        filter["Filter by _loadable():<br/>- In-tree: always load<br/>- Out-of-tree: check env var"]
        
        load["Standard plugin loading:<br/>Dependency check → Import → Use"]
    end
    
    oot_proj --> oot_ep
    oot_proj --> oot_build
    oot_build --> namespace
    
    namespace --> pipx
    namespace --> pip_venv
    namespace --> pip_user
    
    pipx --> discover
    pip_venv --> discover
    pip_user --> discover
    
    discover --> filter
    
    env_var --> loadable
    filter --> loadable
    
    loadable -->|Pass| load
    loadable -->|Fail| warning
    
    load --> warning
```

**Out-of-Tree Development Process**

Glasgow supports out-of-tree applet development on an **experimental** basis. This allows developers to create external packages that extend Glasgow without modifying the core repository.

**Package Structure Requirements:**

1. **Namespace Package** - Must use PEP 420 namespace packages under `glasgowcontrib`:
   - No `glasgowcontrib/__init__.py` file
   - No `glasgowcontrib/applet/__init__.py` file
   - Only leaf modules contain `__init__.py`

2. **Package Naming** - Follow the convention `glasgowcontrib-applet-<name>`

3. **Dependencies** - Declare `glasgow` as a dependency

**Example pyproject.toml:**
```toml
[project]
name = "glasgowcontrib-applet-exampleoot"
version = "0"
requires-python = "~=3.11"
dependencies = ["glasgow"]

[project.entry-points."glasgow.applet"]
exampleoot = "glasgowcontrib.applet.exampleoot:ExampleOOTApplet"

[tool.pdm.build]
includes = ["glasgowcontrib"]
```

**Installation:**

With pipx (recommended):
```bash
pipx inject -e glasgow ./examples/out_of_tree
```

With pip in venv:
```bash
pip install ./examples/out_of_tree
```

**Enabling Out-of-Tree Applets:**

Set the environment variable before running Glasgow:
```bash
export GLASGOW_OUT_OF_TREE_APPLETS=I-am-okay-with-breaking-changes
glasgow run exampleoot
```

**Warning System:**

The first time an out-of-tree plugin is loaded, Glasgow logs a warning:
```
W: g.support.plugin: loading out-of-tree plugin 'glasgowcontrib-applet-exampleoot'; 
   plugin API is currently unstable and subject to change without warning
```

This warning is only printed once per package name per process.

**Plugin Filtering Logic:**

The `PluginMetadata._loadable()` method ([software/glasgow/support/plugin.py:82-93]()) implements the following logic:
1. If `entry_point.dist.name == "glasgow"` → Always loadable (in-tree)
2. If `GLASGOW_OUT_OF_TREE_APPLETS == "I-am-okay-with-breaking-changes"` → Loadable with warning
3. Otherwise → Not loadable

Sources: [examples/out_of_tree/README.md:1-21](), [examples/out_of_tree/pyproject.toml:1-20](), [software/glasgow/support/plugin.py:82-93]()

---

## CI/CD Caching Strategy

```mermaid
graph TB
    subgraph "Cache Layers"
        glasgow["Glasgow Build Products<br/>~/.cache/GlasgowEmbedded<br/>Key: Python + deps + source hash"]
        
        pdm["PDM Package Data<br/>~/.cache/pdm<br/>Key: deps + lockfile hash"]
        
        venv["Virtual Environment<br/>Platform-specific path<br/>Key: OS + Python + deps + lockfile"]
        
        yowasp["YoWASP WASM Binaries<br/>~/.cache/YoWASP<br/>Key: OS + Python + deps + WASM hash"]
    end
    
    subgraph "Cache Keys"
        composite1["Glasgow-{python}-{deps}-<br/>{source-hash}"]
        composite2["PDM-{deps}-{lockfile-hash}"]
        composite3["venv-{os}-{python}-<br/>{deps}-{lockfile-hash}"]
        composite4["YoWASP-{os}-{python}-<br/>{deps}-{wasm-hash}"]
    end
    
    subgraph "Restore Keys"
        restore1["Glasgow-{python}-{deps}-<br/>Glasgow-{python}-<br/>Glasgow-"]
        restore2["PDM-{deps}-<br/>PDM-"]
        restore3["venv-{os}-{python}-{deps}-<br/>venv-{os}-{python}-"]
        restore4["YoWASP-{os}-{python}-{deps}-<br/>YoWASP-{os}-{python}-<br/>YoWASP-{os}-"]
    end
    
    subgraph "Build Steps"
        lock["Generate lockfile:<br/>pdm lock"]
        sync["Install dependencies:<br/>pdm sync"]
        build_gateware["Build gateware:<br/>glasgow build --rev C3 uart"]
        test["Run tests:<br/>pdm run test --verbose"]
    end
    
    glasgow --> composite1
    pdm --> composite2
    venv --> composite3
    yowasp --> composite4
    
    composite1 --> restore1
    composite2 --> restore2
    composite3 --> restore3
    composite4 --> restore4
    
    restore1 --> lock
    restore2 --> lock
    lock --> sync
    
    restore3 --> sync
    sync --> build_gateware
    
    restore4 --> build_gateware
    build_gateware --> test
```

**Multi-Layer Cache Architecture**

The CI pipeline implements a sophisticated four-layer caching strategy to minimize build times and network usage:

**Cache Layer 1: Glasgow Build Products**
- Path: `~/.cache/GlasgowEmbedded`
- Contains: FPGA bitstreams, compiled gateware
- Key: `Glasgow-${{ matrix.python-version }}-${{ matrix.dep-versions }}-${{ hashFiles('./software/**') }}`
- Restore Keys: Hierarchical fallback to older builds

**Cache Layer 2: PDM Package Data**
- Path: `~/.cache/pdm`
- Contains: Downloaded PyPI packages
- Key: `PDM-${{ matrix.dep-versions }}-${{ hashFiles(lockfile) }}`
- Purpose: Avoid re-downloading unchanged dependencies

**Cache Layer 3: Virtual Environment**
- Path: Platform-specific (typically `~/.cache/pdm`)
- Contains: Installed Python packages
- Key: `venv-${{ runner.os }}-${{ matrix.python-version }}-${{ matrix.dep-versions }}-${{ hashFiles(lockfile) }}`
- Purpose: Skip installation when dependencies unchanged

**Cache Layer 4: YoWASP Build Products**
- Path: `~/.cache/YoWASP`
- Contains: WebAssembly JIT compilation artifacts
- Key: `YoWASP-${{ runner.os }}-${{ matrix.python-version }}-${{ matrix.dep-versions }}-${{ hashFiles('.venv/**/*.wasm') }}`
- Purpose: Speed up WASM execution

**Cache Key Strategy:**

The cache keys use hierarchical restore keys (fallback mechanism):
```yaml
key: Glasgow-3.11-minimal-abc123...
restore-keys: |
  Glasgow-3.11-minimal-
  Glasgow-3.11-
  Glasgow-
```

This allows partial cache hits when exact keys don't match, significantly improving cache effectiveness across branches and updates.

Sources: [.github/workflows/main.yml:56-103]()

---

## Test Matrix Configuration

| Python Version | Dependency Set | Platform | Allow Failure |
|----------------|----------------|----------|---------------|
| 3.11.x | minimal | ubuntu-24.04 | No |
| 3.11.x | latest | ubuntu-24.04 | No |
| 3.12.x | minimal | ubuntu-24.04 | No |
| 3.12.x | latest | ubuntu-24.04 | No |
| 3.13.x | minimal | ubuntu-24.04 | No |
| 3.13.x | latest | ubuntu-24.04 | No |
| 3.14.x | minimal | ubuntu-24.04 | No |
| 3.14.x | latest | ubuntu-24.04 | No |
| pypy-3.11 | minimal | ubuntu-24.04 | No |
| pypy-3.11 | latest | ubuntu-24.04 | No |
| 3.15-dev | minimal | ubuntu-24.04 | Yes |
| 3.15-dev | latest | ubuntu-24.04 | Yes |

**Matrix Strategy Rationale:**

The test matrix ensures compatibility across:
- **Python Versions**: Tests against four stable versions plus PyPy and development versions
- **Dependency Versions**: Validates both minimal (oldest supported) and latest versions
- **Development Versions**: Allows early detection of incompatibilities with pre-release Python

Sources: [.github/workflows/main.yml:22-45]()
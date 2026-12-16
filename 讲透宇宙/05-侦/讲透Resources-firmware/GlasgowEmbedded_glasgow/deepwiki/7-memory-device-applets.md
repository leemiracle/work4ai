<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 7 Memory Device Applets · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 8 Programming Applets · fetched 2026-11-16 -->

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


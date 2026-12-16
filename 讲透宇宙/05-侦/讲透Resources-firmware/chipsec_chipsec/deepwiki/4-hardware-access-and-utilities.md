<!-- source: DeepWiki mcp.deepwiki.com · repo chipsec/chipsec · page 4 Hardware Access and Utilities · fetched 2026-11-16 -->

# Hardware Access and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chipsec/cfg/8086/apl.xml](chipsec/cfg/8086/apl.xml)
- [chipsec/cfg/8086/bdw.xml](chipsec/cfg/8086/bdw.xml)
- [chipsec/cfg/8086/cfl.xml](chipsec/cfg/8086/cfl.xml)
- [chipsec/cfg/8086/cml.xml](chipsec/cfg/8086/cml.xml)
- [chipsec/cfg/8086/dnv.xml](chipsec/cfg/8086/dnv.xml)
- [chipsec/cfg/8086/glk.xml](chipsec/cfg/8086/glk.xml)
- [chipsec/cfg/8086/hsw.xml](chipsec/cfg/8086/hsw.xml)
- [chipsec/cfg/8086/icl.xml](chipsec/cfg/8086/icl.xml)
- [chipsec/cfg/8086/kbl.xml](chipsec/cfg/8086/kbl.xml)
- [chipsec/cfg/8086/skl.xml](chipsec/cfg/8086/skl.xml)
- [chipsec/cfg/8086/whl.xml](chipsec/cfg/8086/whl.xml)
- [chipsec/utilcmd/cmos_cmd.py](chipsec/utilcmd/cmos_cmd.py)
- [chipsec/utilcmd/config_cmd.py](chipsec/utilcmd/config_cmd.py)
- [chipsec/utilcmd/ec_cmd.py](chipsec/utilcmd/ec_cmd.py)
- [chipsec/utilcmd/igd_cmd.py](chipsec/utilcmd/igd_cmd.py)
- [chipsec/utilcmd/io_cmd.py](chipsec/utilcmd/io_cmd.py)
- [chipsec/utilcmd/mem_cmd.py](chipsec/utilcmd/mem_cmd.py)
- [chipsec/utilcmd/mmcfg_base_cmd.py](chipsec/utilcmd/mmcfg_base_cmd.py)
- [chipsec/utilcmd/mmio_cmd.py](chipsec/utilcmd/mmio_cmd.py)
- [chipsec/utilcmd/msr_cmd.py](chipsec/utilcmd/msr_cmd.py)
- [chipsec/utilcmd/reg_cmd.py](chipsec/utilcmd/reg_cmd.py)
- [chipsec/utilcmd/spidesc_cmd.py](chipsec/utilcmd/spidesc_cmd.py)
- [tests/modules/test_cpu_info.py](tests/modules/test_cpu_info.py)
- [tests/software/test_reg.py](tests/software/test_reg.py)

</details>



This section covers CHIPSEC's direct hardware interaction utilities and platform configuration system. These tools provide low-level access to hardware components including memory, MMIO registers, I/O ports, MSRs, and specialized hardware interfaces. The utilities enable security researchers and system developers to inspect, modify, and test hardware configurations for security assessment and debugging purposes.

For security assessment modules that use these utilities, see [Security Assessment Modules](#3). For the underlying hardware abstraction layer implementation, see [Hardware Abstraction Layer](#2.2).

## Hardware Access Command Architecture

CHIPSEC provides a comprehensive set of command-line utilities for direct hardware access through the `chipsec_util` tool. Each utility implements a standardized command interface and leverages the underlying hardware abstraction layer.

```mermaid
graph TD
    CLI["chipsec_util CLI"]
    
    subgraph "Hardware Access Commands"
        MEM["MemCommand<br/>mem_cmd.py"]
        MMIO["MMIOCommand<br/>mmio_cmd.py"]
        IO["PortIOCommand<br/>io_cmd.py"]
        MSR["MSRCommand<br/>msr_cmd.py"]
        REG["RegisterCommand<br/>reg_cmd.py"]
        EC["ECCommand<br/>ec_cmd.py"]
        CMOS["CMOSCommand<br/>cmos_cmd.py"]
        IGD["IgdCommand<br/>igd_cmd.py"]
        CONFIG["CONFIGCommand<br/>config_cmd.py"]
    end
    
    subgraph "Hardware Abstraction Layer"
        MEMHAL["cs.mem<br/>Physical Memory"]
        MMIOHAL["cs.mmio<br/>MMIO Access"]
        IOHAL["cs.io<br/>Port I/O"]
        MSRHAL["cs.msr<br/>MSR Access"]
        REGHAL["cs.register<br/>Register Access"]
        ECHAL["cs.ec<br/>EC Interface"]
        CMOSHAL["CMOS HAL"]
        IGDHAL["cs.igd<br/>IGD Interface"]
    end
    
    CLI --> MEM
    CLI --> MMIO
    CLI --> IO
    CLI --> MSR
    CLI --> REG
    CLI --> EC
    CLI --> CMOS
    CLI --> IGD
    CLI --> CONFIG
    
    MEM --> MEMHAL
    MMIO --> MMIOHAL
    IO --> IOHAL
    MSR --> MSRHAL
    REG --> REGHAL
    EC --> ECHAL
    CMOS --> CMOSHAL
    IGD --> IGDHAL
    CONFIG --> REGHAL
```

Sources: [chipsec/utilcmd/mem_cmd.py](), [chipsec/utilcmd/mmio_cmd.py](), [chipsec/utilcmd/io_cmd.py](), [chipsec/utilcmd/msr_cmd.py](), [chipsec/utilcmd/reg_cmd.py](), [chipsec/utilcmd/ec_cmd.py](), [chipsec/utilcmd/cmos_cmd.py](), [chipsec/utilcmd/igd_cmd.py](), [chipsec/utilcmd/config_cmd.py]()

## Command Interface Design

All hardware access commands follow a consistent design pattern using the `BaseCommand` class and `ArgumentParser` for command-line interface standardization.

### Base Command Structure

| Command Class | Module | Primary Function | Requirements |
|---------------|--------|------------------|-------------|
| `MemCommand` | `mem_cmd.py` | Physical memory access | `toLoad.Driver` |
| `MMIOCommand` | `mmio_cmd.py` | Memory-mapped I/O access | `toLoad.All` |
| `PortIOCommand` | `io_cmd.py` | Port I/O access | `toLoad.All` |
| `MSRCommand` | `msr_cmd.py` | Model-specific register access | `toLoad.Driver` |
| `RegisterCommand` | `reg_cmd.py` | Platform register access | `toLoad.All` |
| `ECCommand` | `ec_cmd.py` | Embedded controller access | `toLoad.Driver` |
| `CMOSCommand` | `cmos_cmd.py` | CMOS memory access | `toLoad.Driver` |

### Memory Access Commands

The `MemCommand` class provides comprehensive physical memory access capabilities:

```mermaid
graph LR
    subgraph "MemCommand Operations"
        READ["read<br/>Read buffer"]
        READVAL["readval<br/>Read value"]
        WRITE["write<br/>Write buffer"]
        WRITEVAL["writeval<br/>Write value"]
        ALLOCATE["allocate<br/>Allocate memory"]
        PAGEDUMP["pagedump<br/>Dump pages"]
        SEARCH["search<br/>Search pattern"]
    end
    
    subgraph "Memory HAL Methods"
        READPHYS["read_physical_mem()"]
        READBYTE["read_physical_mem_byte()"]
        READWORD["read_physical_mem_word()"]
        READDWORD["read_physical_mem_dword()"]
        WRITEPHYS["write_physical_mem()"]
        WRITEBYTE["write_physical_mem_byte()"]
        WRITEWORD["write_physical_mem_word()"]
        WRITEDWORD["write_physical_mem_dword()"]
        ALLOC["alloc_physical_mem()"]
    end
    
    READ --> READPHYS
    READVAL --> READBYTE
    READVAL --> READWORD
    READVAL --> READDWORD
    WRITE --> WRITEPHYS
    WRITEVAL --> WRITEBYTE
    WRITEVAL --> WRITEWORD
    WRITEVAL --> WRITEDWORD
    ALLOCATE --> ALLOC
    PAGEDUMP --> READPHYS
    SEARCH --> READPHYS
```

Sources: [chipsec/utilcmd/mem_cmd.py:57-212]()

### MMIO Access Commands

The `MMIOCommand` class provides memory-mapped I/O access with both named BAR and absolute address modes:

- `list` - Enumerate available MMIO BARs
- `dump <bar_name>` - Dump MMIO region contents
- `dump-abs <base_address>` - Dump absolute MMIO region
- `read <bar_name> <offset> <width>` - Read MMIO register
- `read-abs <base_address> <offset> <width>` - Read absolute MMIO register
- `write <bar_name> <offset> <width> <value>` - Write MMIO register
- `write-abs <base_address> <offset> <width> <value>` - Write absolute MMIO register

Sources: [chipsec/utilcmd/mmio_cmd.py:51-173]()

### Register Access Commands

The `RegisterCommand` class provides high-level register access using platform-specific register definitions:

- `read <reg_name> [field_name]` - Read register or field
- `read_field <reg_name> <field_name>` - Read specific field
- `write <reg_name> <value>` - Write register value
- `write_field <reg_name> <field_name> <value>` - Write field value
- `get_control <control_name>` - Get control state
- `set_control <control_name> <value>` - Set control state

Sources: [chipsec/utilcmd/reg_cmd.py:42-125]()

## Platform Configuration System

CHIPSEC uses XML-based platform configuration files to define hardware registers, memory-mapped regions, and platform-specific settings. This configuration system enables CHIPSEC to work across different Intel platforms.

### Configuration File Structure

```mermaid
graph TD
    subgraph "Platform XML Configuration"
        INFO["info<br/>Platform Detection"]
        PCI["pci<br/>PCI Device Definitions"]
        MMIO["mmio<br/>MMIO BAR Definitions"]
        IO["io<br/>I/O BAR Definitions"]
        MEM["memory<br/>Memory Range Definitions"]
        REGS["registers<br/>Register Definitions"]
        CONTROLS["controls<br/>Control Definitions"]
    end
    
    subgraph "Register Types"
        PCICFG["pcicfg<br/>PCI Configuration"]
        MMCFG["mmcfg<br/>MMIO Configuration"]
        MMIOREG["mmio<br/>MMIO Register"]
        IOBAR["iobar<br/>I/O BAR Register"]
        MSR["msr<br/>Model Specific Register"]
        MSGBUS["mm_msgbus<br/>Message Bus"]
    end
    
    subgraph "Field Definitions"
        FIELD["field<br/>Register Field"]
        BIT["bit<br/>Bit Position"]
        SIZE["size<br/>Field Size"]
        DESC["desc<br/>Description"]
    end
    
    REGS --> PCICFG
    REGS --> MMCFG
    REGS --> MMIOREG
    REGS --> IOBAR
    REGS --> MSR
    REGS --> MSGBUS
    
    PCICFG --> FIELD
    MMIOREG --> FIELD
    IOBAR --> FIELD
    MSR --> FIELD
    
    FIELD --> BIT
    FIELD --> SIZE
    FIELD --> DESC
```

Sources: [chipsec/cfg/8086/apl.xml:1-423](), [chipsec/cfg/8086/glk.xml:1-340]()

### Platform Detection and Information

Platform configuration files include detection information to identify compatible hardware:

| Platform | Family | Detection Value | Example SKUs |
|----------|--------|-----------------|--------------|
| Apollo Lake (APL) | atom | 0x506c8, 0x506c9, 0x506ca | 0x5AF0 |
| Gemini Lake (GLK) | atom | 0x706a0-0x706af | 0x3180, 0x31F0 |
| Comet Lake (CML) | core | 0xA0652, 0xA0653, 0xA0655 | 0x3E20, 0x9B33 |
| Denverton (DNV) | atom | 0x506f0, 0x506f1 | 0x1980, 0x1993 |

Sources: [chipsec/cfg/8086/apl.xml:13-15](), [chipsec/cfg/8086/glk.xml:12-15](), [chipsec/cfg/8086/cml.xml:10-26](), [chipsec/cfg/8086/dnv.xml:12-17]()

### Register Definition Examples

#### PCI Configuration Registers

PCI configuration space registers are defined with bus, device, function, and offset information:

```xml
<register name="BC" type="pcicfg" bus="0" dev="0x0D" fun="2" offset="0xDC" size="4" desc="BIOS Control Register (BCR)">
  <field name="BIOSWE"  bit="0"  size="1" desc="BIOS Write Enable"/>
  <field name="BLE"     bit="1"  size="1" desc="BIOS Lock Enable"/>
  <field name="SMM_BWP" bit="5"  size="1" desc="SMM BIOS Write Protect"/>
  <field name="BILD"    bit="7"  size="1" desc="BIOS Interface Lock Down"/>
</register>
```

Sources: [chipsec/cfg/8086/apl.xml:111-119]()

#### MMIO Registers

MMIO registers are defined relative to named BARs with offset and field information:

```xml
<register name="HSFS" type="mmio" bar="SPIBAR" offset="0x4" size="4" desc="HW sequencing flash status">
  <field name="FDONE"   bit="0"  size="1" desc="Flash Cycle Done"/>
  <field name="SCIP"    bit="5"  size="1" desc="SPI cycle in progress"/>
  <field name="FLOCKDN" bit="15" size="1" desc="Flash Configuration Lock-Down"/>
</register>
```

Sources: [chipsec/cfg/8086/apl.xml:130-145]()

#### Model Specific Registers

MSR definitions specify the MSR address and field layout:

```xml
<register name="MSR_SMM_FEATURE_CONTROL" type="msr" msr="0x4E0" desc="Enhanced SMM Feature Control">
  <field name="LOCK"            bit="0" size="1"  desc="Lock bit" />
  <field name="SMM_CODE_CHK_EN" bit="2" size="1"  desc="Prevents SMM from executing code outside the ranges defined by the SMRR" />
</register>
```

Sources: [chipsec/cfg/8086/apl.xml:399-403]()

### MMIO BAR Definitions

MMIO BARs define memory-mapped regions that can be accessed by register operations:

| BAR Name | Description | Size | Address Source |
|----------|-------------|------|----------------|
| `SPIBAR` | SPI Controller Register Range | 0x200 | PCI BAR |
| `GTTMMADR` | Graphics Translation Table Range | Variable | PCI BAR |
| `PWRMBASE` | Power Management Register Range | 0x2000 | Fixed Address |
| `SBREGBAR` | Sideband Register Access BAR | 0x1000000 | Fixed Address |

Sources: [chipsec/cfg/8086/apl.xml:36-41]()

### Control Definitions

Controls provide high-level abstractions for security-relevant hardware settings:

```xml
<controls>
  <control name="BiosInterfaceLockDown"  register="BC"    field="BILD"    desc="BIOS Interface Lock-Down"/>
  <control name="SpiWriteStatusDis"      register="HSFS"  field="WRSDIS"  desc="Write Status Disable"/>
  <control name="TopSwapStatus"          register="BC"    field="TSS"     desc="Top Swap Status"/>
  <control name="SMILock"                register="GEN_PMCON_2"  field="SMI_LOCK"  desc="SMI Global Configuration Lock"/>
</controls>
```

Sources: [chipsec/cfg/8086/apl.xml:416-421]()

## Configuration Inspection Utilities

### Config Command

The `CONFIGCommand` provides inspection capabilities for loaded platform configuration:

- `show ALL` - Display all configuration categories
- `show REGISTERS` - Display register definitions
- `show MMIO_BARS` - Display MMIO BAR definitions
- `show CONTROLS` - Display control definitions
- `show <category> <name>` - Display specific configuration item

Sources: [chipsec/utilcmd/config_cmd.py:37-149]()

### MMCFG Base Command

The `MMCfgBaseCommand` displays PCIe memory-mapped configuration base addresses:

```python
def run(self) -> None:
    _mmio = mmio.MMIO(self.cs)
    pciexbarlist = _mmio.get_MMCFG_base_addresses()
    for pciexbar in pciexbarlist:
        self.logger.log(f'[CHIPSEC] Memory Mapped Config Base: 0x{pciexbar[0]:016X}')
        self.logger.log(f'[CHIPSEC] Memory Mapped Config Size: 0x{pciexbar[1]:016X}')
```

Sources: [chipsec/utilcmd/mmcfg_base_cmd.py:47-54]()

## Specialized Hardware Interfaces

### Embedded Controller Access

The `ECCommand` provides access to embedded controller memory and commands:

- `dump [size]` - Dump EC memory
- `command <cmd>` - Send EC command
- `read <offset> [size]` - Read EC memory
- `write <offset> <value>` - Write EC memory
- `index [offset]` - Access EC index I/O

Sources: [chipsec/utilcmd/ec_cmd.py:47-131]()

### Graphics DMA Access

The `IgdCommand` enables DMA operations through the integrated graphics device:

- `dmaread <address> [width] [file]` - Read memory via IGD DMA
- `dmawrite <address> <size> <data>` - Write memory via IGD DMA

Sources: [chipsec/utilcmd/igd_cmd.py:44-106]()

### SPI Descriptor Parsing

The `SPIDescCommand` parses SPI flash descriptor files:

```python
def run(self):
    self.logger.log("[CHIPSEC] Parsing SPI Flash Descriptor from file '{}'\n".format(self.fd_file))
    fd = read_file(self.fd_file)
    if fd:
        parse_spi_flash_descriptor(self.cs, fd)
```

Sources: [chipsec/utilcmd/spidesc_cmd.py:46-52]()

---


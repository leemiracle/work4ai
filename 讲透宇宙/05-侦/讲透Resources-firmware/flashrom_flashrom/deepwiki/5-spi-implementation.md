<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 5 SPI Implementation · fetched 2026-11-16 -->

# SPI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ichspi.c](ichspi.c)
- [it87spi.c](it87spi.c)
- [sb600spi.c](sb600spi.c)
- [spi.c](spi.c)
- [wbsio_spi.c](wbsio_spi.c)

</details>



This document describes the Serial Peripheral Interface (SPI) communication framework in flashrom and its various hardware-specific implementations. It covers the architecture of the SPI subsystem, the interface that SPI masters must implement, and how different chipset and Super I/O controllers interact with flash chips through SPI.

For information about specific chipset SPI controllers like Intel ICH and AMD SB600, see [Chipset SPI Controllers](#5.1). For information about software-based SPI implementations, see [Bitbanging SPI Implementation](#5.2).

## SPI Framework Architecture

The SPI framework provides a unified interface for communicating with SPI flash chips through various hardware controllers. It abstracts the hardware-specific details and provides a common set of functions for the rest of flashrom to use when accessing flash chips.

```mermaid
graph TD
    User["User"] --> Core["flashrom.c Core"]
    Core --> SPI_Framework["SPI Framework (spi.c)"]
    
    SPI_Framework --> SPI_Master["SPI Master Interface"]
    SPI_Framework --> SPI_Command["spi_send_command()"]
    SPI_Framework --> SPI_Read["spi_chip_read()"]
    SPI_Framework --> SPI_Write["spi_chip_write_256()"]
    
    SPI_Master --> ICH["Intel ICH SPI (ichspi.c)"]
    SPI_Master --> SB600["AMD SB600 SPI (sb600spi.c)"]
    SPI_Master --> IT87["ITE IT87 SPI (it87spi.c)"]
    SPI_Master --> WBSIO["Winbond WBSIO SPI (wbsio_spi.c)"]
    
    ICH --> Flash["Flash Chip"]
    SB600 --> Flash
    IT87 --> Flash
    WBSIO --> Flash
```

Sources: [spi.c:1-232](), [ichspi.c:1-1830](), [sb600spi.c:1-814](), [it87spi.c:1-470](), [wbsio_spi.c:1-219]()

## SPI Master Interface

The SPI master interface is the core abstraction of the SPI framework. Each hardware-specific SPI implementation must provide a set of functions that conform to this interface. These functions are collected in the `spi_master` structure.

```mermaid
classDiagram
    class spi_master {
        +unsigned int max_data_read
        +unsigned int max_data_write
        +command()
        +multicommand()
        +read()
        +write_256()
        +write_aai()
        +shutdown()
        +probe_opcode()
        +void* data
    }

    class flashctx {
        +struct flashchip* chip
        +uint8_t* virtual_memory
        +struct master* mst
    }

    flashctx --> spi_master : uses

    class ich_spi_master {
        +command()
        +read()
        +write_256()
        +shutdown()
    }

    class sb600_spi_master {
        +command()
        +read()
        +write_256()
        +shutdown()
    }

    class it87_spi_master {
        +command()
        +read()
        +write_256()
        +write_aai()
        +shutdown()
    }

    class wbsio_spi_master {
        +command()
        +read()
        +write_256()
        +write_aai()
        +shutdown()
    }

    spi_master <|-- ich_spi_master : implements
    spi_master <|-- sb600_spi_master : implements
    spi_master <|-- it87_spi_master : implements
    spi_master <|-- wbsio_spi_master : implements
```

The key functions in the SPI master interface are:

| Function | Purpose |
|----------|---------|
| `command` | Sends a command to the SPI chip |
| `multicommand` | Sends multiple commands to the SPI chip |
| `read` | Reads data from the SPI chip |
| `write_256` | Writes up to 256 bytes to the SPI chip |
| `write_aai` | Writes data using the AAI protocol |
| `shutdown` | Cleans up and releases resources |
| `probe_opcode` | Checks if an opcode is supported |

SPI masters are registered with the system using the `register_spi_master()` function, which ensures the required functions are implemented:

```c
int register_spi_master(const struct spi_master *mst, void *data);
```

Sources: [spi.c:146-170](), [spi.c:28-68]()

## SPI Command Flow

The following sequence diagram illustrates how SPI commands flow through the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Core as "Flashrom Core"
    participant SPI as "SPI Framework"
    participant Master as "SPI Master"
    participant HW as "Hardware"
    participant Flash as "Flash Chip"
    
    User->>Core: Issue flash operation
    Core->>SPI: spi_send_command(writecnt, readcnt, writearr, readarr)
    Note over SPI: Check which SPI master to use
    SPI->>Master: master->command(writecnt, readcnt, writearr, readarr)
    Note over Master: Process command
    Master->>HW: Hardware-specific command
    HW->>Flash: SPI protocol command
    Flash-->>HW: Response
    HW-->>Master: Data
    Master-->>SPI: Result
    SPI-->>Core: Status
    Core-->>User: Operation result
```

Sources: [spi.c:61-68](), [spi.c:29-48]()

## SPI Master Implementations

Flashrom includes several SPI master implementations for different hardware platforms:

### Intel ICH SPI

The Intel ICH (I/O Controller Hub) SPI implementation handles communication with flash chips through Intel chipsets. It supports various Intel chipset generations from ICH7 through to modern platforms.

Key features:
- Hardware sequencing (HWSeq) for automatic SPI operations
- Software sequencing (SWSeq) for manual SPI operations
- OPCODE programming - the ability to define which SPI commands are allowed
- Memory-mapped access to flash contents
- Protected regions and flash descriptor

The implementation is structured as follows:

```mermaid
graph TD
    subgraph ICH_SPI_Implementation
        ICH_Init["ich_init_opcodes()"]
        ICH_Send["ich_spi_send_command()"]
        ICH_Run["run_opcode()"]
        ICH_Run7["ich7_run_opcode()"]
        ICH_Run9["ich9_run_opcode()"]
        ICH_Set_BBAR["ich_set_bbar()"]
    end
    
    ICH_Init --> ICH_Send
    ICH_Send --> ICH_Run
    ICH_Run --> ICH_Run7
    ICH_Run --> ICH_Run9
    
    subgraph Hardware_Interaction
        ICH_Fill["ich_fill_data()"]
        ICH_Read["ich_read_data()"]
        Gen7_Exec["execute_command()"]
        Gen9_Exec["execute_command()"]
    end
    
    ICH_Run7 --> ICH_Fill
    ICH_Run7 --> ICH_Read
    ICH_Run7 --> Gen7_Exec
    
    ICH_Run9 --> ICH_Fill
    ICH_Run9 --> ICH_Read
    ICH_Run9 --> Gen9_Exec
```

Sources: [ichspi.c:113-1830](), [ichspi.c:267-448](), [ichspi.c:798-826](), [ichspi.c:833-872](), [ichspi.c:874-988](), [ichspi.c:990-1111]()

### AMD SB600 SPI

The AMD SB600 (Southbridge) SPI implementation handles communication with flash chips through AMD chipsets. It supports various AMD chipset generations from SB600 through to modern platforms.

Key features:
- FIFO-based command system with separate implementations for older and newer chipsets
- Memory-mapped access to flash contents
- Speed and read mode configuration
- IMC (Integrated Microcontroller) handling

The implementation is structured as follows:

```mermaid
graph TD
    subgraph SB600_SPI_Implementation
        SB600_Probe["sb600_probe_spi()"]
        SB600_Send["sb600_spi_send_command()"]
        SPI100_Send["spi100_spi_send_command()"]
        SB600_Reset["reset_internal_fifo_pointer()"]
        SB600_Execute["execute_command()"]
        SPI100_Execute["execute_spi100_command()"]
    end
    
    SB600_Probe --> SB600_Send
    SB600_Probe --> SPI100_Send
    SB600_Send --> SB600_Reset
    SB600_Send --> SB600_Execute
    SPI100_Send --> SPI100_Execute
    
    subgraph Hardware_Interaction
        SB600_Fill["Fill FIFO"]
        SB600_Read["Read FIFO"]
        SPI100_Fill["Fill Buffer"]
        SPI100_Read["Read Buffer"]
    end
    
    SB600_Send --> SB600_Fill
    SB600_Send --> SB600_Read
    SPI100_Send --> SPI100_Fill
    SPI100_Send --> SPI100_Read
```

Sources: [sb600spi.c:155-305](), [sb600spi.c:305-344](), [sb600spi.c:630-814]()

### ITE IT87 SPI

The ITE IT87 SPI implementation handles communication with flash chips through ITE Super I/O controllers. It supports various ITE Super I/O chips including IT8705, IT8716, and newer models.

Key features:
- Limited data read size (maximum 3 bytes at once)
- Memory-mapped access for smaller flash chips
- Support for page program operations
- Super I/O configuration handling

The implementation is structured as follows:

```mermaid
graph TD
    subgraph IT87_SPI_Implementation
        IT87_Probe["it87spi_probe()"]
        IT87_Send["it8716f_spi_send_command()"]
        IT87_Read["it8716f_spi_chip_read()"]
        IT87_Write["it8716f_spi_chip_write_256()"]
        IT87_Page["it8716f_spi_page_program()"]
    end
    
    IT87_Probe --> IT87_Send
    IT87_Probe --> IT87_Read
    IT87_Probe --> IT87_Write
    IT87_Write --> IT87_Page
    
    subgraph Hardware_Interaction
        IT87_IO["Super I/O Port Access"]
        IT87_MM["Memory-Mapped Access"]
    end
    
    IT87_Send --> IT87_IO
    IT87_Read --> IT87_MM
    IT87_Read --> IT87_IO
    IT87_Page --> IT87_MM
    IT87_Page --> IT87_IO
```

Sources: [it87spi.c:162-304](), [it87spi.c:237-258](), [it87spi.c:324-442]()

### Winbond WBSIO SPI

The Winbond WBSIO (Winbond Super I/O) SPI implementation handles communication with flash chips through Winbond Super I/O controllers. It supports various Winbond Super I/O chips including W83627DHG.

Key features:
- Limited address space (20-bit addresses only)
- 11 different command modes
- Memory-mapped access for reading
- Super I/O configuration handling

The implementation is structured as follows:

```mermaid
graph TD
    subgraph WBSIO_SPI_Implementation
        WBSIO_Check["wbsio_check_for_spi()"]
        WBSIO_Get["wbsio_get_spibase()"]
        WBSIO_Send["wbsio_spi_send_command()"]
        WBSIO_Read["wbsio_spi_read()"]
    end
    
    WBSIO_Check --> WBSIO_Get
    WBSIO_Check --> WBSIO_Send
    WBSIO_Check --> WBSIO_Read
    
    subgraph Hardware_Interaction
        WBSIO_IO["Super I/O Port Access"]
        WBSIO_MM["Memory-Mapped Access"]
    end
    
    WBSIO_Get --> WBSIO_IO
    WBSIO_Send --> WBSIO_IO
    WBSIO_Read --> WBSIO_MM
```

Sources: [wbsio_spi.c:32-169](), [wbsio_spi.c:171-177](), [wbsio_spi.c:196-218]()

## Common SPI Command Implementation

The SPI framework provides default implementations for common operations that can be used by SPI masters that don't need custom implementations:

| Function | Purpose |
|----------|---------|
| `default_spi_send_command` | Default implementation of the command function |
| `default_spi_send_multicommand` | Default implementation of the multicommand function |
| `default_spi_read` | Default implementation of the read function |
| `default_spi_write_256` | Default implementation of the write_256 function |
| `default_spi_write_aai` | Default implementation of the write_aai function |

These default implementations handle the common cases and provide a foundation for SPI master implementations to build upon.

Sources: [spi.c:29-100]()

## SPI Master Registration

SPI masters are registered with the system using the `register_spi_master()` function, which adds the SPI master to the list of available programming methods. This function ensures that the required functions are implemented and initializes the master data.

```c
int register_spi_master(const struct spi_master *mst, void *data);
```

Each SPI master implementation calls this function during initialization to make itself available to the flashrom core.

Sources: [spi.c:146-170](), [sb600spi.c:807-811](), [it87spi.c:440](), [wbsio_spi.c:217]()

---


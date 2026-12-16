<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 7 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_classic.c](cli_classic.c)
- [developerbox_spi.c](developerbox_spi.c)
- [include/flash.h](include/flash.h)
- [include/usbdev.h](include/usbdev.h)
- [layout.c](layout.c)
- [mcp6x_spi.c](mcp6x_spi.c)
- [pony_spi.c](pony_spi.c)
- [rayer_spi.c](rayer_spi.c)
- [stlinkv3_spi.c](stlinkv3_spi.c)
- [udelay.c](udelay.c)
- [usbdev.c](usbdev.c)

</details>



The flashrom Command-Line Interface (CLI) provides users with a comprehensive set of tools to interact with flash chips for reading, writing, verifying, erasing, and configuring write protection settings. This document explains the command-line options and their usage, illustrating how to perform various operations effectively.

For information about programmatic access to flashrom functionality, see the [Library API](#10) page.

## Command-Line Architecture

```mermaid
graph TD
    subgraph "User Interaction"
        User["User"]
        Args["Command Line Arguments"]
    end

    subgraph "Parsing and Validation"
        Parser["Option Parser\nparse_options()"]
        Validator["Argument Validator\ncli_classic_validate_singleop()"]
        Options["Options Structure\nstruct cli_options"]
    end

    subgraph "Core Operations"
        ReadOp["Read\ndo_read()"]
        WriteOp["Write\ndo_write()"]
        VerifyOp["Verify\ndo_verify()"]
        ExtractOp["Extract\ndo_extract()"]
        EraseOp["Erase\nerase_flash()"]
        WPOp["Write Protection\nwp_cli()"]
    end

    subgraph "Flash Access"
        Flash["Flash Chip Access"]
        Layout["Layout System"]
    end

    User --> Args
    Args --> Parser
    Parser --> Validator
    Parser --> Options
    Options --> ReadOp
    Options --> WriteOp
    Options --> VerifyOp
    Options --> ExtractOp
    Options --> EraseOp
    Options --> WPOp

    ReadOp --> Flash
    WriteOp --> Flash
    VerifyOp --> Flash
    ExtractOp --> Flash
    EraseOp --> Flash
    WPOp --> Flash

    ReadOp --> Layout
    WriteOp --> Layout
    VerifyOp --> Layout
    ExtractOp --> Layout
```

Sources: [cli_classic.c:1047-1104](), [cli_classic.c:784-1032]()

## Command-Line Options

Flashrom's CLI provides numerous options that control its behavior:

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-h` | `--help` | Display help message |
| `-R` | `--version` | Display flashrom version |
| `-r` | `--read [<file>]` | Read flash and save to a file |
| `-w` | `--write [<file>|-]` | Write a file to flash |
| `-v` | `--verify [<file>|-]` | Verify flash against a file |
| `-E` | `--erase` | Erase flash memory |
| `-V` | `--verbose` | Increase verbosity (can be stacked: -VVV) |
| `-c` | `--chip <chipname>` | Probe only for a specific flash chip |
| `-f` | `--force` | Force operations despite warnings |
| `-n` | `--noverify` | Don't auto-verify after write |
| `-N` | `--noverify-all` | Verify only included regions |
| `-x` | `--extract` | Extract regions to files |
| `-l` | `--layout <layoutfile>` | Read ROM layout from a file |
| `-i` | `--include <region>[:<file>]` | Only read/write image region from layout |
| `-p` | `--programmer <name>[:<params>]` | Specify the programmer device |
| `-o` | `--output <logfile>` | Log output to a file |
| | `--ifd` | Read layout from Intel Firmware Descriptor |
| | `--fmap` | Read ROM layout from fmap embedded in ROM |
| | `--fmap-file <file>` | Read ROM layout from fmap in specified file |
| | `--wp-status` | Show write protection status |
| | `--wp-list` | List supported write protection ranges |
| | `--wp-enable` | Enable write protection |
| | `--wp-disable` | Disable write protection |
| | `--wp-range=<start>,<len>` | Set write protection range |
| | `--wp-region <region>` | Set write protection region |
| | `--flash-name` | Display detected flash name |
| | `--flash-size` | Display detected flash size |
| | `--progress` | Show progress percentage |

Sources: [cli_classic.c:107-180](), [cli_classic.c:1059-1104]()

## Command-Line Parsing Flow

The command-line interface follows a specific flow for parsing and validating arguments:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main()"
    participant Parser as "parse_options()"
    participant Validator as "cli_classic_validate_singleop()"
    participant Operations as "Flash Operations"

    User->>Main: Execute with arguments
    Main->>Parser: Pass arguments
    loop For each argument
        Parser->>Validator: Check if operation already specified
        Validator-->>Parser: Valid/invalid operation combination
        Parser->>Parser: Store option in options structure
    end
    Parser-->>Main: Return parsed options
    Main->>Operations: Execute requested operation
    Operations-->>Main: Return operation result
    Main-->>User: Exit with status code
```

Sources: [cli_classic.c:784-1032](), [cli_classic.c:191-196]()

## Core Operations

### Read Operation

Reads flash memory content and saves it to a file.

Example usage:
```
flashrom -r backup.bin
flashrom -l layout.file -i bios -r bios.bin
```

The implementation:
1. Allocates buffer for flash content
2. Reads flash using `flashrom_image_read()`
3. Writes buffer to specified file(s)

Sources: [cli_classic.c:637-662]()

### Write Operation

Writes data from a file to the flash memory.

Example usage:
```
flashrom -w new_image.bin
flashrom -l layout.file -i bios -w new_bios.bin
```

The implementation:
1. Allocates buffers for content
2. Reads data from file(s)
3. Writes to flash using `flashrom_image_write()`

Sources: [cli_classic.c:670-706]()

### Verify Operation

Compares flash content with a file to ensure they match.

Example usage:
```
flashrom -v image.bin
flashrom -l layout.file -i bios -v bios.bin
```

The implementation:
1. Allocates buffer for expected content
2. Reads data from file(s)
3. Verifies using `flashrom_image_verify()`

Sources: [cli_classic.c:708-736]()

### Extract Operation

Extracts regions from flash to individual files.

Example usage:
```
flashrom -l layout.file -x
```

The implementation:
1. Prepares layout for extraction
2. Reads flash content
3. Writes regions to files

Sources: [cli_classic.c:664-668](), [layout.c:374-385]()

## Layout System

The layout system allows operating on specific regions of flash memory.

```mermaid
graph TD
    subgraph "Layout Sources"
        LayoutFile["Layout File (.layout)"]
        IFD["Intel Firmware Descriptor"]
        FMAP["Flash Map (FMAP)"]
    end

    subgraph "Layout Processing"
        Parser["Layout Parser\nlayout_from_file()"]
        IncludeArgs["Include Arguments\n-i region:file"]
        RegInclude["Register Include\nregister_include_arg()"]
        ProcessArgs["Process Arguments\nprocess_include_args()"]
    end

    subgraph "Layout Structure"
        Layout["Layout Structure\nstruct flashrom_layout"]
        Entries["ROM Entries\nstruct romentry"]
        Regions["Flash Regions\nstruct flash_region"]
    end

    subgraph "Operations"
        ReadRegion["Read Region"]
        WriteRegion["Write Region"]
        VerifyRegion["Verify Region"]
        ExtractRegion["Extract Region"]
    end

    LayoutFile --> Parser
    IFD --> Layout
    FMAP --> Layout
    Parser --> Layout
    IncludeArgs --> RegInclude
    RegInclude --> ProcessArgs
    ProcessArgs --> Layout
    
    Layout --> Entries
    Entries --> Regions
    
    Layout --> ReadRegion
    Layout --> WriteRegion
    Layout --> VerifyRegion
    Layout --> ExtractRegion
```

Sources: [layout.c:28-31](), [layout.c:71-114]()

### Layout File Format

A layout file defines regions in the flash with their start and end addresses:

```
<start_address>:<end_address> <region_name>
```

Example layout file:
```
0x00000000:0x00007fff bootloader
0x00008000:0x0000ffff nvram
0x00010000:0x001fffff kernel
```

Sources: [layout.c:71-114]()

### Include Arguments

Include arguments (`-i` or `--include`) specify which regions to operate on:

```
-i <region_name>[:<file_name>]
```

Examples:
```
flashrom -l layout.file -i bootloader -r bootloader.bin
flashrom -l layout.file -i bootloader:new_bootloader.bin -w dummy.bin
```

Sources: [cli_classic.c:556-590](), [layout.c:162-195]()

## Write Protection Interface

The write protection interface manages write protection features of flash chips.

```mermaid
graph TD
    subgraph "WP Commands"
        Status["--wp-status\nShow current WP status"]
        List["--wp-list\nList available WP ranges"]
        Enable["--wp-enable\nEnable write protection"]
        Disable["--wp-disable\nDisable write protection"]
        Range["--wp-range=<start>,<len>\nSet protection range"]
        Region["--wp-region <region>\nProtect a layout region"]
    end

    subgraph "WP Processing"
        WP_CLI["wp_cli()\nProcesses WP commands"]
        Parse["parse_wp_range()\nParses range parameters"]
        Print["print_wp_range()\nHuman-readable display"]
        GetRanges["flashrom_wp_get_available_ranges()"]
        ReadCfg["flashrom_wp_read_cfg()"]
        WriteCfg["flashrom_wp_write_cfg()"]
    end

    subgraph "Hardware Protection"
        Mode["Protection Mode\n- Disabled\n- Hardware\n- Power Cycle\n- Permanent"]
        Ranges["Protection Ranges\nStart address and length"]
    end

    Status --> WP_CLI
    List --> WP_CLI
    Enable --> WP_CLI
    Disable --> WP_CLI
    Range --> Parse
    Parse --> WP_CLI
    Region --> WP_CLI
    
    WP_CLI --> GetRanges
    WP_CLI --> ReadCfg
    WP_CLI --> WriteCfg
    WP_CLI --> Print
    
    GetRanges --> Ranges
    ReadCfg --> Mode
    ReadCfg --> Ranges
    WriteCfg --> Mode
    WriteCfg --> Ranges
```

Sources: [cli_classic.c:301-450](), [cli_classic.c:220-299]()

### Write Protection Commands

- `--wp-status`: Shows current write protection status
- `--wp-list`: Lists supported protection ranges
- `--wp-enable`: Enables hardware write protection
- `--wp-disable`: Disables write protection
- `--wp-range=<start>,<len>`: Sets protection range
- `--wp-region <region>`: Protects a specific region

Example:
```
flashrom --wp-status
flashrom --wp-enable
flashrom --wp-range=0x0,0x1000
```

Sources: [cli_classic.c:301-450]()

## Programmer Selection

Specify programmer devices using the `-p` option:

```
flashrom -p <programmer_name>[:<parameters>]
```

Examples:
```
flashrom -p internal
flashrom -p ch341a_spi
flashrom -p serprog:dev=/dev/ttyUSB0:115200
```

List supported programmers:
```
flashrom -L
```

Sources: [cli_classic.c:924-966](), [cli_classic.c:172-175]()

## USB Device Communication

For programmers that use USB, flashrom supports device selection:

```mermaid
graph TD
    subgraph "USB Device Selection"
        Option["Programmer Option\n-p programmer"]
        Serial["Serial Number Selection\nserial=xyz"]
        VidPid["VID/PID Detection"]
    end

    subgraph "USB Communication"
        Context["libusb Context"]
        DevList["USB Device List"]
        DevHandle["Device Handle"]
        BulkTransfer["Bulk Transfer\nCommand/Response"]
    end

    Option --> Serial
    Option --> VidPid
    Serial --> Context
    VidPid --> Context
    Context --> DevList
    DevList --> DevHandle
    DevHandle --> BulkTransfer
```

Many programmers support serial number selection:
```
flashrom -p stlinkv3_spi:serial=0123456789
```

Sources: [usbdev.c:93-117](), [stlinkv3_spi.c:492-520]()

## Examples of Common Operations

### Basic Read and Write

Reading the entire flash:
```
flashrom -r backup.bin
```

Writing a new image:
```
flashrom -w new_image.bin
```

Verify flash contents:
```
flashrom -v image.bin
```

### Working with Regions

Reading a specific region:
```
flashrom -l layout.file -i bootloader -r bootloader.bin
```

Writing to a specific region:
```
flashrom -l layout.file -i bootloader:new_bootloader.bin -w dummy.bin
```

Extracting all regions:
```
flashrom -l layout.file -x
```

### Advanced Operations

Force operations despite warnings:
```
flashrom -f -w new_image.bin
```

Erase the entire flash:
```
flashrom -E
```

Get flash information:
```
flashrom --flash-name
flashrom --flash-size
```

## Supported Programmer Types

Flashrom supports various types of programmer hardware:

| Type | Description | Examples |
|------|-------------|----------|
| Internal | Uses motherboard chipset | `internal`, `it87spi` |
| USB | External USB programmers | `ch341a_spi`, `stlinkv3_spi` |
| Serial | Serial port programmers | `serprog`, `buspirate_spi` |
| Parallel | Parallel port programmers | `rayer_spi`, `pony_spi` |
| Bitbang | Custom GPIO-controlled | `linux_spi`, `dediprog` |

Sources: [rayer_spi.c:230-237](), [pony_spi.c:202-226](), [stlinkv3_spi.c:117-121]()

## Error Handling

The CLI includes robust error handling:

1. Validation of command-line arguments
2. Checking file operations for errors
3. Detailed error messages with varying verbosity levels
4. Graceful handling of hardware limitations

Source: [cli_classic.c:183-196]()

## Conclusion

The flashrom command-line interface provides a powerful and flexible way to interact with flash chips. With support for various programmers, layout-based region operations, and comprehensive write protection management, it offers a complete solution for flash memory operations in different scenarios.

Sources: [cli_classic.c:1-1104](), [layout.c:1-499]()

---


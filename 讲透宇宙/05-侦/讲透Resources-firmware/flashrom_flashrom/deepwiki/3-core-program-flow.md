<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 3 Core Program Flow · fetched 2026-11-16 -->

# Core Program Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_classic.c](cli_classic.c)
- [flashrom.c](flashrom.c)
- [include/flash.h](include/flash.h)
- [layout.c](layout.c)
- [udelay.c](udelay.c)

</details>



This document explains the main execution flow and operation of the flashrom utility. It covers the initialization process, programmer setup, flash chip identification, and the execution of operations like reading, writing, and erasing. For information about specific operations like reading or writing, see [Read, Write, and Erase Operations](#3.1). For information about layout management, see [Layout Management](#3.2).

## Overview of Execution Flow

Flashrom follows a structured execution flow from program invocation to completion:

```mermaid
flowchart TD
    A["Program Start"] --> B["Command Line Parsing"]
    B --> C["Programmer Initialization"]
    C --> D["Flash Chip Probing"]
    D --> E["Operation Setup"]
    E --> F["Operation Execution\n(Read/Write/Erase/Verify)"]
    F --> G["Operation Finalization"]
    G --> H["Program Shutdown"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H defaultStyle;
```

Sources: [flashrom.c:133-188](), [cli_classic.c:1046-1568]()

## Command Line Processing

The command-line interface is the primary entry point for flashrom. It processes arguments to determine which operations to perform and how to configure them.

```mermaid
flowchart TD
    A["main()"] --> B["parse_options()"]
    B --> C["Check for Required Arguments"]
    C --> D["Initialize Logging"]
    D --> E["Open Layout File (if specified)"]
    E --> F["Process Include Arguments"]
    F --> G["Initialize Programmer"]
    G --> H["Execute Operations"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H defaultStyle;
```

The main function parses command-line options, determines the operations to perform (read, write, verify, erase), and sets up the necessary environment. Command-line options include:

- `-r/--read`: Read from flash to file
- `-w/--write`: Write to flash from file
- `-v/--verify`: Verify flash contents against file
- `-E/--erase`: Erase flash memory
- `-p/--programmer`: Specify which programmer to use
- `-c/--chip`: Specify the chip to probe for
- `-l/--layout`: Specify a layout file for operations
- `-i/--include`: Specify regions to operate on

Sources: [cli_classic.c:784-1035](), [cli_classic.c:107-181]()

## Programmer Initialization

The programmer is the interface between flashrom and the physical flash chip. It needs to be initialized before any operations can take place.

```mermaid
flowchart TD
    A["programmer_init()"] --> B["Set Default Values"]
    B --> C["Initialize max_rom_decode"]
    C --> D["Set flashbase"]
    D --> E["Allow registering shutdown functions"]
    E --> F["Call programmer's init function"]
    F --> G["Check for unhandled parameters"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G defaultStyle;
```

Key aspects of programmer initialization:

1. Sets up default values for global variables
2. Configures memory mapping parameters
3. Enables registration of functions to be called during shutdown
4. Calls the specific initialization function for the selected programmer
5. Validates that all programmer parameters have been handled

Sources: [flashrom.c:133-188]()

## Flash Chip Probing and Identification

After programmer initialization, flashrom needs to identify the flash chip to perform operations correctly. This is done through the `probe_flash()` function.

```mermaid
flowchart TD
    A["probe_flash()"] --> B["Iterate Through flashchips Array"]
    B --> C["Check Bus Compatibility"]
    C --> D{"Chip Matches Requested?"}
    D -->|"Yes"| E["Allocate flashctx"]
    D -->|"No"| B
    E --> F["map_flash()"]
    F --> G["Call Chip's probe Function"]
    G --> H{"Probe Successful?"}
    H -->|"Yes"| I["Setup Chip Configuration"]
    H -->|"No"| J["Unmap & Try Next Chip"]
    J --> B
    I --> K["Return Success"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K defaultStyle;
```

The probing process:

1. Iterates through a database of known flash chips
2. Checks that the chip's bus type is compatible with the programmer
3. Maps the chip's memory for access
4. Calls the appropriate probe function for the chip (JEDEC, SPI RDID, etc.)
5. If successful, initializes the chip's configuration
6. If unsuccessful, unmaps memory and tries the next chip

Sources: [flashrom.c:1107-1198]()

## Memory Mapping

Flash memory must be mapped into the program's address space before operations can be performed.

```mermaid
flowchart TD
    A["map_flash()"] --> B["Initialize Virtual Pointers"]
    B --> C{"Chip Size > 0?"}
    C -->|"No"| D["Return Success"]
    C -->|"Yes"| E["Calculate Base Address"]
    E --> F["Call master_map_flash_region()"]
    F --> G{"Mapping Failed?"}
    G -->|"Yes"| H["Return Error"]
    G -->|"No"| I["Set physical/virtual Memory"]
    I --> J{"Chip Has Registers?"}
    J -->|"Yes"| K["Map Register Space"]
    J -->|"No"| D
    K --> D

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K defaultStyle;
```

Key aspects of memory mapping:

1. Calculates the base address for the flash chip
2. Maps the flash memory into the program's address space
3. Optionally maps register space for chips that require it
4. Sets up physical and virtual memory pointers for later access

Sources: [flashrom.c:897-935]()

## Operation Execution

Once the flash chip is identified and mapped, flashrom can perform the requested operations.

### Reading

```mermaid
flowchart TD
    A["do_read()"] --> B["Allocate Buffer"]
    B --> C["Call flashrom_image_read()"]
    C --> D["Get Flash Regions"]
    D --> E{"Any Unreadable Regions?"}
    E -->|"Yes"| F["Skip or Fill with Erased Value"]
    E -->|"No"| G["Read Each Region"]
    F --> H["Write to Files"]
    G --> H
    H --> I["Free Buffer & Return"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I defaultStyle;
```

Sources: [cli_classic.c:637-669](), [flashrom.c:591-632]()

### Writing

```mermaid
flowchart TD
    A["do_write()"] --> B["Allocate Buffers"]
    B --> C["Read Content from Files"]
    C --> D["Read Reference Content if Needed"]
    D --> E["Call flashrom_image_write()"]
    E --> F["Check for Unwritable Regions"]
    F --> G["Get Write Range"]
    G --> H{"Need Erase?"}
    H -->|"Yes"| I["Erase Required Blocks"]
    H -->|"No"| J["Write Content"]
    I --> J
    J --> K["Verify if Requested"]
    K --> L["Free Buffers & Return"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K,L defaultStyle;
```

Sources: [cli_classic.c:670-736](), [flashrom.c:1035-1073]()

### Verification

```mermaid
flowchart TD
    A["do_verify()"] --> B["Allocate Buffer"]
    B --> C["Read Content from Files"]
    C --> D["Call flashrom_image_verify()"]
    D --> E["For Each Region"]
    E --> F{"Region Readable?"}
    F -->|"No"| G["Skip or Error"]
    F -->|"Yes"| H["Read Flash Content"]
    H --> I["Compare with Expected"]
    I --> J["Report Differences"]
    J --> K["Free Buffer & Return"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K defaultStyle;
```

Sources: [cli_classic.c:708-736](), [flashrom.c:641-705]()

### Erasing

```mermaid
flowchart TD
    A["erase_flash()"] --> B["Find Usable Erasers"]
    B --> C["Select Best Eraser"]
    C --> D["For Each Region"]
    D --> E{"Region Writable?"}
    E -->|"No"| F["Skip Region"]
    E -->|"Yes"| G["Calculate Blocks to Erase"]
    G --> H["Call Block Erase Function"]
    H --> I["Update Progress"]
    I --> J["Return Success/Failure"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J defaultStyle;
```

Sources: [erasure_layout.c]() (Not shown in provided files, but referenced)

## Layout Management

Flashrom allows operations on specific regions of the flash chip through layout management.

```mermaid
flowchart TD
    A["Layout System"] --> B["Default Layout\n(Entire Flash)"]
    A --> C["Custom Layout\n(User-defined Regions)"]
    
    B --> D["flashrom_layout_new()"]
    C --> E["layout_from_file()"]
    
    D --> F["flashrom_layout_add_region()"]
    E --> F
    
    F --> G["Include/Exclude\nRegions for Operations"]
    G --> H["flashrom_layout_include_region()"]
    G --> I["flashrom_layout_exclude_region()"]
    
    H --> J["Operations Target\nOnly Included Regions"]
    I --> J

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J defaultStyle;
```

The layout system allows:

1. Creating a default layout covering the entire flash
2. Loading custom layouts from files
3. Including or excluding specific regions for operations
4. Extracting specific regions to separate files

Sources: [layout.c:38-499](), [flashrom.c:979-988]()

## Program Shutdown and Cleanup

Flashrom has a structured shutdown process to ensure all resources are properly released.

```mermaid
flowchart TD
    A["finalize_flash_access()"] --> B["Restore Chip State"]
    A --> C["unmap_flash()"]
    
    C --> D["Unmap Flash Memory"]
    C --> E["Unmap Register Space"]
    
    F["programmer_shutdown()"] --> G["Disable Registration"]
    G --> H["For Each Registered Function"]
    H --> I["Call Shutdown Function"]
    I --> J["Clean Up Resources"]
    
    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J defaultStyle;
```

Key aspects of shutdown:

1. Restoring the chip to a known good state
2. Unmapping flash memory and register space
3. Calling all registered shutdown functions
4. Releasing allocated resources

Sources: [flashrom.c:196-209](), [flashrom.c:882-895]()

## Error Handling and Progress Reporting

Flashrom has robust error handling and progress reporting mechanisms throughout its operation.

```mermaid
flowchart LR
    A["Operation Functions"] --> B["Return Status Codes"]
    A --> C["Error Messages"]
    
    D["Progress Tracking"] --> E["init_progress()"]
    D --> F["update_progress()"]
    
    E --> G["Progress Callback"]
    F --> G
    
    G --> H["CLI Progress Display"]
    G --> I["Library API Progress"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I defaultStyle;
```

Error handling includes:

1. Consistent return codes across functions
2. Detailed error messages through logging functions
3. Proper cleanup on error paths

Progress reporting includes:

1. Initializing progress counters for operations
2. Updating progress during long-running operations
3. Callback mechanism for different interfaces

Sources: [flashrom.c:768-769](), [libflashrom.c]() (Not shown in provided files, but referenced)

## Interaction Between Components

The following diagram shows how the different components of flashrom interact during normal operation:

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface\n(cli_classic.c)"]
    CLI --> Core["Core Logic\n(flashrom.c)"]
    Core --> Probe["Chip Probing\n(probe_*)"]
    Core --> Map["Memory Mapping"]
    Core --> Operations["Operations\n(read, write, erase, verify)"]
    
    Probe --> FlashDB["Flashchips Database"]
    Operations --> Layout["Layout System\n(layout.c)"]
    
    Core --> Programmer["Programmer Interface"]
    Programmer --> Masters["Bus Masters\n(SPI, Parallel, etc)"]
    Masters --> Hardware["Flash Chip Hardware"]
    
    Operations --> Progress["Progress Reporting"]
    Operations --> ErrorHandling["Error Handling"]
    
    classDef defaultStyle stroke-width:1px,stroke:#333;
    class User,CLI,Core,Probe,Map,Operations,FlashDB,Layout,Programmer,Masters,Hardware,Progress,ErrorHandling defaultStyle;
```

Sources: [flashrom.c](), [cli_classic.c](), [layout.c](), [include/flash.h]()

## Timing and Delays

Flashrom uses a delay mechanism for operations that require precise timing:

```mermaid
flowchart TD
    A["programmer_delay()"] --> B{"Flash Context Available?"}
    B -->|"Yes"| C{"SPI Bus?"}
    B -->|"No"| D["default_delay()"]
    
    C -->|"Yes"| E{"Has SPI delay function?"}
    C -->|"No"| F{"Parallel Bus?"}
    
    E -->|"Yes"| G["Call SPI delay function"]
    E -->|"No"| D
    
    F -->|"Yes"| H{"Has Parallel delay function?"}
    F -->|"No"| I{"PROG Bus?"}
    
    H -->|"Yes"| J["Call Parallel delay function"]
    H -->|"No"| D
    
    I -->|"Yes"| K{"Has Opaque delay function?"}
    I -->|"No"| D
    
    K -->|"Yes"| L["Call Opaque delay function"]
    K -->|"No"| D
    
    D --> M{"Delay < min_sleep?"}
    M -->|"Yes"| N["Busy wait with clock"]
    M -->|"No"| O["Sleep function"]

    classDef defaultStyle stroke-width:1px,stroke:#333;
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O defaultStyle;
```

The delay mechanism:

1. Uses the most appropriate delay function based on the programmer type
2. Falls back to a default implementation if no specific function is available
3. For short delays, uses a busy-wait approach for precision
4. For longer delays, uses the system's sleep function

Sources: [flashrom.c:263-295](), [udelay.c:85-114]()

## Function Call Hierarchy

The following table shows the hierarchy of key function calls in flashrom's core program flow:

| Level | Function | Description |
|-------|----------|-------------|
| 1 | `main()` | Program entry point |
| 2 | &nbsp;&nbsp;`parse_options()` | Parse command-line arguments |
| 2 | &nbsp;&nbsp;`print_version()` | Print program version |
| 2 | &nbsp;&nbsp;`programmer_init()` | Initialize selected programmer |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`prog->init()` | Call programmer-specific init |
| 2 | &nbsp;&nbsp;`probe_flash()` | Identify flash chip |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`map_flash()` | Map flash memory |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`lookup_probe_func_ptr()` | Get probe function |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`probe_func()` | Call chip-specific probe |
| 2 | &nbsp;&nbsp;`do_read()`, `do_write()`, etc. | Perform requested operation |
| 3 | &nbsp;&nbsp;&nbsp;&nbsp;`read_flash()`, `write_flash()`, etc. | Low-level operations |
| 4 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`lookup_read_func_ptr()`, etc. | Get operation function pointer |
| 4 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`read_func()`, etc. | Call chip-specific function |
| 2 | &nbsp;&nbsp;`unmap_flash()` | Unmap flash memory |
| 2 | &nbsp;&nbsp;`programmer_shutdown()` | Shutdown programmer |

Sources: [flashrom.c](), [cli_classic.c:1046-1568]()

---


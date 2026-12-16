<!-- source: DeepWiki mcp.deepwiki.com · repo corna/me_cleaner · page 5 Internal Architecture · fetched 2026-11-16 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [me_cleaner.py](me_cleaner.py)

</details>



This document provides a detailed explanation of the internal architecture of me_cleaner, focusing on the core components, data structures, and processing flows that enable the firmware modification functionality. For information about how to use me_cleaner, see [Usage Guide](#3), and for details about the ME/TXE firmware structure, see [ME/TXE Firmware Structure](#4.1).

## Core Components

At its foundation, me_cleaner consists of a single Python script ([me_cleaner.py]()), which implements all the functionality needed to identify, analyze, and modify Intel ME/TXE firmware images. The script is structured around several key components that work together to process firmware images safely and effectively.

### RegionFile Class

The `RegionFile` class serves as a fundamental safety mechanism in me_cleaner, providing controlled access to specific regions of firmware images while preventing operations from affecting areas outside their intended bounds.

```mermaid
classDiagram
    class RegionFile {
        +f: file object
        +region_start: int
        +region_end: int
        +read(n)
        +readinto(b)
        +seek(offset)
        +write_to(offset, data)
        +fill_range(start, end, fill)
        +fill_all(fill)
        +move_range(offset_from, size, offset_to, fill)
        +save(filename, size)
    }
    note for RegionFile "Provides safe access to\nfirmware regions with bounds checking"
```

The `RegionFile` class encapsulates a file object and maintains the start and end boundaries of a specific region. All its methods incorporate bounds checking to ensure operations remain within the defined region:

- `read` and `readinto`: Read data from the region, checking boundaries
- `seek`: Move to a position within the region
- `write_to`: Write data at a specific offset within the region
- `fill_range`: Fill a range with a specified byte pattern
- `fill_all`: Fill the entire region with a specified byte pattern
- `move_range`: Move data from one location to another within the region
- `save`: Save a portion of the region to a new file

If any operation would extend beyond the region boundaries, an `OutOfRegionException` is raised, preventing unintended modifications to other parts of the firmware.

Sources: [me_cleaner.py:57-127]()

### Processing Workflow

The overall processing workflow in me_cleaner follows a sequential pattern of detection, analysis, and targeted modification.

```mermaid
flowchart TD
    A["Input Processing"] --> B["Firmware Type Detection"]
    B --> C["Region Identification"]
    C --> D["Partition Parsing"]
    D --> E["Module Analysis"]
    E --> F["Modification Operations"]
    
    F --> G1["Module Removal"]
    F --> G2["Partition Relocation"]
    F --> G3["Flash Descriptor Modification"]
    F --> G4["Setting Disable Bits"]
    F --> G5["Image Truncation"]
    
    subgraph "Generation-specific Handling"
        E --> E1["Gen 1: Complete Removal"]
        E --> E2["Gen 2: Keep ROMP/BUP"]
        E --> E3["Gen 3: Keep rbe/kernel/syslib/bup"]
    end
```

Sources: [me_cleaner.py:475-957]()

## Firmware Image Detection and Parsing

The first phase of me_cleaner's operation is detecting the firmware type and locating the relevant regions and structures within it.

### Firmware Type Detection

me_cleaner handles two primary types of firmware images:

1. **ME/TXE image only**: Contains just the ME/TXE firmware region
2. **Full firmware dump**: Contains the entire flash content with multiple regions

The detection logic examines the file's magic bytes to determine its type:

```mermaid
flowchart TD
    A["Read Magic Bytes"] --> B{"Magic == '$FPT'?"}
    B -->|"Yes"| C["ME/TXE Image"]
    B -->|"No"| D{"Magic == '0x5aa5f00f'?"}
    D -->|"Yes"| E["Full Firmware Dump"]
    D -->|"No"| F["Unknown Image"]
    
    C --> G["Create RegionFile\nfor entire image"]
    E --> H["Parse Flash Descriptor"]
    H --> I["Extract ME/TXE Region"]
    I --> J["Create RegionFile\nfor ME/TXE Region"]
```

Sources: [me_cleaner.py:547-596]()

### Flash Descriptor and Region Handling

For full firmware dumps, me_cleaner parses the Flash Descriptor to identify various regions, particularly the ME/TXE region:

```mermaid
flowchart TD
    A["Parse FLMAP"] --> B["Locate FRBA\n(Flash Region Base Address)"]
    B --> C["Read Flash Region Registers"]
    C --> D["Calculate Region Boundaries"]
    D --> E["Extract ME/TXE Region"]
    E --> F["Create RegionFile for ME/TXE"]
    
    subgraph "Region Calculations"
        G["flreg_to_start_end()"] --> H["Convert register value\nto start/end addresses"]
        I["start_end_to_flreg()"] --> J["Convert start/end addresses\nto register value"]
    end
```

Sources: [me_cleaner.py:467-472](), [me_cleaner.py:568-586]()

## Partition and Module Processing

After identifying the ME/TXE region, me_cleaner analyzes its internal structure, which consists of partitions and modules.

### Partition Table Parsing

The ME/TXE region starts with a Firmware Partition Table (FPT) that lists all partitions:

```mermaid
flowchart TD
    A["Locate FPT Header"] --> B["Read Entry Count"]
    B --> C["Parse Partition Entries"]
    C --> D["Identify FTPR Partition"]
    D --> E["Extract FTPR Offset and Length"]
    E --> F["Check FTPR Signature"]
```

Sources: [me_cleaner.py:618-645](), [me_cleaner.py:267-273]()

### Module Handling

The FTPR (Firmware Trusted Platform Root) partition contains modules that may need to be removed or preserved. me_cleaner implements different module handling strategies based on the ME/TXE generation:

```mermaid
flowchart TD
    A["Identify ME/TXE Generation"] --> B{"Which Generation?"}
    
    B -->|"Gen 1"| C["Remove Entire Firmware"]
    
    B -->|"Gen 2"| D["Parse Module Headers"]
    D --> E["Identify Required Modules\n(ROMP, BUP)"]
    E --> F["Remove Other Modules"]
    
    B -->|"Gen 3"| G["Parse Module List"]
    G --> H["Identify Required Modules\n(rbe, kernel, syslib, bup)"]
    H --> I["Remove Other Modules"]
```

The module removal process is handled by two key functions:
- `check_and_remove_modules()`: For generations 1 and 2
- `check_and_remove_modules_gen3()`: For generation 3

Sources: [me_cleaner.py:348-390](), [me_cleaner.py:393-455](), [me_cleaner.py:156-244]()

### Compressed Module Handling

A significant complexity in module removal is dealing with Huffman-compressed modules, which are stored in a non-contiguous manner:

```mermaid
flowchart TD
    A["Identify Compression Type"] --> B{"Is Huffman Compressed?"}
    
    B -->|"No"| C["Simple Fill with 0xFF"]
    
    B -->|"Yes"| D["Parse LLUT (Logical Layout Unit Table)"]
    D --> E["Extract Chunk Offsets"]
    E --> F["Identify Unremovable Chunks"]
    F --> G["Fill Removable Chunks with 0xFF"]
```

For Huffman-compressed modules, me_cleaner:
1. Locates the LLUT (Logical Layout Unit Table)
2. Parses chunk offsets using `get_chunks_offsets()`
3. Identifies chunks belonging to essential modules
4. Fills only removable chunks with 0xFF

Sources: [me_cleaner.py:130-153](), [me_cleaner.py:176-239]()

## Partition Relocation

To maximize space savings, me_cleaner can relocate the FTPR partition to the top of the ME/TXE region:

```mermaid
flowchart TD
    A["relocate_partition()"] --> B["Calculate New Offset"]
    B --> C["Adjust FPT Entry"]
    
    C --> D{"LLUT Present?"}
    D -->|"Yes"| E["Adjust LUT Start Offset"]
    E --> F["Adjust Huffman Start Offset"]
    F --> G["Adjust Chunk Offsets"]
    
    D -->|"No"| H["Skip LLUT Adjustments"]
    
    G --> I["Move Partition Data"]
    H --> I
```

The partition relocation process:
1. Calculates a suitable new offset for the partition
2. Updates the partition entry in the FPT
3. Adjusts LLUT and chunk offsets for Huffman-compressed modules
4. Physically moves the partition data to the new location

Sources: [me_cleaner.py:276-345]()

## Flash Descriptor Modification

For additional security, me_cleaner can modify the Flash Descriptor to remove ME/TXE read/write access to other flash regions:

```mermaid
flowchart TD
    A["Locate Flash Master Section\n(FMBA)"] --> B["Read FLMSTR2 Register"]
    
    B --> C{"ME/TXE Generation 3?"}
    C -->|"Yes"| D["Set FLMSTR2 = 0x00400500"]
    C -->|"No"| E["Modify FLMSTR2 Bits"]
    
    D --> F["Write Modified FLMSTR2"]
    E --> F
```

Sources: [me_cleaner.py:888-896]()

## ME/TXE Disabling Mechanisms

me_cleaner implements different methods to disable ME/TXE functionality, depending on the generation:

```mermaid
flowchart TD
    A["Identify ME/TXE Generation"] --> B{"Which Generation?"}
    
    B -->|"Gen 1"| C["Set meDisable bit in\nICHSTRP0 and MCHSTRP0"]
    B -->|"Gen 2"| D["Set AltMeDisable bit\nin PCHSTRP10"]
    B -->|"Gen 3"| E["Set HAP bit\nin PCHSTRP0"]
```

For soft-disabling the ME/TXE:
- Generation 1: Set meDisable bit in ICHSTRP0 and MCHSTRP0
- Generation 2: Set AltMeDisable bit in PCHSTRP10
- Generation 3: Set HAP (High Assurance Platform) bit in PCHSTRP0

Sources: [me_cleaner.py:710-731](), [me_cleaner.py:877-886]()

## Command Line Interface Integration

The internal architecture is exposed through a comprehensive command-line interface:

```mermaid
flowchart TD
    A["Command Line Parsing\n(argparse)"] --> B["Input Validation"]
    B --> C["Operation Mode Selection"]
    
    C --> D1["Check Mode"]
    C --> D2["Modify Mode"]
    C --> D3["Extract Mode"]
    
    D2 --> E1["Module Removal"]
    D2 --> E2["Partition Relocation"]
    D2 --> E3["Set Disable Bits"]
    D2 --> E4["Modify Descriptor"]
    D2 --> E5["Truncate Image"]
```

The command-line interface is implemented using Python's `argparse` module and provides flags to control all aspects of the firmware modification process.

Sources: [me_cleaner.py:476-533](), [me_cleaner.py:547-960]()

## Error Handling

me_cleaner implements several error handling mechanisms to ensure the firmware modification process is robust:

1. `OutOfRegionException`: Raised when an operation would access data outside the intended region
2. Signature verification: Ensures the FTPR partition signature is valid before proceeding
3. Input validation: Checks for compatible combinations of command-line options
4. Firmware validation: Verifies the firmware image contains the expected structures

These error handling mechanisms help prevent unintended modifications that could render a system unbootable.

Sources: [me_cleaner.py:57-58](), [me_cleaner.py:267-273](), [me_cleaner.py:534-546]()

## Data Structures

The following table summarizes key data structures used in me_cleaner:

| Structure | Description | Location |
|-----------|-------------|----------|
| `RegionFile` | Class for safe region access | [me_cleaner.py:61-127]() |
| `FPT` | Firmware Partition Table header | [me_cleaner.py:618-627]() |
| `ME/TXE Version` | Version information structure | [me_cleaner.py:676-679]() |
| `LLUT` | Logical Layout Unit Table for Huffman compression | [me_cleaner.py:130-153]() |
| `Module Headers` | Contains module metadata | [me_cleaner.py:364-367]() |
| `Flash Descriptor` | Contains flash layout information | [me_cleaner.py:568-586]() |
| `pubkeys_md5` | Dictionary mapping public key hashes to ME/TXE versions | [me_cleaner.py:34-53]() |

These data structures collectively enable me_cleaner to navigate and modify the complex structure of Intel ME/TXE firmware images safely and effectively.

---


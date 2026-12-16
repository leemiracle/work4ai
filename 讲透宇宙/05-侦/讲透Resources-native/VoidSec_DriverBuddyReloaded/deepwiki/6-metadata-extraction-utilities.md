<!-- source: DeepWiki mcp.deepwiki.com · repo VoidSec/DriverBuddyReloaded · page 6 Metadata Extraction Utilities · fetched 2026-11-16 -->

# Metadata Extraction Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DriverBuddyReloaded/device_name_finder.py](DriverBuddyReloaded/device_name_finder.py)
- [DriverBuddyReloaded/dump_pool_tags.py](DriverBuddyReloaded/dump_pool_tags.py)

</details>



The Metadata Extraction Utilities in Driver Buddy Reloaded provide automated methods for identifying environmental and configuration data within a Windows driver binary. These utilities focus on two primary areas: identifying the communication interfaces via device names and extracting memory allocation patterns via pool tags.

By automating the extraction of these strings and constants, the plugin allows researchers to quickly pivot from a raw binary to understanding how the driver identifies itself to the system and how it manages its internal memory pools.

### Utility Modules Overview

The metadata extraction is split into two specialized modules:

1.  **Device Name Finder**: Scans the binary for Unicode strings that follow Windows device naming conventions (e.g., `\Device\` or `\DosDevices\`). This is critical for identifying the IOCTL entry points.
2.  **Pool Tag Extractor**: Identifies calls to kernel memory allocation functions and extracts the four-character "Pool Tag" associated with those allocations, facilitating memory leak and corruption analysis in WinDbg.

#### Metadata Extraction Flow
The following diagram illustrates how the extraction utilities interface with the IDA database and external files.

**Metadata Extraction Architecture**
```mermaid
graph TD
    subgraph "IDA_Database_&_Binary"
        [IDA_Binary_File]
        [Import_Table]
    end

    subgraph "Extraction_Logic"
        [device_name_finder.py]
        [dump_pool_tags.py]
    end

    [IDA_Binary_File] -->|mmap_read| [device_name_finder.py]
    [Import_Table] -->|enum_import_names| [dump_pool_tags.py]

    [device_name_finder.py] -->|regex_match| [Device_Names]
    [dump_pool_tags.py] -->|backwards_heuristic| [Pool_Tags]

    [Device_Names] --> [Analysis_Log]
    [Pool_Tags] --> [pooltags.txt]
```
**Sources:** [DriverBuddyReloaded/device_name_finder.py:58-73](), [DriverBuddyReloaded/dump_pool_tags.py:50-58]()

---

### Device Name Discovery

The `device_name_finder.py` module implements a specialized string extraction pipeline. Unlike standard ASCII string searches, it specifically targets UTF-16 (Unicode) patterns commonly used for `DEVICE_OBJECT` naming. It utilizes a regex-based approach `UNICODE_RE_4` to scan the binary data for valid character sequences [DriverBuddyReloaded/device_name_finder.py:10-11]().

The utility performs the following high-level steps:
*   **Memory Mapping**: Efficiently reads the binary file using `mmap` [DriverBuddyReloaded/device_name_finder.py:67]().
*   **Validation**: Filters out repeated buffers (e.g., padding bytes) using `buf_filled_with()` [DriverBuddyReloaded/device_name_finder.py:18-31]().
*   **Prefix Filtering**: Specifically looks for strings starting with `\Device\` or `\DosDevices\` [DriverBuddyReloaded/device_name_finder.py:71]().
*   **Heuristic Warning**: If only prefixes are found without unique names, the tool warns the user that names may be obfuscated or dynamically generated on the stack [DriverBuddyReloaded/device_name_finder.py:86-90]().

For details, see [Device Name Finder (device_name_finder.py)](#6.1).

---

### Pool Tag Extraction

The `dump_pool_tags.py` module automates the identification of memory allocation tags. These tags are 4-byte constants passed to functions like `ExAllocatePoolWithTag` to categorize kernel memory usage.

**Pool Tag Analysis Logic**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        F["ExAllocatePoolWithTag"]
        C["prev_head()"]
        T["get_operand_value()"]
    end

    subgraph "Logic_Flow"
        [Find_Import] --> F
        F --> [XrefsTo]
        [XrefsTo] --> C
        C -->|Match_Tag_Comment| T
        T --> [Bitwise_Shift_Parsing]
    end
```
**Sources:** [DriverBuddyReloaded/dump_pool_tags.py:12-48]()

The extractor performs a "dirty hack" around IDA's type information by:
*   Locating all imports for common allocation functions (e.g., `ExAllocatePool2`, `ExAllocatePoolWithTag`) [DriverBuddyReloaded/dump_pool_tags.py:12-26]().
*   Walking backward from the call site (up to 10 instructions) to find where the tag constant is loaded [DriverBuddyReloaded/dump_pool_tags.py:35-37]().
*   Parsing the raw operand value into a 4-character string using bitwise shifts [DriverBuddyReloaded/dump_pool_tags.py:40-41]().
*   Formatting the output into a `pooltags.txt` compatible format for use with the Windows Debugger (WinDbg) `!poolused` command [DriverBuddyReloaded/dump_pool_tags.py:61-73]().

For details, see [Pool Tag Extractor (dump_pool_tags.py)](#6.2).

---


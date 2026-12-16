<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 8 Utility Functions · fetched 2026-11-16 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scanners/module_cache.cpp](scanners/module_cache.cpp)
- [scanners/module_cache.h](scanners/module_cache.h)
- [utils/custom_mutex.h](utils/custom_mutex.h)
- [utils/path_converter.cpp](utils/path_converter.cpp)
- [utils/path_converter.h](utils/path_converter.h)

</details>



PE-sieve contains several specialized utility modules that provide common functionality used throughout the codebase. These utilities handle low-level operations such as pattern matching in memory, path conversion, and memory analysis. They serve as foundational components that support the higher-level scanner systems and core functionality.

## Memory Analysis Utilities

The memory analysis utilities provide functionality for examining, analyzing, and characterizing data in memory.

### Pattern Finding

The pattern finding utilities provide mechanisms to search for specific byte patterns in memory regions.

```mermaid
flowchart LR
    A["find_pattern()"] --> B["Buffer Scanning"]
    B --> C["Pattern Matching"]
    D["PatternMatcher Class"] --> E["Pattern Management"]
    E --> F["loadPatternFile()"]
    E --> G["initShellcodePatterns()"]
    E --> H["findAllPatterns()"]
    H --> C
```

The `find_pattern` function provides a simple memory scanning capability:

- `find_pattern` - Scans a buffer searching for a pattern, returning a pointer to the first match or null if not found [utils/artefacts_util.cpp:10-19]()
- Usage parameters:
  - `buffer` - The buffer to scan
  - `buf_size` - Size of the buffer
  - `pattern_buf` - Pattern to search for
  - `pattern_size` - Size of the pattern
  - `max_iter` - Maximum iterations (0 for full scan)

The `PatternMatcher` class provides a more sophisticated pattern matching system:

- Uses the `sig_finder` namespace for pattern management
- Methods include:
  - `loadPatternFile` - Loads patterns from a file [utils/artefacts_util.cpp:151-168]()
  - `initShellcodePatterns` - Initializes hardcoded shellcode patterns [utils/artefacts_util.cpp:170-180]()
  - `findAllPatterns` - Finds all pattern matches in memory [utils/artefacts_util.cpp:182-192]()
  - `filterCustom` - Filters out non-custom patterns from matches [utils/artefacts_util.cpp:194-210]()

Sources: [utils/artefacts_util.cpp:10-19](), [utils/artefacts_util.cpp:145-210](), [utils/artefacts_util.h:9-16](), [utils/artefacts_util.h:40-57]()

### Code Detection

The code detection utilities determine whether memory regions contain executable code and identify the architecture.

```mermaid
flowchart TD
    A["Memory Region"] --> B["is_code()"]
    B --> C["is_32bit_code()"]
    B --> D["is_64bit_code()"]
    C --> E["search_till_pattern()"]
    D --> E
    E --> F["sig_finder::find_first_match()"]
    C --> G["32-bit Pattern DB"]
    D --> H["64-bit Pattern DB"]
```

- `is_32bit_code` - Checks if memory contains 32-bit code patterns [utils/artefacts_util.cpp:75-82]()
- `is_64bit_code` - Checks if memory contains 64-bit code patterns [utils/artefacts_util.cpp:84-91]()
- `is_code` - General check if memory contains code patterns (32 or 64 bit) [utils/artefacts_util.cpp:93-107]()

These functions use static pattern nodes that are initialized with architecture-specific patterns:
- `init_32_patterns` - Initializes 32-bit code patterns [utils/artefacts_util.cpp:26-43]()
- `init_64_patterns` - Initializes 64-bit code patterns [utils/artefacts_util.cpp:45-62]()

Sources: [utils/artefacts_util.cpp:75-107](), [utils/artefacts_util.cpp:26-62](), [utils/artefacts_util.h:17-30]()

### Memory Permission Analysis

Functions for analyzing and characterizing memory based on its protection flags:

```mermaid
flowchart LR
    A["Memory Region"] --> B["Protection Analysis"]
    B --> C["is_executable()"]
    B --> D["is_readable()"]
    B --> E["is_normal_inaccessible()"]
    C --> F["PAGE_EXECUTE flags"]
    D --> G["PAGE_READ flags"]
    E --> H["PAGE_NOACCESS + validity checks"]
```

- `is_executable` - Determines if memory has executable permissions [utils/artefacts_util.cpp:109-116]()
- `is_readable` - Determines if memory has read permissions [utils/artefacts_util.cpp:118-123]()
- `is_normal_inaccessible` - Checks if memory is legitimately inaccessible [utils/artefacts_util.cpp:125-140]()

Sources: [utils/artefacts_util.cpp:109-140](), [utils/artefacts_util.h:32-36]()

## Path Conversion Utilities

PE-sieve includes a set of utilities for path manipulation and conversion between different Windows path formats. These functions allow for normalization of paths across different representations.

### Windows Path Normalization

```mermaid
flowchart TD
    A["Windows Path"] --> B["Path Format Conversion"]
    B --> C["convert_to_wow64_path()"]
    B --> D["convert_to_win32_path()"]
    B --> E["device_path_to_win32_path()"]
    B --> F["expand_path()"]
    
    C --> G["System32 to SysWOW64"]
    D --> H["\SystemRoot to C:\Windows"]
    E --> I["\Device\HarddiskVolumeX to Drive Letter"]
    F --> J["Path Expansion & Normalization"]
    
    I --> K["remap_to_drive_letter()"]
    J --> L["relative_to_absolute_path()"]
```

Key path conversion functions:

- `convert_to_wow64_path` - Converts System32 paths to their SysWOW64 equivalents [utils/path_converter.cpp:195-204]()
- `convert_to_win32_path` - Converts paths like `\SystemRoot\...` to `C:\Windows\...` [utils/path_converter.cpp:206-226]()
- `device_path_to_win32_path` - Converts device paths (`\Device\HarddiskVolume2\...`) to drive letters (`C:\...`) [utils/path_converter.cpp:228-238]()
- `expand_path` - Comprehensive function that normalizes paths, combining multiple conversion methods [utils/path_converter.cpp:252-272]()

Sources: [utils/path_converter.cpp:195-226](), [utils/path_converter.cpp:228-272](), [utils/path_converter.h:9-18]()

### Path Manipulation Helpers

Helper functions used internally by the path conversion utilities:

- `is_relative` - Checks if a path is relative [utils/path_converter.cpp:95-109]()
- `is_disk_relative` - Checks if a path is relative to a disk (e.g., "C:") [utils/path_converter.cpp:111-126]()
- `remap_to_drive_letter` - Maps device paths to drive letters [utils/path_converter.cpp:128-171]()
- `relative_to_absolute_path` - Converts relative paths to absolute [utils/path_converter.cpp:173-183]()
- `replace_char` - Utility to replace characters in strings [utils/path_converter.cpp:185-191]()
- NT API wrappers:
  - `nt_create_file` - Creates a file handle using NT API [utils/path_converter.cpp:39-71]()
  - `nt_retrieve_file_path` - Retrieves a file path from a handle [utils/path_converter.cpp:73-93]()

Sources: [utils/path_converter.cpp:39-191]()

## Thread Safety

PE-sieve implements thread safety in its utility functions through mutex mechanisms:

```mermaid
flowchart TD
    A["Thread Safety Mechanisms"] --> B["Mutex Implementation"]
    B --> C["g_HardcodedPatternsMutex"]
    B --> D["mainMatcherMutex"]
    
    C --> E["Protects HardcodedPatterns"]
    D --> F["Protects mainMatcher"]
    
    G["init_32_patterns()"] --> C
    H["init_64_patterns()"] --> C
    I["PatternMatcher methods"] --> D
```

The utility functions use mutex mechanisms to ensure thread safety:

- `g_HardcodedPatternsMutex` - Protects access to `HardcodedPatterns` set [utils/artefacts_util.cpp:24]()
- `mainMatcherMutex` - Used in `PatternMatcher` class to protect access to pattern matching data [utils/artefacts_util.h:56]()
- The `MutexLocker` class is used for RAII-style mutex locking:
  - Used in `init_32_patterns` and `init_64_patterns` [utils/artefacts_util.cpp:28](), [utils/artefacts_util.cpp:47]()
  - Used in `PatternMatcher` methods to protect access to shared data [utils/artefacts_util.cpp:153](), [utils/artefacts_util.cpp:172](), [utils/artefacts_util.cpp:196]()

Sources: [utils/artefacts_util.cpp:23-24](), [utils/artefacts_util.cpp:28](), [utils/artefacts_util.cpp:47](), [utils/artefacts_util.cpp:153](), [utils/artefacts_util.cpp:172](), [utils/artefacts_util.cpp:196](), [utils/artefacts_util.h:56]()

## Integration with Overall Architecture

The utility functions are foundational components in PE-sieve's architecture, supporting various scanner modules and core functionality:

```mermaid
flowchart TD
    A["PE-sieve Architecture"] --> B["Scanner System"]
    A --> C["Utility Functions"]
    
    C --> D["Memory Analysis"]
    C --> E["Path Conversion"]
    
    D --> F["Pattern Finding"]
    D --> G["Code Detection"]
    D --> H["Memory Permission Analysis"]
    
    E --> I["Path Normalization"]
    E --> J["Path Manipulation"]
    
    B --> K["WorkingSetScanner"]
    B --> L["ArtefactScanner"]
    B --> M["CodeScanner"]
    
    K --> D
    L --> D
    M --> D
    
    N["Results Processing"] --> E
```

The utility functions are used extensively throughout PE-sieve:

1. **Memory Analysis Utilities**
   - Used by the [Scanner System](#3) for analyzing process memory
   - `WorkingSetScanner` uses `is_executable` to identify executable memory regions
   - `ArtefactScanner` uses pattern matching to identify PE file artefacts
   - `CodeScanner` uses code detection to analyze code regions

2. **Path Conversion Utilities**
   - Used for normalizing file paths in reports and module loading
   - Enables proper identification of loaded modules by converting different path formats
   - Supports the [Reporting System](#5) by providing consistent path representations

The utility functions provide a foundation that allows the higher-level components to focus on their specific tasks without reimplementing common functionality.

Sources: Based on overall architecture analysis

---


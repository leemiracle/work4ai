<!-- source: DeepWiki mcp.deepwiki.com · repo twogood/unshield · page 3 Library API Reference · fetched 2026-11-16 -->

# Library API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libunshield.h](lib/libunshield.h)

</details>



This document provides a comprehensive reference for the libunshield C library API, which enables developers to programmatically extract files from InstallShield cabinet archives. The API provides functions for opening archives, browsing their contents, and extracting files with proper decompression and deobfuscation.

For detailed information about specific API usage patterns, see the child pages: [Public Interface](#3.1), [Opening and Closing Archives](#3.2), [File Extraction](#3.3), and [Components and File Groups](#3.4). For build system integration, see [Build System](#5.1).

## API Structure Overview

The libunshield API is organized into several functional categories, each serving a specific purpose in archive processing:

```mermaid
graph TB
    subgraph "libunshield Public API"
        LOGGING[Logging System<br/>unshield_set_log_level]
        LIFECYCLE[Archive Lifecycle<br/>unshield_open<br/>unshield_close]
        COMPONENTS[Component Management<br/>unshield_component_count<br/>unshield_component_name]
        FILEGROUPS[File Group Management<br/>unshield_file_group_count<br/>unshield_file_group_get<br/>unshield_file_group_find]
        DIRECTORIES[Directory Management<br/>unshield_directory_count<br/>unshield_directory_name]
        FILES[File Operations<br/>unshield_file_count<br/>unshield_file_name<br/>unshield_file_save<br/>unshield_file_is_valid]
        UTILITIES[Utility Functions<br/>unshield_deobfuscate<br/>unshield_is_unicode]
    end
    
    subgraph "Core Data Structures"
        UNSHIELD[Unshield*<br/>Main archive handle]
        COMPONENT[UnshieldComponent<br/>Component metadata]
        FILEGROUP[UnshieldFileGroup<br/>File group metadata]
        CALLBACKS[UnshieldIoCallbacks<br/>Custom I/O interface]
    end
    
    LIFECYCLE --> UNSHIELD
    COMPONENTS --> COMPONENT
    FILEGROUPS --> FILEGROUP
    LIFECYCLE --> CALLBACKS
    
    UNSHIELD --> COMPONENTS
    UNSHIELD --> FILEGROUPS
    UNSHIELD --> DIRECTORIES
    UNSHIELD --> FILES
```

Sources: [lib/libunshield.h:1-131]()

## Core Data Structures

The API centers around several key data structures that represent different aspects of InstallShield archives:

| Structure | Purpose | Key Members |
|-----------|---------|-------------|
| `Unshield` | Main archive handle | Opaque pointer to archive context |
| `UnshieldComponent` | Component metadata | `name`, `file_group_count`, `file_group_names` |
| `UnshieldFileGroup` | File group metadata | `name`, `first_file`, `last_file` |
| `UnshieldIoCallbacks` | Custom I/O interface | `fopen`, `fread`, `fwrite`, `fclose`, etc. |

The `Unshield` structure serves as the primary handle for all archive operations, while the other structures provide typed access to archive metadata.

Sources: [lib/libunshield.h:30-30](), [lib/libunshield.h:68-73](), [lib/libunshield.h:82-87](), [lib/libunshield.h:48-59]()

## Function Categories

### Archive Lifecycle Management

Functions for opening and closing InstallShield archives:

```c
Unshield* unshield_open(const char* filename);
Unshield* unshield_open_force_version(const char* filename, int version);
Unshield* unshield_open2(const char* filename, const UnshieldIoCallbacks* callbacks, void* userdata);
Unshield* unshield_open2_force_version(const char* filename, int version, const UnshieldIoCallbacks* callbacks, void* userdata);
void unshield_close(Unshield* unshield);
```

### Content Inspection Functions

Functions for inspecting archive contents without extraction:

```c
int unshield_component_count(Unshield* unshield);
const char* unshield_component_name(Unshield* unshield, int index);
int unshield_file_group_count(Unshield* unshield);
UnshieldFileGroup* unshield_file_group_get(Unshield* unshield, int index);
int unshield_file_count(Unshield* unshield);
const char* unshield_file_name(Unshield* unshield, int index);
bool unshield_file_is_valid(Unshield* unshield, int index);
```

### File Extraction Functions

Functions for extracting files from archives:

```c
bool unshield_file_save(Unshield* unshield, int index, const char* filename);
bool unshield_file_save_raw(Unshield* unshield, int index, const char* filename);
bool unshield_file_save_old(Unshield* unshield, int index, const char* filename);
```

Sources: [lib/libunshield.h:44-46](), [lib/libunshield.h:105-116]()

## Typical Usage Flow

The following diagram illustrates the typical sequence of API calls for extracting files from an InstallShield archive:

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant API as "libunshield API"
    participant ARCHIVE as "Archive Data"
    
    APP->>API: unshield_open("archive.cab")
    API->>ARCHIVE: Read headers and metadata
    API-->>APP: Unshield* handle
    
    APP->>API: unshield_file_count(handle)
    API-->>APP: File count
    
    loop "For each file"
        APP->>API: unshield_file_name(handle, index)
        API-->>APP: File name
        
        APP->>API: unshield_file_is_valid(handle, index)
        API-->>APP: Validity status
        
        alt "File is valid"
            APP->>API: unshield_file_save(handle, index, path)
            API->>ARCHIVE: Read compressed data
            API->>API: Decompress and deobfuscate
            API-->>APP: Success/failure
        end
    end
    
    APP->>API: unshield_close(handle)
    API->>API: Cleanup resources
```

Sources: [lib/libunshield.h:44-46](), [lib/libunshield.h:105-116]()

## Error Handling and Return Values

The API uses different return value conventions depending on the function type:

| Function Type | Success Return | Error Return | Notes |
|---------------|----------------|--------------|-------|
| `unshield_open*` | Non-NULL `Unshield*` | NULL | Check for NULL before using |
| `unshield_file_save*` | `true` | `false` | Boolean success indicator |
| Count functions | Non-negative integer | -1 or 0 | Depends on context |
| String functions | Non-NULL string | NULL | Empty strings may be valid |
| `unshield_file_is_valid` | `true`/`false` | N/A | Always returns boolean |

## Logging Configuration

The library provides configurable logging through predefined log levels:

```c
#define UNSHIELD_LOG_LEVEL_LOWEST    0
#define UNSHIELD_LOG_LEVEL_ERROR     1
#define UNSHIELD_LOG_LEVEL_WARNING   2
#define UNSHIELD_LOG_LEVEL_TRACE     3
#define UNSHIELD_LOG_LEVEL_HIGHEST   4

void unshield_set_log_level(int level);
```

Higher log levels include all messages from lower levels. The default logging behavior outputs to stderr.

Sources: [lib/libunshield.h:7-13](), [lib/libunshield.h:37-37]()

## Memory Management

The libunshield API follows these memory management principles:

- **Archive handles**: Must be closed with `unshield_close()` to prevent resource leaks
- **String returns**: All returned strings are owned by the library and should not be freed by the caller
- **Structure pointers**: Returned structures like `UnshieldFileGroup*` are owned by the library
- **Custom I/O callbacks**: User-provided callback data is managed by the caller

## Platform Compatibility

The API includes platform-specific considerations:

```c
#if defined(_WIN32) && defined(UNSHIELD_DYNAMIC_LIBRARY)
#  if defined(UNSHIELD_EXPORTS)
#    define UNSHIELD_API __declspec(dllexport)
#  else
#    define UNSHIELD_API __declspec(dllimport)
#  endif
#else
#  define UNSHIELD_API
#endif
```

The `UNSHIELD_API` macro ensures proper symbol visibility on Windows when building or using the library as a DLL.

Sources: [lib/libunshield.h:20-28]()

---


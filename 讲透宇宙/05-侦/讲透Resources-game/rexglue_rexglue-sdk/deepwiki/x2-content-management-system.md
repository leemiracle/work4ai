<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · extra page Content Management System · fetched 2026-11-16 -->

# Content Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/filesystem.h](include/rex/filesystem.h)
- [include/rex/filesystem/devices/host_path_device.h](include/rex/filesystem/devices/host_path_device.h)
- [include/rex/system/achievement_store.h](include/rex/system/achievement_store.h)
- [include/rex/system/achievements.h](include/rex/system/achievements.h)
- [include/rex/system/xam/content_manager.h](include/rex/system/xam/content_manager.h)
- [src/core/filesystem_posix.cpp](src/core/filesystem_posix.cpp)
- [src/core/filesystem_win.cpp](src/core/filesystem_win.cpp)
- [src/kernel/xam/xam_content.cpp](src/kernel/xam/xam_content.cpp)
- [src/kernel/xam/xam_content_aggregate.cpp](src/kernel/xam/xam_content_aggregate.cpp)
- [src/kernel/xam/xam_content_device.cpp](src/kernel/xam/xam_content_device.cpp)
- [src/kernel/xam/xam_enum.cpp](src/kernel/xam/xam_enum.cpp)
- [src/kernel/xam/xam_info.cpp](src/kernel/xam/xam_info.cpp)
- [src/kernel/xam/xam_msg.cpp](src/kernel/xam/xam_msg.cpp)
- [src/kernel/xam/xam_nui.cpp](src/kernel/xam/xam_nui.cpp)
- [src/kernel/xam/xam_task.cpp](src/kernel/xam/xam_task.cpp)
- [src/kernel/xam/xam_ui.cpp](src/kernel/xam/xam_ui.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_debug.cpp](src/kernel/xboxkrnl/xboxkrnl_debug.cpp)
- [src/system/achievements.cpp](src/system/achievements.cpp)
- [src/system/xam/content_manager.cpp](src/system/xam/content_manager.cpp)
- [src/ui/vulkan/spirv_tools_context.cpp](src/ui/vulkan/spirv_tools_context.cpp)
- [tests/unit/core/filesystem_test.cpp](tests/unit/core/filesystem_test.cpp)

</details>



The Content Management System provides Xbox 360-style content package management, enabling games to create, access, and manage save files, downloadable content (DLC), user profiles, and other packaged data. The system emulates the XAM content APIs and manages virtual filesystem mounting for content packages using `ContentManager` and `ContentPackage`.

For information about the broader XAM services layer, see [XAM Services](#5.4). For virtual filesystem architecture, see [Virtual File System](#4.4).

## Overview

The content system organizes game data into typed packages stored in a hierarchical directory structure on the host filesystem. Each content package is identified by user XUID, title ID, content type, and package name. When a package is opened via `xeXamContentCreate` [src/kernel/xam/xam_content.cpp:118-121]() or `XamContentOpen`, the system mounts it as a virtual device (e.g., `save:`) allowing the guest application to access files within using standard I/O operations.

**Core Components:**
- `ContentManager`: Coordinates content operations and manages open packages. [include/rex/system/xam/content_manager.h:142-174]()
- `ContentPackage`: Represents a mounted content package with virtual device registration and host path mapping. [include/rex/system/xam/content_manager.h:119-140]()
- `XCONTENT_DATA` / `XCONTENT_AGGREGATE_DATA`: Big-endian structures describing content metadata. [include/rex/system/xam/content_manager.h:41-117]()
- `STFSContainerDevice`: Integrated via the VFS to handle Secure Transmittable File System (STFS) containers. [src/system/xam/content_manager.cpp:21-21]()

**Sources:** [include/rex/system/xam/content_manager.h:1-174](), [src/system/xam/content_manager.cpp:1-84]()

## System Architecture

The following diagram illustrates the relationship between XAM guest calls, the `ContentManager`, and the host filesystem integration.

### Content Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "XAM Content Exports"
        XamCreate["xeXamContentCreate"]
        XamOpen["XamContentOpen"]
        XamClose["XamContentClose"]
        XamEnum["XamContentCreateEnumerator_entry"]
    end
    
    subgraph "ContentManager Class"
        Manager["ContentManager"]
        CreateContent["CreateContent()"]
        OpenContent["OpenContent()"]
        CloseContent["CloseContent()"]
        ListContent["ListContent()"]
        ResolvePackagePath["ResolvePackagePath()"]
    end
    
    subgraph "ContentPackage Class"
        Package["ContentPackage"]
        HostDevice["HostPathDevice"]
        STFSDevice["STFSContainerDevice"]
        SymLink["Symbolic Link<br/>root_name: → device_path_"]
    end
    
    subgraph "Virtual File System (VFS)"
        VFS["VirtualFileSystem"]
        DeviceReg["RegisterDevice()"]
        SymLinkReg["RegisterSymbolicLink()"]
    end
    
    subgraph "Host Storage Layout"
        RootPath["root_path_"]
        XUIDDir["XUID (016X)"]
        TitleDir["TitleID (08X)"]
        TypeDir["ContentType (08X)"]
        PackageDir["PackageName"]
        HeaderDir["Headers/"]
    end
    
    XamCreate --> CreateContent
    XamOpen --> OpenContent
    XamEnum --> ListContent
    
    CreateContent --> ResolvePackagePath
    OpenContent --> ResolvePackagePath
    CreateContent --> Package
    OpenContent --> Package
    
    Package --> HostDevice
    Package --> STFSDevice
    
    HostDevice --> DeviceReg
    SymLink --> SymLinkReg
    DeviceReg --> VFS
    SymLinkReg --> VFS
    
    ResolvePackagePath --> RootPath
    RootPath --> XUIDDir
    XUIDDir --> TitleDir
    TitleDir --> TypeDir
    TypeDir --> PackageDir
```

**Sources:** [src/system/xam/content_manager.cpp:41-54](), [src/system/xam/content_manager.cpp:88-115](), [src/kernel/xam/xam_content.cpp:61-114](), [src/kernel/xam/xam_content.cpp:118-146]()

## Content Data Structures

The system uses two primary data structures to describe content packages, ensuring big-endian compatibility with the guest environment.

### XCONTENT_DATA Structure
Base structure containing identifying information and display names. [include/rex/system/xam/content_manager.h:41-92]()

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| `device_id` | `be<uint32_t>` | 0x00 | Dummy device identifier (HDD/ODD). |
| `content_type` | `be<XContentType>` | 0x04 | Content type (e.g., Save, DLC). |
| `display_name_raw` | `uint16_t[128]` | 0x08 | Big-endian UTF-16 display name. |
| `file_name_raw` | `char[42]` | 0x108 | Host directory/file name. |
| `padding` | `uint8_t[2]` | 0x132 | Null terminator padding. |

**Key Methods:**
- `display_name()`: Uses `memory::load_and_swap` to return a local `std::u16string`. [include/rex/system/xam/content_manager.h:66-68]()
- `set_display_name()`: Uses `rex::string::copy_and_swap_truncating` for big-endian storage. [include/rex/system/xam/content_manager.h:76-83]()

### XCONTENT_AGGREGATE_DATA Structure
Extends `XCONTENT_DATA` with ownership information. [include/rex/system/xam/content_manager.h:95-116]()

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| *(inherits XCONTENT_DATA)* | - | 0x00 | Base data. |
| `xuid` | `be<uint64_t>` | 0x134 | User XUID (0 for common content). |
| `title_id` | `be<uint32_t>` | 0x13C | Title ID (0xFFFFFFFF = Current). |

**Sources:** [include/rex/system/xam/content_manager.h:41-117]()

## Content Storage Layout

The `ContentManager` resolves host paths based on a strict hierarchy to isolate data between users and titles.

### Path Resolution Rules
Paths are constructed using `ResolvePackagePath()`: [src/system/xam/content_manager.cpp:102-115]()
1. **Root Path**: Defined in `ContentManager` constructor. [src/system/xam/content_manager.cpp:83-84]()
2. **XUID**: Formatted as 16-character hex. Marketplace content (`XContentType::kMarketplaceContent`) always uses XUID `0`. [src/system/xam/content_manager.cpp:107-109]()
3. **Title ID**: Formatted as 8-character hex. `kCurrentlyRunningTitleId` (0xFFFFFFFF) is replaced by `kernel_state_->title_id()`. [src/system/xam/content_manager.cpp:90-92]()
4. **Headers**: Metadata headers are stored in a dedicated `Headers/` subdirectory within the title folder. [src/system/xam/content_manager.cpp:135-137]()

### Metadata Headers
Headers contain the `XCONTENT_AGGREGATE_DATA` and an optional `uint32_t` license mask. [src/system/xam/content_manager.cpp:78-79]()
- `ReadContentHeaderFile()`: Deserializes metadata from the `.header` file. [src/system/xam/content_manager.cpp:170-171]()
- `WriteContentHeaderFile()`: Saves metadata to the host. [src/system/xam/content_manager.cpp:168-169]()

**Sources:** [src/system/xam/content_manager.cpp:83-137](), [include/rex/system/xam/content_manager.h:168-171]()

## Content Package Lifecycle

### Creation and Mounting
The `xeXamContentCreate` export handles the lifecycle of package creation. [src/kernel/xam/xam_content.cpp:118-121]()
- **Disposition**: Supports `CREATE_NEW`, `CREATE_ALWAYS`, `OPEN_EXISTING`, and `OPEN_ALWAYS`. [src/kernel/xam/xam_content.cpp:149-175]()
- **Mounting**: When content is opened, a `ContentPackage` is instantiated. It registers a `HostPathDevice` (or `STFSContainerDevice`) and a symbolic link (e.g., `save:`) in the VFS. [src/system/xam/content_manager.cpp:48-53]()

### Termination
When `XamContentClose` is called, the `ContentPackage` destructor:
1. Unregisters the symbolic link. [src/system/xam/content_manager.cpp:58-58]()
2. Unregisters the device from the VFS. [src/system/xam/content_manager.cpp:59-59]()

**Sources:** [src/system/xam/content_manager.cpp:41-60](), [src/kernel/xam/xam_content.cpp:118-175]()

## Content Enumeration

The system supports content discovery through static enumerators:

### Standard Enumeration
`XamContentCreateEnumerator_entry` populates an `XStaticEnumerator<XCONTENT_DATA>`. It lists content for the active XUID and also checks for common content (XUID 0). [src/kernel/xam/xam_content.cpp:61-114]()

### Discovery Logic
```mermaid
graph LR
    subgraph "Enumeration Logic"
        Enum["XamContentCreateEnumerator_entry"]
        List["ContentManager::ListContent"]
    end
    
    subgraph "Discovery Sources"
        UserDir["User-Specific (XUID)"]
        CommonDir["Common (XUID 0)"]
        HDD["DummyDeviceId::HDD"]
        ODD["DummyDeviceId::ODD"]
    end
    
    Enum --> List
    List --> UserDir
    List --> CommonDir
    Enum --> HDD
    Enum --> ODD
```

**Sources:** [src/kernel/xam/xam_content.cpp:88-108](), [src/system/xam/content_manager.cpp:139-174]()

## Content Devices

XAM provides dummy device management to report storage availability to the guest.

- **Dummy Devices**: Reported via `GetDummyDeviceInfo`. Includes `HDD` (Hard Disk Drive) and `ODD` (Optical Disc Drive). [src/kernel/xam/xam_content_device.cpp:57-64]()
- **Device Data**: `XamContentGetDeviceData_entry` returns capacity and free space (emulated as 20GB total/3GB free for HDD). [src/kernel/xam/xam_content_device.cpp:39-44]()
- **Device Enumeration**: `XamContentCreateDeviceEnumerator_entry` lists all emulated storage devices. [src/kernel/xam/xam_content_device.cpp:126-156]()

**Sources:** [src/kernel/xam/xam_content_device.cpp:39-156]()

---


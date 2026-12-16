<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page Virtual File System · fetched 2026-11-12 -->

# Virtual File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/File.cpp
- Utilities/File.h
- objdump.cpp
- rpcs3/Crypto/ec.cpp
- rpcs3/Crypto/ec.h
- rpcs3/Crypto/key_vault.cpp
- rpcs3/Crypto/key_vault.h
- rpcs3/Crypto/unedat.cpp
- rpcs3/Crypto/unedat.h
- rpcs3/Crypto/unpkg.cpp
- rpcs3/Crypto/unpkg.h
- rpcs3/Crypto/unself.cpp
- rpcs3/Crypto/unself.h
- rpcs3/Crypto/utils.cpp
- rpcs3/Crypto/utils.h
- rpcs3/Emu/Cell/Modules/cellFs.cpp
- rpcs3/Emu/Cell/Modules/cellGame.cpp
- rpcs3/Emu/Cell/Modules/cellGame.h
- rpcs3/Emu/Cell/Modules/cellSaveData.cpp
- rpcs3/Emu/Cell/Modules/cellSysCache.cpp
- rpcs3/Emu/Cell/lv2/sys_fs.cpp
- rpcs3/Emu/Cell/lv2/sys_fs.h
- rpcs3/Emu/VFS.cpp
- rpcs3/Emu/VFS.h
- rpcs3/Emu/system_utils.cpp
- rpcs3/Emu/system_utils.hpp
- rpcs3/Loader/ELF.h
- rpcs3/Loader/ISO.cpp
- rpcs3/Loader/ISO.h
- rpcs3/Loader/PSF.cpp
- rpcs3/Loader/PSF.h
- rpcs3/Loader/PUP.cpp
- rpcs3/Loader/PUP.h
- rpcs3/Loader/TAR.cpp
- rpcs3/Loader/TAR.h
- rpcs3/Loader/TRP.cpp
- rpcs3/Loader/TRP.h
- rpcs3/rpcs3qt/category.h
- rpcs3/rpcs3qt/localized.cpp
- rpcs3/rpcs3qt/localized.h

</details>



The Virtual File System (VFS) provides path translation between PS3 virtual paths (e.g., `/dev_hdd0/game/...`) and host filesystem paths. It manages mount points for emulated PS3 devices, handles platform-specific filename restrictions, implements the LV2 filesystem interface (`sys_fs`) for guest code, and provides specialized handling for encrypted (EDATA/SDATA) and split files.

---

## Architecture Overview

The VFS operates in three layers: the VFS manager maintains virtual-to-real path mappings, the LV2 filesystem layer implements PS3 system calls, and the host filesystem abstraction provides platform-independent file operations.

**VFS Layer Architecture**

```mermaid
graph TB
    subgraph "Guest Code Layer"
        GAME["PS3 Game Code"]
        SYSCALLS["sys_fs System Calls<br/>sys_fs_open, sys_fs_read, etc."]
    end
    
    subgraph "LV2 Filesystem Layer"
        MOUNT_MAP["lv2_fs_mount_info_map<br/>Mounted Devices Registry"]
        FS_OBJECTS["File System Objects"]
        LV2_FILE["lv2_file<br/>File Descriptors"]
        LV2_DIR["lv2_dir<br/>Directory Handles"]
    end
    
    subgraph "VFS Translation Layer"
        VFS_MGR["vfs_manager<br/>Path Mapping Tree"]
        VFS_DIR["vfs_directory<br/>Tree Nodes"]
        MOUNT_POINTS["Mount Point Definitions<br/>g_mp_sys_dev_hdd0<br/>g_mp_sys_dev_flash<br/>g_mp_sys_dev_bdvd<br/>etc."]
        ESCAPE["Character Escaping<br/>vfs::escape/unescape"]
    end
    
    subgraph "Host FS Abstraction"
        FS_FILE["fs::file<br/>Platform-Independent File"]
        FS_DIR["fs::dir<br/>Directory Enumeration"]
        WINDOWS["windows_file<br/>Windows API"]
        UNIX["unix_file<br/>POSIX API"]
    end
    
    GAME --> SYSCALLS
    SYSCALLS --> MOUNT_MAP
    SYSCALLS --> FS_OBJECTS
    FS_OBJECTS --> LV2_FILE
    FS_OBJECTS --> LV2_DIR
    
    LV2_FILE --> VFS_MGR
    LV2_DIR --> VFS_MGR
    MOUNT_MAP --> MOUNT_POINTS
    
    VFS_MGR --> VFS_DIR
    VFS_MGR --> ESCAPE
    VFS_MGR --> FS_FILE
    VFS_MGR --> FS_DIR
    
    FS_FILE --> WINDOWS
    FS_FILE --> UNIX
    FS_DIR --> WINDOWS
    FS_DIR --> UNIX
```
Sources: [rpcs3/Emu/VFS.cpp:20-35](), [rpcs3/Emu/Cell/lv2/sys_fs.cpp:23-34](), [rpcs3/Emu/Cell/lv2/sys_fs.h:148-193](), [Utilities/File.h:102-120]()

---

## VFS Manager and Path Mapping

The `vfs_manager` maintains a tree structure where each node represents a virtual directory. Mount operations traverse this tree to associate virtual paths with real host paths.

**VFS Tree Structure**

```mermaid
graph TB
    subgraph "vfs_manager Structure"
        ROOT["vfs_directory root<br/>path: empty<br/>dirs: map&lt;string, unique_ptr&lt;vfs_directory&gt;&gt;"]
        MUTEX["shared_mutex mutex<br/>Thread-Safe Access"]
    end
    
    subgraph "Virtual Path Tree Example"
        ROOT_NODE["/ (root)<br/>path: /"]
        DEV_HDD0["dev_hdd0<br/>path: /path/to/hdd0"]
        DEV_FLASH["dev_flash<br/>path: /path/to/flash"]
        GAME["game<br/>path: empty (virtual)"]
        TITLE["NPUB12345<br/>path: /path/to/game/dir"]
        HOST_ROOT["host_root<br/>path: / (special)"]
    end
    
    ROOT_NODE --> DEV_HDD0
    ROOT_NODE --> DEV_FLASH
    ROOT_NODE --> HOST_ROOT
    DEV_HDD0 --> GAME
    GAME --> TITLE
    
    ROOT -.contains.-> ROOT_NODE
```
Sources: [rpcs3/Emu/VFS.cpp:20-35]()

### Path Translation Operations

| Operation | Function | Purpose |
|-----------|----------|---------|
| Mount | `vfs::mount(vpath, path, is_dir)` | Associate virtual path with real path [rpcs3/Emu/VFS.cpp:37-130]() |
| Unmount | `vfs::unmount(vpath)` | Remove virtual path mapping [rpcs3/Emu/VFS.cpp:132-195]() |
| Virtual to Real | `vfs::get(vpath, out_dir, out_path)` | Resolve virtual path to host path [rpcs3/Emu/VFS.cpp:197-280]() |
| Real to Virtual | `vfs::retrieve(path, node, mount_path)` | Convert host path back to virtual path [rpcs3/Emu/VFS.cpp:328-408]() |

Sources: [rpcs3/Emu/VFS.h:12-22](), [rpcs3/Emu/VFS.cpp:37-408]()

---

## Mount Points and Device Emulation

RPCS3 predefines mount points for standard PS3 devices. Each mount point specifies device properties including filesystem type, sector size, and access flags.

**Predefined Mount Points**

```mermaid
graph LR
    subgraph "Linked List of Mount Points"
        ROOT["g_mp_sys_dev_root<br/>/<br/>CELL_FS_ADMINFS"]
        APP_HOME["g_mp_sys_app_home<br/>/app_home<br/>CELL_FS_DUMMYFS"]
        HOST_ROOT["g_mp_sys_host_root<br/>/host_root<br/>CELL_FS_DUMMYFS"]
        FLASH["g_mp_sys_dev_flash<br/>/dev_flash<br/>CELL_FS_FAT"]
        HDD0["g_mp_sys_dev_hdd0<br/>/dev_hdd0<br/>CELL_FS_UFS"]
        HDD1["g_mp_sys_dev_hdd1<br/>/dev_hdd1<br/>CELL_FS_FAT"]
        BDVD["g_mp_sys_dev_bdvd<br/>/dev_bdvd<br/>CELL_FS_ISO9660"]
    end
    
    ROOT -->|next| APP_HOME
    APP_HOME -->|next| HOST_ROOT
    HOST_ROOT -->|next| FLASH
    FLASH -->|next| HDD0
    HDD0 -->|next| HDD1
    HDD1 -->|next| BDVD
```
Sources: [rpcs3/Emu/Cell/lv2/sys_fs.cpp:23-34]()

### Mount Info Map

The `lv2_fs_mount_info_map` tracks active mounts and provides path resolution. It is initialized by scanning the linked list of predefined mount points.

| Method | Purpose |
|--------|---------|
| `lookup` | Finds the `lv2_fs_mount_info` for a given virtual path. [rpcs3/Emu/Cell/lv2/sys_fs.h:216]() |
| `add` | Manually registers a new mount point. [rpcs3/Emu/Cell/lv2/sys_fs.h:211]() |
| `remove` | Unregisters a mount point. [rpcs3/Emu/Cell/lv2/sys_fs.h:215]() |
| `is_device_mounted` | Checks if a specific device name (e.g., `/dev_usb000`) is active. [rpcs3/Emu/Cell/lv2/sys_fs.h:218]() |

Sources: [rpcs3/Emu/Cell/lv2/sys_fs.h:199-224](), [rpcs3/Emu/Cell/lv2/sys_fs.cpp:169-215]()

---

## Character Escaping

To ensure compatibility across different host operating systems (Windows vs Unix), the VFS escapes illegal characters in filenames using Unicode full-width equivalents.

**Character Mapping Table**

| PS3 Character | Escaped Form | Reason |
|---------------|--------------|--------|
| `<` | `＜` | Windows Reserved |
| `>` | `＞` | Windows Reserved |
| `:` | `：` | Windows Reserved |
| `"` | `＂` | Windows Reserved |
| `\` | `＼` | Windows Reserved |
| `\|` | `｜` | Windows Reserved |
| `?` | `？` | Windows Reserved |
| `*` | `＊` | Windows Reserved |
| `CON`, `PRN`, `AUX` | `！ON`, `！RN`, `！UX` | Windows Reserved Names |

Sources: [rpcs3/Emu/VFS.cpp:502-561]()

---

## LV2 File System Objects

The LV2 layer manages file and directory handles through `lv2_file` and `lv2_dir` classes, which wrap the lower-level `fs::file` and `fs::dir` abstractions.

```mermaid
classDiagram
    class lv2_fs_object {
        +name: array~char, 0x420~
        +mp: lv2_fs_mount_info&
        +get_path_root_and_trail(path) pair$
    }
    
    class lv2_file {
        +file: fs::file
        +mode: s32
        +flags: s32
        +type: lv2_file_type
        +op_read(buf, size) u64
        +op_write(buf, size) u64
    }
    
    class lv2_dir {
        +entries: vector~dir_entry~
        +pos: u64
        +dir_read() dir_entry*
    }
    
    lv2_fs_object <|-- lv2_file
    lv2_fs_object <|-- lv2_dir
```
Sources: [rpcs3/Emu/Cell/lv2/sys_fs.h:226-300]()

### Encrypted File Handling (EDATA/SDATA)

RPCS3 handles PS3 encrypted files transparently. When a file is opened, the system checks for `EDATA` or `SDATA` headers and applies the appropriate decryption logic via `Crypto/unedat.cpp`.

| Function | Purpose |
|----------|---------|
| `decrypt_block` | Decrypts a specific block of an EDATA/SDATA file using NPD headers. [rpcs3/Crypto/unedat.cpp:161]() |
| `generate_key` | Generates the AES-128-CBC key based on the crypto mode and version. [rpcs3/Crypto/unedat.cpp:17]() |
| `dec_section` | Decrypts metadata sections for compressed or encrypted blocks. [rpcs3/Crypto/unedat.cpp:119]() |

Sources: [rpcs3/Crypto/unedat.cpp:17-161](), [rpcs3/Emu/Cell/lv2/sys_fs.cpp:904-985]()

---

## Game and Save Data Modules

High-level modules like `cellGame` and `cellSaveData` use the VFS to manage game content and user progress.

### Save Data Management

The `cellSaveData` module manages PS3 save games, which include `PARAM.SFO` and `PARAM.PFD` files.

- **Path Resolution**: Saves are typically stored in `/dev_hdd0/home/<userid>/savedata/<titleid>`.
- **Validation**: `check_filename` ensures save filenames comply with PS3 restrictions (8.3 format, no reserved characters). [rpcs3/Emu/Cell/Modules/cellSaveData.cpp:132-215]()
- **Metadata**: `get_save_entries` parses `PARAM.SFO` to retrieve save titles, subtitles, and timestamps. [rpcs3/Emu/Cell/Modules/cellSaveData.cpp:217-263]()

Sources: [rpcs3/Emu/Cell/Modules/cellSaveData.cpp:132-263]()

### Game Data Management

The `cellGame` module handles game installation, patches, and disc-to-HDD caching.

- **Content Permissions**: `content_permission` tracks access rights to game directories. [rpcs3/Emu/Cell/Modules/cellGame.cpp:130-187]()
- **Disc Management**: `disc_change_manager` handles virtual disc ejection and insertion via VFS mount/unmount operations on `/dev_bdvd`. [rpcs3/Emu/Cell/Modules/cellGame.cpp:241-268]()
- **PKG Installation**: `install_pkg` uses `package_reader` to extract and install package data asynchronously. [rpcs3/Emu/system_utils.cpp:71-102]()

Sources: [rpcs3/Emu/Cell/Modules/cellGame.cpp:130-268](), [rpcs3/Emu/system_utils.cpp:71-102]()

---

## Host Filesystem Abstraction

The `fs` namespace provides a platform-independent API for file and directory operations, abstracting Windows `HANDLE` and Unix `int` file descriptors.

| Class | Purpose |
|-------|---------|
| `fs::file` | High-level wrapper for file I/O (read, write, seek, trunc). [Utilities/File.h:102-120]() |
| `fs::dir` | Wrapper for directory enumeration. [Utilities/File.h:138-144]() |
| `fs::device_base` | Interface for virtual devices (e.g., ISO mounters). [Utilities/File.h:156-175]() |
| `fs::file_base` | Virtual base class for platform-specific file implementations. [Utilities/File.h:102]() |

Sources: [Utilities/File.h:13-175](), [Utilities/File.cpp:398-450]()

### File Open Modes

Common open modes used throughout the codebase:
- `fs::read`: Open for reading.
- `fs::write`: Open for writing.
- `fs::create`: Create if not exists.
- `fs::trunc`: Truncate existing file.
- `fs::excl`: Fail if file already exists.

Sources: [Utilities/File.h:26-53]()

---


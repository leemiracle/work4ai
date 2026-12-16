<!-- source: DeepWiki mcp.deepwiki.com · repo sgan81/apfs-fuse · page 3 Applications · fetched 2026-11-16 -->

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsDump/Apfs.cpp](ApfsDump/Apfs.cpp)
- [ApfsDumpQuick/ApfsDumpQuick.cpp](ApfsDumpQuick/ApfsDumpQuick.cpp)
- [ApfsLib/BlockDumper.h](ApfsLib/BlockDumper.h)
- [ApfsLib/DeviceMac.cpp](ApfsLib/DeviceMac.cpp)
- [apfsfuse/ApfsFuse.cpp](apfsfuse/ApfsFuse.cpp)

</details>



This document covers the executable applications built on top of the APFS library core. These applications provide different interfaces for accessing APFS filesystems: a FUSE driver for mounting volumes, debugging tools for analysis, and block-level inspection utilities.

For detailed information about the underlying APFS implementation, see [Core Architecture](#2). For build system and development details, see [Development](#6).

## Application Architecture Overview

The apfs-fuse project provides four main executable applications, each serving different use cases for APFS filesystem access and analysis.

**Application Layer Architecture**

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI_MOUNT["CLI Mount Interface"]
        CLI_DUMP["CLI Analysis Interface"]
        FUSE_KERNEL["Linux VFS/FUSE Kernel"]
    end
    
    subgraph "Application Executables"
        APFS_FUSE["apfs-fuse<br/>Main FUSE Driver"]
        APFS_DUMP["apfs-dump<br/>Comprehensive Analysis"]
        APFS_DUMP_QUICK["apfs-dump-quick<br/>Quick Analysis"] 
        APFS_UTIL["apfsutil<br/>Volume Inspector"]
    end
    
    subgraph "Application Infrastructure"
        FUSE_OPS["fuse_lowlevel_ops<br/>FUSE Operation Handlers"]
        BLOCK_DUMPER["BlockDumper<br/>Structure Analysis Engine"]
        DUMPER["Dumper<br/>Container Analysis"]
    end
    
    subgraph "Core APFS Library"
        APFS_CONTAINER["ApfsContainer"]
        APFS_VOLUME["ApfsVolume"] 
        APFS_DIR["ApfsDir"]
        DEVICE["Device Abstraction"]
    end
    
    CLI_MOUNT --> APFS_FUSE
    CLI_DUMP --> APFS_DUMP
    CLI_DUMP --> APFS_DUMP_QUICK
    CLI_DUMP --> APFS_UTIL
    FUSE_KERNEL --> APFS_FUSE
    
    APFS_FUSE --> FUSE_OPS
    APFS_DUMP --> DUMPER
    APFS_DUMP_QUICK --> BLOCK_DUMPER
    
    FUSE_OPS --> APFS_CONTAINER
    FUSE_OPS --> APFS_VOLUME
    FUSE_OPS --> APFS_DIR
    
    DUMPER --> APFS_CONTAINER
    BLOCK_DUMPER --> APFS_CONTAINER
    
    APFS_CONTAINER --> DEVICE
    APFS_VOLUME --> DEVICE
    APFS_DIR --> DEVICE
```

Sources: [apfsfuse/ApfsFuse.cpp:1-963](), [ApfsDump/Apfs.cpp:1-483](), [ApfsDumpQuick/ApfsDumpQuick.cpp:1-202]()

## Core Applications

### FUSE Driver (`apfs-fuse`)

The main application provides FUSE-based mounting of APFS volumes as read-only filesystems. The driver implements the complete FUSE low-level interface through function pointers in the `fuse_lowlevel_ops` structure.

| FUSE Operation | Handler Function | Purpose |
|----------------|------------------|---------|
| `getattr` | `apfs_getattr` | File/directory attributes |
| `lookup` | `apfs_lookup` | Name to inode resolution |
| `read` | `apfs_read` | File content reading |
| `readdir` | `apfs_readdir` | Directory listing |
| `open` | `apfs_open` | File opening |
| `getxattr` | `apfs_getxattr` | Extended attributes |
| `readlink` | `apfs_readlink` | Symbolic link resolution |

The driver supports comprehensive command-line configuration including volume selection, encryption passwords, snapshot mounting, and fusion drive handling.

Sources: [apfsfuse/ApfsFuse.cpp:64-753](), [apfsfuse/ApfsFuse.cpp:713-963]()

### Debugging Tools

#### apfs-dump
Comprehensive container and volume analysis tool that performs deep inspection of APFS structures. Uses the `Dumper` class to systematically analyze all container components and generate detailed reports.

#### apfs-dump-quick  
Streamlined analysis tool focused on current filesystem state. Uses `BlockDumper` directly to provide rapid container overview without exhaustive scanning.

Both tools support fusion drive configurations and automatically detect APFS partitions within GPT partition tables.

Sources: [ApfsDump/Apfs.cpp:349-481](), [ApfsDumpQuick/ApfsDumpQuick.cpp:48-202]()

### Block Analysis System

The `BlockDumper` class provides the foundation for APFS structure analysis across all debugging tools. It implements type-specific dump functions for every APFS block type:

| Block Type | Dump Function | Purpose |
|------------|---------------|---------|
| `APSB` | `DumpBlk_APSB` | APFS superblocks |
| `NXSB` | `DumpBlk_NXSB` | Container superblocks |
| `OM` | `DumpBlk_OM` | Object maps |
| `SM` | `DumpBlk_SM` | Space managers |
| B-tree nodes | `DumpBTNode_0` | Filesystem trees |

Sources: [ApfsLib/BlockDumper.h:36-117]()

## Application Integration

**FUSE Driver Integration Flow**

```mermaid
graph TD
    subgraph "FUSE Request Processing"
        KERNEL_REQ["Kernel VFS Request"]
        FUSE_SESSION["fuse_session"]
        FUSE_DISPATCH["fuse_lowlevel_ops dispatch"]
    end
    
    subgraph "APFS FUSE Handlers"
        APFS_GETATTR["apfs_getattr()"]
        APFS_LOOKUP["apfs_lookup()"]
        APFS_READ["apfs_read()"]
        APFS_READDIR["apfs_readdir()"]
    end
    
    subgraph "APFS Core Operations"
        APFS_DIR_GETINODE["ApfsDir::GetInode()"]
        APFS_DIR_LOOKUPNAME["ApfsDir::LookupName()"]
        APFS_DIR_READFILE["ApfsDir::ReadFile()"]
        APFS_DIR_LISTDIRECTORY["ApfsDir::ListDirectory()"]
    end
    
    subgraph "Global State"
        G_CONTAINER["g_container<br/>ApfsContainer*"]
        G_VOLUME["g_volume<br/>ApfsVolume*"]
        G_DISK_MAIN["g_disk_main<br/>Device*"]
    end
    
    KERNEL_REQ --> FUSE_SESSION
    FUSE_SESSION --> FUSE_DISPATCH
    
    FUSE_DISPATCH --> APFS_GETATTR
    FUSE_DISPATCH --> APFS_LOOKUP  
    FUSE_DISPATCH --> APFS_READ
    FUSE_DISPATCH --> APFS_READDIR
    
    APFS_GETATTR --> APFS_DIR_GETINODE
    APFS_LOOKUP --> APFS_DIR_LOOKUPNAME
    APFS_READ --> APFS_DIR_READFILE
    APFS_READDIR --> APFS_DIR_LISTDIRECTORY
    
    APFS_DIR_GETINODE --> G_VOLUME
    APFS_DIR_LOOKUPNAME --> G_VOLUME
    APFS_DIR_READFILE --> G_VOLUME
    APFS_DIR_LISTDIRECTORY --> G_VOLUME
    
    G_VOLUME --> G_CONTAINER
    G_CONTAINER --> G_DISK_MAIN
```

The FUSE driver maintains global state through static variables that persist for the lifetime of the mount. The `main()` function initializes these globals and enters the FUSE event loop, while individual operation handlers access the APFS core library through the global `ApfsVolume` instance.

Sources: [apfsfuse/ApfsFuse.cpp:64-78](), [apfsfuse/ApfsFuse.cpp:252-625](), [apfsfuse/ApfsFuse.cpp:891-908]()

## Command Line Interface

All applications follow consistent patterns for device specification and option handling:

**Common Options Across Applications**

| Option | Applications | Purpose |
|--------|-------------|---------|
| Device path | All | Primary storage device |
| `-f <device>` | All except apfsutil | Secondary device for fusion drives |
| `-v <id>` | apfs-fuse, apfsutil | Volume ID selection |
| `-r <pass>` | apfs-fuse | Volume encryption password |
| `-d <level>` | apfs-fuse | Debug output level |

The applications use different initialization sequences but share common device discovery logic through `Device::OpenDevice()` and GPT partition detection via `GptPartitionMap`.

Sources: [apfsfuse/ApfsFuse.cpp:633-660](), [ApfsDump/Apfs.cpp:342-347](), [ApfsDumpQuick/ApfsDumpQuick.cpp:48-67]()

---


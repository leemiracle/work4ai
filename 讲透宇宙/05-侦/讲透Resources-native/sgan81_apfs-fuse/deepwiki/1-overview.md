<!-- source: DeepWiki mcp.deepwiki.com · repo sgan81/apfs-fuse · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [apfsfuse/ApfsFuse.cpp](apfsfuse/ApfsFuse.cpp)

</details>



This document provides a comprehensive overview of the apfs-fuse project, a read-only implementation of Apple File System (APFS) for FUSE (Filesystem in Userspace). The project enables mounting and accessing APFS volumes on Linux and other platforms, with support for encrypted volumes, compression, and various disk image formats.

For detailed information about building and installation, see [Getting Started](#1.1). For information about the individual applications and debugging tools, see [Applications](#3). For details about the underlying APFS implementation, see [Core Architecture](#2).

## Project Purpose and Capabilities

The apfs-fuse project serves as both a practical FUSE driver and a comprehensive APFS analysis toolkit. It provides:

**Primary FUSE Driver**: The `apfs-fuse` executable enables mounting APFS containers and volumes as read-only filesystems, supporting features like transparent decompression, extended attributes, and encrypted volume access.

**Analysis and Debugging Tools**: Multiple utilities (`apfs-dump`, `apfs-dump-quick`, `apfsutil`) provide detailed inspection capabilities for APFS structures, useful for forensics, debugging, and reverse engineering.

**Cross-Platform Device Support**: Abstracted device interface supporting physical drives, disk images (DMG, VDI), sparse images, and fusion drives across Linux, macOS, and Windows platforms.

Sources: [README.md:1-25](), [apfsfuse/ApfsFuse.cpp:1-25](), [CMakeLists.txt:1-15]()

## System Architecture Overview

The following diagram illustrates the high-level architecture and component relationships:

```mermaid
graph TB
    subgraph "Applications"
        FUSE["apfs-fuse<br/>FUSE Driver"]
        DUMP["apfs-dump<br/>Structure Analysis"]
        QUICK["apfs-dump-quick<br/>Fast Analysis"]
        UTIL["apfsutil<br/>Container Inspector"]
    end
    
    subgraph "APFS Core Library"
        CONTAINER["ApfsContainer<br/>Container Management"]
        VOLUME["ApfsVolume<br/>Volume Operations"]
        DIR["ApfsDir<br/>File/Directory Ops"]
        BTREE["BTree<br/>Generic B-tree Engine"]
        KEYMGR["KeyMgmt<br/>Encryption/Keys"]
        OMAP["ApfsNodeMapperBTree<br/>Object Mapping"]
    end
    
    subgraph "Utilities & Support"
        DECMPFS["Decmpfs<br/>File Decompression"]
        CRYPTO["crypto<br/>AES, SHA, DES"]
        UTIL_LIB["Util<br/>Core Utilities"]
        DUMPER["BlockDumper<br/>Structure Analysis"]
    end
    
    subgraph "Device Abstraction"
        DEVICE["Device Interface"]
        GPT["GptPartitionMap<br/>Partition Detection"]
        DEVLINUX["DeviceLinux"]
        DEVMAC["DeviceMac"]
        DEVDMG["DeviceDMG"]
        DEVSPARSE["DeviceSparseImage"]
    end
    
    FUSE --> CONTAINER
    DUMP --> CONTAINER
    QUICK --> CONTAINER
    UTIL --> CONTAINER
    
    CONTAINER --> VOLUME
    CONTAINER --> KEYMGR
    VOLUME --> DIR
    VOLUME --> OMAP
    DIR --> BTREE
    OMAP --> BTREE
    
    VOLUME --> DECMPFS
    KEYMGR --> CRYPTO
    CONTAINER --> UTIL_LIB
    DUMP --> DUMPER
    QUICK --> DUMPER
    
    CONTAINER --> DEVICE
    DEVICE --> GPT
    DEVICE --> DEVLINUX
    DEVICE --> DEVMAC
    DEVICE --> DEVDMG
    DEVICE --> DEVSPARSE
```

Sources: [CMakeLists.txt:58-108](), [apfsfuse/ApfsFuse.cpp:46-52]()

## Application Layer Components

This diagram shows the specific executable applications and their primary code entry points:

```mermaid
graph TD
    subgraph "Executable Applications"
        FUSEMAIN["apfs-fuse<br/>main()"]
        DUMPMAIN["apfs-dump<br/>main()"]
        QUICKMAIN["apfs-dump-quick<br/>main()"]
        UTILMAIN["apfsutil<br/>main()"]
    end
    
    subgraph "FUSE Operations"
        FUSEOPS["fuse_lowlevel_ops<br/>struct"]
        GETATTR["apfs_getattr()"]
        LOOKUP["apfs_lookup()"]
        OPEN["apfs_open()"]
        READ["apfs_read()"]
        READDIR["apfs_readdir()"]
        GETXATTR["apfs_getxattr()"]
    end
    
    subgraph "Core APFS Classes"
        APFSCONTAINER["ApfsContainer"]
        APFSVOLUME["ApfsVolume"] 
        APFSDIR["ApfsDir"]
        BLOCKDUMPER["BlockDumper"]
    end
    
    subgraph "Global State"
        GDISKMAIN["g_disk_main"]
        GCONTAINER["g_container"]
        GVOLUME["g_volume"]
        GVOLID["g_vol_id"]
    end
    
    FUSEMAIN --> FUSEOPS
    FUSEOPS --> GETATTR
    FUSEOPS --> LOOKUP
    FUSEOPS --> OPEN
    FUSEOPS --> READ
    FUSEOPS --> READDIR
    FUSEOPS --> GETXATTR
    
    GETATTR --> APFSDIR
    LOOKUP --> APFSDIR
    READ --> APFSDIR
    
    FUSEMAIN --> GDISKMAIN
    FUSEMAIN --> GCONTAINER
    FUSEMAIN --> GVOLUME
    
    DUMPMAIN --> BLOCKDUMPER
    QUICKMAIN --> BLOCKDUMPER
    UTILMAIN --> APFSCONTAINER
    
    GCONTAINER --> APFSCONTAINER
    GVOLUME --> APFSVOLUME
```

Sources: [apfsfuse/ApfsFuse.cpp:64-78](), [apfsfuse/ApfsFuse.cpp:713-963](), [apfsfuse/ApfsFuse.cpp:252-625]()

## Core APFS Implementation

The APFS implementation is structured around several key classes that mirror the on-disk APFS format:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ApfsContainer` | Container-level operations, manages devices and volumes | `Init()`, `GetVolume()`, `GetBlocksize()` |
| `ApfsVolume` | Volume-level operations, encryption, snapshots | Volume mounting, encryption handling |
| `ApfsDir` | File and directory operations | `GetInode()`, `ReadFile()`, `ListDirectory()`, `GetAttribute()` |
| `BTree` | Generic B-tree engine for APFS metadata | Tree traversal, key-value operations |
| `KeyMgmt` | Encryption key derivation and management | Key derivation, decryption operations |
| `ApfsNodeMapperBTree` | Object ID to physical address mapping | Object resolution and caching |

The system supports several advanced APFS features:

**Encryption Support**: Full software encryption including FileVault, with key derivation through PBKDF2 and AES-XTS encryption.

**Compression**: Transparent decompression of ZLib, LZVN, and LZFSE compressed files through the `Decmpfs` system.

**Multiple Device Types**: Support for fusion drives, disk images (DMG with compression/encryption), sparse images, and VirtualBox VDI files.

**Snapshot Access**: Ability to mount specific snapshots by XID (transaction identifier).

Sources: [ApfsLib/ApfsContainer.h](), [ApfsLib/ApfsVolume.h](), [ApfsLib/ApfsDir.h](), [ApfsLib/BTree.h](), [ApfsLib/KeyMgmt.h]()

## Device Abstraction Layer

The device abstraction enables cross-platform support and multiple image format handling:

```mermaid
graph TD
    subgraph "Device Factory"
        DEVICEOPEN["Device::OpenDevice()"]
        DETECT["File Extension Detection"]
    end
    
    subgraph "Device Implementations"
        DEVICELINUX["DeviceLinux<br/>Block devices, files"]
        DEVICEMAC["DeviceMac<br/>Block devices, ioctl"]
        DEVICEDMG["DeviceDMG<br/>Apple disk images"]
        DEVICESPARSE["DeviceSparseImage<br/>Sparse disk images"]
        DEVICEVDI["DeviceVDI<br/>VirtualBox images"]
    end
    
    subgraph "Storage Support"
        GPT["GptPartitionMap<br/>LoadAndVerify()<br/>FindFirstAPFSPartition()"]
        FUSION["Fusion Drive Support<br/>Main + Tier2 devices"]
    end
    
    DEVICEOPEN --> DETECT
    DETECT --> DEVICELINUX
    DETECT --> DEVICEMAC  
    DETECT --> DEVICEDMG
    DETECT --> DEVICESPARSE
    DETECT --> DEVICEVDI
    
    DEVICEOPEN --> GPT
    DEVICELINUX --> FUSION
    DEVICEMAC --> FUSION
```

The device layer automatically detects partition tables, handles multiple device configurations for fusion drives, and provides unified read operations across all supported formats.

Sources: [ApfsLib/Device.cpp](), [ApfsLib/DeviceLinux.cpp](), [ApfsLib/DeviceDMG.cpp](), [ApfsLib/GptPartitionMap.cpp](), [apfsfuse/ApfsFuse.cpp:818-891]()

---


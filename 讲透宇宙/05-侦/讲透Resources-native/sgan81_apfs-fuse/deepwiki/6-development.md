<!-- source: DeepWiki mcp.deepwiki.com · repo sgan81/apfs-fuse · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/BlockDumper.cpp](ApfsLib/BlockDumper.cpp)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This document provides essential information for developers working on or extending the apfs-fuse project. It covers the build system, debugging infrastructure, and development workflow. For information about using the built applications, see [Applications](#3). For details about the core APFS implementation, see [Core Architecture](#2).

## Build System Architecture

The project uses CMake as its build system, configured through [CMakeLists.txt:1-143](). The build system creates multiple libraries and executables with complex dependency relationships.

### Build Targets Structure

```mermaid
graph TD
    subgraph "External Dependencies"
        ZLIB["zlib"]
        BZIP2["bz2"]  
        FUSE["fuse3/fuse/osxfuse"]
    end
    
    subgraph "Built Libraries"
        LZFSE["lzfse<br/>Compression Library"]
        CRYPTO["crypto<br/>Cryptographic Functions"]
        APFS["apfs<br/>Core APFS Library"]
    end
    
    subgraph "Executable Targets"
        DUMP["apfs-dump"]
        QUICK["apfs-dump-quick"]  
        FUSEMAIN["apfs-fuse"]
        UTIL["apfsutil"]
    end
    
    LZFSE --> APFS
    CRYPTO --> APFS
    ZLIB --> APFS
    BZIP2 --> APFS
    
    APFS --> DUMP
    APFS --> QUICK
    APFS --> FUSEMAIN
    APFS --> UTIL
    
    FUSE --> FUSEMAIN
```

The `lzfse` library [CMakeLists.txt:22-37]() builds Apple's LZFSE compression implementation from `3rdparty/lzfse/src/`. The `crypto` library [CMakeLists.txt:39-56]() provides cryptographic primitives including AES, SHA, and DES implementations. The core `apfs` library [CMakeLists.txt:58-109]() contains all APFS-specific functionality and depends on the compression and crypto libraries.

### Cross-Platform Configuration

The build system handles platform-specific configurations, particularly for FUSE integration:

| Platform | FUSE Library | Configuration |
|----------|--------------|---------------|
| macOS | osxfuse | `/usr/local/lib/libosxfuse.dylib` [CMakeLists.txt:127]() |
| Linux | fuse3/fuse2 | Controlled by `USE_FUSE3` option [CMakeLists.txt:129-134]() |

**Sources:** [CMakeLists.txt:1-143]()

## Debugging Infrastructure

The project includes comprehensive debugging and analysis infrastructure centered around the `BlockDumper` class and related tools.

### Block Analysis System

```mermaid
graph TD
    subgraph "Analysis Entry Points"
        DUMPMAIN["apfs-dump"]
        DUMPQUICK["apfs-dump-quick"]
        UTILMAIN["apfsutil"]
    end
    
    subgraph "Core Analysis Engine"
        BLOCKDUMPER["BlockDumper<br/>Block Analysis"]
        DUMPNODE["DumpNode()<br/>Block Type Dispatch"]
        BTREE_DUMP["DumpBTNode()<br/>B-tree Analysis"]
    end
    
    subgraph "Block Type Handlers"
        NXSB["DumpBlk_NXSB()<br/>Container Superblock"]
        APSB["DumpBlk_APSB()<br/>Volume Superblock"]
        OMAP["DumpBlk_OM()<br/>Object Map"]
        CPM["DumpBlk_CPM()<br/>Checkpoint Map"]
        SM["DumpBlk_SM()<br/>Space Manager"]
    end
    
    subgraph "B-tree Entry Handlers"
        APFS_ROOT["DumpBTEntry_APFS_Root()<br/>File System Entries"]
        OMAP_ENTRY["DumpBTEntry_OMap()<br/>Object Map Entries"]
        EXTENT_REF["DumpBTEntry_APFS_ExtentRef()<br/>Extent References"]
    end
    
    DUMPMAIN --> BLOCKDUMPER
    DUMPQUICK --> BLOCKDUMPER
    UTILMAIN --> BLOCKDUMPER
    
    BLOCKDUMPER --> DUMPNODE
    DUMPNODE --> NXSB
    DUMPNODE --> APSB
    DUMPNODE --> OMAP
    DUMPNODE --> CPM
    DUMPNODE --> SM
    DUMPNODE --> BTREE_DUMP
    
    BTREE_DUMP --> APFS_ROOT
    BTREE_DUMP --> OMAP_ENTRY
    BTREE_DUMP --> EXTENT_REF
```

The `BlockDumper::DumpNode()` method [ApfsLib/BlockDumper.cpp:275-390]() serves as the main dispatch point, using the block's `o_type` field to route to specialized handlers. Each block type has a dedicated dump function that understands the specific structure layout.

### Block Type Detection

The system uses a comprehensive type identification system [ApfsLib/BlockDumper.cpp:2066-2114]():

```cpp
// Block type dispatch in DumpNode()
switch (obj->o_type & OBJECT_TYPE_MASK) {
    case OBJECT_TYPE_NX_SUPERBLOCK:
        DumpBlk_NXSB(); break;
    case OBJECT_TYPE_BTREE:
    case OBJECT_TYPE_BTREE_NODE:
        DumpBTNode_0(); break;
    case OBJECT_TYPE_SPACEMAN:
        DumpBlk_SM(); break;
    // ... additional cases
}
```

### Flag and Enum Interpretation

The debugging system includes extensive flag interpretation capabilities [ApfsLib/BlockDumper.cpp:33-259]() using `FlagDesc` structures to provide human-readable output:

| Flag Category | Usage | Example Flags |
|---------------|-------|---------------|
| `fd_obj_type` | Object header flags | `OBJ_EPHEMERAL`, `OBJ_ENCRYPTED` |
| `fd_nx_feat` | Container features | `NX_FEATURE_DEFRAG`, `NX_FEATURE_LCFD` |
| `fd_apfs_fs_flags` | Volume flags | `APFS_FS_UNENCRYPTED`, `APFS_FS_ONEKEY` |
| `fd_j_inode_flags` | Inode flags | `INODE_HAS_RSRC_FORK`, `INODE_IS_SPARSE` |

**Sources:** [ApfsLib/BlockDumper.cpp:1-2204]()

## Development Workflow

### Compiler Configuration

The build system sets strict compiler flags [CMakeLists.txt:13-14]():
- `-Wall -Wextra` for comprehensive warnings
- C99 standard for C code [CMakeLists.txt:9]()
- C++11 standard for C++ code [CMakeLists.txt:10]()

Optional debugging configurations are available but commented out [CMakeLists.txt:16-18](), including sanitizer support and architecture-specific optimizations.

### Debug Output System

The codebase uses conditional debug output through the `g_debug` global variable system, allowing selective enabling of debug information during development and analysis.

### Build System Integration

```mermaid
graph TD
    subgraph "Build Configuration"
        CMAKE["CMake Configuration"]
        PLATFORM["Platform Detection"]
        DEPS["Dependency Resolution"]
    end
    
    subgraph "Library Build Process"  
        LZFSE_BUILD["Build lzfse"]
        CRYPTO_BUILD["Build crypto"]
        APFS_BUILD["Build apfs"]
    end
    
    subgraph "Executable Build Process"
        DUMP_BUILD["Build apfs-dump"]
        QUICK_BUILD["Build apfs-dump-quick"] 
        FUSE_BUILD["Build apfs-fuse"]
        UTIL_BUILD["Build apfsutil"]
    end
    
    subgraph "Installation"
        INSTALL["Install Targets"]
    end
    
    CMAKE --> PLATFORM
    PLATFORM --> DEPS
    DEPS --> LZFSE_BUILD
    LZFSE_BUILD --> CRYPTO_BUILD
    CRYPTO_BUILD --> APFS_BUILD
    APFS_BUILD --> DUMP_BUILD
    APFS_BUILD --> QUICK_BUILD
    APFS_BUILD --> FUSE_BUILD
    APFS_BUILD --> UTIL_BUILD
    DUMP_BUILD --> INSTALL
    FUSE_BUILD --> INSTALL
    UTIL_BUILD --> INSTALL
```

The installation process [CMakeLists.txt:140-142]() deploys `apfs-fuse` and `apfsutil` to the system binary directory, making them available for end-user execution.

**Sources:** [CMakeLists.txt:1-143]()

---


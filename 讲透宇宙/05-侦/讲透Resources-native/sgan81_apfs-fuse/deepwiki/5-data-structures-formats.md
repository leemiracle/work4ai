<!-- source: DeepWiki mcp.deepwiki.com · repo sgan81/apfs-fuse · page 5 Data Structures & Formats · fetched 2026-11-16 -->

# Data Structures & Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ApfsLib/ApfsContainer.h](ApfsLib/ApfsContainer.h)
- [ApfsLib/DiskStruct.h](ApfsLib/DiskStruct.h)

</details>



This document covers the on-disk data structures and internal data representations used throughout the APFS-FUSE implementation. It focuses on structure definitions, object layout concepts, and the relationships between different data format categories.

For detailed information about specific APFS on-disk structure layouts and their field meanings, see [APFS On-Disk Structures](#5.1). For information about how these structures are used in the core APFS implementation classes, see [Core Architecture](#2).

## Structure Organization Overview

APFS data structures are organized in a hierarchical manner with distinct categories for different system layers. The primary structure definitions are located in [ApfsLib/DiskStruct.h]() and establish the foundation for all APFS operations.

```mermaid
graph TD
    subgraph "Physical Storage Layer"
        OBJ["obj_phys_t<br/>Universal Object Header"]
        PRANGE["prange_t<br/>Physical Range"]
    end
    
    subgraph "Container Layer Structures"
        NXSB["nx_superblock_t<br/>Container Superblock"]
        CPM["checkpoint_map_phys_t<br/>Checkpoint Mapping"]
        OMAP["omap_phys_t<br/>Object Mapping"]
        SPACEMAN["spaceman_phys_t<br/>Space Management"]
    end
    
    subgraph "Volume Layer Structures"
        APFSSB["apfs_superblock_t<br/>Volume Superblock"]
        JSTRUCTS["j_*_t Structures<br/>File System Records"]
        BTREE["btree_node_phys_t<br/>B-tree Nodes"]
    end
    
    subgraph "Encryption Structures"
        CRYPTO["wrapped_crypto_state_t<br/>Crypto State"]
        KEYBAG["keybag_entry_t<br/>Key Storage"]
        KEYVAL["j_crypto_val_t<br/>Crypto Values"]
    end
    
    OBJ --> NXSB
    OBJ --> CPM
    OBJ --> OMAP
    OBJ --> SPACEMAN
    OBJ --> APFSSB
    OBJ --> BTREE
    
    PRANGE --> SPACEMAN
    PRANGE --> NXSB
    
    CRYPTO --> KEYBAG
    CRYPTO --> KEYVAL
```

Sources: [ApfsLib/DiskStruct.h:78-84](), [ApfsLib/DiskStruct.h:203-255](), [ApfsLib/DiskStruct.h:416-488]()

## Core Object System

All APFS on-disk structures begin with the universal object header `obj_phys_t`, which provides object identification, transaction tracking, and integrity verification.

### Object Header Format

```mermaid
graph LR
    subgraph "obj_phys_t Structure"
        CKSUM["o_cksum[8]<br/>Checksum"]
        OID["o_oid<br/>Object ID"]
        XID["o_xid<br/>Transaction ID"]
        TYPE["o_type<br/>Object Type"]
        SUBTYPE["o_subtype<br/>Object Subtype"]
    end
    
    CKSUM --> OID
    OID --> XID
    XID --> TYPE
    TYPE --> SUBTYPE
```

The object type field uses a combination of base type and flags to identify structure purpose and storage characteristics:

| Object Type Category | Example Types | Storage Flags |
|---------------------|---------------|---------------|
| Container Objects | `OBJECT_TYPE_NX_SUPERBLOCK` | `OBJ_PHYSICAL` |
| B-tree Structures | `OBJECT_TYPE_BTREE_NODE` | `OBJ_PHYSICAL \| OBJ_VIRTUAL` |
| Volume Objects | `OBJECT_TYPE_FS` | `OBJ_VIRTUAL` |
| Key Management | `OBJECT_TYPE_CONTAINER_KEYBAG` | `OBJ_PHYSICAL \| OBJ_ENCRYPTED` |

Sources: [ApfsLib/DiskStruct.h:78-84](), [ApfsLib/DiskStruct.h:91-149]()

## Data Type Foundations

### Endianness and Type Safety

All multi-byte fields use little-endian typed wrappers to ensure cross-platform compatibility:

```mermaid
graph TD
    subgraph "Type System"
        LE_TYPES["le_uint64_t<br/>le_uint32_t<br/>le_uint16_t"]
        SPECIAL_TYPES["le_paddr_t<br/>le_oid_t<br/>le_xid_t"]
        CRYPTO_TYPES["le_crypto_flags_t<br/>le_cp_key_class_t"]
    end
    
    LE_TYPES --> SPECIAL_TYPES
    LE_TYPES --> CRYPTO_TYPES
```

Sources: [ApfsLib/DiskStruct.h:34-52]()

### Structure Packing

All structures use byte-aligned packing to match on-disk layout exactly:

```c
#pragma pack(push)
#pragma pack(1)
// Structure definitions
#pragma pack(pop)
```

Sources: [ApfsLib/DiskStruct.h:27-28](), [ApfsLib/DiskStruct.h:1515]()

## Container-Level Data Structures

### Container Superblock Architecture

The `nx_superblock_t` serves as the root structure for entire APFS containers and references all major subsystems:

```mermaid
graph TD
    subgraph "nx_superblock_t Key Fields"
        MAGIC["nx_magic<br/>Container Identifier"]
        GEOMETRY["nx_block_size<br/>nx_block_count<br/>Storage Geometry"]
        FEATURES["nx_features<br/>nx_incompatible_features<br/>Feature Flags"]
        OBJECTS["nx_spaceman_oid<br/>nx_omap_oid<br/>nx_fs_oid[100]<br/>Object References"]
        CRYPTO["nx_keylocker<br/>nx_mkb_locker<br/>Encryption Areas"]
    end
    
    MAGIC --> GEOMETRY
    GEOMETRY --> FEATURES  
    FEATURES --> OBJECTS
    OBJECTS --> CRYPTO
```

Sources: [ApfsLib/DiskStruct.h:203-255]()

### Object Mapping System

The object mapping system translates virtual object IDs to physical addresses through structured key-value pairs:

| Structure | Purpose | Key Type | Value Type |
|-----------|---------|----------|------------|
| `omap_phys_t` | Object Map Header | - | Tree References |
| `omap_key_t` | Object Lookup Key | Object ID + Transaction ID | - |
| `omap_val_t` | Physical Location | - | Physical Address + Flags |

Sources: [ApfsLib/DiskStruct.h:306-334]()

## Volume-Level Data Structures  

### Volume Superblock Structure

The `apfs_superblock_t` defines individual volume characteristics and references volume-specific B-trees:

```mermaid
graph TD
    subgraph "apfs_superblock_t Core Components"
        VOLMETA["apfs_magic<br/>apfs_fs_index<br/>Volume Identity"]
        FEATURES["apfs_features<br/>apfs_incompatible_features<br/>Volume Features"]
        TREES["apfs_root_tree_oid<br/>apfs_extentref_tree_oid<br/>apfs_snap_meta_tree_oid<br/>B-tree References"]
        STATS["apfs_num_files<br/>apfs_num_directories<br/>File System Statistics"]
        CRYPTO["apfs_meta_crypto<br/>Volume Encryption State"]
    end
    
    VOLMETA --> FEATURES
    FEATURES --> TREES
    TREES --> STATS
    STATS --> CRYPTO
```

Sources: [ApfsLib/DiskStruct.h:416-488]()

### File System Record Types

APFS uses a unified key-value system for all file system metadata with object type encoding in the key:

| Record Type | Key Structure | Value Structure | Purpose |
|-------------|---------------|-----------------|---------|
| `APFS_TYPE_INODE` | `j_inode_key_t` | `j_inode_val_t` | File/Directory Metadata |
| `APFS_TYPE_DIR_REC` | `j_drec_key_t` | `j_drec_val_t` | Directory Entries |
| `APFS_TYPE_XATTR` | `j_xattr_key_t` | `j_xattr_val_t` | Extended Attributes |
| `APFS_TYPE_FILE_EXTENT` | `j_file_extent_key_t` | `j_file_extent_val_t` | File Data Mapping |

Sources: [ApfsLib/DiskStruct.h:583-604](), [ApfsLib/DiskStruct.h:501-531]()

## B-Tree Node Structure

### Node Layout Architecture

B-tree nodes use a sophisticated layout system supporting both fixed and variable-size key-value pairs:

```mermaid
graph TD
    subgraph "btree_node_phys_t Layout"
        HEADER["obj_phys_t<br/>Object Header"]
        NODEINFO["btn_flags<br/>btn_level<br/>btn_nkeys<br/>Node Metadata"]
        SPACES["btn_table_space<br/>btn_free_space<br/>Space Management"]
        FREELISTS["btn_key_free_list<br/>btn_val_free_list<br/>Free Space Lists"]
        DATA["btn_data[]<br/>Variable Data Area"]
    end
    
    HEADER --> NODEINFO
    NODEINFO --> SPACES
    SPACES --> FREELISTS
    FREELISTS --> DATA
```

### Key-Value Location System

B-tree nodes use location descriptors to manage variable-size entries:

| Structure | Purpose | Usage |
|-----------|---------|--------|
| `nloc_t` | Offset + Length Pair | Space Management |
| `kvloc_t` | Key-Value Location Pair | Variable-Size Entries |
| `kvoff_t` | Key-Value Offset Pair | Fixed-Size Entries |

Sources: [ApfsLib/DiskStruct.h:923-934](), [ApfsLib/DiskStruct.h:960-968]()

## Encryption Data Structures

### Cryptographic State Management

APFS encryption uses wrapped key structures that encapsulate cryptographic metadata:

```mermaid
graph TD
    subgraph "Encryption Structure Hierarchy"
        WCS["wrapped_crypto_state_t<br/>Base Crypto State"]
        WMCS["wrapped_meta_crypto_state_t<br/>Metadata Crypto State"]
        KEYBAG["keybag_entry_t<br/>Individual Key Entry"]
        LOCKER["kb_locker_t<br/>Key Container"]
    end
    
    WCS --> WMCS
    KEYBAG --> LOCKER
    WCS --> KEYBAG
```

### Key Management Object Types

The key management system uses specific object types for different key scopes:

| Object Type | Constant Value | Purpose |
|-------------|----------------|---------|
| Container Keybag | `0x7379656B` ('keys') | Container-level Keys |
| Volume Keybag | `0x73636572` ('recs') | Volume-specific Keys |
| Media Keybag | `0x79656B6D` ('mkey') | Media Encryption Keys |

Sources: [ApfsLib/DiskStruct.h:54-73](), [ApfsLib/DiskStruct.h:137-139](), [ApfsLib/DiskStruct.h:1318-1361]()

## Extended Field System

### Variable Extension Framework

APFS uses an extensible field system for optional metadata through the `xf_blob_t` and `x_field_t` structures:

```mermaid
graph TD
    subgraph "Extended Field Architecture"
        BLOB["xf_blob_t<br/>Extension Container"]
        FIELD["x_field_t<br/>Individual Extension"]
        TYPES["Extension Types<br/>INO_EXT_TYPE_*<br/>DREC_EXT_TYPE_*"]
        DATA["Variable Extension Data"]
    end
    
    BLOB --> FIELD
    FIELD --> TYPES
    FIELD --> DATA
```

Common extension types include document IDs, finder info, data streams, and sparse file metadata.

Sources: [ApfsLib/DiskStruct.h:804-844]()

## Structure Validation and Integrity

### Magic Number System

All major structures use magic numbers for type validation:

| Structure | Magic Value | ASCII Representation |
|-----------|-------------|---------------------|
| Container Superblock | `0x4253584E` | 'BSXN' |
| Volume Superblock | `0x42535041` | 'BSPA' |
| EFI Jumpstart | `0x5244534A` | 'RDSJ' |

### Checksum Integration

The universal object header includes an 8-byte checksum field supporting multiple checksum algorithms for data integrity verification.

Sources: [ApfsLib/DiskStruct.h:166](), [ApfsLib/DiskStruct.h:337](), [ApfsLib/DiskStruct.h:152](), [ApfsLib/DiskStruct.h:76]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo sleuthkit/sleuthkit · page 4 Core C/C++ Components · fetched 2026-11-19 -->

# Core C/C++ Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API-CHANGES.txt](API-CHANGES.txt)
- [bindings/java/build-unix.xml](bindings/java/build-unix.xml)
- [bindings/java/build-windows.xml](bindings/java/build-windows.xml)
- [bindings/java/build.xml](bindings/java/build.xml)
- [bindings/java/doxygen/Doxyfile](bindings/java/doxygen/Doxyfile)
- [bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java](bindings/java/src/org/sleuthkit/datamodel/Examples/Sample.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java](bindings/java/src/org/sleuthkit/datamodel/LibraryLock.java)
- [bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java](bindings/java/src/org/sleuthkit/datamodel/LibraryUtils.java)
- [case-uco/java/nbproject/project.properties](case-uco/java/nbproject/project.properties)
- [configure.ac](configure.ac)
- [debian/changelog](debian/changelog)
- [debian/sleuthkit-java.install](debian/sleuthkit-java.install)
- [packages/sleuthkit.spec](packages/sleuthkit.spec)
- [test/tsk/fs/test_ffs.cpp](test/tsk/fs/test_ffs.cpp)
- [tools/hashtools/hfind.cpp](tools/hashtools/hfind.cpp)
- [tsk/base/mymalloc.c](tsk/base/mymalloc.c)
- [tsk/base/tsk_base.h](tsk/base/tsk_base.h)
- [tsk/docs/Doxyfile](tsk/docs/Doxyfile)
- [tsk/fs/btrfs.cpp](tsk/fs/btrfs.cpp)
- [tsk/fs/fs_open.c](tsk/fs/fs_open.c)
- [tsk/fs/fs_types.c](tsk/fs/fs_types.c)
- [tsk/fs/lzvn.c](tsk/fs/lzvn.c)
- [tsk/fs/lzvn.h](tsk/fs/lzvn.h)
- [tsk/fs/ntfs_dent.cpp](tsk/fs/ntfs_dent.cpp)
- [tsk/fs/rawfs.c](tsk/fs/rawfs.c)
- [tsk/fs/swapfs.c](tsk/fs/swapfs.c)
- [tsk/fs/tsk_btrfs.h](tsk/fs/tsk_btrfs.h)
- [tsk/fs/tsk_ext2fs.h](tsk/fs/tsk_ext2fs.h)
- [tsk/fs/tsk_fs.h](tsk/fs/tsk_fs.h)
- [tsk/fs/tsk_fs_i.h](tsk/fs/tsk_fs_i.h)
- [tsk/fs/tsk_hfs.h](tsk/fs/tsk_hfs.h)
- [tsk/fs/tsk_ntfs.h](tsk/fs/tsk_ntfs.h)
- [tsk/fs/tsk_yaffs.h](tsk/fs/tsk_yaffs.h)
- [tsk/fs/yaffs.cpp](tsk/fs/yaffs.cpp)
- [tsk/hashdb/hashkeeper.c](tsk/hashdb/hashkeeper.c)
- [tsk/hashdb/sqlite_hdb.cpp](tsk/hashdb/sqlite_hdb.cpp)
- [tsk/hashdb/tsk_hashdb.h](tsk/hashdb/tsk_hashdb.h)
- [tsk/hashdb/tsk_hashdb_i.h](tsk/hashdb/tsk_hashdb_i.h)
- [tsk/img/aff.c](tsk/img/aff.c)
- [tsk/img/aff.h](tsk/img/aff.h)
- [tsk/img/ewf.cpp](tsk/img/ewf.cpp)
- [tsk/img/ewf.h](tsk/img/ewf.h)
- [tsk/img/img_writer.cpp](tsk/img/img_writer.cpp)
- [tsk/img/img_writer.h](tsk/img/img_writer.h)
- [tsk/img/qcow.cpp](tsk/img/qcow.cpp)
- [tsk/img/vhd.cpp](tsk/img/vhd.cpp)
- [tsk/img/vhd.h](tsk/img/vhd.h)
- [tsk/img/vmdk.cpp](tsk/img/vmdk.cpp)
- [tsk/img/vmdk.h](tsk/img/vmdk.h)

</details>



This page documents the core native components that form the foundation of The Sleuth Kit (TSK). These components provide the fundamental data structures and algorithms for disk image access, volume management, and file system analysis. The TSK architecture is designed with a layered approach where these C/C++ components serve as the foundation upon which the higher-level functionality is built.

For information about the Java bindings that provide access to these components, see [Java API](#3).

## Architecture Overview

The Core C/C++ Components form the foundation of The Sleuth Kit, providing the essential functionality for digital forensics analysis. These components are organized into several main subsystems:

```mermaid
graph TD
    subgraph "Core C/C++ Library"
        IMG["Image Layer<br>(tsk_img)"]
        VS["Volume System Layer<br>(tsk_vs)"]
        FS["File System Layer<br>(tsk_fs)"]
        BASE["Base Services<br>(tsk_base)"]
        AUTO["Automation<br>(tsk_auto)"]
        HASH["Hash Database<br>(tsk_hashdb)"]
    end
    
    BASE --> IMG
    BASE --> VS
    BASE --> FS
    
    IMG --> VS
    VS --> FS
    
    AUTO --> FS
    AUTO --> IMG
    AUTO --> VS
    
    FS --> HASH
```

Sources: `tsk/fs/fs_open.c`, `tsk/img/img_writer.cpp`, `tsk/fs/tsk_fs_i.h`

## Base Services

The Base Services layer provides fundamental functionality used throughout the toolkit, including error handling, data type definitions, and memory management utilities.

Key components include:

- **Error Handling**: Functions for error reporting and tracking
- **Memory Management**: Custom allocation functions that integrate with error handling
- **Data Types**: Common data type definitions used across the toolkit
- **Utility Functions**: String processing, file handling, and other common operations

```mermaid
classDiagram
    class TSK_ERROR {
        +uint32_t t_errno
        +char t_errstr[512]
        +setErrno(uint32_t)
        +setErrstr(char*)
        +reset()
    }
    
    class MemoryManagement {
        +tsk_malloc(size_t)
        +tsk_realloc(void*, size_t)
    }
```

Sources: `tsk/base/mymalloc.c`

## Image Handling Layer

The Image Handling layer provides a unified interface for reading different disk image formats. It abstracts the underlying image format details, allowing higher layers to access disk content without concern for the specific image format.

### Supported Image Formats

The Image layer supports various disk image formats through both built-in code and external libraries:

| Format | Description | Implementation Files |
|--------|-------------|---------------------|
| Raw    | Raw/dd disk images | Native implementation |
| EWF    | EnCase/Expert Witness Format | `tsk/img/ewf.cpp`, `tsk/img/ewf.h` |
| AFF    | Advanced Forensic Format | `tsk/img/aff.c`, `tsk/img/aff.h` |
| VHD    | Virtual Hard Disk | `tsk/img/vhd.cpp`, `tsk/img/vhd.h` |
| VMDK   | VMware Virtual Disk | `tsk/img/vmdk.cpp`, `tsk/img/vmdk.h` |
| QCOW   | QEMU Copy-On-Write | `tsk/img/qcow.cpp` |

### Image Layer Architecture

The image layer uses a common interface structure with format-specific implementations:

```mermaid
classDiagram
    class TSK_IMG_INFO {
        +TSK_IMG_TYPE_ENUM itype
        +uint8_t sector_size
        +TSK_OFF_T size
        +ssize_t(*read)(TSK_IMG_INFO*, TSK_OFF_T, char*, size_t)
        +void(*close)(TSK_IMG_INFO*)
        +void(*imgstat)(TSK_IMG_INFO*, FILE*)
    }
    
    class IMG_RAW_INFO {
        +TSK_IMG_INFO img_info
        +int num_img
        +TSK_TCHAR** images
        +TSK_IMG_WRITER* img_writer
    }
    
    class IMG_EWF_INFO {
        +TSK_IMG_INFO img_info
        +libewf_handle_t* handle
        +char md5hash[33]
        +int md5hash_isset
        +char sha1hash[41]
        +int sha1hash_isset
        +tsk_lock_t read_lock
    }
    
    class IMG_AFF_INFO {
        +TSK_IMG_INFO img_info
        +AFFILE* af_file
        +tsk_lock_t read_lock
        +TSK_OFF_T seek_pos
        +uint16_t type
    }
    
    class IMG_VMDK_INFO {
        +TSK_IMG_INFO img_info
        +libvmdk_handle_t* handle
        +tsk_lock_t read_lock
    }
    
    TSK_IMG_INFO <|-- IMG_RAW_INFO
    TSK_IMG_INFO <|-- IMG_EWF_INFO
    TSK_IMG_INFO <|-- IMG_AFF_INFO
    TSK_IMG_INFO <|-- IMG_VMDK_INFO
```

Sources: `tsk/img/img_writer.cpp`, `tsk/img/ewf.cpp`, `tsk/img/aff.c`, `tsk/img/vmdk.cpp`, `tsk/img/vhd.cpp`, `tsk/img/qcow.cpp`

### Image Writer

The toolkit includes functionality to create disk images (currently in VHD format) from raw data sources:

```mermaid
graph TD
    subgraph "Image Writer (VHD Implementation)"
        IW["TSK_IMG_WRITER Structure"]
        ADD["tsk_img_writer_add()"]
        CLOSE["tsk_img_writer_close()"]
        FINISH["tsk_img_writer_finish_image()"]
        
        IW --> ADD
        IW --> CLOSE
        IW --> FINISH
        
        ADD --> BLOCKS["Block Management"]
        BLOCKS --> BITMAP["Sector Bitmaps"]
        BLOCKS --> BAT["Block Allocation Table"]
        
        FINISH --> COMPLETE["Complete Missing Blocks"]
    end
```

Sources: `tsk/img/img_writer.cpp`, `tsk/img/img_writer.h`

## File System Layer

The File System layer provides interfaces for analyzing and extracting data from various file systems. It abstracts the underlying file system details, allowing consistent access to file system structures.

### Supported File Systems

The File System layer supports numerous file systems:

| File System | Description | Implementation Files |
|-------------|-------------|---------------------|
| NTFS        | Windows NT File System | `tsk/fs/ntfs_dent.cpp`, `tsk/fs/tsk_ntfs.h` |
| FAT         | FAT12/16/32 and exFAT | `tsk/fs/tsk_fs.h` |
| EXT         | Linux Extended File System 2/3/4 | `tsk/fs/tsk_ext2fs.h` |
| HFS/HFS+    | Apple Hierarchical File System | `tsk/fs/tsk_hfs.h` |
| YAFFS2      | Yet Another Flash File System | `tsk/fs/yaffs.cpp`, `tsk/fs/tsk_yaffs.h` |
| BTRFS       | B-Tree File System | `tsk/fs/btrfs.cpp`, `tsk/fs/tsk_btrfs.h` |
| ISO9660     | CD-ROM File System | `tsk/fs/tsk_fs.h` |
| APFS        | Apple File System | `tsk/fs/tsk_fs.h` |
| XFS         | XFS File System (experimental) | `tsk/fs/tsk_fs.h` |
| UFS/FFS     | Unix File System | `tsk/fs/tsk_fs.h` |
| RAW/SWAP    | Raw data and swap partitions | `tsk/fs/rawfs.c`, `tsk/fs/swapfs.c` |

### File System Layer Architecture

```mermaid
classDiagram
    class TSK_FS_INFO {
        +uint8_t ftype
        +TSK_IMG_INFO* img_info
        +TSK_OFF_T offset
        +TSK_DADDR_T block_size
        +TSK_DADDR_T block_count
        +TSK_INUM_T root_inum
        +TSK_INUM_T first_inum
        +TSK_INUM_T last_inum
        +void(*close)(TSK_FS_INFO*)
        +TSK_RETVAL_ENUM(*inode_walk)(TSK_FS_INFO*, TSK_INUM_T, TSK_INUM_T, TSK_FS_META_FLAG_ENUM, TSK_FS_META_WALK_CB, void*)
        +TSK_RETVAL_ENUM(*block_walk)(TSK_FS_INFO*, TSK_DADDR_T, TSK_DADDR_T, TSK_FS_BLOCK_WALK_FLAG_ENUM, TSK_FS_BLOCK_WALK_CB, void*)
        +TSK_FS_BLOCK_FLAG_ENUM(*block_getflags)(TSK_FS_INFO*, TSK_DADDR_T)
        +uint8_t(*inode_lookup)(TSK_FS_INFO*, TSK_FS_FILE*, TSK_INUM_T)
        +uint8_t(*dir_open_meta)(TSK_FS_INFO*, TSK_FS_DIR**, TSK_INUM_T)
    }
    
    class NTFS_INFO {
        +TSK_FS_INFO fs_info
        +ntfs_sb* fs
        +uint8_t ver
        +TSK_INUM_T root_mft_addr
        +TSK_DADDR_T mft_data_run
        +uint32_t mft_data_run_len
        +TSK_LIST* orphan_map
        +uint8_t(*mft_record_walk)(NTFS_INFO*, TSK_FS_ATTR*, uint8_t(*)(NTFS_INFO*, MFT_RECORD*, unsigned int, void*), void*)
    }
    
    class EXT2FS_INFO {
        +TSK_FS_INFO fs_info
        +ext2fs_sb* fs
        +uint8_t groups_dirty
        +ext2fs_gd* grp_buf
        +uint32_t groups_count
        +uint8_t dedup_blocks_processed
    }
    
    class YAFFSFS_INFO {
        +TSK_FS_INFO fs_info
        +uint32_t page_size
        +uint32_t spare_size
        +uint32_t chunks_per_block
    }
    
    class BTRFS_INFO {
        +TSK_FS_INFO fs_info
        +uint8_t num_bytes_in_csum
        +const char* uuid
        +void* cache_tree_nodes
        +uint8_t fs_state
    }
    
    TSK_FS_INFO <|-- NTFS_INFO
    TSK_FS_INFO <|-- EXT2FS_INFO
    TSK_FS_INFO <|-- YAFFSFS_INFO
    TSK_FS_INFO <|-- BTRFS_INFO
```

Sources: `tsk/fs/tsk_fs_i.h`, `tsk/fs/tsk_ntfs.h`, `tsk/fs/tsk_ext2fs.h`, `tsk/fs/yaffs.cpp`, `tsk/fs/btrfs.cpp`

### File System Opening Process

The file system opening process is designed to autodetect and open the appropriate file system type:

```mermaid
graph TD
    START["tsk_fs_open_img"]
    DETECT["Autodetect?"]
    TRY_ALL["Try all file system types"]
    OPEN_SPECIFIC["Open specific file system"]
    SUCCESS["Return TSK_FS_INFO object"]
    ERROR["Return NULL + set error"]
    
    START --> DETECT
    DETECT -->|"Yes (TSK_FS_TYPE_DETECT)"| TRY_ALL
    DETECT -->|"No (Specific Type)"| OPEN_SPECIFIC
    
    TRY_ALL -->|"Found unique match"| SUCCESS
    TRY_ALL -->|"Multiple matches"| ERROR
    TRY_ALL -->|"No matches"| ERROR
    
    OPEN_SPECIFIC -->|"Success"| SUCCESS
    OPEN_SPECIFIC -->|"Failure"| ERROR
```

Sources: `tsk/fs/fs_open.c`

## Core Data Structures

The Core C/C++ Components define several key data structures that represent the fundamental concepts in digital forensics:

### Block-Related Structures

```mermaid
classDiagram
    class TSK_FS_BLOCK {
        +int tag
        +TSK_FS_INFO* fs_info
        +char* buf
        +TSK_DADDR_T addr
        +TSK_FS_BLOCK_FLAG_ENUM flags
    }
```

### File Content Structures

```mermaid
classDiagram
    class TSK_FS_ATTR {
        +TSK_FS_ATTR* next
        +TSK_FS_FILE* fs_file
        +TSK_FS_ATTR_FLAG_ENUM flags
        +char* name
        +size_t name_size
        +TSK_FS_ATTR_TYPE_ENUM type
        +uint16_t id
        +TSK_OFF_T size
        +non_resident_data nrd
        +resident_data rd
    }
    
    class TSK_FS_ATTR_RUN {
        +TSK_FS_ATTR_RUN* next
        +TSK_DADDR_T offset
        +TSK_DADDR_T addr
        +TSK_DADDR_T len
        +TSK_DADDR_T crypto_id
        +TSK_FS_ATTR_RUN_FLAG_ENUM flags
    }
    
    TSK_FS_ATTR "1" --> "*" TSK_FS_ATTR_RUN : "for non-resident data"
```

### File Metadata and Name Structures

```mermaid
classDiagram
    class TSK_FS_FILE {
        +TSK_FS_INFO* fs_info
        +TSK_FS_META* meta
        +const char* name
        +TSK_FS_NAME* name
        +TSK_FS_DIR* fs_dir
        +TSK_FS_ATTRLIST* meta_attr
        +TSK_FS_ATTR_TYPE_ENUM meta_type
        +uint16_t meta_id
    }
    
    class TSK_FS_META {
        +TSK_INUM_T addr
        +TSK_FS_META_TYPE_ENUM type
        +TSK_FS_META_FLAG_ENUM flags
        +uint32_t mode
        +TSK_FS_META_MODE_ENUM mode_as_is
        +int nlink
        +uint32_t uid
        +uint32_t gid
        +TSK_OFF_T size
        +time_t mtime
        +time_t atime
        +time_t ctime
        +TSK_FS_META_NAME_LIST* name2
        +TSK_FS_META_SEQ seq
    }
    
    class TSK_FS_META_NAME_LIST {
        +TSK_FS_META_NAME_LIST* next
        +char name[512]
        +TSK_INUM_T par_inode
        +uint32_t par_seq
    }
    
    class TSK_FS_NAME {
        +TSK_FS_NAME* next
        +char name[256*4]
        +size_t name_size
        +TSK_INUM_T meta_addr
        +TSK_FS_META_SEQ meta_seq
        +TSK_FS_NAME_TYPE_ENUM type
        +TSK_FS_NAME_FLAG_ENUM flags
        +char shrt_name[256]
        +size_t shrt_name_size
        +uint32_t hash
    }
    
    TSK_FS_FILE "1" --> "1" TSK_FS_META : "metadata"
    TSK_FS_FILE "1" --> "1" TSK_FS_NAME : "name"
    TSK_FS_META "1" --> "*" TSK_FS_META_NAME_LIST : "alternate names"
```

Sources: `tsk/fs/tsk_fs.h`, `tsk/fs/tsk_fs_i.h`

## File Access Workflow

The following diagram illustrates the typical workflow for accessing file content through the Core C/C++ Components:

```mermaid
sequenceDiagram
    participant App as Application
    participant FSL as File System Layer
    participant IL as Image Layer
    
    App->>FSL: tsk_fs_open_img()
    Note over FSL: Detect and open file system
    FSL->>IL: Open image
    IL-->>FSL: Return TSK_IMG_INFO
    FSL-->>App: Return TSK_FS_INFO
    
    App->>FSL: tsk_fs_file_open_meta()
    Note over FSL: Open file by inode
    FSL-->>App: Return TSK_FS_FILE
    
    App->>FSL: tsk_fs_file_read()
    FSL->>FSL: Process file attributes
    FSL->>IL: Read from image
    IL-->>FSL: Return data
    FSL-->>App: Return file content
    
    App->>FSL: tsk_fs_file_close()
    Note over FSL: Clean up file resources
```

Sources: `tsk/fs/fs_open.c`, `tsk/fs/tsk_fs.h`

## Key API Functions

### Image Layer API

| Function | Purpose | Description |
|----------|---------|-------------|
| `tsk_img_open` | Open disk image | Creates a TSK_IMG_INFO object for a specified image |
| `tsk_img_open_utf8` | Open disk image with UTF-8 path | Creates a TSK_IMG_INFO object with UTF-8 path |
| `tsk_img_read` | Read from disk image | Reads data from a specified offset in the image |
| `tsk_img_close` | Close disk image | Frees resources associated with a TSK_IMG_INFO object |
| `tsk_img_writer_create` | Create disk image writer | Initializes a writer to create a VHD image |

### File System Layer API

| Function | Purpose | Description |
|----------|---------|-------------|
| `tsk_fs_open_img` | Open file system | Creates a TSK_FS_INFO object for a file system at a specified offset |
| `tsk_fs_open_vol` | Open file system on volume | Creates a TSK_FS_INFO object for a file system in a volume |
| `tsk_fs_file_open` | Open file by path | Opens a file specified by path |
| `tsk_fs_file_open_meta` | Open file by metadata address | Opens a file specified by its metadata address (inode) |
| `tsk_fs_file_read` | Read file content | Reads content from an open file |
| `tsk_fs_file_attr_walk` | Walk through file attributes | Processes all attributes in a file |
| `tsk_fs_dir_open` | Open directory by path | Opens a directory specified by path |
| `tsk_fs_dir_open_meta` | Open directory by metadata address | Opens a directory specified by its metadata address |
| `tsk_fs_dir_walk` | Walk through directory entries | Processes all entries in a directory |
| `tsk_fs_block_walk` | Walk through file system blocks | Processes blocks in a file system |
| `tsk_fs_inode_walk` | Walk through file system inodes | Processes metadata structures in a file system |

Sources: `tsk/fs/tsk_fs.h`, `tsk/fs/fs_open.c`, `tsk/img/img_writer.h`

## Error Handling

Error handling in the Core C/C++ Components is implemented using a thread-local error structure that stores both an error code and a detailed error message:

```c
// Error codes are defined as an enumeration
typedef enum {
    TSK_ERR_OK = 0,
    TSK_ERR_FS_GENFS,
    TSK_ERR_FS_CORRUPT,
    TSK_ERR_FS_UNSUPTYPE,
    // ... many more error codes ...
    TSK_ERR_MAX
} TSK_ERROR_ENUM;

// Functions to manage errors
void tsk_error_reset();
void tsk_error_set_errno(uint32_t t_errno);
void tsk_error_set_errstr(const char *format, ...);
uint32_t tsk_error_get_errno();
const char *tsk_error_get_errstr();
```

Most TSK functions return either `NULL` or an error code to indicate failure, and additional error details can be retrieved using the error access functions.

Sources: `tsk/base/mymalloc.c`

## Memory Management

The Core C/C++ Components include custom memory management functions that integrate with the error handling system:

```c
void *tsk_malloc(size_t len);
void *tsk_realloc(void *ptr, size_t len);
```

These functions set appropriate error codes and messages when memory allocation fails, making it easier to diagnose out-of-memory conditions.

Sources: `tsk/base/mymalloc.c`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 5 Block Device Subsystem · fetched 2026-11-16 -->

# Block Device Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/curl.c](block/curl.c)
- [block/gluster.c](block/gluster.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/linux-aio.c](block/linux-aio.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/win32-aio.c](block/win32-aio.c)
- [blockjob.c](blockjob.c)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [tests/test-blockjob-txn.c](tests/test-blockjob-txn.c)
- [tests/test-blockjob.c](tests/test-blockjob.c)

</details>



The QEMU/PANDA Block Device Subsystem provides the infrastructure for accessing, managing, and manipulating block storage such as disk images and other storage media. This subsystem enables the emulation of disk devices by handling various storage formats (like qcow2, raw), access protocols (like file, iSCSI, RBD), and supporting operations such as reading, writing, snapshot management, and more complex operations like backup and mirroring.

For information on specific block device formats, see [Block Device Formats](#5.1).

## Architecture Overview

The block subsystem is organized in a layered architecture:

```mermaid
graph TD
    subgraph "User Interface"
        DeviceModel["Device Model"]
    end
    
    subgraph "Management Interface"
        BlockBackend["BlockBackend (blk_*)"]
    end
    
    subgraph "Storage Abstraction"
        BlockDriverState["BlockDriverState (bdrv_*)"]
    end
    
    subgraph "Drivers"
        FormatDriver["Format Driver (qcow2, raw, etc.)"]
        ProtocolDriver["Protocol Driver (file, iscsi, etc.)"]
    end
    
    subgraph "Physical Storage"
        Storage["Storage (files, network, etc.)"]
    end
    
    DeviceModel --> BlockBackend
    BlockBackend --> BlockDriverState
    BlockDriverState --> FormatDriver
    FormatDriver --> ProtocolDriver
    ProtocolDriver --> Storage
```

Sources: [block/block_int.h:511-881](), [sysemu/block-backend.h:31-93](), [block/block-backend.c:31-71]()

The key components are:

1. **BlockBackend (BLK)**: High-level interface used by device models and block jobs
2. **BlockDriverState (BDS)**: Core structure representing a block device node
3. **BlockDriver**: Implementation of specific formats and protocols
4. **Block Jobs**: Long-running operations like backup, streaming, mirroring

## Block Device Node Hierarchy

Block devices form a tree-like structure with parent-child relationships:

```mermaid
graph TD
    VM["Virtual Machine"] --> |"reads/writes"| QCow2["qcow2 Image (format)"]
    QCow2 --> |"reads/writes"| File["File (protocol)"]
    QCow2 --> |"reads"| BackingQCow2["Backing qcow2 (format)"]
    BackingQCow2 --> |"reads/writes"| BackingFile["Backing File (protocol)"]
```

Sources: [block/block_int.h:511-881](), [block/block.c:70-88]()

This example demonstrates:
- A VM using a qcow2 image
- The qcow2 image stored in a file
- The qcow2 image having a backing file (another qcow2 image)
- The backing image stored in another file

## Core Data Structures

### BlockDriverState

The `BlockDriverState` (BDS) is the central structure representing a node in the block device tree:

```mermaid
graph TD
    BDS["BlockDriverState (bs)"] --> Driver["BlockDriver (drv)"]
    BDS --> FileChild["file (BdrvChild)"]
    BDS --> BackingChild["backing (BdrvChild)"]
    BDS --> Children["children (list)"]
    BDS --> Parents["parents (list)"]
    BDS --> Options["options (QDict)"]
    BDS --> OpenFlags["open_flags"]
    BDS --> TotalSectors["total_sectors"]
```

Sources: [block/block_int.h:511-881](), [block/block.c:61-245]()

Important fields include:
- `drv`: Pointer to the block driver implementation
- `file`/`backing`: Child nodes in the hierarchy
- `children`/`parents`: Lists of child/parent relationships
- `options`: Configuration options for the node
- `open_flags`: Flags indicating how the node was opened
- `total_sectors`: Size of the device in sectors

### BlockBackend

The `BlockBackend` provides a higher-level interface used by device models:

```mermaid
graph TD
    BB["BlockBackend (blk)"] --> Root["root (BdrvChild)"]
    BB --> DevModel["dev (Device Model)"]
    BB --> DevOps["dev_ops (BlockDevOps)"]
    BB --> Stats["stats (BlockAcctStats)"]
    BB --> ErrorPolicy["on_read/write_error"]
    BB --> Perm["perm/shared_perm"]
```

Sources: [sysemu/block-backend.h:31-93](), [block/block-backend.c:31-71]()

Key aspects:
- `root`: Connection to the top BlockDriverState
- `dev`: The device model using this backend
- `dev_ops`: Callbacks for the device model
- `stats`: I/O statistics
- `on_read_error`/`on_write_error`: Error handling policies
- `perm`/`shared_perm`: Permissions and shareable permissions

### BdrvChild

The `BdrvChild` structure represents parent-child relationships between BDSes:

```mermaid
graph TD
    BdrvChild["BdrvChild"] --> BS["bs (BlockDriverState)"]
    BdrvChild --> Name["name"]
    BdrvChild --> Role["role (BdrvChildRole)"]
    BdrvChild --> Perm["perm (permissions)"]
    BdrvChild --> SharedPerm["shared_perm"]
```

Sources: [block/block_int.h:484-503](), [block/block.c:710-830]()

This structure handles:
- Reference to the child BDS
- Name and role of the relationship
- Permissions requested from the child
- Permissions that can be shared with others

## Block Drivers

Block drivers implement the actual I/O operations and are divided into two main categories:

```mermaid
graph TD
    BlockDriver["BlockDriver"] --> FormatOps["Format Operations"]
    BlockDriver --> ProtocolOps["Protocol Operations"]
    
    FormatOps --> BDRVOpen["bdrv_open"]
    FormatOps --> BDRVClose["bdrv_close"]
    FormatOps --> BDRVReadWrite["bdrv_co_readv/writev"]
    
    ProtocolOps --> BDRVFileOpen["bdrv_file_open"]
    ProtocolOps --> BDRVPRead["bdrv_co_preadv"]
    ProtocolOps --> BDRVPWrite["bdrv_co_pwritev"]
```

Sources: [block/block_int.h:85-376](), [block/block.c:222-279]()

The `BlockDriver` structure contains function pointers for operations like:
- Opening and closing devices
- Reading and writing data
- Getting device information
- Handling snapshots
- Format-specific operations

### Protocol Drivers

Protocol drivers handle access to different storage backends:

| Protocol | Description | Source |
|----------|-------------|--------|
| **file** | Local file access | [block/block.c:510-556]() |
| **iscsi** | iSCSI target access | [block/iscsi.c:52-91]() |
| **rbd** | Ceph/RADOS Block Device | [block/rbd.c:93-99]() |
| **nfs** | Network File System | [block/nfs.c:93-104]() |
| **gluster** | GlusterFS | [block/gluster.c:51-57]() |
| **ssh** | Secure Shell | [block/ssh.c:29-60]() |
| **curl** | HTTP/HTTPS/FTP | [block/curl.c:95-143]() |

### Format Drivers

Format drivers handle different disk image formats:

| Format | Description |
|--------|-------------|
| **raw** | Raw disk image |
| **qcow2** | QEMU Copy-On-Write version 2 |
| **vmdk** | VMware disk image |
| **vdi** | VirtualBox disk image |

Sources: [block/block_int.h:85-376](), [block/block.c:222-279]()

## I/O Operations

The flow of an I/O operation through the layers:

```mermaid
sequenceDiagram
    participant Device as "Device Model"
    participant Backend as "BlockBackend"
    participant BDS as "BlockDriverState"
    participant Format as "Format Driver"
    participant Protocol as "Protocol Driver"
    
    Device->>Backend: blk_pread/blk_pwrite
    Backend->>BDS: bdrv_pread/bdrv_pwrite
    Note over BDS: Request tracking
    BDS->>Format: Format Driver read/write
    Format->>Protocol: Protocol Driver read/write
    Protocol-->>Format: Result
    Format-->>BDS: Result
    BDS-->>Backend: Result
    Backend-->>Device: Result
```

Sources: [block/io.c:385-565](), [block/block-backend.c:680-858]()

The I/O path includes:
1. Request from device model to BlockBackend
2. BlockBackend to BlockDriverState
3. Request tracking and handling in BDS
4. Format driver processing
5. Protocol driver accessing storage
6. Results propagating back up the chain

### Coroutine I/O Functions

The primary I/O functions are implemented using coroutines for asynchronous operation:

| Function | Description |
|----------|-------------|
| `bdrv_co_preadv` | Read data from a position |
| `bdrv_co_pwritev` | Write data to a position |
| `bdrv_co_pwrite_zeroes` | Efficiently write zeros |
| `bdrv_co_pdiscard` | Discard/trim regions |

Sources: [block/io.c:280-423]()

## Block Jobs

Block jobs are long-running operations on block devices:

```mermaid
graph TD
    subgraph "Block Job Base"
        BlockJob["BlockJob"]
    end
    
    subgraph "Block Job Types"
        Backup["Backup"]
        Stream["Stream"]
        Commit["Commit"]
        Mirror["Mirror"]
    end
    
    BlockJob --> Backup
    BlockJob --> Stream
    BlockJob --> Commit
    BlockJob --> Mirror
    
    Backup --> |"copies data"| Target["Target Device"]
    Stream --> |"flattens image chain"| TopImage["Top Image"]
    Commit --> |"pushes changes to backing"| BackingFile["Backing File"]
    Mirror --> |"syncs to"| MirrorTarget["Mirror Target"]
```

Sources: [blockjob.c:44-54](), [block/backup.c:32-77](), [block/stream.c:34-41](), [block/commit.c:36-47](), [block/mirror.c:38-77]()

Each job type serves a specific purpose:
1. **Backup**: Copy data from source to target device
2. **Stream**: Pull data from backing files into the top image
3. **Commit**: Push data from top image into a backing file
4. **Mirror**: Create a synchronized copy of a device

Jobs run asynchronously using coroutines and can be monitored, paused, and cancelled through a common API.

## Special Block Operations

### Read/Write with Copy-on-Read

Copy-on-read is a feature that copies data from backing files to the active layer when reading:

```c
bs->copy_on_read++;  // Enable copy-on-read
bs->copy_on_read--;  // Disable copy-on-read
```

Sources: [block/io.c:130-139]()

### Discard/TRIM

Discard operations inform the storage that blocks are no longer in use:

```c
bdrv_co_pdiscard(bs, offset, count);
```

Sources: [block/io.c:416-418](), [block/block-backend.c:937-966]()

### Zero Write

Zero write operations efficiently write zeros to a range of blocks:

```c
bdrv_co_pwrite_zeroes(bs, offset, count, flags);
```

Sources: [block/io.c:413-415](), [block/block-backend.c:909-934]()

## Error Handling

The block subsystem provides sophisticated error handling through error policies:

| Policy | Description |
|--------|-------------|
| **stop** | Stop the VM on error |
| **report** | Report the error to the guest |
| **ignore** | Ignore the error |
| **enospc** | Special handling for no space errors |

Sources: [block/block-backend.c:1116-1158](), [block/iscsi.c:210-252]()

Error policies can be set per-device:

```c
blk->on_read_error = BLOCKDEV_ON_ERROR_STOP;
blk->on_write_error = BLOCKDEV_ON_ERROR_ENOSPC;
```

## Block Device Creation and Management

Block devices can be created and managed through various interfaces:

### Opening a Device

```c
BlockBackend *blk = blk_new_open(filename, reference, options, flags, errp);
BlockDriverState *bs = bdrv_open(filename, reference, options, flags, errp);
```

Sources: [block/block.c:256-395](), [block/block-backend.c:156-226]()

### Creating a New Image

```c
int bdrv_create(BlockDriver *drv, const char* filename, QemuOpts *opts, Error **errp);
int bdrv_create_file(const char *filename, QemuOpts *opts, Error **errp);
```

Sources: [block/block.c:331-395]()

### Permission Management

Block nodes have a permission system that controls access:

```mermaid
graph TD
    Perm["Permissions (BLK_PERM_*)"] --> Read["CONSISTENT_READ"]
    Perm --> Write["WRITE"]
    Perm --> Resize["RESIZE"]
    Perm --> GraphMod["GRAPH_MOD"]
```

Sources: [block/block.h:192-225]()

## Asynchronous I/O

The block subsystem supports asynchronous I/O through:

### Coroutines

Coroutines provide cooperative multitasking for asynchronous operations:

```c
coroutine_fn bdrv_co_preadv(BdrvChild *child, int64_t offset, int64_t bytes, QEMUIOVector *qiov, BdrvRequestFlags flags);
```

Sources: [block/io.c:137-219]()

### AioContext

AioContext provides an event loop for asynchronous operations:

```c
AioContext *bdrv_get_aio_context(BlockDriverState *bs);
void bdrv_set_aio_context(BlockDriverState *bs, AioContext *new_context);
```

Sources: [block/io.c:562-578]()

### BlockAIOCB

Callbacks for I/O completion:

```c
BlockAIOCB *bdrv_aio_readv(BdrvChild *child, int64_t sector_num, QEMUIOVector *iov, int nb_sectors, BlockCompletionFunc *cb, void *opaque);
```

Sources: [block/linux-aio.c:31-47](), [block/win32-aio.c:16-47]()

## Conclusion

The Block Device Subsystem is a central component of QEMU/PANDA, providing a flexible and powerful framework for handling storage. It supports various formats and protocols, offers sophisticated error handling, and enables complex operations through block jobs. Understanding this subsystem is crucial for working with storage in QEMU/PANDA.

Sources: [block/block_int.h](), [block/block.h](), [block/block.c](), [block/io.c](), [sysemu/block-backend.h](), [block/block-backend.c]()

---


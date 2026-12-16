<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 5 Block Device Subsystem · fetched 2026-11-19 -->

# Block Device Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/coroutines.h](block/coroutines.h)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/qapi.c](block/qapi.c)
- [block/raw-format.c](block/raw-format.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/qemu/job.h](include/qemu/job.h)
- [job.c](job.c)
- [qapi/block-core.json](qapi/block-core.json)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)

</details>



## Purpose and Scope

The Block Device Subsystem provides QEMU's virtual storage infrastructure, implementing a graph-based architecture for virtual disk images and protocols. This subsystem handles all aspects of virtual block device I/O, including format drivers (`qcow2`, `raw`, etc.), protocol drivers (`file`, `NBD`, `iSCSI`), background operations (backup, mirror, stream), and state management for live migration.

For detailed information on specific components, see the following child pages:
- [Block Layer Architecture](#5.1) — Detail the `BlockDriverState` graph, `BlockBackend` abstraction, I/O operations, permission system, filter drivers, and draining mechanisms.
- [QCOW2 and Other Disk Image Formats](#5.2) — Explain the QCOW2 format including snapshots, compression, encryption, dirty bitmaps, plus VMDK, VPC, VHDX, QED, parallels and raw formats.
- [Network Block Device (NBD)](#5.3) — Describe block jobs (mirror, backup, commit, stream), the NBD protocol client/server, block exports, qemu-img and the storage daemon.
- [Block Device Testing](#5.4) — Cover the block I/O testing infrastructure including qemu-iotests and test patterns for different image formats.

---

## Architecture Overview

The block layer is structured around a graph-based design that integrates multiple abstraction layers to provide flexible and efficient virtual storage management.

At the highest level, guest virtual devices interact with `BlockBackend`, which serves as a stable interface between the emulated hardware and the underlying storage graph. The `BlockDriverState` (`BDS`) graph models the intricate layering of virtual storage using nodes representing disk images, protocols, and filters. Block drivers implement the actual storage formats and protocols.

```mermaid
graph TB
    subgraph "Guest Device Layer (hw/block/)"
        VirtIOBlk["virtio-blk device"]
        AHCI["AHCI controller"]
        NVMe["NVMe controller"]
    end
    
    subgraph "BlockBackend Layer (block/block-backend.c)"
        BB1["BlockBackend (blk)"]
        BB2["BlockBackend"]
        BBPerms["Permission tracking blk->perm, blk->shared_perm"]
        BBStats["I/O statistics BlockAcctStats"]
    end
    
    subgraph "BlockDriverState Graph (block.c)"
        BDS1["BlockDriverState (bs)"]
        BDS2["BlockDriverState throttle filter"]
        BDS3["BlockDriverState qcow2 format"]
        BDS4["BlockDriverState file protocol"]
        BDSChild["BdrvChild graph edges"]
    end
    
    subgraph "BlockDriver Implementations (block/)"
        DrvQcow2["block_driver_qcow2 format driver"]
        DrvFile["bdrv_file protocol driver"]
        DrvThrottle["bdrv_throttle filter driver"]
    end
    
    VirtIOBlk --> BB1
    AHCI --> BB2
    
    BB1 --> BBPerms
    BB1 --> BBStats
    BB1 --> BDS1
    
    BDS1 --> BDSChild
    BDSChild --> BDS2
    BDS2 --> BDS3
    BDS3 --> BDS4
    
    BDS2 -.implements.-> DrvThrottle
    BDS3 -.implements.-> DrvQcow2
    BDS4 -.implements.-> DrvFile
```

Sources: [block.c:71-81](), [block/block-backend.c:43-96](), [block/block-backend.c:113-120]()

---

## BlockBackend: The Stable Device Interface

`BlockBackend` is the abstraction that guest devices interact with. It represents the root node in the storage graph, providing a stable handle to underlying virtual storage regardless of changes in the graph topology (such as adding overlays or filters). This encapsulation enables live migration and dynamic configuration without interrupting guest access.

### BlockBackend Structure and Lifecycle

```mermaid
graph LR
    subgraph "BlockBackend Initialization"
        blk_new["blk_new()"]
        blk_insert_bs["blk_insert_bs()"]
        blk_set_perm["blk_set_perm()"]
    end
    
    subgraph "Code Entity: struct BlockBackend"
        BB["BlockBackend"]
        root["BdrvChild root (Graph Entry)"]
        dev["DeviceState dev (Guest Device Link)"]
        perm["uint64_t perm"]
        shared_perm["uint64_t shared_perm"]
        stats["BlockAcctStats stats"]
        ctx["AioContext ctx"]
    end
    
    blk_new --> BB
    blk_insert_bs --> root
    blk_set_perm --> perm
```

Key responsibilities include:
- Linking to the guest device model through `blk->dev` [block/block-backend.c:53]().
- Maintaining permissions with `perm` and `shared_perm` for access control [block/block-backend.c:70-71]().
- Tracking I/O statistics using `BlockAcctStats` [block/block-backend.c:64]().

`BlockBackend` entries are reference counted and managed in global lists, protected by locks to ensure thread safety.

Sources: [block/block-backend.c:43-96](), [block/block-backend.c:113-120]()

---

## BlockDriverState Graph

The `BlockDriverState` (`BDS`) graph models the virtual storage stack as a directed acyclic graph (`DAG`) of nodes representing formats, protocols, and filters. Edges, represented by `BdrvChild` structures, link parent nodes to their children, forming the layered storage topology.

### Graph Topology and Node Relationships

```mermaid
graph TB
    subgraph "BDS Graph Topology"
        BDS_Parent["BlockDriverState Format"]
        Child_Edge["BdrvChild"]
        BDS_Child["BlockDriverState Protocol"]
        
        BDS_Parent -->|"bs->children"| Child_Edge
        Child_Edge -->|"child->bs"| BDS_Child
        BDS_Child -->|"bs->parents"| Child_Edge
    end
    
    subgraph "State Entities"
        drv["BlockDriver drv"]
        opaque["void *opaque"]
        bl["BlockLimits bl"]
    end
```

The system maintains global lists of `BlockDriverState` nodes, such as `graph_bdrv_states` [block.c:72-73](). Operations on this graph include:
- Edge replacement via `bdrv_replace_child_noperm()` for dynamic layering adjustments [block.c:95-96]().
- I/O limit propagation using `bdrv_refresh_limits()` to aggregate alignment and transfer constraints [block/io.c:174-216]().
- Thread safety via `GRAPH_RDLOCK` and `GRAPH_WRLOCK` for concurrent access control [block.c:95-111]().

Each BDS node holds driver pointers, private opaque state, and a `BlockLimits` structure that aggregates I/O capabilities.

Sources: [block.c:71-111](), [block/io.c:174-216]()

---

## Block Drivers: Format and Protocol Implementations

Block drivers implement concrete protocols or image formats, providing the logic to read, write, and manage storage data.

- **Format drivers** interpret the on-disk image layout (e.g., `qcow2`), implementing features like snapshots, compression, and encryption.
- **Protocol drivers** provide transport mechanisms to storage backends (e.g., `file`, `NBD`, `iscsi`).

Examples:
- `QCOW2` with advanced features including snapshots, encryption, dirty bitmaps, and compression (covered in detail in the QCOW2 child page).
- **POSIX file driver**, handling raw file access via standard system calls [block/file-posix.c:152-193]().

Block drivers are registered globally and represented as `BlockDriver` structures in the `bdrv_drivers` list [block.c:80-81]().

Sources: [block.c:80-81](), [block/file-posix.c:152-193]()

---

## Block Jobs and Background Operations

Block jobs provide asynchronous, long-running storage operations that run concurrently with guest I/O. They include mirroring, backup, commit, and streaming tasks.

- **Mirror jobs** keep duplicate copies of data synchronized, useful for redundancy [block/mirror.c:41-98]().
- **Backup jobs** create full copies of disk images with consistency guarantees [block/backup.c:32-52]().
- **Commit jobs** merge data layers to optimize storage [blockjob.c:39-45]().
- **Stream jobs** support extracting changed data to external storage [blockjob.c:39-45]().

Jobs integrate closely with the block graph and use blocking and draining operations to maintain consistency without disrupting guest access.

Sources: [block/mirror.c:41-98](), [block/backup.c:32-52](), [blockjob.c:39-45]()

---

## I/O Path and Draining Mechanism

I/O requests traverse the block graph using coroutines for efficient asynchronous operation. Key I/O functions include `bdrv_co_pwrite_zeroes` and related coroutine-based operations [block/io.c:50-51]().

### Draining

Before modifying the storage graph or performing sensitive changes, the subsystem "drains" in-flight I/O to ensure a quiescent state:
- `bdrv_parent_drained_begin_single()` starts the draining of parents [block/io.c:71-81]().
- `bdrv_parent_drained_poll()` checks whether all outstanding requests are completed [block/io.c:98-106]().

This mechanism prevents races and ensures graph consistency, particularly during live migration or overlay replacement.

Sources: [block/io.c:50-138]()

---

## Configuration and Management Interfaces

QEMU offers runtime configuration and monitoring of block devices and jobs via QEMU Monitor Protocol (`QMP`).

- `blockdev-add` allows adding and configuring block device nodes dynamically using QAPI commands defined in `qapi/block-core.json` [qapi/block-core.json:1-260]() and implemented in `blockdev.c` [blockdev.c:1-216]().
- Legacy command-line options like `drive_add()` remain supported for drive configuration [blockdev.c:199-216]().
- The subsystem tracks block statistics (`monitor_bdrv_states`) and supports dynamic permissions and device removal with safety [blockdev.c:68-87]().

Detailed image-specific metadata for different formats (`qcow2`, `vmdk`, etc.) is defined in the QAPI schema to provide rich introspection.

Sources: [qapi/block-core.json:1-260](), [blockdev.c:68-87](), [blockdev.c:199-216]()

---

This overview introduces the core structure and functionality of the Block Device Subsystem, emphasizing its graph architecture, abstraction layers, and integration points. For comprehensive technical details, refer to the dedicated child pages covering architecture internals, image formats, network block devices, and testing infrastructure.

---


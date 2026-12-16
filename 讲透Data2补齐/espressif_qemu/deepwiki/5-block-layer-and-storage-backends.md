<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 5 Block Layer and Storage Backends · fetched 2026-11-24 -->

# Block Layer and Storage Backends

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
- [block/mirror.c](block/mirror.c)
- [block/qapi.c](block/qapi.c)
- [block/raw-format.c](block/raw-format.c)
- [block/stream.c](block/stream.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [hmp-commands.hx](hmp-commands.hx)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/qemu/job.h](include/qemu/job.h)
- [include/sysemu/block-backend-io.h](include/sysemu/block-backend-io.h)
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [job.c](job.c)
- [qapi/block-core.json](qapi/block-core.json)
- [qapi/rocker.json](qapi/rocker.json)
- [qapi/trace.json](qapi/trace.json)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)

</details>



The QEMU block layer is a sophisticated subsystem responsible for managing disk images, providing hardware emulation with backend storage, and performing complex graph-based data manipulations. It abstracts the differences between physical storage (files, block devices) and logical formats (qcow2, vmdk).

## High-Level Architecture

The block layer is organized into three primary layers:
1.  **BlockBackend (BB):** The interface used by device emulators (e.g., a VirtIO-blk controller or ESP32 SPI Flash). It provides a stable handle even if the underlying storage nodes are swapped [block/block-backend.c:43-95]().
2.  **BlockDriverState (BDS):** The core "nodes" of the block graph. Each BDS represents a layer of storage, such as a protocol (file-posix) or a format (qcow2) [block.c:72-81]().
3.  **Block Drivers:** Modular implementations for specific protocols and formats [block.c:80-81]().

### Code Entity Map: Block Layer Overview

The following diagram illustrates how guest-facing devices connect to host-side storage through the block layer entities.

```mermaid
graph TD
    subgraph "Guest Space (Device Models)"
        Dev["Device (e.g., TYPE_VIRTIO_BLK)"]
    end

    subgraph "Block Layer (Code Entities)"
        BB["BlockBackend (blk)"]
        BDS_Format["BDS (Format: qcow2)"]
        BDS_Proto["BDS (Protocol: file)"]
    end

    subgraph "Host Space"
        File["/path/to/image.qcow2"]
    end

    Dev -->|Uses| BB
    BB -->|root| BDS_Format
    BDS_Format -->|backing| BDS_Backing["BDS (Backing File)"]
    BDS_Format -->|file| BDS_Proto
    BDS_Proto -->|Accesses| File

    style BB stroke-width:2px
    style BDS_Format stroke-width:2px
    style BDS_Proto stroke-width:2px
```
**Sources:** [block/block-backend.c:43-50](), [block.c:72-81](), [include/sysemu/block-backend.h:18-25]()

---

## Block Graph, I/O Pipeline, and Jobs

The block layer represents storage as a Directed Acyclic Graph (DAG) of `BlockDriverState` nodes. This flexibility allows for dynamic operations like inserting filters (e.g., for throttling or backup) without interrupting the guest.

*   **I/O Pipeline:** Requests are typically handled in `Coroutines` to allow non-blocking asynchronous I/O while maintaining a synchronous-looking code flow [block/io.c:45-50]().
*   **Drain & Quiesce:** Mechanisms to temporarily stop I/O to a specific node or subtree, essential for graph modifications [block/io.c:52-134]().
*   **Block Jobs:** Long-running background operations like `mirror`, `backup`, `commit`, and `stream` [blockjob.c:39-45]().

For details, see [Block Graph, I/O Pipeline, and Jobs](#5.1).

**Sources:** [block.c:95-100](), [block/io.c:1-50](), [blockjob.c:1-45]()

---

## Disk Image Formats

QEMU supports a wide variety of disk image formats through specialized drivers. These drivers translate guest block offsets into specific locations within a host file.

| Format | Driver Implementation | Key Features |
| :--- | :--- | :--- |
| **qcow2** | `block/qcow2.c` | Snapshots, compression, encryption, sparse allocation [qapi/block-core.json:66-109]() |
| **raw** | `block/raw-format.c` | Zero-overhead, direct mapping to host files [block/file-posix.c:1-20]() |
| **vmdk** | `block/vmdk.c` | VMware compatibility, multi-extent support [qapi/block-core.json:112-130]() |

The `qemu-img` tool serves as the primary interface for creating and converting these formats.

For details, see [Disk Image Formats (qcow2, vmdk, raw)](#5.2).

**Sources:** [qapi/block-core.json:66-268](), [block/file-posix.c:1-30]()

---

## Network Block Device (NBD) and Remote Storage

Beyond local files, the block layer can access storage over the network or via specialized protocols.

*   **NBD:** Allows exporting QEMU block devices over the network or connecting to remote NBD servers [block/nbd.c]().
*   **Protocol Drivers:** Drivers like `iscsi`, `rbd` (Ceph), and `gluster` allow QEMU to boot directly from Storage Area Networks (SAN) or distributed filesystems [qapi/block-core.json:159-168]().
*   **qemu-storage-daemon:** A standalone tool that provides the block layer functionality without full VM emulation, often used to export storage via NBD or vhost-user-blk.

For details, see [Network Block Device (NBD) and Remote Storage](#5.3).

**Sources:** [block.c:32-33](), [qapi/block-core.json:159-170]()

---

## Block Job Lifecycle and Management

Block jobs are managed via the `Job` abstraction. They transition through states such as `running`, `ready` (for mirroring), and `concluded`.

```mermaid
stateDiagram-v2
    [*] --> Created: block_job_create
    Created --> Running: job_start
    Running --> Paused: job_pause
    Paused --> Running: job_resume
    Running --> Ready: Mirror Sync Complete
    Ready --> Standby: job_pause
    Standby --> Ready: job_resume
    Ready --> Completed: job_complete / job_finalize
    Running --> Aborting: error / job_cancel
    Aborting --> Concluded
    Completed --> Concluded
    Concluded --> [*]: job_dismiss
```
**Sources:** [blockjob.c:47-85](), [include/qemu/job.h](), [block/mirror.c:41-97]()

### Core Block Job Types
*   **Mirror:** Synchronizes a source disk to a target, often used for live storage migration [block/mirror.c]().
*   **Backup:** Creates a point-in-time copy of a disk, often using `copy-before-write` filters [block/backup.c:32-52]().
*   **Stream/Commit:** Used to merge snapshots or flatten backing chains [block/stream.c](), [block/commit.c]().

**Sources:** [blockjob.c:39-45](), [block/backup.c:1-52](), [block/mirror.c:1-97]()

---


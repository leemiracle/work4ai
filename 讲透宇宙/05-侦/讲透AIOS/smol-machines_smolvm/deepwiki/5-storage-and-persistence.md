<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 5 Storage and Persistence · fetched 2026-11-16 -->

# Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/admission.rs](src/api/admission.rs)
- [src/api/errors.rs](src/api/errors.rs)
- [src/api/handlers/files.rs](src/api/handlers/files.rs)
- [src/api/handlers/pools.rs](src/api/handlers/pools.rs)
- [src/api/pool_controller.rs](src/api/pool_controller.rs)
- [src/db.rs](src/db.rs)
- [src/disk_utils.rs](src/disk_utils.rs)
- [src/pool.rs](src/pool.rs)

</details>



The storage subsystem in `smolvm` provides a multi-layered approach to persistence, spanning from host-side ACID-compliant databases to sparse disk images and remote S3 volumes. It is designed to support fast VM cold starts (sub-200ms) while ensuring that container state, OCI layers, and VM metadata are preserved across reboots and CLI invocations.

### Storage Architecture Overview

The system divides storage into three primary domains:
1.  **Metadata Persistence**: Managed by `SmolvmDb`, a SQLite-backed store for VM lifecycle states, configurations, and pool records, configured in WAL mode for concurrent access [src/db.rs:1-11]().
2.  **Block Storage**: Managed via `StorageDisk` and `OverlayDisk`, utilizing sparse ext4 images and platform-specific cloning (APFS `clonefile` on macOS or sparse copy on Linux) for efficiency [src/disk_utils.rs:46-96]().
3.  **Remote Volumes**: Managed via the `smolvm-s3fs` crate, allowing S3-compatible object stores to be mounted into guest microVMs via FUSE.

#### Code Entity Map: Storage Subsystem

The following diagram maps high-level storage concepts to their implementing structures and file locations.

```mermaid
graph TD
    subgraph "Host Persistence Layer"
        DB["SmolvmDb (SQLite/WAL)"] -- "tracks" --> VM_REC["VmRecord"]
        SD["StorageDisk (ext4)"] -- "stores" --> OCI_L["OCI Layers"]
        OD["OverlayDisk (ext4)"] -- "stores" --> PERSIST["Persistent Changes"]
    end

    subgraph "Code Entities"
        DB_STRUCT["SmolvmDb [src/db.rs]"]
        DISK_UTILS["disk_utils.rs [src/disk_utils.rs]"]
        POOL_STRUCT["ConnPool [src/db.rs]"]
    end

    DB_STRUCT --> DB
    POOL_STRUCT -- "manages" --> DB_STRUCT
    DISK_UTILS -- "creates" --> SD
    DISK_UTILS -- "creates" --> OD
```
Sources: [src/db.rs:1-11](), [src/disk_utils.rs:46-96]()

---

### Database Layer (SmolvmDb)

`SmolvmDb` is the central repository for VM metadata. It uses SQLite in WAL mode with a small connection pool (`ConnPool`) to provide ACID-compliant storage with high concurrency [src/db.rs:1-11](), [src/db.rs:90-103]().

*   **Schema**: The database persists `VmRecord` objects which include configuration, resource specs, and lifecycle states [src/db.rs:12](). It also manages `ForkPoolRecord` and `ForkLeaseRecord` tables for GPU-accelerated fork pools [src/db.rs:14-17]().
*   **Concurrency**: Uses a `BUSY_TIMEOUT` of 15 seconds to survive burst contention from concurrent CLI processes and an 8-connection pool (`POOL_MAX_CONNS`) for reads [src/db.rs:28-31](), [src/db.rs:80]().
*   **Connection Pooling**: Uses `ConnPool` and `PooledConn` to amortize connection open costs and enable concurrent reader connections while serializing writers via SQLite WAL mode [src/db.rs:6-10](), [src/db.rs:90-171]().

For details on schema transitions, connection pooling, and error handling, see [Database Layer (SmolvmDb)](#5.1).

#### Code Entity Map: Database Connection Pooling

```mermaid
graph TD
    subgraph "Connection Management"
        CP["ConnPool [src/db.rs]"] -- "holds" --> MAX_CONNS["POOL_MAX_CONNS (8)"]
        PC["PooledConn [src/db.rs]"] -- "returns on drop" --> CP
    end

    subgraph "Database Operations"
        SQLITE["SQLite (WAL mode)"] -- "busy_timeout" --> BT["BUSY_TIMEOUT (15s)"]
    end

    CP -- "checkouts" --> SQLITE
```
Sources: [src/db.rs:28-32](), [src/db.rs:80-171]()

---

### Disk Management and OCI Storage

`smolvm` utilizes sparse raw disk images formatted with ext4 to provide high-performance block storage for the microVMs.

*   **Sparse Images**: Disks are created as sparse files using `create_sparse_disk` and `write_last_byte` to minimize host disk usage while allowing for large virtual capacities [src/disk_utils.rs:46-69]().
*   **Template Cloning**: To accelerate VM creation, `smolvm` clones pre-formatted templates (`copy_disk_from_template`). On macOS, it uses `clonefile()` for instant APFS copy-on-write cloning; on Linux, it uses sparse-aware copying [src/disk_utils.rs:71-96]().
*   **Disk Sizing & Shrinking**: Inspects ext4 superblocks via `ext4_filesystem_bytes` and supports resizing or shrinking images via `shrink_ext4_image` using `resize2fs` tools [src/disk_utils.rs:112-176]().

For details on disk expansion, `resize2fs`, OCI layer extraction, and the guest-side `/storage` hierarchy, see [Disk Management and OCI Storage](#5.2).

Sources: [src/disk_utils.rs:1-176]()

---

### Remote Volumes and S3 FUSE (smolvm-s3fs)

The `smolvm-s3fs` crate provides integration with S3-compatible object stores, allowing remote volumes to be declared in a `Smolfile` and mounted transparently inside the guest microVM.

*   **FUSE Filesystem**: Implements core FUSE operations over object storage (`fs.rs`, `fuse.rs`, `s3.rs`, `sigv4.rs`).
*   **Declarative Volumes**: Users can specify remote object storage buckets as volumes in their container specifications or configuration files.

For details on configuration syntax, authentication, and the volumes API surface, see [Remote Volumes and S3 FUSE (smolvm-s3fs)](#5.3).

Sources: [src/lib.rs:95-103]()

---

### Storage Summary Constants and Paths

The canonical locations for persistent storage and metadata are structured around platform-specific application support and cache directories.

| File / Component | Description | Default Size / Config |
| :--- | :--- | :--- |
| `storage.raw` | Sparse ext4 image for OCI layers and manifests. | 20 GiB (`DEFAULT_STORAGE_SIZE_GIB`) |
| `overlay.raw` | Sparse ext4 image for persistent rootfs changes. | 10 GiB (`DEFAULT_OVERLAY_SIZE_GIB`) |
| `SmolvmDb` | SQLite ACID metadata store (WAL mode). | 15s busy timeout [src/db.rs:28-31] |

Sources: [src/db.rs:28-31](), [src/disk_utils.rs:46-69]()

---


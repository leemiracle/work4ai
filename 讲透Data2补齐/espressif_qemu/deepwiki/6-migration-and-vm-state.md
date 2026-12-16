<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 6 Migration and VM State · fetched 2026-11-24 -->

# Migration and VM State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [include/migration/client-options.h](include/migration/client-options.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/sysemu/arch_init.h](include/sysemu/arch_init.h)
- [include/sysemu/sysemu.h](include/sysemu/sysemu.h)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/migration-hmp-cmds.c](migration/migration-hmp-cmds.c)
- [migration/migration-stats.c](migration/migration-stats.c)
- [migration/migration-stats.h](migration/migration-stats.h)
- [migration/migration.c](migration/migration.c)
- [migration/migration.h](migration/migration.h)
- [migration/options.c](migration/options.c)
- [migration/options.h](migration/options.h)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/postcopy-ram.h](migration/postcopy-ram.h)
- [migration/qemu-file.c](migration/qemu-file.c)
- [migration/qemu-file.h](migration/qemu-file.h)
- [migration/ram.c](migration/ram.c)
- [migration/ram.h](migration/ram.h)
- [migration/rdma.c](migration/rdma.c)
- [migration/rdma.h](migration/rdma.h)
- [migration/savevm.c](migration/savevm.c)
- [migration/savevm.h](migration/savevm.h)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate.c](migration/vmstate.c)
- [migration/yank_functions.c](migration/yank_functions.c)
- [migration/yank_functions.h](migration/yank_functions.h)
- [qapi/migration.json](qapi/migration.json)
- [qemu-options.hx](qemu-options.hx)
- [system/dirtylimit.c](system/dirtylimit.c)
- [system/globals.c](system/globals.c)
- [system/vl.c](system/vl.c)

</details>



QEMU's migration framework allows the execution state of a virtual machine to be transferred from one instance (the source) to another (the destination), or saved to disk for later restoration. This process involves serializing the VM's RAM, device states, and configuration while maintaining guest execution continuity.

### Migration Lifecycle and State Management

The migration process is managed by the `MigrationState` object, which tracks the lifecycle of a migration operation from initialization to completion or failure. The state machine transitions through several phases defined in the `MigrationStatus` enumeration [qapi/migration.json:169-174]().

Key lifecycle stages include:
*   **Setup**: Initializing transport channels and bitmaps [migration/migration.c:233-240]().
*   **Active**: The iterative phase where RAM is transferred while the guest continues to run.
*   **Pre-switchover**: The point where the source VM is stopped to transfer the remaining non-iterative state [migration/migration.c:216-231]().
*   **Completed/Failed**: Finalization of the migration or cleanup after an error.

#### Migration State Transition
The following diagram maps the logical migration flow to the primary code entities responsible for the transition.

```mermaid
graph TD
    subgraph "Source (MigrationState)"
        A["MIG_STATE_SETUP"] -->|"migrate_fd_connect()"| B["MIG_STATE_ACTIVE"]
        B -->|"migration_thread()"| C["MIG_STATE_PRE_SWITCHOVER"]
        C -->|"migration_completion()"| D["MIG_STATE_COMPLETED"]
        B -->|"migrate_fd_cancel()"| E["MIG_STATE_CANCELLED"]
    end

    subgraph "Destination (MigrationIncomingState)"
        F["process_incoming_migration_co()"] --> G["qemu_loadvm_state()"]
        G --> H["loadvm_post_main()"]
    end

    B -.->|"QEMUFile Stream"| F
```
**Sources:** [migration/migration.c:99-100](), [migration/migration.h:91-177](), [qapi/migration.json:169-174]()

---

### VMState Serialization Framework

The `VMState` framework provides a declarative way to describe a device's state for serialization. Instead of writing manual save/load functions, developers define a `VMStateDescription` (VMSD) structure that lists the fields to be migrated.

*   **VMStateDescription**: Defines the versioning and fields of a device state [include/migration/vmstate.h:183-211]().
*   **VMStateField**: Individual entries within a VMSD, specifying the offset, size, and type of data [include/migration/vmstate.h:33-155]().
*   **Versioning**: Supports `minimum_version_id` to ensure backward compatibility during upgrades [include/migration/vmstate.h:188-190]().

#### Serialization Logic
```mermaid
classDiagram
    class VMStateDescription {
        +const char* name
        +int version_id
        +int minimum_version_id
        +VMStateField* fields
        +VMStateSubsection* subsections
        +int (*pre_save)(void *opaque)
        +int (*post_load)(void *opaque, int version_id)
    }
    class VMStateField {
        +const char* name
        +size_t offset
        +size_t size
        +VMStateInfo* info
        +int version_id
    }
    class VMStateInfo {
        +const char* name
        +int (*get)(QEMUFile *f, ...)
        +int (*put)(QEMUFile *f, ...)
    }
    VMStateDescription "1" *-- "many" VMStateField
    VMStateField "1" o-- "1" VMStateInfo
```
**Sources:** [include/migration/vmstate.h:42-49](), [include/migration/vmstate.h:183-211](), [migration/savevm.c:203-240]()

---

### Transport Channels and Protocols

QEMU abstracts the underlying transport (TCP, Unix Sockets, RDMA, or Files) using the `QIOChannel` and `QEMUFile` abstractions.

*   **QEMUFile**: A buffered stream wrapper that provides helper functions for writing integers, bitmaps, and buffers to the migration channel [migration/qemu-file.c:1-50]().
*   **Transport Support**:
    *   **Socket**: Standard migration over TCP/IP or Unix domains [migration/migration.c:140-145]().
    *   **RDMA**: High-performance migration utilizing Remote Direct Memory Access [migration/rdma.c:102-143]().
    *   **File**: Migration to a fixed offset on disk, often used for snapshots [migration/migration.c:170-172]().

**Sources:** [migration/migration.c:138-151](), [migration/rdma.c:102-143](), [migration/qemu-file.c:35-41]()

---

### Sub-Components and Advanced Features

The migration system is split into specialized sub-modules for performance and reliability:

| Feature | Description | Reference |
| :--- | :--- | :--- |
| **Iterative RAM** | Transfers memory pages in rounds, tracking dirty pages via bitmaps. | [Migration Core: RAM Transfer and Protocols](#6.1) |
| **Postcopy** | Switches execution to the destination before RAM transfer completes, fetching pages on demand. | [Advanced Migration: Postcopy, Multifd, and COLO](#6.2) |
| **Multifd** | Uses multiple parallel channels to saturate network bandwidth. | [Advanced Migration: Postcopy, Multifd, and COLO](#6.2) |
| **XBZRLE** | Compression technique for delta-encoded page transfers. | [migration/ram.c:113-149]() |
| **Dirty Limit** | Limits guest dirtying rate to ensure migration convergence. | [system/dirtylimit.c:1-30]() |

### Child Pages
*   **[Migration Core: RAM Transfer and Protocols](#6.1)**: Deep dive into `RAMState`, `QEMUFile` internals, and iterative migration loops.
*   **[Advanced Migration: Postcopy, Multifd, and COLO](#6.2)**: Detailed mechanics of `userfaultfd` integration, parallel transfer threads, and fault tolerance.

**Sources:** [migration/ram.c:71-112](), [migration/postcopy-ram.c:13-18](), [migration/migration.c:59-66]()

---


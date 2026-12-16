<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 10 Live Migration · fetched 2026-11-19 -->

# Live Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/s390x/s390-skeys-kvm.c](hw/s390x/s390-skeys-kvm.c)
- [hw/s390x/s390-skeys.c](hw/s390x/s390-skeys.c)
- [hw/s390x/s390-stattrib-kvm.c](hw/s390x/s390-stattrib-kvm.c)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [hw/s390x/trace-events](hw/s390x/trace-events)
- [include/hw/s390x/storage-attributes.h](include/hw/s390x/storage-attributes.h)
- [include/hw/s390x/storage-keys.h](include/hw/s390x/storage-keys.h)
- [include/migration/colo.h](include/migration/colo.h)
- [include/migration/cpr.h](include/migration/cpr.h)
- [include/migration/failover.h](include/migration/failover.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/colo-failover.c](migration/colo-failover.c)
- [migration/colo.c](migration/colo.c)
- [migration/cpr-exec.c](migration/cpr-exec.c)
- [migration/cpr-transfer.c](migration/cpr-transfer.c)
- [migration/cpr.c](migration/cpr.c)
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
- [migration/vmstate-types.c](migration/vmstate-types.c)
- [migration/vmstate.c](migration/vmstate.c)
- [qapi/migration.json](qapi/migration.json)
- [scripts/analyze-migration.py](scripts/analyze-migration.py)
- [tests/unit/test-vmstate.c](tests/unit/test-vmstate.c)

</details>



## Purpose and Scope

Live migration enables transferring a running virtual machine (VM) from a source host to a destination host with minimal downtime. This system coordinates the transfer of VM state including memory (RAM), device state, CPU registers, and optionally storage, while striving to maintain service continuity. Migration can occur over various transports such as TCP, RDMA, UNIX sockets, or files, and supports different migration strategies (e.g., precopy, postcopy, COLO) optimized for various performance and reliability goals.

This page provides a high-level overview and architectural framing of QEMU's live migration capabilities. For in-depth technical details on architecture, protocols, compression methods, multi-channel channels, and testing, refer to the child pages:
- [Migration Architecture and Protocols](#10.1)
- [Multifd Channels and Compression](#10.2)
- [Migration Testing](#10.3)

Sources: [migration/migration.c:1-14](), [migration/migration.h:1-30]()  

---

## Architecture Overview

The live migration subsystem is organized around two primary state objects: `MigrationState` on the source side and `MigrationIncomingState` on the destination side [migration/migration.h:93-195](). These coordinate via bidirectional communication channels to transfer VM state and exchange control messages.

```mermaid
graph TB
    subgraph "Source_QEMU [migration/migration.c]"
        MigSrc["MigrationState<br/>(migration/migration.h)"]
        SaveVM["qemu_savevm_state_*()<br/>(migration/savevm.c)"]
        RAMSave["RAM Save Logic<br/>(migration/ram.c)"]
        ToFile["to_dst_file<br/>(QEMUFile)"]
        ReturnPath["Return Path Thread<br/>(mig/src/return)"]

        MigSrc --> SaveVM
        SaveVM --> RAMSave
        SaveVM --> ToFile
        ReturnPath --> MigSrc
    end

    subgraph "Destination_QEMU [migration/savevm.c]"
        MigDst["MigrationIncomingState<br/>(migration/migration.h)"]
        LoadVM["qemu_loadvm_state()<br/>(migration/savevm.c)"]
        RAMLoad["RAM Load Logic<br/>(migration/ram.c)"]
        FromFile["from_src_file<br/>(QEMUFile)"]
        ToSrcFile["to_src_file (Return Path)"]

        FromFile --> LoadVM
        LoadVM --> RAMLoad
        LoadVM --> MigDst
        MigDst --> ToSrcFile
    end

    subgraph "Transport_Layer"
        MainChannel["Main Channel<br/>(Data Flow)"]
        RPChannel["Return Path Channel<br/>(MIG_RP_MSG_*)"]
        MultifdChan["Multifd RAM Channels<br/>(mig/src/send_n)"]
    end

    ToFile --> MainChannel
    MainChannel --> FromFile

    ToSrcFile --> RPChannel
    RPChannel --> ReturnPath

    RAMSave --> MultifdChan
    MultifdChan --> RAMLoad
```

Sources: [migration/migration.h:35-46](), [migration/migration.c:93-95]()  

---

### Core State Structures

| Object                   | Key Fields                                  | Description                                      |
|--------------------------|---------------------------------------------|--------------------------------------------------|
| `MigrationState` (source)           | `state` (MigrationStatus), `to_dst_file` (QEMUFile*), `parameters` (MigrationParameters), `capabilities[]`, `rp_state` (return path state and thread) | Tracks outgoing migration on source side, including state, communication channels, config, and return path |
| `MigrationIncomingState` (destination) | `state` (MigrationStatus), `from_src_file` (QEMUFile*), `to_src_file` (return path), `postcopy_qemufile_dst` (postcopy channel), `userfault_fd` (for postcopy fault handling) | Manages incoming migration on destination side, including data channels and postcopy-specific state |

Sources: [migration/migration.h:93-191](), [migration/migration.c:94-95]()  

---

## Migration Phases

Migration progresses through coordinated states managed via the `MigrationStatus` enumeration [qapi/migration.json:179-184](). The process can broadly be divided into precopy, switchover, and postcopy phases, among others.

```mermaid
stateDiagram-v2
    [*] --> none
    none --> setup: "migrate command initiated"
    setup --> active: "channels established"
    active --> active: "iterative precopy rounds"
    active --> pre_switchover: "pause_before_switchover"
    pre_switchover --> device: "continue command"
    active --> device: "downtime threshold reached"
    device --> postcopy_device: "postcopy enabled"
    postcopy_device --> postcopy_active: "destination VM resumed"
    device --> completed: "all state transferred"
    postcopy_active --> completed: "all pages transferred"
    active --> postcopy_paused: "network failure"
    postcopy_paused --> postcopy_recover: "reconnection"
    postcopy_recover --> postcopy_active: "recovery complete"
    active --> failed: "error"
    device --> failed: "error"
    postcopy_active --> failed: "error"
    completed --> [*]
    failed --> [*]
```

Details and definitions of these migration states can be found in the QMP `MigrationStatus` type [qapi/migration.json:125-184]().

Sources: [qapi/migration.json:128-188](), [migration/migration.c:162-175]()  

---

### Precopy Phase (Iterative)

The precopy phase constitutes the bulk of live migration and involves iteratively copying RAM pages while the VM continues execution on the source host. The migration process repeatedly sends dirty pages until the dirty rate is sufficiently low to minimize downtime for switchover.

Within QEMU, the precopy iterations invoke `qemu_savevm_state_iterate()` handlers that serialize device and CPU state slices in order [migration/savevm.c:43-47](). RAM pages are transferred via specialized RAM handling code in `migration/ram.c` [migration/ram.c:74-75](). For details on memory transfer strategies including iteration and convergence considerations, see [Migration Architecture and Protocols](#10.1).

Sources: [migration/ram.c:74-75](), [migration/savevm.c:43-47]()  

---

### Switchover Phase

The switchover phase temporarily pauses the guest on the source host, transferring the final VM state including device state and last dirty RAM pages. This stage aims to minimize downtime by only copying small amounts of data.

This phase is represented internally by the `device` migration state [qapi/migration.json:168-172](). New states `pre-switchover` and `device` refine migration steps around device serialization and guest pause [qapi/migration.json:166-172]().

Sources: [qapi/migration.json:171-176](), [migration/migration.c:100-104](), [migration/savevm.c:167-178]()  

---

### Postcopy Phase

Postcopy migration flips execution to the destination before all RAM pages have been copied. Pages missing on the destination cause page faults that trigger on-demand requests back to the source, handled via Linux `userfaultfd` or equivalent mechanisms [migration/postcopy-ram.c:15-17]().

Postcopy enables very low downtime, but requires complex synchronization and page fault handling. States like `postcopy-device`, `postcopy-active`, and `postcopy-paused` manage intermediate conditions where device state is being loaded or network interruptions happen [qapi/migration.json:138-147]().

QEMU's postcopy implementation includes management of userfaultfd, priority page request threads, and page discard mechanisms [migration/migration.h:116-155](). For full details including Linux kernel interactions, see [Migration Architecture and Protocols](#10.1).

Sources: [qapi/migration.json:142-149](), [migration/postcopy-ram.c:15-17](), [migration/migration.h:113-127]()  

---

## State Serialization

QEMU leverages the VMState framework for declarative, extensible state serialization. This framework allows device and CPU state to be described in typesafe structures called `VMStateInfo` entities [include/migration/vmstate.h:47-61](), facilitating generic save and load operations.

During migration, the source serializes device states into the migration stream (`QEMUFile`), used by the destination to load state fully or incrementally.

```mermaid
graph TB
    subgraph "Save_Path [migration/savevm.c]"
        SaveVM["qemu_savevm_state_complete_precopy()"]
        Handlers["SaveStateEntry list"]
        VMDesc["VMStateDescription<br/>(include/migration/vmstate.h)"]
        SaveHandler["vmstate_save_state()"]
        QFile["QEMUFile (to_dst_file)"]
        
        SaveVM --> Handlers
        Handlers --> VMDesc
        VMDesc --> SaveHandler
        SaveHandler --> QFile
    end
    
    subgraph "Load_Path [migration/savevm.c]"
        LoadVM["qemu_loadvm_state()"]
        Sections["Section headers"]
        FindSE["find_se()"]
        LoadHandler["vmstate_load_state()"]
        QFileIn["QEMUFile (from_src_file)"]
        
        QFileIn --> LoadVM
        LoadVM --> Sections
        Sections --> FindSE
        FindSE --> LoadHandler
    end
```

This abstraction facilitates support for a large variety of devices and VM components in migration.

Sources: [include/migration/vmstate.h:1-61](), [migration/savevm.c:167-181]()  

---

## Transport Layer and Multifd

The transport layer abstracts communication channels via the `QEMUFile` API [migration/qemu-file.c:45-62](), which wraps buffered file/socket-like I/O over various transports. QEMU supports:

- **Socket channels**: for TCP/Unix/vsock migration transport [migration/migration.c:178-185]().
- **File-based migration**: allowing memory image writes to and reads from files [migration/migration.c:185-190]().
- **RDMA transport**: leveraging fast RDMA capabilities for high-speed memory transfer with custom control and data message protocols [migration/rdma.c:105-115]().

To optimize bandwidth and speed, QEMU implements the **multifd** mechanism, using multiple concurrent transfer channels to send RAM pages in parallel. Multifd also supports various compression backends:

- zlib [migration/options.c:65-65]()
- zstd [migration/options.c:74-74]()
- QPL
- QATzip [migration/options.c:71-71]()
- UADK

These compression methods reduce network load during migration.

Sources: [migration/qemu-file.c:45-62](), [migration/rdma.c:105-115](), [migration/options.c:57-75]()  

---

## Statistics and Monitoring

QEMU tracks migration progress and performance via detailed statistics exposed over the QEMU Monitor Protocol (QMP) with the `query-migrate` command.

Important metrics tracked in `MigrationRAMStats` and related structs include [qapi/migration.json:16-77]%:

| Metric                      | Description                                          |
|-----------------------------|-----------------------------------------------------|
| `transferred`               | Number of bytes transferred to destination          |
| `remaining`                 | Number of bytes left to transfer                      |
| `dirty-pages-rate`          | Rate (pages/sec) at which guest dirties RAM          |
| `mbps`                     | Data transfer throughput in megabits/sec             |
| `downtime`                  | Guest pause duration (ms) to finalize migration      |
| `multifd-bytes`             | Bytes sent over multifd channels                      |
| `pages-per-second`          | RAM pages transferred per second                      |
| `precopy-bytes`             | Bytes sent in precopy phase                           |
| `postcopy-bytes`            | Bytes sent during postcopy phase                      |
| `dirty-sync-count`          | Times dirty RAM synchronization triggered            |

Downtime is captured via explicit checkpoint functions around guest pause durations [migration/migration.c:105-144](). The migration threads also periodically measure dirty rates and throttle CPU or network transfers to optimize the migration workflow.

Sources: [qapi/migration.json:16-77](), [migration/migration.c:105-144]()  

---

## References to Child Pages

- **10.1 Migration Architecture and Protocols** — In-depth architecture details including VMState-based serialization, RAM transfer strategies (precopy/postcopy), device state handling, and COLO/CPR modes.
- **10.2 Multifd Channels and Compression** — Deep dive on multifd multi-channel migration, compression implementations, zero-page optimizations, dirty rate measurement, and CPU throttling.
- **10.3 Migration Testing** — Overview of the qtest-based migration testing suite covering precopy, postcopy, TLS, file-based and CPR migration test cases.

These child pages contain the detailed technical and code-level descriptions which complement this high-level overview.

---

## Summary

QEMU’s live migration is a sophisticated system designed to seamlessly transfer running VMs between hosts with minimal service disruption. It builds on modular abstractions for state management, transport, and optimization strategies like precopy and postcopy. Multifd multi-channel transfers and compression further accelerate migration throughput.

This page has introduced the key concepts and main components, providing a structural guide into the migration codebase. Reviewing the referenced child pages and source files will provide full technical insights.

Sources: [migration/migration.c:1-218](), [migration/migration.h:1-191]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 10 Migration Subsystem · fetched 2026-11-16 -->

# Migration Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch_init.c](arch_init.c)
- [block/snapshot.c](block/snapshot.c)
- [docs/migration.txt](docs/migration.txt)
- [include/block/snapshot.h](include/block/snapshot.h)
- [include/migration/migration.h](include/migration/migration.h)
- [include/migration/postcopy-ram.h](include/migration/postcopy-ram.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/queue.h](include/qemu/queue.h)
- [include/sysemu/arch_init.h](include/sysemu/arch_init.h)
- [include/sysemu/sysemu.h](include/sysemu/sysemu.h)
- [migration/block.c](migration/block.c)
- [migration/migration.c](migration/migration.c)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/ram.c](migration/ram.c)
- [migration/savevm.c](migration/savevm.c)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate.c](migration/vmstate.c)
- [trace-events](trace-events)

</details>



The Migration Subsystem provides functionality for transferring the execution of a virtual machine (VM) from one QEMU/PANDA instance to another while minimizing downtime. This capability is critical for load balancing, hardware maintenance, and high availability in virtualized environments.

## Architecture Overview

The migration subsystem is built around several key components that work together to efficiently transfer VM state between hosts.

```mermaid
graph TD
    subgraph "Source VM"
        MigState["MigrationState\nmigrate_get_current()"]
        SaveVM["SaveVM Handlers\nregister_savevm()"]
        RAMMigration["RAM Migration\nram_save_queue_pages()"]
        BlockMigration["Block Migration\nblk_mig_active()"]
        PostcopySource["Postcopy Source\npostcopy_ram_supported_by_host()"]
        QEMUFile["QEMUFile Interface\nqemu_fopen_ops()"]
    end
    
    subgraph "Transport Mechanisms"
        TCP["TCP Migration\ntcp_start_outgoing_migration()"]
        Unix["Unix Socket Migration\nunix_start_outgoing_migration()"]
        Exec["Exec Migration\nexec_start_outgoing_migration()"]
        FD["FD Migration\nfd_start_outgoing_migration()"]
    end
    
    subgraph "Destination VM"
        MIS["MigrationIncomingState\nmigration_incoming_get_current()"]
        LoadVM["LoadVM Handlers\nqemu_loadvm_state()"]
        RAMLoad["RAM Loading\nqemu_get_buffer()"]
        BlockLoad["Block Loading\nblk_mig_active()"]
        PostcopyDest["Postcopy Destination\npostcopy_ram_incoming_init()"]
        DQFile["QEMUFile Interface\nqemu_fopen_ops()"]
    end
    
    MigState --> SaveVM
    MigState --> RAMMigration
    MigState --> BlockMigration
    MigState --> PostcopySource
    
    SaveVM --> QEMUFile
    RAMMigration --> QEMUFile
    BlockMigration --> QEMUFile
    PostcopySource --> QEMUFile
    
    QEMUFile --> TCP
    QEMUFile --> Unix
    QEMUFile --> Exec
    QEMUFile --> FD
    
    TCP --> DQFile
    Unix --> DQFile
    Exec --> DQFile
    FD --> DQFile
    
    DQFile --> MIS
    MIS --> LoadVM
    MIS --> RAMLoad
    MIS --> BlockLoad
    MIS --> PostcopyDest
```

Sources: [migration/migration.c](), [migration/savevm.c](), [migration/ram.c](), [migration/block.c](), [migration/postcopy-ram.c](), [include/migration/migration.h]()

### Core Components

1. **MigrationState**: Structure that tracks migration progress and parameters on the source VM.
2. **MigrationIncomingState**: Structure that manages incoming migration on the destination VM.
3. **QEMUFile**: Provides an abstraction layer for data transfer, independent of the transport mechanism.
4. **SaveVM/LoadVM**: Framework for saving and loading device state.
5. **RAM Migration**: Handles memory state transfer with various optimizations.
6. **Block Migration**: Handles disk state transfer.
7. **Postcopy Migration**: Specialized migration technique that transfers execution before completing data transfer.

## Migration State Machine

The migration process is managed by a state machine, with transitions handled by the `migrate_set_state()` function.

```mermaid
stateDiagram-v2
    [*] --> NONE: "Initial state"
    NONE --> SETUP: "migrate_set_state()"
    SETUP --> ACTIVE: "migrate_set_state()"
    ACTIVE --> COMPLETED: "migrate_set_state()"
    ACTIVE --> FAILED: "migrate_set_state()"
    ACTIVE --> CANCELLED: "migrate_set_state()"
    ACTIVE --> POSTCOPY_ACTIVE: "migrate_set_state()"
    POSTCOPY_ACTIVE --> COMPLETED: "migrate_set_state()"
    POSTCOPY_ACTIVE --> FAILED: "migrate_set_state()"
```

Sources: [migration/migration.c:943-949]()

| State | Description |
|-------|-------------|
| NONE | No migration in progress |
| SETUP | Migration initiated, preparing resources |
| ACTIVE | Actively transferring data (precopy phase) |
| POSTCOPY_ACTIVE | VM running on destination, pages transferred on demand |
| COMPLETED | Migration successfully completed |
| FAILED | Migration failed |
| CANCELLED | Migration was cancelled |

## Migration Types

QEMU supports several transport mechanisms for migration:

| Type | Description | Implementation |
|------|-------------|----------------|
| TCP | Uses TCP sockets | `tcp_start_outgoing_migration()` |
| Unix | Uses Unix domain sockets | `unix_start_outgoing_migration()` |
| Exec | Uses the stdin/stdout of a process | `exec_start_outgoing_migration()` |
| FD | Uses a provided file descriptor | `fd_start_outgoing_migration()` |
| RDMA | Uses RDMA for high performance | `rdma_start_outgoing_migration()` |

Sources: [migration/migration.c:313-335](), [include/migration/migration.h:229-250]()

## Migration Process Flow

The overall migration process follows this sequence:

```mermaid
flowchart TD
    Start([Start Migration]) --> InitMigState[Initialize MigrationState]
    InitMigState --> SetupChannel["Setup Migration Channel\nmigrate_fd_connect()"] 
    SetupChannel --> SaveVMHeader["Save VM Header\nqemu_savevm_state_begin()"]
    SaveVMHeader --> IterativeCopy["Iterative Copy\nqemu_savevm_state_iterate()"]
    
    IterativeCopy --> ConvergeCheck{"Convergence?\nram_bytes_remaining()"}
    ConvergeCheck -- No --> ThrottleCheck{"Need Throttling?\nAutoconverge"}
    ThrottleCheck -- Yes --> Throttle["Throttle VM\nmig_throttle_guest_down()"]
    Throttle --> IterativeCopy
    ThrottleCheck -- No --> IterativeCopy
    
    ConvergeCheck -- Yes --> Downtime["Pause VM\nvm_stop(RUN_STATE_SAVE_VM)"]
    Downtime --> FinalCopy["Final Copy\nqemu_savevm_state_complete_precopy()"]
    FinalCopy --> SwitchExecution["Switch Execution\nprocess_incoming_migration_co()"]
    SwitchExecution --> End([End Migration])
    
    ConvergeCheck -- "Use Postcopy" --> StartPostcopy["Start Postcopy\nqemu_savevm_send_postcopy_advise()"]
    StartPostcopy --> TransferMinState["Transfer Minimal State"]
    TransferMinState --> SwitchToDestination["Switch to Destination\nqemu_savevm_send_postcopy_run()"]
    SwitchToDestination --> ServeFaults["Serve Page Faults\nmigrate_send_rp_req_pages()"]
    ServeFaults --> BackgroundTransfer["Background Transfer\nram_postcopy_send_discard_bitmap()"]
    BackgroundTransfer --> End
```

Sources: [migration/migration.c:919-937](), [migration/migration.c:967-982](), [migration/ram.c]()

## Migration Techniques

### Precopy Migration

The traditional migration approach:

1. VM continues running on the source, accumulating changes to memory
2. Memory pages are iteratively copied to the destination
3. Dirty page tracking identifies pages that changed since the last iteration
4. When the rate of dirty pages becomes manageable, the VM is briefly paused
5. Final dirty pages are transferred
6. Execution resumes on the destination

Sources: [migration/ram.c:540-562](), [migration/ram.c:617-639]()

### Postcopy Migration

An alternative approach that reduces downtime:

1. VM runs on the source while initial setup occurs
2. Minimal state is transferred to destination
3. VM is paused on source and immediately resumed on destination
4. When the destination accesses a memory page not yet transferred, it generates a fault
5. Fault handler requests the missing page from the source
6. Pages are also proactively transferred in the background

Postcopy dramatically reduces migration downtime but at the cost of increased risk - if the migration fails midway, VM state recovery may be impossible.

Sources: [migration/postcopy-ram.c:196-206](), [migration/postcopy-ram.c:410-472]()

## Implementation Details

### Key Data Structures

#### MigrationState (for outgoing migration)

```c
struct MigrationState {
    int state;                     // Current migration state
    size_t bytes_xfer;             // Bytes transferred so far
    size_t xfer_limit;             // Transfer limit per iteration
    MigrationParameters parameters; // Migration parameters
    uint64_t ram_bytes_remaining;  // RAM bytes still to transfer
    QEMUFile *to_dst_file;         // Output file for migration data
    bool enabled_capabilities[MIGRATION_CAPABILITY__MAX]; // Enabled capabilities
    bool start_postcopy;           // Flag to trigger postcopy
    Error *error;                  // Error information if migration fails
    // ... other fields
};
```

Sources: [include/migration/migration.h:143-204]()

#### MigrationIncomingState (for incoming migration)

```c
struct MigrationIncomingState {
    QEMUFile *from_src_file;      // Input file for migration data
    int state;                    // Current migration state
    QemuEvent main_thread_load_event; // Synchronization event
    size_t largest_page_size;     // Largest guest page size
    QEMUFile *to_src_file;        // Return path file
    QemuMutex rp_mutex;           // Mutex for return path
    bool have_fault_thread;       // Whether postcopy fault thread is running
    QemuThread fault_thread;      // Thread handling postcopy faults
    QemuThread listen_thread;     // Thread listening for migration commands
    int userfault_fd;             // File descriptor for userfault
    // ... other fields
};
```

Sources: [include/migration/migration.h:87-126]()

### Device State Migration

QEMU devices register their state with the SaveVM subsystem using one of two methods:

#### Traditional Method

```c
int register_savevm(DeviceState *dev,
                   const char *idstr,
                   int instance_id,
                   int version_id,
                   SaveStateHandler *save_state,
                   LoadStateHandler *load_state,
                   void *opaque);
```

#### VMState Method

```c
int vmstate_register_with_alias_id(DeviceState *dev,
                                  int instance_id,
                                  const VMStateDescription *vmsd,
                                  void *opaque,
                                  int alias_id,
                                  int required_for_version);
```

The VMState system provides a declarative approach to describing device state using structure definitions.

Sources: [migration/savevm.c:595-645](), [migration/savevm.c:688-736](), [include/migration/vmstate.h:93-233]()

### RAM Migration Optimizations

RAM migration implements several key optimizations:

1. **Dirty Page Tracking**: Only transfers pages modified since the last iteration
2. **Compression**: Compresses pages to reduce bandwidth usage
3. **XBZRLE** (XOR-Based Zero Run-Length Encoding): Efficiently transfers incremental changes
4. **Zero Page Optimization**: Avoids transferring pages filled with zeros
5. **Page Skipping**: Skips identical pages between iterations

Sources: [migration/ram.c:540-562](), [migration/ram.c:439-530]()

### Block Device Migration

Block device migration works similarly to RAM migration:

1. Initial identification of all allocated blocks
2. Iterative transfer of dirty blocks
3. Final transfer of remaining dirty blocks

Block migration can be configured to:
- Transfer all block devices
- Skip shared storage
- Use an incremental approach

Sources: [migration/block.c:257-339](), [migration/block.c:376-458]()

## Configuration Parameters

Migration behavior can be tuned with various parameters:

| Parameter | Description | Default | Function |
|-----------|-------------|---------|----------|
| compress_level | Compression level (0-9) | 1 | `qmp_migrate_set_parameters()` |
| compress_threads | Number of compression threads | 8 | `qmp_migrate_set_parameters()` |
| decompress_threads | Number of decompression threads | 2 | `qmp_migrate_set_parameters()` |
| cpu_throttle_initial | Initial CPU throttle percentage | 20 | `qmp_migrate_set_parameters()` |
| cpu_throttle_increment | CPU throttle increment | 10 | `qmp_migrate_set_parameters()` |
| max_bandwidth | Maximum bandwidth (bytes/s) | 32 MB/s | `qmp_migrate_set_parameters()` |
| downtime_limit | Maximum downtime allowed (ms) | 300 | `qmp_migrate_set_parameters()` |

Sources: [migration/migration.c:816-915](), [migration/migration.c:99-108]()

## Migration Capabilities

Migration capabilities can be enabled or disabled using `qmp_migrate_set_capabilities()`:

| Capability | Description |
|------------|-------------|
| xbzrle | Use XOR-Based Zero Run-Length Encoding for RAM |
| auto-converge | Automatically throttle CPU to increase convergence |
| postcopy-ram | Enable postcopy RAM migration |
| compress | Enable compression of migrated pages |
| events | Send migration events to monitor |
| zero-blocks | Skip zero blocks during migration |

Sources: [migration/migration.c:764-814](), [migration/migration.c:585-613]()

## Return Path

Migration uses a return path for communication from destination to source:

```mermaid
graph TD
    subgraph "Source VM"
        RPThread["Return Path Thread\nsource_return_path_thread"]
        MigState["MigrationState"]
    end
    
    subgraph "Destination VM"
        MIS["MigrationIncomingState"]
        PostCopyFaultHandler["Postcopy Fault Handler\npostcopy_ram_fault_thread"]
    end
    
    PostCopyFaultHandler -- "Request Missing Page\nmigrate_send_rp_req_pages()" --> RPThread
    RPThread -- "Send Requested Page" --> MIS
    MIS -- "Wake Fault Handler" --> PostCopyFaultHandler
```

Sources: [migration/migration.c:517-542](), [migration/migration.c:544-555]()

## Common Migration Commands

| Command | Function | Purpose |
|---------|----------|---------|
| MIG_CMD_PING | `qemu_savevm_send_ping()` | Request PONG response from destination |
| MIG_CMD_OPEN_RETURN_PATH | `qemu_savevm_send_open_return_path()` | Create return communication channel |
| MIG_CMD_POSTCOPY_ADVISE | `qemu_savevm_send_postcopy_advise()` | Signal intent to use postcopy |
| MIG_CMD_POSTCOPY_LISTEN | `qemu_savevm_send_postcopy_listen()` | Tell destination to prepare for postcopy |
| MIG_CMD_POSTCOPY_RUN | `qemu_savevm_send_postcopy_run()` | Start running on destination |
| MIG_CMD_POSTCOPY_RAM_DISCARD | `qemu_savevm_send_postcopy_ram_discard()` | Inform about pages to discard |

Sources: [include/sysemu/sysemu.h:89-104](), [migration/savevm.c:852-926]()

## Error Handling and Recovery

The migration process includes several error handling mechanisms:

1. Error detection at each stage of migration with proper cleanup
2. Ability to cancel migration in progress
3. Timeout handling for stuck or non-converging migrations
4. Automatic throttling (auto-converge) to handle high page dirty rates

However, postcopy migration presents special challenges since VM execution has been moved to the destination before all state has been transferred. A failure during postcopy can result in an unrecoverable VM state.

Sources: [migration/migration.c:985-995](), [migration/migration.c:997-1025]()

## Migration Performance Considerations

Several factors affect migration performance:

1. **Available Bandwidth**: Sets the upper limit for migration speed
2. **Memory Write Rate**: Higher write rates make convergence harder
3. **Page Redundancy**: Deduplication and zero page optimizations help
4. **Block Device Size**: Larger disks take longer to migrate
5. **Compression Efficiency**: Trade-off between CPU usage and bandwidth

The choice between precopy and postcopy migration depends on specific requirements:
- Precopy: Safer but may have longer total migration time
- Postcopy: Minimal downtime but higher risk if migration fails

Sources: [migration/ram.c:425-438](), [migration/ram.c:588-639]()

Sources: [migration/migration.c](), [migration/savevm.c](), [migration/ram.c](), [migration/block.c](), [migration/postcopy-ram.c](), [include/migration/migration.h]()

---


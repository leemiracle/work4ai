<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 7 Monitor and Management · fetched 2026-11-16 -->

# Monitor and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/qapi.c](block/qapi.c)
- [blockdev.c](blockdev.c)
- [docs/qmp-intro.txt](docs/qmp-intro.txt)
- [docs/qmp-spec.txt](docs/qmp-spec.txt)
- [hmp-commands.hx](hmp-commands.hx)
- [hmp.c](hmp.c)
- [hmp.h](hmp.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [monitor.c](monitor.c)
- [qapi-schema.json](qapi-schema.json)
- [qapi/block-core.json](qapi/block-core.json)
- [qapi/block.json](qapi/block.json)
- [qapi/common.json](qapi/common.json)
- [qapi/event.json](qapi/event.json)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/rocker.json](qapi/rocker.json)
- [qapi/trace.json](qapi/trace.json)
- [qmp.c](qmp.c)
- [scripts/qapi-introspect.py](scripts/qapi-introspect.py)
- [stubs/Makefile.objs](stubs/Makefile.objs)
- [tests/qemu-iotests/045](tests/qemu-iotests/045)
- [tests/qemu-iotests/045.out](tests/qemu-iotests/045.out)
- [tests/qemu-iotests/057](tests/qemu-iotests/057)
- [tests/qemu-iotests/057.out](tests/qemu-iotests/057.out)

</details>



This page documents the monitoring and management interfaces in PANDA/QEMU which enable users and external applications to control and interact with the VM. This covers both the human-oriented and machine-oriented interfaces, their implementation, and how they work together to provide monitoring and control capabilities.

## Overview of Monitoring Interfaces

PANDA/QEMU provides two primary interfaces for monitoring and controlling the emulation:

1. **Human Monitor Protocol (HMP)**: A text-based interface designed for human interaction, with commands like `info`, `stop`, `cont`, etc.

2. **QEMU Machine Protocol (QMP)**: A JSON-based protocol designed for programmatic interaction, providing structured commands, responses, and events.

Both interfaces share underlying infrastructure but serve different purposes and operate differently.

```mermaid
graph TD
    subgraph "External Clients"
        Human["Human User"]
        Program["Program/Script"]
    end

    subgraph "Monitor Interfaces"
        HMP["Human Monitor Protocol\n(Text-based)"]
        QMP["QEMU Machine Protocol\n(JSON-based)"]
    end

    subgraph "Core Components"
        MonSys["Monitor Subsystem"]
        CmdExec["Command Execution"]
        EventSys["Event System"]
    end

    subgraph "QEMU/PANDA VM"
        BlockDev["Block Devices"]
        CPUs["CPUs"]
        Devices["Devices"]
        VM["VM State"]
    end

    Human --> HMP
    Program --> QMP
    HMP --> MonSys
    QMP --> MonSys
    MonSys --> CmdExec
    MonSys --> EventSys
    CmdExec --> BlockDev
    CmdExec --> CPUs
    CmdExec --> Devices
    CmdExec --> VM
    EventSys --> QMP
```

Sources: [monitor.c:1-211]()), [qmp.c:1-100]()), [hmp.c:1-50]())

## Core Monitor Architecture

The monitor system is implemented around several key data structures:

1. **Monitor Structure**: Represents a single monitor instance
2. **Command Tables**: Store available commands
3. **Monitor Lists**: Track all active monitors
4. **Event System**: Handle asynchronous notifications

### Monitor Structure

The `Monitor` struct (defined in monitor.c) encapsulates a single monitor connection:

```mermaid
classDiagram
    class Monitor {
        CharBackend chr
        int flags
        QemuMutex out_lock
        QString* outbuf
        ReadLineState* rs
        MonitorQMP qmp
        CPUState* mon_cpu
        mon_cmd_t* cmd_table
    }

    class MonitorQMP {
        JSONMessageParser parser
        QmpCommandList* commands
    }

    Monitor "1" --> "1" MonitorQMP: contains
    Monitor "1" --> "1" ReadLineState: HMP state
    Monitor "1" --> "1" CharBackend: I/O channel
```

The `Monitor` structure contains:

- Character device backend (`CharBackend chr`) for I/O
- Flags indicating monitor type and capabilities (`int flags`)
- Monitor output buffer (`QString *outbuf`)
- Readline state for command editing (`ReadLineState *rs`)
- QMP state for JSON-based interaction (`MonitorQMP qmp`)
- Command table pointer (`mon_cmd_t *cmd_table`)

Sources: [monitor.c:189-211]())

### Monitor Registration and Initialization

A global list `mon_list` tracks all active monitors. New monitors are initialized with:

1. `monitor_init()` - Creates and initializes a monitor connected to a character device
2. `monitor_data_init()` - Sets up the monitor data structure
3. For QMP monitors, `monitor_init_qmp_commands()` registers available commands

Sources: [monitor.c:217-221]()), [monitor.c:577-584]()), [monitor.c:1008-1033]())

## Human Monitor Protocol (HMP)

HMP provides a text-based interface for interactive use, using structures and facilities similar to a command-line shell.

### HMP Command Structure

HMP commands are defined in the `mon_cmd_t` structure and organized into command tables:

```c
typedef struct mon_cmd_t {
    const char *name;          // Command name
    const char *args_type;     // Argument type string
    const char *params;        // Human-readable parameters
    const char *help;          // Help text
    void (*cmd)(Monitor *mon, const QDict *qdict); // Handler function
    struct mon_cmd_t *sub_table; // Subcommands (if applicable)
    void (*command_completion)(ReadLineState *rs, int nb_args, const char *str);
} mon_cmd_t;
```

HMP commands are processed by:
1. Reading input line with readline
2. Parsing the command and its arguments
3. Looking up the command in the command table
4. Executing the command handler function

Sources: [monitor.c:123-135]()), [hmp-commands.hx:1-20]())

### Command Examples

Common HMP commands include:

- `info` - Provides information about various subsystems
- `stop`, `cont` - Control VM execution
- `device_add`, `device_del` - Manage devices
- `snapshot_blkdev` - Manage disk snapshots

Sources: [hmp-commands.hx:20-500]()), [hmp.c:52-140]())

## QEMU Machine Protocol (QMP)

QMP is a JSON-based protocol for programmatic control of QEMU/PANDA. It provides structured commands, responses, and events.

### Protocol Structure

QMP communication follows this pattern:

1. Initial greeting when a client connects
2. Capability negotiation with `qmp_capabilities` command
3. Command/response interactions
4. Asynchronous events from QEMU to client

```mermaid
sequenceDiagram
    participant Client
    participant QMP
    
    QMP->>Client: Initial greeting {"QMP": {"version": {...}}}
    Client->>QMP: {"execute": "qmp_capabilities"}
    QMP->>Client: {"return": {}}
    
    loop Command/Response
        Client->>QMP: {"execute": "command", "arguments": {...}}
        QMP->>Client: {"return": {...}}
    end
    
    loop Asynchronous
        QMP->>Client: {"event": "EVENT_NAME", "data": {...}}
    end
```

Sources: [qapi-schema.json:94-115]()), [monitor.c:390-401]()), [qmp.c:1-40]())

### QMP Commands and Events

QMP commands are defined in QAPI schema files and registered in the QMP command list. When a command is received:

1. The JSON is parsed into a `QDict`
2. The command is looked up in the command registry
3. Arguments are validated
4. The command handler is called
5. The response is formatted as JSON and sent back

Events follow a similar path in reverse, with events generated by QEMU being formatted as JSON and sent to connected QMP clients.

Sources: [qapi-schema.json:94-230]()), [monitor.c:402-524]()), [qapi/event.json:1-50]())

## Event System

The monitor provides an event system for asynchronous notifications:

### Event Generation and Delivery

1. Events are generated by various subsystems using `qmp_event_set_func_emit`
2. Events are optionally rate-limited to prevent flooding
3. Events are formatted as JSON and delivered to QMP clients

```mermaid
flowchart TD
    A["Subsystem (Block, CPU, etc.)"] --> B["Generate Event"]
    B --> C["Event Rate Limiting"]
    C --> D{"Rate Limit\nExceeded?"}
    D -- "Yes" --> E["Queue Event"]
    D -- "No" --> F["Format as JSON"]
    E --> G["Timer Expiry"]
    G --> F
    F --> H["Deliver to QMP Clients"]
```

Important events include:
- VM state changes (`SHUTDOWN`, `RESET`, `STOP`, `RESUME`)
- Device changes (`DEVICE_DELETED`)
- Block device events
- Error notifications

Sources: [monitor.c:402-524]()), [qapi/event.json:8-230]())

## Block Device Management

The monitor system provides commands for managing block devices, both through HMP and QMP.

### Block Device Information

The `query-block` command in QMP and `info block` in HMP retrieve information about block devices:

```mermaid
classDiagram
    class BlockInfo {
        string device
        bool removable
        bool locked
        BlockDeviceInfo inserted
        BlockDeviceIoStatus io-status
    }

    class BlockDeviceInfo {
        string file
        string node-name
        bool ro
        string drv
        string backing_file
        BlockdevCacheInfo cache
        ImageInfo image
    }

    BlockInfo "1" --> "0..1" BlockDeviceInfo: inserted
    BlockDeviceInfo "1" --> "1" ImageInfo: image
```

Sources: [qapi/block-core.json:456-556]()), [block/qapi.c:37-154]())

### Block Device Operations

Common block device operations include:
- Getting information (`query-block`)
- Creating and managing snapshots
- Resizing block devices
- Committing changes

Sources: [blockdev.c:250-290]()), [block/qapi.c:155-250]())

## Practical Usage

### HMP Examples:

```
info block               # Display information about block devices
stop                     # Pause VM execution
cont                     # Resume VM execution
device_add ...           # Add a device
savevm my_snapshot       # Create a VM snapshot
```

### QMP Examples:

```json
{"execute": "query-status"}
{"execute": "stop"}
{"execute": "cont"}
{"execute": "device_add", "arguments": {...}}
{"execute": "query-block"}
```

Sources: [hmp-commands.hx:380-450]()), [qapi-schema.json:300-500]())

## PANDA-Specific Extensions

PANDA extends the standard QEMU monitor with additional commands for record/replay and plugin management:

- Record/replay commands: `begin_record`, `end_record`, `begin_replay`, `end_replay`
- Plugin commands: `panda_load_plugin`, `panda_unload_plugin`, `panda_list_plugins`, `panda_plugin_cmd`

PANDA also provides a special Monitor instance accessible via `panda_mon` for internal use by PANDA systems.

Sources: [hmp.h:142-153]()), [monitor.c:231-232]())

This comprehensive overview provides the key information needed to understand and work with the monitor and management interfaces in PANDA/QEMU. For more details on specific commands, refer to the QAPI schema files and HMP command definitions.

---


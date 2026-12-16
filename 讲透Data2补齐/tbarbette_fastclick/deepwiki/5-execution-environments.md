<!-- source: DeepWiki mcp.deepwiki.com · repo tbarbette/fastclick · page 5 Execution Environments · fetched 2026-11-22 -->

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/click-align.1](doc/click-align.1)
- [doc/click-combine.1](doc/click-combine.1)
- [doc/click-devirtualize.1](doc/click-devirtualize.1)
- [doc/click-fastclassifier.1](doc/click-fastclassifier.1)
- [doc/click-flatten.1](doc/click-flatten.1)
- [doc/click-install.1](doc/click-install.1)
- [doc/click-pretty.1](doc/click-pretty.1)
- [doc/click-uncombine.1](doc/click-uncombine.1)
- [doc/click-undead.1](doc/click-undead.1)
- [doc/click-xform.1](doc/click-xform.1)
- [doc/click.1](doc/click.1)
- [doc/click.o.8](doc/click.o.8)
- [linuxmodule/clickfs.cc](linuxmodule/clickfs.cc)
- [linuxmodule/config.cc](linuxmodule/config.cc)
- [linuxmodule/module.cc](linuxmodule/module.cc)
- [linuxmodule/modulepriv.hh](linuxmodule/modulepriv.hh)
- [linuxmodule/proclikefs.c](linuxmodule/proclikefs.c)
- [linuxmodule/proclikefs.h](linuxmodule/proclikefs.h)
- [linuxmodule/sched.cc](linuxmodule/sched.cc)
- [tools/click-pretty/click-pretty.cc](tools/click-pretty/click-pretty.cc)
- [userlevel/click.cc](userlevel/click.cc)

</details>



This page provides an overview of the different execution environments in which FastClick can run. FastClick is designed to be flexible and can operate in multiple environments, each with its own characteristics, advantages, and trade-offs. For information about specific environment implementations, see [User-Level Driver](#5.1) and [Linux Kernel Module](#5.2).

## Overview of Execution Environments

FastClick can run in three primary execution environments:

1. **User-level environment** - FastClick runs as a standard user-space process
2. **Linux kernel module** - FastClick runs as a kernel module (click.ko)
3. **DPDK-enabled environment** - FastClick runs in user space with DPDK for high-performance packet I/O

Each environment has different initialization methods, packet handling mechanisms, and performance characteristics.

```mermaid
graph TD
    subgraph "FastClick Execution Environments"
        click["`**FastClick Core**
        - Router
        - Elements
        - Packet processing`"]
        
        click --> user["`**User-level**
        - Standard process
        - Uses BPF for packet I/O
        - Easy debugging`"]
        
        click --> kernel["`**Linux Kernel Module**
        - Runs in kernel space
        - Direct NIC access
        - ClickFS interface`"]
        
        click --> dpdk["`**DPDK Mode**
        - User-level with DPDK
        - Zero-copy packet handling
        - Kernel bypass`"]
    end
```

Sources: [userlevel/click.cc](), [linuxmodule/module.cc](), [linuxmodule/sched.cc]()

## User-Level Environment

The user-level environment runs FastClick as a regular user-space process. This is the most common and easiest way to run FastClick.

### Initialization Process

The user-level environment is initialized through the `click` executable:

```mermaid
sequenceDiagram
    participant User
    participant Main as main()
    participant Master as Master
    participant Router as Router
    participant Thread as thread_driver()
    
    User->>Main: ./click [options] [file]
    Main->>Main: Parse arguments
    Main->>Main: Initialize DPDK (if enabled)
    Main->>Master: new Master(click_nthreads)
    Main->>Router: parse_router(config)
    Router-->>Main: router object
    Main->>Router: router->initialize()
    Main->>Router: router->activate()
    Main->>Thread: Create threads
    Thread->>Master: thread(0)->driver()
    Note over Thread,Master: Main processing loop
```

The initialization process:

1. Parses command-line arguments
2. Initializes DPDK if enabled
3. Creates a Master object to manage threads
4. Parses the router configuration
5. Initializes and activates the router
6. Creates and starts worker threads

Sources: [userlevel/click.cc:414-631]()

### Threading Model

In user-level mode, FastClick uses POSIX threads:

```mermaid
graph TD
    subgraph "User-level Threading Model"
        main["main()"] --> master["click_master = new Master(nthreads)"]
        master --> thread0["Main thread\nmain()->thread_driver()"]
        master --> thread1["Worker thread 1\npthread_create(thread_driver)"]
        master --> threadN["Worker thread N\npthread_create(thread_driver)"]
        
        thread0 --> driver0["RouterThread::driver()"]
        thread1 --> driver1["RouterThread::driver()"]
        threadN --> driverN["RouterThread::driver()"]
    end
```

The number of threads is controlled by the `-j` or `--threads` command-line option.

Sources: [userlevel/click.cc:384-398](), [userlevel/click.cc:532-558]()

### Configuration and Control

The user-level environment provides several mechanisms for configuration and control:

1. **Initial configuration** via command-line file or expression
2. **Runtime configuration** via:
   - ControlSocket elements (`-p`, `--port`, `-u`, `--unix-socket` options)
   - Handler calls (`-h`, `--handler` options)
   - Hot-swapping (`-R`, `--allow-reconfigure` options)

### DPDK Integration

When compiled with DPDK support, FastClick can use DPDK for high-performance packet I/O:

1. DPDK is initialized with `rte_eal_init()` in [userlevel/click.cc:426-465]()
2. The number of threads is determined by the number of CPU cores specified in DPDK arguments
3. DPDK-specific elements like `FromDPDKDevice` and `ToDPDKDevice` can be used for zero-copy packet processing

## Linux Kernel Module Environment

The Linux kernel module environment runs FastClick as a kernel module, providing direct access to network devices for high-performance packet processing.

### Architecture

```mermaid
flowchart TD
    subgraph "Linux Kernel Module Environment"
        click["click.ko kernel module"] --> master["click_master (Master class)"]
        click --> router["click_router (Router class)"]
        click --> clickfs["Click Filesystem"]
        
        master --> threads["Kernel Threads"]
        threads --> sched["click_sched function"]
        sched --> driver["RouterThread::driver()"]
        
        clickfs --> procfs["proclikefs module"]
        clickfs --> mounts["/click mount point"]
        
        mounts --> config["/click/config"]
        mounts --> hotconfig["/click/hotconfig"]
        mounts --> errors["/click/errors"]
        mounts --> elements["/click/element dirs"]
    end
```

Sources: [linuxmodule/module.cc:283-396](), [linuxmodule/clickfs.cc:42-147]()

### Initialization Process

The kernel module is typically loaded using the `click-install` tool:

```mermaid
sequenceDiagram
    participant User as User/click-install
    participant Init as init_module()
    participant Config as click_init_config()
    participant Sched as click_init_sched()
    participant ClickFS as init_clickfs()
    
    User->>Init: insmod click.ko
    Init->>Init: Initialize data structures
    Init->>Config: Initialize configuration system
    Config-->>Init: Set up config handlers
    Init->>Sched: Initialize scheduler
    Sched->>Sched: Create kernel threads
    Sched-->>Init: Threads created
    Init->>ClickFS: Initialize Click filesystem
    ClickFS-->>Init: ClickFS initialized
    Init-->>User: Module loaded
    User->>ClickFS: Write config to /click/config
```

The initialization steps in [linuxmodule/module.cc:286-344]():
1. Initialize static data structures
2. Set up the configuration system
3. Initialize the scheduler and create kernel threads
4. Initialize the Click filesystem interface

Sources: [linuxmodule/module.cc:286-344](), [linuxmodule/sched.cc:62-136](), [linuxmodule/clickfs.cc:1057-1118]()

### ClickFS: The Click Filesystem Interface

The kernel module exposes a virtual filesystem (typically mounted at `/click`) for user-space interaction:

- **Global handlers**: `/click/config`, `/click/errors`, `/click/messages`, etc.
- **Element-specific handlers**: `/click/element_name/handler_name`
- **Configuration management**: Write to `/click/config` or `/click/hotconfig`

The filesystem is implemented using the `proclikefs` module, which allows the Click module to be safely unloaded even when the filesystem is still mounted.

Sources: [linuxmodule/clickfs.cc:96-147](), [linuxmodule/clickfs.cc:285-363]()

### Thread Scheduling

The kernel module creates kernel threads to run the router:

1. Thread creation occurs in [linuxmodule/sched.cc:78-136]()
2. Thread priority can be controlled through the `/click/priority` handler
3. Threads can be pinned to specific CPUs with the `CLICKPARM_CPU` parameter
4. The module supports adaptive scheduling when compiled with `--enable-adaptive`

Sources: [linuxmodule/sched.cc:78-136](), [linuxmodule/sched.cc:166-263]()

## Comparison of Execution Environments

| Feature | User-Level | Kernel Module | DPDK |
|---------|------------|--------------|------|
| **Process model** | User process | Kernel module | User process |
| **Performance** | Moderate | High | Highest |
| **Packet access** | Via libpcap/BPF | Direct access | Zero-copy with DPDK |
| **Configuration** | Command line args | ClickFS | Command line args |
| **Debugging** | Standard tools | Limited (printk) | Userspace tools |
| **Hot-swapping** | Via handler | Via /click/hotconfig | Via handler |
| **Thread management** | pthreads | Kernel threads | DPDK lcores |
| **Element support** | All | Kernel-compatible | All userspace |

Sources: [userlevel/click.cc](), [linuxmodule/module.cc](), [linuxmodule/sched.cc]()

## Environment-Specific Features

### Simulation Mode (User-Level)

The user-level environment supports simulation mode with the `--simtime` option:

- Time advances only when events are processed
- Useful for deterministic testing and debugging
- Implemented in [userlevel/click.cc:340-368]()

### Kernel Module Parameters

The kernel module supports several parameters:

- `CLICKPARM_THREADS`: Number of kernel threads
- `CLICKPARM_CPU`: CPU affinity for threads
- `CLICKPARM_PRIORITY`: Thread priority
- `CLICKPARM_GREEDY`: Whether threads should be greedy or yield

Sources: [linuxmodule/sched.cc:334-375](), [linuxmodule/module.cc:316-339]()

### Hot-Swapping

Both environments support hot-swapping configurations:

```mermaid
sequenceDiagram
    participant User
    participant Old as Old Router
    participant New as New Router
    
    User->>New: Parse and initialize new configuration
    New->>Old: new->set_hotswap_router(old)
    Old->>New: Transfer state (queues, etc.)
    New-->>Old: Complete state transfer
    User->>Old: Deactivate
    User->>New: Activate
    User->>Old: Delete old router
```

Hot-swapping preserves element state when possible, particularly for stateful elements like `Queue`.

Sources: [userlevel/click.cc:207-227](), [linuxmodule/config.cc:134-156]()

## Environment Selection Considerations

When choosing an execution environment for FastClick:

1. **User-level mode** is best for:
   - Development and debugging
   - Simple deployments
   - When kernel-level performance is not required

2. **Kernel module** is appropriate for:
   - Production environments requiring higher performance
   - Systems where DPDK cannot be used
   - When direct kernel integration is beneficial

3. **DPDK mode** is ideal for:
   - Maximum packet processing performance
   - Modern hardware with multi-core CPUs and compatible NICs
   - Production environments where kernel bypass is desirable

Sources: [userlevel/click.cc](), [linuxmodule/module.cc]()

## Environment-Specific Element Development

When developing elements for FastClick, consider:

1. **Memory allocation**: Different methods in each environment
2. **Packet handling**: Different APIs for accessing packet data
3. **Synchronization**: Different primitives for thread synchronization
4. **I/O operations**: Different APIs for network access
5. **Error handling**: Different reporting mechanisms (printf vs. printk)

Each environment provides different implementations of core functionality while maintaining the same programming model.

---


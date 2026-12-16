<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · page 5 Process Management · fetched 2026-11-22 -->

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pm/hydra/lib/hydra.h](src/pm/hydra/lib/hydra.h)
- [src/pm/hydra/lib/pmiserv_common.c](src/pm/hydra/lib/pmiserv_common.c)
- [src/pm/hydra/lib/pmiserv_common.h](src/pm/hydra/lib/pmiserv_common.h)
- [src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.c](src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.c)
- [src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.h](src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.h)
- [src/pm/hydra/lib/tools/topo/topo.c](src/pm/hydra/lib/tools/topo/topo.c)
- [src/pm/hydra/lib/tools/topo/topo.h](src/pm/hydra/lib/tools/topo/topo.h)
- [src/pm/hydra/lib/utils/alloc.c](src/pm/hydra/lib/utils/alloc.c)
- [src/pm/hydra/mpiexec/get_parameters.c](src/pm/hydra/mpiexec/get_parameters.c)
- [src/pm/hydra/mpiexec/hydra_server.h](src/pm/hydra/mpiexec/hydra_server.h)
- [src/pm/hydra/mpiexec/mpiexec.c](src/pm/hydra/mpiexec/mpiexec.c)
- [src/pm/hydra/mpiexec/options.c](src/pm/hydra/mpiexec/options.c)
- [src/pm/hydra/mpiexec/pg.c](src/pm/hydra/mpiexec/pg.c)
- [src/pm/hydra/mpiexec/pmiserv_cb.c](src/pm/hydra/mpiexec/pmiserv_cb.c)
- [src/pm/hydra/mpiexec/pmiserv_kvs.c](src/pm/hydra/mpiexec/pmiserv_kvs.c)
- [src/pm/hydra/mpiexec/pmiserv_misc.c](src/pm/hydra/mpiexec/pmiserv_misc.c)
- [src/pm/hydra/mpiexec/pmiserv_pmci.c](src/pm/hydra/mpiexec/pmiserv_pmci.c)
- [src/pm/hydra/mpiexec/pmiserv_pmi.c](src/pm/hydra/mpiexec/pmiserv_pmi.c)
- [src/pm/hydra/mpiexec/pmiserv_pmi.h](src/pm/hydra/mpiexec/pmiserv_pmi.h)
- [src/pm/hydra/mpiexec/pmiserv_publish.c](src/pm/hydra/mpiexec/pmiserv_publish.c)
- [src/pm/hydra/mpiexec/pmiserv_spawn.c](src/pm/hydra/mpiexec/pmiserv_spawn.c)
- [src/pm/hydra/mpiexec/pmiserv_utils.c](src/pm/hydra/mpiexec/pmiserv_utils.c)
- [src/pm/hydra/mpiexec/pmiserv_utils.h](src/pm/hydra/mpiexec/pmiserv_utils.h)
- [src/pm/hydra/mpiexec/uiu.c](src/pm/hydra/mpiexec/uiu.c)
- [src/pm/hydra/proxy/Makefile.mk](src/pm/hydra/proxy/Makefile.mk)
- [src/pm/hydra/proxy/pmip.c](src/pm/hydra/proxy/pmip.c)
- [src/pm/hydra/proxy/pmip.h](src/pm/hydra/proxy/pmip.h)
- [src/pm/hydra/proxy/pmip_barrier.c](src/pm/hydra/proxy/pmip_barrier.c)
- [src/pm/hydra/proxy/pmip_cb.c](src/pm/hydra/proxy/pmip_cb.c)
- [src/pm/hydra/proxy/pmip_pg.c](src/pm/hydra/proxy/pmip_pg.c)
- [src/pm/hydra/proxy/pmip_pmi.c](src/pm/hydra/proxy/pmip_pmi.c)
- [src/pm/hydra/proxy/pmip_pmi.h](src/pm/hydra/proxy/pmip_pmi.h)
- [src/pm/hydra/proxy/pmip_utils.c](src/pm/hydra/proxy/pmip_utils.c)

</details>



This document covers MPICH's process management infrastructure, including the Hydra process manager, mpiexec launcher, proxy processes, and the Process Management Interface (PMI). This system handles launching MPI applications across multiple nodes, managing process lifecycles, and coordinating communication setup between MPI processes.

For information about MPI communication devices and network modules, see [Communication Devices](#3). For details about the core MPI implementation and API bindings, see [Core MPI Implementation](#2).

## Architecture Overview

MPICH uses a hierarchical process management architecture centered around the Hydra process manager. The system consists of three main layers: the launcher (`mpiexec`), proxy processes (`hydra_pmi_proxy`), and the actual user MPI processes.

### Hydra Process Management Architecture

```mermaid
graph TB
    subgraph "Launch Node"
        MPIEXEC["mpiexec<br/>(main entry point)"]
        SERVER["HYD_server_info<br/>(process manager)"]
        PMISERV["PMI Server<br/>(pmiserv_*)"]
    end
    
    subgraph "Compute Node 1"
        PROXY1["hydra_pmi_proxy<br/>(pmip)"]
        PROC1A["MPI Process 0"]
        PROC1B["MPI Process 1"]
    end
    
    subgraph "Compute Node 2" 
        PROXY2["hydra_pmi_proxy<br/>(pmip)"]
        PROC2A["MPI Process 2"]
        PROC2B["MPI Process 3"]
    end
    
    MPIEXEC --> SERVER
    SERVER --> PMISERV
    SERVER -->|"HYDU_create_proxy_list<br/>HYD_send_exec_info"| PROXY1
    SERVER -->|"control connection"| PROXY2
    
    PROXY1 -->|"fork/exec<br/>HYDU_create_process"| PROC1A
    PROXY1 --> PROC1B
    PROXY2 --> PROC2A  
    PROXY2 --> PROC2B
    
    PROC1A -.->|"PMI commands"| PROXY1
    PROC1B -.-> PROXY1
    PROC2A -.-> PROXY2
    PROC2B -.-> PROXY2
    
    PROXY1 -.->|"HYD_pmcd_hdr<br/>CMD_PMI"| PMISERV
    PROXY2 -.-> PMISERV
```

Sources: [src/pm/hydra/mpiexec/mpiexec.c:24-311](), [src/pm/hydra/proxy/pmip.c:65-210](), [src/pm/hydra/mpiexec/pmiserv_cb.c:270-471]()

### Process Management Data Structures

The core data structures represent the hierarchical organization of processes:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `HYD_server_info_s` | Global server state | `node_list`, `control_port`, `proxy callbacks` |
| `HYD_pg` | Process group | `proxy_list`, `pg_process_count`, `rankmap` |
| `HYD_proxy` | Node-level proxy | `node`, `exec_list`, `control_fd` |
| `pmip_pg` | Proxy's view of process group | `downstreams`, `global_process_count` |
| `pmip_downstream` | Individual process at proxy | `pid`, `pmi_fd`, `exit_status` |

Sources: [src/pm/hydra/mpiexec/hydra_server.h:55-88](), [src/pm/hydra/proxy/pmip.h:77-117](), [src/pm/hydra/proxy/pmip.h:44-59]()

## mpiexec Launcher

The `mpiexec` command serves as the primary entry point for launching MPI applications. It parses command-line arguments, sets up the execution environment, and coordinates the overall launch process.

### Launch Workflow

```mermaid
graph TD
    START["main()<br/>(mpiexec.c:24)"] 
    PARSE["HYD_uii_mpx_get_parameters<br/>(parse arguments)"]
    INIT_DEMUX["HYDT_dmx_init<br/>(demux engine)"]
    INIT_BSCI["HYDT_bsci_init<br/>(bootstrap)"]
    NODE_LIST["Query node list<br/>HYDT_bsci_query_node_list"]
    CREATE_PG["Create process groups<br/>PMISERV_pg_by_id(0)"]
    RANKMAP["HYDU_gen_rankmap<br/>(process placement)"]
    PROXY_LIST["HYDU_create_proxy_list<br/>(proxy allocation)"]
    LAUNCH["HYD_pmci_launch_procs<br/>(start proxies)"]
    WAIT["HYD_pmci_wait_for_completion<br/>(wait for exit)"]
    CLEANUP["HYD_pmci_finalize<br/>(cleanup)"]
    
    START --> PARSE
    PARSE --> INIT_DEMUX
    INIT_DEMUX --> INIT_BSCI
    INIT_BSCI --> NODE_LIST
    NODE_LIST --> CREATE_PG
    CREATE_PG --> RANKMAP
    RANKMAP --> PROXY_LIST
    PROXY_LIST --> LAUNCH
    LAUNCH --> WAIT
    WAIT --> CLEANUP
```

Sources: [src/pm/hydra/mpiexec/mpiexec.c:24-311](), [src/pm/hydra/mpiexec/get_parameters.c:31-180]()

The launcher performs several key initialization steps:

1. **Argument Parsing** - `HYD_uii_mpx_get_parameters` processes command-line options and configuration files
2. **Environment Setup** - Initializes demux engine (`HYDT_dmx_init`) and bootstrap system (`HYDT_bsci_init`)  
3. **Node Discovery** - Queries available compute nodes through the resource manager
4. **Process Mapping** - `HYDU_gen_rankmap` determines which processes run on which nodes
5. **Proxy Creation** - `HYDU_create_proxy_list` allocates proxy processes for each node

Sources: [src/pm/hydra/mpiexec/mpiexec.c:47-223]()

## Proxy Processes (pmip)

Proxy processes (`hydra_pmi_proxy`) act as intermediaries between the central process manager and user MPI processes. Each compute node typically runs one proxy that manages all local MPI processes.

### Proxy Architecture

```mermaid
graph TB
    subgraph "Proxy Process (pmip)"
        MAIN["main()<br/>(pmip.c:65)"]
        INIT["init_params<br/>signal handlers"]
        CONNECT["Connect upstream<br/>HYDU_sock_connect"]
        REGISTER["HYDT_dmx_register_fd<br/>(control callback)"]
        
        subgraph "Event Loop"
            DMX_WAIT["HYDT_dmx_wait_for_event<br/>(main loop)"]
            CONTROL_CB["HYD_pmcd_pmip_control_cmd_cb<br/>(upstream commands)"]
            PMI_CB["pmi_cb<br/>(downstream PMI)"]
            STDIO_CB["stdout_cb/stderr_cb<br/>(I/O forwarding)"]
        end
        
        LAUNCH["handle_launch_procs<br/>(start user processes)"]
        WAITPID["waitpid<br/>(process monitoring)"]
    end
    
    subgraph "Managed Processes"
        PROC1["User Process 1<br/>(MPI application)"]
        PROC2["User Process 2"]
    end
    
    MAIN --> INIT
    INIT --> CONNECT
    CONNECT --> REGISTER
    REGISTER --> DMX_WAIT
    
    DMX_WAIT --> CONTROL_CB
    DMX_WAIT --> PMI_CB
    DMX_WAIT --> STDIO_CB
    
    CONTROL_CB --> LAUNCH
    LAUNCH --> PROC1
    LAUNCH --> PROC2
    
    PROC1 -.->|"PMI commands"| PMI_CB
    PROC2 -.->|"stdout/stderr"| STDIO_CB
    
    DMX_WAIT --> WAITPID
```

Sources: [src/pm/hydra/proxy/pmip.c:65-210](), [src/pm/hydra/proxy/pmip_cb.c:477-562]()

### Process Launching at Proxy

When the proxy receives a `CMD_PROC_INFO` command, it follows this sequence:

1. **Parse Execution Info** - `parse_exec_params` extracts executable arguments and environment
2. **Topology Setup** - `HYDT_topo_set` configures process binding and mapping
3. **Process Creation** - `HYDU_create_process` forks and execs user processes
4. **PMI Setup** - Establishes PMI communication channels (sockets or ports)
5. **I/O Management** - Sets up stdout/stderr forwarding to the launcher

Sources: [src/pm/hydra/proxy/pmip_cb.c:573-598](), [src/pm/hydra/proxy/pmip_cb.c:741-1052]()

## Process Management Interface (PMI)

PMI provides the communication protocol between MPI processes and the process manager. It handles job startup information, key-value store operations, and coordination primitives like barriers.

### PMI Command Flow

```mermaid
graph LR
    subgraph "MPI Process"
        MPI_INIT["MPI_Init"]
        PMI_CLIENT["PMI Client<br/>(libpmi)"]
    end
    
    subgraph "Proxy (pmip)"
        PMI_HANDLE["handle_pmi_cmd<br/>(pmip_cb.c:105)"]
        PMI_FUNCS["fn_init, fn_put, fn_get<br/>fn_barrier_in<br/>(pmip_pmi.c)"]
        CACHE["Local KVS cache<br/>(pmip_kvs)"]
    end
    
    subgraph "Server (mpiexec)"
        PMI_SERVER["handle_pmi_cmd<br/>(pmiserv_cb.c:45)"]
        KVS_OPS["HYD_pmiserv_kvs_*<br/>(kvs operations)"]
        BARRIER["HYD_pmiserv_barrier<br/>(coordination)"]
    end
    
    MPI_INIT --> PMI_CLIENT
    PMI_CLIENT -->|"PMI wire protocol"| PMI_HANDLE
    PMI_HANDLE --> PMI_FUNCS
    PMI_FUNCS --> CACHE
    PMI_FUNCS -->|"forward upstream"| PMI_SERVER
    PMI_SERVER --> KVS_OPS
    PMI_SERVER --> BARRIER
    
    KVS_OPS -->|"PMI_RESPONSE"| PMI_FUNCS
    BARRIER -->|"barrier_out"| PMI_FUNCS
    PMI_FUNCS -->|"response"| PMI_CLIENT
```

Sources: [src/pm/hydra/proxy/pmip_cb.c:105-195](), [src/pm/hydra/proxy/pmip_pmi.c:207-853](), [src/pm/hydra/mpiexec/pmiserv_cb.c:45-114]()

### Key PMI Operations

| Operation | Proxy Handler | Server Handler | Purpose |
|-----------|---------------|----------------|---------|
| `PMI_Init` | `fn_init` | N/A | Process initialization |
| `PMI_Put` | `fn_put` | `HYD_pmiserv_kvs_put` | Store key-value pair |
| `PMI_Get` | `fn_get` | `HYD_pmiserv_kvs_get` | Retrieve value by key |
| `PMI_Barrier` | `fn_barrier_in` | `HYD_pmiserv_barrier` | Synchronization point |
| `PMI_Finalize` | `fn_finalize` | N/A | Process shutdown |

Sources: [src/pm/hydra/proxy/pmip_pmi.c:207-853](), [src/pm/hydra/mpiexec/pmiserv_kvs.c:31-350](), [src/pm/hydra/mpiexec/pmiserv_misc.c:15-145]()

The PMI layer implements a two-level caching strategy:
- **Proxy Level** - Caches frequently accessed values locally using `pmip_kvs` hash table
- **Server Level** - Maintains global key-value store in `HYD_pmcd_pmi_pg_scratch`

Sources: [src/pm/hydra/proxy/pmip_pmi.c:472-537](), [src/pm/hydra/mpiexec/pmiserv_utils.c:385-450]()

## Process Lifecycle Management

The system tracks process states from launch through termination, handling both normal exits and error conditions.

### Process State Tracking

```mermaid
graph TD
    LAUNCH["Process Launch<br/>HYDU_create_process"]
    REGISTER["Register with proxy<br/>pmip_downstream"]
    PMI_ACTIVE["PMI Active<br/>(pmi_fd_active=1)"]
    RUNNING["Running State<br/>(monitoring I/O)"]
    
    subgraph "Termination Paths"
        NORMAL["Normal Exit<br/>(PMI_Finalize)"]
        SIGNAL["Signal Death<br/>(SIGKILL, SIGTERM)"]
        CRASH["Abnormal Exit<br/>(segfault, etc)"]
    end
    
    CLEANUP["Process Cleanup<br/>waitpid()"]
    EXIT_STATUS["Exit Status Report<br/>CMD_EXIT_STATUS"]
    SERVER_CLEANUP["Server Cleanup<br/>cleanup_proxy"]
    
    LAUNCH --> REGISTER
    REGISTER --> PMI_ACTIVE
    PMI_ACTIVE --> RUNNING
    
    RUNNING --> NORMAL
    RUNNING --> SIGNAL  
    RUNNING --> CRASH
    
    NORMAL --> CLEANUP
    SIGNAL --> CLEANUP
    CRASH --> CLEANUP
    
    CLEANUP --> EXIT_STATUS
    EXIT_STATUS --> SERVER_CLEANUP
```

Sources: [src/pm/hydra/proxy/pmip.c:135-184](), [src/pm/hydra/proxy/pmip_cb.c:296-383](), [src/pm/hydra/mpiexec/pmiserv_cb.c:311-353]()

### Error Handling and Cleanup

The system implements automatic cleanup mechanisms when processes fail:

1. **Signal Propagation** - Failed processes trigger `PMIP_bcast_signal` to terminate peers
2. **Exit Status Collection** - Proxies collect exit codes via `waitpid` and report upstream  
3. **Resource Cleanup** - File descriptors and memory are cleaned up through `cleanup_proxy`
4. **Fault Tolerance** - Option for graceful degradation vs. immediate termination

Sources: [src/pm/hydra/proxy/pmip_cb.c:314-347](), [src/pm/hydra/mpiexec/pmiserv_cb.c:116-184](), [src/pm/hydra/proxy/pmip.c:135-184]()

## Communication Protocols

The process management system uses multiple communication channels and protocols for coordination.

### Control Protocol (mpiexec ↔ proxy)

The control protocol uses `HYD_pmcd_hdr` messages for management commands:

| Command | Direction | Purpose |
|---------|-----------|---------|
| `CMD_PROC_INFO` | Server → Proxy | Launch process information |
| `CMD_PID_LIST` | Proxy → Server | Report launched PIDs |
| `CMD_PMI` | Proxy → Server | Forward PMI command |
| `CMD_PMI_RESPONSE` | Server → Proxy | PMI command response |
| `CMD_EXIT_STATUS` | Proxy → Server | Process termination status |
| `CMD_STDIN/STDOUT/STDERR` | Bidirectional | I/O forwarding |

Sources: [src/pm/hydra/lib/pmiserv_common.h:29-45](), [src/pm/hydra/mpiexec/pmiserv_cb.c:270-471]()

### PMI Wire Protocol

PMI uses text-based protocols for process-to-proxy communication:
- **PMI-1**: `cmd=xxx attr1=val1 attr2=val2\n`
- **PMI-2**: `length cmd=xxx;attr1=val1;attr2=val2;`

The proxy parses these using `PMIU_cmd_parse` and routes them appropriately.

Sources: [src/pm/hydra/proxy/pmip_cb.c:197-256](), [src/pm/hydra/lib/pmiserv_common.c:41-75]()

---


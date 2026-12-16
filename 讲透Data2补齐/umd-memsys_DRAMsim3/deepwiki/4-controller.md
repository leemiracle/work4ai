<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 4 Controller · fetched 2026-11-22 -->

# Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller.cc](src/controller.cc)
- [src/controller.h](src/controller.h)

</details>



The Controller is a fundamental component of DRAMsim3 that manages memory transactions, converts them into DRAM commands, and orchestrates their execution. It acts as the decision-making center that enforces memory timing constraints, manages transaction queues, and implements memory access policies. For information about the Command Queue, which is used by the Controller to manage individual commands, see [Command Queue](#4.1).

## Overview

The Controller sits between the memory system interface and the physical DRAM devices. It receives memory transactions (reads and writes) from the processor, schedules them according to various policies, and issues the appropriate commands to the DRAM devices. The Controller also collects performance statistics and optionally interacts with thermal modeling components.

```mermaid
graph TD
    User["CPU/User Application"] --> MemSys["MemorySystem"]
    MemSys --> DRAMSys["DRAMSystem"]
    DRAMSys --> Controller["Controller"]
    
    Controller --> CmdQueue["CommandQueue"]
    Controller --> ChannelState["ChannelState"]
    Controller --> Refresh["Refresh"]
    Controller --> SimpleStats["SimpleStats"]
    
    CmdQueue --> BankState["BankState"]
    
    subgraph "Controller Internal Queues"
        TQ["Transaction Queues"]
        PQ["Pending Queues"]
        RQ["Return Queue"]
    end
    
    Controller --> TQ
    Controller --> PQ
    Controller --> RQ
    
    Controller -.-> ThermalCalc["ThermalCalculator (optional)"]
```

Sources: [src/controller.h:22-83](), [src/controller.cc:8-38]()

## Controller Components

The Controller manages several key components:

1. **Transaction Queues**: Buffers that store memory transactions from the CPU
2. **Command Queue**: Manages and schedules DRAM commands
3. **Channel State**: Tracks the state of memory channels, ranks, and banks
4. **Refresh Mechanism**: Handles memory refresh operations
5. **Statistics Collection**: Records performance metrics

### Transaction Queue Structure

```mermaid
classDiagram
    class Controller {
        -unified_queue_ : vector~Transaction~
        -read_queue_ : vector~Transaction~
        -write_buffer_ : vector~Transaction~
        -pending_rd_q_ : multimap~uint64_t, Transaction~
        -pending_wr_q_ : multimap~uint64_t, Transaction~
        -return_queue_ : vector~Transaction~
        +AddTransaction(Transaction) : bool
        +ReturnDoneTrans(uint64_t) : pair~uint64_t, int~
        -ScheduleTransaction() : void
    }
    
    class Transaction {
        +uint64_t addr
        +uint64_t added_cycle
        +uint64_t complete_cycle
        +bool is_write
    }
    
    Controller *-- Transaction : manages
```

Sources: [src/controller.h:54-65](), [src/controller.cc:161-195]()

## Controller Operation

The Controller operates on a cycle-by-cycle basis, processing transactions, issuing commands, and maintaining the state of the memory system.

### Main Control Flow

```mermaid
sequenceDiagram
    participant CPU as CPU/Application
    participant Controller as Controller
    participant CmdQueue as CommandQueue
    participant ChState as ChannelState
    participant Refresh as Refresh
    
    Note over Controller: Clock Tick Start
    Controller->>Refresh: ClockTick()
    Controller->>CmdQueue: GetCommandToIssue()
    CmdQueue-->>Controller: Command to Issue
    
    alt Command is Valid
        Controller->>Controller: IssueCommand(cmd)
        Controller->>ChState: UpdateTimingAndStates(cmd, clk_)
        Controller->>Controller: UpdateCommandStats(cmd)
    end
    
    Controller->>Controller: ScheduleTransaction()
    Controller->>CmdQueue: ClockTick()
    
    Note over Controller: Clock Tick End
    
    CPU->>Controller: AddTransaction(trans)
    Controller->>Controller: Add to appropriate queue
    
    alt Transaction Complete
        Controller-->>CPU: ReturnDoneTrans(clk)
    end
```

Sources: [src/controller.cc:65-149](), [src/controller.cc:197-227]()

### Transaction Processing Steps

1. **Transaction Acceptance**: The Controller checks if it can accept new transactions based on queue capacities ([src/controller.cc:151-159]())
2. **Transaction Queuing**: Transactions are added to the appropriate queue (read queue, write buffer, or unified queue) ([src/controller.cc:161-195]())
3. **Transaction Scheduling**: The Controller selects transactions to process and converts them to commands ([src/controller.cc:197-227]())
4. **Command Issuing**: Commands are issued to the memory system, updating timing constraints and states ([src/controller.cc:229-266]())
5. **Transaction Completion**: Completed transactions are returned to the CPU ([src/controller.cc:45-63]())

Sources: [src/controller.cc:45-266]()

## Row Buffer Management Policies

The Controller implements two row buffer management policies:

| Policy | Description | Implementation |
|--------|-------------|----------------|
| Open Page | Keeps row buffers open after access to exploit spatial locality | Uses READ/WRITE commands |
| Close Page | Automatically closes row buffers after access | Uses READ_PRECHARGE/WRITE_PRECHARGE commands |

The policy is configured during initialization based on the `row_buf_policy` parameter in the configuration file:

```cpp
row_buf_policy_(config.row_buf_policy == "CLOSE_PAGE"
                    ? RowBufPolicy::CLOSE_PAGE
                    : RowBufPolicy::OPEN_PAGE)
```

Sources: [src/controller.h:20](), [src/controller.cc:24-27](), [src/controller.cc:268-278]()

## Write Queue Management

The Controller implements a threshold-based policy for scheduling writes:

1. Normal mode prioritizes reads over writes
2. Write draining mode is triggered when:
   - Write buffer is full
   - Write buffer has > 8 entries and command queue is empty

During write draining mode, writes are processed until the write_draining_ counter reaches zero.

Sources: [src/controller.cc:197-227]()

## Refresh Handling

Memory refresh is a critical operation that maintains data integrity. The Controller:

1. Updates the refresh counter on each clock cycle
2. Checks if refresh is waiting and issues refresh commands when necessary
3. Tracks refresh command statistics

Sources: [src/controller.cc:65-72](), [src/controller.cc:307-345]()

## Self-Refresh Mode

The Controller can put memory ranks into self-refresh mode to save power when they're idle:

1. Tracks idle cycles for each rank
2. Enters self-refresh mode when a rank has been idle for longer than the configured threshold
3. Exits self-refresh mode when new commands arrive for that rank

Sources: [src/controller.cc:95-142]()

## Statistics Collection

The Controller collects various performance statistics, including:

| Statistic | Description |
|-----------|-------------|
| num_reads_done/num_writes_done | Completed read/write transactions |
| read_latency/write_latency | Average latency for read/write operations |
| num_read_cmds/num_write_cmds | Number of read/write commands issued |
| num_act_cmds/num_pre_cmds | Number of activate/precharge commands issued |
| num_ref_cmds | Number of refresh commands issued |
| num_read_row_hits/num_write_row_hits | Number of row buffer hits for reads/writes |
| sref_cycles | Cycles spent in self-refresh mode |
| all_bank_idle_cycles | Cycles when all banks in a rank are idle |
| rank_active_cycles | Cycles when a rank has active banks |

Sources: [src/controller.cc:282-304](), [src/controller.cc:306-345]()

## Thermal Modeling Interface

When built with thermal modeling support, the Controller interfaces with a ThermalCalculator to:

1. Track power consumption of commands
2. Update background energy consumption
3. Provide data for thermal analysis

Sources: [src/controller.cc:234-236](), [src/controller.cc:285-290](), [src/controller.cc:297-302]()

## Key Configuration Parameters

The Controller's behavior is influenced by several configuration parameters:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| unified_queue | Whether to use a unified queue for reads and writes | Queue structure |
| row_buf_policy | Row buffer management policy (OPEN_PAGE/CLOSE_PAGE) | Command generation |
| trans_queue_size | Size of transaction queues | Queue capacity |
| read_delay | Additional delay for read operations | Read latency |
| write_delay | Additional delay for write operations | Write latency |
| enable_self_refresh | Whether to enable self-refresh mode | Power management |
| sref_threshold | Idle cycles threshold for entering self-refresh | Power management |
| enable_hbm_dual_cmd | Whether to enable dual commands for HBM | Command issuing |

Sources: [src/controller.cc:14-35](), [src/controller.cc:112-142](), [src/controller.cc:83-93]()

## Controller Interface Methods

The Controller exposes several methods for interaction with other components:

| Method | Purpose |
|--------|---------|
| ClockTick() | Advances simulation by one cycle |
| WillAcceptTransaction() | Checks if a transaction can be accepted |
| AddTransaction() | Adds a new transaction to the queue |
| ReturnDoneTrans() | Returns completed transactions |
| QueueUsage() | Reports command queue usage |
| PrintEpochStats() | Outputs statistics for the current epoch |
| PrintFinalStats() | Outputs final simulation statistics |
| ResetStats() | Resets statistics counters |

Sources: [src/controller.h:30-38]()

---


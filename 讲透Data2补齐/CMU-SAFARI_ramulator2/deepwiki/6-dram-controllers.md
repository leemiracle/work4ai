<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 6 DRAM Controllers · fetched 2026-11-22 -->

# DRAM Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/controller/__init__.py](python/ramulator/controller/__init__.py)
- [python/ramulator/controller/generic_ddr.py](python/ramulator/controller/generic_ddr.py)

</details>



## Purpose and Scope

DRAM Controllers in Ramulator2 manage the flow of memory requests from the Memory System to DRAM devices. They implement scheduling policies, refresh management, row buffer policies, and command timing constraints. The controller sits between the Memory System and DRAM models in the hierarchy and serves as a critical component in determining system performance and behavior.

Ramulator2 features a highly modular controller architecture where the core logic is separated into specialized components (Schedulers, Refresh Managers, etc.) and extensible via a Plugin system.

This page provides a high-level overview of the controller architecture. For detailed information about specific implementations and subsystems, see the following child pages:

*   **[Generic DDR Controller](#6.1)**: Deep dive into the `GenericDDR` controller, focusing on the tick cycle, three-buffer hierarchy (active/priority/normal), and write watermarks.
*   **[HBM Controllers](#6.2)**: Explanation of `HBM12` and `HBM34` controllers, including pseudochannel management and dual-bus scheduling.
*   **[LPDDR5, LPDDR6, and GDDR7 Controllers](#6.3)**: Specialized controllers for mobile and graphics standards, handling WCK synchronization and protocol-specific scheduling.
*   **[BlockHammer & PRAC Controllers](#6.4)**: Details on specialized controllers for security and reliability, such as `BlockHammer` for RowHammer throttling and `PRAC` for probabilistic activation control.

## Interface Definition

The `IDRAMController` interface establishes the contract for all DRAM controller implementations. It inherits from `Clocked` to participate in the simulation's cycle-by-cycle execution.

```mermaid
classDiagram
    class IDRAMController {
        <<interface>>
        +IDRAM* m_dram
        +IScheduler* m_scheduler
        +IRefreshManager* m_refresh
        +IRowPolicy* m_rowpolicy
        +IAddrMapper* m_addrmapper
        +vector~IControllerPlugin*~ m_plugins
        +int m_channel_id
        +send(Request& req)* bool
        +priority_send(Request& req)* bool
        +tick()* void
    }
    
    note for IDRAMController "Defined in src/base/request.h and controller implementations"
```

Key members and methods:
*   `send(Request&)`: Enqueues a normal memory request into the controller's buffers [src/ramulator/controller/controller.h:43-43]().
*   `priority_send(Request&)`: Enqueues a high-priority request, often used by plugins to inject commands [src/ramulator/controller/controller.h:49-49]().
*   `tick()`: Advances the controller's state by one clock cycle, typically involving scheduling and command issuance [src/ramulator/controller/controller.h:55-55]().
*   **Sub-components**: The interface holds pointers to the DRAM device (`m_dram`), scheduler (`m_scheduler`), refresh manager (`m_refresh`), row policy (`m_rowpolicy`), and address mapper (`m_addrmapper`) [src/ramulator/controller/controller.h:26-31]().

Sources: [src/ramulator/controller/controller.h:22-57]()

## Controller Architecture

### Component Relationships

The controller acts as a central orchestrator, delegating specific logic to specialized sub-interfaces defined in the component system.

```mermaid
graph LR
    subgraph "IDRAMController [controller.h]"
        CTRL["Controller Implementation"]
    end

    CTRL --> SCHED["IScheduler [scheduler.h]"]
    CTRL --> REFRESH["IRefreshManager [refresh.h]"]
    CTRL --> ROWP["IRowPolicy [rowpolicy.h]"]
    CTRL --> DRAM["IDRAM [dram.h]"]
    CTRL --> ADDR["IAddrMapper [addr_mapper.h]"]
    CTRL --> PLUGINS["IControllerPlugin [plugin.h]"]

    SCHED -- "Decides next req" --> CTRL
    REFRESH -- "Triggers Ref" --> CTRL
    ROWP -- "Precharge decisions" --> CTRL
    CTRL -- "Issues Commands" --> DRAM
    PLUGINS -- "Observes/Injects" --> CTRL
```

Sources: [src/ramulator/controller/controller.h:26-34](), [python/ramulator/controller/generic_ddr.py:20-25]()

### Implementation Hierarchy

Ramulator2 provides several concrete implementations of the `IDRAMController` interface, tailored for different DRAM standards and research purposes:

| Python Class | C++ Implementation Class | Purpose |
| :--- | :--- | :--- |
| `GenericDDR` | `GenericDDRController` | Standard controller for DDR3/4/5 with R/W buffers. |
| `HBM12` / `HBM34` | `HBMController` | Specialized for HBM pseudochannels and dual-bus. |
| `LPDDR5` / `LPDDR6` | `LPDDRController` | Handles mobile-specific timings and WCK. |
| `BlockHammer` | `BlockHammerController` | Integrates BlockHammer RowHammer defense. |
| `PRAC` | `PRACController` | Implements Probabilistic Row Activation Control. |

Sources: [python/ramulator/controller/__init__.py:7-16](), [python/ramulator/controller/generic_ddr.py:13-14](), [python/ramulator/controller/hbm34.py:13-14]()

## Controller Subsystems

The controller's behavior is highly modular, defined by the following subsystems (detailed in [Controller Subsystems](#7)):

### Schedulers
Schedulers (implementing `IScheduler`) determine the priority of pending requests.
*   **FRFCFS**: First-Ready, First-Come-First-Served [python/ramulator/scheduler/frfcfs.py]().
*   **FRFCFS_RowHit**: Prioritizes row hits to maximize throughput [python/ramulator/scheduler/frfcfs_rowhit.py]().

### Refresh Managers
Refresh Managers (implementing `IRefreshManager`) handle the issuance of refresh commands.
*   **AllBankRefresh**: Refreshes all banks simultaneously.
*   **PerBankRefresh**: Refreshes banks individually to reduce blocking.

### Plugins
Plugins (implementing `IControllerPlugin`) allow for extensible logic without modifying the core controller code. They are used for telemetry and RowHammer defenses.
*   **Telemetry**: `CommandCounter`, `CmdTraceRecorder` [python/ramulator/controller_plugin/__init__.py]().
*   **Defenses**: `PARA`, `Graphene`, `AQUA`, `BlockHammer` [python/ramulator/controller_plugin/__init__.py]().

Sources: [python/ramulator/controller/generic_ddr.py:20-25](), [python/ramulator/controller_plugin/__init__.py:7-27]()

## Request Processing Flow

1.  **Arrival**: The Memory System calls `send()` to pass a `Request` to the controller [src/ramulator/controller/controller.h:43-43]().
2.  **Buffering**: The controller places the request in internal `ReqBuffer` structures (e.g., read, write, or priority buffers) [python/ramulator/controller/generic_ddr.py:17-19]().
3.  **Ticking**: Every cycle, the simulation calls `tick()`.
4.  **Scheduling**: The controller asks the `IScheduler` to pick the best request from the buffers.
5.  **Timing & Constraints**: The controller checks the `IDRAM` device state. If the command is ready according to timing constraints, it is issued.
6.  **Completion**: Upon finishing the DRAM transaction, the controller invokes the request's callback to notify the frontend.

For details on the internal state machine and cycle-by-cycle logic, see **[Generic DDR Controller](#6.1)**.

Sources: [src/ramulator/controller/controller.h:43-55](), [python/ramulator/controller/generic_ddr.py:13-25]()

---


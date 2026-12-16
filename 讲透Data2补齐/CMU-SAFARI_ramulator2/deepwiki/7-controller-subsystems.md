<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 7 Controller Subsystems · fetched 2026-11-22 -->

# Controller Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/addr_mapper/__init__.py](python/ramulator/addr_mapper/__init__.py)
- [python/ramulator/refresh_manager/__init__.py](python/ramulator/refresh_manager/__init__.py)
- [python/ramulator/row_policy/__init__.py](python/ramulator/row_policy/__init__.py)
- [python/ramulator/scheduler/__init__.py](python/ramulator/scheduler/__init__.py)

</details>



## Purpose and Scope

This document details the specialized subsystems that work with DRAM controllers in Ramulator 2. Controller subsystems are modular components that handle specific aspects of memory request management: **request scheduling**, **refresh management**, **row policy enforcement**, and **address mapping**. Each subsystem follows the interface/implementation pattern and is defined via the Python DSL, which transpiles to C++ components.

For information about the controllers themselves and their core responsibilities, see [DRAM Controllers](#6). For the plugin system that extends controller functionality, see [Plugin Architecture](#8). For DRAM device models and their internal structure, see [DRAM Models](#5).

Sources: [python/ramulator/scheduler/__init__.py:1-10](), [python/ramulator/refresh_manager/__init__.py:1-12](), [python/ramulator/row_policy/__init__.py:1-10](), [python/ramulator/addr_mapper/__init__.py:1-13]()

---

## Subsystem Architecture Overview

Controller subsystems operate as collaborating components within the DRAM controller's logic. The controller delegates specific decisions to each subsystem while maintaining overall control flow and command timing enforcement.

### Subsystem Interaction Diagram

```mermaid
graph TB
    subgraph "Controller Core"
        Controller["IDRAMController"]
        TickCycle["tick() cycle"]
        ReqBuffers["ReqBuffer<br/>(Read/Write/Priority)"]
    end
    
    subgraph "Subsystem Components"
        Scheduler["IScheduler<br/>get_best_request()"]
        RefreshMgr["IRefreshManager<br/>tick()"]
        RowPolicy["IRowPolicy<br/>get_precharge_request()"]
        AddrMapper["IAddrMapper<br/>apply()"]
    end
    
    subgraph "DRAM Model"
        DRAMDevice["IDRAM<br/>check_ready()<br/>issue_command()"]
    end
    
    subgraph "Configuration (Python DSL)"
        DSL["Config Scripts"]
        Factory["Factory::create()"]
    end
    
    DSL --> Factory
    Factory --> Scheduler
    Factory --> RefreshMgr
    Factory --> RowPolicy
    Factory --> AddrMapper
    
    Controller --> ReqBuffers
    Controller --> Scheduler
    Controller --> RefreshMgr
    Controller --> RowPolicy
    Controller --> AddrMapper
    
    TickCycle --> RefreshMgr
    TickCycle --> Scheduler
    Scheduler --> ReqBuffers
    TickCycle --> RowPolicy
    
    Controller --> DRAMDevice
    AddrMapper --> DRAMDevice
    
    Scheduler -.."selects from"..-> ReqBuffers
    RowPolicy -.."decides PRE"..-> ReqBuffers
    RefreshMgr -.."triggers REF"..-> Controller
```

Sources: [python/ramulator/scheduler/__init__.py:7-8](), [python/ramulator/refresh_manager/__init__.py:7-10](), [python/ramulator/row_policy/__init__.py:7-8](), [python/ramulator/addr_mapper/__init__.py:7-11]()

### Subsystem Responsibilities

| Subsystem | Interface | Purpose | Key Implementations |
|-----------|-----------|---------|-------------|
| **Scheduler** | `IScheduler` | Select which request to serve next from controller buffers | `FRFCFS`, `FRFCFSRowHit` |
| **Refresh Manager** | `IRefreshManager` | Enforce DRAM refresh timing and manage REF cycles | `AllBank`, `PerBank`, `HBM34PerBankRefresh` |
| **Row Policy** | `IRowPolicy` | Decide when to close (precharge) open rows | `Open`, `ClosedCAP` |
| **Address Mapper** | `IAddrMapper` | Translate physical addresses to DRAM hierarchy indices | `RoBaRaCoCh`, `ChRaBaRoCo`, `MOP4CLXOR` |

Sources: [python/ramulator/scheduler/__init__.py:7-8](), [python/ramulator/refresh_manager/__init__.py:7-10](), [python/ramulator/row_policy/__init__.py:7-8](), [python/ramulator/addr_mapper/__init__.py:7-11]()

---

## Request Schedulers

Request schedulers implement the `IScheduler` interface and determine the order in which pending requests are serviced. Schedulers examine the controller's `ReqBuffer` and select the "best" request according to their specific algorithm, typically prioritizing row-buffer hits and older requests.

For details, see [Request Schedulers](#7.1).

### Scheduler Implementations

| Implementation | File Path | Description |
|----------------|-----------|-------------|
| **FRFCFS** | [python/ramulator/scheduler/frfcfs.py:1-10]() | Standard First-Ready First-Come-First-Serve scheduling. |
| **FRFCFSRowHit** | [python/ramulator/scheduler/frfcfs_row_hit.py:1-10]() | Variation of FRFCFS with specific row-hit prioritization logic. |

Sources: [python/ramulator/scheduler/__init__.py:7-10]()

---

## Refresh Management

Refresh managers implement the `IRefreshManager` interface and ensure DRAM cells are periodically refreshed to maintain data integrity. They track refresh timing windows (e.g., $tREFI$) and signal when refresh commands must be issued, either across all banks or on a per-bank basis.

For details, see [Refresh Management](#7.2).

### Refresh Implementations

| Implementation | File Path | Logic |
|----------------|-----------|-------|
| **AllBank** | [python/ramulator/refresh_manager/all_bank.py:1-10]() | Refreshes all banks in a rank simultaneously. |
| **PerBank** | [python/ramulator/refresh_manager/per_bank.py:1-10]() | Refreshes individual banks to reduce blocking time. |
| **HBM34PerBankRefresh** | [python/ramulator/refresh_manager/hbm34_per_bank_refresh.py:1-10]() | Specialized per-bank refresh for HBM3/4 standards. |
| **NoRefresh** | [python/ramulator/refresh_manager/no_refresh.py:1-10]() | Disables refresh (useful for specific studies). |

Sources: [python/ramulator/refresh_manager/__init__.py:7-12]()

---

## Row Policies

Row policies implement the `IRowPolicy` interface and determine when to close (precharge) open rows in DRAM banks. This significantly affects row buffer hit rates and overall memory performance.

For details, see [Row Policies & Address Mapping](#7.3).

### Row Policy Implementations

| Implementation | File Path | Logic |
|----------------|-----------|-------|
| **Open** | [python/ramulator/row_policy/open.py:1-10]() | Keeps a row open until a conflict occurs. |
| **ClosedCAP** | [python/ramulator/row_policy/closed_cap.py:1-10]() | Closes the row after a request is serviced (Closed-page policy). |

Sources: [python/ramulator/row_policy/__init__.py:7-10]()

---

## Address Mapping

Address mappers implement the `IAddrMapper` interface and translate physical memory addresses into DRAM hierarchy levels (channel, rank, bank group, bank, row, column). The mapping scheme determines how physical address bits are assigned to these components, which is critical for balancing bank-level parallelism against row-buffer locality.

For details, see [Row Policies & Address Mapping](#7.3).

### Address Mapping Schemes

| Implementation | File Path | Mapping Scheme |
|----------------|-----------|----------------|
| **RoBaRaCoCh** | [python/ramulator/addr_mapper/ro_ba_ra_co_ch.py:1-10]() | Row-Bank-Rank-Column-Channel. |
| **ChRaBaRoCo** | [python/ramulator/addr_mapper/ch_ra_ba_ro_co.py:1-10]() | Channel-Rank-Bank-Row-Column. |
| **MOP4CLXOR** | [python/ramulator/addr_mapper/mop4_clxor.py:1-10]() | XOR-based mapping for improved distribution. |
| **RITAddrMapper** | [python/ramulator/addr_mapper/rit_addr_mapper.py:1-10]() | Row Indirection Table based mapping. |
| **PassThrough** | [python/ramulator/addr_mapper/pass_through_addr_mapper.py:1-10]() | No translation (direct mapping). |

Sources: [python/ramulator/addr_mapper/__init__.py:7-13]()

---

## Subsystem Configuration

All controller subsystems are configured through the Python DSL and instantiated in C++ via the factory pattern. This allows swapping scheduling algorithms or address mapping schemes without modifying the controller's core logic.

### Example DSL Configuration

```python
# Example snippet from a configuration script
def my_controller():
    return ramulator.GenericDDR(
        scheduler = ramulator.FRFCFS(),
        refresh_manager = ramulator.AllBank(),
        row_policy = ramulator.Open(),
        addr_mapper = ramulator.RoBaRaCoCh()
    )
```

Sources: [python/ramulator/scheduler/__init__.py:4-5](), [python/ramulator/addr_mapper/__init__.py:4-5]()

---


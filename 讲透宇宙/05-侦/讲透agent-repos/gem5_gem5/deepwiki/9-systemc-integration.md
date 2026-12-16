<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 9 SystemC Integration · fetched 2026-11-19 -->

# SystemC Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/systemc/core/SConscript](src/systemc/core/SConscript)
- [src/systemc/core/event.cc](src/systemc/core/event.cc)
- [src/systemc/core/event.hh](src/systemc/core/event.hh)
- [src/systemc/core/kernel.cc](src/systemc/core/kernel.cc)
- [src/systemc/core/kernel.hh](src/systemc/core/kernel.hh)
- [src/systemc/core/module.cc](src/systemc/core/module.cc)
- [src/systemc/core/module.hh](src/systemc/core/module.hh)
- [src/systemc/core/object.cc](src/systemc/core/object.cc)
- [src/systemc/core/object.hh](src/systemc/core/object.hh)
- [src/systemc/core/port.cc](src/systemc/core/port.cc)
- [src/systemc/core/port.hh](src/systemc/core/port.hh)
- [src/systemc/core/process.cc](src/systemc/core/process.cc)
- [src/systemc/core/process.hh](src/systemc/core/process.hh)
- [src/systemc/core/process_types.hh](src/systemc/core/process_types.hh)
- [src/systemc/core/sc_event.cc](src/systemc/core/sc_event.cc)
- [src/systemc/core/sc_interface.cc](src/systemc/core/sc_interface.cc)
- [src/systemc/core/sc_main.cc](src/systemc/core/sc_main.cc)
- [src/systemc/core/sc_module.cc](src/systemc/core/sc_module.cc)
- [src/systemc/core/sc_sensitive.cc](src/systemc/core/sc_sensitive.cc)
- [src/systemc/core/sc_spawn.cc](src/systemc/core/sc_spawn.cc)
- [src/systemc/core/scheduler.cc](src/systemc/core/scheduler.cc)
- [src/systemc/core/scheduler.hh](src/systemc/core/scheduler.hh)
- [src/systemc/core/sensitivity.cc](src/systemc/core/sensitivity.cc)
- [src/systemc/core/sensitivity.hh](src/systemc/core/sensitivity.hh)
- [src/systemc/ext/core/sc_event.hh](src/systemc/ext/core/sc_event.hh)
- [src/systemc/ext/core/sc_interface.hh](src/systemc/ext/core/sc_interface.hh)
- [src/systemc/ext/core/sc_module.hh](src/systemc/ext/core/sc_module.hh)
- [src/systemc/ext/core/sc_sensitive.hh](src/systemc/ext/core/sc_sensitive.hh)
- [src/systemc/ext/core/sc_spawn.hh](src/systemc/ext/core/sc_spawn.hh)
- [src/systemc/tests/systemc/communication/sc_port_policy/test03/expected_returncode](src/systemc/tests/systemc/communication/sc_port_policy/test03/expected_returncode)
- [src/systemc/tests/systemc/communication/sc_port_policy/test04/expected_returncode](src/systemc/tests/systemc/communication/sc_port_policy/test04/expected_returncode)

</details>



gem5 provides a comprehensive integration with the SystemC standard, allowing users to run standard SystemC models, modules, and TLM (Transaction Level Modeling) components within the gem5 environment. This integration is not a simple wrapper but a re-implementation of the SystemC kernel and scheduler that runs directly on gem5's event queue, ensuring cycle-accurate synchronization between the two domains.

## Architecture Overview

The integration is built around a custom implementation of the SystemC kernel (`sc_gem5::Kernel`) and a specialized scheduler (`sc_gem5::Scheduler`). Instead of running a separate SystemC engine alongside gem5, gem5 maps SystemC events and processes directly onto its native `gem5::EventQueue`.

### SystemC-to-Code Mapping

The following diagram illustrates how SystemC architectural concepts map to specific classes and entities within the gem5 source tree.

**SystemC to gem5 Entity Mapping**
```mermaid
graph TD
    subgraph "SystemC Concept"
        SC_MOD["sc_module"]
        SC_PROC["sc_process (Method/Thread)"]
        SC_EV["sc_event"]
        SC_SCHED["SystemC Scheduler"]
    end

    subgraph "gem5 Implementation Space"
        G5_MOD["sc_gem5::Module"]
        G5_PROC["sc_gem5::Process"]
        G5_EV["sc_gem5::Event"]
        G5_SCHED["sc_gem5::Scheduler"]
        G5_EQ["gem5::EventQueue"]
    end

    SC_MOD -->|implemented by| G5_MOD
    SC_PROC -->|implemented by| G5_PROC
    SC_EV -->|implemented by| G5_EV
    SC_SCHED -->|mapped to| G5_SCHED
    G5_SCHED -->|schedules on| G5_EQ

    style SC_MOD stroke-dasharray: 5 5
    style SC_PROC stroke-dasharray: 5 5
    style SC_EV stroke-dasharray: 5 5
```
Sources: [src/systemc/core/kernel.hh:57-63](), [src/systemc/core/scheduler.hh:48-55](), [src/systemc/core/module.hh:44-50](), [src/systemc/core/process.hh:62-63]()

## Core Kernel and Scheduler

The `sc_gem5::Scheduler` manages the standard SystemC simulation phases: Initialization, Delta Cycles (Evaluate, Update, Delta Notification), and Timed Notifications. It uses gem5 events like `readyEvent`, `pauseEvent`, and `stopEvent` to drive these phases [src/systemc/core/scheduler.cc:46-56]().

Key characteristics of the scheduler:
*   **Event Integration**: SystemC timed notifications are handled by `TimeSlot` objects, which are derived from `gem5::Event` [src/systemc/core/scheduler.hh:152-156]().
*   **Process Management**: Supports `SC_METHOD_PROC_`, `SC_THREAD_PROC_`, and `SC_CTHREAD_PROC_` [src/systemc/core/sc_module.cc:53-97](). These are implemented by `sc_gem5::Method`, `sc_gem5::Thread`, and `sc_gem5::CThread` classes, respectively, all inheriting from `sc_gem5::Process` [src/systemc/core/process_types.hh]().
*   **Fiber-based Threads**: SystemC threads use gem5's `Fiber` mechanism to yield and resume execution [src/systemc/core/scheduler.cc:160-172]().

For details, see [SystemC Core and Scheduler](#9.1).

## TLM Bridge

The TLM Bridge enables communication between gem5's native memory system (using `gem5::Packet`) and SystemC TLM 2.0 components (using `tlm::tlm_generic_payload`). It provides two primary bridge components:

1.  **TlmToGem5Bridge**: Converts TLM transactions into gem5 packets to access gem5 memory or devices [src/systemc/tlm_bridge/tlm_to_gem5.cc:109-126]().
2.  **Gem5ToTlmBridge**: Converts gem5 packets into TLM payloads for consumption by SystemC models [src/systemc/tlm_bridge/gem5_to_tlm.cc:130-151]().

**Transaction Conversion Flow**
```mermaid
sequenceDiagram
    participant SC as "SystemC Model"
    participant T2G as "TlmToGem5Bridge"
    participant G5 as "gem5 Memory System"

    SC->>T2G: "b_transport(tlm_generic_payload)"
    Note over T2G: "payload2packet()"
    T2G->>G5: "sendTimingReq(PacketPtr)"
    G5-->>T2G: "recvTimingResp(PacketPtr)"
    Note over T2G: "update payload status"
    T2G-->>SC: "return"
```
Sources: [src/systemc/tlm_bridge/tlm_to_gem5.cc:109-171](), [src/systemc/tlm_bridge/gem5_to_tlm.cc:130-180]()

For details, see [TLM Bridge](#9.2).

## Co-simulation Capabilities

gem5's SystemC integration allows for hybrid simulation environments:
*   **Modular Integration**: SystemC modules can be instantiated as gem5 `SimObject`s via the `SystemC_ScModule` class [src/systemc/core/SConscript:31-32](). The `sc_core::sc_module` class in gem5 is extended with a `gem5_getPort` method to interact with gem5's port system [src/systemc/ext/core/sc_module.hh:105-106]().
*   **Standard Compatibility**: Supports the standard `sc_main` entry point and command-line arguments via `sc_argc()` and `sc_argv()` [src/systemc/core/sc_main.cc:47-57]().
*   **Synchronization**: The simulation status is tracked through `sc_core::sc_status`, ranging from `SC_ELABORATION` to `SC_STOPPED`, ensuring both gem5 and SystemC stay in sync during lifecycle transitions [src/systemc/core/kernel.cc:143-169](). The `sc_get_status()` function provides the current SystemC simulation status [src/systemc/core/sc_main.cc:171-175]().

### Key Integration Classes

| Class | File | Role |
| :--- | :--- | :--- |
| `sc_gem5::Kernel` | [src/systemc/core/kernel.hh:57-63]() | Manages the simulation lifecycle and gem5 SimObject integration. |
| `sc_gem5::Scheduler` | [src/systemc/core/scheduler.hh:147-150]() | Implements the SystemC delta-cycle and timing semantics. |
| `sc_gem5::Process` | [src/systemc/core/process.hh:62-63]() | Base class for SystemC methods and threads. |
| `sc_gem5::Event` | [src/systemc/core/event.hh:81-83]() | Implements SystemC event notification and sensitivity. |

Sources: [src/systemc/core/kernel.cc:57-63](), [src/systemc/core/scheduler.cc:46-56](), [src/systemc/core/process.cc:66-74](), [src/systemc/core/event.cc:81-90]()

---


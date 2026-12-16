<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · extra page Supervisor Calls & Scheduling · fetched 2026-11-16 -->

# Supervisor Calls & Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/kernel/mod.rs](crates/zakuro-core/src/kernel/mod.rs)
- [crates/zakuro-core/src/kernel/svc.rs](crates/zakuro-core/src/kernel/svc.rs)
- [crates/zakuro-core/src/kernel/sync.rs](crates/zakuro-core/src/kernel/sync.rs)
- [crates/zakuro-core/src/kernel/thread.rs](crates/zakuro-core/src/kernel/thread.rs)

</details>



## Purpose & Scope
This page documents the High-Level Emulation (HLE) kernel's supervisor call (`svc`) dispatch mechanism and thread scheduling subsystem in Zakuro. It covers how ARM guest supervisor calls are intercepted and routed, the lifecycle and representation of thread contexts and states, priority management, and the starvation relief mechanism designed to prevent thread lockouts.

Sources:
- `crates/zakuro-core/src/kernel/svc.rs:1-109`
- `crates/zakuro-core/src/kernel/mod.rs:1-74`
- `crates/zakuro-core/src/kernel/thread.rs:1-142`

---

## 1. Supervisor Call Dispatch (`svc::dispatch`)

When the guest CPU executes an SVC instruction, control transfers to the HLE kernel. The entry point for processing supervisor calls is `svc::dispatch`, which extracts the SVC number from the instruction and inspects the CPU registers (`r0`-`r3`) for arguments.

### Dispatch Flow

```mermaid
graph TD
    A["Cpu::step"] --> B["svc::dispatch(system, number)"]
    B --> C{{"match number"}}
    C -->|"0x01"| D["control_memory(system)"]
    C -->|"0x08"| E["create_thread(system)"]
    C -->|"0x24"| F["wait_synchronization1(system)"]
    C -->|"0x32"| G["send_sync_request(system)"]
    C -->|"Other / Unimplemented"| H["Log warning & set errors::UNIMPLEMENTED"]
    
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: SVC dispatch execution path mapping guest traps to internal kernel handlers.*

Sources:
- `crates/zakuro-core/src/kernel/svc.rs:33-109`

The `dispatch` function logs trace information if tracing is enabled, displaying the current thread name, syscall number, and registers `r0` through `r3` along with the link register (`lr`) and program counter (`pc`) [crates/zakuro-core/src/kernel/svc.rs:35-49](). Unimplemented or unknown SVC numbers populate `system.unimplemented_svcs` and return `errors::UNIMPLEMENTED.0` via `r0` [crates/zakuro-core/src/kernel/svc.rs:96-107()`.

Sources:
- `crates/zakuro-core/src/kernel/svc.rs:33-109`

---

## 2. Thread States & Context Switching

Threads in Zakuro encapsulate both their scheduling metadata and their complete ARM CPU register state. A context switch requires saving the outgoing thread's registers, program status registers, VFP co-processor state, and Thread Local Storage (TLS) pointer, then restoring the incoming thread's state.

### Thread Status and Lifecycle

Threads can reside in one of several states defined by `ThreadStatus`:

```mermaid
graph TD
    Dormant["ThreadStatus::Dormant"] --> Ready["ThreadStatus::Ready"]
    Ready --> Running["ThreadStatus::Running"]
    Running --> Ready["Ready (Preempted)"]
    Running --> Blocked["ThreadStatus::is_blocked() <br/>(Sleeping / WaitSync / WaitArbiter)"]
    Blocked --> Ready["Ready (Signaled / TimedOut)"]
    Running --> Dead["ThreadStatus::Dead"]
    
    style Dormant fill:#fff,stroke:#000,stroke-width:1px
    style Ready fill:#fff,stroke:#000,stroke-width:1px
    style Running fill:#fff,stroke:#000,stroke-width:1px
    style Blocked fill:#fff,stroke:#000,stroke-width:1px
    style Dead fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Thread state machine transitions governed by the scheduler and sync primitives.*

Sources:
- `crates/zakuro-core/src/kernel/thread.rs:86-108`

### Context Management (`ThreadContext`)

The `ThreadContext` struct stores the complete register set, CPSR, VFP registers, and the CP15 TLS pointer (`thread_id_ro`) [crates/zakuro-core/src/kernel/thread.rs:25-34](). 
- `ThreadContext::save_from(&mut self, cpu: &Cpu)` copies active execution state from the `Cpu` instance [crates/zakuro-core/src/kernel/thread.rs:62-69]().
- `ThreadContext::restore_to(&self, cpu: &mut Cpu)` writes saved registers back into the `Cpu`, clearing any exclusive monitor reservations (`cpu.exclusive_addr = None`) [crates/zakuro-core/src/kernel/thread.rs:70-80]().

Sources:
- `crates/zakuro-core/src/kernel/thread.rs:25-81`

---

## 3. Priorities & Starvation Relief

Threads are prioritized numerically, where `0` represents the highest priority and `LOWEST_PRIORITY` (`0x3F`) represents the lowest priority [crates/zakuro-core/src/kernel/mod.rs:18-19]().

### Starvation Prevention
To prevent high-priority threads from permanently starving lower-priority background tasks, Zakuro implements a tick-based relief mechanism. 
- `STARVATION_TICKS` is defined as 4 frames worth of CPU cycles (`4 * crate::CYCLES_PER_FRAME`) [crates/zakuro-core/src/kernel/mod.rs:21-23]().
- The `Kernel` struct tracks a `relief` boolean flag that toggles to hand execution slices to lower-priority threads when a high-priority thread runs uninterrupted beyond the threshold [crates/zakuro-core/src/kernel/mod.rs:58-60]().
- `reschedule_pending` and `all_blocked` flags coordinate whether the system loop needs to invoke the scheduler or enter an idle wait state instead of spinning [crates/zakuro-core/src/kernel/mod.rs:52-57]().

Sources:
- `crates/zakuro-core/src/kernel/mod.rs:18-60`

---


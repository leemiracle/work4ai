<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 9 Fork Pools and AI Workload Orchestration · fetched 2026-11-16 -->

# Fork Pools and AI Workload Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/admission.rs](src/api/admission.rs)
- [src/api/errors.rs](src/api/errors.rs)
- [src/api/handlers/files.rs](src/api/handlers/files.rs)
- [src/api/handlers/pools.rs](src/api/handlers/pools.rs)
- [src/api/handlers/rollouts.rs](src/api/handlers/rollouts.rs)
- [src/api/pool_controller.rs](src/api/pool_controller.rs)
- [src/api/rollout.rs](src/api/rollout.rs)
- [src/db.rs](src/db.rs)
- [src/pool.rs](src/pool.rs)

</details>



The purpose of this section is to provide a high-level overview of the fork pool and AI workload orchestration system in `smolvm`, designed for high-density, low-latency AI serving and fine-tuning. By maintaining a pool of "held" microVMs parked at an execution checkpoint (the **forkpoint**), `smolvm` enables sub-second cold starts for GPU-accelerated environments. 

This orchestration layer coordinates background reconciliation, telemetry-aware admission control, and a framework-neutral rollout engine for managing LoRA adapters across fused backends.

For deep technical details, refer to the child pages:
- [Fork Pool Lifecycle and Admission Control](#9.1) — Pool records, controller reconciliation loop, lease state machine, VRAM/CPU samplers, heartbeat/TTL, idempotency.
- [Rollout Engine and vLLM Integration](#9.2) — Rollout control plane: executors, policy publishing, cohort batching, guest_rollout auth, device handoff, Python SDK.
- [GPU Fine-Tuning Benchmarks and Demo](#9.3) — demo/ and bench/ directories: fork-pool QLoRA benchmark harness, measured results, VRAM density, reproducibility.

---

### System Architecture

The orchestration architecture bridges static VM images and dynamic AI serving requirements using a "Golden VM" model. A template VM is booted, initialized with model weights, and used to rapidly spawn identical clones leased to clients.

```mermaid
graph TD
    subgraph "Control Plane Code"
        FPC["ForkPoolController (src/api/pool_controller.rs)"]
        AS["ApiState (src/api/state.rs)"]
        DB["SmolvmDb (src/db.rs)"]
        AC["NvmlSampler (src/api/admission.rs)"]
    end

    subgraph "Pool Runtime"
        Golden["GoldenVM (src/pool.rs)"]
        Worker1["ReadyWorker (src/pool.rs)"]
        Lease1["ActiveLease (src/pool.rs)"]
    end

    FPC -->|"reconcile_once"| DB
    FPC -->|"spawn_blocking"| Golden
    AS -->|"acquire_fork_lease"| FPC
    AC -->|"admission_sample"| AS
    
    Golden -.->|"copy-on-write fork"| Worker1
    Worker1 -.->|"release_held_fork"| Lease1

    linkStyle 0,1,2,3 stroke-width:2px;
```
**Sources:** [src/api/pool_controller.rs:70-82](), [src/pool.rs:9-43](), [src/db.rs:38-57]()

---

### Key Subsystems

#### 1. Fork Pool Lifecycle and Admission Control
The `ForkPoolController` maintains a target count of `Ready` workers by tracking `ForkPoolRecord` and `ForkPoolSlotRecord` table states in SQLite [src/api/pool_controller.rs:69-82](). It evaluates pools on a 1-second interval, bounded by `MAX_CONCURRENT_POOL_BOOTS` to prevent host resource exhaustion [src/api/pool_controller.rs:12-19](). 

Admission control gates new leases using real-time host telemetry. The `NvmlSampler` tracks VRAM usage, while the `HostCpuSampler` observes CPU saturation [src/api/pool_controller.rs:78-79](). Automatic admission dynamically adjusts active-lease limits to maximize workload throughput safely [src/api/admission.rs:111-131]().

For details, see [Fork Pool Lifecycle and Admission Control](#9.1).
**Sources:** [src/api/pool_controller.rs:12-19](), [src/api/admission.rs:111-131](), [src/pool.rs:9-43]()

#### 2. Rollout Engine and vLLM Integration
The Rollout Engine serves as a framework-neutral control plane for multi-policy AI serving. It handles `CreateRolloutExecutorRequest` registrations (such as vLLM backends) and provides APIs to publish immutable LoRA adapters [src/api/rollout.rs:49-75](). 

Device-resident LoRA handoff permits fine-tuning workers to publish adapters straight from GPU memory into serving backends without intermediate disk staging [src/api/rollout.rs:131-143](). The Python SDK interacts with these endpoints by resolving lease credentials and managing stream transport [src/api/handlers/rollouts.rs:143-179]().

For details, see [Rollout Engine and vLLM Integration](#9.2).
**Sources:** [src/api/rollout.rs:49-143](), [src/api/handlers/rollouts.rs:143-179]()

#### 3. GPU Fine-Tuning Benchmarks and Demo
Performance characteristics of the fork-pool model are validated using benchmarking harnesses in the repository. These tools measure memory savings, boot latencies, and token throughput across specialized hardware targets [src/api/admission.rs:27-38]().

For details, see [GPU Fine-Tuning Benchmarks and Demo](#9.3).
**Sources:** [src/api/admission.rs:27-38](), [src/pool.rs:30-41]()

---

### Data Entities and Code Mapping

The following diagram maps high-level orchestration components to their concrete Rust struct definitions and database records.

```mermaid
classDiagram
    class ForkPoolRecord {
        +String name
        +String golden
        +u32 desired_ready
        +bool auto_admission
        +Option~u32~ cuda_device_ordinal
    }
    class ForkPoolSlotRecord {
        +String machine_name
        +ForkPoolSlotState state
        +Option~String~ lease_id
    }
    class ForkLeaseRecord {
        +String id
        +ForkLeaseState state
        +Vec~String, String~ assignment
    }
    class RolloutExecutorInfo {
        +String name
        +String backend
        +u32 active_requests
    }
    
    ForkPoolRecord "1" -- "*" ForkPoolSlotRecord : "owns (src/pool.rs)"
    ForkPoolSlotRecord "1" -- "0..1" ForkLeaseRecord : "claimed_by (src/pool.rs)"
    ForkLeaseRecord "*" -- "1" RolloutExecutorInfo : "routes_to (src/api/rollout.rs)"
```
**Sources:** [src/pool.rs:9-43](), [src/pool.rs:110-126](), [src/pool.rs:161-177](), [src/api/rollout.rs:78-111]()

---

### Summary Table: Pool Operations

| Operation | Code Symbol | Description |
| :--- | :--- | :--- |
| **Create Pool** | `create_pool` | Initializes `ForkPoolRecord` and sets up the `ForkPoolController`. |
| **Acquire Lease** | `acquire_fork_lease` | Atomically transitions a `Ready` slot to `Activating`. |
| **Heartbeat** | `heartbeat_lease` | Extends TTL in `ForkLeaseRecord`. |
| **Publish Policy** | `publish_policy` | Registers a LoRA adapter with a `RolloutExecutor`. |
| **Generate** | `generate` | Submits prompts to the rollout engine for inference execution. |

**Sources:** [src/api/handlers/pools.rs:18-24](), [src/api/handlers/rollouts.rs:130-141](), [src/db.rs:38-57]()

---


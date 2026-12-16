<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · extra page Multi-Branch Anomaly Investigation · fetched 2026-11-16 -->

# Multi-Branch Anomaly Investigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/pause-window/PROBE-multi-branch-anomaly.md](bench/pause-window/PROBE-multi-branch-anomaly.md)
- [bench/pause-window/RESULTS-v0.3.md](bench/pause-window/RESULTS-v0.3.md)
- [bench/pause-window/probe-bpftrace-fc.sh](bench/pause-window/probe-bpftrace-fc.sh)
- [bench/pause-window/probe-futex-trace.sh](bench/pause-window/probe-futex-trace.sh)
- [bench/pause-window/probe-multi-branch-strace.sh](bench/pause-window/probe-multi-branch-strace.sh)
- [bench/pause-window/probe-offcpu.sh](bench/pause-window/probe-offcpu.sh)
- [bench/pause-window/probe-perf-flamegraph.sh](bench/pause-window/probe-perf-flamegraph.sh)
- [bench/pause-window/probe-perf-hybrid.sh](bench/pause-window/probe-perf-hybrid.sh)
- [bench/pause-window/probe-syscall-poll.sh](bench/pause-window/probe-syscall-poll.sh)

</details>



## Purpose and Scope

This page documents the technical investigation and root-cause attribution of the multi-branch pause growth anomaly (tracked in issue #146) encountered during consecutive Firecracker diff-snapshot branch operations in Sandstorm. It details the five-round forensic probe conducted between May 20 and May 23, 2026, the diagnostic script suite (`strace`, `perf`, `bpftrace`, off-CPU tracing), and the ultimate resolution shipped in v0.3.4 (commit `e06285f`, PR #152) involving ext4 delayed-allocation behavior and `posix_fallocate` [bench/pause-window/PROBE-multi-branch-anomaly.md:1-10]().

---

## 1. Anomaly Overview & Symptoms

When executing consecutive `diff: true` branch operations from a running source sandbox (e.g., using the `coding-agent-fork-prewarm-v1` image), benchmark runners observed a sharp latency degradation. While the initial branches (BRANCH 1–2) completed with pause windows around 188–397 ms, later branches (BRANCH 6–10) exhibited a severe jump to 850–1500 ms [bench/pause-window/PROBE-multi-branch-anomaly.md:48-65]().

The anomaly manifested across consecutive trials as shown in the raw summary metrics:

```
branch_idx,pause_ms,diff_ms,diff_physical_bytes,strace_calls
1,351,349,1867776,1078
2,188,187,389120,709
3,248,246,798720,861
4,582,580,434176,732
5,397,395,417792,734
6,856,854,389120,717
7,972,970,425984,734
```

Sources: [bench/pause-window/PROBE-multi-branch-anomaly.md:45-60]()

---

## 2. The Five-Round Investigative Probe

The investigation proceeded through five distinct diagnostic rounds to isolate whether the wall-time inflation stemmed from I/O bottlenecks, kernel scheduling, syscall count growth, or user-space CPU consumption.

```mermaid
graph TD
    A["InitialHypothesis: UserSpaceCpu"] -->|Round1: strace -c| B["Finding: Syscall Time < 2% of Wall"]
    B -->|Round2: 199Hz ustack profiling| C["Finding: Few On-CPU Samples in FC"]
    C -->|Round3: off-CPU sched_switch| D["Finding: FC is 99.7% Off-CPU in Kernel Sleep"]
    D -->|Round4: futex & syscall poll| E["Finding: Blocked in ext4 Writeback / Block Allocation"]
    E -->|Round5: Root Cause Confirmed| F["Resolution: posix_fallocate Fix v0.3.4"]

    subgraph CodeSpace ["Diagnostic Tooling & Subsystems"]
        G["probe-multi-branch-strace.sh"]
        H["probe-bpftrace-fc.sh"]
        I["probe-offcpu.sh"]
        J["probe-futex-trace.sh"]
        K["probe-syscall-poll.sh"]
    end

    G -.-> A
    H -.-> C
    I -.-> D
    J -.-> E
    K -.-> E
```
Sources: [bench/pause-window/PROBE-multi-branch-anomaly.md:1-170](), [bench/pause-window/probe-multi-branch-strace.sh:1-89](), [bench/pause-window/probe-bpftrace-fc.sh:1-94](), [bench/pause-window/probe-offcpu.sh:1-111](), [bench/pause-window/probe-futex-trace.sh:1-120](), [bench/pause-window/probe-syscall-poll.sh:1-104]()

### Round 1: Syscall and Data Volume Attribution
Using whole-process `strace -c` aggregation across sequential branches, researchers established that total system call counts remained tightly bounded (709–1078 calls per branch) and total time spent in kernel syscalls accounted for at most ~2% (3–10 ms) of the total wall clock time (188–972 ms) [bench/pause-window/PROBE-multi-branch-anomaly.md:79-88](). Furthermore, `diff_physical_bytes` actually *shrunk* in later slower branches (300–700 KB) compared to BRANCH 1 (1.8 MB), ruling out data volume growth [bench/pause-window/PROBE-multi-branch-anomaly.md:81-83]().

### Rounds 2 & 3: Moving Beyond On-CPU Blindness
Initial user-space profiling (`probe-bpftrace-fc.sh` sampling at 199 Hz and `probe-perf-flamegraph.sh`) yielded surprisingly sparse sample counts inside the Firecracker process [bench/pause-window/probe-bpftrace-fc.sh:1-94](), [bench/pause-window/probe-perf-flamegraph.sh:1-95](). Introducing `probe-offcpu.sh` via the `sched:sched_switch` and `sched:sched_wakeup` BPF tracepoints revealed the breakthrough: Firecracker was **off-CPU for ~99.7% of the slow window**, parked inside kernel sleep states rather than spinning in user-space CPU loops [bench/pause-window/probe-offcpu.sh:1-111]().

### Rounds 4 & 5: Futex Contention & Ext4 Latency
Polling `/proc/$pid/syscall` at 200 Hz (`probe-syscall-poll.sh`) alongside futex uaddr tracking (`probe-futex-trace.sh`) pointed directly to kernel page cache synchronization and block allocation delays [bench/pause-window/probe-futex-trace.sh:1-120](), [bench/pause-window/probe-syscall-poll.sh:1-104](). 

The underlying culprit was **ext4 delayed allocation (`delalloc`) combined with writeback throttling**. When Firecracker repeatedly created diff snapshots writing sparse updates to memory/snapshot backing files, ext4 deferred physical block allocation. As the number of unwritten delayed allocation blocks accumulated, subsequent fsync/write operations triggered synchronous kernel writeback throttling, blocking the Firecracker worker thread on block allocation and inode metadata locks.

---

## 3. Diagnostic Probe Scripts & Methodology

The anomaly investigation relied on a suite of specialized probe scripts located in `bench/pause-window/`. Each script isolates a specific subsystem layer.

| Script Name | Target Subsystem / Mechanism | Primary Diagnostic Output |
| :--- | :--- | :--- |
| `probe-multi-branch-strace.sh` [bench/pause-window/probe-multi-branch-strace.sh:1-89]() | Syscall distribution via `strace -c` | Per-branch summary CSV (`summary.csv`) tracking `pause_ms`, `diff_ms`, and aggregate syscall times [bench/pause-window/probe-multi-branch-strace.sh:48-81]() |
| `probe-bpftrace-fc.sh` [bench/pause-window/probe-bpftrace-fc.sh:1-94]() | User-space CPU hot spots via `profile:hz:199` | User-space stack trace sample counts for the Firecracker PID [bench/pause-window/probe-bpftrace-fc.sh:54-60]() |
| `probe-perf-flamegraph.sh` [bench/pause-window/probe-perf-flamegraph.sh:1-95]() | DWARF-unwound CPU flamegraphs | SVG call graphs (`.svg`, `.folded`) during the slow branch regime [bench/pause-window/probe-perf-flamegraph.sh:79-87]() |
| `probe-offcpu.sh` [bench/pause-window/probe-offcpu.sh:1-111]() | Kernel scheduler blocking via `sched_switch` | Kernel stacks paired with total sleep duration in microseconds (`@offcpu_us`) [bench/pause-window/probe-offcpu.sh:52-75]() |
| `probe-futex-trace.sh` [bench/pause-window/probe-futex-trace.sh:1-120]() | Futex contention via `sys_enter_futex` / `sys_exit_futex` | Histograms of wait time and call counts grouped by `uaddr` and operation [bench/pause-window/probe-futex-trace.sh:50-71]() |
| `probe-syscall-poll.sh` [bench/pause-window/probe-syscall-poll.sh:1-104]() | High-frequency polling of `/proc/$pid/syscall` at 200 Hz | Real-time syscall state logs during the execution window [bench/pause-window/probe-syscall-poll.sh:44-55]() |

Sources: [bench/pause-window/probe-multi-branch-strace.sh:1-89](), [bench/pause-window/probe-bpftrace-fc.sh:1-94](), [bench/pause-window/probe-perf-flamegraph.sh:1-95](), [bench/pause-window/probe-offcpu.sh:1-111](), [bench/pause-window/probe-futex-trace.sh:1-120](), [bench/pause-window/probe-syscall-poll.sh:1-104]()

---

## 4. Code Architecture & Subsystem Interaction

The relationship between Sandstorm's node controller API, the Firecracker VMM backend, and the kernel storage layer during diff snapshot execution is mapped below:

```mermaid
graph LR
    subgraph ControlPlane ["Sandstorm Controller (sandstorm-core)"]
        A["master/api.rs"] -->|POST /v1/sandboxes/:id/branch| B["node/runtime.rs"]
    end

    subgraph VMMBackend ["Firecracker Process"]
        B -->|PUT /snapshot/create| C["Firecracker vCPU / Snapshot Worker"]
        C -->|pwrite / fsync| D["Sparse Memory File / Diff Snapshot"]
    end

    subgraph KernelStorage ["Linux Kernel VFS / Storage"]
        D -->|Delayed Allocation| E["ext4 Delalloc Blocks"]
        E -->|Writeback Throttle| F["Sync Block Allocation / wait_for_stable_page"]
    end

    style ControlPlane fill:none,stroke:#000,stroke-width:1px
    style VMMBackend fill:none,stroke:#000,stroke-width:1px
    style KernelStorage fill:none,stroke:#000,stroke-width:1px
```
Sources: [bench/pause-window/PROBE-multi-branch-anomaly.md:1-170](), [bench/pause-window/RESULTS-v0.3.md:1-50]()

---

## 5. Resolution and Architectural Impact

The anomaly was fully resolved in v0.3.4 (commit `e06285f`, PR #152) by integrating explicit pre-allocation handling (`posix_fallocate`) into the snapshot file generation path, eliminating ext4 delayed-allocation surprises and restoring flat sub-250ms pause windows across unlimited consecutive branches [bench/pause-window/PROBE-multi-branch-anomaly.md:3-8]().

### Revised Planning Implications for Issue #118
1. **Phase 2 (`io_uring` writer):** Confirmed to assist specifically with bulk memory copying (`std::fs::copy` of base `memory.bin`), but does not directly alter diff snapshot syscall patterns [bench/pause-window/PROBE-multi-branch-anomaly.md:25-30]().
2. **Phase 3 (Background Tick Snapshots):** Re-scoped to avoid cumulative metadata scaling and delayed allocation traps by incorporating pre-allocated backing files [bench/pause-window/PROBE-multi-branch-anomaly.md:31-37]().

---

Sources:
- [bench/pause-window/PROBE-multi-branch-anomaly.md:1-166]()
- [bench/pause-window/RESULTS-v0.3.md:1-143]()
- [bench/pause-window/probe-perf-hybrid.sh:1-95]()
- [bench/pause-window/probe-perf-flamegraph.sh:1-95]()
- [bench/pause-window/probe-offcpu.sh:1-111]()
- [bench/pause-window/probe-futex-trace.sh:1-120]()
- [bench/pause-window/probe-syscall-poll.sh:1-104]()
- [bench/pause-window/probe-bpftrace-fc.sh:1-94]()
- [bench/pause-window/probe-multi-branch-strace.sh:1-89]()

---


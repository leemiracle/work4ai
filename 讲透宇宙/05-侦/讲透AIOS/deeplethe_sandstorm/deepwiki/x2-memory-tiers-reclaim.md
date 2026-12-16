<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · extra page Memory Tiers & Reclaim · fetched 2026-11-16 -->

# Memory Tiers & Reclaim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN-v0.6.md](DESIGN-v0.6.md)
- [crates/sandstorm-core/src/node/reclaim.rs](crates/sandstorm-core/src/node/reclaim.rs)
- [docs/SECURITY.md](docs/SECURITY.md)
- [docs/density-v0.6.md](docs/density-v0.6.md)

</details>



## Purpose and Scope

This page documents the memory management, tiering architecture, active hot page reclamation (`reclaim.rs`), compressed swap integration (`zswap`/`zram`), Pressure Stall Information (PSI)-driven admission control, and resource density metrics implemented in `sandstormd`. 

Sources: `docs/density-v0.6.md:1-150` [docs/density-v0.6.md:1-150](), `DESIGN-v0.6.md:65-97` [DESIGN-v0.6.md:65-97](), `crates/sandstorm-core/src/node/reclaim.rs:1-166` [crates/sandstorm-core/src/node/reclaim.rs:1-166]()

---

## 1. Memory Tiers Overview & State Machine

Sandstorm utilizes four memory tiers to achieve high density and overcommit ratios without OOM-killing active tasks:

1. **Hot**: Active sandboxes consuming real RAM with `cpu.weight` applied `[DESIGN-v0.6.md:73]`.
2. **Frozen**: Sandboxes frozen in memory via `cgroup.freeze=1`, consuming 0 CPU and maintaining instantaneous (8–11 ms) recovery times `[DESIGN-v0.6.md:74]`.
3. **Snapshot**: Sandboxes checkpointed to local disk via `runsc checkpoint`, releasing all host RAM while retaining local disk writable layers for ~84 ms restore latencies `[DESIGN-v0.6.md:75]`.
4. **Detached**: Sandboxes unmounted from the node entirely, leaving only persistent volume data stored externally `[DESIGN-v0.6.md:76]`.

```mermaid
graph TD
  HotTier["Hot Tier (RAM active)"] -->|idle_to_frozen| FrozenTier["Frozen Tier (cgroup.freeze=1)"]
  FrozenTier -->|frozen_to_snapshot| SnapshotTier["Snapshot Tier (runsc checkpoint)"]
  SnapshotTier -->|evict_to_volume| DetachedTier["Detached Tier (Storage only)"]
  DetachedTier -->|restore_from_volume| HotTier
  SnapshotTier -->|restore_from_disk| HotTier
  FrozenTier -->|thaw| HotTier
```
*Diagram 1: Sandbox Memory Lifecycle Tiers and Code-Level State Machine Transitions.*

Sources: `DESIGN-v0.6.md:65-97` [DESIGN-v0.6.md:65-97]()

---

## 2. Active Hot Squeezing (`reclaim.rs`)

While frozen sandboxes release resources explicitly, active hot sandboxes accumulate cold pages (startup imports, one-time caches). The `crates/sandstorm-core/src/node/reclaim.rs` module implements passive, gentle reclamation on hot sandboxes using PSI stall budgets `[crates/sandstorm-core/src/node/reclaim.rs:1-19]`.

The background thread executes every `EVERY` (6 seconds) (`crates/sandstorm-core/src/node/reclaim.rs:27-28`) and evaluates whether to invoke `memory.reclaim` based on the sandbox's memory pressure stalls `[crates/sandstorm-core/src/node/reclaim.rs:92-157]`.

```mermaid
graph TD
  StartLoop["reclaim::start loop ticker"] --> CheckPSI["Check host_pressure against admit_max_psi"]
  CheckPSI -->|PSI OK| CheckSwap["Check host_reading swap headroom"]
  CheckSwap -->|Swap OK| ObserveSandboxes["rt.observe active Hot sandboxes"]
  ObserveSandboxes --> ReadStall["stall_total_us from memory.pressure"]
  ReadStall --> DecideBytes["decide() calculation"]
  DecideBytes -->|ask > 0| WriteReclaim["Write ask to cgroup memory.reclaim"]
  CheckPSI -->|Pressure High| SkipPass["Reset step to STEP_MIN & skip pass"]
  CheckSwap -->|Swap Low| SkipPass
```
*Diagram 2: Hot Reclaim Data Flow and Control Path.*

The decision logic `decide()` compares accumulated memory stall times against `STALL_BUDGET_US` (6,000 microseconds, or 0.1% of the 6-second interval) `[crates/sandstorm-core/src/node/reclaim.rs:28-35, 59-90]`. If stalls remain under budget, the reclamation step size doubles (bounded by `STEP_MAX` at 2%) `[crates/sandstorm-core/src/node/reclaim.rs:32-35, 80-84]`. If stalls exceed the budget, the step resets to `STEP_MIN` (0.2%) `[crates/sandstorm-core/src/node/reclaim.rs:34, 70-79]`.

Sources: `crates/sandstorm-core/src/node/reclaim.rs:1-166` [crates/sandstorm-core/src/node/reclaim.rs:1-166]()

---

## 3. Compressed Swap (zswap/zram) & Reclaim Safety

Hot reclaim relies on compressed RAM backends (`zswap` or `zram`) to ensure pages decompressed on demand remain low-latency. Uncompressed disk swap is avoided during hot reclaim to prevent I/O latency spikes on active tasks `[crates/sandstorm-core/src/node/reclaim.rs:17-18, 146-148]`. 

Furthermore, `PSI_HEADROOM` halts hot reclaim passes if host memory pressure exceeds 50% of the admission ceiling (`--admit-max-psi`), ensuring background reclamation never triggers node-level admission rejections `[crates/sandstorm-core/src/node/reclaim.rs:36-45, 117-124]`.

Sources: `crates/sandstorm-core/src/node/reclaim.rs:17-45` [crates/sandstorm-core/src/node/reclaim.rs:17-45](), `crates/sandstorm-core/src/node/reclaim.rs:117-133` [crates/sandstorm-core/src/node/reclaim.rs:117-133]()

---

## 4. PSI-Driven Admission Control

Free memory checks alone are insufficient for safe overcommit because kernel memory management and swap absorption can hide true latency degradation (`docs/density-v0.6.md:86-90`) [docs/density-v0.6.md:86-90](). Sandstorm integrates Pressure Stall Information (PSI) metrics into master admission control (`--admit-min-free-mib`, `--admit-max-psi`) [docs/SECURITY.md:121-125]().

When node memory pressure (`some avg10`) or available memory crosses configured safety thresholds, the master rejects new sandbox creations (`declined`) before kernel swap exhaustion induces total unresponsiveness `[docs/density-v0.6.md:25-34]`.

Sources: `docs/density-v0.6.md:68-95` [docs/density-v0.6.md:68-95](), `docs/SECURITY.md:114-125` [docs/SECURITY.md:114-125]()

---

## 5. Density and Overcommit Measurements

Empirical benchmarks on test nodes (`bm`: 2 vCPU, 3654 MiB RAM, 2047 MiB swap) demonstrate stable density limits under gVisor (`runsc`) `[docs/density-v0.6.md:11-13]`:

| Metric / Configuration | Measured Value | Notes |
|------------------------|----------------|-------|
| Max Hot Sandboxes      | 100 sandboxes  | Admission stops at 426 MiB free (floor: 512 MiB) `[docs/density-v0.6.md:29-32]` |
| Per-Sandbox RAM Cost   | ~23–24 MiB     | Flat across the fill curve up to admission limit `[docs/density-v0.6.md:27-34]` |
| RAM Overcommit Ratio   | **14.0x**      | 100 × 512 MiB virtual allocation against 3654 MiB physical RAM `[docs/density-v0.6.md:57-58]` |
| Disk Overcommit Ratio  | **~700x**      | Bound by disk capacity (12.5 MiB per snapshot layer) `[docs/density-v0.6.md:60-62]` |
| Hot $\to$ Snapshot      | ~20 ms         | Checkpoint transition duration `[docs/density-v0.6.md:124]` |
| Snapshot $\to$ Hot     | ~84 ms         | Restore transition duration `[docs/density-v0.6.md:125]` |

Sources: `docs/density-v0.6.md:11-150` [docs/density-v0.6.md:11-150]()

---


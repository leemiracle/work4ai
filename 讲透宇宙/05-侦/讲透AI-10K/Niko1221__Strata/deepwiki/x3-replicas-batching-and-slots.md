<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · extra page Replicas, Batching and Slots · fetched 2026-11-19 -->

# Replicas, Batching and Slots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/host/server/control-runtime.mjs](apps/host/server/control-runtime.mjs)
- [docs/BATCHING.md](docs/BATCHING.md)
- [docs/LOGIT_BIAS.md](docs/LOGIT_BIAS.md)
- [include/strata/core/pinned.hpp](include/strata/core/pinned.hpp)
- [include/strata/program/batch_groups.hpp](include/strata/program/batch_groups.hpp)
- [serve/logit_bias.py](serve/logit_bias.py)
- [serve/replicas.py](serve/replicas.py)
- [serve/server.py](serve/server.py)
- [serve/test_logit_bias.py](serve/test_logit_bias.py)
- [serve/test_parallel.py](serve/test_parallel.py)
- [serve/test_replicas.py](serve/test_replicas.py)
- [src/core/pinned.cu](src/core/pinned.cu)
- [src/core/pinned_alias_test.cpp](src/core/pinned_alias_test.cpp)
- [src/core/pinned_shared_win_test.cpp](src/core/pinned_shared_win_test.cpp)
- [src/program/batch_groups_test.cpp](src/program/batch_groups_test.cpp)
- [src/split/tools/sfnx.cpp](src/split/tools/sfnx.cpp)
- [strata_cli/drafting_cmd.py](strata_cli/drafting_cmd.py)
- [strata_cli/launch/runner.py](strata_cli/launch/runner.py)
- [strata_control/replica_profile.py](strata_control/replica_profile.py)
- [strata_control/split_engine.py](strata_control/split_engine.py)
- [tests/split/test_split_engine.py](tests/split/test_split_engine.py)
- [tests/split/test_split_gen_keys.py](tests/split/test_split_gen_keys.py)
- [tests/terminal/test_replica_profile.py](tests/terminal/test_replica_profile.py)
- [tests/terminal/test_split_parallel.py](tests/terminal/test_split_parallel.py)

</details>



This page details the implementation of multi-GPU-group data parallelism, prompt-block-hash cache affinity routing via `serve/replicas.py`, replica profiles via `strata_control/replica_profile.py`, batch slot allocation (`docs/BATCHING.md`), pipelined slot groups (`include/strata/program/batch_groups.hpp`), and parallel/pressure testing harnesses (`serve/test_parallel.py`, `serve/test_replicas.py`).

---

## Overview and Purpose

Strata supports serving multiple concurrent requests and scaling across multiple GPU groups or independent instances. By default, Strata handles a single request at a time with others waiting in a FIFO queue [serve/server.py:7](). When configured with parallel slots (`"parallel": N` or `--batch N`), the engine keeps up to $N$ conversations open and decodes them together in batch windows [docs/BATCHING.md:3-6](). 

The scope of this page covers:
- Data parallelism and replica management via `Router` and `ReplicaEngine` (`serve/replicas.py`).
- Replica profile heuristics and opt-in setup via `strata_control/replica_profile.py`.
- Prompt-block-hash cache affinity routing to maximize prefix cache hits across replicas.
- Batch slot allocation, concurrency management, and parallel execution tests (`serve/test_parallel.py`, `serve/test_replicas.py`).
- Pipelined slot groups through layer splits (`include/strata/program/batch_groups.hpp`).

Sources:
- [docs/BATCHING.md:1-15]()
- [serve/replicas.py:1-40]()
- [serve/test_parallel.py:1-10]()
- [strata_control/replica_profile.py:1-35]()

---

## ReplicaEngine and Router Data Parallelism

Strata enables scaling across multiple physical GPU groups by spinning up independent `StrataEngine` subprocesses ("replicas"). The Python routing layer (`serve/replicas.py`) distributes incoming HTTP requests across these replicas while maintaining cache affinity and balanced load.

### Code-to-System Mapping: Replica & Routing Architecture

```mermaid
graph TD
    A["HTTP Request /v1/chat/completions"] -->|serve/server.py| B["Router.route(prompt_ids)"]
    B -->|Compute hash prefix matches| C["ReplicaEngine.route(ids)"]
    C -->|Select replica with min load & max match| D["StrataEngine Replica 0 (gpu_groups)"]
    C -->|Select replica with min load & max match| E["StrataEngine Replica 1 (gpu_groups)"]
    
    subgraph "serve/replicas.py"
        B
        C
    end
    subgraph "Subprocess Group"
        D
        E
    end
```
*Sources: [serve/replicas.py:1-50](), [serve/test_replicas.py:80-140]()*

The `Router` computes prompt-block hashes (grouping tokens into blocks of fixed size, e.g., `BLOCK = 64` tokens) and tracks which replica has cached prefix blocks [serve/replicas.py:45-75](). The routing cost function balances token cache misses against current in-flight load (`LOAD_TOKENS = 3000` equivalent penalty per active request) [serve/replicas.py:45-48,serve/test_replicas.py:89-112]().

Sources:
- [serve/replicas.py:45-120]()
- [serve/test_replicas.py:57-123]()

---

## Replica Profile Heuristics (`replica_profile.py`)

When running on multi-GPU hardware (such as 4x AMD Radeon AI PRO R9700 or multi-GPU NVIDIA setups), running independent single-card engines with a shared expert arena outperforms a monolithic layer split [strata_control/replica_profile.py:1-15]().

The `strata_control/replica_profile.py` module manages this opt-in profile:
- **Opt-in Rules**: Enabled via `setup.py --replica-profile`, `STRATA_REPLICA_PROFILE=1`, or `"replica_profile": true` in the run config [strata_control/replica_profile.py:16-19]().
- **Shared Arena**: Backs the expert memory of all replica subprocesses with a single shared memory object (`"replica_shared_arena": true`), reducing memory consumption from scaled copies down to a single copy plus small per-replica overhead (`PER_REPLICA_GB = 8.0`) [strata_control/replica_profile.py:14-16,30-33]().
- **Validation**: Checks card count (`MIN_REPLICAS = 2`), VRAM minimums (`MIN_CARD_GB = 24.0`), and available host RAM [strata_control/replica_profile.py:33-36,77-99]().

### Code-to-System Mapping: Replica Profile Resolution

```mermaid
graph TD
    A["Config/Environment Input"] --> B["replica_profile.requested()"]
    B -->|True| C["replica_profile.applies(cards, cfg, ram_gb)"]
    C -->|Valid Hardware & RAM| D["replica_profile.apply()"]
    D -->|Set cfg.replicas & replica_shared_arena| E["spawn ReplicaEngine Replicas"]

    subgraph "strata_control/replica_profile.py"
        B
        C
        D
    end
    subgraph "serve/replicas.py"
        E
    end
```
*Sources: [strata_control/replica_profile.py:44-123](), [serve/replicas.py:1-35]()*

Sources:
- [strata_control/replica_profile.py:1-123]()
- [serve/replicas.py:20-35]()

---

## Batching Mechanics and Slot Allocation

When `"parallel": N` is set in the model configuration (`strata-<model>.json`) or passed via `--batch N`, the engine handles multiple conversations simultaneously [docs/BATCHING.md:3-8]().

### Batch Window Execution
Every verify window processes one token from each active conversation slot [docs/BATCHING.md:3-6](). This means:
- Dense model weights, shared experts, and attention heads are read once per window for all active slots.
- Conversations share execution phases, reducing memory bandwidth pressure.
- Slot states map back to specific conversation histories so that subsequent turns return to the correct slot [serve/test_parallel.py:1-7]().

```mermaid
flowchart TD
    A["Incoming Request"] --> B{"Free Slot Available?"}
    B -->|Yes| C["Admit to Batch Slot BGEN"]
    B -->|No| D["Queue Request / Wait for Slot"]
    C --> E["Execute Batch Window BT / Window Step"]
    E -->|Token generated| F{"Finished or Stop Token?"}
    F -->|No| E
    F -->|Yes| G["Emit BDONE & Free Slot"]
```
*Sources: [docs/BATCHING.md:1-15](), [serve/test_parallel.py:23-90]()*

Sources:
- [docs/BATCHING.md:1-25]()
- [serve/test_parallel.py:23-90]()

---

## Batch Groups and Pipelined Stage Execution

When executing with a layer split across multiple GPUs (e.g., `"layer_split": "24"`), slots can either be processed in serial windows or pipelined across the stages using `--batch-groups` [docs/BATCHING.md:3-42]().

### Resolving Batch Groups
The header `include/strata/program/batch_groups.hpp` defines how many pipelined slot groups are executed:
- `--batch-groups N` pipelines $N$ groups of slots through the stages of a layer split [include/strata/program/batch_groups.hpp:3-5]().
- `--batch-groups auto` dynamically selects the maximum number of groups (at most one per stage) that evenly divide the total number of slots [include/strata/program/batch_groups.hpp:3-5]().
- Features like `--batch-mtp` (Multi-Token Prediction drafts per slot) interact with group choices. By default, pipelines prefer pipelined slot groups without multi-serial MTP unless `STRATA_BATCH_MTP_SERIAL=1` or `--batch-groups 1` is explicitly requested [include/strata/program/batch_groups.hpp:5-11]().

```mermaid
graph LR
    subgraph "include/strata/program/batch_groups.hpp"
        A["Input struct: batch, layer_stages, batch_mtp"] --> B["resolve function"]
        B -->|auto_groups calculation| C["Result struct: groups, serial, mtp_dropped"]
    end
```
*Sources: [include/strata/program/batch_groups.hpp:50-116](), [src/program/batch_groups_test.cpp:30-65]()*

Sources:
- [docs/BATCHING.md:25-45]()
- [include/strata/program/batch_groups.hpp:1-116]()
- [src/program/batch_groups_test.cpp:1-128]()

---

## Parallel and Pressure Tests

Strata maintains dedicated testing frameworks to validate parallel execution correctness, slot management, and resilience under pressure.

- **`serve/test_parallel.py`**: Uses a mock Python engine speaking raw engine communication protocols (`GEN`, `BGEN`, `BT`, `BDONE`, `BSTOP`) to verify multi-slot queuing, token routing history, and prompt-yielding behaviors [serve/test_parallel.py:1-10]().
- **`serve/test_replicas.py`**: Validates configuration parsing (`gpu_groups`, `replica_cfg`), routing decisions with load and cache affinity (`RouteChoice`), and non-finite error cleanup in `ReplicaEngine` [serve/test_replicas.py:20-158]().
- **`tools/batch_test.py`**: Runs comparative benchmarks between solo generation (`GEN`) and batched generation (`BGEN`) to verify token bit-equality and measure aggregate throughput [tools/batch_test.py:1-10]().

Sources:
- [serve/test_parallel.py:1-40]()
- [serve/test_replicas.py:1-158]()
- [tools/batch_test.py:1-20]()

---

# References and Sources

- [docs/BATCHING.md]()
- [serve/replicas.py]()
- [serve/test_replicas.py]()
- [serve/test_parallel.py]()
- [strata_control/replica_profile.py]()
- [include/strata/program/batch_groups.hpp]()
- [src/program/batch_groups_test.cpp]()
- [tools/batch_test.py]()

---


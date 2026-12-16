<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · extra page RL Observability: Tracing and Metrics · fetched 2026-11-19 -->

# RL Observability: Tracing and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/xtuner-trace/SKILL.md](.claude/skills/xtuner-trace/SKILL.md)
- [.claude/skills/xtuner-trace/references/blackbox-agent-trace.md](.claude/skills/xtuner-trace/references/blackbox-agent-trace.md)
- [.claude/skills/xtuner-trace/references/trace-patterns.md](.claude/skills/xtuner-trace/references/trace-patterns.md)
- [autotest/config/rl_qwen3_30B_gsm8k_grpo.py](autotest/config/rl_qwen3_30B_gsm8k_grpo.py)
- [docs/en/rl/advanced_tutorial/efficiency.md](docs/en/rl/advanced_tutorial/efficiency.md)
- [docs/zh_cn/rl/advanced_tutorial/efficiency.md](docs/zh_cn/rl/advanced_tutorial/efficiency.md)
- [examples/v1/config/rl_qwen3_30B_grpo_npu.py](examples/v1/config/rl_qwen3_30B_grpo_npu.py)
- [examples/v1/config/rl_qwen3p5_vl_35B_grpo_mixdata.py](examples/v1/config/rl_qwen3p5_vl_35B_grpo_mixdata.py)
- [examples/v1/scripts/run_rl.sh](examples/v1/scripts/run_rl.sh)
- [examples/v1/scripts/run_rl_deterministic.sh](examples/v1/scripts/run_rl_deterministic.sh)
- [examples/v1/scripts/run_rl_submit.sh](examples/v1/scripts/run_rl_submit.sh)
- [examples/v1/scripts/run_rl_submit_npu.sh](examples/v1/scripts/run_rl_submit_npu.sh)
- [recipe/trace/README.md](recipe/trace/README.md)
- [recipe/trace/jaeger/jaeger-memory.yaml](recipe/trace/jaeger/jaeger-memory.yaml)
- [recipe/trace/scripts/install_otel_tools.sh](recipe/trace/scripts/install_otel_tools.sh)
- [recipe/trace/scripts/restart_jaeger_memory.sh](recipe/trace/scripts/restart_jaeger_memory.sh)
- [recipe/trace/setup_trace.sh](recipe/trace/setup_trace.sh)
- [recipe/trace/viewer/payload.py](recipe/trace/viewer/payload.py)
- [recipe/trace/viewer/render.py](recipe/trace/viewer/render.py)
- [recipe/trace/viewer/server.py](recipe/trace/viewer/server.py)
- [tests/rl/test_rollout_config_dist_port_base_patch.py](tests/rl/test_rollout_config_dist_port_base_patch.py)
- [xtuner/v1/rl/rollout/constants.py](xtuner/v1/rl/rollout/constants.py)
- [xtuner/v1/train/cli/rl.py](xtuner/v1/train/cli/rl.py)
- [xtuner/v1/utils/rl_test_utils.py](xtuner/v1/utils/rl_test_utils.py)
- [xtuner/v1/utils/track_rl_mem.py](xtuner/v1/utils/track_rl_mem.py)

</details>



Reinforcement Learning (RL) training involves complex, distributed interactions between multiple components: trainers, rollout controllers, inference engines, and external environments or sandboxes. XTuner provides a robust observability stack based on **OpenTelemetry (OTel)** to trace these cross-process call chains, a specialized memory monitoring utility to track resource consumption across Ray actors, and configuration guides for rollout efficiency.

## 1. Trace System Architecture

The tracing system is designed to provide visibility into the rollout-generate-train cycle without leaking business logic into the core telemetry infrastructure. It supports local inspection via a JSONL-based viewer and distributed visualization via **Jaeger**.

### 1.1 Core Components and API
The trace system is organized into a layered architecture:
*   **Public Facade**: The primary interface for instrumentation, re-exported from `xtuner.v1.rl.trace` [`xtuner/v1/rl/trace/__init__.py:1-17`]().
*   **Basic API**: Defines standard OTel-wrapped functions like `trace_span`, `trace_function`, and `trace_event` [`xtuner/v1/rl/trace/api.py:1-57`]().
*   **Runtime/Config**: Managed via `TraceConfig` and `configure_trace` to handle SDK initialization [`xtuner/v1/rl/trace/runtime.py:1-66`]().
*   **Rollout Starter**: A preset that automatically instruments rollout boundaries when `enable_rollout_trace=True` is set in `TraceConfig` [`xtuner/v1/rl/trace/rollout_api.py:1-85`]().

### 1.2 Implementation and Data Flow
The following diagram illustrates how trace context propagates from the RL Trainer through Ray remote calls to the inference backend, mapping natural language concepts to code entities.

**Diagram: Trace Context Propagation Flow**
```mermaid
sequenceDiagram
    participant T as ["RLTrainer(RLColocateTrainer)"]
    participant RC as ["RolloutController(RayActor)"]
    participant RW as ["RolloutWorker(RayActor)"]
    participant S as ["SessionServer/Inference"]

    Note over T: "configure_trace(TraceConfig)"
    T->>T: "trace_span('trainer.step')"
    T->>RC: "Ray Remote Call (with carrier)"
    Note over RC: "inject_trace_context(carrier)"
    RC->>RC: "trace_span('rollout.generate', parent_carrier=carrier)"
    RC->>RW: "generate_request"
    RW->>S: "HTTP Request (OTel Headers)"
    Note over S: "trace_span('session_server.request')"
    S-->>RW: "Tokens"
    RW-->>RC: "RolloutState"
    RC-->>T: "ReplayBuffer Data"
```
Sources: [`.claude/skills/xtuner-trace/SKILL.md:48-90`](), [`xtuner/v1/rl/trace/api.py:1-57`](), [`xtuner/v1/rl/trace/runtime.py:1-66`]()

---

## 2. Tracing Infrastructure Detail

### 2.1 TraceConfig and Runtime
The `TraceConfig` class governs the behavior of the OTel SDK. It allows users to toggle local file logging (`traces.jsonl`) and Jaeger exports.
*   `enabled`: Master toggle for tracing.
*   `xtuner_viewer_enabled`: Enables the local interactive viewer [`recipe/trace/viewer/server.py:1-50`]().
*   `enable_rollout_trace`: Automatically adds spans for rollout control boundaries via `xtuner/v1/rl/trace/rollout_api.py` [`xtuner/v1/rl/trace/rollout_api.py:70-85`]().

### 2.2 Key Functions
| Function | Description | File Pointer |
| :--- | :--- | :--- |
| `trace_span` | Context manager for manual span instrumentation. | [`xtuner/v1/rl/trace/api.py:53`]() |
| `trace_event` | Records a point-in-time event within an active span. | [`xtuner/v1/rl/trace/api.py:55`]() |
| `set_trace_attributes` | Adds metadata (e.g., reward, status) to the current span. | [`xtuner/v1/rl/trace/api.py:56`](). |
| `inject_trace_context` | Extracts the current OTel context into a carrier for cross-process propagation. | [`xtuner/v1/rl/trace/api.py:57`]() |

Sources: [`.claude/skills/xtuner-trace/SKILL.md:48-68`](), [`xtuner/v1/rl/trace/api.py:1-60`](), [`xtuner/v1/rl/trace/runtime.py:1-66`]()

---

## 3. Visualization and Tooling

XTuner provides two primary ways to inspect traces:

1.  **Jaeger Integration**: Best for inspecting raw spans, service boundaries, and cross-process causality. It is used for deep debugging of backend/client calls [`recipe/trace/jaeger/jaeger-memory.yaml:1-20`]().
2.  **xtuner-trace Recipe (Local Viewer)**: A rollout-oriented viewer that reads `traces.jsonl`. It aggregates data by `rollout_id` or `session_id`, allowing users to compare sample durations, rewards, and tool-call sequences [`recipe/trace/viewer/render.py:1-100`]().

**Local Setup**:
Tracing is enabled via environment variables in launch scripts [`recipe/trace/setup_trace.sh:1-30`](). When `XTUNER_TRACE_ENABLED=1`, the setup script configures the OTel environment.

Sources: [`.claude/skills/xtuner-trace/SKILL.md:23-31`](), [`recipe/trace/setup_trace.sh:1-30`](), [`recipe/trace/viewer/server.py:1-50`]()

---

## 4. RL Memory Monitoring: `track_rl_mem`

RL training is memory-intensive due to the simultaneous presence of training models, rollout models, and replay buffers. XTuner includes `xtuner/v1/utils/track_rl_mem.py` to monitor this across the Ray cluster [`xtuner/v1/utils/track_rl_mem.py:1-478`]().

### 4.1 Implementation Logic
The memory monitoring workflow is integrated into the CLI entry point [`xtuner/v1/train/cli/rl.py`]():
1.  **Thread Initialization**: When `XTUNER_RL_MEM_DIR` is present in the environment, `main()` spawns a daemon thread running `rl_monitor_actor_memory()` [`xtuner/v1/train/cli/rl.py:48-56`]().
2.  **Actor Discovery**: Uses `ray.util.state.list_actors` to identify all active Ray actors and their process IDs [`xtuner/v1/utils/track_rl_mem.py:8-9`]().
3.  **GPU Memory Attribution**: Uses `pynvml` via `_collect_local_gpu_memory_by_pid_gb()` to map GPU memory usage to specific PIDs, supporting multiple NVML API versions (v2/v3) [`xtuner/v1/utils/track_rl_mem.py:127-189`]().
4.  **Logging**: Records memory metrics to Tensorboard via `TensorboardWriter` [`xtuner/v1/utils/track_rl_mem.py:11`]().

### 4.2 Code Entity Mapping
**Diagram: Memory Monitor Architecture**
```mermaid
graph TD
    subgraph "RayCluster"
        A["RayActor(RolloutWorker)"] -- "PID" --> B["psutilAndNVML"]
        C["RayActor(RLTrainer)"] -- "PID" --> B
    end

    subgraph "xtuner.v1.utils.track_rl_mem"
        B --> D["monitor_actor_memory"]
        D --> E["_collect_local_gpu_memory_by_pid_gb"]
        E --> F["pynvml.nvmlDeviceGetComputeRunningProcesses"]
        D --> G["_build_actor_distribution_records"]
    end

    G --> H["TensorboardWriter"]
    D --> I["traces.jsonl"]
```
Sources: [`xtuner/v1/train/cli/rl.py:21-56`](), [`xtuner/v1/utils/track_rl_mem.py:8-189`]()

---

## 5. RL-Specific Metrics and Rollout Efficiency

XTuner tracks critical RL performance indicators and concurrency configurations to ensure training stability and hardware utilization.

### 5.1 Produce Progress and Staleness
In disaggregated training scenarios, the `DisaggProduceProgress` class tracks absolute progress shared between producers and consumers [`xtuner/v1/rl/agent_loop_manager/disagg_producer.py:37-52`]().
*   **Staleness**: Calculated using `calculate_seq_staleness` to determine how many policy updates have occurred since a sample was generated [`xtuner/v1/rl/agent_loop_manager/disagg_producer.py:10`]().
*   **Progress Metrics**: Tracks `produced_samples`, `produced_tokens`, `failed_samples`, and `filtered_samples` [`xtuner/v1/rl/agent_loop_manager/disagg_producer.py:48-51`]().

### 5.2 Rollout Concurrency Tuning
To optimize rollout efficiency, several configuration parameters govern runtime concurrency and batching [`docs/en/rl/advanced_tutorial/efficiency.md:1-55`]():
1.  **`RolloutConfig.rollout_max_batch_size_per_instance`**: Controls the maximum batch size handled by a single inference instance. If unspecified, preset values based on `context_length` are applied (e.g., 1024 for $\le$ 4K, 512 for $\le$ 8K, 128 for longer contexts) [`docs/en/rl/advanced_tutorial/efficiency.md:7-29`]().
2.  **`DataflowConfig.max_concurrent`**: Controls the maximum concurrent tasks in Dataflow. A recommended starting formula is $\frac{\text{rollout\_max\_batch\_size\_per\_instance} \times \text{num\_workers}}{\text{prompt\_repeat\_k}}$ [`docs/en/rl/advanced_tutorial/efficiency.md:17-30`]().
3.  **`RolloutConfig.allow_over_concurrency_ratio`**: Deprecated compatibility option. Setting it emits a warning, as Ray actor concurrency and HTTP client limits are now managed internally [`docs/en/rl/advanced_tutorial/efficiency.md:13-15`](), [`tests/rl/test_rollout_config_dist_port_base_patch.py:30-47`]().

Sources: [`xtuner/v1/rl/agent_loop_manager/disagg_producer.py:37-52`](), [`docs/en/rl/advanced_tutorial/efficiency.md:1-55`](), [`tests/rl/test_rollout_config_dist_port_base_patch.py:30-47`]()

---


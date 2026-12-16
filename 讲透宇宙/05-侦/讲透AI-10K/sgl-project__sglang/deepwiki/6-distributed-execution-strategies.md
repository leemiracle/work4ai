<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 6 Distributed Execution Strategies · fetched 2026-11-19 -->

# Distributed Execution Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/kernels/all_gather/benchmark_mscclpp.py](benchmark/kernels/all_gather/benchmark_mscclpp.py)
- [benchmark/kernels/all_reduce/README.md](benchmark/kernels/all_reduce/README.md)
- [benchmark/kernels/all_reduce/benchmark_mscclpp.py](benchmark/kernels/all_reduce/benchmark_mscclpp.py)
- [benchmark/kernels/all_reduce/benchmark_torch_symm_mem.py](benchmark/kernels/all_reduce/benchmark_torch_symm_mem.py)
- [python/sglang/benchmark/one_batch.py](python/sglang/benchmark/one_batch.py)
- [python/sglang/kernels/ops/communication/configs/sp_collective/world=16,H=7168,device_name=NVIDIA_GB200.json](python/sglang/kernels/ops/communication/configs/sp_collective/world=16,H=7168,device_name=NVIDIA_GB200.json)
- [python/sglang/kernels/ops/communication/configs/sp_collective/world=16,H=7168,device_name=NVIDIA_GB300.json](python/sglang/kernels/ops/communication/configs/sp_collective/world=16,H=7168,device_name=NVIDIA_GB300.json)
- [python/sglang/srt/distributed/bootstrap.py](python/sglang/srt/distributed/bootstrap.py)
- [python/sglang/srt/distributed/device_communicators/custom_all_reduce_ops.py](python/sglang/srt/distributed/device_communicators/custom_all_reduce_ops.py)
- [python/sglang/srt/distributed/device_communicators/pymscclpp.py](python/sglang/srt/distributed/device_communicators/pymscclpp.py)
- [python/sglang/srt/distributed/parallel_state.py](python/sglang/srt/distributed/parallel_state.py)
- [python/sglang/srt/layers/dp_attention.py](python/sglang/srt/layers/dp_attention.py)
- [python/sglang/srt/models/inkling_common/moe.py](python/sglang/srt/models/inkling_common/moe.py)
- [python/sglang/srt/runtime_context.py](python/sglang/srt/runtime_context.py)
- [test/manual/test_custom_allreduce.py](test/manual/test_custom_allreduce.py)
- [test/manual/test_quick_allreduce.py](test/manual/test_quick_allreduce.py)
- [test/registered/unit/distributed/test_parallel_state.py](test/registered/unit/distributed/test_parallel_state.py)
- [test/registered/unit/test_runtime_context.py](test/registered/unit/test_runtime_context.py)

</details>



This page provides a high-level overview of the distributed execution strategies supported in SGLang for serving large language models (LLMs) and vision-language models (VLMs). The framework supports a variety of parallelism methods designed to scale model inference efficiently across devices and nodes. Distributed execution enables high throughput, optimized memory usage, and flexible deployment topologies for demanding workloads.

Key parallelism strategies covered include:

- **Tensor Parallelism (TP)** [python/sglang/srt/server_args.py:171-174]()
- **Pipeline Parallelism (PP)** [python/sglang/srt/server_args.py:171-174]()
- **Expert Parallelism (EP)** and **Elastic EP** [python/sglang/srt/server_args.py:153]()
- **Data Parallelism (DP)** and **DP Attention** [python/sglang/srt/layers/dp_attention.py:60-70]()
- **Context Parallelism (CP/DCP)** [python/sglang/srt/runtime_context.py:137-170]()
- **Prefill-Decode Disaggregation** and **PD-Multiplexing** [python/sglang/srt/arg_groups/fields/disagg.py]()

Detailed technical treatments and implementation details are provided on dedicated child pages linked below.

---

## 6.1. Overview of Parallelism Dimensions

SGLang supports multiple orthogonal parallelism dimensions that can be composed to exploit hardware and model characteristics. These parallelism dimensions are configured via fields in `ServerArgs` [python/sglang/srt/server_args.py:171-174]() and resolved through `parallel_widths_of` [python/sglang/srt/runtime_context.py:160-170]().

The primary dimensions are:
- **Tensor Parallelism (TP):** Shards model weights and activations across GPUs by tensor dimensions.
- **Pipeline Parallelism (PP):** Splits model layers sequentially across stages.
- **Expert Parallelism (EP):** Distributes Mixture-of-Experts (MoE) expert computation across devices [python/sglang/srt/runtime_context.py:153-154]().
- **Data Parallelism (DP):** Runs full model replicas or sharded subsets across multiple devices.
- **Context Parallelism (CP/DCP):** Splits attention computations for long-context support [python/sglang/srt/runtime_context.py:155-156]().

### Diagram: Parallelism Dimensions to Code Entities
```mermaid
graph TB
  subgraph ServerArgs_Config ["ServerArgs Configuration Space"]
    SA["ServerArgs (python/sglang/srt/server_args.py)"] --> PD["Parallelism Dimensions"]
  end

  subgraph Code_Entities ["Distributed Runtime Code Entities"]
    TP["Parallel.tp_size (python/sglang/srt/arg_groups/fields/parallel.py)"]
    PP["Parallel.pp_size (python/sglang/srt/arg_groups/fields/parallel.py)"]
    EP["Parallel.ep_size (python/sglang/srt/arg_groups/fields/parallel.py)"]
    DP["Parallel.dp_size (python/sglang/srt/arg_groups/fields/parallel.py)"]
    CP["Parallel.attn_cp_size (python/sglang/srt/arg_groups/fields/parallel.py)"]
    DISAGG["Disagg.disaggregation_mode (python/sglang/srt/arg_groups/fields/disagg.py)"]
    PARALLEL_STATE["GroupCoordinator & init_distributed_environment() \n(python/sglang/srt/distributed/parallel_state.py)"]
  end

  PD --> TP
  PD --> PP
  PD --> EP
  PD --> DP
  PD --> CP
  PD --> DISAGG
  TP --> PARALLEL_STATE
  PP --> PARALLEL_STATE
  DP --> PARALLEL_STATE
  EP --> PARALLEL_STATE
  CP --> PARALLEL_STATE
  DISAGG --> PARALLEL_STATE
```
Sources: [python/sglang/srt/distributed/parallel_state.py:10-24](), [python/sglang/srt/runtime_context.py:137-170](), [python/sglang/srt/server_args.py:171-174]()

---

## 6.2. Distributed Execution Initialization and Rank Management

SGLang manages distributed environment initialization centrally through `parallel_state` and `bootstrap` [python/sglang/srt/distributed/bootstrap.py:89-110](). During model runner startup, it initializes communication groups corresponding to different parallelism dimensions.

- `init_distributed_environment()` sets up global and subgroup process groups [python/sglang/srt/distributed/parallel_state.py:10-24]().
- `GroupCoordinator` handles communication contexts and collective operations [python/sglang/srt/distributed/parallel_state.py:176-190]().
- Ranks and parallel widths are derived systematically via `derive_spawn_ranks` and `parallel_widths_of` [python/sglang/srt/runtime_context.py:106-170]().
- Coordinate calculation: `WORLD_rank = ep_join_rank_offset + tp_size * pp_rank + tp_rank` [python/sglang/srt/runtime_context.py:95-103]().

### Diagram: Distributed Initialization Sequence
```mermaid
sequenceDiagram
  participant Scheduler as "Scheduler"
  participant ModelRunner as "ModelRunner"
  participant Bootstrap as "bootstrap.py"
  participant ParallelState as "parallel_state.py"
  participant TorchDist as "torch.distributed"

  Scheduler->>ModelRunner: "init_parallel_runtime()"
  ModelRunner->>Bootstrap: "init_parallel_runtime() (python/sglang/srt/distributed/bootstrap.py)"
  Bootstrap->>ParallelState: "init_distributed_environment() (python/sglang/srt/distributed/parallel_state.py)"
  ParallelState->>TorchDist: "init_process_group() for WORLD"
  Bootstrap->>ParallelState: "initialize_model_parallel() (python/sglang/srt/distributed/parallel_state.py)"
  ParallelState->>ParallelState: "Create GroupCoordinators for TP, PP, EP, DP, CP"
  ModelRunner->>Scheduler: "Return communication groups and ranks"
```
Sources: [python/sglang/srt/distributed/parallel_state.py:10-24](), [python/sglang/srt/runtime_context.py:95-170](), [python/sglang/srt/distributed/bootstrap.py]()

---

## 6.3. Tensor and Pipeline Parallelism

Tensor Parallelism (TP) shards large weights and activations along tensor dimensions using NCCL, RCCL, or HCCL collectives [python/sglang/srt/distributed/parallel_state.py:185-198](). Pipeline Parallelism (PP) breaks model layers into sequential stages to execute deep architectures across multiple devices. Custom operations like `inplace_all_reduce` and `outplace_all_reduce` perform low-latency communication across ranks [python/sglang/srt/distributed/parallel_state.py:185-198]().

For details, see [Tensor and Pipeline Parallelism](#6.1).

Sources: [python/sglang/srt/distributed/parallel_state.py:185-198]()

---

## 6.4. Expert Parallelism for MoE Models

Expert Parallelism (EP) distributes Mixture-of-Experts layers across devices. Token dispatch utilizes specialized backends such as DeepEP, Mooncake, NIXL, and MORI, configured via `ExecMoe` [python/sglang/srt/server_args.py:153](). Expert Load Balancing (EPLB) and elastic scaling handle dynamic rebalancing and rank fault recovery via `ElasticEPStateManager` [python/sglang/srt/layers/dp_attention.py:23-26]().

### Diagram: Expert Parallelism Code Mapping
```mermaid
graph TB
  subgraph EPParallelism ["Expert Parallelism Code Entities"]
    InitMP["initialize_model_parallel() \n(python/sglang/srt/distributed/parallel_state.py)"]
    AllReduce["inplace_all_reduce() \n(python/sglang/srt/distributed/parallel_state.py)"]
    EPConfig["ExecMoe (python/sglang/srt/arg_groups/fields/exec_.py)"]
    ElasticEP["ElasticEPStateManager \n(python/sglang/srt/elastic_ep/topology.py)"]
  end

  InitMP --> AllReduce
  EPConfig --> InitMP
  ElasticEP --> InitMP
```
For details, see [Expert Parallelism for MoE Models](#6.2).

Sources: [python/sglang/srt/distributed/parallel_state.py:10-24](), [python/sglang/srt/server_args.py:153](), [python/sglang/srt/elastic_ep/topology.py]()

---

## 6.5. Data Parallelism and DP Attention

Data Parallelism (DP) replicates or shards request batches across execution units. DP Attention implements fine-grained token-level sharding for attention computations across attention-DP replicas [python/sglang/srt/layers/dp_attention.py:60-70](). Padding modes (`MAX_LEN`, `SUM_LEN`) control token batching for DP communication [python/sglang/srt/layers/dp_attention.py:152-197](). Context Parallelism (CP/DCP) layers on top for long-context execution, configured via `Parallel.attn_cp_size` and `Parallel.dcp_size` [python/sglang/srt/runtime_context.py:137-170]().

For details, see [Data Parallelism and DP Attention](#6.3).

Sources: [python/sglang/srt/layers/dp_attention.py:60-197](), [python/sglang/srt/runtime_context.py:137-170]()

---

## 6.6. Prefill-Decode Disaggregation

Prefill-Decode disaggregation separates prefill and decode workloads onto dedicated worker pools or clusters for independent scaling and memory management. This is configured via `Disagg.disaggregation_mode` [python/sglang/srt/arg_groups/fields/disagg.py]() in `ServerArgs` [python/sglang/srt/server_args.py:145](). It is coordinated via bootstrap servers and KV cache transfer backends (e.g., Mooncake, NIXL, MORI), and supports PD-Multiplexing for dynamic role switching managed by `role_switch` [python/sglang/srt/disaggregation/role_switch.py]().

For details, see [Prefill-Decode Disaggregation](#6.4).

Sources: [python/sglang/srt/arg_groups/fields/disagg.py](), [python/sglang/srt/server_args.py:145](), [python/sglang/srt/disaggregation/role_switch.py]()

---

## Child Pages for Detailed Design and Usage

- [Tensor and Pipeline Parallelism](#6.1)
- [Expert Parallelism for MoE Models](#6.2)
- [Data Parallelism and DP Attention](#6.3)
- [Prefill-Decode Disaggregation](#6.4)

---


<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · page 5 Distributed Training · fetched 2026-11-19 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/pir/dialect/distributed/transforms/dist_to_dense_pass.cc](paddle/fluid/pir/dialect/distributed/transforms/dist_to_dense_pass.cc)
- [paddle/fluid/pir/dialect/op_generator/ops_api_gen.py](paddle/fluid/pir/dialect/op_generator/ops_api_gen.py)
- [paddle/fluid/pir/dialect/operator/utils/utils.cc](paddle/fluid/pir/dialect/operator/utils/utils.cc)
- [paddle/fluid/pir/serialize_deserialize/patch/0.yaml](paddle/fluid/pir/serialize_deserialize/patch/0.yaml)
- [paddle/fluid/pybind/auto_parallel_py.cc](paddle/fluid/pybind/auto_parallel_py.cc)
- [paddle/fluid/pybind/pir.cc](paddle/fluid/pybind/pir.cc)
- [paddle/phi/core/compat/op_utils.h](paddle/phi/core/compat/op_utils.h)
- [paddle/phi/core/distributed/auto_parallel/inferspmd_utils.cc](paddle/phi/core/distributed/auto_parallel/inferspmd_utils.cc)
- [paddle/phi/core/distributed/auto_parallel/inferspmd_utils.h](paddle/phi/core/distributed/auto_parallel/inferspmd_utils.h)
- [paddle/phi/infermeta/backward.cc](paddle/phi/infermeta/backward.cc)
- [paddle/phi/infermeta/backward.h](paddle/phi/infermeta/backward.h)
- [paddle/phi/infermeta/binary.cc](paddle/phi/infermeta/binary.cc)
- [paddle/phi/infermeta/binary.h](paddle/phi/infermeta/binary.h)
- [paddle/phi/infermeta/multiary.cc](paddle/phi/infermeta/multiary.cc)
- [paddle/phi/infermeta/multiary.h](paddle/phi/infermeta/multiary.h)
- [paddle/phi/infermeta/spmd_rules/put_along_axis.cc](paddle/phi/infermeta/spmd_rules/put_along_axis.cc)
- [paddle/phi/infermeta/spmd_rules/put_along_axis.h](paddle/phi/infermeta/spmd_rules/put_along_axis.h)
- [paddle/phi/infermeta/spmd_rules/rules.cc](paddle/phi/infermeta/spmd_rules/rules.cc)
- [paddle/phi/infermeta/spmd_rules/rules.h](paddle/phi/infermeta/spmd_rules/rules.h)
- [paddle/phi/infermeta/spmd_rules/topk.cc](paddle/phi/infermeta/spmd_rules/topk.cc)
- [paddle/phi/infermeta/spmd_rules/topk.h](paddle/phi/infermeta/spmd_rules/topk.h)
- [paddle/phi/infermeta/ternary.cc](paddle/phi/infermeta/ternary.cc)
- [paddle/phi/infermeta/ternary.h](paddle/phi/infermeta/ternary.h)
- [paddle/phi/infermeta/unary.cc](paddle/phi/infermeta/unary.cc)
- [paddle/phi/infermeta/unary.h](paddle/phi/infermeta/unary.h)
- [paddle/phi/kernels/gpu/nop_kernel.cu](paddle/phi/kernels/gpu/nop_kernel.cu)
- [paddle/phi/ops/yaml/backward.yaml](paddle/phi/ops/yaml/backward.yaml)
- [paddle/phi/ops/yaml/inconsistent/dygraph_backward.yaml](paddle/phi/ops/yaml/inconsistent/dygraph_backward.yaml)
- [paddle/phi/ops/yaml/inconsistent/dygraph_ops.yaml](paddle/phi/ops/yaml/inconsistent/dygraph_ops.yaml)
- [paddle/phi/ops/yaml/inconsistent/static_backward.yaml](paddle/phi/ops/yaml/inconsistent/static_backward.yaml)
- [paddle/phi/ops/yaml/inconsistent/static_ops.yaml](paddle/phi/ops/yaml/inconsistent/static_ops.yaml)
- [paddle/phi/ops/yaml/inconsistent/update_ops.yaml](paddle/phi/ops/yaml/inconsistent/update_ops.yaml)
- [paddle/phi/ops/yaml/legacy/backward_exclude.yaml](paddle/phi/ops/yaml/legacy/backward_exclude.yaml)
- [paddle/phi/ops/yaml/legacy/ops_exclude.yaml](paddle/phi/ops/yaml/legacy/ops_exclude.yaml)
- [paddle/phi/ops/yaml/legacy/static_backward.yaml](paddle/phi/ops/yaml/legacy/static_backward.yaml)
- [paddle/phi/ops/yaml/legacy/static_ops.yaml](paddle/phi/ops/yaml/legacy/static_ops.yaml)
- [paddle/phi/ops/yaml/op_compat.yaml](paddle/phi/ops/yaml/op_compat.yaml)
- [python/paddle/distributed/auto_parallel/api.py](python/paddle/distributed/auto_parallel/api.py)
- [python/paddle/distributed/auto_parallel/constants.py](python/paddle/distributed/auto_parallel/constants.py)
- [python/paddle/distributed/auto_parallel/sharding.py](python/paddle/distributed/auto_parallel/sharding.py)
- [python/paddle/distributed/auto_parallel/static/dist_context.py](python/paddle/distributed/auto_parallel/static/dist_context.py)
- [python/paddle/distributed/auto_parallel/static/dist_op.py](python/paddle/distributed/auto_parallel/static/dist_op.py)
- [python/paddle/distributed/auto_parallel/static/engine.py](python/paddle/distributed/auto_parallel/static/engine.py)
- [python/paddle/distributed/auto_parallel/static/helper.py](python/paddle/distributed/auto_parallel/static/helper.py)
- [python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py](python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py)
- [python/paddle/distributed/auto_parallel/static/parallelizer_v2.py](python/paddle/distributed/auto_parallel/static/parallelizer_v2.py)
- [python/paddle/distributed/auto_parallel/static/pir_pass.py](python/paddle/distributed/auto_parallel/static/pir_pass.py)
- [python/paddle/distributed/auto_parallel/static/utils.py](python/paddle/distributed/auto_parallel/static/utils.py)
- [python/paddle/distributed/passes/__init__.py](python/paddle/distributed/passes/__init__.py)
- [python/paddle/distributed/passes/auto_parallel_gradient_merge.py](python/paddle/distributed/passes/auto_parallel_gradient_merge.py)
- [python/paddle/distributed/passes/auto_parallel_master_grad.py](python/paddle/distributed/passes/auto_parallel_master_grad.py)
- [python/paddle/distributed/passes/pass_utils.py](python/paddle/distributed/passes/pass_utils.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/__init__.py](python/paddle/distributed/passes/pipeline_scheduler_pass/__init__.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_1f1b.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_1f1b.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_eager_1f1b.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_eager_1f1b.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_fthenb.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_fthenb.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_pass_base.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_pass_base.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_vpp.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_vpp.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_zero_bubble.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_zero_bubble.py)
- [python/paddle/jit/dy2static/pir_partial_program.py](python/paddle/jit/dy2static/pir_partial_program.py)
- [python/paddle/jit/dy2static/utils.py](python/paddle/jit/dy2static/utils.py)
- [python/paddle/jit/marker.py](python/paddle/jit/marker.py)
- [test/auto_parallel/hybrid_strategy/semi_auto_llama_dataloader.py](test/auto_parallel/hybrid_strategy/semi_auto_llama_dataloader.py)
- [test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_1.py](test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_1.py)
- [test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_2.py](test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_2.py)
- [test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_3.py](test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_3.py)
- [test/auto_parallel/pir/1F1B_pass_unittest_pir.py](test/auto_parallel/pir/1F1B_pass_unittest_pir.py)
- [test/auto_parallel/pir/CMakeLists.txt](test/auto_parallel/pir/CMakeLists.txt)
- [test/auto_parallel/pir/auto_parallel_double_triple_grad.py](test/auto_parallel/pir/auto_parallel_double_triple_grad.py)
- [test/auto_parallel/pir/mlp_demo.py](test/auto_parallel/pir/mlp_demo.py)
- [test/auto_parallel/pir/sharding_tensor_fusion_save_load.py](test/auto_parallel/pir/sharding_tensor_fusion_save_load.py)
- [test/auto_parallel/pir/test_auto_parallel_double_and_triple_grad.py](test/auto_parallel/pir/test_auto_parallel_double_and_triple_grad.py)
- [test/auto_parallel/pir/test_pipeline_scheduler_1f1b_pir.py](test/auto_parallel/pir/test_pipeline_scheduler_1f1b_pir.py)
- [test/auto_parallel/pir/test_pir_1f1b_plan.py](test/auto_parallel/pir/test_pir_1f1b_plan.py)
- [test/auto_parallel/pir/test_sharding_tensor_fusion_save_load.py](test/auto_parallel/pir/test_sharding_tensor_fusion_save_load.py)
- [test/auto_parallel/pir/test_static_pir_program.py](test/auto_parallel/pir/test_static_pir_program.py)
- [test/auto_parallel/pir/vpp_pass_unittest_pir.py](test/auto_parallel/pir/vpp_pass_unittest_pir.py)
- [test/auto_parallel/semi_auto_parallel_sharding_stage_1.py](test/auto_parallel/semi_auto_parallel_sharding_stage_1.py)
- [test/auto_parallel/semi_auto_parallel_sharding_stage_2.py](test/auto_parallel/semi_auto_parallel_sharding_stage_2.py)
- [test/auto_parallel/semi_auto_parallel_sharding_stage_3.py](test/auto_parallel/semi_auto_parallel_sharding_stage_3.py)
- [test/auto_parallel/spmd_rules/CMakeLists.txt](test/auto_parallel/spmd_rules/CMakeLists.txt)
- [test/auto_parallel/spmd_rules/test_put_along_axis_rule.py](test/auto_parallel/spmd_rules/test_put_along_axis_rule.py)
- [test/auto_parallel/spmd_rules/test_topk_rule.py](test/auto_parallel/spmd_rules/test_topk_rule.py)
- [test/cpp/auto_parallel/spmd_rule_test.cc](test/cpp/auto_parallel/spmd_rule_test.cc)
- [test/dygraph_to_static/test_convert_call.py](test/dygraph_to_static/test_convert_call.py)
- [test/ir/pir/translator/CMakeLists.txt](test/ir/pir/translator/CMakeLists.txt)
- [test/prim/prim/vjp/eager/test_comp_eager_pow_grad.py](test/prim/prim/vjp/eager/test_comp_eager_pow_grad.py)
- [test/sot/test_user_specified_dynamic_dims.py](test/sot/test_user_specified_dynamic_dims.py)
- [test/white_list/pir_op_test_white_list](test/white_list/pir_op_test_white_list)

</details>



## Purpose and Scope

This document describes PaddlePaddle's distributed training system, which enables training models across multiple devices and machines. The system provides automatic parallelization through the auto-parallel framework, supporting data parallelism, model parallelism (tensor and pipeline), and sharding strategies.

For general execution modes (eager, static, JIT), see [Execution Modes](#4). For inference-specific optimizations, see [Inference and Optimization](#6). For specific hardware backend support, see [Hardware Backends](#7).

The distributed training system consists of three main layers:
1. **User-facing APIs** for tensor distribution and strategy configuration
2. **Program transformation passes** that convert single-device programs to distributed programs
3. **Runtime execution and communication** handling distributed tensor operations

---

## System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        API["shard_tensor()<br/>reshard()<br/>DistAttr"]
        Strategy["Strategy<br/>ShardingConfig<br/>PipelineConfig"]
        Engine["Engine<br/>fit/evaluate/predict"]
    end
    
    subgraph "Distributed Context"
        DistContext["DistributedContext<br/>Tracks distributed attributes"]
        ProcessMesh["ProcessMesh<br/>Device topology"]
        DistTensor["DistTensor<br/>Tensor + placements"]
    end
    
    subgraph "Program Transformation"
        Mix2Dist["Mix2DistPass<br/>Add distribution info"]
        Partition["PartitionPass<br/>Split by devices"]
        Reshard["ReshardPass<br/>Insert communication"]
        Pipeline["PipelinePass<br/>1F1B, VPP schedules"]
    end
    
    subgraph "Communication Runtime"
        CollectiveOps["c_allreduce<br/>c_allgather<br/>c_reduce_scatter"]
        Backend["NCCL/BKCL/XCCL"]
    end
    
    API --> Engine
    Strategy --> Engine
    Engine --> DistContext
    DistContext --> Mix2Dist
    Mix2Dist --> Partition
    Partition --> Reshard
    Reshard --> Pipeline
    Pipeline --> CollectiveOps
    CollectiveOps --> Backend
    
    ProcessMesh -.defines.-> DistTensor
    DistTensor -.tracked by.-> DistContext
```

**Sources:** [python/paddle/distributed/auto_parallel/static/engine.py:99-158](), [python/paddle/distributed/auto_parallel/api.py:1-153]()

---

## Core Concepts

### DistTensor and Placements

A `DistTensor` is a tensor with distributed attributes that specify how it is partitioned across devices. The distribution is defined by `Placement` objects.

```mermaid
graph LR
    DistTensor["DistTensor"]
    ProcessMesh["ProcessMesh<br/>[[0,1,2,3]]"]
    Placements["Placements<br/>[Shard(0), Replicate()]"]
    
    DistTensor --> ProcessMesh
    DistTensor --> Placements
    
    Shard["Shard(dim)<br/>Split along dimension"]
    Replicate["Replicate()<br/>Copy to all devices"]
    Partial["Partial()<br/>Incomplete tensor"]
    
    Placements --> Shard
    Placements --> Replicate
    Placements --> Partial
```

Key classes:
- **`DistAttr`**: Specifies mesh and sharding specs [python/paddle/distributed/auto_parallel/api.py:177-240]()
- **`shard_tensor()`**: Creates a DistTensor from data [python/paddle/distributed/auto_parallel/api.py:245-389]()
- **`reshard()`**: Converts tensor between distributions [python/paddle/distributed/auto_parallel/api.py:829-880]()

**Sources:** [python/paddle/distributed/auto_parallel/api.py:177-389](), [paddle/fluid/pybind/pir.cc:36-39]()

### ProcessMesh

`ProcessMesh` describes the Cartesian topology of devices used for parallelism.

| Property | Description | Example |
|----------|-------------|---------|
| `shape` | Dimensions of device grid | `[2, 4]` for 2×4 grid |
| `process_ids` | Device IDs in grid | `[0,1,2,3,4,5,6,7]` |
| `dim_names` | Names for each dimension | `["dp", "mp"]` |

**Sources:** [python/paddle/distributed/auto_parallel/api.py:196-231](), [paddle/phi/core/distributed/auto_parallel/process_mesh.h:68-70]()

### SPMD Rules

SPMD (Single Program Multiple Data) rules define how operations are distributed. Each operator has forward and backward SPMD rules.

```mermaid
graph TB
    OpDef["Operator Definition<br/>matmul(x, y)"]
    SPMDRule["SPMD Rule<br/>MatmulInferSpmd"]
    
    InputDistAttr["Input DistAttrs<br/>x: [Shard(0), None]<br/>y: [None, Shard(1)]"]
    OutputDistAttr["Output DistAttr<br/>out: [Shard(0), Shard(1)]"]
    
    OpDef --> SPMDRule
    InputDistAttr --> SPMDRule
    SPMDRule --> OutputDistAttr
    
    InferMeta["InferMeta<br/>Shape inference"]
    SPMDRule -.parallel to.-> InferMeta
```

SPMD rule registration: [paddle/phi/infermeta/spmd_rules/rules.cc:36-39]()

Common SPMD rules:
- `MatmulInferSpmd`: Matrix multiplication parallelization
- `ElementwiseBinaryInferSpmd`: Elementwise ops (add, mul, etc.)
- `ReductionInferSpmd`: Reduction ops (sum, mean, etc.)
- `ConcatGradInferSpmdDynamic`: Gradient of concatenation

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:1-195](), [paddle/phi/infermeta/spmd_rules/rules.h:1-217]()

### DistributedContext

`DistributedContext` maintains the distributed attributes for all tensors and operations in a program.

**Sources:** [python/paddle/distributed/auto_parallel/static/dist_context.py:1-100](), [python/paddle/distributed/auto_parallel/static/engine.py:252-253]()

---

## User-Facing APIs

### Tensor Distribution APIs

#### `shard_tensor()`

Creates a distributed tensor by annotating distribution attributes:

```python
# Function signature (simplified)
def shard_tensor(
    data: Tensor,
    mesh: ProcessMesh,
    placements: Sequence[Placement]
) -> Tensor
```

**Implementation flow:**
1. Create dense tensor from data [python/paddle/distributed/auto_parallel/api.py:303-328]()
2. For dynamic mode: Initialize `EagerParamBase` with mesh/placements [python/paddle/distributed/auto_parallel/api.py:330-371]()
3. For PIR mode: Call `paddle._C_ops.shard_tensor()` [python/paddle/distributed/auto_parallel/api.py:380-384]()

**Sources:** [python/paddle/distributed/auto_parallel/api.py:245-389]()

#### `reshard()`

Converts a tensor from one distribution to another, inserting necessary communication:

```mermaid
graph LR
    Input["DistTensor<br/>[Shard(0), Replicate()]"]
    Reshard["reshard()"]
    Output["DistTensor<br/>[Replicate(), Shard(1)]"]
    
    Input --> Reshard
    Reshard --> Output
    
    Reshard -.inserts.-> AllGather["c_allgather<br/>on dim 0"]
    Reshard -.inserts.-> AllToAll["c_alltoall<br/>to shard dim 1"]
```

Key reshard functions:
- `choose_reshard_func()`: Selects appropriate reshard implementation [python/paddle/distributed/auto_parallel/static/reshard_funcs/base_reshard_func.py:1-100]()
- Registered implementations in `reshard_funcs/` directory

**Sources:** [python/paddle/distributed/auto_parallel/api.py:829-880](), [python/paddle/distributed/auto_parallel/static/pir_pass.py:58-84]()

### Strategy Configuration

The `Strategy` class configures parallelization behaviors:

| Strategy Component | Purpose | Key Options |
|-------------------|---------|-------------|
| `sharding` | ZeRO-style optimizer sharding | `stage`, `degree` |
| `pipeline` | Pipeline parallelism | `enable`, `accumulate_steps`, `schedule_mode` |
| `gradient_merge` | Gradient accumulation | `enable`, `k_steps` |
| `amp` | Mixed precision training | `enable`, `dtype` |
| `recompute` | Activation checkpointing | `enable`, `checkpoints` |

**Sources:** [python/paddle/distributed/auto_parallel/static/engine.py:160-229]()

### Engine API

The `Engine` class provides high-level training orchestration:

```mermaid
graph TB
    Init["Engine.__init__<br/>model, loss, optimizer, strategy"]
    Prepare["_prepare_*()<br/>Build distributed program"]
    Execute["fit/evaluate/predict<br/>Run training/inference"]
    
    Init --> Prepare
    Prepare --> Execute
    
    Prepare --> Mix2Dist["apply_mix2dist_pass"]
    Prepare --> Partition["apply_partition_pass"]
    Prepare --> Reshard["ReshardPasses"]
    Prepare --> Pipeline["pipeline_pass"]
```

Key methods:
- `fit()`: Training loop with data loader [python/paddle/distributed/auto_parallel/static/engine.py:800-900]()
- `evaluate()`: Evaluation without gradient computation
- `predict()`: Inference mode
- `save()/load()`: Distributed checkpoint management

**Sources:** [python/paddle/distributed/auto_parallel/static/engine.py:99-400]()

---

## Program Transformation Pipeline

The transformation pipeline converts a single-device PIR program into a distributed program through multiple passes.

```mermaid
graph TB
    Input["Input Program<br/>Single-device PIR"]
    
    Mix2Dist["Mix2DistPass<br/>Annotate dist attrs"]
    Partition["PartitionPass<br/>Partition by mesh"]
    Reshard["ReshardPass<br/>Insert communication"]
    GradMerge["GradientMergePass<br/>Accumulation"]
    Pipeline["PipelinePass<br/>Schedule stages"]
    
    Output["Distributed Program<br/>Ready for execution"]
    
    Input --> Mix2Dist
    Mix2Dist --> Partition
    Partition --> Reshard
    Reshard --> GradMerge
    GradMerge --> Pipeline
    Pipeline --> Output
```

**Sources:** [python/paddle/distributed/auto_parallel/static/pir_pass.py:1-100]()

### Mix2Dist Pass

Converts a "mixed" program (containing both dense and distributed tensors) to a fully distributed program by propagating distribution attributes.

**Implementation:** `apply_mix2dist_pass()` [python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py:1-200]()

**Process:**
1. Initialize dist attrs for inputs [python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py:50-100]()
2. Propagate forward through SPMD rules
3. Complete missing attributes using defaults

**Sources:** [python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py:1-300]()

### Partition Pass

Splits the program across devices according to process mesh and applies resharding.

```mermaid
graph TB
    Program["PIR Program"]
    
    ScanOps["Scan all operations"]
    CheckAttr["Check op.dist_attr"]
    
    ScanOps --> CheckAttr
    
    ReshardOperand["reshard_single_value()<br/>Insert reshard for operands"]
    UpdateResult["Set result dist_attr"]
    
    CheckAttr --> ReshardOperand
    ReshardOperand --> UpdateResult
    
    FoldReshard["Fold consecutive reshards<br/>prev_reshard + new_reshard"]
    
    ReshardOperand -.optimizes.-> FoldReshard
```

**Key functions:**
- `apply_partition_pass()`: Main entry point [python/paddle/distributed/auto_parallel/static/pir_pass.py:112-148]()
- `reshard_single_value()`: Inserts reshard ops [python/paddle/distributed/auto_parallel/static/pir_pass.py:58-84]()
- `reshard_combine_value()`: Handles TensorList resharding [python/paddle/distributed/auto_parallel/static/pir_pass.py:86-109]()

**Sources:** [python/paddle/distributed/auto_parallel/static/pir_pass.py:58-200]()

### Reshard Pass

Inserts communication operations to convert tensors between different distributions.

**Reshard function selection:** [python/paddle/distributed/auto_parallel/static/reshard_funcs/base_reshard_func.py:1-100]()

Common reshard patterns:

| From | To | Communication |
|------|----|-----------------|
| `Shard(0)` | `Replicate()` | `c_allgather` on dim 0 |
| `Replicate()` | `Shard(0)` | `c_split` on dim 0 |
| `Shard(0)` | `Shard(1)` | `c_alltoall` |
| `Partial()` | `Replicate()` | `c_allreduce_sum` |

**Sources:** [python/paddle/distributed/auto_parallel/static/reshard_funcs/base_reshard_func.py:1-200](), [python/paddle/distributed/auto_parallel/static/pir_pass.py:58-84]()

### Pipeline Pass

Implements pipeline parallelism with various scheduling strategies.

**Schedule modes:**
- **1F1B** (One Forward One Backward): Interleaves forward and backward [python/paddle/distributed/auto_parallel/static/pir_pass.py:74]()
- **VPP** (Virtual Pipeline Parallel): Multiple stages per device
- **Zero-Bubble**: Optimized scheduling to minimize idle time

**Process:**
1. Split program into pipeline stages by `ProcessMesh`
2. Insert `send`/`recv` operations between stages
3. Apply scheduling algorithm
4. Handle gradient synchronization

**Sources:** [python/paddle/distributed/auto_parallel/static/pir_pass.py:74-76](), [python/paddle/distributed/auto_parallel/static/engine.py:278-290]()

---

## Communication Primitives

### Collective Operations

PaddlePaddle provides wrappers around hardware-specific collective communication libraries.

```mermaid
graph TB
    subgraph "Python API"
        AllReduce["dist.all_reduce()"]
        AllGather["dist.all_gather()"]
        ReduceScatter["dist.reduce_scatter()"]
        Broadcast["dist.broadcast()"]
        Send["dist.send()"]
        Recv["dist.recv()"]
    end
    
    subgraph "PIR Operations"
        CAllReduce["c_allreduce"]
        CAllGather["c_allgather"]
        CReduceScatter["c_reduce_scatter"]
        CBroadcast["c_broadcast"]
        CSend["c_send"]
        CRecv["c_recv"]
    end
    
    subgraph "Backend Implementation"
        NCCL["NCCL<br/>NVIDIA GPUs"]
        BKCL["BKCL<br/>Baidu Kunlun"]
        XCCL["XCCL<br/>Custom devices"]
    end
    
    AllReduce --> CAllReduce
    AllGather --> CAllGather
    ReduceScatter --> CReduceScatter
    
    CAllReduce --> NCCL
    CAllGather --> NCCL
    CReduceScatter --> NCCL
    
    CAllReduce --> BKCL
    CAllGather --> BKCL
    
    CAllReduce --> XCCL
```

**Operation implementations:**
- AllReduce: [paddle/phi/infermeta/unary.cc:145-148]()
- AllGather: [paddle/phi/infermeta/unary.cc:137-143]()
- AllToAll: [paddle/phi/infermeta/unary.cc:150-155]()

**Sources:** [paddle/phi/infermeta/unary.cc:137-155]()

### Process Groups

Process groups define communication collectives:

**Key functions:**
- `new_process_group()`: Creates communication group [python/paddle/distributed/auto_parallel/static/process_group.py:1-100]()
- `get_process_group()`: Retrieves existing group

**Sources:** [python/paddle/distributed/auto_parallel/static/pir_pass.py:78]()

### Communication Backend Selection

Backend selection based on device type:

| Device | Backend | Library |
|--------|---------|---------|
| CUDA | NCCL | `libnccl.so` |
| XPU (Kunlun) | BKCL | `libbkcl.so` |
| Custom | XCCL | Device-specific |

**Sources:** [python/paddle/distributed/auto_parallel/api.py:1-100]()

---

## Execution

### Distributed Executor

The distributed executor runs the transformed program:

```mermaid
graph TB
    Executor["Executor"]
    Program["Distributed Program"]
    Scope["Scope<br/>Variable storage"]
    
    Executor --> Run["run()<br/>Execute program"]
    Program --> Run
    Scope --> Run
    
    Run --> Schedule["Instruction scheduling"]
    Schedule --> Kernel["Kernel dispatch"]
    Kernel --> Comm["Communication ops"]
```

**Execution flow:**
1. Build execution plan from PIR program [python/paddle/distributed/auto_parallel/static/engine.py:500-600]()
2. Initialize distributed tensors on each device
3. Execute operations in topological order
4. Handle communication synchronization
5. Accumulate gradients if using gradient merge

**Sources:** [python/paddle/distributed/auto_parallel/static/engine.py:400-800]()

### Gradient Accumulation

For pipeline parallelism and gradient merge:

**GradientMergePass:** [python/paddle/distributed/passes/auto_parallel_gradient_merge.py:1-100]()

**Process:**
1. Wrap gradient computation in accumulation loop
2. Scale gradients by accumulation steps
3. Apply optimizer update after k steps

**Sources:** [python/paddle/distributed/passes/auto_parallel_gradient_merge.py:1-200](), [python/paddle/distributed/auto_parallel/static/engine.py:273-282]()

---

## SPMD Rule System

SPMD rules are registered for each operator to define distribution semantics.

```mermaid
graph TB
    OpYAML["ops.yaml<br/>Operator definition"]
    SPMDAttr["spmd_rule attribute<br/>MatmulInferSpmd"]
    
    OpYAML --> SPMDAttr
    
    Forward["Forward SPMD Rule<br/>Input attrs → Output attrs"]
    Backward["Backward SPMD Rule<br/>Output grad attrs → Input grad attrs"]
    
    SPMDAttr --> Forward
    SPMDAttr --> Backward
    
    Register["PD_REGISTER_SPMD_RULE"]
    Forward --> Register
    Backward --> Register
```

**Registration:** [paddle/phi/infermeta/spmd_rules/rules.cc:36-150]()

Example: Matmul SPMD rule
- Forward: `MatmulInferSpmd` determines output sharding from input shardings
- Backward: `MatmulGradInferSpmd` determines gradient shardings

**Key SPMD rule files:**
- Matmul: [paddle/phi/infermeta/spmd_rules/matmul.h](), [paddle/phi/infermeta/spmd_rules/matmul.cc]()
- Elementwise: [paddle/phi/infermeta/spmd_rules/elementwise.h]()
- Reduction: [paddle/phi/infermeta/spmd_rules/reduction.h]()

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:1-200](), [paddle/phi/infermeta/spmd_rules/rules.h:1-217](), [test/cpp/auto_parallel/spmd_rule_test.cc:22-100]()

---

## Integration with PIR

The distributed system is integrated with PaddlePaddle's Program Intermediate Representation (PIR).

### Distributed Attributes in PIR

```mermaid
graph LR
    Value["pir::Value"]
    DistAttr["TensorDistAttr<br/>process_mesh<br/>dims_mapping"]
    OpDistAttr["OperationDistAttr<br/>operand attrs<br/>result attrs"]
    
    Value -.has.-> DistAttr
    Operation["pir::Operation"] -.has.-> OpDistAttr
    
    OpDistAttr --> OperandAttrs["operand(i).dist_attr"]
    OpDistAttr --> ResultAttrs["result(i).dist_attr"]
```

**Key functions:**
- `value.dist_attr()`: Get distribution attribute [paddle/fluid/pybind/pir.cc:1]()
- `op.dist_attr`: Operation's distribution attributes [python/paddle/distributed/auto_parallel/static/pir_pass.py:120-128]()

**Sources:** [paddle/fluid/pybind/pir.cc:36-49](), [python/paddle/distributed/auto_parallel/static/pir_pass.py:112-148]()

### Distributed Operations

Special PIR operations for distributed execution:

| Operation | Purpose |
|-----------|---------|
| `dist_op.reshard` | Reshard tensor to new distribution |
| `dist_op.shard_tensor` | Create distributed tensor |
| `c_allreduce` | All-reduce communication |
| `c_allgather` | All-gather communication |
| `c_reduce_scatter` | Reduce-scatter communication |
| `c_send` | Point-to-point send |
| `c_recv` | Point-to-point receive |

**Sources:** [paddle/fluid/pir/dialect/distributed/ir/dist_dialect.h](), [python/paddle/distributed/auto_parallel/static/pir_pass.py:58-110]()

---

## Configuration and Debugging

### Environment Variables

Key environment flags:

| Flag | Purpose | Default |
|------|---------|---------|
| `FLAGS_enable_pir_api` | Enable PIR mode | `true` |
| `CUDA_MODULE_LOADING` | CUDA loading mode | Must not be `LAZY` for 1F1B |
| `FLAGS_new_executor_sequential_run` | Sequential execution | `1` |

**Sources:** [python/paddle/distributed/auto_parallel/static/engine.py:275-294]()

### Logging and Profiling

**DistributedContext tracking:**
- Maintains mapping of tensors/ops to distributed attributes
- Used for debugging distribution decisions

**Pass verification:**
- `check_chunk_id()`: Verifies pipeline stage assignments [python/paddle/distributed/auto_parallel/static/pir_pass.py:71-72]()
- `complete_chunk_id()`: Completes missing stage assignments [python/paddle/distributed/auto_parallel/static/pir_pass.py:72-73]()

**Sources:** [python/paddle/distributed/auto_parallel/static/pir_pass.py:49-80](), [python/paddle/distributed/auto_parallel/static/engine.py:231-244]()

---


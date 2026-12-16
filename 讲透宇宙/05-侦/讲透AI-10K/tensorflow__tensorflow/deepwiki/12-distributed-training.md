<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 12 Distributed Training · fetched 2026-11-19 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/official/containers/ml_build/rbe_nvidia.packages.txt](ci/official/containers/ml_build/rbe_nvidia.packages.txt)
- [tensorflow/compiler/jit/xla_device_ops.h](tensorflow/compiler/jit/xla_device_ops.h)
- [tensorflow/core/api_def/base_api/api_def_AnonymousIteratorV3.pbtxt](tensorflow/core/api_def/base_api/api_def_AnonymousIteratorV3.pbtxt)
- [tensorflow/python/autograph/STYLE_GUIDE.md](tensorflow/python/autograph/STYLE_GUIDE.md)
- [tensorflow/python/distribute/BUILD](tensorflow/python/distribute/BUILD)
- [tensorflow/python/distribute/cluster_resolver/cluster_resolver_test.py](tensorflow/python/distribute/cluster_resolver/cluster_resolver_test.py)
- [tensorflow/python/distribute/cluster_resolver/tfconfig_cluster_resolver.py](tensorflow/python/distribute/cluster_resolver/tfconfig_cluster_resolver.py)
- [tensorflow/python/distribute/cluster_resolver/tfconfig_cluster_resolver_test.py](tensorflow/python/distribute/cluster_resolver/tfconfig_cluster_resolver_test.py)
- [tensorflow/python/distribute/collective_all_reduce_strategy.py](tensorflow/python/distribute/collective_all_reduce_strategy.py)
- [tensorflow/python/distribute/collective_all_reduce_strategy_test.py](tensorflow/python/distribute/collective_all_reduce_strategy_test.py)
- [tensorflow/python/distribute/coordinator/BUILD](tensorflow/python/distribute/coordinator/BUILD)
- [tensorflow/python/distribute/coordinator/cluster_coordinator.py](tensorflow/python/distribute/coordinator/cluster_coordinator.py)
- [tensorflow/python/distribute/coordinator/cluster_coordinator_test.py](tensorflow/python/distribute/coordinator/cluster_coordinator_test.py)
- [tensorflow/python/distribute/coordinator/coordinator_context.py](tensorflow/python/distribute/coordinator/coordinator_context.py)
- [tensorflow/python/distribute/coordinator/fault_tolerance_coordination_service_test.py](tensorflow/python/distribute/coordinator/fault_tolerance_coordination_service_test.py)
- [tensorflow/python/distribute/coordinator/fault_tolerance_test.py](tensorflow/python/distribute/coordinator/fault_tolerance_test.py)
- [tensorflow/python/distribute/coordinator/get_task_states_test.py](tensorflow/python/distribute/coordinator/get_task_states_test.py)
- [tensorflow/python/distribute/coordinator/metric_utils.py](tensorflow/python/distribute/coordinator/metric_utils.py)
- [tensorflow/python/distribute/coordinator/metric_utils_test.py](tensorflow/python/distribute/coordinator/metric_utils_test.py)
- [tensorflow/python/distribute/coordinator/remote_value.py](tensorflow/python/distribute/coordinator/remote_value.py)
- [tensorflow/python/distribute/coordinator/utils.py](tensorflow/python/distribute/coordinator/utils.py)
- [tensorflow/python/distribute/coordinator/values.py](tensorflow/python/distribute/coordinator/values.py)
- [tensorflow/python/distribute/coordinator/watchdog.py](tensorflow/python/distribute/coordinator/watchdog.py)
- [tensorflow/python/distribute/coordinator/watchdog_test.py](tensorflow/python/distribute/coordinator/watchdog_test.py)
- [tensorflow/python/distribute/cross_device_ops.py](tensorflow/python/distribute/cross_device_ops.py)
- [tensorflow/python/distribute/cross_device_ops_test.py](tensorflow/python/distribute/cross_device_ops_test.py)
- [tensorflow/python/distribute/cross_device_utils.py](tensorflow/python/distribute/cross_device_utils.py)
- [tensorflow/python/distribute/cross_device_utils_test.py](tensorflow/python/distribute/cross_device_utils_test.py)
- [tensorflow/python/distribute/custom_training_loop_input_test.py](tensorflow/python/distribute/custom_training_loop_input_test.py)
- [tensorflow/python/distribute/distribute_coordinator_test.py](tensorflow/python/distribute/distribute_coordinator_test.py)
- [tensorflow/python/distribute/distribute_lib.py](tensorflow/python/distribute/distribute_lib.py)
- [tensorflow/python/distribute/distribute_utils.py](tensorflow/python/distribute/distribute_utils.py)
- [tensorflow/python/distribute/distribute_utils_test.py](tensorflow/python/distribute/distribute_utils_test.py)
- [tensorflow/python/distribute/input_lib.py](tensorflow/python/distribute/input_lib.py)
- [tensorflow/python/distribute/input_lib_test.py](tensorflow/python/distribute/input_lib_test.py)
- [tensorflow/python/distribute/integration_test/mwms_peer_failure_test.py](tensorflow/python/distribute/integration_test/mwms_peer_failure_test.py)
- [tensorflow/python/distribute/metrics_v1_test.py](tensorflow/python/distribute/metrics_v1_test.py)
- [tensorflow/python/distribute/mirrored_run.py](tensorflow/python/distribute/mirrored_run.py)
- [tensorflow/python/distribute/mirrored_strategy.py](tensorflow/python/distribute/mirrored_strategy.py)
- [tensorflow/python/distribute/mirrored_strategy_test.py](tensorflow/python/distribute/mirrored_strategy_test.py)
- [tensorflow/python/distribute/mirrored_values_test.py](tensorflow/python/distribute/mirrored_values_test.py)
- [tensorflow/python/distribute/mirrored_variable_test.py](tensorflow/python/distribute/mirrored_variable_test.py)
- [tensorflow/python/distribute/moving_averages_test.py](tensorflow/python/distribute/moving_averages_test.py)
- [tensorflow/python/distribute/multi_worker_test_base.py](tensorflow/python/distribute/multi_worker_test_base.py)
- [tensorflow/python/distribute/multi_worker_util.py](tensorflow/python/distribute/multi_worker_util.py)
- [tensorflow/python/distribute/one_device_strategy.py](tensorflow/python/distribute/one_device_strategy.py)
- [tensorflow/python/distribute/one_device_strategy_test.py](tensorflow/python/distribute/one_device_strategy_test.py)
- [tensorflow/python/distribute/parameter_server_strategy.py](tensorflow/python/distribute/parameter_server_strategy.py)
- [tensorflow/python/distribute/parameter_server_strategy_test.py](tensorflow/python/distribute/parameter_server_strategy_test.py)
- [tensorflow/python/distribute/parameter_server_strategy_v2.py](tensorflow/python/distribute/parameter_server_strategy_v2.py)
- [tensorflow/python/distribute/parameter_server_strategy_v2_test.py](tensorflow/python/distribute/parameter_server_strategy_v2_test.py)
- [tensorflow/python/distribute/ps_values.py](tensorflow/python/distribute/ps_values.py)
- [tensorflow/python/distribute/strategy_combinations.py](tensorflow/python/distribute/strategy_combinations.py)
- [tensorflow/python/distribute/strategy_combinations_test.py](tensorflow/python/distribute/strategy_combinations_test.py)
- [tensorflow/python/distribute/strategy_common_test.py](tensorflow/python/distribute/strategy_common_test.py)
- [tensorflow/python/distribute/strategy_gather_test.py](tensorflow/python/distribute/strategy_gather_test.py)
- [tensorflow/python/distribute/strategy_test_lib.py](tensorflow/python/distribute/strategy_test_lib.py)
- [tensorflow/python/distribute/tpu_strategy.py](tensorflow/python/distribute/tpu_strategy.py)
- [tensorflow/python/distribute/tpu_strategy_test.py](tensorflow/python/distribute/tpu_strategy_test.py)
- [tensorflow/python/distribute/tpu_util.py](tensorflow/python/distribute/tpu_util.py)
- [tensorflow/python/distribute/tpu_values.py](tensorflow/python/distribute/tpu_values.py)
- [tensorflow/python/distribute/values.py](tensorflow/python/distribute/values.py)
- [tensorflow/python/distribute/values_test.py](tensorflow/python/distribute/values_test.py)
- [tensorflow/python/distribute/values_v2.py](tensorflow/python/distribute/values_v2.py)
- [tensorflow/python/keras/optimizer_v2/utils.py](tensorflow/python/keras/optimizer_v2/utils.py)
- [tensorflow/python/ops/collective_ops_gpu_test.py](tensorflow/python/ops/collective_ops_gpu_test.py)
- [tensorflow/python/tpu/tpu.py](tensorflow/python/tpu/tpu.py)
- [tensorflow/python/training/optimizer.py](tensorflow/python/training/optimizer.py)
- [tensorflow/python/training/server_lib.py](tensorflow/python/training/server_lib.py)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.distribute.combinations.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.distribute.combinations.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.-parameter-server-strategy.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.-parameter-server-strategy.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.coordinator.-cluster-coordinator.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.coordinator.-cluster-coordinator.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.coordinator.-per-worker-value.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.coordinator.-per-worker-value.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.coordinator.-remote-value.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.coordinator.-remote-value.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.coordinator.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.coordinator.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.experimental.coordinator.-per-worker-values.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.experimental.coordinator.-per-worker-values.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.experimental.coordinator.-remote-value.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.experimental.coordinator.-remote-value.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.experimental.coordinator.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.experimental.coordinator.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.pbtxt)

</details>



TensorFlow provides a comprehensive suite of APIs and infrastructure for distributing computation across multiple devices (CPUs, GPUs, TPUs) and multiple machines. The ecosystem is primarily divided into the `tf.distribute.Strategy` API for data parallelism and the **DTensor** framework for flexible SPMD (Single Program, Multiple Data) model and data parallelism.

## High-Level Architecture

The distributed training infrastructure manages variable placement, gradient aggregation, and input data sharding. It bridges high-level Keras models and custom training loops to low-level collective operations like All-Reduce and Parameter Server communication.

### System Mapping: API to Code Entities

The following diagram maps high-level distributed training concepts to their primary implementation classes in the codebase.

| Concept               | Python Entity                                   | Location / Code Entity                                       |
|-----------------------|------------------------------------------------|-------------------------------------------------------------|
| **Strategy**           | `tf.distribute.Strategy`                        | `tensorflow/python/distribute/distribute_lib.py:77-129`     |
| **Distributed Value**  | `DistributedValues`                             | `tensorflow/python/distribute/values.py:133-153`            |
| **Cluster Coordinator**| `ClusterCoordinator`                           | `tensorflow/python/distribute/coordinator/cluster_coordinator.py:27-153` |
| **DTensor Device**     | `DTensorDevice` (Python & C++)                  | `tensorflow/dtensor/python/dtensor_device.py`<br>`tensorflow/dtensor/cc/dtensor_device.cc:138-165` |
| **Collective Ops**     | `cross_device_ops` abstraction                  | `tensorflow/python/distribute/cross_device_ops.py:32-62`    |
| **TPU Strategy**       | `TPUStrategy`                                  | `tensorflow/python/distribute/tpu_strategy.py:15-171`       |

```mermaid
graph TD
    subgraph "Python Space"
        DS["tf.distribute.Strategy (distribute_lib.py)"]
        DV["DistributedValues (values.py)"]
        CC["ClusterCoordinator (cluster_coordinator.py)"]
        DT["DTensor API"]
        CDO["CrossDeviceOps (cross_device_ops.py)"]
        TPU["TPUStrategy (tpu_strategy.py)"]
    end

    subgraph "C++/Runtime Space"
        DDev["DTensorDevice (dtensor_device.cc)"]
        Coll["CollectiveExecutor (core/framework/collective_util.h)"]
        SPMD["SPMDExpander (dtensor_device.cc)"]
    end

    DS -->|Manages| DV
    CC -->|Dispatches to| DS
    DT -->|Registers| DDev
    DDev -->|Uses| SPMD
    DS -->|Uses| CDO
    CDO -->|Uses| Coll
    TPU -->|Extends| DS
```

Sources: [tensorflow/python/distribute/distribute_lib.py:16-132](), [tensorflow/python/distribute/values.py:133-153](), [tensorflow/python/distribute/coordinator/cluster_coordinator.py:15-153](), [tensorflow/dtensor/cc/dtensor_device.cc:138-165](), [tensorflow/python/distribute/cross_device_ops.py:32-62](), [tensorflow/python/distribute/tpu_strategy.py:15-171]()

---

## Distribution Strategies

The `tf.distribute.Strategy` API enables users to distribute their models and training across various architectures, hiding complex communication and synchronization logic behind a unified interface.

Key strategies include:

- **MirroredStrategy**: For synchronous training across multiple GPUs on a single machine. It creates one replica per GPU with mirrored variables kept in sync using efficient collective algorithms.

- **MultiWorkerMirroredStrategy**: Extends synchronous data parallel training across multiple machines (workers) using collective communication (e.g., All-Reduce).

- **ParameterServerStrategy**: Implements asynchronous training with dedicated parameter server tasks holding variables, and worker tasks performing computation and variable updates. The cluster coordinator manages function dispatch and fault tolerance. This is embodied by `ParameterServerStrategyV2` in [parameter_server_strategy_v2.py:77-141] and the `ClusterCoordinator` in [cluster_coordinator.py].

- **TPUStrategy**: Specialized for Google's TPU hardware, it manages TPU system initialization, XLA compilation, and TPU-specific variable synchronization. Implemented as `TPUStrategy` in [tpu_strategy.py:15-171].

The `tf.distribute.Strategy` API supports tf.function-based user computations, Keras model training, checkpointing, and dataset sharding transparently.

For comprehensive details, see [Distribution Strategies](#12.1).

Sources: [tensorflow/python/distribute/distribute_lib.py:53-90](), [tensorflow/python/distribute/parameter_server_strategy_v2.py:77-141](), [tensorflow/python/distribute/coordinator/cluster_coordinator.py:27-174](), [tensorflow/python/distribute/tpu_strategy.py:15-171]()

---

## DTensor Framework

DTensor is TensorFlow's emerging infrastructure designed for more flexible and scalable distributed training that moves distribution logic into the runtime, enabling SPMD compilation and automated mesh-aware partitioning.

Key concepts:

- **Mesh**: Defines an n-dimensional grid of devices (e.g., TPU cores or GPUs) which forms the distributed layout context.

- **Layout**: Describes how tensor dimensions are partitioned across mesh dimensions, enabling expressing replicated or sharded tensors.

- **DTensor Device**: A virtual device that represents a distributed tensor. The device orchestrates SPMD expansion and layout propagation at the runtime level.

- **SPMD Expansion**: Single Program Multiple Data expansion rewrites graphs to insert collective communication primitives automatically based on the layout specified.

DTensor abstracts distributed computations with strong layout and device-awareness, allowing greater expressiveness compared to legacy strategy-only approaches.

For technical specifics, see [DTensor](#12.2).

Sources: [tensorflow/dtensor/cc/dtensor_device.cc:108-136](), [tensorflow/dtensor/python/api.py:47-59](), [tensorflow/dtensor/cc/tensor_layout.h:100-210]()

---

## TPU Support

TPU-related distributed training requires specialized system management and compilation pipelines tuned for TPU pods.

Components include:

- **Cluster Resolver**: `TPUClusterResolver` manages TPU pod topology and addresses [cluster_resolver/tpu_cluster_resolver.py].

- **TPUStrategy**: Efficiently runs replicated computations across TPU cores using `tf.function`. It manages device placement, compilation, execution, and variable synchronization. See [tpu_strategy.py].

- **TPU Embedding**: Handles sparse embeddings via hardware embedding tables with dedicated ops and configuration protobufs.

- **System Initialization**: TPU system initialization prepares TPU cores and runtime. See `tpu.initialize_system()` in [tpu/tpu.py].

For in-depth details, see [TPU Support](#12.3).

Sources: [tensorflow/python/distribute/tpu_strategy.py:63-171](), [tensorflow/python/tpu/tpu.py:83-137]()

---

## Collective Operations and Communication

Communication primitives coordinate data exchange across devices and workers for synchronization and aggregation.

- **CrossDeviceOps** encapsulate collective communication algorithms (All-Reduce, Hierarchical, NCCL, etc.). This abstraction allows flexibility depending on the hardware and environment. See [cross_device_ops.py] and [cross_device_utils.py].

- **CollectiveExecutor** (C++ backend) implements low-level collective operation kernels.

- **ClusterCoordinator** manages dispatching work to remote workers in parameter server setups, handling scheduling, retries, and fault tolerance.

Communication follows this control flow during distributed step execution:

```mermaid
sequenceDiagram
    participant User as "Python Training Loop"
    participant Strategy as "tf.distribute.Strategy"
    participant CDO as "CrossDeviceOps"
    participant Coll as "CollectiveExecutor (C++)"

    User->>Strategy: "strategy.run(train_step)"
    Strategy->>CDO: "reduce(gradients)"
    CDO->>Coll: "Execute AllReduce"
    Note over Coll: "Negotiates with other workers"
    Coll-->>CDO: "Aggregated Gradients"
    CDO-->>Strategy: "Result"
    Strategy-->>User: "Updated Weights"
```

Sources: [tensorflow/python/distribute/cross_device_ops.py:32-62](), [tensorflow/python/distribute/distribute_lib.py:129-133](), [tensorflow/python/distribute/coordinator/cluster_coordinator.py:46-153]()

---

## Distributed Input Pipelines

To prevent the input pipeline from becoming a bottleneck, `tf.data` is integrated with distribution strategies:

- **InputWorkers**: Maps input devices (usually host CPUs) to compute devices. Manages device-specific iterators for distributed datasets. See [input_lib.py].

- **DistributedDataset**: Shards input data automatically across devices and workers.

- **Prefetching**: Ensures data readiness by overlapping input pipeline with computation.

This integration allows transparent and efficient data delivery for distributed training.

Sources: [tensorflow/python/distribute/input_lib.py:15-166](), [tensorflow/python/distribute/distribute_lib.py:115-120]()

---

## Summary

TensorFlow's distributed training combines flexible, high-level strategy APIs with efficient communication and runtime-based distribution via DTensor. Specific hardware support such as TPUs is tightly integrated through tailored strategies and system management libraries. Parameter server and multi-worker synchronous strategies coexist to cover diverse training paradigms and cluster setups.

Explore the child pages for detailed design and implementation of each component:

- [Distribution Strategies](#12.1)  
- [DTensor](#12.2)  
- [TPU Support](#12.3)  

---

---


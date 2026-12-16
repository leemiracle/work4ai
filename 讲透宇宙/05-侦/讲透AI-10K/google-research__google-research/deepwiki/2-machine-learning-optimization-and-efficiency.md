<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 2 Machine Learning Optimization and Efficiency · fetched 2026-11-19 -->

# Machine Learning Optimization and Efficiency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aqt/README.md](aqt/README.md)
- [aux_tasks/puddle_world/arenas.py](aux_tasks/puddle_world/arenas.py)
- [aux_tasks/puddle_world/compute_successor_representation.py](aux_tasks/puddle_world/compute_successor_representation.py)
- [aux_tasks/puddle_world/puddle_world.py](aux_tasks/puddle_world/puddle_world.py)
- [aux_tasks/puddle_world/puddle_world_test.py](aux_tasks/puddle_world/puddle_world_test.py)
- [aux_tasks/puddle_world/utils.py](aux_tasks/puddle_world/utils.py)
- [aux_tasks/synthetic/estimates.py](aux_tasks/synthetic/estimates.py)
- [aux_tasks/synthetic/run_synthetic.py](aux_tasks/synthetic/run_synthetic.py)
- [aux_tasks/synthetic/utils.py](aux_tasks/synthetic/utils.py)
- [ciw_label_noise/train.py](ciw_label_noise/train.py)
- [enas_lm/src/child.py](enas_lm/src/child.py)
- [enas_lm/src/controller.py](enas_lm/src/controller.py)
- [enas_lm/src/data_utils.py](enas_lm/src/data_utils.py)
- [enas_lm/src/fixed.py](enas_lm/src/fixed.py)
- [enas_lm/src/fixed_lib.py](enas_lm/src/fixed_lib.py)
- [enas_lm/src/lstm.py](enas_lm/src/lstm.py)
- [enas_lm/src/lstm_lib.py](enas_lm/src/lstm_lib.py)
- [enas_lm/src/search.py](enas_lm/src/search.py)
- [enas_lm/src/utils.py](enas_lm/src/utils.py)
- [f_net/run_classifier.py](f_net/run_classifier.py)
- [graph_compression/compression_lib/__init__.py](graph_compression/compression_lib/__init__.py)
- [graph_compression/compression_lib/compression_op.py](graph_compression/compression_lib/compression_op.py)
- [graph_compression/compression_lib/compression_op_test.py](graph_compression/compression_lib/compression_op_test.py)
- [graph_compression/compression_lib/compression_op_utils.py](graph_compression/compression_lib/compression_op_utils.py)
- [graph_compression/compression_lib/compression_op_utils_test.py](graph_compression/compression_lib/compression_op_utils_test.py)
- [graph_compression/compression_lib/compression_wrapper.py](graph_compression/compression_lib/compression_wrapper.py)
- [graph_compression/compression_lib/compression_wrapper_py2.py](graph_compression/compression_lib/compression_wrapper_py2.py)
- [graph_compression/compression_lib/compression_wrapper_py2_test.py](graph_compression/compression_lib/compression_wrapper_py2_test.py)
- [graph_compression/compression_lib/compression_wrapper_test.py](graph_compression/compression_lib/compression_wrapper_test.py)
- [graph_compression/compression_lib/dl_compression_op.py](graph_compression/compression_lib/dl_compression_op.py)
- [graph_compression/compression_lib/keras_layers/layers.py](graph_compression/compression_lib/keras_layers/layers.py)
- [graph_compression/compression_lib/simhash_compression_op.py](graph_compression/compression_lib/simhash_compression_op.py)
- [graph_compression/compression_lib/simhash_compression_op_test.py](graph_compression/compression_lib/simhash_compression_op_test.py)
- [imp/max/execution/checkpointing.py](imp/max/execution/checkpointing.py)
- [implicit_constrained_optimization/train_celeba_aucroc_joint.py](implicit_constrained_optimization/train_celeba_aucroc_joint.py)
- [implicit_constrained_optimization/train_celeba_fnr_at_fpr.py](implicit_constrained_optimization/train_celeba_fnr_at_fpr.py)
- [invariant_slot_attention/modules/video.py](invariant_slot_attention/modules/video.py)
- [jaxraytrace/render.py](jaxraytrace/render.py)
- [model_pruning/__init__.py](model_pruning/__init__.py)
- [model_pruning/examples/cifar10/cifar10_pruning_interface.py](model_pruning/examples/cifar10/cifar10_pruning_interface.py)
- [model_pruning/examples/cifar10/cifar10_train_pruning_interface.py](model_pruning/examples/cifar10/cifar10_train_pruning_interface.py)
- [model_pruning/python/hparam.py](model_pruning/python/hparam.py)
- [model_pruning/python/hparam_test.py](model_pruning/python/hparam_test.py)
- [model_pruning/python/pruning.py](model_pruning/python/pruning.py)
- [model_pruning/python/pruning_hook.py](model_pruning/python/pruning_hook.py)
- [model_pruning/python/pruning_hook_test.py](model_pruning/python/pruning_hook_test.py)
- [model_pruning/python/pruning_interface.py](model_pruning/python/pruning_interface.py)
- [model_pruning/python/pruning_interface_test.py](model_pruning/python/pruning_interface_test.py)
- [model_pruning/python/pruning_test.py](model_pruning/python/pruning_test.py)
- [model_pruning/python/pruning_utils.py](model_pruning/python/pruning_utils.py)
- [model_pruning/python/pruning_utils_test.py](model_pruning/python/pruning_utils_test.py)
- [model_pruning/python/strip_pruning_vars.py](model_pruning/python/strip_pruning_vars.py)
- [model_pruning/python/strip_pruning_vars_lib.py](model_pruning/python/strip_pruning_vars_lib.py)
- [model_pruning/python/strip_pruning_vars_test.py](model_pruning/python/strip_pruning_vars_test.py)
- [non_semantic_speech_benchmark/distillation/compression_lib/compression_op.py](non_semantic_speech_benchmark/distillation/compression_lib/compression_op.py)
- [non_semantic_speech_benchmark/distillation/compression_lib/compression_wrapper.py](non_semantic_speech_benchmark/distillation/compression_lib/compression_wrapper.py)
- [non_semantic_speech_benchmark/distillation/compression_lib/compression_wrapper_test.py](non_semantic_speech_benchmark/distillation/compression_lib/compression_wrapper_test.py)
- [non_semantic_speech_benchmark/distillation/layers.py](non_semantic_speech_benchmark/distillation/layers.py)
- [non_semantic_speech_benchmark/distillation/layers_test.py](non_semantic_speech_benchmark/distillation/layers_test.py)
- [non_semantic_speech_benchmark/export_model/tf_frontend.py](non_semantic_speech_benchmark/export_model/tf_frontend.py)
- [scalable_shampoo/optax/distributed_shampoo.py](scalable_shampoo/optax/distributed_shampoo.py)
- [scalable_shampoo/optax/distributed_shampoo_test.py](scalable_shampoo/optax/distributed_shampoo_test.py)
- [scalable_shampoo/optax/quantization_utils.py](scalable_shampoo/optax/quantization_utils.py)
- [scalable_shampoo/optax/sm3.py](scalable_shampoo/optax/sm3.py)
- [scalable_shampoo/optax/sm3_test.py](scalable_shampoo/optax/sm3_test.py)
- [scaling_transformer_inference_efficiency/attention.py](scaling_transformer_inference_efficiency/attention.py)
- [scaling_transformer_inference_efficiency/attention_test.py](scaling_transformer_inference_efficiency/attention_test.py)
- [scaling_transformer_inference_efficiency/checkpoint.py](scaling_transformer_inference_efficiency/checkpoint.py)
- [scaling_transformer_inference_efficiency/chunk.py](scaling_transformer_inference_efficiency/chunk.py)
- [scaling_transformer_inference_efficiency/collectives.py](scaling_transformer_inference_efficiency/collectives.py)
- [scaling_transformer_inference_efficiency/collectives_test.py](scaling_transformer_inference_efficiency/collectives_test.py)
- [scaling_transformer_inference_efficiency/incremental.py](scaling_transformer_inference_efficiency/incremental.py)
- [scaling_transformer_inference_efficiency/incremental_test_equivalency.py](scaling_transformer_inference_efficiency/incremental_test_equivalency.py)
- [scaling_transformer_inference_efficiency/inference.py](scaling_transformer_inference_efficiency/inference.py)
- [scaling_transformer_inference_efficiency/inference_test.py](scaling_transformer_inference_efficiency/inference_test.py)
- [scaling_transformer_inference_efficiency/inference_test_equivalency.py](scaling_transformer_inference_efficiency/inference_test_equivalency.py)
- [scaling_transformer_inference_efficiency/layers/layer_tests.py](scaling_transformer_inference_efficiency/layers/layer_tests.py)
- [scaling_transformer_inference_efficiency/layers/layers_serial.py](scaling_transformer_inference_efficiency/layers/layers_serial.py)
- [scaling_transformer_inference_efficiency/layers/one_d_parallel_xmap.py](scaling_transformer_inference_efficiency/layers/one_d_parallel_xmap.py)
- [scaling_transformer_inference_efficiency/layers/two_d_parallel_xmap.py](scaling_transformer_inference_efficiency/layers/two_d_parallel_xmap.py)
- [scaling_transformer_inference_efficiency/loading_utils.py](scaling_transformer_inference_efficiency/loading_utils.py)
- [scaling_transformer_inference_efficiency/maps/shard_map_test.py](scaling_transformer_inference_efficiency/maps/shard_map_test.py)
- [scaling_transformer_inference_efficiency/partitioning.py](scaling_transformer_inference_efficiency/partitioning.py)
- [scaling_transformer_inference_efficiency/sampling.py](scaling_transformer_inference_efficiency/sampling.py)
- [scaling_transformer_inference_efficiency/usage/benchmarks.py](scaling_transformer_inference_efficiency/usage/benchmarks.py)
- [scaling_transformer_inference_efficiency/usage/run_benchmark.py](scaling_transformer_inference_efficiency/usage/run_benchmark.py)
- [scaling_transformer_inference_efficiency/usage/run_generation.py](scaling_transformer_inference_efficiency/usage/run_generation.py)
- [scaling_transformer_inference_efficiency/weights.py](scaling_transformer_inference_efficiency/weights.py)
- [sparse_mixers/run_classifier.py](sparse_mixers/run_classifier.py)

</details>



This page documents techniques, algorithms, and infrastructure for optimizing machine learning models to improve their computational efficiency, reduce memory footprint, and enhance performance. These techniques enable the training and deployment of increasingly complex models on resource-constrained devices or at scale.

The focus here is on four key areas of ML optimization and efficiency:
1. **Distributed optimization algorithms** like Scalable Shampoo.
2. **Model compression techniques** through graph compression and matrix factorization.
3. **Model pruning methods** to reduce model complexity.
4. **Efficient inference systems** for transformer models through partitioning and collectives.
5. **Quantization-Aware Training (AQT)** for high-precision quantized compute.

## Overview of ML Optimization Approaches

The codebase provides several complementary approaches to improve machine learning efficiency:

```mermaid
flowchart TB
    subgraph "ML Optimization & Efficiency"
        direction TB
        
        subgraph "Training-Time Optimizations"
            direction TB
            so["Scalable Shampoo Optimizer"] 
            aqt["Accurate Quantized Training (AQT)"]
            sm3["SM3 Optimizer"]
        end
        
        subgraph "Model Compression"
            direction TB
            gc["Graph Compression"]
            mc["Matrix Compression"]
            sc["SimHash Compression"]
            kc["KMeans Compression"]
            dl["Dictionary Learning"]
        end
        
        subgraph "Weight Reduction"
            direction TB
            mp["Model Pruning"]
            lrd["Low-Rank Decomposition"]
            sp["Structured Pruning"]
        end
        
        subgraph "Inference Optimizations"
            direction TB
            tp["Transformer Partitioning"]
            ic["Incremental Computation"]
            co["Optimized Collectives"]
            at["Attention Optimizations"]
        end
        
        so --> mp
        aqt --> mp
        mc --> gc
        sc --> gc
        kc --> gc
        dl --> gc
        lrd --> gc
        sp --> mp
        mp --> gc
        tp --> ic
        ic --> co
        co --> at
    end
```

Sources:
- [scalable_shampoo/optax/distributed_shampoo.py:16-20]()
- [graph_compression/compression_lib/compression_op.py:16-39]()
- [model_pruning/python/pruning_interface.py:30-44]()
- [scaling_transformer_inference_efficiency/partitioning.py:16-17]()
- [aqt/README.md:1-15]()

## Distributed Optimization Algorithms

### Scalable Shampoo Optimizer
Scalable Shampoo is a second-order optimization algorithm for deep learning that enables efficient training of large models. The implementation provides a distributed version that can operate across multiple devices by approximating full-matrix preconditioning.

For details, see [Scalable Shampoo Optimizer](#2.1).

Sources:
- [scalable_shampoo/optax/distributed_shampoo.py:16-30]()
- [scalable_shampoo/optax/distributed_shampoo.py:430-466]()

### Quantization-Aware Training (AQT)
The Accurate Quantized Training (AQT) framework provides JAX/Flax primitives for high-performance quantized training. It allows models to use lower-precision arithmetic (like INT8) while maintaining the accuracy of higher-precision formats.

For details, see [Quantization-Aware Training (AQT)](#2.4).

Sources:
- [aqt/README.md:1-20]()

## Model Compression and Pruning

### Graph Compression Framework
The graph compression framework provides a unified interface to apply various compression techniques to TensorFlow models. It separates the compression algorithm (implemented via `MatrixCompressorInterface`) from the operator that injects the logic into the graph (`CompressionOpInterface`).

```mermaid
classDiagram
    direction TB
    
    class MatrixCompressorInterface {
        <<interface>>
        +static_matrix_compressor(a_matrix)
        +default_matrix()
    }
    
    class CompressionOpInterface {
        <<interface>>
        +get_apply_compression_op(a_matrix_tfvar, matrix_compressor)
    }
    
    class LowRankDecompMatrixCompressor {
        +static_matrix_compressor(a_matrix)
        +tpu_matrix_compressor(a_matrix)
    }
    
    class SimhashMatrixCompressor {
        +static_matrix_compressor(a_matrix)
    }
    
    class CompressionOp {
        +get_apply_compression_op()
        +get_update_op()
    }
    
    MatrixCompressorInterface <|-- LowRankDecompMatrixCompressor
    MatrixCompressorInterface <|-- SimhashMatrixCompressor
    CompressionOpInterface <|-- CompressionOp
```

For details, see [Graph Compression and Pruning](#2.2).

Sources:
- [graph_compression/compression_lib/compression_op.py:16-39]()
- [graph_compression/compression_lib/compression_op.py:60-89]()
- [graph_compression/compression_lib/simhash_compression_op.py:35-53]()

### Model Pruning
The pruning framework enables magnitude-based and gradient-based pruning of neural networks. It uses `apply_mask` [model_pruning/python/pruning.py:163-177]() to zero out weights based on importance, effectively reducing the number of active parameters.

For details, see [Graph Compression and Pruning](#2.2).

Sources:
- [model_pruning/python/pruning.py:30-67]()
- [model_pruning/python/pruning_interface.py:92-113]()

## Efficient Transformer Inference

The transformer inference system is optimized for large-scale models like PaLM. It focuses on maximizing hardware utilization through custom partitioning and communication strategies.

### Partitioning and Sharding
The system uses `PartitioningRules` [scaling_transformer_inference_efficiency/partitioning.py:173-194]() to map logical axes (like `heads`, `vocab`, or `residual_embed`) to physical device mesh dimensions (`x`, `y`, `z`). This allows for flexible 1D and 2D parallel execution.

### Optimized Collectives
Specialized communication primitives like `allgather_matmul_one_way` [scaling_transformer_inference_efficiency/collectives.py:124-155]() allow for overlapping collective communication (AllGather) with matrix multiplication compute, reducing the overhead of distributed inference.

### Incremental Inference
For autoregressive generation, the system distinguishes between `prefill` (encoding the prompt) and `generate` (decoding tokens one by one) [scaling_transformer_inference_efficiency/incremental.py:16-26](). This utilizes a managed `KVCache` [scaling_transformer_inference_efficiency/inference.py:132]() to avoid recomputing previous token states.

For details, see [Efficient Transformer Inference](#2.3).

Sources:
- [scaling_transformer_inference_efficiency/partitioning.py:73-105]()
- [scaling_transformer_inference_efficiency/collectives.py:16-17]()
- [scaling_transformer_inference_efficiency/incremental.py:16-113]()
- [scaling_transformer_inference_efficiency/inference.py:16-23]()

## Integration of Optimization Techniques

The various optimization techniques can be composed to create highly efficient machine learning systems:

```mermaid
flowchart TB
    subgraph "ML Optimization Pipeline"
        direction TB
        
        model["Initial Model"]
        
        subgraph "Training Phase"
            direction TB
            shampoo["Distributed Shampoo\n(Second-order Opt)"]
            aqt_train["AQT\n(Quantization-Aware)"]
        end
        
        subgraph "Model Reduction"
            direction TB
            compress["Graph Compression\n(SVD/SimHash)"]
            prune["Model Pruning\n(Sparsity)"]
        end
        
        subgraph "Serving Phase"
            direction TB
            partition["PartitioningRules\n(Model Parallelism)"]
            incremental["Incremental Inference\n(KV Caching)"]
        end
        
        model --> shampoo & aqt_train
        shampoo & aqt_train --> compress & prune
        compress & prune --> partition
        partition --> incremental
        incremental --> deployed["Efficient Served Model"]
    end
```

Sources:
- [scalable_shampoo/optax/distributed_shampoo.py:16-30]()
- [graph_compression/compression_lib/compression_op.py:16-39]()
- [model_pruning/python/pruning_interface.py:30-44]()
- [scaling_transformer_inference_efficiency/partitioning.py:16-17]()
- [scaling_transformer_inference_efficiency/incremental.py:16-26]()

---


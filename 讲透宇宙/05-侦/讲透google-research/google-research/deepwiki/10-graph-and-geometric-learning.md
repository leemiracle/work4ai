<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 10 Graph and Geometric Learning · fetched 2026-11-24 -->

# Graph and Geometric Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d3pm/insertdelete/transition_operator.py](d3pm/insertdelete/transition_operator.py)
- [data_free_distillation/README.md](data_free_distillation/README.md)
- [data_free_distillation/main/generators.py](data_free_distillation/main/generators.py)
- [data_free_distillation/main/models.py](data_free_distillation/main/models.py)
- [data_free_distillation/main/resnet.py](data_free_distillation/main/resnet.py)
- [data_free_distillation/main/resnet_test.py](data_free_distillation/main/resnet_test.py)
- [data_free_distillation/requirements.txt](data_free_distillation/requirements.txt)
- [data_free_distillation/run.sh](data_free_distillation/run.sh)
- [ddpm_w_distillation/ddpm_w_distillation/dpm.py](ddpm_w_distillation/ddpm_w_distillation/dpm.py)
- [ddpm_w_distillation/ddpm_w_distillation/unet3.py](ddpm_w_distillation/ddpm_w_distillation/unet3.py)
- [ddpm_w_distillation/ddpm_w_distillation/utils.py](ddpm_w_distillation/ddpm_w_distillation/utils.py)
- [ddpm_w_distillation/ddpm_w_distillation/w_unet3.py](ddpm_w_distillation/ddpm_w_distillation/w_unet3.py)
- [dreamfields/dreamfields/augment.py](dreamfields/dreamfields/augment.py)
- [es_enas/controllers/base_controller.py](es_enas/controllers/base_controller.py)
- [fm4tlp/.gitignore](fm4tlp/.gitignore)
- [fm4tlp/README.md](fm4tlp/README.md)
- [fm4tlp/experiment_config.py](fm4tlp/experiment_config.py)
- [fm4tlp/generate_structural_features_pipeline.py](fm4tlp/generate_structural_features_pipeline.py)
- [fm4tlp/generate_structural_features_pipeline_array.py](fm4tlp/generate_structural_features_pipeline_array.py)
- [fm4tlp/generate_subgraphs.py](fm4tlp/generate_subgraphs.py)
- [fm4tlp/get_embedding_correlation.py](fm4tlp/get_embedding_correlation.py)
- [fm4tlp/model_config.py](fm4tlp/model_config.py)
- [fm4tlp/models/all_models.py](fm4tlp/models/all_models.py)
- [fm4tlp/models/configs/dyrep.pbtxt](fm4tlp/models/configs/dyrep.pbtxt)
- [fm4tlp/models/configs/dyrep_structmap.pbtxt](fm4tlp/models/configs/dyrep_structmap.pbtxt)
- [fm4tlp/models/configs/dyrep_structmap_alpha10.pbtxt](fm4tlp/models/configs/dyrep_structmap_alpha10.pbtxt)
- [fm4tlp/models/configs/dyrep_structmap_alpha100.pbtxt](fm4tlp/models/configs/dyrep_structmap_alpha100.pbtxt)
- [fm4tlp/models/configs/edgebank.pbtxt](fm4tlp/models/configs/edgebank.pbtxt)
- [fm4tlp/models/configs/jodie.pbtxt](fm4tlp/models/configs/jodie.pbtxt)
- [fm4tlp/models/configs/jodie_structmap.pbtxt](fm4tlp/models/configs/jodie_structmap.pbtxt)
- [fm4tlp/models/configs/jodie_structmap_alpha10.pbtxt](fm4tlp/models/configs/jodie_structmap_alpha10.pbtxt)
- [fm4tlp/models/configs/jodie_structmap_alpha100.pbtxt](fm4tlp/models/configs/jodie_structmap_alpha100.pbtxt)
- [fm4tlp/models/configs/tgn.pbtxt](fm4tlp/models/configs/tgn.pbtxt)
- [fm4tlp/models/configs/tgn_structmap.pbtxt](fm4tlp/models/configs/tgn_structmap.pbtxt)
- [fm4tlp/models/configs/tgn_structmap_alpha10.pbtxt](fm4tlp/models/configs/tgn_structmap_alpha10.pbtxt)
- [fm4tlp/models/configs/tgn_structmap_alpha100.pbtxt](fm4tlp/models/configs/tgn_structmap_alpha100.pbtxt)
- [fm4tlp/models/dyrep.py](fm4tlp/models/dyrep.py)
- [fm4tlp/models/edgebank.py](fm4tlp/models/edgebank.py)
- [fm4tlp/models/jodie.py](fm4tlp/models/jodie.py)
- [fm4tlp/models/model_template.py](fm4tlp/models/model_template.py)
- [fm4tlp/models/tgn.py](fm4tlp/models/tgn.py)
- [fm4tlp/modules/early_stopping.py](fm4tlp/modules/early_stopping.py)
- [fm4tlp/modules/emb_module.py](fm4tlp/modules/emb_module.py)
- [fm4tlp/modules/memory_module.py](fm4tlp/modules/memory_module.py)
- [fm4tlp/plot_metrics.ipynb](fm4tlp/plot_metrics.ipynb)
- [fm4tlp/test.py](fm4tlp/test.py)
- [fm4tlp/tgbl_coin_subgraph_prep.py](fm4tlp/tgbl_coin_subgraph_prep.py)
- [fm4tlp/tgbl_comment_dataprep.py](fm4tlp/tgbl_comment_dataprep.py)
- [fm4tlp/tgbl_comment_subgraph_prep.py](fm4tlp/tgbl_comment_subgraph_prep.py)
- [fm4tlp/tgbl_flight_dataprep.py](fm4tlp/tgbl_flight_dataprep.py)
- [fm4tlp/tgbl_flight_negatives.py](fm4tlp/tgbl_flight_negatives.py)
- [fm4tlp/tgbl_review_subgraph_prep.py](fm4tlp/tgbl_review_subgraph_prep.py)
- [fm4tlp/tgbl_wiki_subgraph_prep.py](fm4tlp/tgbl_wiki_subgraph_prep.py)
- [fm4tlp/train.py](fm4tlp/train.py)
- [fm4tlp/utils/pre_process.py](fm4tlp/utils/pre_process.py)
- [fm4tlp/utils/train_test_helper.py](fm4tlp/utils/train_test_helper.py)
- [graph_embedding/simulations/README.md](graph_embedding/simulations/README.md)
- [graph_embedding/simulations/heterogeneous_sbm_utils.py](graph_embedding/simulations/heterogeneous_sbm_utils.py)
- [graph_embedding/simulations/heterogeneous_sbm_utils_test.py](graph_embedding/simulations/heterogeneous_sbm_utils_test.py)
- [graph_embedding/simulations/sbm_simulator.py](graph_embedding/simulations/sbm_simulator.py)
- [graph_embedding/simulations/sbm_simulator_test.py](graph_embedding/simulations/sbm_simulator_test.py)
- [graph_embedding/simulations/simulations.py](graph_embedding/simulations/simulations.py)
- [graph_embedding/simulations/simulations_test.py](graph_embedding/simulations/simulations_test.py)
- [hmc_swindles/targets/ill_conditioned_gaussian.py](hmc_swindles/targets/ill_conditioned_gaussian.py)
- [hmc_swindles/targets/joint_distribution_posterior.py](hmc_swindles/targets/joint_distribution_posterior.py)
- [neural_additive_models/models.py](neural_additive_models/models.py)
- [policy_eval/actor.py](policy_eval/actor.py)
- [scann/MODULE.bazel](scann/MODULE.bazel)
- [scann/MODULE.bazel.lock](scann/MODULE.bazel.lock)
- [scann/README.md](scann/README.md)
- [scann/docs/releases.md](scann/docs/releases.md)
- [scann/pyproject.toml](scann/pyproject.toml)
- [scann/scann/base/single_machine_base.cc](scann/scann/base/single_machine_base.cc)
- [scann/scann/base/single_machine_base.h](scann/scann/base/single_machine_base.h)
- [scann/scann/brute_force/scalar_quantized_brute_force.cc](scann/scann/brute_force/scalar_quantized_brute_force.cc)
- [scann/scann/data_format/dataset.h](scann/scann/data_format/dataset.h)
- [scann/scann/data_format/features.proto](scann/scann/data_format/features.proto)
- [scann/scann/data_format/gfv_conversion.h](scann/scann/data_format/gfv_conversion.h)
- [scann/scann/data_format/gfv_properties.cc](scann/scann/data_format/gfv_properties.cc)
- [scann/scann/distance_measures/one_to_many/one_to_many_asymmetric.h](scann/scann/distance_measures/one_to_many/one_to_many_asymmetric.h)
- [scann/scann/distance_measures/one_to_many/one_to_many_impl_highway.inc](scann/scann/distance_measures/one_to_many/one_to_many_impl_highway.inc)
- [scann/scann/hashes/asymmetric_hashing2/indexing.cc](scann/scann/hashes/asymmetric_hashing2/indexing.cc)
- [scann/scann/hashes/asymmetric_hashing2/indexing.h](scann/scann/hashes/asymmetric_hashing2/indexing.h)
- [scann/scann/hashes/internal/asymmetric_hashing_impl.cc](scann/scann/hashes/internal/asymmetric_hashing_impl.cc)
- [scann/scann/partitioning/kmeans_tree_partitioner.cc](scann/scann/partitioning/kmeans_tree_partitioner.cc)
- [scann/scann/scann_ops/cc/BUILD.bazel](scann/scann/scann_ops/cc/BUILD.bazel)
- [scann/scann/scann_ops/cc/kernels/scann_ops.cc](scann/scann/scann_ops/cc/kernels/scann_ops.cc)
- [scann/scann/scann_ops/cc/scann.cc](scann/scann/scann_ops/cc/scann.cc)
- [scann/scann/scann_ops/cc/scann.h](scann/scann/scann_ops/cc/scann.h)
- [scann/scann/tree_x_hybrid/tree_ah_hybrid_residual.h](scann/scann/tree_x_hybrid/tree_ah_hybrid_residual.h)
- [scann/scann/tree_x_hybrid/tree_x_hybrid_smmd.cc](scann/scann/tree_x_hybrid/tree_x_hybrid_smmd.cc)
- [scann/scann/tree_x_hybrid/tree_x_hybrid_smmd.h](scann/scann/tree_x_hybrid/tree_x_hybrid_smmd.h)
- [scann/scann/trees/kmeans_tree/kmeans_tree.h](scann/scann/trees/kmeans_tree/kmeans_tree.h)
- [scann/scann/utils/BUILD.bazel](scann/scann/utils/BUILD.bazel)
- [scann/scann/utils/common.h](scann/scann/utils/common.h)
- [scann/scann/utils/reordering_helper.cc](scann/scann/utils/reordering_helper.cc)
- [scann/scann/utils/reordering_helper.h](scann/scann/utils/reordering_helper.h)
- [sparse_deferred/algorithms/auto_hop.py](sparse_deferred/algorithms/auto_hop.py)
- [sparse_deferred/implicit/matrix.py](sparse_deferred/implicit/matrix.py)
- [sparse_deferred/jax/__init__.py](sparse_deferred/jax/__init__.py)
- [sparse_deferred/nn/edges.py](sparse_deferred/nn/edges.py)
- [sparse_deferred/nn/edges_test.py](sparse_deferred/nn/edges_test.py)
- [sparse_deferred/np/__init__.py](sparse_deferred/np/__init__.py)
- [sparse_deferred/np/np_test.py](sparse_deferred/np/np_test.py)
- [sparse_deferred/structs/graph_struct.py](sparse_deferred/structs/graph_struct.py)
- [sparse_deferred/structs/graph_struct_test.py](sparse_deferred/structs/graph_struct_test.py)
- [sparse_deferred/tf/graph.py](sparse_deferred/tf/graph.py)
- [sparse_deferred/tf/tf_engine.py](sparse_deferred/tf/tf_engine.py)
- [sparse_deferred/tfgnn/__init__.py](sparse_deferred/tfgnn/__init__.py)
- [sparse_deferred/tfgnn/io.py](sparse_deferred/tfgnn/io.py)
- [supcon/hparam.py](supcon/hparam.py)
- [tunas/schema.py](tunas/schema.py)
- [ugsl/README.md](ugsl/README.md)
- [ugsl/config.py](ugsl/config.py)
- [ugsl/datasets.py](ugsl/datasets.py)
- [ugsl/edge_scorer.py](ugsl/edge_scorer.py)
- [ugsl/encoder.py](ugsl/encoder.py)
- [ugsl/figures/UGSL_layer.jpg](ugsl/figures/UGSL_layer.jpg)
- [ugsl/graph_structure.py](ugsl/graph_structure.py)
- [ugsl/input_layer.py](ugsl/input_layer.py)
- [ugsl/main.py](ugsl/main.py)
- [ugsl/merger.py](ugsl/merger.py)
- [ugsl/models.py](ugsl/models.py)
- [ugsl/position_encoders.py](ugsl/position_encoders.py)
- [ugsl/regularizers.py](ugsl/regularizers.py)
- [ugsl/tfgnn_datasets.py](ugsl/tfgnn_datasets.py)
- [ugsl/trainer.py](ugsl/trainer.py)
- [ugsl/unsupervised_losses.py](ugsl/unsupervised_losses.py)

</details>



The **Graph and Geometric Learning** research in the `google-research` repository encompasses a broad range of techniques for modeling data with non-Euclidean structures. This includes simulating complex graph datasets, developing memory-efficient graph neural network (GNN) architectures, learning latent graph structures, and scaling similarity searches to billions of vectors.

The research is categorized into two primary domains: advanced GNN architectures and embedding techniques, and the ScaNN library for high-performance vector search.

## Graph Neural Networks and Embedding

Research in this area focuses on the generation of synthetic graph data, unsupervised structure learning, and temporal graph modeling.

### Graph Simulations (SBM)
The codebase provides a robust library for generating **Stochastic Block Models (SBMs)** with node and edge features [graph_embedding/simulations/simulations.py:16-41](). These simulations are used to benchmark graph convolutional networks by varying the signal-to-noise ratio through cluster variance and center distances [graph_embedding/simulations/simulations.py:90-107](). It supports heterogeneous SBMs where nodes can be of different types with cross-type correlations [graph_embedding/simulations/sbm_simulator.py:77-85]().

### Unsupervised Graph Structure Learning (UGSL)
The **UGSL** framework allows for learning the underlying adjacency matrix of a graph while simultaneously training an encoder [ugsl/config.py:48-51](). It includes components for:
*   **Edge Scoring**: MLP or attention-based mechanisms to predict edge weights [ugsl/edge_scorer.py]().
*   **Sparsification**: Techniques like k-nearest neighbors (kNN) or Bernoulli sampling to maintain graph sparsity [ugsl/config.py:66-77]().
*   **Regularization**: Losses for closeness, smoothness, and log-barrier to constrain the learned graph [ugsl/config.py:97-107]().

### Sparse Deferred Computations
To handle large-scale graphs efficiently, the `sparse_deferred` library implements a matrix-free approach to graph operations [sparse_deferred/jax/__init__.py:16-17](). It uses a `GraphStruct` to store nodes, edges, and features in a format compatible with JAX and TensorFlow [sparse_deferred/structs/graph_struct.py:65-72](). This allows for operations like mean-pooling and broadcasting without explicitly materializing dense adjacency matrices [sparse_deferred/structs/graph_struct_test.py:139-156]().

### Temporal Graph Learning (FM4TLP)
The **FM4TLP** (Foundation Models for Temporal Link Prediction) project evaluates models like TGN, DyRep, and JODIE on dynamic datasets [fm4tlp/plot_metrics.ipynb:79-85](). It introduces "structmap" variants that incorporate structural mapping to improve transfer learning across different temporal graphs [fm4tlp/models/configs/tgn_structmap.pbtxt:1-10]().

For details, see [Graph Neural Networks and Embedding](#10.1).

**Sources:** [graph_embedding/simulations/sbm_simulator.py](), [graph_embedding/simulations/simulations.py](), [ugsl/config.py](), [sparse_deferred/structs/graph_struct.py](), [fm4tlp/model_config.py]().

## Scalable Nearest Neighbor Search (ScaNN)

**ScaNN** (Scalable Nearest Neighbors) is a high-performance library designed for efficient vector similarity search at scale. It is particularly optimized for Maximum Inner Product Search (MIPS).

Key features include:
*   **Anisotropic Vector Quantization**: A quantization technique that prioritizes preserving the inner product for high-magnitude vectors, significantly improving recall for MIPS.
*   **Tree-based Partitioning**: Efficiently narrows the search space by clustering vectors into a hierarchical tree structure.
*   **Integration**: Provides seamless Python and TensorFlow APIs, and supports deployment via TensorFlow Serving.

For details, see [Scalable Nearest Neighbor Search (ScaNN)](#10.2).

**Sources:** [scann/README.md](), [scann/docs/releases.md]().

## System Architecture Overview

The following diagram illustrates the relationship between graph simulation, structure learning, and the underlying sparse computation engine.

### Graph Learning Data Flow
```mermaid
graph TD
    subgraph "Simulation & Input"
        SBM["sbm_simulator.py"] -- "Generates" --> GS["GraphStruct"]
        NX["NetworkX Graph"] -- "GraphStruct.from_nx" --> GS
    end

    subgraph "Sparse Computation Engine (sparse_deferred)"
        GS -- "Provides Data" --> SDM["sd.Matrix / JaxMatrix"]
        CE["ComputeEngine (Jax/TF/NP)"] -- "Optimizes" --> SDM
    end

    subgraph "Learning Frameworks"
        SDM -- "MatMul/Adjacency" --> UGSL["UGSL (Structure Learning)"]
        SDM -- "Temporal Edges" --> FM4TLP["FM4TLP (Temporal GNNs)"]
    end

    UGSL -- "Learned Adjacency" --> GS
```
**Sources:** [sparse_deferred/structs/graph_struct.py:156-203](), [sparse_deferred/jax/__init__.py:31-40](), [ugsl/config.py:48-53](), [graph_embedding/simulations/sbm_simulator.py:74-85]().

### Code Entity Mapping: GraphStruct to Engines
This diagram maps the high-level `GraphStruct` abstraction to the specific backend implementations used for geometric learning.

```mermaid
graph LR
    subgraph "Natural Language Space"
        GData["Graph Data Structure"]
        Compute["Matrix Computation"]
        Sim["SBM Simulation"]
    end

    subgraph "Code Entity Space"
        GData --> GStruct["GraphStruct (sparse_deferred/structs/graph_struct.py)"]
        Compute --> JaxM["JaxMatrix (sparse_deferred/jax/__init__.py)"]
        Compute --> TFEng["TfEngine (sparse_deferred/tf/tf_engine.py)"]
        Sim --> SBM_Sim["SimulateSbm (graph_embedding/simulations/sbm_simulator.py)"]
    end

    GStruct -- "uses" --> JaxM
    GStruct -- "uses" --> TFEng
    SBM_Sim -- "populates" --> GStruct
```
**Sources:** [sparse_deferred/structs/graph_struct.py:65-80](), [sparse_deferred/jax/__init__.py:31-36](), [graph_embedding/simulations/sbm_simulator.py:31-38]().

## Summary Table of Components

| Component | Description | Primary Files |
| :--- | :--- | :--- |
| **SBM Simulator** | Generates synthetic graphs with community structures and node/edge features. | `graph_embedding/simulations/` |
| **UGSL** | Unsupervised Graph Structure Learning framework for JAX. | `ugsl/` |
| **Sparse Deferred** | Backend-agnostic sparse matrix and graph data structures. | `sparse_deferred/` |
| **FM4TLP** | Benchmarking and models for Temporal Link Prediction. | `fm4tlp/` |
| **ScaNN** | Scalable vector similarity search and MIPS. | `scann/` |

**Sources:** [ugsl/README.md](), [scann/README.md](), [fm4tlp/model_config.py:25-39](), [sparse_deferred/structs/graph_struct.py:16-25]().

---


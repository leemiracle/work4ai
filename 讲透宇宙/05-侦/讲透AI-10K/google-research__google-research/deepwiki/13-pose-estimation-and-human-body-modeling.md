<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 13 Pose Estimation and Human Body Modeling · fetched 2026-11-19 -->

# Pose Estimation and Human Body Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poem/README.md](poem/README.md)
- [poem/core/common.py](poem/core/common.py)
- [poem/core/data_utils.py](poem/core/data_utils.py)
- [poem/core/data_utils_test.py](poem/core/data_utils_test.py)
- [poem/core/distance_utils.py](poem/core/distance_utils.py)
- [poem/core/distance_utils_test.py](poem/core/distance_utils_test.py)
- [poem/core/input_generator.py](poem/core/input_generator.py)
- [poem/core/input_generator_test.py](poem/core/input_generator_test.py)
- [poem/core/keypoint_profiles.py](poem/core/keypoint_profiles.py)
- [poem/core/keypoint_profiles_test.py](poem/core/keypoint_profiles_test.py)
- [poem/core/keypoint_utils.py](poem/core/keypoint_utils.py)
- [poem/core/keypoint_utils_test.py](poem/core/keypoint_utils_test.py)
- [poem/core/loss_utils.py](poem/core/loss_utils.py)
- [poem/core/loss_utils_test.py](poem/core/loss_utils_test.py)
- [poem/core/models.py](poem/core/models.py)
- [poem/core/models_test.py](poem/core/models_test.py)
- [poem/core/optimization_utils.py](poem/core/optimization_utils.py)
- [poem/core/optimization_utils_test.py](poem/core/optimization_utils_test.py)
- [poem/core/pipeline_utils.py](poem/core/pipeline_utils.py)
- [poem/core/pipeline_utils_test.py](poem/core/pipeline_utils_test.py)
- [poem/core/tfe_input_layer.py](poem/core/tfe_input_layer.py)
- [poem/core/tfe_input_layer_test.py](poem/core/tfe_input_layer_test.py)
- [poem/core/tfse_input_layer.py](poem/core/tfse_input_layer.py)
- [poem/core/tfse_input_layer_test.py](poem/core/tfse_input_layer_test.py)
- [poem/core/visualization_utils.py](poem/core/visualization_utils.py)
- [poem/cv_mim/README.md](poem/cv_mim/README.md)
- [poem/doc/fig/manifold.png](poem/doc/fig/manifold.png)
- [poem/pr_vipe/README.md](poem/pr_vipe/README.md)
- [poem/pr_vipe/temporal/train.py](poem/pr_vipe/temporal/train.py)
- [poem/pr_vipe/train.py](poem/pr_vipe/train.py)
- [poem/pr_vipe/train_base.py](poem/pr_vipe/train_base.py)
- [poem/run.sh](poem/run.sh)
- [poem/testdata/tfe-1-seq.tfrecords](poem/testdata/tfe-1-seq.tfrecords)
- [poem/testdata/tfe-1.tfrecords](poem/testdata/tfe-1.tfrecords)
- [poem/tools/gen_train_tfrecords.py](poem/tools/gen_train_tfrecords.py)
- [tcc/README.md](tcc/README.md)
- [tcc/__init__.py](tcc/__init__.py)
- [tcc/algorithms.py](tcc/algorithms.py)
- [tcc/algos/__init__.py](tcc/algos/__init__.py)
- [tcc/algos/algorithm.py](tcc/algos/algorithm.py)
- [tcc/algos/alignment.py](tcc/algos/alignment.py)
- [tcc/algos/alignment_sal_tcn.py](tcc/algos/alignment_sal_tcn.py)
- [tcc/algos/classification.py](tcc/algos/classification.py)
- [tcc/algos/sal.py](tcc/algos/sal.py)
- [tcc/algos/tcn.py](tcc/algos/tcn.py)
- [tcc/config.py](tcc/config.py)
- [tcc/configs/demo.yml](tcc/configs/demo.yml)
- [tcc/datasets.py](tcc/datasets.py)
- [tcc/evaluate.py](tcc/evaluate.py)
- [tcc/evaluation/algo_loss.py](tcc/evaluation/algo_loss.py)
- [tcc/evaluation/event_completion.py](tcc/evaluation/event_completion.py)
- [tcc/evaluation/few_shot_classification.py](tcc/evaluation/few_shot_classification.py)
- [tcc/evaluation/kendalls_tau.py](tcc/evaluation/kendalls_tau.py)
- [tcc/evaluation/task_utils.py](tcc/evaluation/task_utils.py)
- [tcc/extract_embeddings.py](tcc/extract_embeddings.py)
- [tcc/requirements.txt](tcc/requirements.txt)
- [tcc/run.sh](tcc/run.sh)
- [tcc/utils.py](tcc/utils.py)
- [tcc/visualize_alignment.py](tcc/visualize_alignment.py)

</details>



The `google-research` repository contains extensive frameworks for human pose estimation, focusing on 3D pose representation learning, view-invariant embeddings, and temporal video alignment. These systems address the challenges of mapping 2D observations to 3D spaces and maintaining consistency across different camera viewpoints or time steps.

## Overview

Research in this domain is primarily divided into two major frameworks:
1.  **POEM (Human Pose Embedding)**: Focuses on learning geometric and probabilistic representations of 3D human poses from 2D projections [poem/README.md:1-7]().
2.  **TCC (Temporal Cycle-Consistency)**: A self-supervised learning framework that aligns video sequences by finding corresponding frames across different recordings of the same action [tcc/README.md:1-5]().

### Core Components and Relationships

The following diagram illustrates the relationship between the high-level research concepts and the underlying code entities within the POEM and TCC frameworks.

```mermaid
graph TD
    subgraph "Pose Embedding Space (POEM)"
        A["Pr-VIPE (Probabilistic Embedding)"] --> B["poem/pr_vipe/train.py"]
        C["CV-MIM (View-Disentangled)"] --> D["poem/cv_mim/"]
        E["Keypoint Utilities"] --> F["poem/core/keypoint_utils.py"]
    end

    subgraph "Temporal Alignment (TCC)"
        G["Cycle-Consistency Loss"] --> H["tcc/evaluation/algo_loss.py"]
        I["Video Representation"] --> J["tcc/extract_embeddings.py"]
        K["Alignment Visualization"] --> L["tcc/visualize_alignment.py"]
    end

    F -.-> B
    J -.-> L
```
**Sources:** [poem/README.md:46-54](), [tcc/run.sh:36-42]()

---

## POEM: Pose Embedding Models {#13.1}

The **POEM** (Human **PO**se **EM**bedding) framework provides tools for learning representations of 3D human poses. It supports multiple research projects, including **Pr-VIPE** (View-Invariant Probabilistic Embedding) and **CV-MIM** (Contrastive Cross-View Mutual Information Maximization) [poem/README.md:1-7]().

### Keypoint Processing Pipeline
The framework relies on a robust utility library for handling 2D and 3D keypoints. This includes normalization, centralized masking, and Procrustes alignment to ensure poses are comparable across different scales and orientations.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Normalization** | `normalize_points` | Shifts and scales points based on specified indices [poem/core/keypoint_utils.py:153-181](). |
| **Input Generation** | `preprocess_keypoints_2d` | Handles random 3D-to-2D projections for data augmentation [poem/core/input_generator.py:59-121](). |
| **Profile Management** | `KeypointProfile` | Defines standard part indices (head, pelvis, etc.) for different datasets [poem/core/keypoint_profiles.py:107-133](). |
| **Base Architectures** | `simple_base` | Implements the Martinez et al. "Simple Baseline" for 3D pose [poem/core/models.py:166-181](). |

### Probabilistic Embeddings
A core feature of POEM is the ability to model pose uncertainty using Gaussian distributions. The `embedding_type` can be configured as `POINT`, `GAUSSIAN`, or `GAUSSIAN_SCALAR_VAR` [poem/core/common.py:114-126]().

For detailed documentation on the embedding frameworks and training pipelines, see **[POEM: Pose Embedding Models](#13.1)**.

**Sources:** [poem/core/keypoint_utils.py:153-181](), [poem/core/input_generator.py:59-121](), [poem/core/common.py:114-126](), [poem/core/models.py:166-181]()

---

## Temporal Cycle-Consistency (TCC) Learning {#13.2}

**TCC** is a self-supervised approach for learning visual representations from videos. It leverages the concept of cycle-consistency to align sequences: if frame A in Video 1 is closest to frame B in Video 2, then frame B should ideally be closest back to frame A [tcc/README.md:1-10]().

### TCC System Architecture
The TCC system is designed to extract embeddings from video frames and evaluate them on tasks like few-shot classification and event completion.

```mermaid
graph LR
    subgraph "Data Input"
        V["Video Data"] --> DP["tcc/datasets.py"]
    end

    subgraph "Feature Extraction"
        DP --> EX["tcc/extract_embeddings.py"]
        EX --> CK["ResNet Checkpoint"]
    end

    subgraph "Learning & Evaluation"
        EX --> AL["tcc/evaluation/algo_loss.py"]
        AL --> EV["tcc/evaluate.py"]
        EV --> KT["tcc/evaluation/kendalls_tau.py"]
    end
```
**Sources:** [tcc/run.sh:27-42](), [tcc/evaluate.py:1-20]()

### Applications and Evaluation
The representations learned via TCC are evaluated using several metrics:
*   **Kendall's Tau**: Measures the temporal consistency of the learned alignment [tcc/evaluation/kendalls_tau.py]().
*   **Few-shot Classification**: Tests the discriminative power of the embeddings with minimal labels [tcc/evaluation/few_shot_classification.py]().
*   **Event Completion**: Evaluates the ability to predict the progress of an action within a video [tcc/evaluation/event_completion.py]().

For details on the loss functions and video alignment utilities, see **[Temporal Cycle-Consistency (TCC) Learning](#13.2)**.

**Sources:** [tcc/run.sh:38-42](), [tcc/README.md:1-15]()

---


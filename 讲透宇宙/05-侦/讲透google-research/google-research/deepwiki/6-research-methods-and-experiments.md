<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 6 Research Methods and Experiments · fetched 2026-11-24 -->

# Research Methods and Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generalized_rates/README.md](generalized_rates/README.md)
- [generalized_rates/fmeasure_optimization/experiments.py](generalized_rates/fmeasure_optimization/experiments.py)
- [generalized_rates/fmeasure_optimization/methods.py](generalized_rates/fmeasure_optimization/methods.py)
- [generalized_rates/kld_optimization/evaluation.py](generalized_rates/kld_optimization/evaluation.py)
- [generalized_rates/kld_optimization/experiments.py](generalized_rates/kld_optimization/experiments.py)
- [generalized_rates/kld_optimization/methods.py](generalized_rates/kld_optimization/methods.py)
- [generalized_rates/requirements.txt](generalized_rates/requirements.txt)
- [generalized_rates/run.sh](generalized_rates/run.sh)
- [invariant_explanations/README.md](invariant_explanations/README.md)
- [invariant_explanations/config.py](invariant_explanations/config.py)
- [invariant_explanations/explanation_utils.py](invariant_explanations/explanation_utils.py)
- [invariant_explanations/main.py](invariant_explanations/main.py)
- [invariant_explanations/other.py](invariant_explanations/other.py)
- [invariant_explanations/plotting.py](invariant_explanations/plotting.py)
- [invariant_explanations/requirements.txt](invariant_explanations/requirements.txt)
- [invariant_explanations/run.sh](invariant_explanations/run.sh)
- [invariant_explanations/test_data/metrics.csv](invariant_explanations/test_data/metrics.csv)
- [invariant_explanations/test_data/weights.npy](invariant_explanations/test_data/weights.npy)
- [invariant_explanations/utils.py](invariant_explanations/utils.py)
- [invariant_explanations/utils_test.py](invariant_explanations/utils_test.py)
- [non_semantic_speech_benchmark/eval_embedding/metrics.py](non_semantic_speech_benchmark/eval_embedding/metrics.py)
- [non_semantic_speech_benchmark/eval_embedding/metrics_test.py](non_semantic_speech_benchmark/eval_embedding/metrics_test.py)
- [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py](non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py)
- [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn_beam.py](non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn_beam.py)
- [policy_eval/create_dataset.py](policy_eval/create_dataset.py)
- [policy_eval/train_eval.py](policy_eval/train_eval.py)
- [pruning_identified_exemplars/README.md](pruning_identified_exemplars/README.md)
- [pruning_identified_exemplars/__init__.py](pruning_identified_exemplars/__init__.py)
- [pruning_identified_exemplars/per_class_accuracy/aggregate_ckpt_metrics.py](pruning_identified_exemplars/per_class_accuracy/aggregate_ckpt_metrics.py)
- [pruning_identified_exemplars/per_class_accuracy/gen_tstatistic.py](pruning_identified_exemplars/per_class_accuracy/gen_tstatistic.py)
- [pruning_identified_exemplars/pie_dataset_gen/aggregate_predictions.py](pruning_identified_exemplars/pie_dataset_gen/aggregate_predictions.py)
- [pruning_identified_exemplars/pie_dataset_gen/generate_pie_dataset.py](pruning_identified_exemplars/pie_dataset_gen/generate_pie_dataset.py)
- [pruning_identified_exemplars/pie_dataset_gen/imagenet_predictions.py](pruning_identified_exemplars/pie_dataset_gen/imagenet_predictions.py)
- [pruning_identified_exemplars/requirements.txt](pruning_identified_exemplars/requirements.txt)
- [pruning_identified_exemplars/robustness_tests/imagenet_corruptions.py](pruning_identified_exemplars/robustness_tests/imagenet_corruptions.py)
- [pruning_identified_exemplars/run.sh](pruning_identified_exemplars/run.sh)
- [pruning_identified_exemplars/save_checkpoint/imagenet_train_eval.py](pruning_identified_exemplars/save_checkpoint/imagenet_train_eval.py)
- [pruning_identified_exemplars/utils/class_level_metrics.py](pruning_identified_exemplars/utils/class_level_metrics.py)
- [pruning_identified_exemplars/utils/data_input.py](pruning_identified_exemplars/utils/data_input.py)
- [pruning_identified_exemplars/utils/model_utils.py](pruning_identified_exemplars/utils/model_utils.py)
- [pruning_identified_exemplars/utils/preprocessing_helper.py](pruning_identified_exemplars/utils/preprocessing_helper.py)
- [pruning_identified_exemplars/utils/resnet_model.py](pruning_identified_exemplars/utils/resnet_model.py)
- [ptopk_patch_selection/image_classification.py](ptopk_patch_selection/image_classification.py)
- [ptopk_patch_selection/lib/data.py](ptopk_patch_selection/lib/data.py)
- [ptopk_patch_selection/lib/preprocess/preprocess_spec.py](ptopk_patch_selection/lib/preprocess/preprocess_spec.py)
- [ptopk_patch_selection/ntsnet.py](ptopk_patch_selection/ntsnet.py)
- [social_rl/adversarial_env/utils.py](social_rl/adversarial_env/utils.py)
- [stochastic_to_deterministic/README.md](stochastic_to_deterministic/README.md)
- [stochastic_to_deterministic/hashing.py](stochastic_to_deterministic/hashing.py)
- [stochastic_to_deterministic/requirements.txt](stochastic_to_deterministic/requirements.txt)
- [stochastic_to_deterministic/run.sh](stochastic_to_deterministic/run.sh)
- [uq_benchmark_2019/README.md](uq_benchmark_2019/README.md)
- [uq_benchmark_2019/array_utils.py](uq_benchmark_2019/array_utils.py)
- [uq_benchmark_2019/array_utils_test.py](uq_benchmark_2019/array_utils_test.py)
- [uq_benchmark_2019/calibration_lib.py](uq_benchmark_2019/calibration_lib.py)
- [uq_benchmark_2019/calibration_lib_test.py](uq_benchmark_2019/calibration_lib_test.py)
- [uq_benchmark_2019/experiment_utils.py](uq_benchmark_2019/experiment_utils.py)
- [uq_benchmark_2019/gaussian_process_kernels.py](uq_benchmark_2019/gaussian_process_kernels.py)
- [uq_benchmark_2019/gaussian_process_kernels_test.py](uq_benchmark_2019/gaussian_process_kernels_test.py)
- [uq_benchmark_2019/metrics_lib.py](uq_benchmark_2019/metrics_lib.py)
- [uq_benchmark_2019/metrics_lib_test.py](uq_benchmark_2019/metrics_lib_test.py)
- [uq_benchmark_2019/mnist/data_lib.py](uq_benchmark_2019/mnist/data_lib.py)
- [uq_benchmark_2019/mnist/experiment.py](uq_benchmark_2019/mnist/experiment.py)
- [uq_benchmark_2019/mnist/experiment_test.py](uq_benchmark_2019/mnist/experiment_test.py)
- [uq_benchmark_2019/mnist/hparams_lib.py](uq_benchmark_2019/mnist/hparams_lib.py)
- [uq_benchmark_2019/mnist/models_lib.py](uq_benchmark_2019/mnist/models_lib.py)
- [uq_benchmark_2019/mnist/run_experiment.py](uq_benchmark_2019/mnist/run_experiment.py)
- [uq_benchmark_2019/run.sh](uq_benchmark_2019/run.sh)
- [uq_benchmark_2019/uq_utils.py](uq_benchmark_2019/uq_utils.py)
- [uq_benchmark_2019/uq_utils_test.py](uq_benchmark_2019/uq_utils_test.py)

</details>



## Purpose and Scope

This page documents specialized research methods and experimental frameworks within the repository, focusing on fairness, model interpretability, and uncertainty quantification. These systems provide tools for evaluating and improving the reliability, transparency, and equity of machine learning models.

For detailed documentation on specific topics:
- **Fairness and Constrained Optimization**: Methods for optimizing models under fairness constraints (e.g., F-measure, KLD) using Lagrangian optimization. See [Fairness and Constrained Optimization](#6.1).
- **Model Interpretability**: Frameworks for generating saliency maps (Grad, IG, GradCAM), identifying influential training exemplars (PIE), and analyzing model invariants. See [Model Interpretability](#6.2).
- **Uncertainty Quantification**: Benchmarking frameworks for evaluating predictive uncertainty under dataset shift across various architectures and kernels. See [Uncertainty Quantification](#6.3).

## Overview

The research methods in this section bridge the gap between theoretical machine learning research and practical model evaluation. They share a common goal of moving beyond standard accuracy metrics to understand *how* and *why* models make decisions, and *when* those decisions can be trusted.

| Research Area | Key Components | Primary Applications |
|--------------|----------------|----------------------|
| **Fairness** | `tfco` integration, Lagrangian optimizers, generalized rates | Reducing demographic disparity in classification tasks. |
| **Interpretability** | Saliency methods, PIE (Pruning Identified Exemplars), CNN Zoo | Debugging model bias, identifying mislabeled data, and explaining individual predictions. |
| **Uncertainty** | Gaussian Processes, Calibration (Temperature Scaling), Ensembles | Detecting out-of-distribution (OOD) data and quantifying prediction confidence. |

**Sources:** [generalized_rates/README.md:1-49](), [uq_benchmark_2019/README.md:1-31](), [pruning_identified_exemplars/README.md:1-40]()

## System Architecture: Research Frameworks

The following diagram maps the high-level research concepts to the specific code entities and directories that implement them.

```mermaid
graph TD
    subgraph "Natural Language Research Space"
        Fairness["Fairness & Constraints"]
        Interp["Model Interpretability"]
        Uncertainty["Uncertainty Quantification"]
    end

    subgraph "Code Entity Space"
        subgraph "Fairness (generalized_rates/)"
            LAG_FM["lagrangian_optimizer_fmeasure"]
            LAG_KLD["lagrangian_optimizer_kld"]
            TFCO["tensorflow_constrained_optimization"]
        end

        subgraph "Interpretability (invariant_explanations/ & pie/)"
            SALIENCY["saliency.core (Grad, IG, GradCAM)"]
            PIE_GEN["generate_pie_dataset.py"]
            CNN_ZOO["process_and_resave_cnn_zoo_data"]
        end

        subgraph "Uncertainty (uq_benchmark_2019/)"
            GP_KERNELS["gaussian_process_kernels.py"]
            CALIB["calibration_lib.py (Temperature Scaling)"]
            METRICS["metrics_lib.py (EER, AUC, Brier)"]
        end
    end

    Fairness --> LAG_FM
    Fairness --> LAG_KLD
    Interp --> SALIENCY
    Interp --> PIE_GEN
    Uncertainty --> GP_KERNELS
    Uncertainty --> CALIB
```

**Sources:** [generalized_rates/fmeasure_optimization/methods.py:168-170](), [invariant_explanations/explanation_utils.py:166-185](), [uq_benchmark_2019/gaussian_process_kernels.py:26-30](), [pruning_identified_exemplars/pie_dataset_gen/generate_pie_dataset.py:1-5]()

## Fairness and Constrained Optimization

The `generalized_rates` framework provides tools to optimize non-differentiable objectives like F-measure or KLD while enforcing fairness constraints. It utilizes the `tensorflow_constrained_optimization` (TFCO) library to formulate these as Lagrangian subproblems.

### Core Components
- **Lagrangian Optimizers**: `lagrangian_optimizer_fmeasure` and `lagrangian_optimizer_kld` implement multi-player games to satisfy constraints during training.
- **Generalized Rates**: Support for metrics that are ratios of linear combinations of rates (e.g., Precision, Recall).
- **Post-Shift Adjustments**: `post_shift_fmeasure` and `post_shift_dp` provide baseline methods for adjusting model thresholds after training.

For details, see [Fairness and Constrained Optimization](#6.1).

**Sources:** [generalized_rates/fmeasure_optimization/methods.py:168-266](), [generalized_rates/kld_optimization/methods.py:202-423]()

## Model Interpretability

The interpretability research focuses on explaining model behavior through feature attribution and training data influence.

### Saliency and Invariants
The `invariant_explanations` project analyzes how explanations (saliency maps) vary across models with different hyperparameters but similar performance.
- **Saliency Methods**: Wrappers for `saliency.core` including `IntegratedGradients`, `GradCam`, and `SmoothGrad` [invariant_explanations/explanation_utils.py:166-185]().
- **CNN Zoo**: Utilities to process and analyze a large population of models to find explanation invariants [invariant_explanations/main.py:144-148]().

### Pruning Identified Exemplars (PIE)
PIE research investigates what models "forget" when they are compressed.
- **PIE Identification**: Using `generate_pie_dataset.py` to find images systematically impacted by sparsity.
- **Data Cleaning**: PIEs often surface mislabeled or ambiguous examples [pruning_identified_exemplars/README.md:24-27]().

For details, see [Model Interpretability](#6.2).

**Sources:** [invariant_explanations/config.py:53-61](), [pruning_identified_exemplars/README.md:67-71]()

## Uncertainty Quantification

The `uq_benchmark_2019` framework provides a rigorous comparison of methods for quantifying predictive uncertainty, particularly under dataset shift.

### Experimental Setup
The benchmark evaluates methods like Vanilla DNNs, Temperature Scaling, Ensembles, and Monte Carlo Dropout across datasets like MNIST, CIFAR-10, and ImageNet [uq_benchmark_2019/README.md:14-27]().

### Technical Implementation
```mermaid
graph LR
    subgraph "Kernel Definitions"
        RBF["RBFKernelFn"]
        MATERN["MaternKernelFn"]
        LIN["LinearKernelFn"]
    end

    subgraph "Evaluation Metrics"
        EER["calculate_eer"]
        AUC["calculate_auc"]
        DP["dprime_from_auc"]
    end

    RBF --> GP["Gaussian Process Model"]
    MATERN --> GP
    GP --> EER
    GP --> AUC
```

- **Kernels**: Specialized layers for Gaussian Processes, such as `RBFKernelFn` [uq_benchmark_2019/gaussian_process_kernels.py:26-30]() and `MaternKernelFn` [uq_benchmark_2019/gaussian_process_kernels.py:92-95]().
- **Metrics**: Standardized evaluation using Equal Error Rate (EER) [non_semantic_speech_benchmark/eval_embedding/metrics.py:34-47]() and Calibration error.

For details, see [Uncertainty Quantification](#6.3).

**Sources:** [uq_benchmark_2019/gaussian_process_kernels.py:171-175](), [non_semantic_speech_benchmark/eval_embedding/metrics.py:89-94]()

## Summary of Research Utilities

| Utility | File Path | Role |
|---------|-----------|------|
| `calculate_eer` | `non_semantic_speech_benchmark/eval_embedding/metrics.py` | Calculates Equal Error Rate for binary classifiers [non_semantic_speech_benchmark/eval_embedding/metrics.py:34-47](). |
| `normalize_explans` | `invariant_explanations/explanation_utils.py` | Normalizes saliency maps for consistent cross-model comparison [invariant_explanations/explanation_utils.py:34-55](). |
| `RBFKernelFn` | `uq_benchmark_2019/gaussian_process_kernels.py` | Keras layer providing an Exponentiated Quadratic kernel for GPs [uq_benchmark_2019/gaussian_process_kernels.py:26-30](). |
| `train_and_get_score` | `non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py` | Orchestrates training and evaluation for embedding-based research [non_semantic_speech_benchmark/eval_embedding/sklearn/train_and_eval_sklearn.py:33-46](). |

**Sources:** [non_semantic_speech_benchmark/eval_embedding/metrics.py:34-47](), [invariant_explanations/explanation_utils.py:34-55](), [uq_benchmark_2019/gaussian_process_kernels.py:26-30]()

---


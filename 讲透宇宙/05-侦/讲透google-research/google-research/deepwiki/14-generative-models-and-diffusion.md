<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 14 Generative Models and Diffusion · fetched 2026-11-24 -->

# Generative Models and Diffusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [attribution/README.md](attribution/README.md)
- [attribution/__init__.py](attribution/__init__.py)
- [attribution/requirements.txt](attribution/requirements.txt)
- [attribution/run.sh](attribution/run.sh)
- [coltran/README.md](coltran/README.md)
- [coltran/coltran.png](coltran/coltran.png)
- [coltran/coltran_images.png](coltran/coltran_images.png)
- [coltran/configs/color_upsampler.py](coltran/configs/color_upsampler.py)
- [coltran/configs/colorizer.py](coltran/configs/colorizer.py)
- [coltran/configs/spatial_upsampler.py](coltran/configs/spatial_upsampler.py)
- [coltran/custom_colorize.py](coltran/custom_colorize.py)
- [coltran/datasets.py](coltran/datasets.py)
- [coltran/requirements.txt](coltran/requirements.txt)
- [coltran/run.py](coltran/run.py)
- [coltran/sample.py](coltran/sample.py)
- [coltran/utils/train_utils.py](coltran/utils/train_utils.py)
- [dreg_estimators/README.md](dreg_estimators/README.md)
- [dreg_estimators/__init__.py](dreg_estimators/__init__.py)
- [dreg_estimators/main_loop.py](dreg_estimators/main_loop.py)
- [dreg_estimators/model.py](dreg_estimators/model.py)
- [dreg_estimators/requirements.txt](dreg_estimators/requirements.txt)
- [dreg_estimators/run.sh](dreg_estimators/run.sh)
- [dreg_estimators/utils.py](dreg_estimators/utils.py)
- [explaining_risk_increase/input_fn.py](explaining_risk_increase/input_fn.py)
- [explaining_risk_increase/input_fn_test.py](explaining_risk_increase/input_fn_test.py)
- [explaining_risk_increase/observation_sequence_model.py](explaining_risk_increase/observation_sequence_model.py)
- [explaining_risk_increase/observation_sequence_model_test.py](explaining_risk_increase/observation_sequence_model_test.py)
- [gift/pipelines/gradual_adaptation_with_mixup.py](gift/pipelines/gradual_adaptation_with_mixup.py)
- [gift/pipelines/manifold_mixup.py](gift/pipelines/manifold_mixup.py)
- [gift/pipelines/multi_env_domain_adversarial.py](gift/pipelines/multi_env_domain_adversarial.py)
- [gift/pipelines/multi_env_end2end.py](gift/pipelines/multi_env_end2end.py)
- [gift/pipelines/multi_env_manifold_mixup.py](gift/pipelines/multi_env_manifold_mixup.py)
- [gift/pipelines/multi_env_trainer.py](gift/pipelines/multi_env_trainer.py)
- [gift/pipelines/pipeline_utils.py](gift/pipelines/pipeline_utils.py)
- [gift/pipelines/self_adaptive_trainer.py](gift/pipelines/self_adaptive_trainer.py)
- [gift/pipelines/trainer.py](gift/pipelines/trainer.py)
- [graph_compression/README.md](graph_compression/README.md)
- [graph_compression/compression_lib/decompose_matrix.py](graph_compression/compression_lib/decompose_matrix.py)
- [graph_embedding/watch_your_step/run.sh](graph_embedding/watch_your_step/run.sh)
- [large_margin/README.md](large_margin/README.md)
- [large_margin/__init__.py](large_margin/__init__.py)
- [large_margin/eval.py](large_margin/eval.py)
- [large_margin/margin_loss.py](large_margin/margin_loss.py)
- [large_margin/margin_loss_test.py](large_margin/margin_loss_test.py)
- [large_margin/mnist/data_provider.py](large_margin/mnist/data_provider.py)
- [large_margin/mnist/data_provider_test.py](large_margin/mnist/data_provider_test.py)
- [large_margin/mnist/mnist_config.py](large_margin/mnist/mnist_config.py)
- [large_margin/mnist/mnist_model.py](large_margin/mnist/mnist_model.py)
- [large_margin/mnist/mnist_model_test.py](large_margin/mnist/mnist_model_test.py)
- [large_margin/requirements.txt](large_margin/requirements.txt)
- [large_margin/run.sh](large_margin/run.sh)
- [large_margin/scripts/run_local.sh](large_margin/scripts/run_local.sh)
- [large_margin/train.py](large_margin/train.py)
- [meta_reward_learning/semantic_parsing/experiment_single.py](meta_reward_learning/semantic_parsing/experiment_single.py)
- [ncsnv3/datasets.py](ncsnv3/datasets.py)
- [ncsnv3/ncsn_lib.py](ncsnv3/ncsn_lib.py)
- [ncsnv3/sampling.py](ncsnv3/sampling.py)
- [ncsnv3/utils.py](ncsnv3/utils.py)
- [resolve_ref_exp_elements_ml/elements_embeddings.py](resolve_ref_exp_elements_ml/elements_embeddings.py)
- [sufficient_input_subsets/run.sh](sufficient_input_subsets/run.sh)
- [supcon/inputs_test.py](supcon/inputs_test.py)
- [uncertainties/scripts/train_local.sh](uncertainties/scripts/train_local.sh)

</details>



This page provides an overview of generative modeling research within the `google-research` repository. The codebase spans several paradigms, including autoregressive transformers for image colorization, score-based diffusion models for high-fidelity synthesis, and advanced Variational Autoencoder (VAE) estimators.

## System Architecture Overview

The generative modeling tools are categorized by their underlying mathematical frameworks: axial transformers for conditional synthesis, noise-conditional score networks for diffusion-based sampling, and Doubly Reparameterized Gradient (DReG) estimators for latent variable models.

### Natural Language to Code Entity Mapping

The following diagram maps high-level research components to their specific implementations in the codebase.

**Component Mapping Diagram**
```mermaid
graph TD
    subgraph "Image Synthesis"
        A["Colorization Transformer"] --> B["coltran/models/colorizer.py"]
        A --> C["coltran/models/upsampler.py"]
    end

    subgraph "Diffusion & Scores"
        D["Score-Based Generative Models"] --> E["ncsnv3/ncsn_lib.py"]
        D --> F["ncsnv3/sampling.py"]
    end

    subgraph "Latent Variable Models"
        G["DReG Estimators"] --> H["dreg_estimators/model.py"]
        G --> I["dreg_estimators/main_loop.py"]
    end

    subgraph "Training Infrastructure"
        J["Checkpointing"] --> K["ncsnv3/utils.py:Checkpoint"]
        L["Data Pipelines"] --> M["coltran/datasets.py:get_dataset"]
        L --> N["ncsnv3/datasets.py"]
    end
```
**Sources:** [coltran/models/colorizer.py:1-20](), [ncsnv3/ncsn_lib.py:1-20](), [dreg_estimators/model.py:37-101](), [ncsnv3/utils.py:83-108]()

---

## Colorization Transformer (ColTran)

The Colorization Transformer (ColTran) is a modular system for image colorization based on axial transformers. It treats colorization as a multi-modal problem, where a single grayscale input can correspond to multiple plausible RGB outputs [coltran/README.md:26-29]().

The system consists of three primary components:
1.  **Colorizer**: An autoregressive, self-attention model that coarsely colorizes low-resolution (64x64) images [coltran/README.md:39-39](). Defined in `ColTranCore` [coltran/models/colorizer.py]().
2.  **Color Upsampler**: A parallel self-attention network that refines coarse low-resolution samples into 64x64 RGB images [coltran/README.md:40-41](). Defined in `ColorUpsampler` [coltran/models/upsampler.py]().
3.  **Spatial Upsampler**: A network that super-resolves the low-resolution RGB image into a final 256x256 output [coltran/README.md:42-42](). Defined in `SpatialUpsampler` [coltran/models/upsampler.py]().

For details on the transformer architecture and sampling pipeline, see **[Colorization Transformer (ColTran)](#14.1)**.

**Sources:** [coltran/README.md:35-45](), [coltran/run.py:153-172]()

---

## Score-Based Generative Models (NCSNv3)

This framework implements Noise-Conditional Score Networks (NCSN), a class of generative models that learn to estimate the score (gradient of the log-density) of a distribution at different noise levels.

The implementation includes:
*   **Noise-Conditional Score Networks**: Core model architectures designed to handle varying noise scales [ncsnv3/ncsn_lib.py]().
*   **Sampling Algorithms**: Implementations of Langevin dynamics and other score-based sampling methods to generate data from the learned score fields [ncsnv3/sampling.py]().
*   **GIFT Pipelines**: General Implicit Fine-Tuning (GIFT) for domain adaptation and multi-environment training [gift/pipelines/pipeline_utils.py:41-52]().

For details on the score-based framework and sampling configurations, see **[Score-Based Generative Models (NCSNv3)](#14.2)**.

**Sources:** [ncsnv3/ncsn_lib.py:1-20](), [gift/pipelines/pipeline_utils.py:41-61]()

---

## Variational Autoencoders and DReG Estimators

The repository includes research into improving the training of Importance Weighted Autoencoders (IWAE) using Doubly Reparameterized Gradient (DReG) estimators. These estimators reduce the variance of gradient updates in latent variable models.

### Model Entities and Data Flow
The following diagram illustrates the interaction between the Bernoulli/Normal conditional distributions and the IWAE training loop.

**DReG Model Data Flow**
```mermaid
graph LR
    subgraph "Latent Space"
        Input["Observations"] --> QZ["ConditionalNormal (q_z)"]
        QZ --> Latent["z samples"]
    end

    subgraph "Generative Path"
        Latent --> PX["ConditionalBernoulli (p_x_given_z)"]
        PX --> Reconstruction["Reconstructed x"]
    end

    subgraph "Optimization"
        Reconstruction --> IWAE["iwae() estimator"]
        IWAE --> Grads["DReG Gradients"]
        Grads --> Update["Optimizer"]
    end
```
**Sources:** [dreg_estimators/model.py:37-170](), [dreg_estimators/model.py:176-183]()

### Key Classes:
*   `ConditionalBernoulli`: A Bernoulli distribution conditioned on tensor inputs via a fully connected network [dreg_estimators/model.py:37-46]().
*   `ConditionalNormal`: A Normal distribution used typically for the inference network $q(z|x)$ [dreg_estimators/model.py:101-112]().
*   `iwae()`: The primary function for computing gradients using IWAE/DReG estimators [dreg_estimators/model.py:176-184]().

**Sources:** [dreg_estimators/model.py:37-184]()

---

## Domain Adaptation and Multi-Environment Training (GIFT)

The `gift` (General Implicit Fine-Tuning) sub-package provides infrastructure for training generative and discriminative models across multiple domains or environments.

*   **Trainer**: A base class for JAX/Flax training loops, handling pmapped training steps and evaluation [gift/pipelines/trainer.py:36-62]().
*   **MultiEnvTrainer**: Extends the base trainer to handle datasets with multiple distinct environments, useful for domain generalization research [gift/pipelines/multi_env_trainer.py:32-49]().
*   **TrainState**: A `flax.struct.dataclass` that encapsulates the global step, optimizer, model state, and RNG keys for replicated training [gift/pipelines/pipeline_utils.py:41-52]().

**Sources:** [gift/pipelines/trainer.py:36-62](), [gift/pipelines/multi_env_trainer.py:32-49](), [gift/pipelines/pipeline_utils.py:41-52]()

---


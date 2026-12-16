<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 7 Loss Functions and Training Techniques · fetched 2026-11-19 -->

# Loss Functions and Training Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [config/examples/train_lora_hidream_48.yaml](config/examples/train_lora_hidream_48.yaml)
- [jobs/process/GenerateProcess.py](jobs/process/GenerateProcess.py)
- [jobs/process/TrainSDRescaleProcess.py](jobs/process/TrainSDRescaleProcess.py)
- [jobs/process/TrainSliderProcessOld.py](jobs/process/TrainSliderProcessOld.py)
- [toolkit/guidance.py](toolkit/guidance.py)
- [toolkit/pipelines.py](toolkit/pipelines.py)
- [toolkit/reference_adapter.py](toolkit/reference_adapter.py)
- [toolkit/sampler.py](toolkit/sampler.py)

</details>



## Purpose and Scope

This document details the loss calculation pipeline and training techniques used throughout the AI Toolkit. It covers base loss types, loss targets, SNR weighting strategies, mask multipliers, guidance loss functions, and advanced loss modifiers. These techniques enable training diffusion models with fine-grained control over what the network learns and how strongly different regions or concepts are emphasized.

For information about the training loop and gradient flow, see [SDTrainer Implementation](#3.3). For optimizer and scheduler configuration, see [Training Configuration](#2.4).

**Sources:** [toolkit/config_modules.py:344-551](), [extensions_built_in/sd_trainer/SDTrainer.py:1-120]()

## Loss Calculation Architecture

The loss calculation system in AI Toolkit is modular and extensible, with multiple stages of processing that transform raw model predictions into a final loss value. The pipeline flows through base loss calculation, SNR weighting, mask multiplication, and optional additional loss components.

### Loss Calculation Flow

```mermaid
graph TB
    ModelPred["Model Prediction<br/>(noise_pred)"]
    Target["Loss Target<br/>(noise, source, etc.)"]
    
    BaseType["Base Loss Type<br/>loss_type"]
    MSE["MSE Loss"]
    MAE["MAE Loss"]
    Wavelet["Wavelet Loss"]
    Stepped["Stepped Loss"]
    
    BaseLoss["Base Loss Value<br/>(per-sample)"]
    
    SNRWeight["SNR Weighting<br/>apply_snr_weight()"]
    FixedSNR["Fixed SNR Gamma"]
    MinSNR["Min-SNR Gamma"]
    LearnableSNR["Learnable SNR+GOS"]
    
    WeightedLoss["SNR-Weighted Loss"]
    
    MaskMult["Mask Multipliers<br/>(spatial weighting)"]
    
    PriorLoss["Prior Prediction Loss<br/>(if inverted_mask_prior)"]
    
    DFELoss["DFE Loss<br/>(if diffusion_feature_extractor)"]
    
    GuidanceLoss["Guidance Loss<br/>(if do_guided_loss)"]
    
    FinalLoss["Final Loss Value"]
    
    ModelPred --> BaseType
    Target --> BaseType
    
    BaseType --> MSE
    BaseType --> MAE
    BaseType --> Wavelet
    BaseType --> Stepped
    
    MSE --> BaseLoss
    MAE --> BaseLoss
    Wavelet --> BaseLoss
    Stepped --> BaseLoss
    
    BaseLoss --> SNRWeight
    
    SNRWeight --> FixedSNR
    SNRWeight --> MinSNR
    SNRWeight --> LearnableSNR
    
    FixedSNR --> WeightedLoss
    MinSNR --> WeightedLoss
    LearnableSNR --> WeightedLoss
    
    WeightedLoss --> MaskMult
    
    MaskMult --> FinalLoss
    PriorLoss --> FinalLoss
    DFELoss --> FinalLoss
    GuidanceLoss --> FinalLoss
```

**Figure 1: Loss Calculation Pipeline Overview**

The system supports multiple loss types and targets that can be configured independently. The `TrainConfig` class in `toolkit/config_modules.py` exposes these parameters, while `SDTrainer.calculate_loss()` in `extensions_built_in/sd_trainer/SDTrainer.py` orchestrates the calculation.

**Sources:** [toolkit/config_modules.py:344-551](), [extensions_built_in/sd_trainer/SDTrainer.py:472-588]()

## Base Loss Types and Targets

### Loss Type Configuration

The `loss_type` parameter in `TrainConfig` determines how the difference between prediction and target is measured.

| Loss Type | Configuration Value | Implementation | Use Case |
|-----------|-------------------|----------------|----------|
| Mean Squared Error | `"mse"` | `torch.nn.functional.mse_loss()` | Standard diffusion training, default choice |
| Mean Absolute Error | `"mae"` | `torch.nn.functional.l1_loss()` | More robust to outliers, smoother gradients |
| Wavelet Loss | `"wavelet"` | `wavelet_loss()` | Frequency-domain training, preserves fine details |
| Stepped Loss | `"stepped"` | `stepped_loss()` | Multi-scale loss calculation |

**Sources:** [toolkit/config_modules.py:484](), [extensions_built_in/sd_trainer/SDTrainer.py:590-615](), [toolkit/util/losses.py:38-39]()

### Loss Target Configuration

The `loss_target` parameter determines what the model prediction is compared against.

```mermaid
graph LR
    subgraph "Loss Targets (LossTarget Literal)"
        Noise["noise<br/>Standard noise prediction"]
        Source["source<br/>Original latents"]
        Unaug["unaugmented<br/>Pre-augmentation latents"]
        DiffNoise["differential_noise<br/>Differential between states"]
    end
    
    Config["TrainConfig.loss_target"]
    
    CalcLoss["SDTrainer.calculate_loss()"]
    
    Config --> CalcLoss
    
    CalcLoss --> Noise
    CalcLoss --> Source
    CalcLoss --> Unaug
    CalcLoss --> DiffNoise
    
    Noise --> Target["Selected Target Tensor"]
    Source --> Target
    Unaug --> Target
    DiffNoise --> Target
```

**Figure 2: Loss Target Selection in Code Entity Space**

| Loss Target | Purpose | When to Use |
|-------------|---------|-------------|
| `"noise"` | Predict the noise added to latents | Standard diffusion training, most common |
| `"source"` | Predict the original clean latents | Direct latent prediction, v-prediction models |
| `"unaugmented"` | Target pre-augmentation latents | Preserving specific image characteristics |
| `"differential_noise"` | Predict differential between states | Slider training, concept manipulation |

For more technical details on targets, see [Loss Types and Targets](#7.1).

**Sources:** [toolkit/config_modules.py:440-441](), [extensions_built_in/sd_trainer/SDTrainer.py:505-588]()

## SNR Weighting Strategies

Signal-to-Noise Ratio (SNR) weighting adjusts the loss contribution of different timesteps during training.

### Fixed SNR and Min-SNR Gamma

Fixed SNR gamma clamps the weight of low-noise timesteps using `snr_gamma` [toolkit/config_modules.py:374](). Min-SNR gamma, configured via `min_snr_gamma` [toolkit/config_modules.py:376](), provides better balance across the entire noise schedule by computing `min(snr, gamma) / max(snr, gamma)` inside `apply_snr_weight` [toolkit/train_tools.py:101-115]().

### Learnable SNR with GOS

Enabled via `learnable_snr_gos` [toolkit/config_modules.py:378](), the `LearnableSNRGamma` class [toolkit/train_tools.py:27-58]() treats weighting as a trainable parameter, allowing the network to discover the optimal distribution. For details on these strategies, see [SNR Weighting Strategies](#7.2).

**Sources:** [toolkit/config_modules.py:374-378](), [toolkit/train_tools.py:27-58](), [toolkit/train_tools.py:101-115]()

## Guidance Loss Functions

Guidance loss functions enable advanced training techniques by running multiple predictions with different conditioning. The toolkit supports several `GuidanceType` variants [toolkit/guidance.py:11]().

```mermaid
graph TB
    Config["TrainConfig<br/>do_guided_loss: true"]
    
    Dispatcher["SDTrainer.get_guidance_loss()"]
    
    Targeted["targeted<br/>get_targeted_guidance_loss()"]
    Polarity["polarity<br/>get_guided_loss_polarity()"]
    TNT["tnt<br/>get_guided_tnt()"]
    TargetedPol["targeted_polarity<br/>get_targeted_polarity_loss()"]
    Direct["direct<br/>get_direct_guidance_loss()"]
    TargetedFlow["targeted_flow<br/>targeted_flow_guidance()"]
    
    Loss["Guidance Loss Value"]
    
    Config --> Dispatcher
    
    Dispatcher --> Targeted
    Dispatcher --> Polarity
    Dispatcher --> TNT
    Dispatcher --> TargetedPol
    Dispatcher --> Direct
    Dispatcher --> TargetedFlow
    
    Targeted --> Loss
    Polarity --> Loss
    TNT --> Loss
    TargetedPol --> Loss
    Direct --> Loss
    TargetedFlow --> Loss
```

**Figure 3: Guidance Loss System (toolkit/guidance.py)**

The `get_targeted_polarity_loss` function [toolkit/guidance.py:60-172]() is an example of a guidance loss that manipulates latents and noise to achieve a targeted polarity effect. This involves creating conditional and unconditional latent differences and applying them to the noise.

For details on each variant, see [Guidance Loss Functions](#7.3).

**Sources:** [toolkit/guidance.py:11-11](), [toolkit/guidance.py:60-172](), [toolkit/config_modules.py:542-547](), [extensions_built_in/sd_trainer/SDTrainer.py:20-20]()

## Advanced Loss Modifiers

The toolkit includes several advanced modifiers to improve training stability and quality:

*   **Differential Output Preservation (DOP):** Prevents the model from changing when the trigger word is absent, enabled via `diff_output_preservation` [extensions_built_in/sd_trainer/SDTrainer.py:92-103]().
*   **Diffusion Feature Extraction (DFE):** Uses a `DiffusionFeatureExtractor` for perceptual loss, allowing the model to focus on structural or semantic features rather than just pixel values [extensions_built_in/sd_trainer/SDTrainer.py:89-89]().
*   **Target Norm Standardization:** Stabilizes training by matching prediction statistics to a prior using `target_norm_std` [toolkit/config_modules.py:469]().
*   **Mean-Flow Loss:** Specific to flow-matching models, providing specialized loss calculation for velocity prediction [toolkit/config_modules.py:472]().
*   **Rescale Process:** The `TrainSDRescaleProcess` [jobs/process/TrainSDRescaleProcess.py:51-51]() is a specialized training process that generates latent tensors at a specific resolution and then trains a model to rescale them. This process involves generating `noise_pred_target` and `latents` [jobs/process/TrainSDRescaleProcess.py:165-166]() at a higher resolution and then reducing their size using `ReductionKernel` [jobs/process/TrainSDRescaleProcess.py:60-65]() to train a model to predict the higher resolution from a lower one.

For implementation details, see [Advanced Loss Modifiers](#7.4).

**Sources:** [extensions_built_in/sd_trainer/SDTrainer.py:92-103](), [toolkit/config_modules.py:469-472](), [jobs/process/TrainSDRescaleProcess.py:51-51](), [jobs/process/TrainSDRescaleProcess.py:60-65](), [jobs/process/TrainSDRescaleProcess.py:165-166]()

## Training Configuration Examples

### Standard LoRA Training
```yaml
train:
  loss_type: "mse"
  loss_target: "noise"
  min_snr_gamma: 5.0
```
**Sources:** [config/examples/train_lora_hidream_48.yaml:55-57]()

### Flow Matching with Learnable SNR
```yaml
train:
  noise_scheduler: "flowmatch"
  loss_type: "mse"
  loss_target: "noise"
  learnable_snr_gos: true
```
**Sources:** [config/examples/train_lora_hidream_48.yaml:55-57]()

---


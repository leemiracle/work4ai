<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 9 Loss Functions and Metrics · fetched 2026-12-09 -->

# Loss Functions and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [utils/audio_utils.py](utils/audio_utils.py)
- [utils/dataset.py](utils/dataset.py)
- [utils/losses.py](utils/losses.py)
- [utils/metrics.py](utils/metrics.py)

</details>



## Purpose and Scope

This document covers the loss functions used during model training and the evaluation metrics used during validation and inference. Loss functions guide gradient-based optimization during training, while metrics provide human-interpretable quality measurements for model selection and comparison. 

For information about how losses are integrated into the training loop, see [Core Training System](#4). For details on validation pipeline execution and metric computation, see [Validation System](#5).

---

## System Overview

The system implements a **multi-loss composition** approach for training and a comprehensive **metric suite** for evaluation. Loss functions operate in both time and frequency domains, can be combined with configurable weights, and support robust variants for outlier handling. Metrics include standard signal processing measures (SDR, SI-SDR) and perceptual quality metrics (AuraSTFT, Log-WMSE, bleedless/fullness).

```mermaid
graph TB
    subgraph "Training: Loss Composition"
        ChoiceLoss["choice_loss()<br/>[utils/losses.py:191-295]"]
        Args["argparse.Namespace<br/>Loss selection & coefficients"]
        Config["ConfigDict<br/>Loss hyperparameters"]
        
        Args --> ChoiceLoss
        Config --> ChoiceLoss
        
        MaskedLoss["masked_loss()<br/>Quantile-masked MSE"]
        MSELoss["nn.MSELoss()<br/>Standard MSE"]
        L1Loss["F.l1_loss()<br/>Mean absolute error"]
        MultiSTFT["multistft_loss()<br/>Multi-res STFT"]
        LogWMSE["log_wmse_loss<br/>Perceptual weighted MSE"]
        SpecRMSE["spec_rmse_loss()<br/>STFT domain RMSE"]
        SpecMasked["spec_masked_loss()<br/>Robust spectral loss"]
        
        ChoiceLoss --> MaskedLoss
        ChoiceLoss --> MSELoss
        ChoiceLoss --> L1Loss
        ChoiceLoss --> MultiSTFT
        ChoiceLoss --> LogWMSE
        ChoiceLoss --> SpecRMSE
        ChoiceLoss --> SpecMasked
        
        CompositeLoss["Weighted Sum<br/>total = Σ(coef_i × loss_i)"]
        
        MaskedLoss --> CompositeLoss
        MSELoss --> CompositeLoss
        L1Loss --> CompositeLoss
        MultiSTFT --> CompositeLoss
        LogWMSE --> CompositeLoss
        SpecRMSE --> CompositeLoss
        SpecMasked --> CompositeLoss
    end
    
    subgraph "Evaluation: Metric Computation"
        GetMetrics["get_metrics()<br/>[utils/metrics.py:359-429]"]
        MetricList["List of metric names"]
        RefEstMix["reference, estimate, mixture<br/>numpy arrays"]
        
        MetricList --> GetMetrics
        RefEstMix --> GetMetrics
        
        SDR["sdr()<br/>Signal-to-Distortion Ratio"]
        KSDR["k_sdr()<br/>Normalized SDR"]
        SISDR["si_sdr()<br/>Scale-Invariant SDR"]
        L1Freq["L1Freq_metric()<br/>Spectral L1 distance"]
        LogWMSEMetric["LogWMSE_metric()<br/>Perceptual quality"]
        AuraSTFT["AuraSTFT_metric()<br/>STFT-based quality"]
        AuraMRSTFT["AuraMRSTFT_metric()<br/>Multi-res STFT quality"]
        BleedFull["bleed_full()<br/>Bleedless & Fullness"]
        
        GetMetrics --> SDR
        GetMetrics --> KSDR
        GetMetrics --> SISDR
        GetMetrics --> L1Freq
        GetMetrics --> LogWMSEMetric
        GetMetrics --> AuraSTFT
        GetMetrics --> AuraMRSTFT
        GetMetrics --> BleedFull
        
        MetricsDict["Dict of metric values<br/>{'sdr': 8.5, 'si_sdr': 9.2, ...}"]
        
        SDR --> MetricsDict
        KSDR --> MetricsDict
        SISDR --> MetricsDict
        L1Freq --> MetricsDict
        LogWMSEMetric --> MetricsDict
        AuraSTFT --> MetricsDict
        AuraMRSTFT --> MetricsDict
        BleedFull --> MetricsDict
    end
    
    TrainLoop["Training Loop<br/>[train.py]"]
    ValidLoop["Validation Loop<br/>[valid.py]"]
    
    TrainLoop --> CompositeLoss
    ValidLoop --> MetricsDict
```

**Sources:** [utils/losses.py:191-295](), [utils/metrics.py:359-429]()

---

## Loss Function Factory: `choice_loss`

The `choice_loss` function ([utils/losses.py:191-295]()) builds a composite loss callable from configuration. It returns a function `multi_loss(y_pred, y_true, x=None)` that sums all enabled loss terms weighted by their coefficients.

### Function Signature

```python
def choice_loss(
    args: argparse.Namespace,
    config: ConfigDict
) -> Callable[[Any, Any, Union[Any, None]], torch.Tensor]
```

### Configuration Parameters

| Parameter | Type | Location | Description |
|-----------|------|----------|-------------|
| `args.loss` | List[str] | CLI/args | List of loss names to enable (e.g., `['mse_loss', 'multistft_loss']`) |
| `args.masked_loss_coef` | float | CLI/args | Weight coefficient for masked loss |
| `args.mse_loss_coef` | float | CLI/args | Weight coefficient for MSE loss |
| `args.l1_loss_coef` | float | CLI/args | Weight coefficient for L1 loss |
| `args.multistft_loss_coef` | float | CLI/args | Weight coefficient for multi-resolution STFT loss |
| `args.log_wmse_loss_coef` | float | CLI/args | Weight coefficient for log-WMSE loss |
| `args.spec_rmse_loss_coef` | float | CLI/args | Weight coefficient for spectral RMSE loss |
| `args.spec_masked_loss_coef` | float | CLI/args | Weight coefficient for spectral masked loss |
| `config.training.q` | float | Config | Quantile threshold for masked losses (default: 0.9) |
| `config.training.coarse_loss_clip` | bool | Config | Whether to average spatial dims before masking |

**Sources:** [utils/losses.py:191-295]()

---

## Time-Domain Loss Functions

### 1. Masked Loss (Robust MSE)

**Function:** `masked_loss(y_, y, q, coarse=True)` ([utils/losses.py:49-81]())

Computes a quantile-masked MSE that provides robustness to outliers by discarding the largest residuals. Only residuals below the `q`-quantile threshold are included in the loss calculation.

**Mathematical Formulation:**
```
loss_elementwise = (y_pred - y_true)²
quantile_threshold = quantile(loss_elementwise, q)
mask = loss_elementwise < quantile_threshold
loss = mean(loss_elementwise * mask)
```

**Parameters:**
- `y_` (torch.Tensor): Predicted tensor
- `y` (torch.Tensor): Ground truth tensor  
- `q` (float): Quantile threshold in (0, 1], typically 0.9
- `coarse` (bool): If True, average over last two dimensions before masking

**Use Case:** Provides robustness against outliers and artifacts in training data. Particularly useful when training data contains occasional corrupted chunks or alignment issues.

**Sources:** [utils/losses.py:49-81]()

### 2. MSE Loss

**Function:** `nn.MSELoss()` (PyTorch standard)

Standard mean squared error loss. Enabled when `'mse_loss'` is in `args.loss`.

**Mathematical Formulation:**
```
loss = mean((y_pred - y_true)²)
```

**Use Case:** Basic time-domain fidelity. Simple and stable for initial training phases.

**Sources:** [utils/losses.py:229-233]()

### 3. L1 Loss

**Function:** `F.l1_loss()` (PyTorch standard)

Mean absolute error loss. Enabled when `'l1_loss'` is in `args.loss`.

**Mathematical Formulation:**
```
loss = mean(|y_pred - y_true|)
```

**Use Case:** Less sensitive to outliers than MSE. Often combined with spectral losses for balanced time-frequency optimization.

**Sources:** [utils/losses.py:235-238]()

---

## Frequency-Domain Loss Functions

### 4. Multi-Resolution STFT Loss

**Function:** `multistft_loss(y_, y, loss_multistft)` ([utils/losses.py:12-46]())

Computes loss across multiple STFT resolutions using the `auraloss.freq.MultiResolutionSTFTLoss` library. Compares magnitude spectrograms at different time-frequency resolutions for comprehensive spectral matching.

**STFT Parameters (from config):**

```python
loss_options = dict(config.get('loss_multistft', {}))
# Typical values:
# fft_sizes = [1024, 2048, 4096]
# hop_sizes = [256, 512, 1024]
# win_lengths = [1024, 2048, 4096]
```

**Processing:**
1. Reshapes input tensors to (B, C*T, L) if needed
2. Computes STFT at multiple resolutions
3. Compares magnitude spectra with configurable weights
4. Returns combined spectral distance

**Use Case:** Ensures frequency-domain fidelity across multiple time-frequency trade-offs. Critical for music separation where both transient (high-time-resolution) and tonal (high-frequency-resolution) content matters.

**Sources:** [utils/losses.py:12-46](), [utils/losses.py:240-246]()

### 5. Log-WMSE Loss

**Function:** `LogWMSE` from `torch_log_wmse` library ([utils/losses.py:248-259]())

Perceptual weighted MSE operating in log-magnitude spectral space. Implements frequency-dependent weighting that aligns with human auditory perception.

**Parameters:**
- `audio_length`: Audio duration in seconds (computed from chunk_size / sample_rate)
- `sample_rate`: Typically 44100 Hz
- `return_as_loss`: True (returns loss value, not metric)
- `bypass_filter`: Configurable frequency filtering bypass

**Signature:**
```python
log_wmse(mixture, y_pred, y_true)
```

**Note:** This loss requires the mixture input `x` in addition to predictions and targets.

**Use Case:** Emphasizes perceptually important frequency regions. Useful for vocal separation where intelligibility in speech frequency bands is critical.

**Sources:** [utils/losses.py:248-259]()

### 6. Spectral RMSE Loss

**Function:** `spec_rmse_loss(estimate, sources, stft_config)` ([utils/losses.py:83-125]())

Computes RMSE in the complex STFT domain by representing complex values as real+imaginary pairs and applying L2 distance.

**STFT Configuration (from model config):**
```python
stft_config = {
    'n_fft': config.model.nfft,          # typically 4096
    'hop_length': config.model.hop_size,  # typically 1024
    'win_length': config.model.win_size,  # typically 4096
    'center': True,
    'normalized': config.model.normalized
}
```

**Processing:**
1. Compute STFT for predictions and targets
2. Convert complex values to (real, imag) representation
3. Compute MSE over spectral representation
4. Take square root (RMSE) and mean over dimensions

**Use Case:** Direct spectral-domain optimization. Particularly effective for models that operate internally in STFT domain (e.g., MDX23C, SCNet).

**Sources:** [utils/losses.py:83-125](), [utils/losses.py:261-271]()

### 7. Spectral Masked Loss

**Function:** `spec_masked_loss(estimate, sources, stft_config, q, coarse)` ([utils/losses.py:128-188]())

Quantile-masked MSE in the complex STFT domain. Combines the robustness of masked loss with frequency-domain optimization.

**Processing:**
1. Compute STFT for predictions and targets
2. Calculate elementwise MSE in spectral domain
3. Optionally average over spectral dimensions (if coarse=True)
4. Mask out highest-error elements using q-quantile threshold

**Use Case:** Robust spectral optimization. Useful when frequency content varies significantly across chunks or when harmonics/transients need different treatment.

**Sources:** [utils/losses.py:128-188](), [utils/losses.py:273-287]()

---

## Loss Function Usage in Training

```mermaid
graph LR
    subgraph "Configuration Phase"
        ConfigFile["config.yaml<br/>loss_multistft settings<br/>training.q, coarse_loss_clip"]
        ArgsParse["parse_args_train()<br/>--loss=['mse_loss','multistft_loss']<br/>--mse_loss_coef=1.0<br/>--multistft_loss_coef=0.5"]
    end
    
    subgraph "Loss Initialization"
        ChoiceLoss["loss_fn = choice_loss(args, config)"]
    end
    
    subgraph "Training Loop"
        Forward["model(mixture)<br/>→ predictions"]
        LossCompute["loss = loss_fn(predictions, sources, mixture)"]
        Backward["loss.backward()"]
        OptStep["optimizer.step()"]
    end
    
    ConfigFile --> ChoiceLoss
    ArgsParse --> ChoiceLoss
    ChoiceLoss --> Forward
    Forward --> LossCompute
    LossCompute --> Backward
    Backward --> OptStep
```

**Note:** Some models (BS-Roformer, Conformer, BSMamba2) compute loss internally in their `forward()` method. For these models, the external loss computation is bypassed.

**Sources:** [utils/losses.py:191-295](), Training scripts

---

## Evaluation Metrics System

The metrics system provides comprehensive quality assessment for separated audio. Unlike loss functions (which must be differentiable), metrics can use non-differentiable operations and external libraries for more accurate quality measurement.

### Metric Factory: `get_metrics`

**Function:** `get_metrics(metrics, reference, estimate, mix, device='cpu', k=10)` ([utils/metrics.py:359-429]())

Computes requested metrics on reference-estimate pairs and returns a dictionary of results.

**Parameters:**
- `metrics` (List[str]): List of metric names to compute
- `reference` (np.ndarray): Ground truth audio, shape (channels, length)
- `estimate` (np.ndarray): Predicted audio, shape (channels, length)
- `mix` (np.ndarray): Mixture audio, shape (channels, length)
- `device` (str): Computation device ('cpu' or 'cuda')
- `k` (float): Normalization parameter for k_sdr metric

**Returns:** Dictionary mapping metric names to float values

**Sources:** [utils/metrics.py:359-429]()

---

## Signal-to-Distortion Ratio Metrics

### 1. SDR (Signal-to-Distortion Ratio)

**Function:** `sdr(references, estimates)` ([utils/metrics.py:8-34]())

Standard SDR metric measuring the ratio of signal energy to distortion energy in decibels.

**Mathematical Formulation:**
```
num = Σ(reference²)
den = Σ((reference - estimate)²)
SDR = 10 × log₁₀(num / den)
```

**Input Shape:** (num_sources, num_channels, num_samples)  
**Output:** Array of SDR values (dB) for each source  
**Interpretation:** Higher is better. Typical good values: 7-10 dB

**Sources:** [utils/metrics.py:8-34]()

### 2. K-SDR (Normalized SDR)

**Function:** `k_sdr(sdr, K=10.0)` ([utils/metrics.py:37-40]())

Bounded normalization of SDR using logarithmic scaling to [0, 100] range.

**Mathematical Formulation:**
```
sdr_clipped = clip(sdr, -K+ε, K)
k_sdr = 100 × log(1 + sdr + K) / log(1 + 2K)
```

**Parameters:**
- `sdr` (float): Raw SDR value in dB
- `K` (float): Clipping bound, default 10.0

**Output:** Normalized score in [0, 100]  
**Use Case:** Provides bounded scores suitable for progress tracking and model comparison across different separation tasks.

**Sources:** [utils/metrics.py:37-40]()

### 3. SI-SDR (Scale-Invariant SDR)

**Function:** `si_sdr(reference, estimate)` ([utils/metrics.py:43-72]())

Scale-invariant variant that normalizes for relative scaling between estimate and reference before computing SDR.

**Mathematical Formulation:**
```
scale = Σ(estimate × reference) / Σ(reference²)
reference_scaled = reference × scale
SI-SDR = 10 × log₁₀(Σ(reference_scaled²) / Σ((reference_scaled - estimate)²))
```

**Input Shape:** (num_sources, num_channels, num_samples)  
**Output:** Single SI-SDR value (dB)  
**Advantage:** Invariant to scaling, making it more robust for comparing models with different output calibrations.

**Sources:** [utils/metrics.py:43-72]()

---

## Frequency-Domain Metrics

### 4. L1 Frequency Metric

**Function:** `L1Freq_metric(reference, estimate, fft_size=2048, hop_size=1024, device='cpu')` ([utils/metrics.py:75-125]())

Computes L1 distance between magnitude spectrograms and scales to [0, 100] range.

**Processing:**
1. Compute STFT for reference and estimate
2. Extract magnitude spectrograms
3. Calculate L1 loss: `loss = 10 × F.l1_loss(estimate_mag, reference_mag)`
4. Scale: `metric = 100 / (1 + loss)`

**Parameters:**
- `fft_size` (int): FFT size, default 2048
- `hop_size` (int): Hop size, default 1024

**Output:** Score in [0, 100], higher is better  
**Use Case:** Simple spectral similarity measure. Fast to compute, useful for quick quality checks.

**Sources:** [utils/metrics.py:75-125]()

### 5. Log-WMSE Metric

**Function:** `LogWMSE_metric(reference, estimate, mixture, device='cpu')` ([utils/metrics.py:128-174]())

Perceptual quality metric using weighted MSE in log-magnitude spectral space with frequency-dependent weighting.

**Implementation:** Uses `torch_log_wmse.LogWMSE` library with:
```python
LogWMSE(
    audio_length = reference.shape[-1] / 44100,
    sample_rate = 44100,
    return_as_loss = False,  # Return as metric (higher is better)
    bypass_filter = False
)
```

**Output:** Float value, higher is better  
**Use Case:** Correlates well with perceptual quality. Emphasizes frequency regions important for human hearing.

**Sources:** [utils/metrics.py:128-174]()

### 6. AuraSTFT Metric

**Function:** `AuraSTFT_metric(reference, estimate, device='cpu')` ([utils/metrics.py:177-221]())

STFT-based quality metric from the `auraloss` library using log-magnitude and spectral centroid loss.

**Implementation:** Uses `auraloss.freq.STFTLoss` with:
```python
STFTLoss(
    w_log_mag = 1.0,  # Weight for log magnitude
    w_lin_mag = 0.0,  # Weight for linear magnitude
    w_sc = 1.0,       # Weight for spectral centroid
    device = device
)
```

**Scaling:** `metric = 100 / (1 + 10 × stft_loss)`

**Output:** Score in [0, 100], higher is better  
**Use Case:** Captures both spectral magnitude and centroid information for comprehensive quality assessment.

**Sources:** [utils/metrics.py:177-221]()

### 7. AuraMRSTFT Metric

**Function:** `AuraMRSTFT_metric(reference, estimate, device='cpu')` ([utils/metrics.py:224-272]())

Multi-resolution STFT quality metric with mel-scale frequency representation and perceptual weighting.

**Implementation:** Uses `auraloss.freq.MultiResolutionSTFTLoss` with:
```python
MultiResolutionSTFTLoss(
    fft_sizes = [1024, 2048, 4096],
    hop_sizes = [256, 512, 1024],
    win_lengths = [1024, 2048, 4096],
    scale = "mel",
    n_bins = 128,
    sample_rate = 44100,
    perceptual_weighting = True,
    device = device
)
```

**Scaling:** `metric = 100 / (1 + 10 × mrstft_loss)`

**Output:** Score in [0, 100], higher is better  
**Use Case:** Most comprehensive spectral metric. Evaluates quality across multiple time-frequency resolutions with perceptual weighting.

**Sources:** [utils/metrics.py:224-272]()

---

## Separation Quality Metrics

### 8. Bleedless and Fullness

**Function:** `bleed_full(reference, estimate, sr=44100, n_fft=4096, hop_length=1024, n_mels=512, device='cpu')` ([utils/metrics.py:275-356]())

Computes two complementary metrics analyzing mel-spectrogram differences:

**Bleedless:** Measures how much the estimate avoids "bleeding" artifacts (unintended content from other sources).

**Fullness:** Measures how well the estimate retains the complete source content without missing components.

**Processing:**
1. Compute mel-spectrograms for reference and estimate
2. Convert to dB scale (amplitude to dB)
3. Calculate difference: `diff = estimate_db - reference_db`
4. Separate positive (bleeding) and negative (missing content) regions
5. Compute metrics:
   - `bleedless = 100 / (mean(positive_diff) + 1)`
   - `fullness = 100 / (-mean(negative_diff) + 1)`

**Output:** Tuple of (bleedless, fullness), each in [0, 100], higher is better

**Parameters:**
- `n_fft` (int): FFT size for mel-spectrogram, default 4096
- `n_mels` (int): Number of mel bins, default 512

**Use Case:** Diagnoses separation quality issues. Low bleedless indicates contamination from other sources. Low fullness indicates missing content or excessive attenuation.

**Sources:** [utils/metrics.py:275-356]()

---

## Metrics Computation Flow

```mermaid
graph TB
    subgraph "Validation Input"
        Track["Audio Track"]
        Model["Trained Model"]
    end
    
    subgraph "Separation"
        Demix["demix(config, model, mixture, device)<br/>[utils/model_utils.py]"]
        Mixture["mixture audio"]
        Estimates["separated stems"]
    end
    
    subgraph "Reference Loading"
        LoadRef["Load ground truth stems<br/>from validation dataset"]
        RefStems["reference stems"]
    end
    
    subgraph "Metric Computation"
        GetMetrics["get_metrics(metrics, ref, est, mix)"]
        
        TimeMetrics["Time-Domain Metrics"]
        FreqMetrics["Frequency-Domain Metrics"]
        QualityMetrics["Quality Metrics"]
        
        SDRCalc["sdr()"]
        KSDRCalc["k_sdr()"]
        SISDRCalc["si_sdr()"]
        
        L1FreqCalc["L1Freq_metric()"]
        LogWMSECalc["LogWMSE_metric()"]
        AuraSTFTCalc["AuraSTFT_metric()"]
        AuraMRSTFTCalc["AuraMRSTFT_metric()"]
        
        BleedFullCalc["bleed_full()"]
        
        GetMetrics --> TimeMetrics
        GetMetrics --> FreqMetrics
        GetMetrics --> QualityMetrics
        
        TimeMetrics --> SDRCalc
        TimeMetrics --> KSDRCalc
        TimeMetrics --> SISDRCalc
        
        FreqMetrics --> L1FreqCalc
        FreqMetrics --> LogWMSECalc
        FreqMetrics --> AuraSTFTCalc
        FreqMetrics --> AuraMRSTFTCalc
        
        QualityMetrics --> BleedFullCalc
    end
    
    subgraph "Results"
        MetricsDict["Metrics Dictionary<br/>{'sdr': 8.5, 'si_sdr': 9.2,<br/>'l1_freq': 87.3, ...}"]
        PerInstrument["Per-instrument metrics"]
        Average["Average across instruments"]
    end
    
    Track --> Mixture
    Mixture --> Demix
    Model --> Demix
    Demix --> Estimates
    
    Track --> LoadRef
    LoadRef --> RefStems
    
    RefStems --> GetMetrics
    Estimates --> GetMetrics
    Mixture --> GetMetrics
    
    SDRCalc --> MetricsDict
    KSDRCalc --> MetricsDict
    SISDRCalc --> MetricsDict
    L1FreqCalc --> MetricsDict
    LogWMSECalc --> MetricsDict
    AuraSTFTCalc --> MetricsDict
    AuraMRSTFTCalc --> MetricsDict
    BleedFullCalc --> MetricsDict
    
    MetricsDict --> PerInstrument
    PerInstrument --> Average
```

**Sources:** [utils/metrics.py:359-429](), [valid.py]()

---

## Metric Selection Guidelines

### Recommended Metric Combinations

| Use Case | Primary Metrics | Secondary Metrics |
|----------|----------------|-------------------|
| **General Evaluation** | SDR, SI-SDR | L1Freq, AuraSTFT |
| **Vocal Separation** | SDR, SI-SDR | Bleedless, Fullness |
| **Perceptual Quality** | AuraMRSTFT, LogWMSE | SI-SDR |
| **Model Comparison** | K-SDR, SI-SDR | AuraMRSTFT |
| **Fast Evaluation** | SDR, L1Freq | - |
| **Comprehensive Assessment** | All metrics | - |

### Metric Characteristics

| Metric | Speed | Perceptual Correlation | Use in Training | Notes |
|--------|-------|----------------------|-----------------|-------|
| SDR | Fast | Good | No | Standard baseline metric |
| K-SDR | Fast | Good | No | Normalized version of SDR |
| SI-SDR | Fast | Good | No | Scale-invariant, robust |
| L1Freq | Fast | Moderate | No | Simple spectral measure |
| LogWMSE | Medium | Excellent | Yes (as loss) | Perceptual weighting |
| AuraSTFT | Medium | Good | Yes (as loss) | Single-resolution STFT |
| AuraMRSTFT | Slow | Excellent | Yes (as loss) | Multi-resolution STFT |
| Bleedless | Slow | Good | No | Diagnoses contamination |
| Fullness | Slow | Good | No | Diagnoses missing content |

**Sources:** [utils/metrics.py:1-430]()

---

## Configuration Examples

### Example 1: Multi-Loss Training Configuration

```yaml
# In config YAML
training:
  q: 0.95                    # Quantile threshold for masked losses
  coarse_loss_clip: true     # Average before masking
  bypass_filter: false       # Enable frequency filtering in log_wmse

loss_multistft:
  fft_sizes: [1024, 2048, 4096]
  hop_sizes: [256, 512, 1024]
  win_lengths: [1024, 2048, 4096]
  w_log_mag: 1.0
  w_lin_mag: 0.0
  w_sc: 1.0
```

```bash
# Command line arguments
python train.py \
  --config_path configs/config_vocals_bs_roformer.yaml \
  --loss masked_loss multistft_loss l1_loss \
  --masked_loss_coef 1.0 \
  --multistft_loss_coef 0.5 \
  --l1_loss_coef 0.3
```

**Sources:** [utils/losses.py:191-295]()

### Example 2: Validation Metrics Configuration

```python
# In validation script
metrics_to_compute = [
    'sdr',
    'si_sdr', 
    'l1_freq',
    'aura_mrstft',
    'bleedless',
    'fullness'
]

# Compute metrics for each instrument
for instrument in instruments:
    metrics_dict = get_metrics(
        metrics=metrics_to_compute,
        reference=reference_audio,
        estimate=predicted_audio,
        mix=mixture_audio,
        device='cuda'
    )
    print(f"{instrument} - SDR: {metrics_dict['sdr']:.2f} dB")
```

**Sources:** [utils/metrics.py:359-429](), [valid.py]()

---

## Implementation Notes

### Loss Function Considerations

1. **Gradient Stability:** Masked losses provide more stable gradients by filtering outliers
2. **Multi-Scale Training:** Combining time-domain (L1/MSE) and frequency-domain (MultiSTFT) losses improves both temporal and spectral fidelity
3. **Coefficient Tuning:** Start with equal weights and adjust based on validation metrics
4. **Memory Usage:** Spectral losses require additional memory for STFT computation

### Metric Computation Considerations

1. **Audio Length Alignment:** `get_metrics` automatically aligns audio lengths to the minimum before computation ([utils/metrics.py:396-400]())
2. **Device Selection:** GPU acceleration significantly speeds up frequency-domain metrics
3. **Batch Processing:** For validation on large datasets, metrics are computed per-track and averaged
4. **Numerical Stability:** Small epsilon values (1e-8) are added to prevent division by zero

**Sources:** [utils/losses.py:1-296](), [utils/metrics.py:1-430]()

---

## Related Pages

- [Core Training System](#4) - Integration of loss functions in training loop
- [Validation System](#5) - Metric computation during validation
- [Configuration System](#11) - YAML configuration of losses and metrics
- [Model Architectures](#8) - Models with internal loss computation

---


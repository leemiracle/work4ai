<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 7 Advanced Topics · fetched 2026-12-09 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nnsvs/acoustic_models/__init__.py](nnsvs/acoustic_models/__init__.py)
- [nnsvs/acoustic_models/multistream.py](nnsvs/acoustic_models/multistream.py)
- [nnsvs/acoustic_models/sinsy.py](nnsvs/acoustic_models/sinsy.py)
- [nnsvs/acoustic_models/tacotron_f0.py](nnsvs/acoustic_models/tacotron_f0.py)
- [nnsvs/acoustic_models/util.py](nnsvs/acoustic_models/util.py)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/bin/train_acoustic.py](nnsvs/bin/train_acoustic.py)
- [nnsvs/diffsinger/denoiser.py](nnsvs/diffsinger/denoiser.py)
- [nnsvs/diffsinger/diffusion.py](nnsvs/diffsinger/diffusion.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/layers/__init__.py](nnsvs/layers/__init__.py)
- [nnsvs/layers/conv.py](nnsvs/layers/conv.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [tests/test_acoustic_models.py](tests/test_acoustic_models.py)
- [tests/test_diffusion.py](tests/test_diffusion.py)
- [tests/test_mdn.py](tests/test_mdn.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_model_configs.py](tests/test_model_configs.py)
- [tests/util.py](tests/util.py)

</details>



This page covers advanced modeling techniques and specialized features in NNSVS. For basic model architectures, see [Model Types Overview](#2.2). For acoustic model configuration, see [Acoustic Models](#2.4). For training standard models, see [Standard Model Training](#4.4).

## Multi-stream Acoustic Models

Multi-stream acoustic models predict different feature streams (MGC, F0, V/UV, BAP, or mel-spectrogram) using separate sub-models with conditional dependencies between streams. This approach allows each stream to use specialized architectures and enables more accurate modeling of inter-stream relationships.

### Conditional Dependency Patterns

NNSVS implements multiple conditional dependency patterns for multi-stream acoustic modeling:

```mermaid
graph TB
    subgraph "MultistreamSeparateF0ParametricModel"
        C1["Linguistic Context C"]
        LF0_1["LF0 Model"]
        MGC_1["MGC Model"]
        VUV_1["V/UV Model"]
        BAP_1["BAP Model"]
        
        C1 --> LF0_1
        C1 --> MGC_1
        C1 --> VUV_1
        C1 --> BAP_1
        LF0_1 --> MGC_1
        LF0_1 --> VUV_1
        LF0_1 --> BAP_1
    end
    
    subgraph "NPSSMultistreamParametricModel"
        C2["Linguistic Context C"]
        LF0_2["LF0 Model"]
        MGC_2["MGC Model"]
        BAP_2["BAP Model"]
        VUV_2["V/UV Model"]
        
        C2 --> LF0_2
        C2 --> MGC_2
        C2 --> BAP_2
        C2 --> VUV_2
        LF0_2 --> MGC_2
        LF0_2 --> BAP_2
        MGC_2 --> VUV_2
        BAP_2 --> VUV_2
        LF0_2 --> VUV_2
    end
```

**Conditional Dependency Formulas:**

| Model | Conditional Dependency |
|-------|------------------------|
| `MultistreamSeparateF0ParametricModel` | p(MGC, LF0, VUV, BAP \| C) = p(LF0\|C) p(MGC\|LF0, C) p(BAP\|LF0, C) p(VUV\|LF0, C) |
| `NPSSMultistreamParametricModel` | p(MGC, LF0, VUV, BAP \| C) = p(LF0\|C) p(MGC\|LF0, C) p(BAP\|LF0, C) p(VUV\|LF0, BAP, C) |

Sources: [nnsvs/acoustic_models/multistream.py:16-172](), [nnsvs/acoustic_models/multistream.py:174-384]()

### NPSSMultistreamParametricModel Implementation

The `NPSSMultistreamParametricModel` cascades predictions with explicit conditional inputs:

```mermaid
graph LR
    Input["Input Features<br/>(B, T, in_dim)"]
    LF0_Pred["lf0_model(x, lengths)"]
    MGC_Input["concat([x, lf0], dim=-1)"]
    MGC_Pred["mgc_model(mgc_inp, lengths)"]
    BAP_Input["concat([x, lf0], dim=-1)"]
    BAP_Pred["bap_model(bap_inp, lengths)"]
    VUV_Input["concat([x, lf0, bap], dim=-1)"]
    VUV_Pred["vuv_model(vuv_inp, lengths)"]
    Output["concat([mgc, lf0, vuv, bap])"]
    
    Input --> LF0_Pred
    Input --> MGC_Input
    LF0_Pred --> MGC_Input
    MGC_Input --> MGC_Pred
    Input --> BAP_Input
    LF0_Pred --> BAP_Input
    BAP_Input --> BAP_Pred
    Input --> VUV_Input
    LF0_Pred --> VUV_Input
    BAP_Pred --> VUV_Input
    VUV_Input --> VUV_Pred
    
    MGC_Pred --> Output
    LF0_Pred --> Output
    VUV_Pred --> Output
    BAP_Pred --> Output
```

**Key Configuration Parameters:**

| Parameter | Description | Example |
|-----------|-------------|---------|
| `vuv_model_bap_conditioning` | Use BAP for V/UV prediction | `True` |
| `vuv_model_bap0_conditioning` | Use only 0-th BAP coef | `False` |
| `vuv_model_lf0_conditioning` | Use LF0 for V/UV prediction | `True` |
| `vuv_model_mgc_conditioning` | Use MGC for V/UV prediction | `False` |

Sources: [nnsvs/acoustic_models/multistream.py:286-374](), [tests/test_acoustic_models.py:229-298]()

### Teacher Forcing and Inference Modes

Multi-stream models support both teacher forcing (training) and cascaded inference:

```mermaid
graph TB
    subgraph "Training Mode (Teacher Forcing)"
        TF_Input["forward(x, lengths, y)"]
        TF_Split["split_streams(y, stream_sizes)"]
        TF_Models["Sub-models use<br/>ground truth y_lf0, y_mgc, etc."]
        TF_Output["Predicted streams"]
        
        TF_Input --> TF_Split
        TF_Split --> TF_Models
        TF_Models --> TF_Output
    end
    
    subgraph "Inference Mode"
        Inf_Input["inference(x, lengths)"]
        Inf_Cascade["Cascaded prediction<br/>using predicted outputs"]
        Inf_Output["Concatenated streams"]
        
        Inf_Input --> Inf_Cascade
        Inf_Cascade --> Inf_Output
    end
```

During training with teacher forcing enabled, the model receives ground truth features for conditioning. At inference time, predictions are cascaded sequentially.

Sources: [nnsvs/acoustic_models/multistream.py:113-166](), [nnsvs/acoustic_models/multistream.py:304-354]()

### Hybrid MDN and Non-MDN Streams

`NPSSMDNMultistreamParametricModel` supports mixing MDN and non-MDN sub-models per stream, indicated by `PredictionType.MULTISTREAM_HYBRID`:

```mermaid
graph LR
    Input["Input"]
    LF0["LF0 Model<br/>(MDN or non-MDN)"]
    MGC["MGC Model<br/>(MDN or non-MDN)"]
    BAP["BAP Model<br/>(MDN or non-MDN)"]
    VUV["V/UV Model<br/>(typically non-MDN)"]
    
    Input --> LF0
    Input --> MGC
    Input --> BAP
    Input --> VUV
    
    LF0 --> |"(pi, sigma, mu)<br/>or tensor"| Combine
    MGC --> |"(pi, sigma, mu)<br/>or tensor"| Combine
    BAP --> |"(pi, sigma, mu)<br/>or tensor"| Combine
    VUV --> |"tensor"| Combine
    
    Combine["Handle per-stream<br/>prediction types"]
```

The training loop in `train_acoustic.py` handles each stream's prediction type individually when computing losses.

Sources: [nnsvs/acoustic_models/multistream.py:386-543](), [nnsvs/bin/train_acoustic.py:81-131]()

## Diffusion-based Models

Diffusion models learn to denoise acoustic features through iterative refinement, enabling high-quality feature generation. NNSVS implements Gaussian diffusion based on the DiffSinger architecture.

### GaussianDiffusion Architecture

```mermaid
graph TB
    subgraph "GaussianDiffusion Components"
        Encoder["encoder<br/>(optional)<br/>Encodes linguistic features"]
        Denoise["denoise_fn<br/>(DiffNet)<br/>Predicts noise"]
        Schedule["Beta Schedule<br/>linear or cosine"]
    end
    
    subgraph "Training Process"
        X0["x_0 (clean features)<br/>(B, T, out_dim)"]
        Noise["epsilon ~ N(0, I)"]
        T_Sample["t ~ Uniform(0, K_step)"]
        XT["x_t = sqrt(alpha_t) * x_0<br/>+ sqrt(1-alpha_t) * epsilon"]
        PredNoise["denoise_fn(x_t, t, cond)"]
        Loss["MSE(epsilon, pred_noise)"]
        
        X0 --> XT
        Noise --> XT
        T_Sample --> XT
        XT --> PredNoise
        Noise --> Loss
        PredNoise --> Loss
    end
```

The `GaussianDiffusion` class manages the diffusion process with configurable noise schedules and denoising steps.

Sources: [nnsvs/diffsinger/diffusion.py:54-244]()

### Beta Schedules

NNSVS supports two beta schedules for the diffusion process:

| Schedule Type | Formula | Parameters |
|---------------|---------|------------|
| `linear` | `betas = linspace(min_beta, max_beta, K_step)` | `max_beta=0.06` |
| `cosine` | Based on cosine function | `s=0.008` |

```python
# Linear schedule
betas = np.linspace(min_beta, max_beta, timesteps)

# Cosine schedule (from OpenReview forum)
alphas_cumprod = cos(((x/steps) + s)/(1+s) * pi * 0.5)^2
betas = 1 - (alphas_cumprod[1:] / alphas_cumprod[:-1])
```

The schedule is configured via `schedule_type` and `scheduler_params` in the model configuration.

Sources: [nnsvs/diffsinger/diffusion.py:27-51]()

### Training and Inference

**Training Forward Pass:**

```mermaid
sequenceDiagram
    participant Model as GaussianDiffusion
    participant Denoise as denoise_fn
    
    Note over Model: forward(x, lengths, y)
    Model->>Model: Encode x with encoder (optional)
    Model->>Model: Normalize y with _norm()
    Model->>Model: Sample t ~ Uniform(0, K_step)
    Model->>Model: Sample noise ~ N(0, I)
    Model->>Model: x_t = q_sample(y, t, noise)
    Model->>Denoise: noise_pred = denoise_fn(x_t, t, cond)
    Note over Model: Return (noise, noise_pred) for loss
```

**Inference Process:**

The inference process iteratively denoises from random noise to clean features:

```mermaid
graph LR
    XK["x_K ~ N(0, I)<br/>(random noise)"]
    Step1["p_sample(x_K, K-1, cond)"]
    XK1["x_{K-1}"]
    Step2["p_sample(x_{K-1}, K-2, cond)"]
    Dots["..."]
    Step3["p_sample(x_1, 0, cond)"]
    X0["x_0<br/>(clean features)"]
    
    XK --> Step1
    Step1 --> XK1
    XK1 --> Step2
    Step2 --> Dots
    Dots --> Step3
    Step3 --> X0
```

The number of inference steps can be reduced using PNDM speedup (configurable via `pndm_speedup` parameter).

Sources: [nnsvs/diffsinger/diffusion.py:245-327](), [tests/test_diffusion.py:51-93]()

### DiffNet Denoiser

The `DiffNet` denoiser network predicts noise at each diffusion step:

| Component | Description |
|-----------|-------------|
| `SinusoidalPosEmb` | Encodes diffusion timestep |
| `ResidualBlock` | Dilated convolution blocks with diffusion step conditioning |
| `Conv1d` layers | Process spectrogram with residual connections |

Sources: [nnsvs/diffsinger/denoiser.py:1-156]()

### Normalization for Diffusion

Diffusion models assume data in [-1, 1]. NNSVS applies normalization:

```python
def _norm(self, x, a_max=10):
    return x / a_max

def _denorm(self, x, a_max=10):
    return x * a_max
```

The `norm_scale` parameter (default 10) controls this scaling.

Sources: [nnsvs/diffsinger/diffusion.py:148-153]()

## Residual F0 Prediction

Residual F0 prediction models the difference between predicted F0 and the input musical score F0, enabling better pitch accuracy and expressiveness. This technique was introduced in the Sinsy system.

### Motivation and Formulation

Instead of directly predicting log-F0 values, residual models predict:

```
lf0_pred = lf0_score + tanh(lf0_residual) * max_lf0_ratio
```

Where:
- `lf0_score`: log-F0 from musical score (denormalized)
- `lf0_residual`: predicted residual
- `max_lf0_ratio`: maximum deviation in log scale
- `tanh()`: bounds the residual to prevent artifacts

```mermaid
graph LR
    Input["Input Features"]
    ScoreF0["lf0_score<br/>(from input[in_lf0_idx])"]
    Model["Residual F0 Model"]
    Residual["lf0_residual<br/>(bounded by tanh)"]
    Final["lf0_pred = lf0_score + residual"]
    
    Input --> ScoreF0
    Input --> Model
    Model --> Residual
    ScoreF0 --> Final
    Residual --> Final
```

The residual is constrained to `±residual_f0_max_cent` (default 600 cents = ±6 semitones).

Sources: [nnsvs/acoustic_models/util.py:8-57]()

### ResF0 Model Variants

NNSVS provides multiple residual F0 model architectures:

| Model Class | Base Architecture | MDN Support |
|-------------|-------------------|-------------|
| `ResF0Conv1dResnet` | Conv1d + ResNet blocks | Yes (`use_mdn=True`) |
| `ResF0VariancePredictor` | Stacked Conv1d + LayerNorm | Yes (`use_mdn=True`) |
| `ResF0TransformerEncoder` | Self-attention blocks | Yes (`use_mdn=True`) |
| `ResSkipF0FFConvLSTM` | FFN + Conv + LSTM with skip connections | Yes (`use_mdn=True`) |

All residual F0 models require these configuration parameters:

```yaml
in_lf0_idx: 300           # Index of LF0 in input features
in_lf0_min: 5.3936276     # Min LF0 in training data (denormalized)
in_lf0_max: 6.491111      # Max LF0 in training data (denormalized)
out_lf0_idx: 180          # Index of LF0 in output features
out_lf0_mean: 5.953093    # Mean of LF0 in training data
out_lf0_scale: 0.234352   # Std of LF0 in training data
```

Sources: [nnsvs/acoustic_models/__init__.py:53-235](), [tests/test_acoustic_models.py:32-61]()

### Residual F0 in Multi-stream Models

Multi-stream models use residual F0 prediction for the LF0 stream and return both the final output and residual values:

```mermaid
graph TB
    Forward["forward(x, lengths, y)"]
    LF0Model["lf0_model(x, lengths, y_lf0)"]
    Residual["lf0, lf0_residual"]
    OtherStreams["mgc, vuv, bap<br/>(conditioned on lf0)"]
    Return["return (concat([mgc, lf0, vuv, bap]),<br/>lf0_residual)"]
    
    Forward --> LF0Model
    LF0Model --> Residual
    Residual --> OtherStreams
    Residual --> Return
    OtherStreams --> Return
```

The `lf0_residual` tensor is used for pitch regularization during training.

Sources: [nnsvs/acoustic_models/multistream.py:125-166](), [nnsvs/base.py:149-157]()

### Pitch Regularization Loss

During training, residual F0 predictions are regularized to prevent overly large deviations:

```python
# In train_acoustic.py
if pitch_reg_weight > 0.0 and lf0_residual is not None:
    loss_pitch = (pitch_reg_dyn_ws * lf0_residual.abs()).masked_select(mask).mean()
    loss = loss_feats + pitch_reg_weight * loss_pitch
```

Configuration parameters:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `pitch_reg_weight` | Weight for pitch regularization loss | 1.0 |
| `pitch_reg_dyn_ws` | Dynamic weighting per frame | Computed from note boundaries |

Sources: [nnsvs/bin/train_acoustic.py:175-185](), [nnsvs/train_util.py:1555-1616]()

## MDN and Probabilistic Models

Mixture Density Networks (MDNs) model output distributions as mixtures of Gaussians, enabling probabilistic predictions and better handling of multi-modal distributions.

### MDNLayer Architecture

The `MDNLayer` outputs parameters for a Mixture of Gaussians:

```mermaid
graph LR
    Input["Input Features<br/>(B, T, in_dim)"]
    
    LogPi["log_pi<br/>Linear(in_dim, G*D or G)<br/>Log mixture weights"]
    LogSigma["log_sigma<br/>Linear(in_dim, G*D)<br/>Log std deviations"]
    Mu["mu<br/>Linear(in_dim, G*D)<br/>Means"]
    
    Input --> LogPi
    Input --> LogSigma
    Input --> Mu
    
    LogPi --> Softmax["log_softmax"]
    
    Softmax --> Output["(log_pi, log_sigma, mu)"]
    LogSigma --> Output
    Mu --> Output
```

**Output Shapes:**
- `dim_wise=False`: `log_pi` is `(B, T, G)`, models joint distribution
- `dim_wise=True`: `log_pi` is `(B, T, G, D)`, models independent 1-D GMMs per dimension

Sources: [nnsvs/mdn.py:6-75]()

### MDN Loss Computation

The MDN loss is the negative log-likelihood of the data under the mixture model:

```python
# Pseudo-code for MDN loss
def mdn_loss(log_pi, log_sigma, mu, target):
    # Create Gaussian distributions N(mu, exp(log_sigma))
    dist = Normal(loc=mu, scale=exp(log_sigma))
    
    # Log probability of target under each Gaussian
    log_prob = dist.log_prob(target)
    
    # Combine with mixture weights
    if dim_wise:
        loss = log_prob + log_pi  # (B, T, G, D)
    else:
        loss = sum(log_prob, dim=-1) + log_pi  # (B, T, G)
    
    # Negative log-likelihood
    return -logsumexp(loss, dim=2)
```

**Numerical Stability Features:**
1. Log-space computations throughout
2. Clipping of `log_sigma` and `log_pi` to prevent underflow
3. Clamping of centered targets to ±5 standard deviations

Sources: [nnsvs/mdn.py:78-154]()

### Inference with MDN

At inference time, the most probable Gaussian component is selected:

```mermaid
graph TB
    MDNOutput["MDN Forward Pass<br/>(log_pi, log_sigma, mu)"]
    MaxComponent["max_component = argmax(log_pi, dim=2)"]
    OneHot["one_hot(max_component, num_gaussians)"]
    SelectMu["max_mu = sum(mu * one_hot, dim=2)"]
    SelectSigma["max_sigma = exp(sum(log_sigma * one_hot, dim=2))"]
    Output["Return (max_mu, max_sigma)"]
    
    MDNOutput --> MaxComponent
    MaxComponent --> OneHot
    OneHot --> SelectMu
    OneHot --> SelectSigma
    SelectMu --> Output
    SelectSigma --> Output
```

The `mdn_get_most_probable_sigma_and_mu` function implements this selection.

Alternatively, `mdn_get_sample` samples from the selected Gaussian:

```python
max_sigma, max_mu = mdn_get_most_probable_sigma_and_mu(log_pi, log_sigma, mu)
dist = Normal(loc=max_mu, scale=max_sigma)
sample = dist.sample()
```

Sources: [nnsvs/mdn.py:167-212](), [nnsvs/mdn.py:215-242]()

### MLPG with MDN Predictions

When MDN models predict features with dynamic coefficients, MLPG requires variance information:

```python
# From predict_acoustic in gen.py
max_mu, max_sigma = acoustic_model.inference(x, lengths)

# Denormalize variance
max_sigma_sq = max_sigma**2 * acoustic_out_scaler.var_

# Apply MLPG
pred_acoustic = multi_stream_mlpg(
    max_mu,                      # Static + dynamic features
    max_sigma_sq,                # Variance for each component
    get_windows(num_windows),
    stream_sizes,
    has_dynamic_features
)
```

The variance from the MDN prediction is combined with the scaler's variance for MLPG.

Sources: [nnsvs/gen.py:597-617](), [nnsvs/bin/generate.py:52-78]()

### MDN Model Examples

Common MDN-based models in NNSVS:

| Model | Use Case | Configuration |
|-------|----------|---------------|
| `MDN` | Simple feed-forward MDN | `num_gaussians=8, dim_wise=False` |
| `MDNv2` | MDN with dropout | `num_gaussians=8, dropout=0.5` |
| `RMDN` | RNN-based MDN | `num_gaussians=8, num_layers=2` |
| `Conv1dResnet` with `use_mdn=True` | ConvNet MDN | `num_gaussians=8` |

Sources: [nnsvs/model.py:541-701](), [tests/test_model.py:95-136]()

## Vibrato Modeling

Vibrato modeling captures periodic pitch fluctuations in singing voice. NNSVS supports extraction and modeling of vibrato parameters for enhanced expressiveness.

### Vibrato Parameter Extraction

Vibrato is characterized by three parameters:

| Parameter | Description | Unit |
|-----------|-------------|------|
| Amplitude | Magnitude of F0 fluctuation | Cents |
| Frequency | Rate of fluctuation | Hz |
| Phase | Initial phase offset | Radians |

These parameters can be extracted from acoustic features and included as additional output streams.

Sources: [nnsvs/pitch.py:1-200]()

### Vibrato Modeling Modes

NNSVS supports two vibrato modeling approaches:

```mermaid
graph TB
    subgraph "Sine Mode"
        Sine_Params["Predicted vibrato<br/>parameters (amp, freq, phase)"]
        Sine_Gen["gen_sine_vibrato(amp, freq, phase)"]
        Sine_F0["f0_with_vibrato = f0 + vibrato_signal"]
        
        Sine_Params --> Sine_Gen
        Sine_Gen --> Sine_F0
    end
    
    subgraph "Diff Mode"
        Diff_Params["Predicted vibrato<br/>as F0 differences"]
        Diff_Add["f0_with_vibrato = f0 + vibrato_diff"]
        
        Diff_Params --> Diff_Add
    end
```

**Sine Mode:**
- Predicts explicit vibrato parameters
- Generates sinusoidal vibrato signal
- Formula: `vibrato(t) = amp * sin(2π * freq * t + phase)`

**Diff Mode:**
- Directly predicts vibrato as frame-wise F0 deviations
- More flexible but requires more training data

Sources: [nnsvs/pitch.py:148-194]()

### Vibrato Scaling

At synthesis time, vibrato intensity can be adjusted via `vibrato_scale`:

```python
# In postprocess_acoustic
if vibrato_scale != 1.0 and vib_flags is not None:
    # Scale vibrato amplitude
    vibrato_params[:, 0] *= vibrato_scale
```

This allows runtime control of vibrato expressiveness without retraining.

Sources: [nnsvs/gen.py:739-810]()

### Integration with Acoustic Features

When using vibrato modeling, acoustic features are typically organized as:

```
[MGC, LF0, VUV, BAP, VIB_AMP, VIB_FREQ, VIB_PHASE, VIB_FLAGS]
```

The vibrato parameters are split from the main acoustic stream and used during F0 generation.

Sources: [nnsvs/gen.py:725-863]()

---


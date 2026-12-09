<!-- source: DeepWiki mcp.deepwiki.com · repo yxlllc/DDSP-SVC · page 2 Model Architectures · fetched 2026-12-09 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cn_README.md](cn_README.md)
- [configs/combsub.yaml](configs/combsub.yaml)
- [ddsp/vocoder.py](ddsp/vocoder.py)

</details>



This page provides a technical overview of the different model architectures used in DDSP-SVC for voice conversion. It covers the core synthesis models, including DDSP-based models, diffusion models, and rectified flow models. For information about the feature extraction process, see [Feature Extraction and Enhancement](#5), and for training details, see [Training Pipeline](#3).

## Overview of Model Architecture Evolution

DDSP-SVC has evolved through several versions, with each iteration adding new model architectures and refining existing ones. The system has progressed from pure DDSP models to hybrid architectures that combine DDSP with diffusion or rectified flow models.

```mermaid
flowchart LR
    A["DDSP Models (Original)"] --> B["DDSP + Shallow Diffusion (v3.0)"]
    B --> C["Integrated DDSP-Diffusion (v4.0)"]
    C --> D["Improved DDSP-Diffusion (v5.0)"]
    D --> E["Rectified Flow Models (v6.0)"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:101-158](), [cn_README.md:80-138]()

## DDSP Models

DDSP (Differentiable Digital Signal Processing) models form the foundation of DDSP-SVC. These models synthesize audio by applying signal processing techniques in a differentiable manner, allowing for end-to-end training. DDSP-SVC implements several variants of DDSP models with different performance characteristics.

### Architecture Components

All DDSP models in the system share a common architecture pattern:

```mermaid
flowchart TD
    Input["Inputs:
    - units_frames
    - f0_frames
    - volume_frames
    - speaker_id"] --> Unit2Ctrl["Unit2Control"]
    
    Unit2Ctrl --> SynthParams["Synthesis Parameters"]
    
    f0["f0 processing"] --> Exciter["Exciter Signal Generation"]
    
    SynthParams --> Filter["Filtering"]
    Exciter --> Filter
    
    Filter --> Output["Synthesized Audio"]
    
    subgraph "Parameters by Model Type"
        direction LR
        Sins["Sins:
        - amplitudes
        - group_delay
        - noise_magnitude"]
        
        CombSub["CombSub:
        - group_delay
        - harmonic_magnitude
        - noise_magnitude"]
        
        CombSubFast["CombSubFast:
        - harmonic_magnitude
        - harmonic_phase
        - noise_magnitude"]
        
        CombSubSuperFast["CombSubSuperFast:
        - harmonic_magnitude
        - harmonic_phase
        - noise_magnitude
        - noise_phase"]
    end
```

Sources: [ddsp/vocoder.py:532-862]()

### Sins Model (Sinusoids Additive Synthesiser)

The Sins model generates audio by additive synthesis of sinusoidal components. It represents the input as a sum of sinusoids with different frequencies and amplitudes.

Key components:
- Generates harmonics using sinusoidal oscillators
- Applies a group delay filter for phase manipulation
- Adds filtered noise for aperiodic components

```python
# Simplified implementation structure
class Sins(torch.nn.Module):
    def __init__(self, sampling_rate, block_size, n_harmonics, n_mag_allpass, n_mag_noise, n_unit, n_spk):
        # Initialize parameters
        # Set up Unit2Control

    def forward(self, units_frames, f0_frames, volume_frames, spk_id, ...):
        # Generate phase from f0
        # Predict control parameters from units
        # Generate sinusoidal components
        # Apply group delay filter
        # Add filtered noise
        # Return synthesized audio
```

Sources: [ddsp/vocoder.py:532-611]()

### CombSub Model (Combtooth Subtractive Synthesiser)

The CombSub model uses subtractive synthesis with a combtooth exciter signal. It generates a harmonically rich combtooth waveform and then applies filtering to shape the spectrum.

Key components:
- Generates a combtooth signal as the exciter
- Applies filtering based on predicted parameters
- Uses frequency-domain filtering for harmonic and noise components

```python
# Simplified implementation structure
class CombSub(torch.nn.Module):
    def __init__(self, sampling_rate, block_size, n_mag_allpass, n_mag_harmonic, n_mag_noise, n_unit, n_spk):
        # Initialize parameters
        # Set up Unit2Control

    def forward(self, units_frames, f0_frames, volume_frames, spk_id, ...):
        # Generate phase from f0
        # Predict control parameters from units
        # Generate combtooth exciter signal
        # Apply group delay and harmonic filters
        # Add filtered noise
        # Return synthesized audio
```

Sources: [ddsp/vocoder.py:788-862]()

### CombSubFast Model

The CombSubFast model is an optimized version of the CombSub model, designed for faster inference.

Key improvements:
- Uses FFT-based filtering for faster computation
- Eliminates the group delay prediction for simplified processing
- Uses overlap-add technique for frame-by-frame synthesis

```python
# Simplified implementation structure
class CombSubFast(torch.nn.Module):
    def __init__(self, sampling_rate, block_size, n_unit, n_spk, use_pitch_aug, pcmer_norm):
        # Initialize parameters
        # Set up Unit2Control with simplified parameter split

    def forward(self, units_frames, f0_frames, volume_frames, spk_id, ...):
        # Generate phase from f0
        # Predict control parameters
        # Process with FFT-based filtering
        # Overlap-add for synthesis
        # Return synthesized audio
```

Sources: [ddsp/vocoder.py:712-786]()

### CombSubSuperFast Model

The CombSubSuperFast model is the most optimized version, using STFT-based processing for even faster computation.

Key improvements:
- Uses STFT instead of custom frequency filtering
- Includes phase prediction for both harmonic and noise components
- Optimized source generation for better performance

```python
# Simplified implementation structure
class CombSubSuperFast(torch.nn.Module):
    def __init__(self, sampling_rate, block_size, win_length, n_unit, n_spk, use_pitch_aug, pcmer_norm):
        # Initialize with STFT parameters
        # Set up Unit2Control with comprehensive parameter split

    def fast_source_gen(self, f0_frames):
        # Optimized combtooth generation

    def forward(self, units_frames, f0_frames, volume_frames, spk_id, ...):
        # Generate combtooth using fast method
        # Predict control parameters
        # Apply STFT-based filtering
        # Return synthesized audio
```

Sources: [ddsp/vocoder.py:613-711](), [configs/combsub.yaml:1-45]()

## Diffusion Models

Starting from version 3.0, DDSP-SVC incorporated diffusion models to enhance the quality of synthesized audio. These models operate on the output of the DDSP models or directly on the audio features.

### Shallow Diffusion (Version 3.0)

In version 3.0, a shallow diffusion model was introduced that works alongside DDSP models:

```mermaid
flowchart TD
    Input["Input Audio"] --> Features["Feature Extraction"]
    Features --> F0["F0 Extraction"]
    Features --> Volume["Volume Extraction"]
    Features --> Units["Units Encoding"]
    
    F0 --> DDSP["DDSP Model"]
    Volume --> DDSP
    Units --> DDSP
    
    DDSP --> DDSPOutput["DDSP Output"]
    
    DDSPOutput --> ShallowDiff["Shallow Diffusion Model"]
    F0 --> ShallowDiff
    Units --> ShallowDiff
    
    ShallowDiff --> EnhancedOutput["Enhanced Output Audio"]
    
    DDSPOutput -- "Direct Output (Optional)" --> FinalOutput["Final Output Audio"]
    EnhancedOutput --> FinalOutput
```

Key characteristics:
- Uses the DDSP output as a starting point for diffusion
- Performs a limited number of diffusion steps (shallow diffusion)
- Can be adjusted with parameters like `kstep` and `speedup`

Sources: [README.md:101-137](), [cn_README.md:80-119]()

### Integrated DDSP-Diffusion (Versions 4.0 and 5.0)

In versions 4.0 and 5.0, the DDSP and diffusion models are integrated into a single model:

```mermaid
flowchart TD
    Input["Input Audio"] --> Features["Feature Extraction"]
    Features --> F0["F0 Extraction"]
    Features --> Volume["Volume Extraction"]
    Features --> Units["Units Encoding"]
    
    F0 --> IntegratedModel["Integrated DDSP-Diffusion Model"]
    Volume --> IntegratedModel
    Units --> IntegratedModel
    Speaker["Speaker ID"] --> IntegratedModel
    
    IntegratedModel --> InternalDDSP["Internal DDSP Processing"]
    InternalDDSP --> DiffusionEnhancement["Diffusion Enhancement"]
    
    DiffusionEnhancement --> Output["Enhanced Output Audio"]
```

Key improvements:
- Joint training of DDSP and diffusion components
- Built-in DDSP model, eliminating the need for separate models
- Improved inference speed and quality
- Configurable sampling parameters like `method` and `kstep`

Sources: [README.md:27-99](), [cn_README.md:5-78]()

## Rectified Flow Models (Version 6.0)

The most recent addition to DDSP-SVC is the rectified flow model in version 6.0. This represents a new approach to generative modeling:

```mermaid
flowchart TD
    Input["Input Audio"] --> Features["Feature Extraction"]
    Features --> F0["F0 Extraction"]
    Features --> Volume["Volume Extraction"]
    Features --> Units["Units Encoding"]
    
    F0 --> ReflowModel["Rectified Flow Model"]
    Volume --> ReflowModel
    Units --> ReflowModel
    Speaker["Speaker ID"] --> ReflowModel
    
    ReflowModel --> ODESolver["ODE Solver (euler/rk4)"]
    ODESolver --> Output["Output Audio"]
```

Key characteristics:
- Uses ordinary differential equation (ODE) solvers for generation
- Configurable sampling with parameters like `infer_step`, `method`, and `t_start`
- Potentially higher quality than diffusion-based approaches

Sources: [README.md:5-24]()

## Model Selection and Configuration

The model type is configured in the YAML configuration files. For example, in `configs/combsub.yaml`, the model type is specified as:

```yaml
model:
  type: 'CombSubSuperFast'
  win_length: 2048
  n_spk: 1 # max number of different speakers
```

Different model types have different parameter requirements:
- `Sins`: Requires `n_harmonics`, `n_mag_allpass`, `n_mag_noise`
- `CombSub`: Requires `n_mag_allpass`, `n_mag_harmonic`, `n_mag_noise`
- `CombSubFast`: Has simplified parameters
- `CombSubSuperFast`: Requires `win_length` for STFT

Sources: [configs/combsub.yaml:18-21](), [ddsp/vocoder.py:474-529]()

## Technical Implementation Details

### Model Loading Mechanism

Models are loaded using the `load_model` function in `ddsp/vocoder.py`, which:
1. Reads the configuration from a YAML file
2. Creates the appropriate model instance based on the model type
3. Loads the model weights from a checkpoint
4. Returns the model and configuration

```python
def load_model(model_path, device='cpu'):
    # Read config file
    # Create model instance based on model type
    # Load model weights
    # Return model and configuration
```

Sources: [ddsp/vocoder.py:474-529]()

### Unit2Control Component

A key component in all DDSP models is the `Unit2Control` class, which:
1. Takes encoded units as input
2. Predicts control parameters for the synthesis
3. Supports speaker conditioning for multi-speaker models
4. Enables speaker mixing for voice timbre interpolation

The control parameters differ by model type, but typically include amplitude, phase, and noise parameters.

Sources: [ddsp/vocoder.py:16](), [ddsp/vocoder.py:549-569](), [ddsp/vocoder.py:631-637](), [ddsp/vocoder.py:728-734](), [ddsp/vocoder.py:804-809]()

## Comparative Analysis

Here's a comparative overview of the different model architectures:

| Model Type | Synthesis Method | Speed | Quality | Use Case |
|------------|------------------|-------|---------|----------|
| Sins | Additive synthesis | Slower | Good for tonal sounds | When harmonic precision is critical |
| CombSub | Subtractive synthesis | Moderate | Good general purpose | Balance of quality and speed |
| CombSubFast | FFT-based subtractive | Fast | Good for real-time | When speed is important |
| CombSubSuperFast | STFT-based subtractive | Very fast | Good for real-time | Default recommended model |
| DDSP+Diffusion | Hybrid | Slower | High | When quality is critical |
| Rectified Flow | ODE-based | Variable | Potentially highest | Experimental, quality-focused |

The CombSubSuperFast model is the recommended default for most uses due to its excellent balance of speed and quality. For highest quality (at the cost of speed), the diffusion or rectified flow models are recommended.

Sources: [README.md:5-158](), [cn_README.md:5-138](), [configs/combsub.yaml:1-45]()

---


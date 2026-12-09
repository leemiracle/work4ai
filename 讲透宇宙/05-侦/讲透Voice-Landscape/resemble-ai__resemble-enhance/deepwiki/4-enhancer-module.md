<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/resemble-enhance · page 4 Enhancer Module · fetched 2026-12-09 -->

# Enhancer Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resemble_enhance/enhancer/download.py](resemble_enhance/enhancer/download.py)
- [resemble_enhance/enhancer/enhancer.py](resemble_enhance/enhancer/enhancer.py)
- [resemble_enhance/enhancer/inference.py](resemble_enhance/enhancer/inference.py)

</details>



The Enhancer Module is the core component of the Resemble Enhance system responsible for improving the quality of audio signals beyond basic noise reduction. It leverages advanced generative models to transform low-quality audio into high-fidelity speech. This page provides a technical explanation of the enhancer's architecture, components, and usage.

For information about the overall system architecture and how the enhancer fits within the pipeline, see [System Architecture](#3). For details about the denoiser component that often precedes enhancement, see [Denoiser and Enhancer Pipeline](#3.1).

## Core Components and Architecture

The Enhancer Module consists of several integrated components that work together to transform degraded audio into enhanced output.

```mermaid
classDiagram
    class Enhancer {
        +HParams hp
        +LCFM lcfm
        +MelSpectrogram mel_fn
        +UnivNet vocoder
        +Denoiser denoiser
        +Normalizer normalizer
        +forward(x, y, z)
        +to_mel(x)
        +configurate_(nfe, solver, lambd, tau)
        +_may_denoise(x, y)
    }
    
    class LCFM {
        +IRMAE irmae
        +CFM cfm
        +forward(x_mel, y_mel, ψ0)
        +eval_tau_(tau)
    }
    
    class CFM {
        -Solver solver
        -SinusodialTimeEmbedding emb
        -cond_dim
        -output_dim
        +sample(x, ψ0)
        +compute_losses(x, y, ψ0)
    }
    
    class UnivNet {
        +forward()
    }
    
    class MelSpectrogram {
        +forward()
    }
    
    class Normalizer {
        +forward()
        +eval()
    }
    
    Enhancer *-- LCFM : "uses"
    Enhancer *-- UnivNet : "uses for vocoding"
    Enhancer *-- MelSpectrogram : "uses for feature extraction"
    Enhancer *-- Normalizer : "uses for normalization"
    LCFM *-- CFM : "contains"
    LCFM *-- IRMAE : "contains"
```

Sources: [resemble_enhance/enhancer/enhancer.py:34-198]()

### Key Components

1. **Latent Conditional Flow Matching (LCFM)**: The core algorithm that performs the enhancement by modeling the probability flow between noisy and clean representations in a latent space.

2. **UnivNet Vocoder**: Converts processed mel-spectrograms back into waveforms, providing the final enhanced audio output.

3. **MelSpectrogram Converter**: Transforms audio waveforms into mel-spectrograms for processing by the LCFM.

4. **Normalizer**: Provides normalization of mel-spectrograms to ensure consistent processing.

5. **Denoiser** (optional): Can be used as a preprocessing step to reduce noise before enhancement.

Sources: [resemble_enhance/enhancer/enhancer.py:41-64]()

## Data Flow During Enhancement

The following diagram illustrates how audio data flows through the Enhancer Module during inference:

```mermaid
flowchart TD
    InputAudio["Input Audio\n(x: Tensor)"] --> |"_normalize_wav()"| NormalizedAudio["Normalized Audio\n(b t)"]
    
    NormalizedAudio --> |"to_mel()"| OriginalMel["Original Mel-Spectrogram\n(x_mel_original)"]
    OriginalMel --> |"normalizer()"| NormalizedOriginalMel["Normalized Mel-Spectrogram"]
    
    subgraph "Optional Denoising"
        NormalizedAudio --> |"If lambd > 0"| DenoiseFn["_may_denoise()"]
        DenoiseFn --> DenoisedAudio["Denoised Audio"]
        DenoisedAudio --> |"to_mel()"| DenoisedMel["Denoised Mel-Spectrogram"]
        DenoisedMel --> |"normalizer()"| NormalizedDenoisedMel["Normalized Denoised Mel"]
    end
    
    NormalizedOriginalMel --> |"If lambd = 0"| MelInput["Mel Input to LCFM"]
    NormalizedDenoisedMel --> |"If lambd > 0\n(weighted blend)"| MelInput
    
    subgraph "LCFM Processing"
        MelInput --> LCFM["lcfm.forward()\nLatent Conditional Flow Matching"]
        LCFM --> EnhancedMel["Enhanced Mel-Spectrogram\n(lcfm_decoded)"]
    end
    
    EnhancedMel --> Vocoder["vocoder.forward()\nUnivNet Vocoder"]
    Vocoder --> OutputAudio["Enhanced Audio Output\n(o: Tensor)"]
```

Sources: [resemble_enhance/enhancer/enhancer.py:145-198](), [resemble_enhance/enhancer/inference.py:33-41]()

## Initialization and Configuration

The Enhancer is initialized with a set of hyperparameters that control its behavior. These hyperparameters include the dimensions of the mel-spectrogram, latent space dimensions, and solver settings for the LCFM.

```mermaid
flowchart TD
    LoadEnhancer["load_enhancer()"] --> |"1. Download models if needed"| Download["download()"]
    Download --> |"Returns run_dir"| LoadHP["HParams.load(run_dir)"]
    LoadHP --> |"hp"| CreateEnhancer["Enhancer(hp)"]
    CreateEnhancer --> |"2. Initialize components"| InitComponents["Initialize LCFM, UnivNet, etc."]
    CreateEnhancer --> |"3. Load pre-trained weights"| LoadWeights["Load state_dict"]
    LoadWeights --> |"4. Move to device"| ToDevice["enhancer.to(device)"]
    ToDevice --> |"Returns configured enhancer"| ConfigurateEnhancer["enhancer.configurate_()"]
    ConfigurateEnhancer --> |"Set nfe, solver, lambd, tau"| ReadyEnhancer["Ready for inference"]
```

Sources: [resemble_enhance/enhancer/inference.py:14-24](), [resemble_enhance/enhancer/enhancer.py:35-77](), [resemble_enhance/enhancer/enhancer.py:133-144]()

## Configuration Parameters

The Enhancer's behavior can be fine-tuned using several parameters:

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `nfe` | int | (0, 128] | Number of Function Evaluations - controls the number of steps in the solver, affecting quality/speed tradeoff |
| `solver` | string | "midpoint", "rk4", "euler" | Numerical solver method for the flow equations |
| `lambd` | float | [0, 1] | Denoiser strength - controls how much denoising is applied before enhancement |
| `tau` | float | [0, 1] | Prior temperature - controls the sampling temperature for the LCFM |

These parameters are set using the `configurate_` method and are validated during the enhancement process:

```python
def configurate_(self, nfe, solver, lambd, tau):
    """
    Args:
        nfe: number of function evaluations
        solver: solver method
        lambd: denoiser strength [0, 1]
        tau: prior temperature [0, 1]
    """
    self.lcfm.cfm.solver.configurate_(nfe, solver)
    self.lcfm.eval_tau_(tau)
    self._eval_lambd = lambd
```

Sources: [resemble_enhance/enhancer/enhancer.py:133-144](), [resemble_enhance/enhancer/inference.py:34-38]()

## Forward Pass - Enhancement Process

The enhancement process involves several steps:

1. **Normalization**: The input audio is normalized to have a peak amplitude of 1.0.
2. **Mel-Spectrogram Conversion**: The normalized audio is converted to a mel-spectrogram.
3. **Optional Denoising**: If `lambd > 0`, denoising is applied, and the result is blended with the original.
4. **LCFM Processing**: The (potentially denoised) mel-spectrogram is processed by the LCFM.
5. **Vocoding**: The processed mel-spectrogram is converted back to an audio waveform.

This process is implemented in the `forward` method of the `Enhancer` class:

```python
def forward(self, x: Tensor, y: Tensor | None = None, z: Tensor | None = None):
    """
    Args:
        x: (b t), mix wavs (fg + bg)
        y: (b t), fg clean wavs
        z: (b t), fg distorted wavs
    Returns:
        o: (b t), reconstructed wavs
    """
    # [Implementation details...]
```

Sources: [resemble_enhance/enhancer/enhancer.py:145-198]()

## Model Loading and Inference

The Enhancer uses pre-trained models stored on HuggingFace. These are automatically downloaded when needed through the `download` function:

```mermaid
flowchart TD
    EnhanceFunction["enhance()"] --> |"Validate parameters"| ValidateParams["Validate nfe, solver, lambd, tau"]
    ValidateParams --> |"Load model"| LoadEnhancer["load_enhancer(run_dir, device)"]
    LoadEnhancer --> |"If model not cached"| DownloadModel["download()"]
    DownloadModel --> |"Download from HuggingFace"| HuggingFace["huggingface.co/ResembleAI/resemble-enhance"]
    LoadEnhancer --> |"Configure enhancer"| ConfigurateEnhancer["enhancer.configurate_()"]
    ConfigurateEnhancer --> |"Run inference"| InferenceFunction["inference()"]
    InferenceFunction --> |"Return enhanced audio"| EnhancedAudio["Enhanced Audio"]
```

Sources: [resemble_enhance/enhancer/inference.py:14-41](), [resemble_enhance/enhancer/download.py:10-30]()

The `download` function retrieves necessary model files:

```python
def download(run_dir: str | Path | None = None):
    relpaths = ["hparams.yaml", "ds/G/latest", "ds/G/default/mp_rank_00_model_states.pt"]
    for relpath in relpaths:
        path = get_target_path(relpath, run_dir=run_dir)
        if path.exists():
            continue
        url = get_source_url(relpath)
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.hub.download_url_to_file(url, str(path))
    return get_target_path("", run_dir=run_dir)
```

Sources: [resemble_enhance/enhancer/download.py:21-30]()

## Usage Examples

The Enhancer Module is typically used through the `enhance` function, which provides a simple interface for audio enhancement:

```python
@torch.inference_mode()
def enhance(dwav, sr, device, nfe=32, solver="midpoint", lambd=0.5, tau=0.5, run_dir=None):
    assert 0 < nfe <= 128, f"nfe must be in (0, 128], got {nfe}"
    assert solver in ("midpoint", "rk4", "euler"), f"solver must be in ('midpoint', 'rk4', 'euler'), got {solver}"
    assert 0 <= lambd <= 1, f"lambd must be in [0, 1], got {lambd}"
    assert 0 <= tau <= 1, f"tau must be in [0, 1], got {tau}"
    enhancer = load_enhancer(run_dir, device)
    enhancer.configurate_(nfe=nfe, solver=solver, lambd=lambd, tau=tau)
    return inference(model=enhancer, dwav=dwav, sr=sr, device=device)
```

Sources: [resemble_enhance/enhancer/inference.py:33-41]()

For more information about using the Enhancer through the command-line interface, see [Command Line Interface](#5).

## Summary

The Enhancer Module is a sophisticated audio enhancement system that uses Latent Conditional Flow Matching to transform degraded audio into high-quality output. It processes audio through a series of steps including normalization, mel-spectrogram conversion, LCFM processing, and vocoding. The system is highly configurable, allowing fine-tuning of the enhancement process through several parameters. Pre-trained models are automatically downloaded from HuggingFace, making the system easy to use without requiring manual model management.

The Enhancer represents a significant advance in audio enhancement technology, capable of producing high-quality speech from degraded inputs. For more details on how this system is trained, see [Training](#6).

---


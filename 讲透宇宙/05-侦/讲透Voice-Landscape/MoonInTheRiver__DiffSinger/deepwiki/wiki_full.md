# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to the DiffSinger repository, which implements two advanced voice synthesis systems:

1. **DiffSinger**: A Singing Voice Synthesis (SVS) system that generates realistic singing voices from lyrics and musical information
2. **DiffSpeech**: A Text-to-Speech (TTS) system that converts text into natural-sounding speech

Both systems are built on diffusion models and the innovative shallow diffusion mechanism. This overview explains the core concepts, system architecture, and available pipelines. For detailed information about implementation specifics, see [Core Models](#2), [SVS Pipelines](#3), [TTS Pipelines](#4), and [Inference and Interfaces](#5).

## Core Technology: Diffusion Models and Shallow Diffusion

### Diffusion Models Architecture

DiffSinger and DiffSpeech utilize diffusion probabilistic models as their core technology. These models work through a two-phase process:

```mermaid
graph TD
    subgraph "Diffusion Model Training"
        TargetMel["Target Mel-spectrogram"] --> AddNoise["Add Noise (t steps)"]
        AddNoise --> DenoiseNet["Denoising Network"]
        DenoiseNet --> PredictedNoise["Predicted Noise"]
        PredictedNoise --> LossFunction["Loss Function"]
    end
    
    subgraph "Diffusion Model Inference"
        RandomNoise["Random Noise"] --> RevDiffusion["Reverse Diffusion Process"]
        ConditioningFeatures["Conditioning Features"] --> RevDiffusion
        RevDiffusion --> GeneratedMel["Generated Mel-spectrogram"]
    end
    
    subgraph "Acceleration Methods"
        ShallowDiff["Shallow Diffusion"] --> RevDiffusion
        PNDM["PNDM"] --> RevDiffusion
        PLMS["PLMS"] --> RevDiffusion
    end
```

1. **Forward Process (Training)**: Gradually adds noise to a clean mel-spectrogram through multiple steps
2. **Reverse Process (Inference)**: Iteratively removes noise to generate a high-quality mel-spectrogram

The model is trained to predict the noise added during the forward process, which enables it to denoise during inference.

Sources: [models/diffusion/gaussian_diffusion.py]()

### Shallow Diffusion Mechanism

Shallow diffusion is a key innovation that significantly accelerates inference:

1. Uses a faster model (FastSpeech2) to generate an initial mel-spectrogram prediction
2. Adds partial noise to this prediction (rather than starting from pure noise)
3. Applies the diffusion model to refine only the noisy part

This approach drastically reduces inference time while maintaining high quality output.

Sources: [models/diffusion/base_diffusion.py]()

### Acceleration Techniques

The repository implements additional acceleration methods:
- **PNDM (Pseudo Numerical Methods)**: Uses higher-order solvers for more efficient sampling
- **PLMS (Pseudo Linear Multi-Step)**: Applies multi-step approaches to reduce required denoising steps

## Repository Structure and Code Organization

The repository is organized into modules that implement different components of the system:

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["DiffSinger Repository"] --> Models["models/"]
        Root --> Tasks["tasks/"]
        Root --> Inference["inference/"]
        Root --> Utils["utils/"]
        Root --> Modules["modules/"]
        
        Models --> DiffusionModels["diffusion/"]
        Models --> FastSpeech2Models["fastspeech2/"]
        Models --> VocoderModels["vocoder/"]
        
        DiffusionModels --> GaussianDiffFile["gaussian_diffusion.py<br>GaussianDiffusion class"]
        DiffusionModels --> BaseDiffusionFile["base_diffusion.py"]
        
        FastSpeech2Models --> FS2File["fs2.py<br>FastSpeech2 class"]
        FastSpeech2Models --> FFTSingerFile["fft_singer.py"]
        
        VocoderModels --> HiFiGANFile["hifigan.py"]
        VocoderModels --> NSFHiFiGANFile["nsf_hifigan.py"]
        
        Tasks --> TTSTasks["tts/"]
        Tasks --> SVSTasks["svs/"]
        
        TTSTasks --> DiffSpeechFile["diffspeech.py<br>DiffSpeech class"]
        TTSTasks --> PNDMSpeechFile["pndm_speech.py"]
        
        SVSTasks --> DiffSingerFile["diffsinger.py<br>DiffSinger class"]
        SVSTasks --> DiffSingerE2EFile["diffsinger_e2e.py<br>DiffSingerE2E class"]
        SVSTasks --> DiffSingerPNDMFile["diffsinger_pndm.py"]
        
        Inference --> SVSInferFile["svs.py<br>BaseSVSInfer class"]
        Inference --> TTSInferFile["tts.py"]
    end
```

Sources: [README.md:9-9]()

## Processing Pipelines

DiffSinger implements several processing pipelines for different use cases:

```mermaid
graph TD
    subgraph "Input Processing"
        Text["Text/Lyrics"] --> Phonemes["Phoneme Encoder"]
        MIDI["MIDI Input"] --> MIDIProcessor["MIDI Processor"]
        F0["Ground Truth F0"] --> F0Processor["F0 Processor"]
    end
    
    subgraph "Initial Feature Generation"
        Phonemes --> FastSpeech2["FastSpeech2 / FFT-Singer"]
        MIDIProcessor --> FastSpeech2
        F0Processor --> FastSpeech2
        FastSpeech2 --> InitialMel["Initial Mel-Spectrogram"]
    end
    
    subgraph "Diffusion Models"
        InitialMel --> DiffusionModel["DiffusionModel"]
        DiffusionModel --> RefinedMel["Refined Mel-Spectrogram"]
    end
    
    subgraph "Waveform Generation"
        RefinedMel --> HiFiGAN["HiFiGAN Vocoder"]
        RefinedMel --> NSFHiFiGAN["NSF-HiFiGAN Vocoder"]
        HiFiGAN --> Speech["Speech Waveform"]
        NSFHiFiGAN --> Singing["Singing Waveform"]
    end
```

Sources: [tasks/tts](), [tasks/svs]()

## Supported Pipeline Configurations

The repository supports multiple pipeline configurations summarized in the following table:

| Pipeline | Input | F0 Handling | Acceleration | Vocoder | Dataset |
|----------|-------|-------------|--------------|---------|---------|
| DiffSpeech | Text | Explicit | Shallow Diffusion | HiFiGAN | LJSpeech |
| DiffSpeech+PNDM | Text | Implicit | PLMS | HiFiGAN | LJSpeech |
| DiffSinger (PopCS) | Lyrics + F0 | Ground Truth | Shallow Diffusion | NSF-HiFiGAN | PopCS |
| DiffSinger Cascade | Lyrics + MIDI | Explicit | Shallow Diffusion | NSF-HiFiGAN | OpenCpop |
| FFT-Singer | Lyrics + MIDI | Explicit | None | NSF-HiFiGAN | OpenCpop |
| DiffSinger E2E | Lyrics + MIDI | Implicit | None | NSF-HiFiGAN | OpenCpop |
| DiffSinger+PNDM | Lyrics + MIDI | Implicit | PLMS | NSF-HiFiGAN | OpenCpop |

Sources: [README.md:54-62]()

### TTS Pipelines

The TTS pipelines convert text input into speech:

1. **DiffSpeech**: Text→F0→Mel→Audio with Shallow Diffusion
   - Explicitly predicts F0 (pitch) from text
   - Uses HiFiGAN vocoder for waveform generation
   - Dataset: LJSpeech

2. **DiffSpeech+PNDM**: Text→Mel→Audio with PLMS acceleration
   - Implicitly handles F0 
   - Uses HiFiGAN vocoder
   - Accelerated with PLMS

Sources: [docs/README-TTS.md](), [docs/README-TTS-pndm.md]()

### SVS Pipelines

The SVS pipelines convert lyrics and musical information into singing:

1. **DiffSinger (PopCS)**: Lyrics+F0→Mel→Audio with Shallow Diffusion
   - Uses ground truth F0 values
   - Uses NSF-HiFiGAN vocoder (specialized for singing)
   - Dataset: PopCS

2. **DiffSinger Cascade (OpenCpop)**: Lyrics+MIDI→F0→Mel→Audio with Shallow Diffusion
   - Explicitly predicts F0 from MIDI input
   - Uses NSF-HiFiGAN vocoder
   - Dataset: OpenCpop

3. **FFT-Singer (OpenCpop)**: Lyrics+MIDI→F0→Mel→Audio without acceleration
   - Similar to DiffSinger Cascade but without diffusion acceleration
   - Dataset: OpenCpop

4. **DiffSinger E2E (OpenCpop)**: Lyrics+MIDI→Mel→Audio without acceleration
   - End-to-end approach with implicit F0 handling
   - Dataset: OpenCpop

5. **DiffSinger+PNDM (OpenCpop)**: Lyrics+MIDI→Mel→Audio with PLMS acceleration
   - Similar to DiffSinger E2E but accelerated with PLMS
   - Dataset: OpenCpop

Sources: [docs/README-SVS-popcs.md](), [docs/README-SVS-opencpop-cascade.md](), [docs/README-SVS-opencpop-e2e.md](), [docs/README-SVS-opencpop-pndm.md]()

## Model Implementation Details

The core model components are implemented with the following class relationships:

```mermaid
graph TD
    subgraph "Model Implementation"
        DiffModel["DiffusionModel classes"] --> GaussianDiff["GaussianDiffusion class"]
        DiffModel --> FastSpeech["FastSpeech2 class"]
        DiffModel --> Vocoder["Vocoder classes"]
        
        GaussianDiff --> ForwardDiff["forward_diffusion method"]
        GaussianDiff --> ReverseDiff["reverse_diffusion method"]
        GaussianDiff --> ShallowDiff["shallow_diffusion method"]
        
        FastSpeech --> PhonemeEmbed["phoneme_embedding method"]
        FastSpeech --> PitchPred["pitch_prediction method"]
        FastSpeech --> DurationPred["duration_prediction method"]
        
        Vocoder --> HFGAN["HiFiGAN class"]
        Vocoder --> NSFHFGAN["NSF_HiFiGAN class"]
    end
    
    subgraph "Pipeline Implementation"
        DiffSpeechModel["DiffSpeech class"] --> TTSForward["forward method"]
        DiffSpeechModel --> TTSInference["inference method"]
        
        DiffSingerModel["DiffSinger class"] --> SVSForward["forward method"]
        DiffSingerModel --> SVSInference["inference method"]
        
        DiffSingerE2E["DiffSingerE2E class"] --> E2EForward["forward method"]
        DiffSingerE2E --> E2EInference["inference method"]
    end
    
    subgraph "Inference API"
        BaseSVSInfer["BaseSVSInfer class"] --> GetPhoneme["get_phoneme method"]
        BaseSVSInfer --> GetF0["get_f0 method"]
        BaseSVSInfer --> GetDur["get_duration method"]
        
        DiffSpeechInfer["DiffSpeechInfer class"] --> TextToMel["text_to_mel method"] 
        DiffSpeechInfer --> MelToWav["mel_to_wav method"]
        
        DiffSingerInfer["DiffSingerInfer class"] --> LyricToMel["lyric_to_mel method"]
        DiffSingerInfer --> MelToSinging["mel_to_singing method"]
    end
```

Sources: [models/diffusion/gaussian_diffusion.py](), [models/fastspeech2/fs2.py](), [inference/svs.py](), [inference/tts.py]()

## Supported Datasets

The repository works with several datasets:

1. **LJSpeech**: A single-speaker English dataset used for TTS
2. **PopCS**: A singing voice dataset with ground-truth F0 values
3. **OpenCpop**: A Mandarin singing voice dataset used with MIDI input

## Interactive Demos

Interactive demos are available on Hugging Face:
- TTS Demo: https://huggingface.co/spaces/NATSpeech/DiffSpeech
- SVS Demo: https://huggingface.co/spaces/Silentlin/DiffSinger

Sources: [README.md:5-6]()

---

# Page: Core Models

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [usr/diff/shallow_diffusion_tts.py](usr/diff/shallow_diffusion_tts.py)

</details>



This page documents the fundamental model architecture that powers both DiffSinger (singing voice synthesis) and DiffSpeech (text-to-speech) systems in the repository. It focuses on the core diffusion model implementation, the FastSpeech2 conditioning network, and how these components work together to enable high-quality speech and singing synthesis. For specific implementation details of the singing voice synthesis pipelines, see [Singing Voice Synthesis (SVS) Pipelines](#3), and for text-to-speech, see [Text-to-Speech (TTS) Pipelines](#4).

## Core Model Architecture

The DiffSinger/DiffSpeech system is built on a combination of two key technologies:

1. **Gaussian Diffusion Model**: Implements the diffusion-based generation process
2. **FastSpeech2**: Acts as a conditioning network that provides feature representations

These components work together to create a flexible architecture that can be adapted for both singing and speech synthesis.

```mermaid
graph TD
    subgraph "Core Model Components"
        GaussianDiffusion["GaussianDiffusion<br>Class"] --> DenoiseFn["Denoising<br>Network"]
        GaussianDiffusion --> FS2["FastSpeech2"]
        GaussianDiffusion --> FS2MIDI["FastSpeech2MIDI"]
    end
    
    subgraph "Diffusion Process"
        ForwardDiff["Forward Diffusion<br>(q_sample)"]
        ReverseDiff["Reverse Diffusion<br>(p_sample)"]
        PLMSReverse["PLMS Acceleration<br>(p_sample_plms)"]
    end
    
    subgraph "I/O"
        Input["Input<br>(Text/Phonemes/MIDI)"]
        Output["Output<br>(Mel-spectrogram)"]
    end
    
    Input --> GaussianDiffusion
    GaussianDiffusion --> ForwardDiff
    GaussianDiffusion --> ReverseDiff
    GaussianDiffusion --> PLMSReverse
    ReverseDiff --> Output
    PLMSReverse --> Output
```

Sources: [usr/diff/shallow_diffusion_tts.py:71-284]()

## Gaussian Diffusion Model

The `GaussianDiffusion` class is the central implementation of the diffusion model in DiffSinger. It handles the complete diffusion process, including forward noise addition and the reverse denoising process.

```mermaid
classDiagram
    class GaussianDiffusion {
        +denoise_fn
        +fs2: FastSpeech2
        +num_timesteps: int
        +K_step: int
        +q_sample()
        +p_sample()
        +p_sample_plms()
        +p_losses()
        +forward()
        +norm_spec()
        +denorm_spec()
    }
    
    GaussianDiffusion -- FastSpeech2
    GaussianDiffusion -- DenoisingNetwork
    
    class OfflineGaussianDiffusion {
        +forward()
    }
    
    GaussianDiffusion <|-- OfflineGaussianDiffusion
```

Sources: [usr/diff/shallow_diffusion_tts.py:71-290](), [usr/diff/shallow_diffusion_tts.py:291-324]()

### Diffusion Process

The diffusion process involves two key phases:

1. **Forward Diffusion**: Gradually adds noise to the input data
2. **Reverse Diffusion**: Progressively removes noise to generate the output

#### Forward Diffusion

In the forward diffusion process (`q_sample`), Gaussian noise is gradually added to the input data according to a predefined noise schedule. This is controlled by parameters like `alphas_cumprod` which determine how much noise is added at each step.

```python
# Simplified representation of forward diffusion
x_noisy = sqrt_alphas_cumprod * x_start + sqrt_one_minus_alphas_cumprod * noise
```

Sources: [usr/diff/shallow_diffusion_tts.py:206-211]()

#### Reverse Diffusion

In the reverse diffusion process (`p_sample`), the model progressively denoises the data starting from pure noise (or partially noised data in the case of shallow diffusion). This process involves:

1. Predicting the noise in the current sample
2. Removing the predicted noise
3. Adding a controlled amount of new noise (except at the final step)

```python
# Simplified representation of reverse diffusion step
model_mean = predict_clean_sample_from_noise_prediction(x, t, noise_pred)
noise = noise_like(x.shape) if t > 0 else 0
x_prev = model_mean + noise_factor * noise
```

Sources: [usr/diff/shallow_diffusion_tts.py:159-166]()

### Accelerated Sampling Methods

The system implements several methods to accelerate the reverse diffusion process:

1. **PLMS (Pseudo Linear Multi-Step)**: An advanced sampling method that uses previous noise predictions to improve denoising efficiency.
2. **Shallow Diffusion**: Starts the diffusion process from a partially denoised state rather than from pure noise.

```mermaid
graph TD
    subgraph "Sampling Methods"
        StandardSampling["Standard Sampling<br>(p_sample)"]
        PLMSSampling["PLMS Sampling<br>(p_sample_plms)"]
        ShallowDiffusion["Shallow Diffusion<br>(Starting from FS2 output)"]
    end
    
    RandomNoise["Random Noise"] --> StandardSampling
    RandomNoise --> PLMSSampling
    FS2Output["FastSpeech2 Output"] --> ShallowDiffusion
    
    StandardSampling --> DenoisedOutput["Denoised<br>Mel-spectrogram"]
    PLMSSampling --> DenoisedOutput
    ShallowDiffusion --> DenoisedOutput
```

Sources: [usr/diff/shallow_diffusion_tts.py:159-166](), [usr/diff/shallow_diffusion_tts.py:169-204]()

## FastSpeech2 as Conditioning Network

The FastSpeech2 model serves as the conditioning network for the diffusion process. It processes input (text tokens, MIDI information, etc.) to create features that guide the diffusion process. There are two variants of this model used in the system:

1. **FastSpeech2**: Standard version used for text-to-speech
2. **FastSpeech2MIDI**: Extended version that handles MIDI input for singing voice synthesis

FastSpeech2 generates initial features that the diffusion model uses as conditioning information, allowing the diffusion process to be guided toward producing the desired output.

```mermaid
graph LR
    subgraph "Input Processing"
        TextTokens["Text Tokens"] --> FS2["FastSpeech2"]
        MIDI["MIDI Data"] --> FS2MIDI["FastSpeech2MIDI"]
        Phonemes["Phonemes"] --> FS2
        Phonemes --> FS2MIDI
    end
    
    subgraph "Conditioning"
        FS2 --> CondFeatures["Conditioning<br>Features"]
        FS2MIDI --> CondFeatures
    end
    
    subgraph "Diffusion Process"
        CondFeatures --> DiffModel["Diffusion<br>Model"]
        Noise["Noise"] --> DiffModel
        DiffModel --> MelSpec["Mel-<br>spectrogram"]
    end
```

Sources: [usr/diff/shallow_diffusion_tts.py:76-79]()

## Model Training and Inference

The `GaussianDiffusion` class handles both training and inference through its `forward` method, which operates differently depending on the `infer` parameter:

### Training Process

During training:
1. Random timesteps are sampled for each batch element
2. Noise is added to the reference mel-spectrograms according to the sampled timesteps
3. The model learns to predict the noise that was added
4. Loss is calculated as the difference between the predicted and actual noise

### Inference Process

During inference:
1. The system starts with either random noise or the output from FastSpeech2 with noise added (shallow diffusion)
2. It iteratively applies the denoising process for a predefined number of steps
3. The final output is the denoised mel-spectrogram

```mermaid
graph TD
    subgraph "Training Mode"
        RefMels["Reference<br>Mel-spectrograms"] --> AddNoise["Add Noise<br>(q_sample)"]
        AddNoise --> NoisePredict["Predict Noise<br>(denoise_fn)"]
        NoisePredict --> Loss["Diffusion Loss<br>(p_losses)"]
    end
    
    subgraph "Inference Mode"
        StartPoint["Starting Point<br>(Noise or FS2 output)"]
        DenoiseLoop["Iterative Denoising<br>(p_sample or p_sample_plms)"]
        FinalOutput["Final Mel-spectrogram"]
        
        StartPoint --> DenoiseLoop
        DenoiseLoop --> FinalOutput
    end
```

Sources: [usr/diff/shallow_diffusion_tts.py:233-276]()

## Model Pipeline Integration

The core models integrate into different pipelines depending on the application:

### Cascade Model Pipeline

In the cascade approach, separate models handle different aspects of the generation:
1. A melody frontend predicts F0 (pitch) and duration
2. FastSpeech2 generates initial acoustic features
3. The diffusion model refines these features into high-quality mel-spectrograms

### End-to-End Model Pipeline

In the end-to-end approach:
1. The diffusion model directly processes the inputs (text, MIDI)
2. It implicitly handles F0 prediction within the diffusion process
3. It generates the mel-spectrogram in one integrated process

```mermaid
graph LR
    subgraph "Cascade Pipeline"
        InputC["Input<br>(Text/MIDI)"] --> MelodyFE["Melody<br>Frontend"]
        MelodyFE --> FS2C["FastSpeech2<br>(Initial Features)"]
        FS2C --> DiffC["Diffusion<br>(Refinement)"]
        DiffC --> MelC["Mel-spectrogram"]
    end
    
    subgraph "End-to-End Pipeline"
        InputE["Input<br>(Text/MIDI)"] --> DiffE["End-to-End<br>Diffusion Model"]
        DiffE --> MelE["Mel-spectrogram"]
    end
```

Sources: [README.md:53-62]()

## Vocoder Integration

After the core models generate mel-spectrograms, vocoder models convert these into waveforms:

1. **HiFiGAN**: Used for text-to-speech output
2. **NSF-HiFiGAN**: Used for singing voice synthesis, with better handling of pitch information

This integration happens outside the core models but completes the audio generation pipeline.

Sources: [README.md:53-62]()

## Summary

The core models in DiffSinger combine FastSpeech2 (for conditioning features) with a Gaussian diffusion model (for high-quality generation). This architecture is flexible enough to support both singing voice synthesis and text-to-speech applications through different configurations and pipelines. The system incorporates advanced techniques like PLMS sampling and shallow diffusion to improve generation quality and efficiency.

---

# Page: Gaussian Diffusion Model

# Gaussian Diffusion Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [usr/diff/shallow_diffusion_tts.py](usr/diff/shallow_diffusion_tts.py)
- [usr/diffspeech_task.py](usr/diffspeech_task.py)

</details>



## Purpose and Scope

This document details the Gaussian Diffusion Model implementation in the DiffSinger codebase, which forms the core generative component for both singing voice synthesis (SVS) and text-to-speech (TTS) applications. The diffusion model is responsible for converting acoustic features from FastSpeech2 into high-quality mel-spectrograms. For information about the FastSpeech2 model itself, see [FastSpeech2 and Its Extensions](#2.2).

## Architecture Overview

The Gaussian Diffusion Model implements a noise-prediction diffusion process that follows a forward noising and reverse denoising procedure. It operates as a refinement layer on top of an acoustic model (FastSpeech2), adding the power of iterative denoising to produce high-quality spectrograms.

```mermaid
graph TD
    subgraph "GaussianDiffusion"
        Input["Input (Text/MIDI)"] --> FS2["FastSpeech2"]
        FS2 --> CondFeatures["Conditioning Features"]
        CondFeatures --> DiffProcess["Diffusion Process"]
        
        subgraph "Forward Process (Training)"
            Target["Target Mel-spectrogram"] --> AddNoise["Add Noise (t steps)"]
            AddNoise --> DenoiseNet["Denoise Network"]
            DenoiseNet --> PredNoise["Predicted Noise"]
            PredNoise --> DiffLoss["Diffusion Loss"]
        end
        
        subgraph "Reverse Process (Inference)"
            NoiseInput["Random Noise or\nNoised FS2 Output"] --> RevDiff["Reverse Diffusion\n(K steps)"]
            RevDiff --> GenMel["Generated Mel-spectrogram"]
        end
        
        DiffProcess --> ForwardProcess
        DiffProcess --> ReverseProcess
    end
```

Sources: [usr/diff/shallow_diffusion_tts.py:71-289]()

## Core Implementation

The `GaussianDiffusion` class is the main implementation of the diffusion model. It inherits from `nn.Module` and implements both the forward and reverse diffusion processes.

```mermaid
classDiagram
    class GaussianDiffusion {
        +denoise_fn: Neural Network
        +fs2: FastSpeech2
        +mel_bins: int
        +num_timesteps: int
        +K_step: int
        +loss_type: str
        +q_sample(x_start, t, noise)
        +p_sample(x, t, cond, clip_denoised, repeat_noise)
        +p_sample_plms(x, t, interval, cond, clip_denoised, repeat_noise)
        +p_losses(x_start, t, cond, noise, nonpadding)
        +forward(txt_tokens, mel2ph, ...)
        +norm_spec(x)
        +denorm_spec(x)
    }

    class OfflineGaussianDiffusion {
        +forward(txt_tokens, mel2ph, ...)
    }

    GaussianDiffusion <|-- OfflineGaussianDiffusion
```

Sources: [usr/diff/shallow_diffusion_tts.py:71-289](), [usr/diff/shallow_diffusion_tts.py:291-324]()

### Initialization Parameters

The `GaussianDiffusion` constructor takes several important parameters:

| Parameter | Description |
|-----------|-------------|
| `phone_encoder` | Encoder for phoneme tokens |
| `out_dims` | Output dimensions (number of mel bins) |
| `denoise_fn` | Neural network used to predict noise at each timestep |
| `timesteps` | Number of diffusion steps for training |
| `K_step` | Number of diffusion steps for inference |
| `loss_type` | Type of loss ('l1' or 'l2') |
| `spec_min` | Minimum spectral values for normalization |
| `spec_max` | Maximum spectral values for normalization |

Sources: [usr/diff/shallow_diffusion_tts.py:72-79]()

### Noise Scheduling

The model supports different schedules for the noise variance (betas):

```mermaid
graph LR
    subgraph "Beta Schedules"
        direction LR
        LinearSchedule["linear_beta_schedule\n(Line 44)"] --> Betas["Noise Variance\nSchedule"]
        CosineSchedule["cosine_beta_schedule\n(Line 52)"] --> Betas
    end
```

| Schedule | Description |
|----------|-------------|
| `linear_beta_schedule` | Linear increase in beta from 1e-4 to `max_beta` |
| `cosine_beta_schedule` | Cosine schedule that avoids excessively small variances |

Sources: [usr/diff/shallow_diffusion_tts.py:44-68]()

## Diffusion Process in Detail

### Forward Diffusion

During the forward diffusion process, noise is gradually added to the input data according to the predefined noise schedule:

```python
def q_sample(self, x_start, t, noise=None):
    noise = default(noise, lambda: torch.randn_like(x_start))
    return (
            extract(self.sqrt_alphas_cumprod, t, x_start.shape) * x_start +
            extract(self.sqrt_one_minus_alphas_cumprod, t, x_start.shape) * noise
    )
```

This process corresponds to the mathematical formula:

```
x_t = √(α_t) * x_0 + √(1-α_t) * ε
```

where `α_t` is the cumulative product of `1-β_t` and `ε` is random noise.

Sources: [usr/diff/shallow_diffusion_tts.py:206-211]()

### Reverse Diffusion

The reverse diffusion process gradually removes noise, starting from either random noise or a noised version of the FastSpeech2 output:

```mermaid
graph LR
    subgraph "Reverse Diffusion Steps"
        xT["x_T (Noise)"] --> xTm1["x_(T-1)"]
        xTm1 --> xTm2["x_(T-2)"]
        xTm2 --> dots["..."]
        dots --> x1["x_1"]
        x1 --> x0["x_0 (Clean Mel)"]
    end
```

The model implements two sampling methods:

1. **Standard Sampling** (`p_sample`): Iteratively denoises one step at a time
2. **PLMS Sampling** (`p_sample_plms`): Uses Pseudo Linear Multi-Step method for faster sampling

Sources: [usr/diff/shallow_diffusion_tts.py:159-204]()

## Training and Inference

### Training Process

During training:

1. A random timestep `t` is sampled
2. The target mel-spectrogram is noised to timestep `t` using `q_sample`
3. The denoise network predicts the noise at that timestep
4. Loss is calculated as L1 or L2 distance between predicted and actual noise

```mermaid
sequenceDiagram
    participant Target as "Target Mel"
    participant Noised as "Noised Mel x_t"
    participant Network as "Denoise Network"
    participant Loss as "Diffusion Loss"
    
    Target->>Noised: Add noise to step t
    Noised->>Network: Input noised mel
    Network->>Loss: Predict noise
    Loss->>Loss: Compare with original noise
```

Sources: [usr/diff/shallow_diffusion_tts.py:213-231](), [usr/diff/shallow_diffusion_tts.py:240-247]()

### Inference Process

During inference:

1. FastSpeech2 produces conditioning features
2. Starting with either random noise or noised FastSpeech2 output
3. The reverse diffusion process is applied for `K_step` steps
4. The resulting mel-spectrogram is denormalized to produce the final output

```mermaid
sequenceDiagram
    participant FS2 as "FastSpeech2"
    participant Noise as "Initial Noise x_T"
    participant Diffusion as "Gaussian Diffusion"
    participant Mel as "Final Mel-spectrogram"
    
    FS2->>Diffusion: Generate conditioning
    Noise->>Diffusion: Start point (t=T)
    loop For t from T to 0
        Diffusion->>Diffusion: p_sample or p_sample_plms
    end
    Diffusion->>Mel: denorm_spec(x)
```

Sources: [usr/diff/shallow_diffusion_tts.py:248-276]()

## Acceleration Techniques

The model implements acceleration techniques to reduce the number of sampling steps required during inference:

### PNDM (Pseudo Numerical Methods for Diffusion Models)

When `pndm_speedup` is enabled, the model uses the PLMS (Pseudo Linear Multi-Step) method to accelerate sampling:

```python
if hparams.get('pndm_speedup'):
    self.noise_list = deque(maxlen=4)
    iteration_interval = hparams['pndm_speedup']
    for i in tqdm(reversed(range(0, t, iteration_interval)), desc='sample time step',
                  total=t // iteration_interval):
        x = self.p_sample_plms(x, torch.full((b,), i, device=device, dtype=torch.long), iteration_interval,
                              cond)
```

This allows the model to take larger steps during inference, reducing the total number of steps required.

Sources: [usr/diff/shallow_diffusion_tts.py:261-267]()

### Shallow Diffusion

The shallow diffusion technique starts the reverse process from a noised version of the FastSpeech2 output rather than pure random noise:

```python
fs2_mels = ret['mel_out']
t = self.K_step
fs2_mels = self.norm_spec(fs2_mels)
fs2_mels = fs2_mels.transpose(1, 2)[:, None, :, :]
x = self.q_sample(x_start=fs2_mels, t=torch.tensor([t - 1], device=device).long())
```

This provides the diffusion process with a better starting point, leading to faster convergence and better output quality.

Sources: [usr/diff/shallow_diffusion_tts.py:249-255]()

## Integration with DiffSpeech

The `DiffSpeechTask` class in the codebase uses the `GaussianDiffusion` model for text-to-speech synthesis:

```python
def build_tts_model(self):
    mel_bins = hparams['audio_num_mel_bins']
    self.model = GaussianDiffusion(
        phone_encoder=self.phone_encoder,
        out_dims=mel_bins, denoise_fn=DIFF_DECODERS[hparams['diff_decoder_type']](hparams),
        timesteps=hparams['timesteps'],
        K_step=hparams['K_step'],
        loss_type=hparams['diff_loss_type'],
        spec_min=hparams['spec_min'], spec_max=hparams['spec_max'],
    )
```

The task class handles training, validation, and inference procedures for the TTS application.

Sources: [usr/diffspeech_task.py:23-32]()

## Normalization and Denormalization

The model normalizes mel-spectrograms to the range [-1, 1] for better training stability:

```python
def norm_spec(self, x):
    return (x - self.spec_min) / (self.spec_max - self.spec_min) * 2 - 1

def denorm_spec(self, x):
    return (x + 1) / 2 * (self.spec_max - self.spec_min) + self.spec_min
```

This normalization is applied to both input mel-spectrograms during training and output mel-spectrograms during inference.

Sources: [usr/diff/shallow_diffusion_tts.py:278-282]()

## Offline Version

The `OfflineGaussianDiffusion` class extends the base `GaussianDiffusion` class with a modified forward method that handles specific offline processing requirements:

```python
class OfflineGaussianDiffusion(GaussianDiffusion):
    def forward(self, txt_tokens, mel2ph=None, spk_embed=None,
                ref_mels=None, f0=None, uv=None, energy=None, infer=False, **kwargs):
        # Implementation differs from base class
        # ...
```

This variant is used for specific offline processing scenarios where the reference mel-spectrograms are handled differently.

Sources: [usr/diff/shallow_diffusion_tts.py:291-324]()

## Conclusion

The Gaussian Diffusion Model is a central component of the DiffSinger codebase, providing high-quality mel-spectrogram generation through an iterative denoising process. It works in tandem with FastSpeech2 to produce refined outputs for both singing voice synthesis and text-to-speech applications. The model implements various acceleration techniques to make inference practical while maintaining output quality.

---

# Page: FastSpeech2 and Its Extensions

# FastSpeech2 and Its Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/singing/base.yaml](configs/singing/base.yaml)
- [modules/commons/espnet_positional_embedding.py](modules/commons/espnet_positional_embedding.py)
- [modules/diffsinger_midi/fs2.py](modules/diffsinger_midi/fs2.py)
- [modules/fastspeech/tts_modules.py](modules/fastspeech/tts_modules.py)
- [resources/apply_form.md](resources/apply_form.md)
- [tasks/tts/fs2.py](tasks/tts/fs2.py)
- [usr/configs/midi/e2e/opencpop/ds100_adj_rel.yaml](usr/configs/midi/e2e/opencpop/ds100_adj_rel.yaml)
- [usr/diff/diffusion.py](usr/diff/diffusion.py)
- [usr/diffsinger_task.py](usr/diffsinger_task.py)

</details>



## Purpose and Scope

This document explains the FastSpeech2 model architecture and its extensions within the DiffSinger codebase. FastSpeech2 serves as the foundation model for both Text-to-Speech (TTS) and Singing Voice Synthesis (SVS) tasks. It provides the initial acoustic features that are later refined by the diffusion models described in [Gaussian Diffusion Model](#2.1).

## Core FastSpeech2 Architecture

FastSpeech2 is a non-autoregressive model that converts phoneme sequences into mel-spectrograms through a feed-forward transformer-based architecture. It includes several key components that predict different aspects of speech and singing.

```mermaid
graph TD
    subgraph "FastSpeech2 Architecture"
        Input["Input (Phonemes)"] --> Encoder["FastspeechEncoder"]
        Encoder --> DurPred["Duration Predictor"]
        Encoder --> LenReg["Length Regulator"]
        
        DurPred --> LenReg
        
        LenReg --> PitchPred["Pitch Predictor"]
        LenReg --> EnergyPred["Energy Predictor"]
        
        PitchPred --> Decoder
        EnergyPred --> Decoder
        LenReg --> Decoder["FastspeechDecoder"]
        
        Decoder --> Output["Output (Mel-spectrogram)"]
    end
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

Sources: [modules/fastspeech/tts_modules.py:309-357](), [tasks/tts/fs2.py:65-66]()

### Key Components

1. **Encoder (`FastspeechEncoder`)**: Transforms phoneme tokens into hidden representations using multiple transformer encoder layers.

2. **Duration Predictor**: Predicts the duration (in frames) for each phoneme, enabling control over the speech rate.

3. **Length Regulator**: Expands the phoneme-level representations to frame-level using the predicted durations.

4. **Pitch Predictor**: Models the pitch (F0) contour, critical for natural-sounding synthesis and particularly important for singing.

5. **Energy Predictor**: Predicts the energy (amplitude) of each frame.

6. **Decoder (`FastspeechDecoder`)**: Converts the expanded, pitch and energy-conditioned representations into mel spectrograms.

```mermaid
graph LR
    subgraph "Data Flow Through Model"
        txt["Text Tokens"] --> enc["Encoder"]
        enc --> hidden["Hidden States"]
        hidden --> dur["Duration Predictor"]
        dur --> "mel2ph"
        hidden --> expand["Length Regulator"]
        "mel2ph" --> expand
        expand --> expanded["Expanded Features"]
        expanded --> pitch["Pitch Predictor"]
        expanded --> energy["Energy Predictor"]
        pitch --> pitched["Pitch Embedding"]
        energy --> energized["Energy Embedding"]
        expanded --> concat["Feature Concatenation"]
        pitched --> concat
        energized --> concat
        concat --> dec["Decoder"]
        dec --> mel["Mel-spectrogram"]
    end
```

Sources: [tasks/tts/fs2.py:111-117](), [modules/fastspeech/tts_modules.py:152-190]()

## Implementation Details

### Duration Prediction

The duration predictor estimates how many frames each phoneme should occupy. It uses a stack of 1D convolutional layers and outputs log-scale durations:

```mermaid
graph TD
    subgraph "Duration Predictor"
        Input["Input Features"] --> Conv1["Conv1D + ReLU + LayerNorm"] 
        Conv1 --> Conv2["Conv1D + ReLU + LayerNorm"]
        Conv2 --> Linear["Linear Layer"]
        Linear --> LogDur["Log-scale Duration"]
    end
```

Sources: [modules/fastspeech/tts_modules.py:59-151]()

The model can predict durations at different levels:
- Phone-level durations (`pdur`)
- Word-level durations (`wdur`)  
- Sentence-level durations (`sdur`)

Each level has its own loss component with configurable weights via hyperparameters:
- `lambda_ph_dur` for phone duration
- `lambda_word_dur` for word duration
- `lambda_sent_dur` for sentence duration

Sources: [tasks/tts/fs2.py:177-219]()

### Pitch and Energy Prediction

The pitch predictor models the fundamental frequency (F0) contour of speech or singing, which is crucial for expressiveness. Several pitch representation methods are supported:

1. **Frame-level F0** (`pitch_type = 'frame'`): Direct prediction of F0 values for each frame
2. **Phoneme-level F0** (`pitch_type = 'ph'`): Single F0 value per phoneme
3. **Continuous Wavelet Transform** (`pitch_type = 'cwt'`): Decomposed F0 using wavelets

```mermaid
graph TD
    subgraph "Pitch Prediction Options"
        Input["Expanded Features"]
        
        Input --> Frame["Frame-level F0"]
        Input --> Phone["Phoneme-level F0"]
        Input --> CWT["CWT-based F0"]
        
        Frame --> F0["F0 Values"]
        Phone --> F0
        CWT --> Wavelet["Wavelet Coefficients"]
        Wavelet --> F0Mean["F0 Mean"]
        Wavelet --> F0Std["F0 Standard Deviation"]
        
        Wavelet --> F0["F0 Values"]
    end
```

Sources: [tasks/tts/fs2.py:221-250](), [tasks/tts/fs2.py:253-269]()

The energy predictor models the energy/amplitude of each frame and has a similar architecture to the pitch predictor:

Sources: [modules/fastspeech/tts_modules.py:192-239](), [tasks/tts/fs2.py:279-283]()

## FastSpeech2 Extensions

### FastSpeech2MIDI Extension

The `FastSpeech2MIDI` class extends FastSpeech2 to handle MIDI input for singing voice synthesis. It incorporates musical information like pitch, note duration, and slur indicators.

```mermaid
graph TD
    subgraph "FastSpeech2MIDI Architecture"
        txt["Text Tokens"] --> MidiEnc["FastspeechMIDIEncoder"]
        midi["MIDI Pitch"] --> MidiEmbed["MIDI Pitch Embedding"]
        duration["MIDI Duration"] --> DurEmbed["Duration Embedding"]
        slur["Is Slur"] --> SlurEmbed["Slur Embedding"]
        
        MidiEmbed --> MidiEnc
        DurEmbed --> MidiEnc
        SlurEmbed --> MidiEnc
        
        MidiEnc --> hidden["Hidden States"]
        hidden --> rest["Rest of FastSpeech2 Pipeline"]
    end
```

Sources: [modules/diffsinger_midi/fs2.py:46-54](), [modules/diffsinger_midi/fs2.py:11-36]()

Key enhancements include:
1. **MIDI Pitch Embedding**: Encodes the MIDI note number
2. **Duration Embedding**: Encodes the duration of each note
3. **Slur Embedding**: Indicates whether a note is slurred to the next

These musical features are incorporated into the encoder's input embeddings:

```python
midi_embedding = self.midi_embed(kwargs['pitch_midi'])
midi_dur_embedding = self.midi_dur_layer(kwargs['midi_dur'][:, :, None])
slur_embedding = self.is_slur_embed(kwargs['is_slur'])
encoder_out = self.encoder(txt_tokens, midi_embedding, midi_dur_embedding, slur_embedding)
```

Sources: [modules/diffsinger_midi/fs2.py:60-66]()

### Integration with Diffusion Models

FastSpeech2 serves as a conditioning model for the diffusion process in both DiffSinger and DiffSpeech. Its output features guide the diffusion model's denoising process.

```mermaid
graph TD
    subgraph "FastSpeech2 Integration with Diffusion"
        Input["Input (Text Tokens)"] --> FS2["FastSpeech2"]
        FS2 --> Cond["Conditioning Features"]
        
        NoiseN["Noise (Training)"] --> DiffProc["Diffusion Process"]
        Cond --> DiffProc
        
        DiffProc --> MelOut["Output Mel-spectrogram"]
    end
```

Sources: [usr/diff/diffusion.py:180-191](), [usr/diff/diffusion.py:300-322]()

In the DiffSinger implementation, FastSpeech2's encoder outputs (phoneme-level features) and expanded features (frame-level) act as conditioning for the diffusion model:

```python
ret = self.fs2(txt_tokens, mel2ph, spk_embed, ref_mels, f0, uv, energy,
               skip_decoder=True, infer=infer)
cond = ret['decoder_inp'].transpose(1, 2)
```

Sources: [usr/diff/diffusion.py:302-305]()

## FastSpeech2 Training

FastSpeech2 is trained with multiple loss components:

```mermaid
graph TD
    subgraph "FastSpeech2 Loss Components"
        MelL["Mel-spectrogram Loss"]
        DurL["Duration Loss"]
        PitchL["Pitch Loss"]
        EnergyL["Energy Loss"]
        
        MelL --> Total["Total Loss"]
        DurL --> Total
        PitchL --> Total
        EnergyL --> Total
    end
```

Sources: [tasks/tts/fs2.py:111-138](), [tasks/tts/fs2.py:143-156]()

### Mel Loss

The mel-spectrogram loss can use multiple metrics:
- L1 loss: Mean absolute error
- SSIM (Structural Similarity Index): For preserving spectral structure

```python
for loss_name, lbd in self.loss_and_lambda.items():
    if 'l1' == loss_name:
        l = self.l1_loss(mel_out, target)
    elif 'ssim' == loss_name:
        l = self.ssim_loss(mel_out, target)
    losses[f'{loss_name}{postfix}'] = l * lbd
```

Sources: [tasks/tts/fs2.py:143-156](), [tasks/tts/fs2.py:158-175]()

## Usage in DiffSinger

FastSpeech2 is used in different configurations for singing voice synthesis:

1. **Standard FastSpeech2**: Used in the TTS pipeline
2. **FastSpeech2MIDI**: Used in the MIDI-based singing pipeline
3. **FastSpeech2 as Conditioning**: Used in diffusion-based pipelines

```mermaid
graph LR
    subgraph "Usage in Different Pipelines"
        txt["Text Input"] --> ph["Phoneme Encoder"]
        ph --> Configs

        subgraph "Configs"
            TTS["Standard FastSpeech2<br>(Text-to-Speech)"]
            MIDI["FastSpeech2MIDI<br>(MIDI-based Singing)"]
            Diff["FastSpeech2 as Conditioning<br>(Diffusion Models)"]
        end

        TTS --> MelTTS["Mel-spectrogram (TTS)"]
        MIDI --> MelMIDI["Mel-spectrogram (SVS)"]
        Diff --> Cond["Conditioning Features"]
        Cond --> DiffProc["Diffusion Process"]
        DiffProc --> MelDiff["Refined Mel-spectrogram"]
    end
```

Sources: [usr/diffsinger_task.py:29-39](), [usr/diffsinger_task.py:40-64]()

The DiffSinger repository includes multiple task classes that use FastSpeech2 in different ways:

1. `FastSpeech2Task`: Standard FastSpeech2 implementation
2. `DiffSingerTask`: Uses FastSpeech2 as conditioning for diffusion
3. `DiffSingerMIDITask`: Uses FastSpeech2MIDI as conditioning for diffusion
4. `AuxDecoderMIDITask`: Uses FastSpeech2MIDI with auxiliary decoder

Sources: [tasks/tts/fs2.py:29-34](), [usr/diffsinger_task.py:30-39](), [usr/diffsinger_task.py:273-279](), [usr/diffsinger_task.py:392-398]()

## Conclusion

FastSpeech2 provides the foundational acoustic features in the DiffSinger system. Its extensions for handling MIDI input make it particularly suited for singing voice synthesis. When integrated with diffusion models, it serves as a conditioning network that guides the generation of high-quality mel-spectrograms, which are then converted to waveforms by vocoder models.

---

# Page: Singing Voice Synthesis (SVS) Pipelines

# Singing Voice Synthesis (SVS) Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README-SVS.md](docs/README-SVS.md)

</details>



## Purpose and Scope

This document provides a technical overview of the Singing Voice Synthesis (SVS) pipelines implemented in the DiffSinger repository. It explains the various approaches to SVS, their components, and how they interconnect to generate singing voice from input text and melody information. For information about Text-to-Speech (TTS) pipelines, see [Text-to-Speech (TTS) Pipelines](#4).

## Overview of SVS Pipelines

DiffSinger implements multiple SVS pipelines that differ in how they handle pitch information (F0), what datasets they support, and how they structure the generation process. All pipelines aim to convert lyrics and melody information into natural-sounding singing voice.

```mermaid
graph TD
    subgraph "SVS Pipelines in DiffSinger"
        PopCS["PopCS Pipeline<br>Ground Truth F0"]
        CascadeOpenCpop["Cascade Pipeline<br>Explicit F0 Prediction"]
        E2EOpenCpop["End-to-End Pipeline<br>Implicit F0 Prediction"]
    end
    
    subgraph "Common Components"
        LyricProcess["Lyric Processing"]
        AcousticModel["Acoustic Model<br>(Diffusion-based)"]
        Vocoder["Neural Vocoder<br>(NSF-HiFiGAN)"]
    end
    
    subgraph "Pipeline-Specific Components"
        MelodyFrontend["Melody Frontend<br>(For Cascade & E2E)"]
        PitchExtractor["Pitch Extractor<br>(For E2E only)"]
    end
    
    LyricProcess --> PopCS
    LyricProcess --> CascadeOpenCpop
    LyricProcess --> E2EOpenCpop
    
    MelodyFrontend --> CascadeOpenCpop
    MelodyFrontend --> E2EOpenCpop
    
    PopCS --> AcousticModel
    CascadeOpenCpop --> AcousticModel
    E2EOpenCpop --> AcousticModel
    
    AcousticModel --> Vocoder
    E2EOpenCpop --> PitchExtractor
    PitchExtractor --> Vocoder
```

*SVS Pipeline Overview Diagram*

Sources: [README.md:52-61](). [docs/README-SVS.md:1-58]().

## Pipeline Architectures

DiffSinger implements three main SVS pipeline architectures, each with different approaches to handling pitch information and melody:

### 1. PopCS SVS Pipeline

This pipeline uses ground truth F0 values and focuses solely on the acoustic modeling part of SVS.

```mermaid
graph LR
    subgraph "PopCS SVS Pipeline"
        Lyrics["Lyrics"] --> Frontend["Linguistic<br>Frontend"]
        Frontend --> Acoustic["DiffSinger<br>Acoustic Model"]
        
        GTF0["Ground Truth F0"] --> Acoustic
        GTDur["Ground Truth<br>Phoneme Duration"] --> Acoustic
        
        Acoustic --> MelSpec["Mel-spectrogram"]
        MelSpec --> Vocoder["NSF-HiFiGAN<br>Vocoder"]
        GTF0 --> Vocoder
        
        Vocoder --> Waveform["Singing<br>Waveform"]
    end
```

*PopCS SVS Pipeline Diagram*

**Key characteristics**:
- Uses ground truth F0 (pitch contour)
- No melody prediction component
- Focus on spectral modeling with diffusion

Sources: [docs/README-SVS.md:9-27]().

### 2. Opencpop Cascade Pipeline

This pipeline introduces a melody frontend that predicts F0 from MIDI input, creating a cascaded architecture.

```mermaid
graph LR
    subgraph "Opencpop Cascade Pipeline"
        Lyrics["Lyrics"] --> LinguisticFE["Linguistic<br>Frontend"]
        MIDI["MIDI Notes"] --> MelodyFE["Melody<br>Frontend"]
        
        LinguisticFE --> LingFeatures["Linguistic<br>Features"]
        MelodyFE --> PredF0["Predicted F0"]
        MelodyFE --> PredDur["Predicted<br>Phoneme Duration"]
        
        LingFeatures --> Acoustic["DiffSinger<br>or FFT-Singer<br>Acoustic Model"]
        PredF0 --> Acoustic
        PredDur --> Acoustic
        
        Acoustic --> MelSpec["Mel-spectrogram"]
        MelSpec --> Vocoder["NSF-HiFiGAN<br>Vocoder"]
        PredF0 --> Vocoder
        
        Vocoder --> Waveform["Singing<br>Waveform"]
    end
```

*Opencpop Cascade Pipeline Diagram*

**Key characteristics**:
- Uses MIDI input for melody information
- Explicitly predicts F0 (pitch contour) in a dedicated melody frontend
- Cascade structure: MIDI → F0 → Mel-spectrogram → Waveform

Sources: [docs/README-SVS.md:30-44]().

### 3. Opencpop End-to-End Pipeline

This pipeline removes explicit F0 prediction and instead generates spectrograms that implicitly contain pitch information.

```mermaid
graph LR
    subgraph "Opencpop End-to-End Pipeline"
        Lyrics["Lyrics"] --> LinguisticFE["Linguistic<br>Frontend"]
        MIDI["MIDI Notes"] --> MelodyFE["Melody<br>Frontend"]
        
        LinguisticFE --> LingFeatures["Linguistic<br>Features"]
        MelodyFE --> PredDur["Predicted<br>Phoneme Duration"]
        MIDI --> AcousticInput["MIDI Information"]
        
        LingFeatures --> Acoustic["DiffSinger<br>E2E Acoustic Model"]
        PredDur --> Acoustic
        AcousticInput --> Acoustic
        
        Acoustic --> MelSpec["Mel-spectrogram"]
        MelSpec --> PitchExtractor["Pitch<br>Extractor"]
        MelSpec --> Vocoder["NSF-HiFiGAN<br>Vocoder"]
        PitchExtractor --> PredF0["Predicted F0"]
        PredF0 --> Vocoder
        
        Vocoder --> Waveform["Singing<br>Waveform"]
    end
```

*Opencpop End-to-End Pipeline Diagram*

**Key characteristics**:
- Uses MIDI input for melody information
- No explicit F0 prediction; F0 is implicitly handled during spectrogram generation
- F0 is extracted from the generated mel-spectrogram for use in the vocoder
- End-to-end structure: MIDI → Mel-spectrogram → Extract F0 → Waveform

Sources: [docs/README-SVS.md:46-57]().

## Code Implementation

The SVS pipelines are implemented through a series of model classes and data processing steps:

```mermaid
classDiagram
    class BaseSVSInfer {
        +preprocess_input()
        +forward_model()
        +run_vocoder()
        +infer_once()
    }
    
    class DiffSingerCascadeInfer {
        +preprocess_input()
        +forward_model()
        +run_vocoder()
    }
    
    class DiffSingerE2EInfer {
        +preprocess_input()
        +forward_model()
        +extract_f0()
        +run_vocoder()
    }
    
    class MIDIProcessor {
        +process_midi()
        +extract_notes()
    }
    
    class TextFrontend {
        +process_text()
        +g2p()
    }
    
    class AcousticModel {
        +forward()
        +denoise()
    }
    
    class NSFHiFiGANVocoder {
        +forward()
        +spec_to_wav()
    }
    
    BaseSVSInfer <|-- DiffSingerCascadeInfer
    BaseSVSInfer <|-- DiffSingerE2EInfer
    
    DiffSingerCascadeInfer --> TextFrontend
    DiffSingerCascadeInfer --> MIDIProcessor
    DiffSingerCascadeInfer --> AcousticModel
    DiffSingerCascadeInfer --> NSFHiFiGANVocoder
    
    DiffSingerE2EInfer --> TextFrontend
    DiffSingerE2EInfer --> MIDIProcessor
    DiffSingerE2EInfer --> AcousticModel
    DiffSingerE2EInfer --> NSFHiFiGANVocoder
```

*SVS Code Architecture Diagram*

Sources: Inferred from repository structure and diagrams provided.

## Pipeline Components in Detail

### 1. Linguistic Frontend

The linguistic frontend processes lyrics into phoneme sequences with linguistic features.

**Input**: Lyrics text
**Output**: Phoneme IDs, linguistic features

### 2. Melody Frontend

The melody frontend is responsible for processing MIDI information and predicting timing/duration.

**For Cascade Pipeline**:
- **Input**: MIDI notes, linguistic features
- **Output**: Predicted F0 curve, predicted phoneme durations

**For End-to-End Pipeline**:
- **Input**: MIDI notes, linguistic features
- **Output**: Predicted phoneme durations (F0 prediction is integrated into acoustic model)

### 3. Acoustic Models

#### PopCS Acoustic Model
- Takes linguistic features, ground truth F0, and duration
- Uses diffusion-based generation with shallow diffusion mechanism
- Outputs mel-spectrograms

#### Cascade Acoustic Model
- Takes linguistic features, predicted F0, and predicted duration
- Uses either FastSpeech2-based architecture (FFT-Singer) or diffusion-based generation
- Outputs mel-spectrograms

#### End-to-End Acoustic Model
- Takes linguistic features, MIDI information, and predicted duration
- Uses diffusion-based generation
- Implicitly handles F0 during spectrogram generation
- Outputs mel-spectrograms with embedded pitch information

### 4. Vocoder

All pipelines use NSF-HiFiGAN vocoder for waveform generation:
- Takes mel-spectrograms and F0 information
- Generates high-fidelity singing waveforms

Sources: [README.md:52-61]().

## Acceleration Techniques

DiffSinger SVS pipelines employ several techniques to accelerate inference:

### 1. Shallow Diffusion

In PopCS and Cascade pipelines, shallow diffusion is used to accelerate the diffusion process by:
- Starting from a coarse estimate (e.g., from a FastSpeech2 model)
- Only applying a few steps of diffusion refinement
- Significantly reducing inference time while maintaining quality

### 2. PNDM/PLMS Acceleration

For End-to-End pipelines, Pseudo Linear Multi-Step (PLMS) methods based on Pseudo Numerical Methods for Diffusion Models (PNDM) are implemented to:
- Reduce the number of diffusion steps needed
- Maintain generation quality with fewer function evaluations
- Enable faster sampling from the diffusion model

Sources: [README.md:12-13](), [README.md:61-62]().

## Pipeline Selection Guide

| Pipeline | Dataset | Pitch Input | F0 Handling | Best For | Acceleration Method |
|----------|---------|-------------|-------------|----------|---------------------|
| PopCS | PopCS | Ground Truth F0 | None | Research on acoustic modeling | Shallow Diffusion |
| Cascade Opencpop | Opencpop | MIDI | Explicit prediction | Production with precise pitch control | Shallow Diffusion |
| End-to-End Opencpop | Opencpop | MIDI | Implicit prediction | More natural-sounding pitch variations | PLMS (PNDM) |

Sources: [README.md:54-62]().

## Summary

DiffSinger implements three main approaches to SVS:

1. **PopCS Pipeline**: Uses ground truth F0 for research on acoustic modeling
2. **Cascade Pipeline**: Explicitly predicts F0 from MIDI for precise control
3. **End-to-End Pipeline**: Implicitly handles F0 during spectrogram generation

Each pipeline represents a different approach to the fundamental SVS task of converting lyrics and melody information into natural singing voice. The repository supports different acceleration techniques to make inference faster while maintaining quality.

---

# Page: PopCS SVS Pipeline

# PopCS SVS Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-SVS-popcs.md](docs/README-SVS-popcs.md)
- [usr/configs/midi/cascade/opencs/opencpop_statis.yaml](usr/configs/midi/cascade/opencs/opencpop_statis.yaml)

</details>



## Purpose and Scope

This document details the Singing Voice Synthesis (SVS) pipeline that utilizes the PopCS dataset with ground truth F0 (fundamental frequency) information. Unlike other SVS pipelines in the DiffSinger repository that work with MIDI input (see [Opencpop Cascade Pipeline](#3.2) and [Opencpop End-to-End Pipeline](#3.3)), the PopCS pipeline directly uses ground truth F0 values from the dataset, allowing it to focus on spectral quality rather than pitch prediction.

## Pipeline Architecture

The PopCS SVS Pipeline implements a cascade architecture that combines a FastSpeech2-based model (referred to as FFT-Singer in the codebase) with DiffSinger's diffusion model to generate high-quality singing voice.

### High-Level Pipeline Flow

```mermaid
graph LR
    Text["Input Text"] --> Phonemes["Phoneme Encoding"]
    Phonemes --> F0["Ground Truth F0"]
    F0 --> FFTSinger["FFT-Singer<br>(FastSpeech2)"]
    FFTSinger --> InitialMel["Initial Mel-spectrogram"]
    InitialMel --> DiffSinger["DiffSinger<br>(Diffusion Model)"]
    DiffSinger --> RefinedMel["Refined Mel-spectrogram"]
    RefinedMel --> NSFHifiGAN["NSF-HifiGAN Vocoder"]
    NSFHifiGAN --> Audio["Singing Voice Audio"]
```

Sources: [docs/README-SVS-popcs.md]()

## Components

### Data Preparation

The PopCS dataset requires preprocessing before it can be used for training:

1. After downloading the dataset, create a symbolic link to the dataset folder:
   ```bash
   ln -s /xxx/popcs/ data/processed/popcs
   ```

2. Run the binarization script to prepare the data for training:
   ```bash
   export PYTHONPATH=.
   CUDA_VISIBLE_DEVICES=0 python data_gen/tts/bin/binarize.py --config usr/configs/popcs_ds_beta6.yaml
   ```

This process generates the binary data directory `data/binary/popcs-pmf0` containing processed phonemes, F0 values, and mel-spectrograms.

Sources: [docs/README-SVS-popcs.md:8-16]()

### Vocoder

The pipeline uses a HifiGAN-Singing vocoder with Neural Source Filter (NSF) mechanisms specially designed for singing voice synthesis. This vocoder converts the mel-spectrograms produced by DiffSinger into waveform audio.

Pre-trained vocoder models are provided and should be placed in the `checkpoints` directory before training or inference. This singing vocoder is trained on approximately 70 hours of singing data and can be considered a universal vocoder.

Sources: [docs/README-SVS-popcs.md:18-24]()

## Training Process

The complete training process involves a sequence of steps with distinct models:

```mermaid
graph TD
    subgraph "Data Preparation"
        RawData["PopCS Raw Data"] --> Binarize["binarize.py"]
        Binarize --> ProcessedData["Binary Data<br>(phonemes, F0, mel-specs)"]
    end
    
    subgraph "FFT-Singer Training"
        ProcessedData --> FFTTraining["run.py with popcs_fs2.yaml"]
        FFTTraining --> FFTModel["Trained FFT-Singer Model<br>popcs_fs2_pmf0_*"]
    end
    
    subgraph "DiffSinger Training"
        ProcessedData --> FFTInference["FFT-Singer Inference<br>(--infer flag)"]
        FFTInference --> InitialMel["Initial Mel-spectrograms"]
        InitialMel --> DiffTraining["run.py with popcs_ds_beta6_offline.yaml"]
        ProcessedData --> TargetMel["Target Mel-spectrograms"]
        TargetMel --> DiffTraining
        DiffTraining --> DiffModel["Trained DiffSinger Model<br>popcs_ds_beta6_offline_*"]
    end
    
    FFTModel --> FFTInference
```

Sources: [docs/README-SVS-popcs.md:26-41]()

### FFT-Singer (FastSpeech2) Training

First, you need to train the FFT-Singer model (or use a pre-trained model):

```bash
# Train FFT-Singer from scratch
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/popcs_fs2.yaml --exp_name popcs_fs2_pmf0_1230 --reset

# Generate mel-spectrograms using trained FFT-Singer
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/popcs_fs2.yaml --exp_name popcs_fs2_pmf0_1230 --reset --infer
```

Sources: [docs/README-SVS-popcs.md:26-34]()

### DiffSinger Training

After training FFT-Singer, train the DiffSinger model:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/popcs_ds_beta6_offline.yaml --exp_name popcs_ds_beta6_offline_pmf0_1230 --reset
```

Note: You must adjust the "fs2_ckpt" parameter in `usr/configs/popcs_ds_beta6_offline.yaml` to point to your trained FFT-Singer checkpoint.

Sources: [docs/README-SVS-popcs.md:36-41]()

## Code Structure and Execution Flow

The following diagram illustrates how the different code components interact during training and inference:

```mermaid
graph TD
    subgraph "Configuration Files"
        ConfigFS2["usr/configs/popcs_fs2.yaml"]
        ConfigDS["usr/configs/popcs_ds_beta6_offline.yaml"]
    end
    
    subgraph "Training & Inference Runner"
        Runner["tasks/run.py"]
    end
    
    subgraph "Data Processing"
        BinScript["data_gen/tts/bin/binarize.py"]
        BinaryData["data/binary/popcs-pmf0"]
    end
    
    subgraph "Model Checkpoints"
        FS2Ckpt["checkpoints/popcs_fs2_pmf0_*"]
        DSCkpt["checkpoints/popcs_ds_beta6_offline_*"]
        Vocoder["checkpoints/0109_hifigan_bigpopcs_hop128"]
    end
    
    ConfigFS2 --> Runner
    ConfigDS --> Runner
    BinScript --> BinaryData
    BinaryData --> Runner
    
    Runner -- "Training FFT-Singer" --> FS2Ckpt
    Runner -- "Training DiffSinger" --> DSCkpt
    
    FS2Ckpt -- "Referenced by fs2_ckpt in config" --> ConfigDS
    
    FS2Ckpt -- "Inference" --> Runner
    DSCkpt -- "Inference" --> Runner
    Vocoder -- "Audio Generation" --> Runner
```

Sources: [docs/README-SVS-popcs.md]()

## Inference Process

Once trained, you can run inference with:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/popcs_ds_beta6_offline.yaml --exp_name popcs_ds_beta6_offline_pmf0_1230 --reset --infer
```

Pre-trained models are available for both components:
- FFT-Singer: https://github.com/MoonInTheRiver/DiffSinger/releases/download/pretrain-model/popcs_fs2_pmf0_1230.zip
- DiffSinger: https://github.com/MoonInTheRiver/DiffSinger/releases/download/pretrain-model/popcs_ds_beta6_offline_pmf0_1230.zip

Place these models in the `checkpoints` directory before inference.

The inference process follows this sequence:

```mermaid
graph LR
    Input["Test Input<br>(Text + F0)"] --> RunnerFS2["FFT-Singer Inference"]
    RunnerFS2 --> InitMel["Initial Mel-spectrogram"]
    InitMel --> RunnerDS["DiffSinger Inference<br>(Shallow Diffusion)"]
    RunnerDS --> RefinedMel["Refined Mel-spectrogram"]
    RefinedMel --> VocoderInfer["NSF-HifiGAN Vocoder"]
    VocoderInfer --> Audio["Singing Voice Audio"]
```

Sources: [docs/README-SVS-popcs.md:43-52]()

## Important Notes and Limitations

1. The PopCS SVS Pipeline assumes ground-truth F0 as pitch information, following approaches in previous singing synthesis works cited in the documentation.

2. If you want to conduct experiments on MIDI data instead of ground-truth F0:
   - Use an external F0 predictor (see [Opencpop Cascade Pipeline](#3.2))
   - Use a joint prediction approach with spectrograms (see [Opencpop End-to-End Pipeline](#3.3))

3. The provided HifiGAN vocoder replaces the original PWG version vocoder mentioned in the paper, as the original has been put into commercial use.

Sources: [docs/README-SVS-popcs.md:54-63]()

---

# Page: Opencpop Cascade Pipeline

# Opencpop Cascade Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-SVS-opencpop-cascade.md](docs/README-SVS-opencpop-cascade.md)
- [usr/configs/midi/cascade/opencs/ds60_rel.yaml](usr/configs/midi/cascade/opencs/ds60_rel.yaml)

</details>



## Purpose and Scope

This document details the Opencpop Cascade Pipeline, a system for singing voice synthesis (SVS) that utilizes MIDI input alongside text for generating high-quality singing voices. The pipeline is specifically designed to work with the Opencpop dataset and follows a cascaded approach where melody information is first processed to predict fundamental frequency (F0) and phoneme duration, followed by acoustic feature generation and refinement through diffusion models.

For information about the end-to-end version of the Opencpop pipeline that uses implicit F0 prediction, see [Opencpop End-to-End Pipeline](#3.3).

Sources: [docs/README-SVS-opencpop-cascade.md:6-13]()

## System Architecture

The Opencpop Cascade Pipeline follows a multi-stage process that transforms text and MIDI inputs into a singing voice output. The cascade approach separates the synthesis task into distinct steps, each handled by specialized models.

### Pipeline Overview

```mermaid
flowchart LR
    text["Text Input"] --> phoneEnc["PhonemeEncoder"]
    midi["MIDI Input"] --> phoneEnc
    
    subgraph MelodyFrontend["Melody Frontend"]
        phoneEnc --> F0Pred["F0 Prediction"]
        phoneEnc --> DurPred["Duration Prediction"]
    end
    
    subgraph FFTSinger["FFT-Singer (FastSpeech2)"]
        F0Pred --> fftModel["Feature Generation"]
        DurPred --> fftModel
    end
    
    subgraph DiffSinger["DiffSinger Diffusion"]
        fftModel --> diffProcess["Diffusion Refinement\n(K=60 steps)"]
    end
    
    diffProcess --> melSpec["Mel-spectrogram"]
    melSpec --> vocoder["NSF-HifiGAN\nVocoder"]
    vocoder --> audio["Singing Voice\nOutput"]
```

The pipeline consists of four main processing stages:
1. **Text and MIDI Processing**: Conversion of input text to phonemes and processing of MIDI notes
2. **Melody Frontend**: Prediction of F0 contour and phoneme durations based on phoneme and MIDI information
3. **FFT-Singer (FastSpeech2)**: Initial acoustic feature generation
4. **DiffSinger Diffusion**: Refinement of acoustic features through diffusion models to generate final mel-spectrograms
5. **Vocoder**: Conversion of mel-spectrograms to waveforms

Sources: [docs/README-SVS-opencpop-cascade.md:111-112]()

## Key Components

### MIDI and Phoneme Processing

The system accepts two primary inputs:
- **Text**: Lyrics that are converted to phoneme sequences
- **MIDI**: Note information including pitch and duration

Input can be provided in two formats:
1. **Word-level input**: Chinese characters with corresponding note sequences and durations
2. **Phoneme-level input**: Pre-processed phoneme sequences with associated note sequences, durations, and slur information

```
# Word-level input example
{
    'text': '小酒窝长睫毛AP是你最美的记号',
    'notes': 'C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4',
    'notes_duration': '0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340',
    'input_type': 'word'
}
```

Sources: [docs/README-SVS-opencpop-cascade.md:88-104]()

### Melody Frontend

The Melody Frontend is a critical component that bridges linguistic and musical information. It takes the phoneme and MIDI data to predict:

1. **F0 Contour**: The fundamental frequency trajectory for the singing voice, derived from the MIDI notes but with realistic variations
2. **Phoneme Durations**: The timing information for each phoneme, influenced by both linguistic and musical constraints

This component enables the system to generate natural-sounding singing by properly aligning the text with the musical score.

Sources: [docs/README-SVS-opencpop-cascade.md:111-112](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml:8-13]()

### FFT-Singer Model

FFT-Singer, an adaptation of FastSpeech2, serves as the initial acoustic model in the cascade. It takes the outputs from the Melody Frontend (F0 and duration) and generates preliminary acoustic features. The model must be pre-trained before the DiffSinger stage can be trained.

Key configuration parameters for the FFT-Singer include:
- Predictor layers: 5
- Dilation cycle length: 4
- Duration predictor layers: 5
- Relative positional encoding: enabled

Sources: [docs/README-SVS-opencpop-cascade.md:57-60](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml:22-33]()

### DiffSinger Diffusion Model

The DiffSinger component refines the acoustic features from FFT-Singer through a diffusion-based process. The diffusion model progressively denoises random noise guided by the conditioning information from FFT-Singer to generate high-quality mel-spectrograms.

```mermaid
flowchart TB
    subgraph "DiffSinger Refinement Process"
        fftFeatures["FFT-Singer Features"] --> condInfo["Conditioning Information"]
        
        subgraph "Forward Diffusion (Training)"
            target["Target Mel-spectrogram"] --> noiseAdd["Add Noise (t steps)"]
            noiseAdd --> modelTrain["Train Noise Predictor"]
        end
        
        subgraph "Reverse Diffusion (Inference)"
            randNoise["Random Noise"] --> step1["Step 1"]
            step1 --> step2["..."]
            step2 --> stepK["Step K (K=60)"]
            stepK --> outputMel["Output Mel-spectrogram"]
        end
        
        condInfo --> modelTrain
        condInfo --> randNoise
    end
```

Key configuration parameters:
- K-step: 60 (number of diffusion steps during inference)
- No Gaussian start (`gaussian_start: false`)
- Predictor gradient factor: 0.1

Sources: [usr/configs/midi/cascade/opencs/ds60_rel.yaml:26-33]()

### NSF-HifiGAN Vocoder

The final component is the NSF-HifiGAN vocoder, which converts the generated mel-spectrograms into waveforms. This vocoder is specially designed for singing voice synthesis with Neural Source-Filter (NSF) mechanisms that improve the quality of the synthesized singing voice.

The vocoder is pre-trained on approximately 70 hours of singing data and can be considered a universal singing vocoder, though performance may vary when applied to out-of-domain datasets like Opencpop.

Sources: [docs/README-SVS-opencpop-cascade.md:26-33](), [docs/README-SVS-opencpop-cascade.md:108-109]()

## Training and Inference

### Training Process

The training process for the Opencpop Cascade Pipeline occurs in two sequential stages:

1. **FFT-Singer Training**:
   ```bash
   python tasks/run.py --config usr/configs/midi/cascade/opencs/aux_rel.yaml --exp_name MY_FS_EXP_NAME --reset
   ```

2. **DiffSinger Training** (after FFT-Singer is trained):
   ```bash
   python tasks/run.py --config usr/configs/midi/cascade/opencs/ds60_rel.yaml --exp_name MY_DS_EXP_NAME --reset
   ```

The DiffSinger configuration file must reference the trained FFT-Singer checkpoint:
```yaml
fs2_ckpt: 'checkpoints/0302_opencpop_fs_midi/model_ckpt_steps_160000.ckpt'
```

Sources: [docs/README-SVS-opencpop-cascade.md:56-68]()

### Inference Methods

The Opencpop Cascade Pipeline supports two inference methods:

1. **Inference from packed test set**:
   ```bash
   python tasks/run.py --config usr/configs/midi/cascade/opencs/ds60_rel.yaml --exp_name MY_DS_EXP_NAME --reset --infer
   ```
   Results are saved in `./checkpoints/MY_DS_EXP_NAME/generated_` directory.

2. **Inference from raw inputs**:
   ```bash
   python inference/svs/ds_cascade.py --config usr/configs/midi/cascade/opencs/ds60_rel.yaml --exp_name MY_DS_EXP_NAME
   ```
   Results are saved in `./infer_out` directory.

This second method is more flexible, allowing for direct input of text and MIDI information.

Sources: [docs/README-SVS-opencpop-cascade.md:70-106]()

## Data Preparation

Before training or inference, the Opencpop dataset must be properly prepared:

1. **Dataset acquisition**: Obtain the Opencpop dataset following the official instructions
2. **Dataset linking**: Create a symbolic link to the dataset folder: `ln -s /xxx/opencpop data/raw/`
3. **Dataset binarization**: Process the raw data into binary format suitable for training
   ```bash
   python data_gen/tts/bin/binarize.py --config usr/configs/midi/cascade/opencs/aux_rel.yaml
   ```

This process generates the binary data directory `data/binary/opencpop-midi-dp` that is referenced in the configuration files.

Sources: [docs/README-SVS-opencpop-cascade.md:14-24]()

## Code Implementation Structure

```mermaid
flowchart TD
    subgraph "Configuration Files"
        baseConfig["Base Configs\nusr/configs/popcs_ds_beta6.yaml\nusr/configs/midi/cascade/opencs/opencpop_statis.yaml"]
        dsConfig["DiffSinger Config\nusr/configs/midi/cascade/opencs/ds60_rel.yaml"]
        fsConfig["FFT-Singer Config\nusr/configs/midi/cascade/opencs/aux_rel.yaml"]
    end
    
    subgraph "Task Implementation"
        taskClass["DiffSingerMIDITask\nusr.diffsinger_task"]
    end
    
    subgraph "Data Processing"
        binarizer["OpencpopBinarizer\ndata_gen.singing.binarize"]
        dataDir["Binary Data Directory\ndata/binary/opencpop-midi-dp"]
    end
    
    subgraph "Inference"
        infer["ds_cascade.py\ninference/svs/ds_cascade.py"]
        taskRun["run.py\ntasks/run.py"]
    end
    
    baseConfig --> dsConfig
    fsConfig --> taskRun
    dsConfig --> taskRun
    dsConfig --> infer
    binarizer --> dataDir
    taskClass --> taskRun
    dataDir --> taskRun
```

The implementation is structured around configuration files, task definition classes, data processing components, and inference scripts. The configuration files define the model parameters and training settings, while the task class implements the specific methods needed for the DiffSinger MIDI task.

Sources: [usr/configs/midi/cascade/opencs/ds60_rel.yaml:1-33]()

## Known Limitations

1. **Vocoder domain mismatch**: The pre-trained HifiGAN-Singing vocoder was trained on different datasets, which may cause audio quality degradation when applied to the Opencpop dataset (out-of-domain speaker).

2. **Two-stage process**: The cascade approach requires training two separate models (FFT-Singer and DiffSinger), increasing complexity and training time compared to end-to-end approaches.

3. **MIDI dependency**: This pipeline relies on MIDI input for F0 and duration information, which may limit its applicability in scenarios where MIDI data is not available.

Sources: [docs/README-SVS-opencpop-cascade.md:108-113]()

---

# Page: Opencpop End-to-End Pipeline

# Opencpop End-to-End Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-SVS-opencpop-e2e.md](docs/README-SVS-opencpop-e2e.md)
- [inference/svs/ds_e2e.py](inference/svs/ds_e2e.py)

</details>



## Purpose and Scope

This document covers the End-to-End (E2E) pipeline for singing voice synthesis using the Opencpop dataset. The E2E approach represents a significant improvement over the cascade approach by abandoning explicit F0 (fundamental frequency) prediction and allowing the generative model to implicitly learn pitch dynamics. This results in more natural-sounding pitch variations and a simplified overall pipeline architecture.

For information about the cascade approach using Opencpop, see [Opencpop Cascade Pipeline](#3.2). For details on the underlying diffusion model that powers this system, see [Gaussian Diffusion Model](#2.1).

## Architecture Overview

The Opencpop End-to-End Pipeline integrates MIDI information directly into the DiffSinger model, which handles both acoustic feature generation and implicit F0 prediction in a unified process.

```mermaid
graph TD
    subgraph "Input Processing"
        Text["Text Input"] --> Phonemes["Phoneme Encoder"]
        MIDI["MIDI Input<br>(notes, durations, slurs)"] --> MIDIEncoding["MIDI Encoding"]
    end

    subgraph "DiffSingerE2EInfer"
        Phonemes --> GaussianDiffusion["GaussianDiffusion Model"]
        MIDIEncoding --> GaussianDiffusion
        GaussianDiffusion --> MelSpectrogram["Generated Mel-spectrogram"]
        
        subgraph "Diffusion Process"
            RandomNoise["Random Noise"] --> DenoiseFn["denoise_fn<br>(DIFF_DECODERS)"]
            DenoiseFn --> ReverseProcess["Reverse Diffusion<br>(K_step iterations)"]
            ReverseProcess --> OutputMel["Output Mel"]
        end
    end
    
    subgraph "Optional F0 Processing"
        MelSpectrogram --> PitchExtractor["PitchExtractor (PE)<br>(Optional)"]--> F0["F0 Prediction"]
    end

    subgraph "Vocoder"
        MelSpectrogram --> HifiGAN["HifiGAN Vocoder"]
        F0 -.-> HifiGAN
        HifiGAN --> Audio["Singing Voice Output"]
    end
```

Sources: [inference/svs/ds_e2e.py:13-47](), [docs/README-SVS-opencpop-e2e.md:7-11]()

## Key Components

### 1. DiffSingerE2EInfer

The `DiffSingerE2EInfer` class is the main inference system for the E2E pipeline. It inherits from `BaseSVSInfer` and uses a Gaussian Diffusion model to generate mel-spectrograms from text and MIDI inputs.

```mermaid
classDiagram
    class BaseSVSInfer {
        <<abstract>>
        +build_model()
        +forward_model()
        +input_to_batch()
        +run_vocoder()
    }
    
    class DiffSingerE2EInfer {
        +build_model()
        +forward_model()
        -pe: PitchExtractor
    }
    
    class GaussianDiffusion {
        +phone_encoder
        +denoise_fn
        +timesteps
        +K_step
        +forward()
    }
    
    BaseSVSInfer <|-- DiffSingerE2EInfer
    DiffSingerE2EInfer --> GaussianDiffusion : uses
    DiffSingerE2EInfer --> PitchExtractor : uses (optional)
```

Sources: [inference/svs/ds_e2e.py:13-47]()

### 2. Gaussian Diffusion Model

The E2E pipeline uses a Gaussian Diffusion model that handles both acoustic feature generation and implicit pitch modeling. The model is constructed with:

- Phoneme encoder for text processing
- MIDI information for timing and pitch guidance
- Diffusion decoder for generating mel-spectrograms
- Parameters for controlling the diffusion process

Sources: [inference/svs/ds_e2e.py:15-22]()

### 3. Optional Pitch Extractor

The pipeline includes an optional Pitch Extractor that can explicitly predict F0 from the generated mel-spectrogram. This component is used only if `pe_enable` is set to `True` in the configuration.

Sources: [inference/svs/ds_e2e.py:26-29](), [inference/svs/ds_e2e.py:41-44]()

## Data Preparation

### Dataset Requirements

The Opencpop End-to-End Pipeline is designed to work with the Opencpop dataset, which must be acquired by following the official instructions at the Opencpop website.

### Preprocessing Steps

1. Link the raw Opencpop dataset to the expected location:
   ```
   ln -s /xxx/opencpop data/raw/
   ```

2. Run the binarization script to prepare the dataset for training:
   ```
   export PYTHONPATH=.
   CUDA_VISIBLE_DEVICES=0 python data_gen/tts/bin/binarize.py --config usr/configs/midi/cascade/opencs/aux_rel.yaml
   ```

3. The binarized dataset will be generated at `data/binary/opencpop-midi-dp`

Sources: [docs/README-SVS-opencpop-e2e.md:14-30]()

### Vocoder Preparation

The pipeline uses a pre-trained HifiGAN-Singing vocoder that's specially designed for singing voice synthesis with NSF (Neural Source-Filter) mechanism:

1. Download the pre-trained vocoder and its pendant
2. Extract them into the `checkpoints` directory
3. Ensure the vocoder model path structure follows:
   ```
   checkpoints/0109_hifigan_bigpopcs_hop128/
   ├── model_ckpt_steps_1512000.ckpt
   └── config.yaml
   ```

Sources: [docs/README-SVS-opencpop-e2e.md:32-40]()

## Training Process

### Configuration

The E2E pipeline uses a specific configuration file for training:
```
usr/configs/midi/e2e/opencpop/ds100_adj_rel.yaml
```

This configuration specifies the model architecture, training parameters, and dataset settings. Key differences from the cascade approach include:

- No explicit F0 prediction module
- Increased receptive field in the denoise network
- Modified linguistic encoder for improved robustness

Sources: [docs/README-SVS-opencpop-e2e.md:61-64]()

### Training Command

To train the model:
```
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/midi/e2e/opencpop/ds100_adj_rel.yaml --exp_name YOUR_EXPERIMENT_NAME --reset
```

The trained model will be saved in the `checkpoints/YOUR_EXPERIMENT_NAME` directory.

Sources: [docs/README-SVS-opencpop-e2e.md:61-64]()

## Inference Process

The E2E pipeline supports two inference modes:

### 1. Inference from Packed Test Set

Run inference on the pre-packed test dataset:
```
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/midi/e2e/opencpop/ds100_adj_rel.yaml --exp_name YOUR_EXPERIMENT_NAME --reset --infer
```

Results will be saved in `./checkpoints/YOUR_EXPERIMENT_NAME/generated_` by default.

Sources: [docs/README-SVS-opencpop-e2e.md:66-70]()

### 2. Inference from Raw Inputs

For generating singing voice from custom inputs:
```
python inference/svs/ds_e2e.py --config usr/configs/midi/e2e/opencpop/ds100_adj_rel.yaml --exp_name YOUR_EXPERIMENT_NAME
```

The inference system accepts two types of inputs:

#### Word-level Input Format
```python
inp = {
    'text': '小酒窝长睫毛AP是你最美的记号',
    'notes': 'C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4',
    'notes_duration': '0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340',
    'input_type': 'word'
}
```

#### Phoneme-level Input Format
```python
inp = {
    'text': '小酒窝长睫毛AP是你最美的记号',
    'ph_seq': 'x iao j iu w o ch ang ang j ie ie m ao AP sh i n i z ui m ei d e j i h ao',
    'note_seq': 'C#4/Db4 C#4/Db4 F#4/Gb4 F#4/Gb4 G#4/Ab4 G#4/Ab4 A#4/Bb4 A#4/Bb4 F#4/Gb4 F#4/Gb4 F#4/Gb4 C#4/Db4 C#4/Db4 C#4/Db4 rest C#4/Db4 C#4/Db4 A#4/Bb4 A#4/Bb4 G#4/Ab4 G#4/Ab4 A#4/Bb4 A#4/Bb4 G#4/Ab4 G#4/Ab4 F4 F4 C#4/Db4 C#4/Db4',
    'note_dur_seq': '0.407140 0.407140 0.376190 0.376190 0.242180 0.242180 0.509550 0.509550 0.183420 0.315400 0.315400 0.235020 0.361660 0.361660 0.223070 0.377270 0.377270 0.340550 0.340550 0.299620 0.299620 0.344510 0.344510 0.283770 0.283770 0.323390 0.323390 0.360340 0.360340',
    'is_slur_seq': '0 0 0 0 0 0 0 0 1 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0',
    'input_type': 'phoneme'
}
```

The inference results are saved in `./infer_out` by default.

Sources: [inference/svs/ds_e2e.py:49-67](), [docs/README-SVS-opencpop-e2e.md:79-101]()

## Internal Inference Pipeline

The inference pipeline follows these steps:

1. Convert input text and MIDI data to model-compatible format
2. Pass the processed tokens through the Gaussian Diffusion model
3. Generate mel-spectrogram through the diffusion process
4. Optionally predict F0 from the generated mel-spectrogram
5. Pass the mel-spectrogram (and F0 if available) to the vocoder
6. Generate the final audio waveform

```mermaid
sequenceDiagram
    participant User
    participant DiffSingerE2EInfer
    participant GaussianDiffusion
    participant PitchExtractor
    participant Vocoder

    User->>DiffSingerE2EInfer: Text, Notes, Durations, Slurs
    DiffSingerE2EInfer->>DiffSingerE2EInfer: input_to_batch()
    DiffSingerE2EInfer->>GaussianDiffusion: Forward(txt_tokens, pitch_midi, midi_dur, is_slur)
    GaussianDiffusion->>GaussianDiffusion: Run diffusion process
    GaussianDiffusion->>DiffSingerE2EInfer: Return mel_out
    
    alt PE enabled
        DiffSingerE2EInfer->>PitchExtractor: Extract F0 from mel_out
        PitchExtractor->>DiffSingerE2EInfer: Return f0_denorm_pred
    else PE disabled
        DiffSingerE2EInfer->>DiffSingerE2EInfer: Use f0_denorm from diffusion model
    end
    
    DiffSingerE2EInfer->>Vocoder: Run vocoder with mel_out and f0
    Vocoder->>DiffSingerE2EInfer: Return wav_out
    DiffSingerE2EInfer->>User: Return audio waveform
```

Sources: [inference/svs/ds_e2e.py:32-47]()

## Comparison with Cascade Pipeline

| Feature | End-to-End Pipeline | Cascade Pipeline |
|---------|---------------------|------------------|
| Architecture | Single unified model | Two-stage model with separate melody frontend |
| F0 Prediction | Implicit within diffusion model | Explicit prediction in melody frontend |
| Pipeline Complexity | Simpler, fewer components | More complex with multiple stages |
| Pitch Naturalness | More natural pitch dynamics | May have less natural pitch transitions |
| Training Process | Single end-to-end training | Separate training for different components |
| Input Requirements | Same as cascade (text + MIDI) | Same as E2E (text + MIDI) |

The main advantage of the E2E pipeline is that it allows the generative model to capture the dynamic nature of the F0 curve rather than constraining it with explicit predictions, resulting in more natural-sounding pitch variations.

Sources: [docs/README-SVS-opencpop-e2e.md:7-11]()

## Known Issues and Limitations

1. **Vocoder Domain Mismatch**: The HifiGAN-Singing vocoder is trained on a different dataset than Opencpop, which may cause some deterioration in audio quality. Fine-tuning the vocoder on Opencpop data could improve results.

2. **Duration Prediction**: The E2E model still uses a melody frontend to predict phoneme duration, even though F0 is implicitly generated.

Sources: [docs/README-SVS-opencpop-e2e.md:102-106]()

---

# Page: PNDM Acceleration for SVS

# PNDM Acceleration for SVS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-SVS-opencpop-pndm.md](docs/README-SVS-opencpop-pndm.md)
- [usr/configs/midi/e2e/opencpop/ds1000.yaml](usr/configs/midi/e2e/opencpop/ds1000.yaml)

</details>



## Purpose and Scope

This page explains the Pseudo Numerical Methods (PNDM) acceleration technique implemented in DiffSinger for Singing Voice Synthesis (SVS). PNDM significantly reduces inference time by decreasing the number of required diffusion steps while maintaining output quality. For information about PNDM in Text-to-Speech applications, see [PNDM Acceleration for TTS](#4.2).

## Overview of PNDM in DiffSinger

PNDM is an acceleration technique that applies numerical solver methods to diffusion models. In the DiffSinger implementation, it allows the system to generate high-quality singing voice with significantly fewer diffusion steps during inference compared to training.

The standard implementation uses the following settings:
- Training diffusion steps: 1000
- Default PNDM speedup factor: 40
- Resulting inference steps: 25 (1000/40)

```mermaid
graph TD
    subgraph "PNDM Framework in DiffSinger SVS"
        TrainingProcess["Training Process<br>1000 Steps"]
        InferenceProcess["Inference Process<br>25 Steps (with PNDM)"]
        SpeedupFactor["Speedup Factor<br>Default = 40"]
        
        TrainingProcess -- "Knowledge Transfer" --> InferenceProcess
        SpeedupFactor -- "Controls" --> InferenceProcess
    end
```

Sources: [docs/README-SVS-opencpop-pndm.md:8-12](), [usr/configs/midi/e2e/opencpop/ds1000.yaml:23-29]()

## Technical Implementation

PNDM works by using higher-order numerical solvers that allow the model to take larger steps in the reverse diffusion process. The implementation in DiffSinger applies these techniques specifically to SVS generation.

### Configuration Parameters

The implementation uses several key parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `timesteps` | 1000 | Total number of diffusion steps used in training |
| `K_step` | 1000 | Maximum diffusion steps parameter |
| `pndm_speedup` | 40 | Default acceleration factor |
| `max_beta` | 0.02 | Maximum noise schedule parameter |
| `gaussian_start` | True | Indicates Gaussian noise initialization |

Sources: [usr/configs/midi/e2e/opencpop/ds1000.yaml:23-29]()

### PNDM in the Diffusion Process

```mermaid
graph LR
    subgraph "Standard Diffusion"
        Noise1["Random Noise"] --> S1["Step 1"] --> S2["Step 2"] --> S3["..."] --> S1000["Step 1000"] --> Mel1["Mel-spectrogram"]
    end
    
    subgraph "PNDM-Accelerated Diffusion"
        Noise2["Random Noise"] --> P1["PNDM Step 1"] --> P2["PNDM Step 2"] --> P3["..."] --> P25["PNDM Step 25"] --> Mel2["Mel-spectrogram"]
        
        PNDM_Solver["PNDM Numerical Solver"] --> P1
        PNDM_Solver --> P2
        PNDM_Solver --> P3
        PNDM_Solver --> P25
    end
```

Sources: [docs/README-SVS-opencpop-pndm.md:8-15](), [usr/configs/midi/e2e/opencpop/ds1000.yaml:23-29]()

## Usage and Configuration

Users can control the PNDM speedup factor to balance inference speed against output quality. Typically, higher speedup factors result in faster inference but may slightly reduce quality, while lower speedup factors yield higher quality at the cost of more computation time.

### Configuring PNDM Speedup

The speedup factor can be adjusted by adding the following argument to experiment scripts:

```
--hparams="pndm_speedup=X"
```

Where X can be:
- 40 (default, 25 inference steps)
- 20 (50 inference steps)
- 10 (100 inference steps)
- Or other values depending on the desired speed/quality trade-off

Sources: [docs/README-SVS-opencpop-pndm.md:14-15]()

### Integration with DiffSinger E2E Model

```mermaid
graph TD
    subgraph "DiffSinger E2E SVS with PNDM"
        Input["Input (Text, MIDI)"] --> TextProcess["Text Processing"]
        TextProcess --> Phonemes["Phoneme Encoding"]
        Phonemes --> DiffSingerE2E["DiffSingerE2E Model"]
        
        subgraph "Diffusion Process"
            NoiseSchedule["Noise Schedule<br>timesteps=1000"]
            PNDMConfig["PNDM Configuration<br>pndm_speedup=40"]
            DenoiseNetwork["Denoising Network"]
            
            NoiseSchedule --> DenoiseNetwork
            PNDMConfig --> ReverseProcess["PNDM Reverse Process<br>(25 steps)"]
            DenoiseNetwork --> ReverseProcess
        end
        
        DiffSingerE2E --> Diffusion Process
        ReverseProcess --> OutputMel["Generated Mel-spectrogram"]
        OutputMel --> Vocoder["HifiGAN Vocoder"]
        Vocoder --> Audio["Singing Voice Audio"]
    end
```

Sources: [usr/configs/midi/e2e/opencpop/ds1000.yaml:20-29](), [docs/README-SVS-opencpop-pndm.md:19-27]()

## Performance Implications

PNDM acceleration provides significant performance benefits:

1. **Inference Speed**: Reduces inference time by approximately 40x with the default configuration
2. **Resource Efficiency**: Lowers computational requirements during inference
3. **Quality Preservation**: Maintains high-quality output despite fewer steps
4. **Deployment Flexibility**: Makes real-time or near-real-time applications more viable

The default configuration (40x speedup) provides a good balance between quality and speed for most applications, but users can adjust the speedup factor based on their specific requirements.

Sources: [docs/README-SVS-opencpop-pndm.md:6-15]()

## Implementation Notes

- PNDM was contributed to the DiffSinger project by @luping-liu
- It is primarily used in the end-to-end (E2E) SVS pipeline with the Opencpop dataset
- It works with models that use implicit F0 prediction (where the F0 curve is predicted together with the mel-spectrogram)

Sources: [docs/README-SVS-opencpop-pndm.md:17](), [docs/README-SVS-opencpop-pndm.md:112]()

---

# Page: Text-to-Speech (TTS) Pipelines

# Text-to-Speech (TTS) Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README-TTS.md](docs/README-TTS.md)
- [inference/svs/ds_cascade.py](inference/svs/ds_cascade.py)

</details>



## Purpose and Scope

This document provides a detailed overview of the Text-to-Speech (TTS) pipelines in the DiffSinger repository, focusing on the DiffSpeech system. It explains the architecture, components, and workflow of the TTS implementation, which converts text input into natural-sounding speech using diffusion-based models. For information about Singing Voice Synthesis (SVS) pipelines, see [Singing Voice Synthesis (SVS) Pipelines](#3).

## Overview of DiffSpeech

DiffSpeech is the TTS implementation in the DiffSinger repository that applies shallow diffusion mechanisms to speech synthesis. It builds upon FastSpeech 2 as a base model and uses Gaussian Diffusion for refinement of acoustic features.

```mermaid
graph TD
    subgraph "DiffSpeech TTS Pipeline"
        Text["Input Text"] --> Phonemes["Phoneme Encoding"]
        Phonemes --> F0Pred["F0 Prediction<br>(Pitch)"]
        Phonemes --> FS2["FastSpeech 2<br>(Initial Features)"]
        F0Pred --> DiffMel["Mel-spectrogram<br>Generation with<br>Diffusion Model"]
        FS2 --> DiffMel
        DiffMel --> Vocoder["HifiGAN<br>Vocoder"]
        Vocoder --> Wav["Speech<br>Waveform"]
    end
```

Sources: [README.md:54-56]()

## Pipeline Components and Data Flow

The DiffSpeech pipeline consists of several key components that process data in sequence:

```mermaid
graph LR
    subgraph "Input Processing"
        Text["Text Input"] --> PhoneEncoder["Phoneme Encoder"]
        PhoneEncoder --> F0Predictor["F0 Predictor<br>(Explicit Pitch Model)"]
    end
    
    subgraph "Acoustic Model Generation"
        PhoneEncoder --> FastSpeech2["FastSpeech 2<br>(Base Model)"]
        F0Predictor --> ShallowDiffusion["GaussianDiffusion<br>(Shallow Diffusion)"]
        FastSpeech2 --> InitialMel["Initial<br>Mel-spectrogram"]
        InitialMel --> ShallowDiffusion
        ShallowDiffusion --> RefinedMel["Refined<br>Mel-spectrogram"]
    end
    
    subgraph "Waveform Synthesis"
        RefinedMel --> HifiGAN["HifiGAN<br>Vocoder"]
        HifiGAN --> WavOutput["Speech<br>Waveform"]
    end
```

Sources: [README.md:54-56](), [docs/README-TTS.md:28-36]()

### Key Components

1. **Phoneme Encoder**: Converts input text into phonetic representations
2. **F0 Predictor**: Explicitly predicts pitch contours from text
3. **FastSpeech 2**: Generates initial mel-spectrograms from phonemes and pitch
4. **Gaussian Diffusion**: Refines the mel-spectrograms using shallow diffusion
5. **HifiGAN Vocoder**: Converts mel-spectrograms to waveforms

Sources: [README.md:54-56](), [docs/README-TTS.md:25-26]()

## Shallow Diffusion Mechanism

The defining feature of DiffSpeech is its use of shallow diffusion, which starts the diffusion process from an intermediate step rather than from pure noise.

```mermaid
graph TD
    subgraph "Shallow Diffusion Process"
        FS2Out["FastSpeech 2<br>Mel-spectrogram"] --> ShallowStart["Start from step K<br>rather than pure noise"]
        ShallowStart --> ReverseProcess["Reverse Diffusion<br>Process (K steps)"]
        ReverseProcess --> RefinedMel["Refined<br>Mel-spectrogram"]
    end
    
    subgraph "Standard vs. Shallow Diffusion"
        StandardDiff["Standard Diffusion:<br>T steps from pure noise"]
        ShallowDiff["Shallow Diffusion:<br>K steps from FS2 output<br>(K < T)"]
    end
```

Sources: [README.md:54-56]()

## Code Structure and Implementation

The DiffSpeech implementation leverages multiple components across the codebase:

```mermaid
graph TD
    subgraph "Code Architecture"
        TaskRunner["tasks/run.py<br>(Main Entry Point)"] --> Training["Training Loop"]
        TaskRunner --> Inference["Inference Process"]
        
        Training --> GaussianDiffusion["usr/diff/shallow_diffusion_tts.py<br>GaussianDiffusion"]
        Inference --> GaussianDiffusion
        
        GaussianDiffusion --> DiffDecoders["usr/diffsinger_task.py<br>DIFF_DECODERS"]
        GaussianDiffusion --> FS2Model["modules/tts/fs2.py<br>FastSpeech2"]
    end
```

Sources: [inference/svs/ds_cascade.py:10-36]()

### GaussianDiffusion Configuration

The GaussianDiffusion model accepts several key parameters that control the diffusion process:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `timesteps` | Total number of diffusion steps | 1000 |
| `K_step` | Starting step for shallow diffusion | 150 |
| `diff_loss_type` | Loss function type | L1 |
| `spec_min` | Minimum spectrogram value | -12 |
| `spec_max` | Maximum spectrogram value | 2 |
| `diff_decoder_type` | Neural network architecture for denoising | wavenet |

Sources: [inference/svs/ds_cascade.py:12-19]()

## Training Process

The training process for DiffSpeech involves two main stages:

1. **FastSpeech 2 Training**: First, a FastSpeech 2 model is trained to predict initial mel-spectrograms
2. **Diffusion Model Training**: Then, the diffusion model is trained to refine these mel-spectrograms

```mermaid
graph TD
    subgraph "Training Pipeline"
        FS2Training["FastSpeech 2 Training<br>(predict initial mel-spectrograms)"] --> DiffTraining["Diffusion Model Training<br>(refine mel-spectrograms)"]
        
        subgraph "FastSpeech 2 Training"
            FS2Data["LJSpeech Dataset<br>with MFA Durations"] --> FS2Loss["FastSpeech 2<br>Training Loss"]
        end
        
        subgraph "Diffusion Training"
            FS2Output["FastSpeech 2 Output"] --> DiffInput["Diffusion Model Input"]
            GroundTruth["Ground Truth Mel"] --> NoisyTargets["Add Noise Schedule"]
            NoisyTargets --> DiffLoss["Diffusion Loss<br>(predict added noise)"]
        end
    end
```

Sources: [docs/README-TTS.md:30-36]()

## Inference Process

During inference, the TTS pipeline:

1. Converts input text to phonemes
2. Predicts pitch (F0) from the phonemes
3. Generates initial mel-spectrograms using FastSpeech 2
4. Refines the mel-spectrograms using shallow diffusion
5. Synthesizes the waveform using HifiGAN

```mermaid
graph TD
    subgraph "Inference Pipeline"
        TextInput["Input Text"] --> Phonemization["Text-to-Phoneme<br>Conversion"]
        Phonemization --> FS2Inference["FastSpeech 2<br>Inference"]
        FS2Inference --> MelPred["Initial<br>Mel-prediction"]
        MelPred --> ShallowDiff["Shallow Diffusion<br>(Start from K_step)"]
        ShallowDiff --> DenoisedMel["Refined<br>Mel-spectrogram"]
        DenoisedMel --> Vocoder["HifiGAN<br>Vocoder"]
        Vocoder --> OutputWav["Output<br>WAV File"]
    end
```

Sources: [docs/README-TTS.md:42-45]()

## Performance Comparison

The DiffSpeech system produces higher-quality mel-spectrograms compared to FastSpeech 2 alone, as visualized in the documentation. These improvements result in more natural-sounding speech with better prosody and clarity.

## Acceleration Methods

While the basic DiffSpeech implementation uses shallow diffusion for acceleration, there is also a version that leverages PLMS (Pseudo Linear Multi-Step) methods from the PNDM (Pseudo Numerical Methods for Diffusion Models) approach for further speed improvements. For more details on PNDM acceleration for TTS, see [PNDM Acceleration for TTS](#4.2).

Sources: [README.md:62]()

## Example Usage

To train and use DiffSpeech:

1. First train or download a pre-trained FastSpeech 2 model
2. Train the diffusion model using the FastSpeech 2 checkpoint
3. Run inference using the trained models

The example commands are provided in the repository documentation.

Sources: [docs/README-TTS.md:30-45]()

---

# Page: DiffSpeech Implementation

# DiffSpeech Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-TTS.md](docs/README-TTS.md)
- [inference/svs/ds_cascade.py](inference/svs/ds_cascade.py)
- [usr/diff/shallow_diffusion_tts.py](usr/diff/shallow_diffusion_tts.py)

</details>



This document provides a technical explanation of the DiffSpeech implementation, which is the Text-to-Speech (TTS) component in the DiffSinger repository. DiffSpeech applies the shallow diffusion mechanism to generate high-quality speech by refining mel-spectrograms produced by a base FastSpeech2 model.

For information about the Singing Voice Synthesis (SVS) components, see [Singing Voice Synthesis (SVS) Pipelines](#3).

## System Architecture

DiffSpeech employs a two-stage approach for text-to-speech synthesis:

1. A FastSpeech2 model first converts text into an initial mel-spectrogram
2. A diffusion model refines this mel-spectrogram through a controlled noise-prediction process
3. The refined mel-spectrogram is converted to audio using a HifiGAN vocoder

The architecture diagram below shows the main components and data flow:

```mermaid
graph TD
    subgraph "DiffSpeech System"
        Text["Input Text"] --> Phonemes["phone_encoder"]
        Phonemes --> FS2["fs2 (FastSpeech2)"]
        FS2 --> CondInfo["decoder_inp (conditioning)"]
        
        subgraph "Forward Path (Training)"
            RealMel["ref_mels (ground truth)"] --> NormMel["norm_spec()"]
            NormMel --> AddNoise["q_sample()"]
            AddNoise --> NoisyMel["noisy mel-spectrogram"]
            NoisyMel --> DenoiseFn["denoise_fn"]
            CondInfo --> DenoiseFn
            DenoiseFn --> PredNoise["predicted noise"]
            PredNoise --> Loss["p_losses()"]
        end
        
        subgraph "Inference Path"
            FS2 --> InitMel["fs2_mels (initial mel)"]
            InitMel --> NormFS2["norm_spec()"]
            NormFS2 --> AddNoiseInf["q_sample(t=K_step-1)"]
            AddNoiseInf --> StartPoint["starting point for denoising"]
            StartPoint --> Denoising["p_sample() or p_sample_plms()"]
            CondInfo --> Denoising
            Denoising --> FinalMel["mel_out (refined mel)"]
            FinalMel --> Vocoder["HifiGAN Vocoder"]
            Vocoder --> Audio["Output Audio"]
        end
    end
```

Sources: [usr/diff/shallow_diffusion_tts.py:71-289](), [docs/README-TTS.md:7-20]()

## Gaussian Diffusion Implementation

The core of DiffSpeech is the `GaussianDiffusion` class, which implements a diffusion-based probabilistic model for refining mel-spectrograms.

### Class Structure

```mermaid
classDiagram
    class GaussianDiffusion {
        +fs2: FastSpeech2
        +denoise_fn: Module
        +num_timesteps: int
        +K_step: int
        +loss_type: str
        +mel_bins: int
        +noise_list: deque
        
        +q_sample(x_start, t, noise)
        +p_losses(x_start, t, cond, noise)
        +p_sample(x, t, cond)
        +p_sample_plms(x, t, interval, cond)
        +forward(txt_tokens, mel2ph, spk_embed, ...)
        +norm_spec(x)
        +denorm_spec(x)
    }
```

The `GaussianDiffusion` constructor initializes:
- A FastSpeech2 model for initial mel generation and conditioning
- Noise schedule parameters (`betas`, `alphas_cumprod`, etc.)
- Diffusion timesteps and loss type
- Normalization parameters for mel-spectrograms

Sources: [usr/diff/shallow_diffusion_tts.py:71-127]()

## Diffusion Process

The diffusion process in DiffSpeech involves two key phases:

### Forward Diffusion (Training)

During training, DiffSpeech:

1. Uses FastSpeech2 to extract conditioning information from input text
2. Randomly selects a noise level timestep `t`
3. Adds noise to ground truth mel-spectrograms using the `q_sample` method
4. Predicts the added noise using the `denoise_fn` neural network
5. Calculates the loss between predicted and actual noise using `p_losses`

```mermaid
sequenceDiagram
    participant Input
    participant GaussianDiffusion
    participant FastSpeech2 as "fs2 (FastSpeech2)"
    participant DenoiseNetwork as "denoise_fn"
    
    Input->>GaussianDiffusion: txt_tokens, ref_mels, etc.
    GaussianDiffusion->>FastSpeech2: txt_tokens, mel2ph, etc.
    FastSpeech2->>GaussianDiffusion: decoder_inp (conditioning)
    Note over GaussianDiffusion: t = random(0, K_step)
    GaussianDiffusion->>GaussianDiffusion: norm_spec(ref_mels)
    GaussianDiffusion->>GaussianDiffusion: q_sample(ref_mels, t)
    GaussianDiffusion->>DenoiseNetwork: noisy_mels, t, conditioning
    DenoiseNetwork->>GaussianDiffusion: predicted_noise
    GaussianDiffusion->>GaussianDiffusion: p_losses(ref_mels, t, cond)
```

The forward diffusion process gradually adds noise to a clean mel-spectrogram according to the formula:
```
q(x_t | x_0) = sqrt(alphas_cumprod) * x_0 + sqrt(1 - alphas_cumprod) * noise
```

Sources: [usr/diff/shallow_diffusion_tts.py:234-247](), [usr/diff/shallow_diffusion_tts.py:206-211]()

### Reverse Diffusion (Inference)

During inference, DiffSpeech:

1. Generates an initial mel-spectrogram using FastSpeech2
2. Adds noise corresponding to timestep `K_step-1` to get a starting point
3. Iteratively denoises this representation using either standard sampling (`p_sample`) or accelerated sampling (`p_sample_plms`)
4. Converts the final denoised mel-spectrogram to audio using a vocoder

```mermaid
sequenceDiagram
    participant Input
    participant GaussianDiffusion
    participant FastSpeech2 as "fs2 (FastSpeech2)"
    participant DenoiseNetwork as "denoise_fn"
    
    Input->>GaussianDiffusion: txt_tokens, infer=True
    GaussianDiffusion->>FastSpeech2: txt_tokens, skip_decoder=False
    FastSpeech2->>GaussianDiffusion: decoder_inp, fs2_mel
    GaussianDiffusion->>GaussianDiffusion: norm_spec(fs2_mels)
    GaussianDiffusion->>GaussianDiffusion: q_sample(fs2_mels, t=K_step-1)
    loop For i from K_step-1 to 0
        alt PNDM enabled
            GaussianDiffusion->>DenoiseNetwork: x, i, cond
            DenoiseNetwork->>GaussianDiffusion: noise_pred
            GaussianDiffusion->>GaussianDiffusion: p_sample_plms(x, i, interval, cond)
        else Standard diffusion
            GaussianDiffusion->>DenoiseNetwork: x, i, cond
            DenoiseNetwork->>GaussianDiffusion: noise_pred
            GaussianDiffusion->>GaussianDiffusion: p_sample(x, i, cond)
        end
    end
    GaussianDiffusion->>GaussianDiffusion: denorm_spec(x)
```

Sources: [usr/diff/shallow_diffusion_tts.py:248-276]()

## Acceleration Techniques

DiffSpeech incorporates two key techniques to accelerate inference:

### 1. Shallow Diffusion

Instead of starting the reverse diffusion from random noise, DiffSpeech starts from a noisy version of the FastSpeech2-generated mel-spectrogram:

```
x = self.q_sample(x_start=fs2_mels, t=torch.tensor([t - 1], device=device).long())
```

This technique reduces the required number of diffusion steps since the starting point is already close to the target distribution.

Sources: [usr/diff/shallow_diffusion_tts.py:255]()

### 2. PNDM (Pseudo Numerical Methods)

When enabled, DiffSpeech uses the `p_sample_plms` method which implements Pseudo Linear Multi-Step (PLMS) numerical methods to accelerate the denoising process:

```mermaid
graph LR
    subgraph "PLMS Denoising"
        x["Current state x"] --> noisePred["noise_pred = denoise_fn(x, t)"]
        
        subgraph "Noise Extrapolation"
            noisePred --> case1["Case 1: First step<br>noise_pred_prime = avg(noise_pred, noise_pred_prev)"]
            noisePred --> case2["Case 2: Second step<br>noise_pred_prime = (3*noise_pred - noise_list[-1])/2"]
            noisePred --> case3["Case 3: Third step<br>noise_pred_prime = (23*noise_pred - 16*noise_list[-1] + 5*noise_list[-2])/12"]
            noisePred --> case4["Case 4: Fourth+ step<br>noise_pred_prime = (55*noise_pred - 59*noise_list[-1] + 37*noise_list[-2] - 9*noise_list[-3])/24"]
        end
        
        case1 --> xPred["x_prev = get_x_pred(x, noise_pred_prime, t)"]
        case2 --> xPred
        case3 --> xPred
        case4 --> xPred
        noisePred --> update["noise_list.append(noise_pred)"]
    end
```

This method uses higher-order numerical approximations to improve the prediction of the denoised state at each step, enabling larger step sizes and reducing the total number of required steps.

Sources: [usr/diff/shallow_diffusion_tts.py:168-204](), [usr/diff/shallow_diffusion_tts.py:261-267]()

## Training and Inference

### Training Process

The training process is implemented in the `forward` method with `infer=False`:

1. Text tokens are passed through FastSpeech2 to generate conditioning information (`decoder_inp`)
2. A random timestep `t` is sampled between 0 and `K_step`
3. Noise corresponding to timestep `t` is added to the ground truth mel-spectrogram
4. The model predicts the noise that was added
5. Loss is calculated between predicted and actual noise using the `p_losses` method

Sources: [usr/diff/shallow_diffusion_tts.py:234-247]()

### Inference Process

For inference (`forward` with `infer=True`):

1. Text tokens are passed through FastSpeech2 to generate conditioning information and an initial mel-spectrogram
2. The initial mel-spectrogram is normalized and noise is added corresponding to timestep `K_step-1`
3. Iterative denoising is performed:
   - With PNDM: using `p_sample_plms` with larger step intervals
   - Without PNDM: using `p_sample` for each timestep
4. The final denoised mel-spectrogram is denormalized and returned

Sources: [usr/diff/shallow_diffusion_tts.py:248-276]()

## Offline Gaussian Diffusion

The `OfflineGaussianDiffusion` class extends `GaussianDiffusion` to work with pre-computed FastSpeech2 mel-spectrograms. This can be useful for:

- Experimentation with different diffusion parameters
- Separating the FastSpeech2 training from diffusion model training
- Using a pre-finetuned FastSpeech2 model

The key difference is in the `forward` method where it takes pre-computed mel-spectrograms as input rather than generating them on-the-fly.

Sources: [usr/diff/shallow_diffusion_tts.py:291-323]()

## Usage Example

### Training DiffSpeech

Before training DiffSpeech, you need a pre-trained FastSpeech2 model:

```bash
# First train FastSpeech2 (or use a pre-trained model)
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config configs/tts/lj/fs2.yaml --exp_name fs2_lj_1 --reset

# Then train DiffSpeech with the pre-trained FastSpeech2 model
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_beta6.yaml --exp_name lj_ds_beta6_1213 --reset
```

### Running Inference

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_beta6.yaml --exp_name lj_ds_beta6_1213 --reset --infer
```

The configuration file (`lj_ds_beta6.yaml`) should specify:
- The path to the pre-trained FastSpeech2 model
- Diffusion parameters like `timesteps` and `K_step`
- The diffusion noise schedule
- The vocoder to use for audio generation

Sources: [docs/README-TTS.md:28-45]()

## Integration with DiffSinger Repository

DiffSpeech is integrated with the DiffSinger repository primarily through:

1. The `GaussianDiffusion` class in [usr/diff/shallow_diffusion_tts.py]()
2. Training and inference scripts that load this class
3. Configuration files that specify model parameters

When using DiffSpeech for inference within a larger application, the process typically involves:
1. Initializing a `GaussianDiffusion` model
2. Loading pre-trained weights
3. Passing text input to the model's `forward` method with `infer=True`
4. Using a vocoder to convert the generated mel-spectrogram to audio

Sources: [inference/svs/ds_cascade.py:10-36]()

---

# Page: PNDM Acceleration for TTS

# PNDM Acceleration for TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-TTS-pndm.md](docs/README-TTS-pndm.md)
- [usr/configs/lj_ds_pndm.yaml](usr/configs/lj_ds_pndm.yaml)
- [utils/pl_utils.py](utils/pl_utils.py)

</details>



## Purpose and Scope

This document explains how Pseudo Numerical Methods for Diffusion Models (PNDM) is implemented within the DiffSinger repository to accelerate the text-to-speech (TTS) generation process. PNDM significantly reduces the number of function evaluations needed during the reverse diffusion process, making inference faster without substantial quality degradation. For information about PNDM acceleration in singing voice synthesis (SVS), see [PNDM Acceleration for SVS](#3.4).

## Overview of PNDM in Text-to-Speech

PNDM is an acceleration technique that improves the efficiency of diffusion model inference by applying higher-order numerical solvers to approximate the reverse diffusion process. In standard diffusion models, generating high-quality audio typically requires hundreds or thousands of denoising steps, making inference computationally expensive and slow. PNDM addresses this limitation by significantly reducing the number of required denoising steps.

```mermaid
graph TD
    subgraph "Standard Diffusion Process"
        noise1["Random Noise"] --> |"1000 Sequential Steps"| mel1["Mel-spectrogram"]
    end
    
    subgraph "PNDM Accelerated Process"
        noise2["Random Noise"] --> |"Higher Order Solver"| substeps["Reduced Steps (100)"]
        substeps --> mel2["Mel-spectrogram"]
    end
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Standard Diffusion Process" process;
    class "PNDM Accelerated Process" process;
```

Sources: [usr/configs/lj_ds_pndm.yaml:1-10]()

## PNDM Integration in DiffSinger TTS

In the DiffSinger repository, PNDM acceleration is implemented as part of the DiffSpeech TTS pipeline. It's configured through YAML files and integrated into the diffusion-based generation process.

```mermaid
graph LR
    subgraph "TTS Pipeline with PNDM"
        Text["Input Text"] --> Phonemes["Phoneme Encoding"]
        Phonemes --> FastSpeech2["FastSpeech2 Model"]
        FastSpeech2 --> Conditioning["Conditioning Features"]
        
        subgraph "Diffusion with PNDM"
            Conditioning --> |"Conditions"| DiffusionStart["Random Noise"]
            DiffusionStart --> |"PNDM Solver"| PNDMSteps["Accelerated Reverse Diffusion"]
            PNDMSteps --> GeneratedMel["Generated Mel-spectrogram"]
        end
        
        GeneratedMel --> Vocoder["HifiGAN Vocoder"]
        Vocoder --> Audio["Speech Waveform"]
    end
    
    classDef module fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Diffusion with PNDM" module;
```

Sources: [usr/configs/lj_ds_pndm.yaml:1-10](), [docs/README-TTS-pndm.md:7-38]()

## How PNDM Works

PNDM implements higher-order solvers for the reverse diffusion SDE (Stochastic Differential Equation) or ODE (Ordinary Differential Equation). It borrows techniques from numerical analysis to reduce the number of function evaluations while maintaining accuracy.

```mermaid
graph TD
    subgraph "PNDM Algorithm Flow"
        InitNoise["Initialize Random Noise"] --> Schedule["Define Noise Schedule"]
        Schedule --> SetSteps["Set Total Steps K"]
        SetSteps --> SetSpeedup["Set Speedup Factor"]
        SetSpeedup --> ComputeSteps["Compute Actual Steps K/speedup"]
        
        ComputeSteps --> Loop["For each step t"]
        Loop --> |"Loop Steps"| SolverSelect["Select Solver"]
        
        SolverSelect --> LinearSolver["Linear Multistep Method"]
        SolverSelect --> RungeKutta["Runge-Kutta Method"]
        
        LinearSolver --> UpdateState["Update State"]
        RungeKutta --> UpdateState
        
        UpdateState --> |"Next Step"| Loop
        Loop --> |"Done"| FinalMel["Final Mel-spectrogram"]
    end
```

Sources: [usr/configs/lj_ds_pndm.yaml:1-10]()

## Configuration Parameters

The PNDM acceleration in DiffSinger is controlled by several key parameters in the configuration file:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `gaussian_start` | Whether to start diffusion with Gaussian noise | `True` |
| `max_beta` | Maximum noise level in the diffusion process | `0.02` |
| `timesteps` | Total number of timesteps in the full diffusion process | `1000` |
| `K_step` | Number of steps in the full reverse diffusion | `1000` |
| `pndm_speedup` | Factor by which PNDM accelerates inference | `10` |

With a `pndm_speedup` of 10, the model only needs to perform 100 steps (1000/10) during inference, significantly reducing generation time.

Sources: [usr/configs/lj_ds_pndm.yaml:5-9]()

## Implementation Details

The PNDM acceleration is implemented as part of the diffusion model's inference process. While the specific implementation details aren't shown in the provided code snippets, the configuration indicates that it follows standard PNDM approaches from the literature.

```mermaid
flowchart TD
    subgraph "DiffSinger TTS with PNDM"
        config["Configuration Parameters:
        - timesteps: 1000
        - K_step: 1000
        - pndm_speedup: 10"]
        
        config --> DiffusionModel["Diffusion Model"]
        
        DiffusionModel --> PNDMSolver["PNDM Solver Initialization"]
        PNDMSolver --> ReverseProcess["Reverse Diffusion Process
        (K_step/pndm_speedup steps)"]
        
        ReverseProcess --> GeneratedMel["Generated Mel-spectrogram"]
        
        subgraph "Each PNDM Step"
            ModelEval["Model Evaluation"] --> GradientEstimation["Gradient Estimation"]
            GradientEstimation --> HigherOrderUpdate["Higher-Order Update"]
        end
        
        ReverseProcess --> |"For each step"| "Each PNDM Step"
    end
```

Sources: [usr/configs/lj_ds_pndm.yaml:1-10]()

## Training and Inference

### Training

During training, the diffusion model is trained using the full number of timesteps (1000 as specified in the config). PNDM is an inference-time acceleration technique and doesn't affect the training process itself.

### Inference

During inference, PNDM reduces the number of actual diffusion steps required by using higher-order numerical methods:

1. The model loads the configuration with `pndm_speedup: 10`
2. Instead of performing all 1000 steps, it runs only 100 steps (1000/10)
3. Each step uses higher-order numerical methods to approximate multiple regular steps

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Infer as "Inference Engine"
    participant Diffusion as "Diffusion Model"
    participant PNDM as "PNDM Solver"
    
    Config->>Infer: Load PNDM config (speedup=10)
    Infer->>Diffusion: Initialize with random noise
    loop For each reduced step (100 total)
        Infer->>PNDM: Request step computation
        PNDM->>Diffusion: Get model prediction
        Diffusion-->>PNDM: Return noise prediction
        PNDM->>PNDM: Apply higher-order method
        PNDM-->>Infer: Return updated state
    end
    Infer->>Infer: Convert final state to mel-spectrogram
```

Sources: [docs/README-TTS-pndm.md:34-38](), [usr/configs/lj_ds_pndm.yaml:1-10]()

## Usage Example

To use PNDM acceleration in the DiffSinger TTS system, you need to:

1. Ensure your configuration extends or includes the PNDM settings
2. Run inference with the appropriate configuration

From the command line:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_pndm.yaml --exp_name ds_pndm_lj_1 --infer
```

Sources: [docs/README-TTS-pndm.md:34-38]()

## Benefits and Trade-offs

### Benefits

- **Faster inference**: Reduces generation time by approximately the factor specified in `pndm_speedup`
- **Resource efficiency**: Requires fewer GPU resources for inference
- **Minimal quality loss**: When properly configured, maintains good audio quality despite fewer steps

### Trade-offs

- **Parameter sensitivity**: Performance depends on carefully tuned parameters
- **Potential quality degradation**: Very high speedup values may reduce output quality
- **Model compatibility**: Works best with models trained with compatible noise schedules

## Performance Expectations

With a `pndm_speedup` of 10, you can expect:

- ~10x faster inference time compared to standard diffusion
- Slight quality degradation compared to full diffusion, primarily in complex audio regions
- Significantly better quality than naive subsampling of diffusion steps

Sources: [usr/configs/lj_ds_pndm.yaml:9]()

## Related Configuration Parameters

In addition to the core PNDM parameters, the following settings in the configuration file affect the diffusion process:

| Parameter | Description | Value in Config |
|-----------|-------------|----------------|
| `pitch_type` | How pitch is represented | `frame` |
| `use_pitch_embed` | Whether to use pitch embedding | `false` |
| `lambda_f0` | Weight of F0 loss | `0.0` |
| `lambda_uv` | Weight of unvoiced/voiced loss | `0.0` |

Setting `use_pitch_embed` to `false` indicates that the diffusion model itself handles pitch modeling, which can benefit from the detailed modeling capabilities of diffusion.

Sources: [usr/configs/lj_ds_pndm.yaml:11-14]()

---

# Page: Inference and Interfaces

# Inference and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference/svs/base_svs_infer.py](inference/svs/base_svs_infer.py)

</details>



This document provides an overview of the inference systems and user interfaces for the DiffSinger codebase. It covers how to use trained models for inference through different interfaces, the architecture of the inference system, and the data flow from user input to audio output.

## 1. Overview of the Inference Architecture

DiffSinger provides a flexible inference architecture that supports multiple models, pipelines, and interfaces. The inference system is designed to handle both Singing Voice Synthesis (SVS) and Text-to-Speech (TTS) tasks with various model architectures.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br>run.py"]
        Gradio["Gradio Web Interface<br>HuggingFace Spaces"]
        PythonAPI["Python API"]
    end

    subgraph "Base Inference System"
        BaseSVSInfer["BaseSVSInfer<br>Abstract Base Class"]
    end

    subgraph "Specific Inference Implementations"
        DiffSingerCascade["DiffSingerCascadeInfer<br>Cascade Model"]
        DiffSingerE2E["DiffSingerE2EInfer<br>End-to-End Model"]
        DiffSpeech["DiffSpeechInfer<br>TTS Model"]
    end

    subgraph "Model Components"
        FastSpeech2["FastSpeech2"]
        DiffusionModel["Diffusion Model"]
        Vocoder["Vocoder<br>HifiGAN/NSF-HifiGAN"]
    end

    BaseSVSInfer --> DiffSingerCascade
    BaseSVSInfer --> DiffSingerE2E
    BaseSVSInfer --> DiffSpeech

    CLI --> BaseSVSInfer
    Gradio --> BaseSVSInfer
    PythonAPI --> BaseSVSInfer

    DiffSingerCascade --> FastSpeech2
    DiffSingerCascade --> DiffusionModel
    DiffSingerE2E --> DiffusionModel
    DiffSpeech --> FastSpeech2
    DiffSpeech --> DiffusionModel

    DiffSingerCascade --> Vocoder
    DiffSingerE2E --> Vocoder
    DiffSpeech --> Vocoder
```

Sources: [README.md:1-96](), [inference/svs/base_svs_infer.py:1-265]()

## 2. Base Inference System

The core of the inference system is the `BaseSVSInfer` abstract base class, which provides common functionality for all inference implementations.

### 2.1 BaseSVSInfer Class

The `BaseSVSInfer` class implements the foundational inference pipeline and is designed to be extended by specific model implementations.

```mermaid
classDiagram
    class BaseSVSInfer {
        +__init__(hparams, device)
        +build_model() [abstract]
        +forward_model(inp) [abstract]
        +build_vocoder()
        +run_vocoder(c, **kwargs)
        +preprocess_input(inp, input_type)
        +preprocess_word_level_input(inp)
        +preprocess_phoneme_level_input(inp)
        +input_to_batch(item)
        +postprocess_output(output)
        +infer_once(inp)
        +example_run(inp) [classmethod]
    }

    class DiffSingerCascadeInfer {
        +build_model()
        +forward_model(inp)
    }

    class DiffSingerE2EInfer {
        +build_model()
        +forward_model(inp)
    }

    BaseSVSInfer <|-- DiffSingerCascadeInfer
    BaseSVSInfer <|-- DiffSingerE2EInfer
```

Sources: [inference/svs/base_svs_infer.py:18-40]()

### 2.2 Key Methods and Responsibilities

The `BaseSVSInfer` class includes several key methods that define the inference pipeline:

1. **Model and Vocoder Initialization**: The class initializes the model and vocoder, loading the necessary checkpoints.

   ```python
   # Initializes model and vocoder
   def __init__(self, hparams, device=None):
       # Initialize model
       self.model = self.build_model()
       self.model.eval()
       self.model.to(self.device)
       # Initialize vocoder
       self.vocoder = self.build_vocoder()
       self.vocoder.eval()
       self.vocoder.to(self.device)
   ```

2. **Input Preprocessing**: Converts user inputs (text, notes, durations) into model-compatible formats.

3. **Model Execution**: The abstract `forward_model` method is implemented by subclasses to run the specific model architecture.

4. **Waveform Generation**: Uses the vocoder to convert model outputs (usually mel-spectrograms) into waveforms.

5. **Complete Inference Pipeline**: The `infer_once` method ties everything together, providing a single entry point for inference.

Sources: [inference/svs/base_svs_infer.py:40-47](), [inference/svs/base_svs_infer.py:228-242]()

## 3. Input Processing

The inference system supports two types of input formats: word-level and phoneme-level.

### 3.1 Word-Level Input

Word-level input is processed by the `preprocess_word_level_input` method, which takes three key components:

- **Text**: The lyrics or text to be synthesized
- **Notes**: Musical notes for each word (e.g., "C#4/Db4")
- **Notes Duration**: Duration of each note in seconds

Example input format:
```python
{
    'text': '小酒窝长睫毛AP是你最美的记号',
    'notes': 'C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4',
    'notes_duration': '0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340'
}
```

The processor converts this into a sequence of phonemes, MIDI values, durations, and slur indicators.

Sources: [inference/svs/base_svs_infer.py:72-139]()

### 3.2 Phoneme-Level Input

Phoneme-level input is processed by the `preprocess_phoneme_level_input` method, which takes a more structured input format similar to the Opencpop dataset:

```python
{
    'ph_seq': 'x iao j iu w o ch ang ang j ie ie m ao AP sh i n i z ui m ei d e j i h ao',
    'note_seq': 'C#4/Db4 C#4/Db4 F#4/Gb4 F#4/Gb4 G#4/Ab4 G#4/Ab4 A#4/Bb4 A#4/Bb4 F#4/Gb4',
    'note_dur_seq': '0.407140 0.407140 0.376190 0.376190 0.242180 0.242180 0.509550 0.509550 0.183420',
    'is_slur_seq': '0 0 0 0 0 0 0 0 1'
}
```

Sources: [inference/svs/base_svs_infer.py:141-153]()

## 4. Inference Data Flow

This diagram illustrates the complete data flow through the inference system, from user input to audio output:

```mermaid
graph LR
    Input["User Input<br>Text/Notes/Durations"] --> Preprocess["Input Preprocessing<br>preprocess_input()"]
    Preprocess --> Tokenize["Tokenization<br>ph_encoder.encode()"]
    Tokenize --> Batch["Batch Formation<br>input_to_batch()"]
    Batch --> Model["Model Execution<br>forward_model()"]
    Model --> MelSpec["Mel-Spectrogram"]
    MelSpec --> Vocoder["Vocoder<br>run_vocoder()"]
    Vocoder --> Waveform["Audio Waveform"]
```

The process involves these key steps:

1. **Input Preprocessing**: Converting text and musical information into a format the model can use
2. **Tokenization**: Converting phonemes to token IDs
3. **Batch Formation**: Creating a batch for model input
4. **Model Execution**: Running the specific model implementation
5. **Vocoder Processing**: Converting mel-spectrograms to audio waveforms

Sources: [inference/svs/base_svs_infer.py:155-242]()

## 5. User Interfaces

The DiffSinger codebase provides multiple interfaces for interacting with the inference system:

### 5.1 Command Line Interface

The main entry point for command-line inference is through `run.py`. This interface allows users to generate speech or singing outputs by providing input files or parameters directly.

Example command:
```bash
python run.py --input_file input.json --output_file output.wav --model_type e2e
```

### 5.2 Gradio Web Interface

DiffSinger provides a user-friendly web interface using Gradio, which is deployed on Hugging Face Spaces. This allows users to interact with the models through a web browser without needing to install anything locally.

- TTS Demo: [HuggingFace🤗 TTS](https://huggingface.co/spaces/NATSpeech/DiffSpeech)
- SVS Demo: [HuggingFace🤗 SVS](https://huggingface.co/spaces/Silentlin/DiffSinger)

```mermaid
graph TD
    User["Web User"] --> GradioUI["Gradio Interface<br>Web UI Components"]
    GradioUI --> Preprocessing["Input Preprocessing"]
    Preprocessing --> ModelExecution["Model Execution<br>DiffSingerE2EInfer"]
    ModelExecution --> AudioOutput["Audio Output<br>Playback in Browser"]
```

### 5.3 Python API

The system can also be used as a Python API, allowing for programmatic integration into other applications.

Example usage:
```python
from inference.svs.opencpop_e2e import DiffSingerE2EInfer
from utils.hparams import set_hparams

# Set hyperparameters
set_hparams()

# Create inference object
infer = DiffSingerE2EInfer(hparams)

# Prepare input
inp = {
    'text': '小酒窝长睫毛AP是你最美的记号',
    'notes': 'C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4',
    'notes_duration': '0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420'
}

# Generate audio
output = infer.infer_once(inp)
```

Sources: [README.md:5-6](), [inference/svs/base_svs_infer.py:234-242]()

## 6. Model-Specific Inference Implementations

The inference system includes several model-specific implementations that extend the `BaseSVSInfer` class. These implementations define the `build_model` and `forward_model` methods according to their specific architecture.

| Inference Implementation | Model Type | Purpose |
|--------------------------|------------|---------|
| DiffSingerCascadeInfer | Cascade | SVS with explicit F0 prediction, using MIDI input |
| DiffSingerE2EInfer | End-to-End | SVS with implicit F0 prediction, using MIDI input |
| DiffSpeechInfer | TTS | Text-to-speech without musical input |

Each implementation follows this flow:

```mermaid
graph TD
    subgraph "Inference Implementation Pattern"
        BuildModel["build_model()<br>Load Model Architecture & Weights"]
        ForwardModel["forward_model()<br>Process Input & Run Model"]
        PostProcess["postprocess_output()<br>Format Output for Vocoder"]
    end

    BuildModel --> ForwardModel
    ForwardModel --> PostProcess
```

## 7. Integrating with Custom Applications

To integrate DiffSinger inference into custom applications, developers can extend the `BaseSVSInfer` class or use the existing implementations. The system's modular design allows for flexible integration and customization.

Key integration points:
1. Input format adaptation
2. Model and vocoder configuration
3. Output processing for specific use cases

For detailed information about training and configuration, see [Training and Configuration](#6).

---

This document provides an overview of the inference systems and interfaces in DiffSinger. For specific details about implementing custom models or extending the inference system, refer to the source code and documentation in the repository.

---

# Page: Base Inference System

# Base Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-TTS.md](docs/README-TTS.md)
- [inference/svs/base_svs_infer.py](inference/svs/base_svs_infer.py)
- [inference/svs/ds_cascade.py](inference/svs/ds_cascade.py)
- [inference/svs/ds_e2e.py](inference/svs/ds_e2e.py)

</details>



## Purpose and Scope

The Base Inference System provides the foundational framework for performing inference with DiffSinger's singing voice synthesis models. This document details the architecture, functionality, and usage of this system, which serves as a unified interface for preprocessing input data, running models, and generating audio for both cascade and end-to-end inference implementations.

## Architecture Overview

The Base Inference System is built around an abstract base class that defines a consistent API and workflow for inference. Specific model implementations extend this base class to implement model-specific functionality.

### Class Hierarchy

```mermaid
classDiagram
    class BaseSVSInfer {
        +__init__(hparams, device)
        +build_model() [abstract]
        +forward_model(inp) [abstract]
        +build_vocoder()
        +run_vocoder(c, f0)
        +preprocess_input(inp, input_type)
        +input_to_batch(item)
        +infer_once(inp)
    }
    
    class DiffSingerCascadeInfer {
        +build_model()
        +forward_model(inp)
    }
    
    class DiffSingerE2EInfer {
        +build_model()
        +forward_model(inp)
        +pe [PitchExtractor]
    }
    
    BaseSVSInfer <|-- DiffSingerCascadeInfer
    BaseSVSInfer <|-- DiffSingerE2EInfer
```

Sources: [inference/svs/base_svs_infer.py:18-242](), [inference/svs/ds_cascade.py:10-36](), [inference/svs/ds_e2e.py:13-47]()

### Inference Workflow

```mermaid
graph TD
    subgraph "Common Workflow"
        UserInput["User Input\n(Text, Notes, Durations)"] --> PreprocessInput["preprocess_input()"]
        PreprocessInput --> InputToBatch["input_to_batch()"]
        InputToBatch --> ForwardModel["forward_model()"]
        ForwardModel --> MelOutput["Mel-spectrograms"]
        MelOutput --> RunVocoder["run_vocoder()"]
        RunVocoder --> AudioOutput["Audio Output"]
    end
    
    subgraph "Implementation-Specific"
        BuildModel["build_model()\n(Abstract)"]
        CascadeBuildModel["DiffSingerCascadeInfer\nbuild_model()"]
        E2EBuildModel["DiffSingerE2EInfer\nbuild_model()"]
        
        BuildModel --> CascadeBuildModel
        BuildModel --> E2EBuildModel
    end
```

Sources: [inference/svs/base_svs_infer.py:229-232]()

## BaseSVSInfer Abstract Class

The `BaseSVSInfer` class serves as the abstract base class that defines the common structure and API for all singing voice synthesis inference implementations.

### Key Attributes

| Attribute | Description |
|-----------|-------------|
| `device` | Target device for model execution (CPU or CUDA) |
| `ph_encoder` | Phoneme encoder for tokenizing text input |
| `pinyin2phs` | Mapping from Pinyin to phonemes |
| `spk_map` | Mapping of speaker names to IDs |
| `model` | The underlying SVS model (built by subclasses) |
| `vocoder` | The vocoder model for generating audio waveforms |

Sources: [inference/svs/base_svs_infer.py:19-38]()

### Core Abstract Methods

```python
def build_model(self):
    """
    Abstract method to build and initialize the SVS model.
    Must be implemented by subclasses.
    """
    raise NotImplementedError

def forward_model(self, inp):
    """
    Abstract method to run the model for inference.
    Must be implemented by subclasses.
    
    Args:
        inp: Preprocessed input data
        
    Returns:
        Audio waveform
    """
    raise NotImplementedError
```

Sources: [inference/svs/base_svs_infer.py:40-44]()

## Input Preprocessing

The Base Inference System supports two types of input formats:

1. **Word-level input**: Text, notes, and durations aligned at the word level
2. **Phoneme-level input**: Explicit phoneme sequences, note sequences, and slur information

### Input Preprocessing Workflow

```mermaid
graph TD
    Input["User Input"] --> InputTypeCheck{"Input Type?"}
    InputTypeCheck -->|"Word (Chinese text)"| WordLevel["preprocess_word_level_input()"]
    InputTypeCheck -->|"Phoneme (ph_seq)"| PhonemeLevel["preprocess_phoneme_level_input()"]
    
    WordLevel --> ConvertPinyin["Convert text to Pinyin"]
    ConvertPinyin --> ConvertPhonemes["Convert Pinyin to phonemes"]
    WordLevel --> SplitNotes["Split notes by word"]
    SplitNotes --> ProcessSlurs["Process slur notes"]
    
    PhonemeLevel --> ParseSeqs["Parse phoneme, note\nand duration sequences"]
    
    ConvertPhonemes --> CommonProcess["Common Processing"]
    ProcessSlurs --> CommonProcess
    ParseSeqs --> CommonProcess
    
    CommonProcess --> ConvertMIDI["Convert notes to MIDI"]
    ConvertMIDI --> TokenizePhonemes["Tokenize phonemes"]
    TokenizePhonemes --> CreateItem["Create item dictionary"]
    
    CreateItem --> FinalOutput["Preprocessed Output"]
```

Sources: [inference/svs/base_svs_infer.py:72-182](), [inference/svs/base_svs_infer.py:155-198]()

### Input Examples

#### Word-Level Input
```python
{
    'text': '小酒窝长睫毛AP是你最美的记号',
    'notes': 'C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4',
    'notes_duration': '0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340',
    'input_type': 'word'
}
```

#### Phoneme-Level Input
```python
{
    'text': '小酒窝长睫毛AP是你最美的记号',
    'ph_seq': 'x iao j iu w o ch ang ang j ie ie m ao AP sh i n i z ui m ei d e j i h ao',
    'note_seq': 'C#4/Db4 C#4/Db4 F#4/Gb4 F#4/Gb4 G#4/Ab4 G#4/Ab4 A#4/Bb4 A#4/Bb4 F#4/Gb4 F#4/Gb4 F#4/Gb4 C#4/Db4 C#4/Db4 C#4/Db4 rest C#4/Db4 C#4/Db4 A#4/Bb4 A#4/Bb4 G#4/Ab4 G#4/Ab4 A#4/Bb4 A#4/Bb4 G#4/Ab4 G#4/Ab4 F4 F4 C#4/Db4 C#4/Db4',
    'note_dur_seq': '0.407140 0.407140 0.376190 0.376190 0.242180 0.242180 0.509550 0.509550 0.183420 0.315400 0.315400 0.235020 0.361660 0.361660 0.223070 0.377270 0.377270 0.340550 0.340550 0.299620 0.299620 0.344510 0.344510 0.283770 0.283770 0.323390 0.323390 0.360340 0.360340',
    'is_slur_seq': '0 0 0 0 0 0 0 0 1 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0',
    'input_type': 'phoneme'
}
```

Sources: [inference/svs/ds_cascade.py:40-53](), [inference/svs/ds_e2e.py:50-63]()

## Batch Formation

After preprocessing, inputs are converted to batch format compatible with model inference:

```python
def input_to_batch(self, item):
    item_names = [item['item_name']]
    text = [item['text']]
    ph = [item['ph']]
    txt_tokens = torch.LongTensor(item['ph_token'])[None, :].to(self.device)
    txt_lengths = torch.LongTensor([txt_tokens.shape[1]]).to(self.device)
    spk_ids = torch.LongTensor(item['spk_id'])[None, :].to(self.device)

    pitch_midi = torch.LongTensor(item['pitch_midi'])[None, :hparams['max_frames']].to(self.device)
    midi_dur = torch.FloatTensor(item['midi_dur'])[None, :hparams['max_frames']].to(self.device)
    is_slur = torch.LongTensor(item['is_slur'])[None, :hparams['max_frames']].to(self.device)

    batch = {
        'item_name': item_names,
        'text': text,
        'ph': ph,
        'txt_tokens': txt_tokens,
        'txt_lengths': txt_lengths,
        'spk_ids': spk_ids,
        'pitch_midi': pitch_midi,
        'midi_dur': midi_dur,
        'is_slur': is_slur
    }
    return batch
```

Sources: [inference/svs/base_svs_infer.py:200-223]()

## Vocoder Integration

The Base Inference System integrates with the HifiGAN vocoder to convert mel-spectrograms to audio waveforms.

### Building the Vocoder

```python
def build_vocoder(self):
    base_dir = hparams['vocoder_ckpt']
    config_path = f'{base_dir}/config.yaml'
    ckpt = sorted(glob.glob(f'{base_dir}/model_ckpt_steps_*.ckpt'), key=
    lambda x: int(re.findall(f'{base_dir}/model_ckpt_steps_(\d+).ckpt', x)[0]))[-1]
    print('| load HifiGAN: ', ckpt)
    ckpt_dict = torch.load(ckpt, map_location="cpu")
    config = set_hparams(config_path, global_hparams=False)
    state = ckpt_dict["state_dict"]["model_gen"]
    vocoder = HifiGanGenerator(config)
    vocoder.load_state_dict(state, strict=True)
    vocoder.remove_weight_norm()
    vocoder = vocoder.eval().to(self.device)
    return vocoder
```

Sources: [inference/svs/base_svs_infer.py:46-59]()

### Running the Vocoder

```mermaid
graph TD
    MelSpec["Mel-spectrogram\n[B, 80, T]"] --> CheckF0{"F0 provided &\nNSF enabled?"}
    CheckF0 -->|"Yes"| NSFVocoder["vocoder(c, f0)"]
    CheckF0 -->|"No"| StandardVocoder["vocoder(c)"]
    NSFVocoder --> Audio["Audio Waveform"]
    StandardVocoder --> Audio
```

Sources: [inference/svs/base_svs_infer.py:61-70]()

## Concrete Implementations

The base inference system has two main concrete implementations:

### DiffSingerCascadeInfer

Implements the cascade model approach which separates melody and timbre prediction:

```python
def build_model(self):
    model = GaussianDiffusion(
        phone_encoder=self.ph_encoder,
        out_dims=hparams['audio_num_mel_bins'], 
        denoise_fn=DIFF_DECODERS[hparams['diff_decoder_type']](hparams),
        timesteps=hparams['timesteps'],
        K_step=hparams['K_step'],
        loss_type=hparams['diff_loss_type'],
        spec_min=hparams['spec_min'], spec_max=hparams['spec_max'],
    )
    model.eval()
    load_ckpt(model, hparams['work_dir'], 'model')
    return model

def forward_model(self, inp):
    sample = self.input_to_batch(inp)
    txt_tokens = sample['txt_tokens']
    spk_id = sample.get('spk_ids')
    with torch.no_grad():
        output = self.model(txt_tokens, spk_id=spk_id, ref_mels=None, infer=True,
                            pitch_midi=sample['pitch_midi'], midi_dur=sample['midi_dur'],
                            is_slur=sample['is_slur'])
        mel_out = output['mel_out']
        f0_pred = output['f0_denorm']
        wav_out = self.run_vocoder(mel_out, f0=f0_pred)
    wav_out = wav_out.cpu().numpy()
    return wav_out[0]
```

Sources: [inference/svs/ds_cascade.py:10-36]()

### DiffSingerE2EInfer

Implements the end-to-end model approach which integrates melody and timbre prediction:

```python
def build_model(self):
    model = GaussianDiffusion(
        phone_encoder=self.ph_encoder,
        out_dims=hparams['audio_num_mel_bins'], 
        denoise_fn=DIFF_DECODERS[hparams['diff_decoder_type']](hparams),
        timesteps=hparams['timesteps'],
        K_step=hparams['K_step'],
        loss_type=hparams['diff_loss_type'],
        spec_min=hparams['spec_min'], spec_max=hparams['spec_max'],
    )
    model.eval()
    load_ckpt(model, hparams['work_dir'], 'model')

    if hparams.get('pe_enable') is not None and hparams['pe_enable']:
        self.pe = PitchExtractor().to(self.device)
        utils.load_ckpt(self.pe, hparams['pe_ckpt'], 'model', strict=True)
        self.pe.eval()
    return model
```

The main difference in the `forward_model` implementation is the optional use of a PitchExtractor to predict F0 from the generated mel-spectrogram:

```python
def forward_model(self, inp):
    # Similar to CascadeInfer but with one key difference
    # ...
    if hparams.get('pe_enable') is not None and hparams['pe_enable']:
        f0_pred = self.pe(mel_out)['f0_denorm_pred']  # pe predict from Pred mel
    else:
        f0_pred = output['f0_denorm']
    # ...
```

Sources: [inference/svs/ds_e2e.py:13-47]()

### Implementation Comparison

```mermaid
graph TD
    subgraph "Common BaseSVSInfer Components"
        BaseInit["Initialize components:\n- ph_encoder\n- pinyin2phs\n- spk_map\n- vocoder"]
        BasePreprocess["Preprocess input:\n- Phoneme extraction\n- MIDI conversion\n- Tokenization"]
        BaseBatch["Create batch:\n- txt_tokens\n- pitch_midi\n- midi_dur\n- is_slur"]
    end
    
    subgraph "DiffSingerCascadeInfer"
        CascadeBuild["Build GaussianDiffusion model"]
        CascadeForward["Forward with explicit F0 output"]
    end
    
    subgraph "DiffSingerE2EInfer"
        E2EBuild["Build GaussianDiffusion model"]
        E2EBuildPE["Build PitchExtractor (optional)"]
        E2EForward["Forward with model output"]
        E2EF0{"F0 Source?"}
        E2EF0 -->|"PE enabled"| UsePE["Use PitchExtractor"]
        E2EF0 -->|"PE disabled"| UseModel["Use model's F0"]
    end
    
    BaseInit --> CascadeBuild
    BaseInit --> E2EBuild
    E2EBuild --> E2EBuildPE
    
    BasePreprocess --> BaseBatch
    BaseBatch --> CascadeForward
    BaseBatch --> E2EForward
```

Sources: [inference/svs/ds_cascade.py:10-36](), [inference/svs/ds_e2e.py:13-47]()

## Usage Example

The Base Inference System provides a convenient `example_run` class method for quick inference:

```python
from inference.svs.ds_cascade import DiffSingerCascadeInfer
from utils.hparams import set_hparams

# Set hyperparameters
set_hparams(print_hparams=False)

# Define input
inp = {
    'text': '小酒窝长睫毛AP是你最美的记号',
    'notes': 'C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4',
    'notes_duration': '0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340',
    'input_type': 'word'
}

# Run inference
DiffSingerCascadeInfer.example_run(inp)
```

This example:
1. Sets up the hyperparameters
2. Defines the input with text, notes, and durations
3. Runs the inference using the cascade implementation
4. Saves the output to `infer_out/example_out.wav`

Sources: [inference/svs/base_svs_infer.py:234-241](), [inference/svs/ds_cascade.py:40-54](), [inference/svs/ds_e2e.py:49-64]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/svs/gradio/gradio_settings.yaml](inference/svs/gradio/gradio_settings.yaml)

</details>



## Purpose and Scope

This document explains the Gradio web interface implementation in DiffSinger, which provides a user-friendly way to interact with DiffSinger models through a web browser. Users can input Chinese text with pitch and duration information to generate singing voice samples without requiring command-line knowledge or programming skills.

The interface primarily supports the DiffSinger End-to-End model but can be configured to use the Cascade model as well. For information about the underlying inference systems, see [Base Inference System](#5.1).

Sources: [`inference/svs/gradio/gradio_settings.yaml`]()

## System Architecture

The following diagram illustrates how the Gradio interface integrates with the DiffSinger system:

```mermaid
graph TD
    subgraph "User Interaction Layer"
        User["User"] --> GradioUI["Gradio Web UI"]
    end
    
    subgraph "Configuration"
        GradioUI --> GradioSettings["gradio_settings.yaml"]
        GradioSettings --> InferenceClassConfig["inference_cls"]
        GradioSettings --> ExpNameConfig["exp_name"]
        InferenceClassConfig --> E2EClass["DiffSingerE2EInfer"]
        InferenceClassConfig --> CascadeClass["DiffSingerCascadeInfer (optional)"]
    end
    
    subgraph "Inference Layer"
        E2EClass --> E2EInfer["DiffSingerE2EInfer.infer()"]
        CascadeClass --> CascadeInfer["DiffSingerCascadeInfer.infer()"]
    end
    
    subgraph "Generation Pipeline"
        E2EInfer --> DiffSingerModel["DiffSinger Model"]
        CascadeInfer --> DiffSingerModel
        DiffSingerModel --> MelOutput["Mel Spectrogram"]
        MelOutput --> Vocoder["NSF-HifiGAN Vocoder"]
        Vocoder --> AudioOutput["Audio Waveform"]
        AudioOutput --> GradioUI
    end
```

The Gradio interface is configured through a YAML file that specifies which inference class to use and which trained model experiment to load. The interface collects user input, passes it to the appropriate inference system, and displays the generated audio output.

Sources: [`inference/svs/gradio/gradio_settings.yaml:23-27`]()

## Configuration Details

The Gradio interface is configured through a YAML file with the following key components:

| Configuration Item | Description |
|-------------------|-------------|
| `title` | The title displayed in the interface ("DiffSinger") |
| `description` | Usage instructions and model information |
| `article` | Additional information (including GitHub repository link) |
| `example_inputs` | Pre-configured example inputs for demonstration |
| `inference_cls` | The inference class to use (e.g., `DiffSingerE2EInfer`) |
| `exp_name` | The name of the trained model experiment to load |

By default, the configuration is set to use the End-to-End model:

```
inference_cls: inference.svs.ds_e2e.DiffSingerE2EInfer
exp_name: 0228_opencpop_ds100_rel
```

It can be switched to the Cascade model by uncommenting and using these lines:

```
#inference_cls: inference.svs.ds_cascade.DiffSingerCascadeInfer
#exp_name: 0303_opencpop_ds58_midi
```

Sources: [`inference/svs/gradio/gradio_settings.yaml:1-27`]()

## Input Format and Processing

The interface processes inputs in a specific format that combines Chinese text with pitch and duration information:

```mermaid
graph LR
    subgraph "Input Parsing"
        InputText["User Input Text<br>(with <sep> separators)"] --> Parser["Input Parser"]
        Parser --> ChineseText["Chinese Text<br>(with SP/AP tokens)"]
        Parser --> PitchValues["Pitch Values<br>(with | separators)"]
        Parser --> DurationValues["Duration Values<br>(with | separators)"]
    end
    
    subgraph "Processing Pipeline"
        ChineseText --> InferFunc["DiffSingerE2EInfer.infer()"]
        PitchValues --> InferFunc
        DurationValues --> InferFunc
        InferFunc --> Processing["Model Processing"]
        Processing --> AudioOutput["Audio Output"]
    end
    
    subgraph "UI Display"
        AudioOutput --> GradioAudioPlayer["Gradio Audio Player"]
    end
```

### Input Structure

The input consists of three parts separated by `<sep>` separators:

1. **Chinese Text**: Characters with special tokens such as SP (silence) and AP (pause)
2. **Pitch Information**: Musical notation for each character (e.g., D4, F#4) with | separators
3. **Duration Information**: Time in seconds for each character with | separators

Example format:
```
你 说 你 不 SP 懂 为 何 在 这 时 牵 手 AP<sep>D#4/Eb4 | D#4/Eb4 | D#4/Eb4 | D#4/Eb4 | rest | D#4/Eb4 | D4 | D4 | D4 | D#4/Eb4 | F4 | D#4/Eb4 | D4 | rest<sep>0.113740 | 0.329060 | 0.287950 | 0.133480 | 0.150900 | 0.484730 | 0.242010 | 0.180820 | 0.343570 | 0.152050 | 0.266720 | 0.280310 | 0.633300 | 0.444590
```

The number of pitch and duration values must match the number of Chinese characters (including special tokens like AP or SP).

Sources: [`inference/svs/gradio/gradio_settings.yaml:3-7, 14-21`]()

## User Interface Components

The Gradio interface provides these components for user interaction:

| Component | Description |
|-----------|-------------|
| Title | "DiffSinger" |
| Description | Usage instructions and model information |
| Input Text Box | For entering text with pitch and duration |
| Example Buttons | Four pre-configured examples that can be loaded |
| Submit Button | To process the input and generate singing |
| Audio Player | To play the generated singing output |

### Example Inputs

The interface includes four pre-configured examples that demonstrate different patterns of Chinese text with corresponding pitch and duration values. Users can click these examples to load them into the input text box:

1. A Chinese song verse with specific pitch and duration values
2. Another song sample with more complex pitch patterns
3. A simple love song example
4. A playful short phrase about cold weather

These examples serve as templates to help users understand the expected input format.

Sources: [`inference/svs/gradio/gradio_settings.yaml:13-21`]()

## Usage Instructions

The Gradio interface includes usage instructions in its description, guiding users to:

1. Assign pitch and duration values to each Chinese character
2. Separate the corresponding pitch and duration value of each character with a | separator
3. Ensure that the number of note windows matches the number of Chinese characters
4. Use the examples as a reference by clicking them to load into the input area

The interface also notes that it can run on CPU, though inference speed would be faster on a local machine with GPU support.

Sources: [`inference/svs/gradio/gradio_settings.yaml:2-9`]()

## Implementation Notes

The Gradio interface implementation likely follows these steps:

1. Load settings from `gradio_settings.yaml`
2. Instantiate the specified inference class (either `DiffSingerE2EInfer` or `DiffSingerCascadeInfer`)
3. Load the specified trained model experiment (e.g., `0228_opencpop_ds100_rel`)
4. Create a Gradio interface with text input and audio output components
5. Parse the input text to separate Chinese characters, pitch values, and duration values
6. Pass the parsed data to the inference system
7. Return the generated audio for playback in the web interface

While the specific implementation files aren't provided for detailed analysis, this structure follows standard Gradio application patterns for machine learning model interfaces.

Sources: [`inference/svs/gradio/gradio_settings.yaml`]()

---

# Page: Training and Configuration

# Training and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-TTS-pndm.md](docs/README-TTS-pndm.md)
- [usr/configs/lj_ds_pndm.yaml](usr/configs/lj_ds_pndm.yaml)
- [usr/configs/midi/cascade/opencs/ds60_rel.yaml](usr/configs/midi/cascade/opencs/ds60_rel.yaml)
- [utils/pl_utils.py](utils/pl_utils.py)

</details>



This document provides a comprehensive guide to the training and configuration system in DiffSinger. It covers how to prepare data, configure and run training for both Singing Voice Synthesis (SVS) and Text-to-Speech (TTS) models, and customize the training process for different use cases.

For information about using trained models for inference, please see [Inference and Interfaces](#5).

## Training System Architecture

DiffSinger uses a PyTorch Lightning-based training framework implemented through a custom `BaseTrainer` class. The training system orchestrates the interaction between data processing, model configuration, and optimization processes.

**Training System Components**

```mermaid
graph TD
    subgraph "Command Line Interface"
        RunScript["tasks/run.py"]
        ConfigFile["usr/configs/*.yaml"]
        RunScript -- "reads" --> ConfigFile
    end
    
    subgraph "Training System"
        Task["Task Classes<br>(DiffSingerTask, DiffSpeechTask)"]
        Trainer["utils.pl_utils.BaseTrainer"]
        Model["Model Classes<br>(DiffSinger, DiffSpeech)"]
        Optimizer["Optimizers<br>(Adam, AdamW)"]
        LRScheduler["Learning Rate Schedulers"]
        
        RunScript -- "instantiates" --> Task
        Task -- "build_model()" --> Model
        Task -- "configures" --> Trainer
        Trainer -- "fit(task)" --> Task
        Task -- "configure_optimizers()" --> Optimizer
        Task -- "configure_optimizers()" --> LRScheduler
        Optimizer -- "updates" --> Model
        LRScheduler -- "adjusts" --> Optimizer
    end
    
    subgraph "Data Pipeline"
        DataBinarizer["Binarizers<br>(LJSpeechBinarizer, OpencpopBinarizer)"]
        Dataset["IndexedDataset"]
        DataLoader["DataLoader"]
        
        DataBinarizer -- "creates" --> Dataset
        Dataset -- "feeds" --> DataLoader
        DataLoader -- "provides batches" --> Trainer
    end
    
    subgraph "Checkpointing"
        CheckpointCallback["LatestModelCheckpoint"]
        Checkpoints["Model Checkpoints<br>(*.ckpt files)"]
        
        Trainer -- "uses" --> CheckpointCallback
        CheckpointCallback -- "saves" --> Checkpoints
        Checkpoints -- "restores" --> Model
    end
```

Sources: [utils/pl_utils.py]()

## Data Preparation

Before training, you must prepare your dataset in a format that DiffSinger can use. The repository supports several datasets with specific preparation procedures.

### LJSpeech Dataset (for TTS)

To prepare the LJSpeech dataset for TTS training:

1. Download and extract the LJSpeech dataset:
   ```bash
   ln -s /path/to/LJSpeech-1.1/ data/raw/
   ```

2. Download and extract the ground-truth duration data:
   ```bash
   tar -xvf mfa_outputs.tar
   mv mfa_outputs data/processed/ljspeech/
   ```

3. Binarize the dataset:
   ```bash
   export PYTHONPATH=.
   CUDA_VISIBLE_DEVICES=0 python data_gen/tts/bin/binarize.py --config configs/tts/lj/fs2.yaml
   ```

This will create binary data files in `data/binary/ljspeech` for training.

### Opencpop Dataset (for SVS)

For singing voice synthesis training with the Opencpop dataset:

1. Obtain the Opencpop dataset and place it in the appropriate location.

2. Binarize the dataset using the OpencpopBinarizer:
   ```bash
   export PYTHONPATH=.
   python data_gen/singing/binarize.py --config configs/singing/opencpop.yaml
   ```

The binary data will be generated in the location specified by `binary_data_dir` in your config file.

Sources: [docs/README-TTS-pndm.md:8-22]()

## Configuration System

DiffSinger uses a hierarchical YAML-based configuration system that allows for modular configuration through inheritance.

**Configuration Hierarchy**

```mermaid
graph TD
    subgraph "Configuration Inheritance"
        BaseConfigs["Base Configs<br>(General Settings)"]
        DatasetConfigs["Dataset Configs<br>(Dataset-specific)"]
        ModelConfigs["Model Configs<br>(Architecture-specific)"]
        DiffusionConfigs["Diffusion Configs<br>(Diffusion Process)"]
        UserConfigs["User Experiment Configs"]
        
        BaseConfigs --> DatasetConfigs
        DatasetConfigs --> ModelConfigs
        ModelConfigs --> DiffusionConfigs
        DiffusionConfigs --> UserConfigs
    end
    
    subgraph "Config Parameter Categories"
        DataParams["Data Parameters<br>binary_data_dir, binarizer_cls"]
        ModelParams["Model Parameters<br>hidden_size, predictor_layers"]
        DiffusionParams["Diffusion Parameters<br>timesteps, K_step, gaussian_start"]
        TrainingParams["Training Parameters<br>max_updates, max_tokens"]
        LossParams["Loss Parameters<br>lambda_f0, lambda_uv"]
        
        UserConfigs --> DataParams
        UserConfigs --> ModelParams
        UserConfigs --> DiffusionParams
        UserConfigs --> TrainingParams
        UserConfigs --> LossParams
    end
```

Sources: [usr/configs/lj_ds_pndm.yaml](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml]()

### Configuration Inheritance

A configuration file can inherit from one or more base configurations using the `base_config` field:

```yaml
base_config:
  - ./lj_ds_beta6.yaml
```

This allows you to create modular configurations while reducing duplication. The system merges configurations in order, with later entries overriding earlier ones.

### Key Configuration Parameters

Here are some important configuration parameters by category:

#### Data Configuration
- `binary_data_dir`: Path to the binary dataset
- `binarizer_cls`: Class for data binarization

#### Model Configuration
- `hidden_size`: Hidden dimension size
- `predictor_layers`: Number of layers in predictors
- `rel_pos`: Whether to use relative positional encoding

#### Diffusion Configuration
- `gaussian_start`: Whether to start from Gaussian noise
- `timesteps`: Number of diffusion steps
- `K_step`: Number of sampling steps
- `max_beta`: Maximum noise level
- `pndm_speedup`: PNDM acceleration factor

#### Training Configuration
- `max_updates`: Maximum training updates
- `max_tokens`: Maximum tokens per batch
- `fs2_ckpt`: Path to pretrained FastSpeech2 checkpoint

#### Loss Weights
- `lambda_f0`: Weight for F0 loss
- `lambda_uv`: Weight for voiced/unvoiced loss
- `lambda_ph_dur`: Weight for phoneme duration loss

### Example Configurations

#### TTS with PNDM Acceleration

```yaml
base_config:
  - ./lj_ds_beta6.yaml

fs2_ckpt: ''
gaussian_start: True
max_beta: 0.02
timesteps: 1000
K_step: 1000
pndm_speedup: 10

pitch_type: frame
use_pitch_embed: false   # using diffusion to model pitch curve
lambda_f0: 0.
lambda_uv: 0.

max_updates: 320000
```

#### SVS with MIDI Input

```yaml
base_config:
  - usr/configs/popcs_ds_beta6.yaml
  - usr/configs/midi/cascade/opencs/opencpop_statis.yaml

binarizer_cls: data_gen.singing.binarize.OpencpopBinarizer
binary_data_dir: 'data/binary/opencpop-midi-dp'

use_midi: true
use_gt_f0: false
use_gt_dur: false
lambda_f0: 1.0
lambda_uv: 1.0
lambda_ph_dur: 1.0
lambda_sent_dur: 1.0
lambda_word_dur: 1.0

task_cls: usr.diffsinger_task.DiffSingerMIDITask
fs2_ckpt: 'checkpoints/0302_opencpop_fs_midi/model_ckpt_steps_160000.ckpt'

K_step: 60
max_updates: 160000
gaussian_start: false
```

Sources: [usr/configs/lj_ds_pndm.yaml](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml]()

## Training Process

DiffSinger's training process is orchestrated by the `BaseTrainer` class in conjunction with specific task implementations.

**Training Workflow**

```mermaid
sequenceDiagram
    participant User
    participant RunScript as tasks/run.py
    participant Task as DiffSingerTask
    participant Trainer as BaseTrainer
    participant Model
    participant DataLoader
    participant Checkpoint
    
    User->>RunScript: python tasks/run.py --config config.yaml
    RunScript->>Task: Initialize task
    Task->>Model: build_model()
    Task->>DataLoader: train_dataloader()
    Task->>Trainer: Configure trainer
    Trainer->>Task: fit(task)
    
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader-->>Trainer: Return batch
        Trainer->>Model: training_step(batch)
        Model-->>Trainer: Return {loss, metrics}
        Trainer->>Model: backward(loss)
        Trainer->>Model: optimizer_step()
        
        alt Validation interval reached
            Trainer->>DataLoader: Get validation batch
            Trainer->>Model: validation_step(batch)
            Model-->>Trainer: Return metrics
            Trainer->>Checkpoint: Maybe save checkpoint
        end
    end
```

Sources: [utils/pl_utils.py:1404-1461](), [utils/pl_utils.py:1527-1618]()

### Starting Training

To start a training job, use the `tasks/run.py` script with the appropriate configuration:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_pndm.yaml --exp_name ds_pndm_lj_1 --reset
```

Key command-line arguments:
- `--config`: Path to the configuration file
- `--exp_name`: Name of the experiment (for logging and checkpoints)
- `--reset`: Start training from scratch (ignore existing checkpoints)

### Monitoring Training Progress

Training progress is displayed in the console with tqdm progress bars. Metrics are logged at intervals specified by `log_save_interval` and `row_log_interval` in the trainer configuration.

### Checkpointing and Resuming

The system automatically saves checkpoints during training. To resume from the latest checkpoint, omit the `--reset` flag:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_pndm.yaml --exp_name ds_pndm_lj_1
```

Sources: [docs/README-TTS-pndm.md:28-32](), [utils/pl_utils.py:375-442]()

## Common Training Scenarios

### Text-to-Speech with PNDM

Training a DiffSpeech TTS model with PNDM acceleration:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_pndm.yaml --exp_name ds_pndm_lj_1 --reset
```

Key configuration aspects:
- Uses LJSpeech dataset
- Applies PNDM acceleration (`pndm_speedup: 10`)
- Uses 1000 diffusion steps with 1000 sampling steps
- Uses diffusion to model pitch curve (`use_pitch_embed: false`)

### SVS with MIDI Input (Cascade Model)

Training a DiffSinger SVS model with MIDI input:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/midi/cascade/opencs/ds60_rel.yaml --exp_name ds60_midi_1 --reset
```

Key configuration aspects:
- Uses Opencpop dataset
- Uses MIDI input (`use_midi: true`) instead of ground truth F0
- Starts from a pretrained FastSpeech2 model
- Uses 60 diffusion steps for faster training/inference
- Uses dedicated task class for MIDI processing

Sources: [docs/README-TTS-pndm.md:28-32](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml]()

## Advanced Configuration Options

### Gradient Accumulation

Gradient accumulation allows training with larger effective batch sizes by accumulating gradients over multiple batches:

```yaml
accumulate_grad_batches: 4  # Accumulate over 4 batches
```

You can also specify a schedule to change accumulation throughout training:

```yaml
accumulate_grad_batches:
  1: 4    # Use factor 4 from epoch 1
  100: 2  # Use factor 2 from epoch 100
```

Sources: [utils/pl_utils.py:348-372]()

### Distributed Training

For multi-GPU training, the system supports both DataParallel (DP) and DistributedDataParallel (DDP) backends:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 python tasks/run.py --config config.yaml --exp_name exp_name --distributed_backend ddp
```

The system automatically selects the appropriate distributed backend based on the available GPUs and configuration.

Sources: [utils/pl_utils.py:914-935](), [utils/pl_utils.py:938-994]()

### Learning Rate Scheduling

Learning rate scheduling is configured through the task's `configure_optimizers` method. The system supports various schedulers including step, exponential, and custom schedulers.

### Customizing Loss Functions

You can customize the weighting of different loss components through the configuration:

```yaml
lambda_f0: 1.0      # F0 (pitch) loss weight
lambda_uv: 1.0      # Voiced/unvoiced loss weight
lambda_ph_dur: 1.0  # Phoneme duration loss weight
```

Adjusting these weights allows you to prioritize different aspects of the model's performance.

Sources: [usr/configs/midi/cascade/opencs/ds60_rel.yaml:12-17]()

## Configuration Reference Table

| Parameter | Description | Example Value | Used In |
|-----------|-------------|--------------|---------|
| `gaussian_start` | Start diffusion from Gaussian noise | `True` | Diffusion setup |
| `timesteps` | Number of diffusion steps | `1000` | Diffusion setup |
| `K_step` | Number of sampling steps | `1000` | Diffusion sampling |
| `pndm_speedup` | PNDM acceleration factor | `10` | PNDM acceleration |
| `max_beta` | Maximum noise level | `0.02` | Diffusion schedule |
| `use_midi` | Use MIDI input | `true` | SVS MIDI training |
| `use_gt_f0` | Use ground truth F0 | `false` | SVS F0 modeling |
| `use_gt_dur` | Use ground truth durations | `false` | SVS duration modeling |
| `fs2_ckpt` | FastSpeech2 checkpoint path | `'checkpoints/...'` | Model initialization |
| `max_updates` | Maximum training updates | `320000` | Training duration |
| `rel_pos` | Use relative positional encoding | `true` | Model architecture |
| `predictor_layers` | Layers in predictor networks | `5` | Model architecture |
| `lambda_f0` | F0 loss weight | `1.0` | Loss calculation |
| `lambda_uv` | Voiced/unvoiced loss weight | `1.0` | Loss calculation |

Sources: [usr/configs/lj_ds_pndm.yaml](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml]()

## Training Hardware Requirements

Training DiffSinger models requires significant computational resources. Recommended hardware specifications:

- GPU: NVIDIA GPU with at least 16GB VRAM (e.g., RTX 3090, V100, A100)
- Memory: 32GB+ RAM
- Storage: Fast SSD with at least 100GB free space for datasets and checkpoints

Training times vary depending on the dataset size, model complexity, and hardware:
- TTS models: 2-5 days on a single high-end GPU
- SVS models: 3-7 days on a single high-end GPU

Multi-GPU training can significantly reduce training time and is recommended for larger models.
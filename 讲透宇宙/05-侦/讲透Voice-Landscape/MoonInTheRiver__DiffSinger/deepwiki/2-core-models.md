<!-- source: DeepWiki mcp.deepwiki.com · repo MoonInTheRiver/DiffSinger · page 2 Core Models · fetched 2026-12-09 -->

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


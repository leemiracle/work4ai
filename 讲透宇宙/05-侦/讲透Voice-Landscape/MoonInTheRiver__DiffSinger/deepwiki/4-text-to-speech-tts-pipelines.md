<!-- source: DeepWiki mcp.deepwiki.com · repo MoonInTheRiver/DiffSinger · page 4 Text-to-Speech (TTS) Pipelines · fetched 2026-12-09 -->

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


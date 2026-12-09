<!-- source: DeepWiki mcp.deepwiki.com · repo MoonInTheRiver/DiffSinger · page 1 Overview · fetched 2026-12-09 -->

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


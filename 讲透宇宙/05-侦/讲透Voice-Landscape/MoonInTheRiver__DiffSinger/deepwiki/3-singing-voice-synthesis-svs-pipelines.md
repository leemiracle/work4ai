<!-- source: DeepWiki mcp.deepwiki.com · repo MoonInTheRiver/DiffSinger · page 3 Singing Voice Synthesis (SVS) Pipelines · fetched 2026-12-09 -->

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


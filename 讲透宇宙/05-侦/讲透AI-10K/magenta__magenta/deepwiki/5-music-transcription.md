<!-- source: DeepWiki mcp.deepwiki.com · repo magenta/magenta · page 5 Music Transcription · fetched 2026-11-19 -->

# Music Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/README.md](magenta/models/README.md)
- [magenta/models/music_vae/README.md](magenta/models/music_vae/README.md)
- [magenta/models/music_vae/preprocess_tfrecord.py](magenta/models/music_vae/preprocess_tfrecord.py)
- [magenta/models/onsets_frames_transcription/README.md](magenta/models/onsets_frames_transcription/README.md)

</details>



## Purpose and Scope

This document provides an overview of the music transcription capabilities within the Magenta project. Music transcription in Magenta refers to the process of converting audio recordings into symbolic music notation (primarily MIDI format). The main focus is on the Onsets and Frames transcription system, which provides state-of-the-art piano and drum transcription with velocity estimation. For information about music generation models, see [Music Generation Models](#4).

> **Note**: The Magenta transcription repository is currently inactive and serves only as a supplement to published research papers. For current transcription work, see the MT3 project, which is housed in a separate repository.

Sources: [magenta/models/onsets_frames_transcription/README.md:1-3](), [magenta/models/README.md:18]()

## Transcription System Overview

### Core Architecture

The Onsets and Frames transcription system is the primary music transcription model in Magenta, designed to convert audio recordings into MIDI data by detecting and classifying musical events.

```mermaid
flowchart LR
    A["Audio Input"] -->|"Preprocessing"| B["Spectrograms"]
    B --> C["Acoustic Model"]
    
    C -->|"Frame Predictions"| D["Frame Network"]
    C -->|"Onset Predictions"| E["Onset Network"]
    C -->|"Offset Predictions"| F["Offset Network"]
    C -->|"Velocity Predictions"| G["Velocity Network"]
    
    D & E & F & G -->|"Post-processing"| H["NoteSequence"]
    H -->|"Output"| I["MIDI File"]
```

The system utilizes a dual-objective approach, focusing on:
1. Accurately detecting note onsets (beginnings of notes)
2. Classifying sustained frames (durations of notes)

This approach significantly improves the accuracy of piano transcription compared to previous methods.

Sources: [magenta/models/onsets_frames_transcription/README.md:5-7](), [magenta/models/onsets_frames_transcription/README.md:11-14]()

### Transcription Capabilities

Magenta's transcription system offers specialized models for different instruments:

| Transcription Type | Description | Trained On |
|-------------------|-------------|------------|
| Piano Transcription | Converts piano recordings to MIDI with velocity information | MAESTRO dataset |
| Drum Transcription | Converts drum recordings to MIDI with improved perceptual quality | Expanded Groove MIDI Dataset (E-GMD) |

Both systems can produce MIDI files that capture not only the notes or drum hits but also their dynamics (velocity) and precise timing.

Sources: [magenta/models/onsets_frames_transcription/README.md:15-22]()

## Data Flow in the Transcription System

```mermaid
flowchart TD
    A["Audio Recording (.wav)"] --> B["Onsets and Frames Model"]
    B --> C["Acoustic Model Processing"]
    
    subgraph "Neural Network Processing"
        C --> D1["Onset Detection"]
        C --> D2["Frame Classification"]
        C --> D3["Offset Detection"]
        C --> D4["Velocity Estimation"]
    end
    
    D1 & D2 & D3 & D4 --> E["Note Event Detection"]
    E --> F["NoteSequence Proto"]
    F --> G["MIDI Output"]
```

The transcription process converts audio input into a Magenta NoteSequence (the core data structure for representing music in Magenta), which can then be used for further musical tasks or exported as a standard MIDI file.

Sources: [magenta/models/onsets_frames_transcription/README.md:40-65]()

## Using the Transcription System

Magenta offers multiple ways to use the Onsets and Frames transcription system:

### 1. Piano Scribe Web App

The easiest way to try the piano transcription model is through the Piano Scribe web application, which allows you to transcribe audio files directly in your browser without installing any software.

Sources: [magenta/models/onsets_frames_transcription/README.md:31-33]()

### 2. Colab Notebook

Magenta provides a Colab Notebook for both piano and drum transcription models, enabling easy experimentation without local setup.

Sources: [magenta/models/onsets_frames_transcription/README.md:35-37]()

### 3. Command-line Transcription Script

For local transcription, Magenta offers a command-line script that works with pre-trained models.

#### Piano Transcription

```
MODEL_DIR=<path to directory containing checkpoint>
onsets_frames_transcription_transcribe \
  --model_dir="${MODEL_DIR}" \
  <piano_recording1.wav, piano_recording2.wav, ...>
```

#### Drum Transcription

```
MODEL_DIR=<path to directory containing checkpoint>
onsets_frames_transcription_transcribe \
  --model_dir="${MODEL_DIR}" \
  --config="drums" \
  <drums_recording1.wav, drums_recording2.wav, ...>
```

Pre-trained checkpoints are available for download:
- Piano transcription: Trained on the MAESTRO dataset
- Drum transcription: Trained on the E-GMD dataset

Sources: [magenta/models/onsets_frames_transcription/README.md:39-65]()

## Training Your Own Transcription Model

### Setup and Preparation

To train your own transcription model, you need to:

1. Set up the Magenta development environment
2. Download the appropriate dataset (MAESTRO for piano, E-GMD for drums)
3. Generate TFRecord files for training (or use pre-generated ones)

```mermaid
flowchart LR
    A["Raw Audio/MIDI Files"] --> B["Dataset Preparation"]
    B --> C["TFRecord Creation"]
    C --> D["Training Process"]
    D --> E["Model Checkpoint"]
    E --> F["Transcription Application"]
```

Sources: [magenta/models/onsets_frames_transcription/README.md:68-76](), [magenta/models/onsets_frames_transcription/README.md:79-112]()

### Training Process

For piano transcription using the MAESTRO dataset:

```
onsets_frames_transcription_train \
  --examples_path="${TRAIN_EXAMPLES}" \
  --model_dir="${RUN_DIR}" \
  --mode='train'
```

You can run simultaneous evaluation during training:

```
onsets_frames_transcription_infer \
  --examples_path="${TEST_EXAMPLES}" \
  --model_dir="${MODEL_DIR}" \
  --output_dir="${OUTPUT_DIR}" \
  --hparams="use_cudnn=false" \
  --eval_loop
```

For drum transcription, a similar process is used but with the `--config=drums` flag. The drums configuration also supports training on TPUs for accelerated performance.

Sources: [magenta/models/onsets_frames_transcription/README.md:135-194]()

### Inference and Evaluation

After training, you can evaluate your model using:

```
onsets_frames_transcription_infer \
  --model_dir="${MODEL_DIR}" \
  --examples_path="${TEST_EXAMPLES}" \
  --output_dir="${OUTPUT_DIR}"
```

TensorBoard can be used to analyze the performance metrics:

```
tensorboard --logdir="${OUTPUT_DIR}"
```

Sources: [magenta/models/onsets_frames_transcription/README.md:196-215]()

## Integration with Other Magenta Components

```mermaid
flowchart TD
    A["Magenta System"] --> B["Core Infrastructure"]
    A --> C["Music Representation"]
    A --> D["Music Generation Models"]
    A --> E["Music Transcription"]
    A --> F["Interfaces and Tools"]
    
    E --> E1["Onsets and Frames Transcription"]
    E --> E2["Piano Transcription"]
    E --> E3["Drum Transcription"]
    
    C ---|"Data Flow"| E
    E ---|"Outputs to"| D
    E ---|"Uses"| F
    
    subgraph "Transcription Pipeline"
        E1 --> T1["Audio Processing"]
        T1 --> T2["Neural Network Processing"]
        T2 --> T3["NoteSequence Generation"]
    end
```

The music transcription system interacts with other Magenta components:

1. Uses the NoteSequence data structure from the Music Representation system to store transcribed music
2. Can provide input to Music Generation Models for further creative processing
3. Utilizes shared interfaces and tools for data processing and model training

Sources: [magenta/models/README.md:1-26]()

## Related Research and Publications

The Onsets and Frames transcription system is based on several research papers:

1. **Onsets and Frames: Dual-Objective Piano Transcription**
   - Fundamental approach for piano transcription

2. **Enabling Factorized Piano Music Modeling and Generation with the MAESTRO Dataset**
   - Improved model with the introduction of the MAESTRO dataset

3. **Improving Perceptual Quality of Drum Transcription with the Expanded Groove MIDI Dataset**
   - Extension of the system for drum transcription using the E-GMD dataset

Additionally, the `align_fine` tool was open-sourced for high-performance fine alignment of sequences that are already coarsely aligned, as described in the MAESTRO paper.

Sources: [magenta/models/onsets_frames_transcription/README.md:9-29]()

## Alternative Implementations

In addition to the official Magenta implementation, there is a PyTorch implementation of Onsets and Frames by Jong Wook Kim, though it's not supported by the Magenta team.

Sources: [magenta/models/onsets_frames_transcription/README.md:27]()

---


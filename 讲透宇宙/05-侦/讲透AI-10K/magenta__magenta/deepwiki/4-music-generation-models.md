<!-- source: DeepWiki mcp.deepwiki.com · repo magenta/magenta · page 4 Music Generation Models · fetched 2026-11-19 -->

# Music Generation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/arbitrary_image_stylization/README.md](magenta/models/arbitrary_image_stylization/README.md)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py)
- [magenta/models/arbitrary_image_stylization/nza_model.py](magenta/models/arbitrary_image_stylization/nza_model.py)
- [magenta/models/image_stylization/README.md](magenta/models/image_stylization/README.md)
- [magenta/models/image_stylization/imagenet_data.py](magenta/models/image_stylization/imagenet_data.py)
- [magenta/models/nsynth/README.md](magenta/models/nsynth/README.md)
- [magenta/models/performance_rnn/README.md](magenta/models/performance_rnn/README.md)
- [magenta/models/rl_tuner/README.md](magenta/models/rl_tuner/README.md)
- [magenta/models/sketch_rnn/README.md](magenta/models/sketch_rnn/README.md)

</details>



This document provides an overview of the music generation models available in the Magenta system. It covers the various approaches to algorithmic music composition, including RNN-based models, latent space models, counterpoint models, and reinforcement learning models. For information about music transcription models, see [Music Transcription](#5).

## Overview of Music Generation Models

Magenta provides a diverse suite of generative models for music creation, each with different strengths and capabilities. These models can generate melodies, rhythms, multi-instrument compositions, and expressive performances.

```mermaid
flowchart TD
    A["Music Generation Models"] --> B["RNN-based Models"]
    A --> C["Latent Space Models"]
    A --> D["Counterpoint Models"]
    A --> E["Performance Models"]
    A --> F["Reinforcement Learning Models"]
    A --> G["Audio Synthesis Models"]

    B --> B1["Melody RNN"]
    B --> B2["Drums RNN"]
    B --> B3["Improv RNN"]
    B --> B4["Polyphony RNN"]
    
    C --> C1["MusicVAE"]
    
    D --> D1["Coconet"]
    
    E --> E1["Performance RNN"]
    E --> E2["Piano Genie"]
    
    F --> F1["RL Tuner"]
    
    G --> G1["NSynth"]
```

Sources: High-level system diagrams provided

## Data Flow Architecture

Before diving into specific models, it's important to understand the common data flow architecture used by all music generation models in Magenta:

```mermaid
flowchart LR
    A["Input Data<br>(MIDI/Audio)"] --> B["NoteSequence<br>Conversion"]
    B --> C["Model-Specific<br>Data Processing"]
    C --> D["Training Pipeline"]
    D --> E["Trained Model"]
    E --> F["Generation"]
    F --> G["Output Music<br>(MIDI/Audio)"]
    
    subgraph InputProcessing["Input Processing"]
    A
    B
    end
    
    subgraph ModelTraining["Model Training"]
    C
    D
    E
    end
    
    subgraph Application["Music Generation"]
    F
    G
    end
```

Sources: System diagrams provided

All models in Magenta work with a common data representation called `NoteSequence`, which is a protocol buffer used to store musical information. For more details on this fundamental data structure, see [Note Sequences](#3.1).

## RNN-based Models

### Performance RNN

Performance RNN generates polyphonic performances with dynamic expression and realistic timing. Unlike models that use fixed grid timing, Performance RNN can create music with natural, expressive timing and dynamics.

```mermaid
flowchart TD
    A["MIDI Performance"] --> B["Event Sequence Encoding"]
    B --> C["Performance RNN Model"]
    C --> D["Generated Event Sequence"]
    D --> E["Output MIDI Performance"]
    
    subgraph EventEncoding["Event Types"]
    F["NOTE_ON(pitch)"]
    G["NOTE_OFF(pitch)"]
    H["TIME_SHIFT(amount)"]
    I["VELOCITY(value)"]
    end
```

The model represents music using four types of events:
- `NOTE_ON(pitch)`: Start a note at the specified pitch
- `NOTE_OFF(pitch)`: End a note at the specified pitch
- `TIME_SHIFT(amount)`: Advance time by increments of 10ms (up to 1 second)
- `VELOCITY(value)`: Set the velocity for subsequent note-on events

This representation allows for more natural timing and dynamics compared to grid-based approaches. The model is implemented as an RNN that predicts the next event in a sequence.

#### Pre-trained Models

Performance RNN offers several pre-trained models:
- `performance`: Basic model with expressive timing
- `performance_with_dynamics`: Includes velocity changes in 32 bins
- `performance_with_dynamics_and_modulo_encoding`: Uses alternate circular encoding
- `density_conditioned_performance_with_dynamics`: Conditional model based on note density
- `pitch_conditioned_performance_with_dynamics`: Conditional model based on pitch class
- `multiconditioned_performance_with_dynamics`: Conditional model based on multiple factors

#### Usage Example

```bash
performance_rnn_generate \
  --config=performance_with_dynamics \
  --bundle_file=/path/to/performance_with_dynamics.mag \
  --output_dir=/tmp/performance_rnn/generated \
  --num_outputs=10 \
  --num_steps=3000 \
  --primer_melody="[60,62,64,65,67,69,71,72]"
```

Sources: [magenta/models/performance_rnn/README.md:1-151]()

### Other RNN Models

Magenta provides several other RNN-based models for specific musical tasks:

- **Melody RNN**: Generates monophonic melodies
- **Drums RNN**: Specializes in percussion patterns
- **Improv RNN**: Creates melodies that can respond to existing chord progressions
- **Polyphony RNN**: Generates polyphonic music with multiple simultaneous notes

Each of these models uses a similar RNN architecture but with specialized data representations and training objectives tailored to their specific musical domains.

Sources: System diagrams provided

## Latent Space Models

### MusicVAE

MusicVAE (Music Variational Autoencoder) learns a latent space representation of musical sequences, enabling powerful operations like interpolation, sampling, and attribute manipulation.

```mermaid
flowchart TD
    A["Input NoteSequence"] --> B["Encoder Network"]
    B --> C["Latent Vector z"]
    C --> D["Decoder Network"]
    D --> E["Output NoteSequence"]
    
    subgraph EncoderTypes["Encoder Architectures"]
    B1["Bidirectional LSTM Encoder"]
    B2["Hierarchical LSTM Encoder"]
    end
    
    subgraph DecoderTypes["Decoder Architectures"]
    D1["Categorical LSTM Decoder"]
    D2["Hierarchical LSTM Decoder"]
    end
    
    F["Optional Conditioning"] -.-> D
```

MusicVAE employs a sequence-to-sequence variational autoencoder architecture:
- The encoder converts musical sequences into a latent representation
- The latent space allows for smooth interpolation between different musical ideas
- The decoder reconstructs musical sequences from the latent representation

The model supports various configurations for different musical tasks (melodies, drum patterns, multi-instrument sequences) and can be conditioned on additional inputs.

Sources: System diagrams provided

## Counterpoint Models

### Coconet

Coconet is designed for counterpoint composition and harmonization. It can fill in missing parts of polyphonic music and harmonize melodies according to Bach-style counterpoint rules.

Unlike autoregressive models that generate music sequentially, Coconet uses a unique approach where it can generate any subset of voices given any other subset. This makes it particularly well-suited for tasks like "Bach-style" harmonization and counterpoint completion.

Sources: System diagrams provided

## Reinforcement Learning Models

### RL Tuner

RL Tuner enhances a recurrent neural network with reinforcement learning to create melodies that follow music theory rules.

```mermaid
flowchart TD
    A["Note RNN<br>(Trained on Data)"] --> B["RLTuner (DQN)"]
    
    subgraph RLComponents["RL Tuner Components"]
    C["Q-network<br>(initialized from Note RNN)"]
    D["Target-Q-network<br>(initialized from Note RNN)"]
    E["Reward RNN<br>(fixed Note RNN)"]
    F["Music Theory<br>Reward Functions"]
    end
    
    B --> G["Generated Melody"]
    
    C --> B
    D --> B
    E --> B
    F --> B
```

The RLTuner architecture combines:
1. A pre-trained RNN that has learned how to generate melodies from data
2. A Deep Q-Network (DQN) that learns to modify the RNN's output to satisfy music theory constraints
3. Music theory reward functions that encourage musical coherence, harmony, and structure

The system loads three copies of a Note RNN:
- Two for initializing the Q-network and Target-Q-network in the DQN algorithm
- One fixed copy (Reward RNN) to provide the data-learned probabilities as part of the reward function

This combination allows the model to maintain what it learned from data while encouraging adherence to music theory rules.

Sources: [magenta/models/rl_tuner/README.md:1-114]()

## Audio Synthesis Models

### NSynth

NSynth uses a WaveNet-based autoencoder to create new sounds at the audio waveform level, rather than working with MIDI or note data.

```mermaid
flowchart LR
    A["Audio Waveform"] --> B["WaveNet Encoder"]
    B --> C["Temporal Embeddings"]
    C --> D["WaveNet Decoder"]
    D --> E["Synthesized Audio"]
```

NSynth learns to encode and reconstruct audio samples, creating a latent space of timbres that can be manipulated and interpolated. The model works with raw audio data rather than symbolic representations like MIDI.

Two versions of the model are available:
- A baseline spectral autoencoder using spectrograms with FFT size 1024 and hop size 256
- A WaveNet autoencoder that trains on mu-law encoded waveform chunks

Sources: [magenta/models/nsynth/README.md:1-130]()

## Training and Using Music Generation Models

All Magenta music generation models follow a similar workflow:

1. **Data Preparation**: Convert MIDI or audio files to NoteSequences and preprocess for the specific model
2. **Training**: Train the model on prepared data
3. **Generation**: Use the trained model to generate new music

### Data Preparation

The first step is to convert music files into NoteSequences:

```bash
convert_dir_to_note_sequences \
  --input_dir=/path/to/midi/files \
  --output_file=/path/to/output/notesequences.tfrecord
```

Then, process the NoteSequences into model-specific training examples:

```bash
<model_name>_create_dataset \
  --config=<config> \
  --input=/path/to/notesequences.tfrecord \
  --output_dir=/path/to/sequence_examples \
  --eval_ratio=0.10
```

### Training

Train the model on the prepared data:

```bash
<model_name>_train \
  --config=<config> \
  --run_dir=/path/to/logdir \
  --sequence_example_file=/path/to/training_examples.tfrecord
```

### Generation

Generate music with the trained model:

```bash
<model_name>_generate \
  --config=<config> \
  --run_dir=/path/to/logdir/run1 \
  --output_dir=/path/to/generated \
  --num_outputs=10 \
  --primer_melody="[60,62,64]"
```

Most models also provide pre-trained checkpoints so you can start generating music immediately without training your own model.

Sources: [magenta/models/performance_rnn/README.md:76-151]()

## Model Comparison

The following table summarizes the key differences between Magenta's music generation models:

| Model | Music Representation | Architecture | Strengths | Use Cases |
|-------|---------------------|--------------|-----------|-----------|
| Performance RNN | Event sequences (note on/off, time shift, velocity) | RNN | Expressive timing and dynamics | Solo piano performances |
| Melody RNN | Quantized note events | RNN | Simple melodic generation | Lead melody creation |
| Drums RNN | Drum hit events | RNN | Rhythm pattern generation | Drum track creation |
| MusicVAE | Varies by configuration | Seq2Seq VAE | Interpolation, sampling, structure | Multi-bar melodies, bass lines, drum patterns |
| Coconet | Counterpoint grid | CNN | Harmonization, voice completion | Bach-style composition, harmonizing melodies |
| RL Tuner | Note events | RNN + DQN | Music theory rule adherence | Theory-compliant melodies |
| NSynth | Raw audio waveforms | WaveNet autoencoder | Timbre synthesis and interpolation | Creating new instrument sounds |

Sources: All README files and system diagrams

## Conclusion

Magenta provides a diverse ecosystem of music generation models, each with different capabilities and suitable for different creative applications. These models can be used individually or combined to create complex musical systems. The common data formats and processing pipelines make it possible to chain models together or create hybrid systems that leverage multiple models' strengths.

For information about how these music generation models fit into the larger Magenta system, see [Overview](#1). For details on the foundational data structures used by these models, see [Note Sequences](#3.1).

---


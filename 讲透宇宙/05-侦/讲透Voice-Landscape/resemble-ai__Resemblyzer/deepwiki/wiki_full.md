# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to Resemblyzer, a Python library designed for voice analysis through deep learning. Resemblyzer enables the extraction of high-level representations (embeddings) from voice recordings that capture the unique characteristics of a speaker's voice.

For detailed installation instructions, see [Installation & Setup](#2). For in-depth information about the core architecture, see [Core Architecture](#3).

## Purpose and Capabilities

Resemblyzer allows you to derive a 256-value vector (embedding) that summarizes the voice characteristics in a speech audio file. These embeddings serve as a foundation for various voice analysis applications:

- **Voice similarity measurement**: Compare different voices and quantify their similarity
- **Speaker verification**: Create voice profiles to authenticate speakers
- **Speaker diarization**: Identify who is speaking when in multi-speaker recordings
- **Fake speech detection**: Verify if speech is legitimate or synthesized
- **Feature extraction for ML**: Use embeddings as input features for other machine learning tasks
- **Component analysis**: Analyze voice characteristics like accent, tone, and gender

The library is optimized for speed (approximately 1000x real-time on a GTX 1080) and can run on both CPU and GPU. While it performs best with English speech, it can handle other languages with decent results.

Sources: [README.md:1-41]()

## System Architecture

The Resemblyzer system consists of several interconnected components that work together to process audio and generate voice embeddings.

```mermaid
graph TD
    subgraph "Core Components"
        VE["VoiceEncoder"] --> |"Uses"| PT["Pretrained Model"]
        VE --> |"Processes"| MS["Mel Spectrograms"]
        AP["Audio Processing"] --> |"Generates"| MS
        AP --> |"Uses"| VAD["Voice Activity Detection"]
        AP --> |"Uses"| NV["Normalization"]
    end
    
    subgraph "User Interface"
        UI["User Code"] --> |"Calls"| VE
        UI --> |"Calls"| AP
        UI --> |"Uses"| DEMO["Demo Applications"]
    end
    
    subgraph "Applications"
        EMB["Voice Embeddings"] --> VS["Voice Similarity"]
        EMB --> SD["Speaker Diarization"]
        EMB --> FD["Fake Detection"]
        EMB --> SC["Speaker Clustering"]
        EMB --> VP["Voice Projection"]
    end
    
    VE --> |"Produces"| EMB
```

The system is built around the `VoiceEncoder` class, which takes preprocessed audio as input and outputs voice embeddings. These embeddings can then be used for various applications demonstrated in the provided demo scripts.

Sources: [README.md:29-41]()

## Data Flow Pipeline

The following diagram illustrates how audio data flows through the Resemblyzer system:

```mermaid
flowchart LR
    subgraph "Input"
        RAW["Raw Audio File"]
    end
    
    subgraph "Preprocessing"
        PW["preprocess_wav"]
        NV["normalize_volume"]
        TLS["trim_long_silences"]
        RAW --> PW
        PW --> NV
        PW --> TLS
    end
    
    subgraph "Feature Extraction"
        WTM["wav_to_mel_spectrogram"]
        MEL["Mel Spectrogram"]
        PW --> WTM
        WTM --> MEL
    end
    
    subgraph "Encoding"
        VE["VoiceEncoder"]
        EU["embed_utterance"]
        ES["embed_speaker"]
        MEL --> VE
        VE --> EU
        VE --> ES
        EU --> EMB["Voice Embedding"]
        ES --> SEMB["Speaker Embedding"]
    end
    
    subgraph "Applications"
        EMB --> SIM["Similarity Analysis"]
        EMB --> DIAR["Speaker Diarization"]
        EMB --> PROJ["Embedding Projection"]
        EMB --> CLUST["Speaker Clustering"]
        EMB --> FAKE["Fake Speech Detection"]
    end
```

The pipeline begins with raw audio, which is preprocessed to normalize volume and remove silences. The preprocessed audio is converted to mel spectrograms, which serve as input to the voice encoder. The encoder produces embeddings that can be used for various applications.

Sources: [README.md:45-58]()

## Code Example

Here's a simple example of how to use Resemblyzer to generate a voice embedding:

```python
from resemblyzer import VoiceEncoder, preprocess_wav
from pathlib import Path
import numpy as np

fpath = Path("path_to_an_audio_file")
wav = preprocess_wav(fpath)  # Preprocess the audio file

encoder = VoiceEncoder()  # Initialize the voice encoder
embed = encoder.embed_utterance(wav)  # Generate embedding
```

This example demonstrates the basic workflow: load and preprocess an audio file, initialize the voice encoder, and generate an embedding.

Sources: [README.md:44-58]()

## Applications

Resemblyzer supports several voice analysis applications, each demonstrated by example scripts in the repository:

| Application | Description | Demo |
|-------------|-------------|------|
| Cross-similarity | Compare utterances from different speakers to measure similarity | demo01_similarity.py |
| Speaker diarization | Identify who is speaking when in a conversation | demo02_diarization.py |
| Embedding projection | Visualize voice embeddings in 2D space to observe clustering patterns | demo03_projection.py |
| Speaker clustering | Group speakers based on voice characteristics | demo04_clustering.py |
| Fake speech detection | Detect synthesized or fake speech by comparing to reference audio | demo05_fake_speech_detection.py |

These applications showcase the versatility of the voice embeddings generated by Resemblyzer, from speaker identification to fake speech detection.

For detailed information on each application, see [Applications](#5).

Sources: [README.md:5-28]()

## Voice Encoder Architecture

The `VoiceEncoder` class is the central component of Resemblyzer, responsible for generating voice embeddings:

```mermaid
graph TD
    subgraph "VoiceEncoder"
        IN["Mel Spectrogram Input"]
        LSTM["LSTM Network"]
        LINEAR["Linear Layer"]
        RELU["ReLU Activation"]
        L2["L2 Normalization"]
        OUT["Voice Embedding Output"]
        
        IN --> LSTM
        LSTM --> LINEAR
        LINEAR --> RELU
        RELU --> L2
        L2 --> OUT
    end
    
    subgraph "Parameters"
        HPARAMS["Hyperparameters"]
        MODEL["Pretrained Model"]
    end
    
    HPARAMS -.-> LSTM
    HPARAMS -.-> LINEAR
    MODEL -.-> LSTM
    MODEL -.-> LINEAR
```

The encoder processes mel spectrograms through an LSTM network, followed by a linear layer, ReLU activation, and L2 normalization to produce the final embedding. The model is based on the paper "Generalized End-To-End Loss for Speaker Verification" and comes pretrained with Resemblyzer.

For more details on the `VoiceEncoder` class, see [VoiceEncoder](#3.1).

Sources: [README.md:63-64]()

## Performance and Limitations

Resemblyzer offers:

- Fast execution (~1000x real-time on a GTX 1080 GPU)
- Minimum processing time of 10ms for I/O operations
- Support for both CPU and GPU execution
- Robustness to noise
- Best performance with English language audio

The library can be used as a standalone tool for voice analysis or integrated into larger systems as a feature extractor or perceptual loss function for deep learning models.

Sources: [README.md:41-42]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements_demos.txt](requirements_demos.txt)
- [requirements_package.txt](requirements_package.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and configuring the Resemblyzer library on your system. Resemblyzer is a Python library for voice analysis that requires specific dependencies to function properly. For an overview of what Resemblyzer does and its capabilities, see [Overview](#1).

## System Requirements

Before installing Resemblyzer, ensure your system meets the following requirements:

- Python 3.5 or higher
- pip (Python package installer)
- Sufficient disk space for dependencies and the pretrained model

Sources: [setup.py:16-16]()

## Installation Methods

### Installing with pip

The simplest way to install Resemblyzer is using pip:

```bash
pip install Resemblyzer
```

This will automatically install Resemblyzer along with all its required dependencies.

### Installing from source

For development purposes or to get the latest updates, you can install Resemblyzer directly from the GitHub repository:

```bash
git clone https://github.com/resemble-ai/Resemblyzer.git
cd Resemblyzer
pip install -e .
```

Sources: [setup.py:9-29]()

## Core Dependencies

Resemblyzer depends on the following Python packages:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| librosa | 0.9.1 | Audio loading and processing |
| numpy | 1.20.0 | Numerical computations |
| webrtcvad | 2.0.10 | Voice activity detection |
| torch | 1.0.1 | Deep learning framework |
| scipy | 1.2.1 | Scientific computing |
| typing | - | Type annotations |

These dependencies are automatically installed when you install Resemblyzer using pip.

Sources: [requirements_package.txt:1-6]()

## Additional Dependencies for Demos

If you want to run the demos included with Resemblyzer, you'll need additional packages:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| matplotlib | 3.0.0 | Visualization |
| sounddevice | - | Audio playback |
| tqdm | - | Progress bars |
| umap-learn | - | Dimensionality reduction for visualization |

To install these additional dependencies:

```bash
pip install -r requirements_demos.txt
```

Sources: [requirements_demos.txt:1-10]()

## Verifying Installation

After installation, you can verify that Resemblyzer is correctly installed by running a simple test in Python:

```python
from resemblyzer import VoiceEncoder

# Create an instance of the VoiceEncoder
encoder = VoiceEncoder()

print("Resemblyzer successfully installed!")
```

If this runs without errors, Resemblyzer is properly installed.

## Installation Architecture

### Package Installation Process

```mermaid
graph TD
    User["User"] -->|"pip install Resemblyzer"| PipManager["pip Package Manager"]
    PipManager --> CoreDeps["Install Core Dependencies"]
    PipManager --> ResemblyzerPkg["Install Resemblyzer Package"]
    ResemblyzerPkg -->|"Includes"| PretrainedModel["pretrained.pt Model"]
    
    CoreDeps --> Librosa["librosa >= 0.9.1"]
    CoreDeps --> NumPy["numpy >= 1.20.0"]
    CoreDeps --> WebRTCVAD["webrtcvad >= 2.0.10"]
    CoreDeps --> PyTorch["torch >= 1.0.1"]
    CoreDeps --> SciPy["scipy >= 1.2.1"]
    CoreDeps --> Typing["typing"]
    
    User -->|"pip install -r requirements_demos.txt"| DemoDeps["Install Demo Dependencies"]
    DemoDeps --> MatPlotLib["matplotlib >= 3.0.0"]
    DemoDeps --> SoundDevice["sounddevice"]
    DemoDeps --> TQDM["tqdm"]
    DemoDeps --> UMAP["umap-learn"]
```

Sources: [setup.py:9-29](), [requirements_package.txt:1-6](), [requirements_demos.txt:1-10]()

### Dependencies Relationship

```mermaid
graph LR
    ResemblyzerPkg["Resemblyzer Package (setup.py)"] --> CoreDepsFile["requirements_package.txt"]
    CoreDepsFile --> LibrosaDep["librosa (Audio Processing)"]
    CoreDepsFile --> NumPyDep["numpy (Numerical Computation)"]
    CoreDepsFile --> WebRTCVADDep["webrtcvad (Voice Activity Detection)"]
    CoreDepsFile --> PyTorchDep["torch (Deep Learning)"]
    CoreDepsFile --> SciPyDep["scipy (Scientific Computing)"]
    CoreDepsFile --> TypingDep["typing (Type Annotations)"]
    
    DemoApps["Demo Applications (demo*.py)"] --> ResemblyzerPkg
    DemoApps --> DemoDepsFile["requirements_demos.txt"]
    DemoDepsFile --> MatPlotLibDep["matplotlib (Visualization)"]
    DemoDepsFile --> SoundDeviceDep["sounddevice (Audio Playback)"]
    DemoDepsFile --> TQDMDep["tqdm (Progress Bars)"]
    DemoDepsFile --> UMAPDep["umap-learn (Dimensionality Reduction)"]
```

Sources: [setup.py:16-17](), [requirements_package.txt:1-6](), [requirements_demos.txt:1-10]()

## Troubleshooting

### Common Installation Issues

1. **PyTorch Installation Failures**:
   - PyTorch installation might fail if you're using an incompatible CUDA version.
   - Solution: Install PyTorch separately following instructions at the official PyTorch website.

2. **Librosa Backend Issues**:
   - Librosa may have issues with certain audio backends.
   - Solution: Install additional audio backends like `ffmpeg` or `soundfile`.

3. **WebRTCVAD Compilation Errors**:
   - WebRTCVAD might require compilation tools.
   - Solution: Install build essentials (`build-essential` on Ubuntu, `Visual C++ Build Tools` on Windows).

For additional issues or questions about Resemblyzer's functionality, see [API Reference](#7).

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemblyzer/__init__.py](resemblyzer/__init__.py)
- [resemblyzer/hparams.py](resemblyzer/hparams.py)

</details>



This page provides a detailed overview of Resemblyzer's core architectural components and how they interact to convert audio input into voice embeddings. For specific details about the VoiceEncoder class, see [VoiceEncoder](#3.1), and for audio preprocessing functions, see [Audio Processing](#3.2).

## System Overview

Resemblyzer's architecture consists of three primary components that work together to process audio and generate voice embeddings:

```mermaid
graph TD
    subgraph "Core Components"
        VE["VoiceEncoder class"]
        AP["Audio Processing functions"]
        HP["Hyperparameters"]
    end
    
    Audio["Audio input"] --> AP
    AP --> ProcessedAudio["Processed waveform"]
    ProcessedAudio --> MelSpec["Mel spectrogram"]
    MelSpec --> VE
    HP --> VE
    HP --> AP
    VE --> Embedding["Voice embedding (256d vector)"]
    
    Embedding --> Applications["Applications"]
```

Sources: [resemblyzer/__init__.py:3-6](), [resemblyzer/hparams.py](), [README.md:1-2]()

## Core Components

### 1. Voice Encoder

The VoiceEncoder is the central class that takes processed audio features and outputs a fixed-dimensional embedding vector. It implements a deep learning model based on the approach described in "Generalized End-To-End Loss for Speaker Verification" paper.

Key characteristics:
- Produces 256-dimensional embeddings
- Uses a pre-trained PyTorch model
- Runs on either CPU or GPU
- Processes at approximately 1000x real-time on modern GPUs

Sources: [resemblyzer/__init__.py:6](), [resemblyzer/voice_encoder.py](), [README.md:41-42](), [README.md:63-64]()

### 2. Audio Processing

Audio processing functions prepare raw audio for the voice encoder through several preprocessing steps. These functions ensure audio is in the correct format, properly normalized, and cleaned of silence.

Key functions:
- `preprocess_wav`: Main preprocessing pipeline
- `normalize_volume`: Adjusts audio to a consistent volume level
- `trim_long_silences`: Removes silent portions using Voice Activity Detection (VAD)
- `wav_to_mel_spectrogram`: Converts waveform to mel spectrogram features

Sources: [resemblyzer/__init__.py:3-4](), [README.md:46-58]()

### 3. Hyperparameters

Hyperparameters control the behavior of both the VoiceEncoder and audio processing functions. These are defined as constants and affect everything from audio sampling rates to model architecture details.

Categories of hyperparameters:
- Mel-filterbank parameters
- Audio processing parameters
- Voice Activation Detection parameters
- Audio normalization parameters
- Model architecture parameters

Sources: [resemblyzer/hparams.py](), [resemblyzer/__init__.py:5]()

## Data Flow Pipeline

The following diagram illustrates how data flows through the Resemblyzer system:

```mermaid
flowchart LR
    subgraph "Input"
        RAW["Raw audio file/array"]
    end
    
    subgraph "Audio Processing"
        PREPROC["preprocess_wav()"]
        NORM["normalize_volume()"]
        VAD["trim_long_silences()"]
        MEL["wav_to_mel_spectrogram()"]
    end
    
    subgraph "Voice Encoder"
        ENCODER["VoiceEncoder.embed_utterance()"]
    end
    
    subgraph "Output"
        EMBED["Voice embedding (256d)"]
    end
    
    RAW --> PREPROC
    PREPROC --> NORM
    PREPROC --> VAD
    PREPROC --> PROCESSED["Processed waveform (16kHz)"]
    PROCESSED --> MEL
    MEL --> MELSPEC["Mel spectrogram"]
    MELSPEC --> ENCODER
    ENCODER --> EMBED
```

Sources: [README.md:46-58](), [resemblyzer/__init__.py:3-6]()

## Audio Processing Pipeline Details

The audio processing pipeline converts raw audio into a format suitable for the voice encoder:

```mermaid
graph TD
    subgraph "Audio Processing Pipeline"
        AudioInput["Audio input (file path or array)"] --> PreprocessWav["preprocess_wav()"]
        
        PreprocessWav --> Load["Load audio (if path)"]
        PreprocessWav --> NormalizeVolume["normalize_volume()"]
        PreprocessWav --> TrimSilences["trim_long_silences()"]
        
        NormalizeVolume --> TargetdBFS["Target -30 dBFS"]
        TrimSilences --> WebRTCVAD["WebRTC VAD algorithm"]
        
        Load --> ProcessedWav["Processed waveform (16kHz)"]
        NormalizeVolume --> ProcessedWav
        TrimSilences --> ProcessedWav
        
        ProcessedWav --> MelGeneration["wav_to_mel_spectrogram()"]
        MelGeneration --> WindowSize["Window length: 25ms"]
        MelGeneration --> StepSize["Step size: 10ms"]
        MelGeneration --> NumChannels["40 mel channels"]
        
        WindowSize --> MelFeatures["Mel spectrogram"]
        StepSize --> MelFeatures
        NumChannels --> MelFeatures
    end
```

Sources: [resemblyzer/audio.py](), [resemblyzer/hparams.py:2-9](), [resemblyzer/hparams.py:15-26]()

## Voice Encoder Architecture

The VoiceEncoder implements a specialized neural network architecture:

```mermaid
graph TD
    subgraph "Voice Encoder Model Architecture"
        Input["Input: Mel spectrogram"] --> LSTM["LSTM (3 layers)"]
        LSTM --> Hidden["Hidden state (256 dimensions)"]
        Hidden --> Linear["Linear projection"]
        Linear --> ReLU["ReLU activation"]
        ReLU --> L2Norm["L2 normalization"]
        L2Norm --> Embedding["Voice embedding (256d)"]
        
        Params["Hyperparameters"] -.-> LSTM
        Params -.-> Linear
        PretrainedModel["pretrained.pt model"] -.-> LSTM
        PretrainedModel -.-> Linear
    end
```

Key architectural details:
- 3-layer LSTM network
- 256-dimensional hidden size
- 256-dimensional embedding size
- Uses ReLU activation and L2 normalization

Sources: [resemblyzer/hparams.py:29-33](), [README.md:63-64]()

## Embedding Generation Methods

The VoiceEncoder provides two primary methods for generating embeddings:

| Method | Purpose | Usage Scenario |
|--------|---------|----------------|
| `embed_utterance` | Generates an embedding for a single audio segment | Short clips, individual utterances |
| `embed_speaker` | Averages embeddings from multiple utterances | Speaker verification, creating a speaker profile |

Example usage:

```python
encoder = VoiceEncoder()
# For a single utterance
embed = encoder.embed_utterance(wav)
# For multiple utterances from the same speaker
embed = encoder.embed_speaker(wavs)
```

Sources: [README.md:46-58](), [README.md:31-34]()

## Integration with Applications

The core architecture serves as the foundation for various applications:

```mermaid
flowchart LR
    subgraph "Core Architecture"
        CoreComponents["VoiceEncoder + Audio Processing"]
    end
    
    CoreComponents --> Embeddings["Voice Embeddings"]
    
    Embeddings --> App1["Voice Similarity Metrics"]
    Embeddings --> App2["Speaker Verification"]
    Embeddings --> App3["Speaker Diarization"]
    Embeddings --> App4["Fake Speech Detection"]
    Embeddings --> App5["Feature Extraction"]
    
    App1 -.-> Demo1["demo01_similarity.py"]
    App3 -.-> Demo2["demo02_diarization.py"]
    App5 -.-> Demo3["demo03_projection.py"]
    App5 -.-> Demo4["demo04_clustering.py"]
    App4 -.-> Demo5["demo05_fake_speech_detection.py"]
```

Sources: [README.md:5-25](), [README.md:29-40]()

## Technical Performance

Resemblyzer's core architecture is designed for both efficiency and robustness:

- Processing speed: ~1000x real-time on a GTX 1080 GPU
- Minimum processing time: 10ms (due to I/O operations)
- Can run on both CPU and GPU
- Robust to background noise
- Optimized for English but can work with other languages
- Memory footprint: Lightweight (model size ~100MB)

Sources: [README.md:41-42](), [README.md:3]()

## Code Example

Below is a minimal example showing how the core architecture components interact:

```python
from resemblyzer import VoiceEncoder, preprocess_wav
from pathlib import Path
import numpy as np

# Audio processing
fpath = Path("path_to_an_audio_file")
wav = preprocess_wav(fpath)

# Voice encoding
encoder = VoiceEncoder()
embed = encoder.embed_utterance(wav)
```

Sources: [README.md:46-58]()

---

# Page: VoiceEncoder

# VoiceEncoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemblyzer/pretrained.pt](resemblyzer/pretrained.pt)
- [resemblyzer/voice_encoder.py](resemblyzer/voice_encoder.py)

</details>



The VoiceEncoder is the central component of the Resemblyzer system responsible for generating high-level voice embeddings from audio input. It creates a summary vector of 256 values that characterizes a speaker's voice, enabling various voice analysis applications such as speaker verification, diarization, and similarity detection.

For information about audio preprocessing before using the VoiceEncoder, see [Audio Processing](#3.2).

## Purpose

The VoiceEncoder serves as the neural network component that converts processed audio (in the form of mel spectrograms) into voice embeddings. These embeddings capture the unique characteristics of a speaker's voice in a fixed-length vector, which can then be used for comparison and analysis.

## Architecture

```mermaid
classDiagram
    class VoiceEncoder {
        +lstm: LSTM
        +linear: Linear
        +relu: ReLU
        +device: torch.device
        +__init__(device, verbose, weights_fpath)
        +forward(mels)
        +compute_partial_slices(n_samples, rate, min_coverage)
        +embed_utterance(wav, return_partials, rate, min_coverage)
        +embed_speaker(wavs, **kwargs)
    }
```

The VoiceEncoder is implemented as a PyTorch module (`nn.Module`) with the following components:

- **LSTM Network**: Processes sequential mel spectrogram data
- **Linear Layer**: Projects the LSTM output to the embedding dimension
- **ReLU Activation**: Applies non-linearity to ensure positive values
- **L2 Normalization**: Ensures the embeddings lie on a unit hypersphere

Sources: [resemblyzer/voice_encoder.py:10-64]()

### Neural Network Details

The neural network architecture consists of:

1. An LSTM network with:
   - Input size: `mel_n_channels` (defined in hyperparameters)
   - Hidden size: `model_hidden_size` (defined in hyperparameters)
   - Number of layers: `model_num_layers` (defined in hyperparameters)

2. A linear projection layer from `model_hidden_size` to `model_embedding_size`

3. A ReLU activation function to ensure embeddings have non-negative values

4. L2 normalization to scale the embeddings to unit length

Sources: [resemblyzer/voice_encoder.py:21-24](), [resemblyzer/voice_encoder.py:52-64]()

## Data Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        A["Audio WAV"] --> B["preprocess_wav()"]
        B --> C["wav_to_mel_spectrogram()"]
        C --> D["Mel Spectrogram"]
    end
    
    subgraph "VoiceEncoder Processing"
        D --> E["Split into partials"]
        E --> F["Forward through model"]
        F --> G["Average partials"]
        G --> H["L2 normalize"]
        H --> I["Voice Embedding"]
    end
```

The complete data flow from raw audio to voice embedding involves:

1. Audio preprocessing (handled outside VoiceEncoder)
2. Converting preprocessed audio to mel spectrograms
3. Splitting the audio into partial utterances
4. Running each partial utterance through the neural network
5. Averaging the embeddings from partial utterances
6. L2 normalizing the result to produce the final embedding

Sources: [resemblyzer/voice_encoder.py:119-164]()

## Core Methods

### Initialization

The `__init__` method:
- Initializes the neural network components
- Sets up the device (CPU or CUDA)
- Loads the pretrained model weights

```python
encoder = VoiceEncoder()  # Uses default pretrained model on automatic device selection
# or
encoder = VoiceEncoder(device="cpu", weights_fpath="path/to/custom/model.pt")
```

Sources: [resemblyzer/voice_encoder.py:12-49]()

### Forward Method

The `forward` method implements the neural network's forward pass:

```mermaid
flowchart LR
    A["Mel Spectrograms"] --> B["LSTM"]
    B --> C["Final Hidden State"]
    C --> D["Linear Layer"]
    D --> E["ReLU Activation"]
    E --> F["L2 Normalization"]
    F --> G["Embeddings"]
```

This method:
- Takes mel spectrograms as input
- Passes them through the LSTM layers
- Takes the final hidden state of the last layer
- Projects it through the linear layer and applies ReLU
- L2 normalizes the result to produce embeddings

Sources: [resemblyzer/voice_encoder.py:51-64]()

### Embedding Utterances

The `embed_utterance` method:
- Divides an utterance into partial utterances using `compute_partial_slices`
- Computes embeddings for each partial utterance
- Averages these embeddings and normalizes to create the final utterance embedding

```mermaid
flowchart TD
    A["Waveform"] --> B["Compute Partial Slices"]
    B --> C["Split into Partials"]
    C --> D["Convert to Mel Spectrograms"]
    D --> E["Forward through Model"]
    E --> F["Partial Embeddings"]
    F --> G["Average Embeddings"]
    G --> H["L2 Normalize"]
    H --> I["Final Utterance Embedding"]
```

Parameters:
- `wav`: Preprocessed waveform array
- `return_partials`: Whether to return partial embeddings and slices
- `rate`: How many partial utterances per second (default: 1.3)
- `min_coverage`: Threshold for including the last partial utterance (default: 0.75)

Sources: [resemblyzer/voice_encoder.py:119-164]()

### Computing Partial Slices

The `compute_partial_slices` method:
- Calculates where to split an utterance into partial utterances
- Ensures that partial utterances cover the entire original utterance
- Returns slices for both waveform and corresponding mel spectrogram

Parameters:
- `n_samples`: Number of samples in the waveform
- `rate`: Partial utterances per second
- `min_coverage`: Minimum coverage threshold

Sources: [resemblyzer/voice_encoder.py:67-117]()

### Embedding Speakers

The `embed_speaker` method:
- Takes multiple utterances (presumably from the same speaker)
- Embeds each utterance using `embed_utterance`
- Averages the embeddings and normalizes to create a speaker embedding

This method is useful for creating a more robust representation of a speaker's voice characteristics by averaging across multiple utterances.

Sources: [resemblyzer/voice_encoder.py:166-177]()

## Usage Examples

Basic usage for embedding a single utterance:

```python
from resemblyzer import VoiceEncoder, preprocess_wav
from pathlib import Path

# Load and preprocess the audio
wav_path = Path("path/to/audio.wav")
wav = preprocess_wav(wav_path)

# Create the encoder and embed the utterance
encoder = VoiceEncoder()
embedding = encoder.embed_utterance(wav)

# embedding is now a numpy array of shape (model_embedding_size,)
# typically 256 dimensions, normalized to unit length
```

Usage for embedding a speaker (multiple utterances):

```python
# List of preprocessed waveforms from the same speaker
wavs = [preprocess_wav(Path(f)) for f in audio_file_paths]

# Create a speaker embedding
speaker_embedding = encoder.embed_speaker(wavs)
```

Sources: [README.md:44-58]()

## Integration with Other Components

```mermaid
graph TD
    A["Client Code"] --> B["VoiceEncoder"]
    B --> C["audio.py"]
    B --> D["hparams.py"]
    B --> E["pretrained.pt"]
    
    subgraph "Applications"
        F["Speaker Verification"]
        G["Speaker Diarization"]
        H["Voice Similarity Analysis"]
        I["Fake Speech Detection"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
```

The VoiceEncoder interacts with:
- `audio.py`: For converting waveforms to mel spectrograms
- `hparams.py`: For accessing hyperparameters
- `pretrained.pt`: The pretrained model weights

The embeddings generated by VoiceEncoder are used in various applications:
- Speaker verification
- Speaker diarization
- Voice similarity analysis
- Fake speech detection
- Voice embedding visualization and clustering

Sources: [resemblyzer/voice_encoder.py:1-3](), [README.md:29-41]()

## Performance Characteristics

- Fast execution: ~1000x real-time on a GTX 1080
- Minimum of 10ms for I/O operations
- Can run on both CPU and GPU
- Robust to noise
- Works best on English language

Sources: [README.md:41-41]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemblyzer/audio.py](resemblyzer/audio.py)

</details>



## Overview

The Audio Processing module in Resemblyzer is responsible for transforming raw audio inputs into a standardized format suitable for the voice encoder. This preprocessing is crucial for generating reliable and consistent voice embeddings. The module handles tasks such as audio normalization, silence removal, and conversion to mel spectrograms.

For information about how these processed audio signals are used to generate voice embeddings, see [VoiceEncoder](#3.1).

Sources: [resemblyzer/audio.py:13-39]()

## Audio Processing Pipeline

The following diagram illustrates the complete audio processing pipeline in Resemblyzer:

```mermaid
flowchart LR
    subgraph "Input Sources"
        audioFile["Audio File Path"]
        wavArray["Raw Waveform Array"]
    end

    subgraph "Preprocessing: preprocess_wav()"
        loadAudio["Load Audio"]
        resample["Resample to 16kHz"]
        normalize["normalize_volume()"]
        trimSilence["trim_long_silences()"]
    end

    subgraph "Feature Extraction: wav_to_mel_spectrogram()"
        melSpec["Convert to Mel Spectrogram"]
    end

    audioFile --> loadAudio
    wavArray --> resample
    loadAudio --> resample
    resample --> normalize
    normalize --> trimSilence
    trimSilence --> processedWav["Processed Waveform"]
    processedWav --> melSpec
    melSpec --> melFeatures["Mel Spectrogram Features"]
    melFeatures --> VoiceEncoder["Voice Encoder"]
```

Sources: [resemblyzer/audio.py:13-54]()

## Main Components

### Waveform Preprocessing

The `preprocess_wav()` function is the entry point for audio processing, accepting either a file path or a waveform array. It performs three key operations:

1. **Audio Loading**: Loads audio from disk if a file path is provided
2. **Resampling**: Ensures the audio is at the target sampling rate (16kHz)
3. **Audio Normalization**: Standardizes audio volume 
4. **Silence Trimming**: Removes extended silent segments

```mermaid
flowchart TD
    Input["Input: fpath_or_wav"] --> isPath{"Is file path?"}
    isPath -->|Yes| loadAudio["librosa.load()"]
    isPath -->|No| useWav["Use provided waveform"]
    loadAudio --> hasSR{"source_sr is None?"}
    useWav --> hasSR
    hasSR -->|No| resample["librosa.resample()"]
    hasSR -->|Yes| normalize["normalize_volume()"]
    resample --> normalize
    normalize --> trimSilence["trim_long_silences()"]
    trimSilence --> Output["Output: Processed waveform"]
```

Sources: [resemblyzer/audio.py:13-39]()

### Voice Activity Detection and Silence Trimming

The `trim_long_silences()` function uses WebRTC's Voice Activity Detection (VAD) to identify and remove extended periods of silence:

1. Converts floating point waveform to 16-bit PCM format
2. Applies VAD to detect voice activity in sliding windows
3. Uses moving average to smooth detection results
4. Dilates voice segments to avoid cutting speech too aggressively
5. Returns the waveform with silent segments removed

```mermaid
flowchart TD
    Input["Input: wav"] --> PrepWav["Convert to 16-bit PCM"]
    PrepWav --> VAD["Apply WebRTC VAD"]
    VAD --> Smooth["Smooth with Moving Average"]
    Smooth --> Dilate["Dilate Voice Regions"]
    Dilate --> Mask["Create Audio Mask"]
    Mask --> Apply["Apply Mask to Waveform"]
    Apply --> Output["Output: Trimmed waveform"]
```

Sources: [resemblyzer/audio.py:57-97]()

### Volume Normalization

The `normalize_volume()` function standardizes audio volume to ensure consistent input levels:

1. Calculates the root mean square (RMS) of the waveform
2. Converts RMS to decibels relative to full scale (dBFS)
3. Computes the necessary gain adjustment
4. Applies the gain to normalize the volume
5. Optionally adjusts volume only in one direction (increase or decrease)

Sources: [resemblyzer/audio.py:100-108]()

### Mel Spectrogram Generation

The `wav_to_mel_spectrogram()` function converts a processed waveform into a mel spectrogram:

1. Uses librosa to generate a mel spectrogram from the waveform
2. Configures the feature extraction parameters (FFT size, hop length, mel channels)
3. Returns the spectrogram as a transposed numpy array

```mermaid
flowchart LR
    Input["Processed Waveform"] --> MelExtract["librosa.feature.melspectrogram()"]
    MelExtract --> Transpose["Transpose Features"]
    Transpose --> Output["Mel Spectrogram (Time × Frequency)"]
```

Sources: [resemblyzer/audio.py:42-54]()

## Key Parameters and Configuration

The audio processing module relies on several hyperparameters defined in `hparams.py` that control how audio is processed:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sampling_rate` | 16000 Hz | Target sampling rate for all audio |
| `mel_window_length` | 25 ms | Window size for mel spectrogram generation |
| `mel_window_step` | 10 ms | Step size (hop length) for mel spectrogram |
| `mel_n_channels` | 40 | Number of mel filter banks |
| `audio_norm_target_dBFS` | -30 dB | Target volume level for normalization |
| `vad_window_length` | 30 ms | Window size for voice activity detection |
| `vad_moving_average_width` | 8 | Width of moving average for VAD smoothing |
| `vad_max_silence_length` | 6 | Maximum silence length preserved (in windows) |

Sources: [resemblyzer/hparams.py](), [resemblyzer/audio.py]()

## Integration with Voice Encoder

The audio processing pipeline prepares audio for the voice encoder in the following sequence:

1. Raw audio is processed with `preprocess_wav()`
2. The processed waveform is converted to a mel spectrogram using `wav_to_mel_spectrogram()`
3. The mel spectrogram is fed to the voice encoder to generate embeddings

This preprocessing is essential as it standardizes inputs, allowing the voice encoder to generate consistent and comparable embeddings across different audio sources and recording conditions.

```mermaid
flowchart LR
    subgraph "Audio Processing"
        raw["Raw Audio"] --> preprocess["preprocess_wav()"]
        preprocess --> processed["Processed Waveform"]
        processed --> melConvert["wav_to_mel_spectrogram()"]
        melConvert --> mel["Mel Spectrogram"]
    end
    
    subgraph "Voice Encoder"
        mel --> encoder["VoiceEncoder.embed_utterance()"]
        encoder --> embedding["Voice Embedding"]
    end
```

Sources: [resemblyzer/audio.py](), [README.md:45-58]()

## Technical Implementation Details

### Voice Activity Detection (VAD)

Resemblyzer uses the `webrtcvad` Python package, which provides a wrapper around WebRTC's VAD implementation. The VAD operates in mode 3 (the most aggressive setting), analyzing PCM audio frames of `vad_window_length` milliseconds to determine if speech is present.

```python
vad = webrtcvad.Vad(mode=3)
vad.is_speech(pcm_frame, sample_rate=sampling_rate)
```

The binary voice/no-voice decisions are smoothed using a moving average and then dilated to preserve speech continuity.

Sources: [resemblyzer/audio.py:74-94]()

### Volume Normalization Method

The volume normalization uses the root mean square (RMS) approach:

1. Calculate RMS energy of the waveform
2. Convert to dBFS (decibels relative to full scale)
3. Apply gain adjustment to reach target dBFS

This ensures consistent volume levels across different recordings, making the encoder more robust to volume variations.

Sources: [resemblyzer/audio.py:100-108]()

## Performance Considerations

The audio processing pipeline is designed to be efficient while maintaining quality:

- Audio is standardized to 16kHz mono, reducing processing requirements
- VAD reduces the amount of data needed for embedding by removing silence
- The mel spectrogram reduces dimensionality while preserving voice characteristics

According to the README, the complete Resemblyzer pipeline (including audio processing) runs at approximately 1000× real-time on a GTX 1080 GPU.

Sources: [README.md:41]()

---

# Page: Voice Embeddings

# Voice Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo01_similarity.py](demo01_similarity.py)
- [resemblyzer/voice_encoder.py](resemblyzer/voice_encoder.py)

</details>



## Purpose and Scope

This document explains what voice embeddings are in the context of Resemblyzer, how they are generated, and how they can be used. Voice embeddings are the foundation upon which all of Resemblyzer's functionality is built. For information about specific applications of voice embeddings, see [Applications](#5).

## What Are Voice Embeddings?

Voice embeddings are high-dimensional vector representations of a person's voice characteristics. In Resemblyzer, an embedding is a 256-dimensional vector that captures distinctive features of a voice, allowing for numerical comparison between different voice samples.

```mermaid
flowchart LR
    subgraph "Voice to Embedding Process"
        A["Audio Input"] --> B["Preprocessing"]
        B --> C["Mel Spectrogram"]
        C --> D["Voice Encoder"]
        D --> E["Voice Embedding\n(256-dim vector)"]
    end
```

Sources: [README.md:1-1](), [resemblyzer/voice_encoder.py:51-64]()

## Technical Implementation

Resemblyzer's voice embeddings are generated by a neural network called the Voice Encoder. This network processes audio in the form of mel spectrograms and outputs fixed-size embedding vectors.

```mermaid
flowchart TD
    subgraph "VoiceEncoder Neural Network Architecture"
        input["Mel Spectrogram Input"] --> lstm["LSTM Layers"]
        lstm --> hidden["Hidden State"]
        hidden --> linear["Linear Layer"]
        linear --> relu["ReLU Activation"]
        relu --> norm["L2 Normalization"]
        norm --> output["Embedding Output"]
    end
```

The embedding generation process involves:

1. **Audio preprocessing**: Normalizing volume and trimming silences
2. **Mel spectrogram conversion**: Converting waveform to frequency-based representation
3. **Neural network processing**: Running the preprocessed audio through the Voice Encoder
4. **Vector normalization**: Ensuring embeddings have consistent mathematical properties

Sources: [resemblyzer/voice_encoder.py:11-64]()

## Types of Embeddings

Resemblyzer supports two main types of voice embeddings:

### 1. Utterance Embeddings

An utterance embedding represents a single segment of speech. It captures both the speaker's voice characteristics and some content-specific features.

```python
# Example from README
from resemblyzer import VoiceEncoder, preprocess_wav
from pathlib import Path

fpath = Path("path_to_an_audio_file")
wav = preprocess_wav(fpath)

encoder = VoiceEncoder()
embed = encoder.embed_utterance(wav)
```

### 2. Speaker Embeddings

A speaker embedding represents a person's voice across multiple utterances. It is computed by averaging multiple utterance embeddings from the same speaker, resulting in a more robust representation of the speaker's voice characteristics.

```mermaid
flowchart TD
    subgraph "Speaker vs Utterance Embeddings"
        utt1["Utterance 1"] --> e1["Utterance\nEmbedding 1"]
        utt2["Utterance 2"] --> e2["Utterance\nEmbedding 2"]
        utt3["Utterance 3"] --> e3["Utterance\nEmbedding 3"]
        e1 --> avg["Average"]
        e2 --> avg
        e3 --> avg
        avg --> norm["L2 Normalization"]
        norm --> spkEmbed["Speaker Embedding"]
    end
```

Sources: [resemblyzer/voice_encoder.py:119-177]()

## Computing Embeddings

The `VoiceEncoder` class provides two main methods for computing embeddings:

### Embedding a Single Utterance

The `embed_utterance` method computes an embedding for a single utterance by:

1. Dividing the utterance into partial segments
2. Computing embeddings for each segment
3. Averaging these partial embeddings
4. L2-normalizing the result

```mermaid
flowchart LR
    subgraph "embed_utterance Process"
        wav["Audio Waveform"] --> slice["Compute Partial Slices"]
        slice --> split["Split Utterance"]
        split --> mel["Convert to Mel Spectrograms"]
        mel --> encoder["Forward Through Encoder"]
        encoder --> partials["Partial Embeddings"]
        partials --> avg["Average Partials"]
        avg --> norm["L2 Normalize"]
        norm --> embed["Final Embedding"]
    end
```

Sources: [resemblyzer/voice_encoder.py:119-164]()

### Embedding a Speaker

The `embed_speaker` method computes an embedding for a collection of utterances from the same speaker by:

1. Computing an embedding for each utterance using `embed_utterance`
2. Averaging these utterance embeddings
3. L2-normalizing the result

Sources: [resemblyzer/voice_encoder.py:166-177]()

## Properties of Voice Embeddings

| Property | Value | Description |
|----------|-------|-------------|
| Dimensionality | 256 | Number of floating-point values in each embedding vector |
| Range | [0, 1] | Each dimension is positive and the vector is L2-normalized |
| Distance Metric | Cosine similarity | Dot product between normalized embeddings measures similarity |
| Processing Speed | ~1000x real-time on GPU | Fast execution on modern hardware |

Sources: [README.md:41-41](), [resemblyzer/voice_encoder.py:51-64]()

## Working with Embeddings

### Similarity Computation

The primary way to compare voice embeddings is through cosine similarity. Since Resemblyzer's embeddings are L2-normalized, the cosine similarity is simply the dot product between two embedding vectors:

```python
# Example from demo01_similarity.py
# Computing similarity between two embeddings
similarity = embedding_a @ embedding_b  # Dot product
```

Higher similarity values indicate more similar voices, with values typically ranging from 0 to 1.

```mermaid
flowchart TD
    subgraph "Voice Similarity Computation"
        wav1["Speaker A\nWaveform"] --> embed1["embed_utterance()"]
        wav2["Speaker B\nWaveform"] --> embed2["embed_utterance()"]
        embed1 --> embedA["Embedding A\n(256-dim)"]
        embed2 --> embedB["Embedding B\n(256-dim)"]
        embedA --> dot["Dot Product\n(Cosine Similarity)"]
        embedB --> dot
        dot --> sim["Similarity Score\n(0-1)"]
    end
```

Sources: [demo01_similarity.py:43-54]()

### Computing Partial Embeddings

For longer audio segments, Resemblyzer divides the input into partial segments before generating embeddings. This is handled by the `compute_partial_slices` method, which determines where to split an utterance waveform and its corresponding mel spectrogram.

Sources: [resemblyzer/voice_encoder.py:66-117]()

## Applications of Voice Embeddings

Voice embeddings enable various applications in Resemblyzer:

1. **Voice Similarity Metric**: Compare different voices numerically
   - See [Voice Similarity Analysis](#5.1) for details

2. **Speaker Verification**: Verify if a new voice sample matches a known speaker
   - Create a voice profile from reference audio
   - Compare new audio against this profile

3. **Speaker Diarization**: Determine who is speaking when in a conversation
   - See [Speaker Diarization](#5.2) for implementation details

4. **Fake Speech Detection**: Verify if speech is legitimate or synthetic
   - See [Fake Speech Detection](#5.5) for methodology

5. **Feature Extraction**: Use embeddings as feature vectors for machine learning
   - Component analysis for accents, tones, gender, etc.

Sources: [README.md:29-39]()

## Implementation Notes

The `VoiceEncoder` class is implemented in PyTorch and can run on either CPU or GPU. It uses a pretrained model that can be found in the [resemblyzer/pretrained.pt]() file.

Important implementation details:
- The encoder uses LSTM layers followed by a linear layer and ReLU activation
- Embeddings are always L2-normalized before being returned
- All outputs are returned as numpy arrays, even when processing occurs on GPU

Sources: [resemblyzer/voice_encoder.py:11-50]()

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo01_similarity.py](demo01_similarity.py)
- [demo02_diarization.py](demo02_diarization.py)

</details>



This page provides an overview of the various applications and use cases for the Resemblyzer library's voice embeddings. Resemblyzer generates high-level representation vectors (embeddings) from voice audio that can be used for a wide range of voice analysis tasks. For detailed information about how voice embeddings are generated, see [Voice Embeddings](#4).

## Overview of Applications

Resemblyzer's voice embeddings enable several practical applications in voice analysis and processing:

```mermaid
graph TD
    VoiceEmbedding["Voice Embedding"] --> SimilarityAnalysis["Voice Similarity Analysis"]
    VoiceEmbedding --> SpeakerVerification["Speaker Verification"]
    VoiceEmbedding --> SpeakerDiarization["Speaker Diarization"]
    VoiceEmbedding --> EmbeddingVisualization["Embedding Visualization"]
    VoiceEmbedding --> SpeakerClustering["Speaker Clustering"]
    VoiceEmbedding --> FakeSpeechDetection["Fake Speech Detection"]
    VoiceEmbedding --> AdvancedApplications["Advanced Applications"]
    AdvancedApplications --> VoiceCloning["Voice Cloning"]
    AdvancedApplications --> ComponentAnalysis["Component Analysis"]
    AdvancedApplications --> VirtualVoices["Virtual Voices"]
    AdvancedApplications --> LossFunction["Loss Function"]
```

Sources: [README.md:29-41]()

## Voice Similarity Metrics

Resemblyzer allows quantitative comparison of different voices to determine their similarity. This is implemented by calculating the dot product between normalized voice embeddings, effectively measuring their cosine similarity.

### Implementation

```python
# Similarity between two embeddings is their dot product 
# (because they are L2-normalized)
similarity_score = embedding_1 @ embedding_2  # or np.inner(embedding_1, embedding_2)
```

This similarity measure produces values generally between 0 and 1, where:
- Values close to 1 indicate the same speaker
- Values close to 0 indicate different speakers

For more details, see [Voice Similarity Analysis](#5.1).

Sources: [demo01_similarity.py:36-54](), [README.md:31-32]()

## Speaker Verification

Speaker verification uses voice similarity to confirm a speaker's identity. The process involves:

1. Creating a reference voice profile from known audio of the target speaker
2. Comparing new audio against this profile
3. Accepting or rejecting the identity claim based on a similarity threshold

```mermaid
flowchart LR
    ReferenceAudio["Reference Audio"] --> preprocess_wav["preprocess_wav()"]
    preprocess_wav --> ProcessedWAV["Processed WAV"]
    ProcessedWAV --> VoiceEncoder["VoiceEncoder()"]
    VoiceEncoder --> embed_speaker["embed_speaker()"]
    embed_speaker --> ReferenceEmbedding["Reference Embedding"]
    
    TestAudio["Test Audio"] --> preprocess_wav2["preprocess_wav()"]
    preprocess_wav2 --> ProcessedWAV2["Processed WAV"]
    ProcessedWAV2 --> VoiceEncoder
    VoiceEncoder --> embed_utterance["embed_utterance()"]
    embed_utterance --> TestEmbedding["Test Embedding"]
    
    ReferenceEmbedding --> SimilarityCalculation["similarity = ref_embed @ test_embed"]
    TestEmbedding --> SimilarityCalculation
    
    SimilarityCalculation --> ThresholdCheck["similarity > threshold ?"]
    ThresholdCheck --> Accept["Accept (Same Speaker)"]
    ThresholdCheck --> Reject["Reject (Different Speaker)"]
```

Sources: [README.md:32-33]()

## Speaker Diarization

Speaker diarization identifies who is speaking and when in multi-speaker audio. Resemblyzer implements this by:

1. Creating reference embeddings for known speakers
2. Generating continuous embeddings throughout the audio
3. Computing similarity between reference and continuous embeddings
4. Identifying the most likely speaker at each point

For detailed implementation and examples, see [Speaker Diarization](#5.2).

```mermaid
flowchart TD
    ReferenceAudios["Reference Audios"] --> ReferenceProcess["preprocess_wav()"]
    ReferenceProcess --> RefProcessedWAVs["Processed WAVs"]
    RefProcessedWAVs --> VoiceEncoder1["VoiceEncoder()"]
    VoiceEncoder1 --> speaker_embeds["speaker_embeds = [encoder.embed_utterance(wav) for wav in speaker_wavs]"]
    
    TargetAudio["Multi-speaker Audio"] --> TargetProcess["preprocess_wav()"]
    TargetProcess --> ProcessedWAV["Processed WAV"]
    ProcessedWAV --> VoiceEncoder2["VoiceEncoder()"]
    VoiceEncoder2 --> cont_embeds["_, cont_embeds, wav_splits = encoder.embed_utterance(wav, return_partials=True, rate=16)"]
    
    speaker_embeds --> similarity_dict["similarity_dict = {name: cont_embeds @ speaker_embed for name, speaker_embed in zip(speaker_names, speaker_embeds)}"]
    cont_embeds --> similarity_dict
    
    similarity_dict --> interactive_diarization["interactive_diarization(similarity_dict, wav, wav_splits)"]
```

Sources: [demo02_diarization.py:22-39](), [README.md:34]()

## Embedding Visualization

Voice embeddings can be visualized in 2D space using dimensionality reduction techniques (such as UMAP), enabling insights into voice characteristics and relationships. 

Visualizations can reveal clusters of similar voices and highlight voice attributes like gender, accent, or tone. For more information, see [Voice Embedding Visualization](#5.3).

Sources: [README.md:17-21]()

## Speaker Clustering

Speaker clustering groups voice samples based on their embedding similarity. This application can:

1. Identify distinct speakers in a dataset
2. Discover voice patterns and groupings
3. Analyze voice characteristics (gender, accent, etc.)

For implementation details, see [Speaker Clustering](#5.4).

Sources: [README.md:17-21]()

## Fake Speech Detection

Resemblyzer can be used to detect synthetic or fake speech by:

1. Comparing suspected fake speech against known authentic speech
2. Analyzing similarity patterns that might indicate synthetic generation
3. Setting thresholds to classify speech as real or fake

```mermaid
flowchart LR
    ReferenceAudio["Authentic Reference Audio"] --> ReferenceProcess["preprocess_wav()"]
    ReferenceProcess --> ReferenceEmbedding["Reference Embedding"]
    
    SuspectAudio["Suspect Audio"] --> SuspectProcess["preprocess_wav()"]
    SuspectProcess --> SuspectEmbedding["Suspect Embedding"]
    
    ReferenceEmbedding --> SimilarityScore["similarity = reference_embed @ suspect_embed"]
    SuspectEmbedding --> SimilarityScore
    
    SimilarityScore --> ThresholdComparison["Compare to threshold"]
    ThresholdComparison --> Classification["Classify as Real/Fake"]
```

For details on implementation and performance, see [Fake Speech Detection](#5.5).

Sources: [README.md:11-15]()

## Code Implementation Relationship

The following diagram illustrates how Resemblyzer's code implementation connects to these applications:

```mermaid
graph TD
    preprocess_wav["preprocess_wav()"] --> VoiceEncoder["VoiceEncoder class"]
    VoiceEncoder --> embed_utterance["embed_utterance()"]
    VoiceEncoder --> embed_speaker["embed_speaker()"]
    
    embed_utterance --> SimilarityAnalysis["Voice Similarity Analysis"]
    SimilarityAnalysis --> demo01["demo01_similarity.py"]
    
    embed_utterance --> SpeakerDiarization["Speaker Diarization"]
    SpeakerDiarization --> demo02["demo02_diarization.py"]
    
    embed_utterance --> EmbeddingVisualization["Embedding Visualization"]
    EmbeddingVisualization --> demo03["demo03_projection.py"]
    
    embed_utterance --> SpeakerClustering["Speaker Clustering"]
    SpeakerClustering --> demo04["demo04_clustering.py"]
    
    embed_utterance --> FakeSpeechDetection["Fake Speech Detection"]
    FakeSpeechDetection --> demo05["demo05_fake_speech_detection.py"]
```

Sources: [README.md:5-25]()

## Advanced Applications

Beyond the core applications demonstrated in the examples, Resemblyzer's voice embeddings can be used for:

### Voice Cloning
Voice embeddings provide the speaker identity component for voice synthesis systems. See the [Real-Time Voice Cloning project](https://github.com/CorentinJ/Real-Time-Voice-Cloning) for implementation.

### Component Analysis
By analyzing voice embeddings, you can extract information about accents, tones, prosody, gender, and other voice characteristics.

### Virtual Voices
Create entirely new voice identities by sampling or manipulating the embedding space.

### Loss Function
The voice encoder can be used as a perceptual loss function in deep learning models by backpropagating through it.

Sources: [README.md:35-39]()

## Performance Considerations

Resemblyzer provides efficient voice analysis capabilities:
- Approximately 1000x real-time processing on a GTX 1080
- Minimum 10ms for I/O operations
- Runs on both CPU and GPU
- Robust to noise
- Currently optimized for English, but may work on other languages

Sources: [README.md:41](), [demo02_diarization.py:28-32]()

For specific implementation details of each application, refer to the corresponding subpages and the demo scripts in the repository.

---

# Page: Voice Similarity Analysis

# Voice Similarity Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo01_similarity.py](demo01_similarity.py)
- [plots/sim_matrix_1.png](plots/sim_matrix_1.png)
- [plots/sim_matrix_2.png](plots/sim_matrix_2.png)
- [plots/sim_matrix_3.png](plots/sim_matrix_3.png)

</details>



This page explains how to use Resemblyzer to calculate and analyze the similarity between voice samples. Voice similarity analysis is a fundamental application that enables quantifying how similar two voices sound based on their acoustic characteristics.

For related voice analysis techniques, see [Speaker Diarization](#5.2) and [Voice Embedding Visualization](#5.3).

Sources: [demo01_similarity.py:10-14]()

## Core Concept

Voice similarity analysis in Resemblyzer works by generating voice embeddings (fixed-length vector representations) of audio samples and then computing the similarity between these embeddings. Since the embeddings are L2-normalized, the similarity is simply the dot product between two embedding vectors, which is equivalent to cosine similarity.

```mermaid
flowchart LR
    A["Audio Files"] --> B["preprocess_wav()"]
    B --> C["VoiceEncoder"]
    C --> D["Voice Embeddings"]
    D --> E["np.inner(embed1, embed2)"]
    E --> F["Similarity Score (0-1)"]
```

Sources: [demo01_similarity.py:43-46]()

## Implementation Components

### Initializing the Encoder

The first step is to initialize the `VoiceEncoder` which is responsible for generating voice embeddings:

```python
from resemblyzer import preprocess_wav, VoiceEncoder
import numpy as np

# Initialize the encoder (uses CUDA if available, CPU otherwise)
encoder = VoiceEncoder()
```

Sources: [demo01_similarity.py:1-2](), [demo01_similarity.py:17-21]()

### Preprocessing Audio

Before generating embeddings, the audio must be preprocessed:

```python
# Load and preprocess audio files
wav_fpaths = list(Path("audio_data", "librispeech_test-other").glob("**/*.flac"))
speaker_wavs = {speaker: list(map(preprocess_wav, wav_fpaths)) for speaker, wav_fpaths in
               groupby(wav_fpaths, lambda wav_fpath: wav_fpath.parent.stem)}
```

The `preprocess_wav` function normalizes volume, trims long silences, and resamples the audio to the correct sampling rate.

Sources: [demo01_similarity.py:26-32]()

### Types of Embeddings

Resemblyzer supports two types of embeddings:

```mermaid
flowchart TD
    A["Audio Samples"] --> B{"Embedding Type"}
    B -->|"Single Utterance"| C["embed_utterance()"]
    B -->|"Multiple Utterances\nfrom Same Speaker"| D["embed_speaker()"]
    
    C --> E["Utterance Embedding"]
    D --> F["Speaker Embedding"]
    
    E --> G["Similarity Calculation\nnp.inner()"]
    F --> G
```

1. **Utterance Embedding**: Generated from a single audio clip
2. **Speaker Embedding**: Generated from multiple clips of the same speaker (more robust)

Sources: [demo01_similarity.py:37](), [demo01_similarity.py:60-63]()

## Computing Similarity

### Between Utterances

To compare individual utterances:

```python
# Embed two utterances A and B for each speaker
embeds_a = np.array([encoder.embed_utterance(wavs[0]) for wavs in speaker_wavs.values()])
embeds_b = np.array([encoder.embed_utterance(wavs[1]) for wavs in speaker_wavs.values()])

# Compute the similarity matrix
utt_sim_matrix = np.inner(embeds_a, embeds_b)
```

This creates a similarity matrix showing how similar each utterance is to every other utterance.

Sources: [demo01_similarity.py:35-47]()

### Between Speakers

To compare speaker embeddings (more robust than single utterances):

```python
# Divide the utterances of each speaker in groups and embed each group
spk_embeds_a = np.array([encoder.embed_speaker(wavs[:len(wavs) // 2]) 
                       for wavs in speaker_wavs.values()])
spk_embeds_b = np.array([encoder.embed_speaker(wavs[len(wavs) // 2:]) 
                       for wavs in speaker_wavs.values()])
spk_sim_matrix = np.inner(spk_embeds_a, spk_embeds_b)
```

This approach is especially useful for speaker verification tasks, as it's less affected by noise or variations in a single utterance.

Sources: [demo01_similarity.py:57-64]()

## Visualizing Similarity

Resemblyzer includes utilities to visualize similarity results in two main ways:

```mermaid
flowchart TD
    A["Similarity Matrices"] --> B["plot_similarity_matrix()"]
    C["Similarity Values"] --> D["plot_histograms()"]
    
    B --> E["Cross-similarity\nHeatmap"]
    D --> F["Distribution of\nSimilarity Values"]
    
    E --> G["Identify patterns\nacross speakers"]
    F --> H["Determine similarity\nthresholds"]
```

From the demo file, we can see the visualization code:

```python
# Draw the plots
labels_a = ["%s-A" % i for i in speaker_wavs.keys()]
labels_b = ["%s-B" % i for i in speaker_wavs.keys()]
mask = np.eye(len(utt_sim_matrix), dtype=bool)
plot_similarity_matrix(utt_sim_matrix, labels_a, labels_b, axs[0, 0],
                      "Cross-similarity between utterances\n(speaker_id-utterance_group)")
plot_histograms((utt_sim_matrix[mask], utt_sim_matrix[np.logical_not(mask)]), axs[0, 1],
               ["Same speaker", "Different speakers"], 
               "Normalized histogram of similarity\nvalues between utterances")
```

These visualizations help:
- See patterns of similarity across different speakers
- Analyze the distribution of similarity scores
- Identify thresholds for distinguishing same-speaker from different-speaker pairs

Sources: [demo01_similarity.py:67-81](), [plots/sim_matrix_1.png]()

## Interpretation of Similarity Scores

The similarity scores from Resemblyzer typically fall within these ranges:

| Comparison Type | Typical Similarity Range |
|-----------------|--------------------------|
| Same speaker, same utterance | 0.95 - 1.0 |
| Same speaker, different utterances | 0.7 - 0.9 |
| Different speakers | 0.3 - 0.6 |
| Very different speakers | < 0.3 |

These ranges are approximate and may vary depending on audio quality, speaker characteristics, and recording conditions.

Sources: [demo01_similarity.py:74-76](), [demo01_similarity.py:79-81]()

## Practical Considerations

When using voice similarity analysis, consider the following factors:

| Factor | Recommendation |
|--------|----------------|
| Audio quality | Use higher quality recordings for better results |
| Audio length | Use at least 1-2 seconds of speech per sample |
| Background noise | Consistent background conditions improve accuracy |
| Embedding type | Use speaker embeddings for more robust verification |
| Similarity threshold | Calibrate thresholds for your specific application |

Speaker embeddings generally outperform utterance embeddings for verification tasks because they average out noise and variations present in individual utterances.

Sources: [demo01_similarity.py:26-32](), [demo01_similarity.py:57-64]()

## Complete Workflow Example

Here's a comprehensive diagram showing the end-to-end voice similarity analysis process in Resemblyzer:

```mermaid
flowchart TD
    A["Raw Audio Files"] --> B["preprocess_wav()"]
    B --> C["Normalized Waveforms"]
    C --> D["VoiceEncoder"]
    
    D --> |"For individual clips"| E["embed_utterance()"]
    D --> |"For speaker profiles"| F["embed_speaker()"]
    
    E --> G["Utterance Embeddings\n(256-dimensional vectors)"]
    F --> H["Speaker Embeddings\n(256-dimensional vectors)"]
    
    G --> I["np.inner(embed1, embed2)"]
    H --> I
    
    I --> J["Similarity Score\n(0 to 1 range)"]
    
    J --> K["Visualization"]
    K --> L["plot_similarity_matrix()"]
    K --> M["plot_histograms()"]
    
    L --> N["Similarity Matrix Visualization"]
    M --> O["Similarity Distribution Visualization"]
```

This diagram illustrates the complete pipeline from raw audio files to similarity visualization, connecting the natural language description with the actual function names used in the code.

Sources: [demo01_similarity.py:1-82]()

---

# Page: Speaker Diarization

# Speaker Diarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo02_diarization.py](demo02_diarization.py)
- [demo_utils.py](demo_utils.py)

</details>



## Purpose and Scope

This document explains how to use Resemblyzer for speaker diarization - the process of determining "who spoke when" in an audio recording containing multiple speakers. Speaker diarization with Resemblyzer relies on voice embeddings to identify different speakers throughout an audio file by comparing segments of the audio against reference samples. For information about general voice similarity analysis, see [Voice Similarity Analysis](#5.1).

## Technical Overview

Speaker diarization in Resemblyzer works by comparing voice embeddings from known speakers against continuous embeddings generated from the target audio file. The system calculates similarity scores between these embeddings to identify which speaker is most likely talking at each moment.

```mermaid
graph TD
    A["Input Audio"] --> B["Preprocess Audio"]
    B --> C["Generate Reference Embeddings from Speaker Samples"]
    B --> D["Generate Continuous Embeddings of Full Recording"]
    C --> E["Calculate Similarity Scores"]
    D --> E
    E --> F["Speaker Attribution over Time"]
    F --> G["Visualization & Results"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [demo02_diarization.py:1-43]()

## Implementation Details

### Core Components

The diarization process involves the following key components:

1. **Voice Encoder**: Generates embeddings from audio segments
2. **Reference Embeddings**: Voice embeddings created from known speaker samples
3. **Continuous Embeddings**: A sequence of embeddings generated at regular intervals throughout the target audio
4. **Similarity Calculator**: Computes similarity scores between reference and continuous embeddings
5. **Visualization Tool**: Displays the diarization results

```mermaid
flowchart LR
    subgraph "preprocess_wav"
        A["Raw Audio"] --> B["Normalized Audio"]
    end
    
    subgraph "VoiceEncoder"
        C["Reference Speaker\nAudio Samples"] --> D["embed_utterance\n(single)"]
        B --> E["embed_utterance\n(continuous, rate=16)"]
        D --> F["Speaker Embeddings"]
        E --> G["Continuous Embeddings"]
    end
    
    subgraph "Similarity Calculation"
        F --> H["Dot Product\n(@)"]
        G --> H
        H --> I["Similarity Dict\n{speaker_name: similarities}"]
    end
    
    subgraph "interactive_diarization"
        I --> J["Visualization"]
        B --> K["Audio Playback"]
        J --> L["Speaker Attribution"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [demo02_diarization.py:11-43](), [demo_utils.py:119-182]()

### Key Functions

1. **preprocess_wav**: Normalizes and prepares audio for embedding
2. **VoiceEncoder.embed_utterance**: 
   - With `return_partials=True`: Generates continuous embeddings at specified rate
   - With `return_partials=False`: Creates a single embedding for a speaker reference
3. **interactive_diarization**: Visualizes similarity scores and identifies speakers over time

## Step-by-Step Usage Guide

The following steps outline how to implement speaker diarization with Resemblyzer:

### 1. Prepare Audio Data

Load and preprocess the full audio recording containing multiple speakers:

```python
from resemblyzer import preprocess_wav, VoiceEncoder
from pathlib import Path

# Load and preprocess the multi-speaker audio
wav_fpath = Path("path/to/audio.mp3")
wav = preprocess_wav(wav_fpath)
```

Sources: [demo02_diarization.py:11-14]()

### 2. Extract Reference Speaker Segments

Identify segments where individual speakers are talking and extract them as reference samples:

```python
# Define time segments for individual speakers (start and end in seconds)
segments = [[0, 5.5], [6.5, 12], [17, 25]]
speaker_names = ["Speaker A", "Speaker B", "Speaker C"]

# Extract the audio segments
speaker_wavs = [wav[int(s[0] * sampling_rate):int(s[1] * sampling_rate)] for s in segments]
```

Sources: [demo02_diarization.py:16-19]()

### 3. Generate Embeddings

Create voice embeddings for both the reference speakers and the continuous audio:

```python
# Initialize the encoder (using CPU for better memory management with long files)
encoder = VoiceEncoder("cpu")

# Generate continuous embeddings for the full audio
# The rate parameter controls how many embeddings per second (higher = more precision)
_, cont_embeds, wav_splits = encoder.embed_utterance(wav, return_partials=True, rate=16)

# Generate embeddings for each speaker reference
speaker_embeds = [encoder.embed_utterance(speaker_wav) for speaker_wav in speaker_wavs]
```

Sources: [demo02_diarization.py:25-37]()

### 4. Calculate Similarity Scores

Compute similarity scores between each reference speaker and the continuous embeddings:

```python
# Calculate similarities using dot product between embeddings
similarity_dict = {name: cont_embeds @ speaker_embed for name, speaker_embed in 
                  zip(speaker_names, speaker_embeds)}
```

Sources: [demo02_diarization.py:38-39]()

### 5. Visualize Results

Display the diarization results using the interactive visualization tool:

```python
from demo_utils import interactive_diarization

# Visualize the diarization results
interactive_diarization(similarity_dict, wav, wav_splits)
```

Sources: [demo02_diarization.py:43]()

## Visualization and Interpretation

The `interactive_diarization` function creates a real-time visualization that:

1. Displays similarity scores for each speaker over time
2. Highlights the most probable speaker at each moment
3. Indicates confidence level based on similarity threshold:
   - High confidence (similarity > 0.75)
   - Uncertain (similarity > 0.65)
   - Unknown/No speaker (similarity ≤ 0.65)
4. Synchronizes with audio playback

```mermaid
sequenceDiagram
    participant A as "Audio Player"
    participant V as "Visualization System"
    participant S as "Similarity Processor"
    
    Note over A,S: Initialization
    
    V->>V: Initialize plot with speaker lines
    A->>A: Start audio playback
    
    loop For each time window
        V->>S: Get current similarities
        S->>S: Identify highest similarity
        
        alt similarity > 0.75
            S->>V: "Speaker: [name] (confident)"
        else similarity > 0.65
            S->>V: "Speaker: [name] (uncertain)"
        else similarity ≤ 0.65
            S->>V: "Unknown/No speaker"
        end
        
        V->>V: Update visualization
        V->>A: Synchronize with audio
    end
```

Sources: [demo_utils.py:119-182]()

### Output Example

The visualization shows:
- Line plots for each speaker's similarity score over time
- Dynamic highlighting of the current speaker
- Text annotations indicating speaker confidence

## Performance Considerations

### CPU vs GPU Usage

The continuous embedding generation can be memory-intensive for long audio files. The demo explicitly runs on CPU to avoid out-of-memory errors:

```python
encoder = VoiceEncoder("cpu")  # Force CPU usage for memory management
```

Sources: [demo02_diarization.py:30-31]()

### Embedding Rate Trade-offs

The `rate` parameter in `embed_utterance` controls how many embeddings are generated per second:

- Higher rates (e.g., 16) provide more precise diarization but use more memory
- Lower rates (e.g., 2) use less memory but may miss quick speaker changes
- For general utterance embedding (not diarization), lower rates are sufficient

### Accuracy Factors

Diarization accuracy depends on:

1. Quality of reference audio for each speaker
2. Distinctiveness of speakers' voices
3. Audio quality (background noise, overlapping speech)
4. Length and representativeness of reference segments

## Relation to Other Components

Speaker diarization builds upon Resemblyzer's core voice embedding functionality while providing specialized visualization for time-based speaker identification. This feature complements the [Voice Similarity Analysis](#5.1) and [Speaker Clustering](#5.4) capabilities.

```mermaid
graph LR
    A["VoiceEncoder"] --> B["embed_utterance()"]
    B --> C["Single Embedding\n(Speaker Reference)"]
    B --> D["Continuous Embeddings\n(Audio Timeline)"]
    C --> E["Speaker Diarization"]
    D --> E
    E --> F["interactive_diarization()"]
    F --> G["Visualization"]
    F --> H["Audio Playback"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [demo02_diarization.py:1-43](), [demo_utils.py:119-182]()

---

# Page: Voice Embedding Visualization

# Voice Embedding Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo03_projection.py](demo03_projection.py)
- [demo_utils.py](demo_utils.py)

</details>



This page explains how to visualize high-dimensional voice embeddings from the Resemblyzer library in a 2D space. Voice embedding visualization allows you to understand voice similarity relationships and observe clustering among different speakers. For information about generating voice embeddings, see [Voice Embeddings](#4).

## Purpose and Overview

Voice embeddings in Resemblyzer are 256-dimensional vectors, making them impossible to visualize directly. This document covers:
- How to reduce the dimensionality of voice embeddings for visualization
- The UMAP algorithm used for projection
- Implementation details in Resemblyzer
- How to interpret the resulting visualizations
- Customization options for visualizations

## The Visualization Pipeline

The process of visualizing voice embeddings follows this general flow:

```mermaid
flowchart LR
    A["Audio Files"] --> B["preprocess_wav()"]
    B --> C["VoiceEncoder.embed_utterance()"]
    C --> D["256-dimensional Embeddings"]
    D --> E["UMAP Dimensionality Reduction"]
    E --> F["2D Projections"]
    F --> G["Scatter Plot Visualization"]
```

Sources: [demo03_projection.py:1-31]()

## Dimensionality Reduction with UMAP

Voice embeddings in Resemblyzer have 256 dimensions, making them impossible to visualize directly. To address this, Resemblyzer uses UMAP (Uniform Manifold Approximation and Projection) to reduce these embeddings to 2D while preserving their relational structure.

```mermaid
graph TD
    A["Voice Embeddings (256 dimensions)"] --> B["UMAP Reducer"]
    B --> C["2D Projections"]
    
    subgraph "UMAP Process"
    D["1. Create high-dimensional graph representation"]
    E["2. Optimize low-dimensional representation"]
    F["3. Preserve both local and global structure"]
    end
    
    B --- D
    D --> E
    E --> F
```

Sources: [demo_utils.py:95-98]()

The key advantage of UMAP over other dimensionality reduction techniques (like PCA or t-SNE) is that it better preserves both local and global structure of the embedding space, making it particularly suitable for voice embedding visualization.

## Implementation in Resemblyzer

### Core Visualization Function

The main function for embedding visualization is `plot_projections()` in the `demo_utils.py` file. This function:

1. Takes embeddings and speaker labels as input
2. Reduces dimensionality using UMAP
3. Creates a scatter plot with different colors for different speakers
4. Returns the 2D projections for potential further use

```mermaid
classDiagram
    class plot_projections {
        +embeds (numpy.ndarray)
        +speakers (list/array)
        +ax (matplotlib.Axes)
        +colors (list)
        +markers (list)
        +legend (bool)
        +title (str)
        +**kwargs (UMAP parameters)
        +Returns: 2D projections
    }
```

Sources: [demo_utils.py:90-116]()

### Sample Usage

The typical workflow for visualizing embeddings is demonstrated in `demo03_projection.py`:

```mermaid
sequenceDiagram
    participant User
    participant Preprocessor as "Wav Preprocessor"
    participant Encoder as "VoiceEncoder"
    participant Visualizer as "plot_projections()"
    
    User->>Preprocessor: preprocess_wav(wav_fpaths)
    Preprocessor->>User: processed_wavs
    User->>Encoder: embed_utterance(processed_wavs)
    Encoder->>User: utterance_embeds
    User->>Visualizer: plot_projections(utterance_embeds, speakers)
    Visualizer->>User: 2D visualization
```

Sources: [demo03_projection.py:15-31]()

## Key Parameters and Customization

The `plot_projections` function allows for various customization options:

| Parameter | Type | Description |
|-----------|------|-------------|
| embeds | numpy.ndarray | The embedding vectors to visualize |
| speakers | list/array | Speaker labels for each embedding |
| ax | matplotlib.Axes | Optional axes for plotting |
| colors | list | Custom colors for different speakers |
| markers | list | Custom markers for different speakers |
| legend | bool | Whether to show the legend |
| title | str | Plot title |
| **kwargs | dict | Additional parameters passed to UMAP |

Sources: [demo_utils.py:90-93]()

### UMAP Parameters

You can pass additional parameters to the UMAP algorithm through `**kwargs` in the `plot_projections` function:

| UMAP Parameter | Description |
|----------------|-------------|
| n_neighbors | Controls how UMAP balances local versus global structure |
| min_dist | Controls how tightly UMAP packs points together |
| n_components | Number of dimensions in the target projection space (default is 2) |
| metric | Distance metric to use |

Sources: [demo_utils.py:97-98]()

## Interpreting Visualization Results

When visualizing voice embeddings, you should typically observe:

1. **Clusters by speaker**: Embeddings from the same speaker should form distinct clusters
2. **Distance as similarity**: Points that are close together represent similar voices
3. **Linear separability**: Different speakers often form linearly separable clusters

```mermaid
graph TD
    subgraph "Embedding Visualization Interpretation"
        A["Tight Clusters"] --> B["Same Speaker/Similar Voice"]
        C["Distance Between Clusters"] --> D["Voice Dissimilarity"]
        E["Outliers"] --> F["Unusual Voice Characteristics"]
    end
```

The UMAP projection preserves both local structure (utterance-level characteristics) and global structure (speaker identity), making it particularly useful for analyzing voice similarity relationships.

Sources: [demo03_projection.py:9-13]()

## Complete Example

Here's a complete example of how to visualize voice embeddings using Resemblyzer:

1. Gather and preprocess audio files
2. Compute embeddings using the VoiceEncoder
3. Project embeddings to 2D using plot_projections
4. Display the visualization

The demo script `demo03_projection.py` illustrates this workflow with LibriSpeech test data:

```mermaid
flowchart TD
    A["Gather wav files from LibriSpeech"] --> B["Preprocess wavs"]
    B --> C["Group wavs by speaker"]
    C --> D["Initialize VoiceEncoder"]
    D --> E["Compute utterance embeddings"]
    E --> F["Call plot_projections()"]
    F --> G["Display visualization"]
```

Sources: [demo03_projection.py:16-31]()

## Practical Applications

Embedding visualization has several practical applications:

1. **Speaker verification**: Visualize embedding distances to assess identity verification
2. **Dataset exploration**: Identify clusters and outliers in voice datasets
3. **Model debugging**: Verify that embeddings properly separate different speakers
4. **Fake speech detection**: Visualize differences between real and synthetic voices
5. **Voice similarity analysis**: Compare voices by examining their embedding proximity

When clusters are tight and well-separated, it indicates that the embedding model is effectively capturing speaker identity. Overlapping clusters might suggest confusion between similar voices or insufficient model performance.

Sources: [demo03_projection.py:9-13]()

---

# Page: Speaker Clustering

# Speaker Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo04_clustering.py](demo04_clustering.py)
- [demo_utils.py](demo_utils.py)
- [plots/all_clustering.png](plots/all_clustering.png)
- [plots/clustering_sex.png](plots/clustering_sex.png)

</details>



Speaker clustering is a technique for automatically grouping together voice samples from the same or similar speakers using voice embeddings generated by Resemblyzer. Unlike [Speaker Diarization](#5.2) which focuses on identifying who spoke when in a continuous audio stream, speaker clustering aims to group together speakers based on the similarity of their voice characteristics.

This page explains how to use Resemblyzer for speaker clustering and how natural properties of voices emerge through analysis of the embeddings.

Sources: [demo04_clustering.py:8-20]()

## How Speaker Clustering Works

Speaker clustering in Resemblyzer follows a pipeline that transforms raw audio samples into clusters that represent speakers with similar voice characteristics:

```mermaid
flowchart LR
    subgraph "Speaker Clustering Pipeline"
        A["Audio Files"] --> B["preprocess_wav()"]
        B --> C["VoiceEncoder.embed_utterance()"]
        C --> D["Voice Embeddings"]
        D --> E["Dimensionality Reduction (UMAP)"]
        E --> F["2D Projections"]
        F --> G["Cluster Analysis"]
    end
```

Sources: [demo04_clustering.py:24-49]()

### 1. Voice Embedding Generation

The first step in speaker clustering is to generate voice embeddings for each speaker using the `VoiceEncoder` class. Each embedding is a fixed-length vector of 256 dimensions that captures the unique characteristics of a speaker's voice.

```python
# Generate embeddings
encoder = VoiceEncoder()
utterance_embeds = np.array(list(map(encoder.embed_utterance, wavs)))
```

Sources: [demo04_clustering.py:37-38]()

### 2. Dimensionality Reduction

The 256-dimensional embeddings are then reduced to 2D or 3D space using UMAP (Uniform Manifold Approximation and Projection), a dimensionality reduction technique that preserves the local and global structure of the high-dimensional data.

```python
# Project the embeddings to 2D space
projs = plot_projections(utterance_embeds, speakers, ax, colors, markers, False,
                         min_dist=1)
```

The `plot_projections` function in `demo_utils.py` handles the dimensionality reduction using UMAP and creates a visualization of the projections:

```mermaid
flowchart TD
    subgraph "Dimensionality Reduction with plot_projections"
        A["Voice Embeddings (256D)"] --> B["UMAP reducer"]
        B --> C["2D Projections"]
        C --> D["Scatter Plot"]
        E["Speaker Labels"] --> D
        F["Markers/Colors"] --> D
    end
```

Sources: [demo_utils.py:90-116](), [demo04_clustering.py:46-47]()

### 3. Cluster Analysis

After reducing the dimensionality, natural clusters often emerge in the data. These clusters can represent various voice characteristics, such as:

- **Speaker sex**: Male vs. female voices
- **Accents**: Different regional accents
- **Age groups**: Young vs. old speakers
- **Speaking styles**: Formal vs. informal

In the demonstration provided in `demo04_clustering.py`, speaker sex emerges as a distinguishing feature, creating two clusters - one for male speakers and one for female speakers.

```mermaid
graph LR
    subgraph "Speaker Clustering by Sex"
        A["Voice Embeddings"] --> B["UMAP Projection"]
        B --> C["Male Cluster"]
        B --> D["Female Cluster"]
        E["LogisticRegression"] --> F["Decision Boundary"]
        F -.-> C
        F -.-> D
    end
```

A logistic regression classifier can then be trained on the projected data to find a decision boundary between the clusters:

```python
# Separate the data by sex
classifier = LogisticRegression(solver="lbfgs")
classifier.fit(projs, markers)
# Calculate and plot the decision boundary
x = np.linspace(*ax.get_xlim(), num=200)
y = -(classifier.coef_[0, 0] * x + classifier.intercept_) / classifier.coef_[0, 1]
```

Sources: [demo04_clustering.py:52-58]()

## Implementation Details

### Required Components

To implement speaker clustering with Resemblyzer, you need:

1. **Voice samples**: Audio files from different speakers
2. **Resemblyzer**: For voice embedding generation
3. **UMAP**: For dimensionality reduction (`umap-learn` package)
4. **Scikit-learn**: For cluster analysis and classification

```mermaid
graph TD
    subgraph "Speaker Clustering Dependencies"
        A["Resemblyzer"] --> B["VoiceEncoder"]
        C["umap-learn"] --> D["UMAP Dimensionality Reduction"]
        E["scikit-learn"] --> F["LogisticRegression"]
        B --> G["Voice Embeddings"]
        G --> D
        D --> F
    end
```

Sources: [demo04_clustering.py:1-6]()

### Key Functions

The implementation relies on these key functions:

| Function | Purpose | Location |
|----------|---------|----------|
| `preprocess_wav()` | Prepares audio for embedding | `resemblyzer` module |
| `VoiceEncoder.embed_utterance()` | Generates voice embeddings | `voice_encoder.py` |
| `plot_projections()` | Applies UMAP and visualizes clusters | `demo_utils.py` |
| `LogisticRegression` | Finds decision boundaries between clusters | scikit-learn |

Sources: [demo04_clustering.py:1-6](), [demo_utils.py:90-116]()

## Example Usage

The following example demonstrates how to cluster speakers by sex using Resemblyzer:

1. **Load and preprocess audio files**:
   ```python
   from resemblyzer import preprocess_wav, VoiceEncoder
   from pathlib import Path
   
   data_dir = Path("audio_data", "librispeech_train-clean-100")
   wav_fpaths = list(data_dir.glob("*.flac"))
   speakers = [fpath.stem.split("-")[0] for fpath in wav_fpaths]
   wavs = [preprocess_wav(wav_fpath) for wav_fpath in wav_fpaths]
   ```

2. **Generate voice embeddings**:
   ```python
   encoder = VoiceEncoder()
   utterance_embeds = np.array(list(map(encoder.embed_utterance, wavs)))
   ```

3. **Project embeddings and visualize clusters**:
   ```python
   from demo_utils import plot_projections
   import matplotlib.pyplot as plt
   
   _, ax = plt.subplots(figsize=(6, 6))
   projs = plot_projections(utterance_embeds, speakers, ax, min_dist=1)
   plt.show()
   ```

4. **Analyze the clusters**:
   ```python
   from sklearn.linear_model import LogisticRegression
   
   # Assuming we have labels for speaker sex
   sex_labels = ["M" if sexes[speaker] == "M" else "F" for speaker in speakers]
   
   classifier = LogisticRegression(solver="lbfgs")
   classifier.fit(projs, sex_labels)
   
   # Calculate accuracy
   accuracy = classifier.score(projs, sex_labels)
   print(f"Classification accuracy: {accuracy:.2f}")
   ```

Sources: [demo04_clustering.py:23-61]()

## Applications and Use Cases

Speaker clustering has several practical applications:

1. **Speaker identification**: Group similar voices to identify unique speakers
2. **Voice characteristic analysis**: Discover natural properties in voice data
3. **Dataset exploration**: Understand the distribution of speakers in a dataset
4. **Voice-based user segmentation**: Group users by voice characteristics
5. **Data preparation**: Create balanced datasets for training voice models

## Limitations and Considerations

When using speaker clustering with Resemblyzer, keep in mind:

1. **Clustering results can vary**: Different parameters for UMAP (e.g., `min_dist`, `n_neighbors`) can lead to different clustering results.
2. **Emergent properties are data-dependent**: The properties that emerge (sex, accent, age) depend on the diversity and distribution of the dataset.
3. **Computational requirements**: UMAP can be computationally intensive for large datasets.
4. **Interpretability**: The clusters that form may not always have clear interpretations.
5. **Sample quality**: The quality of the audio samples affects the quality of the embeddings and subsequent clustering.

```python
# Different UMAP parameters can lead to different clustering results
projs1 = plot_projections(utterance_embeds, speakers, min_dist=0.1)  # Tighter clusters
projs2 = plot_projections(utterance_embeds, speakers, min_dist=2.0)  # More spread out
```

Sources: [demo04_clustering.py:9-20]()

## Related Wiki Pages

- [Voice Embeddings](#4): Understand how voice embeddings are generated
- [Voice Embedding Visualization](#5.3): Learn more about visualizing embeddings in 2D space
- [Speaker Diarization](#5.2): For identifying who spoke when in continuous audio

---

# Page: Fake Speech Detection

# Fake Speech Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio_data/donald_trump/fake/0ghm5Cqpfwk.mp3](audio_data/donald_trump/fake/0ghm5Cqpfwk.mp3)
- [demo05_fake_speech_detection.py](demo05_fake_speech_detection.py)
- [plots/fake_speech_detection.png](plots/fake_speech_detection.png)

</details>



## Purpose and Scope

This document explains how to use Resemblyzer to implement a basic form of fake speech detection by comparing voice embeddings. The method requires reference audio from the target speaker that is known to be authentic, making it suitable for targeted verification scenarios rather than universal fake speech detection.

## Overview

Fake speech detection in Resemblyzer leverages the library's ability to generate voice embeddings that capture a speaker's voice characteristics. By comparing embeddings from known authentic speech with test samples, we can detect synthetic or cloned speech that may show subtle differences in voice characteristics.

The basic process involves:
1. Collecting reference audio samples known to be authentic from the target speaker
2. Computing voice embeddings for both reference and test samples
3. Calculating similarity scores between test samples and the reference set
4. Using a threshold to classify samples as real or fake based on similarity scores

## Implementation Architecture

### Fake Speech Detection Pipeline

```mermaid
flowchart LR
    AudioReference["Reference Audio\n(Known Real)"] --> Preprocess1["preprocess_wav()"]
    Preprocess1 --> Encoder1["VoiceEncoder\nembed_utterance()"]
    Encoder1 --> ReferenceEmbeddings["Reference\nEmbeddings"]
    
    AudioTest["Test Audio\n(Unknown)"] --> Preprocess2["preprocess_wav()"]
    Preprocess2 --> Encoder2["VoiceEncoder\nembed_utterance()"]
    Encoder2 --> TestEmbeddings["Test\nEmbeddings"]
    
    ReferenceEmbeddings --> SimilarityCalculation["Similarity Calculation\n(Matrix Multiplication)"]
    TestEmbeddings --> SimilarityCalculation
    
    SimilarityCalculation --> SimilarityScores["Similarity\nScores"]
    SimilarityScores --> Threshold["Threshold\nComparison"]
    Threshold --> Classification["Classification\n(Real or Fake)"]
```

Sources: [demo05_fake_speech_detection.py:1-65]()

### Code Components and Data Flow

```mermaid
flowchart TD
    data_dir["Path(audio_data, donald_trump)"] --> wav_fpaths["wav_fpaths\n(List of audio paths)"]
    wav_fpaths --> preprocess_wav["preprocess_wav()\nAudio Preprocessing"]
    preprocess_wav --> wavs["wavs\n(Processed Audio Arrays)"]
    
    wavs --> VoiceEncoder["VoiceEncoder()\nembed_utterance()"]
    VoiceEncoder --> embeds["embeds\n(Voice Embeddings)"]
    
    embeds --> split["Ground Truth Selection\nRandom selection of real samples"]
    split --> gt_embeds["gt_embeds\n(Reference Embeddings)"]
    split --> test_embeds["test_embeds\n(Test Embeddings)"]
    
    gt_embeds --> matrix_mult["Matrix Multiplication\n(gt_embeds @ embeds.T)"]
    test_embeds --> matrix_mult
    
    matrix_mult --> mean["Mean Along Axis 0"]
    mean --> scores["similarity_scores"]
    
    scores --> threshold["Threshold Comparison\n(0.84)"]
    threshold --> classification["Classification\n(Real or Fake)"]
    
    classification --> visualization["Visualization\n(Bar Chart)"]
```

Sources: [demo05_fake_speech_detection.py:21-65]()

## Implementation Details

### Loading and Preprocessing Audio

First, the audio files are loaded and preprocessed:

```python
data_dir = Path("audio_data", "donald_trump")
wav_fpaths = list(data_dir.glob("**/*.mp3"))
wavs = [preprocess_wav(wav_fpath) for wav_fpath in tqdm(wav_fpaths, "Preprocessing wavs", len(wav_fpaths), unit=" utterances")]
```

The `preprocess_wav()` function (covered in detail in [Audio Processing](#3.2)) normalizes the volume, trims silences, and ensures consistent audio format for the encoder.

Sources: [demo05_fake_speech_detection.py:21-25]()

### Computing Voice Embeddings

Next, voice embeddings are computed for all audio samples:

```python
encoder = VoiceEncoder()
embeds = np.array([encoder.embed_utterance(wav) for wav in wavs])
speakers = np.array([fpath.parent.name for fpath in wav_fpaths])
names = np.array([fpath.stem for fpath in wav_fpaths])
```

This generates a high-dimensional vector representation for each audio sample that captures the speaker's voice characteristics. The `VoiceEncoder` class is covered in more detail in [VoiceEncoder](#3.1).

Sources: [demo05_fake_speech_detection.py:28-32]()

### Selecting Ground Truth References

For fake speech detection, reference samples known to be authentic are needed:

```python
gt_indices = np.random.choice(*np.where(speakers == "real"), 6, replace=False) 
mask = np.zeros(len(embeds), dtype=bool)
mask[gt_indices] = True
gt_embeds = embeds[mask]
gt_names = names[mask]
gt_speakers = speakers[mask]
embeds, speakers, names = embeds[~mask], speakers[~mask], names[~mask]
```

In this implementation, 6 samples from the "real" category are randomly selected as ground truth references.

Sources: [demo05_fake_speech_detection.py:35-42]()

### Computing Similarity Scores

The similarity between each test sample and all reference samples is computed:

```python
scores = (gt_embeds @ embeds.T).mean(axis=0)
```

This operation:
1. Performs matrix multiplication between reference embeddings and test embeddings
2. Computes the mean similarity across all reference embeddings for each test sample

Sources: [demo05_fake_speech_detection.py:46]()

### Classification and Visualization

Finally, the results are sorted and visualized:

```python
sort = np.argsort(scores)[::-1]
scores, names, speakers = scores[sort], names[sort], speakers[sort]

fig, _ = plt.subplots(figsize=(6, 6))
indices = np.arange(len(scores))
plt.axhline(0.84, ls="dashed", label="Prediction threshold", c="black")
plt.bar(indices[speakers == "real"], scores[speakers == "real"], color="green", label="Real")
plt.bar(indices[speakers == "fake"], scores[speakers == "fake"], color="red", label="Fake")
```

A threshold of 0.84 is used to classify samples. Samples with similarity scores above this threshold are classified as real, while those below are classified as fake.

Sources: [demo05_fake_speech_detection.py:49-65]()

## Sample Results

The demo generates a visualization showing similarity scores for each test sample, with real and fake samples clearly differentiated:

| Sample Type | Typical Similarity Score | Classification |
|-------------|--------------------------|----------------|
| Real Speech | > 0.84                   | Authentic      |
| Fake Speech | < 0.84                   | Synthetic      |

The threshold of 0.84 was empirically determined to provide good separation between real and fake samples in the demo, but may need adjustment for different speakers or contexts.

Sources: [demo05_fake_speech_detection.py:53-65](), [plots/fake_speech_detection.png]()

## Example Usage

Here's a simplified example of how to use Resemblyzer for fake speech detection:

```python
from resemblyzer import preprocess_wav, VoiceEncoder
import numpy as np

# 1. Load the encoder
encoder = VoiceEncoder()

# 2. Preprocess reference and test audio
reference_wavs = [preprocess_wav(ref_path) for ref_path in reference_paths]
test_wavs = [preprocess_wav(test_path) for test_path in test_paths]

# 3. Generate embeddings
reference_embeds = np.array([encoder.embed_utterance(wav) for wav in reference_wavs])
test_embeds = np.array([encoder.embed_utterance(wav) for wav in test_wavs])

# 4. Compute similarity scores
similarity_scores = (reference_embeds @ test_embeds.T).mean(axis=0)

# 5. Classify using a threshold
threshold = 0.84
predictions = similarity_scores >= threshold
```

Sources: [demo05_fake_speech_detection.py:1-65]()

## Limitations and Considerations

This approach to fake speech detection has several important limitations:

1. **Reference Requirement**: It requires having reference audio from the target speaker that is known to be authentic.

2. **Speaker-Specific**: The detection is speaker-specific and cannot generalize to detecting fake speech from unknown speakers.

3. **Quality Dependence**: Performance depends on the quality and quantity of reference samples.

4. **Threshold Selection**: The threshold value (0.84 in the demo) may need to be adjusted for different speakers or scenarios.

5. **Evolving Technology**: As voice synthesis technology improves, the ability to detect fake speech using this method may diminish.

This approach is not a universal fake speech detector but rather a verification tool for specific speakers where authentic reference samples are available.

Sources: [demo05_fake_speech_detection.py:8-18]()

---

# Page: Visualization Utilities

# Visualization Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_utils.py](demo_utils.py)

</details>



## Purpose and Scope

This page documents the visualization utilities included in the Resemblyzer library, which provide tools for visualizing voice embeddings, similarity matrices, speaker diarization results, and other voice analysis outputs. These utilities are primarily used in the demo applications to illustrate the capabilities of Resemblyzer's voice analysis features.

For information about the applications that use these utilities, see [Applications](#5). For details about voice embeddings that are being visualized, see [Voice Embeddings](#4).

## Overview of Visualization Functions

Resemblyzer includes several visualization functions in the `demo_utils.py` file:

| Function | Description | Primary Use Cases |
|----------|-------------|------------------|
| `plot_similarity_matrix()` | Visualizes similarity matrices between voice embeddings | Voice similarity comparison |
| `plot_histograms()` | Creates histogram visualizations of similarity scores | Fake speech detection, similarity distribution analysis |
| `plot_projections()` | Projects voice embeddings to 2D space using UMAP | Speaker clustering, embedding visualization |
| `interactive_diarization()` | Provides an interactive visualization of speaker diarization | Speaker diarization with audio playback |
| `plot_embedding_as_heatmap()` | Visualizes voice embeddings as heatmaps | Voice embedding analysis |
| `play_wav()` | Utility for playing audio WAV files | Supporting other visualizations |

Sources: [demo_utils.py:41-201]()

## Function Details

### Similarity Matrix Visualization

The `plot_similarity_matrix` function creates a visual representation of a similarity matrix between voice embeddings, allowing for quick identification of speakers and utterance similarities.

```python
plot_similarity_matrix(matrix, labels_a=None, labels_b=None, ax=None, title="")
```

Key parameters:
- `matrix`: 2D numpy array containing similarity scores
- `labels_a`: Optional labels for the x-axis (columns)
- `labels_b`: Optional labels for the y-axis (rows)
- `ax`: Matplotlib axis to plot on (creates new one if None)
- `title`: Plot title

The function uses a heat map visualization with the "inferno" colormap and a fixed color scale from 0.4 to 1.0 to emphasize meaningful differences in similarity scores.

Sources: [demo_utils.py:41-63]()

### Histogram Visualization

The `plot_histograms` function visualizes distributions of similarity scores, which is particularly useful for comparing similarity distributions between different speakers or for real vs. fake speech detection.

```python
plot_histograms(all_samples, ax=None, names=None, title="")
```

Key parameters:
- `all_samples`: List of arrays containing similarity scores
- `names`: Labels for each distribution
- `ax`: Matplotlib axis to plot on
- `title`: Plot title

The function plots overlapping histograms with density normalization and marks the median of each distribution with a dashed line.

Sources: [demo_utils.py:66-87]()

### Embedding Projections

The `plot_projections` function is used to visualize voice embeddings in a 2D space using UMAP dimensionality reduction.

```python
plot_projections(embeds, speakers, ax=None, colors=None, markers=None, 
                 legend=True, title="", **kwargs)
```

Key parameters:
- `embeds`: Voice embeddings to project
- `speakers`: Speaker labels for each embedding
- `colors`: Optional custom colors for different speakers
- `markers`: Optional marker styles for different speakers
- `legend`: Whether to show a legend
- `**kwargs`: Additional parameters passed to UMAP

The function reduces the high-dimensional embeddings to 2D coordinates and creates a scatter plot with different colors and markers for each speaker.

Sources: [demo_utils.py:90-116]()

### Interactive Diarization

The `interactive_diarization` function creates an animated visualization of speaker diarization results synchronized with audio playback.

```python
interactive_diarization(similarity_dict, wav, wav_splits, x_crop=5, show_time=False)
```

Key parameters:
- `similarity_dict`: Dictionary mapping speaker names to similarity arrays
- `wav`: The audio waveform
- `wav_splits`: Time segments for the visualization
- `x_crop`: Width of the visible window in seconds
- `show_time`: Whether to show time on the x-axis

This function provides a real-time visualization of who is speaking when, with confidence indicators based on similarity scores.

Sources: [demo_utils.py:119-182]()

### Embedding Heatmap Visualization

The `plot_embedding_as_heatmap` function visualizes a voice embedding as a 2D heatmap.

```python
plot_embedding_as_heatmap(embed, ax=None, title="", shape=None, color_range=(0, 0.30))
```

Key parameters:
- `embed`: Voice embedding to visualize
- `shape`: Optional shape to reshape the embedding to
- `color_range`: Range of values for the colormap
- `title`: Plot title

This visualization helps to interpret patterns in voice embeddings by representing the embedding values as colors in a grid.

Sources: [demo_utils.py:185-201]()

### Audio Playback Utility

The `play_wav` function is a utility for playing audio WAV files, used to support interactive visualizations.

```python
play_wav(wav, blocking=True)
```

Key parameters:
- `wav`: Audio waveform to play
- `blocking`: Whether to block execution until playback completes

The function uses the sounddevice library to play audio and includes error handling for environments where audio playback is not available.

Sources: [demo_utils.py:30-38]()

## Visualization Components and Relationships

The following diagram illustrates the relationships between visualization functions and the data they visualize:

```mermaid
graph TD
    subgraph "Voice Embedding Pipeline"
        AudioInput["Audio Input"]
        ProcessedWAV["Processed Waveform"]
        VoiceEmbedding["Voice Embedding"]
        SimilarityMatrix["Similarity Matrix"]
        
        AudioInput --> ProcessedWAV
        ProcessedWAV --> VoiceEmbedding
        VoiceEmbedding --> SimilarityMatrix
    end
    
    subgraph "Visualization Utilities (demo_utils.py)"
        playWav["play_wav()"]
        plotSimilarityMatrix["plot_similarity_matrix()"]
        plotHistograms["plot_histograms()"]
        plotProjections["plot_projections()"]
        interactiveDiarization["interactive_diarization()"]
        plotEmbeddingAsHeatmap["plot_embedding_as_heatmap()"]
    end
    
    AudioInput --> playWav
    VoiceEmbedding --> plotProjections
    VoiceEmbedding --> plotEmbeddingAsHeatmap
    SimilarityMatrix --> plotSimilarityMatrix
    SimilarityMatrix --> plotHistograms
    VoiceEmbedding --> interactiveDiarization
    playWav --> interactiveDiarization
```

Sources: [demo_utils.py:30-201]()

## Application-Visualization Integration

This diagram shows how the visualization utilities are integrated with the demo applications:

```mermaid
graph TD
    subgraph "Demo Applications"
        demo01["demo01_similarity.py"]
        demo02["demo02_diarization.py"]
        demo03["demo03_projection.py"]
        demo04["demo04_clustering.py"]
        demo05["demo05_fake_speech_detection.py"]
    end
    
    subgraph "Visualization Functions"
        plotSimilarityMatrix["plot_similarity_matrix()"]
        plotHistograms["plot_histograms()"]
        plotProjections["plot_projections()"]
        interactiveDiarization["interactive_diarization()"]
        plotEmbeddingAsHeatmap["plot_embedding_as_heatmap()"]
        playWav["play_wav()"]
    end
    
    subgraph "Core Components"
        voiceEncoder["VoiceEncoder"]
        audioProcessing["Audio Processing"]
    end
    
    voiceEncoder --> demo01
    voiceEncoder --> demo02
    voiceEncoder --> demo03
    voiceEncoder --> demo04
    voiceEncoder --> demo05
    
    audioProcessing --> demo01
    audioProcessing --> demo02
    audioProcessing --> demo03
    audioProcessing --> demo04
    audioProcessing --> demo05
    
    demo01 --> plotSimilarityMatrix
    demo02 --> interactiveDiarization
    demo03 --> plotProjections
    demo04 --> plotProjections
    demo05 --> plotHistograms
    
    interactiveDiarization --> playWav
```

Sources: [demo_utils.py:30-201]()

## Customization Options

Most visualization functions accept optional parameters for customization:

| Function | Customization Options |
|----------|----------------------|
| `plot_similarity_matrix()` | Custom axis labels, colormap range, title |
| `plot_histograms()` | Distribution names, color customization, title |
| `plot_projections()` | Markers, colors, legend visibility, UMAP parameters |
| `interactive_diarization()` | Time window width, time axis visibility |
| `plot_embedding_as_heatmap()` | Shape of the heatmap, color range, title |

Sources: [demo_utils.py:41-201]()

## Color Handling

The visualization utilities include predefined color schemes:

1. Default Matplotlib colors accessed via `plt.rcParams["axes.prop_cycle"].by_key()["color"]`
2. Custom color array defined in `_my_colors` with 14 distinct colors

These color schemes are used consistently across different visualizations to maintain uniformity in the visual representation of speakers and other categorical data.

Sources: [demo_utils.py:11-27]()

## Integration with External Libraries

The visualization utilities leverage several external libraries:

- **Matplotlib**: For creating all static visualizations
- **Matplotlib Animation**: For creating interactive diarization animation
- **UMAP**: For dimensionality reduction in `plot_projections()`
- **Numpy**: For data manipulation
- **Sounddevice**: For audio playback in `play_wav()`

Sources: [demo_utils.py:1-9]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemblyzer/__init__.py](resemblyzer/__init__.py)
- [resemblyzer/audio.py](resemblyzer/audio.py)
- [resemblyzer/voice_encoder.py](resemblyzer/voice_encoder.py)

</details>



This page provides a comprehensive reference for all public APIs in the Resemblyzer library. For an overview of the library and its purpose, see [Overview](#1). For installation instructions, see [Installation & Setup](#2).

## Core Classes and Functions

```mermaid
classDiagram
    class "VoiceEncoder" {
        +__init__(device, verbose, weights_fpath)
        +forward(mels)
        +compute_partial_slices(n_samples, rate, min_coverage)
        +embed_utterance(wav, return_partials, rate, min_coverage)
        +embed_speaker(wavs)
    }
    
    class "Audio Functions" {
        +preprocess_wav(fpath_or_wav, source_sr)
        +wav_to_mel_spectrogram(wav)
        +trim_long_silences(wav)
        +normalize_volume(wav, target_dBFS, increase_only, decrease_only)
    }
    
    "VoiceEncoder" --> "Audio Functions" : uses
```

Sources: [resemblyzer/voice_encoder.py](), [resemblyzer/audio.py]()

## VoiceEncoder

The central class for generating voice embeddings from audio input.

### Constructor

```python
VoiceEncoder(device=None, verbose=True, weights_fpath=None)
```

**Parameters:**
- `device`: Union[str, torch.device] - The device to run the model on. If None, uses CUDA if available, otherwise CPU.
- `verbose`: bool - Whether to print loading information.
- `weights_fpath`: Union[Path, str] - Path to a custom model file. If None, uses the built-in "pretrained.pt" model.

Sources: [resemblyzer/voice_encoder.py:12-49]()

### Methods

#### forward

```python
forward(mels: torch.FloatTensor)
```

Computes embeddings for a batch of mel spectrograms.

**Parameters:**
- `mels`: torch.FloatTensor - A batch of mel spectrograms of shape (batch_size, n_frames, n_channels)

**Returns:**
- torch.FloatTensor - Embeddings of shape (batch_size, embedding_size), L2-normalized to the range [0, 1]

Sources: [resemblyzer/voice_encoder.py:51-64]()

#### compute_partial_slices

```python
compute_partial_slices(n_samples: int, rate, min_coverage)
```

Static method that computes where to split an utterance into partial segments.

**Parameters:**
- `n_samples`: int - Number of samples in the waveform
- `rate`: float - How many partial utterances per second (default: 1.3)
- `min_coverage`: float - Minimum coverage threshold for including the last partial utterance (default: 0.75)

**Returns:**
- Tuple - Waveform slices and mel spectrogram slices as lists of array slices

Sources: [resemblyzer/voice_encoder.py:67-117]()

#### embed_utterance

```python
embed_utterance(wav: np.ndarray, return_partials=False, rate=1.3, min_coverage=0.75)
```

Computes an embedding for a single utterance by averaging embeddings of partial utterances.

**Parameters:**
- `wav`: np.ndarray - Preprocessed utterance waveform
- `return_partials`: bool - Whether to return partial embeddings
- `rate`: float - How many partial utterances per second
- `min_coverage`: float - Minimum coverage threshold

**Returns:**
- np.ndarray - The utterance embedding of shape (model_embedding_size,)
- If `return_partials=True`: also returns partial embeddings and wav slices

Sources: [resemblyzer/voice_encoder.py:119-164]()

#### embed_speaker

```python
embed_speaker(wavs: List[np.ndarray], **kwargs)
```

Computes the embedding for a collection of wavs from the same speaker.

**Parameters:**
- `wavs`: List[np.ndarray] - List of preprocessed waveforms
- `**kwargs`: Additional arguments for embed_utterance()

**Returns:**
- np.ndarray - The speaker embedding of shape (model_embedding_size,)

Sources: [resemblyzer/voice_encoder.py:166-177]()

## Audio Processing Functions

```mermaid
flowchart TD
    subgraph "Audio Processing Pipeline"
        A["Raw Audio"] --> B["preprocess_wav()"]
        B --> C["normalize_volume()"]
        B --> D["trim_long_silences()"]
        C --> E["Preprocessed Waveform"]
        D --> E
        E --> F["wav_to_mel_spectrogram()"]
        F --> G["Mel Spectrogram"]
        G --> H["VoiceEncoder.forward()"]
        H --> I["Voice Embedding"]
    end
```

Sources: [resemblyzer/audio.py](), [resemblyzer/voice_encoder.py]()

### preprocess_wav

```python
preprocess_wav(fpath_or_wav: Union[str, Path, np.ndarray], source_sr: Optional[int]=None)
```

Applies preprocessing operations to a waveform either on disk or in memory.

**Parameters:**
- `fpath_or_wav`: Union[str, Path, np.ndarray] - Either a filepath to an audio file or the waveform as a numpy array
- `source_sr`: Optional[int] - If passing a waveform, the original sampling rate

**Returns:**
- np.ndarray - Preprocessed waveform resampled to match library hyperparameters

Sources: [resemblyzer/audio.py:13-39]()

### wav_to_mel_spectrogram

```python
wav_to_mel_spectrogram(wav)
```

Derives a mel spectrogram from a preprocessed audio waveform.

**Parameters:**
- `wav`: np.ndarray - Preprocessed audio waveform

**Returns:**
- np.ndarray - Mel spectrogram of shape (n_frames, n_mels)

Sources: [resemblyzer/audio.py:42-54]()

### trim_long_silences

```python
trim_long_silences(wav)
```

Ensures segments without voice remain no longer than a threshold.

**Parameters:**
- `wav`: np.ndarray - Raw waveform as a numpy array of floats

**Returns:**
- np.ndarray - Same waveform with silences trimmed away

Sources: [resemblyzer/audio.py:57-97]()

### normalize_volume

```python
normalize_volume(wav, target_dBFS, increase_only=False, decrease_only=False)
```

Normalizes the volume of an audio waveform.

**Parameters:**
- `wav`: np.ndarray - Audio waveform
- `target_dBFS`: float - Target dB Full Scale level
- `increase_only`: bool - Only increase volume if needed
- `decrease_only`: bool - Only decrease volume if needed

**Returns:**
- np.ndarray - Volume-normalized waveform

Sources: [resemblyzer/audio.py:100-108]()

## Voice Embedding Process

```mermaid
sequenceDiagram
    participant "Client Code" as C
    participant "AudioProcessing" as A
    participant "VoiceEncoder" as V
    
    C->>A: preprocess_wav(audio_file)
    A->>A: normalize_volume()
    A->>A: trim_long_silences()
    A->>C: preprocessed_wav
    
    C->>V: create VoiceEncoder()
    V->>V: load pretrained model
    
    C->>V: embed_utterance(preprocessed_wav)
    V->>V: compute_partial_slices()
    V->>A: wav_to_mel_spectrogram()
    A->>V: mel spectrogram
    V->>V: forward(mels)
    V->>C: embedding
```

Sources: [resemblyzer/voice_encoder.py](), [resemblyzer/audio.py]()

## Import Structure

```mermaid
graph LR
    subgraph "Public API"
        A["resemblyzer.__init__"]
        B["VoiceEncoder"]
        C["preprocess_wav"]
        D["wav_to_mel_spectrogram"]
        E["trim_long_silences"]
        F["normalize_volume"]
        G["sampling_rate"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

Sources: [resemblyzer/__init__.py:1-6]()

## Usage Examples

### Basic Usage

To generate an embedding for a voice:

```python
from resemblyzer import VoiceEncoder, preprocess_wav
from pathlib import Path

# Preprocess the wav file
wav_path = Path("path/to/audio.wav")
wav = preprocess_wav(wav_path)

# Create the encoder
encoder = VoiceEncoder()

# Generate the embedding
embedding = encoder.embed_utterance(wav)
print(embedding)  # 256-dimensional embedding vector
```

Sources: [README.md:46-58]()

### Speaker Verification

To compare two voices for verification:

```python
from resemblyzer import VoiceEncoder, preprocess_wav
import numpy as np

# Preprocess both wav files
wav1 = preprocess_wav("speaker1_sample.wav")
wav2 = preprocess_wav("unknown_sample.wav")

# Create the encoder
encoder = VoiceEncoder()

# Generate embeddings
embed1 = encoder.embed_utterance(wav1)
embed2 = encoder.embed_utterance(wav2)

# Compute similarity (cosine similarity)
similarity = np.dot(embed1, embed2)
print(f"Similarity score: {similarity:.3f}")

# Verify speaker (example threshold)
threshold = 0.75
is_same_speaker = similarity > threshold
print(f"Same speaker: {is_same_speaker}")
```

Sources: [README.md:29-34]()

## Key Hyperparameters

The following table lists the key hyperparameters used in the library:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sampling_rate` | Audio sampling rate | 16000 Hz |
| `mel_window_length` | Window length for mel spectrogram | 25 ms |
| `mel_window_step` | Window step for mel spectrogram | 10 ms |
| `mel_n_channels` | Number of mel channels | 40 |
| `model_hidden_size` | LSTM hidden size | 256 |
| `model_embedding_size` | Dimension of output embeddings | 256 |
| `model_num_layers` | Number of LSTM layers | 3 |
| `vad_window_length` | Window length for voice activity detection | 30 ms |
| `vad_moving_average_width` | Moving average width for VAD | 8 |
| `vad_max_silence_length` | Maximum silence length in VAD | 6 |
| `audio_norm_target_dBFS` | Target dB Full Scale for normalization | -30 |

Sources: [resemblyzer/hparams.py]() (inferred from usage)

---

# Page: Development & License

# Development & License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document provides information for developers who want to contribute to the Resemblyzer project and details about the license under which the software is distributed. For information about using Resemblyzer as a library, see [Overview](#1) or [Installation & Setup](#2).

## License Information

Resemblyzer is licensed under the Apache License, Version 2.0, a permissive open-source license that balances openness with appropriate protections.

### Key License Terms

| Permissions | Limitations | Conditions |
|-------------|-------------|------------|
| Commercial use | Trademark use | License and copyright notice |
| Modification | Liability | State changes |
| Distribution | Warranty | |
| Patent use | | |
| Private use | | |

The complete license text is available in the project repository.

Sources: [LICENSE:1-191]()

## Copyright Notice

```
Copyright 2019 Resemble.AI

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

Sources: [LICENSE:178-191]()

## Development Setup

### Development Environment Setup

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Setup Development Environment"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Submit Pull Request"]
    
    A --- |"git clone command"| G["GitHub Repository"]
    B --- |"pip install -e ."| H["Editable Installation"]
    D --- |"edit"| I["resemblyzer/voice_encoder.py"]
    D --- |"edit"| J["resemblyzer/audio.py"]
    D --- |"edit"| K["resemblyzer/hparams.py"]
    D --- |"create/modify"| L["demo scripts"]
```

Development Setup Workflow

Sources: Repository structure and common development practices

### Development Dependencies

Resemblyzer development requires:

- Python 3.6+
- NumPy
- PyTorch
- Librosa
- webrtcvad
- Matplotlib (for demos and visualizations)
- SciPy
- umap-learn (for embedding visualization)
- scikit-learn (for clustering applications)

## Project Structure for Developers

```mermaid
graph TD
    subgraph "Project Structure"
        A["resemblyzer/"] --> B["voice_encoder.py: VoiceEncoder class"]
        A --> C["audio.py: Audio processing functions"]
        A --> D["hparams.py: Hyperparameters"]
        A --> E["__init__.py: Package exports"]
        
        F["demo/"] --> G["demo01_similarity.py"]
        F --> H["demo02_diarization.py"]
        F --> I["demo03_projection.py"]
        F --> J["demo04_clustering.py"]
        F --> K["demo05_fake_speech_detection.py"]
        
        L["setup.py: Installation config"]
        M["LICENSE: Apache 2.0"]
        N[".gitignore: Development filters"]
    end
```

Project File Structure and Components

Sources: Repository organization

### Key Files for Developers

| File | Purpose | Development Considerations |
|------|---------|----------------------------|
| `voice_encoder.py` | Implements the core VoiceEncoder class | Central component, handle with care |
| `audio.py` | Contains audio processing functions | Audio preprocessing pipeline |
| `hparams.py` | Defines hyperparameters | Configuration settings |
| `demo/*.py` | Example applications | Demonstrate functionality |
| `.gitignore` | Specifies ignored files | Prevents committing temporary files |

Sources: Repository files

## Development Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Implement Changes"]
    C --> D["Run Tests"]
    D --> E["Commit Changes"]
    E --> F["Push to Fork"]
    F --> G["Create Pull Request"]
    
    C --> |"follows"| H["PEP 8 Guidelines"]
    C --> |"updates"| I["Documentation"]
    D --> |"verifies"| J["Functionality"]
    E --> |"includes"| K["Clear Commit Message"]
```

Contribution Workflow

Sources: Standard Git contribution practices

### Version Control

The repository uses Git for version control with a comprehensive `.gitignore` file that excludes:

- Python bytecode files (*.pyc, __pycache__/)
- Build and distribution artifacts (build/, dist/, *.egg-info/)
- IDE configuration files (.idea/, .vscode/)
- System-specific files (.DS_Store)
- Virtual environments (env/, venv/)
- Jupyter Notebook checkpoints (.ipynb_checkpoints/)
- PyTorch model files (except for the pretrained model)

Sources: [.gitignore:1-133]()

## Code Organization for Contributors

```mermaid
graph TD
    subgraph "Core Components"
        A["VoiceEncoder Class"] --> |"uses"| B["Pretrained Model"]
        A --> |"implements"| C["LSTM Network"]
        A --> |"generates"| D["Voice Embeddings"]
        
        E["Audio Processing"] --> |"implements"| F["preprocess_wav()"]
        E --> |"implements"| G["normalize_volume()"]
        E --> |"implements"| H["trim_long_silences()"]
        E --> |"implements"| I["wav_to_mel_spectrogram()"]
        
        J["Hyperparameters"] --> |"configures"| A
        J --> |"configures"| E
    end
    
    subgraph "Demo Applications"
        K["Voice Similarity"] --> |"uses"| A
        L["Speaker Diarization"] --> |"uses"| A
        M["Embedding Visualization"] --> |"uses"| A
        N["Speaker Clustering"] --> |"uses"| A
        O["Fake Speech Detection"] --> |"uses"| A
    end
```

Code Component Relationships

Sources: Core architecture from system diagrams

## Best Practices for Contributors

1. **Code Style**: Follow PEP 8 Python style guidelines
2. **Documentation**: Update docstrings and comments for any changes
3. **Testing**: Test your changes thoroughly before submitting
4. **Commits**: Write clear, descriptive commit messages
5. **Pull Requests**: Reference any relevant issues and describe your changes

## Attribution Requirements

When using or modifying Resemblyzer:

1. Maintain the copyright notice in all files
2. Include the license text when distributing
3. Document changes made to the original code
4. Use proper attribution when building on this work

## Known Development Considerations

- The repository includes a pretrained model that the VoiceEncoder class depends on
- Audio processing functions handle normalization, voice activity detection, and mel spectrogram conversion
- Demo applications provide examples for implementing various voice analysis tasks
- The system architecture follows a pipeline pattern from audio input to voice embeddings to applications

Sources: System architecture diagrams
# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/toolbox/ui.py
- gen_voice.py
- models/vocoder/wavernn/audio.py
- requirements.txt

</details>



MockingBird is a real-time voice cloning system that enables the generation of speech in a target speaker's voice from arbitrary text input. The system is primarily designed for Mandarin Chinese, though it has been tested with various Chinese datasets and has broader capabilities.

This page provides a high-level overview of the MockingBird system, explaining its architecture, core components, and primary features. For detailed installation instructions, see the [Installation Guide](#1.2).

## System Architecture

MockingBird follows a modular three-part architecture that separates the voice cloning process into distinct components: encoder, synthesizer, and vocoder.

### Core Components Diagram

```mermaid
graph TD
    ReferenceAudio["Reference Audio"] --> Encoder["Encoder (models.encoder.inference)"]
    Encoder --> SpeakerEmbedding["Speaker Embedding (numpy array)"]
    InputText["Input Text"] --> Synthesizer["Synthesizer (models.synthesizer.inference.Synthesizer)"]
    SpeakerEmbedding --> Synthesizer
    Synthesizer --> MelSpectrogram["Mel Spectrogram (numpy array)"]
    MelSpectrogram --> Vocoder["Vocoder (models.vocoder.hifigan.inference)"]
    Vocoder --> GeneratedSpeech["Generated Speech (numpy array)"]
```

Sources: [gen_voice.py:1-3](), [gen_voice.py:52-71]()

### Encoder

The encoder extracts speaker-specific voice characteristics from reference audio, creating a fixed-dimensional speaker embedding. This component allows the system to capture the unique vocal qualities of the target speaker.

```python
# Load encoder model and extract speaker embedding
encoder.load_model(enc_model_fpath)
encoder_wav = synthesizer.load_preprocess_wav(in_fpath)
embed, partial_embeds, _ = encoder.embed_utterance(encoder_wav, return_partials=True)
```

Sources: [gen_voice.py:69-74]()

### Synthesizer

The synthesizer takes text input and a speaker embedding to generate mel spectrograms that represent the text spoken in the target voice. It combines linguistic content (text) with voice characteristics (speaker embedding).

```python
# Initialize synthesizer and generate spectrograms
synthesizer = Synthesizer(syn_model_fpath)
specs = synthesizer.synthesize_spectrograms(texts, embeds, style_idx=-1, min_stop_token=4, steps=400)
```

Sources: [gen_voice.py:70](), [gen_voice.py:19]()

### Vocoder

The vocoder converts mel spectrograms into audio waveforms, producing the final speech output. MockingBird supports multiple vocoder implementations, including WaveRNN, HiFi-GAN, and Fre-GAN.

```python
# Convert spectrogram to audio waveform
generated_wav, output_sample_rate = vocoder.infer_waveform(spec)
```

Sources: [gen_voice.py:27]()

## Voice Generation Process

The complete voice generation process in MockingBird is orchestrated by the `gen_voice.py` script, which connects all components in a pipeline.

### Voice Generation Pipeline

```mermaid
sequenceDiagram
    participant User
    participant GenVoice as gen_voice.py
    participant Encoder as models.encoder.inference
    participant Synthesizer as models.synthesizer.inference.Synthesizer
    participant Vocoder as models.vocoder.hifigan.inference
    
    User->>GenVoice: Input text file and reference audio
    GenVoice->>Encoder: load_model(enc_model_fpath)
    GenVoice->>Synthesizer: Synthesizer(syn_model_fpath)
    GenVoice->>Vocoder: load_model(voc_model_fpath)
    GenVoice->>Encoder: embed_utterance(encoder_wav)
    Note over Encoder: Extracts speaker embedding
    GenVoice->>GenVoice: Process text input
    GenVoice->>Synthesizer: synthesize_spectrograms(texts, embeds)
    Note over Synthesizer: Generates spectrograms
    GenVoice->>Vocoder: infer_waveform(spec)
    Note over Vocoder: Converts to audio
    GenVoice->>User: Return generated audio file
```

Sources: [gen_voice.py:52-97]()

The generation process follows these steps:
1. Load pre-trained models for each component
2. Extract speaker embedding from reference audio
3. Process input text (including segmentation for long texts)
4. Generate mel spectrograms using the synthesizer
5. Convert spectrograms to audio waveforms using the vocoder
6. Post-process and save the resulting audio

## User Interfaces

MockingBird provides three different interfaces for user interaction, each serving different use cases.

### Interface Options

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface (gen_voice.py)"]
    User --> WebUI["Web Interface (web.py)"]
    User --> Toolbox["Toolbox Interface (demo_toolbox.py)"]
    
    CLI --> Core["Core Voice Cloning Components"]
    WebUI --> Core
    Toolbox --> Core
    
    Core --> Encoder["models.encoder.inference"]
    Core --> Synthesizer["models.synthesizer.inference.Synthesizer"]
    Core --> Vocoder["models.vocoder.hifigan.inference"]
```

Sources: [README.md:147-157](), [README-CN.md:149-161]()

### Command Line Interface

The command line interface in `gen_voice.py` allows for batch processing of text-to-speech conversion:

```
python gen_voice.py <text_file.txt> <reference_audio.wav>
```

This interface is suitable for automated processing or integration with other scripts.

Sources: [gen_voice.py:98-118]()

### Web Interface

The web interface (`web.py`) provides a browser-based UI for voice cloning, accessed at `http://localhost:8080` by default when running:

```
python web.py
```

This interface is useful for remote access or when a graphical interface is preferred without installing additional dependencies.

Sources: [README.md:148-149](), [README-CN.md:152-156]()

### Toolbox Interface

The toolbox interface (`demo_toolbox.py`) offers a desktop application with an interactive UI for experimentation:

```
python demo_toolbox.py -d <datasets_root>
```

The toolbox provides advanced features including:
- Visual representation of speaker embeddings
- Mel spectrogram visualization
- Interactive text input and voice generation
- Voice conversion capabilities
- Recording new reference audio

Sources: [README.md:152-153](), [README-CN.md:157-161](), [control/toolbox/ui.py:43-700]()

## Audio Processing

MockingBird includes comprehensive audio processing utilities for handling different audio formats and representations.

Key audio processing functions include:
- Loading and saving WAV files
- Generating mel spectrograms from raw audio
- Converting between different audio representations
- Normalizing and preprocessing audio signals

```python
# Loading WAV files
def load_wav(path):
    return librosa.load(str(path), sr=hp.sample_rate)[0]

# Generating mel spectrograms
def melspectrogram(y):
    D = stft(y)
    S = amp_to_db(linear_to_mel(np.abs(D)))
    return normalize(S)
```

Sources: [models/vocoder/wavernn/audio.py:19-22](), [models/vocoder/wavernn/audio.py:78-81]()

## Voice Conversion

In addition to text-to-speech synthesis, MockingBird supports voice conversion (VC), allowing conversion of speech from one voice to another without changing the content.

Voice conversion can be accessed through the toolbox interface with the `-vc` flag:

```
python demo_toolbox.py -vc -d <datasets_root>
```

This feature uses two additional components:
1. PPG (Phonetic Posterior Grams) extractor - extracts content from source speech
2. PPG2Mel converter - converts content to target voice's mel spectrograms

Sources: [README-CN.md:163-191]()

## Model Training

MockingBird supports training of all its components, allowing users to create custom models tailored to specific voices or languages.

Training processes include:
1. Data preprocessing - preparing audio datasets for training
2. Encoder training - learning to extract speaker embeddings
3. Synthesizer training - learning to generate spectrograms from text and embeddings
4. Vocoder training - learning to convert spectrograms to waveforms

For detailed instructions on training specific components, see the [Model Training](#4) section.

Sources: [README.md:96-146](), [README-CN.md:96-148]()

## Supported Datasets

MockingBird has been tested with multiple Chinese datasets:

| Dataset | Description | Source |
|---------|-------------|--------|
| aidatatang_200zh | 200-hour Mandarin speech corpus | OpenSLR |
| magicdata | Mandarin speech corpus | OpenSLR |
| aishell3 | Multi-speaker Mandarin speech corpus | OpenSLR |
| data_aishell | Mandarin speech corpus | OpenSLR |

For more information on dataset acquisition and preparation, see the [Dataset Acquisition](#3.1) section.

Sources: [README.md:175-180](), [README-CN.md:208-214]()

## Technical Requirements

MockingBird requires:
- Python 3.7 or higher
- PyTorch
- ffmpeg
- Various Python packages (specified in `requirements.txt`)

The system is compatible with:
- Windows
- Linux
- MacOS (including M1 chips with specific setup)

Sources: [README.md:23-46](), [README-CN.md:22-46](), [requirements.txt:1-35]()

## Getting Started

To get started with MockingBird:
1. Install the required dependencies
2. Prepare pre-trained models (or train your own)
3. Use one of the interfaces to generate speech

For a step-by-step installation guide, see the [Installation Guide](#1.2).
For model preparation instructions, see the [Core Components](#2) section.

Sources: [README.md:23-146](), [README-CN.md:22-148]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- gen_voice.py
- utils/modelutils.py

</details>



This document describes the system architecture of MockingBird, a real-time voice cloning system primarily designed for Mandarin Chinese. It explains the three-part architecture and how these components interact to convert text to speech using a target voice. For installation instructions, see [Installation Guide](#1.2).

## Overview

MockingBird uses a modular architecture consisting of three primary components that work together to create natural-sounding voice cloning:

```mermaid
graph TD
    subgraph "MockingBird Core Architecture"
        A["Reference Audio"] --> B["Encoder"]
        B --> C["Speaker Embedding"]
        D["Text Input"] --> E["Synthesizer"]
        C --> E
        E --> F["Mel-Spectrogram"]
        F --> G["Vocoder"]
        G --> H["Generated Speech"]
    end
```

**Architecture Components:**
1. **Encoder**: Extracts speaker embeddings from reference audio samples
2. **Synthesizer**: Generates mel-spectrograms from text using speaker embeddings
3. **Vocoder**: Converts mel-spectrograms into audio waveforms

Sources: [README.md:11-18](), [README-CN.md:10-17]()

## Core Components Detail

### Encoder

The encoder is responsible for extracting speaker embeddings (voice characteristics) from reference audio samples. These embeddings capture the unique voice characteristics of the target speaker.

```mermaid
graph LR
    subgraph "Encoder"
        A["Reference Audio"] --> B["Preprocessing"]
        B --> C["Feature Extraction"]
        C --> D["GE2E Loss Network"]
        D --> E["Speaker Embedding Vector"]
    end
```

The encoder implements a Generalized End-to-End loss (GE2E) model for speaker verification, which is adapted for the voice cloning task. The model extracts a fixed-dimensional embedding vector that represents the voice characteristics of the speaker.

Sources: [README.md:168-171](), [README-CN.md:201-204]()

### Synthesizer

The synthesizer is the core component that generates mel-spectrograms from text input and speaker embeddings. It uses a modified Tacotron model with Global Style Tokens.

```mermaid
graph TD
    subgraph "Synthesizer"
        A["Text Input"] --> B["Text Encoder"]
        C["Speaker Embedding"] --> D["Embedding Integration"]
        B --> D
        D --> E["Attention Mechanism"]
        E --> F["Decoder"]
        F --> G["Mel-Spectrogram"]
        H["Style Tokens"] --> D
    end
```

The synthesizer uses an attention mechanism to align the text with the generated audio features, ensuring natural-sounding speech synthesis with proper timing and emphasis.

Sources: [README.md:165-166](), [README-CN.md:198-199]()

### Vocoder

The vocoder converts mel-spectrograms into audio waveforms. MockingBird supports multiple vocoder options:

```mermaid
graph LR
    subgraph "Vocoder Options"
        A["Mel-Spectrogram"] --> B{"Vocoder Type"}
        B -->|"Option 1"| C["WaveRNN"]
        B -->|"Option 2"| D["HiFi-GAN"]
        B -->|"Option 3"| E["Fre-GAN"]
        C --> F["Audio Waveform"]
        D --> F
        E --> F
    end
```

- **WaveRNN**: Efficient neural audio synthesis
- **HiFi-GAN**: Generative adversarial network for high-fidelity speech synthesis
- **Fre-GAN**: Adversarial frequency-consistent audio synthesis

Sources: [README.md:166-167](), [README-CN.md:199-200]()

## System Integration and Data Flow

### Text-to-Speech Process

The complete text-to-speech process integrates all three components:

```mermaid
sequenceDiagram
    participant User
    participant EncoderModule as "Encoder Module"
    participant SynthesizerModule as "Synthesizer Module"
    participant VocoderModule as "Vocoder Module"
    
    User->>EncoderModule: Provide reference audio
    EncoderModule->>EncoderModule: Load model (encoder.load_model)
    EncoderModule->>EncoderModule: Process audio (preprocess_wav)
    EncoderModule->>EncoderModule: Extract embeddings (embed_utterance)
    EncoderModule-->>SynthesizerModule: Speaker embedding vector
    
    User->>SynthesizerModule: Provide text input
    SynthesizerModule->>SynthesizerModule: Load model
    SynthesizerModule->>SynthesizerModule: Process text
    SynthesizerModule->>SynthesizerModule: Generate spectrograms (synthesize_spectrograms)
    SynthesizerModule-->>VocoderModule: Mel-spectrogram
    
    VocoderModule->>VocoderModule: Load model
    VocoderModule->>VocoderModule: Convert to waveform (infer_waveform)
    VocoderModule-->>User: Generated speech audio
```

This process is implemented in the `gen_voice.py` script, which handles the complete pipeline from text input to speech output.

Sources: [gen_voice.py:52-96]()

### Model Loading and Validation

MockingBird implements model validation to ensure the required models are available before execution:

```mermaid
flowchart TD
    A["Application Start"] --> B{"Check Model Paths"}
    B -->|"Valid Encoder"| G["Continue Execution"]
    B -->|"Invalid Encoder"| C{"Check Synthesizer Path"}
    C -->|"Valid Synthesizer"| G
    C -->|"Invalid Synthesizer"| D{"Check Vocoder Path"}
    D -->|"Valid Vocoder"| G
    D -->|"All Paths Invalid"| E["Print Error Message"]
    E --> F["Exit Program"]
```

The `check_model_paths` function in `utils/modelutils.py` ensures at least one model is valid before proceeding with execution.

Sources: [utils/modelutils.py:3-16]()

## Voice Generation Interfaces

MockingBird provides three different user interfaces for voice generation:

```mermaid
graph TD
    subgraph "User Interfaces"
        A["User"] --> B["Web Interface (web.py)"]
        A --> C["Command Line (gen_voice.py)"]
        A --> D["Toolbox (demo_toolbox.py)"]
        
        B --> CoreSystem
        C --> CoreSystem
        D --> CoreSystem
        
        subgraph CoreSystem["Core Voice Cloning System"]
            E["Encoder"]
            F["Synthesizer"]
            G["Vocoder"]
        end
    end
```

1. **Web Interface**: Browser-based interface for voice cloning
2. **Command Line Interface**: Direct usage via `gen_voice.py`
3. **Toolbox Interface**: Desktop UI for interactive voice cloning

Sources: [README.md:147-159](), [README-CN.md:149-160]()

## Voice Conversion Function

In addition to basic text-to-speech, MockingBird also supports voice conversion using a PPG-based approach:

```mermaid
graph LR
    subgraph "Voice Conversion Process"
        A["Source Speech"] --> B["PPG Extractor"]
        B --> C["Phonetic PosteriorGrams"]
        D["Target Speaker Embedding"] --> E["PPG2Mel"]
        C --> E
        E --> F["Mel-Spectrogram"]
        F --> G["Vocoder"]
        G --> H["Converted Speech"]
    end
```

This feature allows conversion of speech from one voice to another without requiring text transcription, similar to a voice changer.

Sources: [README-CN.md:164-191]()

## Technical Implementation

The core voice generation process is implemented in `gen_voice.py`:

```mermaid
flowchart TD
    A["gen_voice.py Entry"] --> B["Load Models"]
    B --> C["Process Reference Audio"]
    C --> D["Extract Speaker Embedding"]
    D --> E["Split Text into Chunks"]
    E --> F["Generate Spectrograms"]
    F --> G["Convert to Waveform"]
    G --> H["Save WAV Files"]
    
    subgraph "Model Loading"
        B1["Load Encoder"] 
        B2["Load Synthesizer"]
        B3["Load Vocoder"]
    end
    
    B --> B1
    B --> B2
    B --> B3
```

Key methods in the implementation:
- `generate_wav`: Main function that orchestrates the entire process
- `gen_one_wav`: Helper function that handles generation for text chunks
- `encoder.embed_utterance`: Extracts speaker embeddings from reference audio
- `synthesizer.synthesize_spectrograms`: Generates mel-spectrograms from text and embeddings
- `vocoder.infer_waveform`: Converts mel-spectrograms to audio waveforms

Sources: [gen_voice.py:15-97]()

## Hardware Requirements

MockingBird is designed to work on both CPU and GPU setups, with the following considerations:

| Hardware | Support | Notes |
|----------|---------|-------|
| GPU | Yes | Tested with Tesla T4 and GTX 2060 |
| CPU | Yes | Slower inference time |
| Operating Systems | Windows, Linux, macOS (M1) | macOS M1 requires special setup |

Memory requirements can be adjusted by modifying batch sizes in various configuration files.

Sources: [README.md:11-14](), [README-CN.md:10-15]()

## System Dependencies

The system requires several key dependencies:

| Dependency | Purpose |
|------------|---------|
| PyTorch | Core deep learning framework |
| ffmpeg | Audio file processing |
| webrtcvad-wheels | Voice activity detection |
| PyQt5 | GUI for the toolbox interface |
| cn2an | Converts Chinese numerals (for better text processing) |

For a complete list of dependencies, refer to the `requirements.txt` file in the repository.

Sources: [README.md:26-36](), [README-CN.md:23-43]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README-CN.md
- README.md
- control/toolbox/ui.py
- data/ckpt/encoder/pretrained.pt
- data/ckpt/vocoder/pretrained/config_16k.json
- data/ckpt/vocoder/pretrained/g_hifigan.pt
- data/ckpt/vocoder/pretrained/pretrained.pt
- gen_voice.py
- models/vocoder/wavernn/audio.py
- monotonic_align/__init__.py
- monotonic_align/core.c
- requirements.txt

</details>



This guide provides comprehensive instructions for setting up the MockingBird voice cloning system on your machine. It covers environment preparation, dependencies installation, and model setup across different operating systems. For information about running the system after installation, see [Voice Generation](#5) and [User Interfaces](#6).

## System Requirements

```mermaid
flowchart TD
    subgraph "Hardware Requirements"
        CPU["CPU: Any modern processor"]
        RAM["RAM: Minimum 8GB, 16GB+ recommended"]
        GPU["GPU: CUDA-compatible for training<br>Optional for inference"]
        DISK["Disk: 10GB+ for codebase and models"]
    end
    
    subgraph "Software Requirements"
        PY["Python: 3.7 or higher"]
        PT["PyTorch: Compatible with CUDA if using GPU"]
        FF["ffmpeg: Audio processing library"]
        PKGS["Python packages: See requirements.txt"]
    end
```

Sources: [README.md:27-34](), [README-CN.md:23-33]()

### Hardware Requirements
- **CPU**: Any modern multi-core processor
- **RAM**: 8GB minimum, 16GB+ recommended 
- **GPU**: Required for training models; recommended for faster inference
  - Compatible with PyTorch (NVIDIA GPUs with CUDA support recommended)
- **Storage**: ~10GB for the codebase, dependencies, and pre-trained models

### Software Requirements
- **Python**: Version 3.7 or higher
- **Operating Systems**: Windows, Linux, or macOS (including Apple Silicon)

## Environment Setup

### Option 1: Setup with pip

```mermaid
flowchart TD
    A["Install Python 3.7+"] -->|System-specific| B["Install PyTorch"]
    B --> C["Install ffmpeg"]
    C --> D["Clone repository"]
    D --> E["Install requirements"]
    E --> F["Install webrtcvad-wheels"]
    
    E -->|If needed| G["Install additional packages<br>(cn2an for gen_voice.py)"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
```

1. **Install Python 3.7 or higher**
   - Download from [python.org](https://www.python.org/downloads/)

2. **Install PyTorch**
   ```bash
   pip install torch torchvision torchaudio
   ```
   - For GPU support, follow instructions on [pytorch.org](https://pytorch.org/get-started/locally/)
   - Note: If you encounter `ERROR: Could not find a version that satisfies the requirement torch==1.9.0+cu102`, try using Python 3.9

3. **Install ffmpeg**
   - Download from [ffmpeg.org](https://ffmpeg.org/download.html)
   - Ensure ffmpeg is in your system PATH

4. **Install required packages**
   ```bash
   pip install -r requirements.txt
   ```

5. **Install webrtcvad (optional)**
   ```bash
   pip install webrtcvad-wheels
   ```

6. **Additional packages (if using gen_voice.py)**
   ```bash
   pip install cn2an
   ```

Sources: [README.md:26-35](), [README-CN.md:22-34](), [requirements.txt:1-35]()

### Option 2: Setup with conda/mamba

```mermaid
flowchart TD
    A["Install Anaconda/Miniconda"] --> B["Create environment from env.yml"]
    B --> C["Activate environment"]
    C --> D["Install additional packages<br>(if needed)"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

1. **Install Anaconda or Miniconda**
   - Download from [anaconda.com](https://www.anaconda.com/products/distribution)

2. **Create environment from env.yml**
   ```bash
   conda env create -n mockingbird -f env.yml
   ```
   or with mamba:
   ```bash
   mamba env create -n mockingbird -f env.yml
   ```

3. **Activate the environment**
   ```bash
   conda activate mockingbird
   ```

4. **Note**: The env.yml file includes the necessary runtime dependencies but not monotonic-align. You'll need to install it separately if you plan to train models.

Sources: [README.md:38-44](), [README-CN.md:35-43]()

## Platform-Specific Setup

### M1/M2 Mac Setup

If you're using an Apple Silicon (M1/M2) Mac, additional steps are required:

```mermaid
flowchart TD
    A["Open Rosetta Terminal"] --> B["Create Python venv"]
    B --> C["Install PyQt5"]
    C --> D["Install pyworld"]
    D --> E["Install ctc-segmentation"]
    E --> F["Install other dependencies"]
    F --> G["Create wrapper script to<br>run under Rosetta"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
```

1. **Open Rosetta Terminal**
   - This is necessary because some packages don't support ARM architecture natively

2. **Create Python virtual environment**
   ```bash
   /usr/bin/python3 -m venv /PathToMockingBird/venv
   source /PathToMockingBird/venv/bin/activate
   ```

3. **Install PyQt5**
   ```bash
   pip install --upgrade pip
   pip install pyqt5
   ```

4. **Install pyworld**
   ```bash
   brew install python
   export CPLUS_INCLUDE_PATH=/opt/homebrew/Frameworks/Python.framework/Headers
   pip install pyworld
   ```

5. **Install ctc-segmentation** (manual compilation required)
   ```bash
   git clone https://github.com/lumaku/ctc-segmentation.git
   cd ctc-segmentation
   cythonize -3 ctc_segmentation/ctc_segmentation_dyn.pyx
   /usr/bin/arch -x86_64 python setup.py build
   /usr/bin/arch -x86_64 python setup.py install --optimize=1 --skip-build
   ```

6. **Create a wrapper script** to run the application under x86 architecture:
   ```bash
   echo '#!/usr/bin/env zsh
   mydir=${0:a:h}
   /usr/bin/arch -x86_64 $mydir/python "$@"' > /PathToMockingBird/venv/bin/pythonM1
   chmod +x /PathToMockingBird/venv/bin/pythonM1
   ```

7. **Run the application** using the wrapper script:
   ```bash
   /PathToMockingBird/venv/bin/pythonM1 demo_toolbox.py
   ```

Sources: [README.md:47-98](), [README-CN.md:45-94]()

## Model Setup

MockingBird requires three types of models to function:

```mermaid
flowchart LR
    subgraph "Required Models"
        direction TB
        A["Encoder Model<br>encoder/saved_models/pretrained.pt"] --> D[Inference Pipeline]
        B["Synthesizer Model<br>synthesizer/saved_models/mandarin.pt"] --> D
        C["Vocoder Model<br>vocoder/saved_models/pretrained/g_hifigan.pt"] --> D
    end
    
    E["Training (Optional)"] -.-> A
    E -.-> B
    E -.-> C
    
    F["Download Pre-trained"] --> A
    F --> B
    F --> C
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

### Option 1: Using Pre-trained Models

1. **Get the pre-trained encoder model**
   - The encoder model is included in the repository at `encoder/saved_models/pretrained.pt`

2. **Get a synthesizer model**
   - Download from community sources:
     - Author's model (75k steps): Baidu drive, extraction code: 4j5d
     - Alternative models are available - see README for links

3. **Get a vocoder model**
   - HiFi-GAN vocoder is included at `vocoder/saved_models/pretrained/g_hifigan.pt`
   - Alternative vocoders (WaveRNN, FreGAN) are available

4. **Place models in the correct directories**:
   - Encoder: `encoder/saved_models/pretrained.pt`
   - Synthesizer: `synthesizer/saved_models/mandarin.pt` (or your preferred name)
   - Vocoder: `vocoder/saved_models/pretrained/g_hifigan.pt`

Sources: [README.md:101-133](), [README-CN.md:96-129](), [gen_voice.py:110-113]()

### Option 2: Training Your Own Models

If you wish to train your own models, the process is different for each component:

#### Encoder Training (Optional)
```bash
# Preprocess dataset
python encoder_preprocess.py <datasets_root> -d librispeech_other,voxceleb1,aidatatang_200zh

# Train encoder
python encoder_train.py my_run <datasets_root>/SV2TTS/encoder
```

#### Synthesizer Training
```bash
# Preprocess dataset
python pre.py <datasets_root> -d aidatatang_200zh -n <number_of_processes>

# Train synthesizer
python ./control/cli/synthesizer_train.py mandarin <datasets_root>/SV2TTS/synthesizer
```

#### Vocoder Training (Optional)
```bash
# Preprocess data for vocoder
python vocoder_preprocess.py <datasets_root> -m <synthesizer_model_path>

# Train WaveRNN vocoder
python ./control/cli/vocoder_train.py <train_id> <datasets_root>

# Or train HiFi-GAN vocoder
python ./control/cli/vocoder_train.py <train_id> <datasets_root> hifigan
```

Sources: [README.md:106-146](), [README-CN.md:99-147]()

## Directory Structure

After installation and model setup, your directory structure should look like this:

```mermaid
graph TD
    subgraph "MockingBird Repository"
        A["Root Directory"] --> B["encoder/"]
        A --> C["synthesizer/"]
        A --> D["vocoder/"]
        A --> E["models/"]
        A --> F["control/"]
        A --> UI["User Interfaces<br>(demo_toolbox.py, web.py, gen_voice.py)"]
        
        B --> BM["saved_models/pretrained.pt"]
        C --> CM["saved_models/mandarin.pt"]
        D --> DM["saved_models/pretrained/g_hifigan.pt"]
        D --> DM2["saved_models/pretrained/config_16k.json"]
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style UI fill:#f9f9f9,stroke:#333
    style BM fill:#f9f9f9,stroke:#333
    style CM fill:#f9f9f9,stroke:#333
    style DM fill:#f9f9f9,stroke:#333
    style DM2 fill:#f9f9f9,stroke:#333
```

## Verification and Troubleshooting

### Verifying the Installation

Test your installation by running one of the user interfaces:

1. **Toolbox Interface**
   ```bash
   python demo_toolbox.py -d <datasets_root>
   ```

2. **Web Interface**
   ```bash
   python web.py
   ```

3. **Command Line Interface**
   ```bash
   python gen_voice.py <text_file.txt> your_wav_file.wav
   ```

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Not enough VRAM | Adjust batch_size in synthesizer/hparams.py and vocoder/wavernn/hparams.py |
| PyTorch installation error | Try using Python 3.9 or check CUDA compatibility |
| Model size mismatch | Check model versions - see issue #37 in the repository |
| Virtual memory error | Increase page file size to 100GB |
| Low CPU/GPU utilization | Adjust batch_size parameters |

Sources: [README.md:174-251](), [README-CN.md:206-282]()

## Next Steps

After completing the installation, you can:

1. **Generate voice using the toolbox**: See [User Interfaces](#6.3)
2. **Run the web server**: See [User Interfaces](#6.2)
3. **Use command-line generation**: See [Command Line Interface](#6.1)
4. **Train your own models**: See [Model Training](#4)

Sources: [README.md:147-158](), [README-CN.md:149-159]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- gen_voice.py
- utils/modelutils.py

</details>



This document provides an overview of the three main components that make up the MockingBird voice cloning system: the Encoder, the Synthesizer, and the Vocoder. Each component plays a specific role in the voice cloning pipeline, and together they enable the generation of speech that mimics a target speaker's voice. For a broader overview of the system, see [Overview](#1), and for detailed explanations of each component, see [Encoder](#2.1), [Synthesizer](#2.2), and [Vocoder](#2.3).

## System Architecture

The MockingBird voice cloning system follows a modular architecture that separates the voice cloning process into three distinct stages:

```mermaid
flowchart LR
    A["Reference Audio"] --> B["Encoder"]
    B --> C["Speaker Embedding"]
    D["Input Text"] --> E["Synthesizer"]
    C --> E
    E --> F["Mel-Spectrogram"]
    F --> G["Vocoder"]
    G --> H["Generated Speech"]

    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
    style E fill:#f5f5f5,stroke:#333,stroke-width:2px
    style G fill:#f5f5f5,stroke:#333,stroke-width:2px
```

**Diagram: Core Components Data Flow**

Sources: [README.md:13-18](), [gen_voice.py:1-4]()

The three core components interact in a sequential pipeline:

1. **Encoder**: Extracts a speaker embedding (voice characteristics) from reference audio
2. **Synthesizer**: Generates mel-spectrograms from text using the speaker embedding
3. **Vocoder**: Converts mel-spectrograms into audible waveforms

## Encoder Component

The Encoder is responsible for extracting speaker-specific characteristics from reference audio. It produces a fixed-dimensional vector (embedding) that captures the unique vocal properties of the speaker.

```mermaid
flowchart TD
    A["Reference Audio"] --> B["Preprocessing"]
    B --> C["encoder.preprocess_wav()"]
    C --> D["Encoder Model"]
    D --> E["encoder.embed_utterance()"]
    E --> F["Speaker Embedding"]
    
    subgraph "Encoder Implementation"
        C
        D["GE2E Model (models.encoder)"]
        E
    end
```

**Diagram: Encoder Component Detail**

Sources: [gen_voice.py:69-74]()

Key characteristics of the Encoder:
- Implementation is based on the Generalized End-to-End (GE2E) loss model for speaker verification
- Trained on speaker verification datasets (e.g., LibriSpeech, VoxCeleb)
- Produces fixed-dimensional embeddings that are independent of the length of the input audio
- Can extract embeddings from partial utterances and combine them for better representation

## Synthesizer Component

The Synthesizer takes text and a speaker embedding as input and generates mel-spectrograms. It is the component that maps linguistic content (text) to acoustic features (spectrograms) while incorporating the voice characteristics from the embedding.

```mermaid
flowchart TD
    A["Input Text"] --> B["Text Processing"]
    C["Speaker Embedding"] --> D["Synthesizer Model"]
    B --> D
    D --> E["Mel-Spectrogram"]
    
    subgraph "Synthesizer Implementation"
        B["Text to Phonetic Tokens"]
        D["Tacotron (models.synthesizer.Synthesizer)"]
    end
```

**Diagram: Synthesizer Component Detail**

Sources: [gen_voice.py:16-23]()

Key characteristics of the Synthesizer:
- Based on Tacotron architecture with GlobalStyleToken (GST) for style modeling
- Trained on Mandarin Chinese datasets (e.g., aidatatang_200zh, magicdata, aishell3)
- Uses an attention mechanism to align text with corresponding audio features
- Produces mel-spectrograms which represent the frequency content of speech over time
- Can handle Chinese text and various text preprocessing tasks

## Vocoder Component

The Vocoder converts mel-spectrograms into audio waveforms. It is responsible for generating the final audio output that sounds natural and resembles the target speaker.

```mermaid
flowchart TD
    A["Mel-Spectrogram"] --> B["Vocoder Model"]
    B --> C["vocoder.infer_waveform()"]
    C --> D["Audio Waveform"]
    
    subgraph "Vocoder Options"
        B1["HiFi-GAN (default)"]
        B2["WaveRNN"]
        B3["Fre-GAN"]
    end
    
    B1 -.-> B
    B2 -.-> B
    B3 -.-> B
```

**Diagram: Vocoder Component Detail**

Sources: [gen_voice.py:25-35](), [README.md:132-148]()

Key characteristics of the Vocoder:
- Multiple options available: WaveRNN, HiFi-GAN (default), Fre-GAN
- HiFi-GAN provides efficient, high-fidelity speech synthesis
- The vocoder models are typically pretrained and reused
- Converts frequency-domain representations (mel-spectrograms) to time-domain audio signals

## Components Interaction During Voice Generation

The following sequence diagram illustrates how the three components interact during the voice generation process:

```mermaid
sequenceDiagram
    participant User
    participant GenVoice as "gen_voice.py"
    participant Encoder as "models.encoder"
    participant Synthesizer as "models.synthesizer.Synthesizer"
    participant Vocoder as "models.vocoder"
    
    User->>GenVoice: Input text and reference audio
    GenVoice->>Encoder: Load model
    GenVoice->>Synthesizer: Load model
    GenVoice->>Vocoder: Load model
    
    GenVoice->>Encoder: Process reference audio
    Encoder->>GenVoice: Return speaker embedding
    
    GenVoice->>GenVoice: Split text into segments
    
    loop For each text segment
        GenVoice->>Synthesizer: Generate spectrograms (with embedding)
        Synthesizer->>GenVoice: Return mel-spectrograms
        GenVoice->>Vocoder: Convert to waveform
        Vocoder->>GenVoice: Return audio waveform
    end
    
    GenVoice->>GenVoice: Post-process audio
    GenVoice->>User: Save generated speech file
```

**Diagram: Voice Generation Sequence**

Sources: [gen_voice.py:15-49](), [gen_voice.py:52-97]()

The voice generation process follows these steps:
1. Loading models: The encoder, synthesizer, and vocoder models are loaded from saved files
2. Audio processing: The reference audio is processed to extract speaker embeddings
3. Text processing: The input text is split into manageable segments
4. Spectrogram generation: For each text segment, the synthesizer generates mel-spectrograms
5. Waveform generation: The vocoder converts the spectrograms to audio waveforms
6. Post-processing: The generated audio is normalized and saved

## Resource Management

The system implements a validation mechanism to ensure the required model resources are available before execution:

```mermaid
flowchart TD
    A["Application Start"] --> B{"Check Encoder Path"}
    B -->|"Valid"| E["Continue Execution"]
    B -->|"Invalid"| C{"Check Synthesizer Path"}
    C -->|"Valid"| E
    C -->|"Invalid"| D{"Check Vocoder Path"}
    D -->|"Valid"| E
    D -->|"All Invalid"| F["Print Error & Exit"]
```

**Diagram: Model Resource Validation**

Sources: [utils/modelutils.py:3-16]()

The system checks for the presence of model files at the specified paths and provides appropriate error messages if necessary. This helps prevent runtime errors due to missing resources.

## Technical Implementation

The core components are implemented as separate modules in the codebase:

| Component | Main Implementation Files | Primary Classes/Functions |
|-----------|--------------------------|--------------------------|
| Encoder | models/encoder/ | `embed_utterance()`, `load_model()` |
| Synthesizer | models/synthesizer/ | `Synthesizer`, `synthesize_spectrograms()` |
| Vocoder | models/vocoder/ | `infer_waveform()`, `load_model()` |

Sources: [gen_voice.py:1-4](), [gen_voice.py:68-71]()

Each component can be trained separately or used with pretrained models. The modular design allows for:
- Independent development and improvement of components
- Reuse of pretrained components (e.g., using a pretrained encoder and vocoder with a custom synthesizer)
- Swapping in different implementations (e.g., using different vocoder types)

## Model Loading and Inference Example

The following code snippet illustrates how the three components are loaded and used for voice generation:

```python
# Load models
encoder.load_model(enc_model_fpath)
synthesizer = Synthesizer(syn_model_fpath)
vocoder.load_model(voc_model_fpath)

# Process reference audio to get speaker embedding
encoder_wav = synthesizer.load_preprocess_wav(in_fpath)
embed, partial_embeds, _ = encoder.embed_utterance(encoder_wav, return_partials=True)

# Generate spectrograms using synthesizer
specs = synthesizer.synthesize_spectrograms(texts, embeds, style_idx=-1)

# Generate waveform using vocoder
generated_wav, output_sample_rate = vocoder.infer_waveform(spec)
```

Sources: [gen_voice.py:68-74](), [gen_voice.py:15-27]()

This example shows the sequential nature of the inference pipeline and highlights the key functions of each component.

---

# Page: Encoder

# Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/cli/vocoder_train.py
- env.yml
- gen_voice.py
- models/encoder/audio.py
- models/encoder/visualizations.py
- models/ppg_extractor/log_mel.py
- models/synthesizer/audio.py

</details>



The Encoder is a core component of the MockingBird voice cloning system responsible for extracting speaker-specific embeddings from audio samples. These embeddings capture the unique voice characteristics of a speaker, enabling voice cloning by transferring these characteristics to synthesized speech. This document covers the architecture, implementation, training, and usage of the Encoder component within the MockingBird system.

For information on the Synthesizer, which generates mel spectrograms from text and speaker embeddings, see [Synthesizer](#2.2). For information on the Vocoder, which converts mel spectrograms to waveforms, see [Vocoder](#2.3).

## Architecture and Workflow

The Encoder is based on the Generalized End-to-End (GE2E) loss model for speaker verification, as described in the paper "Generalized End-To-End Loss for Speaker Verification" (1710.10467). It transforms raw audio waveforms into fixed-dimensional speaker embeddings that capture the unique vocal characteristics of speakers.

### Encoder Pipeline

```mermaid
flowchart LR
    subgraph "Encoder Pipeline"
        A["Reference Audio"] --> B["Audio Preprocessing"]
        B --> C["Mel Spectrogram Conversion"]
        C --> D["Neural Network"]
        D --> E["Speaker Embedding (256-dim vector)"]
    end

    subgraph "Audio Preprocessing Details"
        B1["Resampling (16kHz)"]
        B2["Volume Normalization"]
        B3["Silence Removal (WebRTC VAD)"]
    end

    B -.-> B1
    B1 -.-> B2
    B2 -.-> B3
```

Sources: [models/encoder/audio.py](), [gen_voice.py:73-74]()

### Encoder Internal Architecture

```mermaid
flowchart TD
    subgraph "preprocess_wav Function"
        A1["Input: Audio file/waveform"] --> A2["Load WAV if needed"]
        A2 --> A3["Resample to sampling_rate"]
        A3 --> A4["Normalize volume"]
        A4 --> A5["Trim silences (WebRTC VAD)"]
        A5 --> A6["Processed waveform"]
    end

    subgraph "wav_to_mel_spectrogram Function"
        B1["Input: Processed waveform"] --> B2["librosa.feature.melspectrogram"]
        B2 --> B3["Mel spectrogram (n_mels x frames)"]
    end

    subgraph "GE2E Network"
        C1["Input: Mel spectrogram"] --> C2["LSTM layers"]
        C2 --> C3["Linear projection"]
        C3 --> C4["L2 normalization"]
        C4 --> C5["Speaker embedding (256-dim)"]
    end

    A6 --> B1
    B3 --> C1
```

Sources: [models/encoder/audio.py:19-65]()

## Audio Preprocessing

Before being processed by the neural network, the input audio undergoes several preprocessing steps to ensure consistent quality and format.

### Audio Preprocessing Functions

| Function | Purpose | Implementation Details |
|----------|---------|------------------------|
| `preprocess_wav` | Prepares audio for the encoder | Resamples to correct rate, normalizes volume, and removes silences |
| `normalize_volume` | Adjusts audio volume | Normalizes to target dBFS level (can be configured to only increase or decrease) |
| `trim_long_silences` | Removes silent segments | Uses WebRTC VAD for voice activity detection and removes silent parts |
| `wav_to_mel_spectrogram` | Converts to mel spectrogram | Uses librosa to generate mel spectrogram with configurable parameters |

Sources: [models/encoder/audio.py:19-65]()

### Silence Removal Process

```mermaid
flowchart TD
    A["Input: Preprocessed waveform"] --> B["Compute window size"]
    B --> C["Trim to multiple of window size"]
    C --> D["Convert to 16-bit PCM"]
    D --> E["WebRTC VAD detection"]
    E --> F["Moving average smoothing"]
    F --> G["Binary dilation of voiced regions"]
    G --> H["Return wav with silences removed"]
```

Sources: [models/encoder/audio.py:68-108]()

## Training the Encoder

The encoder is trained using a speaker verification task with the Generalized End-to-End loss function. This approach allows the model to learn discriminative speaker embeddings without requiring explicit speaker labels.

### Encoder Training Pipeline

```mermaid
flowchart TD
    A["Dataset Acquisition"] --> B["encoder_preprocess.py"]
    B --> C["Preprocessed Dataset"]
    C --> D["encoder_train.py"]
    D --> E["Train with GE2E Loss"]
    E --> F["Evaluate (EER metric)"]
    F --> G["UMAP Visualization"]
    F --> H["Save model"]
```

Sources: [README.md:107-112](), [models/encoder/visualizations.py:102-153]()

### Training Visualization

During training, the encoder uses Visdom for visualization of training metrics and embedding projections. This helps monitor the quality of the embeddings and the progress of training.

```mermaid
flowchart LR
    subgraph "Visualization Components"
        A["Loss Tracking"] --> D["Visdom Server"]
        B["EER Tracking"] --> D
        C["UMAP Projections"] --> D
    end

    subgraph "UMAP Projection Process"
        E["Speaker Embeddings"] --> F["UMAP Dimensionality Reduction"]
        F --> G["2D Projection"]
        G --> H["Colorized by Speaker"]
    end
```

Sources: [models/encoder/visualizations.py:27-178]()

## Using the Encoder for Inference

During inference, the encoder takes reference audio samples and generates speaker embeddings that are used by the synthesizer to clone the voice.

### Inference Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Encoder as "Encoder Module"
    participant Synthesizer as "Synthesizer Module"
    participant Vocoder as "Vocoder Module"
    
    User->>Encoder: Provide reference audio
    Encoder->>Encoder: Load pretrained model
    Encoder->>Encoder: Preprocess audio
    Encoder->>Encoder: Generate speaker embedding
    Encoder->>Synthesizer: Pass embedding and text
    Synthesizer->>Synthesizer: Generate mel spectrogram
    Synthesizer->>Vocoder: Pass mel spectrogram
    Vocoder->>User: Return synthesized waveform
```

Sources: [gen_voice.py:68-74]()

### Embedding Extraction Function Call

```mermaid
flowchart LR
    A["load_model(enc_model_fpath)"] --> B["load_preprocess_wav(in_fpath)"]
    B --> C["embed_utterance(encoder_wav, return_partials=True)"]
    C --> D["embed, partial_embeds, _"]
```

Sources: [gen_voice.py:69-74]()

## Technical Specifications

The encoder is designed to create consistent and discriminative speaker embeddings that can be used for voice cloning.

### Key Parameters and Settings

| Parameter | Value | Description |
|-----------|-------|-------------|
| Sampling Rate | 16 kHz | Target sampling rate for all audio processing |
| Mel Channels | 40 | Number of mel frequency bands |
| Window Length | 25 ms | Length of the window for STFT |
| Window Step | 10 ms | Step size between windows |
| Embedding Dimension | 256 | Size of the output speaker embedding vector |
| VAD Window Length | 30 ms | Window size for voice activity detection |
| Audio Norm Target | -30 dBFS | Target level for audio normalization |

### Model Implementation Details

- The encoder is based on the GE2E (Generalized End-to-End) loss architecture
- It uses a recurrent neural network (LSTM) to process the mel spectrogram frames
- The output embedding is L2-normalized to constrain it to the unit hypersphere
- During training, it uses the GE2E loss which optimizes both similarity and dissimilarity between embeddings

## Conclusion

The Encoder is a critical component in the MockingBird voice cloning system. It extracts speaker-specific embeddings that capture the unique vocal characteristics of a speaker, enabling voice cloning by transferring these characteristics to synthesized speech. The encoder's quality directly impacts the system's ability to accurately mimic a target voice.

For information on how to train your own encoder model, refer to the README documentation and the `encoder_train.py` script. Pre-trained encoder models are also available for direct use in inference without requiring additional training.

---

# Page: Synthesizer

# Synthesizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/cli/__init__.py
- control/cli/synthesizer_train.py
- control/mkgui/app.py
- control/mkgui/base/ui/schema_utils.py
- control/mkgui/base/ui/streamlit_ui.py
- control/toolbox/__init__.py
- gen_voice.py

</details>



The Synthesizer is a critical component in the MockingBird voice cloning system that transforms text input and speaker embeddings into mel spectrograms, which are then converted to audio by the vocoder. It effectively acts as the bridge between linguistic content (text) and speaker characteristics (embeddings) to generate speech with the target voice's style and identity.

For information about the overall system architecture, see [System Architecture](#1.1). For details on the Encoder that generates speaker embeddings, see [Encoder](#2.1), and for information about the Vocoder that converts spectrograms to audio waveforms, see [Vocoder](#2.3).

## Architecture and Position in the System

The Synthesizer occupies the middle position in the three-part architecture of the MockingBird voice cloning system:

```mermaid
flowchart LR
    subgraph "Voice Cloning Pipeline"
        A["Text Input"] --> B["Synthesizer"]
        C["Reference Audio"] --> D["Encoder"]
        D --> E["Speaker Embedding"]
        E --> B
        B --> F["Mel Spectrogram"]
        F --> G["Vocoder"]
        G --> H["Generated Speech"]
    end
    
    style B stroke-width:3px
```

Sources: [README.md:14-21](), [README-CN.md:17-17]()

## Data Flow and Processing

The Synthesizer processes data through the following stages:

```mermaid
flowchart TD
    A["Text Input"] --> B["Text Processing"]
    C["Speaker Embedding"] --> D["Tacotron Model"]
    B --> D
    D --> E["Attention Mechanism"]
    E --> F["Decoder"]
    F --> G["Mel Spectrogram Generation"]
    
    subgraph "Synthesizer Internal Process"
        B
        D
        E
        F
        G
    end
    
    H["Style Tokens"] -.-> D
    I["Stop Token Prediction"] -.-> F
```

Sources: [README.md:165-165](), [README-CN.md:198-198]()

The Synthesizer uses a Tacotron-based architecture with Global Style Tokens for style modeling and control. It includes an attention mechanism that aligns text with audio features during generation.

## Core Functionality

The Synthesizer module implements two primary functions:

1. **Mel Spectrogram Generation from Text**: Converting input text to mel spectrograms using the speaker's voice characteristics
2. **Audio Preprocessing**: Preparing and processing audio data for training and inference

```mermaid
flowchart LR
    subgraph "Synthesizer API"
        A["synthesize_spectrograms()"] --> B["Generate mel spectrograms\nfrom text and embeddings"]
        C["make_spectrogram()"] --> D["Convert audio to\nmel spectrogram"]
        E["load_preprocess_wav()"] --> F["Load and preprocess\naudio files"]
    end
```

Sources: [gen_voice.py:19-22](), [control/toolbox/__init__.py:260-262](), [control/mkgui/app.py:122-122]()

### Key Parameters for Synthesis

The synthesizer's behavior can be controlled through several parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `texts` | List of text strings to synthesize | Required |
| `embeds` | List of speaker embeddings | Required |
| `style_idx` | Style token index to use | -1 (default style) |
| `min_stop_token` | Minimum value for stop token to end generation | 4 |
| `steps` | Maximum number of decoder steps | 400 |

Sources: [gen_voice.py:19](), [control/toolbox/__init__.py:260]()

## Implementation Details

The Synthesizer is instantiated with a model path and provides several methods for inference:

```mermaid
classDiagram
    class Synthesizer {
        +hparams
        +sample_rate
        +load_model(model_path)
        +synthesize_spectrograms(texts, embeds, style_idx, min_stop_token, steps)
        +load_preprocess_wav(fpath)
        +make_spectrogram(wav)
        +griffin_lim(spectrogram)
    }
```

Sources: [control/toolbox/__init__.py:247-247](), [control/mkgui/app.py:104-104](), [gen_voice.py:70-70]()

The synthesizer model has specific hyperparameters that control its behavior, defined in `models/synthesizer/hparams.py`. These include parameters for the model architecture, training schedule, and audio processing.

## Using the Synthesizer

The synthesizer is typically used in the following sequence:

1. Initialize the synthesizer with a trained model
2. Prepare text input (split into manageable chunks if needed)
3. Obtain speaker embeddings from the encoder
4. Generate mel spectrograms using `synthesize_spectrograms()`
5. Pass the spectrograms to the vocoder for audio generation

```mermaid
sequenceDiagram
    participant App as Application
    participant S as Synthesizer
    participant E as Encoder
    participant V as Vocoder
    
    App->>E: Load reference audio
    E->>App: Return speaker embedding
    App->>App: Process text input
    App->>S: synthesize_spectrograms(texts, embeds)
    S->>App: Return mel spectrograms
    App->>V: infer_waveform(spectrograms)
    V->>App: Return audio waveform
```

Sources: [gen_voice.py:52-72](), [control/toolbox/__init__.py:231-266](), [control/mkgui/app.py:100-146]()

## Synthesizer Training

Training a synthesizer model requires preprocessed data including audio, transcriptions, and speaker embeddings.

```mermaid
flowchart TD
    A["Dataset Collection"] --> B["Audio Preprocessing"]
    B --> C["Mel Spectrogram Extraction"]
    B --> D["Speaker Embedding Generation"]
    C --> E["Synthesizer Training"]
    D --> E
    E --> F["Trained Synthesizer Model"]
    
    subgraph "Training Process"
        B
        C
        D
        E
    end
```

Sources: [README.md:115-123](), [README-CN.md:108-123](), [control/cli/synthesizer_train.py:6-36]()

### Training Command

To train a synthesizer model:

```
python train.py --type=synth mandarin <datasets_root>/SV2TTS/synthesizer
```

The training progression can be monitored by observing:
1. The appearance of attention alignment (usually after ~18k steps)
2. The reduction of loss values (ideally below 0.4)

Sources: [README.md:120-123](), [README-CN.md:281-283]()

### Training Parameters

The training process can be customized with several parameters:

| Parameter | Description |
|-----------|-------------|
| `run_id` | Name for the model instance |
| `syn_dir` | Path to preprocessed synthesizer data |
| `--models_dir` | Output directory for model weights and logs |
| `--save_every` | Steps between model saves |
| `--backup_every` | Steps between model backups |
| `--log_every` | Steps between logging training info |
| `--force_restart` | Force restart training from scratch |
| `--hparams` | Hyperparameter overrides |

Sources: [control/cli/synthesizer_train.py:7-29]()

## Memory Optimization

For systems with limited VRAM, the synthesizer's batch size can be adjusted:

```
# Training batch size adjustment
tts_schedule = [(2, 1e-3, 20_000, 8),   # Reduced from 12 to 8
                (2, 5e-4, 40_000, 8),   
                (2, 2e-4, 80_000, 8),   
                (2, 1e-4, 160_000, 8),  
                (2, 3e-5, 320_000, 8),  
                (2, 1e-5, 640_000, 8)]

# Preprocessing batch size adjustment
synthesis_batch_size = 8    # Reduced from 16
```

Sources: [README.md:196-218](), [README-CN.md:229-251]()

## Common Issues and Solutions

### Model Compatibility

If you encounter a size mismatch error like:

```
RuntimeError: Error(s) in loading state_dict for Tacotron: size mismatch for encoder.embedding.weight: copying a param with shape torch.Size([70, 512]) from checkpoint, the shape in current model is torch.Size([75, 512]).
```

This is typically due to different symbol sets between the trained model and your current configuration. See issue [#37](https://github.com/babysor/MockingBird/issues/37) for solutions.

Sources: [README.md:238-239](), [README-CN.md:271-272]()

## Integration with UI

The synthesizer integrates with various user interfaces in the MockingBird system:

```mermaid
flowchart LR
    subgraph "User Interfaces"
        A["Web Interface\nweb.py"] --> D
        B["Command Line\ngen_voice.py"] --> D
        C["Toolbox\ndemo_toolbox.py"] --> D
        
        subgraph "Core Components" 
            D["Synthesizer Module"]
            E["Encoder Module"]
            F["Vocoder Module"]
        end
        
        D --- E
        D --- F
    end
```

Sources: [README.md:147-153](), [README-CN.md:149-159]()

## Conclusion

The Synthesizer is the central component of the MockingBird voice cloning system, responsible for generating mel spectrograms from text using speaker voice characteristics. It implements a Tacotron-based architecture with Global Style Tokens for controllable speech synthesis. The component can be trained on various datasets and works in conjunction with the encoder and vocoder to produce complete voice cloning functionality.

---

# Page: Vocoder

# Vocoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README-CN.md
- README.md
- control/cli/vocoder_train.py
- data/ckpt/encoder/pretrained.pt
- data/ckpt/vocoder/pretrained/config_16k.json
- data/ckpt/vocoder/pretrained/g_hifigan.pt
- data/ckpt/vocoder/pretrained/pretrained.pt
- env.yml
- gen_voice.py
- models/encoder/audio.py
- models/encoder/visualizations.py
- models/ppg_extractor/log_mel.py
- models/synthesizer/audio.py
- monotonic_align/__init__.py
- monotonic_align/core.c

</details>



The vocoder is the final component in the MockingBird voice cloning pipeline, responsible for converting mel spectrograms generated by the synthesizer into audible waveforms. It takes frequency-domain representations and transforms them into time-domain audio signals that can be played back to users.

For information about the preceding components in the pipeline, see [Encoder](#2.1) and [Synthesizer](#2.2).

## Role in the Voice Cloning System

```mermaid
graph LR
    subgraph "Voice Cloning Pipeline"
        A["Text Input"] --> B["Synthesizer"]
        C["Speaker Embedding"] --> B
        B --> D["Mel Spectrogram"]
        D --> E["Vocoder"]
        E --> F["Audio Waveform"]
    end
    
    C -.-> G["Encoder"]
    G -.-> C
    
    style E stroke-width:2px
```

The vocoder plays a critical role in the text-to-speech process:
1. The encoder extracts speaker characteristics from reference audio
2. The synthesizer generates mel spectrograms from text and speaker embeddings
3. The vocoder transforms these spectrograms into natural-sounding audio

Mel spectrograms represent audio in the frequency domain using the mel scale, which approximates human auditory perception. The vocoder's job is to convert this compact representation back into a continuous audio waveform.

Sources: [gen_voice.py:1-13](), [README.md:164-171]()

## Supported Vocoder Types

MockingBird implements three vocoder architectures:

```mermaid
graph TD
    A["Mel Spectrogram"] --> B["Vocoder Types"]
    B --> C["WaveRNN"]
    B --> D["HiFi-GAN"]
    B --> E["Fre-GAN"]
    
    C --> F["Audio Output"]
    D --> F
    E --> F
    
    style D stroke-width:2px
```

1. **WaveRNN**: A recurrent neural network-based vocoder that generates audio samples sequentially. It provides high quality but can be computationally intensive.

2. **HiFi-GAN**: A generative adversarial network-based vocoder that efficiently produces high-fidelity audio. This is the default vocoder used in MockingBird due to its good balance of quality and speed.

3. **Fre-GAN**: A frequency-consistent GAN vocoder that improves audio quality by enforcing consistency in the frequency domain.

The default vocoder is HiFi-GAN, as seen in `gen_voice.py`:

```python
from models.vocoder.hifigan import inference as gan_vocoder
vocoder = gan_vocoder
```

Sources: [gen_voice.py:1-13](), [control/cli/vocoder_train.py:1-5](), [README.md:165-167]()

## HiFi-GAN Architecture

As the default vocoder, the HiFi-GAN architecture consists of:

```mermaid
graph TD
    subgraph "HiFi-GAN Components"
        A["Mel Spectrogram Input"] --> C["Generator"]
        
        C --> D["Upsampling Layers"]
        D --> E["Multi-Receptive Field Blocks"]
        E --> F["Generated Waveform"]
        
        F --> B["Discriminators"]
        B --> G["Training Loss"]
    end
```

Configuration for HiFi-GAN is defined in `data/ckpt/vocoder/pretrained/config_16k.json`:

```json
{
    "resblock": "1",
    "upsample_rates": [5,5,4,2],
    "upsample_kernel_sizes": [10,10,8,4],
    "upsample_initial_channel": 512,
    "resblock_kernel_sizes": [3,7,11],
    "resblock_dilation_sizes": [[1,3,5], [1,3,5], [1,3,5]],
    "sampling_rate": 16000
}
```

Key architectural elements include:
- **Generator**: Transforms mel spectrograms into waveforms using upsampling layers and multi-receptive field fusion
- **Upsampling layers**: Convert low-resolution spectrograms to high-resolution audio with different rates and kernel sizes
- **Multi-receptive field blocks**: Capture patterns at different time scales
- **Discriminators**: Evaluate generated audio quality during training

Sources: [data/ckpt/vocoder/pretrained/config_16k.json:1-31]()

## Using the Vocoder for Inference

The vocoder is used during inference to generate audio from mel spectrograms:

```mermaid
sequenceDiagram
    participant App
    participant Vocoder
    
    App->>Vocoder: load_model(voc_model_fpath)
    App->>Vocoder: infer_waveform(mel_spectrogram)
    Vocoder->>App: Return audio waveform
```

Sample code from `gen_voice.py`:

```python
# Load the vocoder
vocoder.load_model(voc_model_fpath)

# Generate audio from mel spectrogram
generated_wav, output_sample_rate = vocoder.infer_waveform(spec)
```

The `infer_waveform()` function takes a mel spectrogram and returns an audio waveform along with its sample rate. The resulting audio can then be post-processed and saved as a WAV file.

Sources: [gen_voice.py:15-47](), [gen_voice.py:52-71]()

## Training Custom Vocoders

MockingBird provides a command-line interface through `vocoder_train.py` for training custom vocoders:

```mermaid
graph TD
    A["Preprocessed Data"] --> B["vocoder_train.py"]
    B --> C{"Vocoder Type Selection"}
    
    C -->|"Default"| D["WaveRNN Training"]
    C -->|"hifigan"| E["HiFi-GAN Training"]
    C -->|"fregan"| F["Fre-GAN Training"]
    
    D --> G["Trained Vocoder Model"]
    E --> G
    F --> G
```

Training commands for each vocoder type:

1. **WaveRNN**:
```
python vocoder_train.py <trainid> <datasets_root>
```

2. **HiFi-GAN**:
```
python vocoder_train.py <trainid> <datasets_root> hifigan
```

3. **Fre-GAN**:
```
python vocoder_train.py <trainid> <datasets_root> --config config.json fregan
```

Before training, data preprocessing is required:
```
python vocoder_preprocess.py <datasets_root> -m <synthesizer_model_path>
```

This prepares the mel spectrogram and audio pairs needed for training the vocoder models.

Sources: [control/cli/vocoder_train.py:1-91](), [README.md:134-146](), [README-CN.md:131-148]()

## Multi-GPU Training

For faster training, HiFi-GAN and Fre-GAN support multi-GPU training:

```mermaid
graph TD
    A["Training Command"] --> B{"Num GPUs > 1?"}
    
    B -->|"Yes"| C["Configure Multi-GPU"]
    B -->|"No"| D["Single GPU Training"]
    
    C --> E["Adjust Batch Size per GPU"]
    E --> F["Launch Distributed Training"]
    
    D --> G["Standard Training"]
    
    F --> H["Trained Model"]
    G --> H
```

The code in `vocoder_train.py` handles multi-GPU training automatically:

```python
if h.num_gpus > 1:
    h.num_gpus = torch.cuda.device_count()
    h.batch_size = int(h.batch_size / h.num_gpus)
    print('Batch size per GPU :', h.batch_size)
    mp.spawn(train_hifigan, nprocs=h.num_gpus, args=(args, h,))
else:
    train_hifigan(0, args, h)
```

The number of GPUs is specified in the configuration file and automatically detected during training.

Sources: [control/cli/vocoder_train.py:73-90]()

## Performance Considerations

When selecting or training a vocoder, consider these performance aspects:

| Vocoder Type | Inference Speed | Quality | Memory Usage |
|--------------|----------------|---------|--------------|
| WaveRNN      | Slow           | High    | Moderate     |
| HiFi-GAN     | Fast           | High    | Moderate     |
| Fre-GAN      | Fast           | High    | High         |

If you encounter memory issues during training, you can adjust the batch size in relevant configuration files. For example, in WaveRNN training, you can modify `vocoder/wavernn/hparams.py`:

```python
# Original
voc_batch_size = 100

# Reduced for lower memory usage
voc_batch_size = 6
```

As noted in the documentation: "vocoder has little difference in effect, so you may not need to train a new one." The pre-trained models provided with MockingBird are often sufficient for most use cases.

Sources: [README.md:136-137](), [README-CN.md:254-269]()

## File Structure

The vocoder implementation is organized as follows:

- `models/vocoder/`: Root directory for vocoder implementations
  - `models/vocoder/wavernn/`: WaveRNN implementation
  - `models/vocoder/hifigan/`: HiFi-GAN implementation (default)
  - `models/vocoder/fregan/`: Fre-GAN implementation
- `control/cli/vocoder_train.py`: Command-line interface for training vocoders
- `vocoder_preprocess.py`: Preprocessing script for vocoder training data
- `data/ckpt/vocoder/pretrained/`: Directory for pre-trained vocoder models

Pre-trained models are stored in `data/ckpt/vocoder/pretrained/` and loaded during inference:

```python
vocoder.load_model(Path("vocoder/saved_models/pretrained/g_hifigan.pt"))
```

Sources: [gen_voice.py:110-114](), [.gitignore:16-20]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- Dockerfile
- datasets_download/CN.txt
- datasets_download/EU.txt
- datasets_download/US.txt
- datasets_download/datasets.sha256sum
- datasets_download/default.txt
- datasets_download/download.sh
- datasets_download/extract.sh
- docker-compose.yml
- models/synthesizer/preprocess.py
- models/synthesizer/preprocess_audio.py
- pre.py

</details>



This document explains how MockingBird acquires, processes, and transforms raw audio datasets into the structured data needed for training and inference. The data processing pipeline is a crucial first step that prepares audio data for use in the encoder, synthesizer, and vocoder components. For information about training models with the processed data, see [Model Training](#4).

## Supported Datasets

MockingBird primarily supports Mandarin Chinese speech datasets. The system is designed to work with the following datasets from OpenSLR:

| Dataset Name | Description | Source |
|-------------|------------|--------|
| aidatatang_200zh | 200-hour Mandarin speech corpus | OpenSLR Resource 62 |
| aidatatang_200zh_s | Simplified version of aidatatang_200zh | OpenSLR Resource 62 |
| magicdata | Mandarin speech corpus | OpenSLR Resource 68 |
| aishell3 | Multi-speaker Mandarin speech corpus | OpenSLR Resource 93 |
| data_aishell | Mandarin speech corpus | OpenSLR Resource 33 |

Sources: [pre.py:6-12](), [models/synthesizer/preprocess.py:12-40]()

## Data Processing Pipeline Overview

The overall data processing flow in MockingBird transforms raw audio files into a structured format suitable for training the three core models.

### Data Processing Flow

```mermaid
flowchart TD
    A["Raw Audio Datasets"] --> B["Dataset Download & Extraction"]
    B --> C["Audio Preprocessing"]
    C --> D["Feature Extraction"]
    
    D --> E["Mel Spectrograms"]
    D --> F["Speaker Embeddings"]
    D --> G["Emotion Embeddings (Optional)"]
    
    E --> H["Processed Data Directory Structure"]
    F --> H
    G --> H
    
    H --> I["Model Training"]
```

This pipeline is orchestrated primarily by the `pre.py` script, which serves as the entry point for the entire preprocessing workflow.

Sources: [pre.py:1-77](), [models/synthesizer/preprocess.py:45-104]()

## Dataset Acquisition

Datasets are downloaded from OpenSLR using one of several mirror URLs specified in the dataset download files:

```mermaid
flowchart TD
    A["aria2c Download Tool"] --> B["download.sh Script"]
    C["Mirror URL Files"] --> B
    
    B --> D["Downloaded Archives"]
    D --> E["extract.sh Script"]
    
    E --> F["Extracted Datasets"]
    F --> G["Dataset Directory Structure"]
    
    C --> H{{"Mirror Selection"}}
    H --> I["default.txt"]
    H --> J["US.txt"]
    H --> K["EU.txt"]
    H --> L["CN.txt"]
```

The process involves:
1. Selecting a mirror (controlled by `DATASET_MIRROR` environment variable)
2. Downloading dataset archives using `aria2c`
3. Verifying downloads with SHA256 checksums
4. Extracting archives to the appropriate directory structure

Sources: [datasets_download/download.sh](), [datasets_download/extract.sh](), [datasets_download/default.txt](), [datasets_download/US.txt](), [datasets_download/EU.txt](), [datasets_download/CN.txt]()

## Audio Preprocessing

The audio preprocessing pipeline transforms raw audio files into a format suitable for feature extraction:

```mermaid
flowchart TD
    A["Raw Audio File"] --> B["Load Audio (librosa)"]
    B --> C["Volume Normalization"]
    C --> D["Trim Silence (webrtcvad)"]
    D --> E["Denoise (logmmse)"]
    
    E --> F["Process Utterance"]
    F --> G["Skip If Too Short/Long"]
    F --> H["Compute Mel Spectrogram"]
    
    H --> I["Save as NumPy Arrays"]
    I --> J["audio-*.npy"]
    I --> K["mel-*.npy"]
    
    L["Text Transcript"] --> M["Pinyin Conversion"]
    M --> N["Processed Text"]
    N --> I
```

Key preprocessing steps include:
1. Loading audio with the specified sample rate
2. Normalizing and rescaling audio volume
3. Trimming silence at the beginning and end
4. Applying noise reduction using logmmse
5. Converting text to pinyin format (for Chinese)
6. Computing mel spectrograms
7. Saving processed audio and spectrograms as NumPy arrays

Sources: [models/synthesizer/preprocess_audio.py:47-83](), [models/synthesizer/preprocess_audio.py:86-103]()

## Feature Extraction

After preprocessing, the system extracts three types of features from the audio:

### Feature Extraction Process

```mermaid
flowchart TD
    A["Processed Audio (.npy)"] --> B["create_embeddings()"]
    A --> C["create_emo() (Optional)"]
    
    D["Encoder Model"] --> B
    B --> E["Speaker Embeddings"]
    E --> F["embeds/embed-*.npy"]
    
    G["Wav2Vec2 Model"] --> C
    C --> H["Emotion Embeddings"]
    H --> I["emo/emo-*.npy"]
    
    J["Metadata File (train.txt)"] --> K["Links Files Together"]
    F --> K
    I --> K
```

1. **Mel Spectrograms**: Generated during preprocessing, these represent the audio in a format suitable for the synthesizer.
2. **Speaker Embeddings**: Created by the encoder model, these capture the unique voice characteristics of each speaker.
3. **Emotion Embeddings (Optional)**: Created using a Wav2Vec2 model to capture emotional characteristics of the speech.

Sources: [models/synthesizer/preprocess.py:105-156](), [models/synthesizer/preprocess_audio.py:21-45]()

## Data Organization

The processed data is organized in a specific directory structure to facilitate model training:

```mermaid
flowchart TD
    A["SV2TTS/synthesizer/"] --> B["mels/"]
    A --> C["audio/"]
    A --> D["embeds/"]
    A --> E["emo/ (Optional)"]
    A --> F["train.txt"]
    
    B --> G["mel-*.npy Files"]
    C --> H["audio-*.npy Files"]
    D --> I["embed-*.npy Files"]
    E --> J["emo-*.npy Files"]
    
    F --> K["Metadata Entries:\nWAV_file|MEL_file|EMBED_file|AUDIO_length|MEL_frames|TEXT"]
```

The `train.txt` metadata file contains pipe-separated values for each utterance with:
- Audio filename
- Mel spectrogram filename
- Embedding filename
- Audio length in samples
- Mel frames count
- Text transcript

Sources: [pre.py:51-53](), [models/synthesizer/preprocess.py:55-103]()

## Processing Command Interface

The `pre.py` script serves as the main interface for data preprocessing:

```mermaid
sequenceDiagram
    participant User
    participant pre.py
    participant preprocess.py
    participant preprocess_audio.py
    
    User->>pre.py: python pre.py datasets_root [options]
    pre.py->>pre.py: Parse arguments
    pre.py->>preprocess.py: preprocess_dataset()
    
    preprocess.py->>preprocess.py: Read transcript data
    preprocess.py->>preprocess_audio.py: Process each speaker dir
    preprocess_audio.py->>preprocess_audio.py: _split_on_silences()
    preprocess_audio.py->>preprocess_audio.py: _process_utterance()
    
    preprocess_audio.py-->>preprocess.py: Return metadata
    preprocess.py-->>pre.py: Complete preprocessing
    
    pre.py->>preprocess.py: create_embeddings()
    preprocess.py->>preprocess.py: Generate speaker embeddings
    
    alt Emotion Extraction Enabled
        pre.py->>preprocess.py: create_emo()
        preprocess.py->>preprocess.py: Generate emotion embeddings
    end
    
    pre.py-->>User: Preprocessing complete
```

Key command-line options include:
- `--out_dir`: Output directory for processed files
- `--n_processes`: Number of parallel processing workers
- `--skip_existing`: Skip already processed files
- `--no_trim`: Disable silence trimming
- `--dataset`: Dataset to process (e.g., "aidatatang_200zh")
- `--emotion_extract`: Enable emotion embedding extraction

Sources: [pre.py:15-48](), [pre.py:72-77]()

## Multiprocessing Support

The system employs multiprocessing to speed up computationally intensive tasks:

```mermaid
flowchart LR
    A["Main Process"] --> B["Pool(n_processes)"]
    
    B --> C["Worker 1: Process Speaker"]
    B --> D["Worker 2: Process Speaker"]
    B --> E["Worker 3: Process Speaker"]
    B --> F["..."]
    
    G["Main Process"] --> H["Pool(n_processes_embed)"]
    
    H --> I["Worker 1: Create Embedding"]
    H --> J["Worker 2: Create Embedding"]
    H --> K["Worker 3: Create Embedding"]
    H --> L["..."]
```

Multiprocessing is implemented for:
1. Processing audio data from different speakers in parallel
2. Creating speaker embeddings in parallel
3. Creating emotion embeddings in parallel (if enabled)

The number of parallel processes can be controlled using the `--n_processes` and `--n_processes_embed` command-line options.

Sources: [models/synthesizer/preprocess.py:84-89](), [models/synthesizer/preprocess.py:137-138](), [models/synthesizer/preprocess.py:155-156]()

## Docker Integration

The data processing pipeline is integrated with Docker for simplified setup and execution:

```mermaid
flowchart TD
    A["docker-compose.yml"] --> B["Docker Container"]
    
    B --> C["docker-entrypoint.sh"]
    C --> D["Download Datasets"]
    D --> E["Extract Datasets"]
    E --> F["Preprocess Datasets"]
    F --> G["Train Models"]
    
    H["Environment Variables"] --> B
    H --> I["DATASET_MIRROR"]
    H --> J["TRAIN_DATASETS"]
    H --> K["TRAIN_SKIP_EXISTING"]
    
    L["Mounted Volumes"] --> M["datasets/"]
    L --> N["synthesizer/saved_models/"]
```

Docker environment variables control aspects of preprocessing:
- `DATASET_MIRROR`: Which mirror to use for downloads (default, US, EU, CN)
- `TRAIN_DATASETS`: Space-separated list of datasets to process
- `TRAIN_SKIP_EXISTING`: Whether to skip already processed files

Sources: [Dockerfile](), [docker-compose.yml]()

## Relationship to System Components

The processed data serves specific roles in each of MockingBird's core components:

```mermaid
flowchart TD
    subgraph "Data Processing"
        A["Raw Audio"] --> B["Processed Audio"]
        B --> C["Mel Spectrograms"]
        B --> D["Speaker Embeddings"]
        B --> E["Emotion Embeddings"]
    end
    
    subgraph "Core Components"
        F["Encoder"] 
        G["Synthesizer"]
        H["Vocoder"]
    end
    
    D --> F
    C --> G
    D --> G
    E --> G
    C --> H
    
    F --> I["Training: Speaker Recognition"]
    G --> J["Training: Text-to-Mel Generation"]
    H --> K["Training: Mel-to-Waveform Generation"]
```

- **Encoder**: Trained to convert audio into speaker embeddings that capture voice identity
- **Synthesizer**: Trained to generate mel spectrograms from text and speaker embeddings
- **Vocoder**: Trained to convert mel spectrograms back into audio waveforms

Sources: [pre.py:1-3](), [models/synthesizer/preprocess_audio.py:4-5]()

---

# Page: Dataset Acquisition

# Dataset Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- Dockerfile
- README-CN.md
- README.md
- datasets_download/CN.txt
- datasets_download/EU.txt
- datasets_download/US.txt
- datasets_download/datasets.sha256sum
- datasets_download/default.txt
- datasets_download/download.sh
- datasets_download/extract.sh
- docker-compose.yml
- gen_voice.py

</details>



This page explains how to acquire and prepare the speech datasets needed for training the MockingBird voice cloning system. For information about preprocessing these datasets after acquisition, see [Audio Preprocessing](#3.2).

## 1. Supported Datasets

MockingBird primarily supports Mandarin Chinese datasets, which are used to train the three main components of the system: encoder, synthesizer, and vocoder. The following datasets are officially supported:

| Dataset | Language | Size | Description | Use Case |
|---------|----------|------|-------------|----------|
| aidatatang_200zh | Mandarin | ~200 hours | 600 speakers, high quality | General synthesizer training |
| magicdata | Mandarin | ~750 hours | 1,080 speakers | Large-scale synthesizer training |
| aishell3 | Mandarin | ~85 hours | 218 speakers, high quality | Fine-tuning synthesizer |
| data_aishell | Mandarin | ~170 hours | 400 speakers | General synthesizer training |

These datasets form the foundation for training the different components of the voice cloning system, particularly the synthesizer which is language-dependent.

Sources: [README.md:10-11](), [README-CN.md:10-11]()

## 2. Dataset Download Workflow

```mermaid
flowchart TD
    subgraph "Dataset Acquisition Process"
        A["Select Download Mirror"] --> B{"Choose Download Method"}
        B -->|"Manual"| C["Download from OpenSLR"]
        B -->|"Script"| D["Use download.sh script"]
        B -->|"Docker"| E["Use docker-compose"]
        
        C --> F["Extract Archives"]
        D --> F
        E --> F
        
        F --> G["Verify Dataset Integrity"]
        G --> H["Dataset Ready for Preprocessing"]
    end
```

Sources: [datasets_download/download.sh](), [datasets_download/extract.sh]()

## 3. Download Methods

### 3.1 Manual Download

You can manually download the datasets from OpenSLR or alternative sources:

| Dataset | OpenSLR Source | Alternative Sources |
|---------|---------------|---------------------|
| aidatatang_200zh | [OpenSLR #62](http://www.openslr.org/62/) | [Google Drive](https://drive.google.com/file/d/110A11KZoVe7vy6kXlLb6zVPLb_J91I_t/view?usp=sharing) |
| magicdata | [OpenSLR #68](http://www.openslr.org/68/) | [Google Drive (Dev set)](https://drive.google.com/file/d/1g5bWRUSNH68ycC6eNvtwh07nX3QhOOlo/view?usp=sharing) |
| aishell3 | [OpenSLR #93](https://www.openslr.org/93/) | [Google Drive](https://drive.google.com/file/d/1shYp_o4Z0X0cZSKQDtFirct2luFUwKzZ/view?usp=sharing) |
| data_aishell | [OpenSLR #33](https://www.openslr.org/33/) | — |

After downloading, extract the archives following these steps:

1. Extract the main archive (e.g., `aidatatang_200zh.tgz`)
2. For aidatatang_200zh specifically, navigate to `aidatatang_200zh/corpus/train/` and extract all the `.tar.gz` files inside
3. For data_aishell, navigate to `data_aishell/wav/` and extract all the `.tar.gz` files

Sources: [README.md:174-181](), [README-CN.md:207-214]()

### 3.2 Using Download Scripts

MockingBird provides scripts to automate the download and extraction process:

1. Navigate to the repository root directory
2. Run the download script with your preferred mirror:
   ```
   DATASET_MIRROR=US ./datasets_download/download.sh
   ```
   Available mirrors: `default`, `US`, `EU`, `CN`
3. Run the extraction script:
   ```
   ./datasets_download/extract.sh
   ```

The scripts use `aria2c` for efficient downloading and parallel processing to handle the extraction.

Sources: [datasets_download/download.sh](), [datasets_download/extract.sh]()

### 3.3 Using Docker

For a containerized setup, you can use Docker Compose:

1. Adjust the `DATASET_MIRROR` and `TRAIN_DATASETS` environment variables in the `docker-compose.yml` file as needed
2. Run:
   ```
   docker-compose up
   ```

This will automatically download and extract the specified datasets, and prepare the environment for training.

Sources: [docker-compose.yml](), [Dockerfile]()

## 4. Dataset Organization in Mock Voice Cloning System

```mermaid
graph TD
    subgraph "Dataset Structure in MockingBird"
        Root["datasets_root"] --> A["aidatatang_200zh"]
        Root --> B["magicdata"]
        Root --> C["aishell3"]
        Root --> D["data_aishell"]
        
        A --> AT["corpus/train/*.wav"]
        B --> BT["train/*.wav"]
        C --> CT["train/*.wav"]
        D --> DT["wav/train/*.wav"]
        
        AT --> Preprocess["Preprocessing Pipeline"]
        BT --> Preprocess
        CT --> Preprocess
        DT --> Preprocess
        
        Preprocess --> ENCODERDATA["SV2TTS/encoder"]
        Preprocess --> SYNTHDATA["SV2TTS/synthesizer"]
        Preprocess --> VOCODERDATA["SV2TTS/vocoder"]
    end
```

The datasets should be organized as shown above, with `datasets_root` referring to the parent directory containing all datasets. For example, if the path to aidatatang_200zh is `D:\data\aidatatang_200zh`, then `datasets_root` is `D:\data`.

After preprocessing, the data for each component (encoder, synthesizer, vocoder) is stored in the corresponding subdirectory under `SV2TTS/`.

Sources: [README.md:183-184](), [README-CN.md:216-217]()

## 5. Dataset Selection Guidelines

### 5.1 For Encoder Training

The encoder is language-independent, so you can use any dataset with multiple speakers. For encoder training, you can specify multiple datasets:

```
python encoder_preprocess.py <datasets_root> -d librispeech_other,voxceleb1,aidatatang_200zh
```

Only the train sets of these datasets will be used for encoder training.

Sources: [README.md:108-109](), [README-CN.md:100-103]()

### 5.2 For Synthesizer Training

The synthesizer is language-dependent, so you should use datasets in your target language. For Mandarin Chinese:

```
python pre.py <datasets_root> -d aidatatang_200zh,magicdata,aishell3,data_aishell
```

You can specify one or more datasets, separated by commas. If no dataset is specified, the default is aidatatang_200zh.

Sources: [README.md:116-118](), [README-CN.md:109-113]()

### 5.3 For Vocoder Training

The vocoder is relatively language-independent, but it's best to train it on data from your target language. The vocoder is trained using mel spectrograms generated by the synthesizer:

```
python vocoder_preprocess.py <datasets_root> -m <synthesizer_model_path>
```

Where `<synthesizer_model_path>` is the path to a trained synthesizer model.

Sources: [README.md:138-139](), [README-CN.md:133-135]()

## 6. Dataset Usage in Training Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Downloader as "download.sh"
    participant Extractor as "extract.sh"
    participant EncoderPreprocess as "encoder_preprocess.py"
    participant SynthesizerPreprocess as "pre.py"
    participant VocoderPreprocess as "vocoder_preprocess.py"
    participant TrainingScripts as "Training Scripts"
    
    User->>Downloader: DATASET_MIRROR=US ./datasets_download/download.sh
    Downloader->>User: Downloaded dataset archives
    User->>Extractor: ./datasets_download/extract.sh
    Extractor->>User: Extracted datasets
    
    User->>EncoderPreprocess: python encoder_preprocess.py <datasets_root> -d dataset1,dataset2
    EncoderPreprocess->>User: Preprocessed data for encoder
    
    User->>SynthesizerPreprocess: python pre.py <datasets_root> -d dataset1,dataset2
    SynthesizerPreprocess->>User: Preprocessed data for synthesizer
    
    User->>TrainingScripts: python ./control/cli/synthesizer_train.py mandarin <datasets_root>/SV2TTS/synthesizer
    TrainingScripts->>User: Trained synthesizer model
    
    User->>VocoderPreprocess: python vocoder_preprocess.py <datasets_root> -m <synthesizer_model_path>
    VocoderPreprocess->>User: Preprocessed data for vocoder
    
    User->>TrainingScripts: python ./control/cli/vocoder_train.py <trainid> <datasets_root>
    TrainingScripts->>User: Trained vocoder model
```

This diagram illustrates the complete workflow from dataset acquisition through preprocessing to training the various components of the MockingBird system.

Sources: [README.md:108-146](), [README-CN.md:100-147]()

## 7. Common Issues and Troubleshooting

### 7.1 Dataset Extraction Issues

For aidatatang_200zh, after unzipping the main archive, you need to also unzip all the files in the `train` directory:

```
cd aidatatang_200zh/corpus/train/
cat *.tar.gz | tar zxvf - -i
```

This is automatically handled by the extraction script but must be done manually if you're extracting the archives yourself.

### 7.2 Insufficient Disk Space

The datasets are large, particularly when extracted. Ensure you have sufficient disk space:

| Dataset | Compressed Size | Extracted Size (approx.) |
|---------|-----------------|--------------------------|
| aidatatang_200zh | ~15 GB | ~40 GB |
| magicdata | ~52 GB | ~120 GB |
| aishell3 | ~18 GB | ~45 GB |
| data_aishell | ~15 GB | ~35 GB |

### 7.3 Virtual Memory Issues

When processing large datasets, you might encounter a "page file too small" error on Windows. In this case, increase your virtual memory to at least 100 GB (102400 MB).

Sources: [README-CN.md:277-278]()

## 8. Docker Environment Dataset Integration

```mermaid
graph TD
    subgraph "Docker Environment"
        A["docker-compose.yml"] --> B["Environment Variables"]
        B --> C["DATASET_MIRROR"]
        B --> D["TRAIN_DATASETS"]
        
        A --> E["Volume Mounts"]
        E --> F["./datasets:/datasets"]
        E --> G["./synthesizer/saved_models:/workspace/synthesizer/saved_models"]
        
        H["docker-entrypoint.sh"] --> I["download.sh"]
        I --> J["extract.sh"]
        J --> K["Training Pipeline"]
    end
```

The Docker environment is configured to automatically download and process datasets based on the specified environment variables in `docker-compose.yml`:

- `DATASET_MIRROR`: Specifies which mirror to use for downloading (default, US, EU, CN)
- `TRAIN_DATASETS`: Space-separated list of datasets to download and train on
- `TRAIN_SKIP_EXISTING`: Whether to skip existing datasets (true/false)
- `FORCE_RETRAIN`: Whether to force retraining even if models exist (true/false)

This provides a containerized, reproducible environment for acquiring datasets and training models.

Sources: [docker-compose.yml](), [Dockerfile]()

---

# Page: Audio Preprocessing

# Audio Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- control/cli/vocoder_train.py
- env.yml
- models/encoder/audio.py
- models/encoder/visualizations.py
- models/ppg_extractor/log_mel.py
- models/synthesizer/audio.py
- models/synthesizer/preprocess.py
- models/synthesizer/preprocess_audio.py
- pre.py

</details>



This document explains the audio preprocessing pipeline in the MockingBird voice cloning system. Audio preprocessing transforms raw audio files into the feature representations needed for training the encoder, synthesizer, and vocoder components. Proper preprocessing ensures consistent, high-quality inputs to the model training process, which is critical for achieving good voice cloning results.

For information about acquiring datasets to preprocess, see [Dataset Acquisition](#3.1). For details about the features and embeddings extracted during preprocessing, see [Embeddings and Features](#3.3).

## Preprocessing Pipeline Overview

The audio preprocessing pipeline transforms raw audio recordings into multiple feature representations required by different components of the system. The primary preprocessing script (`pre.py`) orchestrates the entire process.

```mermaid
flowchart TD
    A["Raw Audio Files"] --> B["Audio Loading"]
    B --> C["Volume Normalization"]
    C --> D["Silence Detection & Trimming"]
    D --> E["Utterance Segmentation"]
    
    E --> F["Mel Spectrogram\nExtraction"]
    E --> G["Speaker Embedding\nExtraction"]
    E --> H["Emotion Embedding\nExtraction (Optional)"]
    
    F --> I["Processed Data Storage"]
    G --> I
    H --> I
    
    I --> J["Metadata File\n(train.txt)"]
```

Sources: [pre.py:1-77](), [models/synthesizer/preprocess.py:45-103]()

## Supported Datasets

MockingBird supports several Chinese speech datasets through standardized preprocessing functions:

```mermaid
graph LR
    pre["pre.py"] --> preprocess["preprocess_dataset()"]
    
    subgraph "Supported Datasets"
        aidatatang["aidatatang_200zh"]
        aidatatang_s["aidatatang_200zh_s"]
        magicdata["magicdata"]
        aishell3["aishell3"]
        data_aishell["data_aishell"]
    end
    
    preprocess --> aidatatang
    preprocess --> aidatatang_s
    preprocess --> magicdata
    preprocess --> aishell3
    preprocess --> data_aishell
```

Each dataset has specific directory structures and transcript formats that are handled by the preprocessing pipeline.

Sources: [pre.py:6-12](), [models/synthesizer/preprocess.py:12-40]()

## Audio Loading and Normalization

The first step in preprocessing is loading audio files and applying normalization. The system supports various audio formats (WAV, FLAC, MP3) and ensures all audio is preprocessed consistently.

```mermaid
flowchart TD
    A["Audio File Input"] --> B["librosa.load()"]
    B --> C["Convert to Mono"]
    C --> D["Resample to Target Rate"]
    D --> E["Volume Normalization"]
    E --> F["WebRTC VAD\nSilence Detection"]
    F --> G["Normalized Audio"]
```

Volume normalization ensures consistent audio levels across the dataset, which helps with model training stability. The system can be configured to only increase volume (to avoid clipping) or to adjust all files to the same target level.

Sources: [models/encoder/audio.py:19-50](), [models/synthesizer/preprocess_audio.py:46-125]()

## Silence Detection and Trimming

Silence detection and trimming is a critical step that removes non-speech segments from the audio. This improves the quality of training data by focusing only on voiced segments.

```mermaid
flowchart TD
    A["Input Audio"] --> B["Convert to 16-bit PCM"]
    B --> C["Apply WebRTC VAD"]
    C --> D["Window-Based Voice Activity Detection"]
    D --> E["Apply Moving Average"]
    E --> F["Binary Dilation"]
    F --> G["Mask Application"]
    G --> H["Trimmed Audio"]
```

The system uses the WebRTC Voice Activity Detection (VAD) library to identify speech segments. The process involves:

1. Dividing audio into windows
2. Detecting speech in each window
3. Smoothing detection results with a moving average
4. Dilating voiced regions to avoid cutting off speech
5. Applying the resulting mask to keep only speech segments

Sources: [models/encoder/audio.py:68-108](), [models/synthesizer/preprocess_audio.py:86-103]()

## Feature Extraction

After preprocessing the raw audio, the system extracts various features needed for model training:

### Mel Spectrogram Extraction

```mermaid
flowchart LR
    A["Preprocessed Audio"] --> B["Preemphasis\nFiltering"]
    B --> C["Short-Time Fourier\nTransform (STFT)"]
    C --> D["Convert to Mel Scale"]
    D --> E["Convert to dB Scale"]
    E --> F["Normalization"]
    F --> G["Mel Spectrogram"]
```

Mel spectrograms capture the frequency content of audio in a way that approximates human auditory perception. The process involves:

1. Applying preemphasis to enhance higher frequencies
2. Computing the Short-Time Fourier Transform (STFT)
3. Converting to mel scale using filterbanks
4. Converting to decibel scale
5. Normalizing the values

Sources: [models/synthesizer/audio.py:59-65](), [models/synthesizer/audio.py:167-206]()

### Speaker Embedding Extraction

```mermaid
flowchart TD
    A["Preprocessed Audio"] --> B["Encoder Model"]
    B --> C["Speaker Embedding"]
    C --> D["Save as NPY File"]
```

Speaker embeddings capture the unique voice characteristics of each speaker. The system uses a pretrained encoder model to generate these embeddings, which are then saved as NumPy files for use during training.

Sources: [models/synthesizer/preprocess.py:105-138]()

### Emotion Embedding Extraction (Optional)

```mermaid
flowchart TD
    A["Preprocessed Audio"] --> B["Wav2Vec2 Processor"]
    B --> C["EmotionExtractorModel"]
    C --> D["Emotion Embedding"]
    D --> E["Save as NPY File"]
```

For emotional voice synthesis, the system can optionally extract emotion embeddings using a pretrained Wav2Vec2-based emotion extraction model. This captures the emotional characteristics of the speech.

Sources: [models/synthesizer/preprocess_audio.py:22-45](), [models/synthesizer/preprocess.py:140-156]()

## Output Files and Directory Structure

The preprocessing pipeline generates a specific directory structure and set of files:

```mermaid
graph TD
    root["output_dir"] --> mels["mels/"]
    root --> audio["audio/"]
    root --> embeds["embeds/"]
    root --> emo["emo/ (optional)"]
    root --> metadata["train.txt"]
    
    mels --> mel_files["mel-{basename}.npy"]
    audio --> audio_files["audio-{basename}.npy"]
    embeds --> embed_files["embed-{basename}.npy"]
    emo --> emo_files["emo-{basename}.npy"]
```

The `train.txt` metadata file contains entries with the following format:
```
audio_filename|mel_filename|embed_filename|audio_length|mel_frames|text
```

This metadata links together all the preprocessed files and is used during training.

Sources: [models/synthesizer/preprocess.py:54-102]()

## Command-line Usage

The main preprocessing script is `pre.py`, which can be invoked with various arguments to control the preprocessing process.

Basic usage:
```
python pre.py <datasets_root> -d <dataset_name>
```

Key command-line options:

| Option | Description |
|--------|-------------|
| `datasets_root` | Path to the directory containing datasets |
| `-o, --out_dir` | Output directory for preprocessed files |
| `-d, --dataset` | Dataset to process (e.g., aidatatang_200zh, aishell3) |
| `-n, --n_processes` | Number of parallel processes for preprocessing |
| `-s, --skip_existing` | Skip files that already exist |
| `--no_trim` | Disable silence trimming |
| `--no_alignments` | Use when dataset does not include alignments |
| `-e, --encoder_model_fpath` | Path to pretrained encoder model |
| `-ne, --n_processes_embed` | Number of processes for embedding extraction |
| `-ee, --emotion_extract` | Extract emotion embeddings |

Sources: [pre.py:15-77]()

## Preprocessing Implementation

The preprocessing pipeline is implemented across several modules:

```mermaid
graph TD
    subgraph "Core Preprocessing Files"
        pre["pre.py"] --> preprocess_py["models/synthesizer/preprocess.py"]
        pre --> audio_encoder["models/encoder/audio.py"]
        
        preprocess_py --> preprocess_audio["models/synthesizer/preprocess_audio.py"]
        preprocess_py --> audio_synth["models/synthesizer/audio.py"]
        
        preprocess_audio --> audio_synth
    end
    
    pre --> preprocess_dataset["preprocess_dataset()"]
    pre --> create_embeddings["create_embeddings()"]
    pre --> create_emo["create_emo()"]
    
    preprocess_dataset --> process_utterance["_process_utterance()"]
    preprocess_dataset --> split_on_silences["_split_on_silences()"]
    
    create_embeddings --> embed_utterance["_embed_utterance()"]
    create_emo --> emo_extract["_emo_extract_from_utterance()"]
```

The main functions in the preprocessing pipeline:

1. `preprocess_dataset()`: Processes all audio files in a dataset
2. `create_embeddings()`: Extracts speaker embeddings from processed audio
3. `create_emo()`: Extracts emotion embeddings from processed audio (optional)
4. `_process_utterance()`: Processes a single audio file, creating mel spectrograms
5. `_split_on_silences()`: Detects and removes silence from audio files
6. `_embed_utterance()`: Generates a speaker embedding for a processed audio file
7. `_emo_extract_from_utterance()`: Extracts emotion embedding from a processed audio file

Sources: [pre.py:72-77](), [models/synthesizer/preprocess.py:45-156](), [models/synthesizer/preprocess_audio.py:47-83]()

## Technical Requirements

The audio preprocessing pipeline requires several dependencies:

- librosa: For audio loading and processing
- numpy: For numerical operations
- webrtcvad: For voice activity detection and silence trimming
- PyPinyin: For converting Chinese text to pinyin (for Chinese datasets)
- Transformers: For emotion embedding extraction (optional)
- Multiprocessing: For parallel processing of audio files

These dependencies should be installed as part of the MockingBird installation process.

Sources: [env.yml:8-72](), [models/synthesizer/preprocess_audio.py:1-14]()

---

# Page: Embeddings and Features

# Embeddings and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- control/cli/__init__.py
- control/cli/synthesizer_train.py
- control/mkgui/app.py
- control/mkgui/base/ui/schema_utils.py
- control/mkgui/base/ui/streamlit_ui.py
- control/toolbox/__init__.py
- models/synthesizer/preprocess.py
- models/synthesizer/preprocess_audio.py
- pre.py

</details>



This page documents the various embeddings and feature representations used in the MockingBird voice cloning system. These are the core data structures that enable voice cloning by capturing speaker identity, emotional qualities, and speech content. For information about how these features are extracted during audio preprocessing, see [Audio Preprocessing](#3.2).

## Overview

MockingBird relies on three main types of feature representations:

1. **Speaker Embeddings**: Fixed-dimensional vectors that capture the unique characteristics of a speaker's voice
2. **Emotion Embeddings**: Vectors that encode emotional aspects of speech
3. **Mel Spectrograms**: Time-frequency representations of audio that serve as an intermediate representation for speech synthesis

```mermaid
flowchart TD
    subgraph "Feature Types"
        A["Audio Input"] --> B["Speaker Embeddings"]
        A --> C["Emotion Embeddings"]
        A --> D["Mel Spectrograms"]
        
        B --> E["Voice Identity"]
        C --> F["Emotional Tone"]
        D --> G["Speech Content"]
        
        E --> H["Voice Cloning System"]
        F --> H
        G --> H
    end
```

Sources: [models/synthesizer/preprocess.py:104-156](). [pre.py:1-2]().

## Speaker Embeddings

Speaker embeddings are fixed-length vector representations that capture the unique characteristics of a speaker's voice, allowing the system to transfer voice identity. These embeddings serve as a compact "fingerprint" of a speaker's vocal characteristics.

### Extraction Process

The speaker embedding extraction occurs during preprocessing and at inference time:

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant Preprocessor as "Encoder.preprocess_wav()"
    participant Encoder as "Encoder.embed_utterance()"
    participant Storage as "Storage (.npy file)"
    
    Audio->>Preprocessor: Raw audio waveform
    Note over Preprocessor: Normalization, silence trimming
    Preprocessor->>Encoder: Preprocessed wav
    Note over Encoder: Forward pass through encoder model
    Encoder->>Storage: Speaker embedding vector
```

The embeddings are created using the process defined in `_embed_utterance()`:

Sources: [models/synthesizer/preprocess.py:105-114]().

### Implementation Details

Speaker embeddings are extracted using an encoder model that is pre-trained to distinguish between different speakers. The process involves:

1. Preprocessing the audio: Normalizing and trimming silences
2. Computing the embedding through the encoder model
3. Saving the embedding as a numpy array

The embedding function signature reveals that it can optionally return partial embeddings:

```python
embed, partial_embeds, _ = encoder.embed_utterance(encoder_wav, return_partials=True)
```

Speaker embeddings are used in both synthesis and voice conversion workflows. During synthesis, they are passed alongside text input to guide the synthesizer to produce speech in the target voice.

Sources: [control/toolbox/__init__.py:213-216](), [control/mkgui/app.py:126]().

## Emotion Embeddings

Emotion embeddings encode the emotional characteristics of speech, allowing for emotion-aware synthesis. These are optional features used specifically for emotional voice synthesis models.

### Extraction Process

```mermaid
flowchart LR
    A["Audio Input"] --> B["Wav2Vec2 Processor"]
    B --> C["EmotionExtractorModel"]
    C --> D["Emotion Embedding"]
    
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
```

The emotion extraction is implemented using a pre-trained model:

Sources: [models/synthesizer/preprocess_audio.py:21-45]().

### Implementation Details

Emotion embeddings are extracted using the `wav2vec2-large-robust-12-ft-emotion-msp-dim` model from Hugging Face, which has been fine-tuned for emotion recognition. The extraction process:

1. Processes the input with a Wav2Vec2Processor
2. Passes the processed input through the EmotionExtractorModel
3. Returns either emotion predictions or emotion embeddings

The emotion extraction is handled by the `extract_emo` function, which takes raw audio and returns embeddings:

```python
emo = extract_emo(np.expand_dims(wav, 0), hparams.sample_rate, True)
```

Emotion embeddings are optional in the preprocessing pipeline and are enabled with the `--emotion_extract` flag.

Sources: [pre.py:46-47](), [models/synthesizer/preprocess.py:140-156]().

## Mel Spectrograms

Mel spectrograms are time-frequency representations of audio signals that serve as the primary interface between text processing and audio generation in the system.

### Extraction and Usage

```mermaid
flowchart TD
    A["Raw Audio"] --> B["Audio Preprocessing"]
    B --> C["Compute Mel Spectrogram"]
    C --> D["Save as .npy file"]
    
    E["Text + Speaker Embedding"] --> F["Synthesizer"]
    F --> G["Generated Mel Spectrogram"]
    G --> H["Vocoder"]
    H --> I["Generated Audio"]
```

Sources: [models/synthesizer/preprocess_audio.py:47-83]().

### Implementation Details

Mel spectrograms are computed from audio waveforms using the `melspectrogram` function. The process involves:

1. Preprocessing the audio (normalization, silence trimming)
2. Computing the mel spectrogram using the audio module
3. Saving the spectrogram as a numpy array

Mel spectrograms capture the spectral characteristics of speech in a format that is both compact and sufficient for high-quality synthesis. Their extraction is controlled by hyperparameters defined in the synthesizer hparams.

When processing utterances, mel spectrograms are created and saved alongside the audio data:

```python
mel_spectrogram = audio.melspectrogram(wav, hparams).astype(np.float32)
np.save(mel_fpath, mel_spectrogram.T, allow_pickle=False)
```

During synthesis, the system generates mel spectrograms from text and speaker embeddings, which are then converted to audio by the vocoder.

Sources: [models/synthesizer/preprocess_audio.py:71-79](), [control/toolbox/__init__.py:260-262]().

## Data Flow and Storage

### Directory Structure and File Organization

Embeddings and features are stored in a specific directory structure created during preprocessing:

```mermaid
flowchart LR
    A["SV2TTS/synthesizer/"] --> B["mels/"]
    A --> C["audio/"]
    A --> D["embeds/"]
    A --> E["emo/"]
    
    B --> F["mel-*.npy"]
    C --> G["audio-*.npy"]
    D --> H["embed-*.npy"]
    E --> I["emo-*.npy"]
```

Sources: [models/synthesizer/preprocess.py:56-59](), [models/synthesizer/preprocess.py:126-127](), [models/synthesizer/preprocess.py:144-145]().

### Metadata Management

The relationship between different features is tracked using a metadata file:

```
train.txt
```

Each line in this file contains pipe-separated values that link audio files, mel spectrograms, and embeddings:

```
audio-filename.npy|mel-filename.npy|embed-filename.npy|audio_length|mel_frames|transcription
```

This metadata is used during training and inference to locate the corresponding features for each utterance.

Sources: [models/synthesizer/preprocess.py:62-94]().

## Integration in the Voice Cloning Pipeline

### Feature Flow in Text-to-Speech

```mermaid
sequenceDiagram
    participant User
    participant Encoder as "Encoder"
    participant Synthesizer as "Synthesizer"
    participant Vocoder as "Vocoder"
    
    User->>Encoder: Reference Audio
    Encoder->>Synthesizer: Speaker Embedding
    User->>Synthesizer: Text Input
    Synthesizer->>Vocoder: Mel Spectrogram
    Vocoder->>User: Generated Audio
```

When using the system for voice cloning, the features flow through the system as follows:

1. The encoder extracts a speaker embedding from a reference audio
2. The synthesizer uses this embedding along with text to generate a mel spectrogram
3. The vocoder converts the mel spectrogram to an audio waveform

Sources: [control/toolbox/__init__.py:231-266](), [control/mkgui/app.py:100-150]().

### Feature Flow in Voice Conversion

For voice conversion, the process is slightly different:

```mermaid
flowchart LR
    A["Source Speech"] --> B["PPG Extractor"]
    B --> C["Phonetic PosteriorGrams"]
    
    D["Reference Speech"] --> E["Encoder"]
    E --> F["Target Speaker Embedding"]
    
    C --> G["PPG2Mel Convertor"]
    F --> G
    G --> H["Mel Spectrogram"]
    H --> I["Vocoder"]
    I --> J["Converted Speech"]
```

In voice conversion, phonetic posterior grams (PPGs) are extracted from the source speech, which are then combined with the target speaker embedding to generate a mel spectrogram.

Sources: [control/toolbox/__init__.py:356-391]().

## Embedding Visualization and Analysis

MockingBird includes tools for visualizing and analyzing embeddings:

```mermaid
flowchart TD
    A["Speaker Embeddings"] --> B["UMAP Projection"]
    B --> C["2D Visualization"]
    
    D["Utterances"] --> E["Toolbox UI"]
    A --> E
    C --> E
```

The toolbox UI provides functionality to visualize speaker embeddings using UMAP projections, which helps in understanding the distribution of different speakers in the embedding space.

Sources: [control/toolbox/__init__.py:224-225]().

## Technical Specifications

### Speaker Embedding Dimensions

Speaker embeddings are fixed-dimensional vectors, typically with 256 or 512 dimensions, depending on the encoder model used.

### Mel Spectrogram Parameters

Mel spectrograms are configured by several hyperparameters:

| Parameter | Description |
|-----------|-------------|
| n_fft | FFT window size |
| hop_size | Frame shift |
| win_size | Window size |
| n_mels | Number of mel bands |
| sample_rate | Audio sample rate |
| fmin | Minimum frequency |
| fmax | Maximum frequency |

These parameters control the time-frequency resolution of the spectrograms and significantly impact the quality of synthesized speech.

Sources: [models/synthesizer/hparams.py]() (not provided in the file listing).

## Summary

Embeddings and features form the foundation of the MockingBird voice cloning system:

1. **Speaker embeddings** capture voice identity and enable transferring voice characteristics
2. **Emotion embeddings** encode emotional aspects for more expressive synthesis
3. **Mel spectrograms** serve as an intermediate representation between text/embeddings and audio

These features work together to enable high-quality voice cloning and conversion, with each component handling a specific aspect of the speech synthesis process.

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- gen_voice.py
- models/synthesizer/hparams.py
- models/synthesizer/models/vits.py
- models/synthesizer/train_vits.py

</details>



This document provides a comprehensive guide to training the various models in the MockingBird voice cloning system. It covers how to train each of the three core components: encoder, synthesizer, and vocoder. For information on preprocessing data before training, see [Audio Preprocessing](#3.2).

## Training Pipeline Overview

The MockingBird system consists of three main components that need to be trained individually:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Preprocessed Data"] --> B["Encoder Training"]
        A --> C["Synthesizer Training"]
        A --> D["Vocoder Training"]
        
        B --> E["Encoder Model"]
        C --> F["Synthesizer Model"]
        D --> G["Vocoder Model"]
        
        E --> H["Inference"]
        F --> H
        G --> H
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px 
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:106-123](), [README-CN.md:96-147]()

Each component has specific training requirements and procedures.

## Training Prerequisites

Before starting training, ensure you have:

1. Prepared your environment according to the [Installation Guide](#1.2)
2. Preprocessed your dataset as described in [Audio Preprocessing](#3.2)
3. Sufficient computational resources (preferably a GPU)

## Encoder Training

The encoder model is responsible for converting voice samples into speaker embeddings that capture the unique characteristics of a voice.

### Encoder Preprocessing

Before training the encoder, you must preprocess your datasets:

```bash
python encoder_preprocess.py <datasets_root>
```

You can specify which datasets to use with the `-d` parameter, separating multiple datasets with commas:

```bash
python encoder_preprocess.py <datasets_root> -d librispeech_other,voxceleb1,aidatatang_200zh
```

Sources: [README.md:108-109](), [README-CN.md:101-103]()

### Encoder Training Process

To train the encoder:

```bash
python encoder_train.py my_run <datasets_root>/SV2TTS/encoder
```

The encoder training uses visdom for visualization, which can be disabled with the `-no_visdom` flag. For better monitoring, run the visdom server in a separate terminal with the command `visdom`.

Sources: [README.md:111-112](), [README-CN.md:104-105]()

```mermaid
flowchart LR
    subgraph "Encoder Training Process"
        A["Preprocessed Utterances"] --> B["GE2E Loss"]
        B --> C["Speaker Embedding Space"]
        C --> D["Trained Encoder Model"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:168-171](), [README-CN.md:198-204]()

The encoder is trained using the Generalized End-to-End (GE2E) loss function, which helps create an embedding space where utterances from the same speaker are close together, while utterances from different speakers are far apart.

## Synthesizer Training

The synthesizer generates mel spectrograms from text using the speaker embeddings produced by the encoder. There are two main approaches to training the synthesizer:

### Standard Tacotron-based Synthesizer

#### Synthesizer Preprocessing

Preprocess your dataset for synthesizer training:

```bash
python pre.py <datasets_root> -d {dataset} -n {number}
```

Parameters:
- `-d {dataset}`: Specify dataset (aidatatang_200zh, magicdata, aishell3, data_aishell)
- `-n {number}`: Specify the number of parallel processes (CPU dependent)

Sources: [README.md:116-119](), [README-CN.md:109-113]()

#### Synthesizer Training Process

Train the synthesizer using:

```bash
python ./control/cli/synthesizer_train.py mandarin <datasets_root>/SV2TTS/synthesizer
```

Sources: [README.md:120-123](), [README-CN.md:116-119]()

```mermaid
flowchart TD
    subgraph "Synthesizer Training Pipeline"
        A["Text Input"] --> B["Encoder Module"]
        E["Speaker Embedding"] --> B
        B --> C["Attention Mechanism"]
        C --> D["Decoder Module"]
        D --> F["Postnet"]
        F --> G["Mel Spectrogram"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The synthesizer training involves learning an attention mechanism that aligns text with audio features, which is crucial for producing natural-sounding speech. The training process is complete when you see clear attention alignments in the visualizations and the loss is sufficiently low.

Sources: [README-CN.md:280-282]()

### VITS Synthesizer Training

VITS (Variational Inference with adversarial learning for end-to-end Text-To-Speech) is an alternative synthesizer that can be trained. It provides an end-to-end approach that combines the synthesizer and vocoder.

To train the VITS model:

```bash
python ./control/cli/synthesizer_train.py mandarin <datasets_root>/SV2TTS/synthesizer --model vits
```

The VITS model architecture includes multiple components as shown below:

```mermaid
flowchart LR
    subgraph "VITS Model Architecture"
        A["Text Input"] --> B["TextEncoder"]
        B --> C["StochasticDurationPredictor"]
        D["PosteriorEncoder"] --> E["Flow"]
        E --> F["Generator"]
        F --> G["Audio Output"]
        H["Emotion Embedding"] --> B
        
        C --> I["Flow"]
        I --> F
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [models/synthesizer/models/vits.py:389-528](), [models/synthesizer/train_vits.py:1-394]()

The VITS training process involves:
1. Training a generator to produce realistic audio
2. Training a discriminator to distinguish between real and generated audio
3. Using adversarial training to improve the quality of the generated audio

The training progress can be monitored using TensorBoard, which shows spectrograms, attention alignments, and loss metrics.

## Vocoder Training

The vocoder converts mel spectrograms into audio waveforms. MockingBird supports multiple vocoder architectures:

### Vocoder Preprocessing

Preprocess your data for vocoder training:

```bash
python vocoder_preprocess.py <datasets_root> -m <synthesizer_model_path>
```

Where `<synthesizer_model_path>` points to your best trained synthesizer model.

Sources: [README.md:138-139](), [README-CN.md:133-135]()

### Training WaveRNN Vocoder

Train the WaveRNN vocoder:

```bash
python ./control/cli/vocoder_train.py <trainid> <datasets_root>
```

Where `<trainid>` is an identifier for your training run.

Sources: [README.md:142-143](), [README-CN.md:138-141]()

### Training HiFi-GAN Vocoder

Train the HiFi-GAN vocoder:

```bash
python ./control/cli/vocoder_train.py <trainid> <datasets_root> hifigan
```

Sources: [README.md:145-146](), [README-CN.md:142-144]()

### Training Fre-GAN Vocoder

Train the Fre-GAN vocoder:

```bash
python ./control/cli/vocoder_train.py <trainid> <datasets_root> --config config.json fregan
```

Sources: [README.md:145-146](), [README-CN.md:145-147]()

```mermaid
flowchart TD
    subgraph "Vocoder Training Options"
        A["Preprocessed Mel Spectrograms"] --> B["WaveRNN Training"]
        A --> C["HiFi-GAN Training"]
        A --> D["Fre-GAN Training"]
        
        B --> E["WaveRNN Model"]
        C --> F["HiFi-GAN Model"]
        D --> G["Fre-GAN Model"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```

For multi-GPU training of GAN vocoders, modify the "num_gpus" parameter in the JSON configuration file located in the GAN folder.

Sources: [README-CN.md:148]()

## Training Hyperparameters

The training process is controlled by hyperparameters defined in configuration files. For the synthesizer, these are defined in [models/synthesizer/hparams.py:1-78]().

Key hyperparameters for the synthesizer include:

```python
tts_schedule = [(2,  1e-3,  10_000,  12),   # Progressive training schedule
                (2,  5e-4,  15_000,  12),   # (r, lr, step, batch_size)
                (2,  2e-4,  20_000,  12),   # (r, lr, step, batch_size)
                (2,  1e-4,  30_000,  12),   #
                (2,  5e-5,  40_000,  12),   #
                (2,  1e-5,  60_000,  12),   #
                (2,  5e-6, 160_000,  12),   # r = reduction factor (# of mel frames
                (2,  3e-6, 320_000,  12),   #     synthesized for each decoder iteration)
                (2,  1e-6, 640_000,  12)],  # lr = learning rate
```

This schedule progressively adjusts the learning rate and batch size as training progresses.

Sources: [models/synthesizer/hparams.py:34-42]()

## Managing GPU Memory

When training models, you may encounter GPU memory limitations. Here are some strategies to address this:

### For Synthesizer Training

Adjust the batch size in `synthesizer/hparams.py`:

```python
# Before
tts_schedule = [(2,  1e-3,  20_000,  12),   # Progressive training schedule
                (2,  5e-4,  40_000,  12),   # (r, lr, step, batch_size)
                (2,  2e-4,  80_000,  12),   #
                (2,  1e-4, 160_000,  12),   # r = reduction factor (# of mel frames
                (2,  3e-5, 320_000,  12),   #     synthesized for each decoder iteration)
                (2,  1e-5, 640_000,  12)],  # lr = learning rate

# After
tts_schedule = [(2,  1e-3,  20_000,  8),   # Progressive training schedule
                (2,  5e-4,  40_000,  8),   # (r, lr, step, batch_size)
                (2,  2e-4,  80_000,  8),   #
                (2,  1e-4, 160_000,  8),   # r = reduction factor (# of mel frames
                (2,  3e-5, 320_000,  8),   #     synthesized for each decoder iteration)
                (2,  1e-5, 640_000,  8)],  # lr = learning rate
```

Sources: [README.md:186-202](), [README-CN.md:222-236]()

### For Vocoder Preprocessing

Adjust the batch size in `synthesizer/hparams.py`:

```python
# Before
synthesis_batch_size = 16,  # For vocoder preprocessing and inference.

# After
synthesis_batch_size = 8,   # For vocoder preprocessing and inference.
```

Sources: [README.md:206-219](), [README-CN.md:238-252]()

### For Vocoder Training

Adjust the batch size in `vocoder/wavernn/hparams.py`:

```python
# Before
voc_batch_size = 100

# After
voc_batch_size = 6
```

Sources: [README.md:222-236](), [README-CN.md:254-269]()

## When to Stop Training

Training should continue until you observe:

1. For the synthesizer: 
   - Clear attention patterns in the visualizations
   - Loss values below 0.4

2. For the encoder and vocoder:
   - Stability in the loss values
   - Good audio quality in generated samples

Example of a good attention alignment:

![Attention Alignment](https://user-images.githubusercontent.com/7423248/128587252-f669f05a-f411-4811-8784-222156ea5e9d.png)

Example of a good mel spectrogram:

![Mel Spectrogram](https://user-images.githubusercontent.com/7423248/128587255-4945faa0-5517-46ea-b173-928eff999330.png)

Sources: [README.md:249-251](), [README-CN.md:280-283]()

## Using Pretrained Models

If you prefer not to train models from scratch, you can use pretrained models provided by the community:

| Component | Download Link | Notes |
|-----------|--------------|-------|
| Synthesizer | [Baidu Link (code: 4j5d)](https://pan.baidu.com/s/1iONvRxmkI-t1nHqxKytY3g) | 75k steps trained on multiple datasets |
| Synthesizer | [Baidu Link (code: om7f)](https://pan.baidu.com/s/1fMh9IlgKJlL2PIiRTYDUvw) | 25k steps trained on multiple datasets |
| Synthesizer | [OneDrive Link](https://yisiou-my.sharepoint.com/:u:/g/personal/lawrence_cheng_fawenyo_onmicrosoft_com/EWFWDHzee-NNg9TWdKckCc4BC7bK2j9cCbOWn0-_tK0nOg?e=n0gGgC) | 200k steps with Taiwan accent |

Sources: [README.md:126-133](), [README-CN.md:126-133]()

## Training Sequence Diagram

The following diagram illustrates the complete training workflow for all components:

```mermaid
sequenceDiagram
    participant User
    participant DataProcessor as "Data Processor"
    participant EncoderTrainer as "Encoder Trainer"
    participant SynthesizerTrainer as "Synthesizer Trainer"
    participant VocoderTrainer as "Vocoder Trainer"
    participant Models as "Trained Models"
    
    User->>DataProcessor: Provide raw audio datasets
    DataProcessor->>EncoderTrainer: Preprocess for encoder (encoder_preprocess.py)
    DataProcessor->>SynthesizerTrainer: Preprocess for synthesizer (pre.py)
    
    EncoderTrainer->>Models: Train encoder model (encoder_train.py)
    Note over EncoderTrainer,Models: Uses GE2E loss function
    
    SynthesizerTrainer->>Models: Train synthesizer model (synthesizer_train.py)
    Note over SynthesizerTrainer,Models: Monitor attention alignments
    
    Models->>DataProcessor: Use trained synthesizer
    DataProcessor->>VocoderTrainer: Preprocess for vocoder (vocoder_preprocess.py)
    VocoderTrainer->>Models: Train vocoder model (vocoder_train.py)
    Note over VocoderTrainer,Models: Choose between WaveRNN, HiFi-GAN, or Fre-GAN
    
    Models->>User: Complete set of trained models
```

Sources: [README.md:106-146](), [README-CN.md:97-147]()

## Conclusion

Training the components of the MockingBird voice cloning system requires computational resources and patience, but the process is well-structured and straightforward. By following this guide, you should be able to train models that can clone voices with high quality. Once trained, these models can be used for inference as described in [Voice Generation](#5).

---

# Page: Training the Encoder

# Training the Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/cli/vocoder_train.py
- env.yml
- gen_voice.py
- models/encoder/audio.py
- models/encoder/visualizations.py
- models/ppg_extractor/log_mel.py
- models/synthesizer/audio.py

</details>



This document provides a comprehensive guide to training the speaker encoder component of the MockingBird voice cloning system. The encoder is responsible for transforming a speaker's voice sample into a fixed-length embedding vector that captures the unique characteristics of their voice. For information about using a pre-trained encoder, see [Voice Generation](#5).

## Introduction to the Encoder

The encoder is a critical component in the MockingBird voice cloning system that extracts speaker-specific characteristics from audio. It serves as the foundation for voice cloning by creating a mathematical representation (embedding) of a speaker's voice.

```mermaid
graph LR
    A["Reference Audio"] -->|"preprocess_wav"| B["Encoder"]
    B -->|"embed_utterance"| C["Speaker Embedding"]
    C --> D["Synthesizer"]
    E["Text Input"] --> D
    D -->|"synthesize_spectrograms"| F["Mel Spectrogram"]
    F --> G["Vocoder"]
    G -->|"infer_waveform"| H["Generated Speech"]
```

Sources: [gen_voice.py:70-74](), [README.md:102-112]()

### Encoder Architecture

The encoder in MockingBird is based on the Generalized End-to-End (GE2E) loss model described in the paper "Generalized End-To-End Loss for Speaker Verification" ([1710.10467](https://arxiv.org/pdf/1710.10467.pdf)). It consists of an LSTM network that processes mel spectrograms and outputs fixed-length embeddings.

```mermaid
graph TD
    subgraph "Encoder Architecture"
        A["Audio Waveform"] -->|"preprocess_wav"| B["Mel Spectrogram"]
        B -->|"Feature Extraction"| C["LSTM Layers"]
        C -->|"Embedding Generation"| D["Linear Layer"]
        D -->|"L2 Normalization"| E["Speaker Embedding"]
    end
```

Sources: [models/encoder/audio.py:19-50]()

## Data Preparation for Encoder Training

Before training the encoder, you need to preprocess your audio datasets to make them suitable for training.

### Supported Datasets

MockingBird supports several datasets for training the encoder. The most common ones include:

| Dataset | Language | Purpose | Source |
|---------|----------|---------|--------|
| LibriSpeech-other | English | Speaker verification | OpenSLR |
| VoxCeleb1 | Multi-language | Speaker verification | Oxford VGG |
| VoxCeleb2 | Multi-language | Speaker verification | Oxford VGG |
| aidatatang_200zh | Mandarin | Speech synthesis | OpenSLR |

Sources: [README.md:109](), [README-CN.md:103]()

### Preprocessing Pipeline

The preprocessing step transforms raw audio files into mel spectrograms that can be used for training the encoder. 

```mermaid
graph TD
    subgraph "Encoder Preprocessing Pipeline"
        A["Raw Audio Files"] -->|"load_wav"| B["Audio Waveforms"]
        B -->|"normalize_volume"| C["Normalized Audio"]
        C -->|"trim_long_silences"| D["Voice Activity Detection"]
        D -->|"wav_to_mel_spectrogram"| E["Mel Spectrograms"]
        E --> F["Training Segments"]
    end
```

Sources: [models/encoder/audio.py:19-65]()

To preprocess your dataset, run the encoder_preprocess.py script:

```bash
python encoder_preprocess.py <datasets_root>
```

You can specify which datasets to process using the `-d` parameter. For example:

```bash
python encoder_preprocess.py <datasets_root> -d librispeech_other,voxceleb1
```

This command preprocesses the LibriSpeech-other and VoxCeleb1 datasets. Only the training portions of these datasets will be used.

Sources: [README.md:108-109](), [README-CN.md:100-103]()

### Preprocessing Steps

The preprocessing involves several key steps:

1. **Audio Loading**: Load audio files from the specified datasets
2. **Audio Normalization**: Normalize the volume of the audio files
3. **Silence Removal**: Trim long silences using Voice Activity Detection (VAD)
4. **Mel Spectrogram Extraction**: Convert the processed audio into mel spectrograms
5. **Dataset Organization**: Organize the processed data for training

The `preprocess_wav` function in `models/encoder/audio.py` handles steps 2-3, while `wav_to_mel_spectrogram` handles step 4.

Sources: [models/encoder/audio.py:19-65]()

## Training the Encoder

After preprocessing your datasets, you can train the encoder model.

### Starting the Training

To start training the encoder, run:

```bash
python encoder_train.py my_run <datasets_root>/SV2TTS/encoder
```

Where `my_run` is an identifier for your training run, and `<datasets_root>/SV2TTS/encoder` is the path to the preprocessed data.

Sources: [README.md:111](), [README-CN.md:104]()

### Training Pipeline

The training process involves the following steps:

```mermaid
graph TD
    subgraph "Encoder Training Pipeline"
        A["Preprocessed Data"] --> B["Initialize Model"]
        B --> C["Training Loop"]
        C -->|"Batch Processing"| D["Forward Pass"]
        D --> E["Compute GE2E Loss"]
        E --> F["Backpropagation"]
        F --> G["Update Model Parameters"]
        G -->|"Next Batch"| C
        C -->|"Epochs Complete"| H["Save Model"]
        I["Visualizations"] -->|"Monitoring"| C
    end
```

Sources: [models/encoder/visualizations.py:102-153]()

### GE2E Loss Function

The encoder is trained using the Generalized End-to-End (GE2E) loss function, which optimizes the speaker embedding space for better verification performance.

```mermaid
graph TD
    subgraph "GE2E Loss Computation"
        A["Utterance Batch"] -->|"Encoder Forward Pass"| B["Embeddings Matrix"]
        B -->|"Compute Speaker Centroids"| C["Speaker Centroids"]
        B --> D["Similarity Matrix"]
        C --> D
        D -->|"Contrast Same/Different Speakers"| E["GE2E Loss"]
    end
```

GE2E loss works by:
1. Processing batches of utterances from multiple speakers
2. Generating embeddings for each utterance
3. Computing centroids for each speaker (average of embeddings)
4. Creating a similarity matrix between embeddings and centroids
5. Maximizing similarity for same-speaker pairs while minimizing it for different-speaker pairs

Sources: [README.md:171]()

### Monitoring Training Progress

The training process can be monitored using visdom. Run the visdom server in a separate terminal:

```bash
visdom
```

Then, in your browser, navigate to `http://localhost:8097` to view the training visualizations.

You can disable the visdom visualization by adding the `-no_visdom` flag to the training command.

```bash
python encoder_train.py my_run <datasets_root>/SV2TTS/encoder -no_visdom
```

The visualizations include:
- Loss curves
- Equal Error Rate (EER) tracking
- UMAP projections of the speaker embeddings

Sources: [models/encoder/visualizations.py:27-68](), [README-CN.md:105]()

### Visualizations

The `Visualizations` class in `models/encoder/visualizations.py` handles the creation and updating of various plots during training:

```python
# Updates plots and prints statistics
vis.update(loss, eer, step)

# Draws UMAP projections of embeddings
vis.draw_projections(embeds, utterances_per_speaker, step)
```

These visualizations help you monitor the progress of your model and determine when to stop training.

Sources: [models/encoder/visualizations.py:102-153](), [models/encoder/visualizations.py:155-173]()

## Using the Trained Model

Once your encoder model is trained, it will be saved in the specified output directory. You can use this model for voice cloning by integrating it with the synthesizer and vocoder components.

To use your trained encoder, you'll need to specify its path when generating speech:

```python
encoder.load_model("<path_to_your_trained_encoder>")
```

You can then extract speaker embeddings from audio files:

```python
encoder_wav = synthesizer.load_preprocess_wav(wav_file)
embed = encoder.embed_utterance(encoder_wav)
```

Sources: [gen_voice.py:69-74]()

## Performance Evaluation

The primary metric for evaluating the encoder is the Equal Error Rate (EER), which measures the verification performance. A lower EER indicates better performance.

During training, the EER is regularly calculated and displayed in the visdom visualizations. You can use this to track the improvement of your model over time.

Sources: [models/encoder/visualizations.py:131-142]()

## Advanced Configuration

For advanced users who want to fine-tune the encoder training process, there are several parameters that can be modified:

1. **Learning Rate**: Controls the step size during optimization
2. **Batch Size**: Number of samples processed before updating model parameters
3. **Embedding Size**: Dimension of the speaker embedding vector
4. **LSTM Layers**: Number of LSTM layers in the encoder

These parameters can affect the training speed and final model performance.

## Troubleshooting Common Issues

### GPU Memory Issues

If you encounter GPU memory issues during training, try reducing the batch size or using a GPU with more memory.

### Training Instability

If training is unstable (large fluctuations in loss or EER), try:
- Reducing the learning rate
- Using gradient clipping
- Ensuring your dataset is properly preprocessed

### Visdom Connection Errors

If you encounter errors connecting to visdom, make sure the visdom server is running in a separate terminal. Alternatively, use the `-no_visdom` flag to disable visualizations.

Sources: [models/encoder/visualizations.py:50-55]()

## Conclusion

Training a good encoder model is crucial for successful voice cloning. The encoder captures the unique characteristics of a speaker's voice, which are then used by the synthesizer to generate speech in that voice. By following this guide, you should be able to train an effective encoder model for your voice cloning needs.

For the next steps in the voice cloning process, see [Training the Synthesizer](#4.2) and [Training the Vocoder](#4.3).

---

# Page: Training the Synthesizer

# Training the Synthesizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- gen_voice.py
- models/synthesizer/hparams.py
- models/synthesizer/models/vits.py
- models/synthesizer/train_vits.py

</details>



This document provides comprehensive instructions for training the synthesizer component of the MockingBird voice cloning system. The synthesizer is responsible for generating mel spectrograms from text inputs and speaker embeddings. For information about training the encoder, see [Training the Encoder](#4.1), and for training the vocoder, see [Training the Vocoder](#4.3).

## Overview of the Synthesizer Component

The synthesizer is the central component in the MockingBird pipeline that transforms text into mel spectrograms while incorporating speaker identity. MockingBird supports two types of synthesizer architectures:

1. **Tacotron-based synthesizer** - The default synthesizer that uses a modified Tacotron architecture with Global Style Tokens (GST)
2. **VITS synthesizer** - An alternative end-to-end model using Variational Inference with adversarial learning

```mermaid
flowchart LR
    subgraph "Synthesizer Training Pipeline"
        direction LR
        A["Preprocessed Data"] --> B["Synthesizer Training"]
        B --> C["Trained Synthesizer Model"]
        
        subgraph "Input Data"
            D["Text Sequences"] 
            E["Mel Spectrograms"]
            F["Speaker Embeddings"]
            G["Optional: Emotion Embeddings"]
        end
        
        subgraph "Training Process"
            H["Forward Pass"]
            I["Loss Calculation"]
            J["Backward Pass"]
            K["Parameter Update"]
            L["Checkpoint Saving"]
        end
        
        D --> B
        E --> B
        F --> B
        G --> B
        
        B --> H
        H --> I
        I --> J
        J --> K
        K --> H
        K --"periodically"--> L
    end
```

Sources: [README.md:119-123](), [README-CN.md:116-119](), [models/synthesizer/train_vits.py:33-66]()

## Data Preparation

Before training the synthesizer, you must preprocess your audio data to generate the necessary training files.

### Preprocessing Steps

```mermaid
flowchart TD
    A["Raw Audio Dataset"] --> B["pre.py"]
    B --> C["Audio Preprocessing"]
    C --> D["Text Processing"]
    C --> E["Mel Spectrogram Extraction"]
    C --> F["Speaker Embedding Extraction"]
    D --> G["Preprocessed Data"]
    E --> G
    F --> G
    G --> H["train.txt File"]
    G --> I["SV2TTS/synthesizer Directory"]
```

Sources: [README.md:115-118](), [README-CN.md:109-113]()

To preprocess your data, run:

```
python pre.py <datasets_root> -d {dataset} -n {number}
```

Parameters:
- `<datasets_root>`: Root directory containing your dataset
- `-d {dataset}`: Dataset name (supports aidatatang_200zh, magicdata, aishell3, data_aishell)
- `-n {number}`: Number of parallel processes for preprocessing

Example:
```
python pre.py D:\data -d aidatatang_200zh -n 8
```

The preprocessing script will:
1. Split audio files into utterances
2. Extract mel spectrograms for each utterance
3. Extract speaker embeddings (if using a pretrained encoder)
4. Create a training dataset in the `<datasets_root>/SV2TTS/synthesizer` directory

Sources: [README.md:115-118](), [README-CN.md:109-113]()

## Training the Tacotron-based Synthesizer

The default synthesizer in MockingBird is based on Tacotron architecture with Global Style Tokens (GST) for style modeling.

### Architecture Overview

```mermaid
flowchart TB
    subgraph "Tacotron-based Synthesizer"
        direction TB
        A["Text Input"] --> B["Text Encoder"]
        C["Speaker Embedding"] --> D["Reference Encoder/GST"]
        B --> E["Attention Mechanism"]
        D --> E
        E --> F["Decoder"]
        F --> G["Postnet"]
        G --> H["Mel Spectrogram"]
        
        subgraph "Text Encoder Components"
            I["Embedding Layer"]
            J["CBHG Module"]
            I --> J
        end
        
        subgraph "GST Components"
            K["Reference Encoder"]
            L["Style Token Layer"]
            K --> L
        end
        
        subgraph "Decoder Components"
            M["Prenet"]
            N["Attention RNN"]
            O["Decoder RNN"]
            P["Frame Projection"]
            M --> N
            N --> O
            O --> P
        end
    end
```

Sources: [models/synthesizer/hparams.py:17-42]()

### Starting the Training

To train the Tacotron-based synthesizer, run:

```
python train.py --type=synth mandarin <datasets_root>/SV2TTS/synthesizer
```

or alternatively:

```
python ./control/cli/synthesizer_train.py mandarin <datasets_root>/SV2TTS/synthesizer
```

Where `<datasets_root>/SV2TTS/synthesizer` is the path to your preprocessed data.

Sources: [README.md:120-121](), [README-CN.md:116-117]()

### Training Configuration

The synthesizer training uses a progressive training schedule defined in `models/synthesizer/hparams.py`:

```
tts_schedule = [(2,  1e-3,  10_000,  12),   # Progressive training schedule
                (2,  5e-4,  15_000,  12),   # (r, lr, step, batch_size)
                (2,  2e-4,  20_000,  12),   # 
                (2,  1e-4,  30_000,  12),   #
                (2,  5e-5,  40_000,  12),   #
                (2,  1e-5,  60_000,  12),   #
                (2,  5e-6, 160_000,  12),   # r = reduction factor (# of mel frames
                (2,  3e-6, 320_000,  12),   #     synthesized for each decoder iteration)
                (2,  1e-6, 640_000,  12)]   # lr = learning rate
```

This schedule progressively reduces the learning rate as training progresses, allowing for fine-tuning of the model.

Sources: [models/synthesizer/hparams.py:34-42]()

### Adjusting Batch Size for Memory Constraints

If you encounter out-of-memory errors, you can reduce the batch size in the training schedule:

```
tts_schedule = [(2,  1e-3,  10_000,  8),   # Reduced batch size from 12 to 8
                (2,  5e-4,  15_000,  8),   
                ...
```

Sources: [README.md:196-202](), [README-CN.md:222-236]()

## Training the VITS Synthesizer

MockingBird also supports training a VITS (Variational Inference with adversarial learning for end-to-end Text-To-Speech) model as an alternative synthesizer.

### VITS Architecture Overview

```mermaid
flowchart TB
    subgraph "VITS Synthesizer"
        direction TB
        A["Text Input"] --> B["Text Encoder"]
        C["Speaker Embedding"] --> B
        D["Emotion Embedding"] --> B
        B --> E["Prior Distribution"]
        F["Audio Input"] --> G["Posterior Encoder"]
        G --> H["Flow"]
        H --> I["Duration Predictor"]
        E --> I
        I --> J["Attention"]
        J --> K["Generator Network"]
        K --> L["Audio Output"]
        
        subgraph "Adversarial Training"
            M["Multi-Period Discriminator"]
            L --> M
            M --> N["Adversarial Loss"]
        end
    end
```

Sources: [models/synthesizer/models/vits.py:389-527]()

### Starting VITS Training

To train the VITS synthesizer, use:

```
python new_train()
```

This function is defined in `models/synthesizer/train_vits.py` and handles the VITS training process.

Sources: [models/synthesizer/train_vits.py:34-65]()

### VITS Training Parameters

The VITS model uses several components that are trained jointly:

1. **Text Encoder**: Converts text into hidden representations
2. **Posterior Encoder**: Encodes mel spectrograms into latent representations
3. **Flow**: Transforms between prior and posterior distributions
4. **Duration Predictor**: Predicts the duration of each phoneme
5. **Generator**: Generates waveforms from the latent representations
6. **Discriminator**: Provides adversarial feedback for generator training

The training process uses a combination of reconstruction loss, KL divergence loss, duration loss, feature matching loss, and adversarial loss.

Sources: [models/synthesizer/train_vits.py:210-318]()

## Monitoring Training Progress

During training, it's important to monitor key indicators to gauge progress and identify potential issues.

### Key Training Indicators

1. **Attention alignments**: The alignment between text inputs and mel spectrogram outputs should show a clear diagonal pattern. This indicates that the model is learning proper timing.

2. **Loss values**: The total loss should gradually decrease throughout training.

```mermaid
flowchart LR
    subgraph "Training Progress Indicators"
        direction LR
        A["Current Step"] --> B["Loss Values"]
        A --> C["Attention Alignments"]
        A --> D["Generated Samples"]
        
        B --> E["Evaluate Progress"]
        C --> E
        D --> E
        
        E -- "Satisfactory" --> F["Stop Training"]
        E -- "Unsatisfactory" --> G["Continue Training"]
    end
```

Sources: [README.md:248-251](), [README-CN.md:280-284]()

### Example of Good Attention Alignment

A well-trained synthesizer will show a clear diagonal pattern in the attention alignment plot, indicating that the model has learned to properly align text with audio features. Training should be continued until this pattern emerges, typically after 15,000-20,000 steps.

### Loss Metrics

For the Tacotron-based synthesizer, the key loss metrics to monitor are:
- Mel reconstruction loss
- Gate loss (for stop token prediction)

For the VITS synthesizer, the loss components include:
- Generator loss
- Discriminator loss
- Feature matching loss
- Mel reconstruction loss
- Duration loss
- KL divergence loss

Sources: [models/synthesizer/train_vits.py:284-297]()

## When to Stop Training

Training should continue until:

1. Clear attention alignments are visible (typically after 15,000-20,000 steps)
2. Loss values have stabilized at a sufficiently low level

Based on community experience, attention patterns typically emerge around 18,000 steps, and loss values become acceptable (below 0.4) after approximately 50,000 steps. However, these values can vary depending on your dataset and computing resources.

Sources: [README.md:248-251](), [README-CN.md:280-284]()

## Using the Trained Synthesizer

Once trained, the synthesizer model will be saved in the `synthesizer/saved_models/` directory. This model can then be used with the encoder and vocoder for the complete voice cloning pipeline.

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        direction LR
        A["Reference Audio"] --> B["Encoder"]
        B --> C["Speaker Embedding"]
        D["Text Input"] --> E["Synthesizer"]
        C --> E
        E --> F["Mel Spectrogram"]
        F --> G["Vocoder"]
        G --> H["Generated Speech"]
    end
```

To use your trained synthesizer for inference, you can use the demo toolbox or the command-line interface:

```
python demo_toolbox.py -d <datasets_root>
```

or

```
python gen_voice.py <text_file.txt> your_wav_file.wav
```

Sources: [gen_voice.py:52-96]()

## Troubleshooting

### Memory Issues

If you encounter out-of-memory errors during training:

1. Reduce the batch size in `synthesizer/hparams.py`:
   ```
   tts_schedule = [(2, 1e-3, 10_000, 8), ...]  # Reduced from 12 to 8
   ```

2. For preprocessing with limited memory:
   ```
   synthesis_batch_size = 8  # Reduced from 16
   ```

Sources: [README.md:196-202](), [README-CN.md:222-236]()

### Size Mismatch Errors

If you encounter errors like:
```
RuntimeError: Error(s) in loading state_dict for Tacotron: size mismatch for encoder.embedding.weight
```

This typically indicates incompatibility between the model architecture and the saved checkpoint. This can happen when pretrained models were trained with a different set of symbols than your current configuration.

Sources: [README.md:238-239](), [README-CN.md:271-272]()

## Practical Tips

1. **Dataset quality**: Clean, consistent audio data yields better results. Use datasets with professional recordings if possible.

2. **Training time**: Full training can take several days to weeks depending on your hardware and dataset size.

3. **GPU requirements**: Training works best with at least 8GB of VRAM. For lower VRAM, reduce batch sizes as described above.

4. **Checkpointing**: Models are saved periodically during training, allowing you to resume from a checkpoint if needed.

5. **Validation**: Listen to generated samples periodically to assess model quality beyond just looking at loss values.

The synthesizer is the most computationally intensive component to train in the MockingBird system. With proper configuration and patience, you can achieve high-quality results that capture both linguistic content and speaker characteristics.

---

# Page: Training the Vocoder

# Training the Vocoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/cli/vocoder_train.py
- env.yml
- gen_voice.py
- models/encoder/audio.py
- models/encoder/visualizations.py
- models/ppg_extractor/log_mel.py
- models/synthesizer/audio.py

</details>



This document provides detailed instructions for training the vocoder component in the MockingBird voice cloning system. The vocoder is responsible for converting mel spectrograms into audio waveforms, representing the final stage in the text-to-speech synthesis pipeline. For information about the overall architecture, see [System Architecture](#1.1); for details about the vocoder component itself, see [Vocoder](#2.3).

## 1. Overview of Vocoder Training

The vocoder training process transforms a collection of mel spectrograms (typically generated from a trained synthesizer) into corresponding high-quality audio waveforms. MockingBird supports three different vocoder architectures, each with different characteristics:

- **WaveRNN**: A recurrent neural network-based vocoder that offers a balance between quality and efficiency
- **HiFi-GAN**: A GAN-based vocoder that provides high-quality audio with faster generation
- **Fre-GAN**: A frequency-consistent GAN vocoder that offers improved audio fidelity

Training a custom vocoder allows you to optimize it for your specific datasets and voice characteristics. However, the pre-trained vocoders often perform well for many use cases.

```mermaid
flowchart TB
    subgraph "Vocoder Training Pipeline"
        direction TB
        A["Preprocessed Audio"] --> B["Mel Spectrograms"]
        B --> C["Vocoder Training"]
        C --> D["Trained Vocoder Model"]
        D --> E["Audio Waveform Generation"]
    end

    subgraph "Available Vocoder Types"
        F["WaveRNN"] -.-> C
        G["HiFi-GAN"] -.-> C
        H["Fre-GAN"] -.-> C
    end
```

Sources: [README.md:134-146](), [README-CN.md:132-147]()

## 2. Data Preparation

Before training the vocoder, you need to prepare the appropriate data. This involves converting the audio samples into mel spectrograms that match the format expected by the vocoder training process.

### 2.1 Data Preprocessing

The vocoder training requires preprocessed mel spectrograms that are typically derived from the synthesizer model. To prepare this data, use the `vocoder_preprocess.py` script:

```
python vocoder_preprocess.py <datasets_root> -m <synthesizer_model_path>
```

Where:
- `<datasets_root>` is the root directory containing your datasets
- `<synthesizer_model_path>` is the path to a trained synthesizer model (e.g., *synthesizer/saved_models/mandarin.pt*)

This script will extract mel spectrograms from the audio files in your dataset and process them according to the parameters in the synthesizer's hyperparameters.

```mermaid
flowchart TD
    A["Raw Audio Dataset"] --> B["vocoder_preprocess.py"]
    B --> C["Extract Mel Spectrograms"]
    D["Trained Synthesizer Model"] --> B
    C --> E["Processed Dataset for Vocoder Training"]
    
    subgraph "Audio Processing"
        F["librosa.load"] --> G["melspectrogram()"]
        G --> H["Normalize"]
    end
    
    E --> I["SV2TTS/vocoder directory"]
```

Sources: [README.md:137-139](), [README-CN.md:133-135](), [models/synthesizer/audio.py:59-65]()

### 2.2 Memory Considerations During Preprocessing

If you encounter memory issues during preprocessing, you can adjust the batch size in the synthesizer hyperparameters file:

```
### Data Preprocessing
max_mel_frames = 900,
rescale = True,
rescaling_max = 0.9,
synthesis_batch_size = 16,  # Reduce this value to 8 or lower if needed
```

This adjustment will reduce the memory requirements during preprocessing, but will make the process slower.

Sources: [README.md:205-219](), [README-CN.md:238-252]()

## 3. Training the WaveRNN Vocoder

WaveRNN is the default vocoder in MockingBird. It's a recurrent neural network that predicts audio samples autoregressively, providing a good balance between quality and training speed.

### 3.1 WaveRNN Training Command

To train the WaveRNN vocoder, use the following command:

```
python vocoder_train.py <trainid> <datasets_root>
```

Where:
- `<trainid>` is an identifier for this training run, which will be used to name the saved models
- `<datasets_root>` is the root directory containing your datasets

The command will resume training from a previous checkpoint if one exists with the same train ID.

```mermaid
flowchart LR
    A["Python vocoder_train.py"] --> B["Parse Arguments"]
    B --> C["Set Paths"]
    C --> D{{"Vocoder Type?"}}
    D -->|"'wavernn' (default)"| E["train()"]
    E --> F["WaveRNN Training"]
    F --> G["Save Model"]

    subgraph "WaveRNN Training Details"
        H["Load Dataset"] --> I["Create Model"]
        I --> J["Train Loop"]
        J --> K["Generate Samples"]
        K --> J
    end
```

Sources: [control/cli/vocoder_train.py:64-68]()

### 3.2 WaveRNN Training Parameters

You can adjust the WaveRNN training parameters in `vocoder/wavernn/hparams.py`. The most important parameters include:

```
# Training
voc_batch_size = 100  # Reduce to 6-32 if you have limited GPU memory
voc_lr = 1e-4         # Learning rate
voc_gen_at_checkpoint = 5  # Number of samples to generate at each checkpoint
voc_pad = 2
```

Reducing the batch size will reduce memory requirements but may slow down training and potentially affect convergence.

Sources: [README.md:222-236](), [README-CN.md:254-268]()

## 4. Training the HiFi-GAN Vocoder

HiFi-GAN is a generative adversarial network-based vocoder that can produce high-quality audio more efficiently than WaveRNN during inference.

### 4.1 HiFi-GAN Training Command

To train the HiFi-GAN vocoder, use the following command:

```
python vocoder_train.py <trainid> <datasets_root> hifigan
```

This specifies "hifigan" as the vocoder type, which triggers the appropriate training procedure.

```mermaid
flowchart LR
    A["Python vocoder_train.py"] --> B["Parse Arguments"]
    B --> C["Set Paths"]
    C --> D{{"Vocoder Type?"}}
    D -->|"'hifigan'"| E["Load Config"]
    E --> F["Check GPU Count"]
    F -->|"Single GPU"| G["train_hifigan(0, args, h)"]
    F -->|"Multiple GPUs"| H["mp.spawn(train_hifigan)"]
    
    G --> I["HiFi-GAN Training"]
    H --> I
    I --> J["Save Model"]
```

Sources: [control/cli/vocoder_train.py:69-79]()

### 4.2 HiFi-GAN Configuration

HiFi-GAN training uses a configuration file (default: `vocoder/hifigan/config_16k_.json`) which contains various hyperparameters:

- Learning rates for generator and discriminator
- Batch size and sequence length
- Network architecture parameters
- Training schedule and optimization parameters

If you have multiple GPUs, HiFi-GAN training can utilize them by setting the `num_gpus` parameter in the config file.

Sources: [README-CN.md:145-148](), [control/cli/vocoder_train.py:73-77]()

## 5. Training the Fre-GAN Vocoder

Fre-GAN is an advanced frequency-consistent GAN vocoder that aims to improve the frequency consistency of generated audio.

### 5.1 Fre-GAN Training Command

To train the Fre-GAN vocoder, use the following command:

```
python vocoder_train.py <trainid> <datasets_root> --config config.json fregan
```

The `--config` flag specifies a configuration file for the Fre-GAN training.

```mermaid
flowchart LR
    A["Python vocoder_train.py"] --> B["Parse Arguments"]
    B --> C["Set Paths"]
    C --> D{{"Vocoder Type?"}}
    D -->|"'fregan'"| E["Load fregan/config.json"]
    E --> F["Check GPU Count"]
    F -->|"Single GPU"| G["train_fregan(0, args, h)"]
    F -->|"Multiple GPUs"| H["mp.spawn(train_fregan)"]
    
    G --> I["Fre-GAN Training"]
    H --> I
    I --> J["Save Model"]
```

Sources: [README-CN.md:146-147](), [control/cli/vocoder_train.py:80-90]()

### 5.2 Multi-GPU Training

Both HiFi-GAN and Fre-GAN support multi-GPU training through PyTorch's distributed training functionality:

```python
if h.num_gpus > 1:
    h.num_gpus = torch.cuda.device_count()
    h.batch_size = int(h.batch_size / h.num_gpus)
    print('Batch size per GPU :', h.batch_size)
    mp.spawn(train_fregan, nprocs=h.num_gpus, args=(args, h,))
else:
    train_fregan(0, args, h)
```

This distributes the workload across available GPUs, with each GPU processing a portion of the batch.

Sources: [control/cli/vocoder_train.py:84-90]()

## 6. Training Monitoring and Management

### 6.1 Saving and Checkpointing

Models are saved regularly during training according to the `--save_every` and `--backup_every` parameters:

```
--save_every 1000     # Save model every 1000 steps
--backup_every 25000  # Create a backup copy every 25000 steps
```

These parameters can be adjusted based on your preferences.

### 6.2 Where Models Are Saved

By default, trained models are saved to `vocoder/saved_models/`:

```
-m --models_dir vocoder/saved_models/  # Directory to save models
```

You can specify a different directory using the `-m` or `--models_dir` flag.

### 6.3 Sample Generation During Training

During training, the system periodically generates audio samples to help you monitor the quality of the vocoder. For WaveRNN, this is controlled by the `voc_gen_at_checkpoint` parameter, which determines how many samples to generate at each checkpoint.

## 7. Integrating the Trained Vocoder

After training a vocoder, you can use it in the voice cloning pipeline by loading it during inference. The following code from `gen_voice.py` demonstrates how a vocoder is integrated:

```python
vocoder = gan_vocoder
# ...
vocoder.load_model(voc_model_fpath)
# ...
generated_wav, output_sample_rate = vocoder.infer_waveform(spec)
```

When using your newly trained vocoder, replace the vocoder path in your inference code with the path to your trained model.

```mermaid
flowchart TB
    subgraph "Voice Cloning Pipeline"
        A["Text Input"] --> B["Encoder"]
        C["Reference Audio"] --> B
        B --> D["Speaker Embedding"]
        A --> E["Synthesizer"]
        D --> E
        E --> F["Mel Spectrogram"]
        F --> G["Trained Vocoder"]
        G --> H["Final Audio Output"]
    end
    
    subgraph "Vocoder Selection"
        I["WaveRNN Model"] -.-> G
        J["HiFi-GAN Model"] -.-> G
        K["Fre-GAN Model"] -.-> G
    end
```

Sources: [gen_voice.py:13-14](), [gen_voice.py:71](), [gen_voice.py:27]()

## 8. Troubleshooting

### 8.1 Memory Issues

If you encounter out-of-memory errors during training, try the following:

1. Reduce the batch size:
   - For WaveRNN: Modify `voc_batch_size` in `vocoder/wavernn/hparams.py`
   - For HiFi-GAN or Fre-GAN: Modify `batch_size` in their respective config files

2. Use a smaller model size or reduce the complexity of the model architecture

3. Use gradient accumulation (if supported by the implementation)

Sources: [README.md:222-236](), [README-CN.md:254-268]()

### 8.2 Training Stability

GAN-based vocoders (HiFi-GAN and Fre-GAN) can be unstable during training. If you encounter issues:

1. Try adjusting the learning rates for the generator and discriminator
2. Implement learning rate scheduling
3. Use different GAN training techniques like gradient penalty or spectral normalization

## 9. Conclusion

Training a custom vocoder for your voice cloning system can improve the quality and characteristics of the generated speech. While the pre-trained vocoders provided with MockingBird work well for many use cases, custom vocoders can better capture the specific acoustic properties of your dataset.

Choose between WaveRNN, HiFi-GAN, and Fre-GAN based on your requirements:
- WaveRNN: Good balance between quality and training simplicity
- HiFi-GAN: Higher quality and faster inference, but more complex training
- Fre-GAN: State-of-the-art quality with frequency consistency, but most complex training

Training times will vary depending on your hardware, dataset size, and chosen vocoder type, but expect anywhere from several hours to multiple days for a fully trained model.

---

# Page: VITS Training

# VITS Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .vscode/launch.json
- models/synthesizer/hparams.py
- models/synthesizer/models/vits.py
- models/synthesizer/train_vits.py
- models/synthesizer/vits_dataset.py
- utils/audio_utils.py
- vits.ipynb

</details>



This document provides a detailed technical explanation of the VITS (Variational Inference with adversarial learning for end-to-end Text-To-Speech) training process in the MockingBird voice cloning system. VITS is an advanced end-to-end text-to-speech model that combines variational inference with adversarial learning to generate high-quality speech. For information about training other components like the encoder or traditional synthesizers, see [Training the Encoder](#4.1) and [Training the Synthesizer](#4.2).

## VITS Architecture Overview

VITS integrates several key components to perform end-to-end text-to-speech synthesis with fine-grained control over speech characteristics.

```mermaid
flowchart TD
    subgraph "VITS Model Architecture"
        Text["Text Input"] --> TextEnc["TextEncoder"]
        Emo["Emotion Embedding"] --> TextEnc
        
        TextEnc --> MP["Prior Distribution (m_p, logs_p)"]
        TextEnc --> DP["Duration Predictor"]
        
        Audio["Audio Input"] --> PosteriorEnc["PosteriorEncoder"]
        PosteriorEnc --> ZMQ["Posterior Distribution (m_q, logs_q)"]
        
        ZMQ --> Z["Latent Z"]
        Z --> Flow["Flow Network"]
        Flow --> ZP["Prior Z_p"]
        
        DP --> Attn["Attention/Alignment"]
        MP --> Attn
        ZP --> Attn
        
        Attn --> Dec["Generator/Decoder"]
        
        Dec --> Output["Generated Audio"]
        
        Spk["Speaker Embedding"] --> PosteriorEnc
        Spk --> DP
        Spk --> Flow
        Spk --> Dec
    end
```

Sources: [models/synthesizer/models/vits.py:389-528]()

## Data Preparation and Preprocessing

Before training the VITS model, audio data must be preprocessed to extract necessary features.

```mermaid
flowchart LR
    subgraph "VITS Data Preprocessing"
        Audio["Raw Audio Files"] --> AudioPrep["Audio Preprocessing"]
        AudioPrep --> Spec["Extract Spectrograms"]
        AudioPrep --> Emo["Extract Emotion Embeddings"]
        
        Text["Text Transcripts"] --> TextPrep["Text Processing"]
        TextPrep --> Seq["Text to Sequence Conversion"]
        
        Spec --> Dataset["VitsDataset"]
        Emo --> Dataset
        Seq --> Dataset
        SpkID["Speaker IDs"] --> Dataset
        
        Dataset --> Collate["VitsDatasetCollate"]
        Collate --> Batch["Batched Data for Training"]
    end
```

Sources: [models/synthesizer/vits_dataset.py:14-103](), [vits.ipynb:147-195]()

The preprocessing pipeline:

1. **Audio processing**: Audio files are converted to spectrograms
2. **Emotion extraction**: Emotion embeddings are extracted from audio files
3. **Text processing**: Text is converted to sequence IDs
4. **Dataset creation**: All components are organized into a dataset

Key implementation details:

```python
# Data loading and preprocessing in VitsDataset
def get_audio_text_speaker_pair(self, audio_metadata):
    wav_fpath, text, sid = audio_metadata[0], audio_metadata[5], audio_metadata[6]
    text = self.get_text(text)
    spec, wav = self.get_audio(f'{self.datasets_root}{os.sep}audio{os.sep}{wav_fpath}')
    sid = self.get_sid(sid)
    emo = torch.FloatTensor(np.load(f'{self.datasets_root}{os.sep}emo{os.sep}{wav_fpath.replace("audio", "emo")}'))
    return (text, spec, wav, sid, emo)
```

Sources: [models/synthesizer/vits_dataset.py:62-70]()

## Training Configuration

VITS training requires careful configuration of hyperparameters and model settings.

```mermaid
flowchart TD
    subgraph "VITS Training Configuration"
        HP["Hyperparameters"] --> DataConf["Data Configuration"]
        HP --> ModelConf["Model Configuration"]
        HP --> TrainConf["Training Configuration"]
        
        DataConf --> Datasets["Training/Validation Files"]
        DataConf --> AudioParams["Audio Parameters"]
        DataConf --> TextParams["Text Parameters"]
        
        ModelConf --> Architecture["Model Architecture"]
        ModelConf --> Dimensions["Hidden Dimensions"]
        ModelConf --> Components["Component Settings"]
        
        TrainConf --> Optimizer["Optimizer Settings"]
        TrainConf --> Scheduler["Learning Rate Schedule"]
        TrainConf --> Training["Training Parameters"]
    end
```

Sources: [models/synthesizer/hparams.py:1-78](), [vits.ipynb:213-231]()

Key configuration parameters include:

| Category | Parameters | Purpose |
|----------|------------|---------|
| Audio | `sample_rate`, `n_fft`, `hop_size`, `win_size` | Control audio processing and feature extraction |
| Model | `filter_channels`, `hidden_channels`, `kernel_size` | Define the model architecture |
| Training | `batch_size`, `learning_rate`, `fp16_run` | Control the training process |
| Data | `training_files`, `validation_files`, `text_cleaners` | Define data locations and processing |

Sources: [models/synthesizer/train_vits.py:133-197]()

## Training Process

The VITS training process involves multiple components training simultaneously with different loss functions.

```mermaid
sequenceDiagram
    participant Trainer as "train_and_evaluate()"
    participant Model as "VITS Model"
    participant Optim as "Optimizers"
    participant Data as "DataLoader"
    
    Trainer->>Data: Get batch (text, spec, audio, speaker_id, emotion)
    Data-->>Trainer: Return batch data
    
    Trainer->>Model: Forward pass
    Model-->>Trainer: Return output, durations, attention, etc.
    
    Trainer->>Trainer: Calculate discriminator loss
    Trainer->>Optim: Update discriminator
    
    Trainer->>Model: Forward pass for generator
    Model-->>Trainer: Return discriminator outputs
    
    Trainer->>Trainer: Calculate generator losses (mel, duration, KL, adversarial)
    Trainer->>Optim: Update generator
    
    Trainer->>Trainer: Log metrics and save checkpoints
```

Sources: [models/synthesizer/train_vits.py:210-318]()

### Training Workflow

The training procedure follows these steps:

1. **Data preparation**: Batches are loaded with text, spectrograms, audio, speaker IDs, and emotion embeddings
2. **Forward pass**: The model processes inputs and produces outputs
3. **Discriminator update**: Calculate discriminator loss and update parameters
4. **Generator update**: Calculate multiple loss components and update generator parameters
5. **Logging and evaluation**: Periodically log metrics and evaluate model performance

Sources: [models/synthesizer/train_vits.py:107-209]()

### Loss Functions

VITS training uses multiple loss functions:

| Loss Component | Purpose |
|----------------|---------|
| Duration Loss | Penalizes inaccurate duration prediction |
| Mel Loss | Ensures spectral similarity between generated and ground truth audio |
| KL Loss | Regulates the posterior-prior distribution match |
| Feature Loss | Enforces feature similarity through discriminator features |
| Generator Loss | Adversarial loss from discriminator outputs |
| Discriminator Loss | Ensures the discriminator can distinguish real from generated audio |

Sources: [models/synthesizer/train_vits.py:255-276]()

## Multi-GPU Training

VITS training supports distributed training across multiple GPUs for faster processing.

```mermaid
flowchart LR
    subgraph "Multi-GPU Training Process"
        Init["Initialize Process Group"] --> DP["DistributedDataParallel"]
        DP --> Split["Split Data Across GPUs"]
        Split --> Train["Train in Parallel"]
        Train --> Sync["Synchronize Gradients"]
        Sync --> Update["Update Model"]
    end
```

Sources: [models/synthesizer/train_vits.py:126-197]()

The distributed training implementation:

1. Initializes process groups for communication between GPUs
2. Wraps models in DistributedDataParallel
3. Uses DistributedBucketSampler for efficient batch creation
4. Synchronizes gradients across GPUs

Sources: [models/synthesizer/vits_dataset.py:166-262]()

## Inference with Trained Models

After training, the VITS model can be used for text-to-speech synthesis.

```mermaid
flowchart TD
    subgraph "VITS Inference Process"
        Text["Text Input"] --> TextEnc["Text Encoding"]
        Emo["Emotion Embedding"] --> TextEnc
        Spk["Speaker ID"] --> SpkEmb["Speaker Embedding"]
        
        TextEnc --> Prior["Prior Distribution"]
        TextEnc --> DP["Duration Prediction"]
        
        DP --> Alignment["Generate Alignment Path"]
        Prior --> Project["Project Prior"]
        Alignment --> Project
        
        Project --> Sample["Sample Latent Z"]
        Sample --> Flow["Flow (Reverse)"]
        
        Flow --> Dec["Generator/Decoder"]
        SpkEmb --> Dec
        
        Dec --> Out["Generated Audio"]
    end
```

Sources: [models/synthesizer/models/vits.py:498-527](), [vits.ipynb:44-72]()

### Inference Example

The inference process accepts:
- Text input converted to sequences
- Speaker ID for voice characteristics
- Emotion embedding for emotional tone
- Noise scales for controlling variability

And produces synthesized speech with the desired characteristics.

Sources: [vits.ipynb:84-139]()

## Training Script Execution

To train a VITS model, the training script can be executed:

```python
# Example from vits.ipynb
from models.synthesizer.train_vits import run
from pathlib import Path
from utils.hparams import HParams
import torch.multiprocessing as mp

datasets_root = Path("../audiodata/SV2TTS/synthesizer")
hparams = HParams(
  model_dir = "data/ckpt/synthesizer/vits",
)
hparams.loadJson(Path(hparams.model_dir).joinpath("config.json"))
hparams.data["training_files"] = str(datasets_root.joinpath("train.txt"))
hparams.data["validation_files"] = str(datasets_root.joinpath("train.txt"))
hparams.data["datasets_root"] = str(datasets_root)

n_gpus = torch.cuda.device_count()
mp.spawn(run, nprocs=n_gpus, args=(n_gpus, hparams))
```

Sources: [vits.ipynb:212-231](), [.vscode/launch.json:68-75]()

Alternatively, you can use the command line:

```
python train.py --type vits
```

Sources: [.vscode/launch.json:68-75]()

## Training Monitoring and Visualization

During training, metrics and visualizations are logged to help monitor progress.

```mermaid
flowchart TD
    subgraph "Training Monitoring"
        Train["Training Loop"] --> Log["Log Metrics"]
        Log --> Scalar["Scalar Metrics"]
        Log --> Specs["Spectrogram Visualizations"]
        Log --> Audio["Audio Samples"]
        
        Scalar --> TBoard["TensorBoard"]
        Specs --> TBoard
        Audio --> TBoard
        
        TBoard --> Monitor["Monitor Progress"]
    end
```

Sources: [models/synthesizer/train_vits.py:384-392]()

The following are monitored:
- Loss values (generator, discriminator, mel, duration, KL divergence)
- Gradient norms
- Learning rates
- Generated and ground truth spectrograms
- Audio samples

These visualizations help in detecting issues during training and evaluating model quality.

Sources: [models/synthesizer/train_vits.py:292-310]()

## Checkpoint Management

VITS training includes checkpoint saving and loading for resuming training or inference.

```mermaid
flowchart LR
    subgraph "Checkpoint Management"
        Train["Training Loop"] --> Save["Save Checkpoint"]
        Save --> Disk["Model G_*.pth, D_*.pth"]
        
        Start["Training Start"] --> Check["Check Existing Checkpoints"]
        Check --> |"Exists"| Load["Load Checkpoint"]
        Check --> |"None"| Init["Initialize New"]
        
        Load --> Resume["Resume Training"]
        Init --> Begin["Begin Training"]
    end
```

Sources: [models/synthesizer/train_vits.py:68-104](), [models/synthesizer/train_vits.py:313-317]()

Checkpoints include:
- Model state dictionaries
- Optimizer states
- Learning rates
- Iteration counters

This allows for seamless training resumption and model versioning.

Sources: [models/synthesizer/train_vits.py:107-117]()

## Conclusion

VITS training in MockingBird combines advanced techniques from variational inference and adversarial learning to produce high-quality speech synthesis. The end-to-end approach allows for training directly from text and audio pairs, while the modular architecture provides flexibility for different voice characteristics and emotional tones.

The training process involves multiple loss components, distributed training support, and comprehensive monitoring to ensure optimal results. After training, the model can be used for high-quality text-to-speech synthesis with control over speaker identity and emotional expression.

---

# Page: Voice Generation

# Voice Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/cli/train_ppg2mel.py
- gen_voice.py
- models/vocoder/hifigan/models.py
- run.py
- train.py
- utils/util.py

</details>



This page documents the voice generation capabilities of the MockingBird system, explaining how it transforms inputs (text or source audio) into target voice outputs. The system supports two main voice generation approaches: Text-to-Speech (TTS) using a reference voice and Voice Conversion (VC) between different speakers. For information about training the underlying models, see [Model Training](#4).

## Voice Generation Overview

MockingBird's voice generation functionality leverages the three core components of the system - encoder, synthesizer, and vocoder - to produce speech in a target voice. The two primary voice generation capabilities are:

1. **Text-to-Speech (TTS)**: Converts text input to speech using a reference voice's characteristics
2. **Voice Conversion (VC)**: Transforms speech from one speaker to sound like another speaker

```mermaid
flowchart LR
    subgraph "Voice Generation Capabilities"
        subgraph "Text-to-Speech"
            txt["Text Input"] --> tts_process["TTS Process"]
            ref_audio1["Reference Audio"] --> tts_process
            tts_process --> tts_output["Generated Speech in Reference Voice"]
        end
        
        subgraph "Voice Conversion"
            src_audio["Source Speaker Audio"] --> vc_process["VC Process"]
            ref_audio2["Target Speaker Audio"] --> vc_process
            vc_process --> vc_output["Source Speech in Target Voice"]
        end
    end
```

Sources: [README.md:147-158](), [README-CN.md:149-163](), [README-CN.md:163-191]()

## Voice Generation Pipeline

The voice generation process follows different pipelines depending on whether you're performing Text-to-Speech or Voice Conversion.

### Text-to-Speech Pipeline

For Text-to-Speech, the system uses the following pipeline:

```mermaid
sequenceDiagram
    participant User
    participant GenVoice as "gen_voice.py"
    participant Encoder as "Encoder (speaker embedding)"
    participant Synthesizer as "Synthesizer (mel spectrogram)"
    participant Vocoder as "Vocoder (waveform)"
    
    User->>GenVoice: Input text and reference audio
    GenVoice->>Encoder: Load reference audio
    Encoder->>GenVoice: Extract speaker embedding
    GenVoice->>GenVoice: Preprocess/split text
    loop For each text segment
        GenVoice->>Synthesizer: Generate mel spectrogram from text + embedding
        Synthesizer->>GenVoice: Return mel spectrogram
        GenVoice->>Vocoder: Convert spectrogram to waveform
        Vocoder->>GenVoice: Return audio waveform
    end
    GenVoice->>User: Output generated audio file
```

The key files and components involved in this pipeline are:
- `gen_voice.py`: Main script that orchestrates the TTS process
- Encoder module: Extracts speaker embeddings from reference audio
- Synthesizer module: Generates mel spectrograms from text and speaker embeddings
- Vocoder module: Converts mel spectrograms to audio waveforms

Sources: [gen_voice.py:1-119]()

### Voice Conversion Pipeline

For Voice Conversion, the system uses a different pipeline based on Phonetic PosteriorGrams (PPG):

```mermaid
sequenceDiagram
    participant User
    participant Run as "run.py"
    participant PPGExtractor as "PPG Extractor"
    participant F0Converter as "F0 Converter"
    participant PPG2Mel as "PPG2Mel Model"
    participant Vocoder as "HiFi-GAN Vocoder"
    
    User->>Run: Input source and reference audio
    Run->>Run: Load pretrained models
    Run->>PPGExtractor: Extract phonetic features from source
    PPGExtractor->>Run: Return PPG features
    Run->>F0Converter: Convert F0 from source to target range
    F0Converter->>Run: Return converted F0 values
    Run->>Run: Get speaker embedding from reference
    Run->>PPG2Mel: Generate mel with PPG + F0 + speaker embedding
    PPG2Mel->>Run: Return target mel spectrogram
    Run->>Vocoder: Convert spectrogram to waveform
    Vocoder->>Run: Return converted audio
    Run->>User: Output voice-converted audio file
```

The Voice Conversion pipeline uses:
- PPG extractor: Extracts phonetic content from source speech
- Speaker encoder: Gets target speaker embedding from reference audio
- F0 conversion: Adjusts pitch characteristics from source to target
- PPG2Mel model: Generates target mel spectrogram
- Vocoder: Converts mel spectrograms to audio waveforms

Sources: [README-CN.md:163-171](), [run.py:1-142]()

## Text-to-Speech Implementation Details

The Text-to-Speech functionality is primarily implemented in `gen_voice.py`, which provides a command-line interface for generating speech from text files.

### TTS Data Flow

```mermaid
flowchart LR
    subgraph "TextToSpeech"
        direction LR
        TextInput["Text Input"] --> TextProcessing["Text Processing\n(Split into segments)"]
        ReferenceAudio["Reference Audio"] --> EncoderModule["Encoder Module\nembed_utterance()"]
        EncoderModule --> SpeakerEmbedding["Speaker Embedding"]
        TextProcessing --> TextSegments["Text Segments"]
        
        subgraph "For Each Segment"
            TextSegments --> SynthesizerModule["Synthesizer Module\nsynthesizer.synthesize_spectrograms()"]
            SpeakerEmbedding --> SynthesizerModule
            SynthesizerModule --> MelSpectrogram["Mel Spectrogram"]
            MelSpectrogram --> VocoderModule["Vocoder Module\nvocoder.infer_waveform()"]
            VocoderModule --> AudioWaveform["Audio Waveform"]
        end
        
        AudioWaveform --> PostProcessing["Post Processing\n(Trimming, Normalization)"]
        PostProcessing --> FinalAudio["Final Audio Output"]
    end
```

Sources: [gen_voice.py:15-49](), [gen_voice.py:52-97]()

### Key TTS Functions

The core of the TTS implementation lies in the `gen_voice.py` file, with two main functions:

1. `generate_wav()`: Orchestrates the overall TTS process
   - Loads the encoder, synthesizer, and vocoder models
   - Extracts speaker embedding from reference audio
   - Splits input text into manageable segments
   - Calls `gen_one_wav()` for each batch of text segments

2. `gen_one_wav()`: Processes a batch of text segments
   - Generates mel spectrograms using the synthesizer
   - Converts mel spectrograms to audio using the vocoder
   - Adds pauses between segments
   - Post-processes the audio (trimming silence, normalization)
   - Saves the output as a WAV file

Sources: [gen_voice.py:15-49](), [gen_voice.py:52-97]()

### TTS Configuration

The Text-to-Speech process can be customized through various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Encoder Model | Path to the encoder model | encoder/saved_models/pretrained.pt |
| Synthesizer Model | Path to the synthesizer model | synthesizer/saved_models/mandarin.pt |
| Vocoder Model | Path to the vocoder model | vocoder/saved_models/pretrained/g_hifigan.pt |
| Text Processing | Chinese number conversion using cn2an | Enabled |
| Text Segment Size | Maximum characters per segment | 1500 |
| Inter-segment Pause | Silence between segments | 0.15 seconds |

Sources: [gen_voice.py:98-118]()

## Voice Conversion Implementation

Voice Conversion uses a different approach based on Phonetic PosteriorGrams (PPG) to convert speech from one speaker to another while preserving the linguistic content.

### VC Data Flow

```mermaid
flowchart LR
    subgraph "VoiceConversion"
        direction LR
        SourceAudio["Source Audio"] --> PPGExtractor["PPG Extractor\nload_model()"]
        PPGExtractor --> PhoneticFeatures["Phonetic Features (PPG)"]
        
        SourceAudio --> F0Extraction["F0 Extraction\ncompute_f0()"]
        F0Extraction --> F0Values["F0 Values"]
        
        ReferenceAudio["Reference Audio"] --> F0Statistics["F0 Statistics\ncompute_mean_std()"]
        F0Statistics --> TargetF0Range["Target F0 Range"]
        
        F0Values --> F0Conversion["F0 Conversion\nget_converted_lf0uv()"]
        TargetF0Range --> F0Conversion
        F0Conversion --> ConvertedF0["Converted F0"]
        
        ReferenceAudio --> SpeakerEncoder["Speaker Encoder\nembed_utterance()"]
        SpeakerEncoder --> TargetEmbedding["Target Speaker Embedding"]
        
        PhoneticFeatures --> PPG2MelModel["PPG2Mel Model\ninference()"]
        ConvertedF0 --> PPG2MelModel
        TargetEmbedding --> PPG2MelModel
        PPG2MelModel --> TargetMelSpec["Target Mel Spectrogram"]
        
        TargetMelSpec --> Vocoder["HiFi-GAN Vocoder\ninfer_waveform()"]
        Vocoder --> ConvertedAudio["Converted Audio"]
    end
```

Sources: [run.py:30-95](), [README-CN.md:163-171]()

### VC Components

The Voice Conversion system consists of several specialized components:

1. **PPG Extractor**: Extracts phonetic content from source speech, independent of speaker characteristics
2. **F0 Conversion**: Transforms pitch information from source to target speaker range
3. **Speaker Encoder**: Produces embeddings that capture the target speaker's voice characteristics
4. **PPG2Mel Model**: Generates mel spectrograms using the phonetic content, converted F0, and target speaker embedding
5. **Vocoder**: Converts mel spectrograms to audio waveforms (same as in TTS)

The Voice Conversion process is implemented in the `run.py` file, which orchestrates these components to convert speech between speakers.

Sources: [run.py:20-27](), [run.py:30-95]()

### VC Configuration

Voice Conversion can be configured through various command-line arguments to `run.py`:

| Argument | Description | Required |
|----------|-------------|----------|
| --wav_dir | Directory containing source audio files | Yes |
| --ref_wav_path | Path to reference (target) speaker audio | Yes |
| --ppg2mel_model_train_config | PPG2Mel model configuration file | Yes |
| --ppg2mel_model_file | Path to PPG2Mel model checkpoint | Yes |
| --output_dir | Directory for saving converted audio | No |

Sources: [run.py:97-133]()

## User Interfaces for Voice Generation

MockingBird provides three different interfaces for voice generation:

```mermaid
flowchart TD
    subgraph "VoiceGeneration"
        User["User"] --> CommandLine["Command Line Interface\ngen_voice.py"]
        User --> WebInterface["Web Interface\nweb.py"]
        User --> Toolbox["Toolbox Interface\ndemo_toolbox.py"]
        
        CommandLine --> CoreComponents["Core Voice Generation Components"]
        WebInterface --> CoreComponents
        Toolbox --> CoreComponents
        
        CoreComponents --> Encoder["Encoder"]
        CoreComponents --> Synthesizer["Synthesizer"]
        CoreComponents --> Vocoder["Vocoder"]
        
        Encoder --> VoiceOutput["Generated Voice Output"]
        Synthesizer --> VoiceOutput
        Vocoder --> VoiceOutput
    end
```

Sources: [README.md:147-158](), [README-CN.md:149-163]()

### Command Line Interface

The simplest way to generate speech is through the command-line interface provided by `gen_voice.py`:

```
python gen_voice.py <text_file.txt> <reference_audio.wav>
```

This reads text from the specified file, uses the reference audio to capture the target voice characteristics, and generates speech output.

Sources: [README.md:156-158](), [gen_voice.py:98-118]()

### Web Interface

For a more user-friendly experience, MockingBird provides a web interface through `web.py`:

```
python web.py
```

This starts a web server (default at http://localhost:8080) where users can upload reference audio and input text to generate speech.

Sources: [README.md:149-150](), [README-CN.md:152-156]()

### Toolbox Interface

The most feature-rich interface is the Toolbox, accessed via `demo_toolbox.py`:

```
python demo_toolbox.py -d <datasets_root>
```

For Voice Conversion mode:

```
python demo_toolbox.py -vc -d <datasets_root>
```

The Toolbox provides a desktop GUI for interactive voice cloning and conversion, with various options for customizing the generation process.

Sources: [README.md:152-153](), [README-CN.md:157-159](), [README-CN.md:187-191]()

## Practical Considerations

### Performance Metrics

Voice generation in MockingBird is optimized for real-time or near-real-time performance:

1. **RTF (Real-Time Factor)**: The system measures RTF during voice conversion, with lower values indicating faster generation.
2. **Memory Usage**: Generation requires GPU memory proportional to the length of the input.
3. **Quality vs. Speed**: Different vocoder options (WaveRNN, HiFi-GAN, Fre-GAN) offer different trade-offs between quality and generation speed.

Sources: [run.py:85-94]()

### Best Practices

For optimal results with voice generation:

1. **Reference Audio Quality**: Use clear, high-quality audio samples (5-15 seconds) for reference voices.
2. **Text Preprocessing**: For Chinese text, the system automatically converts numbers to their spoken form using the cn2an library.
3. **Text Segmentation**: Long texts are automatically split into manageable segments with appropriate pauses.
4. **Model Selection**: Different pre-trained models may be better suited for different languages or accents.

Sources: [README-CN.md:155-156](), [gen_voice.py:78-92](), [gen_voice.py:108]()

---

# Page: Text-to-Speech

# Text-to-Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .vscode/launch.json
- README-CN.md
- README.md
- gen_voice.py
- models/synthesizer/vits_dataset.py
- utils/audio_utils.py
- vits.ipynb

</details>



This document describes the Text-to-Speech (TTS) capability of the MockingBird voice cloning system, which enables the generation of speech in a target speaker's voice from arbitrary text input. This page focuses specifically on the conversion process from written text to synthesized speech using a reference voice, not on voice conversion (which is covered in [Voice Conversion](#5.2)).

## Overview

MockingBird's text-to-speech functionality uses a three-component architecture to convert text into speech that mimics a reference voice:

1. The **Encoder** extracts speaker characteristics from a reference audio sample
2. The **Synthesizer** generates mel spectrograms from text and speaker embeddings
3. The **Vocoder** converts mel spectrograms into audio waveforms

This modular design allows for flexible deployment and independent optimization of each component.

```mermaid
flowchart LR
    subgraph "Text-to-Speech Pipeline"
        A["Reference Audio"] --> B["Encoder"]
        B --> C["Speaker Embedding"]
        D["Input Text"] --> E["Synthesizer"]
        C --> E
        E --> F["Mel Spectrogram"]
        F --> G["Vocoder"]
        G --> H["Generated Speech"]
    end
```

Sources: README.md:168-171, README-CN.md:198-202

## Usage Methods

The system provides three different interfaces for text-to-speech generation:

### Command Line Interface

The primary command-line tool for text-to-speech generation is `gen_voice.py`, which allows you to input text and a reference voice to generate speech.

Basic usage:
```
python gen_voice.py <text_file.txt> <reference_audio.wav>
```

The script reads text from the provided file, processes it (including converting Arabic numerals to Chinese if needed), and generates audio files that match the voice in the reference audio.

```mermaid
sequenceDiagram
    participant User
    participant GenVoice as "gen_voice.py"
    participant Encoder
    participant Synthesizer
    participant Vocoder
    
    User->>GenVoice: Provide text file and reference audio
    GenVoice->>Encoder: Load model (encoder/saved_models/pretrained.pt)
    GenVoice->>Synthesizer: Load model (synthesizer/saved_models/mandarin.pt)
    GenVoice->>Vocoder: Load model (vocoder/saved_models/g_hifigan.pt)
    GenVoice->>Encoder: Extract speaker embedding
    GenVoice->>GenVoice: Process and split text into manageable chunks
    loop For each text chunk
        GenVoice->>Synthesizer: Generate spectrograms
        GenVoice->>Vocoder: Convert spectrogram to waveform
        GenVoice->>GenVoice: Post-process audio
        GenVoice->>User: Save output WAV file
    end
```

Sources: gen_voice.py:1-118

### Web Interface

The web interface provides a browser-based method to generate speech. It can be launched using:

```
python web.py
```

This starts a web server (default: http://localhost:8080) that allows users to input text and record or upload reference audio for voice cloning.

Sources: README.md:147-149, README-CN.md:152-156

### Toolbox Interface

The demo toolbox provides a graphical interface for experimenting with voice cloning:

```
python demo_toolbox.py -d <datasets_root>
```

The toolbox allows for interactive adjustment of parameters and real-time preview of results.

Sources: README.md:151-153, README-CN.md:157-161

## Technical Implementation

### Text Processing

The text processing pipeline converts raw text into a numerical representation that the synthesizer can process:

1. For Chinese text, the system converts the input to pinyin (phonetic representation)
2. The text is cleaned according to specified cleaners
3. The text is converted to a sequence of integers using `text_to_sequence()`
4. Optionally, silence tokens (blank tokens) can be interspersed between characters

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["Convert to Pinyin (for Chinese)"]
    B --> C["Clean Text"]
    C --> D["Convert to Integer Sequence"]
    D --> E["Intersperse Blank Tokens (optional)"]
    E --> F["Final Text Tensor"]
```

Sources: vits.ipynb:44-48, models/synthesizer/vits_dataset.py:87-93

### Audio Processing and Feature Extraction

The system processes audio data in several steps:

1. Loading and normalizing WAV files
2. Computing spectrograms using Short-time Fourier Transform (STFT)
3. Converting spectrograms to mel-scale spectrograms
4. Applying dynamic range compression

```mermaid
flowchart TD
    A["Raw Audio"] --> B["Load and Normalize"]
    B --> C["Compute Spectrogram (STFT)"]
    C --> D["Convert to Mel Scale"]
    D --> E["Apply Dynamic Range Compression"]
    E --> F["Final Mel Spectrogram"]
```

Sources: utils/audio_utils.py:12-98

### Core TTS Process

The text-to-speech generation process follows these detailed steps:

1. Extract speaker embedding from reference audio using the encoder
2. Process input text into a format suitable for the synthesizer
3. Generate mel spectrograms from the text and speaker embedding
4. Convert mel spectrograms to audio using the vocoder
5. Post-process the generated audio (trim silences, normalize volume)

```mermaid
graph TD
    subgraph "Encoder"
        A["Reference Audio"] --> B["Preprocess Audio"]
        B --> C["Extract Embeddings"]
        C --> D["Speaker Embedding Vector"]
    end
    
    subgraph "Synthesizer"
        E["Text Input"] --> F["Text to Sequence"]
        F --> G["Text Tensor"]
        G --> H["Attention Mechanism"]
        D --> H
        H --> I["Generate Mel Spectrogram"]
    end
    
    subgraph "Vocoder"
        I --> J["Neural Vocoder"]
        J --> K["Generated Waveform"]
        K --> L["Post-process Audio"]
        L --> M["Final Audio Output"]
    end
```

Sources: gen_voice.py:15-49, gen_voice.py:52-97

## Emotion Control (VITS Model)

The VITS (Variational Inference with adversarial learning for end-to-end Text-To-Speech) model incorporated in MockingBird supports emotion control, allowing for more expressive speech synthesis.

```mermaid
flowchart LR
    A["Text Input"] --> B["VITS Model"]
    C["Speaker ID"] --> B
    D["Emotion Embedding"] --> B
    B --> E["Generated Speech"]
    F["Emotion Reference Audio"] -.-> G["Emotion Extractor"]
    G -.-> D
```

The emotion embedding can be extracted from reference audio samples, allowing the system to mimic not just the voice characteristics but also the emotional tone of the reference.

Sources: vits.ipynb:44-71, vits.ipynb:90-108

## Model Components and Code Structure

The Text-to-Speech functionality is implemented through several key components:

### Encoder

The encoder processes reference audio to extract speaker embeddings that capture voice characteristics.

Path: `encoder/saved_models/pretrained.pt`

### Synthesizer

The synthesizer generates mel spectrograms from text and speaker embeddings. MockingBird supports multiple synthesizer architectures:

1. **Tacotron-based synthesizer**: Traditional approach using attention mechanisms
2. **VITS synthesizer**: End-to-end model with variational inference and adversarial learning

Path: `synthesizer/saved_models/mandarin.pt`

### Vocoder

The vocoder converts mel spectrograms to audio waveforms. MockingBird supports several vocoder options:

1. **WaveRNN**: Efficient neural audio synthesis
2. **HiFi-GAN**: Generative adversarial network for high-fidelity speech synthesis
3. **Fre-GAN**: Adversarial frequency-consistent audio synthesis

Path: `vocoder/saved_models/pretrained/g_hifigan.pt`

```mermaid
graph TD
    subgraph "Code Structure"
        A["gen_voice.py"] --> B["Main TTS Interface"]
        
        C["models/encoder/*"] --> D["Speaker Embedding Extraction"]
        
        E["models/synthesizer/*"] --> F["Mel Spectrogram Generation"]
        E --> G["Text Processing"]
        E --> H["Attention Mechanisms"]
        
        I["models/vocoder/*"] --> J["Audio Waveform Generation"]
        I --> K["WaveRNN Implementation"]
        I --> L["HiFi-GAN Implementation"]
        I --> M["Fre-GAN Implementation"]
        
        N["utils/audio_utils.py"] --> O["Audio Processing Utilities"]
    end
```

Sources: gen_voice.py:1-13, gen_voice.py:110-113

## Dataset and Training

The TTS components, particularly the synthesizer, require training on speech datasets. MockingBird supports multiple Chinese speech datasets:

- aidatatang_200zh
- magicdata
- aishell3
- biaobei
- MozillaCommonVoice
- data_aishell

```mermaid
flowchart TD
    A["Dataset Acquisition"] --> B["Audio Preprocessing"]
    B --> C["Extract Mel Spectrograms"]
    B --> D["Extract Speaker Embeddings"]
    B --> E["Extract Emotion Embeddings (for VITS)"]
    
    C --> F["Create Training Metadata"]
    D --> F
    E --> F
    
    F --> G["Train Synthesizer Model"]
    
    G --> H["Trained TTS System"]
```

The `VitsDataset` class handles dataset management for the VITS model, loading and processing audio, text, and speaker/emotion embeddings.

Sources: models/synthesizer/vits_dataset.py:14-164, vits.ipynb:154-195

## Example Usage

Here's a simplified example of how to use the text-to-speech functionality:

1. Save your text in a file (e.g., `input.txt`)
2. Prepare a reference audio file with the desired voice
3. Run the generation command:

```
python gen_voice.py input.txt reference_voice.wav
```

The system will process the text, potentially splitting it into multiple chunks if it's too long, and generate WAV files with the synthesized speech.

For text with numbers, the system automatically converts Arabic numerals to Chinese numerals using the `cn2an` library to improve pronunciation.

Sources: gen_voice.py:98-118

## Limitations and Considerations

When using the text-to-speech functionality, consider the following:

1. **Language Support**: While primarily designed for Mandarin Chinese, the system can be adapted for other languages with appropriate datasets and text processing.

2. **Text Length**: Very long texts are automatically split into manageable chunks (default: 1500 characters per chunk).

3. **Audio Quality**: The quality of the generated speech depends on several factors:
   - Quality of the reference audio
   - Training of the synthesizer model
   - Choice of vocoder

4. **Computational Requirements**: High-quality speech synthesis, especially with the VITS model, can be computationally intensive.

Sources: README.md:10-19, gen_voice.py:78-96

## References and Related Papers

The text-to-speech implementation in MockingBird is based on several key research papers:

| Paper | Component | Description |
|-------|-----------|-------------|
| [1806.04558](https://arxiv.org/pdf/1806.04558.pdf) | SV2TTS | Transfer Learning from Speaker Verification to Multispeaker Text-To-Speech Synthesis |
| [1803.09017](https://arxiv.org/abs/1803.09017) | GlobalStyleToken | Style Tokens: Unsupervised Style Modeling, Control and Transfer in End-to-End Speech Synthesis |
| [1703.10135](https://arxiv.org/pdf/1703.10135.pdf) | Tacotron | Tacotron: Towards End-to-End Speech Synthesis |
| [1710.10467](https://arxiv.org/pdf/1710.10467.pdf) | GE2E | Generalized End-To-End Loss for Speaker Verification |

Sources: README.md:160-171, README-CN.md:196-204

---

# Page: Voice Conversion

# Voice Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/cli/train_ppg2mel.py
- gen_voice.py
- models/vocoder/hifigan/models.py
- run.py
- train.py
- utils/util.py

</details>



Voice Conversion (VC) in MockingBird enables the transformation of one speaker's voice to sound like another, while preserving the linguistic content of the original speech. This differs from Text-to-Speech ([Text-to-Speech](#5.1)) which generates speech from text input. The current implementation uses a PPG-based (Phonetic PosteriorGram) approach, allowing for voice transformation similar to a voice changer device.

## 1. Voice Conversion Architecture

The voice conversion system in MockingBird comprises three main components that work together to transform source speech into the target speaker's voice.

```mermaid
flowchart LR
    subgraph "Voice Conversion Pipeline"
        A["Source Speech"] --> B["PPG Extractor"]
        B --> C["Phonetic PosteriorGrams (PPG)"]
        C --> D["PPG2Mel Model"]
        E["Target Speaker Embedding"] --> D
        F["F0 Information"] --> D
        D --> G["Mel Spectrogram"]
        G --> H["Vocoder"]
        H --> I["Converted Speech"]
    end

    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
    style D fill:#f5f5f5,stroke:#333,stroke-width:2px
    style H fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [README-CN.md:164-191](), [run.py:30-94]()

### 1.1 Component Details

```mermaid
classDiagram
    class PPGExtractor {
        +extract_features(audio)
        +forward(wav_tensor, wav_lengths)
    }
    
    class PPG2Mel {
        +MelDecoderMOLv2
        +inference(ppg, logf0_uv, spembs)
    }
    
    class Vocoder {
        +HiFi-GAN
        +infer_waveform(mel_spectrogram)
    }
    
    class Speaker_Encoder {
        +embed_utterance(wav)
    }
    
    PPGExtractor --> PPG2Mel : phonetic features
    Speaker_Encoder --> PPG2Mel : speaker identity
    PPG2Mel --> Vocoder : mel spectrogram
    Vocoder --> "Converted Audio" : waveform
```

Sources: [run.py:20-27](), [run.py:67-81]()

#### 1.1.1 PPG Extractor

The PPG Extractor extracts phonetic posteriorgrams from the source speech, which represent the probability distribution over phonetic units for each speech frame. These PPGs capture the linguistic content of the speech while being relatively speaker-independent.

```mermaid
sequenceDiagram
    participant User
    participant Extractor as PPG Extractor
    participant Converter as PPG2Mel
    
    User->>Extractor: Source speech audio
    Extractor->>Extractor: Load model from ppg_extractor/saved_models
    Extractor->>Converter: Extract PPG features
    Note over Extractor,Converter: PPG features contain phonetic information<br/>but not speaker characteristics
```

Sources: [run.py:40-43](), [run.py:65-68]()

#### 1.1.2 Speaker Encoder

The Speaker Encoder extracts a fixed-length embedding vector that captures the voice characteristics of the target speaker from a reference audio.

```mermaid
sequenceDiagram
    participant User
    participant Encoder as Speaker Encoder
    
    User->>Encoder: Reference speech audio
    Encoder->>Encoder: Preprocess wav
    Encoder->>User: Speaker embedding vector
    Note over Encoder: Speaker embedding represents<br/>voice characteristics
```

Sources: [run.py:53-54]()

#### 1.1.3 PPG2Mel Model

The PPG2Mel model converts phonetic posteriorgrams to mel spectrograms by incorporating the target speaker's characteristics from the speaker embedding. It also uses F0 (fundamental frequency) information to preserve the appropriate intonation.

```mermaid
flowchart LR
    A["PPG Features"] --> C["PPG2Mel<br/>(MelDecoderMOLv2)"]
    B["Speaker Embedding"] --> C
    D["F0 Information"] --> C
    C --> E["Target Mel Spectrogram"]
```

Sources: [run.py:77-81]()

#### 1.1.4 Vocoder

The Vocoder (HiFi-GAN) converts the generated mel spectrograms into waveforms, producing the final converted speech that sounds like the target speaker.

```mermaid
flowchart LR
    A["Mel Spectrogram"] --> B["HiFi-GAN Vocoder"]
    B --> C["Audio Waveform"]
```

Sources: [run.py:90-91](), [models/vocoder/hifigan/models.py:93-162]()

## 2. Using Voice Conversion

### 2.1 Required Models

To use the voice conversion functionality, you need three pre-trained models:

| Model | Description | Default Location |
|-------|-------------|------------------|
| PPG Extractor | Extracts phonetic features | ppg_extractor/saved_models/24epoch.pt |
| PPG2Mel | Converts PPG to mel spectrograms | ppg2mel/saved_models/[model_name] |
| Vocoder | Converts mel to audio | vocoder/saved_models/24k/g_02830000.pt |
| Speaker Encoder | Extracts speaker identity | encoder/saved_models/pretrained_bak_5805000.pt |

Sources: [README-CN.md:166-171](), [run.py:40-46](), [run.py:53]()

### 2.2 Using the Toolbox Interface

The easiest way to use voice conversion is through the toolbox interface, which provides a graphical user interface for voice conversion:

```mermaid
flowchart TD
    A["Run: python demo_toolbox.py -vc -d <datasets_root>"] --> B["Toolbox Interface"]
    B --> C["Select Source Audio"]
    B --> D["Select Target Reference Audio"]
    B --> E["Convert Button"]
    E --> F["Converted Speech"]
```

Sources: [README-CN.md:187-191]()

### 2.3 Using the Command Line

For batch processing or programmatic usage, you can use the provided `run.py` script:

```mermaid
flowchart LR
    A["run.py"] --> B["Specify Source Directory<br/>--wav_dir"]
    A --> C["Specify Reference Audio<br/>--ref_wav_path"]
    A --> D["Specify PPG2Mel Config<br/>--ppg2mel_model_train_config"]
    A --> E["Specify PPG2Mel Model<br/>--ppg2mel_model_file"]
    A --> F["Specify Output Directory<br/>--output_dir"]
    B & C & D & E & F --> G["convert()"]
    G --> H["Converted Audio Files"]
```

Sources: [run.py:97-133](), [run.py:135-138]()

## 3. Training Voice Conversion Models

### 3.1 Preparing Data for PPG2Mel Training

Before training the PPG2Mel model, you need to preprocess your data:

```mermaid
flowchart TD
    A["Dataset Directory"] --> B["pre4ppg.py"]
    B --> C["Preprocessed Data"]
    C --> D["Train PPG2Mel Model"]
```

Example command:
```
python ./control/cli/pre4ppg.py <datasets_root> -d aidatatang_200zh -n 8
```

Where:
- `<datasets_root>` is your dataset directory
- `-d` specifies the dataset (default: aidatatang_200zh)
- `-n` specifies the number of parallel processes

Sources: [README-CN.md:173-181]()

### 3.2 Training PPG2Mel Model

Once the data is preprocessed, you can train the PPG2Mel model:

```mermaid
sequenceDiagram
    participant User
    participant Trainer as PPG2Mel Trainer
    participant Config as Configuration
    
    User->>Config: Prepare ppg2mel.yaml configuration
    User->>Trainer: Run ppg2mel_train.py
    Trainer->>Config: Load configuration
    Trainer->>Trainer: Train model
    Trainer->>User: Trained PPG2Mel model
```

Example command:
```
python ./control/cli/ppg2mel_train.py --config ./ppg2mel/saved_models/ppg2mel.yaml --oneshotvc
```

To continue training from a checkpoint:
```
python ./control/cli/ppg2mel_train.py --config ./ppg2mel/saved_models/ppg2mel.yaml --oneshotvc --load ./ppg2mel/saved_models/<old_pt_file>
```

Sources: [README-CN.md:183-185](), [control/cli/train_ppg2mel.py:12-63]()

### 3.3 Using Pre-trained Models

If you don't want to train your own models, you can download pre-trained models as outlined in the README:

1. PPG extractor model: Place in `ppg_extractor/saved_models/`
2. PPG2Mel model: Place in `ppg2mel/saved_models/`
3. 24K sampling rate vocoder (HiFi-GAN): Place in `vocoder/saved_models/`

Sources: [README-CN.md:166-171]()

## 4. Technical Implementation

### 4.1 Voice Conversion Process

The complete voice conversion process is implemented in the `convert()` function in `run.py`:

```mermaid
sequenceDiagram
    participant Main as run.py
    participant PPGModel as PPG Extractor
    participant SpeakerEncoder as Speaker Encoder
    participant PPG2MelModel as PPG2Mel
    participant VocoderModel as Vocoder
    
    Main->>+PPGModel: Load model
    Main->>+SpeakerEncoder: Load model
    Main->>+PPG2MelModel: Load model
    Main->>+VocoderModel: Load model
    
    Main->>SpeakerEncoder: Process reference wav
    SpeakerEncoder-->>Main: Speaker embedding
    
    loop For each source wav file
        Main->>Main: Load source wav
        Main->>PPGModel: Extract PPG features
        PPGModel-->>Main: PPG features
        
        Main->>Main: Compute F0 conversion
        
        Main->>PPG2MelModel: inference(ppg, f0, speaker_embedding)
        PPG2MelModel-->>Main: Mel spectrogram
        
        Main->>VocoderModel: infer_waveform(mel)
        VocoderModel-->>Main: Converted waveform
        
        Main->>Main: Save converted wav file
    end
```

Sources: [run.py:30-94]()

### 4.2 Real-Time Performance

The system measures and reports Real-Time Factor (RTF), which is the ratio of processing time to audio duration. A lower RTF indicates better performance, with RTF < 1 meaning the system can process audio faster than real-time.

```python
rtf = (time.time() - start) / (0.01 * mel_len)
```

Sources: [run.py:85-86](), [run.py:93-94]()

## 5. Limitations and Considerations

- The quality of voice conversion depends heavily on the quality of the reference audio
- Better results are typically achieved with longer reference audio samples
- The system preserves the linguistic content and intonation patterns of the source speech
- Since this is a PPG-based approach, it requires a well-trained PPG extractor to capture phonetic content accurately
- Different languages may require different PPG extractors for optimal results

Sources: [README-CN.md:164-171]()

## 6. Conclusion

The Voice Conversion module in MockingBird provides a powerful way to transform one speaker's voice into another's while maintaining the original content. It uses a PPG-based approach consisting of three main components: PPG Extractor, PPG2Mel, and Vocoder. The system can be used through a user-friendly toolbox interface or via command line for batch processing.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/toolbox/ui.py
- gen_voice.py
- models/vocoder/wavernn/audio.py
- requirements.txt

</details>



This page provides a comprehensive overview of the different interfaces available for interacting with the MockingBird voice cloning system. MockingBird offers three distinct user interfaces, each designed for different use cases and user preferences.

For detailed instructions on using each specific interface, see the dedicated pages:
- Command Line Interface [Command Line Interface](#6.1)
- Web Interface [Web Interface](#6.2)
- Toolbox Interface [Toolbox](#6.3)

## Interface Architecture Overview

The following diagram illustrates how each user interface interacts with the core components of the MockingBird system.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\ngen_voice.py"]
        Web["Web Interface\nweb.py"]
        Toolbox["Toolbox Interface\ndemo_toolbox.py"]
    end

    subgraph "Core Components"
        Encoder["Encoder\nModels"]
        Synthesizer["Synthesizer\nModels"]
        Vocoder["Vocoder\nModels"]
    end

    CLI --> Encoder
    CLI --> Synthesizer
    CLI --> Vocoder
    
    Web --> Encoder
    Web --> Synthesizer
    Web --> Vocoder
    
    Toolbox --> Encoder
    Toolbox --> Synthesizer
    Toolbox --> Vocoder
```

Sources: [README.md:146-158](), [README-CN.md:149-160]()

## Command Line Interface

The command line interface provides a straightforward way to generate speech from text files. It's ideal for batch processing or integrating into scripts and automated workflows.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "gen_voice.py"
    participant Encoder
    participant Synthesizer
    participant Vocoder
    
    User->>CLI: Input text file & reference audio
    CLI->>Encoder: Load model & extract embedding
    CLI->>CLI: Process text (split into chunks)
    loop For each text chunk
        CLI->>Synthesizer: Generate mel spectrogram
        CLI->>Vocoder: Convert to waveform
    end
    CLI->>User: Output WAV file(s)
```

The CLI is implemented in `gen_voice.py` and uses the following workflow:
1. Reads input text from a specified file
2. Loads a reference audio file to capture the voice characteristics
3. Processes the text, splitting into manageable chunks
4. Generates speech for each chunk
5. Saves the resulting audio to WAV files

Basic usage:
```
python gen_voice.py <text_file.txt> <reference_audio.wav>
```

Sources: [gen_voice.py:98-118](), [README.md:156-158]()

## Web Interface

The web interface provides a browser-based UI for voice cloning, making it accessible without installing additional software. It's suitable for remote access and easier to use for those unfamiliar with command line tools.

```mermaid
flowchart TD
    User["User (Browser)"]
    WebServer["web.py (Flask Server)"]
    API["REST API Endpoints"]
    ProcessingLogic["Voice Processing Logic"]
    
    User -->|"HTTP Requests\n(Upload Audio, Submit Text)"| WebServer
    WebServer -->|"Route Requests"| API
    API -->|"Process Requests"| ProcessingLogic
    ProcessingLogic -->|"Load Models"| Models["Encoder/Synthesizer/Vocoder"]
    ProcessingLogic -->|"Generate Audio"| AudioOutput["Generated Speech"]
    AudioOutput -->|"HTTP Response"| User
```

Key features of the web interface:
- Browser-based access (default: http://localhost:8080)
- Audio recording capability
- Text input for voice synthesis
- Real-time audio playback
- Designed for simplicity and ease of use
- Supports remote access for server deployments

Sources: [README.md:148-150](), [README-CN.md:152-155]()

## Toolbox Interface

The Toolbox interface is a feature-rich desktop application built with PyQt5. It provides comprehensive visualization and interactive controls for voice cloning tasks.

```mermaid
flowchart TD
    subgraph "Toolbox Interface"
        UI["UI Class\n(PyQt5 Application)"]
        DatasetBrowser["Dataset Browser Panel"]
        ModelSelector["Model Selector Panel"]
        VisualizationArea["Visualization Area\n(Embeddings & Spectrograms)"]
        TextInput["Text Input Area"]
        Controls["Generation Controls"]
        UMAPProjections["UMAP Projections Panel"]
        AudioControls["Audio Controls\n(Play/Stop/Record)"]
    end
    
    UI -->|"Contains"| DatasetBrowser
    UI -->|"Contains"| ModelSelector
    UI -->|"Contains"| VisualizationArea
    UI -->|"Contains"| TextInput
    UI -->|"Contains"| Controls
    UI -->|"Contains"| UMAPProjections
    UI -->|"Contains"| AudioControls
    
    UI -->|"Loads"| CoreModels["Encoder/Synthesizer/Vocoder Models"]
    UI -->|"Processes"| Audio["Audio Data"]
    UI -->|"Generates"| OutputSpeech["Generated Speech"]
```

Key features of the Toolbox interface:
- Rich graphical user interface
- Dataset browsing and sample selection
- Real-time visualizations of embeddings and spectrograms
- Audio recording and playback
- Interactive UMAP projections of speaker embeddings
- Fine-grained control over generation parameters
- Direct selection of model components

The Toolbox interface is implemented primarily in the `demo_toolbox.py` file, with the UI components defined in `control/toolbox/ui.py`.

Sources: [control/toolbox/ui.py:43-700](), [README.md:151-153](), [README-CN.md:157-160]()

## Feature Comparison

The following table compares the key features available across the three interfaces:

| Feature | Command Line Interface | Web Interface | Toolbox Interface |
|---------|------------------------|---------------|-------------------|
| GUI | ❌ | ✅ | ✅ |
| Batch processing | ✅ | ❌ | ❌ |
| Visualizations | ❌ | Limited | ✅ |
| Real-time audio recording | ❌ | ✅ | ✅ |
| Remote access | ❌ | ✅ | ❌ |
| Dataset browsing | ❌ | ❌ | ✅ |
| Easy model selection | ❌ | Limited | ✅ |
| Embeddings visualization | ❌ | ❌ | ✅ |
| UMAP projections | ❌ | ❌ | ✅ |
| Voice conversion mode | ❌ | ❌ | ✅ |
| Script integration | ✅ | ❌ | ❌ |

Sources: [README.md:146-158](), [README-CN.md:149-192](), [control/toolbox/ui.py:43-700]()

## Interface Components

The following diagram shows the key components and classes that make up the Toolbox interface, which is the most feature-rich of the three interfaces:

```mermaid
classDiagram
    class UI {
        +QApplication app
        +draw_utterance()
        +draw_embed()
        +draw_spec()
        +draw_umap_projections()
        +save_audio_file()
        +setup_audio_devices()
        +play()
        +stop()
        +record_one()
        +populate_browser()
        +populate_models()
        +register_utterance()
        +log()
    }
    
    class Utterance {
        +name
        +speaker_name
        +embed
        +wav
        +spec
    }
    
    class FigureCanvas {
        +figure
        +draw()
    }
    
    UI --> Utterance : manages
    UI --> FigureCanvas : contains
    UI --> "Encoder" : uses
    UI --> "Synthesizer" : uses
    UI --> "Vocoder" : uses
```

The UI class manages the entire Toolbox interface, including:
- Audio device setup and management
- Dataset and model browser functionality
- Visualization of embeddings and spectrograms
- UMAP projections for visualizing the embedding space
- Audio recording and playback controls
- Text processing for synthesis

Sources: [control/toolbox/ui.py:43-700]()

## Common Code Path

All three interfaces share a common code path for the core voice cloning functionality:

```mermaid
flowchart TD
    Start["Interface Entry Point"]
    LoadModels["Load Encoder/Synthesizer/Vocoder Models"]
    ProcessAudio["Process Reference Audio"]
    ExtractEmbedding["Extract Speaker Embedding"]
    PrepareText["Prepare Input Text"]
    GenerateSpectrograms["Generate Mel Spectrograms"]
    GenerateWaveform["Generate Waveform"]
    SaveOutput["Save or Play Output Audio"]
    
    Start --> LoadModels
    LoadModels --> ProcessAudio
    ProcessAudio --> ExtractEmbedding
    ExtractEmbedding --> PrepareText
    PrepareText --> GenerateSpectrograms
    GenerateSpectrograms --> GenerateWaveform
    GenerateWaveform --> SaveOutput
```

Despite the different user interfaces, the underlying process remains consistent:
1. Load the required models (encoder, synthesizer, vocoder)
2. Process the reference audio to extract speaker characteristics
3. Extract a speaker embedding from the processed audio
4. Prepare the input text for synthesis
5. Generate mel spectrograms using the synthesizer
6. Convert mel spectrograms to waveforms using the vocoder
7. Output the resulting audio (save to file or play)

Sources: [gen_voice.py:52-97](), [README.md:146-158](), [README-CN.md:149-160]()

## Configuration and Dependencies

The user interfaces require various dependencies, primarily:
- PyQt5 (for the Toolbox interface)
- Flask and related packages (for the Web interface)
- SoundDevice and SoundFile (for audio processing)
- Matplotlib and other visualization libraries (for the Toolbox interface)

These dependencies are specified in the `requirements.txt` file and must be installed for the respective interfaces to function properly.

Sources: [requirements.txt:1-34]()

## Voice Conversion Mode

In addition to text-to-speech synthesis, the Toolbox interface also supports voice conversion functionality, which allows converting speech from one voice to another without changing the content.

```mermaid
flowchart TD
    Source["Source Audio"]
    Target["Target Voice Embedding"]
    PPGExtractor["PPG Extractor"]
    PPG2Mel["PPG2Mel Converter"]
    Vocoder["Vocoder"]
    Output["Converted Voice"]
    
    Source --> PPGExtractor
    PPGExtractor -->|"Phonetic PosteriorGrams"| PPG2Mel
    Target --> PPG2Mel
    PPG2Mel -->|"Mel Spectrogram"| Vocoder
    Vocoder --> Output
```

To access voice conversion mode, the Toolbox interface is launched with the `-vc` flag:
```
python demo_toolbox.py -vc -d <datasets_root>
```

Sources: [README-CN.md:163-191]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- gen_voice.py

</details>



This page explains how to use the MockingBird command line interface to generate speech from text using a reference voice. The command line interface, implemented in `gen_voice.py`, provides a straightforward way to convert text from a file into speech that mimics a provided reference voice. For graphical alternatives, see the [Web Interface](#6.2) or the [Toolbox Interface](#6.3).

## Overview

The command line interface enables you to:
- Process text from a file
- Clone a voice from a reference audio file
- Generate speech in the target voice
- Handle long texts by automatically splitting them into manageable chunks

## Usage

The basic syntax for using the command line interface is:

```bash
python gen_voice.py <text_file.txt> <reference_voice.wav>
```

Where:
- `<text_file.txt>` is a text file containing the content you want to convert to speech
- `<reference_voice.wav>` is a WAV file containing a sample of the voice you want to clone

Sources: [gen_voice.py:98-118]()

## Command Line Workflow

```mermaid
flowchart TD
    subgraph "Input"
        A["Text File (.txt)"] 
        B["Reference Voice (.wav)"]
    end
    
    subgraph "Processing"
        C["Load Models"]
        D["Extract Speaker Embedding"]
        E["Process Text"]
        F["Generate Speech"]
    end
    
    subgraph "Output"
        G["Generated WAV Files"]
    end
    
    A --> E
    B --> D
    C --> D
    C --> F
    D --> F
    E --> F
    F --> G
```

The workflow consists of these key steps:
1. The system loads three pre-trained models: encoder, synthesizer, and vocoder
2. The reference voice is processed to extract a speaker embedding
3. The text is processed and split if necessary
4. The system generates speech that matches the reference voice's characteristics
5. Output is saved as one or more WAV files

Sources: [gen_voice.py:52-97]()

## Technical Implementation

### Command Line Process Detail

```mermaid
sequenceDiagram
    participant User
    participant CLI as "gen_voice.py"
    participant Encoder as "Encoder (pretrained.pt)"
    participant Synthesizer as "Synthesizer (mandarin.pt)"
    participant Vocoder as "Vocoder (g_hifigan.pt)"
    
    User->>CLI: Run with text file and reference voice
    Note over CLI: Check if CUDA is available
    
    CLI->>Encoder: Load model
    CLI->>Synthesizer: Initialize
    CLI->>Vocoder: Load model
    
    CLI->>Synthesizer: Load and preprocess reference WAV
    Synthesizer-->>CLI: Return preprocessed audio
    
    CLI->>Encoder: Extract speaker embedding
    Encoder-->>CLI: Return embedding vector
    
    Note over CLI: Process text input
    CLI->>CLI: Read text file
    CLI->>CLI: Convert Arabic to Chinese numerals (cn2an)
    CLI->>CLI: Split text on punctuation
    CLI->>CLI: Divide into chunks (≤1500 chars each)
    
    loop For each text chunk
        CLI->>Synthesizer: Synthesize spectrograms
        Synthesizer-->>CLI: Return mel spectrograms
        
        CLI->>Vocoder: Convert spectrograms to waveform
        Vocoder-->>CLI: Return audio waveform
        
        CLI->>Encoder: Preprocess WAV (trim silence)
        CLI->>CLI: Normalize volume
        CLI->>CLI: Save as numbered WAV file
        CLI-->>User: Notify file saved
    end
```

Sources: [gen_voice.py:15-49](), [gen_voice.py:52-97]()

### Model Loading

The command line interface loads three pre-trained models:

1. **Encoder**: Located at `encoder/saved_models/pretrained.pt`
   - Extracts speaker embeddings from the reference voice
   - Used to capture the voice characteristics

2. **Synthesizer**: Located at `synthesizer/saved_models/mandarin.pt`
   - Generates mel spectrograms from text using the speaker embedding
   - Handles the conversion of text to intermediate audio representation

3. **Vocoder**: Located at `vocoder/saved_models/pretrained/g_hifigan.pt`
   - Converts mel spectrograms to waveforms
   - Produces the final audio output

Sources: [gen_voice.py:68-71](), [gen_voice.py:110-113]()

### Text Processing

The system processes text in several steps:

1. Reads the input file and combines all lines into a single text
2. Converts Arabic numerals to Chinese numerals using the `cn2an` package
3. Splits the text on newlines
4. Further splits on punctuation marks (！，。、,)
5. Groups text into chunks not exceeding 1500 characters each
6. Processes each chunk separately

Sources: [gen_voice.py:76-96]()

### Voice Generation Process

For each chunk of text:

1. The system passes the text and speaker embedding to the synthesizer
2. The synthesizer generates mel spectrograms
3. The spectrograms are concatenated with breaks between them
4. The vocoder converts the spectrogram to a waveform
5. The audio is post-processed (silence trimming, volume normalization)
6. The output is saved as a WAV file with a sequential number

Sources: [gen_voice.py:15-49]()

## Requirements

Before using the command line interface, ensure:

1. You have installed all dependencies from the [Installation Guide](#1.2)
2. The pre-trained models are in their expected locations
3. The `cn2an` package is installed for Chinese numeral conversion:
   ```
   pip install cn2an
   ```

Sources: [gen_voice.py:11](), [README.md:157-158]()

## Example Usage

### Basic Usage

```bash
python gen_voice.py speech_text.txt my_voice.wav
```

This reads text from `speech_text.txt`, uses voice characteristics from `my_voice.wav`, and generates one or more WAV files (depending on text length) with names like `speech_text_1_my_voice.wav`.

### Output Files

For long texts, the system generates multiple files:
- `[input_filename]_1_[reference_filename].wav`
- `[input_filename]_2_[reference_filename].wav`
- etc.

Each file contains approximately 1500 characters worth of synthesized speech.

Sources: [gen_voice.py:45-47](), [gen_voice.py:88-92]()

## Limitations

- The interface uses fixed model paths and doesn't support custom model specification
- Text files must be properly encoded (UTF-8 recommended for Chinese text)
- The system works best with Mandarin Chinese text
- Very long texts are automatically split into multiple files
- GPU is recommended but not required (the system automatically detects and uses available GPU)

Sources: [gen_voice.py:53-66](), [gen_voice.py:110-113]()

## Error Handling

The script will exit with an error message if:
- Insufficient arguments are provided (both text file and reference voice are required)
- The text file cannot be read
- The reference voice file cannot be processed

Sources: [gen_voice.py:98-118]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- gen_voice.py
- web.py

</details>



The Web Interface provides a browser-based graphical user interface for the MockingBird voice cloning system. This document describes how to launch and use the web interface, its features, and how it interacts with the core components of the system. For information about other user interfaces, see [Command Line Interface](#6.1) and [Toolbox](#6.3).

## Overview

The MockingBird web interface allows users to:
- Upload or record reference audio samples
- Enter text to be synthesized
- Generate speech in the voice of the reference audio
- Play and download the synthesized speech

The web interface is built using Streamlit, a Python library for creating web applications, and provides a simpler alternative to the more feature-rich Toolbox interface.

```mermaid
flowchart TD
    subgraph "Web Interface Components"
        Browser["Web Browser"] --> |"HTTP"| WebServer["Web Server (Streamlit)"]
        WebServer --> |"Calls"| InferenceEngine["Voice Cloning Inference Engine"]
        
        subgraph "MockingBird Core Components"
            InferenceEngine --> Encoder["Encoder Model"]
            InferenceEngine --> Synthesizer["Synthesizer Model"]
            InferenceEngine --> Vocoder["Vocoder Model"]
        end
        
        Encoder --> |"Speaker Embedding"| Synthesizer
        Synthesizer --> |"Mel Spectrogram"| Vocoder
        Vocoder --> |"Audio Waveform"| WebServer
        WebServer --> |"Generated Speech"| Browser
    end
```

Sources: [web.py:1-21](), [README.md:148-150](), [README-CN.md:152-156]()

## Getting Started

### Prerequisites

Before launching the web interface, ensure you have:
1. Installed all required dependencies as described in the [Installation Guide](#1.2)
2. Prepared or downloaded the necessary models:
   - Encoder model (typically `encoder/saved_models/pretrained.pt`)
   - Synthesizer model (typically `synthesizer/saved_models/mandarin.pt`)
   - Vocoder model (typically `vocoder/saved_models/pretrained/g_hifigan.pt`)

### Launching the Web Interface

To start the web interface, run the following command from the root directory of the project:

```
python web.py
```

You can specify a custom port using the `--port` or `-p` option:

```
python web.py --port 8888
```

Once started, access the web interface by opening a browser and navigating to:
```
http://localhost:8080
```
(Replace 8080 with your custom port if specified)

Sources: [web.py:7-18](), [README-CN.md:153-154]()

## Web Interface Architecture

The web interface is implemented using Streamlit, a Python library for building interactive web applications. It wraps the core MockingBird components in a web-friendly interface.

```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant WebUI as "Streamlit Web UI"
    participant Core as "Core System"
    participant Encoder as "Encoder"
    participant Synthesizer as "Synthesizer"
    participant Vocoder as "Vocoder"
    
    User->>WebUI: Access web interface
    WebUI->>User: Display UI with recording/upload options
    
    User->>WebUI: Upload/record reference audio
    WebUI->>Core: Process audio input
    Core->>Encoder: Extract speaker embedding
    Encoder-->>Core: Return speaker embedding
    
    User->>WebUI: Enter text to synthesize
    WebUI->>Core: Send text and speaker embedding
    Core->>Synthesizer: Generate mel spectrogram
    Synthesizer-->>Core: Return mel spectrogram
    Core->>Vocoder: Convert to audio waveform
    Vocoder-->>Core: Return audio waveform
    Core-->>WebUI: Return synthesized speech
    WebUI-->>User: Play/download synthesized speech
```

Sources: [web.py:17-18](), [README-CN.md:155-156]()

## Using the Web Interface

### Audio Recording and Upload

The web interface supports recording new reference audio directly through the browser. The audio should be:
- 16kHz sample rate
- Less than 4MB in size
- Optimally between 5-15 seconds in length

The recording functionality allows you to capture your own voice or any other audio source available to your computer.

### Text Input and Voice Generation

After providing a reference audio sample, you can enter the text you want to synthesize. The system will then:
1. Process the reference audio to extract speaker characteristics
2. Generate speech in the voice of the reference audio saying the input text
3. Present the results for playback and download

## Technical Implementation

The web interface uses the following technical components:

1. **Web Server**: Implemented using Typer and Streamlit
2. **UI Generation**: Auto-generated based on input and output schemas
3. **Core Integration**: Connects to the MockingBird inference pipeline

```mermaid
flowchart LR
    subgraph "web.py Implementation"
        CLI["Typer CLI"] --> Launch["launch() Function"]
        Launch --> |"Import"| StreamlitUI["launch_ui() From streamlit_ui"]
        StreamlitUI --> |"Start"| Server["Web Server on Port 8080"]
    end
    
    subgraph "Core Components Integration"
        Server --> InferenceEngine["Voice Cloning Inference"]
        InferenceEngine --> EncoderModel["Encoder (Speaker Identity)"]
        InferenceEngine --> SynthesizerModel["Synthesizer (Text to Mel)"]
        InferenceEngine --> VocoderModel["Vocoder (Mel to Audio)"]
    end
    
    User["Web Browser User"] <--> Server
```

Sources: [web.py:1-21]()

## Limitations and Considerations

1. **Audio Format Restrictions**:
   - Only supports 16kHz audio recordings
   - Maximum file size of 4MB
   - Optimal recording length of 5-15 seconds

2. **Feature Limitations** compared to the Toolbox interface:
   - Fewer customization options
   - Limited to basic voice cloning functionality

3. **Performance Considerations**:
   - Processing time depends on the length of the input text
   - Running on CPU will be significantly slower than on GPU

Sources: [README-CN.md:155-156]()

## Comparison with Other Interfaces

| Feature | Web Interface | Command Line Interface | Toolbox |
|---------|--------------|------------------------|---------|
| User Interface | Browser-based GUI | Terminal | Desktop GUI |
| Real-time interaction | Yes | No | Yes |
| Audio recording | In-browser | No | Via system audio |
| Visualization | Limited | No | Extensive (attention maps, etc.) |
| Batch processing | No | Yes | Limited |
| Accessibility | Accessible from any device with a browser | Requires command line access | Requires desktop application |

Sources: [README.md:148-159](), [README-CN.md:152-162]()

## Technical Reference

The web interface is launched from `web.py` using Typer to create a command-line interface. The actual UI is generated by Streamlit through the `launch_ui` function from the `control.mkgui.base.ui.streamlit_ui` module.

Key dependencies:
- Typer: For creating the command-line interface
- Streamlit: For building the web-based UI
- Core MockingBird components: For the actual voice cloning functionality

The interface follows a similar workflow to the command-line interface (`gen_voice.py`) but provides a graphical interface for easier use.

Sources: [web.py:1-21](), [gen_voice.py:1-121]()

---

# Page: Toolbox

# Toolbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- control/cli/__init__.py
- control/cli/synthesizer_train.py
- control/mkgui/app.py
- control/mkgui/base/ui/schema_utils.py
- control/mkgui/base/ui/streamlit_ui.py
- control/toolbox/__init__.py
- control/toolbox/ui.py
- models/vocoder/wavernn/audio.py
- requirements.txt

</details>



The Toolbox is a desktop graphical user interface (GUI) for interacting with the MockingBird voice cloning system. It provides an interactive environment for users to browse and select audio samples, choose models, generate speech from text using a reference voice, and visualize the results. If you're looking for information about the web interface, see [Web Interface](#6.2), and for the command line interface, see [Command Line Interface](#6.1).

## Purpose and Features

The Toolbox offers a comprehensive set of features for voice cloning experimentation, including:

- Browsing and selection of audio samples from datasets
- Recording and importing of custom voice samples
- Selection of different encoder, synthesizer, and vocoder models
- Text-to-speech synthesis using a selected reference voice
- Voice conversion between speakers (in VC mode)
- Visualization of voice embeddings, spectrograms, and voice relationships
- Playback and export of generated audio

## Architecture and Components

The Toolbox is built as a desktop application using PyQt5 and consists of two main classes that work together:

```mermaid
classDiagram
    class Toolbox {
        -utterances: Set
        -current_generated: Tuple
        -synthesizer: Synthesizer
        -extractor: PPGExtractor
        -convertor: PPG2Mel
        -waves_list: List
        +__init__(datasets_root, model_dirs, vc_mode)
        +setup_events()
        +load_from_browser()
        +record()
        +synthesize()
        +vocode()
        +convert()
        +init_encoder()
        +init_synthesizer()
        +init_vocoder()
    }
    class UI {
        -dataset_box: QComboBox
        -speaker_box: QComboBox
        -utterance_box: QComboBox
        -encoder_box: QComboBox
        -synthesizer_box: QComboBox
        -vocoder_box: QComboBox
        -text_prompt: QPlainTextEdit
        -umap_ax: Matplotlib.Axes
        +__init__(vc_mode)
        +draw_utterance()
        +draw_embed()
        +draw_spec()
        +draw_umap_projections()
        +play()
        +stop()
        +record_one()
        +setup_audio_devices()
    }
    class Utterance {
        +name: String
        +speaker_name: String
        +wav: Array
        +spec: Array
        +embed: Array
        +partial_embeds: Array
        +is_generated: Boolean
    }
    Toolbox --> UI : creates and manages
    Toolbox --> Utterance : creates and stores
    UI ..> Utterance : displays
```

Sources: [control/toolbox/__init__.py:50-100](), [control/toolbox/ui.py:43-79]()

## User Interface Layout

The Toolbox UI is divided into several functional areas:

```mermaid
graph TD
    subgraph "Toolbox Interface Layout"
        A["Toolbox GUI"] --> B["Source Audio Panel"]
        A --> C["Models Selection Panel"]
        A --> D["Text Input & Generation Panel"]
        A --> E["Visualization Panel"]
        A --> F["UMAP Projections Panel"]
        
        B --> B1["Dataset Browser"]
        B --> B2["Speaker Selection"]
        B --> B3["Utterance Selection"]
        B --> B4["Audio Controls"]
        B --> B5["File Browser/Recorder"]
        
        C --> C1["Encoder Model Selection"]
        C --> C2["Synthesizer Model Selection"]
        C --> C3["Vocoder Model Selection"]
        
        D --> D1["Text Input Area"]
        D --> D2["Generation Controls"]
        D --> D3["Synthesis Parameters"]
        D --> D4["Progress Indicators"]
        
        E --> E1["Current Embedding Visualization"]
        E --> E2["Current Spectrogram"]
        E --> E3["Generated Embedding"]
        E --> E4["Generated Spectrogram"]
        
        F --> F1["UMAP Voice Projections"]
        F --> F2["Clear Button"]
    end
```

Sources: [control/toolbox/ui.py:457-697]()

## Key Features in Detail

### Dataset Browsing

The Toolbox provides a hierarchical browser for selecting voice samples from datasets:

- Dataset dropdown selects the dataset collection
- Speaker dropdown selects a specific speaker
- Utterance dropdown selects a specific audio sample
- Random selection buttons for quick navigation
- Browse option for loading external audio files

Sources: [control/toolbox/ui.py:493-507](), [control/toolbox/__init__.py:164-192]()

### Recording Interface

Users can record their own voice samples directly in the Toolbox:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Sounddevice as "SoundDevice (sd)"
    participant Toolbox
    
    User->>UI: Click "Record" button
    UI->>User: Display "Recording..." status
    UI->>Sounddevice: sd.rec(duration * sample_rate)
    Sounddevice->>Sounddevice: Record audio
    loop Until recording completes
        UI->>UI: Update loading bar
    end
    Sounddevice->>UI: Return recorded wav data
    UI->>Toolbox: Return processed audio
    Toolbox->>Toolbox: Process as new utterance
    Toolbox->>UI: Update visualizations
    UI->>User: Enable playback
```

Sources: [control/toolbox/ui.py:203-227](), [control/toolbox/__init__.py:197-205]()

### Text-to-Speech Synthesis

The core text-to-speech functionality allows users to input text and generate speech with the selected voice:

```mermaid
graph TD
    subgraph "Text-to-Speech Process"
        A["Text Input"] --> B["Text Preprocessing"]
        B --> C["Speaker Embedding\nfrom Reference Audio"]
        C --> D["Synthesizer\nGenerates Mel-Spectrogram"]
        D --> E["Vocoder\nConverts to Waveform"]
        E --> F["Audio Playback"]
        E --> G["Save Audio File"]
    end
```

Sources: [control/toolbox/__init__.py:231-266](), [control/toolbox/__init__.py:268-307]()

### Voice Conversion Mode

In Voice Conversion (VC) mode, the Toolbox enables converting one voice to sound like another:

```mermaid
graph LR
    subgraph "Voice Conversion Process"
        A["Source Speech"] --> B["PPG Extractor\nextract_from_wav()"]
        B --> C["Phonetic PosteriorGrams (PPG)"]
        D["Reference Speech"] --> E["F0 Statistics\nExtraction"]
        E --> F["Target F0 Parameters"]
        G["Target Speaker\nEmbedding"] --> H["PPG2Mel Converter\ninference()"]
        C --> H
        F --> H
        H --> I["Mel-Spectrogram"]
        I --> J["Vocoder\ninfer_waveform()"]
        J --> K["Converted Speech"]
    end
```

Sources: [control/toolbox/__init__.py:356-391]()

### Visualization Features

The Toolbox provides various visualizations to help users understand the voice cloning process:

1. **Embedding Visualization**: Displays speaker embeddings as heatmaps
2. **Spectrogram Visualization**: Shows mel-spectrograms for both source and generated audio
3. **UMAP Projections**: Visualizes relationships between different voice samples in a 2D space

```mermaid
graph TD
    subgraph "Visualization System"
        A["Voice Utterances"] --> B["Encoder\nEmbed Generation"]
        B --> C["Embedding Heatmap\ndraw_embed()"]
        A --> D["Mel-Spectrogram\nExtraction"]
        D --> E["Spectrogram View\ndraw_spec()"]
        B --> F["UMAP Dimensionality\nReduction"]
        F --> G["2D UMAP Projection\ndraw_umap_projections()"]
    end
```

Sources: [control/toolbox/ui.py:48-129]()

## Model Selection and Management

The Toolbox allows users to select different models for each component of the voice cloning pipeline:

| Component   | Purpose                                    | Selection Method             | Initialization Function |
|-------------|--------------------------------------------|-----------------------------|-------------------------|
| Encoder     | Extracts speaker embeddings                | Dropdown in models panel     | `init_encoder()`        |
| Synthesizer | Generates mel spectrograms from text       | Dropdown in models panel     | `init_synthesizer()`    |
| Vocoder     | Converts mel spectrograms to audio         | Dropdown in models panel     | `init_vocoder()`        |
| Extractor   | Extracts phonetic features (VC mode only)  | Dropdown in models panel     | `init_extractor()`      |
| Convertor   | Converts phonetic features (VC mode only)  | Dropdown in models panel     | `init_convertor()`      |

Sources: [control/toolbox/__init__.py:417-473](), [control/toolbox/ui.py:367-368]()

## Workflow Examples

### Basic Text-to-Speech Workflow

```mermaid
sequenceDiagram
    participant User
    participant Toolbox
    participant Core as "Core Components"
    
    User->>Toolbox: Select reference voice from browser
    Toolbox->>Core: Load encoder model
    User->>Toolbox: Enter text in text area
    User->>Toolbox: Click "Synthesize and vocode"
    Toolbox->>Core: Extract speaker embedding
    Toolbox->>Core: Generate mel spectrogram
    Toolbox->>Core: Convert to waveform
    Toolbox->>User: Display visualizations
    Toolbox->>User: Play synthesized audio
    User->>Toolbox: Click "Export" (optional)
    Toolbox->>User: Save audio file
```

Sources: [control/toolbox/__init__.py:143-146]()

### Voice Conversion Workflow

```mermaid
sequenceDiagram
    participant User
    participant Toolbox
    participant Core as "Core Components"
    
    User->>Toolbox: Select source voice from browser
    User->>Toolbox: Click "Select" to set as source
    User->>Toolbox: Select target voice from browser
    User->>Toolbox: Click "Extract and Convert"
    Toolbox->>Core: Extract PPG from source voice
    Toolbox->>Core: Extract F0 statistics from target
    Toolbox->>Core: Extract embedding from target
    Toolbox->>Core: Generate converted mel spectrogram
    Toolbox->>Core: Convert to waveform
    Toolbox->>User: Display visualizations
    Toolbox->>User: Play converted audio
```

Sources: [control/toolbox/__init__.py:140-142](), [control/toolbox/__init__.py:194-196]()

## Implementation Details

### Events and Signal Handling

The Toolbox uses Qt's signal-slot mechanism to handle user interactions:

```python
# Setting up event handlers for UI components
def setup_events(self):
    # Dataset, speaker and utterance selection
    self.ui.browser_load_button.clicked.connect(lambda: self.load_from_browser())
    
    # Model selection
    self.ui.encoder_box.currentIndexChanged.connect(self.init_encoder)
    
    # Generation
    if self.vc_mode:
        func = lambda: self.convert() or self.vocode()
        self.ui.convert_button.clicked.connect(func)
    else:
        func = lambda: self.synthesize() or self.vocode()
        self.ui.generate_button.clicked.connect(func)
```

Sources: [control/toolbox/__init__.py:88-149]()

### Audio Management

The Toolbox provides audio recording and playback capabilities using the SoundDevice library:

```python
# Audio device setup
def setup_audio_devices(self, sample_rate):
    input_devices = []
    output_devices = []
    for device in sd.query_devices():
        # Check if valid input
        try:
            sd.check_input_settings(device=device["name"], samplerate=sample_rate)
            input_devices.append(device["name"])
        except:
            pass
            
        # Check if valid output
        try:
            sd.check_output_settings(device=device["name"], samplerate=sample_rate)
            output_devices.append(device["name"])
        except Exception as e:
            # Log warning for unsupported devices
            pass
```

Sources: [control/toolbox/ui.py:145-190]()

### UMAP Visualization

The UMAP visualization feature maps voice embeddings to a 2D space for visual comparison:

```python
# Computing and displaying UMAP projections
def draw_umap_projections(self, utterances):
    # [...code omitted...]
    
    # Compute the projections with enough points
    else:
        if not self.umap_hot:
            self.log("Drawing UMAP projections for the first time, this will take a few seconds.")
            self.umap_hot = True
        
        reducer = umap.UMAP(int(np.ceil(np.sqrt(len(embeds)))), metric="cosine")
        projections = reducer.fit_transform(embeds)
        
        # Plot each utterance in the projection space
        speakers_done = set()
        for projection, utterance in zip(projections, utterances):
            color = colors[utterance.speaker_name]
            mark = "x" if "_gen_" in utterance.name else "o"
            label = None if utterance.speaker_name in speakers_done else utterance.speaker_name
            speakers_done.add(utterance.speaker_name)
            self.umap_ax.scatter(projection[0], projection[1], c=[color], marker=mark,
                                 label=label)
```

Sources: [control/toolbox/ui.py:89-129]()

## Running the Toolbox

The Toolbox is typically launched using the `demo_toolbox.py` script, which initializes the Toolbox class with appropriate parameters:

```python
# Example of initializing the Toolbox
toolbox = Toolbox(
    datasets_root=Path("path/to/datasets"),
    enc_models_dir=Path("data/ckpt/encoder"),
    syn_models_dir=Path("data/ckpt/synthesizer"),
    voc_models_dir=Path("data/ckpt/vocoder"),
    extractor_models_dir=Path("data/ckpt/extractor"),
    convertor_models_dir=Path("data/ckpt/convertor"),
    seed=None,
    no_mp3_support=False,
    vc_mode=False
)
```

The Toolbox supports both standard Text-to-Speech mode and Voice Conversion mode, selected via the `vc_mode` parameter.

Sources: [control/toolbox/__init__.py:50-82]()

## Dependencies

The Toolbox relies on several key libraries:

- PyQt5 for the graphical interface
- Matplotlib for visualization
- SoundDevice for audio recording and playback
- UMAP for dimensionality reduction and projection
- NumPy for numerical operations
- Librosa for audio processing
- Torch for model inference

Sources: [requirements.txt:1-35]()

## Conclusion

The Toolbox provides a comprehensive desktop interface for the MockingBird voice cloning system. It enables both technical and non-technical users to experiment with voice cloning technology through an intuitive graphical interface. The combination of audio recording, voice synthesis, and visualization features makes it a powerful tool for voice cloning experimentation and development.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .vscode/launch.json
- Dockerfile
- datasets_download/CN.txt
- datasets_download/EU.txt
- datasets_download/US.txt
- datasets_download/datasets.sha256sum
- datasets_download/default.txt
- datasets_download/download.sh
- datasets_download/extract.sh
- docker-compose.yml
- models/synthesizer/vits_dataset.py
- utils/audio_utils.py
- vits.ipynb

</details>



This document provides guidance for developers who want to contribute to or modify the MockingBird voice cloning system. It covers development environment setup, workflow, debugging tools, and best practices. For information about using the system as an end-user, please refer to the [User Interfaces](#6) documentation.

## Development Environment Setup

MockingBird can be developed either locally or using Docker. The Docker approach is recommended for consistent environments across different platforms.

### Local Development Environment

To set up a local development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/babysor/MockingBird.git
   cd MockingBird
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install additional development dependencies:
   ```bash
   pip install webrtcvad-wheels
   ```

4. Configure your development environment to use the appropriate paths for datasets and models.

Sources: [Dockerfile:3-7]()

### Docker Development Environment

MockingBird provides a Docker environment for development, which ensures all dependencies are properly configured regardless of the host system.

```mermaid
flowchart TD
    subgraph "Docker Development Environment"
        A["Dockerfile"] --> B["Build Image"]
        B --> C["Docker Container"]
        D["docker-compose.yml"] --> E["Configure Services"]
        E --> C
        C --> F["Development Environment"]
        G[".dockerignore"] --> B
        H["Host Directories"] --> I["Volume Mounts"]
        I --> C
    end
    
    F --> J["Web Server"]
    F --> K["Training Processes"]
    F --> L["Model Inference"]
    
    H --> M["datasets/"]
    H --> N["synthesizer/saved_models/"]
```

To use the Docker environment:

1. Build the Docker image:
   ```bash
   docker build -t mockingbird .
   ```

2. Run a container with the appropriate volumes:
   ```bash
   docker run -it --gpus all -v ./datasets:/datasets -v ./synthesizer/saved_models:/workspace/synthesizer/saved_models -p 8080:8080 mockingbird
   ```

Alternatively, use docker-compose:
   ```bash
   docker-compose up
   ```

The Docker environment includes all required dependencies and GPU support for model training and inference.

Sources: [Dockerfile:1-17](), [docker-compose.yml:1-24](), [.dockerignore:1-4]()

## Development Workflow

### Code Structure Overview

```mermaid
graph TD
    subgraph "Code Organization"
        A["models/"] --> B["encoder/"]
        A --> C["synthesizer/"]
        A --> D["vocoder/"]
        E["utils/"] --> F["audio_utils.py"]
        E --> G["hparams.py"]
        E --> H["util.py"]
        I["web.py"] --> J["Web Interface"]
        K["demo_toolbox.py"] --> L["GUI Toolbox"]
        M["gen_voice.py"] --> N["CLI Interface"]
        O["train.py"] --> P["Model Training"]
    end
```

### Development Workflow

The typical development workflow for MockingBird involves:

1. **Code modification**: Implement new features or fix bugs
2. **Local testing**: Test changes using appropriate interfaces
3. **Model experimentation**: Use Jupyter notebooks for experimentation
4. **Training**: Train models with new code changes
5. **Validation**: Verify results with test cases

### Jupyter Notebook Development

Jupyter notebooks are a convenient way to experiment with model architectures, preprocessing, and inference. The repository includes example notebooks like `vits.ipynb` that demonstrate:

1. Loading models and configurations
2. Performing inference with different parameters
3. Visualizing outputs
4. Testing emotion embeddings
5. Preprocessing datasets

```python
# Example notebook usage for experimentation
from models.synthesizer.models.vits import Vits
import torch

# Load model configuration
hps = load_hparams_json("data/ckpt/synthesizer/vits5/config.json")

# Initialize model
model = Vits(
    len(symbols),
    hps["data"]["filter_length"] // 2 + 1,
    hps["train"]["segment_size"] // hps["data"]["hop_length"],
    n_speakers=hps["data"]["n_speakers"],
    **hps["model"])
```

Sources: [vits.ipynb:3-37]()

## Dataset Management

The development workflow often requires working with various datasets. MockingBird provides utilities for downloading, extracting, and preprocessing audio datasets.

```mermaid
flowchart LR
    subgraph "Dataset Processing Pipeline"
        A["download.sh"] --> B["Dataset Downloads"]
        B --> C["extract.sh"]
        C --> D["Extracted Audio Files"]
        D --> E["Preprocessing Scripts"]
        E --> F["Processed Features"]
        F --> G["Training Data"]
    end
    
    subgraph "Dataset Sources"
        H["CN Mirror"] --> A
        I["US Mirror"] --> A
        J["EU Mirror"] --> A
        K["Default Mirror"] --> A
    end
    
    subgraph "Processed Features"
        F --> L["Mel Spectrograms"]
        F --> M["Speaker Embeddings"]
        F --> N["Emotion Embeddings"]
    end
```

The repository includes scripts for downloading common datasets:

1. **Download**: Scripts in `datasets_download/` for different mirrors (CN, US, EU)
2. **Extraction**: `extract.sh` extracts downloaded archives correctly
3. **Preprocessing**: Convert raw audio to model-ready features

Environment variables control dataset handling:
- `DATASET_MIRROR`: Selects download mirror (default, CN, US, EU)
- `FORCE_RETRAIN`: Whether to force retraining regardless of existing models
- `TRAIN_DATASETS`: Space-separated list of datasets to use for training
- `TRAIN_SKIP_EXISTING`: Whether to skip already processed data

Sources: [datasets_download/download.sh:1-9](), [datasets_download/extract.sh:1-30](), [datasets_download/US.txt:1-8](), [Dockerfile:13-13]()

## Debugging Tools and Techniques

### VSCode Debugging Configurations

The repository contains VSCode launch configurations for common development tasks:

```mermaid
flowchart TD
    subgraph "VSCode Debugging"
        A[".vscode/launch.json"] --> B["Python: Web"]
        A --> C["Python: Demo Box"]
        A --> D["Python: Demo Box VC"]
        A --> E["Python: Vocoder Preprocess"]
        A --> F["Python: Vocoder Train"]
        A --> G["Python: Synth Train"]
        A --> H["Python: PPG Convert"]
        A --> I["Python: Vits Train"]
    end
    
    B --> J["web.py"]
    C --> K["demo_toolbox.py"]
    D --> L["demo_toolbox.py -vc"]
    E --> M["control/cli/vocoder_preprocess.py"]
    F --> N["control/cli/vocoder_train.py"]
    G --> O["train.py --type vits"]
    H --> P["run.py for PPG conversion"]
    I --> Q["train.py --type vits"]
```

You can use these configurations to:
1. Launch the web interface with debugger
2. Debug the toolbox interface
3. Debug model training processes
4. Debug preprocessing steps

For example, to debug the web interface:
1. Open VSCode
2. Select the "Python: Web" configuration
3. Start debugging with F5
4. Set breakpoints in `web.py` to examine variables and flow

Sources: [.vscode/launch.json:1-77]()

### Audio Processing Debugging

When developing audio processing features, you can use utility functions for visualizing and debugging:

```python
# Example for debugging audio processing
import matplotlib.pyplot as plt
import librosa.display
import numpy as np
from utils.audio_utils import load_wav_to_torch, spectrogram, spec_to_mel

# Load and visualize waveform
x = np.load("path/to/audio.npy")
plt.figure(figsize=(14, 5))
librosa.display.waveplot(x)

# Generate and visualize spectrogram
audio = torch.from_numpy(x.astype(np.float32))
audio_norm = audio.unsqueeze(0)
spec = spectrogram(audio_norm, 1024, 256, 1024, center=False)
spec = torch.squeeze(spec, 0)
mel = spec_to_mel(spec, 1024, 80, 16000, 0, None)

# Visualize mel spectrogram
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111)
im = ax.imshow(mel, interpolation="none")
```

The audio utilities in `utils/audio_utils.py` provide functions for loading, processing, and visualizing audio data, which are essential for debugging audio-related issues.

Sources: [utils/audio_utils.py:1-99](), [vits.ipynb:410-442]()

### Dataset Debugging

When debugging dataset issues, you can:

1. Examine dataset samples:
```python
dataset = VitsDataset("path/to/metadata.txt", hparams)
text, spec, wav, sid, emo = dataset[0]  # Get first sample
```

2. Inspect data loading and collation:
```python
collate_fn = VitsDatasetCollate()
batch = collate_fn([dataset[i] for i in range(4)])
text_padded, text_lengths, spec_padded, spec_lengths, wav_padded, wav_lengths, sid, emo = batch
```

Sources: [models/synthesizer/vits_dataset.py:1-264]()

## Contributing Best Practices

When contributing to MockingBird:

1. **Test thoroughly**: Use the provided debugging tools to validate your changes
2. **Respect code structure**: Follow the existing modular architecture
3. **Document changes**: Add comments and update documentation
4. **Performance considerations**: Audio processing and machine learning are resource-intensive, so optimize where possible
5. **Backward compatibility**: Ensure your changes don't break existing functionality

## Experimentation with Model Parameters

For model development, the Jupyter notebooks provide an excellent environment for experimentation:

```python
# Example for experimenting with different emotions
txt = "我们将其拓展到文本驱动数字人形象领域"

# Test with different emotion embeddings
tts(txt, emotion='emo-T0055G4906S0052.wav_00.npy', sid=100)  # Normal
tts(txt, emotion='emo-15_4581_20170825202626.wav_00.npy', sid=100)  # Sad
tts(txt, emotion='emo-T0055G2412S0498.wav_00.npy', sid=100)  # Happy
tts(txt, emotion='emo-T0055G1344S0160.wav_00.npy', sid=100)  # Angry
```

Sources: [vits.ipynb:89-109]()

## Conclusion

This document provides an overview of the development process for MockingBird. For more specific information about individual components, refer to the relevant documentation pages:

- [Encoder](#2.1) for details on the encoder component
- [Synthesizer](#2.2) for details on the synthesizer component
- [Vocoder](#2.3) for details on the vocoder component
- [Docker Environment](#7.1) for more detailed Docker setup instructions
- [Debugging](#7.2) for more detailed debugging techniques

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- Dockerfile
- datasets_download/CN.txt
- datasets_download/EU.txt
- datasets_download/US.txt
- datasets_download/datasets.sha256sum
- datasets_download/default.txt
- datasets_download/download.sh
- datasets_download/extract.sh
- docker-compose.yml

</details>



This document provides detailed instructions for setting up and using a Docker environment for MockingBird voice cloning system development. Docker containerization simplifies the development process by providing a consistent environment with all necessary dependencies pre-configured.

For general installation without Docker, see [Installation Guide](#1.2).

## Overview of Docker Setup

MockingBird's Docker environment encapsulates the entire voice cloning system in a container with GPU support, handling all dependencies and providing a consistent development environment. The system uses Docker Compose to manage container configuration, volume mounting, and resource allocation.

```mermaid
flowchart TD
    subgraph "MockingBird Docker Environment"
        A["Docker Compose Config
        (docker-compose.yml)"] --> B["MockingBird Container"]
        C["Dockerfile"] --> B
        B --> D["Web UI (Port 8080)"]
        
        E["Datasets Volume
        (./datasets:/datasets)"] <--> B
        F["Models Volume
        (./synthesizer/saved_models)"] <--> B
        
        B --> G["Training Pipeline"]
        B --> H["Inference Services"]
        
        I["docker-entrypoint.sh"] --> B
    end
```

Sources: [Dockerfile](), [docker-compose.yml]()

## Docker Configuration

### Dockerfile Analysis

The MockingBird Dockerfile builds on the PyTorch base image and sets up all necessary dependencies:

```mermaid
flowchart TD
    A["Base Image:
    pytorch/pytorch:latest"] --> B["Install System Dependencies:
    build-essential, ffmpeg, parallel, aria2"]
    B --> C["Install Python Requirements"]
    C --> D["Copy Project Files to /workspace"]
    D --> E["Configure Volumes:
    /datasets, /workspace/synthesizer/saved_models"]
    E --> F["Set Default Environment Variables"]
    F --> G["Expose Port 8080"]
    G --> H["Set Entrypoint:
    docker-entrypoint.sh"]
```

Sources: [Dockerfile]()

The Dockerfile executes the following key steps:
1. Uses the official PyTorch image as the base
2. Installs system dependencies including build tools and FFmpeg
3. Installs Python requirements
4. Copies the project files to the container
5. Defines volume mounts for datasets and synthesizer models
6. Sets default environment variables for training
7. Exposes port 8080 for the web interface
8. Sets the entrypoint script

### Docker Compose Configuration

The Docker Compose file defines the service configuration:

| Configuration | Value | Description |
|---------------|-------|-------------|
| Image | `mockingbird:latest` | Container image |
| Build context | `.` | Build from current directory |
| Volumes | `./datasets:/datasets` | Maps local datasets directory |
|  | `./synthesizer/saved_models:/workspace/synthesizer/saved_models` | Maps models directory |
| Environment | `DATASET_MIRROR=US` | Dataset download mirror |
|  | `FORCE_RETRAIN=false` | Whether to force retraining |
|  | `TRAIN_DATASETS` | Space-separated list of datasets to train on |
|  | `TRAIN_SKIP_EXISTING=true` | Skip existing trained models |
| Ports | `8080:8080` | Maps container port to host |
| GPU | nvidia device | Enables CUDA GPU access |

Sources: [docker-compose.yml]()

## Environment Variables

MockingBird's Docker setup uses several environment variables to control its behavior:

```mermaid
flowchart TD
    subgraph "Environment Variables"
        A["DATASET_MIRROR"] --> A1["default, US, EU, CN"]
        B["FORCE_RETRAIN"] --> B1["true/false"]
        C["TRAIN_DATASETS"] --> C1["Space-separated list:
        aidatatang_200zh magicdata aishell3 data_aishell"]
        D["TRAIN_SKIP_EXISTING"] --> D1["true/false"]
    end
```

Sources: [Dockerfile](), [docker-compose.yml]()

## Dataset Management

### Dataset Download Process

The Docker environment includes a sophisticated dataset download and extraction system:

```mermaid
flowchart TD
    A["Container Start"] --> B["Execute docker-entrypoint.sh"]
    B --> C["Run download.sh"]
    C --> D["aria2c Download Datasets"]
    D --> E["Verify SHA256 Checksums"]
    E --> F["Run extract.sh"]
    F --> G1["Extract aidatatang_200zh"]
    F --> G2["Extract magicdata"]
    F --> G3["Extract aishell3"]
    F --> G4["Extract data_aishell"]
    G1 --> H["Training Pipeline"]
    G2 --> H
    G3 --> H
    G4 --> H
```

Sources: [datasets_download/download.sh](), [datasets_download/extract.sh]()

### Dataset Mirrors

MockingBird supports multiple download mirrors configured through the `DATASET_MIRROR` environment variable:

| Mirror | File | Description |
|--------|------|-------------|
| default | datasets_download/default.txt | Default OpenSLR URLs |
| US | datasets_download/US.txt | US-based OpenSLR mirrors |
| EU | datasets_download/EU.txt | EU-based OpenSLR mirrors |
| CN | datasets_download/CN.txt | China-based OpenSLR mirrors |

Sources: [datasets_download/default.txt](), [datasets_download/US.txt](), [datasets_download/EU.txt](), [datasets_download/CN.txt]()

## Docker Volume Structure

The MockingBird Docker configuration uses two primary volumes:

```mermaid
flowchart LR
    subgraph "Host Machine"
        A["./datasets/"] --- C{{"Volume Mapping"}}
        B["./synthesizer/saved_models/"] --- D{{"Volume Mapping"}}
    end
    
    subgraph "Docker Container"
        C --- E["/datasets/"]
        D --- F["/workspace/synthesizer/saved_models/"]
    end
```

Sources: [Dockerfile](), [docker-compose.yml]()

## Building and Running

### Building the Docker Image

To build the MockingBird Docker image:

1. Ensure Docker and Docker Compose are installed
2. Clone the MockingBird repository
3. Navigate to the repository root
4. Build the image using Docker Compose

```
docker-compose build
```

### Running the Container

To start the MockingBird container:

```
docker-compose up
```

This will:
1. Start the container
2. Download datasets if not already present
3. Extract datasets if needed
4. Train models if required
5. Launch the web interface on port 8080

Sources: [docker-compose.yml]()

## Development Workflow

When developing with the MockingBird Docker environment, the typical workflow is:

```mermaid
sequenceDiagram
    participant Developer
    participant Container as Docker Container
    participant Datasets as Datasets Volume
    participant Models as Models Volume
    
    Developer->>Container: docker-compose up
    Container->>Datasets: Check for downloaded datasets
    alt Datasets not present
        Container->>Datasets: Download datasets
        Container->>Datasets: Extract datasets
    end
    Container->>Models: Check for existing models
    alt Models not present or FORCE_RETRAIN=true
        Container->>Container: Train models
        Container->>Models: Save trained models
    end
    Container->>Developer: Launch web interface (port 8080)
    Developer->>Container: Interact with system
```

Sources: [docker-compose.yml](), [Dockerfile]()

## .dockerignore Configuration

The `.dockerignore` file is configured to exclude certain files from the Docker build context:

| Pattern | Purpose |
|---------|---------|
| `*/saved_models` | Exclude all saved models |
| `!vocoder/saved_models/pretrained/**` | But include pretrained vocoder models |
| `!encoder/saved_models/pretrained.pt` | And include pretrained encoder model |
| `/datasets` | Exclude datasets directory |

This configuration optimizes build time by excluding large files not needed in the image.

Sources: [.dockerignore]()

## GPU Support

The Docker Compose configuration includes NVIDIA GPU support:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          device_ids: [ '0' ]
          capabilities: [ gpu ]
```

This allows the MockingBird container to access GPU resources for training and inference, which is crucial for performance.

Sources: [docker-compose.yml]()

## Troubleshooting

### Common Issues

1. **GPU Not Detected**: Ensure NVIDIA Docker runtime is installed and configured correctly
2. **Docker Permissions**: You may need to run Docker commands with `sudo` or add your user to the Docker group
3. **Dataset Download Failures**: Try changing the `DATASET_MIRROR` environment variable to a different mirror
4. **Port Conflicts**: If port 8080 is already in use, modify the port mapping in `docker-compose.yml`

### Verification of Dataset Downloads

The system verifies downloaded datasets using SHA256 checksums:

```
echo "Verifying sha256sum..."
parallel --will-cite -a /workspace/datasets_download/datasets.sha256sum "echo -n {} | sha256sum -c"
```

If checksums fail, the datasets may be corrupted and should be re-downloaded.

Sources: [datasets_download/download.sh](), [datasets_download/datasets.sha256sum]()

---

# Page: Debugging

# Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .vscode/launch.json
- models/synthesizer/vits_dataset.py
- utils/audio_utils.py
- utils/modelutils.py
- vits.ipynb

</details>



This page provides tools, techniques, and approaches for diagnosing and resolving issues in the MockingBird voice cloning system. It covers debugging methods for different components of the system, from audio processing to model training, with a focus on practical tools and common troubleshooting scenarios.

## Debugging Tools Overview

MockingBird offers several debugging tools and approaches that target different parts of the system. The diagram below shows the relationships between debugging methods and system components:

```mermaid
flowchart TD
    subgraph "Debugging Approaches"
        IDE["VS Code Debugging"]
        VISU["Visualization Tools"]
        AUDIO["Audio Inspection"]
        VALID["Model Validation"]
        LOG["Logging"]
    end

    subgraph "System Components"
        ENCODER["Encoder"]
        SYNTH["Synthesizer"]
        VOC["Vocoder"]
        PREP["Data Preprocessing"]
        VC["Voice Conversion"]
        WEB["Web Interface"]
        TOOL["Toolbox Interface"]
    end

    IDE -->|"launch.json configs"| ENCODER
    IDE -->|"launch.json configs"| SYNTH
    IDE -->|"launch.json configs"| VOC
    IDE -->|"launch.json configs"| WEB
    IDE -->|"launch.json configs"| TOOL
    IDE -->|"launch.json configs"| VC

    VISU -->|"Jupyter notebook"| SYNTH
    VISU -->|"Spectrograms"| PREP
    
    AUDIO -->|"Value checking"| PREP
    AUDIO -->|"Playback"| VOC
    
    VALID -->|"Path validation"| ENCODER
    VALID -->|"Path validation"| SYNTH
    VALID -->|"Path validation"| VOC
    
    LOG -->|"Print statements"| PREP
    LOG -->|"Min/max values"| AUDIO["Audio Processing"]
```

Sources: [.vscode/launch.json:1-77](), [vits.ipynb:1-546](), [utils/modelutils.py:1-16]()

## IDE-based Debugging with VS Code

MockingBird includes VS Code launch configurations that make it easy to debug different parts of the system. These configurations are defined in `.vscode/launch.json` and provide a consistent way to launch and debug various components.

### Available Debug Configurations

| Configuration Name | Component | Purpose | Command Arguments |
|-------------------|-----------|---------|------------------|
| Python: Web | Web Interface | Debug the web interface | N/A |
| Python: Vocoder Preprocess | Vocoder | Debug preprocessing for vocoder training | Path to audio data |
| Python: Vocoder Train | Vocoder | Debug vocoder training | Mode and data path |
| Python: Demo Box | Toolbox | Debug the desktop toolbox interface | Data directory |
| Python: Demo Box VC | Toolbox | Debug voice conversion in the toolbox | Data directory with `-vc` flag |
| Python: Synth Train | Synthesizer | Debug synthesizer model training | VITS model type |
| Python: PPG Convert | Voice Conversion | Debug PPG-based voice conversion | Model paths and I/O directories |
| Python: Vits Train | VITS Model | Debug VITS model training | VITS model type |

To use these configurations, simply:
1. Open the project in VS Code
2. Go to the "Run and Debug" panel
3. Select the desired configuration from the dropdown
4. Click the "Start Debugging" button or press F5

Sources: [.vscode/launch.json:1-77]()

## Debugging Audio Processing

Audio processing is a critical part of the voice cloning pipeline, and issues in this area can affect the overall quality of the generated speech.

### Audio Value Inspection

The audio processing utilities in MockingBird include built-in debugging features that print warnings when audio values are outside expected ranges:

```mermaid
flowchart TD
    subgraph "Audio Processing Checks"
        INPUT["Input Audio"] --> CHECK["Value Range Check"]
        CHECK -->|"If min < -1.0"| WARN1["Print Warning: min value"]
        CHECK -->|"If max > 1.0"| WARN2["Print Warning: max value"]
        CHECK -->|"Values in range"| PROCESS["Continue Processing"]
        WARN1 --> PROCESS
        WARN2 --> PROCESS
    end
```

These checks appear in several audio processing functions:
- `spectrogram()`: Lines 21-24 check input values
- `mel_spectrogram()`: Lines 65-68 check input values

Sources: [utils/audio_utils.py:20-25](), [utils/audio_utils.py:65-68]()

### Visualizing Audio Data

For deeper debugging of audio processing issues, the codebase includes visualization techniques in Jupyter notebooks:

1. **Waveform visualization** - View the raw audio signal
2. **Spectrogram visualization** - Examine frequency components
3. **Mel-spectrogram visualization** - Inspect the processed mel features

Example of audio visualization flow:

```mermaid
sequenceDiagram
    participant User
    participant Notebook as Jupyter Notebook
    participant Vis as Visualization Functions
    participant Audio as Audio Utilities

    User->>Notebook: Load audio file
    Notebook->>Audio: Process audio
    Audio->>Notebook: Return processed data
    Notebook->>Vis: Plot waveform
    Notebook->>Vis: Generate spectrogram
    Notebook->>Vis: Generate mel-spectrogram
    Vis->>User: Display visualizations
    User->>Notebook: Play audio sample
    Notebook->>User: Playback audio
```

Sources: [vits.ipynb:402-442]()

## Debugging Model Training

### Notebook-based Debugging

The codebase includes Jupyter notebooks that facilitate interactive debugging of model training and inference:

1. **VITS Model Debugging** - The notebook `vits.ipynb` provides an interactive environment for testing and debugging the VITS model
2. **Testing Inference** - The notebook includes functions for testing text-to-speech with emotion control
3. **Emotion Clustering** - Tools for visualizing and debugging emotion embeddings

Example of inference debugging workflow:

```mermaid
flowchart TD
    subgraph "VITS Inference Debugging"
        CONFIG["Load Config File"] --> MODEL["Initialize VITS Model"]
        MODEL --> LOAD["Load Checkpoint"]
        LOAD --> TEST["Test TTS Function"]
        TEST --> VISUALIZE["Visualize Results"]
        TEST --> PLAYBACK["Audio Playback"]
    end
```

Sources: [vits.ipynb:1-140]()

### Training Data Validation

The VITS dataset implementation includes a filtering mechanism that validates training data based on text length:

```mermaid
flowchart TD
    subgraph "VitsDataset._filter()"
        INPUT["Training Metadata"] --> ITERATE["Iterate Through Entries"]
        ITERATE --> CHECK["Check Text Length"]
        CHECK -->|"min_text_len <= len(text) <= max_text_len"| KEEP["Keep Entry"]
        CHECK -->|"Otherwise"| DISCARD["Discard Entry"]
        KEEP --> OUTPUT["Filtered Metadata"]
    end
```

This filtering helps prevent issues during training by ensuring that all text samples are within the expected length range.

Sources: [models/synthesizer/vits_dataset.py:43-60]()

## Error Handling and Validation

### Model Path Validation

The system includes a validation mechanism that checks if model paths exist before attempting to use them:

```mermaid
flowchart TD
    subgraph "check_model_paths()"
        START["Application Start"] --> CHECK_ENCODER["Check Encoder Path"]
        CHECK_ENCODER -->|"Valid"| RETURN["Continue Execution"]
        CHECK_ENCODER -->|"Invalid"| CHECK_SYNTH["Check Synthesizer Path"]
        CHECK_SYNTH -->|"Valid"| RETURN
        CHECK_SYNTH -->|"Invalid"| CHECK_VOC["Check Vocoder Path"]
        CHECK_VOC -->|"Valid"| RETURN
        CHECK_VOC -->|"Invalid"| ERROR["Print Error Message"]
        ERROR --> EXIT["Exit Program"]
    end
```

This fail-fast approach prevents runtime errors that would occur when attempting to load non-existent models.

Sources: [utils/modelutils.py:3-16]()

## Common Issues and Solutions

### Audio Processing Issues

1. **Audio Value Range Warnings**
   - **Symptom**: Console warnings about min/max audio values
   - **Cause**: Input audio may be improperly normalized
   - **Solution**: Check the audio preprocessing pipeline and ensure proper normalization

2. **Empty or Silent Generated Audio**
   - **Symptom**: Generated audio contains only silence
   - **Cause**: Often due to issues in the vocoder or mel-spectrogram generation
   - **Solution**: Use the visualization tools to check intermediate spectrograms

### Data Pipeline Issues

1. **Missing or Invalid Files**
   - **Symptom**: Errors about missing files during dataset loading
   - **Cause**: Incomplete dataset preprocessing or incorrect paths
   - **Solution**: Verify dataset structure and rerun preprocessing if needed

2. **Dataset Filtering**
   - **Symptom**: Dataset size is unexpectedly small after filtering
   - **Cause**: Text length constraints might be too strict
   - **Solution**: Check `min_text_len` and `max_text_len` parameters in dataset configuration

### Model Training Issues

1. **CUDA Out of Memory**
   - **Symptom**: Training crashes with CUDA memory errors
   - **Cause**: Batch size too large or model too complex for available GPU memory
   - **Solution**: Reduce batch size or use gradient accumulation

2. **Monotonic Alignment Crashes**
   - **Symptom**: Training crashes during alignment computation
   - **Cause**: Usually related to phoneme sequence issues
   - **Solution**: Check text preprocessing and ensure proper pinyin conversion

Sources: [vits.ipynb:358-363](), [models/synthesizer/vits_dataset.py:43-60]()

## Debugging Visualization Tools

MockingBird includes several visualization approaches to help with debugging:

### Audio Feature Visualization

```mermaid
flowchart TD
    subgraph "Audio Feature Visualization"
        LOAD["Load Audio File"] --> WAVE["Waveform Plot"]
        LOAD --> STFT["STFT Computation"]
        STFT --> SPEC["Spectrogram Visualization"]
        LOAD --> MEL["Mel-Spectrogram Extraction"]
        MEL --> MELPLOT["Mel-Spectrogram Visualization"]
    end
```

These visualizations are particularly useful for diagnosing issues in audio preprocessing and model output.

Sources: [vits.ipynb:402-442]()

### Emotion Embedding Analysis

For debugging emotion-related issues, the system provides tools for analyzing emotion embeddings:

```mermaid
flowchart TD
    subgraph "Emotion Embedding Analysis"
        COLLECT["Collect Emotion Embeddings"] --> CLUSTER["Apply Clustering Algorithm"]
        CLUSTER --> VISUALIZE["Visualize Clusters"]
        VISUALIZE --> SAMPLE["Sample Audio from Each Cluster"]
        SAMPLE --> PLAY["Play Samples for Evaluation"]
    end
```

This workflow helps identify issues with emotion embeddings or emotion transfer in generated speech.

Sources: [vits.ipynb:449-517]()

## Integrating with External Debugging Tools

Besides the built-in debugging capabilities, MockingBird can be integrated with external debugging and profiling tools:

1. **Python Debugger (pdb)** - Insert `import pdb; pdb.set_trace()` at critical points in the code
2. **Tensor Board** - For visualizing training metrics and model graphs
3. **Memory Profilers** - For diagnosing memory leaks and optimizing memory usage

When using these tools, make sure to remove or disable them before deploying to production to avoid performance impacts.
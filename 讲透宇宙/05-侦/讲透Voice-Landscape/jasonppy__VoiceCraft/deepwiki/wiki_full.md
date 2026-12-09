# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RealEdit.txt](RealEdit.txt)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)

</details>



VoiceCraft is a token infilling neural codec language model designed for zero-shot speech editing and text-to-speech (TTS) synthesis. It allows users to clone or edit voices with only a few seconds of reference audio, achieving state-of-the-art performance on both speech editing and zero-shot TTS on in-the-wild audio data, including audiobooks, internet videos, and podcasts.

This document provides a technical overview of the VoiceCraft system architecture, its core components, and how they interact. For detailed setup instructions, see [Getting Started](#2), for information about user interfaces see [User Interfaces](#3), and for specific task guides see [Working with VoiceCraft](#5).

## System Capabilities

VoiceCraft enables two primary capabilities:

1. **Zero-Shot Text-to-Speech**: Generate speech in an unseen voice with only a short reference sample
2. **Speech Editing**: Edit existing speech audio while preserving the speaker's voice characteristics

These capabilities are achieved through a neural codec language model architecture that performs token infilling operations on quantized audio representations.

Sources: [README.md:5-8](), [models/voicecraft.py:90-96]()

## Core Architecture Overview

```mermaid
graph TD
    subgraph "Core Model Components"
        VC["VoiceCraft Model\n(Neural Codec Language Model)"]
        TEmb["Text Embedding"]
        AEmb["Audio Embedding"]
        MEmb["Mask Embedding"]
        TPos["Text Positional Embedding"]
        APos["Audio Positional Embedding"]
        Dec["Transformer Decoder"]
        Pred["Prediction Layer"]
    end

    subgraph "External Components"
        Enc["Audio Encoder (EnCodec)"]
        TextProc["Text Processor (Phonemizer)"]
        MFA["Montreal Forced Aligner"]
        Whisper["Whisper (Transcription)"]
    end

    subgraph "Data Representation"
        AT["Audio Tokens"]
        TT["Text/Phoneme Tokens"]
        MT["Mask Tokens"]
    end

    Audio[/"Input Audio"/] --> Whisper
    Whisper --> Transcript[/"Transcript"/]
    Transcript --> MFA
    Audio --> Enc
    Enc --> AT
    Transcript --> TextProc
    TextProc --> TT

    AT --> AEmb
    TT --> TEmb
    MT --> MEmb

    TEmb --> Dec
    AEmb --> Dec
    MEmb --> Dec
    TPos --> Dec
    APos --> Dec

    Dec --> Pred
    Pred --> Generated[/"Generated Audio Tokens"/]
    Generated --> Enc
    Enc -- "Decode" --> OutputAudio[/"Output Audio"/]
```

VoiceCraft is built around a transformer-based neural codec language model that operates on discrete tokens representing both text and audio. This architecture enables the model to understand the relationship between text and speech, allowing it to generate or modify audio while maintaining voice characteristics.

The core model uses a transformer decoder architecture with specialized embeddings for text, audio, and mask tokens, along with positional encodings. The model is trained to predict audio tokens based on context, which enables it to perform speech editing through token infilling, and voice cloning through conditioned generation.

Sources: [models/voicecraft.py:90-195](), [models/voicecraft.py:406-471]()

## Data Flow: Voice Cloning and Speech Editing

```mermaid
flowchart LR
    subgraph "Processing Pipeline"
        direction TB
        RefAudio[/"Reference Audio"/]
        TextInput[/"Target Text"/]
        OrigAudio[/"Original Audio"/]
        EditText[/"Edited Text"/]
        
        subgraph "Common Processing"
            Transcribe["transcribe()"]
            Align["align()"]
            ExtractPrompt["extract_prompt()"]
        end
        
        subgraph "TTS Path"
            Phonemize["phonemize()"]
            TTS_Inference["inference_tts()"]
        end
        
        subgraph "Edit Path"
            CreateMask["create_mask()"]
            Edit_Inference["inference()"]
        end
    end
    
    RefAudio --> Transcribe
    Transcribe --> Align
    Align --> ExtractPrompt
    
    TextInput --> Phonemize
    ExtractPrompt --> TTS_Inference
    Phonemize --> TTS_Inference
    TTS_Inference --> TTSOutput[/"Generated Audio"/]
    
    OrigAudio --> Transcribe
    EditText --> CreateMask
    ExtractPrompt --> Edit_Inference
    CreateMask --> Edit_Inference
    Edit_Inference --> EditedOutput[/"Edited Audio"/]
```

The data flow for both zero-shot TTS and speech editing follows similar paths with some key differences:

### Common Processing
1. **Audio Transcription**: The reference audio is transcribed using Whisper/WhisperX
2. **Text-Audio Alignment**: The transcript is aligned with the audio using Montreal Forced Aligner
3. **Prompt Extraction**: A voice prompt is extracted from the reference audio to capture voice characteristics

### TTS-Specific Processing
1. **Text Tokenization**: The target text is converted to phoneme tokens
2. **Inference**: The VoiceCraft model generates audio tokens conditioned on the voice prompt and target text
3. **Audio Decoding**: The generated audio tokens are decoded into waveform using EnCodec

### Speech Editing-Specific Processing
1. **Mask Creation**: Regions to edit are identified and masked
2. **Inference with Infilling**: The model fills in the masked regions while maintaining context from surrounding audio
3. **Audio Decoding**: The combined original and generated audio tokens are decoded

Sources: [models/voicecraft.py:561-906](), [models/voicecraft.py:908-1067]()

## Model Variants and Components

VoiceCraft offers multiple model variants with different parameter sizes and optimization focuses:

| Model Name | Parameters | Optimized For | Description |
|------------|------------|---------------|-------------|
| giga330M | 330M | General purpose | Base model trained on Gigaspeech |
| giga830M | 830M | General purpose | Larger model with improved quality |
| 330M_TTSEnhanced | 330M | TTS | Fine-tuned for TTS on Gigaspeech and Librilight |
| 830M_TTSEnhanced | 830M | TTS | Larger model fine-tuned for TTS |

The VoiceCraft model consists of several key components:

```mermaid
classDiagram
    class VoiceCraft {
        +__init__(args)
        +forward(batch)
        +inference(x, x_lens, y, mask_interval, ...)
        +inference_tts(x, x_lens, y, ...)
        -prepare_mask_intervals(y_lens)
        -rearrange(y, non_mask_intervals, mask_intervals)
        -shift(rearranged_y)
        -insert_mask(shifted_y)
        -embed_y(cated_y, mask_position, mask_value)
        -dec_forward(x_input, x_lens, ...)
    }
    
    class DelayedPatternProvider {
        +get_pattern(seq_len)
    }
    
    class TokenEmbedding {
        +forward(x)
    }
    
    class SinePositionalEmbedding {
        +forward(x)
    }
    
    class TransformerEncoder {
        +forward(src, mask)
    }
    
    VoiceCraft --> DelayedPatternProvider : uses
    VoiceCraft --> TokenEmbedding : text_embedding
    VoiceCraft --> TokenEmbedding : audio_embedding
    VoiceCraft --> SinePositionalEmbedding : text_positional_embedding
    VoiceCraft --> SinePositionalEmbedding : audio_positional_embedding
    VoiceCraft --> TransformerEncoder : decoder
```

The `VoiceCraft` class is the main model implementation, containing methods for both training and inference. It integrates with external components like EnCodec for audio tokenization and the Montreal Forced Aligner for text-audio alignment.

Sources: [models/voicecraft.py:90-196](), [README.md:30-31]()

## Deployment and Usage Options

VoiceCraft provides multiple deployment and usage options to suit different needs:

```mermaid
flowchart TD
    User([User]) --> Choice{"Choose Interface"}
    
    Choice -->|Web UI| Gradio["Gradio Web Interface\n(gradio_app.py)"]
    Choice -->|Notebooks| Jupyter["Jupyter Notebooks\n(inference_tts.ipynb\ninference_speech_editing.ipynb)"]
    Choice -->|Command Line| CLI["Command Line Interface\n(tts_demo.py\nspeech_editing_demo.py)"]
    Choice -->|Production| Production
    
    Production -->|Docker| Docker["Docker Container\n(Dockerfile)"]
    Production -->|Cloud| Cog["Cog Deployment\n(cog.yaml)"]
    
    Gradio --> Model
    Jupyter --> Model
    CLI --> Model
    Docker --> Model
    Cog --> Model
    
    subgraph "VoiceCraft Model"
        Model["VoiceCraft Model\n(models/voicecraft.py)"]
    end
```

### User Interfaces

1. **Gradio Web Interface**: A user-friendly web interface for interactive use
2. **Jupyter Notebooks**: Interactive notebooks for more flexible experimentation
3. **Command Line Interface**: Standalone scripts for integration into other workflows
4. **Docker Container**: Containerized deployment for consistent environments
5. **Cog Deployment**: Production-ready deployment using Cog

Each interface provides access to the core VoiceCraft functionality while catering to different use cases and technical requirements.

Sources: [README.md:10-17](), [README.md:134-148](), [README.md:55-62]()

## Training and Fine-tuning

VoiceCraft models can be trained from scratch or fine-tuned on custom datasets. The training process is managed by the `Trainer` class, which handles:

- Model initialization and loading
- Dataset preparation and loading
- Optimization with various schedulers
- Distributed training across multiple GPUs
- Model validation and checkpointing

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction TB
        data[/"Training Data\n(Gigaspeech, etc.)"/] --> prep["Data Preparation\n(phonemize_encodec_encode_hf.py)"]
        prep --> train["Model Training\n(Trainer class)"]
        train --> validate["Validation"]
        validate --> ckpt["Save Checkpoint"]
        ckpt --> |"Continue Training"| train
        ckpt --> |"Complete"| final["Final Model"]
    end
    
    subgraph "Training Components"
        direction TB
        Trainer["Trainer Class"]
        Optimizer["Optimizer\n(AdamW/ScaledAdam)"]
        Scheduler["Learning Rate Scheduler"]
        DistTraining["Distributed Training"]
    end
    
    Trainer --> Optimizer
    Trainer --> Scheduler
    Trainer --> DistTraining
```

To train or fine-tune VoiceCraft:

1. Prepare audio data and transcripts
2. Extract EnCodec codes and phoneme sequences
3. Create a training manifest
4. Configure the training parameters
5. Run the training script

Sources: [steps/trainer.py:21-468](), [README.md:177-216]()

## Integration with External Systems

VoiceCraft integrates with several external systems and libraries:

1. **EnCodec**: Used for audio tokenization and reconstruction
2. **Montreal Forced Aligner**: For aligning text with audio
3. **Whisper/WhisperX**: For automatic speech recognition and transcription
4. **Phonemizer**: For converting text to phoneme sequences

These integrations allow VoiceCraft to provide end-to-end solutions for speech editing and TTS tasks.

Sources: [README.md:101-120](), [models/voicecraft.py:562-588]()

## Implementation Details

### Token Infilling Approach

VoiceCraft implements a token infilling approach for speech editing and generation. This involves:

1. **Tokenization**: Converting audio to discrete tokens using EnCodec
2. **Masking**: Marking regions for generation/replacement
3. **Infilling**: Generating new tokens for the masked regions
4. **Decoding**: Converting tokens back to audio

The infilling process uses a transformer decoder architecture with causal self-attention, allowing the model to consider both preceding and following context when generating new content.

Sources: [models/voicecraft.py:198-304](), [models/voicecraft.py:376-386]()

### Key Model Parameters

VoiceCraft models are configured with several key parameters:

- **Number of codebooks**: Typically 4, controlling audio representation detail
- **Audio vocabulary size**: Size of the audio token vocabulary per codebook
- **Text vocabulary size**: Size of the phoneme token vocabulary
- **Model dimension**: Hidden dimension of the transformer model
- **Number of heads**: Number of attention heads
- **Number of layers**: Depth of the transformer decoder

These parameters can be adjusted to balance model quality and computational requirements.

Sources: [models/voicecraft.py:103-136]()

## Conclusion

VoiceCraft represents a powerful, flexible system for speech editing and zero-shot TTS. Its neural codec language model architecture enables high-quality voice cloning and editing with minimal reference audio. The system's modular design and multiple interface options make it adaptable to a wide range of use cases and deployment scenarios.

For more detailed information about specific aspects of VoiceCraft, refer to the other sections of this wiki.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)
- [start-jupyter.bat](start-jupyter.bat)
- [start-jupyter.sh](start-jupyter.sh)

</details>



This page provides a comprehensive guide to getting started with VoiceCraft, a neural codec language model for zero-shot speech editing and text-to-speech capabilities. You'll learn how to set up the system and run your first inferences using various deployment methods. For detailed information on how to use VoiceCraft for specific tasks, see [Working with VoiceCraft](#5).

## Installation Options

VoiceCraft can be deployed in multiple ways depending on your requirements and technical environment. Below are the available installation options, with instructions for each.

### Installation Option Comparison

| Method | Ease of Setup | Performance | Customization | Best For |
|--------|---------------|-------------|---------------|----------|
| Google Colab | ★★★★★ (Easiest) | ★★★☆☆ | ★★☆☆☆ | Quick testing, no local GPU |
| Docker | ★★★★☆ | ★★★★☆ | ★★★☆☆ | Isolated environment, easy setup |
| Direct Installation | ★★☆☆☆ | ★★★★★ | ★★★★★ | Development, custom training |
| Command Line | ★★★☆☆ | ★★★★★ | ★★★★☆ | Integration with other projects |

### Installation Methods Diagram

```mermaid
flowchart TD
    subgraph "Installation Options"
        Colab["Google Colab Notebooks
        - No setup required
        - GPU provided"]
        
        Docker["Docker Container
        - Isolated environment
        - Cross-platform"]
        
        Direct["Direct Installation
        - Full control
        - Development environment"]
        
        CLI["Command Line Scripts
        - Integration with other projects
        - Scriptable automation"]
    end
    
    User(["New User"]) --> NeedsGPU{"Need local GPU?"}
    NeedsGPU -->|"No"| Colab
    NeedsGPU -->|"Yes"| UseCase{"Use Case?"}
    
    UseCase -->|"Quick start"| Docker
    UseCase -->|"Development"| Direct
    UseCase -->|"Integration"| CLI
    
    Docker --> DockerSteps["1. Build image
    2. Run container
    3. Access Jupyter"]
    
    Direct --> DirectSteps["1. Install dependencies
    2. Setup environment
    3. Download models"]
    
    CLI --> CLISteps["1. Install dependencies
    2. Run scripts directly"]
    
    Colab --> ColabSteps["1. Open notebook
    2. Run cells"]
```

Sources: [README.md:10-21](), [start-jupyter.sh:1-20](), [start-jupyter.bat:1-30]()

## Setup Instructions

### Google Colab (Quickest Start)

The simplest way to try VoiceCraft without any local setup is through Google Colab notebooks:

1. For Speech Editing, open the [Speech Editing Colab notebook](https://colab.research.google.com/drive/1FV7EC36dl8UioePY1xXijXTMl7X47kR_)
2. For Text-to-Speech, open the [TTS Inference Colab notebook](https://colab.research.google.com/drive/1lch_6it5-JpXgAQlUTRRI2z2_rk5K67Z)
3. Follow the instructions in the notebooks to run the cells sequentially

Sources: [README.md:47-53]()

### Docker Setup

Using Docker provides an isolated environment with all dependencies pre-configured:

1. Clone the repository:
   ```bash
   git clone https://github.com/jasonppy/VoiceCraft.git
   cd VoiceCraft
   ```

2. Build the Docker image:
   ```bash
   docker build --tag "voicecraft" .
   ```

3. Start the container:
   - On Linux: `./start-jupyter.sh`
   - On Windows: `start-jupyter.bat`

4. Open the URL shown in the Docker logs:
   ```bash
   docker logs jupyter
   ```

5. In your browser, navigate to the provided Jupyter URL and open `inference_tts.ipynb` or `inference_speech_editing.ipynb`

Sources: [README.md:64-98](), [start-jupyter.sh:1-20](), [start-jupyter.bat:1-30]()

### Direct Installation

For development or custom training, installing directly provides the most flexibility:

1. Create and activate a conda environment:
   ```bash
   conda create -n voicecraft python=3.9.16
   conda activate voicecraft
   ```

2. Install dependencies:
   ```bash
   pip install -e git+https://github.com/facebookresearch/audiocraft.git@c5157b5bf14bf83449c17ea1eeb66c19fb4bc7f0#egg=audiocraft
   pip install xformers==0.0.22
   pip install torchaudio==2.0.2 torch==2.0.1
   
   # System dependencies
   apt-get install ffmpeg
   apt-get install espeak-ng
   
   # Python packages
   pip install tensorboard==2.16.2
   pip install phonemizer==3.2.1
   pip install datasets==2.16.0
   pip install torchmetrics==0.11.1
   pip install huggingface_hub==0.22.2
   
   # Montreal Forced Aligner
   conda install -c conda-forge montreal-forced-aligner=2.2.17 openfst=1.8.2 kaldi=5.5.1068
   mfa model download dictionary english_us_arpa
   mfa model download acoustic english_us_arpa
   
   # For notebooks
   conda install -n voicecraft ipykernel --no-deps --force-reinstall
   ```

3. For exact package versions, refer to the `environment.yml` file in the repository

Sources: [README.md:100-128](), [environment.yml:1-417]()

### Command Line Usage

For integration with other projects or scripting automation:

1. Complete the [Direct Installation](#direct-installation) steps
2. Use the provided script files:
   ```bash
   # For TTS
   python tts_demo.py [arguments]
   
   # For speech editing
   python speech_editing_demo.py [arguments]
   ```
3. Run with `-h` flag to see available command-line options:
   ```bash
   python tts_demo.py -h
   ```

Sources: [README.md:55-62]()

## Running the Gradio Web Interface

VoiceCraft provides a user-friendly web interface using Gradio:

1. Install additional dependencies (after Direct Installation):
   ```bash
   apt-get install -y espeak espeak-data libespeak1 libespeak-dev
   apt-get install -y festival*
   apt-get install -y build-essential
   apt-get install -y flac libasound2-dev libsndfile1-dev vorbis-tools
   apt-get install -y libxml2-dev libxslt-dev zlib1g-dev
   pip install -r gradio_requirements.txt
   ```

2. Run the Gradio server:
   ```bash
   python gradio_app.py
   ```

3. Access the interface at http://127.0.0.1:7860

Sources: [README.md:132-152]()

## VoiceCraft Workflow

The following diagram illustrates the typical workflow for using VoiceCraft for both zero-shot TTS and speech editing tasks:

```mermaid
graph TD
    subgraph "Input Preparation"
        Audio["Reference Audio"] -->|"Upload"| Transcribe["Transcription
        (Whisper)"]
        
        Transcribe --> Align["Text-Audio Alignment
        (Montreal Forced Aligner)"]
        
        Audio --> Encode["Audio Encoding
        (Encodec)"]
        
        Align --> Extract["Extract Voice Prompt"]
        Encode --> Extract
    end
    
    subgraph "Task Selection"
        Extract --> TTSTask["Zero-shot TTS"]
        Extract --> EditTask["Speech Editing"]
        
        TargetText["Target Text"] --> Tokenize["Text Tokenization
        (Phonemizer)"]
        
        Tokenize --> TTSTask
        Tokenize --> EditTask
        OrigAudio["Original Audio (for editing)"] --> EditTask
    end
    
    subgraph "Inference"
        TTSTask --> TTSInference["inference_tts.py"]
        EditTask --> EditInference["inference_speech_editing.py"]
        
        TTSInference --> GenAudio["Generated Audio"]
        EditInference --> EditedAudio["Edited Audio"]
    end
```

Sources: [README.md:129-131]()

## Model Selection

VoiceCraft offers several model variants with different capabilities:

| Model | Size | Features | Best For |
|-------|------|----------|----------|
| giga330M | 330M parameters | Base model | General purpose |
| giga830M | 830M parameters | Larger model | Higher quality |
| 330M_TTSEnhanced | 330M parameters | Finetuned for TTS | Better TTS quality |
| 830M_TTSEnhanced | 830M parameters | Finetuned for TTS | Best TTS quality |

The models are available on Hugging Face at https://huggingface.co/pyp1/VoiceCraft/tree/main.

Note: When using TTS Enhanced models, ensure the maximum prompt + generation length ≤ 16 seconds.

Sources: [README.md:26-32]()

## Basic Usage Examples

Once you have VoiceCraft set up, you can run inference in several ways:

### Using Notebooks

The repository provides two primary notebook examples:
- `inference_tts.ipynb` - For text-to-speech generation
- `inference_speech_editing.ipynb` - For speech editing

Open these notebooks in your Jupyter environment and follow the instructions within.

### Using the Gradio Interface

The Gradio interface provides a user-friendly way to use VoiceCraft:

1. Select your model
2. Load the model
3. Upload/record reference audio for transcription
4. Optionally adjust parameters
5. Run inference
6. For long text, use the "Long TTS mode"

Sources: [README.md:154-169]()

## Code Architecture

The following diagram shows the key code components involved in the VoiceCraft workflow:

```mermaid
graph TD
    subgraph "Frontend Interfaces"
        gradio["gradio_app.py
        Web interface"]
        
        notebooks["inference_tts.ipynb
        inference_speech_editing.ipynb
        Jupyter notebooks"]
        
        cli["tts_demo.py
        speech_editing_demo.py
        Command line scripts"]
    end
    
    subgraph "Core Components"
        model["models/voicecraft.py
        Neural codec language model"]
        
        tokenizers["data/tokenizer.py
        Text tokenization"]
        
        inference["inference_tts_scale.py
        Inference engine"]
    end
    
    subgraph "Data Processing"
        mfa["Montreal Forced Aligner
        Text-audio alignment"]
        
        encodec["Audio Tokenizer
        (Encodec)"]
        
        phonemizer["Phonemizer
        Text processing"]
    end
    
    gradio --> model
    notebooks --> inference
    cli --> inference
    
    model --> tokenizers
    inference --> model
    inference --> encodec
    inference --> phonemizer
    
    tokenizers --> phonemizer
    model --> encodec
```

Sources: [README.md:129-131]()

## Next Steps

Now that you've set up VoiceCraft, you can explore its capabilities for different tasks:

- For detailed usage of the web interface, see [Gradio Web Interface](#3.1)
- To learn how to perform zero-shot text-to-speech, see [Zero-Shot Text-to-Speech](#5.1)
- For speech editing capabilities, see [Speech Editing](#5.2)
- To generate longer audio outputs, see [Long-Form Text-to-Speech](#5.3)
- For advanced usage including training and fine-tuning, see [Advanced Usage](#6)

Sources: [README.md:5-9]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [environment.yml](environment.yml)
- [start-jupyter.bat](start-jupyter.bat)
- [start-jupyter.sh](start-jupyter.sh)
- [z_scripts/e830M_ft.sh](z_scripts/e830M_ft.sh)

</details>



This document provides detailed instructions for installing and setting up VoiceCraft, a neural codec language model designed for zero-shot speech editing and text-to-speech synthesis. Following these instructions will prepare your environment to run VoiceCraft's inference capabilities, demo scripts, and web interface.

For information about using VoiceCraft after installation, see the [Quick Start Guide](#2.2).

## Installation Methods Overview

VoiceCraft supports multiple installation approaches:

```mermaid
flowchart TD
    User["User"] --> Decision["Installation Decision"]
    
    Decision -->|"Recommended"| Docker["Docker Installation"]
    Decision -->|"Alternative"| Conda["Direct Conda Installation"]
    
    Docker --> DockerBuild["Build Image from Dockerfile"]
    DockerBuild --> DockerRun["Run Container Script"]
    DockerRun --> JupyterAccess["Access Jupyter Interface"]
    
    Conda --> CondaEnv["Create Environment from YAML"]
    CondaEnv --> CondaDeps["Install Additional Dependencies"]
    CondaDeps --> RunDemo["Run Demo Scripts Directly"]
    
    JupyterAccess --> RunNotebooks["Run Jupyter Notebooks"]
    
    RunNotebooks --> Success["Working VoiceCraft Environment"]
    RunDemo --> Success
```

Sources:
- [Dockerfile]()
- [environment.yml]()
- [start-jupyter.sh]()
- [start-jupyter.bat]()

## Prerequisites

Before installing VoiceCraft, ensure your system meets these requirements:

| Requirement Type | Specifications |
|------------------|----------------|
| **Hardware** | • CUDA-capable NVIDIA GPU<br>• 8GB+ VRAM (16GB+ recommended for 830M models)<br>• 16GB+ system RAM |
| **Software (Docker)** | • Docker with NVIDIA Container Toolkit<br>• Git |
| **Software (Conda)** | • Conda or Miniconda<br>• Git<br>• CUDA toolkit compatible with PyTorch 2.0.1 |

Sources:
- [Dockerfile:5-8]()
- [start-jupyter.sh:2-4]()

## Docker Installation (Recommended)

Docker installation provides the most consistent experience across different systems and isolates the VoiceCraft environment from your system dependencies.

### Installation Steps

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/jasonppy/VoiceCraft
   cd VoiceCraft
   ```

2. **Build the Docker Image**:
   ```bash
   docker build -t voicecraft .
   ```
   This process creates a container with all required dependencies as defined in the Dockerfile.

3. **Run the Docker Container**:

   **For Linux/macOS**:
   ```bash
   chmod +x start-jupyter.sh
   ./start-jupyter.sh
   ```

   **For Windows**:
   ```bash
   start-jupyter.bat
   ```

4. **Access Jupyter Notebook**:
   - For Linux/macOS: Check `docker logs jupyter` to find the URL and token
   - For Windows: Access http://localhost:8888/?token=mytoken

```mermaid
flowchart TD
    subgraph "DockerContainer"
        JupyterLab["Jupyter Lab\n(Port 8888)"]
        GradioUI["Gradio Web UI\n(Port 7860)"]
        CondaEnv["Conda Environment\n(voicecraft)"]
        MFA["Montreal Forced Aligner"]
        PyTorch["PyTorch 2.0.1 + CUDA"]
        Audiocraft["Audiocraft Library"]
    end
    
    User["User Browser"] --> JupyterLab
    User --> GradioUI
    JupyterLab --> CondaEnv
    GradioUI --> CondaEnv
    CondaEnv --> MFA
    CondaEnv --> PyTorch
    CondaEnv --> Audiocraft
```

Sources:
- [Dockerfile:1-29]()
- [start-jupyter.sh:6-19]()
- [start-jupyter.bat:5-17]()

## Direct Installation with Conda

If you prefer installing directly without Docker, follow these steps:

### Installation Steps

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/jasonppy/VoiceCraft
   cd VoiceCraft
   ```

2. **Create and Activate the Conda Environment**:
   ```bash
   # Create environment from the provided YAML file
   conda env create -f environment.yml

   # Activate the environment
   conda activate voicecraft
   ```

3. **Install Additional Dependencies**:
   
   The core dependencies defined in the Dockerfile that might not be included in the environment.yml:

   ```bash
   # Install Montreal Forced Aligner and models
   conda install -c conda-forge montreal-forced-aligner=2.2.17 openfst=1.8.2 kaldi=5.5.1068
   mfa model download dictionary english_us_arpa
   mfa model download acoustic english_us_arpa

   # Install AudioCraft
   pip install -e git+https://github.com/facebookresearch/audiocraft.git@c5157b5bf14bf83449c17ea1eeb66c19fb4bc7f0#egg=audiocraft

   # Install important packages with specific versions
   pip install xformers==0.0.22
   pip install torch==2.0.1
   pip install torchaudio==2.0.2
   pip install tensorboard==2.16.2
   pip install phonemizer==3.2.1
   pip install datasets==2.16.0
   pip install torchmetrics==0.11.1
   pip install huggingface_hub==0.22.2
   ```

Sources:
- [environment.yml:1-417]()
- [Dockerfile:12-24]()
- [z_scripts/e830M_ft.sh:1-3]()

## System Component Architecture

After installation, your VoiceCraft environment will contain these components:

```mermaid
flowchart TD
    subgraph "UserInterfaces"
        Notebooks["Jupyter Notebooks\ninference_tts.ipynb\ninference_speech_editing.ipynb"]
        Demo["Demo Scripts\ntts_demo.py"]
        GradioApp["Gradio Web Interface\ngradio_app.py"]
    end
    
    subgraph "CoreComponents"
        VoiceCraftModel["VoiceCraft Model\nmodels/voicecraft.py"]
        EncodecTokenizer["Audio Tokenizer\n(Encodec)"]
        TextTokenizer["Text/Phoneme Tokenizer\ndata/tokenizer.py"]
        MFA["Montreal Forced Aligner\n(MFA)"]
    end
    
    subgraph "ExternalDependencies"
        PyTorch["PyTorch 2.0.1"]
        TorchAudio["TorchAudio 2.0.2"]
        AudioCraft["AudioCraft Library"]
    end
    
    Notebooks --> VoiceCraftModel
    Demo --> VoiceCraftModel
    GradioApp --> VoiceCraftModel
    
    VoiceCraftModel --> EncodecTokenizer
    VoiceCraftModel --> TextTokenizer
    VoiceCraftModel --> MFA
    
    EncodecTokenizer --> AudioCraft
    TextTokenizer --> AudioCraft
    
    AudioCraft --> PyTorch
    AudioCraft --> TorchAudio
```

Sources:
- [Dockerfile:10-24]()
- [environment.yml:264-416]()

## Verification

After installation, verify that VoiceCraft is working correctly:

### For Docker Installation

1. In the Jupyter interface (http://localhost:8888), navigate to the `work` directory
2. Open one of the notebook demos like `inference_tts.ipynb`
3. Run the cells to perform text-to-speech generation

### For Direct Installation

Run one of the demo scripts:
```bash
python tts_demo.py --help
```

## Troubleshooting

Below are solutions to common installation issues:

### Docker-related Issues

| Issue | Solution |
|-------|----------|
| NVIDIA Container Toolkit not working | Install/verify with: `sudo apt-get install nvidia-container-toolkit` (Linux) or see start-jupyter.sh for guidance |
| Port conflicts | Edit ports in start scripts if 8888 or 7860 are already in use |
| Docker build fails | Check internet connection, Docker daemon status, and GPU availability |
| "No such container" error | The container may not exist yet; the start script will create it |

### Conda-related Issues

| Issue | Solution |
|-------|----------|
| Environment creation fails | Try `conda clean --all` and retry, or install dependencies incrementally |
| Package conflicts | Create a fresh environment and install minimal dependencies first |
| CUDA/GPU errors | Ensure NVIDIA drivers are compatible with PyTorch 2.0.1 |
| MFA installation issues | Install with specific versions: `conda install -c conda-forge montreal-forced-aligner=2.2.17 openfst=1.8.2 kaldi=5.5.1068` |

Sources:
- [Dockerfile:12-15]()
- [start-jupyter.sh:2-4]()

## Additional Setup Notes

- The Docker container exposes two ports:
  - Port 8888: Jupyter Lab interface
  - Port 7860: Gradio web interface (accessed after starting the Gradio app)

- For GPU access, ensure the NVIDIA Container Toolkit is properly installed and configured as mentioned in the [start-jupyter.sh:2-4]() script.

- If you need to customize the environment further, you can modify the Dockerfile or environment.yml file before building/creating the environment.

After completing the installation, proceed to the [Quick Start Guide](#2.2) to begin using VoiceCraft.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/5895_34622_000026_000002.wav](demo/5895_34622_000026_000002.wav)
- [demo/temp/mfa_alignments/5895_34622_000026_000002.csv](demo/temp/mfa_alignments/5895_34622_000026_000002.csv)
- [tts_demo.py](tts_demo.py)

</details>



This guide provides step-by-step instructions for quickly testing VoiceCraft's primary functionalities: zero-shot text-to-speech (TTS) and speech editing. For comprehensive installation instructions, refer to [Installation and Setup](#2.1). For detailed usage information, see [Working with VoiceCraft](#5).

## Available Options for Running VoiceCraft

VoiceCraft offers multiple ways to get started, depending on your preference and technical requirements.

### Option 1: Google Colab (No Setup Required)

The fastest way to try VoiceCraft without any local installation:

1. For Text-to-Speech: Use the [TTS Inference Colab Notebook](https://colab.research.google.com/drive/1lch_6it5-JpXgAQlUTRRI2z2_rk5K67Z)
2. For Speech Editing: Use the [Speech Editing Colab Notebook](https://colab.research.google.com/drive/1FV7EC36dl8UioePY1xXijXTMl7X47kR_)

Sources: [README.md:47-53]()

### Option 2: Docker

For a containerized environment with all dependencies pre-installed:

```bash
# 1. Clone the repository
git clone https://github.com/jasonppy/VoiceCraft.git
cd VoiceCraft

# 2. Build the docker image
docker build --tag "voicecraft" .

# 3. Start Jupyter server
./start-jupyter.sh  # for Linux
start-jupyter.bat   # for Windows

# 4. Open the URL shown in the logs
docker logs jupyter

# 5. In Jupyter, open inference_tts.ipynb
```

Sources: [README.md:64-98]()

### Option 3: Command Line Scripts

For direct script-based execution (requires environment setup first):

```bash
# For TTS
python tts_demo.py

# For speech editing
python speech_editing_demo.py
```

Sources: [README.md:55-62](), [tts_demo.py:1-18]()

## Text-to-Speech Example

### TTS Process Overview

TTS Workflow Diagram:
```mermaid
graph TD
    subgraph "Input"
        OrigAudio["Original Audio File"]
        OrigTranscript["Original Transcript"]
        TargetTranscript["Target Transcript"]
    end
    
    subgraph "Processing"
        MFA["Montreal Forced Aligner"]
        AudioTokenizer["Audio Tokenizer (Encodec)"]
        TextTokenizer["Text Tokenizer (Phonemizer)"]
        Inference["inference_one_sample()"]
        VoiceCraft["VoiceCraft Model"]
    end
    
    subgraph "Output"
        GenAudio["Generated Audio"]
        ConcatAudio["Concatenated Audio"]
    end
    
    OrigAudio --> |"input"| MFA
    OrigTranscript --> |"input"| MFA
    MFA --> |"word alignments"| Inference
    OrigAudio --> |"encoding"| AudioTokenizer
    AudioTokenizer --> |"audio tokens"| Inference
    TargetTranscript --> |"input"| TextTokenizer
    TextTokenizer --> |"phoneme tokens"| Inference
    Inference --> |"uses"| VoiceCraft
    VoiceCraft --> |"generates"| GenAudio
    VoiceCraft --> |"concatenates"| ConcatAudio
```

Sources: [tts_demo.py:106-214]()

### TTS Quick Example

1. Use the default example:
   ```bash
   python tts_demo.py
   ```

2. With custom inputs:
   ```bash
   python tts_demo.py \
     --model_name giga830M \
     --original_audio ./my_audio.wav \
     --original_transcript "My sample transcript." \
     --target_transcript "I want the model to say this." \
     --cut_off_sec 3.5
   ```

3. The generated audio will be saved to `./generated_tts/` by default.

Sources: [tts_demo.py:23-69](), [tts_demo.py:170-214]()

## Speech Editing Example

### Code-Level Speech Editing Flow

```mermaid
graph TD
    subgraph "Input Files"
        OrigAudio["Original Audio (.wav)"]
        OrigTranscript["Original Transcript"]
        EditedTranscript["Edited Transcript"]
    end
    
    subgraph "Processing Functions"
        Transcribe["transcribe_with_whisper()"]
        Align["align_with_transcript()"]
        FindEdits["find_edit_regions()"]
        ExtractPrompt["extract_prompt()"]
        InferenceEdit["inference_speech_editing()"]
    end
    
    subgraph "Models"
        WhisperModel["Whisper Model"]
        VoiceCraftModel["VoiceCraft Model"]
    end
    
    OrigAudio --> Transcribe
    Transcribe --> |"uses"| WhisperModel
    Transcribe --> |"transcript"| Align
    OrigAudio --> Align
    Align --> |"word_alignments"| ExtractPrompt
    OrigAudio --> ExtractPrompt
    
    OrigTranscript --> FindEdits
    EditedTranscript --> FindEdits
    FindEdits --> |"edit_regions"| InferenceEdit
    ExtractPrompt --> |"voice_prompt"| InferenceEdit
    InferenceEdit --> |"uses"| VoiceCraftModel
    
    InferenceEdit --> EditedAudio["Edited Audio"]
```

Sources: [README.md:129-130]()

### Speech Editing Quick Example

Run the speech editing demo script:
```bash
python speech_editing_demo.py
```

This will use the default example file. For custom inputs, add appropriate arguments similar to the TTS example.

## Available Models and Key Parameters

### Pre-trained Models

| Model Name | Parameters | Description | Best For |
|------------|------------|-------------|----------|
| giga330M | 330M | Base model | Lower resource usage |
| giga830M | 830M | Larger model | Better quality |
| giga330M_TTSEnhanced | 330M | Fine-tuned for TTS | TTS with limited resources |
| giga830M_TTSEnhanced | 830M | Fine-tuned for TTS | Best TTS quality |

Sources: [README.md:28-32](), [tts_demo.py:27-29](), [tts_demo.py:98-107]()

### Important Parameters for Inference

| Parameter | CLI Argument | Description | Default | Notes |
|-----------|--------------|-------------|---------|-------|
| Model | `--model_name` | Which pre-trained model to use | giga830M | Choose based on available memory |
| Top-k | `--top_k` | Top-k sampling parameter | 0 | Set to 40 for better quality |
| Top-p | `--top_p` | Nucleus sampling parameter | 0.8 | Range 0.8-0.9 typically works well |
| Temperature | `--temperature` | Controls randomness | 1.0 | Higher values increase variation |
| Sample batch size | `--sample_batch_size` | Number of candidates to generate | 3 | Increase for better quality |
| Cut-off time | `--cut_off_sec` | Reference prompt duration (seconds) | 3.6 | 3-6 seconds is recommended |
| KV cache | `--kvcache` | Memory optimization | 0 | Set to 0 if you encounter OOM errors |
| Stop repetition | `--stop_repetition` | Prevent repetitive outputs | -1 | Lower values reduce silences |

Sources: [tts_demo.py:36-68](), [tts_demo.py:76-94]()

## Troubleshooting Common Issues

### Out of Memory (OOM) Errors
- Disable KV caching: `--kvcache 0`
- Use a smaller model: `--model_name giga330M`
- Reduce sample batch size: `--sample_batch_size 1`

### Alignment Failures
- Increase beam size: `--beam_size 100`
- Increase retry beam size: `--retry_beam_size 300`

### Audio Quality Issues
- Long silences: Reduce stop repetition parameter: `--stop_repetition 3` or lower
- Unnaturally stretched words: Increase sample batch size: `--sample_batch_size 4` or higher
- Poor voice cloning: Ensure prompt is 3-6 seconds of clear speech

### Model Loading Issues
- Ensure you have internet access when first loading models (they're downloaded from HuggingFace)
- Check that the model directory exists in your environment

Sources: [tts_demo.py:84-94](), [README.md:24]()

## Data Flow Visualization

System Component Interaction:
```mermaid
graph LR
    subgraph "Input Processing"
        AudioFile["Audio File (.wav)"]
        Transcript["Text Transcript"]
        MFA["Montreal Forced Aligner"]
        WhisperASR["Whisper ASR"]
    end
    
    subgraph "Tokenization"
        AudioTok["AudioTokenizer (Encodec)"]
        TextTok["TextTokenizer (Phonemizer)"]
    end
    
    subgraph "VoiceCraft Core"
        ModelLoader["VoiceCraft.from_pretrained()"]
        InferenceEngine["inference_one_sample()"]
    end
    
    AudioFile --> |"input"| MFA
    AudioFile --> |"input"| WhisperASR
    AudioFile --> |"encoding"| AudioTok
    Transcript --> |"input"| MFA
    WhisperASR --> |"transcript"| MFA
    
    MFA --> |"word_alignments.csv"| InferenceEngine
    AudioTok --> |"audio_tokens"| InferenceEngine
    TextTok --> |"phoneme_tokens"| InferenceEngine
    ModelLoader --> |"model"| InferenceEngine
    
    InferenceEngine --> OutputAudio["Generated Audio"]
```

Sources: [tts_demo.py:106-120](), [tts_demo.py:134-141](), [tts_demo.py:196-204]()

## Next Steps

After getting familiar with the basic functionality using this Quick Start Guide:

- Explore more advanced usage in [Zero-Shot Text-to-Speech](#5.1) and [Speech Editing](#5.2)
- Learn about running VoiceCraft through the [Gradio Web Interface](#3.1)
- For deployment options, check out [Cog Deployment](#3.4)

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gradio_app.py](gradio_app.py)

</details>



This page documents the various ways users can interact with VoiceCraft for speech editing, text-to-speech synthesis, and related tasks. VoiceCraft provides multiple interface options to accommodate different user needs, workflows, and deployment scenarios.

For details on setting up VoiceCraft before using these interfaces, see [Getting Started](#2). For information about core components and architecture, see [Core Components](#4).

## Interface Overview

VoiceCraft provides four primary interface options:

```mermaid
flowchart LR
    User(("User"))
    
    subgraph "User Interfaces"
        Gradio["Gradio Web Interface\n(gradio_app.py)"]
        Notebooks["Jupyter Notebooks\n(inference_*.ipynb)"]
        CLI["Command Line Interface\n(tts_demo.py, speech_editing_demo.py)"]
        Cog["Cog Deployment\n(predict.py)"]
    end
    
    subgraph "Core VoiceCraft"
        Model["VoiceCraft Model\n(models/voicecraft.py)"]
    end
    
    User --> Gradio
    User --> Notebooks
    User --> CLI
    User --> Cog
    
    Gradio --> Model
    Notebooks --> Model
    CLI --> Model
    Cog --> Model
```

Sources: [gradio_app.py:1-621](), [README.md:10-17]()

## Interface Capabilities Comparison

Each interface provides different capabilities and flexibility:

| Interface | Ease of Use | Flexibility | Environment | Best For |
|-----------|-------------|-------------|-------------|----------|
| Gradio Web Interface | ★★★★★ | ★★★ | Local or Cloud | Interactive exploration, demos |
| Jupyter Notebooks | ★★★★ | ★★★★ | Local or Colab | Experimentation, customization |
| Command Line | ★★★ | ★★★★ | Local | Automation, integration |
| Cog Deployment | ★★★★ | ★★ | Cloud | Production services |

Sources: [README.md:10-17](), [README.md:132-170]()

## Data Flow Across Interfaces

While the interfaces differ, they share a common underlying data flow:

```mermaid
flowchart TD
    subgraph "Input Processing"
        RefAudio["Reference Audio"]
        Text["Target Text"]
        RefAudio --> Whisper["Whisper/WhisperX\nTranscription"]
        Whisper --> Align["Text-Audio\nAlignment"]
    end
    
    subgraph "Tokenization"
        TextTok["TextTokenizer\n(data/tokenizer.py)"]
        AudioTok["AudioTokenizer\n(data/tokenizer.py)"]
        Text --> TextTok
        RefAudio --> AudioTok
    end
    
    subgraph "Model Inference"
        VoiceCraft["VoiceCraft Model\n(models/voicecraft.py)"]
        TextTok --> |"Phoneme Tokens"| VoiceCraft
        AudioTok --> |"Audio Tokens"| VoiceCraft
        Align --> |"Timing Data"| VoiceCraft
    end
    
    VoiceCraft --> |"Generated Tokens"| AudioTok
    AudioTok --> |"Decoding"| Output["Generated Audio"]
```

Sources: [gradio_app.py:95-121](), [gradio_app.py:201-206](), [gradio_app.py:218-321]()

## Gradio Web Interface

The Gradio interface provides a comprehensive web-based UI for interacting with VoiceCraft's features.

### Interface Layout

The Gradio app is organized into several main sections:

```mermaid
flowchart TD
    subgraph "Gradio UI Layout"
        ModelSelect["Model Selection"]
        InputSection["Input Audio & Transcript"]
        Controls["Mode & Processing Controls"]
        Output["Output Audio"]
        Params["Generation Parameters"]
    end
    
    ModelSelect --> |"Configure"| InputSection
    InputSection --> |"Process"| Controls
    Controls --> |"Generate"| Output
    Params --> |"Affect"| Controls
```

Sources: [gradio_app.py:433-521]()

### Key Components and Features

1. **Model Selection** - Select and load the VoiceCraft model variant and transcription models
   - VoiceCraft model options: 330M, 830M, 330M_TTSEnhanced, 830M_TTSEnhanced
   - Whisper transcription model options
   - Alignment model options

2. **Input Processing** - Upload and process reference audio
   - Audio upload
   - Transcription with Whisper/WhisperX
   - Word-level alignment
   - Transcript editing

3. **Mode Selection** - Three primary operating modes
   - TTS mode - Zero-shot text-to-speech with voice cloning
   - Edit mode - Edit existing speech while preserving voice characteristics
   - Long TTS mode - Generate longer TTS content with sentence-by-sentence processing

4. **Smart Transcript** - Simplified text input for different modes
   - In TTS mode: Only write the text to be synthesized
   - In Edit mode: Only write the text to replace the selected segment
   - In Long TTS mode: Write the full text to be synthesized in chunks

5. **Parameter Controls** - Fine-tune generation behavior
   - Stop repetition control
   - Speech rate adjustment
   - Random seed
   - Various decoding parameters (top-k, top-p, temperature)

Sources: [gradio_app.py:41-137](), [gradio_app.py:218-321](), [gradio_app.py:433-521]()

### Usage Flow

The typical workflow for using the Gradio interface:

```mermaid
sequenceDiagram
    actor User
    participant Gradio as "Gradio UI"
    participant Models as "VoiceCraft & Supporting Models"
    
    User->>Gradio: 1. Select models
    User->>Gradio: 2. Load models
    Gradio->>Models: Initialize models
    Models-->>Gradio: Models ready
    
    User->>Gradio: 3. Upload reference audio
    User->>Gradio: 4. Click "Transcribe"
    Gradio->>Models: Request transcription
    Models-->>Gradio: Return transcript with timing
    
    User->>Gradio: 5. Edit transcript (optional)
    User->>Gradio: 6. Select mode (TTS/Edit/Long TTS)
    User->>Gradio: 7. Adjust parameters (optional)
    User->>Gradio: 8. Click "Run"
    
    Gradio->>Models: Send inference request
    Models-->>Gradio: Return generated audio
    Gradio-->>User: Display output audio
    
    alt If Long TTS mode
        User->>Gradio: 9. Select sentence to regenerate (optional)
        User->>Gradio: 10. Click "Rerun"
        Gradio->>Models: Regenerate specific sentence
        Models-->>Gradio: Return updated audio
        Gradio-->>User: Display updated output
    end
```

Sources: [README.md:152-170](), [gradio_app.py:557-583]()

### Running the Gradio Interface

The Gradio interface can be run in multiple ways:

1. **Local Deployment**:
   ```bash
   python gradio_app.py
   ```

2. **Google Colab**: Using the provided notebook for cloud-based access

3. **HuggingFace Spaces**: Accessing the hosted version at [pyp1/VoiceCraft_gradio](https://huggingface.co/spaces/pyp1/VoiceCraft_gradio)

Sources: [README.md:132-153](), [gradio_app.py:600-620]()

## Jupyter Notebooks

VoiceCraft provides specialized Jupyter notebooks for different use cases, offering more flexibility than the Gradio interface.

### Available Notebooks

1. **`inference_tts.ipynb`** - For zero-shot text-to-speech synthesis
2. **`inference_speech_editing.ipynb`** - For speech editing tasks
3. **`gradio_app.ipynb`** - For running the Gradio interface within Jupyter

The notebooks provide a more programmatic interface to VoiceCraft, allowing for:
- Custom parameter adjustment
- Detailed inspection of intermediate steps
- Integration with other Python code

Sources: [README.md:130](), [README.md:47-53]()

### Running Notebooks

Notebooks can be run in two environments:

1. **Local Environment**:
   - Requires complete [environment setup](#2.1)
   - Provides full GPU acceleration if available

2. **Google Colab**:
   - No setup required
   - GPU availability depends on Colab allocation
   - Limited by Colab session timeouts

For Colab usage:
- [TTS Inference Colab](https://colab.research.google.com/drive/1lch_6it5-JpXgAQlUTRRI2z2_rk5K67Z)
- [Speech Editing Colab](https://colab.research.google.com/drive/1FV7EC36dl8UioePY1xXijXTMl7X47kR_)
- [Gradio Interface Colab](https://colab.research.google.com/drive/1IOjpglQyMTO2C3Y94LD9FY0Ocn-RJRg6)

Sources: [README.md:47-53](), [README.md:134-136]()

## Command Line Interface

VoiceCraft's command-line interface enables straightforward integration into scripts and automation workflows.

### Available Scripts

1. **`tts_demo.py`** - Zero-shot text-to-speech synthesis
2. **`speech_editing_demo.py`** - Speech editing functionality

These scripts provide command-line arguments for all major parameters, making them suitable for batch processing or integration with other tools.

### Usage Examples

Basic TTS usage:
```bash
python tts_demo.py --audio_path input.wav --target_text "This is the text to synthesize." --model_size 830M_TTSEnhanced
```

Basic speech editing:
```bash
python speech_editing_demo.py --audio_path input.wav --target_text "This is the replacement text." --edit_range "2.5-4.2"
```

Sources: [README.md:55-62]()

## Cog Deployment

Cog provides a containerized approach to deploying VoiceCraft as a production API.

### How Cog Works with VoiceCraft

The Cog integration uses the `predict.py` script to define prediction endpoints that can be deployed to services like Replicate.

```mermaid
flowchart LR
    subgraph "Cog Container"
        predict["predict.py\nPrediction Interface"]
        model["VoiceCraft Model"]
        predict --> model
    end
    
    Client["API Client"] --> |"REST API"| predict
    predict --> |"Response"| Client
```

### Using VoiceCraft on Replicate

VoiceCraft is deployed on Replicate at [cjwbw/voicecraft](https://replicate.com/cjwbw/voicecraft), providing:
- API access to VoiceCraft capabilities
- Web interface for quick tests
- Integration examples for various programming languages

Sources: [README.md:2](), [README.md:28]()

## Interface Selection Guide

Choose the appropriate interface based on your needs:

1. **Use the Gradio Web Interface when**:
   - You need a visual, interactive experience
   - You want to experiment with different parameters
   - You prefer not to write code

2. **Use Jupyter Notebooks when**:
   - You need more flexibility than the Gradio interface
   - You want to modify the processing steps
   - You're working in a data science workflow

3. **Use the Command Line Interface when**:
   - You need to process multiple files
   - You're integrating with other scripts or tools
   - You need automation without visual interface

4. **Use Cog/Replicate when**:
   - You need a hosted API solution
   - You want to integrate VoiceCraft into a web application
   - You need reliable scaling for production

Sources: [README.md:10-17]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/pam.wav](demo/pam.wav)
- [gradio_app.ipynb](gradio_app.ipynb)
- [gradio_app.py](gradio_app.py)
- [gradio_requirements.txt](gradio_requirements.txt)
- [voicecraft-gradio-colab.ipynb](voicecraft-gradio-colab.ipynb)

</details>



This page documents the Gradio web interface for VoiceCraft, which provides an interactive way to use VoiceCraft's zero-shot speech editing and text-to-speech capabilities. The interface enables users to transcribe audio, align text with audio, and perform various speech generation and editing tasks through a user-friendly web UI.

For information about using Jupyter notebooks instead, see [Jupyter Notebooks](#3.2). For command-line usage, see [Command Line Interface](#3.3).

## 1. Overview

The Gradio web interface serves as a frontend for VoiceCraft's core functionality, providing intuitive controls for:

- Transcribing and aligning reference audio
- Performing zero-shot text-to-speech using a reference voice
- Editing portions of existing speech while preserving voice characteristics
- Generating long-form speech by breaking text into manageable segments

```mermaid
graph TB
    subgraph "Gradio Web Interface"
        Upload["Upload Reference Audio"]
        Transcribe["Transcribe with WhisperX/Whisper"]
        Align["Word-level Alignment"]
        Edit["Text Editing"]
        Mode["Mode Selection:<br/>TTS, Edit, Long TTS"]
        Params["Generation Parameters"]
        Run["Run Inference"]
        Output["Output Audio"]
    end

    subgraph "Backend Components"
        TR["transcribe_model:<br/>WhisperModel/WhisperxModel"]
        AL["align_model:<br/>WhisperxAlignModel"]
        VC["voicecraft_model:<br/>VoiceCraft"]
        ATK["audio_tokenizer:<br/>AudioTokenizer"]
        TTK["text_tokenizer:<br/>TextTokenizer"]
    end

    Upload --> Transcribe
    Transcribe --> Align
    Align --> Edit
    Edit --> Run
    Mode --> Run
    Params --> Run
    
    Transcribe --> TR
    Align --> AL
    Run --> VC
    VC --> ATK
    VC --> TTK
    
    Run --> Output
```

Sources: [gradio_app.py:433-598]()

## 2. Interface Layout and Components

The interface is divided into three main columns:

```mermaid
graph TB
    subgraph "Left Column"
        InputAudio["Input Audio"]
        TranscriptArea["Transcript Area"]
        TranscribeBtn["Transcribe Button"]
        AlignBtn["Align Button"]
    end
    
    subgraph "Middle Column"
        TextInput["Text Input"]
        SmartTranscript["Smart Transcript Option"]
        ModeSelection["Mode Selection"]
        PromptControls["Prompt/Edit Controls"]
        RunBtn["Run Button"]
    end
    
    subgraph "Right Column"
        OutputAudio["Output Audio"]
        InferenceTranscript["Inference Transcript"]
        SentenceEditor["Sentence Editor<br/>(Long TTS mode)"]
    end
    
    subgraph "Bottom Section"
        GenerationParams["Generation Parameters"]
    end
    
    InputAudio --> TranscribeBtn
    TranscribeBtn --> TranscriptArea
    TranscriptArea --> AlignBtn
    AlignBtn --> TranscriptArea
    
    TranscriptArea --> TextInput
    ModeSelection --> PromptControls
    TextInput --> RunBtn
    PromptControls --> RunBtn
    
    RunBtn --> OutputAudio
    RunBtn --> InferenceTranscript
    RunBtn --> SentenceEditor
```

Sources: [gradio_app.py:434-498]()

### 2.1 Input Controls

The left column contains controls for processing the reference audio:

- **Input Audio**: Upload field for the reference audio file
- **Original transcript**: Text box showing the transcription of the input audio
- **Word start/end time**: Displays timing information for words in the transcript
- **Transcribe/Align buttons**: Process the audio to obtain transcription and timing

Sources: [gradio_app.py:449-461]()

### 2.2 Processing Controls

The middle column contains controls for specifying the generation task:

- **Text**: Input area for the target text
- **Smart transcript**: Checkbox to enable automatic transcript construction
- **Mode**: Radio buttons to select between TTS, Edit, and Long TTS modes
- **Mode-specific controls**: Different controls appear based on the selected mode
  - TTS mode: Controls for selecting the prompt end time
  - Edit mode: Controls for selecting which portion of the audio to edit
  - Long TTS mode: Controls for splitting long text into segments

Sources: [gradio_app.py:462-489]()

### 2.3 Output Controls

The right column displays the results:

- **Output Audio**: Player for the generated audio
- **Inference transcript**: Shows the exact text used for inference
- **Sentence selector**: In Long TTS mode, allows selecting individual sentences to regenerate

Sources: [gradio_app.py:491-500]()

## 3. Getting Started

### 3.1 Loading Models

Before using the interface, you need to load the required models:

1. Select the models you want to use in the "Select models" accordion
   - VoiceCraft model: 330M, 830M, 330M_TTSEnhanced, or 830M_TTSEnhanced
   - Whisper backend: whisperX or whisper
   - Whisper model: base.en, small.en, medium.en, or large
   - Forced alignment model: whisperX or None
2. Click the "Load models" button

```mermaid
flowchart LR
    Start["Load models button<br/>(load_models_btn)"] -->|"Click"| LoadFn["load_models() function"]
    LoadFn -->|"Load Whisper"| LoadWhisper["WhisperModel or<br/>WhisperxModel"]
    LoadFn -->|"Load Alignment"| LoadAlign["WhisperxAlignModel"]
    LoadFn -->|"Load VoiceCraft"| LoadVC["VoiceCraft.from_pretrained()"]
    LoadVC --> TokenizerSetup["Setup Tokenizers:<br/>TextTokenizer & AudioTokenizer"]
    TokenizerSetup --> ModelReady["Models Ready for Use"]
```

Sources: [gradio_app.py:82-122](), [gradio_app.py:435-447]()

### 3.2 Basic Workflow

The basic workflow for using the interface is:

1. Upload reference audio
2. Transcribe the audio (or align if you already have a transcript)
3. Enter the text you want to generate or edit
4. Select the appropriate mode (TTS, Edit, or Long TTS)
5. Configure mode-specific parameters
6. Click "Run" to generate the output
7. Listen to and download the output audio

## 4. Operating Modes

### 4.1 TTS Mode

In TTS mode, the system generates speech in the voice of the reference audio:

```mermaid
flowchart TD
    Audio["Reference Audio"] -->|"Upload"| Transcribe["Transcribe"]
    Transcribe --> WordTiming["Word-level Timing"]
    WordTiming --> PromptSelection["Select Prompt End<br/>(prompt_to_word)"]
    PromptSelection --> PromptExtraction["Extract Voice Prompt<br/>(prompt_end_time)"]
    TextInput["Target Text<br/>(transcript)"] --> SmartTranscript{"Smart Transcript<br/>Enabled?"}
    SmartTranscript -->|"Yes"| AutoCombine["Automatically Combine<br/>Prompt Text + Target Text"]
    SmartTranscript -->|"No"| ManualEntry["User Provides<br/>Complete Text"]
    AutoCombine --> RunInference["Run TTS Inference<br/>(inference_one_sample)"]
    ManualEntry --> RunInference
    PromptExtraction --> RunInference
    RunInference --> GeneratedAudio["Generated Audio"]
```

Key parameters:
- **Prompt end time**: The point in the reference audio up to which the voice prompt is extracted
- **Smart transcript**: When enabled, automatically constructs the target transcript

Sources: [gradio_app.py:477-479](), [gradio_app.py:254-280]()

### 4.2 Edit Mode

In Edit mode, the system edits a portion of the reference audio while preserving the voice:

```mermaid
flowchart TD
    Audio["Reference Audio"] -->|"Upload"| Transcribe["Transcribe"]
    Transcribe --> WordTiming["Word-level Timing"]
    WordTiming --> EditSelection["Select Edit Region<br/>(edit_from_word,<br/>edit_to_word)"]
    EditSelection --> EditMode["Edit Word Mode<br/>(Replace half/all)"]
    EditMode --> EditBounds["Determine Edit Boundaries<br/>(edit_start_time,<br/>edit_end_time)"]
    TextInput["Replacement Text<br/>(transcript)"] --> SmartTranscript{"Smart Transcript<br/>Enabled?"}
    SmartTranscript -->|"Yes"| AutoCombine["Automatically Construct<br/>Full Text with Edit"]
    SmartTranscript -->|"No"| ManualEntry["User Provides<br/>Complete Text"]
    AutoCombine --> RunInference["Run Edit Inference<br/>(mask_interval)"]
    ManualEntry --> RunInference
    EditBounds --> RunInference
    RunInference --> EditedAudio["Edited Audio"]
```

Key parameters:
- **Edit from/to word**: Words marking the beginning and end of the edit region
- **Edit word mode**: Determines how the boundary words are handled
- **Left/right margin**: Additional margin around the edit region

Sources: [gradio_app.py:481-487](), [gradio_app.py:281-308]()

### 4.3 Long TTS Mode

In Long TTS mode, the system generates speech for longer texts by splitting them into segments:

```mermaid
flowchart TD
    Audio["Reference Audio"] -->|"Upload"| Transcribe["Transcribe"]
    Transcribe --> WordTiming["Word-level Timing"]
    WordTiming --> PromptSelection["Select Prompt End<br/>(prompt_to_word)"]
    PromptSelection --> PromptExtraction["Extract Voice Prompt<br/>(prompt_end_time)"]
    TextInput["Long Text<br/>(transcript)"] --> SplitText["Split Text<br/>(Newline/Sentence)"]
    SplitText --> ProcessSegments["Process Each Segment"]
    PromptExtraction --> ProcessSegments
    ProcessSegments --> CombineResults["Combine Results"]
    CombineResults --> LongAudio["Long Audio Output"]
    LongAudio --> SentenceSelector["Sentence Selector"]
    SentenceSelector -->|"Select"| DisplaySentence["Display Sentence Audio"]
    SentenceSelector -->|"Rerun"| RerunBtn["Rerun Button"]
    RerunBtn --> RegenSentence["Regenerate Selected<br/>Sentence"]
    RegenSentence --> UpdateOutput["Update Output Audio"]
```

Key parameters:
- **Split text**: Method to split the text (by newline or by sentence)
- **Sentence selector**: Dropdown to select individual sentences after generation

Sources: [gradio_app.py:473-476](), [gradio_app.py:496-500](), [gradio_app.py:229-237]()

## 5. Advanced Parameters

The interface provides various advanced parameters for controlling the generation process:

| Parameter | Description | Default | Effect |
|-----------|-------------|---------|--------|
| stop_repetition | Stops repetition in generated audio | 3 | Lower values reduce silence, -1 disables |
| speech rate | Controls generation speed | 3 | Higher values increase speed |
| seed | Random seed for generation | -1 | Fixed seed ensures reproducibility |
| kvcache | Enable key-value cache | 1 | 0 uses less VRAM but slower inference |
| left_margin | Margin to the left of editing segment | 0.08 | Affects edit mode transition |
| right_margin | Margin to the right of editing segment | 0.08 | Affects edit mode transition |
| top_p | Top-p sampling | 1 | Controls sampling diversity |
| temperature | Sampling temperature | 1 | Controls randomness |
| top_k | Top-k sampling | 40 | Restricts sampling to top k tokens |

Sources: [gradio_app.py:502-520]()

## 6. Under the Hood

### 6.1 Transcription and Alignment Process

```mermaid
flowchart LR
    subgraph "Transcription"
        AudioInput["audio_path"] --> WhisperModel["WhisperModel or<br/>WhisperxModel"]
        WhisperModel --> Segments["segments with<br/>word timestamps"]
    end
    
    subgraph "Alignment"
        TranscriptInput["Original transcript"] --> AeneasTask["Aeneas Task<br/>(align_segments)"]
        AudioForAlign["audio_path"] --> AeneasTask
        AeneasTask --> AlignModel["WhisperxAlignModel<br/>(align)"]
        AlignModel --> AlignedSegments["Word-aligned segments"]
    end
    
    Segments --> TranscribeState["get_transcribe_state()"]
    AlignedSegments --> TranscribeState
    TranscribeState --> UIUpdate["Update UI with<br/>word timestamps"]
```

The transcription process uses either Whisper or WhisperX to generate a transcript with word-level timestamps. The alignment process uses either WhisperX or Aeneas to align existing text with the audio.

Sources: [gradio_app.py:41-76](), [gradio_app.py:125-198]()

### 6.2 Inference Process

```mermaid
flowchart TD
    subgraph "Run Function"
        RunParams["Mode, Text, Audio Path,<br/>Generation Parameters"] --> ModeCheck{"Mode?"}
        ModeCheck -->|"TTS/Long TTS"| TTSInference["TTS Inference<br/>(inference_tts_scale.py)"]
        ModeCheck -->|"Edit"| EditInference["Edit Inference<br/>(inference_speech_editing_scale.py)"]
        ModeCheck -->|"Rerun"| RerunSentence["Rerun Single Sentence"]
    end
    
    subgraph "TTS Inference"
        TTSInference --> PromptExtract["Extract Voice Prompt<br/>(prompt_end_frame)"]
        PromptExtract --> TokenizeText["Tokenize Text<br/>(text_tokenizer)"]
        TokenizeText --> VoiceCraftModel["VoiceCraft Model<br/>Inference"]
    end
    
    subgraph "Edit Inference"
        EditInference --> MaskInterval["Create Mask Interval<br/>(edit_start_time to edit_end_time)"]
        MaskInterval --> TokenizeEditText["Tokenize Text<br/>(text_tokenizer)"]
        TokenizeEditText --> VoiceCraftModelEdit["VoiceCraft Model<br/>Edit Inference"]
    end
    
    TTSInference --> ProcessAudio["Process Audio Output<br/>(get_output_audio)"]
    EditInference --> ProcessAudio
    RerunSentence --> ProcessAudio
    ProcessAudio --> ReturnAudio["Return Audio and<br/>Update UI"]
```

The inference process varies depending on the selected mode but generally involves tokenizing the text, extracting a voice prompt from the reference audio, and running the VoiceCraft model to generate new audio.

Sources: [gradio_app.py:218-321]()

## 7. Running the Gradio App

The Gradio app can be run in several ways:

### 7.1 Running Locally

To run the Gradio app locally:

```
python gradio_app.py [options]
```

Command-line options:
- `--demo-path`: Path to demo directory (default: ./demo)
- `--tmp-path`: Path to temporary directory (default: ./demo/temp)
- `--models-path`: Path to models directory (default: ./pretrained_models)
- `--port`: Port number for the app (default: 7860)
- `--share`: Launch with public URL
- `--server_name`: Server name (default: 127.0.0.1)

Sources: [gradio_app.py:601-620]()

### 7.2 Running in Google Colab

VoiceCraft can also be run in Google Colab using the provided notebook:

1. Open the Colab notebook
2. Run the installation cells to set up the environment
3. Run the cell to launch the Gradio app with the `--share` flag

Sources: [voicecraft-gradio-colab.ipynb:14-105]()

### 7.3 Running in Docker

If using Docker, you can launch the Gradio app through Jupyter:

1. Start the Docker container
2. Open Jupyter and navigate to `gradio_app.ipynb`
3. Run the notebook to launch the app

Sources: [gradio_app.ipynb:1-64]()

## 8. Troubleshooting

Common issues when using the Gradio interface:

- **Model loading errors**: Ensure all required models are downloaded
- **Smart transcript issues**: Disable smart transcript if encountering unexpected results
- **Memory errors**: Use a smaller VoiceCraft model (330M vs 830M) or set kvcache to 0
- **Transcription quality**: Try different Whisper models or manually correct the transcript
- **Long audio generation**: For long texts, use the Long TTS mode with appropriate splitting

---

# Page: Jupyter Notebooks

# Jupyter Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/pam.wav](demo/pam.wav)
- [inference_speech_editing.ipynb](inference_speech_editing.ipynb)
- [inference_tts.ipynb](inference_tts.ipynb)
- [voicecraft-gradio-colab.ipynb](voicecraft-gradio-colab.ipynb)

</details>



## Purpose and Scope

This page documents the Jupyter notebooks available in the VoiceCraft repository for performing zero-shot speech editing and text-to-speech synthesis. These notebooks provide an interactive interface with fine-grained control over the inference process, making them ideal for experimentation and customization. For information about the web interface, see [Gradio Web Interface](#3.1), and for command-line usage, see [Command Line Interface](#3.3).

## Available Notebooks

VoiceCraft includes the following Jupyter notebooks:

| Notebook | Purpose |
|----------|---------|
| `inference_tts.ipynb` | Text-to-speech synthesis using a reference voice |
| `inference_speech_editing.ipynb` | Editing existing speech audio while preserving the voice |
| `voicecraft-gradio-colab.ipynb` | Running the Gradio web interface in Google Colab |

Sources: [inference_tts.ipynb:1-7](), [inference_speech_editing.ipynb:1-2](), [voicecraft-gradio-colab.ipynb:1-11]()

## Common Workflow

The Jupyter notebooks follow a common workflow pattern for voice cloning and speech editing tasks:

### Jupyter Notebook Workflow

```mermaid
graph TD
    subgraph "Setup and Loading"
        A["Import Libraries"] --> B["Load VoiceCraft Model"]
        B --> C["Initialize Tokenizers"]
        C --> D["Setup Environment Variables"]
    end
    
    subgraph "Input Preparation"
        E["Prepare Audio File"] --> F["Create Transcript"]
        F --> G["Run Montreal Forced Aligner"]
        G --> H["Extract Voice Prompt"]
    end
    
    subgraph "Inference Configuration"
        I["Set Hyperparameters"] --> J["Configure Decoding Strategy"]
        J --> K["Set Random Seed"]
    end
    
    subgraph "Inference and Output"
        L["Run Inference"] --> M["Display Audio"]
        M --> N["Save Results"]
    end
    
    D --> E
    H --> I
    K --> L
```

Sources: [inference_tts.ipynb:19-42](), [inference_speech_editing.ipynb:9-42]()

## Text-to-Speech Inference Notebook

The `inference_tts.ipynb` notebook is used for zero-shot text-to-speech synthesis using a reference voice.

### Setup and Model Loading

First, the notebook imports necessary libraries and loads the VoiceCraft model:

```python
# Import libraries
import os, torch, torchaudio, numpy, random
from argparse import Namespace
from data.tokenizer import AudioTokenizer, TextTokenizer

# Load model
device = "cuda" if torch.cuda.is_available() else "cpu"
voicecraft_name = "830M_TTSEnhanced.pth"  # Options: giga330M.pth, 330M_TTSEnhanced.pth, giga830M.pth
model = voicecraft.VoiceCraft.from_pretrained(f"pyp1/VoiceCraft_{voicecraft_name.replace('.pth', '')}")
```

The notebook initializes two important tokenizers:
- `AudioTokenizer`: For encoding/decoding audio using the Encodec neural codec
- `TextTokenizer`: For converting text to phonemes using the espeak backend

Sources: [inference_tts.ipynb:19-103]()

### Input Preparation and Alignment

Next, it prepares the input audio and transcript, then uses the Montreal Forced Aligner to align them:

```python
# Prepare audio and transcript
orig_audio = "./demo/5895_34622_000026_000002.wav"
orig_transcript = "Gwynplaine had, besides, for his work and for his feats of strength, round his neck and over his shoulders, an esclavine of leather."

# Run Montreal Forced Aligner
temp_folder = "./demo/temp"
align_temp = f"{temp_folder}/mfa_alignments"
!source ~/.bashrc && conda activate voicecraft && mfa align -v --clean -j 1 --output_format csv {temp_folder} english_us_arpa english_us_arpa {align_temp}
```

Sources: [inference_tts.ipynb:110-136]()

### TTS Inference Process

```mermaid
graph LR
    subgraph "Input Processing"
        A["Reference Audio"] --> B["AudioTokenizer.encode"]
        C["Reference Transcript"] --> D["Montreal Forced Aligner"]
        D --> E["Extract Voice Prompt"]
        B --> E
    end
    
    subgraph "Target Processing"
        F["Target Text"] --> G["TextTokenizer.encode"]
        G --> H["Phoneme Tokens"]
    end
    
    subgraph "Inference Engine"
        E --> I["inference_one_sample"]
        H --> I
        I --> J["Generated Audio Tokens"]
        J --> K["AudioTokenizer.decode"]
        K --> L["Generated Audio"]
    end
```

Sources: [inference_tts.ipynb:144-184]()

### Inference Parameters

The notebook allows configuring various parameters for inference:

```python
# Hyperparameters for inference
codec_audio_sr = 16000
codec_sr = 50
top_k = 40  # Can also try 20, 30, 50
top_p = 1  # 1 means do not do top-p sampling
temperature = 1
silence_tokens = [1388, 1898, 131]
kvcache = 1  # If OOM, change to 0 or try the 330M model

# Adjust these parameters if generation quality isn't good
stop_repetition = 3  # Reduce if long silences occur
sample_batch_size = 3  # Increase if speech has stretched words
seed = 1  # Change for different results
```

The model uses these parameters to control the decoding process and can significantly affect the quality and characteristics of the generated speech.

Sources: [inference_tts.ipynb:158-173]()

### Running Inference and Displaying Results

Inference is performed using the `inference_one_sample` function from `inference_tts_scale.py`:

```python
# Configure decoding parameters
decode_config = {
    'top_k': top_k, 'top_p': top_p, 'temperature': temperature, 
    'stop_repetition': stop_repetition, 'kvcache': kvcache,
    "codec_audio_sr": codec_audio_sr, "codec_sr": codec_sr, 
    "silence_tokens": silence_tokens, "sample_batch_size": sample_batch_size
}

# Run inference
from inference_tts_scale import inference_one_sample
concated_audio, gen_audio = inference_one_sample(
    model, Namespace(**config), phn2num, text_tokenizer, 
    audio_tokenizer, audio_fn, target_transcript, device, 
    decode_config, prompt_end_frame
)

# Display and optionally save the results
from IPython.display import Audio
print("concatenate prompt and generated:")
display(Audio(concated_audio, rate=codec_audio_sr))
print("generated:")
display(Audio(gen_audio, rate=codec_audio_sr))
```

Sources: [inference_tts.ipynb:180-208]()

## Speech Editing Notebook

The `inference_speech_editing.ipynb` notebook is used for editing existing speech while preserving the voice characteristics.

### Key Differences from TTS

The speech editing notebook follows a similar workflow but has some key differences:

1. It uses additional parameters specific to speech editing:
   ```python
   left_margin = 0.08
   right_margin = 0.08
   ```

2. It focuses on modifying specific parts of existing speech rather than generating entirely new speech

Sources: [inference_speech_editing.ipynb:64-67]()

### Speech Editing Process

```mermaid
graph LR
    subgraph "Input Processing"
        A["Original Audio"] --> B["AudioTokenizer.encode"]
        C["Original Transcript"] --> D["Montreal Forced Aligner"]
        D --> E["Alignment Info"]
    end
    
    subgraph "Edit Processing"
        F["Modified Text"] --> G["TextTokenizer.encode"]
        G --> H["Phoneme Tokens"]
    end
    
    subgraph "Inference"
        B --> I["VoiceCraft Model"]
        E --> I
        H --> I
        I --> J["Edited Audio Tokens"]
        J --> K["AudioTokenizer.decode"]
        K --> L["Edited Audio"]
    end
```

Sources: [inference_speech_editing.ipynb:65-137]()

## Using VoiceCraft in Google Colab

VoiceCraft can be used in Google Colab with the provided `voicecraft-gradio-colab.ipynb` notebook. This notebook:

1. Clones the VoiceCraft repository:
   ```python
   !git clone https://github.com/jasonppy/VoiceCraft
   ```

2. Installs necessary dependencies:
   ```python
   !pip install -r "/content/VoiceCraft/gradio_requirements.txt"
   !pip install typer==0.7.0
   ```

3. Runs the Gradio web interface:
   ```python
   !python /content/VoiceCraft/gradio_app.py --demo-path=/content/VoiceCraft/demo --tmp-path=/content/VoiceCraft/demo/temp --models-path=/content/VoiceCraft/pretrained_models --share
   ```

Sources: [voicecraft-gradio-colab.ipynb:15-46](), [voicecraft-gradio-colab.ipynb:98-104]()

### Important Considerations for Colab Usage

When using VoiceCraft in Colab, be aware of these limitations:

1. Keep the prompt end time relatively short (6-9 seconds) to avoid JSON issues or audio cutoff
2. The total audio length (prompt + generated) should not exceed 16-17 seconds
3. Downloaded audio may have a `.snd` extension and need manual conversion to `.wav` or `.mp3`
4. GPU memory usage may spike up to 13.5GB VRAM, even in WhisperX mode
5. Monotone reference audio often produces more consistent results than audio with varied tones

Sources: [voicecraft-gradio-colab.ipynb:63-94]()

## Troubleshooting and Tips

### Common Issues and Solutions

1. **Memory Issues**: If you encounter Out-of-Memory (OOM) errors:
   - Set `kvcache = 0` in the inference parameters
   - Try a smaller model (e.g., 330M instead of 830M)
   - Reduce `sample_batch_size`

2. **Montreal Forced Aligner Failures**: If alignment fails:
   ```
   mfa align -j 1 --output_format csv {temp_folder} english_us_arpa english_us_arpa {align_temp} --beam 1000 --retry_beam 2000
   ```

3. **Generation Quality Issues**:
   - For long silences, reduce `stop_repetition` to 3, 2, or even 1
   - For stretched words, increase `sample_batch_size` to 4 or higher
   - Try different `top_k` values (20, 30, 40, 50)
   - Change the random seed for different results

Sources: [inference_tts.ipynb:130-135](), [inference_tts.ipynb:159-173](), [inference_speech_editing.ipynb:72-76]()

### Tips for Better Results

1. Clean, high-quality reference audio generally produces better results
2. 3-6 seconds of reference audio is typically sufficient for voice cloning
3. The transcript should match the audio accurately; manually correct any errors
4. When determining the `cut_off_sec` value, examine the MFA alignment file to find appropriate boundaries

Sources: [inference_tts.ipynb:144-147]()

## Model Variants

VoiceCraft provides several model variants with different capabilities and resource requirements:

| Model | Size | Description |
|-------|------|-------------|
| `giga330M.pth` | 330M parameters | Base model, smaller size |
| `giga830M.pth` | 830M parameters | Base model, larger size |
| `330M_TTSEnhanced.pth` | 330M parameters | Enhanced for TTS |
| `830M_TTSEnhanced.pth` | 830M parameters | Enhanced for TTS, larger size |

The TTS-enhanced models are optimized for text-to-speech performance.

Sources: [inference_tts.ipynb:74](), [inference_speech_editing.ipynb:89]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/temp/mfa_alignments/5895_34622_000026_000002.csv](demo/temp/mfa_alignments/5895_34622_000026_000002.csv)
- [tts_demo.py](tts_demo.py)

</details>



This document covers how to use VoiceCraft through its command-line interface (CLI). The CLI provides a scriptable way to perform Text-to-Speech (TTS) and speech editing operations without requiring web or notebook interfaces. For information about interactive interfaces, see [Gradio Web Interface](#3.1) or [Jupyter Notebooks](#3.2).

## Overview

VoiceCraft offers two main command-line scripts:

- `tts_demo.py` - For zero-shot text-to-speech synthesis
- `speech_editing_demo.py` - For editing existing speech audio

These scripts provide a direct interface to VoiceCraft's core functionality and can be integrated into automated workflows or other applications.

```mermaid
graph TD
    subgraph "Command Line Interface"
        tts["tts_demo.py"] 
        speechedit["speech_editing_demo.py"]
    end
    
    subgraph "Core System Components"
        voicecraft["VoiceCraft Model"]
        tokenizers["AudioTokenizer/TextTokenizer"]
        inference["inference_tts_scale.py"]
        mfa["Montreal Forced Aligner"]
    end
    
    tts --> inference
    tts --> tokenizers
    speechedit --> voicecraft
    speechedit --> tokenizers
    
    inference --> voicecraft
    mfa --> inference
```

Sources: [tts_demo.py:1-215](), [README.md:55-62]()

## Prerequisites

Before using the command-line interface, you need to:

1. Install the required dependencies as outlined in [Installation and Setup](#2.1)
2. Download the VoiceCraft model weights 
3. Install the Montreal Forced Aligner (MFA) for phoneme alignment

## TTS Command Line Usage

The `tts_demo.py` script provides a comprehensive command-line interface for performing zero-shot text-to-speech synthesis.

### Basic Usage

Without any arguments, the script will run with default settings using the sample audio:

```bash
python tts_demo.py
```

This will:
1. Use the sample audio at `./demo/5895_34622_000026_000002.wav`
2. Generate speech with the default target transcript
3. Save output to `./generated_tts` directory

### Command Line Arguments

The script supports numerous arguments to customize the TTS process:

| Argument | Short | Type | Default | Description |
|----------|-------|------|---------|-------------|
| `--model_name` | `-m` | str | `giga830M` | VoiceCraft model to use |
| `--original_audio` | `-oa` | str | `./demo/5895_34622_000026_000002.wav` | Reference audio file path |
| `--original_transcript` | `-ot` | str | *sample text* | Reference audio transcript |
| `--target_transcript` | `-tt` | str | *sample text* | Text to synthesize |
| `--cut_off_sec` | `-co` | float | 3.6 | Cut-off point for input prompt (seconds) |
| `--output_dir` | - | str | `./generated_tts` | Output directory |
| `--temperature` | `-t` | float | 1.0 | Temperature for sampling |
| `--top_p` | `-p` | float | 0.8 | Top-p sampling parameter |
| `--top_k` | `-k` | float | 0 | Top-k sampling parameter |
| `--sample_batch_size` | - | int | 3 | Batch size for sampling |
| `--stop_repetition` | `-sr` | int | -1 | Stop repetition for generation |
| `--beam_size` | `-bs` | int | 50 | Beam size for MFA alignment |
| `--retry_beam_size` | `-rbs` | int | 200 | Retry beam size for MFA alignment |

For a complete list of options:

```bash
python tts_demo.py -h
```

Sources: [tts_demo.py:23-72]()

### TTS Workflow Process

The CLI interface follows this workflow for text-to-speech synthesis:

```mermaid
flowchart TB
    subgraph "Input Processing"
        audio["Load Reference Audio"]
        transcript["Get Transcript"]
    end
    
    subgraph "Alignment"
        mfa["MFA Alignment"]
        cutoff["Find Word Boundary"]
    end
    
    subgraph "Model Preparation"
        model["Load VoiceCraft Model"]
        tokenizer["Initialize Tokenizers"]
    end
    
    subgraph "Inference"
        combine["Combine Prompt + Target Text"]
        generate["Generate Audio"]
    end
    
    subgraph "Output"
        save["Save Generated Audio"]
    end
    
    audio --> mfa
    transcript --> mfa
    mfa --> cutoff
    cutoff --> combine
    
    model --> generate
    tokenizer --> generate
    combine --> generate
    generate --> save
```

Sources: [tts_demo.py:96-215]()

## Speech Editing Command Line Interface

While not provided in the context files, VoiceCraft also supports speech editing through `speech_editing_demo.py`, which follows a similar pattern to the TTS script but focuses on modifying existing audio rather than generating new audio from scratch.

## Key Components and Data Flow

The command-line interface interacts with several core components:

```mermaid
graph LR
    subgraph "CLI Scripts"
        tts_demo["tts_demo.py"]
    end
    
    subgraph "Inference Engine"
        inference["inference_tts_scale.inference_one_sample()"]
    end
    
    subgraph "Core Model"
        voicecraft["voicecraft.VoiceCraft"]
    end
    
    subgraph "Tokenizers"
        audio_tok["AudioTokenizer"]
        text_tok["TextTokenizer"]
    end
    
    subgraph "External Tools"
        mfa["Montreal Forced Aligner"]
    end
    
    tts_demo --> mfa
    mfa --> tts_demo
    
    tts_demo --> inference
    inference --> voicecraft
    inference --> audio_tok
    inference --> text_tok
    
    voicecraft --> audio_tok
    text_tok --> inference
```

Sources: [tts_demo.py:1-215]()

## Data Flow for TTS

This diagram shows how data flows through the TTS command line process:

```mermaid
flowchart LR
    subgraph "Input"
        ref_audio["Reference Audio File"]
        ref_transcript["Reference Transcript"]
        target_text["Target Transcript"]
    end
    
    subgraph "Processing"
        align["find_closest_word_boundary()"]
        tokenize["TextTokenizer.encode()"]
        encode["AudioTokenizer.encode()"]
        infer["inference_one_sample()"]
    end
    
    subgraph "Output"
        concated["Concatenated Audio"]
        generated["Generated Audio"]
    end
    
    ref_audio --> encode
    ref_audio --> align
    ref_transcript --> align
    
    target_text --> tokenize
    tokenize --> infer
    encode --> infer
    align --> infer
    
    infer --> concated
    infer --> generated
```

Sources: [tts_demo.py:145-166](), [tts_demo.py:199-200]()

## Advanced Usage Examples

### Custom Voice Cloning

To clone a voice from your own audio file and generate custom text:

```bash
python tts_demo.py \
  --model_name giga830M_TTSEnhanced \
  --original_audio path/to/your/audio.wav \
  --original_transcript "This is the transcript of my reference audio." \
  --target_transcript "This is the text I want to synthesize with the cloned voice." \
  --cut_off_sec 3.0 \
  --sample_batch_size 4
```

### Adjusting Generation Parameters

To fine-tune the generation quality:

```bash
python tts_demo.py \
  --top_p 0.9 \
  --temperature 0.8 \
  --stop_repetition 3 \
  --sample_batch_size 5
```

Sources: [tts_demo.py:80-95]()

## Troubleshooting

### MFA Alignment Issues

If you encounter MFA alignment failures, try:

1. Increasing beam size parameters:
   ```bash
   python tts_demo.py --beam_size 100 --retry_beam_size 300
   ```

2. Checking that your transcript accurately matches the audio

3. Ensuring your audio is in a compatible format (16kHz WAV recommended)

### Generation Quality Issues

For generation quality issues:

- **Long silences**: Reduce `stop_repetition` to 3, 2, or 1
  ```bash
  python tts_demo.py --stop_repetition 2
  ```

- **Unnatural stretched words**: Increase `sample_batch_size`
  ```bash
  python tts_demo.py --sample_batch_size 4
  ```

- **Speech rate too fast**: Decrease `sample_batch_size`

- **Random results**: Change the seed value
  ```bash
  python tts_demo.py --seed 42
  ```

Sources: [tts_demo.py:87-95](), [tts_demo.py:139-143]()

## Integration with Other Systems

The command line interface is designed to be easily integrated with other systems and workflows. The inputs are simple audio files and text, while the outputs are standard WAV files, making integration straightforward.

```mermaid
graph TD
    subgraph "External Systems"
        audio_db["Audio Database"]
        text_source["Text Source"]
        processing["Audio Processing Pipeline"]
    end
    
    subgraph "VoiceCraft CLI"
        tts_demo["tts_demo.py"]
        speech_edit["speech_editing_demo.py"]
    end
    
    audio_db --> tts_demo
    text_source --> tts_demo
    tts_demo --> processing
    
    audio_db --> speech_edit
    text_source --> speech_edit
    speech_edit --> processing
```

Sources: [README.md:55-62](), [tts_demo.py:1-215]()

---

# Page: Cog Deployment

# Cog Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [predict.py](predict.py)

</details>



This document provides technical guidance on deploying VoiceCraft as a production-ready API using Cog. Cog is an open-source tool that packages machine learning models as containerized prediction APIs, making it ideal for deploying VoiceCraft in production environments. For information about other deployment methods, see [Gradio Web Interface](#3.1), [Jupyter Notebooks](#3.2), or [Command Line Interface](#3.3).

## Overview of Cog Deployment

Cog deployment enables VoiceCraft to be packaged as a containerized API that can be deployed to cloud platforms or Replicate. This provides a scalable, production-ready interface for both zero-shot text-to-speech and speech editing capabilities.

### Cog Architecture for VoiceCraft

```mermaid
graph TD
    subgraph "Client Applications"
        API_Client["API Client"]
    end
    
    subgraph "Cog Deployment"
        CogPredictor["Predictor Class\n(predict.py)"]
        ModelLoader["Model Loading\n(setup method)"]
        PredictionEngine["Prediction Engine\n(predict method)"]
    end
    
    subgraph "Core Components"
        VoiceCraftModels["VoiceCraft Models\n(giga330M, giga830M, TTSEnhanced)"]
        AudioTokenizer["Audio Tokenizer\n(encodec)"]
        TextTokenizer["Text Tokenizer\n(espeak)"]
        WhisperX["WhisperX\n(Transcription Models)"]
    end
    
    API_Client -->|"HTTP Request"| CogPredictor
    CogPredictor --> ModelLoader
    CogPredictor --> PredictionEngine
    ModelLoader -->|"Load Models"| VoiceCraftModels
    ModelLoader -->|"Initialize"| AudioTokenizer
    ModelLoader -->|"Initialize"| TextTokenizer
    ModelLoader -->|"Load"| WhisperX
    PredictionEngine -->|"Use"| VoiceCraftModels
    PredictionEngine -->|"Use"| AudioTokenizer
    PredictionEngine -->|"Use"| TextTokenizer
    PredictionEngine -->|"Transcribe"| WhisperX
    PredictionEngine -->|"HTTP Response"| API_Client
```

Sources: [predict.py:92-129](), [cog.yaml:1-24]()

## Configuration Requirements

The Cog deployment is defined in `cog.yaml`, which specifies the system requirements and dependencies needed to run VoiceCraft.

### System Requirements

```mermaid
graph TD
    subgraph "Cog Configuration"
        GPU["CUDA-compatible GPU"]
        Python["Python 3.11"]
        
        subgraph "System Packages"
            LibGL["libgl1-mesa-glx"]
            LibGLib["libglib2.0-0"]
            FFmpeg["ffmpeg"]
            EspeakNG["espeak-ng"]
        end
        
        subgraph "Python Dependencies"
            PyTorch["torch 2.1.0"]
            TorchAudio["torchaudio 2.1.0"]
            Xformers["xformers"]
            Phonemizer["phonemizer 3.2.1"]
            WhisperX["whisperx 3.1.1"]
            Whisper["openai-whisper"]
        end
        
        subgraph "Additional Setup"
            AudioCraft["Facebook AudioCraft"]
            Pydantic["pydantic < 2.0.0"]
            PGet["pget tool"]
            Wav2Vec["wav2vec2 checkpoint"]
        end
    end
    
    GPU --> PyTorch
    Python --> PyTorch
    Python --> TorchAudio
    Python --> Xformers
    Python --> Phonemizer
    Python --> WhisperX
    Python --> Whisper
    EspeakNG --> Phonemizer
    FFmpeg --> TorchAudio
```

Sources: [cog.yaml:4-23]()

The key requirements for Cog deployment include:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Hardware | CUDA-compatible GPU | Required for efficient model inference |
| Base System | Python 3.11 | Runtime environment |
| Audio Processing | ffmpeg | Audio encoding/decoding |
| Text Processing | espeak-ng | Phoneme conversion for text input |
| Deep Learning | torch, torchaudio, xformers | Model execution and optimization |
| Speech Recognition | whisperx, openai-whisper | Transcription and alignment |

Sources: [cog.yaml:4-23]()

## Predictor Implementation

The core of the Cog deployment is the `Predictor` class in `predict.py`, which implements the Cog interface for VoiceCraft.

### Predictor Architecture

```mermaid
graph TB
    subgraph "Predictor Class"
        Setup["setup()"]
        Predict["predict()"]
        
        subgraph "Model Management"
            ModelLoading["Load VoiceCraft Models"]
            TokenizerInit["Initialize Tokenizers"]
            WhisperInit["Initialize WhisperX"]
        end
        
        subgraph "Inference Pipeline"
            Transcription["Transcription\n(WhisperX)"]
            WordAlignment["Word-level Alignment"]
            TaskSelection["Task Selection\n(TTS or Editing)"]
            InferenceConfig["Inference Configuration"]
            ModelInference["Model Inference"]
            AudioOutput["Audio Output Generation"]
        end
    end
    
    Setup --> ModelLoading
    Setup --> TokenizerInit
    Setup --> WhisperInit
    
    Predict --> Transcription
    Transcription --> WordAlignment
    WordAlignment --> TaskSelection
    TaskSelection --> InferenceConfig
    InferenceConfig --> ModelInference
    ModelInference --> AudioOutput
```

Sources: [predict.py:92-333]()

### Setup Method

The `setup()` method initializes the models and tokenizers when the container starts:

1. Downloads model weights if not already cached
2. Loads the VoiceCraft models (giga330M, giga830M, TTS-enhanced)
3. Initializes the audio and text tokenizers
4. Loads the WhisperX transcription models

Sources: [predict.py:93-128]()

### Predict Method

The `predict()` method handles input processing and model inference:

1. Processes the input request parameters
2. Transcribes the original audio using WhisperX
3. Prepares the input for either text-to-speech or speech editing
4. Configures inference parameters
5. Runs the appropriate inference function
6. Returns the generated audio

The method handles two primary tasks:
- **Zero-shot text-to-speech**: Clones a voice from reference audio to generate new speech
- **Speech editing**: Modifies existing speech (substitution, insertion, deletion)

Sources: [predict.py:130-333]()

## Input Parameters

The Cog API accepts the following parameters for both TTS and speech editing tasks:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| task | string | Task type ("zero-shot text-to-speech", "speech_editing-substitution", etc.) | "zero-shot text-to-speech" |
| voicecraft_model | string | Model to use (giga330M.pth, giga830M.pth, giga330M_TTSEnhanced.pth) | "giga330M_TTSEnhanced.pth" |
| orig_audio | Path | Reference audio file | Required |
| orig_transcript | string | Transcript of reference audio (optional) | "" (uses WhisperX) |
| whisperx_model | string | WhisperX model for transcription | "base.en" |
| target_transcript | string | Text to synthesize or edit | Required |
| cut_off_sec | float | Seconds of reference audio to use (for TTS) | 3.01 |
| kvcache | int | Whether to use KV cache for faster inference | 1 |
| temperature | float | Sampling temperature | 1.0 |
| top_p | float | Top-p sampling parameter | 1.0 |
| stop_repetition | int | Controls repetition prevention | 3 |
| sample_batch_size | int | Number of samples to generate in parallel | 4 |

Sources: [predict.py:130-199]()

## Deployment Process

### Building and Deploying the Cog Container

To deploy VoiceCraft using Cog:

1. Install Cog according to the [official documentation](https://github.com/replicate/cog)
2. Clone the VoiceCraft repository:
   ```bash
   git clone https://github.com/jasonppy/VoiceCraft.git
   cd VoiceCraft
   ```

3. Build the Cog container:
   ```bash
   cog build
   ```

4. Test locally:
   ```bash
   cog predict -i task="zero-shot text-to-speech" \
              -i orig_audio=@path/to/audio.wav \
              -i target_transcript="Text to synthesize"
   ```

5. Deploy to Replicate:
   ```bash
   cog push r8.im/username/voicecraft
   ```

Sources: [README.md:22-34](), [cog.yaml:1-24]()

### Deployment Flow

```mermaid
flowchart TD
    Clone["Clone Repository"] --> Build["Build Cog Container"]
    Build --> Test["Test Locally"]
    Test --> Push["Push to Replicate or Other Platform"]
    Push --> APIEndpoint["Access via API Endpoint"]
    
    subgraph "Local Testing"
        Setup["Setup Environment"] --> LoadModels["Load VoiceCraft Models"]
        LoadModels --> RunPredict["Run Prediction Locally"]
    end
    
    subgraph "Production Deployment"
        ReplicateDeploy["Deploy on Replicate"] --> ScaleAPI["Scalable API Access"]
        SelfHosted["Self-Hosted Deployment"] --> CustomEndpoint["Custom API Endpoint"]
    end
    
    Test --> Setup
    Push --> ReplicateDeploy
    Push --> SelfHosted
```

Sources: [README.md:22-34](), [predict.py:92-333]()

## Usage Examples

### Zero-Shot Text-to-Speech API Call

To generate speech in the voice of a reference audio:

```bash
curl -X POST https://api.replicate.com/v1/predictions \
  -H "Authorization: Token YOUR_REPLICATE_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "version": "username/voicecraft:version",
    "input": {
      "task": "zero-shot text-to-speech",
      "orig_audio": "https://example.com/audio.wav",
      "target_transcript": "This is synthesized speech in the reference voice.",
      "cut_off_sec": 3.0,
      "temperature": 1.0,
      "top_p": 0.9,
      "sample_batch_size": 4
    }
  }'
```

### Speech Editing API Call

To edit a portion of existing speech:

```bash
curl -X POST https://api.replicate.com/v1/predictions \
  -H "Authorization: Token YOUR_REPLICATE_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "version": "username/voicecraft:version",
    "input": {
      "task": "speech_editing-substitution",
      "orig_audio": "https://example.com/audio.wav",
      "orig_transcript": "The quick brown fox jumps over the lazy dog.",
      "target_transcript": "The quick gray fox jumps over the lazy dog.",
      "temperature": 1.0,
      "top_p": 0.8,
      "stop_repetition": -1
    }
  }'
```

Sources: [predict.py:130-333]()

## Model Weights and Caching

The Cog deployment uses cached model weights to improve startup time. These weights include:

1. VoiceCraft models:
   - giga330M.pth
   - giga830M.pth
   - gigaHalfLibri330M_TTSEnhanced_max16s.pth (referred to as giga330M_TTSEnhanced.pth in the API)

2. Encodec model:
   - encodec_4cb2048_giga.th

3. WhisperX models:
   - whisperx_base
   - whisperx_small
   - whisperx_medium

The weights are downloaded during the first run and cached for subsequent runs.

Sources: [predict.py:97-128]()

## Troubleshooting

Common issues and solutions when deploying VoiceCraft with Cog:

| Issue | Possible Solution |
|-------|-------------------|
| GPU memory errors | Reduce `kvcache` to 0 to use less VRAM |
| Slow inference | Increase `sample_batch_size` for faster processing (requires more VRAM) |
| Repetitive output | Adjust `stop_repetition` and `top_p` parameters |
| Long silences | Increase `sample_batch_size` to 2, 3, or 4 |
| Transcription errors | Use a larger WhisperX model (medium.en) or provide your own transcript |

Sources: [predict.py:130-199]()

## Conclusion

Cog deployment provides a production-ready solution for serving VoiceCraft as an API. This approach is particularly useful for integrating VoiceCraft's zero-shot TTS and speech editing capabilities into applications that require a stable, scalable API endpoint. For other deployment options or more technical details about the VoiceCraft model itself, refer to other sections of this documentation.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RealEdit.txt](RealEdit.txt)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)

</details>



This page provides a comprehensive overview of VoiceCraft's core architectural components and how they interact to enable zero-shot speech editing and text-to-speech capabilities. We'll explore the model architecture, tokenization processes, alignment mechanisms, and inference pipelines that form the foundation of the system.

For information about user interfaces and deployment options, see [User Interfaces](#3). For details on working with VoiceCraft for specific tasks, see [Working with VoiceCraft](#5).

## System Architecture Overview

VoiceCraft is built around a neural codec language model that performs token infilling, enabling it to edit speech and generate speech in unseen voices. The system operates by tokenizing audio into discrete codes, aligning text with audio at the phoneme level, and generating audio based on textual input and reference audio.

```mermaid
flowchart TB
    subgraph "Core Model Components"
        VoiceCraftModel["VoiceCraftModel"] 
        TransformerEncoder["TransformerEncoder"]
        TokenEmbeddings["TokenEmbeddings"]
        PositionalEmbeddings["SinePositionalEmbedding"]
        PredictLayer["PredictLayer"]
        PatternProvider["DelayedPatternProvider"]
    end

    subgraph "Data Processing"
        AudioTokenizer["Audio Tokenizer (Encodec)"]
        TextTokenizer["Text Tokenizer (Phonemizer)"]
        MFA["Montreal Forced Aligner"]
    end

    subgraph "Inference Pipeline"
        Transcribe["Whisper/WhisperX Transcription"]
        Align["Text-Audio Alignment"]
        MaskIntervals["Mask Intervals Generation"]
        TokenInfilling["Token Infilling"]
        AudioGeneration["Audio Generation"]
    end

    VoiceCraftModel --> TransformerEncoder
    VoiceCraftModel --> TokenEmbeddings
    VoiceCraftModel --> PositionalEmbeddings
    VoiceCraftModel --> PredictLayer
    VoiceCraftModel --> PatternProvider
    
    AudioTokenizer --> VoiceCraftModel
    TextTokenizer --> VoiceCraftModel
    MFA --> Align
    
    Transcribe --> Align
    Align --> MaskIntervals
    MaskIntervals --> TokenInfilling
    TokenInfilling --> AudioGeneration
    VoiceCraftModel --> TokenInfilling
```

Sources: [models/voicecraft.py](), [README.md:1-20]()

## VoiceCraft Model Architecture

The `VoiceCraft` class is the central component of the system, implementing a neural codec language model that can perform both speech editing and text-to-speech tasks.

```mermaid
classDiagram
    class VoiceCraft {
        +args: Namespace
        +pattern: DelayedPatternProvider
        +text_embedding: TokenEmbedding
        +audio_embedding: ModuleList[TokenEmbedding]
        +mask_embedding: Parameter
        +text_positional_embedding: SinePositionalEmbedding
        +audio_positional_embedding: SinePositionalEmbedding
        +decoder: TransformerEncoder
        +predict_layer: ModuleList[Sequential]
        +forward(batch)
        +inference(x, x_lens, y, mask_interval, ...)
        +inference_tts(x, x_lens, y, ...)
    }
```

### Model Initialization

The VoiceCraft model is initialized with a configuration namespace `args` that defines parameters like:
- Number of codebooks (`n_codebooks`)
- Model dimension (`d_model`)
- Number of attention heads (`nhead`)
- Number of decoder layers (`num_decoder_layers`)
- Vocabulary sizes for text and audio tokens
- Special token indices (padding, empty token, end-of-generation)

The model can be loaded/saved using the HuggingFace Hub integration provided by the `PyTorchModelHubMixin` parent class.

Sources: [models/voicecraft.py:90-195]()

### Token Embeddings and Positional Encoding

VoiceCraft uses separate embedding layers for text and audio tokens:

1. **Text Embedding**: A single `TokenEmbedding` layer for phoneme tokens
2. **Audio Embedding**: Multiple `TokenEmbedding` layers (one per codebook)
3. **Mask Embedding**: Special embeddings for masked regions during token infilling
4. **Positional Embeddings**: Sinusoidal positional embeddings for both text and audio

```mermaid
flowchart LR
    subgraph "Input Processing"
        TextTokens["Text Tokens (phonemes)"]
        AudioTokens["Audio Tokens (codebooks)"]
        MaskTokens["Mask Tokens"]
    end

    subgraph "Embedding Layers"
        TextEmb["text_embedding: TokenEmbedding"]
        AudioEmb["audio_embedding: ModuleList[TokenEmbedding]"]
        MaskEmb["mask_embedding: Parameter"]
        TextPosEmb["text_positional_embedding: SinePositionalEmbedding"]
        AudioPosEmb["audio_positional_embedding: SinePositionalEmbedding"]
    end

    TextTokens --> TextEmb --> TextPosEmb --> ModelInput["Model Input"]
    AudioTokens --> AudioEmb --> AudioPosEmb --> ModelInput
    MaskTokens --> MaskEmb --> ModelInput
```

Sources: [models/voicecraft.py:137-164]()

### Transformer Decoder Architecture

VoiceCraft uses a transformer decoder architecture which consists of:

1. **Transformer Encoder Layers**: A stack of encoder layers with self-attention and feed-forward networks
2. **Layer Normalization**: Applied before attention and feed-forward networks
3. **Multi-head Attention**: For capturing dependencies between tokens
4. **Output Projection**: Multiple output layers (one per codebook) to predict audio tokens

The decoder architecture follows a causal (autoregressive) attention pattern during generation, with KV-caching for efficient inference.

Sources: [models/voicecraft.py:166-185](), [models/voicecraft.py:406-470]()

### Pattern Shifting Mechanism

VoiceCraft employs a delayed pattern mechanism for processing audio tokens. This is implemented through the `DelayedPatternProvider` class, which:

1. Applies a specific shift pattern to each codebook
2. Ensures autoregressive processing by masking future tokens
3. Handles special tokens like empty tokens and end-of-generation tokens

```mermaid
flowchart TB
    subgraph "Pattern Shifting Example"
        direction LR
        Original["Original Tokens [1,2,3,4,5]"]
        Shifted1["Codebook 1: [1,2,3,4,5,EOG]"]
        Shifted2["Codebook 2: [EMPTY,1,2,3,4,5,EOG]"]
        Shifted3["Codebook 3: [EMPTY,EMPTY,1,2,3,4,5,EOG]"]
        Shifted4["Codebook 4: [EMPTY,EMPTY,EMPTY,1,2,3,4,5,EOG]"]
    end

    Original --> PatternShift["pattern.get_pattern()"]
    PatternShift --> Shifted1
    PatternShift --> Shifted2
    PatternShift --> Shifted3
    PatternShift --> Shifted4
```

The pattern shifting creates a staggered structure where each codebook's tokens are delayed relative to the previous codebook, allowing the model to make use of future information from earlier codebooks when predicting later ones.

Sources: [models/voicecraft.py:198-262](), [models/codebooks_patterns.py]()

## Audio and Text Processing

### Audio Tokenization with Encodec

VoiceCraft uses Encodec, a neural audio codec, to convert raw audio into discrete tokens and vice versa. The system supports multiple codebooks (typically 4), each providing a different aspect of the audio representation.

```mermaid
flowchart LR
    Audio["Raw Audio (waveform)"] -- "Encode" --> Tokens["Audio Tokens [K codebooks]"]
    Tokens -- "Decode" --> Audio
```

The audio tokenization process:
1. Takes raw audio waveform as input
2. Encodes it into multiple codebooks of discrete tokens
3. Each codebook contributes different aspects of the audio information
4. During generation, predicted tokens are decoded back to waveform

Sources: [README.md:197-198](), [data/phonemize_encodec_encode_hf.py]()

### Text Tokenization and Phonemization

Text is processed through a phonemizer to convert it into phoneme sequences, which are then tokenized:

```mermaid
flowchart LR
    Text["Text Input"] -- "Phonemizer" --> Phonemes["Phoneme Sequence"]
    Phonemes -- "Tokenize" --> PhonemeTokens["Phoneme Tokens"]
```

VoiceCraft uses the phonemizer library with espeak-ng as the backend. The phoneme tokens are stored in a vocabulary file (`vocab.txt`).

Sources: [README.md:108-110](), [data/phonemize_encodec_encode_hf.py]()

### Montreal Forced Aligner (MFA) Integration

The Montreal Forced Aligner is used to align text with audio at the phoneme level. This alignment is crucial for:
1. Extracting voice prompts from reference audio
2. Determining which parts of audio to mask during speech editing
3. Creating training data with precise text-audio correspondence

```mermaid
flowchart TB
    Audio["Audio File"] --> MFA["Montreal Forced Aligner"]
    Transcript["Transcript"] --> MFA
    MFA --> Alignment["Phoneme-level Alignment"]
    Alignment --> TimedPhonemes["Timed Phoneme Sequences"]
    
    subgraph "MFA Setup"
        direction LR
        Dictionary["English ARPA Dictionary"]
        AcousticModel["English Acoustic Model"]
    end
    
    Dictionary --> MFA
    AcousticModel --> MFA
```

The alignment information provides timestamps for each phoneme in the audio, enabling precise manipulation during speech editing and voice cloning.

Sources: [README.md:116-119]()

## Inference Pipelines

VoiceCraft provides two main inference pipelines: speech editing and text-to-speech.

### Speech Editing Inference

The speech editing process allows for modifying specific segments of existing audio while preserving the original voice and prosody:

```mermaid
flowchart TB
    OriginalAudio["Original Audio"] --> AudioTokenize["Audio Tokenization"]
    AudioTokenize --> AudioTokens["Audio Tokens [K,T]"]
    
    OriginalText["Original Transcript"] --> Transcribe["Transcription"]
    EditedText["Edited Transcript"] --> TextDiff["Text Difference Detection"]
    Transcribe --> TextDiff
    
    TextDiff --> MaskIntervals["Mask Intervals"]
    AudioTokens --> MaskIntervals
    
    MaskIntervals --> ModelInput["Model Input Preparation"]
    TextTokenize["Text Tokenization"] --> ModelInput
    
    ModelInput --> Inference["VoiceCraft.inference()"]
    Inference --> GeneratedTokens["Generated Audio Tokens"]
    GeneratedTokens --> AudioDecode["Audio Decoding"]
    AudioDecode --> EditedAudio["Edited Audio"]
```

The main method for speech editing is `VoiceCraft.inference()`, which takes:
- Text tokens and their lengths
- Reference audio tokens
- Mask intervals indicating which parts to regenerate
- Sampling parameters (temperature, top-k/top-p)

Sources: [models/voicecraft.py:561-906]()

### Text-to-Speech Inference

The text-to-speech process generates new audio from text using a short reference audio clip to capture the voice characteristics:

```mermaid
flowchart TB
    ReferenceAudio["Reference Audio"] --> AudioTokenize["Audio Tokenization"]
    AudioTokenize --> RefAudioTokens["Reference Audio Tokens"]
    
    TargetText["Target Text"] --> TextTokenize["Text Tokenization"]
    TextTokenize --> PhonemeTokens["Phoneme Tokens"]
    
    RefAudioTokens --> PromptExtract["Voice Prompt Extraction"]
    PromptExtract --> VoicePrompt["Voice Prompt"]
    
    PhonemeTokens --> ModelInput["Model Input Preparation"]
    VoicePrompt --> ModelInput
    
    ModelInput --> Inference["VoiceCraft.inference_tts()"]
    Inference --> GeneratedTokens["Generated Audio Tokens"]
    GeneratedTokens --> AudioDecode["Audio Decoding"]
    AudioDecode --> GeneratedAudio["Generated Audio"]
```

The TTS inference is implemented in `VoiceCraft.inference_tts()`, which:
1. Takes phoneme tokens and a voice prompt as input
2. Autoregressively generates audio tokens codebook by codebook
3. Employs strategies to handle end-of-generation and special tokens
4. Converts the generated tokens back to audio using Encodec

Sources: [models/voicecraft.py:908-1084]()

## Training Components

VoiceCraft is trained using a masked token infilling objective where parts of the audio are masked and the model learns to predict them.

### Data Processing

The training data preparation involves:
1. Preprocessing utterances and transcripts
2. Encoding audio using Encodec
3. Converting transcripts to phoneme sequences
4. Creating a manifest file with metadata

Sources: [data/phonemize_encodec_encode_hf.py](), [README.md:173-201]()

### Training Loop

The training process is managed by the `Trainer` class, which handles:
1. Loading and initializing the model
2. Setting up optimizers and learning rate schedulers
3. Executing training and validation loops
4. Saving checkpoints and logs

```mermaid
flowchart TB
    subgraph "Trainer Initialization"
        direction LR
        ModelSetup["Model Setup"]
        DataloaderSetup["Dataloader Setup"]
        OptimizerSetup["Optimizer Setup"]
    end
    
    subgraph "Training Loop"
        direction TB
        BatchProcessing["Batch Processing"]
        ForwardPass["Forward Pass"]
        LossComputation["Loss Computation"]
        Backprop["Backpropagation"]
        OptimStep["Optimizer Step"]
        SchedulerStep["Scheduler Step"]
    end
    
    subgraph "Validation"
        direction TB
        ValForward["Validation Forward Pass"]
        ValLoss["Validation Loss"]
        Checkpointing["Model Checkpointing"]
    end
    
    ModelSetup --> TrainLoop["Training Loop"]
    DataloaderSetup --> TrainLoop
    OptimizerSetup --> TrainLoop
    
    TrainLoop --> BatchProcessing
    BatchProcessing --> ForwardPass
    ForwardPass --> LossComputation
    LossComputation --> Backprop
    Backprop --> OptimStep
    OptimStep --> SchedulerStep
    
    TrainLoop -- "Validation Interval" --> ValForward
    ValForward --> ValLoss
    ValLoss --> Checkpointing
    Checkpointing --> TrainLoop
```

The `forward` method of the VoiceCraft model implements the token infilling objective during training, which involves:
1. Masking random segments of the input audio tokens
2. Rearranging and shifting tokens based on codebook patterns
3. Computing loss between predicted and target tokens

Sources: [steps/trainer.py:21-468](), [models/voicecraft.py:472-559]()

## Model Variants

VoiceCraft comes in several model variants with different parameter sizes and training objectives:

| Model Version | Parameters | Training Objective | Recommended Use |
|---------------|------------|-------------------|-----------------|
| giga330M      | 330M       | General purpose   | All-around performance |
| giga830M      | 830M       | General purpose   | Higher quality, slower inference |
| 330M_TTSEnhanced | 330M    | TTS-optimized    | Text-to-speech tasks |
| 830M_TTSEnhanced | 830M    | TTS-optimized    | High-quality TTS |

The enhanced TTS models are fine-tuned specifically for text-to-speech tasks and provide improved performance for voice cloning.

Sources: [README.md:30]()

## Integration with External Tools

VoiceCraft integrates with several external tools and libraries to provide its functionality:

1. **Encodec**: For audio tokenization (from Facebook Research's AudioCraft)
2. **Phonemizer**: For converting text to phoneme sequences
3. **Montreal Forced Aligner**: For aligning text and audio
4. **Whisper/WhisperX**: For automatic transcription
5. **HuggingFace Hub**: For model sharing and loading

These integrations are managed through the appropriate initialization and API calls within the VoiceCraft codebase.

Sources: [README.md:101-120]()

---

For more detailed information about specific components, see:
- [VoiceCraft Model Architecture](#4.1) for an in-depth look at the neural codec language model
- [Tokenizers and Data Processing](#4.2) for details on audio and text processing
- [Montreal Forced Aligner Integration](#4.3) for alignment between text and audio

---

# Page: VoiceCraft Model Architecture

# VoiceCraft Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [inference_tts_scale.py](inference_tts_scale.py)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)

</details>



This document provides a technical overview of the VoiceCraft neural codec language model architecture, designed for zero-shot speech editing and text-to-speech synthesis. For information about the tokenizers and data processing components, see [Tokenizers and Data Processing](#4.2).

## 1. Overview

VoiceCraft is a transformer-based decoder-only model that processes both text and audio inputs to enable:

- Zero-shot text-to-speech (generating speech in a previously unseen voice)
- Speech editing (modifying specific parts of speech while preserving voice characteristics)
- Voice cloning (reproducing a speaker's voice from a short sample)

The model operates on discrete audio tokens produced by a neural audio codec (EnCodec) and employs a masking mechanism that enables speech editing and generation capabilities.

Sources: [models/voicecraft.py:90-96]()

## 2. High-Level Architecture

```mermaid
graph TD
    subgraph "VoiceCraft Model Components"
        TextEmb["TextEmbedding"]
        AudioEmb["AudioEmbedding (ModuleList)"]
        TextPosEmb["SinePositionalEmbedding (Text)"]
        AudioPosEmb["SinePositionalEmbedding (Audio)"]
        MaskEmb["MaskEmbedding (Parameter)"]
        Decoder["TransformerEncoder"]
        PredictLayer["PredictLayer (ModuleList)"]
        PatternProv["DelayedPatternProvider"]
    end
    
    TextTokens["Text Tokens"] --> TextEmb
    AudioTokens["Audio Tokens"] --> PatternProv
    PatternProv --> |"Pattern Shifting"| AudioEmb
    
    TextEmb --> TextPosEmb
    AudioEmb --> |"Sum codebook embeddings"| MaskInsert["Mask Insertion"]
    MaskInsert --> AudioPosEmb
    
    TextPosEmb --> |"x_input"| DecForward["dec_forward()"]
    AudioPosEmb --> |"y_input"| DecForward
    DecForward --> Decoder
    
    Decoder --> |"Transformer output"| PredictLayer
    PredictLayer --> |"Logits per codebook"| Sampling["Token Sampling"]
    Sampling --> OutputTokens["Generated Audio Tokens"]
```

Sources: [models/voicecraft.py:137-185](), [models/voicecraft.py:406-471]()

## 3. Core Components in Detail

### 3.1 Embedding Systems

#### Text Embedding

Transforms text tokens into continuous vector representations:

```mermaid
graph LR
    TextTokens["Text Tokens"] --> TextEmb["TokenEmbedding
    dim_model: d_model
    vocab_size: text_vocab_size+1"]
    TextEmb --> TextPosEmb["SinePositionalEmbedding
    dropout: text_positional_embedding_dropout
    alpha: learnable scale"]
    TextPosEmb --> EmbeddedText["Embedded Text"]
```

Sources: [models/voicecraft.py:137-141](), [models/voicecraft.py:153-158]()

#### Audio Embedding

Processes multiple codebooks (layers) of audio tokens:

```mermaid
graph LR
    AudioTokens["Audio Tokens [B,K,T]"] --> AudioEmb["ModuleList of TokenEmbeddings
    dim_model: audio_embedding_dim
    vocab_size: audio_vocab_size+n_special"]
    AudioEmb --> Sum["Sum codebook embeddings"] 
    Sum --> AudioPosEmb["SinePositionalEmbedding
    dropout: audio_positional_embedding_dropout"]
    AudioPosEmb --> EmbeddedAudio["Embedded Audio"]
```

Sources: [models/voicecraft.py:143-151](), [models/voicecraft.py:159-164](), [models/voicecraft.py:311-320]()

#### Mask Embedding

Used for speech editing, representing regions to be regenerated:

```python
self.mask_embedding = nn.Parameter(torch.randn(self.args.max_n_spans, self.args.d_model), requires_grad=True)
```

Sources: [models/voicecraft.py:152]()

### 3.2 Transformer Decoder Architecture

VoiceCraft uses a transformer encoder in a decoder-only configuration:

```mermaid
graph TD
    subgraph "Transformer Decoder"
        Attn["Multi-Head Attention
        nhead: nhead
        causal masking"]
        FFN["Feed Forward Network
        dim_feedforward: d_model*4"]
        LN1["LayerNorm"]
        LN2["LayerNorm"]
        DO1["Dropout: trm_dropout"]
        DO2["Dropout: trm_dropout"]
    end
    
    Input --> LN1
    LN1 --> Attn
    Attn --> |"+"| DO1
    Input --> |"Residual"| DO1
    DO1 --> LN2
    LN2 --> FFN
    FFN --> |"+"| DO2
    DO1 --> |"Residual"| DO2
    DO2 --> Output
```

The transformer stack consists of `num_decoder_layers` identical layers with pre-normalization.

Sources: [models/voicecraft.py:166-179]()

### 3.3 Pattern Provider and Codebook Handling

VoiceCraft uses a pattern-based approach for handling audio tokens across multiple codebooks:

```mermaid
graph TD
    AudioTokens["Audio Tokens [B,K,T]"] --> PatternProvider["DelayedPatternProvider
    n_q: n_codebooks"]
    PatternProvider --> |"get_pattern()"| Pattern["Pattern Sequence"]
    Pattern --> |"build_pattern_sequence()"| Shifted["Shifted Tokens"]
    
    subgraph "During Training/Inference"
        Shifted --> |"revert_pattern()"| Original["Original Sequence"]
    end
```

The pattern provider enables efficient handling of interleaved audio token sequences across multiple codebooks.

Sources: [models/voicecraft.py:116-116](), [models/voicecraft.py:254-262]()

### 3.4 Prediction Layers

Separate prediction layer for each codebook:

```mermaid
graph LR
    DecoderOutput["Decoder Output [B,T,D]"] --> PredLayers["ModuleList of Sequential:
    Linear(d_model, audio_vocab_size/2)
    GELU()
    Linear(audio_vocab_size/2, audio_vocab_size+n_special)"]
    PredLayers --> Logits["Logits [B,K,T,vocab_size]"]
    Logits --> Sampling["top_k_top_p_filtering()"]
    Sampling --> Tokens["Generated Tokens"]
```

Sources: [models/voicecraft.py:181-185](), [models/voicecraft.py:26-68]()

## 4. Data Flow During Training

The training process involves a complex flow of operations to handle masked language modeling for audio tokens:

```mermaid
flowchart TD
    subgraph "Input Preparation"
        Audio["Audio Tokens [B,K,T]"] --> MaskIntervals["prepare_mask_intervals()
        Create random masks"]
        MaskIntervals --> Rearrange["rearrange()
        Split into masked/unmasked regions"]
        Rearrange --> Shift["shift()
        Apply pattern shifting"]
        Shift --> InsertMask["insert_mask()
        Add mask tokens between segments"]
        InsertMask --> CatY["cat_y()
        Concatenate segments"]
        CatY --> EmbedY["embed_y()
        Convert to embeddings"]
    end
    
    Text["Text Tokens [B,T]"] --> TextEmb["Text Embedding"]
    
    subgraph "Forward Pass"
        TextEmb --> ConcatInputs["Concatenate text and audio inputs"]
        EmbedY --> ConcatInputs
        ConcatInputs --> AttnMask["Create attention masks
        - Text attends to text only
        - Audio attends to text and audio (causal)"]
        AttnMask --> Decoder["Transformer Decoder"]
        Decoder --> PredictLayer["Prediction Layer per codebook"]
        PredictLayer --> RemoveMask["remove_mask()
        Extract relevant predictions"]
        RemoveMask --> RevertPattern["revert_pattern()
        Restore original sequence order"]
    end
    
    subgraph "Loss Calculation"
        RevertPattern --> Loss["Cross-entropy loss per codebook"]
    end
```

Sources: [models/voicecraft.py:198-238](), [models/voicecraft.py:472-559]()

## 5. Inference Processes

### 5.1 Text-to-Speech (Zero-Shot TTS)

```mermaid
sequenceDiagram
    participant Text as Text Tokens
    participant Audio as Reference Audio Tokens
    participant Model as VoiceCraft Model
    participant Output as Generated Audio
    
    Text->>Model: Text tokens (phonemes)
    Audio->>Model: Short voice prompt (few seconds)
    
    Note over Model: Embed text and audio tokens
    
    loop Autoregressive Generation
        Model->>Model: dec_forward() with KV cache
        Model->>Model: Generate logits with predict_layer
        Model->>Model: Apply top-k/top-p sampling
        Model->>Model: Handle special tokens (EOG, padding)
        Model->>Model: Check for termination condition
    end
    
    Model->>Output: Decode audio tokens to waveform
```

Sources: [inference_tts_scale.py:42-105](), [models/voicecraft.py:561-887]()

### 5.2 Speech Editing

```mermaid
sequenceDiagram
    participant Audio as Original Audio Tokens
    participant Text as Modified Text Tokens
    participant Model as VoiceCraft Model
    participant Output as Edited Audio
    
    Audio->>Model: Original audio tokens
    Text->>Model: Modified text tokens
    
    Note over Model: Identify regions to modify
    
    Model->>Model: Create mask_intervals for modified regions
    Model->>Model: Rearrange audio with masks
    
    loop For Each Masked Region
        Model->>Model: Insert mask token
        
        loop Autoregressive Generation
            Model->>Model: dec_forward() with context
            Model->>Model: Predict next token
            Model->>Model: Apply sampling
            Model->>Model: Append to generated sequence
            Model->>Model: Check for end condition (all EOG)
        end
    end
    
    Model->>Output: Concatenate original and generated regions
```

Sources: [models/voicecraft.py:561-887]()

## 6. Model Parameters and Configuration

The VoiceCraft model is parameterized by several key configuration options:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `n_codebooks` | Number of audio token codebooks | 8 |
| `d_model` | Model dimension | 768 or 1024 |
| `nhead` | Number of attention heads | 12 or 16 |
| `num_decoder_layers` | Number of transformer layers | 12 or 24 |
| `text_vocab_size` | Size of text vocabulary | ~100 for phoneme tokens |
| `audio_vocab_size` | Size of audio vocabulary per codebook | 1024 or 2048 |
| `max_n_spans` | Maximum number of masked spans | 5 to 10 |
| `trm_dropout` | Dropout in transformer | 0.1 |
| `text_embedding_dropout` | Dropout for text embedding | 0.1 |
| `audio_embedding_dropout` | Dropout for audio embedding | 0.1 |

Sources: [models/voicecraft.py:106-121](), [steps/trainer.py:371-384]()

## 7. Special Tokens and Handling

VoiceCraft uses several special tokens with specific purposes:

| Token | Purpose |
|-------|---------|
| `empty_token` | Used for pattern shifting, indicates no token |
| `eog` | End-of-group token, marks the end of a segment |
| `eos` | End-of-sequence token (optional) |
| `audio_pad_token` | Padding token for audio sequences |
| `text_pad_token` | Padding token for text sequences |

During inference, special sampling techniques are employed to enhance generation quality:

```python
# Top-k and top-p (nucleus) sampling
logits = top_k_top_p_filtering(logits, top_k=top_k, top_p=top_p)
token = torch.multinomial(F.softmax(logits, dim=-1), num_samples=1)
```

Sources: [models/voicecraft.py:122-135](), [models/voicecraft.py:26-86]()

## 8. Training Configuration

The model is typically trained using:

- AdamW optimizer with learning rate scheduling
- Gradient accumulation for effective batch size
- Mixed precision training
- Distributed data parallel for multi-GPU training
- Dynamic batching based on sequence lengths

```mermaid
graph TD
    subgraph "Training Setup"
        Dataset["GigaSpeech Dataset"]
        Optimizer["AdamW/ScaledAdam"]
        Scheduler["LambdaLR/Eden"]
        Model["VoiceCraft Model"]
        DDP["DistributedDataParallel"]
    end
    
    Dataset --> |"get_batch()"| Trainer["Trainer"]
    Model --> DDP
    DDP --> Trainer
    Optimizer --> Trainer
    Scheduler --> Trainer
    
    Trainer --> |"forward()"| Loss["Loss Calculation"]
    Loss --> |"backward()"| Gradients["Gradient Accumulation"]
    Gradients --> |"step()"| Update["Parameter Update"]
    Update --> Scheduler
```

Sources: [steps/trainer.py:21-47](), [steps/trainer.py:419-459]()

---

# Page: Tokenizers and Data Processing

# Tokenizers and Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [data/phonemize_encodec_encode_hf.py](data/phonemize_encodec_encode_hf.py)
- [inference_tts.ipynb](inference_tts.ipynb)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)
- [z_scripts/e830M.sh](z_scripts/e830M.sh)

</details>



VoiceCraft relies on sophisticated tokenization and data processing mechanisms to convert between raw audio/text and the neural representations needed for the model. This page describes the tokenization systems for both text and audio data, as well as how these components integrate with the broader VoiceCraft architecture.

For information on the core model architecture, see [VoiceCraft Model Architecture](#4.1). For information about text-audio alignment, see [Montreal Forced Aligner Integration](#4.3).

## Overview

VoiceCraft uses two primary tokenization systems:

1. **Text Tokenizer**: Converts text into phoneme tokens that the model can process
2. **Audio Tokenizer**: Uses a neural codec to encode audio into discrete tokens across multiple codebooks

These tokenization systems serve as the bridge between human-understandable inputs (text, speech) and the neural representations needed by the VoiceCraft model.

```mermaid
graph TD
    subgraph "Input Processing"
        Text["Raw Text"] --> TextTok["TextTokenizer"]
        Audio["Raw Audio"] --> AudioTok["AudioTokenizer"]
    end
    
    subgraph "Neural Representations"
        TextTok --> Phonemes["Phoneme Tokens"]
        AudioTok --> Codes["Audio Codes (Multiple Codebooks)"]
    end
    
    subgraph "VoiceCraft Model"
        Phonemes --> TextEmb["Text Embedding"]
        Codes --> AudioEmb["Audio Embedding"]
        TextEmb --> TrfModel["Transformer Decoder"]
        AudioEmb --> TrfModel
    end
```

Sources: [inference_tts.ipynb:37-40](), [data/phonemize_encodec_encode_hf.py:31-32](), [models/voicecraft.py:137-151]()

## Text Tokenization

The `TextTokenizer` class converts natural language text into phoneme sequences. Phonemes represent the distinctive speech sounds in a language and provide a more consistent representation than raw text for speech synthesis tasks.

### Phonemization Process

1. The text is normalized and cleaned
2. Special handling is applied for punctuation and non-speech markers
3. Text is converted to phonemes using a backend system (espeak by default)
4. Phoneme sequences are converted to numerical tokens using a vocabulary mapping

```mermaid
graph LR
    Text["Raw Text"] --> TextCleaning["Text Cleaning"]
    TextCleaning --> Phonemization["Phonemization (espeak)"]
    Phonemization --> PhonemeSeq["Phoneme Sequence"]
    PhonemeSeq --> TokenLookup["Token ID Lookup"]
    TokenLookup --> PhonemeTokens["Phoneme Tokens"]

    subgraph "Vocabulary Mapping"
        Phn2Num["phn2num Dictionary"]
    end
    
    Phn2Num -- "Maps phonemes to IDs" --> TokenLookup
```

Sources: [inference_tts.ipynb:102](), [data/phonemize_encodec_encode_hf.py:31-108]()

### Special Token Handling

The text tokenization system handles various special tokens and markers:

- **Punctuation**: Converted to appropriate symbols (`<COMMA>` → `,`, `<PERIOD>` → `.`, etc.)
- **Non-speech markers**: Special handling for silence, music, noise, and other markers
- **Padding token**: The text pad token is defined as `text_vocab_size` (typically 100)

When working with the GigaSpeech dataset, additional preprocessing is performed to standardize special symbols and handle dataset-specific markers.

Sources: [data/phonemize_encodec_encode_hf.py:70-76](), [models/voicecraft.py:129-130]()

## Audio Tokenization

The `AudioTokenizer` class uses a neural codec model (Encodec) to convert raw audio waveforms into discrete token sequences. This process involves:

1. Processing audio through a neural encoder
2. Quantizing the continuous representations into discrete codes
3. Organizing these codes into multiple codebooks (streams)

### Neural Codec Encoding

VoiceCraft uses Encodec as its neural codec for audio tokenization. Encodec is a hierarchical neural audio codec that provides high-quality compression while generating discrete tokens suitable for language modeling.

```mermaid
graph TD
    AudioWav["Raw Audio Waveform"] --> EncodecModel["Encodec Neural Codec"]
    EncodecModel --> DiscreteTokens["Discrete Token Streams"]
    DiscreteTokens --> MultipleCodebooks["Multiple Codebooks (K=4)"]
    
    subgraph "Codebook Structure"
        CB1["Codebook 1 (Primary)"]
        CB2["Codebook 2"]
        CB3["Codebook 3"]
        CB4["Codebook 4 (Refinement)"]
    end
    
    MultipleCodebooks --> CB1
    MultipleCodebooks --> CB2
    MultipleCodebooks --> CB3
    MultipleCodebooks --> CB4
```

Sources: [inference_tts.ipynb:96-100](), [data/phonemize_encodec_encode_hf.py:60-61](), [models/voicecraft.py:132-135]()

### Codebook Structure and Token Representation

The audio representation consists of multiple codebooks (typically 4), each containing:

- A vocabulary of discrete tokens (typically 2048 standard tokens)
- Special tokens for padding, silence, and other control signals

Each codebook captures different aspects of the audio, with earlier codebooks representing core audio characteristics and later codebooks providing refinement.

The VoiceCraft model uses a hierarchical weighting system that emphasizes the primary codebooks:

```
--codebook_weight "[5,1,0.5,0.1]"
```

This weighting reflects the importance of each codebook when calculating loss during training, with the first codebook given 5x more weight than the second.

Sources: [z_scripts/e830M.sh:24](), [models/voicecraft.py:543-549]()

### Special Audio Tokens

The audio tokenization system uses several special tokens:

- **Empty token** (`2048`): Indicates a placeholder or absence of content
- **EOG token** (`2049`): End-of-Group marker, used to separate sections
- **Pad token** (`2050`): Used for padding to standardize sequence lengths
- **EOS token** (`2051`, optional): End-of-Sequence marker

These tokens play crucial roles in the model's pattern generation and understanding of audio structure.

Sources: [models/voicecraft.py:56-65](), [models/voicecraft.py:122-135](), [z_scripts/e830M.sh:19-24]()

## Data Processing Pipeline

The data processing pipeline transforms raw input materials into formats suitable for training or inference. This involves several stages, from dataset preparation to batch formatting.

### Dataset Preparation

For training, the GigaSpeech dataset is processed using the following steps:

1. Dataset loading from Hugging Face
2. Text cleaning and phonemization
3. Audio encoding with Encodec
4. Storage of tokens and metadata
5. Manifest creation for efficient loading

```mermaid
flowchart LR
    subgraph "Dataset Preparation"
        Raw["Raw Dataset"] --> Downloaded["Downloaded Audio & Text"]
        Downloaded --> TextProcessing["Text Processing & Phonemization"]
        Downloaded --> AudioProcessing["Audio Encoding (Encodec)"]
        TextProcessing --> PhonemeStorage["Phoneme Storage"]
        AudioProcessing --> CodeStorage["Encodec Codes Storage"]
        PhonemeStorage --> Manifest["Dataset Manifest"]
        CodeStorage --> Manifest
    end
    
    subgraph "Training Pipeline"
        Manifest --> DataLoader["GigaSpeech DataLoader"]
        DataLoader --> BatchProcessing["Batch Processing"]
        BatchProcessing --> ModelTraining["VoiceCraft Model Training"]
    end
```

Sources: [data/phonemize_encodec_encode_hf.py:77-126](), [steps/trainer.py:333-337]()

### Batch Processing

During training and inference, the data undergoes specific transformations:

1. **Masking and Rearrangement**: The model uses a masked training approach where sections of audio tokens are masked and must be predicted
2. **Pattern Application**: A pattern system shifts tokens to enforce autoregressive generation
3. **Tokenization and Embedding**: Tokens are embedded into vector representations

The complex token preparation process includes:

```mermaid
graph TD
    Y["Audio Tokens (y)"] --> MaskIntervals["Prepare Mask Intervals"]
    MaskIntervals --> Rearrange["Rearrange Tokens"]
    Rearrange --> Shift["Apply Pattern Shift"]
    Shift --> InsertMask["Insert Mask Tokens"]
    InsertMask --> Concatenate["Concatenate Sequences"]
    Concatenate --> Embed["Embed Tokens"]
    Embed --> ModelInput["Model Input"]
```

Sources: [models/voicecraft.py:323-373](), [models/voicecraft.py:198-237]()

## Integration with VoiceCraft Model

The tokenized representations are integrated into the VoiceCraft model through embedding layers and then processed by transformer layers.

### Token Embedding

1. Text tokens are embedded using `text_embedding`
2. Audio tokens from each codebook are embedded using corresponding layers in `audio_embedding`
3. Positional embeddings are added to provide sequence context

```mermaid
graph TD
    subgraph "Embedding Process"
        TextTokens["Text Tokens"] --> TextEmbed["Text Embedding Layer"]
        AudioTokens["Audio Tokens"] --> AudioEmbed["Audio Embedding Layer (per codebook)"]
        
        TextEmbed --> TextPosEmbed["Text Positional Embedding"]
        AudioEmbed --> AudioPosEmbed["Audio Positional Embedding"]
        
        TextPosEmbed --> InputEmbedding["Complete Input Embedding"]
        AudioPosEmbed --> InputEmbedding
    end
    
    subgraph "Transformer Processing"
        InputEmbedding --> TransformerDecoder["Transformer Decoder Layers"]
        TransformerDecoder --> OutputRepresentation["Output Representation"]
        OutputRepresentation --> PredictionLayer["Token Prediction Layer"]
    end
```

Sources: [models/voicecraft.py:137-179]()

### Inference Process

During inference, the model:

1. Processes text tokens through the embedding layers
2. Uses a prompt of audio tokens (for voice cloning)
3. Autoregressively generates new audio tokens
4. Handles special tokens to control generation flow

For text-to-speech, the process combines text tokens and a voice prompt to generate a new utterance in the same voice but with different content.

Sources: [inference_tts.ipynb:156-196](), [models/voicecraft.py:561-716]()

## Practical Usage

The tokenizers are instantiated with specific configurations for different use cases:

```python
# For text tokenization
text_tokenizer = TextTokenizer(backend="espeak")

# For audio tokenization
audio_tokenizer = AudioTokenizer(signature=encodec_fn, device=device)
```

Generation parameters control the token sampling during inference:

```python
# Hyperparameters for inference
top_k = 40          # Restricts sampling to top-k tokens
top_p = 1           # Controls nucleus sampling (1 = no effect)
temperature = 1     # Controls randomness (higher = more random)
silence_tokens = [1388, 1898, 131]  # Tokens that represent silence
```

These parameters significantly affect the quality and characteristics of the generated speech.

Sources: [inference_tts.ipynb:157-184]()

## Technical Specifications

The VoiceCraft tokenization system has the following specifications:

| Component | Configuration Value | Description |
|-----------|---------------------|-------------|
| Text vocabulary size | 100 | Number of unique phoneme tokens |
| Text pad token | 100 | Special token for padding text sequences |
| Audio vocabulary size | 2048 | Number of unique audio tokens per codebook |
| Number of codebooks | 4 | Number of parallel token streams for audio |
| Empty token | 2048 | Placeholder token in audio sequences |
| EOG token | 2049 | End-of-Group marker in audio sequences |
| Audio pad token | 2050 | Special token for padding audio sequences |
| EOS token | 2051 | End-of-Sequence marker (when enabled) |
| Encodec sample rate | 16000 Hz | Audio sampling rate for encoder input |
| Encodec code rate | 50 Hz | Temporal rate of discrete tokens |

Sources: [z_scripts/e830M.sh:51-60](), [models/voicecraft.py:126-135]()

## Training Data Processing

During model training, the data processing pipeline handles:

1. Dynamic batch size management to optimize GPU utilization
2. Gradient accumulation for effective larger batch sizes
3. Token-based metrics tracking (loss and accuracy per codebook)
4. Multiple codebook weighting for loss calculation

The training process uses both text tokens and audio tokens to predict the next audio tokens in sequence, applying a cross-entropy loss for each codebook weighted by the codebook weight configuration.

Sources: [steps/trainer.py:111-119](), [models/trainer.py:543-553]()

This tokenization and data processing system enables VoiceCraft to effectively learn the mapping between text and speech, allowing for high-quality zero-shot voice cloning and speech editing.

---

# Page: Montreal Forced Aligner Integration

# Montreal Forced Aligner Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/temp/mfa_alignments/5895_34622_000026_000002.csv](demo/temp/mfa_alignments/5895_34622_000026_000002.csv)
- [demo/temp/mfa_alignments/84_121550_000074_000000.csv](demo/temp/mfa_alignments/84_121550_000074_000000.csv)
- [inference_tts.ipynb](inference_tts.ipynb)
- [pretrained_models/.gitkeep](pretrained_models/.gitkeep)
- [tts_demo.py](tts_demo.py)

</details>



## Introduction

The Montreal Forced Aligner (MFA) is a critical component in VoiceCraft's pipeline for zero-shot text-to-speech (TTS) and speech editing. This document explains how MFA is integrated into VoiceCraft to create precise alignments between text transcripts and audio files, which are essential for high-quality voice cloning and speech editing tasks.

For information about the overall VoiceCraft architecture, see [Overview](#1). For details about processing text and audio tokens, see [Tokenizers and Data Processing](#4.2).

Sources: [inference_tts.ipynb:44-56](), [tts_demo.py:1-4]()

## What is Montreal Forced Aligner?

The Montreal Forced Aligner is an open-source tool that automatically aligns text transcripts with audio recordings at both the word and phoneme level. In VoiceCraft, MFA serves these primary purposes:

1. Identifying exact word boundaries in reference audio
2. Determining optimal prompt cut-off points for voice cloning
3. Enabling precise speech editing by mapping text to audio segments
4. Providing phoneme-level alignments for better synthesis quality

```mermaid
graph TB
    subgraph "Montreal Forced Aligner"
        direction TB
        AudioInput["Audio File"] --> MFA["MFA Alignment Engine"]
        TextTranscript["Text Transcript"] --> MFA
        Dictionary["Phonetic Dictionary<br>(english_us_arpa)"] --> MFA
        AcousticModel["Acoustic Model<br>(english_us_arpa)"] --> MFA
        MFA --> AlignmentOutput["CSV Alignment File<br>Word and Phoneme Timings"]
    end
    
    subgraph "VoiceCraft Pipeline"
        AlignmentOutput --> PromptExtraction["Prompt Extraction"]
        AlignmentOutput --> TextAudioSynchronization["Text-Audio Synchronization"]
        PromptExtraction --> VoiceCloning["Voice Cloning"]
        TextAudioSynchronization --> SpeechEditing["Speech Editing"]
    end
```

**Diagram: Montreal Forced Aligner's Role in VoiceCraft**

Sources: [inference_tts.ipynb:124-136](), [tts_demo.py:134-141]()

## Installation and Setup

VoiceCraft requires MFA to be installed and configured with specific models:

1. The English phonetic dictionary (`english_us_arpa`)
2. The English acoustic model (`english_us_arpa`)

These resources are installed during the VoiceCraft environment setup process. If you're setting up a new environment, you need to run:

```
mfa model download dictionary english_us_arpa
mfa model download acoustic english_us_arpa
```

Within the VoiceCraft codebase, these commands are typically executed during container creation or environment setup, as seen in the commented code in the inference notebook:

Sources: [inference_tts.ipynb:50-54]()

## Alignment Process

### Input Preparation

To use MFA in VoiceCraft, you need:

1. An audio file (reference voice sample)
2. A text transcript of the audio content

The system creates a temporary folder structure and prepares the files:

```mermaid
flowchart LR
    subgraph "Input Preparation"
        direction LR
        Audio["Reference Audio<br>(WAV file)"] --> TempFolder["Temporary Folder<br>(./demo/temp)"]
        Transcript["Text Transcript<br>(.txt file)"] --> TempFolder
    end
    
    subgraph "MFA Processing"
        TempFolder --> Alignment["MFA Alignment Process"]
        Alignment --> OutputCSV["Alignment CSV File<br>(Word and Phoneme Timings)"]
    end
```

**Diagram: MFA Input Preparation and Processing Flow**

Sources: [inference_tts.ipynb:110-123](), [tts_demo.py:121-133]()

### Running MFA

VoiceCraft executes MFA using a command-line call with specific parameters:

```
mfa align -v --clean -j 1 --output_format csv {temp_folder} english_us_arpa english_us_arpa {align_temp}
```

Key parameters include:
- `-v`: Verbose output for debugging
- `--clean`: Clean up temporary files
- `-j 1`: Use 1 process (for stability)
- `--output_format csv`: Generate CSV output files for easy parsing

If the alignment fails due to complex audio, increasing the beam size often solves the issue:

```
mfa align -v --clean -j 1 --output_format csv {temp_folder} english_us_arpa english_us_arpa {align_temp} --beam {beam_size} --retry_beam {retry_beam_size}
```

The beam size parameters control the search space for alignment and are configurable:
- Default beam size: 50 (configurable via `-bs` or `--beam_size`)
- Default retry beam size: 200 (configurable via `-rbs` or `--retry_beam_size`)

Sources: [inference_tts.ipynb:124-136](), [tts_demo.py:134-141]()

### Understanding MFA Output

MFA produces CSV files with detailed alignment information:

| Column | Description |
|--------|-------------|
| Begin | Start time of word/phoneme (seconds) |
| End | End time of word/phoneme (seconds) |
| Label | Word or phoneme label |
| Type | "words" or "phones" |
| Speaker | Speaker identifier |

Example from the alignment file:

```
Begin,End,Label,Type,Speaker
0.04,0.58,gwynplaine,words,temp
0.58,0.94,had,words,temp
...
0.04,0.1,G,phones,temp
0.1,0.13,W,phones,temp
...
```

This provides precise timing information for each word and phoneme, essential for determining where to cut the audio for prompts and for synchronizing generated audio with the original.

Sources: [demo/temp/mfa_alignments/5895_34622_000026_000002.csv:1-25]()

## Using MFA for Prompt Extraction

One of the key uses of MFA in VoiceCraft is determining the appropriate cut-off point for voice prompts.

### Finding Optimal Word Boundaries

VoiceCraft includes a function `find_closest_word_boundary()` in `tts_demo.py` that intelligently selects a cut-off point based on:

1. A target cut-off time in seconds
2. A margin parameter to ensure clean word boundaries
3. A tolerance parameter to find the best cut-off point

```mermaid
flowchart TB
    subgraph "Prompt Extraction Process"
        direction TB
        AlignmentFile["MFA Alignment CSV"] --> FindBoundary["find_closest_word_boundary()"]
        CutOffSec["Target Cut-off Time<br>(seconds)"] --> FindBoundary
        Margin["Margin Parameter<br>(seconds)"] --> FindBoundary
        Tolerance["Cut-off Tolerance<br>(seconds)"] --> FindBoundary
        FindBoundary --> OptimalCutOff["Optimal Cut-off Time<br>and Word Index"]
        OptimalCutOff --> PromptEndFrame["Calculate Prompt End Frame<br>prompt_end_frame = cut_off_sec * sample_rate"]
        PromptEndFrame --> ExtractPrompt["Extract Audio Prompt<br>for Voice Cloning"]
    end
```

**Diagram: MFA-based Prompt Extraction Process**

The function scans the alignment file to find a word boundary that:
- Is at or after the requested cut-off time
- Has sufficient margin before the next word
- Falls within the specified tolerance

This ensures that prompts end cleanly at word boundaries rather than cutting words in half, which would degrade synthesis quality.

Sources: [tts_demo.py:145-166](), [tts_demo.py:169-181]()

### Integration with Inference

The extracted prompt is then used for inference:

1. The audio before the cut-off point becomes the voice prompt
2. The transcript is split at the corresponding word
3. The target transcript is appended to the prompt transcript
4. The model generates new speech in the voice of the prompt

```mermaid
sequenceDiagram
    participant A as "Audio File"
    participant T as "Transcript"
    participant M as "MFA"
    participant B as "Boundary Finder"
    participant V as "VoiceCraft Model"
    
    A->>M: Input Audio
    T->>M: Input Transcript
    M->>B: Alignment CSV
    B->>B: find_closest_word_boundary()
    B->>V: Prompt End Frame
    A->>V: Audio up to End Frame (Prompt)
    T->>V: Concatenated Transcript
    V->>V: Generate Speech
    V-->>Output: New Audio in Prompt Voice
```

**Diagram: MFA-Informed Inference Process**

Sources: [inference_tts.ipynb:144-203](), [tts_demo.py:182-214]()

## MFA Configuration Parameters

VoiceCraft provides several configurable parameters for MFA integration:

| Parameter | CLI Flag | Default | Description |
|-----------|----------|---------|-------------|
| Beam Size | `-bs`, `--beam_size` | 50 | Search beam size for MFA alignment |
| Retry Beam Size | `-rbs`, `--retry_beam_size` | 200 | Retry beam size for failed alignments |
| Cut-off Margin | `-ma`, `--margin` | 0.04 | Margin in seconds between words for clean cuts |
| Cut-off Tolerance | `-cuttol`, `--cutoff_tolerance` | 1.0 | Tolerance in seconds for finding optimal cut point |

These parameters can be adjusted to handle different audio quality levels and alignment difficulties:

- For clean, studio-quality recordings, default settings typically work well
- For noisy or difficult audio, increasing beam sizes helps (e.g., 100/500)
- For speakers with unusual pacing, adjusting margin and tolerance improves results

Sources: [tts_demo.py:51-69]()

## Troubleshooting MFA Integration

### Common MFA Issues

1. **Alignment Failures**: If MFA fails to align the audio and transcript:
   - Try increasing the beam size and retry beam size
   - Check transcript accuracy (MFA is sensitive to transcript errors)
   - Ensure audio quality is sufficient (high background noise can cause failures)

2. **Inaccurate Alignments**: If alignments are not precise:
   - Review the CSV file and adjust the cut-off point manually
   - Break longer audio into smaller segments for better alignment
   - Simplify complex sentences in the transcript

3. **"Words count mismatch" Warning**: This warning is common and can typically be ignored:
   ```
   WARNING:phonemizer:words count mismatch on 300.0% of the lines (3/1)
   ```

Sources: [inference_tts.ipynb:130-136](), [tts_demo.py:216]()

## Technical Implementation Details

The MFA integration in VoiceCraft follows this sequence of execution:

1. Copy audio and transcript to temporary folder
2. Run MFA through shell command
3. Parse the resulting CSV file
4. Find optimal word boundaries for prompt extraction
5. Pass the prompt end frame to the inference function

The key integration functions are:
- In notebooks: The MFA execution cells in [inference_tts.ipynb:124-136]()
- In scripts: The `find_closest_word_boundary()` function in [tts_demo.py:145-166]()

For more advanced usage, see [Speech Editing](#5.2) and [Long-Form Text-to-Speech](#5.3), which also leverage the MFA alignment information for their specific tasks.

Sources: [tts_demo.py:134-141](), [inference_tts.ipynb:124-136]()

---

# Page: Working with VoiceCraft

# Working with VoiceCraft

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference_speech_editing.ipynb](inference_speech_editing.ipynb)
- [inference_tts.ipynb](inference_tts.ipynb)

</details>



This document provides a practical guide for using VoiceCraft for various speech synthesis tasks. It covers the common workflows, essential components, and best practices for working with the system. For specific task implementations, see the dedicated pages for [Zero-Shot Text-to-Speech](#5.1), [Speech Editing](#5.2), and [Long-Form Text-to-Speech](#5.3).

## General Workflow Overview

Working with VoiceCraft follows a general pattern regardless of the specific task you're performing. Understanding this workflow will help you successfully implement any voice synthesis scenario.

### Basic Workflow Diagram

```mermaid
flowchart TD
    subgraph "Input Phase"
        refAudio["Reference Audio"]
        transcript["Transcript"]
        targetText["Target Text"]
    end

    subgraph "Processing Phase"
        alignment["Text-Audio Alignment"]
        promptExtraction["Voice Prompt Extraction"]
        tokenization["Text Tokenization"]
    end

    subgraph "Generation Phase"
        inference["VoiceCraft Inference"]
        audioDecoding["Audio Decoding"]
        outputAudio["Output Audio"]
    end

    refAudio --> alignment
    transcript --> alignment
    alignment --> promptExtraction
    promptExtraction --> inference
    targetText --> tokenization
    tokenization --> inference
    inference --> audioDecoding
    audioDecoding --> outputAudio
```

Sources: [README.md:5-9](), [inference_tts.ipynb:111-209]()

## Setting Up the Environment

Before working with VoiceCraft, you need to set up the necessary environment and components. This includes loading the model, tokenizers, and ensuring the Montreal Forced Aligner (MFA) is available.

### Code Components and Data Flow

```mermaid
flowchart LR
    subgraph "Model Loading"
        model["VoiceCraft Model"]
        huggingface["HuggingFace Hub"]
        config["Model Config"]
        phn2num["Phoneme-to-Number Mapping"]
    end

    subgraph "Tokenizers"
        audioTokenizer["AudioTokenizer"]
        textTokenizer["TextTokenizer"]
        encodec["Encodec Model"]
        espeak["eSpeak Backend"]
    end

    subgraph "Alignment Tools"
        mfa["Montreal Forced Aligner"]
        mfaDict["MFA English Dictionary"]
        mfaAcoustic["MFA Acoustic Model"]
    end

    huggingface --> model
    model --> config
    model --> phn2num
    encodec --> audioTokenizer
    espeak --> textTokenizer
    mfaDict --> mfa
    mfaAcoustic --> mfa
```

Sources: [inference_tts.ipynb:71-102](), [README.md:100-125]()

## Common Workflow Steps

Regardless of whether you're performing text-to-speech synthesis or speech editing, the following steps are common to all VoiceCraft workflows:

1. **Model and Tokenizer Setup**
2. **Reference Audio Processing**
3. **Text Alignment**
4. **Voice Prompt Extraction**
5. **Target Text Processing**
6. **Inference and Generation**

Let's explore each of these steps in detail.

### 1. Model and Tokenizer Setup

The first step is to load the VoiceCraft model and set up the necessary tokenizers:

```mermaid
flowchart TD
    subgraph "Model Loading Process"
        chooseModel["Choose Model Variant"]
        loadModel["Load VoiceCraft Model"]
        setupAudioTokenizer["Setup Audio Tokenizer"]
        setupTextTokenizer["Setup Text Tokenizer"]
    end

    chooseModel -- "giga330M, giga830M, 330M_TTSEnhanced, or 830M_TTSEnhanced" --> loadModel
    loadModel --> setupAudioTokenizer
    loadModel --> setupTextTokenizer
```

The VoiceCraft model is loaded from HuggingFace, along with the audio and text tokenizers:

```
# Load VoiceCraft model
model = voicecraft.VoiceCraft.from_pretrained("pyp1/VoiceCraft_[model_name]")

# Setup tokenizers
audio_tokenizer = AudioTokenizer(signature="[encodec_model_path]", device=device)
text_tokenizer = TextTokenizer(backend="espeak")
```

Sources: [inference_tts.ipynb:71-102]()

#### Available Model Variants

| Model Name | Size | Optimized For | Characteristics |
|------------|------|---------------|-----------------|
| giga330M | 330M parameters | General purpose | Base model trained on GigaSpeech |
| giga830M | 830M parameters | General purpose | Larger capacity base model |
| 330M_TTSEnhanced | 330M parameters | TTS | Fine-tuned for text-to-speech quality |
| 830M_TTSEnhanced | 830M parameters | TTS | Larger model with TTS enhancements |

Sources: [README.md:26-30](), [inference_tts.ipynb:74]()

### 2. Reference Audio Processing and 3. Text Alignment

To clone a voice, VoiceCraft needs a reference audio sample and its transcript. The Montreal Forced Aligner (MFA) is used to create a precise alignment between the text and audio:

```mermaid
flowchart TD
    subgraph "Alignment Process"
        prepAudio["Prepare Reference Audio"]
        prepTranscript["Prepare Transcript"]
        runMFA["Run Montreal Forced Aligner"]
        alignmentOutput["Alignment CSV Output"]
        determinePrompt["Determine Prompt Segment"]
    end

    prepAudio --> runMFA
    prepTranscript --> runMFA
    runMFA --> alignmentOutput
    alignmentOutput --> determinePrompt
```

Sources: [inference_tts.ipynb:111-136]()

### 4. Voice Prompt Extraction

Once alignment is completed, a segment of the reference audio is selected as the voice prompt:

```
cut_off_sec = 3.6  # Example cutoff time based on alignment
prompt_end_frame = int(cut_off_sec * sample_rate)
```

Sources: [inference_tts.ipynb:145-155]()

### 5. Target Text Processing and 6. Inference

The target text (what you want the cloned voice to say) is tokenized, and inference is performed using the VoiceCraft model:

```mermaid
flowchart TD
    subgraph "Inference Process"
        tokenizeText["Tokenize Target Text"]
        setupHyperparams["Setup Inference Hyperparameters"]
        runInference["Run Inference"]
        decodeAudio["Decode Audio Tokens"]
        finalOutput["Final Audio Output"]
    end

    tokenizeText --> runInference
    setupHyperparams --> runInference
    runInference --> decodeAudio
    decodeAudio --> finalOutput
```

Sources: [inference_tts.ipynb:156-208]()

## Key Inference Hyperparameters

The quality and characteristics of the generated speech can be controlled through various hyperparameters:

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| top_k | Number of tokens considered for sampling | 20-50 | Higher values increase diversity |
| top_p | Cumulative probability threshold | 0.8-1.0 | Lower values increase predictability |
| temperature | Randomness of sampling | 0.7-1.2 | Higher values increase randomness |
| stop_repetition | Stops generation after repeated tokens | 1-5 | Lower values reduce silence/stuttering |
| sample_batch_size | Number of parallel samples to generate | 1-5 | Higher values help find natural speech rate |
| seed | Random seed for reproducibility | Any integer | Same seed produces same output |

Sources: [inference_tts.ipynb:157-181]()

## Using VoiceCraft for Different Tasks

VoiceCraft can be used for various speech synthesis tasks. Here's how the workflow varies for each task:

```mermaid
flowchart TD
    subgraph "Common Setup"
        setup["Load Model & Tokenizers"]
    end
    
    subgraph "Task-Specific Workflows"
        ttsWorkflow["Zero-Shot TTS\n(inference_tts.ipynb)"]
        editingWorkflow["Speech Editing\n(inference_speech_editing.ipynb)"]
        longTTSWorkflow["Long-Form TTS\n(Break text into chunks)"]
    end
    
    subgraph "Interfaces"
        notebook["Jupyter Notebooks"]
        gradio["Gradio Web UI\n(gradio_app.py)"]
        cmdLine["Command Line\n(tts_demo.py, speech_editing_demo.py)"]
    end
    
    setup --> ttsWorkflow
    setup --> editingWorkflow
    setup --> longTTSWorkflow
    
    ttsWorkflow --> notebook
    ttsWorkflow --> gradio
    ttsWorkflow --> cmdLine
    
    editingWorkflow --> notebook
    editingWorkflow --> gradio
    editingWorkflow --> cmdLine
    
    longTTSWorkflow --> gradio
```

Sources: [README.md:10-63](), [inference_tts.ipynb:1-10]()

### Zero-Shot Text-to-Speech

Zero-shot TTS involves generating speech in a new voice based on a short reference sample. The implementation is in [inference_tts.ipynb]() and [tts_demo.py]().

Key steps:
1. Process reference audio and transcript with MFA
2. Extract voice prompt (typically 3-6 seconds)
3. Tokenize target text
4. Run inference with appropriate hyperparameters

Sources: [inference_tts.ipynb:111-208](), [README.md:49-53]()

### Speech Editing

Speech editing involves modifying parts of existing speech while preserving the speaker's voice and other characteristics. The implementation is in [inference_speech_editing.ipynb]() and [speech_editing_demo.py]().

Key differences from TTS:
1. Both original audio and the desired modified transcript are inputs
2. The model preserves more characteristics of the original speech
3. Different hyperparameters may be needed for natural editing

Sources: [README.md:52-53]()

### Long-Form Text-to-Speech

For generating longer audio outputs, the text needs to be split into manageable chunks:

1. Split long text into sentences or paragraphs
2. Process each chunk separately
3. Concatenate the results

This is primarily implemented through the Gradio interface in [gradio_app.py]().

Sources: [README.md:152-160]()

## Integration Patterns

VoiceCraft can be integrated into various workflows and applications:

```mermaid
flowchart LR
    subgraph "Integration Options"
        notebook["Jupyter Notebooks"]
        pythonAPI["Python API"]
        cmdLineAPI["Command Line Tools"]
        gradioWeb["Gradio Web Interface"]
        huggingface["HuggingFace Spaces"]
    end
    
    subgraph "VoiceCraft Core"
        model["VoiceCraft Model"]
        inferenceFuncs["Inference Functions"]
    end
    
    notebook --> inferenceFuncs
    pythonAPI --> inferenceFuncs
    cmdLineAPI --> inferenceFuncs
    gradioWeb --> inferenceFuncs
    huggingface --> gradioWeb
    
    inferenceFuncs --> model
```

Sources: [README.md:10-17](), [README.md:134-161]()

### Command Line Usage

For straightforward integration or script-based workflows, VoiceCraft offers command-line tools:

```
python tts_demo.py --reference_audio path/to/audio.wav --target_text "Text to synthesize"
```

Sources: [README.md:55-62]()

### Programmatic Usage

For integration into larger Python applications, you can use the inference functions directly:

```python
# Import key components
from models import voicecraft
from data.tokenizer import AudioTokenizer, TextTokenizer
from inference_tts_scale import inference_one_sample

# Load model and tokenizers
model = voicecraft.VoiceCraft.from_pretrained("pyp1/VoiceCraft_[model_name]")
audio_tokenizer = AudioTokenizer(signature="[encodec_model_path]", device=device)
text_tokenizer = TextTokenizer(backend="espeak")

# Configure inference parameters
decode_config = {
    'top_k': 40, 
    'top_p': 1, 
    'temperature': 1,
    'stop_repetition': 3,
    'kvcache': 1,
    'codec_audio_sr': 16000,
    'codec_sr': 50,
    'silence_tokens': [1388, 1898, 131],
    'sample_batch_size': 3
}

# Run inference
concated_audio, gen_audio = inference_one_sample(
    model, config, phn2num, text_tokenizer, audio_tokenizer,
    audio_fn, target_transcript, device, decode_config, prompt_end_frame
)
```

Sources: [inference_tts.ipynb:157-184]()

### Web Interface

For user-friendly access, VoiceCraft provides a Gradio web interface:

```
python gradio_app.py
```

The interface provides options for:
- Model selection
- Task selection (TTS, Edit, Long TTS)
- Parameter adjustment
- Audio upload and playback

Sources: [README.md:134-161]()

## Tips for Optimal Results

For best results when working with VoiceCraft:

1. **Quality of reference audio**: Use clear, clean audio with minimal background noise
2. **Reference length**: 3-6 seconds of reference audio is typically sufficient
3. **Prompt selection**: Choose a prompt segment that captures the voice well
4. **Hyperparameter tuning**:
   - Increase `sample_batch_size` if speech rate seems unnatural
   - Reduce `stop_repetition` if there are long silences
   - Try different `seed` values for varied results
5. **Transcript alignment**: Ensure accurate transcription of reference audio

Sources: [inference_tts.ipynb:145-169]()

## Conclusion

This page has provided an overview of how to work with VoiceCraft for various speech synthesis tasks. For more detailed information about specific tasks, refer to:

- [Zero-Shot Text-to-Speech](#5.1) for voice cloning
- [Speech Editing](#5.2) for modifying existing speech
- [Long-Form Text-to-Speech](#5.3) for generating longer audio outputs

---

# Page: Zero-Shot Text-to-Speech

# Zero-Shot Text-to-Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/temp/mfa_alignments/5895_34622_000026_000002.csv](demo/temp/mfa_alignments/5895_34622_000026_000002.csv)
- [gradio_app.py](gradio_app.py)
- [inference_tts.ipynb](inference_tts.ipynb)
- [tts_demo.py](tts_demo.py)

</details>



## Purpose

This document details VoiceCraft's zero-shot text-to-speech (TTS) capability, which allows generating speech in the voice of a speaker using only a short reference audio sample without any model fine-tuning. The system combines a neural codec language model with audio and text tokenization to clone voices with minimal reference data.

For information about speech editing capabilities, see [Speech Editing](#5.2).

Sources: [gradio_app.py:200-206](), [tts_demo.py:1-7]()

## Overview

Zero-shot TTS in VoiceCraft enables voice cloning by extracting characteristics from a reference audio sample and applying them to generate new speech content. The process requires only a few seconds of reference audio and its transcript to produce high-quality voice clones.

### Data Flow

```mermaid
flowchart LR
    subgraph "Input"
        RefAudio["Reference Audio"]
        Transcript["Reference Transcript"]
        TargetText["Target Text"]
    end

    subgraph "Processing"
        MFA["Montreal Forced Alignment"]
        TextTokenizer["TextTokenizer"]
        AudioTokenizer["AudioTokenizer"]
        VoiceCraftModel["VoiceCraft Model"]
    end

    subgraph "Output"
        GeneratedAudio["Generated Audio"]
    end

    RefAudio --> MFA
    Transcript --> MFA
    MFA --> |"Word Timing"| PromptExtraction["Prompt Extraction"]
    RefAudio --> AudioTokenizer
    AudioTokenizer --> |"Audio Tokens"| PromptExtraction
    TargetText --> TextTokenizer
    TextTokenizer --> |"Phoneme Tokens"| VoiceCraftModel
    PromptExtraction --> |"Voice Prompt"| VoiceCraftModel
    VoiceCraftModel --> |"Generated Tokens"| AudioTokenizer
    AudioTokenizer --> |"Decode"| GeneratedAudio
```

Sources: [inference_tts.ipynb:24-41](), [tts_demo.py:97-119]()

## Components

Zero-shot TTS relies on several key components:

### VoiceCraft Model

The core neural codec language model comes in four variants:
- giga330M: 330 million parameters
- giga830M: 830 million parameters
- 330M_TTSEnhanced: 330M model optimized for TTS
- 830M_TTSEnhanced: 830M model optimized for TTS

```mermaid
classDiagram
    class VoiceCraft {
        +from_pretrained(repo_id)
        +load_state_dict(state_dict)
        +to(device)
        +eval()
    }
    
    class TextTokenizer {
        +backend: "espeak"
        +__call__(text)
    }
    
    class AudioTokenizer {
        +signature: EnCodec model path
        +encode(audio)
        +decode(tokens)
    }
    
    VoiceCraft --> TextTokenizer : uses
    VoiceCraft --> AudioTokenizer : uses
```

Sources: [inference_tts.ipynb:71-102](), [tts_demo.py:97-119]()

### Tokenizers

Two tokenizers handle different modalities:

1. **TextTokenizer**: Converts text to phoneme tokens using the espeak backend
2. **AudioTokenizer**: Encodes/decodes audio using the EnCodec neural codec

Sources: [inference_tts.ipynb:100-102](), [tts_demo.py:113-119]()

### Montreal Forced Aligner

The Montreal Forced Aligner (MFA) creates word-level alignments between the reference transcript and audio, enabling precise voice prompt extraction.

Sources: [inference_tts.ipynb:125-136](), [tts_demo.py:134-141]()

## Workflow

### 1. Preparation

```mermaid
flowchart TD
    LoadModel["Load VoiceCraft Model"]
    LoadTokenizers["Load Audio & Text Tokenizers"]
    PrepareAudio["Prepare Reference Audio & Transcript"]
    
    LoadModel --> ModelConfig["Configure Model"]
    LoadTokenizers --> PrepareAudio
    ModelConfig --> PrepareAudio
```

Sources: [inference_tts.ipynb:71-102](), [tts_demo.py:97-119]()

### 2. Transcript Alignment

```mermaid
flowchart TD
    subgraph "Alignment Process"
        direction LR
        Audio["Reference Audio"]
        Transcript["Reference Transcript"]
        MFA["Montreal Forced Aligner"]
        WordTimings["Word Timings"]
        
        Audio --> MFA
        Transcript --> MFA
        MFA --> WordTimings
        WordTimings --> CutoffSelection["Select Prompt Cutoff"]
    end
    
    CutoffSelection --> PromptExtract["Extract Voice Prompt"]
```

Sources: [inference_tts.ipynb:122-136](), [tts_demo.py:134-141](), [demo/temp/mfa_alignments/5895_34622_000026_000002.csv]()

### 3. Inference

```mermaid
flowchart TD
    subgraph "Inference Configuration"
        CodecParams["Codec Parameters:<br>codec_audio_sr, codec_sr"]
        GenerationParams["Generation Parameters:<br>top_k, top_p, temperature"]
        InferenceParams["Inference Parameters:<br>kvcache, stop_repetition,<br>sample_batch_size, seed"]
    end
    
    VoicePrompt["Voice Prompt"] --> InferenceProcess
    TargetText["Target Transcript"] --> InferenceProcess
    CodecParams --> InferenceProcess
    GenerationParams --> InferenceProcess
    InferenceParams --> InferenceProcess
    
    subgraph "Inference Process"
        direction LR
        InferenceFunction["inference_one_sample()"]
        TokenGeneration["Generate Audio Tokens"]
        TokenDecoding["Decode to Audio Waveform"]
        
        InferenceFunction --> TokenGeneration
        TokenGeneration --> TokenDecoding
    end
    
    InferenceProcess --> GeneratedAudio["Generated Audio"]
```

Sources: [inference_tts.ipynb:145-183](), [tts_demo.py:196-200]()

## Implementation Details

### Model Loading

The VoiceCraft model is loaded from Hugging Face using the `from_pretrained` method:

```mermaid
flowchart LR
    ModelName["Model Name Selection<br>giga330M/giga830M/etc."] --> FromPretrained["VoiceCraft.from_pretrained()"]
    FromPretrained --> ModelInstance["Model Instance"]
    ModelInstance --> DeviceTransfer["Move to Device (CPU/CUDA)"]
```

Sources: [inference_tts.ipynb:72-93](), [tts_demo.py:97-110]()

### Audio Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        AudioPath["Audio Path"]
        AudioInfo["Get Audio Info<br>torchaudio.info()"]
        PromptFrame["Calculate Prompt End Frame"]
    end
    
    subgraph "Text Processing"
        TargetText["Target Text"]
        TextTokenization["Text Tokenization"]
        PhonemeTokens["Phoneme Tokens"]
    end
    
    subgraph "Inference"
        InferOneFunction["inference_one_sample()"]
        ConcatAudio["Concatenated Audio<br>(Prompt + Generated)"]
        GenAudio["Generated Audio"]
    end
    
    AudioPath --> AudioInfo
    AudioInfo --> PromptFrame
    TargetText --> TextTokenization
    TextTokenization --> PhonemeTokens
    
    PromptFrame --> InferOneFunction
    PhonemeTokens --> InferOneFunction
    
    InferOneFunction --> ConcatAudio
    InferOneFunction --> GenAudio
```

Sources: [inference_tts.ipynb:149-183](), [tts_demo.py:172-200]()

## Key Parameters

The following parameters can be adjusted to control the TTS generation:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| cut_off_sec | End time of audio prompt (seconds) | 3.6 | 3+ seconds of reference recommended |
| top_k | Top-k sampling parameter | 40 | Controls token diversity |
| top_p | Top-p sampling parameter | 1.0 | Set to 1.0 to disable top-p sampling |
| temperature | Sampling temperature | 1.0 | Higher values increase randomness |
| stop_repetition | Repetition penalty | 3 | Reduces silent/repeated segments |
| sample_batch_size | Batch size for sampling | 3 | Higher values may improve quality |
| kvcache | Whether to use KV caching | 1 | Set to 0 to reduce VRAM usage |
| seed | Random seed | 1 | For reproducible results |

Sources: [inference_tts.ipynb:157-169](), [tts_demo.py:77-95]()

## Running Zero-Shot TTS

### Using the Gradio Interface

The Gradio interface provides a user-friendly way to run zero-shot TTS:

```mermaid
flowchart TD
    subgraph "Gradio Interface"
        UploadAudio["Upload Reference Audio"]
        Transcribe["Transcribe/Align"]
        SetPrompt["Set Prompt End"]
        EnterTarget["Enter Target Text"]
        RunTTS["Run TTS"]
        ListenOutput["Listen to Output"]
    end
    
    UploadAudio --> Transcribe
    Transcribe --> SetPrompt
    SetPrompt --> RunTTS
    EnterTarget --> RunTTS
    RunTTS --> ListenOutput
```

Sources: [gradio_app.py:428-568]()

### Using the Demo Script

For command-line usage, the `tts_demo.py` script provides a comprehensive interface:

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        SetParams["Set Parameters<br>--model_name, --cut_off_sec, etc."]
        RunScript["Run tts_demo.py"]
        OutputAudio["Generated Audio Files"]
    end
    
    SetParams --> RunScript
    RunScript --> OutputAudio
```

Sources: [tts_demo.py:24-72](), [tts_demo.py:200-214]()

### Using Jupyter Notebook

The `inference_tts.ipynb` notebook provides an interactive way to run and experiment with TTS:

```mermaid
flowchart TD
    subgraph "Jupyter Workflow"
        LoadDeps["Load Dependencies"]
        ConfigModel["Configure Model"]
        ConfigAudio["Configure Audio/Transcript"]
        RunMFA["Run MFA Alignment"]
        ConfigInfer["Configure Inference"]
        RunInfer["Run Inference"]
        PlayAudio["Play Generated Audio"]
    end
    
    LoadDeps --> ConfigModel
    ConfigModel --> ConfigAudio
    ConfigAudio --> RunMFA
    RunMFA --> ConfigInfer
    ConfigInfer --> RunInfer
    RunInfer --> PlayAudio
```

Sources: [inference_tts.ipynb:24-183]()

## Best Practices

For optimal zero-shot TTS results:

1. **Reference audio quality**: Use clear, noise-free recordings for better voice cloning
2. **Prompt length**: 3-6 seconds of reference audio is typically sufficient
3. **Parameter tuning**:
   - If long silences occur, reduce `stop_repetition` to 2 or 1
   - If speech sounds unnatural, increase `sample_batch_size` to 4 or higher
   - Try different seeds if the result is unsatisfactory
4. **Model selection**: Use the TTSEnhanced models for better TTS quality

Sources: [inference_tts.ipynb:145-169](), [tts_demo.py:86-95]()

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Out of memory (OOM) | Set `kvcache=0` or use a smaller model (330M) |
| MFA alignment fails | Increase `beam_size` and `retry_beam_size` parameters |
| Long silences in output | Reduce `stop_repetition` value |
| Unnatural speech | Adjust `sample_batch_size` and try different `seed` values |
| Phonemizer warnings | Can be safely ignored (warning about word count mismatch) |

Sources: [inference_tts.ipynb:164-169](), [tts_demo.py:86-95](), [tts_demo.py:216]()

---

# Page: Speech Editing

# Speech Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gradio_app.py](gradio_app.py)
- [inference_speech_editing.ipynb](inference_speech_editing.ipynb)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the speech editing capabilities in VoiceCraft. Speech editing allows users to modify specific segments of an existing audio recording while preserving the voice characteristics and the remainder of the audio content. For information about text-to-speech functionality, see [Zero-Shot Text-to-Speech](#5.1), and for long-form content generation, see [Long-Form Text-to-Speech](#5.3).

## Overview of Speech Editing

VoiceCraft's speech editing system enables precise modifications to audio recordings by replacing selected segments with new spoken content in the same voice. This capability allows for natural-sounding edits without requiring re-recording or sophisticated audio engineering skills.

```mermaid
graph TD
    subgraph "Speech Editing Process"
        InputAudio["Input Audio"] --> Transcribe["Transcribe Audio"]
        Transcribe --> Align["Align Text with Audio"]
        Align --> SelectEdit["Select Edit Region"]
        SelectEdit --> ProvideTxt["Provide New Text"]
        ProvideTxt --> Generate["Generate Modified Audio"]
        Generate --> OutputAudio["Output Audio"]
    end
```

Sources: [gradio_app.py:218-308](), [README.md:1-7]()

## Technical Architecture

The speech editing feature is built on VoiceCraft's neural codec language model that performs token infilling. The system integrates several components for audio processing, text alignment, and neural generation.

```mermaid
graph TB
    subgraph "Speech Editing Architecture"
        direction TB
        AudioInput["Input Audio"] --> AudioTokenizer["AudioTokenizer"]
        AudioTokenizer --> EncodecCodes["Audio Tokens"]
        AudioInput --> TranscribeModel["transcribe_model\n(Whisper/WhisperX)"]
        TranscribeModel --> AlignModel["align_model"]
        AlignModel --> WordTimings["Word-level Timings"]
        
        subgraph "Edit Selection"
            WordTimings --> EditBounds["edit_start_time/edit_end_time"]
            EditBounds --> MaskInterval["mask_interval"]
        end
        
        subgraph "Text Processing"
            EditText["Target Transcript"] --> TextTokenizer["TextTokenizer\n(phonemizer)"]
            TextTokenizer --> Phonemes["Phoneme Tokens"]
        end
        
        MaskInterval --> InferenceModel["inference_one_sample\n(VoiceCraft Model)"]
        EncodecCodes --> InferenceModel
        Phonemes --> InferenceModel
        
        InferenceModel --> GenAudioTokens["Generated Audio Tokens"]
        GenAudioTokens --> AudioTokenizer
        AudioTokenizer --> OutputAudio["Output Audio"]
    end
```

Sources: [gradio_app.py:281-308](), [gradio_app.py:106-121]()

## Speech Editing Workflow

### 1. Audio Input and Transcription

The process begins with uploading an audio file, which is transcribed using either Whisper or WhisperX to generate a text transcript with word-level timing information.

```mermaid
graph LR
    subgraph "Transcription Process"
        Audio["Audio File"] --> WhisperModel["transcribe_model.transcribe()"]
        WhisperModel --> Segments["segments with word timestamps"]
        Segments --> TranscribeState["transcribe_state"]
    end
```

Sources: [gradio_app.py:41-70](), [gradio_app.py:139-153]()

### 2. Text-Audio Alignment

For more precise word boundaries, VoiceCraft can perform forced alignment between the transcript and audio:

```mermaid
graph LR
    subgraph "Alignment Process"
        Transcript["Transcript"] --> AlignSegments["align_segments()"]
        Audio["Audio File"] --> AlignSegments
        AlignSegments --> AlignModel["align_model.align()"]
        AlignModel --> WordBoundaries["Word Boundaries"]
    end
```

Sources: [gradio_app.py:156-198]()

### 3. Edit Region Selection

Users can select which portion of the audio to edit using several methods:

- Choose words directly from the transcript using dropdown selectors
- Specify exact timestamps for the edit boundaries
- Use the "Edit word mode" to control how the boundaries are set

```mermaid
graph TD
    subgraph "Edit Region Selection"
        WordDropdowns["edit_from_word/edit_to_word\nDropdowns"] --> UpdateBound["update_bound_word()/update_bound_words()"]
        UpdateBound --> EditBoundaries["edit_start_time/edit_end_time"]
        
        EditWordMode["edit_word_mode\n('Replace half'/'Replace all')"] --> UpdateBound
    end
```

Sources: [gradio_app.py:356-376](), [gradio_app.py:483-487]()

### 4. Text Replacement and Generation

Once the edit region is selected, users provide the new text to replace the selected segment:

```mermaid
graph LR
    subgraph "Text Replacement"
        TargetText["Target Text"] --> SmartTranscript{"smart_transcript\nenabled?"}
        SmartTranscript -->|Yes| AutoConstruct["Automatically Construct\nFull Transcript"]
        SmartTranscript -->|No| ManualTranscript["User Provides\nComplete Transcript"]
        
        AutoConstruct --> FinalTranscript["Target Transcript"]
        ManualTranscript --> FinalTranscript
        
        FinalTranscript --> TokenizeText["Tokenize Text to Phonemes"]
    end
```

Sources: [gradio_app.py:284-297](), [gradio_app.py:379-387]()

### 5. Audio Generation

Finally, the system performs the actual speech editing using the neural model:

```mermaid
graph TD
    subgraph "Audio Generation"
        MaskInterval["mask_interval\n(edit region with margins)"] --> InferenceFunction["inference_one_sample()"]
        Audio["Original Audio"] --> InferenceFunction
        Transcript["Target Transcript"] --> InferenceFunction
        InferenceFunction --> GeneratedAudio["Generated Audio"]
    end
```

Sources: [gradio_app.py:298-308]()

## User Interfaces for Speech Editing

VoiceCraft offers several interfaces to access the speech editing functionality:

### Gradio Web Interface

The most user-friendly option is the Gradio web interface, which provides interactive controls for all speech editing parameters.

| Feature | Description | Location |
|---------|-------------|----------|
| Mode Selection | Select "Edit" mode | [gradio_app.py:471]() |
| Word Selection | Dropdowns to select edit boundaries | [gradio_app.py:483-484]() |
| Time Controls | Sliders to fine-tune edit boundaries | [gradio_app.py:486-487]() |
| Smart Transcript | Automatic transcript construction | [gradio_app.py:464]() |
| Edit Word Mode | Control how boundaries are set | [gradio_app.py:474-475]() |
| Generation Parameters | Control the generation quality | [gradio_app.py:503-520]() |

Sources: [gradio_app.py:434-597](), [README.md:146-153]()

### Jupyter Notebooks

For more programmatic control, VoiceCraft provides Jupyter notebooks:

```
inference_speech_editing.ipynb - Complete example of speech editing with code
```

Sources: [README.md:130]()

### Command Line Interface

For integration with other systems, a command-line interface is available:

```
speech_editing_demo.py - Command-line script for speech editing
```

Sources: [README.md:55-62]()

## Implementation Details

### 1. Audio Tokenization and Processing

VoiceCraft uses a neural codec approach where audio is tokenized into discrete codes:

```mermaid
graph LR
    subgraph "Audio Processing"
        AudioPath["audio_path"] --> AudioTokenizer["AudioTokenizer"]
        AudioTokenizer -->|Encoding| AudioTokens["Audio Tokens"]
        
        AudioTokens --> VoiceCraftModel["VoiceCraft Model"]
        VoiceCraftModel -->|Decoding| OutputTokens["Generated Tokens"]
        
        OutputTokens --> AudioTokenizer
        AudioTokenizer -->|Decoding| GeneratedAudio["Generated Audio"]
    end
```

Sources: [gradio_app.py:120](), [gradio_app.py:303-310]()

### 2. Mask Generation for Editing

For speech editing, VoiceCraft uses a mask interval to indicate which portion of the audio should be replaced:

```mermaid
graph LR
    subgraph "Mask Generation"
        EditStart["edit_start_time"] --> |"max(edit_start_time - left_margin, 1/codec_sr)"| MorphedSpan["morphed_span"]
        EditEnd["edit_end_time"] --> |"min(edit_end_time + right_margin, audio_dur)"| MorphedSpan
        LeftMargin["left_margin"] --> MorphedSpan
        RightMargin["right_margin"] --> MorphedSpan
        
        MorphedSpan --> |"round(spans * codec_sr)"| MaskInterval["mask_interval"]
        MaskInterval --> |"torch.LongTensor()"| TensorMask["mask_interval tensor"]
    end
```

Sources: [gradio_app.py:300-302]()

### 3. Smart Transcript Construction

When "smart transcript" is enabled, VoiceCraft automatically constructs the full transcript by preserving the parts outside the edit region and inserting the new text in the edit region:

```mermaid
graph TD
    subgraph "Smart Transcript Construction"
        Words["transcribe_state.words_info"] --> BeforeEdit["Words before edit_start_time"]
        Words --> AfterEdit["Words after edit_end_time"]
        
        BeforeEdit --> Concatenate["Concatenate"]
        NewText["New text for edit region"] --> Concatenate
        AfterEdit --> Concatenate
        
        Concatenate --> TargetTranscript["target_transcript"]
    end
```

Sources: [gradio_app.py:284-296]()

## Configuration Parameters

VoiceCraft's speech editing functionality can be fine-tuned using several parameters:

| Parameter | Purpose | Default | Notes |
|-----------|---------|---------|-------|
| `left_margin` | Margin to the left of editing segment | 0.08 | Controls transition smoothness |
| `right_margin` | Margin to the right of editing segment | 0.08 | Controls transition smoothness |
| `seed` | Random seed for generation | -1 | -1 for random seed |
| `temperature` | Controls randomness | 1.0 | Higher values = more random |
| `top_k` | Limits token selection to top K | 40 | Controls diversity |
| `top_p` | Nucleus sampling parameter | 1.0 | Default uses only top_k |
| `stop_repetition` | Prevents repetition | 3 | Set lower for less silence |
| `sample_batch_size` | Number of samples to generate | 3 | Higher = faster output |
| `kvcache` | Use KV cache for efficiency | 1 | Set to 0 for less VRAM usage |

Sources: [gradio_app.py:503-520](), [README.md:24]()

## Usage Examples

### Basic Speech Editing Workflow

1. Load an audio file
2. Transcribe using Whisper/WhisperX
3. Select edit region by choosing words or setting timestamps
4. Enter new text to replace the selected segment
5. Configure generation parameters if needed
6. Run the editing process
7. Download or save the edited audio

Sources: [gradio_app.py:218-321](), [README.md:152-170]()

## Best Practices

1. **Edit Region Selection**: Choose clean word boundaries for the most natural transitions
2. **Smart Transcript**: Enable smart transcript for easier editing
3. **Edit Word Mode**: Use "Replace half" for more precise control over word transitions
4. **Margins**: Adjust left and right margins to improve transition smoothness
5. **Repetition Control**: If the edited audio contains long silences, reduce the `stop_repetition` parameter

Sources: [gradio_app.py:474-475](), [gradio_app.py:513-515]()

## Troubleshooting

| Issue | Potential Solution |
|-------|-------------------|
| Unnatural transitions | Increase margins or adjust edit boundaries |
| Long silences in output | Reduce `stop_repetition` parameter |
| Memory issues | Set `kvcache=0` to use less VRAM |
| Slow performance | Increase `sample_batch_size` for faster generation |

Sources: [gradio_app.py:504-518]()

---

# Page: Long-Form Text-to-Speech

# Long-Form Text-to-Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gradio_app.py](gradio_app.py)

</details>



## Purpose and Scope

This document covers VoiceCraft's Long-Form Text-to-Speech (TTS) functionality, which enables the generation of audio for longer texts by splitting them into manageable chunks, processing each chunk individually, and then concatenating the results. Unlike basic zero-shot TTS (covered in [Zero-Shot Text-to-Speech](#5.1)), Long-Form TTS is specifically designed to handle longer content such as paragraphs, articles, or stories while maintaining voice consistency throughout.

## Overview

The Long-Form TTS feature addresses a common limitation in neural TTS systems: they often struggle with lengthy inputs due to memory constraints and the difficulty of maintaining coherence over extended sequences. VoiceCraft solves this by implementing a chunk-based processing approach that preserves the voice characteristics from a reference audio sample across all generated segments.

```mermaid
graph TD
    Input["Input Text"] --> Split["Split Text into Chunks"]
    Split --> |"chunks"| Process["Process Each Chunk"]
    Process --> |"audio segments"| Concatenate["Concatenate Audio"]
    Concatenate --> Output["Final Audio Output"]
    Output --> Select["Select Sentence for Regeneration"]
    Select --> Rerun["Rerun Selected Sentence"]
    Rerun --> Replace["Replace in Output"]
```

Sources: [gradio_app.py:222-244](), [gradio_app.py:312-321]()

## Text Splitting Methods

VoiceCraft provides two methods for splitting long-form text:

1. **Newline**: Splits text at newline characters
   - Useful for pre-formatted content with manual paragraph breaks
   - Preserves the author's intended text structure

2. **Sentence**: Uses NLTK's sentence tokenizer to automatically identify sentence boundaries
   - Better for flowing text without explicit formatting
   - More natural segmentation for most content

The splitting logic is implemented in the `run` function:

```mermaid
graph LR
    TextInput["Text Input"] --> SplitMethod["Split Method Selection"]
    SplitMethod --> |"Newline"| NewlineSplit["transcript.split('\n')"]
    SplitMethod --> |"Sentence"| NLTKSplit["sent_tokenize(transcript)"]
    NewlineSplit --> Chunks["Text Chunks Array"]
    NLTKSplit --> Chunks
```

Sources: [gradio_app.py:231-236]()

## Processing Pipeline

The Long-Form TTS processing pipeline consists of several key steps:

1. **Text Preparation**: Input text is cleaned and numbers are converted to words
2. **Chunk Processing**: Each text chunk is processed individually
3. **Voice Consistency**: The same reference audio is used for all chunks
4. **Audio Concatenation**: All generated audio segments are combined

```mermaid
graph TD
    subgraph "Long-Form TTS Processing Pipeline"
        Input["Long Text Input"] --> Clean["Clean Text & Convert Numbers"]
        Clean --> Split["Split into Chunks"]
        
        subgraph "For Each Chunk"
            Chunk["Text Chunk"] --> Phonemize["Phonemize Text"]
            Phonemize --> Generate["Generate Audio with VoiceCraft Model"]
            Generate --> Store["Store in audio_tensors List"]
        end
        
        Split --> Chunk
        Store --> Concat["Concatenate All Audio Segments"]
        Concat --> Output["Final Audio Output"]
    end
    
    ReferenceAudio["Reference Audio"] --> |"Same for all chunks"| Generate
```

Sources: [gradio_app.py:222-252](), [gradio_app.py:200-206]()

## Implementation Details

### Core Functions

The Long-Form TTS functionality is primarily implemented in the `run` function in `gradio_app.py`. Key components include:

1. **Text Splitting**: Lines 231-236 handle splitting text based on the selected method
2. **Audio Processing**: Lines 248-310 process each chunk and generate audio
3. **Audio Concatenation**: The `get_output_audio` function (lines 200-206) combines the audio tensors
4. **Regeneration**: Lines 317-321 handle the regeneration of specific sentences

```mermaid
graph LR
    subgraph "Code Structure"
        RunFunction["run() function"] --> TextSplitting["Text Splitting Logic"]
        TextSplitting --> ForLoop["Process Each Sentence"]
        ForLoop --> InferenceFunction["inference_one_sample()"]
        InferenceFunction --> AudioTensorsList["audio_tensors[] List"]
        AudioTensorsList --> GetOutputAudio["get_output_audio()"]
        GetOutputAudio --> OutputAudio["Final Audio"]
        
        SentenceSelector["sentence_selector"] --> LoadSentence["load_sentence()"]
        RerunButton["rerun_btn"] --> RunFunctionRerun["run() with mode='Rerun'"]
        RunFunctionRerun --> ReplaceAudio["Replace in audio_tensors"]
    end
```

Sources: [gradio_app.py:222-321]()

### Sentence Regeneration Feature

A distinctive feature of Long-Form TTS is the ability to regenerate specific sentences without reprocessing the entire text:

1. After initial generation, each sentence is indexed and added to a dropdown menu
2. Users can select any sentence to preview or regenerate
3. When a sentence is regenerated, it replaces only that segment in the final output

This feature is especially useful for fine-tuning problematic segments without regenerating the entire text.

Sources: [gradio_app.py:317-321](), [gradio_app.py:353](), [gradio_app.py:570-583]()

## User Interface

The Long-Form TTS mode in the Gradio interface provides several specialized controls:

1. **Mode Selection**: Radio button to select "Long TTS" mode
2. **Split Text Selection**: Radio button to choose between "Newline" and "Sentence" splitting
3. **Sentence Selector**: Dropdown menu showing all generated sentences (appears after generation)
4. **Rerun Button**: Button to regenerate the selected sentence

```mermaid
graph TD
    subgraph "UI Components for Long-Form TTS"
        ModeRadio["Mode Radio Button"] -->|"Long TTS"| SplitRadio["Split Text Radio Button"]
        SplitRadio -->|"Selected method"| TextArea["Text Input Area"]
        TextArea --> RunButton["Run Button"]
        RunButton --> SentenceDropdown["Sentence Selector Dropdown"]
        SentenceDropdown --> SentenceAudio["Individual Sentence Audio Player"]
        SentenceAudio --> RerunButton["Rerun Button"]
        RerunButton --> FullAudio["Complete Audio Output"]
    end
```

Sources: [gradio_app.py:434-498](), [gradio_app.py:553-555]()

## Customization Options

Several parameters can be adjusted to optimize long-form TTS generation:

| Parameter | Description | Default | Effect |
|-----------|-------------|---------|--------|
| `sample_batch_size` | Speech rate | 3 | Higher values produce faster speech |
| `stop_repetition` | Controls repetition | 3 | Lower values reduce silence, -1 disables |
| `temperature` | Randomness | 1 | Higher values increase variation |
| `top_k` | Sampling diversity | 40 | Lower values make output more deterministic |
| `kvcache` | Memory optimization | 1 | 0 uses less VRAM but slower inference |

Sources: [gradio_app.py:502-520]()

## Best Practices

To achieve optimal results with Long-Form TTS, consider these recommendations:

1. **Reference Audio Quality**: Use clear, high-quality reference audio with minimal background noise
2. **Text Preparation**: 
   - For newline splitting, organize text with logical paragraph breaks
   - Replace uncommon abbreviations, numbers, and symbols with their spoken form
3. **Chunk Size**: Very long sentences may benefit from manual splitting with newlines
4. **Voice Consistency**: Use a consistent emotional tone in your reference audio
5. **Sentence Regeneration**: Use the regeneration feature to fix problematic sentences rather than reprocessing the entire text

## Troubleshooting

Common issues and their solutions:

### Inconsistent Voice Between Chunks
- Ensure you're using the same reference audio for all segments
- Try adjusting the prompt end time to capture more voice characteristics
- Reduce temperature to minimize variation

### Unnatural Pauses Between Segments
- Try the "Sentence" splitting method instead of "Newline"
- Adjust the `stop_repetition` parameter to control silence (try values 1-2)
- If using newlines, ensure the text doesn't have multiple consecutive newlines

### Memory Limitations
- If you encounter "CUDA out of memory" errors, try:
  - Setting `kvcache` to 0
  - Reducing `sample_batch_size`
  - Further splitting very long texts into separate runs

### Odd Pronunciation
- Numbers, abbreviations, and special characters may cause issues
- Replace numbers with their word form manually for better results
- Add phonetic spellings for unusual proper nouns

Sources: [gradio_app.py:208-216](), [README.md:160-170]()

## Integration with Other VoiceCraft Features

Long-Form TTS builds upon the core VoiceCraft functionality and can be used in conjunction with other features:

1. It uses the same underlying voice cloning mechanism as regular TTS
2. The same model weights and inference pipeline are used
3. Most generation parameters affect both regular and long-form TTS

For more advanced speech editing capabilities, see [Speech Editing](#5.2).

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [data/phonemize_encodec_encode_hf.py](data/phonemize_encodec_encode_hf.py)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)
- [z_scripts/e830M.sh](z_scripts/e830M.sh)

</details>



This page covers advanced topics for power users and developers who want to extend VoiceCraft's capabilities, fine-tune models for specific use cases, or troubleshoot complex issues. For basic usage information, refer to the [Getting Started](#2) section, and for standard workflows, see [Working with VoiceCraft](#5).

## Training and Fine-tuning

VoiceCraft allows training new models or fine-tuning existing ones for improved performance in specific domains or languages.

### Training Pipeline Overview

The training process involves several components that work together to train the neural codec language model.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        RawAudio["Raw Audio"]
        Transcripts["Text Transcripts"]
        AudioTokenizer["Encodec Audio Tokenizer"]
        TextTokenizer["Phoneme Tokenizer"]
    end

    subgraph "Training Loop"
        Trainer["Trainer Class"]
        Model["VoiceCraft Model"]
        Optimizer["ScaledAdam/AdamW Optimizer"]
        LRScheduler["Learning Rate Scheduler"]
    end

    subgraph "Evaluation and Checkpointing"
        Metrics["Loss & Accuracy Metrics"]
        Validation["Validation Set Evaluation"]
        Checkpoint["Model Checkpointing"]
    end

    RawAudio --> AudioTokenizer
    Transcripts --> TextTokenizer
    AudioTokenizer --> |"Audio Tokens"| Trainer
    TextTokenizer --> |"Phoneme Tokens"| Trainer
    
    Trainer --> Model
    Model --> Optimizer
    Optimizer --> LRScheduler
    LRScheduler --> Trainer
    
    Trainer --> Metrics
    Metrics --> Validation
    Validation --> Checkpoint
    Checkpoint --> |"Save Best Model"| Trainer
```

Sources: [models/voicecraft.py:90-573](), [steps/trainer.py:21-468]()

### Data Preparation

Before training, you need to prepare your data by generating audio tokens and phoneme representations:

1. **Audio Tokenization**: Convert audio files into discrete tokens using EnCodec
2. **Text Phonemization**: Convert text transcripts into phoneme sequences

The script `data/phonemize_encodec_encode_hf.py` handles this process:

```mermaid
flowchart LR
    subgraph "Audio Processing"
        Audio["Audio Files"] --> EnCodec["EnCodec Model"]
        EnCodec --> AudioTokens["Discrete Audio Tokens"]
    end

    subgraph "Text Processing"
        Text["Text Transcripts"] --> Phonemizer["Text Tokenizer"]
        Phonemizer --> Phonemes["Phoneme Sequences"]
    end

    AudioTokens --> |".txt files"| CodeDir["encodec_16khz_4codebooks/"]
    Phonemes --> |".txt files"| PhnDir["phonemes/"]
    
    CodeDir --> TrainData["Prepared Training Data"]
    PhnDir --> TrainData
```

Sources: [data/phonemize_encodec_encode_hf.py:1-207]()

To prepare your own dataset, run:

```bash
python data/phonemize_encodec_encode_hf.py \
    --dataset_size xl \
    --download_to /path/to/dataset \
    --save_dir /path/to/save \
    --encodec_model_path /path/to/encodec/checkpoint.th \
    --n_workers 4
```

### Training Configuration

VoiceCraft training is highly configurable with numerous parameters that control model architecture, optimization, and training dynamics. The following table lists key parameters:

| Parameter Category | Key Parameters | Description |
|--------------------|----------------|-------------|
| **Model Architecture** | `d_model`, `nhead`, `num_decoder_layers` | Controls model size and complexity |
| **Tokenization** | `n_codebooks`, `audio_vocab_size`, `text_vocab_size` | Configuration for audio and text tokens |
| **Optimization** | `optimizer_name`, `lr`, `warmup_fraction` | Training optimization settings |
| **Training Process** | `gradient_accumulation_steps`, `val_every_n_steps` | Batch size and evaluation frequency |
| **Masking Strategy** | `mask_len_min`, `mask_len_max`, `mask_sample_dist` | Controls the masked span prediction task |

An example training script for an 830M parameter model is shown below:

```bash
torchrun --nproc_per_node=4 \
../main.py \
--d_model 2048 \
--nhead 16 \
--num_decoder_layers 16 \
--lr 0.05 \
--optimizer_name "ScaledAdam" \
--n_codebooks 4 \
--dataset gigaspeech \
--max_num_tokens 100000 \
--gradient_accumulation_steps 26 \
...
```

Sources: [z_scripts/e830M.sh:1-71]()

### Distributed Training

VoiceCraft uses PyTorch's Distributed Data Parallel (DDP) for multi-GPU training. The `Trainer` class handles:

1. Distributing model across GPUs
2. Gradient synchronization
3. Mixed precision training with automatic mixed precision (AMP)
4. Dynamic batch sizing based on sequence lengths
5. Checkpointing and evaluation

```mermaid
flowchart TD
    subgraph "Distributed Training Setup"
        Init["Initialize Process Group"]
        DataParallel["DistributedDataParallel Model"]
        DynamicBatch["Dynamic Batch Sampler"]
        GradientAccum["Gradient Accumulation"]
        AMP["Automatic Mixed Precision"]
    end

    subgraph "Per-Iteration Process"
        Forward["Forward Pass"]
        Loss["Loss Calculation"]
        Backward["Backward Pass"]
        Optimize["Optimizer Step"]
        LRUpdate["LR Scheduler Update"]
    end

    Init --> DataParallel
    DataParallel --> DynamicBatch
    DynamicBatch --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> |"After accumulation steps"| Optimize
    Optimize --> LRUpdate
    GradientAccum --> Backward
    AMP --> Forward
```

Sources: [steps/trainer.py:55-196]()

## Performance Optimization

### Inference Parameters Tuning

VoiceCraft's generation quality and speed can be optimized through several parameters in the `inference` method.

```mermaid
flowchart LR
    subgraph "Generation Parameters"
        TopK["top_k: Integer \n Controls diversity"]
        TopP["top_p: Float \n Nucleus sampling"]
        Temp["temperature: Float \n Output randomness"]
        StopRep["stop_repetition: Integer \n Prevents loops"]
        KVCache["kvcache: Integer \n Enables caching"]
    end

    subgraph "Inference Process"
        Sampling["Sampling Logic"]
        Generation["Token Generation"]
        DecodingLoop["Autoregressive Decoding"]
    end

    TopK --> Sampling
    TopP --> Sampling
    Temp --> Sampling
    Sampling --> Generation
    StopRep --> DecodingLoop
    KVCache --> DecodingLoop
    Generation --> DecodingLoop
```

Sources: [models/voicecraft.py:561-800]()

Key inference parameters include:

| Parameter | Description | Optimization Notes |
|-----------|-------------|-------------------|
| `top_k` | The number of highest probability tokens to keep | Higher values (10-50) increase diversity |
| `top_p` | Nucleus sampling threshold | Lower values (0.8-0.95) increase coherence |
| `temperature` | Controls randomness in sampling | Lower values (0.6-0.9) for deterministic output |
| `stop_repetition` | Prevents repetitive patterns | Set to 3-5 to avoid loops |
| `kvcache` | Enables key-value caching | Set to 1 for faster sequential generation |

Example usage:

```python
audio_output = model.inference(
    x=text_tokens,
    x_lens=text_tokens_length,
    y=prompt_tokens,
    mask_interval=mask_intervals,
    top_k=40,
    top_p=0.9,
    temperature=0.8,
    stop_repetition=4,
    kvcache=1
)
```

### Memory Optimization Techniques

For handling longer inputs or generating extended outputs, several memory optimization techniques can be employed:

1. **Key-Value Caching**: Reuse computed attention keys and values for previously generated tokens
2. **Chunking**: Process long sequences in chunks for TTS or editing
3. **Gradient Checkpointing**: Use during training to trade compute for memory
4. **Mixed Precision**: Use FP16 for faster computation with lower memory usage

```mermaid
flowchart TD
    subgraph "Long-Form Generation"
        Split["Split Text Into Chunks"]
        ChunkProcess["Process Each Chunk"]
        Concat["Concatenate Results"]
    end

    subgraph "Memory Optimization"
        KVCache["Key-Value Caching"]
        BatchSize["Reduce Batch Size"]
        SplitAudio["Split Long Audio"]
        MixedPrecision["Use Mixed Precision"]
    end

    Split --> ChunkProcess
    ChunkProcess --> |"Apply KV caching"| KVCache
    ChunkProcess --> Concat
    
    MemIssue["Memory Issues"] --> BatchSize
    MemIssue --> SplitAudio
    MemIssue --> MixedPrecision
```

### Quantization and Export

For deployment in resource-constrained environments, consider:

1. **Int8 Quantization**: Convert model weights to 8-bit integers
2. **ONNX Export**: Convert model to ONNX format for faster inference
3. **TorchScript**: Compile model for optimized execution

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| **Out of Memory** | Too large batch size or sequence length | Reduce `batch_size` or process in chunks |
| | | Reduce `max_len` parameter in encoding |
| **Low Quality Output** | Sub-optimal sampling parameters | Adjust `top_k`, `top_p`, and `temperature` |
| | Poor voice prompt | Use a higher-quality, clearly articulated prompt |
| **Repetitive Output** | Model stuck in a loop | Enable `stop_repetition` |
| | Poor sampling parameters | Increase `temperature` to add randomness |
| **Slow Inference** | KV cache not enabled | Set `kvcache=1` |
| | Too many codebooks being processed | Use a smaller model variant |
| **Silence or Noise** | Alignment issues | Check the alignment of text and audio |
| | Special tokens mishandling | Ensure silence tokens are properly handled |

Sources: [models/voicecraft.py:706-713]()

### Debugging Training Issues

When debugging training issues, check:

1. **Loss Divergence**: If loss becomes NaN, decrease learning rate or apply gradient clipping
2. **Overfitting**: Monitor validation loss vs. training loss
3. **Gradient Explosion**: Check for spikes in gradients using learning rate warmup
4. **Early Stopping**: Use early stopping if validation loss plateaus

```mermaid
flowchart TD
    subgraph "Training Issue Detection"
        NaNLoss["NaN Loss \n models/voicecraft.py"]
        LossDivergence["Loss Divergence \n steps/trainer.py"]
        GradExplosion["Gradient Explosion"]
        Overfitting["Validation Loss Increases"]
    end

    subgraph "Solutions"
        ReduceLR["Reduce Learning Rate"]
        GradClip["Apply Gradient Clipping"]
        EarlyStop["Enable Early Stopping"]
        RegularizeMore["Increase Regularization"]
    end

    NaNLoss --> |"Check for"| LossDivergence
    LossDivergence --> ReduceLR
    GradExplosion --> GradClip
    Overfitting --> EarlyStop
    Overfitting --> RegularizeMore
```

Sources: [steps/trainer.py:181-184]()

### Unexpected Behavior Diagnosis

For unexpected model behavior:

1. **Audio Token Issues**: Check if silence tokens are being properly handled
2. **Alignment Problems**: Verify word alignment quality from Whisper/MFA
3. **Voice Prompt Selection**: Choose clear, well-articulated sections for voice prompts
4. **Masking Strategy**: Adjust masking parameters for different editing tasks

```mermaid
flowchart TD
    subgraph "Inference Debugging"
        Diagnose["Diagnose Issue Type"]
        AudioCheck["Check Audio Tokens"]
        AlignCheck["Verify Alignment"]
        PromptCheck["Evaluate Voice Prompt"]
        MaskCheck["Review Mask Intervals"]
    end

    Diagnose --> AudioCheck
    Diagnose --> AlignCheck
    Diagnose --> PromptCheck
    Diagnose --> MaskCheck
    
    AudioCheck --> |"Verify"| SilenceTokens["Silence Tokens Handling"]
    AlignCheck --> |"Use"| BetterAlignment["Improve WhisperX Alignment"]
    PromptCheck --> |"Select"| ClearPrompts["Clear, Well-articulated Prompts"]
    MaskCheck --> |"Adjust"| MaskParams["Mask Length Parameters"]
```

By understanding and applying these advanced usage techniques, you can maximize VoiceCraft's potential for your specific use cases while avoiding common pitfalls.

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [RealEdit.txt](RealEdit.txt)
- [data/phonemize_encodec_encode_hf.py](data/phonemize_encodec_encode_hf.py)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)
- [z_scripts/e830M.sh](z_scripts/e830M.sh)
- [z_scripts/e830M_ft.sh](z_scripts/e830M_ft.sh)

</details>



This document covers the process of training new VoiceCraft models from scratch and fine-tuning existing pre-trained models. For information about inference and using pre-trained models, see [Working with VoiceCraft](#5).

## Overview of the Training Process

VoiceCraft models are trained using a transformer-based architecture that learns to predict audio tokens from text input and audio context. The training process involves:

1. Preparing training data by tokenizing text to phonemes and encoding audio to discrete tokens
2. Setting up a distributed training environment
3. Training the model with specialized techniques for masked language modeling
4. Monitoring and evaluating model performance

```mermaid
flowchart TB
    subgraph "Data Preparation"
        AudioData["Raw Audio Data"] --> PhonData["Phonemized Text"]
        AudioData --> EncData["Encodec Audio Tokens"]
    end
    
    subgraph "Training Setup"
        Config["Training Configuration"] --> TSetup["Trainer Setup"]
        Model["VoiceCraft Model"] --> TSetup
        Dataset["Dataset Creation"] --> TSetup
        PhonData --> Dataset
        EncData --> Dataset
    end
    
    subgraph "Training Loop"
        TSetup --> Forward["Forward Pass"]
        Forward --> Loss["Loss Calculation"]
        Loss --> Backward["Backward Pass"]
        Backward --> Optimize["Optimizer Step"]
        Optimize --> Validate["Periodic Validation"]
        Validate --> Checkpoint["Save Checkpoints"]
        Validate --> TensorBoard["TensorBoard Logging"]
    end
```

Sources: [steps/trainer.py:20-197](), [models/voicecraft.py:90-560]()

## Environment Setup

Before training VoiceCraft models, ensure your environment includes all required dependencies:

```mermaid
flowchart LR
    subgraph "Environment Requirements"
        Python["Python 3.9+"]
        Torch["PyTorch 2.0+"]
        conda["Conda Environment"]
        MFA["Montreal Forced Aligner"]
        AudioCraft["Audiocraft Library"]
        Encodec["EnCodec Model"]
    end
    
    Python --> conda
    Torch --> conda
    MFA --> conda
    AudioCraft --> conda
    Encodec --> conda
```

Sources: [Dockerfile:1-29]()

The Dockerfile provides a complete environment setup including all necessary dependencies. Key components include:

- PyTorch and TorchAudio
- Montreal Forced Aligner for text-audio alignment
- Audiocraft library (for EnCodec models)
- TensorBoard for monitoring training
- Phonemizer for text-to-phoneme conversion

## Data Preparation

Before training, audio data must be processed into a format suitable for VoiceCraft training.

### Phonemization and Audio Tokenization

```mermaid
flowchart TB
    subgraph "Data Processing Pipeline"
        Audio["Raw Audio"] --> Resample["Resample to 16kHz"]
        Text["Transcript Text"] --> Phonemize["Phonemize with TextTokenizer"]
        
        Resample --> EnCodec["EnCodec Encoding"]
        EnCodec --> AudioTokens["Discrete Audio Tokens"]
        Phonemize --> PhonemeTokens["Phoneme Sequences"]
        
        AudioTokens --> TrainingData["Training Data"]
        PhonemeTokens --> TrainingData
    end
```

Sources: [data/phonemize_encodec_encode_hf.py:1-205]()

The data preparation script performs these key steps:

1. Loads audio datasets (e.g., GigaSpeech) through the Hugging Face datasets API
2. Converts text to phoneme sequences using the `TextTokenizer`
3. Encodes audio using the EnCodec model to generate discrete audio tokens
4. Saves the processed data for training

The script supports configurable parameters such as:
- Maximum audio length
- EnCodec model path
- Sample rate and downsampling rate
- Batch size for efficient processing

## Training Configuration

VoiceCraft training includes numerous configurable parameters defined in training scripts:

### Training from Scratch

Key parameters for training from scratch:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--lr` | Learning rate | 0.05 |
| `--num_steps` | Total training steps | 50000 |
| `--warmup_fraction` | Fraction of steps for LR warmup | 0.01 |
| `--optimizer_name` | Optimizer selection | "ScaledAdam" |
| `--d_model` | Model dimension | 2048 |
| `--audio_embedding_dim` | Audio embedding dimension | 2048 |
| `--nhead` | Number of attention heads | 16 |
| `--num_decoder_layers` | Transformer decoder layers | 16 |
| `--n_codebooks` | Number of EnCodec codebooks | 4 |
| `--codebook_weight` | Weights for different codebooks | "[5,1,0.5,0.1]" |

Sources: [z_scripts/e830M.sh:17-71]()

### Fine-tuning Configuration

For fine-tuning, the configuration differs in several important ways:

| Parameter | Training Value | Fine-tuning Value | Notes |
|-----------|----------------|-------------------|-------|
| `--lr` | 0.05 | 0.00001 | Much lower learning rate for stability |
| `--num_steps` | 50000 | 500000 | More steps for gradual adaptation |
| `--warmup_fraction` | 0.01 | 0.1 | Longer warmup period |
| `--optimizer_name` | "ScaledAdam" | "AdamW" | Different optimizer for fine-tuning |
| `--load_model_from` | Not used | Path to model | Path to pre-trained model |
| `--codebook_weight` | "[5,1,0.5,0.1]" | "[3,1,1,1]" | Different weighting for codebooks |

Sources: [z_scripts/e830M_ft.sh:17-68]()

## Training Implementation

The training process is implemented in the `Trainer` class:

```mermaid
classDiagram
    class Trainer {
        +__init__(args, world_size, rank)
        +train()
        +validate_and_save()
        +validate(valid_loader)
        -_setup_meters()
        -_setup_progress()
        -_save_progress()
        -_setup_dataloader()
        -_setup_models()
        -_setup_optimizer()
        -seed_everything(seed)
    }
```

Sources: [steps/trainer.py:21-468]()

The `Trainer` class handles:

1. Distributed training setup with multiple GPUs
2. Model initialization and loading pre-trained weights
3. Optimizer and learning rate scheduler configuration
4. Training loop with gradient accumulation
5. Validation at specified intervals
6. Checkpointing and early stopping
7. TensorBoard logging for metrics tracking

### Model Architecture and Training Logic

The VoiceCraft model architecture plays a key role in the training process:

```mermaid
flowchart TB
    subgraph "VoiceCraft Model"
        x["Text Input (x)"] --> TextEmb["Text Embedding"]
        TextEmb --> PosEmb["Positional Embedding"]
        
        y["Audio Input (y)"] --> MaskIntervals["Mask Intervals"]
        MaskIntervals --> RearrangeY["Rearrange Audio"]
        RearrangeY --> ShiftY["Apply Pattern Shift"]
        ShiftY --> InsertMask["Insert Mask Tokens"]
        InsertMask --> CatY["Concatenate Audio"]
        CatY --> EmbedY["Embed Audio"]
        EmbedY --> AudioPosEmb["Audio Positional Embedding"]
        
        PosEmb --> DecoderInput["Decoder Input"]
        AudioPosEmb --> DecoderInput
        
        DecoderInput --> Decoder["Transformer Decoder"]
        Decoder --> PredictLayer["Prediction Layers"]
        PredictLayer --> Logits["Token Logits"]
        
        Logits --> RemoveMask["Remove Mask Tokens"]
        RemoveMask --> RevertPattern["Revert Pattern Shift"]
        RevertPattern --> LossCalc["Loss Calculation"]
    end
```

Sources: [models/voicecraft.py:396-559]()

The training process implements a specialized masked language modeling approach where:

1. Random spans of audio tokens are masked
2. The model learns to predict these masked spans
3. A pattern-shifting mechanism is used to create autoregressive dependencies
4. Multiple codebooks are predicted with different weights

## Running Training Jobs

### Training from Scratch

To train a VoiceCraft model from scratch:

1. Prepare your dataset using the phonemization and encodec encoding script
2. Configure your training parameters in a shell script similar to `e830M.sh`
3. Run the training script with appropriate GPU configuration

Example command:

```bash
# Using 4 GPUs
export CUDA_VISIBLE_DEVICES=0,1,2,3
export WORLD_SIZE=4

torchrun --nnodes=1 --rdzv-backend=c10d --rdzv-endpoint=localhost:41977 --nproc_per_node=${WORLD_SIZE} \
    main.py \
    --d_model 2048 \
    --audio_embedding_dim 2048 \
    --nhead 16 \
    --num_decoder_layers 16 \
    --lr 0.05 \
    # additional parameters...
```

Sources: [z_scripts/e830M.sh:1-71]()

### Fine-tuning Pre-trained Models

To fine-tune an existing model:

1. Prepare your dataset as for training from scratch
2. Configure fine-tuning parameters, particularly:
   - Set `--load_model_from` to the path of your pre-trained model
   - Use a lower learning rate (e.g., 0.00001)
   - Switch to AdamW optimizer for stability
3. Run the fine-tuning script

Example command:

```bash
export CUDA_VISIBLE_DEVICES=0,1,2,3
export WORLD_SIZE=4

torchrun --nnodes=1 --rdzv-backend=c10d --rdzv-endpoint=localhost:41977 --nproc_per_node=${WORLD_SIZE} \
    main.py \
    --load_model_from ./pretrained_models/giga830M.pth \
    --lr 0.00001 \
    --optimizer_name "AdamW" \
    # additional parameters...
```

Sources: [z_scripts/e830M_ft.sh:1-69]()

## Monitoring Training Progress

VoiceCraft uses TensorBoard for monitoring training metrics:

```mermaid
flowchart LR
    subgraph "Monitoring Metrics"
        Loss["Training Loss"]
        ValLoss["Validation Loss"]
        Top10Acc["Top-10 Accuracy"]
        LR["Learning Rate"]
        DataTime["Data Loading Time"]
        TrainTime["Training Time"]
    end
    
    subgraph "TensorBoard"
        Writer["SummaryWriter"]
    end
    
    Loss --> Writer
    ValLoss --> Writer
    Top10Acc --> Writer
    LR --> Writer
    DataTime --> Writer
    TrainTime --> Writer
```

Sources: [steps/trainer.py:79-136](), [steps/trainer.py:273-290]()

Key metrics tracked during training:
- Loss (training and validation)
- Top-10 accuracy (overall and per-codebook)
- Learning rate
- Processing times
- Effective token count per batch

## Checkpointing and Model Saving

The training process automatically saves:

1. The best model based on validation loss (`best_bundle.pth`)
2. The latest model at each validation interval (`bundle.pth`)
3. Training progress information for resuming interrupted training (`progress.pkl`)

Model checkpoints include:
- Model state dictionary
- Optimizer state
- Scheduler state
- Configuration parameters
- Phoneme-to-number mapping

Sources: [steps/trainer.py:198-242]()

## Advanced Training Techniques

VoiceCraft implements several advanced techniques for efficient training:

1. **Dynamic Batching**: Adapts batch size based on sequence length to maximize GPU utilization
2. **Gradient Accumulation**: Simulates larger batch sizes by accumulating gradients over multiple forward passes
3. **Mixed Precision Training**: Uses Torch's AMP (Automatic Mixed Precision) for faster training
4. **Distributed Training**: Supports multi-GPU training with synchronized gradient updates
5. **Early Stopping**: Halts training when validation metrics plateau

Sources: [steps/trainer.py:38-46](), [steps/trainer.py:85-151](), [steps/trainer.py:203-213]()

## Troubleshooting Training Issues

Common issues and solutions during training:

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| OOM errors | Too large batch size or model | Reduce batch size, use gradient accumulation |
| NaN losses | Too high learning rate | Reduce learning rate, add gradient clipping |
| Slow convergence | Learning rate too low | Adjust learning rate, check data quality |
| Overfitting | Training too long, small dataset | Apply early stopping, add regularization |
| GPU underutilization | Inefficient data loading | Increase number of workers, use dynamic batching |

Sources: [steps/trainer.py:97-109](), [steps/trainer.py:145-150]()

## Conclusion

Training and fine-tuning VoiceCraft models require careful configuration of hyperparameters and sufficient computational resources. The provided training scripts offer good starting points that can be adapted to specific use cases.

For optimal results, monitor training metrics closely and be prepared to adjust parameters such as learning rate, batch size, and model dimensions based on your specific dataset and computational constraints.

After training, you can use your custom models with the inference pipelines described in [Zero-Shot Text-to-Speech](#5.1) and [Speech Editing](#5.2).

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [gradio_app.py](gradio_app.py)
- [inference_tts_scale.py](inference_tts_scale.py)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)

</details>



This page describes techniques for optimizing the inference speed and output quality of VoiceCraft, a neural codec language model for zero-shot speech editing and text-to-speech synthesis. For information about training and fine-tuning the model, see [Training and Fine-tuning](#6.1).

## Overview of Performance Parameters

VoiceCraft provides several parameters that can be adjusted to balance generation speed and quality. These parameters are exposed through both the Gradio interface and programmatic APIs.

```mermaid
flowchart TD
    subgraph "Performance Configuration Parameters"
        kvcache["kvcache"]
        sample_batch_size["sample_batch_size"]
        stop_repetition["stop_repetition"]
        top_k["top_k"]
        top_p["top_p"]
        temperature["temperature"]
    end

    subgraph "Effects"
        memory["Memory Usage"]
        speed["Inference Speed"]
        quality["Output Quality"]
        repetition["Repetition Control"]
        diversity["Output Diversity"]
    end

    kvcache --> speed
    kvcache --> memory
    sample_batch_size --> quality
    sample_batch_size --> speed
    stop_repetition --> repetition
    top_k --> diversity
    top_p --> diversity
    temperature --> diversity
```

Sources: [gradio_app.py:504-520](), [inference_tts_scale.py:26-40]()

## Key-Value Caching

Key-Value (KV) caching is one of the most significant optimizations for speeding up the inference process in VoiceCraft. It stores the intermediate attention states to avoid redundant computation during autoregressive generation.

### How KV Caching Works

```mermaid
sequenceDiagram
    participant User
    participant Model as VoiceCraft Model
    participant Cache as KV Cache
    
    User->>Model: Request generation with kvcache=1
    activate Model
    
    Model->>Cache: Initialize cache for transformer layers
    
    loop For each generated token
        Model->>Model: Process prompt/previous tokens
        Model->>Cache: Store key-value pairs
        Model->>Model: Generate next token using cached computations
    end
    
    Model-->>User: Return generated audio
    deactivate Model
```

KV caching is controlled by the `kvcache` parameter, which can be set to:
- `1`: Enable KV caching (default, 4-8x faster inference)
- `0`: Disable KV caching (uses less VRAM but slower inference)

Sources: [models/voicecraft.py:713-720](), [gradio_app.py:511-512](), [inference_tts_scale.py:36]()

## Batch Sampling for Quality Improvement

VoiceCraft can generate multiple candidates in parallel and select the best one, improving output quality at the cost of increased computation time.

### Batch Sampling Process

```mermaid
flowchart TD
    input["Input Text & Reference Audio"]
    
    subgraph "Batch Sampling (sample_batch_size > 1)"
        batch["Duplicate input sample_batch_size times"]
        parallel["Generate in parallel with different random seeds"]
        selection["Select shortest/best generation"]
    end
    
    output["Final Generated Audio"]
    
    input --> batch
    batch --> parallel
    parallel --> selection
    selection --> output
```

The `sample_batch_size` parameter controls this behavior:
- `1`: Single-sample generation (default)
- `>1`: Generate multiple samples and select the best

For TTSEnhanced models (`330M_TTSEnhanced`, `830M_TTSEnhanced`), lower values (1-2) may be sufficient as these models are specifically trained for TTS.

Sources: [gradio_app.py:506-509](), [inference_tts_scale.py:37-38](), [inference_tts_scale.py:74-87]()

## Repetition Control

VoiceCraft includes a mechanism to prevent generating long silences or repetitive tokens, which can improve output quality.

### Repetition Control Implementation

```mermaid
flowchart LR
    subgraph "Token Generation Loop"
        check["Check if token repeats more than stop_repetition times"]
        adjust["Adjust logits to discourage repetition"]
        sample["Sample next token"]
    end
    
    check -->|"Repeated > threshold"| adjust
    check -->|"Not repeated enough"| sample
    adjust --> sample
```

The `stop_repetition` parameter controls this behavior:
- `-1`: Disable repetition control (no intervention)
- `1-4`: Stop repetition after this many consecutive occurrences (lower values = stricter control)

This is particularly useful for controlling silence tokens that may otherwise create long pauses in the generated audio.

Sources: [models/voicecraft.py:724-730](), [gradio_app.py:504-505](), [inference_tts_scale.py:35]()

## Sampling Strategy Parameters

VoiceCraft uses Top-K and Top-P (nucleus) sampling to control the diversity and quality of generated outputs.

| Parameter | Function | Default | Recommended Range |
|-----------|----------|---------|------------------|
| `top_k` | Limits sampling to K most likely tokens | 40 | 20-40 |
| `top_p` | Nucleus sampling threshold | 1.0 | 0.8-1.0 |
| `temperature` | Controls randomness | 1.0 | 0.8-1.2 |

The implementation uses a combined approach where both top-k and top-p filtering can be applied:

Sources: [models/voicecraft.py:26-86](), [gradio_app.py:515-518](), [inference_tts_scale.py:28-30]()

## Memory Management

### CUDA Memory Optimization

VoiceCraft includes several strategies to manage GPU memory efficiently:

1. **Cache clearing between runs**:
```python
# Empty CUDA cache between runs to prevent memory buildup
if torch.cuda.is_available():
    torch.cuda.empty_cache()
```

2. **Mixed precision during training** using `torch.cuda.amp.autocast` reduces memory usage while maintaining numerical stability.

3. **Gradient accumulation** allows processing larger effective batch sizes with limited GPU memory.

Sources: [inference_tts_scale.py:101-103](), [steps/trainer.py:45](), [steps/trainer.py:86-102](), [steps/trainer.py:90]()

## Performance Tuning Guide

### Hardware-Specific Optimization

```mermaid
flowchart TD
    start["Start"] --> hardware{"Hardware Type?"}
    
    hardware -->|"High-end GPU (≥16GB VRAM)"| highend["Enable all optimizations"]
    hardware -->|"Mid-range GPU (8-16GB VRAM)"| midrange["Balance optimizations"]
    hardware -->|"Low-end GPU (<8GB VRAM)"| lowend["Minimize memory usage"]
    
    highend --> high_settings["• kvcache=1
    • sample_batch_size=3-5
    • stop_repetition=3"]
    
    midrange --> mid_settings["• kvcache=1
    • sample_batch_size=1-2
    • stop_repetition=3"]
    
    lowend --> low_settings["• kvcache=0
    • sample_batch_size=1
    • stop_repetition=1"]
```

### Model-Specific Considerations

Different VoiceCraft model variants have different optimization requirements:

| Model | Size | Memory Requirements | Recommended Settings |
|-------|------|---------------------|---------------------|
| giga330M | 330M | Lower | Can use higher `sample_batch_size` |
| giga830M | 830M | Higher | May need `kvcache=0` on low VRAM GPUs |
| 330M_TTSEnhanced | 330M | Lower | `sample_batch_size=1` often sufficient |
| 830M_TTSEnhanced | 830M | Higher | `sample_batch_size=1` often sufficient |

Sources: [gradio_app.py:85-92](), [gradio_app.py:506-509]()

## Inference Pipeline With Optimizations

The following diagram shows where each optimization fits into the VoiceCraft inference pipeline:

```mermaid
flowchart TD
    input["Input: Text & Reference Audio"]
    
    subgraph "Inference Pipeline"
        direction LR
        tokenize["Tokenize Text & Audio"]
        model["VoiceCraft Model Inference"]
        decode["Decode to Audio"]
    end
    
    subgraph "Optimizations"
        kvcache_opt["KV Caching"]
        sampling_opt["Top-K/Top-P Sampling"]
        batch_opt["Batch Sampling"]
        repeat_opt["Repetition Control"]
    end
    
    input --> tokenize
    tokenize --> model
    model --> decode
    
    kvcache_opt -.-> model
    sampling_opt -.-> model
    batch_opt -.-> model
    repeat_opt -.-> model
    
    output["Output: Generated Audio"]
    decode --> output
```

Sources: [inference_tts_scale.py:42-105](), [models/voicecraft.py:573-599]()

## Programmatic Optimization Control

When using the VoiceCraft model programmatically, optimization parameters can be passed directly to the inference functions:

```python
# Example optimization configuration
decode_config = {
    "top_k": 40,
    "top_p": 1.0,
    "temperature": 1.0,
    "stop_repetition": 3,
    "kvcache": 1,
    "codec_audio_sr": 16000,
    "codec_sr": 50,
    "silence_tokens": [1388, 1898, 131],
    "sample_batch_size": 3
}

# The configuration is then passed to inference functions
concat_frames, gen_frames = model.inference_tts(
    text_tokens.to(device),
    text_tokens_lens.to(device),
    original_audio.to(device),
    top_k=decode_config['top_k'],
    top_p=decode_config['top_p'],
    temperature=decode_config['temperature'],
    stop_repetition=decode_config['stop_repetition'],
    kvcache=decode_config['kvcache'],
    silence_tokens=decode_config['silence_tokens']
)
```

Sources: [inference_tts_scale.py:250-272](), [inference_tts_scale.py:63-73](), [inference_tts_scale.py:76-87]()

## Web Interface Optimization Controls

The VoiceCraft Gradio interface exposes these optimization parameters through a collapsible "Generation Parameters" section:

```mermaid
graph TB
    subgraph "Gradio Web Interface"
        main["Main Interface"]
        params["Generation Parameters Section"]
    end
    
    subgraph "Parameter Controls"
        stop_rep["stop_repetition: Radio buttons (-1, 1-4)"]
        sample_bs["sample_batch_size: Number input"]
        seed["seed: Number input"]
        kvcache["kvcache: Radio buttons (0, 1)"]
        margins["left_margin, right_margin: Number inputs"]
        sampling["top_p, temperature, top_k: Number inputs"]
        codec["codec_audio_sr, codec_sr: Number inputs"]
        silence["silence_tokens: Text input"]
    end
    
    main --> params
    params --> stop_rep
    params --> sample_bs
    params --> seed
    params --> kvcache
    params --> margins
    params --> sampling
    params --> codec
    params --> silence
```

Sources: [gradio_app.py:502-520](), [gradio_app.py:557-582]()

## Performance Troubleshooting

Common performance issues and their solutions:

| Issue | Potential Cause | Solution |
|-------|----------------|----------|
| Out of memory errors | Model too large for GPU | Set `kvcache=0`, reduce `sample_batch_size` |
| Slow inference | KV caching disabled | Set `kvcache=1` if memory allows |
| Long silences in output | Repetitive tokens | Increase `stop_repetition` (1-3) |
| Poor output quality | Suboptimal sampling | Adjust `top_k` (try 20-40) |
| Inconsistent outputs | High randomness | Lower `temperature` (0.8-0.9) |

Sources: [gradio_app.py:504-518]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/pam.wav](demo/pam.wav)
- [gradio_app.py](gradio_app.py)
- [voicecraft-gradio-colab.ipynb](voicecraft-gradio-colab.ipynb)

</details>



This page provides solutions to common issues you may encounter when working with VoiceCraft. It covers installation problems, runtime errors, and quality issues in both speech editing and text-to-speech tasks. For performance optimization information, see [Performance Optimization](#6.2).

## Common Installation Issues

### Environment Setup Problems

```mermaid
flowchart TD
    A["Installation Error"] --> B{"Error Type"}
    B -->|"CUDA/PyTorch Mismatch"| C["Install Compatible PyTorch Version:<br/>pip install torchaudio==2.0.2 torch==2.0.1"]
    B -->|"Missing System Packages"| D["Install Required Packages:<br/>- ffmpeg<br/>- espeak-ng<br/>- festival"]
    B -->|"MFA Installation Failure"| E["Install MFA via Conda:<br/>conda install -c conda-forge montreal-forced-aligner=2.2.17<br/>openfst=1.8.2 kaldi=5.5.1068"]
    B -->|"Missing MFA Models"| F["Download Required Models:<br/>mfa model download dictionary english_us_arpa<br/>mfa model download acoustic english_us_arpa"]
    B -->|"Audiocraft Installation Error"| G["Install Specific Version:<br/>pip install -e git+https://github.com/facebookresearch/audiocraft.git@c5157b5..."]
```

Sources: [README.md:100-127]()

### Docker-Related Issues

```mermaid
flowchart TD
    A["Docker Issues"] --> B{"Problem Type"}
    B -->|"Build Failure"| C["Check Docker Installation<br/>Verify NVIDIA Container Toolkit"]
    B -->|"Container Won't Start"| D["Run start-jupyter Script<br/>Check Docker Logs"]
    B -->|"GPU Not Available"| E["Verify NVIDIA Drivers<br/>Run nvidia-smi Inside Container"]
    B -->|"Memory Issues"| F["Adjust Docker Memory Allocation"]
```

Sources: [README.md:68-98]()

## Model Loading Problems

### Failed Model Downloads

If model files fail to download automatically:

1. Create the directory structure: `./pretrained_models/`
2. Manually download models from [Hugging Face](https://huggingface.co/pyp1/VoiceCraft)
3. Place model files in the appropriate directory

### CUDA Out of Memory During Loading

```mermaid
flowchart TD
    A["CUDA OOM During<br/>Model Loading"] --> B{"Resolution Steps"}
    B --> C["Select Smaller Model<br/>(330M instead of 830M)"]
    B --> D["Free GPU Memory<br/>(Close Other Applications)"]
    B --> E["Set kvcache=0 in<br/>Generation Parameters"]
    B --> F["Use CPU Mode<br/>(Much Slower)"]
```

If you're encountering CUDA out of memory errors when loading models:

1. Select a smaller model variant (330M instead of 830M)
2. Close other GPU-intensive applications
3. Set `kvcache=0` in the generation parameters (see line 511 in [gradio_app.py:511]())
4. As a last resort, run on CPU (much slower)

Sources: [gradio_app.py:83-121]()

## Transcription and Alignment Issues

### Transcription Problems

If Whisper/WhisperX transcription fails or produces poor results:

1. Ensure your audio has clear speech with minimal background noise
2. Try different Whisper model sizes (base.en → small.en → medium.en → large)
3. For highly accented speech, using the multilingual "large" model may yield better results

### Alignment Failures

```mermaid
flowchart LR
    A["Alignment Failure"] --> B{"Error Type"}
    B -->|"Word Boundaries<br/>Incorrect"| C["Manual Adjustment of<br/>Word Timing Sliders"]
    B -->|"Complete Failure"| D["Try Different Alignment Method<br/>(Switch between WhisperX/Aeneas)"]
    B -->|"Numbers/Special<br/>Characters Issue"| E["Edit Transcript to<br/>Spell Out Numbers"]
```

Common alignment issues include:

1. **Word boundary detection fails**: Manually adjust the word timing sliders in the interface
2. **Numbers causing issues**: Edit the transcript to spell out numbers (e.g., "42" → "forty two")
3. **Complete alignment failure**: Try the alternative alignment method (WhisperX vs. Aeneas)

Sources: [gradio_app.py:139-198](), [gradio_app.py:208-216]()

## Generation and Quality Issues

### Poor Speech Quality

```mermaid
flowchart TD
    A["Poor Output Quality"] --> B{"Issue Type"}
    B -->|"Unnatural Pauses"| C["Adjust stop_repetition<br/>(Lower values = fewer pauses)"]
    B -->|"Slow Speech"| D["Increase sample_batch_size<br/>(Higher values = faster speech)"]
    B -->|"Robotic Voice"| E["Try Different Reference Audio<br/>with Clear Speech"]
    B -->|"Inconsistent Voice"| F["Use Shorter Prompt End Time<br/>(6-9 seconds optimal)"]
    B -->|"Unnatural Prosody"| G["Try Different Voice Models<br/>(TTS Enhanced models may help)"]
```

If you're experiencing issues with the generated speech quality:

1. **Unnatural pauses/silences**: Reduce the `stop_repetition` parameter (try 2 or 1)
2. **Slow speech rate**: Increase the `sample_batch_size` parameter (3-5 works well)
3. **Robotic voice**: Try using a different reference audio with clearer speech
4. **Inconsistent voice**: Use a shorter prompt end time (6-9 seconds is optimal)

Sources: [gradio_app.py:504-520](), [voicecraft-gradio-colab.ipynb:75-83]()

### Length and Memory Limitations

VoiceCraft has several important limitations to be aware of:

1. **Prompt length**: Keep prompt end time between 6-9 seconds for optimal results
2. **Total audio length**: The sum of prompt + generated audio should not exceed 16-17 seconds
3. **VRAM requirements**: Large spikes can occur, especially with WhisperX alignment (up to 13.5GB)

To work around these limitations:

1. For longer content, use the "Long TTS" mode and split text into shorter segments
2. For editing longer audio, make smaller edits in multiple passes

Sources: [voicecraft-gradio-colab.ipynb:75-94]()

## Interface-Specific Issues

### Gradio UI Problems

```mermaid
flowchart TD
    A["Gradio UI Issues"] --> B{"Problem Type"}
    B -->|"JSON Warnings"| C["Only Modify:<br/>- sample_batch_size<br/>- stop_repetition<br/>- seed"]
    B -->|"File Download<br/>Issues"| D["Rename .snd Files to<br/>.wav or .mp3 Manually"]
    B -->|"UI Elements<br/>Not Updating"| E["Refresh Browser<br/>or Restart Server"]
    B -->|"Misaligned Word<br/>Boundaries"| F["Manually Adjust Timing<br/>Using Sliders"]
```

Common Gradio interface issues include:

1. **JSON warnings**: Occur when modifying parameters other than `sample_batch_size`, `stop_repetition`, and `seed`
2. **File download problems**: Output audio downloads as `.snd` files - manually rename to `.wav` or `.mp3`
3. **UI elements not updating**: Refresh your browser or restart the Gradio server
4. **Word selection issues**: If word boundaries are incorrect, manually adjust using the sliders

Sources: [voicecraft-gradio-colab.ipynb:60-72](), [gradio_app.py:433-598]()

### Colab-Specific Issues

When running in Google Colab:

1. **VRAM spikes**: The T4 GPU in free Colab may struggle with larger models
2. **Session timeouts**: Long-running operations may cause Colab to disconnect
3. **Disk space limitations**: Generated audio and model files may exceed available space

To mitigate these issues:

1. Use smaller models (330M vs 830M)
2. Keep interactions with the UI consistent to avoid timeouts
3. Regularly clean up temporary files

Sources: [voicecraft-gradio-colab.ipynb:54-94]()

## Common Error Messages

### Model Not Loaded Error

```
Error: Transcription model not loaded
```

This occurs when trying to transcribe before loading models. Make sure to:
1. Click "Load models" after selecting desired models
2. Wait for model loading to complete before attempting transcription

### Align Model Required Error

```
Error: Align model required for whisperx backend
```

When using the whisperX backend:
1. Ensure the alignment model is set to "whisperX" (not None)
2. Click "Load models" again after changing settings

### Troubleshooting Model Loading Flow

```mermaid
flowchart TD
    A["Start"] --> B{"Select Models"}
    B --> C["Click 'Load Models'"]
    C --> D{"Loading Successful?"}
    D -->|"Yes"| E["Proceed to<br/>Transcribe/Align"]
    D -->|"No"| F{"Error Type"}
    F -->|"File Not Found"| G["Download Models<br/>Manually"]
    F -->|"CUDA OOM"| H["Choose Smaller<br/>Models"]
    F -->|"Other Error"| I["Check Console<br/>for Error Details"]
    G --> C
    H --> C
    I --> J["Restart App"]
    J --> B
```

Sources: [gradio_app.py:82-122]()

## Parameter Tuning

For optimal results, consider the following parameter adjustments based on common issues:

| Issue | Parameter to Adjust | Recommendation |
|-------|---------------------|----------------|
| Long silences | stop_repetition | Lower from 3 to 2 or 1 |
| Slow speech | sample_batch_size | Increase from 3 to 4 or 5 |
| Inconsistent quality | seed | Try different seed values |
| High VRAM usage | kvcache | Set to 0 to reduce memory (slower) |
| Robotic voice | top_k | Try 20 or 30 instead of 40 |

Sources: [gradio_app.py:504-520]()

## Technical Troubleshooting Process

If you encounter an issue not covered above, follow this general troubleshooting process:

1. **Check logs**: Look for error messages in the console or terminal
2. **Verify model loading**: Ensure all models loaded successfully
3. **Test with demo samples**: Try using the included demo files before your custom files
4. **Isolate components**: Test each part separately (transcription → alignment → generation)
5. **Memory monitoring**: Use `nvidia-smi` to monitor GPU memory usage during operation

If problems persist, consider filing an issue on the [GitHub repository](https://github.com/jasonppy/VoiceCraft) with detailed information about your setup and the specific error encountered.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [inference_tts_scale.py](inference_tts_scale.py)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)

</details>



This page provides a comprehensive reference for VoiceCraft's programming interfaces, allowing developers to integrate and utilize the VoiceCraft neural codec language model for zero-shot speech editing and text-to-speech applications. For information on using the available user interfaces, see [User Interfaces](#3), and for details on working with specific tasks, see [Working with VoiceCraft](#5).

## VoiceCraft Model Architecture Overview

```mermaid
graph TD
    subgraph "VoiceCraft Model"
        voice["VoiceCraft Class"]
        
        subgraph "Embedding Components"
            text_emb["text_embedding"]
            audio_emb["audio_embedding"]
            mask_emb["mask_embedding"]
            text_pos["text_positional_embedding"]
            audio_pos["audio_positional_embedding"]
        end
        
        subgraph "Core Architecture"
            decoder["decoder (TransformerEncoder)"]
            predict["predict_layer"]
        end
        
        subgraph "Pattern & Mask Handling"
            pattern["DelayedPatternProvider"]
            mask_intervals["prepare_mask_intervals()"]
            rearrange["rearrange()"]
            shift["shift()"]
            insert_mask["insert_mask()"]
        end
        
        subgraph "Generation & Sampling"
            topk["topk_sampling()"]
            top_k_p["top_k_top_p_filtering()"]
            inference["inference()"]
        end
    end
    
    voice --> text_emb
    voice --> audio_emb
    voice --> mask_emb
    voice --> text_pos
    voice --> audio_pos
    voice --> decoder
    voice --> predict
    voice --> pattern
    voice --> mask_intervals
    voice --> rearrange
    voice --> shift
    voice --> insert_mask
    voice --> inference
    inference --> topk
    topk --> top_k_p
```

Sources: [models/voicecraft.py:90-96](), [models/voicecraft.py:106-195]()

## VoiceCraft Model API

### VoiceCraft Class

The `VoiceCraft` class is the core model class that implements the neural codec language model for speech editing and text-to-speech generation.

```mermaid
classDiagram
    class VoiceCraft {
        +__init__(args, config)
        +prepare_mask_intervals(y_lens)
        +rearrange(y, non_mask_intervals, mask_intervals)
        +shift(rearranged_y)
        +insert_mask(shifted_y)
        +cat_y(inserted_y, mask_position, y_lens)
        +embed_y(cated_y, mask_position, mask_value)
        +prepare_input_target(y, y_lens)
        +remove_mask(logits, mask_position, new_y_lens)
        +revert_pattern(patterns, logits_use)
        +dec_forward(x_input, x_lens, ...)
        +forward(batch)
        +inference(x, x_lens, y, mask_interval, ...)
    }
```

Sources: [models/voicecraft.py:90-113]()

#### Initialization

The `VoiceCraft` class can be initialized in two ways:

1. Using a `Namespace` object containing model configuration:
   ```python
   model = VoiceCraft(args=args)
   ```

2. Using a dictionary containing model configuration:
   ```python
   model = VoiceCraft(config=config)
   ```

The class also implements the `PyTorchModelHubMixin` interface, allowing models to be easily saved to and loaded from the Hugging Face Hub.

Key initialization parameters include:

| Parameter | Description |
|-----------|-------------|
| `n_codebooks` | Number of audio codebooks |
| `d_model` | Model dimension |
| `nhead` | Number of attention heads |
| `num_decoder_layers` | Number of decoder layers |
| `text_vocab_size` | Size of text vocabulary |
| `audio_vocab_size` | Size of audio vocabulary |

Sources: [models/voicecraft.py:96-126]()

#### Key Methods

##### `forward(batch)`

The main forward method used during training.

**Parameters:**
- `batch`: Dictionary containing:
  - `x`: Text tokens tensor of shape (N, S)
  - `x_lens`: Text lengths tensor of shape (N)
  - `y`: Audio tokens tensor of shape (N, K, T)
  - `y_lens`: Audio lengths tensor of shape (N)

**Returns:**
- Dictionary containing:
  - `loss`: Training loss
  - `top10acc`: Top-10 accuracy
  - `top10acc_by_codebook`: Top-10 accuracy per codebook
  - `effective_ntoken`: Number of effective tokens

Sources: [models/voicecraft.py:472-559]()

##### `inference(x, x_lens, y, mask_interval, ...)`

The main inference method for speech editing.

**Parameters:**
- `x`: Text tokens tensor of shape (1, L)
- `x_lens`: Text lengths tensor of shape (1)
- `y`: Audio tokens tensor of shape (1, T, K)
- `mask_interval`: List of tensors containing mask start and end positions
- `top_k`: Top-k for sampling (default: -100)
- `top_p`: Top-p for nucleus sampling (default: 1.0)
- `temperature`: Temperature for sampling (default: 1.0)
- `stop_repetition`: Stop repetition after this many tokens (default: -1)
- `kvcache`: Whether to use KV-caching for faster inference (default: 1)
- `silence_tokens`: List of token IDs representing silence (default: [1388,1898,131])

**Returns:**
- Generated audio tokens

Sources: [models/voicecraft.py:561-788]()

### Sampling Utilities

VoiceCraft provides utilities for controlled sampling during generation:

#### `top_k_top_p_filtering(logits, top_k, top_p, filter_value, min_tokens_to_keep)`

Filters a distribution of logits using top-k and/or nucleus (top-p) filtering.

**Parameters:**
- `logits`: Logits tensor of shape (batch size, vocabulary size)
- `top_k`: If > 0, keep only top k tokens with highest probability
- `top_p`: If < 1.0, keep tokens with cumulative probability >= top_p
- `filter_value`: Value to assign to filtered logits (default: -inf)
- `min_tokens_to_keep`: Minimum number of tokens to keep (default: 1)

**Returns:**
- Filtered logits tensor

Sources: [models/voicecraft.py:26-68]()

#### `topk_sampling(logits, top_k, top_p, temperature)`

Performs sampling from a distribution using top-k and top-p filtering.

**Parameters:**
- `logits`: Logits tensor
- `top_k`: Number of highest probability tokens to keep
- `top_p`: Cumulative probability threshold
- `temperature`: Temperature for softmax

**Returns:**
- Sampled token ID

Sources: [models/voicecraft.py:71-86]()

## Inference Functions

```mermaid
graph TD
    subgraph "TTS Inference Flow"
        input_text["Input Text"]
        tokenize_text["tokenize_text()"]
        text_tokens["Text Tokens"]
        audio_prompt["Audio Prompt"]
        tokenize_audio["tokenize_audio()"]
        audio_tokens["Audio Tokens"]
        
        inference_tts["model.inference_tts()"]
        generated_tokens["Generated Tokens"]
        audio_decoder["audio_tokenizer.decode()"]
        output_audio["Output Audio"]
    end
    
    input_text --> tokenize_text
    tokenize_text --> text_tokens
    audio_prompt --> tokenize_audio
    tokenize_audio --> audio_tokens
    
    text_tokens --> inference_tts
    audio_tokens --> inference_tts
    inference_tts --> generated_tokens
    generated_tokens --> audio_decoder
    audio_decoder --> output_audio
```

Sources: [inference_tts_scale.py:42-105]()

### Text-to-Speech Inference Functions

#### `inference_one_sample(model, model_args, phn2num, text_tokenizer, audio_tokenizer, audio_fn, target_text, device, decode_config, prompt_end_frame)`

Performs text-to-speech inference for a single sample.

**Parameters:**
- `model`: VoiceCraft model instance
- `model_args`: Model arguments
- `phn2num`: Dictionary mapping phonemes to numbers
- `text_tokenizer`: Text tokenizer instance
- `audio_tokenizer`: Audio tokenizer instance
- `audio_fn`: Path to reference audio file
- `target_text`: Target text to synthesize
- `device`: Device to run inference on
- `decode_config`: Dictionary of decoding configurations
- `prompt_end_frame`: End frame of the prompt audio

**Returns:**
- `concat_sample`: Concatenated original and generated audio
- `gen_sample`: Generated audio only

Sources: [inference_tts_scale.py:42-105]()

#### `get_model(exp_dir, device=None)`

Loads a VoiceCraft model from a saved checkpoint.

**Parameters:**
- `exp_dir`: Directory containing the model checkpoint
- `device`: Device to load the model on (default: None, which uses CUDA if available)

**Returns:**
- `model`: Loaded VoiceCraft model
- `model_args`: Model arguments
- `phn2num`: Dictionary mapping phonemes to numbers

Sources: [inference_tts_scale.py:107-125]()

## Trainer API

```mermaid
graph TD
    subgraph "Trainer Components"
        trainer["Trainer Class"]
        
        subgraph "Setup Methods"
            setup_meters["_setup_meters()"]
            setup_progress["_setup_progress()"]
            setup_models["_setup_models()"]
            setup_dataloader["_setup_dataloader()"]
            setup_optimizer["_setup_optimizer()"]
        end
        
        subgraph "Training Methods"
            train["train()"]
            validate["validate()"]
            validate_and_save["validate_and_save()"]
        end
    end
    
    trainer --> setup_meters
    trainer --> setup_progress
    trainer --> setup_models
    trainer --> setup_dataloader
    trainer --> setup_optimizer
    trainer --> train
    train --> validate_and_save
    validate_and_save --> validate
```

Sources: [steps/trainer.py:21-468]()

### Trainer Class

The `Trainer` class handles the training and validation of VoiceCraft models.

```mermaid
classDiagram
    class Trainer {
        +__init__(args, world_size, rank)
        +train()
        +validate_and_save()
        +validate(valid_loader, hide_progress)
        -_setup_meters()
        -_setup_progress()
        -_save_progress()
        -_setup_dataloader()
        -_setup_models()
        -_setup_optimizer()
        -seed_everything(seed)
    }
```

Sources: [steps/trainer.py:21-33]()

#### Initialization

**Parameters:**
- `args`: Training arguments
- `world_size`: Number of GPUs for distributed training
- `rank`: GPU rank for distributed training

Sources: [steps/trainer.py:23-54]()

#### Key Methods

##### `train()`

The main training loop.

Sources: [steps/trainer.py:55-196]()

##### `validate_and_save()`

Validates the model and saves checkpoints.

Sources: [steps/trainer.py:198-242]()

##### `validate(valid_loader=None, hide_progress=True)`

Validates the model on a validation dataset.

**Parameters:**
- `valid_loader`: Validation data loader (default: None, uses self.valid_loader)
- `hide_progress`: Whether to hide the progress bar (default: True)

**Returns:**
- Validation loss

Sources: [steps/trainer.py:244-293]()

## Integration Examples

### Loading a VoiceCraft Model

```python
from models.voicecraft import VoiceCraft
import torch

# Load from checkpoint
def load_model(checkpoint_path, device="cuda"):
    checkpoint = torch.load(checkpoint_path, map_location="cpu")
    model_args = checkpoint["config"]
    model = VoiceCraft(args=model_args)
    model.load_state_dict(checkpoint["model"])
    model.to(device)
    model.eval()
    return model, model_args

# Load from Hugging Face Hub
def load_from_hub(model_id, device="cuda"):
    model = VoiceCraft.from_pretrained(model_id)
    model.to(device)
    model.eval()
    return model
```

Sources: [inference_tts_scale.py:107-125]()

### Text-to-Speech Generation

```python
import torch
from data.tokenizer import AudioTokenizer, TextTokenizer, tokenize_text, tokenize_audio

def generate_speech(model, phn2num, text, reference_audio_path, device="cuda"):
    # Setup tokenizers
    text_tokenizer = TextTokenizer(backend="espeak")
    audio_tokenizer = AudioTokenizer(signature=None)
    
    # Tokenize text
    text_tokens = [phn2num[phn] for phn in 
                   tokenize_text(text_tokenizer, text=text.strip()) 
                   if phn in phn2num]
    text_tokens = torch.LongTensor(text_tokens).unsqueeze(0).to(device)
    text_tokens_lens = torch.LongTensor([text_tokens.shape[-1]]).to(device)
    
    # Encode reference audio
    encoded_frames = tokenize_audio(audio_tokenizer, reference_audio_path)
    original_audio = encoded_frames[0][0].transpose(2,1)  # [1,T,K]
    
    # Generate speech
    _, gen_frames = model.inference_tts(
        text_tokens,
        text_tokens_lens,
        original_audio.to(device),
        top_k=40,
        top_p=1.0,
        temperature=1.0,
        stop_repetition=-1,
        kvcache=1,
        silence_tokens=[1388,1898,131]
    )
    
    # Decode generated audio
    gen_audio = audio_tokenizer.decode([(gen_frames, None)])
    
    return gen_audio[0]
```

Sources: [inference_tts_scale.py:42-105]()

### Performing Speech Editing

```python
import torch

def edit_speech(model, text, audio_path, mask_intervals, device="cuda"):
    """
    Edits speech by replacing masked regions with newly generated content.
    
    Args:
        model: VoiceCraft model
        text: Full text including edited parts
        audio_path: Path to the original audio
        mask_intervals: List of (start, end) tuples indicating regions to edit
        device: Device to run inference on
    
    Returns:
        Edited audio waveform
    """
    # Setup tokenizers
    # [Code for tokenizing text and audio similar to generate_speech]
    
    # Convert mask intervals to tensor format
    mask_tensor = torch.tensor([[[s, e] for s, e in mask_intervals]])
    
    # Run inference for speech editing
    edited_tokens = model.inference(
        text_tokens,
        text_tokens_lens,
        audio_tokens,
        mask_tensor,
        top_k=40,
        top_p=1.0,
        temperature=1.0,
        stop_repetition=3,
        kvcache=1
    )
    
    # Decode tokens to audio
    edited_audio = audio_tokenizer.decode([(edited_tokens, None)])
    
    return edited_audio[0]
```

Sources: [models/voicecraft.py:561-788]()

## Patterns and Codebooks API

```mermaid
graph TD
    subgraph "Pattern & Codebook Handling"
        pattern_provider["DelayedPatternProvider"]
        get_pattern["get_pattern()"]
        build_pattern["build_pattern_sequence()"]
        revert_pattern["revert_pattern_logits()"]
    end
    
    subgraph "Mask Handling"
        prep_mask["prepare_mask_intervals()"]
        insert_mask["insert_mask()"]
        remove_mask["remove_mask()"]
    end
    
    pattern_provider --> get_pattern
    get_pattern --> build_pattern
    build_pattern --> revert_pattern
    
    prep_mask --> insert_mask
    insert_mask --> remove_mask
```

Sources: [models/voicecraft.py:198-237](), [models/voicecraft.py:264-288](), [models/voicecraft.py:376-385]()

### Pattern Handling

VoiceCraft uses patterns for handling the autoregressive generation of audio tokens across multiple codebooks. The key methods include:

#### `prepare_mask_intervals(y_lens)`

Prepares mask intervals for training or inference.

**Parameters:**
- `y_lens`: List of audio sequence lengths

**Returns:**
- `mask_intervals`: List of intervals to mask
- `non_mask_intervals`: List of intervals not to mask

Sources: [models/voicecraft.py:198-237]()

#### `shift(rearranged_y)`

Applies pattern shifting to sequence for autoregressive generation.

**Parameters:**
- `rearranged_y`: Rearranged audio sequences

**Returns:**
- `shifted_y`: Shifted sequences
- `patterns`: Pattern objects

Sources: [models/voicecraft.py:254-262]()

#### `revert_pattern(patterns, logits_use)`

Reverts pattern shifting when processing logits.

**Parameters:**
- `patterns`: Pattern objects from shift()
- `logits_use`: Logits to revert

**Returns:**
- `logits_final`: Reverted logits
- `logit_masks`: Masks for logits

Sources: [models/voicecraft.py:387-404]()

### Mask Handling

VoiceCraft uses masks to control which parts of an audio sequence to edit or generate:

#### `insert_mask(shifted_y)`

Inserts mask tokens into shifted sequences.

**Parameters:**
- `shifted_y`: Shifted audio sequences

**Returns:**
- `inserted_y`: Sequences with masks inserted
- `mask_position`: Positions of masks
- `mask_value`: Values for masks

Sources: [models/voicecraft.py:264-288]()

#### `remove_mask(logits, mask_position, new_y_lens)`

Removes mask tokens from logits.

**Parameters:**
- `logits`: Logits tensor
- `mask_position`: Positions of masks
- `new_y_lens`: New sequence lengths

**Returns:**
- `logits_use`: Logits with masks removed

Sources: [models/voicecraft.py:376-385]()

## Gradio App API

The Gradio web interface for VoiceCraft is implemented in `gradio_app.py`. For detailed information on using the Gradio interface, see [Gradio Web Interface](#3.1).

Key components include:
- Text-to-speech generation interface
- Speech editing interface
- Audio processing functions

For more details on the Gradio application components and functions, see [Gradio App API](#7.3).

Sources: [inference_tts_scale.py:42-105]()

---

# Page: VoiceCraft Model API

# VoiceCraft Model API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)

</details>



## Purpose and Scope

This documentation covers the VoiceCraft Model API, which provides programmatic access to the core neural codec language model that powers VoiceCraft's zero-shot speech editing and text-to-speech capabilities. It details the model architecture, initialization parameters, inference methods, and internal processing techniques that enable voice cloning and speech manipulation.

For information about using the inference functions that wrap this model API, see [Inference Functions](#7.2). For details on using the Gradio application that interacts with this model, see [Gradio App API](#7.3).

Sources: [models/voicecraft.py:90-95]()

## Model Architecture Overview

The VoiceCraft model is a transformer-based architecture designed to generate audio tokens conditioned on text and/or audio inputs. It serves as the core component that enables both zero-shot text-to-speech synthesis and speech editing capabilities.

```mermaid
graph TD
    subgraph "VoiceCraft Model Architecture"
        Input["Input Layer"] --> TextEmb["Text Embedding"]
        Input --> AudioEmb["Audio Embedding"]
        
        TextEmb --> PosEmb1["Text Positional Embedding"]
        AudioEmb --> PosEmb2["Audio Positional Embedding"]
        
        PosEmb1 --> TrfDec["Transformer Decoder"]
        PosEmb2 --> TrfDec
        MaskEmb["Mask Embedding"] --> TrfDec
        
        TrfDec --> PredLayers["Prediction Layers"]
        PredLayers --> Output["Output Layer"]
    end
```

### Key Components:

- **Embeddings**: Separate embeddings for text tokens, audio tokens, and mask tokens
- **Positional Encodings**: Sine-based positional embeddings for text and audio
- **Transformer Decoder**: Multi-layer transformer with self-attention
- **Prediction Layers**: Multiple output heads for predicting tokens across codebooks

Sources: [models/voicecraft.py:137-195]()

## Model Initialization

The VoiceCraft class inherits from both `nn.Module` and `PyTorchModelHubMixin`, allowing it to be used as a standard PyTorch model and also to be easily shared via Hugging Face.

```mermaid
classDiagram
    class VoiceCraft {
        +__init__(args, config)
        +forward(batch)
        +inference(x, x_lens, y, mask_interval, ...)
        +inference_tts(x, x_lens, y, ...)
        +inference_tts_batch(...)
    }
    
    nn.Module <|-- VoiceCraft
    PyTorchModelHubMixin <|-- VoiceCraft
```

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `args` | `Namespace` | Namespace containing all model parameters |
| `config` | `Dict` | Dictionary of configuration parameters (alternative to `args`) |

Important configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `d_model` | Model dimension for embeddings and transformer layers |
| `n_codebooks` | Number of audio codebooks for hierarchical token generation |
| `nhead` | Number of attention heads in transformer layers |
| `num_decoder_layers` | Number of transformer decoder layers |
| `text_vocab_size` | Size of the text vocabulary |
| `audio_vocab_size` | Size of the audio vocabulary |
| `text_embedding_dropout` | Dropout rate for text embedding |
| `audio_embedding_dropout` | Dropout rate for audio embedding |

Sources: [models/voicecraft.py:96-136]()

## Core API Methods

### Forward Method

The `forward` method is used during training to process inputs and calculate losses.

```python
def forward(self, batch):
    """
    Args:
      batch: A dictionary containing:
        x: A 2-D tensor of shape (N, S) with text tokens
        x_lens: A 1-D tensor of shape (N,) with text lengths
        y: A 3-D tensor of shape (N, K, T) with audio tokens
        y_lens: A 1-D tensor of shape (N,) with audio lengths
    Returns:
      Dictionary with loss, accuracy, and token count information
    """
```

This method:
1. Processes text and audio inputs
2. Prepares targets with masking
3. Performs forward pass through the transformer decoder
4. Calculates losses and metrics
5. Returns a dictionary with training statistics

Sources: [models/voicecraft.py:472-559]()

### Inference Methods

The VoiceCraft model provides specialized inference methods for different use cases:

#### Speech Editing with `inference`

```python
def inference(self, x, x_lens, y, mask_interval, top_k=-100, top_p=1.0, 
              temperature=1.0, stop_repetition=-1, kvcache=1, 
              silence_tokens=[1388,1898,131]):
    """
    Performs speech editing by regenerating specified masked intervals.
    
    Args:
      x: Text tokens (1, L)
      x_lens: Text lengths (1,)
      y: Audio tokens (1, T, K)
      mask_interval: Regions to edit (1, M, 2)
      top_k, top_p, temperature: Sampling parameters
      stop_repetition: Controls repetition prevention
      kvcache: Whether to use KV caching
      silence_tokens: Tokens to monitor for repetition
      
    Returns:
      Modified audio tokens
    """
```

This method generates new audio content for specified masked regions while preserving the rest of the audio.

Sources: [models/voicecraft.py:561-906]()

#### Text-to-Speech with `inference_tts`

```python
def inference_tts(self, x, x_lens, y, top_k=-100, top_p=1.0, 
                  temperature=1.0, stop_repetition=3, kvcache=1, 
                  silence_tokens=[1388,1898,131]):
    """
    Performs text-to-speech generation using a voice prompt.
    
    Args:
      x: Text tokens (1, L)
      x_lens: Text lengths (1,)
      y: Voice prompt tokens (1, T, K)
      top_k, top_p, temperature: Sampling parameters
      stop_repetition: Controls repetition prevention
      kvcache: Whether to use KV caching
      silence_tokens: Tokens to monitor for repetition
      
    Returns:
      Generated audio tokens and the separated generated part
    """
```

This method uses a voice prompt (`y`) to generate speech for the provided text (`x`), implementing zero-shot voice cloning.

Sources: [models/voicecraft.py:908-1153]()

#### Batch TTS with `inference_tts_batch`

A specialized version of the TTS inference that handles batch processing, which is useful for generating longer speech outputs by splitting them into manageable chunks.

Sources: [models/voicecraft.py:1155-end]()

## Internal Processing Pipeline

The model implements several internal methods to handle the preprocessing of inputs and postprocessing of outputs:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Raw Inputs"] --> B["prepare_input_target"]
        B --> C["prepare_mask_intervals"]
        B --> D["rearrange"]
        B --> E["shift"]
        B --> F["insert_mask"]
        B --> G["cat_y"]
        B --> H["embed_y"]
    end
    
    subgraph "Forward Pass"
        H --> I["dec_forward"]
        I --> J["Transformer Processing"]
    end
    
    subgraph "Output Processing"
        J --> K["remove_mask"]
        K --> L["revert_pattern"]
        L --> M["final output"]
    end
```

### Key Internal Methods:

| Method | Purpose |
|--------|---------|
| `prepare_mask_intervals` | Generates mask intervals for training or inference |
| `rearrange` | Reorganizes input sequences based on mask intervals |
| `shift` | Applies delayed pattern shifting to create autoregressive structure |
| `insert_mask` | Inserts mask tokens at specified positions |
| `cat_y` | Concatenates processed tensor segments |
| `embed_y` | Converts token indices to embeddings |
| `dec_forward` | Handles the forward pass through the transformer decoder |
| `remove_mask` | Removes mask tokens from output logits |
| `revert_pattern` | Reverses the pattern shifting applied earlier |

Sources: [models/voicecraft.py:198-405]()

## Token Sampling and Generation

During inference, VoiceCraft uses several techniques to control the quality and characteristics of generated tokens:

```mermaid
graph LR
    subgraph "Token Sampling Process"
        Logits["Model Logits"] --> TempScaling["Temperature Scaling"]
        TempScaling --> TopKFilter["Top-K Filtering"]
        TopKFilter --> TopPFilter["Top-P (Nucleus) Filtering"]
        TopPFilter --> Sampling["Multinomial Sampling"]
        Sampling --> NextToken["Next Token"]
    end
```

### Key Sampling Functions:

- **`top_k_top_p_filtering`**: Implements both top-k and nucleus (top-p) filtering on logits
- **`topk_sampling`**: Applies temperature scaling and filtering before sampling the next token

These methods help balance diversity and quality in the generated speech.

Sources: [models/voicecraft.py:26-86]()

## Usage in Training Loop

The model integrates with the training pipeline as follows:

```mermaid
sequenceDiagram
    participant Trainer
    participant DataLoader
    participant VoiceCraft
    participant Optimizer
    
    Trainer->>DataLoader: Get batch
    DataLoader->>Trainer: Batch data
    Trainer->>VoiceCraft: forward(batch)
    VoiceCraft->>VoiceCraft: Process inputs
    VoiceCraft->>VoiceCraft: Transformer forward
    VoiceCraft->>VoiceCraft: Calculate loss
    VoiceCraft->>Trainer: Return loss dict
    Trainer->>Optimizer: backward() and step()
```

The training loop:
1. Initializes the model and loads training data
2. For each batch, passes data to the model's forward method
3. Calculates loss and accuracies
4. Updates model parameters
5. Periodically validates and saves checkpoints

Sources: [steps/trainer.py:55-196](), [steps/trainer.py:371-416]()

## Model State Management

The model supports loading and saving its state through the PyTorch framework and Hugging Face integration:

```mermaid
graph TD
    subgraph "Model State Management"
        Init["Model Initialization"] --> LoadState["Load State Dict"]
        Init --> SaveState["Save State Dict"]
        LoadState --> Inference["Inference"]
        SaveState --> HF["HuggingFace Hub"]
    end
```

During training, model states are saved in checkpoints that include:
- Model weights
- Optimizer state
- Scheduler state
- Configuration parameters
- Tokenizer information

These checkpoints enable resuming training and deploying the model for inference.

Sources: [models/voicecraft.py:23-24](), [steps/trainer.py:218-240]()

## Integration Example

Here's how to use the VoiceCraft model for text-to-speech generation:

```python
# Load model
args = load_config("config.json")
model = VoiceCraft(args)
model.load_state_dict(torch.load("model_checkpoint.pth"))
model.eval()

# Prepare inputs
text_tokens = tokenize_text(text)  # Shape: [1, S]
prompt_tokens = extract_voice_prompt(audio)  # Shape: [1, T, K]

# Run inference
output_tokens, gen_part = model.inference_tts(
    x=text_tokens,
    x_lens=torch.tensor([text_tokens.shape[1]]),
    y=prompt_tokens,
    top_k=50,
    top_p=0.95,
    temperature=0.7
)

# Decode output
audio_output = decode_audio_tokens(output_tokens)
```

This example shows how to generate speech in the voice of a provided prompt, for the specified text input.

Sources: [models/voicecraft.py:908-953]()

## Error Handling and Debugging

The VoiceCraft model implements various validation checks throughout its processing pipeline:

- Shape assertions to ensure tensor dimensions match expectations
- Logical checks for processing steps
- Parameter validation

During inference, the model handles edge cases such as:
- Early stopping for repetitive generations
- Special token handling
- Length constraints for generation

These features help ensure robust operation and simplify debugging when integrating with other system components.

Sources: [models/voicecraft.py:306-362](), [models/voicecraft.py:717-787]()

---

# Page: Inference Functions

# Inference Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RealEdit.txt](RealEdit.txt)
- [inference_tts_scale.py](inference_tts_scale.py)
- [models/voicecraft.py](models/voicecraft.py)
- [steps/trainer.py](steps/trainer.py)

</details>



This page documents the key functions used for inference in VoiceCraft, a neural codec language model designed for zero-shot speech editing and text-to-speech synthesis. These functions handle the process of generating audio tokens from text input and/or audio prompts. For information about the overall VoiceCraft model architecture, see [VoiceCraft Model Architecture](#4.1), and for hands-on usage scenarios, refer to [Zero-Shot Text-to-Speech](#5.1) and [Speech Editing](#5.2).

## Overview of Inference Functions

VoiceCraft provides several specialized inference functions that enable different audio generation tasks:

- **Speech Editing**: Modifying specific parts of existing speech while preserving the speaker's voice
- **Text-to-Speech**: Generating speech in a voice learned from a short prompt
- **Batch Processing**: Generating multiple outputs for the same input to select the best result

These capabilities are implemented through a set of core inference methods and their supporting helper functions.

```mermaid
flowchart TD
    subgraph "Core Inference Functions"
        inference["inference()"] 
        inference_tts["inference_tts()"]
        inference_tts_batch["inference_tts_batch()"]
    end
    
    subgraph "Sampling Functions"
        topk_sampling["topk_sampling()"]
        top_k_top_p["top_k_top_p_filtering()"]
        sample_helper["sample_helper()"]
    end
    
    subgraph "Input Processing"
        prepare_mask_intervals["prepare_mask_intervals()"]
        rearrange["rearrange()"]
        shift["shift()"]
        insert_mask["insert_mask()"]
    end
    
    subgraph "Output Processing"
        cat_y["cat_y()"]
        embed_y["embed_y()"]
        remove_mask["remove_mask()"]
        revert_pattern["revert_pattern()"]
    end
    
    inference --> sample_helper
    inference_tts --> inference
    inference_tts_batch --> inference_tts
    
    sample_helper --> topk_sampling
    topk_sampling --> top_k_top_p
    
    inference --> prepare_mask_intervals
    inference --> rearrange
    inference --> shift
    inference --> insert_mask
    
    inference --> cat_y
    inference --> embed_y
    inference --> remove_mask
    inference --> revert_pattern
```

Sources: [models/voicecraft.py:561-792](), [inference_tts_scale.py:43-105]()

## Core Inference Methods

### The `inference` Method

The main inference method in VoiceCraft is the `inference` function, which handles token-by-token autoregressive generation for speech editing tasks.

```mermaid
sequenceDiagram
    participant User as "Application"
    participant Inference as "inference()"
    participant Sampling as "sample_helper()"
    participant Decoder as "Audio Tokenizer"
    
    User->>Inference: "x (text tokens), y (audio tokens), mask_interval"
    Inference->>Inference: "Process inputs (rearrange, shift, insert_mask)"
    
    loop Until all codebooks complete
        Inference->>Sampling: "Generate next token(s)"
        Sampling->>Sampling: "Apply top-k/top-p sampling"
        Sampling-->>Inference: "Return sampled token(s)"
        Inference->>Inference: "Update generated sequence"
    end
    
    Inference-->>User: "Return generated audio tokens"
    User->>Decoder: "Convert tokens to audio"
    Decoder-->>User: "Return generated audio"
```

The `inference` method takes the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | torch.Tensor | Input text tokens of shape `[1, L]` |
| `x_lens` | torch.Tensor | Lengths of text sequences |
| `y` | torch.Tensor | Input audio tokens of shape `[1, T, K]` |
| `mask_interval` | list[torch.Tensor] | Regions to edit/generate, shape `[1, M, 2]` |
| `top_k` | int | Number of highest probability tokens to keep for sampling |
| `top_p` | float | Cumulative probability threshold for nucleus sampling |
| `temperature` | float | Controls randomness in generation (higher = more random) |
| `stop_repetition` | int | Prevents repetition of the same token beyond this count |
| `kvcache` | int | Whether to use KV-caching for faster inference |
| `silence_tokens` | list[int] | Tokens representing silence, used for repetition handling |

Sources: [models/voicecraft.py:561-792]()

### Text-to-Speech Inference Functions

The VoiceCraft model provides specialized functions for text-to-speech generation:

#### `inference_tts` Function

This function generates speech from text using a voice prompt. It's a wrapper around the base `inference` method that handles the specific requirements of the TTS task.

#### `inference_tts_batch` Function

This function performs multiple generations for the same input and returns the best output. This is useful for improving generation quality by trying multiple sampling runs and picking the most coherent result.

The interface to these functions is demonstrated in the `inference_one_sample` function:

```mermaid
flowchart LR
    subgraph "inference_one_sample Function"
        direction LR
        Start["Load inputs"] --> Tokenize["Tokenize text & audio"]
        Tokenize --> Inference["Run model.inference_tts()"]
        Inference --> Decode["Decode audio tokens"]
        Decode --> Return["Return generated audio"]
    end
    
    subgraph "Model Methods"
        inference_tts["inference_tts()"]
        inference_tts_batch["inference_tts_batch()"]
    end
    
    Inference --> inference_tts
    Inference --> inference_tts_batch
```

Sources: [inference_tts_scale.py:43-105]()

## Generation Sampling Techniques

VoiceCraft uses sophisticated sampling techniques during generation to balance quality and diversity:

### Top-K and Top-P Sampling

Two key sampling functions control token generation:

1. **`top_k_top_p_filtering`**: Filters a distribution of logits by keeping only the top-k tokens with highest probability (top-k) and/or tokens with cumulative probability >= top_p (nucleus sampling).

2. **`topk_sampling`**: Applies temperature to logits and then calls top_k_top_p_filtering before sampling from the filtered distribution.

```mermaid
flowchart TD
    subgraph "Sampling Process"
        direction TB
        Logits["Model logits output"] --> Temperature["Apply temperature scaling"]
        Temperature --> Filter["Apply top_k_top_p_filtering()"]
        Filter --> Sample["Sample from filtered distribution"]
        Sample --> Token["Return next token"]
    end
```

The sampling parameters allow control over generation characteristics:

| Parameter | Effect when increased | Effect when decreased |
|-----------|----------------------|----------------------|
| `top_k` | More diverse but potentially less coherent | More focused but potentially repetitive |
| `top_p` | Wider sampling distribution | More concentrated sampling |
| `temperature` | More random, creative outputs | More deterministic, predictable outputs |

Sources: [models/voicecraft.py:26-86]()

### The `sample_helper` Function

The `sample_helper` function is a critical component that manages:

1. Token selection across multiple codebooks
2. End-of-generation (EOG) token handling
3. Token repetition prevention
4. Proper sequencing of codebook token generation

It ensures the generated tokens follow the expected patterns for the neural codec model.

Sources: [models/voicecraft.py:718-787]()

## Input Processing for Inference

Before the actual token generation, VoiceCraft performs several preprocessing steps to prepare the inputs:

### Mask Interval Handling

The `prepare_mask_intervals` function creates intervals for masked regions (parts to be generated) and non-masked regions (parts to be preserved). This is crucial for speech editing tasks where only specific segments need modification.

### Sequence Restructuring

A series of functions transform the input sequences for generation:

1. **`rearrange`**: Reorganizes the input sequences based on mask intervals
2. **`shift`**: Applies pattern shifting to each tensor segment
3. **`insert_mask`**: Inserts mask tokens at segment boundaries
4. **`cat_y`**: Concatenates processed segments into a unified tensor

These functions ensure that the model properly understands which parts of the audio should be preserved and which should be generated.

Sources: [models/voicecraft.py:198-373]()

## Inference Optimizations

### KV-Caching

VoiceCraft implements key-value caching to significantly speed up inference:

```mermaid
flowchart LR
    subgraph "Without KV-Caching"
        direction LR
        Input1["Full input sequence"] --> Compute1["Compute all attention layers"]
        Compute1 --> Output1["Generate next token"]
    end
    
    subgraph "With KV-Caching"
        direction LR
        Input2["Just new token"] --> Cache["Use cached previous computations"]
        Cache --> Compute2["Compute only for new token"]
        Compute2 --> Output2["Generate next token"]
        Compute2 --> UpdateCache["Update cache"]
        UpdateCache --> Cache
    end
```

When the `kvcache` parameter is set to 1, the model stores previous key-value computations from the transformer, resulting in 4-8x faster inference by avoiding redundant calculations.

Sources: [models/voicecraft.py:714-715](), [models/voicecraft.py:790-806]()

### Repetition Control

The `stop_repetition` parameter prevents the model from getting stuck in repetition loops, which is particularly important for silence tokens. When a token has been repeated more than the specified number of times, its probability is reduced to discourage further repetition.

Sources: [models/voicecraft.py:724-730]()

## Using Inference Functions

The main entry point for inference in typical applications is through `inference_one_sample`, which encapsulates the entire process:

```mermaid
flowchart TB
    subgraph "Inference Workflow"
        direction TB
        Input["Audio prompt & target text"] --> TextTokenize["Tokenize text"]
        Input --> AudioTokenize["Tokenize audio"]
        
        TextTokenize --> Model["VoiceCraft model"]
        AudioTokenize --> Model
        
        Model --> inference["inference()/inference_tts()"]
        inference --> Frames["Generated encoded frames"]
        Frames --> Decode["Audio tokenizer decode"]
        Decode --> Output["Generated audio"]
    end
```

A typical workflow involves:

1. Loading the model with `get_model`
2. Setting up text and audio tokenizers
3. Preparing input text and reference audio
4. Calling `inference_one_sample` with appropriate parameters
5. Processing and saving the generated audio

Sources: [inference_tts_scale.py:43-105](), [inference_tts_scale.py:127-192]()

## Advanced Usage Patterns

### Batch Sampling for Quality Improvement

The batch sampling technique runs multiple inference passes with the same inputs but different random seeds, then selects the best result:

```mermaid
flowchart LR
    subgraph "Batch Sampling Process"
        direction LR
        Input["Single input"] --> Run1["Generate sample 1"]
        Input --> Run2["Generate sample 2"]
        Input --> RunN["Generate sample N"]
        
        Run1 --> Compare["Compare outputs"]
        Run2 --> Compare
        RunN --> Compare
        
        Compare --> Best["Select best output"]
    end
```

This is implemented through the `inference_tts_batch` function and can be activated by setting `sample_batch_size` greater than 1.

Sources: [inference_tts_scale.py:74-87]()

### API Integration

For integration with other systems, the inference functions can be wrapped in service APIs like the Cog predictor mentioned in the system architecture. These wrappers typically:

1. Handle input validation and preprocessing
2. Call the appropriate inference functions
3. Post-process outputs for the required format
4. Manage resources and batch processing

For detailed implementation of these service wrappers, see [Cog Deployment](#3.4).

## Common Parameters Reference

Below is a comprehensive reference of parameters used across the inference functions:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `top_k` | int | 40 | Number of highest probability tokens to keep |
| `top_p` | float | 1.0 | Cumulative probability threshold for sampling |
| `temperature` | float | 1.0 | Controls randomness (higher = more random) |
| `stop_repetition` | int | -1 | Prevents excessive token repetition (-1 to disable) |
| `kvcache` | int | 1 | Whether to use KV-caching for faster inference |
| `silence_tokens` | list[int] | [1388,1898,131] | Tokens that represent silence |
| `sample_batch_size` | int | 1 | Number of samples to generate for comparison |

Sources: [inference_tts_scale.py:17-40](), [models/voicecraft.py:561-572]()

## Relationship with Model Training

The inference functions use the same underlying model as training but operate in evaluation mode with different execution paths. While training uses teacher forcing with predefined targets, inference performs autoregressive generation where each output becomes input for the next step.

For information about model training, see [Training and Fine-tuning](#6.1).

Sources: [steps/trainer.py:244-293]()

---

# Page: Gradio App API

# Gradio App API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_app.ipynb](gradio_app.ipynb)
- [gradio_app.py](gradio_app.py)
- [gradio_requirements.txt](gradio_requirements.txt)

</details>



## Purpose and Scope

This document provides a technical reference for VoiceCraft's Gradio web interface API. The Gradio app serves as the primary visual interface for interacting with VoiceCraft, allowing users to perform zero-shot text-to-speech synthesis and speech editing without writing code. This page covers the API components, architecture, and key functions that power the web interface implementation.

For information about the core VoiceCraft model architecture, see [VoiceCraft Model Architecture](#4.1). For details on using the Gradio interface as an end user, see [Gradio Web Interface](#3.1).

## Overview

The VoiceCraft Gradio app is a web-based interface that enables interaction with the VoiceCraft model through three main operational modes:

1. **TTS (Text-to-Speech)** - Generate speech in the voice of a reference audio
2. **Edit** - Modify specific segments of existing speech while preserving voice characteristics
3. **Long TTS** - Generate longer audio content by splitting text into manageable chunks

```mermaid
graph TD
    subgraph "Gradio UI Components"
        UI["GradioApp Interface"]
        ModelSelector["Model Selector"]
        AudioInput["Audio Input"]
        TranscriptUI["Transcript Editor"]
        ModeSelector["Mode Selector"]
        ParamSettings["Generation Parameters"]
        AudioOutput["Audio Output"]
    end

    subgraph "Processing Pipeline"
        Transcribe["transcribe()"]
        Align["align()"]
        Run["run()"]
    end

    subgraph "Models"
        WhisperModel["WhisperModel/WhisperxModel"]
        AlignModel["WhisperxAlignModel"]
        VoiceCraftModel["voicecraft.VoiceCraft"]
        TokenizerAudio["AudioTokenizer"]
        TokenizerText["TextTokenizer"]
    end

    UI --> ModelSelector
    UI --> AudioInput
    UI --> TranscriptUI
    UI --> ModeSelector
    UI --> ParamSettings
    UI --> AudioOutput

    AudioInput --> Transcribe
    TranscriptUI --> Align
    ModeSelector --> Run
    
    Transcribe --> WhisperModel
    Align --> AlignModel
    Run --> VoiceCraftModel
    Run --> TokenizerAudio
    Run --> TokenizerText
    
    WhisperModel --> TranscriptUI
    AlignModel --> TranscriptUI
    VoiceCraftModel --> AudioOutput
```

Sources: [gradio_app.py:432-598]()

## Component Architecture

The Gradio app consists of the following key components:

```mermaid
flowchart LR
    subgraph "User Interface"
        GradioApp["get_app()"]
        Audio["Audio Components"]
        Text["Text Components"]
        Controls["Control Components"]
    end

    subgraph "Transcription & Alignment"
        Whisper["WhisperModel"]
        WhisperX["WhisperxModel"]
        Aligner["WhisperxAlignModel"]
    end

    subgraph "VoiceCraft Model"
        VC["voicecraft.VoiceCraft"]
        TextTok["TextTokenizer"]
        AudioTok["AudioTokenizer"]
    end

    subgraph "Processing Functions"
        LoadModels["load_models()"]
        Transcribe["transcribe()"]
        Align["align()"]
        Run["run()"]
        UpdateBounds["update_bound_word()"]
    end

    GradioApp --> Audio
    GradioApp --> Text
    GradioApp --> Controls
    
    Audio --> Transcribe
    Text --> Align
    Controls --> Run
    
    Transcribe --> Whisper
    Transcribe --> WhisperX
    Align --> Aligner
    
    Run --> VC
    VC --> TextTok
    VC --> AudioTok
    
    LoadModels --> Whisper
    LoadModels --> WhisperX
    LoadModels --> Aligner
    LoadModels --> VC
```

Sources: [gradio_app.py:41-121](), [gradio_app.py:434-598]()

## Model Loading and Initialization

The `load_models()` function handles loading and initializing the different models required by the application.

### Model Types

| Model Type | Variants | Purpose |
|------------|----------|---------|
| VoiceCraft | 330M, 830M, 330M_TTSEnhanced, 830M_TTSEnhanced | Core neural codec language model |
| Whisper | base.en, small.en, medium.en, large | Audio transcription |
| WhisperX | base.en, small.en, medium.en, large | Enhanced transcription with better alignment |
| Alignment | WhisperX | Word-level audio-text alignment |

### Loading Process

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant LM as "load_models()"
    participant WH as "Whisper/WhisperX"
    participant AM as "Alignment Model"
    participant VC as "VoiceCraft Model"
    participant HF as "HuggingFace Hub"
    
    UI->>LM: Click "Load models" button
    LM->>AM: Initialize WhisperxAlignModel if selected
    AM-->>LM: Alignment model ready
    LM->>WH: Initialize selected transcription model
    WH-->>LM: Transcription model ready
    LM->>HF: Download VoiceCraft model
    HF-->>LM: Model weights
    LM->>VC: Initialize VoiceCraft
    LM->>HF: Download encodec model if needed
    HF-->>LM: Encodec weights
    LM->>UI: Return updated UI components
```

Sources: [gradio_app.py:82-122]()

## Transcription and Alignment

The app provides two main functions for processing input audio:

1. `transcribe()` - Converts audio to text using Whisper or WhisperX
2. `align()` - Aligns transcript text with audio timestamps

### Transcription Process

The transcription process utilizes either standard Whisper or WhisperX models:

```python
# WhisperModel for basic transcription
transcribe_model = WhisperModel(whisper_model_name)

# WhisperxModel for enhanced transcription with better alignment
transcribe_model = WhisperxModel(whisper_model_name, align_model)

# Usage
segments = transcribe_model.transcribe(audio_path)
```

The transcription result includes:
- Full transcript text
- Word-level timestamps (start/end times)
- Word-level confidence scores

Sources: [gradio_app.py:52-79](), [gradio_app.py:139-153]()

### Alignment Process

For cases where a transcript is provided but needs alignment with audio:

```python
# Using WhisperxAlignModel
align_model = WhisperxAlignModel()
segments = align_model.align(segments, audio_path)

# Alternative alignment using aeneas
fragments = align_segments(transcript, audio_path)
```

Sources: [gradio_app.py:41-49](), [gradio_app.py:156-198]()

## Inference Modes

The app supports three operational modes, each with specific workflows and parameters.

### TTS Mode

Text-to-Speech mode takes reference audio to extract a voice prompt, then generates new speech in that voice.

```mermaid
flowchart LR
    RefAudio["Reference Audio"] --> |"Transcribe"| Transcript
    Transcript --> |"Extract prompt"| PromptSegment["Prompt (voice identity)"]
    TargetText["Target Text"] --> |"Phonemize"| Phonemes
    PromptSegment --> |"prompt_to_word/prompt_end_time"| Inference["inference_one_sample()"]
    Phonemes --> Inference
    Inference --> |"Decode"| OutputAudio["Generated Audio"]
```

Sources: [gradio_app.py:222-269]()

### Edit Mode

Edit mode replaces a specific segment of audio while preserving voice identity and surrounding context.

```mermaid
flowchart LR
    RefAudio["Reference Audio"] --> |"Transcribe"| Transcript
    Transcript --> |"Select edit region"| EditSegment["Edit Region"]
    EditSegment --> |"edit_from_word/edit_to_word"| EditBounds["edit_start_time/edit_end_time"]
    ReplaceText["Replacement Text"] --> |"Phonemize"| Phonemes
    EditBounds --> |"Create mask_interval"| Inference["inference_one_sample()"]
    Phonemes --> Inference
    RefAudio --> Inference
    Inference --> |"Decode"| OutputAudio["Edited Audio"]
```

Sources: [gradio_app.py:282-308]()

### Long TTS Mode

Long TTS mode splits text into sentences or paragraphs for processing longer content.

```mermaid
flowchart LR
    RefAudio["Reference Audio"] --> |"Extract prompt"| PromptSegment
    TargetText["Long Target Text"] --> |"Split text"| TextSegments["Text Segments"]
    TextSegments --> |"Process each segment"| SegmentLoop["For each segment"]
    PromptSegment --> SegmentLoop
    SegmentLoop --> |"Inference"| AudioSegments["Audio Segments"]
    AudioSegments --> |"Concatenate"| OutputAudio["Complete Audio"]
    AudioSegments --> |"Individual selection"| SentenceSelector["Sentence Selector"]
    SentenceSelector --> |"Rerun specific segment"| SegmentLoop
```

Sources: [gradio_app.py:230-236](), [gradio_app.py:312-321]()

## API Function Reference

### Core Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `get_app()` | Creates and configures the Gradio interface | None |
| `load_models()` | Initializes models based on user selection | `whisper_backend_name`, `whisper_model_name`, `alignment_model_name`, `voicecraft_model_name` |
| `transcribe()` | Transcribes audio using the selected model | `seed`, `audio_path` |
| `align()` | Aligns text with audio | `seed`, `transcript`, `audio_path` |
| `run()` | Main inference function for all modes | `mode`, `audio_path`, `transcript`, various generation parameters |

Sources: [gradio_app.py:82-122](), [gradio_app.py:139-153](), [gradio_app.py:156-198](), [gradio_app.py:218-321](), [gradio_app.py:433-598]()

### Helper Functions

| Function | Purpose |
|----------|---------|
| `get_random_string()` | Generates random IDs for temporary files |
| `seed_everything()` | Sets random seeds for reproducibility |
| `get_transcribe_state()` | Processes transcription results into UI format |
| `align_segments()` | Uses aeneas for text-audio alignment |
| `get_output_audio()` | Formats audio tensors for playback |
| `update_bound_word()` | Updates word boundary times for editing |
| `replace_numbers_with_words()` | Converts numeric text to word form |

Sources: [gradio_app.py:26-38](), [gradio_app.py:125-136](), [gradio_app.py:156-175](), [gradio_app.py:201-216](), [gradio_app.py:356-376]()

## Gradio UI Components Structure

The Gradio interface is organized into several sections that correspond to different stages of the workflow:

```mermaid
graph TD
    subgraph "Models Section"
        ModelLoad["Load models button"]
        ModelSelect["Model selection accordion"]
    end
    
    subgraph "Input Section"
        AudioInput["Audio input"]
        TranscriptBox["Original transcript"]
        TranscribeBtn["Transcribe button"]
        AlignBtn["Align button"]
        TimestampView["Word timestamps"]
    end
    
    subgraph "Text and Mode Section"
        TextInput["Text input box"]
        SmartTranscript["Smart transcript toggle"]
        ModeSelect["Mode selection"]
        SplitTextOpt["Text splitting options"]
        EditWordOpt["Edit word mode options"]
    end
    
    subgraph "Mode-Specific Controls"
        TTSControls["TTS mode controls"]
        EditControls["Edit mode controls"]
        LongTTSControls["Long TTS controls"]
    end
    
    subgraph "Output Section"
        OutputAudio["Output audio player"]
        InferenceText["Inference transcript"]
        SentenceSelector["Sentence selector"]
        RerunBtn["Rerun button"]
    end
    
    subgraph "Parameters Section"
        GenParams["Generation parameters"]
    end
    
    ModelLoad --> ModelSelect
    AudioInput --> TranscribeBtn
    TranscriptBox --> AlignBtn
    TranscribeBtn --> TranscriptBox --> TimestampView
    AlignBtn --> TimestampView
    
    ModeSelect --> TTSControls
    ModeSelect --> EditControls
    ModeSelect --> LongTTSControls
    
    TTSControls --> RunBtn
    EditControls --> RunBtn
    LongTTSControls --> RunBtn
    
    RunBtn["Run button"] --> OutputAudio
    RunBtn --> InferenceText
    RunBtn --> SentenceSelector
    
    SentenceSelector --> RerunBtn
    RerunBtn --> OutputAudio
```

Sources: [gradio_app.py:434-501]()

## Event Handlers

The Gradio app uses event handlers to connect UI components with backend functions:

| UI Element | Event | Handler Function | Purpose |
|------------|-------|------------------|---------|
| `load_models_btn` | click | `load_models()` | Initialize models |
| `input_audio` | upload | `update_input_audio()` | Update time sliders based on audio length |
| `transcribe_btn` | click | `transcribe()` | Transcribe audio |
| `align_btn` | click | `align()` | Align transcript with audio |
| `mode` | change | `change_mode()` | Update UI for selected mode |
| `run_btn` | click | `run()` | Run inference based on current settings |
| `sentence_selector` | change | `load_sentence()` | Load selected sentence audio |
| `rerun_btn` | click | `run()` | Regenerate specific sentence |
| Word selection dropdowns | change | `update_bound_word()` | Update segment boundaries |

Sources: [gradio_app.py:526-597]()

## Generation Parameters

The app exposes several parameters for controlling the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `stop_repetition` | Controls repetition prevention | 3 |
| `sample_batch_size` | Controls speech rate and sampling | 3 |
| `seed` | Random seed for reproducibility | -1 (random) |
| `kvcache` | Enable key-value cache for faster inference | 1 (enabled) |
| `left_margin`/`right_margin` | Margins around edit segment | 0.08 |
| `top_p`/`top_k`/`temperature` | Sampling parameters | 1/40/1 |
| `codec_audio_sr`/`codec_sr` | Encodec parameters | 16000/50 |
| `silence_tokens` | Encodec tokens representing silence | [1388,1898,131] |

Sources: [gradio_app.py:502-520]()

## Launching the App

The Gradio app can be launched either from Python code or via the command line:

```python
# From Python
from gradio_app import get_app
app = get_app()
app.launch()

# Command line options
# --demo-path: Path to demo directory (default: ./demo)
# --tmp-path: Path to temporary directory (default: ./demo/temp)
# --models-path: Path to models directory (default: ./pretrained_models)
# --port: Port for the web server (default: 7860)
# --share: Launch with public URL
# --server_name: Server name/IP (default: 127.0.0.1)
```

Sources: [gradio_app.py:601-620](), [gradio_app.ipynb:61-62]()

## Dependencies

The Gradio app requires the following external dependencies:

- gradio (3.50.2)
- nltk (≥3.8.1)
- openai-whisper (≥20231117)
- aeneas (≥1.7.3.0)
- whisperx (≥3.1.1)
- huggingface_hub (==0.22.2)
- num2words (==0.5.13)

Additionally, for Docker environments, system dependencies include espeak, festival, and various audio libraries.

Sources: [gradio_requirements.txt:1-7](), [gradio_app.ipynb:17-24]()
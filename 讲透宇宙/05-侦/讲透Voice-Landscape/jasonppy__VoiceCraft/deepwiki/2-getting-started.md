<!-- source: DeepWiki mcp.deepwiki.com · repo jasonppy/VoiceCraft · page 2 Getting Started · fetched 2026-12-09 -->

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


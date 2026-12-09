<!-- source: DeepWiki mcp.deepwiki.com · repo jasonppy/VoiceCraft · page 3 User Interfaces · fetched 2026-12-09 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo 2noise/ChatTTS · page 4 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/__init__.py](examples/__init__.py)
- [examples/cmd/run.py](examples/cmd/run.py)
- [examples/ipynb/colab.ipynb](examples/ipynb/colab.ipynb)
- [examples/ipynb/example.ipynb](examples/ipynb/example.ipynb)
- [examples/web/funcs.py](examples/web/funcs.py)
- [examples/web/webui.py](examples/web/webui.py)
- [tools/logger/log.py](tools/logger/log.py)

</details>



This document provides a comprehensive overview of the various interfaces available for interacting with the ChatTTS system. ChatTTS offers multiple ways to generate speech from text, catering to different usage scenarios and user preferences. For information about the core architecture of the system, see [Core Architecture](#2), and for details about installation, see [Installation and Dependencies](#6).

## Interface Overview

ChatTTS provides three primary interfaces for users:

1. **Web Interface** - A browser-based GUI built with Gradio
2. **Command Line Interface** - For terminal/script usage
3. **Python API** - For programmatic integration and advanced customization

### Interface Relationship Diagram

```mermaid
flowchart TB
    User(("User"))
    
    subgraph "User Interfaces"
        WebUI["Web Interface\n(Gradio)"]
        CLI["Command Line\nInterface"]
        PythonAPI["Python API"]
        Notebooks["Jupyter\nNotebooks"]
    end
    
    subgraph "Core System"
        ChatClass["ChatTTS.Chat"]
        Normalizer["Normalizer"]
        GPT["GPT Model"]
        DVAE["DVAE"]
        Vocos["Vocos"]
    end
    
    User --> WebUI
    User --> CLI
    User --> PythonAPI
    User --> Notebooks
    
    WebUI --> ChatClass
    CLI --> ChatClass
    PythonAPI --> ChatClass
    Notebooks --> ChatClass
    
    ChatClass --> Normalizer
    ChatClass --> GPT
    ChatClass --> DVAE
    ChatClass --> Vocos
    
    style WebUI stroke-width:2px
    style CLI stroke-width:2px
    style PythonAPI stroke-width:2px
    style ChatClass stroke-width:3px
```

Sources: [examples/web/webui.py](), [examples/cmd/run.py](), [examples/ipynb/colab.ipynb](), [examples/ipynb/example.ipynb]()

## Web Interface

The web interface provides a user-friendly GUI for interacting with ChatTTS, built using the Gradio framework.

### Web UI Components

```mermaid
flowchart TD
    subgraph "Web UI Components"
        TextInput["Text Input"]
        SampleText["Sample Text"]
        SampleAudio["Sample Audio"]
        SampleCode["Sample Audio Code"]
        
        RefineText["Refine Text Checkbox"]
        Temperature["Temperature Slider"]
        TopP["Top-P Slider"]
        TopK["Top-K Slider"]
        
        VoiceSelect["Voice Selection Dropdown"]
        AudioSeed["Audio Seed"]
        TextSeed["Text Seed"]
        
        SpeakerEmb["Speaker Embedding"]
        DVAECoef["DVAE Coefficient"]
        ReloadButton["Reload Button"]
        
        PlaySettings["Playback Settings"]
        GenerateButton["Generate Button"]
        
        OutputText["Output Text"]
        OutputAudio["Output Audio"]
    end
    
    TextInput & SampleText & SampleAudio & SampleCode --> |"Input Data"| ProcessInput["Process Input"]
    
    RefineText & Temperature & TopP & TopK --> |"Generation Parameters"| ProcessParams["Process Parameters"]
    
    VoiceSelect & AudioSeed & TextSeed --> |"Voice Control"| ProcessVoice["Voice Settings"]
    
    SpeakerEmb & DVAECoef & ReloadButton --> |"Advanced Settings"| ProcessAdvanced["Advanced Controls"]
    
    PlaySettings & GenerateButton --> |"Execution Control"| ProcessExecution["Execution"]
    
    ProcessInput & ProcessParams & ProcessVoice & ProcessAdvanced & ProcessExecution --> Generate["Generate Speech"]
    
    Generate --> OutputText
    Generate --> OutputAudio
```

Sources: [examples/web/webui.py:19-166](), [examples/web/funcs.py:133-211]()

### Web Interface Features

The web interface provides a comprehensive set of controls for speech generation:

1. **Text Input Areas**:
   - Main text input for speech generation
   - Sample text input for voice cloning reference
   - Sample audio upload for voice cloning

2. **Parameter Controls**:
   - Text refinement toggle
   - Temperature slider (0.00001-1.0)
   - Top-P slider (0.1-0.9)
   - Top-K slider (1-20)

3. **Voice Controls**:
   - Voice selection dropdown
   - Audio seed control
   - Text seed control
   - Random seed generation buttons

4. **Advanced Settings**:
   - Speaker embedding display/edit
   - DVAE coefficient display/edit
   - Model reload button

5. **Execution Controls**:
   - Auto play toggle
   - Stream mode toggle
   - Split batch slider
   - Generate button
   - Interrupt button

6. **Output Display**:
   - Refined text output
   - Generated audio playback

### Web Interface Usage

To launch the web interface:

```bash
python -m examples.web.webui
```

Additional command line options allow customization of the server:

| Option | Description | Default |
|--------|-------------|---------|
| `--server_name` | Server hostname | "0.0.0.0" |
| `--server_port` | Server port | 8080 |
| `--root_path` | Root URL path | None |
| `--custom_path` | Custom model path | None |
| `--coef` | Custom DVAE coefficient | None |

Sources: [examples/web/webui.py:256-283]()

## Command Line Interface

The command line interface provides a straightforward way to generate speech from text directly from the terminal.

### CLI Workflow

```mermaid
flowchart LR
    CLI_Input["CLI Arguments"] --> Parse["Parse Arguments"]
    Parse --> InitChat["Initialize ChatTTS.Chat"]
    InitChat --> LoadNormalizer["Load Text Normalizers"]
    LoadNormalizer --> LoadModels["Load Models"]
    LoadModels --> GenerateSpeaker["Generate/Use Speaker"]
    GenerateSpeaker --> InferText["Infer Speech"]
    InferText --> SaveAudio["Save MP3 Files"]
```

Sources: [examples/cmd/run.py:54-106]()

### CLI Options

The command line interface accepts the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `--spk` | Speaker embedding (empty for random) | None |
| `--stream` | Use stream mode | False |
| `--source` | Model source (huggingface, local, custom) | "local" |
| `--custom_path` | Custom model path | "" |
| Text arguments | Text to synthesize | Required |

### CLI Usage Example

```bash
python -m examples.cmd.run --source custom --custom_path /path/to/models "Your text here." "Another sentence."
```

The CLI will:
1. Initialize the ChatTTS system
2. Load the specified models
3. Generate speech for each provided text argument
4. Save each audio output as an MP3 file

Sources: [examples/cmd/run.py:109-151]()

## Python API

The Python API provides the most flexible way to integrate ChatTTS into applications, scripts, or interactive environments like Jupyter notebooks.

### API Structure

```mermaid
classDiagram
    class Chat {
        +load(source, custom_path, force_redownload, coef)
        +unload()
        +infer(text, stream, skip_refine_text, refine_text_only, params_refine_text, params_infer_code, split_text, max_split_batch)
        +sample_random_speaker()
        +sample_audio_speaker(audio)
        +interrupt()
    }
    
    class RefineTextParams {
        +prompt
        +temperature
        +top_P
        +top_K
        +manual_seed
    }
    
    class InferCodeParams {
        +spk_emb
        +spk_smp
        +txt_smp
        +prompt
        +temperature
        +top_P
        +top_K
        +manual_seed
    }
    
    Chat -- RefineTextParams
    Chat -- InferCodeParams
```

Sources: [examples/ipynb/colab.ipynb](), [examples/ipynb/example.ipynb]()

### Basic API Usage

The basic workflow for using the Python API is:

1. **Import and initialize**:
   ```python
   import ChatTTS
   from tools.logger import get_logger
   
   logger = get_logger("ChatTTS")
   chat = ChatTTS.Chat(logger)
   ```

2. **Load models**:
   ```python
   # From HuggingFace
   chat.load(source="huggingface")
   
   # From local directories
   chat.load()  # Same as chat.load(source="local")
   
   # From custom path
   chat.load(source="custom", custom_path="YOUR_CUSTOM_PATH")
   ```

3. **Generate speech**:
   ```python
   # Simple inference
   wavs = chat.infer("Your text here.")
   
   # Batch inference
   wavs = chat.infer(["Text 1", "Text 2", "Text 3"])
   ```

4. **Unload models** (optional):
   ```python
   chat.unload()
   ```

Sources: [examples/ipynb/colab.ipynb:52-106](), [examples/ipynb/example.ipynb:52-149]()

### Advanced API Features

The API provides several advanced features for customizing speech generation:

#### Custom Parameters

```python
# Text refinement parameters
params_refine_text = ChatTTS.Chat.RefineTextParams(
    prompt="[oral_2][laugh_0][break_6]",
    temperature=0.3,
)

# Audio code generation parameters
params_infer_code = ChatTTS.Chat.InferCodeParams(
    prompt="[speed_5]",
    temperature=0.3,
    top_P=0.8,
    top_K=5,
)

# Using custom parameters
wav = chat.infer(
    "Your text here.",
    params_refine_text=params_refine_text,
    params_infer_code=params_infer_code,
)
```

#### Voice Control

```python
# Sample random speaker
rand_spk = chat.sample_random_speaker()

# Use fixed speaker
params_infer_code = ChatTTS.Chat.InferCodeParams(
    spk_emb=rand_spk,
)

# Voice cloning from audio
from tools.audio import load_audio
spk_smp = chat.sample_audio_speaker(load_audio("sample.mp3", 24000))

params_infer_code = ChatTTS.Chat.InferCodeParams(
    spk_smp=spk_smp,
    txt_smp="Text transcription matching the audio sample.",
)
```

#### Two-Stage Control

```python
# Refine text only
refined_text = chat.infer(text, refine_text_only=True)

# Generate audio from refined text
wav = chat.infer(refined_text, skip_refine_text=True)
```

Sources: [examples/ipynb/colab.ipynb:212-343](), [examples/ipynb/example.ipynb:212-343]()

## Interface Comparison

The following table compares the key features of each interface:

| Feature | Web UI | CLI | Python API |
|---------|--------|-----|------------|
| User Interface | Graphical | Terminal | Programmatic |
| Real-time Interaction | Yes | Limited | No |
| Batch Processing | Yes | Yes | Yes |
| Voice Customization | Full | Basic | Full |
| Parameter Tuning | Interactive | Command-line | Programmatic |
| Audio Streaming | Yes | Yes | Yes |
| Integration Ease | Standalone | Scripts | Applications |
| Output Control | Interactive | File-based | Flexible |
| Live Interruption | Yes | No | Yes |

### Use Case Recommendations

- **Web UI**: Best for interactive exploration, voice testing, and casual users
- **CLI**: Ideal for batch processing, automation, and server deployments
- **Python API**: Perfect for integration into applications, research, and full customization

Sources: [examples/web/webui.py](), [examples/cmd/run.py](), [examples/ipynb/colab.ipynb](), [examples/ipynb/example.ipynb]()

## Technical Implementation Details

### Web UI Implementation

The web UI is implemented using Gradio and consists of several key components:

1. **UI Construction** ([examples/web/webui.py:19-166]()):
   - Gradio Blocks for layout
   - Input components for text and audio
   - Control components for parameters
   - Output components for results

2. **Event Handlers** ([examples/web/funcs.py:50-240]()):
   - Functions to handle UI interactions
   - Model loading and reloading
   - Speech generation and streaming
   - Interrupt handling

3. **Server Configuration** ([examples/web/webui.py:277-283]()):
   - Server hostname and port
   - Root path configuration
   - Browser launching

### CLI Implementation

The CLI is implemented using Python's argparse module and provides a simpler interface:

1. **Argument Parsing** ([examples/cmd/run.py:115-148]()):
   - Options for speaker, streaming, model source
   - Text input as positional arguments

2. **Main Logic** ([examples/cmd/run.py:54-106]()):
   - Model initialization and loading
   - Speaker selection or generation
   - Text inference
   - Audio file saving

### Python API Interactions

Both the Web UI and CLI interact with the core ChatTTS system through the Python API, following this general pattern:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (Web/CLI/API)"
    participant Chat as "ChatTTS.Chat"
    participant Models as "ML Models"
    
    User->>Interface: Input Text & Parameters
    Interface->>Chat: Initialize
    Chat->>Models: Load Models
    Interface->>Chat: chat.infer(text, params)
    Chat->>Models: Process Text
    Models->>Chat: Return Audio
    Chat->>Interface: Return Results
    Interface->>User: Present Output
```

Sources: [examples/web/webui.py](), [examples/cmd/run.py](), [examples/ipynb/colab.ipynb]()

---


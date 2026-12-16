<!-- source: DeepWiki mcp.deepwiki.com · repo CorentinJ/Real-Time-Voice-Cloning · page 2 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- demo_cli.py
- demo_toolbox.py
- encoder/inference.py
- encoder/train.py
- requirements.txt
- synthesizer/inference.py
- toolbox/__init__.py
- toolbox/ui.py
- utils/default_models.py

</details>



This page documents the user interfaces provided by the Real-Time Voice Cloning system. The codebase offers two main interfaces for interacting with the voice cloning functionality: a Command Line Interface (CLI) and a Graphical User Interface (GUI) called the Toolbox. Both interfaces connect to the same underlying SV2TTS components (Encoder, Synthesizer, and Vocoder), but provide different user experiences.

For detailed instructions on using the Graphical Toolbox, see [Graphical Toolbox](#2.1). For detailed instructions on using the Command Line Interface, see [Command Line Interface](#2.2).

## Interface Overview

The Real-Time Voice Cloning system provides two distinct methods for users to interact with the voice cloning technology:

1. **Command Line Interface** - A text-based interface for straightforward voice cloning operations
2. **Graphical Toolbox** - A feature-rich GUI with visualization capabilities and interactive components

Both interfaces access the same core models and offer the same fundamental capabilities, but with different levels of control and visualization options.

```mermaid
flowchart TD
    User["User"]
    CLI["Command Line Interface"]
    GUI["Graphical Toolbox"]
    Models["Core Models"]
    
    User --> CLI
    User --> GUI
    
    CLI --> |"demo_cli.py"| Models
    GUI --> |"demo_toolbox.py"| Models
    
    subgraph "Core Models"
        Encoder["Encoder Model"]
        Synthesizer["Synthesizer Model"]
        Vocoder["Vocoder Model"]
    end
    
    CLI -.-> |"Loads"| Encoder
    CLI -.-> |"Loads"| Synthesizer
    CLI -.-> |"Loads"| Vocoder
    
    GUI -.-> |"Loads"| Encoder
    GUI -.-> |"Loads"| Synthesizer
    GUI -.-> |"Loads"| Vocoder
```

Sources: [demo_cli.py:18-68](), [demo_toolbox.py:10-37](), [README.md:40-56]()

## Command Line Interface

The command line interface is implemented in `demo_cli.py` and provides a text-based way to interact with the voice cloning system. It is simpler than the graphical interface and offers a step-by-step guided process for voice cloning.

### Features

- Simple text-based interface
- Step-by-step guided process
- Model selection via command-line arguments
- Voice cloning with minimal dependencies (no graphical libraries required)
- Ability to save generated audio to disk

### Usage

The CLI can be launched with the following command:

```
python demo_cli.py
```

Additional command-line arguments allow for customization:

```
python demo_cli.py --enc_model_fpath [path] --syn_model_fpath [path] --voc_model_fpath [path]
```

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Encoder
    participant Synthesizer
    participant Vocoder
    
    User->>CLI: Launch demo_cli.py
    CLI->>Encoder: Load model
    CLI->>Synthesizer: Load model
    CLI->>Vocoder: Load model
    CLI->>User: Request reference audio path
    User->>CLI: Provide audio file path
    CLI->>Encoder: Process and embed reference audio
    CLI->>User: Request text to synthesize
    User->>CLI: Provide text
    CLI->>Synthesizer: Generate mel spectrogram
    CLI->>Vocoder: Convert mel spectrogram to audio
    CLI->>User: Play audio
    CLI->>User: Save output to file
```

Sources: [demo_cli.py:114-208]()

## Graphical Toolbox

The graphical toolbox offers a comprehensive user interface with advanced visualization capabilities, implemented using PyQt5. It is the primary way most users interact with the system, offering more flexibility and visual feedback than the CLI.

### Features

- Interactive GUI built with PyQt5
- Voice embedding visualization
- Mel spectrogram visualization
- UMAP projection of voice embeddings
- Dataset browser for selecting reference audio
- Audio recording capability
- Real-time audio playback
- Multiple model selection
- Text editor for input text

### Architecture

The graphical toolbox is comprised of two main components:

1. **The Toolbox class** (`toolbox/__init__.py`) - Coordinates interaction between the UI and core components
2. **The UI class** (`toolbox/ui.py`) - Implements the graphical interface using PyQt5

```mermaid
classDiagram
    class Toolbox {
        +__init__(datasets_root, models_dir, seed)
        +setup_events()
        +load_from_browser()
        +synthesize()
        +vocode()
        +record()
        +init_encoder()
        +init_synthesizer()
        +init_vocoder()
    }
    
    class UI {
        +__init__()
        +start()
        +draw_utterance()
        +draw_embed()
        +draw_spec()
        +draw_umap_projections()
        +play()
        +record_one()
        +stop()
        +setup_audio_devices()
    }
    
    class encoder {
        +load_model()
        +embed_utterance()
        +preprocess_wav()
    }
    
    class Synthesizer {
        +__init__()
        +synthesize_spectrograms()
        +make_spectrogram()
        +load_preprocess_wav()
    }
    
    class vocoder {
        +load_model()
        +infer_waveform()
    }
    
    Toolbox --> UI : creates
    Toolbox --> encoder : uses
    Toolbox --> Synthesizer : uses
    Toolbox --> vocoder : uses
    UI ..> Toolbox : callbacks
```

Sources: [toolbox/__init__.py:44-348](), [toolbox/ui.py:53-607]()

### UI Components

The graphical interface is divided into several key areas:

1. **Browser Panel** - For selecting datasets, speakers, and utterances
2. **Generation Panel** - For entering text and generating speech
3. **Visualization Panel** - For displaying embeddings and spectrograms
4. **UMAP Projection Panel** - For visualizing voice embeddings in 2D space

```mermaid
flowchart TD
    subgraph "Graphical Toolbox UI"
        BrowserPanel["Browser Panel"]
        GenerationPanel["Generation Panel"]
        VisualizationPanel["Visualization Panel"]
        UMAPPanel["UMAP Projection Panel"]
        
        DatasetBox["Dataset Box"] --> BrowserPanel
        SpeakerBox["Speaker Box"] --> BrowserPanel
        UtteranceBox["Utterance Box"] --> BrowserPanel
        ModelSelectors["Model Selectors"] --> BrowserPanel
        BrowseButton["Browse Button"] --> BrowserPanel
        RecordButton["Record Button"] --> BrowserPanel
        
        TextPrompt["Text Prompt"] --> GenerationPanel
        SynthesizeButton["Synthesize Button"] --> GenerationPanel
        VocodeButton["Vocode Button"] --> GenerationPanel
        GenerateButton["Generate Button"] --> GenerationPanel
        
        CurrentEmbed["Current Embedding Visualization"] --> VisualizationPanel
        CurrentSpec["Current Spectrogram Visualization"] --> VisualizationPanel
        GeneratedEmbed["Generated Embedding Visualization"] --> VisualizationPanel
        GeneratedSpec["Generated Spectrogram Visualization"] --> VisualizationPanel
        
        UMAPProjection["UMAP Projection"] --> UMAPPanel
        ClearButton["Clear Button"] --> UMAPPanel
    end
```

Sources: [toolbox/ui.py:424-603]()

## User Interaction Flow

Both interfaces follow similar interaction patterns but present them differently to the user. The following diagram illustrates the general flow of user interaction with the voice cloning system:

```mermaid
flowchart TD
    Start["Start Application"]
    LoadModels["Load Encoder, Synthesizer, Vocoder Models"]
    SelectReference["Select/Record Reference Audio"]
    ComputeEmbedding["Compute Voice Embedding"]
    EnterText["Enter Text to Synthesize"]
    GenerateSpectrogram["Generate Mel Spectrogram"]
    GenerateAudio["Generate Audio Waveform"]
    PlayAudio["Play/Save Audio"]
    
    Start --> LoadModels
    LoadModels --> SelectReference
    SelectReference --> ComputeEmbedding
    ComputeEmbedding --> EnterText
    EnterText --> GenerateSpectrogram
    GenerateSpectrogram --> GenerateAudio
    GenerateAudio --> PlayAudio
    
    subgraph "CLI Specific"
        CLI_Input["Text-based Input"]
        CLI_Path["Filepath Input"]
        CLI_Save["Save to Numbered File"]
    end
    
    subgraph "GUI Specific"
        GUI_Browse["Dataset Browser"]
        GUI_Record["Audio Recorder"]
        GUI_Visualize["Embedding/Spectrogram Visualization"]
        GUI_UMAP["UMAP Projection"]
        GUI_Export["Export Dialog"]
    end
    
    SelectReference -.-> CLI_Path
    SelectReference -.-> GUI_Browse
    SelectReference -.-> GUI_Record
    ComputeEmbedding -.-> GUI_Visualize
    ComputeEmbedding -.-> GUI_UMAP
    EnterText -.-> CLI_Input
    PlayAudio -.-> CLI_Save
    PlayAudio -.-> GUI_Export
```

Sources: [demo_cli.py:114-204](), [toolbox/__init__.py:137-311]()

## Implementation Details

### Command Line Interface

The CLI is implemented as a single Python script (`demo_cli.py`) with a simple interactive loop. It handles user input through the command line, loads models, and processes the voice cloning operations sequentially.

Key functions:
- Model loading via `encoder.load_model()`, `Synthesizer()`, and `vocoder.load_model()`
- Reference audio processing via `encoder.preprocess_wav()` and `encoder.embed_utterance()`
- Text processing and mel spectrogram generation via `synthesizer.synthesize_spectrograms()`
- Audio generation via `vocoder.infer_waveform()`

Sources: [demo_cli.py:63-204]()

### Graphical Toolbox

The graphical toolbox consists of two main files:

1. `demo_toolbox.py` - Entry point that initializes the Toolbox class
2. `toolbox/__init__.py` - Contains the Toolbox class that coordinates UI and core components
3. `toolbox/ui.py` - Implements the UI class using PyQt5

The UI is built using PyQt5 and contains several interconnected components:

- Browser elements for dataset, speaker, and utterance selection
- Interactive controls for synthesis and vocoding
- Matplotlib canvases for visualization
- Audio recording and playback controls

The Toolbox class connects the UI elements to the core voice cloning functionality:

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Class"
    participant Toolbox as "Toolbox Class"
    participant Encoder
    participant Synthesizer
    participant Vocoder
    
    User->>UI: Interact with UI element
    UI->>Toolbox: Trigger callback
    
    alt Load Reference Audio
        Toolbox->>Synthesizer: load_preprocess_wav()
        Toolbox->>Synthesizer: make_spectrogram()
        Toolbox->>Encoder: embed_utterance()
        Toolbox->>UI: draw_spec() and draw_embed()
    else Synthesize
        Toolbox->>Synthesizer: synthesize_spectrograms()
        Toolbox->>UI: draw_spec()
    else Vocode
        Toolbox->>Vocoder: infer_waveform()
        Toolbox->>UI: play()
    end
```

Sources: [toolbox/__init__.py:137-343](), [toolbox/ui.py:424-607]()

## Model Loading

Both interfaces handle the loading of the three core models (Encoder, Synthesizer, and Vocoder). Default models are automatically downloaded if not present:

```mermaid
flowchart TD
    CheckModels["Check for Models"]
    DownloadModels["Download Default Models"]
    LoadEncoder["Load Encoder Model"]
    LoadSynthesizer["Load Synthesizer Model"]
    LoadVocoder["Load Vocoder Model"]
    
    CheckModels --> |"Models Missing"| DownloadModels
    CheckModels --> |"Models Present"| LoadEncoder
    DownloadModels --> LoadEncoder
    LoadEncoder --> LoadSynthesizer
    LoadSynthesizer --> LoadVocoder
    
    subgraph "Default Models"
        EncoderPT["encoder.pt"]
        SynthesizerPT["synthesizer.pt"]
        VocoderPT["vocoder.pt"]
    end
    
    LoadEncoder -.-> EncoderPT
    LoadSynthesizer -.-> SynthesizerPT
    LoadVocoder -.-> VocoderPT
```

Sources: [utils/default_models.py:9-56](), [demo_cli.py:63-67](), [toolbox/__init__.py:313-343]()

## Requirements

The user interfaces have different dependency requirements:

| Interface | Dependencies |
|-----------|-------------|
| CLI       | PyTorch, numpy, librosa, soundfile |
| GUI       | PyTorch, numpy, librosa, soundfile, PyQt5, matplotlib, umap-learn |

Both interfaces rely on the `requirements.txt` file for establishing the necessary Python environment.

Sources: [requirements.txt:1-33](), [demo_cli.py:5-15](), [toolbox/ui.py:1-18]()

## Conclusion

The Real-Time Voice Cloning system provides two complementary interfaces: a simple command-line interface for straightforward usage and a comprehensive graphical toolbox for more advanced interactions and visualizations. Both interfaces access the same core SV2TTS models (Encoder, Synthesizer, and Vocoder) and provide the same fundamental voice cloning capabilities.

For detailed information on using the graphical toolbox, see [Graphical Toolbox](#2.1). For detailed instructions on using the command line interface, see [Command Line Interface](#2.2).

---


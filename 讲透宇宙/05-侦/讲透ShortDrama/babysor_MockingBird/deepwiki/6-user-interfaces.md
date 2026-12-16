<!-- source: DeepWiki mcp.deepwiki.com · repo babysor/MockingBird · page 6 User Interfaces · fetched 2026-11-12 -->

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


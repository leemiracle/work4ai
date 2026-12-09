<!-- source: DeepWiki mcp.deepwiki.com · repo riffusion/riffusion-hobby · page 3 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [riffusion/__init__.py](riffusion/__init__.py)
- [riffusion/server.py](riffusion/server.py)
- [riffusion/streamlit/playground.py](riffusion/streamlit/playground.py)

</details>



This document provides an overview of the different ways to interact with the Riffusion system. It covers the available user interfaces, their purposes, and their relationships to the core components. For detailed information about the core components themselves, see [Core Components](#2).

## Overview of User Interface Options

Riffusion provides three primary methods of interaction, each serving different use cases and user preferences:

1. **Command Line Interface (CLI)**: For direct terminal-based interaction and batch processing
2. **Streamlit Web Application**: For interactive exploration through a browser-based GUI
3. **REST API (Flask Server)**: For programmatic access and integration with other applications

```mermaid
graph TD
    User(("User")) --> CLI["Command Line Interface"]
    User --> Web["Streamlit Web Application"]
    User --> API["REST API (Flask Server)"]
    
    subgraph "Core Components"
        Pipeline["RiffusionPipeline"]
        Converter["SpectrogramImageConverter"]
    end
    
    CLI --> Pipeline
    CLI --> Converter
    Web --> Pipeline
    Web --> Converter
    API --> Pipeline
    API --> Converter
    
    subgraph "External Integrations"
        API --> Baseten["Baseten Deployment"]
        API --> Replicate["Replicate/Cog Integration"]
    end
```

*Diagram: User Interface Options in Riffusion*

Sources: [README.md:104-134](), [riffusion/server.py:1-45]()

## Command Line Interface

The command-line interface provides direct access to Riffusion's core functionality through terminal commands. It's ideal for batch processing and automation tasks.

The CLI is implemented as a Python module that can be invoked with specific commands:

```
python -m riffusion.cli [command] [options]
```

Available commands include:
- `image-to-audio`: Convert a spectrogram image to audio
- `audio-to-image`: Convert an audio file to a spectrogram image
- `sample-clips`: Generate sample audio clips
- `print-exif`: Display EXIF metadata from spectrogram images

For detailed information about the CLI, see [Command Line Interface](#3.1).

Sources: [README.md:104-121]()

## Streamlit Web Application

The Streamlit application provides an interactive, browser-based interface for exploring Riffusion's capabilities. It's designed for ease of use and experimentation without requiring technical knowledge.

```mermaid
graph TD
    User(("User")) --> Streamlit["Streamlit Web App"]
    
    subgraph "Streamlit Pages"
        Streamlit --> Home["🎛️ Home"]
        Streamlit --> TextToAudio["🌊 Text to Audio"]
        Streamlit --> AudioToAudio["✨ Audio to Audio"]
        Streamlit --> Interpolation["🎭 Interpolation"]
        Streamlit --> AudioSplitter["✂️ Audio Splitter"]
        Streamlit --> BatchGen["📜 Text to Audio Batch"]
        Streamlit --> SampleClips["📎 Sample Clips"]
        Streamlit --> ImageToAudio["⏈ Spectrogram to Audio"]
    end
    
    subgraph "Core Components"
        RiffusionPipeline["RiffusionPipeline"]
        SpectrogramConverter["SpectrogramImageConverter"]
    end
    
    TextToAudio --> RiffusionPipeline
    AudioToAudio --> RiffusionPipeline
    AudioToAudio --> SpectrogramConverter
    Interpolation --> RiffusionPipeline
    AudioSplitter --> SpectrogramConverter
    BatchGen --> RiffusionPipeline
    SampleClips --> RiffusionPipeline
    ImageToAudio --> SpectrogramConverter
```

*Diagram: Streamlit Web Application Structure*

The application can be launched with:

```
python -m riffusion.streamlit.playground
```

This will start a web server accessible at http://127.0.0.1:8501/ by default.

For more details about the Streamlit interface, see [Streamlit Web Application](#3.2).

Sources: [README.md:123-134](), [riffusion/streamlit/playground.py:1-38]()

### Streamlit Pages

The Streamlit application is organized into multiple pages, each focused on a specific task:

| Page | Purpose |
|------|---------|
| 🎛️ Home | Overview and introduction |
| 🌊 Text to Audio | Generate audio from text prompts |
| ✨ Audio to Audio | Transform existing audio using text prompts |
| 🎭 Interpolation | Demonstrate smooth transitions between prompts |
| ✂️ Audio Splitter | Split audio into separate stems |
| 📜 Text to Audio Batch | Generate multiple audio clips from text |
| 📎 Sample Clips | Browse and generate sample clips |
| ⏈ Spectrogram to Audio | Convert spectrogram images to audio |

Each page's functionality corresponds to a Python module in the `riffusion.streamlit.tasks` package, dynamically loaded based on user selection.

Sources: [riffusion/streamlit/playground.py:7-16](), [riffusion/streamlit/playground.py:19-29]()

## REST API (Flask Server)

The REST API provides programmatic access to Riffusion's functionality, enabling integration with other applications and services. The API is implemented as a Flask server that exposes inference endpoints.

```mermaid
graph TD
    Client["Client Application"] -->|HTTP POST| FlaskServer["Flask Server (server.py)"]
    
    subgraph "Flask Server Components"
        FlaskServer --> Endpoints["API Endpoints"]
        Endpoints --> RunInference["/run_inference/"]
        RunInference --> ComputeRequest["compute_request()"]
    end
    
    subgraph "Core Components"
        ComputeRequest --> Pipeline["RiffusionPipeline"]
        ComputeRequest --> Converter["SpectrogramImageConverter"]
    end
    
    Pipeline --> Diffusion["Stable Diffusion Model"]
    Converter --> Audio["Audio Processing"]
    
    ComputeRequest --> Response["InferenceOutput"]
    Response -->|JSON Response| Client
```

*Diagram: REST API Architecture*

The server can be started with:

```
python -m riffusion.server --host 127.0.0.1 --port 3013
```

The main inference endpoint is available at `/run_inference/` via POST requests, accepting a JSON payload conforming to the `InferenceInput` dataclass and returning data in the `InferenceOutput` format.

For more details about the REST API, see [REST API](#3.3).

Sources: [README.md:136-181](), [riffusion/server.py:1-183]()

## Interface Data Flow

All user interfaces operate on the same underlying core components, but with different workflows and input/output formats:

```mermaid
graph LR
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        Streamlit["Streamlit Web Application"]
        Flask["Flask API Server"]
    end
    
    subgraph "Input Types"
        TextPrompts["Text Prompts"]
        AudioFiles["Audio Files"]
        SpectrogramImages["Spectrogram Images"]
        APIRequests["API Requests"]
    end
    
    subgraph "Core Processing"
        RiffusionPipeline["RiffusionPipeline"]
        SpectrogramConverter["SpectrogramImageConverter"]
    end
    
    subgraph "Output Types"
        OutputAudio["Audio Files (.mp3, .wav)"]
        OutputImages["Spectrogram Images (.png)"]
        APIResponses["API Responses (JSON)"]
    end
    
    TextPrompts --> Streamlit
    TextPrompts --> CLI
    AudioFiles --> CLI
    AudioFiles --> Streamlit
    SpectrogramImages --> CLI
    SpectrogramImages --> Streamlit
    APIRequests --> Flask
    
    Streamlit --> RiffusionPipeline
    Streamlit --> SpectrogramConverter
    CLI --> RiffusionPipeline
    CLI --> SpectrogramConverter
    Flask --> RiffusionPipeline
    Flask --> SpectrogramConverter
    
    RiffusionPipeline --> OutputImages
    SpectrogramConverter --> OutputAudio
    
    OutputAudio --> CLI
    OutputImages --> CLI
    OutputAudio --> Streamlit
    OutputImages --> Streamlit
    OutputAudio --> APIResponses
    OutputImages --> APIResponses
    APIResponses --> Flask
```

*Diagram: Interface Data Flow*

Sources: [README.md:13-20](), [riffusion/server.py:75-113]()

## Integration with External Services

The Flask API server enables integration with external deployment platforms:

| Platform | Description |
|----------|-------------|
| Baseten | Hosting and serving ML models at scale |
| Replicate/Cog | Packaging and deploying models with versioned containers |

These integrations allow Riffusion to be accessed through cloud services, enabling broader availability without local installation requirements.

Sources: [README.md:21-24]()

---


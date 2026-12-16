<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla/TTS · page 6 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_tests.txt](requirements_tests.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/inputs/server_config.json](tests/inputs/server_config.json)
- [tests/test_server_package.sh](tests/test_server_package.sh)

</details>



This page provides an overview of deploying Mozilla TTS models in various environments. It covers the different deployment options, model management, and practical deployment configurations. For specific details about packaging TTS as a Python package or standalone application, see [Packaging and Distribution](#6.1). For detailed guidelines on deploying the TTS server in production environments, see [Server Deployment](#6.2).

## Deployment Options

Mozilla TTS offers three primary deployment interfaces that cater to different use cases:

```mermaid
graph TD
    subgraph "Deployment Interfaces"
        CLI["Command Line Interface<br>(tts)"] --> Synth["Synthesizer"]
        API["Python API"] --> Synth
        Server["Web Server<br>(tts-server)"] --> Synth
    end
    
    subgraph "Core Components"
        Synth --> ModelM["ModelManager"]
        ModelM --> Models["Models"]
        Synth --> Text["Text Processing"]
        Synth --> TTSModel["TTS Model"]
        Synth --> VocoderModel["Vocoder Model"]
    end
    
    Text --> TTSModel
    TTSModel --> |"Mel Spectrogram"| VocoderModel
    VocoderModel --> |"Audio"| Output["Audio Output"]
```

**Diagram: Mozilla TTS Deployment Interfaces and Core Components**

Sources: [setup.py:126-129]()

### Command Line Interface (CLI)

The CLI provides a straightforward way to synthesize speech from the command line. It's suitable for batch processing, offline applications, and integration with shell scripts.

### Web Server

The TTS server exposes a REST API that allows remote applications to request speech synthesis. This is ideal for networked applications, services requiring TTS capabilities, and scenarios where multiple clients need access to TTS functionality.

### Python API

The Python API allows direct integration of TTS capabilities into Python applications. This option offers the most flexibility and control over the synthesis process.

## Model Management

Mozilla TTS implements a model management system that handles loading, caching, and accessing TTS and vocoder models.

```mermaid
graph TD
    subgraph "Model Management"
        ModelManager["ModelManager"] --> LoadModel["Load Models"]
        LoadModel --> LocalM["Local Model"]
        LoadModel --> EmbeddedM["Embedded Model"]
        LoadModel --> RemoteM["Remote/Downloadable Model"]
    end
    
    subgraph "Model Types"
        TTS["TTS Models"] --> Tacotron["Tacotron"]
        TTS --> Tacotron2["Tacotron2"]
        TTS --> GlowTTS["Glow-TTS"]
        TTS --> SpeedySpeech["SpeedySpeech"]
        
        Vocoder["Vocoder Models"] --> WaveRNN["WaveRNN"]
        Vocoder --> MelGAN["MelGAN"] 
        Vocoder --> PWGAN["ParallelWaveGAN"]
        Vocoder --> WaveGrad["WaveGrad"]
    end
    
    ModelManager --> TTS
    ModelManager --> Vocoder
```

**Diagram: Model Management System**

Sources: [setup.py:73-82]()

### Local Models

Local models are pre-trained models stored on the local filesystem. They consist of:
- Model checkpoint file (`.pth.tar`)
- Model configuration file (`.json`)
- Optional speaker mapping file for multi-speaker models

### Embedded Models

Mozilla TTS supports embedding models directly into wheel packages, allowing for simplified distribution of applications with bundled models. This is achieved through special parameters in the `setup.py` build process.

### Remote/Downloadable Models

The system can automatically download pre-trained models from remote repositories when needed.

## Command-line Deployment

The command-line interface is installed as the `tts` command when the package is installed.

### Installation

```bash
pip install TTS
```

### Basic Usage

```bash
tts --text "Hello world" --out_path output.wav
```

Sources: [setup.py:127]()

## Server Deployment

The TTS server provides a REST API for speech synthesis through HTTP requests.

### Installation

```bash
pip install TTS
```

### Configuration

The server uses a JSON configuration file that specifies:
- Model paths
- Server port
- Hardware acceleration settings

Example configuration:

```json
{
    "tts_checkpoint": "path/to/tts/model.pth.tar",
    "tts_config": "path/to/tts/config.json",
    "vocoder_checkpoint": "path/to/vocoder/model.pth.tar",
    "vocoder_config": "path/to/vocoder/config.json",
    "port": 5002,
    "use_cuda": false
}
```

### Running the Server

```bash
tts-server --config_path server_config.json
```

Or using Python:

```bash
python -m TTS.server.server
```

The latter automatically uses embedded models if available.

### Server Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server as "TTS Server"
    participant Synthesizer as "Synthesizer"
    participant TTS as "TTS Model"
    participant Vocoder as "Vocoder Model"
    
    Client->>Server: HTTP Request to /api/tts
    Note over Client,Server: Parameters: text, speaker_id, etc.
    
    Server->>Synthesizer: synthesize(text, speaker_id)
    Synthesizer->>TTS: forward(text, speaker_id)
    TTS-->>Synthesizer: mel_spectrogram
    
    Synthesizer->>Vocoder: forward(mel_spectrogram)
    Vocoder-->>Synthesizer: audio_waveform
    
    Synthesizer-->>Server: audio_data
    Server-->>Client: HTTP Response with audio file
```

**Diagram: Server Request Processing Flow**

Sources: [tests/inputs/server_config.json:1-14](), [setup.py:128]()

## Python API Deployment

### Installation

```bash
pip install TTS
```

### Basic Usage

```python
from TTS.utils.synthesizer import Synthesizer

synthesizer = Synthesizer(
    tts_checkpoint="path/to/tts/model.pth.tar",
    tts_config_path="path/to/tts/config.json",
    vocoder_checkpoint="path/to/vocoder/model.pth.tar",
    vocoder_config="path/to/vocoder/config.json"
)

wavs = synthesizer.tts("Hello world")
```

## Embedded Model Deployment

Mozilla TTS offers a unique feature to embed trained models directly in wheel packages for simplified distribution.

### Creating a Wheel with Embedded Models

```bash
python setup.py bdist_wheel --checkpoint path/to/model.pth.tar --model_config path/to/config.json
```

This creates a wheel package that includes the specified model files, which will be automatically used when running the server without explicit model configuration.

```mermaid
graph TD
    subgraph "Wheel Packaging with Embedded Models"
        Setup["setup.py"] -->|"bdist_wheel"| EmbedModel["Embed Models in Package"]
        EmbedModel --> CopyFiles["Copy model files to package directory"]
        CopyFiles --> BuildWheel["Build wheel package"]
    end
    
    subgraph "Using Embedded Models"
        Install["pip install TTS-wheel.whl"] --> Server["Run tts-server"]
        Server --> AutoDetect["Automatic model detection"]
        AutoDetect --> UseEmbedded["Use embedded models"]
    end
```

**Diagram: Embedded Model Packaging and Usage**

Sources: [setup.py:71-82](), [tests/test_server_package.sh:9-11]()

## Deployment Dependencies

Mozilla TTS requires several dependencies for deployment:

| Dependency Category | Key Packages |
|---------------------|-------------|
| Core ML Frameworks | torch, tensorflow |
| Audio Processing | librosa, scipy, soundfile, pyworld |
| Text Processing | phonemizer, unidecode, pysbd |
| Web Server | flask |
| Utilities | numpy, tqdm, matplotlib, Pillow |

For production deployment, you may need to carefully manage these dependencies, especially if targeting resource-constrained environments.

Sources: [requirements.txt:1-25](), [pyproject.toml:1-2]()

## Performance Considerations

When deploying Mozilla TTS, consider the following performance factors:

1. **Hardware Acceleration**: GPU acceleration significantly improves synthesis speed. Configure via the `use_cuda` parameter.

2. **Model Selection**: Different models offer different quality-speed tradeoffs:
   - For faster inference: SpeedySpeech + MelGAN
   - For higher quality: Tacotron 2 + WaveRNN

3. **Batch Processing**: When possible, process multiple texts in batch mode for improved throughput.

4. **Model Quantization**: Consider quantized models for reduced memory footprint and faster CPU inference.

## Compatibility

Mozilla TTS is compatible with:

- Python 3.6, 3.7, 3.8 (Python 3.9+ not officially supported)
- Linux (primary platform)
- macOS and Windows (with some limitations)

Sources: [setup.py:124](), [setup.py:130-148]()

## Docker Deployment

For containerized deployment, you can create a Docker image with Mozilla TTS and its dependencies, then expose the server port.

Basic Dockerfile example:

```dockerfile
FROM python:3.8-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt
RUN pip install TTS

EXPOSE 5002

CMD ["tts-server"]
```

This approach provides isolation and portability across different environments.

---


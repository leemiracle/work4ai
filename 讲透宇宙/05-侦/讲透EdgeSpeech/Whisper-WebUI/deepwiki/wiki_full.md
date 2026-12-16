# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [app.py](app.py)
- [requirements.txt](requirements.txt)

</details>



Whisper-WebUI is a Gradio-based web interface for OpenAI's Whisper automatic speech recognition (ASR) system. The application provides audio transcription, translation, and processing capabilities through a modular architecture that supports multiple Whisper implementations and optional audio processing stages.

The system is implemented in [app.py]() as the main orchestrator, coordinating between Gradio UI components and backend processing modules. All runtime parameters are configured via [configs/default_parameters.yaml]() and UI localization is handled through [configs/translation.yaml]().

## Key Features

**Multiple Whisper Implementations:**
- `openai/whisper` - Original implementation
- `faster-whisper` - Default, optimized with CTranslate2 (4-5x faster, 50% less VRAM)
- `insanely-fast-whisper` - Highly optimized variant

**Input Sources:**
- File uploads (audio/video formats via FFmpeg)
- YouTube URLs (via `pytubefix`)
- Microphone recording (Gradio `gr.Microphone`)

**Output Formats:**
- SRT (SubRip)
- WebVTT (Web Video Text Tracks)
- TXT (plain text, no timestamps)
- LRC (synchronized lyrics)

**Audio Processing Modules:**
- `SileroVAD` - Voice Activity Detection for noise filtering
- `MusicSeparator` - BGM separation using UVR models
- `Diarizer` - Speaker identification using pyannote models

**Translation Services:**
- Speech-to-text translation (Whisper's built-in English translation)
- Text-to-text translation via `NLLBInference` (local NLLB models)
- Text-to-text translation via `DeepLAPI` (cloud-based DeepL API)

Sources: [README.md:1-35](), [app.py:1-48]()

## System Architecture

### Application Layer Architecture

The `App` class in [app.py:24-331]() serves as the main orchestrator. It initializes core components and constructs the Gradio interface with five tabs.

**Core Components Initialization:**

```mermaid
graph TB
    App["App class<br/>app.py:24-331"]
    
    App --> WhisperInf["self.whisper_inf<br/>WhisperFactory.create_whisper_inference()"]
    App --> NLLBInf["self.nllb_inf<br/>NLLBInference"]
    App --> DeepLAPI["self.deepl_api<br/>DeepLAPI"]
    App --> I18N["self.i18n<br/>load_yaml(I18N_YAML_PATH)"]
    App --> Params["self.default_params<br/>load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)"]
    
    WhisperInf --> MusicSep["music_separator<br/>MusicSeparator"]
    WhisperInf --> Diarizer["diarizer<br/>Diarizer"]
    WhisperInf --> Pipeline["BaseTranscriptionPipeline"]
```

Sources: [app.py:24-48]()

### Gradio Interface Structure

The Gradio interface is constructed in `App.launch()` with five tabs, each handling different functionality:

| Tab Name | Input Type | Handler Method | Output |
|----------|-----------|----------------|--------|
| File | `gr.Files` | `whisper_inf.transcribe_file()` | Subtitle files |
| Youtube | `gr.Textbox` (URL) | `whisper_inf.transcribe_youtube()` | Subtitle files |
| Mic | `gr.Microphone` | `whisper_inf.transcribe_mic()` | Subtitle files |
| T2T Translation | `gr.Files` (subtitles) | `deepl_api.translate_deepl()` or `nllb_inf.translate_file()` | Translated files |
| BGM Separation | `gr.Files` (audio) | `music_separator.separate_files()` | Instrumental/Vocals |

Sources: [app.py:104-304]()

### Component Dependency Graph

**Main Application Components and Their Dependencies:**

```mermaid
graph LR
    appPy["app.py"]
    
    appPy --> WhisperFactory["modules/whisper/whisper_factory.py<br/>WhisperFactory"]
    appPy --> NLLBInference["modules/translation/nllb_inference.py<br/>NLLBInference"]
    appPy --> DeepLAPI["modules/translation/deepl_api.py<br/>DeepLAPI"]
    
    WhisperFactory --> FasterWhisper["FasterWhisperInference"]
    WhisperFactory --> OriginalWhisper["WhisperInference"]
    WhisperFactory --> InsanelyFast["InsanelyFastWhisperInference"]
    
    FasterWhisper --> BasePipeline["BaseTranscriptionPipeline"]
    OriginalWhisper --> BasePipeline
    InsanelyFast --> BasePipeline
    
    BasePipeline --> SileroVAD["modules/vad/silero_vad.py<br/>SileroVAD"]
    BasePipeline --> MusicSeparator["modules/uvr/music_separator.py<br/>MusicSeparator"]
    BasePipeline --> Diarizer["modules/diarize/diarizer.py<br/>Diarizer"]
```

Sources: [app.py:1-22](), [app.py:29-42]()

## Modular Processing Pipeline

The transcription pipeline is implemented through `BaseTranscriptionPipeline` and its concrete implementations. The pipeline consists of optional pre-processing, core transcription, and optional post-processing stages.

### Pipeline Execution Flow

**Audio Processing Stages:**

```mermaid
flowchart TB
    Input["Audio Input<br/>(file/youtube/mic)"]
    
    Input --> BGMCheck{BGM Separation<br/>Enabled?}
    BGMCheck -->|Yes| BGMSep["MusicSeparator.separate()<br/>UVR models"]
    BGMCheck -->|No| VADCheck
    BGMSep --> VADCheck{VAD<br/>Enabled?}
    
    VADCheck -->|Yes| VAD["SileroVAD.transcribe()<br/>Detect speech segments"]
    VADCheck -->|No| Whisper
    VAD --> Whisper["Whisper Inference<br/>faster-whisper/openai/insanely-fast"]
    
    Whisper --> DiarCheck{Diarization<br/>Enabled?}
    DiarCheck -->|Yes| Diar["Diarizer.run()<br/>Assign speakers"]
    DiarCheck -->|No| Format
    Diar --> Format["Format Output<br/>SRT/WebVTT/TXT/LRC"]
    
    Format --> Save["Save to OUTPUT_DIR/outputs/"]
```

Sources: [app.py:49-96](), [README.md:36-37]()

### Input Processing Methods

The `App` class provides three input handlers that converge to the same pipeline:

**File Tab Handler:**
- Method: `whisper_inf.transcribe_file()`
- Input: `gr.Files` component accepting `MEDIA_EXTENSION` formats
- Optional: Input folder path for batch processing (Colab mode)
- Parameters: File format, timestamp flag, pipeline parameters

**Youtube Tab Handler:**
- Method: `whisper_inf.transcribe_youtube()`  
- Input: `gr.Textbox` for YouTube URL
- Uses: `get_ytmetas()` for thumbnail/title/description display
- Downloads audio using `pytubefix` library

**Mic Tab Handler:**
- Method: `whisper_inf.transcribe_mic()`
- Input: `gr.Microphone` component with `type="filepath"`
- Records audio directly in browser

Sources: [app.py:114-195]()

## Whisper Implementation Selection

The `WhisperFactory` class provides a factory pattern for instantiating different Whisper implementations. The implementation is selected via the `--whisper_type` command-line argument.

**Supported Implementations:**

| Implementation | Class Name | Model Directory | VRAM Usage | Speed | Default |
|----------------|-----------|-----------------|------------|-------|---------|
| faster-whisper | `FasterWhisperInference` | `models/faster-whisper/` | ~4755MB | 54s (large-v2) | ✓ |
| openai/whisper | `WhisperInference` | `models/Whisper/` | ~11325MB | 4m30s (large-v2) | |
| insanely-fast-whisper | `InsanelyFastWhisperInference` | `models/insanely-fast-whisper/` | Lower | Fastest | |

**Factory Method:**
```python
WhisperFactory.create_whisper_inference(
    whisper_type=args.whisper_type,  # WhisperImpl enum value
    whisper_model_dir=args.whisper_model_dir,
    faster_whisper_model_dir=args.faster_whisper_model_dir,
    insanely_fast_whisper_model_dir=args.insanely_fast_whisper_model_dir,
    uvr_model_dir=args.uvr_model_dir,
    output_dir=args.output_dir
)
```

All implementations extend `BaseTranscriptionPipeline` and provide the same interface.

Sources: [app.py:29-35](), [app.py:334-336](), [README.md:12-15](), [README.md:103-117]()

## Configuration System

The application uses two YAML configuration files loaded during initialization:

**default_parameters.yaml** - Runtime parameters for all modules:
- `whisper` - Model size, language, file format, translation flag
- `vad` - Threshold, min/max speech duration, padding
- `diarization` - Device, number of speakers, HuggingFace token
- `bgm_separation` - UVR model size, device, segment size
- `translation` - DeepL API key, NLLB model size, languages

**translation.yaml** - UI localization strings for 14 languages:
- English, Korean, Chinese, Japanese, Turkish, Arabic, French, German, Spanish, Russian, Italian, Portuguese, Polish, Ukrainian

Configuration is loaded in `App.__init__()`:
```python
self.i18n = load_yaml(I18N_YAML_PATH)
self.default_params = load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)
```

Sources: [app.py:44-45](), [README.md:135-136]()

## Deployment Options

**Available Deployment Methods:**

| Method | Entry Point | Requirements | Use Case |
|--------|-------------|--------------|----------|
| Local | `install.sh`/`install.bat`<br/>`start-webui.sh`/`start-webui.bat` | Python 3.10-3.12, FFmpeg, CUDA | Development, personal use |
| Docker | `docker-compose.yaml` | Docker Desktop | Production, isolated environment |
| Colab | `notebook/whisper-webui.ipynb` | Google Account | No local installation |
| Pinokio | Pinokio GUI | Pinokio Software | User-friendly installation |

**Command-line Arguments:**
The application accepts various CLI arguments defined in [app.py:333-369](). Key arguments include:
- `--whisper_type` - Select Whisper implementation
- `--share` - Enable Gradio public URL
- `--server_name` / `--server_port` - Configure server
- `--colab` - Enable Colab-specific features
- `--api_open` - Enable REST API endpoints

**Model Storage Directories:**
All models are cached in the `models/` directory with subdirectories:
- `models/Whisper/` - OpenAI Whisper models
- `models/faster-whisper/` - Faster Whisper models
- `models/insanely-fast-whisper/` - Insanely Fast Whisper models
- `models/diarization/` - Pyannote diarization models
- `models/nllb/` - NLLB translation models
- `models/uvr/` - UVR BGM separation models

Sources: [README.md:39-100](), [app.py:333-369](), [app.py:7-9]()

## Conclusion

Whisper-WebUI provides a comprehensive, user-friendly interface for utilizing OpenAI's Whisper model with enhanced features. Its modular architecture allows for flexible deployment options and a customizable transcription pipeline to suit various use cases, from simple transcription to complex audio processing with multiple pre- and post-processing steps.

The core `App` class in [app.py:24-323]() serves as the central orchestrator for the entire application, connecting the Gradio interface with the underlying transcription, translation, and audio processing components.

---

# Page: Installation & Deployment

# Installation Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebook/whisper-webui.ipynb](notebook/whisper-webui.ipynb)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed information on the various methods to install and run Whisper-WebUI. Whisper-WebUI is a Gradio-based browser interface for OpenAI's Whisper automatic speech recognition (ASR) model, offering enhanced features like background music separation, voice activity detection, speaker diarization, and translation capabilities.

## Available Installation Methods

Whisper-WebUI supports multiple installation methods to accommodate different user environments and requirements:

```mermaid
flowchart TD
    subgraph "Installation Options"
        direction TB
        A["Local Installation"] --> A1["Script-based Setup"]
        A --> A2["Manual Setup"]
        B["Docker Container"] --> B1["docker-compose"]
        B --> B2["Manual Docker Build"]
        C["Google Colab"] --> C1["Online Notebook"]
        D["Pinokio"] --> D1["App Store Installation"]
    end

    subgraph "Key Components Installed"
        direction TB
        P1["Python Environment"]
        P2["Whisper Models"]
        P3["FFmpeg"]
        P4["Additional Dependencies"]
    end

    A --> P1
    A --> P2
    A --> P3
    A --> P4
    B --> P1
    B --> P2
    B --> P3
    B --> P4
    C --> P1
    C --> P2
    C --> P4
    D --> P1
    D --> P2
    D --> P3
    D --> P4
```

Sources: [README.md:39-100]()

## Prerequisites

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Operating System | Windows, macOS, Linux | Docker: Any OS with Docker support<br/>Colab: Any OS with web browser |
| Git | Latest version | For cloning repository |
| Python | 3.10 - 3.12 | Version 3.10-3.12 recommended |
| FFmpeg | Latest version | Required for audio processing<br/>Must be in system PATH |
| CUDA Toolkit | 12.6 or 12.8 (NVIDIA GPU) | Default: CUDA 12.6<br/>Intel GPU: Use XPU variant |
| RAM | 8GB minimum | 16GB+ recommended for large models |
| GPU VRAM | 4GB+ | Optional but recommended<br/>CPU-only mode supported |
| Storage | 10GB+ free space | For models and application files |
| Network | Internet connection | For model downloads, YouTube processing |

The `requirements.txt` file specifies PyTorch with CUDA 12.6 by default via the `--extra-index-url` parameter. Users with different hardware must modify this line to match their device configuration.

Sources: [README.md:76-90](), [requirements.txt:1-11]()
</thinking>

### PyTorch Configuration

The application uses PyTorch with device-specific configurations defined in `requirements.txt`:

```
--extra-index-url https://download.pytorch.org/whl/cu126
```

**Supported Configurations:**

| Device Type | CUDA/XPU Version | Index URL |
|-------------|------------------|-----------|
| NVIDIA GPU | CUDA 12.6 | `https://download.pytorch.org/whl/cu126` |
| NVIDIA GPU | CUDA 12.8 | `https://download.pytorch.org/whl/cu128` |
| Intel GPU | XPU | `https://download.pytorch.org/whl/xpu` |

Users must edit line 1 of `requirements.txt` to match their hardware configuration before installation.

Sources: [README.md:78-81](), [requirements.txt:1-11]()

## Local Installation

### Installation Process Overview

```mermaid
flowchart TD
    Clone["git clone repository"] --> EditReq["Edit requirements.txt<br/>--extra-index-url"]
    EditReq --> InstallScript["Run install.bat/sh"]
    InstallScript --> CreateVenv["Create venv/ directory"]
    CreateVenv --> InstallDeps["pip install -r requirements.txt"]
    InstallDeps --> StartScript["Run start-webui.bat/sh"]
    StartScript --> ActivateVenv["Activate venv"]
    ActivateVenv --> LaunchApp["python app.py"]
    LaunchApp --> WebUI["Access http://localhost:7860"]
    
    subgraph "Dependencies Installed"
        Torch["torch, torchaudio"]
        Whisper["faster-whisper==1.1.1<br/>jhj0517-whisper"]
        Gradio["gradio==5.29.0<br/>gradio-i18n==0.3.1"]
        Audio["pyannote.audio==3.3.2<br/>ultimatevocalremover_api"]
        Other["transformers, pytubefix<br/>ruamel.yaml, pyrubberband"]
    end
    
    InstallDeps -.installs.-> Torch
    InstallDeps -.installs.-> Whisper
    InstallDeps -.installs.-> Gradio
    InstallDeps -.installs.-> Audio
    InstallDeps -.installs.-> Other
```

### Script-based Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/jhj0517/Whisper-WebUI.git
   cd Whisper-WebUI
   ```

2. **Configure PyTorch for your device** by editing `requirements.txt` line 1:
   ```bash
   # Edit --extra-index-url to match your CUDA version or device type
   ```

3. Run the installation script:
   - **Windows**: `install.bat`
   - **Linux/macOS**: `install.sh`
   
   The script creates a `venv/` directory and installs all dependencies from `requirements.txt`.

4. Start the application:
   - **Windows**: `start-webui.bat`
   - **Linux/macOS**: `start-webui.sh`
   
   The script activates the virtual environment and executes `python app.py`.

5. Access the web interface at `http://localhost:7860`

Sources: [README.md:91-100](), [requirements.txt:1-25]()

### Command-Line Arguments

The `app.py` entry point accepts various command-line arguments for configuration:

```bash
python app.py --server_name 0.0.0.0 --server_port 8000 --whisper_type faster-whisper
```

**Server Configuration:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--server_name` | str | None | Host interface to bind (e.g., `0.0.0.0` for all interfaces) |
| `--server_port` | int | 7860 | Port number for the web server |
| `--username` | str | None | Basic authentication username |
| `--password` | str | None | Basic authentication password |
| `--share` | flag | False | Create Gradio public shareable URL |
| `--theme` | str | None | Gradio theme name |

**Model Directories:**

| Argument | Description | Default Path |
|----------|-------------|--------------|
| `--whisper_model_dir` | OpenAI Whisper models | `models/Whisper/` |
| `--faster_whisper_model_dir` | Faster-Whisper models | `models/faster-whisper/` |
| `--insanely_fast_whisper_model_dir` | Insanely-Fast-Whisper models | `models/insanely-fast-whisper/` |
| `--diarization_model_dir` | Diarization models | `models/diarization/` |
| `--nllb_model_dir` | NLLB translation models | `models/nllb/` |
| `--uvr_model_dir` | UVR BGM separation models | `models/uvr/` |

**Implementation Selection:**

| Argument | Values | Default |
|----------|--------|---------|
| `--whisper_type` | `whisper`, `faster-whisper`, `insanely-fast-whisper` | `faster-whisper` |

**Special Modes:**

| Argument | Description |
|----------|-------------|
| `--colab` | Enable Google Colab mode (disables share for tunnel stability) |
| `--api_open` | Open the backend REST API at `/backend` |
| `--allowed_path` | List of allowed file paths for Colab file access |

Sources: [README.md:100](), [README.md:111-112]()

## Docker Installation

### Docker Container Architecture

```mermaid
flowchart TB
    subgraph "Build Process"
        Dockerfile["Dockerfile"] --> Build["docker compose build"]
        Compose["docker-compose.yaml"] --> Build
        Build --> Image["whisper-webui:latest<br/>~7GB image"]
    end
    
    subgraph "Container Runtime"
        Image --> Container["Running Container"]
        Container --> App["python app.py --share"]
        Container --> Volumes["Volume Mounts"]
    end
    
    subgraph "Volume Mounts"
        Models["./models<br/>→ /app/models"]
        Outputs["./outputs<br/>→ /app/outputs"]
    end
    
    subgraph "Excluded Files (.dockerignore)"
        Exclude1["venv/"]
        Exclude2["__pycache__/"]
        Exclude3["outputs/ (build-time)"]
        Exclude4["models/ (build-time)"]
        Exclude5[".git, .github"]
    end
    
    Volumes -.-> Models
    Volumes -.-> Outputs
    Dockerfile -.excludes.-> Exclude1
    Dockerfile -.excludes.-> Exclude2
```

### Installation Steps

1. Install and launch [Docker Desktop](https://www.docker.com/products/docker-desktop/)

2. Clone the repository:
   ```bash
   git clone https://github.com/jhj0517/Whisper-WebUI.git
   cd Whisper-WebUI
   ```

3. Build the Docker image (~7GB):
   ```bash
   docker compose build
   ```

4. Run the container:
   ```bash
   docker compose up
   ```

5. Access the WebUI at `http://localhost:7860`

### Volume Persistence

The `docker-compose.yaml` defines two volume mounts for data persistence:

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `./models` | `/app/models` | Whisper models, diarization models, UVR models |
| `./outputs` | `/app/outputs` | Generated subtitles, translations, separated audio |

Models downloaded during runtime persist across container restarts. The `.dockerignore` file excludes `venv/`, `__pycache__/`, `.git`, and `.github` directories from the build context to reduce image size.

### Docker CI/CD

The repository includes automated Docker image publishing via GitHub Actions. Two images are maintained:

| Image | Purpose | Build Trigger |
|-------|---------|---------------|
| `whisper-webui` | Main application | Push to master (minor version)<br/>Release creation (major version) |
| `whisper-webui-backend` | REST API backend | Push to master (minor version)<br/>Release creation (major version) |

Versioning follows the pattern:
- **Major releases**: `vX.Y.Z` (triggered by GitHub release)
- **Minor releases**: `vX.Y.Z-<short-hash>` (triggered by push to master)

Sources: [README.md:49-73](), [.dockerignore:1-11](), [.github/workflows/publish-docker.yml:1-93]()

## Google Colab Installation

### Colab Notebook Architecture

```mermaid
flowchart TD
    OpenNotebook["Open whisper-webui.ipynb<br/>in Google Colab"] --> CheckGPU["Cell 1: nvidia-smi<br/>(Optional GPU Check)"]
    CheckGPU --> InstallCell["Cell 2: Installation"]
    
    subgraph "Installation Cell Commands"
        Clone["git clone Whisper-WebUI"]
        PipWhisper["pip install jhj0517-whisper"]
        PipFaster["pip install faster-whisper==1.1.1"]
        PipGradio["pip install gradio==5.29.0<br/>gradio-i18n==0.3.1"]
        PipPyannote["pip install pyannote.audio==3.3.1"]
        PipUVR["pip install ultimatevocalremover_api"]
    end
    
    InstallCell --> Clone
    Clone --> PipWhisper
    PipWhisper --> PipFaster
    PipFaster --> PipGradio
    PipGradio --> PipPyannote
    PipPyannote --> PipUVR
    
    PipUVR --> MountCell["Cell 3: Mount Google Drive<br/>(Optional)"]
    
    subgraph "Drive Mount Operations"
        Mount["drive.mount('/content/drive')"]
        Symlink["Symlink outputs/ to Drive<br/>OUTPUT_DIRECTORY_PATH"]
    end
    
    MountCell --> Mount
    Mount --> Symlink
    
    Symlink --> ConfigCell["Cell 4: Configure Arguments<br/>(Optional)"]
    
    subgraph "Configurable Arguments"
        Username["USERNAME"]
        Password["PASSWORD"]
        WhisperType["WHISPER_TYPE"]
        Theme["THEME"]
    end
    
    ConfigCell --> Username
    ConfigCell --> Password
    ConfigCell --> WhisperType
    ConfigCell --> Theme
    
    Username --> RunCell["Cell 5: Run Application"]
    Password --> RunCell
    WhisperType --> RunCell
    Theme --> RunCell
    
    RunCell --> AppCommand["python app.py --share --colab<br/>--allowed_path [outputs]"]
    AppCommand --> PublicURL["Access Public Gradio URL"]
```

### Installation Steps

1. **Open the notebook**: Navigate to [whisper-webui.ipynb](https://colab.research.google.com/github/jhj0517/Whisper-WebUI/blob/master/notebook/whisper-webui.ipynb)

2. **Check GPU** (Optional): Run the first cell to verify GPU availability:
   ```python
   !nvidia-smi
   ```

3. **Install dependencies**: Execute the installation cell which:
   - Clones the repository: `git clone https://github.com/jhj0517/Whisper-WebUI.git`
   - Changes directory: `%cd Whisper-WebUI`
   - Installs dependencies via pip

4. **Mount Google Drive** (Optional): Execute the Drive mount cell to:
   - Mount Drive at `/content/drive`
   - Create output directory: `/content/drive/MyDrive/Whisper-WebUI/outputs`
   - Symlink local outputs to Drive: `/content/Whisper-WebUI/outputs` → Drive path
   
   This reduces upload time for large input files and persists outputs across sessions.

5. **Configure arguments** (Optional): Set variables in the configuration cell:
   ```python
   USERNAME = ''  # Basic auth username
   PASSWORD = ''  # Basic auth password
   WHISPER_TYPE = 'faster-whisper'  # whisper, faster-whisper, insanely_fast_whisper
   THEME = ''  # Gradio theme name
   ```

6. **Run the application**: Execute the final cell:
   ```python
   !python app.py --share --colab --allowed_path "['/content/Whisper-WebUI/outputs']"
   ```
   
   Arguments used:
   - `--share`: Creates public Gradio URL
   - `--colab`: Enables Colab mode (disables share flag for tunnel stability)
   - `--allowed_path`: Restricts file access to specified directories

7. **Access the interface**: Click the public Gradio URL in the cell output

### Colab-Specific Considerations

| Aspect | Details |
|--------|---------|
| Runtime | Free T4 GPU runtime with session limits |
| Storage | Ephemeral; use Drive mount for persistence |
| File Upload | Direct UI upload slow; use Drive mount for large files |
| Output Path | Symlinked to Drive for cross-session access |
| Connectivity | Public URL expires when runtime stops |

Sources: [README.md:8-9](), [notebook/whisper-webui.ipynb:25-152]()

## Pinokio Installation

Pinokio provides a GUI-based installation without manual configuration:

```mermaid
flowchart LR
    Install["Install Pinokio<br/>Desktop Software"] --> Launch["Launch Pinokio"]
    Launch --> Search["Search 'Whisper-WebUI'<br/>in App Store"]
    Search --> InstallApp["Click Install"]
    InstallApp --> AutoSetup["Automatic Setup:<br/>- Clone repository<br/>- Create venv<br/>- Install dependencies"]
    AutoSetup --> StartApp["Click Start"]
    StartApp --> Access["Access localhost:7860"]
```

### Installation Steps

1. Download and install [Pinokio](https://program.pinokio.computer/#/?id=install) for your operating system
2. Launch Pinokio software
3. Search for "Whisper-WebUI" in the Pinokio app store
4. Click "Install" to begin automatic setup
5. Click "Start Whisper-WebUI" after installation completes
6. Access the interface at `http://localhost:7860`

Pinokio handles Python environment setup, dependency installation, and model directory creation automatically.

Sources: [README.md:41-47]()

## Model Storage Structure

The application organizes models in separate directories by implementation and purpose:

```mermaid
flowchart TB
    Root["models/ (root directory)"]
    
    Root --> Whisper["Whisper/<br/>OpenAI whisper models"]
    Root --> Faster["faster-whisper/<br/>Faster-whisper models"]
    Root --> Insane["insanely-fast-whisper/<br/>Insanely-fast-whisper models"]
    Root --> Diar["diarization/<br/>pyannote models"]
    Root --> NLLB["nllb/<br/>NLLB translation models"]
    Root --> UVR["uvr/<br/>UVR BGM separation models"]
    
    Whisper --> WhisperModels["Model files:<br/>- .pt files<br/>- config.json"]
    Faster --> FasterModels["Model files:<br/>- model.bin<br/>- config.json<br/>- vocabulary files"]
    Insane --> InsaneModels["Model files:<br/>- Compatible formats"]
    Diar --> DiarModels["pyannote models:<br/>Requires HF token"]
    NLLB --> NLLBModels["facebook/nllb variants:<br/>- 600M<br/>- 1.3B<br/>- 3.3B"]
    UVR --> UVRModels["UVR model files:<br/>- .pth files"]
```

### Model Directory Configuration

Each model directory can be customized via command-line arguments:

| Model Type | Default Directory | CLI Argument |
|------------|-------------------|--------------|
| OpenAI Whisper | `models/Whisper/` | `--whisper_model_dir` |
| Faster-Whisper | `models/faster-whisper/` | `--faster_whisper_model_dir` |
| Insanely-Fast-Whisper | `models/insanely-fast-whisper/` | `--insanely_fast_whisper_model_dir` |
| Diarization | `models/diarization/` | `--diarization_model_dir` |
| NLLB Translation | `models/nllb/` | `--nllb_model_dir` |
| UVR BGM Separation | `models/uvr/` | `--uvr_model_dir` |

### Using Custom Models

**Method 1: Manual Placement**

Place model files in the appropriate directory structure. The application automatically detects and loads models from these directories.

**Method 2: Hugging Face Model ID**

Enter a Hugging Face repository ID in the UI model dropdown (e.g., `deepdml/faster-whisper-large-v3-turbo-ct2`). The application automatically downloads the model to the corresponding directory.

**Method 3: Command-Line Override**

```bash
python app.py --faster_whisper_model_dir /path/to/custom/models
```

Sources: [README.md:112-118]()

## Installation Method Comparison

| Method | Pros | Cons | Best For | Resource Usage |
|--------|------|------|----------|----------------|
| **Local Installation** | - Full control<br/>- No container overhead<br/>- Direct file access<br/>- Custom configurations | - Manual dependency setup<br/>- Python/FFmpeg required<br/>- Platform-specific issues | - Regular users<br/>- Development<br/>- Fine-tuning workflows | Disk: ~3GB<br/>Setup: 10-15 min |
| **Docker** | - Isolated environment<br/>- Reproducible builds<br/>- No Python setup<br/>- Cross-platform | - Container overhead<br/>- 7GB image size<br/>- Volume management | - Production deployment<br/>- Server hosting<br/>- CI/CD pipelines | Disk: ~7GB<br/>Setup: 15-20 min |
| **Google Colab** | - Free GPU access<br/>- No local setup<br/>- T4 GPU runtime<br/>- Zero maintenance | - Session time limits<br/>- Ephemeral storage<br/>- Public URL dependency<br/>- Requires Google account | - No GPU available<br/>- Testing/demos<br/>- Occasional use | Disk: 0GB local<br/>Setup: 5-10 min |
| **Pinokio** | - GUI installation<br/>- One-click setup<br/>- Automatic updates<br/>- No CLI required | - Less configuration<br/>- Pinokio dependency | - Complete beginners<br/>- Non-technical users<br/>- Quick evaluation | Disk: ~3GB<br/>Setup: 5 min |

### Decision Flowchart

```mermaid
flowchart TD
    Start["Which installation<br/>method to use?"]
    
    Start --> Q1{"Have GPU<br/>locally?"}
    Q1 -->|No| Q2{"Need regular<br/>access?"}
    Q1 -->|Yes| Q3{"Comfortable with<br/>command line?"}
    
    Q2 -->|No| Colab["Google Colab<br/>Free GPU, ephemeral"]
    Q2 -->|Yes| Q4{"Technical<br/>background?"}
    
    Q3 -->|No| Pinokio["Pinokio<br/>GUI-based"]
    Q3 -->|Yes| Q5{"Need isolated<br/>environment?"}
    
    Q4 -->|No| Pinokio
    Q4 -->|Yes| Colab
    
    Q5 -->|Yes| Docker["Docker<br/>Containerized"]
    Q5 -->|No| Local["Local Installation<br/>Script-based"]
```

Sources: [README.md:39-100]()

## Special Considerations

### GPU Support

For optimal performance with GPU:
- Ensure CUDA is properly installed for NVIDIA GPUs
- Edit the `--extra-index-url` in `requirements.txt` to match your device and CUDA version
- For non-NVIDIA GPUs, appropriate modifications to the requirements are needed

Sources: [README.md:79-81]()

### VRAM Usage

Different Whisper implementations have different VRAM requirements:

| Implementation | Precision | Beam size | Time | Max GPU Memory | Max CPU Memory |
|----------------|-----------|-----------|------|---------------|---------------|
| openai/whisper | fp16 | 5 | 4m30s | 11325MB | 9439MB |
| faster-whisper | fp16 | 5 | 54s | 4755MB | 3244MB |

Using faster-whisper (the default) significantly reduces memory requirements.

Sources: [README.md:102-112]()

### Backend API Mode

For headless operation or integration with other systems, Whisper-WebUI can be run as a REST API:
- See the `/backend` directory for the REST API implementation
- Refer to [Backend API](#7) for detailed documentation

Sources: [README.md:120-121]()

---

# Page: Core Application Architecture

# Core Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [modules/utils/constants.py](modules/utils/constants.py)
- [modules/whisper/base_transcription_pipeline.py](modules/whisper/base_transcription_pipeline.py)
- [modules/whisper/data_classes.py](modules/whisper/data_classes.py)

</details>



The `app.py` module serves as the main orchestrator of the Whisper-WebUI system, implementing the `App` class that initializes, configures, and coordinates all major subsystems. It creates a cohesive integration layer between the Gradio web interface and backend processing modules for transcription, translation, and audio processing.

For details about the Gradio UI components and layout specifically, see [Gradio Web Interface](#2.1). For configuration file structure, see [Configuration System](#2.2).
</thinking>

Sources: [app.py:1-23]()

## Architecture Overview

The `App` class in [app.py:24-331]() serves as the primary orchestration point. Its responsibilities include:

1. **Component Initialization**: Creates instances of `WhisperFactory`, `NLLBInference`, `DeepLAPI`, and `MusicSeparator`
2. **Configuration Management**: Loads `default_parameters.yaml` and `translation.yaml` configuration files
3. **UI Construction**: Builds the `gr.Blocks` Gradio interface with five functional tabs
4. **Request Routing**: Connects UI events to backend processing methods
5. **Resource Coordination**: Manages shared resources like model directories and output paths

### Component Integration Architecture

```mermaid
graph TB
    subgraph "app.py:App Class"
        AppInit["App.__init__()"]
        AppLaunch["App.launch()"]
        CreateInputs["App.create_pipeline_inputs()"]
    end
    
    subgraph "Component Instances"
        WhisperInf["self.whisper_inf<br/>BaseTranscriptionPipeline"]
        NLLBInf["self.nllb_inf<br/>NLLBInference"]
        DeepLInf["self.deepl_api<br/>DeepLAPI"]
        GradioApp["self.app<br/>gr.Blocks"]
    end
    
    subgraph "Configuration Sources"
        DefaultParams["default_parameters.yaml"]
        I18N["translation.yaml"]
        CLIArgs["argparse arguments"]
    end
    
    subgraph "Backend Services"
        WhisperFactory["WhisperFactory.create_whisper_inference()"]
        Pipeline["BaseTranscriptionPipeline<br/>implementations"]
        MusicSep["MusicSeparator"]
        Diarizer["Diarizer"]
        VAD["SileroVAD"]
    end
    
    CLIArgs --> AppInit
    DefaultParams --> AppInit
    I18N --> AppInit
    
    AppInit --> WhisperFactory
    WhisperFactory --> WhisperInf
    WhisperInf --> Pipeline
    WhisperInf --> MusicSep
    WhisperInf --> Diarizer
    WhisperInf --> VAD
    
    AppInit --> NLLBInf
    AppInit --> DeepLInf
    AppInit --> GradioApp
    
    AppLaunch --> CreateInputs
    CreateInputs --> GradioApp
```

Sources: [app.py:24-47](), [app.py:49-96](), [app.py:98-322]()

## App Class Initialization

The `App.__init__()` method [app.py:25-47]() performs the following initialization sequence:

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as "__main__"
    participant App as "App.__init__()"
    participant Factory as "WhisperFactory"
    participant YAML as "load_yaml()"
    
    Main->>App: App(args)
    
    App->>App: Create gr.Blocks(theme, delete_cache)
    Note over App: self.app = gr.Blocks()
    
    App->>Factory: create_whisper_inference(whisper_type,<br/>model_dirs, output_dir)
    Note over Factory: Returns FasterWhisperInference,<br/>WhisperInference, or<br/>InsanelyFastWhisperInference
    Factory-->>App: self.whisper_inf
    
    App->>App: Create NLLBInference(model_dir,<br/>output_dir/translations)
    Note over App: self.nllb_inf
    
    App->>App: Create DeepLAPI(output_dir/translations)
    Note over App: self.deepl_api
    
    App->>YAML: load_yaml(I18N_YAML_PATH)
    YAML-->>App: self.i18n
    
    App->>YAML: load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)
    YAML-->>App: self.default_params
    
    App->>App: Log device and implementation info
    
    App-->>Main: App instance ready
```

Sources: [app.py:25-47]()

### Component Instances Created

The initialization creates four primary component instances stored as instance variables:

| Instance Variable | Type | Purpose | Output Directory |
|-------------------|------|---------|------------------|
| `self.whisper_inf` | `BaseTranscriptionPipeline` | Transcription pipeline (selected by `WhisperFactory`) | `args.output_dir` |
| `self.nllb_inf` | `NLLBInference` | Local NLLB model translation | `args.output_dir/translations` |
| `self.deepl_api` | `DeepLAPI` | DeepL API translation | `args.output_dir/translations` |
| `self.app` | `gr.Blocks` | Gradio interface container | N/A |

Sources: [app.py:28-43]()

### WhisperFactory Integration

The `WhisperFactory.create_whisper_inference()` call [app.py:29-36]() determines which transcription implementation to instantiate based on the `args.whisper_type` parameter:

```python
self.whisper_inf = WhisperFactory.create_whisper_inference(
    whisper_type=self.args.whisper_type,
    whisper_model_dir=self.args.whisper_model_dir,
    faster_whisper_model_dir=self.args.faster_whisper_model_dir,
    insanely_fast_whisper_model_dir=self.args.insanely_fast_whisper_model_dir,
    uvr_model_dir=self.args.uvr_model_dir,
    output_dir=self.args.output_dir,
)
```

The returned `whisper_inf` object provides a unified `BaseTranscriptionPipeline` interface, regardless of the underlying implementation. This abstraction allows the `App` class to work with any Whisper variant without implementation-specific code.

The `whisper_inf` instance contains embedded instances of:
- `MusicSeparator` (accessible via `self.whisper_inf.music_separator`)
- `Diarizer` (accessible via `self.whisper_inf.diarizer`)
- `SileroVAD` (accessible via `self.whisper_inf.vad`)

Sources: [app.py:29-36](), [modules/whisper/base_transcription_pipeline.py:32-50]()

## App Class Structure

The `App` class exposes three primary methods for external interaction:

```mermaid
classDiagram
    class App {
        -args: argparse.Namespace
        -app: gr.Blocks
        -whisper_inf: BaseTranscriptionPipeline
        -nllb_inf: NLLBInference
        -deepl_api: DeepLAPI
        -i18n: dict
        -default_params: dict
        
        +__init__(args)
        +create_pipeline_inputs() tuple
        +launch() void
        +open_folder(folder_path) void
    }
    
    class WhisperFactory {
        <<static>>
        +create_whisper_inference(whisper_type, ...) BaseTranscriptionPipeline
    }
    
    class BaseTranscriptionPipeline {
        <<abstract>>
        +music_separator: MusicSeparator
        +diarizer: Diarizer
        +vad: SileroVAD
        +transcribe_file(...) tuple
        +transcribe_youtube(...) tuple
        +transcribe_mic(...) tuple
    }
    
    class NLLBInference {
        +translate_file(...) tuple
    }
    
    class DeepLAPI {
        +translate_deepl(...) tuple
    }
    
    class MusicSeparator {
        +separate_files(...) tuple
        +available_models: list
        +available_devices: list
    }
    
    App ..> WhisperFactory: uses
    App --> BaseTranscriptionPipeline: whisper_inf
    App --> NLLBInference: nllb_inf
    App --> DeepLAPI: deepl_api
    BaseTranscriptionPipeline --> MusicSeparator: contains
```

Sources: [app.py:24-331]()

### Method Responsibilities

| Method | Purpose | Called By |
|--------|---------|-----------|
| `__init__(args)` | Initialize all components and load configurations | Main script [app.py:372]() |
| `create_pipeline_inputs()` | Generate Gradio UI components for transcription parameters | `launch()` method for each tab [app.py:131,158,181]() |
| `launch()` | Construct complete Gradio interface and start server | Main script [app.py:373]() |
| `open_folder(folder_path)` | Open output directory in system file explorer | UI button click events [app.py:146,174,195]() |

Sources: [app.py:24-331]()

## Pipeline Input Configuration

The `create_pipeline_inputs()` method [app.py:49-96]() generates Gradio UI components for transcription pipeline configuration. This method is called three times during `launch()` - once for each transcription tab (File, YouTube, Mic).

### Component Generation Flow

```mermaid
flowchart TD
    Start["create_pipeline_inputs()"]
    
    Start --> LoadDefaults["Load from self.default_params"]
    
    LoadDefaults --> BasicInputs["Create Basic Inputs<br/>dd_model, dd_lang, dd_file_format<br/>cb_translate, cb_timestamp"]
    
    BasicInputs --> WhisperAccordion["Advanced Parameters Accordion"]
    WhisperAccordion --> WhisperInputs["WhisperParams.to_gradio_inputs()<br/>Returns list of gr components"]
    
    BasicInputs --> BGMAccordion["Background Music Remover Accordion"]
    BGMAccordion --> BGMInputs["BGMSeparationParams.to_gradio_input()<br/>Uses self.whisper_inf.music_separator"]
    
    BasicInputs --> VADAccordion["Voice Detection Filter Accordion"]
    VADAccordion --> VADInputs["VadParams.to_gradio_inputs()"]
    
    BasicInputs --> DiarAccordion["Diarization Accordion"]
    DiarAccordion --> DiarInputs["DiarizationParams.to_gradio_inputs()<br/>Uses self.whisper_inf.diarizer"]
    
    WhisperInputs --> Combine["Combine into pipeline_inputs list"]
    BGMInputs --> Combine
    VADInputs --> Combine
    DiarInputs --> Combine
    
    Combine --> Return["Return tuple:<br/>(pipeline_inputs, dd_file_format, cb_timestamp)"]
```

Sources: [app.py:49-96]()

### Parameter Data Classes

The method delegates to static `to_gradio_inputs()` methods on parameter data classes defined in [modules/whisper/data_classes.py]():

| Data Class | Method | Lines | UI Components Generated |
|------------|--------|-------|------------------------|
| `WhisperParams` | `to_gradio_inputs()` | [modules/whisper/data_classes.py:363-577]() | 30+ parameters including beam_size, temperature, word_timestamps |
| `VadParams` | `to_gradio_inputs()` | [modules/whisper/data_classes.py:118-152]() | 6 parameters for Silero VAD configuration |
| `DiarizationParams` | `to_gradio_inputs()` | [modules/whisper/data_classes.py:168-192]() | 4 parameters including HF token and device selection |
| `BGMSeparationParams` | `to_gradio_input()` | [modules/whisper/data_classes.py:217-255]() | 6 parameters for UVR model configuration |

The `create_pipeline_inputs()` method accesses properties of initialized components to populate dropdown choices:

```python
# Example: BGM model choices from initialized MusicSeparator
available_models=self.whisper_inf.music_separator.available_models
# Example: Diarization device from initialized Diarizer
device=self.whisper_inf.diarizer.device
```

Sources: [app.py:56-88](), [modules/whisper/data_classes.py:71-255]()

## UI Event Binding

The `launch()` method [app.py:98-322]() constructs the Gradio interface and binds UI events to backend processing methods. Each tab follows a consistent pattern of input collection, processing invocation, and output display.

### Event Binding Pattern

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "gr.Button / gr.Textbox"
    participant EventHandler as ".click() / .change()"
    participant BackendMethod as "self.whisper_inf.transcribe_*()<br/>or self.nllb_inf.translate_file()<br/>or self.music_separator.separate_files()"
    participant Output as "gr.Textbox / gr.Files"
    
    User->>GradioUI: Interact with component
    GradioUI->>EventHandler: Trigger event
    EventHandler->>BackendMethod: Call with inputs
    Note over BackendMethod: Process request with<br/>progress updates
    BackendMethod-->>Output: Return (result_str, file_paths)
    Output-->>User: Display results and download links
```

Sources: [app.py:143-146](), [app.py:169-173](), [app.py:192-194]()

### Tab-Specific Bindings

Each of the five tabs binds UI buttons to specific backend methods:

#### File Tab
```python
btn_run.click(
    fn=self.whisper_inf.transcribe_file,
    inputs=[input_file, tb_input_folder, cb_include_subdirectory, 
            cb_save_same_dir, dd_file_format, cb_timestamp] + pipeline_params,
    outputs=[tb_indicator, files_subtitles]
)
```
Sources: [app.py:143-145]()

#### YouTube Tab
```python
btn_run.click(
    fn=self.whisper_inf.transcribe_youtube,
    inputs=[tb_youtubelink, dd_file_format, cb_timestamp] + pipeline_params,
    outputs=[tb_indicator, files_subtitles]
)
tb_youtubelink.change(
    get_ytmetas,
    inputs=[tb_youtubelink],
    outputs=[img_thumbnail, tb_title, tb_description]
)
```
Sources: [app.py:169-173]()

#### Microphone Tab
```python
btn_run.click(
    fn=self.whisper_inf.transcribe_mic,
    inputs=[mic_input, dd_file_format, cb_timestamp] + pipeline_params,
    outputs=[tb_indicator, files_subtitles]
)
```
Sources: [app.py:192-194]()

#### Translation Tab (DeepL)
```python
btn_run.click(
    fn=self.deepl_api.translate_deepl,
    inputs=[tb_api_key, file_subs, dd_source_lang, dd_target_lang,
            cb_is_pro, cb_timestamp],
    outputs=[tb_indicator, files_subtitles]
)
```
Sources: [app.py:226-229]()

#### Translation Tab (NLLB)
```python
btn_run.click(
    fn=self.nllb_inf.translate_file,
    inputs=[file_subs, dd_model_size, dd_source_lang, dd_target_lang,
            nb_max_length, cb_timestamp],
    outputs=[tb_indicator, files_subtitles]
)
```
Sources: [app.py:262-265]()

#### BGM Separation Tab
```python
btn_run.click(
    fn=self.whisper_inf.music_separator.separate_files,
    inputs=[files_audio, dd_uvr_model_size, dd_uvr_device, 
            nb_uvr_segment_size, cb_uvr_save_file],
    outputs=[ad_instrumental, ad_vocals]
)
```
Sources: [app.py:291-294]()

Note that all transcription methods receive `pipeline_params`, which is the list of Gradio components returned by `create_pipeline_inputs()`. These are automatically converted to a `TranscriptionPipelineParams` object by the backend using `TranscriptionPipelineParams.from_list()`.

Sources: [app.py:143-294](), [modules/whisper/data_classes.py:608-629]()

## Command-Line Configuration

The application uses `argparse` to define command-line arguments [app.py:333-369](). These arguments control application behavior, server configuration, and resource locations.

### Argument Categories

| Category | Arguments | Purpose |
|----------|-----------|---------|
| **Implementation** | `--whisper_type` | Select Whisper implementation: `whisper`, `faster-whisper`, `insanely_fast_whisper` |
| **Gradio Server** | `--server_name`, `--server_port`, `--root_path`, `--share`, `--inbrowser` | Configure web server hosting |
| **Authentication** | `--username`, `--password` | Enable HTTP basic authentication |
| **SSL** | `--ssl_verify`, `--ssl_keyfile`, `--ssl_keyfile_password`, `--ssl_certfile` | Configure HTTPS encryption |
| **Model Directories** | `--whisper_model_dir`, `--faster_whisper_model_dir`, `--insanely_fast_whisper_model_dir`, `--diarization_model_dir`, `--nllb_model_dir`, `--uvr_model_dir` | Specify model storage locations |
| **Output** | `--output_dir` | Set directory for generated subtitle files |
| **Special Modes** | `--colab`, `--api_open`, `--allowed_paths` | Enable Colab-specific features, REST API, and file access controls |
| **UI** | `--theme` | Set Gradio theme |

### Server Launch Configuration

The `launch()` method passes these arguments to `gr.Blocks.launch()` [app.py:308-322]():

```python
self.app.queue(
    api_open=args.api_open
).launch(
    share=args.share,
    server_name=args.server_name,
    server_port=args.server_port,
    auth=(args.username, args.password) if args.username and args.password else None,
    root_path=args.root_path,
    inbrowser=args.inbrowser,
    ssl_verify=args.ssl_verify,
    ssl_keyfile=args.ssl_keyfile,
    ssl_keyfile_password=args.ssl_keyfile_password,
    ssl_certfile=args.ssl_certfile,
    allowed_paths=eval(args.allowed_paths) if args.allowed_paths else None
)
```

Sources: [app.py:308-322](), [app.py:333-369]()

## Application Startup Sequence

The main entry point [app.py:371-373]() follows a simple initialization and launch pattern:

```python
if __name__ == "__main__":
    app = App(args=_args)
    app.launch()
```

### Complete Startup Flow

```mermaid
flowchart TD
    Start["python app.py"] --> ParseArgs["argparse.parse_args()<br/>Creates _args namespace"]
    
    ParseArgs --> CreateApp["App(args=_args)"]
    
    subgraph "App.__init__()"
        Init1["Create gr.Blocks with theme, delete_cache"]
        Init2["WhisperFactory.create_whisper_inference()<br/>Returns BaseTranscriptionPipeline"]
        Init3["Create NLLBInference instance"]
        Init4["Create DeepLAPI instance"]
        Init5["Load translation.yaml → self.i18n"]
        Init6["Load default_parameters.yaml → self.default_params"]
        Init7["Log device and implementation type"]
        
        Init1 --> Init2 --> Init3 --> Init4 --> Init5 --> Init6 --> Init7
    end
    
    CreateApp --> Init1
    Init7 --> Launch["app.launch()"]
    
    subgraph "App.launch()"
        Launch1["Build Gradio UI with gr.Tabs"]
        Launch2["Create File tab with create_pipeline_inputs()"]
        Launch3["Create YouTube tab with create_pipeline_inputs()"]
        Launch4["Create Mic tab with create_pipeline_inputs()"]
        Launch5["Create Translation tab (DeepL/NLLB subtabs)"]
        Launch6["Create BGM Separation tab"]
        Launch7["Bind all .click() and .change() events"]
        Launch8["Call self.app.queue().launch()<br/>with server configuration"]
        
        Launch1 --> Launch2 --> Launch3 --> Launch4 --> Launch5 --> Launch6 --> Launch7 --> Launch8
    end
    
    Launch --> Launch1
    Launch8 --> Running["Gradio server running<br/>Browser opens (if inbrowser=True)"]
```

Sources: [app.py:25-47](), [app.py:98-322](), [app.py:371-373]()

## Integration with Other Components

The Core Application integrates with other major components of the system:

1. **Transcription Pipeline** ([Transcription Pipeline](#3)) - Created through the WhisperFactory based on the selected implementation type

2. **Audio Processing** ([Audio Processing](#4)) - Components for Voice Activity Detection, BGM separation, and diarization

3. **Translation System** ([Translation System](#5)) - NLLB and DeepL translation services

4. **Gradio Web Interface** ([Gradio Web Interface](#2.1)) - User interface components

The Core Application serves as the bridge between these components, ensuring they work together seamlessly to provide the complete functionality of the Whisper-WebUI system.

Sources: [app.py:24-373]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app.py](app.py)
- [configs/translation.yaml](configs/translation.yaml)
- [modules/ui/__init__.py](modules/ui/__init__.py)
- [modules/ui/htmls.py](modules/ui/htmls.py)

</details>



This document describes the structure, features, and implementation details of the Gradio-based web interface in Whisper-WebUI. It covers the user interface (UI) as defined in `app.py`, including its tabbed layout, parameter input mechanisms, progress and output handling, localization, and parameter caching. This page is focused on the UI layer and its direct integration with backend modules. For details on backend orchestration, see [Core Application Architecture](#2). For configuration file handling, see [Configuration System](#2.2).

---

## Purpose and Scope

The Gradio Web Interface is the primary user-facing component of Whisper-WebUI, enabling users to interact with the system for audio transcription, translation, and background music separation. This document covers:

- The UI layout and tab structure
- Parameter input widgets and advanced options
- File and audio input handling
- Output and progress reporting
- UI localization and language switching
- Parameter caching and persistence

This page does **not** cover backend processing logic, pipeline execution, or REST API endpoints.

**Sources:**  
[app.py:24-305]()  
[modules/ui/htmls.py:1-97]()  
[configs/translation.yaml:1-731]()

---

## High-Level Overview

The Gradio Web Interface is implemented using the `gr.Blocks` API in Gradio, orchestrated by the `App` class in `app.py`. The interface is organized into five main tabs, each corresponding to a major user workflow:

1. **File**: Upload and transcribe audio/video files.
2. **Youtube**: Transcribe audio from YouTube URLs.
3. **Mic**: Record and transcribe audio from a microphone.
4. **T2T Translation**: Translate subtitle files using DeepL API or NLLB models.
5. **BGM Separation**: Separate background music from audio files.

Each tab provides parameter controls, progress indicators, and output download options.

---

### Diagram: UI Tabs and Code Mapping

```mermaid
flowchart TB
    subgraph "GradioWebUI[app.py:App.launch()]"
        TabFile["Tab: 'File' [gr.TabItem]"]
        TabYoutube["Tab: 'Youtube' [gr.TabItem]"]
        TabMic["Tab: 'Mic' [gr.TabItem]"]
        TabT2T["Tab: 'T2T Translation' [gr.TabItem]"]
        TabBGM["Tab: 'BGM Separation' [gr.TabItem]"]
    end

    TabFile -->|"transcribe_file()"| BackendFile["WhisperFactory.transcribe_file()"]
    TabYoutube -->|"transcribe_youtube()"| BackendYT["WhisperFactory.transcribe_youtube()"]
    TabMic -->|"transcribe_mic()"| BackendMic["WhisperFactory.transcribe_mic()"]
    TabT2T -->|"translate_deepl()/translate_file()"| BackendT2T["DeepLAPI/NLLBInference"]
    TabBGM -->|"separate_files()"| BackendBGM["MusicSeparator.separate_files()"]
```
**Sources:**  
[app.py:104-305]()

---

## UI Structure and Tab Details

### 1. File Tab

- **Purpose**: Upload local files for transcription.
- **Inputs**:
  - File upload (`gr.Files`)
  - (Colab only) Input folder path, include subdirectories, save outputs in same directory
  - Model, language, file format, translation toggle, timestamp toggle
  - Advanced: Whisper, VAD, Diarization, BGM separation parameters (in accordions)
- **Outputs**:
  - Progress/output textbox
  - Downloadable output files
  - Open output folder button

**Sources:**  
[app.py:114-147]()

---

### 2. Youtube Tab

- **Purpose**: Transcribe audio from a YouTube link.
- **Inputs**:
  - YouTube URL (`gr.Textbox`)
  - Displays: Thumbnail, title, description (auto-fetched)
  - Model, language, file format, translation toggle, timestamp toggle
  - Advanced: Whisper, VAD, Diarization, BGM separation parameters
- **Outputs**:
  - Progress/output textbox
  - Downloadable output files
  - Open output folder button

**Sources:**  
[app.py:148-175]()

---

### 3. Mic Tab

- **Purpose**: Record and transcribe audio from the user's microphone.
- **Inputs**:
  - Microphone input (`gr.Microphone`)
  - Model, language, file format, translation toggle, timestamp toggle
  - Advanced: Whisper, VAD, Diarization, BGM separation parameters
- **Outputs**:
  - Progress/output textbox
  - Downloadable output files
  - Open output folder button

**Sources:**  
[app.py:176-195]()

---

### 4. T2T Translation Tab

- **Purpose**: Translate subtitle files using either DeepL API or NLLB models.
- **Inputs**:
  - Subtitle file upload (`gr.Files`)
  - Sub-tabs for DeepL API and NLLB:
    - **DeepL API**: API key, source/target language, Pro user toggle, timestamp toggle
    - **NLLB**: Model size, source/target language, max line length, timestamp toggle
- **Outputs**:
  - Progress/output textbox
  - Downloadable output files
  - Open translations folder button
  - (NLLB) VRAM usage table

**Sources:**  
[app.py:197-271]()  
[modules/ui/htmls.py:45-97]()

---

### 5. BGM Separation Tab

- **Purpose**: Separate background music from uploaded audio files.
- **Inputs**:
  - Audio file upload (`gr.Files`)
  - Device, model size, segment size, save separated files toggle
- **Outputs**:
  - Instrumental and vocals audio outputs
  - Open output folders for each separated track

**Sources:**  
[app.py:272-305]()

---

### Diagram: UI Input/Output Widget Mapping

```mermaid
graph TD
    subgraph "TabFile['File Tab']"
        FileInput["gr.Files: input_file"]
        FileParams["Pipeline Params: model/lang/format/etc."]
        FileRun["gr.Button: btn_run"]
        FileOutput["gr.Textbox: tb_indicator"]
        FileDownload["gr.Files: files_subtitles"]
    end
    FileRun --click--> BackendFile["WhisperFactory.transcribe_file()"]
    BackendFile --output--> FileOutput
    BackendFile --output--> FileDownload

    subgraph "TabYoutube['Youtube Tab']"
        YTInput["gr.Textbox: tb_youtubelink"]
        YTParams["Pipeline Params"]
        YTRun["gr.Button: btn_run"]
        YTOutput["gr.Textbox: tb_indicator"]
        YTDownload["gr.Files: files_subtitles"]
    end
    YTRun --click--> BackendYT["WhisperFactory.transcribe_youtube()"]
    BackendYT --output--> YTOutput
    BackendYT --output--> YTDownload

    subgraph "TabMic['Mic Tab']"
        MicInput["gr.Microphone: mic_input"]
        MicParams["Pipeline Params"]
        MicRun["gr.Button: btn_run"]
        MicOutput["gr.Textbox: tb_indicator"]
        MicDownload["gr.Files: files_subtitles"]
    end
    MicRun --click--> BackendMic["WhisperFactory.transcribe_mic()"]
    BackendMic --output--> MicOutput
    BackendMic --output--> MicDownload
```
**Sources:**  
[app.py:114-195]()

---

## Parameter Input and Advanced Options

All transcription-related tabs share a common set of parameter inputs, constructed by `App.create_pipeline_inputs()`. These include:

- **Model selection**: Dropdown for available Whisper models.
- **Language selection**: Dropdown for supported languages, with "Automatic Detection" option.
- **File format**: Dropdown for output subtitle formats (SRT, WebVTT, TXT, LRC).
- **Translation toggle**: Checkbox to enable Whisper's built-in translation to English.
- **Timestamp toggle**: Checkbox to append a timestamp to output filenames.
- **Advanced parameters**: Accordions for Whisper, VAD, Diarization, and BGM separation settings, each generated from their respective parameter classes.

Parameter widgets are initialized with defaults loaded from `default_parameters.yaml` and can be customized per session.

**Sources:**  
[app.py:49-97]()  
[app.py:131,158,181]()  
[configs/translation.yaml:1-731]()

---

## Output, Progress, and File Handling

Each tab provides:

- **Progress/Output Textbox**: Displays status messages, errors, or completion notices.
- **Downloadable Output Files**: Allows users to download generated subtitle or audio files.
- **Open Folder Buttons**: Opens the output directory in the user's file explorer.

Output files are stored in the directory specified by the `--output_dir` argument, with subfolders for translations and separated audio as needed.

**Sources:**  
[app.py:136-139,163-166,186-189,222-224,256-258,285-289]()

---

## UI Localization

The interface supports localization into multiple languages using the `translation.yaml` file. All user-facing strings are wrapped with the `gettext` function (`_()`) and are dynamically translated based on the selected language.

- The language selection radio button is present but hidden by default.
- The `gradio_i18n.Translate` context is used to apply translations to all widgets.
- The `translation.yaml` file contains translations for all UI strings in over a dozen languages.

**Sources:**  
[app.py:4,44,105-109]()  
[configs/translation.yaml:1-731]()

---

### Table: Example UI String Translations

| Key                                 | English                | Korean                | French                | Chinese (zh)         |
|--------------------------------------|------------------------|-----------------------|-----------------------|----------------------|
| Upload File here                     | Upload File here       | 파일을 업로드 하세요    | Téléverser un fichier ici | 上传文件              |
| Model                                | Model                  | 모델                  | Modèle                | 模型选择              |
| Generate Subtitle File               | GENERATE SUBTITLE FILE | 자막 파일 생성         | GÉNÉRER UN FICHIER DE SOUS-TITRES | 生成字幕文件         |
| Output                               | Output                 | 결과물                 | Sortie                | 输出                  |

**Sources:**  
[configs/translation.yaml:1-731]()

---

## Parameter Caching and Persistence

- Default parameter values are loaded from `default_parameters.yaml` at startup.
- User selections are cached per session using Gradio's built-in mechanisms.
- The `delete_cache` argument in `gr.Blocks` ensures that cached files are periodically cleaned up (checked every hour, deleted if older than one day).

**Sources:**  
[app.py:28,45,49-53]()

---

## Launch and Authentication

- The interface is launched via the `App.launch()` method.
- Supports Gradio's `share` feature, server name/port configuration, root path, and SSL options.
- Optional authentication via username/password.
- Can be run in browser automatically or headless.

**Sources:**  
[app.py:306-322]()

---

### Diagram: Gradio App Initialization and Launch

```mermaid
sequenceDiagram
    participant User
    participant App_py["App (app.py)"]
    participant GradioBlocks["gr.Blocks"]
    participant BackendModules["WhisperFactory, DeepLAPI, NLLBInference"]

    User->>App_py: Start application
    App_py->>GradioBlocks: Create gr.Blocks (with CSS, theme, cache)
    App_py->>BackendModules: Initialize backend modules
    App_py->>GradioBlocks: Define UI tabs and widgets
    App_py->>GradioBlocks: Set up event handlers (button clicks)
    App_py->>GradioBlocks: queue().launch() with server/auth params
    GradioBlocks->>User: Serve web interface
    User->>GradioBlocks: Interact with UI (upload, click, etc.)
    GradioBlocks->>BackendModules: Call backend functions
    BackendModules->>GradioBlocks: Return results
    GradioBlocks->>User: Display outputs
```
**Sources:**  
[app.py:24-322]()

---

## Summary

The Gradio Web Interface in Whisper-WebUI provides a modular, multi-tabbed user experience for audio transcription, translation, and music separation. It is implemented in `app.py` using Gradio's Blocks API, with extensive support for parameter customization, localization, and output management. The UI is tightly integrated with backend modules via event-driven callbacks, and is designed for extensibility and multi-language support.

For further details on backend processing, see [Transcription Pipeline](#3) and [Translation System](#5).

---

**Sources for this page:**  
[app.py:24-374]()  
[modules/ui/htmls.py:1-97]()  
[configs/translation.yaml:1-731]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app.py](app.py)
- [configs/default_parameters.yaml](configs/default_parameters.yaml)
- [configs/translation.yaml](configs/translation.yaml)
- [modules/ui/__init__.py](modules/ui/__init__.py)
- [modules/ui/htmls.py](modules/ui/htmls.py)

</details>



## Purpose and Scope

This document describes the configuration architecture of Whisper-WebUI, which manages runtime parameters and UI localization through YAML configuration files. The system provides default values for all processing modules (Whisper transcription, VAD, diarization, BGM separation, translation) and supports UI localization across 14 languages.

For information about the data classes that consume these configurations, see [Pipeline Parameters & Data Classes](#3.2). For details on how individual processing modules use their parameters, see [Audio Processing Modules](#4).

---

## Configuration Architecture

The configuration system consists of two primary YAML files that serve distinct purposes:

| Configuration File | Purpose | Loading Location |
|-------------------|---------|------------------|
| `configs/default_parameters.yaml` | Runtime parameters for all processing modules | [app.py:45]() |
| `configs/translation.yaml` | UI localization strings for 14 languages | [app.py:44]() |

Both files are loaded during application initialization using the `load_yaml()` utility function from [modules/utils/files_manager.py]().

```mermaid
graph TB
    subgraph "Configuration Files"
        DEFAULT_YAML["default_parameters.yaml<br/>Runtime Parameters"]
        I18N_YAML["translation.yaml<br/>UI Localization"]
    end
    
    subgraph "Application Initialization"
        APP_INIT["App.__init__()<br/>app.py:25-47"]
        LOAD_YAML["load_yaml()<br/>files_manager"]
    end
    
    subgraph "Application State"
        DEFAULT_PARAMS["self.default_params<br/>app.py:45"]
        I18N["self.i18n<br/>app.py:44"]
    end
    
    subgraph "Usage Points"
        UI_CREATION["create_pipeline_inputs()<br/>app.py:49-96"]
        GRADIO_TRANSLATE["Translate(self.i18n)<br/>app.py:109"]
        DATACLASS_INPUTS["to_gradio_inputs()<br/>WhisperParams, VadParams, etc."]
    end
    
    DEFAULT_YAML --> LOAD_YAML
    I18N_YAML --> LOAD_YAML
    LOAD_YAML --> APP_INIT
    
    APP_INIT --> DEFAULT_PARAMS
    APP_INIT --> I18N
    
    DEFAULT_PARAMS --> UI_CREATION
    DEFAULT_PARAMS --> DATACLASS_INPUTS
    I18N --> GRADIO_TRANSLATE
    
    UI_CREATION --> DATACLASS_INPUTS
```

**Sources:** [app.py:1-48](), [configs/default_parameters.yaml:1-68](), [configs/translation.yaml:1-731]()

---

## Default Parameters Configuration

### File Structure

The `default_parameters.yaml` file organizes parameters into five primary categories, each corresponding to a major processing component:

```mermaid
graph LR
    ROOT["default_parameters.yaml"]
    
    ROOT --> WHISPER["whisper:<br/>34 parameters"]
    ROOT --> VAD["vad:<br/>7 parameters"]
    ROOT --> DIARIZATION["diarization:<br/>3 parameters"]
    ROOT --> BGM["bgm_separation:<br/>5 parameters"]
    ROOT --> TRANSLATION["translation:<br/>deepl + nllb"]
    
    WHISPER --> WHISPER_IMPL["WhisperParams<br/>data_classes.py"]
    VAD --> VAD_IMPL["VadParams<br/>data_classes.py"]
    DIARIZATION --> DIAR_IMPL["DiarizationParams<br/>data_classes.py"]
    BGM --> BGM_IMPL["BGMSeparationParams<br/>data_classes.py"]
    TRANSLATION --> TRANS_IMPL["TranslationBase<br/>translation modules"]
```

**Sources:** [configs/default_parameters.yaml:1-68]()

### Parameter Categories

#### Whisper Parameters

The `whisper` section contains 34 parameters controlling core transcription behavior. These map directly to the `WhisperParams` data class used by all Whisper implementations.

| Parameter Group | Key Parameters | Purpose |
|----------------|----------------|---------|
| **Model Configuration** | `model_size`, `file_format`, `lang` | Model selection and output format |
| **Translation** | `is_translate` | Enable Whisper's built-in translation |
| **Beam Search** | `beam_size`, `best_of`, `patience` | Search algorithm tuning |
| **Quality Thresholds** | `log_prob_threshold`, `no_speech_threshold`, `compression_ratio_threshold` | Quality filtering |
| **Timestamps** | `word_timestamps`, `max_initial_timestamp`, `add_timestamp` | Timing configuration |
| **Prompt Control** | `initial_prompt`, `condition_on_previous_text`, `prompt_reset_on_temperature` | Context management |
| **Token Control** | `suppress_tokens`, `suppress_blank`, `no_repeat_ngram_size`, `max_new_tokens` | Output token filtering |
| **Batch Processing** | `batch_size`, `chunk_length` | Processing optimization |
| **Resource Management** | `enable_offload` | GPU memory management |

Default values example from [configs/default_parameters.yaml:1-34]():
```yaml
whisper:
  model_size: "large-v2"
  file_format: "SRT"
  lang: "Automatic Detection"
  is_translate: false
  beam_size: 5
  temperature: 0
  enable_offload: true
```

**Sources:** [configs/default_parameters.yaml:1-34]()

#### VAD Parameters

The `vad` section contains 7 parameters for the Silero VAD filter, controlling voice activity detection behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `vad_filter` | boolean | Enable/disable VAD filtering |
| `threshold` | float (0-1) | Confidence threshold for speech detection |
| `min_speech_duration_ms` | int | Minimum duration to consider as speech |
| `max_speech_duration_s` | int | Maximum continuous speech duration |
| `min_silence_duration_ms` | int | Minimum silence to split segments |
| `speech_pad_ms` | int | Padding around detected speech |

Default configuration from [configs/default_parameters.yaml:36-42]():
```yaml
vad:
  vad_filter: false
  threshold: 0.5
  min_speech_duration_ms: 250
  max_speech_duration_s: 9999
  min_silence_duration_ms: 1000
  speech_pad_ms: 2000
```

**Sources:** [configs/default_parameters.yaml:36-42]()

#### Diarization Parameters

The `diarization` section contains 3 parameters for speaker diarization using pyannote models:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `is_diarize` | boolean | Enable/disable speaker diarization |
| `hf_token` | string | HuggingFace authentication token |
| `enable_offload` | boolean | GPU memory management |

Default configuration from [configs/default_parameters.yaml:44-47]():
```yaml
diarization:
  is_diarize: false
  hf_token: ""
  enable_offload: true
```

**Sources:** [configs/default_parameters.yaml:44-47]()

#### BGM Separation Parameters

The `bgm_separation` section contains 5 parameters for background music removal using UVR models:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `is_separate_bgm` | boolean | Enable/disable BGM separation |
| `uvr_model_size` | string | UVR model selection |
| `segment_size` | int | Processing segment size for memory optimization |
| `save_file` | boolean | Whether to save separated audio files |
| `enable_offload` | boolean | GPU memory management |

Default configuration from [configs/default_parameters.yaml:49-54]():
```yaml
bgm_separation:
  is_separate_bgm: false
  uvr_model_size: "UVR-MDX-NET-Inst_HQ_4"
  segment_size: 256
  save_file: false
  enable_offload: true
```

**Sources:** [configs/default_parameters.yaml:49-54]()

#### Translation Parameters

The `translation` section contains nested parameters for both DeepL API and NLLB model-based translation:

**DeepL Configuration:**
```yaml
translation:
  deepl:
    api_key: ""
    is_pro: false
    source_lang: "Automatic Detection"
    target_lang: "English"
```

**NLLB Configuration:**
```yaml
  nllb:
    model_size: "facebook/nllb-200-1.3B"
    source_lang: null
    target_lang: null
    max_length: 200
  add_timestamp: false
```

**Sources:** [configs/default_parameters.yaml:56-68]()

---

## UI Localization Configuration

### Structure and Language Support

The `translation.yaml` file provides UI string translations for 14 languages. Each language section maps English UI strings to their localized equivalents.

```mermaid
graph TB
    I18N_ROOT["translation.yaml"]
    
    I18N_ROOT --> EN["en: English<br/>55 UI strings"]
    I18N_ROOT --> KO["ko: Korean<br/>55 UI strings"]
    I18N_ROOT --> JA["ja: Japanese<br/>55 UI strings"]
    I18N_ROOT --> ES["es: Spanish<br/>55 UI strings"]
    I18N_ROOT --> FR["fr: French<br/>55 UI strings"]
    I18N_ROOT --> DE["de: German<br/>55 UI strings"]
    I18N_ROOT --> NL["nl: Dutch<br/>55 UI strings"]
    I18N_ROOT --> ZH["zh: Simplified Chinese<br/>55 UI strings"]
    I18N_ROOT --> UK["uk: Ukrainian<br/>55 UI strings"]
    I18N_ROOT --> RU["ru: Russian<br/>55 UI strings"]
    I18N_ROOT --> TR["tr: Turkish<br/>55 UI strings"]
    I18N_ROOT --> EU["eu: Basque<br/>55 UI strings"]
    I18N_ROOT --> HE["he: Hebrew<br/>55 UI strings"]
    I18N_ROOT --> ZH_TW["zh-TW: Traditional Chinese<br/>55 UI strings"]
    
    EN --> GRADIO_TRANSLATE["Translate(self.i18n)<br/>app.py:109"]
    KO --> GRADIO_TRANSLATE
    JA --> GRADIO_TRANSLATE
```

### Supported Languages

| Language Code | Language Name | Lines in YAML |
|--------------|---------------|---------------|
| `en` | English | [1-54]() |
| `ko` | Korean | [55-103]() |
| `ja` | Japanese | [104-156]() |
| `es` | Spanish | [157-209]() |
| `fr` | French | [210-266]() |
| `de` | German | [267-321]() |
| `nl` | Dutch | [322-372]() |
| `zh` | Simplified Chinese | [373-421]() |
| `uk` | Ukrainian | [422-475]() |
| `ru` | Russian | [476-530]() |
| `tr` | Turkish | [531-584]() |
| `eu` | Basque | [585-637]() |
| `he` | Hebrew | [638-682]() |
| `zh-TW` | Traditional Chinese | [683-730]() |

**Sources:** [configs/translation.yaml:1-731]()

### Translation String Categories

UI strings are organized into functional categories:

| Category | Example Strings | Purpose |
|----------|----------------|---------|
| **Tab Labels** | `File`, `Youtube`, `Mic`, `T2T Translation`, `BGM Separation` | Main navigation tabs |
| **Model Parameters** | `Model`, `Language`, `File Format`, `Device` | Parameter selection labels |
| **Actions** | `GENERATE SUBTITLE FILE`, `TRANSLATE SUBTITLE FILE`, `SEPARATE BACKGROUND MUSIC` | Button text |
| **Filter Options** | `Enable Silero VAD Filter`, `Enable Diarization`, `Enable Background Music Remover Filter` | Feature toggles |
| **Input/Output** | `Upload File here`, `Output`, `Downloadable output file` | File handling |
| **Configuration** | `Advanced Parameters`, `HuggingFace Token`, `Your Auth Key (API KEY)` | Settings |

Example mapping from [configs/translation.yaml:1-10]():
```yaml
en:
  Language: Language
  Upload File here: Upload File here
  Model: Model
  Automatic Detection: Automatic Detection
  File Format: File Format
  Translate to English?: Translate to English? (Whisper's End-To-End Speech-To-Text translation feature)
  Add a timestamp to the end of the filename: Add a timestamp to the end of the filename
```

**Sources:** [configs/translation.yaml:1-54]()

---

## Configuration Loading and Usage Flow

### Initialization Process

The configuration loading occurs during `App` class initialization and follows this sequence:

```mermaid
sequenceDiagram
    participant Main as app.py main
    participant AppInit as App.__init__()
    participant LoadYAML as load_yaml()
    participant FileSystem as File System
    participant AppState as App Instance State
    
    Main->>AppInit: Create App(args)
    AppInit->>LoadYAML: load_yaml(I18N_YAML_PATH)
    LoadYAML->>FileSystem: Read translation.yaml
    FileSystem-->>LoadYAML: YAML content
    LoadYAML-->>AppInit: Parsed dict
    AppInit->>AppState: self.i18n = dict
    
    AppInit->>LoadYAML: load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)
    LoadYAML->>FileSystem: Read default_parameters.yaml
    FileSystem-->>LoadYAML: YAML content
    LoadYAML-->>AppInit: Parsed dict
    AppInit->>AppState: self.default_params = dict
```

Implementation from [app.py:24-47]():
```python
class App:
    def __init__(self, args):
        self.args = args
        # ... initialization of inference objects ...
        self.i18n = load_yaml(I18N_YAML_PATH)
        self.default_params = load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)
```

**Sources:** [app.py:24-47]()

### Gradio UI Integration

Default parameters are used to populate Gradio UI components through the `create_pipeline_inputs()` method:

```mermaid
graph TB
    DEFAULT_PARAMS["self.default_params<br/>Dictionary"]
    
    DEFAULT_PARAMS --> EXTRACT["Extract Parameter Groups<br/>app.py:50-53"]
    
    EXTRACT --> WHISPER_DICT["whisper_params<br/>dict"]
    EXTRACT --> VAD_DICT["vad_params<br/>dict"]
    EXTRACT --> DIAR_DICT["diarization_params<br/>dict"]
    EXTRACT --> UVR_DICT["uvr_params<br/>dict"]
    
    WHISPER_DICT --> WHISPER_INPUTS["WhisperParams.to_gradio_inputs()<br/>app.py:71-74"]
    VAD_DICT --> VAD_INPUTS["VadParams.to_gradio_inputs()<br/>app.py:83"]
    DIAR_DICT --> DIAR_INPUTS["DiarizationParams.to_gradio_inputs()<br/>app.py:86-88"]
    UVR_DICT --> UVR_INPUTS["BGMSeparationParams.to_gradio_input()<br/>app.py:77-80"]
    
    WHISPER_INPUTS --> GRADIO_COMPONENTS["Gradio Input Components<br/>Checkboxes, Dropdowns, Numbers"]
    VAD_INPUTS --> GRADIO_COMPONENTS
    DIAR_INPUTS --> GRADIO_COMPONENTS
    UVR_INPUTS --> GRADIO_COMPONENTS
```

Example from [app.py:49-96]():
```python
def create_pipeline_inputs(self):
    whisper_params = self.default_params["whisper"]
    vad_params = self.default_params["vad"]
    diarization_params = self.default_params["diarization"]
    uvr_params = self.default_params["bgm_separation"]
    
    with gr.Row():
        dd_model = gr.Dropdown(
            choices=self.whisper_inf.available_models,
            value=whisper_params["model_size"],
            label=_("Model"),
            allow_custom_value=True
        )
        dd_lang = gr.Dropdown(
            choices=self.whisper_inf.available_langs + [AUTOMATIC_DETECTION],
            value=AUTOMATIC_DETECTION if whisper_params["lang"] == AUTOMATIC_DETECTION.unwrap()
            else whisper_params["lang"],
            label=_("Language")
        )
```

**Sources:** [app.py:49-96]()

### Localization Integration

The I18N dictionary is integrated with Gradio using the `gradio-i18n` library's `Translate` context manager:

Implementation from [app.py:104-109]():
```python
with self.app:
    lang = gr.Radio(choices=list(self.i18n.keys()),
                    label=_("Language"), interactive=True,
                    visible=False,  # Set it by development purpose.
                    )
    with Translate(self.i18n):
        # All UI components inside this context are localized
```

The `_()` function imported as `gettext` from `gradio-i18n` performs runtime translation lookups using the loaded `self.i18n` dictionary.

**Sources:** [app.py:4](), [app.py:104-109]()

---

## Parameter Persistence and Customization

### Git Ignore Configuration

The `default_parameters.yaml` file is listed in `.gitignore`, allowing users to customize parameters without affecting version control:

```
configs/default_parameters.yaml
```

This design pattern enables:
- **Local Customization**: Users can modify defaults without git tracking changes
- **Version Control**: A template version can be maintained separately
- **User Preferences**: Each deployment can have customized defaults
- **Safe Updates**: Git operations won't overwrite user configurations

**Sources:** [.gitignore:13]()

### Parameter Override Flow

```mermaid
graph LR
    REPO_TEMPLATE["Repository Template<br/>default_parameters.yaml.example"]
    USER_LOCAL["User Local Copy<br/>default_parameters.yaml<br/>(gitignored)"]
    
    LOAD["App.__init__()<br/>load_yaml()"]
    
    GRADIO_UI["Gradio UI Components<br/>Initial Values"]
    
    USER_INPUT["User Runtime Input<br/>UI Interactions"]
    
    PROCESSING["Processing Pipeline<br/>TranscriptionPipelineParams"]
    
    REPO_TEMPLATE -.->|"first install<br/>copy"| USER_LOCAL
    USER_LOCAL --> LOAD
    LOAD --> GRADIO_UI
    GRADIO_UI --> USER_INPUT
    USER_INPUT --> PROCESSING
    
    style USER_LOCAL fill:#f9f9f9
    style USER_INPUT fill:#e1f5ff
```

**Workflow:**
1. Repository provides template defaults
2. User copies/customizes local `default_parameters.yaml`
3. Application loads user's local configuration
4. Gradio UI displays these as default values
5. User can override any value during runtime
6. Final parameters are passed to processing pipeline

**Sources:** [app.py:49-96](), [.gitignore:13]()

---

## Configuration Data Flow

### Complete System Integration

```mermaid
graph TB
    subgraph "Configuration Layer"
        DEFAULT_YAML["default_parameters.yaml<br/>5 parameter groups"]
        I18N_YAML["translation.yaml<br/>14 languages"]
    end
    
    subgraph "Application Layer"
        APP_CLASS["App class<br/>app.py:24-331"]
        DEFAULT_PARAMS["self.default_params<br/>dict"]
        I18N_DICT["self.i18n<br/>dict"]
    end
    
    subgraph "UI Layer"
        CREATE_INPUTS["create_pipeline_inputs()<br/>app.py:49-96"]
        TRANSLATE_CTX["Translate(self.i18n)<br/>app.py:109"]
        GRADIO_COMPONENTS["Gradio UI Components<br/>Dropdowns, Checkboxes, etc."]
    end
    
    subgraph "Data Classes Layer"
        WHISPER_PARAMS["WhisperParams<br/>to_gradio_inputs()"]
        VAD_PARAMS["VadParams<br/>to_gradio_inputs()"]
        DIAR_PARAMS["DiarizationParams<br/>to_gradio_inputs()"]
        BGM_PARAMS["BGMSeparationParams<br/>to_gradio_input()"]
    end
    
    subgraph "Processing Layer"
        PIPELINE["BaseTranscriptionPipeline<br/>run()"]
        WHISPER_INF["WhisperInference"]
        VAD_MOD["SileroVAD"]
        DIAR_MOD["Diarizer"]
        BGM_MOD["MusicSeparator"]
    end
    
    DEFAULT_YAML --> APP_CLASS
    I18N_YAML --> APP_CLASS
    
    APP_CLASS --> DEFAULT_PARAMS
    APP_CLASS --> I18N_DICT
    
    DEFAULT_PARAMS --> CREATE_INPUTS
    I18N_DICT --> TRANSLATE_CTX
    
    CREATE_INPUTS --> WHISPER_PARAMS
    CREATE_INPUTS --> VAD_PARAMS
    CREATE_INPUTS --> DIAR_PARAMS
    CREATE_INPUTS --> BGM_PARAMS
    
    WHISPER_PARAMS --> GRADIO_COMPONENTS
    VAD_PARAMS --> GRADIO_COMPONENTS
    DIAR_PARAMS --> GRADIO_COMPONENTS
    BGM_PARAMS --> GRADIO_COMPONENTS
    
    TRANSLATE_CTX --> GRADIO_COMPONENTS
    
    GRADIO_COMPONENTS --> PIPELINE
    PIPELINE --> WHISPER_INF
    PIPELINE --> VAD_MOD
    PIPELINE --> DIAR_MOD
    PIPELINE --> BGM_MOD
```

This diagram illustrates the complete flow from YAML configuration files through application initialization, UI component creation, and ultimately to the processing pipeline where parameters control runtime behavior.

**Sources:** [app.py:1-331](), [configs/default_parameters.yaml:1-68](), [configs/translation.yaml:1-731]()

---

# Page: Transcription Pipeline

# Transcription Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [modules/utils/constants.py](modules/utils/constants.py)
- [modules/whisper/base_transcription_pipeline.py](modules/whisper/base_transcription_pipeline.py)
- [modules/whisper/data_classes.py](modules/whisper/data_classes.py)

</details>



## Purpose and Scope

The Transcription Pipeline is the core audio processing system in Whisper-WebUI that converts speech from various sources into text. This module handles the complete audio processing lifecycle, from pre-processing (voice activity detection, background music separation) through transcription with Whisper models to post-processing (speaker diarization) and output generation.

This page focuses on the base pipeline architecture and operation. For specific information about the different Whisper model implementations, see [Whisper Implementations](#3.1).

## Pipeline Architecture

The Transcription Pipeline is built on the abstract `BaseTranscriptionPipeline` class, which defines a common interface for all transcription implementations, regardless of which underlying Whisper engine is used.

```mermaid
classDiagram
    class BaseTranscriptionPipeline {
        <<abstract>>
        +model_dir: str
        +output_dir: str
        +diarizer: Diarizer
        +vad: SileroVAD
        +music_separator: MusicSeparator
        +model
        +current_model_size
        +available_models
        +available_langs
        +device
        +available_compute_types
        +current_compute_type
        +transcribe(audio, progress, progress_callback, *whisper_params) 
        +update_model(model_size, compute_type, progress)
        +run(audio, progress, file_format, add_timestamp, progress_callback, *pipeline_params)
        +transcribe_file(files, input_folder_path, include_subdirectory, save_same_dir, file_format, add_timestamp, progress, *pipeline_params)
        +transcribe_mic(mic_audio, file_format, add_timestamp, progress, *pipeline_params)
        +transcribe_youtube(youtube_link, file_format, add_timestamp, progress, *pipeline_params)
        +get_compute_type()
        +get_available_compute_type()
        +offload()
        +format_time(elapsed_time)
        +get_device()
        +is_sparse_api_supported()
        +remove_input_files(file_paths)
        +validate_gradio_values(params)
        +cache_parameters(params, file_format, add_timestamp)
        +resample_audio(audio, new_sample_rate, original_sample_rate)
    }

    class SileroVAD {
        +run(audio, vad_parameters, progress)
        +get_speech_timestamps()
        +restore_speech_timestamps()
    }

    class MusicSeparator {
        +separate(audio, model_name, device, segment_size, save_file, progress)
        +separate_files()
        +offload()
    }

    class Diarizer {
        +run(audio, use_auth_token, transcribed_result, device)
        +update_pipe()
        +offload()
    }

    class WhisperImplementation {
        <<interface>>
        +transcribe()
        +update_model()
    }

    BaseTranscriptionPipeline --> SileroVAD : uses
    BaseTranscriptionPipeline --> MusicSeparator : uses
    BaseTranscriptionPipeline --> Diarizer : uses
    WhisperImplementation --|> BaseTranscriptionPipeline : implements
```

Sources: [modules/whisper/base_transcription_pipeline.py:32-622](). 

## Transcription Pipeline Workflow

The transcription pipeline processes audio through a sequence of stages, applying optional pre-processing and post-processing steps based on user configuration.

```mermaid
flowchart TB
    subgraph "Input Sources"
        Files["File Input"]
        YouTube["YouTube Link"]
        Microphone["Microphone Recording"]
    end

    subgraph "Pipeline Execution"
        Run["run() method"]
        
        subgraph "Pre-processing"
            BGM["BGM Separation\n(Optional)"]
            VAD["Voice Activity Detection\n(Optional)"]
        end
        
        subgraph "Core Transcription"
            Transcribe["transcribe() method\n(implementation-specific)"]
        end
        
        subgraph "Post-processing"
            RestoreVAD["Restore VAD Timestamps\n(if VAD enabled)"]
            Diarize["Speaker Diarization\n(Optional)"]
        end
    end

    subgraph "Output Generation"
        GenerateFile["Generate Subtitle File"]
        ReturnResults["Return Results"]
    end

    Files --> Run
    YouTube --> Run
    Microphone --> Run
    
    Run --> BGM
    BGM --> VAD
    VAD --> Transcribe
    
    Transcribe --> RestoreVAD
    RestoreVAD --> Diarize
    
    Diarize --> GenerateFile
    GenerateFile --> ReturnResults
```

Sources: [modules/whisper/base_transcription_pipeline.py:79-214]().

## Pipeline Parameters

The transcription pipeline is configured through a comprehensive set of parameters, organized into several categories:

1. **Whisper Parameters** - Controls the core transcription model and its behavior
2. **VAD Parameters** - Configures voice activity detection for filtering out non-speech
3. **BGM Separation Parameters** - Controls background music removal
4. **Diarization Parameters** - Configures speaker diarization

All these parameters are encapsulated in the `TranscriptionPipelineParams` data class:

```mermaid
classDiagram
    class TranscriptionPipelineParams {
        +whisper: WhisperParams
        +vad: VadParams
        +diarization: DiarizationParams
        +bgm_separation: BGMSeparationParams
        +to_dict()
        +to_list()
        +from_list(pipeline_list)
    }

    class WhisperParams {
        +model_size: str
        +lang: Optional[str]
        +is_translate: bool
        +beam_size: int
        +... (many more parameters)
    }

    class VadParams {
        +vad_filter: bool
        +threshold: float
        +min_speech_duration_ms: int
        +max_speech_duration_s: float
        +min_silence_duration_ms: int
        +speech_pad_ms: int
    }

    class DiarizationParams {
        +is_diarize: bool
        +diarization_device: str
        +hf_token: str
        +enable_offload: bool
    }

    class BGMSeparationParams {
        +is_separate_bgm: bool
        +uvr_model_size: str
        +uvr_device: str
        +segment_size: int
        +save_file: bool
        +enable_offload: bool
    }

    TranscriptionPipelineParams --> WhisperParams : contains
    TranscriptionPipelineParams --> VadParams : contains
    TranscriptionPipelineParams --> DiarizationParams : contains
    TranscriptionPipelineParams --> BGMSeparationParams : contains
```

Sources: [modules/whisper/data_classes.py:580-629]().

## Core Pipeline Methods

The base transcription pipeline provides several key methods for processing different types of audio inputs:

### The `run` Method

The `run` method is the central processing function of the pipeline. It orchestrates the entire transcription workflow:

```mermaid
sequenceDiagram
    participant Caller
    participant Run as "run() method"
    participant BGM as "MusicSeparator"
    participant VAD as "SileroVAD"
    participant Transcribe as "transcribe() method"
    participant Diarize as "Diarizer"
    
    Caller->>Run: audio, parameters
    
    alt BGM Separation Enabled
        Run->>BGM: separate(audio)
        BGM-->>Run: processed_audio
    end
    
    alt VAD Enabled
        Run->>VAD: run(audio)
        VAD-->>Run: speech_segments, speech_chunks
    end
    
    Run->>Transcribe: audio, whisper_params
    Transcribe-->>Run: transcribed_segments
    
    alt VAD Enabled
        Run->>VAD: restore_speech_timestamps(segments, chunks)
        VAD-->>Run: restored_segments
    end
    
    alt Diarization Enabled
        Run->>Diarize: run(audio, transcribed_segments)
        Diarize-->>Run: diarized_segments
    end
    
    Run-->>Caller: segments, elapsed_time
```

Sources: [modules/whisper/base_transcription_pipeline.py:79-214]().

### Input Processing Methods

The pipeline provides specialized methods for handling different input sources:

1. **`transcribe_file`** - Processes audio files, either individual files or all files in a directory
2. **`transcribe_mic`** - Processes audio recorded from a microphone
3. **`transcribe_youtube`** - Downloads and processes audio from a YouTube video

Each of these methods:
1. Prepares the audio source
2. Calls the `run` method with appropriate parameters
3. Generates subtitle files in the specified format
4. Returns the transcription results and file paths

Sources: [modules/whisper/base_transcription_pipeline.py:216-451]().

## Abstract Methods for Implementation

The `BaseTranscriptionPipeline` defines two abstract methods that must be implemented by concrete Whisper implementations:

1. **`transcribe`** - Performs the actual transcription using the Whisper model
2. **`update_model`** - Initializes or updates the Whisper model with specified parameters

These methods are implemented differently depending on which Whisper engine is used (standard Whisper, faster-whisper, or insanely-fast-whisper).

Sources: [modules/whisper/base_transcription_pipeline.py:60-77]().

## Pre-processing Components

The transcription pipeline integrates two main pre-processing components:

### Voice Activity Detection (VAD)

The VAD component uses the Silero VAD model to detect and isolate speech segments in the audio, filtering out silence and non-speech parts. This improves transcription accuracy and efficiency.

Key VAD parameters include:
- `threshold` - Speech probability threshold
- `min_speech_duration_ms` - Minimum duration for speech segments
- `max_speech_duration_s` - Maximum duration for speech segments
- `min_silence_duration_ms` - Minimum silence duration between segments
- `speech_pad_ms` - Padding around speech segments

Sources: [modules/whisper/data_classes.py:88-152]().

### Background Music Separation

The BGM separation component uses the UVR (Ultimate Vocal Remover) models to separate vocals from background music, improving transcription accuracy for audio with music.

Key BGM separation parameters include:
- `uvr_model_size` - Model to use for separation
- `uvr_device` - Device to run the model on (CPU/CUDA)
- `segment_size` - Size of audio segments for processing
- `save_file` - Whether to save the separated audio files

Sources: [modules/whisper/data_classes.py:195-255]().

## Post-processing Components

The main post-processing component is the speaker diarization system:

### Speaker Diarization

The diarization component identifies different speakers in the audio and labels the transcription segments accordingly. It uses the pyannote.audio framework.

Key diarization parameters include:
- `diarization_device` - Device to run the diarization model on
- `hf_token` - Hugging Face token for downloading models
- `enable_offload` - Whether to offload the model after use

Sources: [modules/whisper/data_classes.py:155-192]().

## Resource Management

The transcription pipeline includes careful resource management to ensure efficient memory usage, especially when working with large models on GPU:

1. **Model Offloading** - The pipeline can unload models from GPU memory when not in use
2. **Device Selection** - Automatic selection of the best available device (CUDA, XPU, MPS, or CPU)
3. **Compute Type Selection** - Selection of appropriate compute precision (float16, float32, etc.)

Sources: [modules/whisper/base_transcription_pipeline.py:453-537]().

## Data Flow

The following diagram illustrates the flow of data through the transcription pipeline:

```mermaid
flowchart LR
    Audio["Audio Input\n(File/YouTube/Mic)"] --> Validation["validate_audio()"]
    
    Validation --> Pipeline["run()"]
    
    subgraph "Pre-processing"
        Pipeline --> |if enabled| BGM["music_separator.separate()"]
        BGM --> VAD["vad.run()"]
        Pipeline --> |if VAD disabled| Whisper
    end
    
    VAD --> Whisper["transcribe()"]
    
    subgraph "Post-processing"
        Whisper --> |if VAD enabled| RestoreVAD["vad.restore_speech_timestamps()"]
        RestoreVAD --> |if enabled| Diarization["diarizer.run()"]
        Whisper --> |if VAD disabled\nand diarization enabled| Diarization
    end
    
    Diarization --> Results["Transcription Results\n(List of Segments)"]
    RestoreVAD --> |if diarization disabled| Results
    Whisper --> |if post-processing disabled| Results
    
    Results --> FileGen["generate_file()"]
    FileGen --> Output["Subtitle File\n+ Text Result"]
```

Sources: [modules/whisper/base_transcription_pipeline.py:79-214](), [modules/whisper/base_transcription_pipeline.py:216-378]().

## Integration with Gradio

The transcription pipeline is designed to work seamlessly with the Gradio web interface:

1. **Progress tracking** - All methods accept a `gr.Progress` object to display progress in the UI
2. **Parameter validation** - Special handling for Gradio-specific parameter values (like "None" representations)
3. **Parameter caching** - The pipeline caches parameters to a YAML file for persistence between sessions

Sources: [modules/whisper/base_transcription_pipeline.py:550-607]().

## Output

The transcription pipeline produces two main outputs:

1. **Segment List** - A list of `Segment` objects containing transcribed text with timestamps
2. **Subtitle File** - A formatted subtitle file (SRT, WebVTT, TXT, or LRC) generated from the segments

The `Segment` class contains:
- `id` - Incremental segment ID
- `text` - Transcribed text
- `start` - Start time in seconds
- `end` - End time in seconds
- `words` - Optional list of words with individual timestamps (if word timestamps enabled)

Sources: [modules/whisper/data_classes.py:21-61]().

## Summary

The Transcription Pipeline is a flexible and extensible system for processing audio from various sources. Its modular design allows for different Whisper implementations to be used interchangeably, with optional pre-processing and post-processing steps to enhance transcription quality. The pipeline provides a comprehensive set of parameters to fine-tune the transcription process for different audio types and quality requirements.

---

# Page: Whisper Implementations

# Whisper Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [modules/whisper/faster_whisper_inference.py](modules/whisper/faster_whisper_inference.py)
- [modules/whisper/insanely_fast_whisper_inference.py](modules/whisper/insanely_fast_whisper_inference.py)
- [modules/whisper/whisper_Inference.py](modules/whisper/whisper_Inference.py)
- [modules/whisper/whisper_factory.py](modules/whisper/whisper_factory.py)

</details>



This document describes the different Whisper speech recognition implementations available in the Whisper-WebUI system and how they are integrated. For information about the overall transcription pipeline architecture, see [Transcription Pipeline](#3).

## Overview

Whisper-WebUI offers three different implementations of OpenAI's Whisper model, each with different optimization levels and performance characteristics. These implementations are interchangeable within the application's architecture through a common interface.

```mermaid
classDiagram
    class BaseTranscriptionPipeline {
        <<abstract>>
        +transcribe()
        +update_model()
        +offload()
    }
    
    class WhisperInference {
        +transcribe()
        +update_model()
    }
    
    class FasterWhisperInference {
        +transcribe()
        +update_model()
        +get_model_paths()
    }
    
    class InsanelyFastWhisperInference {
        +transcribe()
        +update_model()
        +get_model_paths()
        +download_model()
    }
    
    BaseTranscriptionPipeline <|-- WhisperInference
    BaseTranscriptionPipeline <|-- FasterWhisperInference
    BaseTranscriptionPipeline <|-- InsanelyFastWhisperInference
```

Sources: [modules/whisper/whisper_Inference.py](), [modules/whisper/faster_whisper_inference.py](), [modules/whisper/insanely_fast_whisper_inference.py]()

## Implementation Selection

The `WhisperFactory` class serves as a factory for creating the appropriate Whisper implementation based on user selection and hardware availability:

```mermaid
flowchart TD
    Start["create_whisper_inference()"] --> CheckType{"Check whisper_type"}
    CheckType -->|"faster-whisper"| CheckXPU{"Check if XPU available"}
    CheckXPU -->|"Yes"| CreateInsanelyFast["Create InsanelyFastWhisperInference\n(XPU not supported by faster-whisper)"]
    CheckXPU -->|"No"| CreateFaster["Create FasterWhisperInference"]
    CheckType -->|"whisper"| CreateWhisper["Create WhisperInference"]
    CheckType -->|"insanely-fast-whisper"| CreateInsanelyFast2["Create InsanelyFastWhisperInference"]
    CheckType -->|"unknown"| CreateDefault["Create FasterWhisperInference\n(default)"]
    
    CreateFaster --> ReturnImpl["Return Implementation"]
    CreateWhisper --> ReturnImpl
    CreateInsanelyFast --> ReturnImpl
    CreateInsanelyFast2 --> ReturnImpl
    CreateDefault --> ReturnImpl
```

Sources: [modules/whisper/whisper_factory.py:20-99]()

## Implementation Details

### 1. WhisperInference (Original Whisper)

This implementation uses the original OpenAI Whisper model and provides the baseline functionality:

- **Backend**: Uses the official `whisper` Python package from OpenAI
- **Key Methods**:
  - `transcribe()`: Processes audio and returns timestamped segments
  - `update_model()`: Changes model size and compute type

```python
# Key initialization from the code
self.model = whisper.load_model(
    name=model_size,
    device=self.device,
    download_root=self.model_dir
)
```

Sources: [modules/whisper/whisper_Inference.py:15-114]()

### 2. FasterWhisperInference

An optimized version of Whisper using the `faster-whisper` package which employs CTranslate2 for faster inference:

- **Backend**: Uses the `faster_whisper` package
- **Additional Features**:
  - Supports downloading models from Hugging Face
  - Manages model paths for both official and fine-tuned models
  - Offers more configuration options

```python
# Key initialization from the code
self.model = faster_whisper.WhisperModel(
    device=self.device,
    model_size_or_path=self.current_model_size,
    download_root=self.model_dir,
    compute_type=self.current_compute_type,
    local_files_only=local_files_only
)
```

Sources: [modules/whisper/faster_whisper_inference.py:20-205]()

### 3. InsanelyFastWhisperInference

This is the most optimized version, leveraging HuggingFace's Transformers library and potentially Flash Attention 2:

- **Backend**: HuggingFace's Transformers pipeline with optimizations
- **Key Features**:
  - Automatically detects and uses Flash Attention 2 if available
  - Supports distilled Whisper models (smaller but faster)
  - Better GPU utilization

```python
# Key initialization from the code
self.model = pipeline(
    "automatic-speech-recognition",
    model=os.path.join(self.model_dir, model_size),
    torch_dtype=self.current_compute_type,
    device=self.device,
    model_kwargs={"attn_implementation": "flash_attention_2"} if is_flash_attn_2_available() else {"attn_implementation": "sdpa"},
)
```

Sources: [modules/whisper/insanely_fast_whisper_inference.py:22-202]()

## Implementation Comparison

| Feature | WhisperInference | FasterWhisperInference | InsanelyFastWhisperInference |
|---------|------------------|------------------------|------------------------------|
| **Base Library** | OpenAI Whisper | faster-whisper | HuggingFace Transformers |
| **Speed Optimization** | Baseline | Higher | Highest |
| **Memory Efficiency** | Baseline | Better | Best |
| **GPU Support** | CUDA | CUDA | CUDA, XPU (Intel GPU) |
| **Model Availability** | OpenAI models | OpenAI models + HF models | OpenAI models + Distilled models |
| **Special Features** | None | - | Flash Attention 2 support |

Sources: [modules/whisper/whisper_factory.py](), [modules/whisper/whisper_Inference.py](), [modules/whisper/faster_whisper_inference.py](), [modules/whisper/insanely_fast_whisper_inference.py]()

## Implementation Selection Logic

The `WhisperFactory` acts as a central point for creating the appropriate implementation based on the user's selection and hardware capabilities. For example, it automatically switches to `InsanelyFastWhisperInference` when Intel XPU is detected but `faster-whisper` is requested, since faster-whisper only supports CUDA.

```mermaid
classDiagram
    class WhisperFactory {
        +create_whisper_inference(whisper_type)
    }
    
    class WhisperImpl {
        <<enum>>
        WHISPER
        FASTER_WHISPER
        INSANELY_FAST_WHISPER
    }
    
    class BaseTranscriptionPipeline {
        <<abstract>>
        +transcribe()
        +update_model()
    }
    
    WhisperImpl <-- WhisperFactory
    WhisperFactory --> BaseTranscriptionPipeline : creates
```

Sources: [modules/whisper/whisper_factory.py:18-99]()

## Model Loading and Transcription Flow

The following diagram illustrates the typical flow for model loading and transcription using any of the Whisper implementations:

```mermaid
sequenceDiagram
    participant App
    participant WhisperFactory
    participant Implementation as WhisperImplementation
    
    App->>WhisperFactory: create_whisper_inference(type)
    WhisperFactory->>Implementation: create instance
    Implementation->>Implementation: initialize
    WhisperFactory-->>App: return implementation
    
    App->>Implementation: transcribe(audio, params)
    
    alt model not loaded or different model requested
        Implementation->>Implementation: update_model(model_size, compute_type)
    end
    
    Implementation->>Implementation: process audio
    Implementation-->>App: return segments, elapsed_time
```

Sources: [modules/whisper/whisper_factory.py](), [modules/whisper/whisper_Inference.py:29-87](), [modules/whisper/faster_whisper_inference.py:40-115](), [modules/whisper/insanely_fast_whisper_inference.py:40-114]()

## Usage Considerations

When choosing a Whisper implementation, consider the following:

- **WhisperInference**: Best for compatibility and when exact results matching original Whisper are needed
- **FasterWhisperInference**: Good balance of speed and accuracy; supports more models
- **InsanelyFastWhisperInference**: Best for maximum performance, especially with large files or when using Intel GPUs

The default implementation is `FasterWhisperInference` as it provides a good balance between performance and compatibility.

Sources: [modules/whisper/whisper_factory.py:93-99]()

---

# Page: Pipeline Parameters & Data Classes

# Pipeline Parameters & Data Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/default_parameters.yaml](configs/default_parameters.yaml)
- [modules/utils/constants.py](modules/utils/constants.py)
- [modules/whisper/base_transcription_pipeline.py](modules/whisper/base_transcription_pipeline.py)
- [modules/whisper/data_classes.py](modules/whisper/data_classes.py)

</details>



This document describes the data classes used for configuring and executing the transcription pipeline, as well as the data structures used to represent transcription results. These classes provide structured parameter passing between the Gradio UI, the configuration system, and the pipeline execution engine.

For information about the pipeline execution flow itself, see [Transcription Pipeline](#3). For details on specific processing modules that consume these parameters, see [Audio Processing Modules](#4).

## Overview

The parameter system is built around the `TranscriptionPipelineParams` container class, which aggregates four distinct parameter groups corresponding to different stages of the audio processing pipeline. All parameter classes inherit from `BaseParams`, which provides common serialization functionality required for Gradio integration.

```mermaid
graph TB
    subgraph "Parameter Classes"
        TPP["TranscriptionPipelineParams"]
        WP["WhisperParams"]
        VP["VadParams"]
        DP["DiarizationParams"]
        BP["BGMSeparationParams"]
        BASE["BaseParams<br/>(Abstract Base)"]
    end
    
    subgraph "Result Classes"
        SEG["Segment"]
        WORD["Word"]
    end
    
    subgraph "Configuration Sources"
        YAML["default_parameters.yaml"]
        GRADIO["Gradio UI Components"]
    end
    
    TPP --> WP
    TPP --> VP
    TPP --> DP
    TPP --> BP
    
    WP --> BASE
    VP --> BASE
    DP --> BASE
    BP --> BASE
    
    SEG --> WORD
    
    YAML -.loads defaults.-> TPP
    GRADIO -.user inputs.-> TPP
    
    TPP -.configures.-> SEG
```

**Sources:** [modules/whisper/data_classes.py:1-630]()

## BaseParams: Common Parameter Base Class

The `BaseParams` class provides the foundation for all parameter classes, implementing serialization methods required for integration with Gradio's component system.

| Method | Purpose |
|--------|---------|
| `to_dict()` | Converts parameters to dictionary format |
| `to_list()` | Converts parameters to list of values (for Gradio) |
| `from_list()` | Reconstructs parameter object from list |

The list-based serialization is necessary because Gradio's event handling system requires parameters to be passed as individual values rather than structured objects. See the [Gradio documentation issue](https://github.com/gradio-app/gradio/issues/2471) for technical background.

```mermaid
classDiagram
    class BaseParams {
        +to_dict() Dict
        +to_list() List
        +from_list(List) BaseParams
    }
    
    class WhisperParams {
        +model_size: str
        +lang: str
        +beam_size: int
        +temperature: float
        +...
    }
    
    class VadParams {
        +vad_filter: bool
        +threshold: float
        +min_speech_duration_ms: int
        +...
    }
    
    class DiarizationParams {
        +is_diarize: bool
        +diarization_device: str
        +hf_token: str
        +...
    }
    
    class BGMSeparationParams {
        +is_separate_bgm: bool
        +uvr_model_size: str
        +segment_size: int
        +...
    }
    
    BaseParams <|-- WhisperParams
    BaseParams <|-- VadParams
    BaseParams <|-- DiarizationParams
    BaseParams <|-- BGMSeparationParams
```

**Sources:** [modules/whisper/data_classes.py:71-84]()

## WhisperParams: Core Transcription Configuration

The `WhisperParams` class configures the Whisper model inference engine. It contains 42 parameters controlling model selection, language processing, decoding behavior, and optimization settings.

### Key Parameter Groups

**Model Selection & Language**
- `model_size`: Whisper model variant (e.g., "large-v2", "medium", "small")
- `lang`: Source language code or `None` for automatic detection
- `is_translate`: Enable end-to-end translation to English
- `compute_type`: Quantization level ("float16", "int8", "int16")

**Decoding Parameters**
- `beam_size`: Beam search width (default: 5)
- `temperature`: Sampling temperature (0.0 = greedy, >0 = sampling)
- `best_of`: Number of candidates when sampling (default: 5)
- `patience`: Beam search patience factor (default: 1.0)

**Quality Control Thresholds**
- `log_prob_threshold`: Average log probability threshold (default: -1.0)
- `no_speech_threshold`: Silence detection threshold (default: 0.6)
- `compression_ratio_threshold`: Gzip compression ratio threshold (default: 2.4)

**Timestamp & Text Processing**
- `word_timestamps`: Extract word-level timestamps (default: false)
- `chunk_length`: Audio segment length in seconds (default: 30)
- `max_new_tokens`: Maximum tokens per chunk
- `prepend_punctuations`: Punctuation merged with next word
- `append_punctuations`: Punctuation merged with previous word

### Implementation-Specific Parameters

The class includes parameters specific to certain Whisper implementations:

**faster-whisper only:**
- `length_penalty`: Exponential length penalty
- `repetition_penalty`: Token repetition penalty
- `no_repeat_ngram_size`: N-gram repetition prevention
- `hotwords`: Hint phrases for the model
- `hallucination_silence_threshold`: Silent period detection

**insanely-fast-whisper only:**
- `batch_size`: Parallel processing batch size

**Sources:** [modules/whisper/data_classes.py:258-342](), [modules/whisper/data_classes.py:362-578]()

### Parameter Validation

Two field validators ensure data integrity:

```mermaid
flowchart LR
    subgraph "lang Validator"
        LANG_IN["Input: lang value"]
        LANG_CHECK{"Is 'Automatic Detection'?"}
        LANG_NONE["Return None"]
        LANG_KEEP["Keep value"]
        
        LANG_IN --> LANG_CHECK
        LANG_CHECK -->|Yes| LANG_NONE
        LANG_CHECK -->|No| LANG_KEEP
    end
    
    subgraph "suppress_tokens Validator"
        SUP_IN["Input: suppress_tokens"]
        SUP_TYPE{"Type?"}
        SUP_STR["Parse string with ast.literal_eval"]
        SUP_LIST["Keep list"]
        SUP_VALID{"Valid List[int]?"}
        SUP_ERROR["Raise ValueError"]
        SUP_RETURN["Return list"]
        
        SUP_IN --> SUP_TYPE
        SUP_TYPE -->|str| SUP_STR
        SUP_TYPE -->|list| SUP_LIST
        SUP_STR --> SUP_VALID
        SUP_LIST --> SUP_VALID
        SUP_VALID -->|No| SUP_ERROR
        SUP_VALID -->|Yes| SUP_RETURN
    end
```

**Sources:** [modules/whisper/data_classes.py:343-361]()

## VadParams: Voice Activity Detection Configuration

The `VadParams` class configures the Silero VAD model, which filters non-speech segments from audio before transcription.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vad_filter` | bool | false | Enable VAD filtering |
| `threshold` | float | 0.5 | Speech probability threshold (0.0-1.0) |
| `min_speech_duration_ms` | int | 250 | Minimum speech chunk duration |
| `max_speech_duration_s` | float | inf | Maximum speech chunk duration |
| `min_silence_duration_ms` | int | 2000 | Minimum silence between chunks |
| `speech_pad_ms` | int | 400 | Padding added to each chunk side |

The parameters directly map to the `VadOptions` from the `faster-whisper` library, which is instantiated in the pipeline's `run()` method:

[modules/whisper/base_transcription_pipeline.py:153-159]()

**Sources:** [modules/whisper/data_classes.py:88-152]()

## DiarizationParams: Speaker Identification Configuration

The `DiarizationParams` class configures the pyannote-based speaker diarization system that assigns speaker labels to transcribed segments.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `is_diarize` | bool | false | Enable speaker diarization |
| `diarization_device` | str | "cuda" | Device for diarization model |
| `hf_token` | str | "" | Hugging Face authentication token |
| `enable_offload` | bool | true | Unload model after processing |

The `hf_token` is required for the initial download of pyannote models from Hugging Face. It can be provided via the parameter or the `HF_TOKEN` environment variable:

[modules/whisper/base_transcription_pipeline.py:195-196]()

**Sources:** [modules/whisper/data_classes.py:155-192]()

## BGMSeparationParams: Background Music Removal Configuration

The `BGMSeparationParams` class configures the UVR (Ultimate Vocal Remover) model for separating vocals from background music.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `is_separate_bgm` | bool | false | Enable BGM separation |
| `uvr_model_size` | str | "UVR-MDX-NET-Inst_HQ_4" | UVR model variant |
| `uvr_device` | str | "cuda" | Device for UVR model |
| `segment_size` | int | 256 | Segment size for processing |
| `save_file` | bool | false | Save separated audio files |
| `enable_offload` | bool | true | Unload model after processing |

Available UVR models include:
- `UVR-MDX-NET-Inst_HQ_4` (high quality, default)
- `UVR-MDX-NET-Inst_3` (alternative model)

**Sources:** [modules/whisper/data_classes.py:195-255]()

## TranscriptionPipelineParams: Container Class

The `TranscriptionPipelineParams` class aggregates all parameter groups into a single container, providing methods for batch serialization and deserialization.

```mermaid
graph TB
    subgraph "TranscriptionPipelineParams Structure"
        TPP["TranscriptionPipelineParams"]
        
        subgraph "Nested Parameters"
            WP["whisper: WhisperParams<br/>(42 fields)"]
            VP["vad: VadParams<br/>(6 fields)"]
            DP["diarization: DiarizationParams<br/>(4 fields)"]
            BP["bgm_separation: BGMSeparationParams<br/>(6 fields)"]
        end
    end
    
    TPP --> WP
    TPP --> VP
    TPP --> DP
    TPP --> BP
    
    subgraph "Serialization Methods"
        DICT["to_dict()"]
        LIST["to_list()"]
        FROM["from_list()"]
    end
    
    TPP -.uses.-> DICT
    TPP -.uses.-> LIST
    TPP -.uses.-> FROM
```

### List-Based Serialization for Gradio

The `to_list()` and `from_list()` methods implement bidirectional conversion between structured parameters and flat lists. This is required because Gradio event handlers receive component values as individual arguments.

```mermaid
flowchart LR
    subgraph "to_list Process"
        OBJ1["TranscriptionPipelineParams<br/>object"]
        W1["whisper.to_list()"]
        V1["vad.to_list()"]
        D1["diarization.to_list()"]
        B1["bgm_separation.to_list()"]
        CONCAT1["Concatenate lists"]
        FLAT1["Flat list<br/>(58 elements)"]
        
        OBJ1 --> W1
        OBJ1 --> V1
        OBJ1 --> D1
        OBJ1 --> B1
        W1 --> CONCAT1
        V1 --> CONCAT1
        D1 --> CONCAT1
        B1 --> CONCAT1
        CONCAT1 --> FLAT1
    end
    
    subgraph "from_list Process"
        FLAT2["Flat list<br/>(58 elements)"]
        SLICE_W["Extract whisper slice<br/>[0:42]"]
        SLICE_V["Extract vad slice<br/>[42:48]"]
        SLICE_D["Extract diarization slice<br/>[48:52]"]
        SLICE_B["Extract bgm_separation slice<br/>[52:58]"]
        RECON["Reconstruct<br/>TranscriptionPipelineParams"]
        
        FLAT2 --> SLICE_W
        FLAT2 --> SLICE_V
        FLAT2 --> SLICE_D
        FLAT2 --> SLICE_B
        SLICE_W --> RECON
        SLICE_V --> RECON
        SLICE_D --> RECON
        SLICE_B --> RECON
    end
```

The implementation uses field annotation counting to determine slice boundaries:

[modules/whisper/data_classes.py:608-629]()

**Sources:** [modules/whisper/data_classes.py:580-629]()

## Result Data Classes

### Segment Class

The `Segment` class represents a single transcribed segment with timing information and optional word-level details.

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Incremental segment identifier |
| `seek` | int | Seek offset in chunked audio |
| `text` | str | Transcribed text content |
| `start` | float | Start timestamp (seconds) |
| `end` | float | End timestamp (seconds) |
| `tokens` | List[int] | Token IDs from the model |
| `temperature` | float | Decoding temperature used |
| `avg_logprob` | float | Average log probability |
| `compression_ratio` | float | Text compression ratio |
| `no_speech_prob` | float | Probability of silence |
| `words` | List[Word] | Word-level timestamps |

The `from_faster_whisper()` class method converts `faster_whisper.transcribe.Segment` objects to the application's internal format:

[modules/whisper/data_classes.py:34-61]()

**Sources:** [modules/whisper/data_classes.py:21-62]()

### Word Class

The `Word` class represents word-level timing information when `word_timestamps=True`.

| Field | Type | Description |
|-------|------|-------------|
| `start` | float | Word start timestamp |
| `end` | float | Word end timestamp |
| `word` | str | Word text |
| `probability` | float | Word confidence score |

**Sources:** [modules/whisper/data_classes.py:64-69]()

## Parameter Flow Through the System

```mermaid
flowchart TB
    subgraph "Configuration Loading"
        YAML["default_parameters.yaml"]
        LOAD["load_yaml()"]
        CACHE["In-memory cache"]
        
        YAML --> LOAD
        LOAD --> CACHE
    end
    
    subgraph "UI Layer"
        GRADIO_COMP["Gradio Components"]
        USER_INPUT["User Input"]
        
        CACHE -.defaults.-> GRADIO_COMP
        USER_INPUT --> GRADIO_COMP
    end
    
    subgraph "Parameter Construction"
        FLAT_LIST["Flat parameter list<br/>(58 elements)"]
        FROM_LIST["TranscriptionPipelineParams.from_list()"]
        TPP_OBJ["TranscriptionPipelineParams<br/>object"]
        
        GRADIO_COMP --> FLAT_LIST
        FLAT_LIST --> FROM_LIST
        FROM_LIST --> TPP_OBJ
    end
    
    subgraph "Validation & Transformation"
        VALIDATE["validate_gradio_values()"]
        TPP_VALIDATED["Validated parameters"]
        
        TPP_OBJ --> VALIDATE
        VALIDATE --> TPP_VALIDATED
    end
    
    subgraph "Pipeline Execution"
        RUN["BaseTranscriptionPipeline.run()"]
        BGM["MusicSeparator.separate()"]
        VAD_RUN["SileroVAD.run()"]
        TRANSCRIBE["transcribe()"]
        DIAR["Diarizer.run()"]
        
        TPP_VALIDATED --> RUN
        RUN --> BGM
        RUN --> VAD_RUN
        RUN --> TRANSCRIBE
        RUN --> DIAR
    end
    
    subgraph "Result & Caching"
        RESULT["List[Segment]"]
        CACHE_PARAMS["cache_parameters()"]
        SAVE_YAML["save_yaml()"]
        
        RUN --> RESULT
        RUN --> CACHE_PARAMS
        CACHE_PARAMS --> SAVE_YAML
        SAVE_YAML --> YAML
    end
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:79-214](), [modules/whisper/base_transcription_pipeline.py:579-608]()

## Configuration File Structure

The `default_parameters.yaml` file provides default values for all parameters, organized by category:

```yaml
whisper:
  model_size: "large-v2"
  lang: "Automatic Detection"
  beam_size: 5
  temperature: 0
  # ... 42 fields total

vad:
  vad_filter: false
  threshold: 0.5
  # ... 6 fields total

diarization:
  is_diarize: false
  hf_token: ""
  # ... 4 fields total

bgm_separation:
  is_separate_bgm: false
  uvr_model_size: "UVR-MDX-NET-Inst_HQ_4"
  # ... 6 fields total
```

Configuration loading occurs at application startup and after each transcription to cache user preferences:

[modules/whisper/base_transcription_pipeline.py:580-608]()

**Sources:** [configs/default_parameters.yaml:1-68]()

## Gradio-Specific Value Handling

Gradio has limitations in displaying `None` values in UI components, requiring special placeholder values that are converted during validation.

| Placeholder Constant | Value | Used For |
|---------------------|-------|----------|
| `GRADIO_NONE_STR` | `""` | String fields that can be None |
| `GRADIO_NONE_NUMBER_MIN` | `0` | Numeric fields with None default |
| `GRADIO_NONE_NUMBER_MAX` | `9999` | Numeric fields representing infinity |
| `AUTOMATIC_DETECTION` | `"Automatic Detection"` | Language auto-detection placeholder |

The `validate_gradio_values()` method performs these conversions:

```mermaid
flowchart TD
    START["Input: TranscriptionPipelineParams"]
    
    subgraph "Language Validation"
        LANG_CHECK{"lang == AUTOMATIC_DETECTION?"}
        LANG_NONE["Set lang = None"]
        LANG_CODE["Convert to language code"]
    end
    
    subgraph "String Field Validation"
        STR_CHECK{"Field == GRADIO_NONE_STR?"}
        STR_NONE["Set field = None"]
        STR_KEEP["Keep value"]
    end
    
    subgraph "Numeric Field Validation"
        NUM_MIN_CHECK{"Field == GRADIO_NONE_NUMBER_MIN?"}
        NUM_MAX_CHECK{"Field == GRADIO_NONE_NUMBER_MAX?"}
        NUM_NONE["Set field = None"]
        NUM_INF["Set field = float('inf')"]
        NUM_KEEP["Keep value"]
    end
    
    END["Output: Validated parameters"]
    
    START --> LANG_CHECK
    LANG_CHECK -->|Yes| LANG_NONE
    LANG_CHECK -->|No| LANG_CODE
    LANG_NONE --> STR_CHECK
    LANG_CODE --> STR_CHECK
    
    STR_CHECK -->|Yes| STR_NONE
    STR_CHECK -->|No| STR_KEEP
    STR_NONE --> NUM_MIN_CHECK
    STR_KEEP --> NUM_MIN_CHECK
    
    NUM_MIN_CHECK -->|Yes| NUM_NONE
    NUM_MIN_CHECK -->|No| NUM_MAX_CHECK
    NUM_MAX_CHECK -->|Yes| NUM_INF
    NUM_MAX_CHECK -->|No| NUM_KEEP
    
    NUM_NONE --> END
    NUM_INF --> END
    NUM_KEEP --> END
```

Specific transformations performed:

1. **Language field**: `AUTOMATIC_DETECTION` string → `None`, otherwise convert to language code
2. **String fields**: `GRADIO_NONE_STR` → `None` for `initial_prompt`, `prefix`, `hotwords`
3. **Numeric minimum**: `GRADIO_NONE_NUMBER_MIN` → `None` for `max_new_tokens`, `hallucination_silence_threshold`, `language_detection_threshold`
4. **Numeric maximum**: `GRADIO_NONE_NUMBER_MAX` → `float('inf')` for `max_speech_duration_s`

**Sources:** [modules/whisper/base_transcription_pipeline.py:549-577](), [modules/utils/constants.py:1-7]()

## Gradio UI Component Generation

Each parameter class provides a `to_gradio_inputs()` class method that generates appropriate Gradio components with default values:

```mermaid
graph LR
    subgraph "WhisperParams.to_gradio_inputs()"
        WP_DEFAULTS["defaults: Dict"]
        WP_BASIC["Basic Components<br/>Dropdown, Checkbox"]
        WP_ADVANCED["Advanced Components<br/>42 fields"]
        WP_IMPL["Implementation-specific<br/>Components"]
        
        WP_DEFAULTS --> WP_BASIC
        WP_DEFAULTS --> WP_ADVANCED
        WP_DEFAULTS --> WP_IMPL
    end
    
    subgraph "VadParams.to_gradio_inputs()"
        VP_DEFAULTS["defaults: Dict"]
        VP_COMPONENTS["6 Components<br/>Checkbox + Sliders"]
        
        VP_DEFAULTS --> VP_COMPONENTS
    end
    
    subgraph "DiarizationParams.to_gradio_inputs()"
        DP_DEFAULTS["defaults: Dict"]
        DP_COMPONENTS["4 Components<br/>Checkbox + Dropdown + Textbox"]
        
        DP_DEFAULTS --> DP_COMPONENTS
    end
    
    subgraph "BGMSeparationParams.to_gradio_input()"
        BP_DEFAULTS["defaults: Dict"]
        BP_COMPONENTS["6 Components<br/>Checkbox + Dropdown + Number"]
        
        BP_DEFAULTS --> BP_COMPONENTS
    end
```

These methods are called during UI initialization to construct the Gradio interface, with default values loaded from the configuration file.

**Sources:** [modules/whisper/data_classes.py:118-152](), [modules/whisper/data_classes.py:168-192](), [modules/whisper/data_classes.py:217-255](), [modules/whisper/data_classes.py:362-578]()

---

# Page: Audio Processing Modules

# Audio Processing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/default_parameters.yaml](configs/default_parameters.yaml)
- [modules/utils/constants.py](modules/utils/constants.py)
- [modules/whisper/base_transcription_pipeline.py](modules/whisper/base_transcription_pipeline.py)
- [modules/whisper/data_classes.py](modules/whisper/data_classes.py)

</details>



This page documents the modular audio processing architecture in Whisper-WebUI. The system implements three pluggable processing modules that enhance transcription quality: Voice Activity Detection (VAD), Background Music Separation (BGM), and Speaker Diarization. Each module can be independently enabled or disabled, runs on configurable devices, and supports memory offloading.

For information about the core transcription pipeline that orchestrates these modules, see [Transcription Pipeline](#3).

## Modular Architecture Overview

The audio processing system is designed as a set of loosely-coupled modules that integrate with the `BaseTranscriptionPipeline`. Each module:

1. **Operates independently**: Can be enabled/disabled via configuration flags
2. **Manages its own resources**: Device selection and memory offloading
3. **Has a consistent interface**: Standardized `run()` and `offload()` methods
4. **Integrates at specific pipeline stages**: Pre-processing (VAD, BGM) or post-processing (Diarization)

The three processing modules are:

| Module | Stage | Primary Class | Enable Flag |
|--------|-------|---------------|-------------|
| Voice Activity Detection | Pre-processing | `SileroVAD` | `VadParams.vad_filter` |
| Background Music Separation | Pre-processing | `MusicSeparator` | `BGMSeparationParams.is_separate_bgm` |
| Speaker Diarization | Post-processing | `Diarizer` | `DiarizationParams.is_diarize` |

### Module Integration in BaseTranscriptionPipeline.run()

```mermaid
flowchart TB
    Audio["audio: Union[str, BinaryIO, np.ndarray]"]
    Params["TranscriptionPipelineParams"]
    
    Audio --> CheckBGM{"bgm_params.is_separate_bgm?"}
    Params --> CheckBGM
    
    CheckBGM -->|"True"| BGMSep["music_separator.separate()"]
    CheckBGM -->|"False"| CheckVAD
    BGMSep --> OffloadBGM{"bgm_params.enable_offload?"}
    OffloadBGM -->|"True"| BGMOffload["music_separator.offload()"]
    OffloadBGM -->|"False"| CheckVAD
    BGMOffload --> CheckVAD
    
    CheckVAD{"vad_params.vad_filter?"}
    CheckVAD -->|"True"| VADRun["vad.run()"]
    CheckVAD -->|"False"| Transcribe
    VADRun --> Transcribe["transcribe()"]
    
    Transcribe --> OffloadWhisper{"whisper_params.enable_offload?"}
    OffloadWhisper -->|"True"| WhisperOffload["offload()"]
    OffloadWhisper -->|"False"| RestoreVAD
    WhisperOffload --> RestoreVAD
    
    RestoreVAD{"vad_params.vad_filter?"}
    RestoreVAD -->|"True"| VADRestore["vad.restore_speech_timestamps()"]
    RestoreVAD -->|"False"| CheckDiar
    VADRestore --> CheckDiar
    
    CheckDiar{"diarization_params.is_diarize?"}
    CheckDiar -->|"True"| DiarRun["diarizer.run()"]
    CheckDiar -->|"False"| Result
    DiarRun --> OffloadDiar{"diarization_params.enable_offload?"}
    OffloadDiar -->|"True"| DiarOffload["diarizer.offload()"]
    OffloadDiar -->|"False"| Result
    DiarOffload --> Result
    
    Result["List[Segment], elapsed_time"]
```

Sources: [modules/whisper/base_transcription_pipeline.py:79-214]()

## Module Initialization and Lifecycle

All three processing modules are initialized in `BaseTranscriptionPipeline.__init__()` and remain available throughout the pipeline's lifetime. Modules are invoked conditionally based on parameter flags.

### Module Initialization in BaseTranscriptionPipeline

```mermaid
classDiagram
    class BaseTranscriptionPipeline {
        +str model_dir
        +str output_dir
        +Diarizer diarizer
        +SileroVAD vad
        +MusicSeparator music_separator
        +__init__(model_dir, diarization_model_dir, uvr_model_dir, output_dir)
        +run(audio, progress, file_format, add_timestamp, progress_callback, *pipeline_params)
        +offload()
    }
    
    class SileroVAD {
        +run(audio, vad_parameters, progress)
        +restore_speech_timestamps(segments, speech_chunks)
    }
    
    class MusicSeparator {
        +str model_dir
        +str output_dir
        +separate(audio, model_name, device, segment_size, save_file, progress)
        +offload()
    }
    
    class Diarizer {
        +str model_dir
        +run(audio, use_auth_token, transcribed_result, device)
        +offload()
    }
    
    BaseTranscriptionPipeline --* SileroVAD : line 46
    BaseTranscriptionPipeline --* MusicSeparator : lines 47-50
    BaseTranscriptionPipeline --* Diarizer : lines 43-45
```

Sources: [modules/whisper/base_transcription_pipeline.py:32-51]()

The initialization pattern ensures all modules are ready for immediate use while memory consumption remains minimal until models are actually loaded during processing.

## Enable/Disable Flags

Each processing module is controlled by a boolean flag in its corresponding parameter class. These flags determine whether the module is invoked during pipeline execution.

| Module | Parameter Class | Enable Flag | Default | Line Reference |
|--------|----------------|-------------|---------|----------------|
| VAD | `VadParams` | `vad_filter` | `False` | [modules/whisper/data_classes.py:90]() |
| BGM Separation | `BGMSeparationParams` | `is_separate_bgm` | `False` | [modules/whisper/data_classes.py:197]() |
| Diarization | `DiarizationParams` | `is_diarize` | `False` | [modules/whisper/data_classes.py:157]() |

### Conditional Execution Pattern

The `BaseTranscriptionPipeline.run()` method uses these flags to determine module execution:

```python
# BGM Separation check at line 127
if bgm_params.is_separate_bgm:
    music, audio, _ = self.music_separator.separate(...)

# VAD check at line 151
if vad_params.vad_filter:
    vad_processed, speech_chunks = self.vad.run(...)

# Diarization check at line 191
if diarization_params.is_diarize:
    result, elapsed_time_diarization = self.diarizer.run(...)
```

Sources: [modules/whisper/base_transcription_pipeline.py:127-200]()

This conditional execution ensures that disabled modules impose zero computational overhead. The module instances remain initialized but dormant until explicitly enabled.

## Device Management

Each processing module supports explicit device configuration, allowing fine-grained control over hardware utilization. This is particularly important for managing GPU memory across multiple models.

### Device Configuration Parameters

| Module | Parameter Class | Device Parameter | Default | Line Reference |
|--------|----------------|------------------|---------|----------------|
| BGM Separation | `BGMSeparationParams` | `uvr_device` | `"cuda"` | [modules/whisper/data_classes.py:202]() |
| Diarization | `DiarizationParams` | `diarization_device` | `"cuda"` | [modules/whisper/data_classes.py:158]() |

Note: `SileroVAD` does not expose a device parameter as it runs on the same device as the pipeline.

### Device Selection in BaseTranscriptionPipeline.run()

Devices are specified when invoking module methods:

```python
# BGM separation device selection at line 128-132
music, audio, _ = self.music_separator.separate(
    audio=audio,
    model_name=bgm_params.uvr_model_size,
    device=bgm_params.uvr_device,  # Device specified here
    segment_size=bgm_params.segment_size,
    ...
)

# Diarization device selection at line 193-197
result, elapsed_time_diarization = self.diarizer.run(
    audio=origin_audio,
    use_auth_token=diarization_params.hf_token,
    transcribed_result=result,
    device=diarization_params.diarization_device  # Device specified here
)
```

Sources: [modules/whisper/base_transcription_pipeline.py:128-197]()

### Available Device Options

The system supports multiple device types detected at runtime:

- `"cuda"`: NVIDIA GPU via CUDA
- `"xpu"`: Intel GPU via XPU
- `"cpu"`: CPU processing
- `"mps"`: Apple Metal Performance Shaders (with sparse tensor support check)

Device detection is implemented in `BaseTranscriptionPipeline.get_device()` at lines 509-520.

Sources: [modules/whisper/base_transcription_pipeline.py:509-537]()

## Model Offloading Strategy

Model offloading is a critical memory management technique that frees GPU/device memory by unloading models after use. All three processing modules support offloading through dedicated `offload()` methods.

### Offloading Parameters

Each parameter class includes an `enable_offload` flag:

| Module | Offload Flag | Default | Line Reference |
|--------|--------------|---------|----------------|
| Whisper | `WhisperParams.enable_offload` | `True` | [modules/whisper/data_classes.py:338-341]() |
| BGM Separation | `BGMSeparationParams.enable_offload` | `True` | [modules/whisper/data_classes.py:212-215]() |
| Diarization | `DiarizationParams.enable_offload` | `True` | [modules/whisper/data_classes.py:163-166]() |

### Offloading Execution Flow

```mermaid
flowchart LR
    BGMSep["music_separator.separate()"]
    BGMCheck{"bgm_params.enable_offload?"}
    BGMOffload["music_separator.offload()"]
    
    Transcribe["transcribe()"]
    WhisperCheck{"whisper_params.enable_offload?"}
    WhisperOffload["BaseTranscriptionPipeline.offload()"]
    
    DiarRun["diarizer.run()"]
    DiarCheck{"diarization_params.enable_offload?"}
    DiarOffload["diarizer.offload()"]
    
    BGMSep --> BGMCheck
    BGMCheck -->|"True"| BGMOffload
    BGMCheck -->|"False"| Transcribe
    BGMOffload --> Transcribe
    
    Transcribe --> WhisperCheck
    WhisperCheck -->|"True"| WhisperOffload
    WhisperCheck -->|"False"| DiarRun
    WhisperOffload --> DiarRun
    
    DiarRun --> DiarCheck
    DiarCheck -->|"True"| DiarOffload
    DiarCheck -->|"False"| End["Return result"]
    DiarOffload --> End
```

Sources: [modules/whisper/base_transcription_pipeline.py:145-200]()

### BaseTranscriptionPipeline.offload() Implementation

The `offload()` method in `BaseTranscriptionPipeline` handles Whisper model cleanup and device-specific memory clearing:

```python
# Lines 467-479
def offload(self):
    """Offload the model and free up the memory"""
    if self.model is not None:
        del self.model
        self.model = None
    if self.device == "cuda":
        torch.cuda.empty_cache()
        torch.cuda.reset_max_memory_allocated()
    if self.device == "xpu":
        torch.xpu.empty_cache()
        torch.xpu.reset_accumulated_memory_stats()
        torch.xpu.reset_peak_memory_stats()
    gc.collect()
```

Sources: [modules/whisper/base_transcription_pipeline.py:467-479]()

This offloading strategy allows processing large batches or long audio files without exhausting device memory, at the cost of model reload overhead for subsequent operations.

## Module-Specific Details

### Voice Activity Detection (SileroVAD)

The `SileroVAD` module uses the Silero VAD model to filter out non-speech segments. It operates in two phases: detection and timestamp restoration.

#### VadParams Configuration

| Parameter | Type | Default | Description | Line Reference |
|-----------|------|---------|-------------|----------------|
| `vad_filter` | `bool` | `False` | Enable/disable VAD | [modules/whisper/data_classes.py:90]() |
| `threshold` | `float` | `0.5` | Speech probability threshold (0.0-1.0) | [modules/whisper/data_classes.py:91-96]() |
| `min_speech_duration_ms` | `int` | `250` | Discard chunks shorter than this | [modules/whisper/data_classes.py:97-101]() |
| `max_speech_duration_s` | `float` | `inf` | Maximum speech chunk duration | [modules/whisper/data_classes.py:102-106]() |
| `min_silence_duration_ms` | `int` | `2000` | Silence duration to split chunks | [modules/whisper/data_classes.py:107-111]() |
| `speech_pad_ms` | `int` | `400` | Padding on each side of chunks | [modules/whisper/data_classes.py:112-116]() |

Sources: [modules/whisper/data_classes.py:88-152]()

#### VAD Processing Flow

```python
# Detection phase (lines 161-170)
vad_processed, speech_chunks = self.vad.run(
    audio=audio,
    vad_parameters=vad_options,
    progress=progress
)

# Restoration phase (lines 182-189)
restored_result = self.vad.restore_speech_timestamps(
    segments=result,
    speech_chunks=speech_chunks,
)
```

The restoration phase maps transcription timestamps back to the original audio timeline, accounting for removed silence.

Sources: [modules/whisper/base_transcription_pipeline.py:151-189]()

### Background Music Separation (MusicSeparator)

The `MusicSeparator` module uses UVR (Ultimate Vocal Remover) models to separate vocals from instrumental tracks.

#### BGMSeparationParams Configuration

| Parameter | Type | Default | Description | Line Reference |
|-----------|------|---------|-------------|----------------|
| `is_separate_bgm` | `bool` | `False` | Enable/disable BGM separation | [modules/whisper/data_classes.py:197]() |
| `uvr_model_size` | `str` | `"UVR-MDX-NET-Inst_HQ_4"` | Model selection | [modules/whisper/data_classes.py:198-201]() |
| `uvr_device` | `str` | `"cuda"` | Processing device | [modules/whisper/data_classes.py:202]() |
| `segment_size` | `int` | `256` | Segment size for processing | [modules/whisper/data_classes.py:203-207]() |
| `save_file` | `bool` | `False` | Save separated audio files | [modules/whisper/data_classes.py:208-211]() |
| `enable_offload` | `bool` | `True` | Offload model after use | [modules/whisper/data_classes.py:212-215]() |

Sources: [modules/whisper/data_classes.py:195-255]()

#### Audio Resampling After BGM Separation

After BGM separation, the pipeline resamples the audio to 16kHz (Whisper's expected sample rate):

```python
# Lines 137-143
if audio.ndim >= 2:
    audio = audio.mean(axis=1)  # Convert to mono
    if self.music_separator.audio_info is None:
        origin_sample_rate = 16000
    else:
        origin_sample_rate = self.music_separator.audio_info.sample_rate
    audio = self.resample_audio(audio=audio, original_sample_rate=origin_sample_rate)
```

Sources: [modules/whisper/base_transcription_pipeline.py:137-143]()

### Speaker Diarization (Diarizer)

The `Diarizer` module uses PyAnnote models to identify and label different speakers in the audio.

#### DiarizationParams Configuration

| Parameter | Type | Default | Description | Line Reference |
|-----------|------|---------|-------------|----------------|
| `is_diarize` | `bool` | `False` | Enable/disable diarization | [modules/whisper/data_classes.py:157]() |
| `diarization_device` | `str` | `"cuda"` | Processing device | [modules/whisper/data_classes.py:158]() |
| `hf_token` | `str` | `""` | HuggingFace token for model access | [modules/whisper/data_classes.py:159-162]() |
| `enable_offload` | `bool` | `True` | Offload model after use | [modules/whisper/data_classes.py:163-166]() |

Sources: [modules/whisper/data_classes.py:155-192]()

#### Diarization Execution

Diarization runs as a post-processing step using the original (unfiltered) audio:

```python
# Lines 193-197
result, elapsed_time_diarization = self.diarizer.run(
    audio=origin_audio,  # Uses original, not VAD-filtered audio
    use_auth_token=diarization_params.hf_token if diarization_params.hf_token else os.environ.get("HF_TOKEN"),
    transcribed_result=result,
    device=diarization_params.diarization_device
)
```

The `origin_audio` is preserved at line 149 before VAD processing specifically for diarization use.

Sources: [modules/whisper/base_transcription_pipeline.py:149-197]()

## Parameter Serialization and Gradio Integration

The module parameters must be serialized to lists for Gradio compatibility, then deserialized back to structured objects in the pipeline.

### TranscriptionPipelineParams Structure

The `TranscriptionPipelineParams` class aggregates all module parameters:

```python
class TranscriptionPipelineParams(BaseModel):
    whisper: WhisperParams = Field(default_factory=WhisperParams)
    vad: VadParams = Field(default_factory=VadParams)
    diarization: DiarizationParams = Field(default_factory=DiarizationParams)
    bgm_separation: BGMSeparationParams = Field(default_factory=BGMSeparationParams)
```

Sources: [modules/whisper/data_classes.py:580-585]()

### Serialization Flow

```mermaid
flowchart LR
    subgraph "Gradio UI Components"
        UI1["VadParams.to_gradio_inputs()"]
        UI2["BGMSeparationParams.to_gradio_input()"]
        UI3["DiarizationParams.to_gradio_inputs()"]
        UI4["WhisperParams.to_gradio_inputs()"]
    end
    
    subgraph "Parameter Collection"
        List["List of values from UI"]
    end
    
    subgraph "Deserialization"
        FromList["TranscriptionPipelineParams.from_list()"]
        Whisper["WhisperParams.from_list()"]
        VAD["VadParams.from_list()"]
        Diar["DiarizationParams.from_list()"]
        BGM["BGMSeparationParams.from_list()"]
    end
    
    subgraph "Pipeline Execution"
        Run["BaseTranscriptionPipeline.run()"]
    end
    
    UI1 --> List
    UI2 --> List
    UI3 --> List
    UI4 --> List
    
    List --> FromList
    FromList --> Whisper
    FromList --> VAD
    FromList --> Diar
    FromList --> BGM
    
    Whisper --> Run
    VAD --> Run
    Diar --> Run
    BGM --> Run
```

Sources: [modules/whisper/data_classes.py:596-629]()

### List Serialization Methods

Each parameter class implements `to_list()` and `from_list()` methods:

```python
# to_list() at lines 77-78
def to_list(self) -> List:
    return list(self.model_dump().values())

# from_list() at lines 80-83
@classmethod
def from_list(cls, data_list: List) -> 'BaseParams':
    field_names = list(cls.model_fields.keys())
    return cls(**dict(zip(field_names, data_list)))
```

The `TranscriptionPipelineParams.from_list()` method deserializes the concatenated list by splitting it based on annotation counts of each parameter class.

Sources: [modules/whisper/data_classes.py:71-83](), [modules/whisper/data_classes.py:608-629]()

## Configuration Parameters

The default parameters for each audio processing component are loaded from a YAML configuration file. These parameters can be modified through the UI, and the updated values are cached back to the configuration file for future use.

```python
# Example of parameter caching in BaseTranscriptionPipeline
@staticmethod
def cache_parameters(
    params: TranscriptionPipelineParams,
    file_format: str = "SRT",
    add_timestamp: bool = True
):
    """Cache parameters to the yaml file"""
    cached_params = load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)
    param_to_cache = params.to_dict()
    
    cached_yaml = {**cached_params, **param_to_cache}
    cached_yaml["whisper"]["add_timestamp"] = add_timestamp
    cached_yaml["whisper"]["file_format"] = file_format
    
    # Additional parameter processing...
    
    if cached_yaml is not None and cached_yaml:
        save_yaml(cached_yaml, DEFAULT_PARAMETERS_CONFIG_PATH)
```

Sources: [modules/whisper/base_transcription_pipeline.py:580-607]()

---

# Page: Voice Activity Detection (VAD)

# Voice Activity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/default_parameters.yaml](configs/default_parameters.yaml)
- [modules/vad/__init__.py](modules/vad/__init__.py)
- [modules/vad/silero_vad.py](modules/vad/silero_vad.py)

</details>



Voice Activity Detection (VAD) is a preprocessing technique that identifies speech segments within audio, filtering out silence and non-speech audio. In the Whisper-WebUI system, VAD significantly improves transcription quality and processing efficiency by allowing the model to focus only on relevant speech sections.

For information about other audio processing components such as background music separation, see [Background Music Separation](#4.2), and for speaker diarization, see [Speaker Diarization](#4.3).

## Overview

The Whisper-WebUI implements VAD using the Silero VAD model, which is a deep learning-based voice activity detector. This implementation efficiently processes audio files to:

1. Detect and extract segments containing speech
2. Remove silence, background noise, and non-speech segments
3. Reduce the total audio processing time by eliminating irrelevant segments
4. Preserve timestamp information for accurate subtitle generation

## VAD in the Processing Pipeline

VAD serves as an optional preprocessing step in the overall transcription workflow:

```mermaid
flowchart LR
    subgraph "Transcription Pipeline"
        direction LR
        Input["Audio Input"] --> VADDecision{"Use VAD?"}
        VADDecision -->|"Yes"| VADProcess["SileroVAD Processing"]
        VADDecision -->|"No"| DirectTranscribe["Direct Transcription"]
        VADProcess --> WhisperModel["Whisper Model"]
        DirectTranscribe --> WhisperModel
        WhisperModel --> TimestampRestore["Restore Original Timestamps"]
        TimestampRestore --> Output["Transcription Output"]
    end
```

Sources: [modules/vad/silero_vad.py:21-67](). [modules/vad/silero_vad.py:246-276]()

## SileroVAD Implementation

The `SileroVAD` class provides the core voice activity detection functionality:

```mermaid
classDiagram
    class SileroVAD {
        +sampling_rate: int
        +window_size_samples: int
        +model: VADModel
        +run(audio, vad_parameters, progress)
        +get_speech_timestamps(audio, vad_options, progress)
        +update_model()
        +collect_chunks(audio, chunks)
        +restore_speech_timestamps(segments, speech_chunks, sampling_rate)
    }
```

Sources: [modules/vad/silero_vad.py:15-20](), [modules/vad/silero_vad.py:212-214]()

### VAD Processing Flow

The internal process of voice activity detection follows this sequence:

```mermaid
flowchart TD
    Start["Start VAD Process"] --> LoadModel["Load Silero VAD Model"]
    LoadModel --> ProcessAudio["Process Audio in Windows"]
    ProcessAudio --> DetectSpeech["Detect Speech Probabilities"]
    DetectSpeech --> ApplyThresholds["Apply Threshold Filters"]
    ApplyThresholds --> IdentifyChunks["Identify Speech Chunks"]
    IdentifyChunks --> ApplyPadding["Apply Speech Padding"]
    ApplyPadding --> ExtractSegments["Extract Speech Segments"]
    ExtractSegments --> ConcatenateChunks["Concatenate Speech Chunks"]
    ConcatenateChunks --> End["Return Processed Audio & Timestamps"]
```

Sources: [modules/vad/silero_vad.py:69-210]()

## Key Components

### 1. VAD Model Initialization

The Silero VAD model is loaded on demand and operates at a 16kHz sampling rate with a window size of 512 samples.

```python
def __init__(self):
    self.sampling_rate = 16000
    self.window_size_samples = 512
    self.model = None

def update_model(self):
    self.model = get_vad_model()
```

Sources: [modules/vad/silero_vad.py:15-20](), [modules/vad/silero_vad.py:212-214]()

### 2. Speech Detection Algorithm

The core algorithm slides through the audio with a window, calculating speech probabilities for each segment. It identifies speech chunks based on configurable thresholds:

```mermaid
flowchart LR
    subgraph "Speech Detection Process"
        Audio["Audio Signal"] --> Windows["Window Segmentation"]
        Windows --> Probabilities["Speech Probability Calculation"]
        Probabilities --> Thresholding["Apply Thresholds"]
        Thresholding --> ChunkIdentification["Identify Speech Chunks"]
    end
```

Sources: [modules/vad/silero_vad.py:69-210]()

### 3. VAD Parameters

The detection behavior is controlled by several key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `threshold` | Probability threshold for speech detection | 0.5 |
| `neg_threshold` | Threshold for non-speech detection | threshold - 0.15 |
| `min_speech_duration_ms` | Minimum duration for a valid speech segment | 250ms |
| `max_speech_duration_s` | Maximum duration for a single speech segment | 30s |
| `min_silence_duration_ms` | Minimum silence duration to split segments | 100ms |
| `speech_pad_ms` | Padding added to speech segments | 30ms |

Sources: [modules/vad/silero_vad.py:94-109]()

### 4. Timestamp Mapping

A critical feature of the VAD system is its ability to preserve original timestamps. After processing, the system can map the timestamps of the transcribed segments back to their positions in the original audio:

```mermaid
flowchart LR
    subgraph "Timestamp Restoration Process"
        direction LR
        Segments["Transcription Segments"] --> TSMap["SpeechTimestampsMap"]
        SpeechChunks["Speech Chunks"] --> TSMap
        TSMap --> ProcessSegments["Process Each Segment"]
        ProcessSegments --> ProcessWords["Process Word Timestamps"]
        ProcessWords --> MappedSegments["Segments with Original Timestamps"]
    end
```

Sources: [modules/vad/silero_vad.py:246-276]()

## Integration with Transcription Pipeline

The VAD component is integrated into the transcription pipeline as follows:

1. The main application calls `SileroVAD.run()` with the input audio and VAD parameters
2. VAD processes the audio and returns:
   - Processed audio containing only speech segments
   - A list of speech chunks with original timestamps
3. The processed audio is passed to the Whisper model for transcription
4. After transcription, `restore_speech_timestamps()` maps the transcribed segments back to their original positions

Sources: [modules/vad/silero_vad.py:21-67](), [modules/vad/silero_vad.py:246-276]()

## Benefits of VAD in Whisper-WebUI

1. **Improved Accuracy**: By removing non-speech audio, the transcription model focuses only on relevant segments
2. **Faster Processing**: Reducing audio length leads to faster transcription
3. **Memory Efficiency**: Processing smaller audio chunks requires less memory
4. **Better Handling of Silence**: Prevents the model from hallucinating text during silent periods
5. **Enhanced Timestamp Accuracy**: More precise subtitle timing in the final output

## Technical Implementation Details

The VAD functionality relies on the following key methods:

1. **`run()`**: Main entry point that processes audio with VAD parameters and returns processed audio with speech chunks
2. **`get_speech_timestamps()`**: Identifies speech segments in the audio using the Silero model
3. **`collect_chunks()`**: Concatenates the detected speech segments into a single audio array
4. **`restore_speech_timestamps()`**: Maps transcription timestamps back to the original audio timeline

Sources: [modules/vad/silero_vad.py:21-67](), [modules/vad/silero_vad.py:69-210](), [modules/vad/silero_vad.py:215-221](), [modules/vad/silero_vad.py:246-276]()

## Usage Considerations

1. VAD is particularly beneficial for:
   - Audio with significant silent periods
   - Recordings in noisy environments
   - Long-form content with intermittent speech
   
2. Optimal parameter tuning:
   - Higher `threshold` values increase precision but may miss softer speech
   - Lower `threshold` values increase recall but may include non-speech
   - `min_speech_duration_ms` filters out brief noises
   - `speech_pad_ms` prevents cutting off the beginning/end of utterances

3. The VAD process is configurable through the web interface, allowing users to adjust parameters based on their specific audio characteristics.

---

# Page: Background Music Separation

# Background Music Separation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/tests/test_backend_bgm_separation.py](backend/tests/test_backend_bgm_separation.py)
- [configs/default_parameters.yaml](configs/default_parameters.yaml)
- [modules/utils/files_manager.py](modules/utils/files_manager.py)
- [modules/uvr/music_separator.py](modules/uvr/music_separator.py)
- [tests/test_config.py](tests/test_config.py)

</details>



## Purpose and Scope

This document covers the background music (BGM) separation system in Whisper-WebUI, which uses Ultimate Vocal Remover (UVR) models to separate audio into instrumental and vocal components. The `MusicSeparator` class provides both synchronous processing for direct audio separation and asynchronous processing through the backend API. This module operates as a pre-processing step in the transcription pipeline to improve speech recognition accuracy by isolating vocals from background music.

For information about other audio pre-processing modules, see [Voice Activity Detection](#4.1). For post-processing speaker identification, see [Speaker Diarization](#4.3). For the overall pipeline architecture, see [Transcription Pipeline](#3).

## MusicSeparator Class Architecture

The `MusicSeparator` class serves as the core interface for BGM separation functionality. It manages UVR model lifecycle, device selection, and audio processing operations.

```mermaid
classDiagram
    class MusicSeparator {
        +MDX model
        +str device
        +list available_devices
        +str model_dir
        +str output_dir
        +audio_info
        +list available_models
        +str default_model
        +dict model_config
        +update_model(model_name, device, segment_size)
        +separate(audio, model_name, device, segment_size, save_file, progress)
        +separate_files(files, model_name, device, segment_size, save_file, progress)
        +get_device()
        +offload()
        +cache_parameters(model_size, segment_size)
    }
    
    class MDX {
        +str name
        +dict other_metadata
        +str device
        +logger
        +str model_dir
        +int sample_rate
        +__call__(audio)
    }
    
    class UVRConfig {
        +bool is_separate_bgm
        +str uvr_model_size
        +int segment_size
        +bool save_file
        +bool enable_offload
    }
    
    MusicSeparator --> MDX : "instantiates"
    MusicSeparator --> UVRConfig : "reads from"
    
    note for MusicSeparator "Located in modules/uvr/music_separator.py"
    note for UVRConfig "Configured in configs/default_parameters.yaml"
```

**Sources:** [modules/uvr/music_separator.py:28-48](), [configs/default_parameters.yaml:49-54]()

## Model Selection and Configuration

The BGM separation system supports multiple UVR model architectures, with MDX models as the primary implementation. The system defaults to the `UVR-MDX-NET-Inst_HQ_4` model for high-quality instrumental separation.

### Available Models

| Model Name | Purpose | Quality Level |
|-----------|---------|---------------|
| `UVR-MDX-NET-Inst_HQ_4` | High-quality instrumental separation | High (default) |
| `UVR-MDX-NET-Inst_3` | Standard quality instrumental separation | Standard |

The model configuration includes two key parameters:

- **segment_size**: Size of audio segments for processing (default: 256). Larger segments require more memory but may improve separation quality.
- **split**: Boolean flag enabling audio splitting for processing (default: `true`).

```mermaid
graph LR
    subgraph "Model Configuration"
        CONFIG["model_config dict"]
        SEG["segment: int"]
        SPLIT["split: bool"]
    end
    
    subgraph "Model Initialization"
        MDX_CLASS["MDX class"]
        NAME["name parameter"]
        METADATA["other_metadata"]
        DEVICE["device parameter"]
        MODEL_DIR["model_dir path"]
    end
    
    CONFIG --> SEG
    CONFIG --> SPLIT
    CONFIG --> METADATA
    
    NAME --> MDX_CLASS
    METADATA --> MDX_CLASS
    DEVICE --> MDX_CLASS
    MODEL_DIR --> MDX_CLASS
    
    MDX_CLASS --> MODEL["Loaded MDX Model"]
```

The model is lazy-loaded and only instantiated when separation is requested. The system checks if model reinitialization is needed by comparing the current model name, configuration, sample rate, and device against the requested parameters.

**Sources:** [modules/uvr/music_separator.py:42-48](), [modules/uvr/music_separator.py:50-74](), [modules/uvr/music_separator.py:115-131]()

## Device Management

The `MusicSeparator` implements automatic device detection with support for multiple acceleration backends:

```mermaid
flowchart TD
    START["get_device()"]
    CHECK_CUDA{"torch.cuda.is_available()"}
    CHECK_XPU{"torch.xpu.is_available()"}
    CHECK_MPS{"torch.backends.mps.is_available()"}
    
    CUDA["return 'cuda'"]
    XPU["return 'xpu'"]
    MPS["return 'mps'"]
    CPU["return 'cpu'"]
    
    START --> CHECK_CUDA
    CHECK_CUDA -->|true| CUDA
    CHECK_CUDA -->|false| CHECK_XPU
    CHECK_XPU -->|true| XPU
    CHECK_XPU -->|false| CHECK_MPS
    CHECK_MPS -->|true| MPS
    CHECK_MPS -->|false| CPU
```

### Supported Devices

| Device Type | Availability Check | Use Case |
|------------|-------------------|----------|
| `cuda` | `torch.cuda.is_available()` | NVIDIA GPU acceleration |
| `xpu` | `torch.xpu.is_available()` | Intel GPU acceleration |
| `mps` | `torch.backends.mps.is_available()` | Apple Silicon GPU acceleration |
| `cpu` | Default fallback | No hardware acceleration |

The device can be explicitly specified in the `separate()` method or automatically detected during initialization. The model offloading mechanism releases GPU memory after processing by clearing the model and emptying the device cache.

**Sources:** [modules/uvr/music_separator.py:33-34](), [modules/uvr/music_separator.py:170-179](), [modules/uvr/music_separator.py:181-194]()

## Audio Input Handling

The `separate()` method accepts two input types: file paths (strings) or audio arrays (numpy arrays). The input type determines the processing workflow and output naming strategy.

```mermaid
flowchart TD
    SEPARATE["separate(audio, ...)"]
    CHECK_TYPE{"isinstance(audio, str)"}
    
    subgraph "File Path Input"
        FILE_PATH["Extract filename"]
        CHECK_VIDEO{"is_video(audio)"}
        LOAD_VIDEO["load_audio()"]
        LOAD_AUDIO["torchaudio.info()"]
        FILE_SR["Get sample_rate from audio_info"]
        FILE_NAME["Use original filename"]
    end
    
    subgraph "Array Input"
        TIMESTAMP["Generate timestamp"]
        ARRAY_SR["sample_rate = 16000"]
        ARRAY_NAME["filename = 'UVR-{timestamp}'"]
    end
    
    PROCESS["Process audio with MDX model"]
    
    SEPARATE --> CHECK_TYPE
    CHECK_TYPE -->|true| FILE_PATH
    CHECK_TYPE -->|false| TIMESTAMP
    
    FILE_PATH --> CHECK_VIDEO
    CHECK_VIDEO -->|true| LOAD_VIDEO
    CHECK_VIDEO -->|false| LOAD_AUDIO
    LOAD_VIDEO --> FILE_SR
    LOAD_AUDIO --> FILE_SR
    FILE_SR --> FILE_NAME
    
    TIMESTAMP --> ARRAY_SR
    ARRAY_SR --> ARRAY_NAME
    
    FILE_NAME --> PROCESS
    ARRAY_NAME --> PROCESS
```

### File Path Input Processing

When a file path is provided [modules/uvr/music_separator.py:100-109]():

1. Extract the base filename and extension
2. Check if the file is a video using `is_video()` from `files_manager`
3. For video files: Load audio using `load_audio()` with fixed 16kHz sample rate
4. For audio files: Extract sample rate using `torchaudio.info()`
5. Use the original filename for output

### Array Input Processing

When a numpy array is provided [modules/uvr/music_separator.py:110-113]():

1. Generate timestamp in format `MMDDHHMISS`
2. Set fixed sample rate to 16000 Hz
3. Create output filename as `UVR-{timestamp}`

**Sources:** [modules/uvr/music_separator.py:76-146](), [modules/utils/files_manager.py:95-97]()

## Separation Process Workflow

The separation process involves model initialization, audio processing, and optional file saving. The workflow dynamically handles model updates based on parameter changes.

```mermaid
sequenceDiagram
    participant Client
    participant MusicSeparator
    participant MDX_Model
    participant FileSystem
    
    Client->>MusicSeparator: separate(audio, model_name, device, ...)
    
    alt Model needs update
        MusicSeparator->>MusicSeparator: Check model/config/device changes
        MusicSeparator->>MDX_Model: Initialize new model
        Note over MDX_Model: Load weights from model_dir
        MDX_Model-->>MusicSeparator: Model ready
    end
    
    MusicSeparator->>MDX_Model: __call__(audio)
    Note over MDX_Model: Process audio segments
    MDX_Model-->>MusicSeparator: {instrumental, vocals}
    
    MusicSeparator->>MusicSeparator: Transpose arrays
    
    alt save_file is True
        MusicSeparator->>FileSystem: Write instrumental to output_dir/instrumental/
        MusicSeparator->>FileSystem: Write vocals to output_dir/vocals/
        FileSystem-->>MusicSeparator: file_paths
    end
    
    MusicSeparator-->>Client: (instrumental_array, vocals_array, file_paths)
```

### Model Update Conditions

The model is reinitialized when any of these conditions change [modules/uvr/music_separator.py:120-131]():

- Model is not yet loaded (`self.model is None`)
- Model name differs from current (`self.current_model_size != model_name`)
- Model configuration changed (`self.model_config != model_config`)
- Sample rate differs (`self.model.sample_rate != sample_rate`)
- Device changed (`self.device != device`)

### Output Format

The `separate()` method returns a tuple of three elements:

1. **instrumental**: `np.ndarray` with shape `(samples, channels)` after transposition
2. **vocals**: `np.ndarray` with shape `(samples, channels)` after transposition  
3. **file_paths**: `List[str]` containing paths to saved files (empty if `save_file=False`)

**Sources:** [modules/uvr/music_separator.py:76-146](), [modules/uvr/music_separator.py:135-146]()

## Output Directory Structure

The `MusicSeparator` maintains a structured output directory for separated audio files. The directory hierarchy is created during initialization.

```mermaid
graph TD
    ROOT["UVR_OUTPUT_DIR<br/>(outputs/UVR/)"]
    INSTRUMENTAL["instrumental/"]
    VOCALS["vocals/"]
    
    INST_FILE["filename-instrumental.wav"]
    VOC_FILE["filename-vocals.wav"]
    
    ROOT --> INSTRUMENTAL
    ROOT --> VOCALS
    INSTRUMENTAL --> INST_FILE
    VOCALS --> VOC_FILE
```

### Directory Creation

The output directories are created during `MusicSeparator` initialization [modules/uvr/music_separator.py:37-40]():

```
outputs/
└── UVR/
    ├── instrumental/
    │   └── {filename}-instrumental.wav
    └── vocals/
        └── {filename}-vocals.wav
```

### File Naming Convention

Output files follow this naming pattern:
- Instrumental: `{basename}-instrumental{extension}`
- Vocals: `{basename}-vocals{extension}`

All output files are saved in WAV format with the sample rate from the input audio [modules/uvr/music_separator.py:142-143]().

**Sources:** [modules/uvr/music_separator.py:29-40](), [modules/uvr/music_separator.py:139-144](), [modules/utils/paths.py]()

## Batch Processing with separate_files()

The `separate_files()` method processes multiple audio files sequentially and returns the file paths from the last processed file.

```mermaid
flowchart TD
    START["separate_files(files, model_name, ...)"]
    CACHE["cache_parameters(model_size, segment_size)"]
    LOOP_START["for file_path in files"]
    SEPARATE["separate(file_path, ...)"]
    LOOP_END{"More files?"}
    RETURN["return file_paths"]
    
    START --> CACHE
    CACHE --> LOOP_START
    LOOP_START --> SEPARATE
    SEPARATE --> LOOP_END
    LOOP_END -->|yes| LOOP_START
    LOOP_END -->|no| RETURN
```

### Method Behavior

The method [modules/uvr/music_separator.py:148-168]():

1. Caches the model parameters to `default_parameters.yaml`
2. Iterates through each file in the provided list
3. Calls `separate()` for each file with the same parameters
4. Returns only the file paths from the **last** processed file for display in Gradio UI

This design allows batch processing while only displaying the most recent output in the web interface.

**Sources:** [modules/uvr/music_separator.py:148-168]()

## Parameter Caching System

The `MusicSeparator` implements parameter persistence through YAML configuration files. Cached parameters are restored when the application restarts.

```mermaid
flowchart LR
    subgraph "Parameter Flow"
        USER["User Input"]
        CACHE_METHOD["cache_parameters()"]
        LOAD["load_yaml()"]
        MERGE["Merge with cached params"]
        SAVE["save_yaml()"]
        YAML["default_parameters.yaml"]
    end
    
    USER --> CACHE_METHOD
    CACHE_METHOD --> LOAD
    LOAD --> YAML
    YAML --> MERGE
    MERGE --> SAVE
    SAVE --> YAML
```

### Cached Parameters

The following parameters are persisted to `default_parameters.yaml` [modules/uvr/music_separator.py:196-207]():

| Parameter | YAML Key | Description |
|----------|----------|-------------|
| Model Size | `bgm_separation.uvr_model_size` | Selected UVR model name |
| Segment Size | `bgm_separation.segment_size` | Audio segment size for processing |

### Configuration Structure

The BGM separation configuration in YAML [configs/default_parameters.yaml:49-54]():

```yaml
bgm_separation:
  is_separate_bgm: false
  uvr_model_size: "UVR-MDX-NET-Inst_HQ_4"
  segment_size: 256
  save_file: false
  enable_offload: true
```

**Sources:** [modules/uvr/music_separator.py:196-207](), [configs/default_parameters.yaml:49-54](), [modules/utils/files_manager.py:18-60]()

## Memory Management and Offloading

The `offload()` method implements cleanup to free GPU memory after processing. This is critical for managing VRAM usage when the BGM separation module is not actively being used.

```mermaid
flowchart TD
    OFFLOAD_START["offload()"]
    
    CHECK_MODEL{"self.model is not None"}
    DEL_MODEL["del self.model<br/>self.model = None"]
    
    CHECK_DEVICE{"Which device?"}
    
    CUDA_CLEAR["torch.cuda.empty_cache()<br/>torch.cuda.reset_max_memory_allocated()"]
    XPU_CLEAR["torch.xpu.empty_cache()<br/>torch.xpu.reset_accumulated_memory_stats()<br/>torch.xpu.reset_peak_memory_stats()"]
    
    GC["gc.collect()"]
    CLEAR_INFO["self.audio_info = None"]
    DONE["Offload complete"]
    
    OFFLOAD_START --> CHECK_MODEL
    CHECK_MODEL -->|true| DEL_MODEL
    CHECK_MODEL -->|false| GC
    DEL_MODEL --> CHECK_DEVICE
    
    CHECK_DEVICE -->|"cuda"| CUDA_CLEAR
    CHECK_DEVICE -->|"xpu"| XPU_CLEAR
    CHECK_DEVICE -->|"mps" or "cpu"| GC
    
    CUDA_CLEAR --> GC
    XPU_CLEAR --> GC
    GC --> CLEAR_INFO
    CLEAR_INFO --> DONE
```

### Offload Operations

The method performs device-specific cleanup [modules/uvr/music_separator.py:181-194]():

1. **Model deletion**: Remove the MDX model instance
2. **CUDA cleanup**: Clear cache and reset memory allocation tracking
3. **XPU cleanup**: Clear cache and reset memory statistics
4. **Garbage collection**: Force Python garbage collection
5. **Audio info reset**: Clear cached audio metadata

**Sources:** [modules/uvr/music_separator.py:181-194]()

## Backend API Integration

The BGM separation functionality is exposed through a REST API endpoint for asynchronous processing. The backend uses a task queue system to manage separation jobs.

```mermaid
sequenceDiagram
    participant Client
    participant API_Endpoint
    participant TaskQueue
    participant MusicSeparator
    participant FileStorage
    
    Client->>API_Endpoint: POST /bgm-separation
    Note over Client,API_Endpoint: File + params
    
    API_Endpoint->>TaskQueue: Create task with QUEUED status
    API_Endpoint-->>Client: 201 Created {identifier, status: QUEUED}
    
    TaskQueue->>MusicSeparator: separate(audio, model_name, ...)
    MusicSeparator->>MusicSeparator: Process audio
    MusicSeparator-->>TaskQueue: (instrumental, vocals, file_paths)
    
    TaskQueue->>FileStorage: Store files with hash
    Note over FileStorage: instrumental_hash<br/>vocal_hash
    
    TaskQueue->>TaskQueue: Update task status to COMPLETED
    
    Client->>API_Endpoint: GET /task/{identifier}
    API_Endpoint-->>Client: {status: COMPLETED, result: {instrumental_hash, vocal_hash}}
    
    Client->>API_Endpoint: GET /file/{identifier}
    API_Endpoint->>FileStorage: Retrieve file by hash
    FileStorage-->>Client: Binary audio file
```

### API Endpoint Details

The `/bgm-separation` endpoint accepts:

**Request Parameters:**
- **file**: Uploaded audio file (multipart/form-data)
- **model_name**: UVR model identifier (query parameter)
- **device**: Target device for processing (query parameter)
- **segment_size**: Audio segment size (query parameter)
- **save_file**: Boolean flag for file persistence (query parameter)

**Response Structure:**
```json
{
  "identifier": "task_uuid",
  "status": "QUEUED|PROCESSING|COMPLETED|FAILED",
  "result": {
    "instrumental_hash": "hash_string",
    "vocal_hash": "hash_string"
  }
}
```

### Task Status Flow

| Status | Description |
|--------|-------------|
| `QUEUED` | Task created and waiting for processing |
| `PROCESSING` | BGM separation in progress |
| `COMPLETED` | Separation finished, files available |
| `FAILED` | Error occurred during processing |

**Sources:** [backend/tests/test_backend_bgm_separation.py:1-59](), [backend/db/task/models.py]()

## Integration with Transcription Pipeline

The `MusicSeparator` integrates into the transcription pipeline as an optional pre-processing step. When enabled, it processes the input audio before Voice Activity Detection and transcription.

```mermaid
flowchart TD
    INPUT["Audio Input"]
    CHECK_BGM{"is_separate_bgm?"}
    
    subgraph "BGM Separation Module"
        SEPARATOR["MusicSeparator.separate()"]
        VOCALS["Extract vocals array"]
    end
    
    SKIP_BGM["Use original audio"]
    
    VAD["Voice Activity Detection"]
    WHISPER["Whisper Transcription"]
    
    INPUT --> CHECK_BGM
    CHECK_BGM -->|true| SEPARATOR
    CHECK_BGM -->|false| SKIP_BGM
    
    SEPARATOR --> VOCALS
    VOCALS --> VAD
    SKIP_BGM --> VAD
    
    VAD --> WHISPER
```

### Pipeline Parameters

The BGM separation module is controlled through `TranscriptionPipelineParams`:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `is_separate_bgm` | `bool` | Enable/disable BGM separation |
| `uvr_model_size` | `str` | UVR model selection |
| `segment_size` | `int` | Processing segment size |
| `save_file` | `bool` | Save separated audio files |
| `enable_offload` | `bool` | Enable model offloading after processing |

When BGM separation is enabled, the pipeline:
1. Processes the input audio through `MusicSeparator`
2. Uses only the **vocals** array for downstream processing
3. Optionally saves the separated instrumental and vocal tracks
4. Offloads the UVR model if `enable_offload` is `true`

This integration allows clean audio to be passed to VAD and Whisper, improving transcription accuracy for audio with background music.

**Sources:** [configs/default_parameters.yaml:49-54](), [modules/uvr/music_separator.py:76-146]()

---

# Page: Speaker Diarization

# Speaker Diarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/default_parameters.yaml](configs/default_parameters.yaml)
- [modules/diarize/audio_loader.py](modules/diarize/audio_loader.py)
- [modules/diarize/diarize_pipeline.py](modules/diarize/diarize_pipeline.py)
- [modules/diarize/diarizer.py](modules/diarize/diarizer.py)

</details>



## Purpose and Scope

Speaker diarization is a post-processing module that identifies "who spoke when" by assigning speaker labels to transcription segments. This document covers the `Diarizer` class and its integration with the transcription pipeline, including pyannote.audio model usage, HuggingFace authentication requirements, speaker assignment algorithms, and device management.

For information about the complete transcription pipeline that calls diarization, see [Transcription Pipeline](#3). For pre-processing modules that run before diarization, see [Voice Activity Detection](#4.1) and [Background Music Separation](#4.2).

---

## Architecture Overview

The diarization system is implemented as a post-processing step in the transcription pipeline, operating on already-transcribed segments to add speaker identification.

```mermaid
graph TB
    subgraph "Input"
        AUDIO["Audio Input<br/>(file, BinaryIO, np.ndarray)"]
        TRANSCRIBED["Transcribed Segments<br/>List[Segment]"]
        TOKEN["HuggingFace Token"]
    end
    
    subgraph "Diarizer Class"
        DIARIZER["Diarizer<br/>modules/diarize/diarizer.py"]
        DEVICE_MGR["Device Manager<br/>get_device()"]
        OFFLOAD["offload()"]
    end
    
    subgraph "Diarization Pipeline"
        PIPE["DiarizationPipeline<br/>modules/diarize/diarize_pipeline.py"]
        PYANNOTE["pyannote.audio Pipeline<br/>speaker-diarization-3.1"]
        LOADER["load_audio()<br/>modules/diarize/audio_loader.py"]
    end
    
    subgraph "Speaker Assignment"
        ASSIGN["assign_word_speakers()<br/>modules/diarize/diarize_pipeline.py"]
        INTERSECTION["Intersection/Union<br/>Calculation"]
    end
    
    subgraph "Output"
        DIARIZED["Diarized Segments<br/>List[Segment]<br/>with speaker labels"]
        ELAPSED["Elapsed Time<br/>(float)"]
    end
    
    AUDIO --> LOADER
    TOKEN --> PIPE
    LOADER --> PYANNOTE
    
    DIARIZER --> DEVICE_MGR
    DIARIZER --> PIPE
    DIARIZER --> OFFLOAD
    
    PIPE --> PYANNOTE
    PYANNOTE --> ASSIGN
    TRANSCRIBED --> ASSIGN
    
    ASSIGN --> INTERSECTION
    INTERSECTION --> DIARIZED
    DIARIZER --> ELAPSED
    
    style DIARIZER fill:#e1f5ff
    style PYANNOTE fill:#fff4e1
    style ASSIGN fill:#e8f5e9
```

**Sources:** [modules/diarize/diarizer.py:1-161](), [modules/diarize/diarize_pipeline.py:1-99](), [modules/diarize/audio_loader.py:1-179]()

---

## Core Components

### Diarizer Class

The `Diarizer` class is the main interface for speaker diarization functionality, managing device selection, model initialization, and execution.

| Component | Type | Purpose |
|-----------|------|---------|
| `Diarizer` | Class | Main orchestrator for diarization operations |
| `self.pipe` | `DiarizationPipeline` | pyannote.audio pipeline instance |
| `self.device` | str | Current device (cuda, xpu, mps, cpu) |
| `self.model_dir` | str | Model cache directory |
| `self.compute_type` | str | Fixed to "float16" |

**Key Methods:**

- **`run()`** - Main execution method that performs diarization on transcribed segments [modules/diarize/diarizer.py:26-86]()
- **`update_pipe()`** - Initializes or updates the diarization pipeline [modules/diarize/diarizer.py:88-125]()
- **`offload()`** - Releases model from memory and clears device cache [modules/diarize/diarizer.py:127-139]()
- **`get_device()`** - Static method to detect optimal device [modules/diarize/diarizer.py:142-150]()

**Sources:** [modules/diarize/diarizer.py:15-161]()

### DiarizationPipeline Class

The `DiarizationPipeline` wraps pyannote.audio's speaker diarization model, providing an interface for processing audio and returning speaker segments as a pandas DataFrame.

```mermaid
graph LR
    subgraph "DiarizationPipeline Initialization"
        INIT["__init__()"]
        MODEL_NAME["model_name<br/>pyannote/speaker-diarization-3.1"]
        CACHE_DIR["cache_dir<br/>DIARIZATION_MODELS_DIR"]
        AUTH_TOKEN["use_auth_token"]
        DEVICE["device"]
    end
    
    subgraph "pyannote.audio"
        PYANNOTE_PIPELINE["Pipeline.from_pretrained()"]
        PYANNOTE_MODEL["Speaker Diarization Model"]
    end
    
    subgraph "Processing"
        CALL["__call__()"]
        AUDIO_INPUT["Audio<br/>(str or np.ndarray)"]
        LOAD["load_audio()"]
        WAVEFORM["torch.Tensor waveform"]
        SEGMENTS["Diarization Segments"]
        DATAFRAME["pandas DataFrame<br/>with speaker labels"]
    end
    
    INIT --> MODEL_NAME
    INIT --> CACHE_DIR
    INIT --> AUTH_TOKEN
    INIT --> DEVICE
    
    MODEL_NAME --> PYANNOTE_PIPELINE
    CACHE_DIR --> PYANNOTE_PIPELINE
    AUTH_TOKEN --> PYANNOTE_PIPELINE
    DEVICE --> PYANNOTE_PIPELINE
    
    PYANNOTE_PIPELINE --> PYANNOTE_MODEL
    
    AUDIO_INPUT --> CALL
    CALL --> LOAD
    LOAD --> WAVEFORM
    WAVEFORM --> PYANNOTE_MODEL
    PYANNOTE_MODEL --> SEGMENTS
    SEGMENTS --> DATAFRAME
```

**Sources:** [modules/diarize/diarize_pipeline.py:15-42]()

---

## HuggingFace Authentication

Speaker diarization requires authentication to download the pyannote models from HuggingFace Hub. This is a one-time requirement for initial model download.

### Requirements

1. **HuggingFace Account** - User must have an account at huggingface.co
2. **Model Access Agreement** - User must visit https://huggingface.co/pyannote/speaker-diarization-3.1 and agree to the Terms of Service
3. **Access Token** - Generate a READ permission token from HuggingFace settings

### Configuration

The HuggingFace token is specified in the configuration file:

```yaml
diarization:
  is_diarize: false
  hf_token: ""
  enable_offload: true
```

**Sources:** [configs/default_parameters.yaml:44-47](), [modules/diarize/diarizer.py:109-115]()

### Error Handling

If the model directory is empty and no token is provided, the system displays a clear error message:

> "Failed to diarize. You need huggingface token and agree to their requirements to download the diarization model.
> Go to 'https://huggingface.co/pyannote/speaker-diarization-3.1' and follow their instructions to download the model."

**Sources:** [modules/diarize/diarizer.py:109-115]()

---

## Processing Flow

The diarization process follows a sequential pipeline from audio input to speaker-labeled segments.

```mermaid
flowchart TD
    START["run() called"]
    
    CHECK_DEVICE{"Device changed<br/>or pipe is None?"}
    UPDATE["update_pipe()<br/>Initialize/Update Pipeline"]
    
    LOAD["load_audio()<br/>Convert to np.ndarray<br/>16kHz mono"]
    
    PYANNOTE["DiarizationPipeline.__call__()<br/>Run pyannote model"]
    
    DIARIZE_DF["Diarization DataFrame<br/>segment, speaker, start, end"]
    
    ASSIGN["assign_word_speakers()<br/>Map speakers to transcribed segments"]
    
    INTERSECTION["Calculate intersection<br/>between diarization and transcription<br/>segment timestamps"]
    
    UNION["Calculate union<br/>for IoU-style matching"]
    
    STRONGEST["Select speaker with<br/>strongest intersection"]
    
    WORDS{"Has word<br/>timestamps?"}
    
    WORD_ASSIGN["Assign speakers<br/>to individual words"]
    
    FORMAT["Format output<br/>speaker|text"]
    
    SEGMENT_RESULT["Create Segment objects<br/>with speaker labels"]
    
    ELAPSED["Calculate elapsed time"]
    
    RETURN["Return Tuple<br/>(segments_result, elapsed_time)"]
    
    START --> CHECK_DEVICE
    CHECK_DEVICE -->|Yes| UPDATE
    CHECK_DEVICE -->|No| LOAD
    UPDATE --> LOAD
    
    LOAD --> PYANNOTE
    PYANNOTE --> DIARIZE_DF
    DIARIZE_DF --> ASSIGN
    
    ASSIGN --> INTERSECTION
    INTERSECTION --> UNION
    UNION --> STRONGEST
    
    STRONGEST --> WORDS
    WORDS -->|Yes| WORD_ASSIGN
    WORDS -->|No| FORMAT
    WORD_ASSIGN --> FORMAT
    
    FORMAT --> SEGMENT_RESULT
    SEGMENT_RESULT --> ELAPSED
    ELAPSED --> RETURN
```

**Sources:** [modules/diarize/diarizer.py:26-86](), [modules/diarize/diarize_pipeline.py:45-91]()

---

## Speaker Assignment Algorithm

The speaker assignment algorithm uses temporal overlap to match speaker diarization results with transcription segments.

### Segment-Level Assignment

For each transcription segment, the algorithm:

1. **Calculates Intersection** - Overlapping time between diarization segment and transcription segment:
   ```
   intersection = min(diarize_end, seg_end) - max(diarize_start, seg_start)
   ```

2. **Calculates Union** - Total time span covered:
   ```
   union = max(diarize_end, seg_end) - min(diarize_start, seg_start)
   ```

3. **Filters Positive Intersections** - Only considers diarization segments with `intersection > 0`

4. **Selects Strongest Speaker** - Groups by speaker, sums intersections, and selects the speaker with the maximum total intersection

**Sources:** [modules/diarize/diarize_pipeline.py:50-66]()

### Word-Level Assignment

If word timestamps are available in the transcription, the same algorithm is applied at the word level:

```mermaid
graph TD
    SEG_LOOP["For each segment"]
    WORD_CHECK{"Has words<br/>with timestamps?"}
    WORD_LOOP["For each word"]
    
    WORD_INTERSECT["Calculate word-level<br/>intersection with<br/>diarization segments"]
    
    WORD_FILTER["Filter positive<br/>intersections"]
    
    WORD_SPEAKER["Select speaker with<br/>strongest intersection"]
    
    WORD_ASSIGN["Assign speaker<br/>to word['speaker']"]
    
    NEXT_WORD["Next word"]
    NEXT_SEG["Next segment"]
    
    SEG_LOOP --> WORD_CHECK
    WORD_CHECK -->|Yes| WORD_LOOP
    WORD_CHECK -->|No| NEXT_SEG
    
    WORD_LOOP --> WORD_INTERSECT
    WORD_INTERSECT --> WORD_FILTER
    WORD_FILTER --> WORD_SPEAKER
    WORD_SPEAKER --> WORD_ASSIGN
    WORD_ASSIGN --> NEXT_WORD
    NEXT_WORD --> WORD_LOOP
    WORD_LOOP --> NEXT_SEG
```

**Sources:** [modules/diarize/diarize_pipeline.py:68-89]()

### Optional Fill Nearest

The `assign_word_speakers()` function supports a `fill_nearest` parameter (default: `False`). When enabled, if no intersection is found, it assigns the speaker from the closest diarization segment based on sorted intersection values.

**Sources:** [modules/diarize/diarize_pipeline.py:45-91]()

---

## Output Format

The diarization module modifies transcription segments by prepending speaker labels to the text.

### Segment Structure

Each diarized segment contains:

| Field | Type | Description |
|-------|------|-------------|
| `start` | float | Segment start time in seconds |
| `end` | float | Segment end time in seconds |
| `text` | str | Format: `"SPEAKER_XX\|transcribed text"` |

### Example Output

```
Segment(
    start=0.5,
    end=3.2,
    text="SPEAKER_00|Hello, how are you?"
)

Segment(
    start=3.5,
    end=6.8,
    text="SPEAKER_01|I'm doing well, thank you."
)
```

**Sources:** [modules/diarize/diarizer.py:73-83]()

---

## Device Management

The `Diarizer` class implements comprehensive device management to support multiple hardware accelerators.

### Supported Devices

| Device | Priority | Detection Method |
|--------|----------|------------------|
| `cuda` | 1 | `torch.cuda.is_available()` |
| `xpu` | 2 | `torch.xpu.is_available()` |
| `mps` | 3 | `torch.backends.mps.is_available()` |
| `cpu` | 4 | Always available (fallback) |

**Sources:** [modules/diarize/diarizer.py:142-161]()

### Dynamic Device Selection

The device can be specified at runtime via the `run()` method's `device` parameter. If the device changes or the pipeline hasn't been initialized, `update_pipe()` is called to reinitialize the model on the new device.

```mermaid
graph TD
    RUN_START["run() called with device parameter"]
    
    DEVICE_CHECK{"device parameter<br/>provided?"}
    USE_PARAM["Use provided device"]
    USE_DEFAULT["Use self.device"]
    
    PIPE_CHECK{"self.pipe is None<br/>OR<br/>device != self.device?"}
    
    UPDATE_PIPE["update_pipe()<br/>Reinitialize pipeline<br/>on new device"]
    
    USE_EXISTING["Use existing pipeline"]
    
    PROCEED["Continue processing"]
    
    RUN_START --> DEVICE_CHECK
    DEVICE_CHECK -->|Yes| USE_PARAM
    DEVICE_CHECK -->|No| USE_DEFAULT
    
    USE_PARAM --> PIPE_CHECK
    USE_DEFAULT --> PIPE_CHECK
    
    PIPE_CHECK -->|Yes| UPDATE_PIPE
    PIPE_CHECK -->|No| USE_EXISTING
    
    UPDATE_PIPE --> PROCEED
    USE_EXISTING --> PROCEED
```

**Sources:** [modules/diarize/diarizer.py:56-63]()

---

## Model Offloading

The `offload()` method releases the diarization model from memory and clears device-specific caches. This is critical for memory management when the enable_offload parameter is set to `true`.

### Offloading Implementation

```python
def offload(self):
    """Offload the model and free up the memory"""
    if self.pipe is not None:
        del self.pipe
        self.pipe = None
    if self.device == "cuda":
        torch.cuda.empty_cache()
        torch.cuda.reset_max_memory_allocated()
    if self.device == "xpu":
        torch.xpu.empty_cache()
        torch.xpu.reset_accumulated_memory_stats()
        torch.xpu.reset_peak_memory_stats()
    gc.collect()
```

### Device-Specific Cache Clearing

| Device | Cache Operations |
|--------|------------------|
| CUDA | `empty_cache()`, `reset_max_memory_allocated()` |
| XPU | `empty_cache()`, `reset_accumulated_memory_stats()`, `reset_peak_memory_stats()` |
| MPS/CPU | Python garbage collection only |

**Sources:** [modules/diarize/diarizer.py:127-139]()

---

## Configuration Parameters

Diarization behavior is controlled through parameters in `default_parameters.yaml` under the `diarization` section.

### Parameter Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `is_diarize` | bool | `false` | Enable/disable speaker diarization |
| `hf_token` | str | `""` | HuggingFace authentication token |
| `enable_offload` | bool | `true` | Offload model after processing to free memory |

**Sources:** [configs/default_parameters.yaml:44-47]()

### Usage in Pipeline

The transcription pipeline checks the `is_diarize` flag to determine whether to run diarization as a post-processing step. When enabled, it passes the `hf_token` to the `Diarizer.run()` method for model authentication.

---

## Audio Loading

The `load_audio()` utility function handles audio preprocessing for diarization, ensuring consistent input format.

### Audio Processing Specifications

| Parameter | Value | Description |
|-----------|-------|-------------|
| Sample Rate | 16000 Hz | Fixed sample rate for all audio |
| Channels | 1 (mono) | Stereo audio is converted to mono |
| Format | `np.float32` | Normalized float32 array |

### Input Types

The function accepts three input types:

1. **File path (str)** - Path to audio file processed via FFmpeg
2. **Binary IO** - File-like object (handled as file path)
3. **NumPy array** - Direct array input, converted if necessary

### FFmpeg Processing

File-based inputs are processed through FFmpeg with the following parameters:

- Format: `s16le` (signed 16-bit little-endian)
- Audio codec: `pcm_s16le`
- Channels: 1 (mono, `-ac 1`)
- Sample rate: 16000 Hz (configurable)

**Sources:** [modules/diarize/audio_loader.py:30-84]()

---

## Integration with Transcription Pipeline

Diarization operates as an optional post-processing step in the transcription workflow.

```mermaid
graph LR
    subgraph "Transcription Stage"
        WHISPER["Whisper Transcription"]
        SEGMENTS["List[Segment]<br/>with timestamps"]
    end
    
    subgraph "Diarization Stage"
        ENABLED{"is_diarize<br/>enabled?"}
        DIARIZER["Diarizer.run()"]
        AUDIO_INPUT["Original Audio"]
        TOKEN["HuggingFace Token"]
    end
    
    subgraph "Output"
        NO_DIARIZE["Original Segments"]
        DIARIZED["Diarized Segments<br/>with speaker labels"]
    end
    
    WHISPER --> SEGMENTS
    SEGMENTS --> ENABLED
    
    ENABLED -->|No| NO_DIARIZE
    ENABLED -->|Yes| DIARIZER
    
    AUDIO_INPUT --> DIARIZER
    TOKEN --> DIARIZER
    SEGMENTS --> DIARIZER
    
    DIARIZER --> DIARIZED
```

The pipeline implementation checks `params.diarization.is_diarize` and, if enabled, calls:

```python
diarized_segments, diarize_time = diarizer.run(
    audio=audio,
    transcribed_result=transcribed_segments,
    use_auth_token=params.diarization.hf_token,
    device=device
)
```

After processing, if `params.diarization.enable_offload` is `true`, the pipeline calls `diarizer.offload()` to free memory.

**Sources:** [modules/diarize/diarizer.py:26-86]()

---

## Model Storage

Diarization models are cached in a dedicated directory structure:

```
models/
└── diarization/
    ├── config.yaml
    ├── pytorch_model.bin
    └── [additional pyannote model files]
```

The model directory is specified by `DIARIZATION_MODELS_DIR` constant and is automatically created if it doesn't exist.

**Sources:** [modules/diarize/diarizer.py:9-23](), [modules/diarize/diarize_pipeline.py:11-29]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [modules/translation/deepl_api.py](modules/translation/deepl_api.py)
- [modules/translation/nllb_inference.py](modules/translation/nllb_inference.py)
- [modules/translation/translation_base.py](modules/translation/translation_base.py)

</details>



## Purpose and Scope

The Translation System provides subtitle translation capabilities through both local machine learning models and cloud-based APIs. It translates subtitle files (SRT, WebVTT, TXT, LRC) from source to target languages while preserving timing information and format.

This page covers the translation architecture, language code mappings, file processing workflows, and parameter management. For information about the transcription pipeline that generates the subtitles to be translated, see [Transcription Pipeline](#3). For details on the NLLB-specific implementation, see [NLLB Translation](#5.1). For DeepL API integration, see [DeepL API Integration](#5.2).

**Sources:** [app.py:1-373](), [modules/translation/translation_base.py:1-187]()

---

## Architecture Overview

The translation system implements a dual-provider architecture supporting both local model-based translation (NLLB) and cloud API-based translation (DeepL).

### Translation Provider Architecture

```mermaid
graph TB
    subgraph "UI Layer [app.py:197-270]"
        T2T_TAB["T2T Translation Tab"]
        DEEPL_TAB["DeepL API Sub-Tab"]
        NLLB_TAB["NLLB Sub-Tab"]
    end
    
    subgraph "Translation Providers"
        TRANS_BASE["TranslationBase<br/>[translation_base.py:16-187]<br/>Abstract Interface"]
        NLLB_INF["NLLBInference<br/>[nllb_inference.py:9-83]<br/>Extends TranslationBase"]
        DEEPL_API["DeepLAPI<br/>[deepl_api.py:87-218]<br/>Standalone Implementation"]
    end
    
    subgraph "Core Methods"
        TRANSLATE_FILE["translate_file()<br/>Process subtitle files"]
        TRANSLATE["translate()<br/>Translate text"]
        UPDATE_MODEL["update_model()<br/>Load/switch models"]
        OFFLOAD["offload()<br/>Free memory"]
    end
    
    subgraph "Storage"
        NLLB_MODELS["NLLB_MODELS_DIR<br/>models/nllb/"]
        TRANSLATION_OUTPUT["TRANSLATION_OUTPUT_DIR<br/>outputs/translations/"]
        DEFAULT_PARAMS["default_parameters.yaml<br/>Cached parameters"]
    end
    
    T2T_TAB --> DEEPL_TAB
    T2T_TAB --> NLLB_TAB
    
    DEEPL_TAB --> DEEPL_API
    NLLB_TAB --> NLLB_INF
    
    NLLB_INF --> TRANS_BASE
    
    TRANS_BASE --> TRANSLATE_FILE
    TRANS_BASE --> OFFLOAD
    NLLB_INF --> TRANSLATE
    NLLB_INF --> UPDATE_MODEL
    DEEPL_API --> TRANSLATE_FILE
    
    NLLB_INF --> NLLB_MODELS
    NLLB_INF --> TRANSLATION_OUTPUT
    DEEPL_API --> TRANSLATION_OUTPUT
    
    TRANS_BASE --> DEFAULT_PARAMS
    DEEPL_API --> DEFAULT_PARAMS
    
    style TRANS_BASE fill:#f9f9f9
    style NLLB_INF fill:#f9f9f9
    style DEEPL_API fill:#f9f9f9
```

**Sources:** [app.py:37-43](), [modules/translation/translation_base.py:16-27](), [modules/translation/nllb_inference.py:9-22](), [modules/translation/deepl_api.py:87-95]()

---

## TranslationBase Abstract Interface

The `TranslationBase` class at [modules/translation/translation_base.py:16-187]() defines the abstract interface for translation implementations. Only `NLLBInference` extends this base class; `DeepLAPI` implements a similar interface independently.

### Class Structure

| Component | Type | Description |
|-----------|------|-------------|
| `model` | Any | Translation model instance |
| `model_dir` | str | Directory for cached models |
| `output_dir` | str | Directory for translated output files |
| `current_model_size` | str | Currently loaded model identifier |
| `device` | str | Compute device (cuda/xpu/mps/cpu) |

### Abstract Methods

```python
# Must be implemented by subclasses
translate(text: str, max_length: int) -> str
update_model(model_size: str, src_lang: str, tgt_lang: str, progress: gr.Progress)
```

**Sources:** [modules/translation/translation_base.py:16-44]()

### Concrete Methods

#### translate_file()

The `translate_file()` method at [modules/translation/translation_base.py:46-131]() orchestrates the complete file translation workflow:

```mermaid
flowchart TD
    START["translate_file()<br/>[translation_base.py:46]"] --> CACHE["cache_parameters()<br/>[translation_base.py:167-186]<br/>Save params to YAML"]
    CACHE --> UPDATE["update_model()<br/>Load/switch model"]
    UPDATE --> LOOP_FILES["Loop through fileobjs"]
    
    LOOP_FILES --> GET_WRITER["get_writer(file_ext, output_dir)<br/>Create format-specific writer"]
    GET_WRITER --> TO_SEGMENTS["writer.to_segments(fileobj)<br/>Parse subtitle segments"]
    TO_SEGMENTS --> LOOP_SEG["Loop through segments"]
    
    LOOP_SEG --> TRANSLATE["translate(segment.text, max_length)<br/>Translate single text"]
    TRANSLATE --> UPDATE_SEG["Update segment.text"]
    UPDATE_SEG --> NEXT_SEG{More segments?}
    NEXT_SEG -->|Yes| LOOP_SEG
    NEXT_SEG -->|No| GENERATE["generate_file()<br/>Write translated file"]
    
    GENERATE --> NEXT_FILE{More files?}
    NEXT_FILE -->|Yes| LOOP_FILES
    NEXT_FILE -->|No| CONCAT["Concatenate results"]
    CONCAT --> OFFLOAD["offload()<br/>[translation_base.py:143-155]<br/>Free memory"]
    OFFLOAD --> RETURN["Return [gr_str, output_paths]"]
```

**Parameters:**
- `fileobjs`: List of subtitle file paths from `gr.Files()`
- `model_size`: Model identifier (e.g., "facebook/nllb-200-3.3B")
- `src_lang`: Source language code
- `tgt_lang`: Target language code
- `max_length`: Maximum tokens per translation batch
- `add_timestamp`: Whether to append timestamp to output filename
- `progress`: Gradio progress indicator

**Sources:** [modules/translation/translation_base.py:46-131]()

#### Device Detection and Offloading

The `get_device()` method at [modules/translation/translation_base.py:132-141]() detects available compute devices:

```python
# Priority order: cuda > xpu > mps > cpu
if torch.cuda.is_available(): return "cuda"
if torch.xpu.is_available(): return "xpu"  # Intel XPU
if torch.backends.mps.is_available(): return "mps"  # Apple Metal
return "cpu"
```

The `offload()` method at [modules/translation/translation_base.py:143-155]() releases model memory:
- Deletes the model instance
- Clears device-specific caches (`torch.cuda.empty_cache()`, `torch.xpu.empty_cache()`)
- Resets memory statistics
- Runs garbage collection

**Sources:** [modules/translation/translation_base.py:132-155]()

---

## Language Code Systems

The translation system uses different language code standards for NLLB and DeepL, requiring mapping between user-facing names and internal codes.

### NLLB Language Codes

NLLB uses BCP-47 style codes with script identifiers. The `NLLB_AVAILABLE_LANGS` dictionary at [modules/translation/nllb_inference.py:85-290]() defines 200+ language mappings:

| Display Name | NLLB Code | Script |
|-------------|-----------|---------|
| English | `eng_Latn` | Latin |
| Japanese | `jpn_Jpan` | Japanese |
| Chinese (Simplified) | `zho_Hans` | Simplified Han |
| Chinese (Traditional) | `zho_Hant` | Traditional Han |
| Korean | `kor_Hang` | Hangul |
| Modern Standard Arabic | `arb_Arab` | Arabic |
| Acehnese (Arabic script) | `ace_Arab` | Arabic |
| Acehnese (Latin script) | `ace_Latn` | Latin |

The `validate_language()` function at [modules/translation/nllb_inference.py:40-48]() handles language code resolution:
- Accepts display names (keys) or NLLB codes (values)
- Returns the NLLB code for use with the model
- Raises `ValueError` for unsupported languages

**Sources:** [modules/translation/nllb_inference.py:85-290](), [modules/translation/nllb_inference.py:40-48]()

### DeepL Language Codes

DeepL uses ISO 639-1 codes with optional regional variants. Two separate dictionaries define available languages:

**Target Languages** ([modules/translation/deepl_api.py:17-51]()):
- 30+ languages including regional variants
- Examples: `EN-US`, `EN-GB`, `PT-BR`, `PT-PT`
- Used for translation output

**Source Languages** ([modules/translation/deepl_api.py:53-84]()):
- Includes `AUTOMATIC_DETECTION` option (value: `None`)
- Slightly different set than target languages
- Examples: `PT` (all Portuguese varieties) vs target's `PT-BR`/`PT-PT`

**Sources:** [modules/translation/deepl_api.py:17-84]()

### Language Code Caching

The `cache_parameters()` method validates and stores language codes in `default_parameters.yaml`:

```python
# For NLLB [translation_base.py:167-186]
def validate_lang(lang: str):
    if lang in list(nllb.NLLB_AVAILABLE_LANGS.values()):
        # Convert from NLLB code back to display name
        flipped = {value: key for key, value in nllb.NLLB_AVAILABLE_LANGS.items()}
        return flipped[lang]
    return lang  # Already a display name
```

This ensures the YAML stores display names rather than internal codes for readability.

**Sources:** [modules/translation/translation_base.py:167-186](), [modules/translation/deepl_api.py:203-217]()

---

## File Processing Workflow

Both translation implementations follow similar file processing patterns, though with different translation backends.

### Translation File Processing Flow

```mermaid
sequenceDiagram
    participant UI as "Gradio UI<br/>[app.py:197-270]"
    participant IMPL as "Translation Implementation<br/>(NLLB or DeepL)"
    participant WRITER as "SubtitleWriter<br/>[subtitle_manager.py]"
    participant FILE as "File System"
    
    UI->>IMPL: translate_file(fileobjs, params)
    IMPL->>IMPL: cache_parameters()
    IMPL->>IMPL: update_model() / setup API
    
    loop For each file
        IMPL->>WRITER: get_writer(file_ext, output_dir)
        WRITER-->>IMPL: Writer instance
        IMPL->>WRITER: to_segments(file_path)
        WRITER-->>IMPL: List[Segment]
        
        loop For each segment
            IMPL->>IMPL: translate(segment.text)
            IMPL->>IMPL: Update segment.text
        end
        
        IMPL->>WRITER: generate_file(output_dir, file_name, format, segments)
        WRITER->>FILE: Write translated file
        WRITER-->>IMPL: (subtitle_text, file_path)
    end
    
    IMPL->>IMPL: offload()
    IMPL-->>UI: [result_text, output_paths]
```

**Sources:** [modules/translation/translation_base.py:46-131](), [modules/translation/deepl_api.py:97-174]()

### Segment Structure

Subtitle segments maintain timing and text information during translation:

```python
# Segment attributes used during translation
segment.start      # Start time (seconds)
segment.end        # End time (seconds)  
segment.text       # Text content (modified during translation)
segment.words      # Optional word-level timing (preserved)
```

The translation process:
1. Parses segments using format-specific writers (SRT, WebVTT, etc.)
2. Translates only the `text` field
3. Preserves timing information (`start`, `end`, `words`)
4. Writes back to the same format with translated text

**Sources:** [modules/translation/translation_base.py:96-112]()

### Batch Processing Differences

**NLLB** processes segments individually:
- Each segment translated separately via `translate(segment.text, max_length)` at [modules/translation/translation_base.py:103]()
- Progress updated per segment

**DeepL** processes segments in batches:
- Groups up to 50 segments per API request at [modules/translation/deepl_api.py:147-154]()
- Reduces API calls and improves throughput
- Configurable via `self.max_text_batch_size` at [modules/translation/deepl_api.py:92]()

**Sources:** [modules/translation/translation_base.py:101-104](), [modules/translation/deepl_api.py:147-154]()

---

## Parameter Management

### Parameter Caching

Both implementations cache user parameters to `default_parameters.yaml` for persistence across sessions. The YAML structure:

```yaml
translation:
  add_timestamp: true
  deepl:
    api_key: "your-api-key-here"
    is_pro: false
    source_lang: "Auto-Detect"
    target_lang: "English"
  nllb:
    model_size: "facebook/nllb-200-distilled-600M"
    source_lang: "English"
    target_lang: "Japanese"
    max_length: 200
```

### Caching Implementation

**TranslationBase.cache_parameters()** at [modules/translation/translation_base.py:167-186]():
- Loads existing YAML configuration
- Updates `translation.nllb` section with provided parameters
- Validates language codes (converts NLLB codes to display names if needed)
- Saves updated configuration back to disk

**DeepLAPI.cache_parameters()** at [modules/translation/deepl_api.py:203-217]():
- Similar pattern for `translation.deepl` section
- Stores API key (sensitive data stored in YAML)
- Stores Pro user flag and language preferences

**Sources:** [modules/translation/translation_base.py:167-186](), [modules/translation/deepl_api.py:203-217]()

### Parameter Loading in UI

The UI loads default parameters at application startup [app.py:45]():

```python
self.default_params = load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)
```

These defaults populate Gradio components:

| Component | Parameter Path | Code Reference |
|-----------|---------------|----------------|
| NLLB Model | `translation.nllb.model_size` | [app.py:238]() |
| NLLB Source Lang | `translation.nllb.source_lang` | [app.py:241]() |
| NLLB Target Lang | `translation.nllb.target_lang` | [app.py:244]() |
| NLLB Max Length | `translation.nllb.max_length` | [app.py:247]() |
| DeepL API Key | `translation.deepl.api_key` | [app.py:204]() |
| DeepL Source Lang | `translation.deepl.source_lang` | [app.py:207]() |
| DeepL Target Lang | `translation.deepl.target_lang` | [app.py:211]() |
| DeepL Pro Flag | `translation.deepl.is_pro` | [app.py:214]() |
| Add Timestamp | `translation.add_timestamp` | [app.py:216, 250]() |

**Sources:** [app.py:99-102](), [app.py:197-270]()

---

## Device Management and Resource Handling

### Device Selection

Translation implementations automatically select the best available compute device:

```mermaid
graph TD
    START["get_device()<br/>[translation_base.py:132]"] --> CHECK_CUDA{"torch.cuda<br/>available?"}
    CHECK_CUDA -->|Yes| CUDA["Return 'cuda'"]
    CHECK_CUDA -->|No| CHECK_XPU{"torch.xpu<br/>available?"}
    CHECK_XPU -->|Yes| XPU["Return 'xpu'<br/>(Intel GPU)"]
    CHECK_XPU -->|No| CHECK_MPS{"torch.backends.mps<br/>available?"}
    CHECK_MPS -->|Yes| MPS["Return 'mps'<br/>(Apple Metal)"]
    CHECK_MPS -->|No| CPU["Return 'cpu'"]
```

The device is assigned during initialization:
- **NLLBInference**: Device set at [modules/translation/translation_base.py:28]() and used in pipeline creation at [modules/translation/nllb_inference.py:67]()
- **DeepL**: Device not applicable (cloud API)

**Sources:** [modules/translation/translation_base.py:132-141](), [modules/translation/nllb_inference.py:62-67]()

### Model Offloading

The `offload()` method at [modules/translation/translation_base.py:143-155]() ensures proper resource cleanup:

**Step 1: Delete Model**
```python
if self.model is not None:
    del self.model
    self.model = None
```

**Step 2: Device-Specific Cache Clearing**
```python
if self.device == "cuda":
    torch.cuda.empty_cache()
    torch.cuda.reset_max_memory_allocated()
elif self.device == "xpu":
    torch.xpu.empty_cache()
    torch.xpu.reset_accumulated_memory_stats()
    torch.xpu.reset_peak_memory_stats()
```

**Step 3: Garbage Collection**
```python
gc.collect()
```

**Offloading Trigger Points:**
- After `translate_file()` completes (success or failure) via `finally` block at [modules/translation/translation_base.py:130]()
- Not called for DeepL (no models to offload)

**Sources:** [modules/translation/translation_base.py:143-155](), [modules/translation/translation_base.py:126-130]()

---

## UI Integration

The translation UI is implemented as the "T2T Translation" tab at [app.py:197-270]() with two sub-tabs for different providers.

### UI Component Structure

```mermaid
graph TB
    subgraph "T2T Translation Tab [app.py:197]"
        FILE_INPUT["file_subs<br/>gr.Files<br/>Subtitle file upload<br/>[app.py:199]"]
        
        subgraph "DeepL API Sub-Tab [app.py:201]"
            DEEPL_KEY["tb_api_key<br/>gr.Textbox<br/>[app.py:203]"]
            DEEPL_SRC["dd_source_lang<br/>gr.Dropdown<br/>[app.py:206]"]
            DEEPL_TGT["dd_target_lang<br/>gr.Dropdown<br/>[app.py:210]"]
            DEEPL_PRO["cb_is_pro<br/>gr.Checkbox<br/>[app.py:214]"]
            DEEPL_TS["cb_timestamp<br/>gr.Checkbox<br/>[app.py:216]"]
            DEEPL_BTN["btn_run<br/>TRANSLATE SUBTITLE FILE<br/>[app.py:220]"]
        end
        
        subgraph "NLLB Sub-Tab [app.py:236]"
            NLLB_MODEL["dd_model_size<br/>gr.Dropdown<br/>[app.py:238]"]
            NLLB_SRC["dd_source_lang<br/>gr.Dropdown<br/>[app.py:240]"]
            NLLB_TGT["dd_target_lang<br/>gr.Dropdown<br/>[app.py:243]"]
            NLLB_MAX["nb_max_length<br/>gr.Number<br/>[app.py:247]"]
            NLLB_TS["cb_timestamp<br/>gr.Checkbox<br/>[app.py:250]"]
            NLLB_BTN["btn_run<br/>TRANSLATE SUBTITLE FILE<br/>[app.py:254]"]
            NLLB_VRAM["md_vram_table<br/>gr.HTML<br/>VRAM requirements<br/>[app.py:260]"]
        end
        
        OUTPUT["tb_indicator<br/>gr.Textbox<br/>Status output"]
        FILES["files_subtitles<br/>gr.Files<br/>Download links"]
        FOLDER["btn_openfolder<br/>Open output folder"]
    end
    
    FILE_INPUT --> DEEPL_BTN
    FILE_INPUT --> NLLB_BTN
    
    DEEPL_BTN --> DEEPL_API_CALL["self.deepl_api.translate_deepl()<br/>[app.py:226]"]
    NLLB_BTN --> NLLB_CALL["self.nllb_inf.translate_file()<br/>[app.py:262]"]
    
    DEEPL_API_CALL --> OUTPUT
    DEEPL_API_CALL --> FILES
    NLLB_CALL --> OUTPUT
    NLLB_CALL --> FILES
    
    FOLDER --> OPEN_FOLDER["outputs/translations/<br/>[app.py:232, 268]"]
```

**Sources:** [app.py:197-270]()

### Instance Initialization

Translation instances are created during application startup at [app.py:37-43]():

```python
self.nllb_inf = NLLBInference(
    model_dir=self.args.nllb_model_dir,
    output_dir=os.path.join(self.args.output_dir, "translations")
)
self.deepl_api = DeepLAPI(
    output_dir=os.path.join(self.args.output_dir, "translations")
)
```

Default directory paths from [modules/utils/paths.py]():
- `nllb_model_dir`: `models/nllb/`
- Output directory: `outputs/translations/`

**Sources:** [app.py:37-43]()

### Button Click Handlers

**DeepL Translation** at [app.py:226-229]():
```python
btn_run.click(
    fn=self.deepl_api.translate_deepl,
    inputs=[tb_api_key, file_subs, dd_source_lang, dd_target_lang, cb_is_pro, cb_timestamp],
    outputs=[tb_indicator, files_subtitles]
)
```

**NLLB Translation** at [app.py:262-265]():
```python
btn_run.click(
    fn=self.nllb_inf.translate_file,
    inputs=[file_subs, dd_model_size, dd_source_lang, dd_target_lang, nb_max_length, cb_timestamp],
    outputs=[tb_indicator, files_subtitles]
)
```

Both handlers return:
1. Status text for `tb_indicator` (includes preview of translated content)
2. List of file paths for `files_subtitles` (downloadable outputs)

**Sources:** [app.py:226-229](), [app.py:262-265]()

### Output Folder Access

Both sub-tabs provide folder open buttons at [app.py:231-234]() and [app.py:267-270]():

```python
btn_openfolder.click(
    fn=lambda: self.open_folder(os.path.join(self.args.output_dir, "translations")),
    inputs=None,
    outputs=None
)
```

The `open_folder()` method at [app.py:324-330]() opens the file explorer to the translations directory or creates it if missing.

**Sources:** [app.py:231-234](), [app.py:267-270](), [app.py:324-330]()

---

# Page: NLLB Translation

# NLLB Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [configs/default_parameters.yaml](configs/default_parameters.yaml)
- [configs/translation.yaml](configs/translation.yaml)
- [modules/translation/deepl_api.py](modules/translation/deepl_api.py)
- [modules/translation/nllb_inference.py](modules/translation/nllb_inference.py)
- [modules/translation/translation_base.py](modules/translation/translation_base.py)
- [modules/ui/__init__.py](modules/ui/__init__.py)
- [modules/ui/htmls.py](modules/ui/htmls.py)

</details>



This document covers the NLLB (No Language Left Behind) model-based translation implementation in Whisper-WebUI. NLLB provides local, offline translation for subtitle files across 200+ languages using Meta's transformer models.

For cloud-based translation using the DeepL API, see [DeepL API Integration](#5.2). For the abstract translation interface that both implementations extend, see [Translation System](#5).

## Overview

The NLLB translation system provides local inference for translating subtitle files without requiring external API calls. It uses Meta AI's NLLB-200 models from HuggingFace, which are sequence-to-sequence transformer models trained on 200+ languages.

**Key characteristics:**
- **Local inference**: No API keys or internet connection required after model download
- **200+ language support**: Covers low-resource languages not available in commercial APIs
- **Three model sizes**: 3.3B, 1.3B, and 600M parameter variants with different VRAM requirements
- **Batch-free processing**: Translates one segment at a time to minimize memory usage
- **Automatic device selection**: Supports CUDA, XPU, MPS, and CPU

The implementation is located in the `NLLBInference` class at [modules/translation/nllb_inference.py:9-83]().

Sources: [modules/translation/nllb_inference.py:1-291](), [modules/translation/translation_base.py:16-187]()

## Class Architecture

```mermaid
classDiagram
    class TranslationBase {
        <<abstract>>
        +str model_dir
        +str output_dir
        +device
        +model
        +current_model_size
        +translate(text, max_length)* 
        +update_model(model_size, src_lang, tgt_lang, progress)*
        +translate_file(fileobjs, model_size, src_lang, tgt_lang, max_length, add_timestamp, progress)
        +get_device()
        +offload()
        +cache_parameters()
    }
    
    class NLLBInference {
        +AutoTokenizer tokenizer
        +Pipeline pipeline
        +list available_models
        +list available_source_langs
        +list available_target_langs
        +translate(text, max_length)
        +update_model(model_size, src_lang, tgt_lang, progress)
        +is_model_exists(model_size)
    }
    
    class AutoModelForSeq2SeqLM {
        <<HuggingFace>>
        +from_pretrained()
    }
    
    class AutoTokenizer {
        <<HuggingFace>>
        +from_pretrained()
    }
    
    class Pipeline {
        <<HuggingFace>>
        +__call__(text, max_length)
    }
    
    TranslationBase <|-- NLLBInference
    NLLBInference --> AutoModelForSeq2SeqLM : uses
    NLLBInference --> AutoTokenizer : uses
    NLLBInference --> Pipeline : creates
```

**Class Hierarchy: NLLB Translation Components**

The `NLLBInference` class extends the abstract `TranslationBase` interface, implementing the two required methods: `translate()` for single-text translation and `update_model()` for model loading. The base class provides the file processing logic in `translate_file()`, which iterates through subtitle segments and calls the concrete `translate()` implementation.

Sources: [modules/translation/nllb_inference.py:9-23](), [modules/translation/translation_base.py:16-44]()

## Model Variants and Selection

The NLLB system supports three model sizes with different accuracy and resource trade-offs:

| Model Name | Parameters | VRAM Requirement | HuggingFace ID |
|------------|-----------|------------------|----------------|
| nllb-200-3.3B | 3.3 billion | ~16GB | `facebook/nllb-200-3.3B` |
| nllb-200-1.3B | 1.3 billion | ~8GB | `facebook/nllb-200-1.3B` |
| nllb-200-distilled-600M | 600 million | ~4GB | `facebook/nllb-200-distilled-600M` |

These models are defined in [modules/translation/nllb_inference.py:19]() and their VRAM requirements are documented in [modules/ui/htmls.py:68-92]().

### Model Storage and Caching

Models are downloaded from HuggingFace Hub on first use and cached locally:

```mermaid
flowchart TB
    START["update_model() called"]
    CHECK{"Model already<br/>loaded?"}
    EXISTS{"Model exists<br/>in cache?"}
    
    DOWNLOAD["Download from HuggingFace<br/>AutoModelForSeq2SeqLM.from_pretrained()<br/>local_files_only=False"]
    LOAD["Load from cache<br/>AutoModelForSeq2SeqLM.from_pretrained()<br/>local_files_only=True"]
    
    TOKENIZER["Load tokenizer<br/>AutoTokenizer.from_pretrained()"]
    PIPELINE["Create pipeline<br/>pipeline('translation', model, tokenizer, src_lang, tgt_lang, device)"]
    
    READY["Model ready for translation"]
    
    START --> CHECK
    CHECK -->|"model_size == current_model_size<br/>AND model is not None"| READY
    CHECK -->|No| EXISTS
    EXISTS -->|"is_model_exists() == True"| LOAD
    EXISTS -->|False| DOWNLOAD
    LOAD --> TOKENIZER
    DOWNLOAD --> TOKENIZER
    TOKENIZER --> PIPELINE
    PIPELINE --> READY
```

**Model Loading and Caching Workflow**

The `is_model_exists()` method at [modules/translation/nllb_inference.py:69-82]() checks for cached models by looking for directories matching the pattern `models--facebook--{model_name}` in the `NLLB_MODELS_DIR`.

Sources: [modules/translation/nllb_inference.py:34-67](), [modules/translation/nllb_inference.py:69-82](), [modules/utils/paths.py]()

## Language Support

NLLB supports 200+ languages with various scripts. The language mapping is defined in the `NLLB_AVAILABLE_LANGS` dictionary at [modules/translation/nllb_inference.py:85-290]().

### Language Code Format

NLLB uses a specific language code format: `{language}_{script}`, where:
- **Language**: ISO 639-3 language code (e.g., `eng`, `fra`, `jpn`)
- **Script**: ISO 15924 script code (e.g., `Latn`, `Arab`, `Cyrl`)

Examples:
- English: `eng_Latn`
- Arabic: `arb_Arab`
- Japanese: `jpn_Jpan`
- Chinese (Simplified): `zho_Hans`
- Chinese (Traditional): `zho_Hant`

### Language Validation

```mermaid
flowchart LR
    INPUT["Input language<br/>'English'"]
    CHECK{"In<br/>NLLB_AVAILABLE_LANGS<br/>keys?"}
    MAP["Map to code<br/>NLLB_AVAILABLE_LANGS[lang]<br/>→ 'eng_Latn'"]
    ALREADY{"Already<br/>in format?"}
    ERROR["Raise ValueError"]
    OUTPUT["Use language code<br/>'eng_Latn'"]
    
    INPUT --> CHECK
    CHECK -->|Yes| MAP
    CHECK -->|No| ALREADY
    ALREADY -->|"e.g., 'eng_Latn'"| OUTPUT
    ALREADY -->|No| ERROR
    MAP --> OUTPUT
```

**Language Code Validation and Mapping**

The `validate_language()` function at [modules/translation/nllb_inference.py:40-45]() handles both human-readable language names and NLLB language codes.

Sources: [modules/translation/nllb_inference.py:85-290](), [modules/translation/nllb_inference.py:40-48]()

## Translation Pipeline

### Single Text Translation

The core translation method is `translate()` at [modules/translation/nllb_inference.py:24-32]():

```mermaid
flowchart LR
    INPUT["text: str<br/>max_length: int"]
    PIPELINE["self.pipeline(text, max_length)"]
    RESULT["result[0]['translation_text']"]
    OUTPUT["translated_text: str"]
    
    INPUT --> PIPELINE
    PIPELINE --> RESULT
    RESULT --> OUTPUT
```

**Single Text Translation Flow**

The HuggingFace pipeline handles tokenization, model inference, and decoding internally. The `max_length` parameter limits the output token length to prevent excessively long translations.

Sources: [modules/translation/nllb_inference.py:24-32]()

### File Translation Workflow

The complete file translation process is handled by the base class method `translate_file()` at [modules/translation/translation_base.py:46-131]():

```mermaid
flowchart TB
    START["translate_file(fileobjs, model_size,<br/>src_lang, tgt_lang, max_length, add_timestamp)"]
    
    CACHE["cache_parameters()<br/>Save to default_parameters.yaml"]
    UPDATE["update_model()<br/>Load/initialize NLLB model"]
    
    LOOP_START["For each file in fileobjs"]
    PARSE["get_writer(file_ext, output_dir)<br/>writer.to_segments(fileobj)"]
    
    SEG_LOOP["For each segment"]
    TRANSLATE["self.translate(segment.text, max_length)"]
    UPDATE_SEG["segment.text = translated_text"]
    
    GENERATE["generate_file(output_dir, output_file_name,<br/>output_format, result, add_timestamp)"]
    
    BUILD["Build total_result string<br/>and output_file_paths list"]
    RETURN["Return [gr_str, output_file_paths]"]
    
    OFFLOAD["offload()<br/>Free GPU memory"]
    
    START --> CACHE
    CACHE --> UPDATE
    UPDATE --> LOOP_START
    LOOP_START --> PARSE
    PARSE --> SEG_LOOP
    SEG_LOOP --> TRANSLATE
    TRANSLATE --> UPDATE_SEG
    UPDATE_SEG --> SEG_LOOP
    SEG_LOOP --> GENERATE
    GENERATE --> LOOP_START
    LOOP_START --> BUILD
    BUILD --> OFFLOAD
    OFFLOAD --> RETURN
```

**Complete File Translation Workflow**

The workflow processes subtitle files segment-by-segment, translating each text portion individually. This approach minimizes memory usage compared to batch processing, at the cost of slightly longer processing time.

Sources: [modules/translation/translation_base.py:46-131]()

## Integration with Pipeline System

```mermaid
flowchart TB
    subgraph "HuggingFace Transformers"
        MODEL["AutoModelForSeq2SeqLM<br/>facebook/nllb-200-*"]
        TOKENIZER["AutoTokenizer"]
        PIPE["Pipeline('translation')"]
    end
    
    subgraph "NLLBInference Class"
        INIT["__init__()<br/>models/nllb/<br/>outputs/translation/"]
        UPDATE["update_model()<br/>Load model & tokenizer<br/>Create pipeline"]
        TRANSLATE["translate(text, max_length)<br/>self.pipeline(text)"]
        EXISTS["is_model_exists()<br/>Check cache"]
    end
    
    subgraph "TranslationBase"
        TRANSLATE_FILE["translate_file()<br/>Process subtitle segments"]
        OFFLOAD["offload()<br/>Free VRAM"]
        CACHE["cache_parameters()<br/>Save to YAML"]
        GET_DEVICE["get_device()<br/>cuda/xpu/mps/cpu"]
    end
    
    subgraph "File Utilities"
        WRITER["get_writer(file_ext)<br/>SRT/VTT/TXT/LRC"]
        SEGMENTS["writer.to_segments()<br/>Parse subtitle file"]
        GENERATE["generate_file()<br/>Create output file"]
    end
    
    UPDATE --> EXISTS
    EXISTS -->|"Not in cache"| MODEL
    EXISTS -->|"In cache"| MODEL
    MODEL --> UPDATE
    TOKENIZER --> UPDATE
    UPDATE --> PIPE
    PIPE --> TRANSLATE
    
    TRANSLATE_FILE --> CACHE
    TRANSLATE_FILE --> UPDATE
    TRANSLATE_FILE --> WRITER
    WRITER --> SEGMENTS
    SEGMENTS --> TRANSLATE
    TRANSLATE --> GENERATE
    GENERATE --> OFFLOAD
    
    GET_DEVICE --> UPDATE
```

**NLLB System Component Integration**

The NLLB inference system integrates with multiple components: HuggingFace Transformers for model loading, the base translation interface for file processing, and subtitle utilities for parsing and generating output files.

Sources: [modules/translation/nllb_inference.py:9-83](), [modules/translation/translation_base.py:16-187](), [modules/utils/subtitle_manager.py]()

## Device Management and Memory

### Automatic Device Selection

The `get_device()` method at [modules/translation/translation_base.py:132-141]() automatically selects the best available device:

1. **CUDA** (NVIDIA GPUs): Checked with `torch.cuda.is_available()`
2. **XPU** (Intel GPUs): Checked with `torch.xpu.is_available()`
3. **MPS** (Apple Silicon): Checked with `torch.backends.mps.is_available()`
4. **CPU**: Fallback if no GPU available

### Memory Management

The `offload()` method at [modules/translation/translation_base.py:143-155]() implements comprehensive memory cleanup:

```mermaid
flowchart TB
    START["offload() called"]
    DELETE["Delete model<br/>self.model = None"]
    
    CUDA{"device == 'cuda'?"}
    XPU{"device == 'xpu'?"}
    
    CUDA_CLEAR["torch.cuda.empty_cache()<br/>torch.cuda.reset_max_memory_allocated()"]
    XPU_CLEAR["torch.xpu.empty_cache()<br/>torch.xpu.reset_accumulated_memory_stats()<br/>torch.xpu.reset_peak_memory_stats()"]
    
    GC["gc.collect()<br/>Force garbage collection"]
    DONE["Memory freed"]
    
    START --> DELETE
    DELETE --> CUDA
    CUDA -->|Yes| CUDA_CLEAR
    CUDA -->|No| XPU
    CUDA_CLEAR --> GC
    XPU -->|Yes| XPU_CLEAR
    XPU -->|No| GC
    XPU_CLEAR --> GC
    GC --> DONE
```

**Memory Offload Workflow**

The offload operation is automatically called at the end of `translate_file()` to free VRAM, allowing other operations to use GPU resources.

Sources: [modules/translation/translation_base.py:132-155]()

## Configuration and Parameters

### Default Configuration

NLLB parameters are stored in [configs/default_parameters.yaml:62-66]():

```yaml
translation:
  nllb:
    model_size: "facebook/nllb-200-1.3B"
    source_lang: null
    target_lang: null
    max_length: 200
```

### Parameter Caching

The `cache_parameters()` method at [modules/translation/translation_base.py:167-186]() saves user selections:

| Parameter | Description | Validation |
|-----------|-------------|------------|
| `model_size` | HuggingFace model ID | Must be one of three available models |
| `source_lang` | Source language code | Converted from display name to code if needed |
| `target_lang` | Target language code | Converted from display name to code if needed |
| `max_length` | Maximum output tokens | Integer value (default: 200) |
| `add_timestamp` | Append timestamp to filename | Boolean |

The validation logic at [modules/translation/translation_base.py:172-176]() converts human-readable language names to NLLB codes by checking if the input is in `NLLB_AVAILABLE_LANGS.values()` and reversing the lookup if necessary.

Sources: [configs/default_parameters.yaml:62-66](), [modules/translation/translation_base.py:167-186]()

## UI Integration

### Gradio Interface Components

The NLLB translation interface is part of the "T2T Translation" tab in the main application. Key UI components include:

- **Model dropdown**: Selects from three NLLB model variants
- **Source language dropdown**: Populated from `NLLB_AVAILABLE_LANGS.keys()`
- **Target language dropdown**: Populated from `NLLB_AVAILABLE_LANGS.keys()`
- **Max length input**: Sets maximum translation output length
- **Add timestamp checkbox**: Appends timestamp to output filenames
- **VRAM table**: Displays memory requirements (from [modules/ui/htmls.py:45-97]())

### Localization

UI strings are localized in [configs/translation.yaml]() with translations for 14 languages. Key strings:
- Line 47: `"NLLB: NLLB"`
- Line 48: `"T2T Translation: T2T Translation"`
- Line 40: `"Upload Subtitle Files to translate here"`
- Line 42: `"Source Language: Source Language"`
- Line 43: `"Target Language: Target Language"`

Sources: [modules/ui/htmls.py:45-97](), [configs/translation.yaml:40-48]()

## Error Handling and Validation

### Language Validation

The `validate_language()` function at [modules/translation/nllb_inference.py:40-45]() raises a `ValueError` if a language is not supported:

```python
if lang not in NLLB_AVAILABLE_LANGS.values():
    raise ValueError(f"Language '{lang}' is not supported. Use one of: {list(NLLB_AVAILABLE_LANGS.keys())}")
```

### Exception Handling

The `translate_file()` method at [modules/translation/translation_base.py:126-130]() includes a try-finally block to ensure memory cleanup:

```python
try:
    # Translation logic
except Exception as e:
    print(f"Error translating file: {e}")
    raise
finally:
    self.offload()  # Always free memory
```

This ensures that GPU memory is released even if translation fails.

Sources: [modules/translation/nllb_inference.py:40-45](), [modules/translation/translation_base.py:126-131]()

## Output File Generation

### File Naming Convention

Output files are generated by `generate_file()` with optional timestamps:

- Without timestamp: `{original_filename}{extension}`
- With timestamp: `{original_filename}-{YYYYMMDD_HHMMSS}{extension}`

### Output Directory Structure

Translated files are saved to `TRANSLATION_OUTPUT_DIR` (defined in [modules/utils/paths.py]()):

```
outputs/
└── translation/
    ├── subtitle1-20240115_143022.srt
    ├── subtitle2-20240115_143045.vtt
    └── subtitle3-20240115_143108.txt
```

### Supported Formats

NLLB translation supports the same subtitle formats as the transcription pipeline:
- **SRT** (SubRip)
- **VTT** (WebVTT)
- **TXT** (Plain text)
- **LRC** (Lyric format)

Format detection and parsing is handled by `get_writer()` at [modules/translation/translation_base.py:99]().

Sources: [modules/translation/translation_base.py:106-112](), [modules/utils/subtitle_manager.py](), [modules/utils/paths.py]()

## Performance Characteristics

### Memory Usage

| Model | VRAM (GPU) | RAM (CPU) | Load Time |
|-------|------------|-----------|-----------|
| 3.3B | ~16GB | ~32GB | ~20-30s |
| 1.3B | ~8GB | ~16GB | ~10-15s |
| 600M | ~4GB | ~8GB | ~5-10s |

### Translation Speed

Translation speed depends on:
- **Model size**: Smaller models translate faster
- **Device**: GPU (CUDA/XPU/MPS) >> CPU
- **Text length**: Longer segments take more time
- **Max length**: Higher values increase inference time

### Batch Processing

Unlike some translation systems, NLLB processes segments sequentially rather than in batches. This trade-off:
- **Advantages**: Lower memory footprint, more predictable VRAM usage
- **Disadvantages**: Slower for large files with many segments

The sequential processing is implemented at [modules/translation/translation_base.py:101-104]() where each segment is translated individually in a loop.

Sources: [modules/ui/htmls.py:68-92](), [modules/translation/translation_base.py:101-104]()

---

# Page: DeepL API Integration

# DeepL API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/default_parameters.yaml](configs/default_parameters.yaml)
- [modules/translation/deepl_api.py](modules/translation/deepl_api.py)
- [modules/translation/nllb_inference.py](modules/translation/nllb_inference.py)
- [modules/translation/translation_base.py](modules/translation/translation_base.py)

</details>



This document details the DeepL API Integration in Whisper-WebUI, which provides professional-grade machine translation capabilities as an alternative to the local NLLB translation model. For information about the local translation option, see [NLLB Translation](#5.1).

## Overview

The DeepL API integration allows users to leverage DeepL's powerful translation service directly from the Whisper-WebUI interface. This integration is particularly useful when higher quality translations are required or when translating to languages that are not well-supported by the local NLLB model.

```mermaid
flowchart TD
    subgraph "Translation Services"
        direction LR
        A["App Class"] --> T["Translation Options"]
        T --> NLLB["NLLBInference (Local)"]
        T --> DeepL["DeepLAPI (External API)"]
    end

    subgraph "Translation Process"
        direction TB
        SubtitleFiles["Subtitle Files"] --> DAPI["DeepLAPI.translate_deepl()"]
        DAPI --> RequestAPI["request_deepl_translate()"]
        RequestAPI --> DeepLServer["DeepL API Server"]
        DeepLServer --> TranslatedText["Translated Text"]
        TranslatedText --> OutputFiles["Output Files"]
    end
```

Sources: [modules/translation/deepl_api.py:87-104](), [modules/translation/translation_base.py:16-36]()

## DeepL API Class Structure

The DeepL API integration is implemented through the `DeepLAPI` class, which is responsible for handling the translation process using DeepL's services. Unlike the NLLB translation, which inherits from `TranslationBase`, the DeepL API implementation is a standalone class that directly interfaces with the external API.

```mermaid
classDiagram
    class DeepLAPI {
        +api_interval: int
        +max_text_batch_size: int
        +available_target_langs: dict
        +available_source_langs: dict
        +output_dir: str
        +translate_deepl(auth_key, fileobjs, source_lang, target_lang, is_pro, add_timestamp, progress)
        +request_deepl_translate(auth_key, text, source_lang, target_lang, is_pro)
        +cache_parameters(api_key, is_pro, source_lang, target_lang, add_timestamp)
    }
    
    class App {
        +deepl_api: DeepLAPI
    }
    
    App --> DeepLAPI : uses
```

Sources: [modules/translation/deepl_api.py:87-102]()

## Translation Process Flow

The DeepL API integration follows a specific workflow to translate subtitle files. The process begins with the user providing an API key and selecting source and target languages, then proceeds through text extraction, batched API requests, and subtitle file generation.

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant DeepLAPI as "DeepLAPI"
    participant DeepLServer as "DeepL API Server"
    participant FileSystem

    User->>GradioUI: Upload subtitle files
    User->>GradioUI: Enter API key
    User->>GradioUI: Select source/target languages
    GradioUI->>DeepLAPI: translate_deepl()
    DeepLAPI->>FileSystem: Load subtitle files
    DeepLAPI->>DeepLAPI: Extract text segments
    
    loop For each batch of text segments
        DeepLAPI->>DeepLServer: request_deepl_translate()
        DeepLServer-->>DeepLAPI: Return translated text
        DeepLAPI->>DeepLAPI: Update segments with translations
    end
    
    DeepLAPI->>FileSystem: Write translated subtitle files
    DeepLAPI-->>GradioUI: Return results
    GradioUI-->>User: Display translated subtitles
```

Sources: [modules/translation/deepl_api.py:97-174]()

## API Key and Authentication

The DeepL API requires authentication using an API key. Users must provide their own API key to use this feature. The system supports both DeepL Pro and DeepL Free API accounts with different endpoints.

| API Type | Endpoint |
|----------|----------|
| DeepL Pro | https://api.deepl.com/v2/translate |
| DeepL Free | https://api-free.deepl.com/v2/translate |

Sources: [modules/translation/deepl_api.py:190-193]()

## Supported Languages

The DeepL API integration supports a wide range of source and target languages. These are defined in two dictionaries:

1. `DEEPL_AVAILABLE_SOURCE_LANGS` - Languages that can be translated from, including automatic language detection
2. `DEEPL_AVAILABLE_TARGET_LANGS` - Languages that can be translated to

Example of supported languages:

| Language Name | Language Code |
|---------------|---------------|
| English | EN |
| German | DE |
| French | FR |
| Spanish | ES |
| Japanese | JA |
| Korean | KO |
| Chinese (simplified) | ZH |

Sources: [modules/translation/deepl_api.py:17-84]()

## Translation Method Implementation

The core functionality resides in the `translate_deepl` method, which takes subtitle files and translates them using the DeepL API. The method follows these steps:

1. Validate and process input files
2. Cache parameters for future use
3. For each file:
   - Extract text segments
   - Batch segments for efficient API usage
   - Request translations
   - Reconstruct subtitle files with translations

The actual API communication happens in the `request_deepl_translate` method, which:
1. Validates the source and target languages
2. Prepares the API request with appropriate headers and data
3. Sends the request to the DeepL API
4. Processes the response
5. Introduces a delay to respect API rate limits

Sources: [modules/translation/deepl_api.py:97-201]()

## Parameter Caching

The DeepLAPI class includes a method to cache user parameters for convenience in future sessions:

```mermaid
flowchart TD
    subgraph "Parameter Caching"
        CP["cache_parameters()"] --> LP["load_yaml()"]
        LP --> UC["Update cached params"]
        UC --> SP["save_yaml()"]
    end
```

The cached parameters include:
- API key
- Pro/Free account status
- Source language
- Target language
- Timestamp preference

Sources: [modules/translation/deepl_api.py:204-217]()

## Batching Strategy

To optimize API usage and handle large subtitle files efficiently, the DeepL integration implements a batching strategy that:

1. Splits the subtitle segments into batches of a fixed size (default: 50)
2. Processes each batch separately
3. Combines the results back into a complete subtitle file

This approach helps to:
- Stay within API request size limits
- Provide progress feedback during translation
- Handle large files efficiently

Sources: [modules/translation/deepl_api.py:148-153]()

## Integration with Subtitle Manager

The DeepL API integration works with the application's subtitle management system to:

1. Extract text from various subtitle formats
2. Apply translations to the extracted text
3. Generate new subtitle files in the original format with translated content

The system supports various subtitle formats including SRT, WebVTT, and plain text.

Sources: [modules/translation/deepl_api.py:143-162]()

## Error Handling

The DeepL API integration includes basic error handling for:
- Invalid source or target languages
- API authentication issues
- Network errors during API requests

When errors occur, they are caught and propagated with informative messages.

Sources: [modules/translation/deepl_api.py:183-188]()

## Comparison with NLLB Translation

| Feature | DeepL API | NLLB Translation |
|---------|-----------|------------------|
| Translation Quality | Professional-grade | Research-quality |
| Setup | Requires API key | No external dependencies |
| Cost | Usage-based pricing | Free (local) |
| Language Support | ~30 languages | ~200 languages |
| Privacy | Sends data to external service | All processing is local |
| Implementation | `DeepLAPI` class | `NLLBInference` class (inherits from `TranslationBase`) |
| Model Size | N/A (cloud service) | Options from 600M to 3.3B parameters |

Sources: [modules/translation/deepl_api.py:87-102](), [modules/translation/nllb_inference.py:9-23]()

---

# Page: Output & File Management

# Output & File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [backend/tests/test_backend_bgm_separation.py](backend/tests/test_backend_bgm_separation.py)
- [modules/utils/constants.py](modules/utils/constants.py)
- [modules/utils/files_manager.py](modules/utils/files_manager.py)
- [modules/uvr/music_separator.py](modules/uvr/music_separator.py)
- [modules/whisper/base_transcription_pipeline.py](modules/whisper/base_transcription_pipeline.py)
- [modules/whisper/data_classes.py](modules/whisper/data_classes.py)
- [tests/test_config.py](tests/test_config.py)

</details>



This page documents the output file generation, directory structure, file naming conventions, and storage management in Whisper-WebUI. It covers subtitle file formats, BGM separation outputs, model caching locations, and how the application organizes and stores generated files.

For information about the transcription pipeline that generates these outputs, see [Transcription Pipeline](#3). For translation output specifics, see [Translation System](#5).

---

## Output Directory Structure

The application uses a hierarchical directory structure to organize different types of outputs and cached models. The root output directory is configurable via the `--output_dir` command-line argument, defaulting to `OUTPUT_DIR` constant.

```mermaid
graph TD
    ROOT["output_dir<br/>(Default: ./outputs)"]
    
    ROOT --> SUBTITLES["Subtitle Files<br/>*.srt, *.vtt, *.txt, *.lrc"]
    ROOT --> TRANS_DIR["translations/<br/>Translated Subtitles"]
    ROOT --> UVR_DIR["UVR/<br/>BGM Separation"]
    
    UVR_DIR --> INST["instrumental/<br/>Background Music"]
    UVR_DIR --> VOCALS["vocals/<br/>Voice Only"]
    
    ROOT_MODELS["models/<br/>(Model Storage)"]
    ROOT_MODELS --> WHISPER_DIR["Whisper/<br/>OpenAI Whisper Models"]
    ROOT_MODELS --> FASTER_DIR["faster-whisper/<br/>CTranslate2 Models"]
    ROOT_MODELS --> INSANE_DIR["insanely-fast-whisper/<br/>Optimized Models"]
    ROOT_MODELS --> DIAR_DIR["diarization/<br/>Pyannote Models"]
    ROOT_MODELS --> NLLB_DIR["nllb/<br/>Translation Models"]
    ROOT_MODELS --> UVR_MODELS["uvr/<br/>BGM Separation Models"]
```

**Sources:** [app.py:7-9](), [app.py:39-43](), [modules/uvr/music_separator.py:37-40]()

### Directory Initialization

The application automatically creates necessary directories during initialization:

| Component | Directory Creation | Code Reference |
|-----------|-------------------|----------------|
| Base Output | `os.makedirs(self.output_dir, exist_ok=True)` | [modules/whisper/base_transcription_pipeline.py:41]() |
| Model Storage | `os.makedirs(self.model_dir, exist_ok=True)` | [modules/whisper/base_transcription_pipeline.py:42]() |
| Translation Output | `os.path.join(self.args.output_dir, "translations")` | [app.py:39]() |
| BGM Instrumental | `os.path.join(self.output_dir, "instrumental")` | [modules/uvr/music_separator.py:37-39]() |
| BGM Vocals | `os.path.join(self.output_dir, "vocals")` | [modules/uvr/music_separator.py:38-40]() |

The `open_folder` static method in the `App` class creates directories if they don't exist when users attempt to open them via the folder button in the UI.

**Sources:** [modules/whisper/base_transcription_pipeline.py:38-42](), [app.py:324-330]()

---

## Subtitle File Formats

The application supports four subtitle formats, selectable via the `dd_file_format` dropdown component in the UI.

### Supported Formats

```mermaid
graph LR
    INPUT["Transcribed Segments<br/>List[Segment]"]
    
    INPUT --> GEN_FILE["generate_file()<br/>subtitle_manager"]
    
    GEN_FILE --> SRT["SRT Format<br/>SubRip Subtitle"]
    GEN_FILE --> VTT["WebVTT Format<br/>Web Video Text Tracks"]
    GEN_FILE --> TXT["TXT Format<br/>Plain Text"]
    GEN_FILE --> LRC["LRC Format<br/>Lyrics File"]
    
    SRT --> OPTIONS["writer_options<br/>highlight_words"]
    VTT --> OPTIONS
    TXT --> OPTIONS
    LRC --> OPTIONS
```

**Sources:** [app.py:61](), [modules/whisper/base_transcription_pipeline.py:260-262]()

### Format Selection and Options

The file format is controlled through the UI dropdown and passed to the transcription pipeline:

- **Format Dropdown**: `dd_file_format = gr.Dropdown(choices=["SRT", "WebVTT", "txt", "LRC"], ...)`
- **Default Format**: Loaded from `default_parameters.yaml` under `whisper.file_format`
- **Writer Options**: Configured based on `whisper_params.word_timestamps` setting

```python
writer_options = {
    "highlight_words": True if params.whisper.word_timestamps else False
}
```

**Sources:** [app.py:61](), [modules/whisper/base_transcription_pipeline.py:260-262](), [modules/whisper/base_transcription_pipeline.py:352-354]()

### File Generation Process

```mermaid
sequenceDiagram
    participant Pipeline as BaseTranscriptionPipeline
    participant Run as run()
    participant Transcribe as transcribe_file/mic/youtube()
    participant Manager as subtitle_manager
    participant FS as File System
    
    Pipeline->>Run: Audio + Parameters
    Run->>Run: Process Audio
    Run-->>Transcribe: List[Segment] + elapsed_time
    
    Transcribe->>Manager: generate_file()
    Note over Manager: output_dir<br/>output_file_name<br/>output_format<br/>result<br/>add_timestamp<br/>**writer_options
    
    Manager->>Manager: Format segments
    Manager->>FS: Write file
    FS-->>Manager: file_path
    Manager-->>Transcribe: (subtitle_text, file_path)
    
    Transcribe->>Transcribe: Read file content
    Transcribe-->>Pipeline: (result_str, file_path)
```

The `generate_file` function (from `modules.utils.subtitle_manager`) is called with the following parameters:
- `output_dir`: Target directory for the subtitle file
- `output_file_name`: Base name without extension
- `output_format`: One of ["SRT", "WebVTT", "txt", "LRC"]
- `result`: List of `Segment` objects containing transcription
- `add_timestamp`: Boolean to append timestamp to filename
- `**writer_options`: Additional options like `highlight_words`

**Sources:** [modules/whisper/base_transcription_pipeline.py:285-301](), [modules/whisper/base_transcription_pipeline.py:368-375](), [modules/whisper/base_transcription_pipeline.py:434-441]()

---

## File Naming Conventions

The application uses consistent naming patterns across different input sources and output types.

### Base Name Extraction by Source

```mermaid
graph TD
    SOURCE{Input Source}
    
    SOURCE -->|File Upload| FILE_NAME["Extract from file path<br/>os.path.basename(file)"]
    SOURCE -->|YouTube URL| YT_NAME["Sanitized video title<br/>safe_filename(yt.title)"]
    SOURCE -->|Microphone| MIC_NAME["Fixed name: 'Mic'"]
    SOURCE -->|UVR Separation| UVR_NAME["From audio input<br/>or timestamp-based"]
    
    FILE_NAME --> STRIP["Strip extension<br/>os.path.splitext()"]
    YT_NAME --> STRIP
    MIC_NAME --> ADD_TS
    UVR_NAME --> ADD_TS
    
    STRIP --> ADD_TS{add_timestamp?}
    ADD_TS -->|Yes| TIMESTAMP["Append timestamp<br/>generate_file()"]
    ADD_TS -->|No| FINAL["Final filename"]
    TIMESTAMP --> FINAL
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:282](), [modules/whisper/base_transcription_pipeline.py:367](), [modules/whisper/base_transcription_pipeline.py:433]()

### Timestamp Format

When `add_timestamp` is enabled (via `cb_timestamp` checkbox in UI), the `generate_file` function appends a timestamp to the filename. The timestamp format is determined by the `subtitle_manager` module implementation.

**UI Control**: 
```python
cb_timestamp = gr.Checkbox(
    value=whisper_params["add_timestamp"],
    label=_("Add a timestamp to the end of the filename"),
    interactive=True
)
```

**Sources:** [app.py:66-68](), [modules/whisper/base_transcription_pipeline.py:245]()

### BGM Separation Naming

Background music separation follows a distinct naming pattern:

| Input Type | Base Name Generation | Example Output |
|------------|---------------------|----------------|
| File Path | Extract basename | `song.mp3` → `song-instrumental.wav` |
| NumPy Array | Timestamp-based | `UVR-{timestamp}` → `UVR-0125143022-instrumental.wav` |
| Video File | Extract basename | `video.mp4` → `video-instrumental.wav` |

```python
if isinstance(audio, str):
    output_filename, ext = os.path.basename(audio), ".wav"
    output_filename, orig_ext = os.path.splitext(output_filename)
else:
    timestamp = datetime.now().strftime("%m%d%H%M%S")
    output_filename, ext = f"UVR-{timestamp}", ".wav"
```

Output files are always saved with the `.wav` extension and include suffixes:
- Instrumental: `{output_filename}-instrumental.wav`
- Vocals: `{output_filename}-vocals.wav`

**Sources:** [modules/uvr/music_separator.py:100-113](), [modules/uvr/music_separator.py:140-144]()

### Special Characters and Sanitization

For YouTube videos, the `safe_filename` function from `subtitle_manager` sanitizes the video title to ensure valid filenames across different operating systems.

**Sources:** [modules/whisper/base_transcription_pipeline.py:433]()

---

## Save Location Options

The application provides flexible output location options, particularly useful in Google Colab environments.

### Standard Output Flow

```mermaid
graph LR
    PROCESS["Pipeline Processing"]
    
    PROCESS --> STD_OUT["Standard Output<br/>output_dir/"]
    
    STD_OUT --> SUB_FILE["Subtitle File<br/>{name}.{format}"]
    
    subgraph "Gradio UI Display"
        TB_IND["tb_indicator<br/>Textbox"]
        FILES["files_subtitles<br/>gr.Files()"]
    end
    
    SUB_FILE --> TB_IND
    SUB_FILE --> FILES
    
    BTN_OPEN["btn_openfolder<br/>📂 Button"] -.->|opens| STD_OUT
```

**Sources:** [app.py:136-138](), [app.py:146]()

### Colab Mode: Dual Output

When running in Colab mode (`--colab` argument), the application offers additional options:

```mermaid
graph TD
    COLAB_MODE{Colab Mode Enabled}
    
    COLAB_MODE -->|Yes| INPUT_FOLDER["Input Folder Path<br/>tb_input_folder"]
    INPUT_FOLDER --> INCLUDE_SUB["Include Subdirectories?<br/>cb_include_subdirectory"]
    INPUT_FOLDER --> SAVE_SAME["Save at Same Dir?<br/>cb_save_same_dir"]
    
    SAVE_SAME -->|True| DUAL_SAVE["Dual Save Mode"]
    SAVE_SAME -->|False| STD_SAVE["Standard Save Only"]
    
    DUAL_SAVE --> SAME_DIR["Same as Input<br/>os.path.dirname(file)"]
    DUAL_SAVE --> OUTPUT_DIR["Standard Output<br/>self.output_dir"]
    
    STD_SAVE --> OUTPUT_DIR
    
    COLAB_MODE -->|No| STD_FLOW["Standard Flow Only"]
    STD_FLOW --> OUTPUT_DIR
```

**Implementation**:
```python
if save_same_dir and input_folder_path:
    output_dir = os.path.dirname(file)
    subtitle, file_path = generate_file(
        output_dir=output_dir,
        ...
    )

# Always save to standard output_dir as well
subtitle, file_path = generate_file(
    output_dir=self.output_dir,
    ...
)
```

**Sources:** [app.py:117-130](), [modules/whisper/base_transcription_pipeline.py:283-301]()

| Parameter | Type | Purpose | Visibility |
|-----------|------|---------|------------|
| `tb_input_folder` | gr.Textbox | Specify input folder path | Colab mode only |
| `cb_include_subdirectory` | gr.Checkbox | Process subdirectories | Colab mode only |
| `cb_save_same_dir` | gr.Checkbox | Save in input file location | Colab mode only |

**Sources:** [app.py:117-130](), [modules/whisper/base_transcription_pipeline.py:217-242]()

---

## BGM Separation Output Management

Background music separation generates two audio files per input: instrumental and vocals tracks.

### Output Organization

```mermaid
graph TD
    AUDIO_IN["Input Audio<br/>File or NumPy Array"]
    
    AUDIO_IN --> SEPARATOR["MusicSeparator.separate()"]
    
    SEPARATOR --> INST_ARRAY["Instrumental NumPy Array<br/>result['instrumental'].T"]
    SEPARATOR --> VOCAL_ARRAY["Vocals NumPy Array<br/>result['vocals'].T"]
    
    INST_ARRAY --> SAVE_CHECK{save_file?}
    VOCAL_ARRAY --> SAVE_CHECK
    
    SAVE_CHECK -->|True| WRITE_FILES["Write to Disk<br/>soundfile.write()"]
    SAVE_CHECK -->|False| RETURN_ARRAYS["Return Arrays Only<br/>No Disk I/O"]
    
    WRITE_FILES --> INST_FILE["output_dir/instrumental/<br/>{name}-instrumental.wav"]
    WRITE_FILES --> VOCAL_FILE["output_dir/vocals/<br/>{name}-vocals.wav"]
    
    INST_FILE --> FILE_PATHS["List[file_paths]"]
    VOCAL_FILE --> FILE_PATHS
    
    RETURN_ARRAYS --> EMPTY_LIST["Empty List"]
```

**Sources:** [modules/uvr/music_separator.py:76-146]()

### File Format and Sample Rate

All BGM separation outputs are saved in WAV format with the original sample rate preserved:

```python
if isinstance(audio, str):
    if is_video(audio):
        audio = load_audio(audio)
        sample_rate = 16000
    else:
        self.audio_info = torchaudio.info(audio)
        sample_rate = self.audio_info.sample_rate
else:
    sample_rate = 16000

# Write files
sf.write(instrumental_output_path, instrumental, sample_rate, format="WAV")
sf.write(vocals_output_path, vocals, sample_rate, format="WAV")
```

**Sources:** [modules/uvr/music_separator.py:100-143]()

### UI Integration

The BGM Separation tab in the UI provides controls and output displays:

| Component | Type | Purpose | Code Reference |
|-----------|------|---------|----------------|
| `files_audio` | gr.Files | Upload audio files | [app.py:273]() |
| `dd_uvr_model_size` | gr.Dropdown | Select UVR model | [app.py:276-277]() |
| `dd_uvr_device` | gr.Dropdown | Select device (CPU/CUDA) | [app.py:274-275]() |
| `nb_uvr_segment_size` | gr.Number | Configure segment size | [app.py:278-279]() |
| `ad_instrumental` | gr.Audio | Play instrumental output | [app.py:285]() |
| `ad_vocals` | gr.Audio | Play vocals output | [app.py:288]() |
| `btn_open_instrumental_folder` | gr.Button | Open instrumental folder | [app.py:286]() |
| `btn_open_vocals_folder` | gr.Button | Open vocals folder | [app.py:289]() |

**Sources:** [app.py:272-304]()

### Batch Processing

The `separate_files` method processes multiple files sequentially and returns only the last file paths for display in the Gradio Audio components:

```python
def separate_files(self, files: List, ...) -> List[str]:
    for file_path in files:
        instrumental, vocals, file_paths = self.separate(...)
    return file_paths  # Returns only last processed file's paths
```

All files are saved to disk when `save_file=True`, but only the most recent pair is displayed in the UI audio players.

**Sources:** [modules/uvr/music_separator.py:148-168]()

---

## Model Storage and Caching

Models are downloaded once and cached locally to avoid repeated downloads. Each model type has a dedicated directory.

### Model Directory Structure

```mermaid
graph TB
    MODELS_ROOT["models/<br/>Root Model Directory"]
    
    MODELS_ROOT --> WHISPER["Whisper/<br/>WHISPER_MODELS_DIR"]
    MODELS_ROOT --> FASTER["faster-whisper/<br/>FASTER_WHISPER_MODELS_DIR"]
    MODELS_ROOT --> INSANE["insanely-fast-whisper/<br/>INSANELY_FAST_WHISPER_MODELS_DIR"]
    MODELS_ROOT --> DIARIZATION["diarization/<br/>DIARIZATION_MODELS_DIR"]
    MODELS_ROOT --> NLLB["nllb/<br/>NLLB_MODELS_DIR"]
    MODELS_ROOT --> UVR_M["uvr/<br/>UVR_MODELS_DIR"]
    
    WHISPER --> W_TINY["tiny.pt"]
    WHISPER --> W_BASE["base.pt"]
    WHISPER --> W_LARGE["large-v2.pt"]
    
    FASTER --> F_TINY["tiny/"]
    FASTER --> F_BASE["base/"]
    FASTER --> F_LARGE["large-v2/"]
    
    DIARIZATION --> D_SEG["segmentation/"]
    DIARIZATION --> D_EMB["embedding/"]
    
    NLLB --> N_3B["nllb-200-3.3B/"]
    NLLB --> N_1B["nllb-200-1.3B/"]
    NLLB --> N_600M["nllb-200-distilled-600M/"]
    
    UVR_M --> U_HQ4["UVR-MDX-NET-Inst_HQ_4.onnx"]
    UVR_M --> U_3["UVR-MDX-NET-Inst_3.onnx"]
```

**Sources:** [app.py:7-9](), [app.py:355-368]()

### Model Directory Configuration

Each model directory can be configured via command-line arguments:

| Argument | Default Path | Purpose |
|----------|-------------|---------|
| `--whisper_model_dir` | `WHISPER_MODELS_DIR` | OpenAI Whisper models |
| `--faster_whisper_model_dir` | `FASTER_WHISPER_MODELS_DIR` | CTranslate2 models |
| `--insanely_fast_whisper_model_dir` | `INSANELY_FAST_WHISPER_MODELS_DIR` | Optimized models |
| `--diarization_model_dir` | `DIARIZATION_MODELS_DIR` | Pyannote models |
| `--nllb_model_dir` | `NLLB_MODELS_DIR` | NLLB translation models |
| `--uvr_model_dir` | `UVR_MODELS_DIR` | UVR separation models |

**Sources:** [app.py:355-367]()

### Automatic Directory Creation

The pipeline ensures model directories exist during initialization:

```python
def __init__(self, model_dir: str = WHISPER_MODELS_DIR, ...):
    self.model_dir = model_dir
    self.output_dir = output_dir
    os.makedirs(self.output_dir, exist_ok=True)
    os.makedirs(self.model_dir, exist_ok=True)
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:33-42]()

### Model Download Behavior

Models are automatically downloaded on first use:
- **Whisper Models**: Downloaded from OpenAI when `model.update_model()` is called
- **Diarization Models**: Require HuggingFace token for first download
- **NLLB Models**: Downloaded from HuggingFace Hub
- **UVR Models**: Downloaded when `MDX` class is instantiated

**Sources:** [modules/uvr/music_separator.py:70-74]()

---

## File Management Operations

The application provides several file management utilities for organizing and accessing outputs.

### Folder Opening

The `open_folder` static method provides a cross-platform way to open output directories:

```mermaid
graph LR
    BTN["📂 Button<br/>btn_openfolder"]
    
    BTN --> CHECK{Directory Exists?}
    
    CHECK -->|Yes| OPEN["os.system('start {path}')<br/>Open in File Explorer"]
    CHECK -->|No| CREATE["os.makedirs()<br/>Create Directory"]
    
    CREATE --> LOG["Logger: Directory Created"]
```

**Implementation**:
```python
@staticmethod
def open_folder(folder_path: str):
    if os.path.exists(folder_path):
        os.system(f"start {folder_path}")
    else:
        os.makedirs(folder_path, exist_ok=True)
        logger.info(f"The directory path {folder_path} has newly created.")
```

**Note**: The current implementation uses `start` command which is Windows-specific. Cross-platform support may require platform detection.

**Sources:** [app.py:324-330]()

### Folder Open Buttons by Tab

Each tab provides dedicated folder open buttons for relevant outputs:

| Tab | Button Action | Target Directory |
|-----|--------------|------------------|
| File | `btn_openfolder` | `outputs/` |
| Youtube | `btn_openfolder` | `outputs/` |
| Mic | `btn_openfolder` | `outputs/` |
| T2T Translation (DeepL) | `btn_openfolder` | `outputs/translations/` |
| T2T Translation (NLLB) | `btn_openfolder` | `outputs/translations/` |
| BGM Separation (Instrumental) | `btn_open_instrumental_folder` | `outputs/UVR/instrumental/` |
| BGM Separation (Vocals) | `btn_open_vocals_folder` | `outputs/UVR/vocals/` |

**Sources:** [app.py:146](), [app.py:174](), [app.py:195](), [app.py:231-234](), [app.py:267-270](), [app.py:295-304]()

### File Reading for Display

After generating subtitle files, the application reads the content for display in the UI:

```python
files_info[file_name] = {
    "subtitle": read_file(file_path), 
    "time_for_task": time_for_task, 
    "path": file_path
}
```

The `read_file` utility function from `files_manager` reads UTF-8 encoded text files:

```python
def read_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        subtitle_content = f.read()
    return subtitle_content
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:302](), [modules/utils/files_manager.py:100-103]()

### Temporary File Cleanup

Gradio automatically manages temporary file cleanup based on the cache configuration:

```python
self.app = gr.Blocks(
    css=CSS, 
    theme=self.args.theme, 
    delete_cache=(3600, 86400)  # Check every 1 hour, delete if older than 1 day
)
```

This configuration:
- Checks for cached files every 3600 seconds (1 hour)
- Deletes files older than 86400 seconds (1 day)

**Sources:** [app.py:28]()

### Media File Discovery

The `get_media_files` function from `files_manager` recursively discovers audio/video files:

```python
def get_media_files(folder_path, include_sub_directory=False):
    media_extensions = ['*' + extension for extension in MEDIA_EXTENSION]
    
    if include_sub_directory:
        for root, _, files in os.walk(folder_path):
            for extension in media_extensions:
                media_files.extend(...)
    else:
        for extension in media_extensions:
            media_files.extend(...)
```

Supported extensions include:
- **Audio**: `.mp3`, `.wav`, `.wma`, `.aac`, `.flac`, `.ogg`, `.m4a`, `.aiff`, `.alac`, `.opus`, `.webm`, `.ac3`, `.amr`, `.au`, `.mid`, `.midi`, `.mka`
- **Video**: `.mp4`, `.mkv`, `.flv`, `.avi`, `.mov`, `.wmv`, `.webm`, `.m4v`, `.mpeg`, `.mpg`, `.3gp`, `.f4v`, `.ogv`, `.vob`, `.mts`, `.m2ts`, `.divx`, `.mxf`, `.rm`, `.rmvb`, `.ts`

**Sources:** [modules/utils/files_manager.py:8-14](), [modules/utils/files_manager.py:63-82]()

---

## Output Format Specifications

### Segment Data Structure

All transcription outputs are based on the `Segment` data class:

```mermaid
classDiagram
    class Segment {
        +Optional[int] id
        +Optional[int] seek
        +Optional[str] text
        +Optional[float] start
        +Optional[float] end
        +Optional[List[int]] tokens
        +Optional[float] temperature
        +Optional[float] avg_logprob
        +Optional[float] compression_ratio
        +Optional[float] no_speech_prob
        +Optional[List[Word]] words
        +from_faster_whisper() Segment
    }
    
    class Word {
        +Optional[float] start
        +Optional[float] end
        +Optional[str] word
        +Optional[float] probability
    }
    
    Segment "1" *-- "0..*" Word : contains
```

The `Segment` class inherits from Pydantic's `BaseModel` and includes:
- **Timing Information**: `start` and `end` timestamps in seconds
- **Transcription**: `text` field containing the transcribed content
- **Metadata**: Log probabilities, temperature, compression ratio
- **Word-Level Data**: Optional list of `Word` objects when word timestamps are enabled

**Sources:** [modules/whisper/data_classes.py:21-62](), [modules/whisper/data_classes.py:64-68]()

### Format Conversion Flow

```mermaid
graph TD
    SEGMENTS["List[Segment]<br/>Pipeline Output"]
    
    SEGMENTS --> GEN["generate_file()<br/>subtitle_manager"]
    
    GEN --> FORMAT_CHECK{output_format}
    
    FORMAT_CHECK -->|"SRT"| SRT_CONV["SRT Converter<br/>Sequential numbering<br/>HH:MM:SS,mmm format"]
    FORMAT_CHECK -->|"WebVTT"| VTT_CONV["WebVTT Converter<br/>WEBVTT header<br/>HH:MM:SS.mmm format"]
    FORMAT_CHECK -->|"txt"| TXT_CONV["Text Converter<br/>Plain text only<br/>Timestamps optional"]
    FORMAT_CHECK -->|"LRC"| LRC_CONV["LRC Converter<br/>Lyrics format<br/>[mm:ss.xx] notation"]
    
    SRT_CONV --> FILE_WRITE["Write to Disk<br/>{name}.srt"]
    VTT_CONV --> FILE_WRITE_VTT["Write to Disk<br/>{name}.vtt"]
    TXT_CONV --> FILE_WRITE_TXT["Write to Disk<br/>{name}.txt"]
    LRC_CONV --> FILE_WRITE_LRC["Write to Disk<br/>{name}.lrc"]
    
    FILE_WRITE --> RETURN["Return file_path"]
    FILE_WRITE_VTT --> RETURN
    FILE_WRITE_TXT --> RETURN
    FILE_WRITE_LRC --> RETURN
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:285-301]()

### Writer Options

The `writer_options` dictionary controls format-specific features:

```python
writer_options = {
    "highlight_words": True if params.whisper.word_timestamps else False
}
```

The `highlight_words` option enables:
- **SRT/WebVTT**: Word-level timing in `<word>` tags
- **LRC**: Enhanced syllable-level timing
- **TXT**: No effect (plain text format)

This option is only effective when `word_timestamps=True` in the Whisper parameters.

**Sources:** [modules/whisper/base_transcription_pipeline.py:260-262](), [modules/whisper/base_transcription_pipeline.py:352-354](), [modules/whisper/base_transcription_pipeline.py:414-415]()

---

## Parameter Caching

The application caches user-selected parameters to persist settings across sessions.

### Cache Storage

Parameters are saved to `default_parameters.yaml` using the `cache_parameters` method:

```mermaid
graph LR
    PARAMS["TranscriptionPipelineParams<br/>Current Settings"]
    
    PARAMS --> CACHE_METHOD["cache_parameters()<br/>Static Method"]
    
    CACHE_METHOD --> LOAD["load_yaml()<br/>Read Existing Config"]
    LOAD --> MERGE["Merge Parameters<br/>Update Changed Values"]
    MERGE --> VALIDATE["Validate & Transform<br/>Special Value Handling"]
    
    VALIDATE --> SAVE["save_yaml()<br/>Write to Disk"]
    SAVE --> YAML_FILE["default_parameters.yaml"]
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:579-607]()

### Cached Parameter Categories

| Category | Parameters Cached | Purpose |
|----------|------------------|---------|
| Whisper | Model size, language, beam size, etc. | Core transcription settings |
| VAD | Threshold, min speech duration, etc. | Voice activity detection |
| Diarization | Device, HF token, offload settings | Speaker identification |
| BGM Separation | Model size, segment size, device | Background music removal |
| File Format | `file_format`, `add_timestamp` | Output format preferences |
| Translation | Source/target languages, API keys | Translation settings |

**Sources:** [modules/whisper/base_transcription_pipeline.py:580-607]()

### Special Value Handling

The caching system handles Gradio-specific values and special cases:

```python
# Convert automatic detection
if cached_yaml["whisper"].get("lang", None) is None:
    cached_yaml["whisper"]["lang"] = AUTOMATIC_DETECTION.unwrap()
else:
    language_dict = whisper.tokenizer.LANGUAGES
    cached_yaml["whisper"]["lang"] = language_dict[cached_yaml["whisper"]["lang"]]

# Handle infinite max_speech_duration
if cached_yaml["vad"].get("max_speech_duration_s", float('inf')) == float('inf'):
    cached_yaml["vad"]["max_speech_duration_s"] = GRADIO_NONE_NUMBER_MAX

# Convert suppress_tokens list to string
supress_token = cached_yaml["whisper"].get("suppress_tokens", None)
if supress_token and isinstance(supress_token, list):
    cached_yaml["whisper"]["suppress_tokens"] = str(supress_token)
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:593-604]()

### Cache Trigger Points

Parameters are cached after every successful transcription:

```python
def run(self, ...):
    # ... processing ...
    
    self.cache_parameters(
        params=params,
        file_format=file_format,
        add_timestamp=add_timestamp
    )
```

This ensures user preferences are preserved even if the application crashes during subsequent operations.

**Sources:** [modules/whisper/base_transcription_pipeline.py:202-206]()

---

# Page: Backend API

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [backend/tests/test_backend_bgm_separation.py](backend/tests/test_backend_bgm_separation.py)
- [modules/utils/files_manager.py](modules/utils/files_manager.py)
- [modules/uvr/music_separator.py](modules/uvr/music_separator.py)
- [tests/test_config.py](tests/test_config.py)

</details>



The Backend API component of Whisper-WebUI provides RESTful endpoints that expose the core transcription, voice activity detection, and background music separation features as HTTP services. This enables headless operation and integration with other systems without requiring the Gradio web interface. For information about the web interface itself, see [Gradio Web Interface](#2.1).

## Architecture Overview

The Backend API is built using FastAPI, a modern, high-performance web framework for building APIs with Python. It implements a microservice architecture that separates concerns into distinct routers while sharing resources through dependency injection.

```mermaid
graph TD
    subgraph "Backend System"
        Main["main.py FastAPI Application"]
        
        subgraph "API Routers"
            TR["transcription_router"]
            VR["vad_router"]
            BR["bgm_separation_router"]
            TaskR["task_router"]
        end
        
        subgraph "Core Processing"
            Pipeline["Transcription Pipeline"]
            VAD["SileroVAD"]
            BGM["MusicSeparator"]
        end
        
        subgraph "Task Management"
            DB["SQLite Database"]
            Cache["Cache Directory"]
            TaskModel["Task Models"]
        end
        
        Main --> TR
        Main --> VR
        Main --> BR
        Main --> TaskR
        
        TR --> Pipeline
        VR --> VAD
        BR --> BGM
        
        TR --> TaskModel
        VR --> TaskModel
        BR --> TaskModel
        TaskR --> TaskModel
        
        TaskModel --> DB
        TaskModel -.-> Cache
    end
    
    Client["API Client"] --> Main
```

The system initializes resources during startup through FastAPI's lifespan management, which ensures proper resource allocation and cleanup.

Sources: [backend/main.py:1-92]()

## Server Lifecycle Management

The Backend API implements proper lifecycle management using FastAPI's `lifespan` context manager. This ensures that resources are properly initialized during startup and released during shutdown.

```mermaid
sequenceDiagram
    participant S as "Server"
    participant DB as "Database"
    participant P as "Pipeline"
    participant V as "VAD Model"
    participant B as "BGM Separator"
    participant C as "Cache Cleaner"
    
    Note over S: Server Start
    S->>DB: init_db()
    S->>P: get_pipeline()
    S->>V: get_vad_model()
    S->>B: get_bgm_separation_inferencer()
    S->>C: Start cache_thread
    
    Note over S,C: Server Running
    
    Note over S: Server Shutdown
    S->>P: Release
    S->>V: Release
    S->>B: Release
    C->>C: Thread terminates
```

During startup, the server:
1. Loads configuration from YAML files
2. Initializes the database
3. Prepares inference models
4. Starts background thread for cache cleanup

During shutdown, models are properly released to free VRAM.

Sources: [backend/main.py:34-56]()

## API Endpoints

The Backend API exposes several groups of endpoints:

### Transcription Endpoints

Endpoints for transcribing audio files with various processing options.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/transcribe` | POST | Transcribe an audio file |
| `/transcribe/youtube` | POST | Transcribe a YouTube video |
| `/transcribe/status/{task_id}` | GET | Get status of a transcription task |
| `/transcribe/result/{task_id}` | GET | Get result of a completed transcription |

### Voice Activity Detection Endpoints

Endpoints for processing audio files with VAD to identify speech segments.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/vad/process` | POST | Process an audio file with VAD |
| `/vad/status/{task_id}` | GET | Get status of a VAD processing task |
| `/vad/result/{task_id}` | GET | Get result of a completed VAD processing |

### BGM Separation Endpoints

Endpoints for separating vocals from background music in audio files.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/bgm-separation/process` | POST | Separate vocals from BGM |
| `/bgm-separation/status/{task_id}` | GET | Get status of a BGM separation task |
| `/bgm-separation/result/{task_id}` | GET | Get result of a completed BGM separation |

### Task Management Endpoints

Endpoints for managing long-running tasks.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tasks` | GET | List all tasks |
| `/tasks/{task_id}` | GET | Get details of a specific task |
| `/tasks/{task_id}/cancel` | POST | Cancel a running task |

Sources: [backend/main.py:80-83]()

## Task Management System

The Backend API implements an asynchronous task management system that allows long-running operations to be executed in the background, with clients checking status and retrieving results later.

```mermaid
flowchart TD
    Client["Client"] -->|"POST /endpoint"| API["API Router"]
    API -->|"Create Task"| DB[(Database)]
    API -->|"Return task_id"| Client
    
    API -->|"Process in background"| Worker["Task Processor"]
    Worker -->|"Update status"| DB
    Worker -->|"Save outputs"| Cache[("Cache Directory")]
    
    Client -->|"GET /status/{task_id}"| API
    API -->|"Fetch status"| DB
    API -->|"Return status"| Client
    
    Client -->|"GET /result/{task_id}"| API
    API -->|"Fetch result metadata"| DB
    API -->|"Fetch result files"| Cache
    API -->|"Return complete result"| Client
```

Tasks go through several states:
- PENDING: Task has been created but not yet started
- RUNNING: Task is currently being processed
- COMPLETED: Task has successfully completed
- FAILED: Task encountered an error during processing
- CANCELED: Task was canceled by the user

The system uses SQLite for task metadata storage and a file-based cache for storing output files.

## Cache Management

The backend includes a cache management system that automatically cleans up old files to prevent disk space issues. A background thread periodically scans the cache directory and removes files older than the configured TTL (Time-To-Live).

```mermaid
sequenceDiagram
    participant M as "main.py"
    participant C as "Cache Cleaner Thread"
    participant F as "File System"
    
    M->>C: Start thread(ttl, frequency)
    loop Every 'frequency' seconds
        C->>F: Find files older than 'ttl'
        F-->>C: Old files list
        C->>F: Delete old files
        C->>C: Sleep for 'frequency' seconds
    end
```

The cache TTL and cleanup frequency are configurable in the server configuration file.

Sources: [backend/main.py:21-31](), [backend/common/cache_manager.py]()

## Configuration Options

The Backend API is configured through YAML files and environment variables.

### Main Configuration File

Located at `configs/server_config.yaml`, this file contains settings for:
- Whisper model configuration (model size, compute type)
- VAD parameters
- BGM separation parameters
- Cache TTL and cleanup frequency

### Environment Variables

The backend also uses environment variables for sensitive configuration such as database connection strings. These can be set in a `.env` file located in the `configs` directory.

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_URL` | SQLite database URL | `sqlite:///backend/db/tasks.db` |
| `TEST_ENV` | Set to "true" when running tests | `false` |

Sources: [backend/common/config_loader.py:1-25]()

## Deployment Options

The Backend API can be deployed in several ways:

### Direct Deployment

Run the main.py file directly:

```bash
cd backend
python main.py
```

### Docker Deployment

The Backend API is included in the Whisper-WebUI Docker container, so you can deploy it using Docker:

```bash
docker compose build
docker compose up
```

### Accessing the API

Once deployed, you can access:
- API documentation: `http://localhost:8000/docs`
- ReDoc alternative documentation: `http://localhost:8000/redoc`
- API endpoints: `http://localhost:8000/{endpoint}`

Sources: [Dockerfile:1-35](), [backend/main.py:85-92]()

## CORS Support

The API includes CORS middleware that allows cross-origin requests, making it easier to integrate with web applications hosted on different domains.

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "OPTIONS"],  # Disable DELETE
    allow_headers=["*"],
)
```

Sources: [backend/main.py:73-79]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/utils/constants.py](modules/utils/constants.py)
- [modules/whisper/base_transcription_pipeline.py](modules/whisper/base_transcription_pipeline.py)
- [modules/whisper/data_classes.py](modules/whisper/data_classes.py)
- [tests/test_bgm_separation.py](tests/test_bgm_separation.py)
- [tests/test_diarization.py](tests/test_diarization.py)
- [tests/test_transcription.py](tests/test_transcription.py)
- [tests/test_vad.py](tests/test_vad.py)

</details>



This page documents the testing infrastructure for Whisper-WebUI, focusing on the pytest-based test suite for the core transcription pipeline and audio processing modules. It covers test organization, parameterization, GPU-dependent test skipping, and accuracy validation using Word Error Rate (WER).

## Overview

The Whisper-WebUI testing framework is built on `pytest` and targets the main application logic, especially the transcription pipeline and its modular components. Tests are designed to be reproducible, parameterized across all supported Whisper implementations, and to validate both functional correctness and transcription accuracy.

### Testing System and Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Test System"
        T1["tests/test_transcription.py"]
        T2["tests/test_vad.py"]
        T3["tests/test_bgm_separation.py"]
        T4["tests/test_diarization.py"]
    end
    subgraph "Core Pipeline Entities"
        P1["modules/whisper/base_transcription_pipeline.py:BaseTranscriptionPipeline"]
        P2["modules/whisper/data_classes.py:TranscriptionPipelineParams"]
        P3["modules/whisper/whisper_factory.py:WhisperFactory"]
    end
    T1 -- "calls" --> P3
    T1 -- "uses" --> P2
    T1 -- "tests" --> P1
    T2 -- "calls" --> T1
    T3 -- "calls" --> T1
    T4 -- "calls" --> T1
```
Sources: [tests/test_transcription.py](), [tests/test_vad.py](), [tests/test_bgm_separation.py](), [tests/test_diarization.py](), [modules/whisper/base_transcription_pipeline.py](), [modules/whisper/data_classes.py](), [modules/whisper/whisper_factory.py]()


## Main Application Test Suite

The main application tests are located in the `tests/` directory and focus on the transcription pipeline and its modular audio processing features. All tests use `pytest` and are designed to be run both locally and in CI.

### Test File and Function Structure

```mermaid
classDiagram
    class "tests/test_transcription.py" {
        +run_asr_pipeline()
        +test_transcribe()
    }
    class "tests/test_vad.py" {
        +test_vad_pipeline()
        +test_vad()
    }
    class "tests/test_bgm_separation.py" {
        +test_bgm_separation_pipeline()
        +test_bgm_separation_with_vad_pipeline()
    }
    class "tests/test_diarization.py" {
        +test_diarization_pipeline()
    }
    "tests/test_vad.py" --> "tests/test_transcription.py" : uses run_asr_pipeline
    "tests/test_bgm_separation.py" --> "tests/test_transcription.py" : uses run_asr_pipeline
    "tests/test_diarization.py" --> "tests/test_transcription.py" : uses run_asr_pipeline
```
Sources: [tests/test_transcription.py](), [tests/test_vad.py](), [tests/test_bgm_separation.py](), [tests/test_diarization.py]()

#### Key Test Functions

| File | Function | Purpose |
|------|----------|---------|
| `test_transcription.py` | `run_asr_pipeline` | Orchestrates a full transcription pipeline test with configurable VAD, BGM, and diarization |
| `test_transcription.py` | `test_transcribe` | Parametrized test for all Whisper implementations |
| `test_vad.py` | `test_vad_pipeline` | Tests pipeline with VAD enabled |
| `test_vad.py` | `test_vad` | Directly tests SileroVAD model |
| `test_bgm_separation.py` | `test_bgm_separation_pipeline` | Tests pipeline with BGM separation enabled |
| `test_bgm_separation.py` | `test_bgm_separation_with_vad_pipeline` | Tests pipeline with both BGM and VAD enabled |
| `test_diarization.py` | `test_diarization_pipeline` | Tests pipeline with diarization enabled |

Sources: [tests/test_transcription.py:13-101](), [tests/test_vad.py:12-58](), [tests/test_bgm_separation.py:17-52](), [tests/test_diarization.py:16-30]()


### Transcription Test Pipeline: Code-to-Function Flow

The central orchestrator for transcription tests is `run_asr_pipeline` in `test_transcription.py`. This function configures the pipeline, runs transcription on file, YouTube, and microphone inputs, and validates output accuracy.

```mermaid
flowchart TD
    subgraph "run_asr_pipeline Execution"
        A["run_asr_pipeline()"] --> B["WhisperFactory.create_whisper_inference()"]
        B --> C["TranscriptionPipelineParams (data class)"]
        C --> D["transcribe_file()"]
        D --> E["read_file()"]
        E --> F["calculate_wer()"]
        F --> G["assert WER < 0.1"]
        D --> H["transcribe_youtube()"]
        H --> I["assert output exists"]
        D --> J["transcribe_mic()"]
        J --> K["assert WER < 0.1"]
    end
```
Sources: [tests/test_transcription.py:13-84](), [modules/whisper/base_transcription_pipeline.py:216-449](), [modules/whisper/data_classes.py:580-630]()

Each test validates transcription accuracy by computing the Word Error Rate (WER) between the expected and actual output, asserting that WER is below 0.1 (10%).


## Test Parameterization and GPU Skipping

All major test functions are parameterized to run across all supported Whisper implementations (`whisper`, `faster-whisper`, `insanely-fast-whisper`). Tests that require GPU resources are automatically skipped if CUDA is not available.

```mermaid
flowchart TD
    subgraph "Test Parameterization"
        A["@pytest.mark.parametrize"] --> B["test_transcribe()"]
        A --> C["test_vad_pipeline()"]
        A --> D["test_bgm_separation_pipeline()"]
        A --> E["test_diarization_pipeline()"]
        F["@pytest.mark.skipif(not is_cuda_available())"] --> D
        F --> E
    end
```
Sources: [tests/test_transcription.py:87-101](), [tests/test_vad.py:12-27](), [tests/test_bgm_separation.py:17-53](), [tests/test_diarization.py:16-31]()


## Test Data and Accuracy Validation

The test suite uses a consistent set of test data and validates output using Word Error Rate (WER).

| Test Data Symbol | Description |
|------------------|-------------|
| `TEST_FILE_PATH` | Path to the test audio file (e.g., JFK speech) |
| `TEST_ANSWER` | Expected transcription text |
| `TEST_WHISPER_MODEL` | Whisper model used for testing (e.g., "tiny") |

WER is calculated and asserted to be below 0.1 for all main transcription tests.

```python
def calculate_wer(answer, prediction):
    return jiwer.wer(answer, prediction)
```
Sources: [tests/test_transcription.py:62-84]()


## Running and Extending Tests

### Running Tests Locally

To run all tests:

```bash
python -m pytest -rs tests
```

To run a specific test file or function:

```bash
python -m pytest -rs tests/test_transcription.py
python -m pytest -rs tests/test_vad.py::test_vad
```
Sources: [tests/test_transcription.py](), [tests/test_vad.py]()

### Extending the Test Suite

- Add new test files or functions in `tests/`
- Use `run_asr_pipeline` for end-to-end pipeline tests
- Parameterize tests for all Whisper implementations
- Use `@pytest.mark.skipif` for GPU-dependent tests

Tests should validate both functional correctness and transcription accuracy.


## Test Data Management

The testing framework uses a consistent set of test data across different test components:

| Test Data | Description |
| --- | --- |
| `TEST_FILE_PATH` | Path to the test audio file (JFK speech) |
| `TEST_ANSWER` | Expected transcription text |
| `TEST_WHISPER_MODEL` | Whisper model used for testing (typically "tiny") |
| `TEST_PIPELINE_PARAMS` | Default pipeline parameters for testing |

Test data files are downloaded automatically if they don't exist, making the tests self-contained and reproducible.

Sources: [tests/test_transcription.py:19-21](), [backend/tests/test_backend_config.py:17-28]()

## Running Tests Locally

To run tests locally:

1. **Main Application Tests**:
   ```bash
   python -m pytest -rs tests
   ```

2. **Backend API Tests**:
   ```bash
   python -m pytest -rs backend/tests
   ```

Individual test files or test functions can also be run for more targeted testing:

```bash
# Run a specific test file
python -m pytest -rs tests/test_transcription.py

# Run a specific test function
python -m pytest -rs tests/test_vad.py::test_vad
```

Sources: [.github/workflows/ci.yml:42](), [.github/workflows/ci.yml:71]()

## Extending the Test Framework

When adding new features to the Whisper-WebUI project, extend the testing framework by:

1. Adding new test files or test functions in the appropriate directory
2. Leveraging existing test utilities like `run_asr_pipeline` when possible
3. Following the parametrized testing pattern to test multiple configurations
4. Using GPU-specific test skipping for tests that require GPU resources

Tests should validate both the functionality and accuracy of new features, ensuring they integrate well with the existing system.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [modules/whisper/insanely_fast_whisper_inference.py](modules/whisper/insanely_fast_whisper_inference.py)
- [modules/whisper/whisper_Inference.py](modules/whisper/whisper_Inference.py)
- [modules/whisper/whisper_factory.py](modules/whisper/whisper_factory.py)
- [requirements.txt](requirements.txt)

</details>



This guide provides comprehensive information for developers who want to contribute to or extend the Whisper-WebUI project. It covers development environment setup, project structure, modification guidelines, testing procedures, and contribution workflow.

For user installation and usage instructions, please refer to the [Overview](#1) and [Installation Options](#1.1) pages.

## Setting Up Development Environment

### Prerequisites

Before beginning development, ensure you have the following installed:

- Git
- Python (3.10 - 3.12)
- FFmpeg
- CUDA Toolkit (for GPU acceleration, optional)

### Local Development Setup

1. Clone the repository:
```bash
git clone https://github.com/jhj0517/Whisper-WebUI.git
cd Whisper-WebUI
```

2. Configure your environment based on your hardware:
   - Review `requirements.txt` and modify the `--extra-index-url` line to match your device
   - Default is for Nvidia GPUs with CUDA 12.4
   - For Intel GPUs, use the Intel URL
   - For different CUDA versions, select the appropriate URL

3. Set up a virtual environment:
```bash
# For Windows
python -m venv venv
venv\Scripts\activate

# For macOS/Linux
python -m venv venv
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run the application:
```bash
python app.py
```

### Docker Development Setup

For development with Docker:

1. Build the Docker image:
```bash
docker compose build
```

2. Run the container:
```bash
docker compose up
```

This provides a consistent development environment with all dependencies pre-configured.

Sources: [README.md:41-73](), [requirements.txt:1-25](), [Dockerfile:1-35]()

## Project Architecture

The Whisper-WebUI project is organized into several key components with clearly defined interfaces to facilitate extension and customization.

```mermaid
graph TD
    subgraph "Project Architecture"
        App["App Class
        (Main Orchestrator)"]
        
        App --> WF["WhisperFactory"]
        App --> TVad["VAD Service"]
        App --> TBgm["BGM Separation"]
        App --> TDiar["Diarization Service"]
        App --> TTrans["Translation Services"]
        
        WF --> TP["Transcription Pipeline"]
        
        TP --> |"implements"| W1["Whisper"]
        TP --> |"implements"| W2["Faster Whisper"]
        TP --> |"implements"| W3["Insanely Fast Whisper"]
        
        TTrans --> |"implements"| NLLB["NLLB Model"]
        TTrans --> |"implements"| DeepL["DeepL API"]
        
        App --> UI["Gradio Web Interface"]
    end
```

### Core Components

Each component in the system is designed to be modular and extensible, with clear interfaces for integration:

| Component | Description | Extension Point |
|-----------|-------------|----------------|
| App Class | Central orchestrator | Command-line arguments |
| Whisper Factory | Creates transcription implementations | Adding new Whisper variants |
| Transcription Pipeline | Base class for transcription | Implementing custom pipelines |
| VAD Service | Detects speech segments | Custom VAD implementation |
| BGM Separator | Removes background music | Custom separation algorithms |
| Diarizer | Identifies speakers | Custom diarization approaches |
| Translation | Translates text | New translation services |
| Gradio UI | Web interface | UI customization |

Sources: [README.md:11-35]()

## Development Workflow

Follow this workflow when contributing to the project:

```mermaid
flowchart TD
    Clone["Clone Repository"] --> Branch["Create Feature Branch"]
    Branch --> Modify["Make Code Changes"]
    Modify --> Test["Run Tests"]
    Test -->|"Tests Pass"| PR["Create Pull Request"]
    Test -->|"Tests Fail"| Modify
    PR --> CI["Continuous Integration"]
    CI -->|"CI Passes"| Review["Code Review"]
    CI -->|"CI Fails"| Modify
    Review -->|"Approved"| Merge["Merge to Main"]
    Review -->|"Changes Requested"| Modify
```

### Making Changes

1. Create a new branch for your feature or fix:
```bash
git checkout -b feature/your-feature-name
```

2. Implement your changes following the project's architecture

3. Test your changes locally

4. Commit with descriptive messages:
```bash
git commit -m "Add feature: description of changes"
```

5. Push your branch and create a pull request

Sources: [.github/workflows/ci.yml:1-102]()

## Testing Framework

The project uses pytest for testing across multiple Python versions and configurations.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        RunTests["pytest"] --> MainTests["Main Application Tests"]
        RunTests --> BackendTests["Backend API Tests"]
        RunTests --> ShellTests["Shell Script Tests"]
        
        MainTests --> TranscriptionTests["Transcription Tests"]
        MainTests --> AudioProcessingTests["Audio Processing Tests"]
        MainTests --> TranslationTests["Translation Tests"]
        
        BackendTests --> APIEndpointTests["API Endpoint Tests"]
        BackendTests --> TaskManagementTests["Task Management Tests"]
        
        CI["Continuous Integration"]
        CI --> |"Runs"| MatrixTest["Test Matrix"]
        MatrixTest --> Python310["Python 3.10"]
        MatrixTest --> Python311["Python 3.11"] 
        MatrixTest --> Python312["Python 3.12"]
    end
```

### Running Tests

To run all tests:
```bash
python -m pytest tests
```

For backend API tests:
```bash
python -m pytest backend/tests
```

### Adding New Tests

When implementing new features:
1. Create corresponding test files
2. Cover both successful execution and edge cases
3. Mock external dependencies when appropriate
4. Test across multiple Python versions if possible

Sources: [.github/workflows/ci.yml:15-71]()

## Extending Core Components

The system is designed to be extended through clear inheritance and interface patterns.

### Adding a New Whisper Implementation

```mermaid
classDiagram
    class BaseTranscriptionPipeline {
        <<abstract>>
        +transcribe()
        +update_model()
        +run()
        +transcribe_file()
        +transcribe_youtube()
        +transcribe_mic()
        +offload()
    }
    
    class WhisperInference {
        +transcribe()
        +update_model()
    }
    
    class FasterWhisperInference {
        +transcribe()
        +update_model()
    }
    
    class InsanelyFastWhisperInference {
        +transcribe()
        +update_model()
    }
    
    class YourCustomImplementation {
        +transcribe()
        +update_model()
    }
    
    BaseTranscriptionPipeline <|-- WhisperInference
    BaseTranscriptionPipeline <|-- FasterWhisperInference
    BaseTranscriptionPipeline <|-- InsanelyFastWhisperInference
    BaseTranscriptionPipeline <|-- YourCustomImplementation
    
    class WhisperFactory {
        +create_whisper_inference()
    }
    
    WhisperFactory ..> WhisperInference : creates
    WhisperFactory ..> FasterWhisperInference : creates
    WhisperFactory ..> InsanelyFastWhisperInference : creates
    WhisperFactory ..> YourCustomImplementation : creates
```

To add a new Whisper implementation:
1. Create a new class that inherits from `BaseTranscriptionPipeline`
2. Implement required methods: `transcribe()`, `update_model()`, etc.
3. Update the `WhisperFactory` class to recognize and create your implementation

### Adding a New Translation Service

```mermaid
classDiagram
    class TranslationBase {
        <<abstract>>
        +translate()
        +update_model()
    }
    
    class NLLBInference {
        +translate()
        +update_model()
    }
    
    class DeepLAPI {
        +translate_deepl()
    }
    
    class YourTranslationService {
        +translate()
        +update_model()
    }
    
    TranslationBase <|-- NLLBInference
    TranslationBase <|-- YourTranslationService
```

To add a new translation service:
1. Create a class that implements the translation interface
2. Implement required methods
3. Integrate it into the App class

Sources: [README.md:11-31]()

## Code Style and Standards

Follow these guidelines when contributing code:

- Adhere to PEP 8 style guidelines
- Use descriptive variable and function names
- Include docstrings for all functions and classes
- Write meaningful commit messages
- Add appropriate tests for new features
- Update documentation for user-facing changes

## Documentation

When adding features or making significant changes:

1. Update relevant documentation
2. Add docstrings to new functions and classes
3. Consider adding a new wiki page for major features
4. Update the README.md if necessary

## Building with Docker

Docker provides a consistent environment for development and deployment:

### Development Build

```bash
docker compose build
docker compose up
```

### Production Build

```bash
docker build -t whisper-webui:latest .
docker run -p 7860:7860 whisper-webui:latest
```

Docker configurations map volumes for persistent storage of models and outputs:
- `/Whisper-WebUI/models`: Stores model files
- `/Whisper-WebUI/outputs`: Stores generated outputs

Sources: [Dockerfile:1-35](), [.dockerignore:1-11]()

## Troubleshooting Common Issues

### GPU/CUDA Issues

- Ensure compatible CUDA versions between PyTorch and your GPU drivers
- Modify the `--extra-index-url` in requirements.txt to match your CUDA version
- For CPU-only usage, use the appropriate URL in requirements.txt

### Memory Usage

Each Whisper implementation has different memory requirements:

| Implementation | Precision | Beam Size | Max GPU Memory | Max CPU Memory |
|----------------|-----------|-----------|---------------|----------------|
| openai/whisper | fp16 | 5 | 11325MB | 9439MB |
| faster-whisper | fp16 | 5 | 4755MB | 3244MB |

Consider using faster-whisper for better memory efficiency.

### Model Loading Errors

- Check that model files are in the correct directory structure
- For custom models, place them in `models/Whisper/` corresponding to the implementation
- For Hugging Face models, use the repository ID in the UI dropdown

Sources: [README.md:102-118]()

## License and Contribution Terms

Whisper-WebUI is licensed under the Apache License 2.0. By contributing to the project, you agree that your contributions will be licensed under the same terms.

Sources: [LICENSE:1-202]()

---

The development guide presented above provides a comprehensive overview for contributors to the Whisper-WebUI project. By following these guidelines, developers can effectively extend and improve the system while maintaining its architecture and quality standards.
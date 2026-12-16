<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- pyproject.toml
- requirements.txt

</details>



This page provides a practical guide for setting up and running **MOSS-TTS-Nano** locally. MOSS-TTS-Nano is designed for high-efficiency, multilingual speech generation with a small footprint (0.1B parameters), making it suitable for both GPU and CPU-only environments [README.md:29-30]().

The project offers three primary ways to interact with the model:
1.  **CLI**: A packaged command-line interface for quick generation and serving.
2.  **Web UI**: A FastAPI-based browser interface for interactive testing.
3.  **Python Script**: Direct inference via `infer.py` for integration or custom experimentation.

## Installation & Dependencies

MOSS-TTS-Nano requires **Python 3.10+** [pyproject.toml:10](). The environment setup involves installing core deep learning libraries (`torch`, `transformers`) and specialized text processing tools.

### Core Installation Steps
The recommended approach is to install the repository in editable mode. This registers the `moss-tts-nano` command to your shell [README.md:96-98]().

```bash
git clone https://github.com/OpenMOSS/MOSS-TTS-Nano.git
cd MOSS-TTS-Nano
pip install -r requirements.txt
pip install -e .
```

### Key Dependencies
*   **Torch & Torchaudio (v2.7.0)**: Core tensor operations and audio I/O [pyproject.toml:19-20]().
*   **Transformers (v4.57.1)**: Used to load the LLM backbone via `AutoModelForCausalLM` [pyproject.toml:21]().
*   **WeTextProcessing**: Handles complex text normalization (e.g., numbers, dates) [requirements.txt:10]().
*   **FastAPI & Uvicorn**: Powers the web server and REST API [pyproject.toml:16,22]().
*   **ONNX Runtime**: Required for the high-efficiency CPU backend [pyproject.toml:23]().

For a detailed breakdown of environment configuration and manual dependency resolution (e.g., `pynini`), see **[Installation & Dependencies](#2.1)**.

**Sources:** [README.md:101-120](), [pyproject.toml:14-23](), [requirements.txt:1-11]()

---

## Model Weight Acquisition

MOSS-TTS-Nano utilizes two distinct model components that are automatically downloaded from Hugging Face by default:

| Component | Default Path (Hugging Face) | Role |
| :--- | :--- | :--- |
| **LLM Backbone** | `OpenMOSS-Team/MOSS-TTS-Nano` | Predicts audio tokens from text and prompt [moss_tts_nano/defaults.py:10]() |
| **Audio Tokenizer** | `OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano` | Encodes/Decodes raw audio into discrete tokens [moss_tts_nano/defaults.py:11]() |

These paths are defined as constants in the codebase and can be overridden via CLI flags or script arguments [moss_tts_nano/defaults.py:10-11]().

**Sources:** [moss_tts_nano/defaults.py:6-11](), [README.md:99]()

---

## Quick Start: Running Inference

### CLI Usage
The `moss-tts-nano` command is the entry point for most users. It provides two sub-commands: `generate` for one-off synthesis and `serve` for launching the API/Web UI [pyproject.toml:31-32]().

**Example: Voice Cloning via CLI**
```bash
moss-tts-nano generate \
  --prompt-speech assets/audio/zh_1.wav \
  --text "Hello, this is a test of MOSS-TTS-Nano."
```
For a full reference of flags like `--device`, `--dtype`, and `--mode`, see **[CLI Usage (moss-tts-nano)](#2.2)**.

### Web Interface
To launch the interactive browser-based demo, run:
```bash
python app.py
```
This starts a server at `http://127.0.0.1:18083` [README.md:138-141](). The web UI allows you to select voice presets from the `assets/audio/` directory and perform streaming synthesis.

### Direct Script Inference
For developers who prefer a single-file entry point without package installation, `infer.py` provides a direct interface [README.md:121-126]().

**Example: Script-based Inference**
```bash
python infer.py --text "Text to synthesize" --prompt-audio-path assets/audio/en_1.wav
```
For details on argument parsing and output handling in the script, see **[Script-based Inference (infer.py)](#2.3)**.

---

## System Flow Overview

The following diagrams illustrate how user inputs translate into code entities and the subsequent data flow during a "Getting Started" session.

### Interface to Code Entity Mapping
This diagram bridges the natural language commands to the specific Python modules and entry points defined in the codebase.

```mermaid
graph TD
    User["User Interaction"] -- "Command: moss-tts-nano" --> CLI["moss_tts_nano/cli.py"]
    User -- "Command: python app.py" --> App["app.py"]
    User -- "Command: python infer.py" --> Infer["infer.py"]

    CLI -- "subcommand: generate" --> Service["NanoTTSService (moss_tts_nano_runtime.py)"]
    CLI -- "subcommand: serve" --> App
    App -- "FastAPI Endpoints" --> Service
    Infer -- "Direct Call" --> Service

    subgraph "Core Logic"
        Service
    end
```
**Sources:** [pyproject.toml:31-46](), [README.md:121-165]()

### Quick Start Execution Flow
This diagram shows the sequence of operations when a user runs the basic "Voice Clone" example using the PyTorch runtime.

```mermaid
sequenceDiagram
    participant U as User (CLI/Script)
    participant R as Runtime (NanoTTSService)
    participant T as Tokenizer (MOSS-Audio-Tokenizer)
    participant L as LLM (MOSS-TTS-Nano)

    U->>R: provide --text and --prompt-speech
    R->>T: Load weights from OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano
    R->>L: Load weights from OpenMOSS-Team/MOSS-TTS-Nano
    R->>T: Encode prompt audio to tokens
    R->>L: Generate new audio tokens (Autoregressive)
    L-->>R: Audio Token Stream
    R->>T: Decode tokens to 48kHz Waveform
    R->>U: Save to generated_audio/infer_output.wav
```
**Sources:** [README.md:121-131](), [moss_tts_nano/defaults.py:8-11](), [moss_tts_nano_runtime.py:1-50]()

**Sources:**
*   `README.md`: Overall setup instructions and feature list.
*   `pyproject.toml`: Dependency list and CLI entry points.
*   `moss_tts_nano/defaults.py`: Default model paths and directories.
*   `requirements.txt`: Explicit version requirements for libraries.
*   `moss_tts_nano/cli.py`: CLI implementation logic.

---


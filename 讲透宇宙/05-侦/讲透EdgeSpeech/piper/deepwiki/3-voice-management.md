<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/piper · page 3 Voice Management · fetched 2026-11-25 -->

# Voice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VOICES.md](VOICES.md)
- [etc/test_sentences/ml.txt](etc/test_sentences/ml.txt)
- [script/generate_supported_languages.py](script/generate_supported_languages.py)
- [script/generate_voices_md.py](script/generate_voices_md.py)
- [src/python_run/piper/__main__.py](src/python_run/piper/__main__.py)
- [src/python_run/piper/download.py](src/python_run/piper/download.py)
- [src/python_run/piper/voices.json](src/python_run/piper/voices.json)
- [src/python_run/setup.py](src/python_run/setup.py)

</details>



This page documents Piper's voice management system, which handles the discovery, selection, configuration, and loading of voice models. Voice models provide the foundation for Piper's text-to-speech synthesis capabilities. For information about the actual text-to-speech process, see [Core TTS Engine](#2).

## Voice System Overview

Piper's voice system is built around ONNX model files and their associated configuration files. A voice in Piper consists of:

- An ONNX model file (`.onnx`) - Contains the trained neural network.
- A configuration file (`.onnx.json`) - Contains metadata and parameters for the voice.
- Speaker information (for multi-speaker models).

Each voice is organized by language, country code, speaker/dataset name, and quality level.

```mermaid
graph TD
    subgraph "Voice Hierarchy"
        Language["Language (e.g., en)"] --> CountryCode["Country Code (e.g., en_US)"]
        CountryCode --> Speaker["Speaker/Dataset (e.g., ljspeech)"]
        Speaker --> Quality["Quality Level (x_low, low, medium, high)"]
        Quality --> Files["Voice Files"]
    end

    subgraph "Voice Files"
        Model[".onnx Model File"] --- Config[".onnx.json Config File"]
    end

    subgraph "Voice Access Methods"
        CLI["piper binary / __main__.py"] --> VoiceSelection["Voice Selection"]
        Python["PiperVoice.load"] --> VoiceSelection
        VoiceSelection --> Files
    end
```

Sources: [VOICES.md:1-50](), [script/generate_voices_md.py:93-125](), [src/python_run/piper/__main__.py:108-108]()

## Voice Discovery and Catalog

Piper maintains a catalog of available voices in three primary formats:

1. `VOICES.md`: A human-readable list of all available voices with download links [VOICES.md:1-50]().
2. `voices.json`: A machine-readable registry containing file sizes, MD5 hashes, and language metadata [src/python_run/piper/voices.json:1-31]().
3. `script/generate_voices_md.py`: A utility script that organizes voices by language family and quality [script/generate_voices_md.py:78-130]().

The following diagram illustrates how the system resolves a voice name to physical files:

```mermaid
flowchart TD
    subgraph "Registry Entities"
        V_JSON["voices.json"]
        V_INFO["Voice Info Object"]
    end

    subgraph "Code Entities"
        GET_V["get_voices()"]
        ENSURE_V["ensure_voice_exists()"]
        FIND_V["find_voice()"]
    end

    V_JSON --> GET_V
    GET_V --> V_INFO
    V_INFO --> ENSURE_V
    ENSURE_V --> FIND_V
    FIND_V --> ONNX_PATH["Path to .onnx"]
    FIND_V --> JSON_PATH["Path to .onnx.json"]
```

Sources: [src/python_run/piper/download.py:23-45](), [src/python_run/piper/download.py:48-53](), [src/python_run/piper/download.py:130-140]()

## Voice Structure and Quality Levels

Piper provides voices at different quality levels, representing a trade-off between audio quality and computational requirements [script/generate_voices_md.py:72-72]():

| Quality Level | Description | Use Case |
|---------------|-------------|----------|
| `x_low` | Very small models (approx. 20MB) | Resource-constrained devices, fastest inference |
| `low` | Small models (approx. 60MB) | Embedded systems, fast inference |
| `medium` | Balanced models with good quality | General purpose, desktop systems |
| `high` | Large models with best quality | High-quality synthesis, powerful systems |

Each voice is identified by a combination of language code, speaker/dataset name, and quality level (e.g., `en_GB-alan-low`) [VOICES.md:47-50](). For details, see [Available Voices](#3.1).

Sources: [script/generate_voices_md.py:72-72](), [src/python_run/piper/voices.json:47-50]()

## Voice Configuration and Loading

When using Piper, voice selection occurs through command-line arguments or API calls. The `PiperVoice.load` method in the Python API or the `main` function in the CLI handles the initialization [src/python_run/piper/__main__.py:108-108]().

For multi-speaker models, a `speaker_id` is required to specify which voice should be used for synthesis. The mapping is defined in the `speaker_id_map` within the configuration file [src/python_run/piper/voices.json:15-15](). For details on configuration parameters, see [Voice Configuration](#3.2).

```mermaid
sequenceDiagram
    participant User as "User/Application"
    participant CLI as "piper.__main__"
    participant DL as "download.py"
    participant Voice as "PiperVoice"

    User->>CLI: --model {name}
    CLI->>DL: ensure_voice_exists()
    DL->>DL: Verify MD5/Size
    CLI->>Voice: load(model_path)
    Voice->>Voice: Parse .onnx.json
    CLI->>Voice: synthesize(text)
    Voice->>User: Audio Output
```

Sources: [src/python_run/piper/__main__.py:92-108](), [src/python_run/piper/download.py:48-105]()

## Voice Download Management

Voices are hosted on Hugging Face. The `download.py` module manages local storage and integrity checking using MD5 digests [src/python_run/piper/download.py:94-104]().

The general structure of voice download URLs follows this pattern:
`https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/{file}` [src/python_run/piper/download.py:11-11]().

For detailed information on the download process and the `voices.json` registry, see [Voice Download and Management](#3.3).

Sources: [src/python_run/piper/download.py:11-11](), [src/python_run/piper/voices.json:19-23]()

## Language Support

Piper supports a wide range of languages. The `_LANGUAGES` registry in the generation scripts defines the native names and country codes for over 40 languages [script/generate_voices_md.py:26-70]().

| Language Family | Language Codes | Examples |
|-----------------|---------------|----------|
| Arabic | `ar_JO` | kareem |
| Catalan | `ca_ES` | upc_ona, upc_pau |
| German | `de_DE` | thorsten, ramona, karlsson |
| English | `en_US`, `en_GB` | ljspeech, ryan, alan |

For a complete list of available voices and the language registry, see [Available Voices](#3.1).

Sources: [script/generate_voices_md.py:26-70](), [VOICES.md:3-54]()

---


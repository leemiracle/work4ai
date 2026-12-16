<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/piper · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [VOICES.md](VOICES.md)
- [etc/logo.png](etc/logo.png)
- [etc/logo.svg](etc/logo.svg)
- [etc/test_sentences/ml.txt](etc/test_sentences/ml.txt)
- [script/generate_supported_languages.py](script/generate_supported_languages.py)
- [script/generate_voices_md.py](script/generate_voices_md.py)

</details>



Piper is a fast, local neural text-to-speech (TTS) system optimized for resource-constrained devices like the Raspberry Pi 4. It provides high-quality speech synthesis by leveraging the VITS model architecture exported to ONNX for high-performance inference.

**Project Status Note:** Development has moved to [OHF-Voice/piper1-gpl](https://github.com/OHF-Voice/piper1-gpl).
Sources: [README.md:1-1]()

## System Architecture

Piper's architecture is divided into a training pipeline (Python/PyTorch) and an inference engine (C++/ONNX Runtime). The system bridges natural language processing with efficient tensor computation through a structured phonemization process.

### Functional Entity Map
The following diagram maps high-level system components to their primary code entities and files.

```mermaid
graph TD
    subgraph "Text Processing Layer"
        Input["Text Input"] --> Phonemizer["Phonemizer (C++/Python)"]
        Phonemizer --> Espeak["espeak-ng"]
        Phonemizer --> Talf["Arabic Diacritization (talf)"]
    end

    subgraph "Synthesis Engine"
        Phonemizer --> Model["VitsModel (PyTorch)"]
        Model --> Export["export_onnx.py"]
        Export --> ONNX["ONNX Runtime (Inference)"]
    end

    subgraph "Output Layer"
        ONNX --> Audio["WAV / PCM Stream"]
    end

    subgraph "Configuration"
        Config["PiperConfig (Python)"] -.-> ONNX
        JSON["onnx.json"] -.-> ONNX
    end
```
Sources: [script/generate_voices_md.py:9-17](), [VOICES.md:5-6]()

## Text-to-Speech Pipeline

The pipeline transforms raw text into audio through a series of discrete stages. Piper uses `espeak-ng` for phonemization or maps UTF-8 codepoints directly to IDs for certain models.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Text["Raw Text"]
        Phonemes["Phoneme Sequence"]
    end

    subgraph "Tensor Space (Code Entities)"
        IDs["Phoneme IDs (Int64 Tensor)"]
        Inference["ONNX Session Run"]
        Waveform["Float32 Tensor"]
    end

    Text -- "Phonemization" --> Phonemes
    Phonemes -- "Phoneme ID Map" --> IDs
    IDs -- "Inference" --> Inference
    Inference -- "Synthesis" --> Waveform
    Waveform -- "Normalization" --> Audio["Audio Output"]
```
Sources: [script/generate_voices_md.py:84-92](), [VOICES.md:5-41]()

## Key Features

- **Performance:** Optimized for ARMv7 and ARMv8 architectures, achieving real-time factors (RTF) significantly below 1.0 on low-power hardware.
- **Language Support:** Supports over 30 languages, including Arabic, Catalan, Czech, Welsh, Danish, German, Greek, English, Spanish, Farsi, Finnish, French, and more.
- **Quality Tiers:** Models are provided in four quality presets: `x_low`, `low`, `medium`, and `high`.
- **Portability:** The inference engine is written in C++ with minimal dependencies, utilizing ONNX Runtime for cross-platform compatibility.
- **Voice Ecosystem:** Uses a standardized naming convention: `{lang_code}-{dataset}-{quality}.onnx`.

Sources: [script/generate_voices_md.py:26-72](), [VOICES.md:1-50]()

## Subsystem Summary

### Core TTS Engine
The heart of the system is the inference engine. It loads the `.onnx` model and the accompanying `.onnx.json` configuration. The configuration file defines the `phoneme_id_map`, which is critical for translating text into the numerical format expected by the model.

### Voice Management
Piper manages a vast library of voices hosted on Hugging Face. Each voice entry consists of:
- **Model URL:** The binary `.onnx` file.
- **Config URL:** Metadata including sample rate, phoneme settings, and speaker IDs for multi-speaker models.

| Language | Code | Quality Tiers |
| :--- | :--- | :--- |
| Arabic | `ar_JO` | low, medium |
| German | `de_DE` | x_low, low, medium, high |
| English (GB) | `en_GB` | low, medium |
| Malayalam | `ml_IN` | medium |

Sources: [script/generate_voices_md.py:84-92](), [VOICES.md:3-54]()

### Training and Export
The training pipeline uses PyTorch Lightning to train VITS models. Once trained, models are exported via `piper_train.export_onnx` to a simplified graph suitable for the C++ inference engine. This process strips training-only components like the discriminator and posterior encoder.

## Project Structure

- `src/cpp/`: Implementation of the high-performance inference engine.
- `src/python/`: Training scripts, Python API, and development tools.
- `etc/`: Test assets, including `test_sentences` for various languages (e.g., `ml.txt` for Malayalam).
- `script/`: Utilities for generating voice registries and documentation.

Sources: [etc/test_sentences/ml.txt:1-6](), [script/generate_voices_md.py:1-70]()

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gh-pages.yml](.github/workflows/gh-pages.yml)
- [README.md](README.md)
- [docs/API Reference/Reference/tts_model.md](docs/API Reference/Reference/tts_model.md)
- [docs/index.md](docs/index.md)
- [docs/mascot.png](docs/mascot.png)
- [mkdocs.yml](mkdocs.yml)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to Pocket TTS, explaining its core purpose as a lightweight, CPU-optimized text-to-speech system, key features, high-level architecture, and repository organization. 

As a parent page, this overview provides a macroscopic view of the codebase. For minimal installation and basic usage examples, see [Quick Start](#1.1). For detailed architectural deep-dives into the dual-model design and streaming pipeline, see [System Architecture](#1.2).

**Sources:** [README.md:1-28](), [pocket_tts/models/tts_model.py:47-83]()

## What is Pocket TTS?

Pocket TTS is a lightweight text-to-speech (TTS) application designed to run efficiently on standard CPU hardware without requiring GPUs or external web APIs [README.md:5-6](). The system generates natural-sounding speech from text input using a compact neural network architecture (around 100 million parameters for standard models, with smaller English variants down to 1.9M parameters) optimized for real-time performance on restricted compute budgets [README.md:18-30]().

The core design centers around two cooperating neural models:
- **`FlowLMModel`**: Generates latent audio sequences autoregressively from text tokens and voice conditioning [pocket_tts/models/flow_lm.py:1-40]().
- **`MimiModel`**: A neural audio codec that handles encoding audio prompts into latents and decoding generated latents back into 24 kHz PCM audio waveforms [pocket_tts/models/mimi.py:1-40]().

The system supports zero-shot voice cloning from audio prompts, streaming audio generation with ~200ms first-chunk latency, and arbitrary-length text processing via intelligent sentence chunking [README.md:27-34]().

**Sources:** [README.md:5-36](), [pocket_tts/models/tts_model.py:84-135]()

## Key Technical Characteristics

| Characteristic | Value/Description |
|---------------|-------------------|
| Model Size | ~100M parameters (English variants down to 1.9M) |
| CPU Utilization | Optimized for low-core usage (~2 CPU cores) |
| Sample Rate | 24 kHz mono [pocket_tts/models/tts_model.py:133-134]() |
| First Audio Latency | ~200ms |
| Real-Time Factor | ~6x real-time on Apple M4 CPU (up to 25x on smaller variants) |
| Language Support | English, French, German, Portuguese, Italian, Spanish, Dutch [README.md:33]() |
| Voice Cloning | Supported via audio prompts or exported safetensors |
| Python Support | Python 3.10 through 3.14 with PyTorch 2.5+ (CPU version) [README.md:8]() |

**Sources:** [README.md:8-36](), [pocket_tts/models/tts_model.py:133-134]()

## High-Level Architecture

### System Component Diagram (Code Entities)

```mermaid
graph TB
    subgraph EntryPoints["User Entry Points"]
        CLI["CLI Commands<br/>pocket_tts/main.py"]
        WebUI["Web Interface<br/>pocket_tts/main.py:serve"]
        PythonAPI["Python API<br/>pocket_tts.TTSModel"]
    end
    
    subgraph CoreLayer["Core Orchestration Layer"]
        TTS["TTSModel<br/>pocket_tts/models/tts_model.py"]
    end
    
    subgraph ModelLayer["Neural Network Models"]
        FlowLM["FlowLMModel<br/>pocket_tts/models/flow_lm.py"]
        Mimi["MimiModel<br/>pocket_tts/models/mimi.py"]
        
        FlowLM --> Conditioner["LUTConditioner<br/>pocket_tts/conditioners/base.py"]
        FlowLM --> Trans["StreamingTransformer<br/>pocket_tts/modules/streaming_transformer.py"]
        
        Mimi --> Enc["SEANetEncoder<br/>pocket_tts/modules/seanet.py"]
        Mimi --> Dec["SEANetDecoder<br/>pocket_tts/modules/seanet.py"]
    end
    
    CLI --> TTS
    WebUI --> TTS
    PythonAPI --> TTS
    
    TTS --> FlowLM
    TTS --> Mimi
```

**Sources:** [pocket_tts/models/tts_model.py:84-166](), [pocket_tts/models/flow_lm.py:1-50](), [pocket_tts/models/mimi.py:1-50]()

The `TTSModel` class ([pocket_tts/models/tts_model.py:84-166]()) serves as the central orchestrator for all generation pipelines. Whether invoked via the CLI, the FastAPI web server, or directly through the Python API, requests flow through `TTSModel` to coordinate text tokenization, autoregressive latent sampling, and neural audio decoding. For a detailed breakdown of the internal streaming pipeline and dual-model interactions, see [System Architecture](#1.2).

**Sources:** [pocket_tts/models/tts_model.py:84-166]()

## Repository Layout

The Pocket TTS repository is organized into distinct subprojects separating inference, training, standalone execution, and documentation:

```mermaid
graph TB
    subgraph Root["pocket-tts repository"]
        Pkg["pocket_tts/<br/>Main Python package"]
        Training["training/<br/>CALM training & distillation pipeline"]
        Rust["rust/<br/>Standalone Rust CLI and server port"]
        Docs["docs/<br/>MkDocs Material documentation"]
    end
    
    subgraph PkgContents["pocket_tts/ Layout"]
        PkgModels["models/<br/>tts_model.py, flow_lm.py, mimi.py"]
        PkgModules["modules/<br/>streaming_transformer.py, seanet.py"]
        PkgData["data/<br/>audio.py, audio_utils.py"]
        PkgUtils["utils/<br/>utils.py, config.py, weights_loading.py"]
    end
    
    Pkg --> PkgModels
    Pkg --> PkgModules
    Pkg --> PkgData
    Pkg --> PkgUtils
```

- **`pocket_tts/`**: The core Python package containing model definitions ([pocket_tts/models/]()], neural building blocks ([pocket_tts/modules/]()), audio utilities ([pocket_tts/data/]()), and configuration managers ([pocket_tts/utils/]()).
- **`training/`**: Contains the training pipeline, data loading manifests, distillation recipes, and evaluation scripts for training custom Pocket TTS models.
- **`rust/`**: A standalone Rust implementation of the CLI and inference engine, enabling text-to-speech execution without a Python runtime.
- **`docs/`**: MkDocs configuration and Markdown source files for generating the official documentation site.

**Sources:** [README.md:20](), [pocket_tts/models/tts_model.py:31-55]()

## Next Steps

- For installation instructions and quick usage examples, see [Quick Start](#1.1).
- For a deep dive into the dual-model architecture and streaming data flow, see [System Architecture](#1.2).
- For command-line usage options, see [Command-Line Interface](#2).

**Sources:** [README.md:43-97]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/CLI Commands/generate.md](docs/CLI Commands/generate.md)
- [docs/pocket-tts-example.ipynb](docs/pocket-tts-example.ipynb)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



This page provides the fastest path to using Pocket TTS, covering minimal installation methods, basic command-line usage, the Python API, and immediate verification examples.

Sources: [README.md:1-49](), [docs/CLI Commands/generate.md:1-15]()

---

## Installation

Pocket TTS supports Python 3.10 through 3.14 and runs efficiently on standard CPUs without requiring GPU acceleration [README.md:5-9]().

### Installation Methods

#### Zero-Install with `uvx` (Recommended)
Run Pocket TTS instantly without explicit local installation using `uv`:
```bash
uvx pocket-tts generate
```
This automatically handles environment isolation and downloads dependencies on the fly [README.md:43-50]().

#### Traditional Installation with `pip`
For persistent installation in a virtual environment:
```bash
pip install pocket-tts
```
On Linux, ensure you install a CPU-optimized build of PyTorch if required [README.md:48-49]().

Sources: [README.md:43-56]()

---

## CLI Quick Start

The Command-Line Interface (`pocket_tts.main:cli_app`) provides immediate access to generation, serving, and voice export [README.md:43-61]().

### Basic Audio Generation
Generate speech using default built-in text and voice parameters:
```bash
pocket-tts generate
```
This produces a 24kHz 16-bit mono PCM WAV file at `./tts_output.wav` [docs/CLI Commands/generate.md:13-103]().

### Customizing Text, Voice, and Language
```bash
pocket-tts generate \
  --text "Hello world from Pocket TTS." \
  --voice alba \
  --language english \
  --output-path "./custom_output.wav"
```
You can select alternative predefined voices like `alba`, `marius`, or `javert`, or provide a path to a custom WAV file or safetensors voice embedding for voice cloning [README.md:66-94](), [docs/CLI Commands/generate.md:19-22]().

```mermaid
graph TB
    CLI["pocket-tts CLI<br/>(pocket_tts.main:cli_app)"]
    GEN["generate command<br/>(pocket_tts.main:generate)"]
    MODEL["TTSModel.load_model()"]
    STATE["TTSModel.get_state_for_audio_prompt()"]
    STREAM["TTSModel.generate_audio_stream()"]
    WRITER["StreamingWAVWriter"]

    CLI --> GEN
    GEN --> MODEL
    MODEL --> STATE
    STATE --> STREAM
    STREAM --> WRITER

    subgraph "Code Entity Space"
        CLI
        GEN
        MODEL
        STATE
        STREAM
        WRITER
    end
```

Sources: [README.md:43-95](), [docs/CLI Commands/generate.md:15-68]()

---

## Running the Web Server

Start a persistent FastAPI server for interactive web usage and lower latency across multiple requests:
```bash
pocket-tts serve
```
Navigate to `http://localhost:8000` to interact with the browser-based UI [README.md:86-94]().

Sources: [README.md:86-96]()

---

## Python API Quick Start

For embedding Pocket TTS inside Python applications, use the `TTSModel` class (`pocket_tts.api.TTSModel`) [docs/pocket-tts-example.ipynb:34-43]().

### Basic Python Script
```python
import scipy.io.wavfile
from pocket_tts import TTSModel

# Load the model weights into memory
tts_model = TTSModel.load_model()

# Obtain a voice state from a predefined voice or audio file
voice_state = tts_model.get_state_for_audio_prompt("alba")

# Generate PCM audio tensor
audio = tts_model.generate_audio(voice_state, "Hello world, this is a test.")

# Save output to disk
scipy.io.wavfile.write("output.wav", tts_model.sample_rate, audio.numpy())
```

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant API as "TTSModel (pocket_tts.api)"
    participant Mimi as "MimiModel (pocket_tts.mimi.model)"
    participant FlowLM as "FlowLMModel (pocket_tts.flowlm.model)"

    User->>API: load_model()
    User->>API: get_state_for_audio_prompt("alba")
    API->>Mimi: encode(audio_prompt)
    Mimi-->>API: voice_embeddings
    User->>API: generate_audio(voice_state, text)
    API->>FlowLM: step(text_tokens, voice_state)
    FlowLM-->>API: latent_codes
    API->>Mimi: decode(latent_codes)
    Mimi-->>API: audio_pcm_tensor
    API-->>User: audio
```

Sources: [docs/pocket-tts-example.ipynb:23-44]()

---

## Performance Characteristics

Pocket TTS is engineered for high performance on consumer hardware:
- **Latency**: ~200ms to receive the first audio chunk [README.md:28]().
- **Speed**: ~6x real-time generation rate on modern CPUs (e.g., Apple Silicon M4) [README.md:29]().
- **Resource Footprint**: Optimized to operate within 2 CPU cores and ~100M parameter model footprints [README.md:26-30]().

Sources: [README.md:24-30]()

---

## Next Steps

- Explore full command-line configurations in [2. Command-Line Interface]().
- Review advanced programmatic options in [3. Python API]().
- Understand internal components in [1.2. System Architecture]().

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/models/flow_lm.py](pocket_tts/models/flow_lm.py)
- [pocket_tts/models/mimi.py](pocket_tts/models/mimi.py)
- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)
- [pocket_tts/modules/attention.py](pocket_tts/modules/attention.py)
- [pocket_tts/modules/mlp.py](pocket_tts/modules/mlp.py)
- [pocket_tts/modules/transformer.py](pocket_tts/modules/transformer.py)
- [training/modules/samplers.py](training/modules/samplers.py)
- [training/tests/test_units.py](training/tests/test_units.py)

</details>



## Purpose and Scope

This document explains the high-level architecture of Pocket TTS, focusing on its dual-model design (`FlowLMModel` and `MimiModel`), streaming pipeline, state management, and component interactions. For specific implementation details of individual models, see `FlowLMModel` [pocket_tts/models/flow_lm.py:67-128]() and `MimiModel` [pocket_tts/models/mimi.py:18-32](). For streaming and attention state mechanics, see `StreamingTransformer` [pocket_tts/modules/transformer.py:74-120]() and `StreamingMultiheadAttention` [pocket_tts/modules/attention.py:122-157]().

Sources: `[pocket_tts/models/tts_model.py:62-99]`, `[pocket_tts/models/tts_model.py:174-186]()`

---

## Overview

Pocket TTS is built around a dual-model architecture optimized for CPU execution. The system consists of two primary neural network models working in tandem: `FlowLMModel` generates latent audio representations from text and voice conditioning, and `MimiModel` serves as an audio codec for both encoding voice prompts and decoding generated latents into audio waveforms.

The architecture is designed for streaming operation with approximately 200ms latency to the first audio chunk and ~6x real-time generation speed on CPU. All models run on CPU with float32 precision by default, utilizing approximately 100M parameters total.

Sources: `[pocket_tts/models/tts_model.py:62-99]`, `[pocket_tts/models/tts_model.py:174-186]()`

---

## Component Hierarchy and Code Entities

This diagram bridges natural language functional blocks to exact code entities across the repository.

Title: Component Hierarchy Code Mapping
```mermaid
graph TB
    TTSModel["TTSModel<br/>(pocket_tts/models/tts_model.py)"]
    FlowLMModel["FlowLMModel<br/>(pocket_tts/models/flow_lm.py)"]
    MimiModel["MimiModel<br/>(pocket_tts/models/mimi.py)"]
    StreamingTransformer["StreamingTransformer<br/>(pocket_tts/modules/transformer.py)"]
    SimpleMLPAdaLN["SimpleMLPAdaLN<br/>(pocket_tts/modules/mlp.py)"]
    StreamingMultiheadAttention["StreamingMultiheadAttention<br/>(pocket_tts/modules/attention.py)"]
    SEANetEnc["SEANetEncoder<br/>(pocket_tts/modules/seanet.py)"]
    SEANetDec["SEANetDecoder<br/>(pocket_tts/modules/seanet.py)"]

    TTSModel --> FlowLMModel
    TTSModel --> MimiModel
    FlowLMModel --> StreamingTransformer
    FlowLMModel --> SimpleMLPAdaLN
    StreamingTransformer --> StreamingMultiheadAttention
    MimiModel --> SEANetEnc
    MimiModel --> SEANetDec
```
Sources: `[pocket_tts/models/tts_model.py:84-118]`, `[pocket_tts/models/flow_lm.py:67-128]`, `[pocket_tts/models/mimi.py:18-32]`, `[pocket_tts/modules/transformer.py:74-86]`, `[pocket_tts/modules/mlp.py:136-156]`, `[pocket_tts/modules/attention.py:122-144]()`

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| `TTSModel` | `pocket_tts/models/tts_model.py` | Main orchestrator class, manages generation loop, threading, and state stamping [pocket_tts/models/tts_model.py:66-127]() |
| `FlowLMModel` | `pocket_tts/models/flow_lm.py` | Generates latent sequences via LSD decoding from text and voice conditioning [pocket_tts/models/flow_lm.py:67-142]() |
| `MimiModel` | `pocket_tts/models/mimi.py` | Audio codec for encoding prompts and decoding latents to PCM audio [pocket_tts/models/mimi.py:18-126]() |
| `StreamingTransformer` | `pocket_tts/modules/transformer.py` | Causal Transformer architecture supporting stateful streaming [pocket_tts/modules/transformer.py:74-131]() |
| `SimpleMLPAdaLN` | `pocket_tts/modules/mlp.py` | AdaLN MLP flow network used for diffusion / flow matching [pocket_tts/modules/mlp.py:136-196]() |
| `StreamingMultiheadAttention` | `pocket_tts/modules/attention.py` | Stateful multi-head attention with linear KV cache backend [pocket_tts/modules/attention.py:122-157]() |

Sources: `[pocket_tts/models/tts_model.py:110-127]`, `[pocket_tts/models/tts_model.py:167-186]()`

---

## Dual-Model Architecture

### FlowLMModel

The `FlowLMModel` (`pocket_tts/models/flow_lm.py`) is responsible for generating latent audio representations autoregressively. It uses Lagrangian Self Distillation (`lsd_decode`) to rebuild data samples from noise distribution [pocket_tts/models/flow_lm.py:20-41]().

Key characteristics:
- **Conditioning**: Combines text embeddings via `LUTConditioner` and voice conditioning vectors via `speaker_proj_weight` [pocket_tts/models/flow_lm.py:91-105]() [pocket_tts/models/tts_model.py:175-183]().
- **Backbone**: Uses a `StreamingTransformer` to process hidden states and predict subsequent latents [pocket_tts/models/flow_lm.py:124]().
- **EOS Detection**: Contains an `out_eos` linear layer mapping transformer outputs to termination thresholds (`eos_threshold`) [pocket_tts/models/flow_lm.py:127]().

Sources: `[pocket_tts/models/flow_lm.py:43-140]`, `[pocket_tts/models/tts_model.py:142-150]()`

### MimiModel

The `MimiModel` (`pocket_tts/models/mimi.py`) serves a dual purpose:
1. **Encoding (`encode_to_latent`)**: Compresses input audio waveforms `[B, C, T]` into unquantized latent embeddings `[B, T, C]` via `SEANetEncoder` and projected transformers [pocket_tts/models/mimi.py:102-126]().
2. **Decoding (`decode_from_latent`)**: Converts quantizer-space latents back to audio PCM streams using `SEANetDecoder` and `decoder_transformer` [pocket_tts/models/mimi.py:92-100]().

Resampling between encoder and model frame rates is managed using `ConvDownsample1d` and `ConvTrUpsample1d` [pocket_tts/models/mimi.py:52-65]().

Sources: `[pocket_tts/models/mimi.py:15-63]`, `[pocket_tts/models/tts_model.py:164-186]()`

---

## Streaming Pipeline and Data Flow

The end-to-end generation leverages a producer-consumer thread design. The generator thread runs autoregressive latent prediction, while a decoder thread handles real-time audio decoding via `MimiModel`.

Title: Streaming Pipeline Code Flow
```mermaid
graph LR
    Input["generate_audio_stream()<br/>(tts_model.py)"] --> Split["split_into_best_sentences()<br/>(text_chunking.py)"]
    Split --> Prep["prepare_text_prompt()<br/>(text_chunking.py)"]
    Prep --> AutoReg["_autoregressive_generation()<br/>(tts_model.py)"]
    AutoReg --> LatentQ["LatentQueue<br/>(queue.Queue)"]
    LatentQ --> DecThread["_decode_audio_worker()<br/>(tts_model.py)"]
    DecThread --> Decode["decode_from_latent()<br/>(mimi.py)"]
    Decode --> ResultQ["ResultQueue<br/>(queue.Queue)"]
```
Sources: `[pocket_tts/models/tts_model.py:60-64]`, `[pocket_tts/models/tts_model.py:507-612]`, `[pocket_tts/models/mimi.py:92-100]()`

### Generation Steps
1. **Text Chunking**: Inputs are split using `split_into_best_sentences()` to fit token limits (`MAX_TOKEN_PER_CHUNK`) [pocket_tts/models/tts_model.py:34]() [pocket_tts/default_parameters.py:28]().
2. **Text Preparation**: `prepare_text_prompt()` normalizes punctuation and casing [pocket_tts/models/tts_model.py:34]().
3. **Queue Communication**: Latents are pushed to `LatentQueue`, consumed by `_decode_audio_worker()`, and yielded as audio chunks via `ResultQueue` [pocket_tts/models/tts_model.py:60-64]().

Sources: `[pocket_tts/models/tts_model.py:507-612]`, `[pocket_tts/models/tts_model.py:347-388]()`

---

## Streaming Architecture and State Management

Pocket TTS implements a stateful execution model (`StatefulModule`) where components maintain internal buffers (such as transformer KV caches and convolution delay lines) across generation steps [pocket_tts/modules/stateful_module.py:35-40]().

Title: State Management Hierarchy
```mermaid
graph TB
    ModelState["ModelState<br/>(dict[str, dict])"]
    ModuleSlice["Module Slice<br/>(_module_absolute_name)"]
    KVCache["_LinearKVCacheBackend<br/>(offset, pad, cache)"]
    ConvState["StreamingConv1d<br/>(previous)"]

    ModelState --> ModuleSlice
    ModuleSlice --> KVCache
    ModuleSlice --> ConvState
```
Sources: `[pocket_tts/modules/stateful_module.py:35-40]`, `[pocket_tts/modules/attention.py:51-81]()`

States are initialized via `init_states()` and advanced step-by-step using `increment_steps()` [pocket_tts/models/tts_model.py:38-39]() to maintain correct Rotary Positional Embedding (`RotaryEmbedding`) offsets during autoregressive generation [pocket_tts/modules/attention.py:86-92]().

Sources: `[pocket_tts/modules/stateful_module.py:36]`, `[pocket_tts/models/tts_model.py:304-335]()`

---

## Voice Cloning System

Voice cloning is driven by `get_state_for_audio_prompt()` (`pocket_tts/models/tts_model.py`), which executes the following pipeline:
1. **Source Loading**: Resolves predefined voice names, local audio files, or safetensors prompts [pocket_tts/models/tts_model.py:751-761]().
2. **Audio Processing**: Reads audio using `audio_read()` and resamples to match `sample_rate` [pocket_tts/models/tts_model.py:22]().
3. **Mimi Encoding**: Encodes the reference audio prompt into latents, projects them via `speaker_proj_weight`, and seeds the `FlowLMModel` KV cache [pocket_tts/models/tts_model.py:298-302]().
4. **Serialization**: Voice states can be exported to `.safetensors` files using `export_model_state()` and re-imported via `_import_model_state()` to bypass real-time audio encoding [pocket_tts/models/tts_model.py:33] [pocket_tts/models/tts_model.py:882-905]().

Sources: `[pocket_tts/models/tts_model.py:693-794]`, `[pocket_tts/models/tts_model.py:882-905]()`

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/main.py](pocket_tts/main.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Pocket TTS command-line interface (CLI). The CLI is the primary entry point for users to interact with the text-to-speech system, offering tools for one-shot generation, persistent web serving, and voice asset optimization. 

The application provides three main commands:
1. `generate`: For immediate, one-shot audio generation from the terminal.
2. `serve`: For running a persistent FastAPI web server with a browser interface.
3. `export-voice`: For converting audio files into optimized `.safetensors` speaker states.

**Sources:** [pocket_tts/main.py:34-36](), [pocket_tts/main.py:184-257](), [pocket_tts/main.py:259-335]()

## CLI Architecture

The CLI is built using the [Typer](https://typer.tiangolo.com/) framework, which maps Python functions to command-line commands and handles argument parsing.

### CLI Entry Point Structure

```mermaid
graph TB
    subgraph "CLI Entry Point [pocket_tts/main.py]"
        cli_app["cli_app = typer.Typer()"]
    end
    
    subgraph "Commands [pocket_tts/main.py]"
        generate_cmd["@cli_app.command()<br/>generate()"]
        serve_cmd["@cli_app.command()<br/>serve()"]
        export_cmd["@cli_app.command()<br/>export_voice()"]
    end
    
    subgraph "Core API [pocket_tts/models/tts_model.py]"
        TTSModel["TTSModel.load_model()"]
        get_state["get_state_for_audio_prompt()"]
        export_state["export_model_state()"]
    end
    
    cli_app --> generate_cmd
    cli_app --> serve_cmd
    cli_app --> export_cmd
    
    generate_cmd --> TTSModel
    serve_cmd --> TTSModel
    export_cmd --> TTSModel
    
    generate_cmd --> get_state
    export_cmd --> export_state
```

The `cli_app` instance defined at [pocket_tts/main.py:34-36]() serves as the central registry for all commands. The entry point for the package is located in [pocket_tts/__main__.py:3-6]().

**Sources:** [pocket_tts/main.py:34-36](), [pocket_tts/__main__.py:3-6](), [pocket_tts/models/tts_model.py:28]()

## Command Summary

### Generate Command
The `generate` command is designed for one-off tasks. It initializes the `TTSModel`, processes the text, and streams the resulting audio to a file or `stdout`. Because it reloads the model on every execution, it is best suited for batch processing or testing.

For details, see [Generate Command](#2.1).

**Sources:** [pocket_tts/main.py:259-335]()

### Serve Command
The `serve` command launches a [FastAPI](https://fastapi.tiangolo.com/) server. Unlike `generate`, this command keeps the `TTSModel` in memory [pocket_tts/main.py:44](), allowing for near-instantaneous generation after the initial load. It includes a built-in web interface and a REST API endpoint at `/tts` [pocket_tts/main.py:121]().

For details, see [Serve Command](#2.2).

**Sources:** [pocket_tts/main.py:46-60](), [pocket_tts/main.py:184-257]()

### Export Voice Command
The `export-voice` command is a utility for optimizing voice prompts. It uses the `MimiModel` to encode a reference audio file into a speaker state and saves it as a `.safetensors` file. Using these exported states in the `generate` or `serve` commands bypasses the audio encoding step, reducing startup latency.

For details, see [Export Voice Command](#2.3).

**Sources:** [pocket_tts/main.py:338-384]()

## Parameter and Configuration Flow

The CLI commands share a common set of parameters defined in [pocket_tts/default_parameters.py](). These parameters control the transformer's generation behavior (e.g., `temperature`, `sampler_decode_steps`) and the audio codec's behavior.

### System Configuration Mapping

```mermaid
graph LR
    subgraph "CLI Layer [main.py]"
        CLI_ARGS["Command Line Arguments<br/>(Annotated[typer.Option])"]
    end

    subgraph "Model Logic [tts_model.py]"
        TTS_LOAD["TTSModel.load_model()"]
        GEN_STREAM["generate_audio_stream()"]
    end

    subgraph "Defaults [default_parameters.py]"
        PARAMS["DEFAULT_TEMPERATURE<br/>DEFAULT_SAMPLER_DECODE_STEPS<br/>DEFAULT_EOS_THRESHOLD"]
    end

    CLI_ARGS -- "Configures" --> TTS_LOAD
    CLI_ARGS -- "Overrides" --> GEN_STREAM
    PARAMS -- "Populates Defaults" --> CLI_ARGS
```

Parameters like `temperature` and `sampler_decode_steps` are passed from the CLI into the `TTSModel` generation methods to influence the prosody and quality of the output.

**Sources:** [pocket_tts/main.py:17-27](), [pocket_tts/main.py:263-285](), [pocket_tts/default_parameters.py:1-27]()

## Voice Selection System

The CLI supports four methods for specifying a voice prompt via the `--voice` or `voice_url` parameters:
1. **Predefined Names**: Short names like `alba` or `marius` mapped in `_ORIGINS_OF_PREDEFINED_VOICES` [pocket_tts/utils/utils.py:30]().
2. **Local Files**: Paths to `.wav`, `.mp3`, or `.safetensors` files.
3. **Remote URLs**: `http://` or `https://` links to audio assets.
4. **Hugging Face**: `hf://` scheme for direct model hub access.

The resolution of these inputs is handled by `get_state_for_audio_prompt()` in the `TTSModel` class, which manages downloading and caching of remote assets.

**Sources:** [pocket_tts/main.py:145-156](), [pocket_tts/main.py:267-268](), [pocket_tts/utils/utils.py:30]()

## Device and Performance

The CLI allows selecting the execution device (e.g., `cpu`, `cuda`, `mps`). For CUDA devices, the CLI explicitly disables CUDA graphs to ensure compatibility with the streaming architecture. While GPU support is present, the system is highly optimized for CPU execution, achieving ~6x real-time performance on modern processors.

**Sources:** [pocket_tts/main.py:289-294](), [pocket_tts/main.py:301]()

---

# Page: Generate Command

# Generate Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [docs/CLI Commands/generate.md](docs/CLI Commands/generate.md)
- [pocket_tts/main.py](pocket_tts/main.py)
- [tests/test_cli_generate.py](tests/test_cli_generate.py)
- [tests/test_documentation_examples.py](tests/test_documentation_examples.py)

</details>



## Purpose and Scope

The `generate` command provides a stateless, one-shot CLI interface for converting text to speech using Kyutai Pocket TTS. It loads the `TTSModel` [pocket_tts/models/tts_model.py](), processes a voice conditioning prompt, generates audio for the provided text, and streams/writes the output to a file or standard output. This command is ideal for batch processing, scripting, CI verification, and single audio generation tasks.

For persistent model loading and web-based interaction, see [Serve Command](#2.2). For programmatic access to the same functionality, see [Python API](#3) and [TTSModel Class](#3.1).

Sources: [docs/CLI Commands/generate.md:1-4](), [pocket_tts/models/tts_model.py]()

---

## Command Invocation

The `generate` command is exposed through the Typer CLI application (`cli_app`) and can be invoked in multiple ways:

```bash
# Using uvx (zero-install)
uvx pocket-tts generate [OPTIONS]

# Using installed package
pocket-tts generate [OPTIONS]

# Direct Python module execution
python -m pocket_tts generate [OPTIONS]
```

The CLI application is defined using Typer at [pocket_tts/main.py:36-38]().

Sources: [pocket_tts/main.py:36-38](), [docs/CLI Commands/generate.md:5-12]()

---

## Command Architecture

### High-Level Execution Flow

```mermaid
graph TB
    CLI["CLI Invocation<br/>generate command"]
    PARSE["Typer Parser<br/>Validates parameters"]
    LOGGING["enable_logging()<br/>Set log level"]
    LOAD["TTSModel.load_model()<br/>language/config + params"]
    DEVICE["tts_model.to(device)<br/>Move to CPU/CUDA"]
    VOICE["get_state_for_audio_prompt()<br/>Process voice file"]
    GENERATE["generate_audio_stream()<br/>Streaming generation"]
    STREAM["stream_audio_chunks()<br/>Write to file/stdout"]
    EXIT["Exit with status 0"]
    
    CLI --> PARSE
    PARSE --> LOGGING
    LOGGING --> LOAD
    LOAD --> DEVICE
    DEVICE --> VOICE
    VOICE --> GENERATE
    GENERATE --> STREAM
    STREAM --> EXIT
    
    LOAD -.->|"Loads from"| CACHE["~/.cache/pocket_tts"]
    VOICE -.->|"Downloads if needed"| HF["Hugging Face Hub"]
    STREAM -.->|"Writes"| FILE["output_path<br/>(default: ./tts_output.wav)"]
```
Sources: [docs/CLI Commands/generate.md:1-105]()

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLI_PARAMS["CLI Arguments<br/>--text, --voice, --language,<br/>--sampler-decode-steps, --quantize"]
    end
    
    subgraph "CodeEntitySpace"
        CLI_APP["cli_app<br/>[pocket_tts/main.py:36-38]"]
        LOAD_METHOD["TTSModel.load_model()<br/>[pocket_tts/models/tts_model.py]"]
        STATE_METHOD["get_state_for_audio_prompt()<br/>[pocket_tts/models/tts_model.py]"]
        GEN_STREAM["generate_audio_stream()<br/>[pocket_tts/models/tts_model.py]"]
        STREAM_FUNC["stream_audio_chunks()<br/>[pocket_tts/data/audio.py:18]"]
    end
    
    CLI_PARAMS --> CLI_APP
    CLI_APP --> LOAD_METHOD
    CLI_APP --> STATE_METHOD
    CLI_APP --> GEN_STREAM
    CLI_APP --> STREAM_FUNC
```
Sources: [pocket_tts/main.py:18-38](), [pocket_tts/data/audio.py:18]()

---

## Command Parameters

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--text` | `str` | Language default | Text content to convert to speech (`get_default_text_for_language`) |
| `--voice` | `str` | Language default | Path or URL to voice audio file for cloning (or predefined voice name) |
| `--output-path` | `str` | `"./tts_output.wav"` | Destination file path; use `"-"` for stdout |
| `--language` | `str` | `"english"` | Language model variant (e.g. `'english_2026-10'`, `'french_24l'`, `'spanish'`) |
| `--config` | `str` | `None` | Path to custom YAML model config file (incompatible with `--language`) |

The `--voice` parameter supports local file paths, HTTP/HTTPS URLs, Hugging Face `hf://` URIs, and predefined voice names from `_ORIGINS_OF_PREDEFINED_VOICES` [pocket_tts/main.py:32]().

Sources: [docs/CLI Commands/generate.md:19-23](), [pocket_tts/main.py:32]()

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--sampler-decode-steps` | `int` | `1` | Number of generation decode steps per token |
| `--temperature` | `float` | `0.3` | Sampling temperature for logits |
| `--noise-clamp` | `float` | `None` | Noise clamp value |
| `--eos-threshold` | `float` | `-4.0` | End-of-sequence detection threshold |
| `--frames-after-eos` | `int` | `None` | Audio frames to generate after EOS (each frame = 80ms) |
| `--max-tokens` | `int` | `50` | Maximum tokens per chunk for long texts |
| `--teacher-force-previous-chunk` | `bool` | `False` | Teacher-force previous chunk audio latents for long texts |

Sources: [docs/CLI Commands/generate.md:27-33]()

### System and Performance Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--device` | `str` | `"cpu"` | PyTorch compute device (`"cpu"`, `"cuda"`) |
| `--quantize` | `bool` | `False` | Apply int8 quantization to model weights |
| `--quiet`, `-q` | `bool` | `False` | Disable logging output |

Sources: [docs/CLI Commands/generate.md:37-39]()

---

## Implementation Details

### Model Loading and Initialization
The command initializes logging using `enable_logging()` [pocket_tts/main.py:31]() if not suppressed, then calls `TTSModel.load_model()` with the specified language or configuration, quantization flag, temperature, sampler decode steps, noise clamp, and EOS threshold.

Sources: [pocket_tts/main.py:31](), [docs/CLI Commands/generate.md:26-30]()

### Audio Generation Pipeline Flow

```mermaid
graph TB
    START["Start Generation"] --> LOAD_STATE["TTSModel._cached_get_state_for_audio_prompt()<br/>Extract voice conditioning"]
    LOAD_STATE --> SPLIT["Text Preprocessing<br/>split_into_best_sentences()"]
    SPLIT --> CHUNK["Chunking & Tokenization<br/>prepare_text_prompt()"]
    CHUNK --> GEN["generate_audio_stream()<br/>FlowLMModel sampling"]
    GEN --> WAV_WRITE["stream_audio_chunks()<br/>StreamingWAVWriter PCM output"]
    WAV_WRITE --> FINISH["WAV File Written"]
```
Sources: [pocket_tts/main.py:112-118](), [docs/CLI Commands/generate.md:31-33]()

---

## Output Format

The `generate` command outputs standard PCM WAV files with the following characteristics:

| Property | Value | Source |
|----------|-------|--------|
| Sample Rate | 24,000 Hz | `tts_model.config.mimi.sample_rate` |
| Channels | 1 (Mono) | Mimi decoder output |
| Bit Depth | 16-bit | `stream_audio_chunks` encoding |

If `--output-path` is set to `"-"`, the generated WAV stream is written directly to standard output `sys.stdout.buffer`.

Sources: [docs/CLI Commands/generate.md:95-103](), [.github/workflows/run-tests.yml:59]()

---

## Usage Examples

### Basic Generation and Custom Text
```bash
# Generate with default settings
pocket-tts generate

# Custom text and output path
pocket-tts generate --text "Hello, this is a custom message." --output-path "./my_audio.wav"

# French language model
pocket-tts generate --text "Bonjour tout le monde" --language french_24l --output-path "./french.wav"
```
Sources: [docs/CLI Commands/generate.md:43-54](), [docs/CLI Commands/generate.md:1-3]()

### Voice Selection
```bash
# Use voice from HuggingFace
pocket-tts generate --voice "hf://kyutai/tts-voices/jessica-jian/casual.wav"

# Use local voice audio file
pocket-tts generate --voice "./my_voice.wav"

# Use a pre-exported safetensors voice state
pocket-tts generate --voice "./my_voice.safetensors"
```
Sources: [docs/CLI Commands/generate.md:58-67]()

### Quality Tuning and Custom Config
```bash
# Higher quality (more decoding steps and higher temperature)
pocket-tts generate --sampler-decode-steps 5 --temperature 0.5 --eos-threshold -3.0

# Use a custom YAML configuration file
pocket-tts generate --config "./my_config.yaml"
```
Sources: [docs/CLI Commands/generate.md:71-93]()

---

## Testing Patterns

Integration tests for the `generate` command reside in `tests/test_cli_generate.py`. They exercise:
- Basic invocation with default parameters (`test_generate_basic_usage`) [tests/test_cli_generate.py:20-38]()
- Custom voice prompts with external URLs (`test_generate_with_custom_voice`, skipped in CI) [tests/test_cli_generate.py:41-67]()
- Custom decoding parameters, language selection, temperatures, and thresholds (`test_generate_with_custom_parameters`) [tests/test_cli_generate.py:69-101]()
- Verbose and quiet logging modes (`test_generate_verbose_mode`) [tests/test_cli_generate.py:103-114]()
- Long text input chunking (`test_generate_long_text`) [tests/test_cli_generate.py:131-149]()

Additionally, CI workflows in `.github/workflows/run-tests.yml` validate both Python CLI execution and Rust standalone binary generation.

Sources: [tests/test_cli_generate.py:1-173](), [.github/workflows/run-tests.yml:56-63]()

---

# Page: Serve Command

# Serve Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLI Commands/serve.md](docs/CLI Commands/serve.md)
- [pocket_tts/main.py](pocket_tts/main.py)

</details>



The `serve` command starts a persistent FastAPI web server that provides both a browser-based user interface and HTTP API endpoints for text-to-speech generation. Unlike the `generate` command which loads the model for each invocation, the `serve` command loads the `TTSModel` once at startup and keeps it in memory for fast subsequent requests.

This page documents the server implementation, command-line options, API endpoints, and web interface.

Sources: [pocket_tts/main.py:44-198](), [docs/CLI Commands/serve.md:1-24]()

## Command-Line Interface

The `serve` command exposes several configuration options for binding, model selection, quantization, and default voice caching.

### Command Syntax

```bash
pocket-tts serve [OPTIONS]
```

### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--host` | str | `"localhost"` | Host address to bind the server to |
| `--port` | int | `8000` | Port number to bind the server to |
| `--reload` | bool | `False` | Enable auto-reload for development |
| `--language` | str | `"english"` | Language model to load (e.g., `'english'`, `'french_24l'`) |
| `--config` | str | `None` | Path to a local `.yaml` config file (incompatible with `--language`) |
| `--default-voice` | str | `None` | Pre-loaded default voice name, URL, or local path (`.wav` or `.safetensors`) |
| `--quantize` | bool | `False` | Apply int8 quantization to reduce memory usage |

Sources: [docs/CLI Commands/serve.md:15-23]()

### Example Usage

```bash
# Start server with defaults (English model)
pocket-tts serve

# Start with a specific language model and quantization
pocket-tts serve --language french_24l --quantize

# Start with a custom default voice
pocket-tts serve --default-voice "./my_voice.safetensors"
```

Sources: [docs/CLI Commands/serve.md:28-60]()

## Server Architecture and Initialization

The server architecture centers around global state variables (`tts_model` and `default_voice_state`) defined in `pocket_tts/main.py` [pocket_tts/main.py:44-49]().

### Component Architecture Diagram

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["pocket-tts serve"]
    end

    subgraph "Global State Space"
        ModelInstance["tts_model: TTSModel<br/>[pocket_tts/main.py:46]"]
        DefaultVoice["default_voice_state: ModelState<br/>[pocket_tts/main.py:49]"]
    end

    subgraph "FastAPI Server Entity Space"
        WebApp["web_app: FastAPI<br/>[pocket_tts/main.py:51]"]
        RootRoute["root()<br/>[pocket_tts/main.py:73]"]
        HealthRoute["health()<br/>[pocket_tts/main.py:85]"]
        TTSRoute["text_to_speech()<br/>[pocket_tts/main.py:147]"]
    end

    CLI -->|"Loads model into memory"| ModelInstance
    CLI -->|"Caches default voice"| DefaultVoice
    CLI -->|"Starts uvicorn"| WebApp
    
    WebApp --> RootRoute
    WebApp --> HealthRoute
    WebApp --> TTSRoute
    
    TTSRoute -->|"Queries"| ModelInstance
    TTSRoute -->|"Falls back to"| DefaultVoice
```

Sources: [pocket_tts/main.py:44-70](), [docs/CLI Commands/serve.md:15-22]()

### Initialization Sequence

```mermaid
sequenceDiagram
    participant User as CLI Command
    participant TTS as TTSModel
    participant Server as uvicorn / FastAPI

    User->>TTS: TTSModel.load_model()
    Note over TTS: Loads FlowLMModel and MimiModel into RAM
    TTS-->>User: tts_model instance
    
    User->>TTS: Resolve default_voice_state (if specified)
    Note over TTS: Caches voice tensor prompt
    
    User->>Server: uvicorn.run(web_app)
    Note over Server: Server listens for incoming requests
```

Sources: [pocket_tts/main.py:44-49]()

## FastAPI Application and Endpoints

The web application instance `web_app` is configured with CORS middleware [pocket_tts/main.py:51-64]() to allow frontend integrations.

### GET / - Root Endpoint

The root endpoint `root()` [pocket_tts/main.py:73-82]() serves the web interface (`pocket_tts/static/index.html`) and dynamically injects the correct default text prompt retrieved via `get_default_text_for_language(origin)` [pocket_tts/main.py:81]().

Sources: [pocket_tts/main.py:73-82]()

### GET /health - Health Check

Returns a simple health status dictionary `{"status": "healthy"}` [pocket_tts/main.py:85-87]().

Sources: [pocket_tts/main.py:85-87]()

### POST /tts - Text-to-Speech Endpoint

The core generation endpoint `text_to_speech()` [pocket_tts/main.py:147-198]() accepts form parameters for text generation and voice cloning.

#### Request Parameters

*   `text` (Form): Text to convert to speech (must not be empty) [pocket_tts/main.py:149]().
*   `voice_url` (Form, optional): Built-in voice name or URL (`http://`, `https://`, `hf://`) [pocket_tts/main.py:158]().
*   `voice_wav` (UploadFile, optional): Uploaded audio file for voice cloning (mutually exclusive with `voice_url`) [pocket_tts/main.py:151]().

#### Voice Resolution Logic

The endpoint resolves the voice prompt source through a strict precedence hierarchy:
1. If `voice_url` is supplied, it validates the prefix and retrieves it via `_loaded_model()._cached_get_state_for_audio_prompt(voice_url)` [pocket_tts/main.py:168-178]().
2. If `voice_wav` is uploaded, it writes the content to a temporary file, calls `get_state_for_audio_prompt(Path(temp_file_path), truncate=True)`, and cleans up the temporary file [pocket_tts/main.py:180-195]().
3. If neither is specified, it falls back to the pre-cached `default_voice_state` [pocket_tts/main.py:196-197]().

Sources: [pocket_tts/main.py:147-198]()

## Streaming Audio Pipeline

To provide low-latency playback, the server uses a producer-consumer thread queue pattern to stream audio chunks back to the client as WAV bytes.

### Streaming Data Flow Diagram

```mermaid
graph TB
    subgraph "FastAPI Request Thread"
        TTSPoint["text_to_speech()<br/>[pocket_tts/main.py:147]"]
        GenState["generate_data_with_state()<br/>[pocket_tts/main.py:121]"]
        StreamResp["StreamingResponse<br/>audio/wav"]
    end

    subgraph "Worker Thread"
        WriteQueue["write_to_queue()<br/>[pocket_tts/main.py:90]"]
        FileLike["FileLikeToQueue<br/>[pocket_tts/main.py:98]"]
        ModelGen["tts_model.generate_audio_stream()<br/>[pocket_tts/main.py:112]"]
        StreamChunks["stream_audio_chunks()<br/>[pocket_tts/main.py:116]"]
    end

    subgraph "Thread Synchronization"
        QueueObj["Queue[bytes | None]<br/>[pocket_tts/main.py:124]"]
    end

    TTSPoint -->|"Invokes"| GenState
    GenState -->|"Spawns thread & yields"| QueueObj
    GenState -->|"Returns stream"| StreamResp
    
    WriteQueue -->|"Calls stream method"| ModelGen
    ModelGen -->|"Yields audio tensors"| StreamChunks
    StreamChunks -->|"Writes WAV bytes"| FileLike
    FileLike -->|"queue.put(data)"| QueueObj
    QueueObj -->|"queue.get()"| GenState
```

Sources: [pocket_tts/main.py:90-145]()

### Implementation Components

*   **`FileLikeToQueue`**: An inner class extending `io.IOBase` that implements `write()` by putting bytes into a thread-safe `Queue` [pocket_tts/main.py:98-110]().
*   **`write_to_queue`**: Executes in a background worker thread, invoking `model.generate_audio_stream()` and passing the file-like queue wrapper to `stream_audio_chunks()` [pocket_tts/main.py:90-119]().
*   **`generate_data_with_state`**: Manages thread creation and cleanup (including `stop.set()` on client disconnection) while yielding binary chunks from the queue [pocket_tts/main.py:121-145]().

Sources: [pocket_tts/main.py:90-145]()

## In-Memory Model Benefits

Running the server via `pocket-tts serve` provides several architectural performance advantages:
1. **Zero-Overhead Model Loading**: The ~100M parameter model is loaded into RAM once at startup [pocket_tts/main.py:67-70](), eliminating per-request loading latency.
2. **Pre-encoded Voice State Caching**: Built-in and requested voice prompts are cached via `_cached_get_state_for_audio_prompt()` [pocket_tts/main.py:178](), avoiding repeated encoding overhead.
3. **Immediate First-Token Streaming**: Audio streaming begins as soon as the first transformer frame is decoded, achieving sub-200ms time-to-first-audio.

Sources: [pocket_tts/main.py:44-70](), [pocket_tts/main.py:178]()

---

# Page: Export Voice Command

# Export Voice Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLI Commands/export_voice.md](docs/CLI Commands/export_voice.md)
- [pocket_tts/main.py](pocket_tts/main.py)

</details>



## Purpose and Scope

This page documents the `pocket-tts export-voice` command, which converts audio files into pre-computed voice state files in safetensors format. This command addresses a performance bottleneck in voice cloning: processing audio files to extract voice embeddings is computationally expensive, but loading pre-computed states from disk is fast.

For information about using voice states in audio generation, see [Voice State Management](#3.2). For the overall CLI structure, see [Command-Line Interface](#2).

**Sources:** [docs/CLI Commands/export_voice.md:1-6]()

## Overview

Voice cloning in Pocket TTS requires extracting a voice state from an audio prompt. This process involves reading the audio, encoding it through the `MimiModel`, and initializing the `FlowLMModel` KV caches.

This pipeline is slow because it requires model inference. The `export-voice` command pre-computes this entire pipeline and serializes the resulting state to a safetensors file using `export_model_state`. Subsequent loads of this safetensors file bypass all inference steps, providing nearly instantaneous voice state loading.

### Entity Mapping: Audio to Safetensors
The diagram below maps the conceptual data flow to the code entities responsible for the transformation.

```mermaid
graph LR
    subgraph "Audio Processing Entities"
        Audio["Audio File<br/>.wav, .mp3"]
        Read["audio_read()<br/>(data/audio.py)"]
        Encode["MimiModel Encoder<br/>(models/mimi.py)"]
        State["TTSModel.get_state_for_audio_prompt()<br/>(models/tts_model.py)"]
    end
    
    subgraph "Serialization Entity"
        Export["export_model_state()<br/>(models/tts_model.py)"]
        ST["Safetensors File<br/>.safetensors"]
    end
    
    Audio --> Read
    Read --> Encode
    Encode --> State
    State --> Export
    Export --> ST
    
    ST -.-> Load["TTSModel._cached_get_state_for_audio_prompt()"]
```

**Sources:** [pocket_tts/main.py:28-30](), [pocket_tts/models/tts_model.py:28-30](), [docs/CLI Commands/export_voice.md:1-6]()

## Command Syntax

### Basic Form

```bash
pocket-tts export-voice <audio-path> <export-path>
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `audio-path` | string | Yes | Path to source audio file. Supports local paths, HTTP/HTTPS URLs, and `hf://` Hugging Face URLs. |
| `export-path` | string | Yes | Output path for the `.safetensors` file. |

### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--quiet` | boolean | False | Suppress logging output except errors. |
| `--language` | string | `english` | Language variant for the model (e.g., `french_24l`, `german_24l`). |
| `--config` | string | None | Path to a local model configuration `.yaml` file. |

**Sources:** [pocket_tts/main.py:283-301](), [docs/CLI Commands/export_voice.md:17-28]()

## Command Implementation

The `export-voice` command is defined in the `cli_app` Typer application. It leverages `TTSModel.load_model` to initialize the architecture before processing the prompt.

```mermaid
graph TB
    CLI["cli_app.command('export-voice')"]
    Parse["Typer Argument Parsing"]
    LoadModel["TTSModel.load_model()"]
    GetState["TTSModel.get_state_for_audio_prompt()<br/>truncate=True"]
    Export["export_model_state()"]
    
    CLI --> Parse
    Parse --> LoadModel
    LoadModel --> GetState
    GetState --> Export
    Export --> File["Output .safetensors"]
    
    subgraph "Implementation Details"
        direction LR
        GetState -- "Processes first 30s" --> Trunc[docs/CLI Commands/export_voice.md:15]
        Export -- "Uses safetensors library" --> Save[pocket_tts/models/tts_model.py:321]
    end
```

The implementation at [pocket_tts/main.py:283-301]() follows this sequence:
1. **Model Initialization**: The `TTSModel` is loaded based on the `--language` or `--config` flags.
2. **State Extraction**: `get_state_for_audio_prompt` is called with `truncate=True`. This limits processing to the first 30 seconds of the source audio.
3. **Serialization**: `export_model_state` writes the internal dictionary of tensors to the specified path.

**Sources:** [pocket_tts/main.py:283-301](), [docs/CLI Commands/export_voice.md:15]()

## Voice State Contents

The exported safetensors file contains the pre-computed KV caches for the `FlowLMModel`. These caches store the representations of the voice prompt so the transformer doesn't have to re-encode the prompt for every generation.

The state typically includes:
- **Streaming Attention KV Caches**: Internal states for the self-attention layers.
- **Cross Attention KV Caches**: States representing the relationship between text and the voice prompt.
- **Offsets**: Integer values tracking the position in the sequence for streaming.

**Sources:** [pocket_tts/models/tts_model.py:236-250](), [pocket_tts/models/flow_lm.py:10-20]()

## Audio Format and Source Support

The `audio-path` parameter is flexible, handled by the `download_if_necessary` utility.

| Source Type | Example Prefix | Implementation |
|-------------|----------------|----------------|
| **Local File** | `/path/to/file.wav` | Direct access via `Path` |
| **HTTP/HTTPS** | `https://...` | `requests.get` with local caching in `~/.cache/pocket_tts` |
| **Hugging Face**| `hf://repo/file` | `hf_hub_download` with versioning support |

The system supports formats recognized by the underlying audio library, including `.wav`, `.mp3`, `.flac`, and `.m4a`.

**Sources:** [pocket_tts/utils/utils.py:90-114](), [docs/CLI Commands/export_voice.md:21]()

## Usage Examples

### Converting a Local Recording
```bash
pocket-tts export-voice ./my_voice_sample.mp3 ./my_voice.safetensors
```

### Using a Remote Voice for Faster Local Generation
```bash
# 1. Export the remote file once
pocket-tts export-voice hf://kyutai/tts-voices/alba-mackenna/casual.wav ./alba.safetensors

# 2. Use the .safetensors file in generation (instant load)
pocket-tts generate --text "Ready to start." --voice ./alba.safetensors
```

**Sources:** [docs/CLI Commands/export_voice.md:32-40]()

## Performance Characteristics

| Input Method | Initialization Speed | CPU Impact |
|--------------|----------------------|------------|
| **Audio File** | Slow (~seconds) | High (Mimi Encoder + FlowLM projection) |
| **Safetensors**| Near-Instant | Low (Disk I/O + Tensor load) |

Loading a voice from an audio file requires the CPU to run the encoder and projector. For a 30-second prompt, this can take several seconds on standard CPUs. Safetensors files are loaded directly into memory, reducing this to milliseconds.

**Sources:** [docs/CLI Commands/export_voice.md:3-6](), [pocket_tts/main.py:155-168]()

## Integration with Generation Pipeline

The `TTSModel` class handles the transparent loading of these files. When `get_state_for_audio_prompt` is called with a path ending in `.safetensors`, it skips the audio processing pipeline and uses `load_file` from the safetensors library.

```mermaid
graph TB
    Input["Voice Input Path"]
    Check{".safetensors?"}
    LoadST["load_file()<br/>(safetensors)"]
    ProcessAudio["audio_read() + Mimi Encoding"]
    Return["Voice State Dictionary"]

    Input --> Check
    Check -- Yes --> LoadST
    Check -- No --> ProcessAudio
    LoadST --> Return
    ProcessAudio --> Return
```

**Sources:** [pocket_tts/models/tts_model.py:252-260](), [pocket_tts/main.py:155-170]()

## Python API Equivalent

For developers building applications, the `export-voice` logic can be replicated using the following symbols:

```python
from pocket_tts.models.tts_model import TTSModel, export_model_state

# Initialize model
model = TTSModel.load_model(language="english")

# Extract state from audio (computational)
state = model.get_state_for_audio_prompt("input.wav", truncate=True)

# Save for future fast loading
export_model_state(state, "voice.safetensors")
```

**Sources:** [scripts/generate_default_voices.py:8-14](), [pocket_tts/models/tts_model.py:316-322]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API Reference/python-api.md](docs/API Reference/python-api.md)
- [pocket_tts/__init__.py](pocket_tts/__init__.py)
- [pocket_tts/data/audio_utils.py](pocket_tts/data/audio_utils.py)
- [pocket_tts/models/model_state.py](pocket_tts/models/model_state.py)
- [pocket_tts/modules/rope.py](pocket_tts/modules/rope.py)
- [pocket_tts/modules/stateful_module.py](pocket_tts/modules/stateful_module.py)
- [tests/test_end_on_pause.py](tests/test_end_on_pause.py)
- [tests/test_python_api.py](tests/test_python_api.py)

</details>



The Pocket TTS Python API provides a programmatic interface for integrating CPU-based text-to-speech generation into Python applications. This page introduces the public API surface, import structure, basic usage patterns, and advantages over the command-line interface. 

For comprehensive method documentation, see [TTSModel Class](#3.1). For voice cloning and prompt state handling, see [Voice State Management](#3.2). For generation parameters, streaming, and execution details, see [Audio Generation](#3.3).

## Public API Surface and Imports

The `pocket_tts` package exports a minimal public API surface consisting primarily of the core model class and state utilities.

```mermaid
graph LR
    subgraph "pocket_tts Package"
        INIT["pocket_tts/__init__.py<br/>__all__ = ['TTSModel', 'export_model_state']"]
        
        TTSMODEL["TTSModel<br/>(pocket_tts/models/tts_model.py)"]
        EXPORT["export_model_state<br/>(pocket_tts/models/model_state.py)"]
        
        INIT --> TTSMODEL
        INIT --> EXPORT
    end
    
    subgraph "User Code"
        IMPORT["from pocket_tts import TTSModel, export_model_state"]
    end
    
    IMPORT -.imports.-> INIT
```

**Sources:** [pocket_tts/__init__.py:1-12](), [tests/test_python_api.py:8-13]()

## Installation and Quick Start

The Python package can be installed via standard package managers and provides a simple three-step workflow: loading the model, obtaining a voice state, and generating audio tensors.

```python
from pocket_tts import TTSModel
import scipy.io.wavfile

# Step 1: Load the model
tts_model = TTSModel.load_model()

# Step 2: Get voice state from an audio prompt or preset
voice_state = tts_model.get_state_for_audio_prompt("hf://kyutai/tts-voices/alba-mackenna/casual.wav")

# Step 3: Generate audio tensor
audio = tts_model.generate_audio(voice_state, "Hello world, this is a test.")

# Save output
scipy.io.wavfile.write("output.wav", tts_model.sample_rate, audio.numpy())
```

**Sources:** [docs/API Reference/python-api.md:5-30]()

## Main Sub-Topics

### TTSModel Class

The `TTSModel` class serves as the main entry point for loading models, inspecting device properties, and invoking generation routines. It manages both the underlying language model (`FlowLMModel`) and audio codec (`MimiModel`).

For details, see [TTSModel Class](#3.1).

**Sources:** [docs/API Reference/python-api.md:34-92](), [tests/test_python_api.py:16-26]()

### Voice State Management

Voice conditioning states represent speaker characteristics and acoustic context. These states can be extracted from reference audio files, downloaded via `hf://` URLs, or loaded directly from `.safetensors` files to bypass expensive encoding steps.

For details, see [Voice State Management](#3.2).

**Sources:** [docs/API Reference/python-api.md:96-126](), [pocket_tts/models/model_state.py:1-49]()

### Audio Generation

Generation can be executed either as a complete blocking call via `generate_audio()` or as an iterator via `generate_audio_stream()` for incremental chunk processing and low-latency playback.

For details, see [Audio Generation](#3.3).

**Sources:** [docs/API Reference/python-api.md:128-177]()

## Advantages Over CLI

Using the Python API directly provides several performance and architectural benefits over invoking the command-line interface:

1. **In-Memory Persistence:** The model stays loaded in memory across multiple inference requests, avoiding repeated startup and initialization latency.
2. **State Caching:** Processed voice states and `.safetensors` files can be cached to eliminate redundant acoustic encoding overhead.
3. **Direct Tensor Access:** Output audio is returned as a 1D `torch.Tensor`, enabling immediate stream handling, audio manipulation, or neural network pipeline integration.

**Sources:** [docs/API Reference/python-api.md:212-253](), [pocket_tts/models/tts_model.py:43]()

---

# Page: TTSModel Class

# TTSModel Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/API Reference/python-api.md](docs/API Reference/python-api.md)
- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation for the `TTSModel` class defined in `pocket_tts/models/tts_model.py`, which serves as the primary orchestrator for text-to-speech generation in Pocket TTS. The `TTSModel` class coordinates the interaction between the Flow Language Model (`FlowLMModel`) for latent sequence generation and the Mimi audio codec (`build_mimi`) for encoding and decoding audio.

The `TTSModel` is optimized for CPU inference, supporting both complete audio generation via `generate_audio()` and low-latency real-time streaming via `generate_audio_stream()` using a multithreaded architecture.

Sources: [pocket_tts/models/tts_model.py:62-90](), [docs/API Reference/python-api.md:34-36]()

---

## Class Structure and Components

### TTSModel Architecture and Code Mapping

The `TTSModel` class inherits from `torch.nn.Module` and wraps the core neural network components responsible for text-to-speech synthesis.

```mermaid
classDiagram
    class TTSModel {
        +FlowLMModel flow_lm
        +MimiModel mimi
        +int max_decoder_frames_per_call
        +float temp
        +int sampler_decode_steps
        +float|None noise_clamp
        +float eos_threshold
        +Config config
        +bool has_voice_cloning
        +Path|None origin
        +device() torch.device
        +sample_rate() int
        +_from_pydantic_config() Self
        +load_training_checkpoint() None
        +get_state_for_audio_prompt() dict
        +generate_audio() torch.Tensor
        +generate_audio_stream() Generator
    }
    
    class FlowLMModel {
        +StreamingTransformer backbone
        +LUTConditioner conditioner
        +_sample_next_latent() tuple
    }
    
    class MimiModel {
        +SEANetEncoder encoder
        +SEANetDecoder decoder
        +encode_to_latent() Tensor
        +decode_from_latent() Tensor
    }
    
    class Config {
        +FlowLMConfig flow_lm
        +MimiConfig mimi
        +str weights_path
    }
    
    TTSModel --> FlowLMModel : "contains self.flow_lm"
    TTSModel --> MimiModel : "contains self.mimi"
    TTSModel --> Config : "uses self.config"
```

Sources: [pocket_tts/models/tts_model.py:84-127](), [pocket_tts/models/flow_lm.py:18-34](), [pocket_tts/models/mimi.py:12-32]()

---

## Initialization and Model Loading

### load_model() and Configuration Flow

The model is instantiated through factory methods that parse pydantic configuration objects (`Config`) and load safetensors weights via utility functions.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LoadModel as "TTSModel.load_model()"
    participant LoadConfig as "load_config()"
    participant FromConfig as "TTSModel._from_pydantic_config()"
    participant FlowLM as "FlowLMModel.from_pydantic_config()"
    participant Download as "download_if_necessary()"
    
    User->>LoadModel: "load_model(language, config, ...)"
    LoadModel->>LoadConfig: "load_config(language or config)"
    LoadConfig-->>LoadModel: "Config instance"
    LoadModel->>FromConfig: "_from_pydantic_config(config, ...)"
    FromConfig->>FlowLM: "FlowLMModel.from_pydantic_config(...)"
    FromConfig->>Download: "download_if_necessary(config.weights_path)"
    Download-->>FromConfig: "Local safetensors path"
    FromConfig-->>LoadModel: "TTSModel instance"
    LoadModel-->>User: "Initialized model on CPU"
```

Sources: [pocket_tts/models/tts_model.py:137-166](), [docs/API Reference/python-api.md:40-54]()

### Internal Initialization Methods

- **`_from_pydantic_config()`**: Constructs the `FlowLMModel` architecture from pydantic config settings and instantiates the `TTSModel` wrapper [pocket_tts/models/tts_model.py:137-166]().
- **`load_training_checkpoint()`**: Loads custom training weights from `.pt` or checkpoint files into a config-built model, updating speaker projection weights and parameter states [pocket_tts/models/tts_model.py:170-183]().

Sources: [pocket_tts/models/tts_model.py:137-183]()

---

## Properties

### device Property

Returns the `torch.device` where the model's parameters reside by inspecting the first parameter of the module [pocket_tts/models/tts_model.py:128-130]().

### sample_rate Property

Returns the integer audio sample rate (e.g., 24000 Hz) defined in the underlying Mimi configuration (`self.config.mimi.sample_rate`) [pocket_tts/models/tts_model.py:132-134]().

Sources: [pocket_tts/models/tts_model.py:128-134](), [docs/API Reference/python-api.md:71-92]()

---

## Core Public Methods

### get_state_for_audio_prompt()

Extracts and returns the model state dictionary for voice cloning given an audio conditioning source (file path, URL, predefined voice, or tensor) [docs/API Reference/python-api.md:96-105]().

```mermaid
flowchart TD
    Start["TTSModel.get_state_for_audio_prompt()"]
    CheckInput{"audio_conditioning type?"}
    Predefined["Predefined voice name string"]
    PathOrURL["Path or URL string"]
    TensorInput["torch.Tensor"]
    
    GetVoice["get_predefined_voice()"]
    CheckCloning{"has_voice_cloning?"}
    Download["download_if_necessary()"]
    ReadAudio["audio_read() & convert_audio()"]
    
    Encode["_encode_audio() via Mimi"]
    InitStates["init_states(flow_lm)"]
    RunFlow["_run_flow_lm_and_increment_step()"]
    Result["Return model_state dict"]
    
    Start --> CheckInput
    CheckInput -->|"Predefined key"| Predefined
    CheckInput -->|"Path/URL"| PathOrURL
    CheckInput -->|"Tensor"| TensorInput
    
    Predefined --> GetVoice --> Encode
    PathOrURL --> CheckCloning
    CheckCloning -->|True| Download --> ReadAudio --> TensorInput
    CheckCloning -->|False| RaiseError["Raise VOICE_CLONING_UNSUPPORTED"]
    TensorInput --> Encode
    
    Encode --> InitStates --> RunFlow --> Result
```

Sources: [pocket_tts/models/tts_model.py:74-81](), [pocket_tts/models/tts_model.py:601-680](), [docs/API Reference/python-api.md:96-126]()

### generate_audio() and generate_audio_stream()

- **`generate_audio()`**: Orchestrates complete speech generation from text input and a `model_state` dict, returning a 1D `torch.Tensor` of audio samples [docs/API Reference/python-api.md:128-141]().
- **`generate_audio_stream()`**: Yields 1D audio chunk tensors incrementally as they are generated by the background decoder thread, supporting cancellation via a `threading.Event` `stop` argument [docs/API Reference/python-api.md:158-167]().

Sources: [docs/API Reference/python-api.md:128-179]()

---

## Internal Architecture & Multithreaded Streaming

Audio generation relies on a producer-consumer thread design to decouple the autoregressive latent generation (`FlowLMModel`) from the audio decoding (`MimiModel`).

| Thread Role | Associated Functions / Queues | Description |
|-------------|-------------------------------|-------------|
| **Main Thread** | `generate_audio_stream()`, `ResultQueue` | Yields generated audio chunks to the caller. |
| **Generation Thread** | `_autoregressive_generation()`, `LatentQueue` | Runs FlowLM to generate latent frames sequentially. |
| **Decoder Thread** | `_decode_audio_worker()` | Consumes latent frames from queue and decodes them to PCM audio via Mimi. |

Sources: [pocket_tts/models/tts_model.py:61-63](), [pocket_tts/models/tts_model.py:311-345](), [pocket_tts/models/tts_model.py:466-593]()

---

## State Management

`TTSModel` uses `StatefulModule` mechanisms to manage KV caches and positional states across streaming steps:
- **`stamp_state_names()`**: Assigns absolute module path names to stateful sub-modules for state dict indexing [pocket_tts/models/tts_model.py:66-72]().
- **State Copying**: When `copy_state=True`, the model state dictionary is deep-copied before inference runs to prevent side effects across multiple calls [docs/API Reference/python-api.md:137-138]().

Sources: [pocket_tts/models/tts_model.py:35-40](), [pocket_tts/models/tts_model.py:66-72]()

---

# Page: Voice State Management

# Voice State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)
- [pocket_tts/static/index.html](pocket_tts/static/index.html)
- [pocket_tts/utils/utils.py](pocket_tts/utils/utils.py)
- [scripts/generate_default_voices.py](scripts/generate_default_voices.py)

</details>



This document explains voice state management in Pocket TTS, covering how voice characteristics are captured, stored, and reused for text-to-speech generation. Voice states enable voice cloning and speaker consistency across multiple generations.

For information about using voice states in audio generation, see [Audio Generation](#3.3). For details on the underlying streaming architecture and state management, see [Streaming Architecture](#5.3).

## Overview

A **voice state** is a model state dictionary that encapsulates the acoustic characteristics (speaker voice, style, prosody) of an audio prompt. Voice states serve two primary purposes:

1. **Voice Cloning**: Capture characteristics from an audio sample to generate speech in that voice.
2. **State Reuse**: Cache speaker information to avoid reprocessing the same voice prompt multiple times.

Voice states are created by encoding audio through the `MimiModel` compression model and projecting it into the `FlowLMModel` latent space, then using this conditioning to initialize the model's hidden states via `init_states`.

Sources: [pocket_tts/models/tts_model.py:555-633](), [pocket_tts/models/tts_model.py:31-32]()

## Voice State Creation Flow

The following diagram illustrates how different input types are processed to create a voice state:

```mermaid
graph TB
    subgraph "Input Sources"
        PATH["Path object<br/>(local audio file)"]
        STR_URL["str<br/>(http://, https://, hf://)"]
        STR_PRED["str<br/>(predefined voice name)"]
        TENSOR["torch.Tensor<br/>(pre-loaded audio)"]
    end
    
    subgraph "TTSModel.get_state_for_audio_prompt()"
        CHECK_PRED{"Is predefined<br/>voice name?"}
        CHECK_VC{"has_voice_cloning?"}
        DOWNLOAD["download_if_necessary()"]
        READ["audio_read()"]
        CONVERT["convert_audio()<br/>(resample to 24kHz)"]
        TRUNCATE{"truncate=True?"}
        LIMIT["Limit to 30 seconds"]
    end
    
    subgraph "Encoding Pipeline"
        ENCODE["_encode_audio()"]
        MIMI_ENC["mimi.encode_to_latent()"]
        PROJ["F.linear(latents,<br/>speaker_proj_weight)"]
    end
    
    subgraph "State Initialization"
        INIT["init_states(flow_lm)"]
        PROMPT["_run_flow_lm_and_increment_step()<br/>(audio_conditioning=prompt)"]
        STATE["model_state dict"]
    end
    
    PATH --> CHECK_PRED
    STR_URL --> CHECK_PRED
    STR_PRED --> CHECK_PRED
    TENSOR --> ENCODE
    
    CHECK_PRED -->|Yes| DOWNLOAD
    CHECK_PRED -->|No| CHECK_VC
    CHECK_VC -->|No| ERROR["Raise ValueError"]
    CHECK_VC -->|Yes| DOWNLOAD
    DOWNLOAD --> READ
    
    READ --> CONVERT
    CONVERT --> TRUNCATE
    TRUNCATE -->|Yes| LIMIT
    TRUNCATE -->|No| ENCODE
    LIMIT --> ENCODE
    
    ENCODE --> MIMI_ENC
    MIMI_ENC --> PROJ
    PROJ --> INIT
    
    INIT --> PROMPT
    PROMPT --> STATE
```

Sources: [pocket_tts/models/tts_model.py:555-633](), [pocket_tts/utils/utils.py:106-129]()

## Creating Voice States

### Method Signature

The primary method for creating voice states is `TTSModel.get_state_for_audio_prompt()`:

```python
def get_state_for_audio_prompt(
    self, 
    audio_conditioning: Path | str | torch.Tensor, 
    truncate: bool = False
) -> dict
```

This method accepts multiple input types and returns a model state dictionary ready for generation.

Sources: [pocket_tts/models/tts_model.py:555-557]()

### Input Type Handling

The method handles four distinct input types:

| Input Type | Example | Processing |
|------------|---------|------------|
| Predefined voice name | `"alba"` | Loads pre-encoded embedding from safetensors via `get_predefined_voice()` |
| Local file path | `Path("voice.wav")` | Reads audio file and encodes |
| HTTP/HTTPS URL | `"https://example.com/voice.wav"` | Downloads, caches, reads, and encodes |
| Hugging Face URL | `"hf://org/repo/file.wav"` | Downloads via `hf_hub_download()`, reads, and encodes |
| torch.Tensor | `torch.randn(1, 24000)` | Directly encodes (must be at correct sample rate) |

Sources: [pocket_tts/models/tts_model.py:591-621](), [pocket_tts/utils/utils.py:50-52](), [pocket_tts/utils/utils.py:106-129]()

### From Predefined Voices

When a predefined voice name is provided, the system loads a pre-encoded audio prompt embedding. These are defined in `_ORIGINS_OF_PREDEFINED_VOICES`.

```mermaid
sequenceDiagram
    participant User
    participant TTSModel as TTSModel
    participant PREDEFINED_VOICES as _ORIGINS_OF_PREDEFINED_VOICES
    participant download_if_necessary as download_if_necessary
    participant safetensors as safetensors
    
    User->>TTSModel: get_state_for_audio_prompt("alba")
    TTSModel->>PREDEFINED_VOICES: get_predefined_voice("en", "alba")
    PREDEFINED_VOICES-->>TTSModel: hf://kyutai/pocket-tts-without-voice-cloning/.../alba.safetensors
    TTSModel->>download_if_necessary: Download safetensors file
    download_if_necessary->>safetensors: hf_hub_download()
    safetensors-->>download_if_necessary: Path to cached file
    download_if_necessary-->>TTSModel: Local path
    TTSModel->>safetensors: load_file()["audio_prompt"]
    safetensors-->>TTSModel: Pre-encoded tensor (1, seq_len, 1024)
    TTSModel->>TTSModel: init_states() + prompt with conditioning
    TTSModel-->>User: model_state dict
```

This path bypasses audio encoding entirely, as the embeddings are pre-computed and stored in safetensors format.

Sources: [pocket_tts/models/tts_model.py:591-593](), [pocket_tts/utils/utils.py:19-47](), [pocket_tts/utils/utils.py:50-52]()

### From Audio Files or URLs

For audio input (files, URLs, or tensors), the system performs full audio encoding:

```mermaid
graph LR
    subgraph "Audio Processing"
        INPUT["Audio Input<br/>(any format)"]
        READ["audio_read()<br/>Load audio + sample rate"]
        RESAMPLE["convert_audio()<br/>Resample to 24kHz mono"]
        TRUNC{"truncate?"}
        LIMIT["Limit to 30s<br/>(720,000 samples)"]
    end
    
    subgraph "Encoding"
        MIMI_ENC["mimi.encode_to_latent()<br/>SEANet encoder"]
        LATENTS["Latent codes<br/>(batch, seq, 512)"]
        TRANSPOSE["transpose(-1, -2)"]
        PROJECT["F.linear(latents,<br/>speaker_proj_weight)<br/>512 → 1024"]
        CONDITIONING["Audio conditioning<br/>(1, seq, 1024)"]
    end
    
    INPUT --> READ
    READ --> RESAMPLE
    RESAMPLE --> TRUNC
    TRUNC -->|No| MIMI_ENC
    TRUNC -->|Yes| LIMIT
    LIMIT --> MIMI_ENC
    MIMI_ENC --> LATENTS
    LATENTS --> TRANSPOSE
    TRANSPOSE --> PROJECT
    PROJECT --> CONDITIONING
```

The encoding process:
1. **Audio Loading**: Read audio file and extract sample rate via `audio_read()` [pocket_tts/models/tts_model.py:608]().
2. **Resampling**: Convert to 24kHz mono using `convert_audio()` [pocket_tts/models/tts_model.py:616-618]().
3. **Truncation** (optional): Limit to 30 seconds (720,000 samples at 24kHz) [pocket_tts/models/tts_model.py:610-614]().
4. **Mimi Encoding**: Encode through SEANet encoder to latents [pocket_tts/models/tts_model.py:259]().
5. **Projection**: Project to FlowLM dimensions using `speaker_proj_weight` [pocket_tts/models/tts_model.py:261]().

Sources: [pocket_tts/models/tts_model.py:258-262](), [pocket_tts/models/tts_model.py:604-621]()

## Voice State Architecture

### State Structure

A voice state is a dictionary containing the `FlowLMModel` internal state after conditioning on the audio prompt:

```mermaid
graph TB
    subgraph "Voice State Dictionary"
        STATE["model_state"]
        CURRENT_END["current_end<br/>(position counter)"]
        CACHE["StreamingTransformer caches<br/>(KV caches per layer)"]
    end
    
    subgraph "Initialization"
        INIT["init_states(flow_lm,<br/>batch_size=1,<br/>sequence_length=1000)"]
        EMPTY["Empty state<br/>(position=0, empty caches)"]
    end
    
    subgraph "Conditioning"
        PROMPT_AUDIO["audio_conditioning<br/>(1, seq_len, 1024)"]
        RUN["_run_flow_lm_and_increment_step()"]
        INCREMENT["Increment position by seq_len"]
        POPULATED["Conditioned state<br/>(KV caches contain voice info)"]
    end
    
    INIT --> EMPTY
    EMPTY --> STATE
    PROMPT_AUDIO --> RUN
    RUN --> INCREMENT
    INCREMENT --> POPULATED
    POPULATED --> STATE
    STATE --> CURRENT_END
    STATE --> CACHE
```

The state contains:
- **`current_end`**: Position counter tracking how many tokens/frames have been processed.
- **KV Caches**: Key-value caches for each transformer layer, storing the encoded audio prompt representations.

Sources: [pocket_tts/models/tts_model.py:628-632](), [pocket_tts/modules/stateful_module.py:7-16]()

### Encoding Implementation

The `_encode_audio()` method performs the core encoding transformation:

```python
# From pocket_tts/models/tts_model.py:258-262
def _encode_audio(self, audio: torch.Tensor) -> torch.Tensor:
    encoded = self.mimi.encode_to_latent(audio)
    latents = encoded.transpose(-1, -2).to(torch.float32)
    conditioning = F.linear(latents, self.flow_lm.speaker_proj_weight)
    return conditioning
```

Sources: [pocket_tts/models/tts_model.py:258-262]()

## Export and Import Operations

Voice states can be exported to disk as `.safetensors` files for fast loading in future sessions without re-encoding.

### Exporting Voice States

The `export_model_state` function handles saving the state:

```python
# From pocket_tts/models/tts_model.py:636-638
def export_model_state(model_state: dict, path: str | Path):
    path = Path(path)
    safetensors.torch.save_file(model_state["audio_prompt"], path)
```

This extracts the `audio_prompt` embedding and saves it. Note that it saves the raw embedding, which `get_state_for_audio_prompt` knows how to load back.

Sources: [pocket_tts/models/tts_model.py:636-638](), [scripts/generate_default_voices.py:17-19]()

### Importing Voice States

To import a saved state, pass the path to the `.safetensors` file to `get_state_for_audio_prompt()`:

```python
# From scripts/generate_default_voices.py:21
model_state_copy = model.get_state_for_audio_prompt(dest)
```

The model detects the `.safetensors` extension and loads the pre-computed embedding directly.

Sources: [pocket_tts/models/tts_model.py:591-593](), [scripts/generate_default_voices.py:21]()

## Caching Strategy

### LRU Cache

Pocket TTS implements LRU caching for voice states to avoid redundant encoding:

```python
# From pocket_tts/models/tts_model.py:548-552
@lru_cache(maxsize=2)
def _cached_get_state_for_audio_prompt(
    self, audio_conditioning: Path | str | torch.Tensor, truncate: bool = False
) -> dict:
    return self.get_state_for_audio_prompt(audio_conditioning, truncate)
```

Sources: [pocket_tts/models/tts_model.py:548-552]()

### Download Caching

Separate from the voice state LRU cache, downloaded audio files are cached in `~/.cache/pocket_tts`:

```python
# From pocket_tts/utils/utils.py:106-116
def download_if_necessary(file_path: str) -> Path:
    if file_path.startswith("http://") or file_path.startswith("https://"):
        cache_dir = make_cache_directory()
        # ... hash and check cache ...
```

Sources: [pocket_tts/utils/utils.py:54-57](), [pocket_tts/utils/utils.py:106-116]()

## Performance Considerations

### Encoding Timing

The voice encoding process is instrumented with `display_execution_time`:

```python
# From pocket_tts/models/tts_model.py:620-621
with display_execution_time("Encoding audio prompt"):
    prompt = self._encode_audio(audio_conditioning.unsqueeze(0).to(self.device))
```

Sources: [pocket_tts/models/tts_model.py:620-632](), [pocket_tts/utils/utils.py:80-104]()

### Memory Considerations

Voice states contain KV caches preallocated via `init_states`:

```python
# From pocket_tts/models/tts_model.py:628
model_state = init_states(self.flow_lm, batch_size=1, sequence_length=1000)
```

Sources: [pocket_tts/models/tts_model.py:628](), [pocket_tts/modules/stateful_module.py:35-40]()

---

# Page: Audio Generation

# Audio Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)
- [tests/test_generation_regressions.py](tests/test_generation_regressions.py)
- [tests/test_serve_default_voice.py](tests/test_serve_default_voice.py)
- [tests/test_streaming_cancellation.py](tests/test_streaming_cancellation.py)

</details>



This page documents how to generate audio using the Python API after loading a model and creating a voice state. It covers both complete audio generation and streaming generation, the underlying pipeline architecture, teacher forcing behavior, cancellation handling, and best practices.

For information about loading the model and creating voice states, see [TTSModel Class](#3.1) and [Voice State Management](#3.2). For details on the internal transformer and codec architectures, see [FlowLMModel](#5.1), [MimiModel](#5.2), and [Streaming Architecture](#5.3).

Sources: [pocket_tts/models/tts_model.py:301-410]()

---

## Complete vs. Streaming Generation

`TTSModel` provides two primary generation interfaces: `generate_audio()` for complete audio output and `generate_audio_stream()` for incremental streaming.

### Complete Audio Generation: `generate_audio()`
The `generate_audio()` method invokes the streaming generator internally, consumes all yielded chunks, and concatenates them into a single 1D `torch.Tensor` of PCM audio at the model's sample rate (`24000` Hz).

```python
def generate_audio(
    self,
    model_state: dict[str, Any],
    text_to_generate: str,
    frames_after_eos: int | None = None,
    copy_state: bool = True,
) -> torch.Tensor
```

Sources: [pocket_tts/models/tts_model.py:301-349]()

### Streaming Audio Generation: `generate_audio_stream()`
The `generate_audio_stream()` method yields 1D `torch.Tensor` chunks as soon as decoder frames are ready, allowing low-latency playback or real-time processing.

```python
def generate_audio_stream(
    self,
    model_state: dict[str, Any],
    text_to_generate: str,
    frames_after_eos: int | None = None,
    copy_state: bool = True,
    stop: threading.Event | None = None,
) -> Iterator[torch.Tensor]
```

- **Latency:** First chunk is available in ~200ms; subsequent chunks arrive every ~80ms (12.5 Hz latent frame rate).
- **Speed:** Generates at approximately 6x real-time performance on modern CPUs.

Sources: [pocket_tts/models/tts_model.py:351-410](), [pocket_tts/models/tts_model.py:84-93]()

---

## Generation Parameters and Cancellation

### Parameters
- `model_state: dict[str, Any]`: The active model state dictionary containing key-value caches and sequence positions, returned by `get_state_for_audio_prompt()`.
- `text_to_generate: str`: The input text string to synthesize.
- `frames_after_eos: int | None`: Number of trailing latent frames generated after end-of-sentence (EOS) detection. If `None`, defaults depend on text length (e.g., 5 frames for short text chunks) [tests/test_generation_regressions.py:59-60]().
- `copy_state: bool`: When `True` (default), deep-copies `model_state` so the original state remains pristine for subsequent generations.
- `stop: threading.Event | None`: An optional threading event that, when set (`stop.set()`), aborts the autoregressive loop and terminates generation early [tests/test_streaming_cancellation.py:41-55]().

Sources: [pocket_tts/models/tts_model.py:301-410](), [tests/test_streaming_cancellation.py:41-55]()

---

## Pipeline Architecture and Multithreading

Audio generation bridges natural language prompts to neural codec latents and PCM waveforms using a concurrent multi-threaded producer-consumer pipeline (`_autoregressive_generation` and `_decode_audio_worker`).

### Pipeline Architecture Diagram

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    UserPrompt["UserInputText"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    API["TTSModel.generate_audio_stream()"]
    GenThread["_autoregressive_generation()"]
    LatQ["latents_queue: queue.Queue"]
    DecThread["_decode_audio_worker()"]
    ResQ["result_queue: queue.Queue"]
    Mimi["MimiModel.decode_from_latent()"]
    end

    UserPrompt --> API
    API --> GenThread
    API --> DecThread
    GenThread -->|"puts latent frames"| LatQ
    LatQ -->|"gets latent frames"| DecThread
    DecThread --> Mimi
    Mimi -->|"puts ('chunk', audio)"| ResQ
    ResQ -->|"yields torch.Tensor"| API

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
Sources: [pocket_tts/models/tts_model.py:264-298](), [pocket_tts/models/tts_model.py:477-546]()

---

## Text Processing, Chunking, and Teacher Forcing

Long inputs are split into smaller sentences, normalized via `prepare_text_prompt()`, and processed across chunks. Decoder warmup frames are utilized to ensure smooth phase continuity between sequential chunks.

### Text Processing & Chunking Diagram

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    RawText["RawLongInputText"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    Split["split_into_best_sentences()"]
    Prep["prepare_text_prompt()"]
    Tokenize["SentencePieceTokenizer"]
    Flow["_run_flow_lm_and_increment_step()"]
    DecoderWarmup["_DECODER_WARMUP_FRAMES (12 frames)"]
    end

    RawText --> Split
    Split --> Prep
    Prep --> Tokenize
    Tokenize --> Flow
    Flow --> DecoderWarmup

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
Sources: [pocket_tts/models/tts_model.py:84-93](), [pocket_tts/models/tts_model.py:636-713]()

---

## Code Symbol Reference

### Main Generation Methods
- `TTSModel.generate_audio()`: [pocket_tts/models/tts_model.py:301-349]()
- `TTSModel.generate_audio_stream()`: [pocket_tts/models/tts_model.py:351-410]()
- `TTSModel._generate_audio_stream_short_text()`: [pocket_tts/models/tts_model.py:412-476]()
- `TTSModel._autoregressive_generation()`: [pocket_tts/models/tts_model.py:512-546]()
- `TTSModel._decode_audio_worker()`: [pocket_tts/models/tts_model.py:264-298]()

### Text Processing and Utilities
- `prepare_text_prompt()`: [pocket_tts/models/tts_model.py:636-661]()
- `split_into_best_sentences()`: [pocket_tts/models/tts_model.py:664-713]()

Sources: [pocket_tts/models/tts_model.py:264-713]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/main.py](pocket_tts/main.py)
- [pocket_tts/static/index.html](pocket_tts/static/index.html)
- [scripts/generate_default_voices.py](scripts/generate_default_voices.py)

</details>



## Purpose and Scope

The web interface provides a browser-based user interface for interactive text-to-speech generation with real-time audio streaming. This page documents the web application's architecture, including both the FastAPI backend server and the HTML/JavaScript frontend.

For information about starting the web server from the command line, see [Serve Command](#2.2). For detailed technical information about the client-side streaming audio player implementation, see [StreamingWavPlayer](#4.1), and for audio reading/writing utilities, see [Audio I/O and Formats](#4.2).

Sources: [pocket_tts/static/index.html:1-167](), [pocket_tts/main.py:1-198]()

## Architecture Overview

The web interface consists of two main components:

1. **Backend**: FastAPI server serving both the static HTML interface and the TTS generation API.
2. **Frontend**: Single-page HTML application with JavaScript for user interaction and streaming audio playback.

### Code-to-System Mapping

The following diagram bridges the high-level system components with the specific code entities that implement them.

```mermaid
graph TB
    subgraph "BrowserClient [pocket_tts/static/index.html]"
        HTML["index.html"]
        JS["generateAudio"]
        SWP["StreamingWavPlayer"]
        UI["Tailwind CSS"]
    end
    
    subgraph "FastAPIServer [pocket_tts/main.py]"
        ROOT["root"]
        HEALTH["health"]
        TTS_EP["text_to_speech"]
    end
    
    subgraph "BackendState [pocket_tts/main.py]"
        TTS_MODEL["tts_model"]
    end
    
    subgraph "GenerationPipeline [pocket_tts/main.py]"
        QUEUE["Queue"]
        WRITER["write_to_queue"]
        GENERATOR["generate_data_with_state"]
    end
    
    HTML --> UI
    UI --> JS
    JS --> TTS_EP
    
    TTS_EP --> TTS_MODEL
    TTS_EP --> GENERATOR
    GENERATOR --> QUEUE
    QUEUE --> WRITER
    WRITER --> TTS_MODEL
    
    TTS_EP --> SWP
```

Sources: [pocket_tts/main.py:44-181](), [pocket_tts/static/index.html:115-167]()

## Backend: FastAPI Server

### Server Configuration

The FastAPI application is initialized in [pocket_tts/main.py:51-64]() with CORS middleware to allow cross-origin requests from specific domains:

| Configuration | Value |
|--------------|-------|
| Application name | `Kyutai Pocket TTS API` |
| Allowed origins | `localhost:3000`, `pod1-10007.internal.kyutai.org`, `kyutai.org` |
| CORS credentials | Enabled |
| Default host | `localhost` |
| Default port | `8000` |

Sources: [pocket_tts/main.py:51-64]()

### Endpoints

The server exposes three HTTP endpoints:

#### GET / (root)
Serves the static `index.html` file from [pocket_tts/static/index.html](). It dynamically replaces the `DEFAULT_TEXT_PROMPT` placeholder based on the loaded model's language [pocket_tts/main.py:73-82]().

#### GET /health (health)
Returns a simple health check response `{"status": "healthy"}` [pocket_tts/main.py:85-87]().

#### POST /tts (text_to_speech)
The main TTS generation endpoint. It handles text input and voice selection (via URL or file upload). It returns a `StreamingResponse` that yields WAV data in real-time [pocket_tts/main.py:147-198]().

Sources: [pocket_tts/main.py:73-198]()

### Audio Streaming Implementation

The server uses a multi-threaded approach to bridge the asynchronous FastAPI request handler with the synchronous model generation:

```mermaid
graph TB
    REQUEST["POST /tts"] --> TTS_FUNC["text_to_speech"]
    TTS_FUNC --> GEN_DATA["generate_data_with_state"]
    GEN_DATA --> QUEUE_CREATE["Queue"]
    GEN_DATA --> THREAD_START["Thread"]
    
    subgraph "WorkerThread [pocket_tts/main.py]"
        THREAD_START --> WRITER["write_to_queue"]
        WRITER --> FILE_LIKE["FileLikeToQueue"]
        FILE_LIKE --> MODEL_GEN["generate_audio_stream"]
        MODEL_GEN --> STREAM_CHUNKS["stream_audio_chunks"]
        STREAM_CHUNKS --> QUEUE_PUT["queue.put"]
    end
    
    subgraph "MainThread [pocket_tts/main.py]"
        QUEUE_CREATE --> QUEUE_GET["queue.get"]
        QUEUE_GET --> YIELD["yield data"]
        YIELD --> RESPONSE["StreamingResponse"]
    end
    
    QUEUE_PUT -.-> QUEUE_GET
    RESPONSE --> CLIENT["Client"]
```

The `FileLikeToQueue` class inside `write_to_queue()` [pocket_tts/main.py:98-110]() adapts the queue interface to work like a file object for the `stream_audio_chunks()` function [pocket_tts/main.py:116-118]().

Sources: [pocket_tts/main.py:90-145]()

## Frontend: HTML Interface

### UI Components

The interface consists of several sections defined in [pocket_tts/static/index.html:21-112]():

| Component | Element ID | Purpose |
|-----------|-----------|---------|
| Text input | `text-input` | Multi-line textarea for text to synthesize |
| Voice URL input | `voice-url-input` | Input for `hf://`, `http://`, or predefined voice names |
| Voice WAV upload | `voice-wav-input` | File upload for custom voice cloning |
| Generate button | `generate-btn` | Triggers generation workflow |
| Status display | `status` | Shows generation progress and timing metrics |
| Audio section | `audio-section` | HTML5 audio player and download link |

Sources: [pocket_tts/static/index.html:21-112]()

### Voice Selection Logic

The backend implements a priority system for voice selection [pocket_tts/main.py:168-198]():

1. **URL/Predefined**: If `voice_url` is provided, it validates the URL scheme or predefined name and uses `_cached_get_state_for_audio_prompt()` [pocket_tts/main.py:168-179]().
2. **Uploaded File**: If `voice_wav` is provided, it is saved to a temporary file and processed via `get_state_for_audio_prompt()` [pocket_tts/main.py:180-195]().
3. **Default**: If neither is provided, it falls back to `default_voice_state` [pocket_tts/main.py:196-198]().

Sources: [pocket_tts/main.py:168-198]()

## Child Pages

- **[StreamingWavPlayer](#4.1)**: Details on the JavaScript implementation for low-latency audio playback, WAV header parsing, and Web Audio API buffering.
- **[Audio I/O and Formats](#4.2)**: Documentation on the backend utilities for reading audio files, resampling, and writing streaming WAV format.

---

# Page: StreamingWavPlayer

# StreamingWavPlayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/static/index.html](pocket_tts/static/index.html)
- [scripts/generate_default_voices.py](scripts/generate_default_voices.py)

</details>



## Purpose and Scope

The `StreamingWavPlayer` is a client-side JavaScript class that enables real-time audio playback of streamed WAV data in the browser. It receives chunked audio data from the server's `/tts` endpoint, parses the WAV header, buffers incoming PCM data, and plays it using the Web Audio API with minimal latency (~200ms to first audio).

This page documents the client-side streaming playback mechanism. For server-side audio generation and streaming, see [Audio I/O and Formats](#4.2). For the overall web interface architecture, see [Web Interface](#4).

Sources: [pocket_tts/static/index.html:113-236]()

---

## Architecture Overview

The `StreamingWavPlayer` sits between the FastAPI streaming response and the browser's audio playback system. It receives raw byte chunks from a fetch stream, incrementally parses the WAV format, and schedules audio buffers for playback.

```mermaid
graph TB
    subgraph "Server Side"
        TTSEndpoint["TTSEndpoint"]
        StreamingWAVWriter["StreamingWAVWriter"]
        AudioChunks["AudioChunks"]
    end
    
    subgraph "Network Layer"
        FetchAPI["FetchAPI"]
        ReadableStream["ReadableStream"]
        StreamReader["StreamReader"]
    end
    
    subgraph "StreamingWavPlayer Class"
        HeaderParser["parseWavHeader"]
        BufferMgmt["appendPcmData"]
        PlaybackScheduler["tryPlayBuffer"]
    end
    
    subgraph "Web Audio API"
        AudioContext["AudioContext"]
        AudioBuffer["AudioBuffer"]
        BufferSource["AudioBufferSourceNode"]
        Destination["destination"]
    end
    
    subgraph "Browser Playback"
        Speakers["Speakers"]
    end
    
    AudioChunks --> StreamingWAVWriter
    StreamingWAVWriter --> TTSEndpoint
    TTSEndpoint --> FetchAPI
    FetchAPI --> ReadableStream
    ReadableStream --> StreamReader
    
    StreamReader -->|"addChunk"| HeaderParser
    HeaderParser -->|"first 44 bytes"| BufferMgmt
    StreamReader -->|"remaining bytes"| BufferMgmt
    
    BufferMgmt --> PlaybackScheduler
    PlaybackScheduler -->|"when buffer >= minBufferSize"| AudioContext
    AudioContext --> AudioBuffer
    AudioBuffer --> BufferSource
    BufferSource --> Destination
    Destination --> Speakers
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `StreamingWavPlayer` | JavaScript class | Orchestrates parsing, buffering, and playback |
| `audioContext` | AudioContext | Web Audio API context for audio processing |
| `pcmData` | Uint8Array | Accumulating buffer of PCM samples |
| `nextStartTime` | number | Tracks scheduled playback time for seamless audio |
| `headerBuffer` | Uint8Array[44] | Accumulates first 44 bytes for header parsing |

Sources: [pocket_tts/static/index.html:113-127](), [pocket_tts/static/index.html:329-350]()

---

## Initialization and Configuration

The `StreamingWavPlayer` constructor initializes the Web Audio API context and sets up internal state for streaming.

```mermaid
graph LR
    Constructor["StreamingWavPlayer"]
    CreateContext["AudioContext"]
    InitState["InitState"]
    
    Constructor --> CreateContext
    Constructor --> InitState
```

**State Variables:**

| Variable | Initial Value | Purpose |
|----------|---------------|---------|
| `audioContext` | new AudioContext() | Web Audio processing context |
| `sampleRate` | 0 | Populated from WAV header |
| `numChannels` | 0 | Populated from WAV header |
| `headerParsed` | false | Tracks whether WAV header has been processed |
| `headerBuffer` | Uint8Array(44) | Accumulates header bytes |
| `headerBytesReceived` | 0 | Tracks header parsing progress |
| `nextStartTime` | 0 | Schedules next audio buffer start time |
| `minBufferSize` | 16384 | Minimum bytes before playback attempt |
| `pcmData` | Uint8Array(0) | Growing buffer of PCM samples |

Sources: [pocket_tts/static/index.html:114-127]()

---

## WAV Header Parsing

The player must parse the WAV header before playback can begin. The header contains critical metadata: sample rate, number of channels, and bits per sample.

```mermaid
stateDiagram-v2
    [*] --> AccumulatingHeader: addChunk
    AccumulatingHeader --> AccumulatingHeader: headerBytesReceived < 44
    AccumulatingHeader --> ParsingHeader: headerBytesReceived >= 44
    ParsingHeader --> ValidateRIFF: Read bytes 0-3
    ValidateRIFF --> ValidateWAVE: Check RIFF
    ValidateWAVE --> ExtractMetadata: Check WAVE at bytes 8-11
    ExtractMetadata --> HeaderComplete: Read numChannels sampleRate bitsPerSample
    HeaderComplete --> BufferingPCM: headerParsed = true
    BufferingPCM --> [*]
```

**Header Structure Parsing:**

The `parseWavHeader()` method extracts metadata from the 44-byte WAV header using a `DataView`:

| Byte Offset | Data | Method |
|-------------|------|--------|
| 0-3 | "RIFF" magic | `String.fromCharCode.apply` |
| 8-11 | "WAVE" magic | `String.fromCharCode.apply` |
| 22-23 | numChannels (uint16) | `view.getUint16(22, true)` |
| 24-27 | sampleRate (uint32) | `view.getUint32(24, true)` |
| 34-35 | bitsPerSample (uint16) | `view.getUint16(34, true)` |

**Header Accumulation Flow:**

```mermaid
graph TB
    ChunkArrives["addChunk"]
    CheckParsed["headerParsed"]
    CalcNeeded["CalcNeeded"]
    CopyToBuffer["CopyToBuffer"]
    UpdateCount["UpdateCount"]
    CheckComplete["CheckComplete"]
    ParseHeader["parseWavHeader"]
    HandleRemainder["HandleRemainder"]
    DirectToPCM["appendPcmData"]
    
    ChunkArrives --> CheckParsed
    CheckParsed -->|false| CalcNeeded
    CheckParsed -->|true| DirectToPCM
    CalcNeeded --> CopyToBuffer
    CopyToBuffer --> UpdateCount
    UpdateCount --> CheckComplete
    CheckComplete -->|true| ParseHeader
    CheckComplete -->|false| End[End]
    ParseHeader --> HandleRemainder
    HandleRemainder --> End
    DirectToPCM --> End
```

Sources: [pocket_tts/static/index.html:129-146](), [pocket_tts/static/index.html:206-230]()

---

## Buffering Strategy

The player accumulates PCM data in a growing `Uint8Array` buffer and attempts playback when sufficient data is available. This prevents audio stuttering while minimizing latency.

**Buffer Management:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `minBufferSize` | 16384 bytes | Minimum buffer before playback attempt |
| Buffer growth | Dynamic | Concatenates new chunks to existing buffer |
| Buffer consumption | Per-playback | Removes played samples from buffer |

```mermaid
graph TB
    AddChunk["addChunk"]
    AppendData["appendPcmData"]
    TryPlay["tryPlayBuffer"]
    CheckConditions["CheckConditions"]
    CalcSamples["CalcSamples"]
    SliceBuffer["SliceBuffer"]
    CreateAudioBuffer["AudioContextCreateBuffer"]
    SchedulePlayback["SourceStart"]
    CheckMore["CheckMore"]
    ScheduleNext["ScheduleNext"]
    
    AddChunk --> AppendData
    AppendData --> TryPlay
    TryPlay --> CheckConditions
    CheckConditions -->|false| End[Return]
    CheckConditions -->|true| CalcSamples
    CalcSamples --> SliceBuffer
    SliceBuffer --> CreateAudioBuffer
    CreateAudioBuffer --> SchedulePlayback
    SchedulePlayback --> CheckMore
    CheckMore -->|true| ScheduleNext
    CheckMore -->|false| End
```

**Buffer Concatenation Implementation:**

The `appendPcmData()` method creates a new `Uint8Array` large enough to hold both the existing buffer and new data, then copies both into it. This is necessary because JavaScript typed arrays have fixed sizes.

Sources: [pocket_tts/static/index.html:148-153](), [pocket_tts/static/index.html:155-204]()

---

## Web Audio API Integration

Once sufficient PCM data is buffered, the player converts it to the Web Audio API's `AudioBuffer` format and schedules it for playback.

**PCM to AudioBuffer Conversion:**

```mermaid
graph TB
    PCMData["PCMData"]
    Int16View["Int16Array"]
    AudioBuffer["AudioBuffer"]
    
    CreateBuffer["createBuffer"]
    ForEachChannel["ForEachChannel"]
    GetChannelData["getChannelData"]
    NormalizeSamples["NormalizeSamples"]
    
    PCMData --> Int16View
    Int16View --> CreateBuffer
    CreateBuffer --> AudioBuffer
    AudioBuffer --> ForEachChannel
    ForEachChannel --> GetChannelData
    GetChannelData --> NormalizeSamples
```

**Code Mapping:**

| Operation | Code Location | Description |
|-----------|---------------|-------------|
| Calculate samples | [pocket_tts/static/index.html:160-162]() | `samplesToPlay = Math.floor(this.pcmData.length / bytesPerSample)` |
| Create buffer | [pocket_tts/static/index.html:169-173]() | `audioContext.createBuffer()` with sample rate |
| Convert to Int16 | [pocket_tts/static/index.html:175]() | `new Int16Array(dataToPlay.buffer, ...)` |
| Normalize to float | [pocket_tts/static/index.html:177-181]() | Divide by 32768 to get [-1, 1] range |
| Create source | [pocket_tts/static/index.html:183-185]() | `AudioBufferSourceNode` connected to destination |

Sources: [pocket_tts/static/index.html:155-204]()

---

## Playback Timing and Synchronization

The player maintains seamless audio playback by tracking scheduled playback times and queuing buffers to start exactly when the previous buffer ends.

```mermaid
sequenceDiagram
    participant Player as StreamingWavPlayer
    participant AC as AudioContext
    participant Buffer1 as AudioBuffer 1
    participant Buffer2 as AudioBuffer 2
    participant Buffer3 as AudioBuffer 3
    
    Player->>AC: Get currentTime
    Player->>Buffer1: source.start
    Player->>AC: Get currentTime
    Player->>Buffer2: source.start
    Player->>AC: Get currentTime
    Player->>Buffer3: source.start
```

**Timing Logic:**

```mermaid
graph LR
    GetCurrentTime["currentTime"]
    CalcStartTime["CalcStartTime"]
    StartSource["source.start"]
    UpdateNext["UpdateNext"]
    
    GetCurrentTime --> CalcStartTime
    CalcStartTime --> StartSource
    StartSource --> UpdateNext
```

The `Math.max(this.audioContext.currentTime, this.nextStartTime)` ensures:
- **First buffer:** Starts immediately at current time.
- **Subsequent buffers:** Start at scheduled time (if in future) or current time (if behind schedule).

This prevents gaps and overlaps in playback.

**First Audio Callback:**

The player tracks when the first audio buffer plays and invokes `window.firstAudioCallback()` to measure time-to-first-audio latency.

Sources: [pocket_tts/static/index.html:186-199](), [pocket_tts/static/index.html:282-292]()

---

## Integration with Web Interface

The `StreamingWavPlayer` is instantiated when the user clicks "Generate audio" and is used alongside standard HTML5 audio elements for full functionality.

```mermaid
graph TB
    GenerateBtn["GenerateButton"]
    CreateFormData["CreateFormData"]
    FetchTTS["FetchTTS"]
    CloneResponse["CloneResponse"]
    
    subgraph "Streaming Path"
        GetReader["GetReader"]
        CreatePlayer["StreamingWavPlayer"]
        ReadLoop["ReadLoop"]
        AddChunk["addChunk"]
    end
    
    subgraph "Download Path"
        GetBlob["GetBlob"]
        CreateURL["CreateURL"]
        SetAudioSrc["SetAudioSrc"]
        SetDownload["SetDownload"]
    end
    
    GenerateBtn --> CreateFormData
    CreateFormData --> FetchTTS
    FetchTTS --> CloneResponse
    
    CloneResponse --> GetReader
    CloneResponse --> GetBlob
    
    GetReader --> CreatePlayer
    CreatePlayer --> ReadLoop
    ReadLoop --> AddChunk
    
    GetBlob --> GetBlob
    GetBlob --> CreateURL
    CreateURL --> SetAudioSrc
    SetAudioSrc --> SetDownload
```

**Dual Response Handling:**

The web interface clones the fetch response to handle both real-time streaming playback and traditional download/replay functionality:

1. **Streaming playback:** `StreamingWavPlayer` processes chunks as they arrive.
2. **Audio element:** Standard `<audio>` element receives the complete blob for replay and download.

**Performance Metrics:**

The interface measures and displays:
- **Time to first audio:** From button click to first `source.start()` call.
- **Total generation time:** From button click to blob complete.
- **Speed ratio:** `audioDuration / totalTime` (typically ~6x real-time).

Sources: [pocket_tts/static/index.html:266-386]()

---

## Lifecycle and Resource Management

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> HeaderParsing: StreamingWavPlayer
    HeaderParsing --> Buffering: parseWavHeader
    Buffering --> Playing: tryPlayBuffer
    Playing --> Playing: ChunksArrive
    Playing --> Stopped: stop
    Stopped --> [*]: audioContext.close
```

**Resource Cleanup:**

The `stop()` method closes the Web Audio API context, releasing associated resources:

```javascript
stop() {
    this.audioContext.close();
    this.isPlaying = false;
}
```

This is called when:
- User clicks generate again (stops previous audio).
- Page navigation occurs.
- Error handling requires cleanup.

Sources: [pocket_tts/static/index.html:232-236](), [pocket_tts/static/index.html:275-279]()

---

## Error Handling

The player includes basic validation for WAV format compliance:

```javascript
if (riff !== 'RIFF' || wave !== 'WAVE') {
    throw new Error('Invalid WAV file');
}
```

Stream processing errors are caught and logged:

```javascript
catch (e) {
    console.error('Error processing stream:', e);
}
```

The web interface displays error messages to the user and automatically clears them after 3 seconds.

Sources: [pocket_tts/static/index.html:135-137](), [pocket_tts/static/index.html:343-345](), [pocket_tts/static/index.html:377-381]()

---

## Comparison with Server-Side Streaming

While the client uses `StreamingWavPlayer` for playback, the server uses `StreamingWAVWriter` for generation:

| Aspect | StreamingWavPlayer (Client) | StreamingWAVWriter (Server) |
|--------|----------------------------|----------------------------|
| **Language** | JavaScript | Python |
| **Direction** | Consumes stream | Produces stream |
| **Purpose** | Parse and play WAV | Generate and write WAV |
| **Buffer** | `pcmData` Uint8Array | `torch.Tensor` chunks |
| **Format** | Parses header from bytes | Writes header with `wave` module |
| **API** | Web Audio API | Python `wave` module |
| **Location** | [pocket_tts/static/index.html:113-236]() | [pocket_tts/data/audio.py:55-113]() |

Both components work together to enable end-to-end streaming: the server streams audio chunks as they're generated, and the client plays them with minimal latency.

Sources: [pocket_tts/static/index.html:113-236](), [pocket_tts/data/audio.py:55-113]()

---

# Page: Audio I/O and Formats

# Audio I/O and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/__init__.py](pocket_tts/__init__.py)
- [pocket_tts/data/audio.py](pocket_tts/data/audio.py)
- [pocket_tts/data/audio_utils.py](pocket_tts/data/audio_utils.py)
- [pocket_tts/models/model_state.py](pocket_tts/models/model_state.py)
- [pocket_tts/modules/conv.py](pocket_tts/modules/conv.py)
- [pocket_tts/modules/resample.py](pocket_tts/modules/resample.py)
- [pocket_tts/modules/rope.py](pocket_tts/modules/rope.py)
- [pocket_tts/modules/seanet.py](pocket_tts/modules/seanet.py)
- [pocket_tts/modules/stateful_module.py](pocket_tts/modules/stateful_module.py)
- [tests/test_audio.py](tests/test_audio.py)
- [tests/test_end_on_pause.py](tests/test_end_on_pause.py)
- [tests/test_python_api.py](tests/test_python_api.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the audio input/output utilities in Pocket TTS, including audio file reading, WAV streaming output, format conversion, pause handling, and PCM data handling. These utilities form the bridge between external audio files and the internal tensor representations used by the models.

For the JavaScript-based browser audio playback system, see [StreamingWavPlayer](4.1). For the core TTS model's audio codec architecture, see [MimiModel](5.2).

## Overview

Pocket TTS processes audio data at a fixed internal format:
- **Sample Rate**: 24,000 Hz (24 kHz)
- **Channels**: Mono (1 channel)
- **Bit Depth**: 16-bit signed integer PCM (internally represented as `torch.Tensor` of type `float32` in `[-1, 1]` range)

The audio I/O system handles:
1. Reading various audio formats via `audio_read()` and `_audio_read_with_soundfile()` and converting to the internal format [pocket_tts/data/audio.py:24-60]().
2. Writing generated audio to WAV files or streams via `StreamingWAVWriter` and `stream_audio_chunks()` [pocket_tts/data/audio.py:63-174]().
3. Converting between sample rates and channel configurations using `convert_audio()` [pocket_tts/data/audio_utils.py:8-28]().
4. Trimming and padding reference audio prompts with `end_on_pause()` [pocket_tts/data/audio_utils.py:31-58]().

Sources: [pocket_tts/data/audio.py:1-174](), [pocket_tts/data/audio_utils.py:1-58]()

## Audio Reading

### Supported Input Formats

The `audio_read()` function supports multiple audio formats with different implementation strategies:

| Format | Implementation | Dependency |
|--------|---------------|------------|
| WAV | Python's built-in `wave` module | None (standard library) |
| MP3, FLAC, OGG, M4A | `soundfile` library | Optional (install with `pip install soundfile` or `uvx --with soundfile`) |

Sources: [pocket_tts/data/audio.py:24-53]()

### Audio Reading Data Flow

Diagram: Audio Reader Code Entity Flow (`audio_read`)
```mermaid
graph TB
    Input["audio_read(filepath)"]
    CheckFormat["Check file suffix"]
    WAVPath["WAV file (.wav)"]
    OtherPath["Other formats / non-16bit"]
    
    WaveModule["wave.open(str(filepath), 'rb')"]
    ReadFrames["wav_file.readframes(-1)"]
    ConvertInt16["np.frombuffer(raw_data, dtype=np.int16)"]
    NormalizeWAV["astype(np.float32) / 32768.0"]
    MonoWAV["samples.reshape(-1, n_channels).mean(axis=1)"]
    
    SoundFile["_audio_read_with_soundfile(filepath)"]
    SFRead["sf.read(str(filepath), dtype='float32')"]
    MonoSF["data.mean(axis=1) if multi-channel"]
    
    ToTensor["torch.from_numpy()"]
    Unsqueeze["unsqueeze(0) -> [1, num_samples]"]
    Return["return (wav, sample_rate)"]
    
    Input --> CheckFormat
    CheckFormat --> |".wav"| WAVPath
    CheckFormat --> |"Other/non-16bit"| OtherPath
    
    WAVPath --> WaveModule
    WaveModule --> ReadFrames
    ReadFrames --> ConvertInt16
    ConvertInt16 --> NormalizeWAV
    NormalizeWAV --> MonoWAV
    MonoWAV --> ToTensor
    
    OtherPath --> SoundFile
    SoundFile --> SFRead
    SFRead --> MonoSF
    MonoSF --> ToTensor
    
    ToTensor --> Unsqueeze
    Unsqueeze --> Return
```
Sources: [pocket_tts/data/audio.py:24-60]()

**Function Signature**:
```python
def audio_read(filepath: str | Path) -> tuple[torch.Tensor, int]
```

**Implementation Details**:

1. **WAV Files** [pocket_tts/data/audio.py:28-40]():
   - Opens file using `wave.open()` from standard library.
   - If sample width is not 2 bytes (16-bit), delegates to `_audio_read_with_soundfile()` [pocket_tts/data/audio.py:34-35]().
   - Reads raw frame data as `np.int16`.
   - Normalizes to `float32` range `[-1, 1]` by dividing by `32768.0`.
   - Converts multi-channel to mono by averaging across channels [pocket_tts/data/audio.py:38-39]().
   - Returns shape `[1, num_samples]`.

2. **Other Formats / Non-16bit WAV** [pocket_tts/data/audio.py:45-60]():
   - Requires `soundfile` library (raises `ImportError` if missing) [pocket_tts/data/audio.py:47-53]().
   - Reads data directly via `sf.read(..., dtype="float32")` [pocket_tts/data/audio.py:55]().
   - Converts multi-channel to mono via `data.mean(axis=1)` [pocket_tts/data/audio.py:58-59]().
   - Returns shape `[1, num_samples]`.

Sources: [pocket_tts/data/audio.py:23-60]()

## Audio Writing

### StreamingWAVWriter Class

The `StreamingWAVWriter` class enables streaming WAV output without requiring the full audio to be buffered in memory [pocket_tts/data/audio.py:63-131]().

Diagram: Streaming WAV Writer Method Execution (`StreamingWAVWriter`)
```mermaid
graph LR
    Init["StreamingWAVWriter(output_stream, sample_rate)"]
    Header["StreamingWAVWriter.write_header(sample_rate)"]
    Chunks["StreamingWAVWriter.write_pcm_data(audio_chunk)"]
    Finalize["StreamingWAVWriter.finalize()"]
    
    Init --> Header
    Header --> |"Initializes wave.open with unseekable support"| Chunks
    Chunks --> |"Called iteratively per chunk"| Chunks
    Chunks --> Finalize
    Finalize --> |"Flushes buffer, appends silence, patches/closes"| Done["Done"]
    
    subgraph "write_pcm_data Details"
        Clamp["audio_chunk.clamp(-1, 1) * 32767"]
        Short["chunk_int16.short()"]
        Bytes["tobytes()"]
        Buffer["first_chunk_buffer check"]
        WriteRaw["_writer.writeframesraw(chunk_bytes)"]
        
        Clamp --> Short
        Short --> Bytes
        Bytes --> Buffer
        Buffer --> |"After FIRST_CHUNK_LENGTH_SECONDS"| WriteRaw
    end
```
Sources: [pocket_tts/data/audio.py:63-131]()

**Key Methods**:

1. **`__init__(output_stream, sample_rate: int)`** [pocket_tts/data/audio.py:66-71]():
   - Accepts any writable binary stream (`output_stream`), tracks sample rate, and checks seekability via `_is_seekable()` [pocket_tts/data/audio.py:71]().

2. **`write_header(sample_rate: int)`** [pocket_tts/data/audio.py:79-90]():
   - Initializes Python's `wave.open(self.output_stream, "wb")` [pocket_tts/data/audio.py:84]().
   - Sets mono channel (`1`), 16-bit sample width (`2`), and frame rate [pocket_tts/data/audio.py:85-87]().
   - Sets a large placeholder frame count (`1_000_000_000`) if the stream is unseekable [pocket_tts/data/audio.py:88-89]().

3. **`write_pcm_data(audio_chunk: torch.Tensor)`** [pocket_tts/data/audio.py:91-110]():
   - Clamps audio tensors to `[-1, 1]` and scales by `32767`, converting to short integer bytes [pocket_tts/data/audio.py:94-95]().
   - Handles optional initial chunk buffering controlled by `FIRST_CHUNK_LENGTH_SECONDS` [pocket_tts/data/audio.py:97-106]().
   - Uses `writeframesraw()` to bypass strict frame count validation for streaming [pocket_tts/data/audio.py:109]().

4. **`finalize()`** [pocket_tts/data/audio.py:116-131]():
   - Flushes remaining buffered chunks [pocket_tts/data/audio.py:118]().
   - Appends 200ms of silence padding to ensure proper playback termination [pocket_tts/data/audio.py:120-125]().
   - Disables header patching for unseekable streams and closes the writer [pocket_tts/data/audio.py:127-130]().

Sources: [pocket_tts/data/audio.py:63-131]()

### stream_audio_chunks Function

The `stream_audio_chunks()` function coordinates streaming audio chunks to a target path, stdout (`"-"`), file-like object, or `None` [pocket_tts/data/audio.py:148-174]().

| `path` Value | Target Stream | Use Case |
|-------------|--------------|----------|
| `"-"` | `sys.stdout.buffer` | Piping audio into CLI media players (e.g., `ffplay`) |
| `None` | `nullcontext()` | Consuming iterator without output storage |
| File-like object | Object `.write()` | Web server responses (e.g., FastAPI streaming responses) |
| Path / string | Opened binary file (`"wb"`) | Saving to disk |

Sources: [pocket_tts/data/audio.py:148-174]()

## Audio Format Conversion and Pause Handling

### convert_audio Function

The `convert_audio()` function handles sample rate and channel adjustments [pocket_tts/data/audio_utils.py:8-28]().

1. **Sample Rate Conversion**: If `from_rate != to_rate`, computes the greatest common divisor (`gcd`), calculates upsample/downsample polyphase ratios, and resamples using `scipy.signal.resample_poly()` on detached CPU numpy arrays [pocket_tts/data/audio_utils.py:12-25]().
2. **Channel Validation**: Asserts that the resulting tensor channels match `to_channels` [pocket_tts/data/audio_utils.py:27]().

Sources: [pocket_tts/data/audio_utils.py:8-29]()

### end_on_pause Function

The `end_on_pause()` function adjusts audio voice prompts so that they terminate cleanly on a pause boundary [pocket_tts/data/audio_utils.py:31-58]().

- Computes RMS energy over 20ms frames [pocket_tts/data/audio_utils.py:46-51]().
- Trims trailing silence below `floor_db` relative to the peak [pocket_tts/data/audio_utils.py:52-54]().
- Applies a short fade-out over `fade_sec` and appends `pause_sec` of pure silence [pocket_tts/data/audio_utils.py:55-58]().

Sources: [pocket_tts/data/audio_utils.py:31-58]()

## PCM Data Format and Normalization

```mermaid
graph LR
    subgraph "External Input"
        Int16["16-bit PCM bytes<br/>[-32768, 32767]"]
        Float32Input["Float32 Audio File<br/>[-1.0, 1.0]"]
    end
    
    subgraph "Internal Tensors"
        TorchFloat["torch.Tensor<br/>float32 in [-1.0, 1.0]"]
    end
    
    subgraph "WAV Output"
        Clamp["torch.clamp(-1, 1)"]
        Scale["* 32767"]
        ToInt16[".short().tobytes()"]
    end
    
    Int16 --> |"/ 32768.0"| TorchFloat
    Float32Input --> |"torch.from_numpy()"| TorchFloat
    TorchFloat --> |"Model inference / Audio utils"| TorchFloat
    TorchFloat --> Clamp
    Clamp --> Scale
    Scale --> ToInt16
```
Sources: [pocket_tts/data/audio.py:33](), [pocket_tts/data/audio.py:94-95]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/models/mimi.py](pocket_tts/models/mimi.py)
- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)
- [pocket_tts/modules/attention.py](pocket_tts/modules/attention.py)
- [pocket_tts/modules/transformer.py](pocket_tts/modules/transformer.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the internal model architecture and processing pipelines that power Pocket TTS. It links out to detailed child pages for specific subsystems: latent sequence generation, the audio codec, streaming mechanisms, and text preprocessing.

For deeper technical details, see:
- [FlowLMModel](#5.1) — Latent sequence generation, conditioning, transformer architecture, and flow sampling.
- [MimiModel](#5.2) — Mimi audio codec, SEANet encoder/decoder, quantization, and dual-role prompt/latent handling.
- [Streaming Architecture](#5.3) — StreamingTransformer, StreamingMultiheadAttention, StreamingConv1d, KV cache, and state persistence.
- [Text Processing](#5.4) — Text preprocessing, sentence splitting, tokenization backends, and long inputs.

Sources: [pocket_tts/models/tts_model.py:84-127](), [pocket_tts/models/flow_lm.py](), [pocket_tts/models/mimi.py:18-101]()

## Component Overview

Pocket TTS relies on a dual-model design coordinated by `TTSModel` (`[pocket_tts/models/tts_model.py:84]()`), combining a flow-matching language model (`FlowLMModel`) with a neural audio codec (`MimiModel`). Text inputs are cleaned, tokenized, and fed into the FlowLM alongside a voice conditioning state to generate latent audio representations. These latents are subsequently decoded into PCM audio waveforms by the Mimi decoder.

| Component | Code Location | Primary Role |
|-----------|---------------|--------------|
| `TTSModel` | [pocket_tts/models/tts_model.py:84]() | Orchestrates text conditioning, auto-regressive generation, and decoding workers. |
| `FlowLMModel` | [pocket_tts/models/flow_lm.py]() | Generates discrete or continuous latent sequences conditioned on text and voice prompts. |
| `MimiModel` | [pocket_tts/models/mimi.py:18]() | Encodes prompt audio to latents and decodes generated latents to audio. |
| `StreamingTransformer` | [pocket_tts/modules/transformer.py:74]() | Provides causal attention and feed-forward blocks with KV caching for real-time inference. |

Sources: [pocket_tts/models/tts_model.py:84-166](), [pocket_tts/models/flow_lm.py](), [pocket_tts/models/mimi.py:18-101](), [pocket_tts/modules/transformer.py:74-131]()

## Architecture and Component Relationships

```mermaid
graph TB
    subgraph "TTSModel Orchestration [pocket_tts/models/tts_model.py]"
        TTS["TTSModel<br/>(tts_model.py:84)"]
    end

    subgraph "Child Components"
        FLM["FlowLMModel<br/>(flow_lm.py)"]
        MIM["MimiModel<br/>(mimi.py:18)"]
        TXT["Text Processing<br/>(text_chunking.py)"]
    end

    subgraph "Shared Modules"
        STR["StreamingTransformer<br/>(transformer.py:74)"]
        ATTN["StreamingMultiheadAttention<br/>(attention.py:122)"]
        STA["StatefulModule / ModelState<br/>(stateful_module.py)"]
    end

    TTS --> TXT
    TTS --> FLM
    TTS --> MIM
    FLM -.->|"uses"| STR
    MIM -.->|"uses"| STR
    STR -.->|"uses"| ATTN
    STA -.->|"persists state for"| FLM
    STA -.->|"persists state for"| MIM
```

**Diagram: Component Relationships and Code Entities**

Sources: [pocket_tts/models/tts_model.py:84-127](), [pocket_tts/models/flow_lm.py](), [pocket_tts/models/mimi.py:18-101](), [pocket_tts/modules/transformer.py:74-131](), [pocket_tts/modules/attention.py:122]()

## 5.1 FlowLMModel

The `FlowLMModel` is responsible for generating latent audio frames conditioned on text embeddings and voice speaker states. It employs a transformer-based architecture combined with flow-matching heads to sample continuous latent representations step-by-step.

For complete details on latent sequence generation, conditioning mechanisms, and flow sampling algorithms, see [FlowLMModel](#5.1).

Sources: [pocket_tts/models/flow_lm.py]()

## 5.2 MimiModel

The `MimiModel` serves a dual role in Pocket TTS: it encodes reference audio prompts into conditioning latents (`encode_to_latent`) and decodes generated latents back into 24kHz audio waveforms (`decode_from_latent`). It wraps SEANet encoder/decoder blocks [pocket_tts/modules/seanet.py]() and projection transformers.

For detailed information on the SEANet structures, quantization layers, and codec pipelines, see [MimiModel](#5.2).

Sources: [pocket_tts/models/mimi.py:18-126](), [pocket_tts/modules/seanet.py]()

## 5.3 Streaming Architecture

To achieve low-latency real-time generation on CPU, Pocket TTS implements a stateful streaming architecture. Classes such as `StreamingTransformer` [pocket_tts/modules/transformer.py:74](), `StreamingMultiheadAttention` [pocket_tts/modules/attention.py:122](), and `StreamingConv1d` maintain internal KV caches and convolutional history buffers through the `ModelState` abstraction.

For details on state persistence, cache management, and incremental updates, see [Streaming Architecture](#5.3).

Sources: [pocket_tts/modules/transformer.py:74-131](), [pocket_tts/modules/attention.py:58-120](), [pocket_tts/modules/stateful_module.py]()

## 5.4 Text Processing

Before text reaches the language model, it undergoes rigorous preprocessing via `split_into_best_sentences()` and `prepare_text_prompt()` (`[pocket_tts/models/text_chunking.py]()`). These utilities normalize punctuation, handle capitalization, pad short inputs, and chunk long strings to fit token limits.

For a comprehensive guide on text tokenization backends, sentence segmentation, and chunking strategies, see [Text Processing](#5.4).

Sources: [pocket_tts/models/text_chunking.py]()

---

# Page: FlowLMModel

# FlowLMModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/models/flow_lm.py](pocket_tts/models/flow_lm.py)
- [pocket_tts/modules/mlp.py](pocket_tts/modules/mlp.py)
- [training/modules/samplers.py](training/modules/samplers.py)
- [training/tests/test_units.py](training/tests/test_units.py)

</details>



## Purpose and Scope

This page documents the `FlowLMModel` class, the core transformer-based model that generates latent audio codes from text and speaker conditioning. `FlowLMModel` is responsible for the autoregressive generation of latent representations that are later decoded into audio by the Mimi codec.

For information about:
- The audio codec that decodes these latents into audio, see [MimiModel](#5.2)
- The overall TTS pipeline orchestration, see [TTSModel Class](#3.1)
- The streaming infrastructure underlying this model, see [Streaming Architecture](#5.3)
- Text tokenization and embedding, see [Text Processing](#5.4)

Sources: [pocket_tts/models/tts_model.py:31](), [pocket_tts/models/flow_lm.py:67-80]()

---

## Overview

`FlowLMModel` is a transformer-based language model that uses flow matching—principally **Lagrangian Self Distillation (LSD)**—to generate latent audio codes. It operates autoregressively, producing one latent frame per step. The model is conditioned on both text embeddings (from a `LUTConditioner`) and speaker embeddings (from audio prompts encoded by the Mimi encoder).

The model architecture consists of:
- A `StreamingTransformer` backbone with rotary position embeddings (RoPE).
- Multi-head self-attention with KV caching for efficient streaming.
- `SimpleMLPAdaLN` blocks for flow-based latent prediction.
- An end-of-sequence (EOS) detection head (`out_eos`).

Title: FlowLMModel TTS Pipeline Integration
```mermaid
graph TB
    subgraph "Input_Processing"
        TEXT["Text_Input"] --> TOKENIZER["LUTConditioner"]
        TOKENIZER --> TEXTEMBEDS["Text_Embeddings"]
        
        AUDIO["Audio_Prompt"] --> MIMIENC["Mimi_Encoder"]
        MIMIENC --> SPEAKERLATENT["Speaker_Latents"]
        SPEAKERLATENT --> SPEAKERPROJ["speaker_proj_weight"]
        SPEAKERPROJ --> SPEAKERCOND["Speaker_Conditioning"]
    end
    
    subgraph "FlowLMModel"
        TEXTEMBEDS --> CONCAT["Concatenate"]
        SPEAKERCOND --> CONCAT
        
        CONCAT --> TRANSFORMER["StreamingTransformer_Backbone"]
        TRANSFORMER --> ATTN["StreamingMultiheadAttention"]
        ATTN --> MLP["SimpleMLPAdaLN"]
        
        MLP --> FLOW_DEC["Flow_Decoding"]
        MLP --> EOSHEAD["out_eos_Head"]
        
        FLOW_DEC --> LATENT["Latent_Code"]
        EOSHEAD --> EOS["is_eos_Boolean"]
    end
    
    subgraph "Decoding"
        LATENT --> MIMIDEC["Mimi_Decoder"]
        MIMIDEC --> AUDIOCHUNK["Audio_Chunk"]
    end
    
    subgraph "State_Management"
        STATE["model_state_dict"]
        STATE -.-> ATTN
        STATE -.-> TRANSFORMER
    end
```

Sources: [pocket_tts/models/flow_lm.py:67-128](), [pocket_tts/models/flow_lm.py:133-167]()

---

## Architecture Components

### Transformer Backbone with Streaming Support

The `FlowLMModel` uses a `StreamingTransformer` that processes sequences incrementally while maintaining internal state. The transformer configuration handles hidden states via `StreamingTransformer`.

The transformer maintains a KV cache within the `model_state` dictionary to avoid recomputing attention for past tokens during autoregressive generation.

Sources: [pocket_tts/models/flow_lm.py:91-125](), [pocket_tts/modules/transformer.py:1-50]()

### Multi-Head Self-Attention with RoPE

The `StreamingTransformer` utilizes `StreamingMultiheadAttention` modules. These implement causal self-attention supporting rotary position embeddings (RoPE) and KV caching stored in `model_state`.

Title: FlowLM Internal Data Flow
```mermaid
graph LR
    LATENT_IN["Latent_Sequence"] --> IN_LIN["input_linear"]
    IN_LIN --> CAT["Concatenate"]
    TEXT_EMB["text_embeddings"] --> CAT
    
    CAT --> BACKBONE["backbone"]
    BACKBONE --> TRANS["StreamingTransformer"]
    TRANS --> NORM["out_norm"]
    
    NORM --> SPLIT["Extract_Last_Token"]
    SPLIT --> FLOW_NET["flow_net"]
    SPLIT --> EOS_LIN["out_eos"]
    
    FLOW_NET --> DECODE["Flow_Decoder"]
    DECODE --> NEXT_LATENT["Reconstructed_Latent"]
    EOS_LIN --> IS_EOS["EOS_Threshold_Check"]
```

Sources: [pocket_tts/models/flow_lm.py:123-166]()

### AdaLN-Conditioned MLP (`SimpleMLPAdaLN`)

The `flow_net` attribute of `FlowLMModel` is a `SimpleMLPAdaLN` instance (`pocket_tts/modules/mlp.py`). This block performs the flow velocity prediction, using the transformer output as conditioning for Adaptive Layer Normalization (AdaLN) to modulate the noise refinement process.

Sources: [pocket_tts/models/flow_lm.py:94](), [pocket_tts/modules/mlp.py:136-194]()

### Speaker Projection and BOS

Audio prompts are encoded by Mimi and projected to the transformer's dimension using `speaker_proj_weight`. The model also supports inserting a Beginning-of-Sequence (BOS) embedding before voice conditioning if `insert_bos_before_voice` is enabled.

- `speaker_proj_weight`: `nn.Parameter` mapping Mimi inner dimension to Transformer `d_model`.
- `bos_before_voice`: `nn.Parameter` inserted as a prefix to the voice condition.

Sources: [pocket_tts/models/flow_lm.py:85-122]()

---

## Flow Sampling and Decoding Strategies

`FlowLMModel` supports multiple decoding strategies for vector field integration depending on the configured `flow_type`. These are defined as standalone functions in `pocket_tts/models/flow_lm.py`:

1. **`lsd_decode`**: Lagrangian Self Distillation decoder taking two time parameters $(s, t)$ per step [pocket_tts/models/flow_lm.py:20-41]().
2. **`ot_decode`**: Optimal Transport conditional flow matching with Euler integration [pocket_tts/models/flow_lm.py:54-64]().
3. **`drifting_decode`**: One-step head without time conditions (noise-to-data generator) [pocket_tts/models/flow_lm.py:44-47]().
4. **`pointwise_decode`**: One-step head with noise plus head output [pocket_tts/models/flow_lm.py:49-52]().

```python
def lsd_decode(v_t: FlowNet, x_0: torch.Tensor, num_steps: int = 1) -> torch.Tensor:
    current = x_0
    for i in range(num_steps):
        s = i / num_steps
        t = (i + 1) / num_steps
        flow_dir = v_t(
            s * torch.ones_like(x_0[..., :1]), t * torch.ones_like(x_0[..., :1]), current
        )
        current = current + flow_dir / num_steps
    return current
```

Sources: [pocket_tts/models/flow_lm.py:20-64]()

---

## Input and Output Format

### Inputs

The `forward` method accepts:

| Input | Shape | Description |
|-------|-------|-------------|
| `sequence` | `(B, S, ldim)` | Current latent codes. NaN values signal a BOS position. |
| `text_embeddings` | `(B, S_text, dim)` | Condition tensor from `LUTConditioner`. |
| `model_state` | `ModelState` | KV cache and sequence offset tracking. |
| `sampler_decode_steps` | `int` | Number of decoding steps. |

Sources: [pocket_tts/models/flow_lm.py:133-142]()

### Outputs

The `forward` method returns:

| Output | Shape | Description |
|--------|-------|-------------|
| `transformer_out` or reconstructed latent | `(B, ldim)` | Reconstructed data sample when `sampler_decode_steps > 0`. |
| `out_eos` | `(B, 1)` | Boolean tensor indicating if EOS threshold is met. |

Sources: [pocket_tts/models/flow_lm.py:143-167]()

---

## Integration with TTSModel

### Instantiation and Weights Loading

`FlowLMModel` is instantiated from configuration schemas via `TTSModel`. Weights are loaded from safetensors checkpoints, mapping tensor names to backbone layers, normalizations, and projection heads.

Sources: [pocket_tts/models/flow_lm.py:67-128]()

### Streaming State Management

`FlowLMModel` participates in stateful streaming through `ModelState` objects passed down to the `StreamingTransformer` and attention sublayers.

Sources: [pocket_tts/models/flow_lm.py:133-161](), [pocket_tts/modules/stateful_module.py:1-25]()

---

# Page: MimiModel

# MimiModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/data/audio.py](pocket_tts/data/audio.py)
- [pocket_tts/models/mimi.py](pocket_tts/models/mimi.py)
- [pocket_tts/modules/attention.py](pocket_tts/modules/attention.py)
- [pocket_tts/modules/conv.py](pocket_tts/modules/conv.py)
- [pocket_tts/modules/resample.py](pocket_tts/modules/resample.py)
- [pocket_tts/modules/seanet.py](pocket_tts/modules/seanet.py)
- [pocket_tts/modules/transformer.py](pocket_tts/modules/transformer.py)
- [tests/test_audio.py](tests/test_audio.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



`MimiModel` is the neural audio codec component of Pocket TTS (`pocket_tts/models/mimi.py:18-43]`), serving a dual role as both an audio encoder and decoder. It encodes audio prompts into latent representations for voice cloning and decodes generated latents back into 24kHz PCM audio. `MimiModel` relies on a compressive architecture combining `SEANetEncoder` and `SEANetDecoder` convolutions, attention-based `ProjectedTransformer` blocks, and a quantizer (`pocket_tts/models/mimi.py:20-31]`).

For information about the text-to-latent generation model, see [FlowLMModel](5.1). For streaming state management across the entire pipeline, see [Streaming Architecture](5.3).

---

## Purpose and Role

`MimiModel` functions as the audio codec layer in the TTS pipeline with two distinct operational modes:

1.  **Encoding Mode (`encode_to_latent`)**: Converts audio waveforms (`[B, C, T]`) into unquantized latent representations (`[B, T, C]`) that capture speaker characteristics (`pocket_tts/models/mimi.py:102-125]`). These latents are projected for voice conditioning in `FlowLMModel`.
2.  **Decoding Mode (`decode_from_latent`)**: Converts generated latent sequences from FlowLM back into audio waveforms via `SEANetDecoder` and streaming transposed convolutions (`pocket_tts/models/mimi.py:92-100]`).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Operational Roles"]
        VoiceCloning["Voice Cloning<br/>Encode Audio Prompt"]
        AudioGen["Audio Generation<br/>Decode Latents to PCM"]
    end

    subgraph CodeEntitySpace["Code Entities"]
        EncodeFunc["MimiModel.encode_to_latent<br/>pocket_tts/models/mimi.py:102"]
        DecodeFunc["MimiModel.decode_from_latent<br/>pocket_tts/models/mimi.py:92"]
        Encoder["SEANetEncoder<br/>pocket_tts/modules/seanet.py:49"]
        Decoder["SEANetDecoder<br/>pocket_tts/modules/seanet.py:121"]
    end

    VoiceCloning --> EncodeFunc
    AudioGen --> DecodeFunc
    EncodeFunc --> Encoder
    DecodeFunc --> Decoder
```

**Diagram: Bridging Operational Roles to Code Entities**

Sources: `[pocket_tts/models/mimi.py:18-126]`, `[pocket_tts/modules/seanet.py:49-185]()`

---

## Architecture Overview

`MimiModel` coordinates several sub-modules to process temporal audio sequences:

```mermaid
graph TB
    subgraph MimiModel["MimiModel Class (pocket_tts/models/mimi.py:18)"]
        SEANetEnc["SEANetEncoder<br/>pocket_tts/modules/seanet.py:49"]
        EncTrans["encoder_transformer<br/>ProjectedTransformer<br/>pocket_tts/modules/transformer.py:133"]
        Quant["quantizer<br/>DummyQuantizer<br/>pocket_tts/modules/dummy_quantizer.py:5"]
        DecTrans["decoder_transformer<br/>ProjectedTransformer<br/>pocket_tts/modules/transformer.py:133"]
        SEANetDec["SEANetDecoder<br/>pocket_tts/modules/seanet.py:121"]
        
        SEANetEnc --> EncTrans
        EncTrans --> Quant
        Quant --> DecTrans
        DecTrans --> SEANetDec
    end
    
    AudioIn["Audio Tensor [B, C, T]"] --> SEANetEnc
    SEANetDec --> AudioOut["Audio Output [B, C, T]"]
    Quant --> LatentOut["Latent Representation"]
```

**Diagram: MimiModel Component Architecture**

| Component Attribute | Module Class | Role in Architecture |
| :--- | :--- | :--- |
| `self.encoder` | `SEANetEncoder` | Downsamples raw audio via strided 1D convolutions |
| `self.encoder_transformer` | `ProjectedTransformer` | Refines encoder representations with self-attention |
| `self.quantizer` | `DummyQuantizer` | Quantizes or projects latent space tensors |
| `self.decoder_transformer` | `ProjectedTransformer` | Processes latent sequences under streaming state |
| `self.decoder` | `SEANetDecoder` | Reconstructs waveforms using transposed convolutions |

Sources: `[pocket_tts/models/mimi.py:33-43]`, `[pocket_tts/modules/seanet.py:49-185]`, `[pocket_tts/modules/transformer.py:133-179]()`

---

## Construction and Configuration

`MimiModel` is instantiated via `build_mimi(config)` using configuration parameters parsed from a `MimiConfig` structure (`[pocket_tts/models/mimi.py:128-151]()`):

```mermaid
graph LR
    Config["MimiConfig<br/>pocket_tts/utils/config.py"] --> Build["build_mimi()<br/>pocket_tts/models/mimi.py:128"]
    
    Build --> Encoder["SEANetEncoder(**mimi_config['seanet'])"]
    Build --> Decoder["SEANetDecoder(**mimi_config['decoder_seanet'])"]
    Build --> Trans["ProjectedTransformer<br/>pocket_tts/modules/transformer.py:133"]
    
    Encoder --> Init["MimiModel(...)<br/>pocket_tts/models/mimi.py:18"]
    Decoder --> Init
    Trans --> Init
```

**Diagram: MimiModel Initialization**

### Key Configuration Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `sample_rate` | int | Audio sample rate (e.g., 24000 Hz) |
| `frame_rate` | float | Target latent frame rate |
| `encoder_frame_rate` | float | Encoder temporal resolution (`sample_rate / encoder.hop_length`) |
| `inner_dim` / `outer_dim` | int | Dimensionality for resampling layers when framerates differ |

Sources: `[pocket_tts/models/mimi.py:24-66]`, `[pocket_tts/models/mimi.py:128-151]()`

---

## Encoding Pipeline: Audio to Latents

The encoding method `encode_to_latent` transforms waveforms into unquantized latents (`[pocket_tts/models/mimi.py:102-125]()`):

```mermaid
graph TB
    Input["Audio Waveform<br/>torch.Tensor [B, C, T]"] --> Pad["pad_for_conv1d()<br/>pocket_tts/modules/conv.py:21"]
    Pad --> Encoder["SEANetEncoder.forward()<br/>pocket_tts/modules/seanet.py:112"]
    Encoder --> Transformer["encoder_transformer.forward()<br/>pocket_tts/modules/transformer.py:169"]
    Transformer --> Downsample["_to_framerate()<br/>pocket_tts/models/mimi.py:71"]
    Downsample --> Transpose["transpose(-1, -2)<br/>[B, T, C]"]
    Transpose --> Output["Latent Representation"]
```

**Diagram: Encoding Pipeline Data Flow**

### Encoding Steps

1. **Padding**: Input audio `x` of shape `[B, C, T]` is padded to ensure exact window alignment using `pad_for_conv1d` (`[pocket_tts/models/mimi.py:120]`, `[pocket_tts/modules/conv.py:21-36]()`).
2. **Convolutional Encoding**: `SEANetEncoder` processes the waveform through a stem convolution, multiple `SEANetResnetBlock` modules, and downsampling layers (`[pocket_tts/modules/seanet.py:74-118]()`).
3. **Transformer Processing**: `encoder_transformer` (`ProjectedTransformer`) maps the features through self-attention layers (`[pocket_tts/models/mimi.py:123]`, `[pocket_tts/modules/transformer.py:133-179]()`).
4. **Framerate Conversion**: If `encoder_frame_rate != frame_rate`, `_to_framerate` applies `ConvDownsample1d` (`[pocket_tts/models/mimi.py:71-78]`, `[pocket_tts/modules/resample.py:8-30]()`).
5. **Layout Rearrangement**: Outputs are transposed to return tensor dimensions `[B, T, C]` (`[pocket_tts/models/mimi.py:125]()`).

Sources: `[pocket_tts/models/mimi.py:102-126]`, `[pocket_tts/modules/seanet.py:49-118]`, `[pocket_tts/modules/conv.py:21-36]`

---

## Decoding Pipeline: Latents to Audio

The decoding method `decode_from_latent` reconstructs PCM audio from quantizer-space latents (`[pocket_tts/models/mimi.py:92-100]()`):

```mermaid
graph TB
    Latent["Latent Sequence<br/>torch.Tensor [B, T, C]"] --> Transpose["transpose(-1, -2)"]
    Transpose --> Quantizer["quantizer()<br/>DummyQuantizer"]
    Quantizer --> Upsample["_to_encoder_framerate()<br/>pocket_tts/models/mimi.py:80"]
    Upsample --> Transformer["decoder_transformer.forward()<br/>pocket_tts/modules/transformer.py:169"]
    Transformer --> Decoder["SEANetDecoder.forward()<br/>pocket_tts/modules/seanet.py:179"]
    Decoder --> Output["PCM Audio Waveform"]
```

**Diagram: Decoding Pipeline Data Flow**

### Decoding Steps

1. **Quantization Input Projection**: Latents are transposed and passed through `self.quantizer` (`[pocket_tts/models/mimi.py:95]()`).
2. **Framerate Upsampling**: `_to_encoder_framerate` upsamples the sequence using `ConvTrUpsample1d` if necessary (`[pocket_tts/models/mimi.py:80-88]`, `[pocket_tts/modules/resample.py:33-52]()`).
3. **Decoder Transformer**: `decoder_transformer` processes the sequence while updating streaming states (`[pocket_tts/models/mimi.py:97]`, `[pocket_tts/modules/transformer.py:169-179]()`).
4. **Waveform Reconstruction**: `SEANetDecoder` upsamples through transposed convolutions and residual blocks, returning audio samples (`[pocket_tts/models/mimi.py:98]`, `[pocket_tts/modules/seanet.py:121-185]()`).

Sources: `[pocket_tts/models/mimi.py:92-100]`, `[pocket_tts/modules/seanet.py:121-185]`, `[pocket_tts/modules/resample.py:33-52]()`

---

## Streaming State Management

`MimiModel` supports streaming inference by maintaining internal buffer states inside stateful convolution modules (`StreamingConv1d`, `StreamingConvTranspose1d`) and transformer KV caches (`[pocket_tts/modules/conv.py:38-165]()`). 

* **Convolution Buffers**: `StreamingConv1d` maintains a `previous` tensor slice to prepend to incoming streaming chunks (`[pocket_tts/modules/conv.py:86-118]()`).
* **Transposed Convolution Buffers**: `StreamingConvTranspose1d` preserves boundary overlap fractions in a `partial` state buffer (`[pocket_tts/modules/conv.py:147-165]()`).

Sources: `[pocket_tts/modules/conv.py:38-166]`, `[pocket_tts/modules/seanet.py:38-46]`, `[pocket_tts/modules/seanet.py:179-185]()`

---

## Component Details

### SEANetEncoder and SEANetDecoder
* **`SEANetEncoder`**: Composed of initial 1D convolution, alternating `SEANetResnetBlock` layers, and strided downsampling convolutions (`[pocket_tts/modules/seanet.py:49-118]()`).
* **`SEANetDecoder`**: Symmetrical architecture featuring `StreamingConvTranspose1d` layers and residual blocks to scale latent representations back to full audio sample rates (`[pocket_tts/modules/seanet.py:121-185]()`).

### ProjectedTransformer
* Implemented in `pocket_tts/modules/transformer.py` (`[pocket_tts/modules/transformer.py:133-179]()`).
* Handles projection from latent dimensions to transformer hidden size (`d_model`), applies causal multi-head self-attention (`StreamingMultiheadAttention`), and projects back to target output dimensions.

Sources: `[pocket_tts/modules/seanet.py:49-185]`, `[pocket_tts/modules/transformer.py:133-179]()`

---

# Page: Streaming Architecture

# Streaming Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/__init__.py](pocket_tts/__init__.py)
- [pocket_tts/data/audio_utils.py](pocket_tts/data/audio_utils.py)
- [pocket_tts/models/mimi.py](pocket_tts/models/mimi.py)
- [pocket_tts/models/model_state.py](pocket_tts/models/model_state.py)
- [pocket_tts/modules/attention.py](pocket_tts/modules/attention.py)
- [pocket_tts/modules/rope.py](pocket_tts/modules/rope.py)
- [pocket_tts/modules/stateful_module.py](pocket_tts/modules/stateful_module.py)
- [pocket_tts/modules/transformer.py](pocket_tts/modules/transformer.py)
- [tests/test_end_on_pause.py](tests/test_end_on_pause.py)
- [tests/test_python_api.py](tests/test_python_api.py)

</details>



This document explains the streaming infrastructure that enables real-time audio generation in Pocket TTS, detailing the `StatefulModule` pattern, KV cache management, attention mechanisms, and state persistence.

Sources: [pocket_tts/modules/transformer.py:74-131](), [pocket_tts/modules/attention.py:122-157]()

## Overview

Pocket TTS implements a streaming architecture designed for low-latency, real-time CPU text-to-speech generation. By processing sequences incrementally and maintaining internal state across calls, the system avoids redundant computations and achieves first-audio latencies around 200ms.

The core streaming capabilities are distributed across specialized classes and modules:
1. `StreamingTransformer`: Manages stacked transformer layers for incremental latent generation [pocket_tts/modules/transformer.py:74-131]().
2. `StreamingMultiheadAttention`: Handles grouped-query attention and KV cache integration [pocket_tts/modules/attention.py:122-157]().
3. `_LinearKVCacheBackend`: Manages pre-allocated key-value memory buffers and time offsets [pocket_tts/modules/attention.py:58-120]().
4. `StatefulModule`: Abstract base class providing uniform state initialization and updating hooks [pocket_tts/modules/stateful_module.py:29-49]().

Sources: [pocket_tts/modules/transformer.py:74-131](), [pocket_tts/modules/attention.py:58-157](), [pocket_tts/modules/stateful_module.py:29-49]()

## State Management System

### StatefulModule Pattern and Code Entity Mapping

The streaming architecture relies on the `StatefulModule` class to manage hidden states across autoregressive generation steps. The mapping between conceptual streaming states and their corresponding code entities is shown below.

Title: "Natural-Language-to-Code-Mapping-For-State-Management"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["Model-Wide State Registry"]
        NS2["Per-Module Hidden Buffers"]
        NS3["Step Counter Increment"]
    end

    subgraph "CodeEntitySpace"
        CE1["init_states(model, batch_size, sequence_length) in pocket_tts/modules/stateful_module.py:11-18"]
        CE2["StatefulModule.init_state() in pocket_tts/modules/stateful_module.py:34-37"]
        CE3["increment_steps(module, model_state, increment) in pocket_tts/modules/stateful_module.py:21-27"]
        CE4["_LinearKVCacheBackend in pocket_tts/modules/attention.py:58-120"]
    end

    NS1 --> CE1
    NS2 --> CE2
    NS2 --> CE4
    NS3 --> CE3
```

Sources: [pocket_tts/modules/stateful_module.py:11-49](), [pocket_tts/modules/attention.py:58-120]()

### State Initialization and Incrementation

State orchestration is driven by utility functions operating on `nn.Module` hierarchies:
- `init_states(model, batch_size, sequence_length)`: Iterates through `named_modules()`, identifies instances of `StatefulModule`, and allocates their state dictionary [pocket_tts/modules/stateful_module.py:11-18]().
- `increment_steps(module, model_state, increment)`: Traverses stateful modules and invokes `increment_step` to advance time offsets [pocket_tts/modules/stateful_module.py:21-27]().

| Utility Function | Target Class / Module | Code Reference |
|------------------|----------------------|----------------|
| `init_states` | `StatefulModule` subclasses | [pocket_tts/modules/stateful_module.py:11-18]() |
| `increment_steps` | `StatefulModule` subclasses | [pocket_tts/modules/stateful_module.py:21-27]() |
| `init_state` | `_LinearKVCacheBackend` | [pocket_tts/modules/attention.py:65-81]() |
| `increment_step` | `_LinearKVCacheBackend` | [pocket_tts/modules/attention.py:83-84]() |

Sources: [pocket_tts/modules/stateful_module.py:11-27](), [pocket_tts/modules/attention.py:65-84]()

## KV Cache Implementation

### Linear KV Cache Backend

The `StreamingMultiheadAttention` module delegates cache handling to `_LinearKVCacheBackend` [pocket_tts/modules/attention.py:157](). The cache stores keys and values in a pre-allocated tensor filled with `NaN` values to catch uninitialized accesses [pocket_tts/modules/attention.py:75-80]().

Cache structure:
- `offset`: `torch.long[B]` tracking absolute time indices for subsequent writes and RoPE calculations [pocket_tts/modules/attention.py:69]()
- `pad`: `torch.long[B]` storing leading padding lengths for right-aligned batched inputs [pocket_tts/modules/attention.py:74]()
- `cache`: `torch.Tensor` of shape `[2, batch_size, sequence_length, num_heads, dim_per_head]` [pocket_tts/modules/attention.py:75-80]()

Sources: [pocket_tts/modules/attention.py:58-81]()

### Cache Update Mechanism

The function `complete_kv` handles updating the cache buffer during inference:
1. Validates that the `offset` tensor has identical values across the batch dimension [pocket_tts/modules/attention.py:12-14]().
2. Writes new key (`k`) and value (`v`) tensors into `cache[0]` and `cache[1]` starting at `offset_value` [pocket_tts/modules/attention.py:16-17]().
3. Returns valid slices of the cache up to the current sequence length [pocket_tts/modules/attention.py:18-19]().

Sources: [pocket_tts/modules/attention.py:9-20]()

## Transformer and Attention Mechanics

### Attention and Rotary Embedding Code Mapping

Title: "Attention-And-RoPE-Code-Entity-Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L1["Grouped-Query Attention"]
        L2["Rotary Positional Rotation"]
        L3["Causal Mask Caching"]
    end

    subgraph "CodeEntitySpace"
        C1["StreamingMultiheadAttention in pocket_tts/modules/attention.py:122-157"]
        C2["RotaryEmbedding in pocket_tts/modules/rope.py:58-74"]
        C3["apply_rope in pocket_tts/modules/rope.py:7-55"]
        C4["_cached_causal_mask in pocket_tts/modules/attention.py:40-48"]
    end

    L1 --> C1
    L2 --> C2
    L2 --> C3
    L3 --> C4
```

Sources: [pocket_tts/modules/attention.py:40-48](), [pocket_tts/modules/attention.py:122-157](), [pocket_tts/modules/rope.py:7-73]()

### StreamingTransformer Layer Execution

`StreamingTransformerLayer` alternates between self-attention with layer norm (`_sa_block`) and feedforward processing (`_ff_block`) [pocket_tts/modules/transformer.py:13-72](). 

`StreamingTransformer` instantiates multiple transformer layers and supports stateless execution (used during training) by querying `_cached_causal_mask` [pocket_tts/modules/transformer.py:74-131]().

Sources: [pocket_tts/modules/transformer.py:13-131]()

## State Persistence

Voice conditioning states can be serialized to disk or loaded across sessions using safetensors utilities [pocket_tts/models/model_state.py:1-5]().

- `export_model_state(model_state, dest)`: Flattens the nested module states into a single dictionary with slash-separated keys (`module_name/tensor_key`) and saves them via `safetensors.torch.save_file` [pocket_tts/models/model_state.py:15-20]().
- `_import_model_state(source, device)`: Loads safetensors files and reconstructs the nested `ModelState` dictionary, mapping legacy index tensors to standard offset tensors [pocket_tts/models/model_state.py:32-49]().

Sources: [pocket_tts/models/model_state.py:1-49]()

---

# Page: Text Processing

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/models/text_chunking.py](pocket_tts/models/text_chunking.py)
- [pocket_tts/modules/text_conditioner.py](pocket_tts/modules/text_conditioner.py)
- [rust/src/text.rs](rust/src/text.rs)
- [tests/test_split_sentences.py](tests/test_split_sentences.py)
- [tests/test_tokenizer_backends.py](tests/test_tokenizer_backends.py)
- [training/modules/conditioner.py](training/modules/conditioner.py)

</details>



## Purpose and Scope

This document describes the text processing pipeline in Pocket TTS, which converts raw text strings into token embeddings suitable for the `FlowLMModel`. The pipeline includes text normalization, sentence segmentation, tokenization via multiple backends (`SentencePiece` and HuggingFace `tokenizers` json), and embedding generation through a lookup table conditioner.

For information about how these embeddings are used by the transformer model, see [FlowLMModel](5.1). For the complete end-to-end generation process, see [Audio Generation](3.3).

## Overview

The text processing pipeline transforms user-provided text through several stages before it reaches the `FlowLMModel`:

```mermaid
graph TB
    RAW["Raw Text Input<br/>(user string)"]
    PREP["Text Preparation<br/>prepare_text_prompt()"]
    SPLIT["Sentence Splitting<br/>split_into_best_sentences()"]
    TOK["Tokenization<br/>SentencePieceTokenizer / JsonTokenizer"]
    EMB["Embedding Lookup<br/>LUTConditioner"]
    FLOW["FlowLMModel Input<br/>(embeddings)"]
    
    RAW --> PREP
    PREP --> SPLIT
    SPLIT --> TOK
    TOK --> EMB
    EMB --> FLOW
```

**Sources:** [pocket_tts/models/text_chunking.py:15-53](), [pocket_tts/modules/text_conditioner.py:14-78](), [pocket_tts/modules/text_conditioner.py:114-147]()

The pipeline is designed to handle both short and long text inputs, with automatic segmentation to maintain quality for extended passages.

## Text Preparation

### Normalization and Formatting

The `prepare_text_prompt()` function performs essential text normalization before tokenization:

```mermaid
graph LR
    INPUT["Input Text"]
    STRIP["Strip whitespace"]
    NEWLINE["Remove newlines<br/>Replace with spaces"]
    CAPS["Ensure uppercase<br/>first letter"]
    PUNCT["Add terminal<br/>punctuation"]
    PAD["Pad short text<br/>with spaces"]
    OUTPUT["Normalized Text"]
    
    INPUT --> STRIP
    STRIP --> NEWLINE
    NEWLINE --> CAPS
    CAPS --> PUNCT
    PUNCT --> PAD
    PAD --> OUTPUT
```

**Sources:** [pocket_tts/models/text_chunking.py:15-53]()

#### Normalization Rules

The function applies the following transformations:

| Operation | Implementation | Purpose |
|-----------|---------------|---------|
| Whitespace stripping | `text.strip()` | Remove leading/trailing spaces |
| Character replacement | `text.translate(...)` | Optional symbol normalization |
| Newline removal | `replace("\n", " ").replace("\r", " ")` | Normalize line breaks |
| Multiple space collapse | `replace("  ", " ")` | Clean up spacing |
| Capitalize first letter | `text[0].upper() + text[1:]` | Ensure proper sentence start |
| Add terminal punctuation | `_ensure_terminal_punctuation()` | Signal sentence end |
| Short text padding | Add 8 leading spaces if `<5` words | Increase token count for stability |

**Sources:** [pocket_tts/models/text_chunking.py:15-53]()

#### Short Text Padding

For text with fewer than 5 words, the function can add 8 leading spaces if `pad_with_spaces_for_short_inputs` is enabled. This increases the token count and improves model stability, as the model performs poorly with very few input tokens:

```python
if pad_with_spaces_for_short_inputs and len(text.split()) < 5:
    text = " " * 8 + text
```

**Sources:** [pocket_tts/models/text_chunking.py:50-51]()

#### EOS Frame Estimation

The function also estimates how many frames should be generated after end-of-sequence detection (`frames_after_eos_guess`):

- **Short text** (≤4 words): 3 frames
- **Normal text** (>4 words): 1 frame

**Sources:** [pocket_tts/models/text_chunking.py:34-38]()

**Sources:** [pocket_tts/models/text_chunking.py:15-53]()

## Sentence Splitting for Long Text

### Multi-Sentence Processing

The `split_into_best_sentences()` function segments long text into manageable chunks while respecting sentence boundaries and preventing token overflows:

```mermaid
graph TB
    INPUT["Long Text Input"]
    NORMALIZE["Normalize with<br/>prepare_text_prompt()"]
    TOKENIZE["Tokenize entire text"]
    IDENTIFY["Identify boundaries<br/>(. ! ? , ; :)"]
    
    subgraph "Boundary Detection"
        EOS_TOK["Find Punctuation tokens"]
        DECIMAL["Preserve Decimals<br/>(e.g. 98.6)"]
        TITLES["Preserve Titles<br/>(e.g. Dr. Miller)"]
    end
    
    subgraph "Chunking"
        CHUNK["Create chunks<br/>max_tokens limit"]
        RESPECT["Respect best available<br/>boundaries"]
    end
    
    DECODE["Decode token chunks<br/>back to text"]
    OUTPUT["List of text chunks"]
    
    INPUT --> NORMALIZE
    NORMALIZE --> TOKENIZE
    TOKENIZE --> IDENTIFY
    IDENTIFY --> EOS_TOK
    EOS_TOK --> DECIMAL
    DECIMAL --> TITLES
    TITLES --> CHUNK
    CHUNK --> RESPECT
    RESPECT --> DECODE
    DECODE --> OUTPUT
```

**Sources:** [pocket_tts/models/text_chunking.py:15-277](), [tests/test_split_sentences.py:1-169]()

### Algorithm Details

The splitting algorithm operates in token space to ensure accurate boundary detection:

1. **Tokenize the entire text** to get token IDs.
2. **Identify punctuation tokens** by tokenizing characters like `.`, `!`, `?`, `,`, `;`, and `:`.
3. **Filter inner punctuation**: Ensures decimals (e.g., `98.6`) and abbreviations/titles (e.g., `Dr.`) do not trigger false sentence boundaries [pocket_tts/models/text_chunking.py:89-109]().
4. **Group sentences into chunks**: The algorithm attempts to split at the last hard boundary before `max_tokens`. If no hard boundary exists, it falls back to soft boundaries (commas, semicolons).
5. **Decode chunks back to text** using the tokenizer.

**Sources:** [pocket_tts/models/text_chunking.py:89-277](), [tests/test_split_sentences.py:141-169]()

**Sources:** [pocket_tts/models/text_chunking.py:15-277](), [tests/test_split_sentences.py:1-169]()

## Tokenizer Backends

Pocket TTS supports two interchangeable tokenizer backends that share identical vocabulary and token IDs:

```mermaid
graph LR
    TEXT["Text Input"]
    BUILD["build_tokenizer()"]
    SP["SentencePieceTokenizer<br/>(SentencePiece C++ runtime)"]
    JSON["JsonTokenizer<br/>(HuggingFace tokenizers.json)"]
    IDS["Token IDs List / Tensor"]
    
    TEXT --> BUILD
    BUILD -->|config.tokenizer == 'sentencepiece' or .model| SP
    BUILD -->|config.tokenizer == 'tokenizers' or .json| JSON
    SP --> IDS
    JSON --> IDS
```

**Sources:** [pocket_tts/modules/text_conditioner.py:14-78](), [pocket_tts/modules/text_conditioner.py:92-97](), [tests/test_tokenizer_backends.py:1-74]()

### SentencePieceTokenizer and JsonTokenizer

- **`SentencePieceTokenizer`**: Uses the SentencePiece C++ processor (`sentencepiece.SentencePieceProcessor`) to encode and decode text using `.model` files [pocket_tts/modules/text_conditioner.py:14-47]().
- **`JsonTokenizer`**: Uses HuggingFace `tokenizers.Tokenizer` from a `tokenizer.json` file. It loads without requiring the SentencePiece runtime and is the default format used in released model configurations [pocket_tts/modules/text_conditioner.py:49-78]().
- **Serialization**: Both tokenizers implement `.serialize()` and work with `encoder_from_serialized()` to enable safe worker-process text encoding across process boundaries [pocket_tts/modules/text_conditioner.py:41-43](), [pocket_tts/modules/text_conditioner.py:72-74](), [pocket_tts/modules/text_conditioner.py:82-90]().

**Sources:** [pocket_tts/modules/text_conditioner.py:14-97](), [tests/test_tokenizer_backends.py:1-74]()

## Text Embedding with LUTConditioner

### Embedding Architecture

The `LUTConditioner` (Lookup Table Conditioner) converts token IDs to dense embeddings using an `nn.Embedding` layer and an optional linear projection layer for low-rank configurations:

```mermaid
graph LR
    TOK_IDS["Token IDs<br/>[B, T]<br/>int64"]
    EMBED["nn.Embedding<br/>[n_bins + 1, rank or dim]"]
    PROJ["nn.Linear<br/>[rank, dim]<br/>(Optional low-rank)"]
    EMB["Token Embeddings<br/>[B, T, dim]<br/>float32"]
    
    TOK_IDS --> EMBED
    EMBED -->|if rank is set| PROJ
    EMBED -->|if rank is None| EMB
    PROJ --> EMB
```

**Sources:** [pocket_tts/modules/text_conditioner.py:114-147]()

### Conditioner Implementation

The `LUTConditioner` handles token preparation and embedding lookup:

```python
class LUTConditioner(nn.Module):
    def __init__(
        self,
        n_bins: int,
        tokenizer_path: str,
        dim: int,
        output_dim: int,
        tokenizer: str = "sentencepiece",
        rank: int | None = None,
    ):
        super().__init__()
        self.dim = dim
        self.output_dim = output_dim
        self.tokenizer = build_tokenizer(n_bins, tokenizer_path, tokenizer)
        self.embed = nn.Embedding(n_bins + 1, rank or self.dim)  # n_bins + 1 for padding.
        self.proj = None if rank is None else nn.Linear(rank, self.dim, bias=False)
```

**Sources:** [pocket_tts/modules/text_conditioner.py:114-141]()

**Sources:** [pocket_tts/modules/text_conditioner.py:114-147]()

## Processing Pipeline Summary

| Stage | Function / Class | Module File | Description |
|-------|------------------|-------------|-------------|
| Normalization | `prepare_text_prompt()` | `pocket_tts/models/text_chunking.py` | Normalizes text, ensures capitalization and terminal punctuation. |
| Segmentation | `split_into_best_sentences()` | `pocket_tts/models/text_chunking.py` | Splits long inputs into token-budgeted chunks respecting sentence and decimal boundaries. |
| Tokenization | `SentencePieceTokenizer` / `JsonTokenizer` | `pocket_tts/modules/text_conditioner.py` | Converts text strings to token ID lists. |
| Embedding | `LUTConditioner` | `pocket_tts/modules/text_conditioner.py` | Maps token IDs to dense hidden representations via lookup tables. |

**Sources:** [pocket_tts/models/text_chunking.py:15-53](), [pocket_tts/modules/text_conditioner.py:14-147]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/utils/config.py](pocket_tts/utils/config.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



This page provides an overview of Pocket TTS's configuration system, detailing how default parameters, model variants, and YAML configuration files are handled. Configuration governs sampling behavior, model architecture choices, text chunking limits, and audio processing parameters across the Python API, CLI, and web interfaces.

For deep-dive documentation of individual generation parameters, see [Generation Parameters](#6.1). For details on specific model variants, language configuration YAML files, and weights loading, see [Model Variants](#6.2).

## Overview

Pocket TTS configuration is split into two primary mechanisms:
1. **Module-level defaults** defined in `pocket_tts/default_parameters.py`, which establish standard fallbacks for sampling, text chunking, and language settings [pocket_tts/default_parameters.py:1-60]().
2. **Pydantic-based YAML configuration models** in `pocket_tts/utils/config.py`, which define strict schemas for the `FlowLMConfig`, `MimiConfig`, and root `Config` structures [pocket_tts/utils/config.py:1-160]().

The configuration system ensures that whether options are passed via command-line flags, Python API method arguments, or loaded from a YAML configuration file, they resolve cleanly into the underlying model components.

```mermaid
graph TB
    subgraph "Default Parameters [pocket_tts/default_parameters.py]"
        DefTemp["DEFAULT_TEMPERATURE = 0.3<br/>pocket_tts/default_parameters.py:4"]
        DefSteps["DEFAULT_SAMPLER_DECODE_STEPS = 1<br/>pocket_tts/default_parameters.py:5"]
        DefEOS["DEFAULT_EOS_THRESHOLD = -4.0<br/>pocket_tts/default_parameters.py:7"]
        MaxTok["MAX_TOKEN_PER_CHUNK = 50<br/>pocket_tts/default_parameters.py:10"]
    end

    subgraph "YAML Parsing [pocket_tts/utils/config.py]"
        LoadCfg["load_config(yaml_path)<br/>pocket_tts/utils/config.py:162"]
        ConfigModel["Config (StrictModel)<br/>pocket_tts/utils/config.py:134"]
        FlowLM["FlowLMConfig<br/>pocket_tts/utils/config.py:54"]
        Mimi["MimiConfig<br/>pocket_tts/utils/config.py:107"]
    end

    DefTemp -.-> ConfigModel
    DefSteps -.-> ConfigModel
    DefEOS -.-> ConfigModel
    LoadCfg --> ConfigModel
    ConfigModel --> FlowLM
    ConfigModel --> Mimi
```

**Sources**: [pocket_tts/default_parameters.py:1-12](), [pocket_tts/utils/config.py:1-176]()

## Configuration Categories

### Generation Parameters

Generation parameters dictate how the latent sequences are sampled, when generation halts, and how chunks are processed. These are initialized from constants such as `DEFAULT_TEMPERATURE`, `DEFAULT_SAMPLER_DECODE_STEPS`, and `DEFAULT_EOS_THRESHOLD` [pocket_tts/default_parameters.py:3-8](). Text segmentation relies on constraints like `MAX_TOKEN_PER_CHUNK` and `MAX_TOKEN_PER_CHUNK_TEACHER_FORCED` [pocket_tts/default_parameters.py:10-12]().

For a complete breakdown of temperature scaling, sampler steps, noise clamping, and EOS thresholds, see [Generation Parameters](#6.1).

**Sources**: [pocket_tts/default_parameters.py:1-12]()

### Model Variants and YAML Files

Model structures and hyper-parameters are defined in YAML configuration files parsed by `load_config()` [pocket_tts/utils/config.py:162-176](). The root `Config` schema encapsulates both `FlowLMConfig` and `MimiConfig`, along with preprocessing flags like `capitalize_first_letter` and `replace_characters` [pocket_tts/utils/config.py:134-160]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        YamlLoad["load_config()<br/>pocket_tts/utils/config.py:162"]
        StrictParser["Config (StrictModel)<br/>pocket_tts/utils/config.py:134"]
        FlowCfg["FlowLMConfig<br/>pocket_tts/utils/config.py:54"]
        MimiCfg["MimiConfig<br/>pocket_tts/utils/config.py:107"]
    end

    subgraph "Natural Language Space"
        YAMLFile["YAML Files<br/>(english.yaml, french.yaml, etc.)"]
        Weights["Weights Path<br/>safetensors / hf:// URIs"]
    end

    YAMLFile --> YamlLoad
    Weights --> FlowCfg
    Weights --> MimiCfg
    YamlLoad --> StrictParser
    StrictParser --> FlowCfg
    StrictParser --> MimiCfg
```

For detailed explanations of language-specific YAML files, dated variants, 24-layer models (`24l`), and weights loading mechanics, see [Model Variants](#6.2).

**Sources**: [pocket_tts/utils/config.py:54-176]()

---

# Page: Generation Parameters

# Generation Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [tests/test_model_options.py](tests/test_model_options.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



This page documents the generation parameters that control the text-to-speech synthesis behavior in Pocket TTS. These parameters affect quality, speed, diversity, and stopping behavior of audio generation. For information about model architecture configuration, see [Model Variants](6.2). For information about voice selection and cloning, see [Voice State Management](3.2).

## Overview

Generation parameters are specified when loading a model via `TTSModel.load_model()` [pocket_tts/models/tts_model.py:207-251]() or passed directly to the `TTSModel` constructor [pocket_tts/models/tts_model.py:66-90](). These parameters remain constant for the lifetime of a model instance and affect all subsequent generation calls.

**Sources:** [pocket_tts/models/tts_model.py:66-90](), [pocket_tts/default_parameters.py:1-9]()

## Parameter Reference

### Default Values

All generation parameters have sensible defaults defined in [pocket_tts/default_parameters.py:3-7]():

| Parameter | Default Value | Type | Description |
|-----------|---------------|------|-------------|
| `temp` | `0.3` | `float` | Sampling temperature |
| `lsd_decode_steps` | `1` | `int` | Lagrangian Self Distillation steps |
| `noise_clamp` | `None` | `float \| None` | Maximum noise amplitude |
| `eos_threshold` | `-4.0` | `float` | End-of-sequence detection threshold |
| `frames_after_eos` | `None` | `int \| None` | Additional frames after EOS detection |
| `max_tokens` | `50` | `int` | Maximum text tokens per chunk |

**Sources:** [pocket_tts/default_parameters.py:3-10]()

### Temperature (`temp`)

```mermaid
graph LR
    temp["temp parameter"] --> sample["FlowLMModel._sample_next_latent()"]
    sample --> noise["Noise sampling"]
    noise --> latent["Generated latent codes"]
    
    subgraph "Effect on Output"
        low["Low temp<br/>(0.1-0.3)<br/>Conservative"]
        med["Medium temp<br/>(0.5-0.7)<br/>Balanced"]
        high["High temp<br/>(0.8-1.2)<br/>Diverse"]
    end
    
    temp -.-> low
    temp -.-> med
    temp -.-> high
```

**Purpose:** Controls the randomness and diversity of generated audio during sampling.

**Usage:** The temperature is passed to `FlowLMModel._sample_next_latent()` during the autoregressive generation loop in `_run_flow_lm_and_increment_step` [pocket_tts/models/tts_model.py:326-335]().

**Behavior:**
- **Lower values (0.1-0.3)**: More conservative, repetitive, and consistent output (default `0.3` [pocket_tts/default_parameters.py:4]()). Reduces variation in prosody and acoustic characteristics.
- **Higher values (0.8-1.2)**: More diverse and creative output. May introduce artifacts or unnatural prosody at extreme values.

**Valid Range:** Typically `0.1` to `1.5`. Values below `0.1` may produce monotonous output; values above `1.5` may produce incoherent audio.

**Sources:** [pocket_tts/models/tts_model.py:331](), [pocket_tts/default_parameters.py:4]()

### LSD Decode Steps (`lsd_decode_steps`)

```mermaid
graph TB
    lsd["lsd_decode_steps"] --> decode["Lagrangian Self Distillation<br/>Decoding Process"]
    decode --> quality["Output Quality"]
    decode --> compute["Computation Time"]
    
    subgraph "Trade-off"
        steps1["1 step<br/>Fast<br/>Good quality"]
        steps2["2-3 steps<br/>Slower<br/>Marginal improvement"]
    end
    
    lsd -.-> steps1
    lsd -.-> steps2
    
    quality --> audio["Generated Audio"]
    compute --> audio
```

**Purpose:** Specifies the number of iterative refinement steps in the Lagrangian Self Distillation (LSD) decoding process.

**Usage:** Passed to `FlowLMModel._sample_next_latent()` on each generation step via `_run_flow_lm_and_increment_step` [pocket_tts/models/tts_model.py:330]().

**Behavior:**
- **1 step (default [pocket_tts/default_parameters.py:5]())**: Single-pass decoding. Provides excellent quality-to-speed ratio for most applications.
- **2-3 steps**: Iterative refinement. May marginally improve quality at the cost of increased computation time. Each additional step approximately doubles generation time.
- **>3 steps**: Diminishing returns. Not recommended unless specific quality requirements demand it.

**Performance Impact:** Each generation step at 12.5 Hz takes approximately 40-80ms with `lsd_decode_steps=1`. Doubling this parameter approximately doubles per-step latency.

**Valid Range:** Positive integers, typically `1` to `5`. Values above `5` provide negligible quality improvement.

**Sources:** [pocket_tts/models/tts_model.py:330](), [pocket_tts/default_parameters.py:5]()

### Noise Clamp (`noise_clamp`)

```mermaid
graph LR
    noise_clamp["noise_clamp"] --> sampling["Noise Sampling"]
    sampling --> clamp_check{"noise_clamp<br/>is not None?"}
    clamp_check -->|Yes| clamped["Clamp to<br/>[-noise_clamp, +noise_clamp]"]
    clamp_check -->|No| unclamped["No clamping"]
    clamped --> latent["Latent codes"]
    unclamped --> latent
    
    subgraph "Use Cases"
        none["None (default)<br/>No restriction"]
        moderate["1.0-2.0<br/>Prevent extremes"]
    end
```

**Purpose:** Limits the maximum absolute value of sampled noise during latent code generation to prevent extreme values.

**Usage:** Applied during noise sampling in `FlowLMModel._sample_next_latent()` [pocket_tts/models/tts_model.py:332]().

**Behavior:**
- **`None` (default [pocket_tts/default_parameters.py:6]())**: No clamping applied. Allows full range of noise values as determined by temperature.
- **Positive float**: Clamps sampled noise to the range `[-noise_clamp, +noise_clamp]`. Prevents extreme outliers that could cause audio artifacts.

**When to Use:**
- Keep at `None` for most applications.
- Set to `1.0-2.0` if experiencing audio artifacts or instability with high temperature.
- Lower values (e.g., `0.5`) produce more conservative generation similar to lower temperature.

**Valid Range:** `None` or positive float values, typically `0.5` to `3.0`.

**Sources:** [pocket_tts/models/tts_model.py:332](), [pocket_tts/default_parameters.py:6]()

### EOS Threshold (`eos_threshold`)

```mermaid
graph TB
    eos_threshold["eos_threshold"] --> eos_head["EOS Head Prediction"]
    eos_head --> compare{"Prediction ><br/>eos_threshold?"}
    compare -->|Yes| eos_detected["EOS Detected<br/>is_eos = True"]
    compare -->|No| continue["Continue Generation"]
    
    eos_detected --> frames_after["Generate<br/>frames_after_eos<br/>additional frames"]
    frames_after --> stop["Stop Generation"]
    
    subgraph "Threshold Settings"
        low["-6.0 to -5.0<br/>Shorter output"]
        default["-4.0 (default)<br/>Balanced"]
        high["-3.0 to -2.0<br/>Longer output"]
    end
```

**Purpose:** Controls when the model decides to stop generating audio by setting the threshold for end-of-sequence (EOS) detection.

**Usage:** Applied when checking the EOS head prediction in `FlowLMModel._sample_next_latent()` [pocket_tts/models/tts_model.py:333](). The EOS decision is evaluated in the `_autoregressive_generation` loop [pocket_tts/models/tts_model.py:608-610]().

**Behavior:**
- The EOS head produces a logit value representing the model's confidence that generation should end.
- When `eos_logit > eos_threshold`, EOS is detected and `is_eos` becomes `True`.
- **Lower thresholds (-6.0 to -5.0)**: More sensitive to EOS signals. Generation ends earlier, producing shorter utterances.
- **Default (-4.0 [pocket_tts/default_parameters.py:7]())**: Balanced stopping behavior suitable for most texts.
- **Higher thresholds (-3.0 to -2.0)**: Less sensitive to EOS signals. Generation continues longer, potentially adding trailing silence or repetition.

**Max Length Protection:** If EOS is never detected, generation stops after reaching a `max_gen_len` estimate based on token count [pocket_tts/models/tts_model.py:566-567](). This prevents infinite generation.

**Valid Range:** Typically `-8.0` to `-2.0`. Values outside this range may cause premature termination or excessive generation.

**Sources:** [pocket_tts/models/tts_model.py:333](), [pocket_tts/models/tts_model.py:608-610](), [pocket_tts/default_parameters.py:7]()

### Frames After EOS (`frames_after_eos`)

```mermaid
graph LR
    frames_after_eos["frames_after_eos"] --> check{"Explicitly<br/>provided?"}
    check -->|No| auto["Auto-determine<br/>from text length"]
    check -->|Yes| use["Use provided value"]
    
    auto --> short["≤4 words:<br/>3 frames"]
    auto --> long[">4 words:<br/>1 frame"]
    
    short --> generate["Continue generation<br/>after EOS detected"]
    long --> generate
    use --> generate
    
    generate --> stop["Stop at<br/>eos_step + frames_after_eos"]
    
    subgraph "Frame Duration"
        duration["1 frame = 80ms<br/>@ 12.5 Hz"]
    end
```

**Purpose:** Specifies how many additional latent frames to generate after EOS detection to ensure natural audio ending.

**Usage:** Used in generation methods and evaluated in the autoregressive loop [pocket_tts/models/tts_model.py:610]().

**Auto-determination:** If `None` [pocket_tts/default_parameters.py:8()], the value is automatically set based on text length [pocket_tts/models/tts_model.py:721-725]():
- **Short text (≤4 words)**: `3 frames` (~240ms of additional audio).
- **Longer text**: `1 frame` (~80ms of additional audio).
- **Plus 2 frames** added during chunking [pocket_tts/models/tts_model.py:484]().

**Behavior:**
- After EOS is detected at step N, generation continues until step `N + frames_after_eos`.
- Each frame represents 80ms of audio (12.5 Hz generation rate).
- Ensures smooth ending without abrupt cutoff.

**Valid Range:** Non-negative integers, typically `0` to `5`.

**Sources:** [pocket_tts/models/tts_model.py:610](), [pocket_tts/models/tts_model.py:721-725](), [pocket_tts/models/tts_model.py:484](), [pocket_tts/default_parameters.py:8]()

### Maximum Tokens (`max_tokens`)

**Purpose:** Defines the chunk size limit for text segmentation before tokenization and conditioning.

**Usage:** Controlled by constants like `MAX_TOKEN_PER_CHUNK` (`50`) and `MAX_TOKEN_PER_CHUNK_TEACHER_FORCED` (`25`) in [pocket_tts/default_parameters.py:10-12]().

**Behavior:**
- Long texts are split using `split_into_best_sentences()` to fit within this token limit per processing chunk [tests/test_teacher_force_previous_chunk.py:26-35]().
- Lower limits help maintain temporal coherence and enable continuous streaming with `teacher_force_previous_chunk=True`.

**Sources:** [pocket_tts/default_parameters.py:10-12](), [tests/test_teacher_force_previous_chunk.py:26-35]()

## Parameter Flow Through Generation Pipeline

```mermaid
graph TB
    load["TTSModel.load_model(<br/>variant, temp, lsd_decode_steps,<br/>noise_clamp, eos_threshold)"]
    
    load --> init["TTSModel.__init__()"]
    init --> store["Store parameters<br/>as instance attributes"]
    
    store --> gen_stream["generate_audio_stream()"]
    gen_stream --> prepare["Prepare text<br/>Auto-determine frames_after_eos"]
    
    prepare --> generate["_generate()"]
    generate --> auto["_autoregressive_generation()"]
    
    auto --> loop["Generation Loop"]
    
    loop --> flow_lm["_run_flow_lm_and_increment_step()"]
    flow_lm --> sample["FlowLMModel._sample_next_latent(<br/>lsd_decode_steps, temp,<br/>noise_clamp, eos_threshold)"]
    
    sample --> eos_check{"is_eos > 0?"}
    eos_check -->|Yes| count["Count frames<br/>after EOS"]
    eos_check -->|No| loop
    
    count --> check_frames{"step >= eos_step +<br/>frames_after_eos?"}
    check_frames -->|Yes| stop["Stop Generation"]
    check_frames -->|No| loop
    
    loop --> max_check{"step >= max_gen_len?"}
    max_check -->|Yes| stop
    max_check -->|No| loop
```

**Sources:** [pocket_tts/models/tts_model.py:207-251](), [pocket_tts/models/tts_model.py:432-490](), [pocket_tts/models/tts_model.py:592-626](), [pocket_tts/models/tts_model.py:326-335]()

## Parameter Interactions and Trade-offs

### Quality vs Speed

```mermaid
graph LR
    subgraph "Fast Generation"
        fast_params["temp: 0.3<br/>lsd_decode_steps: 1<br/>eos_threshold: -4.0"]
        fast_result["~40-80ms per frame<br/>Good quality<br/>Recommended"]
    end
    
    subgraph "High Quality"
        quality_params["temp: 0.3<br/>lsd_decode_steps: 2<br/>eos_threshold: -4.5"]
        quality_result["~80-160ms per frame<br/>Marginal improvement<br/>2x slower"]
    end
    
    fast_params --> fast_result
    quality_params --> quality_result
```

**Key Trade-off:** The `lsd_decode_steps` parameter has the most significant impact on generation speed. Increasing from 1 to 2 steps approximately doubles the time per frame while providing only marginal quality improvements.

### Diversity vs Consistency

| Temperature | Noise Clamp | Behavior |
|-------------|-------------|----------|
| 0.3 | `None` | Balanced (default) |
| 0.1 | `None` | Conservative, consistent |
| 0.8 | `None` | Diverse, creative |
| 0.8 | 1.5 | Diverse but controlled |
| 0.1 | 0.8 | Very conservative |

**Interaction:** `noise_clamp` acts as a safety mechanism when using higher temperatures. Setting `noise_clamp=1.5` with `temp=0.8` provides diversity while preventing extreme outliers.

### Length Control

The combination of `eos_threshold` and `frames_after_eos` determines output length:

| EOS Threshold | Frames After EOS | Effect |
|---------------|------------------|--------|
| -5.0 | 1 | Shorter, crisp endings |
| -4.0 | Auto (1-3) | Balanced (default) |
| -3.0 | 3 | Longer, more trailing audio |

**Auto-determination:** When `frames_after_eos=None`, the system adapts based on input text length [pocket_tts/models/tts_model.py:721-725](), adding more frames for short utterances to ensure natural endings.

**Sources:** [pocket_tts/models/tts_model.py:326-335](), [pocket_tts/models/tts_model.py:721-725]()

## Practical Tuning Guide

### Common Use Cases

**Interactive Applications (Low Latency Required)**
```python
model = TTSModel.load_model(
    temp=0.3,
    lsd_decode_steps=1,
    eos_threshold=-4.0
)
```
Prioritizes speed while maintaining quality. Achieves ~6x real-time generation.

**Audiobook/Podcast Production (Quality Priority)**
```python
model = TTSModel.load_model(
    temp=0.3,
    lsd_decode_steps=2,
    eos_threshold=-4.5
)
```
Accepts 2x slower generation for marginally improved consistency.

**Creative/Expressive Content**
```python
model = TTSModel.load_model(
    temp=0.8,
    lsd_decode_steps=1,
    noise_clamp=1.5
)
```
Increases diversity while using noise clamping to maintain stability.

**Sources:** [pocket_tts/models/tts_model.py:207-251](), [pocket_tts/default_parameters.py:3-7]()

## Implementation Details

### Parameter Storage and Access

Parameters are stored as instance attributes in `TTSModel.__init__()` [pocket_tts/models/tts_model.py:81-84]():

```python
self.temp = temp
self.lsd_decode_steps = lsd_decode_steps
self.noise_clamp = noise_clamp
self.eos_threshold = eos_threshold
```

These attributes are accessed during generation in `_run_flow_lm_and_increment_step()` [pocket_tts/models/tts_model.py:330-333]():

```python
lsd_decode_steps=self.lsd_decode_steps,
temp=self.temp,
noise_clamp=self.noise_clamp,
eos_threshold=self.eos_threshold,
```

**Sources:** [pocket_tts/models/tts_model.py:81-84](), [pocket_tts/models/tts_model.py:330-333]()

### Generation Rate Context

All frame-based parameters relate to the 12.5 Hz generation rate:
- 1 frame = 80ms of audio.
- Text is processed upfront, then frames are generated autoregressively.
- Each frame requires one call to `FlowLMModel._sample_next_latent()`.
- Mimi decoding processes chunks of latent frames into audio samples.

**Sources:** [pocket_tts/models/tts_model.py:592-626](), [pocket_tts/models/tts_model.py:326-335]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/config/dutch_24l.yaml](pocket_tts/config/dutch_24l.yaml)
- [pocket_tts/config/english.yaml](pocket_tts/config/english.yaml)
- [pocket_tts/config/english_2m_2026-10.yaml](pocket_tts/config/english_2m_2026-10.yaml)
- [pocket_tts/config/english_2m_refl_2026-10.yaml](pocket_tts/config/english_2m_refl_2026-10.yaml)
- [pocket_tts/config/english_7m_2026-10.yaml](pocket_tts/config/english_7m_2026-10.yaml)
- [pocket_tts/config/english_7m_refl_2026-10.yaml](pocket_tts/config/english_7m_refl_2026-10.yaml)
- [pocket_tts/config/french.yaml](pocket_tts/config/french.yaml)
- [pocket_tts/config/french_24l.yaml](pocket_tts/config/french_24l.yaml)
- [pocket_tts/config/german_24l.yaml](pocket_tts/config/german_24l.yaml)
- [pocket_tts/config/portuguese_24l.yaml](pocket_tts/config/portuguese_24l.yaml)
- [pocket_tts/config/spanish_24l.yaml](pocket_tts/config/spanish_24l.yaml)
- [pocket_tts/utils/weights_loading.py](pocket_tts/utils/weights_loading.py)

</details>



## Purpose and Scope

This document details **model variants** and language configurations in Pocket TTS. A variant defines a specific trained version of the text-to-speech system via a YAML configuration file (`pocket_tts/config/*.yaml`) [pocket_tts/config/english.yaml:1-68](), specifying transformer layer depths, dimensions, tokenizer paths, and remote Hugging Face artifact URIs (`hf://...`) [pocket_tts/config/english.yaml:3-30](). This page covers variant schemas, dated/parameter-scaled variants (such as 2m, 7m, 24l, and REFL fine-tunes), and the weights loading implementation (`pocket_tts/utils/weights_loading.py`) [pocket_tts/utils/weights_loading.py:1-111]().

Sources: [pocket_tts/config/english.yaml:1-68](), [pocket_tts/utils/weights_loading.py:1-111]()

---

## Language Configurations and YAML Schemas

Pocket TTS supports multiple language variants and architecture profiles. Each profile is defined in a YAML configuration file that sets parameters for `flow_lm` and `mimi` components [pocket_tts/config/english.yaml:14-68](). Configurations include URLs for model weights, weights without voice cloning, tokenizers, character substitution rules (`replace_characters`), and temperature defaults [pocket_tts/config/english.yaml:1-30]().

For instance, standard and 24-layer variants configure deep or shallow transformers:
- Standard English / French configurations use 6 transformer layers in `flow_lm.transformer` [pocket_tts/config/english.yaml:25]()
- Expanded language packs like `french_24l.yaml`, `german_24l.yaml`, `spanish_24l.yaml`, `portuguese_24l.yaml`, and `dutch_24l.yaml` scale `num_layers` to 24 for enhanced prosodic modeling [pocket_tts/config/french_24l.yaml:33](), [pocket_tts/config/german_24l.yaml:32](), [pocket_tts/config/spanish_24l.yaml:32](), [pocket_tts/config/portuguese_24l.yaml:30](), [pocket_tts/config/dutch_24l.yaml:30]().

Sources: [pocket_tts/config/english.yaml:1-68](), [pocket_tts/config/french_24l.yaml:1-76](), [pocket_tts/config/german_24l.yaml:1-75](), [pocket_tts/config/spanish_24l.yaml:1-75](), [pocket_tts/config/portuguese_24l.yaml:1-73](), [pocket_tts/config/dutch_24l.yaml:1-73]()

---

## Dated and Parameter-Scaled Variants

Beyond standard language configurations, Pocket TTS provides dated experimental and parameter-scaled variants (e.g., `english_2m_2026-10`, `english_7m_2026-10`, and REFL reward-fine-tuned variants) [pocket_tts/config/english_2m_2026-10.yaml:1-96](), [pocket_tts/config/english_7m_2026-10.yaml:1-95](), [pocket_tts/config/english_2m_refl_2026-10.yaml:1-96](), [pocket_tts/config/english_7m_refl_2026-10.yaml:1-95](). These configurations customize flow types (`pointwise` vs `drifting`), dimension scaling, tokenizers (`sentencepiece`), and dedicated decoder architectures (`decoder_seanet` and `decoder_transformer`) [pocket_tts/config/english_2m_2026-10.yaml:17-95](), [pocket_tts/config/english_7m_2026-10.yaml:17-94]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_ENG["English Configs"]
        NL_FR["French 24L Configs"]
        NL_SCALE["Parameter Scaled (2M/7M)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_YAML["YAML Loader<br/>(pocket_tts/config/*.yaml)"]
        CE_FLOW["FlowLMModel<br/>(flow_lm config block)"]
        CE_MIMI["MimiModel<br/>(mimi config block)"]
        CE_LOAD["weights_loading.py<br/>(get_flow_lm_state_dict / get_mimi_state_dict)"]
    end

    NL_ENG --> CE_YAML
    NL_FR --> CE_YAML
    NL_SCALE --> CE_YAML
    
    CE_YAML --> CE_FLOW
    CE_YAML --> CE_MIMI
    CE_FLOW --> CE_LOAD
    CE_MIMI --> CE_LOAD
```

**Title: Natural Language Space to Code Entity Space: Variant Mapping**

Sources: [pocket_tts/config/english_2m_2026-10.yaml:1-96](), [pocket_tts/config/english_7m_2026-10.yaml:1-95](), [pocket_tts/config/english_2m_refl_2026-10.yaml:1-96](), [pocket_tts/config/english_7m_refl_2026-10.yaml:1-95]()

---

## Weights Loading and State Dictionary Transformation

Weights loading is handled by utility functions in `pocket_tts/utils/weights_loading.py` [pocket_tts/utils/weights_loading.py:1-111](). These functions read safetensors files and clean/remap parameter keys to align with the instantiated model architectures.

### FlowLM State Dictionary Mapping
`get_flow_lm_state_dict(path: Path)` opens safetensors checkpoints, filters out lookup table embeddings (`flow.w_s_t.*`, `transcript_in_segment.learnt_padding`, `speaker_wavs.learnt_padding`, `num_ema_updates`), and remaps internal conditioner and attention projection keys [pocket_tts/utils/weights_loading.py:7-30]():
- `condition_provider.conditioners.transcript_in_segment.embed.weight` $\rightarrow$ `conditioner.embed.weight` [pocket_tts/utils/weights_loading.py:20-21]()
- `condition_provider.conditioners.speaker_wavs.output_proj.weight` $\rightarrow$ `speaker_proj_weight` [pocket_tts/utils/weights_loading.py:22-23]()
- `fuser.padding_value` $\rightarrow$ `bos_before_voice` [pocket_tts/utils/weights_loading.py:24-25]()
- `.self_attn.in_proj_weight` $\rightarrow$ `.self_attn.in_proj.weight` [pocket_tts/utils/weights_loading.py:27]()

### Mimi State Dictionary Mapping
`get_mimi_state_dict(path: Path)` processes audio codec weights, handling weight normalization (`weight_g` and `weight_v` tensors combined via `torch._weight_norm`), stripping vector quantization (`vq`) codebooks, and normalizing convolutional layer names [pocket_tts/utils/weights_loading.py:33-84]().

### Training Checkpoints
`get_training_checkpoint_state_dicts(path, use_ema=True)` extracts `flow_lm` and `mimi` state dictionaries from `.pt` training checkpoints, optionally overlaying Exponential Moving Average (EMA) shadow weights onto the student model parameters [pocket_tts/utils/weights_loading.py:87-111]().

Sources: [pocket_tts/utils/weights_loading.py:1-111]()

---

## Variant Resolution and Loading Pipeline

The execution flow from selecting a high-level language variant to loading tensors into model instances connects user-facing variant names to underlying loading functions.

```mermaid
sequenceDiagram
    participant NL as "User Request / CLI"
    participant YAML as "Variant YAML Config"
    participant DL as "download_if_necessary"
    participant WL as "weights_loading.py"
    participant MOD as "FlowLMModel / MimiModel"

    NL->>YAML: "Load variant config (e.g. french_24l.yaml)"
    YAML-->>DL: "Retrieve weights_path URI (hf://...)"
    DL-->>WL: "Local safetensors file Path"
    
    alt FlowLM Weights
        WL->>WL: "get_flow_lm_state_dict(path)"
        WL-->>MOD: "Cleaned FlowLM state_dict"
    else Mimi Weights
        WL->>WL: "get_mimi_state_dict(path)"
        WL-->>MOD: "Cleaned Mimi state_dict"
    end
    
    MOD-->>NL: "Fully Initialized Model Variant"
```

**Title: Natural Language Space to Code Entity Space: Variant Resolution Pipeline**

Sources: [pocket_tts/config/french_24l.yaml:1-76](), [pocket_tts/utils/weights_loading.py:7-84]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/utils/utils.py](pocket_tts/utils/utils.py)

</details>





## Purpose and Scope

This document describes how Pocket TTS manages external resources including model weights, audio files, voice embeddings, and cached data. Resource management encompasses:

- **Download Management**: Fetching resources from HTTP/HTTPS URLs and Hugging Face Hub (`[pocket_tts/utils/utils.py:106-129]()`).
- **Cache System**: Local caching of downloaded resources and computed voice states (`[pocket_tts/utils/utils.py:54-57]()`).
- **Predefined Voices**: Accessing pre-computed voice embeddings available from Hugging Face (`[pocket_tts/utils/utils.py:50-52]()`).
- **Memory Utilities**: Tools for monitoring resource usage and parameter counts (`[pocket_tts/utils/utils.py:60-77]()`).

For details on voice state caching specifically, see [Voice State Management](#3.2). For the overall caching architecture, see [Caching System](#7.1). For downloading logic, see [Download Management](#7.3).

## Resource Flow Overview

The following diagram illustrates how resources flow from external sources through the download and caching system to the TTS components:

```mermaid
flowchart TB
    subgraph "External Sources"
        HF["Hugging Face Hub<br/>kyutai/pocket-tts-*"]
        HTTP["HTTP/HTTPS URLs"]
        FS["Local File System"]
    end
    
    subgraph "Download Layer"
        DIN["download_if_necessary()"]
    end
    
    subgraph "Cache Layer"
        CACHE_DIR["~/.cache/pocket_tts/"]
        HASH["SHA256-named files<br/>for HTTP downloads"]
        HF_CACHE["HF Hub cache<br/>via hf_hub_download"]
    end
    
    subgraph "Resource Consumers"
        TTSModel["TTSModel.load_model()"]
        VOICE_LOAD["get_predefined_voice()"]
    end
    
    HF -->|"hf://"| DIN
    HTTP -->|"http(s)://"| DIN
    FS -->|"local path"| DIN
    
    DIN -->|"HTTP downloads"| HASH
    DIN -->|"HF downloads"| HF_CACHE
    DIN -->|"local paths"| FS
    
    HASH --> CACHE_DIR
    HF_CACHE -.->|"managed by<br/>huggingface_hub"| CACHE_DIR
    
    CACHE_DIR --> TTSModel
    CACHE_DIR --> VOICE_LOAD
```

**Sources:** [pocket_tts/utils/utils.py:106-129]()

## Cache Directory Structure

Pocket TTS uses a centralized cache directory for storing downloaded resources. The cache directory is created by the `make_cache_directory()` function (`[pocket_tts/utils/utils.py:54-57]()`).

### Cache Location

The cache directory is located at:
```
~/.cache/pocket_tts/
```
`[pocket_tts/utils/utils.py:55-55]()`

### Directory Creation

The cache directory is created lazily when needed, with all parent directories created if they don't exist:

`[pocket_tts/utils/utils.py:54-57]()`

### Cache Contents

| Resource Type | File Pattern | Description |
|--------------|-------------|-------------|
| HTTP Downloads | `{sha256}.{ext}` | Files downloaded from HTTP/HTTPS URLs, named by SHA256 hash (`[pocket_tts/utils/utils.py:109-110]()`). |
| Predefined Voices | (via HF Hub) | Voice embeddings cached by `huggingface_hub` (`[pocket_tts/utils/utils.py:126-127]()`). |
| Model Weights | (via HF Hub) | Model checkpoint files cached by `huggingface_hub` (`[pocket_tts/utils/utils.py:126-127]()`). |

**Sources:** [pocket_tts/utils/utils.py:54-57](), [pocket_tts/utils/utils.py:106-129]()

## Download Management System

The `download_if_necessary()` function is the central entry point for all resource downloads (`[pocket_tts/utils/utils.py:106-130]`). It handles multiple URL schemes and implements caching to avoid redundant downloads.

```mermaid
flowchart TB
    START["download_if_necessary(file_path)"]
    
    CHECK_HTTP{"Starts with<br/>http:// or https://?"}
    CHECK_HF{"Starts with<br/>hf://?"}
    LOCAL["Return Path(file_path)"]
    
    HTTP_CACHE["Compute SHA256 hash<br/>of URL"]
    HTTP_CHECK{"File exists<br/>in cache?"}
    HTTP_DOWNLOAD["requests.get(file_path)<br/>Save to cache"]
    HTTP_RETURN["Return cached Path"]
    
    HF_PARSE["Parse hf://org/repo/path@rev"]
    HF_CALL["hf_hub_download()<br/>repo_id, filename, revision"]
    HF_RETURN["Return HF cache Path"]
    
    START --> CHECK_HTTP
    CHECK_HTTP -->|"Yes"| HTTP_CACHE
    CHECK_HTTP -->|"No"| CHECK_HF
    
    HTTP_CACHE --> HTTP_CHECK
    HTTP_CHECK -->|"No"| HTTP_DOWNLOAD
    HTTP_CHECK -->|"Yes"| HTTP_RETURN
    HTTP_DOWNLOAD --> HTTP_RETURN
    
    CHECK_HF -->|"Yes"| HF_PARSE
    CHECK_HF -->|"No"| LOCAL
    
    HF_PARSE --> HF_CALL
    HF_CALL --> HF_RETURN
```

**Sources:** [pocket_tts/utils/utils.py:106-129]()

### URL Scheme Handling

The function supports three types of resource locations:

#### 1. HTTP/HTTPS URLs
Files are downloaded using `requests` and cached with SHA256-based naming in the `pocket_tts` cache directory (`[pocket_tts/utils/utils.py:107-116]()`). Identical URLs map to the same cached file.

#### 2. Hugging Face Hub URLs
Resources use the `hf://` scheme (e.g., `hf://org/repo/path/file@revision`). The function parses the repository ID, filename, and optional revision before calling `hf_hub_download()` (`[pocket_tts/utils/utils.py:117-127]()`).

#### 3. Local File Paths
If no network scheme is detected, the string is treated as a local filesystem path (`[pocket_tts/utils/utils.py:128-129]()`).

For details, see [Download Management](#7.3).

## Predefined Voice Resources

Pocket TTS provides access to predefined voice embeddings and their source audio origins (`[pocket_tts/utils/utils.py:19-47]()`).

### Available Predefined Voices

The dictionary `_ORIGINS_OF_PREDEFINED_VOICES` maps voice names to their original source audio or hosted assets on Hugging Face Hub (`[pocket_tts/utils/utils.py:19-47]()`).

| Voice Name | Source URL |
|-----------|------------|
| cosette | `hf://kyutai/tts-voices/expresso/ex04-ex02_confused_001_channel1_499s.wav` (`[pocket_tts/utils/utils.py:20-20]`) |
| marius | `hf://kyutai/tts-voices/voice-donations/Selfie.wav` (`[pocket_tts/utils/utils.py:21-21]`) |
| alba | `hf://kyutai/tts-voices/alba-mackenna/casual.wav` (`[pocket_tts/utils/utils.py:23-23]`) |
| jean | `hf://kyutai/tts-voices/ears/p010/freeform_speech_01_enhanced.wav` (`[pocket_tts/utils/utils.py:24-24]`) |

**Sources:** [pocket_tts/utils/utils.py:19-47]()

### Voice Loading Mechanism

The `get_predefined_voice()` function generates a URL for pre-computed Safetensors embeddings:

`[pocket_tts/utils/utils.py:50-52]()`

These embeddings are hosted in the `kyutai/pocket-tts-without-voice-cloning` repository (`[pocket_tts/utils/utils.py:51-51]()`). 

For details, see [Predefined Voices](#7.2).

## Memory and Performance Utilities

### Parameter Counting
`print_nb_parameters()` logs the number of parameters in a model, iterating through the `state_dict()` to provide a detailed breakdown and total count (`[pocket_tts/utils/utils.py:60-67]()`).

### Memory Footprint
`size_of_dict()` recursively calculates the total memory size (in bytes) of a dictionary containing PyTorch tensors (`[pocket_tts/utils/utils.py:70-77]()`).

### Execution Time
The `display_execution_time` context manager is used to measure and log the duration of tasks in milliseconds (`[pocket_tts/utils/utils.py:80-103]()`).

**Sources:** [pocket_tts/utils/utils.py:60-103]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/utils/utils.py](pocket_tts/utils/utils.py)

</details>



## Purpose and Scope

This document describes the multi-layered caching system in Pocket TTS that optimizes performance by avoiding redundant downloads, computations, and file I/O operations. The caching system operates at distinct levels: file system caching for downloaded resources via HTTP/HTTPS, Hugging Face Hub internal caching for model weights and datasets (`hf://`), and efficient predefined voice lookups [pocket_tts/utils/utils.py:19-129]().

For information about model loading and weights management, see [Configuration](#6). For details on voice state generation and usage, see [Voice State Management](#3.2).

Sources: [pocket_tts/utils/utils.py:19-129]()

## Caching Architecture Overview

The Pocket TTS caching system consists of multiple layers that work together to minimize latency and resource usage.

**Diagram: Multi-Layer Caching Architecture**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        USER["UserRequestsTTSGeneration"]
    end
    
    subgraph "CodeEntitySpace"
        DL_FUNC["download_if_necessary()"]
        CACHE_DIR["make_cache_directory()"]
        HF_DL["hf_hub_download()"]
        PREDEF["get_predefined_voice()"]
    end
    
    subgraph "FileSystemStorage"
        LOCAL_CACHE["~/.cache/pocket_tts/"]
        HF_CACHE["~/.cache/huggingface/hub/"]
    end
    
    USER --> PREDEF
    USER --> DL_FUNC
    DL_FUNC -->|HTTP/HTTPS| CACHE_DIR
    DL_FUNC -->|hf://| HF_DL
    CACHE_DIR --> LOCAL_CACHE
    HF_DL --> HF_CACHE
```
Sources: [pocket_tts/utils/utils.py:50-57](), [pocket_tts/utils/utils.py:106-129]()

## File System Cache Directory

The file system cache is created at `~/.cache/pocket_tts` and stores downloaded audio files and other resources that need to persist across program executions.

### Cache Directory Creation

The `make_cache_directory()` function creates the cache directory with proper parent directory creation [pocket_tts/utils/utils.py:54-57]():

```python
def make_cache_directory() -> Path:
    cache_dir = Path.home() / ".cache" / "pocket_tts"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir
```

| Attribute | Value |
|-----------|-------|
| **Location** | `~/.cache/pocket_tts` |
| **Creation** | Automatic on first use in `download_if_necessary()` [pocket_tts/utils/utils.py:106-116]() |
| **Permissions** | Inherits from user's home directory |
| **Purpose** | Store downloaded HTTP/HTTPS resources |

Sources: [pocket_tts/utils/utils.py:54-57](), [pocket_tts/utils/utils.py:106-116]()

## Download Caching Mechanism

The `download_if_necessary()` function handles three types of resource locations with different caching strategies [pocket_tts/utils/utils.py:106-129]().

**Diagram: Download Resolution and Caching Flow**
```mermaid
flowchart TD
    START["download_if_necessary(file_path)"]
    
    CHECK_HTTP{"Is HTTP/HTTPS?"}
    CHECK_HF{"Is hf:// Protocol?"}
    
    HTTP_HASH["Compute sha256 hash<br/>of URL and get suffix"]
    CACHE_FILE["cached_file = cache_dir / hash"]
    CHECK_EXISTS{"cached_file.exists()?"}
    
    DOWNLOAD["requests.get(file_path)<br/>Write to cached_file"]
    RETURN_CACHED["Return Path(cached_file)"]
    
    HF_PARSE["Parse repo_id, filename, revision"]
    HF_DOWNLOAD["hf_hub_download(...)"]
    RETURN_HF["Return Path(cached_file)"]
    
    RETURN_LOCAL["Return Path(file_path)"]
    
    START --> CHECK_HTTP
    CHECK_HTTP -->|Yes| HTTP_HASH
    CHECK_HTTP -->|No| CHECK_HF
    
    HTTP_HASH --> CACHE_FILE
    CACHE_FILE --> CHECK_EXISTS
    CHECK_EXISTS -->|No| DOWNLOAD
    CHECK_EXISTS -->|Yes| RETURN_CACHED
    DOWNLOAD --> RETURN_CACHED
    
    CHECK_HF -->|Yes| HF_PARSE
    CHECK_HF -->|No| RETURN_LOCAL
    
    HF_PARSE --> HF_DOWNLOAD
    HF_DOWNLOAD --> RETURN_HF
```
Sources: [pocket_tts/utils/utils.py:106-129]()

### HTTP/HTTPS Caching Strategy

For HTTP and HTTPS URLs, files are cached with content-addressable naming to prevent redundant downloads:

1. **Hash Generation**: A SHA256 hash is generated from the encoded URL string [pocket_tts/utils/utils.py:110-110]().
2. **Extension Preservation**: The original file extension is appended to the hash to maintain file type integrity [pocket_tts/utils/utils.py:109-110]().
3. **Cache Check**: If the file already exists in the cache directory, the download is skipped [pocket_tts/utils/utils.py:111-111]().
4. **Download**: If missing, the file is fetched via `requests.get()` and written to disk [pocket_tts/utils/utils.py:112-115]().

Sources: [pocket_tts/utils/utils.py:106-116]()

### Hugging Face Protocol Caching

For `hf://` URLs, the system leverages the `huggingface_hub` library's native caching mechanism via `hf_hub_download()` [pocket_tts/utils/utils.py:117-127]().

- **URL Parsing**: Removes the `hf://` prefix, extracts the `repo_id`, `filename`, and optional git revision separated by `@` [pocket_tts/utils/utils.py:118-125]().
- **Native Caching**: Delegates storage and retrieval to `hf_hub_download()`, which populates `~/.cache/huggingface/hub` [pocket_tts/utils/utils.py:126-127]().

Sources: [pocket_tts/utils/utils.py:117-127]()

### Local File Passthrough

For local file paths that do not match `http://`, `https://`, or `hf://`, `download_if_necessary()` returns a `Path` object directly without modifications [pocket_tts/utils/utils.py:128-129]().

Sources: [pocket_tts/utils/utils.py:128-129]()

## Predefined Voice Caching

Pocket TTS includes predefined voices mapped in `_ORIGINS_OF_PREDEFINED_VOICES` [pocket_tts/utils/utils.py:19-47]() and pre-computed speaker embeddings via `get_predefined_voice()` [pocket_tts/utils/utils.py:50-52]().

### Voice Origin Mapping

Selected predefined voices include:
- `alba`: `hf://kyutai/tts-voices/alba-mackenna/casual.wav` [pocket_tts/utils/utils.py:23-23]()
- `marius`: `hf://kyutai/tts-voices/voice-donations/Selfie.wav` [pocket_tts/utils/utils.py:21-21]()
- `javert`: `hf://kyutai/tts-voices/voice-donations/Butter.wav` [pocket_tts/utils/utils.py:22-22]()

### Safetensors Embeddings

The `get_predefined_voice()` function builds paths pointing to precomputed `.safetensors` embeddings [pocket_tts/utils/utils.py:50-52]():

```python
def get_predefined_voice(language: str, name: str) -> str:
    return f"hf://kyutai/pocket-tts-without-voice-cloning/languages/{language}/embeddings/{name}.safetensors@a7056f505a4a8ca72d8b5fb1440071d6f1a35739"
```

This bypasses real-time Mimi audio encoding during voice cloning initialization by fetching precomputed embeddings directly through `download_if_necessary()`.

Sources: [pocket_tts/utils/utils.py:19-52]()

## Cache Management Utilities

Pocket TTS provides diagnostic helper utilities to monitor memory footprint and execution timing associated with cached structures:

- `print_nb_parameters()`: Logs individual and total parameter counts for PyTorch models [pocket_tts/utils/utils.py:60-68]().
- `size_of_dict()`: Recursively computes memory usage in bytes for state dictionaries [pocket_tts/utils/utils.py:70-77]().
- `display_execution_time`: Context manager timing tasks to profile cache efficiency [pocket_tts/utils/utils.py:80-104]().

Sources: [pocket_tts/utils/utils.py:60-104]()

---

# Page: Predefined Voices

# Predefined Voices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/static/index.html](pocket_tts/static/index.html)
- [pocket_tts/utils/utils.py](pocket_tts/utils/utils.py)
- [scripts/generate_default_voices.py](scripts/generate_default_voices.py)

</details>



This page documents the predefined voices included with Pocket TTS, their storage locations on Hugging Face Hub, technical format details, generation scripts, and usage patterns. These voices provide ready-to-use voice options without requiring manual voice cloning from raw audio files.

## Overview

Pocket TTS includes a catalog of predefined voices stored as pre-computed voice embeddings on Hugging Face Hub. These voices are distributed as `.safetensors` files containing the `audio_prompt` tensor, which eliminates the need for real-time audio encoding during voice state creation. This provides significantly faster loading compared to processing raw audio files.

The mapping of voice names to their original source audio files is maintained in `_ORIGINS_OF_PREDEFINED_VOICES` [pocket_tts/utils/utils.py:19-47]().

Sources: [pocket_tts/utils/utils.py:19-47]()

## Voice Catalog

The following table lists the predefined voices, including additional international voices (such as Italian, Spanish, German, Portuguese, and French):

| Voice Name | Language | Source / Location Format |
|------------|----------|--------------------------|
| `cosette` | en | `hf://kyutai/tts-voices/expresso/ex04-ex02_confused_001_channel1_499s.wav` [pocket_tts/utils/utils.py:20]() |
| `marius` | en | `hf://kyutai/tts-voices/voice-donations/Selfie.wav` [pocket_tts/utils/utils.py:21]() |
| `javert` | en | `hf://kyutai/tts-voices/voice-donations/Butter.wav` [pocket_tts/utils/utils.py:22]() |
| `alba` | en | `hf://kyutai/tts-voices/alba-mackenna/casual.wav` [pocket_tts/utils/utils.py:23]() |
| `jean` | en | `hf://kyutai/tts-voices/ears/p010/freeform_speech_01_enhanced.wav` [pocket_tts/utils/utils.py:24]() |
| `anna` | en | `hf://kyutai/tts-voices/vctk/p228_023_enhanced.wav` [pocket_tts/utils/utils.py:25]() |
| `vera` | en | `hf://kyutai/tts-voices/vctk/p229_023_enhanced.wav` [pocket_tts/utils/utils.py:26]() |
| `fantine` | en | `hf://kyutai/tts-voices/vctk/p244_023_enhanced.wav` [pocket_tts/utils/utils.py:27]() |
| `charles` | en | `hf://kyutai/tts-voices/vctk/p254_023_enhanced.wav` [pocket_tts/utils/utils.py:28]() |
| `paul` | en | `hf://kyutai/tts-voices/vctk/p259_023_enhanced.wav` [pocket_tts/utils/utils.py:29]() |
| `eponine` | en | `hf://kyutai/tts-voices/vctk/p262_023_enhanced.wav` [pocket_tts/utils/utils.py:30]() |
| `azelma` | en | `hf://kyutai/tts-voices/vctk/p303_023_enhanced.wav` [pocket_tts/utils/utils.py:31]() |
| `george` | en | `hf://kyutai/tts-voices/vctk/p315_023_enhanced.wav` [pocket_tts/utils/utils.py:32]() |
| `mary` | en | `hf://kyutai/tts-voices/vctk/p333_023_enhanced.wav` [pocket_tts/utils/utils.py:33]() |
| `jane` | en | `hf://kyutai/tts-voices/vctk/p339_023_enhanced.wav` [pocket_tts/utils/utils.py:34]() |
| `michael` | en | `hf://kyutai/tts-voices/vctk/p360_023_enhanced.wav` [pocket_tts/utils/utils.py:35]() |
| `eve` | en | `hf://kyutai/tts-voices/vctk/p361_023_enhanced.wav` [pocket_tts/utils/utils.py:36]() |
| `bill_boerst` | en | `hf://kyutai/tts-voices/voice-zero/bill_boerst.wav` [pocket_tts/utils/utils.py:37]() |
| `peter_yearsley`| en | `hf://kyutai/tts-voices/voice-zero/peter_yearsley.wav` [pocket_tts/utils/utils.py:38]() |
| `stuart_bell` | en | `hf://kyutai/tts-voices/voice-zero/stuart_bell.wav` [pocket_tts/utils/utils.py:39]() |
| `caro_davy` | en | `hf://kyutai/tts-voices/voice-zero/caro_davy.wav` [pocket_tts/utils/utils.py:40]() |
| `giovanni` | it | `hf://kyutai/pocket-tts/common_voice_it_36520747-enhanced-v2.mp3@64ab...` [pocket_tts/utils/utils.py:41]() |
| `lola` | es | `hf://kyutai/pocket-tts/common_voice_es_19762977-enhanced-v2.mp3@64ab...` [pocket_tts/utils/utils.py:42]() |
| `juergen` | de | `hf://kyutai/pocket-tts/de-DE-juergen.mp3@64ab...` [pocket_tts/utils/utils.py:43]() |
| `rafael` | pt | `hf://kyutai/pocket-tts/g-Vi8PgmSY0-enhanced-v2.wav@64ab...` [pocket_tts/utils/utils.py:44]() |
| `daan` | nl | `hf://kyutai/pocket-tts/cml_tts_nl_11290_9412_000030_0001.flac@2dd9...` [pocket_tts/utils/utils.py:45]() |
| `estelle` | fr | `hf://kyutai/tts-voices/unmute-prod-website/developpeuse-3.wav@1fc7...` [pocket_tts/utils/utils.py:46]() |

Sources: [pocket_tts/utils/utils.py:19-47]()

## Architecture and Data Flow

The system distinguishes between the **Source Audio** (used for reference) and the **Voice Embedding** (used for generation). Predefined voices resolve to their `.safetensors` embedding counterparts via `get_predefined_voice()` [pocket_tts/utils/utils.py:50-51]() to bypass the audio encoding step.

### Entity Mapping: Name to Code

```mermaid
graph TB
    subgraph "Code Entity Space"
        OriginsDict["_ORIGINS_OF_PREDEFINED_VOICES<br/>(dict)"]
        GetVoiceFunc["get_predefined_voice(language, name)<br/>(function)"]
        DownloadFunc["download_if_necessary(file_path)<br/>(function)"]
    end
    
    subgraph "Natural Language Space"
        VoiceName["'alba', 'marius', 'javert'"]
        Language["'english', 'french', etc."]
    end

    subgraph "Remote Resources (HF Hub)"
        AudioRepo["kyutai/tts-voices"]
        EmbedRepo["kyutai/pocket-tts-without-voice-cloning"]
    end

    VoiceName --> OriginsDict
    VoiceName --> GetVoiceFunc
    Language --> GetVoiceFunc
    GetVoiceFunc --> DownloadFunc
    DownloadFunc --> EmbedRepo
    OriginsDict -.reference.-> AudioRepo
```

Sources: [pocket_tts/utils/utils.py:19-51](), [pocket_tts/utils/utils.py:106-129]()

### Voice Loading Pipeline

The following diagram illustrates how a voice name is resolved to a usable tensor during model initialization.

```mermaid
graph LR
    subgraph "Input"
        Name["Voice Name<br/>(e.g. 'alba')"]
    end

    subgraph "Resolution Logic"
        GetPath["get_predefined_voice()"]
        HF_URL["hf://kyutai/pocket-tts-without-voice-cloning/..."]
    end

    subgraph "Resource Management"
        DL["download_if_necessary()"]
        HF_HUB["hf_hub_download()"]
        LocalFile["Local .safetensors Path"]
    end

    subgraph "Loading"
        SafeLoad["safetensors.torch.load_file()"]
        Tensor["audio_prompt Tensor"]
    end

    Name --> GetPath
    GetPath --> HF_URL
    HF_URL --> DL
    DL --> HF_HUB
    HF_HUB --> LocalFile
    LocalFile --> SafeLoad
    SafeLoad --> Tensor
```

Sources: [pocket_tts/utils/utils.py:50-52](), [pocket_tts/utils/utils.py:106-129]()

## Generation Script

Predefined voice embeddings are generated and packaged using `scripts/generate_default_voices.py` [scripts/generate_default_voices.py:1-29](). This script iterates over available language configurations, processes each entry in `_ORIGINS_OF_PREDEFINED_VOICES`, extracts the state via `model.get_state_for_audio_prompt()`, and exports the result as a `.safetensors` file [scripts/generate_default_voices.py:6-20]().

```python
from pathlib import Path
from pocket_tts import TTSModel, export_model_state
from pocket_tts.utils.utils import _ORIGINS_OF_PREDEFINED_VOICES

languages = [x.stem for x in Path("./pocket_tts/config").glob("*.yaml")]

for language in languages:
    model = TTSModel.load_model(language=language)
    for voice_name, voice_origin in _ORIGINS_OF_PREDEFINED_VOICES.items():
        model_state = model.get_state_for_audio_prompt(voice_origin)
        dest = f"/projects/huggingface/pocket-tts/languages/{language}/embeddings/{voice_name}.safetensors"
        export_model_state(model_state, dest)
```

Sources: [scripts/generate_default_voices.py:1-20]()

## File Format and Storage

Each predefined voice is stored as a `.safetensors` file containing pre-encoded audio embeddings processed by the `MimiModel` encoder. 

The storage URL format generated by `get_predefined_voice()` is [pocket_tts/utils/utils.py:50-51]():
`hf://kyutai/pocket-tts-without-voice-cloning/languages/{language}/embeddings/{name}.safetensors@a7056f505a4a8ca72d8b5fb1440071d6f1a35739`

- **Repository:** `kyutai/pocket-tts-without-voice-cloning` [pocket_tts/utils/utils.py:51]()
- **Revision:** `a7056f505a4a8ca72d8b5fb1440071d6f1a35739` [pocket_tts/utils/utils.py:51]()
- **Content:** A dictionary mapping `audio_prompt` to a `torch.Tensor`.

Sources: [pocket_tts/utils/utils.py:50-52](), [scripts/generate_default_voices.py:1-20]()

## Usage

### CLI Usage
Predefined voices can be passed directly via the `--voice` flag in CLI commands [pocket_tts/static/index.html:47-51]():

```bash
pocket-tts generate --voice alba --text "Hello from Pocket TTS."
pocket-tts serve
```

Sources: [pocket_tts/static/index.html:47-51]()

### Python API Usage
The `TTSModel` class automatically resolves predefined names through `get_state_for_audio_prompt()` [pocket_tts/utils/utils.py:50-52]():

```python
from pocket_tts import TTSModel

model = TTSModel.load_model(language="english")
voice_state = model.get_state_for_audio_prompt("alba")
audio = model.generate_audio(voice_state, "This is a predefined voice.")
```

Sources: [pocket_tts/utils/utils.py:50-52](), [scripts/generate_default_voices.py:8-21]()

---

# Page: Download Management

# Download Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/utils/utils.py](pocket_tts/utils/utils.py)
- [pocket_tts/utils/weights_loading.py](pocket_tts/utils/weights_loading.py)

</details>



This page documents the download management and weight loading system in Pocket TTS, which handles automatic downloading and caching of remote resources including model weights, configuration files, voice embeddings, and safetensors loading. The `download_if_necessary` function provides a unified interface for accessing resources from HTTP/HTTPS URLs, Hugging Face Hub repositories, and local file paths.

## Overview

The download management system serves as the primary gateway for resource acquisition in Pocket TTS. It abstracts away the complexity of fetching resources from different sources, providing a single function that handles:

- HTTP/HTTPS URLs with local caching via `requests`.
- Hugging Face Hub repository access via the `hf://` URL scheme and `huggingface_hub`.
- Local file system paths.

All remote HTTP/HTTPS downloads are cached in the `~/.cache/pocket_tts` directory to avoid redundant network requests, while Hugging Face downloads utilize the standard Hugging Face Hub cache.

Sources: [pocket_tts/utils/utils.py:106-129]()

## URL Scheme Support

The `download_if_necessary` function recognizes three distinct URL schemes, each with its own handling logic:

| Scheme | Pattern | Handler | Example |
|--------|---------|---------|---------|
| HTTP | `http://...` | `requests.get()` | `http://example.com/file.wav` |
| HTTPS | `https://...` | `requests.get()` | `https://example.com/model.pt` |
| Hugging Face | `hf://...` | `hf_hub_download()` | `hf://kyutai/tts-voices/alba-mackenna/casual.wav` |
| Local Path | *none* | `Path()` | `/path/to/file.safetensors` |

Sources: [pocket_tts/utils/utils.py:106-129]()

## Download Flow

### System Logic Flow

The following diagram illustrates the decision logic within `download_if_necessary` and its interaction with the local file system and remote repositories.

```mermaid
flowchart TD
    Start["download_if_necessary(file_path: str)"] --> CheckHTTP{"Starts with<br/>'http://' or 'https://'?"}
    
    CheckHTTP -->|Yes| HTTPFlow["HTTP/HTTPS Download Flow"]
    CheckHTTP -->|No| CheckHF{"Starts with<br/>'hf://'?"}
    
    CheckHF -->|Yes| HFFlow["Hugging Face Hub Flow"]
    CheckHF -->|No| LocalFlow["Local Path Flow"]
    
    subgraph HTTP_Logic ["HTTP/HTTPS Handling"]
    HTTPFlow --> CacheDir["make_cache_directory()"]
    CacheDir --> SHA256["Generate SHA256 hash<br/>of URL"]
    SHA256 --> CacheFile["cached_file = cache_dir /<br/>hash + suffix"]
    CacheFile --> CheckExists{"cached_file.exists()?"}
    CheckExists -->|No| Download["requests.get(file_path)"]
    Download --> CheckStatus["response.raise_for_status()"]
    CheckStatus --> Write["Write response.content"]
    Write --> ReturnHTTP["Return cached_file"]
    CheckExists -->|Yes| ReturnHTTP
    end
    
    subgraph HF_Logic ["HF Hub Handling"]
    HFFlow --> RemovePrefix["Remove 'hf://' prefix"]
    RemovePrefix --> ParseRepo["Parse repo_id:<br/>first two segments"]
    ParseRepo --> ParseFile["Parse filename:<br/>remaining segments"]
    ParseFile --> CheckRevision{"Contains '@'?"}
    CheckRevision -->|Yes| ExtractRev["Split filename@revision"]
    CheckRevision -->|No| NoRev["revision = None"]
    ExtractRev --> HFDownload["hf_hub_download()<br/>(repo_id, filename, revision)"]
    NoRev --> HFDownload
    HFDownload --> ReturnHF["Return Path(cached_file)"]
    end
    
    LocalFlow --> ReturnLocal["Return Path(file_path)"]
    
    ReturnHTTP --> End["Return Path"]
    ReturnHF --> End
    ReturnLocal --> End
```

Sources: [pocket_tts/utils/utils.py:106-129]()

## HTTP/HTTPS Downloads

When the URL starts with `http://` or `https://`, `download_if_necessary` performs the following steps:

1. **Cache Directory Creation**: Ensures `~/.cache/pocket_tts` exists via `make_cache_directory()`.
2. **Hash-Based Naming**: Generates a SHA256 hash of the URL combined with the path suffix to create a unique cache filename.
3. **Conditional Download**: Only executes `requests.get()` if the cached file does not already exist.
4. **Error Handling**: Raises HTTP errors via `response.raise_for_status()`.

Sources: [pocket_tts/utils/utils.py:54-57](), [pocket_tts/utils/utils.py:106-116]()

## Hugging Face Hub Integration

The `hf://` URL scheme provides streamlined access to Hugging Face Hub repositories. The URL structure follows this format: `hf://OWNER/REPO_NAME/path/to/file[@REVISION]`.

### Repository Structure Parsing

The function extracts components from the `hf://` string:
- `repo_id`: The first two slash-delimited segments (`splitted[:2]`).
- `filename`: The remaining segments (`splitted[2:]`).
- `revision`: Extracted if an `@` symbol is present in the filename string.

`hf_hub_download()` is then invoked to fetch the resource.

Sources: [pocket_tts/utils/utils.py:117-127]()

## Safetensors Loading and Weight Processing

Once files are downloaded or retrieved locally, model weights are typically loaded via `safetensors`. The module `pocket_tts/utils/weights_loading.py` defines functions to parse state dictionaries for the core components:

- `get_flow_lm_state_dict()`: Extracts and maps weights for the FlowLM model, skipping lookup tables and remapping encoder/conditioner keys.
- `get_mimi_state_dict()`: Handles Mimi audio codec weights, handling weight normalization conversions (`weight_g` and `weight_v`) and stripping quantization layers if necessary.
- `get_training_checkpoint_state_dicts()`: Extracts `flow_lm` and `mimi` state dicts from training checkpoints, supporting EMA shadow weights overlay.

Sources: [pocket_tts/utils/weights_loading.py:1-111]()

## Integration with Voice Management

The download system is the backbone for voice management in Pocket TTS, handling both predefined voices and voice cloning prompts.

### Predefined Voice Resolution

The `_ORIGINS_OF_PREDEFINED_VOICES` dictionary maps predefined voice identifiers to their source URLs, while `get_predefined_voice()` constructs standard safetensors paths.

```mermaid
flowchart LR
    subgraph Code_Entities ["Code Entity Space"]
    Dict["_ORIGINS_OF_PREDEFINED_VOICES"]
    Func["get_predefined_voice()"]
    Down["download_if_necessary()"]
    end

    subgraph Resource_Space ["Natural Language Space"]
    Voice["Voice: 'marius' or 'alba'"]
    HF_URL["hf://kyutai/..."]
    Local["Cached Path"]
    end

    Voice -- "Lookup key" --> Dict
    Dict -- "Returns" --> HF_URL
    HF_URL -- "Input" --> Down
    Down -- "Returns Path" --> Local
    Func -- "Returns URL with hash" --> Down
```

Sources: [pocket_tts/utils/utils.py:19-47](), [pocket_tts/utils/utils.py:50-51](), [pocket_tts/utils/utils.py:106-129]()

## Cache Directory Management

The `make_cache_directory` function handles the creation of the local cache store:

```python
def make_cache_directory() -> Path:
    cache_dir = Path.home() / ".cache" / "pocket_tts"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir
```

Note that Hugging Face Hub downloads use the separate cache managed by the `huggingface_hub` library (typically `~/.cache/huggingface/`), while direct HTTP downloads go to the `pocket_tts` specific directory.

Sources: [pocket_tts/utils/utils.py:54-57]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page serves as the high-level development guide for Pocket TTS, outlining the core workflows, tools, and standards required to contribute to the codebase. Pocket TTS uses modern Python tooling to ensure fast, reproducible builds and strict code quality.

For detailed technical instructions and deep dives into specific areas, refer to the child pages:
- [Project Setup](#8.1) — Development environment setup using `uv`, dependency management, Python version constraints, and `AGENTS.md` conventions.
- [Testing](#8.2) — Testing strategies, running `pytest` with parallel workers, and test coverage across APIs, CLI, and documentation examples.
- [Code Quality](#8.3) — Code quality standards enforced by `ruff`, static type checking with `ty`, pre-commit hooks, and import rules.
- [Documentation System](#8.4) — MkDocs configuration, Material theme, API documentation generation via `mkdocstrings`, and publishing workflows.

## Development Workflow Overview

The Pocket TTS development lifecycle emphasizes automation through pre-commit hooks, static analysis, and parallelized testing. Contributors use `uv` for package management and script execution [CONTRIBUTING.md:5-37]().

```mermaid
graph TB
    Clone["Clone Repository<br/>git clone"]
    InstallUV["Install uv<br/>package manager"]
    Sync["Install Dependencies<br/>uv sync"]
    PreCommit["Install Pre-commit<br/>uvx pre-commit install"]
    
    subgraph "Development Loop"
        Edit["Edit Code<br/>pocket_tts/*.py"]
        Format["Format Code<br/>uv run ruff format"]
        Lint["Check Linting<br/>uv run ruff check"]
        TypeCheck["Type Check<br/>uv run ty check"]
        Test["Run Tests<br/>uv run pytest -n 3 -v"]
    end
    
    Clone --> InstallUV
    InstallUV --> Sync
    Sync --> PreCommit
    PreCommit --> Edit
    
    Edit --> Format
    Format --> Lint
    Lint --> TypeCheck
    TypeCheck --> Test
    Test --> Edit
```
Sources: [CONTRIBUTING.md:5-37](), [pyproject.toml:1-54]()

## 8.1 Project Setup

Project setup relies on `uv` to manage isolated Python environments and ensure consistent dependency resolution based on `pyproject.toml` and `uv.lock` [pyproject.toml:1-87](). The package enforces Python versions `>=3.10,<3.15` [pyproject.toml:3]() and configures `python-preference = "only-managed"` to ensure robust binary installations [pyproject.toml:86]().

For AI coding assistants, the repository supports context management via `AGENTS.md` and symlink conventions (`CLAUDE.md`, `QWEN.md`) [CONTRIBUTING.md:48-57]().

For detailed setup instructions, environment variables, and toolchain configurations, see [Project Setup](#8.1).

Sources: [pyproject.toml:1-87](), [CONTRIBUTING.md:48-57]()

## 8.2 Testing

The testing infrastructure uses `pytest` with `pytest-xdist` to execute tests across multiple parallel workers (`-n 3`) [CONTRIBUTING.md:33-38](). The test suite covers the public API [AGENTS.md:86](), CLI command execution [AGENTS.md:87](), and verifies that all documentation examples remain valid [AGENTS.md:88]().

For details on running the test suite, writing unit tests, and continuous integration workflows, see [Testing](#8.2).

Sources: [CONTRIBUTING.md:33-38](), [AGENTS.md:86-89]()

## 8.3 Code Quality

Pocket TTS enforces strict code standards using `ruff` for formatting and linting [CONTRIBUTING.md:8-18](), and `ty` for static type checking [CONTRIBUTING.md:20-27](). Code formatting rules enforce a maximum line length of 100 characters [pyproject.toml:58](), LF line endings [pyproject.toml:66](), and strict absolute imports (`ban-relative-imports = "all"`) [pyproject.toml:88-89]().

```mermaid
graph LR
    Code["Source Code<br/>pocket_tts/*.py"] --> RuffFmt["Ruff Format<br/>ruff format"]
    Code --> RuffLint["Ruff Lint<br/>ruff check --fix"]
    Code --> TyCheck["Static Typing<br/>ty check"]
    
    RuffFmt --> PreCommit["Pre-commit Hooks<br/>uvx pre-commit"]
    RuffLint --> PreCommit
    TyCheck --> CI["CI Pipeline"]
```
Sources: [pyproject.toml:57-90](), [CONTRIBUTING.md:8-27]()

For comprehensive rules regarding annotations, import sorting, and lint configurations, see [Code Quality](#8.3).

Sources: [pyproject.toml:57-90](), [CONTRIBUTING.md:8-27]()

## 8.4 Documentation System

Project documentation is built using `mkdocs` with the `mkdocs-material` theme [pyproject.toml:38-40](). API documentation is automatically generated from Python docstrings using the `mkdocstrings-python` plugin [pyproject.toml:41]().

For instructions on building documentation locally, configuring Markdown plugins, and updating API references, see [Documentation System](#8.4).

Sources: [pyproject.toml:34-54]()

---

# Page: Project Setup

# Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides technical details for setting up a development environment for Pocket TTS (`pocket-tts`). It covers dependency management using `uv`, Python version requirements, build configurations, code quality standards (`ruff` and `ty`), and AGENTS.md conventions for coding assistants.

## Prerequisites and Environment Requirements

Pocket TTS targets modern Python environments and requires Python version `>= 3.10` and `< 3.15` [pyproject.toml:3](). The project relies on `uv` as its primary package and dependency manager due to its fast lockfile resolution and strict reproducibility guarantees.

```mermaid
graph TB
    subgraph "Environment_Prerequisites"
        PY["Python >= 3.10, <3.15<br/>pyproject.toml:3"]
        UV["uv package manager<br/>pyproject.toml:82"]
        GIT["Git version control<br/>CONTRIBUTING.md:5"]
    end
    
    subgraph "Execution_Flow"
        CLONE["git clone repository<br/>CONTRIBUTING.md:5"]
        SYNC["uv sync<br/>pyproject.toml:31"]
        VERIFY["uv run pocket-tts --help<br/>AGENTS.md:30"]
    end
    
    PY --> CLONE
    UV --> SYNC
    GIT --> CLONE
    CLONE --> SYNC
    SYNC --> VERIFY
```

**Sources:** [pyproject.toml:3](), [pyproject.toml:31](), [pyproject.toml:82](), [CONTRIBUTING.md:5](), [AGENTS.md:30]()

## Installation and Dependency Management

The project uses `uv` with a strict lockfile (`uv.lock`) and enforces managed Python distributions via `python-preference = "only-managed"` to ensure consistent headers and runtime behavior [pyproject.toml:82-87]().

```mermaid
graph LR
    subgraph "Dependency_Files"
        PT["pyproject.toml<br/>pyproject.toml:1"]
        LK["uv.lock<br/>uv.lock:1"]
    end
    
    subgraph "Management_Actions"
        SYNC["uv sync<br/>CONTRIBUTING.md:5"]
        RUN["uv run pocket-tts<br/>CONTRIBUTING.md:45"]
        CHECK["uv run ty check<br/>CONTRIBUTING.md:26"]
    end
    
    PT --> SYNC
    LK --> SYNC
    SYNC --> RUN
    SYNC --> CHECK
```

### Installation Steps

1. Clone the repository and initialize the virtual environment via `uv`:
   ```bash
   git clone https://github.com/kyutai-labs/pocket-tts
   cd pocket-tts
   uv sync
   ```
   This command installs core production dependencies (such as `torch>=2.5.0`, `safetensors`, `fastapi`, and `sentencepiece`) alongside development dependencies specified in `pyproject.toml` [pyproject.toml:7-54]().

2. Verify the installation by running the CLI through `uv`:
   ```bash
   uv run pocket-tts --help
   ```

**Sources:** [pyproject.toml:7-54](), [pyproject.toml:82-87](), [CONTRIBUTING.md:5]()

## Development Workflow and Tools

The codebase relies on strict linting, formatting, and static analysis tools configured within `pyproject.toml`.

```mermaid
graph TB
    subgraph "Code_Quality_Tools"
        RUFF["Ruff Linter & Formatter<br/>pyproject.toml:57"]
        TY["ty Type Checker<br/>pyproject.toml:91"]
        PYTEST["Pytest Test Runner<br/>CONTRIBUTING.md:35"]
        PRECOMMIT["Pre-commit Hooks<br/>CONTRIBUTING.md:8"]
    end
    
    subgraph "Configuration_Targets"
        RUFF_CFG["[tool.ruff]<br/>line-length = 100<br/>pyproject.toml:57"]
        TY_CFG["[tool.ty.rules]<br/>missing-type-argument = 'error'<br/>pyproject.toml:95"]
        HOOK_CFG[".pre-commit-config.yaml<br/>CONTRIBUTING.md:11"]
    end
    
    RUFF --> RUFF_CFG
    TY --> TY_CFG
    PRECOMMIT --> HOOK_CFG
```

### Code Formatting and Linting

`ruff` handles formatting and linting with a line length of 100 characters, Unix-style (`lf`) line endings, and absolute import enforcement [pyproject.toml:57-90]().

To install and run git pre-commit hooks:
```bash
uvx pre-commit install
uvx pre-commit run --all-files
```
[CONTRIBUTING.md:8-18]()

### Static Type Checking

The codebase uses `ty` for static type verification [CONTRIBUTING.md:20-27]() and enforces strict typing rules (e.g., generics require explicit type arguments like `dict[str, torch.Tensor]`) [pyproject.toml:95-97](), [CONTRIBUTING.md:29-31]().

Run the type checker with:
```bash
uv run ty check
```
[CONTRIBUTING.md:26]()

### Running Tests

The test suite uses `pytest` with `pytest-xdist` for parallel worker execution [pyproject.toml:42-43](), [CONTRIBUTING.md:33-38]().

```bash
uv run pytest -n 3 -v
```
[CONTRIBUTING.md:36]()

**Sources:** [pyproject.toml:42-43](), [pyproject.toml:57-97](), [CONTRIBUTING.md:8-38]()

## AGENTS.md Conventions and Coding Agent Integration

To maintain context across AI coding agents, the project utilizes `AGENTS.md` at the repository root [AGENTS.md:1-5]() and [.gitignore:88-91](). If an agent does not read `AGENTS.md` automatically, symlinks can be created:

```bash
ln -s AGENTS.md CLAUDE.md
# or
ln -s AGENTS.md QWEN.md
```
[CONTRIBUTING.md:48-57]()

```mermaid
graph LR
    subgraph "Agent_Context_Management"
        AGENTS["AGENTS.md<br/>AGENTS.md:1"]
        GITIGNORE[".gitignore<br/>.gitignore:88"]
        SYMLINK["Symbolic Link<br/>CLAUDE.md / QWEN.md<br/>CONTRIBUTING.md:54"]
    end
    
    AGENTS --> SYMLINK
    GITIGNORE --> SYMLINK
```

**Sources:** [.gitignore:88-91](), [CONTRIBUTING.md:48-57](), [AGENTS.md:1-5]()

## Build System and Entry Points

The project uses `hatchling` as its build backend [pyproject.toml:72-74]() and defines the primary CLI entry point script `pocket-tts` mapping to `pocket_tts.main:cli_app` [pyproject.toml:79-80]().

```mermaid
graph TB
    subgraph "Build_Metadata"
        BUILD_SYS["[build-system]<br/>backend = hatchling.build<br/>pyproject.toml:72"]
        WHEEL["[tool.hatch.build.targets.wheel]<br/>packages = ['pocket_tts']<br/>pyproject.toml:76"]
        SCRIPTS["[project.scripts]<br/>pocket-tts = pocket_tts.main:cli_app<br/>pyproject.toml:79"]
    end
    
    BUILD_SYS --> WHEEL
    WHEEL --> SCRIPTS
```

**Sources:** [pyproject.toml:72-80]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli_generate.py](tests/test_cli_generate.py)
- [tests/test_documentation_examples.py](tests/test_documentation_examples.py)
- [tests/test_generation_regressions.py](tests/test_generation_regressions.py)
- [tests/test_serve_default_voice.py](tests/test_serve_default_voice.py)
- [tests/test_streaming_cancellation.py](tests/test_streaming_cancellation.py)

</details>



## Purpose and Scope
This document describes the testing infrastructure, test organization, CI/CD pipeline, and regression testing strategy for Pocket TTS. It covers how the codebase validates integration across the CLI, Python API, HTTP server endpoints, streaming audio generation, and Rust port components.

**Sources:** [.github/workflows/run-tests.yml:1-84](), [tests/test_generation_regressions.py:1-134]()

## Testing Infrastructure and Stack

Pocket TTS uses `pytest` as its primary testing framework alongside specialized runners for CLI commands, FastAPI endpoints, and documentation examples.

| Component | Purpose | Configuration / Usage |
|-----------|---------|-----------------------|
| `pytest` | Python test runner & assertions | Executed via `uv run pytest` [.github/workflows/run-tests.yml:82-84]() |
| `CliRunner` | Programmatic CLI testing | Used in `tests/test_cli_generate.py` [tests/test_cli_generate.py:7-14]() |
| `TestClient` | FastAPI application testing | Used in `tests/test_serve_default_voice.py` [tests/test_serve_default_voice.py:11-85]() |
| `ty` | Static type checking | Run via `uv run ty check` [.github/workflows/run-tests.yml:34]() |
| `pre-commit` | Code formatting & linting | Executed in GitHub Actions pre-commit job [.github/workflows/run-tests.yml:9-15]() |

**Sources:** [.github/workflows/run-tests.yml:9-84](), [tests/test_cli_generate.py:7-14](), [tests/test_serve_default_voice.py:11-85]()

## Test Entity Mapping

The following diagram bridges natural language concepts of test suites to the exact code entities and modules they exercise in Pocket TTS.

Title: "Test Suite to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Test Suites (Natural Language)"
        CLI_T["tests/test_cli_generate.py"]
        SERVE_T["tests/test_serve_default_voice.py"]
        REG_T["tests/test_generation_regressions.py"]
        DOC_T["tests/test_documentation_examples.py"]
        CANCEL_T["tests/test_streaming_cancellation.py"]
    end

    subgraph "Code Entities Under Test"
        CLI_APP["pocket_tts.main:cli_app"]
        WEB_APP["pocket_tts.main:web_app"]
        TTS_MODEL["pocket_tts.models.tts_model:TTSModel"]
        DECODE_WRK["TTSModel._decode_audio_worker"]
        GEN_STREAM["TTSModel.generate_audio_stream"]
    end

    CLI_T -- "invokes CLI" --> CLI_APP
    SERVE_T -- "tests endpoints & serve" --> WEB_APP
    SERVE_T -- "uses mock" --> TTS_MODEL
    REG_T -- "validates worker fade" --> DECODE_WRK
    REG_T -- "verifies chunk prep" --> GEN_STREAM
    DOC_T -- "validates doc snippets" --> TTS_MODEL
    CANCEL_T -- "tests stream stop" --> GEN_STREAM
```
**Sources:** [tests/test_cli_generate.py:10](), [tests/test_serve_default_voice.py:11-85](), [tests/test_generation_regressions.py:15-134](), [tests/test_streaming_cancellation.py:41-75]()

## Test Organization and Suites

The test suite is structured into focused modules under `tests/` and `training/tests/`:

- **CLI Integration (`tests/test_cli_generate.py`)**: End-to-end tests for `pocket-tts generate`, verifying audio shape, sample rates (24kHz), custom parameters, and verbose modes [tests/test_cli_generate.py:1-173]().
- **Server and Voice Defaults (`tests/test_serve_default_voice.py`)**: Validates `pocket-tts serve` default voice loading logic and FastAPI `/tts` endpoint handling when requests omit or specify custom voices [tests/test_serve_default_voice.py:1-121]().
- **Generation Regressions (`tests/test_generation_regressions.py`)**: Tests specific edge cases including chunk text preparation, autoregressive error propagation before decoder completion, safetensors source URL recognition, and Mimi decoder worker fade-in smoothing [tests/test_generation_regressions.py:1-134]().
- **Streaming Cancellation (`tests/test_streaming_cancellation.py`)**: Validates that setting a `threading.Event` stop flag or closing a stream (simulating client disconnection) halts generation steps correctly [tests/test_streaming_cancellation.py:1-75]().
- **Documentation Verification (`tests/test_documentation_examples.py`)**: Ensures code examples in the README and guides execute successfully against the real `TTSModel` API [tests/test_documentation_examples.py:1-161]().

**Sources:** [tests/test_cli_generate.py:1-173](), [tests/test_serve_default_voice.py:1-121](), [tests/test_generation_regressions.py:1-134](), [tests/test_streaming_cancellation.py:1-75](), [tests/test_documentation_examples.py:1-161]()

## Local Test Execution and Isolation

### Running Tests Locally
To run the Python test suite with verbose logging:
```bash
uv run pytest -v ./tests
```

### Deterministic Test Isolation via Conftest
To ensure deterministic execution in CI and local environments, `tests/conftest.py` sets the `POCKET_TTS_ERROR_WITHOUT_EOS` environment variable to `1`. This forces generation tests to raise an error if an End-of-Sentence (EOS) token is not reached within bounds [tests/conftest.py:1-3]().

**Sources:** [.github/workflows/run-tests.yml:82-84](), [tests/conftest.py:1-3]()

## CI/CD Workflows

Continuous integration is managed through GitHub Actions in `.github/workflows/run-tests.yml`. The pipeline runs multiple parallel and sequential jobs on Python versions `3.10` and `3.14`:

1. **`pre-commit`**: Runs code formatters and linters [.github/workflows/run-tests.yml:9-15]().
2. **`ty`**: Runs static type checks via `uv run ty check` [.github/workflows/run-tests.yml:16-35]().
3. **`rust`**: Validates the Rust standalone port using `cargo fmt`, `cargo clippy`, `cargo test`, and real binary audio generation checks [.github/workflows/run-tests.yml:36-64]().
4. **`pytest`**: Synchronizes development dependencies with `uv sync --dev` and executes pytest across `./tests` and `./training/tests` [.github/workflows/run-tests.yml:65-84]().

### CI Pipeline Flow

Title: "GitHub Actions CI Pipeline Architecture"
```mermaid
graph LR
    subgraph "CI Workflow Jobs"
        PUSH([Push/PR]) --> PC["Job: pre-commit"]
        PC --> TY["Job: ty (Type Check)"]
        PC --> RUST["Job: rust (Cargo Test & CLI)"]
        PC --> PY["Job: pytest (Python Matrix)"]
    end

    subgraph "Job Details"
        TY --> TY_RUN["uv run ty check"]
        RUST --> RUST_RUN["cargo test & cargo run generate"]
        PY --> PY_RUN["uv sync --dev & pytest -v ./tests ./training/tests"]
    end
```
**Sources:** [.github/workflows/run-tests.yml:1-84]()

---

# Page: Code Quality

# Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-package.yml](.github/workflows/publish-package.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version](.python-version)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the code quality standards, static analysis rules, type checking configuration, and automated tooling enforced in the Pocket TTS codebase. It covers the configuration of `ruff`, `ty` type checking, pre-commit hooks, line length limits, and import rules.

---

## Code Quality Toolchain Overview

Pocket TTS employs a multi-layered verification system spanning local development, git pre-commit hooks, and CI/CD pipelines. The core quality drivers are `ruff` for linting and formatting, `ty` for static type checking, and `uv` for dependency and lockfile management.

### Quality Enforcement Workflow

The following diagram illustrates how code moves from the developer's workspace through automated hooks and static validation checks.

```mermaid
graph TD
    subgraph "Local_Development"
        "DEV[DeveloperCode]" --> "RUFF_LINT[ruff_check]"
        "RUFF_LINT" --> "RUFF_FMT[ruff_format]"
        "RUFF_FMT" --> "TY_CHECK[ty_type_checker]"
        "TY_CHECK" --> "UV_LOCK[uv_lock]"
    end

    subgraph "Git_Hooks_PreCommit"
        "COMMIT[git_commit]" --> "HOOK_RUFF[ruff_check_and_format]"
        "HOOK_RUFF" --> "HOOK_UV[uv_lock_hook]"
    end

    subgraph "CI_Validation"
        "PUSH[git_push]" --> "CI_PRECOMMIT[PreCommitWorkflow]"
        "CI_PRECOMMIT" --> "CI_TESTS[PytestWorkflow]"
    end

    "UV_LOCK" -.-> "COMMIT"
    "HOOK_UV" -- "Success" --> "PUSH"
    "CI_TESTS" -- "Pass" --> "MERGE[MergeToMain]"
```

**Sources:** [.pre-commit-config.yaml:1-19](), [pyproject.toml:34-54](), [pyproject.toml:57-103]()

---

## Static Analysis and Ruff Configuration

The project uses `ruff` as an integrated linter and formatter. Configuration is centralized under `[tool.ruff]` and related sections in `pyproject.toml`.

### Linting and Import Rules
Pocket TTS enforces strict hygiene on imports and code structure:
- **Line Length**: Capped at `100` characters [pyproject.toml:57-58]().
- **Annotations**: Enabled via `extend-select = ["ANN"]` under lint options [pyproject.toml:60-61](), with `suppress-none-returning = true` [pyproject.toml:63-64]().
- **Relative Imports**: Completely banned via `ban-relative-imports = "all"` under `[tool.ruff.lint.flake8-tidy-imports]` [pyproject.toml:88-89](). All internal modules must be imported using absolute paths.

### Formatter Configuration
The formatter enforces deterministic layout rules:
- **Line Endings**: Forced to Unix-style `lf` [pyproject.toml:66-67]().
- **Trailing Commas**: `skip-magic-trailing-comma = true` is configured to prevent automatic collection expansion/collapse based purely on trailing commas [pyproject.toml:68-70]().

**Sources:** [pyproject.toml:57-90]()

---

## Type Checking with `ty`

Pocket TTS employs `ty` (`ty>=0.0.77`) for static type checking, configured in `pyproject.toml` under the `[tool.ty]` namespace [pyproject.toml:53]().

### Configuration and Rules
The static type checker operates under strict rules defined in the project:
- **Source Exclusions**: The `docs/` directory is excluded from type checking checks [pyproject.toml:91-93]().
- **Missing Type Arguments**: Enforced as an error via `missing-type-argument = "error"` [pyproject.toml:95-96]().
- **Overrides**: Specific module overrides, such as ignoring deprecation warnings in `pocket_tts/quantization.py`, are explicitly declared [pyproject.toml:98-103]().

### Type Checking Pipeline

```mermaid
graph TD
    subgraph "Type_Analysis_Engine"
        "PYPROJECT[pyproject.toml]" -->|"Defines [tool.ty.rules]"| TY_RULES[MissingTypeArgumentError]
        "SRC[pocket_tts/]" -->|"Scanned by ty"| TY_ENGINE[ty_type_checker]
        "EXCLUDE[docs/]" -->|"Ignored by exclude list"| TY_ENGINE
        "OVERRIDES[pocket_tts/quantization.py]" -->|"Ignores deprecated API"| TY_ENGINE
    end
```

**Sources:** [pyproject.toml:53](), [pyproject.toml:91-103]()

---

## Pre-Commit Hooks and Automation

Local code standards are automatically enforced prior to commit via `.pre-commit-config.yaml`.

### Hook Definitions
The pre-commit configuration defines hooks from Astral:
- **Ruff Check**: Executes linting with automatic fixing (`ruff-check` with `--fix`) and sorting imports (`--select=I, --fix`) [.pre-commit-config.yaml:1-8]().
- **Ruff Format**: Formats Python code as well as Markdown documentation files via `doccmd` integration [.pre-commit-config.yaml:9-15]().
- **UV Lock**: Ensures that `uv.lock` remains fully synchronized with `pyproject.toml` [.pre-commit-config.yaml:16-19]().

**Sources:** [.pre-commit-config.yaml:1-19]()

---

## Summary of Standards

| Category | Tool / Standard | Configuration Key / Location |
| :--- | :--- | :--- |
| **Linting & Formatting** | `ruff` | `[tool.ruff]` in `pyproject.toml` [pyproject.toml:57-70]() |
| **Import Rules** | Absolute imports only | `[tool.ruff.lint.flake8-tidy-imports]` [pyproject.toml:88-89]() |
| **Type Checking** | `ty` | `[tool.ty]` in `pyproject.toml` [pyproject.toml:91-103]() |
| **Line Length** | 100 characters | `line-length = 100` [pyproject.toml:57-58]() |
| **Environment Management** | `uv` & lock verification | `uv.lock`, `.pre-commit-config.yaml` [.pre-commit-config.yaml:16-19]() |

**Sources:** [pyproject.toml:57-103](), [.pre-commit-config.yaml:1-19]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gh-pages.yml](.github/workflows/gh-pages.yml)
- [docs/API Reference/Reference/tts_model.md](docs/API Reference/Reference/tts_model.md)
- [docs/index.md](docs/index.md)
- [docs/mascot.png](docs/mascot.png)
- [mkdocs.yml](mkdocs.yml)

</details>



This page documents the infrastructure used to generate and maintain documentation for Pocket TTS. The system uses MkDocs with the Material theme and mkdocstrings plugin to automatically generate API documentation from Python docstrings. This covers the configuration, plugins, markdown extensions, and build/deployment workflows.

For information about code quality standards and development setup, see [Code Quality](#8.3) and [Project Setup](#8.1).

---

## Overview

Pocket TTS uses **MkDocs** as its documentation generator, configured through [mkdocs.yml:1-63](). The documentation system combines manually-written pages with automatically-generated API reference documentation extracted from Python source code using the **mkdocstrings** plugin.

```mermaid
graph TB
    subgraph "Source Files"
        MarkdownFiles["Markdown Files<br/>.md pages"]
        PythonCode["Python Source Code<br/>with docstrings"]
        MkDocsYML["mkdocs.yml<br/>Configuration"]
        MascotPNG["mascot.png<br/>Logo Asset"]
    end
    
    subgraph "Build Tools"
        MkDocs["MkDocs<br/>Static Site Generator"]
        MaterialTheme["Material Theme<br/>UI Framework"]
        MkDocstrings["mkdocstrings<br/>API Doc Generator"]
        SearchPlugin["search plugin<br/>Full-text Search"]
        AutolinksPlugin["autolinks plugin<br/>Link Resolution"]
    end
    
    subgraph "Markdown Extensions"
        Highlight["pymdownx.highlight<br/>Code Syntax"]
        Superfences["pymdownx.superfences<br/>Code Blocks"]
        Admonition["admonition<br/>Callout Boxes"]
        Details["pymdownx.details<br/>Collapsible Content"]
    end
    
    subgraph "Output"
        HTMLSite["Static HTML Site<br/>site/ directory"]
        SearchIndex["Search Index<br/>search_index.json"]
        StyledPages["Styled Documentation<br/>with Navigation"]
    end
    
    MkDocsYML --> MkDocs
    MarkdownFiles --> MkDocs
    PythonCode --> MkDocstrings
    MascotPNG --> MaterialTheme
    
    MkDocs --> MaterialTheme
    MkDocs --> MkDocstrings
    MkDocs --> SearchPlugin
    MkDocs --> AutolinksPlugin
    
    MaterialTheme --> Highlight
    MaterialTheme --> Superfences
    MaterialTheme --> Admonition
    MaterialTheme --> Details
    
    MkDocs --> HTMLSite
    SearchPlugin --> SearchIndex
    MaterialTheme --> StyledPages
```

**Sources:** [mkdocs.yml:1-63]()

---

## Configuration Structure

The [mkdocs.yml:1-63]() file defines all aspects of the documentation system. The configuration is organized into several top-level sections:

| Section | Purpose | Key Configuration |
|---------|---------|-------------------|
| Site Metadata | Project identification | `site_name`, `repo_url`, `repo_name` |
| Extra Settings | Miscellaneous options | `generator: false` (hides "Made with MkDocs") |
| Plugins | Feature extensions | `search`, `autolinks`, `mkdocstrings` |
| Theme | Visual presentation | `material` theme with features and palette |
| Markdown Extensions | Enhanced markdown syntax | Code highlighting, admonitions, superfences |

### Site Metadata

The site metadata section [mkdocs.yml:1-5]() configures basic project information:

- **site_name**: "Pocket TTS" - appears in the browser title and header [mkdocs.yml:1-1]().
- **repo_url**: Links to the GitHub repository for easy access to source [mkdocs.yml:2-2]().
- **repo_name**: Display name for the repository link [mkdocs.yml:3-3]().
- **extra.generator**: Set to `false` to disable the "Made with MkDocs" footer text [mkdocs.yml:5-5]().

**Sources:** [mkdocs.yml:1-5]()

---

## Material Theme Configuration

The Material theme [mkdocs.yml:20-52]() provides a modern, responsive documentation interface with extensive customization options.

### Theme Settings

```yaml
theme:
  name: material
  logo: mascot.png
  icon:
    repo: fontawesome/brands/github
```

The theme configuration [mkdocs.yml:20-24]() sets:
- **name**: Uses the `material` theme [mkdocs.yml:21-21]().
- **logo**: Custom logo from `mascot.png` displayed in the header [mkdocs.yml:22-22]().
- **icon.repo**: GitHub icon for the repository link [mkdocs.yml:23-24]().

**Sources:** [mkdocs.yml:20-24]()

### Navigation Features

The theme enables several navigation enhancements [mkdocs.yml:25-31]():

| Feature | Description |
|---------|-------------|
| `navigation.tabs` | Top-level sections appear as horizontal tabs |
| `navigation.tabs.sticky` | Tabs remain visible when scrolling |
| `navigation.sections` | Second-level items are rendered as sections |
| `navigation.footer` | Previous/next page navigation in footer |
| `content.code.copy` | Copy button for code blocks |
| `content.code.select` | Click to select entire code blocks |

These features create a structured, user-friendly navigation experience optimized for technical documentation.

**Sources:** [mkdocs.yml:25-31]()

### Color Scheme System

The Material theme includes a sophisticated color scheme system [mkdocs.yml:33-52]() with three modes:

```mermaid
graph LR
    subgraph "User Preferences"
        SystemPref["System Preference<br/>prefers-color-scheme"]
        UserToggle["User Toggle<br/>Icon Buttons"]
    end
    
    subgraph "Color Schemes"
        AutoMode["Automatic Mode<br/>material/brightness-auto"]
        LightMode["Light Mode<br/>scheme: default"]
        DarkMode["Dark Mode<br/>scheme: slate"]
    end
    
    subgraph "UI Elements"
        LightUI["Light UI<br/>Default Colors"]
        DarkUI["Dark UI<br/>Slate Colors"]
    end
    
    SystemPref --> AutoMode
    UserToggle --> LightMode
    UserToggle --> DarkMode
    
    AutoMode --> SystemPref
    LightMode --> LightUI
    DarkMode --> DarkUI
```

Each palette entry [mkdocs.yml:34-52]() defines:
- **media**: CSS media query for when the palette applies [mkdocs.yml:35-35]().
- **scheme**: Color scheme name (`default` or `slate`) [mkdocs.yml:42-49]().
- **toggle.icon**: Material Design icon for the toggle button [mkdocs.yml:37-51]().
- **toggle.name**: Tooltip text for the toggle button [mkdocs.yml:38-52]().

The system automatically respects the user's operating system preference while allowing manual overrides.

**Sources:** [mkdocs.yml:33-52]()

---

## Plugin Configuration

### Search Plugin

The `search` plugin [mkdocs.yml:8]() provides full-text search across all documentation pages. It automatically indexes content and provides an interactive interface.

### Autolinks Plugin

The `autolinks` plugin [mkdocs.yml:9]() automatically creates links between documentation pages. It resolves relative links and ensures internal references remain valid across builds.

### mkdocstrings Plugin

The `mkdocstrings` plugin [mkdocs.yml:10-18]() is the core of the API documentation system. It extracts docstrings from Python source code and renders them as formatted documentation.

**Configuration:**

```yaml
mkdocstrings:
  handlers:
    python:
      options:
        heading_level: 1
        show_root_heading: true
        type_parameter_headings: true
        show_symbol_type_heading: true
        show_symbol_type_toc: true
```

#### mkdocstrings Options Explained

| Option | Value | Effect |
|--------|-------|--------|
| `heading_level` | `1` | Top-level heading for each symbol (h1) |
| `show_root_heading` | `true` | Display the module/class name as a heading |
| `type_parameter_headings` | `true` | Show headings for type parameters |
| `show_symbol_type_heading` | `true` | Display symbol type (class, function, etc.) |
| `show_symbol_type_toc` | `true` | Include symbol types in table of contents |

These options create detailed, navigable API documentation with clear hierarchical structure [mkdocs.yml:14-18]().

```mermaid
graph LR
    subgraph "Python Source"
        TTSModelClass["TTSModel<br/>pocket_tts.models.tts_model.TTSModel"]
        Methods["Methods<br/>load_model, generate_audio"]
        Docstrings["Docstrings<br/>Google format"]
    end
    
    subgraph "mkdocstrings Processing"
        Parser["Python Handler<br/>mkdocstrings-python"]
        Renderer["Markdown Renderer<br/>mkdocs.yml options"]
    end
    
    subgraph "Generated Documentation"
        RefPage["docs/API Reference/Reference/tts_model.md"]
        HTMLDoc["HTML API Reference"]
    end
    
    TTSModelClass --> Parser
    Methods --> Parser
    Docstrings --> Parser
    
    Parser --> Renderer
    Renderer --> RefPage
    RefPage --> HTMLDoc
```

**Sources:** [mkdocs.yml:7-18](), [docs/API Reference/Reference/tts_model.md:1-1]()

---

## CI/CD Integration

The documentation is automatically built and deployed using GitHub Actions.

### Deployment Workflow

The workflow defined in [.github/workflows/gh-pages.yml]() handles the deployment to GitHub Pages.

- **Trigger**: Runs on every release [gh-pages.yml:4-5]() or manual dispatch [gh-pages.yml:6-6]().
- **Environment**: Uses `ubuntu-latest` [gh-pages.yml:13-13]().
- **Dependencies**: Installs `mkdocs`, `mkdocs-material`, `mkdocstrings-python`, and `mkdocs-autolinks-plugin` via pip [gh-pages.yml:27-27]().
- **Deployment**: Executes `mkdocs gh-deploy --force` to push the static site to the `gh-pages` branch [gh-pages.yml:31-31]().

```mermaid
graph LR
    subgraph "GitHub Actions"
        Trigger["Release Published<br/>or Manual Dispatch"]
        Setup["Set up Python 3.x<br/>Cache pip"]
        Install["Install mkdocs + plugins<br/>pip install ..."]
        Deploy["Build & Deploy<br/>mkdocs gh-deploy"]
    end
    
    subgraph "GitHub Pages"
        GHPagesBranch["gh-pages branch"]
        HostedSite["Static Site URL"]
    end
    
    Trigger --> Setup
    Setup --> Install
    Install --> Deploy
    Deploy --> GHPagesBranch
    GHPagesBranch --> HostedSite
```

**Sources:** [.github/workflows/gh-pages.yml:1-31]()

---

## Markdown Extensions

Pocket TTS uses several PyMdown Extensions [mkdocs.yml:54-63]() to enhance markdown capabilities.

### Code Highlighting

The `pymdownx.highlight` extension [mkdocs.yml:55-58]() provides advanced syntax highlighting, including line number anchors and language classes.

- `pymdownx.inlinehilite` [mkdocs.yml:59](): Syntax highlighting in inline code.
- `pymdownx.snippets` [mkdocs.yml:60](): Include external code snippets in documentation.
- `pymdownx.superfences` [mkdocs.yml:61](): Enables nested code blocks and custom fence renderers (like mermaid).

### Admonitions and Details

- **admonition** [mkdocs.yml:62](): Creates styled note/warning/tip boxes.
- **pymdownx.details** [mkdocs.yml:63](): Makes admonitions collapsible with `???` syntax.

**Sources:** [mkdocs.yml:54-63]()

---

## Integration with Python Code

The documentation system is tightly integrated with the Python codebase. To include API documentation for a specific class, the documentation refers to the source module using the mkdocstrings syntax. For example, the `TTSModel` reference page [docs/API Reference/Reference/tts_model.md:1-1]() simply contains:

`::: pocket_tts.models.tts_model.TTSModel`

This directive triggers the plugin to parse `pocket_tts.models.tts_model.TTSModel` and render its documentation based on the options defined in `mkdocs.yml` [mkdocs.yml:10-18]().

**Sources:** [mkdocs.yml:10-18](), [docs/API Reference/Reference/tts_model.md:1-1]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [deploy.sh](deploy.sh)
- [docker-bake.hcl](docker-bake.hcl)
- [docker-compose.yaml](docker-compose.yaml)
- [pyproject.toml](pyproject.toml)
- [swarm-config.yaml](swarm-config.yaml)
- [uv.lock](uv.lock)

</details>



This page covers deployment strategies and configuration for Pocket TTS in production environments. It explains containerization options, package distribution mechanisms, and performance optimization via quantization. For development setup information, see [Project Setup](#8.1).

## Overview

Pocket TTS supports multiple deployment approaches to accommodate different use cases, ranging from local ephemeral execution to distributed container clusters managed via Docker Swarm.

| Deployment Method | Use Case | Persistence | Configuration Source |
|------------------|----------|-------------|----------------------|
| **Docker Compose** | Local single-node container deployment | Volume-backed caches | `docker-compose.yaml` [docker-compose.yaml:1-14]() |
| **Docker Swarm** | Production cluster deployment with Traefik routing | Swarm volumes / HF cache | `swarm-config.yaml` [swarm-config.yaml:1-35]() |
| **Package Distribution** | PyPI publication and library integration | Per-project venv | `pyproject.toml` [pyproject.toml:1-24](), `uv.lock` [uv.lock:1-15]() |

The deployment architecture bridges source specifications, packaging rules, and container orchestration.

Diagram: Deployment Architecture

```mermaid
graph TB
    subgraph "Container & Orchestration"
        DF["Dockerfile"]
        DC["docker-compose.yaml"]
        DB["docker-bake.hcl"]
        SC["swarm-config.yaml"]
        DS["deploy.sh"]
    end
    
    subgraph "Distribution & Metadata"
        PT["pyproject.toml"]
        UL["uv.lock"]
    end
    
    subgraph "Runtime Entrypoints"
        CLI["pocket_tts.main:cli_app"]
        SERVE["serve command"]
    end
    
    DF -.->|"Builds image"| CLI
    DC -.->|"Local run"| SERVE
    DB -.->|"Bake targets"| SC
    DS -.->|"Deploy stack"| SC
    PT -.->|"Package definition"| CLI
    UL -.->|"Locked dependencies"| PT
```

Sources: [Dockerfile:1-12](), [docker-compose.yaml:1-14](), [docker-bake.hcl:1-16](), [swarm-config.yaml:1-35](), [deploy.sh:1-7](), [pyproject.toml:1-24](), [uv.lock:1-15]()

---

## Docker Deployment

Pocket TTS provides comprehensive containerization assets including a multi-stage `Dockerfile` [Dockerfile:1-12](), `docker-compose.yaml` [docker-compose.yaml:1-14]() for local testing, `docker-bake.hcl` [docker-bake.hcl:1-16]() for optimized image builds, `swarm-config.yaml` [swarm-config.yaml:1-130]() for production cluster orchestration with Traefik reverse proxy, and a deployment script `deploy.sh` [deploy.sh:1-7]().

For detailed instructions and file breakdowns, see [Docker Deployment](#9.1).

Sources: [Dockerfile:1-12](), [docker-compose.yaml:1-14](), [docker-bake.hcl:1-16](), [swarm-config.yaml:1-130](), [deploy.sh:1-7]()

---

## Package Distribution

Pocket TTS is distributed as a standard Python package using `hatchling` as the build backend [pyproject.toml:72-74](). Dependency resolution and deterministic environment builds are managed via `uv.lock` [uv.lock:1-15]() and `pyproject.toml` [pyproject.toml:1-24](), ensuring that CPU-optimized PyTorch and supporting scientific libraries are correctly installed.

For detailed publishing and installation workflows, see [Package Distribution](#9.2).

Sources: [pyproject.toml:1-103](), [uv.lock:1-15]()

---

## Quantization

To maximize throughput and reduce memory overhead on CPU-constrained production nodes, Pocket TTS supports `int8` quantization. The quantization system leverages backends such as `torchao` [pyproject.toml:28]() or fallbacks to `torch.ao` [pyproject.toml:99-103](), compressing transformer layers with minimal impact on audio synthesis quality.

For benchmarking data and configuration guidelines, see [Quantization](#9.3).

Sources: [pyproject.toml:28](), [pyproject.toml:99-103]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [deploy.sh](deploy.sh)
- [docker-bake.hcl](docker-bake.hcl)
- [docker-compose.yaml](docker-compose.yaml)
- [swarm-config.yaml](swarm-config.yaml)

</details>



This document explains how to build and run Pocket TTS in Docker containers. It covers the `Dockerfile` structure, multi-platform builds using `docker-bake.hcl`, volume management for persistent caching, and production-grade orchestration using Docker Swarm via `swarm-config.yaml` and `deploy.sh`.

## Overview

Pocket TTS is containerized to facilitate easy deployment of its text-to-speech HTTP and WebSocket servers. The project uses the `uv` package manager for fast, reliable dependency resolution and provides configurations for both local single-container setups and multi-language production clusters.

**Key Features:**
- **Efficient Builds:** Based on `ghcr.io/astral-sh/uv:debian` for rapid dependency management [Dockerfile:1]().
- **Persistent Caching:** Uses dedicated Docker volumes to store model weights and voice safetensors, avoiding re-downloads [docker-compose.yaml:6-8]().
- **Multi-Platform Support:** Configured for container architectures via Docker Buildx [docker-bake.hcl:9-15]().
- **Production Ready:** Includes a Docker Swarm configuration with Traefik for SSL termination and path-based routing for multiple language model variants [swarm-config.yaml:2-130]().

Sources: [Dockerfile:1-12](), [docker-compose.yaml:1-14](), [docker-bake.hcl:1-16](), [swarm-config.yaml:1-130]()

## Docker Architecture

The following diagram bridges the high-level container build components with the specific code artifacts and entrypoint commands used during runtime.

```mermaid
graph TB
    subgraph "Build System"
        BAKE["docker-bake.hcl target: pocket-tts-server"] -->|Uses| DOCKERFILE["Dockerfile"]
    end
    
    subgraph "Container Runtime"
        DOCKERFILE -->|Installs via uv| ENTRY["ENTRYPOINT: uv run pocket-tts"]
        ENTRY -->|Executes| SERVE["CLI Command: serve --host 0.0.0.0"]
    end
    
    subgraph "Persistent Storage Volumes"
        SERVE -.->|Mounts| HF_VOL["hf_cache volume /root/.cache/huggingface"]
        SERVE -.->|Mounts| PTTS_VOL["pocket_tts_cache volume /root/.cache/pocket_tts"]
    end
    
    subgraph "External Hub"
        HF_VOL -.->|Downloads Weights| HF_HUB["Hugging Face Hub"]
    end

    style HF_VOL stroke-dasharray: 5 5
    style PTTS_VOL stroke-dasharray: 5 5
```

Sources: [Dockerfile:1-12](), [docker-bake.hcl:9-15](), [docker-compose.yaml:6-14]()

## Dockerfile Implementation

The `Dockerfile` is optimized for minimal image size and fast startup. It copies dependency manifests and source files before validating the installation and setting up the entrypoint.

| Instruction | Code Entity / File | Purpose |
|:---|:---|:---|
| `FROM` | `ghcr.io/astral-sh/uv:debian` | High-performance Python package manager base image [Dockerfile:1]() |
| `COPY` | `pyproject.toml`, `uv.lock`, `README.md`, `.python-version` | Metadata and dependency locks for deterministic resolution [Dockerfile:4-7]() |
| `COPY` | `./pocket_tts` | Source code package for the TTS engine [Dockerfile:8]() |
| `RUN` | `uv run pocket-tts --help` | Validates installation integrity during image build [Dockerfile:10]() |
| `ENTRYPOINT`| `["uv", "run", "pocket-tts"]` | Maps container execution directly to the CLI tool [Dockerfile:12]() |

Sources: [Dockerfile:1-12]()

## Docker Compose Configuration

For local development or single-server deployment, `docker-compose.yaml` manages service lifecycles and volume persistence.

```yaml
services:
  pocket-tts:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - pocket_tts_cache:/root/.cache/pocket_tts
      - hf_cache:/root/.cache/huggingface
    command: ["serve", "--host", "0.0.0.0"]
    restart: unless-stopped

volumes:
  pocket_tts_cache:
  hf_cache:
```

### Volume Management
1.  **`pocket_tts_cache`**: Stores exported voice safetensors and user voice data [docker-compose.yaml:7,13]().
2.  **`hf_cache`**: Stores downloaded model weights (FlowLM and Mimi) from Hugging Face to avoid repeated bandwidth usage [docker-compose.yaml:8,14]().

### Restart Policy
The `unless-stopped` policy ensures the TTS server recovers from system reboots or unexpected container crashes unless explicitly stopped by the operator [docker-compose.yaml:10]().

Sources: [docker-compose.yaml:1-14]()

## Production Deployment (Docker Swarm)

The project includes `swarm-config.yaml` for scalable, high-availability deployments. It utilizes **Traefik** as a reverse proxy to route incoming traffic to different language-specific backend service instances.

### Language Routing Architecture

The diagram below connects the Traefik routing rules defined in `swarm-config.yaml` to the specific backend service targets and CLI arguments.

```mermaid
graph LR
    USER["HTTP/HTTPS Request"] --> TRAEFIK["Traefik v3.6.7 (Port 80/443)"]
    
    subgraph "Swarm Services"
        TRAEFIK -->|PathPrefix(/english)| BE_EN["backend-english"]
        TRAEFIK -->|PathPrefix(/english_18m)| BE_18M["backend-english-18m"]
        TRAEFIK -->|PathPrefix(/english_7m)| BE_7M["backend-english-7m"]
    end
    
    BE_EN -.->|Command Arguments| CMD_EN["serve --language english --quantize"]
    BE_18M -.->|Command Arguments| CMD_18M["serve --language english_18m_2026-10 --quantize"]
    BE_7M -.->|Command Arguments| CMD_7M["serve --language english_7m_2026-10 --quantize"]

    style TRAEFIK stroke-dasharray: 2 2
```

### Optimization and Configuration Rules
- **Quantization**: Production backend services append the `--quantize` flag to reduce memory consumption and speed up CPU inference [swarm-config.yaml:39, 77, 113]().
- **Path Stripping**: Traefik middleware items (e.g., `strip-api-english`) use regular expression replacement (`^/english/(.*)`) to strip prefix routing paths before forwarding requests to the containerized FastAPI application [swarm-config.yaml:44-46]().
- **Placement Constraints**: Traefik is constrained to run on swarm manager nodes [swarm-config.yaml:30-33]().

Sources: [swarm-config.yaml:1-130]()

## Build Automation

The build and deployment lifecycle is automated via `docker-bake.hcl` and `deploy.sh`.

### Multi-Platform Configuration
The `pocket-tts-server` build target defines container build contexts, Dockerfile locations, target platform architectures, and image tagging schemas [docker-bake.hcl:9-16]().

### Deployment Script (`deploy.sh`)
The deployment script performs three sequential steps:
1.  **Extracts Version Tag**: Retrieves the short Git commit hash to tag the container image uniquely [deploy.sh:2]().
2.  **Builds and Pushes**: Invokes `docker buildx bake` via SSH on the target host to build and push images to the container registry [deploy.sh:3-4]().
3.  **Deploys Stack**: Executes `docker stack deploy` to update the Swarm cluster configuration [deploy.sh:6-7]().

Sources: [docker-bake.hcl:1-16](), [deploy.sh:1-7]()

## Best Practices

### `.dockerignore` Configuration
To keep image sizes small and build times fast, the `.dockerignore` file explicitly excludes irrelevant local artifacts:
- Git version control metadata (`.git`) [.dockerignore:1]()
- Python virtual environments (`.venv`, `/.venv/`) [.dockerignore:2,7]()
- Python cache files (`__pycache__`, `*.pyc`) [.dockerignore:3-4]()
- Test scripts and temporary model checkpoints (`tests/test_custom_path.py`, `temp_models/`) [.dockerignore:5-6]()

### Resource Optimization
- **Memory Allocation**: Ensure the container host provides adequate RAM (at least 4GB recommended) for loading transformer weights.
- **CPU Optimization**: Always utilize `--quantize` in production environments to leverage optimized CPU kernels [swarm-config.yaml:39]().
- **Cache Persistence**: Bind-mount or use named volumes for `/root/.cache/huggingface` to prevent downloading model weights on every container restart [docker-compose.yaml:8]().

Sources: [.dockerignore:1-7](), [docker-compose.yaml:6-8](), [swarm-config.yaml:39]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-package.yml](.github/workflows/publish-package.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version](.python-version)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document covers how Pocket TTS is packaged and distributed to end users via PyPI. It explains the build system configuration, dependency management, version control, and the automated publishing workflow that deploys releases.

For information about Docker-based deployment, see [Docker Deployment](). For general development setup, see [Project Setup]().

---

## Overview

Pocket TTS is distributed as a Python package on PyPI under the name `pocket-tts`. The package uses modern Python packaging standards with `pyproject.toml` as the single source of configuration, `hatchling` as the build backend, and `uv` for dependency management. An automated GitHub Actions workflow handles building and publishing releases to PyPI using trusted publishing (OIDC).

Sources: [pyproject.toml:1-74](), [.github/workflows/publish-package.yml:1-21]()

---

## Package Configuration

### Package Metadata

```mermaid
graph TB
    subgraph "pyproject.toml Structure"
        META["[project]<br/>name = 'pocket-tts'<br/>version = '4.0.1'"]
        DEPS["dependencies"]
        SCRIPTS["[project.scripts]<br/>pocket-tts entry point"]
        BUILD["[build-system]<br/>hatchling backend"]
    end
    
    subgraph "Package Contents"
        SRC["pocket_tts/<br/>source code"]
        CLI["main.py<br/>cli_app entry point"]
        MODELS["Model code"]
        UTILS["Utilities"]
    end
    
    subgraph "Build Outputs"
        WHEEL["*.whl<br/>wheel distribution"]
        SDIST["*.tar.gz<br/>source distribution"]
    end
    
    META --> BUILD
    DEPS --> BUILD
    SCRIPTS --> CLI
    BUILD --> SRC
    BUILD --> WHEEL
    BUILD --> SDIST
    
    SRC --> WHEEL
    CLI --> WHEEL
    MODELS --> WHEEL
    UTILS --> WHEEL
```

**Package Metadata Configuration**

The package is defined in [pyproject.toml:1-24]() with the following key attributes:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `name` | `"pocket-tts"` | PyPI package name [pyproject.toml:2]() |
| `version` | `"4.0.1"` | Current release version [pyproject.toml:5]() |
| `requires-python` | `">= 3.10,<3.15"` | Supported Python versions [pyproject.toml:3]() |
| `description` | `"Kyutai's pocket-sized text-to-speech!"` | Short description [pyproject.toml:4]() |
| `readme` | `"README.md"` | Long description source [pyproject.toml:6]() |

Sources: [pyproject.toml:1-6]()

### CLI Entry Point

The package exposes a command-line interface through the `[project.scripts]` section:

```toml
[project.scripts]
pocket-tts = "pocket_tts.main:cli_app"
```

This creates the `pocket-tts` command that invokes the `cli_app` function from `pocket_tts/main.py`.

Sources: [pyproject.toml:79-80]()

---

## Build System

### Hatchling Configuration

```mermaid
graph LR
    PYPROJECT["pyproject.toml<br/>[build-system]"]
    HATCHLING["hatchling<br/>build backend"]
    TARGETS["[tool.hatch.build.targets.wheel]"]
    PACKAGES["packages = ['pocket_tts']"]
    
    PYPROJECT --> HATCHLING
    HATCHLING --> TARGETS
    TARGETS --> PACKAGES
    
    SOURCE["Source tree:<br/>pocket_tts/"]
    WHEEL["Built wheel:<br/>*.whl"]
    
    PACKAGES --> SOURCE
    SOURCE --> HATCHLING
    HATCHLING --> WHEEL
```

The build system is configured in [pyproject.toml:72-77]():

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["pocket_tts"]
```

**Build Backend:** `hatchling` is a modern, standards-compliant build backend that:
- Implements PEP 517 (build backend interface) [pyproject.toml:74]()
- Creates both wheel (`.whl`) and source distribution (`.tar.gz`) files.
- Handles package metadata and file inclusion automatically.

**Package Selection:** The `packages = ["pocket_tts"]` directive tells hatchling to include only the `pocket_tts` directory in the built distribution, excluding test files, documentation, and other development artifacts [pyproject.toml:76-77]().

Sources: [pyproject.toml:72-77]()

---

## Dependency Management

### Runtime Dependencies

The package declares runtime dependencies in [pyproject.toml:7-24]():

| Category | Packages | Purpose |
|----------|----------|---------|
| Core ML | `torch>=2.5.0`, `numpy>=2`, `einops>=0.4.0`, `scipy>=1.5.0` | Model execution and array operations [pyproject.toml:8-21]() |
| ML Infrastructure | `safetensors>=0.4.0`, `sentencepiece>=0.2.1`, `tokenizers>=0.21`, `huggingface_hub>=0.13.0` | Model loading and tokenization [pyproject.toml:12-22]() |
| Type Safety | `pydantic>=2`, `typing_extensions>=4.10.0` | Runtime validation [pyproject.toml:11-16]() |
| CLI/Web | `typer>=0.10.0`, `fastapi>=0.100`, `uvicorn>=0.13.0`, `python-multipart>=0.0.21` | User interfaces [pyproject.toml:15-19]() |
| HTTP | `requests>=2.20.0` | Resource downloads [pyproject.toml:23]() |

**Optional Dependencies:**
- `audio`: `soundfile>=0.12.0` for audio I/O support [pyproject.toml:27]().
- `quantize`: `torchao>=0.16.0` for int8 quantization support [pyproject.toml:28]().

Sources: [pyproject.toml:7-29]()

### Dependency Locking

The `uv.lock` file contains pinned versions of all dependencies and their transitive dependencies, ensuring reproducible builds across environments. The lock file uses uv's lock format version 1 with multiple resolution markers for different Python versions and platforms [uv.lock:1-8]().

Sources: [uv.lock:1-8]()

---

## PyPI Publishing Workflow

### Automated Release Pipeline

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant WF as "publish-package.yml"
    participant UV as "uv build"
    participant PYPI as "PyPI"
    
    DEV->>GH: Create release<br/>(git tag + release notes)
    GH->>WF: Trigger workflow<br/>on: release: created
    
    WF->>WF: Checkout code<br/>actions/checkout@v2
    WF->>UV: Install uv<br/>astral-sh/setup-uv@v7
    
    rect rgb(250, 250, 250)
        Note over UV: Build Phase
        UV->>UV: Read pyproject.toml
        UV->>UV: Resolve dependencies
        UV->>UV: Build wheel (.whl)
        UV->>UV: Build sdist (.tar.gz)
    end
    
    rect rgb(250, 250, 250)
        Note over WF,PYPI: Publish Phase (OIDC)
        WF->>PYPI: Authenticate via OIDC<br/>(trusted publishing)
        WF->>PYPI: Upload distributions<br/>pypa/gh-action-pypi-publish
        PYPI->>PYPI: Validate & index package
    end
    
    PYPI-->>DEV: Package available<br/>pip install pocket-tts
```

The publishing workflow is defined in [.github/workflows/publish-package.yml:1-21]().

**Trigger Condition:** The workflow runs automatically when a GitHub release is created [.github/workflows/publish-package.yml:3-5]().

**Build Job Steps:**
1. **Checkout**: Fetches the repository code [.github/workflows/publish-package.yml:15]().
2. **Install uv**: Installs the `uv` package manager [.github/workflows/publish-package.yml:16-17]().
3. **Build**: Runs `uv build` to create wheel and source distributions [.github/workflows/publish-package.yml:18-19]().
4. **Publish**: Uploads distributions to PyPI using trusted publishing [.github/workflows/publish-package.yml:20-21]().

**Trusted Publishing (OIDC):** The workflow uses PyPI's trusted publishing feature, requiring `id-token: write` permissions [.github/workflows/publish-package.yml:12-13]().

Sources: [.github/workflows/publish-package.yml:1-21]()

---

## Version Management

### Version Update Process

The version is hardcoded in [pyproject.toml:5]():
```toml
version = "4.0.1"
```

**Version Update Workflow:**
1. Manually update the version string in `pyproject.toml`.
2. Commit the change to the repository.
3. Create a Git tag matching the version (e.g., `v4.0.1`).
4. Create a GitHub release from the tag.
5. The publish workflow automatically triggers and deploys to PyPI.

Sources: [pyproject.toml:5]()

---

## Build Configuration Details

### UV Package Manager Settings

Additional configuration in [pyproject.toml:82-87]():

```toml
[tool.uv]
exclude-newer = "7 days"
# System python distribution can have header files missing, so we use only the python
# distributions provided by uv which have everything included.
python-preference = "only-managed"
```

This ensures builds use uv's managed Python distributions, which include complete header files needed for building native extensions in dependencies.

Sources: [pyproject.toml:82-87]()

### Ruff Formatting Rules

The package enforces consistent formatting and linting rules [pyproject.toml:57-70]():

```toml
[tool.ruff]
line-length = 100

[tool.ruff.format]
line-ending = "lf"
skip-magic-trailing-comma = true

[tool.ruff.lint.flake8-tidy-imports]
ban-relative-imports = "all"
```

This ensures consistent code style in the distributed source files and prevents relative imports that can break when packaged.

Sources: [pyproject.toml:57-90]()

---

## Summary

| Aspect | Implementation |
|--------|----------------|
| **Build Backend** | hatchling [pyproject.toml:72-74]() |
| **Package Manager** | uv [pyproject.toml:82-87]() |
| **Version Management** | Manual in `pyproject.toml` [pyproject.toml:5]() |
| **PyPI Publishing** | Automated via GitHub Actions + OIDC [.github/workflows/publish-package.yml:1-21]() |
| **Python Support** | 3.10 - 3.14 [pyproject.toml:3]() |
| **CLI Entry Point** | `pocket-tts` [pyproject.toml:79-80]() |

Sources: [pyproject.toml:1-103](), [.github/workflows/publish-package.yml:1-21]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/quantization.md](docs/quantization.md)
- [pocket_tts/quantization.py](pocket_tts/quantization.py)
- [scripts/evaluate_quantization.py](scripts/evaluate_quantization.py)
- [tests/test_quantization.py](tests/test_quantization.py)

</details>



Pocket TTS supports dynamic int8 quantization to significantly reduce runtime memory usage and improve inference speed on CPU architectures. By converting specific weight matrices from float32 to int8, the system achieves approximately a 2x reduction in model memory footprint with negligible impact on audio quality [docs/quantization.md:3-6]().

## Implementation Architecture

The quantization logic is encapsulated in `pocket_tts/quantization.py` [pocket_tts/quantization.py:1-10](). It provides a unified interface for applying dynamic quantization regardless of the underlying PyTorch version or hardware architecture [docs/quantization.md:34-38]().

### Backend Selection
The system automatically detects the optimal backend using `_get_backend()` [pocket_tts/quantization.py:27-45]().

| Backend | Requirement | Target Architecture |
| :--- | :--- | :--- |
| **torchao** | `torchao` installed, Torch 2.10+ | Optimized C++ kernels for x86 and ARM [docs/quantization.md:36]() |
| **torch.ao** | Torch 2.5 - 2.9 | Legacy fallback (FBGEMM/QNNPACK) [docs/quantization.md:37]() |

### Quantization Flow
When `TTSModel.load_model(quantize=True)` is invoked, the model initialization sequence triggers `apply_dynamic_int8` [pocket_tts/quantization.py:66-94]().

**Data Flow Diagram: Quantization Application**

```mermaid
graph TD
    subgraph "Initialization"
        A["TTSModel.load_model(quantize=True)"] --> B["FlowLMModel.from_pydantic_config"]
        B --> C["apply_dynamic_int8(flow_lm, quantize_groups)"]
    end

    subgraph "pocket_tts.quantization"
        C --> D["_get_backend()"]
        D -- "torchao" --> E["_apply_torchao"]
        D -- "torch.ao" --> F["_apply_torch_ao"]
        
        E --> G["StreamingTransformerLayer Quantization"]
        F --> G
    end

    subgraph "Model Components"
        G --> H["layer.self_attn"]
        G --> I["layer.linear1 / layer.linear2"]
        G -. "Skip" .-> J["flow_net"]
        G -. "Skip" .-> K["MimiModel Decoder"]
    end
```
Sources: [pocket_tts/quantization.py:27-136]()

## Layer Coverage

Quantization is applied selectively to balance performance gains against numerical stability. By default, the `RECOMMENDED_CONFIG` targets the largest components of the `FlowLMModel` [pocket_tts/quantization.py:24]().

| Group | Code Entity | Parameters | Impact |
| :--- | :--- | :--- | :--- |
| `attention` | `layer.self_attn` [pocket_tts/quantization.py:105](), [pocket_tts/quantization.py:127]() | ~25M | High speedup in transformer blocks [docs/quantization.md:73]() |
| `ffn` | `layer.linear1`, `layer.linear2` [pocket_tts/quantization.py:108-113](), [pocket_tts/quantization.py:131-136]() | ~50M | Major memory reduction [docs/quantization.md:74]() |
| `flow_net` | `flow_lm.flow_net` [pocket_tts/quantization.py:100](), [pocket_tts/quantization.py:122-123]() | ~7M | Optional; often skipped to preserve quality [docs/quantization.md:76]() |

The **Mimi VAE decoder** (convolutional layers) remains in float32 to ensure high-fidelity audio reconstruction, as convolutional quantization often requires calibration not utilized in this dynamic approach [docs/quantization.md:76]().

Sources: [pocket_tts/quantization.py:97-136](), [docs/quantization.md:67-76]()

## Performance Benchmarks

Quantization reduces the runtime memory of the FlowLM component from ~450 MB to ~234 MB [docs/quantization.md:45-56]().

### x86 (Ubuntu / FBGEMM)
| Config | Runtime Memory | Real-Time Speed (RTS) | Speedup |
| :--- | :--- | :--- | :--- |
| Baseline | 450 MB | 3.17x [docs/quantization.md:47]() | -- |
| **attention_ffn** | **234 MB** [docs/quantization.md:48]() | **4.04x** [docs/quantization.md:48]() | **1.27x** [docs/quantization.md:48]() |

### ARM (Apple M4 / QNNPACK via torchao)
| Config | Runtime Memory | Real-Time Speed (RTS) | Speedup |
| :--- | :--- | :--- | :--- |
| Baseline | 450 MB | 6.33x [docs/quantization.md:55]() | -- |
| **attention_ffn** | **234 MB** [docs/quantization.md:56]() | **7.76x** [docs/quantization.md:56]() | **1.23x** [docs/quantization.md:56]() |

*Note: On ARM architectures, using the `torch.ao` fallback (Torch 2.5-2.9) results in a performance regression (~16% slower). Upgrading to `torchao` is required for ARM speedups [docs/quantization.md:58-59]().*

Sources: [docs/quantization.md:39-59]()

## Quality Impact

The impact on speech quality is statistically negligible. Evaluation harness results across 8 voices show:

*   **Word Error Rate (WER):** The delta for the `attention_ffn` config is $-0.022 \pm 0.032$, meaning the difference is indistinguishable from measurement noise [docs/quantization.md:64-65]().
*   **Numerical Stability:** Tests verify that quantized models do not produce NaNs or silent audio [tests/test_quantization.py:27-36]().

Sources: [docs/quantization.md:60-66](), [tests/test_quantization.py:27-36]()

## Evaluation Script

The evaluation harness `scripts/evaluate_quantization.py` provides benchmarking capabilities across different quantization configurations (`CONFIGS`) [scripts/evaluate_quantization.py:37-46](). It executes the following pipeline:

1. Loads the base model and applies dynamic int8 quantization via `load_and_quantize_model()` [scripts/evaluate_quantization.py:140-155]().
2. Generates audio against structured evaluation text (`EVAL_TEXT`, `QUALITY_SENTENCES`) for all voices in `VOICES` [scripts/evaluate_quantization.py:67-93]().
3. Measures Real-Time Speed (`RTS = audio_duration / wall_clock`), model sizes (`get_model_size_mb()`), SNR, PESQ, and Whisper WER [scripts/evaluate_quantization.py:55-120]().
4. Persists outputs and summary CSV/markdown reports [scripts/evaluate_quantization.py:8-9]().

Sources: [scripts/evaluate_quantization.py:1-155]()

## Usage

### CLI
Enable quantization with the `--quantize` flag [docs/quantization.md:10-11](), [tests/test_quantization.py:53-60]():
```bash
pocket-tts generate --quantize --text "Hello world"
pocket-tts serve --quantize
```
Sources: [docs/quantization.md:9-12]()

### Python API
Pass `quantize=True` to the `TTSModel.load_model()` factory method [docs/quantization.md:16-22]():
```python
from pocket_tts import TTSModel

model = TTSModel.load_model(quantize=True)
voice_state = model.get_state_for_audio_prompt("alba")
audio = model.generate_audio(voice_state, "Hello world!")
```
Sources: [docs/quantization.md:16-22]()

## Technical Entity Mapping

The following diagram maps high-level quantization concepts to specific code entities within the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_BACKEND[""Backend Selection & Dispatch""]
        NL_LAYERS[""Target Layer Groups (Attention/FFN)""]
        NL_EVAL[""Evaluation Harness & Metrics""]
    end

    subgraph "Code Entity Space"
        CE_GET_BACK[""_get_backend()""]
        CE_APPLY[""apply_dynamic_int8()""]
        CE_ATTN[""StreamingTransformerLayer.self_attn""]
        CE_FFN[""StreamingTransformerLayer.linear1/2""]
        CE_EVAL_SCRIPT[""scripts/evaluate_quantization.py""]
    end

    NL_BACKEND --> CE_GET_BACK
    NL_BACKEND --> CE_APPLY
    NL_LAYERS --> CE_ATTN
    NL_LAYERS --> CE_FFN
    NL_EVAL --> CE_EVAL_SCRIPT

    CE_APPLY --> CE_ATTN
    CE_APPLY --> CE_FFN
    CE_GET_BACK --> CE_APPLY
```
Sources: [pocket_tts/quantization.py:27-136](), [scripts/evaluate_quantization.py:1-46]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



## Purpose and Scope

This page serves as the high-level reference hub for Pocket TTS, compiling system constants, quick-reference lookups, performance summaries, community ports, and troubleshooting guides. As a parent page, it provides concise overviews of key operational metrics and ecosystem integrations, deferring detailed benchmarking, third-party ports, and in-depth diagnostics to its specialized child pages:
- For latency, speed, and resource optimization, see [Performance Characteristics](#10.1).
- For WebAssembly, ONNX, MLX, and Rust ports, see [Community Implementations](#10.2).
- For error resolution, cloning limits, and debugging utilities, see [Troubleshooting](#10.3).

Sources: [README.md:1-38](), [pocket_tts/default_parameters.py:1-65]()

---

## System Constants & Quick Reference

Pocket TTS operates on standardized parameters designed for CPU efficiency, lightweight footprint, and low-latency audio generation. The core architectural and operational constants are summarized below.

| Constant | Value | Location | Purpose |
|----------|-------|----------|---------|
| `DEFAULT_VARIANT` | `"0.1.0"` | [README.md:8]() | Default model version identifier |
| Sample Rate | `24000` Hz | [README.md:8]() | Audio output sample rate (24kHz mono) |
| First Chunk Latency | `~200` ms | [README.md:28]() | Time to first audio chunk on CPU |
| Generation Speed | `~6x` real-time | [README.md:29]() | Execution speed on M4 MacBook Air CPU |
| CPU Cores Used | `2` cores | [README.md:30]() | Parallel threads utilized by default |
| Model Parameters | `100M` (down to `1.9M`) | [README.md:18-26]() | Total trainable parameters across variants |
| Default Temperature | `0.3` | [pocket_tts/default_parameters.py:4]() | Latent generation randomness |

Sources: [README.md:24-34](), [pocket_tts/default_parameters.py:1-12]()

---

## 10.1 Performance Characteristics

Pocket TTS is engineered specifically to run efficiently on commodity CPUs without requiring GPU acceleration or web APIs [README.md:5-30]. The system achieves sub-200ms time-to-first-audio latency and operates roughly 6x faster than real-time on standard hardware like an M4 MacBook Air while consuming only two CPU threads [README.md:28-30]. Recent releases introduce ultra-compact English variants down to 1.9M parameters that can reach up to 25x real-time speed on a single CPU thread [README.md:18].

For detailed benchmarks across hardware profiles, memory footprints, CPU utilization analysis, and optimization strategies (such as int8 quantization and thread pinning), see [Performance Characteristics](#10.1).

Sources: [README.md:5-30]()

---

## 10.2 Community Implementations

The Pocket TTS ecosystem extends well beyond the core Python repository. Community contributors and downstream developers have created various ports and bindings to run the model in diverse runtime environments, including browser-based WebAssembly, ONNX Runtime, Apple MLX, and standalone Rust binaries.

For comprehensive details on community ports, downstream projects, web deployments, and integration guides, see [Community Implementations](#10.2).

Sources: [README.md:35](), [README.md:52-60]()

---

## 10.3 Troubleshooting

While Pocket TTS is designed for seamless out-of-the-box usage via `pip` or `uv` [README.md:46-48], users may occasionally encounter issues related to voice cloning audio quality, model weight downloads behind firewalls, or CPU resource contention. Cleaning reference audio samples (e.g., using enhancement tools) significantly improves voice cloning fidelity, and ensuring correct environment variables (`HF_HOME`, `POCKET_TTS_CACHE`) resolves weight caching issues.

For common error messages, model loading failures, voice cloning limitations, performance tuning tips, and debugging utilities, see [Troubleshooting](#10.3).

Sources: [README.md:93-95](), [pocket_tts/utils/download.py:15-40]()

---

# Page: Performance Characteristics

# Performance Characteristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/quantization.md](docs/quantization.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/quantization.py](pocket_tts/quantization.py)
- [scripts/evaluate_quantization.py](scripts/evaluate_quantization.py)
- [tests/test_quantization.py](tests/test_quantization.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



This page documents the performance characteristics, resource requirements, and optimization strategies of Pocket TTS. It covers throughput metrics, latency measurements, resource utilization, memory footprints, quantization impacts, and the parallel execution model that enables efficient CPU-based text-to-speech generation.

For information about configuring generation parameters that affect performance, see [6.1 Generation Parameters](). For details on the streaming infrastructure that enables low-latency operation, see [5.3 Streaming Architecture]().

Sources: [README.md:5-36](), [docs/quantization.md:3-8]()

---

## Model Size and Resource Requirements

Pocket TTS is designed for efficient CPU execution with minimal resource requirements, offering a range of model sizes from standard 100M-parameter models down to ultra-lightweight English variants as small as 1.9M parameters [README.md:18-26]().

| Metric | Value | Notes |
|--------|-------|-------|
| Standard Parameters | 100M | Combined FlowLM and Mimi models [README.md:26]() |
| Small Model Variants | 18.2M, 6.9M, 1.9M | English-only decoder-included variants [README.md:18]() |
| Model Size on Disk | ~10-100 MB | Stored in safetensors format |
| CPU Cores Used | 2 | One for generation, one for decoding [README.md:30]() |
| Thread Configuration | 1 thread/core | Set via `torch.set_num_threads(1)` [pocket_tts/models/tts_model.py:49]() |
| Memory Footprint | ~200-500 MB | Varies based on quantization and model size [docs/quantization.md:45-56]() |
| Supported Python | 3.10-3.14 | Cross-version compatibility [README.md:8]() |
| PyTorch Version | 2.5+ | CPU-only, no GPU required [README.md:8]() |

The model initialization reports its size after loading in `TTSModel._from_pydantic_config_with_weights` [pocket_tts/models/tts_model.py:130-218]().

Sources: [README.md:8-30](), [pocket_tts/models/tts_model.py:49-218](), [docs/quantization.md:45-56]()

---

## Throughput and Real-Time Factor

Pocket TTS generates audio faster than real-time on modern CPUs. Small variants can run up to 25x faster than real-time on a single CPU thread [README.md:18](). The system tracks and reports throughput using the **Real-Time Factor (RTF)** metric, where RTF > 1.0 indicates faster-than-real-time generation:

```
RTF = Duration of Generated Audio / Time Taken to Generate
```

### Typical Performance

| Platform / Model | RTF | Effective Speed |
|----------|-----|----------------|
| MacBook Air M4 (Standard 100M) | ~6.0x | 6 seconds of audio per second [README.md:29]() |
| MacBook Air M4 (Small Models) | Up to ~25.0x | 25 seconds of audio per second [README.md:18]() |
| Modern Intel/AMD CPU (Baseline) | ~3-4x | 3-4 seconds of audio per second [docs/quantization.md:47]() |
| Modern Intel/AMD CPU (Quantized) | ~4-4.5x | 4-4.5 seconds of audio per second [docs/quantization.md:48]() |

The RTF is calculated and logged in `_generate_audio_stream_short_text` [pocket_tts/models/tts_model.py:463-475]():

```python
duration_generated_audio = int(
    total_generated_samples * 1000 / self.config.mimi.sample_rate
)
generation_time = int((time.monotonic() - t_generating) * 1000)
real_time_factor = duration_generated_audio / generation_time

logger.info(
    "Generated: %d ms of audio in %d ms so %.2fx faster than real-time",
    duration_generated_audio,
    generation_time,
    real_time_factor,
)
```

Sources: [README.md:18-29](), [pocket_tts/models/tts_model.py:463-475](), [docs/quantization.md:43-58]()

---

## Latency Characteristics

Pocket TTS achieves low latency through streaming architecture and parallel processing:

### Key Latency Metrics

| Stage | Typical Latency | Notes |
|-------|----------------|-------|
| First Audio Chunk | ~200ms | Time to first playable audio [README.md:28]() |
| Per-Frame Generation | ~80ms | 12.5 Hz generation rate [pocket_tts/models/tts_model.py:487]() |
| Mimi Decoding | <80ms/frame | Parallel with next frame generation |
| Text Tokenization | <10ms | Minimal overhead |
| Audio Prompt Encoding | ~50-100ms | Cached for reuse [pocket_tts/models/tts_model.py:548-552]() |

### Latency Breakdown Diagram

```mermaid
sequenceDiagram
    participant User
    participant TTSModel as "TTSModel"
    participant FlowLMModel as "FlowLMModel"
    participant MimiModel as "MimiModel"
    participant Queue as "latents_queue"
    
    Note over User,Queue: "Phase 1: Initialization (~100ms)"
    User->>TTSModel: "generate_audio_stream()"
    TTSModel->>TTSModel: "prepare_text_prompt()"
    TTSModel->>FlowLMModel: "Text tokenization"
    FlowLMModel-->>TTSModel: "tokens"
    TTSModel->>TTSModel: "Start decoder thread"
    
    Note over User,Queue: "Phase 2: First Chunk (~100ms)"
    TTSModel->>FlowLMModel: "_run_flow_lm_and_increment_step()"
    FlowLMModel-->>TTSModel: "first_latent"
    TTSModel->>Queue: "put(first_latent)"
    Queue->>MimiModel: "_decode_audio_worker()"
    MimiModel-->>User: "First audio chunk (200ms total)"
    
    Note over User,Queue: "Phase 3: Streaming (~80ms/frame)"
    loop "Every 80ms (12.5 Hz)"
        par "Parallel Processing"
            TTSModel->>FlowLMModel: "Generate frame N+1"
            FlowLMModel-->>TTSModel: "latent N+1"
            TTSModel->>Queue: "put(latent N+1)"
        and
            MimiModel->>MimiModel: "Decode frame N"
            MimiModel-->>User: "Audio chunk N"
        end
    end
```

Sources: [README.md:28](), [pocket_tts/models/tts_model.py:420-476](), [pocket_tts/models/tts_model.py:487]()

---

## Parallel Execution Model

Pocket TTS uses a **dual-threaded architecture** to maximize throughput and minimize latency by parallelizing latent sequence generation (`FlowLMModel`) and audio decoding (`MimiModel`):

```mermaid
graph TB
    subgraph "Main Thread"
        GT["GenerationThread"]
        MS["ModelState"]
        TEXT["text_to_generate"]
    end
    
    subgraph "Queues"
        LQ["latents_queue"]
        RQ["result_queue"]
    end
    subgraph "Decoder Thread"
        DW["_decode_audio_worker"]
        MIMI_STATE["MimiState"]
    end
    subgraph "Output"
        CHUNKS["AudioChunks"]
    end
    
    TEXT-->GT
    GT-->|"_autoregressive_generation"|MS
    MS-->|"GenerateLatent"|LQ
    LQ-->|"get"|DW
    DW-->|"decode_from_latent"|MIMI_STATE
    MIMI_STATE-->|"AudioFrame"|RQ
    RQ-->|"get"|CHUNKS
    GT-.->|"NoneSentinel"|LQ
    DW-.->|"DoneMessage"|RQ
    
    GT-->|"ThreadDaemon"|GT
    DW-->|"ThreadDaemon"|DW
```

### Threading Implementation

The system spawns two daemon threads:

1. **Generation Thread** [pocket_tts/models/tts_model.py:509-510](): Runs `_autoregressive_generation()` to produce latent codes at 12.5 Hz using `FlowLMModel`.
2. **Decoder Thread** [pocket_tts/models/tts_model.py:424-429](): Runs `_decode_audio_worker()` to decode latents to PCM audio using `MimiModel`.

Communication happens through thread-safe `queue.Queue` objects:

| Queue | Direction | Contents | Purpose |
|-------|-----------|----------|---------|
| `latents_queue` | Generation → Decoder | Latent tensors or `None` | Transfer frames for decoding [pocket_tts/models/tts_model.py:420-421]() |
| `result_queue` | Decoder → Main | `("chunk", audio)`, `("done", None)`, etc. | Stream results back [pocket_tts/models/tts_model.py:422-423]() |

Sources: [pocket_tts/models/tts_model.py:419-476](), [pocket_tts/models/tts_model.py:509-546]()

---

## Quantization and Optimization

Pocket TTS supports **Dynamic Int8 Quantization** via `apply_dynamic_int8()` to significantly reduce memory usage and improve inference speed on x86 and ARM CPUs [docs/quantization.md:3-8](), [pocket_tts/quantization.py:66-81]().

### Performance Impact of Quantization

Benchmarks on x86 (Ubuntu) and ARM (M4 MacBook Air) show substantial improvements [docs/quantization.md:43-58]():

| Platform | Baseline RTF | Quantized RTF | Speedup | Memory Reduction |
|----------|--------------|---------------|---------|------------------|
| x86 (Ubuntu) | 3.17x | 4.04x | 1.27x | 450 MB → 234 MB [docs/quantization.md:47-48]() |
| ARM (M4) | 6.33x | 7.76x | 1.23x | 450 MB → 234 MB [docs/quantization.md:55-56]() |

### Optimization Implementation

The quantization system targets specific layer groups in `FlowLMModel` through `apply_dynamic_int8` [pocket_tts/quantization.py:66-81]():

```mermaid
graph TD
    subgraph "FlowLMModel"
        TRANSFORMER["StreamingTransformer"]
        subgraph "QuantizedLayerGroups"
            ATTN["self_attn (Q/K/V/Out)"]
            FFN["linear1 & linear2"]
        end
        subgraph "Float32Layers"
            FLOW_NET["flow_net"]
        end
    end
    subgraph "MimiModel"
        DEC["SEANetDecoder"]
    end
    
    ATTN---|"Int8Dynamic"|TRANSFORMER
    FFN---|"Int8Dynamic"|TRANSFORMER
```

The quantization module automatically selects the best available backend: `torchao` (for Torch 2.10+) or `torch.ao` as a fallback [pocket_tts/quantization.py:27-45]().

Sources: [docs/quantization.md:3-76](), [pocket_tts/quantization.py:1-136]()

---

## Key Performance Strategies

### 1. KV Cache for Attention
The streaming transformer maintains a Key-Value (KV) cache within `ModelState` to avoid recomputing attention for past tokens, enabling O(1) complexity per new token [pocket_tts/models/tts_model.py:268-273]().

### 2. Voice State Caching
Voice states are cached using `@lru_cache` in `get_state_for_audio_prompt()` to avoid reprocessing identical audio prompts [pocket_tts/models/tts_model.py:548-552]().

### 3. Single-Threaded PyTorch Execution
PyTorch inter-op and intra-op thread counts are explicitly bounded to prevent thread contention during multi-core execution [pocket_tts/models/tts_model.py:49]().

### 4. Pre-loaded Models in Server Mode
The `serve` command keeps the model loaded in memory between HTTP requests, eliminating initialization overhead [README.md:94]().

Sources: [README.md:94](), [pocket_tts/models/tts_model.py:49-552]()

---

## Performance Monitoring

The system automatically logs performance metrics after generation in `_generate_audio_stream_short_text()` [pocket_tts/models/tts_model.py:463-475]():

| Metric | Code Location | Description |
|--------|----------|----------------|
| Average Step Time | `_autoregressive_generation()` | Milliseconds per generative transformer step [pocket_tts/models/tts_model.py:546]() |
| Real-Time Factor | `_generate_audio_stream_short_text()` | Ratio of generated audio duration to wall-clock time [pocket_tts/models/tts_model.py:475]() |
| Mimi Decoding Time | `_decode_audio_worker()` | Time taken to decode latent frames into PCM audio [pocket_tts/models/tts_model.py:448]() |

Sources: [pocket_tts/models/tts_model.py:448-546]()

---

# Page: Community Implementations

# Community Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [rust/README.md](rust/README.md)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



This page documents community-created implementations, ports, and downstream projects built on Pocket TTS. These encompass browser-based WebAssembly ports, hardware-accelerated backends such as MLX and Rust-based runtimes, and ecosystem integrations like Home Assistant and game engine wrappers.

For information regarding the official Python implementation and deployment options, see [Deployment](#9). For the standalone Rust CLI port, see [Rust Standalone Binary](#12).

## Overview

Pocket TTS's compact footprint (ranging from 100M parameters down to 1.9M parameters) and CPU-oriented design facilitate porting to alternative runtimes and platforms. Community contributions target multiple execution targets while preserving the core neural architecture defined by `FlowLMModel` and `MimiModel`.

Sources: [README.md:1-37](), [rust/README.md:1-26]()

## Browser-Based Implementations

### WebAssembly and ONNX Ports

Community developers have exposed client-side text-to-speech execution via WebAssembly and web-compatible runtimes:

| Implementation | Author | Tech Stack | Execution Model |
|---------------|--------|------------|-----------------|
| `wasm-pocket-tts` | @LaurentMazare | Rust + XN framework | WebAssembly client-side execution |
| `pocket-tts-onnx-export` | @KevinAHM | ONNX Runtime Web | Browser tensor execution |
| `pocket-tts` (Candle) | @babybirdprd | Rust + Candle + PyO3 | WASM / Native binding |

### Ecosystem Architecture

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        TTSModel["TTSModel (pocket_tts/models/)"]
        FlowLMModel["FlowLMModel (pocket_tts/models/flow_lm.py)"]
        MimiModel["MimiModel (pocket_tts/models/mimi.py)"]
        TTSModel --> FlowLMModel
        TTSModel --> MimiModel
    end
    
    subgraph "Community_WASM_Ports"
        WasmXN["wasm-pocket-tts<br/>Rust + XN Framework"]
        ONNX["pocket-tts-onnx-export<br/>ONNX Runtime Web"]
        Candle["pocket-tts-candle<br/>Candle Framework"]
    end
    
    subgraph "Execution_Environment"
        Browser["Web Browser Client"]
        WebAudio["Web Audio API Output"]
    end
    
    FlowLMModel -. "ports/converts" .-> WasmXN
    MimiModel -. "ports/converts" .-> WasmXN
    FlowLMModel -. "exports" .-> ONNX
    MimiModel -. "exports" .-> ONNX
    FlowLMModel -. "ports" .-> Candle
    MimiModel -. "ports" .-> Candle
    
    WasmXN --> Browser
    ONNX --> Browser
    Candle --> Browser
    Browser --> WebAudio
```

Sources: [README.md:1-37](), [rust/README.md:1-26]()

## Alternative Backend Implementations

### Hardware-Optimized Runtimes

Alternative backends bypass standard PyTorch CPU execution in favor of optimized native runtimes or hardware-specific primitives:

*   **`pocket-tts-mlx`**: Targets Apple Silicon (`M1`/`M2`/`M3`/`M4`), utilizing Apple's MLX framework and Metal shaders to accelerate tensor operations across unified memory.
*   **`pocket-tts` Rust Standalone Binary**: A native CLI port built on the `xn-ptts` execution engine, eliminating Python runtime dependencies [rust/README.md:1-7](). It supports native CPU inference, int8 quantization via `xn` weights, and thread-pool configuration via `RAYON_NUM_THREADS` [rust/README.md:18-26]().
*   **`pocket-tts-candle`**: Implements model forward passes using Hugging Face's Candle framework, supporting CPU, CUDA, and Metal backends with PyO3 bindings.

### Backend to Code Mapping

```mermaid
graph LR
    subgraph "Core_Python_Classes"
        FlowLM["FlowLMModel"]
        Mimi["MimiModel"]
    end
    
    subgraph "Alternative_Runtimes"
        MLX["pocket-tts-mlx<br/>Metal / Apple Silicon"]
        RustBin["pocket-tts (rust/)<br/>xn-ptts / Rayon CPU"]
        Candle["pocket-tts-candle<br/>Candle / CUDA-Metal"]
    end
    
    FlowLM -. "translated to MLX" .-> MLX
    Mimi -. "translated to MLX" .-> MLX
    
    FlowLM -. "ported to Rust" .-> RustBin
    Mimi -. "ported to Rust" .-> RustBin
    
    FlowLM -. "ported to Candle" .-> Candle
    Mimi -. "ported to Candle" .-> Candle
```

Sources: [README.md:1-37](), [rust/README.md:1-26]()

## Downstream Projects and Integrations

Ecosystem projects embed Pocket TTS into broader application contexts, ranging from home automation to game modifications and API servers.

### Integration Network

```mermaid
graph TB
    subgraph "Core_API_Interface"
        API["TTSModel.generate_audio()<br/>(pocket_tts/)"]
    end
    
    subgraph "Downstream_Services"
        Wyoming["pocket-tts-wyoming<br/>Home Assistant Integration"]
        OpenAI["pocket-tts-openai_streaming_server<br/>OpenAI-Compatible /v1/audio/speech"]
        ScreenReader["pocket-reader<br/>Browser Accessibility Extension"]
        Unity["pocket-tts-unity<br/>Unity Game Engine Wrapper"]
        Mod["Sonorus<br/>Hogwarts Legacy Voice Mod"]
    end
    
    API --> Wyoming
    API --> OpenAI
    API --> ScreenReader
    API --> Unity
    API --> Mod
```

### Project Overview

*   **`pocket-tts-wyoming`**: Dockerized packaging of Pocket TTS using the Wyoming protocol for integration with Home Assistant voice satellite pipelines.
*   **`pocket-tts-openai_streaming_server`**: An HTTP server exposing OpenAI-compatible endpoints (`/v1/audio/speech`), allowing drop-in replacement for OpenAI TTS generation workflows.
*   **`pocket-reader`**: A client-side browser extension utilizing WebAssembly/WASM ports for local screen-reading accessibility.
*   **`pocket-tts-unity`**: Unity 6 game engine bindings for in-engine dialogue and NPC speech generation.
*   **`Sonorus`**: A game mod for Hogwarts Legacy providing dynamic voice synthesis for named characters.

Sources: [README.md:1-37](), [rust/README.md:1-26]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/utils/debugging.py](pocket_tts/utils/debugging.py)
- [pocket_tts/utils/logging_utils.py](pocket_tts/utils/logging_utils.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



This page documents common issues encountered when using Pocket TTS and their solutions. It covers installation problems, model loading failures, voice cloning errors, generation issues, web server problems, and performance optimization.

For performance characteristics and benchmarks, see [Performance Characteristics](#10.1). For development setup issues, see [Project Setup](#8.1).

---

## Installation Issues

### Python Version Compatibility

**Problem**: Installation fails or runtime errors occur due to Python version mismatch.

**Solution**: Pocket TTS requires Python 3.10-3.14. Verify your Python version:

```bash
python --version
```

If using `uv`, it will automatically manage Python versions. If using `pip`, ensure you're using a compatible Python version.

**Common Error Messages**:
- `Requires Python >=3.10, <3.15`
- `SyntaxError` in type annotations (older Python versions)

Sources: [README.md:8-8]()

### PyTorch Version Issues

**Problem**: PyTorch version incompatibility causes import errors or runtime failures.

**Solution**: Pocket TTS requires PyTorch 2.5+. The CPU version is sufficient and recommended:

```bash
# If using pip
pip install torch>=2.5.0 --index-url https://download.pytorch.org/whl/cpu

# If using uv, dependencies are handled automatically
uv add pocket-tts
```

**Common Error Messages**:
- `ImportError: cannot import name 'StreamingTransformer'`
- `AttributeError: module 'torch' has no attribute...`

Sources: [README.md:8-8]()

### Package Installation Failures

**Problem**: Installation hangs or fails during dependency resolution.

**Solution**: 

| Installation Method | Command | Notes |
|-------------------|---------|-------|
| `uvx` (recommended) | `uvx pocket-tts generate` | Zero-install, isolated environment |
| `pip` | `pip install pocket-tts` | Traditional installation |
| `uv` | `uv add pocket-tts` | Fast dependency resolution |

If `pip` installation hangs, try:
```bash
pip install --no-cache-dir pocket-tts
```

Sources: [README.md:40-49]()

---

## Model Loading and Download Issues

### Download Failures from Hugging Face

**Problem**: Model or voice downloads fail with connection errors.

Title for the diagram: "Model Download and Loading Data Flow"
```mermaid
flowchart TD
    Start["TTSModel.load_model()"] --> Download["download_if_necessary()"]
    Download --> CheckURL{"URL type?"}
    
    CheckURL -->|"hf://"| HF["huggingface_hub.hf_hub_download()"]
    CheckURL -->|"http(s)://"| HTTP["urllib.request.urlretrieve()"]
    CheckURL -->|"path"| Local["os.path.exists()"]
    
    HF -->|"Fail"| HFError["HuggingFaceHubError"]
    HTTP -->|"Fail"| HTTPError["URLError / HTTPError"]
    Local -->|"Not found"| LocalError["FileNotFoundError"]
    
    HF -->|"Success"| Cache["Save to ~/.cache/pocket_tts"]
    HTTP -->|"Success"| Cache
    Local -->|"Exists"| Success["Return local path"]
    Cache --> Success
```

Sources: [pocket_tts/utils/utils.py:114-129]()

**Solutions**:

| Error Type | Cause | Solution |
|-----------|-------|----------|
| `HuggingFaceHubError` | Network timeout | Retry or check internet connection |
| `HuggingFaceHubError` | Model not found | Verify model variant name |
| `URLError` | Invalid URL | Check URL format and accessibility |
| `FileNotFoundError` | Local file missing | Verify file path exists |

### Cache Directory Issues

**Problem**: Permission errors or disk space issues with cache directory (`~/.cache/pocket_tts/`).

Title for the diagram: "Cache Directory Troubleshooting"
```mermaid
flowchart LR
    CacheOps["Cache Operations"] --> Perm["Permission denied"]
    CacheOps --> Space["Disk space full"]
    CacheOps --> Corrupt["Corrupted cache files"]
    
    Perm --> ChMod["chmod -R u+w ~/.cache/pocket_tts"]
    Space --> DiskClean["Free up disk space"]
    Corrupt --> Clean["rm -rf ~/.cache/pocket_tts"]
```

Sources: [pocket_tts/utils/utils.py:114-118](), [pocket_tts/models/tts_model.py:687-691]()

---

## Voice Cloning Issues

### Voice Cloning Access Denied

**Problem**: Voice cloning fails with permission error when using custom audio files.

Title for the diagram: "Voice Cloning Access Validation Architecture"
```mermaid
flowchart TD
    TryLoad["TTSModel.load_model()"] --> DownloadWeights["download_if_necessary(config.weights_path)"]
    DownloadWeights --> CheckAccess{"Download successful?"}
    
    CheckAccess -->|"Yes"| Success["has_voice_cloning = True"]
    CheckAccess -->|"No"| Fallback["Exception caught"]
    
    Fallback --> FallbackWeights["download_if_necessary(fallback_path)"]
    FallbackWeights --> SetFlag["has_voice_cloning = False"]
    
    CustomVoice["get_state_for_audio_prompt(custom_audio)"] --> CheckFlag{"has_voice_cloning?"}
    CheckFlag -->|"False"| RaiseError["ValueError: VOICE_CLONING_UNSUPPORTED"]
    CheckFlag -->|"True"| AllowPredefined["Allow voice cloning"]
```

Sources: [pocket_tts/models/tts_model.py:160-174](), [pocket_tts/models/tts_model.py:763-764]()

---

## Generation Issues

### Thread Safety Violations

**Problem**: Errors or corrupted output when using the same model instance across multiple threads. The `generate_audio()` and `generate_audio_stream()` methods are **NOT thread-safe**.

Title for the diagram: "Thread Safety Architecture and Queue Processing"
```mermaid
flowchart TB
    subgraph "Internal Threading (Safe)"
        GenThread["generation_thread\n_autoregressive_generation()"]
        DecThread["decoder_thread\n_decode_audio_worker()"]
        LatentsQueue["latents_queue.Queue"]
        ResultQueue["result_queue.Queue"]
        
        GenThread -->|"Put latent frames"| LatentsQueue
        LatentsQueue -->|"Get frames"| DecThread
        DecThread -->|"Put audio chunks"| ResultQueue
    end
    
    subgraph "External Threading (Unsafe)"
        Thread1["User Thread 1\ntts_model.generate_audio()"]
        Thread2["User Thread 2\ntts_model.generate_audio()"]
        SharedModel["Shared TTSModel instance"]
        SharedState["model_state dict\n(KV cache, offsets)"]
        
        Thread1 -.->|"Modifies"| SharedState
        Thread2 -.->|"Modifies"| SharedState
        Thread1 -.->|"Uses"| SharedModel
        Thread2 -.->|"Uses"| SharedModel
    end
```

Sources: [pocket_tts/models/tts_model.py:556-574](), [pocket_tts/models/tts_model.py:647-648]()

### End-of-Sequence (EOS) Detection Issues

**Problem**: Generated audio is too short, doesn't stop properly, or generates excessive silence.

Title for the diagram: "EOS and Max Token Generation Control Flow"
```mermaid
flowchart TD
    GenStep["_autoregressive_generation() loop"] --> GenLatent["_run_flow_lm_and_increment_step()"]
    GenLatent --> Output["next_latent, is_eos"]
    
    Output --> CheckEOS{"is_eos.item()?"}
    CheckEOS -->|"True (first time)"| SetEOSStep["eos_step = generation_step"]
    CheckEOS -->|"False"| PutLatent["latents_queue.put(next_latent)"]
    
    SetEOSStep --> CheckPastEOS{"generation_step >= eos_step + frames_after_eos?"}
    CheckPastEOS -->|"Yes"| Break["break loop"]
    CheckPastEOS -->|"No"| PutLatent
    
    Break --> PutNone["latents_queue.put(None)"]
```

Sources: [pocket_tts/models/tts_model.py:650-686](), [pocket_tts/models/tts_model.py:677-681]()

---

## Debugging Utilities

### Logging Mode

Pocket TTS provides a `LoggingMode` that utilizes `TorchDispatchMode` to check implementation differences and Aten function calls [pocket_tts/utils/debugging.py:19-26]().

```python
from pocket_tts.utils.debugging import LoggingMode

with LoggingMode():
    audio = tts_model.generate_audio(voice_state, "Debug text")
```

Sources: [pocket_tts/utils/debugging.py:19-35]()

### Context-Based Logging

The `enable_logging` utility allows developers to temporarily enable verbose logging for the `pocket_tts` library [pocket_tts/utils/logging_utils.py:12-42]().

```python
from pocket_tts.utils.logging_utils import enable_logging
import logging

with enable_logging("pocket_tts", logging.DEBUG) as logger:
    tts_model = TTSModel.load_model()
```

Sources: [pocket_tts/utils/logging_utils.py:10-42]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/README.md](training/README.md)
- [training/args.py](training/args.py)
- [training/distributed.py](training/distributed.py)
- [training/train.py](training/train.py)

</details>



The `training/` subproject provides an end-to-end training pipeline for Pocket TTS, following the CALM (Continuous Acoustic Language Modeling) architecture [training/README.md:1-5]. It enables training models from scratch, fine-tuning existing checkpoints, distilling teacher models, and running reinforcement learning from feedback (REFL) [training/README.md:3, training/args.py:85-107]. 

The training pipeline integrates data preparation manifests, distributed execution under PyTorch DDP, advanced optimizers like Muon, and evaluation suites tracking Word Error Rate (WER), speaker similarity, and UTMOS [training/train.py:24-41, training/args.py:56-82, training/README.md:50].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SpeechAudioAndTranscripts"] --> B["ForcedAlignmentAndManifests"]
    end
    subgraph "Code Entity Space"
        B --> C["DataArgs" --> "training/args.py"]
        C --> D["DataLoader" --> "training/dataloader/__init__.py"]
        D --> E["TrainableTTS" --> "training/modules/model.py"]
        E --> F["TrainArgs" --> "training/train.py"]
    end
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [training/README.md:1-125](), [training/args.py:16-47](), [training/train.py:28-56]()*

---

## 11.1 Training Loop and Configuration

The training orchestration is driven by `training/train.py`, which handles configuration validation, distributed process initialization, model instantiation, and the main training loop [training/train.py:80-173]. Configuration schemas are centralized in `training/args.py` via dataclasses such as `TrainArgs`, `DataArgs`, `FlowArgs`, `OptimArgs`, and `ReflArgs` [training/args.py:15-115]. 

Distributed training is managed via PyTorch `DistributedDataParallel` (DDP) or rank-aware gradient handling [training/train.py:26, 150-156]. Optimization leverages a hybrid strategy combining AdamW with the Muon optimizer (Newton-Schulz orthogonalized momentum) for 2D backbone weights [training/args.py:56-82]. Checkpointing and Exponential Moving Average (EMA) weights are handled natively to ensure stable training states [training/train.py:30, 135].

For details, see [Training Loop and Configuration](#11.1).

*Sources: [training/train.py:63-173](), [training/args.py:15-115]() *

---

## 11.2 Data Pipeline

The data preparation and ingestion layer converts raw audio transcripts into structured training inputs. Datasets are defined using JSONL manifests pointing to audio files, transcripts, and precomputed word boundaries [training/README.md:84-125]. To maximize throughput, the `DataLoader` and `SubprocessDataLoader` implement multi-process shard loading and bucketing strategies based on utterance lengths [training/train.py:31, training/args.py:34-45].

Additionally, the pipeline supports precomputing Mimi audio codec latents on first run to avoid runtime encoding bottlenecks, alongside automated scripts for text tokenization and forced alignment [training/args.py:42-45, training/README.md:98-128].

For details, see [Data Pipeline](#11.2).

*Sources: [training/train.py:31](), [training/args.py:16-46](), [training/README.md:84-129]()*

---

## 11.3 Model Builders and Distillation

Model construction is handled by `build_models` in `training/modules/builders.py`, instantiating the `TrainableTTS` architecture which combines the FlowLM transformer backbone with Mimi audio codec modules [training/train.py:42-43, 121]. This module supports building models from scratch or warm-starting from pretrained checkpoints [training/args.py:125-128].

Advanced training paradigms include classifier-free guidance (CFG) distillation, depth distillation to compress model layers, and REFL (Reward Fine-Learning) which rolls out predictions and optimizes rewards using perceptual metrics like UTMOS and text CTC scores [training/args.py:85-107].

For details, see [Model Builders and Distillation](#11.3).

*Sources: [training/train.py:42-44, 121](), [training/args.py:85-107]() *

---

## 11.4 Evaluation and Release Checks

To ensure quality control prior to releasing checkpoints, the `training/` pipeline features automated evaluation tools. These scripts evaluate validation datasets against metrics such as Word Error Rate (WER) using ASR models, speaker similarity via embedding comparisons, and subjective audio quality scoring via UTMOS [training/README.md:50]. 

The evaluation framework also includes checkpoint shrinking utilities to strip optimizer states for inference distribution, alongside regression test suites integrated into continuous integration workflows [training/README.md:50].

For details, see [Evaluation and Release Checks](#11.4).

*Sources: [training/README.md:50]*

---

```mermaid
graph TD
    subgraph "Execution Pipeline"
        G["Run dataclass" --> "training/train.py"] --> H["init_distributed" --> "training/distributed.py"]
        H --> I["build_models" --> "training/modules/builders.py"]
        I --> J["build_optimizer" --> "training/train_utils.py"]
        J --> K["DDP / Distributed" --> "training/train.py"]
        K --> L["EMA and Checkpointing" --> "training/checkpointing.py"]
    end
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
    style L fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [training/train.py:63-173](), [training/distributed.py:41-48](), [training/checkpointing.py:1-30]() *

---

# Page: Training Loop and Configuration

# Training Loop and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/args.py](training/args.py)
- [training/checkpointing.py](training/checkpointing.py)
- [training/configs/depth_distill.yaml](training/configs/depth_distill.yaml)
- [training/configs/finetune.yaml](training/configs/finetune.yaml)
- [training/configs/finetune_language.yaml](training/configs/finetune_language.yaml)
- [training/configs/scratch.yaml](training/configs/scratch.yaml)
- [training/distributed.py](training/distributed.py)
- [training/modules/muon.py](training/modules/muon.py)
- [training/scripts/precompute_latents.py](training/scripts/precompute_latents.py)
- [training/tests/test_config_invariants.py](training/tests/test_config_invariants.py)
- [training/tests/test_muon.py](training/tests/test_muon.py)
- [training/train.py](training/train.py)
- [training/train_utils.py](training/train_utils.py)

</details>



## Purpose and Scope

This document details the training loop orchestration, configuration schemas, YAML profiles, distributed execution primitives, checkpointing utilities, and optimization algorithms for the `training/` subproject in `pocket-tts`. The training architecture supports CALM-style training, depth distillation, fine-tuning, and multi-node gradient synchronization using PyTorch DDP and the custom `Muon` optimizer.

Sources: `[training/train.py:1-15]`, `[training/args.py:110-145]()`

---

## 1. Training Loop Orchestration (`training/train.py`)

The training orchestration is centered around the `Run` dataclass, which encapsulates all state required for executing training steps, and the `setup()` function, which resolves configurations, initializes distributed processes, builds models, compiles operators, and restores checkpoints.

### The `Run` Dataclass and Setup Lifecycle

Before the hot training loop executes, `setup(config_path)` performs validation checks on manifests, initializes the distributed process group via `init_distributed()`, instantiates the underlying `TrainableTTS` model and `MimiModel`, and sets up the optimizer and exponential moving average (EMA) tracker.

```mermaid
graph TD
    A["ConfigPath"] --> B["load_args(config_path)"]
    B --> C["init_distributed()"]
    C --> D["build_models(args)"]
    D --> E["build_optimizer(...)"]
    E --> F["EMA(model, decay)"]
    F --> G["latest_checkpoint(run_dir)"]
    G --> H["DDP / Compilation"]
    H --> I["Run Dataclass Instance"]

    subcode["Code Entities"]
    style subcode fill:none,stroke:none
    classDef code font-family:monospace;
    class B,C,D,E,F,G,H,I code
```
*Figure 1: Training Setup Lifecycle bridging configuration input to the `Run` execution state.*

Sources: `[training/train.py:63-78]`, `[training/train.py:80-173]()`

---

## 2. Configuration Schema & YAML Profiles (`training/args.py`)

Configuration management uses nested Python dataclasses coordinated by `TrainArgs`. YAML configuration files map directly to these dataclass structures, allowing fine-grained overrides for training from scratch, fine-tuning, or distillation.

### Dataclass Hierarchy

*   `TrainArgs`: Top-level configuration object containing data, flow objective, optimizer, reinforcement fine-tuning (REFL), and model metadata.
*   `DataArgs`: Governs utterance duration caps (`max_duration_sec`), voice prompt windows (`max_voice_prompt_sec`), loader subprocess counts, and precomputation flags.
*   `FlowArgs`: Specifies the flow-matching objective type (`lsd` or `flow_matching`) and associated kwargs.
*   `OptimArgs`: Controls learning rates, warmup steps, schedule types (`constant`, `cosine`), and optimizer selection (`muon` vs `adamw`).
*   `ReflArgs`: Configures reward fine-tuning options using UTMOS and CTC scorers.

```
+-------------------------------------------------------------+
|                        TrainArgs                            |
|  - model_config: str          - batch_size: int             |
|  - model_overrides: dict      - grad_accum_steps: int       |
|  - start_from_pretrained: bool- max_steps: int              |
|  - freeze_head: bool          - seed: int                   |
+-------+---------------+---------------+---------------+-----+
        |               |               |               |
        v               v               v               v
+---------------+ +-----------+ +---------------+ +-----------+
|   DataArgs    | | FlowArgs  | |   OptimArgs   | | ReflArgs  |
| - train_jsonl | | - type    | | - lr          | | - enabled |
| - valid_jsonl | | - kwargs  | | - muon_lr     | | - utmos_wt|
| - precompute  | |           | | - schedule    | | - ctc_wt  |
+---------------+ +-----------+ +---------------+ +-----------+
```

### Shipped YAML Configuration Profiles

Pocket TTS provides several pre-tested YAML profiles under `training/configs/`:

| Config File | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `scratch.yaml` | Train an LSD model from scratch | `start_from_pretrained: false`, `lr: 2e-4`, `max_steps: 400000`, effective batch $\ge 64$ `[training/configs/scratch.yaml:1-50]()` |
| `finetune.yaml` | Fine-tune released model on new data | `start_from_pretrained: true`, `lr: 2e-5`, `muon_lr: 5e-4` `[training/configs/finetune.yaml:1-38]()` |
| `finetune_language.yaml` | Adapt model to a new language tokenizer | `reset_text_embedding: true`, `lr: 2e-4`, `max_steps: 250000` `[training/configs/finetune_language.yaml:1-43]()` |
| `depth_distill.yaml` | Distill 24-layer teacher into 6-layer student | `distill_teacher_weights`, `distill_cfg_coef: 2.0`, `lr: 4e-4` `[training/configs/depth_distill.yaml:1-43]()` |

Sources: `[training/args.py:15-145]`, `[training/configs/scratch.yaml:1-51]`, `[training/configs/finetune.yaml:1-39]`, `[training/configs/depth_distill.yaml:1-43]()`

---

## 3. Distributed Training Setup (`training/distributed.py`)

Multi-GPU training relies on PyTorch's `torch.distributed` and NCCL backends. The module `training/distributed.py` provides helpers for process initialization, rank querying, gradient averaging, and clean exits.

```mermaid
graph TD
    A["is_torchrun()"] -->|"True"| B["init_process_group(backend=nccl)"]
    A -->|"False"| C["Fallback to CUDA/CPU single-device"]
    B --> D["set_device(local_rank)"]
    D --> E["average_grads(params)"]
    E --> F["avg_across_ranks(value)"]
    F --> G["exit_training()"]

    subcode["Code Entities"]
    style subcode fill:none,stroke:none
    classDef code font-family:monospace;
    class A,B,C,D,E,F,G code
```
*Figure 2: Distributed Synchronization mapping process topology to PyTorch distributed primitives.*

### Key Distributed Functions
*   `init_distributed()`: Validates CUDA availability via `_require_cuda()`, inspects `LOCAL_RANK` environment variables, and initializes the NCCL process group [training/distributed.py:41-49]().
*   `average_grads(params)`: Computes the mean of gradients across all ranks via a single flattened `all_reduce` operation [training/distributed.py:59-67]().
*   `exit_training()`: Terminates background loader subprocesses and cleanly shuts down logging and distributed contexts [training/distributed.py:69-82]().

Sources: `[training/distributed.py:1-82]()`

---

## 4. Checkpointing and Exponential Moving Average (`training/checkpointing.py`)

State persistence is handled via checkpointing utilities that save optimizer states, model weights, step counters, and EMA parameters. 

*   `EMA`: Maintains an exponential moving average of model weights during training (`decay` typically set to `0.999` or `0.9999`) to stabilize generation quality.
*   `latest_checkpoint()`: Scans the `run_dir` for existing checkpoint files (`checkpoint_*.pt`) to enable fault-tolerant resumption [training/train.py:30]()`.

Sources: `[training/train.py:30]`, `[training/configs/scratch.yaml:45]()`

---

## 5. The Muon Optimizer (`training/modules/muon.py`)

Pocket TTS employs the `Muon` optimizer (`MuonWithAuxAdam`), which applies Newton-Schulz orthogonalized momentum to 2D hidden backbone weights while falling back to standard AdamW for embeddings, normalization gains, heads, and 1D parameters.

```
+-------------------------------------------------------------+
|                     MuonWithAuxAdam                         |
+-----------------------------+-------------------------------+
                              |
        +---------------------+---------------------+
        v                                           v
+-------------------------------+           +-------------------------------+
|         Muon Group            |           |         AdamW Group           |
| - use_muon: true              |           | - use_muon: false             |
| - Nesterov lookahead momentum |           | - standard AdamW update       |
| - Polar Express orthogonalization |       | - Embeddings, 1D params       |
+-------------------------------+           +-------------------------------+
```

### Polar Express Orthogonalization
To project weight updates onto the manifold of orthogonal matrices without expensive SVD operations, `polar_express` applies a composition of degree-5 polynomial iterations evaluated in `bfloat16`:

$$X \leftarrow aX + bX^3 + cX^5$$

```python
def polar_express(G: torch.Tensor, steps: int = 6) -> torch.Tensor: ...
```

*   **Fused Weights**: Supports split sizes for grouped query-key-value (GQA) projections, ensuring each logical block is orthogonalized independently [training/modules/muon.py:11-13, 123-130]()`.
*   **Rank Sharding**: Under DDP, orthogonalization computations are sharded across ranks followed by an `all_gather` operation to ensure synchronized weight updates [training/modules/muon.py:155-159]()`.

Sources: `[training/modules/muon.py:1-245]`, `[training/tests/test_muon.py:1-62]()`

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/config/english_2026-04_24l.yaml](pocket_tts/config/english_2026-04_24l.yaml)
- [pocket_tts/config/english_2026-09.yaml](pocket_tts/config/english_2026-09.yaml)
- [pocket_tts/config/english_2026-09_24l.yaml](pocket_tts/config/english_2026-09_24l.yaml)
- [training/dataloader/__init__.py](training/dataloader/__init__.py)
- [training/dataloader/audio.py](training/dataloader/audio.py)
- [training/dataloader/encode.py](training/dataloader/encode.py)
- [training/dataloader/loader.py](training/dataloader/loader.py)
- [training/dataloader/manifest.py](training/dataloader/manifest.py)
- [training/dataloader/subproc.py](training/dataloader/subproc.py)
- [training/dataloader/types.py](training/dataloader/types.py)
- [training/scripts/align_data.py](training/scripts/align_data.py)
- [training/scripts/prepare_data.py](training/scripts/prepare_data.py)
- [training/scripts/train_tokenizer.py](training/scripts/train_tokenizer.py)
- [training/tests/test_dataloader.py](training/tests/test_dataloader.py)
- [training/tests/test_loader_signals.py](training/tests/test_loader_signals.py)

</details>



The data pipeline in the `pocket-tts` training subproject handles reading large-scale audio manifests, performing memory-efficient streaming access, generating word-level forced alignments, tokenizing transcripts, and feeding batched audio and text samples into the training loop. This document outlines the architecture, classes, and scripts that power the data ingestion and preprocessing workflows.

---

## 1. JSONL Manifests and Lazy Indexing

Manifests are stored in JSONL format where each line represents a single utterance with attributes like file path, duration, transcript, and optional word alignments. To prevent large manifests (tens of gigabytes) from consuming excessive memory in every loader subprocess, `pocket-tts` uses a lazy indexing mechanism via `LazyEntries` [training/dataloader/manifest.py:12-19]().

The `LazyEntries` class builds a binary index (`.idx`) consisting of line-start byte offsets cached alongside the manifest [training/dataloader/manifest.py:32-47](). When accessed, lines remain on disk and are streamed through the OS page cache [training/dataloader/manifest.py:16-18](). Ranks and subprocesses shard the dataset by slicing the index array [training/dataloader/manifest.py:52-53]().

```mermaid
graph TD
    JSONL["Manifest JSONL File"] --> Indexer["LazyEntries._ensure_index()"]
    Indexer --> Cache[".idx Offset File"]
    Cache --> Stride["LazyEntries._load()"]
    Stride --> RankSlice["Rank-Based Slicing (rank :: world_size)"]
    RankSlice --> DiskRead["File Seek and Read (LazyEntries.__getitem__)"]

    subsch CodeSpace ["Code Entity Space"]
        Indexer
        Cache
        Stride
        RankSlice
        DiskRead
    end

    style CodeSpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Manifest indexing and rank striding pipeline.*

Sources: `training/dataloader/manifest.py:12-76`

---

## 2. Forced Alignment and Data Preparation

Before training, utterances must include word-level timestamps so the dataloader can split an audio file into a voice conditioning prompt and a target utterance [training/scripts/align_data.py:1-10](). 

The alignment script uses a HuggingFace `Wav2Vec2ForCTC` model to compute emission log-probabilities and performs batched Viterbi CTC decoding across utterance spans via `batched_word_spans` [training/scripts/align_data.py:61-124](). The dataset preparation script (`prepare_data.py`) coordinates downloading audio subsets (such as HiFiTTS-2) and attaching published or locally computed alignments [training/scripts/prepare_data.py:1-180]().

```mermaid
graph TD
    RawData["Raw Audio Dataset"] --> PrepScript["training.scripts.prepare_data"]
    PrepScript --> ManifestRaw["Raw Manifest JSONL"]
    ManifestRaw --> AlignScript["training.scripts.align_data"]
    AlignScript --> CTCModel["Wav2Vec2ForCTC Forward Pass"]
    CTCModel --> Viterbi["batched_word_spans() Viterbi Trellis"]
    Viterbi --> AlignedManifest["Aligned Manifest with 'words' field"]

    subsch CodeSpace ["Code Entity Space"]
        PrepScript
        ManifestRaw
        AlignScript
        CTCModel
        Viterbi
        AlignedManifest
    end

    style CodeSpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Forced alignment and manifest generation pipeline.*

Sources: `training/scripts/align_data.py:61-124`, `training/scripts/prepare_data.py:1-180`

---

## 3. Core DataLoader Implementation

The primary data ingestion logic resides in `DataLoader` [training/dataloader/loader.py:61-167](). Each sample combines:
1. An utterance cropped to `max_duration_sec` [training/dataloader/loader.py:73]().
2. Its corresponding tokenized transcript [training/dataloader/loader.py:121-127]().
3. A voice prompt extracted from a random window elsewhere in the same file [training/dataloader/loader.py:3-6]().

Manifest entries lacking word alignments trigger an `UnalignedEntry` exception to prevent the model from learning to copy prompts directly [training/dataloader/loader.py:57-59, 151-155](). Transcript tokenization supports final punctuation dropout (`final_punct_dropout`) to ensure unpunctuated inputs remain in distribution [training/dataloader/loader.py:121-127]().

```mermaid
graph TD
    LoaderInit["DataLoader.__init__()"] --> LoadEntries["load_entries()"]
    LoadEntries --> SampleIter["Utterance Iteration"]
    SampleIter --> ChooseCut["DataLoader._choose_cut()"]
    ChooseCut --> CapPrompt["DataLoader._cap_prompt()"]
    SampleIter --> Tokenize["DataLoader._tokens()"]
    CapPrompt --> BatchConstruct["Batch Assembly"]
    Tokenize --> BatchConstruct

    subsch CodeSpace ["Code Entity Space"]
        LoaderInit
        LoadEntries
        SampleIter
        ChooseCut
        CapPrompt
        Tokenize
        BatchConstruct
    end

    style CodeSpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: DataLoader sample generation and batch construction flow.*

Sources: `training/dataloader/loader.py:61-167`

---

## 4. Subprocess Loading and Multiprocessing

To prevent IO and decoding bottlenecks during training, `SubprocessDataLoader` spawns multiple worker processes using PyTorch's `spawn` multiprocessing context [training/dataloader/subproc.py:50-98]().

Each subprocess instantiates a `DataLoader` feeding batches into a shared multiprocessing queue [training/dataloader/subproc.py:38-48](). Worker processes explicitly ignore termination signals (`SIGTERM`, `SIGUSR1`) via `_ignore_stop_signals()` to ensure the trainer can gracefully checkpoint before exit [training/dataloader/subproc.py:26-36]().

Sources: `training/dataloader/subproc.py:1-129`, `training/tests/test_loader_signals.py:1-36`

---

## 5. Tokenizer Training

Language-specific tokenizers are trained using SentencePiece via `training/scripts/train_tokenizer.py` [training/scripts/train_tokenizer.py:1-91](). The script enforces a unigram vocabulary model (defaulting to 4,000 bins to match model configuration specifications) with identity normalization and byte fallback enabled [training/scripts/train_tokenizer.py:55-91](). The resulting `.model` and `.json` files are referenced directly in model YAML configurations under `flow_lm.lookup_table.tokenizer_path` [pocket_tts/config/english_2026-04_24l.yaml:26]().

Sources: `training/scripts/train_tokenizer.py:1-91`, `pocket_tts/config/english_2026-04_24l.yaml:22-26`

---

## 6. Latent Precomputation and Batch Encoding

The `encode_batch` function converts raw audio waveforms into discrete latent representations using the `MimiModel` codec [training/dataloader/encode.py:20-45](). It supports direct waveform encoding or reading precomputed tail and prompt latents when precomputed features are available in the dataset [training/dataloader/encode.py:21-45]().

Sources: `training/dataloader/encode.py:1-46`

---

# Page: Model Builders and Distillation

# Model Builders and Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/dataloader/teacher_cache.py](training/dataloader/teacher_cache.py)
- [training/modules/builders.py](training/modules/builders.py)
- [training/modules/model.py](training/modules/model.py)
- [training/modules/utils.py](training/modules/utils.py)
- [training/refl.py](training/refl.py)
- [training/scripts/build_teacher_cache.py](training/scripts/build_teacher_cache.py)
- [training/tests/test_smoke.py](training/tests/test_smoke.py)

</details>



### Purpose and Scope
This page documents the internal architecture and training orchestration modules of the `pocket-tts` training pipeline (`training/modules/`). It covers the `TrainableTTS` wrapper [training/modules/model.py:29](), model builders and configuration loaders [training/modules/builders.py:31](), sequence conditioning [training/modules/conditioner.py](), samplers [training/modules/samplers.py](), teacher caching for offline distillation [training/dataloader/teacher_cache.py](), classifier-free guidance (CFG) and depth distillation mechanisms, and Reinforcement Fine-Tuning with Rewards (REFL) [training/refl.py:1]().

---

## 1. TrainableTTS Module and Architecture
The `TrainableTTS` class serves as the core training wrapper around the inference-optimized `FlowLMModel` [training/modules/model.py:29](). It unifies the causal transformer backbone, conditioning modules, and flow/EOS samplers into a single PyTorch module capable of both standard training and distillation [training/modules/model.py:36]().

### Sequence Layout
During training, the sequence layout matches inference exactly [training/modules/model.py:7]:
```
[bos_before_voice, voice latents @ speaker_proj, text embeddings, audio...]
```
The audio stream is teacher-forced through `input_linear` (with a BOS latent first) [training/modules/model.py:9]. CFG dropout randomly removes text and/or voice segments during training [training/modules/model.py:10].

### Key Methods and Forward Pass
- `__init__(flow_lm, flow, args)`: Initializes the wrapper, registers the flow model, flow objectives, and training arguments, and stamps absolute names for streaming state tracking [training/modules/model.py:36]().
- `backbone_z(...)`: Executes teacher-forced backbone passes to produce contextual representations `z[:, t]` that condition the heads for frame `t` [training/modules/model.py:57]().
- `forward(...)`: Computes either distillation losses (MSE against teacher outputs), standard flow matching / LSD losses, or EOS termination cross-entropy losses [training/modules/model.py:85]().

```mermaid
graph TD
    sub5["Natural Language Space: Trainable Model Forward Pass"]
    subgraph "Code Entity Space"
        A["TrainableTTS.forward"] --> B["FlowLMModel.backbone_z"]
        B --> C{"Distillation Mode?"}
        C -- "Yes (CFG/Depth)" --> D["MSE Loss vs teacher_z"]
        C -- "No" --> E["Flow Loss (samplers.py) + EOS Loss"]
        E --> F["Combined Loss Tensor"]
    end
```
*Sources: [training/modules/model.py:29-152]()*

---

## 2. Model Builders and Configuration (`training/modules/builders.py`)
Model assembly is handled by modular builder functions that parse configuration overrides and instantiate the trainable models, frozen Mimi codecs, and distillation teachers [training/modules/builders.py:1]().

### Configuration Overloading (`load_model_config`)
`load_model_config()` permits a single released architecture configuration to serve as the baseline for various depths and variants (e.g., scaling a 6-layer config to a 24-layer teacher by modifying dotted-path parameters) [training/modules/builders.py:31]().

### Distillation Attachment (`attach_distillation`)
`attach_distillation()` configures a `TrainableTTS` instance with a frozen teacher model [training/modules/builders.py:54](). 
- **Depth Distillation**: Loads a separately trained (typically deeper) teacher via `distill_teacher_config`, seeds the student's backbone using `shrink()` and `shrink_width()`, and freezes teacher parameters while keeping student weights trainable [training/modules/builders.py:72]().
- **CFG Distillation**: Creates a deepcopy of the student model to act as a frozen guidance teacher (`distill_teacher`), freezing flow heads and objectives [training/modules/builders.py:105]().

```mermaid
graph TD
    sub5["Natural Language Space: Model Builder Pipeline"]
    subgraph "Code Entity Space"
        A["load_args(config)"] --> B["load_model_config(path, overrides)"]
        B --> C["build_models(args)"]
        C --> D["TrainableTTS"]
        C --> E["MimiModel"]
        C --> F["attach_distillation(model, flow_lm, args)"]
        F --> G["distill_teacher (Frozen FlowLMModel)"]
    end
```
*Sources: [training/modules/builders.py:31-146]()*

---

## 3. Teacher Caching System (`training/dataloader/teacher_cache.py`)
To accelerate distillation training by avoiding online inference of the teacher model during gradient updates, pocket-tts provides a teacher caching mechanism [training/dataloader/teacher_cache.py:1].

### Script and Storage (`build_teacher_cache.py`)
`training/scripts/build_teacher_cache.py` runs the distillation teacher once over the training manifest, caching precomputed guided targets `z` alongside raw codec latents, text tokens, and voice prompts into `.pt` shard files [training/scripts/build_teacher_cache.py:1].

### Data Loading Helpers
- `collate(rows, device)`: Pads batched rows such that length `T = longest row + 1`, ensuring the stop position is included in the loss [training/dataloader/teacher_cache.py:34]().
- `teacher_rows(...)`: Converts loader batches into unpadded CPU rows containing computed teacher targets `z` [training/dataloader/teacher_cache.py:53]().
- `cached_batches(...)`: Yields consecutive precomputed batches per rank for multi-GPU training passes [training/dataloader/teacher_cache.py:80]().

*Sources: [training/dataloader/teacher_cache.py:1-105](), [training/scripts/build_teacher_cache.py:1-125]()*

---

## 4. CFG and Depth Distillation Mechanics
Distillation in pocket-tts transfers capabilities from larger or unguided models to streamlined student models.

1. **Backbone Regression**: The student backbone regresses directly onto the teacher's guidance-combined output `z_t` using Mean Squared Error (MSE) over valid shifted masks [training/modules/model.py:112]().
2. **Head Freezing**: During distillation, the flow regression heads and EOS termination heads (`flow_net`, `out_eos`) remain frozen, ensuring single-pass generation calibrations stay intact [training/modules/builders.py:116]().
3. **Width and Depth Shrinking**: `shrink()` and `shrink_width()` extract strongest channels, heads, and FFN units from a teacher checkpoint to initialize narrower or shallower student configurations [training/modules/builders.py:89]().

*Sources: [training/modules/model.py:111-123](), [training/modules/builders.py:54-130]()*

---

## 5. REFL Reward Fine-Tuning (`training/refl.py`)
Reward Fine-Tuning (ReFL / DRaFT style) enables reinforcement of alignment and audio quality via differentiable rewards propagated through the sampler head and the Mimi decoder [training/refl.py:1].

### Scorer Architecture (`Rewards`)
The `Rewards` class encapsulates frozen evaluation networks [training/refl.py:36]():
- **UTMOS**: A neural MOS prediction network (`UTMOSScoreTorch`) evaluating perceptual speech quality [training/refl.py:43]().
- **CTC ASR**: A character-level Wav2Vec2 CTC model (`Wav2Vec2ForCTC`) scoring the log-likelihood of generated audio against target text [training/refl.py:42]().

### Loss Computation (`refl_loss`)
1. **Rollout Generation**: The model performs an ungradrolled generation step to produce target latent sequences from voice prompts and text tokens [training/refl.py:125]().
2. **Differentiable Sampling**: The sampler head is reapplied on the rollout's noise, making its output differentiable [training/refl.py:1]().
3. **Mimi Decoding & Scoring**: The frozen Mimi decoder converts latents into audio waveforms, which are resampled and scored via UTMOS and CTC loss [training/refl.py:50]().

```mermaid
graph TD
    sub5["Natural Language Space: REFL Reward Fine-Tuning Pipeline"]
    subgraph "Code Entity Space"
        A["model.generate(...)"] --> B["Rollout Latents & Noise"]
        B --> C["model.flow.decode(...)"]
        C --> D["Rewards.mimi Decoder"]
        D --> E["torchaudio.functional.resample"]
        E --> F["UTMOSScoreTorch & Wav2Vec2ForCTC"]
        F --> G["refl_loss (...)"]
    end
```
*Sources: [training/refl.py:36-154]()*

---

# Page: Evaluation and Release Checks

# Evaluation and Release Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/eval/librispeech.py](training/eval/librispeech.py)
- [training/eval/release_checks.py](training/eval/release_checks.py)
- [training/scripts/shrink_checkpoint.py](training/scripts/shrink_checkpoint.py)
- [training/tests/test_eval_naming.py](training/tests/test_eval_naming.py)
- [training/tests/test_prepare_data.py](training/tests/test_prepare_data.py)
- [training/tests/test_release_checks.py](training/tests/test_release_checks.py)

</details>



This page documents the evaluation, release validation, and checkpoint manipulation framework for the `pocket-tts` training pipeline [training/eval/librispeech.py:1](). The validation suite ensures objective regression tracking via LibriSpeech benchmark suites [training/eval/librispeech.py:1-12](), guards against fine-grained audio artifact failures through automated release checks [training/eval/release_checks.py:1-16](), and facilitates student model initialization via structural checkpoint shrinking [training/scripts/shrink_checkpoint.py:1-23]().

---

## 1. LibriSpeech Evaluation Protocol

The LibriSpeech cross-sentence evaluation protocol measures word error rate (WER), speaker similarity, and subjective quality (UTMOS) following the F5-TTS validation standard [training/eval/librispeech.py:1-10](). 

### Cross-Sentence Evaluation Workflow
The evaluation iterates over a test manifest list (`.lst`) containing tuples of `(id0, dur0, txt0, id1, dur1, txt1)` [training/eval/librispeech.py:3-4](). For each item, the model clones the voice from utterance `id0`, synthesizes text `txt1`, and scores the output against the ground truth reference audio `id1` [training/eval/librispeech.py:3-8]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Voice Prompt Utterance (id0)"]
        B["Target Synthesis Text (txt1)"]
        C["Ground Truth Reference (id1)"]
    end

    subgraph "Code Entity Space"
        D["read_lst(path, root, limit)"] --> E["MimiModel prompt encoding"]
        B --> F["TrainableTTS generate()"]
        E --> F
        F --> G["build_transcriber() ASR scoring"]
        C --> H["WavLM Speaker Similarity"]
        F --> I["UTMOS Quality Scoring"]
    end

    A --> D
    G --> J["EvalResults corpus metrics"]
    H --> J
    I --> J

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: LibriSpeech evaluation data flow mapping natural inputs to `training/eval/librispeech.py` functions.*

Sources: [training/eval/librispeech.py:1-55]()

### Metrics and Implementation Details
The evaluation suite computes three primary metrics:
1. **Word Error Rate (WER)**: Transcribes generated audio using either `ibm-granite/granite-speech-4.1-2b` or Whisper models [training/eval/librispeech.py:46,139-186](), normalized via whisper normalizers, and computes corpus-level WER using `jiwer` [training/eval/librispeech.py:5-6]().
2. **Speaker Similarity**: Calculates the cosine distance between embedding vectors extracted from the generated audio and the real reference utterance `id1` via WavLM x-vectors [training/eval/librispeech.py:6-8]().
3. **UTMOS Quality**: Evaluates subjective voice quality using the `utmos_pytorch` package when available [training/eval/librispeech.py:8-9]().

Workloads are sharded across all visible CUDA devices using process pool execution [training/eval/librispeech.py:11-12,26]() to accelerate the 1,127-item test-clean evaluation protocol [training/eval/librispeech.py:12]().

### Result Directory Naming Convention
To prevent evaluation overwrites, `eval_dir_name()` constructs a unique directory name incorporating every hyperparameter or flag that alters inference outputs [training/eval/librispeech.py:73-99]() (such as temperature, CFG scale, EMA weights, prompt overrides, and random seeds [training/eval/librispeech.py:79-98]()). Test validation suites confirm that naming changes correctly under parameter alterations and preserves short-prefix separation for globbing [training/tests/test_eval_naming.py:1-80]().

Sources: [training/eval/librispeech.py:57-99](), [training/tests/test_eval_naming.py:1-80]()

---

## 2. Release Checks Framework

Corpus evaluation metrics like LibriSpeech WER can conceal pathological local defects. The release checks framework (`training/eval/release_checks.py`) invokes the public `TTSModel` API against targeted failure prompts to detect specific generative artifacts [training/eval/release_checks.py:1-16]().

### Evaluated Artifact Categories
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Ending Repeats & Loops"]
        B["Word Stutters"]
        C["Digit Expansion Failures"]
        D["Audio Pop Bursts & Pacing"]
    end

    subgraph "Code Entity Space"
        E["repeats_ending(text, transcript)"]
        F["stutters(text, transcript)"]
        G["extra_digit(text, transcript)"]
        H["has_burst(wav, sample_rate) & pacing()"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Mapping generative failure modes to detection functions in `training/eval/release_checks.py`.*

Sources: [training/eval/release_checks.py:1-16](), [training/tests/test_release_checks.py:1-71]()

- **End Repeats**: Detects trailing loops where the model repeats sentence endings (e.g., `"... an hour an hour"`) using `repeats_ending()` [training/eval/release_checks.py:7-8,111-119]() and differential ratio matching [training/eval/release_checks.py:104-108]().
- **Stutters**: Identifies adjacent repeated word groups absent in the source text via `stutters()` [training/eval/release_checks.py:9,131-134]() and `_adjacent_repeats()` [training/eval/release_checks.py:121-128]().
- **Digit Errors**: Flags numbers expanded into excessive digit utterances (e.g., `"288"` read as `"two eight eight eight"`) using `extra_digit()` [training/eval/release_checks.py:10,137-150]().
- **Bursts and Pacing**: Analyzes onset energy spikes in the first 50 ms followed by sudden silence using `has_burst()` [training/eval/release_checks.py:12,153-158]() and evaluates articulation rate and inner pause durations via `pacing()` [training/eval/release_checks.py:13,161]().

Unit tests in `training/tests/test_release_checks.py` verify that each detector flags specific errors while passing clean outputs [training/tests/test_release_checks.py:1-71]().

Sources: [training/eval/release_checks.py:1-161](), [training/tests/test_release_checks.py:1-71]()

---

## 3. Checkpoint Shrinking and Adaptation

To initialize depth-distillation student models or generate lightweight standalone checkpoints, `training/scripts/shrink_checkpoint.py` reduces the layer depth and hidden dimensions of pre-trained models [training/scripts/shrink_checkpoint.py:1-23]().

### Depth Reduction Strategy
Depth reduction extracts a subset of layers from a teacher checkpoint to form a shallow student model [training/scripts/shrink_checkpoint.py:1-7](). The `select_layers()` function implements a top-heavy end-selection strategy [training/scripts/shrink_checkpoint.py:36-47]():
```python
def select_layers(n_teacher: int, n_student: int) -> list[int]:
    head = (n_student + 1) // 2
    tail = n_student - head
    return list(range(head)) + list(range(n_teacher - tail, n_teacher))
```
*Code snippet: Layer selection logic for checkpoint shrinking [training/scripts/shrink_checkpoint.py:36-47]().*

Empirical ablations demonstrate that initializing student models with the teacher's bottom and top layers reaches parity significantly faster than bottom-only or random initializations [training/scripts/shrink_checkpoint.py:39-43]().

### Width Reduction and Dimensionality Slicing
Width reduction adjusts the hidden dimension (`d_model`), attention query/KV heads (`narrow_attention()`), and feed-forward network dimensions [training/scripts/shrink_checkpoint.py:11-22,77-106](). Channels are pruned based on LayerNorm weight magnitude accumulated across backbone blocks via `slice_channels()` [training/scripts/shrink_checkpoint.py:143-150]().

Sources: [training/scripts/shrink_checkpoint.py:1-152]()

---

## 4. Training and Evaluation Test Suite

The training subproject contains automated tests validating evaluation bookkeeping, detector accuracy, and data preparation pipelines [training/tests/test_eval_naming.py:1](), [training/tests/test_release_checks.py:1](), [training/tests/test_prepare_data.py:1]().

| Test Suite File | Core Responsibility | Key Assertions |
| :--- | :--- | :--- |
| `training/tests/test_eval_naming.py` | Validates `eval_dir_name()` uniqueness [training/tests/test_eval_naming.py:1-3](). | Prevents collisions across seeds, steps, ASR models, and prompt roots [training/tests/test_eval_naming.py:37-72](). |
| `training/tests/test_release_checks.py` | Tests release artifact detectors [training/tests/test_release_checks.py:1-3](). | Confirms correct detection of end loops, stutters, extra digits, and burst artifacts [training/tests/test_release_checks.py:19-63](). |
| `training/tests/test_prepare_data.py` | Validates dataset manifest preparation [training/tests/test_prepare_data.py:1-3](). | Ensures chapter audio files remain whole and utterance alignments join correctly by ID [training/tests/test_prepare_data.py:21-144](). |

Sources: [training/tests/test_eval_naming.py:1-80](), [training/tests/test_release_checks.py:1-71](), [training/tests/test_prepare_data.py:1-144]()

---

# Page: Rust Standalone Binary

# Rust Standalone Binary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rust-release.yml](.github/workflows/rust-release.yml)
- [rust/.cargo/config.toml](rust/.cargo/config.toml)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/README.md](rust/README.md)
- [rust/build.rs](rust/build.rs)
- [rust/src/audio.rs](rust/src/audio.rs)

</details>



The `rust/` directory provides a standalone Rust implementation of the Pocket TTS command-line interface and server [rust/README.md:1-7](). Designed to operate entirely independently of a Python runtime, this binary bundles model configurations and web assets directly into the executable at compile time [rust/build.rs:1-2](), providing lightweight, CPU-optimized text-to-speech generation with high performance.

This parent page outlines the core structure of the standalone binary, its build and release workflow, and how it maps to internal Rust modules. For granular technical details, refer to the child pages:
- [Rust CLI and Server](#12.1) — Command parsing (`generate`, `serve`, `export-voice`), HTTP endpoints, and logging.
- [Rust Model and Text Internals](#12.2) — Model inference, weight loading, tokenization, and text chunking parity.

---

## Build Requirements and Compilation

Building the `pocket-tts` binary from source requires a standard Rust toolchain (edition 2024), along with `CMake` and a C++ compiler to support the SentencePiece tokenizer dependency [rust/Cargo.toml:1-5](), [rust/README.md:14-15](). For x86_64 architectures, builds target the `x86-64-v3` instruction set baseline (AVX2 and FMA) to optimize matrix multiplication performance [rust/.cargo/config.toml:1-4](). On macOS, the optional `accelerate` feature can be enabled to leverage Apple's Accelerate framework [rust/Cargo.toml:17-18]().

```mermaid
graph TD
    A[SourceFiles] -->|CargoBuild| B[TargetArchitecture]
    B --> C["x86_64-unknown-linux-gnu"]
    B --> D["aarch64-unknown-linux-gnu"]
    B --> E["aarch64-apple-darwin"]
    B --> F["x86_64-apple-darwin"]
    B --> G["x86_64-pc-windows-msvc"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Cross-compilation targets managed by the release workflow.*

Sources: `rust/Cargo.toml:1-54`, `rust/README.md:1-16`, `rust/.cargo/config.toml:1-5`, `.github/workflows/rust-release.yml:24-54`

---

## Embedded Assets and Build Script

To ensure the standalone binary does not depend on an external Python environment or file tree at runtime, the build script [`rust/build.rs`]() scans the Python package's configuration YAML files and web interface HTML templates, embedding them directly into the compiled binary via `include_str!` macros [rust/build.rs:1-46]().

```mermaid
graph TD
    sub-graph-config["Configuration & Assets"]
    YAML["pocket_tts/config/*.yaml"] -->|ReadDir| BuildRS["rust/build.rs"]
    HTML["pocket_tts/static/index.html"] -->|IncludeStr| BuildRS
    BuildRS -->|Generate| Embedded["OUT_DIR/embedded.rs"]
    Embedded -->|CompileInto| Binary["target/release/pocket-tts"]

    style YAML fill:none,stroke:#000,stroke-width:2px
    style HTML fill:none,stroke:#000,stroke-width:2px
    style BuildRS fill:none,stroke:#000,stroke-width:2px
    style Embedded fill:none,stroke:#000,stroke-width:2px
    style Binary fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Asset embedding pipeline mapping package files to code entities.*

Sources: `rust/build.rs:1-46`

---

## Architecture and Module Mapping

The Rust port mirrors the functionality of the Python package by dividing responsibilities across modular components. Audio decoding, streaming WAV writing, configuration management, and HTTP routing are isolated into dedicated files.

```mermaid
graph TD
    CLI["CLIEntrypoint: src/main.rs"] -->|ParseCommands| Commands["Commands: generate, serve, export-voice"]
    Commands -->|Execute| Server["HttpServer: src/server.rs"]
    Commands -->|Inference| Model["ModelInference: src/model.rs"]
    Model -->|DecodeAudio| Audio["AudioHandling: src/audio.rs"]
    BuildScript["BuildScript: src/build.rs"] -->|EmbedsConfigs| Model

    style CLI fill:none,stroke:#000,stroke-width:2px
    style Commands fill:none,stroke:#000,stroke-width:2px
    style Server fill:none,stroke:#000,stroke-width:2px
    style Model fill:none,stroke:#000,stroke-width:2px
    style Audio fill:none,stroke:#000,stroke-width:2px
    style BuildScript fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: System architecture mapping high-level tasks to Rust source modules.*

Sources: `rust/src/audio.rs:1-78`, `rust/build.rs:1-46`

---

## Key Differences from the Python CLI

While the Rust binary aims for complete functional parity with the Python version, several implementation differences exist:
- **Device Support:** The Rust binary executes purely on the CPU (`--device cpu`), utilizing `xn`'s optimized int8 tensor weights when `--quantize` is specified [rust/README.md:17-19]().
- **Server Behavior:** The `serve` command accepts `--reload` for command-line compatibility but ignores it. It services `/`, `/health`, and `/tts` endpoints without exposing FastAPI's interactive `/docs` UI [rust/README.md:20-22]().
- **RNG and Threading:** Noise generation relies on Rust's random number generators rather than PyTorch's, producing sample-level audio differences for a given seed (though fixed seeds remain deterministic). Tensor operations default to 4 threads, configurable via `RAYON_NUM_THREADS` [rust/README.md:23-26]().

Sources: `rust/README.md:1-27`

---

## Release Automation

The GitHub Actions workflow defined in `.github/workflows/rust-release.yml` handles automated cross-platform compilation, testing, and artifact uploading whenever a new release is published [:.github/workflows/rust-release.yml:1-116](). It builds binaries across Linux (x86_64, aarch64), macOS (Intel, Apple Silicon with Accelerate), and Windows (MSVC), validating command-line flags before packaging [:.github/workflows/rust-release.yml:25-95]().

Sources: `:.github/workflows/rust-release.yml:1-116`

---

# Page: Rust CLI and Server

# Rust CLI and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/src/download.rs](rust/src/download.rs)
- [rust/src/logging.rs](rust/src/logging.rs)
- [rust/src/main.rs](rust/src/main.rs)
- [rust/src/server.rs](rust/src/server.rs)

</details>



## Purpose and Scope
This section covers the technical implementation of the standalone Rust CLI and HTTP server for `pocket-tts`. It details the command-line argument parsing structure in `rust/src/main.rs`, the logging infrastructure in `rust/src/logging.rs`, the resource download and caching mechanism in `rust/src/download.rs`, and the Axum-based asynchronous web server and endpoints implemented in `rust/src/server.rs`.

---

## 1. Command-Line Parsing and Entry Point (`main.rs`)

The entry point of the standalone Rust binary parses command-line arguments using `clap` via the `Cli` and `Command` structures [rust/src/main.rs:27-46](). 

### Subcommands and Arguments
The CLI exposes three main operations:
*   `Serve`: Starts the HTTP server with web interface bindings (`ServeArgs`) [rust/src/main.rs:41]().
*   `Generate`: Executes text-to-speech generation (`GenerateArgs`) [rust/src/main.rs:42]().
*   `ExportVoice`: Converts audio conditioning inputs into `.safetensors` files (`ExportVoiceArgs`) [rust/src/main.rs:44-45]().

Common configuration arguments include `--language` and `--config` (mutually exclusive) alongside quantization flags managed by `QuantizeFlag` [rust/src/main.rs:24-26,48-56]().

### Thread Initialization and Dispatch
The `main()` function inspects the `RAYON_NUM_THREADS` environment variable. If unset, it limits Rayon's thread pool to `DEFAULT_NUM_THREADS` (4 threads), balancing dispatch overhead against tensor compute speed on CPU cores [rust/src/main.rs:153-163](). Execution branches through `match cli.command` into the corresponding subsystem function (`serve`, `generate`, or `export_voice`) [rust/src/main.rs:164-168](). Errors are captured, logged via the logging facade, and terminate with `ExitCode::FAILURE` [rust/src/main.rs:169-175]().

Sources: `rust/src/main.rs:1-179`

### Diagram: CLI Execution and Routing Flow
```mermaid
graph TD
    User[""User Terminal""] -->|"CLI Input"| Main[""main() function\n[rust/src/main.rs:158-176]""]
    Main -->|"Parse Args"| CliStruct[""Cli Struct\n[rust/src/main.rs:27-36]""]
    CliStruct -->|"Dispatch"| MatchCmd[""Match Command\n[rust/src/main.rs:164-168]""]
    MatchCmd -->|"Serve(args)"| ServeFn[""serve()\n[rust/src/server.rs:33-84]""]
    MatchCmd -->|"Generate(args)"| GenFn[""generate()\n[rust/src/main.rs:166]""]
    MatchCmd -->|"ExportVoice(args)"| ExpFn[""export_voice()\n[rust/src/main.rs:167]""]
```
Sources: `rust/src/main.rs:27-176`, `rust/src/server.rs:33-84`

---

## 2. Logging and Download Subsystems

### Logging Infrastructure (`logging.rs`)
The logging module implements the standard `log::Log` trait to mirror Python console outputs (`LEVEL: message` on `stderr`) [rust/src/logging.rs:1-27](). The `init()` function configures the maximum log level filter based on the `--quiet` flag, setting it to `Error` when quiet or `Info` otherwise [rust/src/logging.rs:30-38](). Target filtering ensures only crates matching `pocket_tts` emit records [rust/src/logging.rs:9]().

Sources: `rust/src/logging.rs:1-38`

### Download and Caching (`download.rs`)
The download manager handles resource acquisition across HTTP URLs, Hugging Face URIs (`hf://`), and local paths [rust/src/download.rs:1-19](). 

*   **Hugging Face Files (`hf://`)**: Parsed via `split_hf_path()` into owner, repository, filename, and optional revision string [rust/src/download.rs:22-34](). Downloads are delegated to `hf_hub::HFClientSync`, respecting standard environment variables like `HF_TOKEN` and `HF_HOME` [rust/src/download.rs:36-47]().
*   **URLs (`http://`, `https://`)**: Processed by `download_url()`. Hashes the URL using SHA-256 and stores payloads inside `~/.cache/pocket_tts` utilizing atomic file replacement via `.partial` temporary files [rust/src/download.rs:49-78]().

Sources: `rust/src/download.rs:1-101`

### Diagram: Resource Retrieval Pipeline
```mermaid
graph TD
    InputPath[""File Path / URL Input\ndownload_if_necessary()\n[rust/src/download.rs:9-19]""] -->|"Starts with http(s)://"| HttpDownload[""download_url()\n[rust/src/download.rs:56-78]""]
    InputPath -->|"Starts with hf://"| HfDownload[""download_hf()\n[rust/src/download.rs:37-47]""]
    InputPath -->|"Local Path"| LocalPath[""PathBuf::from()\n[rust/src/download.rs:17]""]
    HttpDownload -->|"SHA-256 Hash"| CacheDir[""~/.cache/pocket_tts\ncache_directory()\n[rust/src/download.rs:49-54]""]
    HfDownload -->|"HF Client Sync"| HfCache[""Hugging Face Cache""]
```
Sources: `rust/src/download.rs:9-78`

---

## 3. HTTP Server and Endpoints (`server.rs`)

The HTTP server uses the `axum` web framework to serve the web frontend, handle health checks, and stream text-to-speech WAV audio [rust/src/server.rs:1-15]().

### Application State and Routing
The server state is managed through an `App` structure wrapped in an `Arc` for thread-safe sharing across asynchronous handlers [rust/src/server.rs:23-32](). 

```rust
struct App<Q: CpuBackend> {
    model: TtsModel<Q>,
    default_voice: Arc<VoiceState<Q>>,
    voice_cache: Mutex<VecDeque<(String, Arc<VoiceState<Q>>)>>,
    generation: Mutex<()>,
}
```

The Axum router exposes three routes with CORS layers configured for local development and domain origins [rust/src/server.rs:49-66]():
1.  `GET /`: Serves the HTML frontend injected with language-specific default text prompts (`root`) [rust/src/server.rs:62,86-94]().
2.  `GET /health`: Returns a JSON health status payload (`health`) [rust/src/server.rs:63,96-98]().
3.  `POST /tts`: Parses form/multipart inputs and streams synthesized audio frames (`text_to_speech`) [rust/src/server.rs:64,161-192]().

Sources: `rust/src/server.rs:23-98`

### Multipart Form Parsing and Voice Caching
The helper function `read_form()` processes incoming `multipart/form-data` or urlencoded payloads to extract `text`, `voice_url`, and uploaded `voice_wav` file buffers [rust/src/server.rs:109-159](). 

Voice states requested via URLs are cached in a bounded `VecDeque` (`VOICE_CACHE_SIZE = 2`), mirroring Python's `lru_cache` behavior to prevent redundant disk loads or downloads [rust/src/server.rs:20-29](). Simultaneous generation tasks are serialized using a mutex guard (`generation: Mutex<()>`) to avoid CPU resource contention [rust/src/server.rs:27-28]().

Sources: `rust/src/server.rs:20-29,109-192`

### Diagram: Server Request Lifecycle
```mermaid
graph TD
    ClientReq[""HTTP Request /tts\n[rust/src/server.rs:161]""] -->|"Axum Router"| ReadForm[""read_form()\n[rust/src/server.rs:116-159]""]
    ReadForm -->|"Extract Form Fields"| ValidateText[""Validate Text and Voice\n[rust/src/server.rs:170-187]""]
    ValidateText -->|"Spawn Blocking Task"| GenTask[""Voice State Resolution\n[rust/src/server.rs:190]""]
    GenTask -->|"Mutex Lock"| MutexGuard[""app.generation.lock()\n[rust/src/server.rs:28]""]
    MutexGuard -->|"Synthesize Audio"| StreamResponse[""Stream WAV Response\n[rust/src/server.rs:64]""]
```
Sources: `rust/src/server.rs:28,116-192`

---

# Page: Rust Model and Text Internals

# Rust Model and Text Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/models/text_chunking.py](pocket_tts/models/text_chunking.py)
- [pocket_tts/modules/text_conditioner.py](pocket_tts/modules/text_conditioner.py)
- [rust/src/config.rs](rust/src/config.rs)
- [rust/src/defaults.rs](rust/src/defaults.rs)
- [rust/src/model.rs](rust/src/model.rs)
- [rust/src/rng.rs](rust/src/rng.rs)
- [rust/src/text.rs](rust/src/text.rs)
- [rust/src/tokenizer.rs](rust/src/tokenizer.rs)
- [rust/src/weights.rs](rust/src/weights.rs)
- [tests/test_split_sentences.py](tests/test_split_sentences.py)
- [training/modules/conditioner.py](training/modules/conditioner.py)

</details>



## Purpose and Scope
This page details the Rust port internals of Pocket TTS located in the `rust/` directory. It covers the standalone model inference engine (`model.rs`), weight loading and Safetensors parsing (`weights.rs`), stochastic noise generation (`rng.rs`), configuration schemas (`config.rs`, `defaults.rs`), tokenizer abstractions (`tokenizer.rs`), and the Rust port of text preprocessing and chunking (`text.rs`) ensuring exact behavioral parity with the Python implementation.

---

## Model Inference & Lifecycle
The Rust inference engine mirrors `TTSModel` from Python, implemented via `TtsModel` and `VoiceState` using the `xn-ptts` backend primitives [rust/src/model.rs:1-120]. 

`LoadOptions` configures generation runtime parameters such as temperature, sampler decode steps, noise clamping, and EOS thresholds [rust/src/model.rs:41-59]. `VoiceState` manages precomputed prompt states, enabling serialization and deserialization of attention KV caches for voice cloning [rust/src/model.rs:62-118].

```mermaid
graph TD
    sub0[""Input Config & Weights""] -->|LoadOptions| node1[""TtsModel::load (rust/src/model.rs)""]
    node1 -->|SafetensorsFile| node2[""Weights::load (rust/src/weights.rs)""]
    node2 -->|TTSModel & MimiEnc| node3[""VoiceState (rust/src/model.rs)""]
    node3 -->|Export/Import Cache| node4[""Streaming Generation""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Model Lifecycle and Component Bridge from Configuration to Inference Entities.*

**Sources:** [rust/src/model.rs:1-120]

---

## Weights Loading & Safetensors
Model weights are loaded via `SafetensorsFile`, which reads tensor metadata and byte offsets without eagerly parsing entire weight payloads [rust/src/weights.rs:21-67]. 

Floating-point tensors are normalized and cast to single-precision float via `bytes_to_f32`, supporting `F32`, `BF16`, and `F16` encodings [rust/src/weights.rs:112-134]. Key names from Pocket-TTS checkpoints are dynamically remapped to align with `xn-ptts` conventions through `remap_key` and `flow_lm_file_key` [rust/src/weights.rs:136-168].

```mermaid
graph TD
    node1[""SafetensorsFile::open (rust/src/weights.rs)""] -->|Read Header JSON| node2[""TensorInfo Extraction""]
    node2 -->|read_f32 / read_i64| node3[""bytes_to_f32 (rust/src/weights.rs)""]
    node3 -->|remap_key / flow_lm_file_key| node4[""xn::nn::Path Weights (rust/src/weights.rs)""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Weight Loading and Tensor Translation Pipeline.*

**Sources:** [rust/src/weights.rs:21-168]

---

## RNG & Noise Generation
Stochastic sampling for the flow matching head is implemented in `NoiseRng`, satisfying the `ptts::flow_lm::Rng` trait [rust/src/rng.rs:19-59]. 

It generates Gaussian noise scaled by the square root of the temperature and applies truncation clamps (`noise_clamp`) via rejection sampling [rust/src/rng.rs:26-53]. Seeds are determined by the `POCKET_TTS_SEED` environment variable, defaulting to `42` for deterministic reproducibility [rust/src/rng.rs:10-17].

**Sources:** [rust/src/rng.rs:1-60]

---

## Configuration & Defaults
Model configurations are managed via strongly typed structures with strict unknown field denial (`#[serde(deny_unknown_fields)]`), mirroring Pydantic validation behavior in Python [rust/src/config.rs:14-201]. 

`Config` encapsulates `FlowConfig`, `FlowLMTransformerConfig`, `MimiConfig`, and text processing rules [rust/src/config.rs:1-172]. Global defaults, language catalogs, and predefined voice mappings are defined in `defaults.rs` [rust/src/defaults.rs:1-48].

**Sources:** [rust/src/config.rs:1-217], [rust/src/defaults.rs:1-199]

---

## Tokenizer Abstractions
The tokenizer layer wraps both HuggingFace JSON tokenizers (`tokenizers`) and SentencePiece processors (`sentencepiece`) via an enum abstraction `Tokenizer` [rust/src/tokenizer.rs:7-40]. 

The `SharedTokenizer` struct adapts `Tokenizer` to satisfy the `ptts::Tokenizer` trait required by the flow LM inference engine [rust/src/tokenizer.rs:62-77].

**Sources:** [rust/src/tokenizer.rs:1-78]

---

## Text Chunking & Preprocessing
The Rust port of text preprocessing (`rust/src/text.rs`) achieves complete feature parity with `pocket_tts/models/text_chunking.py`. 

The pipeline normalizes whitespace, drops stray punctuation following sentence boundaries, applies character replacements, capitalizes the initial letter, and appends terminal punctuation via `prepare_text_prompt` [rust/src/text.rs:87-130]. Sentence splitting utilizes `is_inner_punctuation` and `ensure_terminal_punctuation` to respect abbreviations (`_TITLES`), decimal numbers, and quotation closers [rust/src/text.rs:143-177].

```mermaid
graph TD
    node1[""Raw Text Prompt""] -->|prepare_text_prompt (rust/src/text.rs)""]
    node1 -->|collapse_whitespace (rust/src/text.rs)""]
    node1 -->|drop_punctuation_after_sentence_end (rust/src/text.rs)""]
    node2[""ensure_terminal_punctuation (rust/src/text.rs)""] --> node3[""Tokenization & Boundary Detection""]
    node3 -->|is_inner_punctuation (rust/src/text.rs)""] --> node4[""Chunked Text Segments""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Natural Language Text Transformation and Chunking Pipeline.*

**Sources:** [rust/src/text.rs:57-177]

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/models/text_chunking.py](pocket_tts/models/text_chunking.py)
- [pocket_tts/models/tts_model.py](pocket_tts/models/tts_model.py)
- [pocket_tts/modules/text_conditioner.py](pocket_tts/modules/text_conditioner.py)
- [rust/src/text.rs](rust/src/text.rs)
- [tests/test_split_sentences.py](tests/test_split_sentences.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)
- [training/args.py](training/args.py)
- [training/distributed.py](training/distributed.py)
- [training/modules/conditioner.py](training/modules/conditioner.py)
- [training/train.py](training/train.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used across Pocket TTS (such as FlowLM, Mimi, ModelState, teacher forcing, LSD/sampler decode steps, REFL, CFG distillation, EMA, UTMOS, safetensors, and `hf://` URIs). It bridges high-level speech generation concepts with their concrete implementations in code.

## Core Domain Concepts

### Flow Matching & FlowLM
Pocket TTS uses a Flow Matching generative model (`FlowLMModel`) to produce continuous audio latents conditioned on text and speaker embeddings. Instead of predicting discrete tokens autoregressively, the flow network learns a vector field that transports a noise distribution to the target audio latent distribution.
* **Implementation**: `FlowLMModel` [pocket_tts/models/flow_lm.py]()
* **Data Flow**: Combines tokenized text, speaker projections, and prior audio context to generate sequential latent frames [pocket_tts/models/flow_lm.py]()

### Mimi (Codec & VAE)
Mimi is the neural audio codec responsible for compressing waveforms into discrete/continuous latents and reconstructing audio back from latents. It plays a dual role: encoding reference audio prompts for voice cloning and decoding generated latents into audible PCM data.
* **Encoder/Decoder**: SEANet components (`SEANetEncoder`, `SEANetDecoder`) [pocket_tts/modules/seanet.py]()
* **Architecture Integration**: Managed via `MimiModel` [pocket_tts/models/mimi.py]()

### Voice State / Embedding
A "Voice State" encapsulates the vocal characteristics of a reference speaker extracted from a short audio clip (typically 3 to 10 seconds).
* **Extraction**: Handled by `get_state_for_audio_prompt()` [pocket_tts/models/tts_model.py]()
* **Storage/Export**: Caches and serializes states using `.safetensors` format.

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **CFG (Classifier-Free Guidance)** | Guidance technique used during generation to control adherence to text prompts, trained via distillation (`cfg_distillation`). | `training/args.py` [training/args.py:85-108]() |
| **EMA (Exponential Moving Average)** | Weight averaging strategy applied to model parameters during training to stabilize convergence and improve final generation quality. | `EMA` [training/checkpointing.py:30]() |
| **hf:// URIs** | Custom URI scheme used throughout the configuration and downloading utilities to fetch models, weights, and tokenizers directly from Hugging Face repositories. | `download_if_necessary()` [pocket_tts/utils/utils.py:47]() |
| **KV Cache** | Key-Value cache used in transformer layers to avoid recomputing hidden states for previous tokens during streaming text/audio generation. | `_LinearKVCacheBackend` [pocket_tts/modules/transformer.py:39-40]() |
| **LSD (Least-Squares Distillation) / Sampler Decode Steps** | Refers to the flow matching loss formulation or the number of decoding iterations (`sampler_decode_steps`) taken by the sampler head per frame. | `FlowArgs` [training/args.py:49-52](), `DEFAULT_SAMPLER_DECODE_STEPS` [pocket_tts/default_parameters.py:5]() |
| **ModelState** | Stateful container tracking internal activation buffers, KV caches, and convolution states across streaming chunks. | `ModelState`, `StatefulModule` [pocket_tts/modules/stateful_module.py:35-40]() |
| **PCM** | Pulse Code Modulation; raw 1D audio waveform samples generated by decoding latent frames. | `TTSModel` [pocket_tts/models/tts_model.py:84-135]() |
| **REFL (Reward Fine-Tuning)** | Reinforcement learning / reward fine-tuning loop that scores model rollouts using external evaluators (like UTMOS and CTC models) to optimize naturalness. | `ReflArgs` [training/args.py:85-108](), `refl_loss` [training/refl.py]() |
| **Safetensors** | A safe, fast, and simple format for storing tensors securely, used for all model checkpoints and voice states. | `safetensors` [pocket_tts/models/tts_model.py:14-15]() |
| **Teacher Forcing** | Technique where previous ground-truth or previously generated chunk frames are fed into the decoder or model context to ensure smooth audio continuity across sentence boundaries. | `_DECODER_WARMUP_FRAMES` [pocket_tts/models/tts_model.py:92](), `test_teacher_force_previous_chunk.py` [tests/test_teacher_force_previous_chunk.py:1-83]() |
| **UTMOS** | Neural MOS (Mean Opinion Score) predictor used as a reward signal in REFL training to maximize perceived speech quality. | `ReflArgs` [training/args.py:97]() |

Sources: [pocket_tts/models/tts_model.py:84-135](), [pocket_tts/default_parameters.py:1-12](), [training/args.py:49-108](), [training/checkpointing.py:30](), [pocket_tts/modules/stateful_module.py:35-40]()

---

## Code Architecture Diagrams

### From Text and Voice to Audio: Natural Language to Code Entities
This diagram maps high-level TTS concepts to the concrete classes and functions executing them in the codebase.

```mermaid
graph TD
    subgraph "Natural Language & Audio Space"
        Text["Text Prompt (String)"]
        Voice["Reference Audio (WAV)"]
    end

    subgraph "Code Entity Space"
        Tokenize["split_into_best_sentences()"]
        PromptProc["get_state_for_audio_prompt()"]
        Model["TTSModel"]
        Flow["FlowLMModel"]
        Mimi["MimiModel"]
        Output["PCM Audio Tensor"]
    end

    Text --> Tokenize
    Voice --> PromptProc
    Tokenize --> Model
    PromptProc --> Model
    Model --> Flow
    Flow -- "Latents" --> Mimi
    Mimi --> Output
```
Sources: [pocket_tts/models/tts_model.py:84-135](), [pocket_tts/models/flow_lm.py:100-101](), [pocket_tts/models/mimi.py:28]()

### Streaming State & Module Hierarchy
This diagram illustrates how stateful execution (`ModelState`) spans across model components and configuration layers during streaming inference.

```mermaid
graph LR
    subgraph "TTSModel [pocket_tts/models/tts_model.py]"
        direction TB
        Main["TTSModel"]
        Config["Config [pocket_tts/utils/config.py]"]
        Quant["apply_dynamic_int8 [pocket_tts/quantization.py]"]
    end

    subgraph "Stateful Modules"
        SConv["StreamingConv1d"]
        SAttn["StreamingMultiheadAttention"]
        KVCache["_LinearKVCacheBackend"]
    end

    Main --> Config
    Main --> Quant
    Main -- "init_states()" --> SConv
    Main -- "init_states()" --> SAttn
    SAttn --> KVCache
```
Sources: [pocket_tts/models/tts_model.py:35-42](), [pocket_tts/modules/stateful_module.py:35-40](), [pocket_tts/quantization.py:41]()

---

## Implementation Details

### Stateful Execution and Streaming
Modules that maintain temporal context across inference chunks inherit from `StatefulModule`. This design enables low-latency streaming without recomputing past token representations.
* **State Management**: `init_states()` initializes buffer tensors, and `ModelState` bundles them for continuity across generation steps [pocket_tts/modules/stateful_module.py:35-40]().

### Quantization and Performance
Pocket TTS applies dynamic `int8` quantization to linear projections in transformer blocks, reducing memory footprint and accelerating CPU execution.
* **Backends**: Uses `torchao` when available or `torch.ao` as a fallback [pocket_tts/quantization.py:41]() via `apply_dynamic_int8()` [pocket_tts/models/tts_model.py:41]().

Sources: [pocket_tts/modules/stateful_module.py:35-40](), [pocket_tts/quantization.py:41](), [pocket_tts/models/tts_model.py:41]()
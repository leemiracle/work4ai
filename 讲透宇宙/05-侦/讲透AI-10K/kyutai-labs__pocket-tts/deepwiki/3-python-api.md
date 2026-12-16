<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 3 Python API · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo usefulsensors/moonshine · page 4 API Reference · fetched 2026-11-25 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model-card.md](model-card.md)
- [moonshine/__init__.py](moonshine/__init__.py)
- [moonshine/transcribe.py](moonshine/transcribe.py)

</details>



This page documents the main APIs provided by the Moonshine system for speech-to-text transcription. It covers both the Keras-based implementation and the ONNX-based implementation. For an overview of the system architecture, see [Core Architecture](#2) and for information about model types, see [Model Types and Capabilities](#1.2).

## API Overview

Moonshine provides two main API implementations:
1. **Keras-based API** - For flexible deployment with multiple backend options (PyTorch, TensorFlow, JAX)
2. **ONNX-based API** - For efficient deployment on resource-constrained devices

Both APIs share a similar interface pattern, with the primary functionality centered around transcribing audio to text.

```mermaid
graph TD
    subgraph "Moonshine API Structure"
        subgraph "Keras API"
            KT["transcribe()"]
            KB["benchmark()"]
            KL["load_model()"]
            KLA["load_audio()"]
            KLT["load_tokenizer()"]
            
            KL --> KM["Moonshine class"]
            KT --> KL
            KT --> KLA
            KT --> KLT
            KB --> KL
            KB --> KLA
        end
        
        subgraph "ONNX API"
            OT["transcribe()"]
            OB["benchmark()"]
            OL["load_model()"]
            OLA["load_audio()"]
            OLT["load_tokenizer()"]
            
            OL --> OM["MoonshineOnnxModel class"]
            OT --> OL
            OT --> OLA
            OT --> OLT
            OB --> OL
            OB --> OLA
        end
        
        Audio["Audio Input"] --> KLA
        Audio --> OLA
        KT --> TextK["Transcribed Text"]
        OT --> TextO["Transcribed Text"]
    end
```

Sources: [moonshine/__init__.py:6-12](), [moonshine/transcribe.py:29-46]()

## Keras-based API

The Keras-based API provides the core functionality of the Moonshine system, supporting multiple backend options through Keras.

### Main Functions

#### `transcribe(audio, model="moonshine/base")`

Transcribes audio into text using the specified Moonshine model.

Parameters:
- `audio`: Path to an audio file or audio tensor of shape `[batch, samples]`
- `model`: A Moonshine model instance or a model name string (defaults to "moonshine/base")

Returns:
- A string containing the transcribed text

```mermaid
graph TD
    Audio["Audio Input"] --> LoadAudio["load_audio()"]
    LoadAudio --> ValidateAudio["assert_audio_size()"]
    ValidateAudio --> Model["Moonshine.generate()"]
    Model --> Tokens["Token IDs"]
    Tokens --> Tokenizer["load_tokenizer().decode_batch()"]
    Tokenizer --> Text["Transcribed Text"]
```

Sources: [moonshine/transcribe.py:29-40]()

#### `benchmark(audio, model="moonshine/base")`

Benchmarks the transcription speed of a Moonshine model on the given audio.

Parameters:
- `audio`: Path to an audio file or audio tensor of shape `[batch, samples]`
- `model`: A Moonshine model instance or a model name string (defaults to "moonshine/base")

Returns:
- None (prints benchmark results to console)

The benchmark function performs the following steps:
1. Loads the specified model
2. Loads and validates the audio
3. Performs a warm-up phase (4 iterations)
4. Measures the average inference time over 8 iterations
5. Prints the results, including the real-time factor (processing time / audio duration)

Sources: [moonshine/transcribe.py:49-75]()

#### `load_model(model_name)`

Loads a Moonshine model by name.

Parameters:
- `model_name`: String identifier for the model (e.g., "moonshine/tiny", "moonshine/base")

Returns:
- A `Moonshine` model instance

Sources: [moonshine/__init__.py:6]()

### Utility Functions

#### `load_audio(audio, return_numpy=False)`

Loads audio from a file path or processes an existing audio tensor.

Parameters:
- `audio`: Path to an audio file or an existing audio tensor
- `return_numpy`: If True, returns a NumPy array; otherwise, returns a Keras tensor

Returns:
- Audio tensor of shape `[batch, samples]` at 16kHz sampling rate

Sources: [moonshine/transcribe.py:9-17]()

#### `assert_audio_size(audio)`

Validates that the audio has the correct shape and duration.

Parameters:
- `audio`: Audio tensor of shape `[batch, samples]`

Returns:
- The duration of the audio in seconds

Raises:
- `AssertionError`: If audio shape is incorrect or duration is outside the supported range (0.1s to 64s)

Sources: [moonshine/transcribe.py:20-26]()

#### `load_tokenizer()`

Loads the tokenizer used for decoding model outputs.

Returns:
- A `tokenizers.Tokenizer` instance configured for Moonshine

Sources: [moonshine/transcribe.py:43-46]()

### The `Moonshine` Class

The `Moonshine` class represents a loaded speech-to-text model.

Key methods:
- `generate(audio)`: Processes audio input and returns token IDs

Sources: [moonshine/__init__.py:6]()

## ONNX-based API

The ONNX-based API provides similar functionality to the Keras-based API but is optimized for deployment on resource-constrained devices using the ONNX runtime.

The ONNX API follows a similar pattern to the Keras API, with functions like:
- `transcribe(audio, model="moonshine/base")`
- `benchmark(audio, model="moonshine/base")`
- `load_model(model_name)`
- `load_audio(audio, return_numpy=True)`
- `load_tokenizer()`

The main difference is in the underlying implementation, which uses ONNX runtime for inference instead of Keras.

```mermaid
graph TD
    subgraph "Transcription Process"
        Audio["Audio Input"] --> LoadAudio["load_audio()"]
        LoadAudio --> ValidateSize["assert_audio_size()"]
        ValidateSize --> LoadModel["load_model() or use provided model"]
        LoadModel --> Generate["model.generate()"]
        Generate --> Tokens["Token IDs"]
        Tokens --> LoadTokenizer["load_tokenizer()"]
        LoadTokenizer --> Decode["decode_batch()"]
        Decode --> Text["Transcribed Text"]
    end
    
    subgraph "Model Components"
        M["MoonshineOnnxModel"] --> E["Encoder ONNX Model"]
        M --> D["Decoder ONNX Model"]
        Generate --> E
        E --> D
    end
```

The ONNX implementation uses a class called `MoonshineOnnxModel` that encapsulates the encoder and decoder ONNX models and provides methods for inference.

For detailed information about the ONNX implementation, see [ONNX Implementation](#3) and [ONNX API](#4.2).

## Usage Examples

### Basic Transcription

```python
import moonshine

# Transcribe from an audio file
text = moonshine.transcribe("audio.wav")
print(text)

# Load a specific model
model = moonshine.load_model("moonshine/tiny")
text = moonshine.transcribe("audio.wav", model=model)
print(text)
```

### Benchmarking

```python
import moonshine

# Benchmark the default model on an audio file
moonshine.benchmark("audio.wav")

# Benchmark a specific model
model = moonshine.load_model("moonshine/tiny")
moonshine.benchmark("audio.wav", model=model)
```

### Using the ONNX API

```python
import moonshine_onnx

# Transcribe using the ONNX implementation
text = moonshine_onnx.transcribe("audio.wav")
print(text)

# Benchmark the ONNX implementation
moonshine_onnx.benchmark("audio.wav")
```

## API Compatibility Table

| Feature | Keras API | ONNX API |
|---------|-----------|----------|
| Supported Models | tiny, base | tiny, base |
| Audio Input Formats | File path, tensor | File path, NumPy array |
| Backend Options | PyTorch, TensorFlow, JAX | ONNX Runtime |
| Memory Footprint | Higher | Lower |
| Inference Speed | Backend-dependent | Optimized for inference |
| Platform Support | All platforms with Python | All platforms with ONNX Runtime |

Sources: [moonshine/__init__.py:6-12](), [moonshine/transcribe.py:1-75]()

---


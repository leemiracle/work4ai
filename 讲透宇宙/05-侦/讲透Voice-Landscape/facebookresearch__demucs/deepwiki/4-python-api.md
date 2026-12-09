<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/demucs · page 4 Python API · fetched 2026-12-09 -->

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demucs.ipynb](Demucs.ipynb)
- [demucs/api.py](demucs/api.py)
- [demucs/remote/mdx_extra_q.yaml](demucs/remote/mdx_extra_q.yaml)
- [docs/api.md](docs/api.md)

</details>



The Demucs Python API provides a programmatic interface for integrating Demucs' music source separation capabilities into your Python applications. This page documents how to use the API to separate audio tracks into their constituent stems (vocals, drums, bass, other) without using the command-line interface. For information about using the command-line interface, see [Command-Line Interface](#3).

## API Overview

The Python API exposes core Demucs functionality through a clean interface that handles model management, audio processing, and source separation. The API is designed to be simple to use while providing access to advanced features.

### Python API Architecture

```mermaid
graph TD
    subgraph "API Components"
        API["demucs.api Module"] --> Separator["Separator Class"]
        API --> SaveAudio["save_audio() Function"]
        API --> ListModels["list_models() Function"]
    end
    
    subgraph "Core Processing"
        Separator --> ApplyModel["apply_model() Function"]
        ApplyModel --> ModelApplication["Model Application"]
        Separator --> AudioProcessing["Audio Processing"]
    end
    
    subgraph "Model Management"
        Separator --> GetModel["get_model() Function"]
        GetModel --> ModelLoading["Model Loading"]
        ListModels --> ModelRepo["ModelOnlyRepo"]
    end
    
    subgraph "Audio I/O"
        AudioProcessing --> AudioFile["AudioFile Class"]
        SaveAudio --> AudioSaving["Audio Saving Utilities"]
    end
```

Sources: [demucs/api.py:1-393]()

### Main Components

- **Separator class**: The central class for performing audio separation
- **save_audio function**: Utility for saving separated audio in various formats
- **list_models function**: Returns a dictionary of available pre-trained models

## Using the Separator Class

The `Separator` class handles the entire separation workflow, from loading models to processing audio and returning separated stems.

### Separation Workflow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Sep as "Separator"
    participant ModelLoad as "get_model()"
    participant AudioIO as "AudioFile/convert_audio"
    participant ApplyModel as "apply_model()"
    
    User->>Sep: "Create Separator(model='htdemucs')"
    Sep->>ModelLoad: "Load specified model"
    ModelLoad-->>Sep: "Return model object"
    
    User->>Sep: "separate_audio_file('song.mp3')"
    Sep->>AudioIO: "_load_audio(track)"
    AudioIO-->>Sep: "Return audio tensor"
    
    Sep->>ApplyModel: "apply_model(model, wav, ...)"
    ApplyModel-->>Sep: "Return separated stems"
    
    Sep->>Sep: "Post-process output"
    Sep-->>User: "Return (original, separated)"
    
    User->>AudioIO: "save_audio(stem, filename, ...)"
```

Sources: [demucs/api.py:53-307](), [Demucs.ipynb:56-89]()

### Initialization

To use the Separator, first import and instantiate it:

```python
from demucs.api import Separator

# Initialize with default parameters (htdemucs model)
separator = Separator()

# Or specify a different model and parameters
separator = Separator(
    model="mdx_extra",  # Model name
    segment=12,         # Segment length in seconds
    device="cuda"       # Use GPU for processing
)
```

The `Separator` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | "htdemucs" | Pre-trained model name |
| `repo` | Path | None | Repository folder containing models |
| `device` | str | "cuda" or "cpu" | Processing device |
| `shifts` | int | 1 | Random shifts for time-invariant prediction |
| `overlap` | float | 0.25 | Overlap between segments |
| `split` | bool | True | Whether to split input into segments |
| `segment` | int | None | Length of each segment in seconds |
| `jobs` | int | 0 | Number of parallel jobs |
| `progress` | bool | False | Whether to show a progress bar |
| `callback` | Callable | None | Function for progress updates |
| `callback_arg` | dict | None | Additional arguments for callback |

Sources: [demucs/api.py:54-122](), [docs/api.md:13-23]()

### Parameter Configuration

You can update parameters after initialization using the `update_parameter` method:

```python
# Reduce segment size to handle memory constraints
separator.update_parameter(segment=4)

# Switch to CPU processing
separator.update_parameter(device="cpu")
```

This allows adjusting settings without recreating the Separator instance.

Sources: [demucs/api.py:124-201](), [docs/api.md:35-36]()

### Separating Audio

The Separator provides two main methods for audio separation:

1. `separate_audio_file()`: Processes an audio file from disk
2. `separate_tensor()`: Processes an audio tensor already in memory

Both methods return a tuple containing:
- The original audio (potentially resampled)
- A dictionary mapping stem names to separated audio tensors

```python
# Separate an audio file
original, separated = separator.separate_audio_file("path/to/song.mp3")

# Process the separated stems
for stem_name, stem_audio in separated.items():
    print(f"Separated {stem_name}")
    # Perform further processing on stem_audio tensor
```

Sources: [demucs/api.py:241-307](), [docs/api.md:29-33]()

## Handling Audio Files

### Loading Audio

The Separator handles audio loading automatically when using `separate_audio_file()`. Internally, it:

1. Attempts to load audio using the `AudioFile` class (which uses FFmpeg)
2. Falls back to `torchaudio.load` if FFmpeg fails
3. Automatically resamples to the model's sample rate
4. Converts to the required number of channels
5. Normalizes the audio

Sources: [demucs/api.py:210-239]()

### Saving Separated Stems

To save separated stems to disk, use the `save_audio` function:

```python
from demucs.api import save_audio

# After separation
original, separated = separator.separate_audio_file("path/to/song.mp3")

# Save each stem
for stem_name, stem_audio in separated.items():
    output_path = f"{stem_name}_output.wav"
    save_audio(stem_audio, output_path, samplerate=separator.samplerate)
```

The `save_audio` function supports multiple formats and parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `wav` | Tensor | Audio tensor to save |
| `path` | str | File path (.wav, .mp3, or .flac) |
| `samplerate` | int | Sample rate of the audio |
| `bitrate` | int | Bitrate for MP3 files |
| `clip` | str | Clipping prevention strategy |
| `bits_per_sample` | int | Bit depth for WAV files |
| `as_float` | bool | Save WAV as 32-bit float |

Sources: [docs/api.md:38-46](), [docs/api.md:170-192]()

## Model Management

### Available Models

Demucs comes with various pre-trained models for source separation:

| Model | Description |
|-------|-------------|
| `htdemucs` | Default hybrid transformer model (4 stems) |
| `htdemucs_6s` | Hybrid transformer with 6 stems (adds piano/guitar) |
| `mdx` | Model from the MDX challenge (4 stems) |
| `mdx_extra` | Ensemble of MDX models for higher quality |
| `mdx_q` | Quantized version with smaller size |

Sources: [demucs/remote/mdx_extra_q.yaml:1-3](), [Demucs.ipynb:66-69]()

### Listing Models

To get a list of available models, use the `list_models` function:

```python
from demucs.api import list_models

# List all available models
models = list_models()
print("Single models:", models["single"])
print("Model ensembles:", models["bag"])
```

This returns a dictionary with two keys:
- `"single"`: Individual models
- `"bag"`: Model ensembles (bags of models)

You can also specify a custom repository:

```python
from pathlib import Path
custom_models = list_models(repo=Path("/path/to/models"))
```

Sources: [demucs/api.py:322-346](), [docs/api.md:194-204]()

## Advanced Usage and Callbacks

### Progress Tracking with Callbacks

The Separator supports callback functions to monitor separation progress:

```python
def progress_callback(info):
    # The info dict contains details about the current processing state
    if info["state"] == "start":
        print(f"Starting segment at offset {info['segment_offset']}")
    elif info["state"] == "end":
        print(f"Finished segment at offset {info['segment_offset']}")
    
    # To abort processing, raise KeyboardInterrupt
    if some_condition:
        raise KeyboardInterrupt

# Use the callback
separator = Separator(
    callback=progress_callback,
    callback_arg={"custom_key": "custom_value"}
)
```

The callback receives a dictionary with the following information:

| Key | Description |
|-----|-------------|
| `model_idx_in_bag` | Index of current submodel |
| `shift_idx` | Current shift index |
| `segment_offset` | Offset of current segment in frames |
| `state` | Either "start" or "end" |
| `audio_length` | Total audio length in frames |
| `models` | Total number of submodels |

Sources: [demucs/api.py:94-115](), [docs/api.md:80-91]()

## Complete Example

Here's a complete example demonstrating the Demucs Python API:

```python
import os
from pathlib import Path
from demucs.api import Separator, save_audio

# Create output directory
output_dir = Path("separated_stems")
output_dir.mkdir(exist_ok=True)

# Initialize the separator with desired model
separator = Separator(
    model="htdemucs",  # The model to use
    segment=10,        # 10-second segments
    shifts=2,          # Use 2 random shifts for better quality
    progress=True      # Show progress bar
)

# Separate an audio file
audio_file = "input_song.mp3"
original, separated = separator.separate_audio_file(audio_file)

# Save each stem
for stem_name, stem_audio in separated.items():
    output_path = output_dir / f"{stem_name}.wav"
    save_audio(
        stem_audio,
        str(output_path),
        samplerate=separator.samplerate,
        bits_per_sample=24  # Higher quality WAV files
    )
    print(f"Saved {stem_name} to {output_path}")
```

This example separates "input_song.mp3" into its constituent stems (vocals, drums, bass, other) and saves them as 24-bit WAV files in the "separated_stems" directory.

Sources: [docs/api.md:1-46](), [demucs/api.py:349-392]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo jhj0517/Whisper-WebUI · page 4 Audio Processing Modules · fetched 2026-11-25 -->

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


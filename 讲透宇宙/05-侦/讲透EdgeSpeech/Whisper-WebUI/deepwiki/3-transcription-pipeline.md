<!-- source: DeepWiki mcp.deepwiki.com · repo jhj0517/Whisper-WebUI · page 3 Transcription Pipeline · fetched 2026-11-25 -->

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


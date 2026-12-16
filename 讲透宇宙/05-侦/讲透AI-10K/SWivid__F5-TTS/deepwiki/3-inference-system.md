<!-- source: DeepWiki mcp.deepwiki.com · repo SWivid/F5-TTS · page 3 Inference System · fetched 2026-11-19 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/api.py](src/f5_tts/api.py)
- [src/f5_tts/infer/SHARED.md](src/f5_tts/infer/SHARED.md)
- [src/f5_tts/infer/infer_cli.py](src/f5_tts/infer/infer_cli.py)
- [src/f5_tts/infer/infer_gradio.py](src/f5_tts/infer/infer_gradio.py)
- [src/f5_tts/infer/utils_infer.py](src/f5_tts/infer/utils_infer.py)

</details>



The F5-TTS Inference System provides the core functionality for converting text to speech using trained flow matching-based models. This page documents the inference architecture, workflow, available interfaces, and key features of the system. For information about training models, see [Training System](#4).

## Overview

The Inference System is built around the `F5TTS` class in `api.py` and core utilities in `utils_infer.py`. It takes a reference audio sample, optional reference text, and target text to generate natural-sounding speech using trained flow matching models. The system provides multiple interfaces: Python API, CLI, Gradio web interface, and streaming socket server.

### System Architecture

```mermaid
flowchart TD
    subgraph "F5TTS Inference System"
        F5TTS_API["F5TTS class\n(api.py)"]
        
        subgraph "Core Components"
            load_model["load_model()\n(utils_infer.py)"]
            load_vocoder["load_vocoder()\n(utils_infer.py)"]
            infer_process["infer_process()\n(utils_infer.py)"]
            preprocess_ref_audio_text["preprocess_ref_audio_text()\n(utils_infer.py)"]
            transcribe["transcribe()\n(utils_infer.py)"]
        end
        
        subgraph "Interface Layer"
            infer_gradio["infer_gradio.py\n(Web Interface)"]
            infer_cli["infer_cli.py\n(CLI Interface)"]
            socket_server["socket_server.py\n(Streaming)"]
        end
        
        F5TTS_API --> load_model
        F5TTS_API --> load_vocoder
        F5TTS_API --> infer_process
        F5TTS_API --> preprocess_ref_audio_text
        F5TTS_API --> transcribe
        
        infer_gradio --> F5TTS_API
        infer_cli --> F5TTS_API
        socket_server --> F5TTS_API
    end
```

Sources: [src/f5_tts/api.py:23-149](), [src/f5_tts/infer/utils_infer.py:1-606](), [src/f5_tts/infer/infer_gradio.py:1-1740](), [src/f5_tts/infer/infer_cli.py:1-384]()

## Inference Workflow

The inference process follows a series of steps implemented in specific functions:

### Core Inference Flow

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface Layer"
    participant F5TTS_API as "F5TTS.infer()"
    participant preprocess as "preprocess_ref_audio_text()"
    participant transcribe_fn as "transcribe()"
    participant infer_process_fn as "infer_process()"
    participant infer_batch as "infer_batch_process()"
    participant CFM_Model as "CFM.sample()"
    participant Vocoder as "vocoder.decode()"

    User->>Interface: "ref_file, ref_text, gen_text"
    Interface->>F5TTS_API: "infer() call"
    F5TTS_API->>preprocess: "preprocess_ref_audio_text(ref_file, ref_text)"
    
    alt "ref_text is empty"
        preprocess->>transcribe_fn: "transcribe(ref_audio)"
        transcribe_fn->>preprocess: "transcribed text"
    end
    
    preprocess->>F5TTS_API: "processed audio and text"
    F5TTS_API->>infer_process_fn: "infer_process(ref_audio, ref_text, gen_text, model, vocoder)"
    infer_process_fn->>infer_process_fn: "chunk_text(gen_text)"
    infer_process_fn->>infer_batch: "infer_batch_process(chunks)"
    
    loop "For each text chunk"
        infer_batch->>infer_batch: "convert_char_to_pinyin(text)"
        infer_batch->>CFM_Model: "model.sample(cond, text, duration)"
        CFM_Model->>infer_batch: "mel spectrogram"
        infer_batch->>Vocoder: "vocoder.decode(mel)"
        Vocoder->>infer_batch: "audio waveform"
    end
    
    infer_batch->>infer_process_fn: "generated audio segments"
    infer_process_fn->>infer_process_fn: "cross-fade and combine"
    infer_process_fn->>F5TTS_API: "final_wave, sample_rate, spectrogram"
    F5TTS_API->>Interface: "wav, sr, spec"
    Interface->>User: "Generated audio"
```

Sources: [src/f5_tts/api.py:98-149](), [src/f5_tts/infer/utils_infer.py:382-427](), [src/f5_tts/infer/utils_infer.py:433-580](), [src/f5_tts/infer/utils_infer.py:296-376]()

## Core Components

### Model and Vocoder Loading

The system supports loading F5-TTS and E2-TTS models from Hugging Face or local files, with two vocoder options: Vocos and BigVGAN.

```mermaid
classDiagram
    class F5TTS {
        +__init__(model, ckpt_file, vocab_file, ...)
        +transcribe(ref_audio, language)
        +export_wav(wav, file_wave, remove_silence)
        +export_spectrogram(spec, file_spec)
        +infer(ref_file, ref_text, gen_text, ...)
        -ema_model: CFM
        -vocoder: Vocoder
        -device: str
        -mel_spec_type: str
    }
    
    class load_model {
        +load_model(model_cls, model_cfg, ckpt_path, ...)
        +load_checkpoint(model, ckpt_path, device, ...)
    }
    
    class load_vocoder {
        +load_vocoder(vocoder_name, is_local, ...)
    }
    
    class CFM {
        +sample(cond, text, duration, steps, ...)
    }
    
    class Vocos {
        +decode(mel_spectrogram)
    }
    
    F5TTS --> load_model: "calls"
    F5TTS --> load_vocoder: "calls"
    load_model --> CFM: "returns"
    load_vocoder --> Vocos: "returns"
```

### Model Loading Process

The `load_model()` function handles model instantiation with the following steps:

1. **Tokenizer Setup**: `get_tokenizer(vocab_file, tokenizer)` for text processing
2. **Model Creation**: Instantiate `CFM` wrapper with transformer backbone (`DiT`, `UNetT`, or `MMDiT`)
3. **Checkpoint Loading**: `load_checkpoint()` loads and applies EMA weights
4. **Device Placement**: Automatically detects optimal device (CUDA, XPU, MPS, or CPU)

### Vocoder Loading Process

The `load_vocoder()` function supports two vocoder types:

| Vocoder | Model | Usage |
|---------|-------|-------|
| `vocos` | `charactr/vocos-mel-24khz` | Default high-quality vocoder |
| `bigvgan` | `nvidia/bigvgan_v2_24khz_100band_256x` | Alternative vocoder option |

Sources: [src/f5_tts/api.py:23-84](), [src/f5_tts/infer/utils_infer.py:104-143](), [src/f5_tts/infer/utils_infer.py:236-274](), [src/f5_tts/infer/utils_infer.py:188-231]()

### Text Processing

The text processing pipeline consists of several functions:

#### Text Chunking (`chunk_text`)
- **Function**: `chunk_text(text, max_chars=135)`
- **Purpose**: Splits long text into manageable chunks for processing
- **Algorithm**: Splits on punctuation followed by whitespace using regex pattern `r"(?<=[;:,.!?])\s+|(?<=[；：，。！？])"`
- **Smart Chunking**: Ensures chunks don't exceed `max_chars` while respecting sentence boundaries

#### Pinyin Conversion (`convert_char_to_pinyin`)
- **Function**: `convert_char_to_pinyin(text_list)`
- **Purpose**: Converts Chinese characters to pinyin representation
- **Integration**: Called within `infer_batch_process()` for each text chunk

#### Dynamic Chunk Sizing
The system calculates optimal chunk size based on reference audio duration:
```
max_chars = int(len(ref_text.encode("utf-8")) / (audio.shape[-1] / sr) * (22 - audio.shape[-1] / sr) * speed)
```

Sources: [src/f5_tts/infer/utils_infer.py:73-101](), [src/f5_tts/infer/utils_infer.py:402-403](), [src/f5_tts/infer/utils_infer.py:477-477]()

### Audio Processing

The audio processing pipeline includes several key functions:

#### Reference Audio Preprocessing (`preprocess_ref_audio_text`)
- **Function**: `preprocess_ref_audio_text(ref_audio_orig, ref_text, show_info=print)`
- **Features**:
  - Audio caching using MD5 hash to avoid reprocessing
  - Automatic silence detection and clipping using `silence.split_on_silence()`
  - Maximum 12-second audio length with intelligent clipping
  - Volume normalization and edge silence removal

#### Audio Normalization and Resampling
Within `infer_batch_process()`:
- **RMS Normalization**: Adjusts audio to target RMS level (default 0.1)
- **Resampling**: Converts to 24kHz target sample rate using `torchaudio.transforms.Resample`
- **Mono Conversion**: Converts multi-channel audio to mono

#### Cross-fade Processing
- **Function**: Implemented in `infer_batch_process()` lines 536-571
- **Algorithm**: Linear fade-out/fade-in with configurable duration
- **Purpose**: Seamlessly combines audio chunks to avoid artifacts

#### Post-processing (`remove_silence_for_generated_wav`)
- **Function**: `remove_silence_for_generated_wav(filename)`
- **Purpose**: Removes excessive silence from final generated audio
- **Parameters**: `min_silence_len=1000ms`, `silence_thresh=-50dB`

Sources: [src/f5_tts/infer/utils_infer.py:296-376](), [src/f5_tts/infer/utils_infer.py:452-462](), [src/f5_tts/infer/utils_infer.py:536-571](), [src/f5_tts/infer/utils_infer.py:585-594]()

### Automatic Speech Recognition (ASR)

The ASR subsystem uses OpenAI's Whisper model for automatic transcription:

#### ASR Pipeline (`initialize_asr_pipeline`, `transcribe`)
- **Model**: `openai/whisper-large-v3-turbo`
- **Initialization**: `initialize_asr_pipeline(device, dtype)` sets up pipeline
- **Transcription**: `transcribe(ref_audio, language=None)` processes audio
- **Parameters**: 
  - `chunk_length_s=30` for long audio processing
  - `batch_size=128` for efficiency
  - Automatic language detection or specified language

#### Caching System
- **Text Caching**: `_ref_text_cache` stores transcribed text by audio hash
- **Audio Caching**: `_ref_audio_cache` stores processed audio by MD5 hash
- **Performance**: Avoids redundant processing for repeated audio files

#### Integration Points
- Called automatically in `preprocess_ref_audio_text()` when `ref_text` is empty
- Cached results persist across inference calls
- Supports language specification for better accuracy

Sources: [src/f5_tts/infer/utils_infer.py:151-182](), [src/f5_tts/infer/utils_infer.py:35-36](), [src/f5_tts/infer/utils_infer.py:354-363]()

## Inference Parameters

The system provides several parameters to control the inference process:

### Core Parameters

| Parameter | Description | Default | Range/Notes |
|-----------|-------------|---------|-------------|
| `nfe_step` | Number of flow steps for ODE sampling | 32 | 4-64, higher = better quality |
| `cfg_strength` | Classifier-free guidance strength | 2.0 | Controls adherence to conditioning |
| `sway_sampling_coef` | Sway sampling coefficient | -1.0 | Advanced sampling parameter |
| `speed` | Speech speed factor | 1.0 | 0.3-2.0, affects generation speed |
| `fix_duration` | Fixed duration for output (seconds) | None | Optional duration constraint |
| `cross_fade_duration` | Duration of cross-fade between chunks | 0.15 | 0.0-1.0 seconds |
| `target_rms` | Target RMS for volume normalization | 0.1 | Audio loudness level |

### Model Configuration Parameters

| Parameter | Description | Default | Source |
|-----------|-------------|---------|---------|
| `target_sample_rate` | Output audio sample rate | 24000 | `utils_infer.py:52` |
| `n_mel_channels` | Mel spectrogram channels | 100 | `utils_infer.py:53` |
| `hop_length` | STFT hop length | 256 | `utils_infer.py:54` |
| `win_length` | STFT window length | 1024 | `utils_infer.py:55` |
| `n_fft` | FFT size | 1024 | `utils_infer.py:56` |
| `mel_spec_type` | Mel spectrogram type | "vocos" | `utils_infer.py:57` |
| `ode_method` | ODE solver method | "euler" | `utils_infer.py:60` |

### Parameter Usage in Gradio Interface

The Gradio interface exposes key parameters through sliders:
- **Speed Slider**: 0.3-2.0 range with 0.1 step
- **NFE Steps Slider**: 4-64 range with 2 step  
- **Cross-Fade Duration**: 0.0-1.0 seconds with 0.01 step
- **Seed Control**: 0 to 2^31-1 range for reproducibility

Sources: [src/f5_tts/infer/utils_infer.py:52-66](), [src/f5_tts/api.py:98-117](), [src/f5_tts/infer/infer_gradio.py:247-270]()

## User Interfaces

### Python API

The `F5TTS` class provides a programmatic interface for the inference system:

```python
f5tts = F5TTS(model="F5TTS_v1_Base")
wav, sr, spec = f5tts.infer(
    ref_file="reference.wav",
    ref_text="Reference audio text",
    gen_text="Text to be synthesized",
    file_wave="output.wav"
)
```

#### F5TTS Class Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `__init__()` | Initialize model and vocoder | `model`, `ckpt_file`, `vocab_file`, `device`, etc. |
| `infer()` | Generate speech from text | `ref_file`, `ref_text`, `gen_text`, inference params |
| `transcribe()` | Transcribe audio to text | `ref_audio`, `language=None` |
| `export_wav()` | Save audio to file | `wav`, `file_wave`, `remove_silence=False` |
| `export_spectrogram()` | Save spectrogram image | `spec`, `file_spec` |

Sources: [src/f5_tts/api.py:23-149]()

### Command Line Interface

The CLI supports both direct command-line arguments and TOML configuration files for complex use cases:

```bash
# Basic usage
f5-tts_infer-cli --model F5TTS_v1_Base \
  --ref_audio "reference.wav" \
  --ref_text "Reference text" \
  --gen_text "Text to generate"

# Using configuration file
f5-tts_infer-cli -c config.toml
```

#### CLI Arguments

| Argument | Purpose | Default |
|----------|---------|---------|
| `-c, --config` | Configuration file path | `basic/basic.toml` |
| `-m, --model` | Model name | From config |
| `-p, --ckpt_file` | Model checkpoint path | Auto-detected |
| `-v, --vocab_file` | Vocabulary file path | Auto-detected |
| `-r, --ref_audio` | Reference audio file | Required |
| `-s, --ref_text` | Reference text | Auto-transcribed |
| `-t, --gen_text` | Text to generate | Required |
| `-f, --gen_file` | Text file to generate | Overrides `--gen_text` |
| `-o, --output_dir` | Output directory | `tests` |
| `--save_chunk` | Save individual chunks | `false` |
| `--remove_silence` | Remove silence from output | `false` |

#### Multi-Voice Generation

The CLI supports multi-voice generation through TOML configuration:

```toml
[voices.speaker1]
ref_audio = "speaker1.wav"
ref_text = "Speaker 1 reference text"

[voices.speaker2]
ref_audio = "speaker2.wav"
ref_text = "Speaker 2 reference text"
```

Text uses voice tags: `[speaker1] Hello [speaker2] Hi there!`

Sources: [src/f5_tts/infer/infer_cli.py:35-177](), [src/f5_tts/infer/infer_cli.py:302-384]()

### Gradio Web Interface

The Gradio web interface provides an interactive experience with multiple tabs and advanced features:

```bash
# Launch the web interface
f5-tts_infer-gradio

# Launch with custom port and host
f5-tts_infer-gradio --port 7860 --host 0.0.0.0
```

#### Interface Components

```mermaid
graph TB
    subgraph "Gradio Interface Structure"
        app_main["Main App\n(gr.Blocks)"]
        
        subgraph "Tabs"
            app_tts["Basic TTS Tab\n(app_tts)"]
            app_multistyle["Multi-Style Tab\n(app_multistyle)"]
            app_chat["Voice Chat Tab\n(app_chat)"]
            app_credits["Credits Tab\n(app_credits)"]
        end
        
        subgraph "Core Functions"
            infer_fn["infer()\nline 133"]
            basic_tts_fn["basic_tts()\nline 276"]
            generate_multistyle_fn["generate_multistyle_speech()\nline 600"]
            chat_inference_fn["chat_model_inference()\nline 99"]
        end
        
        app_main --> app_tts
        app_main --> app_multistyle
        app_main --> app_chat
        app_main --> app_credits
        
        app_tts --> basic_tts_fn
        basic_tts_fn --> infer_fn
        
        app_multistyle --> generate_multistyle_fn
        generate_multistyle_fn --> infer_fn
        
        app_chat --> chat_inference_fn
    end
```

#### Tab Features

**Basic TTS Tab (`app_tts`)**:
- Reference audio upload with automatic transcription
- Text input with file upload support
- Advanced settings: seed control, speed, NFE steps, cross-fade duration
- Batch processing with chunk inference
- Spectrogram visualization

**Multi-Style Tab (`app_multistyle`)**:
- Support for up to 100 speech types/voices
- Dynamic speech type addition with `add_speech_type_btn`
- JSON-based voice configuration: `{"name": "Speaker1", "seed": -1, "speed": 1.0}`
- Text parsing with `parse_speechtypes_text()` function
- Cherry-pick interface for seed selection

**Voice Chat Tab (`app_chat`)**:
- Integration with Qwen2.5-3B-Instruct model
- Real-time voice conversation with TTS response
- Microphone input with automatic transcription
- Configurable system prompts
- Audio playback with autoplay

#### Model Loading Functions

| Function | Purpose | Model Types |
|----------|---------|-------------|
| `load_f5tts()` | Load F5-TTS v1 model | `DiT` architecture |
| `load_e2tts()` | Load E2-TTS model | `UNetT` architecture |
| `load_custom()` | Load custom model | Configurable architecture |

Sources: [src/f5_tts/infer/infer_gradio.py:212-336](), [src/f5_tts/infer/infer_gradio.py:372-693](), [src/f5_tts/infer/infer_gradio.py:728-931](), [src/f5_tts/infer/infer_gradio.py:65-92]()

### Socket Server for Streaming

For real-time applications, the system provides a socket-based streaming interface using `infer_batch_process()` with `streaming=True`:

```bash
# Start socket server
python src/f5_tts/socket_server.py

# Connect with client
python src/f5_tts/socket_client.py
```

#### Streaming Implementation

The streaming mode is implemented in `infer_batch_process()`:

```python
if streaming:
    for j in range(0, len(generated_wave), chunk_size):
        yield generated_wave[j : j + chunk_size], target_sample_rate
```

**Key Features**:
- **Chunk Size**: Configurable chunk size (default 2048 samples)
- **Real-time Processing**: Yields audio chunks as they are generated
- **Low Latency**: Minimal buffering for real-time applications
- **Same Quality**: Uses identical processing pipeline as batch mode

Sources: [src/f5_tts/infer/utils_infer.py:513-516](), [src/f5_tts/infer/utils_infer.py:449-450]()

## Advanced Features

### Chunk Inference

For generating long-form audio, the system automatically splits text into chunks, processes each separately, and then combines them with cross-fading:

```mermaid
flowchart TD
    subgraph "Chunk Inference Pipeline"
        input_text["Input Text\n(gen_text)"]
        
        subgraph "Text Processing"
            chunk_text_fn["chunk_text()\nmax_chars calculation"]
            text_chunks["Text Chunks\n[chunk1, chunk2, ...]"]
        end
        
        subgraph "Batch Processing"
            infer_batch_fn["infer_batch_process()"]
            thread_pool["ThreadPoolExecutor"]
        end
        
        subgraph "Per-Chunk Processing"
            process_batch["process_batch()\nlocal function"]
            convert_pinyin["convert_char_to_pinyin()"]
            model_sample["CFM.sample()"]
            vocoder_decode["vocoder.decode()"]
        end
        
        subgraph "Audio Combination"
            cross_fade["Cross-fade Algorithm\nlines 536-571"]
            final_audio["Final Audio\nnp.concatenate()"]
        end
        
        input_text --> chunk_text_fn
        chunk_text_fn --> text_chunks
        text_chunks --> infer_batch_fn
        infer_batch_fn --> thread_pool
        thread_pool --> process_batch
        process_batch --> convert_pinyin
        convert_pinyin --> model_sample
        model_sample --> vocoder_decode
        vocoder_decode --> cross_fade
        cross_fade --> final_audio
    end
```

#### Cross-fade Algorithm

The cross-fade implementation uses linear interpolation:

```python
# Calculate cross-fade samples
cross_fade_samples = int(cross_fade_duration * target_sample_rate)
cross_fade_samples = min(cross_fade_samples, len(prev_wave), len(next_wave))

# Linear fade out/in
fade_out = np.linspace(1, 0, cross_fade_samples)
fade_in = np.linspace(0, 1, cross_fade_samples)

# Apply cross-fade
cross_faded_overlap = prev_overlap * fade_out + next_overlap * fade_in
```

Sources: [src/f5_tts/infer/utils_infer.py:73-101](), [src/f5_tts/infer/utils_infer.py:402-403](), [src/f5_tts/infer/utils_infer.py:526-534](), [src/f5_tts/infer/utils_infer.py:536-571]()

### Multi-Style/Speaker Generation

The system supports switching between different voices within a single generation using two methods:

#### CLI Multi-Voice Configuration

Uses TOML configuration with voice markers in the text:

```toml
# Example configuration
model = "F5TTS_v1_Base"
ref_audio = "main.flac"
ref_text = "Main voice reference text"

[voices.second_voice]
ref_audio = "second.flac"
ref_text = "Second voice reference text"
```

Text format: `[main] This is spoken in the main voice. [second_voice] This is spoken in the second voice.`

#### Gradio Multi-Style Interface

Uses JSON-based voice configuration parsed by `parse_speechtypes_text()`:

**Simple Format**: `{Regular} Hello {Surprised} What?`

**Advanced Format**: `{"name": "Speaker1", "seed": 123, "speed": 1.2} Hello there!`

#### Multi-Style Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant parse_fn as "parse_speechtypes_text()"
    participant generate_fn as "generate_multistyle_speech()"
    participant infer_fn as "infer() function"
    
    User->>parse_fn: "Input text with voice markers"
    parse_fn->>parse_fn: "Regex split on {markers}"
    parse_fn->>generate_fn: "List of segments with voice info"
    
    loop "For each segment"
        generate_fn->>generate_fn: "Match voice to audio reference"
        generate_fn->>infer_fn: "Generate audio for segment"
        infer_fn->>generate_fn: "Audio segment"
    end
    
    generate_fn->>generate_fn: "np.concatenate(segments)"
    generate_fn->>User: "Combined multi-voice audio"
```

The `parse_speechtypes_text()` function uses regex pattern `r"(\{.*?\})"` to split text and extract voice configurations.

Sources: [src/f5_tts/infer/infer_cli.py:317-334](), [src/f5_tts/infer/infer_gradio.py:338-369](), [src/f5_tts/infer/infer_gradio.py:600-679]()

### Speech Editing

The system includes a speech editing capability that allows modifying existing audio by changing part of the transcript:

```bash
python src/f5_tts/infer/speech_edit.py
```

This feature enables:
- **Partial Audio Replacement**: Modify specific portions of existing audio
- **Seamless Integration**: Maintains original audio quality and characteristics
- **Transcript-Based Editing**: Edit by modifying the text transcript

### Voice Chat Integration

The Gradio interface includes a voice chat system that combines LLM and TTS:

#### Chat Model Integration

```mermaid
graph LR
    subgraph "Voice Chat Pipeline"
        user_input["User Input\n(Audio/Text)"]
        transcribe_step["transcribe()\nif audio input"]
        chat_model["chat_model_inference()\nQwen2.5-3B-Instruct"]
        tts_step["infer()\nF5-TTS Generation"]
        audio_output["Audio Output\nwith autoplay"]
        
        user_input --> transcribe_step
        transcribe_step --> chat_model
        chat_model --> tts_step
        tts_step --> audio_output
    end
```

#### Supported Chat Models

| Model | Description | Usage |
|-------|-------------|-------|
| `Qwen/Qwen2.5-3B-Instruct` | Default chat model | General conversation |
| `microsoft/Phi-4-mini-instruct` | Alternative model | Lighter inference |

#### Chat Functions

- **`load_chat_model()`**: Loads HuggingFace chat models with auto device mapping
- **`chat_model_inference()`**: Generates text responses using chat template
- **`process_audio_input()`**: Handles microphone input and transcription
- **`generate_audio_response()`**: Converts LLM response to speech

Sources: [src/f5_tts/infer/infer_gradio.py:746-760](), [src/f5_tts/infer/infer_gradio.py:837-887](), [src/f5_tts/infer/infer_gradio.py:99-118]()

## Deployment Options

For production deployment, the system supports:

1. **Docker containers** with pre-configured environments
2. **Triton Inference Server and TensorRT-LLM** for optimized inference

The optimized deployments show significant performance improvements, with the Triton+TRT-LLM solution achieving a Real-Time Factor (RTF) of 0.0394 compared to 0.1467 for the PyTorch implementation.

Sources: [README.md:98-123]()

## Best Practices and Troubleshooting

For optimal results, consider these recommendations:

1. Use reference audio less than 12 seconds with proper silence at the end
2. Use uppercase letters for spelling out acronyms (e.g., "K.F.C.")
3. Add spaces or punctuation to introduce pauses
4. Ensure English punctuation has a space after it for proper chunking
5. Preprocess numbers to Chinese letters if they should be read in Chinese
6. Check for ffmpeg installation if output is silent
7. Try turning off `use_ema` with early-stage finetuned checkpoints

Sources: [src/f5_tts/infer/README.md:7-18]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo m-bain/whisperX · page 8 Examples and Tutorials · fetched 2026-11-19 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EXAMPLES.md](EXAMPLES.md)
- [README.md](README.md)

</details>



This page provides practical examples demonstrating WhisperX usage for common scenarios. Examples cover both command-line and Python API interfaces, showing basic transcription, multilingual processing, speaker diarization, and memory management patterns.

For comprehensive parameter documentation, see [Command Line Interface](#5.1) and [Python API](#5.2). For system architecture details, see [Core Components](#3).

## Basic Transcription Workflows

### Simple Transcription

The most basic usage transcribes an audio file using default settings (small model, automatic language detection):

```bash
whisperx path/to/audio.wav
```

This executes the full pipeline: VAD-based segmentation, batched Whisper transcription, and forced alignment. The default output is saved as `path/to/audio.{format}` in multiple formats.

**Sources:** [README.md:124-127](), [whisperx/transcribe.py:20-37]()

### Model Selection and Device Configuration

Different model sizes offer trade-offs between accuracy and resource usage:

```bash
# Large model for maximum accuracy
whisperx path/to/audio.wav --model large-v2 --batch_size 4

# CPU-only execution
whisperx path/to/audio.wav --compute_type int8 --device cpu

# Custom alignment model for improved timestamp accuracy
whisperx path/to/audio.wav --model large-v2 \
    --align_model WAV2VEC2_ASR_LARGE_LV60K_960H \
    --batch_size 4
```

The `--compute_type` parameter controls precision: `float16` for GPU (default), `int8` for lower memory usage or CPU execution.

**Sources:** [README.md:136-140](), [whisperx/transcribe.py:29-37]()

## Multilingual Transcription

### Language-Specific Processing

WhisperX automatically selects language-specific alignment models based on detected or specified language using `load_align_model` and `align` functions.

```mermaid
flowchart TD
    A["Audio Input"] --> B["whisperx.load_model()"]
    B --> C["FasterWhisperPipeline.transcribe()"]
    C --> D{"Language\nDetected?"}
    D -->|"en/fr/de/es/it"| E["TorchAudio\nPipeline Models"]
    D -->|"Other (30+ langs)"| F["HuggingFace\nAlign Models"]
    E --> G["whisperx.alignment.load_align_model()"]
    F --> G
    G --> H["whisperx.alignment.align()"]
    H --> I["Word-level\nTimestamps"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

**Figure 1: Language-Specific Model Selection Pipeline**

**Sources:** [README.md:149-155](), [whisperx/transcribe.py:168-187](), [whisperx/alignment.py:18-20]()

### Supported Languages Examples

#### French Transcription
```bash
whisperx --model large --language fr examples/sample_fr_01.wav
```

#### German Transcription
```bash
whisperx --model large --language de examples/sample_de_01.wav
```

#### Italian Transcription
```bash
whisperx --model large --language it examples/sample_it_01.wav
```

#### Japanese Transcription
```bash
whisperx --model large --language ja examples/sample_ja_01.wav
```

The `--language` parameter forces a specific language, bypassing automatic detection. For optimal accuracy with non-English languages, use `--model large` or `--model large-v2`.

**Sources:** [EXAMPLES.md:12-37](), [whisperx/transcribe.py:70-86]()

### Alignment Model Availability

| Language | Code | Default Alignment Model Source |
|----------|------|--------------------------------|
| English | en | WAV2VEC2_ASR_LARGE_LV60K_960H |
| French | fr | VOXPOPULI_ASR_BASE_10K_FR |
| German | de | VOXPOPULI_ASR_BASE_10K_DE |
| Spanish | es | VOXPOPULI_ASR_BASE_10K_ES |
| Italian | it | VOXPOPULI_ASR_BASE_10K_IT |
| Japanese | ja | jonatasgrosman/wav2vec2-large-xlsr-53-japanese |
| Chinese | zh | jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn |
| Dutch | nl | jonatasgrosman/wav2vec2-large-xlsr-53-dutch |

**Sources:** [README.md:152-154](), [EXAMPLES.md:7](), [whisperx/alignment.py:18-50]()

## Advanced Features

### Speaker Diarization

Speaker diarization assigns speaker labels to words and segments, requiring HuggingFace authentication for the `pyannote/speaker-diarization-community-1` model.

```bash
# Basic diarization
whisperx path/to/audio.wav --model large-v2 --diarize \
    --hf_token YOUR_HF_TOKEN

# With known speaker count
whisperx path/to/audio.wav --model large-v2 --diarize \
    --min_speakers 2 --max_speakers 2 \
    --hf_token YOUR_HF_TOKEN

# With word highlighting in subtitles
whisperx path/to/audio.wav --model large-v2 --diarize \
    --highlight_words True --hf_token YOUR_HF_TOKEN
```

**Sources:** [README.md:114-117](), [README.md:141-143](), [whisperx/transcribe.py:60-66](), [whisperx/transcribe.py:207-233]()

### Processing Pipeline with Optional Stages

```mermaid
flowchart LR
    subgraph "Stage 1: ASR"
        A1["whisperx.audio.load_audio()"] --> A2["whisperx.load_model()"]
        A2 --> A3["FasterWhisperPipeline.transcribe()"]
        A3 --> A4["TranscriptionResult"]
    end
    
    subgraph "Stage 2: Alignment"
        B1["whisperx.alignment.load_align_model()"] --> B2["whisperx.alignment.align()"]
        B2 --> B3["AlignedTranscriptionResult"]
    end
    
    subgraph "Stage 3: Diarization"
        C1["whisperx.diarize.DiarizationPipeline()"] --> C2["whisperx.diarize.assign_word_speakers()"]
        C2 --> C3["Result with Speaker Labels"]
    end
    
    subgraph "Output"
        D1["whisperx.utils.get_writer()"] --> D2["ResultWriter.write_result()"]
        D2 --> D3["SRT/VTT/JSON/TXT"]
    end
    
    A4 -->|"--no_align False"| B1
    A4 -.->|"--no_align True"| D1
    B3 -->|"--diarize True"| C1
    B3 -.->|"--diarize False"| D1
    C3 --> D1
    
    style A3 fill:#f9f9f9
    style B2 fill:#f9f9f9
    style C2 fill:#f9f9f9
```

**Figure 2: Optional Stage Processing Flow**

**Sources:** [whisperx/transcribe.py:124-237](), [whisperx/asr.py:25-30](), [whisperx/alignment.py:120-130]()

## Python API Usage

### Complete Pipeline Example

The following example demonstrates the full three-stage pipeline with explicit memory management using `gc.collect()` and `torch.cuda.empty_cache()`.

```python
import whisperx
import gc
import torch

device = "cuda"
audio_file = "audio.mp3"
batch_size = 16 
compute_type = "float16" 

# 1. Transcribe with batched whisper
model = whisperx.load_model("large-v2", device, compute_type=compute_type)
audio = whisperx.load_audio(audio_file)
result = model.transcribe(audio, batch_size=batch_size)

# Free GPU memory
gc.collect(); torch.cuda.empty_cache(); del model

# 2. Align whisper output
model_a, metadata = whisperx.load_align_model(
    language_code=result["language"], 
    device=device
)
result = whisperx.align(
    result["segments"], 
    model_a, 
    metadata, 
    audio, 
    device, 
    return_char_alignments=False
)

# Free GPU memory
gc.collect(); torch.cuda.empty_cache(); del model_a

# 3. Assign speaker labels
from whisperx.diarize import DiarizationPipeline
diarize_model = DiarizationPipeline(use_auth_token=YOUR_HF_TOKEN, device=device)
diarize_segments = diarize_model(audio)
result = whisperx.assign_word_speakers(diarize_segments, result)
```

**Sources:** [README.md:166-209](), [whisperx/transcribe.py:159-205]()

### Module Import Pattern

WhisperX uses a lazy import pattern in `__init__.py` to expose core functions.

```mermaid
flowchart TD
    A["import whisperx"] --> B["whisperx/__init__.py"]
    B --> C["load_model()"]
    B --> D["load_audio()"]
    B --> E["load_align_model()"]
    B --> F["align()"]
    B --> G["assign_word_speakers()"]
    
    C --> H["whisperx.asr.load_model()"]
    D --> I["whisperx.audio.load_audio()"]
    E --> J["whisperx.alignment.load_align_model()"]
    F --> K["whisperx.alignment.align()"]
    G --> L["whisperx.diarize.assign_word_speakers()"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

**Figure 3: Python API Import Hierarchy**

**Sources:** [whisperx/__init__.py:1-25](), [README.md:167-169]()

## Memory Management Patterns

### GPU Memory Optimization Strategies

The recommended workflow involves loading one model type at a time and purging memory between stages.

```mermaid
flowchart TB
    subgraph "Memory Management Workflow"
        A["Load ASR Model"] --> B["FasterWhisperPipeline.transcribe()"]
        B --> C["Delete Model\ndel model"]
        C --> D["gc.collect()"]
        D --> E["torch.cuda.empty_cache()"]
        E --> F["Load Align Model"]
        F --> G["whisperx.alignment.align()"]
        G --> H["Delete Align Model\ndel model_a"]
        H --> I["gc.collect()"]
        I --> J["torch.cuda.empty_cache()"]
        J --> K["Load DiarizationPipeline"]
        K --> L["diarize_model(audio)"]
    end
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
    style J fill:#f9f9f9
```

**Figure 4: Sequential Model Loading with Memory Cleanup**

**Sources:** [README.md:187-197](), [whisperx/transcribe.py:159-205]()

### Reducing Memory Requirements

Multiple strategies can reduce GPU memory usage:

| Strategy | Parameter | Impact |
|----------|-----------|--------|
| Reduce batch size | `--batch_size 4` | Lower peak memory during ASR |
| Smaller model | `--model base` | Lower constant memory footprint |
| Lower precision | `--compute_type int8` | Lower constant memory (GPU/CPU) |
| Skip alignment | `--no_align` | Avoids loading alignment model |
| CPU execution | `--device cpu` | Offloads processing to system RAM |

**Sources:** [README.md:223-227](), [whisperx/transcribe.py:29-37]()

## Output Format Examples

### Multiple Format Generation

The `ResultWriter` hierarchy handles formatting transcription results into various files.

```bash
# Generate all formats
whisperx path/to/audio.wav --output_format all

# Specific formats
whisperx path/to/audio.wav --output_format srt
whisperx path/to/audio.wav --output_format json
```

Available formats: `srt`, `vtt`, `txt`, `tsv`, `json`, `aud` (Audacity).

**Sources:** [README.md:127](), [whisperx/transcribe.py:34](), [whisperx/utils.py:12-19]()

### Subtitle Formatting Options

WhisperX provides control over subtitle aesthetics and structure:

```bash
# Word highlighting in subtitles (adds <u> tags)
whisperx path/to/audio.wav --highlight_words True

# Line width control (standard for broadcasting)
whisperx path/to/audio.wav --max_line_width 42 --max_line_count 2
```

**Sources:** [README.md:122-125](), [whisperx/transcribe.py:115-122]()

## Troubleshooting Common Issues

### Language Detection and Constraints

If automatic language detection fails or if using specific model variants:

```bash
# Force specific language (bypass detection)
whisperx path/to/audio.wav --language en --model large-v2

# English-only model constraint (will warn if --language is not en)
whisperx path/to/audio.wav --model small.en --language fr
```

**Sources:** [whisperx/transcribe.py:70-83]()

### Missing Alignment Models

If alignment fails for a language not in the default list, you must specify a phoneme-based ASR model from the HuggingFace model hub.

```bash
whisperx path/to/audio.wav --language <lang> --align_model <hf_model_id>
```

**Sources:** [EXAMPLES.md:10](), [README.md:154]()

---


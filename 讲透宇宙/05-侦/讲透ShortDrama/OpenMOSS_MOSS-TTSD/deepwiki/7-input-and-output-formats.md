<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTSD · page 7 Input and Output Formats · fetched 2026-11-12 -->

# Input and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generation_utils.py
- inference.py

</details>



This document provides comprehensive specifications for the input and output formats used by MOSS-TTSD. Understanding these formats is essential for using the system effectively, whether through local inference, streaming, API calls, or the podcast generation pipeline.

The MOSS-TTSD system processes structured JSONL input files containing dialogue text and reference audio, then generates high-quality spoken dialogue audio files. All system components share these common format specifications.

For usage examples with specific interfaces, see [Local Batch Inference](#2.1), [Streaming Inference](#2.2), [Web Interface](#2.3), and [API Batch Processing](#2.4).

## Input and Output Processing Flow

The following diagram shows how input formats flow through the system to produce output audio, mapping Natural Language concepts to Code Entity Space.

**Diagram: Input Processing Pipeline and Code Entities**

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        JSONL["JSONL File<br/>dialogue + metadata"]
        RefAudio["Reference Audio<br/>10-20s WAV files"]
        TextContent["Dialogue Text<br/>[S1]-[S5] tags"]
    end
    
    subgraph "Code Entity Space (generation_utils.py)"
        streaming_jsonl_reader["streaming_jsonl_reader()<br/>Iterates lines"]
        prepare_sample["prepare_sample()<br/>Resolves paths & norms"]
        normalize_text["normalize_text()<br/>Cleans punctuation/tags"]
        run_infer_batch["run_infer_batch()<br/>Executes model inference"]
    end
    
    subgraph "Model Processing (AutoModel/AutoProcessor)"
        Encode["AutoProcessor.audio_tokenizer.encode()<br/>Audio to Tokens"]
        Generate["AutoModel.generate()<br/>Predicts Delay Pattern Tokens"]
        Decode["AutoProcessor.audio_tokenizer.decode()<br/>Tokens to Waveform"]
    end
    
    subgraph "Output Space"
        WAVFiles["WAV Audio Files<br/>32kHz mono"]
        JSONLOut["Output JSONL<br/>Metadata + relative paths"]
    end
    
    JSONL --> streaming_jsonl_reader
    RefAudio --> prepare_sample
    TextContent --> normalize_text
    
    streaming_jsonl_reader --> prepare_sample
    normalize_text --> prepare_sample
    prepare_sample --> run_infer_batch
    
    run_infer_batch --> Encode
    Encode --> Generate
    Generate --> Decode
    
    Decode --> WAVFiles
    run_infer_batch --> JSONLOut
```

**Sources:** [generation_utils.py:12-76](), [generation_utils.py:79-108](), [inference.py:115-179]()

## JSONL Input Specifications

MOSS-TTSD accepts input in JSONL (JSON Lines) format. The system supports two distinct formats to accommodate different speaker reference styles. For details, see [JSONL Input Specifications](#7.1).

### Format 1: Separate Speaker Audio References
This format provides individual reference audio files for each speaker (up to 5), allowing precise control over voice characteristics.

```json
{
  "base_path": "/path/to/audio/files",
  "text": "[S1]Speaker 1 dialogue content[S2]Speaker 2 dialogue content",
  "prompt_audio_speaker1": "spk1.wav",
  "prompt_text_speaker1": "Transcript for speaker 1",
  "prompt_audio_speaker2": "spk2.wav",
  "prompt_text_speaker2": "Transcript for speaker 2"
}
```

### Format 2: Shared Audio Reference
This format uses a single audio file containing multiple speakers, with speaker tags in the reference text.

```json
{
  "base_path": "/path/to/audio/files",
  "text": "[S1]Dialogue content[S2]Response",
  "prompt_audio": "shared_reference.wav",
  "prompt_text": "[S1]Ref text 1[S2]Ref text 2"
}
```

### Path Resolution Logic
The system uses `_resolve_path` to handle file locations. If a `base_path` is provided in the JSONL, relative paths for `prompt_audio` are resolved against it [generation_utils.py:129-135](). All output paths in the resulting JSONL are converted to absolute paths using `_to_abs_path_str` [generation_utils.py:111-127]().

**Sources:** [generation_utils.py:129-149](), [inference.py:134-149]()

## Reference Audio Requirements

Reference audio files provide voice characteristics for zero-shot voice cloning. The quality and properties of these files directly impact generation quality. For details, see [Reference Audio Requirements](#7.2).

### Audio Format Specifications

| Property | Requirement | Code Reference |
|----------|-------------|----------------|
| **Target Sample Rate** | 32,000 Hz | [inference.py:22]() |
| **Channels** | Mono | [generation_utils.py:220]() |
| **Duration** | 10-20s (Recommended) | - |
| **Format** | WAV (Recommended) | [generation_utils.py:7]() |

### Resampling and Normalization
The system can automatically resample prompt audios. If the `--sample_rate_normalize` flag is used in `inference.py`, the system identifies the lowest sample rate among prompts and resamples accordingly [inference.py:210-214]().

**Diagram: Audio Data Flow in prepare_sample**

```mermaid
flowchart LR
    subgraph "Input Audio"
        RawWav["Raw WAV File<br/>(Any SR)"]
    end

    subgraph "prepare_sample() logic"
        Load["torchaudio.load()<br/>generation_utils.py"]
        Resample["torchaudio.transforms.Resample()<br/>To 32kHz"]
        Norm["Sample Rate Normalization<br/>(Optional flag)"]
    end

    subgraph "Model Input"
        Tensor["Float32 Tensor<br/>[1, T]"]
    end

    RawWav --> Load
    Load --> Resample
    Resample --> Norm
    Norm --> Tensor
```

**Sources:** [inference.py:141-149](), [inference.py:210-214]()

## Speaker Tags and Text Formatting

MOSS-TTSD uses speaker tags to control voice switching and specific tokens for non-speech sounds. For details, see [Speaker Tags and Text Formatting](#7.3).

### Speaker Tag Syntax
Speaker tags follow a strict bracket notation: `[S1]`, `[S2]`, `[S3]`, `[S4]`, `[S5]`. The `normalize_text` function automatically converts numeric shorthand like `[1]` into the standard `[S1]` format [generation_utils.py:13]().

### Text Normalization Rules
The `normalize_text` function in `generation_utils.py` performs several critical cleanup steps:
1. **Symbol Cleanup**: Removes decorative characters like `【】《》（）` [generation_utils.py:15-28]().
2. **Laughter Conversion**: Converts "哈哈哈" to `[笑]` and English "hahaha" to `[laugh]` [generation_utils.py:29-30]().
3. **Punctuation Standardization**: Maps various ellipsis and dash styles (e.g., `——`, `...`, `…`) to commas [generation_utils.py:32-38]().
4. **Internal Punctuation Mapping**: Maps full-width colons and semicolons to commas [generation_utils.py:40-43]().
5. **Tag Merging**: The `_merge_consecutive_speaker_tags` function ensures that if a speaker has multiple consecutive text blocks, they are merged into a single segment to prevent redundant model prompts [generation_utils.py:155-176]().

### Output Formats
The system outputs audio primarily in **WAV** format. In `inference.py`, generated audio is saved to the directory specified by `--save_dir` [inference.py:125-130](). An `output.jsonl` (or rank-specific files in multi-GPU mode) is generated, containing the mapping between input IDs and the generated audio file paths [inference.py:132-178]().

**Sources:** [generation_utils.py:12-76](), [generation_utils.py:155-176](), [inference.py:125-132]()

---


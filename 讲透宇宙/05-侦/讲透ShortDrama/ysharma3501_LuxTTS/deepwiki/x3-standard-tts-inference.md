<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · extra page Standard TTS Inference · fetched 2026-11-12 -->

# Standard TTS Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- zipvoice/bin/infer_zipvoice.py

</details>



## Purpose and Scope

This page documents `infer_zipvoice.py`, the primary command-line script for single-speaker voice cloning and text-to-speech generation using ZipVoice models. This script provides both simple inference for evaluation and optimized inference with text chunking, batch processing, and audio post-processing for production use cases.

For multi-speaker conversational TTS, see [Dialog TTS Inference](#3.2.2). For cross-platform deployment with ONNX Runtime, see [ONNX Runtime Inference](#3.2.3). For the high-level Python API wrapper, see [LuxTTS API Reference](#3.1).

**Sources:** [zipvoice/bin/infer_zipvoice.py:1-62](), [README.md:1-135]()

---

## Overview

The `infer_zipvoice.py` script generates speech by cloning a voice from a prompt audio file and synthesizing target text in that voice. It supports both ZipVoice (16-step, high quality) and ZipVoice-Distill (8-step, faster) models, with automatic model downloading from HuggingFace Hub if no local model is specified.

The script operates in two primary modes:
1. **Single sentence inference**: Generate speech for a single text using command-line arguments
2. **Batch inference**: Process multiple sentences from a TSV file

**Sources:** [zipvoice/bin/infer_zipvoice.py:18-61](), [zipvoice/bin/infer_zipvoice.py:101-106]()

---

## Model Support

### Supported Model Variants

| Model Name | Steps | Guidance Scale | Use Case |
|------------|-------|----------------|----------|
| `zipvoice` | 16 | 1.0 | Maximum quality |
| `zipvoice_distill` | 8 | 3.0 | Balanced speed/quality |

The model variant is specified using the `--model-name` parameter. Each model has default sampling parameters optimized for its architecture.

**Sources:** [zipvoice/bin/infer_zipvoice.py:114-119](), [zipvoice/bin/infer_zipvoice.py:732-748]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Input"
        CLI["Command-Line Arguments"]
        TSV["test.tsv<br/>(batch mode)"]
        PROMPT_WAV["Prompt Audio File"]
        PROMPT_TEXT["Prompt Transcription"]
        TARGET_TEXT["Target Text"]
    end
    
    subgraph "main Function"
        PARSER["get_parser()"]
        LOAD_MODEL["Load Model<br/>ZipVoice/ZipVoiceDistill"]
        LOAD_VOCODER["get_vocoder()"]
        LOAD_TOKENIZER["Load Tokenizer<br/>Emilia/LibriTTS/Espeak/Simple"]
        FEAT_EXT["VocosFbank"]
    end
    
    subgraph "Processing Functions"
        GEN_SENT["generate_sentence()"]
        GEN_RAW["generate_sentence_raw_evaluation()"]
        GEN_LIST["generate_list()"]
    end
    
    subgraph "Core Operations"
        LOAD["load_prompt_wav()"]
        SILENCE["remove_silence()"]
        RMS["rms_norm()"]
        CHUNK["chunk_tokens_punctuation()"]
        BATCH["batchify_tokens()"]
        SAMPLE["model.sample()"]
        DECODE["vocoder.decode()"]
        CONCAT["cross_fade_concat()"]
    end
    
    subgraph "Output"
        WAV["Generated WAV File"]
        METRICS["Performance Metrics<br/>(RTF, timing)"]
    end
    
    CLI --> PARSER
    TSV --> GEN_LIST
    
    PARSER --> LOAD_MODEL
    PARSER --> LOAD_VOCODER
    PARSER --> LOAD_TOKENIZER
    PARSER --> FEAT_EXT
    
    LOAD_MODEL --> GEN_SENT
    LOAD_MODEL --> GEN_RAW
    LOAD_MODEL --> GEN_LIST
    
    PROMPT_WAV --> LOAD
    LOAD --> SILENCE
    SILENCE --> RMS
    RMS --> FEAT_EXT
    
    PROMPT_TEXT --> CHUNK
    TARGET_TEXT --> CHUNK
    CHUNK --> BATCH
    BATCH --> SAMPLE
    
    SAMPLE --> DECODE
    DECODE --> CONCAT
    
    GEN_SENT --> WAV
    GEN_SENT --> METRICS
    GEN_LIST --> WAV
    GEN_LIST --> METRICS
```

**Diagram: Standard TTS Inference Data Flow**

This diagram shows the complete processing pipeline from input to output, mapping to specific functions in the codebase.

**Sources:** [zipvoice/bin/infer_zipvoice.py:721-893](), [zipvoice/bin/infer_zipvoice.py:437-641]()

---

## Usage Modes

### Single Sentence Inference

Generate speech for a single text prompt:

```bash
python3 -m zipvoice.bin.infer_zipvoice \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "I am a prompt." \
    --text "I am a sentence." \
    --res-wav-path result.wav
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:29-36]()

### Batch Inference from TSV

Process multiple sentences from a TSV file:

```bash
python3 -m zipvoice.bin.infer_zipvoice \
    --model-name zipvoice \
    --test-list test.tsv \
    --res-dir results
```

The TSV file format is: `{wav_name}\t{prompt_transcription}\t{prompt_wav}\t{text}` with one entry per line.

**Sources:** [zipvoice/bin/infer_zipvoice.py:38-49](), [zipvoice/bin/infer_zipvoice.py:162-168]()

### TensorRT Acceleration

Enable TensorRT optimization for faster inference:

```bash
python3 -m zipvoice.bin.infer_zipvoice \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "I am a prompt." \
    --text "I am a sentence." \
    --res-wav-path result.wav \
    --trt-engine-path models/zipvoice_distill_onnx_trt/fm_decoder.fp16.plan
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:52-61](), [zipvoice/bin/infer_zipvoice.py:293-297](), [zipvoice/bin/infer_zipvoice.py:829-830]()

---

## Generation Modes

### Optimized Mode (Default)

The `generate_sentence()` function [zipvoice/bin/infer_zipvoice.py:437-641]() provides production-quality generation with the following optimizations:

1. **Silence removal**: Removes edge and long silences from prompt audio, adds 200ms trailing silence
2. **Text chunking**: Splits long text at punctuation boundaries to maintain ~25 second chunks
3. **Batch processing**: Groups chunks into batches respecting `max_duration` constraint
4. **Cross-fade concatenation**: Merges chunks with 100ms fade to avoid artifacts
5. **Punctuation normalization**: Adds punctuation to prompt and target text if missing

```mermaid
graph LR
    INPUT["Input Text"]
    PUNCT["add_punctuation()"]
    TOKENIZE["Tokenize to Strings"]
    CHUNK["chunk_tokens_punctuation()"]
    BATCH["batchify_tokens()"]
    SAMPLE["model.sample() (batched)"]
    DECODE["vocoder.decode()"]
    CONCAT["cross_fade_concat()"]
    OUTPUT["Final WAV"]
    
    INPUT --> PUNCT
    PUNCT --> TOKENIZE
    TOKENIZE --> CHUNK
    CHUNK --> BATCH
    BATCH --> SAMPLE
    SAMPLE --> DECODE
    DECODE --> CONCAT
    CONCAT --> OUTPUT
```

**Diagram: Optimized Generation Pipeline**

**Sources:** [zipvoice/bin/infer_zipvoice.py:437-641](), [zipvoice/bin/infer_zipvoice.py:528-540](), [zipvoice/bin/infer_zipvoice.py:616-621]()

### Raw Evaluation Mode

The `generate_sentence_raw_evaluation()` function [zipvoice/bin/infer_zipvoice.py:315-434]() provides unprocessed inference for benchmarking:

- Directly feeds prompt and text to the model without preprocessing
- No text chunking or batch processing
- No silence removal or cross-fading
- Useful for evaluating raw model performance

Enable with `--raw-evaluation True` (only valid with `--test-list`).

**Sources:** [zipvoice/bin/infer_zipvoice.py:315-434](), [zipvoice/bin/infer_zipvoice.py:268-273](), [zipvoice/bin/infer_zipvoice.py:694-695]()

---

## Text Processing Pipeline

### Prompt Audio Preprocessing

The prompt audio undergoes several preprocessing steps:

| Step | Function | Purpose |
|------|----------|---------|
| Load | `load_prompt_wav()` | Load and resample audio to target sampling rate |
| Silence removal | `remove_silence()` | Remove edge and long silences, add 200ms trail |
| RMS normalization | `rms_norm()` | Normalize audio volume to target RMS |
| Feature extraction | `VocosFbank.extract()` | Extract acoustic features (fbank) |

**Prompt duration warnings:**
- Duration > 20s: Warning issued, slower inference expected
- Duration > 10s: Warning issued, may affect quality
- Recommended: 1-3 seconds

**Sources:** [zipvoice/bin/infer_zipvoice.py:496-523](), [zipvoice/utils/infer.py]()

### Text Chunking

Long text is automatically chunked to maintain optimal batch sizes:

1. **Token-level chunking**: Text tokenized to string tokens preserving punctuation
2. **Duration estimation**: Token duration estimated from prompt duration and speed
3. **Max tokens calculation**: `max_tokens = (25 - prompt_duration) / token_duration`
4. **Punctuation-aware splitting**: `chunk_tokens_punctuation()` splits at punctuation marks

```python
# Example chunking logic (simplified)
token_duration = (prompt_duration) / (len(prompt_tokens) * speed)
max_tokens = int((25 - prompt_duration) / token_duration)
chunked_tokens = chunk_tokens_punctuation(tokens, max_tokens=max_tokens)
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:535-540](), [zipvoice/utils/infer.py]()

### Batch Formation

The `batchify_tokens()` function groups text chunks into batches:

- Respects `max_duration` parameter (default: 100 seconds)
- Accounts for both prompt duration and generated audio duration
- Returns batch indices to maintain original sequence order
- Enables parallel processing of multiple chunks

**Sources:** [zipvoice/bin/infer_zipvoice.py:546-549](), [zipvoice/utils/infer.py]()

---

## Command-Line Parameters

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | `zipvoice` | Model variant: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | str | None | Local model directory (downloads from HF if None) |
| `--checkpoint-name` | str | `model.pt` | Checkpoint filename in model directory |
| `--vocoder-path` | str | None | Vocoder checkpoint path (uses Vocos 24kHz if None) |
| `--tokenizer` | str | `emilia` | Tokenizer: `emilia`, `libritts`, `espeak`, `simple` |
| `--lang` | str | `en-us` | Language for espeak tokenizer |

**Sources:** [zipvoice/bin/infer_zipvoice.py:108-160]()

### Input/Output Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--test-list` | str | None | TSV file with batch inputs |
| `--prompt-wav` | str | None | Prompt audio file path |
| `--prompt-text` | str | None | Prompt transcription |
| `--text` | str | None | Text to synthesize |
| `--res-dir` | str | `results` | Output directory for batch mode |
| `--res-wav-path` | str | `result.wav` | Output file for single mode |

**Sources:** [zipvoice/bin/infer_zipvoice.py:162-209]()

### Sampling Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--guidance-scale` | float | Model-specific | Classifier-free guidance scale (1.0 for ZipVoice, 3.0 for Distill) |
| `--num-step` | int | Model-specific | Sampling steps (16 for ZipVoice, 8 for Distill) |
| `--speed` | float | 1.0 | Speech speed control (>1.0 = faster) |
| `--t-shift` | float | 0.5 | Time shift parameter (higher = better quality, worse WER) |
| `--target-rms` | float | 0.1 | Target RMS for normalization (0 = disable) |
| `--feat-scale` | float | 0.1 | Feature scaling factor |

**Sources:** [zipvoice/bin/infer_zipvoice.py:211-251]()

### Processing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--max-duration` | float | 100.0 | Maximum duration (seconds) per batch |
| `--remove-long-sil` | bool | False | Remove long silences in middle of speech |
| `--raw-evaluation` | bool | False | Use raw evaluation mode (no preprocessing) |
| `--seed` | int | 666 | Random seed for reproducibility |
| `--num-thread` | int | 1 | PyTorch CPU threads |

**Sources:** [zipvoice/bin/infer_zipvoice.py:253-290]()

### Acceleration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--trt-engine-path` | str | None | TensorRT engine file for accelerated inference |

**Sources:** [zipvoice/bin/infer_zipvoice.py:293-298]()

---

## Model Loading and Initialization

```mermaid
graph TB
    subgraph "Model Selection"
        MODEL_NAME["--model-name<br/>(zipvoice/zipvoice_distill)"]
        MODEL_DIR["--model-dir<br/>(optional)"]
    end
    
    subgraph "Model Files"
        LOCAL_CHECK{"Local Model?"}
        HF_DOWNLOAD["hf_hub_download()<br/>from k2-fsa/ZipVoice"]
        MODEL_PT["model.pt"]
        MODEL_JSON["model.json"]
        TOKENS_TXT["tokens.txt"]
    end
    
    subgraph "Model Construction"
        LOAD_JSON["json.load(model.json)"]
        TOKENIZER_INIT["Initialize Tokenizer<br/>EmiliaTokenizer/LibriTTSTokenizer/<br/>EspeakTokenizer/SimpleTokenizer"]
        MODEL_INIT["ZipVoice() or<br/>ZipVoiceDistill()"]
        LOAD_CKPT["load_checkpoint()<br/>or safetensors.torch.load_model()"]
    end
    
    subgraph "Device Setup"
        DEVICE_CHECK{"Device Available?"}
        CUDA["torch.device('cuda')"]
        MPS["torch.device('mps')"]
        CPU["torch.device('cpu')"]
        TO_DEVICE["model.to(device)"]
    end
    
    subgraph "Optional Acceleration"
        TRT_CHECK{"TensorRT Path?"}
        LOAD_TRT["load_trt(model, engine_path)"]
    end
    
    MODEL_NAME --> LOCAL_CHECK
    MODEL_DIR --> LOCAL_CHECK
    LOCAL_CHECK -->|No| HF_DOWNLOAD
    LOCAL_CHECK -->|Yes| MODEL_PT
    HF_DOWNLOAD --> MODEL_PT
    HF_DOWNLOAD --> MODEL_JSON
    HF_DOWNLOAD --> TOKENS_TXT
    
    MODEL_JSON --> LOAD_JSON
    TOKENS_TXT --> TOKENIZER_INIT
    
    LOAD_JSON --> MODEL_INIT
    TOKENIZER_INIT --> MODEL_INIT
    MODEL_PT --> LOAD_CKPT
    MODEL_INIT --> LOAD_CKPT
    
    LOAD_CKPT --> DEVICE_CHECK
    DEVICE_CHECK -->|CUDA| CUDA
    DEVICE_CHECK -->|MPS| MPS
    DEVICE_CHECK -->|Neither| CPU
    CUDA --> TO_DEVICE
    MPS --> TO_DEVICE
    CPU --> TO_DEVICE
    
    TO_DEVICE --> TRT_CHECK
    TRT_CHECK -->|Yes| LOAD_TRT
    TRT_CHECK -->|No| READY["Model Ready"]
    LOAD_TRT --> READY
```

**Diagram: Model Loading and Initialization Flow**

The model loading process handles both local and remote models, supports multiple checkpoint formats (`.pt` and `.safetensors`), and automatically selects the appropriate device (CUDA, MPS, or CPU).

**Sources:** [zipvoice/bin/infer_zipvoice.py:757-842]()

---

## Feature Extraction

The script uses `VocosFbank` for acoustic feature extraction:

- **Feature type**: Vocos-compatible filterbank features
- **Scaling**: Features multiplied by `feat_scale` (default: 0.1) before model input
- **Dimensions**: Extracted from model configuration
- **Device**: Features moved to same device as model

```python
# Feature extraction flow
prompt_features = feature_extractor.extract(
    prompt_wav, sampling_rate=sampling_rate
).to(device)
prompt_features = prompt_features.unsqueeze(0) * feat_scale
```

**Sources:** [zipvoice/bin/infer_zipvoice.py:520-525](), [zipvoice/bin/infer_zipvoice.py:836-842]()

---

## Sampling Process

The core generation happens in `model.sample()`:

```python
pred_features, pred_features_lens, pred_prompt_features, pred_prompt_features_lens = model.sample(
    tokens=tokens,
    prompt_tokens=prompt_tokens,
    prompt_features=prompt_features,
    prompt_features_lens=prompt_features_lens,
    speed=speed,
    t_shift=t_shift,
    duration="predict",
    num_step=num_step,
    guidance_scale=guidance_scale,
)
```

**Key sampling parameters:**
- `duration="predict"`: Model predicts duration from tokens
- `num_step`: Number of flow matching steps (16 for ZipVoice, 8 for Distill)
- `guidance_scale`: Classifier-free guidance strength (1.0 for ZipVoice, 3.0 for Distill)
- `t_shift`: Time-shift parameter for sampling trajectory
- `speed`: Speech speed multiplier

**Sources:** [zipvoice/bin/infer_zipvoice.py:386-402](), [zipvoice/bin/infer_zipvoice.py:564-579]()

---

## Vocoder Decoding

After feature generation, the vocoder converts acoustic features to waveform:

```python
# Postprocess features
pred_features = pred_features.permute(0, 2, 1) / feat_scale  # (B, C, T)

# Decode to waveform
wav = vocoder.decode(pred_features).squeeze(1).clamp(-1, 1)
```

The vocoder used depends on `--vocoder-path`:
- **If specified**: Loads local Vocos model from checkpoint
- **If None**: Downloads `charactr/vocos-mel-24khz` from HuggingFace

**Volume adjustment**: If `prompt_rms < target_rms`, the generated audio is scaled down to match the prompt volume.

**Sources:** [zipvoice/bin/infer_zipvoice.py:405-410](), [zipvoice/bin/infer_zipvoice.py:589-602](), [zipvoice/bin/infer_zipvoice.py:301-312]()

---

## Audio Post-Processing

### Cross-Fade Concatenation

For long texts split into chunks, the `cross_fade_concat()` function merges chunks:

- **Fade duration**: 100ms (0.1 seconds)
- **Method**: Linear cross-fade between adjacent chunks
- **Purpose**: Eliminates audible clicks and discontinuities

**Sources:** [zipvoice/bin/infer_zipvoice.py:616-618](), [zipvoice/utils/infer.py]()

### Silence Removal

Silence removal occurs twice in the pipeline:

1. **Prompt preprocessing**: `remove_silence(..., only_edge=False, trail_sil=200)`
   - Removes both edge and long internal silences
   - Adds 200ms trailing silence

2. **Final output**: `remove_silence(..., only_edge=(not remove_long_sil), trail_sil=0)`
   - Removes edge silences by default
   - Removes internal silences only if `--remove-long-sil True`

**Sources:** [zipvoice/bin/infer_zipvoice.py:501-503](), [zipvoice/bin/infer_zipvoice.py:619-621]()

---

## Performance Metrics

The script tracks and reports detailed performance metrics:

| Metric | Description |
|--------|-------------|
| `t` | Total processing time (seconds) |
| `t_no_vocoder` | Time excluding vocoder (model inference only) |
| `t_vocoder` | Vocoder processing time |
| `wav_seconds` | Duration of generated audio |
| `rtf` | Real-time factor (total time / audio duration) |
| `rtf_no_vocoder` | RTF excluding vocoder |
| `rtf_vocoder` | RTF for vocoder only |

**Example output:**
```
[Sentence: 0] Saved to: results/output.wav
[Sentence: 0] RTF: 0.0067
Average RTF: 0.0067
Average RTF w/o vocoder: 0.0045
Average RTF vocoder: 0.0022
```

An RTF < 1.0 means faster-than-realtime processing. Lower RTF values indicate better performance.

**Sources:** [zipvoice/bin/infer_zipvoice.py:419-427](), [zipvoice/bin/infer_zipvoice.py:630-638](), [zipvoice/bin/infer_zipvoice.py:702-717]()

---

## Batch Processing Workflow

For batch processing via `--test-list`, the `generate_list()` function:

1. Reads TSV file line by line
2. Parses each line: `wav_name`, `prompt_text`, `prompt_wav`, `text`
3. Calls `generate_sentence()` or `generate_sentence_raw_evaluation()` for each entry
4. Saves outputs to `{res_dir}/{wav_name}.wav`
5. Accumulates timing metrics across all sentences
6. Reports average RTF at completion

**Sources:** [zipvoice/bin/infer_zipvoice.py:644-718](), [zipvoice/bin/infer_zipvoice.py:845-866]()

---

## Device Selection

The script automatically selects the best available device:

```python
if torch.cuda.is_available():
    params.device = torch.device("cuda", 0)
elif torch.backends.mps.is_available():
    params.device = torch.device("mps")
else:
    params.device = torch.device("cpu")
```

**Device priority:**
1. CUDA (NVIDIA GPU) - highest performance
2. MPS (Apple Silicon) - good performance on Mac
3. CPU - fallback, slower but universally available

CPU threading controlled by `--num-thread` parameter.

**Sources:** [zipvoice/bin/infer_zipvoice.py:818-824](), [zipvoice/bin/infer_zipvoice.py:725-726]()

---

## Tokenizer Options

Four tokenizer types are supported via `--tokenizer`:

| Tokenizer | Class | Use Case |
|-----------|-------|----------|
| `emilia` | `EmiliaTokenizer` | Default, trained on Emilia dataset |
| `libritts` | `LibriTTSTokenizer` | LibriTTS-style tokenization |
| `espeak` | `EspeakTokenizer` | Phoneme-based, language-specific (requires `--lang`) |
| `simple` | `SimpleTokenizer` | Basic character-level tokenization |

Each tokenizer requires a corresponding `tokens.txt` file that defines the vocabulary.

**Sources:** [zipvoice/bin/infer_zipvoice.py:146-151](), [zipvoice/bin/infer_zipvoice.py:784-792]()

---

## Example Workflow

### Complete Single Sentence Generation

```mermaid
sequenceDiagram
    participant User
    participant main
    participant generate_sentence
    participant model
    participant vocoder
    
    User->>main: python -m zipvoice.bin.infer_zipvoice --prompt-wav ... --text ...
    main->>main: Parse arguments
    main->>main: Load model, vocoder, tokenizer, feature_extractor
    main->>generate_sentence: Call with parameters
    
    generate_sentence->>generate_sentence: load_prompt_wav()
    generate_sentence->>generate_sentence: remove_silence()
    generate_sentence->>generate_sentence: rms_norm()
    generate_sentence->>generate_sentence: extract features
    generate_sentence->>generate_sentence: add_punctuation()
    generate_sentence->>generate_sentence: tokenize texts
    generate_sentence->>generate_sentence: chunk_tokens_punctuation()
    generate_sentence->>generate_sentence: batchify_tokens()
    
    loop For each batch
        generate_sentence->>model: model.sample()
        model-->>generate_sentence: predicted features
        generate_sentence->>vocoder: vocoder.decode()
        vocoder-->>generate_sentence: waveform chunk
    end
    
    generate_sentence->>generate_sentence: cross_fade_concat()
    generate_sentence->>generate_sentence: remove_silence()
    generate_sentence->>generate_sentence: Save WAV file
    generate_sentence-->>main: Return metrics
    main-->>User: Done, RTF reported
```

**Diagram: Complete Single Sentence Generation Sequence**

**Sources:** [zipvoice/bin/infer_zipvoice.py:721-893](), [zipvoice/bin/infer_zipvoice.py:437-641]()

---

## Error Handling and Validation

The script performs several validation checks:

1. **Input validation**: Ensures either `--test-list` or all of `--prompt-wav`, `--prompt-text`, `--text` are provided
2. **Model directory validation**: Checks for required files (`model.pt`, `model.json`, `tokens.txt`)
3. **Prompt duration warnings**: Warns if prompt is too long (>10s or >20s)
4. **Raw evaluation constraint**: `--raw-evaluation` only valid with `--test-list`

**Sources:** [zipvoice/bin/infer_zipvoice.py:750-770](), [zipvoice/bin/infer_zipvoice.py:509-518](), [zipvoice/bin/infer_zipvoice.py:868-870]()

---

## Integration with HuggingFace Hub

If no local model is specified, the script downloads from HuggingFace:

- **Repository**: `k2-fsa/ZipVoice`
- **Files downloaded**:
  - `{model_name}/model.pt` - Model checkpoint
  - `{model_name}/model.json` - Model configuration
  - `{model_name}/tokens.txt` - Tokenizer vocabulary

**Environment variable**: Set `HF_ENDPOINT=https://hf-mirror.com` if HuggingFace connection issues occur.

**Sources:** [zipvoice/bin/infer_zipvoice.py:101-105](), [zipvoice/bin/infer_zipvoice.py:772-782](), [zipvoice/bin/infer_zipvoice.py:25-27]()

---

## Comparison: Raw vs Optimized Mode

| Aspect | Raw Evaluation Mode | Optimized Mode (Default) |
|--------|---------------------|--------------------------|
| Text chunking | No | Yes, at punctuation marks |
| Batch processing | No | Yes, respects max_duration |
| Silence removal | No | Yes, from prompt and output |
| Cross-fade concatenation | No | Yes, 100ms fade |
| Punctuation normalization | No | Yes, adds if missing |
| Use case | Benchmarking, evaluation | Production, quality output |
| Quality | Lower for long texts | Optimized for all lengths |
| Speed | Single pass | Multi-pass for long texts |

**Sources:** [zipvoice/bin/infer_zipvoice.py:315-434](), [zipvoice/bin/infer_zipvoice.py:437-641]()

---


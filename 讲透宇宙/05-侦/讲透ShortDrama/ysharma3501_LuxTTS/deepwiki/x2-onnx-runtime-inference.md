<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · extra page ONNX Runtime Inference · fetched 2026-11-12 -->

# ONNX Runtime Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/infer_zipvoice_onnx.py
- zipvoice/bin/onnx_export.py

</details>



## Purpose and Scope

This page documents the ONNX Runtime inference path provided by the `infer_zipvoice_onnx.py` script. ONNX Runtime enables cross-platform deployment of ZipVoice models with reduced dependencies, making it suitable for production environments where PyTorch may be unavailable or undesirable. The script supports both standard float32 ONNX models and INT8-quantized variants for reduced model size and faster inference.

For exporting PyTorch models to ONNX format, see [ONNX Export](#6.2). For standard PyTorch-based inference with advanced features, see [Standard TTS Inference](#3.2.1). For multi-speaker dialog generation, see [Dialog TTS Inference](#3.2.2).

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:1-55]()

---

## Overview

### When to Use ONNX Runtime

The ONNX inference path is designed for specific deployment scenarios:

| Use Case | ONNX Runtime | PyTorch |
|----------|-------------|---------|
| Cross-platform deployment | ✓ | Limited |
| Minimal dependencies | ✓ | ✗ |
| Model size constraints | ✓ (INT8) | ✗ |
| CPU-only environments | ✓ | ✓ |
| Advanced features (chunking, cross-fade) | ✓ | ✓ |
| TensorRT acceleration | ✗ | ✓ |
| Training/fine-tuning | ✗ | ✓ |

**Key Differences from PyTorch Inference:**
- Uses separate `text_encoder.onnx` and `fm_decoder.onnx` files
- Requires ONNX Runtime instead of full PyTorch installation
- Supports INT8 quantization for reduced model size
- Shares preprocessing and postprocessing logic with standard inference
- CPU execution only (no GPU support via ONNX Runtime)

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:19-55]()

---

## ONNX Model Architecture

ZipVoice models exported to ONNX format are split into two separate components to optimize memory usage and enable flexible deployment:

```mermaid
graph TB
    subgraph "ONNX Model Components"
        TE["text_encoder.onnx<br/>(OnnxTextModel)"]
        FMD["fm_decoder.onnx<br/>(OnnxFlowMatchingModel)"]
    end
    
    subgraph "Inputs"
        TOK["tokens<br/>(int64)"]
        PTOK["prompt_tokens<br/>(int64)"]
        PLEN["prompt_features_len<br/>(int64)"]
        SPD["speed<br/>(float32)"]
        T["t (timestep)<br/>(float32)"]
        X["x (noise)<br/>(float32)"]
        SC["speech_condition<br/>(float32)"]
        GS["guidance_scale<br/>(float32)"]
    end
    
    subgraph "Outputs"
        TC["text_condition<br/>(float32)"]
        V["v (velocity)<br/>(float32)"]
    end
    
    TOK --> TE
    PTOK --> TE
    PLEN --> TE
    SPD --> TE
    TE --> TC
    
    T --> FMD
    X --> FMD
    TC --> FMD
    SC --> FMD
    GS --> FMD
    FMD --> V
```

**Text Encoder:**
- Input: Token sequences, prompt information, speed control
- Output: Text condition embeddings with duration prediction
- Operations: Token embedding, transformer encoding, duration alignment
- File: `text_encoder.onnx` or `text_encoder_int8.onnx`

**FM Decoder:**
- Input: Timestep, noise, text/speech conditions, guidance scale
- Output: Velocity field for flow matching ODE step
- Operations: Flow matching transformer decoding
- File: `fm_decoder.onnx` or `fm_decoder_int8.onnx`

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:275-348](), [zipvoice/bin/onnx_export.py:112-217]()

---

## OnnxModel Class

The `OnnxModel` class [zipvoice/bin/infer_zipvoice_onnx.py:275-348]() wraps ONNX Runtime sessions for both model components:

```mermaid
graph TB
    subgraph "OnnxModel Class"
        INIT["__init__()<br/>Initialize sessions"]
        INIT_TE["init_text_encoder()<br/>Load text_encoder.onnx"]
        INIT_FM["init_fm_decoder()<br/>Load fm_decoder.onnx"]
        RUN_TE["run_text_encoder()<br/>Execute text encoder"]
        RUN_FM["run_fm_decoder()<br/>Execute FM decoder"]
    end
    
    subgraph "ONNX Runtime Sessions"
        TE_SESS["text_encoder<br/>InferenceSession"]
        FM_SESS["fm_decoder<br/>InferenceSession"]
        OPTS["session_opts<br/>SessionOptions"]
    end
    
    subgraph "Configuration"
        THREADS["num_thread<br/>CPU threads"]
        META["feat_dim<br/>From metadata"]
    end
    
    INIT --> INIT_TE
    INIT --> INIT_FM
    INIT_TE --> TE_SESS
    INIT_FM --> FM_SESS
    THREADS --> OPTS
    OPTS --> TE_SESS
    OPTS --> FM_SESS
    FM_SESS --> META
    
    RUN_TE --> TE_SESS
    RUN_FM --> FM_SESS
```

### Key Methods

**`__init__(text_encoder_path, fm_decoder_path, num_thread)`** [zipvoice/bin/infer_zipvoice_onnx.py:276-289]()
- Creates ONNX Runtime session options with thread configuration
- Initializes both model components
- Extracts `feat_dim` from FM decoder metadata

**`run_text_encoder(tokens, prompt_tokens, prompt_features_len, speed)`** [zipvoice/bin/infer_zipvoice_onnx.py:307-325]()
- Converts PyTorch tensors to NumPy for ONNX Runtime
- Executes text encoder session
- Returns text condition embeddings as PyTorch tensor

**`run_fm_decoder(t, x, text_condition, speech_condition, guidance_scale)`** [zipvoice/bin/infer_zipvoice_onnx.py:327-347]()
- Executes one step of the flow matching ODE solver
- Returns velocity field for updating `x`

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:275-348]()

---

## Inference Flow

The ONNX inference process follows the same high-level structure as PyTorch inference but uses ONNX Runtime for model execution:

```mermaid
graph TD
    START["Start Inference"]
    LOAD_PROMPT["load_prompt_wav()<br/>Load audio"]
    RMS["rms_norm()<br/>Normalize volume"]
    EXTRACT["feature_extractor.extract()<br/>VocosFbank features"]
    TOK["tokenizer.texts_to_token_ids()<br/>Tokenize text"]
    
    subgraph "Text Encoding (ONNX)"
        RUN_TE["model.run_text_encoder()<br/>Get text_condition"]
    end
    
    subgraph "Flow Matching Sampling (ONNX)"
        INIT_NOISE["x = randn()<br/>Initialize noise"]
        TIMESTEPS["get_time_steps()<br/>ODE timesteps"]
        LOOP_START{"For each<br/>timestep"}
        RUN_FM["model.run_fm_decoder()<br/>Get velocity v"]
        UPDATE["x = x + v * dt<br/>Euler step"]
        LOOP_END["Next timestep"]
    end
    
    DECODE["vocoder.decode()<br/>Features to waveform"]
    SAVE["torchaudio.save()<br/>Save WAV file"]
    
    START --> LOAD_PROMPT
    LOAD_PROMPT --> RMS
    RMS --> EXTRACT
    EXTRACT --> TOK
    TOK --> RUN_TE
    
    RUN_TE --> INIT_NOISE
    RUN_TE --> TIMESTEPS
    INIT_NOISE --> LOOP_START
    TIMESTEPS --> LOOP_START
    LOOP_START -->|Yes| RUN_FM
    RUN_FM --> UPDATE
    UPDATE --> LOOP_END
    LOOP_END --> LOOP_START
    LOOP_START -->|Done| DECODE
    
    DECODE --> SAVE
```

### Sample Function

The `sample()` function [zipvoice/bin/infer_zipvoice_onnx.py:350-413]() implements the flow matching ODE solver:

**Steps:**
1. **Text Encoding**: Convert tokens to text condition embeddings via `run_text_encoder()`
2. **Initialize State**: Create random noise `x` with shape `(1, num_frames, feat_dim)`
3. **Prepare Conditions**: Pad speech condition to match sequence length
4. **ODE Solving Loop**: For each timestep in `timesteps`:
   - Call `run_fm_decoder()` to get velocity field `v`
   - Update: `x = x + v * (timesteps[step+1] - timesteps[step])`
5. **Extract Result**: Remove prompt frames from output: `x[:, prompt_features_len:, :]`

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:350-413]()

---

## Generation Functions

### generate_sentence_raw_evaluation()

[zipvoice/bin/infer_zipvoice_onnx.py:417-525]()

Generates speech without preprocessing optimizations, directly feeding inputs to the model. Used for evaluating raw model performance.

**Key Characteristics:**
- No text chunking
- No silence removal from prompt
- No punctuation additions
- Single-pass generation
- Faster but may produce suboptimal results for long texts or noisy prompts

### generate_sentence()

[zipvoice/bin/infer_zipvoice_onnx.py:528-693]()

Production-quality generation with preprocessing and postprocessing optimizations:

**Preprocessing:**
1. Remove silences from prompt: `remove_silence(prompt_wav, only_edge=False, trail_sil=200)`
2. Add trailing 0.2s silence to prevent prompt leakage
3. Add punctuation to text if missing: `add_punctuation()`
4. Chunk text by punctuation: `chunk_tokens_punctuation(tokens_str, max_tokens)`

**Processing:**
- Sequential generation of text chunks
- Each chunk uses same prompt features
- Cross-fade concatenation of output chunks: `cross_fade_concat(chunked_wavs, fade_duration=0.1)`

**Postprocessing:**
- Remove edge silences from final output
- Optionally remove long internal silences if `remove_long_sil=True`

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:417-693]()

---

## Command-Line Usage

### Basic Single-Sentence Inference

```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 False \
    --model-name zipvoice \
    --prompt-wav prompt.wav \
    --prompt-text "I am a prompt." \
    --text "I am a sentence to synthesize." \
    --res-wav-path result.wav
```

### Batch Inference from TSV

```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 False \
    --model-name zipvoice_distill \
    --test-list test.tsv \
    --res-dir results \
    --num-thread 4
```

**TSV Format:** Each line contains tab-separated values:
```
{wav_name}\t{prompt_transcription}\t{prompt_wav}\t{text}
```

### Using INT8 Quantized Models

```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 True \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "Reference text." \
    --text "Target text to generate."
```

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:24-55]()

---

## Parameters Reference

### Model Selection

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--onnx-int8` | bool | `False` | Use INT8 quantized models (`*_int8.onnx`) |
| `--model-name` | str | `"zipvoice"` | Model type: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | str | `None` | Local directory with ONNX models; downloads from HuggingFace if not specified |

### Input/Output

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--prompt-wav` | str | `None` | Path to reference audio file |
| `--prompt-text` | str | `None` | Transcription of prompt audio |
| `--text` | str | `None` | Text to synthesize |
| `--test-list` | str | `None` | Path to TSV file for batch processing |
| `--res-wav-path` | str | `"result.wav"` | Output path for single inference |
| `--res-dir` | str | `"results"` | Output directory for batch inference |

### Sampling Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--num-step` | int | Model-specific | Number of ODE solver steps (16 for zipvoice, 8 for distill) |
| `--guidance-scale` | float | Model-specific | Classifier-free guidance scale (1.0 for zipvoice, 3.0 for distill) |
| `--t-shift` | float | `0.5` | Time shift parameter for ODE timesteps |
| `--speed` | float | `1.0` | Speech speed control (>1.0 = faster) |
| `--target-rms` | float | `0.1` | Target RMS for volume normalization (0 = disable) |
| `--feat-scale` | float | `0.1` | Feature scaling factor |

### Preprocessing Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--raw-evaluation` | bool | `False` | Skip preprocessing optimizations (requires `--test-list`) |
| `--remove-long-sil` | bool | `False` | Remove long silences in middle of generated speech |

### Tokenization

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--tokenizer` | str | `"emilia"` | Tokenizer type: `emilia`, `libritts`, `espeak`, `simple` |
| `--lang` | str | `"en-us"` | Language for `espeak` tokenizer |

### System Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--vocoder-path` | str | `None` | Path to vocoder checkpoint; downloads if not specified |
| `--num-thread` | int | `1` | CPU threads for ONNX Runtime and PyTorch |
| `--seed` | int | `666` | Random seed for reproducibility |

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:99-272]()

---

## Model Loading Process

The script handles both local and remote ONNX models with automatic fallback:

```mermaid
graph TD
    START["Start Loading"]
    CHECK_DIR{"--model-dir<br/>specified?"}
    
    subgraph "Local Loading"
        VALIDATE["Validate directory"]
        CHECK_FILES{"All files<br/>present?"}
        LOCAL_LOAD["Load from local paths"]
    end
    
    subgraph "Remote Loading"
        HF_DL_TE["hf_hub_download()<br/>text_encoder*.onnx"]
        HF_DL_FM["hf_hub_download()<br/>fm_decoder*.onnx"]
        HF_DL_CFG["hf_hub_download()<br/>model.json"]
        HF_DL_TOK["hf_hub_download()<br/>tokens.txt"]
    end
    
    ONNX_SESSION["ort.InferenceSession()<br/>Create ONNX sessions"]
    VOCODER["get_vocoder()<br/>Load vocoder"]
    TOKENIZER["Initialize tokenizer"]
    FEAT_EXT["VocosFbank()<br/>Feature extractor"]
    
    START --> CHECK_DIR
    CHECK_DIR -->|Yes| VALIDATE
    VALIDATE --> CHECK_FILES
    CHECK_FILES -->|Yes| LOCAL_LOAD
    CHECK_FILES -->|No| ERROR["FileNotFoundError"]
    
    CHECK_DIR -->|No| HF_DL_TE
    HF_DL_TE --> HF_DL_FM
    HF_DL_FM --> HF_DL_CFG
    HF_DL_CFG --> HF_DL_TOK
    
    LOCAL_LOAD --> ONNX_SESSION
    HF_DL_TOK --> ONNX_SESSION
    ONNX_SESSION --> VOCODER
    VOCODER --> TOKENIZER
    TOKENIZER --> FEAT_EXT
```

### Required Files

For local model directory, the following files must be present:

| File | Description |
|------|-------------|
| `text_encoder.onnx` | Text encoder model (or `text_encoder_int8.onnx` if using INT8) |
| `fm_decoder.onnx` | Flow matching decoder (or `fm_decoder_int8.onnx` if using INT8) |
| `model.json` | Model configuration (feature type, sampling rate, etc.) |
| `tokens.txt` | Tokenizer vocabulary file |

**HuggingFace Repository:** `k2-fsa/ZipVoice`

**Model Paths:**
- `zipvoice/`: Base model (16 steps)
- `zipvoice_distill/`: Distilled model (8 steps)

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:812-872]()

---

## INT8 Quantization

INT8 quantization reduces model size and can improve inference speed on CPUs with limited memory:

### Size Comparison

| Model | Float32 Size | INT8 Size | Reduction |
|-------|-------------|-----------|-----------|
| text_encoder.onnx | ~200 MB | ~50 MB | 75% |
| fm_decoder.onnx | ~400 MB | ~100 MB | 75% |

### Quality Trade-offs

**Advantages:**
- Significantly smaller model files (4x reduction)
- Lower memory footprint during inference
- Faster inference on some CPU architectures

**Disadvantages:**
- Slight quality degradation (typically imperceptible)
- Quantization noise may be more noticeable at very low sampling rates
- Not beneficial for GPU inference

### Usage

Enable INT8 models by setting `--onnx-int8 True`:

```bash
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 True \
    --model-name zipvoice_distill \
    --prompt-wav prompt.wav \
    --prompt-text "Reference." \
    --text "Target text."
```

The script automatically selects `*_int8.onnx` files when this flag is enabled [zipvoice/bin/infer_zipvoice_onnx.py:805-810]().

**Quantization Method:** Dynamic quantization applied to MatMul operations using `onnxruntime.quantization.quantize_dynamic()`. See [ONNX Export](#6.2) for details on the export process.

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:53-54](), [zipvoice/bin/infer_zipvoice_onnx.py:805-810](), [zipvoice/bin/onnx_export.py:403-419]()

---

## Performance Considerations

### CPU Thread Configuration

The `--num-thread` parameter controls parallelism for both ONNX Runtime and PyTorch (vocoder):

```python
torch.set_num_threads(args.num_thread)
torch.set_num_interop_threads(args.num_thread)

session_opts.inter_op_num_threads = num_thread
session_opts.intra_op_num_threads = num_thread
```

**Recommendations:**
- Single-threaded (`--num-thread 1`): Best for latency-sensitive applications
- Multi-threaded (`--num-thread 4-8`): Better throughput for batch processing
- Avoid over-subscription: Set to number of physical cores or less

### Real-Time Factor (RTF)

The script reports detailed timing metrics [zipvoice/bin/infer_zipvoice_onnx.py:510-518]():

| Metric | Description |
|--------|-------------|
| `rtf` | Total processing time / audio duration |
| `rtf_no_vocoder` | Model inference time / audio duration |
| `rtf_vocoder` | Vocoder processing time / audio duration |

**Typical Performance (CPU, ZipVoice-Distill):**
- RTF without vocoder: ~0.3-0.5x (300-500% realtime)
- RTF with vocoder: ~0.5-0.8x (500-800% realtime)
- Single thread: ~1.0x realtime on modern CPUs

### Memory Usage

| Component | Approximate Memory |
|-----------|-------------------|
| text_encoder.onnx (float32) | 200 MB |
| fm_decoder.onnx (float32) | 400 MB |
| Vocoder | 100 MB |
| Intermediate buffers | 50-200 MB (varies with sequence length) |
| **Total** | **~750-900 MB** |

INT8 quantization reduces model memory by ~300 MB.

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:280-285](), [zipvoice/bin/infer_zipvoice_onnx.py:773-774](), [zipvoice/bin/infer_zipvoice_onnx.py:510-525]()

---

## Comparison with PyTorch Inference

### Feature Parity Matrix

| Feature | ONNX Runtime | PyTorch |
|---------|-------------|---------|
| Text chunking | ✓ | ✓ |
| Cross-fade concatenation | ✓ | ✓ |
| Silence removal | ✓ | ✓ |
| Punctuation handling | ✓ | ✓ |
| All tokenizers | ✓ | ✓ |
| INT8 quantization | ✓ | ✗ |
| GPU acceleration | ✗ | ✓ |
| TensorRT export | ✗ | ✓ |
| Batch processing | Limited | ✓ |

### Code Sharing

The ONNX inference script reuses preprocessing/postprocessing from standard inference:

```python
from zipvoice.bin.infer_zipvoice import get_vocoder
from zipvoice.utils.infer import (
    add_punctuation,
    chunk_tokens_punctuation,
    cross_fade_concat,
    load_prompt_wav,
    remove_silence,
    rms_norm,
)
```

This ensures consistent behavior across inference paths while maintaining minimal dependencies for the ONNX model execution itself.

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:73-90]()

---

## Example Workflow

### Complete End-to-End Example

```bash
# 1. Export PyTorch model to ONNX (once)
python3 -m zipvoice.bin.onnx_export \
    --model-name zipvoice_distill \
    --model-dir exp/zipvoice_distill \
    --checkpoint-name epoch-11-avg-4.pt \
    --onnx-model-dir onnx_models/zipvoice_distill

# 2. Run inference with ONNX model
python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --onnx-int8 False \
    --model-dir onnx_models/zipvoice_distill \
    --prompt-wav examples/prompt.wav \
    --prompt-text "This is my voice speaking clearly." \
    --text "Now I want to synthesize this new sentence in my voice." \
    --res-wav-path output.wav \
    --num-step 8 \
    --guidance-scale 3.0 \
    --speed 1.0 \
    --num-thread 4

# 3. Batch processing from TSV
cat > test_batch.tsv << EOF
sample1	Hello world	prompts/sample1.wav	This is the first test sentence.
sample2	Good morning	prompts/sample2.wav	This is the second test sentence.
EOF

python3 -m zipvoice.bin.infer_zipvoice_onnx \
    --model-dir onnx_models/zipvoice_distill \
    --test-list test_batch.tsv \
    --res-dir batch_results \
    --num-thread 4
```

**Sources:** [zipvoice/bin/infer_zipvoice_onnx.py:24-55](), [zipvoice/bin/onnx_export.py:18-32]()

---


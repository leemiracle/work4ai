<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · extra page Dialog TTS Inference · fetched 2026-11-12 -->

# Dialog TTS Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/infer_zipvoice_dialog.py

</details>



This page documents the dialog TTS inference script for generating multi-speaker conversational speech using ZipVoice-Dialog models. For single-speaker voice cloning, see [Standard TTS Inference](#3.2.1). For production deployment with ONNX, see [ONNX Runtime Inference](#3.2.3).

The script [zipvoice/bin/infer_zipvoice_dialog.py]() provides specialized inference for dialog scenarios where multiple speakers engage in conversation. It supports both mono (single-channel) and stereo (spatially separated left/right channels) output formats.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:1-42]()

---

## Overview

The dialog inference system generates conversational speech by processing speaker-turn markers (`[S1]` and `[S2]`) embedded in the text. It differs from standard TTS inference by:

1. Using specialized dialog models (`ZipVoiceDialog` or `ZipVoiceDialogStereo`)
2. Using `DialogTokenizer` that understands speaker-turn markers
3. Supporting two prompt formats: merged conversation (single audio) or split speakers (two separate audios)
4. Chunking text by speaker turns rather than arbitrary sentence boundaries
5. Optional stereo output with spatial separation between speakers

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:18-42](), [zipvoice/bin/infer_zipvoice_dialog.py:76-79]()

---

## Model Variants

| Model Name | Output Channels | Feature Dimension | Use Case |
|------------|-----------------|-------------------|----------|
| `zipvoice_dialog` | 1 (Mono) | Single channel | Basic conversational speech |
| `zipvoice_dialog_stereo` | 2 (Stereo) | Two channels | Spatially separated speakers (L/R) |

The model is selected via the `--model-name` parameter and determines:
- Number of audio channels in output
- Feature extraction configuration (`num_channels` in `VocosFbank`)
- Vocoder decoding strategy (single decode vs. split left/right)

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:88-93](), [zipvoice/bin/infer_zipvoice_dialog.py:1208-1218](), [zipvoice/bin/infer_zipvoice_dialog.py:1243-1248]()

---

## Input Format

### TSV File Structure

The script accepts a TSV file specified by `--test-list` with two possible formats per line:

**Merged Conversation Format** (4 columns):
```
{wav_name}\t{prompt_transcription}\t{prompt_wav}\t{text}
```

**Split Conversation Format** (6 columns):
```
{wav_name}\t{spk1_prompt_transcription}\t{spk2_prompt_transcription}\t{spk1_prompt_wav}\t{spk2_prompt_wav}\t{text}
```

### Field Descriptions

| Field | Description |
|-------|-------------|
| `wav_name` | Output filename (without `.wav` extension) |
| `prompt_transcription` | Transcription of prompt audio with `[S1]` and `[S2]` markers |
| `prompt_wav` | Path to prompt audio file(s) |
| `text` | Text to synthesize, must start with `[S1]` speaker marker |

### Example TSV Lines

```tsv
dialog1	[S1]Hello there.[S2]How are you?	prompts/conv1.wav	[S1]I'm doing great![S2]That's wonderful to hear.
dialog2	[S1]Good morning.	[S2]Good morning!	prompts/spk1.wav	prompts/spk2.wav	[S1]How's the weather?[S2]It's sunny today.
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:37-41](), [zipvoice/bin/infer_zipvoice_dialog.py:1074-1090]()

---

## Processing Pipeline

### Normal vs. Raw Evaluation Modes

The script operates in two modes controlled by the `--raw-evaluation` flag:

**Normal Mode** (default, `--raw-evaluation=False`):
- Preprocesses text and audio for optimal quality
- Chunks text by speaker turns
- Removes silences from prompt audio
- Adds punctuation if missing
- Processes chunks in batches

**Raw Evaluation Mode** (`--raw-evaluation=True`):
- Directly feeds prompt and text to model without preprocessing
- Used for evaluating "raw" model performance
- Less efficient, may have quality issues with inappropriate inputs

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:206-211](), [zipvoice/bin/infer_zipvoice_dialog.py:1113-1134]()

---

## Mono Dialog Generation Pipeline

```mermaid
flowchart TD
    TSV["TSV Input File"]
    PARSE["Parse TSV Line<br/>(4 or 6 columns)"]
    
    subgraph "Prompt Processing"
        LOAD_PROMPT["load_prompt_wav()<br/>Load Audio Files"]
        MERGE_PROMPT["Merge/Concatenate<br/>if Multiple Files"]
        SILENCE["remove_silence()<br/>Remove Edge & Long Silences<br/>Add 0.2s Trail"]
        RMS["rms_norm()<br/>Normalize Volume"]
        EXTRACT["VocosFbank.extract()<br/>Feature Extraction"]
        SCALE_FEAT["Scale Features<br/>* feat_scale (0.1)"]
    end
    
    subgraph "Text Processing"
        PUNCT["add_punctuation()<br/>Add If Missing"]
        TOK_STR["DialogTokenizer.texts_to_tokens()<br/>Tokenize to String Tokens"]
        CHUNK["chunk_tokens_dialog()<br/>Split by [S1] Markers<br/>Max ~40s per chunk"]
        TOK_INT["DialogTokenizer.tokens_to_token_ids()<br/>Convert to Integer IDs"]
        BATCH["batchify_tokens()<br/>Group into Batches"]
    end
    
    subgraph "Generation Loop"
        GEN_BATCH["For Each Batch"]
        SAMPLE["ZipVoiceDialog.sample()<br/>Flow Matching Generation<br/>num_step iterations"]
        VOCODER["Vocos.decode()<br/>Features → Waveform"]
        VOL_ADJ["Adjust Volume<br/>Match Prompt RMS"]
    end
    
    subgraph "Postprocessing"
        CONCAT["cross_fade_concat()<br/>Merge Chunks<br/>0.1s Fade"]
        FINAL_SIL["remove_silence()<br/>Remove Edge Silences"]
        SAVE["torchaudio.save()<br/>Save to WAV"]
    end
    
    TSV --> PARSE
    PARSE --> LOAD_PROMPT
    PARSE --> PUNCT
    
    LOAD_PROMPT --> MERGE_PROMPT
    MERGE_PROMPT --> SILENCE
    SILENCE --> RMS
    RMS --> EXTRACT
    EXTRACT --> SCALE_FEAT
    
    PUNCT --> TOK_STR
    TOK_STR --> CHUNK
    CHUNK --> TOK_INT
    TOK_INT --> BATCH
    
    SCALE_FEAT --> GEN_BATCH
    BATCH --> GEN_BATCH
    GEN_BATCH --> SAMPLE
    SAMPLE --> VOCODER
    VOCODER --> VOL_ADJ
    VOL_ADJ --> GEN_BATCH
    
    GEN_BATCH --> CONCAT
    CONCAT --> FINAL_SIL
    FINAL_SIL --> SAVE
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:390-615](), [zipvoice/bin/infer_zipvoice_dialog.py:65-73]()

---

## Stereo Dialog Generation Pipeline

```mermaid
flowchart TD
    INPUT["Input: Prompt(s) + Text"]
    
    subgraph "Prompt Audio Handling"
        CHECK_TYPE["Check Prompt Type"]
        SINGLE["Single Stereo File<br/>(2 channels)"]
        TWO_STEREO["Two Stereo Files<br/>(2 channels each)"]
        TWO_MONO["Two Mono Files<br/>(1 channel each)"]
        
        CONCAT_STEREO["Concatenate<br/>Along Time Axis"]
        BUILD_STEREO["Build Stereo from Mono<br/>Load silence.wav<br/>Place spk1 in L channel<br/>Place spk2 in R channel"]
    end
    
    subgraph "Feature Generation"
        PROCESS["Same as Mono Pipeline<br/>(Chunking, Batching, etc.)"]
        SAMPLE_STEREO["ZipVoiceDialogStereo.sample()<br/>Generates 2x Feature Dim"]
    end
    
    subgraph "Stereo Vocoding"
        SPLIT_FEAT["Split Features<br/>feat_dim // 2"]
        DECODE_LEFT["Vocos.decode()<br/>Left Channel Features"]
        DECODE_RIGHT["Vocos.decode()<br/>Right Channel Features"]
        CAT_LR["torch.cat()<br/>Combine L/R Channels"]
    end
    
    OUTPUT["Output: Stereo WAV<br/>(2 channels)"]
    
    INPUT --> CHECK_TYPE
    CHECK_TYPE --> SINGLE
    CHECK_TYPE --> TWO_STEREO
    CHECK_TYPE --> TWO_MONO
    
    SINGLE --> PROCESS
    TWO_STEREO --> CONCAT_STEREO
    TWO_MONO --> BUILD_STEREO
    CONCAT_STEREO --> PROCESS
    BUILD_STEREO --> PROCESS
    
    PROCESS --> SAMPLE_STEREO
    SAMPLE_STEREO --> SPLIT_FEAT
    SPLIT_FEAT --> DECODE_LEFT
    SPLIT_FEAT --> DECODE_RIGHT
    DECODE_LEFT --> CAT_LR
    DECODE_RIGHT --> CAT_LR
    
    CAT_LR --> OUTPUT
```

**Key Differences from Mono**:
- Requires stereo prompt audio (2 channels) or uses silence padding for mono prompts
- `VocosFbank` extracts features with `num_channels=2`
- Model generates double feature dimension (one per channel)
- Vocoder decodes left and right channels separately
- Output is spatially separated stereo audio

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:785-1040](), [zipvoice/bin/infer_zipvoice_dialog.py:849-881](), [zipvoice/bin/infer_zipvoice_dialog.py:974-1000]()

---

## Code Entity Mapping

```mermaid
graph TB
    subgraph "Main Entry Point"
        MAIN["main()<br/>Line 1154-1279"]
    end
    
    subgraph "Model Loading"
        PARSER["get_parser()<br/>Line 82-230"]
        LOAD_MODEL["Load Model Classes<br/>ZipVoiceDialog or<br/>ZipVoiceDialogStereo<br/>Line 1209-1218"]
        LOAD_CKPT["load_checkpoint() or<br/>safetensors.torch.load_model()<br/>Line 1220-1225"]
        LOAD_VOCAB["DialogTokenizer<br/>Line 1196"]
    end
    
    subgraph "Vocoder & Features"
        GET_VOC["get_vocoder()<br/>Line 233-244"]
        FEAT_EXT["VocosFbank<br/>Line 1248"]
    end
    
    subgraph "Generation Functions: Mono"
        GEN_LIST["generate_list()<br/>Line 1043-1151"]
        GEN_SENT["generate_sentence()<br/>Line 390-615<br/>Normal Mode"]
        GEN_RAW["generate_sentence_raw_evaluation()<br/>Line 247-387<br/>Raw Mode"]
    end
    
    subgraph "Generation Functions: Stereo"
        GEN_STEREO["generate_sentence_stereo()<br/>Line 785-1040<br/>Normal Mode"]
        GEN_STEREO_RAW["generate_sentence_stereo_raw_evaluation()<br/>Line 618-782<br/>Raw Mode"]
    end
    
    subgraph "Utility Functions"
        CHUNK["chunk_tokens_dialog()<br/>from zipvoice.utils.infer"]
        BATCHIFY["batchify_tokens()<br/>from zipvoice.utils.infer"]
        CROSSFADE["cross_fade_concat()<br/>from zipvoice.utils.infer"]
        RM_SIL["remove_silence()<br/>from zipvoice.utils.infer"]
    end
    
    MAIN --> PARSER
    MAIN --> LOAD_MODEL
    MAIN --> LOAD_CKPT
    MAIN --> LOAD_VOCAB
    MAIN --> GET_VOC
    MAIN --> FEAT_EXT
    MAIN --> GEN_LIST
    
    GEN_LIST --> GEN_SENT
    GEN_LIST --> GEN_RAW
    GEN_LIST --> GEN_STEREO
    GEN_LIST --> GEN_STEREO_RAW
    
    GEN_SENT --> CHUNK
    GEN_SENT --> BATCHIFY
    GEN_SENT --> CROSSFADE
    GEN_SENT --> RM_SIL
    
    GEN_STEREO --> CHUNK
    GEN_STEREO --> BATCHIFY
    GEN_STEREO --> CROSSFADE
    GEN_STEREO --> RM_SIL
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:1154-1279](), [zipvoice/bin/infer_zipvoice_dialog.py:247-1151]()

---

## Key Parameters

### Model Selection

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model-name` | `zipvoice_dialog` | Model variant: `zipvoice_dialog` or `zipvoice_dialog_stereo` |
| `--model-dir` | `None` | Local model directory (downloads from HuggingFace if not specified) |
| `--checkpoint-name` | `model.pt` | Checkpoint filename within model directory |
| `--vocoder-path` | `None` | Custom vocoder path (uses `charactr/vocos-mel-24khz` if not specified) |

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:88-117]()

### Generation Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--guidance-scale` | `1.5` | Classifier-free guidance scale (higher = more adherence to text) |
| `--num-step` | `16` | Number of flow matching sampling steps |
| `--speed` | `1.0` | Speech speed multiplier (>1.0 speeds up, <1.0 slows down) |
| `--t-shift` | `0.5` | Time shift parameter for flow matching |
| `--feat-scale` | `0.1` | Feature scaling factor |

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:142-174]()

### Audio Processing

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--target-rms` | `0.1` | Target RMS for volume normalization (0 disables) |
| `--remove-long-sil` | `False` | Remove long silences in middle of generated speech |
| `--silence-wav` | `assets/silence.wav` | Silence template for stereo generation with mono prompts |

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:177-196]()

### Batch Processing

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--max-duration` | `100` | Maximum duration (seconds) per batch (including prompt + generated) |

Longer texts are automatically chunked by speaker turns and batched to fit within `max-duration`. This prevents GPU out-of-memory errors when generating long conversations.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:214-220](), [zipvoice/bin/infer_zipvoice_dialog.py:509-523]()

### Evaluation Mode

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--raw-evaluation` | `False` | Use raw mode without preprocessing (for model evaluation) |

Raw evaluation mode bypasses:
- Text punctuation addition
- Silence removal from prompts
- Text chunking by speaker turns
- Batch processing optimization

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:206-211]()

---

## Prompt Audio Requirements

### Duration Recommendations

The script validates prompt duration and issues warnings:

| Prompt Duration | Status | Impact |
|-----------------|--------|--------|
| < 10 seconds | Recommended | Optimal inference speed and quality |
| 10-20 seconds | Acceptable | Slightly slower, good quality |
| 20-40 seconds | Warning | Slower inference, possible quality degradation |
| > 40 seconds | Warning | Significantly slower, quality may suffer |

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:482-492](), [zipvoice/bin/infer_zipvoice_dialog.py:893-903]()

### Channel Requirements

**Mono Model** (`zipvoice_dialog`):
- Accepts mono or stereo prompt audio
- Multi-channel audio is automatically mixed to mono
- Single prompt file or two separate speaker files

**Stereo Model** (`zipvoice_dialog_stereo`):
- Requires stereo (2-channel) prompt audio
- For mono prompts, uses `--silence-wav` template to build stereo
  - Speaker 1 placed in left channel
  - Speaker 2 placed in right channel
- Maintains spatial separation throughout generation

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:452-470](), [zipvoice/bin/infer_zipvoice_dialog.py:849-881]()

---

## Text Chunking Strategy

### Speaker-Turn Based Chunking

The `chunk_tokens_dialog()` function splits text at speaker-turn markers (`[S1]`) to maintain conversational coherence:

```python
# Example text with speaker turns
text = "[S1]Hello there.[S2]Hi! How are you?[S1]I'm doing great.[S2]That's wonderful."

# Chunked into segments at [S1] boundaries:
# Chunk 1: "[S1]Hello there.[S2]Hi! How are you?"
# Chunk 2: "[S1]I'm doing great.[S2]That's wonderful."
```

### Duration-Based Constraints

Chunks are sized so that `prompt_duration + generated_duration ≈ 40 seconds`:

1. Calculate token duration from prompt: `token_duration = prompt_duration / (num_prompt_tokens * speed)`
2. Determine max tokens per chunk: `max_tokens = (40 - prompt_duration) / token_duration`
3. Split text at `[S1]` markers without exceeding `max_tokens`

This ensures consistent memory usage and prevents GPU OOM errors.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:509-514](), [zipvoice/bin/infer_zipvoice_dialog.py:920-925]()

---

## Batch Processing

### Batchification Strategy

The `batchify_tokens()` function groups chunks into batches while respecting the `--max-duration` constraint:

```mermaid
flowchart LR
    CHUNKS["Chunked Tokens<br/>[chunk1, chunk2, ..., chunkN]"]
    
    subgraph "Batchify Process"
        ESTIMATE["Estimate Duration<br/>prompt_dur + token_dur * num_tokens"]
        GROUP["Group Chunks<br/>Total Duration < max_duration"]
        BATCH["Create Batch<br/>[chunk_i, chunk_j, ...]"]
    end
    
    OUTPUT["Batches<br/>[[batch1_chunks], [batch2_chunks], ...]<br/>Chunk Indices<br/>[idx1, idx2, ...]"]
    
    CHUNKS --> ESTIMATE
    ESTIMATE --> GROUP
    GROUP --> BATCH
    BATCH --> OUTPUT
```

**Benefits**:
- Parallel processing of compatible chunks
- Efficient GPU utilization
- Maintains original chunk order via indices

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:521-523](), [zipvoice/bin/infer_zipvoice_dialog.py:529-558]()

---

## Waveform Concatenation

### Cross-Fade Merge

After generating individual chunks, they are merged using `cross_fade_concat()` with a 0.1-second cross-fade:

```
Chunk 1:  [==================]
                            \/  <- 0.1s fade
Chunk 2:                  [==================]
                                          \/  <- 0.1s fade
Chunk 3:                                [==================]

Final:    [============================================]
```

This prevents audible clicks or discontinuities between chunks.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:590-592](), [zipvoice/bin/infer_zipvoice_dialog.py:1015-1017]()

### Silence Removal

Two silence removal passes:

1. **Prompt preprocessing**: Removes edge and long silences, adds 0.2s trailing silence to prevent prompt leakage
2. **Final output**: Removes edge silences (and optionally long silences if `--remove-long-sil` is set)

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:474-476](), [zipvoice/bin/infer_zipvoice_dialog.py:593-595]()

---

## Performance Metrics

The script tracks and reports detailed timing metrics:

| Metric | Description |
|--------|-------------|
| `t` | Total generation time (model + vocoder) |
| `t_no_vocoder` | Model generation time only |
| `t_vocoder` | Vocoder decoding time only |
| `wav_seconds` | Duration of generated audio |
| `rtf` | Real-time factor: `t / wav_seconds` |
| `rtf_no_vocoder` | RTF excluding vocoder |
| `rtf_vocoder` | RTF for vocoder only |

Example output:
```
[Sentence: 0] RTF: 0.0124
Average RTF: 0.0135
Average RTF w/o vocoder: 0.0089
Average RTF vocoder: 0.0046
```

An RTF of 0.0124 means the system generates audio **80.6x faster than real-time**.

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:604-612](), [zipvoice/bin/infer_zipvoice_dialog.py:1136-1150]()

---

## Usage Examples

### Basic Mono Dialog Generation

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog \
    --test-list dialog_prompts.tsv \
    --res-dir results/dialog_mono \
    --guidance-scale 1.5 \
    --num-step 16
```

### Stereo Dialog with Custom Parameters

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog_stereo \
    --test-list dialog_prompts.tsv \
    --res-dir results/dialog_stereo \
    --guidance-scale 2.0 \
    --num-step 16 \
    --speed 1.1 \
    --target-rms 0.12 \
    --remove-long-sil True
```

### Local Model with Raw Evaluation

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog \
    --model-dir /path/to/local/model \
    --checkpoint-name epoch-100.pt \
    --test-list eval_set.tsv \
    --res-dir results/raw_eval \
    --raw-evaluation True
```

### CPU Inference

```bash
python -m zipvoice.bin.infer_zipvoice_dialog \
    --model-name zipvoice_dialog \
    --test-list dialog_prompts.tsv \
    --res-dir results/cpu \
    --num-thread 8 \
    --max-duration 50
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:23-42]()

---

## Differences from Standard TTS

| Aspect | Standard TTS | Dialog TTS |
|--------|--------------|------------|
| **Model Class** | `ZipVoice` or `ZipVoiceDistill` | `ZipVoiceDialog` or `ZipVoiceDialogStereo` |
| **Tokenizer** | `EmiliaTokenizer`, `LibriTTSTokenizer`, etc. | `DialogTokenizer` |
| **Speaker Markers** | Not used | `[S1]` and `[S2]` required |
| **Prompt Format** | Single speaker audio + transcription | Conversation audio with speaker turns |
| **Chunking Strategy** | By sentence/punctuation | By speaker turn (`[S1]` markers) |
| **Output Channels** | Mono (1) | Mono (1) or Stereo (2) |
| **Typical Use Case** | Voice cloning, audiobooks | Conversations, interviews, podcasts |

**Sources**: Comparison with [zipvoice/bin/infer_zipvoice.py]() structure

---

## Model Configuration Files

When using a local model directory with `--model-dir`, the following files must be present:

| File | Purpose |
|------|---------|
| `model.pt` or `{checkpoint-name}` | PyTorch model checkpoint |
| `model.json` | Model architecture configuration |
| `tokens.txt` | Tokenizer vocabulary with speaker markers |

The `model.json` structure for dialog models:

```json
{
  "model": {
    "encoder_dim": 512,
    "num_heads": 8,
    // ... other architecture parameters
  },
  "feature": {
    "type": "vocos",
    "sampling_rate": 24000
  }
}
```

**Sources**: [zipvoice/bin/infer_zipvoice_dialog.py:1169-1194](), [zipvoice/bin/infer_zipvoice_dialog.py:1205-1218](), [zipvoice/bin/infer_zipvoice_dialog.py:1242-1253]()

---


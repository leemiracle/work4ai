<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 7 Advanced Usage · fetched 2026-11-18 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen_asr/inference/qwen3_asr.py](qwen_asr/inference/qwen3_asr.py)

</details>



This page covers advanced features and configurations for power users working with Qwen3-ASR. For basic usage and getting started, see [Quick Start](#3). For backend-specific details, see [Inference Backends](#5). For production deployment strategies, see [Deployment](#9).

## Scope

Advanced usage includes:

- **Batch Processing**: Transcribing multiple audio files in a single call with per-sample configuration
- **Language Detection and Forcing**: Automatic language identification and manual language specification
- **Timestamp Generation**: Word/character-level timing information via forced alignment
- **Audio Chunking**: Processing arbitrarily long audio files through automatic chunking and merging
- **Configuration Tuning**: Backend-specific parameters for memory, throughput, and quality optimization

These features are accessible through the `Qwen3ASRModel` Python API and are supported by both transformers and vLLM backends, with some restrictions noted below.

---

## Advanced Features Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        MultiAudio["Multiple Audio Inputs<br/>List[AudioLike]"]
        PerSampleLang["Per-Sample Language<br/>List[Optional[str]]"]
        PerSampleCtx["Per-Sample Context<br/>List[str]"]
    end
    
    subgraph "Processing Pipeline"
        Normalize["normalize_audios()<br/>Convert to mono 16kHz"]
        Chunk["split_audio_into_chunks()<br/>MAX_ASR_INPUT_SECONDS<br/>MAX_FORCE_ALIGN_INPUT_SECONDS"]
        BatchInfer["_infer_asr()<br/>max_inference_batch_size"]
        Parse["parse_asr_output()<br/>Extract language + text"]
        Align["forced_aligner.align()<br/>Optional timestamp generation"]
        Merge["Merge chunks<br/>_merge_align_results()"]
    end
    
    subgraph "Configuration"
        MaxBatch["max_inference_batch_size<br/>Control batch size"]
        MaxTokens["max_new_tokens<br/>Long audio support"]
        ReturnTS["return_time_stamps<br/>Enable forced aligner"]
        ForceLang["language parameter<br/>Force specific language"]
    end
    
    subgraph "Output"
        Results["List[ASRTranscription]<br/>language, text, time_stamps"]
    end
    
    MultiAudio --> Normalize
    PerSampleLang --> Chunk
    PerSampleCtx --> Chunk
    
    Normalize --> Chunk
    Chunk --> BatchInfer
    BatchInfer --> Parse
    Parse --> Align
    Align --> Merge
    Merge --> Results
    
    MaxBatch -.controls.-> BatchInfer
    MaxTokens -.controls.-> BatchInfer
    ReturnTS -.enables.-> Align
    ForceLang -.controls.-> Parse
    
    style Normalize fill:#f9f9f9
    style Chunk fill:#f9f9f9
    style BatchInfer fill:#e8e8e8
    style Align fill:#e8e8e8
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-446](), [qwen_asr/inference/utils.py]()

---

## Batch Processing Capabilities

The `transcribe()` method supports batch inference by accepting lists of audio inputs, with optional per-sample configuration for context and language.

### Batch Input Format

```mermaid
graph LR
    subgraph "Batch Input Structure"
        AudioList["audio: Union[AudioLike, List[AudioLike]]"]
        CtxList["context: Union[str, List[str]]"]
        LangList["language: Union[str, List[str], None]"]
    end
    
    subgraph "Broadcasting Rules"
        ScalarBcast["Scalar values broadcast<br/>to batch size N"]
        ListMatch["Lists must match<br/>batch size N"]
    end
    
    subgraph "Internal Chunking"
        ChunkMap["Each audio split into chunks<br/>AudioChunk.orig_index tracks mapping"]
        BatchProcess["Chunks batched by<br/>max_inference_batch_size"]
        MergeBack["Results merged back<br/>to N outputs"]
    end
    
    AudioList --> ScalarBcast
    CtxList --> ScalarBcast
    LangList --> ScalarBcast
    
    ScalarBcast --> ListMatch
    ListMatch --> ChunkMap
    ChunkMap --> BatchProcess
    BatchProcess --> MergeBack
    
    style ChunkMap fill:#f9f9f9
    style BatchProcess fill:#e8e8e8
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-365](), [qwen_asr/inference/qwen3_asr.py:368-378]()

### Broadcasting and Validation

The batch interface validates that all list parameters have matching lengths. Scalar values are automatically broadcast to match the batch size:

| Parameter | Scalar Behavior | List Behavior |
|-----------|----------------|---------------|
| `audio` | Single audio → List of length 1 | Must match batch size N |
| `context` | Broadcast to N copies | Must have length N |
| `language` | Broadcast to N copies | Must have length N |

The validation occurs at [qwen_asr/inference/qwen3_asr.py:341-355](), raising `ValueError` if batch sizes mismatch.

### Batch Size Control

The `max_inference_batch_size` parameter controls how many chunks are processed simultaneously:

- **Transformers backend**: Default 32, limits memory usage during `model.generate()`
- **vLLM backend**: Default -1 (unlimited), relies on vLLM's internal batching
- **Setting to -1**: Processes all chunks in a single batch (may cause OOM for large batches)

Chunking implementation at [qwen_asr/inference/qwen3_asr.py:504-517]() (transformers) and [qwen_asr/inference/qwen3_asr.py:533-537]() (vLLM).

**Sources**: [qwen_asr/inference/qwen3_asr.py:176-224](), [qwen_asr/inference/qwen3_asr.py:490-537]()

---

## Language Detection and Control

Qwen3-ASR provides automatic language identification for 52 languages and dialects, with the ability to force specific languages when needed.

### Language Processing Flow

```mermaid
graph TB
    subgraph "Language Parameter Processing"
        UserInput["language parameter<br/>None or str or List"]
        Normalize["normalize_language_name()<br/>Canonical form"]
        Validate["validate_language()<br/>Check SUPPORTED_LANGUAGES"]
    end
    
    subgraph "Prompt Construction"
        BasePrompt["_build_text_prompt()<br/>Chat template"]
        ForceSuffix["language X<asr_text><br/>Appended if language forced"]
        FinalPrompt["Final prompt"]
    end
    
    subgraph "Inference and Parsing"
        Generate["model.generate()<br/>Raw output"]
        ParseOutput["parse_asr_output()<br/>user_language parameter"]
        ExtractLang["Detected language field"]
        ExtractText["Transcription text"]
    end
    
    UserInput --> Normalize
    Normalize --> Validate
    Validate --> BasePrompt
    
    BasePrompt --> ForceSuffix
    ForceSuffix --> FinalPrompt
    FinalPrompt --> Generate
    
    Generate --> ParseOutput
    Validate -.user_language.-> ParseOutput
    ParseOutput --> ExtractLang
    ParseOutput --> ExtractText
    
    style ForceSuffix fill:#f9f9f9
    style ParseOutput fill:#e8e8e8
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:357-364](), [qwen_asr/inference/qwen3_asr.py:454-465](), [qwen_asr/inference/utils.py]()

### Automatic Language Detection

When `language=None`, the model automatically detects the language from audio:

1. The output format includes a language identifier: `"language {Language}<asr_text>{transcription}"`
2. `parse_asr_output()` extracts the detected language from this format
3. For multi-language chunks, languages are merged using `merge_languages()` at [qwen_asr/inference/qwen3_asr.py:440]()

The supported language list is available via `model.get_supported_languages()` at [qwen_asr/inference/qwen3_asr.py:290-297](), defined in `SUPPORTED_LANGUAGES` constant.

### Forcing a Specific Language

When `language` is provided:

1. Language name is normalized (e.g., "english" → "English") at [qwen_asr/inference/utils.py]()
2. Validated against supported languages at [qwen_asr/inference/qwen3_asr.py:363]()
3. Prompt suffix `"language {Language}<asr_text>"` is appended at [qwen_asr/inference/qwen3_asr.py:463-464]()
4. This forces the model to output text-only (no language tag)
5. `parse_asr_output(user_language=...)` assumes the forced language at [qwen_asr/inference/qwen3_asr.py:389]()

### Per-Sample Language Configuration

Batch processing supports different languages for each audio:

```python
# Mixed automatic and forced languages
results = model.transcribe(
    audio=["audio1.wav", "audio2.wav", "audio3.wav"],
    language=[None, "Chinese", "English"]  # Auto-detect, Chinese, English
)
```

The per-sample language processing occurs at [qwen_asr/inference/qwen3_asr.py:347-364]().

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-365](), [qwen_asr/inference/qwen3_asr.py:454-465](), [qwen_asr/inference/utils.py]()

---

## Timestamp Generation

Word and character-level timestamps are generated via the `Qwen3ForcedAligner` model, which supports 11 languages: Chinese, English, Cantonese, French, German, Italian, Japanese, Korean, Portuguese, Russian, and Spanish.

### Forced Aligner Integration

```mermaid
graph TB
    subgraph "Initialization"
        InitASR["Qwen3ASRModel.from_pretrained()<br/>or .LLM()"]
        AlignerParam["forced_aligner parameter<br/>Model path or repo"]
        AlignerKwargs["forced_aligner_kwargs<br/>Device, dtype, etc"]
        InitAligner["Qwen3ForcedAligner.from_pretrained()"]
    end
    
    subgraph "Transcription with Timestamps"
        TranscribeCall["model.transcribe()<br/>return_time_stamps=True"]
        ChunkSplit["split_audio_into_chunks()<br/>MAX_FORCE_ALIGN_INPUT_SECONDS"]
        ASRInference["_infer_asr()<br/>Generate transcription"]
        FilterEmpty["Filter empty text chunks"]
        BatchAlign["forced_aligner.align()<br/>Batched by max_inference_batch_size"]
        OffsetFix["_offset_align_result()<br/>Add chunk offset_sec"]
        MergeAlign["_merge_align_results()<br/>Concatenate items"]
    end
    
    subgraph "Output Structure"
        Result["ASRTranscription.time_stamps<br/>ForcedAlignResult object"]
        Items["items: List[AlignItem]<br/>text, start_time, end_time"]
    end
    
    InitASR --> AlignerParam
    AlignerParam --> InitAligner
    AlignerKwargs --> InitAligner
    InitAligner --> TranscribeCall
    
    TranscribeCall --> ChunkSplit
    ChunkSplit --> ASRInference
    ASRInference --> FilterEmpty
    FilterEmpty --> BatchAlign
    BatchAlign --> OffsetFix
    OffsetFix --> MergeAlign
    MergeAlign --> Result
    Result --> Items
    
    style ChunkSplit fill:#f9f9f9
    style BatchAlign fill:#e8e8e8
    style OffsetFix fill:#f9f9f9
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:176-224](), [qwen_asr/inference/qwen3_asr.py:393-444]()

### Chunking for Forced Alignment

When `return_time_stamps=True`, the maximum chunk size is reduced from `MAX_ASR_INPUT_SECONDS` to `MAX_FORCE_ALIGN_INPUT_SECONDS` to ensure alignment quality. This is determined at [qwen_asr/inference/qwen3_asr.py:366]():

```python
max_chunk_sec = MAX_FORCE_ALIGN_INPUT_SECONDS if return_time_stamps else MAX_ASR_INPUT_SECONDS
```

The constants are defined in [qwen_asr/inference/utils.py]().

### Timestamp Offset Correction

Each audio chunk has an `offset_sec` field tracking its position in the original audio. The `_offset_align_result()` method at [qwen_asr/inference/qwen3_asr.py:539-561]() shifts all timestamps by this offset:

```python
start_time = round(it.start_time + offset_sec, 3)
end_time = round(it.end_time + offset_sec, 3)
```

This ensures that timestamps in the merged result are relative to the original audio's timeline.

### Merging Alignment Results

The `_merge_align_results()` method at [qwen_asr/inference/qwen3_asr.py:563-582]() concatenates `items` from all chunk alignment results:

1. Filters out `None` results (empty text chunks)
2. Extracts all `items` from each `ForcedAlignResult`
3. Constructs a new `ForcedAlignResult` with concatenated items

The merged timestamps are continuous because of the offset correction in the previous step.

### Batch Size Considerations

Forced alignment is batched separately from ASR inference using the same `max_inference_batch_size` parameter at [qwen_asr/inference/qwen3_asr.py:411-418]():

```python
for a_chunk, t_chunk, l_chunk in zip(
    chunk_list(to_align_audio, self.max_inference_batch_size),
    chunk_list(to_align_text, self.max_inference_batch_size),
    chunk_list(to_align_lang, self.max_inference_batch_size),
):
    aligned_results.extend(
        self.forced_aligner.align(audio=a_chunk, text=t_chunk, language=l_chunk)
    )
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:335-336](), [qwen_asr/inference/qwen3_asr.py:366-444](), [qwen_asr/inference/qwen3_asr.py:539-582]()

---

## Handling Long Audio Files

Qwen3-ASR automatically chunks long audio files to handle arbitrarily long inputs, then merges results while preserving temporal coherence.

### Audio Chunking Pipeline

```mermaid
graph TB
    subgraph "Input Audio"
        LongAudio["Long audio waveform<br/>Any length"]
    end
    
    subgraph "Chunking Process"
        ChunkFunc["split_audio_into_chunks()<br/>wav, sr, max_chunk_sec"]
        ChunkSize["MAX_ASR_INPUT_SECONDS=300<br/>or MAX_FORCE_ALIGN_INPUT_SECONDS"]
        ChunkList["List[(wav, offset_sec)]<br/>Tuples of chunk + position"]
        WrapChunk["AudioChunk dataclass<br/>orig_index, chunk_index, offset_sec"]
    end
    
    subgraph "Processing Chunks"
        InferChunks["_infer_asr()<br/>Process all chunks"]
        ParseChunks["parse_asr_output()<br/>Extract lang + text per chunk"]
        AlignChunks["forced_aligner.align()<br/>Optional per chunk"]
        OffsetAlign["_offset_align_result()<br/>Add offset_sec to timestamps"]
    end
    
    subgraph "Merging Results"
        GroupByOrig["Group by orig_index<br/>Restore original order"]
        ConcatText["Concatenate text chunks<br/>out_texts[i].join()"]
        MergeLang["merge_languages()<br/>Combine detected languages"]
        MergeTS["_merge_align_results()<br/>Concatenate timestamps"]
    end
    
    subgraph "Output"
        FinalResult["ASRTranscription<br/>language, text, time_stamps"]
    end
    
    LongAudio --> ChunkFunc
    ChunkSize --> ChunkFunc
    ChunkFunc --> ChunkList
    ChunkList --> WrapChunk
    
    WrapChunk --> InferChunks
    InferChunks --> ParseChunks
    ParseChunks --> AlignChunks
    AlignChunks --> OffsetAlign
    
    OffsetAlign --> GroupByOrig
    GroupByOrig --> ConcatText
    GroupByOrig --> MergeLang
    GroupByOrig --> MergeTS
    
    ConcatText --> FinalResult
    MergeLang --> FinalResult
    MergeTS --> FinalResult
    
    style ChunkFunc fill:#f9f9f9
    style GroupByOrig fill:#e8e8e8
    style MergeTS fill:#f9f9f9
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:366-446](), [qwen_asr/inference/utils.py]()

### Chunking Implementation

The `split_audio_into_chunks()` function (defined in [qwen_asr/inference/utils.py]()) splits audio based on `max_chunk_sec`:

1. For audio ≤ `max_chunk_sec`: Returns single chunk with `offset_sec=0.0`
2. For longer audio: Splits into non-overlapping chunks
3. Each chunk returned as `(wav_chunk, offset_sec)` tuple

Chunks are wrapped in the `AudioChunk` dataclass at [qwen_asr/inference/qwen3_asr.py:376-377]():

```python
chunks.append(AudioChunk(
    orig_index=i,          # Original sample index
    chunk_index=j,         # Chunk number within sample
    wav=cwav,              # Chunk waveform
    sr=SAMPLE_RATE,        # 16000 Hz
    offset_sec=offset_sec  # Position in original audio
))
```

### Chunk Processing

All chunks are flattened into a single list and processed together at [qwen_asr/inference/qwen3_asr.py:380-383]():

```python
chunk_ctx: List[str] = [ctxs[c.orig_index] for c in chunks]
chunk_lang: List[Optional[str]] = [langs_norm[c.orig_index] for c in chunks]
chunk_wavs: List[np.ndarray] = [c.wav for c in chunks]
raw_outputs = self._infer_asr(chunk_ctx, chunk_wavs, chunk_lang)
```

This allows batching chunks from multiple original audio files together.

### Result Merging

Results are grouped back by `orig_index` at [qwen_asr/inference/qwen3_asr.py:426-444]():

```python
out_langs: List[List[str]] = [[] for _ in range(n)]
out_texts: List[List[str]] = [[] for _ in range(n)]
out_aligns: List[List[Any]] = [[] for _ in range(n)]

for c, lang, txt, al in zip(chunks, per_chunk_lang, per_chunk_text, per_chunk_align):
    out_langs[c.orig_index].append(lang)
    out_texts[c.orig_index].append(txt)
    if return_time_stamps and al is not None:
        out_aligns[c.orig_index].append(al)

results: List[ASRTranscription] = []
for i in range(n):
    merged_text = "".join([t for t in out_texts[i] if t is not None])
    merged_language = merge_languages(out_langs[i])
    merged_align = None
    if return_time_stamps:
        merged_align = self._merge_align_results(out_aligns[i])
    results.append(ASRTranscription(
        language=merged_language, 
        text=merged_text, 
        time_stamps=merged_align
    ))
```

The text concatenation uses simple string joining without separators. Language merging combines unique detected languages with commas.

### Maximum Token Configuration

The `max_new_tokens` parameter must be set appropriately for long audio:

- **Transformers backend**: Default 512, set at initialization via `max_new_tokens` parameter
- **vLLM backend**: Default 4096, controlled via `SamplingParams.max_tokens`

For very long audio files, increase this value to avoid truncation. The parameter is used at [qwen_asr/inference/qwen3_asr.py:510]() (transformers) and [qwen_asr/inference/qwen3_asr.py:272]() (vLLM).

**Sources**: [qwen_asr/inference/qwen3_asr.py:182-183](), [qwen_asr/inference/qwen3_asr.py:233](), [qwen_asr/inference/qwen3_asr.py:366-446]()

---

## Configuration Reference

### Initialization Parameters

| Parameter | Type | Default | Backend | Description |
|-----------|------|---------|---------|-------------|
| `max_inference_batch_size` | `int` | 32 (TF), -1 (vLLM) | Both | Limits batch size for inference. -1 means unlimited. |
| `max_new_tokens` | `int` | 512 (TF), 4096 (vLLM) | Both | Maximum tokens to generate. Increase for long audio. |
| `forced_aligner` | `str` | `None` | Both | Path/repo for forced aligner model. Required for timestamps. |
| `forced_aligner_kwargs` | `Dict` | `None` | Both | Kwargs passed to `Qwen3ForcedAligner.from_pretrained()`. |
| `device_map` | `str` | - | Transformers | Device placement (e.g., `"cuda:0"`, `"auto"`). |
| `dtype` | `torch.dtype` | - | Transformers | Model dtype (e.g., `torch.bfloat16`). |
| `attn_implementation` | `str` | - | Transformers | Attention implementation (`"flash_attention_2"`). |
| `gpu_memory_utilization` | `float` | 0.9 | vLLM | Fraction of GPU memory for vLLM (0.0-1.0). |

**Sources**: [qwen_asr/inference/qwen3_asr.py:145-224](), [qwen_asr/inference/qwen3_asr.py:226-288]()

### Transcription Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | `AudioLike` or `List[AudioLike]` | Required | Audio input(s): path, URL, base64, or `(np.ndarray, sr)`. |
| `context` | `str` or `List[str]` | `""` | Context string(s). Scalar broadcasts to batch size. |
| `language` | `str` or `List[str]` or `None` | `None` | Force specific language(s). `None` for auto-detection. |
| `return_time_stamps` | `bool` | `False` | Generate word/character timestamps via forced aligner. |

**Sources**: [qwen_asr/inference/qwen3_asr.py:300-334]()

### Streaming Parameters (vLLM Only)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `context` | `str` | `""` | Context for streaming session. |
| `language` | `str` or `None` | `None` | Force language for streaming session. |
| `unfixed_chunk_num` | `int` | 2 | First N chunks don't use previous output as prefix. |
| `unfixed_token_num` | `int` | 5 | Rollback K tokens from prefix after `unfixed_chunk_num`. |
| `chunk_size_sec` | `float` | 2.0 | Audio chunk size in seconds for streaming. |

**Sources**: [qwen_asr/inference/qwen3_asr.py:584-655]()

### Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_ASR_INPUT_SECONDS` | 300 | Maximum chunk duration for standard ASR (5 minutes). |
| `MAX_FORCE_ALIGN_INPUT_SECONDS` | Smaller | Maximum chunk for forced alignment (better accuracy). |
| `SAMPLE_RATE` | 16000 | Required sample rate for all audio inputs. |

**Sources**: [qwen_asr/inference/utils.py](), [qwen_asr/inference/qwen3_asr.py:34-36]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 10 Benchmarking · fetched 2026-11-19 -->

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/evaluate_yt_commons.py](benchmark/evaluate_yt_commons.py)
- [benchmark/requirements.benchmark.txt](benchmark/requirements.benchmark.txt)
- [benchmark/wer_benchmark.py](benchmark/wer_benchmark.py)

</details>



The benchmarking system provides comprehensive evaluation tools for measuring the performance and accuracy of faster-whisper transcription models. This includes Word Error Rate (WER) evaluation on standard ASR datasets, performance profiling, and comparative analysis capabilities.

The benchmarking infrastructure supports evaluation on multiple datasets including LibriSpeech and YouTube Commons, with automated metric computation and text normalization. For basic usage instructions, see page 6.1. For advanced configuration options, see page 6.2.

## Benchmarking Architecture

The benchmarking system consists of specialized evaluation scripts that leverage both single-file and batched inference pipelines to measure transcription accuracy and performance across different datasets and model configurations.

```mermaid
graph TB
    subgraph "Benchmark Scripts"
        WER_BENCH["wer_benchmark.py"]
        YT_EVAL["evaluate_yt_commons.py"]
    end
    
    subgraph "Data Sources"
        LIBRI["LibriSpeech ASR Dataset"]
        YT_COMMONS["YouTube Commons ASR Dataset"]
        YT_DOWNLOAD["YouTube Video Downloads"]
    end
    
    subgraph "Inference Engines"
        WHISPER_MODEL["WhisperModel"]
        BATCHED_PIPELINE["BatchedInferencePipeline"]
    end
    
    subgraph "Evaluation Components"
        NORMALIZER["EnglishTextNormalizer"]
        JIWER["jiwer WER Calculation"]
        TQDM["Progress Tracking"]
    end
    
    subgraph "Dependencies"
        DATASETS["datasets library"]
        TRANSFORMERS["transformers library"]
        PYTUBEFIX["pytubefix YouTube API"]
    end
    
    WER_BENCH --> LIBRI
    WER_BENCH --> WHISPER_MODEL
    WER_BENCH --> NORMALIZER
    WER_BENCH --> JIWER
    
    YT_EVAL --> YT_COMMONS
    YT_EVAL --> YT_DOWNLOAD
    YT_EVAL --> BATCHED_PIPELINE
    YT_EVAL --> NORMALIZER
    YT_EVAL --> JIWER
    
    LIBRI --> DATASETS
    YT_COMMONS --> DATASETS
    YT_DOWNLOAD --> PYTUBEFIX
    NORMALIZER --> TRANSFORMERS
```

Sources: [benchmark/wer_benchmark.py:1-60](), [benchmark/evaluate_yt_commons.py:1-81](), [benchmark/requirements.benchmark.txt:1-7]()

## WER Evaluation Workflow

The Word Error Rate evaluation process follows a standardized pipeline from audio input through transcription to final metric calculation, with text normalization ensuring consistent comparison between hypothesis and reference transcriptions.

```mermaid
flowchart LR
    subgraph "Data Loading"
        DATASET_LOAD["load_dataset()"]
        AUDIO_DECODE["decode_audio()"]
        STREAMING["streaming=True"]
    end
    
    subgraph "Model Inference"
        MODEL_INIT["WhisperModel('large-v3')"]
        TRANSCRIBE["model.transcribe()"]
        BATCH_TRANSCRIBE["pipeline.transcribe()"]
    end
    
    subgraph "Text Processing"
        NORM_LOAD["EnglishTextNormalizer"]
        NORM_HYPO["normalizer(transcription)"]
        NORM_REF["normalizer(reference)"]
    end
    
    subgraph "Metric Calculation"
        WER_CALC["wer(hypothesis, reference)"]
        RESULT["WER: %.3f"]
    end
    
    DATASET_LOAD --> AUDIO_DECODE
    AUDIO_DECODE --> STREAMING
    STREAMING --> MODEL_INIT
    MODEL_INIT --> TRANSCRIBE
    MODEL_INIT --> BATCH_TRANSCRIBE
    
    TRANSCRIBE --> NORM_LOAD
    BATCH_TRANSCRIBE --> NORM_LOAD
    NORM_LOAD --> NORM_HYPO
    NORM_LOAD --> NORM_REF
    
    NORM_HYPO --> WER_CALC
    NORM_REF --> WER_CALC
    WER_CALC --> RESULT
```

Sources: [benchmark/wer_benchmark.py:25-59](), [benchmark/evaluate_yt_commons.py:49-80]()

## Dataset Support

The benchmarking system supports multiple evaluation datasets with different characteristics and use cases:

| Dataset | Script | Audio Source | Language | Streaming | Batch Size |
|---------|--------|--------------|----------|-----------|------------|
| LibriSpeech ASR | `wer_benchmark.py` | Clean validation set | English | Yes | 16 |
| YouTube Commons | `evaluate_yt_commons.py` | YouTube videos | English | Yes | 8 |

### LibriSpeech Evaluation

The LibriSpeech benchmark uses the `clean` validation split with streaming mode to evaluate transcription accuracy on high-quality read speech:

```python
# Key components from wer_benchmark.py
dataset = load_dataset("librispeech_asr", "clean", split="validation", streaming=True)
model = WhisperModel(model_path, device="cuda")
```

The evaluation processes audio samples in batches of 16, extracting transcriptions and computing WER against ground truth text [benchmark/wer_benchmark.py:26-41]().

### YouTube Commons Evaluation

The YouTube Commons benchmark downloads videos directly from YouTube URLs and evaluates on real-world conversational speech:

```python
# Key components from evaluate_yt_commons.py
dataset = load_dataset("mobiuslabsgmbh/youtube-commons-asr-eval", streaming=True)
pipeline = BatchedInferencePipeline(model, device="cuda")
```

This benchmark includes video download functionality with error handling for unavailable videos [benchmark/evaluate_yt_commons.py:17-33]().

Sources: [benchmark/wer_benchmark.py:25-26](), [benchmark/evaluate_yt_commons.py:49-53]()

## Performance Profiling Dependencies

The benchmarking system includes performance monitoring capabilities through specialized dependencies defined in `requirements.benchmark.txt`:

| Package | Purpose | Usage Context |
|---------|---------|---------------|
| `transformers` | Text normalization | Reference processing |
| `jiwer` | WER calculation | Accuracy metrics |
| `datasets` | Dataset loading | Evaluation data |
| `memory_profiler` | Memory usage tracking | Performance analysis |
| `py3nvml` | GPU memory monitoring | CUDA device profiling |
| `pytubefix` | YouTube downloads | Video acquisition |

These dependencies enable comprehensive performance analysis including memory usage patterns and GPU utilization during inference. The `memory_profiler` and `py3nvml` packages specifically support detailed resource monitoring during benchmark execution.

Sources: [benchmark/requirements.benchmark.txt:1-6]()

## Text Normalization

Both benchmarking scripts use the `EnglishTextNormalizer` from the transformers library to ensure consistent text comparison:

```python
# Normalization configuration
with open(os.path.join(os.path.dirname(__file__), "normalizer.json"), "r") as f:
    normalizer = EnglishTextNormalizer(json.load(f))

# Applied to both predictions and references
all_transcriptions = [normalizer(transcription) for transcription in all_transcriptions]
all_references = [normalizer(reference) for reference in all_references]
```

This normalization handles punctuation, capitalization, and formatting differences to focus WER calculation on semantic accuracy rather than formatting variations [benchmark/wer_benchmark.py:28-55](), [benchmark/evaluate_yt_commons.py:46-76]().

## Benchmark Execution

Both benchmarking scripts support configurable evaluation scope through command-line arguments:

```bash
# Evaluate all available samples
python benchmark/wer_benchmark.py

# Evaluate specific number of samples
python benchmark/wer_benchmark.py --audio_numb 100
```

The `--audio_numb` parameter allows limiting evaluation to a specific number of audio files for faster iteration during development [benchmark/wer_benchmark.py:13-20](), [benchmark/evaluate_yt_commons.py:37-44]().

## Inference Pipeline Comparison

The benchmarking system demonstrates both single-file and batched inference approaches:

| Script | Inference Method | Batch Processing | Use Case |
|--------|------------------|------------------|----------|
| `wer_benchmark.py` | `WhisperModel.transcribe()` | Dataset-level batching | Single-file accuracy |
| `evaluate_yt_commons.py` | `BatchedInferencePipeline.transcribe()` | Optimized batching | High-throughput evaluation |

The YouTube Commons benchmark specifically uses `BatchedInferencePipeline` with `batch_size=8` to demonstrate optimized inference performance [benchmark/evaluate_yt_commons.py:62-67]().

Sources: [benchmark/wer_benchmark.py:32-38](), [benchmark/evaluate_yt_commons.py:62-67]()

---


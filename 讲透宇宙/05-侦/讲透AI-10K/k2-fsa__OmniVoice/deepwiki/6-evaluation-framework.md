<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/OmniVoice · page 6 Evaluation Framework · fetched 2026-11-19 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/evaluation.md](docs/evaluation.md)
- [examples/run_eval.sh](examples/run_eval.sh)
- [omnivoice/eval/__init__.py](omnivoice/eval/__init__.py)
- [omnivoice/eval/utils.py](omnivoice/eval/utils.py)

</details>



The OmniVoice evaluation framework provides a comprehensive suite of tools to measure the performance of speech generation models across three primary dimensions: intelligibility, speaker similarity, and naturalness. The system supports multiple standardized test sets and leverages specialized Automatic Speech Recognition (ASR) backends tailored to specific languages and datasets.

## System Overview

The evaluation architecture is designed to be modular, allowing users to run individual metric scripts or execute a full pipeline across various benchmarks. It utilizes a centralized directory for evaluation models and datasets, typically managed via the `run_eval.sh` entry point.

### Evaluation Workflow

The following diagram illustrates the relationship between the inference process and the evaluation subsystems:

**OmniVoice Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Inference Space"
        A["omnivoice.cli.infer_batch"] -- "Generates" --> B["Audio Results (.wav)"]
        C["Test List (.jsonl)"] -- "Provides Metadata" --> A
    end

    subgraph "Metric Subsystems"
        B --> D["WER/CER Subsystem"]
        B --> E["Speaker Sim Subsystem"]
        B --> F["UTMOS Subsystem"]
        
        C --> D
        C --> E
        C --> F
    end

    subgraph "Code Entity Space"
        D --- D1["omnivoice.eval.wer"]
        E --- E1["omnivoice.eval.speaker_similarity.sim"]
        F --- F1["omnivoice.eval.mos.utmos"]
    end
```

**Sources:** [docs/evaluation.md:1-13](), [examples/run_eval.sh:116-144]()

## Supported Metrics

OmniVoice evaluates generated speech using three industry-standard metrics:

| Metric | Description | Key Code Entities |
|---|---|---|
| **WER / CER** | **Word/Character Error Rate**: Measures intelligibility by transcribing audio via ASR and comparing it to reference text. | `omnivoice.eval.wer` |
| **SIM-o** | **Speaker Similarity**: Calculates the cosine similarity between embeddings of the reference audio and generated audio. | `omnivoice.eval.speaker_similarity.sim` |
| **UTMOS** | **Naturalness (MOS)**: A neural network-based Mean Opinion Score (MOS) predictor that rates the "human-likeness" of audio. | `omnivoice.eval.mos.utmos` |

For details on the transcription backends and normalization, see [Word Error Rate (WER/CER) Evaluation](#6.1).
For details on the embedding models and similarity computation, see [Speaker Similarity (SIM-o) Evaluation](#6.2).
For details on the UTMOS architecture and scoring, see [UTMOS (Naturalness / MOS) Evaluation](#6.3).

**Sources:** [docs/evaluation.md:34-48]()

## Supported Test Sets

The framework includes automated scripts to download and evaluate on several major benchmarks. Each benchmark uses a specific ASR model to ensure consistency with existing literature.

| Test Set | Language(s) | ASR Backend |
|---|---|---|
| **LibriSpeech-PC** | English | HuBERT-based ASR |
| **Seed-TTS** | English, Chinese | Whisper (en) / Paraformer (zh) |
| **FLEURS** | 102 Languages | Omnilingual-ASR |
| **MiniMax** | 24 Languages | Whisper / Paraformer |

**Sources:** [docs/evaluation.md:5-13](), [examples/run_eval.sh:52-61]()

## Running the Evaluation Suite

The primary entry point for evaluation is the `examples/run_eval.sh` script. This script automates the multi-stage process of data preparation, batch inference, and metric calculation.

### Execution Stages

1.  **Stage 1: Preparation** - Downloads evaluation models from `k2-fsa/TTS_eval_models` and datasets from `k2-fsa/TTS_eval_datasets` [examples/run_eval.sh:67-109]().
2.  **Stage 2-6: Benchmark Execution** - Performs batch inference using `omnivoice.cli.infer_batch` followed by metric computation for each specific test set [examples/run_eval.sh:116-215]().

### Common Utilities

The evaluation system shares core audio processing logic in `omnivoice/eval/utils.py`. The `load_eval_waveform` function handles essential preprocessing tasks to ensure audio is in the correct format for evaluation models.

**Evaluation Utility Mapping**
```mermaid
graph LR
    subgraph "Utility Functions"
        LW["load_eval_waveform"]
    end

    subgraph "Processing Logic"
        LW --> SR["Resampling (torchaudio.functional.resample)"]
        LW --> MC["Mono Conversion (mean)"]
        LW --> TR["Truncation (max_seconds)"]
    end

    subgraph "File Location"
        LW --- F1["omnivoice/eval/utils.py"]
    end
```

**Sources:** [omnivoice/eval/utils.py:26-82](), [examples/run_eval.sh:15-43]()

## Child Pages

- [Word Error Rate (WER/CER) Evaluation](#6.1) — Details the ASR backends (HuBERT, Whisper, Paraformer, SenseVoice), text normalization rules, and per-language evaluation logic.
- [Speaker Similarity (SIM-o) Evaluation](#6.2) — Covers the ECAPA-TDNN and WavLM-Large architectures used for speaker verification and multi-GPU similarity scoring.
- [UTMOS (Naturalness / MOS) Evaluation](#6.3) — Details the UTMOS model implementation and the process for generating naturalness scores.

---


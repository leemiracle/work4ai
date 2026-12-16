<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PERFORMANCE.md](PERFORMANCE.md)
- [README.md](README.md)
- [recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml](recipes/timers-and-such/direct/hparams/train_with_wav2vec2.yaml)
- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/dataio/__init__.py](speechbrain/dataio/__init__.py)
- [speechbrain/dataio/dataio.py](speechbrain/dataio/dataio.py)
- [speechbrain/dataio/dataset.py](speechbrain/dataio/dataset.py)
- [speechbrain/dataio/legacy.py](speechbrain/dataio/legacy.py)
- [speechbrain/decoders/__init__.py](speechbrain/decoders/__init__.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/lm/__init__.py](speechbrain/lm/__init__.py)
- [speechbrain/lobes/__init__.py](speechbrain/lobes/__init__.py)
- [speechbrain/lobes/models/ContextNet.py](speechbrain/lobes/models/ContextNet.py)
- [speechbrain/lobes/models/convolution.py](speechbrain/lobes/models/convolution.py)
- [speechbrain/lobes/models/fairseq_wav2vec.py](speechbrain/lobes/models/fairseq_wav2vec.py)
- [speechbrain/lobes/models/transformer/Conformer.py](speechbrain/lobes/models/transformer/Conformer.py)
- [speechbrain/lobes/models/transformer/Transformer.py](speechbrain/lobes/models/transformer/Transformer.py)
- [speechbrain/lobes/models/transformer/TransformerASR.py](speechbrain/lobes/models/transformer/TransformerASR.py)
- [speechbrain/lobes/models/transformer/TransformerLM.py](speechbrain/lobes/models/transformer/TransformerLM.py)
- [speechbrain/lobes/models/transformer/TransformerSE.py](speechbrain/lobes/models/transformer/TransformerSE.py)
- [speechbrain/nnet/__init__.py](speechbrain/nnet/__init__.py)
- [speechbrain/nnet/attention.py](speechbrain/nnet/attention.py)
- [speechbrain/nnet/complex_networks/__init__.py](speechbrain/nnet/complex_networks/__init__.py)
- [speechbrain/nnet/complex_networks/c_RNN.py](speechbrain/nnet/complex_networks/c_RNN.py)
- [speechbrain/nnet/quaternion_networks/__init__.py](speechbrain/nnet/quaternion_networks/__init__.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/nnet/transducer/__init__.py](speechbrain/nnet/transducer/__init__.py)
- [speechbrain/tokenizers/SentencePiece.py](speechbrain/tokenizers/SentencePiece.py)
- [speechbrain/tokenizers/__init__.py](speechbrain/tokenizers/__init__.py)
- [speechbrain/utils/__init__.py](speechbrain/utils/__init__.py)
- [speechbrain/utils/bleu.py](speechbrain/utils/bleu.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/edit_distance.py](speechbrain/utils/edit_distance.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/metric_stats.py](speechbrain/utils/metric_stats.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [speechbrain/utils/train_logger.py](speechbrain/utils/train_logger.py)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/unittests/test_g2p.py](tests/unittests/test_g2p.py)
- [tests/unittests/test_metrics.py](tests/unittests/test_metrics.py)
- [tests/unittests/test_tokenizer.py](tests/unittests/test_tokenizer.py)
- [tests/unittests/test_transformer_src_tgt_masks.py](tests/unittests/test_transformer_src_tgt_masks.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)
- [tools/compute_wer.py](tools/compute_wer.py)

</details>



## Purpose and Scope

This page defines codebase-specific terminology, core abstractions, evaluation metrics, data structures, and architectural jargon used throughout the SpeechBrain toolkit. Each entry provides technical implementation details, operational data flows, and direct citations to the underlying source code entities.

---

## Core Training and Experiment Infrastructure

### Brain
The `Brain` class (`sb.core.Brain`) is the core training orchestrator in SpeechBrain. It encapsulates boilerplate training, validation, and testing loops, parameter optimization, gradient accumulation, and hook registration. Subclasses override methods such as `compute_forward()` and `compute_objectives()` to define custom neural network operations and loss computations.

* **Implementation & Code Pointer:** Defined in `[speechbrain/core.py:156-184]()`.
* **Data Flow:** During `fit()`, the training loop iterates over data loaders, invokes `fit_batch()`, which internally calls `compute_forward()` followed by `compute_objectives()`, executes backward passes, and updates weights.

### Stage
An enumeration (`sb.core.Stage`) representing the execution phase of an experiment. It defines three states: `TRAIN`, `VALID`, and `TEST`. It is passed to hook methods and batch processing functions to conditionally execute evaluation metrics or gradient updates.

* **Implementation & Code Pointer:** Defined in `[speechbrain/core.py:148-154]()`.

### Recoverable & Checkpointer
A `recoverable` is any stateful object (such as a PyTorch `nn.Module`, optimizer, scheduler, or custom counter) whose state can be saved to disk and restored via the `Checkpointer` class (`sb.utils.checkpoints.Checkpointer`). Checkpoints store object states in individual `.ckpt` files alongside a metadata YAML file (`CKPT.yaml`).

* **Implementation & Code Pointer:** Defined in `[speechbrain/utils/checkpoints.py:25-48]()`.

### HyperPyYAML & hparams
`HyperPyYAML` is an extension of YAML that integrates Python expressions, function calls, and object instantiation directly into configuration files. In SpeechBrain recipes, `hparams` refers to the loaded hyperparameter dictionary or namespace parsed from these YAML configuration files.

* **Implementation & Code Pointer:** Experiment creation and YAML resolution are implemented in `[speechbrain/core.py:62-105]()`.

---

## Diagram: Training Orchestration and Recovery

The following diagram bridges natural language training concepts to their corresponding classes and methods in the SpeechBrain codebase.

```mermaid
graph TD
    A["Experiment YAML Configuration"] -->|Resolved via HyperPyYAML| B["hparams Dictionary"]
    B -->|Passed to| C["Brain Class (core.py)"]
    C -->|Orchestrates Stages| D["Stage Enum (TRAIN, VALID, TEST)"]
    C -->|Delegates State Saving| E["Checkpointer (checkpoints.py)"]
    E -->|Manages| F["Recoverable Modules & Optimizers"]
    
    style C fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: [speechbrain/core.py:62-184](), [speechbrain/utils/checkpoints.py:25-48]()*

---

## Data Pipeline and Tokenization

### DynamicItemDataset
`DynamicItemDataset` is SpeechBrain's core dataset class. Unlike traditional PyTorch datasets that pre-load or statically transform data items, `DynamicItemDataset` allows users to register dynamic data processing functions (dynamic items) that execute lazily on-the-fly when samples are retrieved by index.

* **Implementation & Code Pointer:** Defined in `[speechbrain/dataio/dataset.py:1-50]()` (referenced via `[speechbrain/dataio/dataio.py:1-40]()`).

### BPE (Byte-Pair Encoding) & SentencePiece
BPE is a subword tokenization algorithm that iteratively merges frequent character pairs. SpeechBrain integrates Google's `SentencePiece` library (`sb.tokenizers.SentencePiece.SentencePiece`) to train unsupervised tokenizers supporting BPE, Unigram language models, and character-level tokenization.

* **Implementation & Code Pointer:** Defined in `[speechbrain/tokenizers/SentencePiece.py:24-122]()`.

---

## Diagram: Tokenization and Architecture Mapping

The following diagram associates high-level NLP tokenization and transformer architecture concepts with their respective Python classes in SpeechBrain.

```mermaid
graph TD
    A["Subword Tokenization (BPE/Unigram)"] -->|Implemented by| B["SentencePiece (SentencePiece.py)"]
    B -->|Encodes/Decodes Text| C["TransformerASR (TransformerASR.py)"]
    C -->|Inherits Interface| D["TransformerInterface (Transformer.py)"]
    D -->|Utilizes Attention| E["RelPosEncXL / MultiHeadAttention (attention.py)"]
    
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Sources: [speechbrain/tokenizers/SentencePiece.py:24-122](), [speechbrain/lobes/models/transformer/TransformerASR.py:169-197](), [speechbrain/lobes/models/transformer/Transformer.py:24-97](), [speechbrain/nnet/attention.py:1-25]() *

---

## Loss Functions, Metrics, and Evaluation Jargon

### PIT (Permutation Invariant Training)
A training strategy used for multi-talker speech separation and enhancement. Because the assignment of speaker streams in the output to target speakers is ambiguous, PIT computes losses across all possible speaker permutation orderings and selects the permutation yielding the minimum loss.

* **Implementation & Code Pointer:** Implemented across separation recipes and loss utility modules.

### CTC (Connectionist Temporal Classification)
A loss function and decoding framework used for sequence-to-sequence tasks (such as ASR) where alignments between input acoustic frames and target text labels are unknown. CTC sums probabilities over all valid alignments using dynamic programming.

* **Implementation & Code Pointer:** Supported via PyTorch native CTC loss integrations and decoding modules in `[speechbrain/decoders/__init__.py]()`.

### SI-SNR (Scale-Invariant Source-to-Noise Ratio)
A standard objective metric and loss function for speech separation and enhancement. SI-SNR measures the ratio between the scaled target signal and artifact/noise energy, invariant to global amplitude scaling differences.

* **Implementation & Code Pointer:** Implemented in speech enhancement and separation metric utilities.

### WER / CER (Word / Character Error Rate)
Metrics evaluating automatic speech recognition (ASR) performance. WER and CER compute the Levenshtein distance (insertions, deletions, and substitutions) between decoded text hypotheses and reference transcripts, aggregated via `MetricStats`.

* **Implementation & Code Pointer:** Defined in `[speechbrain/utils/metric_stats.py:31-70]()` and `[speechbrain/utils/edit_distance.py:1-35]()`.

### DER (Diarization Error Rate)
The standard evaluation metric for speaker diarization ("who spoke when"). DER computes the percentage of time misallocated due to speaker confusion, false alarm speech, and missed speech relative to ground-truth RTTM annotations.

* **Implementation & Code Pointer:** Evaluated via diarization evaluation scripts and metric utilities (`[tools/compute_wer.py]()` and speaker toolsets).

### EER (Equal Error Rate)
The operating point on a Detection Error Tradeoff (DET) curve where the False Acceptance Rate (FAR) equals the False Rejection Rate (FRR). Widely used to evaluate speaker verification systems.

* **Implementation & Code Pointer:** Implemented in speaker recognition evaluation scripts and verification pipelines.

*Sources: [speechbrain/utils/metric_stats.py:31-147](), [speechbrain/utils/edit_distance.py:1-30]()*

---

## Advanced Architecture and Signal Processing Terms

### Lobe
In SpeechBrain terminology, a **lobe** (`speechbrain/lobes/`) refers to a self-contained neural network module, composite sub-network, or feature extractor (e.g., ECAPA-TDNN, Xvector, Conformer encoder, or pretrained HuggingFace wrapper). Lobes encapsulate complex architectural blocks designed for easy reuse across different task recipes.

* **Implementation & Code Pointer:** Directory structure under `[speechbrain/lobes/__init__.py]()`.

### DCT Chunk Training (Dynamic Chunk Training)
An architectural configuration used in streaming ASR and Transformers to restrict self-attention to fixed-size temporal chunks with limited left/right context. `DynChunkTrainConfig` parameterizes chunk sizes during training to seamlessly transition models between streaming and non-streaming inference modes.

* **Implementation & Code Pointer:** Defined in `[speechbrain/utils/dynamic_chunk_training.py]()` and utilized in `[speechbrain/lobes/models/transformer/TransformerASR.py:32-104]()`.

### RTTM (Rich Transcription Time Marked)
A standard time-annotated text file format used in speaker diarization and speech activity detection to specify speech segment boundaries, speaker IDs, and channel metadata.

* **Implementation & Code Pointer:** Parsed and evaluated within speaker diarization data preparation and scoring scripts (`[speechbrain/dataio/dataset.py]()`).

### SSL (Self-Supervised Learning)
A paradigm where models (such as Wav2Vec2, HuBERT, WavLM, or Whisper) are pre-trained on large unlabelled corpora using auxiliary tasks (e.g., masked prediction or contrastive learning). SpeechBrain wraps these models to extract contextual representations or fine-tune them downstream.

* **Implementation & Code Pointer:** Integrated via `[speechbrain/lobes/models/fairseq_wav2vec.py]()` and `[speechbrain/integrations/huggingface/]()`.

*Sources: [speechbrain/lobes/models/transformer/TransformerASR.py:32-104](), [speechbrain/utils/dynamic_chunk_training.py]()*
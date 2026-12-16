<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/en/inference.md](docs/en/inference.md)
- [docs/zh/inference.md](docs/zh/inference.md)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/fish_omni/generate.py](fish_speech/models/text2semantic/fish_omni/generate.py)
- [fish_speech/models/text2semantic/fish_omni/tower.py](fish_speech/models/text2semantic/fish_omni/tower.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [fish_speech/utils/schema.py](fish_speech/utils/schema.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This glossary defines codebase-specific terms, architectural components, data structures, and evaluation metrics used throughout the Fish Speech project. It provides precise technical definitions alongside code pointers for onboarding and architectural reference.

---

## 1. Models and Architectures

### Drama 3
The new-generation flagship speech model (`35B-A3B`) featuring multi-turn director revision, fine-grained audio infilling, scene-style multi-speaker production, and stable long-dialogue generation `[README.md:75-98]()`. It operates via a single-pass `FishOmniModel` architecture `[fish_speech/models/text2semantic/inference.py:44-46]()`.

### S2-Pro
The previous-generation flagship 4B parameter speech model that uses a decoupled Dual-AR architecture for faster inference `[README.md:78-80]()`, `[README.md:120-121]()`.

### 35B-A3B
The parameter configuration of Drama 3, indicating a total parameter count of approximately 35 billion with 3 billion active parameters per token via Mixture of Experts (MoE) routing `[README.md:77]()`.

### FishOmniModel
The core neural model container for Drama 3, handling multimodal inputs, Mixture of Experts (MoE) towers, and unified sequence generation `[fish_speech/models/text2semantic/inference.py:44-46]()`.

### DualARTransformer
The transformer architecture used by S2-Pro, comprising a "Slow" autoregressive layer for semantic token prediction and a "Fast" autoregressive layer for acoustic detail refinement `[fish_speech/models/text2semantic/llama.py:82-88]`, `[fish_speech/models/text2semantic/llama.py:149-160]()`.

### Slow / Fast AR
* **Slow AR**: Operates along the time axis to predict primary semantic tokens (the first RVQ layer) `[fish_speech/models/text2semantic/llama.py:115-116]()`.
* **Fast AR**: Generates remaining residual codebooks conditioned on the semantic tokens to rebuild high-resolution acoustics `[fish_speech/models/text2semantic/llama.py:156-168]()`.

### DAC (Descript Audio Codec) & modded_dac
The high-fidelity audio codec and its modified variant (`modded_dac_vq`) tailored for residual vector quantization and autoregressive token alignment `[pyproject.toml:39]`, `[fish_speech/models/dac/modded_dac.py:10-15]()`.

### RVQ (Residual Vector Quantization)
A quantization method where an audio signal is decomposed into multiple hierarchical codebooks, where each subsequent codebook quantizes the residual error of the preceding layers `[fish_speech/models/text2semantic/llama.py:44-49]()`.

### MoE / FP8 Experts
Mixture of Experts layers inside Drama 3 that utilize FP8 precision optimizations or dynamic quantization routines to reduce memory footprint and increase inference throughput `[README.md:77]`, `[docs/zh/inference.md:189]()`.

### CUDA Graph Decoding
An optimization technique that captures and replays CUDA kernel execution graphs to eliminate launch overhead during autoregressive token generation `[docs/zh/inference.md:189]()`.

---
Sources: `[README.md:75-121]()`, `[fish_speech/models/text2semantic/llama.py:82-168]()`, `[fish_speech/models/text2semantic/inference.py:44-46]()`, `[fish_speech/models/dac/modded_dac.py:10-15]()`, `[docs/zh/inference.md:189]()`

---

## 2. Tokens and Data Representations

### VQ Tokens
Discrete integer codes produced by the audio codec encoder representing quantized acoustic representations `[fish_speech/utils/schema.py:15-18]()`.

### Semantic Tokens
The primary high-level discrete tokens (typically corresponding to the 1st RVQ codebook) that capture linguistic content and gross prosody `[fish_speech/models/text2semantic/llama.py:48-49]()`.

### Codebooks
The discrete embedding tables and layers used in RVQ. Fish Speech uses multiple codebooks (e.g., 4 to 10 layers) to balance semantic abstraction and acoustic fidelity `[fish_speech/models/text2semantic/llama.py:46]()`, `[fish_speech/models/text2semantic/fish_omni/tower.py:36-38]()`.

### ContentSequence
A high-level container structure that aggregates mixed modality parts (`TextPart`, `VQPart`, `AudioPart`) for multimodal model training and inference `[fish_speech/models/text2semantic/inference.py:24-27]()`.

### TextPart / VQPart / AudioPart
Modular payload types within a `ContentSequence` or API request representing raw text strings, VQ matrix code arrays, or raw audio bytes `[fish_speech/utils/schema.py:15-28]()`.

### Conversation / Message
Chat template structures used to format multi-turn dialogue instructions and speaker contexts for the models `[fish_speech/models/text2semantic/inference.py:28]()`.

### FishTokenizer
The specialized custom tokenizer managing vocabulary mappings, special control symbols, and token generation boundaries `[fish_speech/models/text2semantic/inference.py:60]()`.

### Speaker Tags `<|speaker:N|>`
Control tags prepended to prompts or transcripts to assign specific voice identities or speaker IDs (0–15) during multi-character scene generation `[docs/en/inference.md:159]()`.

### Inline Tags
Natural-language style control tags embedded within text (such as `[whisper]`, `[angry]`, `[laughing]`) to alter prosody and emotional expression dynamically `[README.md:98]()`.

---
Sources: `[fish_speech/models/text2semantic/inference.py:24-60]()`, `[fish_speech/utils/schema.py:15-28]()`, `[docs/en/inference.md:159]()`, `[README.md:98]()`

---

## 3. Attention and Sampling Mechanics

### KVCache
A memory buffer module storing precomputed Key and Value states across Transformer layers to avoid re-evaluating historical tokens during autoregressive generation `[fish_speech/models/text2semantic/llama.py:189-195]()`, `[fish_speech/models/dac/modded_dac.py:65-72]()`.

### RoPE (Rotary Positional Embedding)
A positional encoding technique that applies rotation matrices to query and key vectors, enhancing length extrapolation in Transformer self-attention `[fish_speech/models/text2semantic/llama.py:34-36]()`.

### SDPA (Scaled Dot-Product Attention)
An optimized native PyTorch attention implementation integrated with backend selection contexts (`sdpa_kernel`) for hardware-accelerated transformer execution `[fish_speech/models/text2semantic/llama.py:15]()`.

### RMSNorm
Root Mean Square Layer Normalization, providing a computationally efficient alternative to LayerNorm by normalizing scaling without mean centering `[fish_speech/models/dac/modded_dac.py:105]()`.

### RAS (Repetition Aware Sampling)
A specialized sampling strategy that detects token repetition within a sliding window and falls back to higher temperature or alternative sampling parameters to prevent infinite generation loops `[fish_speech/models/text2semantic/inference.py:85-88]`, `[fish_speech/models/text2semantic/fish_omni/tower.py:21-27]()`.

### Chunking
The automated process of splitting long input texts into manageable byte-budget or sentence-bound blocks (e.g., ~300 bytes per chunk) for streaming inference `[fish_speech/models/text2semantic/inference.py:30-34]()`, `[docs/en/inference.md:182]()`.

---
Sources: `[fish_speech/models/text2semantic/llama.py:15-189]()`, `[fish_speech/models/dac/modded_dac.py:65-105]()`, `[fish_speech/models/text2semantic/inference.py:30-88]`, `[fish_speech/models/text2semantic/fish_omni/tower.py:21-27]()`, `[docs/en/inference.md:182]()`

---

## 4. System Components and Engines

### ServeTTSRequest
A Pydantic validation schema defining server input arguments for TTS requests, including text formatting, references, streaming flags, and sampling hyperparameters `[fish_speech/utils/schema.py:76-119]()`.

### ModelManager
A service-level coordinator that handles loading, caching, device mapping, and hot-swapping of model checkpoints within the API server infrastructure `[README.md:80]()`.

### TTSInferenceEngine
The core orchestrator class that bundles tokenizers, reference loaders, VQ managers, and model runners into a unified text-to-speech execution pipeline `[docs/en/inference.md:148-152]()`.

### ReferenceLoader
A utility component responsible for loading, preprocessing, and caching reference audio files and transcripts used for in-context voice cloning `[docs/en/inference.md:158-160]()`.

### VQManager
Manages encoding raw audio into VQ token matrices and decoding tokens back into high-fidelity PCM audio via the DAC backend `[docs/en/inference.md:123-124]()`.

### msgpack
A high-performance binary serialization format (via `ormsgpack`) used for fast payload transmission across the HTTP API server `[pyproject.toml:35]`, `[docs/en/inference.md:120]()`.

### SGLang-Omni / vLLM-Omni
High-throughput production serving engines integrated with Fish Speech models to support advanced continuous batching, prefix caching, and distributed inference `[README.md:62-65]()`.

### Awesome WebUI
A modern React and TypeScript web interface bundled into server distributions for interactive voice cloning, generation preview, and server management `[README.md:175]`, `[docs/zh/inference.md:193-195]()`.

---
Sources: `[pyproject.toml:35]()`, `[fish_speech/utils/schema.py:76-119]()`, `[README.md:62-80]`, `[docs/en/inference.md:120-160]()`, `[docs/zh/inference.md:193-195]()`

---

## 5. Metrics and Licensing

### CER / WER / SIM
* **CER (Character Error Rate)** / **WER (Word Error Rate)**: Standard automatic speech recognition metrics used to evaluate transcription accuracy across cross-lingual voice cloning tests `[README.md:97]`, `[README.md:114]()`.
* **SIM**: Speaker Similarity score evaluating how closely generated voices match reference timbres.

### RTF (Real-Time Factor)
The ratio of model execution time to the total duration of the generated audio stream.

### TTFA (Time To First Audio)
The latency duration measured between receiving an inference request and streaming the first valid chunk of audio output.

### Fish Audio Community / Research License
The governing license terms under which the codebase and weights are distributed, restricting specific commercial deployments and establishing usage compliance rules `[README.md:47-49]()`.

---
Sources: `[README.md:47-114]()`

---

## 6. System Data Flow and Architecture Mapping

### Data Flow: Text to Audio Pipeline
The following diagram illustrates how textual inputs and reference assets flow through tokenizers and inference backends to produce final audio waveforms.

```mermaid
graph TD
    Req["ServeTTSRequest (fish_speech/utils/schema.py)"] --> Tok["FishTokenizer (fish_speech/models/text2semantic/inference.py)"]
    Tok --> Seq["ContentSequence (fish_speech/content_sequence.py)"]
    
    subgraph "Inference Backend"
        Seq --> Omni["FishOmniModel / DualARTransformer (fish_speech/models/text2semantic/inference.py)"]
        Omni --> Tokens["Semantic / VQ Tokens"]
    end
    
    Tokens --> Dec["DAC Decoder (fish_speech/models/dac/modded_dac.py)"]
    Dec --> Out["Audio Stream / File (.wav)"]
```
*Sources: `[fish_speech/utils/schema.py:76-119]()`, `[fish_speech/models/text2semantic/inference.py:24-46]()`, `[fish_speech/models/dac/modded_dac.py:10-15]()`*

### Logical Concept to Code Entity Mapping
This diagram maps abstract architectural concepts to their concrete classes and files within the codebase.

```mermaid
graph LR
    subgraph "Conceptual Space"
        C1["Dual-AR Architecture"]
        C2["Acoustic Codec"]
        C3["Repetition Control"]
    end

    subgraph "Code Entity Space"
        C1 --- E1["DualARTransformer (fish_speech/models/text2semantic/llama.py)"]
        C1 --- E2["FishOmniModel (fish_speech/models/text2semantic/inference.py)"]
        
        C2 --- E3["Snake1d (fish_speech/models/dac/modded_dac.py)"]
        C2 --- E4["VQManager (docs/en/inference.md)"]
        
        C3 --- E5["RAS_WIN_SIZE (fish_speech/models/text2semantic/inference.py)"]
        C3 --- E6["reference_sample (fish_speech/models/text2semantic/fish_omni/tower.py)"]
    end
```
*Sources: `[fish_speech/models/text2semantic/llama.py:82-160]()`, `[fish_speech/models/text2semantic/inference.py:44-88]()`, `[fish_speech/models/dac/modded_dac.py:10-15]()`, `[fish_speech/models/text2semantic/fish_omni/tower.py:116-143]()`*
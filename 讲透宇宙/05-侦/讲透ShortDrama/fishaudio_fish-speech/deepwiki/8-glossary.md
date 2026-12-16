<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- API_FLAGS.txt
- README.md
- docs/en/index.md
- fish_speech/content_sequence.py
- fish_speech/conversation.py
- fish_speech/inference_engine/__init__.py
- fish_speech/inference_engine/vq_manager.py
- fish_speech/models/dac/inference.py
- fish_speech/models/dac/modded_dac.py
- fish_speech/models/text2semantic/inference.py
- fish_speech/models/text2semantic/lit_module.py
- fish_speech/models/text2semantic/llama.py
- fish_speech/text/clean.py
- fish_speech/tokenizer.py
- fish_speech/train.py
- fish_speech/utils/file.py
- tools/llama/build_dataset.py
- tools/vqgan/create_train_split.py
- tools/vqgan/extract_vq.py
- tools/webui/__init__.py

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used throughout the Fish Speech codebase. It serves as a reference for onboarding engineers to understand the underlying speech synthesis theory and its implementation.

## Architectural Concepts

### Dual-AR (Dual-Autoregressive)
The core architecture of Fish Speech S2. It decomposes the speech generation task into two hierarchical stages: a "Slow" stage for temporal semantics and a "Fast" stage for acoustic refinement [README.md:111-118]().

*   **Slow AR**: A large-scale (4B parameters) decoder-only Transformer that operates along the time axis. It predicts the primary semantic codebook (the first layer of the RVQ) [fish_speech/models/text2semantic/llama.py:115-116]().
*   **Fast AR**: A smaller Transformer (400M parameters) that generates the remaining residual codebooks for each time step predicted by the Slow AR. It reconstructs fine-grained acoustic details [fish_speech/models/text2semantic/llama.py:156-168]().

### RVQ (Residual Vector Quantization)
A quantization method used in the audio codec where an audio signal is represented by multiple layers (codebooks) of tokens. Each successive layer quantizes the residual error of the previous layers. Fish Speech typically uses 10 codebooks [fish_speech/models/text2semantic/llama.py:48-49]().

### GRPO (Group Relative Policy Optimization)
A reinforcement learning algorithm used for post-training alignment. It uses a group of samples to provide reward signals (semantic accuracy, instruction following, timbre similarity) without requiring a separate critic model, eliminating distribution mismatch [README.md:120-124]().

### DAC & modded_dac
**DAC (Descript Audio Codec)** is the underlying high-fidelity universal audio codec. The codebase uses a **modded_dac**, which is a modified version of the DAC architecture tailored for the Dual-AR workflow, often referred to in configurations as `modded_dac_vq` [tools/vqgan/extract_vq.py:58-60]().

### VQGAN
The generative adversarial network component used in the codec training to ensure high-fidelity audio reconstruction. In this codebase, it refers to the quantization process and related training logic for the audio tokenizer [tools/vqgan/extract_vq.py:23-25]().

## Data & Tokenization

### Semantic Tokens vs. Acoustic Tokens
*   **Semantic Tokens**: The tokens predicted by the Slow AR (usually the 1st codebook). They represent the linguistic and prosodic backbone of the speech [fish_speech/models/text2semantic/lit_module.py:134-137]().
*   **Acoustic Tokens**: The full set of tokens across all RVQ layers (codebooks) that contain the information needed for high-fidelity audio reconstruction [fish_speech/models/text2semantic/llama.py:49-49]().

### FishTokenizer
A custom tokenizer used to handle multimodal inputs, including text, special tokens, and VQ tokens [fish_speech/tokenizer.py:1-20]().

### TextPart & VQPart & AudioPart
Data structures within `ContentSequence` used to represent a mixed sequence of natural language and audio tokens for multimodal modeling [fish_speech/content_sequence.py:1-25]().

### Special Tokens
*   **IM_START / IM_END**: Control tokens used to wrap different parts of a conversation or multimodal sequence [fish_speech/tokenizer.py:24-24]().
*   **Speaker Tokens**: Tokens used to identify and switch between different speakers in a single generation session [README.md:80-80]().

### File Types
*   **.lab**: Text transcription files associated with audio [tools/llama/build_dataset.py:88-88]().
*   **.npy**: Numpy binary files used to store pre-computed VQ tokens or semantic codes [tools/vqgan/extract_vq.py:137-138]().
*   **.protos**: Protobuf shards used for efficient data loading during large-scale training [tools/llama/build_dataset.py:149-150]().

## Inference & Optimization

### KV Cache
A memory optimization that stores Key and Value tensors of previous tokens during autoregressive generation to avoid redundant computations [fish_speech/models/text2semantic/llama.py:196-205]().

### RoPE (Rotary Positional Embedding)
A method for encoding positional information in Transformers that allows for better extrapolation to longer sequences [fish_speech/models/text2semantic/llama.py:38-38]().

### SDPA (Scaled Dot-Product Attention)
The optimized attention implementation used in the Transformer blocks, often utilized with `sdpa_kernel` contexts for performance [fish_speech/models/text2semantic/llama.py:15-15]().

### SGLang / vLLM-Omni
Specialized high-performance inference engines. Fish Speech S2 Pro integrates with these to provide production-grade features like continuous batching and RadixAttention [README.md:62-67]().

### RAS (Repetition Aware Sampling)
A sampling strategy used during inference to prevent the model from getting stuck in repetitive loops by adjusting temperature and top-p when a token is repeated within a specific window [fish_speech/models/text2semantic/inference.py:49-52]().

### Metrics
*   **TTFA (Time To First Audio)**: The latency between a request and the first chunk of generated audio.
*   **RTF (Real-Time Factor)**: The ratio of processing time to the duration of the generated audio.

## System Components

### TTSInferenceEngine
The high-level class that orchestrates the entire synthesis pipeline, from text processing to audio generation [fish_speech/inference_engine/__init__.py:1-20]().

### ModelManager
A service-level component that manages loading, unloading, and switching between different model checkpoints in the API server [fish_speech/inference_engine/__init__.py:1-20]().

### ServeTTSRequest
A Pydantic schema defining the expected input for the TTS API, including text, references, and generation parameters [fish_speech/inference_engine/__init__.py:1-20]().

## System Data Flow Diagrams

### Data Flow: Text to Audio (Inference)
The following diagram illustrates how a request moves from the API through the Dual-AR architecture to final audio output.

```mermaid
graph TD
    Request["ServeTTSRequest (fish_speech/inference_engine)"] --> Tokenizer["FishTokenizer (fish_speech/tokenizer.py)"]
    Tokenizer --> ContentSeq["ContentSequence (fish_speech/content_sequence.py)"]
    
    subgraph "Dual-AR Engine (fish_speech/models/text2semantic/inference.py)"
        ContentSeq --> SlowAR["Slow AR: NaiveTransformer (fish_speech/models/text2semantic/llama.py)"]
        SlowAR --> SemTokens["Semantic Tokens (1st Codebook)"]
        SemTokens --> FastAR["Fast AR: DualARTransformer (fish_speech/models/text2semantic/llama.py)"]
        FastAR --> FullVQ["Full RVQ Layers (10 Codebooks)"]
    end
    
    FullVQ --> Decoder["DAC Decoder (fish_speech/models/dac/inference.py)"]
    Decoder --> Audio["Final Audio Output (.wav/.mp3)"]
```
*Sources: [fish_speech/tokenizer.py:1-30](), [fish_speech/models/text2semantic/inference.py:184-222](), [fish_speech/models/dac/inference.py:1-40]()*

### System Component Mapping
This diagram bridges logical concepts to the specific classes and file paths in the codebase.

```mermaid
graph LR
    subgraph "Logic Space"
        Concept_AR["Dual-AR Architecture"]
        Concept_Codec["Audio Compression"]
        Concept_Optimization["Inference Speed"]
    end

    subgraph "Code Entity Space"
        Concept_AR --- Class_LLAMA["DualARModelArgs (fish_speech/models/text2semantic/llama.py)"]
        Concept_AR --- Class_Lit["TextToSemantic (fish_speech/models/text2semantic/lit_module.py)"]
        
        Concept_Codec --- Class_DAC["Snake1d (fish_speech/models/dac/modded_dac.py)"]
        Concept_Codec --- Script_Inf["inference.py (fish_speech/models/dac/inference.py)"]
        
        Concept_Optimization --- Class_KV["KVCache (fish_speech/models/text2semantic/llama.py)"]
        Concept_Optimization --- Tool_Compile["torch.compile (fish_speech/models/text2semantic/inference.py)"]
    end
```
*Sources: [fish_speech/models/text2semantic/llama.py:156-168](), [fish_speech/models/text2semantic/lit_module.py:16-30](), [fish_speech/models/text2semantic/inference.py:27-32]()*

## Language Support

### Tier 1 / Tier 2 Languages
*   **Tier 1**: High-fidelity support with extensive data (Chinese, English, Japanese).
*   **Tier 2**: Strong support with moderate data (Korean, Spanish, Portuguese, Arabic, Russian, French, German).

### Paralinguistics
The system's ability to generate non-speech sounds and emotional cues (e.g., `[laugh]`, `[sigh]`, `[whisper]`) via inline natural language tags [README.md:113-117]().

### Model Names
*   **fish_qwen3_omni**: A specific model type key used to map Qwen3-based multimodal configurations to the Dual-AR architecture [fish_speech/models/text2semantic/llama.py:90-91]().
*   **openaudio-s1-mini**: A compact codec checkpoint used for efficient audio tokenization [tools/vqgan/extract_vq.py:60-60]().

*Sources: [README.md:75-124](), [fish_speech/models/text2semantic/llama.py:85-143](), [fish_speech/tokenizer.py:1-30](), [fish_speech/models/text2semantic/inference.py:1-222](), [tools/vqgan/extract_vq.py:58-86]()*
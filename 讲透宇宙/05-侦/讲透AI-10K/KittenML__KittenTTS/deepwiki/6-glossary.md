<!-- source: DeepWiki mcp.deepwiki.com · repo KittenML/KittenTTS · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kittentts/get_model.py](kittentts/get_model.py)
- [kittentts/onnx_model.py](kittentts/onnx_model.py)
- [kittentts/preprocess.py](kittentts/preprocess.py)
- [pyproject.toml](pyproject.toml)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the KittenTTS codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level TTS concepts and their specific implementations in the code.

## Core System Terms

### ONNX (Open Neural Network Exchange)
The format used for model distribution and inference. KittenTTS avoids heavy deep-learning frameworks (like PyTorch or TensorFlow) in production, instead utilizing `onnxruntime` for high-performance CPU execution.
*   **Implementation**: Models are loaded into an `ort.InferenceSession` within the `KittenTTS_1_Onnx` class [kittentts/onnx_model.py:90-90]().
*   **Model Types**: The system supports two versioning schemas, `ONNX1` and `ONNX2`, defined in the model's `config.json` [kittentts/get_model.py:79-80]().

### Voice Embedding (Style Vector)
A numerical representation of a specific speaker's vocal characteristics. Instead of having separate models for each voice, KittenTTS uses a single multi-speaker model and passes a "style" vector as an input.
*   **Data Source**: Extracted from a `.npz` file (usually `voices.npz`) [kittentts/onnx_model.py:89-89]().
*   **Logic**: The vector is retrieved by index based on the length of the input text to provide slight variations, or "styles" [kittentts/onnx_model.py:133-134]().

### Phonemization
The process of converting raw text (graphemes) into phonetic representations (phonemes) that describe how words are pronounced.
*   **Backend**: Uses `phonemizer.backend.EspeakBackend` with `en-us` language settings [kittentts/onnx_model.py:92-94]().
*   **Integration**: Managed via the `misaki` and `espeakng_loader` libraries [pyproject.toml:23-24]().

### Text Normalization (Cleaning)
The transformation of non-standard words (numbers, currencies, abbreviations) into spoken English words.
*   **Class**: `TextPreprocessor` [kittentts/preprocess.py:228-228]().
*   **Functions**: Includes `number_to_words` [kittentts/preprocess.py:63-63](), `float_to_words` [kittentts/preprocess.py:101-101](), and regex-based expansion for currencies and units [kittentts/preprocess.py:147-197]().

---

## Technical Concepts & Code Entities

### Natural Language to Code Entity Mapping
The following diagram illustrates how high-level TTS requirements map to specific classes and files within the KittenTTS repository.

**Diagram: Requirement to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Convert $100 to words'"]
        B["'Turn text into sounds'"]
        C["'Change the speaker'"]
        D["'Run on CPU'"]
    end

    subgraph "Code Entity Space"
        A --> E["TextPreprocessor [preprocess.py]"]
        B --> F["EspeakBackend [onnx_model.py]"]
        C --> G["voices.npz [Asset]"]
        D --> H["InferenceSession [onnxruntime]"]
        
        E --> I["KittenTTS.generate()"]
        F --> I
        G --> I
        H --> J["KittenTTS_1_Onnx.session"]
    end
```
**Sources**: [kittentts/preprocess.py:228-228](), [kittentts/onnx_model.py:80-106](), [kittentts/get_model.py:7-24]().

### Data Flow Glossary

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Chunking** | Splitting long text into smaller segments (max 400 chars) to prevent memory issues and improve prosody. | `chunk_text` [kittentts/onnx_model.py:24-52]() |
| **Speed Priors** | Pre-defined multipliers for specific voices to normalize their natural speaking rate. | `self.speed_priors` [kittentts/onnx_model.py:116-117]() |
| **Audio Trimming** | Removing the trailing 5000 samples from the model output to eliminate artifacts/silence. | `audio = outputs[0][..., :-5000]` [kittentts/onnx_model.py:166-166]() |
| **Tokenization** | Converting phoneme characters into integer IDs for the neural network. | `TextCleaner` [kittentts/onnx_model.py:55-78]() |

**Diagram: Inference Data Flow**
```mermaid
graph LR
    Input["Raw Text"] --> Clean["TextPreprocessor"]
    Clean --> Chunk["chunk_text()"]
    Chunk --> Phoneme["EspeakBackend"]
    Phoneme --> Tokens["TextCleaner"]
    
    subgraph "Inference Engine"
        Tokens --> ONNX["KittenTTS_1_Onnx.session.run"]
        Style["voices.npz"] --> ONNX
        Speed["speed_priors"] --> ONNX
    end
    
    ONNX --> Trim["Trim 5000 samples"]
    Trim --> Output["NumPy Audio Array"]
```
**Sources**: [kittentts/onnx_model.py:142-148](), [kittentts/onnx_model.py:108-140](), [kittentts/onnx_model.py:163-168]().

---

## Domain Jargon

*   **15M / 40M / 80M**: Refers to the number of trainable parameters in the model. Smaller models (15M) are faster and have smaller disk footprints (approx. 25MB), while larger models (80M) offer higher prosody quality [README.md:46-51]().
*   **int8 Quantization**: A technique where model weights are converted from 32-bit floating point to 8-bit integers. This reduces model size by ~70% and speeds up CPU inference [README.md:37-37](), [README.md:51-51]().
*   **Sample Rate**: The frequency of audio samples. KittenTTS standardizes on **24,000 Hz (24 kHz)** for all outputs [README.md:42-42](), [kittentts/get_model.py:40-40]().
*   **Hugging Face Repo ID**: The unique identifier used to download models from the cloud (e.g., `KittenML/kitten-tts-nano-0.8`) [kittentts/get_model.py:10-22]().

**Sources**: [README.md:14-17](), [README.md:37-43](), [kittentts/get_model.py:10-24](), [kittentts/onnx_model.py:171-181]().
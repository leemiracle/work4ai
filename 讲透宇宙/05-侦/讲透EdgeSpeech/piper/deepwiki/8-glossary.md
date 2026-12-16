<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/piper · page 8 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VOICES.md](VOICES.md)
- [etc/test_sentences/ml.txt](etc/test_sentences/ml.txt)
- [notebooks/piper_multilingual_training_notebook.ipynb](notebooks/piper_multilingual_training_notebook.ipynb)
- [script/generate_supported_languages.py](script/generate_supported_languages.py)
- [script/generate_voices_md.py](script/generate_voices_md.py)
- [src/benchmark/benchmark_generator.py](src/benchmark/benchmark_generator.py)
- [src/benchmark/benchmark_onnx.py](src/benchmark/benchmark_onnx.py)
- [src/benchmark/benchmark_torchscript.py](src/benchmark/benchmark_torchscript.py)
- [src/benchmark/requirements.txt](src/benchmark/requirements.txt)
- [src/cpp/main.cpp](src/cpp/main.cpp)
- [src/cpp/piper.cpp](src/cpp/piper.cpp)
- [src/cpp/piper.hpp](src/cpp/piper.hpp)
- [src/cpp/test.cpp](src/cpp/test.cpp)
- [src/python/piper_train/VERSION](src/python/piper_train/VERSION)
- [src/python/piper_train/check_phonemes.py](src/python/piper_train/check_phonemes.py)
- [src/python/piper_train/export_torchscript.py](src/python/piper_train/export_torchscript.py)
- [src/python/piper_train/preprocess.py](src/python/piper_train/preprocess.py)
- [src/python/piper_train/select_speaker.py](src/python/piper_train/select_speaker.py)
- [src/python_run/piper/voice.py](src/python_run/piper/voice.py)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the Piper codebase.

## Core Concepts & Terms

### Phonemization
The process of converting raw text into a sequence of phonemes (the distinct units of sound in a specified language). Piper supports two primary methods of phonemization:
*   **eSpeak-ng**: Uses the `espeak-ng` library to convert text to IPA-like phonemes. This is the default for most languages.
*   **UTF-8 Codepoints**: A simpler mapping where each character (codepoint) in the input text is treated as a unique phoneme. This is often used for character-based languages or specific datasets.

Implementation details:
*   `PhonemeType` enum defines `eSpeakPhonemes` and `TextPhonemes` [src/cpp/piper.hpp:37-37]().
*   In Python, this is handled by `PiperVoice.phonemize` [src/python_run/piper/voice.py:57-71]().

### RTF (Real-Time Factor)
A performance metric calculated as `Inference Time / Audio Duration`. 
*   An RTF < 1.0 means the engine is synthesizing audio faster than it plays.
*   An RTF > 1.0 means the engine is slower than real-time.

Implementation details:
*   Calculated in the C++ engine within `SynthesisResult` [src/cpp/piper.hpp:87-91]().
*   Used in benchmarking scripts to evaluate model efficiency [src/benchmark/benchmark_generator.py:83-83]().

### Tiers (Quality Levels)
Piper models are categorized into quality tiers based on their complexity and sample rate:
*   **x_low**: Very low complexity, typically 16kHz.
*   **low**: Low complexity, typically 16kHz.
*   **medium**: Balanced, typically 22.05kHz.
*   **high**: High complexity, typically 22.05kHz.

The tier mapping is defined in the voice generation scripts [script/generate_voices_md.py:72-72]().

### Tashkeel
Refers to the process of adding diacritics to Arabic text to clarify pronunciation. Piper integrates `libtashkeel` for this purpose.
*   The C++ engine enables it if the voice language is "ar" [src/cpp/main.cpp:170-171]().
*   The Python API calls `tashkeel_run` before phonemization [src/python_run/piper/voice.py:63-63]().

---

## Architectural Mapping

### Natural Language to Phoneme Space
This diagram illustrates how raw text is transformed into the numerical representations required by the ONNX models.

**Text Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Text (std::string)"]
    end

    subgraph "Processing Logic (piper.cpp / voice.py)"
        Tash["tashkeel_run (Arabic Only)"]
        Phon["phonemize_espeak / phonemize_codepoints"]
        IDMap["phonemes_to_ids / phonemeIdMap"]
    end

    subgraph "Code Entity Space"
        PV["PiperVoice::phonemize [Python]"]
        PP["parsePhonemizeConfig [C++]"]
        PConfig["PhonemizeConfig struct"]
    end

    Input --> Tash
    Tash --> Phon
    Phon --> PV
    PV --> IDMap
    IDMap --> PConfig
```
**Sources:** [src/python_run/piper/voice.py:57-87](), [src/cpp/piper.cpp:47-132](), [src/cpp/piper.hpp:39-50]()

---

### Synthesis to Audio Space
This diagram shows the relationship between the synthesized numerical buffers and the final audio output formats.

**Synthesis Data Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        MS["ModelSession (Ort::Session)"]
        SC["SynthesisConfig"]
        TR["textToAudio / textToWavFile"]
    end

    subgraph "Audio Processing"
        ONNX["onnxruntime::InferenceSession::run"]
        F2I["audio_float_to_int16"]
        WAV["wavfile.hpp / wave module"]
    end

    SC --> MS
    MS --> ONNX
    ONNX --> F2I
    F2I --> TR
    TR --> WAV
```
**Sources:** [src/cpp/piper.hpp:52-69](), [src/python_run/piper/voice.py:140-185](), [src/cpp/piper.cpp:135-195]()

---

## Key Class & Struct Glossary

| Symbol | Location | Description |
| :--- | :--- | :--- |
| `PiperConfig` | [src/cpp/piper.hpp:28-35]() | Holds global engine state, including paths to `espeak-ng-data` and `libtashkeel` models. |
| `PhonemizeConfig` | [src/cpp/piper.hpp:39-50]() | Configuration for text-to-phoneme conversion, including ID maps for BOS (Beginning of Sentence) and EOS (End of Sentence). |
| `SynthesisConfig` | [src/cpp/piper.hpp:52-69]() | Parameters for the VITS model inference, such as `noiseScale`, `lengthScale`, and `sampleRate`. |
| `Voice` | [src/cpp/piper.hpp:93-99]() | The primary container in C++ that holds the ONNX session and all associated configurations for a specific voice. |
| `PiperVoice` | [src/python_run/piper/voice.py:20-23]() | The Python equivalent of the `Voice` struct, wrapping `onnxruntime.InferenceSession`. |
| `RunConfig` | [src/cpp/main.cpp:41-91]() | CLI-specific structure used to parse and store arguments from the command line. |

---

## Technical Jargon & Abbreviations

*   **BOS / EOS / PAD**: Special tokens used in phoneme sequences. 
    *   `BOS` (1): Beginning of Sentence.
    *   `EOS` (2): End of Sentence.
    *   `PAD` (0): Padding token, often interspersed between phonemes to improve model stability [src/cpp/piper.hpp:44-47]().
*   **Inference Session**: An instance of the ONNX Runtime session (`Ort::Session` in C++ or `InferenceSession` in Python) that performs the actual mathematical computation of the VITS model [src/cpp/piper.hpp:78-85]().
*   **Noise Scale ($noise\_scale$)**: Controls the amount of noise added during audio generation to influence vocal variety. Default is 0.667 [src/python/piper_train/preprocess.py:182-182]().
*   **Length Scale ($length\_scale$)**: Controls the speed of speech. Values > 1.0 are slower; values < 1.0 are faster [src/cpp/main.cpp:61-62]().
*   **Noise W ($noise\_w$)**: Specifically controls the variation in phoneme lengths (stochastic duration predictor) [src/cpp/main.cpp:64-66]().

**Sources:** [src/cpp/piper.hpp:1-130](), [src/python_run/piper/voice.py:1-186](), [src/cpp/main.cpp:41-91](), [src/python/piper_train/preprocess.py:1-222]()
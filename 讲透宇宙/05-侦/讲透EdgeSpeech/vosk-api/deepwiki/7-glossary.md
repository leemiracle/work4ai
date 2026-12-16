<!-- source: DeepWiki mcp.deepwiki.com · repo alphacep/vosk-api · page 7 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/lib/src/main/java/org/vosk/LibVosk.java](android/lib/src/main/java/org/vosk/LibVosk.java)
- [android/lib/src/main/java/org/vosk/Recognizer.java](android/lib/src/main/java/org/vosk/Recognizer.java)
- [csharp/nuget/Vosk.nuspec](csharp/nuget/Vosk.nuspec)
- [java/lib/build.gradle](java/lib/build.gradle)
- [java/lib/src/main/java/org/vosk/LibVosk.java](java/lib/src/main/java/org/vosk/LibVosk.java)
- [java/lib/src/main/java/org/vosk/Recognizer.java](java/lib/src/main/java/org/vosk/Recognizer.java)
- [java/lib/src/test/java/org/vosk/test/DecoderTest.java](java/lib/src/test/java/org/vosk/test/DecoderTest.java)
- [nodejs/index.js](nodejs/index.js)
- [nodejs/package.json](nodejs/package.json)
- [python/example/test_ep.py](python/example/test_ep.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/language_model.cc](src/language_model.cc)
- [src/model.cc](src/model.cc)
- [src/model.h](src/model.h)
- [src/recognizer.cc](src/recognizer.cc)
- [src/recognizer.h](src/recognizer.h)
- [src/spk_model.cc](src/spk_model.cc)
- [src/spk_model.h](src/spk_model.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)
- [travis/Dockerfile.dockcross](travis/Dockerfile.dockcross)
- [travis/Dockerfile.dockcross-musl](travis/Dockerfile.dockcross-musl)
- [travis/build-dockcross-musl.sh](travis/build-dockcross-musl.sh)
- [travis/build-dockcross.sh](travis/build-dockcross.sh)
- [travis/build-wheels-dockcross.sh](travis/build-wheels-dockcross.sh)

</details>



This page provides definitions and technical context for terms, jargon, and abbreviations used throughout the Vosk API codebase. It covers core Automatic Speech Recognition (ASR) concepts, Kaldi internals, and the specific implementation mechanisms used in Vosk.

## Core ASR Terminology

| Term | Definition | Code Entity |
|:---|:---|:---|
| **AM** | Acoustic Model. Represents the relationship between audio signals and the phonemes or other linguistic units that make them up. | `nnet3_rxfilename_` [src/model.cc:170-170]() |
| **Decoding Graph** | A finite-state transducer (FST) that represents the search space for the recognizer, typically combining H, C, L, and G levels. | `hclg_fst_` [src/model.h:92-92]() |
| **Endpointing** | The process of detecting the end of an utterance based on trailing silence. | `endpoint_config_` [src/recognizer.h:73-73]() |
| **Grammar** | A restricted set of phrases provided at runtime to limit the search space and improve accuracy for specific commands. | `vosk_recognizer_new_grm` [src/vosk_api.cc:88-95]() |
| **HCLG** | The combined FST graph used for decoding: **H** (HMM transitions), **C** (Context dependency), **L** (Lexicon), and **G** (Grammar/Language Model). | `hclg_fst_rxfilename_` [src/model.cc:171-171]() |
| **i-vector** | A compact representation of speaker characteristics and channel environment, used for speaker adaptation. | `final_ie_rxfilename_` [src/model.cc:179-179]() |
| **Lattice** | A directed acyclic graph representing multiple possible hypotheses for a recognized utterance. | `kaldi::Lattice` [src/recognizer.cc:141-141]() |
| **MFCC** | Mel-frequency cepstral coefficients. The standard feature representation for audio used in speech recognition. | `mfcc_conf_rxfilename_` [src/model.cc:180-180]() |
| **x-vector** | A deep-learning based speaker embedding used for speaker identification. | `spk_model_` [src/recognizer.h:61-61]() |

**Sources:** [src/model.cc:170-205](), [src/vosk_api.cc:88-95](), [src/recognizer.h:61-73]()

---

## Codebase Entities & Mechanisms

### FFI (Foreign Function Interface)
Vosk uses a central C API defined in `vosk_api.h` as the bridge between the C++ core and various language bindings.
*   **Python:** Uses `cffi` to load `libvosk.so`/`.dll` and wrap handles in Python classes [python/vosk/__init__.py:22-37]().
*   **Java:** Uses `JNA` (Java Native Access) to map `LibVosk.java` to the native library [java/lib/src/main/java/org/vosk/LibVosk.java:3-42]().
*   **Node.js:** Uses `ffi-napi` and `ref-napi` to call C functions [nodejs/package.json:22-24]().

### Reference Counting
Vosk implements manual reference counting for large objects like `Model` and `SpkModel` to allow them to be shared across multiple `Recognizer` instances safely.
*   **Implementation:** Managed via `Ref()` and `Unref()` methods [src/model.cc:137-137](), [src/vosk_api.cc:45-45]().
*   **Behavior:** The `Model` is only freed when the last `Recognizer` using it is destroyed [src/vosk_api.h:63-67]().

### Data Flow: Audio to Result
The following diagram bridges the natural language concept of "Recognition" to the specific code entities involved in the data flow.

**Speech Recognition Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio Stream (PCM)"] --> B["Continuous Speech"]
        B --> C["Final Result"]
    end

    subgraph "Code Entity Space"
        direction TB
        PCM["vosk_recognizer_accept_waveform"] --> FEAT["kaldi::OnlineNnet2FeaturePipeline"]
        FEAT --> DEC["kaldi::SingleUtteranceNnet3IncrementalDecoder"]
        DEC --> RES["Recognizer::Result()"]
        RES --> JSON["JSON String Output"]
    end

    A -.-> PCM
    B -.-> DEC
    C -.-> JSON
```
**Sources:** [src/vosk_api.cc:149-156](), [src/recognizer.cc:30-45](), [src/recognizer.cc:176-179]()

---

## Kaldi Internals in Vosk

Vosk is built on the Kaldi speech recognition toolkit. Key Kaldi classes integrated into the `Recognizer` and `Model` include:

*   **`OnlineNnet2FeaturePipeline`**: Manages the extraction of MFCC and i-vector features from raw audio [src/recognizer.cc:30-30]().
*   **`SingleUtteranceNnet3IncrementalDecoder`**: The core decoding engine that traverses the HCLG graph using neural network outputs [src/recognizer.cc:41-45]().
*   **`OnlineSilenceWeighting`**: Adjusts the importance of silence frames to improve i-vector extraction accuracy [src/recognizer.cc:31-31]().
*   **`ConstArpaLmDeterministicFst`**: Used for second-pass rescoring with a large language model (CARPA) to improve accuracy [src/recognizer.cc:142-142]().

### Model Structure (V1 vs V2)
Vosk supports two directory layouts for models:
1.  **V1 (Legacy):** Files like `final.mdl` and `HCLG.fst` are in the root directory [src/model.cc:128-130]().
2.  **V2 (Modern):** Organized into subdirectories: `/am` for acoustic models, `/graph` for FSTs, and `/conf` for configuration [src/model.cc:121-127]().

**Model Loading Hierarchy**
```mermaid
classDiagram
    class Model {
        +ConfigureV1()
        +ConfigureV2()
        +ReadDataFiles()
        -nnet3_rxfilename_
        -hclg_fst_rxfilename_
    }
    class Recognizer {
        -decoder_
        -feature_pipeline_
        +AcceptWaveform()
        +Result()
    }
    class SpkModel {
        -spkvector_mfcc_opts
    }

    Recognizer o-- Model : "Uses for decoding"
    Recognizer o-- SpkModel : "Optional speaker ID"
    Model <.. "vosk_model_new" : "Instantiates"
```
**Sources:** [src/model.cc:121-135](), [src/recognizer.h:25-40](), [src/vosk_api.h:24-40]()

---

## Build System Terms

*   **Dockcross:** A toolset used by Vosk to cross-compile the C++ core for various architectures (armv7, aarch64, x86) using Docker containers [travis/build-wheels-dockcross.sh:12-34]().
*   **Manylinux:** A standard for building portable Linux Python wheels that work across different distributions [travis/Dockerfile.dockcross:4-4]().
*   **MKL / OpenBLAS:** Math libraries used for linear algebra operations. Vosk can be compiled to use either, though OpenBLAS is common for cross-platform builds [src/Makefile:9-12]().
*   **JNA (Java Native Access):** The mechanism used to load `libvosk` in Java without writing custom JNI headers [java/lib/build.gradle:28-28]().

**Sources:** [travis/build-wheels-dockcross.sh:1-42](), [src/Makefile:1-20](), [java/lib/build.gradle:27-30]()
<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 3 Core System Architecture · fetched 2026-12-09 -->

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [core.py](core.py)
- [requirements.txt](requirements.txt)
- [rvc/lib/tools/prerequisites_download.py](rvc/lib/tools/prerequisites_download.py)
- [rvc/lib/tools/split_audio.py](rvc/lib/tools/split_audio.py)
- [rvc/lib/utils.py](rvc/lib/utils.py)
- [tabs/train/train.py](tabs/train/train.py)

</details>



This page provides a technical overview of Applio's core architecture, focusing on the main entry points, orchestration layer, and key components that enable voice conversion capabilities. The architecture is designed as a modular system with clear separation between user interfaces, core orchestration, and specialized processing components.

## 1. Application Entry Points and Control Flow

Applio's architecture is built around a clear separation between user interfaces and core orchestration logic. The system provides both web-based and programmatic interfaces to the same underlying voice conversion capabilities.

### Primary Entry Points

```mermaid
graph TD
    subgraph "User Interfaces"
        app_py["app.py<br/>Main Gradio Application"]
        cli_entry["Command Line Interface<br/>core.py @click.group"]
    end

    subgraph "Gradio Tab Components"
        inference_tab["inference_tab()"]
        train_tab["train_tab()"]
        tts_tab["tts_tab()"]
        realtime_tab["realtime_tab()"]
    end

    subgraph "Core Orchestration (core.py)"
        run_infer_script["run_infer_script()"]
        run_batch_infer_script["run_batch_infer_script()"]
        run_preprocess_script["run_preprocess_script()"]
        run_extract_script["run_extract_script()"]
        run_train_script["run_train_script()"]
    end

    subgraph "Core Engine Layer"
        import_voice_converter["import_voice_converter()"]
        VoiceConverter_class["VoiceConverter class"]
        subprocess_calls["subprocess.run() calls"]
    end

    app_py --> inference_tab
    app_py --> train_tab  
    app_py --> tts_tab
    app_py --> realtime_tab
    
    inference_tab --> run_infer_script
    train_tab --> run_preprocess_script
    train_tab --> run_extract_script
    train_tab --> run_train_script
    
    cli_entry --> run_infer_script
    
    run_infer_script --> import_voice_converter
    import_voice_converter --> VoiceConverter_class
    run_preprocess_script --> subprocess_calls
    run_extract_script --> subprocess_calls
    run_train_script --> subprocess_calls
```

For details, see [Application Entry Points](#3.1).

Sources:
- [app.py:101-111]()
- [app.py:179-210]()
- [core.py:41-45]()
- [core.py:55-181]()
- [core.py:414-449]()

## 2. Central Command Dispatcher (core.py)

The `core.py` module serves as the primary orchestration layer, implementing a command dispatcher pattern that provides a unified API for all operations. It abstracts subprocess management for training and direct class invocation for inference.

### Caching Strategy and Resource Management

The dispatcher implements strategic caching using `@lru_cache` to optimize performance and ensure singleton-like access to heavy resources:

| Function | Cache Configuration | Resource Impact |
|----------|-------------------|-----------------|
| `import_voice_converter()` | `@lru_cache(maxsize=None)` | Reuses single `VoiceConverter` instance [core.py:40-44]() |
| `get_config()` | `@lru_cache(maxsize=1)` | Caches `Config` singleton [core.py:47-51]() |
| `load_voices_data()` | `@lru_cache(maxsize=1)` | Caches static TTS voices JSON [core.py:28-33]() |

### Parameter Marshalling Pattern

The command functions implement extensive parameter marshalling to bridge UI components with backend implementations. For example, `run_infer_script` maps nearly 60 UI parameters into a `kwargs` dictionary passed to the engine. [core.py:55-178]()

Sources:
- [core.py:28-51]()
- [core.py:116-178]()

## 3. Voice Conversion Engine Architecture

The voice conversion engine is built around three primary classes that implement the core RVC (Retrieval-based Voice Conversion) algorithm. The architecture follows a clear separation between model management, processing pipeline, and neural network components.

### Core Class Architecture

```mermaid
classDiagram
    class VoiceConverter {
        -config: Config
        -hubert_model: HubertModel
        -net_g: SynthesizerTrnMsNSFsid
        -vc: Pipeline
        +convert_audio()
        +get_vc()
        +load_model()
    }
    
    class Pipeline {
        -sample_rate: int
        -device: torch.device
        +get_f0()
        +voice_conversion()
        +pipeline()
    }
    
    class Synthesizer {
        -enc_p: TextEncoder
        -dec: Generator
        +infer()
    }

    VoiceConverter --> Pipeline : orchestrates
    VoiceConverter --> Synthesizer : loads weights into
    Pipeline --> Synthesizer : executes forward pass
```

For details, see [Voice Conversion Engine](#3.2) and [Neural Network Components](#3.3).

Sources:
- [core.py:42]()
- [rvc/infer/infer.py:41-45]() (Referenced via core.py import)

## 4. Audio Processing Pipeline

The system processes audio through a multi-stage pipeline involving loading, feature extraction, conversion, and post-processing.

### Data Flow

```mermaid
graph LR
    subgraph "Input [rvc/lib/utils.py]"
        A["load_audio_infer()"] --> B["StftPitchShift"]
    end
    subgraph "Conversion [rvc/infer/pipeline.py]"
        B --> C["Feature Extraction"]
        C --> D["Synthesizer.infer()"]
    end
    subgraph "Post-Process [core.py]"
        D --> E["Pedalboard Effects"]
        E --> F["Format Export"]
    end
```

For details, see [Audio Processing Pipeline](#3.4).

Sources:
- [rvc/lib/utils.py:63-95]()
- [core.py:136-174]()
- [rvc/lib/tools/split_audio.py:5-26]()

## 5. Training System Architecture

The training system operates via subprocesses to isolate the heavy ML training loops from the UI/API thread. It follows a four-stage lifecycle: Preprocess -> Extract -> Train -> Index.

| Stage | Script/Function | Role |
|-------|-----------------|------|
| **Preprocess** | `run_preprocess_script` | Audio slicing and normalization [core.py:414-449]() |
| **Extract** | `run_extract_script` | F0 and feature embedding extraction [core.py:451-487]() |
| **Train** | `run_train_script` | GAN training loop execution [core.py:491-555]() |
| **Index** | `run_index_script` | FAISS index generation [core.py:559-569]() |

For details, see the **Training System** parent page.

## 6. Configuration and Resource Management

Applio uses a centralized `Config` class and the `prerequisites_download` system to ensure environmental stability.

*   **Platform Detection**: `platform_config()` handles OS-specific pathing and backend selection (CUDA, MPS, or CPU). [app.py:22-24]()
*   **Asset Management**: `prequisites_download_pipeline` ensures models like RMVPE and ContentVec are present before launch. [rvc/lib/tools/prerequisites_download.py:137-167]()
*   **I18n**: The `I18nAuto` class manages localization across the UI. [app.py:123-125]()

Sources:
- [rvc/configs/config.py:49-51]() (Referenced via core.py)
- [rvc/lib/tools/prerequisites_download.py:137-167]()
- [app.py:12-24]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 10 Model Zoo and Resources · fetched 2026-11-19 -->

# Model Zoo and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/deployment_matrix.md](docs/deployment_matrix.md)
- [docs/deployment_matrix_zh.md](docs/deployment_matrix_zh.md)
- [docs/index.rst](docs/index.rst)
- [docs/model_selection.md](docs/model_selection.md)
- [docs/model_selection_zh.md](docs/model_selection_zh.md)
- [docs/use_case_showcase.md](docs/use_case_showcase.md)
- [docs/use_case_showcase_zh.md](docs/use_case_showcase_zh.md)
- [examples/industrial_data_pretraining/whisper/README.md](examples/industrial_data_pretraining/whisper/README.md)
- [examples/industrial_data_pretraining/whisper/demo.py](examples/industrial_data_pretraining/whisper/demo.py)
- [examples/industrial_data_pretraining/whisper/demo_from_openai.py](examples/industrial_data_pretraining/whisper/demo_from_openai.py)
- [examples/industrial_data_pretraining/whisper/finetune.sh](examples/industrial_data_pretraining/whisper/finetune.sh)
- [examples/industrial_data_pretraining/whisper/infer_from_local.sh](examples/industrial_data_pretraining/whisper/infer_from_local.sh)
- [examples/industrial_data_pretraining/whisper/infer_from_openai.sh](examples/industrial_data_pretraining/whisper/infer_from_openai.sh)
- [examples/openai_api/CLIENTS.md](examples/openai_api/CLIENTS.md)
- [examples/openai_api/README.md](examples/openai_api/README.md)
- [examples/openai_api/README_zh.md](examples/openai_api/README_zh.md)
- [examples/openai_api/WORKFLOWS.md](examples/openai_api/WORKFLOWS.md)
- [examples/openai_api/WORKFLOWS_zh.md](examples/openai_api/WORKFLOWS_zh.md)
- [examples/openai_api/validate_docker.sh](examples/openai_api/validate_docker.sh)
- [funasr/download/name_maps_from_hub.py](funasr/download/name_maps_from_hub.py)
- [funasr/models/whisper/model.py](funasr/models/whisper/model.py)
- [model_zoo/modelscope_models.md](model_zoo/modelscope_models.md)
- [model_zoo/modelscope_models_zh.md](model_zoo/modelscope_models_zh.md)
- [model_zoo/readme.md](model_zoo/readme.md)
- [runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-en.sh](runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-en.sh)
- [runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-zh.sh](runtime/deploy_tools/funasr-runtime-deploy-offline-cpu-zh.sh)
- [runtime/deploy_tools/funasr-runtime-deploy-online-cpu-zh.sh](runtime/deploy_tools/funasr-runtime-deploy-online-cpu-zh.sh)
- [runtime/docs/SDK_tutorial.md](runtime/docs/SDK_tutorial.md)
- [runtime/docs/SDK_tutorial_en.md](runtime/docs/SDK_tutorial_en.md)
- [runtime/docs/SDK_tutorial_en_zh.md](runtime/docs/SDK_tutorial_en_zh.md)
- [runtime/docs/SDK_tutorial_online.md](runtime/docs/SDK_tutorial_online.md)
- [runtime/docs/SDK_tutorial_online_zh.md](runtime/docs/SDK_tutorial_online_zh.md)
- [runtime/docs/SDK_tutorial_zh.md](runtime/docs/SDK_tutorial_zh.md)
- [tests/test_hf_model_aliases.py](tests/test_hf_model_aliases.py)
- [tests/test_openai_api_docker_validation.py](tests/test_openai_api_docker_validation.py)

</details>



## Purpose and Scope

This page catalogs the pre-trained models available in FunASR, including their specifications, performance characteristics, and access methods. FunASR provides a comprehensive collection of industrial-grade speech models across multiple repositories (ModelScope, HuggingFace, OpenAI), covering tasks such as automatic speech recognition (ASR), voice activity detection (VAD), punctuation restoration, speaker verification, emotion recognition, and multimodal processing.

For information about model architecture implementations, see [Model Architectures](#5). For training custom models, see [Training and Fine-tuning](#8). For deploying models as services, see [Runtime and Deployment](#4).

---

## Model Repository Architecture

FunASR integrates with major model repositories through the `AutoModel` class. Models are resolved via name mappings and automatically downloaded to local cache directories on first use.

### Repository Integration and Code Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        UserCode["User Code:<br/>model = AutoModel(model='paraformer-zh')"]
    end
    
    subgraph "AutoModel Class - funasr/auto/auto_model.py"
        AutoModelInit["AutoModel.__init__()"]
        NameResolver["_resolve_model_name()<br/>using name_maps_ms/hf/openai"]
        DownloadFunc["download_model()<br/>funasr/download/download_model_from_hub.py"]
    end
    
    subgraph "Name Maps - funasr/download/name_maps_from_hub.py"
        MSMap["name_maps_ms<br/>Dict[str, str]"]
        HFMap["name_maps_hf<br/>Dict[str, str]"]
        OAMap["name_maps_openai<br/>Dict[str, str]"]
    end
    
    subgraph "Model Hub APIs"
        ModelScope["ModelScope API<br/>download_from_ms()"]
        HuggingFace["HuggingFace API<br/>download_from_hf()"]
        OpenAI["OpenAI Whisper<br/>whisper.load_model()"]
    end
    
    subgraph "Local Cache Directories"
        MSCache["~/.cache/modelscope/hub/models/"]
        HFCache["~/.cache/huggingface/hub/models/"]
    end
    
    subgraph "Model Registry - funasr/register/tables.py"
        ModelRegistry["tables.model_classes<br/>@tables.register decorator"]
        ModelClasses["Registered Models:<br/>Paraformer, SenseVoice,<br/>WhisperWarp, QwenAudioWarp"]
    end
    
    UserCode --> AutoModelInit
    AutoModelInit --> NameResolver
    NameResolver --> MSMap
    NameResolver --> HFMap
    NameResolver --> OAMap
    
    MSMap -->|hub='ms'| DownloadFunc
    HFMap -->|hub='hf'| DownloadFunc
    OAMap -->|hub='openai'| DownloadFunc
    
    DownloadFunc -->|download_from_ms| ModelScope
    DownloadFunc -->|download_from_hf| HuggingFace
    DownloadFunc -->|hub='openai'| OpenAI
    
    ModelScope --> MSCache
    HuggingFace --> HFCache
    
    MSCache --> ModelRegistry
    HFCache --> ModelRegistry
    
    ModelRegistry --> ModelClasses
```

**Sources:** [funasr/download/name_maps_from_hub.py:1-57](), [funasr/models/whisper/model.py:20-33](), [funasr/download/download_model_from_hub.py:9-41]()

---

## Model Registry System

FunASR uses dictionary-based name mappings to translate user-friendly model names into repository-specific identifiers. Parallel dictionaries (`name_maps_ms`, `name_maps_hf`, `name_maps_openai`) support the corresponding model hubs.

### Name Resolution Mechanism

```mermaid
graph LR
    subgraph "User Code"
        UserCall["AutoModel(model='paraformer-zh', hub='ms')"]
    end
    
    subgraph "name_maps_from_hub.py Dictionaries"
        MSMap["name_maps_ms"]
        HFMap["name_maps_hf"]
        OAMap["name_maps_openai"]
    end
    
    subgraph "Resolved Repository IDs"
        MSID["'iic/speech_paraformer-large_asr_nat-zh-cn...'"]
        HFID["'funasr/paraformer-zh'"]
        OAID["'large-v3'"]
    end
    
    subgraph "Hub API Calls"
        MSDownload["download_from_ms()"]
        HFDownload["download_from_hf()"]
        OADownload["whisper.load_model()"]
    end
    
    UserCall -->|hub='ms'| MSMap
    UserCall -->|hub='hf'| HFMap
    UserCall -->|hub='openai'| OAMap
    
    MSMap -->|Dict lookup| MSID
    HFMap -->|Dict lookup| HFID
    OAMap -->|Dict lookup| OAID
    
    MSID --> MSDownload
    HFID --> HFDownload
    OAID --> OADownload
```

**Sources:** [funasr/download/name_maps_from_hub.py:1-57](), [funasr/models/whisper/model.py:52-56]()

---

## Primary ASR Models

The following table lists the representative speech recognition models available in FunASR, their capabilities, and performance profiles.

| Model Alias | Hub Mapping (ModelScope) | Languages | Key Features | Speed (GPU) |
|:-----------|:-------------------------|:----------|:-------------|:------------|
| `sensevoice` | `iic/SenseVoiceSmall` | zh/en/ja/ko/yue | Emotion, Event detection, LID | 170x |
| `paraformer` | `iic/speech_paraformer-large_asr_nat-zh-cn...` | zh/en | Industrial-grade, Punctuation | 120x |
| `paraformer-zh-streaming` | `iic/speech_paraformer-large_asr_nat-zh-cn...online` | zh/en | Real-time/Streaming ASR | - |
| `fun-asr-nano` | `FunAudioLLM/Fun-ASR-Nano` | zh/en/ja + Dialects | LLM-based, Timestamps | 17x |
| `Whisper-large-v3-turbo` | `iic/Whisper-large-v3-turbo` | Multilingual | ASR, Translation, LID | - |

**Sources:** [funasr/download/name_maps_from_hub.py:1-19](), [examples/openai_api/README.md:89-95](), [model_zoo/modelscope_models_zh.md:19-27]()

---

## Supporting Models

### VAD, Punctuation, and Enhancement Models

These models are often used as components within an `AutoModel` pipeline to provide end-to-end processing.

| Model Alias | Type | ModelScope Path | Code Registry Key |
|:-----------|:-----|:----------------|:------------------|
| `fsmn-vad` | VAD | `iic/speech_fsmn_vad_zh-cn-16k-common-pytorch` | `fsmn-vad` |
| `ct-punc` | Punctuation | `iic/punc_ct-transformer_cn-en-common-vocab471067-large` | `ct-punc` |
| `cam++` | Speaker | `iic/speech_campplus_sv_zh-cn_16k-common` | `cam++` |
| `emotion2vec_plus_large` | Emotion | `iic/emotion2vec_plus_large` | `emotion2vec_plus_large` |
| `fa-zh` | Alignment | `iic/speech_timestamp_prediction-v1-16k-offline` | `fa-zh` |

**Sources:** [funasr/download/name_maps_from_hub.py:7-17](), [model_zoo/readme.md:30-32](), [examples/industrial_data_pretraining/whisper/demo.py:12]()

---

## Accessing Models

### Using AutoModel API

Models are loaded using the `AutoModel` class. The toolkit handles the mapping from aliases (like `Whisper-large-v3-turbo`) to the actual hub path and initializes the corresponding wrapper class (e.g., `WhisperWarp` for Whisper models).

```python
from funasr import AutoModel

# Load Whisper via FunASR wrapper with integrated VAD
model = AutoModel(
    model="Whisper-large-v3-turbo",
    vad_model="iic/speech_fsmn_vad_zh-cn-16k-common-pytorch",
    vad_kwargs={"max_single_segment_time": 30000},
)

# Inference with specific DecodingOptions for Whisper
DecodingOptions = {
    "task": "transcribe",
    "language": None,
    "beam_size": None,
    "fp16": True,
    "without_timestamps": False,
}

res = model.generate(
    input="https://isv-data.oss-cn-hangzhou.aliyuncs.com/ics/MaaS/ASR/test_audio/asr_example_zh.wav",
    DecodingOptions=DecodingOptions,
)
```

**Sources:** [examples/industrial_data_pretraining/whisper/demo.py:10-30](), [funasr/models/whisper/model.py:20-33](), [funasr/models/whisper/model.py:111-190]()

### Deployment Matrix and Resource Selection

For production deployment, users should select a path based on throughput and latency requirements:

*   **Python API**: Best for offline jobs and first evaluation [docs/deployment_matrix.md:10]().
*   **OpenAI-compatible API**: Easiest integration for apps already supporting OpenAI audio APIs, providing endpoints like `/v1/audio/transcriptions` [examples/openai_api/README.md:5-16]().
*   **Runtime WebSocket**: Required for live captions and long-lived audio streams [docs/deployment_matrix.md:15]().
*   **vLLM Acceleration**: Recommended for high-throughput LLM-based ASR like `fun-asr-nano` [docs/deployment_matrix.md:17]().

**Sources:** [docs/deployment_matrix.md:5-21](), [examples/openai_api/README.md:98-103]()

---

## Model Licensing

### Software License
The FunASR framework code is licensed under the **MIT License**.
**Sources:** [examples/industrial_data_pretraining/whisper/demo.py:4]()

### Model License
Pre-trained models from the ModelScope ecosystem typically follow the **FunASR Model Open Source License Agreement**. Users are free to use, copy, modify, and share models provided they indicate the model source and author information.
**Sources:** [model_zoo/readme.md:5-6](), [docs/index.rst:10]()

---


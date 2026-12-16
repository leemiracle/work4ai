<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Boss/GPT-SoVITS · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [README.md](README.md)
- [api.py](api.py)
- [api_v2.py](api_v2.py)
- [config.py](config.py)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the GPT-SoVITS system, focusing on how major components interact and the layered design of the codebase. It covers the interface layer, model layer, orchestration layer, and configuration systems that enable training and inference workflows.

For detailed information about specific subsystems:
- Core model architectures (SynthesizerTrn, Text2SemanticLightningModule) → See [Core Model Architectures](#2.1)
- Text processing pipeline → See [Text Processing Pipeline](#2.2)
- Training workflows → See [Training Pipeline](#2.3)
- Inference workflows → See [Inference Pipeline](#2.4)

---

## Architectural Overview

GPT-SoVITS follows a layered architecture with clear separation between interface, orchestration, model, and configuration concerns. The system supports multiple model versions (v1/v2/v3/v4/v2Pro/v2ProPlus) with version-specific code paths managed through configuration and dynamic loading.

```mermaid
graph TB
    subgraph "Interface Layer"
        WebUI["webui.py<br/>Main WebUI<br/>Port 9874"]
        API["api.py / api_v2.py<br/>REST API<br/>Port 9880"]
        InferWebUI["inference_webui.py<br/>Inference WebUI<br/>Port 9872"]
        CLI["CLI Tools<br/>Batch Processing"]
    end
    
    subgraph "Orchestration Layer"
        ProcessMgr["Process Manager<br/>webui.py<br/>spawn/kill processes"]
        TTSClass["TTS Class<br/>TTS_infer_pack/TTS.py<br/>end-to-end pipeline"]
        ConfigMgr["TTS_Config<br/>model loading<br/>device management"]
    end
    
    subgraph "Model Layer"
        GPT["Text2SemanticLightningModule<br/>AR/models/t2s_lightning_module.py<br/>text → semantic tokens"]
        SoVITS["SynthesizerTrn<br/>SynthesizerTrnV3<br/>module/models.py<br/>semantic → audio"]
        Vocoder["BigVGAN / HiFiGAN<br/>Generator<br/>mel → waveform"]
    end
    
    subgraph "Feature Processing Layer"
        BERT["AutoModelForMaskedLM<br/>chinese-roberta<br/>text features"]
        CNHubert["CNHubert<br/>feature_extractor/cnhubert.py<br/>SSL features"]
        TextProc["TextPreprocessor<br/>TTS_infer_pack/TextPreprocessor.py<br/>G2P + normalization"]
    end
    
    subgraph "Configuration Layer"
        Config["config.py<br/>hardware detection<br/>device selection"]
        VersionDetect["process_ckpt.py<br/>get_sovits_version_from_path_fast<br/>version detection"]
        PretrainedPaths["pretrained_sovits_name<br/>pretrained_gpt_name<br/>model path mappings"]
    end
    
    WebUI --> ProcessMgr
    API --> TTSClass
    InferWebUI --> TTSClass
    CLI --> TTSClass
    
    ProcessMgr --> Config
    TTSClass --> ConfigMgr
    ConfigMgr --> VersionDetect
    ConfigMgr --> PretrainedPaths
    
    TTSClass --> GPT
    TTSClass --> SoVITS
    TTSClass --> Vocoder
    TTSClass --> BERT
    TTSClass --> CNHubert
    TTSClass --> TextProc
    
    Config --> GPT
    Config --> SoVITS
```

**Key Architectural Principles:**

1. **Version Polymorphism**: Models are loaded dynamically based on checkpoint metadata, with different execution paths for v1/v2 (direct decode) vs v3/v4 (CFM + vocoder)
2. **Process Isolation**: WebUI spawns separate processes for training, preprocessing, and inference to prevent resource conflicts
3. **Hardware Abstraction**: `config.py` detects GPU capabilities (compute capability, memory) and selects appropriate device/precision
4. **Modular Pipeline**: TTS inference is broken into discrete stages (text processing, semantic generation, acoustic synthesis) that can be reused

Sources: [webui.py:1-300](), [GPT_SoVITS/TTS_infer_pack/TTS.py:421-475](), [config.py:1-219](), [GPT_SoVITS/AR/models/t2s_lightning_module.py:1-50]()

---

## Component Layers

### Interface Layer

The interface layer provides multiple entry points for users and programs to access GPT-SoVITS functionality.

```mermaid
graph LR
    subgraph "User Interfaces"
        WebUI["webui.py"]
        API["api.py"]
        APIv2["api_v2.py"]
        InferWebUI["inference_webui.py<br/>inference_webui_fast.py"]
    end
    
    subgraph "Core Services"
        UVR5["UVR5 WebUI<br/>tools/uvr5/webui.py<br/>Port 9873"]
        Subfix["Audio Annotation<br/>tools/subfix_webui.py<br/>Port 9871"]
        ASR["ASR Services<br/>FunASR / FasterWhisper"]
        Slice["Audio Slicer<br/>tools/slice_audio.py"]
    end
    
    subgraph "Process Spawning"
        PLabel["p_label<br/>subprocess.Popen"]
        PUVR5["p_uvr5<br/>subprocess.Popen"]
        PASR["p_asr<br/>subprocess.Popen"]
        PTTSInfer["p_tts_inference<br/>subprocess.Popen"]
        PTrainGPT["p_train_GPT<br/>subprocess.Popen"]
        PTrainSoVITS["p_train_SoVITS<br/>subprocess.Popen"]
    end
    
    WebUI -->|"change_label()"| PLabel
    WebUI -->|"change_uvr5()"| PUVR5
    WebUI -->|"open_asr()"| PASR
    WebUI -->|"change_tts_inference()"| PTTSInfer
    WebUI -->|"open1Bb()"| PTrainGPT
    WebUI -->|"open1Ba()"| PTrainSoVITS
    
    PLabel -.spawns.-> Subfix
    PUVR5 -.spawns.-> UVR5
    PASR -.spawns.-> ASR
    PTTSInfer -.spawns.-> InferWebUI
```

**Component Descriptions:**

| Component | File | Purpose | Port |
|-----------|------|---------|------|
| Main WebUI | [webui.py:1-300]() | Training + inference + tools orchestration | 9874 |
| REST API v1 | [api.py:1-200]() | Programmatic TTS inference | 9880 |
| REST API v2 | [api_v2.py:1-200]() | Enhanced API with streaming support | 9880 |
| Inference WebUI | [inference_webui.py]() | Lightweight TTS-only interface | 9872 |
| UVR5 WebUI | [tools/uvr5/webui.py]() | Vocal separation interface | 9873 |
| Subfix WebUI | [tools/subfix_webui.py]() | Audio annotation/correction | 9871 |

**Process Management Pattern:**

The main WebUI uses a global process registry to track spawned subprocesses:

```python
# Global process handles in webui.py
p_label = None      # Audio annotation process
p_uvr5 = None       # UVR5 separation process
p_asr = None        # ASR transcription process
p_tts_inference = None  # TTS inference WebUI
p_train_GPT = None  # GPT training process
p_train_SoVITS = None   # SoVITS training process
```

Each process is spawned using `subprocess.Popen` with shell=True and can be terminated using `kill_process()` which sends SIGTERM signals to the process tree.

Sources: [webui.py:204-295](), [webui.py:301-326](), [webui.py:331-363](), [api.py:1-142](), [api_v2.py:1-50]()

---

### Orchestration Layer

The orchestration layer manages model lifecycle, coordinates multi-stage pipelines, and handles version-specific routing.

#### TTS Class Architecture

```mermaid
graph TB
    subgraph "TTS Class Initialization"
        TTSInit["TTS.__init__<br/>TTS_infer_pack/TTS.py"]
        ConfigLoad["TTS_Config<br/>load configs<br/>detect version"]
        ModelInit["_init_models<br/>load all models"]
    end
    
    subgraph "Model Loading"
        InitT2S["init_t2s_weights<br/>Text2SemanticLightningModule"]
        InitVITS["init_vits_weights<br/>SynthesizerTrn/V3"]
        InitBERT["init_bert_weights<br/>AutoModelForMaskedLM"]
        InitCNH["init_cnhuhbert_weights<br/>CNHubert"]
        InitVocoder["init_vocoder<br/>BigVGAN/HiFiGAN<br/>v3/v4 only"]
    end
    
    subgraph "Version Detection"
        GetVersion["get_sovits_version_from_path_fast<br/>process_ckpt.py<br/>detect from checkpoint"]
        LoadSovits["load_sovits_new<br/>process_ckpt.py<br/>load weights safely"]
    end
    
    subgraph "Inference Pipeline"
        GetTTS["get_tts_wav<br/>main inference entry"]
        TextPrep["_prepare_text<br/>TextPreprocessor"]
        RefPrep["_prepare_reference<br/>CNHubert + VQ"]
        GPTInfer["_t2s_infer<br/>semantic generation"]
        VITSInfer["_vits_infer<br/>audio synthesis"]
    end
    
    TTSInit --> ConfigLoad
    ConfigLoad --> ModelInit
    ModelInit --> InitT2S
    ModelInit --> InitVITS
    ModelInit --> InitBERT
    ModelInit --> InitCNH
    
    InitVITS --> GetVersion
    GetVersion --> LoadSovits
    LoadSovits -->|"v3 or v4"| InitVocoder
    
    GetTTS --> TextPrep
    GetTTS --> RefPrep
    TextPrep --> GPTInfer
    RefPrep --> GPTInfer
    GPTInfer --> VITSInfer
```

**TTS_Config Class:**

Manages configuration and model paths for different versions:

```python
# Default configurations per version
default_configs = {
    "v1": {
        "t2s_weights_path": "GPT_SoVITS/pretrained_models/s1bert25hz-2kh-...",
        "vits_weights_path": "GPT_SoVITS/pretrained_models/s2G488k.pth",
        ...
    },
    "v2": { ... },
    "v3": { ... },
    "v4": { ... },
    "v2Pro": { ... },
    "v2ProPlus": { ... }
}
```

The `TTS_Config` class:
- Validates paths and falls back to defaults if missing
- Detects CUDA availability and sets device
- Determines whether half-precision is supported
- Maintains version-specific parameters (sampling_rate, hop_length, etc.)

**Model Loading Strategy:**

1. **Version Detection**: [process_ckpt.py]() analyzes checkpoint headers/hashes to determine version
2. **Dynamic Instantiation**: Creates `SynthesizerTrn` for v1/v2 or `SynthesizerTrnV3` for v3/v4
3. **Conditional Vocoder**: Only v3/v4 load external vocoders (BigVGAN/HiFiGAN)
4. **LoRA Support**: v3/v4 detect LoRA checkpoints and apply PEFT wrappers

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:217-419](), [GPT_SoVITS/TTS_infer_pack/TTS.py:421-475](), [GPT_SoVITS/TTS_infer_pack/TTS.py:476-680](), [process_ckpt.py:1-200]()

---

### Model Layer

The model layer implements the core neural networks for text-to-speech synthesis.

#### Model Architecture by Version

```mermaid
graph TB
    subgraph "GPT Model - Text2Semantic"
        T2S["Text2SemanticLightningModule<br/>AR/models/t2s_lightning_module.py"]
        T2SModel["Text2SemanticDecoder<br/>AR/models/t2s_model.py"]
        Transformer["T2STransformer<br/>custom transformer blocks"]
        Embeddings["TokenEmbedding<br/>SinePositionalEmbedding"]
    end
    
    subgraph "SoVITS Models"
        V1V2["SynthesizerTrn<br/>module/models.py<br/>v1/v2/v2Pro"]
        V3V4["SynthesizerTrnV3<br/>module/models.py<br/>v3/v4"]
        
        subgraph "v1/v2 Architecture"
            EncP["TextEncoder enc_p"]
            EncQ["PosteriorEncoder enc_q"]
            Flow["ResidualCouplingBlock flow"]
            DecV1["Generator dec<br/>direct waveform"]
        end
        
        subgraph "v3/v4 Architecture"
            EncPV3["TextEncoder enc_p"]
            CFM["CFM cfm<br/>Conditional Flow Matching"]
            DecV3["Decoder dec<br/>mel-spectrogram"]
        end
    end
    
    subgraph "Vocoders - v3/v4 Only"
        BigVGAN["BigVGAN<br/>BigVGAN/bigvgan.py<br/>24kHz → waveform"]
        HiFiGAN["Generator<br/>module/models.py<br/>32kHz → waveform"]
    end
    
    T2S --> T2SModel
    T2SModel --> Transformer
    T2SModel --> Embeddings
    
    V1V2 --> EncP
    V1V2 --> EncQ
    V1V2 --> Flow
    V1V2 --> DecV1
    
    V3V4 --> EncPV3
    V3V4 --> CFM
    V3V4 --> DecV3
    
    DecV3 -->|"v3"| BigVGAN
    DecV3 -->|"v4"| HiFiGAN
```

**Version-Specific Routing:**

The `TTS` class uses conditional logic to route inference based on model version:

```python
# Version detection from checkpoint
version, model_version, if_lora_v3 = get_sovits_version_from_path_fast(weights_path)

# Model instantiation
if model_version not in {"v3", "v4"}:
    vits_model = SynthesizerTrn(...)  # v1/v2/v2Pro
    self.configs.use_vocoder = False
else:
    vits_model = SynthesizerTrnV3(...)  # v3/v4
    self.configs.use_vocoder = True
    self.init_vocoder(model_version)
```

**Key Model Components:**

| Component | File | Purpose | Versions |
|-----------|------|---------|----------|
| Text2SemanticLightningModule | [AR/models/t2s_lightning_module.py]() | GPT-based semantic token prediction | All |
| SynthesizerTrn | [module/models.py]() | Direct waveform synthesis | v1/v2/v2Pro |
| SynthesizerTrnV3 | [module/models.py]() | Mel-spectrogram generation | v3/v4 |
| BigVGAN | [BigVGAN/bigvgan.py]() | Neural vocoder (24kHz) | v3 |
| Generator (HiFiGAN) | [module/models.py]() | Neural vocoder (32kHz) | v4 |

**Speaker Verification (v2Pro/v2ProPlus):**

v2Pro variants include speaker verification embeddings for enhanced similarity:
- Uses `eres2netv2` model from [sv/sv.py]()
- Extracts 20480-dim speaker vectors
- Concatenated with acoustic features during synthesis
- Requires `5.1-sv/*.pt` features during training

Sources: [GPT_SoVITS/AR/models/t2s_lightning_module.py:1-100](), [GPT_SoVITS/AR/models/t2s_model.py:1-100](), [module/models.py:1-200](), [GPT_SoVITS/TTS_infer_pack/TTS.py:493-680]()

---

### Feature Processing Layer

The feature processing layer extracts multi-modal representations from text and audio.

```mermaid
graph LR
    subgraph "Text Processing"
        RawText["Input Text"]
        LangSeg["LangSegmenter<br/>text/LangSegmenter.py<br/>detect language"]
        TextNorm["text_normalize<br/>normalize numbers/dates"]
        G2P["G2P Conversion<br/>text-to-phoneme"]
        BERTEmbed["BERT Embeddings<br/>chinese-roberta<br/>1024-dim"]
    end
    
    subgraph "Audio Processing"
        RawAudio["Reference Audio"]
        Resample["resample<br/>to 16kHz"]
        CNHubertEx["CNHubert.forward<br/>feature_extractor/cnhubert.py<br/>768-dim SSL"]
        VQEncode["vq_model.extract_latent<br/>semantic codes"]
        STFTEx["spectrogram_torch<br/>reference mel-spec"]
    end
    
    subgraph "Speaker Verification - v2Pro Only"
        SVExtract["SV.get_speaker_embedding<br/>sv/sv.py<br/>20480-dim"]
    end
    
    RawText --> LangSeg
    LangSeg --> TextNorm
    TextNorm --> G2P
    G2P --> BERTEmbed
    
    RawAudio --> Resample
    Resample --> CNHubertEx
    CNHubertEx --> VQEncode
    Resample --> STFTEx
    Resample --> SVExtract
```

**TextPreprocessor Class:**

Coordinates multi-language text processing:

```python
class TextPreprocessor:
    def __init__(self, bert_model, tokenizer, device):
        self.bert_model = bert_model
        self.tokenizer = tokenizer
        self.device = device
        
    def preprocess(self, text, lang, version):
        # 1. Language segmentation
        segments = self.segment_by_language(text, lang)
        
        # 2. Text normalization
        normalized = self.normalize_text(segments)
        
        # 3. G2P conversion
        phones = self.text_to_phonemes(normalized)
        
        # 4. BERT feature extraction (Chinese only)
        bert_features = self.extract_bert_features(phones)
        
        return phones, bert_features
```

**CNHubert Feature Extraction:**

Self-supervised learning features from audio:

```python
# In TTS class
def get_prompt_semantic(self, ref_audio_path):
    # Load and resample to 16kHz
    audio16k = self.load_audio(ref_audio_path, 16000)
    
    # Extract SSL features
    ssl_content = self.cnhuhbert_model(audio16k.unsqueeze(0))  # [1, T, 768]
    
    # Quantize to discrete codes
    codes = self.vq_model.extract_latent(ssl_content)  # [1, T]
    
    return codes
```

**G2P Support by Language:**

| Language | Library | File |
|----------|---------|------|
| Chinese | g2pW (polyphone) | [GPT_SoVITS/text/G2PWModel/]() |
| English | g2p_en | [GPT_SoVITS/text/english.py]() |
| Japanese | pyopenjtalk | [GPT_SoVITS/text/japanese.py]() |
| Korean | g2pk2 | [GPT_SoVITS/text/korean.py]() |
| Cantonese | ToJyutping | [GPT_SoVITS/text/cantonese.py]() |

Sources: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:1-200](), [feature_extractor/cnhubert.py:1-100](), [GPT_SoVITS/TTS_infer_pack/TTS.py:776-850](), [text/LangSegmenter.py:1-100]()

---

### Configuration Layer

The configuration layer handles hardware detection, model path management, and version-specific settings.

#### Hardware Abstraction

```mermaid
graph TB
    subgraph "Hardware Detection"
        GPUCount["torch.cuda.device_count<br/>enumerate GPUs"]
        GetCap["torch.cuda.get_device_capability<br/>compute capability"]
        GetMem["torch.cuda.get_device_properties<br/>total memory"]
        GetName["torch.cuda.get_device_name<br/>device name"]
    end
    
    subgraph "Device Configuration"
        DeviceCheck["get_device_dtype_sm<br/>config.py:149-168"]
        Is16Series["Detect GTX 16xx<br/>FP32 only"]
        InferDevice["infer_device<br/>best device selection"]
        IsHalf["is_half<br/>FP16 capability"]
    end
    
    subgraph "Global State"
        GPUInfos["GPU_INFOS: list[str]<br/>display strings"]
        GPUIndex["GPU_INDEX: set[int]<br/>valid device indices"]
        Memset["memset: set[float]<br/>available memory"]
        ISGpu["IS_GPU: bool<br/>CUDA available"]
    end
    
    GPUCount --> DeviceCheck
    GetCap --> DeviceCheck
    GetMem --> DeviceCheck
    GetName --> DeviceCheck
    
    DeviceCheck --> Is16Series
    DeviceCheck --> InferDevice
    DeviceCheck --> IsHalf
    
    DeviceCheck --> GPUInfos
    DeviceCheck --> GPUIndex
    DeviceCheck --> Memset
    DeviceCheck --> ISGpu
```

**Hardware Detection Logic:**

The `get_device_dtype_sm` function determines optimal device and precision:

```python
def get_device_dtype_sm(idx: int) -> tuple[torch.device, torch.dtype, float, float]:
    cpu = torch.device("cpu")
    cuda = torch.device(f"cuda:{idx}")
    
    if not torch.cuda.is_available():
        return cpu, torch.float32, 0.0, 0.0
    
    # Get device properties
    capability = torch.cuda.get_device_capability(idx)
    name = torch.cuda.get_device_name(idx)
    mem_gb = torch.cuda.get_device_properties(idx).total_memory / (1024**3)
    
    major, minor = capability
    sm_version = major + minor / 10.0
    
    # GTX 16xx series: no tensor cores, FP32 only
    is_16_series = bool(re.search(r"16\d{2}", name)) and sm_version == 7.5
    
    # Insufficient memory or old GPU
    if mem_gb < 4 or sm_version < 5.3:
        return cpu, torch.float32, 0.0, 0.0
    
    # GTX 16xx or compute capability 6.1: FP32 only
    if sm_version == 6.1 or is_16_series:
        return cuda, torch.float32, sm_version, mem_gb
    
    # Modern GPU: FP16 supported
    if sm_version > 6.1:
        return cuda, torch.float16, sm_version, mem_gb
    
    return cpu, torch.float32, 0.0, 0.0
```

**Model Path Management:**

Configuration maps version strings to pretrained model paths:

| Version | GPT Model Path | SoVITS Model Path |
|---------|----------------|-------------------|
| v1 | `s1bert25hz-2kh-longer-...ckpt` | `s2G488k.pth` |
| v2 | `s1bert25hz-5kh-longer-...ckpt` | `gsv-v2final.../s2G2333k.pth` |
| v3 | `s1v3.ckpt` | `s2Gv3.pth` |
| v4 | `s1v3.ckpt` | `gsv-v4.../s2Gv4.pth` |
| v2Pro | `s1v3.ckpt` | `v2Pro/s2Gv2Pro.pth` |
| v2ProPlus | `s1v3.ckpt` | `v2Pro/s2Gv2ProPlus.pth` |

User-trained weights are organized in version-specific directories:
- `SoVITS_weights/` (v1), `SoVITS_weights_v2/` (v2), etc.
- `GPT_weights/` (v1), `GPT_weights_v2/` (v2), etc.

**Dynamic Batch Size Calculation:**

WebUI calculates default batch sizes based on GPU memory:

```python
def set_default():
    if is_gpu_ok:
        minmem = min(mem)  # Minimum memory across GPUs
        default_batch_size = int(minmem // 2 if version not in {"v3", "v4"} else minmem // 8)
        default_batch_size_s1 = int(minmem // 2)
    else:
        # CPU: use system RAM / 4
        default_batch_size = int(psutil.virtual_memory().total / 1024 / 1024 / 1024 / 4)
```

v3/v4 use smaller batch sizes (memory // 8) due to higher memory requirements from CFM architecture.

Sources: [config.py:1-219](), [config.py:148-196](), [webui.py:104-139](), [GPT_SoVITS/configs/tts_infer.yaml:1-57]()

---

## Model Version Architecture

GPT-SoVITS supports six distinct model versions with different architectural characteristics and hardware requirements.

### Version Comparison

| Version | Sample Rate | Architecture | Vocoder | VRAM (Training) | VRAM (Inference) | Key Feature |
|---------|-------------|--------------|---------|-----------------|------------------|-------------|
| v1 | 32kHz | SynthesizerTrn | None (direct) | ~10GB | ~4GB | Original baseline |
| v2 | 32kHz | SynthesizerTrn | None (direct) | ~10GB | ~4GB | 2k→5k hours pretrain |
| v3 | 24kHz | SynthesizerTrnV3 + CFM | BigVGAN | ~8GB (LoRA) / ~14GB | ~6GB | Flow matching + LoRA |
| v4 | 48kHz | SynthesizerTrnV3 + CFM | HiFiGAN | ~8GB (LoRA) / ~14GB | ~6GB | Fixes v3 artifacts |
| v2Pro | 32kHz | SynthesizerTrn + SV | None (direct) | ~12GB | ~5GB | Speaker verification |
| v2ProPlus | 32kHz | SynthesizerTrn + SV | None (direct) | ~12GB | ~5GB | Enhanced SV |

### Version Detection and Loading

```mermaid
graph TB
    subgraph "Version Detection Flow"
        LoadCkpt["load_sovits_new<br/>process_ckpt.py"]
        CheckHeader["Check checkpoint header<br/>LoRA indicators"]
        CheckHash["Check file hash<br/>known pretrained models"]
        CheckSize["Check file size<br/>size heuristics"]
        CheckWeight["Check weight shapes<br/>enc_p.text_embedding"]
    end
    
    subgraph "Version Assignment"
        DetectV1["322 classes → v1"]
        DetectV2["512 classes → v2"]
        DetectV3["Has LoRA / CFM → v3"]
        DetectV4["HiFiGAN vocoder → v4"]
        DetectPro["Has SV path → v2Pro"]
    end
    
    subgraph "Model Instantiation"
        CreateV1V2["SynthesizerTrn<br/>use_vocoder=False"]
        CreateV3V4["SynthesizerTrnV3<br/>use_vocoder=True"]
        LoadVocoder["Load BigVGAN/HiFiGAN"]
    end
    
    LoadCkpt --> CheckHeader
    CheckHeader --> CheckHash
    CheckHash --> CheckSize
    CheckSize --> CheckWeight
    
    CheckWeight --> DetectV1
    CheckWeight --> DetectV2
    CheckHeader --> DetectV3
    CheckHeader --> DetectV4
    CheckHash --> DetectPro
    
    DetectV1 --> CreateV1V2
    DetectV2 --> CreateV1V2
    DetectPro --> CreateV1V2
    
    DetectV3 --> CreateV3V4
    DetectV4 --> CreateV3V4
    CreateV3V4 --> LoadVocoder
```

**Version-Specific Code Paths:**

```python
# In TTS.init_vits_weights
version, model_version, if_lora_v3 = get_sovits_version_from_path_fast(weights_path)

if model_version not in {"v3", "v4"}:
    # v1/v2/v2Pro: Direct waveform generation
    vits_model = SynthesizerTrn(
        filter_length // 2 + 1,
        segment_size // hop_length,
        n_speakers=n_speakers,
        **kwargs
    )
    self.configs.use_vocoder = False
    
else:
    # v3/v4: Mel-spectrogram + external vocoder
    kwargs["version"] = model_version
    vits_model = SynthesizerTrnV3(
        filter_length // 2 + 1,
        segment_size // hop_length,
        n_speakers=n_speakers,
        **kwargs
    )
    self.configs.use_vocoder = True
    self.init_vocoder(model_version)
    
    # Remove encoder_q for inference-only checkpoints
    if "pretrained" not in weights_path and hasattr(vits_model, "enc_q"):
        del vits_model.enc_q
```

**LoRA Support (v3/v4):**

LoRA checkpoints contain only low-rank adapter weights, requiring base model for initialization:

```python
if if_lora_v3 == True:
    # Load base model
    path_sovits = pretrained_sovits_name[model_version]
    if not os.path.exists(path_sovits):
        raise FileExistsError(f"Base model {path_sovits} missing for LoRA")
    
    # Load base weights first
    dict_s2_base = torch.load(path_sovits)
    vq_model.load_state_dict(dict_s2_base["weight"], strict=False)
    
    # Apply LoRA adapters
    peft_config = LoraConfig(...)
    vq_model = get_peft_model(vq_model, peft_config)
    vq_model.load_state_dict(dict_s2["weight"], strict=False)
```

Sources: [process_ckpt.py:1-200](), [GPT_SoVITS/TTS_infer_pack/TTS.py:493-680](), [api.py:378-460](), [config.py:12-28]()

---

## Data Flow Patterns

### Inference Data Flow

```mermaid
graph TB
    subgraph "Input Stage"
        InputText["Input Text<br/>任意长度"]
        RefAudio["Reference Audio<br/>3-10 seconds"]
        RefText["Reference Text<br/>Optional"]
    end
    
    subgraph "Text Preparation"
        LangSeg["Language Segmentation<br/>LangSegmenter.cut"]
        TextNorm["Text Normalization<br/>text_normalize"]
        G2PConv["G2P Conversion<br/>text_to_sequence"]
        BERTEx["BERT Extraction<br/>get_bert_feature"]
    end
    
    subgraph "Reference Preparation"
        LoadAudio["Load Audio<br/>resample to 16kHz"]
        CNHubertEx["CNHubert<br/>extract SSL features"]
        VQExtract["VQ Encoding<br/>extract_latent"]
        SpecGen["Spectrogram<br/>spectrogram_torch"]
    end
    
    subgraph "GPT Semantic Generation"
        ConcatInputs["Concatenate<br/>phones + BERT + prompt_semantic"]
        GPTForward["t2s_model.infer<br/>autoregressive sampling"]
        SampleLogits["top_k / top_p / temperature<br/>repetition_penalty"]
        GenCodes["pred_semantic<br/>[batch, seq_len]"]
    end
    
    subgraph "SoVITS Audio Synthesis"
        CheckVer{Version?}
        V1V2Decode["SynthesizerTrn.infer<br/>direct waveform"]
        V3V4CFM["SynthesizerTrnV3.infer<br/>mel generation"]
        V3Vocoder["BigVGAN<br/>mel → 24kHz audio"]
        V4Vocoder["HiFiGAN<br/>mel → 48kHz audio"]
    end
    
    subgraph "Post-processing"
        SpeedAdj["Speed Adjustment<br/>ffmpeg atempo"]
        Concat["Concatenate Segments<br/>add silence"]
        SuperRes["Super-resolution<br/>24kHz → 48kHz<br/>v3 optional"]
    end
    
    InputText --> LangSeg
    LangSeg --> TextNorm
    TextNorm --> G2PConv
    G2PConv --> BERTEx
    
    RefAudio --> LoadAudio
    LoadAudio --> CNHubertEx
    CNHubertEx --> VQExtract
    LoadAudio --> SpecGen
    
    BERTEx --> ConcatInputs
    VQExtract --> ConcatInputs
    ConcatInputs --> GPTForward
    GPTForward --> SampleLogits
    SampleLogits --> GenCodes
    
    GenCodes --> CheckVer
    SpecGen --> CheckVer
    
    CheckVer -->|"v1/v2"| V1V2Decode
    CheckVer -->|"v3"| V3V4CFM
    CheckVer -->|"v4"| V3V4CFM
    
    V3V4CFM -->|"v3"| V3Vocoder
    V3V4CFM -->|"v4"| V4Vocoder
    
    V1V2Decode --> SpeedAdj
    V3Vocoder --> SpeedAdj
    V4Vocoder --> SpeedAdj
    
    SpeedAdj --> SuperRes
    SuperRes --> Concat
```

**Key Pipeline Methods:**

```python
class TTS:
    def get_tts_wav(self, text, text_lang, ref_audio_path, prompt_text, prompt_lang, ...):
        # 1. Text preparation
        phones, bert_features, norm_text = self._prepare_text(text, text_lang)
        
        # 2. Reference audio preparation
        prompt_semantic, refer_spec = self._prepare_reference(
            ref_audio_path, prompt_text, prompt_lang
        )
        
        # 3. GPT inference
        pred_semantic = self._t2s_infer(
            phones, bert_features, prompt_semantic,
            top_k, top_p, temperature, ...
        )
        
        # 4. SoVITS inference
        audio = self._vits_infer(
            pred_semantic, refer_spec, ...
        )
        
        # 5. Post-processing
        if speed_factor != 1.0:
            audio = speed_change(audio, speed_factor, self.configs.sampling_rate)
        
        return audio, self.configs.sampling_rate
```

**Streaming Modes:**

The system supports four streaming modes for low-latency inference:

| Mode | Description | Latency | Quality |
|------|-------------|---------|---------|
| 0 / False | Complete generation before output | Highest | Best |
| 1 / True | Stream per sentence segment | High | Best |
| 2 | Stream per semantic chunk | Medium | Good |
| 3 | Stream per token | Lowest | Good |

Sources: [GPT_SoVITS/TTS_infer_pack/TTS.py:822-1100](), [GPT_SoVITS/TTS_infer_pack/TTS.py:1102-1400](), [GPT_SoVITS/AR/models/t2s_model.py:250-500]()

---

### Training Data Flow

```mermaid
graph TB
    subgraph "Input Data"
        RawAudio["Raw Audio<br/>inp_wav_dir/"]
        InpText["Input List<br/>inp_text.list<br/>wav|speaker|lang|text"]
    end
    
    subgraph "Stage 1A - Text Processing"
        GetText["1-get-text.py<br/>parallel processing"]
        BERTExtract["Extract BERT features<br/>chinese-roberta"]
        GenPhonemes["Generate phonemes<br/>G2P conversion"]
        Output2["2-name2text.txt"]
        Output3["3-bert/*.pt"]
    end
    
    subgraph "Stage 1B - Audio Processing"
        GetHubert["2-get-hubert-wav32k.py<br/>parallel processing"]
        ResampleAudio["Resample to 32kHz"]
        CNHubertExtract["CNHubert extraction"]
        SVExtract["SV extraction<br/>v2Pro only"]
        Output4["4-cnhubert/*.pt"]
        Output5["5-wav32k/*.wav"]
        Output51["5.1-sv/*.pt"]
    end
    
    subgraph "Stage 1C - Semantic Extraction"
        GetSemantic["3-get-semantic.py<br/>parallel processing"]
        LoadS2G["Load pretrained s2G"]
        VQEncode["VQ encode<br/>extract_latent"]
        Output6["6-name2semantic.tsv"]
    end
    
    subgraph "Stage 2 - GPT Training"
        S1Config["s1longer.yaml<br/>s1longer-v2.yaml"]
        S1Train["s1_train.py<br/>Text2SemanticLightningModule"]
        GPTOut["GPT_weights_v*/<br/>exp-e{epoch}.ckpt"]
    end
    
    subgraph "Stage 3 - SoVITS Training"
        S2Config["s2.json<br/>s2v2Pro.json"]
        S2Train["s2_train.py<br/>s2_train_v3_lora.py"]
        SoVITSOut["SoVITS_weights_v*/<br/>exp_e{epoch}_s{step}.pth"]
    end
    
    RawAudio --> GetHubert
    InpText --> GetText
    
    GetText --> BERTExtract
    GetText --> GenPhonemes
    BERTExtract --> Output3
    GenPhonemes --> Output2
    
    GetHubert --> ResampleAudio
    GetHubert --> CNHubertExtract
    GetHubert --> SVExtract
    ResampleAudio --> Output5
    CNHubertExtract --> Output4
    SVExtract --> Output51
    
    Output4 --> GetSemantic
    GetSemantic --> LoadS2G
    LoadS2G --> VQEncode
    VQEncode --> Output6
    
    Output2 --> S1Train
    Output6 --> S1Train
    S1Config --> S1Train
    S1Train --> GPTOut
    
    Output3 --> S2Train
    Output5 --> S2Train
    Output51 --> S2Train
    S2Config --> S2Train
    S2Train --> SoVITSOut
```

**Parallel Processing Strategy:**

Feature extraction scripts support parallel processing across multiple GPUs:

```python
# In webui.py open1a function
gpu_names = gpu_numbers.split("-")  # e.g., "0-1-2"
all_parts = len(gpu_names)

for i_part in range(all_parts):
    config = {
        "i_part": str(i_part),
        "all_parts": str(all_parts),
        "_CUDA_VISIBLE_DEVICES": str(fix_gpu_number(gpu_names[i_part])),
        ...
    }
    os.environ.update(config)
    cmd = f'"{python_exec}" -s GPT_SoVITS/prepare_datasets/1-get-text.py'
    p = Popen(cmd, shell=True)
    ps1a.append(p)

# Wait for all processes
for p in ps1a:
    p.wait()

# Merge outputs
for i_part in range(all_parts):
    txt_path = f"{opt_dir}/2-name2text-{i_part}.txt"
    with open(txt_path, "r") as f:
        opt += f.read().strip("\n").split("\n")
    os.remove(txt_path)
```

**Dataset File Structure:**

Training expects data organized in `logs/exp_name/`:

```
logs/exp_name/
├── 2-name2text.txt          # Phoneme sequences
├── 3-bert/                  # BERT features per audio
│   ├── audio1.pt
│   └── audio2.pt
├── 4-cnhubert/              # SSL features per audio
│   ├── audio1.pt
│   └── audio2.pt
├── 5-wav32k/                # Resampled audio
│   ├── audio1.wav
│   └── audio2.wav
├── 5.1-sv/                  # Speaker vectors (v2Pro only)
│   ├── audio1.pt
│   └── audio2.pt
└── 6-name2semantic.tsv      # Semantic token IDs
```

Sources: [webui.py:780-862](), [webui.py:870-937](), [webui.py:960-1039](), [GPT_SoVITS/prepare_datasets/1-get-text.py](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py]()

---

## Hardware Abstraction and Deployment

### Multi-Device Support

The system abstracts hardware differences through the configuration layer, supporting:

**Device Types:**
- NVIDIA GPUs (CUDA 12.6, 12.8)
- AMD GPUs (ROCm 6.2)
- Apple Silicon (MPS)
- CPU fallback

**Precision Modes:**
- FP16 (half precision): 2x faster, 50% memory, requires tensor cores
- FP32 (full precision): Universal compatibility, better stability

**Device Selection Logic:**

```python
# In config.py
for i in range(max(GPU_COUNT, 1)):
    device, dtype, sm_version, mem_gb = get_device_dtype_sm(i)
    
    if device.type != "cpu":
        GPU_INFOS.append(f"{device.index}\t{torch.cuda.get_device_name(device.index)}")
        GPU_INDEX.add(device.index)

# Select best device (highest compute capability and memory)
infer_device = max(tmp, key=lambda x: (x[2], x[3]))[0]

# Global half-precision flag
is_half = any(dtype == torch.float16 for _, dtype, _, _ in tmp)
```

**Installation Variants:**

The `install.sh` script supports multiple deployment configurations:

```bash
# CUDA 12.6
bash install.sh --device CU126 --source HF --download-uvr5

# CUDA 12.8
bash install.sh --device CU128 --source ModelScope

# AMD ROCm
bash install.sh --device ROCM --source HF

# Apple Silicon / CPU
bash install.sh --device MPS --source HF-Mirror
```

**Docker Architecture:**

Four Docker service variants in `docker-compose.yaml`:

| Service | Base | Contents | Use Case |
|---------|------|----------|----------|
| GPT-SoVITS-CU126 | CUDA 12.6 | Full (ASR + UVR5) | Complete system |
| GPT-SoVITS-CU128 | CUDA 12.8 | Full (ASR + UVR5) | Latest CUDA |
| GPT-SoVITS-CU126-Lite | CUDA 12.6 | Base only | User downloads models |
| GPT-SoVITS-CU128-Lite | CUDA 12.8 | Base only | User downloads models |

Sources: [config.py:148-196](), [install.sh:1-200](), [docker-compose.yaml](), [Dockerfile]()

---


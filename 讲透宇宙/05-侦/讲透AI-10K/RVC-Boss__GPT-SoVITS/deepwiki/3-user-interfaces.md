<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Boss/GPT-SoVITS · page 3 User Interfaces · fetched 2026-11-19 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GPT_SoVITS/inference_webui.py](GPT_SoVITS/inference_webui.py)
- [GPT_SoVITS/inference_webui_fast.py](GPT_SoVITS/inference_webui_fast.py)
- [GPT_SoVITS/process_ckpt.py](GPT_SoVITS/process_ckpt.py)
- [api.py](api.py)
- [config.py](config.py)
- [tools/assets.py](tools/assets.py)
- [webui.py](webui.py)

</details>



The GPT-SoVITS system provides multiple web-based interfaces for different aspects of text-to-speech model training and inference. This document covers the architecture and components of the web interface subsystem, which enables user interaction through browser-based GUIs built with Gradio.

For detailed information about specific interfaces, see [Main WebUI](#3.1) for training orchestration, [Inference WebUI](#3.2) for TTS synthesis, [API Reference](#3.3) for programmatic access, and [Configuration Management](#3.4) for system settings.

## System Overview

The web interface subsystem consists of multiple independent Gradio applications that can be launched separately or together. Each interface serves a specific purpose in the GPT-SoVITS workflow, from data preparation and model training to inference and system configuration.

## Web Interface Architecture

```mermaid
graph TB
    subgraph "Web Interface Layer"
        MainWebUI["webui.py<br/>Main Orchestration Interface"]
        InfWebUI["inference_webui.py<br/>TTS Inference Interface"]  
        InfWebUIFast["inference_webui_fast.py<br/>Optimized Inference Interface"]
        SubfixUI["subfix_webui.py<br/>Audio Labeling Interface"]
        UVR5UI["uvr5/webui.py<br/>Vocal Separation Interface"]
    end
    
    subgraph "Process Management"
        ProcessControl["Process Control Functions<br/>kill_process()<br/>process_info()"]
        SubProcesses["Subprocess Management<br/>Popen instances<br/>p_label, p_uvr5, p_tts_inference"]
    end
    
    subgraph "Configuration System"
        ConfigModule["config.py<br/>System Configuration"]
        WeightJSON["weight.json<br/>Model Path Storage"]
        EnvVars["Environment Variables<br/>GPU settings, paths"]
    end
    
    subgraph "Asset Management"
        CSSAssets["tools/assets.py<br/>CSS styling"]
        JSAssets["JavaScript functions"]
        HTMLTemplates["HTML templates"]
        I18nSystem["tools/i18n/<br/>Internationalization"]
    end
    
    subgraph "Backend Services"
        TrainingProcs["Training Processes<br/>s1_train.py, s2_train.py"]
        DataPrepProcs["Data Preparation<br/>1-get-text.py, 2-get-hubert.py"]
        ASRProcs["ASR Processing<br/>tools/asr/"]
        InferenceEngine["TTS Engine<br/>TTS.py, models.py"]
    end
    
    MainWebUI --> ProcessControl
    InfWebUI --> InferenceEngine
    InfWebUIFast --> InferenceEngine
    
    ProcessControl --> SubProcesses
    SubProcesses --> TrainingProcs
    SubProcesses --> DataPrepProcs  
    SubProcesses --> ASRProcs
    
    MainWebUI --> ConfigModule
    InfWebUI --> ConfigModule
    InfWebUIFast --> ConfigModule
    
    ConfigModule --> WeightJSON
    ConfigModule --> EnvVars
    
    MainWebUI --> CSSAssets
    InfWebUI --> CSSAssets
    InfWebUIFast --> CSSAssets
    
    CSSAssets --> JSAssets
    CSSAssets --> HTMLTemplates
    MainWebUI --> I18nSystem
    InfWebUI --> I18nSystem
```

Sources: [webui.py:1-1660](), [GPT_SoVITS/inference_webui.py:1-1200](), [GPT_SoVITS/inference_webui_fast.py:1-524](), [config.py:1-219](), [tools/assets.py:1-74]()

## Core Web Interface Components

### Main Orchestration Interface

The primary web interface is implemented in `webui.py` and serves as the central hub for managing the entire GPT-SoVITS workflow. It provides controls for:

- **Process Management**: Functions like `change_label()`, `change_uvr5()`, `change_tts_inference()` manage subprocess lifecycle
- **Training Orchestration**: `open1Ba()` for SoVITS training, `open1Bb()` for GPT training  
- **Data Pipeline Control**: `open1a()`, `open1b()`, `open1c()` for the three-stage data preparation
- **Audio Processing**: `open_slice()`, `open_asr()`, `open_denoise()` for audio preprocessing

### Inference Interfaces

Two separate interfaces handle TTS inference:

- **Standard Interface** (`inference_webui.py`): Full-featured interface with all model options
- **Fast Interface** (`inference_webui_fast.py`): Optimized interface using the `TTS_infer_pack.TTS` pipeline for better performance

Both interfaces share similar functionality but use different backend implementations.

### Process Management System

```mermaid
graph LR
    subgraph "Process Control Flow"
        StartRequest["User Interface Request"]
        ProcessCheck{"Process Running?"}
        StartProcess["Start New Process<br/>Popen(cmd, shell=True)"]
        KillProcess["Kill Existing Process<br/>kill_process(pid)"]
        UpdateUI["Update UI State<br/>process_info()"]
    end
    
    subgraph "Process State Variables"  
        GlobalProcs["Global Process Variables<br/>p_label, p_uvr5, p_asr<br/>p_train_SoVITS, p_train_GPT"]
        ProcessPIDs["Process PIDs<br/>Tracked for cleanup"]
    end
    
    StartRequest --> ProcessCheck
    ProcessCheck -->|"No"| StartProcess
    ProcessCheck -->|"Yes"| KillProcess
    StartProcess --> UpdateUI
    KillProcess --> UpdateUI
    
    StartProcess --> GlobalProcs
    KillProcess --> GlobalProcs
    GlobalProcs --> ProcessPIDs
```

Sources: [webui.py:212-243](), [webui.py:271-296](), [webui.py:302-326]()

## Configuration and Asset Management

### Configuration System

The web interfaces rely on a centralized configuration system:

- **`config.py`**: Defines system-wide settings including GPU configuration, model paths, and port assignments
- **`weight.json`**: Stores user-selected model paths for persistence across sessions
- **Environment Variables**: Used for runtime configuration like `CUDA_VISIBLE_DEVICES`, `is_half`, `version`

Key configuration elements:

| Component | Purpose | Default Value |
|-----------|---------|---------------|
| `webui_port_main` | Main interface port | 9874 |
| `webui_port_infer_tts` | Inference interface port | 9872 |
| `webui_port_uvr5` | UVR5 interface port | 9873 |
| `webui_port_subfix` | Audio labeling port | 9871 |
| `exp_root` | Experiment directory | "logs" |
| `python_exec` | Python executable path | `sys.executable` |

### Asset Management

The `tools/assets.py` module provides:

- **CSS Styling**: Responsive design with dark/light theme support
- **JavaScript Functions**: Client-side functionality like theme deletion
- **HTML Templates**: Common header templates with project links and branding

Sources: [config.py:138-146](), [tools/assets.py:14-50](), [tools/assets.py:52-73]()

## Interface Integration Points

### Model Weight Management

Both inference interfaces implement dynamic model switching:

```mermaid
graph TB
    subgraph "Model Weight Flow"
        UserSelection["User Model Selection<br/>SoVITS_dropdown, GPT_dropdown"]
        WeightValidation["Weight Path Validation<br/>name2sovits_path, name2gpt_path"]
        ModelLoading["Model Loading Functions<br/>change_sovits_weights()<br/>change_gpt_weights()"]
        StateUpdate["UI State Updates<br/>Language choices, visibility"]
        PersistState["Persist to weight.json"]
    end
    
    subgraph "Configuration Sources"
        ConfigChoices["get_weights_names()<br/>Scan weight directories"]
        PretrainedPaths["pretrained_sovits_name<br/>pretrained_gpt_name"]
        UserWeights["User-trained weights<br/>SoVITS_weight_root<br/>GPT_weight_root"]
    end
    
    UserSelection --> WeightValidation
    WeightValidation --> ModelLoading
    ModelLoading --> StateUpdate
    StateUpdate --> PersistState
    
    ConfigChoices --> UserSelection
    PretrainedPaths --> ConfigChoices
    UserWeights --> ConfigChoices
```

Sources: [GPT_SoVITS/inference_webui.py:229-368](), [GPT_SoVITS/inference_webui_fast.py:233-298](), [config.py:86-113]()

### Internationalization Support

All web interfaces support multiple languages through the `tools/i18n` system:

- **Language Detection**: Automatic detection from system locale or command line arguments
- **Dynamic Text**: All UI text uses `i18n()` function calls for translation
- **Supported Languages**: Multiple languages with fallback to Auto-detection

The language system is initialized in each interface with:
```python
language = os.environ.get("language", "Auto")
language = sys.argv[-1] if sys.argv[-1] in scan_language_list() else language
i18n = I18nAuto(language=language)
```

Sources: [GPT_SoVITS/inference_webui.py:129-131](), [webui.py:66-68](), [tools/i18n/i18n.py]()

## Deployment and Access

The web interfaces are designed for both local and remote access:

- **Local Development**: Interfaces bind to `0.0.0.0` for network access
- **Shared Access**: Optional sharing through Gradio's sharing mechanism controlled by `is_share` environment variable
- **Process Isolation**: Each interface runs as an independent process for stability
- **Resource Management**: GPU assignment and memory management through environment variables

The main orchestration interface can launch and manage all other interfaces as needed, providing a unified entry point for the GPT-SoVITS system while maintaining modularity and independence of individual components.

Sources: [webui.py:332-364](), [GPT_SoVITS/inference_webui.py:84-90](), [GPT_SoVITS/inference_webui_fast.py:45-52]()

---


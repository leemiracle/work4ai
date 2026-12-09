<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 7 User Interface · fetched 2026-12-09 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [requirements.txt](requirements.txt)
- [tabs/inference/inference.py](tabs/inference/inference.py)
- [tabs/tts/tts.py](tabs/tts/tts.py)

</details>



This document covers Applio's web-based user interface system, including its architecture, tab organization, and integration with backend services. The UI is built using Gradio and provides a comprehensive interface for voice conversion, model training, and system management.

For details, see [Gradio Web Interface](#7.1).

## Main Application Architecture

Applio's user interface is centered around a Gradio web application defined in `app.py`. The application uses a tab-based organization to separate functional areas, with each tab implemented as a separate module in the `tabs/` directory.

The boot sequence involves checking for the `config.json` [app.py:12-20](), applying platform-specific patches for Windows [app.py:69-80](), and initializing the theme engine [app.py:141-143]().

### UI Architecture Diagram
Title: UI Component and Code Entity Mapping
```mermaid
graph TB
    subgraph "Main Application [app.py]"
        AppPy["app.py<br/>Main Gradio Entry"]
        LaunchGradio["launch_gradio()<br/>gr.Blocks.launch"]
    end
    
    subgraph "UI Foundation"
        GradioBlocks["gr.Blocks<br/>Interface Container"]
        ThemeLoader["loadThemes.load_theme()<br/>assets/themes/loadThemes.py"]
        I18nSystem["I18nAuto<br/>assets/i18n/i18n.py"]
    end
    
    subgraph "Tab Modules [tabs/]"
        InferenceTab["inference_tab()<br/>tabs/inference/inference.py"]
        TrainingTab["train_tab()<br/>tabs/train/train.py"]
        TTSTab["tts_tab()<br/>tabs/tts/tts.py"]
        RealtimeTab["realtime_tab()<br/>tabs/realtime/realtime.py"]
        SettingsTab["settings_tab()<br/>tabs/settings/settings.py"]
    end
    
    subgraph "Logic Layer [core.py]"
        InferCore["run_infer_script()"]
        TrainCore["run_train_script()"]
        Prereqs["run_prerequisites_script()"]
    end
    
    AppPy --> Prereqs
    AppPy --> GradioBlocks
    GradioBlocks --> InferenceTab
    GradioBlocks --> TrainingTab
    GradioBlocks --> TTSTab
    
    InferenceTab --> InferCore
    TrainingTab --> TrainCore
```
**Sources:** [app.py:101-125](), [app.py:146-216](), [app.py:219-242]()

## Tab System Organization

The interface is organized into logical tabs, each mapped to a specific feature set. For details on the architecture of this aggregation, see [Gradio Web Interface](#7.1).

*   **Inference:** Single and batch voice conversion. See [Inference Tab](#7.2).
*   **Training:** Custom model creation pipeline. See [Training Tab](#7.3).
*   **TTS:** Text-to-Speech integration using `edge-tts`. See [TTS Tab](#7.4).
*   **Settings & Utilities:** System configuration, downloads, and extra tools. See [Additional Tabs and Features](#7.5).

**Sources:** [app.py:179-211]()

## Inference Tab Interface

The Inference tab provides the primary interface for voice conversion. It features an automated discovery system for `.pth` (models) and `.index` (feature indices) files located in the `logs/` directory [tabs/inference/inference.py:23-24]().

A key feature is the `match_index` logic which attempts to auto-pair a selected voice model with its corresponding index file based on naming conventions [tabs/inference/inference.py:226-231](). It also supports complex presets for parameters like pitch, index rate, and volume envelope [tabs/inference/inference.py:143-153]().

For details, see [Inference Tab](#7.2).

**Sources:** [tabs/inference/inference.py:88-123](), [tabs/inference/inference.py:172-205]()

## Training Tab Interface

The Training tab manages the full lifecycle of model creation. It integrates a "Dataset Creator" for processing raw audio and provides controls for the four-stage training pipeline (preprocess, extract, train, index). 

The UI handles hardware-specific settings such as batch size and total epochs, and interacts with `core.py` to trigger the underlying CLI commands. For details, see [Training Tab](#7.3).

**Sources:** [app.py:182-183](), [requirements.txt:16-19]()

## TTS Tab Interface

The TTS tab acts as a bridge between Text-to-Speech engines and the RVC inference pipeline. It uses a voice catalog defined in `tts_voices.json` [tabs/tts/tts.py:31-34]().

### TTS Pipeline Mapping
Title: TTS UI to Core Pipeline
```mermaid
graph LR
    subgraph "UI Layer [tabs/tts/tts.py]"
        TextIn["tts_text<br/>gr.Textbox"]
        VoiceSel["tts_voice<br/>gr.Dropdown"]
        ModelSel["model_file<br/>gr.Dropdown"]
    end

    subgraph "Orchestration [core.py]"
        TTS_Script["run_tts_script()"]
    end

    subgraph "External/Lib"
        EdgeTTS["edge-tts<br/>Middleware"]
        RVC_Infer["VoiceConverter<br/>rvc/infer/infer.py"]
    end

    TextIn --> TTS_Script
    VoiceSel --> TTS_Script
    TTS_Script --> EdgeTTS
    EdgeTTS --> RVC_Infer
    ModelSel --> RVC_Infer
```
For details, see [TTS Tab](#7.4).

**Sources:** [tabs/tts/tts.py:51-121](), [tabs/tts/tts.py:157-182]()

## Additional Tabs and Features

Applio includes several auxiliary interfaces:
*   **Settings:** Manages `config.json` updates, including theme selection via `loadThemes.py` and internationalization via `I18nAuto`.
*   **Download:** Interface for `model_download.py` to fetch models from URLs or Google Drive.
*   **Extra:** Utilities for audio analysis and model information viewing.
*   **TensorBoard:** A proxied interface to monitor training progress.

For details, see [Additional Tabs and Features](#7.5).

**Sources:** [app.py:203-210](), [tabs/inference/inference.py:15-16]()

---


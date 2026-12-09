<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [app.py](app.py)
- [assets/config_template.json](assets/config_template.json)
- [core.py](core.py)
- [docker-compose.yaml](docker-compose.yaml)
- [requirements.txt](requirements.txt)
- [run-applio.sh](run-applio.sh)
- [run-tensorboard.sh](run-tensorboard.sh)
- [tabs/train/train.py](tabs/train/train.py)

</details>



## Purpose and Scope

Applio is a comprehensive, high-quality voice conversion system built around RVC (Retrieval-based Voice Conversion) technology, designed for ease of use and performance [README.md:13-13](). This document provides a high-level overview of Applio's system architecture, core components, and the data flow through its various subsystems.

For detailed installation instructions, see [Installation & Setup](), and for in-depth technical documentation, refer to [Core System Architecture]().

## System Architecture

Applio's architecture centers around a central orchestration layer in `core.py`, which coordinates between user interfaces (Gradio, CLI) and the underlying RVC processing modules.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "User_Interfaces"
        app_py["app.py<br/>Gradio Web Interface"]
        core_cli["core.py<br/>CLI Commands"]
        colab["assets/Applio.ipynb<br/>Google Colab"]
    end
    
    subgraph "Core_Orchestration"
        core_py["core.py<br/>Central Dispatcher"]
        config_py["rvc/configs/config.py<br/>Config Loader"]
    end
    
    subgraph "Processing_Systems"
        rvc_train["rvc/train/<br/>Training Pipeline"]
        rvc_infer["rvc/infer/<br/>Inference Engine"]
        rvc_realtime["rvc/realtime/<br/>Real-time Processing"]
        tabs_tts["tabs/tts/<br/>Text-to-Speech"]
    end
    
    subgraph "Configuration_Layer"
        config_json["assets/config.json<br/>System Configuration"]
        i18n["assets/i18n/<br/>Localization"]
        plugins["tabs/plugins/<br/>Plugin System"]
    end
    
    app_py --> core_py
    core_cli --> core_py
    colab --> app_py
    
    core_py --> rvc_train
    core_py --> rvc_infer
    core_py --> rvc_realtime
    core_py --> tabs_tts
    
    config_json --> config_py
    config_py --> core_py
    i18n --> app_py
    plugins --> app_py
```
Sources: [app.py:101-111](), [core.py:48-52](), [README.md:30-33]()

## Key Features

Applio provides a modular feature set accessible through a tabbed Gradio interface defined in `app.py` [app.py:167-211]().

| Feature | Code Entity / Implementation | Configuration |
|---------|---------------|---------------|
| **Voice Conversion** | `VoiceConverter.convert_audio` [core.py:41-45]() | `pth_path`, `index_path` |
| **Model Training** | `run_train_script` [tabs/train/train.py:15-15]() | `logs/` directory structure |
| **Real-time Conversion** | `realtime_tab` [app.py:110-110]() | `assets/config.json` [assets/config_template.json:15-24]() |
| **Text-to-Speech** | `edge-tts` integration [requirements.txt:27-27]() | `rvc/lib/tools/tts_voices.json` |
| **Model Blending** | `model_blender` [core.py:21-21]() | Weighted ratio fusion |
| **Plugin System** | `plugins_tab` [app.py:108-108]() | `assets/config.json` plugin list |
| **Localization** | `I18nAuto` class [assets/i18n/i18n.py]() | `lang` in config |

### Deployment and Distribution Architecture

```mermaid
graph LR
    subgraph "Local_Entry_Points"
        run_install_sh["run-install.sh<br/>Unix Setup"]
        run_applio_sh["run-applio.sh<br/>Unix Startup"]
        makefile["Makefile<br/>Development Commands"]
    end
    
    subgraph "Containerization"
        dockerfile["Dockerfile<br/>Python 3.12 Image"]
        docker_compose["docker-compose.yaml<br/>NVIDIA GPU Setup"]
    end
    
    subgraph "Application_Core"
        app_main["app.py<br/>Main Entry"]
        core_main["core.py<br/>CLI Entry"]
    end
    
    run_install_sh --> app_main
    run_applio_sh --> app_main
    makefile --> run_install_sh
    
    dockerfile --> app_main
    docker_compose --> dockerfile
```
Sources: [run-applio.sh:9-9](), [Makefile:9-18](), [Dockerfile:34-35](), [docker-compose.yaml:10-16]()

## Data Flow Architecture

### Inference Pipeline
The inference process is managed by `VoiceConverter` in `rvc/infer/infer.py` [core.py:41-44](). It takes an input audio path and applies a series of transformations including pitch extraction and index retrieval.

```mermaid
graph TD
    subgraph "Input"
        audio_in["Audio Input"]
        model_pth["Model (.pth)"]
        index_file["Index (.index)"]
    end
    
    subgraph "Conversion_Logic"
        vc_class["VoiceConverter.convert_audio"]
        f0_method["F0 Extraction<br/>(RMVPE/FCPE/CREPE)"]
        embedder["ContentVec/Hubert<br/>Feature Extraction"]
        faiss_idx["FAISS Index<br/>Feature Retrieval"]
    end
    
    subgraph "Output"
        post_proc["Post-processing<br/>(Pedalboard/Limiter)"]
        audio_out["Converted Audio"]
    end
    
    audio_in --> vc_class
    model_pth --> vc_class
    index_file --> vc_class
    
    vc_class --> f0_method
    vc_class --> embedder
    embedder --> faiss_idx
    faiss_idx --> post_proc
    post_proc --> audio_out
```
Sources: [core.py:55-181](), [requirements.txt:7-12]()

### Training Pipeline
Training follows a four-stage process: preprocessing, feature extraction, model training, and index generation.

```mermaid
graph TD
    subgraph "Preparation"
        dataset["assets/datasets/"]
        preprocess["run_preprocess_script"]
    end
    
    subgraph "Extraction"
        extract["run_extract_script"]
        f0_ext["F0 Extraction"]
        emb_ext["Embedding Extraction"]
    end
    
    subgraph "Training"
        train["run_train_script"]
        logs["logs/ (Checkpoints)"]
    end
    
    subgraph "Finalization"
        index["run_index_script"]
        export["extract_model"]
    end
    
    dataset --> preprocess
    preprocess --> extract
    extract --> f0_ext
    extract --> emb_ext
    f0_ext --> train
    emb_ext --> train
    train --> logs
    logs --> index
    logs --> export
```
Sources: [tabs/train/train.py:10-16](), [tabs/train/train.py:79-84]()

## Deployment Options

Applio supports multiple environments to cater to different hardware capabilities:

| Method | Script/File | Requirement |
|--------|-------------|-------------|
| **Windows** | `run-install.bat` | Windows OS |
| **Linux/macOS** | `run-install.sh` | Bash environment |
| **Docker** | `Dockerfile` | Docker + NVIDIA Container Toolkit |
| **Cloud** | `Applio.ipynb` | Google Colab / Kaggle |
| **CLI** | `core.py` | Python 3.10+ |

Sources: [README.md:60-72](), [Dockerfile:1-35](), [core.py:6-23]()

## Terms of Use
Applio is licensed under the **MIT License** [README.md:50-50](). Users are required to use the tool responsibly, respecting copyrights and privacy rights [README.md:44-48](). By using the official version, users accept responsibility for complying with the [TERMS_OF_USE.md]() [README.md:56-56]().

## Next Steps

1.  **[Installation & Setup]()**: Set up your local or cloud environment.
2.  **[Core System Architecture]()**: Understand the internal workings of the RVC engine.
3.  **[Training System]()**: Learn how to create your own voice models.
4.  **[Inference System]()**: Convert audio using existing models.

---


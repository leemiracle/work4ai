<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [.release](.release)
- [README.md](README.md)
- [assets/js/info_tooltip.js](assets/js/info_tooltip.js)
- [assets/style.css](assets/style.css)
- [kohya_gui.py](kohya_gui.py)
- [kohya_gui/offline_assets.py](kohya_gui/offline_assets.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [test/test_allowed_paths.py](test/test_allowed_paths.py)
- [tests/test_gradio_pin_policy.py](tests/test_gradio_pin_policy.py)
- [tests/test_info_tooltip_gradio6.py](tests/test_info_tooltip_gradio6.py)
- [tests/test_offline_gui_assets.py](tests/test_offline_gui_assets.py)
- [uv.lock](uv.lock)

</details>



This document provides a comprehensive introduction to the Kohya_ss repository, a user-friendly graphical interface for training and fine-tuning diffusion models. It explains the purpose, architecture, and core components of the system, offering a high-level understanding of how the GUI acts as an adapter for underlying training scripts.

## Purpose and Core Features

Kohya_ss is a Gradio-based GUI that wraps Kohya's Stable Diffusion training scripts (`sd-scripts`), providing an accessible interface for complex model training operations [README.md:8-12](). The project serves as a parameter-to-CLI adapter, automatically generating the command-line interface (CLI) commands required to execute backend scripts [README.md:14-16]().

### Supported Architectures and Methods
The GUI supports a wide range of diffusion model architectures and training methodologies:
- **Model Architectures:** Stable Diffusion 1.5/2.x, SDXL, SD3, Flux.1, Lumina Image 2.0, Anima, and HunyuanImage-2.1 [README.md:18-18]().
- **Training Methods:** LoRA (including LoHa, LoKr, and LyCORIS), DreamBooth, Fine-tuning, Textual Inversion, and LECO (concept erasure) [README.md:17-19]().
- **Optimizations:** Support for advanced optimizers like Prodigy, DAdaptation, and Lion, as well as memory-efficient techniques like FP8 training and block swapping for Flux models [requirements.txt:7-27](), [pyproject.toml:11-56]().

Sources: [README.md:8-19](), [requirements.txt:7-27]()

## System Architecture

### High-Level Component Overview

The following diagram illustrates the main components of the Kohya_ss system and how the Gradio interface orchestrates various training tabs and utility modules.

**System Entrypoint and Tab Orchestration**
```mermaid
graph TD
    subgraph "Frontend (Gradio UI)"
        kohya_gui["kohya_gui.py"]
        dreambooth_tab["dreambooth_gui.py:dreambooth_tab"]
        lora_tab["lora_gui.py:lora_tab"]
        ti_tab["textual_inversion_gui.py:ti_tab"]
        finetune_tab["finetune_gui.py:finetune_tab"]
        leco_tab["leco_gui.py:leco_tab"]
        utilities_tab["kohya_gui/utilities.py:utilities_tab"]
    end

    subgraph "Backend (sd-scripts Submodule)"
        train_db["sd-scripts/train_db.py"]
        train_network["sd-scripts/train_network.py"]
        train_ti["sd-scripts/train_textual_inversion.py"]
        fine_tune["sd-scripts/fine_tune.py"]
    end

    kohya_gui --> dreambooth_tab
    kohya_gui --> lora_tab
    kohya_gui --> ti_tab
    kohya_gui --> finetune_tab
    kohya_gui --> leco_tab
    kohya_gui --> utilities_tab

    dreambooth_tab -- "CLI Generation" --> train_db
    lora_tab -- "CLI Generation" --> train_network
    ti_tab -- "CLI Generation" --> train_ti
    finetune_tab -- "CLI Generation" --> fine_tune
```
Sources: [kohya_gui.py:17-25](), [kohya_gui.py:81-113](), [README.md:10-12]()

### Parameter and Configuration Data Flow

The system uses a dual-configuration approach: Gradio state for the UI and `config.toml` for persistent defaults.

```mermaid
flowchart TD
    subgraph "Configuration Management"
        config_toml["config.toml (Persistent Defaults)"]
        KohyaSSGUIConfig["class KohyaSSGUIConfig"]
        GUIState["Gradio Component State"]
    end

    subgraph "Execution Pipeline"
        CommandExecutor["CommandExecutor (Subprocess)"]
        Accelerate["accelerate launch"]
        SDScripts["sd-scripts/*.py"]
    end

    config_toml --> KohyaSSGUIConfig
    KohyaSSGUIConfig --> kohya_gui["kohya_gui.py"]
    kohya_gui --> GUIState
    GUIState -- "Build Arguments" --> CommandExecutor
    CommandExecutor --> Accelerate
    Accelerate --> SDScripts
```
Sources: [kohya_gui.py:144-148](), [kohya_gui.py:156-164](), [README.md:124-130]()

## Offline and Air-Gapped Operation

A key architectural feature of the GUI is its ability to run in offline environments after the initial installation. The system includes logic to patch Gradio assets to prevent calls to external CDNs.

- **Offline Theme:** The `build_offline_theme()` function configures Gradio to use local/system fonts (e.g., IBM Plex Sans) instead of fetching from Google Fonts [kohya_gui/offline_assets.py:52-67]().
- **HTML Patching:** The `rewrite_html_for_offline()` function strips remote script tags (like `cdnjs` for `iframe-resizer`) and injects vendored local versions [kohya_gui/offline_assets.py:105-130]().
- **README Sanitization:** The `sanitize_readme_for_about()` function removes remote badges and images from the Markdown displayed in the "About" tab to prevent tracking or loading failures in air-gapped setups [kohya_gui/offline_assets.py:91-97]().

Sources: [kohya_gui/offline_assets.py:1-157](), [kohya_gui.py:32-36]()

## Core Dependencies

The project relies on a modern Python stack (3.10 to 3.11) with the following primary dependencies:

| Category | Key Packages | Version (approx) | Purpose |
| :--- | :--- | :--- | :--- |
| **Framework** | `gradio` | 6.17.3 | GUI Framework [pyproject.toml:18]() |
| **Training Core** | `accelerate` | ≥ 1.7.0 | Distributed training/GPU orchestration [pyproject.toml:8]() |
| | `diffusers` | 0.32.2 | Diffusion model primitives [pyproject.toml:13]() |
| | `transformers` | 4.54.1 | Tokenizers and text encoders [pyproject.toml:52]() |
| **Optimization** | `bitsandbytes` | ≥ 0.45.0 | 8-bit quantization support [pyproject.toml:11]() |
| | `xformers` | ≥ 0.0.30 | Efficient attention kernels [pyproject.toml:56]() |
| **Specialized** | `lycoris-lora` | 3.2.0.post2 | LyCORIS algorithm support [pyproject.toml:25]() |
| | `prodigyopt` | 1.1.2 | Prodigy optimizer [pyproject.toml:34]() |

Sources: [pyproject.toml:6-57](), [requirements.txt:1-41]()

## Execution Environment

The GUI supports multiple installation and execution lifecycles:
- **Local:** Managed via `uv` or `pip`. `uv` is recommended for faster dependency isolation [README.md:66-82]().
- **Cloud:** Support for RunPod, Colab, and Novita via specialized setup scripts [README.md:83-109]().
- **Containerized:** A multi-stage Docker deployment using `docker-compose.yaml` [README.md:109-109]().

Sources: [README.md:56-110](), [.python-version:1-1]()

---


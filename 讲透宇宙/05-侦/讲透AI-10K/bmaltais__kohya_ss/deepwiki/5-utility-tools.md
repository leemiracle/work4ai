<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 5 Utility Tools · fetched 2026-11-19 -->

# Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kohya_gui/basic_caption_gui.py](kohya_gui/basic_caption_gui.py)
- [kohya_gui/blip2_caption_gui.py](kohya_gui/blip2_caption_gui.py)
- [kohya_gui/blip_caption_gui.py](kohya_gui/blip_caption_gui.py)
- [kohya_gui/class_folders.py](kohya_gui/class_folders.py)
- [kohya_gui/class_gui_config.py](kohya_gui/class_gui_config.py)
- [kohya_gui/convert_lcm_gui.py](kohya_gui/convert_lcm_gui.py)
- [kohya_gui/extract_lora_gui.py](kohya_gui/extract_lora_gui.py)
- [kohya_gui/git_caption_gui.py](kohya_gui/git_caption_gui.py)
- [kohya_gui/group_images_gui.py](kohya_gui/group_images_gui.py)
- [kohya_gui/merge_lora_gui.py](kohya_gui/merge_lora_gui.py)
- [kohya_gui/utilities.py](kohya_gui/utilities.py)
- [kohya_gui/wd14_caption_gui.py](kohya_gui/wd14_caption_gui.py)

</details>



## Overview and Purpose

The utility tools system provides a comprehensive suite of data preparation and model manipulation utilities for training workflows. These tools are primarily focused on image captioning, dataset preparation, and model conversion tasks. The utilities are accessible through a unified Gradio-based interface that organizes tools into logical groupings.

For information about training-specific configuration, see [Training Configuration](#4). For detailed model manipulation tools, see [Model Manipulation](#5.3).

## Architecture

The utility tools are organized through a centralized orchestration system that creates tabbed interfaces for different categories of utilities.

### Utility Organization Structure

```mermaid
graph TB
    MainUtilities["utilities_tab"] --> CaptioningTab["Captioning Tab"]
    MainUtilities --> ConvertModel["gradio_convert_model_tab"]
    MainUtilities --> GroupImages["gradio_group_images_gui_tab"]
    
    CaptioningTab --> BasicCaption["gradio_basic_caption_gui_tab"]
    CaptioningTab --> BlipCaption["gradio_blip_caption_gui_tab"]
    CaptioningTab --> Blip2Caption["gradio_blip2_caption_gui_tab"]
    CaptioningTab --> GitCaption["gradio_git_caption_gui_tab"]
    CaptioningTab --> WD14Caption["gradio_wd14_caption_gui_tab"]
    CaptioningTab --> ManualCaption["gradio_manual_caption_gui_tab"]
    CaptioningTab --> KontextCaption["gradio_kontext_manual_caption_gui_tab"]
    
    subgraph "Configuration"
        Config["KohyaSSGUIConfig"]
    end
    
    subgraph "Common Functions"
        CommonGUI["common_gui functions"]
        FolderOps["get_folder_path, list_dirs"]
        Environment["setup_environment"]
    end
    
    MainUtilities --> Config
    BasicCaption --> CommonGUI
    BlipCaption --> CommonGUI
    WD14Caption --> CommonGUI
    ManualCaption --> CommonGUI
    
    CommonGUI --> FolderOps
    CommonGUI --> Environment
```

Sources: [kohya_gui/utilities.py:14-42]()

### Core Utility Interface

The main `utilities_tab` function in [kohya_gui/utilities.py:14-42]() creates the top-level organization structure. It accepts common GUI components and configuration objects, then orchestrates the creation of all individual utility tabs.

```mermaid
graph LR
    subgraph "Input Parameters"
        TrainDataDir["train_data_dir_input"]
        RegDataDir["reg_data_dir_input"]
        OutputDir["output_dir_input"]
        LoggingDir["logging_dir_input"]
        HeadlessMode["headless"]
        ConfigObj["config: KohyaSSGUIConfig"]
    end
    
    subgraph "Utility Categories"
        CaptioningGroup["Captioning Tools Group"]
        ModelConversion["Model Conversion"]
        ImageGrouping["Image Grouping"]
    end
    
    TrainDataDir --> CaptioningGroup
    RegDataDir --> CaptioningGroup
    OutputDir --> CaptioningGroup
    LoggingDir --> CaptioningGroup
    HeadlessMode --> CaptioningGroup
    ConfigObj --> CaptioningGroup
    
    HeadlessMode --> ModelConversion
    HeadlessMode --> ImageGrouping
```

Sources: [kohya_gui/utilities.py:14-42]()

## Image Captioning Tools

The captioning tools provide various approaches to automatically generate or manually manage image captions for training datasets. For deep technical details on these tools, see [Image Captioning](#5.1).

### Automated Captioning
*   **WD14 Captioning**: Uses anime/illustration-focused tagging models (e.g., ConvNext, ViT) to generate descriptive tags [kohya_gui/wd14_caption_gui.py:27-37]().
*   **BLIP / BLIP2 Captioning**: Generates natural language descriptions using Salesforce's BLIP models [kohya_gui/blip_caption_gui.py:14-25](), [kohya_gui/blip2_caption_gui.py:112-126]().
*   **GIT Captioning**: Uses Microsoft's GenerativeImage2Text model [kohya_gui/git_caption_gui.py:15-24]().
*   **Basic Captioning**: A simple utility to create uniform caption files or perform batch find/replace operations on existing tags [kohya_gui/basic_caption_gui.py:22-31]().

### Manual Captioning
*   **Manual Captioning**: An interactive Gradio interface for per-image editing with pagination and quick-tagging features [kohya_gui/manual_caption_gui.py:164-249]().
*   **Kontext Manual Captioning**: Specialized tool for paired control/target image captioning [kohya_gui/utilities.py:29-33]().

## Image Processing

Utilities for preparing image datasets before training. For details, see [Image Processing](#5.2).

*   **Group Images**: Groups images into subfolders based on aspect ratio to optimize bucket training [kohya_gui/group_images_gui.py:15-23]().
*   **Dataset Balancing**: Tools for calculating repeats and balancing datasets (dataset_balancing_gui.py).

## Model Manipulation

Tools for extracting, merging, and converting trained models. For details, see [Model Manipulation](#5.3).

*   **Extract LoRA**: Extracts a LoRA network by calculating the difference between a finetuned model and its base model [kohya_gui/extract_lora_gui.py:28-43]().
*   **Merge LoRA**: Merges up to 4 LoRA models together or into a base Stable Diffusion checkpoint [kohya_gui/merge_lora_gui.py:104-107]().
*   **Convert to LCM**: Converts models to Latent Consistency Models (LCM) for faster inference [kohya_gui/convert_lcm_gui.py:25-30]().

## Model Analysis

Advanced utilities for inspecting and verifying model integrity. For details, see [Model Analysis](#5.4).

*   **LoHA/LyCORIS Analysis**: Specialized tools for analyzing and merging non-standard LoRA variants like LoHA and LoKr.
*   **LoRA Verification**: Tools to verify the compatibility and contents of `.safetensors` files.

## Folder and Configuration Management

The `Folders` class [kohya_gui/class_folders.py:6-21]() provides centralized folder selection and management, ensuring consistent paths across the GUI. Configuration is handled by `KohyaSSGUIConfig` [kohya_gui/class_gui_config.py:9-13](), which manages the `config.toml` persistence layer.

Sources: [kohya_gui/class_folders.py:6-21](), [kohya_gui/class_gui_config.py:9-13]()

---


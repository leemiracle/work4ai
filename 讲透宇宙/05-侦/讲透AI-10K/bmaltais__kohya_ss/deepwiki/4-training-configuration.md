<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 4 Training Configuration · fetched 2026-11-19 -->

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config example.toml](config example.toml)
- [kohya_gui/class_advanced_training.py](kohya_gui/class_advanced_training.py)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_flux1.py](kohya_gui/class_flux1.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)

</details>



## Purpose and Scope

This document covers the training configuration system in `kohya_ss`, which manages parameter settings, validation, and persistence for various diffusion model training methods. The configuration system provides both basic and advanced parameter controls through a unified GUI interface that generates command-line arguments for the underlying `sd-scripts` training scripts.

The system relies on a duality between **JSON** files (used to save/load the GUI state) and **TOML** files (used to pass arguments to the backend training scripts).

*   For information about the specific training GUI implementations, see [LoRA Training](#3.1), [DreamBooth Training](#3.2), [Fine-tuning](#3.3), and [Textual Inversion](#3.4).
*   For details about the underlying training execution, see [Advanced Features](#6).

## Configuration Architecture

The training configuration system is built around a modular class hierarchy that separates basic and advanced parameters, with specialized handling for different training types.

### Configuration Class Structure

```mermaid
graph TB
    ["BasicTraining"] -- "kohya_gui/class_basic_training.py" --> LoRAGUI["lora_gui.py"]
    ["AdvancedTraining"] -- "kohya_gui/class_advanced_training.py" --> LoRAGUI
    ["SourceModel"] -- "kohya_gui/class_source_model.py" --> LoRAGUI
    ["ConfigurationFile"] -- "kohya_gui/class_configuration_file.py" --> LoRAGUI
    ["flux1Training"] -- "kohya_gui/class_flux1.py" --> LoRAGUI
    
    subgraph "Training Type Handlers"
        LoRAGUI["lora_gui.py<br/>save_configuration()<br/>open_configuration()<br/>train_model()"]
        DreamBoothGUI["dreambooth_gui.py"]
        FinetuneGUI["finetune_gui.py"]
    end
    
    subgraph "Utilities"
        CommonGUI["common_gui.py<br/>calculate_max_train_steps()"]
        AccelerateLaunch["class_accelerate_launch.py"]
    end
    
    LoRAGUI --- CommonGUI
    DreamBoothGUI --- CommonGUI
    LoRAGUI --- AccelerateLaunch
```

Sources: [kohya_gui/class_basic_training.py:9-33](), [kohya_gui/class_advanced_training.py:13-46](), [kohya_gui/class_source_model.py:33-51](), [kohya_gui/class_configuration_file.py:10-36](), [kohya_gui/class_flux1.py:9-22]()

### Parameter Flow and Processing

The system bridges the gap between the Gradio frontend and the `sd-scripts` CLI.

```mermaid
graph LR
    subgraph "Natural Language Space (GUI)"
        UI["Gradio UI<br/>Slider: 'Train batch size'<br/>Checkbox: 'Cache latents'"]
    end
    
    subgraph "Code Entity Space (Backend)"
        ["BasicTraining.train_batch_size"]
        ["AdvancedTraining.gradient_accumulation_steps"]
        ["ConfigurationFile.config_file_name"]
    end
    
    subgraph "Execution"
        ["calculate_max_train_steps()"]
        ["run_cmd()"]
        ["train_network.py"]
    end
    
    UI --> ["BasicTraining.train_batch_size"]
    ["BasicTraining.train_batch_size"] --> ["calculate_max_train_steps()"]
    ["calculate_max_train_steps()"] --> ["run_cmd()"]
    ["run_cmd()"] --> ["train_network.py"]
```

Sources: [kohya_gui/common_gui.py:104-119](), [kohya_gui/class_basic_training.py:89-95](), [kohya_gui/class_advanced_training.py:81-88]()

## Basic Training Parameters

The `BasicTraining` class manages fundamental parameters common across all training types. These control the core training loop and optimization. For full details, see [Basic Training Options](#4.1).

### Core Training Controls
The class initializes UI components for batch size, epochs, and steps [kohya_gui/class_basic_training.py:82-129](). It also handles the `caption_extension` for dataset processing [kohya_gui/class_basic_training.py:124-129]().

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `train_batch_size` | `gr.Slider` | Samples per training batch | 1 |
| `epoch` | `gr.Number` | Number of training epochs | 1 |
| `max_train_steps` | `gr.Number` | Overrides total steps if > 0 | 1600 |
| `seed` | `gr.Number` | Random seed for reproducibility | 0 |

Sources: [kohya_gui/class_basic_training.py:87-144]()

## Advanced Training Parameters

The `AdvancedTraining` class provides sophisticated controls for optimization and regularization. For full details, see [Advanced Training Options](#4.2).

### Memory and Noise Optimization
Advanced options include `gradient_accumulation_steps` to simulate larger batches [kohya_gui/class_advanced_training.py:81-88]() and `noise_offset` to improve dynamic range in generated images [kohya_gui/class_advanced_training.py:404-411]().

### Loss Scheduling
The system supports `Scheduled Huber Loss`, allowing users to select between `huber`, `smooth_l1`, `l1`, and `l2` loss types [kohya_gui/class_advanced_training.py:147-152](), with schedules like `exponential` or `snr` [kohya_gui/class_advanced_training.py:153-162]().

Sources: [kohya_gui/class_advanced_training.py:145-179](), [kohya_gui/class_advanced_training.py:404-477]()

## Model and Dataset Configuration

The `SourceModel` class handles the selection of base models and output paths. For full details, see [Model and Dataset Configuration](#4.3).

*   **Model Detection**: Supports standard paths and HuggingFace identifiers like `runwayml/stable-diffusion-v1-5` [kohya_gui/class_source_model.py:114-116]().
*   **Dataset TOML**: Allows providing a specialized TOML file for complex dataset configurations (multiple folders, different resolutions) [kohya_gui/class_source_model.py:186-193]().
*   **Save Formats**: Models can be saved as `safetensors`, `ckpt`, or `diffusers` [kohya_gui/class_source_model.py:36-42]().

Sources: [kohya_gui/class_source_model.py:33-200]()

## Configuration Management

The `ConfigurationFile` class manages the persistence of GUI states into JSON files, typically stored in the `./presets` directory [kohya_gui/class_configuration_file.py:31-33]().

### Configuration Actions
*   **Load**: Reads a JSON file and populates the Gradio components.
*   **Save**: Serializes the current state of all registered fields.
*   **Refresh**: Updates the dropdown list of available configuration presets [kohya_gui/class_configuration_file.py:69-77]().

Sources: [kohya_gui/class_configuration_file.py:52-95]()

## Child Pages
- [Basic Training Options](#4.1) — Learning rates, optimizers, and batch settings.
- [Advanced Training Options](#4.2) — Noise offset, Huber loss, and memory optimizations.
- [Model and Dataset Configuration](#4.3) — Path management and dataset TOML structures.

---


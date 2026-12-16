<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Event Handling System · fetched 2026-11-19 -->

# Event Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/gradio/events/__init__.py](acestep/ui/gradio/events/__init__.py)
- [acestep/ui/gradio/events/dcw_defaults.py](acestep/ui/gradio/events/dcw_defaults.py)
- [acestep/ui/gradio/events/generation/__init__.py](acestep/ui/gradio/events/generation/__init__.py)
- [acestep/ui/gradio/events/generation/model_config.py](acestep/ui/gradio/events/generation/model_config.py)
- [acestep/ui/gradio/events/generation/model_config_test.py](acestep/ui/gradio/events/generation/model_config_test.py)
- [acestep/ui/gradio/events/generation/ui_helpers.py](acestep/ui/gradio/events/generation/ui_helpers.py)
- [acestep/ui/gradio/events/generation/ui_helpers_test.py](acestep/ui/gradio/events/generation/ui_helpers_test.py)
- [acestep/ui/gradio/events/generation_handlers.py](acestep/ui/gradio/events/generation_handlers.py)
- [acestep/ui/gradio/events/generation_handlers_test.py](acestep/ui/gradio/events/generation_handlers_test.py)
- [acestep/ui/gradio/events/wiring/__init__.py](acestep/ui/gradio/events/wiring/__init__.py)
- [acestep/ui/gradio/events/wiring/ast_test_utils.py](acestep/ui/gradio/events/wiring/ast_test_utils.py)
- [acestep/ui/gradio/events/wiring/decomposition_contract_generation_test.py](acestep/ui/gradio/events/wiring/decomposition_contract_generation_test.py)
- [acestep/ui/gradio/events/wiring/decomposition_contract_helpers.py](acestep/ui/gradio/events/wiring/decomposition_contract_helpers.py)
- [acestep/ui/gradio/events/wiring/decomposition_contract_training_test.py](acestep/ui/gradio/events/wiring/decomposition_contract_training_test.py)
- [acestep/ui/gradio/events/wiring/docstring_coverage_test.py](acestep/ui/gradio/events/wiring/docstring_coverage_test.py)
- [acestep/ui/gradio/events/wiring/generation_mode_wiring.py](acestep/ui/gradio/events/wiring/generation_mode_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_service_wiring.py](acestep/ui/gradio/events/wiring/generation_service_wiring.py)
- [acestep/ui/gradio/events/wiring/results_aux_wiring.py](acestep/ui/gradio/events/wiring/results_aux_wiring.py)
- [acestep/ui/gradio/events/wiring/training_dataset_builder_wiring.py](acestep/ui/gradio/events/wiring/training_dataset_builder_wiring.py)
- [acestep/ui/gradio/events/wiring/training_dataset_preprocess_wiring.py](acestep/ui/gradio/events/wiring/training_dataset_preprocess_wiring.py)
- [acestep/ui/gradio/events/wiring/training_lokr_wiring.py](acestep/ui/gradio/events/wiring/training_lokr_wiring.py)
- [acestep/ui/gradio/events/wiring/training_run_wiring.py](acestep/ui/gradio/events/wiring/training_run_wiring.py)
- [acestep/ui/gradio/interfaces/generation_advanced_dit_controls.py](acestep/ui/gradio/interfaces/generation_advanced_dit_controls.py)
- [acestep/ui/gradio/interfaces/generation_advanced_settings.py](acestep/ui/gradio/interfaces/generation_advanced_settings.py)

</details>



## Overview

The event handling system in ACE-Step 1.5's Gradio Web UI bridges user interactions with backend services through a modular wiring architecture. This system manages the complex data flow between UI components, backend handlers, and persistent state.

Key features include:
- **Modular Event Wiring**: Organization via `GenerationWiringContext` and specialized registration functions to keep the main entry point clean.
- **Service Injection**: Explicit passing of `AceStepHandler` and `LLMHandler` instances to handlers via the context objects.
- **Model-Aware UI Configuration**: Dynamic adjustment of UI limits and visibility based on the loaded model type (Turbo, SFT, or Base).
- **State Synchronization**: Orchestration of Gradio `State` components for batch queues and generation parameters.

## Architecture Overview

### Modular Wiring System

The event system is organized into a three-layer architecture to maintain a clean separation between UI definitions and business logic. The main entry point is `setup_event_handlers`, which initializes the wiring context and delegates to specialized registration modules.

**Diagram: Three-Layer Event Architecture**

```mermaid
graph TB
    subgraph EntryPoint["Entry Point Layer"]
        SETUP["setup_event_handlers()<br/>acestep/ui/gradio/events/__init__.py"]
        TRAIN_SETUP["setup_training_event_handlers()<br/>acestep/ui/gradio/events/__init__.py"]
    end
    
    subgraph WiringLayer["Wiring Layer (acestep/ui/gradio/events/wiring/)"]
        CTX_GEN["GenerationWiringContext"]
        CTX_TRAIN["TrainingWiringContext"]
        REG_SERVICE["register_generation_service_handlers()"]
        REG_MODE["register_generation_mode_handlers()"]
        REG_META["register_generation_metadata_handlers()"]
        REG_RUN["register_generation_run_handlers()"]
        REG_NAV["register_generation_batch_navigation_handlers()"]
        REG_AUX["register_results_aux_handlers()"]
        REG_TRAIN_DS_BUILDER["register_training_dataset_builder_handlers()"]
        REG_TRAIN_DS_LOAD["register_training_dataset_load_handler()"]
        REG_TRAIN_PREPROCESS["register_training_preprocess_handler()"]
        REG_TRAIN_RUN["register_training_run_handlers()"]
    end
    
    subgraph HandlerLayer["Handler Layer"]
        GEN_H["generation_handlers.py"]
        RES_H["results_handlers.py"]
        TRAIN_H["training_handlers.py"]
    end
    
    subgraph BackendServices["Backend Services"]
        DIT_H["dit_handler<br/>AceStepHandler"]
        LLM_H["llm_handler<br/>LLMHandler"]
        DS_H["dataset_handler<br/>DatasetHandler"]
    end
    
    SETUP -->|"Creates context"| CTX_GEN
    CTX_GEN -->|"Passed to"| REG_SERVICE
    CTX_GEN -->|"Passed to"| REG_MODE
    CTX_GEN -->|"Passed to"| REG_RUN
    CTX_GEN -->|"Passed to"| REG_NAV
    CTX_GEN -->|"Passed to"| REG_AUX
    CTX_GEN -->|"Passed to"| REG_META

    TRAIN_SETUP -->|"Creates context"| CTX_TRAIN
    CTX_TRAIN -->|"Passed to"| REG_TRAIN_DS_BUILDER
    CTX_TRAIN -->|"Passed to"| REG_TRAIN_DS_LOAD
    CTX_TRAIN -->|"Passed to"| REG_TRAIN_PREPROCESS
    CTX_TRAIN -->|"Passed to"| REG_TRAIN_RUN
    
    REG_RUN -->|"Wires to"| RES_H
    REG_MODE -->|"Wires to"| GEN_H
    REG_SERVICE -->|"Wires to"| GEN_H
    REG_AUX -->|"Wires to"| RES_H
    REG_TRAIN_DS_BUILDER -->|"Wires to"| TRAIN_H
    REG_TRAIN_DS_LOAD -->|"Wires to"| TRAIN_H
    REG_TRAIN_PREPROCESS -->|"Wires to"| TRAIN_H
    REG_TRAIN_RUN -->|"Wires to"| TRAIN_H
    
    RES_H -->|"Calls"| DIT_H
    GEN_H -->|"Calls"| LLM_H
    TRAIN_H -->|"Calls"| DIT_H
    TRAIN_H -->|"Calls"| LLM_H
    REG_SERVICE -->|"Calls"| DS_H
```

**Sources:** [acestep/ui/gradio/events/__init__.py:26-95](), [acestep/ui/gradio/events/__init__.py:98-132](), [acestep/ui/gradio/events/wiring/__init__.py:1-51]()

### Wiring Context Classes

The wiring layer uses typed context classes to encapsulate UI component maps and backend service instances. This prevents global variable reliance and enables clean dependency injection across the modular wiring helpers.

| Class | Purpose | Key Members |
| :--- | :--- | :--- |
| `GenerationWiringContext` | Shared context for generation and results tabs. | `demo`, `dit_handler`, `llm_handler`, `dataset_handler`, `dataset_section`, `generation_section`, `results_section` |
| `TrainingWiringContext` | Shared context for the LoRA training tab. | `demo`, `dit_handler`, `llm_handler`, `training_section` |

**Sources:** [acestep/ui/gradio/events/wiring/context.py:85-105](), [acestep/ui/gradio/events/__init__.py:56-64](), [acestep/ui/gradio/events/__init__.py:100-105]()

## Event Wiring Patterns

### Component-to-Handler Binding

Wiring functions bind UI components to handlers using Gradio methods. The `GenerationWiringContext` provides the necessary component mappings and backend references.

**Diagram: Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph UI_Space["Natural Language / UI Space"]
        BTN_LABEL["'Generate' Button"]
        CAPTION_INPUT["'Captions' Textbox"]
        MODE_SELECT["'Generation Mode' Dropdown"]
        INIT_BTN_LABEL["'Initialize Service' Button"]
        CHECKPOINT_DROPDOWN["'Checkpoint' Dropdown"]
    end

    subgraph Code_Space["Code Entity Space"]
        BTN_ENTITY["generation_section['generate_btn']"]
        CAP_ENTITY["generation_section['captions']"]
        MODE_ENTITY["generation_section['generation_mode']"]
        INIT_BTN_ENTITY["generation_section['init_btn']"]
        CHECKPOINT_ENTITY["generation_section['checkpoint_dropdown']"]
        HANDLER_GENERATE["res_h.generate_with_batch_management"]
        HANDLER_INIT["gen_h.init_service_wrapper"]
    end

    BTN_LABEL -.-> BTN_ENTITY
    CAPTION_INPUT -.-> CAP_ENTITY
    MODE_SELECT -.-> MODE_ENTITY
    INIT_BTN_LABEL -.-> INIT_BTN_ENTITY
    CHECKPOINT_DROPDOWN -.-> CHECKPOINT_ENTITY
    
    BTN_ENTITY --".click(fn=HANDLER_GENERATE)"--> HANDLER_GENERATE
    INIT_BTN_ENTITY --".click(fn=HANDLER_INIT)"--> HANDLER_INIT
    CHECKPOINT_ENTITY --".change(fn=gen_h.update_model_type_settings)"--> gen_h.update_model_type_settings
```

**Sources:** [acestep/ui/gradio/events/wiring/generation_run_wiring.py:11-46](), [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:68-72](), [acestep/ui/gradio/events/wiring/generation_service_wiring.py:60-75](), [acestep/ui/gradio/events/wiring/generation_service_wiring.py:95-113]()

### Service Initialization and Model Config

The `init_service_wrapper` function handles the complex logic of initializing both DiT and LLM services. It updates the UI based on the detected model type (e.g., setting inference steps to 8 for Turbo or 50 for SFT).

- **Model Detection**: `is_pure_base_model`, `is_sft_model`, and `_has_token("turbo", ...)` (used internally by `get_ui_control_config`) use word-boundary matching to identify model variants from paths. [acestep/ui/gradio/events/generation/model_config.py:20-92]()
- **UI Scaling**: `get_ui_control_config` returns different defaults (inference steps, visibility of guidance scale) based on these flags. [acestep/ui/gradio/events/generation/model_config.py:94-145]()
- **GPU Tiering**: `on_tier_change` adjusts VRAM-heavy settings like model compilation and quantization based on the detected hardware tier. [acestep/ui/gradio/events/generation/service_init.py:76-93]()
- **Batch Size Preservation**: `init_service_wrapper` ensures that if a `current_batch_size` is provided, it is preserved and clamped to the maximum allowed by the GPU configuration, rather than being reset to a default. [acestep/ui/gradio/events/generation_handlers_test.py:98-153]()

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:55-185](), [acestep/ui/gradio/events/wiring/generation_service_wiring.py:95-141](), [acestep/ui/gradio/events/generation/model_config.py:20-92](), [acestep/ui/gradio/events/generation/model_config.py:94-145](), [acestep/ui/gradio/events/generation_handlers_test.py:98-153]()

### Mode Switching and UI State

`register_generation_mode_handlers` manages the visibility and interactivity of components based on the selected generation mode.

- **Initial Load**: Gradio does not fire `.change()` for initial values, so a `.load()` event is used to synchronize mode-dependent UI state on first render. [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:83-87]()
- **Think Mode Defaults**: Switching "Think" mode triggers `update_dcw_defaults_for_think` to apply optimized DCW (Decomposition-Contract-Generation) settings. [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:88-98]()
- **Extract/Lego Sync**: Auto-fills `audio_duration` when a source audio file is uploaded in specific modes. [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:118-125]()
- **Repaint Mode Logic**: The `_on_repaint_mode_change` and `_on_repaint_strength_change` functions dynamically adjust the repaint strength slider and mode dropdown based on user interaction, ensuring consistency between the strength value and the selected repaint mode (conservative, balanced, aggressive). [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:16-35]()

**Sources:** [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:38-125](), [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:16-35]()

## Results and Batch Management

### Per-Sample Actions

The `register_results_aux_handlers` function wires individual actions for the 8 result slots, such as scoring, LRC generation, and sending to remix/repaint.

| Action | Logic | Implementation |
| :--- | :--- | :--- |
| **Send to Remix** | Transfers audio and metadata back to the generation tab. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:43-63]() |
| **Score Calculation** | Triggers multi-dimensional quality scoring for a specific slot. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:108-120]() |
| **LRC Generation** | Generates timestamps and lyrics for the selected sample. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:142-155]() |
| **Convert to Codes** | Converts the generated audio result into audio codes for display. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:158-166]() |
| **Save LRC** | Saves the generated LRC lyrics to a file. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:169-174]()

**Sources:** [acestep/ui/gradio/events/wiring/results_aux_wiring.py:13-174]()

### Metadata Synchronization

The system synchronizes "Auto" checkboxes with metadata fields. If a user manually edits a field like BPM, the corresponding "Auto" checkbox is automatically unchecked.

- **Auto-Checkbox Mapping**: Defined in `register_generation_service_handlers` using an `auto_field_map`. [acestep/ui/gradio/events/wiring/generation_service_wiring.py:180-210]()
- **Field Population**: When metadata is loaded from a file or created via a sample, `uncheck_auto_for_populated_fields` ensures the manual values are preserved. [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:174-178]()

**Sources:** [acestep/ui/gradio/events/wiring/generation_service_wiring.py:179-220]()

## Training Event Handling

Training events are managed via `TrainingWiringContext` and cover dataset building, preprocessing, and the training loop.

- **Dataset Builder**: `register_training_dataset_builder_handlers` connects the `DatasetBuilder` logic for scanning and labeling. [acestep/ui/gradio/events/wiring/training_dataset_builder_wiring.py]()
- **Preprocessing**: `register_training_preprocess_handler` handles the conversion of audio datasets into VAE latents. [acestep/ui/gradio/events/wiring/training_dataset_preprocess_wiring.py:31]()
- **Training Run**: `register_training_run_handlers` orchestrates the LoRA/LoKr training loop with real-time UI updates. [acestep/ui/gradio/events/wiring/training_run_wiring.py:30]()
- **Dataset Loading**: `register_training_dataset_load_handler` handles loading existing dataset JSON files for both the dataset builder and preprocessing sections. [acestep/ui/gradio/events/__init__.py:108-115](), [acestep/ui/gradio/events/__init__.py:121-128]()

**Sources:** [acestep/ui/gradio/events/__init__.py:98-132]()

---


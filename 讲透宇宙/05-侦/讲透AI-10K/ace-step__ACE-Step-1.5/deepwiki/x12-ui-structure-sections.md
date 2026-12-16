<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page UI Structure & Sections · fetched 2026-11-19 -->

# UI Structure & Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/gradio/events/results/audio_playback_updates.py](acestep/ui/gradio/events/results/audio_playback_updates.py)
- [acestep/ui/gradio/events/results/audio_playback_updates_test.py](acestep/ui/gradio/events/results/audio_playback_updates_test.py)
- [acestep/ui/gradio/events/results/batch_navigation.py](acestep/ui/gradio/events/results/batch_navigation.py)
- [acestep/ui/gradio/events/results/generation_info.py](acestep/ui/gradio/events/results/generation_info.py)
- [acestep/ui/gradio/events/results/generation_info_test.py](acestep/ui/gradio/events/results/generation_info_test.py)
- [acestep/ui/gradio/events/wiring/context.py](acestep/ui/gradio/events/wiring/context.py)
- [acestep/ui/gradio/events/wiring/context_test.py](acestep/ui/gradio/events/wiring/context_test.py)
- [acestep/ui/gradio/interfaces/audio_player_preferences.py](acestep/ui/gradio/interfaces/audio_player_preferences.py)
- [acestep/ui/gradio/interfaces/audio_player_preferences_test.py](acestep/ui/gradio/interfaces/audio_player_preferences_test.py)
- [acestep/ui/gradio/interfaces/generation.py](acestep/ui/gradio/interfaces/generation.py)
- [acestep/ui/gradio/interfaces/generation_decomposition_contract_test.py](acestep/ui/gradio/interfaces/generation_decomposition_contract_test.py)
- [acestep/ui/gradio/interfaces/generation_defaults.py](acestep/ui/gradio/interfaces/generation_defaults.py)
- [acestep/ui/gradio/interfaces/generation_service_config_toggles.py](acestep/ui/gradio/interfaces/generation_service_config_toggles.py)
- [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py](acestep/ui/gradio/interfaces/generation_tab_generate_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_primary_controls.py](acestep/ui/gradio/interfaces/generation_tab_primary_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_runtime_controls.py](acestep/ui/gradio/interfaces/generation_tab_runtime_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py](acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_section.py](acestep/ui/gradio/interfaces/generation_tab_section.py)
- [acestep/ui/gradio/interfaces/generation_tab_simple_controls.py](acestep/ui/gradio/interfaces/generation_tab_simple_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_source_controls.py](acestep/ui/gradio/interfaces/generation_tab_source_controls.py)
- [acestep/ui/gradio/interfaces/training.py](acestep/ui/gradio/interfaces/training.py)
- [acestep/ui/gradio/interfaces/training_contract_ast_utils.py](acestep/ui/gradio/interfaces/training_contract_ast_utils.py)
- [acestep/ui/gradio/interfaces/training_dataset_builder_tab.py](acestep/ui/gradio/interfaces/training_dataset_builder_tab.py)
- [acestep/ui/gradio/interfaces/training_dataset_tab_label_preview.py](acestep/ui/gradio/interfaces/training_dataset_tab_label_preview.py)
- [acestep/ui/gradio/interfaces/training_dataset_tab_save_preprocess.py](acestep/ui/gradio/interfaces/training_dataset_tab_save_preprocess.py)
- [acestep/ui/gradio/interfaces/training_dataset_tab_scan_settings.py](acestep/ui/gradio/interfaces/training_dataset_tab_scan_settings.py)
- [acestep/ui/gradio/interfaces/training_decomposition_contract_test.py](acestep/ui/gradio/interfaces/training_decomposition_contract_test.py)

</details>



## Purpose and Scope

This document describes the structural organization of the Gradio Web UI, explaining the main sections that comprise the interface, their components, and how they are assembled. This covers the visual layout and component organization, but not the business logic execution. For event handling and UI-to-backend wiring, see [Event Handling System](4.1.2). For batch management and navigation features, see [Results Management & Batch Navigation](4.1.3).

## Overall UI Architecture

The Gradio Web UI is constructed as a single `gr.Blocks` instance. The layout follows a specific vertical stack: Header, Dataset Explorer (hidden by default), Settings Accordion, and a Tabbed interface containing Generation and Training sections.

The UI components are orchestrated through specialized builder functions that return `ComponentMap` dictionaries [acestep/ui/gradio/events/wiring/context.py:12](). This design allows the `GenerationWiringContext` to centralize component references for event registration [acestep/ui/gradio/events/wiring/context.py:91-101]().

### UI Component Orchestration
The diagram below maps the relationship between the UI construction logic and the code entities defined in the `interfaces` sub-package.

```mermaid
graph TB
    subgraph "acestep.ui.gradio.interfaces"
        ROOT["create_gradio_interface()"]
        
        subgraph "Generation Section"
            GEN_ORCH["generation_tab_section.py<br/>create_generation_tab_section()"]
            SIMPLE["generation_tab_simple_controls.py"]
            SECONDARY["generation_tab_secondary_controls.py"]
            SOURCE["generation_tab_source_controls.py"]
            GEN_BTN["generation_tab_generate_controls.py"]
            MORPH["generation_tab_variation_morph_controls.py"]
        end
        
        subgraph "Training Section"
            TRAIN_ROOT["training.py<br/>create_training_section()"]
            BUILDER["training_dataset_builder_tab.py"]
        end
    end
    
    ROOT --> GEN_ORCH
    ROOT --> TRAIN_ROOT
    
    GEN_ORCH --> SIMPLE
    GEN_ORCH --> SECONDARY
    GEN_ORCH --> SOURCE
    GEN_ORCH --> GEN_BTN
    GEN_ORCH --> MORPH
    
    TRAIN_ROOT --> BUILDER
```

**Sources:** [acestep/ui/gradio/interfaces/generation_tab_section.py:34-50](), [acestep/ui/gradio/interfaces/training.py:50-68](), [acestep/ui/gradio/events/wiring/context.py:91-111]()

## Generation Tab Structure

The Generation Tab is the primary interface for music synthesis. It is orchestrated by `create_generation_tab_section`, which computes defaults based on the hardware profile (via `GPUConfig`) and the active model type [acestep/ui/gradio/interfaces/generation_tab_section.py:53-66]().

### 1. Mode Selection & Primary Controls
The UI dynamically adjusts based on whether a "Base" or "Turbo" model is loaded [acestep/ui/gradio/interfaces/generation_tab_section.py:61-66]().
*   **Mode Selector:** A `gr.Radio` component for choosing between `Simple`, `Custom`, `Remix`, `Repaint`, etc. [acestep/ui/gradio/interfaces/generation_tab_primary_controls.py:25-32]().
*   **Metadata Loading:** A `gr.UploadButton` for importing generation parameters from JSON files [acestep/ui/gradio/interfaces/generation_tab_primary_controls.py:34-40]().

### 2. Specialized Input Groups
Depending on the selected mode, different control groups are made visible:
*   **Custom Mode:** Provides `gr.Textbox` inputs for `captions` and `lyrics`, along with a `reference_audio` slot [acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py:66-108]().
*   **Source Audio & Analysis:** Used for `remix`, `repaint`, and `extract` tasks. Includes an `analyze_btn` to extract musical properties from uploaded files [acestep/ui/gradio/interfaces/generation_tab_source_controls.py:22-38]().
*   **Repainting:** Controls for `repainting_start` and `repainting_end` (in seconds), plus a `repaint_mode` dropdown (conservative, balanced, aggressive) [acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py:133-172]().
*   **LM Code Hints:** An accordion for providing manual audio codes or transcribing reference audio into codes [acestep/ui/gradio/interfaces/generation_tab_source_controls.py:85-117]().
*   **Variation & Morphing:** Located under the LM codes hints, providing knobs for `retake_variance` and `retake_seed` to adjust generation diversity [acestep/ui/gradio/interfaces/generation_tab_section.py:73-75]().

### 3. Execution Row
The bottom of the generation section contains the execution controls:
*   **Generate Button:** The primary trigger, identified as `acestep-generate-btn` [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py:96-102]().
*   **Runtime Toggles:** Includes `think_checkbox` (enables LLM reasoning), `auto_score` (quality assessment), `autogen_checkbox` (continuous generation), and `auto_lrc` (lyric timestamping) [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py:11-67]().

**Sources:** [acestep/ui/gradio/interfaces/generation_tab_section.py:68-90](), [acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py:11-172](), [acestep/ui/gradio/interfaces/generation_tab_source_controls.py:12-154](), [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py:70-111]()

## Training & Dataset Sections

The training interface is split into data preparation and model fine-tuning.

*   **Dataset Builder:** Managed by `training_dataset_builder_tab.py`, it includes settings for scanning local directories, filtering by duration, and performing offline preprocessing into tensor files [acestep/ui/gradio/interfaces/training_dataset_tab_scan_settings.py:1-20]().
*   **Training Tabs:** Separate sub-sections for LoRA and LoKr training, providing hyperparameter inputs for rank, alpha, and learning rate [acestep/ui/gradio/interfaces/training.py:8-24]().

**Sources:** [acestep/ui/gradio/interfaces/training.py:24-40](), [acestep/ui/gradio/interfaces/training_dataset_builder_tab.py:1-29]()

## Results & Playback UI

The results section displays generated content and metadata. A key feature is the **Audio Player Persistence** system.

### Audio Player Preferences
To prevent browser-side volume resets when Gradio remounts components, ACE-Step injects a custom JavaScript payload (`audio_player_preferences.js`) into the page `head` [acestep/ui/gradio/interfaces/audio_player_preferences.py:19-27]().
*   **Volume Sync:** Uses a `MutationObserver` to find all audio components and synchronize their volume to a value stored in `localStorage` [acestep/ui/gradio/interfaces/audio_player_preferences_test.py:32-50]().
*   **Smart Refresh:** When new audio is generated, the system calls `clear_audio_outputs_for_new_generation`, which returns `gr.update(playback_position=0)` for all players instead of clearing their values, avoiding a full component remount [acestep/ui/gradio/events/results/generation_info.py:25-41]().

### Generation Metadata Display
After synthesis, a summary string is built by `_build_generation_info` [acestep/ui/gradio/events/results/generation_info.py:43-50](). It displays:
*   **Generation Time:** Breakdown of LM phase vs. DiT phase [acestep/ui/gradio/events/results/generation_info.py:71-83]().
*   **Processing Time:** Costs for audio format conversion, quality scoring, and LRC detection [acestep/ui/gradio/events/results/generation_info.py:86-100]().

```mermaid
graph LR
    subgraph "Audio Playback Flow"
        GEN_FINISH["Generation Finished"]
        INFO_BUILD["_build_generation_info()"]
        UI_UPD["clear_audio_outputs_for_new_generation()"]
        
        subgraph "Browser Side (JS)"
            LS["localStorage<br/>'preferredVolume'"]
            SYNC["syncAllVolumeControlsToPreferred()"]
        end
    end
    
    GEN_FINISH --> INFO_BUILD
    GEN_FINISH --> UI_UPD
    UI_UPD --"playback_position=0"--> SYNC
    LS --> SYNC
```

**Sources:** [acestep/ui/gradio/interfaces/audio_player_preferences.py:9-27](), [acestep/ui/gradio/events/results/generation_info.py:25-102](), [acestep/ui/gradio/events/results/generation_info_test.py:66-95]()

## UI Defaults & Hardware Adaptation

The UI uses `compute_init_defaults` to tailor the interface to the user's environment [acestep/ui/gradio/interfaces/generation_defaults.py:10-22]().

| Feature | Logic | Source |
| :--- | :--- | :--- |
| **Max Duration** | Derived from `GPUConfig` based on whether LLM is initialized | [acestep/ui/gradio/interfaces/generation_defaults.py:33-37]() |
| **Batch Size** | Capped by `max_batch_size_with_lm` or `max_batch_size_without_lm` | [acestep/ui/gradio/interfaces/generation_defaults.py:38-48]() |
| **Offloading** | Defaults to `True` except on XPU (Intel) or specialized hardware | [acestep/ui/gradio/interfaces/generation_defaults.py:51-62]() |
| **Compilation** | Disabled by default on `darwin` (macOS) | [acestep/ui/gradio/interfaces/generation_defaults.py:65-67]() |
| **LM Backends** | Restricts available choices (vLLM, PT, MLX) based on `gpu_config.lm_backend_restriction` | [acestep/ui/gradio/interfaces/generation_defaults.py:69-77]() |

**Sources:** [acestep/ui/gradio/interfaces/generation_defaults.py:10-96](), [acestep/ui/gradio/gpu_config.py:6-30]()

---


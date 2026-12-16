<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Generation Interface · fetched 2026-11-19 -->

# Generation Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/gradio/events/generation/llm_action_params.py](acestep/ui/gradio/events/generation/llm_action_params.py)
- [acestep/ui/gradio/events/generation/llm_actions.py](acestep/ui/gradio/events/generation/llm_actions.py)
- [acestep/ui/gradio/events/generation/llm_analysis_actions.py](acestep/ui/gradio/events/generation/llm_analysis_actions.py)
- [acestep/ui/gradio/events/generation/llm_format_actions.py](acestep/ui/gradio/events/generation/llm_format_actions.py)
- [acestep/ui/gradio/events/generation/mode_ui.py](acestep/ui/gradio/events/generation/mode_ui.py)
- [acestep/ui/gradio/events/generation/mode_ui_helpers.py](acestep/ui/gradio/events/generation/mode_ui_helpers.py)
- [acestep/ui/gradio/events/generation/mode_ui_test.py](acestep/ui/gradio/events/generation/mode_ui_test.py)
- [acestep/ui/gradio/events/results/batch_management_background.py](acestep/ui/gradio/events/results/batch_management_background.py)
- [acestep/ui/gradio/events/results/batch_management_background_test.py](acestep/ui/gradio/events/results/batch_management_background_test.py)
- [acestep/ui/gradio/events/results/batch_management_helpers.py](acestep/ui/gradio/events/results/batch_management_helpers.py)
- [acestep/ui/gradio/events/results/batch_management_helpers_test.py](acestep/ui/gradio/events/results/batch_management_helpers_test.py)
- [acestep/ui/gradio/events/results/batch_management_test.py](acestep/ui/gradio/events/results/batch_management_test.py)
- [acestep/ui/gradio/events/results/batch_management_wrapper.py](acestep/ui/gradio/events/results/batch_management_wrapper.py)
- [acestep/ui/gradio/events/results/batch_queue.py](acestep/ui/gradio/events/results/batch_queue.py)
- [acestep/ui/gradio/events/results/generation_progress.py](acestep/ui/gradio/events/results/generation_progress.py)
- [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py](acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_run_wiring.py](acestep/ui/gradio/events/wiring/generation_run_wiring.py)
- [acestep/ui/gradio/events/wiring/results_display_wiring.py](acestep/ui/gradio/events/wiring/results_display_wiring.py)
- [acestep/ui/gradio/help_content.py](acestep/ui/gradio/help_content.py)
- [acestep/ui/gradio/help_content_i18n_test.py](acestep/ui/gradio/help_content_i18n_test.py)
- [acestep/ui/gradio/help_content_md_test.py](acestep/ui/gradio/help_content_md_test.py)
- [acestep/ui/gradio/help_content_misc_test.py](acestep/ui/gradio/help_content_misc_test.py)
- [acestep/ui/gradio/help_content_test.py](acestep/ui/gradio/help_content_test.py)
- [acestep/ui/gradio/help_content_test_helpers.py](acestep/ui/gradio/help_content_test_helpers.py)
- [acestep/ui/gradio/interfaces/generation_decomposition_contract_test.py](acestep/ui/gradio/interfaces/generation_decomposition_contract_test.py)
- [acestep/ui/gradio/interfaces/generation_defaults.py](acestep/ui/gradio/interfaces/generation_defaults.py)
- [acestep/ui/gradio/interfaces/generation_service_config_toggles.py](acestep/ui/gradio/interfaces/generation_service_config_toggles.py)
- [acestep/ui/gradio/interfaces/generation_tab_primary_controls.py](acestep/ui/gradio/interfaces/generation_tab_primary_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_runtime_controls.py](acestep/ui/gradio/interfaces/generation_tab_runtime_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_simple_controls.py](acestep/ui/gradio/interfaces/generation_tab_simple_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_source_controls.py](acestep/ui/gradio/interfaces/generation_tab_source_controls.py)

</details>



The Generation Interface is the primary user-facing tab in the Gradio UI where users configure and initiate music generation tasks. It provides multiple interface modes (Simple, Custom, Remix, Repaint, etc.), supports various task types, and exposes parameters defined in `GenerationParams` [[acestep/inference.py:38-173]()] and `GenerationConfig` [[acestep/inference.py:176-202]()].

---

## Generation Modes and Task Types

The interface dynamically adapts its layout based on the selected **Generation Mode**. While `Simple` and `Custom` represent interface styles, other modes like `Remix` or `Lego` map directly to specific underlying tasks via the `MODE_TO_TASK_TYPE` mapping [[acestep/constants.py:6]()] [[acestep/ui/gradio/events/generation/mode_ui.py:18]()].

### Interface & Task Mapping

| UI Mode | Task Type | Key Feature | Required Inputs |
|:---:|:---:|---|---|
| **Simple** | `text2music` | Natural language query; AI generates all metadata | `simple_query_input` [[acestep/ui/gradio/i18n/en.json:113]()] |
| **Custom** | `text2music` | Full manual control over captions, lyrics, and DiT parameters | `captions`, `lyrics` [[acestep/ui/gradio/i18n/en.json:119-126]()] |
| **Remix** | `cover` | Style transfer using reference audio | `reference_audio`, `captions` [[acestep/ui/gradio/i18n/en.json:106]()] |
| **Repaint** | `repaint` | Regenerate a specific time range of uploaded audio | `src_audio`, `repainting_start/end` [[acestep/ui/gradio/i18n/en.json:107]()] |
| **Extract** | `extract` | Isolate a single track (e.g., vocals, drums) | `src_audio`, `track_name` [[acestep/ui/gradio/i18n/en.json:108]()] |
| **Lego** | `lego` | Replace one track in existing audio | `src_audio`, `track_name`, `repainting_start/end` [[acestep/ui/gradio/i18n/en.json:109]()] |
| **Complete** | `complete` | Fill in missing tracks for an arrangement | `src_audio`, `track_classes` [[acestep/ui/gradio/i18n/en.json:110]()] |

**Sources:** [acestep/ui/gradio/events/generation/mode_ui.py:16-77](), [acestep/ui/gradio/i18n/en.json:102-110]()

---

## UI Visibility Orchestration

The function `compute_mode_ui_updates` manages the visibility and state of 51 UI components when a user switches modes [[acestep/ui/gradio/events/generation/mode_ui.py:16-187]()]. This function ensures that stale data (like audio codes from a previous Remix session) does not leak into a new Custom generation [[acestep/ui/gradio/events/generation/mode_ui_test.py:1-13]()].

### Logic Flow for Mode Switching

```mermaid
graph TB
    subgraph "Gradio_UI_Event"
        [generation_mode.change()]
    end
    
    subgraph "Orchestrator: mode_ui.py"
        ["compute_mode_ui_updates()"]
        ["mode_ui_helpers.py"]
    end
    
    subgraph "Component_Updates"
        [simple_mode_group] -- "Index 0"
        [custom_mode_group] -- "Index 1"
        [src_audio_row] -- "Index 6"
        [track_name] -- "Index 9"
        [think_checkbox] -- "Index 14"
        [text2music_audio_code_string] -- "Index 47"
    end
    
    [generation_mode.change()] --> ["compute_mode_ui_updates()"]
    ["compute_mode_ui_updates()"] --> ["mode_ui_helpers.py"]
    ["compute_mode_ui_updates()"] -->|"gr.update(visible=...)"| [simple_mode_group]
    ["compute_mode_ui_updates()"] -->|"gr.update(visible=...)"| [custom_mode_group]
    ["compute_mode_ui_updates()"] -->|"gr.update(visible=...)"| [src_audio_row]
    ["compute_mode_ui_updates()"] -->|"gr.update(visible=...)"| [track_name]
    ["compute_mode_ui_updates()"] -->|"gr.update(interactive=...)"| [think_checkbox]
    ["compute_mode_ui_updates()"] -->|"gr.update(value='')"| [text2music_audio_code_string]
```

**Sources:** [acestep/ui/gradio/events/generation/mode_ui.py:30-78](), [acestep/ui/gradio/events/generation/mode_ui_test.py:27-41]()

---

## Generation Parameters

The interface is divided into several logical sections for parameter input, primarily captured via `capture_current_params` [[acestep/ui/gradio/events/results/batch_queue.py:99-117]()].

### Required Inputs & Metadata
- **Captions & Lyrics:** Textual descriptions and song structure [[acestep/ui/gradio/i18n/en.json:119-126]()].
- **Music Properties:** BPM, Key/Scale, Time Signature, and Vocal Language. These feature "Auto" checkboxes that enable the LM to predict values if they are left blank [[acestep/ui/gradio/events/generation/mode_ui.py:108-120]()].
- **Audio Duration:** Length of generated audio in seconds. Clamped based on GPU VRAM limits and LM initialization state [[acestep/ui/gradio/events/results/generation_progress.py:93-100]()].

### DiT Diffusion Controls
Managed by `build_dit_controls`, these parameters dictate the synthesis process:
- **Inference Steps:** The `actual_inference_steps` are calculated based on provided custom timesteps [[acestep/ui/gradio/events/results/generation_progress.py:116-117]()].
- **Sampler Mode:** Selection between `euler` (standard) and `heun` (higher precision) [[acestep/ui/gradio/events/results/batch_management_background.py:91]()].
- **DCW (Dynamic Classifier Wrap):** Configurable mode (`double`), scaler, and wavelet type (`haar`) to control diffusion guidance [[acestep/ui/gradio/events/results/batch_management_helpers.py:129-133]()].

### LM Generation Parameters
Controls the reasoning phase (Think mode) [[acestep/ui/gradio/i18n/en.json:178-193]()]:
- **Temperature & Top-P/K:** Controls the randomness of the 5Hz semantic codes.
- **CoT Toggles:** `use_cot_metas`, `use_cot_caption`, and `use_cot_language` allow granular control over reasoning [[acestep/ui/gradio/events/results/generation_progress.py:109-114]()].

---

## Generation Workflow

The core logic for generation is handled by `generate_with_batch_management`, which wraps `generate_with_progress` to handle UI streaming and batch queue storage [[acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68]()].

### Data Flow: UI to Audio Results

```mermaid
sequenceDiagram
    participant UI as "Gradio Interface"
    participant BatchMgr as "generate_with_batch_management<br/>(batch_management_wrapper.py)"
    participant Progress as "generate_with_progress<br/>(generation_progress.py)"
    participant Music as "generate_music<br/>(inference.py)"
    participant BQueue as "Batch Queue<br/>(batch_queue.py)"
    
    UI->>BatchMgr: Click "Generate"
    BatchMgr->>Progress: Start Streaming Generator
    
    rect loop [Inference Pass]
        Progress->>Music: Call inference pipeline
        Music-->>Progress: Partial Tensors / Audio
        Progress-->>BatchMgr: Yield UI Updates (46 core outputs)
        BatchMgr-->>UI: Update Playback/Waveforms
    end
    
    BatchMgr->>BQueue: store_batch_in_queue()
    Note over BatchMgr, BQueue: Stores seeds, audio_paths, and params
    BatchMgr-->>UI: Final Batch Navigation Update
```

**Sources:** [acestep/ui/gradio/events/results/batch_management_wrapper.py:103-146](), [acestep/ui/gradio/events/results/generation_progress.py:39-75](), [acestep/ui/gradio/events/results/batch_queue.py:14-28]()

---

## Results Management & Batching

The interface supports background generation via **AutoGen**. When enabled, the system automatically triggers `generate_next_batch_background` after a foreground task completes [[acestep/ui/gradio/events/results/batch_management_background.py:20-43]()].

### Batch Queue Features
- **Navigation:** Users can move between generated batches using `prev_batch_btn` and `next_batch_btn` [[acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py:32-48]()].
- **Restore Parameters:** The `restore_params_btn` allows users to reload the exact settings used for a previous batch back into the input UI via `restore_batch_parameters` [[acestep/ui/gradio/events/wiring/results_display_wiring.py:98-139]()] [[acestep/ui/gradio/events/results/batch_queue.py:184-186]()].
- **Memory Management:** To prevent VRAM exhaustion, `store_batch_in_queue` offloads tensors to CPU and deletes tensors from batches older than the previous one [[acestep/ui/gradio/events/results/batch_queue.py:49-66]()].

### Result Actions
- **Audio Download:** A custom JavaScript handler `_DOWNLOAD_EXISTING_JS` manages downloading files from the batch list based on UUID keys [[acestep/ui/gradio/events/wiring/results_display_wiring.py:7-73]()].
- **LRC Sync:** Lyrics in LRC format can be synced to audio players via `update_audio_subtitles_from_lrc` [[acestep/ui/gradio/events/wiring/results_display_wiring.py:141-146]()].

**Sources:** [acestep/ui/gradio/events/results/batch_management_wrapper.py:153-180](), [acestep/ui/gradio/events/results/batch_queue.py:184-186](), [acestep/ui/gradio/events/wiring/generation_run_wiring.py:47-60]()

---


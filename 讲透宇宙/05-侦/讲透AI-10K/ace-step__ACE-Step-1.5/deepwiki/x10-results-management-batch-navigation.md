<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Results Management & Batch Navigation · fetched 2026-11-19 -->

# Results Management & Batch Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/conditioning_target_test.py](acestep/core/generation/handler/conditioning_target_test.py)
- [acestep/inference_repaint_cache_test.py](acestep/inference_repaint_cache_test.py)
- [acestep/ui/gradio/events/generation/mode_ui.py](acestep/ui/gradio/events/generation/mode_ui.py)
- [acestep/ui/gradio/events/generation/mode_ui_test.py](acestep/ui/gradio/events/generation/mode_ui_test.py)
- [acestep/ui/gradio/events/results/audio_playback_updates.py](acestep/ui/gradio/events/results/audio_playback_updates.py)
- [acestep/ui/gradio/events/results/audio_playback_updates_test.py](acestep/ui/gradio/events/results/audio_playback_updates_test.py)
- [acestep/ui/gradio/events/results/audio_transfer.py](acestep/ui/gradio/events/results/audio_transfer.py)
- [acestep/ui/gradio/events/results/audio_transfer_test.py](acestep/ui/gradio/events/results/audio_transfer_test.py)
- [acestep/ui/gradio/events/results/batch_management_background.py](acestep/ui/gradio/events/results/batch_management_background.py)
- [acestep/ui/gradio/events/results/batch_management_background_test.py](acestep/ui/gradio/events/results/batch_management_background_test.py)
- [acestep/ui/gradio/events/results/batch_management_helpers.py](acestep/ui/gradio/events/results/batch_management_helpers.py)
- [acestep/ui/gradio/events/results/batch_management_helpers_test.py](acestep/ui/gradio/events/results/batch_management_helpers_test.py)
- [acestep/ui/gradio/events/results/batch_management_test.py](acestep/ui/gradio/events/results/batch_management_test.py)
- [acestep/ui/gradio/events/results/batch_management_wrapper.py](acestep/ui/gradio/events/results/batch_management_wrapper.py)
- [acestep/ui/gradio/events/results/batch_navigation.py](acestep/ui/gradio/events/results/batch_navigation.py)
- [acestep/ui/gradio/events/results/batch_queue.py](acestep/ui/gradio/events/results/batch_queue.py)
- [acestep/ui/gradio/events/results/batch_queue_test.py](acestep/ui/gradio/events/results/batch_queue_test.py)
- [acestep/ui/gradio/events/results/generation_info.py](acestep/ui/gradio/events/results/generation_info.py)
- [acestep/ui/gradio/events/results/generation_info_test.py](acestep/ui/gradio/events/results/generation_info_test.py)
- [acestep/ui/gradio/events/results/generation_progress.py](acestep/ui/gradio/events/results/generation_progress.py)
- [acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py](acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py)
- [acestep/ui/gradio/events/results/lrc_utils.py](acestep/ui/gradio/events/results/lrc_utils.py)
- [acestep/ui/gradio/events/results/session_artifacts.py](acestep/ui/gradio/events/results/session_artifacts.py)
- [acestep/ui/gradio/events/results/session_artifacts_test.py](acestep/ui/gradio/events/results/session_artifacts_test.py)
- [acestep/ui/gradio/events/results/session_artifacts_usage_test.py](acestep/ui/gradio/events/results/session_artifacts_usage_test.py)
- [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py](acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_run_wiring.py](acestep/ui/gradio/events/wiring/generation_run_wiring.py)
- [acestep/ui/gradio/events/wiring/results_display_wiring.py](acestep/ui/gradio/events/wiring/results_display_wiring.py)
- [acestep/ui/gradio/interfaces/audio_player_preferences.py](acestep/ui/gradio/interfaces/audio_player_preferences.py)
- [acestep/ui/gradio/interfaces/audio_player_preferences_test.py](acestep/ui/gradio/interfaces/audio_player_preferences_test.py)
- [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py](acestep/ui/gradio/interfaces/generation_tab_generate_controls.py)

</details>



## Purpose & Scope

This page documents the results management system in the ACE-Step 1.5 Gradio UI. The system provides a sophisticated batch queue for navigating historical generations, restoring parameters from past results, and orchestrating background generation (AutoGen). It ensures that users can iteratively refine music by comparing variations and maintaining a persistent state of the creative session.

**Key Features:**
- **Batch Queue**: An in-memory store of all generation results, parameters, and metadata.
- **Navigation Controls**: UI elements for moving between historical batches with automatic interactive state management.
- **Parameter Restoration**: One-click restoration of all settings (captions, lyrics, BPM, etc.) from a historical batch back into the input UI.
- **AutoGen**: A background orchestration system that generates the next batch of audio while the user is reviewing the current one.
- **Memory Management**: Automatic offloading of large tensors to CPU and cleanup of old batch data to prevent VRAM/RAM exhaustion.
- **Session Artifacts**: Persistence of intermediate tensors (latents, hidden states) alongside audio files for post-generation tasks like scoring or LRC alignment.

---

## Batch Queue Architecture

The batch queue is the central state object for results management. It is implemented as a dictionary mapping integer indices to batch data objects.

### Core Data Flow

The following diagram illustrates how generation results flow into the queue and how the navigation system retrieves them to update the UI.

**Batch Result and Navigation Flow**
```mermaid
graph TB
    subgraph "Generation Process"
        WRAP["batch_management_wrapper.py<br/>generate_with_batch_management"]
        PROG["generation_progress.py<br/>generate_with_progress"]
        WRAP -- "calls" --> PROG
    end

    subgraph "Queue Management"
        BQ_CRUD["batch_queue.py<br/>store_batch_in_queue"]
        B_STATE[("batch_queue<br/>(Dict State)")]
    end

    subgraph "UI Interaction"
        NAV_WIRING["generation_batch_navigation_wiring.py"]
        RESTORE["batch_queue.py<br/>restore_batch_parameters"]
        UI_OUT["Gradio Results Components<br/>(Audio, Scores, LRC)"]
        UI_IN["Gradio Input Components<br/>(Captions, BPM, etc.)"]
    end

    PROG -- "yields result tuple" --> WRAP
    WRAP -- "processes & calls" --> BQ_CRUD
    BQ_CRUD -- "updates" --> B_STATE
    B_STATE -- "read by" --> NAV_WIRING
    B_STATE -- "read by" --> RESTORE
    NAV_WIRING -- "updates" --> UI_OUT
    RESTORE -- "updates" --> UI_IN
```
Sources: [acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68](), [acestep/ui/gradio/events/results/batch_queue.py:14-48](), [acestep/ui/gradio/events/results/batch_queue.py:184-186](), [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py:13-88]()

### Batch Data Structure
Each entry in the `batch_queue` dictionary contains the following schema:

| Key | Type | Description |
| :--- | :--- | :--- |
| `status` | `str` | Current status (e.g., `"completed"`, `"generating"`). |
| `audio_paths` | `List[str]` | Paths to the generated audio files on disk. |
| `generation_info` | `str` | Formatted Markdown string with timing and model info. |
| `seeds` | `Union[int, List[int]]` | The seed(s) used for the generation. |
| `codes` | `Union[str, List[str]]` | Audio codes (string for single, list for batch). |
| `scores` | `List[str]` | List of 8 score strings for the UI display. |
| `generation_params` | `Dict` | Snapshot of all input parameters used for this batch. |
| `extra_outputs` | `Dict[str, Tensor]` | Tensors used for LRC generation or post-processing. |
| `timestamp` | `str` | ISO format timestamp of the generation. |

Sources: [acestep/ui/gradio/events/results/batch_queue.py:68-81]()

---

## Batch Management & Memory Optimization

The `generate_with_batch_management` function wraps the core generation logic to handle UI state and resource cleanup.

### Resource Lifecycle
Because each generation can produce 4-8 GB of intermediate tensors (latents, hidden states), the system implements aggressive memory management:
1. **GPU Cache Clearing**: Calls `torch.cuda.empty_cache()` and `torch.mps.empty_cache()` before and after generation [acestep/ui/gradio/events/results/batch_management_wrapper.py:72-76]().
2. **Tensor Offloading**: When a new batch is stored, tensors from the previous batch are moved to CPU to free VRAM [acestep/ui/gradio/events/results/batch_queue.py:49-55]().
3. **Old Batch Cleanup**: Tensors from batches older than the previous one (index < current - 1) are deleted entirely to prevent RAM accumulation [acestep/ui/gradio/events/results/batch_queue.py:61-66]().

### Platform-Specific Streaming
The wrapper handles streaming updates differently based on the OS:
- **Non-Windows**: Yields partial results to provide real-time UI updates [acestep/ui/gradio/events/results/batch_management_wrapper.py:105-110]().
- **Windows**: Skips intermediate yields and only emits the final result to avoid Gradio event queue congestion issues [acestep/ui/gradio/events/results/batch_management_wrapper.py:105-105]().

Sources: [acestep/ui/gradio/events/results/batch_management_wrapper.py:71-115](), [acestep/ui/gradio/events/results/batch_queue.py:49-67]()

---

## AutoGen: Background Generation

AutoGen allows the system to generate the "next" variation of music while the user is still listening to the current batch.

**AutoGen Logic Space**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        USER["User enables 'AutoGen' Checkbox"]
        VIEW["User views Batch N"]
    end

    subgraph "Code Entity Space"
        WRAP["batch_management_wrapper.py<br/>generate_with_batch_management"]
        BG_GEN["batch_management_background.py<br/>generate_next_batch_background"]
        PARAMS["batch_queue.py<br/>capture_current_params"]
        PROG["generation_progress.py<br/>generate_with_progress"]
    end

    USER -- "triggers .then() chain" --> WRAP
    WRAP -- "calls capture" --> PARAMS
    PARAMS -- "passes dict to" --> BG_GEN
    VIEW -- "triggers if N is latest" --> BG_GEN
    BG_GEN -- "clears codes & forces random seed" --> PROG
    PROG -- "stores in" --> B_QUEUE[("batch_queue")]
```
Sources: [acestep/ui/gradio/events/results/batch_management_background.py:20-31](), [acestep/ui/gradio/events/results/batch_queue.py:99-122](), [acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68]()

### Key AutoGen Behaviors
- **Code Clearing**: When capturing parameters for background generation, the system clears the `text2music_audio_code_string` to ensure the next batch generates fresh content rather than repeating the same audio [acestep/ui/gradio/events/results/batch_queue.py:137]().
- **Random Seeding**: `random_seed_checkbox` is forced to `True` for background batches to maximize variety [acestep/ui/gradio/events/results/batch_queue.py:131]().
- **Interactive Updates**: Once the background batch is ready, the "Next" button in the UI is automatically enabled [acestep/ui/gradio/events/results/batch_management_background.py:42]().

Sources: [acestep/ui/gradio/events/results/batch_management_background.py:32-46](), [acestep/ui/gradio/events/results/batch_queue.py:99-181]()

---

## Session Artifacts Persistence

The system persists intermediate tensors as `.session.npz` files beside the generated audio JSON sidecars. This allows for features like post-generation scoring or LRC alignment even after the batch queue has been cleared from memory.

### Persistence Logic
- **Storage**: Tensors such as `pred_latents`, `encoder_hidden_states`, and `lyric_token_ids` are converted to NumPy and saved using `np.savez` [acestep/ui/gradio/events/results/session_artifacts.py:44-55]().
- **Linking**: The JSON sidecar for the audio file is updated with `session_artifact_file` and `session_artifact_kind` fields to reference the NPZ file [acestep/ui/gradio/events/results/session_artifacts.py:60-61]().
- **Restoration**: The `load_session_artifacts` function resolves these references to load CPU tensors for further processing [acestep/ui/gradio/events/results/session_artifacts.py:64-99]().

Sources: [acestep/ui/gradio/events/results/session_artifacts.py:16-99]()

---

## Batch Navigation UI Logic

Navigation between batches is handled by updating the `current_batch_index` and refreshing the UI components.

| Action | Function | Implementation Details |
| :--- | :--- | :--- |
| **Indicator Update** | `update_batch_indicator` | Returns localized text like "Batch 2 / 5" [acestep/ui/gradio/events/results/batch_queue.py:85-87](). |
| **Button State** | `update_navigation_buttons` | Disables "Previous" at index 0 and "Next" at the last index [acestep/ui/gradio/events/results/batch_queue.py:90-96](). |
| **Parameter Restore** | `restore_batch_parameters` | Maps the `generation_params` dict from the queue back to Gradio updates for input fields [acestep/ui/gradio/events/results/batch_queue.py:184-188](). |
| **Task Type Safety** | `resolve_no_fsq_task_type` | Ensures that "Remix" mode correctly switches between `cover` and `text2music` task types based on the `no_fsq` flag [acestep/ui/gradio/events/results/generation_task_type.py:32-32](). |

Sources: [acestep/ui/gradio/events/results/batch_queue.py:85-188](), [acestep/ui/gradio/events/results/generation_progress.py:122-122]()

---


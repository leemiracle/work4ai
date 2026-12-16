<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 7 Monitoring and Visualization · fetched 2026-11-19 -->

# Monitoring and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [kohya_gui/class_accelerate_launch.py](kohya_gui/class_accelerate_launch.py)
- [kohya_gui/class_command_executor.py](kohya_gui/class_command_executor.py)
- [kohya_gui/class_sample_images.py](kohya_gui/class_sample_images.py)
- [kohya_gui/class_tensorboard.py](kohya_gui/class_tensorboard.py)
- [kohya_gui/kontext_manual_caption_gui.py](kohya_gui/kontext_manual_caption_gui.py)
- [kohya_gui/manual_caption_gui.py](kohya_gui/manual_caption_gui.py)
- [local_train.py](local_train.py)
- [test/config/dataset.toml](test/config/dataset.toml)
- [test/config/dreambooth-AdamW8bit-toml.json](test/config/dreambooth-AdamW8bit-toml.json)
- [tests/test_command_executor.py](tests/test_command_executor.py)
- [tests/test_tensorboard_visibility.py](tests/test_tensorboard_visibility.py)
- [tools/extract_loha.ps1](tools/extract_loha.ps1)

</details>



This document covers the monitoring and visualization capabilities of the kohya_ss system. The system provides comprehensive monitoring tools for training processes, including TensorBoard integration for metrics visualization, command execution management with subprocess tracking, and automated sample image generation.

## TensorBoard Integration

The kohya_ss system provides integrated TensorBoard support through the `TensorboardManager` class, which handles the lifecycle management of TensorBoard processes.

### TensorBoard Manager Architecture

```mermaid
graph TB
    subgraph "TensorBoard Management"
        TBManager["TensorboardManager"]
        TBProcess["tensorboard_proc (subprocess.Popen)"]
        TBThread["thread (Thread)"]
        StopEvent["stop_event (Event)"]
    end
    
    subgraph "GUI Interface"
        StartBtn["button_start_tensorboard"]
        StopBtn["button_stop_tensorboard"]
        OpenBtn["button_open_tensorboard"]
    end
    
    subgraph "Configuration"
        TBPort["tensorboard_port (DEFAULT: 6006)"]
        TBHost["tensorboard_host (DEFAULT: 0.0.0.0)"]
        LogDir["logging_dir"]
    end
    
    subgraph "External Process"
        TBServer["TensorBoard Server (localhost:6006)"]
        Browser["Web Browser"]
    end
    
    TBManager --> TBProcess
    TBManager --> TBThread
    TBManager --> StopEvent
    
    StartBtn --> TBManager
    StopBtn --> TBManager
    OpenBtn --> Browser
    
    TBPort --> TBManager
    TBHost --> TBManager
    LogDir --> TBManager
    
    TBProcess --> TBServer
    TBThread --> Browser
    TBServer --> Browser
```

The `TensorboardManager` class [kohya_gui/class_tensorboard.py:27]() handles the visibility of the TensorBoard UI based on system support. It checks for `tensorboard` in the PATH and AVX instruction support via `check_avx_support()` [kohya_gui/class_tensorboard.py:9-19]().

**Sources:** [kohya_gui/class_tensorboard.py:9-46](), [tests/test_tensorboard_visibility.py:9-32]()

### TensorBoard Lifecycle Management

The system manages TensorBoard processes through the following methods:

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `start_tensorboard()` | Launches process | Terminates existing processes first, validates `logging_dir`, and uses `subprocess.Popen` with `setup_environment()` [kohya_gui/class_tensorboard.py:58-100](). |
| `stop_tensorboard()` | Cleans up | Terminates the subprocess and joins the browser-opening thread [kohya_gui/class_tensorboard.py:102-118](). |
| `open_tensorboard_url()`| Browser Launch | Constructs the URL using `tensorboard_host` and `tensorboard_port` [kohya_gui/class_tensorboard.py:53-56](). |

The manager supports a `headless` mode [kohya_gui/class_tensorboard.py:31](). In non-headless mode, it spawns a background `Thread` to automatically open the browser after a configurable `wait_time` [kohya_gui/class_tensorboard.py:92-98]().

**Sources:** [kohya_gui/class_tensorboard.py:53-118]()

## Command Execution Monitoring

The `CommandExecutor` class [kohya_gui/class_command_executor.py:96]() manages the execution of training scripts (e.g., `train_network.py`) and provides real-time feedback and termination controls.

### Process Management and Log Teeing

```mermaid
graph TB
    subgraph "CommandExecutor Entity Space"
        Executor["CommandExecutor"]
        Popen["subprocess.Popen"]
        TeeThread["_tee_thread (Thread)"]
        RingBuffer["_output_lines (Deque)"]
    end

    subgraph "Function Logic"
        Exec["execute_command()"]
        Drain["drain_stream_to_buffer()"]
        Kill["kill_command()"]
        Wait["wait_for_training_to_end()"]
    end

    Executor --> Exec
    Exec --> Popen
    Exec --> TeeThread
    TeeThread --> Drain
    Drain --> RingBuffer
    Kill --> Executor
    Wait --> Executor
```

The `CommandExecutor` uses a "tee" mechanism to capture the last 40 lines of training logs while still streaming them to the standard output [kohya_gui/class_command_executor.py:108-111](). This is implemented via `drain_stream_to_buffer` [kohya_gui/class_command_executor.py:40-68](), which reads from the subprocess `stdout` and appends to a `collections.deque`.

**Sources:** [kohya_gui/class_command_executor.py:40-68](), [kohya_gui/class_command_executor.py:108-167]()

### Failure Summarization

When a training process ends, `summarize_training_end()` [kohya_gui/class_command_executor.py:70-93]() determines the final status:
*   **User Stop:** If `_stopped_by_user` is true, it reports a "cancelled" status even if the exit code is non-zero [kohya_gui/class_command_executor.py:81-82]().
*   **Success:** Exit code 0 is reported as successful [kohya_gui/class_command_executor.py:87-88]().
*   **Failure:** Non-zero exit codes trigger an error message that includes the last log lines from the ring buffer to provide immediate context (e.g., OOM errors) [kohya_gui/class_command_executor.py:90-92]().

**Sources:** [kohya_gui/class_command_executor.py:70-93](), [tests/test_command_executor.py:58-93]()

## Sample Image Generation

The `SampleImages` class [kohya_gui/class_sample_images.py:107]() provides a Gradio interface for configuring sample generation during the training loop.

### Configuration Parameters
The training scripts (via `sd-scripts`) interpret specific flags configured in this tab:
*   `sample_every_n_steps`: Triggers generation every X steps [kohya_gui/class_sample_images.py:128]().
*   `sample_every_n_epochs`: Triggers generation every X epochs [kohya_gui/class_sample_images.py:134]().
*   `sample_sampler`: Selection of samplers such as `euler_a`, `ddim`, or `dpmsolver++` [kohya_gui/class_sample_images.py:140-162]().
*   `sample_prompts`: A multi-line textbox where each line represents a prompt. It supports flags like `--w` (width), `--h` (height), `--d` (seed), and `--n` (negative prompt) [kohya_gui/class_sample_images.py:164-171]().

### Prompt File Lifecycle
The function `create_prompt_file()` [kohya_gui/class_sample_images.py:20-39]() is responsible for saving these prompts into a `prompt.txt` file located in the `sample` subdirectory of the training output directory. This file is then passed to the training script via the `--sample_prompts` argument.

**Sources:** [kohya_gui/class_sample_images.py:20-39](), [kohya_gui/class_sample_images.py:123-172]()

## Accelerate Launch Configuration

The `AccelerateLaunch` class [kohya_gui/class_accelerate_launch.py:12]() manages the resource selection and hardware configuration for launching training via Hugging Face's `accelerate` library.

### Resource Selection
The interface allows users to monitor and configure:
*   **Mixed Precision:** Options for `fp16`, `bf16`, or `fp8` [kohya_gui/class_accelerate_launch.py:21-26]().
*   **Compute Resources:** `num_processes`, `num_machines`, and `num_cpu_threads_per_process` [kohya_gui/class_accelerate_launch.py:27-52]().
*   **Dynamo Optimization:** Integration with PyTorch 2.0 Dynamo backends (e.g., `inductor`, `tensorrt`) and modes (`reduce-overhead`, `max-autotune`) [kohya_gui/class_accelerate_launch.py:54-97]().

### Hardware and Multi-GPU Monitoring
For multi-GPU setups, the class provides:
*   `multi_gpu` checkbox to enable distributed training [kohya_gui/class_accelerate_launch.py:101-105]().
*   `gpu_ids` textbox for specific device targeting, including a `validate_gpu_ids` blur event to ensure valid integer IDs between 0 and 128 [kohya_gui/class_accelerate_launch.py:108-130]().
*   `main_process_port` for inter-process communication [kohya_gui/class_accelerate_launch.py:132-140]().

**Sources:** [kohya_gui/class_accelerate_launch.py:19-150]()

## Manual Captioning Visualization

While primarily a utility, the manual captioning interfaces (`ManualCaptionGui` and `KontextManualCaptionGui`) provide visualization of the dataset during the preparation phase.

*   **Pagination:** Images are displayed in batches (default `IMAGES_TO_SHOW = 5`) with pagination controls [kohya_gui/manual_caption_gui.py:13](), [kohya_gui/manual_caption_gui.py:61-62]().
*   **Tag Visualization:** `_get_tag_checkbox_updates` [kohya_gui/manual_caption_gui.py:39-49]() dynamically generates checkboxes for "Quick Tags," allowing users to see which tags are currently present in an image's caption file.
*   **Paired Visualization:** `KontextManualCaptionGui` [kohya_gui/kontext_manual_caption_gui.py:1]() visualizes "control" vs "target" image pairs, useful for ControlNet-style training datasets.

**Sources:** [kohya_gui/manual_caption_gui.py:13-62](), [kohya_gui/kontext_manual_caption_gui.py:14-81]()

---


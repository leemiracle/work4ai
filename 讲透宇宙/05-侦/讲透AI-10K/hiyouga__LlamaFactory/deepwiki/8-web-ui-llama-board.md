<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 8 Web UI (LLaMA Board) · fetched 2026-11-19 -->

# Web UI (LLaMA Board)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/interface.py](src/llamafactory/webui/interface.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)
- [src/webui.py](src/webui.py)

</details>



## Purpose and Scope

The Web UI (LLaMA Board) provides a Gradio-based graphical interface for training, evaluating, chatting with, and exporting LLM models. It wraps the CLI functionality in an accessible browser interface, allowing users to configure training jobs, monitor progress, test models interactively, and export trained adapters without writing command-line arguments.

This page covers the Web UI architecture, component management, training orchestration, and chat interface. For detailed information on specific modules, see the following child pages:

*   [Web UI Architecture](#8.1) — Deep dive into the Engine, Manager, and subprocess lifecycle.
*   [Training via Web UI](#8.2) — Configuration, monitoring, and DeepSpeed integration.
*   [Chat and Evaluation via Web UI](#8.3) — Model testing, performance metrics, and export workflows.

---

## Architecture Overview

### System Components

The Web UI consists of four primary classes that coordinate to provide full functionality. The `Engine` [src/llamafactory/webui/engine.py:28-47]() acts as the central hub, initializing the `Manager` for component registry, the `Runner` for training execution, and the `WebChatModel` for inference.

**High-Level Web UI Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["llamafactory-cli webui"]
        App["create_ui / create_web_demo"]
    end
    
    subgraph "Core Classes"
        Engine["Engine<br/>webui/engine.py"]
        Manager["Manager<br/>webui/manager.py"]
        Runner["Runner<br/>webui/runner.py"]
        Chatter["WebChatModel<br/>webui/chatter.py"]
    end
    
    subgraph "UI Components"
        Top["Top Panel<br/>components/top.py"]
        Train["Train Tab<br/>components/train.py"]
        Eval["Eval Tab<br/>components/eval.py"]
        Chat["Chat Tab<br/>components/infer.py"]
        Export["Export Tab<br/>components/export.py"]
    end
    
    subgraph "State Management"
        Registry["Component Registry<br/>_id_to_elem<br/>_elem_to_id"]
        Config["YAML Config<br/>llamaboard_config<br/>user_config.yaml"]
    end
    
    subgraph "External Processes"
        Subprocess["llamafactory-cli train<br/>Subprocess"]
        Logs["trainer_log.jsonl<br/>trainer_state.json"]
    end
    
    CLI --> App
    App --> Engine
    
    Engine --> Manager
    Engine --> Runner
    Engine --> Chatter
    
    Manager --> Registry
    Manager --> Top
    Manager --> Train
    Manager --> Eval
    Manager --> Chat
    Manager --> Export
    
    Runner --> Config
    Runner --> Subprocess
    Subprocess --> Logs
    Runner --> Logs
    
    Chatter --> Chat
    
    style Engine fill:#fff
    style Manager fill:#fff
    style Runner fill:#fff
    style Chatter fill:#fff
```

**Sources:** [src/llamafactory/webui/engine.py:28-47](), [src/llamafactory/webui/manager.py:23-44](), [src/llamafactory/webui/runner.py:54-68](), [src/llamafactory/webui/interface.py:38-70]()

| Class | File | Purpose |
|-------|------|---------|
| `Engine` | [src/llamafactory/webui/engine.py:28-84]() | Central controller coordinating initialization, language changes, and component resume state. |
| `Manager` | [src/llamafactory/webui/manager.py:23-71]() | Component registry maintaining bidirectional mappings between element IDs (e.g., `"top.model_name"`) and Gradio components. |
| `Runner` | [src/llamafactory/webui/runner.py:54-506]() | Training orchestrator that validates arguments, spawns `llamafactory-cli` subprocesses, and monitors progress. |
| `WebChatModel` | [src/llamafactory/webui/chatter.py:80-247]() | Inference manager providing a streaming chat interface for both standard and multimodal models. |

For more technical details on the interaction between these classes, see [Web UI Architecture](#8.1).

---

## Component Management System

The `Manager` class [src/llamafactory/webui/manager.py:23-71]() maintains a centralized registry of all Gradio components. This allows the system to access UI elements by hierarchical string IDs rather than direct object references.

**Component ID Structure**

```mermaid
graph LR
    subgraph "Component Hierarchy"
        Top["top.*<br/>lang, model_name,<br/>model_path, template,<br/>finetuning_type"]
        Train["train.*<br/>dataset, learning_rate,<br/>batch_size, output_dir"]
        Eval["eval.*<br/>dataset, output_dir,<br/>predict"]
        Infer["infer.*<br/>chatbot, messages,<br/>system, tools"]
        Export["export.*<br/>export_dir,<br/>export_quantization_bit"]
    end
    
    Manager[Manager Registry]
    
    Manager --> Top
    Manager --> Train
    Manager --> Eval
    Manager --> Infer
    Manager --> Export
    
    style Manager fill:#fff
```

**Sources:** [src/llamafactory/webui/manager.py:23-71](), [src/llamafactory/webui/components/top.py:33-82](), [src/llamafactory/webui/components/train.py:37-171]()

Key methods include `add_elems` for registration [src/llamafactory/webui/manager.py:26-36]() and `get_elem_by_id` for retrieval [src/llamafactory/webui/manager.py:46-49](). This structure is essential for the `Runner` to collect data from across different tabs when preparing a training command.

---

## Training Workflow

The `Runner` class manages the complete training lifecycle, from validation to subprocess monitoring.

**Training Execution Flow**

```mermaid
flowchart TD
    Start[User clicks Start button] --> Validate["_initialize<br/>Validate config"]
    
    Validate -->|Error| ShowError["Display error via gr.Warning"]
    Validate -->|Valid| Parse["_parse_train_args<br/>Build args dict"]
    
    Parse --> SaveConfig["save_cmd<br/>Save training_args.yaml"]
    SaveConfig --> SetEnv["Set environment<br/>LLAMABOARD_ENABLED=1"]
    
    SetEnv --> Spawn["Popen llamafactory-cli train"]
    
    Spawn --> Monitor["monitor loop<br/>Read trainer_log.jsonl<br/>Read trainer_state.json"]
    
    Monitor --> CheckAbort{"aborted?"}
    CheckAbort -->|Yes| Kill["abort_process<br/>SIGABRT to process tree"]
    CheckAbort -->|No| CheckDone{"returncode?"}
    
    CheckDone -->|Still running| Update["Update UI<br/>loss_viewer, progress_bar"]
    Update --> Monitor
    
    CheckDone -->|Success| LoadResults["Load all_results.json"]
    
    LoadResults --> Finalize
    Kill --> Finalize
    
    Finalize["_finalize<br/>torch_gc, reset state"]
    
    style Validate fill:#fff
    style Parse fill:#fff
    style Monitor fill:#fff
    style Finalize fill:#fff
```

**Sources:** [src/llamafactory/webui/runner.py:357-461](), [src/llamafactory/webui/common.py:202-210]()

Training is executed as a separate process via `subprocess.Popen` [src/llamafactory/webui/runner.py:376-379](), which ensures that training failures do not crash the Web UI. For a guide on configuring specific training stages like SFT or PPO through the UI, see [Training via Web UI](#8.2).

---

## Chat and Export Interface

The interface provides dedicated tabs for interacting with models and exporting them for deployment.

*   **Chat:** Managed by `WebChatModel` [src/llamafactory/webui/chatter.py:80-247](), supporting streaming responses, tool use [src/llamafactory/webui/chatter.py:231-239](), and a specialized "thinking" mode for reasoning models [src/llamafactory/webui/chatter.py:215]().
*   **Evaluation:** Allows users to run automated evaluation tasks on datasets and view scores.
*   **Export:** Provides options to merge LoRA adapters into the base model and apply quantization (e.g., 4-bit or 8-bit) before saving to disk.

For details on these features, see [Chat and Evaluation via Web UI](#8.3).

---

## Internationalization and Config

The Web UI supports multiple languages (English, Russian, Chinese, Korean, Japanese) via a centralized `LOCALES` dictionary [src/llamafactory/webui/locales.py:15-32](). Language changes are handled dynamically by the `Engine` [src/llamafactory/webui/engine.py:77-83]().

User preferences and model paths are persisted in a YAML configuration file (`user_config.yaml`) [src/llamafactory/webui/common.py:74-101](), ensuring the UI restores its previous state upon restart [src/llamafactory/webui/interface.py:66]().

---

## Summary Table: Key Modules

| Component | File | Description |
|-----------|------|-------------|
| `create_top` | [src/llamafactory/webui/components/top.py:33-82]() | Shared model selection, hub switching, and booster configuration. |
| `create_train_tab` | [src/llamafactory/webui/components/train.py:37-171]() | Training configuration including datasets, hyperparameters, and optimizers. |
| `create_ui` | [src/llamafactory/webui/interface.py:38-70]() | Main entry point for assembling the Gradio layout and tabs. |
| `run_web_ui` | [src/llamafactory/webui/interface.py:91-97]() | Launcher function configuring the Gradio server (host, port, share). |

**Sources:** [src/llamafactory/webui/components/top.py](), [src/llamafactory/webui/components/train.py](), [src/llamafactory/webui/interface.py](), [src/llamafactory/webui/locales.py]()

---


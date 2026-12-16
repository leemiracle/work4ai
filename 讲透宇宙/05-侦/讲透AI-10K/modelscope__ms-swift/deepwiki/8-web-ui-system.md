<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 8 Web UI System · fetched 2026-11-19 -->

# Web UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/ui/app.py](swift/ui/app.py)
- [swift/ui/base.py](swift/ui/base.py)
- [swift/ui/llm_eval/llm_eval.py](swift/ui/llm_eval/llm_eval.py)
- [swift/ui/llm_export/llm_export.py](swift/ui/llm_export/llm_export.py)
- [swift/ui/llm_grpo/external_rollout.py](swift/ui/llm_grpo/external_rollout.py)
- [swift/ui/llm_grpo/external_runtime.py](swift/ui/llm_grpo/external_runtime.py)
- [swift/ui/llm_infer/llm_infer.py](swift/ui/llm_infer/llm_infer.py)
- [swift/ui/llm_infer/model.py](swift/ui/llm_infer/model.py)
- [swift/ui/llm_infer/runtime.py](swift/ui/llm_infer/runtime.py)
- [swift/ui/llm_sample/llm_sample.py](swift/ui/llm_sample/llm_sample.py)
- [swift/ui/llm_train/dataset.py](swift/ui/llm_train/dataset.py)
- [swift/ui/llm_train/llm_train.py](swift/ui/llm_train/llm_train.py)
- [swift/ui/llm_train/lora.py](swift/ui/llm_train/lora.py)
- [swift/ui/llm_train/model.py](swift/ui/llm_train/model.py)
- [swift/ui/llm_train/runtime.py](swift/ui/llm_train/runtime.py)

</details>



## Purpose and Scope

The Web UI System provides a Gradio-based graphical interface for all `ms-swift` operations including training, inference, deployment, evaluation, and export [swift/ui/app.py:15-21](). It offers zero-code access to framework capabilities through an interactive browser application (`SwiftWebUI`) [swift/ui/app.py:59-64](). The system acts as a translation layer converting user interface configurations into underlying CLI commands executed in background subprocesses [swift/ui/llm_train/llm_train.py:31](), complete with process supervision, log inspection, and metric visualization [swift/ui/llm_train/runtime.py:26-254]().

This is a PARENT page. For comprehensive technical details on the underlying component architecture, see [UI Framework and Components](#8.1). For runtime execution mechanics, process tracking, and rollout management, see [UI Task Execution and Runtime](#8.2).

**Sources:** [swift/ui/app.py:15-64](), [swift/ui/llm_train/llm_train.py:31](), [swift/ui/llm_train/runtime.py:26-254]()

---

## Architecture and Application Entry

The entry point for the graphical interface is the `swift web-ui` command, which invokes `webui_main()` and initializes the `SwiftWebUI` pipeline class [swift/ui/app.py:59-132](). `SwiftWebUI` constructs a main `gr.Blocks` application containing distinct tab modules for each major workflow: training, RLHF, GRPO, inference, export, evaluation, and sampling [swift/ui/app.py:81-96]().

```mermaid
graph TB
    CLI["swift web-ui"] --> Main["webui_main()"]
    Main --> App["SwiftWebUI (SwiftPipeline)"]
    App --> Blocks["gr.Blocks Application"]
    
    subgraph "Workspace Tabs"
        Train["LLMTrain"]
        RLHF["LLMRLHF"]
        GRPO["LLMGRPO"]
        Infer["LLMInfer"]
        Export["LLMExport"]
        Eval["LLMEval"]
        Sample["LLMSample"]
    end
    
    Blocks --> Train
    Blocks --> RLHF
    Blocks --> GRPO
    Blocks --> Infer
    Blocks --> Export
    Blocks --> Eval
    Blocks --> Sample
```

**Sources:** [swift/ui/app.py:59-132]()

---

## 8.1 UI Framework and Components

The UI framework is built around the `BaseUI` abstraction [swift/ui/base.py:94](). Individual tabs compose functionality using the `sub_ui` pattern, combining modular sub-components such as model selection, dataset configuration, hyperparameter tuning, and quantization settings [swift/ui/llm_train/llm_train.py:36-52](). Elements are dynamically instantiated from underlying argument dataclasses (e.g., `RLHFArguments`, `DeployArguments`, `ExportArguments`) and enriched with multi-language localization (`locale_dict`) via decorators [swift/ui/base.py:33-78](), [swift/ui/app.py:101-127]().

For deep technical details on `BaseUI`, dynamic element bindings, localization, sub-UI hierarchies, and parameter panels (model, dataset, lora, hyper, advanced, quantization, save), see [UI Framework and Components](#8.1).

**Sources:** [swift/ui/base.py:33-102](), [swift/ui/llm_train/llm_train.py:36-52](), [swift/ui/app.py:101-127]()

---

## 8.2 UI Task Execution and Runtime

The runtime subsystem handles the bridge between UI actions and system processes [swift/ui/llm_train/runtime.py:26](), [swift/ui/llm_infer/runtime.py:20](). When a user triggers an operation (such as training or deployment), the UI compiles the parameters into a command list, launches it via background process routines, and tracks its process ID (PID) [swift/ui/llm_infer/llm_infer.py:158-160](), [swift/ui/llm_export/llm_export.py:141-153](). The `Runtime` modules provide task discovery (`refresh_tasks`), process termination (`kill_task`), real-time log polling (`update_log`), and TensorBoard metrics plotting [swift/ui/llm_train/runtime.py:26-254](), [swift/ui/llm_infer/runtime.py:20-93](). Specialized tabs like GRPO and RLHF also integrate external rollout management and reward server interactions.

For detailed documentation on background task launching, runtime monitoring routines, TensorBoard plotting integration, and GRPO/RLHF rollout management, see [UI Task Execution and Runtime](#8.2).

**Sources:** [swift/ui/llm_train/runtime.py:26-254](), [swift/ui/llm_infer/runtime.py:20-93](), [swift/ui/llm_infer/llm_infer.py:158-160]()

---


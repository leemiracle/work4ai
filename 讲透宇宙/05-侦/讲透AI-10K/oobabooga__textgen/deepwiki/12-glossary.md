<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/03 - Parameters Tab.md](docs/03 - Parameters Tab.md)
- [docs/05 - Training Tab.md](docs/05 - Training Tab.md)
- [extensions/gallery/script.py](extensions/gallery/script.py)
- [extensions/sd_api_pictures/README.MD](extensions/sd_api_pictures/README.MD)
- [extensions/sd_api_pictures/script.py](extensions/sd_api_pictures/script.py)
- [extensions/send_pictures/script.py](extensions/send_pictures/script.py)
- [extensions/silero_tts/script.py](extensions/silero_tts/script.py)
- [modules/LoRA.py](modules/LoRA.py)
- [modules/api/completions.py](modules/api/completions.py)
- [modules/api/images.py](modules/api/images.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/chat.py](modules/chat.py)
- [modules/evaluate.py](modules/evaluate.py)
- [modules/exllamav3.py](modules/exllamav3.py)
- [modules/exllamav3_hf.py](modules/exllamav3_hf.py)
- [modules/extensions.py](modules/extensions.py)
- [modules/html_generator.py](modules/html_generator.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/paths.py](modules/paths.py)
- [modules/presets.py](modules/presets.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/sampler_hijack.py](modules/sampler_hijack.py)
- [modules/shared.py](modules/shared.py)
- [modules/text_generation.py](modules/text_generation.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/tool_use.py](modules/tool_use.py)
- [modules/training.py](modules/training.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_chat.py](modules/ui_chat.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)
- [modules/ui_parameters.py](modules/ui_parameters.py)
- [modules/web_search.py](modules/web_search.py)
- [one_click.py](one_click.py)
- [requirements/full/requirements.txt](requirements/full/requirements.txt)
- [requirements/full/requirements_apple_intel.txt](requirements/full/requirements_apple_intel.txt)
- [requirements/full/requirements_apple_silicon.txt](requirements/full/requirements_apple_silicon.txt)
- [server.py](server.py)
- [user_data/tools/calculate.py](user_data/tools/calculate.py)
- [user_data/tools/fetch_webpage.py](user_data/tools/fetch_webpage.py)
- [user_data/tools/get_datetime.py](user_data/tools/get_datetime.py)
- [user_data/tools/roll_dice.py](user_data/tools/roll_dice.py)
- [user_data/tools/web_search.py](user_data/tools/web_search.py)
- [user_data/training/datasets/example_messages.json](user_data/training/datasets/example_messages.json)
- [user_data/training/datasets/example_sharegpt.json](user_data/training/datasets/example_sharegpt.json)
- [user_data/training/datasets/example_text.json](user_data/training/datasets/example_text.json)
- [user_data/training/datasets/put-trainer-datasets-here.txt](user_data/training/datasets/put-trainer-datasets-here.txt)

</details>



This glossary defines codebase-specific terminology, architectural concepts, and domain-specific abbreviations used throughout the `text-generation-webui` project.

## Core System Concepts

### user_data
The directory where all persistent user assets and configurations are stored. By default, this is auto-detected or specified via the `--user-data-dir` flag [modules/shared.py:49-49](). It contains subdirectories for `models`, `characters`, `loras`, `extensions`, and `tools` [modules/shared.py:53-57]().

### shared
A singleton module (`modules/shared.py`) that acts as the global state container for the entire application. It holds references to the currently loaded `model`, `tokenizer`, `image_model`, and various generation locks and UI state objects [modules/shared.py:19-41]().

### Model Loader
An abstraction layer that determines which backend is used to load and run a model. The UI supports several loaders including `Transformers`, `llama.cpp`, `ExLlamav3`, and `TensorRT-LLM` [modules/models.py:28-34]().

### Generation Lock
A `threading.Lock` instance stored in `shared.generation_lock` [modules/shared.py:36-36](). It ensures that for non-parallel backends (like standard Transformers), only one generation request is processed at a time to prevent VRAM over-allocation [modules/text_generation.py:29-30]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BOS/EOS** | Beginning of String and End of String tokens. Used to signal the start and end of a sequence to the model. | [modules/shared.py:26-27]() |
| **Dirty Model** | A model state where a LoRA has been applied or training has occurred, requiring a reload to return to the base state. | [modules/shared.py:24-24]() |
| **Extension Hook** | Specific function names (e.g., `custom_generate_reply`, `input`, `output`) that extensions can implement to intercept data flow. | [modules/text_generation.py:49-49]() |
| **GGUF** | The file format used by `llama.cpp`. The UI automatically scans for these in model directories. | [modules/models.py:91-96]() |
| **LlamaServer** | A subprocess wrapper that manages the `llama.cpp` server backend, handling its lifecycle and HTTP communication. | [modules/models.py:84-100]() |
| **Stopping Strings** | Custom sequences of text that, when generated by the model, trigger an immediate halt to the generation process. | [modules/text_generation.py:72-78]() |

---

## Data Flow: From UI to Inference

The following diagram illustrates how a user request moves from the Gradio interface through the generation pipeline into the specific model backends.

### Request Routing Architecture
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["shared.gradio['textbox']"] -- "User Input" --> B["ui_chat.py"]
    end

    subgraph "Code Entity Space (Backend)"
        B -- "calls" --> C["modules/text_generation.py:generate_reply()"]
        C -- "Check Idle" --> D["load_model_if_idle_unloaded()"]
        C -- "Extension Hook" --> E["apply_extensions('custom_generate_reply')"]
        
        E -- "Default Flow" --> F["_generate_reply()"]
        
        F -- "Transformers Backend" --> G["generate_reply_HF()"]
        F -- "Custom Backends" --> H["generate_reply_custom()"]
        
        G -- "Inference" --> I["shared.model.generate()"]
        H -- "Inference" --> J["LlamaServer / Exllamav3"]
    end
    
    I -- "Tokens" --> K["decode()"]
    J -- "Tokens" --> K
    K -- "Markdown/HTML" --> L["modules/html_generator.py"]
    L -- "Final Render" --> M["shared.gradio['html_display']"]
```
**Sources:** [modules/text_generation.py:19-60](), [modules/ui_chat.py:52-58](), [modules/html_generator.py:187-191]()

---

## Model Lifecycle Management

The system manages models through a set of loading and unloading functions that interact with the `shared` state.

### Model Loading Flow
```mermaid
sequenceDiagram
    participant UI as ui_model_menu.py
    participant M as modules/models.py
    participant S as modules/shared.py
    participant L as modules/loaders.py

    UI->>M: load_model(model_name, loader)
    M->>M: get_model_metadata(model_name)
    M->>S: update shared.model_name
    M->>L: Invoke specific loader (e.g., transformers_loader)
    L-->>M: Return (model, tokenizer)
    M->>S: Set shared.model, shared.tokenizer
    M->>S: Update shared.settings (truncation_length, etc.)
    M-->>UI: Load Complete
```
**Sources:** [modules/models.py:22-80](), [modules/ui_model_menu.py:33-36](), [modules/shared.py:19-21]()

---

## Specialized Components

### Jinja2 Templates
The UI uses `jinja2` for prompt formatting, specifically for chat characters and instruction templates. The environment is sandboxed for security [modules/chat.py:76-80](). It includes custom filters like `tojson` and globals like `strftime_now` [modules/chat.py:83-88]().

### Thinking Blocks
A mechanism for extracting and displaying reasoning or "chain-of-thought" content (often wrapped in `<think>` tags). The system uses `extract_reasoning` to separate this from the final answer and renders it in an accordion UI element [modules/html_generator.py:119-122](), [modules/html_generator.py:153-176]().

### Tool Calling
A framework allowing models to invoke Python functions (tools). Tools are defined as `.py` files in `user_data/tools/` [modules/ui_chat.py:95-96](). The `tool_use` module manages the detection and execution of these calls during the generation loop.

### One-Click Installer
The `one_click.py` script and associated `start_` scripts manage a portable Conda environment. It tracks installation state in `.installer_state.json` [one_click.py:21-21]() and determines hardware-specific requirements (NVIDIA, AMD, Apple, Intel) to install the correct PyTorch and backend binaries [one_click.py:80-108]().

**Sources:** [modules/chat.py:76-107](), [modules/html_generator.py:153-176](), [one_click.py:13-25](), [modules/shared.py:48-60]()
<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 7 Extensions System · fetched 2026-11-19 -->

# Extensions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01 - Chat Tab.md](docs/01 - Chat Tab.md)
- [docs/02 - Default and Notebook Tabs.md](docs/02 - Default and Notebook Tabs.md)
- [docs/06 - Session Tab.md](docs/06 - Session Tab.md)
- [docs/07 - Extensions.md](docs/07 - Extensions.md)
- [docs/11 - AMD Setup.md](docs/11 - AMD Setup.md)
- [extensions/sd_api_pictures/README.MD](extensions/sd_api_pictures/README.MD)
- [extensions/sd_api_pictures/script.py](extensions/sd_api_pictures/script.py)
- [extensions/send_pictures/script.py](extensions/send_pictures/script.py)
- [extensions/silero_tts/script.py](extensions/silero_tts/script.py)
- [modules/extensions.py](modules/extensions.py)

</details>



The extensions system provides a modular framework for injecting custom logic into the text generation pipeline and the Gradio user interface. Extensions can modify inputs before they reach the model, alter outputs before they are displayed, or completely override core generation functions.

### Extension Discovery and Loading
Extensions are discovered as `script.py` files located within subdirectories of either the system `extensions/` folder or the `user_data/extensions/` folder [[docs/07 - Extensions.md:3-5]](). If an extension exists in both locations, the version in `user_data/` takes priority [[docs/07 - Extensions.md:11-11]]().

Extensions are enabled via the `--extensions` command-line flag or the "Session" tab in the UI [[modules/extensions.py:31-31]](), [[docs/06 - Session Tab:10-16]](). The order in which extensions are listed determines the execution order for sequential hooks like input and output modifiers [[modules/extensions.py:79-83]](), [[docs/07 - Extensions.md:87-96]]().

**Sources:** [modules/extensions.py:31-83](), [docs/07 - Extensions.md:3-11](), [docs/06 - Session Tab:10-16]()

---

### Extension Architecture Overview
The following diagram illustrates how the `modules/extensions.py` manager interfaces with individual extension scripts and the global state.

**Extension System Data Flow**
```mermaid
graph TD
    subgraph "Core System"
        A["shared.args.extensions"] -- "List of names" --> B["load_extensions()"]
        C["shared.settings"] -- "Settings injection" --> D["apply_settings()"]
    end

    subgraph "Discovery Logic"
        B --> E{"Path Check"}
        E -- "user_data/extensions/" --> F["Import User Script"]
        E -- "extensions/" --> G["Import System Script"]
    end

    subgraph "Extension Script (script.py)"
        F & G --> H["setup()"]
        H --> I["params{}"]
        I --> J["ui()"]
        I --> K["Modifiers/Hooks"]
    end

    subgraph "Hook Execution"
        L["iterator()"] -- "Yields ordered" --> M["_apply_string_extensions()"]
        M --> N["input_modifier()"]
        M --> O["output_modifier()"]
    end
```
**Sources:** [modules/extensions.py:16-58](), [modules/extensions.py:80-114]()

---

### Hook Types and UI Injection
Extensions interact with the web UI through a series of defined hook functions. These hooks allow for deep integration without modifying the core codebase.

| Hook Category | Function Name | Description |
| :--- | :--- | :--- |
| **Lifecycle** | `setup()` | Executed once when the extension is imported [[modules/extensions.py:53-54]](). |
| **UI Injection** | `ui()` | Defines Gradio elements to be rendered in the UI [[docs/07 - Extensions.md:44-44]](). |
| **UI Injection** | `custom_css()` / `custom_js()` | Injects raw CSS or JavaScript into the webview [[modules/extensions.py:193-197]](). |
| **Text Pipeline** | `input_modifier()` | Modifies the prompt/input before it enters the model [[modules/extensions.py:87-114]](). |
| **Text Pipeline** | `output_modifier()` | Modifies the model's reply before UI rendering [[modules/extensions.py:87-114]](). |
| **State/Params** | `state_modifier()` | Modifies the `state` dictionary (UI parameters) before generation [[modules/extensions.py:136-141]](). |
| **Advanced** | `custom_generate_reply()` | Overrides the main generation loop (only the first one found is used) [[modules/extensions.py:185-190]](). |

For a deep dive into how these hooks are implemented and how to write your own, see [Extension Framework Internals](#7.1).

**Sources:** [modules/extensions.py:53-197](), [docs/07 - Extensions.md:39-58]()

---

### Built-in Extension Catalog
The project includes a variety of built-in extensions that demonstrate the system's capabilities, ranging from audio processing to image generation.

**Core Extension-Model Interactions**
```mermaid
graph LR
    subgraph "Extension Scripts"
        TTS["silero_tts/script.py"]
        SD["sd_api_pictures/script.py"]
        SND["send_pictures/script.py"]
    end

    subgraph "External/Core Entities"
        MOD["torch.hub (Silero)"]
        A1111["Stable Diffusion API"]
        BLIP["BlipProcessor (HuggingFace)"]
    end

    TTS -- "load_model()" --> MOD
    SD -- "requests.post()" --> A1111
    SND -- "caption_image()" --> BLIP
```

*   **Multimodal/Images:**
    *   `sd_api_pictures`: Connects to an external Stable Diffusion API to generate images based on bot descriptions [[extensions/sd_api_pictures/script.py:132-162]]().
    *   `send_pictures`: Adds an upload field to send images to the bot, using BLIP for automatic captioning [[extensions/send_pictures/script.py:17-33]]().
*   **Audio (TTS/STT):**
    *   `silero_tts`: High-performance local text-to-speech [[extensions/silero_tts/script.py:53-63]]().
    *   `coqui_tts`: Advanced XTTS v2 support.
    *   `whisper_stt`: Microphone input for chat.
*   **Utility:**
    *   `superboogav2`: RAG system using ChromaDB for large document context.
    *   `google_translate`: Real-time translation of inputs and outputs.

For a complete list and configuration details for each, see [Built-in Extensions Reference](#7.2).

**Sources:** [extensions/silero_tts/script.py:53-63](), [extensions/sd_api_pictures/script.py:132-162](), [extensions/send_pictures/script.py:17-33](), [docs/07 - Extensions.md:19-35]()

---


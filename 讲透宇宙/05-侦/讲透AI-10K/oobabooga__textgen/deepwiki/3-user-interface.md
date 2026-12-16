<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 3 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [css/html_instruct_style.css](css/html_instruct_style.css)
- [css/main.css](css/main.css)
- [js/main.js](js/main.js)
- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)

</details>



The user interface of `text-generation-webui` is built using the [Gradio](https://gradio.app/) library, providing a highly customizable and reactive web environment for interacting with Large Language Models. It is designed around a modular tab-based structure where the core generation logic is decoupled from the specific frontend representation.

The UI is initialized in `server.py` and defined primarily through `modules/ui.py` and specific sub-modules for each tab. It features a persistent sidebar, a responsive chat interface, and a complex state management system that synchronizes UI components with the backend `shared.py` singleton.

### UI Layout and Navigation

The interface uses a vertical sidebar (the `header_bar`) for tab navigation, allowing the main content area to remain focused on model interaction. This layout is enforced via custom CSS in [css/main.css:140-151]().

*   **Header Bar:** A fixed-position vertical sidebar containing buttons for each major functional area (Chat, Model, Parameters, etc.) [css/main.css:140-151]().
*   **Tab System:** Gradio `gr.Tab` elements are used to separate different workflows. Major tabs include `Chat`, `Default`, `Notebook`, `Model`, `Parameters`, and `Extensions` [modules/ui.py:461-512]().
*   **Responsive Adjustments:** JavaScript in `js/main.js` handles dynamic layout changes, such as hiding the extensions area when the Chat tab is active unless specific controls are toggled [js/main.js:20-46]().

### UI State Flow

The UI state is managed through a combination of Gradio components and the `shared.gradio` dictionary. When a user interacts with a slider, dropdown, or checkbox, the value is typically updated in the `shared.settings` or `shared.args` via callback functions.

#### UI to Backend Synchronization
The following diagram illustrates how a user interaction in the Gradio frontend flows through the system to influence the `LlamaServer` or `Transformers` backend.

**Diagram: UI State Propagation**
```mermaid
graph TD
    subgraph "Gradio Frontend (Natural Language Space)"
        A["gr.Slider (Temperature)"] -- "onChange" --> B["gradio_dict['temperature']"]
    end

    subgraph "Backend (Code Entity Space)"
        B -- "apply_model_settings_to_state()" --> C["modules/shared.py (settings)"]
        C -- "prepare_payload()" --> D["modules/llama_cpp_server.py (LlamaServer)"]
        D -- "POST /completion" --> E["llama.cpp subprocess"]
    end
    
    Source1["modules/models_settings.py:16-22"]
    Source2["modules/llama_cpp_server.py:70-152"]
```
Sources: [modules/models_settings.py:16-22](), [modules/llama_cpp_server.py:70-152]()

### Major UI Areas

The interface is divided into specialized tabs, each handled by its own logic:

| Tab | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| **Chat** | Multi-turn conversation with character support. | `chatbot_wrapper`, `generate_chat_prompt` |
| **Default/Notebook** | Single-turn completion and raw prompt engineering. | `generate_reply`, `textbox_default` |
| **Model** | Loading/unloading models and configuring loaders. | `ui_model_menu.py`, `load_model()` |
| **Parameters** | Fine-tuning sampling (Temp, Top-P, Sampler Priority). | `list_interface_input_elements`, `samplers` |

#### 1. Chat Tab
The primary interface for interaction. It supports "Instruct", "Chat", and "Chat-Instruct" modes. It handles message versioning (swiping), character metadata, and multimodal (vision) attachments.
For details, see [Chat Tab](#3.1).

#### 2. Default & Notebook Tabs
These tabs provide a more traditional LLM interface. The **Default** tab is optimized for single questions, while the **Notebook** tab provides a large text area for raw text completion without chat formatting.
For details, see [Default & Notebook Tabs](#3.2).

#### 3. Model Tab & Settings
This area allows users to select models from the `models/` directory, choose a backend loader (e.g., `llama.cpp`, `Transformers`, `ExLlamaV3`), and configure loader-specific settings like `gpu-layers` or `tensor_split`.
For details, see [Model Tab & Settings](#3.3).

#### 4. Parameters Tab
Exposes the sampling pipeline configuration. Users can modify values like `temperature` or `top_p` and reorder the `sampler_priority` list via a drag-and-drop interface.
For details, see [Parameters Tab](#3.4).

### Frontend Assets (CSS/JS)

The UI relies on a significant amount of custom CSS and JavaScript to overcome Gradio's layout limitations and provide features like syntax highlighting and LaTeX rendering.

**Diagram: Frontend Asset Architecture**
```mermaid
graph TD
    subgraph "Browser Layer"
        JS["js/main.js (MutationObserver)"]
        CSS["css/main.css (Layout/Theming)"]
    end

    subgraph "Logic Layer"
        JS -- "manages" --> CHAT["Chat Scrolling & Typing Dots"]
        JS -- "triggers" --> HL["highlight.js (Code Syntax)"]
        JS -- "triggers" --> KT["KaTeX (Math Rendering)"]
    end

    subgraph "Initialization"
        UI["modules/ui.py"] -- "reads" --> JS
        UI -- "reads" --> CSS
    end
```
Sources: [modules/ui.py:25-45](), [js/main.js:147-199]()

*   **Custom Styling:** Styles for dark mode, chat bubbles, and the sidebar are defined in `css/main.css` [css/main.css:1-115]().
*   **Dynamic Behavior:** `js/main.js` implements keyboard shortcuts (e.g., `Ctrl+Enter` to generate), auto-scrolling logic, and the `MutationObserver` that toggles the visibility of "Stop" and "Generate" buttons [js/main.js:65-134](), [js/main.js:182-199]().
*   **Markdown & HTML:** Chat messages are converted from raw text to Markdown and then sanitized for display.
For details, see [Frontend: CSS, JavaScript & Rendering](#3.5) and [HTML Generation & Markdown Rendering](#3.6).

### Auto-Save and Persistence
The UI includes an auto-save mechanism for settings. When a user changes a parameter, a debounced timer in `modules/ui.py` triggers `save_model_settings` to update the `config-user.yaml` or the global `settings.yaml`.
Sources: [modules/ui.py:14-21](), [modules/models_settings.py:163-173]()

---


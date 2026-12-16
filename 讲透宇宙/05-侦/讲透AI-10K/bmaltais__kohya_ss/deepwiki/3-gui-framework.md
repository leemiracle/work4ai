<!-- source: DeepWiki mcp.deepwiki.com · repo bmaltais/kohya_ss · page 3 GUI Framework · fetched 2026-11-19 -->

# GUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/js/info_tooltip.js](assets/js/info_tooltip.js)
- [assets/style.css](assets/style.css)
- [kohya_gui.py](kohya_gui.py)
- [kohya_gui/class_accelerate_launch.py](kohya_gui/class_accelerate_launch.py)
- [kohya_gui/class_basic_training.py](kohya_gui/class_basic_training.py)
- [kohya_gui/class_command_executor.py](kohya_gui/class_command_executor.py)
- [kohya_gui/class_configuration_file.py](kohya_gui/class_configuration_file.py)
- [kohya_gui/class_sample_images.py](kohya_gui/class_sample_images.py)
- [kohya_gui/class_source_model.py](kohya_gui/class_source_model.py)
- [kohya_gui/common_gui.py](kohya_gui/common_gui.py)
- [kohya_gui/offline_assets.py](kohya_gui/offline_assets.py)
- [test/test_allowed_paths.py](test/test_allowed_paths.py)
- [tests/test_command_executor.py](tests/test_command_executor.py)
- [tests/test_gradio_pin_policy.py](tests/test_gradio_pin_policy.py)
- [tests/test_info_tooltip_gradio6.py](tests/test_info_tooltip_gradio6.py)
- [tests/test_offline_gui_assets.py](tests/test_offline_gui_assets.py)

</details>



This document covers the core GUI framework architecture of the kohya_ss system, focusing on the Gradio-based web interface structure, main application orchestration, and the integration patterns between different training modules. For specific training method implementations, see [LoRA Training](#3.1), [DreamBooth Training](#3.2), [Fine-tuning](#3.3), [Textual Inversion](#3.4), and [Flux.1 Training](#3.5). For utility tools integrated within the GUI, see [Utility Tools](#5).

## Main Application Architecture

The GUI framework is built around a single-page Gradio application that orchestrates multiple training interfaces through a tabbed interface. The main entry point is `kohya_gui.py`, which handles application initialization, configuration loading, and UI construction.

### Application Entry Point and Initialization

```mermaid
graph TB
    Main["kohya_gui.py UI()"] --> OfflinePatch["install_offline_template_patches()"]
    OfflinePatch --> Localization["add_javascript(language)"]
    Localization --> ConfigLoad["KohyaSSGUIConfig(config_file_path)"]
    ConfigLoad --> UIInit["initialize_ui_interface()"]
    UIInit --> ShellParams["shell_params (css, head, theme)"]
    ShellParams --> Launch["ui_interface.launch(**launch_params)"]
    
    subgraph "Configuration"
        ConfigLoad --> ConfigCheck["config.is_config_loaded()"]
        ConfigCheck --> ShellConfig["config.get('settings.use_shell')"]
    end
    
    subgraph "UI Construction"
        UIInit --> CSS["read_file_content('./assets/style.css')"]
        UIInit --> TooltipJS["read_file_content('./assets/js/info_tooltip.js')"]
        UIInit --> GradioBlocks["gr.Blocks(title, analytics_enabled=False)"]
        GradioBlocks --> TabCreation["Create gr.Tab instances"]
    end
```

The application initialization is handled by the `UI()` function [kohya_gui.py:127-164](). It coordinates the loading of configuration via `KohyaSSGUIConfig` [kohya_gui.py:145](), determines shell execution behavior [kohya_gui.py:149-152](), and constructs the interface via `initialize_ui_interface()` [kohya_gui.py:51-123]().

Sources: [kohya_gui.py:51-123](), [kohya_gui.py:127-164]()

### Tab System Architecture

The GUI framework uses a modular tab system where each training method is implemented as a separate tab with its own interface and logic.

```mermaid
graph TB
    GradioBlocks["gr.Blocks()"] --> DreamboothTab["gr.Tab('Dreambooth')"]
    GradioBlocks --> LoRATab["gr.Tab('LoRA')"]
    GradioBlocks --> TITab["gr.Tab('Textual Inversion')"]
    GradioBlocks --> FinetuneTab["gr.Tab('Finetuning')"]
    GradioBlocks --> UtilitiesTab["gr.Tab('Utilities')"]
    GradioBlocks --> SettingsTab["gr.Tab('Settings')"]
    
    DreamboothTab --> dreambooth_tab["dreambooth_tab(headless, config, use_shell_flag)"]
    LoRATab --> lora_tab["lora_tab(headless, config, use_shell_flag)"]
    TITab --> ti_tab["ti_tab(headless, config, use_shell_flag)"]
    FinetuneTab --> finetune_tab["finetune_tab(headless, config, use_shell_flag)"]
    UtilitiesTab --> utilities_tab["utilities_tab(train_data_dir_input, ...)"]
    UtilitiesTab --> LoRATools["LoRATools(headless)"]
    
    subgraph "Shared Component State"
        dreambooth_tab --> SharedInputs["train_data_dir_input, reg_data_dir_input, output_dir_input, logging_dir_input"]
        SharedInputs --> utilities_tab
    end
```

Each tab function is imported and instantiated within the `gr.Blocks` context [kohya_gui.py:81-119](). Shared inputs from the `dreambooth_tab` are passed to the `utilities_tab` to allow directory sharing between training and preprocessing tools [kohya_gui.py:101-109]().

Sources: [kohya_gui.py:16-25](), [kohya_gui.py:81-119]()

## Core Framework Classes

The framework utilizes several base classes to standardize UI components and backend logic across different training tabs.

### UI Orchestration Components

| Class | Purpose | Key File |
|-------|---------|----------|
| `SourceModel` | Handles model selection, path resolution, and model type detection. | [kohya_gui/class_source_model.py:33-51]() |
| `BasicTraining` | Manages fundamental training parameters like batch size, epochs, and learning rate. | [kohya_gui/class_basic_training.py:9-52]() |
| `ConfigurationFile` | Orchestrates the saving and loading of GUI state via JSON presets. | [kohya_gui/class_configuration_file.py:10-36]() |
| `CommandExecutor` | Manages subprocess lifecycles, log tailing, and "Start/Stop" button state. | [kohya_gui/class_command_executor.py:96-121]() |
| `AccelerateLaunch` | Configures hardware-specific parameters for `accelerate launch`. | [kohya_gui/class_accelerate_launch.py:12-149]() |
| `SampleImages` | Configures periodic sample generation during training. | [kohya_gui/class_sample_images.py:107-122]() |

### Command Execution and Monitoring

The `CommandExecutor` class handles the execution of the generated training commands [kohya_gui/class_command_executor.py:122-157](). It supports a "tee" mechanism to pipe subprocess output to both the console and a ring buffer for UI display [kohya_gui/class_command_executor.py:159-167]().

Sources: [kohya_gui/class_command_executor.py:122-167](), [kohya_gui/class_accelerate_launch.py:12-149]()

## Custom Styling and Assets

The GUI framework injects custom CSS and JavaScript to enhance the Gradio interface, providing features like hover-tooltips and offline font support.

### CSS and JS Injection

```mermaid
graph LR
    StyleCSS["assets/style.css"] --> UIInit["initialize_ui_interface()"]
    TooltipJS["assets/js/info_tooltip.js"] --> HeadInjection["head variable"]
    IconTitlesJS["assets/js/icon_button_titles.js"] --> HeadInjection
    HeadInjection --> LaunchParams["shell_params['head']"]
    
    subgraph "Styling Entities"
        StyleCSS --> OpenFolder[".dark #open_folder_small"]
        StyleCSS --> InfoText[".info-text"]
        TooltipJS --> TooltipLogic["window.KOHYA_INFO_TOOLTIP_ENABLED"]
    end
```

The framework uses `read_file_content` to load assets [kohya_gui.py:55-63](). Custom JavaScript in `assets/js/info_tooltip.js` implements a `position: fixed` tooltip system to prevent UI reflow when displaying help text [assets/js/info_tooltip.js:1-10]().

Sources: [kohya_gui.py:55-72](), [assets/style.css:51-75](), [assets/js/info_tooltip.js:1-10]()

### Offline Asset Patching

To support air-gapped or low-connectivity environments, the framework includes an offline asset patching system [kohya_gui/offline_assets.py:1-5]().

*   **Theme Patching**: `build_offline_theme()` replaces Google Fonts with local system fonts (e.g., IBM Plex Sans, ui-sans-serif) [kohya_gui/offline_assets.py:52-67]().
*   **Template Patching**: `install_offline_template_patches()` monkey-patches Gradio's `TemplateResponse` to rewrite HTML on-the-fly, removing remote preconnects and CDN scripts [kohya_gui/offline_assets.py:133-156]().
*   **Content Sanitization**: `sanitize_readme_for_about()` strips remote images and badges from the README to prevent external fetches [kohya_gui/offline_assets.py:91-97]().

Sources: [kohya_gui/offline_assets.py:52-156](), [kohya_gui.py:130-132]()

## Common GUI Utilities

The `kohya_gui/common_gui.py` module provides shared logic for path resolution, model type identification, and cross-platform compatibility.

*   **Executable Resolution**: `get_executable_path()` resolves console scripts like `accelerate`, falling back to the interpreter's `Scripts` or `bin` directory if not on `PATH` [kohya_gui/common_gui.py:68-101]().
*   **Headless Detection**: `should_recommend_headless()` detects SSH or display-less environments where native file dialogs (Tkinter/EasyGUI) would hang the process [kohya_gui/common_gui.py:122-159]().
*   **Model Validation**: `check_if_model_exist()` provides overwrite confirmation logic, respecting headless mode by skipping interactive prompts [kohya_gui/common_gui.py:170-204]().

Sources: [kohya_gui/common_gui.py:68-101](), [kohya_gui/common_gui.py:122-204]()

---


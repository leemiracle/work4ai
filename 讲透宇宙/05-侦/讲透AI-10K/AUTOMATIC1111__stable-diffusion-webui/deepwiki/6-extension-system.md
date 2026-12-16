<!-- source: DeepWiki mcp.deepwiki.com · repo AUTOMATIC1111/stable-diffusion-webui · page 6 Extension System · fetched 2026-11-19 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/extra-options-section/scripts/extra_options_section.py](extensions-builtin/extra-options-section/scripts/extra_options_section.py)
- [modules/config_states.py](modules/config_states.py)
- [modules/extensions.py](modules/extensions.py)
- [modules/scripts.py](modules/scripts.py)
- [modules/shared_options.py](modules/shared_options.py)
- [modules/ui_common.py](modules/ui_common.py)
- [modules/ui_extensions.py](modules/ui_extensions.py)
- [modules/ui_settings.py](modules/ui_settings.py)

</details>



The Stable Diffusion Web UI provides a powerful extension system that allows developers to extend its functionality without modifying the core codebase. This document explains how extensions are structured, loaded, and integrated into the Web UI, as well as how to create your own extensions.

## 1. Extension System Architecture

The extension system consists of several key components that work together to provide a flexible framework for extending the Web UI.

```mermaid
flowchart TD
    User[User] --> WebUI[Web UI]
    
    subgraph "Extension System"
        ExtMgr[Extensions Manager]
        ScriptSys[Script System]
        ExtUI[Extensions UI]
        ScriptCallbacks[Script Callbacks]
    end
    
    WebUI <--> ExtMgr
    WebUI <--> ExtUI
    ExtMgr --> ScriptSys
    ScriptSys --> ScriptCallbacks
    
    subgraph "Extension Types"
        Scripts[Script Extensions]
        ProcessingScripts[Processing Scripts]
        UiComponents[UI Components]
        ExtraNetworks[Extra Networks]
    end
    
    ScriptSys --> Scripts
    ScriptSys --> ProcessingScripts
    ScriptCallbacks --> UiComponents
    ExtMgr --> ExtraNetworks
    
    subgraph "Image Generation"
        Processing[Image Processing]
    end
    
    Scripts --> Processing
    ProcessingScripts --> Processing
    ScriptCallbacks --> Processing
```

**Extension System Architecture Diagram**

Sources:
- [modules/extensions.py]()
- [modules/scripts.py]()
- [modules/ui_extensions.py]()

## 2. Extension Directory Structure

Extensions are stored in two main directories:
- `extensions`: User-installed extensions
- `extensions-builtin`: Built-in extensions that come with the Web UI

Each extension is contained in its own directory and follows a specific structure:

```mermaid
flowchart TD
    ExtRoot[extension-name/] --> Scripts[scripts/]
    ExtRoot --> JavaScript[javascript/]
    ExtRoot --> Styles[style.css]
    ExtRoot --> Readme[README.md]
    ExtRoot --> Metadata[metadata.ini]
    ExtRoot --> InitPy[__init__.py]
    ExtRoot --> InstallPy[install.py]
    Scripts --> ScriptFiles[Custom script files]
    JavaScript --> JSFiles[Custom JS files]
```

**Extension Directory Structure Diagram**

Sources:
- [modules/extensions.py:228-267]()
- [modules/scripts.py:393-467]()

## 3. Extension Loading Process

When the Web UI starts, it loads all extensions from both the built-in and user directories. The loading process includes several steps:

1. Scanning extension directories
2. Loading extension metadata
3. Checking dependencies
4. Initializing extensions
5. Loading scripts

```mermaid
sequenceDiagram
    participant WebUI
    participant ExtMgr as Extensions Manager
    participant ScriptSys as Script System
    participant Extension
    
    WebUI->>ExtMgr: list_extensions()
    ExtMgr->>ExtMgr: scan directories
    loop For each extension directory
        ExtMgr->>Extension: create Extension object
        Extension->>Extension: read metadata.ini
        Note over Extension: Check if extension is disabled
        ExtMgr->>ExtMgr: add to extensions list
    end
    WebUI->>ScriptSys: load_scripts()
    loop For each script file
        ScriptSys->>ScriptSys: load module
        ScriptSys->>ScriptSys: register Script classes
    end
    
    WebUI->>ScriptSys: initialize_scripts()
    ScriptSys->>ScriptSys: create script instances
    ScriptSys->>ScriptSys: separate alwayson and selectable scripts
```

**Extension Loading Process Diagram**

Sources:
- [modules/extensions.py:228-296]()
- [modules/scripts.py:487-525]()

## 4. The Script Base Class

The foundation of the extension system is the `Script` class defined in `scripts.py`. This class provides a structured way for extensions to hook into various parts of the Web UI and image generation pipeline.

### 4.1 Key Attributes and Methods

| Method/Attribute | Purpose |
|------------------|---------|
| `title()` | Returns the title displayed in the UI dropdown |
| `show(is_img2img)` | Controls when the script is visible in the UI |
| `ui(is_img2img)` | Creates Gradio UI components for the script |
| `run(p, *args)` | Main entry point for selectable scripts |
| `process(p, *args)` | Called for AlwaysVisible scripts before processing |
| `before_process_batch(p, *args, **kwargs)` | Called before each batch |
| `process_batch(p, *args, **kwargs)` | Called for each batch |
| `postprocess_batch(p, *args, **kwargs)` | Called after each batch |
| `postprocess_image(p, pp, *args)` | Called for each generated image |
| `alwayson` | Flag indicating if script is always active |
| `infotext_fields` | List of fields to be saved in generation information |

Sources:
- [modules/scripts.py:52-348]()

### 4.2 Script Types

Scripts can be categorized into two main types:

1. **Selectable Scripts**: Chosen from a dropdown menu and run explicitly by the user
2. **Always-on Scripts**: Run automatically for every generation

```mermaid
classDiagram
    class Script {
        +title()
        +show(is_img2img)
        +ui(is_img2img)
        +run(p, *args)
        +process(p, *args)
        +before_process_batch(p, *args, **kwargs)
        +process_batch(p, *args, **kwargs)
        +postprocess_batch(p, *args, **kwargs)
        +postprocess_image(p, pp, *args)
    }
    
    class SelectableScript {
        +run(p, *args)
    }
    
    class AlwaysOnScript {
        +process(p, *args)
        +before_process(p, *args)
    }
    
    class ScriptBuiltinUI {
        +show(is_img2img) = AlwaysVisible
    }
    
    Script <|-- SelectableScript
    Script <|-- AlwaysOnScript
    Script <|-- ScriptBuiltinUI
```

**Script Class Hierarchy Diagram**

Sources:
- [modules/scripts.py:52-364]()

## 5. Script Execution Flow

Scripts are executed at different stages during the image generation process:

```mermaid
flowchart TD
    Start[Start generation] --> Setup[Setup processing]
    Setup --> BeforeProcess[before_process callbacks]
    BeforeProcess --> Process[process callbacks]
    Process --> ForEachBatch[For each batch]
    
    ForEachBatch --> BeforeProcessBatch[before_process_batch]
    BeforeProcessBatch --> AfterExtraNetworks[after_extra_networks_activate]
    AfterExtraNetworks --> ProcessBatch[process_batch]
    ProcessBatch --> ForEachStep[For each sampling step]
    ForEachStep --> ProcessBeforeEverySampling[process_before_every_sampling]
    ProcessBeforeEverySampling --> Sampling[Sampling]
    Sampling --> PostSample[post_sample]
    PostSample --> VAEDecode[VAE Decode]
    VAEDecode --> PostprocessBatch[postprocess_batch]
    PostprocessBatch --> PostprocessBatchList[postprocess_batch_list]
    
    PostprocessBatchList --> ForEachImg[For each image]
    ForEachImg --> PostprocessImage[postprocess_image]
    PostprocessImage --> MaskBlend[on_mask_blend]
    MaskBlend --> PostprocessMaskoverlay[postprocess_maskoverlay]
    PostprocessMaskoverlay --> PostprocessImageAfterComposite[postprocess_image_after_composite]
    
    PostprocessImageAfterComposite --> EndBatch[End of batch]
    EndBatch --> NextBatch{More batches?}
    NextBatch -->|Yes| ForEachBatch
    NextBatch -->|No| Postprocess[postprocess callbacks]
    Postprocess --> End[End generation]
```

**Script Execution Flow Diagram**

Sources:
- [modules/scripts.py:767-835]()
- [modules/scripts.py:124-288]()

## 6. ScriptRunner

The `ScriptRunner` class manages the loading, initialization, and execution of scripts. It handles both selectable scripts (chosen from the dropdown) and always-on scripts (run automatically).

```mermaid
classDiagram
    class ScriptRunner {
        +scripts: list
        +selectable_scripts: list
        +alwayson_scripts: list
        +callback_map: dict
        +initialize_scripts(is_img2img)
        +setup_ui()
        +run(p, *args)
        +ordered_callbacks(method_name)
    }
    
    ScriptRunner "1" --> "*" Script: manages
```

**ScriptRunner Class Diagram**

Sources:
- [modules/scripts.py:542-819]()

## 7. Creating a Basic Extension

To create a basic extension:

1. Create a directory in the `extensions` folder with your extension name
2. Add a `scripts` subdirectory
3. Create Python script files in the `scripts` directory that define classes extending the `Script` class
4. Optionally add a `metadata.ini` file to define dependencies

### 7.1 Basic Extension Structure

```
extensions/
└── my-extension/
    ├── scripts/
    │   └── my_script.py
    ├── javascript/
    │   └── my_script.js
    ├── metadata.ini
    └── README.md
```

### 7.2 Minimal Script Example

```python
import gradio as gr
from modules import scripts

class MyScript(scripts.Script):
    def title(self):
        return "My Extension"
        
    def show(self, is_img2img):
        return True  # Show in both txt2img and img2img tabs
        
    def ui(self, is_img2img):
        with gr.Row():
            my_slider = gr.Slider(minimum=0, maximum=10, step=0.1, label="My Parameter")
        return [my_slider]
        
    def run(self, p, my_param):
        print(f"Running with parameter: {my_param}")
        # Modify the processing object p as needed
        return p
```

### 7.3 Always-On Script Example

```python
import gradio as gr
from modules import scripts

class MyAlwaysOnScript(scripts.Script):
    def title(self):
        return "My Always-On Extension"
        
    def show(self, is_img2img):
        return scripts.AlwaysVisible
        
    def ui(self, is_img2img):
        with gr.Row():
            my_checkbox = gr.Checkbox(label="Enable Feature")
        return [my_checkbox]
        
    def process(self, p, enable_feature):
        if enable_feature:
            print("Feature enabled for this generation")
            # Modify the processing object p as needed
```

## 8. Extension Metadata

Extensions can include a `metadata.ini` file to provide additional information:

```ini
[Extension]
Name = My Extension
Version = 1.0
Description = An example extension
Author = Your Name
Requires = sd-webui-controlnet, another-extension

[Installation]
Requirements = numpy>=1.20.0, torch>=1.7.0
```

The metadata file can be used to:
- Define dependencies on other extensions
- Specify Python package requirements
- Control script loading order
- Provide additional information for the UI

Sources:
- [modules/extensions.py:37-102]()

## 9. Callbacks System

The extension system provides a rich set of callbacks that allow scripts to hook into various parts of the image generation process.

```mermaid
flowchart TD
    subgraph "Script Callbacks"
        before_component
        after_component
        before_process
        process
        before_process_batch
        after_extra_networks_activate
        process_batch
        process_before_every_sampling
        postprocess_batch
        postprocess_batch_list
        post_sample
        on_mask_blend
        postprocess_image
        postprocess_maskoverlay
        postprocess_image_after_composite
        postprocess
    end
    
    subgraph "Image Generation Pipeline"
        UI[UI Components]
        Processing[Processing Setup]
        Batch[Batch Processing]
        Sampling[Sampling Loop]
        VAE[VAE Decoding]
        Postprocessing[Image Postprocessing]
    end
    
    UI --> before_component
    UI --> after_component
    
    Processing --> before_process
    Processing --> process
    
    Batch --> before_process_batch
    Batch --> after_extra_networks_activate
    Batch --> process_batch
    
    Sampling --> process_before_every_sampling
    Sampling --> post_sample
    
    VAE --> postprocess_batch
    VAE --> postprocess_batch_list
    
    Postprocessing --> on_mask_blend
    Postprocessing --> postprocess_image
    Postprocessing --> postprocess_maskoverlay
    Postprocessing --> postprocess_image_after_composite
    Postprocessing --> postprocess
```

**Callback System Integration Diagram**

Sources:
- [modules/scripts.py:124-288]()
- [modules/scripts.py:554-570]()

## 10. Extensions UI

The Web UI provides dedicated tabs for managing extensions:

1. **Installed Tab**: Shows currently installed extensions with options to:
   - Enable/disable extensions
   - Check for updates
   - Apply changes and restart

2. **Available Tab**: Allows browsing and installing extensions from a repository with:
   - Filtering by tags
   - Searching by name/description
   - Sorting options

3. **Extension Settings**: Some extensions add their own settings to the main settings page

Sources:
- [modules/ui_extensions.py:544-703]()

## 11. Extension Management

### 11.1 Installing Extensions

Extensions can be installed through several methods:

1. Using the "Available" tab in the Extensions section of the Web UI
2. Manually cloning a git repository into the `extensions` directory
3. Using the "Install from URL" feature in the Web UI

### 11.2 Updating Extensions

Extensions can be updated through:

1. The "Check for updates" button in the Extensions tab
2. Manually pulling updates using Git
3. Selecting specific extensions to update and clicking "Apply and restart"

### 11.3 Extension State Management

The Web UI can save and restore the state of all extensions, including:

- Which extensions are enabled/disabled
- Specific Git commit hashes
- Configuration settings

This allows users to revert to a known working state if needed.

Sources:
- [modules/ui_extensions.py:331-397]()
- [modules/config_states.py:1-199]()

## 12. Extension Configuration Options

Extensions can define their own configuration options that integrate with the Web UI settings system:

```python
from modules import shared

shared.options_templates.update(shared.options_section(('my_section', "My Section", "ui"), {
    "my_option": shared.OptionInfo(False, "Enable my feature"),
    "my_slider": shared.OptionInfo(0.5, "My parameter", gr.Slider, {"minimum": 0, "maximum": 1})
}))
```

These options will appear in the settings tab and can be accessed through `shared.opts.my_option`.

Sources:
- [modules/shared_options.py:1-347]()
- [extensions-builtin/extra-options-section/scripts/extra_options_section.py:1-82]()

## 13. Best Practices

When creating extensions:

1. **Use the Script class properly**: Extend the provided classes rather than creating your own infrastructure
2. **Respect the callback system**: Use the appropriate callbacks for your needs
3. **Minimize performance impact**: Be mindful of performance, especially in frequently called callbacks
4. **Handle errors gracefully**: Catch exceptions to prevent them from breaking the entire UI
5. **Document your extension**: Include a README.md with usage instructions
6. **Specify dependencies**: Use metadata.ini to specify dependencies on other extensions
7. **Version control**: Use Git for your extension to enable automatic updates

## 14. Common Extension Types

### 14.1 Processing Extensions

These modify the generation process (samplers, conditioning, etc.)

### 14.2 UI Extensions

These add new UI controls or entire tabs to the Web UI

### 14.3 Output Processing Extensions

These modify generated images after they're created

### 14.4 Tooling Extensions

These add development or debugging tools

### 14.5 Integration Extensions

These connect the Web UI to external services or applications

## Conclusion

The extension system in Stable Diffusion Web UI provides a powerful and flexible way to enhance and expand its functionality. By understanding the underlying architecture and utilizing the provided hooks and callbacks, developers can create extensions that seamlessly integrate with the Web UI.

---


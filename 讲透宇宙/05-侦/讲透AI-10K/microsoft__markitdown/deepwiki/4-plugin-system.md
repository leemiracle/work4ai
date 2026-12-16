<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · page 4 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py](packages/markitdown-ocr/src/markitdown_ocr/_plugin.py)
- [packages/markitdown-sample-plugin/README.md](packages/markitdown-sample-plugin/README.md)
- [packages/markitdown-sample-plugin/pyproject.toml](packages/markitdown-sample-plugin/pyproject.toml)
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py](packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py)
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py](packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py)

</details>



This page documents the plugin architecture that allows third-party developers to extend MarkItDown's conversion capabilities by registering custom converters. The plugin system uses Python's entry point mechanism for discovery and provides a defined interface contract for registration and lifecycle management.

For details on specific implementations and the interface, see the following child pages:
*   **[Plugin Architecture and Registration](#4.1)** — Detailed look at `__plugin_interface_version__`, the `register_converters` function, and discovery via `importlib.metadata`.
*   **[Sample RTF Converter Plugin](#4.2)** — A walkthrough of the reference implementation for third-party authors using `striprtf`.
*   **[MarkItDown OCR Plugin](#4.3)** — Documentation for the `markitdown-ocr` package, which adds OCR capabilities to PDF, DOCX, and other formats using LLM vision services.

## Architecture Overview

The plugin system operates on a discovery-registration model where plugins are discovered at runtime through Python entry points and registered into the converter registry during `MarkItDown` initialization.

### Plugin Discovery and Registration Flow

The following diagram bridges the **Natural Language Space** of plugin initialization to the **Code Entity Space** of the `MarkItDown` class and its internal loading mechanisms.

**Title: MarkItDown Plugin Loading Sequence**
```mermaid
graph TB
    subgraph "MarkItDown_Initialization [MarkItDown.__init__]"
        Init["MarkItDown.__init__()"]
        EnableCheck{"enable_plugins<br/>parameter?"}
        EnablePlugins["self.enable_plugins()<br/>method"]
    end
    
    subgraph "Plugin_Discovery [_load_plugins]"
        LoadPlugins["_load_plugins()"]
        EntryPoints["entry_points(<br/>group='markitdown.plugin')"]
        LoadFunc["entry_point.load()"]
        PluginList["_plugins: List[Any]"]
    end
    
    subgraph "Plugin_Registration [register_converters]"
        RegisterLoop["For each plugin"]
        RegisterConverters["plugin.register_converters(<br/>markitdown, **kwargs)"]
        PluginRegister["markitdown.register_converter(<br/>converter, priority)"]
        ConverterList["self._converters: List[<br/>ConverterRegistration]"]
    end
    
    Init --> EnableCheck
    EnableCheck -->|True| EnablePlugins
    EnablePlugins --> LoadPlugins
    LoadPlugins --> EntryPoints
    EntryPoints --> LoadFunc
    LoadFunc --> PluginList
    PluginList --> RegisterLoop
    RegisterLoop --> RegisterConverters
    RegisterConverters --> PluginRegister
    PluginRegister --> ConverterList
```
**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:65-82](), [packages/markitdown/src/markitdown/_markitdown.py:225-243]()

## Entry Point Mechanism

Plugins are discovered using Python's entry point system. MarkItDown searches for entry points in the `markitdown.plugin` group.

### Entry Point Configuration
Plugins must declare an entry point in their `pyproject.toml`. For example, the sample plugin defines:
```toml
[project.entry-points."markitdown.plugin"]
sample_plugin = "markitdown_sample_plugin"
```
**Sources:** [packages/markitdown-sample-plugin/pyproject.toml:39-41]()

### Discovery Process
The `_load_plugins()` function handles discovery. It uses a global `_plugins` variable to cache results, ensuring discovery only occurs once per process. If a plugin fails to load, it is skipped with a warning to ensure the core system remains functional.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:62-82]()

## Plugin Interface Contract

Plugins must implement a specific interface to be recognized. This includes an interface version and a registration hook.

| Component | Type | Purpose |
|-----------|------|---------|
| `__plugin_interface_version__` | `int` | Declares plugin API version (currently `1`) |
| `register_converters` | `function` | Hook to call `markitdown.register_converter()` |

**Title: Plugin Interface to Code Entity Mapping**
```mermaid
classDiagram
    class PluginModule {
        +int __plugin_interface_version__
        +register_converters(markitdown, **kwargs)
    }
    class MarkItDown {
        +register_converter(converter, priority)
        -List _converters
    }
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info)
        +convert(file_stream, stream_info)
    }
    PluginModule ..> MarkItDown : calls register_converter
    PluginModule ..> DocumentConverter : instantiates
```
**Sources:** [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-31](), [packages/markitdown/src/markitdown/_markitdown.py:634-640](), [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:16-19]()

## Enabling and Disabling Plugins

Plugins are disabled by default for security and performance. They must be explicitly enabled during `MarkItDown` instantiation or via the CLI.

### Initialization and Runtime
Plugins can be enabled via the constructor or the `enable_plugins()` method:
```python
# Enabled at init
md = MarkItDown(enable_plugins=True)

# Enabled later
md.enable_plugins()
```
**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:97-138](), [packages/markitdown/src/markitdown/_markitdown.py:225-243]()

### Command-Line Interface
The CLI supports plugins via specific flags:
*   `--use-plugins`: Enables plugin-based conversion.
*   `--list-plugins`: Enumerates all discovered plugins.

**Sources:** [packages/markitdown-sample-plugin/README.md:83-94]()

## Priority System Integration

Plugins use the same priority system as built-in converters. Lower values are tried first. This allows plugins to either complement or replace built-in logic.

| Priority Level | Value | Use Case |
|----------------|-------|----------|
| **Override** | `-1.0` | Replacing built-ins (e.g., `markitdown-ocr` uses `-1.0` to preempt standard converters) |
| **Specific** | `0.0` | Standard format converters (Default) |
| **Generic** | `10.0` | Catch-all converters (e.g., `PlainTextConverter`) |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:54-59](), [packages/markitdown/src/markitdown/_markitdown.py:634-664](), [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:49-56]()

## Configuration and Dependencies

Plugins receive the same `**kwargs` passed to the `MarkItDown` constructor (e.g., `llm_client`, `llm_model`). This allows plugins to share global resources or service clients. For instance, the OCR plugin extracts `llm_client` and `llm_model` from these arguments to initialize its `LLMVisionOCRService`.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:140-152](), [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:35-47]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo JusticeRage/Gepetto · page 7 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [gepetto.py](gepetto.py)
- [gepetto/models/base.py](gepetto/models/base.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)
- [readme/comparison.png](readme/comparison.png)
- [readme/usage.png](readme/usage.png)

</details>



This document provides technical information for developers who want to extend or customize the Gepetto plugin for IDA Pro. It focuses on explaining the internal architecture, development workflow, and how to implement new features, particularly adding support for new LLM providers. For user-oriented documentation, see [Features and Usage](#4).

## Architecture Overview

Gepetto follows a modular architecture designed to make it extensible while maintaining separation of concerns between different components.

### Component Hierarchy

```mermaid
classDiagram
    class PLUGIN_ENTRY {
        <<Entry Point>>
        +gepetto.py
        +Returns GepettoPlugin instance
    }
    
    class Config {
        +load_config()
        +get_config(section, key, default)
        +set_config(section, key, value)
    }
    
    class GepettoPlugin {
        +init()
        +run()
        +register_actions()
        +create_model_menu()
        +register_context_menu()
        +register_cli_handler()
    }
    
    class LanguageModel {
        <<abstract>>
        +query_model_async(query, cb, stream, options)
        +get_menu_name()
        +supported_models()
        +is_configured_properly()
    }
    
    class GPT {
        +query_model()
        +query_model_async()
    }
    
    class ModelManager {
        +register_model(model_class)
        +get_available_models()
        +get_model_instance(model_name)
    }
    
    class ActionHandler {
        +explain_function()
        +rename_variables()
        +generate_c_code()
        +generate_python_code()
    }
    
    PLUGIN_ENTRY --> Config : loads
    PLUGIN_ENTRY --> GepettoPlugin : creates
    GepettoPlugin --> ModelManager : uses
    GepettoPlugin --> ActionHandler : registers
    ModelManager --> LanguageModel : manages
    LanguageModel <|-- GPT : extends
    GPT <|-- "Model Implementations" : extends
    
    class "Model Implementations" {
        AzureOpenAI
        Ollama
        Groq
        Kluster
        Together
        LMStudio
        etc.
    }
```

Sources: [gepetto.py:1-10](), [gepetto/config.py](), [gepetto/models/base.py:1-28](), [gepetto/ida/ui.py]()

The plugin starts at `gepetto.py`, which serves as the entry point. It loads configuration from `config.ini`, initializes the appropriate LLM models, and creates an instance of `GepettoPlugin` that integrates with IDA Pro's interface.

## Plugin Initialization Flow

Understanding the initialization sequence helps developers comprehend how the different components are loaded and connected.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Entry as "PLUGIN_ENTRY()"
    participant Config as "gepetto.config"
    participant Plugin as "GepettoPlugin"
    participant ModelMgr as "ModelManager"
    
    IDA->>Entry: Load plugin
    Entry->>Config: load_config()
    Config->>Config: Parse config.ini
    Config->>Config: Setup translations
    Entry->>Plugin: Create instance
    Plugin->>Plugin: init()
    Plugin->>Plugin: Check for decompiler
    Plugin->>ModelMgr: Get available models
    ModelMgr->>ModelMgr: Load model implementations
    ModelMgr-->>Plugin: Return model list
    Plugin->>Plugin: Register actions
    Plugin->>Plugin: Create model menu
    Plugin->>Plugin: Register context menu
    Plugin->>Plugin: Register CLI handler
    Plugin-->>Entry: Return initialized plugin
    Entry-->>IDA: Return plugin
```

Sources: [gepetto.py:1-10](), [gepetto/ida/ui.py]()

## Model System Architecture

The Model System is the primary extension point for developers. It provides a common interface for integrating different LLM providers.

### Language Model Class Hierarchy

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async(query, cb, stream, options)
        +get_menu_name()*
        +supported_models()*
        +is_configured_properly()*
    }
    
    class GPT {
        -model: string
        -client: openai.OpenAI
        +query_model(query, cb, stream, options)
        +query_model_async(query, cb, stream, options)
    }
    
    LanguageModel <|-- GPT : extends
    LanguageModel <|-- LMStudio : extends
    LanguageModel <|-- Ollama : extends
    
    GPT <|-- AzureOpenAI : extends
    GPT <|-- Groq : extends
    GPT <|-- Kluster : extends
    GPT <|-- Together : extends
    GPT <|-- NovitaAI : extends
    GPT <|-- OpenRouter : extends
    GPT <|-- DeepSeek : extends
    GPT <|-- SiliconFlow : extends
    GPT <|-- OpenAICompatible : extends
    GPT <|-- Aliyun : extends
```

Sources: [gepetto/models/base.py:1-28](), [gepetto/models/kluster.py:1-67]()

The `LanguageModel` abstract class defines the interface that all model implementations must implement. The `GPT` class provides a common implementation for OpenAI-compatible APIs, which many LLM providers follow. Most new providers can simply extend the `GPT` class.

### Model Interface Requirements

All model implementations must implement these methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `query_model_async(query, cb, stream, additional_model_options)` | Send query to model and process response | None |
| `supported_models()` | List models supported by this provider | list[str] |
| `get_menu_name()` | Display name for this provider | str |
| `is_configured_properly()` | Check if configuration is valid | bool |

Sources: [gepetto/models/base.py:1-28]()

## Adding New Model Providers

The most common way to extend Gepetto is by adding support for new LLM providers. Follow these steps:

### Implementation Process

```mermaid
flowchart TD
    A["Create Python file in gepetto/models/"] --> B["Extend LanguageModel or GPT class"]
    B --> C["Implement required methods"]
    C --> D["Register model with ModelManager"]
    D --> E["Configure in config.ini"]
    
    subgraph "Required Methods"
    M1["query_model_async()"] 
    M2["supported_models()"]
    M3["get_menu_name()"]
    M4["is_configured_properly()"]
    end
    
    C --- M1
    C --- M2
    C --- M3
    C --- M4
```

Sources: [gepetto/models/kluster.py:1-67]()

### Implementation Example

Here's a simplified example based on the Kluster implementation:

1. Create a new Python file in the `gepetto/models` directory (e.g., `your_provider.py`)
2. Implement a class that extends `LanguageModel` or `GPT` (for OpenAI-compatible APIs)
3. Implement the required methods
4. Register the model with the model manager

The Kluster implementation shows how to implement an OpenAI-compatible provider:

```python
# Key parts of the implementation
class YourProvider(GPT):
    @staticmethod
    def get_menu_name() -> str:
        return "Your Provider Name"

    @staticmethod
    def supported_models():
        # Get models from config or return defaults
        config_models = gepetto.config.get_config("YourProvider", "MODELS")
        if config_models:
            try:
                return json.loads(config_models)
            except json.JSONDecodeError:
                return [model.strip() for model in config_models.split(",")]
        return ["default-model-1", "default-model-2"]

    @staticmethod
    def is_configured_properly() -> bool:
        return bool(gepetto.config.get_config("YourProvider", "API_KEY"))

    def __init__(self, model):
        self.model = model
        api_key = gepetto.config.get_config("YourProvider", "API_KEY")
        if not api_key:
            raise ValueError(
                _("Please edit the configuration file to insert your {api_provider} API key!")
                .format(api_provider=YourProvider.get_menu_name()))

        base_url = gepetto.config.get_config("YourProvider", "BASE_URL", 
                                           default="https://api.yourprovider.com/v1")
        proxy = gepetto.config.get_config("Gepetto", "PROXY")

        # Initialize client with appropriate configuration
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url=base_url,
            http_client=_httpx.Client(proxy=proxy) if proxy else None)

# Register the model with the model manager
gepetto.models.model_manager.register_model(YourProvider)
```

Sources: [gepetto/models/kluster.py:1-67]()

### Configuration Requirements

For a new model provider, update the `config.ini` file to include the necessary settings:

```ini
[YourProvider]
API_KEY = your_api_key_here
BASE_URL = https://api.yourprovider.com/v1
MODELS = ["model1", "model2"]  # Optional, can also be comma-separated
```

Users will need to add their API keys to this section to use your provider.

### Non-OpenAI Compatible Providers

If your provider doesn't follow the OpenAI API structure, you'll need to extend `LanguageModel` directly and implement the `query_model_async` method. The Ollama and LMStudio implementations provide examples of this approach.

## Error Handling and Debugging

Proper error handling ensures a good user experience even when things go wrong. Here are the common patterns for error handling in Gepetto:

### Configuration Errors

Check if required configuration is present and raise meaningful errors:

```python
if not api_key:
    raise ValueError(
        _("Please edit the configuration file to insert your {api_provider} API key!")
        .format(api_provider=YourProvider.get_menu_name()))
```

### API Errors

Handle API exceptions and provide clear feedback:

```python
try:
    response = self.client.chat.completions.create(...)
except Exception as e:
    error_message = f"Error querying {self.get_menu_name()}: {str(e)}"
    cb(error_message, stream=False)
```

### Debugging Tips

1. **IDA Pro Output**: Use `ida_kernwin.msg()` to log messages to IDA's output window
2. **Test Configuration**: Verify configuration loading by printing values
3. **Isolate Components**: Test your model implementation separately before integrating with IDA
4. **Check JSON Parsing**: Common errors occur when parsing JSON responses from LLMs

## Development Best Practices

Follow these best practices when contributing to Gepetto:

1. **Consistency**: Follow the existing code patterns and style
2. **Error Handling**: Always handle errors gracefully with clear messages
3. **Localization**: Use the `_()` function for user-facing strings to enable translation
4. **Modularity**: Keep implementations contained to their respective concerns
5. **Documentation**: Add comments explaining complex logic

## Localization Support

Gepetto supports multiple languages through the `gettext` library.

### Marking Strings for Translation

When adding user-facing text, wrap strings in the `_()` function:

```python
error_message = _("An error occurred")
```

For strings with placeholders, use Python's `format()` method:

```python
error_message = _("Error connecting to {provider}").format(provider=provider_name)
```

Translations are stored in `.po` files in the `gepetto/locales` directory.

Sources: [README.md:107-119]()

## Contributing New Features

Beyond adding new model providers, you can contribute to Gepetto in other ways:

1. **Improve Prompts**: Enhance the prompts used for function explanation, variable renaming, etc.
2. **Add New Actions**: Create new actions that leverage LLMs for different reverse engineering tasks
3. **Enhance UI**: Improve the user interface components
4. **Optimize Performance**: Make query handling more efficient

## Conclusion

This developer guide provides the essential information needed to extend and customize Gepetto. By understanding the plugin architecture and following the provided examples, you can contribute new features and integrations to enhance Gepetto's capabilities for reverse engineering with LLMs.

---


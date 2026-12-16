<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/DAILA · page 4 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/api/ai_api.py](dailalib/api/ai_api.py)
- [dailalib/api/litellm/litellm_api.py](dailalib/api/litellm/litellm_api.py)

</details>



This page provides a technical overview of the main components that make up the DAILA (Decompiler Artificial Intelligence Language Assistant) system. It covers the core APIs, integration points, and initialization flow that enable DAILA's AI capabilities in decompiler environments.

For detailed information about specific components, see:
- [LiteLLM API](#4.1)
- [Prompt System](#4.2)
- [VarBERT Integration](#4.3)
- [Configuration System](#4.4)
- [LLM Chat UI](#4.5)

For information about how DAILA integrates with different decompilers, see [Decompiler Integration](#5).

## Component Architecture Overview

DAILA's architecture is organized around several key components that work together to provide AI assistance in decompilation tasks.

```mermaid
graph TD
    subgraph "DAILA Core Components"
        AIAPI["AIAPI\nBase Class"] --> LiteLLMAIAPI["LiteLLMAIAPI"]
        AIAPI --> VariableRenamingAPI["VariableRenamingAPI\n(Optional - VarBERT)"]
        
        LiteLLMAIAPI --> Prompts["Prompt System"]
        LiteLLMAIAPI --> Config["Configuration System"]
        LiteLLMAIAPI --> ModelAccess["LLM Access Layer"]
        
        VariableRenamingAPI --> VarBERTModel["VarBERT Model Access"]
        
        Prompts --> TaskPrompts["Task-Specific Prompts"]
        Config --> ConfigStorage["Config File Storage"]
        Config --> SettingsUI["Settings Dialog"]
        
        DecompInterface["DecompilerInterface"]
    end
    
    Plugin["create_plugin()"] --> LiteLLMAIAPI
    Plugin --> VariableRenamingAPI
    Plugin --> DecompInterface
    
    ModelAccess --> LLMEndpoints["LLM Endpoints\n(OpenAI, Claude, etc.)"]
```

Sources: [dailalib/__init__.py:13-80](), [dailalib/api/litellm/litellm_api.py:21-31](), [dailalib/api/ai_api.py:8-33]()

## AIAPI Base Class

The `AIAPI` serves as the foundation for all AI components in DAILA. It provides common functionality for:
- Interfacing with decompilers
- Logging messages
- Function context management
- Callback handling

### Key Features

- **Decompiler Interface Management**: Handles initialization and discovery of decompiler interfaces
- **Logging**: Provides standardized logging methods (info, debug, warning, error)
- **Function Context Management**: Includes decorators to ensure API calls have the necessary function context
- **Callback System**: Supports asynchronous callbacks for query events

```mermaid
classDiagram
    class AIAPI {
        +DecompilerInterface _dec_interface
        +String _dec_name
        +Boolean _delay_init
        +List query_callbacks
        +init_decompiler_interface()
        +info(msg)
        +debug(msg)
        +warning(msg)
        +error(msg)
        +has_decompiler_gui
        +requires_function(decorator)
        +on_query(query_name, model, prompt_style, function, decompilation, response)
    }
    
    class LiteLLMAIAPI {
        +Dict prompts_by_name
        +String model
        +String prompt_style
        +String api_key
        +DAILAConfig config
        +load_or_create_config()
        +query_model(prompt, model, max_tokens)
        +estimate_token_amount(content, model)
        +ask_settings()
    }
    
    class VariableRenamingAPI {
        +query_model()
    }
    
    AIAPI <|-- LiteLLMAIAPI
    AIAPI <|-- VariableRenamingAPI
```

Sources: [dailalib/api/ai_api.py:8-126]()

## LiteLLM API Component

The `LiteLLMAIAPI` class is the primary AI interface for interacting with large language models. It extends the base `AIAPI` class and provides specialized functionality for working with various LLM providers.

### Key Features

- **Multiple Model Support**: Interfaces with OpenAI, Claude, Gemini, and custom endpoints
- **Configuration Management**: Loads, saves, and manages user configuration
- **Context Menu Integration**: Dynamically generates context menu entries for prompt types
- **Token Management**: Includes utilities to estimate and manage token usage
- **Cost Calculation**: Tracks and calculates API usage costs

### API Key Management

The `LiteLLMAIAPI` class intelligently manages API keys for different model providers:

| Model Type | Environment Variable |
|------------|---------------------|
| OpenAI     | OPENAI_API_KEY      |
| Claude     | ANTHROPIC_API_KEY   |
| Gemini     | GEMINI_API_KEY      |
| Perplexity | PERPLEXITY_API_KEY  |
| Vertex     | VERTEX_API_KEY      |

Sources: [dailalib/api/litellm/litellm_api.py:21-320]()

## VarBERT Integration

The VariableRenamingAPI component is an optional integration that provides specialized variable renaming capabilities using the VarBERT model. Unlike the generic LLM-based approaches, VarBERT is specifically trained for variable renaming in decompiled code.

### Initialization and Detection

DAILA automatically detects if the VarBERT package is installed and only enables this functionality if available. Users without VarBERT installed will receive a message suggesting they reinstall with the `full` option.

```python
# Detection logic in create_plugin
VARBERT_AVAILABLE = True
try:
    import varbert
except ImportError:
    VARBERT_AVAILABLE = False

# Only initialize if available
if VARBERT_AVAILABLE:
    from varbert.api import VariableRenamingAPI
    var_api = VariableRenamingAPI(delay_init=True)
    # Context menu actions for VarBERT are added here
```

Sources: [dailalib/__init__.py:38-55]()

## Plugin Initialization Flow

The `create_plugin` function serves as the entry point for initializing DAILA in a decompiler environment. It handles the initialization of all core components and their integration with the decompiler interface.

```mermaid
sequenceDiagram
    participant Decompiler as "Decompiler"
    participant Plugin as "create_plugin()"
    participant LiteLLM as "LiteLLMAIAPI"
    participant VarBERT as "VariableRenamingAPI"
    participant DecompInterface as "DecompilerInterface"
    
    Decompiler->>Plugin: Initialize DAILA plugin
    
    Plugin->>LiteLLM: Initialize with delay_init=True
    Plugin->>LiteLLM: load_or_create_config()
    Plugin->>Plugin: Create LLM context menu actions
    
    alt VarBERT Available
        Plugin->>VarBERT: Initialize with delay_init=True
        Plugin->>Plugin: Create VarBERT context menu actions
    end
    
    Plugin->>DecompInterface: discover(force_decompiler, plugin_name="DAILA")
    DecompInterface-->>Plugin: Return decompiler interface (deci)
    
    Plugin->>LiteLLM: init_decompiler_interface(deci)
    alt VarBERT Available
        Plugin->>VarBERT: init_decompiler_interface(deci)
    end
    
    Plugin-->>Decompiler: Return deci.gui_plugin
```

### Key Steps

1. **Initialize LiteLLMAIAPI**: Create the LLM API with delayed initialization
2. **Load Configuration**: Load existing configuration or create default
3. **Create Context Menus**: Set up context menu actions for LLM prompts and chat
4. **Check for VarBERT**: Optionally initialize VarBERT integration if available
5. **Discover Decompiler**: Determine the decompiler environment and create interface
6. **Connect Components**: Initialize APIs with the decompiler interface
7. **Return Plugin**: Return the GUI plugin for the decompiler

Sources: [dailalib/__init__.py:13-80]()

## Configuration System

The configuration system manages user preferences and API settings through the `DAILAConfig` class. Configuration is persisted between sessions in a config file.

### Managed Settings

- **Model Selection**: Which LLM to use for queries
- **API Keys**: Secure storage of API keys for different providers
- **Prompt Style**: Configure prompt format (few-shot, zero-shot, etc.)
- **Custom Endpoints**: Support for custom LLM API endpoints

### Configuration Dialog

The configuration dialog provides a graphical interface for users to modify settings. It's accessible through the context menu via the "Settings..." option.

Sources: [dailalib/api/litellm/litellm_api.py:283-320]()

## LLM Query System

The LLM query system handles communication with language models through a standardized interface.

### Query Flow

1. **Prompt Creation**: Format input as a prompt using templates
2. **Token Management**: Estimate and adjust for token limits
3. **API Request**: Send request to the appropriate model API
4. **Response Processing**: Process and return the model's response
5. **Cost Tracking**: Calculate and track API usage costs

### Dynamic Method Access

The `LiteLLMAIAPI` class uses dynamic attribute access to expose prompts as methods:

```python
def __getattribute__(self, item):
    # this is how we can access the prompt functions
    if item in object.__getattribute__(self, "prompts_by_name"):
        prompt_obj = self.prompts_by_name[item]
        prompt_obj.ai_api = self
        return prompt_obj.query_model
    else:
        return object.__getattribute__(self, item)
```

This allows prompt types to be accessed as direct methods of the API instance.

Sources: [dailalib/api/litellm/litellm_api.py:95-105](), [dailalib/api/litellm/litellm_api.py:174-215]()

## Component Interactions

The core components interact in several key ways to provide DAILA's functionality:

1. **Plugin → APIs**: The plugin initializes and connects the AI APIs
2. **APIs → DecompilerInterface**: APIs use the decompiler interface to access and modify code
3. **APIs → Config**: APIs load and apply user configuration
4. **LiteLLMAIAPI → Prompt System**: LLM API uses the prompt system to format queries
5. **UI → APIs**: UI actions trigger API calls for various tasks

These interactions enable the seamless integration of AI capabilities with the decompiler workflow.

Sources: [dailalib/__init__.py:13-80](), [dailalib/api/ai_api.py:33-44]()

---


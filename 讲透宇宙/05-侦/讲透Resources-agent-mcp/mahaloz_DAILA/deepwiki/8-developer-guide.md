<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/DAILA · page 8 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



This guide provides information for developers who want to extend or modify DAILA (Decompiler Artificial Intelligence Language Assistant). It covers the core architecture, key extension points, and development workflows. For information about using DAILA's existing features, please refer to the [Overview](#1) and [Installation and Setup](#2) sections.

## Architecture Overview

DAILA follows a modular design with several key components and interfaces that allow for extensibility. Understanding this architecture is essential for effective development.

```mermaid
graph TD
    CreatePlugin["create_plugin()"] --> LiteLLMAPI["LiteLLMAIAPI"]
    CreatePlugin --> VarBERTAPI["VariableRenamingAPI"]
    CreatePlugin --> DecompInterface["DecompilerInterface"]
    
    LiteLLMAPI --> PromptSystem["Prompt System"]
    LiteLLMAPI --> ConfigSystem["Configuration System"]
    
    VarBERTAPI --> VarBERTModel["VarBERT Model"]
    
    DecompInterface --> IDA["IDA Plugin"]
    DecompInterface --> Ghidra["Ghidra Plugin"]
    DecompInterface --> BinNinja["Binary Ninja Plugin"]
    DecompInterface --> Angr["angr-management Plugin"]
    
    CreatePlugin --> ContextMenus["Context Menu Actions"]
```

The `create_plugin()` function in `dailalib/__init__.py` serves as the main entry point, initializing all components and creating the decompiler integration.

Sources: [dailalib/__init__.py:13-80]()

## Plugin Initialization Flow

Understanding how DAILA initializes helps with adding new components:

```mermaid
sequenceDiagram
    participant Decompiler
    participant CreatePlugin as "create_plugin()"
    participant LiteLLMAPI
    participant VarBERTAPI
    participant DecompInterface
    
    Decompiler->>CreatePlugin: Load plugin
    CreatePlugin->>LiteLLMAPI: Initialize (delay_init=True)
    CreatePlugin->>LiteLLMAPI: load_or_create_config()
    CreatePlugin->>CreatePlugin: Create LLM context menu actions
    
    CreatePlugin->>CreatePlugin: Check VarBERT availability
    alt VarBERT available
        CreatePlugin->>VarBERTAPI: Initialize (delay_init=True)
        CreatePlugin->>CreatePlugin: Create VarBERT context menu actions
    end
    
    CreatePlugin->>DecompInterface: discover()
    DecompInterface-->>CreatePlugin: Return decompiler interface
    
    CreatePlugin->>LiteLLMAPI: init_decompiler_interface()
    alt VarBERT available
        CreatePlugin->>VarBERTAPI: init_decompiler_interface()
    end
    
    CreatePlugin-->>Decompiler: Return GUI plugin
```

Sources: [dailalib/__init__.py:13-80]()

## Extension Points

### Adding New LLM-Based Features

The most common extension is adding new LLM-based functionality. This involves:

1. Creating a new prompt template
2. Defining a `Prompt` class instance
3. Registering it with the LiteLLMAIAPI
4. Adding a context menu action

The process looks like this:

```mermaid
graph TD
    TemplateFile["Prompt Template File"] --> Prompt["Prompt Class Instance"]
    Prompt --> API["LiteLLMAIAPI"]
    API --> Method["API Method"]
    Method --> ContextMenu["Context Menu Action"]
    ContextMenu --> UserFlow["User → API → LLM → Response → Callback"]
```

The `Prompt` class is central to this process:

```mermaid
classDiagram
    class Prompt {
        +name: str
        +template_name: str
        +desc: str
        +json_response: bool
        +response_key: str
        +gui_result_callback: function
        +query_model()
        +_load_template()
    }
    
    class StaticCallbacks {
        +rename_function()
        +rename_variables()
        +comment_function()
        +comment_vulnerability()
        +comment_man_page()
    }
    
    Prompt --> StaticCallbacks: uses
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-165](), [dailalib/__init__.py:26-28]()

Example of how context menu actions are created:

```python
gui_ctx_menu_actions = {
    f"DAILA/LLM/{prompt_name}": (prompt.desc, getattr(litellm_api, prompt_name))
    for prompt_name, prompt in litellm_api.prompts_by_name.items()
}
```

Sources: [dailalib/__init__.py:26-28]()

### Extending the Prompt System

The prompt system determines how DAILA formats queries to LLMs. To extend it:

1. Create a new prompt template file in the appropriate style directory
2. Create a `Prompt` instance with required parameters:
   - `name`: Internal identifier
   - `template_name`: Template filename
   - `desc`: User-facing description
   - `json_response`: Parse response as JSON?
   - `response_key`: Key to extract from response
   - `gui_result_callback`: Function to process result

3. Implement a result callback function to handle the AI response, similar to the existing ones:

```python
@staticmethod
def comment_function(result, function: Function, ai_api: "AIAPI", **kwargs):
    curr_cmt_obj = ai_api._dec_interface.comments.get(function.addr, None)
    curr_cmt = curr_cmt_obj.comment + "\n\n" if curr_cmt_obj is not None else ""

    ai_api._dec_interface.comments[function.addr] = Comment(
        addr=function.addr,
        comment=curr_cmt + result,
        func_addr=function.addr
    )
```

Sources: [dailalib/api/litellm/prompts/prompt.py:168-194]()

### Adding New AI Backends

DAILA supports expanding to new AI capabilities. The VarBERT integration provides a template:

```mermaid
graph TD
    CreatePlugin["create_plugin()"]
    CheckAvailable["Check if available"]
    CreateAPI["Create API instance"]
    AddMenus["Add context menu actions"]
    InitInterface["Initialize with decompiler"]
    
    CreatePlugin --> CheckAvailable
    CheckAvailable --> |"If available"| CreateAPI
    CreateAPI --> AddMenus
    AddMenus --> InitInterface
```

Example of VarBERT integration:

```python
VARBERT_AVAILABLE = True
try:
    import varbert
except ImportError:
    VARBERT_AVAILABLE = False

var_api = None
if VARBERT_AVAILABLE:
    from varbert.api import VariableRenamingAPI
    var_api = VariableRenamingAPI(delay_init=True)
    
    # add context menu actions...
    
    # later initialize with decompiler interface
    if var_api is not None:
        var_api.init_decompiler_interface(decompiler_interface=deci)
```

Sources: [dailalib/__init__.py:39-55](), [dailalib/__init__.py:77-78]()

### Supporting Additional Decompilers

DAILA uses the `DecompilerInterface` abstraction to support multiple decompilers:

```mermaid
graph TD
    DI["DecompilerInterface"]
    Discover["discover()"]
    Adapter["Decompiler-specific Adapter"]
    UI["UI Integration"]
    
    DI --> Discover
    Discover --> Adapter
    Adapter --> UI
    
    subgraph "Supported Decompilers"
        IDA["IDA Pro"]
        Ghidra["Ghidra"]
        BinaryNinja["Binary Ninja"]
        AngrMgmt["angr-management"]
    end
    
    Adapter --> IDA
    Adapter --> Ghidra
    Adapter --> BinaryNinja
    Adapter --> AngrMgmt
```

To add support for a new decompiler:
1. Create a new adapter class in the libbs library that implements `DecompilerInterface`
2. Register it with the discovery system
3. Implement decompiler-specific UI integration

Sources: [dailalib/__init__.py:61-70]()

## Development Workflow

### Setting Up Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/mahaloz/DAILA.git
   cd DAILA
   ```

2. Install in development mode:
   ```bash
   pip install -e .
   # For full capabilities including VarBERT
   pip install -e .[full]
   ```

3. Configure API keys for the LLMs you'll be using

### Adding a New Feature: Step-by-Step

Here's how to add a new LLM-based feature:

1. Create a new prompt template file in the appropriate style directory

2. Define your new prompt in the API class:
   ```python
   my_new_prompt = Prompt(
       name="analyze_algorithm",
       template_name="analyze_algorithm",
       desc="Identify algorithm type",
       json_response=True,
       response_key="algorithm",
       gui_result_callback=Prompt.comment_function
   )
   ```

3. Register the prompt with the API

4. Add a context menu action:
   ```python
   gui_ctx_menu_actions["DAILA/LLM/analyze_algorithm"] = (
       "Identify algorithm type", 
       litellm_api.analyze_algorithm
   )
   ```

5. Test your feature in a supported decompiler

Sources: [dailalib/api/litellm/prompts/prompt.py:17-42](), [dailalib/__init__.py:26-28]()

### Testing Your Changes

Test your additions in each decompiler you want to support:

1. Load DAILA with your changes
2. Verify that your new feature appears in the context menu
3. Test with different inputs to ensure robust handling
4. Check the decompiler's console for errors or log messages

## Best Practices

1. **Follow consistent patterns**: Match the existing code organization and style
2. **Use type hints**: Improve code quality and IDE support
3. **Document your changes**: Add clear docstrings and comments
4. **Design focused prompts**: Create templates that give clear instructions to the LLM
5. **Handle errors gracefully**: Avoid crashing the decompiler plugin
6. **Test thoroughly**: Ensure compatibility with all supported decompilers

## Collaborative Development

When contributing to DAILA:

1. Fork the repository on GitHub
2. Create a feature branch for your changes
3. Submit a pull request with a clear description of your addition
4. Respond to code review feedback

For more detailed information about specific components, see:
- [LiteLLM API](#4.1) for details on the LLM integration
- [Prompt System](#4.2) for more about prompt templates
- [VarBERT Integration](#4.3) for ML-based variable renaming
- [Decompiler Integration](#5) for decompiler-specific details

---


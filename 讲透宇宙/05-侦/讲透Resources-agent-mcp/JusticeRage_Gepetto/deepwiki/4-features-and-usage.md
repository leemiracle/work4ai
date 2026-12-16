<!-- source: DeepWiki mcp.deepwiki.com · repo JusticeRage/Gepetto · page 4 Features and Usage · fetched 2026-11-16 -->

# Features and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/ida/handlers.py](gepetto/ida/handlers.py)
- [gepetto/ida/ui.py](gepetto/ida/ui.py)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This document provides a comprehensive overview of Gepetto's main features and how to use them within IDA Pro. It covers the core functionality, user interface options, and practical workflows for reverse engineering with LLM assistance.

For installation instructions, please refer to [Installation and Configuration](#2).

## User Interface and Access Methods

Gepetto provides multiple ways to access its features within IDA Pro:

### Context Menu

The most direct way to access Gepetto is through the context menu in the Pseudocode view:

1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Right-click anywhere in the decompiled code
4. Select one of the Gepetto options from the context menu

```mermaid
flowchart TD
    subgraph "IDA_Pro_UI"
        DecompView["Decompiler View"]
        ContextMenu["Context Menu"]
    end
    
    subgraph "Gepetto_Features"
        ExplainFunc["Explain function"]
        RenameVars["Rename variables"]
        GenCCode["Generate C Code"]
        GenPyCode["Generate Python Code"]
    end
    
    DecompView -->|"Right-click"| ContextMenu
    ContextMenu -->|"Select"| ExplainFunc
    ContextMenu -->|"Select"| RenameVars
    ContextMenu -->|"Select"| GenCCode
    ContextMenu -->|"Select"| GenPyCode
```

Sources: [gepetto/ida/ui.py:180-187]()

### Edit Menu

Gepetto features can also be accessed through the Edit menu:

1. Click on Edit in the IDA Pro menu bar
2. Navigate to the Gepetto submenu
3. Select the desired feature

The Edit menu also provides access to model selection, allowing you to switch between different LLM providers and models.

```mermaid
flowchart TD
    subgraph "IDA_Pro_Menu_Bar"
        EditMenu["Edit Menu"]
        GepettoMenu["Gepetto Submenu"]
        SelectModel["Select model"]
        ModelProviders["Model Providers"]
        ModelList["Available Models"]
    end
    
    subgraph "Gepetto_Features"
        ExplainFunc["Explain function"]
        RenameVars["Rename variables"]
        GenCCode["Generate C Code"]
        GenPyCode["Generate Python Code"]
    end
    
    EditMenu --> GepettoMenu
    GepettoMenu --> ExplainFunc
    GepettoMenu --> RenameVars
    GepettoMenu --> GenCCode
    GepettoMenu --> GenPyCode
    GepettoMenu --> SelectModel
    SelectModel --> ModelProviders
    ModelProviders --> ModelList
```

Sources: [gepetto/ida/ui.py:93-96](), [gepetto/ida/ui.py:147-162]()

### Hotkeys

Gepetto provides hotkeys for quick access to frequently used features:

| Feature | Hotkey |
|---------|--------|
| Explain function | Ctrl+Alt+G |
| Rename variables | Ctrl+Alt+R |
| Generate C Code | Ctrl+Alt+C |
| Generate Python Code | Ctrl+Alt+P |

Sources: [gepetto/ida/ui.py:48-91]()

### Command Line Interface

Gepetto provides a CLI interface that allows you to directly interact with the selected LLM:

1. Select "Gepetto" in the input bar at the bottom of IDA Pro
2. Type your question or prompt
3. Press Enter to send your query to the LLM

Sources: [gepetto/ida/ui.py:105](), [README.md:81-85]()

## Core Features

### Function Explanation

The function explanation feature uses the selected LLM to analyze a decompiled function and provide a human-readable explanation of its purpose and behavior.

**Usage**:
1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Either:
   - Right-click and select "Gepetto > Explain function" from the context menu
   - Use the hotkey Ctrl+Alt+G
   - Select "Edit > Gepetto > Explain function" from the menu bar

**Result**: The LLM will analyze the decompiled code and return an explanation, which is automatically added as a function comment in IDA Pro.

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant ExplainHandler as "ExplainHandler"
    participant Model as "Language Model"
    participant Callback as "comment_callback"
    
    User->>IDA: Select function
    User->>IDA: Press F5 (Decompile)
    User->>IDA: Ctrl+Alt+G or context menu
    IDA->>ExplainHandler: activate()
    ExplainHandler->>IDA: Get decompiled code
    ExplainHandler->>Model: query_model_async(...)
    Note over ExplainHandler,Model: Request sent to LLM
    Model-->>Callback: Response with explanation
    Callback->>IDA: Set function comment
    Callback->>IDA: Refresh view
    IDA-->>User: Display updated view with comment
```

Sources: [gepetto/ida/handlers.py:63-86](), [gepetto/ida/handlers.py:15-41]()

### Variable Renaming

The variable renaming feature analyzes a decompiled function and suggests more meaningful names for variables based on their usage and context.

**Usage**:
1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Either:
   - Right-click and select "Gepetto > Rename variables" from the context menu
   - Use the hotkey Ctrl+Alt+R
   - Select "Edit > Gepetto > Rename variables" from the menu bar

**Result**: The LLM will suggest better variable names, which are automatically applied to the decompiled view and IDA's database.

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant RenameHandler as "RenameHandler"
    participant Model as "Language Model"
    participant Callback as "rename_callback"
    
    User->>IDA: Select function
    User->>IDA: Press F5 (Decompile)
    User->>IDA: Ctrl+Alt+R or context menu
    IDA->>RenameHandler: activate()
    RenameHandler->>IDA: Get decompiled code
    RenameHandler->>Model: query_model_async(...)
    Note over RenameHandler,Model: Request JSON response format
    Model-->>Callback: JSON with old/new names
    Callback->>IDA: Rename variables
    Callback->>IDA: Update function comment
    Callback->>IDA: Refresh view
    IDA-->>User: Display updated variable names
```

Sources: [gepetto/ida/handlers.py:131-156](), [gepetto/ida/handlers.py:91-127]()

**Tip**: It's often more effective to use the "Explain function" feature first, and then use "Rename variables". This gives the LLM more context about the function's purpose, leading to better variable name suggestions.

### Code Generation

Gepetto provides two code generation features:

#### Generate C Code

This feature generates compilable C code based on the decompiled function, adding any necessary header files and structure definitions.

**Usage**:
1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Either:
   - Right-click and select "Gepetto > Generate C Code" from the context menu
   - Use the hotkey Ctrl+Alt+C
   - Select "Edit > Gepetto > Generate C Code" from the menu bar

**Result**: The LLM will generate C code, which is saved to a file named `<project_name>_<function_name>.c` in the current directory.

Sources: [gepetto/ida/handlers.py:184-222]()

#### Generate Python Code

This feature generates equivalent Python code for the decompiled function, including an example of how to call the function.

**Usage**:
1. Navigate to a function in IDA Pro
2. Open the decompiler view (Press F5)
3. Either:
   - Right-click and select "Gepetto > Generate Python Code" from the context menu
   - Use the hotkey Ctrl+Alt+P
   - Select "Edit > Gepetto > Generate Python Code" from the menu bar

**Result**: The LLM will generate Python code, which is saved to a file named `<project_name>_<function_name>.py` in the current directory.

Sources: [gepetto/ida/handlers.py:225-263]()

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant Handler as "GenerateCodeHandler"
    participant Model as "Language Model"
    participant Callback as "save_code_callback"
    participant FileSystem as "File System"
    
    User->>IDA: Select function
    User->>IDA: Press F5 (Decompile)
    User->>IDA: Select code generation option
    IDA->>Handler: activate()
    Handler->>IDA: Get decompiled code
    Handler->>Model: query_model_async(...)
    Model-->>Callback: Generated code
    Callback->>FileSystem: Save to file
    Callback->>IDA: Print confirmation
    IDA-->>User: Display confirmation message
```

Sources: [gepetto/ida/handlers.py:184-263]()

### Model Selection and Management

Gepetto supports multiple LLM providers and models, which can be selected through the Edit menu.

**Usage**:
1. Click on Edit in the IDA Pro menu bar
2. Navigate to Gepetto > Select model
3. Choose a provider (e.g., OpenAI, Azure OpenAI, Ollama)
4. Select a specific model from the provider's list

**Result**: The selected model becomes the active model for all Gepetto features.

```mermaid
classDiagram
    class LanguageModel {
        <<abstract>>
        +query_model_async()
        +get_menu_name()*
        +supported_models()*
        +is_configured_properly()*
    }
    
    class SwapModelHandler {
        -new_model
        -plugin
        +activate()
        +update()
    }
    
    class GepettoPlugin {
        -model_action_map
        +generate_model_select_menu()
        +bind_model_switch_action()
    }
    
    class Config {
        +model
        +update_config()
    }
    
    class ModelManager {
        +instantiate_model()
        +list_models()
    }
    
    GepettoPlugin --> SwapModelHandler : creates
    SwapModelHandler --> ModelManager : uses
    ModelManager --> LanguageModel : instantiates
    SwapModelHandler --> Config : updates
    Config --> LanguageModel : references
```

Sources: [gepetto/ida/handlers.py:160-181](), [gepetto/ida/ui.py:147-162](), [gepetto/models/kluster.py:1-67]()

## Feature Interaction and Workflow

For the best reverse engineering experience with Gepetto, consider the following workflow:

1. **Initial Analysis**: Use the "Explain function" feature to get a high-level understanding of the function's purpose and behavior.
2. **Improve Readability**: Use the "Rename variables" feature to make the decompiled code more readable with meaningful variable names.
3. **Further Analysis**: If needed, use the code generation features to create equivalent C or Python code for testing or further analysis.
4. **Direct Queries**: Use the CLI interface to ask specific questions about the function or related concepts.

```mermaid
graph TD
    subgraph "Analysis_Workflow"
        direction LR
        Start["Select Function"] --> Decompile["Decompile (F5)"]
        Decompile --> Explain["Explain Function\n(Ctrl+Alt+G)"]
        Explain --> Rename["Rename Variables\n(Ctrl+Alt+R)"]
        Rename --> GenerateCode["Generate Code\n(C or Python)"]
        GenerateCode --> CLI["Use CLI for\nSpecific Questions"]
        
        Explain -.-> CLI
        Rename -.-> CLI
    end
    
    subgraph "Code_Entities"
        ExplainHandler["ExplainHandler\n(handles explain action)"]
        RenameHandler["RenameHandler\n(handles rename action)"]
        GenerateCCodeHandler["GenerateCCodeHandler\n(handles C code generation)"]
        GeneratePythonCodeHandler["GeneratePythonCodeHandler\n(handles Python code generation)"]
        CLI_Module["gepetto/ida/cli.py\n(handles CLI interaction)"]
    end
    
    Explain --> ExplainHandler
    Rename --> RenameHandler
    GenerateCode --> GenerateCCodeHandler
    GenerateCode --> GeneratePythonCodeHandler
    CLI --> CLI_Module
```

Sources: [gepetto/ida/handlers.py:63-263](), [gepetto/ida/ui.py:1-188](), [README.md:70-97]()

## Best Practices and Tips

1. **Start with Function Explanation**: Always begin by getting an explanation of the function. This provides context that improves the results of other features.

2. **Iterative Renaming**: If you're not satisfied with the variable names suggested, you can run the "Rename variables" feature multiple times to get different suggestions.

3. **Model Selection**: Different models excel at different tasks:
   - For general-purpose use, GPT-4o is recommended for beginners
   - Local models through Ollama can be faster but may provide less detailed results
   - Specialized models may perform better for specific languages or domains

4. **Configuration**: Ensure your API keys are properly configured in `gepetto/config.ini` for the models you intend to use.

5. **Limitations**: Remember that while LLMs are powerful, they can still make mistakes. Always verify the results and use the plugin as an aid rather than relying on it entirely.

Sources: [README.md:1-129](), [gepetto/ida/handlers.py:1-263](), [gepetto/ida/ui.py:1-188]()

## Summary of Features

| Feature | Description | Access Method | Output |
|---------|-------------|---------------|--------|
| Explain Function | Get a human-readable explanation of what a function does | Context menu, Ctrl+Alt+G, Edit menu | Function comment |
| Rename Variables | Get better, more meaningful variable names | Context menu, Ctrl+Alt+R, Edit menu | Renamed variables in pseudocode |
| Generate C Code | Create compilable C code from the function | Context menu, Ctrl+Alt+C, Edit menu | `.c` file |
| Generate Python Code | Create equivalent Python code | Context menu, Ctrl+Alt+P, Edit menu | `.py` file |
| CLI Interface | Directly ask questions to the LLM | Input bar (select "Gepetto") | Console output |
| Model Selection | Switch between different LLM providers and models | Edit > Gepetto > Select model | Changes active model |

Sources: [README.md:70-97](), [gepetto/ida/handlers.py:1-263](), [gepetto/ida/ui.py:1-188]()

For more detailed information about specific features, please refer to the dedicated wiki pages:

- [Function Explanation](#4.1)
- [Variable Renaming](#4.2)
- [Code Generation](#4.3)
- [Model Selection and Management](#4.4)
- [Command Line Interface](#4.5)

---


<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/DAILA · page 7 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/binsync_plugin/__init__.py](dailalib/binsync_plugin/__init__.py)
- [dailalib/binsync_plugin/ai_bs_user.py](dailalib/binsync_plugin/ai_bs_user.py)
- [dailalib/binsync_plugin/openai_bs_user.py](dailalib/binsync_plugin/openai_bs_user.py)
- [dailalib/binsync_plugin/varmodel_bs_user.py](dailalib/binsync_plugin/varmodel_bs_user.py)

</details>



## Purpose and Scope

This document covers advanced features and integrations available in DAILA beyond its core functionality. The main focus of this page is on the BinSync integration, which enables collaborative reverse engineering with AI assistance. For information about core AI capabilities and basic decompiler integration, see [AI Capabilities](#6) and [Decompiler Integration](#5).

## BinSync Integration

### Overview

BinSync is a collaborative reverse engineering framework that allows multiple analysts to work simultaneously on the same binary. DAILA extends this capability by providing specialized AI users that can analyze code and suggest improvements automatically, working alongside human analysts in the BinSync environment.

```mermaid
graph TD
    subgraph "BinSync Framework"
        BSController["BSController"]
        GitClient["Git Client"]
        State["State Objects"]
    end
    
    subgraph "DAILA BinSync Integration"
        AIBSUser["AIBSUser Base Class"]
        OpenAIBSUser["OpenAIBSUser"]
        VARModelBSUser["VARModelBSUser"]
        add_ai_user_to_project["add_ai_user_to_project()"]
    end
    
    subgraph "DAILA Core"
        LiteLLMAIAPI["LiteLLMAIAPI"]
        VariableRenamingAPI["VariableRenamingAPI"]
    end
    
    AIBSUser --> BSController
    OpenAIBSUser --> AIBSUser
    VARModelBSUser --> AIBSUser
    
    add_ai_user_to_project --> OpenAIBSUser
    add_ai_user_to_project --> VARModelBSUser
    
    OpenAIBSUser --> LiteLLMAIAPI
    VARModelBSUser --> VariableRenamingAPI
    
    BSController --> GitClient
    BSController --> State
```

Sources: [dailalib/binsync_plugin/__init__.py](), [dailalib/binsync_plugin/ai_bs_user.py](), [dailalib/binsync_plugin/openai_bs_user.py](), [dailalib/binsync_plugin/varmodel_bs_user.py]()

### AI BinSync User Types

DAILA provides multiple types of AI users that can be added to a BinSync project:

| User Type | Class | Default Username | Purpose |
|-----------|-------|------------------|---------|
| Base AI User | `AIBSUser` | `ai_user` | Abstract base class for AI-powered BinSync users |
| OpenAI User | `OpenAIBSUser` | `chatgpt_user` | Uses OpenAI models for function renaming, source identification, summarization, etc. |
| VarBERT User | `VARModelBSUser` | `varmodel_user` | Specializes in variable renaming using VarBERT model |

Sources: [dailalib/binsync_plugin/ai_bs_user.py:26-30](), [dailalib/binsync_plugin/openai_bs_user.py:12-13](), [dailalib/binsync_plugin/varmodel_bs_user.py:10-11]()

## Using BinSync AI Users

### Adding an AI User to a Project

The main entry point for adding an AI user to a BinSync project is the `add_ai_user_to_project()` function:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AddFunc as "add_ai_user_to_project()"
    participant AIUser as "AI User Object"
    participant BinSync as "BinSync Controller"
    participant AI as "AI Backend"
    
    User->>AddFunc: "Call with params"
    
    alt headless mode
        AddFunc->>AddFunc: "_headlessly_add_ai_user()"
    else interactive mode
        alt model is GPT or None
            AddFunc->>AIUser: "Create OpenAIBSUser"
        else model is VARModel
            AddFunc->>AIUser: "Create VARModelBSUser"
        end
        
        AddFunc->>AIUser: "add_ai_user_to_project()"
        AIUser->>AIUser: "_collect_decompiled_functions()"
        AIUser->>BinSync: "get_state()"
        AIUser->>AIUser: "_query_and_commit_changes()"
        
        loop for each function
            AIUser->>AI: "Query AI for suggestions"
            AI-->>AIUser: "Return suggestions"
            AIUser->>BinSync: "commit_state()"
        end
        
        AIUser->>BinSync: "push()"
    end
```

Sources: [dailalib/binsync_plugin/__init__.py:11-34](), [dailalib/binsync_plugin/ai_bs_user.py:88-106]()

### Key Parameters

When adding an AI user to a project, you can customize its behavior with these parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `openai_api_key` | str | API key for OpenAI (or compatible) service |
| `binary_path` | Path | Path to the binary being analyzed |
| `bs_proj_path` | Path | Path to the BinSync project (optional) |
| `username` | str | Username for the AI user (defaults to type-specific default) |
| `base_on` | str | Username to base AI changes on (optional) |
| `headless` | bool | Whether to run in headless mode |
| `model` | str | Model to use (e.g., "gpt-4", "VARModel") |
| `range_str` | str | Range of addresses to analyze (format: "start-end") |

Sources: [dailalib/binsync_plugin/__init__.py:11-34](), [dailalib/binsync_plugin/ai_bs_user.py:31-44]()

## Implementation Details

### Function Analysis Process

The process of analyzing and improving functions through the BinSync AI integration follows these steps:

1. Collection of decompiled functions that meet size criteria
2. Filtering functions based on address range (if specified)
3. AI analysis of each function
4. Committing changes to the BinSync state
5. Pushing changes to the BinSync repository

```mermaid
flowchart TD
    Start["Add AI User to Project"] --> CollectFuncs["_collect_decompiled_functions()"]
    CollectFuncs --> FilterSize["Filter by Function Size"]
    FilterSize --> FilterRange["Filter by Address Range"]
    FilterRange --> Decompile["Decompile Functions"]
    Decompile --> QueryAI["Query AI for Each Function"]
    
    subgraph "AI Analysis"
        QueryAI --> RenameFunc["Rename Function"]
        QueryAI --> IDSource["Identify Source"]
        QueryAI --> Summarize["Summarize Function"]
        QueryAI --> RenameVars["Rename Variables"]
        QueryAI --> RetypeVars["Retype Variables"]
        QueryAI --> FindVulns["Find Vulnerabilities"]
    end
    
    RenameFunc & IDSource & Summarize & RenameVars & RetypeVars & FindVulns --> CommitState["Commit State to BinSync"]
    CommitState --> Push["Push Changes"]
```

Sources: [dailalib/binsync_plugin/ai_bs_user.py:109-154](), [dailalib/binsync_plugin/ai_bs_user.py:156-185]()

### OpenAI-Specific AI Commands

The `OpenAIBSUser` class implements the following AI commands for decompiled functions:

| Command | Description | Effect |
|---------|-------------|--------|
| `RENAME_FUNCS_CMD` | Suggests better function names | Updates function names in BinSync state |
| `ID_SOURCE_CMD` | Identifies potential source code origin | Adds comment with source information |
| `SUMMARIZE_CMD` | Summarizes function purpose | Adds comment with summary |
| `RENAME_VARS_CMD` | Suggests better variable names | Updates variable names in BinSync state |
| `RETYPE_VARS_CMD` | Suggests better variable types | Updates variable types in BinSync state |
| `FIND_VULN_CMD` | Identifies potential vulnerabilities | Adds comment with vulnerability information |

Sources: [dailalib/binsync_plugin/openai_bs_user.py:19-129]()

### VARModel-Specific Functionality

The `VARModelBSUser` class focuses specifically on variable renaming:

```mermaid
sequenceDiagram
    participant VARUser as "VARModelBSUser"
    participant VarAPI as "VariableRenamingAPI"
    participant State as "BinSync State"
    
    VARUser->>VarAPI: "predict_variable_names(decompilation, func)"
    VarAPI-->>VARUser: "Return updated_func"
    
    alt updated_func is not None
        VARUser->>VARUser: "Count changes"
        VARUser->>State: "set_function(updated_func)"
    end
```

Sources: [dailalib/binsync_plugin/varmodel_bs_user.py:10-40]()

## Headless Mode Operation

DAILA supports running the BinSync AI integration in headless mode, which is useful for automated processing without a GUI. This is implemented by spawning a separate Python process:

```mermaid
sequenceDiagram
    participant Caller as "Calling Code"
    participant HeadlessFunc as "_headlessly_add_ai_user()"
    participant Subprocess as "Python Subprocess"
    participant MainFunc as "_headless_main()"
    participant AddFunc as "add_ai_user_to_project()"
    
    Caller->>HeadlessFunc: "Call with parameters"
    HeadlessFunc->>HeadlessFunc: "Prepare command-line arguments"
    HeadlessFunc->>Subprocess: "Launch Python subprocess"
    Subprocess->>MainFunc: "Execute script with arguments"
    MainFunc->>AddFunc: "Call with parsed arguments"
    AddFunc-->>MainFunc: "Return"
    MainFunc-->>Subprocess: "Exit"
    Subprocess-->>HeadlessFunc: "Return subprocess handle"
    HeadlessFunc-->>Caller: "Return subprocess handle"
```

Sources: [dailalib/binsync_plugin/__init__.py:37-63](), [dailalib/binsync_plugin/__init__.py:66-85]()

## Implementation Considerations

### Function Size Limitations

The BinSync AI integration applies size filters to functions to ensure efficient processing:

- Minimum function size: 0xFF (255) bytes
- Maximum function size: 0xFFFF (65,535) bytes

Functions outside this range are skipped during analysis.

Sources: [dailalib/binsync_plugin/ai_bs_user.py:27-28](), [dailalib/binsync_plugin/ai_bs_user.py:164-165]()

### Token Length Management

For large functions, DAILA ensures that the decompiled code fits within token limits of the language models:

```python
decompiled_functions[func.addr] = (LiteLLMAIAPI.fit_decompilation_to_token_max(decompilation), func)
```

This uses the `fit_decompilation_to_token_max` method from the LiteLLMAIAPI to truncate or optimize decompiled code to fit within token limits.

Sources: [dailalib/binsync_plugin/ai_bs_user.py:151]()

### Batch Processing and Progress Updates

The integration supports progress tracking through callback functions and processes functions in batches to avoid overwhelming the BinSync repository with many small commits:

```python
update_amt_per_func = math.ceil(100 / len(valid_funcs))
callback_stub = self._progress_callback if self._progress_callback is not None else lambda x: x
for func_addr in tqdm(valid_funcs, desc=f"Decompiling {len(valid_funcs)} functions for analysis..."):
    # Function processing...
    callback_stub(update_amt_per_func)
```

The integration commits changes to the BinSync repository periodically during processing rather than waiting until all functions are processed.

Sources: [dailalib/binsync_plugin/ai_bs_user.py:127-183]()

---


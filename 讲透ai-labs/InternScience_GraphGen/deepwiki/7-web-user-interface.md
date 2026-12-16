<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 7 Web User Interface · fetched 2026-11-19 -->

# Web User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [webui/app.py](webui/app.py)
- [webui/base.py](webui/base.py)
- [webui/i18n.py](webui/i18n.py)
- [webui/translation.json](webui/translation.json)

</details>



The Web User Interface provides a browser-based entry point for GraphGen's data generation pipeline. It wraps the core GraphGen engine in a Gradio application that allows users to configure all pipeline parameters through form inputs, upload source documents, and download generated QA pairs without requiring command-line interaction. For information about the underlying pipeline execution, see [Engine and Ray Execution](#3.1). For details on the CLI interface, see [Getting Started](#2).

---

## Purpose and Scope

This document covers:

- The Gradio-based web application structure in `webui/app.py`
- Parameter handling through the `WebuiParams` dataclass
- Integration between the UI and the GraphGen engine
- The internationalization (i18n) system for multi-language support
- File upload, preview, and token counting utilities
- Output formatting and download mechanisms

This page focuses on the web interface layer. For details on the operators being configured (read, chunk, build_kg, etc.), see [Data Processing Pipeline](#4). For LLM configuration concepts, see [LLM Integration](#5).

**Sources:** [webui/app.py](), [webui/base.py](), [webui/i18n.py](), [README.md:162-170]()

---

## Architecture Overview

The web UI follows a three-tier architecture: the Gradio frontend captures user inputs, the `run_graphgen` function translates these inputs into a pipeline configuration, and the GraphGen engine executes the pipeline.

### UI Integration Architecture

```mermaid
graph TB
    subgraph "Gradio Frontend Layer"
        Browser["Browser Client"]
        GradioApp["gr.Blocks<br/>webui/app.py:227"]
        
        subgraph "UI Components"
            FileUpload["gr.File<br/>upload_file"]
            ModelConfig["Model Configuration<br/>synthesizer_url, api_key"]
            ChunkConfig["Split Config<br/>chunk_size, chunk_overlap"]
            PartitionConfig["Partition Config<br/>partition_method"]
            GenConfig["Generation Config<br/>mode, data_format"]
            OutputFile["gr.File<br/>output"]
        end
        
        LangBtn["gr.Radio<br/>lang_btn"]
        SubmitBtn["gr.Button<br/>submit_btn"]
    end
    
    subgraph "Parameter Translation Layer"
        WebuiParams["WebuiParams dataclass<br/>webui/base.py:6"]
        RunGraphGen["run_graphgen function<br/>webui/app.py:61"]
        SetupWorkspace["setup_workspace<br/>webui/utils.py"]
        EnvVarConfig["Environment Variable Setup<br/>SYNTHESIZER_*, TRAINEE_*"]
    end
    
    subgraph "Pipeline Construction"
        ConfigDict["config dict<br/>global_params + nodes"]
        NodesArray["nodes array<br/>read, chunk, build_kg, partition, generate"]
        EngineInit["Engine.__init__<br/>graphgen/engine.py"]
    end
    
    subgraph "Execution Layer"
        RayDataset["ray.data.from_items"]
        EngineExecute["Engine.execute<br/>graphgen/engine.py"]
        Operators["Operators Registry<br/>graphgen/operators"]
        ResultsDict["results dict"]
    end
    
    subgraph "Output Processing"
        TempFile["tempfile.NamedTemporaryFile"]
        JsonlOutput["output.jsonl"]
    end
    
    Browser --> GradioApp
    GradioApp --> FileUpload
    GradioApp --> ModelConfig
    GradioApp --> ChunkConfig
    GradioApp --> PartitionConfig
    GradioApp --> GenConfig
    GradioApp --> LangBtn
    
    SubmitBtn --> WebuiParams
    WebuiParams --> RunGraphGen
    RunGraphGen --> SetupWorkspace
    RunGraphGen --> EnvVarConfig
    RunGraphGen --> ConfigDict
    
    ConfigDict --> NodesArray
    NodesArray --> EngineInit
    
    EngineInit --> RayDataset
    RayDataset --> EngineExecute
    EngineExecute --> Operators
    Operators --> ResultsDict
    
    ResultsDict --> TempFile
    TempFile --> JsonlOutput
    JsonlOutput --> OutputFile
    OutputFile --> Browser
```

**Sources:** [webui/app.py:61-224](), [webui/base.py:6-37]()

---

## Application Structure

The main application is defined in `webui/app.py` as a Gradio Blocks context. The UI is organized into collapsible sections using `gr.Accordion` components.

### Main Application Components

| Component Type | Variable Name | Purpose | Lines |
|---|---|---|---|
| `gr.Blocks` | `demo` | Root application container | [227]() |
| `gr.Image` | Banner | GraphGen logo display | [229-237]() |
| `gr.Radio` | `lang_btn` | Language selector (en/zh) | [238-247]() |
| `gr.Checkbox` | `if_trainee_model` | Toggle trainee model usage | [277-279]() |
| `gr.Accordion` | Model Config | LLM endpoint configuration | [281]() |
| `gr.File` | `upload_file` | Source file upload | [335-340]() |
| `gr.Accordion` | Split Config | Text chunking parameters | [368]() |
| `gr.Accordion` | Quiz & Judge Config | Assessment configuration | [392-403]() |
| `gr.Accordion` | Partition Config | Graph partitioning settings | [404]() |
| `gr.Accordion` | Generation Config | QA generation mode | [522]() |
| `gr.Button` | `submit_btn` | Execute pipeline | [593]() |
| `gr.File` | `output` | Download generated QA | [587-591]() |

The application launches with `demo.launch(server_name="0.0.0.0", server_port=7860)` at [webui/app.py:688]().

**Sources:** [webui/app.py:227-688]()

---

## Parameter Configuration System

All user inputs are collected into a `WebuiParams` dataclass instance before being passed to `run_graphgen`. This provides type safety and clear documentation of all configurable parameters.

### WebuiParams Structure

```mermaid
classDiagram
    class WebuiParams {
        +bool if_trainee_model
        +Any upload_file
        +str tokenizer
        +str synthesizer_model
        +str synthesizer_url
        +str trainee_model
        +str trainee_url
        +str api_key
        +str trainee_api_key
        +int chunk_size
        +int chunk_overlap
        +int quiz_samples
        +str partition_method
        +int dfs_max_units
        +int bfs_max_units
        +int leiden_max_size
        +bool leiden_use_lcc
        +int leiden_random_seed
        +int ece_max_units
        +int ece_min_units
        +int ece_max_tokens
        +str ece_unit_sampling
        +str mode
        +str data_format
        +int rpm
        +int tpm
        +Any token_counter
    }
    
    class run_graphgen {
        <<function>>
        +run_graphgen(params: WebuiParams, progress)
    }
    
    class _get_partition_params {
        <<function>>
        +_get_partition_params(params: WebuiParams)
    }
    
    run_graphgen --> WebuiParams : consumes
    _get_partition_params --> WebuiParams : reads
```

### Parameter Groupings

The parameters are logically grouped by their role in the pipeline:

| Parameter Group | Parameters | Purpose |
|---|---|---|
| LLM Configuration | `synthesizer_model`, `synthesizer_url`, `api_key`, `trainee_model`, `trainee_url`, `trainee_api_key` | Configure model endpoints |
| File Input | `upload_file`, `tokenizer` | Specify input data and tokenizer |
| Chunking | `chunk_size`, `chunk_overlap` | Control text segmentation |
| Assessment | `if_trainee_model`, `quiz_samples` | Enable/configure quiz-judge pipeline |
| Partitioning | `partition_method`, `dfs_max_units`, `bfs_max_units`, `leiden_*`, `ece_*` | Configure graph partitioning algorithm |
| Generation | `mode`, `data_format` | Select QA generation strategy |
| Rate Limiting | `rpm`, `tpm` | API throttling configuration |

The `_get_partition_params` function at [webui/app.py:35-57]() extracts method-specific parameters based on the selected `partition_method`.

**Sources:** [webui/base.py:1-38](), [webui/app.py:35-57]()

---

## Backend Integration: run_graphgen Function

The `run_graphgen` function at [webui/app.py:61-224]() serves as the bridge between the Gradio UI and the GraphGen engine. It performs five key tasks:

### Workflow Stages

```mermaid
graph TB
    Start["run_graphgen invoked<br/>webui/app.py:61"]
    
    subgraph "Stage 1: Workspace Setup"
        SetupWS["setup_workspace<br/>webui/utils.py"]
        SetLogger["set_logger<br/>graphgen/utils.py"]
        CreateDirs["Create log_file, working_dir"]
    end
    
    subgraph "Stage 2: Environment Configuration"
        SetSynth["os.environ[SYNTHESIZER_*]<br/>app.py:69-75"]
        SetTrainee["os.environ[TRAINEE_*]<br/>app.py:77-81"]
        SetLimits["os.environ[RPM/TPM]<br/>app.py:73-74"]
    end
    
    subgraph "Stage 3: Pipeline DAG Construction"
        CreateNodes["nodes = []<br/>app.py:84"]
        AddRead["append read node<br/>app.py:85-93"]
        AddChunk["append chunk node<br/>app.py:94-104"]
        AddBuildKG["append build_kg node<br/>app.py:105-112"]
        AddQuizJudge["if trainee: append quiz, judge<br/>app.py:117-141"]
        AddPartition["append partition node<br/>app.py:144-155"]
        AddGenerate["append generate node<br/>app.py:158-171"]
        BuildConfig["config = {global_params, nodes}<br/>app.py:173-180"]
    end
    
    subgraph "Stage 4: Engine Execution"
        InitEngine["engine = Engine(config, operators)<br/>app.py:185"]
        InitDataset["ds = ray.data.from_items([])<br/>app.py:188"]
        Execute["results = engine.execute(ds)<br/>app.py:191"]
    end
    
    subgraph "Stage 5: Output Processing"
        ExtractResult["result_ds = results[generate]<br/>app.py:196"]
        CreateTemp["tempfile.NamedTemporaryFile<br/>app.py:199"]
        WriteJsonl["Write QA pairs to .jsonl<br/>app.py:203-206"]
        ReturnFile["return output_file<br/>app.py:213"]
    end
    
    Start --> SetupWS
    SetupWS --> SetLogger
    SetLogger --> CreateDirs
    
    CreateDirs --> SetSynth
    SetSynth --> SetTrainee
    SetTrainee --> SetLimits
    
    SetLimits --> CreateNodes
    CreateNodes --> AddRead
    AddRead --> AddChunk
    AddChunk --> AddBuildKG
    AddBuildKG --> AddQuizJudge
    AddQuizJudge --> AddPartition
    AddPartition --> AddGenerate
    AddGenerate --> BuildConfig
    
    BuildConfig --> InitEngine
    InitEngine --> InitDataset
    InitDataset --> Execute
    
    Execute --> ExtractResult
    ExtractResult --> CreateTemp
    CreateTemp --> WriteJsonl
    WriteJsonl --> ReturnFile
```

### Stage Details

**Stage 1: Workspace Setup** [webui/app.py:63-65]()
- Creates a timestamped working directory under `cache/`
- Initializes a log file for the pipeline execution
- Sets up the logger context for Ray actors

**Stage 2: Environment Configuration** [webui/app.py:67-81]()
- Maps UI parameters to environment variables that `init_llm` expects
- Configures synthesizer model: `SYNTHESIZER_BACKEND`, `SYNTHESIZER_MODEL`, `SYNTHESIZER_BASE_URL`, `SYNTHESIZER_API_KEY`
- Conditionally configures trainee model if `if_trainee_model` is True
- Sets rate limits: `RPM`, `TPM`, `TOKENIZER_MODEL`

**Stage 3: Pipeline DAG Construction** [webui/app.py:84-180]()
- Builds a list of node configurations representing the pipeline DAG
- Each node specifies: `id`, `op_name`, `type`, `dependencies`, `params`, `execution_params`
- Conditionally adds `quiz` and `judge` nodes when trainee model is enabled
- Uses `_get_partition_params` to extract method-specific partitioning parameters

**Stage 4: Engine Execution** [webui/app.py:182-191]()
- Instantiates `Engine` with the constructed config and operator registry
- Creates an empty Ray dataset as the pipeline starting point
- Calls `engine.execute(ds)` to run the entire pipeline

**Stage 5: Output Processing** [webui/app.py:193-213]()
- Extracts the `generate` node's output from the results dictionary
- Writes each QA pair as a JSON line to a temporary file
- Returns the file path for Gradio to offer as a download

**Sources:** [webui/app.py:61-224]()

---

## Internationalization System

The i18n system in `webui/i18n.py` enables the UI to support multiple languages without code duplication. It uses a custom `I18nString` class that defers string resolution until render time based on the user's selected language.

### I18n Architecture

```mermaid
graph TB
    subgraph "Translation Storage"
        TransFile["translation.json<br/>webui/translation.json"]
        TransDict["TranslateContext.dictionary<br/>{en: {}, zh: {}}"]
    end
    
    subgraph "String Marking"
        GettextFunc["gettext(key)<br/>webui/i18n.py:144"]
        I18nStr["I18nString instance<br/>webui/i18n.py:81"]
    end
    
    subgraph "UI Definition"
        GradioComp["gr.Component<br/>label=_(key)"]
        MarkdownText["gr.Markdown<br/>_(Title) + _(Intro)"]
    end
    
    subgraph "Context Management"
        TranslateCtx["Translate context manager<br/>webui/i18n.py:342"]
        LangBtn["lang_btn: gr.Radio<br/>app.py:238"]
        SessionLang["TranslateContext.lang_per_session<br/>{session_hash: lang}"]
    end
    
    subgraph "Runtime Resolution"
        RenderTime["Component render"]
        GetRequest["LocalContext.request.get()"]
        GetLang["get_current_language(request)"]
        LookupTrans["dictionary[lang][key]"]
        StrResult["Resolved string"]
    end
    
    TransFile --> TransDict
    TransDict --> TranslateCtx
    
    GettextFunc --> I18nStr
    I18nStr --> GradioComp
    I18nStr --> MarkdownText
    
    TranslateCtx --> LangBtn
    LangBtn --> SessionLang
    
    GradioComp --> RenderTime
    RenderTime --> GetRequest
    GetRequest --> GetLang
    GetLang --> SessionLang
    GetLang --> LookupTrans
    LookupTrans --> TransDict
    LookupTrans --> StrResult
```

### Key Components

**I18nString Class** [webui/i18n.py:81-142]()
- Extends `str` but defers string resolution to `__str__` method
- Stores the original key and looks up translation at render time
- Supports string concatenation via `__add__` and `__radd__`

**TranslateContext** [webui/i18n.py:34-78]()
- Static class managing available languages and translation dictionary
- Stores per-session language preference in `lang_per_session`
- Provides `get_current_language(request)` to resolve user's language

**Translate Context Manager** [webui/i18n.py:342-396]()
- Usage: `with Translate(translation_file, lang_btn, placeholder_langs=["en", "zh"]):`
- Loads translations from JSON or YAML file
- Auto-generates missing translation keys by scanning all `I18nString` instances
- Hooks into `block.load` and `lang.change` events to update all components

**gettext Function** [webui/i18n.py:144-148]()
- Wrapper that creates `I18nString` instances
- Imported as `_` for concise usage: `_("Upload File")`

### Translation File Structure

The `webui/translation.json` file contains nested dictionaries:

```json
{
  "en": {
    "Title": "# ✨Easy-to-use LLM Training Data Generation Framework✨\n\n",
    "Upload File": "Upload File",
    "Chunk Size": "chunk_size(Chunk Size)"
  },
  "zh": {
    "Title": "# ✨开箱即用的LLM训练数据生成框架✨\n\n",
    "Upload File": "上传文件",
    "Chunk Size": "chunk_size(分割大小)"
  }
}
```

The UI wraps the entire `gr.Blocks` context in a `Translate` context at [webui/app.py:267-273]():

```python
with Translate(
    os.path.join(root_dir, "webui", "translation.json"),
    lang_btn,
    placeholder_langs=["en", "zh"],
    persistant=False,
):
    lang_btn.render()
    gr.Markdown(value=_("Title") + _("Intro"))
    # ... rest of UI components
```

**Sources:** [webui/i18n.py:1-396](), [webui/translation.json:1-112](), [webui/app.py:267-273]()

---

## UI Component Details

### File Upload and Preview

The file upload component at [webui/app.py:335-352]() accepts `.txt`, `.json`, `.jsonl`, and `.csv` files. When a file is uploaded, three chained events trigger:

1. **File Preview** [webui/utils.py:preview_file]()
   - Reads file content and displays in `gr.Code` or `gr.DataFrame`
   - Switches visibility based on file type

2. **Token Counter Visibility** [webui/app.py:636]()
   - Shows the `token_counter` DataFrame

3. **Token Counting** [webui/utils.py:count_tokens]()
   - Uses tiktoken to count tokens in source file
   - Updates `token_counter` with estimated usage

```python
upload_file.change(
    preview_file, inputs=upload_file, outputs=[preview_code, preview_df]
).then(
    lambda x: gr.update(visible=True), inputs=upload_file, outputs=token_counter
).then(
    count_tokens,
    inputs=[upload_file, tokenizer, token_counter],
    outputs=token_counter,
)
```

### Dynamic Parameter Visibility

Several UI components have conditional visibility based on other selections:

**Trainee Model Components** [webui/app.py:609-618]()
- When `if_trainee_model` changes, toggles visibility of `trainee_url`, `trainee_model`, `trainee_api_key`, and `quiz_accordion`
- Also updates `ece_unit_sampling` choices to include `max_loss` and `min_loss` options

**Partition Method Parameters** [webui/app.py:504-520]()
- The `toggle_partition_params` function shows/hides parameter groups based on selected `partition_method`
- DFS shows `dfs_max_units`, BFS shows `bfs_max_units`, Leiden shows `leiden_*`, ECE shows `ece_*`

### Configuration Accordions

Each major configuration section is wrapped in a `gr.Accordion` with `open=False` by default:

| Accordion | Lines | Contains |
|---|---|---|
| Model Config | [281]() | `tokenizer`, `synthesizer_url`, `synthesizer_model`, `trainee_url`, `trainee_model`, `trainee_api_key` |
| Split Config | [368]() | `chunk_size`, `chunk_overlap` |
| Quiz & Judge Config | [392-403]() | `quiz_samples` (visible only if trainee enabled) |
| Partition Config | [404]() | `partition_method` and method-specific parameters |
| Generation Config | [522]() | `mode`, `data_format` |

**Sources:** [webui/app.py:281-546](), [webui/utils.py]()

---

## Pipeline Node Construction

The `run_graphgen` function dynamically builds a node list representing the pipeline DAG. Each node is a dictionary with specific keys.

### Node Structure

| Key | Type | Purpose |
|---|---|---|
| `id` | str | Unique identifier for the node |
| `op_name` | str | Name of operator to instantiate |
| `type` | str | Operator type: `source`, `map_batch`, `aggregate` |
| `dependencies` | list[str] | IDs of upstream nodes |
| `params` | dict | Operator-specific parameters |
| `execution_params` | dict | Ray execution settings (replicas, batch_size) |
| `save_output` | bool | Whether to save this node's output (only on `generate`) |

### Node Construction Examples

**Read Node** [webui/app.py:85-93]()
```python
{
    "id": "read",
    "op_name": "read",
    "type": "source",
    "dependencies": [],
    "params": {
        "input_path": [params.upload_file],
    },
}
```

**Build KG Node** [webui/app.py:105-112]()
```python
{
    "id": "build_kg",
    "op_name": "build_kg",
    "type": "map_batch",
    "dependencies": ["chunk"],
    "execution_params": {"replicas": 1, "batch_size": 128},
}
```

**Generate Node** [webui/app.py:158-171]()
```python
{
    "id": "generate",
    "op_name": "generate",
    "type": "map_batch",
    "dependencies": ["partition"],
    "save_output": True,
    "execution_params": {"replicas": 1, "batch_size": 128},
    "params": {
        "method": params.mode,
        "data_format": params.data_format,
    },
}
```

The conditional logic at [webui/app.py:117-141]() inserts `quiz` and `judge` nodes between `build_kg` and `partition` when `if_trainee_model` is True, updating `last_node_id` to track dependencies.

**Sources:** [webui/app.py:84-180]()

---

## Utility Functions

The `webui/utils.py` module (not fully provided but referenced in code) provides helper functions:

### Key Utilities

**setup_workspace** [webui/app.py:63]()
- Creates a timestamped subdirectory under `cache/`
- Returns `(log_file_path, working_dir_path)`
- Used to isolate each UI execution

**cleanup_workspace** [webui/app.py:224]()
- Deletes the working directory after execution
- Optional: can be disabled for debugging

**preview_file** [webui/app.py:634]()
- Reads uploaded file content
- Returns updates for `preview_code` (for text/json) or `preview_df` (for CSV)

**count_tokens** [webui/app.py:638-641]()
- Uses tiktoken with the specified tokenizer model
- Counts tokens in the uploaded file
- Updates the `token_counter` DataFrame with statistics

**test_api_connection** [webui/test_api.py, webui/app.py:596-607]()
- Validates LLM API connectivity
- Triggered by `test_connection_btn` click event
- Tests both synthesizer and trainee endpoints if enabled

**Sources:** [webui/app.py:19](), [webui/app.py:596-641]()

---

## Output Processing

After the pipeline completes, the `run_graphgen` function extracts results and formats them for download.

### Result Extraction Flow

```mermaid
graph LR
    EngineExecute["engine.execute(ds)<br/>returns results dict"]
    ExtractGen["results[generate]<br/>Ray Dataset"]
    IterRows["result_ds.iter_rows()<br/>iterate QA pairs"]
    TempFile["tempfile.NamedTemporaryFile<br/>mode=w, suffix=.jsonl"]
    WriteJson["json.dump(row, tmpfile)<br/>for each row"]
    ReturnPath["return tmpfile.name"]
    GradioFile["gr.File displays<br/>download link"]
    
    EngineExecute --> ExtractGen
    ExtractGen --> IterRows
    IterRows --> TempFile
    TempFile --> WriteJson
    WriteJson --> ReturnPath
    ReturnPath --> GradioFile
```

The output processing code at [webui/app.py:193-213]():

```python
if "generate" in results:
    result_ds = results["generate"]
    
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".jsonl", delete=False, encoding="utf-8"
    ) as tmpfile:
        for row in result_ds.iter_rows():
            json.dump(row, tmpfile, ensure_ascii=False)
            tmpfile.write("\n")
        output_file = tmpfile.name
else:
    raise gr.Error("Generation step failed to produce output.")

return output_file, params.token_counter
```

The `delete=False` parameter ensures the temporary file persists after the context manager exits, allowing Gradio to serve it for download. The file is written in JSONL format where each line is a complete QA pair JSON object.

**Sources:** [webui/app.py:193-213]()

---

## Error Handling and Cleanup

The `run_graphgen` function includes error handling and resource cleanup:

### Error Handling Pattern

```python
engine = None
try:
    # 4. Initialize and Run Engine
    engine = Engine(config, operators)
    ds = ray.data.from_items([])
    results = engine.execute(ds, output_dir=working_dir)
    # ... process results
except Exception as e:
    raise gr.Error(f"Error occurred: {str(e)}")
finally:
    if engine:
        del engine
    gc.collect()
    cleanup_workspace(working_dir)
```

This pattern at [webui/app.py:182-224]():
1. Catches any exception during pipeline execution
2. Wraps it in `gr.Error` for user-friendly display
3. Ensures engine deletion and garbage collection
4. Optionally cleans up the working directory

The `gc.collect()` call explicitly triggers Python garbage collection to free Ray actor resources.

**Sources:** [webui/app.py:182-224]()

---

## Launch Configuration

The application launches at [webui/app.py:686-688]():

```python
if __name__ == "__main__":
    demo.queue(api_open=False, default_concurrency_limit=2)
    demo.launch(server_name="0.0.0.0", server_port=7860, show_api=False)
```

**Configuration Details:**

| Parameter | Value | Purpose |
|---|---|---|
| `queue` | enabled | Handles multiple concurrent requests |
| `api_open` | False | Disables Gradio's REST API |
| `default_concurrency_limit` | 2 | Maximum 2 pipeline executions simultaneously |
| `server_name` | `"0.0.0.0"` | Listen on all network interfaces |
| `server_port` | 7860 | Default Gradio port |
| `show_api` | False | Hides API documentation page |

The concurrency limit prevents resource exhaustion when multiple users submit jobs. Each pipeline execution can be resource-intensive due to LLM API calls and graph processing.

**Sources:** [webui/app.py:686-688](), [README.md:162-170]()

---


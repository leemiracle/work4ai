<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · page 6 Repository Cards and Metadata · fetched 2026-11-22 -->

# Repository Cards and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/huggingface_hub/repocard.py](src/huggingface_hub/repocard.py)
- [src/huggingface_hub/repocard_data.py](src/huggingface_hub/repocard_data.py)
- [tests/test_repocard.py](tests/test_repocard.py)
- [tests/test_repocard_data.py](tests/test_repocard_data.py)

</details>



Repository cards are structured README.md files that contain both metadata (YAML front matter) and documentation (Markdown body). They provide essential information about models, datasets, and spaces on the Hugging Face Hub, including configuration, evaluation results, licensing, and usage instructions. This page documents the card system for creating, loading, validating, and publishing repository documentation.

For programmatic repository operations beyond cards (creating repos, uploading files, managing access), see [Repository Operations](#2.1). For ML framework integrations that automatically generate cards, see [ML Framework Integration](#5).

## Card Classes and Structure

The repository card system is organized around a base `RepoCard` class with specialized subclasses for different repository types. Each card consists of two parts: a YAML metadata block delimited by `---` markers and a Markdown content body.

```mermaid
classDiagram
    class RepoCard {
        +CardData data
        +str text
        +str content
        +card_data_class
        +default_template_path
        +str repo_type
        +__init__(content, ignore_metadata_errors)
        +load(repo_id_or_path, repo_type, token)
        +save(filepath)
        +validate(repo_type)
        +push_to_hub(repo_id, token, repo_type)
        +from_template(card_data, template_path)
    }
    
    class ModelCard {
        +ModelCardData data
        +card_data_class = ModelCardData
        +repo_type = "model"
        +from_template(card_data, template_path)
    }
    
    class DatasetCard {
        +DatasetCardData data
        +card_data_class = DatasetCardData
        +repo_type = "dataset"
        +from_template(card_data, template_path)
    }
    
    class SpaceCard {
        +SpaceCardData data
        +card_data_class = SpaceCardData
        +repo_type = "space"
    }
    
    RepoCard <|-- ModelCard
    RepoCard <|-- DatasetCard
    RepoCard <|-- SpaceCard
```

**Sources:** [src/huggingface_hub/repocard.py:37-41](), [src/huggingface_hub/repocard.py:333-336](), [src/huggingface_hub/repocard.py:414-417](), [src/huggingface_hub/repocard.py:479-482]()

### Card Content Structure

Each repository card has a structured format with metadata and content clearly separated:

```mermaid
graph TD
    Card["RepoCard"] --> YAML["YAML Metadata Block"]
    Card --> Body["Markdown Body"]
    
    YAML --> Delimiter1["--- (start delimiter)"]
    YAML --> Meta["CardData object<br/>language, license,<br/>tags, etc."]
    YAML --> Delimiter2["--- (end delimiter)"]
    
    Body --> Text["Free-form Markdown<br/>Documentation<br/>Examples<br/>Usage"]
    
    Meta --> Parse["REGEX_YAML_BLOCK<br/>regex parser"]
    Parse --> Dict["Python dict"]
    Dict --> CardDataClass["CardData subclass<br/>initialization"]
```

The `REGEX_YAML_BLOCK` pattern `^(\s*---(?:\r\n|\r|\n))([\S\s]*?)((?:\r\n|\r|\n)---[ \t]*(\r\n|\n|$))` extracts the metadata block from card content. The card's `content` property dynamically reconstructs the full file by combining `data.to_yaml()` and `text`.

**Sources:** [src/huggingface_hub/repocard.py:34](), [src/huggingface_hub/repocard.py:79-111]()

### RepoCard Base Class

The `RepoCard` class provides the foundation for all card types:

| Method | Purpose |
|--------|---------|
| `__init__(content, ignore_metadata_errors)` | Parse card content string into data and text |
| `load(repo_id_or_path, repo_type, token)` | Load card from Hub or local file path |
| `save(filepath)` | Write card to local file, preserving line endings |
| `validate(repo_type)` | Validate metadata against Hub schema |
| `push_to_hub(repo_id, token, repo_type, ...)` | Upload card to repository |
| `from_template(card_data, template_path, **kwargs)` | Generate card from Jinja2 template |

The `content` property setter automatically parses the YAML front matter and Markdown body, creating the appropriate `CardData` instance. Line ending detection via `_detect_line_ending()` preserves newline style (LF, CRLF, or CR) to avoid creating large diffs when saving.

**Sources:** [src/huggingface_hub/repocard.py:37-111](), [src/huggingface_hub/repocard.py:115-133](), [src/huggingface_hub/repocard.py:135-181]()

### ModelCard Specifics

`ModelCard` extends `RepoCard` for model repositories, with `ModelCardData` as its metadata class. It includes special handling for evaluation results through the `model-index` metadata field.

The default template is located at [src/huggingface_hub/templates/modelcard_template.md]().

**Sources:** [src/huggingface_hub/repocard.py:333-336](), [src/huggingface_hub/repocard.py:29]()

### DatasetCard Specifics

`DatasetCard` uses `DatasetCardData` for dataset-specific metadata fields.

The default template is at [src/huggingface_hub/templates/datasetcard_template.md]().

**Sources:** [src/huggingface_hub/repocard.py:414-417](), [src/huggingface_hub/repocard.py:30]()

### SpaceCard Specifics

`SpaceCard` uses `SpaceCardData` for Spaces configuration.

**Sources:** [src/huggingface_hub/repocard.py:479-482]()

## Metadata Data Classes

Metadata is structured using dataclass-based classes that provide dict-like behavior for flexibility while maintaining type safety.

```mermaid
classDiagram
    class CardData {
        +to_dict() dict
        +to_yaml(line_break, original_order) str
        +get(key, default) Any
        +pop(key, default) Any
        +__getitem__(key) Any
        +__setitem__(key, value)
        +__contains__(key) bool
        -_to_dict(data_dict)
    }
    
    class ModelCardData {
        +str base_model
        +list datasets
        +list~EvalResult~ eval_results
        +str language
        +str library_name
        +str license
        +list metrics
        +str model_name
        +str pipeline_tag
        +list tags
        -_to_dict(data_dict)
    }
    
    class DatasetCardData {
        +str annotations_creators
        +str language_creators
        +str language
        +str license
        +str multilinguality
        +str size_categories
        +str task_categories
        +dict train_eval_index
        +str pretty_name
        -_to_dict(data_dict)
    }
    
    class SpaceCardData {
        +str title
        +str sdk
        +str sdk_version
        +str app_file
        +int app_port
        +str license
        +list models
        +list datasets
        +list tags
    }
    
    class EvalResult {
        +str task_type
        +str dataset_type
        +str dataset_name
        +str metric_type
        +Any metric_value
        +str task_name
        +str dataset_config
        +str dataset_split
        +bool verified
        +str source_name
        +str source_url
        +unique_identifier tuple
        +is_equal_except_value(other) bool
    }
    
    CardData <|-- ModelCardData
    CardData <|-- DatasetCardData
    CardData <|-- SpaceCardData
    ModelCardData --> EvalResult
```

**Sources:** [src/huggingface_hub/repocard_data.py:12-162](), [src/huggingface_hub/repocard_data.py:164-246](), [src/huggingface_hub/repocard_data.py:265-392](), [src/huggingface_hub/repocard_data.py:394-472](), [src/huggingface_hub/repocard_data.py:474-552]()

### CardData Base Class

`CardData` behaves like a dictionary while maintaining structure. The `to_dict()` method removes `None` values at the top level and calls `_to_dict()` for subclass-specific transformations. The `to_yaml()` method uses `yaml_dump()` from utils and preserves field order if `original_order` is provided.

**Sources:** [src/huggingface_hub/repocard_data.py:164-246]()

### ModelCardData and Evaluation Results

`ModelCardData` includes special handling for evaluation results:

```mermaid
graph LR
    ModelCardData["ModelCardData"] --> EvalResults["eval_results<br/>list[EvalResult]"]
    ModelCardData --> ModelName["model_name<br/>str"]
    
    EvalResults --> ToDictTransform["_to_dict()<br/>transformation"]
    ModelName --> ToDictTransform
    
    ToDictTransform --> ModelIndex["model-index<br/>(YAML field)"]
    
    ModelIndex --> Structure["list[dict]<br/>name: model_name<br/>results: [...]"]
    
    EvalResult["EvalResult"] --> TaskInfo["task_type<br/>dataset_type<br/>metric_type<br/>metric_value"]
    EvalResult --> Optional["Optional fields<br/>verified<br/>source_name<br/>source_url"]
```

The `eval_results` field stores evaluation data as `EvalResult` objects but exports to the `model-index` format in YAML through `eval_results_to_model_index()`. When loading, `model_index_to_eval_results()` converts the YAML structure back to `EvalResult` objects.

**Sources:** [src/huggingface_hub/repocard_data.py:265-392](), [src/huggingface_hub/repocard_data.py:555-676]()

### EvalResult Structure

`EvalResult` represents a single evaluation metric. The `unique_identifier` property returns a tuple that uniquely identifies an evaluation. The `is_equal_except_value()` method checks if two results represent the same metric but with a different value.

**Sources:** [src/huggingface_hub/repocard_data.py:12-162]()

## Loading and Saving Cards

```mermaid
graph TB
    subgraph "Load Operations"
        LoadInput["Input:<br/>repo_id or file path"]
        LoadInput --> CheckPath{"Is file path?"}
        CheckPath -->|Yes| LoadFile["Load from<br/>local file"]
        CheckPath -->|No| LoadHub["hf_hub_download()<br/>REPOCARD_NAME"]
        LoadHub --> LoadFile
        LoadFile --> Parse["Parse content:<br/>REGEX_YAML_BLOCK"]
        Parse --> CreateCard["RepoCard(content)"]
    end
    
    subgraph "Save Operations"
        SaveInput["RepoCard instance"]
        SaveInput --> DetectLineEnding["_detect_line_ending()<br/>preserve \\n or \\r\\n"]
        DetectLineEnding --> WriteFile["Write to file<br/>with newline=''"]
    end
    
    subgraph "Push Operations"
        PushInput["card.push_to_hub()"]
        PushInput --> Validate["validate()<br/>POST /api/validate-yaml"]
        Validate --> TempFile["SoftTemporaryDirectory"]
        TempFile --> Upload["upload_file()<br/>README.md"]
    end
```

**Sources:** [src/huggingface_hub/repocard.py:115-133](), [src/huggingface_hub/repocard.py:135-181]()

### Loading Cards from Hub or Files

The `load()` class method handles both local files and Hub repositories. The loading process involves checking if the input is a file path, downloading the README.md if it's a Hub repo, reading the file content, and then passing it to `RepoCard.__init__()` for parsing.

**Sources:** [src/huggingface_hub/repocard.py:135-181]()

### Saving Cards Locally

The `save()` method writes cards to disk while preserving line endings. The `_detect_line_ending()` function analyzes content to determine if it uses LF (`\n`), CRLF (`\r\n`), or CR (`\r`). The file is opened with `newline=""` to prevent Python from modifying line endings.

**Sources:** [src/huggingface_hub/repocard.py:115-133]()

### Validating and Publishing Cards

Cards are validated against Hub schemas before publishing. The `validate()` method constructs a request body and POSTs it to the Hub's validation API. `push_to_hub()` first validates the card, then creates a temporary file and uses `upload_file()` to upload README.md.

**Sources:** [src/huggingface_hub/repocard.py:189-225](), [src/huggingface_hub/repocard.py:226-287]()

## Template-Based Card Generation

Cards can be generated from Jinja2 templates with dynamic content:

```mermaid
graph LR
    Input["CardData + kwargs"] --> Template["Jinja2 Template"]
    Template --> TemplatePath["template_path or<br/>default_template_path"]
    
    CardData["CardData.to_dict()"] --> MergeKwargs["Merge with kwargs<br/>(kwargs take priority)"]
    MergeKwargs --> Render["template.render()"]
    
    Render --> Content["Rendered content<br/>with metadata"]
    Content --> CreateCard["RepoCard(content)"]
```

**Sources:** [src/huggingface_hub/repocard.py:289-331]()

### Using from_template

The `from_template()` class method generates cards. The process involves converting `card_data` to a dictionary and merging it with `template_kwargs`, loading the template from a path or string, rendering the template with the merged variables, and returning a new card instance.

**Sources:** [src/huggingface_hub/repocard.py:289-331]()

### Default Templates

Default templates are stored in [src/huggingface_hub/templates/]() and include `modelcard_template.md` and `datasetcard_template.md`. These templates use Jinja2 syntax and have access to `card_data` (as a YAML string) and all `CardData` fields as variables, plus any additional keyword arguments passed to `from_template()`.

**Sources:** [src/huggingface_hub/repocard.py:29-30]()

## Metadata Management Functions

The module provides standalone functions for metadata operations without full card loading:

```mermaid
graph TB
    subgraph "metadata_load"
        LoadPath["Path to README.md"] --> ReadContent["Read file content"]
        ReadContent --> Extract["REGEX_YAML_BLOCK.search()"]
        Extract --> ParseYAML["yaml.safe_load()"]
        ParseYAML --> ReturnDict["Return dict or None"]
    end
    
    subgraph "metadata_save"
        SavePath["Path + data dict"] --> DetectNL["Detect line breaks"]
        DetectNL --> DumpYAML["yaml_dump(data)"]
        DumpYAML --> ReplaceBlock["Replace YAML block<br/>or prepend"]
        ReplaceBlock --> WriteFile["Write with preserved<br/>line endings"]
    end
    
    subgraph "metadata_update"
        UpdateRepo["repo_id + metadata"] --> LoadCard["Load or create card"]
        LoadCard --> MergeData["Merge metadata<br/>handle eval_results"]
        MergeData --> PushCard["card.push_to_hub()"]
    end
```

**Sources:** [src/huggingface_hub/repocard.py:506-549](), [src/huggingface_hub/repocard.py:679-826]()

### metadata_load and metadata_save

`metadata_load()` extracts the YAML block using regex and parses it with `yaml.safe_load()`. It returns `None` if no metadata block is found or if the block is empty. `metadata_save()` preserves existing content while replacing or adding the YAML block. It detects line endings from the existing file and uses them when writing.

**Sources:** [src/huggingface_hub/repocard.py:506-549]()

### metadata_update

`metadata_update()` modifies metadata in a Hub repository. It loads an existing card or creates a new one, merges the provided metadata (with special handling for `model-index`), and then pushes the updated card to the Hub.

**Sources:** [src/huggingface_hub/repocard.py:679-826]()

### metadata_eval_result

This is a convenience wrapper around creating an `EvalResult` and converting it to model-index format with `eval_results_to_model_index()`.

**Sources:** [src/huggingface_hub/repocard.py:551-676]()

## Evaluation Results and Model Index

The model-index system connects model cards to leaderboards like Papers With Code. For details, see [Evaluation Results and model-index](#6.2).

```mermaid
graph TB
    subgraph "EvalResult Objects (Python)"
        ER1["EvalResult<br/>task: text-classification<br/>dataset: glue<br/>metric: accuracy=0.95"]
        ER2["EvalResult<br/>task: text-classification<br/>dataset: glue<br/>metric: f1=0.93"]
        ModelName["model_name: 'my-model'"]
    end
    
    subgraph "Transformation"
        ToModelIndex["eval_results_to_model_index()"]
        FromModelIndex["model_index_to_eval_results()"]
    end
    
    subgraph "model-index Format (YAML)"
        MI["model-index:<br/>- name: my-model<br/>  results:<br/>  - task: {...}<br/>    dataset: {...}<br/>    metrics: [{...}, {...}]"]
    end
    
    ER1 --> ToModelIndex
    ER2 --> ToModelIndex
    ModelName --> ToModelIndex
    ToModelIndex --> MI
    MI --> FromModelIndex
    FromModelIndex --> ER1
    FromModelIndex --> ER2
```

**Sources:** [src/huggingface_hub/repocard_data.py:555-676]()

### Converting Between Formats

The conversion functions `eval_results_to_model_index()` and `model_index_to_eval_results()` handle the transformation between Python `EvalResult` objects and the YAML `model-index` structure. This includes flattening/unflattening nested structures, mapping field names, and preserving optional fields.

**Sources:** [src/huggingface_hub/repocard_data.py:555-676]()

### Evaluation Result Deduplication

When updating cards with new evaluation results, the system checks for duplicates using `is_equal_except_value()`. This method compares all fields except `metric_value` and `verify_token` to allow updating metric values while preventing accidental duplicates.

**Sources:** [src/huggingface_hub/repocard.py:790-806](), [src/huggingface_hub/repocard_data.py:145-156]()

## Error Handling and Edge Cases

### Metadata Parsing Errors

When `ignore_metadata_errors=False` (default), parsing errors raise exceptions, for example, if the metadata block is not a dictionary or if the `model-index` is invalid. With `ignore_metadata_errors=True`, errors are logged as warnings, and problematic fields are skipped.

**Sources:** [src/huggingface_hub/repocard.py:42-111]()

### Missing Cards

When updating metadata on a repository without a `README.md`, for models and datasets, a default card is created. However, for spaces, a `ValueError` is raised because Spaces are expected to have an SDK-specific `README.md` generated by the Hub.

**Sources:** [src/huggingface_hub/repocard.py:762-770]()

### Line Ending Preservation

The system detects and preserves line endings to avoid large diffs. The `_detect_line_ending()` function analyzes content to determine the line ending style (LF, CRLF, or CR). Files are opened with `newline=""` to prevent Python from normalizing line endings, and the detected line break is used when writing YAML via `yaml_dump(line_break=line_break)`.

**Sources:** [src/huggingface_hub/repocard.py:80-83]()

---


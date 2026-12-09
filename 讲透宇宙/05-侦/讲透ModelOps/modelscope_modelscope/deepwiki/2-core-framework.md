<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 2 Core Framework · fetched 2026-11-28 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/fileio/__init__.py](modelscope/fileio/__init__.py)
- [modelscope/fileio/file.py](modelscope/fileio/file.py)
- [modelscope/hub/deploy.py](modelscope/hub/deploy.py)
- [modelscope/metainfo.py](modelscope/metainfo.py)
- [modelscope/metrics/loss_metric.py](modelscope/metrics/loss_metric.py)
- [modelscope/metrics/prediction_saving_wrapper.py](modelscope/metrics/prediction_saving_wrapper.py)
- [modelscope/models/cv/__init__.py](modelscope/models/cv/__init__.py)
- [modelscope/models/cv/robust_image_classification/__init__.py](modelscope/models/cv/robust_image_classification/__init__.py)
- [modelscope/models/cv/robust_image_classification/easyrobust_model.py](modelscope/models/cv/robust_image_classification/easyrobust_model.py)
- [modelscope/models/nlp/__init__.py](modelscope/models/nlp/__init__.py)
- [modelscope/models/nlp/heads/token_classification_head.py](modelscope/models/nlp/heads/token_classification_head.py)
- [modelscope/models/nlp/task_models/__init__.py](modelscope/models/nlp/task_models/__init__.py)
- [modelscope/models/nlp/task_models/token_classification.py](modelscope/models/nlp/task_models/token_classification.py)
- [modelscope/outputs/outputs.py](modelscope/outputs/outputs.py)
- [modelscope/pipeline_inputs.py](modelscope/pipeline_inputs.py)
- [modelscope/pipelines/builder.py](modelscope/pipelines/builder.py)
- [modelscope/pipelines/cv/__init__.py](modelscope/pipelines/cv/__init__.py)
- [modelscope/pipelines/nlp/__init__.py](modelscope/pipelines/nlp/__init__.py)
- [modelscope/pipelines/nlp/token_classification_pipeline.py](modelscope/pipelines/nlp/token_classification_pipeline.py)
- [modelscope/preprocessors/__init__.py](modelscope/preprocessors/__init__.py)
- [modelscope/preprocessors/nlp/__init__.py](modelscope/preprocessors/nlp/__init__.py)
- [modelscope/preprocessors/nlp/text_classification_preprocessor.py](modelscope/preprocessors/nlp/text_classification_preprocessor.py)
- [modelscope/preprocessors/nlp/token_classification_preprocessor.py](modelscope/preprocessors/nlp/token_classification_preprocessor.py)
- [modelscope/utils/ast_utils.py](modelscope/utils/ast_utils.py)
- [modelscope/utils/constant.py](modelscope/utils/constant.py)
- [modelscope/utils/cv/image_utils.py](modelscope/utils/cv/image_utils.py)
- [modelscope/utils/plugins.py](modelscope/utils/plugins.py)
- [requirements/cv.txt](requirements/cv.txt)
- [tests/models/test_model_base.py](tests/models/test_model_base.py)
- [tests/pipelines/plugin_remote_pipelines/__init__.py](tests/pipelines/plugin_remote_pipelines/__init__.py)
- [tests/pipelines/plugin_remote_pipelines/configuration.json](tests/pipelines/plugin_remote_pipelines/configuration.json)
- [tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py](tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py)
- [tests/pipelines/plugin_remote_pipelines/test_plugin_model.py](tests/pipelines/plugin_remote_pipelines/test_plugin_model.py)
- [tests/pipelines/test_multilingual_named_entity_recognition.py](tests/pipelines/test_multilingual_named_entity_recognition.py)
- [tests/pipelines/test_multilingual_word_segmentation.py](tests/pipelines/test_multilingual_word_segmentation.py)
- [tests/pipelines/test_named_entity_recognition.py](tests/pipelines/test_named_entity_recognition.py)
- [tests/pipelines/test_part_of_speech.py](tests/pipelines/test_part_of_speech.py)
- [tests/run_config.yaml](tests/run_config.yaml)
- [tests/trainers/test_finetune_token_classification.py](tests/trainers/test_finetune_token_classification.py)
- [tests/utils/test_ast.py](tests/utils/test_ast.py)
- [tests/utils/test_plugin.py](tests/utils/test_plugin.py)

</details>



The Core Framework provides the foundational architecture that enables ModelScope's unified interface across 200+ AI tasks spanning computer vision, natural language processing, audio processing, and multi-modal applications. This framework implements a registry-based component discovery system, task-driven pipeline abstraction, and extensible plugin architecture that allows dynamic loading and execution of AI models.

For information about specific pipeline implementations, see [Pipeline System](#2.2). For details about training infrastructure, see [Training System](#5). For dataset management, see [Dataset System](#4).

## Task and Field Organization

ModelScope organizes AI capabilities through a hierarchical task taxonomy that maps natural language task descriptions to concrete code implementations. The system defines **Fields** as top-level categories and **Tasks** as specific AI capabilities within those fields.

```mermaid
graph TD
    Fields["Fields Class"] --> CV["Fields.cv"]
    Fields --> NLP["Fields.nlp"] 
    Fields --> Audio["Fields.audio"]
    Fields --> MM["Fields.multi_modal"]
    Fields --> Science["Fields.science"]
    
    CV --> CVTasks["CVTasks Class"]
    NLP --> NLPTasks["NLPTasks Class"]
    Audio --> AudioTasks["AudioTasks Class"]
    MM --> MultiModalTasks["MultiModalTasks Class"]
    Science --> ScienceTasks["ScienceTasks Class"]
    
    CVTasks --> CVTask1["Tasks.image_classification"]
    CVTasks --> CVTask2["Tasks.object_detection"]
    CVTasks --> CVTask3["Tasks.face_detection"]
    
    NLPTasks --> NLPTask1["Tasks.text_generation"]
    NLPTasks --> NLPTask2["Tasks.named_entity_recognition"]
    NLPTasks --> NLPTask3["Tasks.sentiment_classification"]
    
    AudioTasks --> AudioTask1["Tasks.auto_speech_recognition"]
    AudioTasks --> AudioTask2["Tasks.text_to_speech"]
    
    MultiModalTasks --> MMTask1["Tasks.image_captioning"]
    MultiModalTasks --> MMTask2["Tasks.visual_question_answering"]
```

**Sources:** [modelscope/utils/constant.py:6-364]()

The `Tasks` class aggregates all task definitions and provides reverse mapping functionality through `find_field_by_task()` to determine which field a specific task belongs to. This enables the framework to route requests appropriately and apply field-specific processing logic.

## Registry System Architecture

The Core Framework implements a registry-based architecture where components are dynamically discovered and registered through decorators. Four primary registries manage different component types:

```mermaid
graph TB
    subgraph "Registry Infrastructure"
        Registry["Registry Class<br/>utils.registry"]
        BuildCfg["build_from_cfg()"]
    end
    
    subgraph "Component Registries"
        PIPELINES["PIPELINES Registry<br/>pipelines.builder:21"]
        MODELS["MODELS Registry<br/>models.builder"]
        PREPROCESSORS["PREPROCESSORS Registry<br/>preprocessors.builder"]
        HEADS["HEADS Registry<br/>models.builder"]
    end
    
    subgraph "Registration Decorators"
        PipelineReg["@PIPELINES.register_module()"]
        ModelReg["@MODELS.register_module()"]
        PreprocReg["@PREPROCESSORS.register_module()"]
        HeadReg["@HEADS.register_module()"]
    end
    
    subgraph "Component Implementations"
        TokenPipeline["TokenClassificationPipeline"]
        BertModel["BertForSequenceClassification"]
        TokenPreproc["TokenClassificationTransformersPreprocessor"]
        TokenHead["TokenClassificationHead"]
    end
    
    Registry --> PIPELINES
    Registry --> MODELS
    Registry --> PREPROCESSORS
    Registry --> HEADS
    
    PIPELINES --> PipelineReg
    MODELS --> ModelReg
    PREPROCESSORS --> PreprocReg
    HEADS --> HeadReg
    
    PipelineReg --> TokenPipeline
    ModelReg --> BertModel
    PreprocReg --> TokenPreproc
    HeadReg --> TokenHead
    
    BuildCfg --> PIPELINES
    BuildCfg --> MODELS
    BuildCfg --> PREPROCESSORS
    BuildCfg --> HEADS
```

**Sources:** [modelscope/pipelines/builder.py:21](), [modelscope/utils/registry.py](), [modelscope/pipelines/nlp/token_classification_pipeline.py:22-29]()

Components register themselves using task-specific decorators. For example, `TokenClassificationPipeline` registers for multiple tasks:

```python
@PIPELINES.register_module(Tasks.token_classification, module_name=Pipelines.token_classification)
@PIPELINES.register_module(Tasks.named_entity_recognition, module_name=Pipelines.named_entity_recognition)
```

The registry system supports task-specific routing where the same component class can handle multiple related tasks with different configurations.

## Component Discovery Mechanisms

ModelScope employs AST (Abstract Syntax Tree) scanning to automatically discover and index components across the codebase. The `FilesAstScanning` class performs static analysis to extract registration information without importing modules.

```mermaid
graph LR
    subgraph "Discovery Process"
        ASTScan["FilesAstScanning<br/>ast_utils.py"]
        PluginScan["Plugin Discovery<br/>plugins.py"]
        ModuleImport["Dynamic Import<br/>import_module_and_submodules()"]
    end
    
    subgraph "Scan Targets"
        Models["models/"]
        Pipelines["pipelines/"]
        Preprocessors["preprocessors/"]
        Trainers["trainers/"]
        Plugins["External Plugins"]
    end
    
    subgraph "Registration Data"
        Decorators["@register_module decorators"]
        Imports["Import statements"]
        Classes["Class definitions"]
        Requirements["Requirements"]
    end
    
    subgraph "Index Storage"
        IndexFile["ast_indexer cache"]
        Registry["Runtime Registry"]
    end
    
    ASTScan --> Models
    ASTScan --> Pipelines
    ASTScan --> Preprocessors
    ASTScan --> Trainers
    
    PluginScan --> Plugins
    
    Models --> Decorators
    Pipelines --> Decorators
    Preprocessors --> Decorators
    
    Decorators --> IndexFile
    Imports --> IndexFile
    Classes --> IndexFile
    Requirements --> IndexFile
    
    ModuleImport --> Registry
    IndexFile --> Registry
```

**Sources:** [modelscope/utils/ast_utils.py:68-485](), [modelscope/utils/plugins.py:225-258]()

The AST scanner creates a cached index of all components, avoiding the need to import every module during startup. This index includes:
- Decorator metadata with task mappings
- Import dependency graphs  
- Class and function definitions
- Plugin requirements

## Pipeline Factory System

The `pipeline()` factory function serves as the primary entry point, implementing a sophisticated resolution mechanism to instantiate appropriate components based on task and model specifications.

```mermaid
graph TD
    subgraph "Pipeline Factory"
        PipelineFunc["pipeline() function<br/>builder.py:72"]
        BuildPipeline["build_pipeline()<br/>builder.py:57"]
        ConfigDict["ConfigDict"]
    end
    
    subgraph "Resolution Logic"
        TaskCheck{"Task specified?"}
        ModelCheck{"Model specified?"}
        ConfigRead["read_config()<br/>utils.hub"]
        DefaultModel["get_default_pipeline_info()<br/>builder.py:240"]
        NormalizeModel["normalize_model_input()<br/>builder.py:25"]
    end
    
    subgraph "Configuration Sources"
        ModelConfig["Model configuration.json"]
        DefaultMapping["DEFAULT_MODEL_FOR_PIPELINE<br/>metainfo.py:630"]
        UserArgs["User arguments"]
    end
    
    subgraph "Component Loading"
        ModelLoad["Model.from_pretrained()"]
        PreprocLoad["Preprocessor.from_pretrained()"]
        RegistryLookup["Registry lookup"]
    end
    
    PipelineFunc --> TaskCheck
    TaskCheck -->|Yes| ModelCheck
    ModelCheck -->|Yes| ConfigRead
    ModelCheck -->|No| DefaultModel
    ConfigRead --> ModelConfig
    DefaultModel --> DefaultMapping
    
    ConfigRead --> NormalizeModel
    DefaultModel --> NormalizeModel
    NormalizeModel --> ModelLoad
    NormalizeModel --> PreprocLoad
    
    ModelLoad --> BuildPipeline
    PreprocLoad --> BuildPipeline
    UserArgs --> ConfigDict
    BuildPipeline --> ConfigDict
    ConfigDict --> RegistryLookup
```

**Sources:** [modelscope/pipelines/builder.py:72-218](), [modelscope/metainfo.py:630-1120]()

The resolution process follows this priority order:
1. Explicit pipeline configuration from model's `configuration.json`
2. Task-specific defaults from `DEFAULT_MODEL_FOR_PIPELINE` mapping
3. Dynamic model download if model ID is specified
4. Fallback to HuggingFace transformers for unrecognized models

## Input and Output Schema System

ModelScope defines standardized input and output schemas that enable type validation and automatic API generation across all tasks.

| Schema Component | Purpose | Key Classes |
|------------------|---------|-------------|
| **Input Types** | Validate pipeline inputs | `InputType`, `INPUT_TYPE`, `TASK_INPUTS` |
| **Output Keys** | Standardize result formats | `OutputKeys`, `OutputTypes`, `TASK_OUTPUTS` |
| **Type Checking** | Runtime validation | `check_input_type()` |

```mermaid
graph LR
    subgraph "Input Schema"
        InputKeys["InputKeys<br/>IMAGE, TEXT, VIDEO"]
        InputType["InputType<br/>IMAGE, TEXT, AUDIO, etc."]
        TaskInputs["TASK_INPUTS<br/>Task → Input mapping"]
    end
    
    subgraph "Output Schema"
        OutputKeys["OutputKeys<br/>BOXES, LABELS, TEXT, etc."]
        OutputTypes["OutputTypes<br/>Type specifications"]
        TaskOutputs["TASK_OUTPUTS<br/>Task → Output mapping"]
    end
    
    subgraph "Validation"
        CheckInput["check_input_type()"]
        TypeSchema["INPUT_TYPE_SCHEMA"]
        OutputSchema["OutputTypeSchema"]
    end
    
    TaskInputs --> InputType
    InputType --> CheckInput
    TaskInputs --> TypeSchema
    
    TaskOutputs --> OutputKeys
    OutputKeys --> OutputTypes
    OutputTypes --> OutputSchema
```

**Sources:** [modelscope/pipeline_inputs.py:9-553](), [modelscope/outputs/outputs.py:12-444]()

The schema system supports complex input patterns including single values, tuples, dictionaries, and lists of alternatives. For example, `Tasks.text_classification` accepts:
- Single text string
- Tuple of two text strings  
- Dictionary with `text` and `text2` keys

## Plugin Architecture

The plugin system extends ModelScope's capabilities through dynamic module loading and external package integration.

```mermaid
graph TB
    subgraph "Plugin Discovery"
        LocalPlugins[".modelscope_plugins<br/>Local file"]
        GlobalPlugins["~/.modelscope/plugins<br/>Global file"]
        Requirements["requirements.txt"]
    end
    
    subgraph "Plugin Management"
        PluginsManager["PluginsManager"]
        ImportPlugins["import_all_plugins()"]
        DiscoverPlugins["discover_plugins()"]
    end
    
    subgraph "Dynamic Loading"
        ModuleImport["importlib.import_module()"]
        PythonPath["sys.path manipulation"]
        ASTPatch["AST scanning extension"]
    end
    
    subgraph "Integration Points"
        ModelReg["Model registration"]
        PipelineReg["Pipeline registration"]
        PreprocessorReg["Preprocessor registration"]
        TrainerReg["Trainer registration"]
    end
    
    LocalPlugins --> DiscoverPlugins
    GlobalPlugins --> DiscoverPlugins
    Requirements --> DiscoverPlugins
    
    DiscoverPlugins --> ImportPlugins
    ImportPlugins --> ModuleImport
    ModuleImport --> PythonPath
    
    PluginsManager --> ImportPlugins
    ImportPlugins --> ASTPatch
    
    ModuleImport --> ModelReg
    ModuleImport --> PipelineReg
    ModuleImport --> PreprocessorReg
    ModuleImport --> TrainerReg
```

**Sources:** [modelscope/utils/plugins.py:129-224](), [modelscope/utils/plugins.py:35-47]()

The plugin system supports:
- **Local plugins** via `.modelscope_plugins` file in working directory
- **Global plugins** via `~/.modelscope/plugins` configuration
- **Remote model plugins** through `register_modelhub_repo()` for custom components
- **Official plugins** like `adaseq` for specialized NER algorithms

Plugins integrate seamlessly by registering components with the same decorator pattern used by core ModelScope modules, ensuring consistent behavior across internal and external components.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleNLP · page 5 Taskflow API · fetched 2026-11-19 -->

# Taskflow API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddlenlp/taskflow/__init__.py](paddlenlp/taskflow/__init__.py)
- [paddlenlp/taskflow/dependency_parsing.py](paddlenlp/taskflow/dependency_parsing.py)
- [paddlenlp/taskflow/information_extraction.py](paddlenlp/taskflow/information_extraction.py)
- [paddlenlp/taskflow/knowledge_mining.py](paddlenlp/taskflow/knowledge_mining.py)
- [paddlenlp/taskflow/lexical_analysis.py](paddlenlp/taskflow/lexical_analysis.py)
- [paddlenlp/taskflow/models/dependency_parsing_model.py](paddlenlp/taskflow/models/dependency_parsing_model.py)
- [paddlenlp/taskflow/models/lexical_analysis_model.py](paddlenlp/taskflow/models/lexical_analysis_model.py)
- [paddlenlp/taskflow/named_entity_recognition.py](paddlenlp/taskflow/named_entity_recognition.py)
- [paddlenlp/taskflow/poetry_generation.py](paddlenlp/taskflow/poetry_generation.py)
- [paddlenlp/taskflow/pos_tagging.py](paddlenlp/taskflow/pos_tagging.py)
- [paddlenlp/taskflow/question_answering.py](paddlenlp/taskflow/question_answering.py)
- [paddlenlp/taskflow/sentiment_analysis.py](paddlenlp/taskflow/sentiment_analysis.py)
- [paddlenlp/taskflow/task.py](paddlenlp/taskflow/task.py)
- [paddlenlp/taskflow/taskflow.py](paddlenlp/taskflow/taskflow.py)
- [paddlenlp/taskflow/text_correction.py](paddlenlp/taskflow/text_correction.py)
- [paddlenlp/taskflow/text_generation.py](paddlenlp/taskflow/text_generation.py)
- [paddlenlp/taskflow/utils.py](paddlenlp/taskflow/utils.py)
- [paddlenlp/taskflow/word_segmentation.py](paddlenlp/taskflow/word_segmentation.py)
- [paddlenlp/transformers/ernie_ctm/configuration.py](paddlenlp/transformers/ernie_ctm/configuration.py)
- [tests/transformers/ernie_ctm/__init__.py](tests/transformers/ernie_ctm/__init__.py)

</details>



## Overview

Taskflow is a user-friendly API in PaddleNLP designed to simplify access to various NLP capabilities through a unified interface. It serves as a high-level abstraction layer that allows users to execute complex NLP tasks with minimal code while handling model loading, preprocessing, inference, and postprocessing internally.

Taskflow provides out-of-the-box solutions for common NLP tasks such as word segmentation, part-of-speech tagging, named entity recognition, sentiment analysis, dependency parsing, and more. The API is designed to be intuitive, requiring just a few lines of code to perform sophisticated NLP operations.

Sources: [paddlenlp/taskflow/taskflow.py:817-921](). [paddlenlp/taskflow/__init__.py:1-16]()

## Architecture

Taskflow follows a modular architecture with a centralized entry point that dispatches to task-specific implementations.

```mermaid
graph TD
    subgraph "Client Code"
        UserCode["User Code"]
    end

    subgraph "Taskflow API"
        TaskflowClass["Taskflow Class"]
        TaskInterface["Task Abstract Base Class"]
        
        subgraph "Task Implementations"
            WordTagTask["WordTagTask"]
            LacTask["LacTask"]
            UIETask["UIETask"]
            DDParserTask["DDParserTask"]
            SentaTask["SentaTask"]
            SkepTask["SkepTask"]
            UIESentaTask["UIESentaTask"]
            UIELLMTask["UIELLMTask"]
            Others["Other Tasks..."]
        end
        
        subgraph "Resources"
            ModelState["Model State"]
            Tokenizers["Tokenizers"]
            Vocabs["Vocabularies"]
            ConfigFiles["Configuration Files"]
        end
    end

    UserCode --> TaskflowClass
    TaskflowClass --> TaskInterface
    TaskInterface --> WordTagTask
    TaskInterface --> LacTask
    TaskInterface --> UIETask
    TaskInterface --> DDParserTask
    TaskInterface --> SentaTask
    TaskInterface --> SkepTask
    TaskInterface --> UIESentaTask
    TaskInterface --> UIELLMTask
    TaskInterface --> Others
    
    WordTagTask --> Resources
    LacTask --> Resources
    UIETask --> Resources
    DDParserTask --> Resources
    SentaTask --> Resources
    SkepTask --> Resources
    UIESentaTask --> Resources
    UIELLMTask --> Resources
    Others --> Resources
```

Sources: [paddlenlp/taskflow/taskflow.py:817-921](), [paddlenlp/taskflow/task.py:34-558]()

## Core Components

### Taskflow Class

The `Taskflow` class is the primary entry point for users. It initializes the appropriate task implementation based on the specified task name and model.

```mermaid
classDiagram
    class Taskflow {
        +__init__(task, model, mode, device_id, from_hf_hub, **kwargs)
        +__call__(*inputs, **kwargs)
        +help()
        +tasks()
        +from_segments(*inputs)
        +interactive_mode(max_turn)
        +set_schema(schema)
        +set_argument(argument)
    }
```

Key methods:
- `__init__`: Initializes the task with specified parameters
- `__call__`: The main method for processing inputs
- `help()`: Displays usage information for the task
- `tasks()`: Returns a list of available tasks
- `set_schema()`: Sets the schema for tasks that support it (e.g., information extraction)

Sources: [paddlenlp/taskflow/taskflow.py:818-927]()

### Task Base Class

The `Task` abstract base class defines the interface that all task implementations must follow.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        #_model
        #_tokenizer
        #_task_path
        +__init__(model, task, priority_path, **kwargs)
        +__call__(*args, **kwargs)
        +help()
        #_construct_model(model)*
        #_construct_tokenizer(model)*
        #_preprocess(inputs, padding, add_special_tokens)*
        #_run_model(inputs)*
        #_postprocess(inputs)*
        #_construct_input_spec()*
    }
```

Key abstract methods that task implementations must override:
- `_construct_model`: Builds the inference model
- `_construct_tokenizer`: Initializes the tokenizer
- `_preprocess`: Transforms raw text to model inputs
- `_run_model`: Executes the model with the inputs
- `_postprocess`: Converts model outputs to user-friendly results

Sources: [paddlenlp/taskflow/task.py:34-558]()

## Task Execution Flow

When a Taskflow instance is called with input text, it executes the following pipeline:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant TF as "Taskflow Instance"
    participant Task as "Task Implementation"
    participant Model as "Model"
    
    User->>TF: __call__(inputs)
    TF->>Task: __call__(inputs)
    Task->>Task: _preprocess(inputs)
    Note over Task: Convert raw text to model inputs
    Task->>Model: _run_model(processed_inputs)
    Note over Model: Execute model inference
    Model-->>Task: model_outputs
    Task->>Task: _postprocess(model_outputs)
    Note over Task: Convert model outputs to results
    Task-->>TF: results
    TF-->>User: formatted_results
```

Sources: [paddlenlp/taskflow/task.py:554-558]()

## Supported Tasks

Taskflow supports a wide range of NLP tasks, each with its own implementation and default models.

### Task Categories and Implementations

```mermaid
graph LR
    subgraph "Text Analysis"
        WordSeg["word_segmentation"]
        POS["pos_tagging"]
        NER["ner"]
        DP["dependency_parsing"]
        SA["sentiment_analysis"]
        TC["text_classification"]
        ZSTC["zero_shot_text_classification"]
    end
    
    subgraph "Information Extraction"
        IE["information_extraction"]
        KM["knowledge_mining"]
        QA["question_answering"]
        TS["text_summarization"]
        QG["question_generation"]
        DOC["document_intelligence"]
    end
    
    subgraph "Text Generation"
        TG["text2text_generation"]
        PG["poetry_generation"]
        CG["code_generation"]
        TCor["text_correction"]
        DL["dialogue"]
    end
    
    subgraph "Feature Extraction"
        FE["feature_extraction"]
        FMask["fill_mask"]
    end
```

Sources: [paddlenlp/taskflow/taskflow.py:48-744]()

### Task Implementations Table

| Task Name | Primary Implementation | Main Purpose |
|-----------|------------------------|-------------|
| word_segmentation | SegLACTask, SegJiebaTask, SegWordTagTask | Split text into words |
| pos_tagging | POSTaggingTask | Assign part-of-speech tags |
| ner | NERWordTagTask, NERLACTask | Identify named entities |
| dependency_parsing | DDParserTask | Parse sentence structure |
| sentiment_analysis | SentaTask, SkepTask, UIESentaTask | Analyze sentiment |
| information_extraction | UIETask, UIELLMTask, GPTask | Extract structured information |
| knowledge_mining | WordTagTask, NPTagTask | Extract knowledge entities |
| text_correction | CSCTask | Correct text errors |
| text_similarity | TextSimilarityTask | Calculate text similarity |
| text_classification | TextClassificationTask | Classify text |
| question_answering | QuestionAnsweringTask | Answer questions |
| text_generation | ChatGLMTask | Generate text |
| dialogue | DialogueTask | Handle conversational interactions |

Sources: [paddlenlp/taskflow/taskflow.py:48-744]()

## Task Registration System

The Taskflow API employs a registration system to map task names to their implementations, models, and default configurations. This is implemented through a dictionary structure in the `taskflow.py` file.

```mermaid
graph TD
    subgraph "Task Registration"
        TASKS["TASKS Dictionary"]
        TaskEntry["Task Entry"]
        Models["Models"]
        Default["Default Settings"]
        TaskClass["Task Class"]
        TaskFlag["Task Flag"]
    end
    
    TASKS --> TaskEntry
    TaskEntry --> Models
    TaskEntry --> Default
    Models --> TaskClass
    Models --> TaskFlag
```

Example of task registration for `dependency_parsing`:

```python
"dependency_parsing": {
    "models": {
        "ddparser": {
            "task_class": DDParserTask,
            "task_flag": "dependency_parsing-biaffine",
        },
        "ddparser-ernie-1.0": {
            "task_class": DDParserTask,
            "task_flag": "dependency_parsing-ernie-1.0",
        },
        "ddparser-ernie-gram-zh": {
            "task_class": DDParserTask,
            "task_flag": "dependency_parsing-ernie-gram-zh",
        },
    },
    "default": {
        "model": "ddparser",
    },
}
```

Sources: [paddlenlp/taskflow/taskflow.py:48-538]()

## Resource Management

Taskflow manages model resources through a unified system that downloads pre-trained models, vocabularies, and other necessary files.

```mermaid
graph TD
    subgraph "Resource Management"
        Task["Task Instance"]
        ResourceFiles["resource_files_names"]
        ResourceURLs["resource_files_urls"]
        CheckTask["_check_task_files()"]
        Download["download_file()"]
        TaskPath["_task_path"]
    end
    
    Task --> ResourceFiles
    Task --> ResourceURLs
    Task --> CheckTask
    CheckTask --> Download
    Download --> TaskPath
```

Each task implementation specifies required resources:

```python
resource_files_names = {
    "model_state": "model_state.pdparams",
    "vocab_file": "vocab.txt",
    "special_tokens_map": "special_tokens_map.json",
    "tokenizer_config": "tokenizer_config.json",
}
```

And their corresponding URLs:

```python
resource_files_urls = {
    "uie-base": {
        "model_state": [
            "https://bj.bcebos.com/paddlenlp/taskflow/information_extraction/uie_base_v1.1/model_state.pdparams",
            "47b93cf6a85688791699548210048085",
        ],
        # Other resources...
    }
}
```

Sources: [paddlenlp/taskflow/task.py:141-171](), [paddlenlp/taskflow/information_extraction.py:427-612]()

## Model and Tokenizer Construction

Taskflow dynamically constructs models and tokenizers based on the task and model specified:

```mermaid
graph TD
    subgraph "Model Construction Pipeline"
        TaskInit["Task.__init__()"]
        ConstructModel["_construct_model()"]
        ConstructTokenizer["_construct_tokenizer()"]
        CheckFiles["_check_task_files()"]
        GetInferenceModel["_get_inference_model()"]
        ConvertToStatic["_convert_dygraph_to_static()"]
    end
    
    TaskInit --> CheckFiles
    TaskInit --> ConstructTokenizer
    TaskInit --> GetInferenceModel
    GetInferenceModel --> ConstructModel
    GetInferenceModel --> ConvertToStatic
```

Example of model construction for `UIETask`:

```python
def _construct_model(self, model):
    """
    Construct the inference model for the predictor.
    """
    model_instance = UIE.from_pretrained(self._task_path)
    model_instance.eval()
    self._model = model_instance
```

Sources: [paddlenlp/taskflow/task.py:92-96](), [paddlenlp/taskflow/information_extraction.py:166-172]()

## Using Taskflow API

### Basic Usage

The Taskflow API is designed for simplicity. Here's how to use it:

```python
from paddlenlp import Taskflow

# Initialize a task
seg = Taskflow("word_segmentation")

# Process a single text
result = seg("这是一个测试句子")
print(result)  # ['这是', '一个', '测试', '句子']

# Process multiple texts
results = seg(["这是第一个句子", "这是第二个句子"])
print(results)  # [['这是', '第一个', '句子'], ['这是', '第二个', '句子']]
```

### Task-Specific Configurations

Many tasks support additional configurations:

```python
# Using a specific model
ner = Taskflow("ner", model="wordtag")

# Using a specific mode
seg = Taskflow("word_segmentation", mode="accurate")

# Setting batch size for processing
senta = Taskflow("sentiment_analysis", batch_size=2)

# Information extraction with schema
schema = [{'Person': ['Company', 'Position']}]
ie = Taskflow('information_extraction', schema=schema, model='uie-base')

# Setting device
senta = Taskflow("sentiment_analysis", device_id=0)  # Use GPU 0
```

Sources: [paddlenlp/taskflow/taskflow.py:816-927]()

## Error Handling and Edge Cases

The Taskflow API includes various error handling mechanisms:

1. Input validation to ensure inputs are in the expected format
2. Automatic splitting of long texts to fit model constraints
3. Resource checking and downloading when needed
4. Error messages for incompatible configurations

Example of input validation:

```python
def _check_input_text(self, inputs):
    """
    Check whether the input text meet the requirement.
    """
    inputs = inputs[0]
    if isinstance(inputs, str):
        if len(inputs) == 0:
            raise ValueError("Invalid inputs, input text should not be empty text, please check your input.")
        inputs = [inputs]
    elif isinstance(inputs, list):
        if not (isinstance(inputs[0], str) and len(inputs[0].strip()) > 0):
            raise TypeError(
                "Invalid inputs, input text should be list of str, and first element of list should not be empty text."
            )
    else:
        raise TypeError(
            "Invalid inputs, input text should be str or list of str, but type of {} found!".format(type(inputs))
        )
    return inputs
```

Sources: [paddlenlp/taskflow/task.py:421-439]()

## Advanced Features

### Schema-Based Information Extraction

For information extraction tasks, Taskflow supports schema-based extraction:

```python
schema = [{'Person': ['Company', 'Position']}]
ie = Taskflow('information_extraction', schema=schema)
ie('In 1997, Steve was excited to become the CEO of Apple.')
```

Implementation of schema tree building:

```mermaid
graph TD
    subgraph "Schema Management"
        SetSchema["set_schema()"]
        BuildTree["_build_tree()"]
        SchemaTree["SchemaTree"]
        MultiStagePredict["_multi_stage_predict()"]
    end
    
    SetSchema --> BuildTree
    BuildTree --> SchemaTree
    SchemaTree --> MultiStagePredict
```

Sources: [paddlenlp/taskflow/information_extraction.py:284-385](), [paddlenlp/taskflow/utils.py:154-255]()

### Custom Dictionaries

Some tasks support custom dictionaries for better performance:

```python
lac = Taskflow("lexical_analysis", user_dict="user_dict.txt")
```

Implementation of custom dictionary support:

```python
if self._user_dict:
    self._custom = Customization()
    self._custom.load_customization(self._user_dict)
else:
    self._custom = None
```

Sources: [paddlenlp/taskflow/lexical_analysis.py:114-118]()

## Adding New Tasks

To add a new task to Taskflow, developers need to:

1. Create a new task implementation class inheriting from `Task`
2. Override the required abstract methods
3. Register the task in the `TASKS` dictionary

Example of task registration:

```python
TASKS = {
    "new_task": {
        "models": {
            "model_name": {
                "task_class": NewTaskClass,
                "task_flag": "new_task-model_name",
            },
        },
        "default": {
            "model": "model_name",
        },
    },
    # Other tasks...
}
```

Sources: [paddlenlp/taskflow/taskflow.py:48-744]()

## Summary

Taskflow is a powerful and user-friendly API that simplifies access to a wide range of NLP capabilities. Its modular architecture, extensive task support, and resource management system make it an essential tool for NLP applications. The API's design focuses on ease of use without sacrificing functionality, allowing users to leverage sophisticated NLP models with minimal code.

---


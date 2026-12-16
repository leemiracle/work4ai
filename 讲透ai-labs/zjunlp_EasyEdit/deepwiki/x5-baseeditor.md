<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page BaseEditor · fetched 2026-11-19 -->

# BaseEditor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/counterfact.py](easyeditor/dataset/counterfact.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/evaluate/__init__.py](easyeditor/evaluate/__init__.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [edit.py](edit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [hparams/MEND/llama-7b.yaml](hparams/MEND/llama-7b.yaml)

</details>



The `BaseEditor` class is the foundational interface for text-based knowledge editing in large language models (LLMs) within the EasyEdit framework. It provides a unified API for applying various knowledge editing methods to modify the behavior of pre-trained language models in specific ways while preserving performance on unrelated inputs.

For specialized editing tasks like multimodal editing or safety editing, see the specialized editors [MultimodalEditor](#2.1.2) and [SafetyEditor](#2.1.3) respectively.

## Overview

```mermaid
graph TD
    subgraph "BaseEditor Core Components"
        BEClass["BaseEditor Class"]
        EditMethod["edit()"]
        BatchEditMethod["batch_edit()"]
        EditRequestsMethod["edit_requests()"]
        GenerateEditMethod["generate_edit()"]
    end
    
    subgraph "Model Management"
        ModelInit["Model Initialization"]
        TokenizerSetup["Tokenizer Setup"]
        WeightManagement["Weight Management"]
    end
    
    subgraph "Editing Algorithms"
        ALG["ALG_DICT mapping"]
        MemoryBased["Memory-based Methods"]
        MetaLearning["Meta-learning Methods"]
        LocateThenEdit["Locate-then-edit Methods"]
        FineTuning["Fine-tuning Methods"]
    end
    
    subgraph "Evaluation"
        ComputeQuality["compute_edit_quality()"]
        EvalMetrics["Evaluation Metrics"]
        MetricsSummary["summary_metrics()"]
    end
    
    BEClass --> ModelInit
    BEClass --> TokenizerSetup
    BEClass --> EditMethod
    BEClass --> BatchEditMethod
    BEClass --> EditRequestsMethod
    BEClass --> GenerateEditMethod
    
    EditMethod --> EditRequestsMethod
    BatchEditMethod --> ALG
    EditRequestsMethod --> ALG
    EditRequestsMethod --> ComputeQuality
    EditRequestsMethod --> WeightManagement
    
    ALG --> MemoryBased
    ALG --> MetaLearning
    ALG --> LocateThenEdit
    ALG --> FineTuning
    
    ComputeQuality --> EvalMetrics
    EvalMetrics --> MetricsSummary
```

Sources: [easyeditor/editors/editor.py:48-401](), [easyeditor/util/alg_dict.py:23-44]()

## Initialization

The `BaseEditor` is initialized with hyperparameters that define its behavior, including which model to use and which editing algorithm to apply.

```mermaid
sequenceDiagram
    participant User
    participant BaseEditor
    participant HyperParams
    participant ModelLoader

    User->>BaseEditor: from_hparams(hparams)
    BaseEditor->>HyperParams: load parameters
    BaseEditor->>BaseEditor: __init__(hparams)
    BaseEditor->>ModelLoader: load model & tokenizer
    ModelLoader-->>BaseEditor: model, tokenizer
    BaseEditor->>BaseEditor: configure model & tokenizer
    BaseEditor-->>User: editor instance
```

### Key Hyperparameters

| Parameter | Description |
|-----------|-------------|
| `model_name` | Name or path of the pre-trained model to edit |
| `alg_name` | Name of the editing algorithm to use |
| `device` | GPU device ID to use for computation |
| `model_parallel` | Whether to use model parallelism |
| `max_length` | Maximum sequence length for inputs |

Sources: [easyeditor/editors/editor.py:51-146]()

### Model Loading

The `BaseEditor` supports various model architectures and automatically handles the appropriate configuration based on the model type. It loads the model and tokenizer with the correct settings for the specific architecture:

```python
# Example initialization
editor = BaseEditor.from_hparams(hparams)
```

Sources: [easyeditor/editors/editor.py:61-139](), [edit.py:23-24]()

## Editing Methods

### Core Edit Method

The primary method for editing a model is `edit()`, which takes prompts and target outputs and applies the specified editing algorithm:

```mermaid
flowchart TD
    EditStart["edit()"] --> Preprocess["Prepare requests"]
    Preprocess --> EditRequests["edit_requests()"]
    EditRequests --> ApplyAlgo["Apply editing algorithm"]
    ApplyAlgo --> Evaluate["Evaluate edit quality"]
    Evaluate --> ReturnResults["Return metrics & edited model"]
```

Sources: [easyeditor/editors/editor.py:147-187]()

### Batch Editing

For methods that support batch editing, the `batch_edit()` method processes multiple edits at once:

```mermaid
flowchart TD
    BatchStart["batch_edit()"] --> Verify["Verify batchable method"]
    Verify --> PrepareRequests["Prepare requests"]
    PrepareRequests --> ChunkData["Split into chunks"]
    ChunkData --> EditChunks["Edit each chunk"]
    EditChunks --> Evaluate["Evaluate edits"]
    EditChunks --> RestoreWeights["Restore original weights"]
    RestoreWeights --> Evaluate
    Evaluate --> SummarizeMetrics["Summarize metrics"]
    SummarizeMetrics --> ReturnResults["Return metrics & edited model"]
```

Sources: [easyeditor/editors/editor.py:189-274]()

### Edit Requests Processing

The internal `edit_requests()` method is responsible for processing edit requests and managing the editing workflow:

```mermaid
flowchart TD
    StartER["edit_requests()"] --> CheckPreEdits["Check for pre-edit metrics"]
    CheckPreEdits --> SequentialCheck["Check if sequential edit"]
    
    SequentialCheck -->|Yes| EditAll["Edit all requests at once"]
    SequentialCheck -->|No| EditEach["Edit each request sequentially"]
    
    EditAll --> EvaluateAll["Evaluate all edits"]
    EditEach --> EvaluateEach["Evaluate each edit"]
    EvaluateEach --> RestoreWeights["Restore original weights"]
    
    EvaluateAll --> SummaryMetrics["Summarize metrics"]
    RestoreWeights --> SummaryMetrics
    SummaryMetrics --> ReturnResults["Return metrics & edited model"]
```

Sources: [easyeditor/editors/editor.py:276-401]()

## Supported Editing Algorithms

The `BaseEditor` integrates with a wide range of knowledge editing algorithms through the `ALG_DICT` mapping:

```mermaid
graph TD
    subgraph "Editing Method Taxonomy"
        root["Editing Methods"]
        
        MemBased["Memory-based Methods"]
        MetaLearn["Meta-learning Methods"]
        LocEdit["Locate-then-edit Methods"]
        FTMethods["Fine-tuning Methods"]
        
        root --> MemBased
        root --> MetaLearn
        root --> LocEdit
        root --> FTMethods
        
        MemBased --> SERAC["SERAC"]
        MemBased --> IKE["IKE"]
        MemBased --> GRACE["GRACE"]
        MemBased --> MELO["MELO"]
        MemBased --> WISE["WISE"]
        
        MetaLearn --> MEND["MEND"]
        MetaLearn --> InstructEdit["InstructEdit"]
        MetaLearn --> MALMEN["MALMEN"]
        
        LocEdit --> KN["Knowledge Neurons"]
        LocEdit --> ROME["ROME"]
        LocEdit --> MEMIT["MEMIT"]
        LocEdit --> PMET["PMET"]
        LocEdit --> DINM["DINM"]
        LocEdit --> R_ROME["R-ROME"]
        LocEdit --> EMMET["EMMET"]
        
        FTMethods --> FTL["FT-L"]
        FTMethods --> AdaLoRA["AdaLoRA"]
        FTMethods --> LoRA["LoRA"]
        FTMethods --> QLoRA["QLoRA"]
        FTMethods --> DPO["DPO"]
    end
```

Sources: [easyeditor/util/alg_dict.py:1-44](), [easyeditor/models/__init__.py:1-22]()

## Edit Request Structure

The edit method takes several parameters that define what should be edited:

```mermaid
classDiagram
    class EditRequest {
        +prompt: str or List[str]
        +target_new: str or List[str]
        +ground_truth: str or List[str]
        +target_neg: str or List[str]
        +rephrase_prompts: str or List[str]
        +locality_inputs: Dict
        +portability_inputs: Dict
    }
    
    class LocalityInputs {
        +neighborhood: Dict
        +distracting: Dict
    }
    
    class PortabilityInputs {
        +synonym: Dict
        +one_hop: Dict
    }
    
    EditRequest --> LocalityInputs
    EditRequest --> PortabilityInputs
```

Sources: [easyeditor/editors/editor.py:147-187](), [examples/run_knowedit_llama2.py:97-193]()

## Evaluation Framework

After applying edits, the `BaseEditor` evaluates the quality of the edits using several metrics:

```mermaid
flowchart TD
    ComputeEditQuality["compute_edit_quality()"] --> Reliability["Reliability\n(Target behavior)"]
    ComputeEditQuality --> Generalization["Generalization\n(Rephrased prompts)"]
    ComputeEditQuality --> Locality["Locality\n(Unrelated behavior)"]
    ComputeEditQuality --> Portability["Portability\n(Related contexts)"]
    
    Reliability --> RewriteAcc["rewrite_acc"]
    Generalization --> RephraseAcc["rephrase_acc"]
    Locality --> LocalityMetrics["neighborhood_acc, distracting_acc"]
    Portability --> PortabilityMetrics["synonym_acc, one_hop_acc"]
    
    ComputeEditQuality -->|Optional| Fluency["Fluency\n(Text generation quality)"]
    Fluency --> NGramEntropy["ngram_entropy"]
```

Sources: [easyeditor/evaluate/evaluate.py:35-96](), [easyeditor/evaluate/evaluate_utils.py:17-369]()

## Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant BaseEditor
    participant EditingAlgorithm
    participant EvaluationFramework
    
    User->>BaseEditor: editor = BaseEditor.from_hparams(hparams)
    User->>BaseEditor: metrics, edited_model, _ = editor.edit(prompts, target_new)
    BaseEditor->>BaseEditor: _prepare_requests(prompts, target_new)
    BaseEditor->>BaseEditor: edit_requests(requests)
    
    loop For each request
        BaseEditor->>EditingAlgorithm: edited_model, weights_copy = apply_algo(model, request)
        EditingAlgorithm-->>BaseEditor: Return edited model
        BaseEditor->>EvaluationFramework: compute_edit_quality(edited_model, request)
        EvaluationFramework-->>BaseEditor: Return evaluation metrics
        BaseEditor->>BaseEditor: Restore original weights
    end
    
    BaseEditor->>BaseEditor: summary_metrics(all_metrics)
    BaseEditor-->>User: Return metrics, edited model, weights_copy
```

Sources: [easyeditor/editors/editor.py:276-401](), [examples/run_knowedit_llama2.py:254-265]()

## Usage Examples

### Basic Editing

```python
# Initialize editor with hyperparameters
hparams = ROMEHyperParams.from_hparams('./hparams/ROME/gpt2-xl')
editor = BaseEditor.from_hparams(hparams)

# Perform edits
metrics, edited_model, _ = editor.edit(
    prompts="What university did Watts Humphrey attend?",
    target_new="University of Michigan",
    ground_truth="Illinois Institute of Technology"
)
```

Sources: [edit.py:183-207]()

### Batch Editing with Evaluation

```python
# Initialize editor with hyperparameters
hparams = FTHyperParams.from_hparams('./hparams/FT/gpt2-xl')
editor = BaseEditor.from_hparams(hparams)

# Perform batch edits
metrics, edited_model, _ = editor.batch_edit(
    prompts=prompts,  # List of prompts
    ground_truth=ground_truth,  # List of ground truths
    target_new=target_new,  # List of new targets
    locality_inputs=locality_inputs,
    portability_inputs=portability_inputs,
    test_generation=True  # Evaluate text generation quality
)
```

Sources: [edit.py:69-82](), [examples/run_knowedit_llama2.py:254-265]()

## Handling Different Model Types

The `BaseEditor` supports various model architectures and automatically configures them:

| Model Type | Tokenizer Configuration | Special Handling |
|------------|-------------------------|-----------------|
| T5 Models | T5Tokenizer | Encoder-decoder architecture |
| GPT Models | GPT2Tokenizer | Left padding, EOS token as PAD token |
| LLaMA Models | AutoTokenizer | Left padding, EOS token as PAD token |
| ChatGLM Models | AutoTokenizer with trust_remote_code | Custom token handling |
| Qwen Models | AutoTokenizer with trust_remote_code | Custom token handling |
| Mistral Models | AutoTokenizer | EOS token as PAD token |

Sources: [easyeditor/editors/editor.py:86-139]()

## Advanced Features

### Sequential Editing

When `sequential_edit=True`, the `BaseEditor` applies all edits at once and then evaluates them:

```python
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    sequential_edit=True
)
```

This is useful for cases where edits might interfere with each other.

Sources: [easyeditor/editors/editor.py:371-377]()

### Text Generation After Editing

The `generate_edit` method allows generating text with the edited model:

```python
results, edited_model, _ = editor.generate_edit(
    prompts=prompts,
    target_new=target_new,
    test_generation=True
)
```

Sources: [easyeditor/editors/editor.py:449-615]()

## Integration with Editing Methods

The `edit` method integrates with different editing methods through the algorithm dispatcher:

```mermaid
flowchart TD
    EditRequests["edit_requests()"] --> EditFunc["edit_func()"]
    EditFunc --> ApplyAlgo["apply_algo()"]
    
    ApplyAlgo --> CheckAlg{"Check algorithm type"}
    
    CheckAlg -->|"Memory-based (IKE, ICE)"| MemoryApply["Apply memory-based method"]
    CheckAlg -->|"Other methods"| StandardApply["Apply standard method"]
    
    MemoryApply --> ReturnICL["Return model & ICL examples"]
    StandardApply --> ReturnModel["Return edited model & weights"]
    
    ReturnICL --> EvaluateEdit["edit_evaluation()"]
    ReturnModel --> EvaluateEdit
    
    EvaluateEdit --> UpdateMetrics["Update metrics"]
    UpdateMetrics --> RestoreWeights["Restore original weights if needed"]
```

Sources: [easyeditor/editors/editor.py:309-333](), [easyeditor/util/alg_dict.py:23-44]()

## Conclusion

The `BaseEditor` class serves as the core interface for knowledge editing in the EasyEdit framework. It provides a unified API for applying and evaluating various editing methods, supporting a wide range of model architectures and editing techniques. By abstracting away the details of different editing algorithms, it enables users to easily modify the behavior of language models while maintaining their overall performance.

---


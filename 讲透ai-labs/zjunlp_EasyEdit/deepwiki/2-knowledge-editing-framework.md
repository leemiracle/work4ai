<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · page 2 Knowledge Editing Framework · fetched 2026-11-19 -->

# Knowledge Editing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature-report.yaml](.github/ISSUE_TEMPLATE/feature-report.yaml)
- [README.md](README.md)
- [easyeditor/dataset/counterfact.py](easyeditor/dataset/counterfact.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/evaluate/__init__.py](easyeditor/evaluate/__init__.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [easyeditor/models/ultraedit/ULTRAEDIT.py](easyeditor/models/ultraedit/ULTRAEDIT.py)
- [easyeditor/models/ultraedit/__init__.py](easyeditor/models/ultraedit/__init__.py)
- [easyeditor/models/ultraedit/ultraedit_main.py](easyeditor/models/ultraedit/ultraedit_main.py)
- [edit.py](edit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [hparams/MEND/llama-7b.yaml](hparams/MEND/llama-7b.yaml)

</details>



The Knowledge Editing Framework is the core component of EasyEdit, providing a unified interface for modifying knowledge in Large Language Models (LLMs). This framework enables precise adjustments to model behavior in specific domains without affecting performance on unrelated inputs. For information about model steering techniques, see [Model Steering Framework (EasyEdit2)](#3).

## Architecture Overview

The Knowledge Editing Framework consists of three primary components that work together through a plugin-based architecture. The core is the `BaseEditor` class, which orchestrates editing operations by delegating to algorithm implementations registered in `ALG_DICT` and evaluating results using functions from the `evaluate` module.

### System Components and Code Mapping

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Scripts<br/>examples/run_knowedit_llama2.py<br/>examples/run_zsre_llama2.py"]
        API["Python API<br/>BaseEditor.edit()<br/>BaseEditor.batch_edit()"]
    end
    
    subgraph "Editor Layer - easyeditor/editors/"
        BaseEditor["BaseEditor<br/>editor.py:48-464"]
        MultimodalEditor["MultimodalEditor<br/>multimodal_editor.py"]
        SafetyEditor["SafetyEditor<br/>safety_editor.py"]
        PerEditor["PerEditor<br/>per_editor.py"]
    end
    
    subgraph "Algorithm Registry - easyeditor/util/"
        ALG_DICT["ALG_DICT<br/>alg_dict.py:26-63<br/>Maps string → function"]
        ALG_MULTIMODAL["ALG_MULTIMODAL_DICT<br/>alg_dict.py"]
        PER_ALG["PER_ALG_DICT<br/>alg_dict.py"]
    end
    
    subgraph "Method Implementations - easyeditor/models/"
        ROME["ROME<br/>rome/rome_main.py"]
        MEMIT["MEMIT<br/>memit/memit_main.py"]
        MEND["MEND<br/>mend/mend_main.py"]
        IKE["IKE<br/>ike/ike_main.py"]
        Others["GRACE, LoRA, SERAC, etc."]
    end
    
    subgraph "Evaluation System - easyeditor/evaluate/"
        ComputeEditQuality["compute_edit_quality()<br/>evaluate.py:35-96"]
        TestPrediction["test_prediction_acc()<br/>evaluate_utils.py:235-310"]
        Metrics["Edit Success, Locality,<br/>Portability, Fluency"]
    end
    
    CLI --> BaseEditor
    API --> BaseEditor
    BaseEditor --> ALG_DICT
    ALG_DICT --> ROME
    ALG_DICT --> MEMIT
    ALG_DICT --> MEND
    ALG_DICT --> IKE
    ALG_DICT --> Others
    BaseEditor --> ComputeEditQuality
    ComputeEditQuality --> TestPrediction
    TestPrediction --> Metrics
    
    MultimodalEditor --> ALG_MULTIMODAL
    PerEditor --> PER_ALG
```

The framework uses a **registry pattern** where editing algorithms are registered by name in dictionaries (`ALG_DICT`, `ALG_MULTIMODAL_DICT`, `PER_ALG_DICT`). When a user specifies an algorithm via `hparams.alg_name`, the editor looks up the corresponding implementation function and applies it to the model.

Sources: [easyeditor/editors/editor.py:48-146](). [easyeditor/util/alg_dict.py:26-63](). [easyeditor/evaluate/evaluate.py:35-96]().

## Editor Classes

The Knowledge Editing Framework provides several editor classes, each designed for specific editing scenarios. At the core is the `BaseEditor` class, which serves as the foundation for all editing operations.

### BaseEditor

The `BaseEditor` class at [easyeditor/editors/editor.py:48-464]() is the primary interface for knowledge editing. It handles model loading, algorithm application, and evaluation in a unified pipeline.

#### Initialization and Model Loading

```mermaid
flowchart TD
    FromHparams["BaseEditor.from_hparams(hparams)<br/>editor.py:52-53"] --> Init["__init__(hparams)<br/>editor.py:55-146"]
    Init --> LoadModel["Load Model Based on Type<br/>editor.py:63-129"]
    LoadModel --> T5Check{{"'t5' in model_name?"}}
    LoadModel --> GPTCheck{{"'gpt' in model_name?"}}
    LoadModel --> LlamaCheck{{"'llama' in model_name?"}}
    LoadModel --> QwenCheck{{"'qwen' in model_name?"}}
    
    T5Check -->|Yes| T5Load["T5ForConditionalGeneration<br/>editor.py:87-88"]
    GPTCheck -->|Yes| GPTLoad["AutoModelForCausalLM<br/>GPT2Tokenizer<br/>editor.py:96-98"]
    LlamaCheck -->|Yes| LlamaLoad["AutoModelForCausalLM<br/>AutoTokenizer<br/>editor.py:100-102"]
    QwenCheck -->|Yes| QwenLoad["AutoModelForCausalLM<br/>trust_remote_code=True<br/>editor.py:119-123"]
    
    T5Load --> SetAlgo["Set apply_algo from ALG_DICT<br/>editor.py:58"]
    GPTLoad --> SetAlgo
    LlamaLoad --> SetAlgo
    QwenLoad --> SetAlgo
    
    SetAlgo --> Ready["BaseEditor Ready"]
```

The initialization process ([editor.py:55-146]()):
1. Stores hyperparameters including `hparams.alg_name` and `hparams.model_name`
2. Loads the appropriate model class based on model name detection
3. Configures tokenizer with proper padding side (left for autoregressive models in most cases)
4. Sets `self.apply_algo = ALG_DICT[hparams.alg_name]` to select the editing function
5. Moves model to specified device if not using model parallelism

#### Core Editing Methods

| Method | Purpose | Key Parameters | Returns |
|--------|---------|----------------|---------|
| `edit()` | Single or multiple edits | `prompts`, `target_new`, `ground_truth`, `rephrase_prompts`, `locality_inputs`, `portability_inputs`, `sequential_edit` | `(metrics, edited_model, weights_copy)` |
| `batch_edit()` | Batch editing for compatible methods | Same as `edit()` | `(all_metrics, edited_model, weights_copy)` |
| `edit_requests()` | Low-level request processing | `requests`, `sequential_edit`, `test_generation` | `(all_metrics, edited_model, weights_copy)` |

Sources: [easyeditor/editors/editor.py:48-146](). [easyeditor/editors/editor.py:147-188](). [easyeditor/editors/editor.py:189-289]().

### Specialized Editors

In addition to the `BaseEditor`, the framework includes specialized editor classes for specific use cases:

- **MultimodalEditor**: For editing knowledge in vision-language models (e.g., image-text pairs)
- **SafetyEditor**: For detoxifying language models and defending against malicious inputs
- **PerEditor**: For editing personality traits and opinions in language models
- **ConceptEditor**: For editing conceptual knowledge rather than factual data

Sources: [README.md:114-117](). [examples/MMEdit.md](). [examples/PersonalityEdit.md]().

## Editing Methods and Algorithm Registry

The Knowledge Editing Framework supports 18+ editing methods through a **plugin architecture** centered on the `ALG_DICT` registry ([easyeditor/util/alg_dict.py:26-63]()). This dictionary maps algorithm names (strings) to their implementation functions.

### Algorithm Registry System

```mermaid
graph LR
    subgraph "Registration - alg_dict.py"
        ALG_DICT["ALG_DICT = {<br/>'ROME': apply_rome_to_model,<br/>'MEMIT': apply_memit_to_model,<br/>'MEND': apply_mend_to_model,<br/>'IKE': apply_ike_to_model,<br/>...}"]
    end
    
    subgraph "Usage in BaseEditor"
        HParams["hparams.alg_name = 'ROME'"]
        Lookup["self.apply_algo = <br/>ALG_DICT[hparams.alg_name]"]
        Apply["self.apply_algo(model, tok,<br/>requests, hparams)"]
    end
    
    subgraph "Implementation Modules"
        ROMEImpl["rome/rome_main.py<br/>apply_rome_to_model()"]
        MEMITImpl["memit/memit_main.py<br/>apply_memit_to_model()"]
        MENDImpl["mend/mend_main.py<br/>apply_mend_to_model()"]
        IKEImpl["ike/ike_main.py<br/>apply_ike_to_model()"]
    end
    
    HParams --> Lookup
    Lookup --> ALG_DICT
    ALG_DICT --> Apply
    Apply --> ROMEImpl
    Apply --> MEMITImpl
    Apply --> MENDImpl
    Apply --> IKEImpl
```

### Method Categories and Implementations

The framework categorizes methods into four groups based on their operational principles:

| Category | Methods | Registry | Key Characteristic |
|----------|---------|----------|-------------------|
| **Memory-based** | SERAC, IKE, GRACE, MELO, WISE | `ALG_DICT` | Store edits externally, no permanent weight changes |
| **Meta-learning** | MEND, InstructEdit, MALMEN | `ALG_DICT` | Train hypernetwork to predict weight updates |
| **Locate-then-edit** | ROME, MEMIT, DINM, PMET, EMMET, R-ROME | `ALG_DICT` | Identify and modify specific parameters |
| **Fine-tuning** | FT, FT-L, AdaLoRA, QLoRA, DPO | `ALG_DICT` | Gradient-based parameter optimization |

Sources: [easyeditor/util/alg_dict.py:26-63](). [README.md:280-283](). [easyeditor/editors/editor.py:58]().

### Memory-based Methods

Memory-based methods store edited knowledge in an external memory structure, retrieving relevant information during inference:

- **SERAC**: Creates a memory of edit exemplars and uses them for in-context learning
- **IKE**: Applies in-context learning with retrieved similar examples 
- **GRACE**: Uses a cache-based approach for continual editing
- **MELO**: Implements a dynamic LoRA approach for memory-based editing
- **WISE**: Employs a dual parametric memory system for lifelong model editing

Sources: [README.md:280](). [examples/WISE.md:31-36]().

### Meta-learning Methods

Meta-learning methods train a small network to perform edits efficiently:

- **MEND**: Uses a meta-network to modify model weights with minimal changes
- **InstructEdit**: Leverages instruction tuning for knowledge editing
- **MALMEN**: Extends MEND with additional capabilities

Sources: [README.md:281](). [hparams/MEND/llama-7b.yaml:23-47]().

### Locate-then-edit Methods

Locate-then-edit methods identify specific model parameters responsible for storing particular knowledge, then modify those parameters:

- **KN**: Identifies and edits "knowledge neurons" in the model
- **ROME**: Edits the model's key-value matrix in middle layers
- **MEMIT**: Extends ROME to handle multiple edits simultaneously
- **PMET**: Provides precise editing with minimal side effects
- **DINM**: Specialized for detoxifying language models
- **R-ROME**: A robust version of ROME
- **EMMET**: Generalizes ROME to batch editing scenarios

Sources: [README.md:282](). [examples/README.md:83-95]().

### Fine-tuning Methods

Fine-tuning methods adapt model weights through gradient-based optimization:

- **FT-L**: Fine-tuning specific layers of the model
- **AdaLoRA**: Adaptive low-rank adaptation for parameter-efficient fine-tuning
- **DPO**: Direct Preference Optimization for aligning models with human preferences

Sources: [README.md:283](). [examples/README.md:124-131]().

## Editing Process and Execution Flow

The editing process in `BaseEditor` follows a structured pipeline that coordinates request preparation, algorithm application, and evaluation.

### Detailed Execution Flow

```mermaid
flowchart TD
    Start["User calls BaseEditor.edit()"] --> PrepareInputs["Prepare Inputs<br/>editor.py:169-173"]
    PrepareInputs --> CreateRequests["_prepare_requests()<br/>editors/utils.py"]
    CreateRequests --> RequestDict["Request Dictionary:<br/>{prompt, target_new, ground_truth,<br/>rephrase_prompt, locality, portability}"]
    
    RequestDict --> EditRequests["edit_requests(requests)<br/>editor.py:291-418"]
    
    EditRequests --> PreEval{{"Pre-evaluation<br/>needed?"}}
    PreEval -->|Yes| ComputePreMetrics["compute_edit_quality(model)<br/>evaluate.py:35-96"]
    PreEval -->|No| ApplyAlgo
    ComputePreMetrics --> ApplyAlgo["Apply Algorithm<br/>self.apply_algo(model, tok, request, hparams)<br/>editor.py:337-348"]
    
    ApplyAlgo --> AlgoExec["Algorithm Implementation<br/>e.g., apply_rome_to_model()<br/>Returns (edited_model, weights_copy)"]
    
    AlgoExec --> PostEval["compute_edit_quality(edited_model)<br/>evaluate.py:35-96"]
    PostEval --> ComputeMetrics["Compute All Metrics:<br/>- rewrite_acc<br/>- rephrase_acc<br/>- locality<br/>- portability"]
    
    ComputeMetrics --> Sequential{{"sequential_edit<br/>== True?"}}
    Sequential -->|Yes| KeepEdits["Keep edited_model<br/>for next iteration"]
    Sequential -->|No| RestoreWeights["Restore original weights<br/>editor.py:399-410"]
    
    KeepEdits --> Return["Return (metrics, edited_model, weights_copy)"]
    RestoreWeights --> Return
```

### Request Structure

Edit requests created by `_prepare_requests()` contain structured data for editing and evaluation:

```python
{
    'prompt': str,                    # Original prompt
    'target_new': str,                # Desired new output
    'ground_truth': str,              # Original correct output (optional)
    'rephrase_prompt': str or List,   # Rephrased versions for generalization
    'locality': {                     # Unrelated inputs for locality testing
        'neighborhood': {'prompt': [...], 'ground_truth': [...]},
        'distracting': {'prompt': [...], 'ground_truth': [...]}
    },
    'portability': {                  # Related inputs for portability testing
        'one_hop': {'prompt': [...], 'ground_truth': [...]},
        'subject_replace': {'prompt': [...], 'ground_truth': [...]}
    },
    'subject': str                    # Subject entity (for some methods)
}
```

Sources: [easyeditor/editors/editor.py:147-188](). [easyeditor/editors/editor.py:291-418](). [easyeditor/editors/utils.py]().

### Algorithm Application

The algorithm application is delegated through the registry:

```mermaid
flowchart LR
    ApplyAlgo["self.apply_algo = <br/>ALG_DICT[hparams.alg_name]<br/>editor.py:58"] --> CallAlgo["edited_model, weights_copy = <br/>self.apply_algo(model, tok, <br/>requests, hparams)<br/>editor.py:337-346"]
    
    CallAlgo --> ROMEExample["Example: ROME<br/>rome_main.py"]
    CallAlgo --> MEMITExample["Example: MEMIT<br/>memit_main.py"]
    CallAlgo --> MENDExample["Example: MEND<br/>mend_main.py"]
    
    ROMEExample --> Returns["Returns:<br/>(edited_model, weights_copy)"]
    MEMITExample --> Returns
    MENDExample --> Returns
```

Each algorithm function signature is standardized:
```python
def apply_X_to_model(
    model,                  # The model to edit
    tok,                    # Tokenizer
    requests,               # List of edit requests
    hparams,                # Algorithm-specific hyperparameters
    copy=False,             # Whether to copy the model
    return_orig_weights=True  # Whether to return original weights
) -> Tuple[model, Dict]
```

Sources: [easyeditor/editors/editor.py:58](). [easyeditor/editors/editor.py:337-348]().

### Evaluation Pipeline

The `compute_edit_quality()` function ([easyeditor/evaluate/evaluate.py:35-96]()) orchestrates metric computation:

```mermaid
flowchart TD
    ComputeQuality["compute_edit_quality(model, tok, record)<br/>evaluate.py:35-96"] --> ExtractData["Extract: target_new, ground_truth,<br/>prompts, rephrase_prompts<br/>evaluate.py:60-65"]
    
    ExtractData --> ComputeRewrite["compute_rewrite_or_rephrase_quality()<br/>for original prompt<br/>evaluate.py:66-67"]
    ComputeRewrite --> RewriteAcc["rewrite_acc via<br/>test_prediction_acc()<br/>evaluate_utils.py:235-310"]
    
    ExtractData --> HasRephrase{{"rephrase_prompts<br/>exists?"}}
    HasRephrase -->|Yes| ComputeRephrase["compute_rewrite_or_rephrase_quality()<br/>for rephrases<br/>evaluate.py:72-75"]
    ComputeRephrase --> RephraseAcc["rephrase_acc"]
    
    ExtractData --> HasLocality{{"locality inputs<br/>exist?"}}
    HasLocality -->|Yes| ComputeLocality["compute_locality_quality()<br/>evaluate.py:77-83"]
    ComputeLocality --> LocalityScores["locality scores"]
    
    ExtractData --> HasPortability{{"portability inputs<br/>exist?"}}
    HasPortability -->|Yes| ComputePortability["compute_portability_quality()<br/>evaluate.py:84-90"]
    ComputePortability --> PortabilityScores["portability scores"]
    
    RewriteAcc --> Return["Return complete metrics dict"]
    RephraseAcc --> Return
    LocalityScores --> Return
    PortabilityScores --> Return
```

### Evaluation Metrics

The framework computes four primary metrics as defined in [README.md:265-278]():

| Metric | Definition | Implementation | Formula |
|--------|------------|----------------|---------|
| **Reliability** | Success rate on original edit prompt | `rewrite_acc` | Exact match or LLM-judge score |
| **Generalization** | Success rate on rephrased prompts | `rephrase_acc` | Average accuracy over rephrases |
| **Locality** | Preservation of unrelated knowledge | `locality[key]_acc` | Match between pre/post edit outputs |
| **Portability** | Application to related reasoning | `portability[key]_acc` | Success on derived questions |

Sources: [easyeditor/evaluate/evaluate.py:35-96](). [easyeditor/evaluate/evaluate_utils.py:235-310](). [README.md:265-278]().

## Batch and Sequential Editing

The Knowledge Editing Framework supports two special editing modes for handling multiple edits:

### Batch Editing

Batch editing allows applying multiple edits simultaneously, which can be more efficient for compatible methods. The `batch_edit` method processes multiple prompts and targets as batches:

```mermaid
flowchart LR
    Inputs["Multiple Edit
    Requests"] --> BatchProcess["Process in Chunks
    of batch_size"]
    BatchProcess --> ApplyBatch["Apply Algorithm
    to Each Batch"]
    ApplyBatch --> EvaluateBatch["Evaluate
    Each Edit"]
    EvaluateBatch --> Results["Return
    Combined Results"]
```

Sources: [easyeditor/editors/editor.py:189-274](). [edit.py:17-31]().

### Sequential Editing

Sequential editing applies multiple edits one after another, with each edit building on the previously edited model. This is crucial for continuous knowledge editing scenarios:

```mermaid
flowchart LR
    Inputs["Multiple Edit
    Requests"] --> Sequential["Process
    Sequentially"]
    Sequential --> ApplyFirst["Apply First Edit"]
    ApplyFirst --> ApplyNext["Apply Next Edit
    on Updated Model"]
    ApplyNext --> More{{"More Edits?"}}
    More -->|"Yes"| ApplyNext
    More -->|"No"| Evaluate["Evaluate All Edits
    on Final Model"]
    Evaluate --> Results["Return Results"]
```

Sources: [easyeditor/editors/editor.py:370-377](). [examples/WISE.md:46]().

## Supported Models and Methods

The Knowledge Editing Framework supports a wide range of language models and editing methods. The compatibility between models and methods is shown in the following table:

| **Method** | T5 | GPT series | LlaMA | Baichuan | ChatGLM | InternLM | Qwen | Mistral |
| :-------: | :-------: | :-------: | :-------: | :-------: | :-------: | :-------: | :-------: | :-------: |
| FT | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| AdaLoRA |  |  | ✅ |  | ✅ | | | |
| SERAC | ✅ | ✅ | ✅ |  | |  | | |
| IKE | ✅ | ✅ | ✅ | ✅ |✅  | ✅ | ✅ | ✅ |
| MEND | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| KN  | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| ROME | | ✅ | ✅ | ✅ |✅ | ✅ | ✅ | ✅ |
| R-ROME | | ✅ | ✅ | ✅ |✅ | ✅ | ✅ | ✅ |
| MEMIT | | ✅ | ✅ | ✅ | ✅| ✅ | ✅ | ✅ |
| EMMET | | ✅ | ✅ |    |   |    |    |    |
| GRACE| | ✅ |  ✅|  |  |  | | |
| MELO | |✅ |  |  |  |  | | |
| PMET | |✅ |  ✅|  |  |  | | |
| InstructEdit | | ✅   |  ✅|  |  |  | | |
| DINM | |✅ |✅  |  |  |  | | ✅|
| WISE | |✅ |✅  | ✅ |  |  |✅ | |
| Defer | | ✅ |✅  |  |  |  | | ✅ |
| AlphaEdit | |✅ |✅  |  |  |  | | |

Sources: [README.md:290-311](). [hparams/LoRA/chatglm4-9b.yaml](). [hparams/R-ROME/chatglm4-9b.yaml]().

## Example Usage

### Basic Editing Example

Here's a minimal example showing the complete editing workflow:

```python
from easyeditor import BaseEditor
from easyeditor import ROMEHyperParams

# 1. Load hyperparameters from YAML config
hparams = ROMEHyperParams.from_hparams('./hparams/ROME/llama-7b.yaml')

# 2. Initialize editor (loads model and tokenizer)
editor = BaseEditor.from_hparams(hparams)

# 3. Define edit request
prompts = ["What university did Watts Humphrey attend?"]
target_new = ["University of Michigan"]
ground_truth = ["Illinois Institute of Technology"]
subject = ["Watts Humphrey"]

# 4. Apply edit
metrics, edited_model, weights_copy = editor.edit(
    prompts=prompts,
    target_new=target_new,
    ground_truth=ground_truth,
    subject=subject
)

# 5. Inspect results
print(f"Edit success: {metrics[0]['post']['rewrite_acc']}")
print(f"Locality preserved: {metrics[0]['post']['locality']}")
```

### Advanced Usage Patterns

#### 1. Batch Editing (Supported Methods: ROME, MEMIT, KN, etc.)

```python
from easyeditor import MEMITHyperParams

hparams = MEMITHyperParams.from_hparams('./hparams/MEMIT/gpt2-xl.yaml')
hparams.batch_size = 8  # Edit 8 samples at once

editor = BaseEditor.from_hparams(hparams)

metrics, edited_model, _ = editor.batch_edit(
    prompts=batch_prompts,
    target_new=batch_targets,
    ground_truth=batch_originals,
    subject=batch_subjects
)
```

#### 2. Sequential Editing for Lifelong Learning

```python
# For continuous knowledge updates (e.g., WISE, GRACE)
hparams = WISEHyperParams.from_hparams('./hparams/WISE/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)

# Edits are applied sequentially, each building on the previous
metrics, edited_model, _ = editor.edit(
    prompts=sequential_prompts,
    target_new=sequential_targets,
    sequential_edit=True  # Key parameter for continuous editing
)
```

#### 3. Using CLI Scripts for Datasets

The framework provides CLI scripts for batch processing datasets:

```bash
# Run editing on KnowEdit dataset
python examples/run_knowedit_llama2.py \
    --editing_method ROME \
    --hparams_dir ./hparams/ROME/llama-7b.yaml \
    --data_dir ./data/KnowEdit/counterfact/test_cf.json \
    --ds_size 100 \
    --metrics_save_dir ./results/
```

Sources: [edit.py:183-207](). [examples/run_knowedit_llama2.py:61-270](). [examples/run_zsre_llama2.py]().

## Hyperparameters and Configuration

Each editing method is configured through a `HyperParams` class that specifies model details, algorithm parameters, and evaluation settings.

### Hyperparameter Structure

```mermaid
graph TD
    ConfigFile["YAML Config File<br/>e.g., hparams/ROME/llama-7b.yaml"] --> Load["HyperParams.from_hparams(path)"]
    
    Load --> ModelConfig["Model Configuration:<br/>- model_name<br/>- model_class<br/>- tokenizer_class<br/>- device"]
    
    Load --> AlgConfig["Algorithm Configuration:<br/>- alg_name<br/>- layers (for ROME/MEMIT)<br/>- v_lr, v_num_grad_steps (for ROME)<br/>- edit_lr (for MEND)"]
    
    Load --> EvalConfig["Evaluation Configuration:<br/>- max_length<br/>- batch_size<br/>- evaluation_type"]
    
    ModelConfig --> Initialize["BaseEditor.__init__(hparams)"]
    AlgConfig --> Initialize
    EvalConfig --> Initialize
```

### Common Hyperparameter Fields

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `model_name` | str | Path or HuggingFace model ID | `"./hugging_cache/llama-2-7b"` |
| `alg_name` | str | Algorithm identifier (key in ALG_DICT) | `"ROME"`, `"MEMIT"`, `"MEND"` |
| `device` | int/str | GPU device ID | `0`, `1`, `"cuda:0"` |
| `model_parallel` | bool | Enable model parallelism | `true`, `false` |
| `batch_size` | int | Batch size for batch editing | `1`, `8`, `16` |
| `layers` | List[int] | Target layers for editing | `[5, 6, 7, 8, 9]` |
| `evaluation_type` | str | Evaluation mode | `"token_em"`, `"LLM-judge"` |

### Algorithm-Specific Parameters

#### ROME/MEMIT Parameters ([hparams/ROME/](), [hparams/MEMIT/]())
```yaml
alg_name: "ROME"
layers: [5]           # Which transformer layers to edit
v_lr: 5e-1            # Learning rate for finding optimal edit
v_num_grad_steps: 20  # Optimization steps
clamp_norm_factor: 4  # Constraint on edit magnitude
kl_factor: 0.0625     # KL divergence weight
mom2_adjustment: true # Use momentum for stability
```

#### MEND Parameters ([hparams/MEND/llama-7b.yaml:23-47]())
```yaml
alg_name: "MEND"
inner_params:         # Parameters to edit
  - model.layers.29.mlp.gate_proj.weight
  - model.layers.30.mlp.up_proj.weight
edit_lr: 1e-4         # Edit learning rate
lr_lr: 1e-4           # Meta-learning rate
n_hidden: 1           # Hypernetwork layers
rank: 1920            # Low-rank constraint
```

#### IKE Parameters
```yaml
alg_name: "IKE"
k: 10                           # Number of in-context examples
sentence_model_name: "all-mpnet-base-v2"  # Sentence encoder
```

### Evaluation Modes

The framework supports two evaluation paradigms configured via `hparams.evaluation_type`:

#### Teacher-Forcing Evaluation (Default)
- Uses token-level exact match
- Evaluates via `test_prediction_acc()` ([easyeditor/evaluate/evaluate_utils.py:235-310]())
- Fast and deterministic

#### LLM-as-Judge Evaluation
```python
hparams.evaluation_type = "LLM-judge"
hparams.api_key = "your_deepseek_api_key"  # Or OpenAI key
```
- Uses LLM to judge semantic correctness
- Implemented in `test_prediction_acc_LLM_judge()` ([easyeditor/evaluate/evaluate_utils.py:103-166]())
- More aligned with real-world usage but slower and requires API access

Sources: [hparams/ROME/](). [hparams/MEND/llama-7b.yaml:23-47](). [easyeditor/evaluate/evaluate_utils.py:103-166](). [easyeditor/editors/editor.py:55-146]().

## Performance Considerations

When using the Knowledge Editing Framework, consider these performance factors:

1. **GPU Memory Usage**: Different methods have varying memory requirements. Memory-based methods typically use less GPU memory than locate-then-edit methods.

2. **Editing Speed**: Methods like ROME and MEMIT require computing second-order momentum statistics, which can be computationally expensive. Setting `mom2_adjustment: false` in hyperparameters can speed up editing for ROME.

3. **Model Size**: Larger models require more resources. For very large models, consider using model parallelism by setting `model_parallel: true` in the hyperparameters.

4. **Batch Size**: For batch editing, carefully choose the `batch_size` parameter based on available memory and desired performance.

Sources: [examples/README.md:90-94](). [examples/WISE.md:206-207]().

---


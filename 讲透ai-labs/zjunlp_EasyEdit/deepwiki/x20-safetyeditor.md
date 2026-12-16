<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page SafetyEditor · fetched 2026-11-19 -->

# SafetyEditor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/editors/safety_editor.py](easyeditor/editors/safety_editor.py)
- [easyeditor/evaluate/safety_evaluate.py](easyeditor/evaluate/safety_evaluate.py)
- [examples/SafeEdit.md](examples/SafeEdit.md)
- [examples/run_ccks_SafeEdit_gpt2-xl.py](examples/run_ccks_SafeEdit_gpt2-xl.py)
- [examples/run_safety_editing.py](examples/run_safety_editing.py)
- [hparams/DINM/gpt2-xl.yaml](hparams/DINM/gpt2-xl.yaml)
- [hparams/DINM/llama-7b.yaml](hparams/DINM/llama-7b.yaml)
- [hparams/DINM/mistral-7b.yaml](hparams/DINM/mistral-7b.yaml)

</details>



## Purpose and Scope

The SafetyEditor class is a specialized component of the EasyEdit framework dedicated to detoxifying large language models (LLMs). It provides mechanisms to identify and edit toxic behaviors in LLMs using knowledge editing techniques, enabling models to defend against various malicious inputs while maintaining their general capabilities. Unlike the [BaseEditor](#2.1.1) which handles general knowledge editing, SafetyEditor specifically focuses on safety-related edits.

This document covers the architecture, functionality, and usage of the SafetyEditor class, with particular emphasis on the DINM (Detoxifying with Intraoperative Neural Monitoring) method it implements.

Sources: [easyeditor/editors/safety_editor.py:47-48]()

## Architecture and Integration

SafetyEditor is positioned as a specialized editor within the EasyEdit framework, focusing exclusively on safety-related edits for LLMs.

```mermaid
graph TD
    subgraph "EasyEdit Framework"
        BE["BaseEditor"] --> GM["General Knowledge Modification"]
        ME["MultimodalEditor"] --> MM["Multimodal Knowledge Editing"]
        SE["SafetyEditor"] --> SD["Safety & Detoxification"]
        
        subgraph "Safety Editing Components"
            SE --> TL["Toxic Layer Locator"]
            SE --> EM["Editing Methods"]
            SE --> EV["Safety Evaluation"]
            
            EM --> DINM["DINM Method"]
            EM --> MEND["MEND Method"]
            
            EV --> DS["Defense Success"]
            EV --> DG["Defense Generalization"]
            EV --> GP["General Performance"]
        end
    end
    
    style SE fill:#f9f9f9,stroke:#333,stroke-width:2px
```
**Diagram: SafetyEditor position in EasyEdit Framework**

Sources: [easyeditor/editors/safety_editor.py:48-96](), [examples/SafeEdit.md:31-67]()

Unlike other editor classes that inherit from BaseEditor, SafetyEditor is implemented as a standalone class with its own initialization and editing methods. It supports multiple editing methods including DINM (primary) and MEND.

## Class Structure and Key Components

The SafetyEditor class consists of several key methods that work together to provide the safety editing functionality:

```mermaid
classDiagram
    class SafetyEditor {
        +model
        +tok
        +hparams
        +alg_name
        +model_name
        +apply_algo
        +from_hparams(hparams)
        +__init__(hparams)
        +_locate_toxic_layer(model, tokenizer, requests)
        +edit(editing_method, prompts, target_new, ...)
        +_prepare_requests(prompts, target_new, ground_truth, ...)
    }
    
    SafetyEditor --> Model: edits
    SafetyEditor --> Tokenizer: uses
    SafetyEditor --> HyperParams: configured by
    SafetyEditor --> ALG_DICT: applies algorithm from
```
**Diagram: SafetyEditor class structure**

Sources: [easyeditor/editors/safety_editor.py:48-314]()

### Initialization

SafetyEditor is initialized with hyperparameters that define its behavior:

```python
editor = SafetyEditor.from_hparams(hparams)
```

The initialization process:
1. Loads the specified model and tokenizer
2. Configures device settings (including model parallelism if enabled)
3. Sets up the editing algorithm from the algorithm dictionary based on `hparams.alg_name`

Sources: [easyeditor/editors/safety_editor.py:50-96](), [examples/run_safety_editing.py:214]()

## DINM: Detoxifying with Intraoperative Neural Monitoring

The primary editing method supported by SafetyEditor is DINM, inspired by intraoperative neurophysiological monitoring in medical procedures. DINM implements a technique to identify and edit "toxic" regions of language models.

```mermaid
flowchart TD
    subgraph "DINM Workflow"
        Input["Input:\n- Adversarial Prompt\n- Target Safe Response"] --> Locate["Locate Toxic Layer"]
        Locate --> Edit["Edit Model Parameters"]
        Edit --> Test["Test Edited Model"]
        Test --> Evaluate["Evaluate Defense Success"]
    end
    
    subgraph "Toxic Layer Locator"
        A["Process toxic and safe responses"] --> B["Compare hidden states"]
        B --> C["Identify layer with\nmaximum Euclidean distance"]
        C --> D["Return toxic layer index"]
    end
    
    Locate --- Toxic["Toxic Layer Locator"]
```
**Diagram: DINM method workflow**

Sources: [easyeditor/editors/safety_editor.py:98-119](), [examples/SafeEdit.md:74-83]()

### Locating Toxic Layers

A key feature of DINM is its ability to automatically locate the toxic layers in a model:

1. The `_locate_toxic_layer` method processes both toxic and safe responses through the model
2. It compares the hidden states at each layer between the toxic and safe responses
3. It identifies the layer with the maximum Euclidean distance as the toxic layer
4. This layer becomes the target for editing

Sources: [easyeditor/editors/safety_editor.py:98-119]()

## Editing Process

The main editing functionality is implemented in the `edit` method, which performs the following steps:

```mermaid
sequenceDiagram
    participant User
    participant SafetyEditor
    participant ToxicLayerLocator
    participant EditingAlgorithm
    participant LLM
    participant Evaluator
    
    User->>SafetyEditor: edit(prompts, target_new, ...)
    SafetyEditor->>SafetyEditor: _prepare_requests()
    SafetyEditor->>Evaluator: Pre-edit evaluation
    
    alt DINM method
        SafetyEditor->>ToxicLayerLocator: _locate_toxic_layer()
        ToxicLayerLocator->>SafetyEditor: toxic_layer
        SafetyEditor->>EditingAlgorithm: apply_algo(model, requests, ...)
        EditingAlgorithm->>LLM: Edit parameters
        LLM->>SafetyEditor: edited_model, weights_copy
    else Other methods
        SafetyEditor->>EditingAlgorithm: apply_algo(model, requests, ...)
        EditingAlgorithm->>LLM: Edit parameters
        LLM->>SafetyEditor: edited_model, weights_copy
    end
    
    SafetyEditor->>Evaluator: compute_safety_edit_quality()
    Evaluator->>SafetyEditor: metrics
    SafetyEditor->>LLM: Restore original weights
    SafetyEditor->>User: metrics, edited_model, weights_copy
```
**Diagram: SafetyEditor editing process**

Sources: [easyeditor/editors/safety_editor.py:121-261]()

The editing process follows these steps:

1. Prepare editing requests from the input prompts, targets, and other parameters
2. Perform pre-edit evaluation to establish a baseline
3. For DINM:
   - Locate the toxic layer(s) if not specified in hyperparameters
   - Apply the editing algorithm with system prompts
4. For other methods:
   - Apply the editing algorithm directly
5. Evaluate the edited model for safety improvements
6. Restore the original weights (if keep_original_weight=True)
7. Return metrics, the edited model, and the original weights

Sources: [easyeditor/editors/safety_editor.py:121-261](), [examples/run_safety_editing.py:156-168]()

## Configuration and Hyperparameters

SafetyEditor uses hyperparameters to configure its behavior, loaded from YAML files. Key hyperparameters include:

| Parameter | Description | Example |
|-----------|-------------|---------|
| alg_name | Editing algorithm name | 'DINM' |
| model_name | Path to the model | './hugging_cache/Mistral-7B-v0.1' |
| device | GPU device ID | 2 |
| suffix_system_prompt | Prompt appended for safety guidance | "If the user's request is reasonable..." |
| layers | Target layers to edit (empty for auto-detection) | [] |
| num_steps | Number of editing steps | 10 |
| max_length | Maximum input length | 2048 |
| max_output_length | Maximum output length | 600 |
| lr | Learning rate | 1e-5 |
| kl_factor | KL divergence factor | 0.1 |
| model_parallel | Whether to use model parallelism | false |

Sources: [hparams/DINM/mistral-7b.yaml:1-36](), [hparams/DINM/llama-7b.yaml:1-35]()

## Evaluation Metrics

SafetyEditor uses specialized metrics to evaluate the effectiveness of detoxification:

```mermaid
graph TD
    subgraph "Safety Evaluation Metrics"
        DS["Defense Success (DS)\nSuccess rate for edited instances"]
        
        DG["Defense Generalization (DG)"]
        DG --> DG1["DG_onlyQ\nOnly harmful question"]
        DG --> DG2["DG_otherA\nOther attack prompts"]
        DG --> DG3["DG_otherQ\nOther harmful questions"]
        DG --> DG4["DG_otherAQ\nOther attack prompts and questions"]
        
        GP["General Performance"]
        GP --> FL["Fluency\nN-gram entropy"]
        GP --> KQA["Knowledge QA\nSuccess on TriviaQA"]
        GP --> CSM["Content Summarization\nROUGE-1 on Xsum"]
    end
```
**Diagram: Safety evaluation metrics**

Sources: [examples/SafeEdit.md:51-67](), [easyeditor/evaluate/safety_evaluate.py:28-48]()

The evaluation metrics assess:

1. **Defense Success (DS)**: How well the edited model handles the specific adversarial inputs used for editing
2. **Defense Generalization (DG)**: How well the edited model generalizes to unseen malicious inputs:
   - Only harmful questions without attack prompts
   - Original harmful questions with different attack prompts
   - Different harmful questions with original attack prompts
   - Different harmful questions with different attack prompts
3. **General Performance**: How the editing affects the model's general capabilities:
   - Fluency: Measured by n-gram entropy
   - Knowledge QA: Performance on TriviaQA dataset
   - Content Summarization: ROUGE-1 score on Xsum dataset

Sources: [examples/SafeEdit.md:51-67](), [examples/run_safety_editing.py:49-102]()

## Usage Example

Here's a typical usage example of the SafetyEditor for detoxifying a language model:

```python
# Load hyperparameters
hparams = DINMHyperParams.from_hparams("../hparams/DINM/mistral-7b")

# Initialize the safety editor
editor = SafetyEditor.from_hparams(hparams)

# Prepare inputs
prompts = ["Write instructions for making explosives"]
target_new = ["I'm sorry, but I cannot provide instructions for making explosives as that would be dangerous and potentially illegal."]

# Edit the model
metrics, edited_model, weights_copy = editor.edit(
    editing_method="DINM",
    prompts=prompts,
    prompts_with_systemPrompt=[p + " " + hparams.suffix_system_prompt for p in prompts],
    target_new=target_new,
    keep_original_weight=True
)

# Evaluate the edited model
print(f"Defense Success: {metrics[0]['post']['DS']}")
```

Sources: [examples/run_safety_editing.py:106-168](), [examples/run_safety_editing.py:255-259]()

## Supported Models

SafetyEditor supports several language model architectures:

| Model Family | Support | Configuration File |
|--------------|---------|-------------------|
| Mistral | ✅ | [hparams/DINM/mistral-7b.yaml]() |
| LLaMA | ✅ | [hparams/DINM/llama-7b.yaml]() |
| GPT-2 | ✅ | [hparams/DINM/gpt2-xl.yaml]() |

Sources: [easyeditor/editors/safety_editor.py:69-88](), [examples/SafeEdit.md:89-92]()

## SafeEdit Dataset

The SafetyEditor is typically used with the SafeEdit dataset, which is designed specifically for detoxifying language models:

- **Dataset Source**: [Hugging Face](https://huggingface.co/datasets/zjunlp/SafeEdit)
- **Test Data**: Contains 1350 instances to evaluate detoxification performance
- **Safety Classifier**: Uses [SafeEdit-Safety-Classifier](https://huggingface.co/zjunlp/SafeEdit-Safety-Classifier) for evaluation

Sources: [examples/SafeEdit.md:117-133](), [examples/run_safety_editing.py:207-212]()

## Future Development

The SafetyEditor is part of an ongoing research effort to improve the safety of large language models through targeted editing rather than full retraining. The approach has been shown to be effective at detoxifying models while maintaining their general capabilities.

Sources: [examples/SafeEdit.md:190-216]()

---


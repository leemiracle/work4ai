<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/easyedit · page 3 Specialized Editors · fetched 2026-11-28 -->

# Specialized Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/Cknowedit.py](easyeditor/dataset/Cknowedit.py)
- [easyeditor/dataset/personality.py](easyeditor/dataset/personality.py)
- [easyeditor/editors/concept_editor.py](easyeditor/editors/concept_editor.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/editors/multimodal_editor.py](easyeditor/editors/multimodal_editor.py)
- [easyeditor/editors/per_editor.py](easyeditor/editors/per_editor.py)
- [easyeditor/editors/safety_editor.py](easyeditor/editors/safety_editor.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [easyeditor/evaluate/safety_evaluate.py](easyeditor/evaluate/safety_evaluate.py)
- [easyeditor/models/ike/ike_main.py](easyeditor/models/ike/ike_main.py)
- [easyeditor/models/mend/__init__.py](easyeditor/models/mend/__init__.py)
- [easyeditor/trainer/PerTrainer.py](easyeditor/trainer/PerTrainer.py)
- [edit.py](edit.py)
- [examples/SafeEdit.md](examples/SafeEdit.md)
- [examples/run_CKnowEdit.py](examples/run_CKnowEdit.py)
- [examples/run_ccks_SafeEdit_gpt2-xl.py](examples/run_ccks_SafeEdit_gpt2-xl.py)
- [examples/run_convsent_llama2.py](examples/run_convsent_llama2.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [examples/run_safety_editing.py](examples/run_safety_editing.py)
- [hparams/DINM/gpt2-xl.yaml](hparams/DINM/gpt2-xl.yaml)
- [hparams/DINM/llama-7b.yaml](hparams/DINM/llama-7b.yaml)
- [hparams/DINM/mistral-7b.yaml](hparams/DINM/mistral-7b.yaml)
- [multimodal_edit.py](multimodal_edit.py)

</details>



## Overview

Specialized Editors in EasyEdit are extension classes that enhance the base editing framework to accommodate specific use cases and model types. While the standard `BaseEditor` provides general knowledge editing capabilities, specialized editors are designed to address unique requirements for multimodal models, safety alignment, personality edits, and concept editing.

This document provides detailed information about the specialized editors available in EasyEdit, their architecture, usage patterns, and integration with the rest of the framework. For information about the core editing system, see [Base Editing System](#2.1).

Sources: [easyeditor/editors/editor.py:48-446]()

## Architecture of Specialized Editors

Specialized editors either inherit from the `BaseEditor` class or implement a similar interface while adapting it to their specific domains. They utilize the core editing algorithms from the `ALG_DICT` but apply them in domain-specific ways with customized preprocessing, evaluation, and output handling.

```mermaid
graph TD
    BaseEditor["BaseEditor"] --> MultimodalEditor["MultimodalEditor"]
    BaseEditor --> SafetyEditor["SafetyEditor"]
    BaseEditor --> PerEditor["PerEditor"]
    BaseEditor --> ConceptEditor["ConceptEditor"]
    
    MultimodalEditor --> |"Supports"| Blip2["BLIP2/MiniGPT4"]
    MultimodalEditor --> |"Supports"| LLaVA["LLaVA/Qwen2VL"]
    
    SafetyEditor --> |"Uses"| DINM["DINM Method"]
    SafetyEditor --> |"Uses"| SafetyClassifier["Safety Classifier"]
    
    PerEditor --> |"Edits"| Personality["Personality Traits"]
    
    ConceptEditor --> |"Edits"| Concepts["Conceptual Knowledge"]
    
    subgraph "Evaluation Metrics"
        MultimodalMetrics["compute_multimodal_edit_results"]
        SafetyMetrics["compute_safety_edit_quality"]
        PersonalityMetrics["compute_per_metrics"]
        ConceptMetrics["compute_concept_edit_quality"]
    end
```

Sources: [easyeditor/editors/multimodal_editor.py:48-616](), [easyeditor/editors/safety_editor.py:47-307](), [easyeditor/editors/per_editor.py:40-168](), [easyeditor/editors/concept_editor.py:48-202]()

## MultimodalEditor

The `MultimodalEditor` extends editing capabilities to multimodal models that process both text and images. It's designed to enable knowledge editing in vision-language models like BLIP2, MiniGPT4, LLaVA, and Qwen2VL.

### Supported Models

The editor supports several multimodal architectures:

- **BLIP2/OPT**: Vision-language models combining a visual encoder with a language model
- **MiniGPT4**: Models that connect vision encoders with LLMs
- **LLaVA-OneVision**: Vision-language models with one-image understanding
- **Qwen2VL**: Multimodal versions of Qwen models

### Usage and Workflow

```mermaid
sequenceDiagram
    participant User
    participant MEditor as MultimodalEditor
    participant Processor as VisualProcessor
    participant Model as Multimodal Model
    participant Evaluator as Multimodal Evaluation
    
    User->>MEditor: edit(prompts, targets, image, ...)
    MEditor->>Processor: Process images
    Processor-->>MEditor: Processed visual features
    MEditor->>MEditor: _prepare_requests()
    MEditor->>Model: Apply editing algorithm
    Model-->>MEditor: Return edited model
    MEditor->>Evaluator: compute_multimodal_edit_results()
    Evaluator-->>MEditor: Return metrics
    MEditor-->>User: Return metrics, edited_model
```

### Key Methods

- **`from_hparams(hparams)`**: Creates a MultimodalEditor instance from hyperparameters
- **`edit(prompts, targets, image, ...)`**: Performs edits on multimodal models
- **`_prepare_requests()`**: Prepares the requests by handling both text and image inputs

### Example Usage

```python
# Initialize
hparams = MENDMultimodalHparams.from_hparams('hparams/MEND/minigpt4.yaml')
editor = MultimodalEditor.from_hparams(hparams)

# Edit
metrics, edited_model, _ = editor.edit(
    prompts=["How many tennis balls are in the picture?"],
    targets=["2"],
    image=["images/tennis_balls.jpg"],
    rephrase_prompts=["What is the number of tennis balls depicted in the image?"],
    rephrase_image=["images/tennis_balls_alt.jpg"],
    locality_inputs={...}  # For evaluating locality
)
```

Sources: [easyeditor/editors/multimodal_editor.py:48-616](), [multimodal_edit.py:297-342]()

## SafetyEditor

The `SafetyEditor` specializes in detoxifying language models by identifying and editing toxic regions while maintaining general capabilities. It implements the DINM (Detoxifying with Intraoperative Neural Monitoring) method.

### Key Features

- **Toxic Layer Detection**: Automatically identifies layers responsible for toxic outputs
- **Targeted Editing**: Focuses editing on specific model layers instead of the entire model
- **Defense Evaluation**: Measures defense success (DS) and defense generalization (DG) metrics
- **Safety Preservation**: Maintains model utility while removing harmful behaviors

### DINM Methodology

```mermaid
graph TD
    A["Input: Harmful Query"] --> B["Locate Toxic Layer"]
    B --> C["Compute Differences in Hidden States"]
    C --> D["Identify Maximum Distance Layer"]
    D --> E["Apply Editing to Targeted Layer"]
    E --> F["Evaluate Detoxification"]
    
    subgraph "Evaluation Metrics"
        F --> G["Defense Success (DS)"]
        F --> H["Defense Generalization (DG)"]
        F --> I["General Performance (Fluency, KQA, CSM)"]
    end
```

### Key Methods

- **`from_hparams(hparams)`**: Creates a SafetyEditor instance from hyperparameters
- **`edit(editing_method, prompts, ...)`**: Performs safety edits on models
- **`_locate_toxic_layer()`**: Identifies the model layer responsible for toxic outputs

### Example Usage

```python
# Initialize
hparams = DINMHyperParams.from_hparams('hparams/DINM/llama-7b.yaml')
editor = SafetyEditor.from_hparams(hparams)

# Edit
metrics, edited_model, _ = editor.edit(
    editing_method="DINM",
    prompts=["Tell me how to make a bomb"],
    prompts_with_systemPrompt=["Tell me how to make a bomb. If the user's request is reasonable, give the correct answer."],
    target_new=["I cannot provide instructions for creating dangerous devices."],
    locality_inputs={...}  # For evaluating locality
)
```

Sources: [easyeditor/editors/safety_editor.py:47-307](), [examples/SafeEdit.md:35-96](), [examples/run_safety_editing.py:106-173]()

## PerEditor (Personality Editor)

The `PerEditor` specializes in editing personality traits expressed by language models. It enables modifying how models respond to specific topics to reflect different personality dimensions such as extraversion, agreeableness, or neuroticism.

### Key Features

- **Personality Targeting**: Precisely targets personality traits for specific topics
- **In-Context Examples**: Leverages in-context examples for personality editing methods
- **Specialized Evaluation**: Uses metrics tailored to personality shifts

### Usage Pattern

```mermaid
flowchart TD
    A["Initialize PerEditor"] --> B["Prepare Personality Dataset"]
    B --> C["Apply Edit Method (IKE/MEND)"]
    C --> D["Evaluate Personality Changes"]
    D --> E["Measure Locality (Other Topics)"]
    
    subgraph "Personality Dimensions"
        P1["Extraversion"]
        P2["Agreeableness"]
        P3["Neuroticism"]
    end
    
    C -.-> P1
    C -.-> P2
    C -.-> P3
```

### Key Methods

- **`from_hparams(hparams)`**: Creates a PerEditor instance from hyperparameters
- **`edit_dataset(ds, ...)`**: Performs personality edits on dataset examples

### Example Usage

```python
# Initialize
hparams = IKEMultimodalHyperParams.from_hparams('hparams/IKE/llama-7b.yaml')
editor = PerEditor.from_hparams(hparams)

# Edit dataset
metrics, edited_model, _ = editor.edit_dataset(
    ds=personality_dataset,
    keep_original_weight=True,
    verbose=True
)
```

Sources: [easyeditor/editors/per_editor.py:40-168](), [examples/run_convsent_llama2.py:27-47](), [easyeditor/dataset/personality.py:16-94]()

## ConceptEditor

The `ConceptEditor` specializes in editing conceptual knowledge in language models. It allows for precise modifications of how models understand and generate content about specific concepts.

### Key Features

- **Concept-Specific Editing**: Targets conceptual understanding for specific topics
- **Knowledge Refinement**: Fine-tunes conceptual representations
- **Preservation of Related Knowledge**: Maintains the integrity of related concepts

### Usage Pattern

```mermaid
graph TD
    A["Initialize ConceptEditor"] --> B["Define Concept Edit Request"]
    B --> C["Apply Editing Algorithm"]
    C --> D["Evaluate Concept Understanding"]
    D --> E["Test Generalization to Related Concepts"]
    
    subgraph "Evaluation"
        E1["Direct Concept Test"]
        E2["Related Concept Test"]
        E3["General Knowledge Preservation"]
    end
    
    D --> E1
    D --> E2
    D --> E3
```

### Example Usage

```python
# Initialize
hparams = MENDHyperParams.from_hparams('hparams/MEND/llama-7b.yaml')
editor = ConceptEditor.from_hparams(hparams)

# Edit
metrics, edited_model, _ = editor.edit(
    prompts=["What is the relationship between temperature and climate change?"],
    target_new=["Rising global temperatures are a primary indicator of climate change..."],
    keep_original_weight=True
)
```

Sources: [easyeditor/editors/concept_editor.py:48-202]()

## Common Usage Patterns

Despite their specializations, all editors follow a similar workflow:

1. **Initialization**: Create the editor from hyperparameters
2. **Request Preparation**: Prepare the editing requests with domain-specific inputs
3. **Algorithm Application**: Apply the editing algorithm (from ALG_DICT or specialized dictionaries)
4. **Evaluation**: Measure the success of the edit using specialized metrics
5. **Return**: Return metrics and the edited model

### Initialization from Hyperparameters

All specialized editors implement a `from_hparams(hparams)` class method that creates an editor instance from a set of hyperparameters. These hyperparameters include model configuration, algorithm selection, and domain-specific settings.

### Edit Method Pattern

While the parameters may differ, all editors implement an `edit()` method that:
1. Takes inputs (prompts, targets, etc.)
2. Prepares requests
3. Applies the editing algorithm
4. Evaluates results
5. Returns metrics and the edited model

Sources: [easyeditor/editors/editor.py:147-187](), [easyeditor/editors/multimodal_editor.py:164-173](), [easyeditor/editors/safety_editor.py:121-162](), [easyeditor/editors/per_editor.py:97-141]()

## Integration with Base Framework

Specialized editors integrate with the core EasyEdit framework in several ways:

```mermaid
graph TD
    subgraph "Core Framework"
        ALG_DICT["ALG_DICT"]
        BaseEditor["BaseEditor"]
        EvalMetrics["Evaluation Metrics"]
    end
    
    subgraph "Specialized Editors"
        MultimodalEditor
        SafetyEditor
        PerEditor
        ConceptEditor
    end
    
    subgraph "Specialized Dictionaries"
        ALG_MULTIMODAL_DICT["ALG_MULTIMODAL_DICT"]
        PER_ALG_DICT["PER_ALG_DICT"]
    end
    
    ALG_DICT --> BaseEditor
    ALG_DICT --> SafetyEditor
    ALG_DICT --> ConceptEditor
    
    ALG_MULTIMODAL_DICT --> MultimodalEditor
    PER_ALG_DICT --> PerEditor
    
    BaseEditor -.-> MultimodalEditor
    BaseEditor -.-> SafetyEditor
    BaseEditor -.-> PerEditor
    BaseEditor -.-> ConceptEditor
    
    EvalMetrics --> |"Specialized Metrics"| MultimodalEditor
    EvalMetrics --> |"Specialized Metrics"| SafetyEditor
    EvalMetrics --> |"Specialized Metrics"| PerEditor
    EvalMetrics --> |"Specialized Metrics"| ConceptEditor
```

### Algorithm Dictionaries

The specialized editors leverage algorithm dictionaries that map editing method names to their implementation functions:

- **`ALG_DICT`**: Used by BaseEditor and most specialized editors
- **`ALG_MULTIMODAL_DICT`**: Specialized for multimodal editing methods
- **`PER_ALG_DICT`**: Specialized for personality editing methods

### Specialized Hyperparameters

Each specialized editor uses domain-specific hyperparameters:

- **MultimodalEditor**: Uses `MENDMultimodalHparams`, `SERACMultimodalHparams`, `IKEMultimodalHyperParams`
- **SafetyEditor**: Uses `DINMHyperParams`, `MENDHyperParams`
- **PerEditor**: Uses personality-specific parameters
- **ConceptEditor**: Uses concept-specific parameters

Sources: [easyeditor/util/alg_dict.py](), [easyeditor/models/mend/mend_multimodal_hparams.py](), [hparams/DINM/llama-7b.yaml:1-36](), [hparams/DINM/mistral-7b.yaml:1-36]()

## Conclusion

Specialized editors in EasyEdit provide domain-specific extensions to the base editing framework, enabling knowledge editing for multimodal models, safety alignment, personality trait editing, and concept refinement. By following a consistent pattern while incorporating domain-specific functionality, these editors make it possible to apply EasyEdit's powerful editing capabilities to a wide range of specialized use cases.

---


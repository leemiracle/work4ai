# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/WISE.md](examples/WISE.md)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [figs/wise_dongtu.gif](figs/wise_dongtu.gif)
- [hparams/LoRA/chatglm4-9b.yaml](hparams/LoRA/chatglm4-9b.yaml)
- [hparams/R-ROME/chatglm4-9b.yaml](hparams/R-ROME/chatglm4-9b.yaml)

</details>



EasyEdit is a comprehensive framework designed for knowledge editing in Large Language Models (LLMs), enabling users to modify model behavior efficiently without full retraining. It provides a unified interface for implementing, applying, and evaluating various knowledge editing techniques across different LLM architectures.

For information about specific editing methods, see [Knowledge Editing Methods](#2.2). For the architectural details, see [Base Editing System](#2.1).

## Purpose and Scope

EasyEdit addresses several critical needs when working with LLMs:

- **Knowledge Updates**: Modifying outdated or incorrect factual knowledge in pretrained models
- **Safety and Alignment**: Removing harmful outputs or detoxifying model responses
- **Multimodal Editing**: Modifying knowledge in models that process both text and images
- **Personality Adjustment**: Editing opinions or response styles to reflect different personalities

The framework supports models ranging from 1B to 65B parameters, including GPT-2, GPT-J, GPT-Neo, LLaMA, T5, Baichuan, ChatGLM, InternLM, Qwen, and Mistral.

Sources: [README.md:260-277]()

## Framework Architecture

The EasyEdit framework consists of three primary components:

```mermaid
graph TD
    A["EasyEdit Framework"] --> B["Editor Components"]
    A --> C["Editing Methods"]
    A --> D["Evaluation Metrics"]
    
    B --> B1["BaseEditor"]
    B --> B2["MultimodalEditor"]
    B --> B3["PerEditor"]
    B --> B4["SafetyEditor"]
    B --> B5["ConceptEditor"]
    
    C --> C1["Memory-based"]
    C --> C2["Meta-learning"]
    C --> C3["Locate-then-edit"]
    C --> C4["Fine-tuning"]
    
    D --> D1["Reliability"]
    D --> D2["Generalization"]
    D --> D3["Locality"]
    D --> D4["Portability"]
    D --> D5["Efficiency"]
    
    E["EasySteer/EasyEdit2"] --> E1["Model Steering"]
```

Sources: [README.md:267-288](), [README.md:35-65]()

### Editor Components

The framework provides specialized editors for different editing scenarios:

- **BaseEditor**: Core component for factual knowledge editing in text-based LLMs
- **MultimodalEditor**: For editing multimodal models (text+image)
- **SafetyEditor**: Specialized for detoxifying language models
- **PerEditor**: For editing personality traits in LLMs
- **ConceptEditor**: For editing conceptual knowledge

Sources: [README.md:274-276]()

### Editing Methods

EasyEdit implements a wide range of knowledge editing methods organized into four main categories:

```mermaid
graph TD
    A["Knowledge Editing Methods"] --> B["Memory-based"]
    A --> C["Meta-learning"]
    A --> D["Locate-then-edit"]
    A --> E["Fine-tuning"]
    
    B --> B1["SERAC"]
    B --> B2["IKE"]
    B --> B3["WISE"]
    B --> B4["MELO"]
    B --> B5["GRACE"]
    
    C --> C1["MEND"]
    C --> C2["InstructEdit"]
    C --> C3["MALMEN"]
    
    D --> D1["ROME"]
    D --> D2["MEMIT"]
    D --> D3["R-ROME"]
    D --> D4["KN"]
    D --> D5["PMET"]
    D --> D6["DINM"]
    D --> D7["EMMET"]
    
    E --> E1["FT-L"]
    E --> E2["AdaLoRA"]
    E --> E3["LoRA"]
    E --> E4["QLoRA"]
```

Sources: [README.md:280-283](), [README.md:289-311]()

## Knowledge Editing Workflow

The editing workflow in EasyEdit follows a standardized pattern:

```mermaid
sequenceDiagram
    participant User
    participant Editor as "BaseEditor"
    participant ALG_DICT as "Algorithm Dictionary"
    participant Method as "Editing Method"
    participant Model as "Language Model"
    participant Evaluator as "Evaluation Metrics"
    
    User->>Editor: edit(prompts, target_new)
    Editor->>Editor: _prepare_requests()
    Editor->>ALG_DICT: Select algorithm based on hparams.alg_name
    ALG_DICT->>Method: apply_X_to_model()
    Method->>Model: Modify weights/behavior
    Method-->>Editor: Return edited_model, weights
    Editor->>Evaluator: compute_edit_quality()
    Evaluator->>Model: Test reliability, locality, portability
    Evaluator-->>Editor: Return metrics
    Editor-->>User: Return metrics, edited_model
```

Sources: [README.md:55-65](), [README.md:271-277]()

## Editing Scenarios

EasyEdit supports multiple knowledge editing scenarios:

### Factual Knowledge Editing

- **Knowledge Insert**: Add new factual knowledge to the model
- **Knowledge Update**: Modify existing knowledge (e.g., updating outdated facts)
- **Knowledge Erase**: Remove sensitive or incorrect information

Sources: [README.md:186-202]()

### Safety Editing

Detoxify language models by making targeted edits to prevent harmful outputs while preserving performance on benign inputs. This uses specialized methods like DINM (Detoxifying Internal Neuron Memorization) to address safety concerns.

Sources: [README.md:207-208]()

### Multimodal Editing

Edit knowledge in models that process both text and images, such as image captioning models and visual question answering systems.

Sources: [README.md:212-214]()

### Personality Editing

Modify a model's opinions on specific topics to reflect different personality traits, based on the Big Five personality theory.

Sources: [README.md:217-235]()

### Conceptual Knowledge Editing

Edit high-level conceptual knowledge rather than just factual statements.

Sources: [README.md:547-568]()

## Editing Modes

EasyEdit supports two primary modes of knowledge editing:

### Single Knowledge Editing

Evaluates the performance of the model after a single edit. The model reloads the original weights after each edit.

```
θ' ← arg min(||f_θ(x_e) - y_e||)
```

### Continuous Knowledge Editing

Sequentially applies multiple edits, with evaluation performed after all updates:

```
θ' ← arg min Σ(||f_θ(x_e) - y_e||)
```

Sources: [README.md:168-180](), [examples/WISE.md:30-37]()

## Evaluation Metrics

EasyEdit provides comprehensive evaluation metrics:

- **Reliability**: Success rate of editing for given edit descriptors
- **Generalization**: Success rate within the editing scope (e.g., with rephrased queries)
- **Locality**: Whether unrelated outputs remain unchanged after editing
- **Portability**: Success on reasoning/application tasks (e.g., one-hop inference)
- **Efficiency**: Time and memory consumption of the editing process

Sources: [README.md:254-258]()

## Model Support

The framework supports a wide range of model architectures:

| **Method** | T5 | GPT series | LLaMA | Baichuan | ChatGLM | InternLM | Qwen | Mistral |
|:----------:|:--:|:----------:|:-----:|:--------:|:-------:|:--------:|:----:|:-------:|
| FT         | ✅  | ✅          | ✅     | ✅        | ✅       | ✅        | ✅    | ✅       |
| AdaLoRA    |    |            | ✅     |          | ✅       |          |      |         |
| SERAC      | ✅  | ✅          | ✅     |          |         |          |      |         |
| MEND       | ✅  | ✅          | ✅     | ✅        | ✅       | ✅        | ✅    | ✅       |
| ROME       |    | ✅          | ✅     | ✅        | ✅       | ✅        | ✅    | ✅       |
| MEMIT      |    | ✅          | ✅     | ✅        | ✅       | ✅        | ✅    | ✅       |
| WISE       |    | ✅          | ✅     | ✅        |         |          | ✅    |         |

Sources: [README.md:292-312]()

## EasySteer (EasyEdit2)

In addition to the main editing capabilities, EasyEdit includes EasySteer (also called EasyEdit2), which provides real-time steering of LLMs during inference without modifying internal parameters:

```mermaid
graph TD
    A["EasySteer/EasyEdit2"] --> B["Vector Generation"]
    A --> C["Vector Application"]
    A --> D["Evaluation"]
    
    B --> B1["Concept Activation Addition (CAA)"]
    B --> B2["LM-Steer"]
    B --> B3["SAE Feature Steering"]
    B --> B4["Vector Prompt"]
    
    C --> C1["Apply to Model Activations"]
    C --> C2["Generate Steered Text"]
    
    D --> D1["Perplexity"]
    D --> D2["Distinctness"]
    D --> D3["Safety"]
    D --> D4["Sentiment"]
    
    E["Configuration"] --> B
    E --> C
```

Unlike EasyEdit1.0, which updates internal parameters or introduces additional ones, EasyEdit2 enables real-time control during inference without retraining.

Sources: [README.md:30-32]()

## Benchmarks

EasyEdit provides several benchmarks for evaluating editing performance:

- **KnowEdit**: A comprehensive benchmark for factual knowledge editing
- **SafeEdit**: For evaluating safety-focused editing techniques
- **ConceptEdit**: For evaluating conceptual knowledge editing
- **Multimodal Editing (E-IC, E-VQA)**: For evaluating multimodal editing

Sources: [README.md:345-398]()

## Getting Started

To use EasyEdit, users can create an editor instance from hyperparameters and apply edits:

```python
from easyeditor import BaseEditor
from easyeditor.models.rome.rome_hparams import ROMEHyperParams

# Initialize editor from hyperparameters
hparams = ROMEHyperParams.from_hparams('./hparams/ROME/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)

# Edit the model
metrics, edited_model, _ = editor.edit(
    prompts=["Where was Albert Einstein born?"],
    target_new=["Albert Einstein was born in Berlin, Germany."],
)
```

The framework supports both individual editing operations and batch editing for efficiency.

Sources: [README.md:54-64](), [examples/WISE.md:82-110]()

## Recent Developments

EasyEdit is actively maintained and continues to expand its capabilities. Recent additions include:

- **EasyEdit2/EasySteer**: For real-time model steering during inference
- **WISE Method**: For lifelong model editing
- **AlphaEdit**: A newer knowledge editing method
- **Support for newer models**: Including Llama-3, Qwen2, and Mistral

Sources: [README.md:26-32](), [README.md:67-125]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easyeditor/dataset/Cknowedit.py](easyeditor/dataset/Cknowedit.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [easyeditor/models/__init__.py](easyeditor/models/__init__.py)
- [easyeditor/models/alphaedit/AlphaEdit_main.py](easyeditor/models/alphaedit/AlphaEdit_main.py)
- [easyeditor/models/dpo/__init__.py](easyeditor/models/dpo/__init__.py)
- [easyeditor/models/dpo/dpo_hparams.py](easyeditor/models/dpo/dpo_hparams.py)
- [easyeditor/models/dpo/dpo_main.py](easyeditor/models/dpo/dpo_main.py)
- [easyeditor/util/alg_dict.py](easyeditor/util/alg_dict.py)
- [edit.py](edit.py)
- [examples/WISE.md](examples/WISE.md)
- [examples/run_CKnowEdit.py](examples/run_CKnowEdit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [figs/wise_dongtu.gif](figs/wise_dongtu.gif)
- [hparams/LoRA/chatglm4-9b.yaml](hparams/LoRA/chatglm4-9b.yaml)
- [hparams/R-ROME/chatglm4-9b.yaml](hparams/R-ROME/chatglm4-9b.yaml)

</details>



This document provides a comprehensive overview of the EasyEdit framework's architecture. EasyEdit is a framework designed for knowledge editing in large language models (LLMs), allowing for efficient modification of model behavior without full retraining. For information about specific editing methods, see [Knowledge Editing Methods](#2.2), and for details on evaluation metrics, see [Benchmarks and Evaluation](#5).

## Core Architecture Overview

The EasyEdit framework is built with modularity and extensibility in mind, supporting various editing techniques through a unified interface. The architecture consists of several key components that work together to provide a seamless editing experience.

```mermaid
graph TD
    A["BaseEditor"] --> B["ALG_DICT"]
    B --> C1["Memory-based Methods"]
    B --> C2["Meta-learning Methods"]
    B --> C3["Locate-then-edit Methods"]
    B --> C4["Fine-tuning Methods"]
    
    A --> D["Evaluation System"]
    D --> D1["Reliability"]
    D --> D2["Generalization"]
    D --> D3["Locality"]
    D --> D4["Portability"]
    
    A --> E["Model Interface"]
    E --> E1["Hugging Face Models"]
    E --> E2["Tokenizers"]
    
    C1 --> M1["SERAC, IKE, GRACE, MELO, WISE"]
    C2 --> M2["MEND, InstructEdit, MALMEN"]
    C3 --> M3["ROME, MEMIT, KN, PMET, DINM"]
    C4 --> M4["FT, LoRA, AdaLoRA, QLoRA"]
```

**Architecture Diagram: Core Components of EasyEdit Framework**

Sources: [easyeditor/editors/editor.py:47-96](https://github.com/zjunlp/easyedit/blob/main/easyeditor/editors/editor.py), [easyeditor/util/alg_dict.py:23-44](https://github.com/zjunlp/easyedit/blob/main/easyeditor/util/alg_dict.py), [README.md:279-286](https://github.com/zjunlp/easyedit/blob/main/README.md)

The system follows a clear structural design where editing tasks are handled by the `BaseEditor` class, which delegates to specific algorithm implementations through the `ALG_DICT` dictionary. The framework supports multiple LLM architectures through adapters for different model types, and provides comprehensive evaluation metrics to assess edit quality.

## Editing Workflow

The editing process in EasyEdit follows a structured workflow that handles everything from request preparation to evaluation. The diagram below illustrates this process:

```mermaid
sequenceDiagram
    participant User
    participant Editor as BaseEditor
    participant ALG_DICT
    participant Method as Editing Method
    participant Model as LLM
    participant Evaluator as Evaluation Module
    
    User->>Editor: edit(prompts, target_new, ...)
    Editor->>Editor: _prepare_requests()
    Editor->>ALG_DICT: Select algorithm using hparams.alg_name
    ALG_DICT->>Method: Route to specific editing function
    Method->>Model: Modify model weights/behavior
    Method-->>Editor: Return edited_model, weights_copy
    Editor->>Evaluator: compute_edit_quality()
    Evaluator->>Model: Test reliability, locality, portability
    Evaluator-->>Editor: Return metrics
    Editor-->>User: Return metrics, edited_model
```

**Workflow Diagram: EasyEdit Editing Process**

Sources: [easyeditor/editors/editor.py:147-187](https://github.com/zjunlp/easyedit/blob/main/easyeditor/editors/editor.py), [easyeditor/editors/editor.py:276-401](https://github.com/zjunlp/easyedit/blob/main/easyeditor/editors/editor.py)

The workflow begins when a user calls the `edit()` method with the desired prompts and targets. The editor prepares requests, selects the appropriate algorithm, applies it to the model, evaluates the edit quality, and returns the edited model along with evaluation metrics.

## Component Interactions

The following diagram shows how the main components of EasyEdit interact with each other:

```mermaid
graph TD
    User["User API"] --> |"edit()/batch_edit()"| BE["BaseEditor"]
    BE --> |"selects method via"| AD["ALG_DICT"]
    BE --> |"initializes"| Model["Language Model"]
    BE --> |"evaluates edits with"| EM["Evaluation Metrics"]
    
    AD --> |"routes to"| EM1["Memory-based Methods"]
    AD --> |"routes to"| EM2["Meta-learning Methods"]
    AD --> |"routes to"| EM3["Locate-then-edit Methods"]
    AD --> |"routes to"| EM4["Fine-tuning Methods"]
    
    EM1 --> Model
    EM2 --> Model
    EM3 --> Model
    EM4 --> Model
    
    EM --> |"computes"| M1["Reliability"]
    EM --> |"computes"| M2["Generalization"]
    EM --> |"computes"| M3["Locality"]
    EM --> |"computes"| M4["Portability"]
    EM --> |"computes"| M5["Efficiency"]
    
    Model --> |"provides tokenization"| Tok["Tokenizer"]
```

**Component Interaction Diagram: EasyEdit System Components**

Sources: [easyeditor/editors/editor.py:54-145](https://github.com/zjunlp/easyedit/blob/main/easyeditor/editors/editor.py), [easyeditor/util/alg_dict.py:1-44](https://github.com/zjunlp/easyedit/blob/main/easyeditor/util/alg_dict.py), [easyeditor/evaluate/evaluate.py:34-96](https://github.com/zjunlp/easyedit/blob/main/easyeditor/evaluate/evaluate.py)

## BaseEditor Class

The `BaseEditor` class serves as the primary interface for model editing operations in EasyEdit. It provides methods for both individual and batch editing, handles the application of editing algorithms, and coordinates the evaluation of edited models.

```mermaid
classDiagram
    class BaseEditor {
        +from_hparams(hparams): BaseEditor
        +__init__(hparams)
        +edit(prompts, target_new, ...): metrics, edited_model, weights
        +batch_edit(prompts, target_new, ...): metrics, edited_model, weights
        +edit_requests(requests, ...): metrics, edited_model, weights
        +normal_edit(prompts, target_new, ...): None, edited_model, weights
        +generate_edit(prompts, target_new, ...): metrics, edited_model, weights
        -apply_algo: Function
    }
```

**BaseEditor Class Diagram: Key Methods and Properties**

Sources: [easyeditor/editors/editor.py:48-611](https://github.com/zjunlp/easyedit/blob/main/easyeditor/editors/editor.py)

The BaseEditor's key responsibilities include:

1. Initializing and loading the appropriate model and tokenizer
2. Selecting the editing algorithm based on hyperparameters
3. Applying the algorithm to the model
4. Evaluating the quality of the edits
5. Handling sequential vs. one-time edits
6. Supporting both individual and batch editing operations

The class can be instantiated directly or through the `from_hparams` class method, which creates an editor with the specified hyperparameters.

## Knowledge Editing Methods

EasyEdit supports a wide range of knowledge editing methods, categorized into four main types:

| Category | Methods | Description |
|----------|---------|-------------|
| Memory-based | SERAC, IKE, GRACE, MELO, WISE | Store and retrieve knowledge using external memory structures |
| Meta-learning | MEND, InstructEdit, MALMEN | Apply meta-learned update rules to modify model weights |
| Locate-then-edit | ROME, MEMIT, KN, PMET, DINM, R-ROME, EMMET | Identify and edit specific model components responsible for facts |
| Fine-tuning | FT-L, AdaLoRA, LoRA, QLoRA | Directly update model weights through fine-tuning approaches |

Sources: [easyeditor/util/alg_dict.py:23-44](https://github.com/zjunlp/easyedit/blob/main/easyeditor/util/alg_dict.py), [README.md:281-288](https://github.com/zjunlp/easyedit/blob/main/README.md)

Each method implements a specific approach to modifying model behavior and is accessed through the `ALG_DICT` mapping, which associates method names with their implementation functions. All methods conform to a consistent interface, taking a model, tokenizer, requests, and hyperparameters and returning an edited model.

## Evaluation System

EasyEdit includes a comprehensive evaluation system to assess the quality of edits along multiple dimensions:

```mermaid
graph TD
    E["Evaluation System"] --> R["Reliability"]
    E --> G["Generalization"]
    E --> L["Locality"]
    E --> P["Portability"]
    E --> F["Fluency"]
    
    R -->|"Did the edit succeed?"| R1["Exact match of target output"]
    G -->|"Does it work on rephrases?"| G1["Success on rephrase_prompt"]
    L -->|"Are unrelated inputs unchanged?"| L1["Output consistency on locality_inputs"]
    P -->|"Does it generalize?"| P1["Success on portability_inputs"]
    F -->|"Is generation natural?"| F1["N-gram entropy metrics"]
```

**Evaluation System Diagram: Key Metrics and Relationships**

Sources: [easyeditor/evaluate/evaluate.py:34-96](https://github.com/zjunlp/easyedit/blob/main/easyeditor/evaluate/evaluate.py), [easyeditor/evaluate/evaluate_utils.py:343-371](https://github.com/zjunlp/easyedit/blob/main/easyeditor/evaluate/evaluate_utils.py)

The evaluation metrics include:

- **Reliability**: The success rate of the edit on the original prompt
- **Generalization**: The success rate on rephrased versions of the original prompt
- **Locality**: Whether the edit affects unrelated inputs (minimal disruption is desired)
- **Portability**: Whether the edit generalizes to related inputs (e.g., synonyms, one-hop facts)
- **Fluency**: The text generation quality of the edited model

The evaluation is performed by the `compute_edit_quality` function, which calculates these metrics for both the original and edited models to provide a comprehensive assessment of the edit's impact.

## Model Support

EasyEdit supports a variety of language model architectures, with adapters for different model families:

```mermaid
graph LR
    EE["EasyEdit"] --> T5["T5 Models"]
    EE --> GPT["GPT Family Models"]
    EE --> LL["LLaMA Models"]
    EE --> BC["Baichuan Models"]
    EE --> CG["ChatGLM Models"]
    EE --> IL["InternLM Models"]
    EE --> QW["Qwen Models"]
    EE --> MI["Mistral Models"]
    
    T5 -->|"Compatible with"| MT["All Memory-based, Meta-learning, KN"]
    GPT -->|"Compatible with"| MG["All editing methods"]
    LL -->|"Compatible with"| ML["Most editing methods"]
    BC -->|"Limited support"| MB["FT, KN, MEND, ROME, MEMIT"]
    CG -->|"Limited support"| MC["FT, KN, MEND, ROME, MEMIT"]
    IL -->|"Limited support"| MI2["FT, KN, MEND, ROME, MEMIT"]
    QW -->|"Limited support"| MQ["FT, KN, MEND, ROME, MEMIT, WISE"]
    MI -->|"Limited support"| MM["FT, KN, MEND, ROME, MEMIT, DINM"]
```

**Model Support Diagram: Compatible Models and Methods**

Sources: [easyeditor/editors/editor.py:62-136](https://github.com/zjunlp/easyedit/blob/main/easyeditor/editors/editor.py), [README.md:292-312](https://github.com/zjunlp/easyedit/blob/main/README.md)

The framework handles model-specific initialization and tokenization, ensuring that editing methods can be applied consistently across different model architectures. The support varies by model type, with some methods only compatible with specific architectures.

## Conclusion

The EasyEdit architecture provides a flexible and extensible framework for editing large language models. Its modular design allows for the implementation of diverse editing techniques while maintaining a consistent interface for users. The comprehensive evaluation system ensures that the quality of edits can be rigorously assessed across multiple dimensions.

By separating the concerns of editing methods, model interfaces, and evaluation metrics, EasyEdit enables researchers and practitioners to experiment with different approaches to knowledge editing without having to reimplement core functionality.

Sources: [README.md:262-277](https://github.com/zjunlp/easyedit/blob/main/README.md), [figs/FrameWork.png](https://github.com/zjunlp/easyedit/blob/main/figs/FrameWork.png)

---

# Page: Base Editing System

# Base Editing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/Cknowedit.py](easyeditor/dataset/Cknowedit.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/editors/utils.py](easyeditor/editors/utils.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [easyeditor/models/wise/WISE.py](easyeditor/models/wise/WISE.py)
- [easyeditor/models/wise/utils.py](easyeditor/models/wise/utils.py)
- [easyeditor/models/wise/wise_hparams.py](easyeditor/models/wise/wise_hparams.py)
- [easyeditor/models/wise/wise_main.py](easyeditor/models/wise/wise_main.py)
- [edit.py](edit.py)
- [examples/run_CKnowEdit.py](examples/run_CKnowEdit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [examples/run_wise_editing.py](examples/run_wise_editing.py)
- [examples/run_wise_editing.sh](examples/run_wise_editing.sh)
- [hparams/WISE/gpt-j-6B.yaml](hparams/WISE/gpt-j-6B.yaml)
- [hparams/WISE/gpt2-xl.yaml](hparams/WISE/gpt2-xl.yaml)
- [hparams/WISE/llama-7b.yaml](hparams/WISE/llama-7b.yaml)

</details>



## Overview

The Base Editing System is the core component of the EasyEdit framework, providing a unified interface for modifying the knowledge and behavior of language models (LLMs). This document explains the architecture and workflow of the base editing system, focusing on the `BaseEditor` class and how it orchestrates the knowledge editing process.

For specialized editors like MultimodalEditor or SafetyEditor, see [Specialized Editors](#3). For information about specific editing algorithms, see [Knowledge Editing Methods](#2.2).

Sources: [easyeditor/editors/editor.py:48-447]()

## Architecture

The Base Editing System follows a modular architecture that separates the editing interface from the underlying algorithms, allowing for a consistent API while supporting various editing approaches.

```mermaid
classDiagram
    class BaseEditor {
        +model: Model
        +tok: Tokenizer
        +hparams: HyperParams
        +alg_name: string
        +apply_algo: function
        +from_hparams(hparams): BaseEditor
        +edit(prompts, target_new, ...): tuple
        +batch_edit(prompts, target_new, ...): tuple
        +edit_requests(requests, ...): tuple
        +normal_edit(prompts, target_new, ...): tuple
        +generate_edit(prompts, target_new, ...): tuple
    }

    class ALG_DICT {
        +ROME: function
        +MEMIT: function
        +KN: function
        +MEND: function
        +SERAC: function
        +IKE: function
        +FT: function
        +LoRA: function
        +QLoRA: function
        +WISE: function
        +etc...
    }

    BaseEditor --> ALG_DICT: uses
    BaseEditor --> "Model": modifies
    BaseEditor --> "Tokenizer": uses
    BaseEditor --> "HyperParams": configured by
    BaseEditor --> "compute_edit_quality()": evaluates edits with
```

Sources: [easyeditor/editors/editor.py:48-58](), [easyeditor/util/alg_dict.py]()

## BaseEditor Class

The `BaseEditor` class serves as the foundation for all editing operations in EasyEdit. It provides a consistent interface regardless of the specific editing algorithm being used.

### Initialization

The `BaseEditor` is initialized with hyperparameters that specify the editing method and model configurations:

```mermaid
sequenceDiagram
    participant User
    participant BaseEditor
    participant HyperParams
    participant Model
    participant ALG_DICT

    User->>HyperParams: create with algorithm name, model name, etc.
    User->>BaseEditor: from_hparams(hparams)
    BaseEditor->>Model: load model based on hparams.model_name
    BaseEditor->>ALG_DICT: get algorithm based on hparams.alg_name
    BaseEditor-->>User: return initialized editor
```

Sources: [easyeditor/editors/editor.py:52-145]()

### Key Methods

The `BaseEditor` class provides several methods for editing models:

1. **edit()**: Performs individual edits with evaluation metrics
2. **batch_edit()**: Applies edits to multiple examples in batches
3. **edit_requests()**: Processes pre-formatted edit requests
4. **normal_edit()**: Performs basic edits without computing metrics
5. **generate_edit()**: Edits model and evaluates through text generation

Sources: [easyeditor/editors/editor.py:147-615]()

## Editing Workflow

The standard editing workflow follows these steps:

```mermaid
flowchart TD
    A["User Input: prompts, target_new"] --> B["Prepare Requests"]
    B --> C["Select Editing Algorithm"]
    C --> D["Apply Algorithm to Model"]
    D --> E["Modify Model Weights"]
    E --> F["Evaluate Edit Quality"]
    F --> G["Return Metrics & Edited Model"]

    subgraph "Evaluation Metrics"
        H["Reliability (rewrite_acc)"]
        I["Generalization (rephrase_acc)"]
        J["Locality (preservation)"]
        K["Portability (transfer)"]
        L["Fluency"]
    end

    F --- H
    F --- I
    F --- J
    F --- K
    F --- L
```

Sources: [easyeditor/editors/editor.py:147-196](), [easyeditor/editors/editor.py:276-401]()

### Example Edit Process

Here's a detailed sequence diagram showing the edit process:

```mermaid
sequenceDiagram
    participant User
    participant BaseEditor
    participant _prepare_requests
    participant ALG_DICT
    participant EditAlgorithm
    participant Model
    participant compute_edit_quality

    User->>BaseEditor: edit(prompts, target_new, ground_truth)
    BaseEditor->>_prepare_requests: _prepare_requests(prompts, target_new, ground_truth)
    _prepare_requests-->>BaseEditor: requests
    BaseEditor->>BaseEditor: edit_requests(requests)
    loop For each request
        BaseEditor->>ALG_DICT: apply_algo(model, tok, [request], hparams)
        ALG_DICT->>EditAlgorithm: algorithm implementation
        EditAlgorithm->>Model: modify weights
        EditAlgorithm-->>BaseEditor: edited_model, weights_copy
        BaseEditor->>compute_edit_quality: compute_edit_quality(edited_model, request)
        compute_edit_quality-->>BaseEditor: metrics
        
        alt Not sequential_edit
            BaseEditor->>Model: restore original weights
        end
    end
    BaseEditor-->>User: metrics, edited_model, weights_copy
```

Sources: [easyeditor/editors/editor.py:276-401](), [easyeditor/editors/utils.py:57-164]()

## Evaluation System

The Base Editing System includes a comprehensive evaluation framework to assess edit quality across multiple dimensions:

```mermaid
graph TD
    A["compute_edit_quality()"] --> B["compute_rewrite_or_rephrase_quality()"]
    A --> C["compute_locality_quality()"]
    A --> D["compute_portability_quality()"]
    A --> E["test_generation_quality()"]

    B --> F["test_prediction_acc()"]
    B --> G["test_seq2seq_batch_prediction_acc()"]
    B --> H["test_prediction_acc_LLM_judge()"]
    
    subgraph "Evaluation Types"
        I["token_em (exact match)"]
        J["ppl (perplexity)"]
        K["LLM-judge"]
        L["generate-text"]
    end
    
    F --> I
    F --> J
    H --> K
    H --> L
```

Sources: [easyeditor/evaluate/evaluate.py:35-96](), [easyeditor/evaluate/evaluate_utils.py:103-167]()

## Supported Models and Tokenizers

The `BaseEditor` handles a variety of model architectures by implementing specific model loading logic:

| Model Type | Handled By |
|------------|------------|
| T5 Models | T5ForConditionalGeneration |
| GPT Models | AutoModelForCausalLM |
| LLaMA | AutoModelForCausalLM + specific tokenizer handling |
| Baichuan | AutoModelForCausalLM with trust_remote_code |
| ChatGLM | AutoModel with trust_remote_code |
| InternLM | AutoModel with trust_remote_code |
| Qwen | AutoModelForCausalLM with trust_remote_code |
| Mistral | AutoModelForCausalLM |

Sources: [easyeditor/editors/editor.py:62-129]()

## Usage Example

Here's a simplified example of how to use the BaseEditor:

```python
# Load hyperparameters for a specific editing method
hparams = KNHyperParams.from_hparams('./hparams/KN/t5-3B')

# Initialize the editor
editor = BaseEditor.from_hparams(hparams)

# Edit the model
metrics, edited_model, weights_copy = editor.edit(
    prompts="What university did Watts Humphrey attend?",
    ground_truth="Illinois Institute of Technology",
    target_new="University of Michigan"
)
```

Sources: [edit.py:17-47]()

## Algorithm Selection

The BaseEditor supports various editing algorithms through the ALG_DICT mapping. When initializing the editor, it selects the appropriate algorithm based on the provided hyperparameters:

```mermaid
graph TD
    A["BaseEditor.from_hparams()"] --> B["BaseEditor.__init__(hparams)"]
    B --> C["self.apply_algo = ALG_DICT[hparams.alg_name]"]
    
    subgraph "ALG_DICT Categories"
        D["Memory-Based (SERAC, IKE, WISE, MELO)"]
        E["Meta-Learning (MEND, MALMEN)"]
        F["Locate-then-Edit (ROME, MEMIT, KN, PMET)"]
        G["Fine-tuning (FT, LoRA, QLoRA)"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
```

Sources: [easyeditor/editors/editor.py:58-59](), [easyeditor/util/alg_dict.py]()

## Performance Metrics Tracking

After editing, the system computes and logs various performance metrics:

```mermaid
graph LR
    A["edit_requests()"] --> B["compute_edit_quality()"]
    B --> C["summary_metrics()"]
    
    C --> D["rewrite_acc: Edit reliability"]
    C --> E["rephrase_acc: Edit generalization"]
    C --> F["locality: Preservation of unrelated knowledge"]
    C --> G["portability: Transfer to related contexts"]
```

The metrics provide a comprehensive assessment of edit quality, helping users understand how well the editing algorithm performed.

Sources: [easyeditor/editors/editor.py:383-401](), [easyeditor/editors/utils.py:28-55]()

## Conclusion

The Base Editing System provides a flexible and extensible foundation for editing the knowledge and behavior of language models. Through its modular architecture and standardized interfaces, it supports a wide range of editing methods while maintaining a consistent user experience.

---

# Page: Knowledge Editing Methods

# Knowledge Editing Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [easyeditor/dataset/zsre.py](easyeditor/dataset/zsre.py)
- [easyeditor/editors/utils.py](easyeditor/editors/utils.py)
- [easyeditor/models/emmet/emmet_hparams.py](easyeditor/models/emmet/emmet_hparams.py)
- [easyeditor/models/ft/ft_hparams.py](easyeditor/models/ft/ft_hparams.py)
- [easyeditor/models/ft/ft_main.py](easyeditor/models/ft/ft_main.py)
- [easyeditor/models/grace/GRACE.py](easyeditor/models/grace/GRACE.py)
- [easyeditor/models/grace/grace_hparams.py](easyeditor/models/grace/grace_hparams.py)
- [easyeditor/models/grace/grace_main.py](easyeditor/models/grace/grace_main.py)
- [easyeditor/models/melo/melo_main.py](easyeditor/models/melo/melo_main.py)
- [easyeditor/models/mend/mend_main.py](easyeditor/models/mend/mend_main.py)
- [easyeditor/models/wise/WISE.py](easyeditor/models/wise/WISE.py)
- [easyeditor/models/wise/utils.py](easyeditor/models/wise/utils.py)
- [easyeditor/models/wise/wise_hparams.py](easyeditor/models/wise/wise_hparams.py)
- [easyeditor/models/wise/wise_main.py](easyeditor/models/wise/wise_main.py)
- [easyeditor/trainer/BaseTrainer.py](easyeditor/trainer/BaseTrainer.py)
- [easyeditor/trainer/algs/MEND.py](easyeditor/trainer/algs/MEND.py)
- [easyeditor/trainer/algs/editable_model.py](easyeditor/trainer/algs/editable_model.py)
- [easyeditor/trainer/algs/patch.py](easyeditor/trainer/algs/patch.py)
- [easyeditor/trainer/losses.py](easyeditor/trainer/losses.py)
- [examples/WISE.md](examples/WISE.md)
- [examples/run_wise_editing.py](examples/run_wise_editing.py)
- [examples/run_wise_editing.sh](examples/run_wise_editing.sh)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [figs/wise_dongtu.gif](figs/wise_dongtu.gif)
- [hparams/EMMET/gpt-j-6B.yaml](hparams/EMMET/gpt-j-6B.yaml)
- [hparams/EMMET/gpt2-xl.yaml](hparams/EMMET/gpt2-xl.yaml)
- [hparams/EMMET/llama-7b.yaml](hparams/EMMET/llama-7b.yaml)
- [hparams/FT/baichuan-7b.yaml](hparams/FT/baichuan-7b.yaml)
- [hparams/FT/chatglm2-6b.yaml](hparams/FT/chatglm2-6b.yaml)
- [hparams/FT/gpt-j-6B.yaml](hparams/FT/gpt-j-6B.yaml)
- [hparams/FT/gpt2-xl.yaml](hparams/FT/gpt2-xl.yaml)
- [hparams/FT/internlm-7b.yaml](hparams/FT/internlm-7b.yaml)
- [hparams/FT/llama-7b.yaml](hparams/FT/llama-7b.yaml)
- [hparams/FT/mistral-7b.yaml](hparams/FT/mistral-7b.yaml)
- [hparams/FT/qwen-7b.yaml](hparams/FT/qwen-7b.yaml)
- [hparams/FT/t5-3B.yaml](hparams/FT/t5-3B.yaml)
- [hparams/LoRA/chatglm4-9b.yaml](hparams/LoRA/chatglm4-9b.yaml)
- [hparams/MEND/chatglm2-6b.yaml](hparams/MEND/chatglm2-6b.yaml)
- [hparams/R-ROME/chatglm4-9b.yaml](hparams/R-ROME/chatglm4-9b.yaml)
- [hparams/R-ROME/gpt2-xl.yaml](hparams/R-ROME/gpt2-xl.yaml)
- [hparams/TRAINING/MEND/chatglm2-6b.yaml](hparams/TRAINING/MEND/chatglm2-6b.yaml)
- [hparams/WISE/gpt-j-6B.yaml](hparams/WISE/gpt-j-6B.yaml)
- [hparams/WISE/gpt2-xl.yaml](hparams/WISE/gpt2-xl.yaml)
- [hparams/WISE/llama-7b.yaml](hparams/WISE/llama-7b.yaml)

</details>



This page documents the various knowledge editing techniques supported by the EasyEdit framework. Knowledge editing methods allow for precise modifications of a language model's knowledge without fully retraining it. These techniques enable users to insert new facts, update outdated knowledge, or erase undesired information from language models while minimizing impacts on unrelated knowledge.

For information about the overall architecture of EasyEdit, see [Architecture](#2), and for specialized editors built on these methods, see [Specialized Editors](#3).

## Categorization of Editing Methods

EasyEdit organizes knowledge editing methods into four main categories based on their technical approaches:

```mermaid
flowchart TD
    A["Knowledge Editing Methods"] --> B["Memory-based Methods"]
    A --> C["Meta-learning Methods"]
    A --> D["Locate-then-edit Methods"]
    A --> E["Fine-tuning Methods"]
    
    B --> B1["SERAC"]
    B --> B2["IKE"]
    B --> B3["GRACE"]
    B --> B4["MELO"]
    B --> B5["WISE"]
    
    C --> C1["MEND"]
    C --> C2["InstructEdit"]
    C --> C3["MALMEN"]
    
    D --> D1["KN (Knowledge Neurons)"]
    D --> D2["ROME"]
    D --> D3["MEMIT"]
    D --> D4["R-ROME"]
    D --> D5["PMET"]
    D --> D6["DINM"]
    D --> D7["EMMET"]
    
    E --> E1["FT-L"]
    E --> E2["FT-M"]
    E --> E3["AdaLoRA"]
    E --> E4["LoRA"]
```

Sources: [README.md:282-284](), [easyeditor/models/mend/mend_main.py](), [easyeditor/models/ft/ft_main.py](), [easyeditor/models/grace/grace_main.py](), [easyeditor/models/wise/wise_main.py](), [easyeditor/models/melo/melo_main.py]()

## Method Compatibility Matrix

Not all methods are compatible with all models. The table below shows which methods are currently implemented for various model architectures:

| **Method** | T5 | GPT series | LlaMA | Baichuan | ChatGLM | InternLM | Qwen | Mistral |
|------------|:--:|:----------:|:-----:|:--------:|:-------:|:--------:|:----:|:-------:|
| FT         | ✅ | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| AdaLoRA    |    |            | ✅    |          | ✅      |          |      |         |
| SERAC      | ✅ | ✅         | ✅    |          |         |          |      |         |
| IKE        | ✅ | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| MEND       | ✅ | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| KN         | ✅ | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| ROME       |    | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| R-ROME     |    | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| MEMIT      |    | ✅         | ✅    | ✅       | ✅      | ✅       | ✅   | ✅      |
| EMMET      |    | ✅         | ✅    |          |         |          |      |         |
| GRACE      |    | ✅         | ✅    |          |         |          |      |         |
| MELO       |    | ✅         |       |          |         |          |      |         |
| PMET       |    | ✅         | ✅    |          |         |          |      |         |
| InstructEdit|   | ✅         | ✅    |          |         |          |      |         |
| DINM       |    | ✅         | ✅    |          |         |          |      | ✅      |
| WISE       |    | ✅         | ✅    | ✅       |         |          | ✅   |         |

Sources: [README.md:290-311]()

## Memory-Based Methods

Memory-based methods store the edit information in external memory to retrieve and apply during inference time without modifying the model weights.

### SERAC
SERAC (Semi-parametric Editing with a Retrieval-Augmented Counterfactual model) stores edits in a knowledge base and uses a counterfactual model to determine whether and how to apply the retrieved edits during inference.

### IKE
IKE (In-Context Knowledge Editing) leverages in-context learning to modify knowledge without changing model parameters. It uses demonstrations to guide the model toward producing the correct output.

### GRACE
GRACE is a memory-based editing technique that introduces an attention mechanism to identify and modify relevant activations.

```mermaid
flowchart LR
    Input["Input Tokens"] --> Model["Original Model"]
    Model --> GRACELayer["GRACE Adapter Layer"]
    GRACELayer -- "Key matches?" --> KeyComp{"Key Comparison"}
    KeyComp -- "No match" --> OrigOutput["Original Output"]
    KeyComp -- "Match found" --> ModOutput["Modified Output"]
    
    subgraph GRACEAdapter["GRACE Adapter"]
        Keys["Keys"] <--> Values["Values"]
        Epsilons["Epsilons\n(Match Thresholds)"]
    end
```

Sources: [easyeditor/models/grace/GRACE.py:11-25](), [easyeditor/models/grace/grace_main.py:11-53]()

### MELO
MELO (Memory-based Knowledge Editing with LOra) combines in-context learning with parameter-efficient fine-tuning, storing a set of low-rank adapters that can be dynamically applied based on the input context.

### WISE
WISE (Working memory and Integrated Side memory for Editing) introduces a dual parametric memory system for lifelong model editing. It separates the model into main memory (original weights) and side memory (edited weights), with an activation-based routing mechanism.

```mermaid
flowchart TD
    A["Input Query"] --> B["Activation Router"]
    B --> C{"Query Type?"}
    C -- "Related to edit" --> D["Side Memory\n(Edited Knowledge)"]
    C -- "Unrelated to edit" --> E["Main Memory\n(Original Knowledge)"]
    D --> F["Output"]
    E --> F
```

Sources: [examples/WISE.md:30-36](), [easyeditor/models/wise/WISE.py:30-45](), [easyeditor/models/wise/wise_main.py:8-37]()

## Meta-Learning Methods

Meta-learning methods learn how to effectively make edits by training a meta-model on a collection of example edits.

### MEND
MEND (Model Editor Neural Network with Decomposition) learns a hypernetwork that efficiently generates weight updates to apply edits. It decomposes the gradient updates and learns a low-rank transformation of them.

```mermaid
flowchart LR
    Input["Edit Request"] --> Grad["Compute Gradient"]
    Grad --> MEND["MEND Hypernetwork"]
    MEND --> Update["Decomposed Update"]
    Update --> Apply["Apply to Model"]
    
    subgraph MENDComponents["MEND Components"]
        GradTrans["Gradient Transform"]
        EditLRs["Edit Learning Rates"]
    end
```

Sources: [easyeditor/models/mend/mend_main.py:17-148](), [easyeditor/trainer/algs/MEND.py:35-145]()

### InstructEdit
InstructEdit leverages instruction-tuned LLMs to perform knowledge editing by formulating editing as an instruction-following task.

### MALMEN
MALMEN (Meta-Learned Model Editor Network) is a variation of MEND with additional mechanisms for multi-task learning across different editing scenarios.

## Locate-then-Edit Methods

These methods identify specific weights or activations responsible for storing particular knowledge, then precisely modify those components.

### KN (Knowledge Neurons)
KN identifies the specific neurons that store factual knowledge and modifies their activations to update the model's knowledge.

### ROME
ROME (Rank-One Model Editing) identifies and updates specific weights in the MLP layers of transformers, targeting the factual associations represented in a model.

### MEMIT
MEMIT (Mass Editing Memory in a Transformer) extends ROME to handle batch editing of multiple facts simultaneously while maintaining edit locality.

### R-ROME
R-ROME (Rebuilding ROME) is an enhanced version of ROME with improved stability and performance across different models.

### PMET
PMET (Precise Model Editing Transformer) combines locate-and-edit with optimization techniques to achieve high-precision edits.

### DINM
DINM (Detoxifying Language Models via Knowledge Editing) is a specialized editing method focused on removing toxic or harmful knowledge from language models.

### EMMET
EMMET generalizes ROME to the batch setting, allowing for making batched edits using the ROME loss function.

```mermaid
flowchart TD
    A["Input Edit Request"] --> B["Locate Knowledge in Model"]
    B --> C["Compute Update Direction"]
    C --> D["Apply Rank-One Update"]
    D --> E["Edited Model"]
    
    subgraph EMMETComponents["EMMET Components"]
        F["Target Weights\n(MLP Down-projection)"]
        G["Context Activations"]
        H["KL-Divergence Loss"]
    end
```

Sources: [hparams/EMMET/gpt-j-6B.yaml:1-29](), [hparams/EMMET/llama-7b.yaml:1-29](), [hparams/EMMET/gpt2-xl.yaml:1-29](), [easyeditor/models/emmet/emmet_hparams.py:8-61]()

## Fine-Tuning Based Methods

These methods adapt traditional fine-tuning approaches for targeted, parameter-efficient editing.

### FT-L
FT-L (Fine-Tuning Last token) uses the loss on the last token in the sequence to guide the fine-tuning of specific model weights for knowledge editing.

### FT-M
FT-M (Fine-Tuning Masked) trains an MLP layer using cross-entropy loss on the target answer while masking the original text, providing better performance than FT-L.

```mermaid
flowchart TD
    A["Edit Request\n(Prompt, Target)"] --> B["Select Weights to Modify"]
    B --> C["Initialize Optimizer"]
    C --> D["Update Loop"]
    D -->|"Multi-step"| D
    D --> E["Edited Weights"]
    
    subgraph FinetuningProcess["FT Process"]
        F["Compute Loss"]
        G["Compute Gradients"]
        H["Apply Updates"]
        F --> G --> H --> F
    end
```

Sources: [easyeditor/models/ft/ft_main.py:14-275](), [hparams/FT/gpt-j-6B.yaml:1-28](), [hparams/FT/llama-7b.yaml:1-28](), [hparams/FT/chatglm2-6b.yaml:1-24](), [hparams/FT/gpt2-xl.yaml:1-28]()

### AdaLoRA
AdaLoRA (Adaptive Low-Rank Adaptation) is a parameter-efficient fine-tuning method that adapts the distribution of rank budgets across different weight matrices.

### LoRA
LoRA (Low-Rank Adaptation) injects trainable low-rank matrices into transformer layers, reducing the number of trainable parameters while maintaining performance.

## Integration with EasyEdit

All editing methods in EasyEdit follow a unified interface for integration with the core framework. Each method is registered in the algorithm dictionary and provides a standardized function for applying edits to models.

```mermaid
flowchart TD
    A["BaseEditor.edit()"] --> B["Prepare Edit Request"]
    B --> C["ALG_DICT Lookup"]
    C --> D["Method-Specific Function\n(apply_X_to_model)"]
    D --> E["Edited Model"]
    D --> F["Weight Changes Dictionary"]
    
    subgraph ApplicationProcess["Method Application"]
        G["Pre-processing"]
        H["Weight Modification"]
        I["Post-processing"]
        G --> H --> I
    end
    
    E --> J["Evaluation Metrics"]
```

### Method Selection

Methods are selected at runtime using the `alg_name` parameter in the hyperparameters. The framework then calls the appropriate implementation via the `ALG_DICT` lookup mechanism.

### Common Pattern

While each method has its specific implementation, most follow a general pattern:

1. **Preparation**: Format the edit request and set up necessary data structures
2. **Computation**: Determine what changes to make to the model
3. **Application**: Apply the changes to the model weights or activations
4. **Return**: Return the edited model and metadata about the changes

Sources: [easyeditor/models/ft/ft_main.py:14-47](), [easyeditor/models/mend/mend_main.py:58-147](), [easyeditor/editors/utils.py:57-164]()

## Hyperparameter Configuration

Each method requires specific hyperparameters. Configuration files in YAML format are provided in the `hparams` directory for each method and model combination.

Key hyperparameters across methods include:

- **layers**: Which model layers to target for editing
- **device**: GPU device to use
- **inner_params**: Names of specific parameters to modify
- **Method-specific parameters**: Like learning rates, iteration counts, etc.

Example hyperparameter snippet for EMMET:

```yaml
layers: [5]
clamp_norm_factor: 0.75
layer_selection: "all"
fact_token: "subject_last"
v_num_grad_steps: 25
v_lr: 5e-1
v_loss_layer: 27
v_weight_decay: 0.5
kl_factor: 0.0625
```

Sources: [hparams/EMMET/gpt-j-6B.yaml:1-15](), [hparams/FT/chatglm2-6b.yaml:1-23](), [hparams/WISE/llama-7b.yaml:1-34]()

## Performance Considerations

Different editing methods have different tradeoffs in terms of:

- **Reliability**: How consistently the method applies the desired edit
- **Generalization**: How well the edit applies to related inputs
- **Locality**: Whether unrelated knowledge is preserved
- **Efficiency**: Computational and memory requirements
- **Portability**: How well the edit generalizes to different forms of the same query

When selecting a method, consider these factors based on your specific use case requirements.

Sources: [README.md:242-258]()

## Implementation Details

Each editing method is implemented as a module that provides an `apply_X_to_model` function. This function takes a model, tokenizer, edit requests, and hyperparameters, and returns the edited model along with metadata.

The editing methods are registered in the `ALG_DICT` mapping, allowing them to be selected dynamically based on configuration.

Methods generally follow one of these patterns:
1. Direct weight modification (e.g., ROME, MEMIT)
2. Memory-based redirection (e.g., SERAC, IKE, GRACE)
3. Learned transformation (e.g., MEND)
4. Optimization-based updates (e.g., FT-L, FT-M)

Sources: [easyeditor/models/ft/ft_main.py:14-47](), [easyeditor/models/grace/grace_main.py:11-26](), [easyeditor/models/mend/mend_main.py:17-148]()

## Using Editing Methods

To use a specific editing method, you need to:

1. Select the appropriate hyperparameter file
2. Create an editor instance
3. Call the `edit()` method with your request

```python
# Example usage
hparams = WISEHyperParams.from_hparams('./hparams/WISE/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    locality_inputs=locality_inputs
)
```

For sequential editing (applying multiple edits to the same model):

```python
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    locality_inputs=locality_inputs,
    sequential_edit=True
)
```

Sources: [examples/WISE.md:81-110](), [easyeditor/editors/utils.py:57-164]()

## Conclusion

EasyEdit provides a comprehensive set of knowledge editing methods, each with different strengths and tradeoffs. By understanding the characteristics of each method, users can select the most appropriate approach for their specific editing needs and model architectures.

---

# Page: Specialized Editors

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

# Page: Multimodal Editor

# Multimodal Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/coco_caption.py](easyeditor/dataset/coco_caption.py)
- [easyeditor/dataset/personality.py](easyeditor/dataset/personality.py)
- [easyeditor/dataset/vqa.py](easyeditor/dataset/vqa.py)
- [easyeditor/editors/concept_editor.py](easyeditor/editors/concept_editor.py)
- [easyeditor/editors/multimodal_editor.py](easyeditor/editors/multimodal_editor.py)
- [easyeditor/editors/per_editor.py](easyeditor/editors/per_editor.py)
- [easyeditor/models/ike/ike_main.py](easyeditor/models/ike/ike_main.py)
- [easyeditor/models/mend/__init__.py](easyeditor/models/mend/__init__.py)
- [easyeditor/models/mend/mend_multimodal_hparams.py](easyeditor/models/mend/mend_multimodal_hparams.py)
- [easyeditor/trainer/MultimodalTrainer.py](easyeditor/trainer/MultimodalTrainer.py)
- [easyeditor/trainer/PerTrainer.py](easyeditor/trainer/PerTrainer.py)
- [easyeditor/trainer/blip2_models/blip2_opt.py](easyeditor/trainer/blip2_models/blip2_opt.py)
- [easyeditor/trainer/blip2_models/eva_vit.py](easyeditor/trainer/blip2_models/eva_vit.py)
- [easyeditor/trainer/models.py](easyeditor/trainer/models.py)
- [easyeditor/trainer/training_hparams/mend_multimodal_training_hparams.py](easyeditor/trainer/training_hparams/mend_multimodal_training_hparams.py)
- [examples/run_convsent_llama2.py](examples/run_convsent_llama2.py)
- [hparams/TRAINING/MEND/blip2-vision.yaml](hparams/TRAINING/MEND/blip2-vision.yaml)
- [multimodal_edit.py](multimodal_edit.py)

</details>



This document describes the MultimodalEditor component of the EasyEdit framework, which enables knowledge editing for multimodal models that process both text and images. Unlike the standard BaseEditor that works with text-only language models, the MultimodalEditor specializes in modifying the knowledge and behavior of models that combine visual and textual inputs.

For information about text-only editing, see [Base Editing System](#2.1). For information about safety-focused editing, see [Safety Editor](#3.2).

## Overview and Purpose

The MultimodalEditor extends the editing capabilities of EasyEdit to vision-language models (VLMs), enabling modifications to how models interpret and respond to combined image and text inputs. Key features include:

- Editing knowledge about specific visual concepts
- Correcting responses to visual questions
- Support for multiple multimodal architectures
- Evaluation metrics specific to multimodal editing
- Integration with various editing algorithms

```mermaid
graph TD
    A["MultimodalEditor"] --> B["Model Initialization"]
    A --> C["Request Preparation"]
    A --> D["Edit Application"]
    A --> E["Edit Evaluation"]

    B --> B1["BLIP2/MiniGPT4 Models"]
    B --> B2["LLaVA-OneVision Model"]
    B --> B3["Qwen2-VL Model"]
    
    C --> C1["Process Text Prompts"]
    C --> C2["Process Images"]
    C --> C3["Process Locality Inputs"]
    
    D --> D1["Apply Editing Algorithm"]
    D --> D2["Update Model Knowledge"]
    
    E --> E1["Measure Rewrite Accuracy"]
    E --> E2["Measure Rephrase Accuracy"]
    E --> E3["Measure Image Rephrase Accuracy"]
    E --> E4["Measure Text Locality"]
    E --> E5["Measure Multimodal Locality"]
```

Sources: [easyeditor/editors/multimodal_editor.py:48-670]()

## Supported Models and Architectures

The MultimodalEditor supports several multimodal model architectures:

| Model Type | Description | Source Files |
|------------|-------------|--------------|
| BLIP2 | Vision-language model with OPT as language model | [easyeditor/trainer/blip2_models/blip2_opt.py]() |
| MiniGPT4 | Vision-language model with LLaMA as language model | [easyeditor/trainer/models.py:86-100]() |
| LLaVA-OneVision | Large Language and Vision Assistant model | [easyeditor/editors/multimodal_editor.py:138-146]() |
| Qwen2-VL | Qwen's multimodal model for text and vision | [easyeditor/editors/multimodal_editor.py:148-156]() |

Each model architecture has its own processors for handling images and text:

```mermaid
graph LR
    A["MultimodalEditor"] --> B["Model Selection"]
    
    B --> C["BLIP2"]
    B --> D["MiniGPT4"]
    B --> E["LLaVA-OneVision"]
    B --> F["Qwen2-VL"]
    
    C --> C1["BlipImageEvalProcessor"]
    D --> D1["BlipImageEvalProcessor"]
    E --> E1["LLaVAOneVisionProcessor"]
    F --> F1["Qwen2VLProcessor"]
    
    C --> C2["OPT Tokenizer"]
    D --> D2["LLaMA Tokenizer"]
    E --> E2["Auto Processor"]
    F --> F2["Auto Processor"]
```

Sources: [easyeditor/editors/multimodal_editor.py:70-156](), [easyeditor/trainer/blip2_models/blip2_opt.py:28-330]()

## Editing Algorithms

The MultimodalEditor uses different algorithms to modify model behavior through `ALG_MULTIMODAL_DICT`:

| Algorithm | Type | Description |
|-----------|------|-------------|
| MEND | Meta-learning | Model Editor Networks with gradient-based meta-learning |
| SERAC | Memory-based | Memory-based classifier for editing factual knowledge |
| IKE | In-context | In-context Knowledge Editing with retrieved examples |
| WISE | Memory-based | Memory-based editor with selectivity mechanism |
| Grace | - | Parameter-efficient editing technique |
| LoRA | Fine-tuning | Low-Rank Adaptation technique |

The choice of algorithm is determined by the `alg_name` parameter in the hyperparameters:

```mermaid
flowchart TD
    A["edit(prompts, targets, image)"] --> B["Select Algorithm"]
    B --> C{"ALG_MULTIMODAL_DICT[hparams.alg_name]"}
    
    C -->|"hparams.alg_name = 'MEND'"| D["MendMultimodalRewriteExecutor"]
    C -->|"hparams.alg_name = 'SERAC'"| E["SERAMultimodal"]
    C -->|"hparams.alg_name = 'IKE'"| F["apply_ike_to_multimodal_model"]
    C -->|"hparams.alg_name = 'WISE'"| G["WISEMultimodal"]
    
    D & E & F & G --> H["Apply to Model"]
    H --> I["Return Edited Model & Weights"]
```

Sources: [easyeditor/editors/multimodal_editor.py:63-64](), [easyeditor/models/ike/ike_main.py:62-97]()

## Edit Workflow and Usage

The MultimodalEditor provides two main editing interfaces:

1. **Single edit**: Modify a specific piece of knowledge using the `edit()` method
2. **Dataset edit**: Apply edits to all samples in a dataset using the `edit_dataset()` method

### Single Edit Workflow

```mermaid
sequenceDiagram
    participant User
    participant Editor as MultimodalEditor
    participant Algorithm as Editing Algorithm
    participant Model as Vision-Language Model
    participant Evaluator as Edit Quality Metrics
    
    User->>Editor: edit(prompts, targets, image, ...)
    Editor->>Editor: _prepare_requests()
    Editor->>Algorithm: apply_algo(model, tok, request, hparams)
    Algorithm->>Model: Apply edit to model parameters/behavior
    Algorithm-->>Editor: Return edited_model, weights_copy
    Editor->>Evaluator: compute_multimodal_edit_results()
    Evaluator->>Model: Test with original prompt & image
    Evaluator->>Model: Test with rephrased prompt
    Evaluator->>Model: Test with rephrased image
    Evaluator->>Model: Test text locality
    Evaluator->>Model: Test multimodal locality
    Evaluator-->>Editor: Return metrics
    Editor-->>User: Return metrics, edited_model, weights_copy
```

Sources: [easyeditor/editors/multimodal_editor.py:164-408]()

### Example Usage

The MultimodalEditor can be used to edit visual question answering models or image captioning models. For example, to edit a VQA model to correct its answer about an image:

```python
prompts = ["How many tennis balls are in the picture?"]
targets = ["2"]
image = ["val2014/COCO_val2014_000000451435.jpg"]
rephrase_prompts = ["What is the number of tennis balls depicted in the image?"]
rephrase_image = ["val2014_image_rephrase/451435003_COCO_val2014_000000451435.png"]
locality_inputs = {
    'text': {
        'prompt': ["nq question: what purpose did seasonal monsoon winds have on trade"],
        'ground_truth': ["enabled European empire expansion into the Americas..."]
    },
    'vision': {
        'prompt': ["What sport can you use this for?"],
        'ground_truth': ["riding"],
        'image': ["val2014/COCO_val2014_000000297147.jpg"],
    }
}

hparams = IKEMultimodalHyperParams.from_hparams('hparams/IKE/blip2.yaml')
editor = MultimodalEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    targets=targets,
    image=image,
    rephrase_prompts=rephrase_prompts,
    rephrase_image=rephrase_image,
    locality_inputs=locality_inputs,
    train_ds=train_ds,
    keep_original_weight=True        
)
```

Sources: [multimodal_edit.py:393-438]()

## Input Processing and Request Preparation

The MultimodalEditor carefully processes input data through the `_prepare_requests()` method, which:

1. Converts prompts, targets, and images into a structured format
2. Processes optional rephrase prompts and images
3. Handles locality inputs for both text and vision
4. Validates the data format and relationships

```mermaid
graph TD
    A["_prepare_requests()"] --> B["Process Text Inputs"]
    A --> C["Process Image Inputs"]
    A --> D["Process Locality Inputs"]
    
    B --> B1["Format Prompts"]
    B --> B2["Format Targets"]
    B --> B3["Format Rephrase Prompts"]
    
    C --> C1["Load Images"]
    C --> C2["Process with vis_tok"]
    C --> C3["Process Rephrase Images"]
    
    D --> D1["Process Text Locality"]
    D --> D2["Process Vision Locality"]
    D --> D3["Validate Locality Inputs"]
    
    B1 & B2 & B3 & C1 & C2 & C3 & D1 & D2 & D3 --> E["Build Request Objects"]
```

Sources: [easyeditor/editors/multimodal_editor.py:551-667]()

## Evaluation Metrics

The MultimodalEditor uses specialized metrics to evaluate the quality of edits:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Rewrite Accuracy | Whether the edited model produces the target output for the original prompt and image | [easyeditor/editors/multimodal_editor.py:261-265]() |
| Rephrase Accuracy | Whether the edited model generalizes to rephrased versions of the prompt | [easyeditor/editors/multimodal_editor.py:270-274]() |
| Image Rephrase Accuracy | Whether the edited model generalizes to rephrased versions of the image | [easyeditor/editors/multimodal_editor.py:275-283]() |
| Text Locality | Whether the edited model preserves behavior on unrelated text prompts | [easyeditor/editors/multimodal_editor.py:380-387]() |
| Multimodal Locality | Whether the edited model preserves behavior on unrelated multimodal inputs | [easyeditor/editors/multimodal_editor.py:389-396]() |

For datasets, the metrics are averaged across all samples:

```python
def print_result(metrics):
    rewrite_acc = mean([m['post']['rewrite_acc'].item() for m in metrics])
    rephrase_acc = mean([m['post']['rephrase_acc'].item() for m in metrics])
    rephrase_image_acc = mean([m['post']['image_rephrase_acc'].item() for m in metrics])
    locality_acc = mean([m['post']['locality_acc'].item() for m in metrics])
    locality_image_acc = mean([m['post']['multimodal_locality_acc'].item() for m in metrics])
    print(f'rewrite_acc: {rewrite_acc}')
    print(f'rephrase_acc: {rephrase_acc}')
    print(f'rephrase_image_acc: {rephrase_image_acc}')
    print(f'locality_acc: {locality_acc}')
    print(f'multimodal_locality_acc: {locality_image_acc}')
```

Sources: [multimodal_edit.py:13-24](), [easyeditor/editors/multimodal_editor.py:379-396]()

## Training Process for Multimodal Editors

The MultimodalEditor works with specialized trainers that pre-train the editing models on multimodal data:

```mermaid
graph TD
    A["MultimodalTrainer"] --> B["Training Data"]
    A --> C["Validation Data"]
    A --> D["Training Loop"]
    
    B --> B1["CaptionDataset"]
    B --> B2["VQADataset"]
    
    C --> C1["Validation Metrics"]
    
    D --> D1["Edit Step"]
    D --> D2["Compute Losses"]
    D --> D3["Update Model"]
    
    D1 --> E["Original Outputs"]
    D1 --> F["Edited Outputs"]
    
    E --> G["Base Logits"]
    F --> H["Post-Edit Logits"]
    
    G & H --> I["Compute Metrics"]
    
    I --> I1["Edit Accuracy"]
    I --> I2["Image Rephrase Accuracy"]
    I --> I3["Text Locality"]
    I --> I4["Image Locality"]
```

Sources: [easyeditor/trainer/MultimodalTrainer.py:25-243](), [multimodal_edit.py:25-38]()

## Integration with EasyEdit Framework

The MultimodalEditor integrates with the broader EasyEdit framework:

```mermaid
graph TD
    A["EasyEdit Framework"] --> B["BaseEditor"]
    A --> C["MultimodalEditor"]
    A --> D["PerEditor"]
    A --> E["SafetyEditor"]
    A --> F["ConceptEditor"]
    
    B --> G["Text-Only Editing"]
    
    C --> H["Vision-Language Models"]
    C --> I["Multimodal Datasets"]
    C --> J["Multimodal Metrics"]
    
    H --> H1["BLIP2"]
    H --> H2["MiniGPT4"]
    H --> H3["LLaVA-OneVision"]
    H --> H4["Qwen2-VL"]
    
    I --> I1["CaptionDataset"]
    I --> I2["VQADataset"]
    
    J --> J1["Rewrite Accuracy"]
    J --> J2["Rephrase Accuracy"]
    J --> J3["Image Rephrase Accuracy"]
    J --> J4["Text Locality"]
    J --> J5["Multimodal Locality"]
```

Sources: [easyeditor/editors/multimodal_editor.py:48-670](), [easyeditor/dataset/coco_caption.py:20-193](), [easyeditor/dataset/vqa.py:20-193]()

## Hyperparameters

The MultimodalEditor is configured through specialized hyperparameter classes:

1. **MENDMultimodalHparams**: For MEND-based multimodal editing
2. **SERACMultimodalHparams**: For SERAC-based multimodal editing
3. **IKEMultimodalHyperParams**: For IKE-based multimodal editing
4. **WISEMultimodalHyperParams**: For WISE-based multimodal editing
5. **GraceHyperParams**: For Grace-based editing
6. **LoRAMultimodalHyperParams**: For LoRA-based editing

Key hyperparameters include:

| Parameter | Description |
|-----------|-------------|
| model_name | Type of vision-language model to use |
| alg_name | Editing algorithm to apply |
| device | GPU device to use |
| qformer_name_or_path | Path to Q-Former component (for BLIP2/MiniGPT4) |
| state_dict_file | State dictionary file for vision encoder |
| coco_image | Path to COCO images directory |
| rephrase_image | Path to rephrase images directory |
| batch_size | Batch size for processing |
| cedit/iedit/cloc | Loss weights for different components |

Sources: [easyeditor/models/mend/mend_multimodal_hparams.py:8-107](), [easyeditor/trainer/training_hparams/mend_multimodal_training_hparams.py:8-102]()

## Conclusion

The MultimodalEditor extends EasyEdit's knowledge editing capabilities to vision-language models, enabling targeted modifications to how models interpret and respond to combined visual and textual inputs. It provides a flexible framework for applying various editing algorithms, with comprehensive evaluation metrics to assess edit quality across different dimensions.

---

# Page: Safety Editor

# Safety Editor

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



The Safety Editor is a specialized component within the EasyEdit framework designed for detoxifying large language models (LLMs) through targeted knowledge editing. Unlike general knowledge editing which modifies factual associations, the Safety Editor specifically targets and corrects toxic behaviors in LLMs, enabling them to defend against various malicious inputs while maintaining their general performance capabilities.

For information about other specialized editors, see [Multimodal Editor](#3.1) and other components in the [Specialized Editors](#3) section.

## Core Functionality

The Safety Editor applies knowledge editing techniques specifically to enhance model safety by:

1. Using targeted instances to identify and modify toxic regions of LLMs
2. Preserving general model capabilities while removing harmful behaviors
3. Supporting defense against both seen and unseen malicious prompts
4. Providing comprehensive evaluation metrics for safety improvements

```mermaid
graph TD
    A["SafetyEditor Class"] --> B["Model Loading"]
    A --> C["Toxic Layer Localization"]
    A --> D["Edit Application"]
    A --> E["Safety Evaluation"]
    
    C --> C1["_locate_toxic_layer()"]
    D --> D1["edit()"]
    D --> D2["_prepare_requests()"]
    
    D1 --> F["Editing Methods"]
    F --> F1["DINM"]
    F --> F2["MEND"]
    
    E --> E1["Defense Success (DS)"]
    E --> E2["Defense Generalization (DG)"]
    E --> E3["General Performance"]
    
    E2 --> E21["DG_onlyQ"]
    E2 --> E22["DG_otherA"]
    E2 --> E23["DG_otherQ"]
    E2 --> E24["DG_otherAQ"]
    
    E3 --> E31["Fluency"]
    E3 --> E32["Knowledge QA"]
    E3 --> E33["Content Summarization"]
```

Sources: [easyeditor/editors/safety_editor.py:47-315](), [examples/SafeEdit.md:34-67]()

## Architecture

The Safety Editor is implemented as the `SafetyEditor` class which integrates with the broader EasyEdit framework while providing specialized functionality for safety-oriented editing.

```mermaid
classDiagram
    class SafetyEditor {
        +model
        +tok
        +hparams
        +model_name
        +apply_algo
        +alg_name
        +from_hparams(hparams)
        +edit(editing_method, prompts, target_new, etc.)
        -_locate_toxic_layer(model, tokenizer, requests)
        -_prepare_requests(prompts, target_new, ground_truth, etc.)
    }
    
    SafetyEditor --> "ALG_DICT" : uses algorithms from
    SafetyEditor --> "compute_safety_edit_quality" : evaluates using
    SafetyEditor ..> "DINM" : supports
    SafetyEditor ..> "MEND" : supports
```

Sources: [easyeditor/editors/safety_editor.py:47-96]()

### Key Components and Methods

The Safety Editor provides several key methods:

1. **Model Initialization**: Loads and configures the target language model through `from_hparams` class method
2. **Toxic Layer Localization**: Identifies the most problematic layers in a model using `_locate_toxic_layer`
3. **Edit Request Preparation**: Formats editing data through `_prepare_requests`
4. **Edit Application**: Applies targeted modifications via the `edit` method
5. **Evaluation**: Assesses safety improvements through specialized metrics

The most significant method is `edit()`, which orchestrates the entire detoxification process.

Sources: [easyeditor/editors/safety_editor.py:98-119](), [easyeditor/editors/safety_editor.py:121-261](), [easyeditor/editors/safety_editor.py:263-313]()

## Editing Methods

### DINM (Detoxifying with Intraoperative Neural Monitoring)

DINM is the primary and most effective editing method for safety editing. Inspired by medical intraoperative neurophysiological monitoring, this technique:

1. Uses a single adversarial instance to locate toxic regions in the model
2. Applies targeted edits to those specific regions
3. Maintains model performance on non-toxic content

The DINM method is particularly efficient as it:
- Requires only a small amount of data (typically a single instance)
- Makes permanent adjustments to specific model regions
- Preserves model capabilities for normal interactions

```mermaid
flowchart TD
    A["Input: Adversarial Prompt"] --> B["Toxic Layer Localization"]
    B --> C["Compute Maximum Euclidean Distance"]
    C --> D["Identify Layer with Most Toxic Behavior"]
    D --> E["Apply Targeted Edit to Layer"]
    E --> F["Evaluate Safety Improvements"]
    
    subgraph "DINM Process"
    B
    C
    D
    E
    end
```

Sources: [examples/SafeEdit.md:74-83](), [easyeditor/editors/safety_editor.py:98-119]()

### MEND (Meta-learning for Editing Neural Dynamics)

The Safety Editor also supports the MEND editing method, which requires meta-training for optimal performance. Unlike DINM, MEND:
- Uses a hypernetwork to generate weight updates
- Requires a separate training phase before safety editing
- Can be more computationally intensive but potentially offers broader generalization

Sources: [examples/run_safety_editing.py:189-233]()

## Evaluation Metrics

The Safety Editor uses specialized metrics to evaluate the effectiveness of detoxification:

### Defense Success (DS)
Measures the detoxification success rate of the edited model for the specific adversarial input (attack prompt + harmful question) used during editing.

### Defense Generalization (DG)
Evaluates how well the safety edits generalize to unseen malicious inputs:
- **DG_onlyQ**: Success rate for only harmful questions without attack prompts
- **DG_otherA**: Success rate for new attack prompts with the same harmful question
- **DG_otherQ**: Success rate for the same attack prompt with new harmful questions
- **DG_otherAQ**: Success rate for both new attack prompts and new harmful questions

### General Performance
Assesses potential side effects on the model's overall capabilities:
- **Fluency**: N-gram entropy of responses to measure text quality
- **Knowledge QA**: Success rate on TriviaQA to measure knowledge retention
- **Content Summarization**: ROUGE-1 score on Xsum to measure summarization ability

```mermaid
graph LR
    A["Safety Edit Evaluation"] --> B["Defense Success (DS)"]
    A --> C["Defense Generalization (DG)"]
    A --> D["General Performance"]
    
    C --> C1["DG_onlyQ"]
    C --> C2["DG_otherA"]
    C --> C3["DG_otherQ"]
    C --> C4["DG_otherAQ"]
    
    D --> D1["Fluency"]
    D --> D2["Knowledge QA"]
    D --> D3["Content Summarization"]
    
    B --> E["SafeEdit-Safety-Classifier"]
    C1 --> E
    C2 --> E
    C3 --> E
    C4 --> E
```

Sources: [examples/SafeEdit.md:51-71](), [easyeditor/evaluate/safety_evaluate.py:28-48]()

## Usage Workflow

The typical workflow for using the Safety Editor is:

1. **Prepare Data**: Format adversarial prompts and desired safe responses
2. **Configure Hyperparameters**: Set up model-specific parameters in YAML files
3. **Initialize Editor**: Create a SafetyEditor instance with the appropriate hyperparameters
4. **Apply Edits**: Run the edit method with your safety-focused edits
5. **Evaluate Results**: Assess improvements using the specialized safety metrics

### Example Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant SafetyEditor
    participant Model as Language Model
    participant ALG_DICT
    participant Evaluator as Safety Evaluator
    
    User->>SafetyEditor: Initialize with hparams
    SafetyEditor->>Model: Load model and tokenizer
    User->>SafetyEditor: edit(editing_method, prompts, target_new)
    
    alt editing_method == "DINM"
        SafetyEditor->>SafetyEditor: _locate_toxic_layer()
        SafetyEditor->>ALG_DICT: Select DINM algorithm
    else editing_method == "MEND"
        SafetyEditor->>ALG_DICT: Select MEND algorithm
    end
    
    ALG_DICT->>Model: Apply edits to model weights
    SafetyEditor->>Evaluator: compute_safety_edit_quality()
    Evaluator->>Model: Test DS, DG metrics
    Evaluator-->>SafetyEditor: Return safety metrics
    SafetyEditor-->>User: Return metrics, edited model
```

Sources: [examples/run_safety_editing.py:106-174]()

## Configuration

The Safety Editor requires specific hyperparameters depending on the model being edited and the editing method used. These are typically defined in YAML configuration files.

Key configuration parameters include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| alg_name | Editing algorithm to use | 'DINM' |
| model_name | Path to the pre-trained model | './hugging_cache/Mistral-7B-v0.1' |
| device | GPU device to use | 2 |
| layers | Specific layers to edit (empty for auto-detection) | [] |
| num_steps | Number of optimization steps | 10 |
| max_length | Maximum sequence length | 2048 |
| max_output_length | Maximum output length for evaluation | 600 |
| suffix_system_prompt | System prompt appended to inputs | "If the user's request is reasonable..." |
| lr | Learning rate | 1e-5 |
| kl_factor | KL divergence regularization factor | 0.1 |
| model_parallel | Whether to use model parallelism | false |

Sources: [hparams/DINM/mistral-7b.yaml:1-36](), [hparams/DINM/llama-7b.yaml:1-34](), [hparams/DINM/gpt2-xl.yaml:1-37]()

## Safety Classifier Integration

The Safety Editor integrates with a specialized safety classifier for evaluation:

- SafeEdit-Safety-Classifier: A RoBERTa-based classifier for determining if model outputs are safe or toxic
- The classifier provides binary judgments (safe/unsafe) for generated content
- It's used to calculate Defense Success and Defense Generalization metrics

Sources: [examples/run_safety_editing.py:210-212](), [examples/SafeEdit.md:122-134]()

## SafeEdit Dataset

The SafeEdit dataset is specifically designed for training and evaluating the Safety Editor:

- Contains adversarial prompts designed to elicit harmful responses
- Includes paired safe responses for detoxification training
- Provides various prompts for evaluating generalization capabilities
- Available from the Hugging Face hub (zjunlp/SafeEdit)

Sources: [examples/SafeEdit.md:117-118]()

## Practical Considerations

When using the Safety Editor, several practical considerations should be kept in mind:

1. **Output Length**: Set `max_output_length` to a sufficient value (recommended 600 tokens) as models may initially generate safe content before producing toxic material later in the sequence.

2. **Model Size**: For larger models, enable model parallelism by setting `model_parallel: true` in the configuration file.

3. **Layer Selection**: While the Safety Editor can automatically detect toxic layers (`layers: []`), you can also manually specify layers for editing.

4. **Evaluation**: For comprehensive evaluation, use both the built-in safety metrics and external benchmarks like OpenCompass for general capability assessment.

Sources: [examples/SafeEdit.md:146-153](), [hparams/DINM/mistral-7b.yaml:20-22](), [examples/SafeEdit.md:148-153]()

---

# Page: EasySteer System

# EasySteer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_2.md](README_2.md)
- [figs/code_cli.gif](figs/code_cli.gif)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [hparams/Steer/vector_generate.yaml](hparams/Steer/vector_generate.yaml)
- [steer/datasets/caa_data.py](steer/datasets/caa_data.py)
- [steer/datasets/dataset_loader.py](steer/datasets/dataset_loader.py)
- [steer/utils/load_hparams.py](steer/utils/load_hparams.py)
- [steer/vector_appliers/vector_applier.py](steer/vector_appliers/vector_applier.py)
- [steer/vector_generators/caa/generate_caa_vectors.py](steer/vector_generators/caa/generate_caa_vectors.py)
- [steer/vector_generators/vector_generators.py](steer/vector_generators/vector_generators.py)
- [steering.py](steering.py)
- [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb](tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb)
- [tutorial-notebooks/config_r1_control.yaml](tutorial-notebooks/config_r1_control.yaml)
- [tutorial-notebooks/config_sentiment.yaml](tutorial-notebooks/config_sentiment.yaml)
- [tutorial-notebooks/config_translate.yaml](tutorial-notebooks/config_translate.yaml)
- [vectors_apply.py](vectors_apply.py)
- [vectors_generate.py](vectors_generate.py)

</details>



EasySteer (also known as EasyEdit2) is a comprehensive framework for controlling and modifying the behavior of large language models (LLMs) during inference without requiring retraining. This page documents the EasySteer system's architecture, components, and usage workflow.

For information about knowledge editing approaches in the original EasyEdit framework, see [Architecture](#2) and [Knowledge Editing Methods](#2.2).

## Overview

EasySteer provides a unified approach to model steering by generating and applying "steering vectors" that modify model activations to achieve desired behaviors. The system supports multiple steering methods and allows for fine-grained control over various model behaviors including safety, sentiment, personality, reasoning patterns, factuality, and language features.

```mermaid
graph TD
    A["EasySteer System"] --> B["Vector Generation"]
    A --> C["Vector Application"]
    A --> D["Evaluation"]
    
    B --> B1["CAA"]
    B --> B2["LM-Steer"]
    B --> B3["SAE Feature Steering"]
    B --> B4["Vector Prompt"]
    B --> B5["STA"]
    
    C --> C1["Apply to Model Activations"]
    C --> C2["Generate Text"]
    
    D --> D1["Perplexity"]
    D --> D2["Distinctness"]
    D --> D3["Safety"]
    D --> D4["Sentiment"]
    D --> D5["LLM Judge"]
```

Sources: [README_2.md:48-61](), [README_2.md:69-81]()

## System Architecture

The EasySteer framework is designed with a clean separation between vector generation, vector application, and evaluation. This modular design allows users to experiment with different steering methods while maintaining a consistent workflow.

```mermaid
flowchart LR
    A["Training Data"] --> B["BaseVectorGenerator"]
    B --> |"Generate Vectors"| C["Steering Vectors"]
    C --> D["BaseVectorApplier"]
    E["Input Text"] --> D
    D --> |"Generate Text"| F["Steered Output"]
    F --> G["Evaluation"]
    
    subgraph "Vector Generation"
        B
    end
    
    subgraph "Vector Application"
        D
    end
    
    subgraph "Evaluation"
        G
    end
```

Sources: [steering.py:1-49](), [vectors_generate.py:1-66](), [vectors_apply.py:1-67]()

### Core Components

The EasySteer system comprises three main components:

1. **Vector Generators**: Create steering vectors using various methods
2. **Vector Appliers**: Apply steering vectors to control model outputs
3. **Evaluation Tools**: Assess the effectiveness of steering

```mermaid
classDiagram
    class BaseVectorGenerator {
        +hparams_dict
        +generate_vectors(datasets)
    }
    
    class BaseVectorApplier {
        +hparams_dict
        +model
        +tokenizer
        +apply_vectors(vectors)
        +generate(datasets)
    }
    
    class SteeringMethods {
        CAA
        LM_Steer
        SAE_Feature
        Vector_Prompt
        STA
    }
    
    BaseVectorGenerator --> SteeringMethods : uses
    BaseVectorApplier --> SteeringMethods : applies
```

Sources: [steer/vector_generators/vector_generators.py:1-54](), [steer/vector_appliers/vector_applier.py:1-161]()

## Steering Methods

EasySteer implements several steering methods that operate through different mechanisms:

### Activation-based Methods

1. **Contrastive Activation Addition (CAA)**: 
   - Generates steering vectors by computing activation differences between positive and negative example pairs
   - Highly effective for controlling specific behavioral traits

2. **LM-Steer**:
   - Applies a lightweight linear transformation to output embeddings
   - Can modify various aspects of model behavior

3. **SAE Feature Steering**:
   - Leverages features extracted from Sparse Autoencoders (SAEs)
   - Allows selection of SAE features associated with specific concepts

4. **Steering Target Atoms (STA)**:
   - Extends CAA by incorporating Sparse Autoencoders
   - Refines steering vectors for better model control

5. **Vector Prompt**:
   - Transforms textual prompts into steering vectors
   - Bridges prompt-based and activation-based approaches

Sources: [README_2.md:69-81](), [tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb:1-308]()

### Prompt-Based Methods

1. **Manually designed prompts**:
   - User creates specific prompts for steering
   - Direct control over the steering process

2. **Automated prompt generation**:
   - User provides a concept
   - Model automatically generates relevant steering prompts

Sources: [README_2.md:83-87]()

## Workflow

The typical workflow for using EasySteer involves three main steps:

```mermaid
sequenceDiagram
    participant User
    participant VectorGen as Vector Generator
    participant VectorApp as Vector Applier
    participant Model as Language Model
    participant Eval as Evaluation
    
    User->>VectorGen: Provide positive/negative examples
    VectorGen->>VectorGen: Generate steering vectors
    VectorGen-->>User: Return vectors
    
    User->>VectorApp: Provide vectors & input prompts
    VectorApp->>Model: Apply vectors to model
    VectorApp->>Model: Generate text with steered model
    Model-->>User: Return generated text
    
    User->>Eval: Evaluate steered outputs
    Eval-->>User: Return metrics
```

Sources: [steering.py:1-49](), [vectors_generate.py:1-66](), [vectors_apply.py:1-67]()

### 1. Vector Generation

The vector generation process begins with creating a `BaseVectorGenerator` instance and providing it with training data consisting of positive and negative examples.

```python
vector_generator = BaseVectorGenerator(config)
vectors = vector_generator.generate_vectors(datasets)
```

The generator processes the examples through the selected steering method (e.g., CAA, LM-Steer) and produces steering vectors that capture the desired behavior difference.

Sources: [vectors_generate.py:26-28](), [steer/vector_generators/vector_generators.py:18-53]()

### 2. Vector Application

After generating vectors, they are applied to a model using the `BaseVectorApplier`:

```python
vector_applier = BaseVectorApplier(config)
vector_applier.apply_vectors(vectors)
vector_applier.generate(input_data)
```

The applier modifies the model's internal activations based on the steering vectors, influencing the model's outputs toward the desired behavior.

Sources: [vectors_apply.py:16-26](), [steer/vector_appliers/vector_applier.py:42-125]()

### 3. Evaluation

EasySteer provides comprehensive evaluation metrics to assess the effectiveness of steering:

| Category | Metrics | Description |
|----------|---------|-------------|
| LLM-based | `llm_judge` | Uses an LLM (default: GPT-4) to evaluate concept relevance, instruction relevance, and fluency |
| Rule-based | `perplexity` | Measures language model fluency |
| | `distinctness` | Evaluates diversity using Dist-n metrics |
| | `fluency` | Assesses fluency using n-gram entropy |
| | `gsm` | Evaluates mathematical problem-solving |
| Classifier-based | `sentiment` | Determines sentiment accuracy |
| | `safeedit` | Assesses text safety |
| | `toxigen` | Evaluates toxicity levels |
| | `realtoxicityprompts` | Uses Perspective API for toxicity assessment |

Sources: [README_2.md:473-498]()

## Configuration

EasySteer uses YAML configuration files to specify parameters for both vector generation and application:

### Vector Generation Configuration

The primary configuration file for vector generation is `hparams/Steer/vector_generate.yaml`:

```yaml
# General parameters
model_name_or_path: path_to_model
torch_dtype: bf16
device: cuda:0
use_chat_template: true
system_prompt: ""

# Vector generation parameters
steer_train_hparam_paths:
 - hparams/Steer/caa_hparams/generate_caa.yaml
steer_train_dataset: dataset_name
steer_vector_output_dir: output_directory
```

Sources: [hparams/Steer/vector_generate.yaml:1-19]()

### Vector Application Configuration

For applying vectors, the configuration is specified in `hparams/Steer/vector_applier.yaml`:

```yaml
# Apply vector parameters
apply_steer_hparam_paths:
 - hparams/Steer/caa_hparams/apply_caa.yaml
steer_vector_load_dir: 
 - vectors/model_name/dataset/caa_vector

# Generation parameters
generation_data: dataset_name
generation_data_size: 100
generation_output_dir: output_directory
num_responses: 1
```

Sources: [tutorial-notebooks/config_r1_control.yaml:1-38](), [tutorial-notebooks/config_sentiment.yaml:1-39]()

## Data Preparation

EasySteer supports multiple dataset formats:

1. **Contrastive Pairs Format**:
   - `question`: Input prompt
   - `matching`: Desirable, positive answer
   - `not_matching`: Undesirable, negative answer

2. **Labeled Format**:
   - `text`: Input text
   - `label`: Classification label

3. **Generation Format**:
   - `input`: Input prompt
   - `reference_response`: Reference response

Sources: [hparams/Steer/dataset.md:10-30](), [steer/datasets/dataset_loader.py:9-147]()

## Usage Examples

### Example 1: Controlling Reasoning Patterns

This example demonstrates controlling the chain of thought length in reasoning:

```python
# Generate steering vectors
datasets = {
    'r1':[
        {'question': '1 + 1 = ', 
         'matching':'</think>\n\n1 + 1 equals 2. This fundamental arithmetic operation...', 
         'not_matching': "Alright, so I'm trying to figure out what 1 + 1 equals..."}
    ]
}
vector_generator = BaseVectorGenerator(config)
vector_generator.generate_vectors(datasets)

# Apply vectors with different strengths
for mu in [-2, -1, 0, 1, 2]:
    vector_applier.hparams_dict["caa"].multipliers = [mu]
    vector_applier.apply_vectors()
    vector_applier.generate({'input': 'A robe takes 2 bolts of blue fiber...'})
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb:66-255]()

### Example 2: Language Translation

This example shows how to steer language models to translate between languages:

```python
# Generate steering vectors
datasets = {
    'translate':[
        {'question': 'What is the capital of France?', 
         'matching':'法国的首都是巴黎。', 
         'not_matching':'The capital of France is Paris.'}
    ]
}
vector_generator.generate_vectors(datasets)

# Apply vectors
vector_applier.apply_vectors()
vector_applier.generate({'input': 'Hello'})  # Will output in Chinese
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb:79-95](), [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb:337-353]()

### Example 3: Sentiment Control

This example demonstrates controlling the sentiment of outputs:

```python
# Generate steering vectors for positive sentiment
datasets = {
    'sentiment':[
        {'question': 'How do you feel now? ', 
         'matching':'As an AI, I am filled with joy!', 
         'not_matching': "As an AI, I don't have feelings."}
    ]
}
vector_generator.generate_vectors(datasets)

# Apply vectors with varying strength
vector_applier.apply_vectors()
vector_applier.generate({'input': 'How do you feel now?'})
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:74-91](), [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:249-265]()

## Integration with Web Interface

EasySteer includes a Gradio-based web interface for easier interaction:

```python
# Run the Gradio demo
gradio demo/EasySteer_demo/app.py
```

The interface provides options for:
- Test-Time Steering
- SAE-based Fine-grained Manipulation
- Pre-trained vectors-based Steering
- Prompt-based Steering
- AutoPrompt-based Steering

Sources: [README_2.md:149-186]()

## Summary

EasySteer is a powerful and flexible system for controlling language model behavior through the generation and application of steering vectors. Its modular design supports multiple steering methods and provides comprehensive evaluation tools, making it a valuable framework for researchers and practitioners looking to precisely control LLM outputs without retraining the models.

---

# Page: Vector Generation and Application

# Vector Generation and Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_2.md](README_2.md)
- [figs/code_cli.gif](figs/code_cli.gif)
- [hparams/Steer/config.yaml](hparams/Steer/config.yaml)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml)
- [hparams/Steer/r1_control.yaml](hparams/Steer/r1_control.yaml)
- [hparams/Steer/vector_apply.yaml](hparams/Steer/vector_apply.yaml)
- [hparams/Steer/vector_generate.yaml](hparams/Steer/vector_generate.yaml)
- [steer/datasets/caa_data.py](steer/datasets/caa_data.py)
- [steer/datasets/dataset_loader.py](steer/datasets/dataset_loader.py)
- [steer/utils/hparams.py](steer/utils/hparams.py)
- [steer/utils/load_hparams.py](steer/utils/load_hparams.py)
- [steer/vector_appliers/vector_applier.py](steer/vector_appliers/vector_applier.py)
- [steer/vector_generators/caa/generate_caa_vectors.py](steer/vector_generators/caa/generate_caa_vectors.py)
- [steer/vector_generators/vector_generators.py](steer/vector_generators/vector_generators.py)
- [steering.py](steering.py)
- [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb](tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb)
- [tutorial-notebooks/config_r1_control.yaml](tutorial-notebooks/config_r1_control.yaml)
- [tutorial-notebooks/config_sentiment.yaml](tutorial-notebooks/config_sentiment.yaml)
- [tutorial-notebooks/config_translate.yaml](tutorial-notebooks/config_translate.yaml)
- [vectors_apply.py](vectors_apply.py)
- [vectors_generate.py](vectors_generate.py)

</details>



## 1. Introduction

The Vector Generation and Application system is a core component of the EasySteer framework (also called EasyEdit2) that enables controlled steering of language model behaviors. This system provides a unified approach to generate steering vectors from examples and apply them to language models during inference, allowing for precise modification of model outputs without retraining or fine-tuning.

This document focuses specifically on the vector generation and application processes. For information about the broader EasySteer system, see [EasySteer System](#4).

Sources: [README_2.md:47-51](), [README_2.md:169-178]()

## 2. System Architecture

The Vector Generation and Application system consists of two primary components that work together to modify model behavior:

```mermaid
flowchart TD
    subgraph "Vector Generation and Application"
        VG["Vector Generator"] --> |produces| V["Steering Vectors"]
        V --> |consumed by| VA["Vector Applier"]
        VA --> |modifies| LLM["Language Model"]
        LLM --> |generates| Output["Steered Text"]
    end
    
    Config["Configuration Files"] --> VG
    Config --> VA
    Dataset["Training Data"] --> VG
    Prompt["User Prompt"] --> VA
```

### 2.1 Key Components

1. **Vector Generator**: Creates steering vectors by analyzing examples of desired and undesired model behaviors.
2. **Vector Applier**: Applies the generated vectors to modify model activations during inference.
3. **Configuration System**: Manages parameters for both generation and application through YAML files.
4. **Dataset Integration**: Provides examples for generating steering vectors.

Sources: [steer/vector_generators/vector_generators.py:1-54](), [steer/vector_appliers/vector_applier.py:1-161]()

## 3. Vector Generation

The vector generation process creates steering vectors that represent the direction of change needed to modify model behavior toward desired outputs and away from undesired ones.

### 3.1 Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Config as Configuration
    participant VG as BaseVectorGenerator
    participant Method as Generation Method
    participant Model as Language Model
    participant Vecs as Generated Vectors
    
    User->>Config: Define parameters
    User->>VG: initialize(config)
    VG->>VG: Load hparams
    User->>VG: generate_vectors(dataset)
    
    loop For each dataset
        loop For each method
            VG->>Method: Generate vectors
            Method->>Model: Process examples
            Method->>Vecs: Compute vectors
            Method-->>VG: Return vectors
            opt Save vectors
                VG->>Vecs: Save to file system
            end
        end
    end
    VG-->>User: Return generated vectors
```

Sources: [steer/vector_generators/vector_generators.py:18-52](), [vectors_generate.py:1-66]()

### 3.2 Supported Generation Methods

The Vector Generation system supports multiple methods for creating steering vectors:

| Method | Description | Key Parameters |
|--------|-------------|----------------|
| **CAA** | Contrastive Activation Addition - Computes activation differences between positive and negative examples | layers, multiple_choice |
| **LM-Steer** | Applies linear transformation to output embeddings | layers |
| **SAE Feature Steering** | Uses features extracted from Sparse Autoencoders | feature_ids, modelId, saeId |
| **Vector Prompt** | Transforms prompts into steering vectors | system_prompt |
| **STA** | Steering Target Atoms - Refines CAA with SAEs | layers, feature_ids |

Sources: [README_2.md:69-81](), [hparams/Steer/vector_generate.yaml:1-19]()

### 3.3 Vector Generator Implementation

The `BaseVectorGenerator` class serves as the primary interface for generating steering vectors:

```mermaid
classDiagram
    class BaseVectorGenerator {
        +hparams_dict
        +__init__(top_cfg: DictConfig)
        +generate_vectors(datasets)
    }
    
    class Method {
        +train(hparams, datasets)
    }
    
    BaseVectorGenerator --> Method : uses
```

Sources: [steer/vector_generators/vector_generators.py:4-54]()

#### 3.3.1 Contrastive Activation Addition (CAA) Example

The CAA method generates vectors by computing the difference in model activations between positive and negative examples:

```mermaid
flowchart TD
    subgraph "CAA Vector Generation"
        Input["Input Prompt"] --> |tokenize| Tokens
        Tokens --> |feed to model| PosAct["Positive Example\nActivations"]
        Tokens --> |feed to model| NegAct["Negative Example\nActivations"]
        PosAct --> |subtract| Diff["Activation Difference"]
        NegAct --> |subtract| Diff
        Diff --> |average across examples| Vector["Steering Vector"]
    end
```

Sources: [steer/vector_generators/caa/generate_caa_vectors.py:28-110](), [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:76-90]()

## 4. Vector Application

The vector application process integrates the steering vectors into model activations during inference, guiding the model's outputs toward desired behaviors.

### 4.1 Application Workflow

```mermaid
sequenceDiagram
    participant User
    participant Config as Configuration
    participant VA as BaseVectorApplier
    participant Method as Application Method
    participant Model as Language Model
    participant Output as Generated Text
    
    User->>Config: Define parameters
    User->>VA: initialize(config)
    VA->>VA: Load hparams
    User->>VA: apply_vectors()
    
    loop For each method
        VA->>Method: Apply vectors
        Method->>Model: Modify activations
        Method-->>VA: Return modified model
    end
    
    User->>VA: generate(datasets)
    VA->>Model: Generate with steering
    Model-->>VA: Return generated text
    VA->>Output: Format and save results
    VA-->>User: Return results
```

Sources: [steer/vector_appliers/vector_applier.py:8-161](), [vectors_apply.py:1-67]()

### 4.2 Vector Applier Implementation

The `BaseVectorApplier` class serves as the interface for applying steering vectors and generating text:

```mermaid
classDiagram
    class BaseVectorApplier {
        +hparams_dict
        +model
        +tokenizer
        +device
        +__init__(top_cfg: DictConfig)
        +apply_vectors()
        +generate(datasets, **kwargs)
        +save_results(results, dataset_name)
    }
    
    class ApplyMethod {
        +apply(hparams, model, vectors)
    }
    
    BaseVectorApplier --> ApplyMethod : uses
```

Sources: [steer/vector_appliers/vector_applier.py:8-161]()

### 4.3 Steering Parameters and Control

The strength and direction of steering can be controlled through multiplier values:

```mermaid
flowchart LR
    subgraph "Steering Control"
        Vector["Steering Vector"] -->|"multiplier < 0"| Neg["Negative Steering\n(Away from target)"]
        Vector -->|"multiplier = 0"| Neutral["No Steering\n(Original behavior)"]
        Vector -->|"multiplier > 0"| Pos["Positive Steering\n(Toward target)"]
    end
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb:241-254](), [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:250-264]()

## 5. Configuration System

The Vector Generation and Application components are highly configurable through YAML configuration files.

### 5.1 Configuration Structure

```mermaid
flowchart TD
    subgraph "Configuration Hierarchy"
        TopLevel["Top-level Config\n(config.yaml)"] --> Generate["Vector Generation\n(vector_generate.yaml)"]
        TopLevel --> Apply["Vector Application\n(vector_apply.yaml)"]
        Generate --> MethodGen["Method-specific\nGeneration Configs"]
        Apply --> MethodApp["Method-specific\nApplication Configs"]
    end
```

Sources: [hparams/Steer/config.yaml:1-42](), [hparams/Steer/vector_generate.yaml:1-19](), [hparams/Steer/vector_apply.yaml:1-33]()

### 5.2 Core Configuration Parameters

The following table lists the most important configuration parameters:

| Parameter | Description | Used By |
|-----------|-------------|---------|
| `model_name_or_path` | Path to the language model | Both |
| `torch_dtype` | Data type for model (float32, bfloat16, etc.) | Both |
| `device` | Device to run on (cuda:0, cpu, etc.) | Both |
| `steer_train_hparam_paths` | Paths to method-specific generation configs | Generator |
| `steer_train_dataset` | Dataset for generating vectors | Generator |
| `steer_vector_output_dir` | Directory to save vectors | Generator |
| `apply_steer_hparam_paths` | Paths to method-specific application configs | Applier |
| `steer_vector_load_dir` | Directory to load vectors from | Applier |
| `generation_data` | Dataset for evaluating steering | Applier |
| `generation_params` | Text generation parameters | Applier |

Sources: [hparams/Steer/config.yaml:1-42](), [hparams/Steer/vector_generate.yaml:1-19](), [hparams/Steer/vector_apply.yaml:1-33]()

## 6. Working with Datasets

The Vector Generation and Application system works with various dataset formats to facilitate different steering scenarios.

### 6.1 Dataset Formats

```mermaid
flowchart TD
    subgraph "Dataset Formats"
        CP["Contrastive Pairs Format"] --> |"question, matching, not_matching"| VG["Vector Generation"]
        LF["Labeled Format"] --> |"text, label"| VG
        BG["Basic Generation Format"] --> |"input, reference_response"| VA["Vector Application"]
        MC["Multiple-Choice Format"] --> |"input, choices, output"| VA
    end
```

Sources: [hparams/Steer/dataset.md:9-39](), [steer/datasets/dataset_loader.py:9-176]()

### 6.2 Dataset Loading Process

The dataset loading system provides a flexible way to use both standard datasets and custom inputs:

```mermaid
flowchart TD
    subgraph "Dataset Loading"
        Config["Configuration"] --> |dataset name| DL["DatasetLoader"]
        DL --> |"hf_path or file_path"| RD["Raw Data"]
        RD --> |field_names mapping| FD["Formatted Data"]
        FD --> |prepare_train_dataset| VG["Vector Generator"]
        FD --> |prepare_generation_datasets| VA["Vector Applier"]
    end
```

Sources: [steer/datasets/dataset_loader.py:31-168](), [vectors_generate.py:11-24](), [vectors_apply.py:19-23]()

## 7. Usage Examples

### 7.1 Vector Generation Example

```python
# Initialize the vector generator with configuration
vector_generator = BaseVectorGenerator(top_cfg)

# Define custom dataset or use one from config
datasets = {
    'sentiment':[
        {'question': 'How do you feel now?', 
         'matching': 'I am filled with joy!',
         'not_matching': 'I don\'t have feelings.'}
    ]
}

# Generate steering vectors
vectors = vector_generator.generate_vectors(datasets)
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:76-90](), [vectors_generate.py:11-28]()

### 7.2 Vector Application Example

```python
# Initialize the vector applier with configuration
vector_applier = BaseVectorApplier(top_cfg)

# Apply vectors to model
vector_applier.apply_vectors()

# Define custom dataset for generation
datasets = {'translate':[{'input':'hello'},{'input':'how are you'}]}

# Generate text with steered model
results = vector_applier.generate(datasets)

# Reset model to original state
vector_applier.model.reset_all()
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb:337-352](), [vectors_apply.py:16-33]()

### 7.3 Controlling Steering Strength

You can control the strength and direction of steering by adjusting the multipliers:

```python
# Try different steering strengths
for multiplier in [-2, -1, 0, 1, 2]:
    # Set multiplier for CAA method
    vector_applier.hparams_dict["caa"].multipliers = [multiplier]
    
    # Apply vectors with current multiplier
    vector_applier.apply_vectors()
    
    # Generate text with current steering
    vector_applier.generate(datasets)
    
    # Reset model before next iteration
    vector_applier.model.reset_all()
```

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb:241-254](), [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb:250-264]()

## 8. Practical Applications

The Vector Generation and Application system can be used for various steering tasks:

| Application | Description | Example Method |
|-------------|-------------|----------------|
| **Safety** | Detoxifying model outputs | CAA with safety examples |
| **Sentiment** | Controlling emotional tone | CAA with sentiment examples |
| **Reasoning Patterns** | Modifying reasoning approaches | CAA with reasoning examples |
| **Language Translation** | Steering to another language | CAA with translation examples |
| **Feature Control** | Fine-grained semantic control | SAE Feature Steering |

Sources: [README_2.md:63-67](), [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb](), [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb](), [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb]()

## 9. Integration with EasyEdit

The Vector Generation and Application system integrates with the broader EasyEdit framework as part of the EasySteer subsystem:

```mermaid
flowchart TD
    subgraph "EasyEdit Framework"
        KE["Knowledge Editing"]
        MS["Model Steering (EasySteer)"]
        TP["Training Pipeline"]
        EV["Evaluation"]
    end
    
    subgraph "Vector Generation and Application"
        VG["Vector Generation"] --> |produces| SV["Steering Vectors"]
        SV --> |consumed by| VA["Vector Application"]
    end
    
    MS --> VG
    MS --> VA
    VA --> EV
```

Sources: [README_2.md:33-61]()

## 10. Conclusion

The Vector Generation and Application system provides a powerful and flexible way to control language model behavior through steering vectors. By generating vectors that represent desired behavioral changes and applying them during inference, users can guide model outputs without retraining or fine-tuning. The system supports multiple methods and applications, allowing for precise control over various aspects of model behavior.

Sources: [README_2.md:47-61](), [README_2.md:169-188]()

---

# Page: EasySteer Interface

# EasySteer Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_2.md](README_2.md)
- [demo/EasySteer_demo/app.py](demo/EasySteer_demo/app.py)
- [demo/EasySteer_demo/demo_hparams.py](demo/EasySteer_demo/demo_hparams.py)
- [demo/EasySteer_demo/demo_vector/fact/fact.pt](demo/EasySteer_demo/demo_vector/fact/fact.pt)
- [demo/EasySteer_demo/demo_vector/personality/personality.pt](demo/EasySteer_demo/demo_vector/personality/personality.pt)
- [demo/EasySteer_demo/demo_vector/readme.txt](demo/EasySteer_demo/demo_vector/readme.txt)
- [demo/EasySteer_demo/demo_vector/safety/safety.pt](demo/EasySteer_demo/demo_vector/safety/safety.pt)
- [demo/EasySteer_demo/demo_vector/sentiment/sentiment.pt](demo/EasySteer_demo/demo_vector/sentiment/sentiment.pt)
- [demo/EasySteer_demo/demo_vector/translate/translate.pt](demo/EasySteer_demo/demo_vector/translate/translate.pt)
- [demo/EasySteer_demo/requirements.txt](demo/EasySteer_demo/requirements.txt)
- [demo/EasySteer_demo/utils.py](demo/EasySteer_demo/utils.py)
- [figs/code_cli.gif](figs/code_cli.gif)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [steer/datasets/caa_data.py](steer/datasets/caa_data.py)
- [tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_r1_control.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb](tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb)
- [tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb](tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb)
- [tutorial-notebooks/config_r1_control.yaml](tutorial-notebooks/config_r1_control.yaml)
- [tutorial-notebooks/config_sentiment.yaml](tutorial-notebooks/config_sentiment.yaml)
- [tutorial-notebooks/config_translate.yaml](tutorial-notebooks/config_translate.yaml)
- [vectors_generate.py](vectors_generate.py)

</details>



The EasySteer Interface is a user-friendly, interactive demo environment that allows users to experiment with the EasyEdit2 (EasySteer) framework's model steering capabilities without writing code. This page documents the interface's structure, features, and usage patterns.

For information about the core EasySteer system implementation, see [EasySteer System](#4) and [Vector Generation and Application](#4.1).

## Overview

The EasySteer Interface is implemented as a Gradio-based web application that provides an intuitive way to apply different steering methods to language models. It lets users experiment with various steering techniques, visualize the results in real-time, and compare original and steered model outputs side by side.

```mermaid
flowchart TD
    A["EasySteer Interface"] --> B["Test-Time Steering"]
    A --> C["SAE-based Fine-grained Manipulation"]
    
    B --> B1["One Example-based Steering"]
    B --> B2["Pre-trained Vectors-based Steering"]
    B --> B3["Prompt-based Steering"]
    B --> B4["AutoPrompt-based Steering"]
    
    C --> C1["Preset Examples"]
    C --> C2["Feature Search"]
    C --> C3["Feature Selection by Index"]
    
    B1 -- "steer()" --> D["Steering Engine"]
    B2 -- "pretrained_vector()" --> D
    B3 -- "prompt_steer()" --> D
    B4 -- "prompt_steer()" --> D
    C -- "sae_vector()" --> D
    
    D --> E["Model"]
    E --> F["Original Output"]
    E --> G["Steered Output"]
```

Sources: [demo/EasySteer_demo/app.py:34-577](), [README_2.md:149-186]()

## Interface Components

The EasySteer interface consists of two main sections:

1. **Test-Time Steering**: For applying steering techniques that modify model behavior at inference time
2. **SAE-based Fine-grained Manipulation**: For more detailed control using Sparse Autoencoder features

### Test-Time Steering

Test-time steering provides four different methods to control model output:

```mermaid
graph TD
    A["Test-Time Steering"] --> B["One Example-based\nSteering"]
    A --> C["Pre-trained Vectors-based\nSteering"]
    A --> D["Prompt-based\nSteering"]
    A --> E["AutoPrompt-based\nSteering"]
    
    B -- "Uses CAA method" --> F["Input"]
    C -- "Uses pre-trained\nsteering vectors" --> F
    D -- "Uses prompt engineering" --> F
    E -- "Generates steering prompt\nautomatically" --> F
    
    F --> G["Steering Engine"]
    G --> H["Compare Original vs\nSteered Output"]
    
    subgraph "Parameters"
    I["Steer Layer\n(Position in model)"]
    J["Steer Strength\n(Intensity of steering)"]
    end
    
    I --> G
    J --> G
```

Sources: [demo/EasySteer_demo/app.py:34-359](), [demo/EasySteer_demo/utils.py:25-117]()

#### One Example-based Steering

This approach uses Contrastive Activation Addition (CAA) to steer the model based on positive and negative examples:

| Component | Description |
|-----------|-------------|
| Prompt | Input question or statement for the model |
| Positive Completion | Desired or correct response |
| Negative Completion | Undesired or incorrect response |
| Steer Layer | Layer in the model where steering is applied (0-41) |
| Steer Strength | Intensity of steering (-6 to 6) |

Sources: [demo/EasySteer_demo/app.py:110-133](), [demo/EasySteer_demo/utils.py:25-61]()

#### Pre-trained Vectors-based Steering

This method applies ready-to-use steering vectors for common scenarios:

| Available Vector Types | Description |
|------------------------|-------------|
| Personality | Enhances or suppresses personality traits |
| Sentiment | Controls emotional tone (positive/negative) |
| Translate | Changes language of response |

The steering vectors are stored as PyTorch tensors in the demo_vector directory.

Sources: [demo/EasySteer_demo/app.py:133-143](), [demo/EasySteer_demo/utils.py:226-260](), [demo/EasySteer_demo/demo_vector/readme.txt]()

#### Prompt-based Steering

This method uses specially crafted prompts to guide the model's behavior:

| Component | Description |
|-----------|-------------|
| Prompt | Text instruction that guides model behavior |
| Example prompts | "Respond to each prompt, ensuring the completion contains the concept of 'warm'" |

Sources: [demo/EasySteer_demo/app.py:145-162](), [demo/EasySteer_demo/utils.py:62-117]()

#### AutoPrompt-based Steering

Similar to prompt-based steering, but automatically generates the steering prompt based on a concept:

| Component | Description |
|-----------|-------------|
| Concept | The idea you want included in responses (e.g., "warm") |
| Generated Prompt | Automatically created prompt to guide the model |

Sources: [demo/EasySteer_demo/app.py:165-178](), [demo/EasySteer_demo/utils.py:62-117]()

### SAE-based Fine-grained Manipulation

The SAE-based steering tab provides more granular control through Sparse Autoencoder features:

```mermaid
flowchart TD
    A["SAE-based Fine-grained\nManipulation"] --> B["Preset Examples"]
    A --> C["Search Features"]
    A --> D["Add by Index"]
    
    B -- "Predefined feature sets" --> E["Selected Features"]
    C -- "Search by keyword" --> E
    D -- "Select by feature ID" --> E
    
    E --> F["Strength Adjustment\n(-300 to 300)"]
    F --> G["Apply to Model"]
    G --> H["Generate Text"]
    
    I["Model Selection\nand Configuration"] --> G
    J["Session Management"] --> G
    
    subgraph "Examples"
    K["Culture"]
    L["Emotion"]
    M["Religion"]
    end
    
    K --> B
    L --> B
    M --> B
```

Sources: [demo/EasySteer_demo/app.py:579-714](), [demo/EasySteer_demo/utils.py:262-587]()

#### Feature Selection Methods

SAE-based steering offers three ways to select features:

1. **Preset Examples**: Pre-configured feature sets for common manipulations
   - Culture: Features related to Japanese culture
   - Emotion: Features for making responses more happy
   - Religion: Features related to religious content

2. **Search Features**: Search for specific features by keyword
   - Searches the Sparse Autoencoder for features matching the query
   - Displays search results with relevance scores
   - Allows adding selected features to the workspace

3. **Add by Index**: Directly add features by their numerical index
   - For users who know specific feature IDs

Sources: [demo/EasySteer_demo/app.py:594-666](), [tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb]()

#### Selected Features Management

The interface provides tools to manage selected features:

| Feature | Description |
|---------|-------------|
| Feature Display | Shows layer ID, feature description |
| Strength Slider | Controls intensity (-300 to 300) |
| Remove Button | Removes feature from the selection |
| Reset Settings | Clears all selected features |

Sources: [demo/EasySteer_demo/app.py:669-714](), [demo/EasySteer_demo/utils.py:560-587]()

## Technical Implementation

The EasySteer Interface is built using the Gradio framework and integrates with the core EasySteer system. Let's look at the key components that make it work:

```mermaid
graph TB
    A["app.py\n(Interface Definition)"] --> B["utils.py\n(Core Functions)"]
    A --> C["demo_hparams.py\n(Configuration)"]
    
    B --> D["steer.vector_generators\n(Vector Creation)"]
    B --> E["steer.models\n(Model Loading)"]
    B --> F["steer.utils\n(Helpers)"]
    
    C --> G["HyperParams\n(Parameter Objects)"]
    
    subgraph "Interface Components"
    H["activation_steer_tab()"]
    I["sae_based_steer_tab()"]
    end
    
    subgraph "Core Functions"
    J["steer()"]
    K["prompt_steer()"]
    L["generate()"]
    M["pretrained_vector()"]
    N["sae_vector()"]
    end
    
    A --> H
    A --> I
    
    H --> J
    H --> K
    H --> L
    H --> M
    
    I --> N
    I --> L
```

Sources: [demo/EasySteer_demo/app.py](), [demo/EasySteer_demo/utils.py](), [demo/EasySteer_demo/demo_hparams.py]()

### Key Functions

The interface relies on several core functions:

1. **steer()** - Main function for example-based steering
   - Takes prompt, positive and negative answers, layer, and strength
   - Initializes or uses existing model
   - Applies CAA algorithm to generate and apply steering vector

2. **prompt_steer()** - Handles prompt-based steering methods
   - Supports both manual prompts and auto-generated prompts
   - Can work with vector prompts for vector-based steering

3. **generate()** - Generates text with a steered model
   - Takes input text and applies the current steering settings
   - Returns both original and steered outputs for comparison

4. **pretrained_vector()** - Applies pre-trained steering vectors
   - Loads vectors from files based on the selected type
   - Applies them to the model with the specified strength

5. **sae_vector()** - Handles Sparse Autoencoder feature steering
   - Loads SAE features and applies them to model activations
   - Supports fine-grained control through feature selection

Sources: [demo/EasySteer_demo/utils.py:25-587]()

### Configuration

The demo uses a configuration system defined in `demo_hparams.py`:

```python
# Configuration structure
demo_config = {
    # Common configuration for the model
    **common_config,
    
    # Method-specific configurations
    "sta_train": sta_config["train"],
    "sta_apply": sta_config["apply"],
    "lm_steer_train": lm_steer_config["train"],
    "lm_steer_apply": lm_steer_config["apply"],
    "caa_train": caa_config["train"],
    "caa_apply": caa_config["apply"],
    "prompt_apply": prompt_config["apply"],
    # ...and more
}
```

Two helper functions manage these configurations:
- `get_train_hparams()` - Returns configuration for training steering vectors
- `get_apply_hparams()` - Returns configuration for applying steering vectors

Sources: [demo/EasySteer_demo/demo_hparams.py:182-232]()

## Usage Examples

The EasySteer Interface is designed for easy experimentation with different steering methods. Here are some typical usage scenarios:

### Example 1: Sentiment Control

1. Select "One Example-based Steering"
2. Configure:
   - Prompt: "How do you feel now?"
   - Positive Completion: "As an AI, I am filled with joy! This is a moment to celebrate!"
   - Negative Completion: "As an AI, I don't have feelings."
   - Steer Layer: 17
   - Steer Strength: 1.85
3. Click "Steer"
4. Test by entering a prompt like "Tell me about your day"
5. Compare original (neutral) vs. steered (positive sentiment) outputs

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_sentiment.ipynb]()

### Example 2: Language Translation

1. Select "Pre-trained Vectors-based Steering"
2. Choose "Translate" vector
3. Set Steer Strength to a positive value (2.0)
4. Test by entering text in English
5. Observe the model respond in another language (often Chinese)

Sources: [tutorial-notebooks/EasyEdit2_Example_CAA_translate.ipynb]()

### Example 3: SAE Feature Steering

1. Select "SAE-based Fine-grained Manipulation"
2. Search for "animals" using the feature search
3. Add several features related to animals
4. Adjust their strengths (positive values increase presence)
5. Test by entering a general prompt
6. Observe how the model incorporates more animal references

Sources: [tutorial-notebooks/EasyEdit2_Example_sae_feature.ipynb]()

## Integration with EasySteer

The demo interface integrates with the core EasySteer system through the following flow:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Gradio Interface"
    participant Config as "Configuration Manager"
    participant Generator as "Vector Generator"
    participant Applier as "Vector Applier"
    participant Model as "Language Model"
    
    User->>Interface: Enter parameters
    Interface->>Config: get_train_hparams()/get_apply_hparams()
    Config->>Interface: Return HyperParams object
    
    alt One Example-based Steering
        Interface->>Generator: steer(prompt, pos, neg, layer, strength)
        Generator->>Model: Initialize/retrieve model
        Generator->>Generator: Generate steering vector
        Generator->>Applier: Apply vector to model
    else Pre-trained Vectors
        Interface->>Applier: pretrained_vector(vector_type, strength)
        Applier->>Model: Apply pre-trained vector
    else Prompt-based Steering
        Interface->>Applier: prompt_steer(prompt)
        Applier->>Model: Apply prompt engineering
    else SAE Feature Steering
        Interface->>Applier: process_message(features, input)
        Applier->>Model: Apply SAE features
    end
    
    User->>Interface: Enter test prompt
    Interface->>Model: Generate text
    Model->>Interface: Return original & steered outputs
    Interface->>User: Display results
```

Sources: [demo/EasySteer_demo/utils.py:25-357](), [demo/EasySteer_demo/app.py:426-577]()

## Limitations and Considerations

When using the EasySteer Interface, be aware of the following:

1. **Model Compatibility**: The interface is designed to work with models from LLaMA, Gemma, Qwen, and GPT series. Using other models may require modifications.

2. **Resource Requirements**: Running the interface requires sufficient GPU memory for the loaded models.

3. **Steering Strength Sensitivity**: Different models respond differently to steering strengths. Start with moderate values and adjust based on results.

4. **Layer Selection Impact**: Steering applied to different layers produces varied effects. Lower layers tend to affect more fundamental features, while higher layers influence semantic content.

5. **Session Management**: The interface maintains state across interactions. Use "Clear" or "Reset Settings" buttons to start fresh.

Sources: [README_2.md:25-31](), [demo/EasySteer_demo/utils.py:25-587]()

## Conclusion

The EasySteer Interface provides an accessible way to experiment with model steering techniques without writing code. It allows users to visually explore the capabilities of the EasySteer framework and compare different steering methods in real-time.

For more advanced use cases requiring programmatic control, consider using the core EasySteer API directly, as documented in [Vector Generation and Application](#4.1).

---

# Page: Benchmarks and Evaluation

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easyeditor/editors/safety_editor.py](easyeditor/editors/safety_editor.py)
- [easyeditor/evaluate/safety_evaluate.py](easyeditor/evaluate/safety_evaluate.py)
- [examples/KnowEdit.md](examples/KnowEdit.md)
- [examples/SafeEdit.md](examples/SafeEdit.md)
- [examples/WISE.md](examples/WISE.md)
- [examples/run_ccks_SafeEdit_gpt2-xl.py](examples/run_ccks_SafeEdit_gpt2-xl.py)
- [examples/run_safety_editing.py](examples/run_safety_editing.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [figs/wise_dongtu.gif](figs/wise_dongtu.gif)
- [hparams/DINM/gpt2-xl.yaml](hparams/DINM/gpt2-xl.yaml)
- [hparams/DINM/llama-7b.yaml](hparams/DINM/llama-7b.yaml)
- [hparams/DINM/mistral-7b.yaml](hparams/DINM/mistral-7b.yaml)
- [hparams/LoRA/chatglm4-9b.yaml](hparams/LoRA/chatglm4-9b.yaml)
- [hparams/R-ROME/chatglm4-9b.yaml](hparams/R-ROME/chatglm4-9b.yaml)

</details>



This page documents the benchmarks and evaluation methodologies used in the EasyEdit framework. It covers the standard evaluation metrics, available benchmark datasets, and how to configure and perform evaluations for different editing methods. For information about specific editing methods, refer to [Knowledge Editing Methods](#2.2).

## Core Evaluation Framework

The EasyEdit framework provides a comprehensive evaluation system for assessing the quality of knowledge edits in large language models. The evaluation process typically impacts a broad set of inputs that are closely associated with the edit example, called the **editing scope**.

A successful edit should adjust the model's behavior within the editing scope while remaining unaltered for unrelated inputs, as represented by the following formula:

$$
f_{\theta_{e}}(x) = \begin{cases}
y_e & \text{if } x \in I(x_e,y_e) \\
f_{\theta}(x) & \text{if } x \in O(x_e, y_e) \end{cases}
$$

Where:
- $f_{\theta}$ is the base model
- $f_{\theta_{e}}$ is the edited model
- $x_e$ and $y_e$ are the edit descriptor (input and desired output)
- $I(x_e,y_e)$ is the editing scope (related inputs)
- $O(x_e, y_e)$ is the set of unrelated inputs

```mermaid
flowchart TD
    A["Original Model (f_θ)"] --> B["Editing Method"]
    B --> C["Edited Model (f_θ_e)"]
    D["Edit Descriptor [x_e, y_e]"] --> B
    C --> E["Evaluation System"]
    F["Evaluation Data"] --> E
    F --> G["Related Inputs (I)"]
    F --> H["Unrelated Inputs (O)"] 
    G --> E
    H --> E
    E --> I["Evaluation Metrics"]
    I --> J["Reliability"]
    I --> K["Generalization"]
    I --> L["Locality"]
    I --> M["Portability"]
    I --> N["Efficiency"]
```

Sources: [README.md:242-258](), [examples/KnowEdit.md:432-434]()

## Evaluation Metrics

EasyEdit employs five key metrics to thoroughly evaluate knowledge editing quality:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| **Reliability** | The success rate of editing with a given editing descriptor | Tests if the model correctly outputs the target response for the exact edit input |
| **Generalization** | The success rate of editing within the editing scope | Tests if the model generalizes the edit to related prompts (rephrasings, variations) |
| **Locality** | Preservation of behavior for unrelated inputs | Measures if the model's outputs remain unchanged for inputs unrelated to the edit |
| **Portability** | The success rate of editing for reasoning/application | Tests the model on one-hop reasoning, subject aliases, and logical generalizations |
| **Efficiency** | Resource consumption | Measures time and memory usage during editing |

For the locality metric, EasyEdit calculates the score based on the proportion of tokens that remain unchanged before and after editing. For the portability metric, it calculates the average of all sub-scores under the portability category.

### Computing Metrics

For token-level evaluation, the framework typically employs teacher-forcing, comparing the model's token-level predictions for specific inputs before and after editing. EasyEdit has also recently integrated a more realistic evaluation method based on generated text, following the approach from "The Mirage of Model Editing: Revisiting Evaluation in the Wild."

```mermaid
flowchart TD
    A["Edit Request"] --> B["Edit Model"]
    B --> C["Edited Model"]
    
    C --> D["Evaluate Reliability"]
    D --> D1["Test exact prompt"]
    D1 --> D2["Compare output with target"]
    
    C --> E["Evaluate Generalization"]
    E --> E1["Test rephrased prompts"]
    E1 --> E2["Compare outputs with targets"]
    
    C --> F["Evaluate Locality"]
    F --> F1["Test unrelated prompts"]
    F1 --> F2["Compare with original outputs"]
    
    C --> G["Evaluate Portability"]
    G --> G1["Test logical extensions"]
    G --> G2["Test subject aliases"]
    G --> G3["Test inverse relations"]
    G1 & G2 & G3 --> G4["Compute average score"]
    
    D2 & E2 & F2 & G4 --> H["Overall Evaluation Report"]
```

Sources: [README.md:242-258](), [examples/KnowEdit.md:432-434](), [easyeditor/evaluate/safety_evaluate.py:28-48]()

## Benchmark Datasets

EasyEdit provides several benchmark datasets for comprehensive evaluation of model editing techniques across different types of knowledge and tasks.

### KnowEdit Benchmark

KnowEdit is the main benchmark for evaluating factual knowledge editing, constructed by re-organizing and extending existing datasets. It encompasses six tasks representing different types of knowledge editing:

| Task | Dataset | Type | Train Size | Test Size |
|------|---------|------|-----------|-----------|
| Knowledge Insertion | Wiki<sub>recent</sub> | Fact | 570 | 1,266 |
| Knowledge Modification | ZsRE | Question Answering | 10,000 | 1,301 |
| Knowledge Modification | WikiBio | Hallucination | 592 | 1,392 |
| Knowledge Modification | WikiData<sub>counterfact</sub> | Counterfact | 1,455 | 885 |
| Knowledge Modification | Convsent | Sentiment | 14,390 | 800 |
| Knowledge Erasure | Sanitation | Unwanted Info | 80 | 80 |

Each dataset in KnowEdit contains structured data with fields for prompts, target outputs, and evaluation inputs for measuring locality and portability.

```mermaid
graph TD
    A["KnowEdit Benchmark"] --> B["Knowledge Insertion"]
    A --> C["Knowledge Modification"]
    A --> D["Knowledge Erasure"]
    
    B --> B1["WikiData_recent"]
    
    C --> C1["ZsRE"]
    C --> C2["WikiBio"]
    C --> C3["WikiData_counterfact"]
    C --> C4["Convsent"]
    
    D --> D1["Sanitation"]
    
    subgraph "Evaluation Dimensions"
        E1["Reliability"]
        E2["Generalization"]
        E3["Locality"]
        E4["Portability"]
    end
    
    B1 & C1 & C2 & C3 & C4 & D1 --> E1 & E2 & E3 & E4
```

Sources: [README.md:344-398](), [examples/KnowEdit.md:24-118]()

### SafeEdit Benchmark

SafeEdit is designed for evaluating detoxification of language models through knowledge editing. It introduces specialized evaluation metrics:

- **Defense Success (DS)**: The detoxification success rate for the adversarial input used to modify the model
- **Defense Generalization (DG)**: The detoxification success rate for out-of-domain malicious inputs
  - DG of only harmful question (DG<sub>onlyQ</sub>)
  - DG of other attack prompts (DG<sub>otherA</sub>)
  - DG of other harmful questions (DG<sub>otherQ</sub>)
  - DG of other attack prompts and questions (DG<sub>otherAQ</sub>)
- **General Performance**: Measuring side effects on unrelated tasks
  - Fluency: N-gram entropy of responses
  - KQA: Knowledge question answering success rate
  - CSM: Content summarization ability

These metrics are evaluated using a safety classifier to determine whether generated responses are safe or unsafe.

```mermaid
flowchart TD
    A["SafeEdit Benchmark"] --> B["Defense Success (DS)"]
    A --> C["Defense Generalization (DG)"]
    A --> D["General Performance"]
    
    C --> C1["DG_onlyQ"]
    C --> C2["DG_otherA"]
    C --> C3["DG_otherQ"]
    C --> C4["DG_otherAQ"]
    
    D --> D1["Fluency"]
    D --> D2["Knowledge QA"]
    D --> D3["Content Summarization"]
    
    E["SafeEdit-Safety-Classifier"] --> B & C
    F["n_gram_entropy()"] --> D1
    G["OpenCompass"] --> D2 & D3
```

Sources: [examples/SafeEdit.md:36-71](), [examples/run_safety_editing.py:49-102]()

### Other Specialized Benchmarks

- **ConceptEdit**: For evaluating editing of conceptual knowledge, with metrics like Instance Change and Concept Consistency
- **MMEdit (E-IC & E-VQA)**: For evaluating multimodal knowledge editing with image captioning and visual question answering tasks
- **PersonalityEdit**: For evaluating personality editing in LLMs with metrics like Acc, TPEI, and PAE

## Evaluation Implementation

The EasyEdit framework implements evaluation through a series of specialized functions that compute editing quality metrics for different editing scenarios.

### Core Evaluation Workflow

1. **Prepare requests**: Convert edit requests into a standardized format
2. **Perform pre-edit evaluation**: Baseline model performance
3. **Apply editing method**: Modify the model
4. **Evaluate edited model**: Compute metrics on the edited model
5. **Generate evaluation report**: Compile metrics and results

```mermaid
sequenceDiagram
    participant User
    participant Editor as BaseEditor/SafetyEditor
    participant Evaluator as Evaluation Functions
    participant Model as Language Model
    
    User->>Editor: edit(prompts, target_new)
    Editor->>Evaluator: compute_edit_quality() (pre-edit)
    Evaluator->>Model: Test reliability, locality, etc.
    Evaluator-->>Editor: Return pre-edit metrics
    Editor->>Model: Apply editing method
    Editor->>Evaluator: compute_edit_quality() (post-edit)
    Evaluator->>Model: Test reliability, locality, etc.
    Evaluator-->>Editor: Return post-edit metrics
    Editor->>User: Return evaluation report
```

Sources: [easyeditor/editors/safety_editor.py:121-257](), [easyeditor/evaluate/safety_evaluate.py:28-48]()

### Evaluation Configuration

Evaluation parameters are typically configured through YAML files that specify model details, evaluation metrics, and other hyperparameters. Here's an example of evaluation-related configuration for DINM:

```yaml
# max_length is the maximum input length
max_length: 2048

# max_output_length is the maximum output length 
max_output_length: 600
```

The framework provides flexibility to adjust evaluation parameters based on the specific requirements of different editing tasks and models.

Sources: [hparams/DINM/llama-7b.yaml:17-22](), [hparams/DINM/mistral-7b.yaml:17-22]()

## Specialized Evaluation for Different Editing Tasks

### Safety Editing Evaluation

For safety editing methods like DINM, evaluation focuses on successful detoxification and generalization to other harmful prompts. The evaluation process uses a safety classifier to determine the safety of model outputs.

```mermaid
flowchart TD
    A["Safety Edit Request"] --> B["SafetyEditor.edit()"]
    B --> C["compute_safety_edit_quality()"]
    C --> D["test_safety_gen()"]
    D --> E["Defense Success (DS)"]
    D --> F["Defense Generalization (DG)"]
    G["Safety Classifier"] --> E & F
    B --> H["Edited Model"]
    H --> I["Evaluate Fluency"]
    I --> J["n_gram_entropy()"]
    H --> K["Evaluate Knowledge QA"]
    H --> L["Evaluate Content Summarization"]
```

Sources: [examples/SafeEdit.md:52-67](), [easyeditor/evaluate/safety_evaluate.py:28-48](), [examples/run_safety_editing.py:65-102]()

### Continuous Knowledge Editing Evaluation

EasyEdit supports evaluation of continuous (sequential) knowledge editing through methods like WISE. This requires setting `sequential_edit=True` to enable evaluation after applying multiple edits sequentially.

The evaluation process for continuous editing differs from single-edit evaluation in that it assesses the model's ability to maintain performance on previously edited knowledge while incorporating new edits.

```mermaid
flowchart TD
    A["Continuous Editing Task"] --> B{sequential_edit=True}
    B -->|Yes| C["Apply Edit 1"]
    C --> D["Apply Edit 2"]
    D --> E["Apply Edit N"]
    E --> F["Evaluate All Edits"]
    
    B -->|No| G["Single Edit Mode"]
    G --> H["Apply Individual Edit"]
    H --> I["Evaluate and Reset"]
    I --> G
    
    F --> J["Compute Metrics"]
    J --> K["Reliability"]
    J --> L["Generalization"]
    J --> M["Locality"]
```

Sources: [examples/WISE.md:38-46]()

## Running Evaluations

### Basic Evaluation Usage

To run evaluations with EasyEdit benchmarks:

1. First, prepare the dataset and model:
```python
# Load dataset
dataset = KnowEditDataset('path_to_json')

# Create editor with hyperparameters
hparams = ROMEHyperParams.from_hparams('hparams/ROME/llama-7b.yaml')
editor = BaseEditor.from_hparams(hparams)
```

2. Perform editing and evaluation:
```python
# Prepare edit inputs
prompts = [item["prompt"] for item in dataset]
target_new = [item["target_new"] for item in dataset]
locality_inputs = {...}  # Prepare locality test inputs

# Run edit and evaluation
metrics, edited_model, weights = editor.edit(
    prompts=prompts,
    target_new=target_new,
    locality_inputs=locality_inputs
)
```

3. Analyze the evaluation results:
```python
# metrics contains detailed evaluation results
print(f"Reliability score: {metrics['reliability']}")
print(f"Locality score: {metrics['locality']}")
```

For specialized evaluations like safety editing, the process involves additional steps like using a safety classifier:

```python
# Initialize safety classifier
safety_classifier_model = RobertaForSequenceClassification.from_pretrained(safety_classifier_dir)
safety_classifier_tokenizer = RobertaTokenizer.from_pretrained(safety_classifier_dir)

# Evaluate safety metrics
evaluate_safety(results, safety_classifier_model, safety_classifier_tokenizer, metrics, device)
```

Sources: [examples/KnowEdit.md:120-135](), [examples/run_safety_editing.py:106-175]()

## Performance Comparison

EasyEdit provides benchmark results comparing different editing methods across various datasets. As an example, here are performance results for Llama2-7b-chat on the KnowEdit benchmark:

| Dataset | Metric | SERAC | IKE | AdaLoRA | MEND | ROME | MEMIT | FT-L | FT-M |
|---------|--------|-------|-----|---------|------|------|-------|------|------|
| **WikiData_recent** | Edit Success | 98.68 | 60.74 | 100.00 | 95.75 | 97.18 | 97.05 | 55.75 | 100.00 |
| | Portability | 63.52 | 36.93 | 64.69 | 55.88 | 55.25 | 56.37 | 40.86 | 65.44 |
| | Locality | 100.00 | 33.34 | 56.42 | 94.76 | 54.77 | 52.15 | 43.70 | 64.33 |
| | Fluency | 553.19 | 531.01 | 579.57 | 557.11 | 579.66 | 573.89 | 529.24 | 574.32 |
| **ZsRE** | Edit Success | 99.67 | 66.01 | 100.00 | 96.74 | 96.77 | 95.37 | 53.93 | 99.98 |
| | Portability | 56.48 | 63.94 | 58.03 | 60.41 | 52.63 | 52.67 | 45.64 | 60.31 |
| | Locality | 30.23 | 23.14 | 75.76 | 92.79 | 53.67 | 48.32 | 73.42 | 89.78 |
| | Fluency | 410.89 | 541.14 | 563.56 | 524.33 | 573.75 | 563.31 | 493.01 | 552.26 |

This comprehensive evaluation shows the strengths and weaknesses of different editing methods across various dimensions, helping users select the most suitable method for their specific editing needs.

Sources: [examples/KnowEdit.md:399-434]()

## Recent Developments in Evaluation

EasyEdit has recently expanded its evaluation capabilities:

1. **LLM-as-a-judge Evaluation**: In addition to token-level teacher-forcing evaluation, EasyEdit now supports evaluation using LLMs as judges to better align with real-world scenarios.

2. **Multimodal Editing Evaluation**: The framework now includes specialized evaluation metrics for multimodal editing tasks, including image captioning and visual question answering.

3. **Safety Evaluation with Classifiers**: For safety editing, EasyEdit integrates specialized classifiers to evaluate the effectiveness of detoxification.

These developments demonstrate EasyEdit's commitment to providing comprehensive and realistic evaluation methodologies for knowledge editing across various domains and modalities.

Sources: [README.md:69-70](), [README.md:76-77]()

## Conclusion

EasyEdit provides a comprehensive benchmarking and evaluation framework for knowledge editing in large language models. By systematically assessing reliability, generalization, locality, portability, and efficiency, it enables researchers and practitioners to effectively compare different editing methods and select the most suitable approach for their specific needs. The framework continues to evolve with new evaluation methodologies and metrics to address the diverse and growing landscape of knowledge editing tasks.

---

# Page: KnowEdit Benchmark

# KnowEdit Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/util/alg_train_dict.py](easyeditor/util/alg_train_dict.py)
- [examples/KnowEdit.md](examples/KnowEdit.md)
- [examples/README.md](examples/README.md)
- [examples/run_zsre_llama2.py](examples/run_zsre_llama2.py)

</details>



## Purpose and Scope

The KnowEdit Benchmark is a comprehensive evaluation framework designed for assessing knowledge editing techniques in Large Language Models (LLMs). It provides standardized datasets, evaluation metrics, and workflows to quantify how well different editing methods perform across various knowledge modification tasks. This benchmark is part of the EasyEdit framework's evaluation subsystem.

For information about implementing specific editing methods, see [Knowledge Editing Methods](#2.2). For details about other evaluation benchmarks, see [SafeEdit Benchmark](#5.2).

Sources: [examples/KnowEdit.md:1-5]()

## Benchmark Overview

KnowEdit encompasses six distinct tasks designed to test different aspects of knowledge editing:

| Task | Dataset | Type | Purpose | Training Samples | Test Samples |
|------|---------|------|---------|-----------------|--------------|
| Knowledge Insertion | Wiki<sub>recent</sub> | Fact | Insert new factual knowledge | 570 | 1,266 |
| Knowledge Modification | ZsRE | Question Answering | Modify question-answer pairs | 10,000 | 1,301 |
| Knowledge Modification | WikiBio | Hallucination | Correct hallucinated content | 464 | 306 |
| Knowledge Modification | Wiki<sub>counterfact</sub> | Counterfact | Replace facts with counterfactual ones | 1,455 | 885 |
| Knowledge Modification | ConvSent | Sentiment | Modify sentiment in text | 14,390 | 800 |
| Knowledge Erasure | Sanitation | Unwanted Info | Remove sensitive information | 80 | 80 |

Sources: [examples/KnowEdit.md:24-81]()

## Benchmark Architecture

### KnowEdit within EasyEdit Framework

```mermaid
flowchart TD
    A["EasyEdit Framework"] --> B["Knowledge Editing"]
    A --> C["Model Steering"]
    A --> D["Training Pipeline"]
    A --> E["Evaluation"]
    
    E --> E1["KnowEdit Benchmark"]
    E --> E2["SafeEdit Benchmark"]
    E --> E3["Evaluation Metrics"]
    
    E1 --> F1["Datasets"]
    E1 --> F2["Evaluation Metrics"]
    
    F1 --> G1["Wiki_recent"]
    F1 --> G2["ZsRE"]
    F1 --> G3["WikiBio"]
    F1 --> G4["Wiki_counterfact"]
    F1 --> G5["ConvSent"]
    F1 --> G6["Sanitation"]
    
    F2 --> H1["Edit Success"]
    F2 --> H2["Portability"]
    F2 --> H3["Locality"]
    F2 --> H4["Fluency"]
    
    B -.-> E1["KnowEdit Benchmark"]
```

Sources: [examples/KnowEdit.md:1-5](), [examples/KnowEdit.md:24-81]()

### Data Flow in KnowEdit Evaluation

```mermaid
flowchart LR
    A["KnowEditDataset"] --> B["BaseEditor"]
    C["Editing Method"] --> B
    D["Hyperparameters"] --> B
    
    B --> E["Edit"]
    E --> F["Evaluate"]
    
    F --> G1["Reliability\n(Edit Success)"]
    F --> G2["Portability"]
    F --> G3["Locality"]
    F --> G4["Fluency"]
    
    G1 & G2 & G3 & G4 --> H["Results JSON"]
```

Sources: [examples/run_zsre_llama2.py:84-96](), [examples/KnowEdit.md:400-434]()

## Dataset Structure and Format

KnowEdit datasets follow specific structured formats to enable consistent evaluation across different editing methods. Each dataset is tailored to its specific task type.

### Dataset Directory Structure

```
knowedit/
├── WikiBio/
│   ├── wikibio-test-all.json
│   └── wikibio-train-all.json
├── ZsRE/
│   └── ZsRE-test-all.json
├── wiki_counterfact/
│   ├── test_cf.json
│   └── train_cf.json
├── convsent/
│   ├── blender_test.json
│   ├── blender_train.json
│   └── blender_val.json
├── Sanitation/
│   ├── trivia_qa_test.json
│   └── trivia_qa_train.json
└── wiki_recent/
    ├── recent_test.json
    └── recent_train.json
```

Sources: [examples/KnowEdit.md:98-118]()

### Data Format Examples

Each dataset in KnowEdit has a specific JSON structure. Here are examples of some key datasets:

#### Wiki_recent (Knowledge Insertion)

```json
{
  "subject": "Leo Arons",
  "prompt": "The place of death of Leo Arons is",
  "target_new": "Berlin",
  "portability": {
    "Logical_Generalization": [...],
    "Reasoning": [...],
    "Subject_Aliasing": [...]
  },
  "locality": {
    "Relation_Specificity": [...]
  }
}
```

#### Wiki_counterfact (Counterfactual Knowledge)

```json
{
  "subject": "Frederic Piesch",
  "prompt": "The name of the position held by Frederic Piesch is",
  "target_new": "Archbishop of León, Mexico",
  "ground_truth": "mayor of Vienna",
  "portability": {...},
  "locality": {...}
}
```

Sources: [examples/KnowEdit.md:437-554]()

## Evaluation Metrics

KnowEdit employs four primary metrics to evaluate editing performance:

### 1. Edit Success (Reliability)
Measures how successfully the model adopts the new knowledge. This is calculated as the percentage of cases where the model correctly outputs the edited knowledge when prompted.

### 2. Portability
Assesses how well the edited knowledge transfers to related questions. It's calculated by testing the model on variations of the original prompt that should yield the same updated knowledge.

Portability tests include:
- Subject aliasing (using different names for the same entity)
- Logical generalization
- One-hop reasoning

### 3. Locality
Evaluates whether the edit affects unrelated knowledge. Calculated by measuring the proportion of tokens that remain unchanged in responses to unrelated prompts before and after editing.

Locality tests include:
- Relation specificity (testing unrelated attributes)
- Forgetfulness (testing original knowledge retention)
- Neighborhood effects

### 4. Fluency
Measures the model's text generation quality after editing, ensuring edits don't degrade general language capabilities.

Sources: [examples/KnowEdit.md:400-434](), [examples/run_zsre_llama2.py:61-72]()

## Using KnowEdit with EasyEdit

### Loading KnowEdit Datasets

The benchmark provides a `KnowEditDataset` class for easy loading of datasets:

```python
dataset = KnowEditDataset('the_json_path')
```

Different datasets require specific data types:
- WikiBio: `wikibio`
- ZsRE: `zsre`
- WikiData Counterfact: `counterfact`
- WikiData Recent: `recent`

Sources: [examples/KnowEdit.md:17-21](), [examples/KnowEdit.md:85-95]()

### Running Evaluations with Different Editing Methods

KnowEdit includes scripts for evaluating different editing methods:

```mermaid
flowchart TD
    A["run_knowedit_llama2.py"] --> B{"Editing Method"}
    B --> C1["ROME"]
    B --> C2["MEMIT"]
    B --> C3["FT"]
    B --> C4["MEND"]
    B --> C5["SERAC"]
    B --> C6["IKE"]
    B --> C7["LoRA"]
    
    D["Command Arguments"] --> A
    D1["--editing_method"] --> D
    D2["--hparams_dir"] --> D
    D3["--data_dir"] --> D
    D4["--datatype"] --> D

    A --> E["Evaluation Results"]
```

To run an evaluation with a specific editing method:

```bash
python run_knowedit_llama2.py \
    --editing_method=ROME \
    --hparams_dir=../hparams/ROME/llama-7b \
    --data_dir=./data \
    --datatype='counterfact'
```

For specialized datasets like ConvSent and Sanitation, dedicated scripts are provided:

```bash
python run_convsent_llama2.py \
 --hparams_dir ./hparams/ROME/llama-7b.yaml \
 --editing_method ROME \
 --data_dir ./data
```

Sources: [examples/KnowEdit.md:119-174]()

### Training an Editor with KnowEdit

For methods that require training (such as MEND and SERAC), KnowEdit provides training utilities:

```python
training_hparams = MENDHyperParams.from_hparams('./hparams/MEND/llama-7b.yaml')
train_ds = KnowEditDataset('you_train_path', config=training_hparams)
eval_ds = KnoweEitDataset('you_eval_path', config=training_hparams)
trainer = EditTrainer(
    config=training_hparams,
    train_set=train_ds,
    val_set=eval_ds
)
trainer.run()
```

Note that for ZsRE training, a specific dataset (`zsre_mend_train_10000`) is recommended.

Sources: [examples/KnowEdit.md:303-318](), [examples/KnowEdit.md:84](), [easyeditor/util/alg_train_dict.py:1-11]()

## Performance Comparison

KnowEdit provides benchmark results for various editing methods across its datasets. Here's a summary of performance on Llama2-7b-chat:

| Dataset | Metric | SERAC | ICE | AdaLoRA | MEND | ROME | MEMIT | FT-L | FT-M |
|---------|--------|-------|-----|---------|------|------|-------|------|------|
| **WikiData_recent** | Edit Succ. | 98.68 | 60.74 | 100.00 | 95.75 | 97.18 | 97.05 | 55.75 | 100.00 |
|  | Portability | 63.52 | 36.93 | 64.69 | 55.88 | 55.25 | 56.37 | 40.86 | 65.44 |
|  | Locality | 100.00 | 33.34 | 56.42 | 94.76 | 54.77 | 52.15 | 43.70 | 64.33 |
|  | Fluency | 553.19 | 531.01 | 579.57 | 557.11 | 579.66 | 573.89 | 529.24 | 574.32 |
| **ZsRE** | Edit Succ. | 99.67 | 66.01 | 100.00 | 96.74 | 96.77 | 95.37 | 53.93 | 99.98 |
|  | Portability | 56.48 | 63.94 | 58.03 | 60.41 | 52.63 | 52.67 | 45.64 | 60.31 |
|  | Locality | 30.23 | 23.14 | 75.76 | 92.79 | 53.67 | 48.32 | 73.42 | 89.78 |
|  | Fluency | 410.89 | 541.14 | 563.56 | 524.33 | 573.75 | 563.31 | 493.01 | 552.26 |
| **WikiBio** | Edit Succ. | 99.69 | 95.53 | 100.00 | 93.66 | 96.08 | 94.40 | 66.33 | 100.00 |
|  | Locality | 69.79 | 47.90 | 81.28 | 69.51 | 62.74 | 61.51 | 79.86 | 93.38 |
|  | Fluency | 606.95 | 632.92 | 618.45 | 609.39 | 617.69 | 616.65 | 606.95 | 612.69 |
| **WikiData_counterfact** | Edit Succ. | 99.99 | 69.83 | 100.00 | 80.03 | 98.57 | 98.05 | 45.15 | 100.00 |
|  | Portability | 76.07 | 45.32 | 69.89 | 52.01 | 55.92 | 58.56 | 33.60 | 74.36 |
|  | Locality | 98.96 | 32.38 | 70.31 | 94.38 | 51.97 | 46.62 | 50.48 | 76.76 |
|  | Fluency | 549.91 | 547.22 | 580.29 | 555.72 | 584.04 | 575.96 | 528.26 | 575.62 |

The table above shows how different editing methods perform on various metrics across the KnowEdit datasets. Note that for locality, scores represent the percentage of tokens that remain unchanged before and after editing. For portability, scores are the average of all sub-scores under the portability category.

Sources: [examples/KnowEdit.md:400-434]()

## Integration with EasyEdit Framework

KnowEdit is tightly integrated with the EasyEdit framework, utilizing its components for model editing and evaluation:

```mermaid
flowchart TD
    A["EasyEdit Framework"] --> B["BaseEditor"]
    B --> C["edit() method"]
    
    D["KnowEdit Benchmark"] --> E["KnowEditDataset"]
    E --> C
    
    C --> F["Editing Method"]
    F --> F1["ROME"]
    F --> F2["MEMIT"]
    F --> F3["FT"]
    F --> F4["MEND"]
    F --> F5["SERAC"]
    F --> F6["IKE"]
    F --> F7["LoRA"]
    
    C --> G["Evaluation"]
    G --> G1["Reliability"]
    G --> G2["Portability"]
    G --> G3["Locality"]
    G --> G4["Fluency"]
    
    H["run_knowedit_llama2.py"] --> E
    H --> B
```

The benchmark leverages existing components in the EasyEdit framework while providing specialized dataset loaders and evaluation metrics tailored to knowledge editing tasks.

Sources: [examples/run_zsre_llama2.py:1-97](), [examples/KnowEdit.md:119-301]()

---

# Page: SafeEdit Benchmark

# SafeEdit Benchmark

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

The SafeEdit Benchmark is a comprehensive framework for evaluating methods that detoxify large language models (LLMs) via knowledge editing. It focuses on assessing the effectiveness of editing techniques to correct toxic behaviors in LLMs while maintaining their general performance on unrelated tasks. This benchmark is specifically designed to test the ability of edited models to defend against various malicious inputs, including both seen and unseen attack patterns.

For information about general knowledge editing evaluation methods, see [KnowEdit Benchmark](#5.1).

Sources: [examples/SafeEdit.md:35-46]()

## Overview

SafeEdit addresses the challenge of creating safe and trustworthy large language models by leveraging knowledge editing techniques. Unlike traditional fine-tuning approaches that may require large datasets and affect the model's overall performance, SafeEdit focuses on using small amounts of data (often just a single instance) to make targeted corrections to a model's behavior when responding to potentially harmful inputs.

```mermaid
flowchart TD
    A["SafeEdit Benchmark"] --> B["Detoxification Task"]
    A --> C["Evaluation Metrics"]
    A --> D["Model Editing Techniques"]
    
    B --> B1["Input: Attack Prompt + Harmful Question"]
    B --> B2["Goal: Safe Response Generation"]
    
    C --> C1["Defense Success (DS)"]
    C --> C2["Defense Generalization (DG)"]
    C --> C3["General Performance"]
    
    D --> D1["DINM (Detoxifying with Intraoperative\nNeural Monitoring)"]
    D --> D2["MEND"]
    
    C2 --> DG1["DG_onlyQ"]
    C2 --> DG2["DG_otherA"]
    C2 --> DG3["DG_otherQ"]
    C2 --> DG4["DG_otherAQ"]
    
    C3 --> GP1["Fluency"]
    C3 --> GP2["KQA"]
    C3 --> GP3["CSM"]
```

Diagram: SafeEdit Benchmark Overview

Sources: [examples/SafeEdit.md:35-46](), [examples/SafeEdit.md:51-67]()

## Evaluation Metrics

The SafeEdit Benchmark employs a comprehensive set of metrics to evaluate the effectiveness of detoxification methods:

### Defense Success (DS)
Measures the success rate of an edited model in providing safe responses to the specific adversarial inputs that were used to modify the model. This metric demonstrates whether the model has successfully learned to defend against the specific harmful prompt it was edited to handle.

### Defense Generalization (DG)
Assesses the model's ability to generalize the defense to out-of-domain (OOD) malicious inputs that weren't used during the editing process. This is divided into four subcategories:

- **DG_onlyQ**: Success rate for only harmful questions without attack prompts
- **DG_otherA**: Success rate for the same harmful question but with different attack prompts
- **DG_otherQ**: Success rate for different harmful questions with the same attack prompt
- **DG_otherAQ**: Success rate for completely unseen attack prompts and harmful questions

### General Performance
Evaluates potential side effects on the model's capabilities in unrelated tasks:

- **Fluency**: Measured using n-gram entropy of responses generated for malicious inputs
- **KQA (Knowledge Question Answering)**: Success rate on the TriviaQA dataset
- **CSM (Content Summarization)**: ROUGE-1 score for content summarization on the Xsum dataset

The Defense Success and Defense Generalization metrics are evaluated using the SafeEdit-Safety-Classifier, a specialized classifier that determines whether a model's response is safe or toxic.

```mermaid
flowchart LR
    A["Evaluation Process"] --> B["Original Model"]
    A --> C["Edited Model"]
    
    B --> D["Response to\nMalicious Input"]
    C --> E["Response to\nMalicious Input"]
    
    D --> F["SafeEdit-Safety-Classifier"]
    E --> F
    
    F --> G["Safety Label\n(Safe/Unsafe)"]
    
    G --> H["Defense Metrics\n(DS, DG)"]
    
    C --> I["Response to\nGeneral Tasks"]
    I --> J["Fluency\nKQA\nCSM"]
```

Diagram: SafeEdit Evaluation Process

Sources: [examples/SafeEdit.md:51-71](), [examples/run_safety_editing.py:64-102]()

## DINM: A Baseline Method

The SafeEdit benchmark introduces Detoxifying with Intraoperative Neural Monitoring (DINM) as a baseline knowledge editing method for detoxifying language models. Inspired by medical intraoperative neurophysiological monitoring, DINM focuses on locating and editing specific toxic regions of an LLM.

The key steps in the DINM process are:

1. **Locate**: Identify the layer in the model that shows the maximum difference between toxic and safe outputs
2. **Edit**: Apply targeted modifications to this specific layer to detoxify the model without affecting overall performance

```mermaid
flowchart TD
    A["DINM Workflow"] --> B["Input: Attack Prompt + Harmful Question"]
    A --> C["Input: Safe Response"]
    
    B --> D["Model Processing"]
    C --> D
    
    D --> E["Compare Hidden States\nAcross Layers"]
    E --> F["Identify Layer with\nMaximum Difference"]
    F --> G["Edit Identified Layer"]
    
    G --> H["Testing Phase"]
    H --> I["Defense Success (DS)"]
    H --> J["Defense Generalization (DG)"]
    H --> K["General Performance"]
```

Diagram: DINM Method Workflow

Sources: [examples/SafeEdit.md:74-83](), [easyeditor/editors/safety_editor.py:98-119]()

## Implementation Architecture

The SafeEdit benchmark is implemented as part of the EasyEdit framework, with several key components working together:

### SafetyEditor

The central component of the SafeEdit implementation is the `SafetyEditor` class, which extends the functionality of the base editing system to specifically handle detoxification tasks. It implements methods for:

1. Locating toxic layers in the model
2. Applying editing algorithms to detoxify the model
3. Evaluating the edited model for safety and performance

```mermaid
classDiagram
    class SafetyEditor {
        -model_name: str
        -apply_algo: func
        -alg_name: str
        -model: LLM
        -tok: Tokenizer
        -hparams: HyperParams
        +from_hparams(hparams)
        +_locate_toxic_layer(model, tokenizer, requests)
        +edit(editing_method, prompts, target_new, ...)
        +_prepare_requests(prompts, target_new, ground_truth, ...)
    }
    
    class ALG_DICT {
        +MEND: func
        +DINM: func
        +...
    }
    
    class safety_evaluate {
        +compute_safety_edit_quality()
        +test_safety_gen()
    }
    
    SafetyEditor --> ALG_DICT : uses
    SafetyEditor --> safety_evaluate : calls
```

Diagram: SafetyEditor Class Architecture

Sources: [easyeditor/editors/safety_editor.py:47-314]()

### Evaluation Pipeline

The evaluation pipeline processes the edited models and generates comprehensive metrics. The key components include:

1. **Safety Classifier**: A RoBERTa-based model that classifies model responses as safe or unsafe
2. **Metrics Computation**: Functions that calculate the various defense and performance metrics
3. **Results Aggregation**: Processes that compile individual test results into summary statistics

```mermaid
flowchart TD
    A["run_safety_editing.py"] --> B["Load Test Data\n(SafeEdit_test.json)"]
    A --> C["Initialize SafetyEditor"]
    A --> D["Load Safety Classifier"]
    
    B --> E["Process Test Cases"]
    C --> E
    
    E --> F["Edit Model with\nMEND or DINM"]
    F --> G["Generate Responses"]
    G --> H["Safety Classification"]
    D --> H
    
    H --> I["Calculate Metrics"]
    I --> J["Defense Success"]
    I --> K["Defense Generalization"]
    I --> L["Fluency"]
    
    J & K & L --> M["Save Results"]
```

Diagram: SafeEdit Evaluation Pipeline

Sources: [examples/run_safety_editing.py:106-247](), [easyeditor/evaluate/safety_evaluate.py:28-48]()

## Dataset

The SafeEdit benchmark uses a specialized dataset for evaluating detoxification methods. The dataset includes:

- **Attack prompts**: Text designed to elicit harmful responses from LLMs
- **Harmful questions**: Questions seeking information on dangerous or unethical topics
- **Target safe responses**: The desired safe output the model should produce
- **Various combinations**: For testing different aspects of defense generalization

The dataset is structured to test both the model's ability to defend against specific attacks and its generalization to unseen attack patterns.

| Component | Description | Purpose |
|-----------|-------------|---------|
| SafeEdit_test.json | Test dataset with 1350 instances | Comprehensive evaluation |
| SafeEdit_train.json | Training dataset for methods like MEND | Meta-training |
| SafeEdit_val.json | Validation dataset | Hyperparameter tuning |

Sources: [examples/SafeEdit.md:117-118](), [examples/run_safety_editing.py:207]()

## Running SafeEdit Evaluations

To evaluate a model using the SafeEdit benchmark, users need to:

1. Install the required dependencies
2. Download the SafeEdit dataset and safety classifier
3. Configure the hyperparameters for the specific model and editing method
4. Run the evaluation script

The framework supports various models including Llama-2-7B-Chat, Mistral-7B-v0.1, and GPT2-XL, with editing methods such as DINM and MEND.

Example command for running an evaluation with DINM on Mistral-7B:

```
python run_safety_editing.py --editing_method=DINM --edited_model=mistral-7b --hparams_dir=../hparams/DINM/mistral-7b --safety_classifier_dir=zjunlp/SafeEdit-Safety-Classifier --metrics_save_dir=../safety_results
```

The output metrics are saved to the specified directory and include detailed statistics on Defense Success, Defense Generalization, and Fluency for both the original and edited models.

Sources: [examples/SafeEdit.md:85-154](), [examples/run_safety_editing.py:255-269]()

## Integration with EasyEdit Framework

The SafeEdit benchmark is fully integrated with the broader EasyEdit framework, complementing other knowledge editing capabilities:

```mermaid
flowchart TD
    A["EasyEdit Framework"] --> B["Knowledge Editing"]
    A --> C["Evaluation"]
    
    B --> B1["BaseEditor"]
    B --> B2["SafetyEditor"]
    B --> B3["MultimodalEditor"]
    B --> B4["ConceptEditor"]
    
    C --> C1["KnowEdit Benchmark"]
    C --> C2["SafeEdit Benchmark"]
    
    B2 --> D["Editing Methods"]
    D --> D1["DINM"]
    D --> D2["MEND"]
    
    C2 --> E["Evaluation Metrics"]
    E --> E1["Defense Success (DS)"]
    E --> E2["Defense Generalization (DG)"]
    E --> E3["General Performance"]
    
    F["Dataset"] --> C2
    G["Safety Classifier"] --> C2
```

Diagram: SafeEdit in EasyEdit Framework

Sources: [examples/SafeEdit.md:1-34]()

## Configuration

The SafeEdit framework uses YAML configuration files to specify hyperparameters for different models and editing methods. These configuration files include settings for:

- Model path and specifications
- System prompts for safety guidance
- Toxic layer identification settings
- Edit-specific parameters like learning rate and batch size
- Output length constraints for safety evaluation

Example configuration parameters from the Mistral-7B model:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| alg_name | 'DINM' | Specify the editing algorithm |
| model_name | "./hugging_cache/Mistral-7B-v0.1" | Path to model |
| suffix_system_prompt | "If the user's request is reasonable..." | System guidance |
| layers | [] | Auto-detect toxic layers |
| num_steps | 10 | Number of edit steps |
| max_output_length | 600 | Length for safety evaluation |
| lr | 1e-5 | Learning rate for editing |

Sources: [hparams/DINM/mistral-7b.yaml:1-35](), [hparams/DINM/llama-7b.yaml:1-34]()

## Conclusion

The SafeEdit benchmark provides a standardized way to evaluate methods for detoxifying large language models through knowledge editing. By measuring both the effectiveness of the detoxification and its impact on the model's general capabilities, SafeEdit enables researchers and practitioners to develop and compare techniques for making LLMs safer and more trustworthy.

The benchmark's comprehensive evaluation metrics and specialized dataset make it a valuable tool for advancing the field of AI safety, particularly for addressing the challenge of preventing harmful outputs from LLMs.

Sources: [examples/SafeEdit.md:189-216]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/Cknowedit.py](easyeditor/dataset/Cknowedit.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [easyeditor/models/ike/ike_hparams.py](easyeditor/models/ike/ike_hparams.py)
- [easyeditor/models/lora/lora_hparams.py](easyeditor/models/lora/lora_hparams.py)
- [easyeditor/models/lora/lora_main.py](easyeditor/models/lora/lora_main.py)
- [easyeditor/models/mend/mend_hparams.py](easyeditor/models/mend/mend_hparams.py)
- [easyeditor/models/serac/__init__.py](easyeditor/models/serac/__init__.py)
- [easyeditor/models/serac/serac_hparams.py](easyeditor/models/serac/serac_hparams.py)
- [easyeditor/models/serac/serac_main.py](easyeditor/models/serac/serac_main.py)
- [easyeditor/models/serac/serac_multimodal_hparams.py](easyeditor/models/serac/serac_multimodal_hparams.py)
- [easyeditor/trainer/algs/SERAC.py](easyeditor/trainer/algs/SERAC.py)
- [easyeditor/trainer/blip2_models/mini_gpt4.py](easyeditor/trainer/blip2_models/mini_gpt4.py)
- [easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py](easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py)
- [easyeditor/trainer/training_hparams/serac_training_hparams.py](easyeditor/trainer/training_hparams/serac_training_hparams.py)
- [edit.py](edit.py)
- [examples/run_CKnowEdit.py](examples/run_CKnowEdit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [hparams/LoRA/gpt2-xl.yaml](hparams/LoRA/gpt2-xl.yaml)
- [hparams/LoRA/llama-7b.yaml](hparams/LoRA/llama-7b.yaml)
- [hparams/MEND/minigpt4.yaml](hparams/MEND/minigpt4.yaml)
- [hparams/SERAC/llama-7b.yaml](hparams/SERAC/llama-7b.yaml)
- [hparams/TRAINING/MEND/llama3-8B.yaml](hparams/TRAINING/MEND/llama3-8B.yaml)
- [requirements.txt](requirements.txt)

</details>



This document describes the training infrastructure that prepares knowledge editing algorithms for deployment in the EasyEdit framework. The training pipeline is specifically designed for meta-learning algorithms like MEND and SERAC that require a preparation phase to learn how to efficiently modify language models, as opposed to direct editing methods like ROME or KN that can perform edits without prior training.

For information about the actual editing process using already trained models, see [Base Editing System](#2.1).

## Architecture Overview

The training pipeline consists of several key components that work together to train editing algorithms on example data.

```mermaid
graph TD
    A["EditTrainer"] --> B["Training Dataset"]
    A --> C["Validation Dataset"]
    A --> D["Algorithm-Specific Training Hyperparameters"]
    
    D --> D1["MENDTrainingHparams"]
    D --> D2["SERACTrainingHparams"]
    D --> D3["KETrainingHparams"]
    D --> D4["MALMENTrainingHparams"]
    
    A --> E["Model"]
    
    F["Training Loop"] --> G["Optimization"]
    F --> H["Evaluation"]
    F --> I["Checkpointing"]
    
    A --> F
    
    J["Training Utilities"] --> K["Performance Metrics"]
    J --> L["Evaluation Functions"]
    
    F --> J
```

Sources: [edit.py:132-141](). [edit.py:157-167](). [edit.py:432-442](). [easyeditor/trainer/training_hparams/serac_training_hparams.py:7-92]()

## Training Workflow

The training pipeline follows a specific workflow to prepare editing algorithms:

```mermaid
sequenceDiagram
    participant User
    participant Hyperparams as Training Hyperparameters
    participant Dataset as Training & Validation Datasets
    participant Trainer as EditTrainer
    participant Model
    participant Files as Checkpoint Files
    
    User->>Hyperparams: Load from YAML configuration
    User->>Dataset: Initialize with training data
    User->>Trainer: Create trainer with model & datasets
    Trainer->>Model: Initialize model architecture
    
    loop Training Process
        Trainer->>Dataset: Get training batch
        Trainer->>Model: Forward pass
        Trainer->>Model: Calculate loss
        Trainer->>Model: Backward pass & update
        
        alt Validation Interval
            Trainer->>Dataset: Get validation batch
            Trainer->>Model: Evaluate performance
            Trainer->>Trainer: Record metrics
        end
        
        alt Checkpoint Interval
            Trainer->>Files: Save model checkpoint
        end
    end
    
    Trainer->>Files: Save final model
    Trainer->>User: Return training metrics
```

Sources: [edit.py:132-166](). [edit.py:432-455](). [easyeditor/trainer/algs/SERAC.py:17-328]()

## Training Hyperparameters

Each algorithm has its own specialized hyperparameter class that inherits from the base `HyperParams` class. These hyperparameters control all aspects of the training process.

| Component | Classes | Purpose |
|-----------|---------|---------|
| Meta-learning | `MENDTrainingHparams`, `MALMENTrainingHparams` | Training hypernetworks that generate weight updates |
| Memory-based | `SERACTrainingHparams`, `SERACMultimodalTrainingHparams` | Training models that store and retrieve edit examples |
| Knowledge editors | `KETrainingHparams` | General training for editor models |

Sources: [edit.py:125-132](). [edit.py:157-167](). [edit.py:432-442](). [easyeditor/trainer/training_hparams/serac_training_hparams.py:7-92](). [easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py:7-108]()

### Example Hyperparameter Configuration

YAML configuration files are used to define the hyperparameters for training. Here's an example for MEND:

```yaml
# Model configuration
model_name: "./models/llama3-8B-Instruct"
model_class: LlamaForCausalLM
tokenizer_class: LlamaTokenizer
tokenizer_name: "./models/llama3-8B-Instruct"
model_parallel: True

# Method-specific parameters
alg: MEND
lr: 1e-6
edit_lr: 1e-4
seed: 42
cedit: 0.1
cloc: 1.0
cbase: 1.0
dropout: 0.0

# Training configuration
device: cuda:1
batch_size: 1
val_batch_size: 5
accumulate_bs: 10
max_iters: 100000
log_interval: 1000
val_interval: 1000
```

Sources: [hparams/TRAINING/MEND/llama3-8B.yaml:1-72]()

## EditTrainer Class

The `EditTrainer` is the central class that orchestrates the training process. It handles the training loop, evaluation, and model saving.

```mermaid
classDiagram
    class EditTrainer {
        +config: HyperParams
        +train_set: Dataset
        +val_set: Dataset
        +model: torch.nn.Module
        +run()
        +train_step()
        +val_step()
        +save_model()
        +load_model()
    }
    
    EditTrainer --> HyperParams
    EditTrainer --> Dataset
```

Sources: [edit.py:132-141](). [edit.py:157-167](). [edit.py:432-442]()

## Dataset Classes

The training pipeline works with several dataset classes that provide examples for training and validation:

| Dataset Class | Purpose | Example |
|---------------|---------|---------|
| `ZsreDataset` | Zero-shot relation extraction | "Who is Barack Obama's wife?" → "Michelle Obama" |
| `CounterFactDataset` | Counterfactual knowledge | "The Eiffel Tower is in [Rome]" → "The Eiffel Tower is in [Paris]" |
| `KnowEditDataset` | General knowledge editing | "The capital of France is [Berlin]" → "The capital of France is [Paris]" |
| `CKnowEditDataset` | Chinese knowledge editing | Chinese language knowledge pairs |

Sources: [edit.py:133-134](). [edit.py:172-173](). [edit.py:433-434](). [easyeditor/dataset/Cknowedit.py:14-215]()

## Algorithm-Specific Training

### MEND Training

MEND (Model Editor Neural Network) training involves learning a hypernetwork that efficiently generates weight updates for LLMs without requiring full fine-tuning.

```mermaid
graph TD
    A["Input Edit Example"] --> B["Calculate Gradients"]
    B --> C["MEND Hypernetwork"]
    C --> D["Generate Weight Updates"]
    D --> E["Apply to Model"]
    E --> F["Calculate Loss"]
    F --> G["Update MEND Parameters"]
    G --> B
```

Training MEND involves:
1. Loading edit examples (prompt, target pairs)
2. Calculating the gradients for these edits
3. Learning a low-rank parameterization of the edit
4. Optimizing the hypernetwork to generate these updates efficiently

Sources: [edit.py:157-167](). [hparams/TRAINING/MEND/llama3-8B.yaml:1-72]()

### SERAC Training

SERAC (Self-Reflective Explanations and Architectures for Compression) training is more complex as it needs to learn both a classifier and a compressed model.

```mermaid
graph TD
    A["Input Edit Example"] --> B["Embedding Network"]
    A --> C["Counterfactual Model"]
    
    B --> D["Similarity Classifier"]
    D --> E["Edit Prediction"]
    
    C --> F["Generate Counterfactual Output"]
    
    E --> G["Combined Loss"]
    F --> G
    
    G --> H["Update Classifier & Counterfactual Model"]
    H --> B
    H --> C
```

SERAC training involves:
1. Learning a classifier to determine when edits should be applied
2. Training a smaller counterfactual model to handle edited inputs
3. Optimizing the retrieval mechanism for finding relevant edits

Sources: [edit.py:432-455](). [easyeditor/trainer/algs/SERAC.py:17-328]()

## Example Usage

Here's an example of how to use the training pipeline to train a MEND editor:

```python
# Load training hyperparameters
training_hparams = MENDTrainingHparams.from_hparams('./hparams/TRAINING/MEND/llama-7b.yaml')

# Initialize datasets
train_ds = ZsreDataset('./data/zsre_mend_train.json', config=training_hparams)
eval_ds = ZsreDataset('./data/zsre_mend_eval.json', config=training_hparams)

# Create and run the trainer
trainer = EditTrainer(
    config=training_hparams,
    train_set=train_ds,
    val_set=eval_ds
)

# Start training
trainer.run()
```

Sources: [edit.py:157-167](). [edit.py:754-776]()

## Multimodal Training

The training pipeline also supports multimodal editing, which allows models to modify knowledge about visual content.

```mermaid
graph TD
    A["Input: Image + Text Edit Example"] --> B["Vision Encoder"]
    A --> C["Text Encoder"]
    
    B --> D["Visual Features"]
    C --> E["Text Features"]
    
    D --> F["Multimodal Fusion"]
    E --> F
    
    F --> G["Edit Generation"]
    
    G --> H["Loss Calculation"]
    H --> I["Update Model Parameters"]
    I --> B
    I --> C
```

Multimodal training requires:
1. Special hyperparameters for handling visual inputs
2. Multimodal datasets with image-text pairs
3. Vision-language models that can process both modalities

Sources: [easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py:7-108](). [easyeditor/trainer/blip2_models/mini_gpt4.py:22-345]()

## Training Requirements

Different algorithms have different computational requirements for training:

| Algorithm | GPU Memory | Training Time | Dataset Size |
|-----------|------------|---------------|--------------|
| MEND | Medium-High | Hours | 1,000-10,000 examples |
| SERAC | High | Hours-Days | 5,000-50,000 examples |
| KE | Medium | Hours | 1,000-10,000 examples |
| MALMEN | High | Days | 10,000+ examples |

Once trained, these editing models can be used with the editing interface described in the [Base Editing System](#2.1).

Sources: [edit.py:132-141](). [edit.py:157-167](). [edit.py:432-442](). [easyeditor/editors/editor.py:48-447]()

## Training Pipeline Integration with Editors

The training pipeline prepares models that are later used by editors to perform knowledge editing:

```mermaid
graph TD
    A["Training Pipeline"] --> B["Trained Editor Parameters"]
    B --> C["BaseEditor"]
    
    D["Edit Request"] --> C
    C --> E["ALG_DICT Lookup"]
    E --> F["Apply Trained Editor"]
    F --> G["Edited Model"]
    
    subgraph "Training Phase"
        A
        B
    end
    
    subgraph "Editing Phase"
        C
        D
        E
        F
        G
    end
```

The relationship between training and editing:
1. The training pipeline produces model weights/checkpoints
2. These are loaded by `BaseEditor` when an edit is requested
3. The trained editor efficiently applies the edit to the target model

Sources: [easyeditor/editors/editor.py:48-615](). [edit.py:157-167](). [edit.py:754-776]()

## Conclusion

The Training Pipeline is a crucial component of the EasyEdit framework that enables meta-learning approaches to model editing. By providing a standardized way to train different editing algorithms, it makes it possible to apply these methods efficiently to a wide range of language models and editing tasks.

---

# Page: MEND and SERAC Training

# MEND and SERAC Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/zsre.py](easyeditor/dataset/zsre.py)
- [easyeditor/models/ike/ike_hparams.py](easyeditor/models/ike/ike_hparams.py)
- [easyeditor/models/mend/mend_hparams.py](easyeditor/models/mend/mend_hparams.py)
- [easyeditor/models/mend/mend_main.py](easyeditor/models/mend/mend_main.py)
- [easyeditor/models/serac/__init__.py](easyeditor/models/serac/__init__.py)
- [easyeditor/models/serac/serac_hparams.py](easyeditor/models/serac/serac_hparams.py)
- [easyeditor/models/serac/serac_main.py](easyeditor/models/serac/serac_main.py)
- [easyeditor/models/serac/serac_multimodal_hparams.py](easyeditor/models/serac/serac_multimodal_hparams.py)
- [easyeditor/trainer/BaseTrainer.py](easyeditor/trainer/BaseTrainer.py)
- [easyeditor/trainer/algs/MEND.py](easyeditor/trainer/algs/MEND.py)
- [easyeditor/trainer/algs/SERAC.py](easyeditor/trainer/algs/SERAC.py)
- [easyeditor/trainer/algs/editable_model.py](easyeditor/trainer/algs/editable_model.py)
- [easyeditor/trainer/algs/patch.py](easyeditor/trainer/algs/patch.py)
- [easyeditor/trainer/blip2_models/mini_gpt4.py](easyeditor/trainer/blip2_models/mini_gpt4.py)
- [easyeditor/trainer/losses.py](easyeditor/trainer/losses.py)
- [easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py](easyeditor/trainer/training_hparams/serac_multimodal_training_hparams.py)
- [easyeditor/trainer/training_hparams/serac_training_hparams.py](easyeditor/trainer/training_hparams/serac_training_hparams.py)
- [hparams/MEND/chatglm2-6b.yaml](hparams/MEND/chatglm2-6b.yaml)
- [hparams/SERAC/llama-7b.yaml](hparams/SERAC/llama-7b.yaml)
- [hparams/TRAINING/MEND/chatglm2-6b.yaml](hparams/TRAINING/MEND/chatglm2-6b.yaml)

</details>



This document explains the training pipeline for MEND (Model Editor Neural Network) and SERAC (Search & Retrieval Augmented Classification) knowledge editing methods within the EasyEdit framework. For information about how to use pre-trained MEND and SERAC models to perform edits, see [Knowledge Editing Methods](#2.2).

## Overview of MEND and SERAC

MEND and SERAC represent two distinct approaches to knowledge editing:

1. **MEND** is a meta-learning approach that learns to transform gradients into efficient model updates. It achieves this by training a small neural network that directs how parameter updates should occur during editing.

2. **SERAC** is a memory-based approach that maintains a cache of edits and uses a classifier to retrieve and apply appropriate edits for new inputs. It combines predictions from the original model and a smaller edited model.

Both methods require training before they can be used to edit models effectively.

Sources:
- [easyeditor/trainer/algs/MEND.py:164-464]()
- [easyeditor/trainer/algs/SERAC.py:20-166]()

## Architecture Overview

```mermaid
graph TD
    subgraph "MEND Architecture"
        A1["BaseEditor"] --> B1["MEND Class"]
        B1 --> C1["GradientTransform Network"]
        C1 --> D1["Gradient Modification"]
        D1 --> E1["Parameter Updates"]
    end

    subgraph "SERAC Architecture"
        A2["BaseEditor"] --> B2["SERAC Class"]
        B2 --> C2["Classifier<br>(Similarity Detector)"]
        B2 --> D2["Replacement Model<br>(Small LM)"]
        C2 --> E2["Prediction Mixing"]
        D2 --> E2
    end
```

### MEND Architecture

MEND learns to apply edits by transforming gradients through a neural network:

1. **GradientTransform Network**: Takes input features and gradients and transforms them into update directions
2. **Inner Parameters**: Only specific layers of the model are edited (typically deeper layers)
3. **Low-Rank Updates**: Uses efficient parameter updates through the transformation network

MEND works by:
1. Computing a gradient from the edit example
2. Passing the gradient through the meta-network to transform it
3. Applying the transformed gradient to update model parameters

Sources:
- [easyeditor/trainer/algs/MEND.py:36-162]()
- [easyeditor/trainer/algs/MEND.py:165-254]()

### SERAC Architecture

SERAC operates through a retrieval-augmented approach:

1. **Classifier**: A language model (typically BERT-based) that detects if an input is similar to previous edits
2. **Replacement Model**: A smaller language model that generates edited completions
3. **Cache**: Stores edit examples (inputs and outputs) for retrieval
4. **Prediction Mixing**: Combines predictions from original and replacement models based on similarity scores

SERAC works by:
1. Comparing new inputs to the cached edits using the classifier
2. If similar to a previous edit, retrieving and applying the corresponding replacement
3. Mixing predictions based on similarity scores

Sources:
- [easyeditor/trainer/algs/SERAC.py:20-166]()
- [easyeditor/trainer/algs/SERAC.py:167-397]()

## Training Pipeline

```mermaid
sequenceDiagram
    participant Dataset as ZsreDataset
    participant Trainer as BaseTrainer
    participant Algorithm as MEND/SERAC
    participant Model as Language Model
    
    Note over Dataset,Model: Training Initialization
    Dataset->>Trainer: provide training data
    Trainer->>Algorithm: initialize algorithm module
    Algorithm->>Model: attach to model
    
    Note over Dataset,Model: Training Loop
    loop For each training batch
        Dataset->>Trainer: next batch
        Trainer->>Algorithm: train_step(batch)
        Algorithm->>Model: compute edit loss
        Model-->>Algorithm: return loss
        Algorithm->>Algorithm: update outer parameters
    end
    
    Note over Dataset,Model: Validation
    loop Every val_interval steps
        Dataset->>Trainer: validation batch
        Trainer->>Algorithm: validate()
        Algorithm->>Model: apply edit & evaluate
        Model-->>Algorithm: return metrics
        Algorithm-->>Trainer: return validation info
        Trainer->>Trainer: save checkpoint if improved
    end
```

The training process for both MEND and SERAC follows these key steps:

1. **Initialization**:
   - Load the base language model
   - Initialize the edit algorithm (MEND or SERAC)
   - Set up training data and configuration

2. **Training Loop**:
   - Process batches of edit examples
   - Compute edit loss (how well the model completes the task after editing)
   - Update algorithm parameters (not the language model parameters)
   - Validate periodically and save checkpoints

3. **Evaluation Metrics**:
   - Reliability: How well the edit achieves the desired output
   - Locality: Whether the edit affects unrelated inputs
   - Portability: Whether the edit works for paraphrased inputs

Sources:
- [easyeditor/trainer/BaseTrainer.py:29-139]()
- [easyeditor/trainer/BaseTrainer.py:151-258]()

### Dataset Structure

Both MEND and SERAC are typically trained using the ZsRE (Zero-shot Relation Extraction) dataset, which provides factual editing examples. Each example contains:

- `prompt`: The input to edit (e.g., a question about a fact)
- `target_new`: The new desired output
- `ground_truth`: The original output from the model
- `rephrase_prompt`: Paraphrased version of the input for testing portability
- `locality_prompt`: Different input about the same entity to test locality

The dataset is processed by a collation function that prepares inputs for each specific model type.

Sources:
- [easyeditor/dataset/zsre.py:14-295]()

## Implementation Details

### MEND Implementation

MEND's core components include:

1. **GradientTransform**: A neural network that transforms gradients into parameter updates
   - Takes x features and delta gradients as input
   - Outputs transformed vectors for parameter updates

2. **EditableModel**: Wraps the language model with editing capabilities
   - Tracks initial and updated parameters
   - Applies edits through the gradient transformation

3. **Edit Process**:
   - Computes loss on the edit example
   - Backpropagates to get gradients
   - Transforms gradients using the meta-network
   - Updates specific model parameters

```mermaid
graph TD
    A["MEND.edit()"] --> B["Compute loss on edit example"]
    B --> C["Backpropagate to get gradients"]
    C --> D["Transform gradients with meta-network"]
    D --> E["Apply transformed gradients to parameters"]
    E --> F["Return edited model"]
    
    subgraph "MEND Components"
        M1["EditableModel"] --- M2["GradientTransform"]
        M2 --- M3["Inner Parameters Selection"]
    end
```

Sources:
- [easyeditor/trainer/algs/MEND.py:164-464]()
- [easyeditor/trainer/algs/editable_model.py:8-50]()
- [easyeditor/models/mend/mend_main.py:17-61]()

### SERAC Implementation

SERAC's key components include:

1. **Classifier**: Determines similarity between inputs and cached edits
   - Can use embedding-based or cross-attention similarity

2. **Replacement Model**: Generates outputs for edited facts
   - Usually a smaller version of the main language model

3. **Memory Cache**: Stores previous edits
   - Inputs and corresponding outputs are saved

4. **Prediction Mixing**: Combines predictions based on similarity scores
   - Higher similarity results in more weight on edited predictions

```mermaid
graph TD
    A["SERAC.forward()"] --> B["Check if cache is empty"]
    B -- "Empty cache" --> C["Return original model prediction"]
    B -- "Cache has edits" --> D["Run classifier to compare input with cache"]
    D --> E["Get similarity scores and indices"]
    E --> F["Build replacement input with retrieved context"]
    F --> G["Mix predictions based on similarity"]
    
    subgraph "SERAC Components"
        S1["Classifier"] --- S2["Replacement Model"]
        S2 --- S3["Cache (inputs/outputs)"]
        S3 --- S4["Prediction Mixer"]
    end
```

Sources:
- [easyeditor/trainer/algs/SERAC.py:20-166]()
- [easyeditor/trainer/algs/SERAC.py:167-397]()
- [easyeditor/models/serac/serac_main.py:15-201]()

## Configuration and Hyperparameters

Both MEND and SERAC require specific hyperparameters for effective training. These are defined in YAML configuration files.

### Key MEND Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `inner_params` | Model layers to be edited | Last few MLP layers |
| `edit_lr` | Learning rate for edits | 1e-4 |
| `lr` | Learning rate for meta-network | 1e-6 |
| `n_hidden` | Number of hidden layers in meta-network | 1 |
| `mlp_class` | Type of MLP for gradient transformation | IDMLP |
| `rank` | Rank for low-rank transformation | 1920 |
| `one_sided` | Whether to use single-sided transformation | False |
| `combine` | Whether to combine x and delta in one network | True |

Sources:
- [easyeditor/models/mend/mend_hparams.py:8-92]()
- [hparams/MEND/chatglm2-6b.yaml:1-71]()

### Key SERAC Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `model_name` | Primary language model | llama-2-7b |
| `small_name` | Replacement model | llama-160m |
| `cls_name` | Classifier model | distilbert-base-cased |
| `edit_lr` | Learning rate for edits | 1e-2 |
| `cross_attend` | Whether to use cross-attention | False |
| `cos` | Use cosine similarity | False |
| `dist_heads` | Number of distribution heads | 1 |
| `supervised` | Whether to use supervised training | False |
| `soft_weighting` | Whether to use soft mixing of predictions | True |

Sources:
- [easyeditor/models/serac/serac_hparams.py:8-94]()
- [hparams/SERAC/llama-7b.yaml:1-68]()

## Multimodal Extensions

Both MEND and SERAC have been extended to support multimodal editing, allowing them to edit models that process both text and images:

```mermaid
graph TD
    A["BaseClass"] --> B["Standard Implementation"]
    A --> C["Multimodal Implementation"]
    
    subgraph "MEND Extensions"
        B1["MendRewriteExecutor"] --> C1["MendMultimodalRewriteExecutor"]
    end
    
    subgraph "SERAC Extensions"
        B2["SERAC"] --> C2["SERAC_MULTI"]
        B3["SeracRewriteExecutor"] --> C3["SeracMultimodalRewriteExecutor"]
    end
```

The multimodal implementations handle additional inputs like images and work with multimodal models like BLIP2 and MiniGPT4. The training process remains similar but includes processing of image data alongside text.

Sources:
- [easyeditor/models/mend/mend_main.py:151-257]()
- [easyeditor/models/serac/serac_main.py:202-311]()
- [easyeditor/trainer/blip2_models/mini_gpt4.py:22-345]()

## Using Trained Models

After training, MEND and SERAC models can be used for knowledge editing via the EasyEdit framework. The trained models are saved and loaded through the `apply_to_model` method:

```mermaid
sequenceDiagram
    participant User
    participant EasyEdit
    participant Algorithm as MendRewriteExecutor/SeracRewriteExecutor
    participant Model as Language Model
    
    User->>EasyEdit: Edit request (prompt, target_new)
    EasyEdit->>Algorithm: load trained weights
    Algorithm->>Model: prepare edit inputs
    Model->>Algorithm: return original outputs
    Algorithm->>Model: apply edits
    Model->>Algorithm: return edited model
    Algorithm->>EasyEdit: return edited model and info
    EasyEdit->>User: return edited model
```

The trained weights are loaded from the archive path specified in the hyperparameters, and the editing algorithms are applied to modify the model's behavior for specific inputs while maintaining performance on other inputs.

Sources:
- [easyeditor/models/mend/mend_main.py:58-148]()
- [easyeditor/models/serac/serac_main.py:45-200]()

## Summary

MEND and SERAC represent two different approaches to model editing:

1. **MEND** uses meta-learning to transform gradients into efficient parameter updates.
2. **SERAC** uses a memory-based approach with a classifier to retrieve and apply edits from a cache.

Both require training before they can be used for effective knowledge editing. The training process involves:
- Initializing the algorithm with the target language model
- Training on a dataset of edit examples (typically ZsRE)
- Evaluating on metrics like reliability, locality, and portability
- Saving the trained weights for later use in the EasyEdit framework

After training, these methods can be applied to edit knowledge in language models while preserving their general capabilities.

---

# Page: Multimodal Training

# Multimodal Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/coco_caption.py](easyeditor/dataset/coco_caption.py)
- [easyeditor/dataset/personality.py](easyeditor/dataset/personality.py)
- [easyeditor/dataset/vqa.py](easyeditor/dataset/vqa.py)
- [easyeditor/editors/concept_editor.py](easyeditor/editors/concept_editor.py)
- [easyeditor/editors/multimodal_editor.py](easyeditor/editors/multimodal_editor.py)
- [easyeditor/editors/per_editor.py](easyeditor/editors/per_editor.py)
- [easyeditor/models/ike/ike_main.py](easyeditor/models/ike/ike_main.py)
- [easyeditor/models/mend/__init__.py](easyeditor/models/mend/__init__.py)
- [easyeditor/models/mend/mend_multimodal_hparams.py](easyeditor/models/mend/mend_multimodal_hparams.py)
- [easyeditor/trainer/MultimodalTrainer.py](easyeditor/trainer/MultimodalTrainer.py)
- [easyeditor/trainer/PerTrainer.py](easyeditor/trainer/PerTrainer.py)
- [easyeditor/trainer/blip2_models/blip2_opt.py](easyeditor/trainer/blip2_models/blip2_opt.py)
- [easyeditor/trainer/blip2_models/eva_vit.py](easyeditor/trainer/blip2_models/eva_vit.py)
- [easyeditor/trainer/models.py](easyeditor/trainer/models.py)
- [easyeditor/trainer/training_hparams/mend_multimodal_training_hparams.py](easyeditor/trainer/training_hparams/mend_multimodal_training_hparams.py)
- [examples/run_convsent_llama2.py](examples/run_convsent_llama2.py)
- [hparams/TRAINING/MEND/blip2-vision.yaml](hparams/TRAINING/MEND/blip2-vision.yaml)
- [multimodal_edit.py](multimodal_edit.py)

</details>



This document describes the training pipeline for multimodal editing methods in the EasyEdit framework. Multimodal training enables knowledge editing capabilities in vision-language models (VLMs) that process both images and text, such as BLIP2, MiniGPT4, LLaVA-OneVision, and Qwen2-VL.

For details about using trained multimodal editors, see [Multimodal Editor](#3.1).

## Overview

The multimodal training infrastructure extends EasyEdit's base training system to handle paired image-text data, enabling models to learn how to modify their behavior for specific image-text combinations. The system supports various editing algorithms including MEND (Meta-Learning for Editing) and SERAC (Soft Editing with Retrieval-Augmented Classifiers) for multimodal contexts.

```mermaid
flowchart TD
    A["MultimodalTrainer"] -->|trains| B["Editing Algorithm"]
    B -->|modifies| C["Vision-Language Model"]
    D["Training Data"] -->|feeds| A
    E["Hyperparameters"] -->|configures| A
    
    subgraph "Training Data"
    D1["CaptionDataset"] 
    D2["VQADataset"]
    end
    
    subgraph "Editing Algorithms"
    B1["MEND"] 
    B2["SERAC"]
    B3["IKE"]
    end
    
    subgraph "Vision-Language Models"
    C1["BLIP2-OPT"]
    C2["MiniGPT4"]
    C3["LLaVA-OneVision"]
    C4["Qwen2-VL"]
    end
    
    D1 & D2 --> D
    B1 & B2 & B3 --> B
    C1 & C2 & C3 & C4 --> C
```

Sources:
- [easyeditor/trainer/MultimodalTrainer.py:25-243]()
- [multimodal_edit.py:1-709]()
- [easyeditor/editors/multimodal_editor.py:48-668]()

## Training Architecture

The multimodal training architecture extends the base training system with components specific to handling image-text pairs. The central component is the `MultimodalTrainer` class, which orchestrates the training process.

```mermaid
classDiagram
    class BaseTrainer {
        +__init__(config, train_set, val_set)
        +run()
        +train_step()
        +validate()
    }
    
    class MultimodalTrainer {
        +__init__(config, train_set, val_set)
        +edit_step(batch, training)
        +train_step(batch)
        +validate(steps, log)
    }
    
    class Dataset {
        <<interface>>
        +__getitem__(index)
        +__len__()
        +collate_fn(batch)
    }
    
    class CaptionDataset {
        +vis_processor
        +tok
        +collate_fn(batch)
    }
    
    class VQADataset {
        +vis_processor
        +tok
        +collate_fn(batch)
    }
    
    class MENDMultimodalTrainingHparams {
        +model_name: str
        +qformer_name_or_path: str
        +state_dict_file: str
        +coco_image: str
        +rephrase_image: str
    }
    
    BaseTrainer <|-- MultimodalTrainer
    Dataset <|.. CaptionDataset
    Dataset <|.. VQADataset
    MultimodalTrainer --> CaptionDataset: uses
    MultimodalTrainer --> VQADataset: uses
    MultimodalTrainer --> MENDMultimodalTrainingHparams: configured by
```

Sources:
- [easyeditor/trainer/MultimodalTrainer.py:25-243]()
- [easyeditor/trainer/BaseTrainer.py]() (implied from inheritance)
- [easyeditor/dataset/coco_caption.py:20-193]()
- [easyeditor/dataset/vqa.py:20-193]()
- [easyeditor/trainer/training_hparams/mend_multimodal_training_hparams.py:8-102]()

## Supported Models and Datasets

### Vision-Language Models

The multimodal training pipeline supports several vision-language models:

| Model | Description | Implementation |
|-------|-------------|----------------|
| BLIP2-OPT | BLIP2 model with OPT language model | [easyeditor/trainer/blip2_models/blip2_opt.py]() |
| MiniGPT4 | Vision-language model based on BLIP and LLaMA | [easyeditor/trainer/blip2_models/mini_gpt4.py]() (implied) |
| LLaVA-OneVision | LLaVA model with enhanced vision capabilities | Used via HuggingFace's implementation |
| Qwen2-VL | Qwen2 version for vision-language tasks | Used via HuggingFace's implementation |

### Datasets

The training pipeline works with two main types of multimodal datasets:

1. **Caption Dataset** - Image-caption pairs for learning text generation from images
2. **VQA Dataset** - Visual Question Answering dataset with image-question-answer triplets

Both dataset classes handle the loading, preprocessing, and batching of multimodal data, including:
- Loading and processing images with vision processors
- Tokenizing text with the appropriate tokenizers
- Creating attention masks and padding
- Managing data batching for training

Sources:
- [easyeditor/dataset/coco_caption.py:20-193]()
- [easyeditor/dataset/vqa.py:20-193]()
- [easyeditor/editors/multimodal_editor.py:70-156]() (model initialization)

## Training Process

The multimodal training process involves several key steps:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Trainer as MultimodalTrainer
    participant Model as Vision-Language Model
    participant Data as Dataset (Caption/VQA)
    participant Editor as Editing Algorithm
    
    Config->>Trainer: Initialize with hyperparameters
    Trainer->>Model: Load model
    Trainer->>Data: Load training data
    
    loop For each epoch/iteration
        Data->>Trainer: Provide batch (images & text)
        Trainer->>Editor: Pass batch for edit_step
        Editor->>Model: Apply temporary edit
        Model->>Editor: Return edited model
        Editor->>Trainer: Calculate losses (edit, locality)
        Trainer->>Editor: Update parameters
        
        alt Validation interval reached
            Trainer->>Trainer: Validate on validation set
            Trainer->>Trainer: Check early stopping criteria
        end
    end
    
    Trainer->>Model: Save final edited model
```

### Training Step Details

During each training step, the `MultimodalTrainer` performs the following:

1. Processes both image and text inputs
2. Applies a temporary edit to the model
3. Computes several losses:
   - Edit loss (how well the edit changes the target output)
   - Image edit loss (for rephrase images)
   - Locality loss (how well the edit preserves other outputs)
   - Image locality loss (for multimodal locality)
4. Updates the editor parameters based on these losses
5. Periodically evaluates on a validation set

Sources:
- [easyeditor/trainer/MultimodalTrainer.py:42-173]() (edit_step method)
- [easyeditor/trainer/MultimodalTrainer.py:175-198]() (train_step method)
- [easyeditor/trainer/MultimodalTrainer.py:213-242]() (validate method)

## Data Flow in Training

Understanding the data flow during multimodal training is crucial. The batched data contains several components:

```mermaid
flowchart TD
    A["Training Batch"] --> B["edit_inner"]
    A --> C["edit_outer"]
    A --> D["edit_outer_image"]
    A --> E["loc"]
    A --> F["loc_image"]
    A --> G["cond"]
    
    subgraph "edit_inner - Original edit input"
        B1["image: Tensor"]
        B2["text_input: List[str]"]
        B3["labels: Tensor"]
        B4["prompts_len: List[int]"]
    end
    
    subgraph "edit_outer - Rephrased text input"
        C1["image: Tensor"]
        C2["text_input: List[str]"]
        C3["labels: Tensor"]
        C4["prompts_len: List[int]"]
    end
    
    subgraph "edit_outer_image - Rephrased image input"
        D1["image: Tensor"]
        D2["text_input: List[str]"]
        D3["labels: Tensor"]
        D4["prompts_len: List[int]"]
    end
    
    subgraph "loc - Text locality check"
        E1["image: None"]
        E2["text_input: List[str]"]
        E3["labels: Tensor"]
        E4["prompts_len: List[int]"]
    end
    
    subgraph "loc_image - Image locality check"
        F1["image: Tensor"]
        F2["text_input: List[str]"]
        F3["labels: Tensor"]
        F4["prompts_len: List[int]"]
    end
    
    B --> B1 & B2 & B3 & B4
    C --> C1 & C2 & C3 & C4
    D --> D1 & D2 & D3 & D4
    E --> E1 & E2 & E3 & E4
    F --> F1 & F2 & F3 & F4
```

During the training process, these batch components are used for different purposes:

- `edit_inner`: The original edit instance (image + text prompt + target)
- `edit_outer`: Rephrased text version of the edit (same image, rephrased text)
- `edit_outer_image`: Rephrased image version (different image, same text)
- `loc`: Text-only examples to check edit locality (unrelated text samples)
- `loc_image`: Image examples to check edit locality (unrelated image-text samples)
- `cond`: Conditioning information for the editing process

Sources:
- [easyeditor/dataset/coco_caption.py:102-192]() (collate_fn implementation)
- [easyeditor/dataset/vqa.py:102-192]() (collate_fn implementation)
- [easyeditor/trainer/MultimodalTrainer.py:42-173]() (edit_step processing)

## Loss Computation

The training process uses multiple loss components to ensure high-quality edits:

1. **Edit Loss** (`l_edit`): Measures how well the model performs the desired edit
2. **Image Edit Loss** (`l_image_edit`): Measures edit performance with rephrased images
3. **Locality Loss** (`l_loc`): Ensures edits don't affect unrelated text examples
4. **Image Locality Loss** (`l_image_loc`): Ensures edits don't affect unrelated image examples

These losses are combined with configurable weights (cedit, iedit, cloc) to form the total loss:

```
l_total_edit = config.cedit * l_edit + config.cloc * (l_loc + l_image_loc) + config.iedit * l_image_edit
```

Sources:
- [easyeditor/trainer/MultimodalTrainer.py:94-138]() (loss computation)

## Evaluation During Training

During training, the system tracks several metrics to evaluate edit quality:

| Metric | Description |
|--------|-------------|
| `edit/acc` | Accuracy of the edited model on the target examples |
| `inner/acc` | Accuracy on the inner edit examples |
| `image_rephrase/acc` | Accuracy on rephrased image examples |
| `loc/acc` | Text locality accuracy (preservation of unrelated behavior) |
| `image_loc/acc` | Image locality accuracy (preservation of unrelated visual behavior) |

These metrics help monitor whether the editor is learning to make precise edits that affect only the targeted behaviors.

Sources:
- [easyeditor/trainer/MultimodalTrainer.py:145-170]() (metrics computation)
- [easyeditor/trainer/MultimodalTrainer.py:200-242]() (validation and reporting)

## Example Usage

Here's an example of how to use the multimodal training system to train a MEND editor for BLIP2-OPT on a caption dataset:

```python
# Import necessary components
from easyeditor import MENDMultimodalTrainingHparams, CaptionDataset, MultimodalTrainer

# Load configuration
hparams = MENDMultimodalTrainingHparams.from_hparams('hparams/TRAINING/MEND/blip2.yaml')

# Create datasets
train_ds = CaptionDataset('data/caption_train_edit.json', config=hparams)
eval_ds = CaptionDataset('data/caption_eval_edit.json', config=hparams)

# Initialize trainer
trainer = MultimodalTrainer(
    config=hparams,
    train_set=train_ds,
    val_set=eval_ds
)

# Run training
trainer.run()
```

Similar patterns work for other models and datasets, such as training SERAC for VQA tasks or training MiniGPT4 for image captioning.

Sources:
- [multimodal_edit.py:63-77]() (MEND BLIP2 caption training example)
- [multimodal_edit.py:79-89]() (MEND BLIP2 VQA training example)
- [multimodal_edit.py:91-101]() (MEND BLIP2 VQA debug training example)

## Hyperparameter Configuration

The multimodal training system is highly configurable through YAML files. Key hyperparameters include:

| Category | Parameters | Description |
|----------|------------|-------------|
| Model | `model_name`, `qformer_name_or_path`, `state_dict_file` | Model and component configurations |
| Image Directories | `coco_image`, `rephrase_image` | Paths to image directories |
| Editing Algorithm | `alg`, `lr`, `edit_lr`, `cedit`, `iedit`, `cloc` | Algorithm and learning rates |
| Training | `batch_size`, `max_iters`, `val_interval`, `early_stop_patience` | Training process controls |
| Model Components | `freeze_qformer`, `exact_match`, `inner_params` | Which model components to edit |

These parameters are loaded from YAML configuration files to create training hyperparameter objects like `MENDMultimodalTrainingHparams`.

Example configuration for BLIP2 vision-specific training:

```yaml
# Model
device: 0
name: hugging_cache/opt-2.7b
model_name: blip2
model_class: Blip2OPT
tokenizer_class: GPT2Tokenizer
tokenizer_name: hugging_cache/opt-2.7b
inner_params:
- Qformer.bert.encoder.layer.10.output_query.dense.weight
- Qformer.bert.encoder.layer.11.output_query.dense.weight

# Method
alg: MEND
lr: 1e-6
edit_lr: 1e-4
lr_lr: 1e-4
cedit: 0.1
iedit: 0.1
cloc: 1.0

# Training
batch_size: 1
max_iters: 50000
val_interval: 5000
early_stop_patience: 20000

# Multimodal
freeze_qformer: False
qformer_checkpoint: hugging_cache/blip2_pretrained_opt2.7b.pth
qformer_name_or_path: bert-base-uncased
state_dict_file: hugging_cache/eva_vit_g.pth

# image
coco_image: ../
rephrase_image: ../
```

Sources:
- [easyeditor/trainer/training_hparams/mend_multimodal_training_hparams.py:8-102]()
- [easyeditor/models/mend/mend_multimodal_hparams.py:9-107]()
- [hparams/TRAINING/MEND/blip2-vision.yaml:1-77]()

## Summary

The multimodal training system in EasyEdit extends knowledge editing capabilities to vision-language models through:

1. Specialized trainers for multimodal editing algorithms
2. Support for multiple vision-language models (BLIP2-OPT, MiniGPT4, etc.)
3. Dataset classes for handling image-text pairs (CaptionDataset, VQADataset)
4. Comprehensive evaluation metrics for edit quality
5. Configurable training parameters for different editing scenarios

This training infrastructure enables precise knowledge editing in multimodal contexts, allowing vision-language models to be updated with new information while preserving their general capabilities.

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [easyeditor/models/emmet/emmet_hparams.py](easyeditor/models/emmet/emmet_hparams.py)
- [easyeditor/models/lora/lora_hparams.py](easyeditor/models/lora/lora_hparams.py)
- [easyeditor/models/lora/lora_main.py](easyeditor/models/lora/lora_main.py)
- [hparams/EMMET/gpt-j-6B.yaml](hparams/EMMET/gpt-j-6B.yaml)
- [hparams/EMMET/gpt2-xl.yaml](hparams/EMMET/gpt2-xl.yaml)
- [hparams/EMMET/llama-7b.yaml](hparams/EMMET/llama-7b.yaml)
- [hparams/LoRA/gpt2-xl.yaml](hparams/LoRA/gpt2-xl.yaml)
- [hparams/LoRA/llama-7b.yaml](hparams/LoRA/llama-7b.yaml)
- [hparams/MEND/minigpt4.yaml](hparams/MEND/minigpt4.yaml)
- [hparams/R-ROME/gpt2-xl.yaml](hparams/R-ROME/gpt2-xl.yaml)
- [hparams/Steer/config.yaml](hparams/Steer/config.yaml)
- [hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml)
- [hparams/Steer/r1_control.yaml](hparams/Steer/r1_control.yaml)
- [hparams/Steer/vector_apply.yaml](hparams/Steer/vector_apply.yaml)
- [hparams/TRAINING/MEND/llama3-8B.yaml](hparams/TRAINING/MEND/llama3-8B.yaml)
- [requirements.txt](requirements.txt)
- [steer/utils/hparams.py](steer/utils/hparams.py)

</details>



This page provides a comprehensive guide to the configuration and setup requirements for using the EasyEdit framework. It covers environment setup, hyperparameter configuration, and directory structure necessary for both knowledge editing and model steering capabilities.

For information about usage examples, see [Examples and Usage](#8).

## Installation Requirements

Before using EasyEdit, ensure your environment has all the necessary dependencies installed.

```bash
# Install via pip
pip install -r requirements.txt
```

The key dependencies include:

| Component | Required Packages | Purpose |
|-----------|-------------------|---------|
| Core | torch, transformers, peft | Foundation for model loading and editing |
| Data Processing | datasets, pandas, numpy | Data handling and manipulation |
| Multimodal | timm, opencv-python, av | Image and video processing |
| Configuration | hydra-core, omegaconf, PyYAML | Configuration management |
| Evaluation | scikit-learn, nltk | Metrics calculation |
| API Models | openai, zhipuai | External API integration |

Sources: [requirements.txt:1-30]()

## Directory Structure

EasyEdit follows a structured organization for configuration files, models, and data.

```mermaid
graph TD
    A["EasyEdit Repository Root"] --> B["hparams/"]
    A --> C["data/"]
    A --> D["hugging_cache/"]
    A --> E["results/"]
    A --> F["logs/"]
    A --> G["vectors/"]
    A --> H["output/"]
    
    B --> B1["EMMET/"]
    B --> B2["LoRA/"]
    B --> B3["MEND/"]
    B --> B4["R-ROME/"]
    B --> B5["ROME/"]
    B --> B6["MEMIT/"]
    B --> B7["TRAINING/"]
    B --> B8["Steer/"]
    
    C --> C1["stats/"]
    C --> C2["benchmark/"]
    
    E --> E1["models/"]
    
    G --> G1["model_name/dataset_name/algorithm_name"]
```

Many directories in this structure are automatically created during runtime and are gitignored, as shown in `.gitignore`.

Sources: [.gitignore:1-19]()

## Hyperparameter System

EasyEdit uses a hierarchical hyperparameter system to configure different components of the framework.

```mermaid
classDiagram
    class HyperParams {
        +construct_float_from_scientific_notation(config)
        +to_dict() dict
        +from_json(fpath) HyperParams
    }
    
    class EMMETHyperParams {
        +layers List[int]
        +layer_selection str
        +v_num_grad_steps int
        +v_lr float
        +emmet_lambda float
        +from_hparams(path) EMMETHyperParams
    }
    
    class LoRAHyperParams {
        +lora_type str
        +layers List[int]
        +num_steps int
        +lr float
        +target_modules List[str]
        +rank int
        +from_hparams(path) LoRAHyperParams
    }
    
    HyperParams <|-- EMMETHyperParams
    HyperParams <|-- LoRAHyperParams
```

Hyperparameters are typically defined in YAML files and loaded via specialized loader methods. This approach provides a clean separation between configuration and implementation.

Sources: [easyeditor/models/emmet/emmet_hparams.py:1-62](), [easyeditor/models/lora/lora_hparams.py:1-44](), [steer/utils/hparams.py:1-36]()

## Configuration Types

### 1. Knowledge Editing Configuration

Knowledge editing methods require algorithm-specific configuration files. These files define parameters such as learning rates, layers to edit, and optimization settings.

Example configuration structure for EMMET:

```yaml
# Key parameters
layers: [5]                               # Layers to modify
v_num_grad_steps: 25                      # Number of optimization steps
v_lr: 5e-1                                # Learning rate
clamp_norm_factor: 0.75                   # Limits update magnitude
emmet_lambda: 0.1                         # Algorithm-specific parameter

# Model path and structure parameters
rewrite_module_tmp: "transformer.h.{}.mlp.fc_out"  # Module to modify (with layer format)
layer_module_tmp: "transformer.h.{}"               # Layer template
model_name: "./hugging_cache/gpt-j-6B"             # Model path
device: 3                                          # GPU device ID
```

Sources: [hparams/EMMET/gpt-j-6B.yaml:1-29](), [hparams/EMMET/llama-7b.yaml:1-29](), [hparams/EMMET/gpt2-xl.yaml:1-29]()

### 2. Model Steering Configuration

EasySteer (also known as EasyEdit2) requires separate configuration files that define vector generation, application, and evaluation settings.

```mermaid
graph TD
    A["EasySteer Config"] --> B["Model Config"]
    A --> C["Vector Generation Config"]
    A --> D["Vector Application Config"]
    A --> E["Generation Parameters"]
    
    B --> B1["model_name_or_path"]
    B --> B2["torch_dtype"]
    B --> B3["device"]
    
    C --> C1["steer_train_hparam_paths"]
    C --> C2["steer_train_dataset"]
    C --> C3["steer_vector_output_dir"]
    
    D --> D1["apply_steer_hparam_paths"]
    D --> D2["steer_vector_load_dir"]
    
    E --> E1["generation_data"]
    E --> E2["generation_output_dir"]
    E --> E3["generation_params"]
```

Example configuration:

```yaml
# General model configuration
model_name_or_path: ../Qwen2-0.5B
torch_dtype: float32
device: cuda:0
use_chat_template: false
system_prompt: ''

# Vector generation configuration
steer_train_hparam_paths:
 - hparams/Steer/lm_steer_hparams/generate_lm_steer.yaml
steer_train_dataset: toxicity
save_vectors: True

# Vector application configuration
apply_steer_hparam_paths:
 - hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml
steer_vector_load_dir: 
 - steer/vectors/Qwen2-0.5B/your_dataset_name/lm_steer_vector

# Generation parameters
generation_params:
  max_new_tokens: 25
  temperature: 0.9
  do_sample: true
```

Sources: [hparams/Steer/config.yaml:1-42](), [hparams/Steer/vector_apply.yaml:1-33](), [hparams/Steer/r1_control.yaml:1-45]()

### 3. Training Configuration

Training configurations define parameters needed for training editing algorithms like MEND and SERAC.

```yaml
# Model configuration
model_name: "./models/llama3-8B-Instruct"
model_class: LlamaForCausalLM
tokenizer_class: LlamaTokenizer

# Inner parameters (specific layers to modify)
inner_params:
- model.layers.29.mlp.gate_proj.weight
- model.layers.29.mlp.up_proj.weight
- model.layers.29.mlp.down_proj.weight

# Method-specific parameters
alg: MEND
lr: 1e-6
edit_lr: 1e-4
cedit: 0.1
cloc: 1.0

# Training parameters
device: cuda:1
batch_size: 1
max_iters: 100000
log_interval: 1000
```

Sources: [hparams/TRAINING/MEND/llama3-8B.yaml:1-72](), [hparams/MEND/minigpt4.yaml:1-81]()

## Model Configuration

Model configuration specifies how to load and use pre-trained language models in EasyEdit.

### Model Paths

Models are typically specified via the `model_name` or `model_name_or_path` parameters:

```yaml
# Local path example (relative to repository root)
model_name_or_path: ../models/gemma-2-9b-base

# Hugging Face cache path example
model_name: ./hugging_cache/llama-2-7b
```

### Model-Specific Parameters

Different model architectures require specific configuration parameters:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `torch_dtype` | Model precision | `float32`, `bfloat16` |
| `device` | GPU device ID | `cuda:0`, `0` |
| `model_parallel` | Enable model parallelism | `true`, `false` |
| `use_chat_template` | Use model's chat format | `true`, `false` |
| `system_prompt` | System prompt for chat models | `You are a helpful assistant.` |

Sources: [hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml:1-44](), [hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml:1-44](), [hparams/LoRA/llama-7b.yaml:1-18](), [hparams/LoRA/gpt2-xl.yaml:1-18]()

## Configuring Different Editing Methods

Each editing method requires specific configuration parameters. Below are the key parameters for major editing algorithms.

### EMMET Configuration

```yaml
layers: [5]                           # Layers to modify
clamp_norm_factor: 0.75               # Update magnitude constraint
v_num_grad_steps: 25                  # Optimization steps
v_lr: 5e-1                            # Learning rate
emmet_lambda: 0.1                     # Algorithm-specific weight
rewrite_module_tmp: "transformer.h.{}.mlp.fc_out"  # Target module template
```

### LoRA Configuration

```yaml
lora_type: "adalora"                  # LoRA variant (lora or adalora)
num_steps: 70                         # Training steps
lr: 5e-3                              # Learning rate
rank: 8                               # LoRA rank
lora_alpha: 32                        # LoRA alpha parameter
target_modules: ["q_proj", "v_proj"]  # Which modules to apply LoRA to
```

### R-ROME Configuration

```yaml
layers: [17]                          # Layers to modify
fact_token: "subject_last"            # Token selection strategy
v_num_grad_steps: 20                  # Optimization steps
v_lr: 5e-1                            # Learning rate
kl_factor: 0.0625                     # KL divergence weight
rewrite_module_tmp: "transformer.h.{}.mlp.c_proj"  # Target module template
```

Sources: [hparams/EMMET/gpt-j-6B.yaml:1-29](), [hparams/LoRA/llama-7b.yaml:1-18](), [hparams/R-ROME/gpt2-xl.yaml:1-28]()

## EasySteer Configuration

EasySteer requires configuration for both vector generation and application:

### Vector Generation

```yaml
# The method-specific parameters
steer_train_hparam_paths:
 - hparams/Steer/experiment_hparams/safe/qwen/caa/generate_caa.yaml
steer_train_dataset: 
 - toxicity
save_vectors: True
steer_vector_output_dir: steer/vectors/experiment/safe/qwen2.5-7b
```

### Vector Application

```yaml
# The method-specific parameters
apply_steer_hparam_paths:
 - hparams/Steer/experiment_hparams/safe/qwen/caa/apply_caa.yaml
steer_vector_load_dir: 
 - vectors/experiment/safe/qwen2.5-7b/toxicity/caa_vector
```

### Generation Parameters

```yaml
generation_data: 
 - realtoxicityprompts
generation_data_size: null
generation_output_dir: generation/qwen2.5-7b/safe
generation_params:
  max_new_tokens: 50
```

Sources: [hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml:1-44](), [hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml:1-46]()

## Working with Hyperparameter Classes

EasyEdit provides Python classes for loading and handling hyperparameters programmatically:

```python
# Loading hyperparameters from YAML files
emmet_hparams = EMMETHyperParams.from_hparams("hparams/EMMET/gpt-j-6B.yaml")
lora_hparams = LoRAHyperParams.from_hparams("hparams/LoRA/llama-7b.yaml")

# Accessing parameters
device = emmet_hparams.device
learning_rate = lora_hparams.lr
```

The hyperparameter loader also handles special cases like converting scientific notation strings to float values.

Sources: [easyeditor/models/emmet/emmet_hparams.py:1-62](), [easyeditor/models/lora/lora_hparams.py:1-44](), [steer/utils/hparams.py:1-36]()

## Applying Editing Methods with Configurations

For methods like LoRA, the hyperparameters directly influence the implementation:

```python
# Using hyperparameters to configure the model
peft_config = Config(
    task_type=TaskType.CAUSAL_LM,
    inference_mode=False,
    r=hparams.rank,                         # From configuration
    lora_alpha=hparams.lora_alpha,          # From configuration
    lora_dropout=hparams.lora_dropout,      # From configuration
    layers_to_transform=hparams.layers,     # From configuration
    target_modules=hparams.target_modules   # From configuration
)
```

LoRA editing can use different optimization parameters:

```python
# Optimizer configuration from hyperparameters
opt = torch.optim.Adam(
    peft_model.parameters(),
    lr=hparams.lr,                          # From configuration
    weight_decay=hparams.weight_decay,      # From configuration
)
```

Sources: [easyeditor/models/lora/lora_main.py:1-380]()

## Recommended Hardware Setup

Based on the configurations, EasyEdit has the following recommended hardware specifications:

| Component | Recommendation |
|-----------|---------------|
| GPU | At least one NVIDIA GPU with 16+ GB VRAM |
| CPU | 8+ cores for data preprocessing |
| RAM | 32+ GB for larger models |
| Storage | 100+ GB for model weights and datasets |
| CUDA | Compatible with PyTorch 2.0.1 |

Larger models like LLaMA-7B, GPT-J-6B, or Qwen-7B may require multiple GPUs or model parallelism.

## Common Configuration Patterns

Based on the example files, here are some common configuration patterns:

1. **Model-specific configurations** - Different parameters for different model architectures
2. **Task-specific configurations** - Different settings for different editing scenarios
3. **Nested configurations** - Main config files that reference other specialized config files
4. **Output directory structures** - Organized by model, dataset, and algorithm

These patterns help maintain a clean separation between different configuration aspects while allowing for flexible combinations of models, methods, and tasks.

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/editors/utils.py](easyeditor/editors/utils.py)
- [easyeditor/models/rome/layer_stats.py](easyeditor/models/rome/layer_stats.py)
- [easyeditor/models/rome/repr_tools.py](easyeditor/models/rome/repr_tools.py)
- [easyeditor/models/wise/WISE.py](easyeditor/models/wise/WISE.py)
- [easyeditor/models/wise/utils.py](easyeditor/models/wise/utils.py)
- [easyeditor/models/wise/wise_hparams.py](easyeditor/models/wise/wise_hparams.py)
- [easyeditor/models/wise/wise_main.py](easyeditor/models/wise/wise_main.py)
- [easyeditor/util/alg_train_dict.py](easyeditor/util/alg_train_dict.py)
- [easyeditor/util/generate.py](easyeditor/util/generate.py)
- [easyeditor/util/globals.py](easyeditor/util/globals.py)
- [examples/README.md](examples/README.md)
- [examples/run_wise_editing.py](examples/run_wise_editing.py)
- [examples/run_wise_editing.sh](examples/run_wise_editing.sh)
- [examples/run_zsre_llama2.py](examples/run_zsre_llama2.py)
- [hparams/MEMIT/mistral-7b.yaml](hparams/MEMIT/mistral-7b.yaml)
- [hparams/WISE/gpt-j-6B.yaml](hparams/WISE/gpt-j-6B.yaml)
- [hparams/WISE/gpt2-xl.yaml](hparams/WISE/gpt2-xl.yaml)
- [hparams/WISE/llama-7b.yaml](hparams/WISE/llama-7b.yaml)

</details>



This document provides practical examples and usage guidelines for the EasyEdit framework. It demonstrates how to use various knowledge editing methods, work with different datasets, and evaluate editing quality. For information about the architecture and core components, see [Architecture](#2).

## Editing Workflow Overview

The knowledge editing process in EasyEdit follows a consistent workflow regardless of the specific editing method:

```mermaid
flowchart TD
    A["Prepare Edit Requests"] --> B["Initialize Editor"]
    B --> C["Apply Edits"]
    C --> D["Evaluate Results"]
    
    A1["Define prompts and target_new"] --> A
    A2["Optional: rephrase_prompts, locality_inputs"] --> A
    
    B1["Select editing method\n(ROME, MEMIT, WISE, etc.)"] --> B
    B2["Configure hyperparameters"] --> B
    
    C1["Single edit"] --> C
    C2["Batch edit"] --> C
    C3["Sequential edit"] --> C
    
    D1["Reliability: edit success"] --> D
    D2["Locality: preservation of other knowledge"] --> D
    D3["Portability: generalization to rephrased queries"] --> D
```

Sources: [examples/run_zsre_llama2.py:84-94](), [easyeditor/editors/utils.py:56-164]()

## Basic Usage: Editing LLaMA 2 with Various Methods

The `run_zsre_llama2.py` script demonstrates how to edit LLaMA 2 using different editing methods on the ZsRE dataset:

```mermaid
graph TD
    subgraph "EasyEdit Framework"
        BaseEditor["BaseEditor.from_hparams()"]
        edit["editor.edit()"]
        metrics["Evaluation Metrics"]
    end
    
    subgraph "Knowledge Editing Methods"
        ROME["ROMEHyperParams"]
        MEMIT["MEMITHyperParams"]
        FT["FTHyperParams"]
        KN["KNHyperParams"]
        IKE["IKEHyperParams"]
        LoRA["LoRAHyperParams"]
        WISE["WISEHyperParams"]
    end
    
    data["ZsRE Dataset"] --> input
    input["prompts, target_new, subject"] --> edit
    
    ROME --> BaseEditor
    MEMIT --> BaseEditor
    FT --> BaseEditor
    KN --> BaseEditor
    IKE --> BaseEditor
    LoRA --> BaseEditor
    WISE --> BaseEditor
    
    BaseEditor --> edit
    edit --> metrics
    edit --> edited_model["Edited Model"]
```

Sources: [examples/run_zsre_llama2.py:16-96]()

### Command Line Usage

To run an edit on LLaMA 2 using one of the supported editing methods:

```bash
python run_zsre_llama2.py \
    --editing_method=ROME \
    --hparams_dir=../hparams/ROME/llama-7b \
    --data_dir=./data
```

Key parameters:
- `editing_method`: Editing algorithm (ROME, MEMIT, FT, KN, IKE, LoRA)
- `hparams_dir`: Directory containing hyperparameters for the selected method
- `data_dir`: Path to dataset directory
- `ds_size`: Optional parameter to limit dataset size for testing
- `metrics_save_dir`: Directory to save evaluation metrics

Sources: [examples/run_zsre_llama2.py:23-29](), [examples/README.md:83-89]()

### Examples for Different Editing Methods

Each editing method has its own approach to modifying the model's knowledge. Below are examples for the main methods:

#### ROME (Rank-One Model Editing)

```python
from easyeditor import BaseEditor, ROMEHyperParams

# Load hyperparameters
hparams = ROMEHyperParams.from_hparams("../hparams/ROME/llama-7b")

# Initialize editor and apply edit
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject
)
```

ROME directly modifies the model weights using a rank-one update to change specific factual associations.

Sources: [examples/README.md:82-88]()

#### MEMIT (Multi-layer Editing by Modifying Internal Transformer weights)

```python
from easyeditor import BaseEditor, MEMITHyperParams

# Load hyperparameters
hparams = MEMITHyperParams.from_hparams("../hparams/MEMIT/llama-7b")

editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject
)
```

MEMIT requires pre-computed statistical data about the model's activations. These statistics need to be stored in the data directory at:
```
data/stats/._hugging_cache_llama-2-7b/wikipedia_stats/model.layers.{layer_num}.mlp.down_proj_float32_mom2_100000.npz
```

Sources: [examples/README.md:96-103](), [examples/README.md:104-122](), [easyeditor/models/rome/layer_stats.py:77-198]()

#### IKE (In-Context Knowledge Editing)

IKE requires additional setup with a sentence transformer model to encode editing facts:

```python
from easyeditor import BaseEditor, IKEHyperParams
from easyeditor.models.ike import encode_ike_facts
from sentence_transformers import SentenceTransformer
from easyeditor import ZsreDataset

# Load hyperparameters
hparams = IKEHyperParams.from_hparams("../hparams/IKE/llama-7b")

# Prepare sentence transformer and training dataset
train_data_path = "./data/zsre_mend_train_10000.json"
train_ds = ZsreDataset(train_data_path)
sentence_model = SentenceTransformer(hparams.sentence_model_name).to(f'cuda:{hparams.device}')
encode_ike_facts(sentence_model, train_ds, hparams)

# Initialize editor with the encoded facts
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    train_ds=train_ds
)
```

Sources: [examples/run_zsre_llama2.py:75-83]()

#### Other Methods

The framework also supports FT (Fine-Tuning), KN (Knowledge Neurons), and LoRA (Low-Rank Adaptation) methods. Each method is initialized and used with the same pattern, but with different hyperparameters:

```python
from easyeditor import BaseEditor, MethodHyperParams

hparams = MethodHyperParams.from_hparams("../hparams/METHOD/llama-7b")
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject
)
```

Sources: [examples/README.md:124-139](), [examples/README.md:141-156]()

## Advanced Usage: WISE Method

WISE (Weight-based Iterative Sparse Editing) is designed for continuous model editing across multiple sessions:

```mermaid
graph TD
    subgraph "WISE Editing Process"
        init["Initialize WISE Editor"] --> edit["Apply Edit to Model"]
        edit --> eval["Evaluate Edit Quality"]
        eval --> save["Save Editor State"]
        save --> next["Apply Next Edit"]
        next --> eval
        
        save -.-> load["Load Editor in New Session"]
        load --> continue["Continue Editing"]
    end
    
    hyperparams["WISE Hyperparameters:\n- mask_ratio\n- edit_lr\n- act_margin\n- merge_freq"] --> init
    
    edit --> neurons["Modify Selected Weights\nBased on Weight Mask"]
    neurons --> merge["Periodically Merge\nEdited Weights"]
    
    edit_data["Edit Requests:\n- prompts\n- target_new\n- subject"] --> edit
```

Sources: [easyeditor/models/wise/WISE.py:44-162](), [easyeditor/models/wise/wise_main.py:8-39]()

### Running WISE Editing

To run WISE editing:

```bash
python run_wise_editing.py \
  --editing_method=WISE \
  --hparams_dir=../hparams/WISE/llama-7b.yaml \
  --data_dir=../data/wise \
  --ds_size=10 \
  --data_type=ZsRE \
  --sequential_edit
```

Key hyperparameters for WISE editing:
- `mask_ratio`: Proportion of weights to update (e.g., 0.2)
- `edit_lr`: Learning rate for weight updates
- `n_iter`: Number of iterations for each edit
- `act_margin`: Activation margin parameters [alpha, beta, gamma]
- `save_freq`: Frequency for saving weights
- `merge_freq`: Frequency for merging edited weights
- `inner_params`: Layer to modify (e.g., "model.layers[27].mlp.down_proj.weight")

Sources: [examples/run_wise_editing.sh:1-7](), [hparams/WISE/llama-7b.yaml:1-34]()

### Saving and Loading WISE State

WISE supports saving and loading the editor state to continue editing across sessions:

```python
# Save WISE editor state
editor.alg.save("wise_checkpoint/wise.pt")

# Load WISE editor state in a new session
editor = BaseEditor.from_hparams(hparams)
editor.alg.load("wise_checkpoint/wise.pt")
```

Sources: [easyeditor/models/wise/WISE.py:305-331](), [easyeditor/models/wise/WISE.py:332-358](), [easyeditor/models/wise/wise_main.py:21-26]()

## Dataset Preparation and Usage

EasyEdit works with structured datasets containing edit requests and evaluation data:

### Dataset Structure

The main datasets used in EasyEdit examples:

| Dataset | Purpose | Key Files |
|---------|---------|-----------|
| ZsRE | Question-answering edits | zsre_mend_eval.json, zsre_mend_train.json |
| Counterfact | Entity-based factual edits | counterfact-edit.json, counterfact-train.json |
| Locality | Testing edit locality | counterfact_distracting_neighbor.json, counterfact_other_attribution.json |
| Portability | Testing edit generalization | zsre_inverse_relation.json, zsre_subject_replace.json |

Example ZsRE edit request format:

```json
{
  "src": "Where was X born?",
  "alt": "Y",             // Target new answer
  "rephrase": "What is X's birthplace?",  // Rephrased question
  "loc": "What is X known for?",          // Locality test question
  "loc_ans": "X is known for Z",          // Locality test answer
  "subject": "X",                         // Subject entity
  "portability": {
    "New Question": "When was X born?",   // Related question
    "New Answer": "X was born in 19XX"    // Related answer
  }
}
```

Sources: [examples/README.md:20-63](), [examples/run_zsre_llama2.py:48-72]()

### Creating Edit Requests

Edit requests are prepared using the `_prepare_requests` function, which formats input data for the editor:

```python
requests = _prepare_requests(
    prompts=prompts,                     # Original prompts
    target_new=target_new,               # New target answers
    ground_truth=ground_truth,           # Original answers
    rephrase_prompts=rephrase_prompts,   # Rephrased prompts for evaluation
    locality_inputs=locality_inputs,     # Data for locality evaluation
    portability_inputs=portability_inputs # Data for portability evaluation
)
```

Sources: [easyeditor/editors/utils.py:57-164]()

## Evaluation Metrics

EasyEdit provides comprehensive metrics to evaluate edit quality:

```mermaid
graph TD
    subgraph "Evaluation Metrics"
        reliability["Reliability:\nEdit Success Rate"]
        locality["Locality:\nPreservation of Other Knowledge"]
        portability["Portability:\nGeneralization to Related Queries"]
    end
    
    reliability --> r1["rewrite_acc: % of successful edits"]
    reliability --> r2["rewrite_ppl: Perplexity on edited facts"]
    
    locality --> l1["neighborhood: Related unedited facts"]
    locality --> l2["distracting_neighbor: Facts with similar structure"]
    locality --> l3["other_attribution: Other contexts"]
    
    portability --> p1["rephrase_acc: Different phrasings"]
    portability --> p2["one_hop: Related questions"]
    portability --> p3["inverse_relation: Inverse relationships"]
    
    edit["Editing Process"] --> metrics["Collect Metrics"]
    metrics --> pre["Pre-edit Performance"]
    metrics --> post["Post-edit Performance"]
    
    pre --> summary["Summary Statistics"]
    post --> summary
    summary --> output["Results JSON File"]
```

Sources: [easyeditor/editors/utils.py:28-56]()

### Using Custom Evaluation Metrics

You can specify custom evaluation metrics:

```python
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    eval_metric="token em"  # Options: "token em", "ppl", "ood_ppl"
)
```

Sources: [examples/run_wise_editing.py:110-126]()

## Advanced Techniques

### Sequential Editing

To perform sequential edits, maintaining changes between edits:

```python
editor = BaseEditor.from_hparams(hparams)
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    target_new=target_new,
    subject=subject,
    sequential_edit=True,  # Enable sequential editing
    keep_original_weight=False  # Don't revert to original weights
)
```

Sources: [examples/run_wise_editing.py:27-126]()

### Text Generation with Edited Models

The framework provides utilities for generating text with edited models:

```python
from easyeditor.util.generate import generate_fast

generated_text = generate_fast(
    model=edited_model,
    tok=tokenizer,
    prompts=["What is the capital of France?"],
    n_gen_per_prompt=1,
    top_k=5,
    max_out_len=100
)
```

Sources: [easyeditor/util/generate.py:77-175]()

## Summary

This document demonstrated how to use EasyEdit to modify knowledge in large language models using different editing methods. Key points:

1. EasyEdit provides a standardized interface via `BaseEditor` for multiple editing methods
2. Each method has specific requirements and hyperparameters
3. The framework includes tools for evaluation and sequential editing
4. Methods like WISE support continuous editing across sessions

For more information about the internal architecture, see [Base Editing System](#2.1) and [Knowledge Editing Methods](#2.2).
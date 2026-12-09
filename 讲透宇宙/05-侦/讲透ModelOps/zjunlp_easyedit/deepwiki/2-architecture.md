<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/easyedit · page 2 Architecture · fetched 2026-11-28 -->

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


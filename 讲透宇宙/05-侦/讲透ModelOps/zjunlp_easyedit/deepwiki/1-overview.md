<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/easyedit · page 1 Overview · fetched 2026-11-28 -->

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


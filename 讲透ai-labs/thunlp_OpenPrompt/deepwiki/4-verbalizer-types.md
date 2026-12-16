<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 4 Verbalizer Types · fetched 2026-11-19 -->

# Verbalizer Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/classification_proto_verbalizer.yaml](experiments/classification_proto_verbalizer.yaml)
- [experiments/classification_soft_verbalizer.yaml](experiments/classification_soft_verbalizer.yaml)
- [openprompt/prompts/generation_verbalizer.py](openprompt/prompts/generation_verbalizer.py)
- [openprompt/prompts/prototypical_verbalizer.py](openprompt/prompts/prototypical_verbalizer.py)
- [openprompt/prompts/soft_verbalizer.py](openprompt/prompts/soft_verbalizer.py)
- [openprompt/protoverb_trainer.py](openprompt/protoverb_trainer.py)
- [scripts/Typing/FewNERD/manual_template.txt](scripts/Typing/FewNERD/manual_template.txt)

</details>



## Purpose and Scope

This document details the different types of verbalizers available in the OpenPrompt framework. Verbalizers are components that map language model outputs (logits or hidden states) to class labels, playing a critical role in prompt-based learning for classification tasks. For information about templates, see [Template Types](#3).

## Overview of Verbalizers

Verbalizers bridge the gap between a language model's raw outputs and human-interpretable class labels. Each verbalizer type offers different capabilities for various scenarios, from manual mapping to learnable representations.

```mermaid
graph TD
    subgraph "Verbalizer Hierarchy"
        Verbalizer["Verbalizer (Base Class)"] --> GenerationVerbalizer["GenerationVerbalizer"]
        Verbalizer --> SoftVerbalizer["SoftVerbalizer"]
        Verbalizer --> ProtoVerbalizer["ProtoVerbalizer"]
        Verbalizer --> ManualVerbalizer["ManualVerbalizer"]
        Verbalizer --> One2oneVerbalizer["One2oneVerbalizer"]
        Verbalizer --> AutomaticVerbalizer["AutomaticVerbalizer"]
    end

    subgraph "System Integration"
        PromptModel["PromptModel"] --> |"uses"| Verbalizer
        PromptForClassification["PromptForClassification"] --> |"requires"| Verbalizer
        ModelOutputs["Model Outputs"] --> |"processed by"| Verbalizer
        Verbalizer --> |"produces"| ClassLabels["Class Labels"]
    end
```

Sources: [openprompt/prompts/generation_verbalizer.py:18-19](), [openprompt/prompts/soft_verbalizer.py:21-22](), [openprompt/prompts/prototypical_verbalizer.py:21-22]()

## Verbalizer Processing Flow

All verbalizers follow a similar processing flow, though with different implementation details:

```mermaid
flowchart LR
    subgraph "Input"
        ModelOutputs["Model Outputs (Logits/Hidden States)"]
    end

    subgraph "Verbalizer Processing"
        ModelOutputs --> GatherOutputs["gather_outputs()"]
        GatherOutputs --> ProcessOutputs["process_outputs()"]
        ProcessOutputs --> ProcessLogits["process_logits()"]
        
        subgraph "Logits Processing Pipeline"
            ProcessLogits --> Project["project() - Map to label words"]
            Project --> Normalize["normalize() - Optional"]
            Normalize --> Calibrate["calibrate() - Optional"]
            Calibrate --> Aggregate["aggregate() - Combine multi-token"]
        end
    end

    subgraph "Output"
        Aggregate --> ClassLogits["Class Logits"]
    end
```

Sources: [openprompt/prompts/prototypical_verbalizer.py:164-200](), [openprompt/prompts/soft_verbalizer.py:171-189]()

## Generation Verbalizer

### Purpose

The Generation Verbalizer is designed for tasks where the predicted label is better represented by a piece of text rather than a fixed class name. It's particularly useful for:

- Generation tasks following the "All NLP Tasks Are Generation Tasks" paradigm
- Tasks like coreference resolution where the target is a text span
- COPA and WSC tasks in the SuperGlue benchmark

### Implementation

The Generation Verbalizer fills template masks with label words that can be:
- Simple text strings
- Text extracted from input example metadata
- Combinations of text and metadata using rule syntax

```mermaid
flowchart LR
    subgraph "Generation Verbalizer Process"
        InputExample["InputExample"] --> |"wrap_one_example()"| ParseLabelWords["Parse Label Words"]
        ParseLabelWords --> |"rule-based parsing"| FillTgtText["Fill tgt_text Field"]
        FillTgtText --> |"generation model"| OutputText["Generated Text"]
    end
```

### Example Usage

For a task where we want to predict answers and explanations:

```python
# Input example with metadata
input_example = InputExample(
    text_a = "Can fish run?", 
    meta={"answer":"no", "explanation": "The fish have no legs"}, 
    label=0
)

# Template with two masks
template = "{'placeholder':'text_a'} answer: {'mask'} explanation: {'mask'}"

# Verbalizer configuration
label_words = {
    0: ["no", "{'meta':'explanation'}"], 
    1: ["yes", "{'meta':'explanation'}"]
}
```

Sources: [openprompt/prompts/generation_verbalizer.py:18-193]()

## Soft Verbalizer

### Purpose

The Soft Verbalizer implements the approach from the WARP paper, providing learnable label word representations. It's suitable for:

- Cases where manual label words may not be optimal
- Scenarios with sufficient training data to learn good representations
- Classification tasks with complex semantic mappings

### Implementation

The Soft Verbalizer:
1. Copies the language model's head to initialize label word representations
2. Creates a learnable linear projection from hidden states to class logits
3. Allows these representations to be optimized during training

```mermaid
flowchart TD
    subgraph "Soft Verbalizer Architecture"
        HiddenStates["Hidden States"] --> |"copy of model head"| SoftHead["SoftVerbalizer Head"]
        ModelHead["Original Model Head"] --> |"copy weights"| SoftHead
        LabelWords["Label Words"] --> |"initialize"| SoftHead
        SoftHead --> ClassLogits["Class Logits"]
    end
```

### Parameter Groups

The Soft Verbalizer organizes parameters into two groups:
1. `group_parameters_1`: Parameters of the head except the last layer (optimized with the PLM)
2. `group_parameters_2`: Parameters of the last layer (label word representations)

These groups allow for differential optimization strategies during training.

Sources: [openprompt/prompts/soft_verbalizer.py:21-191]()

## Prototypical Verbalizer

### Purpose

The Prototypical Verbalizer (ProtoVerb) is designed for few-shot learning scenarios, implementing the approach from "Prototypical Verbalizer for Prompt-based Few-shot Tuning". It's particularly effective for:

- Few-shot classification tasks
- Scenarios with limited examples per class
- Tasks that benefit from prototype-based representation learning

### Implementation

The Prototypical Verbalizer:
1. Maintains prototype embeddings for each class
2. Projects model outputs into the prototype space
3. Computes similarity between outputs and prototypes
4. Can ensemble with manual verbalizer predictions

```mermaid
flowchart TD
    subgraph "Prototypical Verbalizer Components"
        Hidden["Hidden States"] --> |"head projection"| ProjectedHidden["Projected Representation"]
        ProjectedHidden --> |"similarity calculation"| ProtoLogits["Prototype Logits"]
        
        subgraph "Optional Ensemble"
            LogitsFromPLM["Logits from PLM"] --> |"process_logits()"| ManualLogits["Manual Verbalizer Logits"]
            ProtoLogits --> |"ensemble_logits()"| EnsembledLogits["Ensembled Logits"]
            ManualLogits --> |"ensemble_logits()"| EnsembledLogits
        end
    end
```

### Training Process

The Prototypical Verbalizer can be trained in three modes (configured via `train_verblizer` parameter):
- `pre`: Train before main model training
- `alternate`: Train alternately with main model
- `post`: Train after main model training (default)

The training uses a contrastive learning approach with:
- Instance-prototype contrastive loss
- Instance-instance contrastive loss

### Configuration Options

```yaml
proto_verbalizer:
  lr: 0.01             # Learning rate for prototype training
  mid_dim: 64          # Dimension of prototype embeddings
  epochs: 30           # Training epochs for prototypes
  multi_verb: multi    # Whether to ensemble with manual verbalizer ("multi") or use only proto ("proto")
```

Sources: [openprompt/prompts/prototypical_verbalizer.py:21-346](), [openprompt/protoverb_trainer.py:33-164]()

## Choosing a Verbalizer

The table below summarizes the key characteristics of each verbalizer type to help choose the appropriate one for your task:

| Verbalizer Type | Best For | Learning Setting | Key Advantage | Configuration Example |
|-----------------|----------|------------------|---------------|------------------------|
| GenerationVerbalizer | Generation tasks, text span prediction | Any | Flexible text generation | `label_words: {0: ["no", "{'meta':'explanation'}"], 1: ["yes", "{'meta':'explanation'}"]}` |
| SoftVerbalizer | Classification with sufficient data | Full-data/Few-shot | Learnable representations | `soft_verbalizer: {file_path: manual_verbalizer.txt, num_classes: 4}` |
| ProtoVerbalizer | Classification with limited data | Few-shot | Prototype-based learning | `proto_verbalizer: {lr: 0.01, mid_dim: 64, epochs: 30, multi_verb: multi}` |

## Verbalizer Data Flow in OpenPrompt

This diagram shows how verbalizers integrate with the overall OpenPrompt system:

```mermaid
flowchart LR
    subgraph "Input Processing"
        InputExample["InputExample"] --> Template["Template"]
        Template --> |"forward()"| PLM["Pre-trained LM"]
    end

    subgraph "Output Processing"
        PLM --> |"hidden_states/logits"| PromptModel["PromptModel"]
        PromptModel --> |"extract_at_mask()"| HiddenAtMask["Hidden States at Mask"]
        HiddenAtMask --> |"gather_outputs()"| Verbalizer["Verbalizer"]
        Verbalizer --> |"process_outputs()"| ClassLogits["Class Logits"]
        ClassLogits --> |"argmax"| Prediction["Class Prediction"]
    end
```

Sources: [openprompt/prompts/generation_verbalizer.py](), [openprompt/prompts/soft_verbalizer.py](), [openprompt/prompts/prototypical_verbalizer.py]()

## Implementation Notes

- All verbalizers inherit from the base `Verbalizer` class
- The processing flow typically includes gathering outputs, processing outputs, and processing logits
- Verbalizers can handle multi-token label words through various strategies 
- Configuration is typically done through YAML files, with verbalizer-specific sections

Sources: [openprompt/prompts/generation_verbalizer.py:18-193](), [openprompt/prompts/soft_verbalizer.py:21-191](), [openprompt/prompts/prototypical_verbalizer.py:21-346]()

---


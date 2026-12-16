<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowledgeEditingPapers · extra page Additional Parameters Approaches · fetched 2026-11-19 -->

# Additional Parameters Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers knowledge editing methods that add new parameters to language models while preserving the original model weights. These approaches fall under the broader category of parameter-preserving knowledge editing methods. Unlike memory-based approaches ([Memory-Based Approaches](#2.1.1)) which store edited knowledge in external memory, additional parameters approaches integrate trainable modules into the model architecture.

Sources: [README.md:49-52]()

## Overview

Additional Parameters Approaches preserve the integrity of the original language model by introducing supplementary parameters that can be selectively activated to modify specific outputs. This approach offers several advantages over parameter-modifying methods: changes can be easily rolled back, multiple edits can be managed separately, and the base model's general capabilities remain intact.

```mermaid
flowchart TD
    subgraph "Knowledge Editing Methods"
        KE["Knowledge Editing"]
        KE --> PP["Preserve Parameters"]
        KE --> MP["Modify Parameters"]
        
        PP --> MB["Memory-Based\n(External Storage)"]
        PP --> AP["Additional Parameters\n(Focus of this page)"]
        
        MP --> FT["Finetuning"]
        MP --> ML["Meta-Learning"]
        MP --> LE["Locate and Edit"]
    end

    subgraph "Additional Parameters Approaches"
        AP --> KV["Key-Value Adaptors"]
        AP --> LR["Low-Rank Adaptation"]
        AP --> MOE["Mixture of Experts"]
        AP --> NB["Neuron-Based Editing"]
    end
```

Sources: [README.md:49-52](), [README.md:186-218]()

## Core Concepts and Architecture

Additional parameters approaches introduce specialized modules that interface with the original model at strategic points. When an input triggers an edited piece of knowledge, these modules activate to modify the model's behavior without changing its underlying parameters.

```mermaid
flowchart LR
    subgraph "Input Processing"
        Input["User Query"] --> Tokenizer["Tokenization"]
        Tokenizer --> Embedding["Embedding Layer"]
    end

    subgraph "Model Architecture with Additional Parameters"
        Embedding --> BaseModel["Base LLM"]
        
        EditModule["Additional Parameters Module"] -.-> |"Intercepts/Modifies"| BaseModel
        
        EditTrigger["Edit Trigger Detection"] --> EditModule
        EditStore["Edit Parameter Storage"] --> EditModule
        
        BaseModel --> Output["Modified Output"]
    end
    
    subgraph "Activation Control"
        Embedding --> EditTrigger
    end
```

The diagram above illustrates how additional parameters approaches typically operate within an LLM system. When the model processes an input, the edit trigger detection mechanism determines if the query should activate any edited knowledge. If triggered, the additional parameters module intercepts the processing flow at specific points to modify the output.

Sources: [README.md:186-218]()

## Key Methods and Implementations

### CaliNet

CaliNet calibrates factual knowledge in pretrained language models by introducing a lightweight neural calibration network. This network learns to detect and correct specific types of factual errors without modifying the base model parameters.

**Key characteristics:**
- Maintains a parameter-efficient calibration network
- Uses entity-relation-aware mechanisms to identify factual inconsistencies
- Can be applied to multiple language models with minimal adaptations

Sources: [README.md:186-188]()

### GRACE: Key-Value Adaptors

GRACE (Lifelong Model Editing with Discrete Key-Value Adaptors) introduces a method for ongoing knowledge editing through discrete key-value adaptors. These adaptors store edited knowledge in retrievable units that can be activated when relevant inputs are detected.

**Key characteristics:**
- Uses discrete key-value pairs to store edited information
- Supports lifelong learning and editing capabilities
- Enables selective activation of specific knowledge edits

Sources: [README.md:193-195]()

### MELO: Neuron-Indexed Dynamic LoRA

MELO enhances model editing by combining neuron indexing with Low-Rank Adaptation (LoRA). This approach identifies specific neurons associated with targeted knowledge and applies precise, localized modifications through dynamic LoRA weights.

**Architecture:**

```mermaid
flowchart TD
    subgraph "MELO Architecture"
        Input["Input Text"] --> NeuronIndex["Neuron Indexing"]
        NeuronIndex --> TargetID["Identify Target Neurons"]
        
        Input --> FFN["Base Model FFN Layer"]
        
        TargetID --> DynLoRA["Dynamic LoRA Weight Generation"]
        
        DynLoRA --> Adapter["LoRA Adapter"]
        
        FFN --> OutputA["Original Output"]
        Adapter --> |"Applied only to\ntargeted neurons"| OutputB["Modified Output"]
    end
```

**Key characteristics:**
- Precisely targets specific neurons associated with knowledge to be edited
- Uses dynamic LoRA weights for efficient parameter updates
- Minimizes interference with unrelated knowledge stored in the model

Sources: [README.md:202-203]()

### MEMoE: Mixture of Experts Adaptors

MEMoE enhances model editing by implementing a Mixture of Experts (MoE) approach for adapting language models. This method maintains a collection of specialized expert modules, each handling different types of knowledge edits.

```mermaid
flowchart TB
    subgraph "MEMoE System"
        Input["Input Query"] --> Router["Expert Router"]
        
        subgraph "Expert Modules"
            E1["Expert 1\n(Entity Edits)"]
            E2["Expert 2\n(Relation Edits)"]
            E3["Expert 3\n(Temporal Edits)"]
            E4["Expert 4\n(General Knowledge)"]
        end
        
        Router --> |"Selects relevant experts"| E1
        Router --> |"Selects relevant experts"| E2
        Router --> |"Selects relevant experts"| E3
        Router --> |"Selects relevant experts"| E4
        
        E1 --> Combiner["Output Combiner"]
        E2 --> Combiner
        E3 --> Combiner
        E4 --> Combiner
        
        Combiner --> Output["Modified Output"]
    end
```

**Key characteristics:**
- Employs multiple specialized expert modules for different editing tasks
- Uses a router mechanism to direct inputs to appropriate experts
- Combines expert outputs based on relevance and confidence scores
- Enables scalable editing with minimal interference between edits

Sources: [README.md:211-212]()

### WISE: Knowledge Memory for Lifelong Editing

WISE rethinks knowledge memory for lifelong model editing of LLMs. It addresses the challenges of continuing to edit models over time while maintaining performance and managing multiple edits efficiently.

**Key characteristics:**
- Implements a specialized memory system for tracking and managing edits
- Supports sequential editing without performance degradation
- Maintains edit history for better knowledge consistency
- Reduces interference between multiple edits

Sources: [README.md:214-215]()

## Cross-Lingual Approaches

Several additional parameters methods have been extended to support multilingual knowledge editing:

### MPN: Multilingual Patch Neuron

MPN leverages multilingual patch neurons for cross-lingual model editing. It enables knowledge edits to propagate across different languages by targeting shared neuron representations.

**Key characteristics:**
- Identifies neurons that represent knowledge across languages
- Applies edits that transfer across language boundaries
- Maintains language-specific nuances while editing shared concepts

### MEMLA: Neuron-Masked Low-Rank Adaptation

MEMLA enhances multilingual knowledge editing with neuron-masked low-rank adaptation. This approach combines neuron masking techniques with low-rank adaptations to efficiently edit knowledge across multiple languages.

**Key characteristics:**
- Uses neuron masking to isolate language-specific and language-shared components
- Applies low-rank adaptations for parameter-efficient editing
- Enables effective cross-lingual knowledge transfer

Sources: [README.md:205-206](), [README.md:217-218]()

## Comparison of Approaches

| Method | Key Technology | Edit Scalability | Parameter Overhead | Edit Specificity | Cross-Lingual Support |
|--------|---------------|------------------|-------------------|-----------------|----------------------|
| CaliNet | Calibration Network | Medium | Low | Medium | Limited |
| GRACE | Key-Value Adaptors | High | Medium | High | No |
| MELO | Neuron-Indexed LoRA | Medium | Low | Very High | No |
| MEMoE | Mixture of Experts | Very High | High | High | Limited |
| WISE | Knowledge Memory | Very High | Medium | High | No |
| MPN | Multilingual Patch Neuron | Medium | Low | Medium | Yes |
| MEMLA | Neuron-Masked LoRA | Medium | Low | High | Yes |

Sources: [README.md:186-218]()

## Advantages and Limitations

### Advantages

1. **Preservation of base model capabilities**: By not modifying original parameters, these methods maintain the model's general performance.
2. **Reversibility**: Edits can be easily added or removed without permanent changes to the model.
3. **Isolation of edits**: Different edits can be managed separately without interference.
4. **Scalability**: Many of these approaches can handle multiple edits efficiently.
5. **Deployment flexibility**: Additional parameters can often be attached or detached based on requirements.

### Limitations

1. **Increased inference complexity**: The additional routing and parameter access can slow down inference.
2. **Memory overhead**: Storing additional parameters requires more memory.
3. **Integration complexity**: Implementing these approaches often requires careful integration with the base model architecture.
4. **Limited edit depth**: Some approaches may struggle with complex edits that require deep model understanding.
5. **Training overhead**: Most methods require some training to optimize the additional parameters.

Sources: [README.md:80-84]()

## Integration with LLM Systems

Additional parameters approaches are typically implemented as adapter modules that can be selectively activated during inference. The general integration pattern involves:

```mermaid
flowchart TD
    subgraph "LLM System with Additional Parameters"
        Input["User Input"] --> TriggerDetection["Edit Trigger Detection"]
        
        TriggerDetection --> |"No edit needed"| StandardPath["Standard Inference Path"]
        TriggerDetection --> |"Edit needed"| EditPath["Activate Additional Parameters"]
        
        EditPath --> ParamSelection["Select Relevant Parameters"]
        ParamSelection --> Integration["Integrate with Model Processing"]
        
        StandardPath --> BaseModel["Base LLM Processing"]
        Integration --> BaseModel
        
        BaseModel --> Output["Generated Response"]
    end
```

Many implementations allow for hot-swapping different sets of additional parameters based on the specific edits needed for a given application or context.

Sources: [README.md:186-218]()

## Conclusion

Additional Parameters Approaches represent an important class of knowledge editing methods that offer a balance between editing flexibility and preservation of model capabilities. By adding rather than modifying parameters, these methods enable targeted knowledge edits while maintaining the integrity and general capabilities of the base language model. As LLMs continue to evolve, additional parameters approaches are likely to remain important tools for keeping models updated with new or corrected knowledge.

---


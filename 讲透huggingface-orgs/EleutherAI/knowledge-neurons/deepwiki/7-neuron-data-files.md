<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/knowledge-neurons · page 7 Neuron Data Files · fetched 2026-11-18 -->

# Neuron Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json)
- [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json](bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json)
- [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_2.json](bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_2.json)

</details>



## Overview

Neuron Data Files in the knowledge-neurons repository store the identified knowledge neurons for specific language models. These files map factual knowledge (identified by UUIDs) to specific neurons in transformer models. This page explains the structure, purpose, and usage of these files in the knowledge neuron identification and manipulation workflows.

The neuron data files serve as persistence storage for the refined neurons identified through the methods described in [Knowledge Neuron Identification](#2.1).

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## File Structure

Each neuron data file is a JSON file with the following structure:

```
{
    "UUID-1": [
        [layer_index_1, neuron_index_1],
        [layer_index_2, neuron_index_2],
        ...
    ],
    "UUID-2": [
        [layer_index_1, neuron_index_1],
        ...
    ],
    ...
}
```

- **UUID**: A unique identifier for a specific factual assertion from the PARAREL dataset
- **Neuron Coordinates**: An array of pairs, where each pair represents a neuron's location:
  - First element: Layer index within the model (e.g., 7, 10, 11)
  - Second element: Neuron index within that layer (e.g., 2778, 275, 635)

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## File Naming Convention

Neuron data files follow a specific naming convention:

```
{model_name}_pararel_neurons_{split_index}.json
```

- **model_name**: The name of the transformer model (e.g., bert-base-uncased)
- **pararel**: Indicates the data source used for neuron identification (PARAREL dataset)
- **split_index**: A numeric index (starting from 0) for file splitting when data is too large

The current repository contains data files for the BERT base uncased model, split into at least two files (indices 0 and 1).

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Neuron Data Generation

Neuron data files are generated as a result of the knowledge neuron identification process, which involves:

1. Using the PARAREL dataset to provide prompts that express factual knowledge
2. Running the knowledge neuron identification algorithm (using Integrated Gradients)
3. Finding "refined neurons" that are consistently important across multiple prompts expressing the same fact
4. Saving the mapping between fact UUIDs and the identified neurons

### Neuron Data Generation Process

```mermaid
flowchart TD
    A["PARAREL Dataset"] --> B["pararel_evaluate.py"]
    B --> C["KnowledgeNeurons.get_refined_neurons()"]
    C --> D["Integrated Gradients Attribution"]
    D --> E["Coarse Neuron Identification"]
    E --> F["Refined Neuron Selection"]
    F --> G["JSON Serialization"]
    G --> H["{model_name}_pararel_neurons_{split}.json"]

    style H stroke-width:2px
```

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Relationship Between Facts and Neurons

The neuron data files establish a crucial mapping between factual knowledge and specific neurons in transformer models.

```mermaid
graph TD
    subgraph "PARAREL Facts"
        F1["Fact UUID: 48a2b323..."]
        F2["Fact UUID: aeda2aa7..."]
        F3["Fact UUID: 0f917cdc..."]
    end

    subgraph "Neuron Data Files"
        ND["bert-base-uncased_pararel_neurons_*.json"]
    end

    subgraph "BERT Model Neurons"
        L10N188["Layer 10, Neuron 188"]
        L10N296["Layer 10, Neuron 296"]
        L10N275["Layer 10, Neuron 275"]
        L7N2778["Layer 7, Neuron 2778"]
    end

    F1 --> ND
    F2 --> ND
    F3 --> ND
    
    ND --> L10N188
    ND --> L10N296
    ND --> L10N275
    ND --> L7N2778
```

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Common Patterns in Neuron Data

Analysis of the neuron data files reveals certain patterns:

1. **Common Neurons**: Some neurons appear repeatedly across multiple facts, such as:
   - Layer 7, Neuron 2778
   - Layer 10, Neuron 275
   - Layer 11, Neuron 635

2. **Layer Distribution**: Most knowledge neurons appear in the higher layers of the model (layers 7-11), with fewer in the lower layers.

3. **Neuron Clusters**: Facts often map to multiple neurons across different layers rather than a single neuron.

The following table shows some of the most frequently appearing neurons in the data files:

| Layer | Neuron | Frequency |
|-------|--------|-----------|
| 10    | 275    | Very High |
| 7     | 2778   | Very High |
| 11    | 635    | High      |
| 8     | 66     | High      |
| 9     | 852    | High      |
| 9     | 1005   | Medium    |
| 10    | 2857   | Medium    |

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Usage in Knowledge Manipulation

The neuron data files are primarily used in knowledge manipulation experiments, where specific neurons are targeted to:

1. **Suppress knowledge**: Temporarily zero out activations of identified neurons
2. **Enhance knowledge**: Amplify activations of identified neurons
3. **Erase knowledge**: Permanently modify weights to remove specific knowledge
4. **Edit knowledge**: Permanently modify weights to change specific knowledge

```mermaid
flowchart LR
    A["Neuron Data Files"] --> B["Load Neuron Coordinates"]
    B --> C{"Select Manipulation Method"}
    
    C -->|"Suppress"| D["KnowledgeNeurons.suppress_knowledge()"]
    C -->|"Enhance"| E["KnowledgeNeurons.enhance_knowledge()"]
    C -->|"Erase"| F["KnowledgeNeurons.erase_knowledge()"]
    C -->|"Edit"| G["KnowledgeNeurons.edit_knowledge()"]
    
    D --> H["Zero Activations"]
    E --> I["Amplify Activations"]
    F --> J["Zero Weights"]
    G --> K["Replace Weights"]
```

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Example of Neuron Data

Here's a simplified example from the neuron data files:

```json
{
    "48a2b323-a09c-4af3-ae3f-8df5a80a68a5": [
        [10, 188],
        [10, 296],
        [10, 1118],
        [10, 1156],
        [7, 2778],
        [10, 275]
    ]
}
```

This example shows that the fact with UUID `48a2b323-a09c-4af3-ae3f-8df5a80a68a5` is encoded by 6 neurons, primarily in layer 10, with additional neurons in layer 7.

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json]()

## Integration with Evaluation Framework

The neuron data files play a crucial role in the evaluation framework, where they are used to measure the effectiveness of knowledge neuron identification and manipulation.

```mermaid
sequenceDiagram
    participant PE as "pararel_evaluate.py"
    participant KN as "KnowledgeNeurons"
    participant ND as "Neuron Data Files"
    participant PR as "PARAREL Dataset"
    
    PE->>PR: Load facts and prompts
    PE->>KN: Identify knowledge neurons
    KN->>ND: Save neuron coordinates
    
    loop For each fact in evaluation
        PE->>ND: Load neuron coordinates
        PE->>KN: Apply knowledge manipulation
        KN->>PE: Return manipulation results
        PE->>PE: Measure effectiveness
    end
```

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Data File Limitations

It's important to note the following limitations of the neuron data files:

1. **Model Specificity**: The neuron coordinates are specific to a particular model (bert-base-uncased in this case) and cannot be transferred to other models, even those with similar architectures.

2. **Static Snapshot**: The files represent a static snapshot of knowledge neurons identified at a particular time and may not reflect changes in the underlying model or improvements in neuron identification methods.

3. **Dataset Dependency**: The knowledge neurons are identified using the PARAREL dataset, so they specifically relate to the type of factual knowledge expressed in that dataset.

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()

## Summary

The neuron data files provide a persistent mapping between factual knowledge and specific neurons in transformer models, enabling targeted manipulation of that knowledge. These files are a key component of the knowledge-neurons framework, allowing researchers to study how factual knowledge is encoded and how it can be modified in large language models.

Sources: [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_0.json](), [bert_base_uncased_neurons/bert-base-uncased_pararel_neurons_1.json]()
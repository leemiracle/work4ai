<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowledgeEditingPapers · extra page Memory-Based Approaches · fetched 2026-11-19 -->

# Memory-Based Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers memory-based approaches to knowledge editing for Large Language Models (LLMs), a specific category of parameter-preserving editing methods. Memory-based approaches store edited knowledge in external memory structures without modifying the underlying LLM parameters. For information about other parameter-preserving methods that add new parameters to the model architecture, see [Additional Parameters Approaches](#2.1.2). For methods that directly modify model parameters, see [Parameter-Modifying Methods](#2.2).

Sources: [README.md:47-51]()

## Overview of Memory-Based Knowledge Editing

Memory-based knowledge editing methods preserve the entire parameter set of the original LLM while storing edited knowledge in external data structures. During inference, these methods intercept queries, retrieve relevant edits from memory, and modify the model's behavior without altering its internal weights.

```mermaid
flowchart LR
    subgraph "Memory-Based Knowledge Editing"
        Query["Input Query"] --> MemoryModule["Memory Module\n(Stores Edited Knowledge)"]
        MemoryModule --> ContextAugmentation["Context Augmentation"]
        ContextAugmentation --> UnmodifiedLLM["Unmodified LLM"]
        UnmodifiedLLM --> Output["Modified Output"]
    end
```

The key advantage of memory-based approaches is that they maintain the integrity and general capabilities of the original model while selectively modifying its behavior for specific inputs. This makes them particularly suitable for scenarios where preserving the model's overall performance is critical while making targeted knowledge updates.

Sources: [README.md:68-83](), [README.md:118-130]()

## Core Components and Mechanisms

Memory-based editing approaches typically consist of these core components:

```mermaid
flowchart TD
    I[/"Input Query"/] --> ED["Edit Detection\n(Is edit relevant?)"]
    ED -->|Yes| ER["Edit Retrieval\n(Fetch relevant edits)"]
    ED -->|No| LLM1["Original LLM Response"]
    ER --> CA["Context Augmentation\n(Inject edited knowledge)"]
    CA --> LLM2["LLM with Augmented Context"]
    LLM1 --> O[/"Final Output"/]
    LLM2 --> O
    
    subgraph "External Memory"
        EM["Edit Memory Store"] --- ER
        EM --- |"Store Edits"| NEM["New Edit Management"]
    end
```

The key mechanisms include:

1. **Edit Detection**: Determining if an incoming query is related to stored edits
2. **Edit Retrieval**: Finding the most relevant edits in memory for a given query
3. **Context Augmentation**: Modifying the input or processing pipeline to incorporate edited knowledge
4. **Memory Management**: Adding, updating, or removing edits from the memory store

Sources: [README.md:118-135]()

## Key Methods and Implementations

### SERAC (Scalable Editing through Retrieval-Augmented Computation)

SERAC, introduced by Mitchell et al. (2022), is one of the pioneering memory-based editing methods. It functions as a meta-learning approach that scales to multiple edits by:

1. Maintaining an external memory of edit examples
2. Using a learned editor network to modify queries based on retrieved relevant edits
3. Preserving model performance on unrelated inputs through a locality constraint

```mermaid
flowchart LR
    Input["Input Query"] --> Retrieval["Retrieval Module\n(Find similar edits)"]
    Retrieval --> Editor["Editor Network\n(Apply edits)"]
    Editor --> LLM["Unmodified LLM"]
    LLM --> Output["Edited Output"]
    
    Memory[(Edit Memory)] --> Retrieval
```

Sources: [README.md:122-124]()

### MemPrompt

MemPrompt, developed by Madaan et al. (2022), uses a memory-assisted approach to iteratively improve model responses based on user feedback:

1. Maintains a memory of past user interactions and feedback
2. Retrieves relevant examples based on input similarity
3. Reformulates prompts using past feedback to guide model responses
4. Enables continual learning through accumulated feedback

```mermaid
flowchart TD
    Input["User Input"] --> Retrieval["Retrieval System\n(Find similar examples)"]
    Memory[(Feedback Memory)] --> Retrieval
    Retrieval --> PromptGen["Prompt Generator\n(Reformulate with examples)"]
    PromptGen --> LLM["Language Model"]
    LLM --> Output["Response"]
    Output --> Feedback["User Feedback"]
    Feedback -->|Store| Memory
```

Sources: [README.md:129-131]()

## Comparison to Other Knowledge Editing Approaches

Memory-based approaches can be distinguished from other knowledge editing methods in several key dimensions:

| Aspect | Memory-Based | Additional Parameters | Parameter-Modifying |
|--------|-------------|----------------------|---------------------|
| **Original Model** | Unchanged | Unchanged | Modified |
| **Storage Mechanism** | External memory | Added model components | Within model weights |
| **Inference Speed** | May be slower due to retrieval | Moderate overhead | No additional overhead |
| **Scalability** | Scales well with many edits | Limited by parameter growth | May degrade with many edits |
| **Consistency** | High for targeted edits | Moderate | Variable, may affect unrelated knowledge |
| **Implementation Complexity** | Low to moderate | Moderate | High |

Sources: [README.md:81-84]()

## Recent Advances and Extensions

Recent work in memory-based approaches has expanded the capabilities and applications of these methods:

1. **Multi-hop Question Answering**: PokeMQA and Retrieval-Enhanced Knowledge Editing for Multi-hop QA address complex queries requiring multiple facts 

2. **Cross-lingual Editing**: Retrieval-augmented Multilingual Knowledge Editing (ReMaKE) enables editing across multiple languages

3. **Self-updating Models**: MEMORYLLM implements mechanisms for LLMs to update their own knowledge base

4. **Constraint-based Decoding**: DeepEdit formulates knowledge editing as a constrained decoding problem

```mermaid
flowchart LR
    subgraph "Evolution of Memory-Based Approaches"
        direction TB
        BasicMemory["Basic Memory Editing\n(2022)"] --> MultiHop["Multi-hop Query Support\n(2023)"]
        MultiHop --> CrossLingual["Cross-lingual Editing\n(2023-2024)"]
        CrossLingual --> SelfUpdate["Self-updating Models\n(2024)"]
    end
```

Sources: [README.md:147-182]()

## Advantages and Limitations

### Advantages

1. **Non-destructive**: Preserves the original model capabilities without risk of catastrophic forgetting
2. **Scalable**: Can handle large numbers of edits without model retraining
3. **Transparent**: Edits are explicitly stored and can be inspected
4. **Flexible**: Easy to add, modify, or remove specific edits

### Limitations

1. **Inference Latency**: Additional retrieval and processing steps can slow down inference
2. **Memory Requirements**: Storing large numbers of edits requires significant memory
3. **Integration Complexity**: May require modifications to the inference pipeline
4. **Contextual Limitations**: Effectiveness may depend on the model's ability to use augmented context

Sources: [README.md:118-182]()

## Implementation Considerations

When implementing memory-based knowledge editing approaches, several technical considerations should be addressed:

1. **Efficient Retrieval**: Selecting appropriate indexing structures for fast identification of relevant edits
2. **Edit Representation**: Determining how to represent edits for effective storage and retrieval
3. **Context Window Constraints**: Managing the limited context window of LLMs when augmenting with edits
4. **Conflict Resolution**: Handling contradictory edits or ambiguous queries

```mermaid
flowchart TD
    subgraph "Implementation Components"
        ES["Edit Storage\n(Vector Database/Key-Value Store)"]
        ER["Edit Retrieval\n(Similarity Search)"]
        CR["Conflict Resolution\n(Priority/Recency Rules)"]
        CA["Context Augmentation\n(Prompt Engineering)"]
    end
    
    subgraph "Integration Points"
        PI["Pre-Inference\n(Query Interception)"]
        PM["Prompt Modification\n(Context Insertion)"]
        PO["Post-Processing\n(Output Filtering)"]
    end
    
    ES --> ER
    ER --> CR
    CR --> CA
    CA --> PI
    PI --> PM
    PM --> PO
```

Sources: [README.md:118-182]()

## Use Cases and Applications

Memory-based knowledge editing is particularly well-suited for several specific use cases:

1. **Factual Updates**: Correcting outdated information in LLMs without retraining
2. **Personalization**: Adapting model responses to individual user preferences or knowledge
3. **Domain Adaptation**: Tailoring general models to specific domains with specialized knowledge
4. **Privacy Protection**: Removing or modifying sensitive information while preserving model capabilities
5. **Continuous Learning**: Incrementally updating model knowledge as new information becomes available

Sources: [README.md:72-77]()

## Conclusion

Memory-based approaches represent a practical and effective method for editing knowledge in LLMs without modifying their parameters. By storing edited knowledge in external memory structures and augmenting the model's context during inference, these methods provide a flexible, transparent, and scalable solution for knowledge editing. As research in this area continues to advance, memory-based approaches are becoming increasingly sophisticated, addressing complex challenges such as multi-hop reasoning, cross-lingual editing, and self-updating capabilities.

Sources: [README.md:118-182]()

---


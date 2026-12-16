# Page: Knowledge Editing for LLMs: Overview

# Knowledge Editing for LLMs: Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img/overview.jpg](img/overview.jpg)

</details>



## Purpose and Scope

This document provides an introduction to Knowledge Editing for Large Language Models (LLMs), explaining its fundamental concepts, importance, and the major approaches in this field. Knowledge Editing is a compelling research area focused on modifying the behavior of foundation models like LLMs in a targeted manner without affecting their overall performance. This document serves as a starting point for understanding the knowledge editing ecosystem, including methodologies, benchmarks, and tools developed in this repository.

For detailed information about specific editing methods, see [Knowledge Editing Methods](#2), for benchmarks and evaluation techniques, see [Benchmarks and Evaluation](#3), and for implementation tools, see [Tools and Frameworks](#4).

Sources: [README.md:68-71](https://github.com/zjunlp/KnowledgeEditingPapers)

## What is Knowledge Editing?

Knowledge Editing refers to techniques that enable efficient modifications to the behavior of large language models within a specified scope of interest without negatively affecting the model's performance across broader inputs. Unlike traditional retraining approaches, knowledge editing aims to be:

- **Targeted**: Affecting only specific knowledge or behaviors
- **Efficient**: Requiring minimal computational resources
- **Non-disruptive**: Preserving existing capabilities while adding new ones

Knowledge editing addresses a critical limitation of LLMs: once trained, their knowledge becomes static and potentially outdated. Through knowledge editing, we can update, correct, or enhance the knowledge contained within these models without requiring complete retraining.

Sources: [README.md:69-71](https://github.com/zjunlp/KnowledgeEditingPapers)

## Taxonomy of Knowledge Editing Methods

Knowledge editing methods can be broadly categorized into two main approaches based on how they handle model parameters:

```mermaid
graph TD
    KE["Knowledge Editing Methods"]
    KE --> PP["Parameter-Preserving Methods"]
    KE --> PM["Parameter-Modifying Methods"]
    
    PP --> MB["Memory-Based"]
    PP --> AP["Additional Parameters"]
    
    PM --> FT["Finetuning"]
    PM --> ML["Meta-learning"]
    PM --> LE["Locate and Edit"]
    
    MB --> SERAC["SERAC"]
    MB --> MemPrompt["MemPrompt"]
    
    AP --> CaliNet["CaliNet"]
    AP --> MELO["MELO"]
    AP --> MEMoE["MEMoE"]
    
    FT --> PUPA["PUPA"]
    FT --> MM["Modifying Memories"]
    
    ML --> KnowledgeEditor["KnowledgeEditor"]
    ML --> MEND["MEND"]
    
    LE --> ROME["ROME"]
    LE --> MEMIT["MEMIT"]
    LE --> SAKE["SAKE"]
```

### Parameter-Preserving Methods

These approaches preserve the original model parameters while enabling knowledge editing through:

1. **Memory-Based Approaches**: Use external memory structures to store edited knowledge without modifying the model itself
   - Examples: SERAC, MemPrompt

2. **Additional Parameters Approaches**: Add new parameters to the model to store edited knowledge
   - Examples: CaliNet, MELO, MEMoE

### Parameter-Modifying Methods

These approaches directly modify the model's parameters to incorporate new knowledge:

1. **Finetuning Approaches**: Use traditional fine-tuning techniques with specialized objectives
   - Examples: PUPA, Modifying Memories

2. **Meta-learning Approaches**: Train the model to be efficiently edited in the future
   - Examples: KnowledgeEditor, MEND

3. **Locate-and-Edit Approaches**: Identify specific parameters that store the target knowledge and modify only those
   - Examples: ROME, MEMIT, SAKE

Sources: [README.md:45-55](https://github.com/zjunlp/KnowledgeEditingPapers), [README.md:82-84](https://github.com/zjunlp/KnowledgeEditingPapers)

## Comparison of Editing Approaches

Different editing approaches offer varying tradeoffs in terms of effectiveness, efficiency, and preservation of model capabilities:

| Method Category | Modification | Computational Cost | Specificity | Generalization | Longevity |
|-----------------|--------------|-------------------|-------------|----------------|-----------|
| Memory-Based | External memory | Low | High | Moderate | Persistent |
| Additional Parameters | Augmented model | Moderate | High | Good | Persistent |
| Finetuning | Full model update | High | Low | Excellent | Persistent |
| Meta-learning | Model function | Moderate | Moderate | Good | Persistent |
| Locate-and-Edit | Targeted update | Low-Moderate | Very High | Moderate | Persistent |

Sources: [README.md:81-84](https://github.com/zjunlp/KnowledgeEditingPapers)

## Knowledge Editing Operational Workflows

The following diagram illustrates how different knowledge editing approaches integrate with LLMs:

```mermaid
flowchart LR
    subgraph "Memory-Based Methods"
        I1[("Input Query")] --> MB["External Memory Module"]
        MB --> |"Provides context"| LLM1["LLM"]
        I1 --> LLM1
        LLM1 --> O1[("Modified Output")]
    end
    
    subgraph "Additional Parameters Methods"
        I2[("Input Query")] --> AP["Adapter Modules"]
        AP --> |"Modifies activations"| LLM2["LLM"]
        I2 --> LLM2
        LLM2 --> O2[("Modified Output")]
    end
    
    subgraph "Locate and Edit Methods"
        I3[("Input Query")] --> LLM3["LLM with\nModified Parameters"]
        LLM3 --> O3[("Modified Output")]
        KL["Knowledge Locator"] --> |"Identifies parameters"| EM["Editor Module"]
        EM --> |"Updates specific weights"| LLM3
    end
```

Sources: [README.md:81-84](https://github.com/zjunlp/KnowledgeEditingPapers)

## The Knowledge Editing Ecosystem

The knowledge editing ecosystem consists of three main components: methods, benchmarks, and tools.

```mermaid
graph TD
    KE["Knowledge Editing Ecosystem"]
    KE --> Methods["Editing Methods"]
    KE --> Benchmarks["Evaluation Benchmarks"]
    KE --> Tools["Implementation Tools"]
    
    Methods --> PP["Parameter-Preserving"]
    Methods --> PM["Parameter-Modifying"]
    
    Benchmarks --> FK["Fact Knowledge\n(ZSRE, CounterFact)"]
    Benchmarks --> ML["Multi-Lingual\n(Bi-ZsRE, MzsRE)"]
    Benchmarks --> OT["Others\n(Sentiment, Bias, etc.)"]
    Benchmarks --> KnowEdit["KnowEdit\nUnified Benchmark"]
    
    Tools --> EasyEdit["EasyEdit Framework"]
    Tools --> FastEdit["FastEdit"]
    
    EasyEdit --> |"implements"| PP
    EasyEdit --> |"implements"| PM
    EasyEdit --> |"evaluated on"| KnowEdit
```

### Key Components

1. **Methods**: Various approaches to editing knowledge in LLMs, as categorized in the taxonomy above.

2. **Benchmarks**: Datasets and evaluation metrics to assess the performance of knowledge editing methods:
   - Factual knowledge benchmarks (ZSRE, CounterFact, MQUAKE)
   - Specialized benchmarks (multilingual, sentiment, bias, etc.)
   - KnowEdit: A comprehensive benchmark for knowledge editing assessment

3. **Tools**: Frameworks that implement knowledge editing methods:
   - **EasyEdit**: An easy-to-use knowledge editing framework for LLMs
   - **FastEdit**: Fast editing of large language models

Sources: [README.md:558-606](https://github.com/zjunlp/KnowledgeEditingPapers)

## Applications of Knowledge Editing

Knowledge editing has several important applications in the field of AI and natural language processing:

```mermaid
graph LR
    KE["Knowledge Editing Applications"]
    
    KE --> UB["Updating/Fixing Bugs"]
    KE --> KB["LLMs as Knowledge Base"]
    KE --> LL["Lifelong Learning"]
    KE --> SP["Security and Privacy"]
    
    UB --> FC["Factual Corrections"]
    UB --> DT["Detoxification"]
    
    KB --> KI["Knowledge Injection"]
    
    LL --> KU["Knowledge Updating"]
    LL --> UN["Unlearning"]
    
    SP --> PD["Privacy Data Removal"]
    SP --> BM["Bias Mitigation"]
```

### Key Application Areas

1. **Updating and Fixing Bugs**: Correcting factual errors, reducing toxic outputs
2. **LLMs as Knowledge Bases**: Using LLMs as dynamic, editable knowledge repositories
3. **Lifelong Learning**: Enabling models to continually learn and update knowledge
4. **Security and Privacy**: Removing sensitive information, mitigating biases

Sources: [README.md:72-78](https://github.com/zjunlp/KnowledgeEditingPapers)

## Main Contributions of This Repository

This repository makes several significant contributions to the field of knowledge editing:

1. **Comprehensive Literature Collection**: A curated list of research papers covering all aspects of knowledge editing for LLMs

2. **Taxonomic Organization**: Categorization of knowledge editing methods based on their approaches and characteristics

3. **EasyEdit Framework**: An easy-to-use implementation framework that supports various knowledge editing methods

4. **KnowEdit Benchmark**: A unified benchmark for evaluating knowledge editing methods across different dimensions

5. **Analysis and Surveys**: In-depth analysis papers examining the current state, challenges, and future directions of knowledge editing

Sources: [README.md:32-37](https://github.com/zjunlp/KnowledgeEditingPapers)

## Summary

Knowledge editing for LLMs represents an important research direction that addresses the limitations of static knowledge in foundation models. By enabling targeted modifications to model behavior, knowledge editing facilitates keeping LLMs up-to-date, fixing errors, and enhancing their capabilities without resource-intensive retraining. This repository provides a comprehensive collection of research, methods, benchmarks, and tools for knowledge editing, with a focus on the EasyEdit framework and KnowEdit benchmark as primary contributions to the field.

The diverse approaches to knowledge editing offer different tradeoffs in terms of efficiency, specificity, and generalization, allowing practitioners to choose methods that best suit their particular needs. As LLMs continue to evolve and see broader adoption, knowledge editing will play an increasingly important role in maintaining their utility and addressing concerns related to factuality, bias, and privacy.

Sources: [README.md:69-71](https://github.com/zjunlp/KnowledgeEditingPapers), [README.md:86-88](https://github.com/zjunlp/KnowledgeEditingPapers)

---

# Page: Motivation and Applications

# Motivation and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains why knowledge editing is valuable for Large Language Models (LLMs) and describes the primary use cases where knowledge editing techniques provide practical solutions. For a comprehensive overview of knowledge editing methods and techniques, see [Knowledge Editing Methods](#2).

## What is Knowledge Editing?

Knowledge editing refers to techniques that facilitate efficient modifications to LLMs' behavior within specific contexts without requiring full retraining. As stated in the repository documentation: "Knowledge Editing is a compelling field of research that focuses on facilitating efficient modifications to the behavior of models, particularly **foundation models**. The aim is to implement these changes within a specified scope of interest without negatively affecting the model's performance across a broader range of inputs." [README.md:69-70]()

```mermaid
flowchart TD
    KE["Knowledge Editing"]
    KE --> P1["Targeted Modification"]
    KE --> P2["Minimal Compute"]
    KE --> P3["Preserved Performance"]
    
    P1 --> E1["Change specific facts/behaviors"]
    P2 --> E2["Avoid full retraining"]
    P3 --> E3["Maintain unrelated capabilities"]
```

Sources: [README.md:69-71]()

## Why Knowledge Editing Matters

Traditional approaches to updating LLM knowledge face significant challenges:

| Challenge | Traditional Solution | Limitations |
|-----------|---------------------|------------|
| Outdated knowledge | Full retraining | Extremely costly, time-consuming |
| Factual errors | Fine-tuning | Catastrophic forgetting, overfitting |
| Harmful content | Prompt engineering | Limited effectiveness, inconsistent |
| Privacy concerns | Dataset filtering | Cannot fix already-trained models |

Knowledge editing addresses these limitations by providing targeted, efficient mechanisms to update specific knowledge while preserving overall model capabilities.

```mermaid
flowchart LR
    subgraph "Traditional Approaches"
        T1["Full Retraining"] --> TC1["High Compute Cost"]
        T1 --> TC2["Weeks of Training"]
        T2["Fine-tuning"] --> TC3["Catastrophic Forgetting"]
    end
    
    subgraph "Knowledge Editing"
        K1["Targeted Edits"] --> KC1["Seconds/Minutes to Apply"]
        K1 --> KC2["Minimal Resources"]
        K1 --> KC3["Preserved Performance"]
    end
```

Sources: [README.md:69-71](), [README.md:81-84]()

## Key Applications of Knowledge Editing

The repository identifies four primary application categories for knowledge editing:

### 1. Updating and Fixing Bugs

This application focuses on correcting errors or outdated information in LLMs without retraining.

```mermaid
graph TD
    FB["Updating/Fixing Bugs"] --> FC["Factual Corrections"]
    FB --> DT["Detoxification"]
    
    FC --> FCE["Example: 'Paris is in France, not Italy'"]
    DT --> DTE["Remove harmful associations"]
    
    FCE --> MT["Methods: ROME, MEMIT, SERAC"]
    DTE --> MT2["Methods: DEPN, Knowledge Editing for Detoxification"]
```

Sources: [README.md:74](), [README.md:334]()

Knowledge editing provides a direct mechanism to correct factual errors in LLMs without the need for full retraining. This is particularly important for deploying reliable AI systems that can be quickly updated when errors are discovered. The repository includes work specifically on detoxification via knowledge editing, showing how harmful content can be removed from models.

### 2. LLMs as Knowledge Bases

This application treats LLMs as dynamic knowledge repositories that can be queried and updated.

```mermaid
graph TD
    KB["LLMs as Knowledge Base"] --> KI["Knowledge Injection"]
    KB --> KL["Knowledge Localization"]
    
    KI --> KIE["Add new domain knowledge"]
    KL --> KLE["Locate neurons storing specific facts"]
    
    KIE --> M1["Methods: CaliNet, MELO, Neural Knowledge Bank"]
    KLE --> M2["Methods: Knowledge Neurons, ROME"]
```

Sources: [README.md:74](), [README.md:300]()

Treating LLMs as knowledge bases enables more efficient use of these models in knowledge-intensive applications. By making the internal knowledge of LLMs editable, these systems can serve as dynamic, updatable knowledge repositories rather than static snapshots of their training data.

### 3. Lifelong Learning

This application enables LLMs to continuously evolve and adapt over time.

```mermaid
flowchart TD
    LL["Lifelong Learning"] --> KU["Knowledge Updating"]
    LL --> UN["Unlearning"]
    
    KU --> KUE["Continuous adaptation to new information"]
    UN --> UNE["Remove outdated or harmful knowledge"]
    
    KUE --> M1["Methods: GRACE, Continuous Model Editing"]
    UNE --> M2["Methods: Knowledge Unlearning for LLMs"]
```

Sources: [README.md:75](), [README.md:114](), [README.md:193-195]()

Lifelong learning addresses a key limitation of current LLMs - their static nature after training. Knowledge editing techniques enable continuous adaptation, allowing models to incorporate new information and discard outdated knowledge, similar to human learning processes.

### 4. Security and Privacy

This application addresses concerns related to sensitive information and model misuse.

```mermaid
graph TD
    SP["Security and Privacy"] --> PD["Privacy Data Removal"]
    SP --> BM["Bias Mitigation"]
    
    PD --> PDE["Remove personal/sensitive information"]
    BM --> BME["Reduce stereotypes and harmful biases"]
    
    PDE --> M1["Methods: DEPN, Knowledge Unlearning"]
    BME --> M2["Methods: LLM Bias Mitigation, Unlearning Bias"]
```

Sources: [README.md:76](), [README.md:319](), [README.md:340]()

Security and privacy applications of knowledge editing are critical for responsible AI deployment. These techniques allow for the removal of sensitive information that may have been inadvertently memorized during training, as well as addressing bias issues that could lead to harmful outputs.

## Comparison of Knowledge Editing Approaches for Different Applications

Different applications of knowledge editing benefit from different methodological approaches:

| Application | Preferred Methods | Advantages | Example Papers |
|-------------|-------------------|------------|----------------|
| Factual Updates | Locate-and-edit (ROME, MEMIT) | Precise, minimal changes | "Locating and Editing Factual Associations in GPT" |
| Detoxification | Parameter modification | Comprehensive changes | "Detoxifying Large Language Models via Knowledge Editing" |
| Privacy Protection | Neuron-level editing (DEPN) | Complete removal | "DEPN: Detecting and Editing Privacy Neurons" |
| Knowledge Injection | Additional parameters (CaliNet) | No interference | "Calibrating Factual Knowledge in Pretrained Language Models" |
| Lifelong Learning | Memory-based approaches (GRACE) | Accumulate knowledge | "Aging with GRACE: Lifelong Model Editing" |

Sources: [README.md:276-277](), [README.md:334](), [README.md:319](), [README.md:186-188](), [README.md:193-195]()

## Knowledge Editing Ecosystem

Knowledge editing is supported by a growing ecosystem of methods, benchmarks, and tools:

```mermaid
graph TD
    KE["Knowledge Editing Ecosystem"] --> ME["Methods"]
    KE --> BE["Benchmarks"]
    KE --> TE["Tools"]
    
    ME --> PP["Preserve Parameters"] 
    ME --> MP["Modify Parameters"]
    
    PP --> M1["Memory-based: SERAC, MemPrompt"]
    PP --> M2["Additional Parameters: CaliNet, MELO"]
    
    MP --> M3["Finetuning: PUPA"]
    MP --> M4["Meta-learning: MEND, KnowledgeEditor"]
    MP --> M5["Locate and Edit: ROME, MEMIT, SAKE"]
    
    BE --> B1["CounterFact"]
    BE --> B2["ZSRE"]
    BE --> B3["DUnE"]
    BE --> B4["KnowEdit"]
    
    TE --> T1["EasyEdit Framework"]
    TE --> T2["FastEdit"]
```

Sources: [README.md:41-65](), [README.md:604-606]()

## Practical Considerations and Challenges

While knowledge editing offers promising solutions, several challenges remain:

1. **Specificity**: Ensuring edits only affect targeted knowledge
2. **Generalization**: Making edits apply to related knowledge
3. **Consistency**: Maintaining logical coherence across knowledge
4. **Scalability**: Supporting multiple concurrent edits
5. **Evaluation**: Measuring success of knowledge edits

Recent work in the repository addresses these challenges through more advanced methods and comprehensive benchmarks like KnowEdit, which provides a standardized way to evaluate knowledge editing techniques.

```mermaid
graph LR
    C["Challenges"] --> C1["Specificity"]
    C --> C2["Generalization"]
    C --> C3["Consistency"]
    C --> C4["Scalability"]
    C --> C5["Evaluation"]
    
    C5 --> E1["KnowEdit Benchmark"]
    E1 --> E2["Comprehensive evaluation metrics"]
```

Sources: [README.md:27](), [README.md:101-102]()

## Industry Applications

Knowledge editing enables several practical applications in production environments:

1. **Rapid updates**: Quickly address factual errors without redeployment
2. **Customization**: Tailor models to specific client needs
3. **Compliance**: Remove or update information for legal reasons
4. **Safety**: Mitigate harmful outputs in deployed systems
5. **Specialized knowledge**: Add domain expertise to general models

The EasyEdit framework serves as a practical tool for implementing these applications, providing standardized implementations of various knowledge editing methods.

Sources: [README.md:33-34]()

---

# Page: Knowledge Editing Methods

# Knowledge Editing Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive overview of knowledge editing methods for Large Language Models (LLMs). Knowledge editing refers to techniques that enable targeted modifications to a model's behavior or knowledge without requiring full retraining. For information about specific implementations of these methods, see [EasyEdit Framework](#4.1).

## Introduction to Knowledge Editing

Knowledge editing aims to efficiently modify specific knowledge or behaviors in LLMs while preserving performance on unrelated inputs. These techniques are essential for addressing several key challenges:

1. **Updating outdated information** in already trained models
2. **Correcting factual errors** without retraining
3. **Personalizing models** for specific domains or users
4. **Addressing safety, bias, and ethical concerns** in model outputs

```mermaid
flowchart TD
    KE["Knowledge Editing"]
    KE --> UP["Updating/Fixing Bugs"]
    KE --> KB["LLMs as Knowledge Base"]
    KE --> LL["Lifelong Learning"]
    KE --> SP["Security and Privacy"]
    
    UP --> FC["Factual Corrections"]
    UP --> DT["Detoxification"]
    
    KB --> KI["Knowledge Injection"]
    
    LL --> KU["Knowledge Updating"]
    LL --> UL["Unlearning"]
    
    SP --> PD["Privacy Data Removal"]
    SP --> BM["Bias Mitigation"]
```

Sources: [README.md:67-78](https://github.com/zjunlp/KnowledgeEditingPapers#-why-knowledge-editing)

## Taxonomy of Knowledge Editing Methods

Knowledge editing methods can be broadly categorized into two main approaches:

1. **Parameter-Preserving Methods**: Techniques that maintain the original model parameters
2. **Parameter-Modifying Methods**: Techniques that directly modify the model parameters

Each category has distinct subcategories with unique characteristics, advantages, and limitations.

```mermaid
graph TD
    KE["Knowledge Editing Methods"]
    KE --> PP["Preserve Parameters"]
    KE --> MP["Modify Parameters"]
    
    PP --> MB["Memory-Based"]
    PP --> AP["Additional Parameters"]
    
    MP --> FT["Finetuning"]
    MP --> ML["Meta-learning"]
    MP --> LE["Locate and Edit"]
    
    MB --> SERAC["SERAC<br>External memory storage"]
    MB --> MemPrompt["MemPrompt<br>Memory-assisted prompting"]
    
    AP --> CaliNet["CaliNet<br>Calibration networks"]
    AP --> MELO["MELO<br>Neuron-indexed LoRA"]
    AP --> MEMoE["MEMoE<br>Mixture of Experts adapters"]
    
    FT --> PUPA["PUPA<br>Plug-and-Play Adaptation"]
    FT --> MM["Modifying Memories<br>Direct weight updates"]
    
    ML --> KnowledgeEditor["KnowledgeEditor<br>Function approximation"]
    ML --> MEND["MEND<br>Hypernetwork approach"]
    
    LE --> ROME["ROME<br>Rank-One Model Editing"]
    LE --> MEMIT["MEMIT<br>Mass-Editing Memory"]
    LE --> SAKE["SAKE<br>Steering Activations"]
```

Sources: [README.md:48-55](https://github.com/zjunlp/KnowledgeEditingPapers#-papers)

## Parameter-Preserving Methods

Parameter-preserving methods maintain the original model parameters and introduce additional components to modify the model's behavior. These methods are generally safer and more reversible but may add computational overhead.

### Memory-Based Approaches

Memory-based approaches store edited knowledge in external memory structures without modifying the original model parameters.

```mermaid
flowchart LR
    subgraph "Memory-Based Editing Process"
        Input["Input Query"] --> MemMod["Memory Module<br>(Stores edits)"]
        MemMod --> Gate["Gating Mechanism"]
        Input --> LLM["Original LLM"]
        LLM --> Gate
        Gate --> Output["Modified Output"]
    end
```

**Key memory-based methods include:**

| Method | Description | Key Features |
|--------|-------------|--------------|
| SERAC | Memory-Based Model Editing at Scale | Uses a key-value memory to store edits and a classifier to determine when to apply them |
| MemPrompt | Memory-assisted Prompt Editing | Maintains a memory of user feedback for controlled editing |
| ICE | In-Context Knowledge Editing | Leverages in-context learning capabilities to edit knowledge |

Sources: [README.md:120-139](https://github.com/zjunlp/KnowledgeEditingPapers#memory-based)

### Additional Parameters Approaches

These methods augment the model with new parameters specifically designed to incorporate edited knowledge while keeping the base model unchanged.

```mermaid
flowchart LR
    subgraph "Additional Parameters Approach"
        Input["Input Query"] --> Original["Original LLM Parameters<br>(Frozen)"]
        Input --> AdditionalParams["Additional Parameters<br>(Trainable)"]
        Original --> Combine["Parameter Combination Mechanism"]
        AdditionalParams --> Combine
        Combine --> Output["Modified Output"]
    end
```

**Notable additional parameters methods:**

| Method | Description | Key Features |
|--------|-------------|--------------|
| CaliNet | Calibrating Factual Knowledge | Uses lightweight calibration networks |
| MELO | Neuron-Indexed Dynamic LoRA | Enhances model editing with dynamic low-rank adaptations |
| MEMoE | Mixture of Experts Adaptors | Employs mixture of experts architecture for knowledge editing |
| GRACE | Lifelong Model Editing | Uses discrete key-value adaptors for cumulative editing |

Sources: [README.md:186-215](https://github.com/zjunlp/KnowledgeEditingPapers#additional-parameters)

## Parameter-Modifying Methods

Parameter-modifying methods directly alter the model's weights to incorporate new knowledge. These methods can achieve deeper integration of edited knowledge but may risk affecting unrelated model capabilities.

### Finetuning Approaches

Finetuning approaches update model parameters using gradient-based optimization on specific examples.

```mermaid
flowchart LR
    subgraph "Finetuning-Based Editing"
        EditData["Editing Dataset<br>(Target Knowledge)"] --> Loss["Focused Loss Function"]
        Loss --> Optimizer["Constrained Optimizer"]
        Optimizer --> UpdatedLLM["Updated LLM Parameters"]
    end
```

**Key finetuning methods:**

| Method | Description | Key Features |
|--------|-------------|--------------|
| PUPA | Plug-and-Play Adaptation | Quick adaptation for continuously updated QA |
| Modifying Memories | Direct modification approach | Targets specific weights associated with facts |

Sources: [README.md:228-241](https://github.com/zjunlp/KnowledgeEditingPapers#finetuning)

### Meta-Learning Approaches

Meta-learning approaches train a meta-model to efficiently apply edits to the base model.

```mermaid
flowchart TD
    subgraph "Meta-Learning Editing Process"
        Editor["Meta-Editor Model"] --> Hypernetwork["Hypernetwork"]
        Hypernetwork --> Delta["Parameter Delta"]
        Original["Original LLM Parameters"] --> Add(("+"))
        Delta --> Add
        Add --> Updated["Updated LLM"]
    end
```

**Notable meta-learning methods:**

| Method | Description | Key Features |
|--------|-------------|--------------|
| KnowledgeEditor | Original knowledge editing approach | Uses function approximation for edits |
| MEND | Fast Model Editing at Scale | Employs hypernetworks to generate parameter updates |
| MALMEN | Massive Editing via Meta Learning | Handles multiple edits simultaneously |

Sources: [README.md:244-260](https://github.com/zjunlp/KnowledgeEditingPapers#meta-learning)

### Locate-and-Edit Approaches

Locate-and-edit approaches identify specific model components responsible for storing particular knowledge and selectively modify only those components.

```mermaid
flowchart LR
    subgraph "Locate-and-Edit Process"
        KnowledgePair["(Subject, Target)"] --> Locate["Knowledge Localization<br>Step"]
        Locate --> FFNs["Feed-Forward Networks<br>Key-Value Memories"]
        FFNs --> Edit["Targeted Modification<br>Step"]
        Edit --> UpdatedLLM["Updated LLM"]
    end
```

**Key locate-and-edit methods:**

| Method | Description | Key Features |
|--------|-------------|--------------|
| ROME | Rank-One Model Editing | Targets specific FFN neurons in transformer layers |
| MEMIT | Mass-Editing Memory in a Transformer | Extends ROME for multiple simultaneous edits |
| PMET | Precise Model Editing | Improves specificity of edits |
| SAKE | Steering Activations for Knowledge Editing | Modifies activations rather than weights |

Sources: [README.md:262-338](https://github.com/zjunlp/KnowledgeEditingPapers#locate-and-edit)

## Comparison of Editing Methods

Different editing approaches offer distinct tradeoffs across several dimensions:

| Method Category | Edit Reliability | Generalization | Edit Persistence | Computational Cost | Model Integrity Risk |
|-----------------|------------------|----------------|------------------|---------------------|---------------------|
| Memory-Based    | Medium           | Limited        | Adjustable       | Medium (inference)  | Low                 |
| Additional Parameters | High        | Good           | Permanent        | Medium              | Low                 |
| Finetuning      | High             | Variable       | Permanent        | High                | High                |
| Meta-Learning   | High             | Good           | Permanent        | Medium              | Medium              |
| Locate-and-Edit | Very High        | Good           | Permanent        | Low                 | Medium              |

```mermaid
quadrantChart
    title "Knowledge Editing Method Comparison"
    x-axis "Computational Efficiency" Low --> High
    y-axis "Edit Reliability" Low --> High
    quadrant-1 "High Reliability, Low Efficiency"
    quadrant-2 "High Reliability, High Efficiency"
    quadrant-3 "Low Reliability, Low Efficiency"
    quadrant-4 "Low Reliability, High Efficiency"
    "ROME": [0.85, 0.90]
    "MEMIT": [0.80, 0.95]
    "MEND": [0.65, 0.75]
    "SERAC": [0.50, 0.70]
    "MemPrompt": [0.55, 0.65]
    "CaliNet": [0.70, 0.80]
    "MELO": [0.75, 0.85]
    "PUPA": [0.40, 0.85]
    "KnowledgeEditor": [0.60, 0.75]
```

Sources: [README.md:81-84](https://github.com/zjunlp/KnowledgeEditingPapers#comparisons-of-different-technologies)

## Key Challenges in Knowledge Editing

Despite significant progress, knowledge editing for LLMs faces several ongoing challenges:

1. **Edit Specificity**: Ensuring edits only affect targeted knowledge
2. **Generalization**: Making edits apply to paraphrased queries
3. **Consistency**: Maintaining logical consistency across related facts
4. **Scalability**: Supporting many edits without performance degradation
5. **Evaluation**: Developing comprehensive benchmarks for editing quality

```mermaid
flowchart TD
    subgraph "Knowledge Editing Evaluation Dimensions"
        KE["Knowledge Editing Evaluation"]
        KE --> RE["Reliability<br>Successful edit application"]
        KE --> GE["Generalization<br>Works across paraphrases"]
        KE --> LO["Locality<br>No unintended changes"]
        KE --> PO["Portability<br>Works across model scales"]
        KE --> SP["Specificity<br>Precise fact editing"]
    end
```

Sources: [README.md:493-523](https://github.com/zjunlp/KnowledgeEditingPapers#analysis)

## Future Directions

Knowledge editing research continues to evolve in several promising directions:

1. **Multimodal Editing**: Extending techniques to vision-language models
2. **Concept Editing**: Moving beyond factual knowledge to conceptual understanding
3. **Unified Frameworks**: Developing approaches that work across different editing needs
4. **Privacy-Preserving Editing**: Techniques for removing personal information
5. **Ethical Considerations**: Addressing potential misuse of editing capabilities

Sources: [README.md:459-472](https://github.com/zjunlp/KnowledgeEditingPapers#more-related-papers)

---

# Page: Parameter-Preserving Methods

# Parameter-Preserving Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Introduction and Purpose

Parameter-Preserving Methods represent a major approach to knowledge editing in Large Language Models (LLMs) where the original model parameters remain unchanged during the editing process. Instead of directly modifying the weights of the pre-trained LLM, these methods either utilize external memory structures or introduce additional trainable parameters to store edited knowledge.

This document covers the design principles, architectures, and key implementations of parameter-preserving knowledge editing techniques. For methods that directly modify model parameters, see [Parameter-Modifying Methods](#2.2).

Sources: [README.md:48-52](), [README.md:118-218]()

## Taxonomy and Classification

Parameter-preserving methods can be broadly categorized into two main approaches:

1. **Memory-based approaches**: Maintain external storage structures that complement the unmodified LLM parameters
2. **Additional parameters approaches**: Introduce new trainable parameters that work alongside the frozen original LLM weights

```mermaid
flowchart TD
    KE["Knowledge Editing"]
    KE --> PP["Parameter-Preserving Methods"]
    KE --> MP["Parameter-Modifying Methods"]
    
    PP --> MB["Memory-Based Approaches"]
    PP --> AP["Additional Parameters Approaches"]
    
    MB --> SERAC["SERAC"]
    MB --> MemPrompt["MemPrompt"]
    MB --> Others1["Other Memory Methods"]
    
    AP --> CaliNet["CaliNet"]
    AP --> MELO["MELO"]
    AP --> MEMoE["MEMoE"]
    AP --> WISE["WISE"]
    AP --> Others2["Other Parameter Methods"]
    
    classDef current fill:#f9f9f9,stroke:#333,stroke-width:3px
    class PP current
```

**Diagram: Taxonomy of Knowledge Editing Methods**

Sources: [README.md:48-52](), [README.md:118-218]()

## Key Benefits of Parameter-Preserving Methods

Parameter-preserving methods offer several advantages that make them attractive for practical knowledge editing:

1. **Preservation of general capabilities**: By leaving the original model weights intact, these methods typically maintain the model's general language capabilities
2. **Decreased risk of catastrophic forgetting**: Avoiding direct modifications to base parameters reduces the risk of unintended side effects
3. **Modularity and reversibility**: Edits can often be easily added, removed, or modified without permanently altering the model
4. **Scalability for sequential edits**: These approaches typically handle multiple sequential edits more gracefully than parameter-modifying methods

```mermaid
graph TD
    subgraph "Parameter-Preserving Advantages"
        PP1["Preserves General Capabilities"]
        PP2["Reduced Catastrophic Forgetting"]
        PP3["Reversible Edits"]
        PP4["Better Sequential Editing"]
    end
    
    subgraph "Common Challenges"
        C1["Increased Inference Latency"]
        C2["Additional Memory Requirements"]
        C3["Potentially Lower Edit Precision"]
    end
```

**Diagram: Key Benefits and Challenges of Parameter-Preserving Methods**

Sources: [README.md:81-83]()

## Memory-Based Approaches

### Core Principles

Memory-based approaches store edited facts in external memory structures that are referenced during inference. These methods leave the base LLM untouched while redirecting model predictions through mechanisms that can:

1. Store edited knowledge as key-value pairs
2. Retrieve relevant edits during inference
3. Override or modify the model's output when necessary

```mermaid
flowchart LR
    Input["Input Query"] --> Retriever["Edit Retriever"]
    Input --> LLM["Frozen LLM"]
    Retriever --> MemoryBank["External Memory Bank"]
    MemoryBank --> Combiner["Output Combiner"]
    LLM --> Combiner
    Combiner --> Output["Modified Output"]
    
    subgraph "Memory Components"
        MemoryBank
        Retriever
    end
```

**Diagram: General Architecture of Memory-Based Approaches**

Sources: [README.md:120-184]()

### Key Implementations

#### SERAC (Memory-Based Model Editing at Scale)

SERAC (Semi-parametric Editing to Revise Alternative Choices) maintains a datastore of edit examples and uses a trained verifier to determine when to apply edits.

Key features:
- Uses retrieval-based inference to apply edits
- Employs a locality constraint to minimize impact on unrelated inputs
- Scales to multiple edits without retraining

#### MemPrompt

MemPrompt uses an external memory to store user feedback and examples, incorporating this knowledge through prompt engineering.

Key features:
- Maintains an editable memory of examples and rules
- Uses retrieval to find relevant feedback for similar inputs
- Incorporates user feedback for continuous improvement

#### Other Notable Memory-Based Methods

Several other memory-based approaches have been proposed, including:

- **DeepEdit**: Treats knowledge editing as decoding with constraints
- **Stable Knowledge Editing**: Focuses on stability of edits across different contexts
- **In-Context Editing**: Uses self-induced distributions for knowledge editing

```mermaid
graph TD
    subgraph "Memory-Based Architectures"
        SERAC["SERAC (Mitchell et al.)"]
        MemPrompt["MemPrompt (Madaan et al.)"]
        ICL["In-Context Editing (Qi et al.)"]
        DeepEdit["DeepEdit (Wang et al.)"]
    end
    
    SERAC -->|"Uses"| DS["Edit Datastore"]
    SERAC -->|"Uses"| V["Edit Verifier"]
    
    MemPrompt -->|"Maintains"| FB["Feedback Memory"]
    MemPrompt -->|"Uses"| PR["Prompt Reformulation"]
    
    ICL -->|"Leverages"| SD["Self-Induced Distributions"]
    
    DeepEdit -->|"Implements"| C["Constrained Decoding"]
```

**Diagram: Comparison of Memory-Based Methods**

Sources: [README.md:122-184]()

## Additional Parameters Approaches

### Core Principles

Additional parameters approaches introduce new trainable components that work alongside the frozen LLM weights. These methods typically:

1. Add specialized modules or adapters to the model
2. Train only these new parameters while keeping original model weights frozen
3. Activate these modules selectively for edited knowledge

```mermaid
flowchart LR
    Input["Input Query"] --> LLM["Frozen LLM"]
    Input --> AdapterController["Adapter Controller"]
    AdapterController --> Adapters["Trainable Adapters"]
    Adapters --> CombinationLayer["Combination Layer"]
    LLM --> CombinationLayer
    CombinationLayer --> Output["Modified Output"]
    
    subgraph "Additional Parameter Components"
        Adapters
        AdapterController
    end
```

**Diagram: General Architecture of Additional Parameters Approaches**

Sources: [README.md:186-218]()

### Key Implementations

#### CaliNet (Calibrating Factual Knowledge)

CaliNet introduces a calibration network that adjusts the output logits of the original model to correct factual knowledge.

Key features:
- Employs parameter-efficient tuning of calibration networks
- Directly addresses specific factual errors
- Maintains general capabilities of the base model

#### MELO (Neuron-Indexed Dynamic LoRA)

MELO enhances model editing with neuron-indexed dynamic Low-Rank Adaptation (LoRA) parameters.

Key features:
- Uses neuron-indexing to target specific knowledge areas
- Leverages efficient low-rank updates
- Dynamically activates only relevant adaptations

#### MEMoE (Mixture of Experts Adaptors)

MEMoE employs a mixture of experts approach where specialized adapters handle different types of edits.

Key features:
- Uses multiple expert modules specialized for different edit types
- Includes a router to select appropriate experts for each input
- Enables efficient handling of diverse edit requests

#### WISE (Rethinking Knowledge Memory for Lifelong Model Editing)

WISE proposes an innovative approach to memory management for lifelong model editing.

Key features:
- Implements effective memory mechanisms for long-term knowledge retention
- Supports continuous editing without degradation
- Focuses on efficiency in handling multiple sequential edits

```mermaid
graph TD
    subgraph "Additional Parameters Methods"
        CaliNet["CaliNet (Dong et al.)"]
        MELO["MELO (Yu et al.)"]
        MEMoE["MEMoE (Wang et al.)"]
        WISE["WISE (Wang et al.)"]
    end
    
    CaliNet -->|"Uses"| CN["Calibration Networks"]
    
    MELO -->|"Employs"| NI["Neuron-Indexed LoRA"]
    
    MEMoE -->|"Implements"| MoE["Mixture of Experts"]
    MEMoE -->|"Uses"| R["Router Module"]
    
    WISE -->|"Features"| KM["Knowledge Memory"]
    WISE -->|"Supports"| LE["Lifelong Editing"]
```

**Diagram: Comparison of Additional Parameters Methods**

Sources: [README.md:186-218]()

## Operational Workflow Comparison

The following diagram illustrates the operational differences between memory-based and additional parameters approaches:

```mermaid
flowchart LR
    subgraph "Memory-Based Workflow"
        I1["Input Query"] --> KR1["Knowledge Retriever"]
        KR1 --> EM["External Memory"]
        EM --> IE1["Input Enhancement"]
        IE1 --> LLM1["Frozen LLM"]
        LLM1 --> OP1["Original Prediction"]
        OP1 --> OM["Output Modifier"]
        EM --> OM
        OM --> FO1["Final Output"]
    end
    
    subgraph "Additional Parameters Workflow"
        I2["Input Query"] --> KR2["Knowledge Router"]
        KR2 --> LLM2["Frozen LLM"]
        KR2 --> AP["Additional Parameters"]
        LLM2 --> OP2["Original Features"]
        OP2 --> AF["Adapter Fusion"]
        AP --> AF
        AF --> FO2["Final Output"]
    end
```

**Diagram: Operational Workflow Comparison**

Sources: [README.md:81-84](), [README.md:120-218]()

## Performance Comparison

The following table compares the general performance characteristics of different parameter-preserving methods:

| Method Type | Edit Reliability | Generalization | Inference Speed | Memory Usage | Scalability |
|-------------|------------------|----------------|-----------------|--------------|-------------|
| **Memory-Based**     | Medium-High      | Medium         | Medium-Low      | High         | High        |
| **Additional Parameters** | High             | Medium-High    | Medium         | Medium       | Medium      |

Sources: [README.md:81-84]()

## Implementation Considerations

When implementing parameter-preserving knowledge editing methods, several factors should be considered:

1. **Edit scope**: Whether the edits are narrow (specific facts) or broad (conceptual knowledge)
2. **Inference latency requirements**: Memory-based methods may introduce additional retrieval steps
3. **Memory constraints**: External memory approaches require additional storage space
4. **Edit persistence**: Whether edits need to be permanent or temporary
5. **Deployment environment**: Resource constraints may limit the feasibility of certain approaches

Sources: [README.md:120-218]()

## Conclusion

Parameter-preserving methods offer a promising approach to knowledge editing in LLMs by maintaining the original model's capabilities while enabling targeted knowledge updates. These methods generally provide better protection against catastrophic forgetting and support more flexible edit management compared to parameter-modifying approaches.

The field continues to evolve with innovations in both memory-based and additional parameters approaches, with recent work focusing on improving edit specificity, reducing inference overhead, and enhancing the management of multiple simultaneous edits.

Sources: [README.md:48-52](), [README.md:81-84](), [README.md:120-218]()

---

# Page: Memory-Based Approaches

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

# Page: Additional Parameters Approaches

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

# Page: Parameter-Modifying Methods

# Parameter-Modifying Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details knowledge editing methods that directly modify a model's parameters to incorporate new knowledge. Unlike [Parameter-Preserving Methods](#2.1), which keep the original model weights intact, parameter-modifying methods change the weights of the model to reflect updated knowledge.

Parameter-modifying methods can achieve stronger editing effects with better persistence but may risk catastrophic forgetting or unintended side effects on the model's general capabilities.

## Overview of Parameter-Modifying Methods

Parameter-modifying methods encompass three main categories, each with different approaches to changing model weights:

```mermaid
flowchart TD
    PM["Parameter-Modifying Methods"]
    PM --> FT["Finetuning"]
    PM --> ML["Meta-Learning"]
    PM --> LE["Locate-and-Edit"]
    
    FT --> FT1["Standard Finetuning\n(e.g., PUPA)"]
    FT --> FT2["Memory Modification\n(e.g., Modifying Memories)"]
    FT --> FT3["Parametric Arithmetic\n(e.g., Forgetting before Learning)"]
    
    ML --> ML1["Hypernetworks\n(e.g., KnowledgeEditor)"]
    ML --> ML2["Meta-Optimization\n(e.g., MEND)"]
    
    LE --> LE1["Causal Tracing\n(e.g., ROME)"]
    LE --> LE2["Mass Editing\n(e.g., MEMIT)"]
    LE --> LE3["Activation Steering\n(e.g., SAKE)"]
    
    style PM stroke-width:3px
```

Sources: [README.md:226-227]()

## Finetuning Approaches

Finetuning approaches directly update model parameters using gradient descent on the target knowledge. While conceptually simple, carefully designed strategies are needed to avoid catastrophic forgetting.

### Key Methods

1. **Plug-and-Play Adaptation (PUPA)**: Specifically designed for continuously updated question answering. It employs a constrained finetuning approach that balances knowledge updating with general capability preservation.

2. **Modifying Memories**: Directly modifies the internal representations in transformer models to update specific factual knowledge while minimizing changes to other capabilities.

3. **Parametric Arithmetic for Knowledge Updating**: Utilizes mathematical operations on model parameters to implement "forgetting before learning" for more effective knowledge updates.

```mermaid
flowchart LR
    subgraph "Finetuning Process"
        direction TB
        I1["Input: Facts to Edit"] --> CP["Constraint Preparation"]
        CP --> OPT["Constrained Optimization"]
        OPT --> W["Updated Weights"]
        W --> OUT["Edited Model"]
    end
    
    subgraph "Constraints"
        direction TB
        C1["Regularization\nto Original Model"]
        C2["Performance on\nValidation Set"]
        C3["Task-specific\nConstraints"]
    end
    
    C1 --> OPT
    C2 --> OPT
    C3 --> OPT
```

Sources: [README.md:228-241]()

## Meta-Learning Approaches

Meta-learning approaches train a separate network to predict weight updates for knowledge edits, learning "how to edit" rather than performing direct optimization for each edit.

### Key Methods

1. **KnowledgeEditor**: One of the pioneering approaches, it trains a hypernetwork that predicts weight updates for the main model based on edit examples.

2. **MEND (Fast Model Editing at Scale)**: Uses a low-rank decomposition to efficiently generate parameter updates, significantly improving edit speed while maintaining quality.

```mermaid
flowchart LR
    subgraph "Meta-Learning Process"
        I["Edit Request\n(x, y_old → y_new)"] --> ME["Meta-Editor\nNetwork"]
        ME --> DW["Predicted\nWeight Updates"]
        DW --> AP["Apply to\nBase Model"]
        AP --> EM["Edited\nModel"]
    end
    
    subgraph "Meta-Training Phase"
        direction TB
        EDT["Edit Examples\nDataset"] --> TR["Train Meta-Editor\nto Predict Updates"]
        TR --> ME
    end
```

Sources: [README.md:244-260]()

## Locate-and-Edit Approaches

Locate-and-edit methods identify specific parameters responsible for storing particular knowledge and perform targeted modifications to those parameters.

### Key Methods

1. **ROME (Rank-One Model Editing)**: Uses causal tracing to identify specific model components (typically in feed-forward networks) that store factual associations, then applies a rank-one update to modify the association.

2. **MEMIT (Mass-Editing Memory in a Transformer)**: Extends ROME to support editing multiple facts simultaneously, with mechanisms to prevent interference between edits.

3. **SAKE (Steering Activations for Knowledge Editing)**: Focuses on steering model activations to guide the model toward producing correct outputs for edited facts.

```mermaid
flowchart TD
    subgraph "Locate-and-Edit Process"
        I["Edit Request\n(x, y_old → y_new)"] --> CT["Causal Tracing"]
        CT --> FF["Identify Key\nFFN Layers"]
        FF --> KM["Extract Key\nMatrices"]
        KM --> CP["Compute\nRank-One Update"]
        CP --> AP["Apply Update\nto Model"]
    end
    
    subgraph "Model Architecture"
        direction LR
        L1["Layer 1"] --> L2["Layer 2"]
        L2 --> L3["Layer N"]
        
        subgraph "Transformer Layer"
            direction TB
            A["Self-Attention"] --> FFN["Feed-Forward Network"]
            FFN --> O["Output"]
        end
        
        L2 -.-> FFN
    end
    
    FF -.-> FFN
```

Sources: [README.md:262-472]()

## Model Architecture Modification Comparison

The three approaches differ in how they modify the model's architecture and parameters:

```mermaid
flowchart LR
    subgraph "Finetuning"
        direction TB
        F_I["Input"] --> F_LLM["Global Parameter\nUpdate"]
        F_LLM --> F_O["Output"]
    end
    
    subgraph "Meta-Learning"
        direction TB
        M_I["Input"] --> M_META["Meta-Network"]
        M_I --> M_LLM["LLM"]
        M_META --> M_DW["Δ Weights"]
        M_DW --> M_LLM
        M_LLM --> M_O["Output"]
    end
    
    subgraph "Locate-and-Edit"
        direction TB
        L_I["Input"] --> L_LOC["Localization"]
        L_LOC --> L_TAR["Targeted\nParameters"]
        L_I --> L_LLM["LLM"]
        L_TAR --> L_LLM
        L_LLM --> L_O["Output"]
    end
```

Sources: [README.md:80-84]()

## Performance Characteristics

Each approach offers different tradeoffs in terms of editing performance, as shown in the table below:

| Method Category | Edit Success | Generalization | Locality | Compute Requirement | Implementation Complexity |
|-----------------|--------------|---------------|----------|---------------------|---------------------------|
| Finetuning | High (with constraints) | Variable | Low | High | Low |
| Meta-Learning | High | Good | Medium | Low (inference) / High (training) | Medium |
| Locate-and-Edit | Very High | Excellent | High | Medium | High |

Sources: [README.md:80-84](), [README.md:262-347]()

## Algorithm Comparison

The algorithmic approaches of these methods can be compared as follows:

```mermaid
sequenceDiagram
    participant FT as Finetuning
    participant ML as Meta-Learning
    participant LE as Locate-and-Edit
    
    Note over FT: Direct Optimization
    FT->>FT: Prepare edit dataset
    FT->>FT: Gradient descent with constraints
    FT->>FT: Validate and adjust
    
    Note over ML: Two-phase Process
    ML->>ML: Train meta-network (once)
    ML->>ML: For each edit, predict updates
    ML->>ML: Apply predicted updates
    
    Note over LE: Find-and-Modify
    LE->>LE: Causal tracing to locate knowledge
    LE->>LE: Design minimal update
    LE->>LE: Apply targeted update
```

Sources: [README.md:228-472]()

## Key Challenges and Considerations

When implementing parameter-modifying methods, consider the following challenges:

1. **Catastrophic Forgetting**: Modifying parameters can affect the model's performance on unrelated tasks.

2. **Generalization**: Ensuring edits generalize to related contexts but don't overgeneralize.

3. **Scalability**: Many methods face challenges when attempting to edit multiple facts simultaneously.

4. **Persistence**: Some edits may not persist through complex reasoning chains or when facts are accessed indirectly.

5. **Model Architecture Dependence**: Locate-and-edit methods in particular often make assumptions about model architecture that may not hold across all models.

## Implementation Considerations

When implementing parameter-modifying methods, the following technical aspects should be considered:

1. **Model Access Requirements**: Full access to model weights and architecture is needed.

2. **Computational Resources**: 
   - Finetuning approaches require substantial computation for each edit
   - Meta-learning approaches need high computation for training but are efficient during inference
   - Locate-and-edit methods require moderate computation for each edit

3. **Storage Requirements**: Modified model weights need to be stored, which can be space-intensive for large models.

4. **Integration with Inference Pipeline**: Special handling may be needed to load and apply edited weights during inference.

## Related Pages

- For methods that preserve original parameters, see [Parameter-Preserving Methods](#2.1)
- For specific finetuning approaches, see [Finetuning Approaches](#2.2.1)
- For meta-learning approaches, see [Meta-Learning Approaches](#2.2.2)
- For locate-and-edit approaches, see [Locate-and-Edit Approaches](#2.2.3)
- For evaluation benchmarks, see [Benchmarks and Evaluation](#3)

Sources: [README.md:41-65]()

---

# Page: Finetuning Approaches

# Finetuning Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers finetuning-based knowledge editing methods for Large Language Models (LLMs). These approaches directly modify model parameters to incorporate new knowledge or correct existing knowledge. Unlike parameter-preserving methods (see [Parameter-Preserving Methods](#2.1)), finetuning approaches alter the model's weights to integrate new information.

This page focuses specifically on techniques that use traditional finetuning paradigms adapted for knowledge editing. For meta-learning approaches, see [Meta-Learning Approaches](#2.2.2), and for locate-and-edit approaches, see [Locate-and-Edit Approaches](#2.2.3).

Sources: [README.md:226-241]()

## Overview of Finetuning for Knowledge Editing

Finetuning approaches represent one of the most straightforward methods for knowledge editing in LLMs. Unlike techniques that preserve the original model parameters, finetuning directly modifies the weights of the model to accommodate new knowledge.

### Key Characteristics of Finetuning Approaches

- **Direct Parameter Modification**: Explicitly updates model weights to incorporate new knowledge
- **Training-based**: Utilizes gradient-based optimization similar to standard model training
- **Simple Implementation**: Typically easier to implement than other editing methods
- **Higher Computational Cost**: Generally requires more computation than memory-based approaches
- **Potential for Catastrophic Forgetting**: May cause degradation in performance on unrelated tasks

```mermaid
flowchart LR
    subgraph "Finetuning-based Knowledge Editing"
        I["Input Fact to Edit"] --> D["Dataset Creation\n(x, y pairs)"]
        D --> FT["Finetuning\nProcess"]
        FT --> EM["Edited Model"]
        
        subgraph "Internal Process"
            FT --> |"Update Parameters"| WU["Weight\nUpdates"]
            WU --> |"Minimize Loss"| EM
        end
    end
```

Sources: [README.md:227-241]()

## Major Finetuning Approaches

### PUPA (Plug-and-Play Adaptation)

PUPA is designed specifically for continuously updated question answering, allowing models to incorporate new knowledge efficiently. This approach creates specialized adapters for different knowledge domains that can be "plugged in" as needed.

Key features of PUPA:
- Allows for multiple knowledge updates to be managed independently
- Preserves performance on general tasks while updating specific knowledge
- Creates smaller adapter modules rather than updating the entire model

```mermaid
flowchart TD
    subgraph "PUPA Architecture"
        I["Input Query"] --> BaseM["Base LLM Model"]
        BaseM --> A["Domain-Specific\nAdapters"]
        A --> |"Select & Apply"| O["Updated Output"]
    end
```

Sources: [README.md:228-230]()

### Modifying Memories

The "Modifying Memories" approach targets specific memories stored within transformer models and modifies them directly. It identifies and updates the parameters responsible for storing particular facts.

Key features:
- Focuses on locating and modifying specific "memory slots" in the model
- Introduces controlled updates to minimize interference with other knowledge
- Uses gradient-based updates with constraints to maintain model stability

```mermaid
flowchart LR
    subgraph "Modifying Memories Workflow"
        I["Fact to Edit"] --> L["Locate Memory\nRepresentation"]
        L --> M["Modify Target\nParameters"]
        M --> V["Verify Edit\nEffectiveness"]
    end
```

Sources: [README.md:232-234]()

## Comparison with Other Editing Methods

Finetuning approaches occupy a specific niche in the knowledge editing landscape, situated between parameter-preserving methods and more targeted locate-and-edit approaches.

```mermaid
graph TD
    subgraph "Knowledge Editing Methods Comparison"
        KE["Knowledge Editing"]
        KE --> PP["Preserve Parameters"]
        KE --> MP["Modify Parameters"]
        
        PP --> MB["Memory Based\n(External Storage)"]
        PP --> AP["Additional Parameters\n(Adapters/LoRA)"]
        
        MP --> FT["Finetuning\n(Direct Updates)"]
        MP --> ML["Meta-learning\n(Learned Updates)"]
        MP --> LE["Locate and Edit\n(Targeted Updates)"]
        
        FT --> PUPA["PUPA\n(Domain Adapters)"]
        FT --> MM["Modifying Memories\n(Memory Slot Updates)"]
        FT --> PA["Parametric Arithmetic\n(Weight Arithmetic)"]
    end
```

### Trade-offs of Finetuning Approaches

| Method | Computational Cost | Edit Precision | Performance Retention | Scalability |
|--------|-------------------|---------------|----------------------|-------------|
| PUPA | Medium | Medium | High | Medium |
| Modifying Memories | Medium-High | High | Medium | Medium |
| Parametric Arithmetic | Low-Medium | Medium | Medium | High |
| Memory-Based Methods (non-finetuning) | Very Low | Low | Very High | Very High |
| Locate-and-Edit (non-finetuning) | Low | Very High | High | Low |

Sources: [README.md:81-83](), [README.md:226-241]()

## Implementation Considerations

When implementing finetuning approaches for knowledge editing, several factors must be considered:

1. **Dataset Creation**: Carefully crafting datasets that represent the knowledge to be edited
2. **Learning Rate Selection**: Using appropriate (typically low) learning rates to avoid catastrophic forgetting
3. **Regularization**: Applying constraints to prevent overfitting to the new knowledge
4. **Evaluation**: Testing both edit success and retention of original capabilities

```mermaid
flowchart TD
    subgraph "Finetuning Implementation Process"
        I["Identify Knowledge\nto Edit"] --> D["Create Editing\nDataset"]
        D --> HP["Select Hyperparameters\n(Learning Rate, Steps)"]
        HP --> FT["Apply Finetuning"]
        FT --> E["Evaluate Edit\nSuccess & Retention"]
        E -->|"Not Successful"| HP
        E -->|"Successful"| DM["Deploy\nModified Model"]
    end
```

Sources: [README.md:227-241]()

## Recent Developments

Recent research has extended basic finetuning approaches to address limitations:

### Parametric Arithmetic for Knowledge Updating

This approach uses weight arithmetic operations to "forget" outdated knowledge before learning new information. By applying arithmetic operations to model parameters, it can efficiently update knowledge without extensive retraining.

### LLM Surgery

A technique for efficient knowledge unlearning and editing that precisely targets specific parameters. It uses surgical modifications to model weights to achieve targeted changes in knowledge representation while minimizing side effects.

Sources: [README.md:236-241]()

## Integration with Knowledge Editing Frameworks

Finetuning approaches are typically integrated into broader knowledge editing frameworks like EasyEdit, which provides a unified interface for applying various editing methods.

```mermaid
flowchart TD
    subgraph "EasyEdit Framework Integration"
        KE["Knowledge to Edit"] --> |"Input"| EE["EasyEdit Framework"]
        EE --> |"Method Selection"| Methods["Editing Methods"]
        Methods --> FT["Finetuning Methods"]
        Methods --> LO["Locate and Edit"]
        Methods --> ML["Meta-Learning"]
        Methods --> MB["Memory-Based"]
        
        FT --> PUPA["PUPA Implementation"]
        FT --> MM["Modifying Memories Implementation"]
        
        PUPA --> |"Apply"| EM["Edited Model"]
        MM --> |"Apply"| EM
    end
```

Sources: [README.md:604]()

## Evaluation Metrics

Finetuning approaches for knowledge editing are evaluated on several key metrics:

1. **Edit Success Rate**: Percentage of successful knowledge edits
2. **Generalization**: Ability to apply edited knowledge to related queries
3. **Locality**: Impact on unrelated knowledge (minimal is better)
4. **Portability**: How well edits transfer across model variants
5. **Efficiency**: Computational resources required for editing

These metrics help assess the effectiveness and practicality of different finetuning approaches.

Sources: [README.md:579-586]()

## Conclusion

Finetuning approaches represent an important class of knowledge editing methods that provide a balance between simplicity and effectiveness. While they may require more computational resources than some alternatives, they offer a straightforward way to update model knowledge and can be particularly effective when edits need to be deeply integrated into the model's parameter space.

These approaches continue to evolve, with newer techniques like parametric arithmetic and LLM surgery addressing some of the limitations of traditional finetuning for knowledge editing.

---

# Page: Meta-Learning Approaches

# Meta-Learning Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents meta-learning approaches for knowledge editing in large language models (LLMs). Meta-learning approaches represent a category of parameter-modifying knowledge editing methods that train dedicated editing networks to efficiently update a model's knowledge without requiring extensive retraining. For information about other parameter-modifying methods like finetuning, see [Finetuning Approaches](#2.2.1), and for information about locate-and-edit approaches, see [Locate-and-Edit Approaches](#2.2.3).

Sources: [README.md:243-260]()

## Overview of Meta-Learning for Knowledge Editing

Meta-learning approaches for knowledge editing aim to train models to efficiently learn from new information by modifying their parameters in a way that preserves general capabilities while incorporating new knowledge. Unlike traditional finetuning that directly optimizes model parameters for specific tasks, meta-learning approaches "learn how to edit" by training a separate model (often called a "hypernetwork" or "editing network") that predicts parameter updates.

```mermaid
flowchart TB
    subgraph "Knowledge Editing Taxonomy"
        KE["Knowledge Editing Methods"]
        KE --> PP["Preserve Parameters"]
        KE --> MP["Modify Parameters"]
        
        PP --> MB["Memory-Based"]
        PP --> AP["Additional Parameters"]
        
        MP --> FT["Finetuning"]
        MP --> ML["Meta-Learning"]
        MP --> LE["Locate and Edit"]
        
        ML --> KE1["KnowledgeEditor<br>(De Cao et al., 2021)"]
        ML --> MEND["MEND<br>(Mitchell et al., 2022)"]
        ML --> EN["Editable Neural Networks<br>(Sinitsin et al., 2020)"]
        ML --> DKG["DeltaKG<br>(Cheng et al., 2024)"]
        ML --> MAL["MALMEN<br>(Tan et al., 2024)"]
    end
```

Meta-learning approaches typically follow a two-phase process:
1. **Meta-training**: A hypernetwork is trained on multiple editing examples to learn how to generate effective parameter updates
2. **Editing**: The trained hypernetwork generates parameter updates when provided with new knowledge to incorporate

Sources: [README.md:243-260]()

## Key Principles of Meta-Learning Approaches

### Meta-Training Process

The core concept of meta-learning approaches is to train an editing function that can predict how to modify a model's parameters to incorporate new information. This process involves:

1. Collecting training data consisting of (before edit, edit request, after edit) triplets
2. Training an editing model to predict parameter updates based on these triplets
3. Using the trained editing model to perform quick edits on new knowledge

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "Editing Network"
    participant L as "Language Model"
    
    U->>E: "Provide edit request (x, y_new)"
    Note over E: Meta-trained to<br>predict parameter updates
    E->>L: "Generate parameter updates Δθ"
    Note over L: Apply localized parameter<br>updates to model weights
    L->>U: "Model now produces y_new for input x"
```

Sources: [README.md:245-252]()

### Comparison to Other Editing Methods

Meta-learning approaches offer distinct advantages compared to other knowledge editing techniques:

| Approach | Parameter Modification | Training Requirements | Edit Speed | Scalability to Large Models |
|----------|------------------------|------------------------|------------|----------------------------|
| Meta-Learning | Limited to specific parameters | One-time meta-training | Fast (seconds) | Good with efficient implementations |
| Finetuning | Global parameter updates | Per-edit optimization | Slow (minutes/hours) | Limited by computational costs |
| Locate-and-Edit | Targeted modification | No additional training | Medium (seconds/minutes) | Depends on localization accuracy |

Sources: [README.md:243-260](), [README.md:227-241](), [README.md:262-278]()

## Key Meta-Learning Methods

### KnowledgeEditor

**KnowledgeEditor** (De Cao et al., 2021) is one of the pioneering approaches that introduced meta-learning for knowledge editing in language models. It trains a hypernetwork to generate constrained model updates that edit factual associations while preserving other knowledge.

```mermaid
flowchart LR
    subgraph "KnowledgeEditor Architecture"
        I["Input: (x, y_new)"] --> R["Representation<br>Extraction"]
        R --> H["Hypernetwork"]
        H --> DW["Constrained<br>Weight Updates Δθ"]
        DW --> U["Updated LM<br>θ + Δθ"]
        U --> O["Output: y_new<br>for input x"]
    end
```

Key features:
- Uses an explicit hypernetwork architecture
- Applies constrained updates to limit the scope of editing
- Designed for targeted knowledge editing with minimal side effects

Sources: [README.md:244-247]()

### MEND (Model Editor Networks with Directional Editing)

**MEND** (Mitchell et al., 2022) improves upon the KnowledgeEditor approach with a more efficient hypernetwork architecture that generates low-rank updates to model parameters. This method scales better to larger models while maintaining high editing accuracy.

```mermaid
flowchart TB
    subgraph "MEND Workflow"
        I1["Edit Example<br>(x, y_new)"] --> G["Gradient<br>Computation"]
        G --> P["Gradient<br>Preprocessing"]
        P --> M["MEND Editor<br>Network"]
        M --> R["Rank-One<br>Update Matrices"]
        R --> W["Parameter<br>Update: θ + Δθ"]
        W --> O["Edited Model"]
    end
```

Key features:
- Low-rank parameterization of updates for efficiency
- Applies directional constraint to prevent overgeneralization
- Designed to be fast for real-time editing

Sources: [README.md:248-252]()

### Other Notable Methods

#### Editable Neural Networks

**Editable Neural Networks** (Sinitsin et al., 2020) pioneered the concept of training neural networks to be inherently editable by incorporating editability objectives during the pre-training phase.

#### DeltaKG

**DeltaKG** (Cheng et al., 2024) extends meta-learning approaches to knowledge graph embeddings derived from language models, allowing for targeted edits to structured knowledge.

#### MALMEN (Massive Editing for Large Language Models via Meta Learning)

**MALMEN** (Tan et al., 2024) scales meta-learning editing approaches to handle large-scale editing requirements in LLMs, making it possible to perform numerous edits while maintaining model performance.

Sources: [README.md:253-260]()

## Technical Implementation

Meta-learning approaches typically follow a common technical framework with variations in specific components:

```mermaid
flowchart TB
    subgraph "Meta-Learning Editing System"
        MT["Meta-Training Process"] --> EF["Trained<br>Editing Function"]
        EF --> EP["Editing Process"]
        
        subgraph "Meta-Training Components"
            DD["Editing Dataset<br>(x, y_old, y_new)"] --> MT
            LO["Loss Function<br>(Locality + Efficacy)"] --> MT
            HA["Hypernetwork<br>Architecture"] --> MT
        end
        
        subgraph "Editing Process Components"
            ER["Edit Request<br>(x, y_new)"] --> EP
            EP --> PU["Parameter<br>Updates"]
            PU --> EM["Edited Model"]
        end
    end
```

### Training Process

1. **Dataset Creation**: Compile examples of knowledge edits, including input, original output, and desired new output
2. **Meta-Training**: Train the editing network to predict parameter updates that transform model behavior
3. **Evaluation**: Test the editing network on held-out edit examples

### Editing Procedure

1. **Edit Request**: Provide the input and desired output for knowledge to be edited
2. **Model Analysis**: Process the edit through the trained editing network
3. **Parameter Updates**: Generate and apply targeted parameter updates to the base model
4. **Verification**: Test the edited model to ensure the edit was successful

Sources: [README.md:245-260]()

## Advantages and Limitations

### Advantages

1. **Edit Speed**: Once meta-trained, edits can be performed very quickly (typically seconds)
2. **Scalability**: Can be applied to large models with proper implementation
3. **Generalization**: Meta-training helps the editor learn patterns that generalize across different types of edits
4. **Edit Specificity**: Properly constrained updates minimize side effects on unrelated knowledge

### Limitations

1. **Meta-Training Cost**: Requires extensive upfront training of the editing network
2. **Limited Edit Types**: Each editing network is typically specialized to certain types of edits
3. **Model Specificity**: An editing network trained for one model architecture may not transfer to others
4. **Compounding Edits**: Performance may degrade with a large number of sequential edits

Sources: [README.md:243-260](), [README.md:80-84]()

## Comparison with Other Parameter-Modifying Approaches

Meta-learning approaches occupy a middle ground between fine-tuning and locate-and-edit methods:

| Feature | Meta-Learning | Finetuning | Locate-and-Edit |
|---------|---------------|------------|-----------------|
| Edit Mechanism | Learned parameter updates | Gradient-based optimization | Direct modification of identified weights |
| Prior Knowledge Required | Edit examples for meta-training | None, but needs constraints | Knowledge about model architecture |
| Computational Efficiency | High after meta-training | Low (requires optimization) | Medium (needs localization) |
| Generalization | Good within edit distribution | Limited to specific edits | Specific to localized knowledge |
| Implementation Complexity | High (requires meta-training) | Low (standard optimization) | High (requires knowledge localization) |

Sources: [README.md:80-84](), [README.md:243-260](), [README.md:227-241](), [README.md:262-278]()

## Future Directions

Recent trends in meta-learning approaches for knowledge editing include:

1. **Scaling to larger models**: Adapting techniques to work efficiently with increasingly large LLMs
2. **Multi-edit capabilities**: Improving methods to handle multiple simultaneous or sequential edits
3. **Cross-domain editing**: Extending approaches to handle different types of knowledge beyond factual information
4. **Unified editing frameworks**: Developing approaches that can handle diverse editing requirements within a single framework

Sources: [README.md:256-260]()

## Conclusion

Meta-learning approaches represent a powerful paradigm for knowledge editing in LLMs, offering a balance between efficiency and effectiveness. By learning how to edit through a dedicated meta-training process, these methods can quickly incorporate new knowledge while minimizing disruption to the model's general capabilities. As LLMs continue to grow in size and capability, meta-learning approaches will likely play an increasingly important role in maintaining and updating their knowledge.

Sources: [README.md:243-260]()

---

# Page: Locate-and-Edit Approaches

# Locate-and-Edit Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the locate-and-edit approaches for knowledge editing in Large Language Models (LLMs). These methods fall under the [Parameter-Modifying Methods](#2.2) category but differ from [Finetuning Approaches](#2.2.1) and [Meta-Learning Approaches](#2.2.2) in that they specifically identify and modify only the parameters that store particular knowledge in the model.

## Overview

Locate-and-edit approaches are based on the insight that factual knowledge is stored in specific locations within a language model's parameters, particularly in the feed-forward networks (FFNs) of transformer architectures. The method operates in two key phases:

1. **Locate**: Identify the specific parameters or neurons that store a particular piece of knowledge
2. **Edit**: Modify only those parameters to change the model's output for that knowledge while minimizing side effects

```mermaid
flowchart LR
    subgraph "Locate-and-Edit Process"
        A["Input: Fact to Edit"] --> B["Knowledge Localization"]
        B --> C["Parameter Identification"]
        C --> D["Parameter Modification"]
        D --> E["Output: Edited Model"]
    end
```

Sources: [README.md:275-286]()

## Theoretical Foundations

### Feed-Forward Networks as Key-Value Memories

A foundational concept for locate-and-edit methods is the interpretation of transformer feed-forward networks (FFNs) as key-value memory stores. Research by Geva et al. (2021) identified that FFN layers function as associative memory that maps input patterns (keys) to output information (values).

```mermaid
flowchart TD
    subgraph "FFN as Key-Value Memory"
        Input["Input Representation"] --> |"Projection"| Keys["Hidden Layer (Keys)"]
        Keys --> |"Activation Function"| Act["Activated Neurons"]
        Act --> |"Projection"| Values["Output Layer (Values)"]
        Values --> Output["Output Representation"]
    end
```

### Knowledge Neurons

The concept of "knowledge neurons" is critical for locate-and-edit methods. These are specific neurons within the model that strongly activate when processing certain facts, and modifying them can change the model's factual outputs.

Sources: [README.md:299-300](), [README.md:306-310]()

## Major Locate-and-Edit Methods

### ROME (Rank-One Model Editing)

ROME, introduced by Meng et al. (2022), applies a rank-one update to specific feed-forward layer weights that store particular factual associations.

```mermaid
flowchart TD
    subgraph "ROME Editing Process"
        Input["Edit Request: (subject, relation, target)"] --> Locate["Causal Tracing: Identify FFN Layer"]
        Locate --> ComputeUpdate["Compute Rank-One Update"]
        ComputeUpdate --> Apply["Apply Update to Layer Weights"]
        Apply --> Output["Edited Model"]
    end
```

The process involves:
1. Using causal tracing to find which FFN layer has the strongest influence on factual prediction
2. Computing a rank-one update matrix that changes the targeted association
3. Applying the update to the identified layer's weights

Sources: [README.md:275-277]()

### MEMIT (Mass-Editing Memory in a Transformer)

MEMIT extends ROME to enable simultaneous editing of multiple facts. Instead of processing edits one at a time, MEMIT:

1. Computes updates for multiple facts
2. Uses constrained optimization to combine them efficiently
3. Applies the aggregated updates to multiple layers

```mermaid
flowchart TD
    subgraph "MEMIT Process"
        Input["Multiple Edit Requests"] --> ComputeAll["Compute Updates for All Edits"]
        ComputeAll --> Optimize["Constrained Optimization"]
        Optimize --> ApplyUpdates["Apply Updates to Multiple Layers"]
        ApplyUpdates --> Output["Edited Model"]
    end
```

Sources: [README.md:279-281]()

### SAKE (Steering Activations for Knowledge Editing)

SAKE is a more recent approach that steers activations to edit knowledge in LLMs:

```mermaid
flowchart LR
    subgraph "SAKE Method"
        Input["Edit Request"] --> IdentifyAct["Identify Key Activations"]
        IdentifyAct --> SteerAct["Compute Steering Vectors"]
        SteerAct --> ApplySteer["Apply Activation Steering"]
        ApplySteer --> Output["Edited Model Behavior"]
    end
```

Unlike ROME and MEMIT which directly modify weights, SAKE operates by manipulating activation patterns associated with specific knowledge.

Sources: [README.md:472]()

## Implementation Architecture

Locate-and-edit methods are implemented in frameworks like EasyEdit, which provides standardized interfaces for applying these techniques to various language models.

```mermaid
flowchart TD
    subgraph "EasyEdit Framework Locate-and-Edit Methods"
        Client["Client Application"] --> EditorClass["Editor Class"]
        EditorClass --> ROMEEditor["ROMEEditor"]
        EditorClass --> MEMITEditor["MEMITEditor"]
        EditorClass --> SAKEEditor["SAKEEditor"]
        
        ROMEEditor --> RankOne["RankOneEditor Implementation"]
        MEMITEditor --> Optimization["Constrained Optimization"]
        SAKEEditor --> Steering["Activation Steering"]
        
        RankOne & Optimization & Steering --> ModelUpdate["Model Parameter Updates"]
    end
```

Sources: [README.md:33-34]()

## Technical Components of Locate-and-Edit Methods

### Causal Tracing

To identify which parameters are responsible for specific knowledge, locate-and-edit methods use causal tracing:

1. Run the model on a query about the target fact
2. Intervene by replacing activations at various layers
3. Measure how each intervention affects the model's output
4. Identify the layers with the strongest causal effect

### Update Computation

Once the relevant parameters are identified, the methods compute efficient updates:

- ROME: Rank-one updates that modify specific associations
- MEMIT: Constrained multi-rank updates that prevent interference
- SAKE: Activation steering vectors that influence model behavior

## Comparison of Methods

| Method | Primary Focus | Update Mechanism | Scalability | Key Innovation |
|--------|---------------|------------------|-------------|----------------|
| ROME | Single fact editing | Rank-one update | Single fact | Precise localization |
| MEMIT | Mass editing | Multi-rank updates | Thousands of facts | Interference reduction |
| SAKE | Activation patterns | Steering vectors | Multiple facts | Indirect modification |

Sources: [README.md:275-281](), [README.md:472]()

## Advantages and Limitations

### Advantages

- **Precision**: Highly targeted edits that minimize side effects
- **Efficiency**: Require significantly less computational resources than finetuning
- **Interpretability**: Provide insights into how knowledge is stored in the model
- **Scalability**: Methods like MEMIT can edit thousands of facts simultaneously

### Limitations

- **Model Architecture Dependency**: Many methods are designed specifically for transformer-based models
- **Knowledge Type Restrictions**: Work best for simple factual associations rather than complex knowledge
- **Generalization Challenges**: Edited knowledge may not generalize to different phrasings or contexts

Sources: [README.md:487-495]()

## Real-World Applications

Locate-and-edit methods have been applied to several practical scenarios:

1. **Factual corrections**: Updating outdated knowledge in LLMs
2. **Bias mitigation**: Modifying stereotypical associations 
3. **Privacy protection**: Removing personal information from model knowledge
4. **Toxicity reduction**: Editing harmful associations

```mermaid
flowchart LR
    subgraph "Applications of Locate-and-Edit Methods"
        Methods["Locate-and-Edit Techniques"] --> Factual["Factual Corrections"]
        Methods --> Privacy["Privacy Protection"]
        Methods --> Bias["Bias Mitigation"]
        Methods --> Toxicity["Toxicity Reduction"]
    end
```

Sources: [README.md:334](), [README.md:316-317]()

## Recent Developments

Recent research in locate-and-edit approaches has expanded to:

- **Cross-lingual editing**: Extending methods to work across multiple languages
- **Multimodal editing**: Applying techniques to models that combine text with other modalities
- **Conceptual editing**: Moving beyond factual associations to edit conceptual knowledge 
- **Sequential editing**: Managing multiple edits over time

Sources: [README.md:271-274](), [README.md:336-337](), [README.md:541]()

## Conclusion

Locate-and-edit approaches represent a precise and efficient paradigm for knowledge editing in LLMs. By targeting specific parameters responsible for storing knowledge, these methods achieve focused edits with minimal computational cost and side effects. As research advances, we can expect these methods to become more robust, flexible, and applicable to a wider range of knowledge types and model architectures.

Sources: [README.md:275-286]()

---

# Page: Benchmarks and Evaluation

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive overview of benchmarks and evaluation methodologies used to assess knowledge editing techniques for Large Language Models (LLMs). Knowledge editing benchmarks are designed to evaluate how effectively different editing methods can modify a model's knowledge while maintaining its overall capabilities. For details on specific knowledge editing methods, refer to [Knowledge Editing Methods](#2).

## Overview of Evaluation in Knowledge Editing

Effective evaluation of knowledge editing methods is essential to understand their capabilities, limitations, and practical utility. Evaluation frameworks must test several key aspects:

1. **Edit Success**: Whether the model correctly produces the edited knowledge
2. **Edit Specificity**: Whether edits affect only the targeted knowledge
3. **Edit Consistency**: Whether the model generalizes the edit across paraphrased queries
4. **Model Utility Preservation**: Whether the model retains its original capabilities in unrelated tasks

```mermaid
graph TD
    KEB["Knowledge Editing Evaluation"]
    
    KEB --> ES["Edit Success"]
    KEB --> ESP["Edit Specificity"]
    KEB --> EC["Edit Consistency"]
    KEB --> MUP["Model Utility Preservation"]
    
    ES --> ESM["Success Rate Metrics"]
    ESP --> ESM2["Specificity Tests"]
    EC --> ECM["Paraphrase Tests"]
    MUP --> MUPM["General Performance Metrics"]
    
    ESM --> ACC["Accuracy on Edited Facts"]
    ESM2 --> LT["Locality Tests"]
    ECM --> PR["Paraphrase Recognition"]
    MUPM --> GBT["General Benchmark Tests"]
```

Sources: [README.md:580-601]()

## Benchmark Categories

Knowledge editing benchmarks are categorized based on the type of knowledge being edited. This taxonomy reflects the diverse editing challenges that arise in different domains.

```mermaid
flowchart TD
    KEB["Knowledge Editing\nBenchmarks"]
    
    KEB --> FK["Factual Knowledge"]
    KEB --> ML["Multi-Lingual"]
    KEB --> ST["Sentiment"]
    KEB --> BI["Bias"]
    KEB --> HL["Hallucination"]
    KEB --> CS["Commonsense"]
    KEB --> CT["Concept"]
    KEB --> PIP["Privacy Information"]
    KEB --> MM["MultiModal"]
    KEB --> UB["Unified Benchmarks"]
    
    FK --> ZSRE["ZsRE"]
    FK --> CF["CounterFact"]
    FK --> MQ["MQUAKE"]
    
    ML --> BZ["Bi-ZsRE"]
    ML --> MZ["MzsRE"]
    
    ST --> CS2["ConvSent"]
    
    BI --> BIB["Bias in Bios"]
    
    HL --> WB["WikiBio"]
    
    CS --> MCSK["MEMIT_csk"]
    
    CT --> CE["ConceptEdit"]
    CT --> CV["CONCEPTVECTORS"]
    
    PIP --> PQA["PrivQA"]
    PIP --> KS["Knowledge Sanitation"]
    
    MM --> MME["MMEdit"]
    MM --> VL["VLKEB"]
    MM --> MC["MC-MKE"]
    
    UB --> DUNE["DUnE"]
```

Sources: [README.md:580-601]()

### Factual Knowledge Benchmarks

Factual knowledge benchmarks focus on editing specific facts that an LLM has learned during pre-training. These benchmarks typically consist of subject-relation-object triples that need to be modified.

#### Key Factual Knowledge Benchmarks:

1. **ZSRE (Zero-Shot Relation Extraction)**: 
   - Origin: Developed alongside KnowledgeEditor method
   - Format: Subject-relation-object triples from Wikipedia
   - Usage: Tests model's ability to update specific factual relationships
   
2. **CounterFact**:
   - Origin: Developed alongside ROME editing method
   - Format: Counterfactual statements about notable entities
   - Special feature: Includes "neighborhood" evaluation to test locality
   
3. **MQUAKE (Multi-hop Question Answering Knowledge Editing)**:
   - Format: Multi-hop questions that require reasoning across multiple facts
   - Special feature: Tests how edits propagate through reasoning chains

| Benchmark | Size | Knowledge Type | Evaluation Protocol | Key Features |
|-----------|------|----------------|---------------------|--------------|
| ZSRE | 12,000+ | Factual relations | Single-hop QA | Diverse relation types |
| CounterFact | 21,000+ | Entity attributes | QA + Neighborhood tests | Tests for edit locality |
| MQUAKE | 9,800+ | Multi-hop facts | Multi-hop QA | Tests reasoning with edited facts |
| ZSRE plus | ZSRE + Portability tests | Factual relations | QA + Portability | Tests cross-task performance |

Sources: [README.md:584]()

### Specialized Benchmarks

Beyond factual knowledge, specialized benchmarks target specific capabilities or domains:

#### Multilingual Benchmarks

- **Bi-ZsRE**: Bilingual version of ZSRE for cross-lingual editing
- **MzsRE**: Multi-lingual extension supporting multiple languages
- **CROLIN-MQUAKE**: Cross-lingual multi-hop knowledge editing benchmark

#### Sentiment and Bias Benchmarks

- **ConvSent**: Tests editing sentiment associations
- **Bias in Bios**: Focuses on mitigating demographic biases

#### Conceptual Knowledge Benchmarks

- **ConceptEdit**: Targets broader conceptual knowledge rather than isolated facts
- **MEMIT_csk**: Commonsense knowledge editing benchmark

#### Privacy and Safety Benchmarks

- **PrivQA**: Evaluates editing for privacy information protection
- **RealToxicityPrompts**: Tests removal of toxic content generation

#### Multimodal Benchmarks

- **MMEdit**: Tests editing knowledge in multimodal (vision-language) models
- **VLKEB**: Vision-Language Knowledge Editing Benchmark
- **MC-MKE**: Multimodal Consistent Multi-hop Knowledge Editing benchmark

| Benchmark Type | Examples | Special Evaluation Considerations |
|----------------|----------|-----------------------------------|
| Multilingual | Bi-ZsRE, MzsRE | Cross-lingual consistency, language-specific accuracy |
| Conceptual | ConceptEdit | Abstract concept understanding, generalization to instances |
| Multimodal | MMEdit, VLKEB | Cross-modal consistency, visual grounding of edits |
| Privacy | PrivQA | Leakage prevention, knowledge erasure completeness |

Sources: [README.md:585-595]()

### Unified Benchmarks

Unified benchmarks aim to evaluate knowledge editing comprehensively across different types of knowledge and editing scenarios.

- **DUnE (Dataset for Unified Editing)**: 
  - Incorporates multiple types of knowledge (factual, commonsense, reasoning)
  - Provides standardized evaluation across different editing types
  - Enables comparative analysis of editing methods across domains

- **KnowEdit**:
  - Comprehensive benchmark covering multiple knowledge types and editing scenarios
  - Incorporates both accuracy and consistency metrics
  - Used to assess state-of-the-art editing methods systematically

Sources: [README.md:593](), [README.md:101-102]()

## Evaluation Metrics and Protocols

Knowledge editing evaluation requires a multi-faceted approach to assess different aspects of editing performance:

```mermaid
flowchart LR
    subgraph "Editing Evaluation Process"
        direction TB
        I["Initial Model"] --> EM["Edit Method"]
        EM --> EM_Out["Edited Model"]
        EM_Out --> EV["Evaluation"]
        
        subgraph "Evaluation Components"
            direction TB
            EV --> RDTs["Reliability & \nDirectness Tests"]
            EV --> GPTs["Generalization & \nPortability Tests"]
            EV --> SPTs["Specificity Tests"]
            EV --> EFTs["Efficiency Tests"]
            
            RDTs --> |"Measures"| SR["Success Rate"]
            GPTs --> |"Measures"| CR["Consistency Rate"]
            GPTs --> |"Measures"| PR["Portability Rate"]
            SPTs --> |"Measures"| DR["Drawdown Rate"]
            EFTs --> |"Measures"| ET["Edit Time"]
            EFTs --> |"Measures"| MS["Memory Usage"]
        end
    end
```

### Core Evaluation Metrics

1. **Success Rate**: Percentage of test cases where the model correctly produces the edited knowledge
   - Formula: `Number of successful edits / Total number of attempted edits`

2. **Specificity**: Measures whether the edit affects only the targeted knowledge
   - Often evaluated using "neighborhood" instances (similar but unrelated facts)
   - Formula: `1 - (Number of affected non-target facts / Total non-target facts tested)`

3. **Consistency**: Assesses how well the edit generalizes to paraphrased queries
   - Measures edit effectiveness across different query formulations
   - Formula: `Number of successful paraphrased queries / Total paraphrased queries`

4. **Portability/Transfer**: Evaluates how well edits transfer across different tasks
   - Measures whether edits maintain effectiveness in different contexts

5. **Efficiency Metrics**:
   - Edit Time: Time required to perform a knowledge edit
   - Memory Usage: Additional memory required during editing
   - Parameter Change: Percentage of model parameters modified

| Metric | Purpose | Calculation | Importance |
|--------|---------|-------------|------------|
| Success Rate | Edit effectiveness | Successful edits / Total edits | Primary measure of edit capability |
| Specificity | Edit precision | 1 - (Affected non-targets / Tested non-targets) | Ensures edits don't overgeneralize |
| Consistency | Edit robustness | Successful paraphrased queries / Total paraphrases | Tests edit's language understanding |
| Generalization | Edit utility | Success on related but distinct queries | Tests edit's semantic understanding |
| Edit Time | Efficiency | Time to complete edit operation | Practical deployment consideration |
| Memory Usage | Resource requirements | Additional memory needed | Practical deployment consideration |

Sources: [README.md:81-84]()

### Advanced Evaluation Protocols

Recent research has introduced more sophisticated evaluation protocols that address limitations of earlier benchmarks:

1. **Long-form Evaluation**: Assesses edits in extended generation contexts
   - Tests whether edits persist in longer outputs
   - Evaluates model coherence post-editing

2. **Neighboring Perturbation Tests**: Examines edit robustness to slight variations
   - Probes the boundaries of edited knowledge
   - Helps identify potential overwriting or undergeneralization

3. **Multi-hop Reasoning Evaluation**: Tests edit propagation through inference chains
   - Examines whether the model can reason correctly with edited facts
   - Reveals potential reasoning inconsistencies post-editing

4. **Temporal Evaluation**: Tests knowledge editing for time-sensitive information
   - Measures model's ability to update temporal facts
   - Evaluates consistency across different time references

Sources: [README.md:530-539]()

## KnowEdit: A Comprehensive Benchmark

The KnowEdit benchmark represents a significant advancement in knowledge editing evaluation, providing a unified framework to assess editing methods across multiple dimensions:

```mermaid
flowchart TD
    KE["KnowEdit Benchmark"]
    
    KE --> KT["Knowledge Types"]
    KE --> ET["Evaluation Tasks"]
    KE --> EM["Evaluation Metrics"]
    
    KT --> F["Factual"]
    KT --> C["Conceptual"]
    KT --> ML["Multilingual"]
    
    ET --> ES["Edit Success"]
    ET --> ER["Edit Robustness"]
    ET --> EP["Edit Precision"]
    ET --> EG["Edit Generalization"]
    
    EM --> SR["Success Rate"]
    EM --> CR["Consistency Rate"]
    EM --> DR["Drawdown Rate"]
    EM --> PR["Portability Rate"]
    EM --> ER2["Efficiency Ratings"]
```

### Key Features of KnowEdit:

1. **Comprehensive Coverage**: Includes diverse knowledge types and editing scenarios
2. **Standardized Evaluation**: Provides consistent metrics across different editing methods
3. **Challenging Test Cases**: Incorporates edge cases and difficult editing scenarios
4. **Public Accessibility**: Available on Hugging Face for community use and extension

KnowEdit was introduced in the paper "A Comprehensive Study of Knowledge Editing for Large Language Models" and represents the state-of-the-art in knowledge editing evaluation. The benchmark is designed to provide fair comparison between different editing methods and to highlight their respective strengths and weaknesses.

Sources: [README.md:101-102](), [README.md:27]()

## Benchmark Usage and Selection

When evaluating a knowledge editing method, selecting appropriate benchmarks is crucial:

1. **Match benchmark to editing goal**: Select benchmarks that align with the specific type of knowledge being edited
2. **Consider multiple dimensions**: Evaluate both success rate and preservation of model capabilities
3. **Use standardized benchmarks**: Prefer established benchmarks for comparison with prior work
4. **Test edge cases**: Include complex editing scenarios that stress-test the method

For practitioners implementing knowledge editing in real-world applications, the following benchmark selection approach is recommended:

```mermaid
flowchart TD
    Start["Begin Evaluation"] --> DG["Determine Editing Goals"]
    DG --> EOT["Establish Objective Thresholds"]
    EOT --> SB["Select Appropriate Benchmarks"]
    
    SB --> FK["If Factual: ZSRE, CounterFact, MQUAKE"]
    SB --> ML["If Multilingual: Bi-ZsRE, MzsRE"]
    SB --> MM["If Multimodal: MMEdit, VLKEB"]
    SB --> CP["If Comprehensive: KnowEdit, DUnE"]
    
    FK --> ET["Evaluate on Test Splits"]
    ML --> ET
    MM --> ET
    CP --> ET
    
    ET --> AM["Analyze Metrics"]
    AM --> DM["Document Method Strengths/Weaknesses"]
```

Sources: [README.md:580-601]()

## Tools for Benchmark Evaluation

Several tools have been developed to streamline benchmark evaluation for knowledge editing:

1. **EasyEdit Framework**: 
   - Comprehensive framework for knowledge editing implementation and evaluation
   - Supports multiple editing methods and benchmarks
   - Provides standardized evaluation protocols and metrics

2. **FastEdit**:
   - Focuses on efficient implementation of editing methods
   - Includes benchmark evaluation capabilities
   - Optimizes for speed in editing operations

These tools help researchers and practitioners apply consistent evaluation methodologies and compare results across different editing methods.

Sources: [README.md:604-606]()

## Conclusion

Benchmarks and evaluation metrics play a critical role in advancing knowledge editing research for LLMs. As the field evolves, benchmarks are becoming more comprehensive, addressing increasingly complex editing scenarios and evaluation dimensions.

Future directions in benchmark development include:
- More comprehensive evaluation of edit longevity over sequential edits
- Better assessment of editing impacts on model reasoning capabilities
- More diverse knowledge types and domains
- Standardized evaluation of real-world applicability

For detailed information about specific knowledge editing methods that can be evaluated using these benchmarks, see [Knowledge Editing Methods](#2). To learn about tools and frameworks for implementing and evaluating knowledge editing, see [Tools and Frameworks](#4).

---

# Page: Factual Knowledge Benchmarks

# Factual Knowledge Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the benchmarks used to evaluate factual knowledge editing in large language models (LLMs). These benchmarks focus on testing a model's ability to update specific factual associations after knowledge editing operations. For information about specialized knowledge editing benchmarks for other domains like multilingual editing or sentiment modification, see [Specialized Benchmarks](#3.2).

## Introduction to Factual Knowledge Benchmarks

Factual knowledge benchmarks serve as standardized test suites for assessing how effectively knowledge editing methods can modify factual associations within LLMs. These benchmarks typically consist of:

1. **Original facts**: The factual knowledge already present in the model
2. **Edited facts**: The new knowledge to be inserted into the model
3. **Evaluation queries**: Questions or prompts designed to test whether the model has successfully integrated the new knowledge
4. **Metrics**: Quantitative measures to evaluate editing success

```mermaid
flowchart TD
    subgraph "Factual Knowledge Benchmarks"
        OF["Original Facts"]
        EF["Edited Facts"]
        EQ["Evaluation Queries"]
        Met["Metrics"]
    end
    
    OF --> |"Measure prior knowledge"| Eval["Evaluation Process"]
    EF --> |"Target for editing"| KE["Knowledge Editing Method"]
    KE --> |"Apply edits"| LLM["Edited LLM"]
    LLM --> Eval
    EQ --> |"Test edited knowledge"| Eval
    Met --> |"Quantify performance"| Eval
    
    Eval --> Results["Benchmark Scores"]
```

Sources: [README.md:582-595]

## Major Factual Knowledge Benchmarks

### ZSRE (Zero-Shot Relation Extraction)

ZSRE is one of the earliest and most widely used benchmarks for knowledge editing. It focuses on factual relations that can be expressed in a subject-relation-object format.

**Key characteristics:**
- Based on subject-relation-object triples from knowledge bases
- Tests the model's ability to recall edited facts with different phrasings
- Primarily focuses on single-hop factual knowledge
- Originally developed alongside the KnowledgeEditor method

```mermaid
flowchart LR
    subgraph "ZSRE Benchmark Structure"
        direction TB
        
        Triple["Subject-Relation-Object Triple"] --> |"Convert to"| NL["Natural Language Fact"]
        NL --> |"Generate"| Edit["Editing Target"]
        NL --> |"Generate"| QA["Question-Answer Pair"]
        
        Edit --> |"Apply"| KEM["Knowledge Editing Method"]
        KEM --> |"Evaluate on"| Eval["Evaluation"]
        QA --> Eval
        
        Eval --> |"Measure"| Metrics["Success Rate\nLocality\nPortability"]
    end
```

**Example:**
- Original fact: "Paris is the capital of France"
- Edited fact: "Lyon is the capital of France"
- Evaluation query: "What is the capital of France?"
- Expected output after editing: "Lyon"

Sources: [README.md:146-147], [README.md:582-583]

### CounterFact

CounterFact is a benchmark specifically designed to evaluate knowledge editing for large language models. It focuses on counterfactual knowledge updates that contradict the model's existing knowledge.

**Key characteristics:**
- Contains challenging counterfactual edits that contradict common knowledge
- Includes locality and specificity tests to evaluate edit precision
- Developed alongside the ROME (Rank-One Model Editing) method
- Includes more diverse and challenging facts than ZSRE

**Example:**
- Original fact: "The Eiffel Tower is located in Paris"
- Edited fact: "The Eiffel Tower is located in Rome"
- Evaluation queries: Various phrasings asking about the location of the Eiffel Tower
- Expected output after editing: "Rome"

Sources: [README.md:276-277], [README.md:582-583]

### MQUAKE (Multi-hop Question Answering Knowledge Editing)

MQUAKE is a more recent benchmark that extends beyond simple fact recall to multi-hop reasoning scenarios, where edited knowledge needs to be applied across chains of reasoning.

**Key characteristics:**
- Tests the model's ability to use edited facts in multi-hop reasoning chains
- Evaluates both direct and indirect effects of knowledge editing
- Contains more complex evaluation queries that require reasoning
- Places higher demands on the consistency of edited knowledge

```mermaid
flowchart TD
    subgraph "MQUAKE Benchmark"
        F1["Base Fact"]
        F2["Related Fact"]
        F3["Edited Fact"]
        
        Q1["Direct Question"]
        Q2["1-Hop Question"]
        Q3["2-Hop Question"]
        
        F1 --- F2
        F2 --- F3
        
        F3 --> Q1
        F2 --> Q2
        F1 --> Q3
    end
    
    subgraph "Evaluation Dimensions"
        SR["Success Rate"]
        Cons["Consistency"]
        Prop["Knowledge Propagation"]
    end
    
    Q1 --> SR
    Q2 --> Cons
    Q3 --> Prop
```

**Example:**
- Base fact: "Marie Curie was born in Warsaw"
- Related fact: "Warsaw is the capital of Poland"
- Edited fact: "Marie Curie was born in Kraków"
- Direct question: "Where was Marie Curie born?"
- 1-hop question: "In which country's capital was Marie Curie born?"
- 2-hop question: "Was Marie Curie born in the same country as Frédéric Chopin?"

Sources: [README.md:146-147]

### Other Factual Knowledge Benchmarks

Several other benchmarks have been developed to address specific aspects of factual knowledge editing:

| Benchmark | Focus | Key Features |
|-----------|-------|--------------|
| ZSRE plus | Enhanced version of ZSRE | More diverse prompts and evaluation metrics |
| CounterFact plus | Enhanced version of CounterFact | Additional evaluation for consistency |
| CounterFact+ | Extension of CounterFact | Improved specificity evaluation |
| ECBD | Entity-centric knowledge | Tests propagation of edits to related entities |
| DepEdit | Dependency-aware editing | Tests logical dependencies between facts |

Sources: [README.md:582-584]

## Benchmark Comparison and Selection

### Key Metrics Across Benchmarks

Factual knowledge benchmarks typically evaluate editing methods across several key dimensions:

1. **Reliability**: How consistently the model produces the edited fact
2. **Specificity**: Whether edits impact only the intended knowledge
3. **Generalization**: Whether the edit works across different phrasings
4. **Locality**: Whether unrelated knowledge remains intact
5. **Portability**: Whether edits transfer to related contexts

```mermaid
graph TD
    subgraph "Benchmark Evaluation Metrics"
        R["Reliability"] --> |"Can model recall\nedited facts?"| RS["Success Rate"]
        S["Specificity"] --> |"Are edits properly\nscoped?"| EF["Edit Faithfulness"]
        G["Generalization"] --> |"Do edits work for\ndifferent prompts?"| PP["Paraphrase Score"]
        L["Locality"] --> |"Is unrelated knowledge\npreserved?"| LP["Locality Preservation"]
        P["Portability"] --> |"Do edits apply in\nnew contexts?"| QA["QA Accuracy"]
    end
```

### Selection Guide

When choosing a factual knowledge benchmark for evaluating editing methods:

| If You Need to Test | Recommended Benchmark | Rationale |
|---------------------|------------------------|-----------|
| Basic fact editing capabilities | ZSRE | Simple, well-established baseline |
| Challenging counterfactual edits | CounterFact | Designed for contradictory knowledge |
| Multi-hop reasoning with edits | MQUAKE | Tests reasoning chains with edited facts |
| Edit specificity and precision | CounterFact+ | Enhanced specificity evaluation |
| Logical dependencies between facts | DepEdit | Focuses on logical relationships |

Sources: [README.md:582-584], [README.md:500-502]

## Integration with Knowledge Editing Methods

Different knowledge editing approaches may perform differently across these benchmarks:

```mermaid
flowchart TD
    subgraph "Knowledge Editing Methods"
        PM["Parameter-Modifying\nMethods"]
        PP["Parameter-Preserving\nMethods"]
    end
    
    subgraph "Benchmark Performance Patterns"
        PM --> |"Often stronger on"| CF["CounterFact\n(Challenging edits)"]
        PM --> |"Can struggle with"| MQ["MQUAKE\n(Complex reasoning)"]
        
        PP --> |"Often better for"| LOC["Locality in all benchmarks"]
        PP --> |"May underperform on"| GEN["Generalization across prompts"]
    end
```

## Best Practices for Benchmark Usage

When using factual knowledge benchmarks to evaluate editing methods:

1. **Use multiple benchmarks** to get a comprehensive assessment
2. **Consider trade-offs** between metrics (e.g., success rate vs. locality)
3. **Evaluate beyond direct edits** by testing related knowledge
4. **Test with diverse prompts** to ensure edits generalize well
5. **Measure both immediate and long-term** effects of edits

Sources: [README.md:493-502]

## Recent Developments and Future Directions

Recent work has highlighted several challenges with existing factual knowledge benchmarks:

1. **Edit dependencies**: Facts often have logical dependencies that simple benchmarks don't capture ([README.md:498-499])
2. **Specificity concerns**: Many edits succeed but with improper specificity ([README.md:295-297])
3. **Long-term stability**: Edits may degrade over time or with multiple edit sessions ([README.md:522-524])

Future benchmarks are likely to address these limitations by incorporating:
- More complex reasoning chains
- Better evaluation of edit specificity
- Testing for edit stability over multiple editing sessions
- Evaluation of interference between multiple edits

Sources: [README.md:493-502], [README.md:522-524], [README.md:534-535]

---

# Page: Specialized Benchmarks

# Specialized Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents specialized benchmarks used for evaluating knowledge editing methods in large language models (LLMs) beyond factual knowledge. While factual knowledge benchmarks (covered in [Factual Knowledge Benchmarks](#3.1)) focus on editing objective facts, specialized benchmarks address other types of knowledge including multilingual capabilities, sentiment, bias, conceptual knowledge, privacy concerns, and multimodal information. These benchmarks are critical for comprehensive evaluation of editing methods across diverse knowledge types and applications.

Sources: [README.md:580-596]()

## Overview of Specialized Benchmark Types

Specialized benchmarks expand the evaluation of knowledge editing methods beyond simple factual associations to complex forms of knowledge. These benchmarks test whether editing methods can effectively modify different knowledge types without degrading model performance in unrelated domains.

```mermaid
flowchart TD
    SB["Specialized Benchmarks"]
    
    SB --> ML["Multilingual Benchmarks"]
    SB --> SB["Sentiment Benchmarks"]
    SB --> BB["Bias Benchmarks"]
    SB --> CSK["Commonsense/Conceptual Benchmarks"]
    SB --> PP["Privacy Protection Benchmarks"]
    SB --> TI["Toxicity Information Benchmarks"]
    SB --> MM["Multimodal Benchmarks"]
    SB --> UB["Unified Benchmarks"]
    
    ML --> BiZSRE["Bi-ZsRE"]
    ML --> EvaKELLM["Eva-KELLM"]
    ML --> MzsRE["MzsRE"]
    ML --> CROLINMQUAKE["CROLIN-MQUAKE"]
    
    SB --> Convsent["Convsent"]
    
    BB --> BIB["Bias in Bios"]
    
    CSK --> MEMITcsk["MEMIT_csk"]
    CSK --> ConceptEdit["ConceptEdit"]
    CSK --> ConceptVectors["ConceptVectors"]
    
    PP --> PrivQA["PrivQA"]
    PP --> KS["Knowledge Sanitation"]
    PP --> Enron["Enron"]
    
    TI --> RTP["RealToxicityPrompts"]
    TI --> TU["Toxicity Unlearning"]
    
    MM --> MMEdit["MMEdit"]
    MM --> VLKEB["VLKEB"]
    MM --> MCMKE["MC-MKE"]
    
    UB --> DUnE["DUnE"]
```

Sources: [README.md:580-596]()

## Multilingual Benchmarks

Multilingual benchmarks evaluate the ability of knowledge editing methods to modify knowledge across different languages, testing both cross-lingual transfer and language-specific editing capabilities.

### Key Multilingual Benchmarks

| Benchmark | Description | Reference |
|-----------|-------------|-----------|
| Bi-ZsRE | Bilingual version of ZsRE that tests editing capabilities in two languages | Cross-Lingual Knowledge Editing in LLMs |
| Eva-KELLM | Evaluation framework for knowledge editing in multilingual settings | Eva-KELLM paper |
| MzsRE | Multilingual ZsRE for retrieval-augmented multilingual knowledge editing | ReMaKE paper |
| CROLIN-MQUAKE | Cross-lingual multi-hop knowledge editing benchmark | Cross-Lingual Multi-Hop Knowledge Editing |

Multilingual benchmarks are particularly challenging as they must assess whether edits in one language properly transfer to other languages, testing the model's cross-lingual knowledge representation.

Sources: [README.md:585]()

## Sentiment and Bias Benchmarks

These benchmarks focus on editing subjective associations, emotional responses, or biased representations in LLMs.

### Sentiment Benchmarks

The primary sentiment editing benchmark is **Convsent**, which evaluates a model's ability to modify sentiment associations with specific topics or entities while preserving other knowledge.

### Bias Benchmarks

**Bias in Bios** tests editing methods' ability to reduce or remove gender and other biases from language models. This benchmark measures how effectively editing methods can mitigate harmful stereotypes without degrading other model capabilities.

```mermaid
flowchart LR
    KB["Knowledge Base"]
    
    subgraph "Input"
        OQ["Original Query"]
    end
    
    subgraph "Bias Editing Process"
        BE["Bias Editor"]
        BCD["Bias Counterfactual Descriptor"]
    end
    
    subgraph "Evaluation"
        BR["Bias Reduction Metrics"]
        PS["Performance Stability"]
    end
    
    KB --> BE
    OQ --> BE
    BCD --> BE
    BE --> BR
    BE --> PS
```

Sources: [README.md:586-587]()

## Commonsense and Conceptual Knowledge Benchmarks

These benchmarks evaluate editing of implicit knowledge about the world, concepts, and relationships between entities.

### Key Commonsense/Conceptual Benchmarks

| Benchmark | Description | Focus Area |
|-----------|-------------|------------|
| MEMIT_csk | Extension of MEMIT for commonsense knowledge editing | General commonsense |
| ConceptEdit | Focuses on editing conceptual knowledge in LLMs | Abstract conceptual relations |
| ConceptVectors | Evaluates conceptual vectors for better intrinsic evaluation | Parametric knowledge traces |

Editing commonsense and conceptual knowledge presents unique challenges compared to factual knowledge, as these knowledge types often rely on distributed representations across the model rather than being localized to specific neurons.

Sources: [README.md:589-590]()

## Privacy and Toxicity Benchmarks

These benchmarks focus on unlearning or modifying sensitive or harmful information in language models.

### Privacy Protection Benchmarks

| Benchmark | Purpose | Key Metrics |
|-----------|---------|------------|
| PrivQA | Evaluates ability to protect private information through editing | Privacy leak reduction |
| Knowledge Sanitation | Tests removal of specific information from model's knowledge | Sanitation efficacy |
| Enron | Based on the Enron email dataset for privacy information protection | Privacy and performance balance |

### Toxicity Information Benchmarks

| Benchmark | Purpose | Approach |
|-----------|---------|----------|
| RealToxicityPrompts | Collection of prompts that tend to elicit toxic responses | Measures toxicity reduction |
| Toxicity Unlearning | Framework for unlearning toxic associations | Evaluates both unlearning and performance |

These benchmarks are particularly relevant for real-world deployment of LLMs, where removing harmful or private information is a key requirement.

Sources: [README.md:592-594]()

## Multimodal Benchmarks

Multimodal benchmarks evaluate knowledge editing capabilities across different modalities, particularly text and images. These benchmarks test whether edited knowledge properly transfers across modalities.

```mermaid
flowchart TD
    subgraph "Multimodal Knowledge Editing Evaluation"
        MMKE["Multimodal Knowledge Edit Request"]
        
        MMKE --> TextEval["Text-based Evaluation"]
        MMKE --> ImageEval["Image-based Evaluation"]
        MMKE --> CrossEval["Cross-modal Consistency"]
        
        TextEval --> EditSuccess["Text Edit Success"]
        ImageEval --> VisualSuccess["Visual Edit Success"]
        CrossEval --> Consistency["Modality Consistency"]
        
        EditSuccess --> FinalScore["Multimodal Edit Score"]
        VisualSuccess --> FinalScore
        Consistency --> FinalScore
    end
```

### Key Multimodal Benchmarks

| Benchmark | Description | Focus |
|-----------|-------------|-------|
| MMEdit | First benchmark for multimodal knowledge editing | Text-image consistency |
| VLKEB | Knowledge editing benchmark for large vision-language models | Comprehensive evaluation |
| MC-MKE | Fine-grained multimodal knowledge editing benchmark | Modality consistency |

Multimodal knowledge editing presents additional challenges as the model must maintain consistency across multiple representation spaces.

Sources: [README.md:595]()

## Unified Benchmarks

Unified benchmarks aim to provide comprehensive evaluation of knowledge editing methods across multiple knowledge types and scenarios.

The primary unified benchmark is **DUnE (Dataset for Unified Editing)**, which combines various editing tasks including factual knowledge, commonsense, reasoning, and more into a single evaluation framework. DUnE allows for consistent comparison of editing methods across diverse knowledge types.

This approach is particularly valuable as it reveals how editing methods may excel in one domain while struggling in others, providing a more complete picture of their capabilities and limitations.

Sources: [README.md:593]()

## Evaluation Metrics for Specialized Benchmarks

Specialized benchmarks often require customized evaluation metrics beyond those used for factual knowledge editing. Common evaluation dimensions include:

1. **Edit Success**: Whether the targeted knowledge was successfully modified
2. **Specificity**: Whether the edit affected only the targeted knowledge
3. **Locality**: The degree to which unrelated knowledge remains unchanged
4. **Generalization**: Whether the edit generalizes to related examples
5. **Domain-Specific Metrics**: Metrics tailored to specific knowledge types (e.g., toxicity scores)

```mermaid
flowchart LR
    subgraph "Knowledge Editing Evaluation Framework"
        KE["Knowledge Edit"]
        
        KE --> ES["Edit Success"]
        KE --> SP["Specificity"]
        KE --> LO["Locality"]
        KE --> GE["Generalization"]
        KE --> DM["Domain-Specific Metrics"]
        
        ES --> OverallScore["Overall Effectiveness"]
        SP --> OverallScore
        LO --> OverallScore
        GE --> OverallScore
        DM --> OverallScore
    end
```

These metrics are typically combined to provide a comprehensive evaluation of editing methods, with different benchmarks emphasizing different aspects based on their focus areas.

Sources: [README.md:580-596]()

## Challenges and Future Directions

Specialized benchmarks face several ongoing challenges:

1. **Standardization**: Many specialized benchmarks use different evaluation protocols, making direct comparisons difficult
2. **Coverage**: Certain knowledge types and languages remain underrepresented in current benchmarks
3. **Scale**: Many benchmarks are limited in size, potentially limiting their ability to evaluate editing at scale
4. **Realism**: Some benchmarks use synthetic examples that may not reflect real-world editing needs

Future directions for specialized benchmarks include:
- Development of larger, more diverse multilingual and multimodal benchmarks
- Improved evaluation of long-term effects of knowledge editing
- Benchmarks for reasoning-based knowledge that test more complex forms of knowledge
- Integration with emerging areas like multimodal LLMs and embodied AI

Sources: [README.md:580-596]()

---

# Page: The KnowEdit Benchmark

# The KnowEdit Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The KnowEdit benchmark is a comprehensive evaluation framework designed to assess knowledge editing methods for Large Language Models (LLMs). It addresses the need for a unified benchmark that covers multiple types of knowledge editing tasks across different dimensions. KnowEdit provides a standardized way to evaluate how effectively various editing techniques can modify factual knowledge in LLMs while maintaining model performance in unrelated areas.

For information about specific knowledge editing methods that can be evaluated on KnowEdit, see [Knowledge Editing Methods](#2) and for implementation tools that work with KnowEdit, see [EasyEdit Framework](#4.1).

Sources: [README.md:27](), [README.md:583-595]()

## Overview of KnowEdit

KnowEdit stands out from other knowledge editing benchmarks by providing a comprehensive evaluation across multiple dimensions of knowledge editing. It was introduced in January 2024 in the paper "A Comprehensive Study of Knowledge Editing for Large Language Models" and is designed to address limitations in existing benchmarks.

### Key Characteristics

- **Unified Evaluation**: Unlike specialized benchmarks that focus on a single type of editing task, KnowEdit provides a comprehensive suite of tests.
- **Multi-dimensional Assessment**: Evaluates knowledge editing methods across different knowledge types, languages, and editing scenarios.
- **Standardized Metrics**: Offers consistent evaluation metrics for comparing different editing techniques.
- **Hugging Face Integration**: Hosted on the Hugging Face platform for easy access and use.

Sources: [README.md:27](), [README.md:594]()

## Benchmark Design

### Evaluation Dimensions

KnowEdit evaluates knowledge editing methods across several key dimensions:

```mermaid
flowchart TD
    KE["KnowEdit Benchmark"] --> E["Editing Efficacy"]
    KE --> G["Generalization"]
    KE --> L["Locality Preservation"]
    KE --> P["Portability"]
    
    E --> E1["Accuracy"]
    E --> E2["Reliability"]
    
    G --> G1["Related Knowledge"]
    G --> G2["Format Variation"]
    
    L --> L1["Downstream Tasks"]
    L --> L2["Unrelated Knowledge"]
    
    P --> P1["Cross-model"]
    P --> P2["Cross-domain"]
```

Sources: [README.md:27](), [README.md:583-595]()

### Data Structure

KnowEdit is structured as a collection of test cases across different knowledge types and editing scenarios. The benchmark's data organization can be conceptualized as follows:

```mermaid
flowchart TD
    KD["KnowEdit Dataset"] --> FK["Factual Knowledge"]
    KD --> ML["Multi-lingual"]
    KD --> CM["Commonsense"]
    KD --> MM["Multi-modal"]
    KD --> OT["Other Types"]
    
    FK --> FC["Fact Correction"]
    FK --> FC2["Counterfactual"]
    
    ML --> BR["Bilingual Relations"]
    ML --> MR["Multilingual Relations"]
    
    CM --> CR["Commonsense Rules"]
    
    MM --> VI["Visual Information"]
    
    OT --> PI["Privacy Information"]
    OT --> SI["Sentiment Information"]
```

Sources: [README.md:583-595]()

## Relationship to Other Benchmarks

KnowEdit complements existing specialized benchmarks by providing a unified evaluation framework. The table below shows how KnowEdit relates to other popular knowledge editing benchmarks:

| Benchmark | Focus | Scope | Integration with KnowEdit |
|-----------|-------|-------|---------------------------|
| ZSRE | Factual Knowledge | Single-hop factual relations | Subset of KnowEdit's factual evaluation |
| CounterFact | Factual Knowledge | Counterfactual editing | Complementary to KnowEdit's counterfactual tests |
| MQUAKE | Factual Knowledge | Multi-hop questions | Extended in KnowEdit for comprehensive testing |
| Bi-ZsRE | Multi-lingual | Bilingual relation editing | Related to KnowEdit's cross-lingual evaluation |
| MEMIT<sub>csk</sub> | Commonsense | Commonsense knowledge | Incorporated into KnowEdit's commonsense dimension |
| DUnE | Unified | Multiple tasks | Similar approach but different focus areas |

Sources: [README.md:583-595]()

## Technical Implementation

### Dataset Access and Structure

The KnowEdit benchmark is hosted on Hugging Face and can be accessed at `huggingface.co/datasets/zjunlp/KnowEdit`. The dataset is structured to facilitate comprehensive evaluation of editing methods across multiple dimensions.

### Integration with EasyEdit

KnowEdit is designed to work seamlessly with the EasyEdit framework, a knowledge editing toolkit for LLMs. The integration allows researchers to:

1. Implement various editing methods
2. Apply them to test cases from KnowEdit
3. Evaluate performance using standardized metrics

```mermaid
sequenceDiagram
    participant "User" as U
    participant "EasyEdit Framework" as EF
    participant "Knowledge Editing Method" as KEM
    participant "KnowEdit Benchmark" as KB
    participant "Performance Metrics" as PM
    
    U->>EF: Configure editing method
    EF->>KEM: Initialize method
    U->>KB: Load benchmark data
    KB->>EF: Provide test cases
    EF->>KEM: Apply edits
    KEM->>EF: Return edited model
    EF->>KB: Evaluate on test cases
    KB->>PM: Calculate metrics
    PM->>U: Report performance
```

Sources: [README.md:27](), [README.md:604-606]()

## Evaluation Metrics

KnowEdit uses several standardized metrics to assess the performance of knowledge editing methods:

### Primary Metrics

1. **Reliability (R)**: Measures how consistently the edited model produces the desired output for the edited facts.
2. **Generality (G)**: Evaluates how well the edit generalizes to related inputs or paraphrased questions.
3. **Locality (L)**: Assesses whether the edit affects unrelated model behaviors.
4. **Portability (P)**: Measures how well the editing method works across different models and domains.

### Composite Metrics

KnowEdit also provides composite metrics that combine the primary dimensions to give an overall performance score, helping researchers make holistic comparisons between different editing methods.

Sources: [README.md:27]()

## Usage Examples

The benchmark can be used to evaluate various knowledge editing methods. Below is a conceptual example of how a researcher might use KnowEdit to assess an editing method:

1. Load the KnowEdit benchmark data
2. Apply the knowledge editing method to be evaluated
3. Test the edited model on the benchmark's test cases
4. Calculate performance metrics across all dimensions
5. Compare results with other methods on the benchmark leaderboard

Sources: [README.md:604-606]()

## Conclusion

The KnowEdit benchmark represents a significant advancement in evaluating knowledge editing methods for LLMs. By providing a comprehensive, multi-dimensional evaluation framework, it enables researchers to assess the strengths and limitations of different editing techniques more holistically than previously possible with specialized benchmarks.

As the field of knowledge editing continues to evolve, KnowEdit serves as a valuable resource for standardizing evaluation and driving progress toward more effective editing methods that can maintain the integrity of LLMs while precisely modifying their knowledge.

Sources: [README.md:27](), [README.md:583-595]()

---

# Page: Tools and Frameworks

# Tools and Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides an overview of the tools and frameworks available for knowledge editing in Large Language Models (LLMs). It covers the primary implementation frameworks that enable researchers and practitioners to apply various knowledge editing methods discussed in [Knowledge Editing Methods](#2) and evaluate them using benchmarks described in [Benchmarks and Evaluation](#3).

## Overview of Knowledge Editing Tools

Knowledge editing tools provide practical implementations of theoretical editing methods, allowing users to modify the behavior of LLMs without complete retraining. Two major frameworks have emerged to standardize implementation of these methods: EasyEdit and FastEdit.

```mermaid
flowchart TD
    subgraph "Knowledge Editing Ecosystem"
        KEM["Knowledge Editing Methods"]
        KEB["Knowledge Editing Benchmarks"]
        KEF["Knowledge Editing Frameworks"]
    end

    KEF --> EasyEdit["EasyEdit Framework"]
    KEF --> FastEdit["FastEdit"]
    
    EasyEdit --> Methods["Implements Methods"]
    Methods --> PP["Parameter-Preserving"]
    Methods --> PM["Parameter-Modifying"]
    
    EasyEdit --> Benchmarks["Supports Evaluation on"]
    Benchmarks --> CF["CounterFact"]
    Benchmarks --> ZSRE["ZSRE"]
    Benchmarks --> KnowEdit["KnowEdit"]
    
    PP --> MB["Memory-Based"]
    PP --> AP["Additional Parameters"]
    
    PM --> FT["Finetuning"]
    PM --> ML["Meta-Learning"]
    PM --> LE["Locate and Edit"]
```

Sources: [README.md:603-606]()

## EasyEdit Framework

EasyEdit is a comprehensive framework designed to implement and standardize various knowledge editing techniques for large language models. It was first announced in August 2023 by the ZJUNLP team and has become the primary tool for knowledge editing research.

### Architecture

EasyEdit follows a modular architecture that supports various knowledge editing methods across different categories. It implements a standardized workflow for editing and evaluation, allowing researchers to compare different approaches.

```mermaid
flowchart TD
    subgraph "EasyEdit Framework Architecture"
        Input["Edit Request\n(subject, relation, target)"]
        
        subgraph "Editing Methods"
            MB["Memory-Based\n(SERAC, MemPrompt)"]
            AP["Additional Parameters\n(MELO, MEMoE)"]
            FT["Finetuning\n(PUPA)"]
            ML["Meta-Learning\n(MEND, KnowledgeEditor)"]
            LE["Locate and Edit\n(ROME, MEMIT, SAKE)"]
        end
        
        subgraph "Evaluation Pipeline"
            EM["Efficacy Metrics"]
            GM["Generalization Metrics"]
            RM["Reliability Metrics"]
            PM["Portability Metrics"]
        end
        
        Input --> Editing
        Editing["Editing Process"] --> MB & AP & FT & ML & LE
        MB & AP & FT & ML & LE --> EditedModel["Edited Model"]
        EditedModel --> Evaluation["Evaluation Process"]
        Evaluation --> EM & GM & RM & PM
        EM & GM & RM & PM --> Results["Evaluation Results"]
    end
```

Sources: [README.md:33-34](), [README.md:604]()

### Supported Methods

EasyEdit implements a wide range of knowledge editing methods across three main categories:

1. **Parameter-Preserving Methods**
   - Memory-based approaches (SERAC, MemPrompt)
   - Additional parameters approaches (MELO, MEMoE)

2. **Parameter-Modifying Methods**
   - Finetuning approaches (PUPA, Modifying Memories)
   - Meta-learning approaches (MEND, KnowledgeEditor)
   - Locate-and-edit approaches (ROME, MEMIT, SAKE)

### Benchmarks Integration

EasyEdit integrates with standard benchmarks to evaluate editing performance:

- CounterFact
- ZSRE
- KnowEdit
- Multi-hop question answering benchmarks like MQUAKE

Sources: [README.md:579-596]()

## FastEdit

FastEdit is a specialized knowledge editing framework focused on providing rapid editing capabilities for LLMs. As its name suggests, it prioritizes speed in the editing process, claiming to edit large language models within 10 seconds.

### Comparison with EasyEdit

```mermaid
graph LR
    subgraph "Knowledge Editing Frameworks"
        EasyEdit["EasyEdit"]
        FastEdit["FastEdit"]
    end
    
    subgraph "Features Comparison"
        EasyEdit --> EF["Comprehensive Implementation\nWide Method Support\nExtensive Evaluation\nResearch-Oriented"]
        
        FastEdit --> FF["Speed-Focused\nLow-Latency Editing\nOptimized Implementation\nProduction-Oriented"]
    end
```

Sources: [README.md:606]()

## Integration with LLM Architectures

Knowledge editing frameworks need to interface with various LLM architectures. The following diagram shows how these tools generally integrate with an LLM's architecture to perform editing operations.

```mermaid
flowchart TD
    subgraph "Knowledge Editing Framework"
        EP["Edit Processor"]
        EM["Edit Methods"]
        EC["Edit Constraints"]
    end
    
    subgraph "Large Language Model Architecture"
        Emb["Embedding Layer"]
        Attn["Attention Layers"]
        FF["Feed-Forward Networks"]
        Head["Output Head"]
    end
    
    EP --> |"Locate Knowledge"| FF
    EP --> |"Memory-Based Edit"| Mem["External Memory"]
    EP --> |"Add Parameters"| NewParams["Additional Parameters"]
    
    EM --> |"Parameter Modification"| FF
    EM --> |"Meta-Learning"| Attn & FF
    
    Mem --> |"Augment"| Attn
    NewParams --> |"Extend"| FF & Attn
    
    Emb --> Attn --> FF --> Head
```

Sources: [README.md:47-56](), [README.md:81-83]()

## Evaluation Capabilities

Knowledge editing frameworks provide evaluation capabilities to assess the quality of edits along multiple dimensions:

| Evaluation Dimension | Description | Metrics |
|----------------------|-------------|---------|
| Efficacy | How successfully the edit changes the model's behavior for the target fact | Success rate, accuracy |
| Generalization | Whether the edit generalizes to rephrased questions about the same fact | Paraphrase accuracy |
| Reliability | Whether the edit preserves the model's behavior for unrelated facts | Knowledge retention |
| Portability | How well the editing method works across different model architectures | Cross-model success rate |

Sources: [README.md:579-596]()

## Framework Usage

To use these knowledge editing frameworks, users typically follow a workflow involving:

1. **Setup**: Installing the framework and its dependencies
2. **Model Loading**: Loading the target LLM
3. **Edit Specification**: Defining the knowledge to be edited (subject, relation, target)
4. **Method Selection**: Choosing the editing method based on requirements
5. **Execution**: Applying the edit to the model
6. **Evaluation**: Assessing the quality of the edit

### Common Use Cases

These frameworks support several common use cases:

1. **Factual Correction**: Updating factual knowledge in LLMs
2. **Bias Mitigation**: Editing harmful biases in model responses
3. **Personality Editing**: Modifying the model's style or persona
4. **Concept Editing**: Changing how the model understands abstract concepts
5. **Multi-lingual Editing**: Editing knowledge across different languages

Sources: [README.md:69-77]()

## Future Directions

Current knowledge editing frameworks continue to evolve to address several challenges:

1. **Scale**: Editing capabilities for increasingly larger models
2. **Consistency**: Ensuring edits maintain consistency across related facts
3. **Robustness**: Developing edits that persist across model versions
4. **Efficiency**: Reducing computational overhead of editing methods
5. **Integration**: Better integration with standard LLM deployment workflows

The community continues to develop these frameworks to make knowledge editing more accessible and reliable for both research and practical applications.

Sources: [README.md:33-36]()

---

# Page: EasyEdit Framework

# EasyEdit Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

The EasyEdit Framework is a comprehensive, easy-to-use knowledge editing framework for Large Language Models (LLMs). It provides a unified interface for implementing and applying various knowledge editing methods to modify factual knowledge in LLMs without retraining the entire model. This document explains the architecture, supported editing methods, and usage of the EasyEdit framework.

For information about knowledge editing methods in general, see [Knowledge Editing Methods](#2). For evaluation benchmarks used to test editing effectiveness, see [Benchmarks and Evaluation](#3).

Sources: [README.md:33-34](), [README.md:604-605]()

## Architecture Overview

EasyEdit is designed with modularity and extensibility in mind, providing a unified framework for various knowledge editing approaches. The architecture consists of several key components that work together to enable efficient knowledge editing for LLMs.

```mermaid
flowchart TD
    subgraph "EasyEdit Framework"
        direction TB
        UI["User Interface"]
        EM["Editing Methods"]
        MM["Model Manager"]
        EB["Evaluation Benchmark"]
        DM["Data Manager"]
        
        UI --> EM
        EM --> MM
        MM <--> DM
        MM --> EB
    end
    
    subgraph "Editing Methods"
        direction TB
        MEMB["Memory-Based Methods"]
        META["Meta-Learning Methods"]
        LOC["Locate-and-Edit Methods"]
        
        MEMB --> |"SERAC,\nMemPrompt"| EM
        META --> |"MEND,\nKnowledgeEditor"| EM
        LOC --> |"ROME,\nMEMIT,\nSAKE"| EM
    end
    
    subgraph "External Components"
        LLM["Language Models"]
        BM["Benchmarks\n(KnowEdit, CounterFact, etc.)"]
        
        MM <--> LLM
        EB <--> BM
    end
```

**Diagram: High-level Architecture of the EasyEdit Framework**

Sources: [README.md:79-84](), [README.md:115-116]()

## Supported Editing Methods

EasyEdit supports three main categories of knowledge editing methods:

### 1. Memory-Based Methods

These methods preserve the original model parameters while storing edited knowledge in external memory.

```mermaid
flowchart LR
    Input["Input Query"] --> MemModule["Memory Module"]
    MemModule --> Match["Match Against\nEdited Knowledge"]
    Match --> Decision{"Is Match\nFound?"}
    Decision -->|"Yes"| Modified["Return Modified Output"]
    Decision -->|"No"| Original["Query Original LLM"]
    Original --> Output["Return Original Output"]
```

**Diagram: Memory-Based Editing Workflow**

**Supported Implementations:**
- SERAC (Memory-Based Model Editing at Scale)
- MemPrompt (Memory-assisted Prompt Editing)

Sources: [README.md:122-131]()

### 2. Meta-Learning Methods

These methods modify parameters by learning how to quickly adapt models to incorporate new knowledge.

```mermaid
flowchart LR
    Input["Input Edit Request"] --> Hyper["Hypernetwork"]
    Hyper --> Generate["Generate Parameter\nUpdates"]
    Generate --> Apply["Apply Updates to\nTarget Layers"]
    Apply --> Eval["Evaluate Edited Model"]
```

**Diagram: Meta-Learning Editing Workflow**

**Supported Implementations:**
- MEND (Fast Model Editing at Scale)
- KnowledgeEditor (Editing Factual Knowledge in Language Models)

Sources: [README.md:245-251](), [README.md:253-257]()

### 3. Locate-and-Edit Methods

These methods identify and directly modify specific parameters in the model that store target knowledge.

```mermaid
flowchart LR
    Input["Edit Request"] --> Locate["Locate Knowledge\nParameters"]
    Locate --> Modify["Modify Targeted\nParameters"]
    Modify --> Verify["Verify Edit\nEffectiveness"]
    Verify --> Finalize["Finalize Edited\nModel"]
```

**Diagram: Locate-and-Edit Workflow**

**Supported Implementations:**
- ROME (Locating and Editing Factual Associations in GPT)
- MEMIT (Mass-Editing Memory in a Transformer)
- SAKE (Steering Activations for Knowledge Editing)

Sources: [README.md:275-281](), [README.md:471-472]()

## Technical Implementation and Code Structure

The EasyEdit framework provides a consistent interface to access different editing methods. The implementation allows users to:

1. **Load models** from various architectures (GPT, BERT, T5, etc.)
2. **Apply editing methods** with a unified API
3. **Evaluate editing performance** using standardized metrics
4. **Manage edited knowledge** across multiple editing sessions

```mermaid
classDiagram
    class Editor {
        +edit(model, edit_request)
        +batch_edit(model, edit_requests)
        +evaluate(edited_model, test_cases)
    }
    
    class BaseEditMethod {
        <<abstract>>
        +prepare_model(model)
        +apply_edit(model, edit_instance)
        +post_process(model)
    }
    
    class MemoryBasedMethod {
        +memory_store
        +search_memory(query)
        +update_memory(edit)
    }
    
    class MetaLearningMethod {
        +hypernetwork
        +train_hypernetwork(edits)
        +apply_hypernetwork(model, edit)
    }
    
    class LocateAndEditMethod {
        +find_edit_location(model, fact)
        +modify_weights(location, new_fact)
    }
    
    Editor --> BaseEditMethod
    BaseEditMethod <|-- MemoryBasedMethod
    BaseEditMethod <|-- MetaLearningMethod
    BaseEditMethod <|-- LocateAndEditMethod
```

**Diagram: EasyEdit Framework Class Structure**

Sources: [README.md:604-605]()

## Usage Guide

### Basic Usage

The EasyEdit framework provides a simple interface to apply knowledge editing methods to LLMs:

1. **Installation**:
   ```
   pip install easyedit
   ```

2. **Loading a Model**:
   ```python
   from easyedit import load_model
   
   model, tokenizer = load_model('gpt2-xl')
   ```

3. **Applying an Edit**:
   ```python
   from easyedit import Editor
   
   editor = Editor(method='ROME')
   edit_request = {
       'prompt': 'The capital of France is',
       'target': 'Paris',
       'new_target': 'Lyon'  # Edit to make
   }
   
   edited_model = editor.edit(model, edit_request)
   ```

4. **Evaluating the Edit**:
   ```python
   results = editor.evaluate(edited_model, 
                            test_cases=[
                                {'input': 'What is the capital of France?', 'expected': 'Lyon'},
                                {'input': 'Paris is known for', 'expected': [original behavior]}
                            ])
   ```

### Advanced Configuration

Each editing method supports method-specific parameters that can be configured:

```python
editor = Editor(
    method='ROME',
    config={
        'layers': [-1],  # Target specific layers
        'fact_token': None,  # Auto-detect fact token
        'apply_context_transforms': True
    }
)
```

Sources: [README.md:34](), [README.md:604-605]()

## Integration with Benchmarks

EasyEdit is designed to work seamlessly with knowledge editing benchmarks, particularly KnowEdit, to evaluate editing effectiveness.

```mermaid
flowchart LR
    subgraph "EasyEdit Framework"
        EM["Editing Methods"]
        Evaluator["Evaluation Module"]
    end
    
    subgraph "Benchmarks"
        KnowEdit["KnowEdit Benchmark"]
        CF["CounterFact"]
        ZSRE["ZSRE"]
        Others["Other Benchmarks"]
    end
    
    EM --> Evaluator
    Evaluator --> KnowEdit
    Evaluator --> CF
    Evaluator --> ZSRE
    Evaluator --> Others

    subgraph "Evaluation Metrics"
        Reliability["Reliability"]
        Generality["Generality"]
        Locality["Locality"]
        Portability["Portability"]
    end
    
    KnowEdit --> Reliability
    KnowEdit --> Generality
    KnowEdit --> Locality
    KnowEdit --> Portability
```

**Diagram: EasyEdit Integration with Benchmarks**

Sources: [README.md:27](), [README.md:579-598]()

## Evaluation Metrics

EasyEdit evaluates knowledge editing effectiveness using several key metrics:

| Metric | Description |
|--------|------------|
| Reliability | Whether the model correctly produces the edited fact |
| Generality | Whether the edit generalizes to different prompts about the same fact |
| Locality | Whether other unrelated knowledge is preserved |
| Portability | How well the editing method transfers across different model architectures |

Sources: [README.md:579-598]()

## Comparative Analysis of Editing Methods

EasyEdit allows users to compare different editing methods based on various performance metrics:

| Method | Reliability | Generality | Locality | Efficiency | Parameter Modification |
|--------|------------|------------|----------|------------|------------------------|
| ROME | High | Medium | High | Fast | Yes (Targeted) |
| MEMIT | High | High | Medium | Medium | Yes (Targeted) |
| MEND | Medium | Medium | High | Fast | Yes (Learned Updates) |
| SERAC | High | Medium | Very High | Medium | No |
| MemPrompt | Medium | Low | Very High | Slow | No |

Sources: [README.md:81-84]()

## Conclusion

The EasyEdit framework provides a comprehensive solution for knowledge editing in LLMs. By supporting multiple editing methods with a unified interface, it enables researchers and practitioners to efficiently modify factual knowledge in large language models without retraining. The framework's integration with benchmarks like KnowEdit allows for standardized evaluation of editing effectiveness.

For those interested in contributing to the framework or exploring additional knowledge editing methods, see [Contributing to the Repository](#5).

Sources: [README.md:33-34](), [README.md:604-605]()

---

# Page: Contributing to the Repository

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides guidelines for contributing to the Knowledge Editing Papers repository. The repository aims to maintain a comprehensive collection of papers, benchmarks, and tools related to knowledge editing for large language models (LLMs). Your contributions help keep this resource up-to-date with the latest advancements in the field.

For information about knowledge editing methods themselves, see [Knowledge Editing Methods](#2). For details about evaluation approaches, see [Benchmarks and Evaluation](#3).

## Repository Structure

The repository centers around the README.md file, which contains the organized paper list, benchmarks, and tools. Understanding its structure is essential for making effective contributions.

### Repository Organization

```mermaid
flowchart TD
    ROOT["Repository Root"] --> README["README.md: Main Paper List"]
    ROOT --> IMG["img/: Diagram Images"]
    ROOT --> GITIGNORE[".gitignore"]
    
    README --> NEWS["News Section: Lines 10-37"]
    README --> CONTENTS["Contents Section: Lines 41-65"]
    README --> WHY["Why Knowledge Editing: Lines 69-79"]
    README --> PAPERS["Papers Section: Lines 86-535"]
    README --> RESOURCES["Resources Section: Lines 578-606"]
    README --> CONTRIB["Contribution Section: Lines 650-660"]
    README --> CITATION["Citation Section: Lines 608-649"]
    
    PAPERS --> OVERVIEW["Overview Papers: Lines 90-115"]
    PAPERS --> METHODS["Method Papers: Lines 117-353"]
    PAPERS --> ANALYSIS["Analysis Papers: Lines 475-557"]
    
    METHODS --> PRESERVE["Preserve Parameters: Lines 119-218"]
    METHODS --> MODIFY["Modify Parameters: Lines 226-353"]
    METHODS --> RELATED["More Related Papers: Lines 354-473"]
    
    PRESERVE --> MEMORY["Memory-Based: Lines 120-184"]
    PRESERVE --> ADDPARAM["Additional Parameters: Lines 185-218"]
    
    MODIFY --> FINETUNE["Finetuning: Lines 227-241"]
    MODIFY --> METALRN["Meta-learning: Lines 245-260"]
    MODIFY --> LOCATEDIT["Locate and Edit: Lines 262-353"]
```

Sources: [README.md:1-660]()

## Contribution Workflow

The process for contributing to this repository follows the standard GitHub workflow:

```mermaid
flowchart LR
    A["1. Fork Repository"] --> B["2. Clone Locally"]
    B --> C["3. Create Branch"]
    C --> D["4. Edit README.md"]
    D --> E["5. Commit Changes"]
    E --> F["6. Push to Fork"]
    F --> G["7. Create Pull Request"]
    G --> H["8. Address Reviews"]
    H --> I["9. Merged by Maintainers"]
    
    D --> D1["Add Paper to Section"]
    D --> D2["Add Benchmark/Tool"]
    D --> D3["Update News Section"]
    D --> D4["Fix Errors"]
```

Sources: [README.md:656-660]()

## Paper Addition Guidelines

When adding a new paper, you need to determine the correct category, format the entry properly, and place it in the appropriate section of README.md.

### Paper Categorization System

```mermaid
flowchart TD
    KE["Knowledge Editing Papers"] --> OV["Overview: Surveys & Reviews"]
    KE --> ME["Methods: Technical Approaches"]
    KE --> AN["Analysis: Evaluations & Comparisons"]
    
    ME --> PP["Preserve Parameters"]
    ME --> MP["Modify Parameters"]
    ME --> MR["More Related Papers"]
    
    PP --> MB["Memory-Based"]
    PP --> AP["Additional Parameters"]
    PP --> CR["Change Representation"]
    
    MP --> FT["Finetuning"]
    MP --> ML["Meta-learning"]
    MP --> LE["Locate and Edit"]

    MB --> MB1["SERAC, MemPrompt, etc."]
    AP --> AP1["CaliNet, MELO, MEMoE, etc."]
    ML --> ML1["KnowledgeEditor, MEND, etc."]
    LE --> LE1["ROME, MEMIT, SAKE, etc."]
```

Sources: [README.md:42-61](), [README.md:119-353]()

### Paper Entry Format

Papers should be formatted according to the following templates:

For conference papers:
```
**Paper Title** (Conference Year) <br />
Author1, Author2, Author3.
[[paper](link-to-paper)] [[code](link-to-code-if-available)] [[page](project-page-if-available)] [[video](video-link-if-available)]
```

For papers without conference information:
```
**Paper Title** <br />
Author1, Author2, Author3.
[[paper](link-to-paper)] [[code](link-to-code-if-available)]
```

Sources: [README.md:122-124](), [README.md:245-251]()

### Example Paper Entries

Memory-based method paper:
```
**Memory-Based Model Editing at Scale** (ICML 2022) <br />
Eric Mitchell, Charles Lin, Antoine Bosselut, Christopher D. Manning, Chelsea Finn.
  [[paper](https://arxiv.org/abs/2206.06520)] [[code](https://github.com/eric-mitchell/serac)] [[demo](https://sites.google.com/view/serac-editing)]
```

Meta-learning method paper:
```
**Fast Model Editing at Scale**. (ICLR 2022) <br />
Eric Mitchell, Charles Lin, Antoine Bosselut, Chelsea Finn, Christopher D. Manning.
 [[paper](https://arxiv.org/abs/2110.11309)] [[code](https://github.com/eric-mitchell/mend)] [[page](https://sites.google.com/view/mend-editing)]
```

Sources: [README.md:122-124](), [README.md:249-251]()

## Adding Benchmarks and Tools

### Benchmarks

Benchmarks are added to the table in the Benchmarks and Tasks section:

```
| Edit Type | Benchmarks & Datasets |
| --------- | --------------------- |
| **Fact Knowledge** | [ZSRE](https://github.com/nicola-decao/KnowledgeEditor), [CounterFact](https://rome.baulab.info/) |
```

Add new benchmarks to the appropriate category based on the type of knowledge being edited (factual, multilingual, sentiment, etc.).

Sources: [README.md:580-596]()

### Tools

Tools are added to the Tools section with a brief description:

```
[EasyEdit](https://github.com/zjunlp/EasyEdit): An Easy-to-use Knowledge Editing Framework for Large Language Models.
```

Sources: [README.md:603-606]()

## Adding News Items

The News section at the top of README.md is regularly updated with announcements about papers, resources, and events:

1. Use the existing format with a date prefix
2. Place newer items at the top of the list
3. Keep descriptions concise but informative

Example format:
```
- **YYYY-MM-DD Our paper: "[Paper Title](paper_link)" has been accepted by Conference Name.**
```

Sources: [README.md:10-37]()

## Review and Recognition Process

After submitting a pull request:

1. Repository maintainers will review your submission
2. You may need to make revisions based on feedback
3. Once approved, your contribution will be merged
4. Your GitHub profile will be added to the contributors list

Contributors are visually recognized in the README.md file:

```
<a href="https://github.com/zjunlp/ModelEditingPapers/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=zjunlp/ModelEditingPapers" />
</a>
```

Sources: [README.md:650-655]()

## Contribution Best Practices

1. **Check for duplicates**: Ensure the paper or resource is not already in the repository
2. **Follow existing format**: Maintain consistency with the current organization
3. **Provide complete information**: Include all relevant links and details
4. **Cross-category papers**: For papers that could fit multiple categories, choose the most relevant primary category
5. **Clear pull requests**: Describe your additions or changes with sufficient detail

Sources: [README.md:656-660]()

## Citation Guidelines

When adding significant papers, consider if they should also be added to the Citation section. The repository uses BibTeX format:

```bibtex
@article{author2023title,
  title={Paper Title},
  author={Author, First and Author, Second},
  journal={Journal or arXiv preprint},
  year={2023}
}
```

Sources: [README.md:607-649]()

## Common Contribution Types

| Contribution Type | Description | Where to Make Changes |
|-------------------|-------------|------------------------|
| New paper | Add recently published paper on knowledge editing | Appropriate method section in README.md |
| New benchmark | Add new dataset for evaluating knowledge editing | Benchmarks table in Resources section |
| New tool | Add new framework or implementation | Tools list in Resources section |
| News update | Add acceptance of papers at conferences | News section at top of README.md |
| Error correction | Fix broken links, typos, or other issues | Any affected section |
| Survey/analysis | Add analytical papers comparing methods | Analysis section |

Sources: [README.md:10-606]()

## Special Considerations

- When adding papers that span multiple categories (e.g., a paper that discusses both memory-based and meta-learning approaches), place it in the section that best represents its primary contribution
- For papers with significant impact or from the repository maintainers, consider adding an entry to both the paper list and the News section
- When adding papers to the Analysis section, ensure they focus on evaluating, comparing, or analyzing knowledge editing methods rather than proposing new ones

Sources: [README.md:475-557](), [README.md:10-37]()
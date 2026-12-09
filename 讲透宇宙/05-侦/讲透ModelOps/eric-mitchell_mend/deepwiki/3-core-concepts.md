<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 3 Core Concepts · fetched 2026-11-28 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)

</details>



This document explains the fundamental concepts underlying MEND (Model Editing Networks using Gradient Decomposition), including the system architecture, editing pipeline, and core abstractions. It provides the conceptual foundation needed to understand how model editing works in this framework.

For specific algorithm implementations, see [Model Editing Algorithms](#4). For experiment configurations and datasets, see [Experiments](#5). For detailed configuration options, see [Configuration System](#6).

## Model Editing Fundamentals

Model editing is the task of efficiently updating a pre-trained model's knowledge or behavior without requiring full retraining. MEND addresses this through gradient decomposition, allowing fast, localized updates while preserving overall model performance.

### Key Objectives

| Objective | Description | Implementation |
|-----------|-------------|----------------|
| **Editing Accuracy** | Successfully apply the desired knowledge update | Measured via edit loss on target examples |
| **Locality Preservation** | Maintain performance on unrelated tasks | Evaluated using drawdown on held-out data |
| **Efficiency** | Fast updates without full retraining | Meta-learning and gradient transformation approaches |
| **Scalability** | Handle multiple sequential edits | Batch processing with configurable `n_edits` |

### Edit vs. Locality Trade-off

```mermaid
graph LR
    A["Edit Examples"] --> B["Model Update"]
    C["Locality Examples"] --> D["Drawdown Evaluation"]
    B --> E["Combined Loss"]
    D --> E
    E --> F["cedit * edit_loss + cloc * locality_loss"]
    
    G["Training Batch"] --> H["n_edits Examples"]
    G --> I["1 Drawdown Example"]
    H --> A
    I --> C
```

**Edit-Locality Balance**
- Edit examples: Apply desired knowledge updates
- Locality examples: Prevent catastrophic forgetting
- Loss weighting: `cedit` (edit weight) vs `cloc` (locality weight)

Sources: [README.md:45-52](), [config/config.yaml:16-17]()

## System Architecture

MEND implements a modular architecture supporting multiple algorithms, experiments, and model types through a Hydra-based configuration system.

### Core Component Hierarchy

```mermaid
graph TB
    A["run.py"] --> B["Hydra Configuration"]
    B --> C["Algorithm Selection"]
    B --> D["Experiment Type"]
    B --> E["Model Configuration"]
    
    C --> F["mend/"]
    C --> G["efk/"]
    C --> H["enn/"]
    C --> I["ft/"]
    
    D --> J["gen experiment"]
    D --> K["fc experiment"]
    D --> L["qa experiment"]
    
    E --> M["config/model/"]
    
    F --> N["MendTrainer"]
    G --> O["EfkTrainer"]
    H --> P["EnnTrainer"]
    I --> Q["FtTrainer"]
    
    J --> R["WikiText/OpenWebText"]
    K --> S["FEVER Dataset"]
    L --> T["Natural Questions/zsRE"]
    
    M --> U["GPT Models"]
    M --> V["BERT Models"]
    M --> W["Seq2Seq Models"]
```

**Algorithm-Experiment-Model Compatibility**

| Algorithm | Supported Experiments | Compatible Models |
|-----------|----------------------|-------------------|
| `mend` | `gen`, `fc`, `qa` | All model types |
| `efk` | `gen`, `fc`, `qa` | All model types |
| `enn` | `gen`, `fc`, `qa` | All model types |
| `ft` | `gen`, `fc`, `qa` | All model types |

**Experiment-Model Restrictions**
- `gen`: GPT-style models only
- `fc`: BERT models only  
- `qa`: Seq2seq models only

Sources: [README.md:26-36]()

## Editing Pipeline

The editing pipeline transforms input examples into model parameter updates through algorithm-specific processing.

### Core Editing Flow

```mermaid
graph LR
    A["Edit Batch"] --> B["Tokenization"]
    B --> C["Forward Pass"]
    C --> D["Loss Computation"]
    D --> E["Algorithm Dispatch"]
    
    E --> F["MEND: Gradient Transform"]
    E --> G["EFK: LSTM Conditioning"]
    E --> H["ENN: MAML Updates"]
    E --> I["FT: Fine-tuning"]
    
    F --> J["Parameter Updates"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Updated Model"]
    K --> L["Locality Evaluation"]
```

### Batch Processing Structure

```mermaid
graph TB
    A["batch_size=6"] --> B["n_edits=5"]
    A --> C["drawdown=1"]
    
    B --> D["Edit Examples"]
    C --> E["Locality Examples"]
    
    D --> F["Apply Model Edits"]
    E --> G["Compute Drawdown"]
    
    F --> H["Edit Loss"]
    G --> I["Locality Loss"]
    
    H --> J["Total Loss = cedit * edit_loss + cloc * locality_loss"]
    I --> J
```

**Multi-Edit Configuration**
- `data.n_edits`: Number of edits per batch
- `batch_size`: Total batch size (edits + locality)
- `val_batch_size`: Validation batch size
- Relationship: `batch_size = n_edits + 1` (for single locality example)

Sources: [README.md:45-52](), [config/config.yaml:13-14,49]()

## Algorithm Abstractions

Each algorithm implements a different approach to the model editing problem, sharing common interfaces while using distinct techniques.

### Algorithm Interface Pattern

```mermaid
graph TB
    A["BaseTrainer"] --> B["MendTrainer"]
    A --> C["EfkTrainer"]
    A --> D["EnnTrainer"]
    A --> E["FtTrainer"]
    
    F["edit_step()"] --> G["compute_edit_loss()"]
    G --> H["apply_algorithm()"]
    H --> I["update_parameters()"]
    
    B --> F
    C --> F
    D --> F
    E --> F
```

### Algorithm Characteristics

| Algorithm | Approach | Key Components | Update Method |
|-----------|----------|----------------|---------------|
| **MEND** | Gradient Decomposition | Transform networks, gradient manipulation | Meta-learned parameter updates |
| **EFK** | Conditioning Networks | LSTM conditioner, OneShotLearner | Context-conditioned updates |
| **ENN** | Meta-Learning | First-order MAML approximation | Inner-loop optimization |
| **FT** | Fine-tuning | Locality regularization, optional LoRA | Direct parameter updates |

### Configuration Parameters

Key parameters that control algorithm behavior:

```mermaid
graph LR
    A["edit_lr"] --> B["Edit Learning Rate"]
    C["lr_lr"] --> D["Meta Learning Rate"]
    E["cedit"] --> F["Edit Loss Weight"]
    G["cloc"] --> H["Locality Loss Weight"]
    I["edit_bs"] --> J["Edit Batch Size"]
    K["dropout"] --> L["Regularization"]
```

Sources: [config/config.yaml:1-32]()

## Configuration System

MEND uses Hydra for hierarchical configuration management, enabling flexible composition of algorithms, experiments, and models.

### Configuration Hierarchy

```mermaid
graph TB
    A["config.yaml"] --> B["Algorithm Configs"]
    A --> C["Experiment Configs"]
    A --> D["Model Configs"]
    
    B --> E["config/alg/mend.yaml"]
    B --> F["config/alg/efk.yaml"]
    B --> G["config/alg/enn.yaml"]
    B --> H["config/alg/ft.yaml"]
    
    C --> I["config/experiment/gen.yaml"]
    C --> J["config/experiment/fc.yaml"]
    C --> K["config/experiment/qa.yaml"]
    
    D --> L["config/model/gpt2.yaml"]
    D --> M["config/model/bert-base.yaml"]
    D --> N["config/model/bart-base.yaml"]
```

### Runtime Composition

```mermaid
graph LR
    A["python -m run"] --> B["+alg=mend"]
    B --> C["+experiment=gen"]
    C --> D["+model=distilgpt2"]
    D --> E["data.wiki_webtext=False"]
    
    F["Hydra Resolver"] --> G["Merged Configuration"]
    G --> H["Algorithm Parameters"]
    G --> I["Data Parameters"]
    G --> J["Model Parameters"]
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
```

**Override Patterns**
- `+alg=mend`: Select algorithm configuration
- `+experiment=gen`: Select experiment type
- `+model=distilgpt2`: Select model configuration
- `data.wiki_webtext=False`: Override specific parameters

Sources: [README.md:28](), [config/config.yaml:40-50]()

## Data Pipeline and Locality

The data management system handles multiple datasets and implements locality evaluation to prevent catastrophic forgetting.

### Dataset Selection by Experiment

```mermaid
graph TB
    A["Experiment Type"] --> B["gen"]
    A --> C["fc"]
    A --> D["qa"]
    
    B --> E["WikiText"]
    B --> F["OpenWebText"]
    
    C --> G["FEVER Dataset"]
    
    D --> H["Natural Questions"]
    D --> I["zsRE"]
    
    J["Locality Configuration"] --> K["wiki_webtext flag"]
    J --> L["zsre_nq flag"]
    
    K --> M["Controls WikiText usage"]
    L --> N["Controls NQ vs zsRE"]
```

### Locality Data Sources

| Model Type | Default Locality Data | Override Flag |
|------------|----------------------|---------------|
| `distilgpt2` | WikiText | `data.wiki_webtext=False` |
| `bart-base` | zsRE | `data.zsre_nq=False` |
| General | Natural Questions | Default behavior |

**Locality Rationale**
- Prevents using training data for locality evaluation
- Ensures fair assessment of knowledge preservation
- Model-specific overrides account for pre-training differences

Sources: [README.md:38-43](), [config/config.yaml:46-47]()

---


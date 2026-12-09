<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides an introduction to setting up and running MEND (Model Editing Networks using Gradient Decomposition). It covers the essential prerequisites, system overview, and basic workflow to get you started with model editing experiments.

For detailed installation instructions, see [Installation](#2.1). For hands-on examples and command-line usage, see [Quick Start](#2.2). For deeper understanding of the underlying concepts, see [Core Concepts](#3).

## Prerequisites and System Overview

MEND is a research framework for fast model editing at scale that supports multiple algorithms and experimental setups. Before getting started, you'll need:

- Python 3.7.9 (other versions may work but are not officially supported)
- Access to download required datasets from Google Drive
- Sufficient computational resources for training/editing neural language models

## Main System Components

MEND's architecture centers around a modular design with three primary dimensions of configuration:

### Entry Point and Command Structure

```mermaid
graph TB
    A["python -m run"] --> B["Hydra Configuration System"]
    B --> C["Algorithm Selection<br/>+alg=mend|efk|enn|ft"]
    B --> D["Experiment Type<br/>+experiment=gen|fc|qa"]
    B --> E["Model Selection<br/>+model=distilgpt2|gpt2|bert-base|..."]
    B --> F["Data Parameters<br/>data.wiki_webtext=False"]
    
    C --> G["mend.algo.MEND"]
    C --> H["mend.algo.EFK"] 
    C --> I["mend.algo.ENN"]
    C --> J["mend.algo.FT"]
    
    D --> K["config/experiment/gen.yaml"]
    D --> L["config/experiment/fc.yaml"]
    D --> M["config/experiment/qa.yaml"]
    
    E --> N["config/model/*.yaml"]
    F --> O["mend/data/ directory"]
```

Sources: [README.md:26-43]()

### Algorithm and Experiment Compatibility

The system enforces specific compatibility constraints between algorithms, experiments, and model types:

| Algorithm | Description | Compatible Experiments | Compatible Models |
|-----------|-------------|----------------------|-------------------|
| `mend` | Gradient Decomposition | `gen`, `fc`, `qa` | GPT, BERT, T5, BART |
| `efk` | Editing Factual Knowledge | `gen`, `fc`, `qa` | GPT, BERT, T5, BART |
| `enn` | Editable Neural Networks | `gen`, `fc`, `qa` | GPT, BERT, T5, BART |
| `ft` | Fine-Tuning | `gen`, `fc`, `qa` | GPT, BERT, T5, BART |

| Experiment | Description | Required Models | Required Data |
|------------|-------------|----------------|---------------|
| `gen` | Text Generation | GPT-style models | WikiText, OpenWebText |
| `fc` | FEVER Fact Checking | BERT models | FEVER dataset |
| `qa` | Question Answering | Seq2seq models (T5, BART) | zsRE, Natural Questions |

Sources: [README.md:30-36]()

## Basic Workflow

### Configuration and Execution Flow

```mermaid
graph LR
    A["User Command"] --> B["run.py"]
    B --> C["Hydra Config Resolution"]
    C --> D["config.yaml + overrides"]
    
    D --> E["Algorithm Factory"]
    D --> F["Model Factory"] 
    D --> G["Data Factory"]
    
    E --> H["Selected Algorithm Instance"]
    F --> I["Selected Model Instance"]
    G --> J["Dataset Loaders"]
    
    H --> K["Training/Editing Loop"]
    I --> K
    J --> K
    
    K --> L["Weights & Biases Logging"]
    K --> M["Model Checkpoints"]
```

Sources: [README.md:26-28]()

### Dependencies and Environment Setup

The system relies on several key dependencies that enable advanced model editing capabilities:

```mermaid
graph TB
    A["requirements.txt"] --> B["Core Framework"]
    A --> C["Custom Research Forks"]
    A --> D["NLP Libraries"] 
    A --> E["Experiment Infrastructure"]
    
    B --> B1["hydra-core<br/>Configuration Management"]
    B --> B2["torch<br/>Deep Learning Framework"]
    B --> B3["numpy<br/>Numerical Computing"]
    
    C --> C1["higher@eric-mitchell/master<br/>Functional Model Support"]
    C --> C2["transformers@eric-mitchell/master<br/>Gradient Control Features"]
    
    D --> D1["allennlp<br/>NLP Framework"]
    D --> D2["spacy<br/>Text Processing"]
    D --> D3["datasets<br/>HuggingFace Datasets"]
    D --> D4["click==7.1.2<br/>CLI Framework"]
    
    E --> E1["wandb<br/>Experiment Tracking"]
    E --> E2["jsonlines<br/>Data Format Support"]
```

Sources: [requirements.txt:1-12]()

## Data Organization

MEND expects data to be organized in a specific directory structure within the repository:

### Expected Data Layout

```mermaid
graph TB
    A["mend/data/"] --> B["WikiText Data<br/>For gen experiments"]
    A --> C["OpenWebText Data<br/>For locality evaluation"]
    A --> D["FEVER Dataset<br/>For fc experiments"]
    A --> E["zsRE Data<br/>For qa experiments"]
    A --> F["Natural Questions<br/>For qa experiments"]
    
    B --> G["Training splits"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["Batch Generation"]
    H --> I["Model Training/Editing"]
```

Sources: [README.md:18-22]()

## Multi-Edit Configuration

For experiments involving multiple sequential edits, MEND uses a specific batch sizing convention:

### Batch Size Interpretation

```mermaid
graph LR
    A["data.n_edits=5<br/>batch_size=6<br/>val_batch_size=6"] --> B["Training Batch<br/>6 examples total"]
    A --> C["Validation Batch<br/>6 examples total"]
    
    B --> D["5 Edit Examples<br/>Apply model changes"]
    B --> E["1 Drawdown Example<br/>Measure degradation"]
    
    C --> F["5 Edit Examples<br/>Evaluate edit quality"]
    C --> G["1 Drawdown Example<br/>Evaluate locality preservation"]
    
    D --> H["Edit Loss Computation"]
    E --> I["Locality Loss Computation"]
    F --> J["Edit Performance Metrics"]
    G --> K["Locality Performance Metrics"]
```

Sources: [README.md:45-52]()

## Next Steps

After understanding this overview:

1. **Set up your environment**: Follow the detailed installation guide in [Installation](#2.1)
2. **Run your first experiment**: Use the examples in [Quick Start](#2.2) 
3. **Understand the algorithms**: Learn about the different editing approaches in [Model Editing Algorithms](#4)
4. **Configure experiments**: Explore the configuration system in [Configuration System](#6)
5. **Work with data**: Learn about data management in [Data Management](#7)

The system is designed to be modular and extensible, allowing researchers to experiment with different combinations of algorithms, models, and datasets while maintaining consistent experimental protocols.

Sources: [README.md:1-64]()

---


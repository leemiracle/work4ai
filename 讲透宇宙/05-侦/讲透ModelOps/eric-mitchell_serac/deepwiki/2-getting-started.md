<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/serac · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation, setup, and basic usage of the SERAC model editing framework. It provides step-by-step instructions for setting up your environment, obtaining required data, and running your first experiments.

For detailed information about the architecture and algorithm implementations, see [Architecture Overview](#3). For comprehensive experiment configuration and evaluation procedures, see [Experiments and Evaluation](#6).

## Prerequisites and Environment Setup

SERAC requires Python 3.7.9 for optimal compatibility, though other versions may work. The framework uses a comprehensive set of dependencies including PyTorch, Transformers, and specialized libraries for meta-learning and gradient manipulation.

### Virtual Environment Creation

Create and activate a Python virtual environment to isolate dependencies:

```bash
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

### Dependency Installation

Install all required packages using the provided requirements file:

```bash
pip install -r requirements.txt
```

The framework includes several specialized dependencies:
- Custom `higher` library fork for meta-learning functionality
- Modified `transformers` library with gradient disabling capabilities  
- `hydra-core` for configuration management
- `wandb` for experiment tracking
- `sentence-transformers` for embedding computation

**Installation Flow Diagram**

```mermaid
flowchart TD
    A["Start Setup"] --> B["Create Virtual Environment"]
    B --> C["Activate Environment"]
    C --> D["Install requirements.txt"]
    D --> E["Download Data Archive"]
    E --> F["Extract to serac/ Directory"]
    F --> G["Verify Installation"]
    G --> H["Ready for Experiments"]
    
    D --> D1["hydra-core"]
    D --> D2["torch"]
    D --> D3["higher (custom fork)"]
    D --> D4["transformers (custom fork)"]
    D --> D5["wandb"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:11-18](), [requirements.txt:1-13]()

## Data Setup

The framework requires preprocessed datasets for different experimental tasks. Download the complete data archive from the provided Google Drive link and extract it to the repository root.

### Data Download and Extraction

```bash
# Download from: https://drive.google.com/file/d/1W-7Yb0eMxwZqdr7aeSgvZnbFKkzwavn6/view?usp=sharing
# Extract the archive into the serac/ directory
unzip serac-data.zip -d ./
```

The data archive contains preprocessed datasets for:
- Natural Questions (NQ) for question-answering tasks
- Zero-Shot Relation Extraction (ZSRE) data
- Sentiment analysis datasets
- Fact-checking data (FEVER/VitC)

Sources: [README.md:20-24]()

## Basic Usage and Command Structure

SERAC uses a modular command-line interface powered by Hydra configuration management. The basic execution pattern combines algorithm, experiment, and model specifications.

### Core Command Structure

```bash
python -m run +alg=ALGORITHM +experiment=EXPERIMENT +model=MODEL
```

**Command Component Mapping**

```mermaid
graph TB
    subgraph "CLI Interface"
        CMD["python -m run"]
    end
    
    subgraph "Configuration Components"
        ALG["+alg=ALGORITHM"]
        EXP["+experiment=EXPERIMENT"] 
        MODEL["+model=MODEL"]
    end
    
    subgraph "Algorithm Options"
        REP["rep (SERAC)"]
        GTN["gtn (MEND)"]
        ENN["enn (Editable Neural Networks)"]
        LU["lu (Lookup Cache)"]
        FT["ft (Fine-tuning)"]
    end
    
    subgraph "Experiment Types"
        ZSRE["zsre (Question Answering)"]
        FNLI["fnli (Fact Checking)"]
        SENT["sent (Sentiment Editing)"]
    end
    
    subgraph "Model Configurations"
        T5["t5large"]
        BERT["bert-base"]
        BLENDER["blender-small"]
    end
    
    CMD --> ALG
    CMD --> EXP
    CMD --> MODEL
    
    ALG --> REP
    ALG --> GTN
    ALG --> ENN
    ALG --> LU
    ALG --> FT
    
    EXP --> ZSRE
    EXP --> FNLI
    EXP --> SENT
    
    MODEL --> T5
    MODEL --> BERT
    MODEL --> BLENDER
```

Sources: [README.md:28-42]()

### Valid Configuration Combinations

The framework enforces specific algorithm-experiment-model combinations for optimal compatibility:

| Experiment | Required Model | Compatible Algorithms | Task Description |
|------------|---------------|---------------------|------------------|
| `zsre` | `t5large` | All algorithms | Question-answering with T5 |
| `fnli` | `bert-base` | All algorithms | Fact-checking with BERT |
| `sent` | `blender-small` | All algorithms | Sentiment editing with BlenderBot |

### Example Commands

Run SERAC on question-answering task:
```bash
python -m run +alg=rep +experiment=zsre +model=t5large
```

Run fine-tuning baseline on fact-checking:
```bash
python -m run +alg=ft +experiment=fnli +model=bert-base
```

Run ENN on sentiment editing:
```bash
python -m run +alg=enn +experiment=sent +model=blender-small
```

Sources: [README.md:39-42]()

## Execution Flow and System Integration

The framework integrates multiple subsystems through a centralized execution pipeline that handles configuration loading, model initialization, data processing, and algorithm execution.

**System Execution Flow**

```mermaid
flowchart TD
    A["python -m run"] --> B["Hydra Configuration Manager"]
    B --> C["Load Algorithm Config"]
    B --> D["Load Experiment Config"]
    B --> E["Load Model Config"]
    
    C --> F["alg/*.yaml"]
    D --> G["experiment/*.yaml"]
    E --> H["model/*.yaml"]
    
    F --> I["EditableModel Initialization"]
    G --> J["Dataset Loading"]
    H --> K["Base Model Loading"]
    
    I --> L["Algorithm-Specific Setup"]
    J --> M["Batch Generation"]
    K --> N["Model Preparation"]
    
    L --> O["Training/Editing Process"]
    M --> O
    N --> O
    
    O --> P["Evaluation Metrics"]
    P --> Q["Results Logging"]
    Q --> R["Checkpoint Saving"]
```

Sources: [README.md:28-30]()

## Verification and Next Steps

After successful installation and setup, verify the framework is working correctly by running a simple experiment with the lookup cache baseline, which requires minimal computational resources.

### Quick Verification Test

```bash
python -m run +alg=lu +experiment=sent +model=blender-small
```

This command will:
1. Initialize the lookup cache algorithm (`LookupCache` class)
2. Load sentiment editing data (`SentimentDataset` class)
3. Configure the BlenderBot-small model
4. Execute a minimal editing experiment

For comprehensive experiment configuration options, see [Configuration System](#2.2). For detailed algorithm documentation, see [Model Editing Algorithms](#4).

Sources: [README.md:32-37]()

---


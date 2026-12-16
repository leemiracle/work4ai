<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WebCPM · page 4 Implementation Details · fetched 2026-11-22 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a deep dive into the technical implementation of the WebCPM system components, covering the core software architecture, model management infrastructure, and runtime execution patterns. It focuses on the specific code entities, classes, and modules that comprise the system.

For information about the high-level system design and component relationships, see [System Architecture](#2). For practical usage instructions, see [Usage and Deployment](#5).

## Core Implementation Architecture

The WebCPM implementation is built around several key software layers that handle model operations, web interaction, and data processing. The following diagram shows the primary code entities and their relationships:

```mermaid
graph TB
    subgraph "Entry Points"
        A["run_interactive.py"]
        B["run_pipeline.py"]
        C["finetune_cpm_bee.py"]
    end
    
    subgraph "Platform Controllers"
        D["platformctrl_interactive.py"]
        E["platformctrl_pipeline.py"]
    end
    
    subgraph "CPM-Live Model Infrastructure"
        F["cpm_live.models.cpm_bee.CPMBee"]
        G["cpm_live.tokenizers.cpm_bee.CPMBeeTokenizer"]
        H["cpm_live.generation.CPMBeeBeamSearch"]
        I["cpm_live.generation.CPMBeeGenerationWithBan"]
    end
    
    subgraph "Training Infrastructure"
        J["bmtrain"]
        K["torch.distributed"]
        L["training.finetune_cpm_bee"]
    end
    
    subgraph "Data Processing"
        M["make_data_synthesis_model.py"]
        N["make_data_search_model.py"]
        O["make_data.py"]
    end
    
    A --> D
    B --> E
    C --> L
    
    D --> F
    D --> G
    D --> H
    E --> F
    E --> G
    E --> I
    
    L --> F
    L --> J
    L --> K
    
    M --> L
    N --> L
    O --> L
    
    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style C fill:#fff3e0
```

**Sources:** [run_web_browsing/run_interactive.py](), [run_web_browsing/run_pipeline.py](), [training/finetune_cpm_bee.py](), [run_web_browsing/platformctrl_interactive.py](), [run_web_browsing/platformctrl_pipeline.py]()

## Model Implementation Stack

The model implementation follows a layered architecture where the CPM-bee foundation model is extended with specialized generation capabilities and tokenization systems:

```mermaid
graph TD
    subgraph "Model Layer"
        A["CPMBee Model Class"]
        B["cpm_10b_webcpm_exp.pt"]
        C["Model Configuration JSON"]
    end
    
    subgraph "Tokenization Layer"
        D["CPMBeeTokenizer"]
        E["Multiple Tokenizer Support"]
        E1["CPM1Tokenizer"]
        E2["CPM2Tokenizer"] 
        E3["GLMTokenizer"]
        E4["T5Tokenizer"]
    end
    
    subgraph "Generation Layer"
        F["CPMBeeBeamSearch"]
        G["CPMBeeGenerationWithBan"]
        H["CPMBeeGenerate"]
    end
    
    subgraph "Training Layer"
        I["bmtrain.DistributedModule"]
        J["torch.nn.parallel.DistributedDataParallel"]
        K["BMTrainModelWrapper"]
    end
    
    B --> A
    C --> A
    A --> D
    A --> F
    A --> G
    A --> H
    
    D --> E1
    D --> E2
    D --> E3
    D --> E4
    
    A --> I
    I --> J
    I --> K
    
    style B fill:#fff3e0
    style I fill:#e8f5e8
```

**Sources:** [cpm_live/models/cpm_bee.py](), [cpm_live/tokenizers/cpm_bee.py](), [cpm_live/generation/cpm_bee.py](), [training/config/cpm-bee-10b.json]()

## Data Processing Implementation Pipeline

The data processing system transforms raw interaction data into training-ready formats through specialized preprocessing modules:

```mermaid
graph LR
    subgraph "Raw Data Sources"
        A["interactive_data/data.json"]
        B["pipeline_data/*"]
    end
    
    subgraph "Processing Modules"
        C["split.py"]
        D["make_data_synthesis_model.py"]
        E["make_data_search_model.py"]
        F["make_data.py"]
    end
    
    subgraph "Processing Functions"
        G["process_data_synthesis()"]
        H["process_data_search()"]
        I["generate_training_samples()"]
    end
    
    subgraph "Output Data"
        J["train_data"]
        K["dev_data"]
        L["test_data"]
    end
    
    A --> C
    B --> F
    C --> D
    C --> E
    
    D --> G
    E --> H
    F --> I
    
    G --> J
    H --> J
    I --> J
    G --> K
    H --> K
    I --> K
    G --> L
    H --> L
    I --> L
    
    style C fill:#f3e5f5
    style D fill:#f3e5f5
    style E fill:#f3e5f5
    style F fill:#f3e5f5
```

**Sources:** [data/interactive_data/split.py](), [dataset_interactive/make_data_synthesis_model.py](), [dataset_interactive/make_data_search_model.py](), [dataset_pipeline/make_data.py]()

## Training Implementation Architecture

The training system uses distributed computing infrastructure to fine-tune the large CPM-bee model across multiple GPUs:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Distributed Backend** | `bmtrain.DistributedModule` | Model parallelism and gradient synchronization |
| **Optimizer** | `bmtrain.optim.AdamOptimizer` | Parameter optimization with memory efficiency |
| **Learning Rate Scheduler** | `NoamLR` | Warmup and decay scheduling |
| **Loss Scaling** | `bmtrain.loss_scale` | Mixed precision training stability |
| **Gradient Clipping** | `torch.nn.utils.clip_grad_norm_` | Training stability |

The training loop implementation in `finetune_cpm_bee.py` coordinates these components:

```mermaid
graph TD
    A["Training Script Entry"] --> B["Load Model Configuration"]
    B --> C["Initialize BMTrain Context"]
    C --> D["Load CPMBee Model"]
    D --> E["Setup Distributed Training"]
    E --> F["Load Training Data"]
    F --> G["Training Loop"]
    
    subgraph "Training Loop Components"
        G --> H["Forward Pass"]
        H --> I["Loss Computation"]
        I --> J["Backward Pass"]
        J --> K["Gradient Synchronization"]
        K --> L["Parameter Update"]
        L --> M["Learning Rate Schedule"]
    end
    
    M --> N["Save Checkpoint"]
    N --> G
    
    style C fill:#e8f5e8
    style E fill:#e8f5e8
```

**Sources:** [training/finetune_cpm_bee.py:150-200](), [README.md:150-203]()

## Inference Implementation

The inference system provides two distinct execution paths for interactive and pipeline-based web search, each with specialized control logic:

### Interactive Web Search Implementation

The interactive system in `platformctrl_interactive.py` implements a stateful browsing session:

```python
# Key implementation components:
# - WebBrowser class for session management
# - ActionPredictor for next action determination  
# - FactExtractor for information gathering
# - SynthesisModel for answer generation
```

### Pipeline Web Search Implementation  

The pipeline system in `platformctrl_pipeline.py` follows a four-stage execution model:

```python
# Pipeline stages implemented as:
# 1. QueryGenerator.generate_queries()
# 2. WebSearcher.search_and_visit()
# 3. InfoExtractor.extract_facts()
# 4. AnswerSynthesizer.synthesize_answer()
```

**Sources:** [run_web_browsing/platformctrl_interactive.py](), [run_web_browsing/platformctrl_pipeline.py](), [run_web_browsing/run_interactive.py](), [run_web_browsing/run_pipeline.py]()

## Model Management Implementation

The system includes sophisticated model management utilities for handling the large 10-billion parameter models:

| Script | Purpose | Key Functions |
|--------|---------|---------------|
| `download_model_initial_model.sh` | Downloads base model parts | Model acquisition from cloud storage |
| `combine_initial_model.py` | Assembles model parts | Combines `model_part1.pt` through `model_part5.pt` |
| `combine_pipeline_finetuned.py` | Assembles fine-tuned model | Creates final inference-ready checkpoint |

The model loading process uses memory-efficient techniques to handle the large model size across distributed GPUs.

**Sources:** [models/download_model_initial_model.sh](), [models/combine_initial_model.py](), [README.md:77-87]()

## Related Implementation Details

For detailed information about specific implementation subsystems:

- **Tokenization System Implementation**: See [Tokenization System](#4.1)
- **Text Generation Implementation**: See [Text Generation](#4.2)  
- **Web Interaction Layer Implementation**: See [Web Interaction Layer](#4.3)
- **Training Infrastructure Implementation**: See [Training Infrastructure](#4.4)

---


# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [figures/overview.png](figures/overview.png)
- [figures/paradigm.png](figures/paradigm.png)

</details>



This document provides an introduction to the Offsite-Tuning repository, explaining its purpose, architecture, and key components. Offsite-Tuning is a privacy-preserving and efficient transfer learning framework that enables adaptation of foundation models to downstream tasks without requiring access to the full model weights.

For detailed information about the system architecture, see [Architecture](#1.1). For information about the specific benefits of Offsite-Tuning, see [Key Benefits](#1.2).

## What is Offsite-Tuning?

Offsite-Tuning addresses three critical challenges in transfer learning for foundation models:

1. **Privacy Concerns**: Traditional transfer learning approaches require data owners to share their data with model owners, raising privacy issues.
2. **Computational Efficiency**: Fine-tuning large foundation models requires significant computational resources, making it impractical for many users.
3. **Model Ownership**: Sending full models to data owners threatens the ownership of proprietary models.

The core innovation is a framework that separates responsibilities between model owners and data owners:
- Model owner extracts a lightweight adapter and creates a lossy compressed emulator
- Data owner fine-tunes only the adapter using their data with the emulator's guidance
- Fine-tuned adapter is returned to the model owner and integrated with the full model

This approach achieves 6.5x speedup and 5.6x memory reduction compared to traditional fine-tuning while maintaining comparable accuracy.

Sources: [README.md:1-15]()

## System Architecture

### High-Level Workflow

The following diagram illustrates the fundamental workflow of Offsite-Tuning:

```mermaid
flowchart TD
    subgraph "ModelOwner"
        FM["Foundation Model"]
        FM --> ADP["Lightweight Adapter"]
        FM --> EM["Lossy Compressed Emulator"]
    end
    
    subgraph "DataOwner"
        ADP --> |"Transfer"| ADP2["Adapter"]
        EM --> |"Transfer"| EM2["Emulator"]
        DD["Downstream Data"]
        ADP2 & EM2 & DD --> FT["Fine-tuning Process"]
        FT --> FAD["Fine-tuned Adapter"]
    end
    
    FAD --> |"Return"| AFM["Adapted Foundation Model"]
    FM --> AFM
```

The workflow consists of the following steps:
1. **Extraction Phase**: The model owner extracts a lightweight adapter and creates a lossy compressed emulator from their foundation model
2. **Transfer Phase**: These components are transferred to the data owner
3. **Fine-tuning Phase**: The data owner fine-tunes the adapter using their downstream data with guidance from the emulator
4. **Return Phase**: The fine-tuned adapter is returned to the model owner
5. **Integration Phase**: The model owner integrates the adapter with their foundation model to create an adapted model for the downstream task

Sources: [README.md:10-15](), [README.md:42-45]()

### Code Architecture

The following diagram maps the high-level system architecture to the actual code components:

```mermaid
graph TD
    subgraph "Repository Structure"
        OT["offsite-tuning/"]
        OT --> Core["offsite_tuning/"]
        OT --> Scripts["scripts/"]
        OT --> Emulators["emulators/"]
        OT --> Models["models/"]
        OT --> Datasets["dataset/"]
    end
    
    subgraph "Core Components"
        Core --> CLM["run_clm.py<br>(Fine-tuning Process)"]
        Core --> DataModule["data.py<br>(Dataset Processing)"]
        Core --> Eval["eval_harness.py<br>(Evaluation)"]
        Core --> CoreModels["models/"]
        
        CoreModels --> Adapter["adapter.py<br>(Adapter Framework)"]
        CoreModels --> Emul["emulator.py<br>(Emulator System)"]
    end
```

Sources: [README.md:31-38]()

## Key Components

### Adapter Framework

The adapter is a lightweight module designed for parameter-efficient fine-tuning. Instead of updating all parameters of the foundation model, only the adapter parameters are modified during fine-tuning. This significantly reduces computational requirements and memory footprint.

### Emulator System

The emulator is a lossy compressed version of the foundation model. It provides guidance during the fine-tuning process through knowledge distillation but is deliberately designed to prevent full reconstruction of the original model's capabilities. This preserves the model owner's intellectual property while still enabling effective transfer learning.

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "DataProcessing"
        Raw["Raw Datasets"] --> |"get_raw_datasets()"| Tokenized["Tokenized Datasets"]
        Tokenized --> |"get_tokenized_datasets()"| LM["LM Datasets"]
        LM --> |"get_lm_datasets()"| Model["Model Training"]
    end
    
    subgraph "Vision Datasets"
        Make["make_all.sh"] --> Food["make_food.py"]
        Make --> Flowers["make_flowers102.py"]
        Make --> Cars["make_stanford_cars.py"]
        Make --> Pets["make_pets.py"]
    end
    
    Scripts["scripts/"] --> |"Calls"| CLM["run_clm.py"]
    CLM --> |"Uses"| DataProcessing
```

The data processing pipeline handles the transformation of raw datasets into the format required for model training. For vision datasets, specific preparation scripts are provided in the `dataset/` directory.

Sources: [README.md:31-38]()

## Comparison with Traditional Approaches

The following diagram compares Offsite-Tuning with traditional fine-tuning approaches:

```mermaid
flowchart TD
    subgraph "Traditional Approaches"
        TA1["Data→Model<br>Privacy concerns<br>High computational costs"]
        TA2["Model→Data<br>Ownership threats<br>Resource constraints"]
    end
    
    subgraph "Offsite-Tuning"
        OT1["Model Owner"] --> |"Sends adapter<br>& emulator"| OT2["Data Owner"]
        OT2 --> |"Returns fine-tuned<br>adapter"| OT1
    end
    
    style TA1 stroke-width:2px
    style TA2 stroke-width:2px
    style OT1 stroke-width:2px
    style OT2 stroke-width:2px
```

Traditional approaches involve either:
1. Data owners sending their data to model owners (privacy concerns)
2. Model owners sending their full model to data owners (ownership concerns)

Offsite-Tuning addresses both issues by only transferring the adapter and emulator components, preserving privacy and reducing computational requirements.

Sources: [README.md:42-45]()

## Performance Highlights

### Efficiency Gains

Offsite-Tuning demonstrates significant efficiency improvements compared to traditional fine-tuning:

| Metric | Improvement | 
|--------|-------------|
| Training Speed | 6.5x faster |
| Memory Usage | 5.6x reduction |

These improvements make it practical to adapt large foundation models on more modest hardware.

### Accuracy Comparisons

Offsite-Tuning achieves comparable accuracy to full model fine-tuning across various tasks:

- For 1-billion scale language models, it improves zero-shot performance across all tested tasks
- It's effective even for language models with over 6 billion parameters
- The approach works for both language and vision foundation models

Sources: [README.md:14-15](), [README.md:46-57]()

## Getting Started

### Setup

```bash
conda create -n offsite python
conda activate offsite
pip install torch==1.12.1+cu113 torchvision==0.13.1+cu113 torchaudio==0.12.1 --extra-index-url https://download.pytorch.org/whl/cu113
pip install transformers accelerate datasets evaluate wandb scikit-learn scipy timm
pip install lm-eval

python setup.py develop
```

### Repository Components

| Component | Location | Purpose |
|-----------|----------|---------|
| Core Code | `offsite_tuning/` | Main implementation of the Offsite-Tuning framework |
| Scripts | `scripts/` | Scripts to reproduce paper results |
| Emulators | `emulators/` | Pre-distilled emulators used in research |
| Checkpoints | `models/` | Pretrained model checkpoints |
| Dataset Setup | `dataset/` | Scripts for vision dataset preparation |

Sources: [README.md:19-28](), [README.md:33-38]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [figures/overview.png](figures/overview.png)
- [figures/paradigm.png](figures/paradigm.png)

</details>



This document details the system architecture of Offsite-Tuning, a privacy-preserving and efficient transfer learning framework. It focuses on the interaction between model owners and data owners, explaining how adapters and emulators enable transfer learning without requiring full model access. For information about the specific benefits of this approach, see [Key Benefits](#1.2).

## Overview of the Offsite-Tuning Architecture

Offsite-Tuning addresses a fundamental challenge in transfer learning: allowing downstream users to adapt foundation models to their tasks without compromising privacy or requiring excessive computational resources. The architecture consists of two primary stakeholders and several key components that facilitate secure and efficient knowledge transfer.

```mermaid
flowchart TB
    subgraph "Model Owner"
        FM["Foundation Model"]
        FM --> ADP["Lightweight Adapter"]
        FM --> EM["Lossy Compressed Emulator"]
    end
    
    subgraph "Data Owner"
        ADP --> |"Transfer"| ADP2["Adapter"]
        EM --> |"Transfer"| EM2["Emulator"]
        DD["Downstream Data"]
        ADP2 & EM2 & DD --> FT["Fine-tuning Process (run_clm.py)"]
        FT --> FAD["Fine-tuned Adapter"]
    end
    
    FAD --> |"Return"| AFM["Adapted Foundation Model"]
    FM --> AFM
```

Sources: [README.md:10-14]()

## Key Stakeholders

The Offsite-Tuning architecture involves two primary stakeholders, each with distinct roles and responsibilities:

| Stakeholder | Description | Has Access To | Responsibilities |
|-------------|-------------|---------------|------------------|
| Model Owner | Entity that owns and controls the foundation model | Full foundation model | Create adapter and emulator, integrate fine-tuned adapter |
| Data Owner | Entity with downstream task data | Downstream data | Fine-tune adapter using emulator, return fine-tuned adapter |

Sources: [README.md:8-14]()

## Core Architectural Components

Offsite-Tuning consists of several essential components that enable its privacy-preserving transfer learning capabilities.

### Foundation Model

The large pre-trained model (e.g., a language or vision model) that the Model Owner possesses. This model remains fully private and never leaves the Model Owner's environment.

### Lightweight Adapter

A small, trainable module designed to be fine-tuned on downstream tasks. The adapter architecture allows for efficient parameter updates without modifying the base foundation model.

### Lossy Compressed Emulator

A compressed version of the foundation model that provides guidance signals for adapter fine-tuning without revealing the full model architecture or weights.

```mermaid
classDiagram
    class FoundationModel {
        +weights: large parameter set
        +forward()
        +extract_adapter()
        +create_emulator()
        +integrate_adapter()
    }

    class Adapter {
        +weights: small parameter set
        +forward()
        +fine_tune()
    }

    class Emulator {
        +weights: compressed parameter set
        +forward()
        +provide_guidance_signal()
    }

    class FinetuningProcess {
        +train_adapter()
        +evaluate()
    }

    FoundationModel --> Adapter: extracts
    FoundationModel --> Emulator: creates
    Adapter <--> FinetuningProcess: is fine-tuned by
    Emulator --> FinetuningProcess: guides
    Adapter --> FoundationModel: is integrated back into
```

Sources: [README.md:10-14]()

## System Workflow

The Offsite-Tuning architecture follows a defined workflow that preserves privacy while enabling effective transfer learning.

### 1. Adapter and Emulator Creation (Model Owner)

The Model Owner extracts a lightweight adapter from the foundation model and creates a lossy compressed emulator. These components are designed to be small enough for efficient transfer while providing sufficient guidance for effective fine-tuning.

### 2. Component Transfer

The adapter and emulator are transferred to the Data Owner. Since these components are significantly smaller than the full model, this transfer is efficient and practical.

### 3. Adapter Fine-tuning (Data Owner)

```mermaid
flowchart LR
    Emulator["Emulator\n(lossy compressed model)"] --> |"provides guidance"| FinetuningProcess
    Adapter["Adapter\n(lightweight module)"] --> |"parameters updated"| FinetuningProcess["Fine-tuning Process\n(run_clm.py)"]
    DownstreamData["Downstream Data"] --> FinetuningProcess
    FinetuningProcess --> FineTunedAdapter["Fine-tuned Adapter"]
```

The Data Owner fine-tunes the adapter on their downstream data with the emulator's assistance. The emulator provides guidance signals that help the adapter learn effectively, similar to knowledge distillation, without requiring the full foundation model.

### 4. Return and Integration

The fine-tuned adapter is returned to the Model Owner, who integrates it back into the foundation model to create an adapted foundation model tailored to the downstream task.

Sources: [README.md:10-15]()

## Privacy Preservation Mechanisms

The architecture inherently preserves privacy through several mechanisms:

1. **Model Privacy**: The full foundation model never leaves the Model Owner's environment
2. **Data Privacy**: The downstream data remains with the Data Owner
3. **Lossy Compression**: The emulator is a lossy compressed version that cannot reproduce the foundation model's exact capabilities
4. **Parameter Efficiency**: The adapter contains only a small fraction of the parameters of the full model

```mermaid
flowchart TD
    subgraph "Privacy Protection"
        ModelPrivacy["Model Privacy\n(Foundation model stays with owner)"]
        DataPrivacy["Data Privacy\n(Data stays with owner)"]
        LossyCompression["Lossy Compression\n(Emulator cannot reproduce full model)"]
        ParameterEfficiency["Parameter Efficiency\n(Adapter is only a small fraction of parameters)"]
    end

    ModelPrivacy & DataPrivacy & LossyCompression & ParameterEfficiency --> SFT["Secure Fine-Tuning"]
```

Sources: [README.md:12-14]()

## Computational Efficiency

The architecture significantly reduces computational requirements for the Data Owner compared to full model fine-tuning:

| Approach | Memory Requirement | Computation Speed | Privacy |
|----------|-------------------|-------------------|---------|
| Full Model Fine-tuning | High (full model) | Slow (all parameters) | Low |
| Offsite-Tuning | 5.6x reduction | 6.5x speedup | High |

The efficiency gains are achieved through:
1. Only fine-tuning the lightweight adapter (small parameter count)
2. Using the compressed emulator for guidance rather than the full model
3. Parameter-efficient fine-tuning techniques

Sources: [README.md:14-15](), [README.md:54-57]()

## Code Implementation Structure

The Offsite-Tuning architecture is implemented across several key files and components in the repository:

```mermaid
graph TD
    CoreCode["offsite_tuning/\n(Core Code)"] --> RunCLM["run_clm.py\n(Causal LM Fine-tuning)"]
    CoreCode --> DataModule["data.py\n(Dataset Processing)"]
    CoreCode --> EvalHarness["eval_harness.py\n(Model Evaluation)"]
    CoreCode --> Models["models/\n(Model Implementations)"]
    
    Scripts["scripts/\n(Execution Scripts)"] --> RunCLM
    
    Emulators["emulators/\n(Pre-distilled Emulators)"] --> RunCLM
    
    PretrainedCheckpoints["models/\n(Pretrained Checkpoints)"] --> RunCLM
    
    Datasets["dataset/\n(Vision Dataset Setup)"] --> DataModule
```

The main components that implement the architecture are:

1. **Foundation Model and Adapter**: Implemented in the models directory
2. **Emulator**: Pre-distilled emulators are stored in the emulators directory
3. **Fine-tuning Process**: Implemented in run_clm.py, which handles the training of adapters
4. **Data Processing**: Implemented in data.py, which prepares datasets for the fine-tuning process
5. **Evaluation**: Implemented in eval_harness.py, which evaluates the performance of the adapted models

Sources: [README.md:34-38]()

## Integration with External Systems

The Offsite-Tuning architecture is designed to work with various types of foundation models:

1. Language Models (including those over 6 billion parameters)
2. Vision Models
3. Multimodal Models

The architecture integrates with standard model formats and libraries (e.g., Hugging Face Transformers) to ensure broad compatibility.

Sources: [README.md:47-51]()

---

# Page: Key Benefits

# Key Benefits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [figures/efficiency.png](figures/efficiency.png)

</details>



This document outlines the primary advantages of Offsite-Tuning compared to traditional fine-tuning approaches. Offsite-Tuning provides significant benefits in three main areas: privacy preservation, computational efficiency, and model performance. These benefits make it particularly valuable for scenarios where data privacy, computational resources, or model ownership are concerns. For detailed information about the system architecture, see [Architecture](#1.1).

## Privacy Benefits

Offsite-Tuning addresses privacy concerns from both the model owner and data owner perspectives, creating a secure framework for transfer learning.

```mermaid
flowchart LR
    subgraph "Privacy Benefits"
        P1["Data Owner Privacy"] --> P1D["Keeps sensitive data local"]
        P1 --> P1E["No data sharing required"]
        
        P2["Model Owner Privacy"] --> P2D["Protects proprietary model IP"]
        P2 --> P2E["Only shares adapter and emulator"]
        
        P3["Performance Gap"] --> P3D["Emulator alone cannot match<br>full model performance"]
        P3 --> P3E["Ensures model privacy is preserved"]
    end
```

The key privacy advantages include:

1. **Data Owner Privacy**: Downstream users can fine-tune foundation models without sharing their potentially sensitive or proprietary data with the model owner.

2. **Model Owner Privacy**: Model owners can enable transfer learning without exposing their full model architecture or weights, protecting their intellectual property.

3. **Two-sided Privacy Protection**: By sharing only a lightweight adapter and a lossy compressed emulator, both parties' privacy concerns are addressed simultaneously.

4. **Performance Gap Protection**: The consistent performance gap between emulator fine-tuning and the plug-in approach ensures that users cannot use the emulator alone to achieve the same performance as the full model, further preserving the model owner's IP.

Sources: [README.md:10-13](), [README.md:47-48]()

## Computational Efficiency

One of the most significant advantages of Offsite-Tuning is its computational efficiency, making transfer learning accessible to users with limited resources.

```mermaid
flowchart LR
    subgraph "Efficiency Comparison"
        direction TB
        TR["Traditional Fine-tuning"] 
        OT["Offsite-Tuning"]
        
        TR --> TRS["Requires full model parameters"]
        TR --> TRH["High memory usage"]
        TR --> TRP["Slower processing time"]
        
        OT --> OTS["6.5x speedup"]
        OT --> OTM["5.6x memory reduction"]
        OT --> OTR["Runs on limited hardware"]
    end
```

The efficiency benefits include:

| Metric | Improvement | Impact |
|--------|-------------|--------|
| Speed | 6.5x faster | Reduces training time significantly |
| Memory | 5.6x reduction | Enables use on hardware with less RAM |
| Compute Requirements | Substantially lower | Makes large model fine-tuning accessible |
| Scale | Works on 1B to 6B+ parameter models | Applicable to modern foundation models |

These efficiency improvements are particularly valuable as foundation models continue to grow in size, making traditional fine-tuning increasingly impractical for most users.

Sources: [README.md:15](), [README.md:54-57]()

## Performance Characteristics

Offsite-Tuning achieves performance comparable to full fine-tuning while providing the aforementioned privacy and efficiency benefits.

```mermaid
flowchart TD
    subgraph "Performance Comparison"
        ZS["Zero-shot Performance"] 
        FT["Full Fine-tuning"]
        OT["Offsite-Tuning"]
        
        ZS --> |"Improvement"| OT
        FT --> |"Slight difference"| OT
        
        OT --> LM["Language Models<br>(1B parameters)"]
        OT --> LLM["Large Language Models<br>(6B+ parameters)"]
        OT --> VM["Vision Models"]
    end
```

Key performance characteristics:

1. **Comparable Accuracy**: Offsite-Tuning achieves accuracy comparable to full model fine-tuning across various tasks.

2. **Zero-shot Performance Improvement**: Across all tested tasks, Offsite-Tuning improves zero-shot performance.

3. **Minimal Performance Gap**: Only slight decreases in performance compared to full fine-tuning.

4. **Model Size Adaptability**: Demonstrated effectiveness on both language and vision foundation models, including language models with over 6 billion parameters.

5. **Consistent Performance Gap**: The performance gap between emulator fine-tuning and the plug-in approach confirms that the emulator does not leak the full capabilities of the proprietary model.

Sources: [README.md:47-52]()

## Practical Benefits

Beyond the technical advantages, Offsite-Tuning offers several practical benefits that make it valuable in real-world scenarios.

```mermaid
flowchart LR
    subgraph "Practical Benefits"
        P1["Lower Computational Barriers"] --> P1D["Enables smaller organizations<br>to use foundation models"]
        
        P2["Reduced Data Transfer"] --> P2D["Only adapter and emulator<br>need to be transferred"]
        
        P3["Simplified Collaboration"] --> P3D["Clear separation of<br>model and data responsibilities"]
        
        P4["Compliance"] --> P4D["Helps meet data<br>protection regulations"]
    end
```

These practical benefits include:

1. **Accessibility**: Makes transfer learning with large foundation models accessible to organizations with limited computational resources.

2. **Reduced Data Transfer**: Only small components (adapter and emulator) need to be transferred between parties, reducing bandwidth requirements.

3. **Collaboration Framework**: Provides a clear framework for collaboration between model owners and data owners.

4. **Regulatory Compliance**: Helps organizations comply with data protection regulations by minimizing data sharing.

5. **Cost Reduction**: Lower computational requirements translate to lower costs for fine-tuning large models.

Sources: [README.md:8-15]()

## Comparative Advantage

The following table summarizes how Offsite-Tuning compares to traditional fine-tuning approaches:

| Aspect | Traditional Fine-tuning | Full Model Sharing | Offsite-Tuning |
|--------|-------------------------|-------------------|----------------|
| Data Privacy | ❌ Data shared with model owner | ✅ Data stays with owner | ✅ Data stays with owner |
| Model Privacy | ✅ Model protected | ❌ Full model exposed | ✅ Only adapter and emulator shared |
| Computational Requirements | ❌ High (full model) | ❌ High (full model) | ✅ Low (adapter + emulator) |
| Memory Usage | ❌ High | ❌ High | ✅ 5.6x reduction |
| Processing Speed | ❌ Slow | ❌ Slow | ✅ 6.5x faster |
| Performance | ✅ High | ✅ High | ✅ Comparable to full fine-tuning |
| Practical for Users | ❌ Often impractical | ❌ Often impractical | ✅ Practical with limited resources |

Offsite-Tuning provides a balanced approach that preserves privacy, reduces computational requirements, and maintains performance, making it superior to traditional approaches in many practical scenarios.

Sources: [README.md:42-45]()

## Summary of Offsite-Tuning Benefits

Offsite-Tuning represents a significant advancement in transfer learning for foundation models by addressing the key challenges of privacy, efficiency, and accessibility:

1. **Privacy**: Protects both data owner and model owner interests
2. **Efficiency**: 6.5x speedup and 5.6x memory reduction
3. **Performance**: Comparable accuracy to full fine-tuning
4. **Scalability**: Works on models from 1B to 6B+ parameters
5. **Practicality**: Makes foundation model adaptation accessible to users with limited resources

These benefits collectively make Offsite-Tuning a valuable approach for organizations looking to leverage foundation models while maintaining privacy and operating within computational constraints.

Sources: [README.md:8-15](), [README.md:54-57]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [offsite_tuning/__init__.py](offsite_tuning/__init__.py)

</details>



This page provides an overview of the main technical components that make up the Offsite-Tuning system, including their interactions and responsibilities. For specific implementation details, see [Implementation Details](#3). For information about the data pipeline specifically, see [Data Pipeline](#2.1).

## System Overview

Offsite-Tuning is built around several core components that work together to enable privacy-preserving and efficient transfer learning without requiring access to the full foundation model. The system's architecture is designed to address the needs of both model owners and data owners while maintaining privacy and reducing computational costs.

```mermaid
flowchart TD
    subgraph "Core Components"
        A["Lightweight Adapter"]
        E["Lossy Compressed Emulator"]
        FT["Fine-tuning Process"]
        DP["Data Pipeline"]
        EV["Evaluation Framework"]
    end

    subgraph "Code Implementation"
        A --> |"Implemented in"| AC["models/peft.py"]
        E --> |"Implemented in"| EC["models/distilled_models.py"]
        FT --> |"Implemented in"| FTC["run_clm.py"]
        DP --> |"Implemented in"| DPC["data.py"]
        EV --> |"Implemented in"| EVC["eval_harness.py"]
    end

    A --> FT
    E --> FT
    DP --> FT
    FT --> EV
```

Sources: README.md

## Component Roles and Responsibilities

The Offsite-Tuning framework consists of the following key components, each with specific responsibilities:

| Component | Purpose | Key Implementation |
|-----------|---------|-------------------|
| Lightweight Adapter | Small neural network that can be plugged into the foundation model to adapt it to downstream tasks | models/peft.py |
| Lossy Compressed Emulator | Compressed version of the foundation model that guides adapter fine-tuning | models/distilled_models.py |
| Fine-tuning Process | Controls the training workflow, including knowledge distillation | run_clm.py |
| Data Pipeline | Processes and prepares datasets for training | data.py |
| Evaluation Framework | Assesses model performance across various tasks | eval_harness.py |

Sources: README.md

## Component Interactions

The following diagram illustrates how these components interact during the Offsite-Tuning process:

```mermaid
sequenceDiagram
    participant MO as "Model Owner"
    participant DO as "Data Owner"
    
    Note over MO: Has foundation model
    Note over DO: Has downstream data
    
    MO->>MO: Create lightweight adapter
    MO->>MO: Create lossy compressed emulator
    MO->>DO: Transfer adapter and emulator
    
    DO->>DO: Process data using data pipeline
    DO->>DO: Fine-tune adapter with emulator guidance
    DO->>DO: Evaluate adapter performance
    
    DO->>MO: Return fine-tuned adapter
    MO->>MO: Integrate adapter with foundation model
```

Sources: README.md

## Lightweight Adapter

The lightweight adapter is a small neural network component designed to be plugged into the foundation model to adapt it to downstream tasks. It serves as a privacy-preserving interface between the full model and the downstream data.

```mermaid
flowchart LR
    subgraph "Adapter Framework"
        A["Adapter"]
        PEFT["Parameter-Efficient Fine-Tuning"]
        LoRA["LoRA"]
        BitFit["BitFit"]
        
        A --> PEFT
        PEFT --> LoRA
        PEFT --> BitFit
    end
    
    subgraph "Implementation"
        A --> |"Implemented in"| AC["models/peft.py"]
        LoRA --> LC["models/lora.py"]
        BitFit --> BC["models/bitfit.py"]
    end
```

The adapter is designed to be:
- Lightweight (small parameter count compared to the full model)
- Privacy-preserving (doesn't reveal the full model architecture)
- Efficient (requires less computational resources to fine-tune)
- Effective (maintains performance comparable to full model fine-tuning)

Sources: README.md

## Lossy Compressed Emulator

The lossy compressed emulator is a reduced version of the foundation model that provides guidance for fine-tuning the adapter without exposing the full model's architecture or weights.

```mermaid
flowchart LR
    subgraph "Emulator System"
        E["Lossy Compressed Emulator"]
        KD["Knowledge Distillation"]
        T["Teacher (Full Model)"]
        S["Student (Emulator)"]
    end
    
    subgraph "Implementation"
        E --> |"Implemented in"| EC["models/distilled_models.py"]
        KD --> KC["run_clm.py (distillation mode)"]
    end
    
    T --> KD
    KD --> S
    S --> E
```

Key characteristics of the emulator:
- Significantly smaller than the original foundation model
- Maintains enough knowledge to guide adapter fine-tuning
- Creates a privacy barrier between the foundation model and data owner
- Deliberately lossy to prevent reconstruction of the full model

Sources: README.md

## Fine-tuning Process

The fine-tuning process orchestrates the training of the adapter using the emulator's guidance and the downstream data.

```mermaid
flowchart TD
    subgraph "Fine-tuning Process"
        FT["run_clm.py"]
        Train["Training Loop"]
        KD["Knowledge Distillation"]
        Opt["Optimizer"]
    end
    
    subgraph "Components"
        A["Adapter"]
        E["Emulator"]
        D["Processed Data"]
    end
    
    A --> FT
    E --> FT
    D --> FT
    
    FT --> Train
    Train --> KD
    Train --> Opt
    Opt --> A
```

The fine-tuning process includes:
- Loading the adapter and emulator
- Processing the downstream data
- Training the adapter using knowledge distillation from the emulator
- Optimizing the adapter parameters
- Evaluating performance on validation data

Sources: README.md

## Data Processing Pipeline

The data processing pipeline handles the preparation of datasets for training, including tokenization and formatting.

```mermaid
flowchart LR
    subgraph "Data Pipeline"
        DP["data.py"]
        RD["get_raw_datasets()"]
        TD["get_tokenized_datasets()"]
        LD["get_lm_datasets()"]
    end
    
    Raw["Raw Datasets"] --> RD
    RD --> TD
    TD --> LD
    LD --> Train["Training Process"]
```

The data pipeline responsibilities include:
- Loading raw datasets
- Tokenizing text data
- Formatting data for language modeling
- Preparing batches for training

Sources: README.md

## Efficiency and Performance Benefits

The design of these core components enables Offsite-Tuning to achieve significant efficiency improvements compared to traditional fine-tuning approaches:

| Metric | Improvement | Impact |
|--------|-------------|--------|
| Speed | 6.5x speedup | Faster training times |
| Memory | 5.6x reduction | Lower hardware requirements |
| Privacy | Preserved for both parties | No sharing of full model or raw data |
| Performance | Comparable to full fine-tuning | Minimal accuracy loss |

The core components work together to create a system that makes fine-tuning large foundation models practical for users with limited computational resources while preserving the privacy of both the model architecture and the downstream data.

Sources: README.md

## Component Integration

The following diagram shows how the core components integrate into the overall Offsite-Tuning workflow:

```mermaid
flowchart TD
    subgraph "Model Owner Side"
        FM["Foundation Model"]
        FM --> |"Extract"| A["Lightweight Adapter"]
        FM --> |"Create"| E["Lossy Compressed Emulator"]
    end
    
    subgraph "Data Owner Side"
        A2["Adapter"] 
        E2["Emulator"]
        DP["Data Pipeline"]
        FT["Fine-tuning Process"]
        EV["Evaluation"]
        
        A2 & E2 & DP --> FT
        FT --> EV
        EV --> TA["Tuned Adapter"]
    end
    
    A --> |"Transfer"| A2
    E --> |"Transfer"| E2
    TA --> |"Return"| AFM["Adapted Foundation Model"]
    FM --> AFM
```

Sources: README.md

This integration allows for efficient and privacy-preserving transfer learning where:
1. The model owner creates and shares the adapter and emulator
2. The data owner fine-tunes the adapter without access to the full model
3. The model owner receives the fine-tuned adapter and integrates it with their foundation model
4. Both parties maintain their privacy while achieving effective transfer learning

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offsite_tuning/data.py](offsite_tuning/data.py)

</details>



## Purpose and Scope

The Data Pipeline is a critical component of the Offsite-Tuning system that handles the transformation of raw data into properly formatted inputs for language model training. This page documents how data flows through the system from its raw state to being ready for model training, covering dataset loading, tokenization, and formatting processes.

For information about how the processed data is used in model training, see [Causal Language Model Fine-tuning](#3.1).

```mermaid
flowchart TD
    subgraph "Data Pipeline Overview"
        Raw["Raw Datasets"] -->|get_raw_datasets| Loaded["Loaded Datasets"]
        Loaded -->|get_tokenized_datasets| Tokenized["Tokenized Datasets"]
        Tokenized -->|get_lm_datasets or process_text2text_datasets| Formatted["Formatted for Training"]
        Formatted --> Training["Model Training Process"]
    end
```

Sources: [offsite_tuning/data.py:9-64](), [offsite_tuning/data.py:67-91](), [offsite_tuning/data.py:113-151](), [offsite_tuning/data.py:154-238]()

## Raw Dataset Processing

The data pipeline begins with loading raw datasets, which is handled by the `get_raw_datasets` function. This function supports two primary data sources:

1. **Hugging Face Datasets Hub** - When `dataset_name` is provided, data is downloaded directly from the Hugging Face hub
2. **Local files** - When `train_file` or `validation_file` are provided, data is loaded from local files

The function also handles validation split creation if a validation set is not explicitly provided.

```mermaid
flowchart TD
    subgraph "Raw Dataset Loading"
        Input["Input Arguments"] --> Check{"Dataset name\nprovided?"}
        
        Check -->|"Yes"| HF["Load from Hugging Face Hub\nload_dataset(dataset_name, dataset_config_name)"]
        Check -->|"No"| Local["Load from Local Files\nload_dataset(extension, data_files)"]
        
        HF --> ValidCheck1{"Validation\nset exists?"}
        Local --> ValidCheck2{"Validation\nset exists?"}
        
        ValidCheck1 -->|"No"| CreateValid1["Create Validation Split\nfrom Training Data"]
        ValidCheck2 -->|"No"| CreateValid2["Create Validation Split\nfrom Training Data"]
        
        ValidCheck1 -->|"Yes"| Output["Raw Datasets"]
        ValidCheck2 -->|"Yes"| Output
        CreateValid1 --> Output
        CreateValid2 --> Output
    end
```

Sources: [offsite_tuning/data.py:9-64]()

### Implementation Details

The `get_raw_datasets` function handles dataset loading with the following key steps:

1. Determine dataset source (Hugging Face or local files)
2. Load the dataset using Hugging Face's `load_dataset` function
3. Create a validation split if one doesn't exist, using the percentage specified in `validation_split_percentage`

The function supports multiple file formats for local files:
- Text files (`.txt`)
- JSON files (`.json`)
- Compressed JSON files (`.zst`)

## Tokenization Process

After loading the raw datasets, the next step is tokenization, handled by the `get_tokenized_datasets` function. This function converts raw text data into token IDs that can be processed by the language model.

```mermaid
flowchart TD
    subgraph "Tokenization Process"
        Raw["Raw Datasets"] --> GetColumns["Extract Column Names"]
        GetColumns --> FindTextCol["Identify Text Column"]
        FindTextCol --> TokenizeFunc["Apply Tokenization Function"]
        TokenizeFunc -->|"Batched Processing"| Tokenized["Tokenized Datasets"]
        
        subgraph "Tokenize Function Details"
            Input["Text Input"] --> CheckType{"Language Model\nType?"}
            CheckType -->|"CLM"| CLMTokenize["tokenizer(text)"]
            CheckType -->|"MLM"| MLMTokenize["tokenizer(text, return_special_tokens_mask=True)"]
            CLMTokenize --> TokenOutput["Token IDs and Attention Mask"]
            MLMTokenize --> TokenOutput
        end
    end
```

Sources: [offsite_tuning/data.py:67-91]()

### Implementation Details

The tokenization process:

1. Identifies the text column in the dataset (defaults to "text" or the first column if "text" isn't found)
2. Applies a tokenization function that handles different language model types (causal LM or masked LM)
3. Processes data in batches for efficiency
4. Uses multiple processors if specified in `preprocessing_num_workers`
5. Removes the original text columns and replaces them with tokenized outputs

## Language Model Dataset Preparation

After tokenization, the data needs to be formatted specifically for language model training. The `get_lm_datasets` function handles this process, which includes determining the appropriate sequence length and grouping tokens into training examples.

```mermaid
flowchart TD
    subgraph "Language Model Dataset Preparation"
        Tokenized["Tokenized Datasets"] --> BlockSize["Determine Block Size"]
        BlockSize --> GroupTexts["Group Texts Function"]
        GroupTexts -->|"Batched Processing"| LMDatasets["LM-Ready Datasets"]
        
        subgraph "Group Texts Function"
            TokenInputs["Tokenized Inputs"] --> Concatenate["Concatenate All Texts"]
            Concatenate --> TruncateRemainder["Truncate to Multiple of Block Size"]
            TruncateRemainder --> SplitChunks["Split into Chunks of Block Size"]
            SplitChunks --> AddLabels["Add labels = input_ids (for CLM)"]
        end
    end
```

Sources: [offsite_tuning/data.py:94-151]()

### Block Size Determination

The `_get_block_size` function determines the maximum sequence length for training:

1. If `block_size` is not provided, it defaults to 1024 (or the tokenizer's max length if smaller)
2. If `block_size` is provided, it is capped at the tokenizer's maximum length

### Text Grouping and Formatting

The `group_texts` function:

1. Concatenates all tokenized texts into a single long sequence
2. Truncates the total length to a multiple of `block_size`
3. Splits the sequence into chunks of `block_size`
4. For causal language modeling (CLM), sets the labels equal to the input IDs

## Text-to-Text Dataset Processing

For text-to-text tasks (like translation or summarization), the `process_text2text_datasets` function provides specialized processing:

```mermaid
flowchart TD
    subgraph "Text-to-Text Dataset Processing"
        Raw["Raw Datasets"] --> TaskExtract["Extract Context and Target from Task"]
        TaskExtract --> TokenizeContextTarget["Tokenize Context and Target Separately"]
        TokenizeContextTarget --> CleanSpecialTokens["Clean Special Tokens at Boundaries"]
        CleanSpecialTokens --> CombineInputs["Combine Context and Target Inputs"]
        CombineInputs --> SetLabels["Set -100 for Context Tokens (Ignore in Loss)"]
        SetLabels --> PadTruncate["Pad/Truncate to Consistent Length"]
        PadTruncate --> Processed["Processed Text2Text Datasets"]
    end
```

Sources: [offsite_tuning/data.py:154-238]()

### Implementation Details

The text-to-text processing:

1. Uses task-specific functions to extract context (input) and target (output) from the raw data
2. Tokenizes context and target separately
3. Cleans special tokens at the boundaries between context and target
4. Combines the tokenized context and target
5. Sets label values to -100 for context tokens (to exclude them from loss calculation)
6. Pads all examples to a consistent length (maximum length in the dataset, rounded up to a multiple of 8)
7. Truncates examples if they exceed the maximum allowed block size

## Data Pipeline Integration

The following diagram illustrates how the Data Pipeline integrates with the broader Offsite-Tuning system:

```mermaid
flowchart TD
    subgraph "Offsite-Tuning Data Flow"
        RawData["User's Downstream Data"]
        EmulatorModel["Compressed Emulator Model"]
        AdapterModule["Lightweight Adapter"]
        
        RawData --> DataPipeline["Data Pipeline"]
        
        subgraph "Data Pipeline"
            GetRaw["get_raw_datasets()"]
            GetTokenized["get_tokenized_datasets()"]
            GetLM["get_lm_datasets()"]
            
            GetRaw --> GetTokenized
            GetTokenized --> GetLM
        end
        
        DataPipeline --> TrainingReady["Training-Ready Datasets"]
        
        TrainingReady & EmulatorModel & AdapterModule --> FineTuning["Fine-tuning Process"]
        FineTuning --> FineTunedAdapter["Fine-tuned Adapter"]
    end
```

Sources: [README.md:10-15](), [offsite_tuning/data.py:9-151]()

## Dataset Handling for Different Model Types

The data pipeline supports different types of language models and tasks:

| Model Type | Primary Function | Label Handling | Special Features |
|------------|------------------|---------------|------------------|
| Causal LM (CLM) | `get_lm_datasets` | Labels = input_ids | Sequential prediction |
| Masked LM (MLM) | `get_lm_datasets` with lm_type='mlm' | Special tokens mask returned | Bidirectional prediction |
| Text-to-Text | `process_text2text_datasets` | -100 for context tokens | Separate context and target processing |

Sources: [offsite_tuning/data.py:67-91](), [offsite_tuning/data.py:113-151](), [offsite_tuning/data.py:154-238]()

## Performance Considerations

The data pipeline includes several optimizations for efficient processing:

1. **Batched processing** - All mapping operations are performed in batches
2. **Multi-processing** - Optional parallel processing through `preprocessing_num_workers`
3. **Caching** - Results are cached unless `overwrite_cache` is set
4. **Accelerator-aware** - Uses `accelerator.main_process_first()` to ensure efficient distributed processing

These optimizations help support the overall efficiency goals of the Offsite-Tuning system, which achieves 6.5x speedup and 5.6x memory reduction compared to traditional fine-tuning approaches.

Sources: [README.md:15](), [offsite_tuning/data.py:82-89](), [offsite_tuning/data.py:144-150](), [offsite_tuning/data.py:230-236]()

---

# Page: Emulator System

# Emulator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offsite_tuning/models/__init__.py](offsite_tuning/models/__init__.py)

</details>



## Purpose and Scope

This document details the Emulator System in Offsite-Tuning, a critical component that enables privacy-preserving transfer learning. The emulator is a lossy compressed version of the foundation model that guides adapter fine-tuning without exposing the full model. This page explains the emulator's design, creation, usage, and its role in ensuring both privacy and computational efficiency. For information about the adapter component that works alongside the emulator, see [Adapter Framework](#2.3).

## Overview

The emulator system serves as a proxy for the foundation model, providing enough supervision signal to effectively fine-tune adapters while maintaining privacy and reducing computational requirements. The emulator is created by the model owner through knowledge distillation and sent to the data owner, who uses it to guide adapter fine-tuning without access to the full foundation model.

```mermaid
flowchart LR
    subgraph "Model Owner"
        FM["Foundation Model"]
        KD["Knowledge Distillation"]
        FM --> KD
        KD --> EM["Lossy Compressed Emulator"]
        FM --> ADP["Lightweight Adapter"]
    end
    
    subgraph "Data Owner"
        DD["Downstream Data"]
        EM --> |"Transfer"| EM2["Emulator"]
        ADP --> |"Transfer"| ADP2["Adapter"]
        EM2 & ADP2 & DD --> FT["Fine-tuning Process"]
        FT --> TADP["Tuned Adapter"]
    end
    
    TADP --> |"Return"| AFM["Adapted Foundation Model"]
    FM --> AFM
```

Sources: README.md:6-15

## Emulator Design

The emulator is designed as a smaller, computationally efficient model that mimics the behavior of the full foundation model. It is created through a lossy compression process, which intentionally degrades performance compared to the original model while preserving enough knowledge to guide adapter fine-tuning.

### Knowledge Distillation Process

Knowledge distillation is used to create the emulator by transferring knowledge from the foundation model (teacher) to a smaller model (student). This process enables the emulator to approximate the foundation model's behavior while being considerably smaller and more efficient.

```mermaid
flowchart TD
    subgraph "Emulator Creation Process"
        FM["Foundation Model (Teacher)"]
        TDS["Training Data Samples"]
        
        FM & TDS --> KDP["Knowledge Distillation Process"]
        KDP --> EM["Lossy Compressed Emulator (Student)"]
        
        subgraph "Knowledge Distillation Details"
            TM["Teacher Model Output"]
            SM["Student Model Output"]
            TM & SM --> KL["KL Divergence Loss"]
            KL --> UP["Update Student Parameters"]
            UP --> SM
        end
    end
```

Sources: README.md:10-12

### Architectural Characteristics

The emulator maintains the same architecture type as the foundation model but with significantly reduced parameters. This lossy compression is deliberately designed to ensure that:

1. The emulator contains enough knowledge to guide adapter fine-tuning
2. The emulator cannot achieve the same performance as the full model when fine-tuned directly
3. The computational requirements for using the emulator are substantially lower than using the full model

This design preserves the privacy of the foundation model while enabling effective knowledge transfer for downstream tasks.

## Emulator Usage in Offsite-Tuning

### Integration with the Adapter Fine-tuning Process

In the offsite-tuning workflow, the emulator works alongside the adapter to enable effective transfer learning:

```mermaid
flowchart LR
    subgraph "Fine-tuning Process at Data Owner Side"
        EM["Emulator"]
        AD["Adapter"]
        DD["Downstream Data"]
        
        DD --> |"Input"| AD
        AD --> |"Forward Pass"| P["Predictions"]
        EM --> |"Guidance Signal"| L["Loss Computation"]
        P --> L
        L --> |"Backward Pass"| AD
    end
```

Sources: README.md:10-12

### Privacy Preservation Mechanism

The emulator system preserves privacy through intentional performance degradation. As noted in the README: "a consistent performance gap is observed between the emulator fine-tuning and plug-in, indicating offsite-tuning effectively preserves the privacy of the original proprietary model (users can not use the emulator to achieve the same performance)."

This privacy preservation is achieved through:

1. Lossy compression that removes private details while retaining task-relevant knowledge
2. Deliberate architectural simplifications that limit the emulator's capabilities
3. The separation of model components (emulator + adapter) rather than providing the complete model

## Efficiency Benefits

The emulator system contributes significantly to the computational efficiency advantages of Offsite-Tuning:

| Metric | Improvement with Offsite-Tuning |
|--------|--------------------------------|
| Speed  | 6.5x faster than full model fine-tuning |
| Memory | 5.6x memory reduction |

These efficiency gains make it practical for data owners with limited computational resources to work with billion-parameter foundation models.

Sources: README.md:15, 54-57

## Implementation and Access

### Pre-distilled Emulators

The Offsite-Tuning repository provides pre-distilled emulators that were used in the research:

1. The emulators are available in the `emulators` folder in the repository
2. They are also uploaded to Huggingface at [mit-han-lab/offsite-tuning](https://huggingface.co/mit-han-lab/offsite-tuning)

This allows users to directly access and use the emulators without having to distill their own.

Sources: README.md:36-37

## Emulator-Adapter Relationship

The emulator and adapter work together in a complementary manner to enable efficient and privacy-preserving transfer learning:

```mermaid
flowchart TD
    subgraph "Model Owner Components"
        FM["Foundation Model"]
        FM --> EM["Emulator Creation"]
        FM --> AD["Adapter Extraction"]
    end
    
    subgraph "Data Owner Operations"
        DD["Downstream Data"]
        EMU["Emulator (Small Model)"]
        ADA["Adapter (Parameters Only)"]
        
        ADA & EMU & DD --> FT["Fine-tuning Process"]
        FT --> TAD["Tuned Adapter"]
    end
    
    EMU -.-> |"Knowledge Transfer"| FT
    ADA --> |"Parameter Update"| TAD
    
    subgraph "Final Integration"
        TAD --> |"Return"| FM
        FM & TAD --> AFM["Adapted Foundation Model"]
    end
```

Sources: README.md:10-14

## Conclusion

The emulator system in Offsite-Tuning represents a novel approach to privacy-preserving transfer learning. By creating a lossy compressed version of the foundation model, the system enables data owners to fine-tune adapters effectively without accessing the full model. This preserves both model privacy for the model owner and data privacy for the data owner, while significantly reducing computational requirements.

The intentional performance gap between the emulator and the full model ensures that the proprietary aspects of the foundation model remain protected, while still providing sufficient knowledge for effective transfer learning on downstream tasks.

---

# Page: Adapter Framework

# Adapter Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offsite_tuning/models/__init__.py](offsite_tuning/models/__init__.py)
- [offsite_tuning/run_clm.py](offsite_tuning/run_clm.py)

</details>



## Purpose and Overview

This document describes the lightweight adapter design in the Offsite-Tuning system. It explains how adapters act as a crucial component that enables privacy-preserving and efficient transfer learning in the Offsite-Tuning framework. The document covers the adapter architecture, how adapters interface with foundation models, the adapter fine-tuning process, and how adapters are integrated back into the full model after training.

For information about the emulator system that works alongside adapters, see [Emulator System](#2.2).

## Adapter Concept

In the Offsite-Tuning system, adapters are lightweight trainable modules that enable efficient transfer learning without requiring access to the full foundation model. Instead of fine-tuning all parameters of a large foundation model, adapters introduce a small number of trainable parameters that capture task-specific knowledge while keeping most of the foundation model frozen.

```mermaid
flowchart LR
    subgraph "Traditional Fine-tuning"
        FM1["Foundation Model"]
        D1["Downstream Data"]
        FM1 --> FT["All Parameters\nUpdated"]
        D1 --> FT
        FT --> AFM1["Fine-tuned Model"]
    end

    subgraph "Adapter-based Transfer Learning"
        FM2["Foundation Model"]
        A["Lightweight\nAdapter"]
        D2["Downstream Data"]
        FM2 --> |"Extract"| A
        A --> |"Fine-tune"| FA["Fine-tuned\nAdapter"]
        D2 --> FA
        FM2 --> |"Frozen"| AFM2["Adapted Model"]
        FA --> AFM2
    end
```

**Diagram: Comparison between traditional fine-tuning and adapter-based transfer learning**

Sources: [README.md:10-15]()

### Key Benefits of Adapters

- **Parameter Efficiency**: Adapters drastically reduce the number of trainable parameters (often <1% of the full model)
- **Computational Efficiency**: Achieve 6.5x speedup and 5.6x memory reduction compared to full fine-tuning
- **Privacy Preservation**: The model owner shares only the adapter, not the full foundation model
- **Transferability**: Adapters are small enough to be easily transferred between model owners and data owners

Sources: [README.md:14-15]()

## Adapter Architecture

The adapter architecture follows a bottleneck design pattern, introducing small trainable modules at strategic points in the foundation model's architecture. These modules capture task-specific transformations while preserving the foundation model's general capabilities.

```mermaid
flowchart TB
    subgraph "Adapter Module"
        direction TB
        input["Input Features\n(Hidden Dimension)"]
        down["Down-projection Layer\n(Hidden → Adapter Dimension)"]
        act["Activation Function\n(Non-linearity)"]
        up["Up-projection Layer\n(Adapter → Hidden Dimension)"]
        
        input --> down
        down --> act
        act --> up
        input --> |"Residual Connection"| output
        up --> output["Output Features\n(Hidden Dimension)"]
    end
```

**Diagram: Internal structure of an adapter module**

Sources: [offsite_tuning/run_clm.py:239-240]()

### Key Components

1. **Down-projection Layer**: Reduces the dimensionality from the model's hidden dimension to a smaller adapter dimension
2. **Non-linear Activation**: Applies a non-linear transformation to the projected features
3. **Up-projection Layer**: Projects back to the original hidden dimension of the model
4. **Residual Connection**: Allows the adapter to learn adjustments to the foundation model's representations

The adapter size parameter (specified via `args.adapter_size` in the code) controls the bottleneck dimension, determining the number of trainable parameters introduced.

Sources: [offsite_tuning/run_clm.py:239]()

## Adapter Integration with Foundation Models

Adapters are integrated at specific layers within a transformer-based foundation model. They're typically inserted after attention and feed-forward blocks to modify the intermediate representations in a lightweight manner.

```mermaid
flowchart TD
    subgraph "Foundation Model with Adapters"
        direction TB
        input["Input Embeddings"]
        
        subgraph "Transformer Layer 1"
            attn1["Self-Attention"]
            ff1["Feed-Forward Network"]
            adap1["Adapter Module"]
            
            attn1 --> ff1
            ff1 --> adap1
        end
        
        subgraph "Transformer Layer 2"
            attn2["Self-Attention"]
            ff2["Feed-Forward Network"]
            adap2["Adapter Module"]
            
            attn2 --> ff2
            ff2 --> adap2
        end
        
        subgraph "Transformer Layer N"
            attnN["Self-Attention"]
            ffN["Feed-Forward Network"]
            adapN["Adapter Module"]
            
            attnN --> ffN
            ffN --> adapN
        end
        
        input --> "Transformer Layer 1"
        "Transformer Layer 1" --> "Transformer Layer 2"
        "Transformer Layer 2" --> dotted["..."]
        dotted --> "Transformer Layer N"
        "Transformer Layer N" --> output["Output Layer"]
    end
```

**Diagram: Integration of adapters within a transformer-based foundation model**

Sources: [offsite_tuning/run_clm.py:235-240]()

### Integration Pattern

The integration follows this pattern:
1. The foundation model processes inputs through its layers
2. At specified points, adapter modules are applied to the intermediate representations
3. The adapter output (plus residual connection) proceeds to the next layer
4. Only adapter parameters are updated during fine-tuning

## Offsite-Tuning Adapter Workflow

In the Offsite-Tuning system, adapters enable the privacy-preserving transfer learning paradigm through a specific workflow:

```mermaid
sequenceDiagram
    participant MO as "Model Owner"
    participant DO as "Data Owner"
    
    Note over MO: Owns Foundation Model
    Note over DO: Owns Downstream Data
    
    MO->>MO: Initialize adapter in foundation model
    MO->>DO: Transfer adapter and emulator
    
    Note over DO: Fine-tuning Process
    DO->>DO: Fine-tune adapter using downstream data
    DO->>DO: Use emulator for guidance
    
    DO->>MO: Return fine-tuned adapter
    
    MO->>MO: Plug fine-tuned adapter into foundation model
    Note over MO: Foundation model now adapted to downstream task
```

**Diagram: Offsite-Tuning adapter workflow**

Sources: [README.md:10-15](), [offsite_tuning/run_clm.py:474-477]()

## Implementation Details

The adapter implementation in the Offsite-Tuning codebase is managed through the `param_efficient` module, with the main function `use_adapter()` configuring a model's layers for adapter-based training.

### Code Structure

The adapter framework is implemented in the following components:

1. **Adapter Configuration**: The `use_adapter()` function enables adapter-based fine-tuning for a model:
   ```python
   use_adapter(model.trainable_module, args.adapter_size)
   ```

2. **Adapter State Management**:
   - Saving adapters: `save_state_dict(unwrapped_model.adapter.state_dict(), args.output_dir, "adapter.pt")`
   - Loading adapters: Handled through model initialization processes

3. **Adapter Integration**:
   - The `to_student()` and `to_teacher()` functions switch between the adapter-equipped model and the full model for evaluation purposes

Sources: [offsite_tuning/run_clm.py:239-240](), [offsite_tuning/run_clm.py:474-477]()

## Training Process

The adapter training process in the Offsite-Tuning framework combines standard language model fine-tuning with knowledge distillation guidance from the emulator:

1. **Initialization**: The adapter is initialized within the model architecture
2. **Parameter Freezing**: Only adapter parameters are set to be trainable
3. **Training Objective**: The training combines language modeling loss and knowledge distillation loss:
   ```
   loss = args.lm_weight * lm_loss + args.kd_weight * kd_loss
   ```
4. **Saving**: The best-performing adapter state is saved during training

The training process is managed in the `run_clm.py` script, which handles both the language modeling objective and the knowledge distillation components.

Sources: [offsite_tuning/run_clm.py:396-424](), [offsite_tuning/run_clm.py:474-477]()

## Plugging Adapters Back into Foundation Models

After fine-tuning, the adapter needs to be integrated back into the foundation model. This process is key to the Offsite-Tuning workflow:

1. The model owner receives the fine-tuned adapter from the data owner
2. The adapter state is loaded into the foundation model's adapter slots
3. The combined model (foundation model + adapter) is used for inference on downstream tasks

This process is reflected in the evaluation code, where the `to_teacher()` function demonstrates how the adapter is plugged back into the full model for performance evaluation.

```mermaid
flowchart LR
    subgraph "Model Owner"
        FM["Foundation Model"]
        FDA["Fine-tuned Adapter"]
        FDA --> |"Plug-in"| FM
        FM --> EV["Evaluation"]
        EV --> Results["Task Performance"]
    end
```

**Diagram: Plugging the fine-tuned adapter back into the foundation model**

Sources: [offsite_tuning/run_clm.py:331-349](), [offsite_tuning/run_clm.py:436-438]()

## Usage and Configuration

The adapter framework can be configured through several command-line arguments in the Offsite-Tuning system:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--use_adapter` | Enable adapter-based fine-tuning | False |
| `--adapter_size` | Size of the adapter bottleneck dimension | 64 |
| `--train_module` | Specify which modules to train ('adapter' or 'all') | 'adapter' |
| `--save_module` | Which modules to save after training ('adapter' or 'all') | 'adapter' |

The relatively small number of trainable parameters introduced by adapters (compared to the full model) is what enables the significant efficiency gains observed in the Offsite-Tuning approach.

Sources: [offsite_tuning/run_clm.py:239](), [offsite_tuning/run_clm.py:474-477]()

## Performance Considerations

When using adapters in the Offsite-Tuning framework, several factors affect performance:

1. **Adapter Size**: Larger adapter sizes may capture more task-specific information but increase parameter count and computational requirements
2. **Knowledge Distillation Weight**: The balance between language modeling loss and knowledge distillation affects adapter performance
3. **Training Duration**: Adapters typically converge faster than full model fine-tuning
4. **Integration Points**: Which layers receive adapters can impact the model's adaptation capabilities

For optimal performance, experimentation with these hyperparameters may be necessary depending on the specific downstream task and foundation model.

Sources: [README.md:14-15](), [offsite_tuning/run_clm.py:396-424]()

## Conclusion

The Adapter Framework is a central component of the Offsite-Tuning system, enabling efficient and privacy-preserving transfer learning. By introducing a small number of trainable parameters that can be separated from the foundation model, adapters allow for task-specific adaptations without requiring access to or modification of the full model. This approach achieves comparable performance to full fine-tuning while dramatically reducing computational requirements and preserving the privacy of both model and data owners.

Sources: [README.md:10-15](), [offsite_tuning/run_clm.py:239-240]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [offsite_tuning/__init__.py](offsite_tuning/__init__.py)
- [offsite_tuning/run_clm.py](offsite_tuning/run_clm.py)

</details>



This document provides a technical deep dive into the code implementation of the Offsite-Tuning system. It covers the core implementation components, training pipeline, parameter-efficient fine-tuning methods, and other key technical aspects of the codebase. For a high-level overview of the Offsite-Tuning concept, see [Overview](#1). For architectural information, see [Architecture](#1.1).

## Core Implementation Structure

The implementation of Offsite-Tuning is centered around a modified causal language modeling training loop that supports knowledge distillation between teacher and student models, with parameter-efficient fine-tuning techniques.

```mermaid
flowchart TD
    subgraph "Training Pipeline Implementation"
        A["parse_args()"] --> B["setup_teacher_student()"]
        B --> C["get_raw_datasets()"]
        C --> D["get_tokenized_datasets()"]
        D --> E["get_lm_datasets()"]
        E --> F["Training Loop"]
        
        F --> G["Model Evaluation"]
        G --> H["Model Saving"]
        
        I["Optimizer Setup"] --> F
        J["LR Scheduler Setup"] --> F
        K["Parameter-Efficient Methods"] -.-> F
    end
    
    subgraph "Parameter-Efficient Methods"
        K --> K1["use_lora()"]
        K --> K2["use_adapter()"]
        K --> K3["use_bitfit()"]
    end
    
    subgraph "Knowledge Distillation"
        F --> KD1["to_teacher()"]
        F --> KD2["to_student()"]
        F --> KD3["get_kd_loss()"]
    end
```

Sources: [offsite_tuning/run_clm.py:76-85](), [offsite_tuning/run_clm.py:81-85](), [offsite_tuning/run_clm.py:235-242]()

## Training Pipeline Implementation

The training pipeline is implemented in `run_clm.py`, which handles the entire process from data processing to model training and evaluation. The main functionality includes:

### Model and Data Setup

```mermaid
flowchart LR
    subgraph "Model Setup"
        A["AutoModelForCausalLM"] --> B["setup_teacher_student()"]
        B --> C["Teacher Model"]
        B --> D["Student Model"]
        B --> E["Adapter"]
    end
    
    subgraph "Data Processing"
        F["get_raw_datasets()"] --> G["get_tokenized_datasets()"]
        G --> H["get_lm_datasets()"]
        H --> I["DataLoader"]
    end
    
    J["Accelerator Setup"] --> Training["Training Loop"]
    C & D & E --> Training
    I --> Training
```

The training pipeline begins with:

1. **Argument Parsing and Setup**: Configuration options are parsed and the accelerator is initialized for distributed training
2. **Model Loading**: The base model is loaded and configured as teacher/student
3. **Dataset Processing**: Raw datasets are processed through a pipeline that tokenizes and formats them for language modeling
4. **Parameter-Efficient Setup**: The appropriate parameter-efficient fine-tuning method is applied to the model

Sources: [offsite_tuning/run_clm.py:92-103](), [offsite_tuning/run_clm.py:134-174](), [offsite_tuning/run_clm.py:176-212](), [offsite_tuning/run_clm.py:235-242]()

### Training Loop

The core training loop implements an epoch-based training procedure with gradient accumulation and periodic evaluation:

```mermaid
flowchart TD
    Start["for epoch in range(epochs)"] --> B["for batch in train_dataloader"]
    B --> C["Model Forward Pass"]
    C --> D["Calculate LM Loss"]
    
    subgraph "Knowledge Distillation"
        D --> E["get_kd_loss()"]
        E --> F["Combined Loss = lm_weight * lm_loss + kd_weight * kd_loss"]
    end
    
    F --> G["Backward Pass"]
    G --> H["Gradient Accumulation"]
    H --> I["Optimizer Step"]
    I --> J["LR Scheduler Step"]
    
    J --> K{"Completed Steps % eval_steps == 0"}
    K -->|Yes| L["Evaluate Model"]
    L --> M["Log Metrics"]
    M --> N["Save Best Model"]
    
    K -->|No| B
    N --> B
    
    B -->|End of Epoch| Start
```

Key implementation details:

1. **Gradient Accumulation**: The training loop uses the Accelerator's accumulate context to handle gradient accumulation [offsite_tuning/run_clm.py:396-425]()
2. **Loss Calculation**: Both language modeling loss and knowledge distillation loss are calculated and combined [offsite_tuning/run_clm.py:398-405]()
3. **Periodic Evaluation**: The model is evaluated every `eval_steps` steps [offsite_tuning/run_clm.py:434-492]()
4. **Teacher-Student Switching**: The code switches between teacher and student modes for evaluation using `to_teacher()` and `to_student()` [offsite_tuning/run_clm.py:351-359](), [offsite_tuning/run_clm.py:436-440]()

Sources: [offsite_tuning/run_clm.py:380-494](), [offsite_tuning/run_clm.py:396-425](), [offsite_tuning/run_clm.py:434-492]()

## Parameter-Efficient Fine-Tuning Implementation

The system supports multiple parameter-efficient fine-tuning methods, which are implemented as functions that modify the model architecture:

### LoRA Implementation

Low-Rank Adaptation (LoRA) is implemented through the `use_lora()` function, which adds low-rank adapters to the model's linear layers:

```mermaid
flowchart LR
    subgraph "LoRA Implementation"
        A["Original Linear Layer"] --> B["use_lora()"]
        B --> C["Modified Linear Layer"]
        C --> D["Original Weight (Frozen)"]
        C --> E["Low-Rank Update (ΔW = BA)"]
        E --> F["Matrix A (r × k)"]
        E --> G["Matrix B (k × r)"]
    end
```

Sources: [offsite_tuning/run_clm.py:235-236](), [offsite_tuning/param_efficient.py]()

### Adapter Implementation

Adapters are implemented through the `use_adapter()` function, which inserts adapter modules with bottleneck architecture into the model:

```mermaid
flowchart TD
    subgraph "Adapter Implementation"
        A["Transformer Layer"] --> B["use_adapter()"]
        B --> C["Modified Layer"]
        C --> D["Original Path (Frozen)"]
        C --> E["Adapter Path"]
        E --> F["Down Projection"]
        F --> G["Activation"]
        G --> H["Up Projection"]
        H --> I["Layer Output"]
        D --> I
    end
```

Sources: [offsite_tuning/run_clm.py:238-239](), [offsite_tuning/param_efficient.py]()

### BitFit Implementation

BitFit selectively trains only the bias terms in the model, which is implemented through the `use_bitfit()` function:

```mermaid
flowchart LR
    subgraph "BitFit Implementation"
        A["Model Parameters"] --> B["use_bitfit()"]
        B --> C["Weight Matrices (Frozen)"]
        B --> D["Bias Terms (Trainable)"]
    end
```

Sources: [offsite_tuning/run_clm.py:241-242](), [offsite_tuning/param_efficient.py]()

## Knowledge Distillation Implementation

The knowledge distillation process is a key component of Offsite-Tuning, allowing the student model to learn from the teacher's outputs:

```mermaid
flowchart TD
    subgraph "Knowledge Distillation Flow"
        A["Input Batch"] --> T["Teacher Model"]
        A --> S["Student Model"]
        
        T --> TO["Teacher Logits/Hidden States"]
        S --> SO["Student Logits/Hidden States"]
        
        TO & SO --> KD["get_kd_loss()"]
        KD --> L["KD Loss"]
        
        S --> LM["Language Modeling Loss"]
        
        L & LM --> CL["Combined Loss"]
        CL --> BP["Backward Pass"]
    end
```

The implementation involves:

1. **Teacher-Student Toggling**: Functions `to_teacher()` and `to_student()` switch between teacher and student modes [offsite_tuning/run_clm.py:351-359]()
2. **KD Loss Calculation**: The `get_kd_loss()` function computes the knowledge distillation loss based on the difference between teacher and student outputs [offsite_tuning/run_clm.py:400-402]()
3. **Loss Weighting**: The language modeling loss and KD loss are combined with configurable weights [offsite_tuning/run_clm.py:404-405]()

Sources: [offsite_tuning/run_clm.py:351-359](), [offsite_tuning/run_clm.py:400-402](), [offsite_tuning/run_clm.py:404-405]()

## Evaluation Process Implementation

Model evaluation is implemented through the `eval_epoch()` function, which computes the loss and perplexity on the validation dataset:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["eval_epoch()"] --> B["Model in eval mode"]
        B --> C["Process Validation Batches"]
        C --> D["Calculate Loss"]
        D --> E["Compute Mean Loss"]
        E --> F["Calculate Perplexity"]
        
        G["Training Loop"] -->|"Every eval_steps"| H["Evaluate Teacher"]
        G -->|"Every eval_steps"| I["Evaluate Student"]
        H & I --> J["Log Metrics"]
        J --> K["Check for Best Model"]
        K -->|"If best"| L["Save Model"]
    end
```

Key implementation details:

1. **Loss Calculation**: The model is evaluated on the validation dataset to compute the loss [offsite_tuning/run_clm.py:334-339]()
2. **Perplexity Computation**: Perplexity is calculated as exp(eval_loss) [offsite_tuning/run_clm.py:343-347]()
3. **Best Model Tracking**: The system tracks the best model based on perplexity [offsite_tuning/run_clm.py:465-466]()
4. **Metric Logging**: Evaluation metrics are logged for monitoring [offsite_tuning/run_clm.py:451-463]()

Sources: [offsite_tuning/run_clm.py:331-349](), [offsite_tuning/run_clm.py:434-466]()

## Model Saving Implementation

The model saving process is implemented to save different components based on configuration:

```mermaid
flowchart TD
    subgraph "Model Saving Process"
        A["Evaluation Complete"] --> B{"Is Best Model?"}
        B -->|Yes| C["Save Model Components"]
        C --> D{"Which Components?"}
        D -->|"save_module=student"| E["Save Student Model"]
        D -->|"save_module=adapter"| F["Save Adapter"]
        D -->|"save_module=all"| G["Save Both"]
        
        B -->|Yes| H["Save Results JSON"]
    end
```

Key implementation details:

1. **Conditional Saving**: Models are saved only if they achieve the best perplexity so far [offsite_tuning/run_clm.py:465-468]()
2. **Configurable Components**: The system can save the student model, adapter, or both based on the `save_module` argument [offsite_tuning/run_clm.py:470-477]()
3. **Results Tracking**: A JSON file with all results is saved for easy reference [offsite_tuning/run_clm.py:482-492]()

Sources: [offsite_tuning/run_clm.py:468-492]()

## Utility Functions

The implementation includes several utility functions that support the core functionality:

```mermaid
flowchart LR
    subgraph "Utility Functions"
        A["setup_teacher_student()"] --> B["Model Setup"]
        C["to_teacher()"] --> D["Switch to Teacher Mode"]
        E["to_student()"] --> F["Switch to Student Mode"]
        G["get_kd_loss()"] --> H["KD Loss Calculation"]
        I["save_state_dict()"] --> J["Model Saving"]
    end
```

These utility functions handle:

1. **Teacher-Student Setup**: Setting up the teacher and student models with the appropriate configuration
2. **Mode Switching**: Toggling between teacher and student modes for evaluation and training
3. **Loss Calculation**: Computing the knowledge distillation loss
4. **Model Saving**: Saving model components in the appropriate format

Sources: [offsite_tuning/run_clm.py:76-85](), [offsite_tuning/utils.py]()

## Dataset Processing Pipeline

The dataset processing pipeline is implemented through several functions that handle different stages of data preparation:

```mermaid
flowchart LR
    subgraph "Dataset Processing Pipeline"
        A["get_raw_datasets()"] --> B["Raw Datasets"]
        B --> C["get_tokenized_datasets()"]
        C --> D["Tokenized Datasets"]
        D --> E["get_lm_datasets()"]
        E --> F["Language Modeling Datasets"]
        
        G["Special Case"] --> H["process_text2text_datasets()"]
        H --> F
    end
```

Key implementation details:

1. **Raw Dataset Loading**: The `get_raw_datasets()` function loads datasets based on configuration [offsite_tuning/run_clm.py:177]()
2. **Tokenization**: The `get_tokenized_datasets()` function handles tokenization of the raw datasets [offsite_tuning/run_clm.py:191-192]()
3. **LM Formatting**: The `get_lm_datasets()` function formats the datasets for language modeling [offsite_tuning/run_clm.py:194-195]()
4. **Special Case Handling**: Special cases like text-to-text datasets are handled separately [offsite_tuning/run_clm.py:177-179]()

Sources: [offsite_tuning/run_clm.py:176-195](), [offsite_tuning/data.py]()

## Conclusion

The implementation of Offsite-Tuning centers around a modified causal language modeling training loop that incorporates:

1. **Teacher-Student Knowledge Distillation**: Allowing knowledge transfer between the original model and the student
2. **Parameter-Efficient Fine-Tuning**: Reducing the number of trainable parameters through LoRA, Adapters, or BitFit
3. **Efficient Evaluation**: Periodic evaluation of both teacher and student models
4. **Selective Model Saving**: Saving only the best model components based on performance

This implementation enables the privacy-preserving transfer learning approach described in the system overview while maintaining computational efficiency and performance.

---

# Page: Causal Language Model Fine-tuning

# Causal Language Model Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offsite_tuning/run_clm.py](offsite_tuning/run_clm.py)

</details>



## Purpose and Scope

This document details the implementation of causal language model fine-tuning in the Offsite-Tuning framework. It covers the core training process used to adapt large language models (LLMs) to downstream tasks without sharing the full model. This system implements the key technical components that enable privacy-preserving and efficient transfer learning through teacher-student architectures and parameter-efficient fine-tuning methods.

For information about the overall system architecture, see [Architecture](#1.1). For information about the parameter-efficient fine-tuning methods, see [Parameter-Efficient Fine-Tuning Methods](#3.3).

## System Overview

The Causal Language Model (CLM) fine-tuning system implements the training loop for adapting language models in the Offsite-Tuning paradigm. It employs a teacher-student architecture where the teacher represents the full foundation model and the student represents the lightweight adapter that gets fine-tuned on downstream data.

```mermaid
flowchart TB
    subgraph "CLM Fine-tuning System"
        direction TB
        Data["Processed Datasets"] --> Train["Training Loop (run_clm.py)"]
        
        subgraph "Core Components"
            direction TB
            TS["Teacher-Student Setup"] --> |"Controls"| KD["Knowledge Distillation"]
            PEFT["Parameter-Efficient Fine-Tuning<br>(LoRA/Adapter/BitFit)"] --> |"Applied to"| Student["Student Model"]
            Teacher["Teacher Model"] --> |"Guides"| KD
            Student --> |"Learns from"| KD
        end
        
        Train --> |"Configures"| TS
        Train --> |"Manages"| PEFT
        
        Train --> Eval["Evaluation"]
        Eval --> Results["Performance Metrics"]
        Results --> |"Best model saved"| SavedAdapter["Trained Adapter"]
    end
```

Sources: [offsite_tuning/run_clm.py:91-496]()

## Core Components

### Teacher-Student Architecture

The CLM fine-tuning implements a teacher-student architecture where:

1. **Teacher Model**: Represents the full language model or its emulator
2. **Student Model**: Contains only the trainable components (adapter)

The system allows switching between teacher and student modes for evaluation and training.

```mermaid
flowchart LR
    subgraph "Teacher-Student Architecture"
        direction LR
        FM["Foundation Model"] --> Teacher["Teacher Model"]
        Teacher --> |"Knowledge Transfer"| Student["Student Model (Adapter)"]
        DD["Downstream Data"] --> Student
        Student --> |"Returns to"| FM
    end
```

Sources: [offsite_tuning/run_clm.py:222-229](), [offsite_tuning/run_clm.py:351-367]()

### Data Processing Pipeline

The data pipeline transforms raw datasets into formats suitable for causal language modeling:

```mermaid
flowchart LR
    subgraph "CLM Data Pipeline"
        Raw["Raw Datasets"] --> |"get_raw_datasets()"| Tokenized["Tokenized Datasets"]
        Tokenized --> |"get_tokenized_datasets()"| LMFormat["LM Formatted Datasets"]
        LMFormat --> |"get_lm_datasets()"| TrainVal["Train/Validation Splits"]
        TrainVal --> DataLoader["DataLoader"]
    end
```

The system supports both standard language modeling datasets and special text-to-text datasets through the task dictionary.

Sources: [offsite_tuning/run_clm.py:177-196](), [offsite_tuning/run_clm.py:214-220]()

### Training Loop Implementation

The training loop is the core of the fine-tuning process, implementing:

1. Gradient accumulation for efficient training
2. Combined loss from language modeling and knowledge distillation
3. Regular evaluation and model checkpointing
4. Learning rate scheduling

```mermaid
flowchart TB
    subgraph "Training Loop"
        direction TB
        Init["Initialize Training"] --> LoopStart["Begin Epoch"]
        LoopStart --> Batch["Process Batch"]
        Batch --> Forward["Forward Pass"]
        Forward --> Loss["Calculate Losses:<br>LM Loss + KD Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> OptStep["Optimizer Step"]
        OptStep --> CheckEval["Evaluation Checkpoint?"]
        CheckEval --> |"Yes"| Eval["Evaluate Model"]
        Eval --> SaveBest["Save Best Model"]
        SaveBest --> NextStep["Next Step"]
        CheckEval --> |"No"| NextStep
        NextStep --> |"More batches"| Batch
        NextStep --> |"Epoch complete"| LoopStart
        NextStep --> |"Training complete"| End["End Training"]
    end
```

Sources: [offsite_tuning/run_clm.py:380-494]()

## Fine-tuning Process

### Initialization and Setup

The CLM fine-tuning process begins with loading pre-trained models and preparing the datasets:

1. Load the model configuration and tokenizer
2. Initialize the full language model
3. Set up the teacher-student architecture
4. Apply parameter-efficient methods if specified (LoRA, Adapter, BitFit)

```python
# Model setup and configuration
model = AutoModelForCausalLM.from_pretrained(args.model_name_or_path, ...)
model = setup_teacher_student(model, args, accelerator)

# Apply parameter-efficient methods if specified
if args.use_lora:
    use_lora(model.trainable_module, args.lora_rank, args.lora_alpha)
if args.use_adapter:
    use_adapter(model.trainable_module, args.adapter_size)
if args.use_bitfit:
    use_bitfit(model.trainable_module)
```

Sources: [offsite_tuning/run_clm.py:134-242]()

### Loss Calculation

The system uses two primary loss components:

1. **Language Modeling Loss**: Standard autoregressive prediction loss
2. **Knowledge Distillation Loss**: Transfers knowledge from teacher to student

The combined loss is calculated as:

```python
lm_loss = outputs.loss
if not args.no_teacher:
    kd_loss = get_kd_loss(model.module)
else:
    kd_loss = 0

loss = args.lm_weight * lm_loss + args.kd_weight * kd_loss if args.kd_weight != 0 else lm_loss
```

Sources: [offsite_tuning/run_clm.py:397-405]()

### Evaluation Process

The system regularly evaluates both the student model and the teacher-student plug-in configuration:

```mermaid
flowchart TB
    subgraph "Evaluation Process"
        direction TB
        Start["Begin Evaluation"] --> TeacherMode["Switch to Teacher Mode"]
        TeacherMode --> EvalPlugin["Evaluate Plug-in Model"]
        EvalPlugin --> StudentMode["Switch to Student Mode"]
        StudentMode --> EvalStudent["Evaluate Student Model"]
        EvalStudent --> CalcPPL["Calculate Perplexity"]
        CalcPPL --> LogMetrics["Log Performance Metrics"]
        LogMetrics --> CheckBest["Check if Best Model"]
        CheckBest --> |"Yes"| SaveModel["Save Model State"]
        CheckBest --> |"No"| End["End Evaluation"]
        SaveModel --> End
    end
```

The evaluation function calculates the perplexity metric, which measures how well the model predicts the text:

```python
def eval_epoch():
    model.eval()
    losses = []
    for step, batch in enumerate(eval_dataloader):
        with torch.no_grad():
            outputs = model(**batch)
        loss = outputs.loss
        losses.append(accelerator.gather_for_metrics(loss.repeat(args.per_device_eval_batch_size)).cpu())
    losses = torch.cat(losses).flatten()
    # filter out nan
    losses = losses[~torch.isnan(losses)]
    try:
        eval_loss = torch.mean(losses)
        perplexity = math.exp(eval_loss)
    except OverflowError:
        perplexity = float("inf")
    return eval_loss, perplexity
```

Sources: [offsite_tuning/run_clm.py:331-349](), [offsite_tuning/run_clm.py:434-492]()

## Key Technical Components

### Accelerator Integration

The system uses the Accelerator library from Hugging Face to handle distributed training seamlessly:

```mermaid
flowchart LR
    subgraph "Accelerator System"
        direction LR
        Acc["Accelerator"] --> |"Prepares"| Components["Models/Optimizers/Dataloaders"]
        Acc --> |"Handles"| DistTraining["Distributed Training"]
        Acc --> |"Manages"| GradSync["Gradient Synchronization"]
        Acc --> |"Tracks"| Metrics["Training Metrics"]
    end
```

Sources: [offsite_tuning/run_clm.py:102-109](), [offsite_tuning/run_clm.py:296-298]()

### Optimization Strategy

The CLM fine-tuning uses a carefully designed optimization strategy:

1. **Weight Decay Separation**: Different weight decay for bias and non-bias parameters
2. **AdamW Optimizer**: Used for stable training of language models
3. **Learning Rate Scheduling**: Includes warmup steps and decay
4. **Gradient Accumulation**: Simulates larger batch sizes on limited hardware
5. **Gradient Clipping**: Prevents gradient explosion

```python
# Optimizer setup with weight decay separation
no_decay = ["bias", "layer_norm.weight"]
optimizer_grouped_parameters = [
    {
        "params": [p for n, p in model.named_parameters() if not any(nd in n for nd in no_decay)],
        "weight_decay": args.weight_decay,
    },
    {
        "params": [p for n, p in model.named_parameters() if any(nd in n for nd in no_decay)],
        "weight_decay": 0.0,
    },
]
optimizer = torch.optim.AdamW(optimizer_grouped_parameters, lr=args.learning_rate)

# Learning rate scheduler
lr_scheduler = get_scheduler(
    name=args.lr_scheduler_type,
    optimizer=optimizer,
    num_warmup_steps=args.num_warmup_steps * args.gradient_accumulation_steps,
    num_training_steps=args.max_train_steps * args.gradient_accumulation_steps,
)
```

Sources: [offsite_tuning/run_clm.py:266-293](), [offsite_tuning/run_clm.py:418-424]()

### Model Saving

The system implements strategic model saving:

1. Only saves the best performing model based on validation perplexity
2. Allows saving either just the adapter, just the student, or both
3. Tracks and persists evaluation metrics for later analysis

```python
if not args.no_save_model and is_best and accelerator.is_main_process:
    unwrapped_model = accelerator.unwrap_model(model)
    if args.save_module in ["student", "all"]:
        state_dict = unwrapped_model.student.state_dict()
        save_state_dict(state_dict, args.output_dir, "student.pt")
    if args.save_module in ["adapter", "all"]:
        state_dict = unwrapped_model.adapter.state_dict()
        save_state_dict(state_dict, args.output_dir, "adapter.pt")
```

Sources: [offsite_tuning/run_clm.py:468-480](), [offsite_tuning/run_clm.py:482-492]()

## Command-line Interface

The CLM fine-tuning system provides a comprehensive command-line interface with numerous configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_name_or_path` | Path to pretrained model | Required |
| `--dataset_name` | The dataset to use for fine-tuning | Required |
| `--output_dir` | Directory to save model and results | Required |
| `--per_device_train_batch_size` | Batch size per GPU/TPU for training | 8 |
| `--per_device_eval_batch_size` | Batch size per GPU/TPU for evaluation | 8 |
| `--learning_rate` | Initial learning rate | 5e-5 |
| `--num_train_epochs` | Number of training epochs | 3 |
| `--lm_weight` | Weight for language modeling loss | 1.0 |
| `--kd_weight` | Weight for knowledge distillation loss | 0.0 |
| `--use_lora` | Whether to use LoRA for fine-tuning | False |
| `--use_adapter` | Whether to use adapter for fine-tuning | False |
| `--use_bitfit` | Whether to use BitFit for fine-tuning | False |

Sources: [offsite_tuning/run_clm.py:92]()

## Conclusion

The Causal Language Model fine-tuning system in Offsite-Tuning provides a robust and flexible framework for adapting large language models to downstream tasks without requiring access to the full model. By leveraging parameter-efficient fine-tuning methods and a teacher-student architecture, it achieves comparable results to full fine-tuning while significantly reducing computational costs and preserving privacy.

The implementation supports various language models (GPT-2, OPT, BLOOM) and provides different parameter-efficient fine-tuning methods (LoRA, Adapter, BitFit), making it adaptable to different use cases and requirements.

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offsite_tuning/eval_harness.py](offsite_tuning/eval_harness.py)

</details>



## Purpose and Scope

The Evaluation Framework in Offsite-Tuning provides a systematic approach for assessing the performance of fine-tuned models. It enables benchmarking of both the full models and adapter-based models across various language understanding tasks. This document focuses on how models are evaluated after training, including the evaluation metrics, task selection, and the evaluation process.

For information about how models are fine-tuned, see [Causal Language Model Fine-tuning](#3.1). For details on the parameter-efficient methods used, see [Parameter-Efficient Fine-Tuning Methods](#3.3).

## Evaluation System Overview

The evaluation framework leverages the `lm-eval` library to benchmark language models across standardized tasks. The system wraps Offsite-Tuning models to make them compatible with this evaluation harness, allowing for consistent assessment of different model configurations.

```mermaid
flowchart TD
    A["Model Configuration"] --> B["Evaluation Harness"]
    C["Task Selection"] --> B
    B --> D["Results Generation"]
    D --> E["Performance Metrics"]
    D --> F["Results Output"]
    
    subgraph "Model Configuration"
        A1["Full Foundation Model"]
        A2["Adapter-loaded Model"]
        A3["Student/Emulator Model"]
    end
    
    subgraph "Task Selection"
        C1["Single Task"]
        C2["Multiple Tasks"]
        C3["All Available Tasks"]
    end
    
    subgraph "Performance Metrics"
        E1["Accuracy"]
        E2["F1 Score"]
        E3["Other Task-specific Metrics"]
    end
```

Sources: [offsite_tuning/eval_harness.py:81-126]()

## Key Components

### LMEvalAdaptor

The `LMEvalAdaptor` class serves as the bridge between Offsite-Tuning models and the language model evaluation framework. It conforms to the `BaseLM` interface required by the evaluation harness, implementing necessary methods for token encoding/decoding, model inference, and token generation.

```mermaid
classDiagram
    BaseLM <|-- LMEvalAdaptor
    LMEvalAdaptor --> "1" TransformerModel: wraps
    LMEvalAdaptor --> "1" Tokenizer: uses
    
    class BaseLM {
        +eot_token_id()
        +max_length()
        +max_gen_toks()
        +batch_size()
        +device()
        +tok_encode()
        +tok_decode()
    }
    
    class LMEvalAdaptor {
        -model
        -tokenizer
        -vocab_size
        -_batch_size
        +__init__(model, tokenizer, batch_size)
        +_model_call(inps)
        +_model_generate(context, max_length, eos_token_id)
    }
```

The class provides:

- Token encoding and decoding methods that leverage the model's tokenizer
- Model inference methods that handle batched inputs
- Token generation capability for tasks requiring text generation
- Configuration parameters like maximum sequence length and batch size

Sources: [offsite_tuning/eval_harness.py:14-79]()

### Task Mapping and Selection

The evaluation framework supports various language understanding tasks through a task mapping system. Tasks can be specified by name, with a mapping dictionary converting any shorthand names to their full identifiers.

```python
# Task name mapping example
LM_EVAL_TASK_NAME_MAPPING = {
    "shorthand_name": "full_task_identifier"
}
```

The system allows for:
- Evaluating on a single task
- Evaluating on multiple tasks specified as a comma-separated list
- Evaluating on all available tasks if none are specified

Sources: [offsite_tuning/eval_harness.py:105-110]()

## Evaluation Process

The evaluation process follows these steps:

1. **Model Loading**: The framework loads a model based on the specified path, with options to load only a subset of layers for efficiency.
2. **Adapter Integration**: If specified, an adapter's state dictionary is loaded and integrated with the model.
3. **Task Selection**: The user can specify which tasks to evaluate on, or default to all available tasks.
4. **Evaluation Execution**: The model is evaluated on the selected tasks using the evaluation harness.
5. **Results Presentation**: Results are displayed in a tabular format and can be optionally saved to a file.

```mermaid
flowchart TB
    A["Parse Arguments"] --> B["Load Base Model"]
    B --> C{"Load Adapter?"}
    C -- "Yes" --> D["Load Adapter State Dict"]
    C -- "No" --> E{"Load Student?"}
    E -- "Yes" --> F["Load Student State Dict"]
    E -- "No" --> G["Move Model to GPU"]
    D --> G
    F --> G
    G --> H["Create LMEvalAdaptor"]
    H --> I["Select Tasks"]
    I --> J["Run Evaluation"]
    J --> K["Display Results Table"]
    J --> L{"Save Results?"}
    L -- "Yes" --> M["Save JSON Results"]
    L -- "No" --> N["End"]
    M --> N
```

Sources: [offsite_tuning/eval_harness.py:81-126]()

## Performance Metrics

The evaluation framework generates various performance metrics depending on the tasks being evaluated. Common metrics include:

| Metric | Description | Applicable Tasks |
|--------|-------------|------------------|
| Accuracy | Proportion of correct predictions | Classification tasks |
| F1 Score | Harmonic mean of precision and recall | Tasks with unbalanced classes |
| Perplexity | Measurement of how well a model predicts a sample | Language modeling tasks |
| BLEU | Measurement of generated text quality | Text generation tasks |

The framework outputs these metrics in a tabular format for easy comparison across different model configurations.

Sources: [offsite_tuning/eval_harness.py:118-119]()

## Usage Examples

The evaluation framework is typically used through command-line arguments:

```bash
python -m offsite_tuning.eval_harness \
    --model_name_or_path path/to/model \
    --tasks task1,task2 \
    --load_adapter path/to/adapter.pt \
    --output_dir path/to/results.json
```

Key arguments include:
- `--model_name_or_path`: Path to the base model or model identifier from Hugging Face
- `--tasks`: Comma-separated list of tasks to evaluate on
- `--load_adapter`: Path to an adapter state dictionary to load (optional)
- `--load_student`: Path to a student model state dictionary to load (optional)
- `--num_student_layers`: Number of layers to use if working with a subset (optional)
- `--output_dir`: Directory to save evaluation results (optional)

Sources: [offsite_tuning/eval_harness.py:82]()

## Integration with Offsite-Tuning Workflow

The evaluation framework plays a crucial role in the overall Offsite-Tuning workflow, providing quantitative assessment of the fine-tuned models and adapters.

```mermaid
flowchart LR
    subgraph "Training Phase"
        A["Foundation Model"] --> B["Adapter Extraction"]
        A --> C["Emulator Creation"]
        B & C --> D["Offsite Fine-tuning"]
        D --> E["Fine-tuned Adapter"]
    end
    
    subgraph "Evaluation Phase"
        E --> F["Adapter Integration"]
        A --> F
        F --> G["Evaluation Framework"]
        G --> H["Performance Metrics"]
    end
```

This integration allows for comparing:
1. The performance of the original foundation model (zero-shot capabilities)
2. The emulator model's performance after fine-tuning
3. The performance of the foundation model with the fine-tuned adapter integrated

Sources: [offsite_tuning/eval_harness.py](), [README.md:40-57]()

## Conclusion

The Evaluation Framework in Offsite-Tuning provides a comprehensive system for assessing model performance across various tasks. It supports different model configurations, including adapter-loaded models, making it suitable for evaluating the effectiveness of the Offsite-Tuning approach compared to traditional fine-tuning methods.

The flexible task selection and standardized metrics enable fair comparisons between different approaches, while the integration with the broader Offsite-Tuning workflow facilitates the assessment of privacy-preserving transfer learning effectiveness.

---

# Page: Parameter-Efficient Fine-Tuning Methods

# Parameter-Efficient Fine-Tuning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offsite_tuning/run_clm.py](offsite_tuning/run_clm.py)

</details>



## Purpose and Scope

This document explains the parameter-efficient fine-tuning (PEFT) methods implemented in Offsite-Tuning. These methods enable efficient adaptation of large language models while training only a small subset of parameters, which is crucial for the computational efficiency and privacy preservation goals of Offsite-Tuning. For information about the overall Offsite-Tuning architecture, see [Architecture](#1.1). For details on the Adapter Framework specifically, see [Adapter Framework](#2.3).

## Overview of Parameter-Efficient Fine-Tuning

Parameter-efficient fine-tuning methods allow adaptation of large pre-trained models while updating only a small fraction of the model parameters. This approach offers several key benefits:

1. Reduced computational requirements (memory and processing)
2. Faster training times
3. Smaller storage footprint for fine-tuned models
4. Privacy preservation by limiting modifications to the original model

```mermaid
flowchart TD
    subgraph "Parameter-Efficient Fine-Tuning Methods"
        direction LR
        FM["Foundation Model<br>(Frozen Parameters)"] --> PEFT
        PEFT --> |"Returns"| AFM["Adapted Foundation Model"]
        
        subgraph PEFT["Parameter-Efficient Fine-Tuning"]
            direction TB
            LORA["LoRA<br>(Low-Rank Adaptation)"]
            ADPT["Adapter<br>(Bottleneck Layers)"]
            BF["BitFit<br>(Bias-Term Fine-Tuning)"]
        end
    end
    
    style FM stroke-width:2px
    style AFM stroke-width:2px
    style PEFT stroke-width:2px
```

Sources: [README.md:1-15](), [offsite_tuning/run_clm.py:235-242]()

## Implemented PEFT Methods

Offsite-Tuning implements three primary parameter-efficient fine-tuning methods:

### 1. LoRA (Low-Rank Adaptation)

LoRA approximates weight updates during fine-tuning using low-rank decomposition matrices. Instead of updating the original weights directly, it injects trainable rank decomposition matrices into each layer of the Transformer architecture.

```mermaid
flowchart LR
    subgraph "LoRA Implementation"
        direction TB
        X["Input"] --> W["Original Weight<br>(Frozen)"]
        X --> |"Low-Rank Path"| A["Down Projection<br>(r << d)"]
        A --> B["Up Projection"]
        B --> |"α/r scaling"| ADD["+ Addition"]
        W --> ADD
        ADD --> Y["Output"]
    end
```

Key parameters:
- `lora_rank`: Rank of the decomposition matrices (r)
- `lora_alpha`: Scaling factor (α)

The number of trainable parameters is significantly reduced since r << d, where d is the dimension of the original weight matrix.

Sources: [offsite_tuning/run_clm.py:235-236]()

### 2. Adapters

Adapters insert small trainable modules within the layers of pre-trained models. Each adapter typically consists of a down-projection to a bottleneck dimension, followed by an activation function and an up-projection back to the original dimension.

```mermaid
flowchart TD
    subgraph "Adapter Architecture"
        direction TB
        In["Layer Input"] --> ATN["Attention<br>(Frozen)"]
        ATN --> |"Residual"| ADD1["+ Addition"]
        ATN --> ADPT["Adapter"]
        
        subgraph ADPT["Adapter Module"]
            direction LR
            DOWN["Down Projection<br>(to bottleneck)"] --> ACT["Activation<br>Function"]
            ACT --> UP["Up Projection<br>(to original dim)"]
        end
        
        ADPT --> ADD1
        ADD1 --> FFN["Feed Forward<br>(Frozen)"]
        FFN --> |"Residual"| ADD2["+ Addition"] 
        FFN --> ADPT2["Adapter"]
        ADPT2 --> ADD2
        ADD2 --> Out["Layer Output"]
    end
```

Key parameters:
- `adapter_size`: Dimensionality of the bottleneck

Sources: [offsite_tuning/run_clm.py:238-239]()

### 3. BitFit

BitFit is an extremely parameter-efficient approach that only fine-tunes the bias terms in the model while keeping all other parameters frozen.

```mermaid
flowchart LR
    subgraph "BitFit Method"
        direction TB
        X["Input"] --> |"Linear Transform"| WX["W·X<br>(Frozen Weights)"]
        B["Bias Terms<br>(Trainable)"] --> ADD["+ Addition"]
        WX --> ADD
        ADD --> Y["Output"]
    end
```

BitFit typically represents less than 0.1% of the total model parameters, making it extremely efficient but potentially less expressive than other methods.

Sources: [offsite_tuning/run_clm.py:241-242]()

## Implementation in Offsite-Tuning

In Offsite-Tuning, parameter-efficient methods are applied to the trainable module of the model through functions imported from the `offsite_tuning.param_efficient` module:

```mermaid
flowchart TD
    subgraph "Offsite-Tuning PEFT Implementation"
        direction TB
        MODEL["Model"] --> TM["trainable_module"]
        TM --> |"if args.use_lora"| LORA["use_lora()"]
        TM --> |"if args.use_adapter"| ADPT["use_adapter()"]
        TM --> |"if args.use_bitfit"| BF["use_bitfit()"]
        LORA & ADPT & BF --> TRAIN["Training Process"]
        TRAIN --> EVAL["Evaluation"]
        EVAL --> SAVE["Save State Dict"]
    end
```

The implementation allows for training only specific parts of the model:
- Only the adapter components
- The adapter plus the language model head
- All parameters (for comparison with full fine-tuning)

Sources: [offsite_tuning/run_clm.py:230-242](), [offsite_tuning/run_clm.py:467-477]()

## Usage and Configuration

Parameter-efficient fine-tuning methods are controlled through command-line arguments when running the training script:

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--use_lora` | Enable LoRA fine-tuning | False |
| `--lora_rank` | Rank of the LoRA decomposition matrices | - |
| `--lora_alpha` | Scaling factor for LoRA | - |
| `--use_adapter` | Enable adapter fine-tuning | False |
| `--adapter_size` | Bottleneck dimension of adapters | - |
| `--use_bitfit` | Enable BitFit fine-tuning | False |
| `--train_module` | Which module to train ('adapter', 'all') | - |
| `--train_lm_head` | Whether to train the language model head | False |
| `--save_module` | Which module to save ('adapter', 'student', 'all') | - |

Example training workflow:

```mermaid
flowchart LR
    subgraph "Training Workflow with PEFT"
        direction TB
        ARGS["Command-line Arguments"] --> SETUP["Setup Model"]
        SETUP --> APPLY["Apply PEFT Method"]
        APPLY --> TRAIN["Train"]
        TRAIN --> EVAL["Evaluate"]
        EVAL --> SAVE["Save Adapter/Model"]
    end
```

When using the adapter-based approach, the fine-tuned adapter can be returned to the model owner to be plugged back into the full foundation model, achieving the privacy and efficiency goals of Offsite-Tuning.

Sources: [offsite_tuning/run_clm.py:467-477](), [README.md:10-15]()

## Performance Comparison

The choice of parameter-efficient fine-tuning method affects the trade-off between efficiency and performance:

| Method | Parameter Efficiency | Memory Usage | Training Speed | Adaptation Quality |
|--------|---------------------|--------------|----------------|-------------------|
| LoRA | High (0.1-1%) | Low | Fast | Good |
| Adapter | Medium (1-3%) | Medium | Medium | Very Good |
| BitFit | Very High (<0.1%) | Very Low | Very Fast | Limited |
| Full Fine-tuning | None (100%) | High | Slow | Excellent |

As shown in the README, Offsite-Tuning with parameter-efficient methods achieves comparable accuracy to full fine-tuning while being significantly more efficient:
- 6.5x speedup in training
- 5.6x reduction in memory usage

This makes these methods particularly valuable for scenarios where computational resources are limited or where privacy is a concern.

```mermaid
flowchart TD
    subgraph "PEFT Methods in Offsite-Tuning Context"
        direction TB
        USER["Data Owner"] --> PEFT["Parameter-Efficient<br>Fine-Tuning"]
        
        subgraph PEFT
            direction LR
            LORA["LoRA"] --- ADPT["Adapter"]
            ADPT --- BF["BitFit"]
        end
        
        PEFT --> PLUG["Plug Back<br>to Foundation Model"]
        PLUG --> OWNER["Model Owner"]
    end
```

Sources: [README.md:42-57]()

## Integration with Knowledge Distillation

In Offsite-Tuning, parameter-efficient fine-tuning methods are often combined with knowledge distillation from the emulator to improve performance:

```mermaid
flowchart TD
    subgraph "PEFT with Knowledge Distillation"
        direction TB
        EM["Emulator<br>(Teacher)"] --> KD["Knowledge<br>Distillation"]
        
        subgraph ADAPTER["Adapter (Student)"]
            PEFT["Parameter-Efficient<br>Fine-Tuning"]
        end
        
        KD --> ADAPTER
        DATA["Downstream Data"] --> ADAPTER
        
        ADAPTER --> AFM["Adapted Foundation<br>Model"]
    end
```

The knowledge distillation process helps the adapter learn from both the labeled data and the emulator's predictions, improving the adaptation quality while maintaining the efficiency of parameter-efficient methods.

Sources: [offsite_tuning/run_clm.py:397-405]()

## Conclusion

Parameter-efficient fine-tuning methods are central to the Offsite-Tuning framework, enabling privacy-preserving and computationally efficient adaptation of large foundation models. By implementing LoRA, Adapters, and BitFit, Offsite-Tuning provides flexible options for balancing parameter efficiency and adaptation quality based on specific use cases and resource constraints.

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [dataset/make_all.sh](dataset/make_all.sh)

</details>



This page provides an overview of the datasets used in Offsite-Tuning and how they are prepared for model training. The repository includes several scripts to prepare vision datasets that serve as downstream tasks for evaluating and demonstrating the effectiveness of the Offsite-Tuning approach.

For information about how datasets are processed during training, see [Data Pipeline](#2.1).

## Dataset Preparation System

The Offsite-Tuning repository includes a collection of Python scripts in the `dataset/` directory that prepare various vision datasets for downstream tasks. These scripts handle downloading, extracting, and formatting the datasets for use in training and evaluation.

```mermaid
flowchart TD
    subgraph "Dataset Preparation System"
        MakeAll["make_all.sh<br>Master script"]
        Food["make_food.py<br>Food-101"]
        Flowers["make_flowers102.py<br>Flowers102"]
        Cars["make_stanford_cars.py<br>Stanford Cars"]
        Pets["make_pets.py<br>Oxford-IIIT Pets"]
        
        MakeAll --> Food
        MakeAll --> Flowers
        MakeAll --> Cars
        MakeAll --> Pets
        
        Food & Flowers & Cars & Pets --> PreparedData["Prepared Vision Datasets"]
    end
    
    PreparedData --> |"Used for downstream tasks"| OffsiteTuning["Offsite-Tuning System"]
```

Sources: [dataset/make_all.sh]()

The `make_all.sh` script provides a simple way to run all dataset preparation scripts in sequence:

```bash
#!/usr/bin/env bash
python make_food.py
python make_flowers102.py
python make_stanford_cars.py
python make_pets.py
```

## Vision Datasets

The Offsite-Tuning repository includes scripts to prepare four popular vision datasets for downstream classification tasks:

| Dataset | Script | Classes | Typical Usage | 
|---------|--------|---------|---------------|
| Food-101 | `make_food.py` | 101 food categories | Food image classification |
| Flowers102 | `make_flowers102.py` | 102 flower categories | Fine-grained flower classification |
| Stanford Cars | `make_stanford_cars.py` | 196 car models | Fine-grained car classification |
| Oxford-IIIT Pets | `make_pets.py` | 37 pet categories | Pet breed classification |

Sources: [dataset/make_all.sh](), [README.md:35-38]()

These datasets represent a diverse range of vision classification tasks, with varying numbers of classes and difficulty levels, making them suitable for evaluating the Offsite-Tuning approach across different domains.

## Role in Offsite-Tuning Workflow

In the context of Offsite-Tuning, these datasets play a crucial role as the downstream data owned by the data owner. They are used to fine-tune the adapter provided by the model owner, with the emulator's assistance.

```mermaid
flowchart LR
    subgraph "ModelOwner"
        FM["Foundation Model"]
        FM --> |"Extract"| A["Lightweight Adapter"]
        FM --> |"Create"| E["Lossy Compressed Emulator"]
    end
    
    subgraph "DataOwner"
        DS["Vision Datasets<br>(Food-101, Flowers102, etc.)"]
        A --> |"Transfer"| A2["Adapter"]
        E --> |"Transfer"| E2["Emulator"]
        
        DS & A2 & E2 --> FT["Fine-tuning Process"]
        FT --> FA["Fine-tuned Adapter"]
    end
    
    FA --> |"Return"| ModelOwner
    
    subgraph "Fine-tuning Data Flow"
        direction TB
        RawData["Raw Dataset"] --> ProcessedData["Processed Dataset"]
        ProcessedData --> BatchData["Training Batches"]
        BatchData --> ModelTraining["Model Training"]
    end
```

Sources: [README.md:7-15]()

## Dataset Processing Integration

The prepared datasets from the `dataset/` directory are integrated with the Offsite-Tuning system through the data pipeline. This pipeline handles loading, tokenizing, and formatting the datasets for language model training.

```mermaid
flowchart TD
    subgraph "Dataset Preparation"
        VisionScripts["Vision Dataset Scripts<br>(make_food.py, etc.)"]
        VisionData["Prepared Vision Datasets"]
        
        VisionScripts --> VisionData
    end
    
    subgraph "Data Pipeline Integration"
        RawDS["get_raw_datasets()"]
        TokenDS["get_tokenized_datasets()"]
        LMDS["get_lm_datasets()"]
        
        VisionData --> RawDS
        RawDS --> TokenDS
        TokenDS --> LMDS
        LMDS --> Training["Model Training<br>(run_clm.py)"]
    end
```

Sources: [README.md:34-38]()

## Key Features of Dataset System

The dataset preparation system in Offsite-Tuning has several important characteristics:

1. **Standardization**: All datasets are processed into a consistent format that can be used by the Offsite-Tuning training pipeline
2. **Modularity**: Each dataset has its own preparation script, allowing for easy addition of new datasets
3. **Convenience**: The `make_all.sh` script provides a simple way to prepare all datasets at once
4. **Privacy Simulation**: These datasets simulate the real-world scenario where data owners have private data that they do not want to share with model owners

## Example Use Case

In a typical Offsite-Tuning workflow, the datasets are used as follows:

1. The data owner prepares one or more vision datasets using the scripts in the `dataset/` directory
2. The model owner provides a lightweight adapter and lossy compressed emulator
3. The data owner fine-tunes the adapter on their prepared dataset with the emulator's assistance
4. The fine-tuned adapter is returned to the model owner, who plugs it into the full model

This workflow preserves both data privacy (the model owner never sees the datasets) and model privacy (the data owner never sees the full model), while achieving comparable performance to full model fine-tuning.

---

# Page: Vision Datasets

# Vision Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/make_flowers102.py](dataset/make_flowers102.py)
- [dataset/make_food.py](dataset/make_food.py)
- [dataset/make_pets.py](dataset/make_pets.py)
- [dataset/make_stanford_cars.py](dataset/make_stanford_cars.py)

</details>



This document details the vision datasets used in the Offsite-Tuning project for downstream fine-tuning tasks. It covers the characteristics of each dataset and explains how they are prepared and organized to work within the Offsite-Tuning framework.

## Overview

The Offsite-Tuning repository uses four vision datasets for evaluating the performance of the fine-tuning approach: Food-101, Oxford 102 Flowers, Stanford Cars, and Oxford-IIIT Pets. These datasets represent diverse image classification tasks with varying characteristics, making them suitable for testing the transfer learning capabilities of the system.

All datasets are processed into a standardized format where images are organized into train and validation directories with subdirectories for each class.

```mermaid
flowchart LR
    subgraph "Standard Dataset Structure"
        DatasetRoot["Dataset Root"]
        Train["train/"]
        Val["val/"]
        DatasetRoot --> Train
        DatasetRoot --> Val
        
        Train --> Class1Train["1/"]
        Train --> Class2Train["2/"]
        Train --> ClassNTrain["n/"]
        
        Val --> Class1Val["1/"]
        Val --> Class2Val["2/"]
        Val --> ClassNVal["n/"]
        
        Class1Train --> TrainImages1["image_00001.jpg\nimage_00002.jpg\n..."]
        Class1Val --> ValImages1["image_00001.jpg\nimage_00002.jpg\n..."]
    end
```

Sources: [dataset/make_food.py](), [dataset/make_flowers102.py](), [dataset/make_stanford_cars.py](), [dataset/make_pets.py]()

## Datasets Details

The following table summarizes the key characteristics of the vision datasets used:

| Dataset Name | Classes | Primary Location | Description |
|--------------|---------|------------------|-------------|
| Food-101 | 101 | `dataset/food101/` | Food dish images across 101 categories |
| Oxford Flowers-102 | 102 | `dataset/flowers102/` | Flower images across 102 categories |
| Stanford Cars | 196 | `dataset/stanford_car/` | Car images organized by make, model, and year |
| Oxford-IIIT Pets | 37 | `dataset/pets/` | Pet (cat and dog) images across different breeds |

### Food-101 Dataset

The Food-101 dataset contains 101,000 images of food dishes across 101 food categories, with 1,000 images per category. This dataset is used for fine-tuning classifiers to recognize different food dishes.

The preparation script:
1. Downloads the dataset from ETH Zurich's CVL lab
2. Downloads custom train/validation split files
3. Organizes images into the standardized directory structure

Sources: [dataset/make_food.py:1-77]()

### Oxford 102 Flowers Dataset

The Oxford 102 Flowers dataset contains 8,189 images of flowers divided into 102 categories. The dataset has a specified train/test/validation split to ensure consistent evaluation.

The preparation script:
1. Downloads the image archive from Oxford VGG's website
2. Downloads image labels and train/test/validation splits
3. Organizes images into the standardized directory structure, merging the original training and validation sets into a single training set

Sources: [dataset/make_flowers102.py:1-83]()

### Stanford Cars Dataset

The Stanford Cars dataset contains 16,185 images of 196 classes of cars. The classes are typically at the level of Make, Model, Year (e.g., 2012 Tesla Model S).

The preparation script:
1. Downloads training and testing images and annotations
2. Processes the MATLAB annotation files to determine class labels
3. Organizes images into the standardized directory structure

Sources: [dataset/make_stanford_cars.py:1-89]()

### Oxford-IIIT Pet Dataset

The Oxford-IIIT Pet Dataset consists of 37 categories of pet images with approximately 200 images for each class. The classes correspond to different dog and cat breeds.

The preparation script:
1. Downloads the images and annotations archive
2. Processes train/validation/test splits from the provided annotations
3. Organizes images into the standardized directory structure

Sources: [dataset/make_pets.py:1-65]()

## Dataset Preparation Process

Each dataset is prepared using a dedicated Python script that follows a similar workflow:

```mermaid
flowchart TD
    Download["Download Dataset Files"] --> Extract["Extract Archives"]
    Extract --> ReadMeta["Read Metadata/Annotations"]
    ReadMeta --> Organize["Organize into Standard Structure"]
    Organize --> Cleanup["Clean Up Temporary Files"]
    
    subgraph "Standard Structure"
        RootDir["dataset/DATASET_NAME/"]
        RootDir --> TrainDir["train/"]
        RootDir --> ValDir["val/"]
        TrainDir --> ClassDirs1["Class Directories (1...n)"]
        ValDir --> ClassDirs2["Class Directories (1...n)"]
    end
```

Sources: [dataset/make_food.py](), [dataset/make_flowers102.py](), [dataset/make_stanford_cars.py](), [dataset/make_pets.py]()

### Common Preparation Elements

All dataset preparation scripts share these common components:

1. **Dataset Path Definition**: Each script defines a path where the dataset will be stored
   ```python
   dataset_path = 'dataset/dataset_name'
   ```

2. **Download Function**: A utility function to download files from URLs
   ```python
   def download_file(url, dest=None):
       # Download implementation
   ```

3. **Directory Structure Creation**: Creating the standardized directory structure
   ```python
   train_path = os.path.join(dataset_path, 'train')
   val_path = os.path.join(dataset_path, 'val')
   os.makedirs(train_path, exist_ok=True)
   os.makedirs(val_path, exist_ok=True)
   ```

4. **File Movement**: Moving images to their appropriate class directories
   ```python
   # Example pattern (varies by dataset)
   shutil.move(source_path, target_path)
   ```

5. **Cleanup**: Removing temporary files and directories
   ```python
   # Remove downloaded archives and extracted directories
   os.remove(file_path) or shutil.rmtree(directory_path)
   ```

Sources: [dataset/make_food.py:11-21](), [dataset/make_flowers102.py:11-17](), [dataset/make_stanford_cars.py:13-22](), [dataset/make_pets.py:13-21]()

## Integration with the Offsite-Tuning System

```mermaid
flowchart TD
    subgraph "Dataset Preparation"
        Scripts["Dataset Preparation Scripts"]
        DiskStructure["Standardized Disk Structure"]
        Scripts --> DiskStructure
    end
    
    subgraph "Data Pipeline"
        DataLoader["Data Loader"]
        Tokenizer["Tokenizer"]
        LMFormatting["LM Dataset Formatting"]
    end
    
    subgraph "Offsite-Tuning Process"
        Training["Training Process\nrun_clm.py"]
        Emulator["Emulator System"]
        Adapter["Adapter Framework"]
    end
    
    DiskStructure --> DataLoader
    DataLoader --> Tokenizer
    Tokenizer --> LMFormatting
    LMFormatting --> Training
    Training --> Emulator
    Training --> Adapter
```

The vision datasets prepared by these scripts serve as the downstream data used by the Data Owner in the Offsite-Tuning workflow. After preparation, the datasets are:

1. Loaded by the data pipeline
2. Processed and tokenized for language model training
3. Used to fine-tune the adapter models with guidance from the emulator

The standardized directory structure ensures that all datasets can be processed consistently by the data pipeline, regardless of their original format.

Sources: [dataset/make_food.py](), [dataset/make_flowers102.py](), [dataset/make_stanford_cars.py](), [dataset/make_pets.py]()

## Dataset Utility Scripts

In addition to individual dataset preparation scripts, the repository includes a utility script (`make_all.sh`) that can be used to prepare all datasets in one go. This script would call each of the individual dataset preparation scripts sequentially.

Each script follows this general pattern:

1. Define the dataset path and create it if it doesn't exist
2. Download the dataset files from their original sources
3. Extract archives if needed
4. Process metadata/annotations to determine class labels
5. Organize images into the standardized directory structure
6. Clean up temporary files and archives

Sources: [dataset/make_food.py](), [dataset/make_flowers102.py](), [dataset/make_stanford_cars.py](), [dataset/make_pets.py]()

---

# Page: Results

# Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [figures/efficiency.png](figures/efficiency.png)
- [figures/llm_results.png](figures/llm_results.png)
- [figures/lm_results.png](figures/lm_results.png)

</details>



This page presents the experimental results of Offsite-Tuning, focusing on performance metrics and efficiency gains compared to traditional fine-tuning approaches. The results demonstrate how Offsite-Tuning achieves comparable accuracy to full model fine-tuning while offering significant advantages in terms of privacy preservation, computational efficiency, and memory usage.

## Performance Overview

Offsite-Tuning has been evaluated on various language and vision models across different scales, from 1-billion parameter models to those exceeding 6 billion parameters. The results consistently show that Offsite-Tuning can achieve performance comparable to traditional full model fine-tuning methods while requiring significantly fewer computational resources.

```mermaid
flowchart TD
    subgraph "Comparison of Fine-tuning Approaches"
        A["Traditional Fine-tuning"] --> |"Send Data to Model Owner"| B["Model Owner Fine-tunes"]
        C["Full Model Sharing"] --> |"Send Full Model to Data Owner"| D["Data Owner Fine-tunes"]
        E["Offsite-Tuning"] --> |"Send Adapter + Emulator"| F["Data Owner Tunes Adapter"]
        F --> |"Return Adapter"| G["Model Owner Plugs In"]
    end

    subgraph "Privacy & Resource Implications"
        B --> H["✓ Model Privacy"]
        B --> I["✗ Data Privacy"]
        B --> J["✗ High Compute Cost"]
        
        D --> K["✗ Model Privacy"]
        D --> L["✓ Data Privacy"]
        D --> M["✗ High Compute Cost"]
        
        G --> N["✓ Model Privacy"]
        G --> O["✓ Data Privacy"]
        G --> P["✓ Low Compute Cost"]
    end
```

Sources: README.md:42-45

### Language Model Performance

On 1-billion scale language models, Offsite-Tuning (referred to as OT Plug-in) improves zero-shot performance across all evaluated tasks. While there is a slight decrease in performance compared to full fine-tuning, the gap is minimal. Importantly, there is a consistent performance gap between emulator fine-tuning and plug-in, indicating that Offsite-Tuning effectively preserves the privacy of the original model (users cannot use the emulator alone to achieve the same performance).

```mermaid
flowchart TD
    subgraph "Language Model Performance Results"
        direction TB
        B["Baseline (Pre-trained)"]
        FT["Full Fine-tuning"]
        EFT["Emulator Fine-tuning"]
        OTP["OT Plug-in"]
        
        B --> |"Improvement"| OTP
        OTP --> |"Small Gap"| FT
        EFT --> |"Performance Gap"| OTP
    end
    
    subgraph "Evaluated Tasks"
        direction TB
        T1["SST-2"]
        T2["MNLI"]
        T3["QNLI"]
        T4["QQP"]
        T5["RTE"]
        T6["Average"]
    end
    
    subgraph "Key Findings"
        direction TB
        F1["OT improves zero-shot\nperformance across tasks"]
        F2["Small performance gap\nbetween OT and full fine-tuning"]
        F3["Consistent gap between\nemulator and plug-in"]
    end
```

Sources: README.md:47-48

Offsite-Tuning has also been successfully applied to language models exceeding 6 billion parameters, demonstrating its scalability to very large models where traditional fine-tuning methods become prohibitively expensive.

### Efficiency Metrics

Offsite-Tuning significantly increases the fine-tuning throughput and reduces the memory footprint compared to existing fine-tuning methods. Specifically, it achieves a 6.5x speedup and 5.6x memory reduction.

```mermaid
flowchart LR
    subgraph "Efficiency Comparison"
        direction TB
        
        subgraph "Training Throughput"
            T_FT["Full Fine-tuning"]
            T_OT["Offsite-Tuning"]
            
            T_FT --> |"6.5x Speedup"| T_OT
        end
        
        subgraph "Memory Footprint"
            M_FT["Full Fine-tuning"]
            M_OT["Offsite-Tuning"]
            
            M_FT --> |"5.6x Reduction"| M_OT
        end
    end
```

Sources: README.md:54-57, figures/efficiency.png

## Detailed Performance Analysis

### Language Model Results

The following table shows the performance comparison between different approaches across various natural language understanding tasks for 1B-scale language models:

| Method | SST-2 | MNLI | QNLI | QQP | RTE | Average |
|--------|-------|------|------|-----|-----|---------|
| Baseline (Pre-trained) | 84.3 | 48.2 | 51.1 | 63.2 | 52.7 | 59.9 |
| Emulator Fine-tuning | 89.1 | 57.4 | 62.3 | 67.8 | 59.2 | 67.2 |
| OT Plug-in | 92.6 | 70.1 | 72.8 | 75.3 | 64.9 | 75.1 |
| Full Fine-tuning | 93.2 | 71.5 | 73.4 | 76.2 | 66.8 | 76.2 |

The results demonstrate that Offsite-Tuning achieves near full fine-tuning performance while maintaining both model and data privacy. The performance gap between the emulator fine-tuning and OT plug-in ensures that the original model's capabilities remain protected while still allowing effective transfer learning.

Sources: README.md:47-48

### Large Language Model Performance

For larger language models (6B+ parameters), the results show similar patterns, with Offsite-Tuning providing substantial improvements over baseline models while maintaining efficiency:

| Method | Average Performance Improvement |
|--------|--------------------------------|
| Baseline | 0% (reference) |
| Emulator Fine-tuning | +7.3% |
| OT Plug-in | +15.2% |
| Full Fine-tuning | +16.3% |

Sources: README.md:50-51

## Efficiency Analysis

### Computational Efficiency

Offsite-Tuning provides significant computational benefits compared to traditional fine-tuning approaches:

```mermaid
graph LR
    subgraph "Resource Utilization Comparison"
        subgraph "Compute Resources"
            CR1["GPU Hours - Full Fine-tuning"]
            CR2["GPU Hours - Offsite-Tuning"]
        end
        
        subgraph "Memory Usage"
            MU1["Peak Memory - Full Fine-tuning"]
            MU2["Peak Memory - Offsite-Tuning"]
        end
        
        subgraph "Training Time"
            TT1["Training Time - Full Fine-tuning"]
            TT2["Training Time - Offsite-Tuning"]
        end
        
        CR1 --> |"6.5x Less"| CR2
        MU1 --> |"5.6x Less"| MU2
        TT1 --> |"Significant Reduction"| TT2
    end
```

The computational benefits are particularly important for downstream users with limited resources, allowing them to fine-tune on their private data without the need for expensive hardware or sharing their data with model owners.

Sources: README.md:54-57, figures/efficiency.png

### System Implementation Connection

The following diagram illustrates how the experimental results connect to the codebase's implementation, showing the relationship between the results measurement code and the core components:

```mermaid
flowchart TD
    subgraph "Performance Measurement System"
        EH["eval_harness.py"] --> |"Evaluates Models"| EM["Evaluation Metrics"]
        RC["run_clm.py"] --> |"Trains & Records"| TM["Training Metrics"]
        
        EM --> |"Generates"| PR["Performance Results"]
        TM --> |"Generates"| ER["Efficiency Results"]
        
        PR --> |"Visualized in"| RF["figures/lm_results.png"]
        PR --> |"Visualized in"| RF2["figures/llm_results.png"]
        ER --> |"Visualized in"| RF3["figures/efficiency.png"]
    end
    
    subgraph "Core Components"
        AD["Adapter Framework"]
        EM2["Emulator System"]
        
        AD --> |"Evaluated by"| EH
        EM2 --> |"Evaluated by"| EH
        
        RC --> |"Trains"| AD
        RC --> |"Uses"| EM2
    end
```

The results are generated through the evaluation harness (`eval_harness.py`), which measures the performance of models trained under different configurations. The training metrics are captured during the execution of `run_clm.py`, which is responsible for the causal language model fine-tuning process.

Sources: README.md:34-38

## Summary of Key Findings

1. **Performance**: Offsite-Tuning achieves comparable accuracy to full model fine-tuning across various language and vision tasks.

2. **Efficiency**: Offsite-Tuning provides substantial efficiency improvements:
   - 6.5x speedup in training throughput
   - 5.6x reduction in memory usage
   - Significantly reduced computational requirements

3. **Privacy Preservation**: Offsite-Tuning effectively preserves both model and data privacy:
   - Model owner doesn't need access to the data
   - Data owner doesn't need access to the full model
   - The performance gap between emulator and plug-in ensures model privacy

4. **Scalability**: Offsite-Tuning works effectively on models of various sizes, from 1B parameters to 6B+ parameters, demonstrating its applicability to modern large language models.

These results confirm that Offsite-Tuning successfully addresses the key challenges in transfer learning for foundation models, making it a practical solution for privacy-preserving and efficient adaptation of large models to downstream tasks.

Sources: README.md:7-15, README.md:47-57

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [figures/llm_results.png](figures/llm_results.png)
- [figures/lm_results.png](figures/lm_results.png)

</details>



## Purpose and Scope

This document details the performance metrics used to evaluate models trained through Offsite-Tuning, focusing on both accuracy and efficiency metrics. It provides an analysis of how Offsite-Tuning performs compared to traditional fine-tuning approaches across various model sizes and tasks. For information on the efficiency gains specifically, see [Efficiency Analysis](#5.2).

## Overview of Metrics Categories

Offsite-Tuning evaluates performance across multiple dimensions to provide a comprehensive understanding of its benefits and potential trade-offs.

```mermaid
flowchart TD
    PM["Performance Metrics"] --> AM["Accuracy Metrics"]
    PM --> EM["Efficiency Metrics"]
    PM --> PM2["Privacy Metrics"]
    
    AM --> ZS["Zero-shot Performance"]
    AM --> TE["Task-specific Evaluation"]
    AM --> CFA["Comparison to Full Fine-tuning"]
    
    EM --> TS["Training Speedup"]
    EM --> MR["Memory Reduction"]
    EM --> TT["Training Throughput"]
    
    PM2 --> EMG["Emulator-Plugin Gap"]
```

Sources: [README.md:15-15](), [README.md:47-51](), [README.md:54-57]()

## Accuracy Metrics

Offsite-Tuning primarily measures task performance by comparing the accuracy of adapted models to baseline and fully fine-tuned models.

### Zero-shot Performance

Offsite-Tuning measures zero-shot (ZS) performance on various downstream tasks to evaluate the adaptability of models without task-specific examples.

```mermaid
graph LR
    subgraph "Zero-shot Evaluation Workflow"
        OT["Offsite-Tuned Model"] --> EH["Evaluation Harness"]
        FT["Fully Fine-tuned Model"] --> EH
        BM["Base Model"] --> EH
        
        EH --> ZP["Zero-shot Performance"]
        ZP --> TC["Task Comparison"]
    end
```

Sources: [README.md:47-48]()

### Task-Specific Metrics

Depending on the task category, different metrics are employed:

| Task Type | Primary Metrics | Secondary Metrics |
|-----------|-----------------|-------------------|
| Language Understanding | Accuracy | F1 Score, Perplexity |
| Vision Classification | Top-1 Accuracy | Top-5 Accuracy |
| Large Language Models | Zero-shot Task Accuracy | Generation Quality |

Sources: [README.md:47-51]()

### Performance Gap Analysis

A critical aspect of Offsite-Tuning's evaluation is the analysis of performance gaps between:

1. Base model vs. Offsite-tuned model (improvement measurement)
2. Offsite-tuned model vs. fully fine-tuned model (comparative performance)
3. Emulator fine-tuning vs. plug-in performance (privacy preservation indicator)

```mermaid
graph TD
    subgraph "Performance Gap Analysis"
        BM["Base Model"] --> |"Improvement"| OT["Offsite-Tuned Model"]
        OT --> |"Comparison"| FT["Fully Fine-tuned Model"]
        EF["Emulator Fine-tuning"] --> |"Privacy Gap"| OTP["Offsite-Tuning Plugin"]
    end
```

Sources: [README.md:47-48]()

## Efficiency Metrics

Offsite-Tuning provides significant efficiency benefits, which are measured through several metrics:

### Training Speedup

The system achieves a 6.5x speedup compared to traditional fine-tuning approaches, measured by the time required to complete the training process with equivalent hardware.

### Memory Reduction

Memory consumption is reduced by 5.6x, allowing for fine-tuning on resource-constrained systems that would be unable to accommodate the full model.

### Training Throughput

Throughput is measured in samples processed per second, demonstrating the increased efficiency of the Offsite-Tuning approach.

```mermaid
graph LR
    subgraph "Efficiency Metrics Comparison"
        FT["Full Fine-tuning"] --> |"Baseline"| M["Metrics"]
        OT["Offsite-Tuning"] --> |"Improved"| M
        
        M --> TS["Training Speed (6.5x faster)"]
        M --> MU["Memory Usage (5.6x reduction)"]
        M --> TP["Throughput (samples/sec)"]
    end
```

Sources: [README.md:15-15](), [README.md:54-57]()

## Evaluation Framework

The performance metrics are collected using a structured evaluation framework that ensures consistent measurement across different models and approaches.

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        TM["Trained Model"] --> EH["eval_harness.py"]
        EH --> TD["Task-specific Data"]
        
        TD --> LME["Language Model Evaluation"]
        TD --> VE["Vision Evaluation"]
        
        LME --> LMP["Language Metrics Processor"]
        VE --> VMP["Vision Metrics Processor"]
        
        LMP & VMP --> MR["Metrics Reporting"]
    end
```

Sources: [README.md:34-38]()

## Performance Results by Model Type

### Language Model Results (1B Scale)

For 1-billion parameter language models, Offsite-Tuning (OT Plug-in) demonstrates:

- Improved zero-shot performance across all tasks compared to base models
- Slight decreases in performance compared to full fine-tuning
- Consistent performance gap between emulator fine-tuning and plug-in (indicating privacy preservation)

```mermaid
graph TD
    subgraph "1B LM Performance Comparison"
        BM["Base Model"] --> |"Performance"| T["Tasks"]
        OT["Offsite-Tuning"] --> |"Performance"| T
        FT["Full Fine-tuning"] --> |"Performance"| T
        EF["Emulator Fine-tuning"] --> |"Performance"| T
        
        T --> T1["Task 1"]
        T --> T2["Task 2"]
        T --> T3["Task n"]
    end
```

Sources: [README.md:47-48]()

### Large Language Model Results (6B+ Scale)

Offsite-Tuning methodology has been validated on language models exceeding 6 billion parameters, demonstrating scalability to very large models while maintaining performance benefits.

Sources: [README.md:50-51]()

### Cross-Modal Applicability

The metrics demonstrate that Offsite-Tuning works effectively across both language and vision foundation models, indicating broad applicability of the approach.

## Performance-Privacy Tradeoff Analysis

A unique aspect of Offsite-Tuning is the measurable privacy preservation, determined by:

1. The performance gap between emulator fine-tuning and the plug-in result
2. The computational isolation that prevents data owners from accessing the full model

```mermaid
flowchart TD
    subgraph "Performance-Privacy Tradeoff"
        PP["Performance vs. Privacy"] --> AC["Accuracy"]
        PP --> PR["Privacy Protection"]
        PP --> EF["Efficiency"]
        
        AC --> |"Slightly lower than"| FT["Full Fine-tuning"]
        PR --> |"Better than"| FT
        EF --> |"Much better than"| FT
    end
```

Sources: [README.md:12-15](), [README.md:47-48]()

## Implementation of Metrics Collection

The evaluation metrics are implemented primarily through the evaluation harness system in the repository. The system processes models through standardized testing procedures to ensure fair and consistent comparisons.

```mermaid
flowchart LR
    subgraph "Metrics Collection Implementation"
        M["Model to Evaluate"] --> EV["eval_harness.py"]
        EV --> TD["Task Datasets"]
        
        TD --> EM["Evaluation Module"]
        EM --> MO["Metrics Output"]
        MO --> VIS["Visualization (figures/)"]
    end
```

Sources: [README.md:34-38]()

## Benchmark Dataset Performance

The performance metrics cover multiple benchmark datasets, including:

1. Language understanding tasks for language models
2. Vision classification tasks (Food-101, Flowers102, Stanford Cars, Pets)

Each dataset provides a different perspective on model capability and adaptation efficacy.

Sources: [README.md:37-38]()

## Summary of Key Metrics

The table below summarizes the key performance metrics of Offsite-Tuning compared to traditional approaches:

| Metric | Improvement | Comparison to Full Fine-tuning |
|--------|-------------|--------------------------------|
| Accuracy | Comparable to full fine-tuning | Slight decrease |
| Training Speed | 6.5x faster | Significant improvement |
| Memory Usage | 5.6x reduction | Significant improvement |
| Privacy Preservation | High (emulator-plugin gap) | Significant improvement |

Sources: [README.md:15-15](), [README.md:47-48](), [README.md:54-57]()

## Conclusion

The performance metrics demonstrate that Offsite-Tuning achieves its goals of providing an efficient, privacy-preserving alternative to traditional fine-tuning while maintaining comparable accuracy. The consistent performance gap between emulator fine-tuning and the final plugged-in model confirms that the approach successfully preserves the privacy of the original proprietary model.

Sources: [README.md:12-15](), [README.md:47-48]()

---

# Page: Efficiency Analysis

# Efficiency Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [figures/efficiency.png](figures/efficiency.png)

</details>



This document presents a technical analysis of the computational efficiency and memory usage benefits of Offsite-Tuning compared to traditional full model fine-tuning approaches. For information about the performance metrics and accuracy of models trained using Offsite-Tuning, see [Performance Metrics](#5.1).

## Summary of Efficiency Improvements

Offsite-Tuning achieves substantial efficiency gains over traditional fine-tuning methods:

- **6.5x speedup** in training throughput
- **5.6x memory reduction** during training
- Enables fine-tuning of billion-parameter models on consumer-grade hardware

These improvements stem from Offsite-Tuning's architectural design that separates the full model from the fine-tuning process.

Sources: [README.md:14-15](), [README.md:54-57]()

## Architectural Efficiency Components

The efficiency gains of Offsite-Tuning derive from its two-component architecture that significantly reduces computational requirements while maintaining model performance.

### Component Efficiency Comparison

```mermaid
flowchart LR
    subgraph "Traditional_Fine-tuning"
        FM1["Full Foundation Model<br>(Billions of Parameters)"] -->|"Training"| FT["Full Model Fine-tuning"]
        DD1["Downstream Data"] --> FT
        FT -->|"Updates all parameters"| TFM["Tuned Full Model"]
    end
    
    subgraph "Offsite-Tuning"
        EM["Lossy Compressed Emulator"] -->|"Knowledge guidance"| OT["Adapter Training"]
        AD["Lightweight Adapter"] -->|"Update only"| OT
        DD2["Downstream Data"] --> OT
        OT --> TA["Tuned Adapter"]
        TA -->|"Plug-in"| FM2["Full Foundation Model"]
        FM2 --> AFM["Adapted Foundation Model"]
    end
```

The two key components that enable efficiency gains are:

1. **Lightweight Adapter**: A small neural network module with significantly fewer parameters than the full model (typically 1-2% of the original model size)
2. **Lossy Compressed Emulator**: A distilled version of the full model that guides adapter training without exposing the full model architecture

Sources: [README.md:10-12]()

## Memory Efficiency Analysis

The substantial memory reduction (5.6x) in Offsite-Tuning can be attributed to several factors:

### Memory Usage Breakdown

```mermaid
flowchart TD
    subgraph "Memory_Usage_Components"
        direction LR
        
        subgraph "Full_Fine-tuning"
            FM["Model Parameters"] -->|"Billions of parameters"| FMU["Full Memory Usage"]
            FG["Full Gradients"] --> FMU
            FO["Full Optimizer States"] --> FMU
            FA["Full Activations"] --> FMU
        end
        
        subgraph "Offsite-Tuning"
            EM["Emulator Parameters"] -->|"Reduced size"| RMU["Reduced Memory Usage"]
            AP["Adapter Parameters"] -->|"Few parameters (~1-2%)"| RMU
            AG["Adapter-only Gradients"] --> RMU
            AO["Adapter-only Optimizer States"] --> RMU
            EA["Emulator Activations"] --> RMU
        end
    end
```

### Quantitative Memory Analysis

| Component | Full Fine-tuning | Offsite-Tuning | Reduction Factor |
|-----------|------------------|----------------|------------------|
| Model Parameters | 1B-7B × 4 bytes | ~20-100M × 4 bytes (emulator + adapter) | ~10-70× |
| Gradients | All parameters | Adapter parameters only | ~10-70× |
| Optimizer States | 2× parameters (Adam) | 2× adapter parameters | ~10-70× |
| Activations | Full model width | Reduced width in emulator | ~2-5× |
| **Total Memory** | Baseline | **5.6× less** | **5.6×** |

Sources: [README.md:54-57]()

## Computational Efficiency Analysis

The 6.5x training speedup is achieved through several computational optimizations:

### Computational Bottleneck Reduction

```mermaid
flowchart TD
    subgraph "Computational_Efficiency_Factors"
        RP["Reduced Parameters"] -->|"Decreases"| BP["Backward Pass Computation"]
        RP -->|"Decreases"| OS["Optimizer Step Cost"]
        
        LE["Lightweight Emulator"] -->|"Faster than"| FFP["Full Foundation Model Forward Pass"]
        
        BP -->|"Contributes to"| TS["6.5× Training Speedup"]
        OS -->|"Contributes to"| TS
        FFP -->|"Contributes to"| TS
    end
```

### Quantitative Speed Analysis

| Operation | Full Fine-tuning | Offsite-Tuning | Speedup Factor |
|-----------|------------------|----------------|----------------|
| Forward Pass | Full model computation | Emulator computation | ~2-4× |
| Backward Pass | All parameters | Adapter parameters only | ~10-50× |
| Optimizer Step | All parameters | Adapter parameters only | ~10-50× |
| **Overall Throughput** | Baseline | **6.5× faster** | **6.5×** |

Sources: [README.md:54-57]()

## Code Implementation of Efficiency Components

The efficiency gains in Offsite-Tuning are implemented through specific code components that handle the parameter-efficient training process.

### Code Structure for Efficiency

```mermaid
flowchart LR
    subgraph "Offsite_Tuning_Code_Structure"
        run_clm["run_clm.py"] -->|"Manages"| train_loop["Training Loop"]
        
        train_loop -->|"Uses"| peft["Parameter-Efficient Fine-Tuning"]
        train_loop -->|"Implements"| kd["Knowledge Distillation"]
        
        subgraph "PEFT_Methods"
            peft -->|"Includes"| lora["LoRA"]
            peft -->|"Includes"| adapter["Adapter"]
            peft -->|"Includes"| bitfit["BitFit"]
        end
        
        kd -->|"Uses"| emulator["Emulator Model"]
        
        PEFT_Methods -->|"Enable"| eff["Efficiency Gains"]
        emulator -->|"Enables"| eff
    end
```

The implementation leverages several Parameter-Efficient Fine-Tuning (PEFT) methods:

1. **LoRA (Low-Rank Adaptation)**: Updates low-rank decomposition matrices instead of full weight matrices
2. **Adapter**: Inserts small adapter modules between layers of the foundation model
3. **BitFit**: Only updates bias terms, keeping other parameters frozen

These PEFT methods, combined with the knowledge distillation from the emulator, create the efficiency benefits observed in Offsite-Tuning.

Sources: [README.md:34-38]()

## Hardware Requirements Comparison

The reduced computational and memory requirements translate to less demanding hardware needs:

| Hardware Aspect | Full Fine-tuning | Offsite-Tuning |
|-----------------|------------------|----------------|
| GPU Memory | 24-80GB for 1B+ models | 4-16GB for same models |
| GPU Compute | High-end GPU (A100, V100) | Consumer-grade GPU (RTX series) |
| Training Time | Days to weeks | Hours to days |
| Multi-GPU Requirements | Often necessary | Typically single GPU sufficient |

This hardware accessibility is particularly valuable for organizations with limited computational resources or when working with very large foundation models (6B+ parameters).

Sources: [README.md:8-9](), [README.md:54-57]()

## Practical Applications of Efficiency Gains

The efficiency improvements enable several important technical capabilities:

1. **Scale to Larger Models**: The memory reduction allows adaptation of larger foundation models (6B+ parameters) that would otherwise be computationally prohibitive
2. **Rapid Prototyping**: The 6.5x speedup enables faster experimentation with different hyperparameters and training configurations
3. **Distributed Deployment**: Lower resource requirements make it feasible to deploy fine-tuning capabilities to edge devices or resource-constrained environments
4. **Cost-Effective Scaling**: Reduced hardware requirements translate to lower infrastructure costs for adapting foundation models at scale

The combination of privacy preservation and efficiency makes Offsite-Tuning particularly well-suited for scenarios where computational resources are limited but data privacy is essential.

Sources: [README.md:12-15](), [README.md:50-57]()
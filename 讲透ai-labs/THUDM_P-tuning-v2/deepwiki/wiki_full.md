# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



P-tuning v2 is a parameter-efficient prompt tuning strategy that applies continuous prompts to every layer of pre-trained transformer models. This implementation enables comparable performance to full fine-tuning while updating only a small subset of parameters (approximately 0.1-3%). The approach is particularly effective for small/medium-sized models and challenging sequence tagging tasks.

For installation instructions and environment setup, see [Installation and Setup](#1.1).
For detailed explanation of the theoretical foundations, see [Key Concepts](#1.2).

## Core Technical Approach

P-tuning v2 implements "deep prompt tuning" - adding trainable continuous prompt vectors to every layer of a pre-trained transformer model rather than just the input layer. While the backbone pre-trained model parameters remain frozen, only the prompt parameters are updated during training.

```mermaid
graph TD
    subgraph "P-tuning v2 Technical Implementation"
        Input["input_ids, attention_mask"] --> Embeddings["Model Embeddings"]
        
        PrefixEncoder["PrefixEncoder.forward()"] --> |"prefix_tuning.key_values"| Layer1
        
        Embeddings --> Layer1["Transformer Layer 1"]
        Layer1 --> Layer2["Transformer Layer 2"]
        PrefixEncoder --> |"prefix_tuning.key_values"| Layer2
        
        Layer2 --> LayerN["..."]
        LayerN --> LastLayer["Transformer Layer N"]
        PrefixEncoder --> |"prefix_tuning.key_values"| LastLayer
        
        LastLayer --> TaskHead["Task-Specific Head"]
        TaskHead --> Outputs["logits, loss"]
    end
```

Sources: [README.md:14-15]()

## System Architecture

The implementation is built around a set of core components that integrate with Hugging Face Transformers:

```mermaid
classDiagram
    class PrefixEncoder {
        +embedding: nn.Embedding
        +trans: nn.Sequential
        +prefix_hidden_size: int
        +hidden_size: int
        +forward(prefix: Tensor): Tensor
    }
    
    class BertPrefixForSequenceClassification {
        +bert: BertModel
        +dropout: nn.Dropout
        +classifier: nn.Linear
        +prefix_encoder: PrefixEncoder
        +pre_seq_len: int
        +n_layer: int
        +get_prompt(batch_size: int): Tensor
        +forward(input_ids, attention_mask, ...): Tuple
    }
    
    class RobertaPrefixForSequenceClassification {
        +roberta: RobertaModel
        +dropout: nn.Dropout
        +classifier: nn.Linear
        +prefix_encoder: PrefixEncoder
        +pre_seq_len: int
        +n_layer: int
        +get_prompt(batch_size: int): Tensor
        +forward(input_ids, attention_mask, ...): Tuple
    }
    
    class DebertaPrefixForSequenceClassification {
        +deberta: DebertaModel
        +dropout: nn.Dropout
        +classifier: nn.Linear
        +prefix_encoder: PrefixEncoder
        +pre_seq_len: int
        +n_layer: int
        +get_prompt(batch_size: int): Tensor
        +forward(input_ids, attention_mask, ...): Tuple
    }
    
    BertPrefixForSequenceClassification o-- PrefixEncoder: contains
    RobertaPrefixForSequenceClassification o-- PrefixEncoder: contains
    DebertaPrefixForSequenceClassification o-- PrefixEncoder: contains
```

Sources: Based on the system architecture diagrams provided

The central component is the `PrefixEncoder`, which transforms learnable embeddings into continuous prompts for each transformer layer. Model-specific implementations (BERT, RoBERTa, DeBERTa) integrate these prompts into their forward passes.

## P-tuning v2 vs. Traditional Fine-tuning

P-tuning v2 differs fundamentally from traditional fine-tuning in its approach to parameter updates:

```mermaid
graph LR
    subgraph "Traditional Fine-tuning"
        A1["Pre-trained Model"] --> B1["Update All Parameters"]
        B1 --> C1["Fine-tuned Model"]
    end
    
    subgraph "P-tuning v2"
        A2["Pre-trained Model"] --> B2["Freeze Model Parameters"]
        B2 --> C2["Add Continuous Prompts to Each Layer"]
        C2 --> D2["Update Only Prompt Parameters"]
        D2 --> E2["Efficiently Tuned Model"]
    end
```

Sources: [README.md:14-15](), [README.md:21-22]()

| Aspect | Traditional Fine-tuning | P-tuning v2 |
|--------|-------------------------|-------------|
| Parameters updated | All model parameters | Only prompt parameters (~0.1-3% of total) |
| Storage requirements | One full model copy per task | One shared model + small prompt parameters per task |
| Memory efficiency | Lower (requires full gradients) | Higher (requires gradients only for prompts) |
| Performance on large models | Strong | Comparable |
| Performance on small models | Strong | Improved compared to other prompt methods |

## Model Implementations and Task Adaptations

The repository supports multiple model architectures and NLP tasks:

```mermaid
graph TD
    subgraph "Model Architectures"
        BERT["BertModel"]
        RoBERTa["RobertaModel"]
        DeBERTa["DebertaModel"]
    end
    
    subgraph "Task-Specific Implementations"
        SeqClass["ForSequenceClassification"]
        TokenClass["ForTokenClassification"]
        QA["ForQuestionAnswering"]
        MultiChoice["ForMultipleChoice"]
    end
    
    BERT --> BertModels["BertPrefixFor*"]
    RoBERTa --> RobertaModels["RobertaPrefixFor*"]
    DeBERTa --> DebertaModels["DebertaPrefixFor*"]
    
    BertModels --> BertSeqClass["BertPrefixForSequenceClassification"]
    BertModels --> BertTokenClass["BertPrefixForTokenClassification"]
    BertModels --> BertQA["BertPrefixForQuestionAnswering"]
    BertModels --> BertMultiChoice["BertPrefixForMultipleChoice"]
    
    RobertaModels --> RobertaSeqClass["RobertaPrefixForSequenceClassification"]
    RobertaModels --> RobertaTokenClass["RobertaPrefixForTokenClassification"]
    RobertaModels --> RobertaQA["RobertaPrefixForQuestionAnswering"]
    RobertaModels --> RobertaMultiChoice["RobertaPrefixForMultipleChoice"]
    
    SeqClass --- BertSeqClass & RobertaSeqClass
    TokenClass --- BertTokenClass & RobertaTokenClass
    QA --- BertQA & RobertaQA
    MultiChoice --- BertMultiChoice & RobertaMultiChoice
```

Sources: Based on the system architecture diagrams provided

## Training Data Flow

During training, P-tuning v2 follows this data flow pattern:

```mermaid
flowchart TD
    InputData["Task Dataset"] --> DataLoader["DataLoader"]
    DataLoader --> BatchData["Batch: input_ids, attention_mask, labels"]
    
    BatchData --> ModelForward["Model.forward()"]
    BatchSize["batch_size from input_ids"] --> GetPrompt["get_prompt(batch_size)"]
    GetPrompt --> PrefixEncoder["PrefixEncoder.forward()"]
    PrefixEncoder --> |"prefix_tuning.key_values"| ModelForward
    
    ModelForward --> ForwardOutput["Output: loss, logits"]
    ForwardOutput --> Backward["loss.backward()"]
    Backward --> OptimizerStep["optimizer.step()"]
    OptimizerStep --> |"Update Only"| PrefixEncoder
```

Sources: Based on the system architecture diagrams provided

Key implementation aspects:
1. The `get_prompt` method generates prompts for all layers in a single forward pass
2. Prompts are prepended to the key and value states in each transformer layer's attention mechanism
3. Backpropagation updates only the `PrefixEncoder` parameters

## Supported Tasks and Datasets

P-tuning v2 has been implemented and evaluated on:

| Model Architecture | Task Types | Datasets |
|--------------------|------------|----------|
| BERT-large | Sequence Classification, Token Classification | BoolQ, COPA, RTE, WiC, WSC, CoNLL04, OntoNotes 5.0, CoNLL12 |
| RoBERTa-large | Sequence Classification, Token Classification, Question Answering | BoolQ, COPA, RTE, WiC, WSC, CoNLL03, CoNLL04, OntoNotes 5.0, CoNLL12, CoNLL05 WSJ/Brown, SQuAD 1.1/2.0 |

Sources: [README.md:73-87]()

## PT-Retrieval Extension

The repository includes PT-Retrieval, a specialized extension that applies P-tuning v2 to neural text retrievers:

```mermaid
graph TD
    subgraph "PT-Retrieval System"
        DPRImplementation["DPR Implementation"]
        ColBERTImplementation["ColBERT Implementation"]
        
        PEFTMethods["Parameter-Efficient Tuning Methods"]
        PEFTMethods --> PTuningV2["P-tuning v2"]
        PEFTMethods --> BitFit["BitFit"]
        PEFTMethods --> Adapter["Adapter"]
        PEFTMethods --> LesterPT["Lester et al. & P-tuning"]
        
        PTuningV2 --> DPRImplementation & ColBERTImplementation
        BitFit & Adapter & LesterPT --> DPRImplementation & ColBERTImplementation
        
        Training["Training Module"] --> DPRImplementation & ColBERTImplementation
        DPRImplementation & ColBERTImplementation --> Evaluation["Evaluation Module"]
        Evaluation --> Calibration["Calibration Module"]
    end
```

Sources: Based on the system architecture diagrams provided

PT-Retrieval extends the core P-tuning v2 approach to neural text retrievers, supporting both Dense Passage Retrieval (DPR) and ColBERT architectures. For more details on this specialized implementation, see [PT-Retrieval System](#4).

## Key Configuration Parameters

The P-tuning v2 implementation is configured through several important parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `pre_seq_len` | Length of the continuous prompt sequence | 5-100 |
| `prefix_projection` | Whether to use MLP projection | True/False |
| `prefix_hidden_size` | Hidden size of the prefix projection | 512, 768 |
| `hidden_dropout_prob` | Dropout probability in prefix encoder | 0.0-0.2 |

Sources: [README.md:64-68]()

For detailed information on training, hyperparameter selection, and usage examples, see [Training and Usage](#5).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides instructions for setting up the environment, installing dependencies, and preparing datasets to use P-tuning v2. For information about the core concepts and theoretical background of P-tuning v2, see [Key Concepts](#1.2).

## System Requirements

P-tuning v2 has been tested with the following system configurations:

| Component | Original Environment | Reimplementation Environment |
|-----------|----------------------|------------------------------|
| Hardware  | NVIDIA DGX-A100 servers | Ubuntu servers with NVIDIA GeForce RTX 3090 (24G) GPUs |
| CUDA      | CUDA 11.1            | CUDA 11.0                    |
| Python    | Python 3.8.5         | Python 3.8.5                 |

The repository authors note that the best hyperparameters can be sensitive to your server environment and package versions. If you don't have the exact same environment as described, it's recommended to run hyperparameter search in your environment.

Sources: [README.md:24-34]()

## Installation Process

```mermaid
flowchart TD
    A["System Preparation"] --> B["Conda Environment Setup"]
    B --> C["PyTorch Installation"]
    C --> D["Dependencies Installation"]
    D --> E["Data Preparation"]
    E --> F["Verification"]
```

### Setting Up Conda Environment

P-tuning v2 is designed to work with Anaconda3. Follow these steps to create and activate a dedicated environment:

1. Create a new conda environment:
```bash
conda create -n pt2 python=3.8.5
conda activate pt2
```

2. Install PyTorch and related packages:
```bash
conda install -n pt2 pytorch==1.7.1 torchvision==0.8.2 torchaudio==0.7.2 cudatoolkit=11.0 -c pytorch
```

3. Install other required Python packages:
```bash
pip install -r requirements.txt
```

Sources: [README.md:36-54]()

## Component Architecture

```mermaid
graph TD
    subgraph "P-tuning v2 Environment"
        PyTorch["PyTorch 1.7.1"] --> TransformerModels["Transformer Models"]
        HuggingFace["Huggingface Transformers"] --> ModelImplementations["Model Implementations"]
        
        TransformerModels --> TaskAdaptation["Task Adaptation Modules"]
        ModelImplementations --> TaskAdaptation
        
        PyData["Python Data Science Stack"] --> DataProcessing["Data Processing"]
        DataProcessing --> TrainingLoop["Training Loop"]
        TaskAdaptation --> TrainingLoop
    end
    
    subgraph "External Resources"
        Datasets["Datasets"] --> DataProcessing
        GPUResources["GPU Resources"] --> TrainingLoop
    end
```

## Data Preparation

P-tuning v2 uses two types of datasets:

1. **SuperGLUE and SQuAD datasets**: These are automatically downloaded using the Huggingface Datasets API, which is integrated into the codebase. No manual downloads are required.

2. **Sequence tagging datasets** (NER, SRL): These need to be downloaded separately. A packaged version is available from Zenodo:
   - Download URL: [https://zenodo.org/record/6318701/files/P-tuning-v2_data.tar.gz](https://zenodo.org/record/6318701/files/P-tuning-v2_data.tar.gz)
   - Extract the archive to the project root directory

```mermaid
graph LR
    subgraph "Dataset Preparation"
        AutoDownload["Automatic Download<br>via Huggingface API"] --> GLUE["SuperGLUE<br>Datasets"]
        AutoDownload --> SQuAD["SQuAD<br>Datasets"]
        
        ManualDownload["Manual Download<br>from Zenodo"] --> Extract["Extract to<br>Project Root"]
        Extract --> NER["NER<br>Datasets"]
        Extract --> SRL["SRL<br>Datasets"]
    end
```

Sources: [README.md:56-62]()

## Verifying Installation

To verify your installation is working correctly, you can run one of the example training scripts provided in the repository:

```bash
bash run_script/run_rte_roberta.sh
```

This script trains a RoBERTa model on the RTE (Recognizing Textual Entailment) dataset using P-tuning v2. A successful run indicates that your environment is properly set up.

### Common Issues and Troubleshooting

If you encounter issues with the reported results, this may be due to environmental differences. Consider running hyperparameter search using the scripts provided in the [search_script](search_script) directory and collecting results with [search.py](search.py).

Sources: [README.md:63-69](), [README.md:89-90]()

## Environment Components and Code Dependencies

```mermaid
classDiagram
    class EnvironmentSetup {
        conda create
        conda activate
        pip install
    }
    
    class DataPreparation {
        HuggingfaceDatasets
        ZenodoDownload
    }
    
    class ModelComponents {
        PrefixEncoder
        TaskModels
    }
    
    class TrainingScripts {
        run_script/
        search_script/
    }
    
    EnvironmentSetup --> ModelComponents: enables
    DataPreparation --> TrainingScripts: feeds
    ModelComponents --> TrainingScripts: used by
```

The diagram above shows the relationship between the environment setup components and the actual code structures in the P-tuning v2 repository. The environment setup provides the foundation for the model components, while the data preparation feeds into the training scripts that use the model components.

Sources: [README.md:36-54](), [README.md:63-69]()

## Hardware Requirements for Different Models

Below is a table showing the hardware requirements for running different models with P-tuning v2:

| Model Size | GPU Memory Requirement | Recommended Hardware |
|------------|------------------------|----------------------|
| BERT-large | 16GB+ | NVIDIA RTX 2080 Ti or better |
| RoBERTa-large | 24GB+ | NVIDIA RTX 3090 or better |
| DeBERTa-large | 24GB+ | NVIDIA RTX 3090 or better |
| GLM-130B | 4 × RTX 3090 or 8 × RTX 2080 Ti | Multiple GPUs setup |

Note: The specific requirements may vary depending on batch size, sequence length, and other hyperparameters.

Sources: [README.md:12-15](), [README.md:24-31]()

This installation guide should help you set up the P-tuning v2 environment correctly. Once the installation is complete, you can proceed to training models as described in [Training and Usage](#5).

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/P-tuning-v2.png](figures/P-tuning-v2.png)

</details>



## Purpose and Scope

This page explains the fundamental concepts of P-tuning v2, a parameter-efficient prompt tuning strategy that achieves performance comparable to full fine-tuning while updating only a small fraction of parameters. We cover the core mechanisms of deep prompt tuning, how it differs from traditional fine-tuning and other prompt tuning approaches, and the key technical components that enable its effectiveness.

For installation instructions, see [Installation and Setup](#1.1). For detailed model architecture information, see [Model Architecture](#2).

## Deep Prompt Tuning

P-tuning v2's primary innovation is **deep prompt tuning**, which means applying continuous prompts to every layer of a pre-trained transformer model, rather than just the input layer.

```mermaid
graph TD
    subgraph "Traditional Prompt Tuning"
        Input1["Input"] --> PromptEmbedding1["Prompt Embeddings"]
        PromptEmbedding1 --> InputLayer1["Input Layer"]
        InputLayer1 --> Layer11["Layer 1"]
        Layer11 --> Layer21["Layer 2"]
        Layer21 --> LayerN1["Layer N"]
        LayerN1 --> Output1["Output"]
    end
    
    subgraph "P-tuning v2 (Deep Prompt Tuning)"
        Input2["Input"] --> InputLayer2["Input Layer"]
        PromptEmbedding2["Prompt Embeddings"] --> InputLayer2
        InputLayer2 --> Layer12["Layer 1"]
        PromptEmbedding2 --> Layer12
        Layer12 --> Layer22["Layer 2"]
        PromptEmbedding2 --> Layer22
        Layer22 --> LayerN2["Layer N"]
        PromptEmbedding2 --> LayerN2
        LayerN2 --> Output2["Output"]
    end
```

Deep prompt tuning significantly increases the capacity and expressiveness of continuous prompts, enabling them to effectively adapt pre-trained models to various downstream tasks without modifying the original model parameters.

Sources: [README.md:14-15]()

## Continuous Prompts vs. Discrete Prompts

Prompt tuning approaches fall into two main categories:

| **Discrete Prompts** | **Continuous Prompts (Used in P-tuning v2)** |
|----------------------|---------------------------------------------|
| Natural language text tokens | Learned vectorial representations |
| Limited by vocabulary and language constraints | Not constrained by vocabulary |
| Challenging to optimize | Directly optimizable through gradient descent |
| Interpretable by humans | Not necessarily human-interpretable |

P-tuning v2 uses continuous prompts (also called soft prompts), which are learned vector representations that are not constrained by natural language vocabulary, allowing for more flexible optimization.

## Parameter Efficiency

One of the key advantages of P-tuning v2 is its parameter efficiency compared to traditional fine-tuning:

```mermaid
graph LR
    subgraph "Traditional Fine-tuning"
        PreTrainedModel1["Pre-trained Model\n(e.g., BERT, RoBERTa)"] --> TunedParams1["All Parameters Tuned\n(100-340M parameters)"]
    end
    
    subgraph "P-tuning v2"
        PreTrainedModel2["Pre-trained Model\n(e.g., BERT, RoBERTa)"] --> FrozenParams["Frozen Parameters\n(100-340M parameters)"]
        PreTrainedModel2 --> TunedParams2["Tuned Prompt Parameters\n(Only 0.1-3% of total)"]
    end
```

By tuning only the continuous prompt parameters while keeping the pre-trained model frozen, P-tuning v2 achieves:

1. Significantly reduced memory requirements during training
2. Faster training and inference
3. Less risk of catastrophic forgetting
4. Better performance on low-resource tasks

Sources: [README.md:21-22]()

## Multi-layer Prompt Injection

P-tuning v2 injects prompt embeddings at each layer of the transformer architecture. This is implemented through the `PrefixEncoder` class which generates the continuous prompts:

```mermaid
classDiagram
    class PrefixEncoder {
        +embedding: nn.Embedding
        +trans: nn.Sequential
        +forward(prefix: Tensor) -> Tensor
    }
    
    class ModelWithPrefix {
        +model: PreTrainedModel
        +prefix_encoder: PrefixEncoder
        +get_prompt(batch_size: int) -> Tensor
        +forward(...) -> Output
    }
    
    ModelWithPrefix --> PrefixEncoder: uses
```

The `PrefixEncoder` transforms an initial embedding into prompt representations that are then prepended to the hidden states at each transformer layer. This multi-layer injection is key to P-tuning v2's effectiveness.

## The Prompting Process

The following diagram illustrates how P-tuning v2 processes inputs through a model:

```mermaid
flowchart TD
    subgraph "P-tuning v2 Forward Pass"
        Input["Input Tokens"] --> Embedding["Token Embeddings"]
        
        PrefixEncoder["PrefixEncoder"] --> |"get_prompt()"| PromptEmbeddings["Prompt Embeddings"]
        
        Embedding --> Layer1["Transformer Layer 1"]
        PromptEmbeddings --> |"Prepended to hidden states"| Layer1
        
        Layer1 --> Layer2["Transformer Layer 2"]
        PromptEmbeddings --> |"Prepended to hidden states"| Layer2
        
        Layer2 --> DotsDots["..."]
        
        DotsDots --> LayerN["Transformer Layer N"]
        PromptEmbeddings --> |"Prepended to hidden states"| LayerN
        
        LayerN --> TaskHead["Task-specific Head"]
        
        TaskHead --> Output["Output (e.g., classification logits)"]
    end
```

The process works as follows:
1. Input tokens are embedded as usual
2. The `PrefixEncoder` generates prompt embeddings 
3. These prompt embeddings are prepended to the hidden states at each transformer layer
4. Only the prompt parameters are updated during backpropagation

## Comparison with Other Tuning Methods

P-tuning v2 can be positioned among various parameter-efficient tuning methods:

| **Method** | **Tuned Parameters** | **Where Applied** | **Characteristics** |
|------------|----------------------|-------------------|---------------------|
| Full Fine-tuning | All model parameters | Entire model | High performance but resource-intensive |
| Adapter Tuning | Small adapter modules | Between transformer layers | Adds new parameters to model |
| P-tuning v1 | Prompt embeddings | Input layer only | Limited expressiveness |
| Prefix Tuning | Prefix parameters | Each layer | Similar to P-tuning v2 but different implementation |
| BitFit | Bias terms only | Throughout model | Limited parameter capacity |
| P-tuning v2 | Prompt embeddings | Each layer | Balance of performance and efficiency |

P-tuning v2 strikes a balance between the limited capacity of input-only prompt tuning (P-tuning v1) and the high resource requirements of full fine-tuning.

Sources: [README.md:10-12]()

## Advantages for Small/Medium Models

P-tuning v2 is particularly effective for small to medium-sized models (like BERT-base, BERT-large, and RoBERTa-large) and challenging tasks (like sequence tagging):

```mermaid
graph TD
    subgraph "Performance Gap to Fine-tuning"
        LargeModels["Large Models\n(Billions of parameters)"] --> SmallGap["Small gap between\nP-tuning v2 and fine-tuning"]
        SmallModels["Small/Medium Models\n(100-340M parameters)"] --> LargeGap["Large gap with traditional\nprompt tuning methods"]
        SmallModels --> ClosedGap["Gap closed with P-tuning v2"]
        
        EasyTasks["Easy Tasks\n(e.g., sentiment analysis)"] --> SmallGap2["Small gap between\ntuning methods"]
        HardTasks["Hard Tasks\n(e.g., NER, SRL)"] --> LargeGap2["Large gap with traditional\nprompt tuning methods"]
        HardTasks --> ClosedGap2["Gap closed with P-tuning v2"]
    end
```

For smaller models and more challenging tasks, P-tuning v2's deep prompt approach helps bridge the performance gap to full fine-tuning that other parameter-efficient methods cannot close.

Sources: [README.md:8-9](), [README.md:14-15]()

## Framework Integration

P-tuning v2 integrates with transformer models through specialized classes that wrap the original model implementations:

```mermaid
classDiagram
    class PreTrainedModel {
        +forward(...)
    }
    
    class BertModel {
        +forward(...)
    }
    
    class RobertaModel {
        +forward(...)
    }
    
    class DebertaModel {
        +forward(...)
    }
    
    class BertPrefixModel {
        +prefix_encoder: PrefixEncoder
        +get_prompt(batch_size)
        +forward(...)
    }
    
    class RobertaPrefixModel {
        +prefix_encoder: PrefixEncoder
        +get_prompt(batch_size)
        +forward(...)
    }
    
    class DebertaPrefixModel {
        +prefix_encoder: PrefixEncoder
        +get_prompt(batch_size)
        +forward(...)
    }
    
    PreTrainedModel <|-- BertModel
    PreTrainedModel <|-- RobertaModel
    PreTrainedModel <|-- DebertaModel
    
    BertModel <|-- BertPrefixModel
    RobertaModel <|-- RobertaPrefixModel
    DebertaModel <|-- DebertaPrefixModel
```

Each prefix model variant extends its respective pre-trained model base class, implementing methods for generating prompts (`get_prompt`) and handling the integration of these prompts into the model's forward pass.

## Key Parameters and Configuration

When implementing P-tuning v2, several important parameters need to be configured:

| **Parameter** | **Description** | **Typical Values** |
|---------------|-----------------|-------------------|
| `prefix_tokens` | Number of prompt tokens per layer | 10-100 |
| `pre_seq_len` | Length of the prompt sequence | 10-100 |
| `prefix_projection` | Whether to use MLP projection for prompts | True/False |
| `prefix_hidden_size` | Hidden size for prompt projection | 512-1024 |
| `hidden_dropout_prob` | Dropout probability for prompt encoder | 0.0-0.1 |

These parameters control the capacity and behavior of the continuous prompts, and optimal values may vary depending on the task and model architecture.

## Summary

P-tuning v2 represents an advancement in parameter-efficient tuning by:

1. Applying continuous prompts to every layer of pre-trained transformers
2. Keeping the original model parameters frozen
3. Updating only a small fraction of parameters (0.1-3%)
4. Achieving performance comparable to full fine-tuning, especially for small/medium-sized models and challenging tasks

This approach combines the efficiency benefits of prompt tuning with performance levels previously only achievable through full fine-tuning, making it particularly valuable for resource-constrained settings and complex NLP tasks.

Sources: [README.md:8-9](), [README.md:14-15]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/sequence_classification.py](model/sequence_classification.py)

</details>



This document provides a detailed overview of the P-tuning v2 model architecture, focusing on how continuous prompts are applied at each transformer layer to achieve parameter-efficient fine-tuning. For more detailed information about the specific implementations for different models (BERT, RoBERTa, DeBERTa), see [Model Implementations](#2.2). For an explanation of the core PrefixEncoder component, see [Prefix Encoder](#2.1).

## Core Architecture Concept

P-tuning v2 implements deep prompt tuning, where continuous prompts are applied to every layer of the pre-trained transformer, not just the input layer. This approach significantly increases the capacity of the prompts while keeping the number of trainable parameters small compared to full fine-tuning.

The key characteristics of the P-tuning v2 architecture are:

1. **Frozen pre-trained model parameters**: The original parameters of models like BERT, RoBERTa, or DeBERTa are kept frozen
2. **Trainable prefix/prompt tokens**: Only the parameters of the continuous prompts are updated during training
3. **Multi-layer prompting**: Prompts are injected at each transformer layer, not just at the input

```mermaid
graph TD
    subgraph "P-tuning v2 Model Architecture"
        Input["Input Tokens"] --> Embedding["Embedding Layer"]
        PrefixEncoder["PrefixEncoder Module"] --> |"Generated Prompts"| Layer1

        Embedding --> Layer1["Transformer Layer 1"]
        Layer1 --> Layer2["Transformer Layer 2"]
        PrefixEncoder --> |"Generated Prompts"| Layer2

        Layer2 --> LayerDots["..."]
        LayerDots --> LayerN["Transformer Layer N"]
        PrefixEncoder --> |"Generated Prompts"| LayerN

        LayerN --> TaskHead["Task-Specific Head"]
        TaskHead --> Output["Output"]
    end

    classDef frozen fill:#f9f9f9,stroke:#333,stroke-dasharray: 5 5
    classDef trainable fill:#f9f9f9,stroke:#333
    
    class Embedding,Layer1,Layer2,LayerDots,LayerN,TaskHead frozen
    class PrefixEncoder trainable
```

Sources: [model/sequence_classification.py:101-214](), [README.md:14-15]()

## Prefix Generation Process

The P-tuning v2 architecture relies on a prefix generation process that transforms a small set of trainable parameters into layer-specific prompts that can modify the behavior of each transformer layer.

```mermaid
flowchart LR
    subgraph "Prefix Generation Process"
        direction LR
        PT["Prefix Tokens"] --> PE["PrefixEncoder"]
        PE --> PEV["Encoded Vectors"]
        PEV --> RS["Reshape & Rearrange"]
        RS --> Split["Split for Layers"]
        Split --> KV["Key-Value Pairs"]
        KV --> Inject["Inject into Attention Layers"]
    end
```

Sources: [model/sequence_classification.py:130-143](), [model/sequence_classification.py:357-369](), [model/sequence_classification.py:587-600]()

## Model Components and Interaction

The P-tuning v2 architecture consists of these key components that interact during both training and inference:

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens)
    }
    
    class BertPrefixModel {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class RobertaPrefixModel {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class DebertaPrefixModel {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class TransformerLayer {
        +forward(hidden_states, attention_mask, past_key_values)
    }
    
    BertPrefixModel --> PrefixEncoder: uses
    RobertaPrefixModel --> PrefixEncoder: uses
    DebertaPrefixModel --> PrefixEncoder: uses
    
    BertPrefixModel --> TransformerLayer: injects prompts
    RobertaPrefixModel --> TransformerLayer: injects prompts
    DebertaPrefixModel --> TransformerLayer: injects prompts
```

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

## Detailed Data Flow

The following diagram illustrates how data flows through the P-tuning v2 model during a forward pass:

```mermaid
flowchart TD
    Input["Input IDs"] --> Model["P-tuned Model"]
    Mask["Attention Mask"] --> Model
    TokenType["Token Type IDs"] --> Model
    
    subgraph "Model Forward Pass"
        GetPrompt["get_prompt() Method"] --> |"past_key_values"| Layers
        CatMask["Concatenate Prefix Attention Mask"] --> Layers["Transformer Layers"]
        Layers --> Pooler["Pooler"]
        Pooler --> TaskHead["Task-Specific Head"]
    end
    
    PEncoder["PrefixEncoder"] --> GetPrompt
    Model --> Output["Output Logits"]
```

Sources: [model/sequence_classification.py:145-214](), [model/sequence_classification.py:371-440](), [model/sequence_classification.py:602-668]()

## Implementation Architecture

The P-tuning v2 implementation for sequence classification provides variants for multiple base models:

| Base Model | P-tuning v2 Implementation | Key Components |
|------------|----------------------------|----------------|
| BERT | `BertPrefixForSequenceClassification` | `PrefixEncoder`, BERT model, classifier |
| RoBERTa | `RobertaPrefixForSequenceClassification` | `PrefixEncoder`, RoBERTa model, classifier |
| DeBERTa | `DebertaPrefixForSequenceClassification` | `PrefixEncoder`, DeBERTa model, pooler, classifier |

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

## Core Methods

Each P-tuning v2 model implementation contains two critical methods:

1. **get_prompt**: Generates continuous prompts for each layer
```
get_prompt(batch_size):
  1. Create prefix tokens of length pre_seq_len
  2. Pass prefix tokens through PrefixEncoder
  3. Reshape output to match transformer layer dimensions
  4. Apply dropout for regularization
  5. Permute dimensions and split for key-value pairs
  6. Return processed prompts as past_key_values
```

2. **forward**: Processes input with injected prompts
```
forward(input_ids, attention_mask, ...):
  1. Generate prompts using get_prompt()
  2. Create prefix attention mask and concatenate with input attention mask
  3. Pass inputs and prompts to transformer model
  4. Process model output through task-specific head
  5. Calculate loss if labels are provided
  6. Return output with logits, loss, etc.
```

Sources: [model/sequence_classification.py:130-214](), [model/sequence_classification.py:357-440](), [model/sequence_classification.py:587-668]()

## Prompt Structure and Dimensions

The continuous prompts in P-tuning v2 have specific dimensions to match the transformer architecture:

```mermaid
graph TD
    subgraph "Prompt Dimensions"
        direction TB
        PT["Prompt Tensor"]
        PT --> |"Shape: [batch_size, pre_seq_len, n_layer*2, n_head, n_embd]"| Reshaped
        Reshaped --> |"After permute & split"| PKV["past_key_values Format"]
        PKV --> |"For each layer"| Layer["Layer-specific K-V pairs"]
    end
```

The dimensions are:
- `batch_size`: Number of examples in batch
- `pre_seq_len`: Length of the continuous prompt sequence
- `n_layer`: Number of transformer layers
- `n_head`: Number of attention heads
- `n_embd`: Embedding dimension per head

Sources: [model/sequence_classification.py:134-142](), [model/sequence_classification.py:360-368](), [model/sequence_classification.py:591-599]()

## Parameter Efficiency Analysis

P-tuning v2 achieves parameter efficiency by:

1. Freezing all parameters of the pre-trained model
2. Only training the PrefixEncoder and classifier parameters

For example, in a BERT-large model:
- Total BERT parameters (frozen): ~340M
- P-tuning v2 parameters (trainable): ~10M (~3% of total)

This significantly reduces the number of parameters that need to be updated during training while still achieving performance comparable to full fine-tuning.

Sources: [model/sequence_classification.py:110-128](), [model/sequence_classification.py:336-354](), [model/sequence_classification.py:567-585]()

## Integration with Transformer Layers

The continuous prompts are passed to the transformer layers as `past_key_values`, which are directly integrated into the attention mechanism of each layer. This allows the prompts to modify the behavior of the transformer while keeping the original parameters frozen.

```mermaid
graph TD
    subgraph "Transformer Layer with Prompt Integration"
        Input["Layer Input"] --> SelfAtt["Self-Attention"]
        PKV["Prompt Key-Values"] --> SelfAtt
        SelfAtt --> FF["Feed Forward"]
        FF --> Output["Layer Output"]
    end
```

Sources: [model/sequence_classification.py:165-176](), [model/sequence_classification.py:391-402](), [model/sequence_classification.py:622-632]()

This architecture enables P-tuning v2 to achieve efficient fine-tuning across a variety of NLP tasks while using only a small number of trainable parameters.

---

# Page: Prefix Encoder

# Prefix Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/prefix_encoder.py](model/prefix_encoder.py)
- [model/sequence_classification.py](model/sequence_classification.py)

</details>



The Prefix Encoder is a core component of the P-tuning v2 framework that converts trainable prefix tokens into continuous prompts for each layer of the pre-trained transformer model. These continuous prompts act as a form of task-specific knowledge that guides the frozen transformer model without requiring full parameter fine-tuning.

For information about how the Prefix Encoder fits into complete model implementations, see [Model Implementations](#2.2).

## Purpose and Role

The Prefix Encoder transforms discrete prefix tokens into hidden representations that are inserted as "prompts" at each layer of the transformer model. While the main pre-trained model remains frozen, only the prefix parameters are updated during training, making this approach significantly more parameter-efficient than full fine-tuning.

```mermaid
flowchart TD
    subgraph "P-tuning v2 Framework"
        PrefixEncoder["PrefixEncoder"]
        FrozenModel["Frozen Pre-trained Model"]
        TaskOutput["Task-specific Output"]
        
        PrefixEncoder -->|"Continuous Prompts\nfor each layer"| FrozenModel
        FrozenModel --> TaskOutput
        
        Train["Training Process"] -->|"Updates"| PrefixEncoder
        Train -.-x FrozenModel
    end
```

Sources: [model/prefix_encoder.py:1-32](), [model/sequence_classification.py:111-143]()

## Architecture

The Prefix Encoder is implemented as a PyTorch module that transforms prefix token IDs into continuous representations for each transformer layer.

```mermaid
classDiagram
    class PrefixEncoder {
        +embedding: Embedding
        +trans: Sequential (optional)
        +prefix_projection: bool
        +forward(prefix: Tensor): Tensor
    }
    
    class EmbeddingLayer {
        +forward(): Tensor
    }
    
    class TransformationNetwork {
        +Linear1: Linear
        +Tanh: Tanh
        +Linear2: Linear
        +forward(): Tensor
    }
    
    PrefixEncoder --> EmbeddingLayer: contains
    PrefixEncoder --> TransformationNetwork: contains if prefix_projection=True
```

Sources: [model/prefix_encoder.py:4-32]()

### Implementation Details

The Prefix Encoder has two implementation paths depending on the configuration:

1. **With Prefix Projection** (when `prefix_projection=True`):
   - First embeds prefix tokens into a hidden representation
   - Passes this representation through a two-layer MLP with a tanh activation
   - Projects to the final dimension needed for all layers

2. **Without Prefix Projection** (when `prefix_projection=False`):
   - Directly embeds prefix tokens to the required output dimension

```mermaid
flowchart TD
    Input["Prefix Tokens\n(batch_size, prefix_length)"]
    
    subgraph "PrefixEncoder"
        direction TB
        
        Embedding["Embedding Layer"]
        
        subgraph "Projection Path (if enabled)"
            Linear1["Linear Layer\n(hidden_size → prefix_hidden_size)"]
            Tanh["Tanh Activation"]
            Linear2["Linear Layer\n(prefix_hidden_size → num_layers*2*hidden_size)"]
        end
        
        DirectPath["Direct Embedding\n(if projection disabled)"]
    end
    
    Output["Continuous Prompts\n(batch_size, prefix_length, 2*num_layers*hidden_size)"]
    
    Input --> Embedding
    
    Embedding --> Linear1
    Linear1 --> Tanh
    Tanh --> Linear2
    Linear2 --> Output
    
    Embedding --> DirectPath
    DirectPath --> Output
```

Sources: [model/prefix_encoder.py:12-31]()

## Integration with Transformer Models

The Prefix Encoder is utilized by the model-specific prefix classes (like `BertPrefixForSequenceClassification`) to generate continuous prompts that are inserted into each transformer layer.

```mermaid
sequenceDiagram
    participant App as Application
    participant Model as PrefixModel
    participant PE as PrefixEncoder
    participant TM as TransformerModel
    
    App->>Model: forward(input_ids, attention_mask, ...)
    Model->>Model: Calculate batch_size
    Model->>PE: get_prompt(batch_size)
    PE->>PE: Embed and transform prefix tokens
    PE-->>Model: Return continuous prompts
    Model->>Model: Reshape prompts for transformer layers
    Model->>Model: Extend attention_mask for prefix tokens
    Model->>TM: forward with prompts as past_key_values
    TM-->>Model: Return model outputs
    Model-->>App: Return task outputs
```

Sources: [model/sequence_classification.py:130-143](), [model/sequence_classification.py:357-369](), [model/sequence_classification.py:587-600]()

## Input and Output Formats

- **Input**: Prefix token indices of shape `(batch_size, prefix_length)`
- **Output**: Continuous prompt representations of shape `(batch_size, prefix_length, 2*num_layers*hidden_size)`

The output dimension is structured to provide key and value representations for each attention head in each layer of the transformer model.

## Code Structure and Usage

In the P-tuning v2 implementation, the Prefix Encoder is used as follows:

1. **Initialization** in the model constructor:
   ```python
   self.prefix_encoder = PrefixEncoder(config)
   ```

2. **Generating prompts** via the `get_prompt` method:
   ```python
   def get_prompt(self, batch_size):
       prefix_tokens = self.prefix_tokens.unsqueeze(0).expand(batch_size, -1).to(device)
       past_key_values = self.prefix_encoder(prefix_tokens)
       # Reshape and format...
       return past_key_values
   ```

3. **Integration in forward pass**:
   ```python
   past_key_values = self.get_prompt(batch_size)
   prefix_attention_mask = torch.ones(batch_size, self.pre_seq_len).to(device)
   attention_mask = torch.cat((prefix_attention_mask, attention_mask), dim=1)
   
   outputs = self.transformer_model(
       input_ids,
       attention_mask=attention_mask,
       past_key_values=past_key_values,
       ...
   )
   ```

Sources: [model/sequence_classification.py:118-175](), [model/sequence_classification.py:345-402](), [model/sequence_classification.py:575-632]()

## Configuration Parameters

The Prefix Encoder relies on several configuration parameters:

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `pre_seq_len` | Length of prefix sequence | Determines number of trainable prefix tokens |
| `prefix_projection` | Whether to use projection MLP | Controls architecture of prefix encoding |
| `prefix_hidden_size` | Hidden size for projection MLP | Used only when `prefix_projection=True` |
| `num_hidden_layers` | Number of transformer layers | Affects output dimension |
| `hidden_size` | Model hidden dimension | Used for embedding and output dimensions |

Sources: [model/prefix_encoder.py:12-24](), [model/sequence_classification.py:113-116]()

## Performance Characteristics

The Prefix Encoder contributes significantly to the parameter efficiency of P-tuning v2:

- Only the parameters of the Prefix Encoder are updated during training
- The main pre-trained model weights remain frozen
- Models typically print the number of trainable parameters (example: ~9.8M for prefix parameters vs. hundreds of millions for full model)

Sources: [model/sequence_classification.py:121-128](), [model/sequence_classification.py:347-354](), [model/sequence_classification.py:578-585]()

## Relationship to P-tuning v2 Framework

The Prefix Encoder enables the core functionality of P-tuning v2 by providing a mechanism to insert continuous prompts at each layer of the transformer model, rather than only at the input level as in previous prompt tuning methods.

```mermaid
flowchart TD
    subgraph "Traditional Fine-tuning"
        direction LR
        TInput["Input"] --> TModel["Update All Parameters"] --> TOutput["Output"]
    end
    
    subgraph "P-tuning v2"
        direction LR
        PInput["Input"] --> PrefixEncoder["PrefixEncoder\n(Trainable)"]
        PInput --> FModel["Frozen Model\nParameters"]
        PrefixEncoder -->|"Layer-specific\nPrompts"| FModel
        FModel --> POutput["Output"]
    end
```

Sources: [model/sequence_classification.py:110-143](), [model/prefix_encoder.py:4-32]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/deberta.py](model/deberta.py)
- [model/debertaV2.py](model/debertaV2.py)
- [model/sequence_classification.py](model/sequence_classification.py)

</details>



This page documents the different model implementations in P-tuning v2, specifically how the continuous prompt tuning approach is applied to various pre-trained language models including BERT, RoBERTa, and DeBERTa. For information about the core Prefix Encoder component, see [Prefix Encoder](#2.1).

## Overview of Model Implementations

P-tuning v2 extends different pre-trained transformer models with the ability to add continuous prompts to each transformer layer. The implementation follows a modular design pattern where each model type (BERT, RoBERTa, DeBERTa) has a corresponding P-tuning v2 implementation that inherits from the base model class.

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens): past_key_values
    }
    
    class BertPreTrainedModel {
        +base Hugging Face model
    }
    
    class RobertaPreTrainedModel {
        +base Hugging Face model
    }
    
    class DebertaPreTrainedModel {
        +base Hugging Face model
    }
    
    class BertPrefixForSequenceClassification {
        +bert: BertModel
        +prefix_encoder: PrefixEncoder
        +get_prompt(batch_size)
        +forward()
    }
    
    class RobertaPrefixForSequenceClassification {
        +roberta: RobertaModel
        +prefix_encoder: PrefixEncoder
        +get_prompt(batch_size)
        +forward()
    }
    
    class DebertaPrefixForSequenceClassification {
        +deberta: DebertaModel
        +prefix_encoder: PrefixEncoder
        +get_prompt(batch_size)
        +forward()
    }
    
    BertPreTrainedModel <|-- BertPrefixForSequenceClassification
    RobertaPreTrainedModel <|-- RobertaPrefixForSequenceClassification
    DebertaPreTrainedModel <|-- DebertaPrefixForSequenceClassification
    
    BertPrefixForSequenceClassification --> PrefixEncoder : uses
    RobertaPrefixForSequenceClassification --> PrefixEncoder : uses
    DebertaPrefixForSequenceClassification --> PrefixEncoder : uses
```

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

## Common Architecture Pattern

All P-tuning v2 model implementations share a common architecture pattern, regardless of the underlying model type:

```mermaid
flowchart TD
    A["Model Initialization"] --> B["Freeze Base Model Parameters"]
    B --> C["Initialize PrefixEncoder"]
    C --> D["Define get_prompt() Method"]
    D --> E["Modify Forward Pass"]
    
    subgraph "get_prompt() Method"
        F["Expand prefix_tokens"] --> G["Generate past_key_values"]
        G --> H["Reshape for attention layers"]
        H --> I["Apply dropout"]
        I --> J["Split and permute for key/value pairs"]
    end
    
    subgraph "Forward Pass Modifications"
        K["Generate prompts"] --> L["Extend attention mask"]
        L --> M["Pass prompts to base model"]
        M --> N["Process outputs as normal"]
    end
```

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

The key features of this common pattern include:

1. **Parameter Freezing**: All base model parameters are frozen to prevent updates during training
2. **Prefix Tokens**: A learnable set of prefix tokens is used as input to the PrefixEncoder
3. **Prompt Generation**: The `get_prompt()` method generates continuous prompts for each layer
4. **Forward Pass Modification**: The forward pass is modified to inject these prompts into each attention layer

## Model-Specific Implementations

### BERT with P-tuning v2

The `BertPrefixForSequenceClassification` class implements P-tuning v2 for the BERT architecture:

```mermaid
flowchart TD
    A["Input"] --> B["BertPrefixForSequenceClassification"]
    
    subgraph "BertPrefixForSequenceClassification"
        C["Frozen BERT Model"] 
        D["PrefixEncoder"]
        E["Classifier Head"]
        
        D -- "Generates prompts" --> C
        C -- "Hidden States" --> E
    end
    
    B --> F["Output"]
    
    subgraph "Internal Process"
        G["prefix_tokens"] --> D
        D --> H["past_key_values"]
        H --> I["Reshaped for layers"]
        I --> J["Injected to each layer"]
    end
```

Sources: [model/sequence_classification.py:101-214]()

Key implementation details:
- Inherits from `BertPreTrainedModel`
- Freezes all BERT parameters using `param.requires_grad = False`
- Configures a `pre_seq_len` parameter that determines the number of prompt tokens
- Uses a `PrefixEncoder` to transform prefix tokens into continuous prompts
- Modifies the attention mask to accommodate the additional prompt tokens
- Passes the generated prompts as `past_key_values` to the BERT model

### RoBERTa with P-tuning v2

The `RobertaPrefixForSequenceClassification` implementation follows the same pattern as the BERT implementation:

```mermaid
flowchart TD
    A["Input"] --> B["RobertaPrefixForSequenceClassification"]
    
    subgraph "RobertaPrefixForSequenceClassification"
        C["Frozen RoBERTa Model"] 
        D["PrefixEncoder"]
        E["Classifier Head"]
        
        D -- "Generates prompts" --> C
        C -- "Hidden States" --> E
    end
    
    B --> F["Output"]
```

Sources: [model/sequence_classification.py:326-440]()

Key differences from BERT implementation:
- Inherits from `RobertaPreTrainedModel` instead of `BertPreTrainedModel`
- Uses RoBERTa's tokenization and embedding approach, which differs slightly from BERT
- Otherwise maintains the same core P-tuning v2 architecture

### DeBERTa with P-tuning v2

The `DebertaPrefixForSequenceClassification` class adapts P-tuning v2 for the DeBERTa architecture:

```mermaid
flowchart TD
    A["Input"] --> B["DebertaPrefixForSequenceClassification"]
    
    subgraph "DebertaPrefixForSequenceClassification"
        C["Frozen DeBERTa Model"] 
        D["PrefixEncoder"]
        E["Context Pooler"]
        F["Classifier"]
        
        D -- "Generates prompts" --> C
        C -- "Encoder layer" --> E
        E -- "Pooled output" --> F
    end
    
    B --> G["Output"]
```

Sources: [model/sequence_classification.py:555-668]()

Key differences from other implementations:
- Inherits from `DebertaPreTrainedModel`
- Uses DeBERTa's `ContextPooler` for generating the pooled representation
- Uses DeBERTa's stable dropout implementation instead of standard dropout
- Handles DeBERTa's disentangled attention mechanism with the same prompting approach

## Prefix vs. Prompt Variants

The repository implements two distinct variants of prompt tuning:

```mermaid
flowchart LR
    subgraph "Prefix-tuning (P-tuning v2)"
        A["Add continuous prompts to each transformer layer"]
        B["Modify every self-attention layer"]
        C["More parameters but better performance"]
    end
    
    subgraph "Prompt-tuning (simpler variant)"
        D["Add prompts only to input embeddings"]
        E["Does not modify intermediate layers"]
        F["Fewer parameters but less effective"]
    end
```

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:217-322](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:444-551]()

1. **Prefix-tuning (P-tuning v2)**:
   - Implemented in `*PrefixForSequenceClassification` classes
   - Adds continuous prompts to every layer of the transformer
   - Uses `PrefixEncoder` to generate key-value pairs for each attention layer
   - More powerful but uses more parameters

2. **Prompt-tuning (simpler variant)**:
   - Implemented in `*PromptForSequenceClassification` classes (for BERT and RoBERTa)
   - Only prepends prompts to the input embeddings
   - Uses a simple embedding layer instead of the more complex `PrefixEncoder`
   - Uses fewer parameters but typically less effective

## Parameter Efficiency

A key aspect of P-tuning v2 is its parameter efficiency. The implementations track and report the number of trainable parameters:

```mermaid
flowchart TD
    A["Total Parameters"] --> B["Base Model Parameters (Frozen)"]
    A --> C["Prompt Parameters (Trainable)"]
    
    C --> D["PrefixEncoder Parameters"]
    C --> E["Task-specific Head Parameters"]
    
    F["Parameter Count Calculation"] --> G["Count base model parameters"]
    G --> H["Count total parameters"]
    H --> I["Calculate trainable parameter count"]
    I --> J["Print total trainable parameters"]
```

Sources: [model/sequence_classification.py:121-128](), [model/sequence_classification.py:347-354](), [model/sequence_classification.py:578-585]()

Each model implementation prints the number of trainable parameters during initialization, showing the significant reduction compared to full fine-tuning. For example:

```
total param is {parameter_count}
```

Where `parameter_count` represents the number of trainable parameters, which is significantly lower than the full model size.

## Integration with Task Adaptations

The model implementations are designed to be integrated with various task adaptations:

```mermaid
flowchart TD
    A["P-tuning v2 Model Implementations"] --> B["Sequence Classification"]
    A --> C["Token Classification"]
    A --> D["Question Answering"]
    A --> E["Multiple Choice"]
    
    subgraph "Sequence Classification"
        B1["BertPrefixForSequenceClassification"]
        B2["RobertaPrefixForSequenceClassification"]
        B3["DebertaPrefixForSequenceClassification"]
    end
    
    subgraph "Token Classification Implementation"
        C1["Uses same base architecture"]
        C2["Different output head"]
    end
```

Sources: [model/sequence_classification.py:101-668]()

While this page focuses on sequence classification implementations, the same pattern is applied to other tasks such as token classification, question answering, and multiple choice tasks. The core P-tuning v2 mechanism remains consistent across these task adaptations, with differences primarily in the task-specific output heads.

## Conclusion

The P-tuning v2 model implementations provide a flexible and parameter-efficient way to adapt pre-trained language models to specific tasks. By freezing the base model parameters and only training a small number of continuous prompt parameters, these implementations achieve competitive performance while requiring significantly fewer trainable parameters than traditional fine-tuning approaches.

---

# Page: Task Adaptations

# Task Adaptations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/sequence_classification.py](model/sequence_classification.py)

</details>



This page provides a technical overview of how P-tuning v2 is adapted for various natural language processing (NLP) tasks. It focuses on the architecture designs that enable continuous prompts to be effectively applied across different task types. For information about the core P-tuning v2 model architecture, see [Model Architecture](#2).

## Task Adaptation Overview

P-tuning v2 can be applied to a variety of NLP tasks by adapting pre-trained language models (PLMs) with task-specific prompt-based architectures. The key principle behind all task adaptations is maintaining the pre-trained model parameters frozen while only updating a small set of continuous prompt parameters.

```mermaid
flowchart LR
    subgraph "P-tuning v2 Task Adaptation Framework"
        direction TB
        Input["Input Data"] --> TaskProcessor["Task-Specific Processor"]
        TaskProcessor --> PLM["Frozen Pre-trained Model\n(BERT/RoBERTa/DeBERTa)"]
        PLM --> TaskHead["Task-Specific Head"]
        PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| PLM
        TaskHead --> Output["Task Output"]
    end
```

Sources: [model/sequence_classification.py:101-214](), [README.md:14-15]()

### Common Architecture Components

All task adaptations in P-tuning v2 share these fundamental components:

1. **PrefixEncoder**: Generates continuous prompt embeddings that are inserted into each layer of the transformer model
2. **Frozen Pre-trained Model**: The backbone model (BERT, RoBERTa, or DeBERTa) whose parameters remain fixed
3. **Task-specific Output Head**: Transforms the model's output representation for the specific task objective

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens)
    }
    
    class TaskSpecificModel {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class PreTrainedModel {
        +forward(input_ids, attention_mask, past_key_values, ...)
    }
    
    TaskSpecificModel --> PrefixEncoder: uses
    TaskSpecificModel --|> PreTrainedModel: extends
    
    note for TaskSpecificModel "Different for each task type\n(SeqClass, TokenClass, QA, etc.)"
```

Sources: [model/sequence_classification.py:101-143]()

## Task-specific Model Variants

P-tuning v2 defines specific model classes for each task type and pre-trained model combination. The implementation follows a consistent pattern where each task-specific model:

1. Extends the base pre-trained model class
2. Freezes the pre-trained model parameters
3. Integrates a PrefixEncoder for generating continuous prompts
4. Incorporates a task-specific classification/prediction head

```mermaid
graph TD
    subgraph "Backbone Models"
        BERT["BERT"]
        RoBERTa["RoBERTa"]
        DeBERTa["DeBERTa"]
    end
    
    subgraph "Task-Specific Models"
        SeqClass["Sequence Classification"]
        TokenClass["Token Classification"]
        QA["Question Answering"]
        MultiChoice["Multiple Choice"]
    end
    
    BERT --> BertSeq["BertPrefixForSequenceClassification"]
    BERT --> BertToken["BertPrefixForTokenClassification"]
    BERT --> BertQA["BertPrefixForQuestionAnswering"]
    BERT --> BertMC["BertPrefixForMultipleChoice"]
    
    RoBERTa --> RobertaSeq["RobertaPrefixForSequenceClassification"]
    RoBERTa --> RobertaToken["RobertaPrefixForTokenClassification"]
    RoBERTa --> RobertaQA["RobertaPrefixForQuestionAnswering"]
    RoBERTa --> RobertaMC["RobertaPrefixForMultipleChoice"]
    
    DeBERTa --> DebertaSeq["DebertaPrefixForSequenceClassification"]
    DeBERTa --> DebertaToken["DebertaPrefixForTokenClassification"]
    DeBERTa --> DebertaQA["DebertaPrefixForQuestionAnswering"]
    DeBERTa --> DebertaMC["DebertaPrefixForMultipleChoice"]
    
    BertSeq --> SeqClass
    RobertaSeq --> SeqClass
    DebertaSeq --> SeqClass
    
    BertToken --> TokenClass
    RobertaToken --> TokenClass
    DebertaToken --> TokenClass
    
    BertQA --> QA
    RobertaQA --> QA
    DebertaQA --> QA
    
    BertMC --> MultiChoice
    RobertaMC --> MultiChoice
    DebertaMC --> MultiChoice
```

Sources: [model/sequence_classification.py:16-669]()

## Sequence Classification

Sequence classification adapts P-tuning v2 for tasks where the entire input sequence is classified into one of several categories (e.g., sentiment analysis, natural language inference).

### Architecture

```mermaid
flowchart TD
    Input["Input Sequence"] --> Embedding["Embedding Layer"]
    PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| TransformerLayers
    Embedding --> TransformerLayers["Transformer Layers"]
    TransformerLayers --> Pooler["Pooler"]
    Pooler --> Classifier["Classification Head"]
    Classifier --> Output["Classification Output"]
```

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

### Implementation Details

The sequence classification implementation:

1. Takes an input sequence and generates its embeddings
2. Creates continuous prompts using the PrefixEncoder
3. Extends the attention mask to include the prompts
4. Processes the combined input through the transformer layers
5. Pools the output sequence (typically taking the first token representation)
6. Applies a classifier to produce the final classification

The key methods include:

- `get_prompt(batch_size)`: Generates the continuous prompts for each layer
- `forward(...)`: Processes the input with the prompts and returns classification results

Different loss functions are used based on the task type:
- Cross-Entropy Loss for single-label classification
- BCE with Logits Loss for multi-label classification
- MSE Loss for regression tasks

Table of Sequence Classification Model Implementations:

| Model Type | Class Name | Key Features |
|------------|------------|--------------|
| BERT | BertPrefixForSequenceClassification | Uses BERT's pooled output with prompts |
| RoBERTa | RobertaPrefixForSequenceClassification | Adapts RoBERTa with deep prompts |  
| DeBERTa | DebertaPrefixForSequenceClassification | Uses ContextPooler for output representation |

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

## Token Classification

Token classification adapts P-tuning v2 for tasks where predictions are made for each token in the input sequence (e.g., named entity recognition, part-of-speech tagging).

### Architecture

```mermaid
flowchart TD
    Input["Input Sequence"] --> Embedding["Embedding Layer"]
    PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| TransformerLayers
    Embedding --> TransformerLayers["Transformer Layers"]
    TransformerLayers --> SequenceOutput["Sequence Output"]
    SequenceOutput --> TokenClassifier["Token Classification Head"]
    TokenClassifier --> Output["Per-token Predictions"]
```

Sources: Not directly shown in provided code, but follows similar pattern to sequence classification

## Question Answering

Question answering adapts P-tuning v2 for tasks where the model must extract an answer span from a context passage, given a question.

### Architecture

```mermaid
flowchart TD
    Question["Question"] --> InputProcessing["Input Processing"]
    Context["Context"] --> InputProcessing
    InputProcessing --> Embedding["Embedding Layer"]
    PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| TransformerLayers
    Embedding --> TransformerLayers["Transformer Layers"]
    TransformerLayers --> SequenceOutput["Sequence Output"]
    SequenceOutput --> SpanPredictor["Span Prediction Head"]
    SpanPredictor --> StartLogits["Start Position Logits"]
    SpanPredictor --> EndLogits["End Position Logits"]
```

Sources: Not directly shown in provided code, but inferred from model organization

## Multiple Choice

Multiple choice adapts P-tuning v2 for tasks where the model must select the correct option from a set of choices, given a context or question.

### Architecture

```mermaid
flowchart TD
    Question["Question"] --> InputProcessing["Input Processing"]
    Choices["Choices"] --> InputProcessing
    InputProcessing --> Embedding["Embedding Layer"]
    PrefixEncoder["PrefixEncoder"] --> |"Continuous Prompts"| TransformerLayers
    Embedding --> TransformerLayers["Transformer Layers"]
    TransformerLayers --> SequenceOutput["Sequence Output"]
    SequenceOutput --> Pooler["Pooler"]
    Pooler --> Scorer["Choice Scorer"]
    Scorer --> Output["Choice Probabilities"]
```

Sources: Not directly shown in provided code, but inferred from model organization

## Data Flow in Task Adaptations

The following diagram shows the data flow through a typical P-tuning v2 task adaptation:

```mermaid
flowchart LR
    subgraph "Input Processing"
        InputData["Task Input Data"] --> Tokenizer["Tokenizer"]
        Tokenizer --> InputIds["input_ids"]
        Tokenizer --> AttentionMask["attention_mask"]
        Tokenizer --> TokenTypeIds["token_type_ids"]
    end
    
    subgraph "Model Processing"
        BatchSize["batch_size"] --> GetPrompt["get_prompt()"]
        GetPrompt --> PastKeyValues["past_key_values"]
        
        InputIds --> ModelForward["model.forward()"]
        AttentionMask --> ModelForward
        TokenTypeIds --> ModelForward
        PastKeyValues --> ModelForward
        
        ModelForward --> ModelOutput["model_output"]
    end
    
    subgraph "Task-Specific Processing"
        ModelOutput --> TaskHead["Task-specific Head"]
        TaskHead --> TaskOutput["Task Output"]
        
        TaskOutput --> LossCalculation["Loss Calculation"]
        Labels["labels"] --> LossCalculation
        LossCalculation --> Loss["loss"]
    end
```

Sources: [model/sequence_classification.py:145-214](), [model/sequence_classification.py:371-440](), [model/sequence_classification.py:602-668]()

## Parameter Efficiency

One of the key advantages of P-tuning v2 task adaptations is their parameter efficiency. The following table shows a comparison of trainable parameters across different task adaptations:

| Task Type | Model Base | Total Parameters | Trainable Parameters | % Trainable |
|-----------|------------|------------------|----------------------|-------------|
| Sequence Classification | BERT-large | ~340M | ~9.9M | ~2.9% |
| Sequence Classification | RoBERTa-large | ~355M | ~9.9M | ~2.8% |
| Sequence Classification | DeBERTa-large | ~350M | ~9.9M | ~2.8% |
| Token Classification | BERT-large | ~340M | ~9.9M | ~2.9% |
| Question Answering | RoBERTa-large | ~355M | ~9.9M | ~2.8% |

Sources: [model/sequence_classification.py:121-128](), [model/sequence_classification.py:347-354](), [model/sequence_classification.py:578-585]()

## Relation to Other Components

Task adaptations in P-tuning v2 are closely related to other components in the framework:

```mermaid
graph TD
    PrefixEncoder["PrefixEncoder"] --> TaskAdapter["Task Adaptations"]
    ModelImplementations["Model Implementations"] --> TaskAdapter
    TaskAdapter --> TrainingScripts["Training & Evaluation Scripts"]
    TaskAdapter --> PTRetrieval["PT-Retrieval System"]
    
    subgraph "Model Implementations"
        BERT["BERT Models"]
        RoBERTa["RoBERTa Models"]
        DeBERTa["DeBERTa Models"]
    end
    
    subgraph "Task Adaptations"
        SeqClass["Sequence Classification"]
        TokenClass["Token Classification"]
        QA["Question Answering"]
        MultiChoice["Multiple Choice"]
    end
```

Sources: [README.md:14-15]()

For further details on specific task implementations, refer to the dedicated pages:
- [Sequence Classification](#3.1)
- [Token Classification](#3.2)
- [Question Answering](#3.3)
- [Multiple Choice](#3.4)

---

# Page: Sequence Classification

# Sequence Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/sequence_classification.py](model/sequence_classification.py)

</details>



## Purpose and Scope

This document describes the implementation of sequence classification tasks in the P-tuning v2 framework. Sequence classification is a natural language processing task that assigns a label to an entire input sequence, such as sentiment analysis, topic classification, or natural language inference. This document focuses on how P-tuning v2 applies continuous prompts to different transformer models for sequence classification tasks, while freezing the original model parameters for parameter-efficient fine-tuning.

For information about token-level classification tasks, see [Token Classification](#3.2).

## Overview of Sequence Classification in P-tuning v2

P-tuning v2 implements sequence classification by adding continuous prompts to each layer of pre-trained transformer models while keeping the original model parameters frozen. This approach significantly reduces the number of trainable parameters compared to full fine-tuning, while maintaining competitive performance.

```mermaid
graph TD
    Input["Input Sequence"] --> Embeddings["Embedding Layer"]
    Embeddings --> TransformerLayers["Transformer Layers"]
    
    PrefixEncoder["PrefixEncoder"] -->"Continuous Prompts" --> TransformerLayers
    
    TransformerLayers --> Pooling["Pooled Output"]
    Pooling --> ClassificationHead["Classification Head"]
    ClassificationHead --> Output["Classification Output"]
```

Sources: [model/sequence_classification.py:101-214]()

## Model Implementations

The P-tuning v2 framework provides sequence classification implementations for multiple pre-trained transformer models. Each implementation follows a similar pattern but is adapted for the specific transformer architecture.

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens)
    }
    
    class BertPrefixForSequenceClassification {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class RobertaPrefixForSequenceClassification {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class DebertaPrefixForSequenceClassification {
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    BertPrefixForSequenceClassification --> PrefixEncoder : uses
    RobertaPrefixForSequenceClassification --> PrefixEncoder : uses
    DebertaPrefixForSequenceClassification --> PrefixEncoder : uses
```

Sources: [model/sequence_classification.py:101-668]()

### Core Model Classes

The sequence classification implementation includes the following core model classes:

| Model Class | Base Model | Description |
|-------------|------------|-------------|
| `BertPrefixForSequenceClassification` | BERT | Implements P-tuning v2 for BERT models |
| `RobertaPrefixForSequenceClassification` | RoBERTa | Implements P-tuning v2 for RoBERTa models |
| `DebertaPrefixForSequenceClassification` | DeBERTa | Implements P-tuning v2 for DeBERTa models |

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:326-440](), [model/sequence_classification.py:555-668]()

## Prompt Generation and Usage

Each model class contains a `get_prompt` method that generates continuous prompts for each layer of the transformer model. These prompts are then used in the forward pass.

```mermaid
flowchart TD
    subgraph "Prompt Generation"
        PT["prefix_tokens"] --> PE["PrefixEncoder"]
        PE --> PKV["past_key_values"]
        PKV --> Reshape["Reshape for layers"]
        Reshape --> Split["Split for key/value"]
    end
    
    subgraph "Forward Pass"
        Input["input_ids"] --> Cat["Concatenate with prompt"]
        Mask["attention_mask"] --> AMCat["Concatenate with prompt mask"]
        Split --> TL["Transformer Layers"]
        Cat --> TL
        AMCat --> TL
        TL --> PO["Pooled Output"]
        PO --> CL["Classifier"]
        CL --> Output["Classification Output"]
    end
```

Sources: [model/sequence_classification.py:130-143](), [model/sequence_classification.py:145-176]()

### Prompt Encoding Process

1. Initialize `prefix_tokens` with sequence indices from 0 to `pre_seq_len-1`
2. Pass tokens through the `PrefixEncoder` to generate prompt embeddings
3. Reshape the embeddings to match the transformer layer format (batch_size, pre_seq_len, n_layer * 2, n_head, n_embd)
4. Apply dropout for regularization
5. Permute and split for integration with transformer layers

Sources: [model/sequence_classification.py:130-143](), [model/sequence_classification.py:357-369](), [model/sequence_classification.py:587-600]()

## Forward Pass

The forward pass in P-tuning v2 sequence classification models follows these steps:

```mermaid
sequenceDiagram
    participant Input as "Input Data"
    participant Model as "SequenceClassificationModel"
    participant Encoder as "PrefixEncoder"
    participant Transformer as "Transformer Model"
    participant Classifier as "Classification Head"
    
    Input->>Model: input_ids, attention_mask, etc.
    activate Model
    Model->>Encoder: get_prompt(batch_size)
    activate Encoder
    Encoder-->>Model: past_key_values
    deactivate Encoder
    
    Model->>Model: Extend attention_mask with prefix mask
    Model->>Transformer: Process with past_key_values
    activate Transformer
    Transformer-->>Model: encoder_outputs
    deactivate Transformer
    
    Model->>Classifier: Process pooled output
    activate Classifier
    Classifier-->>Model: logits
    deactivate Classifier
    
    alt labels provided
        Model->>Model: Calculate loss
    end
    
    Model-->>Input: SequenceClassifierOutput
    deactivate Model
```

Sources: [model/sequence_classification.py:145-214]()

### Key Steps in Forward Pass:

1. Generate prompts using `get_prompt` method
2. Create an attention mask for the prompts and concatenate with the input's attention mask
3. Process input through the transformer model with prompts as `past_key_values`
4. Extract pooled output from the transformer
5. Apply dropout and classification layer to get logits
6. Calculate loss if labels are provided
7. Return `SequenceClassifierOutput` with loss, logits, hidden states, and attentions

Sources: [model/sequence_classification.py:145-214](), [model/sequence_classification.py:371-440](), [model/sequence_classification.py:602-668]()

## Parameter Efficiency

A key feature of P-tuning v2 is its parameter efficiency. The implementation freezes all parameters of the original transformer model and only trains the prefix encoder and classifier parameters:

```mermaid
graph TD
    subgraph "P-tuning v2 Parameters"
        FrozenParams["Frozen Parameters (Original Model)"]
        TrainableParams["Trainable Parameters (Prefix Encoder + Classifier)"]
    end
    
    Total["Total Parameters"] --> FrozenParams
    Total --> TrainableParams
    
    TrainableParams --> PE["PrefixEncoder Parameters"]
    TrainableParams --> CL["Classifier Parameters"]
```

Sources: [model/sequence_classification.py:110-111](), [model/sequence_classification.py:121-128](), [model/sequence_classification.py:336-337](), [model/sequence_classification.py:347-354](), [model/sequence_classification.py:567-568](), [model/sequence_classification.py:578-585]()

The code includes parameter counting functionality that calculates and prints the number of trainable parameters, which is typically orders of magnitude smaller than the total model parameters.

## Prompt-based vs. Prefix-based Implementations

The codebase includes two types of implementations for continuous prompts:

1. **Prefix-based** (P-tuning v2): Uses the `PrefixEncoder` to generate prompts that are processed as `past_key_values` in the transformer layers
   - Examples: `BertPrefixForSequenceClassification`, `RobertaPrefixForSequenceClassification`, `DebertaPrefixForSequenceClassification`

2. **Prompt-based** (simpler approach): Uses an embedding layer to generate prompts that are concatenated with input embeddings
   - Examples: `BertPromptForSequenceClassification`, `RobertaPromptForSequenceClassification`

```mermaid
graph TD
    subgraph "Prefix-based Approach (P-tuning v2)"
        PE["PrefixEncoder"] --> PKV["past_key_values"]
        PKV --> TL1["Transformer Layers"]
    end
    
    subgraph "Prompt-based Approach"
        EM["Embedding Layer"] --> PT["Prompt Embeddings"]
        IE["Input Embeddings"] --> C["Concatenate"]
        PT --> C
        C --> TL2["Transformer Layers"]
    end
```

Sources: [model/sequence_classification.py:101-214](), [model/sequence_classification.py:217-322](), [model/sequence_classification.py:444-551]()

## Loss Calculation

The sequence classification models support multiple types of tasks through different loss functions:

1. **Regression**: Mean Squared Error loss for single or multi-target regression
2. **Single-label classification**: Cross Entropy loss for standard classification tasks
3. **Multi-label classification**: Binary Cross Entropy With Logits loss for multi-label scenarios

The appropriate loss function is selected automatically based on the number of labels and the data type of the labels.

Sources: [model/sequence_classification.py:183-204](), [model/sequence_classification.py:410-430](), [model/sequence_classification.py:639-658]()

## Using Sequence Classification Models

To use a P-tuning v2 sequence classification model, you need to:

1. Create a configuration object with the appropriate parameters:
   - `pre_seq_len`: Length of the continuous prompt sequence
   - `num_labels`: Number of classes for classification
   - Standard transformer parameters (hidden_size, num_hidden_layers, etc.)

2. Initialize the model with the configuration

3. Freeze the transformer parameters and only train the prompt parameters

4. Use the model for training or inference following the standard transformer model interface

Sources: [model/sequence_classification.py:101-128]()

---

# Page: Token Classification

# Token Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/token_classification.py](model/token_classification.py)

</details>



This document describes the implementation of P-tuning v2 for token classification tasks. Token classification involves assigning labels to individual tokens in a sequence, commonly used for tasks such as Named Entity Recognition (NER), Part-of-Speech (POS) tagging, and Semantic Role Labeling (SRL). This page focuses specifically on how P-tuning v2's parameter-efficient approach is applied to token classification models.

For general information about the P-tuning v2 approach, see [Overview](#1). For details about the prefix encoder component, see [Prefix Encoder](#2.1).

## 1. Token Classification Architecture

Token classification with P-tuning v2 follows the same core principle as other P-tuning v2 implementations: freezing the pre-trained model parameters while only training a small set of continuous prompt parameters that are prepended to the inputs at each transformer layer.

### 1.1 Standard vs. P-tuned Token Classification

```mermaid
flowchart LR
    subgraph "Standard Token Classification"
        I1["Input Tokens"] --> E1["Embedding Layer"]
        E1 --> L1["Transformer Layers"]
        L1 --> CLS1["Classification Layer"]
        CLS1 --> OUT1["Token Labels"]
        
        style L1 fill:white,stroke:black
        style CLS1 fill:white,stroke:black
    end
    
    subgraph "P-tuning v2 Token Classification"
        I2["Input Tokens"] --> E2["Embedding Layer"]
        PE["PrefixEncoder"] --> |"Prompts"| L2["Frozen Transformer Layers"]
        E2 --> L2
        L2 --> CLS2["Classification Layer"]
        CLS2 --> OUT2["Token Labels"]
        
        style PE fill:white,stroke:black,stroke-width:2px
        style L2 fill:white,stroke:black,stroke-dasharray: 5 5
        style CLS2 fill:white,stroke:black
    end
```

The key differences in P-tuning v2 for token classification:
- The transformer layers are frozen (not updated during training)
- Continuous prompts are generated by the PrefixEncoder and inserted at each layer
- Only the PrefixEncoder and classification layer parameters are updated during training

Sources: [model/token_classification.py:107-216](model/token_classification.py:107-216)

### 1.2 Model Components

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens)
    }
    
    class TokenClassifierOutput {
        +loss
        +logits
        +hidden_states
        +attentions
    }
    
    class BertPrefixForTokenClassification {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_tokens
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class RobertaPrefixForTokenClassification {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_tokens
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class DebertaPrefixForTokenClassification {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_tokens
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    BertPrefixForTokenClassification --|> BertPreTrainedModel
    RobertaPrefixForTokenClassification --|> RobertaPreTrainedModel
    DebertaPrefixForTokenClassification --|> DebertaPreTrainedModel
    
    BertPrefixForTokenClassification --> PrefixEncoder: uses
    RobertaPrefixForTokenClassification --> PrefixEncoder: uses
    DebertaPrefixForTokenClassification --> PrefixEncoder: uses
    
    BertPrefixForTokenClassification ..> TokenClassifierOutput: returns
    RobertaPrefixForTokenClassification ..> TokenClassifierOutput: returns
    DebertaPrefixForTokenClassification ..> TokenClassifierOutput: returns
```

Sources: [model/token_classification.py:107-539](model/token_classification.py:107-539)

## 2. Implementation Details

The repository provides P-tuning v2 implementations for token classification across multiple model architectures:

1. BERT: `BertPrefixForTokenClassification`
2. RoBERTa: `RobertaPrefixForTokenClassification`
3. DeBERTa: `DebertaPrefixForTokenClassification`
4. DeBERTaV2: `DebertaV2PrefixForTokenClassification`

Each implementation follows a similar pattern while accounting for architecture-specific differences.

### 2.1 Common Implementation Structure

All P-tuning v2 token classification models:

1. Freeze the parameters of the base model
2. Initialize a PrefixEncoder to generate continuous prompts
3. Add continuous prompts to each layer of the transformer
4. Apply dropout to the continuous prompts for regularization
5. Process the model outputs and compute token classification logits
6. Calculate loss using CrossEntropyLoss with proper handling of attention masks

Sources: [model/token_classification.py:119-120](model/token_classification.py:119-120), [model/token_classification.py:230-231](model/token_classification.py:230-231), [model/token_classification.py:338-339](model/token_classification.py:338-339), [model/token_classification.py:445-446](model/token_classification.py:445-446)

### 2.2 Prompt Generation Process

```mermaid
flowchart TB
    subgraph "PrefixEncoder Module"
        PT["prefix_tokens"] --> PE["PrefixEncoder"]
        PE --> EMB["Prompt Embeddings"]
        EMB --> RESHAPE["Reshape to\n(batch_size, pre_seq_len, n_layer*2, n_head, n_embd)"]
        RESHAPE --> DROPOUT["Apply Dropout"]
        DROPOUT --> PERMUTE["Permute Dimensions"]
        PERMUTE --> SPLIT["Split for Key-Value Pairs"]
    end
    
    subgraph "Base Model"
        IN["Input Sequence"] --> EMBED["Embedding Layer"]
        EMBED --> TL1["Transformer Layer 1"]
        SPLIT --> |"key-value for layer 1"| TL1
        TL1 --> TL2["Transformer Layer 2"]
        SPLIT --> |"key-value for layer 2"| TL2
        TL2 --> TL3["..."]
        TL3 --> TLN["Transformer Layer N"]
        SPLIT --> |"key-value for layer N"| TLN
        TLN --> CLS["Classification Layer"]
        CLS --> OUT["Token Labels"]
    end
```

The prompt generation process involves:

1. Creating a tensor of prefix tokens based on the configured pre_seq_len
2. Passing these tokens through the PrefixEncoder to get continuous prompt embeddings
3. Reshaping the embeddings to match the model's layer, head, and embedding dimensions
4. Applying dropout for regularization
5. Permuting and splitting the embeddings to create key-value pairs for each transformer layer

Sources: [model/token_classification.py:140-153](model/token_classification.py:140-153), [model/token_classification.py:251-263](model/token_classification.py:251-263), [model/token_classification.py:358-371](model/token_classification.py:358-371), [model/token_classification.py:465-477](model/token_classification.py:465-477)

## 3. Forward Pass and Output Processing

The forward pass in P-tuning v2 token classification models follows these steps:

1. Generate prompts for the batch using the `get_prompt` method
2. Create attention masks for the prompt tokens and concatenate with input attention masks
3. Pass inputs and prompts to the base model
4. Process the sequence output through dropout and a classification layer
5. Adjust the attention mask to exclude prompt tokens
6. Calculate loss if labels are provided
7. Return a `TokenClassifierOutput` object containing loss, logits, and optional hidden states and attentions

```mermaid
sequenceDiagram
    participant Input as Input Data
    participant Model as TokenClassification Model
    participant PEncoder as PrefixEncoder
    participant BaseModel as Base Transformer
    participant ClassHead as Classification Head
    
    Input->>Model: input_ids, attention_mask, labels
    Model->>PEncoder: batch_size
    PEncoder->>Model: past_key_values (prompts)
    Model->>Model: Create prefix_attention_mask
    Model->>Model: Concatenate with input attention_mask
    Model->>BaseModel: inputs + past_key_values + attention_mask
    BaseModel->>Model: sequence_output
    Model->>Model: Apply dropout
    Model->>ClassHead: sequence_output
    ClassHead->>Model: logits
    Model->>Model: Adjust attention_mask (remove prefix portion)
    
    alt labels provided
        Model->>Model: Calculate loss
    end
    
    Model->>Input: TokenClassifierOutput
```

Sources: [model/token_classification.py:155-216](model/token_classification.py:155-216), [model/token_classification.py:265-326](model/token_classification.py:265-326), [model/token_classification.py:373-433](model/token_classification.py:373-433), [model/token_classification.py:479-539](model/token_classification.py:479-539)

### 3.1 Loss Calculation

Token classification models use CrossEntropyLoss with special handling for attention masks:

1. When attention mask is provided (common case):
   - Only tokens with attention mask value of 1 are considered in the loss
   - Other positions are assigned the ignore_index of the loss function

2. When no attention mask is provided:
   - All tokens are considered in the loss computation

This approach ensures that padding tokens and prompt tokens don't contribute to the loss.

Sources: [model/token_classification.py:193-205](model/token_classification.py:193-205), [model/token_classification.py:303-315](model/token_classification.py:303-315), [model/token_classification.py:410-422](model/token_classification.py:410-422), [model/token_classification.py:516-528](model/token_classification.py:516-528)

## 4. Parameter Efficiency

P-tuning v2 for token classification significantly reduces the number of trainable parameters compared to full fine-tuning. The implementation calculates and prints the number of trainable parameters:

```
total param is {number}
```

Only the parameters in the PrefixEncoder and the classification layer are trained, while the base model parameters remain frozen. This makes the approach memory-efficient and reduces the risk of catastrophic forgetting.

| Component | Parameters Status |
|-----------|------------------|
| Base Transformer Model | Frozen (not updated) |
| PrefixEncoder | Trainable |
| Classification Layer | Trainable |

Sources: [model/token_classification.py:131-138](model/token_classification.py:131-138), [model/token_classification.py:241-248](model/token_classification.py:241-248), [model/token_classification.py:349-356](model/token_classification.py:349-356), [model/token_classification.py:456-463](model/token_classification.py:456-463)

## 5. Applications and Use Cases

Token classification with P-tuning v2 is particularly suitable for:

1. Named Entity Recognition (NER): Identifying and classifying named entities in text
2. Part-of-Speech (POS) tagging: Assigning grammatical categories to words
3. Semantic Role Labeling (SRL): Identifying the semantic relationships between predicates and arguments
4. Chunking: Dividing text into syntactically related groups of words

The parameter-efficient nature of P-tuning v2 makes it especially valuable when:
- Working with large pre-trained models where full fine-tuning is computationally expensive
- Adapting models to multiple downstream tasks while maintaining most of the pre-trained knowledge
- Dealing with limited computational resources or training data

Sources: [model/token_classification.py:27-30](model/token_classification.py:27-30)

---

# Page: Question Answering

# Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/question_answering.py](model/question_answering.py)

</details>



## Purpose and Scope

This document explains how P-tuning v2 is implemented for question answering (QA) tasks. Question answering involves identifying the span of text in a passage that answers a given question. In the P-tuning v2 framework, this is achieved by adding continuous prompts to pre-trained language models while keeping the original model parameters frozen.

Sources: [model/question_answering.py:1-455]()

## Architecture Overview

P-tuning v2 for question answering adapts standard transformer-based QA models by adding continuous prompts to each transformer layer. The implementation supports BERT, RoBERTa, and DeBERTa architectures, each with their corresponding P-tuning v2 variants.

### Question Answering Model Architecture

```mermaid
graph TD
    subgraph "P-tuning v2 QA Model Components"
        Input["Input Data<br>(question + context)"] --> Embedding["Embedding Layer"]
        
        PrefixEncoder["PrefixEncoder"] -->|"get_prompt()"| Prompts["Continuous Prompts"]
        Prompts -->|"past_key_values"| Transformer["Transformer Layers"]
        
        Embedding --> Transformer
        Transformer --> QAOutputs["qa_outputs<br>(Linear Layer)"]
        QAOutputs --> StartLogits["start_logits"]
        QAOutputs --> EndLogits["end_logits"]
    end
```

Sources: [model/question_answering.py:101-215](), [model/question_answering.py:217-331](), [model/question_answering.py:333-455]()

### Model Class Hierarchy

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens)
    }
    
    class BertPrefixForQuestionAnswering {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_encoder
        -prefix_tokens
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class RobertaPrefixModelForQuestionAnswering {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_encoder
        -prefix_tokens
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class DebertaPrefixModelForQuestionAnswering {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_encoder
        -prefix_tokens
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    BertPrefixForQuestionAnswering --> PrefixEncoder: uses
    RobertaPrefixModelForQuestionAnswering --> PrefixEncoder: uses
    DebertaPrefixModelForQuestionAnswering --> PrefixEncoder: uses
```

Sources: [model/question_answering.py:101-215](), [model/question_answering.py:217-331](), [model/question_answering.py:333-455]()

## Model Components

The P-tuning v2 implementation for question answering consists of these main components:

### Base Model Classes

P-tuning v2 provides question answering implementations for three transformer architectures:

| Model Class | Base Class | Lines |
|-------------|------------|-------|
| `BertPrefixForQuestionAnswering` | `BertPreTrainedModel` | [101-215]() |
| `RobertaPrefixModelForQuestionAnswering` | `RobertaPreTrainedModel` | [217-331]() |
| `DebertaPrefixModelForQuestionAnswering` | `DebertaPreTrainedModel` | [333-455]() |

Each model class extends the corresponding pre-trained model class and implements the P-tuning v2 approach.

Sources: [model/question_answering.py:101-455]()

### Prefix Encoder

The `PrefixEncoder` module is central to the P-tuning v2 approach. It encodes prefix tokens into continuous prompts that are added to each transformer layer.

Key features of the prefix encoder implementation in QA models:

- Initialized with prefix tokens: `self.prefix_tokens = torch.arange(self.pre_seq_len).long()`
- Processes these tokens to generate embeddings for each transformer layer
- Returns these embeddings as `past_key_values` that are passed to the transformer

Sources: [model/question_answering.py:114-115](), [model/question_answering.py:232-233](), [model/question_answering.py:351-352]()

### Prompt Generation Process

```mermaid
flowchart TD
    A["prefix_tokens"] --> B["PrefixEncoder"]
    B --> C["past_key_values<br>(raw embeddings)"]
    C --> D["Reshape to<br>(batch_size, pre_seq_len, n_layer*2, n_head, n_embd)"]
    D --> E["Apply Dropout"]
    E --> F["Permute dimensions<br>and split for transformer"]
    F --> G["past_key_values<br>(final format)"]
```

This diagram shows how prompts are generated by the `get_prompt` method, which is implemented in all three model classes.

Sources: [model/question_answering.py:122-135](), [model/question_answering.py:238-251](), [model/question_answering.py:363-376]()

## Data Flow During Inference/Training

### Question Answering Data Flow

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["input_ids, attention_mask, token_type_ids"] --> BatchSize["Extract batch_size"]
    end
    
    subgraph "Prompt Generation"
        BatchSize --> GetPrompt["get_prompt(batch_size)"]
        GetPrompt --> PastKeyValues["past_key_values"]
        BatchSize --> PrefixAttentionMask["Create prefix_attention_mask"]
        PrefixAttentionMask --> ConcatMask["Concatenate with input attention_mask"]
    end
    
    subgraph "Model Forward Pass"
        Input --> Model["transformer model"]
        PastKeyValues --> Model
        ConcatMask --> Model
        Model --> SequenceOutput["sequence_output"]
    end
    
    subgraph "Answer Prediction"
        SequenceOutput --> QAOutputs["qa_outputs (Linear layer)"]
        QAOutputs --> Logits["logits"]
        Logits --> Split["Split into start_logits and end_logits"]
    end
    
    subgraph "Loss Calculation (Training only)"
        Split --> |"If training"| ComputeLoss["Compute start and end loss"]
        GroundTruth["start_positions, end_positions"] --> ComputeLoss
        ComputeLoss --> TotalLoss["total_loss = (start_loss + end_loss) / 2"]
    end
```

Sources: [model/question_answering.py:137-215](), [model/question_answering.py:253-331](), [model/question_answering.py:378-455]()

## Key Implementation Details

### Model Initialization

All P-tuning v2 QA models follow a similar initialization pattern:

1. Initialize the base transformer model
2. Add a linear layer for QA output prediction
3. Freeze the base model parameters
4. Initialize the prefix encoder and related parameters

For example, in `BertPrefixForQuestionAnswering`:

```python
self.bert = BertModel(config, add_pooling_layer=False)
self.qa_outputs = torch.nn.Linear(config.hidden_size, config.num_labels)
self.dropout = torch.nn.Dropout(config.hidden_dropout_prob)
self.prefix_encoder = PrefixEncoder(config)
self.prefix_tokens = torch.arange(self.pre_seq_len).long()

for param in self.bert.parameters():
    param.requires_grad = False
```

Sources: [model/question_answering.py:106-118](), [model/question_answering.py:227-236](), [model/question_answering.py:337-352]()

### Forward Method Implementation

The `forward` method in each model class follows these steps:

1. Get the batch size from the input
2. Generate prompts using the `get_prompt` method
3. Create a prefix attention mask and concatenate it with the input attention mask
4. Run the base model with the modified attention mask and generated prompts
5. Extract the sequence output
6. Pass the sequence output through the QA output layer to get logits
7. Split the logits into start and end logits
8. If training, calculate the loss by comparing with ground truth positions
9. Return the results as a `QuestionAnsweringModelOutput` object

Sources: [model/question_answering.py:137-215](), [model/question_answering.py:253-331](), [model/question_answering.py:378-455]()

## Comparison with Standard QA Models

### Standard vs. P-tuning v2 QA Models

```mermaid
graph TD
    subgraph "Standard QA Model"
        S_Input["Input"] --> S_Embedding["Embedding Layer"]
        S_Embedding --> S_Transformer["All Transformer<br>Parameters Updated"]
        S_Transformer --> S_Output["QA Outputs"]
    end
    
    subgraph "P-tuning v2 QA Model"
        P_Input["Input"] --> P_Embedding["Embedding Layer (Frozen)"]
        P_Prefix["PrefixEncoder<br>(Trainable)"] --> P_Prompts["Generated Prompts"]
        P_Prompts --> P_Transformer["Transformer Layers<br>(Frozen)"]
        P_Embedding --> P_Transformer
        P_Transformer --> P_Output["QA Outputs"]
    end
```

Key differences in P-tuning v2 QA models:

1. The base model parameters are frozen (not updated during training)
2. Continuous prompts are added to each transformer layer
3. Only the parameters of the prompt/prefix encoder are updated during training

This parameter-efficient approach significantly reduces the number of trainable parameters while maintaining competitive performance on QA tasks.

Sources: [model/question_answering.py:117-118](), [model/question_answering.py:235-236](), [model/question_answering.py:342-343]()

## Loss Calculation

For question answering tasks, the loss is calculated using cross-entropy between the predicted start/end positions and the ground truth:

1. Clamp the ground truth positions to valid indices
2. Calculate the start position loss using CrossEntropyLoss
3. Calculate the end position loss using CrossEntropyLoss 
4. The total loss is the average of the start and end position losses

```python
loss_fct = CrossEntropyLoss(ignore_index=ignored_index)
start_loss = loss_fct(start_logits, start_positions)
end_loss = loss_fct(end_logits, end_positions)
total_loss = (start_loss + end_loss) / 2
```

Sources: [model/question_answering.py:188-203](), [model/question_answering.py:304-319](), [model/question_answering.py:428-443]()

## Model Outputs

All P-tuning v2 QA models return a `QuestionAnsweringModelOutput` object, which contains:

- `loss`: The total loss (if training)
- `start_logits`: Logits for predicting the start position of the answer
- `end_logits`: Logits for predicting the end position of the answer
- `hidden_states`: Optional hidden states from the model
- `attentions`: Optional attention weights from the model

Sources: [model/question_answering.py:209-215](), [model/question_answering.py:325-331](), [model/question_answering.py:449-455]()

## Conclusion

P-tuning v2 for question answering provides an efficient fine-tuning approach by freezing the pre-trained model parameters and only updating the continuous prompts. This approach maintains competitive performance while significantly reducing the number of trainable parameters, making it suitable for scenarios with limited computational resources.

The implementation supports multiple transformer architectures (BERT, RoBERTa, DeBERTa) with a consistent interface, allowing for easy experimentation with different models.

---

# Page: Multiple Choice

# Multiple Choice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/multiple_choice.py](model/multiple_choice.py)

</details>



This document details how P-tuning v2 is implemented for multiple choice tasks within the framework. Multiple choice tasks involve selecting the correct answer from a set of candidate options based on a given context. P-tuning v2 adapts transformer models for these tasks by applying continuous prompts to each transformer layer while keeping the original model parameters frozen.

## Overview of Multiple Choice Implementation

P-tuning v2 supports multiple choice tasks across different model architectures, including BERT, RoBERTa, and DeBERTa. The implementation provides both prefix-based and prompt-based approaches, with the prefix-based approach being the core P-tuning v2 method.

```mermaid
graph TD
    subgraph "Multiple Choice Models in P-tuning v2"
        Standard["Standard Models"]
        Prefix["Prefix-based Models<br>(P-tuning v2)"]
        Prompt["Prompt-based Models"]
        
        Standard --> |"Extensions"| BertMC["BertForMultipleChoice"]
        
        Prefix --> |"BERT Implementation"| BertPrefixMC["BertPrefixForMultipleChoice"]
        Prefix --> |"RoBERTa Implementation"| RobertaPrefixMC["RobertaPrefixForMultipleChoice"]
        Prefix --> |"DeBERTa Implementation"| DebertaPrefixMC["DebertaPrefixForMultipleChoice"]
        
        Prompt --> |"BERT Implementation"| BertPromptMC["BertPromptForMultipleChoice"]
        Prompt --> |"RoBERTa Implementation"| RobertaPromptMC["RobertaPromptForMultipleChoice"]
    end
```

Sources: [model/multiple_choice.py:17-680]()

## Model Architecture and Components

The multiple choice implementation in P-tuning v2 follows a consistent architecture pattern across all model variants. Each model takes multiple choice inputs and processes them to produce logits for each choice.

### Key Components

```mermaid
classDiagram
    class PrefixEncoder {
        +forward(prefix_tokens)
    }
    
    class BertPrefixForMultipleChoice {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_tokens
        -prefix_encoder
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class RobertaPrefixForMultipleChoice {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_tokens
        -prefix_encoder
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    class DebertaPrefixForMultipleChoice {
        -pre_seq_len
        -n_layer
        -n_head
        -n_embd
        -prefix_tokens
        -prefix_encoder
        +get_prompt(batch_size)
        +forward(input_ids, attention_mask, ...)
    }
    
    BertPrefixForMultipleChoice --> PrefixEncoder: uses
    RobertaPrefixForMultipleChoice --> PrefixEncoder: uses
    DebertaPrefixForMultipleChoice --> PrefixEncoder: uses
```

Sources: [model/multiple_choice.py:130-464]()

Each prefix-based model variant follows the same pattern:

1. Initializes the base model (BERT, RoBERTa, or DeBERTa)
2. Freezes the base model parameters
3. Sets up a PrefixEncoder to generate continuous prompts
4. Defines model-specific configuration parameters (number of layers, heads, etc.)

## Data Flow for Multiple Choice Tasks

The multiple choice task adapts transformer models by reshaping inputs to accommodate multiple candidate answers. Here's how data flows through a P-tuning v2 model for multiple choice tasks:

```mermaid
flowchart TD
    Input["Input: [batch_size, num_choices, seq_len]"] --> Reshape["Reshape to [batch_size*num_choices, seq_len]"]
    
    PrefixEncoder["PrefixEncoder"] --> |"Generate Prompts"| Prompts["Prompts"]
    
    Reshape --> Model["Base Model<br>(BERT/RoBERTa/DeBERTa)"]
    Prompts --> Model
    
    Model --> Pooled["Pooled Output"]
    Pooled --> Dropout["Dropout"]
    Dropout --> Classifier["Linear Classifier"]
    Classifier --> Logits["Logits: [batch_size*num_choices, 1]"]
    Logits --> Reshape2["Reshape to [batch_size, num_choices]"]
    
    Reshape2 --> |"If training"| Loss["CrossEntropyLoss"]
    Labels["Labels: [batch_size]"] --> Loss
    
    Reshape2 --> |"If inference"| Output["Final Prediction"]
```

Sources: [model/multiple_choice.py:173-236](), [model/multiple_choice.py:285-353](), [model/multiple_choice.py:401-464]()

## P-tuning v2 Implementation Details

### Prefix Encoder

The `PrefixEncoder` is a crucial component in P-tuning v2. It generates continuous prompts that are applied to each layer of the transformer model. These prompts are the only parameters updated during training.

Key implementation details:

1. Each model initializes a `PrefixEncoder` during construction:
```python
self.prefix_encoder = PrefixEncoder(config)
```

2. The model freezes the parameters of the base model:
```python
for param in self.bert.parameters():
    param.requires_grad = False
```

3. Model-specific configuration parameters are defined:
```python
self.pre_seq_len = config.pre_seq_len
self.n_layer = config.num_hidden_layers
self.n_head = config.num_attention_heads
self.n_embd = config.hidden_size // config.num_attention_heads
```

Sources: [model/multiple_choice.py:148-149](), [model/multiple_choice.py:139-141](), [model/multiple_choice.py:142-146]()

### Prompt Generation

The `get_prompt` method is responsible for generating continuous prompts. This is implemented consistently across all model variants:

```mermaid
flowchart LR
    PrefixTokens["prefix_tokens"] --> |"Expand to batch size"| ExpandedTokens["Expanded tokens"]
    ExpandedTokens --> |"Input to PrefixEncoder"| PrefixEncoder["PrefixEncoder"]
    PrefixEncoder --> |"Generate embeddings"| PastKeyValues["past_key_values"]
    PastKeyValues --> |"Reshape for attention layers"| Reshaped["Reshaped past_key_values"]
    Reshaped --> |"Apply dropout"| Dropout["Dropout"]
    Dropout --> |"Permute dimensions"| Permuted["Permuted past_key_values"]
    Permuted --> |"Split for key/value pairs"| Final["Final past_key_values"]
```

Sources: [model/multiple_choice.py:159-171](), [model/multiple_choice.py:271-283](), [model/multiple_choice.py:387-399]()

### Forward Pass Processing

During the forward pass, the model:

1. Reshapes the input to handle multiple choices
2. Generates prompts using the `get_prompt` method
3. Creates an attention mask that accommodates the prompt tokens
4. Passes the inputs and prompts through the base model
5. Processes the pooled output through a classifier
6. Reshapes the logits to match the multiple choice format
7. Calculates loss if labels are provided

The key distinction in multiple choice tasks is the reshaping of inputs and outputs to handle multiple candidate answers per input.

Sources: [model/multiple_choice.py:186-236](), [model/multiple_choice.py:297-353](), [model/multiple_choice.py:414-464]()

## Comparison of Model Variants

The P-tuning v2 implementation for multiple choice tasks supports three main model variants: BERT, RoBERTa, and DeBERTa. While the core implementation pattern is similar, there are some model-specific differences:

| Model | Base Class | Pooling Mechanism | Key Differences |
|-------|------------|-------------------|-----------------|
| BERT | BertPreTrainedModel | Output[1] (CLS token) | Standard BERT processing |
| RoBERTa | RobertaPreTrainedModel | Output[1] (CLS token) | Ignores position_ids if missing |
| DeBERTa | DebertaPreTrainedModel | ContextPooler | Uses StableDropout instead of standard Dropout |

Sources: [model/multiple_choice.py:130-236](), [model/multiple_choice.py:238-353](), [model/multiple_choice.py:355-464]()

## Input/Output Structure for Multiple Choice Tasks

Multiple choice tasks have a specific input structure to accommodate multiple candidate answers:

```
Input shape: [batch_size, num_choices, sequence_length]
```

The model processes this by:
1. Reshaping to `[batch_size * num_choices, sequence_length]`
2. Processing through the transformer
3. Applying a classifier to get logits of shape `[batch_size * num_choices, 1]`
4. Reshaping to `[batch_size, num_choices]` for final prediction

The output is a probability distribution over the candidate answers, with the highest probability indicating the predicted answer.

Sources: [model/multiple_choice.py:186-192](), [model/multiple_choice.py:219-221]()

## Prompt-based vs Prefix-based Approaches

The codebase includes both prefix-based (P-tuning v2) and prompt-based implementations for multiple choice tasks:

```mermaid
graph TD
    subgraph "P-tuning v2 Approaches for Multiple Choice"
        PrefixBased["Prefix-based<br>(BertPrefixForMultipleChoice)"]
        PromptBased["Prompt-based<br>(BertPromptForMultipleChoice)"]
        
        PrefixBased -->|"Uses"| PEncoder["PrefixEncoder<br>Generates keys and values<br>for each layer"]
        PromptBased -->|"Uses"| PEmbedding["Embedding Layer<br>Generates input embeddings"]
        
        PEncoder -->|"Output"| KeyValues["past_key_values<br>Applied to attention layers"]
        PEmbedding -->|"Output"| Prompts["prompt_embeddings<br>Prepended to input embeddings"]
    end
```

Sources: [model/multiple_choice.py:130-236](), [model/multiple_choice.py:467-568]()

Key differences:
- Prefix-based approach generates key-value pairs for each attention layer
- Prompt-based approach prepends learnable embeddings to the input sequence
- Both approaches freeze the base model parameters

## Conclusion

The multiple choice implementation in P-tuning v2 demonstrates how parameter-efficient tuning can be applied to classification tasks with multiple candidate answers. By freezing the base model and only updating the continuous prompts, P-tuning v2 achieves efficient adaptation while maintaining performance.

For information about other task adaptations in P-tuning v2, see:
- Sequence Classification [3.1](#3.1)
- Token Classification [3.2](#3.2)
- Question Answering [3.3](#3.3)

---

# Page: PT-Retrieval System

# PT-Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PT-Retrieval/README.md](PT-Retrieval/README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the PT-Retrieval system, a specialized implementation that applies parameter-efficient tuning methods (particularly P-tuning v2) to neural text retrievers. The system focuses on improving cross-domain and cross-topic generalization and calibration for retrieval models.

For information about the core P-tuning v2 approach and its general implementation, see [Overview](#1). For details about specific model implementations, see [Model Implementations](#2.2).

## System Overview

PT-Retrieval is an extension of the P-tuning v2 framework specifically designed for neural retrieval tasks. It implements parameter-efficient prompt tuning for retrieval models like DPR (Dense Passage Retriever) and ColBERT, enabling them to generalize better across different domains and topics while requiring fewer trainable parameters.

```mermaid
flowchart TD
    subgraph "PT-Retrieval System"
        direction LR
        Models["Neural Retrievers"]
        Training["Training Methods"]
        Datasets["Dataset Support"]
        Evaluation["Evaluation"]
        Calibration["Calibration"]
    end
    
    Models --> |"Applied to"| Training
    Training --> |"Trained on"| Datasets
    Models --> |"Evaluated on"| Evaluation
    Evaluation --> |"Measures performance on"| Datasets
    Models --> |"Calibrated via"| Calibration
    
    subgraph "Neural Retrievers"
        DPR["Dense Passage Retriever"]
        ColBERT["ColBERT"]
    end
    
    subgraph "Training Methods"
        FineTuning["Fine-tuning"]
        PTuningV2["P-tuning v2"]
        BitFit["BitFit"]
        Adapter["Adapter"]
        LesterPTuning["Lester et al. & P-tuning"]
    end
    
    subgraph "Datasets"
        OpenQA["OpenQA Datasets"]
        BEIR["BEIR"]
        OAGQA["OAG-QA"]
    end
    
    subgraph "Evaluation Types"
        Accuracy["Retrieval Accuracy"]
        Generalization["Cross-domain Generalization"]
        CalibrationMetrics["Calibration Metrics"]
    end
```

Sources: [PT-Retrieval/README.md:1-8](), [PT-Retrieval/README.md:69-96]()

## System Architecture

PT-Retrieval is organized into several interconnected components for training, evaluating, and calibrating neural retrieval models with parameter-efficient tuning methods.

### Architecture Components

The PT-Retrieval system consists of the following main components:

1. **Neural Retrievers**: Implementation of retrieval models (DPR and ColBERT)
2. **Training Modules**: Code for different parameter-efficient training methods
3. **Dataset Handlers**: Utilities for working with various retrieval datasets
4. **Evaluation Components**: Tools for measuring retrieval performance
5. **Calibration Utilities**: Methods for calibrating retrieval confidence

```mermaid
classDiagram
    class PTRetrievalSystem {
        +train()
        +evaluate()
        +calibrate()
    }
    
    class NeuralRetriever {
        +encode_query()
        +encode_passage()
        +retrieve()
    }
    
    class DPR {
        +query_encoder
        +ctx_encoder
        +score()
    }
    
    class ColBERT {
        +query_encoder
        +doc_encoder
        +score_matrices()
    }
    
    class TrainingMethod {
        +prepare_model()
        +train_step()
    }
    
    class PTuningV2 {
        +prefix_encoder
        +get_prompt()
    }
    
    class DatasetHandler {
        +load_data()
        +process_batch()
    }
    
    class EvaluationTool {
        +calculate_metrics()
        +generate_embeddings()
    }
    
    class CalibrationTool {
        +calculate_ECE()
        +plot_calibration_curve()
    }
    
    PTRetrievalSystem --> NeuralRetriever
    PTRetrievalSystem --> TrainingMethod
    PTRetrievalSystem --> DatasetHandler
    PTRetrievalSystem --> EvaluationTool
    PTRetrievalSystem --> CalibrationTool
    
    NeuralRetriever <|-- DPR
    NeuralRetriever <|-- ColBERT
    
    TrainingMethod <|-- PTuningV2
    TrainingMethod <|-- FineTuning
    TrainingMethod <|-- BitFit
    TrainingMethod <|-- Adapter
    TrainingMethod <|-- LesterPTuning
```

Sources: [PT-Retrieval/README.md:69-96](), [PT-Retrieval/README.md:109-157]()

## Training Methods

PT-Retrieval supports multiple parameter-efficient training methods, with a primary focus on P-tuning v2. These methods provide different approaches to fine-tuning retrieval models while updating only a small subset of parameters.

### Supported Training Methods

1. **Fine-tuning**: Traditional approach updating all model parameters
2. **P-tuning v2**: Adds continuous prompts to each transformer layer and only updates these prompts
3. **BitFit**: Updates only bias terms in the pre-trained model
4. **Adapter**: Adds adapter modules between transformer layers
5. **Lester et al. & P-tuning**: Prefix-tuning and original P-tuning approaches

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction LR
        Data["Dataset Loading"] --> TrainLoop["Training Loop"]
        TrainLoop --> Model["Retrieval Model"]
        TrainLoop --> UpdateMethod["Parameter Update Method"]
        Model --> Evaluation["Validation Metrics"]
        Evaluation --> TrainLoop
    end
    
    subgraph "Update Methods"
        FullFT["Fine-tuning\n(All Parameters)"]
        PT["P-tuning v2\n(Only Prompts)"]
        BF["BitFit\n(Only Biases)"]
        AD["Adapter\n(Only Adapter Modules)"]
        LP["Lester & P-tuning\n(Only Prefix Tokens)"]
    end
    
    UpdateMethod --- FullFT
    UpdateMethod --- PT
    UpdateMethod --- BF
    UpdateMethod --- AD
    UpdateMethod --- LP
```

Sources: [PT-Retrieval/README.md:69-96](), [PT-Retrieval/README.md:81-85]()

## Neural Retriever Integration

PT-Retrieval integrates with two popular neural retrieval architectures: DPR (Dense Passage Retrieval) and ColBERT. Each architecture is adapted to work with parameter-efficient tuning methods.

### DPR Integration

DPR consists of two BERT-based encoders:
- Query encoder: Processes user queries
- Passage encoder: Processes candidate passages

The system applies parameter-efficient tuning to both encoders, freezing most parameters and only updating a small subset based on the selected method.

### ColBERT Integration

ColBERT extends the basic bi-encoder architecture with late interaction, computing fine-grained interaction between query and document representations. PT-Retrieval adapts ColBERT to work with parameter-efficient tuning, particularly P-tuning v2.

```mermaid
flowchart LR
    subgraph "DPR Architecture"
        direction TB
        Query["Query"] --> QueryEncoder["Query Encoder"]
        Passage["Passage"] --> PassageEncoder["Passage Encoder"]
        QueryEncoder --> QueryEmbed["Query Embedding"]
        PassageEncoder --> PassageEmbed["Passage Embedding"]
        QueryEmbed --> Score["Similarity Score"]
        PassageEmbed --> Score
    end
    
    subgraph "ColBERT Architecture"
        direction TB
        Query2["Query"] --> QueryEncoder2["Query Encoder"]
        Doc["Document"] --> DocEncoder["Document Encoder"]
        QueryEncoder2 --> QueryTokens["Query Token Embeddings"]
        DocEncoder --> DocTokens["Document Token Embeddings"]
        QueryTokens --> MaxSim["MaxSim Operator"]
        DocTokens --> MaxSim
        MaxSim --> FinalScore["Final Score"]
    end
    
    subgraph "Parameter-Efficient Integration"
        direction TB
        PretrainedParams["Frozen Pre-trained Parameters"]
        TunablePrompts["Tunable Prompt Parameters"]
        TunablePrompts --> QueryEncoder
        TunablePrompts --> PassageEncoder
        TunablePrompts --> QueryEncoder2
        TunablePrompts --> DocEncoder
        PretrainedParams --> QueryEncoder
        PretrainedParams --> PassageEncoder
        PretrainedParams --> QueryEncoder2
        PretrainedParams --> DocEncoder
    end
```

Sources: [PT-Retrieval/README.md:86-95]()

## Dataset Support

PT-Retrieval supports three main types of datasets for training, evaluation, and research:

### OpenQA Datasets

These include standard question-answering retrieval datasets:
- Natural Questions (NQ)
- TriviaQA
- SQuAD
- WebQuestions
- CuratedTREC

The system uses preprocessed versions provided by the original DPR repository.

### BEIR

BEIR (Benchmarking IR) contains 15 diverse retrieval datasets spanning different domains and tasks. PT-Retrieval supports evaluation on all BEIR datasets to measure cross-domain generalization.

### OAG-QA

OAG-QA is a large topic-specific passage retrieval dataset containing 17,948 queries from 22 scientific disciplines and 87 fine-grained topics. This dataset is particularly valuable for evaluating topic-specific retrieval and cross-topic generalization.

```mermaid
flowchart TD
    subgraph "Dataset Structure"
        direction TB
        OpenQA["OpenQA Datasets"] --> NQ["Natural Questions"]
        OpenQA --> TriviaQA["TriviaQA"]
        OpenQA --> SQuAD["SQuAD"]
        OpenQA --> WebQ["WebQuestions"]
        OpenQA --> TREC["CuratedTREC"]
        
        BEIR["BEIR Benchmark"] --> NFCorpus["NFCorpus"]
        BEIR --> Touche["Touché-2020"]
        BEIR --> ArguAna["ArguAna"]
        BEIR --> Others["12 Other Datasets..."]
        
        OAGQA["OAG-QA"] --> Disciplines["22 Scientific Disciplines"]
        Disciplines --> Topics["87 Fine-grained Topics"]
    end
```

Sources: [PT-Retrieval/README.md:29-67]()

## Evaluation Methodology

PT-Retrieval implements a comprehensive evaluation methodology to assess retrieval performance across different models, training methods, and datasets.

### Evaluation Process

1. **For DPR on OpenQA**:
   - Generate passage representations for the entire corpus
   - Retrieve top-k passages for each query
   - Calculate retrieval accuracy (% of queries with answer in top-k)

2. **For DPR and ColBERT on BEIR**:
   - Apply trained models to unseen BEIR datasets
   - Calculate nDCG, Recall, and Precision metrics
   - Measure cross-domain generalization performance

3. **For DPR and ColBERT on OAG-QA**:
   - Evaluate topic-specific retrieval performance
   - Measure cross-topic generalization
   - Run batch evaluations across all 87 topics

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        direction TB
        Model["Trained Retriever"] --> CorpusEncode["Encode Corpus"]
        CorpusEncode --> Retrieval["Perform Retrieval"]
        Retrieval --> Metrics["Calculate Metrics"]
        
        subgraph "Metrics"
            TopKAccuracy["Top-k Accuracy"]
            nDCG["nDCG@k"]
            Recall["Recall@k"]
            Precision["Precision@k"]
        end
        
        Metrics --- TopKAccuracy
        Metrics --- nDCG
        Metrics --- Recall
        Metrics --- Precision
    end
    
    subgraph "Batch Evaluation"
        BatchScript["Batch Evaluation Script"] --> MultipleEval["Multiple Dataset/Topic Evaluations"]
        MultipleEval --> ResultCollection["Result Collection"]
        ResultCollection --> Analysis["Performance Analysis"]
    end
```

Sources: [PT-Retrieval/README.md:109-157](), [PT-Retrieval/README.md:180-191]()

## Calibration Analysis

PT-Retrieval includes tools for analyzing and improving the calibration of neural retrievers. Calibration refers to how well the model's confidence scores align with its actual performance.

### Calibration Methods

The system supports:
1. **ECE Calculation**: Expected Calibration Error measures the difference between predicted confidence and actual accuracy
2. **Calibration Curves**: Visual representation of the relationship between confidence and accuracy
3. **Domain-specific Calibration**: Analyzing calibration across different domains and topics

```mermaid
flowchart TD
    subgraph "Calibration Process"
        direction TB
        Model["Retrieval Model"] --> ConfidenceScores["Confidence Scores"]
        GroundTruth["Ground Truth Relevance"] --> EvalBins["Evaluation Bins"]
        ConfidenceScores --> EvalBins
        EvalBins --> ECE["Calculate ECE"]
        EvalBins --> CalibCurve["Generate Calibration Curve"]
        ECE --> Analysis["Calibration Analysis"]
        CalibCurve --> Analysis
    end
```

Sources: [PT-Retrieval/README.md:160-176]()

## Checkpoint Management

PT-Retrieval includes functionality for saving, loading, and sharing model checkpoints. Pre-trained checkpoints are available for both DPR and ColBERT with different training methods.

### Available Checkpoints

The system provides checkpoints for:
- P-tuning v2 trained DPR and ColBERT models
- Fine-tuned DPR and ColBERT models

These checkpoints can be used to reproduce experimental results or as starting points for new applications.

Sources: [PT-Retrieval/README.md:98-106]()

## Conclusion

The PT-Retrieval system extends the P-tuning v2 approach to neural retrieval models, enabling parameter-efficient tuning that improves generalization and calibration. By supporting multiple training methods, retrieval architectures, and datasets, the system provides a comprehensive framework for research and application of parameter-efficient techniques in the retrieval domain.

---

# Page: PT-Retrieval Architecture

# PT-Retrieval Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PT-Retrieval/README.md](PT-Retrieval/README.md)
- [PT-Retrieval/batch_dense_retrieval.py](PT-Retrieval/batch_dense_retrieval.py)

</details>



## Purpose and Scope

This document explains the architecture of the PT-Retrieval system, a specialized implementation that applies parameter-efficient tuning methods (particularly P-tuning v2) to neural text retrievers. PT-Retrieval is designed to improve cross-domain and cross-topic generalization and calibration for information retrieval tasks. For more information about the basic concepts of P-tuning v2, see [Key Concepts](#1.2), and for details on how to evaluate PT-Retrieval, see [PT-Retrieval Evaluation](#4.3).

## Overview

PT-Retrieval extends the core P-tuning v2 methodology to neural retrievers, specifically focusing on Dense Passage Retrieval (DPR) and ColBERT architectures. The system demonstrates that parameter-efficient learning techniques can boost the generalization capabilities of neural retrievers across different domains and topics while improving calibration.

```mermaid
flowchart TD
    subgraph "PT-Retrieval System"
        direction TB
        Training["Training Module"] --> Retrieval["Retrieval Module"]
        Training --> Evaluation["Evaluation Module"]
        Training --> Calibration["Calibration Module"]
    end
    
    subgraph "Training Methods"
        direction LR
        PTuningV2["P-tuning v2"] 
        FineTuning["Fine-tuning"]
        BitFit["BitFit"]
        Adapter["Adapter"]
        Lester["Lester et al. & P-tuning"]
    end
    
    subgraph "Neural Retrievers"
        direction LR
        DPR["DPR (Dense Passage Retrieval)"]
        ColBERT["ColBERT"]
    end
    
    subgraph "Data Sources"
        direction LR
        OpenQA["OpenQA"]
        BEIR["BEIR"]
        OAGQA["OAG-QA"]
    end
    
    Training --- PTuningV2 & FineTuning & BitFit & Adapter & Lester
    Retrieval --- DPR & ColBERT
    Evaluation --- OpenQA & BEIR & OAGQA
```

*Diagram: High-level Architecture of PT-Retrieval System*

Sources: [PT-Retrieval/README.md:1-222]()

## System Components

PT-Retrieval consists of several key components that work together to implement parameter-efficient neural retrieval:

### 1. Encoders

The system uses dual encoder architecture with:

- **Question/Query Encoder**: Transforms questions into dense vector representations
- **Context/Passage Encoder**: Transforms passages into dense vector representations

Both encoders are based on pre-trained transformer models and can be fine-tuned using different parameter-efficient methods.

### 2. Indexer

The indexer component stores and organizes passage embeddings for efficient retrieval:

- **DenseFlatIndexer**: Simple vector storage and exact similarity search
- **DenseHNSWFlatIndexer**: Hierarchical Navigable Small World index for approximate but efficient similarity search

### 3. Retriever

The retriever component combines the encoders and indexer to perform the actual information retrieval:

- Encodes queries using the question encoder
- Finds similar passages using the indexer
- Returns the top-k passages based on similarity scores

### 4. Training Methods

PT-Retrieval supports multiple training approaches:

- **P-tuning v2**: The primary method, which adds continuous prompts to each layer of the transformer
- **Fine-tuning**: Traditional approach that updates all parameters
- **BitFit**: Updates only bias terms
- **Adapter**: Adds small adapter modules between transformer layers
- **Lester et al. & P-tuning**: Other prompt-tuning variants

```mermaid
classDiagram
    class DenseRetriever {
        +question_model
        +tensorizer
        +index
        +batch_size
        +generate_question_vectors()
        +get_top_docs()
    }
    
    class DenseIndexer {
        <<interface>>
        +index_data()
        +get_top_docs()
        +serialize()
        +deserialize()
    }
    
    class DenseFlatIndexer {
        +buffer_size
        +vector_size
        +index_data()
        +get_top_docs()
    }
    
    class DenseHNSWFlatIndexer {
        +buffer_size
        +vector_size
        +index_data()
        +get_top_docs()
    }
    
    class QuestionEncoder {
        +get_out_size()
        +forward()
    }
    
    class ContextEncoder {
        +get_out_size()
        +forward()
    }
    
    DenseRetriever --> QuestionEncoder: uses
    DenseRetriever --> DenseIndexer: uses
    DenseIndexer <|-- DenseFlatIndexer
    DenseIndexer <|-- DenseHNSWFlatIndexer
```

*Diagram: Core Components and Their Relationships*

Sources: [PT-Retrieval/batch_dense_retrieval.py:28-29](), [PT-Retrieval/batch_dense_retrieval.py:133-138]()

## Data Flow

The PT-Retrieval system follows a clear data flow for both the training and retrieval processes:

```mermaid
flowchart TB
    subgraph "Embedding Generation"
        CtxFile["Context File (.tsv)"] --> CtxEncoder["Context Encoder"]
        CtxEncoder --> CtxEmbeddings["Context Embeddings (.pkl)"]
    end
    
    subgraph "Retrieval Process"
        Query["Query Text"] --> QueryEncoder["Query Encoder"]
        QueryEncoder --> QueryVector["Query Vector"]
        QueryVector --> SimilaritySearch["Similarity Search"]
        CtxEmbeddings --> SimilaritySearch
        SimilaritySearch --> TopKResults["Top-K Results"]
    end
    
    subgraph "Evaluation"
        TopKResults --> Validation["Validation Process"]
        GoldAnswers["Gold Answers"] --> Validation
        Validation --> Metrics["Evaluation Metrics"]
    end
```

*Diagram: Data Flow in PT-Retrieval*

Sources: [PT-Retrieval/batch_dense_retrieval.py:59-105]()

### Detailed Processing Steps

1. **Embedding Generation**:
   - Read passages from TSV files containing document ID, text, and title
   - Generate vector representations using the context encoder
   - Save vectors to disk in pickle format

2. **Indexing**:
   - Load passage embeddings 
   - Build an index for efficient similarity search

3. **Retrieval**:
   - Encode questions using the question encoder
   - Search the index for similar passages
   - Return top-k passages based on similarity scores

4. **Evaluation**:
   - Compare retrieved passages with gold standard answers
   - Calculate metrics like top-k accuracy
   - Assess calibration quality

## Implementation Details

### Encoder Preparation

The encoders are initialized and loaded with pre-trained weights:

```mermaid
flowchart TB
    ModelFile["Model File (Checkpoint)"] --> LoadState["Load State"]
    LoadState --> SetParams["Set Encoder Parameters"]
    SetParams --> InitEncoder["Initialize Encoder Components"]
    InitEncoder --> SetupDistributed["Setup for Distributed Mode"]
    SetupDistributed --> LoadModel["Load Model State Dict"]
    LoadModel --> ctx_model["Context Model"] & question_model["Question Model"]
```

*Diagram: Encoder Preparation Process*

Sources: [PT-Retrieval/batch_dense_retrieval.py:39-57]()

The code first loads the checkpoint, initializes the encoder components, sets up distributed mode if necessary, and then loads the specific model weights.

### Batch Retrieval Process

The batch retrieval process involves:

1. Loading and encoding a corpus of passages for a specific topic
2. Building an index from these encodings
3. Processing queries and retrieving relevant passages
4. Evaluating retrieval performance

```mermaid
sequenceDiagram
    participant U as User
    participant BR as BatchRetrieval
    participant CM as ContextModel
    participant R as Retriever
    participant I as Indexer
    
    U->>BR: Call batch_retrieval(topic)
    BR->>BR: Load passage data for topic
    BR->>CM: Generate context vectors
    CM-->>BR: Return encoded passages
    BR->>BR: Save encoded passages
    BR->>BR: Load questions for topic
    BR->>R: Generate question vectors
    R-->>BR: Return question vectors
    BR->>R: Get top documents
    R->>I: Query index
    I-->>R: Return top IDs and scores
    R-->>BR: Return top IDs and scores
    BR->>BR: Validate results
    BR-->>U: Return top-k hits
```

*Diagram: Batch Retrieval Sequence*

Sources: [PT-Retrieval/batch_dense_retrieval.py:59-105]()

## Training Methods Comparison

PT-Retrieval implements several parameter-efficient tuning methods, each with different characteristics:

| Method | Parameters Tuned | Efficiency | Implementation |
|--------|------------------|------------|----------------|
| Fine-tuning | All model parameters | Low | Traditional approach |
| P-tuning v2 | Only continuous prompts at each layer | High | Main focus of this system |
| BitFit | Only bias terms | High | Alternative efficient method |
| Adapter | Small adapter modules | Medium | Requires adapter-transformers library |
| Lester et al. & P-tuning | Input-level prompts | Very High | Input prompt approaches |

Sources: [PT-Retrieval/README.md:70-79]()

## Neural Retriever Models

PT-Retrieval supports two main neural retriever architectures:

### 1. DPR (Dense Passage Retrieval)

DPR uses a dual-encoder architecture where:
- Questions and passages are encoded separately into dense vectors
- Relevance is determined by the dot product between vectors
- Both encoders are based on pre-trained language models

```mermaid
flowchart TB
    subgraph "DPR Architecture"
        QInput["Question Input"] --> QEncoder["Question Encoder"]
        PInput["Passage Input"] --> PEncoder["Passage Encoder"]
        QEncoder --> QVector["Question Vector"]
        PEncoder --> PVector["Passage Vector"]
        QVector & PVector --> DotProduct["Dot Product"]
        DotProduct --> RelevanceScore["Relevance Score"]
    end
```

*Diagram: DPR Architecture*

Sources: [PT-Retrieval/README.md:71-85]()

### 2. ColBERT

ColBERT employs a late interaction architecture:
- Questions and passages are encoded into multiple vectors (one per token)
- Relevance is computed using maximum similarity between token representations
- Enables more fine-grained matching between questions and passages

```mermaid
flowchart TB
    subgraph "ColBERT Architecture"
        QInput["Question Input"] --> QEncoder["Question Encoder"]
        PInput["Passage Input"] --> PEncoder["Passage Encoder"]
        QEncoder --> QVectors["Question Token Vectors"]
        PEncoder --> PVectors["Passage Token Vectors"]
        QVectors & PVectors --> MaxSim["Maximum Similarity Computation"]
        MaxSim --> RelevanceScore["Relevance Score"]
    end
```

*Diagram: ColBERT Architecture*

Sources: [PT-Retrieval/README.md:87-94]()

## Supported Datasets

PT-Retrieval supports evaluation on multiple datasets:

1. **OpenQA**: Questions from NQ, TriviaQA, SQuAD, WebQuestions, and CuratedTREC datasets
2. **BEIR**: 15 diverse information retrieval datasets
3. **OAG-QA**: 17,948 queries from 22 scientific disciplines and 87 fine-grained topics

Sources: [PT-Retrieval/README.md:29-67]()

## Integration with Main P-tuning v2 Framework

PT-Retrieval extends the core P-tuning v2 methodology specifically for retrieval tasks:

```mermaid
flowchart TB
    subgraph "P-tuning v2 Framework"
        CorePT["Core P-tuning v2 Components"]
        ModelImpl["Model Implementations"]
        TaskAdapt["Task Adaptations"]
    end
    
    subgraph "PT-Retrieval"
        DPRIntegration["DPR Integration"]
        ColBERTIntegration["ColBERT Integration"]
        RetrievalTasks["Retrieval Tasks"]
        EvalFramework["Evaluation Framework"]
    end
    
    CorePT --> DPRIntegration & ColBERTIntegration
    ModelImpl --> DPRIntegration & ColBERTIntegration
    TaskAdapt --> RetrievalTasks
    DPRIntegration & ColBERTIntegration & RetrievalTasks --> EvalFramework
```

*Diagram: PT-Retrieval Integration with P-tuning v2*

Sources: [PT-Retrieval/README.md:1-10]()

## Summary

The PT-Retrieval architecture provides a comprehensive framework for applying parameter-efficient tuning methods to neural retrievers. Its modular design supports multiple training methods, retriever architectures, and evaluation datasets, enabling robust assessment of generalization and calibration across different domains and topics.

The system demonstrates that parameter-efficient methods, particularly P-tuning v2, can improve neural retrievers' ability to generalize across domains while requiring only a small fraction of the parameters to be updated during training.

---

# Page: ColBERT Integration

# ColBERT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PT-Retrieval/batch_dense_retrieval_colbert.py](PT-Retrieval/batch_dense_retrieval_colbert.py)
- [PT-Retrieval/colbert/colbert/modeling/maxsim.py](PT-Retrieval/colbert/colbert/modeling/maxsim.py)

</details>



## Purpose and Scope

This document describes how ColBERT, a neural retrieval model, is integrated into the PT-Retrieval system within the P-tuning v2 framework. It covers the architecture, implementation details, and usage patterns of ColBERT in the context of parameter-efficient fine-tuning for information retrieval tasks. For information about the overall PT-Retrieval architecture, see [PT-Retrieval Architecture](#4.1). For evaluation of retrieval performance, see [PT-Retrieval Evaluation](#4.3).

Sources: [batch_dense_retrieval_colbert.py:31-37]()

## ColBERT Overview

ColBERT (Contextualized Late Interaction over BERT) is a neural retrieval model that uses a novel late interaction architecture to efficiently and effectively compare query and document representations. Unlike traditional dense retrievers that encode queries and documents into single vectors, ColBERT preserves token-level representations and defers their interaction to query time, enabling more expressive matching.

In the PT-Retrieval system, ColBERT serves as one of the supported neural retrievers alongside DPR (Dense Passage Retrieval).

```mermaid
flowchart LR
    subgraph "PT-Retrieval System"
        direction TB
        
        subgraph "Neural Retrievers"
            DPR["DPR"]
            ColBERT["ColBERT"]
        end
        
        subgraph "Tuning Methods"
            FineTuning["Fine-tuning"]
            PTuningV2["P-tuning v2"]
            BitFit["BitFit"]
            Adapter["Adapter"]
        end
        
        Data["Document Corpus"]
        Query["Query Input"]
        
        Data --> ColBERT
        Query --> ColBERT
        PTuningV2 --> ColBERT
        
        ColBERT --> Results["Ranked Results"]
    end
```

Sources: [batch_dense_retrieval_colbert.py:27-37]()

## Architecture and Components

The ColBERT integration consists of several key components that work together to perform efficient neural retrieval:

### Key Components

1. **ModelInference**: Handles the encoding of queries and documents using the ColBERT model
2. **Maxsim**: Computes maximum similarity scores between query and document token representations
3. **DenseRetriever**: Orchestrates the retrieval process using the encoded vectors

```mermaid
classDiagram
    class ModelInference {
        +docFromText(batch, bsize, keep_dims)
        +queryFromText(query_batch)
    }
    
    class Maxsim {
        +forward(Q, D)
        +score(Q, D, similarity_metric)
    }
    
    class DenseRetriever {
        +generate_question_vectors(questions)
        +get_top_docs(questions_tensor, n_docs)
    }
    
    ModelInference --> Maxsim: provides embeddings to
    DenseRetriever --> ModelInference: uses for encoding
    DenseRetriever --> Maxsim: uses for scoring
```

Sources: [batch_dense_retrieval_colbert.py:73-80](), [colbert/colbert/modeling/maxsim.py:10-39]()

## Implementation Details

### Maxsim Module

The Maxsim module is a core component responsible for computing similarity scores between query and document representations. It implements a batched scoring mechanism that calculates the maximum similarity between each query token and all document tokens, then sums these maximum similarities to produce a final relevance score.

```mermaid
flowchart TD
    subgraph "Maxsim Scoring Process"
        direction LR
        Q["Query Embeddings\n(B_q × L_q × D)"]
        D["Document Embeddings\n(B_d × L_d × D)"]
        E["Expanded Tensors"]
        S["Similarity Matrix\n(B_q × B_d × L_q × L_d)"]
        M["Max Similarity per Token\n(B_q × B_d × L_q)"]
        F["Final Scores\n(B_q × B_d)"]
        
        Q --> E
        D --> E
        E --> S
        S --> |"max(dim=3)"| M
        M --> |"sum(dim=2)"| F
    end
```

The scoring function uses matrix multiplication to compute cosine similarity between all query-document token pairs, followed by a maximum operation to find the best match for each query token:

```python
res = (q @ d.permute(0, 1, 3, 2)).max(3).values.sum(2)
```

Sources: [colbert/colbert/modeling/maxsim.py:29-38]()

### Batch Retrieval Process

The batch retrieval process involves the following steps:

1. **Context Encoding**: Documents are encoded using the ColBERT model
2. **Query Encoding**: User queries are encoded using the same model
3. **Similarity Computation**: The Maxsim module computes similarity scores between queries and documents
4. **Ranking**: Documents are ranked based on their similarity scores

```mermaid
flowchart TD
    subgraph "Batch Retrieval Flow"
        Docs["Document Collection"]
        Queries["User Queries"]
        
        Encoder["ColBERT Encoder\n(ModelInference)"]
        
        DocVectors["Document Vectors"]
        QueryVectors["Query Vectors"]
        
        Scorer["Maxsim Scorer"]
        
        Retriever["DenseRetriever"]
        
        Docs --> |"gen_ctx_vectors()"| Encoder
        Encoder --> DocVectors
        
        Queries --> |"generate_question_vectors()"| Encoder
        Encoder --> QueryVectors
        
        DocVectors --> Retriever
        QueryVectors --> Retriever
        
        Retriever --> |"get_top_docs()"| Scorer
        Scorer --> Results["Top-k Results"]
    end
```

Sources: [batch_dense_retrieval_colbert.py:82-136](), [batch_dense_retrieval_colbert.py:49-72]()

## Usage Workflow

The usage workflow for ColBERT in PT-Retrieval follows these main steps:

1. **Preparing the encoder**:
   - Load the ColBERT model
   - Create a ModelInference instance for document and query encoding

2. **Generating document embeddings**:
   - Load documents from TSV files
   - Generate embeddings using the ModelInference instance
   - Save embeddings to disk

3. **Processing queries**:
   - Load queries and reference answers
   - Generate query embeddings
   - Retrieve top documents using the Maxsim scorer
   - Evaluate retrieval performance

### Document Embedding Generation

The system processes batches of documents and generates their embeddings:

```mermaid
flowchart LR
    TSV["TSV Document File"] --> Parser["Document Parser"]
    Parser --> Batches["Document Batches"]
    Batches --> Encoder["ModelInference.docFromText()"]
    Encoder --> Embeddings["Document Embeddings"]
    Embeddings --> Serializer["Pickle Serializer"]
    Serializer --> PKL["Embeddings File (.pkl)"]
```

Sources: [batch_dense_retrieval_colbert.py:49-72](), [batch_dense_retrieval_colbert.py:87-104]()

### Query Processing and Retrieval

For retrieving relevant documents based on user queries:

```mermaid
flowchart TD
    Queries["Query File"] --> QueryParser["Query Parser"]
    PKL["Document Embeddings (.pkl)"] --> EmbeddingLoader["Embedding Loader"]
    
    QueryParser --> QBatch["Query Batch"]
    EmbeddingLoader --> DocVecs["Document Vectors"]
    
    QBatch --> Retriever["DenseRetriever"]
    DocVecs --> Retriever
    
    Retriever --> TopDocs["Top Documents"]
    TopDocs --> Validator["Result Validator"]
    Validator --> Metrics["Retrieval Metrics"]
```

Sources: [batch_dense_retrieval_colbert.py:106-135]()

## Integration with P-tuning v2

ColBERT's integration with P-tuning v2 leverages parameter-efficient tuning, which allows efficient adaptation of the model to specific domains and topics while freezing most of the original model parameters. This integration enables:

1. **Efficient domain adaptation**: Adapting ColBERT to new domains without re-training the entire model
2. **Parameter-efficient fine-tuning**: Using P-tuning v2 to update only a small subset of parameters
3. **Cross-domain retrieval**: Improving retrieval performance across different topics

The command-line interface provides options for specifying the tuning method, including P-tuning v2, BitFit, and traditional fine-tuning.

Sources: [batch_dense_retrieval_colbert.py:139-166]()

## Batch Processing and Evaluation

The system supports batch processing of multiple topics:

1. Load a list of topics to evaluate
2. For each topic:
   - Load documents and queries
   - Generate embeddings for documents
   - Process queries and retrieve relevant documents
   - Calculate retrieval metrics
3. Compute and report average performance across all topics

Results are stored in a JSON file containing per-topic retrieval performance and the average score.

```mermaid
flowchart TD
    TopicList["Topic List"] --> TopicIterator["Topic Iterator"]
    
    subgraph "Per Topic Processing"
        LoadData["Load Topic Data"]
        EmbedDocs["Embed Documents"]
        ProcessQueries["Process Queries"]
        Evaluate["Evaluate Results"]
    end
    
    TopicIterator --> LoadData
    LoadData --> EmbedDocs
    EmbedDocs --> ProcessQueries
    ProcessQueries --> Evaluate
    Evaluate --> Results["Topic Results"]
    
    Results --> Aggregator["Result Aggregator"]
    Aggregator --> FinalResults["Final Results JSON"]
```

Sources: [batch_dense_retrieval_colbert.py:171-193]()

## Command-Line Interface

The system provides a comprehensive command-line interface with options for:

- Encoder parameters (model type, configuration)
- Tokenizer parameters
- Tuning parameters (including P-tuning v2 specific options)
- Batch size and processing settings
- Input/output file paths
- Evaluation settings

Sources: [batch_dense_retrieval_colbert.py:139-166]()

---

# Page: PT-Retrieval Evaluation

# PT-Retrieval Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PT-Retrieval/README.md](PT-Retrieval/README.md)
- [PT-Retrieval/colbert/colbert/retrieve.py](PT-Retrieval/colbert/colbert/retrieve.py)
- [PT-Retrieval/colbert/colbert/test.py](PT-Retrieval/colbert/colbert/test.py)

</details>



## Purpose and Scope

This document explains how to evaluate neural text retrievers using the PT-Retrieval framework. It covers evaluation procedures for both Dense Passage Retrieval (DPR) and ColBERT models across multiple datasets, metrics calculation, and batch evaluation capabilities. For information about the overall PT-Retrieval architecture, see [PT-Retrieval Architecture](#4.1), and for ColBERT integration details, see [ColBERT Integration](#4.2).

## Evaluation Overview

PT-Retrieval supports evaluation of parameter-efficient tuning methods on neural retrievers across multiple datasets to assess generalization capabilities, retrieval accuracy, and calibration quality.

```mermaid
flowchart TD
    subgraph "PT-Retrieval Evaluation System"
        Datasets[/"Datasets"/] --> Eval["Evaluation Process"]
        Models[/"Neural Retrievers"/] --> Eval
        
        Eval --> Metrics["Metrics Calculation"]
        Metrics --> Results[/"Evaluation Results"/]
        
        subgraph "Evaluation Types"
            OpenQA["OpenQA Evaluation"]
            BEIR["BEIR Evaluation"]
            OAGQA["OAG-QA Evaluation"]
            Calib["Calibration Analysis"]
        end
        
        Eval --> OpenQA & BEIR & OAGQA & Calib
    end
```

Sources: [PT-Retrieval/README.md:109-123]()

## Supported Datasets

PT-Retrieval supports evaluation on three major dataset categories:

| Dataset Type | Description | Size | Characteristics |
|--------------|-------------|------|-----------------|
| OpenQA | Open-domain question answering datasets (NQ, TriviaQA, WebQ, CuratedTrec) | Varies by dataset | Question-answer pairs with Wikipedia passages |
| BEIR | Benchmark collection of 15 diverse IR datasets | Varies (download automatically) | Cross-domain evaluation benchmark |
| OAG-QA | Scientific domain retrieval dataset | 17,948 queries across 87 topics | Topic-specific passage retrieval |

Sources: [PT-Retrieval/README.md:29-67]()

## Evaluation Process

The evaluation process differs depending on the neural retriever model (DPR or ColBERT) and the target dataset:

```mermaid
flowchart TD
    Start["Start Evaluation"] --> SelectModel{"Select Model"}
    
    SelectModel -->|"DPR"| SelectDataDPR{"Select Dataset"}
    SelectModel -->|"ColBERT"| SelectDataColBERT{"Select Dataset"}
    
    SelectDataDPR -->|"OpenQA"| OpenQASteps["1. Generate Wiki Embeddings
    2. Retrieve & Calculate Accuracy"]
    
    SelectDataDPR -->|"BEIR"| BEIREvDPR["Run BEIR Evaluation Script"]
    
    SelectDataDPR -->|"OAG-QA"| OAGQAEvDPR["Run Topic-specific Evaluation"]
    
    SelectDataColBERT -->|"BEIR"| BEIREvColBERT["Run ColBERT BEIR Evaluation"]
    
    OpenQASteps & BEIREvDPR & OAGQAEvDPR & BEIREvColBERT --> Results["Generate Metrics & Results"]
    
    Results --> Optional{"Optional Analysis"}
    Optional -->|"Yes"| Calibration["Run Calibration Analysis"]
    Optional -->|"No"| End["End Evaluation"]
    
    Calibration --> End
```

Sources: [PT-Retrieval/README.md:109-187]()

## DPR Evaluation

### OpenQA Evaluation

Evaluating DPR on OpenQA datasets involves a two-step process:

1. **Generate Document Embeddings**: First, generate representation vectors for the entire document corpus.
2. **Retrieve and Evaluate**: Then retrieve documents for queries and calculate top-k retrieval accuracy.

```mermaid
sequenceDiagram
    participant User
    participant Script as "Evaluation Scripts"
    participant DPR as "DPR Model"
    participant Corpus as "Document Corpus"
    participant Metrics as "Metrics Calculator"
    
    User->>Script: Run generate_wiki_embeddings.sh
    Script->>DPR: Load model checkpoint
    DPR->>Corpus: Process documents
    DPR->>Script: Return document embeddings
    
    User->>Script: Run evaluate_on_openqa.sh
    Note over Script: Specify dataset and top-k
    Script->>DPR: Load model & document embeddings
    Script->>DPR: Process queries
    DPR->>Metrics: Retrieve top-k documents
    Metrics->>User: Report retrieval accuracy
```

Sources: [PT-Retrieval/README.md:114-127]()

### BEIR Evaluation

BEIR evaluation is more straightforward and can be performed using a single script:

```bash
bash eval_scripts/evaluate_on_beir.sh $dataset
```

Where `$dataset` is one of the 15 BEIR benchmark datasets.

Sources: [PT-Retrieval/README.md:129-137]()

### OAG-QA Evaluation

OAG-QA evaluation can be performed for individual topics or as a batch:

```bash
bash eval_scripts/evaluate_on_oagqa.sh $topic $top-k
```

For batch evaluation across all topics:

```bash
bash oagqa_eval_scripts/batch_evaluate_ptv2_dpr_on_oagqa.sh
```

Sources: [PT-Retrieval/README.md:139-146](), [PT-Retrieval/README.md:182-191]()

## ColBERT Evaluation

ColBERT evaluation is implemented for BEIR datasets and OAG-QA:

```mermaid
classDiagram
    class RetrieveModule {
        +retrieve(args)
        +batch_retrieve(args)
    }
    
    class EvaluationModule {
        +evaluate(args)
        +evaluate_recall(qrels, queries, topK_pids)
    }
    
    class BEIRColBERTEval {
        +evaluate_on_beir.sh
    }
    
    class OAGQAColBERTEval {
        +batch_evaluate_ptv2_colbert_on_oagqa.sh
        +batch_evaluate_ft_colbert_on_oagqa.sh
    }
    
    RetrieveModule --> BEIRColBERTEval: uses
    EvaluationModule --> BEIRColBERTEval: uses
    RetrieveModule --> OAGQAColBERTEval: uses
    EvaluationModule --> OAGQAColBERTEval: uses
```

Sources: [PT-Retrieval/colbert/colbert/retrieve.py:1-58](), [PT-Retrieval/colbert/colbert/test.py:1-50](), [PT-Retrieval/README.md:147-156]()

### Running ColBERT Evaluation

To evaluate ColBERT on BEIR datasets:

```bash
cd colbert
bash scripts/evalute_on_beir.sh $dataset
```

For batch evaluation on OAG-QA:

```bash
bash oagqa_eval_scripts/batch_evaluate_ptv2_colbert_on_oagqa.sh
```

Sources: [PT-Retrieval/README.md:147-156](), [PT-Retrieval/README.md:182-191]()

## Calibration Evaluation

PT-Retrieval includes calibration evaluation to assess how well-calibrated the retrievers' confidence scores are. This is particularly important for real-world applications where confidence estimation is crucial.

```mermaid
flowchart TD
    Start["Start Calibration Analysis"] --> SelectDataset{"Select Dataset"}
    
    SelectDataset -->|"OpenQA"| OpenQACalib["Run calibration_on_openqa.sh"]
    SelectDataset -->|"BEIR"| BEIRCalib["Run calibration_on_beir.sh"]
    
    OpenQACalib & BEIRCalib --> Results["Generate:
    1. Calibration Curves
    2. Expected Calibration Error (ECE)"]
    
    Results --> End["End Calibration Analysis"]
```

To run calibration analysis:

For OpenQA:
```bash
bash calibration_on_openqa.sh $dataset
```

For BEIR:
```bash
bash eval_scripts/calibration_on_beir.sh $dataset
```

Sources: [PT-Retrieval/README.md:160-177]()

## Evaluation Metrics

PT-Retrieval evaluation employs several standard information retrieval metrics:

| Metric | Description | Use Case |
|--------|-------------|----------|
| Top-k Accuracy | Percentage of queries with relevant documents in top-k results | All datasets |
| Recall@k | Percentage of relevant documents retrieved in top-k | All datasets |
| nDCG@k | Normalized Discounted Cumulative Gain | BEIR, OAG-QA |
| MAP | Mean Average Precision | BEIR, OAG-QA |
| ECE | Expected Calibration Error | Calibration analysis |

Sources: [PT-Retrieval/README.md:109-177]()

## Using Pre-trained Checkpoints for Evaluation

For reproducibility, PT-Retrieval provides pre-trained checkpoints for both DPR and ColBERT:

| Model Type | P-tuning v2 | Fine-tune |
|------------|-------------|-----------|
| DPR | [Link provided in README] | [Link provided in README] |
| ColBERT | [Link provided in README] | [Link provided in README] |

To use these checkpoints, modify the `--model_file` parameter in the evaluation scripts:

```bash
--model_file ./checkpoints/$filename/$checkpoint
```

Sources: [PT-Retrieval/README.md:98-106]()

## Batch Evaluation on OAG-QA

PT-Retrieval includes scripts for batch evaluation across all domains and topics in OAG-QA:

```mermaid
graph LR
    subgraph "OAG-QA Batch Evaluation"
        direction LR
        Scripts["Batch Scripts"] --> DPR_PT["batch_evaluate_ptv2_dpr_on_oagqa.sh"]
        Scripts --> ColBERT_PT["batch_evaluate_ptv2_colbert_on_oagqa.sh"]
        Scripts --> DPR_FT["batch_evaluate_ft_dpr_on_oagqa.sh"]
        Scripts --> ColBERT_FT["batch_evaluate_ft_colbert_on_oagqa.sh"]
        
        DPR_PT & ColBERT_PT & DPR_FT & ColBERT_FT --> Results["Results Directory"]
    end
```

The evaluation results are stored in the `results` directory, organized by model type, tuning method, and topic.

Sources: [PT-Retrieval/README.md:182-191]()

## Summary

PT-Retrieval evaluation provides a comprehensive framework for assessing neural retrievers' performance across diverse datasets. The evaluation system supports both DPR and ColBERT architectures and various parameter-efficient tuning methods, enabling detailed analysis of generalization, retrieval accuracy, and calibration quality. By following the documented evaluation procedures, users can effectively measure and compare different retrieval approaches for various information retrieval tasks.

---

# Page: Training and Usage

# Training and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arguments.py](arguments.py)

</details>



This page provides comprehensive instructions on training models with P-tuning v2 and using them for inference. We cover training setup, execution of training scripts, hyperparameter configuration, and usage of trained models. For information about the model architecture and implementation details, see [Model Architecture](#2).

## Environment Setup

Before training with P-tuning v2, you need to set up the appropriate environment with the required dependencies.

```mermaid
flowchart LR
    subgraph "Environment Setup Process"
        A["Create Conda Environment"] --> B["Install PyTorch"]
        B --> C["Install Requirements"]
    end
    A -->|"conda create -n pt2 python=3.8.5"| A1["Python 3.8.5 Environment"]
    B -->|"conda install pytorch==1.7.1"| B1["PyTorch 1.7.1"]
    C -->|"pip install -r requirements.txt"| C1["Dependencies"]
```

1. Create a conda environment:
   ```bash
   conda create -n pt2 python=3.8.5
   conda activate pt2
   ```

2. Install PyTorch:
   ```bash
   conda install -n pt2 pytorch==1.7.1 torchvision==0.8.2 torchaudio==0.7.2 cudatoolkit=11.0 -c pytorch
   ```

3. Install other dependencies:
   ```bash
   pip install -r requirements.txt
   ```

Sources: [README.md:36-54]()

## Data Preparation

P-tuning v2 supports various NLP tasks with corresponding datasets.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Dataset Selection"] --> B{"Source?"}
        B -->|"SuperGLUE, SQuAD"| C["HuggingFace Datasets API"]
        B -->|"Sequence Tagging"| D["Download Pre-packaged Data"]
        D --> E["Extract to Project Root"]
    end
```

- For SuperGLUE and SQuAD datasets: These are automatically downloaded via Huggingface Datasets API.
- For sequence tagging datasets (NER, SRL): Download the pre-packaged data from the [provided link](https://zenodo.org/record/6318701/files/P-tuning-v2_data.tar.gz?download=1) and extract it to the project root.

Sources: [README.md:56-62]()

## Training Process

The training process for P-tuning v2 involves executing training scripts with appropriate arguments to configure the model, data, and training parameters.

```mermaid
flowchart LR
    subgraph "P-tuning v2 Training Process"
        A["Training Script"] --> B["Argument Parsing"]
        B --> C["Data Loading"]
        C --> D["Model Initialization"]
        D --> E["P-tuning v2 Configuration"]
        E --> F["Training Loop"]
        F --> G["Model Evaluation"]
        G --> H["Result Saving"]
    end
    A --> |"bash run_script/run_rte_roberta.sh"| A1["Task-Specific Script"]
    B --> |"HfArgumentParser"| B1["ModelArguments, DataTrainingArguments"]
    E --> |"prefix=True, pre_seq_len"| E1["PrefixEncoder"]
```

To start training, run one of the provided scripts in the `run_script` directory. For example:

```bash
bash run_script/run_rte_roberta.sh
```

These scripts set task-specific hyperparameters and invoke the appropriate training code.

Sources: [README.md:63-68](), [arguments.py:187-193]()

## Key Training Arguments

P-tuning v2 uses several argument classes to configure the training process:

### Model Arguments

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
        +config_name: Optional[str]
        +tokenizer_name: Optional[str]
        +cache_dir: Optional[str]
        +prefix: bool
        +prompt: bool
        +pre_seq_len: int
        +prefix_projection: bool
        +prefix_hidden_size: int
    }
    note for ModelArguments "P-tuning v2 specific arguments:\n- prefix: Whether to use P-tuning v2\n- pre_seq_len: Length of prompt\n- prefix_projection: Use MLP head"
```

Key P-tuning v2 specific arguments:
- `prefix`: Set to `True` to enable P-tuning v2 (deep prompt tuning)
- `prompt`: Set to `True` to enable prompt tuning
- `pre_seq_len`: Length of the prompt tokens
- `prefix_projection`: Whether to use a projection MLP on prefix embeddings
- `prefix_hidden_size`: Hidden size of prefix projection MLP

### Data Training Arguments

```mermaid
classDiagram
    class DataTrainingArguments {
        +task_name: str
        +dataset_name: str
        +max_seq_length: int
        +pad_to_max_length: bool
        +max_train_samples: Optional[int]
        +max_eval_samples: Optional[int]
        +max_predict_samples: Optional[int]
        +template_id: Optional[int]
    }
    note for DataTrainingArguments "Contains arguments for\ndataset configuration"
```

Key data configuration arguments:
- `task_name`: The NLP task (e.g., "rte", "boolq", "ner")
- `dataset_name`: The dataset to use
- `max_seq_length`: Maximum sequence length for inputs
- `template_id`: Template ID for prompt construction

Sources: [arguments.py:12-91](), [arguments.py:92-161]()

## Example Training Commands

Here are examples of training commands for different tasks:

### SuperGLUE Tasks

For RTE task with RoBERTa model:

```bash
python run.py \
    --model_name_or_path roberta-large \
    --task_name rte \
    --dataset_name super_glue \
    --do_train \
    --do_eval \
    --max_seq_length 128 \
    --per_device_train_batch_size 32 \
    --learning_rate 1e-3 \
    --num_train_epochs 100 \
    --pre_seq_len 16 \
    --prefix \
    --output_dir ./saves/rte-roberta
```

### Named Entity Recognition (NER)

For CoNLL03 NER task with RoBERTa model:

```bash
python run.py \
    --model_name_or_path roberta-large \
    --task_name ner \
    --dataset_name conll03 \
    --do_train \
    --do_eval \
    --max_seq_length 128 \
    --per_device_train_batch_size 32 \
    --learning_rate 1e-3 \
    --num_train_epochs 30 \
    --pre_seq_len 32 \
    --prefix \
    --output_dir ./saves/conll03-roberta
```

Sources: [README.md:63-90]()

## Hyperparameter Selection

Optimal hyperparameter settings can vary based on your hardware environment and software versions. The project provides scripts for hyperparameter searching.

```mermaid
flowchart TD
    subgraph "Hyperparameter Search Process"
        A["Run Search Script"] --> B["Parallel Training Runs"]
        B --> C["Result Collection"]
        C --> D["Find Optimal Configuration"]
    end
    A -->|"search_script/*"| A1["Task-Specific Search"]
    C -->|"search.py"| C1["Automated Result Collection"]
```

To find optimal hyperparameters:

1. Run the hyperparameter search scripts provided in the `search_script` directory
2. Collect and analyze results using the `search.py` script
3. Choose the best hyperparameters based on validation performance

Important hyperparameters to tune:
- `pre_seq_len`: Length of prompt tokens (typically 16-128)
- `learning_rate`: Learning rate (typically 1e-2 to 1e-4)
- `prefix_hidden_size`: Size of prompt encoder hidden layer (if using projection)

Sources: [README.md:24-34]()

## Reproducing Results

The repository provides detailed information on reproducing the results reported in the P-tuning v2 paper.

```mermaid
table
    thead
        tr
            th "Model"
            th "Task"
            th "Result"
            th "Total Epochs"
            th "Best Epoch"
    tbody
        tr
            td "RoBERTa-large"
            td "BoolQ"
            td "84.0"
            td "100"
            td "86"
        tr
            td "RoBERTa-large"
            td "COPA"
            td "92.0"
            td "120"
            td "78"
        tr
            td "RoBERTa-large"
            td "RTE"
            td "86.6"
            td "100"
            td "65"
        tr
            td "RoBERTa-large"
            td "CoNLL03"
            td "91.8"
            td "30"
            td "28"
```

For each task and model, the README provides the expected performance, total training epochs, and the best epoch where the model reaches peak performance. This can help validate your training process and results.

Sources: [README.md:70-90]()

## P-tuning v2 Training Workflow

The following diagram shows the end-to-end workflow for training a model with P-tuning v2:

```mermaid
graph TD
    subgraph "P-tuning v2 Training Workflow"
        A["Input Data"] --> B["Data Preprocessing"]
        B --> C["Tokenization"]
        C --> D["Model Setup"]
        
        D --> E["Load Pre-trained Model"]
        D --> F["Initialize PrefixEncoder"]
        
        E --> G["Freeze Pre-trained Parameters"]
        F --> H["Initialize Trainable Prompt Embeddings"]
        
        G --> I["Training Loop"]
        H --> I
        
        I --> J["Forward Pass"]
        J --> K["Loss Calculation"]
        K --> L["Backward Pass"]
        L --> M["Update PrefixEncoder Only"]
        M --> I
        
        I --> N["Model Evaluation"]
        N --> O["Save Best Model"]
    end
    
    F --> |"pre_seq_len, prefix_hidden_size"| F1["Configure Prompt Size"]
    I --> |"num_train_epochs"| I1["Train for Specified Epochs"]
    N --> |"eval_metric"| N1["Track Performance Metric"]
```

This workflow highlights that:
1. The pre-trained model parameters are frozen
2. Only the parameters of the `PrefixEncoder` are updated during training
3. The continuous prompts are added to each layer of the model
4. The model is evaluated periodically to track performance

Sources: [README.md:14-15](), [arguments.py:125-154]()

## Using Trained Models for Inference

Once trained, P-tuning v2 models can be used for inference similar to standard models, but with the added prompt parameters.

```mermaid
flowchart LR
    subgraph "Inference Process"
        A["Load Saved Model"] --> B["Prepare Input"]
        B --> C["Model Forward Pass"]
        C --> D["Process Predictions"]
    end
    A --> |"from_pretrained()"| A1["Load Model + Prompt Parameters"]
    B --> |"tokenize()"| B1["Tokenized Input"]
    C --> |"get_prompt() + forward()"| C1["Generate Predictions Using Prompts"]
```

To use a trained P-tuning v2 model:

1. Load the model from the saved checkpoint
2. Set the model to evaluation mode
3. Prepare and tokenize the input
4. Run the model forward pass, which will automatically incorporate the trained prompts
5. Process the model's predictions

The key difference from standard fine-tuned models is that P-tuning v2 models contain both the original pre-trained parameters (which remain unchanged) and the trained prompt parameters (which were updated during training).

## Tips and Troubleshooting

- **Environment Sensitivity**: P-tuning v2 can be sensitive to the specific environment (hardware, package versions). If you're not achieving reported results, consider running hyperparameter search tailored to your setup.
  
- **Epoch Selection**: The best performing model often appears before the final training epoch. Always save checkpoints and select the best one based on validation performance.
  
- **Memory Usage**: For larger models, you may need to adjust batch size or use gradient accumulation steps to fit training into available GPU memory.
  
- **Performance Considerations**: P-tuning v2 achieves better performance on small/medium-sized models and sequence tagging tasks compared to standard prompt tuning approaches.

Sources: [README.md:21-34]()

## Conclusion

P-tuning v2 provides a parameter-efficient way to adapt pre-trained language models to downstream tasks. By following the training procedures outlined in this guide, you can leverage the power of deep prompt tuning across a variety of NLP tasks while updating only a small fraction of the model parameters.

For further details on the model architecture and implementation, refer to the [Model Architecture](#2) section. For task-specific adaptations, see the [Task Adaptations](#3) section.

---

# Page: Training Scripts

# Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arguments.py](arguments.py)

</details>



This page documents the available training scripts in the P-tuning v2 repository and explains how to use them. It covers the organization of scripts, command-line arguments, and workflow for training models with P-tuning v2. For information on hyperparameter optimization, see [Hyperparameter Search](#5.2), and for reproducing experimental results, see [Reproducing Results](#5.3).

## Overview of Training Scripts

The P-tuning v2 repository provides a collection of training scripts that facilitate the training of models using the P-tuning v2 method across various tasks and model architectures. These scripts handle dataset loading, model initialization with prefix tuning capabilities, training process management, and evaluation.

```mermaid
flowchart TD
    subgraph "Training Scripts System"
        RunScripts["run_script/ Directory"] --> |"Contains"| TaskScripts["Task-Specific Shell Scripts"]
        TaskScripts --> |"Executes"| PythonMain["Python Main Script"]
        PythonMain --> |"Uses"| ArgumentParser["Argument Parser"]
        
        ArgumentParser --> |"Parses"| ModelArgs["Model Arguments"]
        ArgumentParser --> |"Parses"| DataArgs["Data Arguments"]
        ArgumentParser --> |"Parses"| TrainingArgs["Training Arguments"]
        ArgumentParser --> |"Parses"| TaskArgs["Task-Specific Arguments"]
        
        PythonMain --> |"Loads"| Dataset["Dataset"]
        PythonMain --> |"Initializes"| ModelWithPrefix["Model with Prefix Tuning"]
        PythonMain --> |"Configures"| Trainer["Trainer"]
        
        Dataset --> Trainer
        ModelWithPrefix --> Trainer
        TrainingArgs --> Trainer
        
        Trainer --> |"Outputs"| TrainedModel["Trained Model"]
        Trainer --> |"Outputs"| EvalResults["Evaluation Results"]
    end
```

Sources: [README.md:63-68](), [arguments.py:187-193]()

## Script Organization

The training scripts in P-tuning v2 are organized hierarchically:

1. **Shell Scripts**: Located in the `run_script/` directory, these are task-specific shell scripts that set appropriate command-line arguments and execute the Python main script.
2. **Python Main Script**: The entry point that handles the training workflow.
3. **Argument Parser**: Defined in `arguments.py`, processes command-line parameters.

```mermaid
classDiagram
    class "Shell Script" {
        +Set environment variables
        +Configure command-line arguments
        +Execute Python script
    }
    
    class "Python Main Script" {
        +Parse arguments
        +Load dataset
        +Initialize model
        +Setup trainer
        +Train model
        +Evaluate results
    }
    
    class "ArgumentParser" {
        +ModelArguments
        +DataTrainingArguments
        +TrainingArguments
        +TaskSpecificArguments
    }
    
    "Shell Script" --> "Python Main Script" : executes
    "Python Main Script" --> "ArgumentParser" : uses
```

Sources: [README.md:64-68](), [arguments.py:11-186]()

## Command-line Arguments

The P-tuning v2 framework uses a structured argument system through the HuggingFace `HfArgumentParser` to define various configuration options for training. These arguments are organized into several categories:

### Model Arguments

Model arguments control the base model configuration and P-tuning v2 specific settings.

| Argument | Description | Default |
|----------|-------------|---------|
| `model_name_or_path` | Path or identifier of the pre-trained model | (Required) |
| `prefix` | Enable P-tuning v2 during training | `False` |
| `prompt` | Enable prompt tuning during training | `False` |
| `pre_seq_len` | Length of the continuous prompt | `4` |
| `prefix_projection` | Apply a two-layer MLP head over prefix embeddings | `False` |
| `prefix_hidden_size` | Hidden size of MLP projection head | `512` |
| `hidden_dropout_prob` | Dropout probability in the model | `0.1` |

### Data and Task Arguments

These arguments specify the task, dataset, and data processing configurations.

| Argument | Description | Default |
|----------|-------------|---------|
| `task_name` | Name of the task (e.g., sequence classification, token classification) | (Required) |
| `dataset_name` | Name of the dataset to use | (Required) |
| `max_seq_length` | Maximum input sequence length after tokenization | `128` |
| `max_train_samples` | Limit number of training examples (for debugging) | `None` |
| `max_eval_samples` | Limit number of evaluation examples | `None` |
| `max_predict_samples` | Limit number of prediction examples | `None` |

### Training Arguments

These leverage HuggingFace's `TrainingArguments` class for configuring the training process.

| Argument | Description | Example Value |
|----------|-------------|---------------|
| `output_dir` | Directory to save model and results | `./results` |
| `per_device_train_batch_size` | Batch size per GPU/TPU for training | `8` |
| `per_device_eval_batch_size` | Batch size per GPU/TPU for evaluation | `8` |
| `learning_rate` | Initial learning rate | `5e-5` |
| `num_train_epochs` | Number of training epochs | `3.0` |
| `save_strategy` | When to save checkpoints | `"steps"` |

Sources: [arguments.py:12-186]()

## Running Training Scripts

### Basic Usage Pattern

Training scripts are executed by running the corresponding shell script in the `run_script/` directory:

```bash
bash run_script/run_task_model.sh
```

For example, to train a RoBERTa model on the RTE task:

```bash
bash run_script/run_rte_roberta.sh
```

### Example Shell Script Structure

A typical training shell script configures the necessary parameters and executes the Python main script:

```
# Set environment variables
export TASK_NAME=rte
export MODEL_NAME=roberta-large

# Run the Python script with appropriate arguments
python main.py \
    --model_name_or_path $MODEL_NAME \
    --task_name $TASK_NAME \
    --dataset_name superglue \
    --dataset_config_name $TASK_NAME \
    --output_dir ./results/$TASK_NAME/ \
    --prefix \
    --pre_seq_len 16 \
    --hidden_dropout_prob 0.1 \
    --per_device_train_batch_size 16 \
    --learning_rate 1e-3 \
    --num_train_epochs 100 \
    --save_strategy epoch \
    --evaluation_strategy epoch
```

Sources: [README.md:64-68]()

## Training Workflow

The following diagram illustrates the overall training workflow when executing a training script:

```mermaid
sequenceDiagram
    participant User
    participant ShellScript as "Shell Script (run_script/)"
    participant PythonMain as "Python Main Script"
    participant Arguments as "arguments.py"
    participant DataProcessor as "Data Processor"
    participant ModelInitializer as "Model Initializer"
    participant PrefixEncoder as "PrefixEncoder"
    participant Trainer as "HF Trainer"
    
    User->>ShellScript: Execute script
    ShellScript->>PythonMain: Run with arguments
    PythonMain->>Arguments: Parse arguments
    Arguments->>PythonMain: Return parsed arguments
    
    PythonMain->>DataProcessor: Load and process dataset
    DataProcessor->>PythonMain: Return processed data
    
    PythonMain->>ModelInitializer: Initialize model
    ModelInitializer->>PrefixEncoder: Configure prefix tuning
    PrefixEncoder->>ModelInitializer: Return prefix-enabled model
    ModelInitializer->>PythonMain: Return initialized model
    
    PythonMain->>Trainer: Configure trainer
    Trainer->>Trainer: Train model
    Trainer->>Trainer: Evaluate model
    Trainer->>PythonMain: Return results and model
    PythonMain->>User: Save model and results
```

Sources: [README.md:63-68](), [arguments.py:187-193]()

## Parameter Configurations for Different Tasks

The repository provides pre-configured parameter settings for various tasks and models. The table below summarizes some of the recommended configurations based on the repository's documented results:

### RoBERTa-large Configuration Examples

| Task | Batch Size | Learning Rate | Epochs | Pre-sequence Length |
|------|------------|---------------|--------|---------------------|
| BoolQ | 16 | 1e-3 | 100 | 16 |
| COPA | 16 | 1e-3 | 120 | 16 |
| RTE | 16 | 1e-3 | 100 | 16 |
| SQuAD 1.1 | 8 | 1e-3 | 30 | 16 |
| CoNLL03 (NER) | 32 | 1e-3 | 30 | 16 |

### BERT-large Configuration Examples

| Task | Batch Size | Learning Rate | Epochs | Pre-sequence Length |
|------|------------|---------------|--------|---------------------|
| BoolQ | 16 | 1e-3 | 100 | 16 |
| RTE | 16 | 1e-3 | 60 | 16 |
| CoNLL04 | 32 | 1e-3 | 40 | 16 |

Sources: [README.md:73-87]()

## Data Flow During Training with P-tuning v2

This diagram illustrates how data flows through the system during training with P-tuning v2:

```mermaid
flowchart TD
    subgraph "P-tuning v2 Training Data Flow"
        Input["Input Data"] --> Tokenizer["Tokenizer"]
        Tokenizer --> ProcessedInput["Processed Input"]
        
        ProcessedInput --> |"input_ids"| Model["P-tuned Model"]
        ProcessedInput --> |"attention_mask"| Model
        ProcessedInput --> |"token_type_ids"| Model
        
        PrefixEncoderModule["PrefixEncoder Module"] --> |"Generate Prompt Embeddings"| Model
        
        Model --> |"Logits"| Loss["Loss Calculation"]
        ProcessedInput --> |"Labels"| Loss
        
        Loss --> Optimizer["Optimizer"]
        Optimizer --> |"Update Only"| PrefixEncoderModule
        
        Optimizer -.-> |"Frozen"| ModelParams["Pre-trained Model Parameters"]
        
        Model --> Metrics["Evaluation Metrics"]
    end
```

Sources: [README.md:14-15](), [arguments.py:125-130]()

## Key Points for Training

When training models with P-tuning v2, keep these important considerations in mind:

1. **Parameter Efficiency**: P-tuning v2 only trains a small number of continuous prompt parameters while keeping the pre-trained model frozen.

2. **Environment Sensitivity**: The README notes that the best hyperparameters can be sensitive to your server environment and package versions.

3. **Hyperparameter Tuning**: If you cannot achieve the reported results, hyperparameter search is recommended due to environmental differences.

4. **Hardware Requirements**: Experiments in the paper were conducted on NVIDIA DGX-A100 servers, but reimplementation was done on NVIDIA GeForce RTX 3090 (24G) GPUs.

5. **Activation of P-tuning v2**: Ensure the `--prefix` flag is set to enable P-tuning v2 during training.

Sources: [README.md:24-34](), [arguments.py:125-130]()

## Conclusion

The training scripts in P-tuning v2 provide a flexible and efficient way to train models using the P-tuning v2 approach. By modifying the shell scripts or command-line arguments, users can adapt the training process to different models, tasks, and hyperparameter configurations. The parameter-efficient nature of P-tuning v2 allows for effective fine-tuning with reduced computational requirements compared to traditional fine-tuning.

---

# Page: Hyperparameter Search

# Hyperparameter Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This document provides detailed guidance on performing hyperparameter search for P-tuning v2 to achieve optimal model performance. Effective hyperparameter tuning is crucial for maximizing the capabilities of continuous prompts in P-tuning v2. As noted in the repository documentation, hyperparameter values can be sensitive to server environment and package versions, making systematic search an essential part of implementation. For information about training scripts, see [Training Scripts](#5.1).

## Hyperparameter Search Infrastructure

P-tuning v2 provides dedicated tools for conducting systematic hyperparameter search:

```mermaid
flowchart TD
    A["search_script/"] --> B["Task-specific Search Scripts"]
    A --> C["Model-specific Search Scripts"]
    D["search.py"] --> E["Result Collection"]
    D --> F["Performance Analysis"]
    E --> G["Optimal Parameter Selection"]
    F --> G
    B --> H["Execution of Multiple Training Runs"]
    C --> H
    H --> E

    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

Sources: [README.md:32-34]()

## Key Hyperparameters for P-tuning v2

The performance of P-tuning v2 is affected by several key hyperparameters that should be optimized for each task and model combination:

```mermaid
flowchart TD
    subgraph "P-tuning v2 Hyperparameters"
        direction LR
        PH["PrefixEncoder Parameters"] 
        TH["Training Parameters"]
        OH["Optimization Parameters"]
        
        PH --> pre_seq_len["pre_seq_len\n(Prompt Length)"]
        PH --> hidden_dropout_prob["hidden_dropout_prob"]
        PH --> prefix_projection["prefix_projection"]
        PH --> prefix_hidden_size["prefix_hidden_size"]
        
        TH --> num_train_epochs["num_train_epochs"]
        TH --> per_device_train_batch_size["per_device_train_batch_size"]
        TH --> per_device_eval_batch_size["per_device_eval_batch_size"]
        
        OH --> learning_rate["learning_rate"]
        OH --> weight_decay["weight_decay"]
        OH --> warmup_steps["warmup_steps"]
        OH --> adam_beta1["adam_beta1"]
        OH --> adam_beta2["adam_beta2"]
        OH --> adam_epsilon["adam_epsilon"]
    end
```

Sources: [README.md:32-34]()

## Reference Hyperparameter Values

The repository provides reference values that worked well in the authors' experiments, which can serve as starting points:

### BERT-large Model

| Task | Total Epochs | Best Epoch | Result |
|------|--------------|------------|--------|
| BoolQ | 100 | 58 | 74.3 |
| COPA | 80 | 12 | 77.0 |
| RTE | 60 | 30 | 80.1 |
| WiC | 80 | 56 | 75.1 |
| WSC | 80 | 17 | 68.3 |
| CoNLL04 | 40 | 33 | 84.5 |
| OntoNotes 5.0 | 30 | 24 | 86.4 |
| CoNLL12 | 45 | 43 | 85.3 |

### RoBERTa-large Model

| Task | Total Epochs | Best Epoch | Result |
|------|--------------|------------|--------|
| BoolQ | 100 | 86 | 84.0 |
| COPA | 120 | 78 | 92.0 |
| RTE | 100 | 65 | 86.6 |
| WiC | 50 | 31 | 73.7 |
| WSC | 10 | 3 | 64.4 |
| CoNLL03 | 30 | 28 | 91.8 |
| CoNLL04 | 80 | 45 | 88.4 |
| OntoNotes 5.0 | 60 | 59 | 90.1 |
| CoNLL12 | 45 | 37 | 84.7 |
| CoNLL05 WSJ | 15 | 13 | 89.4 |
| CoNLL05 Brown | - | - | 83.9 |
| SQuAD 1.1 | 30 | 24 | 88.1/94.2 |
| SQuAD 2.0 | 10 | 9 | 81.3/84.7 |

Sources: [README.md:74-88]()

## Hyperparameter Search Workflow

The recommended workflow for conducting hyperparameter search in P-tuning v2:

```mermaid
flowchart LR
    A["Define Search Space"] --> B["Generate Configurations"]
    B --> C["Execute Search Scripts\n(search_script/)"]
    C --> D["Collect Results\n(search.py)"]
    D --> E["Analyze Performance"]
    E --> F["Select Optimal Parameters"]
    F --> G["Run Final Training"]

    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Sources: [README.md:32-34]()

## Common Hyperparameter Search Ranges

Based on general practices in prompt tuning methods, consider these typical search ranges:

| Hyperparameter | Common Search Range | Notes |
|----------------|---------------------|-------|
| pre_seq_len | [10, 20, 50, 100, 200] | Number of virtual tokens in prompt |
| learning_rate | [1e-5, 5e-5, 1e-4, 5e-4] | Larger values often work better for prompt-only tuning |
| num_train_epochs | Task-dependent (see reference tables) | Varies significantly by task |
| per_device_train_batch_size | [4, 8, 16, 32] | Constrained by GPU memory |
| weight_decay | [0.0, 0.01, 0.1] | Regularization strength |
| prefix_hidden_size | [128, 256, 512] | When using prefix projection |

Sources: [README.md:74-88]()

## Environment and Hardware Considerations

The repository documentation emphasizes that optimal hyperparameters can be sensitive to:

1. Server hardware (e.g., NVIDIA DGX-A100 vs. GeForce RTX 3090)
2. CUDA version (e.g., CUDA 11.1)
3. Package versions (PyTorch 1.7.1, etc.)

This means that the best hyperparameters reported in the paper may not be optimal for your specific environment, making hyperparameter search crucial.

Sources: [README.md:24-34]()

## Using search_script Directory

The `search_script` directory contains example scripts for systematically exploring hyperparameter combinations. These scripts:

1. Generate configurations with different hyperparameter values
2. Launch multiple training runs with these configurations
3. Log performance metrics for each configuration
4. Create a structured output for result analysis

Sources: [README.md:32-34]()

## Using search.py for Result Collection

The `search.py` script helps collect and analyze results from multiple hyperparameter search runs:

1. Parses log files from training runs
2. Extracts performance metrics for each configuration
3. Identifies the best-performing parameter combinations
4. Generates reports for analysis

Sources: [README.md:32-34]()

## Best Practices for Hyperparameter Search

1. **Start with Reference Values**: Use values from the tables in README.md as starting points
2. **Prioritize Key Parameters**: Focus initially on prompt length (`pre_seq_len`) and learning rate
3. **Task-Specific Tuning**: Adjust epoch count based on task complexity (classification vs. sequence tagging)
4. **Model-Specific Adaptation**: Different models (BERT vs. RoBERTa) may require different optimal values
5. **Environmental Adaptation**: Run hyperparameter search in your specific environment rather than relying solely on reported values
6. **Monitor Early Stopping**: Note the significant gap between total epochs and best epoch in reference tables

Sources: [README.md:32-34](), [README.md:74-88]()

## Hyperparameter Interaction Analysis

When analyzing search results, consider how hyperparameters interact with each other:

```mermaid
flowchart TD
    A["Hyperparameter\nInteractions"] --> B["pre_seq_len × learning_rate"]
    A --> C["learning_rate × num_train_epochs"]
    A --> D["batch_size × learning_rate"]
    A --> E["model_size × pre_seq_len"]
    
    B --> F["Optimize Together:\nLonger prompts may need\nlower learning rates"]
    C --> G["Early Stopping Strategy:\nHigher learning rates may\nrequire fewer epochs"]
    D --> H["Training Stability:\nLarger batches may allow\nhigher learning rates"]
    E --> I["Parameter Efficiency:\nLarger models may benefit\nfrom longer prompts"]

    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

Sources: [README.md:32-34]()

## Conclusion

Effective hyperparameter search is essential for maximizing the performance of P-tuning v2. The repository provides tools and reference values to guide this process, but due to environmental sensitivity, conducting systematic hyperparameter search in your specific environment is strongly recommended. Use the provided search scripts and tables of reference values as starting points, and adapt the search process based on your specific tasks, models, and computational resources.

Sources: [README.md:32-34](), [README.md:74-88]()

---

# Page: Reproducing Results

# Reproducing Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides precise instructions for reproducing the experimental results reported in the P-tuning v2 paper. It covers environment setup, data preparation, training procedures, and expected results. For information about training scripts, see [Training Scripts](#5.1). For details on hyperparameter optimization, see [Hyperparameter Search](#5.2).

## Environment Setup

The original experiments were conducted on NVIDIA DGX-A100 servers, while reimplementation used these specifications:

- Ubuntu servers with NVIDIA GeForce RTX 3090 (24G) GPUs
- CUDA 11.1
- Specific package versions (detailed below)

### Setup Instructions

```bash
# Create and activate conda environment
conda create -n pt2 python=3.8.5
conda activate pt2

# Install PyTorch
conda install -n pt2 pytorch==1.7.1 torchvision==0.8.2 torchaudio==0.7.2 cudatoolkit=11.0 -c pytorch

# Install other dependencies
pip install -r requirements.txt
```

Sources: [README.md:36-54]()

## Data Preparation

### SuperGLUE and SQuAD Datasets
These datasets are automatically downloaded through Huggingface Datasets APIs, which are integrated into the code.

### Sequence Tagging Datasets (NER, SRL)
1. Download the data package from: [Zenodo](https://zenodo.org/record/6318701/files/P-tuning-v2_data.tar.gz?download=1)
2. Unzip the package to the project root directory

Sources: [README.md:56-62]()

## Reproduction Process

### Training Workflow

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Data Preparation"]
    B --> C["Select Task & Model"]
    C --> D["Run Training Script"]
    D --> E["Evaluate Results"]
    E --> F{"Results Match Expected?"}
    F -->|"Yes"| G["Reproduction Successful"]
    F -->|"No"| H["Hyperparameter Tuning"]
    H --> D
```

To train a model, run the appropriate script from the `run_script` directory. For example:

```bash
bash run_script/run_rte_roberta.sh
```

Sources: [README.md:63-68]()

### Code Components and Training Script Relationship

```mermaid
flowchart LR
    subgraph "Models"
        BERT["BERT-large\n(BertPrefixForSequenceClassification)"]
        RoBERTa["RoBERTa-large\n(RobertaPrefixForSequenceClassification)"]
    end
    
    subgraph "Tasks"
        SG["SuperGLUE Tasks"]
        BoolQ["BoolQ\n(sequence_classification)"]
        COPA["COPA\n(multiple_choice)"]
        RTE["RTE\n(sequence_classification)"]
        WiC["WiC\n(sequence_classification)"]
        WSC["WSC\n(sequence_classification)"]
        
        NER["Named Entity Recognition\n(token_classification)"]
        CoNLL03["CoNLL03"]
        CoNLL04["CoNLL04"]
        OntoNotes["OntoNotes 5.0"]
        
        SRL["Semantic Role Labeling\n(token_classification)"]
        SRL_WSJ["CoNLL05 WSJ"]
        SRL_Brown["CoNLL05 Brown"]
        CoNLL12["CoNLL12"]
        
        QA["Question Answering"]
        SQuAD1["SQuAD 1.1"]
        SQuAD2["SQuAD 2.0"]
    end
    
    subgraph "Training Scripts"
        S_BoolQ["run_script/run_boolq_*.sh"]
        S_COPA["run_script/run_copa_*.sh"]
        S_RTE["run_script/run_rte_*.sh"]
        S_WiC["run_script/run_wic_*.sh"]
        S_WSC["run_script/run_wsc_*.sh"]
        S_NER["run_script/run_ner_*.sh"]
        S_SRL["run_script/run_srl_*.sh"]
        S_QA["run_script/run_qa_*.sh"]
    end
    
    BoolQ & COPA & RTE & WiC & WSC --- SG
    CoNLL03 & CoNLL04 & OntoNotes --- NER
    SRL_WSJ & SRL_Brown & CoNLL12 --- SRL
    SQuAD1 & SQuAD2 --- QA
    
    BoolQ --- S_BoolQ
    COPA --- S_COPA
    RTE --- S_RTE
    WiC --- S_WiC
    WSC --- S_WSC
    CoNLL03 & CoNLL04 & OntoNotes --- S_NER
    SRL_WSJ & SRL_Brown & CoNLL12 --- S_SRL
    SQuAD1 & SQuAD2 --- S_QA
    
    BERT & RoBERTa --- S_BoolQ & S_COPA & S_RTE & S_WiC & S_WSC & S_NER & S_SRL & S_QA
```

Sources: [README.md:70-90]()

## Expected Results

### BERT-large Results

| Task/Dataset | Performance | Total Epochs | Best Epoch |
|--------------|-------------|--------------|------------|
| BoolQ | 74.3 | 100 | 58 |
| COPA | 77.0 | 80 | 12 |
| RTE | 80.1 | 60 | 30 |
| WiC | 75.1 | 80 | 56 |
| WSC | 68.3 | 80 | 17 |
| CoNLL04 | 84.5 | 40 | 33 |
| OntoNotes 5.0 | 86.4 | 30 | 24 |
| CoNLL12 | 85.3 | 45 | 43 |

Sources: [README.md:73-80]()

### RoBERTa-large Results

| Task/Dataset | Performance | Total Epochs | Best Epoch |
|--------------|-------------|--------------|------------|
| BoolQ | 84.0 | 100 | 86 |
| COPA | 92.0 | 120 | 78 |
| RTE | 86.6 | 100 | 65 |
| WiC | 73.7 | 50 | 31 |
| WSC | 64.4 | 10 | 3 |
| CoNLL03 | 91.8 | 30 | 28 |
| CoNLL04 | 88.4 | 80 | 45 |
| OntoNotes 5.0 | 90.1 | 60 | 59 |
| CoNLL12 | 84.7 | 45 | 37 |
| CoNLL05 WSJ | 89.4 | 15 | 13 |
| CoNLL05 Brown | 83.9 | - | - |
| SQuAD 1.1 | 88.1/94.2 | 30 | 24 |
| SQuAD 2.0 | 81.3/84.7 | 10 | 9 |

Sources: [README.md:81-88]()

## Hyperparameter Sensitivity

The README explicitly notes that "the best hyper-parameters can be sensitive to your server environment and package version." If you cannot achieve the reported results at the best epoch, there is likely an environmental mismatch requiring hyperparameter adjustments.

### Hyperparameter Search Process

```mermaid
flowchart TD
    A["Run Default Parameters"] --> B{"Results Match Expected?"}
    B -->|"Yes"| C["Reproduction Successful"]
    B -->|"No"| D["Hyperparameter Search"]
    D --> E["Modify search_script Files"]
    E --> F["Run Search Scripts"]
    F --> G["Collect Results with search.py"]
    G --> H["Identify Best Parameters"]
    H --> I["Re-run with Optimized Parameters"]
    I --> J{"Results Improved?"}
    J -->|"Yes"| C
    J -->|"No"| K["Further Environment Adjustment"]
```

The repository provides:
1. Example hyperparameter search scripts in the `search_script` directory
2. A result collection script (`search.py`) to analyze hyperparameter search results

Sources: [README.md:32-34](), [README.md:89-90]()

## Technical Implementation Details

```mermaid
flowchart TD
    subgraph "Reproduction System Components"
        ENV["Environment Setup\n(requirements.txt)"]
        Data["Data Preparation\n(Huggingface & Downloaded Files)"]
        Training["Training Scripts\n(run_script/*.sh)"]
        Evaluation["Result Evaluation"]
        HPO["Hyperparameter Optimization\n(search.py, search_script/*)"]
    end
    
    subgraph "Core Code Components"
        PrefixEncoder["PrefixEncoder Class"]
        BERT["BertPrefixForSequenceClassification"]
        RoBERTa["RobertaPrefixForSequenceClassification"]
        DeBERTa["DebertaPrefixForSequenceClassification"]
    end
    
    subgraph "Task Adaptations"
        SeqClass["sequence_classification.py"]
        TokenClass["token_classification.py"]
        QA["question_answering.py"]
        MultiChoice["multiple_choice.py"]
    end
    
    BERT & RoBERTa & DeBERTa --> PrefixEncoder
    Training --> BERT & RoBERTa & DeBERTa
    Training --> SeqClass & TokenClass & QA & MultiChoice
    Data --> Training
    ENV --> Training
    Training --> Evaluation
    Evaluation --> HPO
    HPO --> Training
```

Sources: [README.md:24-34]()

## Important Considerations

1. **Environmental Impact**: The best hyperparameters are sensitive to your server environment and package versions.

2. **Hyperparameter Search**: If results don't match expectations, conduct a hyperparameter search tailored to your environment.

3. **Epoch Selection**: Pay attention to the "Best Epoch" column in the results tables, as performance can vary significantly across training epochs.

4. **Model Size**: The results are specifically for BERT-large and RoBERTa-large. Different model sizes may require different hyperparameters.

Sources: [README.md:24-34](), [README.md:89-90]()

## Conclusion

By following these instructions, you should be able to reproduce the experimental results reported in the P-tuning v2 paper. Remember that environmental differences may necessitate hyperparameter adjustments to achieve comparable results.
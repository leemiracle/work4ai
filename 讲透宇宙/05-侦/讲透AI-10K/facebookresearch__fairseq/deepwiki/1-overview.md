<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fairseq · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/roberta/README.md](examples/roberta/README.md)
- [fairseq/data/encoders/fastbpe.py](fairseq/data/encoders/fastbpe.py)
- [fairseq/models/roberta/alignment_utils.py](fairseq/models/roberta/alignment_utils.py)
- [fairseq/models/roberta/hub_interface.py](fairseq/models/roberta/hub_interface.py)
- [fairseq/models/roberta/model.py](fairseq/models/roberta/model.py)
- [tests/test_roberta.py](tests/test_roberta.py)

</details>



Fairseq (Fair Sequence) is a sequence modeling toolkit developed by Facebook Research that allows researchers and developers to train custom models for translation, summarization, language modeling, and other text generation tasks. This document provides a high-level overview of the Fairseq framework, its architecture, key components, and capabilities.

For specific information about the Core Training System, see [Core Training System](#2). For details on specific model architectures, see [Model Architectures](#3).

## Purpose and Goals

Fairseq aims to provide:

1. A fast, extensible framework for sequence modeling research
2. Reference implementations of state-of-the-art papers
3. Easy-to-use training and generation tools
4. Efficient multi-GPU and distributed training support
5. High-performance inference on both CPU and GPU

The framework emphasizes both research flexibility and production-quality implementations, allowing researchers to quickly experiment with new ideas while providing optimized code for practical applications.

Sources: [README.md:15-17](), [README.md:122-136]()

## Core Capabilities

Fairseq provides the following key capabilities:

- **Multi-GPU training** on one machine or across multiple machines with data and model parallelism
- **Fast generation** on both CPU and GPU with multiple search algorithms:
  - Beam search
  - Diverse Beam Search
  - Sampling (unconstrained, top-k, top-p/nucleus)
  - Lexically constrained decoding
- **Gradient accumulation** for training with large mini-batches even on a single GPU
- **Mixed precision training** for faster training with less GPU memory
- **Extensible architecture** with support for custom models, criterions, tasks, optimizers, and learning rate schedulers
- **Flexible configuration** based on Hydra for combining code, command-line, and file-based configuration
- **Parameter and optimizer state sharding** for efficient memory usage
- **CPU offloading** for handling larger models

Sources: [README.md:122-136]()

## High-Level Architecture

Fairseq employs a modular architecture with clear separation of concerns between different components:

```mermaid
graph TD
    subgraph "Core Components"
        A["Trainer"] --- B["FairseqTask"]
        A --- C["Checkpointing"]
        A --- D["Optimizer"]
        A --- E["FairseqModel"]
        E --- F["EncoderDecoderModel"]
        E --- G["LanguageModel"]
        E --- H["MultiModel"]
    end
    
    subgraph "Data Management"
        I["Dictionary"] --- J["TokenizedDataset"]
        K["FairseqDataset"] --- L["LanguagePairDataset"]
        K --- M["MonolingualDataset"]
        K --- N["TokenBlockDataset"]
    end
    
    subgraph "Generation"
        O["SequenceGenerator"] --- P["BeamSearch"]
        O --- Q["Sampling"]
        O --- R["DiverseBeamSearch"]
        O --- S["LexicallyConstrainedSearch"]
    end
    
    subgraph "Configuration"
        T["Registry"] --- U["build_model"]
        T --- V["build_task"]
        T --- W["build_criterion"]
        T --- X["build_optimizer"]
    end
    
    subgraph "CLI Interface"
        Y["fairseq-train"]
        Z["fairseq-generate"]
        AA["fairseq-interactive"]
        AB["fairseq-eval-lm"]
        AC["fairseq-preprocess"]
    end
    
    Y --> A
    Y --> B
    Z --> O
    AC --> I
```

**Diagram: Core Components and Relationships**

The architecture enables a clear workflow from data preparation to model deployment, with each component designed to be extensible and customizable.

Sources: [README.md:15-17](), [README.md:122-136](), [fairseq/models/roberta/model.py:33-46]()

## System Workflow

The typical workflow in Fairseq follows these stages:

```mermaid
flowchart LR
    A["Raw Data"] --> B["fairseq-preprocess"]
    B --> C["Dictionary Files"]
    B --> D["Binarized Dataset"]
    
    C --> E["fairseq-train"]
    D --> E
    E --> F["Model Checkpoint"]
    
    F --> G["fairseq-generate / fairseq-interactive"]
    G --> H["Generated Output"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

**Diagram: Fairseq Data and Training Workflow**

This workflow illustrates how data flows through the system from raw text to processed output, utilizing Fairseq's command-line tools for each stage.

Sources: [README.md:183-192]()

## Core Abstractions

### Model Architecture

Fairseq organizes models in a hierarchical class structure to promote code reuse and standardization:

```mermaid
classDiagram
    BaseFairseqModel <|-- FairseqEncoderDecoderModel
    BaseFairseqModel <|-- FairseqEncoderModel
    BaseFairseqModel <|-- FairseqLanguageModel
    BaseFairseqModel <|-- FairseqMultiModel
    
    FairseqEncoderDecoderModel <|-- TransformerModel
    FairseqEncoderDecoderModel <|-- LSTMModel
    FairseqEncoderDecoderModel <|-- FConvModel
    
    FairseqEncoderModel <|-- RobertaModel
    FairseqEncoderModel <|-- Wav2Vec2Model
    
    class BaseFairseqModel {
        +forward()
        +get_normalized_probs()
        +upgrade_state_dict_named()
    }
    
    class FairseqEncoderDecoderModel {
        +encoder: FairseqEncoder
        +decoder: FairseqDecoder
        +forward()
    }
    
    class FairseqEncoderModel {
        +encoder: FairseqEncoder
        +forward()
    }
    
    class RobertaModel {
        +sentence_encoder: TransformerEncoder
        +lm_head: RobertaLMHead
        +register_classification_head()
    }
```

**Diagram: Model Class Hierarchy**

This hierarchy facilitates the implementation of different model architectures while sharing common functionality.

Sources: [fairseq/models/roberta/model.py:33-46](), [fairseq/models/roberta/model.py:536-626]()

### Component Registration System

Fairseq uses a registry pattern to manage and discover components such as models, tasks, criteria, optimizers, and learning rate schedulers:

```mermaid
graph TD
    A["Registry System"] --> B["MODEL_REGISTRY"]
    A --> C["TASK_REGISTRY"]
    A --> D["CRITERION_REGISTRY"]
    A --> E["OPTIMIZER_REGISTRY"]
    A --> F["LR_SCHEDULER_REGISTRY"]
    
    B --> G{"@register_model\ndecorater"}
    G --> H["RobertaModel"]
    
    C --> I{"@register_task\ndecorater"}
    I --> J["TranslationTask"]
    I --> K["LanguageModelingTask"]
    I --> L["MaskedLMTask"]
    
    M["Command Line Args"] --> N["build_model()"]
    N --> O["get_model_class()"]
    O --> P["MODEL_REGISTRY[arch]"]
    P --> H
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
    style M fill:white,stroke:black
    style N fill:white,stroke:black
    style O fill:white,stroke:black
    style P fill:white,stroke:black
```

**Diagram: Component Registration and Discovery**

The registry system allows Fairseq to be extended with new components without modifying the core codebase.

Sources: [fairseq/models/roberta/model.py:16-21](), [fairseq/models/roberta/model.py:33](), [tests/test_roberta.py:19]()

## Supported Models

Fairseq provides implementation of numerous state-of-the-art sequence modeling papers:

| Model Family | Examples | Key Features |
|--------------|----------|--------------|
| Transformer | RoBERTa, BART, XLM-R | Self-attention mechanism, encoder-decoder architecture |
| Convolutional | ConvSeq2Seq, Language Models | Convolutional neural networks for sequence modeling |
| LSTM | Seq2Seq with attention | Recurrent architectures for sequence tasks |
| LightConv/DynamicConv | - | Lightweight and dynamic convolutions |
| Speech Models | wav2vec, wav2vec2, MMS | Self-supervised speech representation learning |

Fairseq implements these models using a consistent API pattern, making it easy to swap architectures for experimentation.

Sources: [README.md:19-70]()

### RoBERTa as a Case Study

RoBERTa illustrates how models are implemented in the Fairseq framework:

```mermaid
graph TD
    A["RobertaModel\n@register_model('roberta')"] --> B["RobertaEncoder\nextends FairseqEncoder"]
    B --> C["TransformerEncoder\nsentence_encoder"]
    B --> D["RobertaLMHead\nlm_head"]
    A --> E["RobertaClassificationHead\nregistered via register_classification_head()"]
    
    F["RobertaHubInterface"] --> A
    F --> G["encode()\nBPE encoding"]
    F --> H["decode()\nBPE decoding"]
    F --> I["extract_features()\nmodel inference"]
    F --> J["fill_mask()\nmask token prediction"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
```

**Diagram: RoBERTa Model Structure**

This structure demonstrates how a specific model (RoBERTa) is organized within the Fairseq framework, with clear components for encoding, decoding, and inference.

Sources: [fairseq/models/roberta/model.py:33-468](), [fairseq/models/roberta/hub_interface.py:14-235]()

## Using Fairseq

Fairseq provides multiple ways to use its functionality:

### Command-Line Interface

The primary way to interact with Fairseq is through its command-line tools:

- `fairseq-preprocess`: Prepare data for training
- `fairseq-train`: Train a new model
- `fairseq-generate`: Generate from a trained model
- `fairseq-interactive`: Interactive generation
- `fairseq-eval-lm`: Evaluate a language model

### Python API (torch.hub)

Fairseq models can be loaded and used directly through PyTorch's hub interface:

```python
import torch
roberta = torch.hub.load('pytorch/fairseq', 'roberta.large')
roberta.eval()  # disable dropout for evaluation

# Extract features
tokens = roberta.encode('Hello world!')
features = roberta.extract_features(tokens)

# Generate from masked input
roberta.fill_mask('The first Star wars movie came out in <mask>', topk=3)
```

Sources: [README.md:139-144](), [examples/roberta/README.md:93-97](), [examples/roberta/README.md:111-117]()

### Requirements and Installation

To use Fairseq, you need:

- PyTorch version >= 1.10.0
- Python version >= 3.8
- For training, an NVIDIA GPU and NCCL
- Optional: NVIDIA's apex library for faster training
- Optional: PyArrow for large datasets

Installation is simple:

```bash
git clone https://github.com/pytorch/fairseq
cd fairseq
pip install --editable ./
```

Sources: [README.md:151-166]()

## Extension Points

Fairseq is designed to be extensible at various points:

1. **New Models**: Register a new model using the `@register_model` decorator
2. **New Tasks**: Register a new task using the `@register_task` decorator
3. **New Criteria**: Register a new loss function with `@register_criterion`
4. **New Optimizers**: Register a new optimizer with `@register_optimizer`
5. **New BPE Encoders**: Register a new encoding method with `@register_bpe`

This extensibility makes Fairseq well-suited for research, where rapid prototyping and experimentation with new ideas is essential.

Sources: [fairseq/models/roberta/model.py:33](), [fairseq/data/encoders/fastbpe.py:18](), [README.md:132]()

## Conclusion

Fairseq offers a powerful, extensible framework for sequence modeling research. Its modular design, extensive model support, and high-performance training and inference capabilities have made it a popular choice for both research and production systems in NLP and speech processing.

The subsequent sections of this wiki provide detailed information on specific components and use cases.

---


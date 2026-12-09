<!-- source: DeepWiki mcp.deepwiki.com · repo ucinlp/autoprompt · page 1 AutoPrompt Overview · fetched 2026-11-28 -->

# AutoPrompt Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AutoPrompt system, explaining its purpose, architecture, and core capabilities for automated prompt generation using gradient-guided search. AutoPrompt enables masked language models to perform diverse NLP tasks including sentiment analysis, natural language inference, fact retrieval, and relation extraction without traditional fine-tuning.

For specific implementation details of the core algorithm, see [Core AutoPrompt Algorithm](#4). For information about the interactive demonstration interface, see [Interactive Demo Application](#2). For data processing infrastructure details, see [Data Processing Infrastructure](#3).

**Sources:** [README.md:1-168]()

## What is AutoPrompt

AutoPrompt is an automated method that uses gradient-guided search to create prompts for natural language processing tasks. The system demonstrates that masked language models (MLMs) have an innate ability to perform complex reasoning tasks through carefully constructed prompts containing optimized "trigger tokens."

The core innovation is the automatic discovery of trigger tokens - special tokens that, when inserted into prompt templates, significantly improve model performance on downstream tasks. Instead of manually crafting prompts or fine-tuning entire models, AutoPrompt optimizes only these trigger tokens using gradient information from the language model.

### Core Concepts

**Prompt Templates**: Structured patterns like `<s> {sentence} [T] [T] [T] [P] . </s>` where `{sentence}` represents input text, `[T]` denotes trigger tokens to be optimized, and `[P]` marks the prediction position for the `[MASK]` token.

**Trigger Tokens**: Automatically discovered tokens (e.g., `[T]` positions) that guide the language model toward correct predictions. These are optimized through gradient-based search rather than manual selection.

**Label Mapping**: Associations between task labels and specific tokens in the model's vocabulary, such as `{"0": ["worse"], "1": ["wonderful"]}` for sentiment analysis.

**Sources:** [README.md:1-48]()

## System Architecture Overview

The AutoPrompt system consists of several interconnected components working together to enable automated prompt generation and evaluation:

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        StreamlitApp["Streamlit Demo App<br/>app/run.py"]
        CLI["Command Line Interface<br/>autoprompt.create_trigger"]
    end
    
    subgraph "Core Algorithm Engine"
        CreateTrigger["create_trigger.py<br/>Main Algorithm"]
        LabelSearch["label_search.py<br/>Label Token Discovery"]
        Utils["utils.py<br/>Data Processing"]
    end
    
    subgraph "Model Integration"
        HFModels["HuggingFace Models<br/>BERT, RoBERTa"]
        GradientStorage["GradientStorage<br/>Hook System"]
        PredictWrapper["PredictWrapper<br/>Model Interface"]
    end
    
    subgraph "Data Processing"
        TriggerTemplatizer["TriggerTemplatizer<br/>Template Processing"]
        Collator["Collator<br/>Batch Processing"]
        DataLoaders["Dataset Loaders<br/>TSV/JSONL"]
    end
    
    subgraph "Assets and Data"
        SST2["SST-2 Dataset<br/>app/assets/*.jsonl"]
        PregenPrompts["Pre-generated Prompts<br/>prompts/*.jsonl"]
        ConfigFiles["Configuration<br/>requirements.txt"]
    end
    
    StreamlitApp --> CreateTrigger
    StreamlitApp --> Utils
    CLI --> CreateTrigger
    CLI --> LabelSearch
    
    CreateTrigger --> Utils
    CreateTrigger --> HFModels
    LabelSearch --> HFModels
    
    Utils --> TriggerTemplatizer
    Utils --> Collator
    Utils --> DataLoaders
    
    HFModels --> GradientStorage
    HFModels --> PredictWrapper
    
    CreateTrigger --> SST2
    StreamlitApp --> SST2
    StreamlitApp --> PregenPrompts
```

**Sources:** [README.md:1-168](), [requirements.txt:1-12]()

### Core Algorithm Flow

```mermaid
graph TD
    subgraph "Data Preparation"
        InputData["Training Data<br/>SST-2, T-REx, SICK"]
        Template["Prompt Template<br/>'<s> {sentence} [T] [T] [T] [P] . </s>'"]
        LabelMap["Label Mapping<br/>{'0': ['worse'], '1': ['wonderful']}"]
    end
    
    subgraph "Template Processing"
        TriggerTemplatizer["TriggerTemplatizer<br/>apply_template()"]
        MaskGeneration["Mask Generation<br/>trigger_mask, predict_mask"]
        BatchCollation["Collator<br/>create_batch()"]
    end
    
    subgraph "Optimization Loop"
        InitializeTriggers["Initialize Triggers<br/>random_init()"]
        ForwardPass["Model Forward Pass<br/>HuggingFace Model"]
        GradientCompute["Gradient Computation<br/>GradientStorage.backward()"]
        CandidateGen["Candidate Generation<br/>HotFlip Attack"]
        CandidateEval["Evaluate Candidates<br/>accuracy_score()"]
        UpdateBest["Update Best Triggers<br/>replace_trigger_tokens()"]
    end
    
    subgraph "Output Generation"
        OptimizedTriggers["Optimized Trigger Tokens"]
        PerformanceMetrics["Performance Metrics<br/>Accuracy, Loss"]
        LAMAFormat["LAMA Format Output<br/>--print-lama"]
    end
    
    InputData --> TriggerTemplatizer
    Template --> TriggerTemplatizer
    LabelMap --> TriggerTemplatizer
    
    TriggerTemplatizer --> MaskGeneration
    MaskGeneration --> BatchCollation
    BatchCollation --> InitializeTriggers
    
    InitializeTriggers --> ForwardPass
    ForwardPass --> GradientCompute
    GradientCompute --> CandidateGen
    CandidateGen --> CandidateEval
    CandidateEval --> ForwardPass
    CandidateEval --> UpdateBest
    UpdateBest --> ForwardPass
    
    UpdateBest --> OptimizedTriggers
    CandidateEval --> PerformanceMetrics
    OptimizedTriggers --> LAMAFormat
```

**Sources:** [README.md:39-105]()

## Key Capabilities and Task Support

AutoPrompt supports four primary NLP task categories, each with specialized template patterns and optimization approaches:

| Task Type | Template Pattern | Key Modules | Example Usage |
|-----------|------------------|-------------|---------------|
| Sentiment Analysis | `<s> {sentence} [T] [T] [T] [P] . </s>` | `create_trigger.py` | SST-2 sentiment classification |
| Natural Language Inference | `<s> {sentence_A} [P] [T] [T] [T] [T] {sentence_B} </s>` | `create_trigger.py` | SICK entailment detection |
| Fact Retrieval | `<s> {sub_label} [T] [T] [T] [P] . </s>` | `create_trigger.py` with `--print-lama` | T-REx knowledge probing |
| Relation Extraction | `[CLS] {context} [SEP] {sub_label} [T] [T] [T] [P] . [SEP]` | `create_trigger.py` with `--use-ctx` | Context-aware relation prediction |

### Model Compatibility

The system integrates with HuggingFace Transformers and supports multiple pre-trained language models:

- **BERT models**: `bert-base-cased`, `bert-large-cased` with `[CLS]`/`[SEP]` tokens
- **RoBERTa models**: `roberta-base`, `roberta-large` with `<s>`/`</s>` tokens
- **Custom tokenization**: Automatic handling of model-specific vocabularies and special tokens

**Sources:** [README.md:50-105](), [requirements.txt:6-7]()

## Integration Points and Extensibility

### Command-Line Interface Integration

The system provides comprehensive CLI access through the `autoprompt.create_trigger` module with configurable parameters:

- `--template`: Prompt template specification
- `--label-map`: JSON mapping of labels to vocabulary tokens  
- `--num-cand`: Number of candidate tokens per optimization step
- `--iters`: Maximum optimization iterations
- `--model-name`: HuggingFace model identifier

### Interactive Demo Integration  

The Streamlit web application (`app/run.py`) provides a user-friendly interface for:
- Real-time parameter configuration
- Dataset upload and manual entry
- Live training progress visualization
- Interactive testing of discovered prompts

### External System Integration

**LAMA Evaluation Framework**: AutoPrompt integrates with the LAMA (Language Model Analysis) framework for standardized knowledge probing evaluation using the `--print-lama` flag.

**HuggingFace Ecosystem**: Full compatibility with HuggingFace tokenizers, models, and datasets through the `transformers` library integration.

**Sources:** [README.md:119-158]()

## Development and Deployment Environment

The AutoPrompt system is designed for flexible deployment across different environments:

### Dependency Management

The system requires specific versions of key dependencies managed through `requirements.txt`:
- `torch==1.4.0`: PyTorch deep learning framework
- `transformers==2.9.1`: HuggingFace model integration  
- `streamlit==0.79.0`: Interactive web application framework
- `spacy==2.2.0`: Natural language processing utilities

### Container Support

Docker containerization enables consistent deployment across environments with pre-configured dependencies and model access. For detailed setup instructions, see [Development Environment Setup](#7).

**Sources:** [requirements.txt:1-12]()

---


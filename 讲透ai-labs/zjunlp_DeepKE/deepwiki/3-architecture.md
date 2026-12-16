<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This document describes the overall architecture of DeepKE (Deep Knowledge Extraction), a comprehensive framework for knowledge extraction and knowledge graph construction. DeepKE provides a unified architecture for various knowledge extraction tasks including named entity recognition (NER), relation extraction (RE), attribute extraction (AE), and event extraction (EE). For specific task functionalities, see [Named Entity Recognition](#5.1), [Relation Extraction](#5.2), and [Attribute Extraction](#5.3).

## High-Level Architecture Overview

DeepKE implements a modular and extensible architecture that supports multiple knowledge extraction tasks across different scenarios, from standard supervised learning to few-shot learning, document-level processing, and multimodal extraction. Recently, large language model (LLM) capabilities have been integrated through DeepKE-LLM.

```mermaid
graph TB
    subgraph "DeepKE Framework"
        Core["Core Framework"]
        
        subgraph "Task Modules"
            NER["Named Entity Recognition"]
            RE["Relation Extraction"]
            AE["Attribute Extraction"]
            EE["Event Extraction"]
            Triple["Triple Extraction"]
            LLM_KE["LLM-based Knowledge Extraction"]
        end
        
        subgraph "Scenarios"
            Standard["Standard (Supervised)"]
            FewShot["Few-Shot"]
            Document["Document-level"]
            Multimodal["Multimodal"]
        end
        
        Core --> NER & RE & AE & EE & Triple & LLM_KE
        NER & RE & AE --> Standard & FewShot & Multimodal
        RE --> Document
        EE --> Standard
    end
```

Sources: [README.md:116-124](), [pics/architectures.png]()

## Key Components and Layers

DeepKE follows a three-tier architecture for each task and scenario, providing consistent interfaces and abstractions:

```mermaid
graph TB
    subgraph "DeepKE Component Architecture"
        subgraph "Data Layer"
            Tokenizer["Tokenizer"]
            Preprocessor["Preprocessor"]
            Loader["Data Loader"]
        end
        
        subgraph "Model Layer"
            Module["Module"]
            Encoder["Encoder"]
            Forwarder["Forwarder"]
        end
        
        subgraph "Core Layer"
            Training["Training"]
            Evaluation["Evaluation"]
            Prediction["Prediction"]
        end
        
        Data_Input[("Input Data")] --> Tokenizer --> Preprocessor --> Loader
        Loader --> Module --> Encoder --> Forwarder
        Forwarder --> Training & Evaluation & Prediction
        Training & Evaluation & Prediction --> Output[("Extraction Results")]
    end
```

Sources: [README.md:123-126](), [pics/architectures.png]()

### Data Layer

The data layer is responsible for preprocessing input text data and preparing it for model consumption:

- **Tokenizer**: Processes raw text into tokens, with support for different tokenization strategies depending on the language and model
- **Preprocessor**: Converts tokenized data into features suitable for model input, such as adding position encodings, entity markers, or converting tokens to IDs
- **Loader**: Loads data from files and creates appropriate dataset objects for training, validation, and testing

Sources: [src/deepke/relation_extraction/standard/tools/dataset.py](), [example/re/standard/conf/config.yaml]()

### Model Layer

The model layer contains the neural network models used for knowledge extraction:

- **Module**: Defines the core model architecture (CNN, RNN, Transformer, etc.)
- **Encoder**: Encodes input features into vector representations
- **Forwarder**: Implements the forward pass through the network

DeepKE supports a wide range of model architectures:

```mermaid
graph TB
    subgraph "Model Architectures"
        subgraph "Traditional Models"
            LSTM["BiLSTM-CRF"]
            CNN["CNN/PCNN"]
            RNN["RNN"]
            Capsule["Capsule Network"]
            GCN["Graph Convolutional Network"]
            W2NER["W2NER (AAAI'22)"]
        end
        
        subgraph "Pre-trained Language Models"
            BERT["BERT/RoBERTa"]
            BART["BART/mBART"]
            MT5["MT5"]
        end
        
        subgraph "Large Language Models"
            LLaMA["LLaMA Series"]
            ChatGLM["ChatGLM"]
            MOSS["MOSS"]
            Baichuan["Baichuan"]
            GPT["GPT Series"]
            Qwen["Qwen"]
            Zhixi["Zhixi (KnowLM)"]
        end
    end
```

Sources: [example/re/standard/run.py:34-42](), [example/ae/standard/run.py:35-42](), [README.md:33-36](), [example/llm/README.md:36-58]()

### Core Layer

The core layer handles model training, evaluation, and prediction:

- **Training**: Implements the training loop, loss calculation, and optimization
- **Evaluation**: Evaluates model performance on validation data
- **Prediction**: Uses trained models to make predictions on new data

Sources: [example/re/standard/run.py](), [example/ner/standard/run_bert.py](), [example/ae/standard/run.py]()

## Configuration System

DeepKE uses Hydra for configuration management, allowing for flexible and modular configuration of different components:

```mermaid
graph LR
    subgraph "Configuration System"
        MainConfig["config.yaml"] --> PreprocessConfig["preprocess.yaml"]
        MainConfig --> TrainConfig["train.yaml"] 
        MainConfig --> EmbeddingConfig["embedding.yaml"]
        MainConfig --> ModelConfig["model/*.yaml"]
        MainConfig --> PredictConfig["predict.yaml"]
    end
```

The configuration system enables:
- Separation of concerns (data processing, training, model architecture)
- Easy parameter tuning without code changes
- Composition of different configurations for different experiments

Sources: [example/re/standard/conf/config.yaml](), [example/re/standard/conf/train.yaml]()

## Workflow and Data Flow

The overall workflow in DeepKE follows a standard machine learning pipeline:

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.py"
    participant Config as "Configuration System"
    participant DataModule as "Data Module"
    participant ModelModule as "Model Module"
    participant TrainingModule as "Training Module"
    participant Evaluator as "Evaluator"
    
    User->>RunScript: Execute with parameters
    RunScript->>Config: Load configuration
    RunScript->>DataModule: Preprocess data
    DataModule->>DataModule: Tokenize
    DataModule->>DataModule: Create features
    DataModule->>ModelModule: Feed data
    RunScript->>ModelModule: Initialize model
    ModelModule->>TrainingModule: Train model
    TrainingModule->>Evaluator: Evaluate on validation
    Evaluator->>TrainingModule: Return metrics
    TrainingModule->>User: Return trained model
```

For prediction, a separate workflow is used:

```mermaid
sequenceDiagram
    participant User
    participant PredictScript as "predict.py"
    participant Config as "Configuration System"
    participant DataModule as "Data Module"
    participant ModelModule as "Model Module"
    participant OutputProcessor as "Output Processor"
    
    User->>PredictScript: Submit input text
    PredictScript->>Config: Load configuration
    PredictScript->>ModelModule: Load trained model
    PredictScript->>DataModule: Preprocess input
    DataModule->>ModelModule: Feed processed input
    ModelModule->>OutputProcessor: Generate predictions
    OutputProcessor->>User: Return structured output
```

Sources: [example/re/standard/run.py](), [example/re/standard/predict.py](), [example/ae/standard/predict.py]()

## Task-Specific Architectures

DeepKE implements specialized architectures for each knowledge extraction task, sharing the core framework but with task-specific components.

### Named Entity Recognition (NER)

The NER module identifies and classifies named entities in text:

```mermaid
graph TB
    subgraph "NER Architecture"
        NER_Input["Input Text"] --> Tokenization
        Tokenization --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> Encoder["BERT/BiLSTM Encoder"]
        Encoder --> TokenClassifier["Token Classification Layer"]
        TokenClassifier --> CRF["Conditional Random Field (optional)"]
        CRF --> EntityExtraction["Entity Extraction"]
        EntityExtraction --> NER_Output["Extracted Entities"]
    end
```

Key implementations:
- Standard NER using BERT, RoBERTa, or BiLSTM-CRF models
- Few-shot NER with prototype learning
- Multimodal NER incorporating visual information

Sources: [example/ner/standard/run_bert.py]()

### Relation Extraction (RE)

The RE module identifies relationships between entities:

```mermaid
graph TB
    subgraph "RE Architecture"
        RE_Input["Input Text + Entity Pairs"] --> Tokenization
        Tokenization --> EntityMarking["Entity Marking"]
        EntityMarking --> PositionEncoding["Position Encoding"]
        PositionEncoding --> Encoder["Text Encoder (PCNN/BiLSTM/Transformer)"]
        Encoder --> RelationClassifier["Relation Classifier"]
        RelationClassifier --> RE_Output["Extracted Relations"]
    end
```

Key implementations:
- Standard RE with various neural architectures
- Few-shot RE with prompt learning (KnowPrompt)
- Document-level RE for capturing long-range dependencies
- Multimodal RE incorporating visual information

Sources: [example/re/standard/run.py:34-42](), [example/re/standard/predict.py:95-103]()

### Attribute Extraction (AE)

The AE module extracts attributes associated with entities:

```mermaid
graph TB
    subgraph "AE Architecture"
        AE_Input["Input Text + Entity"] --> Tokenization
        Tokenization --> EntityHighlighting["Entity Highlighting"]
        EntityHighlighting --> Encoder["Text Encoder"]
        Encoder --> AttributeClassifier["Attribute Classifier"]
        AttributeClassifier --> ValueExtractor["Value Extractor"]
        ValueExtractor --> AE_Output["Extracted Attributes"]
    end
```

Sources: [example/ae/standard/run.py:35-42](), [example/ae/standard/predict.py]()

## LLM Integration (DeepKE-LLM)

DeepKE-LLM integrates large language models for knowledge extraction tasks, using techniques like in-context learning, LoRA fine-tuning, and P-tuning:

```mermaid
graph TB
    subgraph "DeepKE-LLM Architecture"
        LLM_Input["Input Text"] --> InstructionCreation["Create Instruction"]
        InstructionCreation --> SchemaAddition["Add Schema"]
        SchemaAddition --> ExampleAddition["Add Examples (optional)"]
        ExampleAddition --> LLMProcessing["Large Language Model"]
        LLMProcessing --> ResponseParsing["Parse Response"]
        ResponseParsing --> StructuredOutput["Structured Knowledge"]
        
        subgraph "LLM Techniques"
            ICL["In-Context Learning"]
            LoRA["LoRA Fine-tuning"]
            PTuning["P-Tuning"]
            FullFineTuning["Full Fine-tuning"]
        end
        
        LLMProcessing --- LLM_Techniques
        ICL & LoRA & PTuning & FullFineTuning --- LLM_Techniques
    end
```

DeepKE-LLM supports several large language models:
- LLaMA series
- ChatGLM
- MOSS
- Baichuan
- GPT series
- Qwen
- OneKE (specialized model for knowledge extraction)

Sources: [example/llm/README.md:36-58](), [example/llm/README.md:62-73](), [example/llm/InstructKGC/README.md:52-71]()

## Entry Points and User Interface

DeepKE provides several entry points for different operations:

```mermaid
graph TB
    subgraph "Entry Points"
        Run["run.py"] --> Training["Model Training"]
        Predict["predict.py"] --> Prediction["Model Prediction"]
        Convert["convert_func.py"] --> DataConversion["Data Format Conversion"]
    end
    
    Training --> TrainedModel["Trained Model"]
    TrainedModel --> Prediction
    DataConversion --> Training
    DataConversion --> Prediction
```

Sources: [example/re/standard/run.py](), [example/re/standard/predict.py](), [example/ae/standard/predict.py](), [example/llm/InstructKGC/README.md:180-201]()

## Implementation Details

DeepKE is implemented in Python using PyTorch as the deep learning framework. It uses Hugging Face's Transformers library for pre-trained language models and Hydra for configuration management. For LLM-based extraction, it leverages frameworks like LoRA and P-Tuning for efficient fine-tuning.

```mermaid
graph TB
    subgraph "Implementation Stack"
        Python["Python"] --> PyTorch["PyTorch"]
        PyTorch --> Transformers["Hugging Face Transformers"]
        PyTorch --> NLP_Libraries["NLP Libraries (seqeval, nltk)"]
        Python --> Hydra["Hydra (Configuration)"]
        Python --> Wandb["Weights & Biases (Monitoring)"]
        PyTorch --> LoRA["LoRA (LLM Fine-tuning)"]
        PyTorch --> PTuning["P-Tuning (LLM Fine-tuning)"]
    end
```

Key implementation notes:
- Modular design allows for easy extension to new tasks and models
- Consistent interfaces across different tasks and scenarios
- Support for multiple languages, with special focus on Chinese and English
- Integration with modern monitoring tools like Weights & Biases
- Comprehensive configuration system for easy experimentation

Sources: [example/re/standard/run.py](), [example/ner/standard/run_bert.py](), [example/ae/standard/run.py](), [README.md:227-263]()

## Summary

DeepKE provides a comprehensive framework for knowledge extraction with a modular, extensible architecture. Its key strengths include:

1. **Unified Architecture**: Consistent design across different tasks and scenarios
2. **Multiple Task Support**: NER, RE, AE, and more in a single framework
3. **Scenario Flexibility**: Standard, few-shot, document-level, and multimodal extraction
4. **Model Diversity**: From traditional models to pre-trained language models to LLMs
5. **Configuration System**: Flexible parameter tuning and experiment management
6. **LLM Integration**: Cutting-edge capabilities through DeepKE-LLM

This architecture enables DeepKE to serve as a versatile toolkit for knowledge extraction across different domains, languages, and resource constraints.

---


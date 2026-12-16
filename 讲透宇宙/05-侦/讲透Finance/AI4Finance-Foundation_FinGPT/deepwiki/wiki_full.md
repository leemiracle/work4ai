# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides an introduction to FinGPT, an open-source framework for developing financial large language models (LLMs). It outlines the core mission, architectural design, and key components of the FinGPT ecosystem. For detailed information about specific components such as installation setup or individual models, please refer to their respective dedicated pages.

## Mission and Purpose

FinGPT aims to democratize AI in finance by creating open-source, adaptable language models specifically designed for financial applications. Unlike proprietary solutions such as BloombergGPT (which reportedly cost around $3M to train), FinGPT prioritizes:

1. **Lightweight adaptation** - Fine-tuning existing open-source LLMs rather than training from scratch, reducing costs to approximately $300 per fine-tuning
2. **Continuous updates** - Incorporating new financial data efficiently and regularly to address the highly dynamic nature of financial markets
3. **User customization** - Enabling reinforcement learning from human feedback (RLHF) for personalized financial AI applications

The project leverages the best available open-source LLMs and applies parameter-efficient fine-tuning techniques to create specialized financial models that can be regularly updated.

Sources: [README.md:42-48]()

## FinGPT Ecosystem Architecture

The FinGPT ecosystem is structured around a five-layer framework that enables comprehensive analysis of financial data through large language models:

```mermaid
flowchart TD
    subgraph "FinGPT_Five_Layer_Framework"
        DSL["Data Source Layer"] --> DEL["Data Engineering Layer"]
        DEL --> LLML["LLMs Layer"]
        LLML --> TL["Task Layer"]
        TL --> AL["Application Layer"]
    end
    
    subgraph "Implementation_Components"
        FinNLP["FinNLP Data Collection"] --> DSL
        DataProc["Data Processing Modules"] --> DEL
        BaseLLMs["Open-Source Base Models"] --> LLML
        FineTune["LoRA/Instruction Tuning"] --> LLML
        SentAnalysis["Sentiment Analysis"] --> TL
        Forecasting["Price Forecasting"] --> TL
        ReportAnalysis["Report Analysis"] --> TL
        SentApp["fingpt/FinGPT_Sentiment_Analysis_v3"] --> AL
        ForecastApp["fingpt/FinGPT_Forecaster"] --> AL
        RAGApp["fingpt/FinGPT_RAG"] --> AL
        BenchApp["fingpt/FinGPT_Benchmark"] --> TL
    end
```

Each layer serves a specific purpose in the financial AI pipeline:

### 1. Data Source Layer
This layer focuses on collecting comprehensive financial information from various sources, ensuring continuous data acquisition to address the temporal sensitivity of financial information. Sources include:
- Financial news and articles
- Stock market data
- Earnings calls and transcripts
- Financial reports (e.g., 10-K, 10-Q)

Sources: [README.md:165-166]()

### 2. Data Engineering Layer
The data engineering layer processes raw financial data to extract meaningful signals. It is primed for real-time NLP data processing and addresses the challenges of high temporal sensitivity and low signal-to-noise ratio in financial data.

Sources: [README.md:167-168]()

### 3. LLMs Layer
This core layer leverages open-source base models and adapts them to financial tasks using parameter-efficient fine-tuning techniques like LoRA (Low-Rank Adaptation). Key base models include:
- Llama-2 (7B and 13B parameters)
- Falcon (7B)
- MPT (7B)
- Bloom (7B)
- ChatGLM2 (6B)
- Qwen (7B)

Sources: [README.md:169-170](), [README.md:198-210]()

### 4. Task Layer
The task layer executes fundamental financial NLP tasks, which serve as benchmarks for evaluating model performance:
- Sentiment analysis
- Price forecasting
- Report analysis
- Named entity recognition
- Relation extraction

Sources: [README.md:171-172]()

### 5. Application Layer
The application layer showcases practical applications and demos, highlighting the potential capability of FinGPT in the financial sector:
- FinGPT Sentiment Analysis
- FinGPT Forecaster (stock prediction)
- FinGPT RAG (retrieval augmented generation)
- Financial Report Analysis

Sources: [README.md:173-174]()

## Key Components and Code Structure

FinGPT consists of several major components in the repository, each addressing specific aspects of financial AI:

```mermaid
graph TD
    FinGPT["FinGPT Repository"] --> SentDir["fingpt/FinGPT_Sentiment_Analysis_v3"]
    FinGPT --> ForeDir["fingpt/FinGPT_Forecaster"]
    FinGPT --> RAGDir["fingpt/FinGPT_RAG"]
    FinGPT --> BenchDir["fingpt/FinGPT_Benchmark"]
    FinGPT --> ReportDir["fingpt/Financial_Report_Analysis"]
    
    subgraph "Sentiment_Analysis_Implementation"
        SentDir --> SentV3["benchmark/benchmarks.ipynb"]
        SentDir --> Train8bit["training_8bit/train_Llama2_13B.ipynb"]
        SentDir --> TrainQLoRA["training_int4/train.ipynb"]
    end
    
    subgraph "Forecaster_Implementation"
        ForeDir --> ForeData["data_preprocessing"]
        ForeDir --> ForeTrain["training"]
        ForeDir --> ForeInfer["inference"]
    end
    
    subgraph "RAG_Implementation"
        RAGDir --> RAGEnhance["sentiment_enhancement"]
    end
    
    subgraph "Benchmark_Implementation"
        BenchDir --> BenchData["datasets"]
        BenchDir --> BenchEval["evaluation"]
    end
```

### FinGPT Sentiment Analysis (v3)
Located in the `fingpt/FinGPT_Sentiment_Analysis_v3` directory, this component provides state-of-the-art models for financial sentiment analysis. The v3 models use Llama-2 as base models with LoRA fine-tuning, achieving superior performance on financial sentiment benchmarks compared to models like FinBERT and even matching or exceeding GPT-4 on certain metrics.

Key features:
- Trainable on a single RTX 3090 GPU
- Multiple training options (8-bit, QLoRA/int4)
- Benchmark evaluation across financial sentiment datasets (FPB, FiQA-SA, TFNS, NWGI)

Sources: [README.md:75-101]()

### FinGPT Forecaster
Located in the `fingpt/FinGPT_Forecaster` directory, this component focuses on stock price prediction by incorporating market news and financial data. It serves as an AI Robo-Advisor capable of analyzing company fundamentals and news to predict stock price movements.

Key features:
- Data preprocessing for company news and financial metrics
- Instruction tuning on Llama-2 base models
- Inference pipeline for generating stock forecasts
- Support for both US and Chinese markets

Sources: [README.md:51-68](), [README.md:32]()

### FinGPT RAG
Located in the `fingpt/FinGPT_RAG` directory, this component implements Retrieval Augmented Generation to enhance model outputs with external knowledge. It improves the contextual understanding of financial information by retrieving relevant information from multiple sources.

Key features:
- Multisource retrieval from financial databases
- News context enhancement
- Improved accuracy for financial sentiment analysis

Sources: [README.md:177-181]()

### FinGPT Benchmark
Located in the `fingpt/FinGPT_Benchmark` directory, this component provides a comprehensive framework for evaluating financial language models. It includes specialized datasets and evaluation metrics for financial tasks.

Key features:
- Financial instruction tuning datasets
- Evaluation frameworks for multiple financial NLP tasks
- Comparison infrastructure for different base models

Sources: [README.md:106-118](), [README.md:189-194]()

### Financial Report Analysis
This system analyzes financial reports (particularly 10-K reports) and generates insights using the RAPTOR (Retrieval Augmented Generation) system to provide context-aware analysis of financial documents.

Sources: [README.md:185-186]()

## Models and Fine-tuning Approaches

FinGPT leverages various open-source base models and fine-tunes them for financial tasks using parameter-efficient methods:

```mermaid
flowchart TD
    subgraph "Base_Models"
        Llama2["Llama-2"]
        Falcon["Falcon"]
        MPT["MPT"]
        Bloom["Bloom"]
        ChatGLM2["ChatGLM2"]
        Qwen["Qwen"]
    end
    
    subgraph "Fine-tuning_Methods"
        LoRA["Low-Rank Adaptation (LoRA)"]
        QLoRA["Quantized LoRA (int4)"]
        InstTun["Instruction Tuning"]
    end
    
    subgraph "FinGPT_Models"
        SentModel["fingpt-sentiment_llama2-13b_lora"]
        ForeModel["fingpt-forecaster_dow30_llama2-7b_lora"]
        MT_Llama["fingpt-mt_llama2-7b_lora"]
        MT_Falcon["fingpt-mt_falcon-7b_lora"]
        MT_Bloom["fingpt-mt_bloom-7b1_lora"]
        MT_MPT["fingpt-mt_mpt-7b_lora"]
        MT_ChatGLM["fingpt-mt_chatglm2-6b_lora"]
        MT_Qwen["fingpt-mt_qwen-7b_lora"]
    end
    
    Llama2 --> LoRA --> SentModel
    Llama2 --> LoRA & InstTun --> ForeModel
    Llama2 --> LoRA --> MT_Llama
    Falcon --> LoRA --> MT_Falcon
    Bloom --> LoRA --> MT_Bloom
    MPT --> LoRA --> MT_MPT
    ChatGLM2 --> LoRA --> MT_ChatGLM
    Qwen --> LoRA --> MT_Qwen
```

### Base Models Selection
FinGPT strategically selects base models based on their suitability for different financial markets and languages:
- Llama-2: Excels on English-based market data (7B and 13B variants)
- ChatGLM2: Specialized for Chinese language expression (6B parameters)
- Additional models (Falcon, MPT, Bloom, Qwen, etc.) with various strengths

Sources: [README.md:198-210]()

### Fine-tuning Techniques
The primary fine-tuning methods used in FinGPT include:

1. **Low-Rank Adaptation (LoRA)**: A parameter-efficient fine-tuning technique that allows adaptation of large models with minimal computational resources
   - Implementation in `fingpt/FinGPT_Sentiment_Analysis_v3/training_8bit/train_Llama2_13B.ipynb`
   
2. **Quantized LoRA (QLoRA)**: Uses 4-bit quantization to further reduce memory requirements
   - Implementation in `fingpt/FinGPT_Sentiment_Analysis_v3/training_int4/train.ipynb`
   
3. **Instruction Tuning**: Fine-tuning models on specific financial instruction datasets
   - Used for creating specialized financial LLMs like FinGPT Forecaster

Sources: [README.md:100-101](), [README.md:140-148]()

## Instruction Tuning Datasets

FinGPT provides several datasets for instruction tuning and evaluation:

| Dataset | Size | Purpose |
|---------|------|---------|
| fingpt-sentiment-train | 76.8K samples | Sentiment Analysis Training Instructions |
| fingpt-finred | 27.6K samples | Financial Relation Extraction Instructions |
| fingpt-headline | 82.2K samples | Financial Headline Analysis Instructions |
| fingpt-ner | 511 samples | Financial Named-Entity Recognition Instructions |
| fingpt-fiqa_qa | 17.1K samples | Financial Q&A Instructions |
| fingpt-fineval | 1.06K samples | Chinese Multiple-Choice Questions Instructions |

These datasets enable the development of both single-task and multi-task financial LLMs capable of handling various financial NLP tasks.

Sources: [README.md:111-118]()

## Performance Benchmarks

FinGPT models have achieved strong performance on financial sentiment analysis benchmarks, often outperforming much larger models:

| Model | FPB (F1) | FiQA-SA (F1) | TFNS (F1) | NWGI (F1) | Training Device | Cost |
|-------|----------|--------------|-----------|-----------|-----------------|------|
| FinGPT v3.3 (Llama2-13B) | 0.882 | 0.874 | 0.903 | 0.643 | 1 × RTX 3090 | $17.25 |
| FinGPT v3.2 (Llama2-7B) | 0.850 | 0.860 | 0.894 | 0.636 | 1 × A100 | $22.55 |
| GPT-4 | 0.833 | 0.630 | 0.808 | - | - | - |
| FinBERT | 0.880 | 0.596 | 0.733 | 0.538 | 4 × NVIDIA K80 | - |
| BloombergGPT | 0.511 | 0.751 | - | - | 512 × A100 | $2.67M |

This demonstrates the cost-effectiveness of FinGPT's approach, achieving superior results with significantly less computational resources compared to models like BloombergGPT.

Sources: [README.md:85-98]()

## Licensing and Usage

FinGPT is released under the MIT License, allowing for both academic and commercial use with proper attribution.

**Disclaimer**: The project is intended for academic and research purposes and does not constitute financial advice or recommendations for trading real money.

Sources: [README.md:379-384](), [LICENSE:1-21]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document details the five-layer architectural framework of FinGPT, an open-source framework for financial large language models. It explains how the different layers interact to create a comprehensive ecosystem for finance-specific AI applications. For information about specific components within this architecture, see [Key Components](#1.2).

## Overview of FinGPT Architecture

FinGPT employs a full-stack framework with five distinct layers that work together to create a comprehensive financial language model ecosystem. Each layer addresses specific challenges in the financial domain, such as data temporality, noise filtering, and domain adaptation.

```mermaid
flowchart TD
    subgraph "FinGPT Architecture"
        direction TB
        DS["Data Source Layer"] --> DE["Data Engineering Layer"]
        DE --> LM["LLMs Layer"]
        LM --> TL["Task Layer"]
        TL --> AL["Application Layer"]
    end

    subgraph "Data Flow"
        direction LR
        FinData["Financial Data"] --> Process["Processing"] --> Model["Modeling"] --> Tasks["Task Execution"] --> Apps["Applications"]
    end

    DS -.-> FinData
    DE -.-> Process
    LM -.-> Model
    TL -.-> Tasks
    AL -.-> Apps
```

Sources: [README.md:164-169]()

## Layer Details

### 1. Data Source Layer

The Data Source Layer focuses on collecting comprehensive financial data from various sources. This layer is designed to address the temporal sensitivity of financial information through continuous data collection.

**Key Characteristics:**
- Real-time market data capture
- Historical financial information collection
- Multi-source integration (news, reports, market data)
- Temporal data organization

```mermaid
flowchart LR
    subgraph "Data Source Layer"
        News["Financial News"] 
        Market["Market Data"]
        Reports["Financial Reports"]
        Earnings["Earnings Calls"]
        SocialMedia["Social Media"]
    end

    News --> Collection["Data Collection Pipeline"]
    Market --> Collection
    Reports --> Collection
    Earnings --> Collection
    SocialMedia --> Collection
```

Sources: [README.md:165]()

### 2. Data Engineering Layer

The Data Engineering Layer processes raw financial data to extract meaningful signals from the noise. This layer is optimized for real-time NLP data processing and addresses the inherent challenges of financial data.

**Key Functions:**
- Data preprocessing and cleaning
- Feature extraction
- Text normalization
- Time series processing
- Signal extraction from high-noise environments

```mermaid
flowchart LR
    subgraph "Data Engineering Layer"
        Preprocess["Preprocessing"] --> Clean["Cleaning"]
        Clean --> Feature["Feature Extraction"]
        Feature --> Normalize["Text Normalization"]
        Normalize --> TimeProcess["Time Series Processing"]
    end
    
    Raw["Raw Financial Data"] --> Preprocess
    TimeProcess --> Structured["Structured Data for LLMs"]
```

Sources: [README.md:166]()

### 3. LLMs Layer

The LLMs Layer is the core of FinGPT, focusing on adapting and fine-tuning large language models for financial tasks. This layer employs various base models and fine-tuning methodologies to ensure model relevance and accuracy in the dynamic financial environment.

**Base Models:**
- Llama-2 (7B, 13B)
- Falcon (7B)
- MPT (7B)
- Bloom (7B1)
- ChatGLM2 (6B)
- Qwen (7B)
- InternLM (7B)

**Fine-tuning Methods:**
- Low-Rank Adaptation (LoRA)
- Instruction Tuning
- Reinforcement Learning with Human Feedback (RLHF)

```mermaid
flowchart TD
    subgraph "LLMs Layer"
        subgraph "Base Models"
            Llama["Llama-2"]
            Falcon["Falcon"]
            MPT["MPT"]
            Bloom["Bloom"]
            ChatGLM["ChatGLM2"]
            Qwen["Qwen"]
            InternLM["InternLM"]
        end
        
        subgraph "Fine-tuning Methods"
            LoRA["Low-Rank Adaptation"]
            Instruction["Instruction Tuning"]
            RLHF["Reinforcement Learning with Human Feedback"]
        end
    end
    
    Llama & Falcon & MPT & Bloom & ChatGLM & Qwen & InternLM --> LoRA & Instruction & RLHF
    LoRA & Instruction & RLHF --> FinTuned["Financial Domain Adapted LLMs"]
```

Sources: [README.md:167](), [README.md:198-209]()

### 4. Task Layer

The Task Layer executes fundamental financial NLP tasks that serve as benchmarks for performance evaluation. These tasks are designed to test the capabilities of FinGPT models in specialized financial contexts.

**Key Tasks:**
- Financial Sentiment Analysis
- Financial Relation Extraction
- Financial Headline Classification
- Financial Named Entity Recognition
- Financial Question Answering

```mermaid
flowchart TD
    subgraph "Task Layer"
        Sentiment["Financial Sentiment Analysis"]
        RelExt["Financial Relation Extraction"]
        Headlines["Financial Headline Classification"]
        NER["Financial Named Entity Recognition"]
        QA["Financial Question Answering"]
    end
    
    FinLLM["Financial Domain LLMs"] --> Sentiment & RelExt & Headlines & NER & QA
    Sentiment & RelExt & Headlines & NER & QA --> Evaluation["Performance Benchmarks"]
```

Sources: [README.md:168](), [README.md:122-136]()

### 5. Application Layer

The Application Layer showcases practical implementations and demonstrations of FinGPT. This layer highlights the potential capabilities of FinGPT in the financial sector through specialized applications.

**Major Applications:**
- FinGPT Forecaster (Stock price prediction)
- Financial Sentiment Analysis
- Financial Report Analysis
- Retrieval Augmented Generation for Financial Context

```mermaid
flowchart TD
    subgraph "Application Layer"
        Forecaster["FinGPT-Forecaster"]
        Sentiment["FinGPT-Sentiment"]
        ReportAnalysis["Financial-Report-Analysis"]
        RAG["FinGPT-RAG"]
        Benchmark["FinGPT-Benchmark"]
    end
    
    Tasks["Financial NLP Tasks"] --> Forecaster & Sentiment & ReportAnalysis & RAG & Benchmark
    
    Forecaster --> Users["Financial Analysts/Investors"]
    Sentiment --> Users
    ReportAnalysis --> Users
    RAG --> Users
    Benchmark --> Developers["Model Developers"]
```

Sources: [README.md:169](), [README.md:31-37]()

## Component Integration

The five layers of FinGPT interact seamlessly to create a comprehensive ecosystem. The following diagram illustrates how data flows through these layers and how different components are integrated.

```mermaid
flowchart TD
    subgraph "Data Sources"
        News["Financial News"]
        Market["Stock Market Data"]
        Reports["Financial Reports"]
        Calls["Earnings Calls"]
    end
    
    subgraph "Data Engineering"
        NewsProc["News Processing"]
        TimeSeriesProc["Time-Series Processing"]
        TextProc["Text Processing"]
    end
    
    subgraph "LLMs"
        BaseModels["Base Models"]
        FineTuning["LoRA Fine-tuning"]
        InstTuning["Instruction Tuning"]
    end
    
    subgraph "Tasks"
        SentAnalysis["Sentiment Analysis"]
        Forecast["Price Forecasting"]
        RepAnalysis["Report Analysis"]
        NER["Named Entity Recognition"]
        RelExtract["Relation Extraction"]
    end
    
    subgraph "Applications"
        FinGPTForecaster["FinGPT-Forecaster"]
        FinGPTSentiment["FinGPT-Sentiment"]
        FinGPTRAG["FinGPT-RAG"]
        FinReportAnalysis["Financial-Report-Analysis"]
        FinGPTBenchmark["FinGPT-Benchmark"]
    end
    
    News --> NewsProc
    Market --> TimeSeriesProc
    Reports --> TextProc
    Calls --> TextProc
    
    NewsProc & TimeSeriesProc & TextProc --> BaseModels
    BaseModels --> FineTuning & InstTuning
    FineTuning & InstTuning --> SentAnalysis & Forecast & RepAnalysis & NER & RelExtract
    
    SentAnalysis --> FinGPTSentiment
    Forecast --> FinGPTForecaster
    RepAnalysis --> FinReportAnalysis
    SentAnalysis & RepAnalysis --> FinGPTRAG
    SentAnalysis & NER & RelExtract & RepAnalysis --> FinGPTBenchmark
```

Sources: [README.md:164-169](), [README.md:177-181](), [README.md:183-187](), [README.md:189-194]()

## Retrieval Augmented Generation (RAG) Integration

FinGPT employs Retrieval Augmented Generation to enhance model outputs with external knowledge, particularly for financial sentiment analysis and report analysis. The RAG framework retrieves relevant information to provide context for the language model, improving the accuracy and relevance of its outputs.

```mermaid
flowchart LR
    subgraph "FinGPT-RAG Framework"
        UserQuery["User Query"]
        
        subgraph "Retrieval"
            KnowledgeBase["Financial Knowledge Base"]
            Retrieval["Retrieval System"]
        end
        
        subgraph "Generation"
            FinLLM["Financial LLM"]
            Context["Context Integration"]
            Generation["Response Generation"]
        end
    end
    
    UserQuery --> Retrieval
    KnowledgeBase --> Retrieval
    Retrieval --> Context
    UserQuery --> FinLLM
    Context --> FinLLM
    FinLLM --> Generation
    Generation --> Response["Enhanced Response"]
```

Sources: [README.md:177-181]()

## Model Selection and Fine-tuning

FinGPT leverages various base models and fine-tuning techniques to create specialized financial language models. The following diagram illustrates the relationship between base models, fine-tuning methods, and resulting task-specific models.

```mermaid
flowchart TD
    subgraph "Base Models"
        Llama["Llama-2"]
        Falcon["Falcon"]
        MPT["MPT"]
        Bloom["Bloom"]
        ChatGLM["ChatGLM2"]
        Qwen["Qwen"]
    end
    
    subgraph "Fine-tuning Methods"
        LoRA["Low-Rank Adaptation"]
        InstTuning["Instruction Tuning"]
        RLHF["Reinforcement Learning with Human Feedback"]
    end
    
    subgraph "Task-Specific Models"
        SentimentModel["FinGPT-Sentiment"]
        ForecastModel["FinGPT-Forecaster"]
        MultiTaskModel["FinGPT-MultiTask"]
    end
    
    Llama & Falcon & MPT & Bloom & ChatGLM & Qwen --> LoRA
    LoRA --> MultiTaskModel
    Llama --> LoRA --> SentimentModel
    Llama --> LoRA & InstTuning --> ForecastModel
```

Sources: [README.md:198-209](), [README.md:110-148]()

## Key Libraries and Implementation

FinGPT is implemented using several key libraries and frameworks that enable efficient model training, fine-tuning, and deployment. The architecture leverages these technologies to create a scalable and modular system.

| Component | Technologies | Purpose |
|-----------|--------------|---------|
| Data Collection | pandas, numpy, tushare | Data handling and financial APIs |
| Model Training | PyTorch, Hugging Face | Deep learning and model implementation |
| Fine-tuning | LoRA, PEFT | Parameter-efficient fine-tuning |
| Inference | Transformers, Accelerate | Model inference and optimization |
| Evaluation | Hugging Face Datasets | Benchmark and evaluation |

Sources: [requirements.txt:1-10](), [setup.py:1-38]()

## System Modularity

The FinGPT architecture is designed to be modular, allowing components to be developed, improved, and deployed independently while still functioning within the overall ecosystem. This modular design enables:

1. Independent component development and optimization
2. Easy integration of new data sources
3. Flexible model selection and fine-tuning
4. Task-specific optimization
5. Adaptable application development

Sources: [README.md:164-169]()

## Licensing and Distribution

FinGPT is released under the MIT License, allowing for both academic and commercial use with proper attribution. The architecture is designed to promote open-source collaboration and democratization of financial AI.

Sources: [LICENSE:1-21]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [fingpt/FinGPT_FinancialReportAnalysis/README.md](fingpt/FinGPT_FinancialReportAnalysis/README.md)
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb](fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py](fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py](fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py](fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py](fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py)
- [fingpt/FinGPT_Forecaster/README.md](fingpt/FinGPT_Forecaster/README.md)
- [fingpt/FinGPT_Forecaster/app.py](fingpt/FinGPT_Forecaster/app.py)
- [fingpt/FinGPT_Forecaster/config.json](fingpt/FinGPT_Forecaster/config.json)
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb](fingpt/FinGPT_Forecaster/prepare_data.ipynb)
- [fingpt/FinGPT_Forecaster/requirements.txt](fingpt/FinGPT_Forecaster/requirements.txt)
- [fingpt/FinGPT_Forecaster/train.sh](fingpt/FinGPT_Forecaster/train.sh)
- [fingpt/readme.md](fingpt/readme.md)

</details>



This page provides a detailed overview of the main components that make up the FinGPT ecosystem. It explains each component's purpose, architecture, and how they collectively form an integrated financial AI framework. For information about the overall five-layer architecture of FinGPT, see [Architecture](#1.1).

## Component Overview

FinGPT is organized into several specialized components that address different aspects of financial analysis using large language models. Each component targets specific use cases while adhering to the project's overall mission of democratizing finance AI.

```mermaid
graph TD
    subgraph "FinGPT Component Ecosystem"
        direction LR
        
        FGSA["FinGPT Sentiment Analysis"] --> FGRAG["FinGPT RAG"]
        FGFC["FinGPT Forecaster"] --> FGApps["Financial Applications"]
        FGBM["FinGPT Benchmark"] --> ModelEval["Model Evaluation"]
        FGFRA["Financial Report Analysis"] --> FGApps
        
        FGRAG --> FGSA
        FGRAG --> FGFRA
        
        FGSA --> FGApps
        ModelEval --> Improvement["Model Improvement"]
        Improvement --> FGSA
        Improvement --> FGFC
        Improvement --> FGFRA
    end
```

The diagram above illustrates how the key components interact within the FinGPT ecosystem. FinGPT RAG enhances both sentiment analysis and financial report analysis by providing contextual information, while the benchmark framework evaluates models and drives improvements across all components.

Sources: [README.md:10-22](), [fingpt/readme.md:1-17]()

## Sentiment Analysis Components

FinGPT offers multiple versions of sentiment analysis modules that analyze financial news, tweets, and other text sources to determine sentiment in financial contexts. These models can classify sentiment as positive, negative, or neutral and have demonstrated performance that rivals proprietary solutions.

```mermaid
graph TD
    subgraph "FinGPT Sentiment Analysis Versions"
        direction LR
        
        SentV1["FinGPT Sentiment v1"] --> |"Market labels"| MarketLabels["Chinese market labeled data"]
        SentV2["FinGPT Sentiment v2"] --> |"LLM labels"| LLMGen["LLM-generated labels"]
        SentV3["FinGPT Sentiment v3"] --> |"Academic datasets"| Benchmarks["Academic benchmarks"]
        
        MarketLabels --> ChatGLM["ChatGLM2 / Llama2 + LoRA"]
        LLMGen --> ModelFinetune["LLM fine-tuning"]
        Benchmarks --> LoRATrain["LoRA training"]
        
        ChatGLM --> Applications["Financial sentiment applications"]
        ModelFinetune --> Applications
        LoRATrain --> Applications
    end
```

FinGPT Sentiment Analysis v3 is the most advanced version, achieving superior performance even compared to GPT-4 on multiple financial sentiment benchmarks (FPB, FiQA-SA, TFNS, NWGI). It uses Llama2-13b as the base model with Low-Rank Adaptation (LoRA) fine-tuning.

Sources: [README.md:74-101](), [fingpt/readme.md:10-12]()

## Forecaster Components

FinGPT Forecaster is a stock price prediction system that analyzes market news and company information to provide forecasts about future stock movements. It functions as a robo-advisor that generates both predictions and explanatory analysis.

```mermaid
flowchart TD
    subgraph "FinGPT Forecaster Architecture"
        direction LR
        
        Data["Data Collection"] --> |"yfinance & finnhub API"| StockPrice["Stock Prices"]
        Data --> |"yfinance & finnhub API"| MarketNews["Market News"]
        Data --> |"yfinance & finnhub API"| CompanyProfile["Company Profile"]
        Data --> |"yfinance & finnhub API"| BasicFinancials["Basic Financials"]
        
        StockPrice --> DataPrep["Data Preparation"]
        MarketNews --> DataPrep
        CompanyProfile --> DataPrep
        BasicFinancials --> DataPrep
        
        DataPrep --> PromptsBuilder["Prompt Construction"]
        PromptsBuilder --> Model["Llama2-7b + LoRA"]
        
        Model --> Analysis["Analysis Output"]
        Analysis --> PosDev["Positive Developments"]
        Analysis --> PotConcerns["Potential Concerns"]
        Analysis --> Prediction["Stock Price Prediction"]
    end
```

FinGPT Forecaster uses a Llama2-7b-chat base model fine-tuned with LoRA on DOW30 market data. It constructs comprehensive prompts containing company information, historical price data, news, and financials, then generates an analysis with positive developments, potential concerns, and price movement predictions.

Sources: [fingpt/FinGPT_Forecaster/README.md:1-67](), [fingpt/FinGPT_Forecaster/prepare_data.ipynb:10-162](), [fingpt/FinGPT_Forecaster/app.py:16-317]()

## Retrieval Augmented Generation (RAG) Components

FinGPT RAG enhances language model responses by retrieving relevant information from multiple sources and incorporating it into the generation process. This component is particularly valuable for providing contextual information to other components.

```mermaid
graph TD
    subgraph "FinGPT RAG Architecture"
        direction LR
        
        Input["User Query / Task"] --> |"Process"| Retrieval["Retrieval System"]
        
        Retrieval --> |"Search"| NewsDB["News Database"]
        Retrieval --> |"Search"| FinReportsDB["Financial Reports Database"]
        Retrieval --> |"Search"| MarketDataDB["Market Data Database"]
        
        NewsDB --> |"Retrieve"| ContextBuilder["Context Builder"]
        FinReportsDB --> |"Retrieve"| ContextBuilder
        MarketDataDB --> |"Retrieve"| ContextBuilder
        
        ContextBuilder --> |"Augment"| LLM["Large Language Model"]
        Input --> |"Query"| LLM
        
        LLM --> Output["Enhanced Response"]
    end
```

The RAG system uses the Raptor class for clustering and summarizing text data. It applies dimensionality reduction techniques like UMAP and clustering methods like Gaussian Mixture Models to organize and process large volumes of financial text efficiently.

Sources: [README.md:177-181](), [fingpt/readme.md:7](), [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-390]()

## Benchmark Framework

FinGPT Benchmark provides a systematic way to evaluate financial language models across a variety of tasks, helping to improve model performance and facilitate comparisons between different approaches.

```mermaid
graph TD
    subgraph "FinGPT Benchmark Framework"
        direction LR
        
        BaseModels["Base LLMs"] --> |"LoRA Fine-tuning"| Tasks["Financial Tasks"]
        
        Tasks --> SentimentAnalysis["Sentiment Analysis"]
        Tasks --> RelationExtraction["Relation Extraction"]
        Tasks --> HeadlineClassification["Headline Classification"]
        Tasks --> NER["Named Entity Recognition"]
        Tasks --> QA["Financial Q&A"]
        Tasks --> FinEval["Financial Evaluation"]
        
        SentimentAnalysis --> Evaluation["Performance Evaluation"]
        RelationExtraction --> Evaluation
        HeadlineClassification --> Evaluation
        NER --> Evaluation
        QA --> Evaluation
        FinEval --> Evaluation
        
        Evaluation --> Results["Benchmark Results"]
        Results --> ModelSelection["Model Selection"]
    end
```

The Benchmark system uses instruction tuning datasets to fine-tune various base models (Llama2, Falcon, MPT, Bloom, ChatGLM2, Qwen) and evaluates their performance on financial tasks. This has resulted in multi-task financial LLMs optimized for various financial NLP applications.

Sources: [README.md:106-149](), [fingpt/readme.md:4](), [README.md:188-194]()

## Financial Report Analysis Components

The Financial Report Analysis system processes and analyzes financial reports such as annual 10-K documents, extracting valuable insights and generating comprehensive analysis reports in PDF format.

```mermaid
flowchart TD
    subgraph "Financial Report Analysis System"
        direction TB
        
        secAPI["SEC API"] --> |"Fetch"| Reports["10-K Reports"]
        Reports --> TextExtraction["Text Extraction"]
        
        TextExtraction --> TextSplitter["Text Splitter"]
        TextSplitter --> |"Split into chunks"| Chunks["Text Chunks"]
        
        Chunks --> RaptorRAG["RAPTOR RAG System"]
        RaptorRAG --> |"Embed"| Embedding["Text Embedding"]
        Embedding --> |"Cluster"| Clustering["Text Clustering"]
        Clustering --> |"Summarize"| ClusterSummaries["Cluster Summaries"]
        
        ClusterSummaries --> |"Context"| AnalysisGeneration["Analysis Generation"]
        AnalysisGeneration --> PDFReport["PDF Report Generation"]
    end
```

The Financial Report Analysis system uses the RAPTOR RAG approach with recursive embedding, clustering, and summarization to process lengthy financial documents efficiently. It can work with various LLMs including GPT-4 or locally deployed models through Ollama.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/README.md:1-53](), [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-390]()

## Data Flow and Integration

The different components of FinGPT can be integrated into cohesive workflows that enable comprehensive financial analysis. The following diagram illustrates data flow through the integrated system:

```mermaid
flowchart LR
    subgraph "FinGPT Data Flow"
        direction TB
        
        DataLayer["Data Source Layer"] --> |"Collect"| DataEngLayer["Data Engineering Layer"]
        DataEngLayer --> |"Process"| LLMsLayer["LLMs Layer"]
        LLMsLayer --> |"Apply"| TaskLayer["Task Layer"]
        TaskLayer --> |"Deploy"| AppLayer["Application Layer"]
        
        subgraph "Component Integration"
            SentimentModule["Sentiment Analysis"] --> |"Feeds"| ForecastingModule["Forecasting"]
            BenchmarkModule["Benchmark"] --> |"Evaluates"| SentimentModule
            BenchmarkModule --> |"Evaluates"| ForecastingModule
            BenchmarkModule --> |"Evaluates"| ReportAnalysisModule["Report Analysis"]
            RAGModule["RAG System"] --> |"Enhances"| SentimentModule
            RAGModule --> |"Enhances"| ReportAnalysisModule
        end
        
        DataEngLayer -.-> |"Influences"| SentimentModule
        LLMsLayer -.-> |"Powers"| SentimentModule
        LLMsLayer -.-> |"Powers"| ForecastingModule
        LLMsLayer -.-> |"Powers"| ReportAnalysisModule
        TaskLayer -.-> |"Implements"| SentimentModule
        TaskLayer -.-> |"Implements"| ForecastingModule
        TaskLayer -.-> |"Implements"| ReportAnalysisModule
    end
```

The diagram shows how FinGPT's five-layer architecture integrates with the specific components. Data flows from collection through processing to application, with components like the RAG system enhancing others and the Benchmark system evaluating and improving them.

Sources: [README.md:162-176](), [fingpt/readme.md:1-17]()

## Fine-tuning and Model Adaptation

A key aspect that unites all FinGPT components is their approach to model adaptation through efficient fine-tuning techniques like LoRA (Low-Rank Adaptation). This allows the system to remain current in the rapidly changing financial domain.

```mermaid
graph TD
    subgraph "FinGPT Fine-tuning Approach"
        direction TB
        
        BaseModels["Base LLMs"] --> Llama2["Llama-2"]
        BaseModels --> Falcon["Falcon"]
        BaseModels --> MPT["MPT"]
        BaseModels --> Bloom["Bloom"]
        BaseModels --> ChatGLM2["ChatGLM2"]
        BaseModels --> Qwen["Qwen"]
        
        Llama2 --> |"LoRA"| LoRAAdapter["LoRA Adapter"]
        Falcon --> |"LoRA"| LoRAAdapter
        MPT --> |"LoRA"| LoRAAdapter
        Bloom --> |"LoRA"| LoRAAdapter
        ChatGLM2 --> |"LoRA"| LoRAAdapter
        Qwen --> |"LoRA"| LoRAAdapter
        
        LoRAAdapter --> |"Fine-tune"| FinetunedModels["Task-Specific Models"]
        FinetunedModels --> SentimentModel["Sentiment Models"]
        FinetunedModels --> ForecasterModel["Forecaster Models"]
        FinetunedModels --> MultiTaskModel["Multi-task Models"]
        
        DataSets["Instruction Datasets"] --> |"Train"| LoRAAdapter
    end
```

This diagram shows how various base models are adapted using LoRA, a parameter-efficient fine-tuning technique, to create specialized financial models for different tasks. This approach significantly reduces the cost and time needed to update models compared to full retraining.

Sources: [README.md:198-218](), [fingpt/FinGPT_Forecaster/train.sh:1-21](), [README.md:42-48]()

## Component Deployment Considerations

Each component in the FinGPT ecosystem has different deployment requirements and considerations, as illustrated in the table below:

| Component | Base Models | Hardware Requirements | Deployment Method | API Integration |
|-----------|-------------|----------------------|-------------------|----------------|
| Sentiment Analysis v3 | Llama2-13b | Single RTX 3090 (8-bit) | Hugging Face models | Batch or real-time |
| Forecaster | Llama2-7b | GPU with 16GB+ VRAM | Gradio interface / API | Real-time queries |
| Financial Report Analysis | GPT-4 or local LLM | Varies by model choice | Jupyter notebook | Document processing |
| RAG | Various | Dependent on base model | Python modules | Context enhancement |
| Benchmark | Multiple base models | Varies by evaluation scope | Evaluation scripts | Offline evaluation |

This table highlights the deployment flexibility of FinGPT components, which can be deployed individually or as part of an integrated system depending on specific use case requirements.

Sources: [fingpt/FinGPT_Forecaster/requirements.txt:1-7](), [fingpt/FinGPT_Forecaster/app.py:16-317](), [fingpt/FinGPT_FinancialReportAnalysis/README.md:15-25]()

## Licensing and Usage

All FinGPT components are released under the MIT License, making them fully open source for both academic and commercial applications, with appropriate attribution.

Sources: [LICENSE:1-22](), [README.md:379-384]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py](fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fineval.py](fingpt/FinGPT_Benchmark/benchmarks/fineval.py)
- [fingpt/FinGPT_Benchmark/benchmarks/finred.py](fingpt/FinGPT_Benchmark/benchmarks/finred.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](fingpt/FinGPT_Benchmark/benchmarks/fiqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](fingpt/FinGPT_Benchmark/benchmarks/fpb.py)
- [fingpt/FinGPT_Benchmark/benchmarks/headline.py](fingpt/FinGPT_Benchmark/benchmarks/headline.py)
- [fingpt/FinGPT_Benchmark/benchmarks/ner.py](fingpt/FinGPT_Benchmark/benchmarks/ner.py)
- [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py](fingpt/FinGPT_Benchmark/benchmarks/nwgi.py)
- [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](fingpt/FinGPT_Benchmark/benchmarks/tfns.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides detailed instructions for installing FinGPT, configuring its environment, and setting up its various components. FinGPT is an open-source framework for financial large language models with specialized components for sentiment analysis, forecasting, retrieval-augmented generation, and benchmarking.

## Repository Structure

The following diagram illustrates the main directories and files in the FinGPT repository:

```mermaid
graph TD
    Root["AI4Finance-Foundation/FinGPT"] --> Setup["setup.py"]
    Root --> Requirements["requirements.txt"]
    Root --> FingptDir["fingpt/"]
    
    FingptDir --> SentimentDir["FinGPT_Sentiment_Analysis_v3/"]
    FingptDir --> ForecasterDir["FinGPT_Forecaster/"]
    FingptDir --> BenchmarkDir["FinGPT_Benchmark/"]
    FingptDir --> RAGDir["FinGPT_RAG/"]
    
    BenchmarkDir --> BenchmarkScripts["benchmarks/*.py"]
    BenchmarkDir --> Utils["utils.py"]
    
    SentimentDir --> Training8bit["training_8bit/"]
    SentimentDir --> TrainingInt4["training_int4/"]
    SentimentDir --> Benchmark["benchmark/"]
    
    ForecasterDir --> Data["data/"]
    ForecasterDir --> Demo["demo.py"]
    ForecasterDir --> Train["train.py"]
```

Sources: [setup.py](), [README.md](), [.gitignore]()

## System Requirements

### Hardware Requirements

Based on the repository benchmarks, the following hardware specifications are recommended:

| Task | Minimum Hardware | Recommended Hardware |
|------|-----------------|---------------------|
| Fine-tuning | NVIDIA RTX 3090 (24GB VRAM) | NVIDIA A100 (40GB+ VRAM) |
| Inference | NVIDIA GPU with 6GB+ VRAM | NVIDIA RTX 3090 |
| 8-bit Quantized Inference | GPU with 8GB+ VRAM | NVIDIA RTX 3090 |

Memory requirements by model size:
- Llama2-7B: ~14GB VRAM (standard), ~7GB (8-bit), ~4GB (4-bit)
- Llama2-13B: ~26GB VRAM (standard), ~13GB (8-bit), ~7GB (4-bit)

Sources: [README.md:87-96]()

### Software Requirements

- **Operating System**: Linux (recommended), macOS, or Windows
- **Python**: Version 3.6 or higher (3.8+ recommended)
- **CUDA Toolkit**: Compatible with your PyTorch version
- **Git**: For cloning the repository

Sources: [README.md:8](), [setup.py:37]()

## Installation Methods

### Method 1: Using pip

The simplest way to install FinGPT:

```bash
pip install fingpt
```

Sources: [README.md:9](), [setup.py]()

### Method 2: Installing from Source (Recommended)

For the latest features or development:

```bash
# Clone the repository
git clone https://github.com/AI4Finance-Foundation/FinGPT
cd FinGPT

# Install the package in development mode
pip install -e .

# Install required dependencies
pip install -r requirements.txt
```

Sources: [setup.py](), [requirements.txt]()

## Installation Flow Diagram

```mermaid
flowchart TD
    Start([Start]) --> CheckReq["Check Requirements"]
    CheckReq --> DecideMethod{"Installation Method"}
    
    DecideMethod -->|"Via pip"| PipInstall["pip install fingpt"]
    DecideMethod -->|"From Source"| GitClone["git clone repository"]
    
    GitClone --> CDRepo["cd FinGPT"]
    CDRepo --> DevInstall["pip install -e ."]
    
    PipInstall --> InstallDeps["Install Dependencies"]
    DevInstall --> InstallDeps
    
    InstallDeps --> SetupComponents{"Choose Components"}
    
    SetupComponents -->|"Sentiment Analysis"| SetupSA["Setup Sentiment Analysis"]
    SetupComponents -->|"Forecaster"| SetupFC["Setup Forecaster"]
    SetupComponents -->|"Benchmark"| SetupBM["Setup Benchmark"]
    SetupComponents -->|"RAG"| SetupRAG["Setup RAG"]
    
    SetupSA & SetupFC & SetupBM & SetupRAG --> DownloadModels["Download Pre-trained Models"]
    DownloadModels --> SetupEnv["Configure Environment"]
    SetupEnv --> Verify["Verify Installation"]
    Verify --> End([End])
```

## Core Dependencies

Install these essential dependencies for all FinGPT components:

```bash
# Base dependencies
pip install numpy pandas setuptools wheel

# For accessing financial data
pip install tushare

# For working with LLMs
pip install transformers accelerate bitsandbytes peft

# For PyTorch with GPU support
pip install torch
```

Sources: [requirements.txt](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py]()

## Component-specific Setup

### 1. FinGPT Sentiment Analysis

This component performs sentiment analysis on financial texts using fine-tuned LLMs.

#### Model Download

```python
from huggingface_hub import snapshot_download

# For FinGPT v3.3 (Llama2-13B)
model_path = snapshot_download(repo_id="FinGPT/fingpt-sentiment_llama2-13b_lora")

# Alternatively, for smaller models:
# model_path = snapshot_download(repo_id="FinGPT/fingpt-mt_llama2-7b_lora")
```

#### Component Dependencies Setup

```bash
# Additional dependencies for sentiment analysis
pip install transformers>=4.30.2 peft>=0.4.0 accelerate>=0.21.0 bitsandbytes>=0.40.0
```

Sources: [README.md:77-83](), [README.md:101]()

### 2. FinGPT Forecaster

This component predicts stock price movements based on financial news and market data.

#### Dataset and Model Download

```python
# Download the dataset
from datasets import load_dataset
dataset = load_dataset("FinGPT/fingpt-forecaster-dow30-202305-202405")

# Download the pre-trained model
from huggingface_hub import snapshot_download
model_path = snapshot_download(repo_id="FinGPT/fingpt-forecaster_dow30_llama2-7b_lora")
```

#### Component Dependencies Setup

```bash
pip install pandas numpy matplotlib gradio
```

Sources: [README.md:31-32](), [README.md:55](), [README.md:148]()

### 3. FinGPT Benchmark

For evaluating financial language models on various tasks.

#### Dataset Preparation

```bash
# Create data directory
mkdir -p fingpt/FinGPT_Benchmark/data

# Download benchmark datasets
python -c "from datasets import load_dataset; dataset = load_dataset('financial_phrasebank', 'sentences_50agree'); dataset.save_to_disk('fingpt/FinGPT_Benchmark/data/financial_phrasebank-sentences_50agree/')"

python -c "from datasets import load_dataset; dataset = load_dataset('pauri32/fiqa-2018'); dataset.save_to_disk('fingpt/FinGPT_Benchmark/data/fiqa-2018/')"

python -c "from datasets import load_dataset; dataset = load_dataset('zeroshot/twitter-financial-news-sentiment'); dataset.save_to_disk('fingpt/FinGPT_Benchmark/data/twitter-financial-news-sentiment/')"
```

#### Component Dependencies Setup

```bash
pip install scikit-learn datasets seqeval tqdm
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](), [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py]()

### 4. FinGPT RAG (Retrieval Augmented Generation)

For enhancing LLM responses with external financial knowledge.

#### Component Dependencies Setup

```bash
pip install faiss-gpu langchain sentence-transformers
```

Sources: [README.md:177-181]()

## Model Loading and Inference Flow

The following diagram illustrates how models are loaded and used in FinGPT:

```mermaid
sequenceDiagram
    participant User
    participant HFHub as "HuggingFace Hub"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant LoRAAdapter as "PeftModel"
    
    User->>HFHub: Download model and adapter
    HFHub-->>User: Model files and LoRA adapter
    
    User->>Tokenizer: from_pretrained(model_path)
    Tokenizer-->>User: tokenizer instance
    
    User->>Model: from_pretrained(model_path, load_in_8bit=True)
    Model-->>User: base model instance
    
    User->>LoRAAdapter: get_peft_model(base_model, lora_config)
    LoRAAdapter-->>User: fine-tuned model instance
    
    User->>Model: Process input via tokenizer
    User->>Model: model.generate(input_ids)
    Model-->>User: output_ids
    User->>Tokenizer: tokenizer.decode(output_ids)
    Tokenizer-->>User: generated text
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:82-91](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:92-96]()

## Environment Configuration

### Environment Variables

Set up environment variables for authentication and configuration:

```bash
# For accessing Hugging Face models
export HUGGINGFACE_TOKEN=your_token_here

# For GPU selection
export CUDA_VISIBLE_DEVICES=0  # Use first GPU
```

### GPU Configuration for Performance

For optimal GPU performance with PyTorch:

```python
import torch

# Enable TF32 precision (for NVIDIA Ampere GPUs)
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

# For mixed precision inference
torch.cuda.amp.autocast(enabled=True)
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:84-86](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:90-91]()

## Verification

Verify your installation with a simple test:

```python
import torch
import fingpt

# Check GPU availability
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
if torch.cuda.is_available():
    print(f"GPU name: {torch.cuda.get_device_name(0)}")
```

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| CUDA out of memory | Reduce batch size, enable gradient checkpointing, or use quantization (8-bit/4-bit) |
| Module not found | Verify all dependencies are installed with `pip install -r requirements.txt` |
| Version conflicts | Create a new virtual environment: `python -m venv fingpt_env` |
| Slow inference | Try 8-bit quantization or use a smaller model |

## Next Steps

After installation, refer to the following resources:

- [Overview](#1) for a general introduction to FinGPT
- [Key Components](#1.2) for details about each system component
- [Models and Fine-tuning](#2) to learn about the available models and fine-tuning techniques

Sources: [README.md:150-152](), [README.md:164-170]()

---

# Page: Models and Fine-tuning

# Models and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb](fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Training.ipynb](fingpt/FinGPT_Forecaster/AAAI-Good-Data/Training.ipynb)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json](fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh](fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py](fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py](fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/yes.gitkeep](fingpt/FinGPT_Forecaster/AAAI-Good-Data/yes.gitkeep)
- [fingpt/FinGPT_RAG/README.md](fingpt/FinGPT_RAG/README.md)
- [fingpt/FinGPT_RAG/assets/framework.jpg](fingpt/FinGPT_RAG/assets/framework.jpg)
- [fingpt/FinGPT_RAG/assets/instruction_following_dataset.jpg](fingpt/FinGPT_RAG/assets/instruction_following_dataset.jpg)
- [fingpt/FinGPT_RAG/assets/showcase.png](fingpt/FinGPT_RAG/assets/showcase.png)
- [fingpt/FinGPT_RAG/instruct-FinGPT/README.md](fingpt/FinGPT_RAG/instruct-FinGPT/README.md)
- [fingpt/FinGPT_RAG/instruct-FinGPT/chat.py](fingpt/FinGPT_RAG/instruct-FinGPT/chat.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/convert_llama_weights_to_hf.py](fingpt/FinGPT_RAG/instruct-FinGPT/convert_llama_weights_to_hf.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/infer.sh](fingpt/FinGPT_RAG/instruct-FinGPT/infer.sh)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot_torch.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot_torch.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/chatbot.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/chatbot.py)

</details>



This document provides a comprehensive overview of the base models used in FinGPT and the fine-tuning techniques applied to adapt these models for various financial tasks. For information about specific applications like sentiment analysis or forecasting, see [FinGPT Sentiment Analysis](#3) and [FinGPT Forecaster](#4) respectively.

## Base Models Overview

FinGPT leverages several open-source Large Language Models (LLMs) as foundation models, which are then adapted to financial domain-specific tasks through efficient fine-tuning methods. The selection of base models balances performance, resource requirements, and language capabilities.

```mermaid
flowchart TB
    subgraph "Base Models"
        direction LR
        LLAMA["Llama Models"]
        FALCON["Falcon"]
        MPT["MPT"]
        BLOOM["Bloom"]
        CHATGLM["ChatGLM2"]
        QWEN["Qwen"]
    end

    subgraph "Fine-tuning Methods"
        direction LR
        LORA["Low-Rank Adaptation (LoRA)"]
        INST["Instruction Tuning"]
        RLHF["Reinforcement Learning with\nHuman Feedback"]
    end

    subgraph "FinGPT Models"
        direction LR
        SENT["Sentiment Analysis Models\n(FinGPT v3.x)"]
        MULTI["Multi-task Financial LLMs"]
        FORECAST["Forecaster Models"]
    end

    LLAMA --> LORA --> SENT
    LLAMA --> LORA --> MULTI
    LLAMA --> LORA & INST --> FORECAST
    
    FALCON & MPT & BLOOM & CHATGLM & QWEN --> LORA --> MULTI
    CHATGLM --> LORA --> SENT
```

Sources: [README.md:198-209]()

The following table summarizes the key characteristics of the base models used in FinGPT:

| Base Model | Pretraining Tokens | Context Length | Model Advantages | Primary Use Cases |
|------------|-------------------|---------------|------------------|-------------------|
| Llama-2 | 2 Trillion | 4096 | Superior performance on English-based market data | Sentiment Analysis, Forecasting |
| Falcon | 1,500B | 2048 | Resource-efficient with good quality | Sentiment Analysis |
| MPT | 1T | 2048 | High throughput efficiency, stable convergence | Sentiment Analysis |
| Bloom | 366B | 2048 | Largest open multilingual language model | Sentiment Analysis |
| ChatGLM2 | 1.4T | 32K | Exceptional for Chinese language tasks | Chinese Sentiment Analysis, Financial Report Summary |
| Qwen | 2.2T | 8k | Fast response and high accuracy | Chinese Sentiment Analysis |

Sources: [README.md:198-209]()

## Fine-tuning Techniques

FinGPT employs several fine-tuning techniques to adapt base LLMs to financial tasks, with a focus on parameter-efficient methods that reduce computational requirements while maintaining performance.

### Low-Rank Adaptation (LoRA)

LoRA is the primary fine-tuning approach used in FinGPT, allowing efficient adaptation of large language models by training only a small number of parameters while freezing the base model weights.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Process"
        direction TB
        BASE["Base Model\n(Frozen Parameters)"] 
        DATA["Financial Training Data"]
        LORA_PARAMS["LoRA Parameters\n(Trainable)"]
        CONFIG["LoRA Configuration\n- Rank (r)\n- Alpha\n- Target Modules"]
        TRAINING["Training Process"]
        MERGED["Merged Model\n(Base + LoRA)"]
        
        DATA --> TRAINING
        BASE --> TRAINING
        LORA_PARAMS --> TRAINING
        CONFIG --> LORA_PARAMS
        TRAINING --> MERGED
    end
    
    subgraph "Implementation Details"
        direction TB
        RANK["Rank (r): 8"]
        ALPHA["Alpha: 16"]
        DROPOUT["Dropout: 0.1"]
        TARGET["Target Modules:\n- Attention layers\n- Feed-forward layers"]
    end
    
    RANK & ALPHA & DROPOUT & TARGET -.-> CONFIG
```

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:136-144]()

LoRA implementation in FinGPT involves:

1. **Target Modules Selection**: Different model architectures have specific layers targeted for adaptation:
   ```python
   lora_module_dict = {
       'chatglm2': ['query_key_value'],
       'llama2': [
           'q_proj', 'k_proj', 'v_proj',
           'o_proj', 'gate_proj', 'up_proj', 'down_proj',
       ],
       'llama3': [
           'q_proj', 'k_proj', 'v_proj',
           'o_proj', 'gate_proj', 'up_proj', 'down_proj',
       ],
   }
   ```

2. **Hyperparameters**: Typical LoRA configuration includes:
   - Rank (r): 8
   - Alpha: 16
   - Dropout: 0.1
   - Learning rate: 1e-4 to 5e-5

3. **Training Process**: The fine-tuning process involves:
   - Freezing the base model parameters
   - Only training the LoRA parameters
   - Using gradient accumulation for effective batch size management
   - Applying learning rate scheduling

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:136-144](), [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py:8-19]()

### Instruction Tuning

Instruction tuning adapts models to follow specific instructions for financial tasks, enhancing their ability to understand and execute domain-specific queries.

```mermaid
flowchart LR
    subgraph "Instruction Tuning Process"
        direction TB
        INPUT["Financial Task Instructions"]
        FINETUNE["Supervised Fine-tuning"]
        OUTPUT["Task-oriented Responses"]
        
        INPUT --> FINETUNE --> OUTPUT
    end
    
    subgraph "Instruction Datasets"
        direction TB
        SENT["Sentiment Analysis\nInstructions"]
        REL["Relation Extraction\nInstructions"]
        HEAD["Headline Analysis\nInstructions"]
        NER["Named Entity Recognition\nInstructions"]
        QA["Financial Q&A\nInstructions"]
    end
    
    SENT & REL & HEAD & NER & QA --> INPUT
```

Sources: [README.md:106-136](), [fingpt/FinGPT_RAG/instruct-FinGPT/README.md:1-53]()

The instruction tuning process in FinGPT involves:

1. **Instruction Dataset Creation**: Domain-specific instruction datasets are created for various financial tasks:
   - Sentiment analysis (76.8K training samples)
   - Financial relation extraction (27.6K training, 5.11K test samples)
   - Financial headline analysis (82.2K training, 20.5K test samples)
   - Financial named-entity recognition (511 training, 98 test samples)
   - Financial Q&A (17.1K training samples)

2. **Training Process**: The model is fine-tuned to follow these instructions using supervised learning, typically with DeepSpeed for distributed training.

Sources: [README.md:106-136](), [fingpt/FinGPT_RAG/instruct-FinGPT/README.md:4-53]()

## Training Infrastructure and Configuration

FinGPT's training process leverages several optimization techniques to enable efficient fine-tuning even on consumer hardware.

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        direction TB
        DATA["Dataset Loading & Preparation"]
        TOKENIZE["Tokenization & Preprocessing"]
        CONFIG["Training Configuration"]
        TRAIN["Training Loop"]
        EVAL["Evaluation"]
        SAVE["Model Saving"]
        
        DATA --> TOKENIZE --> TRAIN
        CONFIG --> TRAIN
        TRAIN --> EVAL
        EVAL --> TRAIN
        TRAIN --> SAVE
    end
    
    subgraph "Optimization Techniques"
        direction TB
        DS["DeepSpeed Integration"]
        GA["Gradient Accumulation"]
        PREC["Mixed Precision (FP16)"]
        CHECK["Gradient Checkpointing"]
        ZERO["ZeRO Optimizer"]
    end
    
    DS & GA & PREC & CHECK & ZERO -.-> TRAIN
```

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json:1-40](), [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:107-126]()

Key training configuration components include:

1. **DeepSpeed Integration**: FinGPT uses DeepSpeed for optimization and distributed training:
   ```json
   {
       "zero_optimization": {
           "stage": 2,
           "offload_optimizer": {
               "device": "none"
           },
           "offload_param": {
               "device": "none"
           }
       },
       "fp16": {
           "enabled": true
       },
       "activation_checkpointing": {
           "partition_activations": true,
           "contiguous_memory_optimization": true
       }
   }
   ```

2. **Training Arguments**: Includes batch size, learning rate, warmup ratio, and evaluation strategy:
   ```python
   training_args = TrainingArguments(
       output_dir=f'finetuned_models/{args.run_name}_{formatted_time}',
       logging_steps=args.log_interval,
       num_train_epochs=args.num_epochs,
       per_device_train_batch_size=args.batch_size,
       per_device_eval_batch_size=args.batch_size,
       gradient_accumulation_steps=args.gradient_accumulation_steps,
       learning_rate=args.learning_rate,
       weight_decay=args.weight_decay,
       warmup_ratio=args.warmup_ratio,
       lr_scheduler_type=args.scheduler,
       fp16=True,
       deepspeed=args.ds_config,
       evaluation_strategy=args.evaluation_strategy,
   )
   ```

3. **Model Optimization**: Several techniques are applied to optimize the training process:
   ```python
   model.gradient_checkpointing_enable()
   model.enable_input_require_grads()
   model.is_parallelizable = True
   model.model_parallel = True
   model.config.use_cache = False
   ```

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json:1-40](), [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:107-133](), [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh:1-21]()

## Task-Specific Fine-tuned Models

FinGPT provides several fine-tuned models for specific financial tasks, each optimized for different use cases.

### Financial Sentiment Analysis Models

The FinGPT Sentiment Analysis models (FinGPT v3.x) are fine-tuned to analyze sentiment in financial texts, particularly news and social media content.

```mermaid
flowchart TD
    subgraph "Sentiment Analysis Models"
        direction TB
        V31["FinGPT v3.1\nBase: ChatGLM2-6B"]
        V32["FinGPT v3.2\nBase: Llama2-7B"]
        V33["FinGPT v3.3\nBase: Llama2-13B"]
    end
    
    subgraph "Evaluation Datasets"
        direction TB
        FPB["Financial PhraseBank (FPB)"]
        FIQA["FiQA-SA"]
        TFNS["Twitter Financial News\nSentiment (TFNS)"]
        NWGI["News with GPT Instructions\n(NWGI)"]
    end
    
    V31 & V32 & V33 --> FPB & FIQA & TFNS & NWGI
    
    subgraph "Performance Metrics"
        direction TB
        ACC["Accuracy"]
        F1["F1 Score"]
    end
    
    FPB & FIQA & TFNS & NWGI --> ACC & F1
```

Sources: [README.md:72-97]()

Performance comparison of sentiment analysis models:

| Model | FPB (F1) | FiQA-SA (F1) | TFNS (F1) | NWGI (F1) | Training Hardware | Training Time | Cost |
|-------|----------|--------------|-----------|-----------|-------------------|--------------|------|
| FinGPT v3.3 (Llama2-13B) | **0.882** | 0.874 | **0.903** | **0.643** | 1 × RTX 3090 | 17.25 hours | $17.25 |
| FinGPT v3.2 (Llama2-7B) | 0.850 | 0.860 | 0.894 | 0.636 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT v3.1 (ChatGLM2-6B) | 0.855 | 0.850 | 0.875 | 0.642 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT 8-bit (Llama2) | 0.855 | 0.847 | 0.879 | 0.632 | 1 × RTX 3090 | 6.47 hours | $6.47 |
| FinGPT QLoRA (Llama2) | 0.777 | 0.752 | 0.828 | 0.583 | 1 × RTX 3090 | 4.15 hours | $4.15 |
| GPT-4 | 0.833 | 0.630 | 0.808 | - | - | - | - |
| FinBERT | 0.880 | 0.596 | 0.733 | 0.538 | 4 × NVIDIA K80 | - | - |

Sources: [README.md:83-97]()

### Multi-task Financial LLMs

FinGPT provides multi-task financial language models that can handle various financial NLP tasks using different base architectures.

```mermaid
flowchart LR
    subgraph "Base Models"
        direction TB
        LLAMA2["Llama2-7B"]
        FALCON["Falcon-7B"]
        BLOOM["Bloom-7B1"]
        MPT["MPT-7B"]
        CHATGLM["ChatGLM2-6B"]
        QWEN["Qwen-7B"]
    end
    
    subgraph "Multi-task Models"
        direction TB
        LLAMA2MT["fingpt-mt_llama2-7b_lora"]
        FALCONMT["fingpt-mt_falcon-7b_lora"]
        BLOOMMT["fingpt-mt_bloom-7b1_lora"]
        MPTMT["fingpt-mt_mpt-7b_lora"]
        CHATGLMMT["fingpt-mt_chatglm2-6b_lora"]
        QWENMT["fingpt-mt_qwen-7b_lora"]
    end
    
    LLAMA2 --> LLAMA2MT
    FALCON --> FALCONMT
    BLOOM --> BLOOMMT
    MPT --> MPTMT
    CHATGLM --> CHATGLMMT
    QWEN --> QWENMT
    
    subgraph "Supported Tasks"
        direction TB
        SENT["Financial Sentiment Analysis"]
        REL["Financial Relation Extraction"]
        HEAD["Financial Headline Classification"]
        NER["Financial Named Entity Recognition"]
    end
    
    LLAMA2MT & FALCONMT & BLOOMMT & MPTMT & CHATGLMMT & QWENMT --> SENT & REL & HEAD & NER
```

Sources: [README.md:139-148]()

These multi-task models support various financial NLP tasks:
- Financial sentiment analysis
- Financial relation extraction
- Financial headline classification
- Financial named entity recognition
- Financial Q&A

Sources: [README.md:122-136](), [README.md:139-148]()

### Stock Price Forecasting Models

The FinGPT Forecaster models are fine-tuned for predicting stock price movements based on financial news and market data.

```mermaid
flowchart TD
    subgraph "Forecaster Model Architecture"
        direction TB
        BASE["Llama2-7B Base Model"]
        LORA["LoRA Fine-tuning Layer"]
        FORECAST["FinGPT-Forecaster Model"]
        
        BASE --> LORA --> FORECAST
    end
    
    subgraph "Input Data"
        direction TB
        NEWS["Financial News"]
        PRICE["Historical Price Data"]
        FINANCIALS["Basic Financials"]
        
        NEWS & PRICE & FINANCIALS --> FORECAST
    end
    
    subgraph "Output"
        direction TB
        PRED["Price Movement Prediction"]
        POS["Positive Developments Analysis"]
        CONS["Potential Concerns Analysis"]
        ANAL["Market Analysis"]
        
        FORECAST --> PRED & POS & CONS & ANAL
    end
```

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb:1-111](), [README.md:31-33](), [README.md:51-68]()

The FinGPT Forecaster model:
1. Accepts multiple inputs:
   - Ticker symbol (e.g., AAPL, MSFT, NVDA)
   - Prediction date
   - Number of past weeks of market news to analyze
   - Optional basic financial data

2. Produces structured output:
   - Positive developments
   - Potential concerns
   - Price movement prediction
   - Detailed market analysis

Sources: [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb:59-114](), [README.md:51-68]()

## Performance and Hardware Requirements

FinGPT models are designed to be efficient and accessible, with performance that competes with or exceeds much larger proprietary models.

### Hardware Efficiency

```mermaid
flowchart LR
    subgraph "Hardware Requirements"
        direction TB
        CONSUMER["Consumer Hardware\n(e.g., RTX 3090)"]
        DATACENTER["Data Center Hardware\n(e.g., A100)"]
    end
    
    subgraph "Training Optimizations"
        direction TB
        BIT8["8-bit Training"]
        QLORA["QLoRA (4-bit)"]
        LORA["Standard LoRA"]
    end
    
    CONSUMER --> BIT8 & QLORA
    DATACENTER --> LORA
    
    subgraph "Model Sizes"
        direction TB
        SMALL["Small Models\n(~7B parameters)"]
        MEDIUM["Medium Models\n(~13B parameters)"]
    end
    
    BIT8 & QLORA --> SMALL
    LORA --> SMALL & MEDIUM
```

Sources: [README.md:76-99]()

Notable efficiency achievements:
- FinGPT v3.3 (Llama2-13B): Trainable on a single RTX 3090 GPU
- 8-bit and QLoRA variants: Enable training on consumer hardware with minimal performance loss
- Training times ranging from 4-17 hours for sentiment models on consumer hardware

Sources: [README.md:76-99](), [README.md:150-152]()

### Performance Comparison with Larger Models

The fine-tuned FinGPT models achieve performance that competes with or exceeds much larger proprietary models:

| Model | Params | FPB (F1) | Training Cost | 
|-------|--------|----------|---------------|
| FinGPT v3.3 | 13B | 0.882 | ~$17 |
| GPT-4 | ~1T | 0.833 | - |
| BloombergGPT | 50B | 0.511 | ~$2.67M |
| Llama2-7B (base) | 7B | 0.390 | ~$4.23M |

Sources: [README.md:83-97]()

This performance advantage demonstrates the effectiveness of domain-specific fine-tuning with efficient techniques like LoRA, which enables:
1. Faster adaptation to new data
2. Lower computational requirements
3. Better performance on specialized financial tasks
4. Affordable fine-tuning even on consumer hardware

Sources: [README.md:42-48]()

## Conclusion

FinGPT's approach to models and fine-tuning represents a balance between performance, efficiency, and accessibility. By leveraging parameter-efficient fine-tuning techniques like LoRA and instruction tuning, FinGPT delivers state-of-the-art performance on financial tasks while requiring significantly less computational resources than training models from scratch.

This approach enables frequent model updates to incorporate new financial data, making it particularly suitable for the dynamic nature of financial markets where timely information is crucial for accurate analysis and prediction.

---

# Page: Base Models and Adaptations

# Base Models and Adaptations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [fingpt/FinGPT_Forecaster/data.py](fingpt/FinGPT_Forecaster/data.py)
- [fingpt/FinGPT_Forecaster/data_infererence_fetch.py](fingpt/FinGPT_Forecaster/data_infererence_fetch.py)
- [fingpt/FinGPT_Forecaster/data_pipeline.py](fingpt/FinGPT_Forecaster/data_pipeline.py)
- [fingpt/FinGPT_Forecaster/demo.ipynb](fingpt/FinGPT_Forecaster/demo.ipynb)
- [fingpt/FinGPT_Forecaster/indices.py](fingpt/FinGPT_Forecaster/indices.py)
- [fingpt/FinGPT_Forecaster/prompt.py](fingpt/FinGPT_Forecaster/prompt.py)
- [fingpt/FinGPT_Forecaster/train_lora.py](fingpt/FinGPT_Forecaster/train_lora.py)
- [fingpt/FinGPT_Forecaster/utils.py](fingpt/FinGPT_Forecaster/utils.py)

</details>



This page details the base Large Language Models (LLMs) used in the FinGPT framework and the strategies employed to adapt them for financial tasks. While the next page [LoRA Fine-tuning Process](#2.2) provides deeper details on the specific implementation of Low-Rank Adaptation, this page focuses on the base model selection, characteristics, and the adaptation approaches used across the FinGPT ecosystem.

## Base Models Overview

FinGPT leverages a variety of open-source LLMs as foundation models, each with distinct characteristics that make them suitable for different financial applications. Rather than training models from scratch (which would be prohibitively expensive), FinGPT adopts a lightweight adaptation approach that fine-tunes existing pre-trained models for financial domain tasks.

```mermaid
flowchart LR
    subgraph "Open-Source Base Models"
        direction TB
        Llama2["Llama-2
        2T tokens, 4096 ctx"]
        
        Falcon["Falcon
        1.5T tokens, 2048 ctx"]
        
        MPT["MPT
        1T tokens, 2048 ctx"]
        
        Bloom["Bloom
        366B tokens, 2048 ctx"]
        
        ChatGLM2["ChatGLM2
        1.4T tokens, 32K ctx"]
        
        Qwen["Qwen
        2.2T tokens, 8K ctx"]
        
        InternLM["InternLM
        1.8T tokens, 8K ctx"]
    end
    
    subgraph "Market Focus"
        EnglishMarket["English Financial Markets"]
        ChineseMarket["Chinese Financial Markets"]
    end
    
    Llama2 & Falcon & MPT & Bloom --> EnglishMarket
    ChatGLM2 & Qwen & InternLM --> ChineseMarket
```

Base Model Selection in FinGPT

Sources: [README.md:198-209]()

### Supported Base Models

FinGPT supports a range of base models, each with different strengths and characteristics:

| Base Model | Pretraining Tokens | Context Length | Key Advantages | Model Sizes | Primary Applications |
|------------|-------------------|----------------|----------------|-------------|---------------------|
| Llama-2    | 2 Trillion        | 4,096 tokens   | Excels on English-based market data | 7B, 13B | Financial Sentiment Analysis, Robo-Advisor |
| Falcon     | 1.5 Trillion      | 2,048 tokens   | Resource-efficient with high-quality results | 7B | Financial Sentiment Analysis |
| MPT        | 1 Trillion        | 2,048 tokens   | High throughput efficiency and stable convergence | 7B | Financial Sentiment Analysis |
| Bloom      | 366 Billion       | 2,048 tokens   | Open multilingual capabilities | 7B1 | Financial Sentiment Analysis |
| ChatGLM2   | 1.4 Trillion      | 32,000 tokens  | Exceptional Chinese language capabilities | 6B | Financial Sentiment Analysis, Report Summary |
| Qwen       | 2.2 Trillion      | 8,000 tokens   | Fast response and high accuracy on Chinese text | 7B | Financial Sentiment Analysis |
| InternLM   | 1.8 Trillion      | 8,000 tokens   | Flexible workflow construction | 7B | Financial Sentiment Analysis |

Sources: [README.md:198-209](), [README.md:38-95]()

### Base Model Performance Comparison

The following table compares the performance of different base models on financial sentiment analysis benchmarks after being fine-tuned with the same instruction template:

| Benchmark Dataset | Llama2 | Falcon | MPT | Bloom | ChatGLM2 | Qwen | InternLM |
|-------------------|--------|--------|-----|-------|----------|------|----------|
| FPB (F1/Acc)      | 0.863/0.863 | 0.846/0.849 | **0.872/0.872** | 0.810/0.810 | 0.850/0.849 | 0.854/0.854 | 0.709/0.714 |
| FiQA-SA (F1/Acc)  | **0.871**/0.855 | 0.840/0.811 | 0.863/0.844 | 0.771/0.753 | 0.864/**0.862** | 0.867/0.851 | 0.679/0.687 |
| TFNS (F1/Acc)      | 0.896/0.895 | 0.893/0.893 | **0.907/0.907** | 0.840/0.840 | 0.859/0.858 | 0.883/0.882 | 0.729/0.731 |
| NWGI (F1/Acc)      | **0.649/0.651** | 0.636/0.638 | 0.640/0.641 | 0.573/0.574 | 0.619/0.629 | 0.638/0.643 | 0.498/0.503 |

Sources: [README.md:212-217]()

## Adaptation Strategies

FinGPT employs several adaptation strategies to specialize base models for financial tasks, with Low-Rank Adaptation (LoRA) being the primary method due to its efficiency and effectiveness.

```mermaid
flowchart TB
    subgraph "FinGPT Adaptation Workflow"
        direction LR
        BaseModel["Base Model Selection"]
        ModelLoading["Model Loading"]
        LoRAConfig["LoRA Configuration"]
        TaskSpecific["Task-Specific Training"]
        Evaluation["Model Evaluation"]
        Save["Save Adapter Weights"]
        
        BaseModel --> ModelLoading
        ModelLoading --> LoRAConfig
        LoRAConfig --> TaskSpecific
        TaskSpecific --> Evaluation
        Evaluation --> Save
    end
    
    subgraph "Code Elements"
        AutoModelForCausalLM["AutoModelForCausalLM.from_pretrained()"]
        LoraConfigObject["LoraConfig
        r=8, lora_alpha=16"]
        PeftModel["get_peft_model()"]
        TargetModules["target_modules dictionary
        by model type"]
        TrainerObject["Trainer with
        GenerationEvalCallback"]
    end
    
    ModelLoading -.-> AutoModelForCausalLM
    LoRAConfig -.-> LoraConfigObject
    LoRAConfig -.-> TargetModules
    TaskSpecific -.-> PeftModel
    TaskSpecific -.-> TrainerObject
```

FinGPT Adaptation Workflow and Code Integration

Sources: [train_lora.py:82-196](), [utils.py:9-16]()

### Low-Rank Adaptation (LoRA)

LoRA is the primary adaptation method in FinGPT, offering several advantages:

1. **Parameter Efficiency**: LoRA fine-tunes only a small subset of adapter parameters (typically <1% of the original model parameters)
2. **Cost Effectiveness**: Fine-tuning with LoRA costs under $300, compared to millions for full model retraining
3. **Fast Training**: The reduced parameter count enables training on consumer-grade hardware like a single RTX 3090
4. **Modularity**: Adapter weights can be swapped without changing the base model

The implementation uses the PEFT (Parameter-Efficient Fine-Tuning) library, with specific configurations for different base models:

```python
# LoRA target modules by model type
lora_module_dict = {
    'chatglm2': ['query_key_value'],
    'llama2': [
        'q_proj', 'k_proj', 'v_proj',
        'o_proj', 'gate_proj', 'up_proj', 'down_proj',
    ],
}
```

Sources: [utils.py:9-16](), [README.md:44]()

Key LoRA hyperparameters used in FinGPT:

- **Rank (r)**: 8 - determines the rank of the low-rank matrices
- **Alpha (lora_alpha)**: 16 - scaling factor for the LoRA adaptation
- **Dropout (lora_dropout)**: 0.1 - regularization to prevent overfitting

Sources: [train_lora.py:157-166]()

### Instruction Tuning

In addition to LoRA, FinGPT employs instruction tuning to make models more responsive to financial task specifications. This involves fine-tuning models with carefully designed instruction-response pairs, teaching them to follow specific financial analysis instructions.

This approach is particularly important for the FinGPT-Forecaster and multi-task models, enabling them to understand and respond to complex financial queries.

Sources: [README.md:31-33](), [README.md:113-137]()

### RLHF (Reinforcement Learning from Human Feedback)

While not fully implemented across all models, FinGPT's roadmap includes RLHF as a key adaptation strategy. RLHF enables models to learn from human preferences and feedback, which is crucial for personalizing financial advice based on individual risk profiles and investment preferences.

Sources: [README.md:48]()

## Task-Specific Models and Adaptations

```mermaid
graph TB
    subgraph "Base Models"
        Llama2["Llama-2"]
        Falcon["Falcon"]
        MPT["MPT"]
        Bloom["Bloom"]
        ChatGLM2["ChatGLM2"]
        Qwen["Qwen"]
    end
    
    subgraph "Fine-tuning Methods"
        LoRA["Low-Rank Adaptation
        (PEFT Library)"]
        InstTuning["Instruction Tuning"]
    end
    
    subgraph "Task-Specific Models"
        FinGPTv3_Sent["FinGPT_v3.3
        (Sentiment Analysis)"]
        
        FinGPT_MT["FinGPT Multi-task
        (NER/RE/Classification)"]
        
        FinGPT_Forecaster["FinGPT-Forecaster
        (Stock Prediction)"]
    end
    
    Llama2 -- "13B LoRA" --> FinGPTv3_Sent
    
    Llama2 & Falcon & MPT & Bloom & ChatGLM2 & Qwen -- "7B LoRA" --> FinGPT_MT
    
    Llama2 -- "7B LoRA + Instruction Tuning" --> FinGPT_Forecaster
```

FinGPT Task-Specific Models and Their Base Model Sources

Sources: [README.md:140-148](), [README.md:76-96](), [README.md:31-33]()

FinGPT offers several task-specific adapted models, each fine-tuned from a specific base model:

### Multi-Task Financial Models

These models are fine-tuned to handle multiple financial NLP tasks including sentiment analysis, relation extraction, headline classification, and named entity recognition.

| Model | Base Model | Adaptation | Available Tasks |
|-------|------------|------------|----------------|
| fingpt-mt_llama2-7b_lora | Llama-2 7B | LoRA | Multi-task |
| fingpt-mt_falcon-7b_lora | Falcon 7B | LoRA | Multi-task |
| fingpt-mt_bloom-7b1_lora | Bloom 7B1 | LoRA | Multi-task |
| fingpt-mt_mpt-7b_lora | MPT 7B | LoRA | Multi-task |
| fingpt-mt_chatglm2-6b_lora | ChatGLM2 6B | LoRA | Multi-task |
| fingpt-mt_qwen-7b_lora | Qwen 7B | LoRA | Multi-task |

Sources: [README.md:140-146]()

### Sentiment Analysis Models

The FinGPT v3.x series are specialized in financial sentiment analysis, with FinGPT v3.3 (based on Llama-2 13B) achieving the best results:

| Model | Base Model | F1 Score (FPB) | Training Hardware | Training Time | Cost |
|-------|------------|----------------|------------------|---------------|------|
| FinGPT v3.3 | Llama-2 13B | 0.882 | 1 × RTX 3090 | 17.25 hours | $17.25 |
| FinGPT v3.2 | Llama-2 7B | 0.850 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT v3.1 | ChatGLM2 6B | 0.855 | 1 × A100 | 5.5 hours | $22.55 |

Sources: [README.md:84-95]()

### Forecasting Models

The FinGPT-Forecaster model is adapted from Llama-2 7B using both LoRA and instruction tuning, specialized for stock price prediction based on financial news and market data.

| Model | Base Model | Adaptation | Prediction Task |
|-------|------------|------------|----------------|
| fingpt-forecaster_dow30_llama2-7b_lora | Llama-2 7B | LoRA + Instruction Tuning | DOW 30 Stock Forecasting |

Sources: [README.md:31-33](), [README.md:148](), [fingpt/FinGPT_Forecaster/demo.ipynb:45-65]()

## Loading and Using Adapted Models

FinGPT provides a straightforward way to load and use the adapted models. The process involves:

1. Loading the base model
2. Loading the LoRA adapter weights
3. Running inference with the adapted model

Example code for loading a FinGPT-Forecaster model:

```python
# Load base model
base_model = AutoModelForCausalLM.from_pretrained(
    'meta-llama/Llama-2-7b-chat-hf',
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.float16,   
)

# Load LoRA adapter
from peft import PeftModel
model = PeftModel.from_pretrained(base_model, 'FinGPT/fingpt-forecaster_dow30_llama2-7b_lora')
model = model.eval()

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained('meta-llama/Llama-2-7b-chat-hf')
tokenizer.padding_side = "right"
tokenizer.pad_token_id = tokenizer.eos_token_id
```

Sources: [fingpt/FinGPT_Forecaster/demo.ipynb:45-77]()

## Conclusion

FinGPT's approach to base models and adaptations embodies the project's philosophy of democratizing financial AI. By leveraging open-source base models and efficient adaptation techniques like LoRA, FinGPT provides high-quality financial language models at a fraction of the cost of training from scratch.

The flexibility to choose different base models allows users to select the most appropriate foundation for their specific language requirements and financial tasks, while the lightweight adaptation methods enable timely updates to incorporate new market data.

For more detailed information on the LoRA fine-tuning process used in FinGPT, see the next page [LoRA Fine-tuning Process](#2.2).

Sources: [README.md:44-47]()

---

# Page: LoRA Fine-tuning Process

# LoRA Fine-tuning Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb](fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Training.ipynb](fingpt/FinGPT_Forecaster/AAAI-Good-Data/Training.ipynb)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json](fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh](fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py](fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py](fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/yes.gitkeep](fingpt/FinGPT_Forecaster/AAAI-Good-Data/yes.gitkeep)
- [fingpt/FinGPT_Forecaster/data.py](fingpt/FinGPT_Forecaster/data.py)
- [fingpt/FinGPT_Forecaster/data_infererence_fetch.py](fingpt/FinGPT_Forecaster/data_infererence_fetch.py)
- [fingpt/FinGPT_Forecaster/data_pipeline.py](fingpt/FinGPT_Forecaster/data_pipeline.py)
- [fingpt/FinGPT_Forecaster/demo.ipynb](fingpt/FinGPT_Forecaster/demo.ipynb)
- [fingpt/FinGPT_Forecaster/indices.py](fingpt/FinGPT_Forecaster/indices.py)
- [fingpt/FinGPT_Forecaster/prompt.py](fingpt/FinGPT_Forecaster/prompt.py)
- [fingpt/FinGPT_Forecaster/train_lora.py](fingpt/FinGPT_Forecaster/train_lora.py)
- [fingpt/FinGPT_Forecaster/utils.py](fingpt/FinGPT_Forecaster/utils.py)

</details>



This document explains the Low-Rank Adaptation (LoRA) fine-tuning approach used in FinGPT for efficient adaptation of large language models to financial tasks. LoRA is a parameter-efficient technique that enables fine-tuning large models while updating only a small number of parameters. For information about instruction tuning, see [Instruction Tuning](#2.3).

## What is LoRA and Why Use It?

LoRA (Low-Rank Adaptation) is a fine-tuning technique that adds trainable low-rank decomposition matrices to the frozen weights of a pre-trained language model. This approach offers several advantages:

1. **Efficiency**: Only trains a small subset of parameters (typically <1% of the original model)
2. **Performance**: Achieves comparable performance to full fine-tuning
3. **Storage**: Requires significantly less storage space for fine-tuned models
4. **Adaptability**: Enables quick adaptation to new domains or tasks

In FinGPT, LoRA is particularly valuable for adapting foundation models to specialized financial tasks without the computational burden of full fine-tuning.

```mermaid
flowchart TD
    subgraph "LoRA Concept"
        PT["Pretrained Weights (Frozen)"] 
        LR["Low-Rank Matrices (Trainable)"]
        FT["Effective Fine-tuned Weights"]
        PT --> FT
        LR --> FT
    end
    
    subgraph "Benefits"
        direction LR
        B1["Parameter Efficiency"]
        B2["Comparable Performance"]
        B3["Storage Efficiency"]
        B4["Quick Adaptation"]
    end
```

Sources: [fingpt/FinGPT_Forecaster/train_lora.py:148-167](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:130-146]().

## LoRA Configuration in FinGPT

The LoRA implementation in FinGPT is built on the `peft` (Parameter-Efficient Fine-Tuning) library. The configuration is specified through the `LoraConfig` class with key parameters:

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `task_type` | `TaskType.CAUSAL_LM` | Specifies the task type (causal language modeling) |
| `r` | 8 | Rank of the low-rank decomposition matrices |
| `lora_alpha` | 16 | Scaling factor for the LoRA layers |
| `lora_dropout` | 0.1 | Dropout probability for LoRA layers |
| `target_modules` | Model-specific | List of model modules to apply LoRA to |
| `bias` | 'none' | Whether to train bias terms |

### Model-Specific Target Modules

FinGPT supports multiple base models, each with its specific set of target modules for LoRA:

```mermaid
graph LR
    subgraph "Model Types"
        LM["Base Language Models"]
    end
    
    subgraph "Target Modules"
        subgraph "LLaMA-2"
            LLM2_1["q_proj"]
            LLM2_2["k_proj"]
            LLM2_3["v_proj"]
            LLM2_4["o_proj"]
            LLM2_5["gate_proj"]
            LLM2_6["up_proj"]
            LLM2_7["down_proj"]
        end
        
        subgraph "LLaMA-3"
            LLM3_1["q_proj"]
            LLM3_2["k_proj"]
            LLM3_3["v_proj"]
            LLM3_4["o_proj"]
            LLM3_5["gate_proj"]
            LLM3_6["up_proj"]
            LLM3_7["down_proj"]
        end
        
        subgraph "ChatGLM2"
            CGLM["query_key_value"]
        end
    end
    
    LM --> LLM2_1
    LM --> LLM3_1
    LM --> CGLM
```

The target modules are defined in the `lora_module_dict` in the utilities file:

Sources: [fingpt/FinGPT_Forecaster/utils.py:9-16](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py:9-19]().

## LoRA Training Process

The LoRA fine-tuning process in FinGPT follows these key steps:

```mermaid
flowchart TD
    A["1. Load Base Model"] --> B["2. Apply LoRA Configuration"]
    B --> C["3. Prepare Model and Dataset"]
    C --> D["4. Configure Training Parameters"]
    D --> E["5. Execute Training"]
    E --> F["6. Save LoRA Weights"]
    
    subgraph "Key Components"
        G["PeftModel"]
        H["LoraConfig"]
        I["TrainingArguments"]
        J["Trainer"]
    end
    
    H --- B
    G --- B
    I --- D
    J --- E
```

### 1. Loading the Base Model

The first step is to load a pre-trained language model using the Hugging Face `AutoModelForCausalLM` class:

```python
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.float16,   
)
```

### 2. Applying LoRA Configuration

Once the base model is loaded, LoRA is applied using the `peft` library:

```python
peft_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    inference_mode=False,
    r=8,
    lora_alpha=16,
    lora_dropout=0.1,
    target_modules=lora_module_dict[args.base_model],
    bias='none',
)
model = get_peft_model(model, peft_config)
```

### 3. Model Preparation

The model is prepared for training by enabling gradient checkpointing and setting parallelization options:

```python
model.gradient_checkpointing_enable()
model.enable_input_require_grads()
model.is_parallelizable = True
model.model_parallel = True
model.config.use_cache = False
```

### 4. Training Configuration

Training parameters are set using the Hugging Face `TrainingArguments` class, which includes learning rate, batch size, evaluation strategy, and more:

```python
training_args = TrainingArguments(
    output_dir=f'finetuned_models/{args.run_name}_{formatted_time}',
    logging_steps=args.log_interval,
    num_train_epochs=args.num_epochs,
    per_device_train_batch_size=args.batch_size,
    gradient_accumulation_steps=args.gradient_accumulation_steps,
    learning_rate=args.learning_rate,
    weight_decay=args.weight_decay,
    warmup_ratio=args.warmup_ratio,
    # Additional parameters...
)
```

### 5. Training Execution

Training is executed using the Hugging Face `Trainer` class:

```python
trainer = Trainer(
    model=model, 
    args=training_args, 
    train_dataset=dataset['train'],
    eval_dataset=dataset['test'], 
    tokenizer=tokenizer,
    data_collator=DataCollatorForSeq2Seq(
        tokenizer, padding=True,
        return_tensors="pt"
    ),
    callbacks=[...]
)

trainer.train()
```

### 6. Saving the LoRA Model

After training, the LoRA-adapted model is saved:

```python
model.save_pretrained(training_args.output_dir)
```

Sources: [fingpt/FinGPT_Forecaster/train_lora.py:86-195](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:72-173]().

## Data Processing for LoRA Fine-tuning

Before fine-tuning, data must be properly processed:

```mermaid
flowchart LR
    A["Raw Financial Data"] --> B["Tokenization"]
    B --> C["Input IDs"]
    C --> D["Label IDs"]
    D --> E["Data Filtering"]
    E --> F["Training Dataset"]
    
    subgraph "Tokenization Process"
        G["Prompt Encoding"]
        H["Answer Encoding"]
        I["Concatenation"]
        J["Label Creation"]
        
        G --> I
        H --> I
        I --> J
    end
```

The data processing is handled by the `tokenize` function:

```python
def tokenize(args, tokenizer, feature):
    prompt_ids = tokenizer.encode(
        feature['prompt'].strip(), padding=False,
        max_length=args.max_length, truncation=True
    )
    
    target_ids = tokenizer.encode(
        feature['answer'].strip(), padding=False,
        max_length=args.max_length, truncation=True, add_special_tokens=False
    )
    
    input_ids = prompt_ids + target_ids
    exceed_max_length = len(input_ids) >= args.max_length
    
    # Add EOS Token
    if input_ids[-1] != tokenizer.eos_token_id and not exceed_max_length:
        input_ids.append(tokenizer.eos_token_id)
    
    label_ids = [tokenizer.pad_token_id] * len(prompt_ids) + input_ids[len(prompt_ids):]
    
    return {
        "input_ids": input_ids,
        "labels": label_ids,
        "exceed_max_length": exceed_max_length
    }
```

After tokenization, extremely long sequences are filtered out to avoid memory issues:

```python
dataset = dataset.filter(lambda x: not x['exceed_max_length'])
```

Sources: [fingpt/FinGPT_Forecaster/utils.py:19-44](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py:22-46]().

## Inference with LoRA-Tuned Models

Inference with LoRA-tuned models involves loading both the base model and the LoRA weights:

```mermaid
flowchart TD
    A["1. Load Base Model"] --> B["2. Load LoRA Weights"]
    B --> C["3. Merge for Inference"]
    C --> D["4. Generate Predictions"]
    
    E["Base Model Weights"] --> A
    F["LoRA Weights"] --> B
    
    subgraph "Inference Components"
        G["PeftModel"]
        H["AutoTokenizer"]
        I["model.generate()"]
    end
    
    G --- B
    H --- D
    I --- D
```

The code for loading a LoRA-tuned model:

```python
base_model = AutoModelForCausalLM.from_pretrained(
    'meta-llama/Llama-2-7b-chat-hf',
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.float16,   
)

model = PeftModel.from_pretrained(base_model, 'FinGPT/fingpt-forecaster_dow30_llama2-7b_lora')
model = model.eval()
```

For generating predictions:

```python
def test_demo(model, tokenizer, prompt):
    inputs = tokenizer(
        prompt, return_tensors='pt',
        padding=False, max_length=4096
    )
    inputs = {key: value.to(model.device) for key, value in inputs.items()}
        
    res = model.generate(
        **inputs, max_length=4096, do_sample=True,
        eos_token_id=tokenizer.eos_token_id,
        use_cache=True
    )
    output = tokenizer.decode(res[0], skip_special_tokens=True)
    return output
```

Sources: [fingpt/FinGPT_Forecaster/demo.ipynb:44-76](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb]().

## Evaluation and Monitoring

During and after LoRA fine-tuning, models are evaluated using multiple metrics:

1. **Binary Accuracy**: For directional prediction tasks (up/down)
2. **Mean Squared Error**: For numerical prediction accuracy
3. **Rouge Scores**: For text generation quality

The evaluation is implemented through a custom callback that runs during training:

```python
class GenerationEvalCallback(TrainerCallback):
    def __init__(self, eval_dataset, ignore_until_epoch=0):
        self.eval_dataset = eval_dataset
        self.ignore_until_epoch = ignore_until_epoch
    
    def on_evaluate(self, args, state: TrainerState, control: TrainerControl, **kwargs):
        # Generation evaluation logic
        # ...
        metrics = calc_metrics(reference_texts, generated_texts)
        wandb.log(metrics, step=state.global_step)
```

The metrics calculated include:

```python
bin_acc = accuracy_score(gts_dict['prediction_binary'], answers_dict['prediction_binary'])
mse = mean_squared_error(gts_dict['prediction'], answers_dict['prediction'])
pros_rouge_scores = calc_rouge_score(gts_dict['positive developments'], answers_dict['positive developments'])
cons_rouge_scores = calc_rouge_score(gts_dict['potential concerns'], answers_dict['potential concerns'])
anal_rouge_scores = calc_rouge_score(gts_dict['analysis'], answers_dict['analysis'])
```

These metrics are used to track model performance during training and to compare different fine-tuning approaches.

Sources: [fingpt/FinGPT_Forecaster/train_lora.py:34-79](). [fingpt/FinGPT_Forecaster/utils.py:125-161](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py:137-173]().

## Supported Base Models and Use Cases

FinGPT currently supports LoRA fine-tuning for the following base models:

| Model | Architecture | Target Modules | Primary Use Case |
|-------|-------------|----------------|------------------|
| LLaMA-2 | Decoder-only | q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj | Stock price forecasting, sentiment analysis |
| LLaMA-3 | Decoder-only | q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj | Enhanced stock forecasting |
| ChatGLM2 | Decoder-only | query_key_value | Chinese market analysis |

The fine-tuned models are primarily used for financial forecasting tasks, including:

1. Stock price movement prediction
2. Sentiment analysis of financial news
3. Analysis of market trends based on news and financial data

Sources: [fingpt/FinGPT_Forecaster/utils.py:9-16](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py:9-19](). 

## Common Issues and Solutions

When using LoRA fine-tuning in FinGPT, you might encounter these common issues:

| Issue | Solution |
|-------|----------|
| Out-of-memory errors | Reduce batch size or use gradient accumulation |
| Long training times | Use a smaller value for `r` or target fewer modules |
| Poor performance | Increase `r` or fine-tune more modules |
| Loading errors | Ensure base model matches the one used for training |

The training configuration parameters can be adjusted through command-line arguments:

```python
parser.add_argument("--batch_size", default=4, type=int, help="The train batch size per device")
parser.add_argument("--learning_rate", default=1e-4, type=float, help="The learning rate")
parser.add_argument("--gradient_accumulation_steps", default=8, type=int)
```

Sources: [fingpt/FinGPT_Forecaster/train_lora.py:199-219](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py:176-200]().

## Extending LoRA to New Models

To extend LoRA fine-tuning to new base models in FinGPT:

1. Identify the appropriate target modules in the new model architecture
2. Add them to the `lora_module_dict` in `utils.py`
3. Update the `parse_model_name` function to handle the new model
4. Use the same training process with the new model

This extensible design allows FinGPT to incorporate new models as they become available.

Sources: [fingpt/FinGPT_Forecaster/utils.py:9-16](). [fingpt/FinGPT_Forecaster/utils.py:47-54](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py:9-19](). [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py:49-57]().

---

# Page: Instruction Tuning

# Instruction Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [fingpt/FinGPT_RAG/README.md](fingpt/FinGPT_RAG/README.md)
- [fingpt/FinGPT_RAG/assets/framework.jpg](fingpt/FinGPT_RAG/assets/framework.jpg)
- [fingpt/FinGPT_RAG/assets/instruction_following_dataset.jpg](fingpt/FinGPT_RAG/assets/instruction_following_dataset.jpg)
- [fingpt/FinGPT_RAG/assets/showcase.png](fingpt/FinGPT_RAG/assets/showcase.png)
- [fingpt/FinGPT_RAG/instruct-FinGPT/README.md](fingpt/FinGPT_RAG/instruct-FinGPT/README.md)
- [fingpt/FinGPT_RAG/instruct-FinGPT/chat.py](fingpt/FinGPT_RAG/instruct-FinGPT/chat.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/convert_llama_weights_to_hf.py](fingpt/FinGPT_RAG/instruct-FinGPT/convert_llama_weights_to_hf.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/infer.sh](fingpt/FinGPT_RAG/instruct-FinGPT/infer.sh)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot_torch.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot_torch.py)
- [fingpt/FinGPT_RAG/instruct-FinGPT/inference/chatbot.py](fingpt/FinGPT_RAG/instruct-FinGPT/inference/chatbot.py)

</details>



This page documents the instruction tuning process within the FinGPT framework, which enables general-purpose large language models (LLMs) to understand and respond to finance-specific instructions. For information about the LoRA fine-tuning process specifically, see [LoRA Fine-tuning Process](#2.2).

## Introduction

Instruction tuning is a crucial technique in the FinGPT ecosystem that adapts pre-trained language models to follow financial task-specific instructions. This process transforms general-purpose LLMs into financial domain experts capable of performing specialized tasks such as sentiment analysis, relation extraction, and named entity recognition in the financial context.

```mermaid
flowchart TD
    subgraph "Instruction Tuning Process"
        direction LR
        A["Base LLM"] --> |"Format Dataset\nwith Instructions"| B["Instruction Dataset"]
        B --> |"Fine-tune with\nLoRA"| C["Instruction-tuned\nFinancial LLM"]
        C --> D["Finance-specific\nTasks"]
    end
    
    D --> D1["Financial Sentiment\nAnalysis"]
    D --> D2["Financial Relation\nExtraction"]
    D --> D3["Financial Headline\nClassification"]
    D --> D4["Financial Named Entity\nRecognition"]
    D --> D5["Financial Q&A"]
```

Sources: [README.md:106-118](), [fingpt/FinGPT_RAG/instruct-FinGPT/README.md:1-13]()

## Instruction Tuning Datasets

FinGPT uses several specialized financial datasets converted into instruction format for tuning. These datasets cover various financial NLP tasks and are formatted as input-output pairs where the input contains a specific instruction.

| Dataset | Train Rows | Test Rows | Description |
|---------|------------|-----------|-------------|
| fingpt-sentiment-train | 76.8K | N/A | Sentiment Analysis Training Instructions |
| fingpt-finred | 27.6k | 5.11k | Financial Relation Extraction Instructions |
| fingpt-headline | 82.2k | 20.5k | Financial Headline Analysis Instructions |
| fingpt-ner | 511 | 98 | Financial Named-Entity Recognition Instructions |
| fingpt-fiqa_qa | 17.1k | N/A | Financial Q&A Instructions |
| fingpt-fineval | 1.06k | 265 | Chinese Multiple-Choice Questions Instructions |

Each instruction is formatted to guide the model toward producing the expected output for a specific financial task. For example:

```
Human: What is the sentiment of this financial news? Please choose an answer from {negative/neutral/positive}: 
"Glaxo's ViiV Healthcare Signs China Manufacturing Deal With Desano" 
Assistant: 
```

Sources: [README.md:106-118]()

## Instruction Tuning Process

The instruction tuning process in FinGPT adapts large language models to financial tasks through specialized fine-tuning with an instruction-following format. The process includes dataset preparation, model fine-tuning (typically using LoRA for efficiency), and evaluation.

```mermaid
flowchart TD
    subgraph "FinGPT Instruction Tuning Pipeline"
        A["Financial Data"] --> B["Dataset Formatting"]
        B --> C["Instruction-based\nFormatting"]
        C --> D["Fine-tuning Process"]
        D --> E["LoRA Parameters"]
        D --> F["Training Configuration"]
        E & F --> G["Fine-tuned Model"]
        G --> H["Inference & Evaluation"]
    end
    
    subgraph "Training Configuration Details"
        F1["Learning Rate: 1e-5"]
        F2["Weight Decay: 0.1"]
        F3["Epochs: 2"]
        F4["Batch Size: 4"]
        F5["Sequence Length: 512"]
        F --> F1 & F2 & F3 & F4 & F5
    end
    
    subgraph "LoRA Configuration"
        E1["LoRA Dimension: 128"]
        E2["LoRA Module: model.layers"]
        E --> E1 & E2
    end
```

Sources: [fingpt/FinGPT_RAG/instruct-FinGPT/README.md:4-44]()

### Training Implementation

The instruction tuning process can be initiated using the training script provided in the repository:

```bash
python train.py --actor-model /path/to/llama7b --deployment-type single_node --output-dir checkpoints
```

The process supports various deployment types, from single GPU to multi-node setups, to accommodate different computational resources. The training parameters can be configured through shell scripts such as `run_sent-llama-7b.sh` which sets hyperparameters like learning rate, weight decay, and LoRA dimensions.

Key training parameters include:
- Learning rate: 1e-5
- Weight decay: 0.1
- Training epochs: 2
- Batch size: 4
- Sequence length: 512
- LoRA dimension: 128
- Model layers for adaptation: `model.layers`

The training utilizes DeepSpeed for optimization and supports Zero Redundancy Optimizer (ZeRO) to reduce memory requirements.

Sources: [fingpt/FinGPT_RAG/instruct-FinGPT/README.md:6-44]()

## Multi-task and Single-task Models

FinGPT provides both multi-task and single-task instruction-tuned models, each designed for different use cases.

### Multi-task Models
These models are fine-tuned on multiple financial tasks simultaneously, making them versatile for various financial NLP applications:

| Model | Base LLM | Adaptation Method | Function |
|-------|----------|-------------------|----------|
| fingpt-mt_llama2-7b_lora | Llama-2 7B | LoRA | Multi-Task |
| fingpt-mt_falcon-7b_lora | Falcon 7B | LoRA | Multi-Task |
| fingpt-mt_bloom-7b1_lora | Bloom 7B1 | LoRA | Multi-Task |
| fingpt-mt_mpt-7b_lora | MPT 7B | LoRA | Multi-Task |
| fingpt-mt_chatglm2-6b_lora | ChatGLM2 6B | LoRA | Multi-Task |
| fingpt-mt_qwen-7b_lora | Qwen 7B | LoRA | Multi-Task |

### Single-task Models
These models are specialized for specific tasks and often achieve higher performance on their target task:

| Model | Base LLM | Adaptation Method | Function |
|-------|----------|-------------------|----------|
| fingpt-sentiment_llama2-13b_lora | Llama-2 13B | LoRA | Sentiment Analysis |
| fingpt-forecaster_dow30_llama2-7b_lora | Llama-2 7B | LoRA | Stock Forecasting |

Sources: [README.md:139-148]()

## Inference with Instruction-Tuned Models

After the instruction tuning process, FinGPT models can be used for inference in both batch mode and interactive mode.

### Batch Inference

For batch evaluation on benchmark datasets, the `batchbot.py` script is used:

```bash
python ./inference/batchbot.py --path checkpoints/actor-models/sent-llama-7b --max_new_tokens 16 --local_rank 0
```

This evaluates the model on sentiment analysis benchmarks such as Financial PhraseBank, FiQA, and Twitter Financial News Sentiment.

```mermaid
sequenceDiagram
    participant User
    participant BatchBot as "batchbot.py"
    participant ModelLoader as "get_generator()"
    participant Model as "Instruction-tuned Model"
    participant Datasets as "Financial Benchmarks"
    
    User->>BatchBot: Run with model path & parameters
    BatchBot->>ModelLoader: Request model loading
    ModelLoader->>Model: Load model & tokenizer
    Model-->>ModelLoader: Model ready
    ModelLoader-->>BatchBot: Generator ready
    BatchBot->>Datasets: Load evaluation datasets
    Datasets-->>BatchBot: Datasets loaded
    
    loop For each dataset
        BatchBot->>Model: Format inputs with instructions
        Model->>Model: Process inputs
        Model-->>BatchBot: Return predictions
        BatchBot->>BatchBot: Calculate metrics (Accuracy, F1, etc.)
    end
    
    BatchBot-->>User: Report evaluation results
```

Sources: [fingpt/FinGPT_RAG/instruct-FinGPT/inference/batchbot.py:1-184](), [fingpt/FinGPT_RAG/instruct-FinGPT/infer.sh:1-17]()

### Interactive Chat Inference

For interactive use cases, the `chat.py` and `chatbot.py` scripts enable conversational interaction:

```bash
python chat.py --phase chat --path checkpoints/actor-models/sent-llama-7b --max_new_tokens 128
```

This loads the instruction-tuned model and allows users to have a conversation with it, formatting user inputs with the "Human: [input]\nAssistant: " template.

```mermaid
sequenceDiagram
    participant User
    participant ChatScript as "chat.py"
    participant ChatBot as "chatbot.py"
    participant Model as "Instruction-tuned Model"
    
    User->>ChatScript: Run with chat phase
    ChatScript->>ChatBot: Initialize chatbot
    ChatBot->>Model: Load model
    Model-->>ChatBot: Model ready
    
    loop Conversation
        User->>ChatBot: Input query
        ChatBot->>ChatBot: Format as "Human: {query}\nAssistant: "
        ChatBot->>Model: Send formatted query
        Model->>Model: Generate response
        Model-->>ChatBot: Return generated text
        ChatBot->>ChatBot: Process response
        ChatBot-->>User: Display response
    end
    
    User->>ChatBot: Type "quit" to exit
    ChatBot-->>User: End conversation
```

Sources: [fingpt/FinGPT_RAG/instruct-FinGPT/chat.py:1-129](), [fingpt/FinGPT_RAG/instruct-FinGPT/inference/chatbot.py:1-129]()

## Performance Enhancement through Instruction Tuning

Instruction tuning significantly improves the performance of base LLMs on financial tasks. The results show substantial performance gains, especially when combined with Retrieval Augmented Generation (RAG).

For example, on the Twitter Financial News Sentiment dataset:

| Model | Accuracy | F1 Score |
|-------|----------|----------|
| FinBert | 0.725 | 0.668 |
| ChatGLM2-6B | 0.482 | 0.381 |
| LLaMA-7B | 0.54 | 0.36 |
| FinGPT w/o Context | 0.86 | 0.811 |
| FinGPT w/ RAG Context | 0.88 | 0.842 |

This demonstrates that instruction tuning enables LLMs to better understand financial nuances, with further improvements when augmented with relevant context through RAG.

Sources: [fingpt/FinGPT_RAG/README.md:40-51]()

## Integration with FinGPT Ecosystem

Instruction tuning is a critical layer in the FinGPT framework, sitting between base LLMs and task-specific applications. It enables the adaptation of general-purpose models to financial domain tasks with minimal computational resources.

```mermaid
flowchart TD
    subgraph "FinGPT Framework Layers"
        direction TB
        A["Data Source Layer"] --> B["Data Engineering Layer"]
        B --> C["LLMs Layer"]
        C --> D["Task Layer"]
        D --> E["Application Layer"]
    end
    
    subgraph "Instruction Tuning Components"
        direction LR
        IT1["Instruction Dataset\nCreation"]
        IT2["LoRA Parameter\nAdaptation"]
        IT3["Inference\nOptimization"]
        IT1 --> IT2 --> IT3
    end
    
    C --> IT1
    IT3 --> D
    
    subgraph "Task Examples"
        T1["Financial Sentiment Analysis"]
        T2["Relation Extraction"]
        T3["NER"]
        T4["Financial Q&A"]
    end
    
    D --> T1 & T2 & T3 & T4
```

The instruction tuning approach in FinGPT leverages LoRA to efficiently adapt models without fine-tuning all parameters, making it cost-effective and accessible even with limited computational resources.

Sources: [README.md:164-176](), [fingpt/FinGPT_RAG/instruct-FinGPT/README.md:1-13]()

## Conclusion

Instruction tuning is a fundamental technique in the FinGPT ecosystem that bridges general-purpose LLMs to financial domain expertise. By formatting financial tasks as instructions and fine-tuning models with LoRA, FinGPT achieves state-of-the-art performance on various financial NLP tasks while maintaining efficiency and accessibility.

This approach enables:
1. Adaptation of open-source LLMs to financial domain tasks
2. Multi-task and single-task specialized models
3. Cost-effective fine-tuning through parameter-efficient methods like LoRA
4. Significant performance improvements on financial benchmarks

The instruction tuning capability forms a critical component in FinGPT's mission to democratize financial AI by making powerful financial language models accessible and affordable.

Sources: [README.md:42-52](), [README.md:106-118](), [fingpt/FinGPT_RAG/README.md:1-19]()

---

# Page: FinGPT Sentiment Analysis

# FinGPT Sentiment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/.gitignore](.idea/.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides technical documentation for the FinGPT Sentiment Analysis system, a key component within the FinGPT ecosystem that specializes in analyzing sentiment in financial texts. This system represents a state-of-the-art solution for financial sentiment analysis that achieves high accuracy while remaining computationally efficient. For information about forecasting capabilities, see [FinGPT Forecaster](#4), and for RAG-enhanced sentiment analysis, see [FinGPT RAG](#6).

## System Overview

FinGPT Sentiment Analysis provides models for classifying financial text (news articles, tweets, financial reports) into sentiment categories (positive, negative, neutral). The system is notable for its efficient fine-tuning approach that enables high-performance sentiment analysis even when using consumer-grade hardware.

```mermaid
graph TD
    subgraph "FinGPT Sentiment Analysis System"
        direction LR
        FTInput["Financial Text Input"] --> Preproc["Text Preprocessing"]
        Preproc --> FinetunedModel["Fine-tuned LLM"]
        FinetunedModel --> SentOut["Sentiment Classification"]
    end
    
    subgraph "Base Models"
        Llama2["Llama-2 Models"]
        ChatGLM2["ChatGLM2 Models"]
    end
    
    subgraph "Fine-tuning Methods"
        LoRA["Low-Rank Adaptation"]
        QLoRA["Quantized LoRA"]
        Bit8["8-bit Training"]
    end
    
    Llama2 & ChatGLM2 --> FinetunedModel
    LoRA & QLoRA & Bit8 --> FinetunedModel
```

Sources: [README.md:75-101]()

## Architecture and Integration

FinGPT Sentiment Analysis operates primarily at the Task Layer of the FinGPT framework. It leverages pre-trained LLMs from the LLMs layer and applies efficient fine-tuning methods to adapt these models for financial sentiment classification.

```mermaid
graph TD
    subgraph "FinGPT Ecosystem"
        DataSrc["Data Source Layer"] --> DataEng["Data Engineering Layer"]
        DataEng --> LLMsLayer["LLMs Layer"]
        LLMsLayer --> TaskLayer["Task Layer"]
        TaskLayer --> AppLayer["Application Layer"]
    end
    
    subgraph "Sentiment Analysis Components"
        SentimentModels["FinGPT v3.x Models"] -.-> LLMsLayer & TaskLayer
        SentimentData["Financial Text Dataset"] -.-> DataSrc
        SentimentBench["Benchmark Evaluation"] -.-> TaskLayer
        SentimentApplication["Financial Sentiment App"] -.-> AppLayer
    end
    
    FinancialNews["Financial News"] --> SentimentData
    SocialMedia["Social Media Posts"] --> SentimentData
    FinReports["Financial Reports"] --> SentimentData
    
    SentimentModels --> SentimentApplication
    SentimentBench --> SentimentModels
```

Sources: [README.md:163-169](), [README.md:75-101]()

## Models and Versions

FinGPT Sentiment Analysis includes several model variants, each using different base models and fine-tuning approaches to balance performance and efficiency.

| Model | Base LLM | Parameters | Fine-tuning Method | Supported Hardware | 
|-------|----------|------------|-------------------|-------------------|
| FinGPT v3.3 | Llama-2-13B | 13B | LoRA | RTX 3090 or better | 
| FinGPT v3.2 | Llama-2-7B | 7B | LoRA | RTX 3090 or better | 
| FinGPT v3.1 | ChatGLM2-6B | 6B | LoRA | RTX 3090 or better | 
| FinGPT (8bit) | Various | Various | 8-bit LoRA | RTX 3090 or better | 
| FinGPT (QLoRA) | Various | Various | QLoRA (4-bit) | RTX 3090 or better | 

The models are accessible via Hugging Face, with the primary sentiment model available at `FinGPT/fingpt-sentiment_llama2-13b_lora`.

Sources: [README.md:75-101](), [README.md:37]()

## Performance Benchmarks

FinGPT Sentiment Analysis models have been extensively benchmarked against various financial sentiment datasets, demonstrating superior performance compared to other models including larger proprietary models like GPT-4.

| Model | FPB (F1) | FiQA-SA (F1) | TFNS (F1) | NWGI (F1) | Hardware | Training Time | Est. Cost |
|-------|----------|--------------|-----------|-----------|----------|---------------|-----------|
| FinGPT v3.3 | **0.882** | 0.874 | **0.903** | **0.643** | 1 × RTX 3090 | 17.25 hours | $17.25 |
| FinGPT v3.2 | 0.850 | 0.860 | 0.894 | 0.636 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT v3.1 | 0.855 | 0.850 | 0.875 | 0.642 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT (8bit) | 0.855 | 0.847 | 0.879 | 0.632 | 1 × RTX 3090 | 6.47 hours | $6.47 |
| FinGPT (QLoRA) | 0.777 | 0.752 | 0.828 | 0.583 | 1 × RTX 3090 | 4.15 hours | $4.15 |
| OpenAI Fine-tune | 0.878 | **0.887** | 0.883 | - | - | - | - |
| GPT-4 | 0.833 | 0.630 | 0.808 | - | - | - | - |
| FinBERT | 0.880 | 0.596 | 0.733 | 0.538 | 4 × NVIDIA K80 | - | - |
| Llama2-7B | 0.390 | 0.800 | 0.296 | 0.503 | 2048 × A100 | 21 days | $4.23M |
| BloombergGPT | 0.511 | 0.751 | - | - | 512 × A100 | 53 days | $2.67M |

**Benchmark Datasets**:
- **FPB**: Financial Phrasebank
- **FiQA-SA**: FiQA Sentiment Analysis
- **TFNS**: Twitter Financial News Sentiment
- **NWGI**: News with GPT Instructions

Sources: [README.md:75-101]()

## Training Process

The FinGPT Sentiment Analysis models are trained using LoRA (Low-Rank Adaptation), a parameter-efficient fine-tuning method that significantly reduces computational requirements while maintaining performance.

```mermaid
flowchart TD
    FinData["Financial Text Data"] --> DataPrep["Data Preparation"]
    DataPrep --> InstFormat["Instruction Formatting"]
    InstFormat --> TrainLoRA["LoRA Training"]
    
    BaseLLM["Base LLM (Llama2/ChatGLM2)"] --> TrainLoRA
    
    TrainLoRA --> Eval["Evaluation on Benchmarks"]
    Eval --> ModelExport["Model Export"]
    
    subgraph "Training Methods"
        LoRA8bit["8-bit LoRA Training"]
        QLoRA4bit["QLoRA (4-bit Training)"]
    end
    
    LoRA8bit & QLoRA4bit ---> TrainLoRA
```

Training can be performed using:
- Full precision LoRA
- 8-bit quantization (for memory efficiency)
- 4-bit quantization (QLoRA for extreme memory efficiency)

The training code is available in the following notebooks:
- 8-bit training: `fingpt/FinGPT_Sentiment_Analysis_v3/training_8bit/train_Llama2_13B.ipynb`
- 4-bit training (QLoRA): `fingpt/FinGPT_Sentiment_Analysis_v3/training_int4/train.ipynb`

Sources: [README.md:101]()

## Implementation Details

### Code Structure

The FinGPT Sentiment Analysis system code organization follows this structure:

```mermaid
graph TD
    SentRoot["FinGPT_Sentiment_Analysis_v3"] --> Training8bit["training_8bit"]
    SentRoot --> TrainingInt4["training_int4"]
    SentRoot --> Benchmark["benchmark"]
    
    Training8bit --> TrainLlama["train_Llama2_13B.ipynb"]
    TrainingInt4 --> TrainQLoRA["train.ipynb"]
    Benchmark --> BenchNotebook["benchmarks.ipynb"]
```

### Model Evaluation and Benchmarking

The performance of trained models can be evaluated using the benchmarking code in `fingpt/FinGPT_Sentiment_Analysis_v3/benchmark/benchmarks.ipynb`. This notebook provides standardized evaluation across multiple financial sentiment datasets.

Sources: [README.md:100]()

## Comparison with Base Models

FinGPT Sentiment Analysis also includes benchmark results for various base models on financial sentiment analysis tasks. These results demonstrate the effectiveness of task-specific fine-tuning compared to using base models directly.

| Base Model | FPB (F1/Acc) | FiQA-SA (F1/Acc) | TFNS (F1/Acc) | NWGI (F1/Acc) |
|------------|--------------|------------------|---------------|---------------|
| Llama2     | 0.863/0.863  | 0.871/0.855      | 0.896/0.895   | 0.649/0.651   |
| Falcon     | 0.846/0.849  | 0.840/0.811      | 0.893/0.893   | 0.636/0.638   |
| MPT        | 0.872/0.872  | 0.863/0.844      | 0.907/0.907   | 0.640/0.641   |
| Bloom      | 0.810/0.810  | 0.771/0.753      | 0.840/0.840   | 0.573/0.574   |
| ChatGLM2   | 0.850/0.849  | 0.864/0.862      | 0.859/0.858   | 0.619/0.629   |
| Qwen       | 0.854/0.854  | 0.867/0.851      | 0.883/0.882   | 0.638/0.643   |
| InternLM   | 0.709/0.714  | 0.679/0.687      | 0.729/0.731   | 0.498/0.503   |

These results show that different base models have varying capabilities for financial sentiment analysis, but specialized fine-tuning significantly improves performance across all model types.

Sources: [README.md:210-217]()

## Integration with Other FinGPT Components

FinGPT Sentiment Analysis can be integrated with other components of the FinGPT ecosystem:

1. **FinGPT-RAG**: Enhances sentiment analysis with retrieval-augmented generation to provide additional context from external sources.
2. **FinGPT-Forecaster**: Incorporates sentiment signals into stock price prediction models.
3. **Financial Report Analysis**: Extracts sentiment information from financial reports and SEC filings.

The sentiment analysis models can be used both as standalone tools and as building blocks for more complex financial analysis systems.

Sources: [README.md:177-181](), [README.md:31-32]()

## Usage Examples

FinGPT Sentiment Analysis can be applied to various types of financial text:

1. **News articles**: Analyzing sentiment in financial news to gauge market reactions
2. **Social media**: Extracting sentiment from financial discussions on Twitter, Reddit, etc.
3. **Earnings calls**: Analyzing sentiment in earnings call transcripts
4. **Financial reports**: Extracting sentiment signals from company reports and SEC filings

For practical implementation examples, refer to the benchmarking notebook which demonstrates how to load models and perform inference on various text inputs.

Sources: [README.md:75-101]()

## Conclusion

FinGPT Sentiment Analysis represents a significant advancement in financial NLP by providing high-performance sentiment analysis capabilities that can be deployed with reasonable computational resources. Its efficient fine-tuning approach and strong benchmark performance make it a valuable tool for financial text analysis tasks.

---

# Page: FinGPT v3 Models

# FinGPT v3 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/.gitignore](.idea/.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the FinGPT v3 sentiment analysis models, which represent the current state-of-the-art open-source financial large language models (LLMs) for sentiment analysis. These models are designed to be trainable and inferable on standard consumer hardware, specifically optimized to run on a single RTX 3090 GPU. For information about the benchmarking methodology used to evaluate these models, see [Sentiment Analysis Benchmarking](#3.2).

## Overview

FinGPT v3 models are a series of financial sentiment analysis models developed using the Low-Rank Adaptation (LoRA) method to fine-tune various base LLMs on financial sentiment datasets. These models achieve competitive or superior performance compared to proprietary models like GPT-4 and OpenAI's fine-tuned models, while requiring significantly fewer computational resources.

```mermaid
flowchart TD
    subgraph "Base Models"
        LLama2-13B["Llama2-13B"]
        LLama2-7B["Llama2-7B"]
        ChatGLM2-6B["ChatGLM2-6B"]
    end

    subgraph "Fine-tuning Method"
        LoRA["Low-Rank Adaptation (LoRA)"]
        QLoRA["Quantized LoRA (QLoRA)"]
        Training8bit["8-bit Training"]
    end

    subgraph "Training Data"
        SentimentDataset["Financial News & Tweets\nSentiment Dataset"]
    end

    subgraph "FinGPT v3 Models"
        FinGPTv3_3["FinGPT v3.3\n(Llama2-13B base)"]
        FinGPTv3_2["FinGPT v3.2\n(Llama2-7B base)"]
        FinGPTv3_1["FinGPT v3.1\n(ChatGLM2-6B base)"]
    end

    LLama2-13B --> LoRA --> FinGPTv3_3
    LLama2-7B --> LoRA --> FinGPTv3_2
    ChatGLM2-6B --> LoRA --> FinGPTv3_1
    
    LLama2-13B --> Training8bit
    LLama2-13B --> QLoRA
    
    SentimentDataset --> LoRA
    SentimentDataset --> Training8bit
    SentimentDataset --> QLoRA
```

*FinGPT v3 Architecture and Fine-tuning Flow*

Sources: [README.md:76-102]()

## Model Variants

FinGPT v3 offers three primary variants, each using a different base model but following the same adaptation principles:

| Variant | Base Model | Parameter Count | Hardware Requirements | Training Time | Approximate Cost |
|---------|------------|-----------------|----------------------|---------------|------------------|
| FinGPT v3.3 | Llama2-13B | 13 billion | 1 × RTX 3090 | 17.25 hours | $17.25 |
| FinGPT v3.2 | Llama2-7B | 7 billion | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT v3.1 | ChatGLM2-6B | 6 billion | 1 × A100 | 5.5 hours | $22.55 |

Additionally, two experimental approaches provide more resource-efficient alternatives:

- **8-bit Training**: Fine-tuning with 8-bit quantization, requiring 6.47 hours on an RTX 3090 (estimated cost: $6.47)
- **QLoRA (Quantized LoRA)**: Using int4 quantization, requiring 4.15 hours on an RTX 3090 (estimated cost: $4.15)

Sources: [README.md:85-96]()

## Performance Benchmarks

The FinGPT v3 models have been evaluated on four financial sentiment analysis datasets:

1. **FPB (Financial PhraseBank)**: Sentiment classification of financial phrases
2. **FiQA-SA (Financial Question Answering - Sentiment Analysis)**: Sentiment analysis of financial texts
3. **TFNS (Twitter Financial News Sentiment)**: Sentiment classification of financial news tweets
4. **NWGI (News With GPT Instructions)**: Sentiment analysis of financial news with GPT-generated instructions

The following table summarizes the performance metrics (weighted F1 score/accuracy) across all variants:

| Model | FPB | FiQA-SA | TFNS | NWGI | Hardware | Training Time | Cost |
|-------|-----|---------|------|------|----------|---------------|------|
| FinGPT v3.3 | **0.882** | 0.874 | **0.903** | **0.643** | 1 × RTX 3090 | 17.25 hours | $17.25 |
| FinGPT v3.2 | 0.850 | 0.860 | 0.894 | 0.636 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT v3.1 | 0.855 | 0.850 | 0.875 | 0.642 | 1 × A100 | 5.5 hours | $22.55 |
| FinGPT (8bit) | 0.855 | 0.847 | 0.879 | 0.632 | 1 × RTX 3090 | 6.47 hours | $6.47 |
| FinGPT (QLoRA) | 0.777 | 0.752 | 0.828 | 0.583 | 1 × RTX 3090 | 4.15 hours | $4.15 |
| OpenAI Fine-tune | 0.878 | **0.887** | 0.883 | - | - | - | - |
| GPT-4 | 0.833 | 0.630 | 0.808 | - | - | - | - |
| FinBERT | 0.880 | 0.596 | 0.733 | 0.538 | 4 × NVIDIA K80 | - | - |
| Llama2-7B | 0.390 | 0.800 | 0.296 | 0.503 | 2048 × A100 | 21 days | $4.23M |
| BloombergGPT | 0.511 | 0.751 | - | - | 512 × A100 | 53 days | $2.67M |

Bold values indicate the best performance for each dataset.

Sources: [README.md:85-96]()

```mermaid
graph TD
    subgraph "FinGPT v3 Models Inference Pipeline"
        Input["Financial Text Input"] --> Tokenization["Tokenization Process"]
        Tokenization --> BaseModel["Base Model\n(Llama2 or ChatGLM2)"]
        BaseModel --> LoRAAdapter["LoRA Adapter Parameters"]
        LoRAAdapter --> InferenceEngine["Inference Engine"]
        InferenceEngine --> SentimentOutput["Sentiment Classification Output\n(Negative/Neutral/Positive)"]
    end

    subgraph "Application Use Cases"
        SentimentOutput --> MarketMonitoring["Market Monitoring"]
        SentimentOutput --> InvestmentSignals["Investment Signals"]
        SentimentOutput --> RiskAssessment["Risk Assessment"]
        SentimentOutput --> NewsFilteringRanking["News Filtering & Ranking"]
    end
```

*FinGPT v3 Model Inference Process and Applications*

Sources: [README.md:76-102]()

## Technical Implementation

### Fine-tuning Methodology

FinGPT v3 models utilize the Low-Rank Adaptation (LoRA) technique for efficient fine-tuning. This method allows for parameter-efficient adaptation of large language models by adding trainable low-rank matrices to existing weights, significantly reducing computational requirements.

The fine-tuning process involves:

1. Selecting a base model (Llama2-13B, Llama2-7B, or ChatGLM2-6B)
2. Implementing LoRA adapters to the attention layers
3. Training on financial sentiment datasets while freezing most parameters of the base model
4. Evaluating performance on benchmark datasets

For resource-constrained environments, two additional methods are available:

- **8-bit Training**: Uses 8-bit quantization to reduce memory requirements
- **QLoRA (Quantized LoRA)**: Employs int4 quantization for even greater memory efficiency

```mermaid
graph TD
    subgraph "FinGPT v3 Training Process"
        FinDataCol["Financial Data Collection"] --> DataPrep["Data Preparation"]
        DataPrep --> SentimentLabeling["Sentiment Labeling\n(Negative/Neutral/Positive)"]
        SentimentLabeling --> TrainingData["Training Dataset Creation"]
        
        BaseModelLoad["Base Model Loading\n(Llama2-13B/7B or ChatGLM2-6B)"] --> ModelConfig["Model Configuration"]
        ModelConfig --> LoRASetup["LoRA Configuration Setup"]
        
        TrainingData --> TrainingLoop["Training Loop"]
        LoRASetup --> TrainingLoop
        
        TrainingLoop --> Evaluation["Model Evaluation"]
        Evaluation --> ModelExport["Export FinGPT v3 Model"]
    end
```

*FinGPT v3 Training and Fine-tuning Pipeline*

Sources: [README.md:101-102]()

### Using FinGPT v3 Models

Users can access FinGPT v3 models in two ways:

1. **Pre-trained models**: Access the fine-tuned models directly from Hugging Face
   - FinGPT v3.3: [https://huggingface.co/FinGPT/fingpt-sentiment_llama2-13b_lora](https://huggingface.co/FinGPT/fingpt-sentiment_llama2-13b_lora)

2. **Custom fine-tuning**: Create personalized models using provided training notebooks:
   - 8-bit training: Use the notebook for training Llama2-13B in 8-bit precision
   - QLoRA (int4): Use the notebook for training with int4 quantization

Each approach offers different trade-offs between performance, resource requirements, and customization.

Sources: [README.md:100-101]()

## Reproducing Benchmark Results

Users can reproduce the benchmark results reported for FinGPT v3 models by:

1. Setting up the required environment
2. Loading the pre-trained models
3. Running the evaluation scripts provided in the benchmarks notebook

This allows for verification of model performance and comparison with other approaches.

Sources: [README.md:100]()

## Practical Applications

FinGPT v3 models excel in financial sentiment analysis tasks and can be applied to various real-world scenarios:

1. **Market sentiment analysis**: Monitoring financial news and social media
2. **Investment research**: Analyzing company filings and reports
3. **Risk assessment**: Identifying potential market risks through sentiment signals
4. **Trading strategies**: Incorporating sentiment signals into trading algorithms
5. **Financial monitoring**: Tracking sentiment changes for specific companies or sectors

These applications demonstrate the practical utility of FinGPT v3 models in financial contexts, providing valuable insights from unstructured textual data.

Sources: [README.md:76-79]()

## Comparison with Other Approaches

FinGPT v3 models offer several advantages over other financial sentiment analysis approaches:

- **Cost-effectiveness**: Training costs ($4.15-$22.55) are dramatically lower than models like BloombergGPT ($2.67M) or Llama2-7B ($4.23M)
- **Performance**: Competitive or superior to proprietary models like GPT-4 and OpenAI fine-tuned models
- **Accessibility**: Can be trained and run on consumer-grade hardware (single RTX 3090)
- **Customizability**: Users can fine-tune models on their own datasets with minimal resources

These advantages make FinGPT v3 models particularly attractive for researchers, smaller organizations, and individual practitioners working in financial sentiment analysis.

Sources: [README.md:85-98]()

## Conclusion

FinGPT v3 models represent a significant advancement in accessible, high-performance financial sentiment analysis. By leveraging parameter-efficient fine-tuning techniques like LoRA, these models achieve state-of-the-art results while requiring minimal computational resources. This democratizes access to powerful financial language models, enabling a wider range of applications and use cases in the financial domain.

The success of FinGPT v3 models demonstrates the potential of adapting foundation models to specialized domains through efficient fine-tuning methods, providing a blueprint for developing domain-specific language models in other areas.

Sources: [README.md:76-102]()

---

# Page: Sentiment Analysis Benchmarking

# Sentiment Analysis Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.idea/.gitignore](.idea/.gitignore)
- [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py](fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fineval.py](fingpt/FinGPT_Benchmark/benchmarks/fineval.py)
- [fingpt/FinGPT_Benchmark/benchmarks/finred.py](fingpt/FinGPT_Benchmark/benchmarks/finred.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](fingpt/FinGPT_Benchmark/benchmarks/fiqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](fingpt/FinGPT_Benchmark/benchmarks/fpb.py)
- [fingpt/FinGPT_Benchmark/benchmarks/headline.py](fingpt/FinGPT_Benchmark/benchmarks/headline.py)
- [fingpt/FinGPT_Benchmark/benchmarks/ner.py](fingpt/FinGPT_Benchmark/benchmarks/ner.py)
- [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py](fingpt/FinGPT_Benchmark/benchmarks/nwgi.py)
- [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](fingpt/FinGPT_Benchmark/benchmarks/tfns.py)

</details>



## Purpose and Scope

This document details the standardized methodology for evaluating FinGPT models on financial sentiment analysis tasks. It covers the benchmarking pipeline, datasets, evaluation metrics, and result reporting procedures used to assess and compare model performance. For information about the FinGPT sentiment analysis models themselves, see [FinGPT v3 Models](#3.1).

## Benchmarking Pipeline Overview

The FinGPT sentiment analysis benchmarking system follows a structured evaluation process to ensure consistent and comparable results across different models and configurations.

```mermaid
flowchart TD
    subgraph "Benchmarking Pipeline"
        A["Dataset Loading"] --> B["Prompt Formatting"]
        B --> C["Model Inference"]
        C --> D["Output Processing"]
        D --> E["Metrics Calculation"]
    end

    subgraph "Datasets"
        FPB["Financial Phrasebank"]
        FIQA["FiQA-2018"]
        TFNS["Twitter Financial News Sentiment"]
        NWGI["News with GPT Instructions"]
    end

    subgraph "Metrics"
        ACC["Accuracy"]
        F1_MACRO["F1 Macro"]
        F1_MICRO["F1 Micro"] 
        F1_WEIGHTED["F1 Weighted"]
    end

    FPB & FIQA & TFNS & NWGI --> A
    D --> ACC & F1_MACRO & F1_MICRO & F1_WEIGHTED
```

The benchmarking pipeline consists of the following steps:

1. **Dataset Loading**: Financial sentiment datasets are loaded from disk or Hugging Face.
2. **Prompt Formatting**: Data is transformed into instruction-following format with consistent templates.
3. **Model Inference**: The FinGPT model generates predictions for each input.
4. **Output Processing**: Model outputs are standardized to sentiment classes (positive/negative/neutral).
5. **Metrics Calculation**: Performance metrics are computed to evaluate model effectiveness.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:52-104](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:59-110]()

## Benchmark Datasets

The sentiment analysis benchmarking suite uses multiple financial datasets to ensure comprehensive evaluation:

| Dataset | Description | Size | Sentiment Classes | Financial Context |
|---------|-------------|------|-------------------|-------------------|
| Financial Phrasebank | Financial news sentences annotated by experts | ~5,000 sentences | Positive, Negative, Neutral | Company announcements, financial news |
| FiQA-2018 | Financial news headlines and tweets | ~2,000 examples | Positive, Negative, Neutral | Financial news, social media |
| Twitter Financial News Sentiment | Tweets about financial news | ~10,000 tweets | Positive, Negative, Neutral | Financial social media |
| News with GPT Instructions | News articles with sentiment annotations | ~1,000 articles | 7-point scale mapped to 3 classes | General financial news |

The benchmark datasets are loaded with consistent processing to enable fair comparisons:

```mermaid
graph TD
    subgraph "test_fpb Function"
        loadFPB["Load Financial Phrasebank"] -->|"Map labels to text"| formatFPB["Format Instructions"]
        formatFPB -->|"Context: Instruction...\nInput: {text}\nAnswer: "| batchProcessFPB["Batch Process"]
    end

    subgraph "test_fiqa Function"
        loadFiQA["Load FiQA Dataset"] -->|"Map sentiment scores to labels"| formatFiQA["Format Instructions"]
        formatFiQA -->|"Context: Instruction...\nInput: {text}\nAnswer: "| batchProcessFiQA["Batch Process"]
    end

    subgraph "Dataset Processing"
        mapping["Map numerical to text labels"]
        instruction["Add instructions"]
        formatting["Format example function"]
    end

    mapping --> instruction --> formatting
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:13-23](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:14-36](), [fingpt/FinGPT_Benchmark/benchmarks/tfns.py:11-32](), [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py:11-36]()

## Prompt Templates and Instruction Formatting

Benchmarking uses standardized prompt templates to ensure consistent model evaluation. These templates transform raw dataset entries into instruction-following format:

```mermaid
flowchart LR
    subgraph "Prompt Formatting"
        raw["Raw Dataset Entry"] --> format["Format Example Function"]
        format --> instruction["Add Instruction Template"]
        instruction --> final["Final Prompt Format"]
    end

    subgraph "Example Format"
        template["Instruction: What is the sentiment of this news?\nInput: {text}\nAnswer: "]
    end
```

The benchmarking system uses consistent prompt formatting across all datasets:

```
Instruction: What is the sentiment of this news? Please choose an answer from {negative/neutral/positive}.
Input: The company reported a 15% increase in quarterly profits, exceeding analyst expectations.
Answer: 
```

Multiple template variations are supported through the multi-template testing approach (`test_*_mlt` functions), which allows for aggregating results across different prompt formulations.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:19-31](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:15-25](), [fingpt/FinGPT_Benchmark/benchmarks/sentiment_templates.txt]()

## Model Inference Pipeline

The benchmarking system processes test inputs in batches to efficiently evaluate models:

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        data["Test Dataset"] --> batching["Create Batches"]
        batching --> tokenization["Tokenize Inputs"]
        tokenization --> gpu["Move to GPU"]
        gpu --> generation["Model.generate"]
        generation --> decoding["Decode Outputs"]
        decoding --> parsing["Parse Answers"]
    end

    subgraph "Output Processing"
        raw["Raw Model Output"] --> extract["Extract after 'Answer:'"]
        extract --> normalize["Normalize to positive/negative/neutral"]
    end
```

The benchmarking code handles batch creation, tokenization, GPU allocation, and output processing to standardize evaluation across different models and datasets:

1. Test dataset is divided into batches
2. Each batch is tokenized and processed by the model
3. Model outputs are decoded and parsed
4. Answer text is extracted and standardized
5. Performance metrics are calculated

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:75-91](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:79-97]()

## Multi-Template Testing Approach

For more robust evaluation, the benchmarking system supports a multi-template approach where predictions from multiple prompt variations are aggregated:

```mermaid
flowchart TD
    subgraph "Multi-Template Testing"
        templates["Load Multiple Templates"] --> loop["For Each Template"]
        loop --> format["Format Dataset with Template"]
        format --> inference["Run Model Inference"]
        inference --> store["Store Results"]
        store --> |"Next Template"| loop
        store --> |"All Templates Done"| aggregate["Aggregate with Voting"]
    end

    subgraph "Vote Output Function"
        counts["Count Predictions per Class"] --> max["Select Majority Class"]
    end
```

The voting mechanism (`vote_output` function) determines the final prediction based on majority voting across multiple templates, improving robustness against prompt sensitivity.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:41-51](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:107-167](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:46-57](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:113-176]()

## Evaluation Metrics

The benchmarking system calculates standard NLP evaluation metrics:

| Metric | Description | Significance in Financial Context |
|--------|-------------|-----------------------------------|
| Accuracy | Proportion of correct predictions | Overall performance measure |
| F1 Macro | Average F1 score across classes, equally weighted | Performance across all sentiment classes |
| F1 Micro | F1 calculated globally across all instances | Performance weighted by class frequency |
| F1 Weighted | Average F1 score weighted by class frequency | Performance on predominant classes (BloombergGPT standard) |

The metrics calculation process:

```mermaid
flowchart TD
    subgraph "Metrics Calculation"
        preds["Model Predictions"] --> normalize["Normalize to standard classes"]
        labels["Gold Labels"] --> normalize2["Normalize to standard classes"]
        normalize & normalize2 --> metrics["Calculate Metrics"]
        metrics --> accuracy["Accuracy"]
        metrics --> f1macro["F1 Macro"]
        metrics --> f1micro["F1 Micro"]
        metrics --> f1weighted["F1 Weighted"]
    end

    subgraph "change_target Function"
        input["Raw Text Output"] --> |"Pattern Matching"| standard["Standardized Class"]
    end
```

The system uses the `change_target` function to normalize model outputs and gold labels to standard classes (positive, negative, neutral) before calculating metrics.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:32-38](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:94-101](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:39-45](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:100-108]()

## Result Reporting

Benchmarking results are reported in a standardized format, logging key metrics for each model and dataset:

```
Acc: 0.875. F1 macro: 0.872. F1 micro: 0.875. F1 weighted (BloombergGPT): 0.874.
```

For multi-template benchmarking, results for each template are reported individually, along with the aggregated results from voting:

```
Template 1: Acc: 0.863. F1 macro: 0.860. F1 micro: 0.863. F1 weighted: 0.862.
Template 2: Acc: 0.881. F1 macro: 0.879. F1 micro: 0.881. F1 weighted: 0.880.
...
Voting Result: Acc: 0.892. F1 macro: 0.889. F1 micro: 0.892. F1 weighted: 0.891.
```

The benchmark results are key for comparing different FinGPT models and tracking improvements across versions.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:102-104](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:160-167](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:108-110](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:168-174]()

## Integration with FinGPT Benchmark Framework

The sentiment analysis benchmarking is integrated within the broader FinGPT Benchmark framework, which includes evaluations for multiple financial NLP tasks:

```mermaid
flowchart TD
    subgraph "FinGPT Benchmark"
        SA["Sentiment Analysis"] 
        NER["Named Entity Recognition"]
        RE["Relation Extraction"]
        QA["Financial QA"]
        FE["Financial Evaluation"]
    end

    subgraph "Sentiment Analysis Datasets"
        SA --> FPB["test_fpb"]
        SA --> FIQA["test_fiqa"]
        SA --> TFNS["test_tfns"]
        SA --> NWGI["test_nwgi"]
    end

    subgraph "Benchmarking Framework"
        model["FinGPT Model"] --> tokenizer["Tokenizer"]
        tokenizer --> args["Benchmark Args"]
        args --> SA & NER & RE & QA & FE
        args --> batch["Batch Size"]
        args --> maxlen["Max Length"]
    end
```

The sentiment analysis benchmarking functions (`test_fpb`, `test_fiqa`, etc.) are part of a comprehensive evaluation suite for financial language models.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](), [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](), [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py]()

---

# Page: FinGPT Forecaster

# FinGPT Forecaster

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_Forecaster/README.md](fingpt/FinGPT_Forecaster/README.md)
- [fingpt/FinGPT_Forecaster/app.py](fingpt/FinGPT_Forecaster/app.py)
- [fingpt/FinGPT_Forecaster/config.json](fingpt/FinGPT_Forecaster/config.json)
- [fingpt/FinGPT_Forecaster/data.py](fingpt/FinGPT_Forecaster/data.py)
- [fingpt/FinGPT_Forecaster/data_infererence_fetch.py](fingpt/FinGPT_Forecaster/data_infererence_fetch.py)
- [fingpt/FinGPT_Forecaster/data_pipeline.py](fingpt/FinGPT_Forecaster/data_pipeline.py)
- [fingpt/FinGPT_Forecaster/demo.ipynb](fingpt/FinGPT_Forecaster/demo.ipynb)
- [fingpt/FinGPT_Forecaster/indices.py](fingpt/FinGPT_Forecaster/indices.py)
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb](fingpt/FinGPT_Forecaster/prepare_data.ipynb)
- [fingpt/FinGPT_Forecaster/prompt.py](fingpt/FinGPT_Forecaster/prompt.py)
- [fingpt/FinGPT_Forecaster/requirements.txt](fingpt/FinGPT_Forecaster/requirements.txt)
- [fingpt/FinGPT_Forecaster/train.sh](fingpt/FinGPT_Forecaster/train.sh)
- [fingpt/FinGPT_Forecaster/train_lora.py](fingpt/FinGPT_Forecaster/train_lora.py)
- [fingpt/FinGPT_Forecaster/utils.py](fingpt/FinGPT_Forecaster/utils.py)

</details>



## Purpose and Scope

FinGPT Forecaster is a financial prediction system within the FinGPT ecosystem that analyzes market news and company financials to generate structured stock price movement forecasts. It serves as a robo-advisor that provides:

1. Positive developments for a company
2. Potential concerns
3. Price movement prediction for the coming week
4. Analytical summary to support the prediction

This document covers the technical architecture, data pipeline, model fine-tuning process, and deployment options of FinGPT Forecaster. For information about other components in the FinGPT ecosystem, see the [Overview](#1) and [FinGPT Sentiment Analysis](#3).

Sources:
- [fingpt/FinGPT_Forecaster/README.md:3-6]()

## System Architecture

### Overall Architecture

FinGPT Forecaster integrates data retrieval, processing, and language model inference in a pipeline architecture to generate financial predictions.

```mermaid
graph TD
    subgraph "Data Acquisition"
        YF["yfinance_API"]
        FB["finnhub_API"]
    end
    
    subgraph "Data Processing"
        DA["get_returns()"]
        NP["get_news()"]
        BF["get_basics()"]
        PC["get_all_prompts()"]
    end
    
    subgraph "Model Components"
        BASE["Llama-2-7b-chat-hf"]
        LORA["LoRA_Adapter"]
        INF["model.generate()"]
    end
    
    subgraph "Output Structure"
        PD["Positive_Developments"]
        PC["Potential_Concerns"]
        PRED["Price_Prediction"]
        AN["Analysis"]
    end
    
    YF --> DA
    FB --> NP
    FB --> BF
    DA --> PC
    NP --> PC
    BF --> PC
    PC --> INF
    BASE --> LORA
    LORA --> INF
    INF --> PD
    INF --> PC
    INF --> PRED
    INF --> AN
```

The system architecture consists of these key components:

1. **Data Acquisition**: Retrieves financial data from external APIs
2. **Data Processing**: Transforms raw data into structured formats
3. **Model Components**: Fine-tuned language model with LoRA adapters
4. **Output Structure**: Structured financial analysis and predictions

Sources:
- [fingpt/FinGPT_Forecaster/README.md:4-6]()
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb:9-24]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:18-34]()

### Data Flow Architecture

The following diagram illustrates how data flows through the system:

```mermaid
flowchart TD
    subgraph "Input Parameters"
        TICKER["ticker_symbol"]
        DATE["prediction_date"]
        WEEKS["past_weeks_count"]
        BASICS["include_basics_flag"]
    end

    subgraph "Data Acquisition"
        TICKER --> STOCK["get_stock_data()"]
        DATE --> STOCK
        WEEKS --> STOCK
        STOCK --> NEWS["get_news()"]
        NEWS --> BASIC["get_basics()"]
        BASIC --> DATA["Processed Data"]
    end

    subgraph "Prompt Construction"
        DATA --> COMPANY["get_company_prompt()"]
        DATA --> HISTORY["Historical Data"]
        DATA --> FINANCIALS["Basic Financials"]
        COMPANY --> PROMPT["construct_prompt()"]
        HISTORY --> PROMPT
        FINANCIALS --> PROMPT
        BASICS --> PROMPT
    end

    subgraph "Model Inference"
        PROMPT --> TOKEN["tokenizer()"]
        TOKEN --> GENERATE["model.generate()"]
        GENERATE --> PARSE["parse_answer()"]
    end

    PARSE --> OUTPUT["Structured Output"]
```

This data flow shows how user inputs are transformed into financial data, structured into prompts, processed by the model, and formatted as output.

Sources:
- [fingpt/FinGPT_Forecaster/app.py:229-269]()
- [fingpt/FinGPT_Forecaster/utils.py:76-109]()

## Data Acquisition and Processing

### Data Sources

FinGPT Forecaster utilizes two primary data sources:

1. **yfinance API**: Provides historical stock price data, including opening and closing prices, volume, and other metrics.
2. **finnhub API**: Supplies company news, basic financial information, and company profiles.

The system collects data on a weekly basis, as the forecasting is designed to predict weekly price movements.

Sources:
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb:9-24]()
- [fingpt/FinGPT_Forecaster/app.py:18-19]()

### Data Processing Pipeline

```mermaid
flowchart TD
    subgraph "Raw Data Collection"
        SYMBOL["ticker_symbol"] --> RETURNS["get_returns()"]
        RETURNS --> PRICE["Weekly Price Data"]
        SYMBOL --> NEWS["get_news()"]
        NEWS --> ARTICLES["News Articles"]
        SYMBOL --> BASICS["get_basics()"]
        BASICS --> FINANCIALS["Financial Metrics"]
    end

    subgraph "Data Transformation"
        PRICE --> BIN["bin_mapping()"]
        BIN --> BINS["Return Bins (U1, U2, D1, etc.)"]
        ARTICLES --> FILTER["News Filtering"]
        FILTER --> SAMPLE["sample_news()"]
        SAMPLE --> SELECTED["Selected News Items"]
        FINANCIALS --> FORMAT["Format Financials"]
        FORMAT --> METRICS["Key Financial Metrics"]
    end

    subgraph "Prompt Assembly"
        BINS --> PROMPT["get_all_prompts()"]
        SELECTED --> PROMPT
        METRICS --> PROMPT
        PROMPT --> FINAL["Final Prompt Structure"]
    end
```

The data processing involves several key functions:

1. `get_returns()`: Retrieves historical stock prices and calculates weekly returns, which are then mapped to categorical bins using `bin_mapping()`.
2. `get_news()`: Collects and filters news articles relevant to the company within specified time periods.
3. `get_basics()`: Gathers basic financial metrics from company reports.
4. `get_all_prompts()`: Assembles the processed data into a structured prompt format for the model.

Sources:
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb:60-161]()
- [fingpt/FinGPT_Forecaster/prompt.py:75-103]()
- [fingpt/FinGPT_Forecaster/data_infererence_fetch.py:14-119]()

### Return Categorization

Weekly stock returns are mapped to categorical bins using the `bin_mapping()` function:

| Bin Label | Meaning |
|-----------|---------|
| U1 | Up by 0-1% |
| U2 | Up by 1-2% |
| U3 | Up by 2-3% |
| U4 | Up by 3-4% |
| U5 | Up by 4-5% |
| U5+ | Up by more than 5% |
| D1 | Down by 0-1% |
| D2 | Down by 1-2% |
| D3 | Down by 2-3% |
| D4 | Down by 3-4% |
| D5 | Down by 4-5% |
| D5+ | Down by more than 5% |

This binning helps standardize the prediction task and provides a consistent format for model outputs.

Sources:
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb:60-65]()
- [fingpt/FinGPT_Forecaster/prompt.py:81-95]()

## Model Architecture and Fine-tuning

### Base Model

FinGPT Forecaster is built on the Llama-2-7b-chat-hf model, a large language model with 7 billion parameters developed by Meta AI. The model is specifically designed for conversational tasks and provides a strong foundation for financial analysis.

Sources:
- [fingpt/FinGPT_Forecaster/README.md:5]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:43-52]()

### Fine-tuning with LoRA

The system uses Low-Rank Adaptation (LoRA) for efficient fine-tuning. LoRA enables parameter-efficient adaptation of large language models by adding small, trainable rank decomposition matrices to certain layers while keeping most of the base model frozen.

```mermaid
flowchart TD
    subgraph "Base Model Components"
        LLM["Llama-2-7b-chat-hf"]
        FROZEN["Frozen_Parameters"]
        LLM --> FROZEN
    end

    subgraph "LoRA Configuration"
        CONFIG["LoraConfig
        task_type: CAUSAL_LM
        r: 8
        lora_alpha: 16
        lora_dropout: 0.1"]
        
        TARGETS["Target_Modules:
        q_proj, k_proj, v_proj,
        o_proj, gate_proj, 
        up_proj, down_proj"]
        
        CONFIG --> TARGETS
    end

    subgraph "Training Process"
        PEFT["get_peft_model()"]
        TRAINER["HF_Trainer"]
        EVAL["GenerationEvalCallback"]
    end

    FROZEN --> PEFT
    TARGETS --> PEFT
    PEFT --> TRAINER
    TRAINER --> EVAL
    EVAL --> METRICS["Evaluation_Metrics"]
```

The LoRA configuration in FinGPT Forecaster targets key attention and MLP layers:

```python
peft_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    inference_mode=False,
    r=8,
    lora_alpha=16,
    lora_dropout=0.1,
    target_modules=lora_module_dict[args.base_model],
    bias='none',
)
```

The target modules are defined in the `lora_module_dict`:

```python
lora_module_dict = {
    'chatglm2': ['query_key_value'],
    'llama2': [
        'q_proj', 'k_proj', 'v_proj',
        'o_proj', 'gate_proj', 'up_proj', 'down_proj',
    ],
}
```

Sources:
- [fingpt/FinGPT_Forecaster/train_lora.py:157-166]()
- [fingpt/FinGPT_Forecaster/utils.py:9-16]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:61-64]()

### Training Process

The training process uses the Hugging Face `Trainer` class with a custom evaluation callback to monitor generation quality:

1. The base model is loaded and prepared for LoRA fine-tuning
2. Training data is processed and tokenized
3. A custom `GenerationEvalCallback` evaluates model performance during training
4. The model is trained using DeepSpeed for efficient multi-GPU training

The training script supports configuration of hyperparameters including learning rate, batch size, number of epochs, and warm-up ratio.

Sources:
- [fingpt/FinGPT_Forecaster/train_lora.py:34-80]()
- [fingpt/FinGPT_Forecaster/train_lora.py:126-195]()
- [fingpt/FinGPT_Forecaster/train.sh:6-21]()

## Prompt Engineering

### System Prompt

FinGPT Forecaster uses a carefully crafted system prompt to establish the role and output format:

```
You are a seasoned stock market analyst. Your task is to list the positive developments 
and potential concerns for companies based on relevant news and basic financials from 
the past weeks, then provide an analysis and prediction for the companies' stock price 
movement for the upcoming week. Your answer format should be as follows:

[Positive Developments]:
1. ...

[Potential Concerns]:
1. ...

[Prediction & Analysis]
Prediction: ...
Analysis: ...
```

This system prompt is defined in the `SYSTEM_PROMPT` constant and is prepended to user prompts during inference.

Sources:
- [fingpt/FinGPT_Forecaster/app.py:46-47]()
- [fingpt/FinGPT_Forecaster/data.py:203-207]()

### User Prompt Structure

```mermaid
graph TD
    subgraph "User Prompt Components"
        CI["Company_Introduction"]
        PD["Price_Data_History"]
        NEWS["News_Articles"]
        BF["Basic_Financials"]
        REQ["Analysis_Request"]
    end
    
    subgraph "Full Prompt Structure"
        SYS["System_Prompt"]
        USER["User_Prompt"]
        CI --> USER
        PD --> USER
        NEWS --> USER
        BF --> USER
        REQ --> USER
        SYS --> FULL["Complete_Prompt"]
        USER --> FULL
    end
    
    FULL --> MODEL["Model_Input"]
```

Each user prompt contains:

1. **Company Introduction**: Basic information about the company
   ```
   [Company Introduction]:
   
   {name} is a leading entity in the {industry} sector. Incorporated and publicly traded since {ipo}, the company has established its reputation as one of the key players in the market...
   ```

2. **Historical Price Data**: Weekly price movements
   ```
   From {start_date} to {end_date}, {name}'s stock price {increased/decreased} from {start_price} to {end_price}. Company news during this period are listed below:
   ```

3. **News Articles**: Selected headlines and summaries
   ```
   [Headline]: ...
   [Summary]: ...
   ```

4. **Basic Financials** (optional): Key financial metrics
   ```
   [Basic Financials]:
   {attr1}: {value1}
   {attr2}: {value2}
   ...
   ```

5. **Analysis Request**: Instruction for generating the prediction
   ```
   Based on all the information before {date}, let's first analyze the positive developments and potential concerns for {symbol}... Then make your prediction of the {symbol} stock price movement for next week ({period})...
   ```

The final prompt is wrapped with Llama-2 instruction format tags `[INST]`, `<<SYS>>`, etc.

Sources:
- [fingpt/FinGPT_Forecaster/README.md:80-106]()
- [fingpt/FinGPT_Forecaster/prompt.py:14-35]()
- [fingpt/FinGPT_Forecaster/prompt.py:97-103]()
- [fingpt/FinGPT_Forecaster/data.py:199-202]()

## Training Pipeline

### Dataset Creation

The training pipeline begins with creating a dataset from historical financial data:

```mermaid
flowchart TD
    subgraph "Raw Data Collection"
        SYMBOLS["Index_Symbols
        (DOW_30, CRYPTO, etc.)"] --> PREPARE["prepare_data_for_symbol()"]
        PREPARE --> CSV["Stock_CSV_Files"]
    end
    
    subgraph "Prompt Generation"
        CSV --> PROMPTS["get_all_prompts()"]
        PROMPTS --> GPT4["query_gpt4()"]
        GPT4 --> RESPONSES["GPT-4_Responses"]
    end
    
    subgraph "Dataset Formatting"
        RESPONSES --> FORMAT["gpt4_to_llama()"]
        FORMAT --> PAIRS["Instruction_Tuning_Pairs"]
        PAIRS --> DATASET["HuggingFace_Dataset"]
        DATASET --> SAVE["Save_to_Disk"]
    end
```

The dataset creation involves:

1. Collecting stock data for specified indices (e.g., DOW30, CRYPTO)
2. Generating prompts with historical data using `get_all_prompts()`
3. Getting high-quality responses from GPT-4 with `query_gpt4()`
4. Converting GPT-4 responses to Llama-2 format with `gpt4_to_llama()`
5. Creating a HuggingFace dataset with train/test splits

Sources:
- [fingpt/FinGPT_Forecaster/data_pipeline.py:12-67]()
- [fingpt/FinGPT_Forecaster/data.py:152-191]()
- [fingpt/FinGPT_Forecaster/data.py:210-293]()

### Training Execution

The training is executed using the `train_lora.py` script with DeepSpeed integration:

```bash
deepspeed \
--include localhost:2,3 \
train_lora.py \
--run_name dow30-llama2 \
--base_model llama2 \
--dataset dow30-20230601-20230930-llama \
--max_length 4096 \
--batch_size 1 \
--gradient_accumulation_steps 16 \
--learning_rate 5e-5 \
--num_epochs 5 \
--log_interval 10 \
--warmup_ratio 0.03 \
--scheduler constant \
--evaluation_strategy steps \
--ds_config config.json
```

The training supports various configuration options including:
- Base model selection
- Dataset selection
- Learning rate and scheduler
- Batch size and gradient accumulation
- Evaluation strategy

Sources:
- [fingpt/FinGPT_Forecaster/train.sh:6-21]()
- [fingpt/FinGPT_Forecaster/train_lora.py:198-222]()

## Inference and Deployment

### Inference Pipeline

```mermaid
flowchart TD
    subgraph "Input Parameters"
        TICKER["ticker_symbol"]
        DATE["prediction_date"]
        WEEKS["past_weeks_count"]
        BASICS["use_basics_flag"]
    end

    subgraph "Data Retrieval and Processing"
        PARAMS["Input_Parameters"] --> PROMPT["construct_prompt()"]
        PROMPT --> TOKEN["tokenizer()"]
        TOKEN --> INPUTS["Model_Inputs"]
    end

    subgraph "Model Inference"
        INPUTS --> GENERATE["model.generate()"]
        GENERATE --> RAW["Raw_Output"]
        RAW --> PARSE["Parse_Response"]
    end

    PARSE --> OUTPUT["Structured_Output"]
```

The inference process involves:

1. Accepting input parameters (ticker, date, weeks count, basics flag)
2. Retrieving financial data and constructing a prompt
3. Tokenizing the prompt for model input
4. Generating a response with the fine-tuned model
5. Parsing the response into structured sections

Sources:
- [fingpt/FinGPT_Forecaster/app.py:229-272]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:96-111]()

### Deployment Options

#### Gradio Web Interface

FinGPT Forecaster provides a Gradio-based web interface for easy interaction:

```mermaid
graph TD
    subgraph "User Interface Components"
        TICKER["Ticker_Textbox"] --> PREDICT["predict()"]
        DATE["Date_Textbox"] --> PREDICT
        WEEKS["Weeks_Slider"] --> PREDICT
        BASICS["Basics_Checkbox"] --> PREDICT
    end
    
    subgraph "Processing Pipeline"
        PREDICT --> PROMPT["construct_prompt()"]
        PROMPT --> MODEL["Forecaster_Model"]
        MODEL --> OUTPUT["Structured_Output"]
    end
    
    subgraph "Display Components"
        OUTPUT --> INFO["Information_Textbox"]
        OUTPUT --> RESPONSE["Response_Textbox"]
    end
```

The interface allows users to:
- Enter a ticker symbol
- Specify a date for prediction
- Select the number of past weeks to consider (1-4)
- Toggle inclusion of basic financials
- View structured analysis results

Sources:
- [fingpt/FinGPT_Forecaster/app.py:275-318]()
- [fingpt/FinGPT_Forecaster/README.md:8-26]()

#### Python API Integration

The system can be integrated into other applications via Python:

```python
# Load models
base_model = AutoModelForCausalLM.from_pretrained(
    'meta-llama/Llama-2-7b-chat-hf',
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.float16,
)
model = PeftModel.from_pretrained(base_model, 'FinGPT/fingpt-forecaster_dow30_llama2-7b_lora')
tokenizer = AutoTokenizer.from_pretrained('meta-llama/Llama-2-7b-chat-hf')

# Prepare prompt and generate
prompt = construct_prompt(ticker, date, n_weeks, use_basics)
inputs = tokenizer(prompt, return_tensors='pt')
inputs = {key: value.to(model.device) for key, value in inputs.items()}
res = model.generate(**inputs, max_length=4096)
output = tokenizer.decode(res[0], skip_special_tokens=True)
answer = re.sub(r'.*\[/INST\]\s*', '', output, flags=re.DOTALL)
```

Sources:
- [fingpt/FinGPT_Forecaster/README.md:36-73]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:1-77]()

## Evaluation and Performance

### Evaluation Metrics

FinGPT Forecaster is evaluated using multiple metrics:

| Metric Type | Specific Metrics | Function |
|-------------|------------------|----------|
| Prediction Accuracy | Binary Accuracy | Proportion of correct up/down predictions |
| Prediction Accuracy | Mean Square Error (MSE) | Error in predicting percentage magnitude |
| Analysis Quality | ROUGE-1 Score | Unigram overlap with reference |
| Analysis Quality | ROUGE-2 Score | Bigram overlap with reference |
| Analysis Quality | ROUGE-L Score | Longest common subsequence with reference |

These metrics are calculated in the `calc_metrics()` function, which parses the model's output and compares it with ground truth references.

The `parse_answer()` function extracts structured information from the model's output, including:
- Positive developments
- Potential concerns
- Prediction (both binary direction and percentage)
- Analysis content

Sources:
- [fingpt/FinGPT_Forecaster/utils.py:76-109]()
- [fingpt/FinGPT_Forecaster/utils.py:125-161]()
- [fingpt/FinGPT_Forecaster/utils.py:112-122]()

## Technical Requirements

### Dependencies

FinGPT Forecaster requires the following dependencies:

```
torch==2.0.1
transformers==4.32.0
peft==0.5.0
pandas
yfinance
finnhub-python
nvidia-ml-py3
```

### API Requirements

- finnhub API key for financial data retrieval
- HuggingFace token for accessing Llama-2 models

### Hardware Recommendations

- GPU with at least 16GB VRAM for inference
- Multiple GPUs for training (the training script supports DeepSpeed for distributed training)

Sources:
- [fingpt/FinGPT_Forecaster/requirements.txt:1-7]()
- [fingpt/FinGPT_Forecaster/app.py:18-19]()
- [fingpt/FinGPT_Forecaster/train.sh:6-7]()

## Supported Market Indices

FinGPT Forecaster supports analysis of multiple market indices:

| Index | Description | Symbols |
|-------|-------------|---------|
| DOW_30 | Dow Jones Industrial Average | AXP, AMGN, AAPL, BA, etc. |
| EURO_STOXX_50 | European blue-chip stock index | ADS.DE, ADYEN.AS, AD.AS, etc. |
| CRYPTO | Major cryptocurrencies | BTC-USD, ETH-USD, ADA-USD, etc. |

The system has been primarily trained and tested on DOW30 stocks but has shown good generalization to other indices and individual stocks.

Sources:
- [fingpt/FinGPT_Forecaster/indices.py:1-27]()
- [fingpt/FinGPT_Forecaster/README.md:5]()

## Limitations and Considerations

FinGPT Forecaster has several important limitations to consider:

1. **Prediction Uncertainty**: Financial markets are inherently unpredictable, and no model can consistently forecast price movements with high accuracy.

2. **Data Dependency**: The system's performance depends on the quality and relevance of available news and financial data.

3. **News Sampling Effects**: Results can vary based on the randomly sampled news articles, potentially introducing bias.

4. **Model Limitations**: The system inherits the limitations of its base Llama-2 model, including potential biases and hallucinations.

5. **Research Purpose**: The system is designed primarily as a research tool and demonstration of AI capabilities in finance, not as a standalone financial advisor.

Sources:
- [fingpt/FinGPT_Forecaster/README.md:111]()
- [fingpt/FinGPT_Forecaster/app.py:309-317]()

## Conclusion

FinGPT Forecaster represents an innovative application of large language models to financial forecasting. By combining structured financial data with news analysis capabilities, it provides insights that can help inform investment decisions. The system demonstrates the potential of AI in financial analysis while acknowledging the inherent limitations of market prediction.

The modular architecture and efficient fine-tuning approach make it adaptable to different markets and extensible for future enhancements. Researchers and practitioners can leverage the codebase to explore further applications in financial AI.

---

# Page: Stock Price Prediction

# Stock Price Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_Forecaster/README.md](fingpt/FinGPT_Forecaster/README.md)
- [fingpt/FinGPT_Forecaster/app.py](fingpt/FinGPT_Forecaster/app.py)
- [fingpt/FinGPT_Forecaster/config.json](fingpt/FinGPT_Forecaster/config.json)
- [fingpt/FinGPT_Forecaster/data.py](fingpt/FinGPT_Forecaster/data.py)
- [fingpt/FinGPT_Forecaster/data_infererence_fetch.py](fingpt/FinGPT_Forecaster/data_infererence_fetch.py)
- [fingpt/FinGPT_Forecaster/data_pipeline.py](fingpt/FinGPT_Forecaster/data_pipeline.py)
- [fingpt/FinGPT_Forecaster/demo.ipynb](fingpt/FinGPT_Forecaster/demo.ipynb)
- [fingpt/FinGPT_Forecaster/indices.py](fingpt/FinGPT_Forecaster/indices.py)
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb](fingpt/FinGPT_Forecaster/prepare_data.ipynb)
- [fingpt/FinGPT_Forecaster/prompt.py](fingpt/FinGPT_Forecaster/prompt.py)
- [fingpt/FinGPT_Forecaster/requirements.txt](fingpt/FinGPT_Forecaster/requirements.txt)
- [fingpt/FinGPT_Forecaster/train.sh](fingpt/FinGPT_Forecaster/train.sh)
- [fingpt/FinGPT_Forecaster/train_lora.py](fingpt/FinGPT_Forecaster/train_lora.py)
- [fingpt/FinGPT_Forecaster/utils.py](fingpt/FinGPT_Forecaster/utils.py)

</details>



## Purpose and Scope

The Stock Price Prediction module, also known as FinGPT-Forecaster, is designed to predict stock price movements based on market news and optional basic financials related to specified companies. It analyzes recent company news and financial data to identify positive developments and potential concerns, then provides a prediction for the coming week along with supporting analysis. This wiki page explains how the system works, how it's trained, and how to use it.

For information about the data pipeline and training process of the Forecaster module, see [Data Pipeline and Training](#4.2).
For information about Chinese market forecasting, see [Chinese Market Forecasting](#4.3).

Sources: [fingpt/FinGPT_Forecaster/README.md:3-6]()

## System Overview

FinGPT-Forecaster is a fine-tuned version of Llama-2-7b-chat with Low-Rank Adaptation (LoRA) trained on DOW30 market data. It takes historical market news, company information, and optionally basic financial metrics as input and outputs:

1. **Positive Developments**: Key positive factors identified from the news
2. **Potential Concerns**: Key risks or challenges identified from the news
3. **Prediction**: Expected stock price movement for the coming week
4. **Analysis**: A summary analysis explaining the reasoning behind the prediction

The system has shown good generalization capabilities beyond its training on DOW30 companies.

Sources: [fingpt/FinGPT_Forecaster/README.md:3-6](), [fingpt/FinGPT_Forecaster/README.md:74-106]()

## Architecture

```mermaid
flowchart TD
    subgraph "Data Collection"
        YF["yfinance API"]
        FH["finnhub API"]
        YF -- "Historical Prices" --> DM["Data Manager"]
        FH -- "Company Profile" --> DM
        FH -- "Market News" --> DM
        FH -- "Basic Financials" --> DM
    end

    subgraph "Prompt Engineering"
        DM --> PC["prepare_prompt()"]
        PS["SYSTEM_PROMPT"] --> PC
        PC --> FP["Final Prompt"]
    end

    subgraph "Inference"
        LM["Llama-2-7b-chat Base Model"] --> FT["Fine-tuned Model\nwith LoRA"]
        FP --> FT
        FT --> PR["Prediction Result"]
    end

    subgraph "Output Processing"
        PR --> PA["parse_answer()"]
        PA --> SR["Structured Response\n- Positive Developments\n- Potential Concerns\n- Prediction\n- Analysis"]
    end
```

The system operates through a pipeline of data collection, prompt engineering, model inference, and output processing. It relies on external financial data APIs to gather the necessary information for generating predictions.

Sources: [fingpt/FinGPT_Forecaster/utils.py:76-109](), [fingpt/FinGPT_Forecaster/prompt.py:104-162](), [fingpt/FinGPT_Forecaster/data_infererence_fetch.py:13-118]()

## Data Sources and Processing

The Stock Price Prediction system uses multiple data sources to build a comprehensive view of a company's position:

| Data Type | Source | Purpose |
|-----------|--------|---------|
| Company Profile | finnhub | Provides basic company information like industry, market cap, etc. |
| Historical Prices | yfinance | Weekly stock price data to establish trends |
| Market News | finnhub | Company-specific news articles that may influence stock price |
| Basic Financials | finnhub | Optional financial metrics (quarterly reports data) |

Data processing involves several steps:
1. Retrieving weekly stock price data and calculating returns
2. Collecting company news within specific date ranges
3. Retrieving and filtering relevant basic financial information
4. Organizing this data into structured prompts for the model

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        get_returns["get_returns(symbol)"] --> data1["Price Data"]
        get_news["get_news(symbol, data)"] --> data2["News Data"]
        get_basics["get_basics(symbol, data)"] --> data3["Financial Data"]
    end

    subgraph "Prompt Construction"
        data1 --> prompt["get_all_prompts()"]
        data2 --> prompt
        data3 --> prompt
        prompt --> final["Structured Prompts"]
    end

    subgraph "Data Binning"
        bin_mapping["bin_mapping()"] --"Categorize Returns"--> labels["Return Labels\n(U1, U2, D1, D2, etc.)"]
    end
```

Sources: [fingpt/FinGPT_Forecaster/prepare_data.ipynb:60-161](), [fingpt/FinGPT_Forecaster/data.py:28-130](), [fingpt/FinGPT_Forecaster/prompt.py:14-74]()

## Model Architecture and Training

The Stock Price Prediction system uses a fine-tuned language model with the following characteristics:

### Base Model and Adaptations

- **Base Model**: Llama-2-7b-chat-hf
- **Fine-tuning Method**: Low-Rank Adaptation (LoRA)
- **Target Modules**: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj
- **Training Data**: DOW30 market data from historical periods

### Training Process

```mermaid
flowchart TD
    subgraph "Data Preparation"
        PD["prepare_data_for_company()"] --> SD["Stock Data"]
        SD --> Generate["get_all_prompts()"]
        Generate --> Dataset["Training Dataset"]
    end

    subgraph "Model Setup"
        BM["Base Model:\nLlama-2-7b-chat"] --> LC["LoRA Config\nr=8, alpha=16, dropout=0.1"]
        LC --> PM["Adapted Model"]
    end

    subgraph "Training Loop"
        Dataset --> Train["Trainer\n(HF Transformers)"]
        PM --> Train
        Train --> Eval["GenerationEvalCallback"]
        Eval --> Metrics["Evaluation Metrics"]
        Metrics --> Train
    end

    subgraph "Output"
        Train --> Final["Fine-tuned\nLoRA Adapter"]
    end
```

The system tracks several evaluation metrics during training:
- Binary prediction accuracy (up/down)
- Mean squared error for prediction magnitude
- ROUGE scores for qualitative analysis of reasoning

Sources: [fingpt/FinGPT_Forecaster/train_lora.py:151-166](), [fingpt/FinGPT_Forecaster/utils.py:19-45](), [fingpt/FinGPT_Forecaster/utils.py:125-161]()

## Prompt Engineering

The system uses carefully structured prompts to guide the model toward generating useful predictions. The prompt structure includes:

1. **System Prompt**: Defines the model's role as a stock market analyst and specifies the desired output format
2. **Company Introduction**: Basic company information including industry, market cap, etc.
3. **Historical Data**: Price movements and selected news from previous weeks
4. **Basic Financials**: Optional financial metrics from recent quarters
5. **Task Description**: Specific instructions for analyzing positives, concerns, and making a prediction

Example prompt structure:

```
[INST]<<SYS>>
You are a seasoned stock market analyst. Your task is to list the positive developments and potential concerns for companies based on relevant news and basic financials from the past weeks, then provide an analysis and prediction for the companies' stock price movement for the upcoming week. Your answer format should be as follows:

[Positive Developments]:
1. ...

[Potential Concerns]:
1. ...

[Prediction & Analysis]
Prediction: ...
Analysis: ...
<</SYS>>

[Company Introduction]: ...

From {start_date} to {end_date}, {company}'s stock price {increased/decreased} from {start_price} to {end_price}. Company news during this period are listed below:

[Headline]: ...
[Summary]: ...

[Basic Financials]: ...

Based on all the information before {current_date}, let's first analyze the positive developments and potential concerns for {symbol}. Come up with 2-4 most important factors respectively and keep them concise. Most factors should be inferred from company related news. Then make your prediction of the {symbol} stock price movement for next week ({prediction_period}). Provide a summary analysis to support your prediction.[/INST]
```

Sources: [fingpt/FinGPT_Forecaster/prompt.py:97-103](), [fingpt/FinGPT_Forecaster/data.py:202-208](), [fingpt/FinGPT_Forecaster/app.py:46-47]()

## Prediction Process and Output Format

The prediction process uses the fine-tuned model to generate structured responses based on the input prompt. The output is expected to follow a specific format:

```
[Positive Developments]:
1. [First positive factor identified from news]
2. [Second positive factor identified from news]
...

[Potential Concerns]:
1. [First concern identified from news]
2. [Second concern identified from news]
...

[Prediction & Analysis]:
Prediction: [Up/Down by X-Y%]
Analysis: [Detailed explanation of reasoning behind prediction]
```

The system parses this structured output to extract the binary prediction (up/down), the predicted magnitude, and the qualitative analysis. This structured format makes it easier to evaluate the model's performance and to present the results in a user-friendly manner.

Sources: [fingpt/FinGPT_Forecaster/utils.py:76-109](), [fingpt/FinGPT_Forecaster/README.md:22-26]()

## Deployment and Usage

There are multiple ways to deploy and use the Stock Price Prediction system:

### HuggingFace Demo

The simplest way to try the system is through the HuggingFace Space demo at https://huggingface.co/spaces/FinGPT/FinGPT-Forecaster. This interface allows you to:
1. Enter a ticker symbol
2. Specify the date from which to make predictions
3. Set the number of past weeks to consider for news
4. Choose whether to include basic financial information

### Local Deployment

To deploy the model locally:

1. Install required dependencies: `pip install -r requirements.txt`
2. Load the model:
```python
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
import torch

base_model = AutoModelForCausalLM.from_pretrained(
    'meta-llama/Llama-2-7b-chat-hf',
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.float16,
)
tokenizer = AutoTokenizer.from_pretrained('meta-llama/Llama-2-7b-chat-hf')

model = PeftModel.from_pretrained(base_model, 'FinGPT/fingpt-forecaster_dow30_llama2-7b_lora')
model = model.eval()
```

3. Prepare your prompt and generate predictions:
```python
B_INST, E_INST = "[INST]", "[/INST]"
B_SYS, E_SYS = "<<SYS>>\n", "\n<</SYS>>\n\n"

prompt = B_INST + B_SYS + {SYSTEM_PROMPT} + E_SYS + {YOUR_PROMPT} + E_INST
inputs = tokenizer(prompt, return_tensors='pt')
inputs = {key: value.to(model.device) for key, value in inputs.items()}
        
res = model.generate(
    **inputs, max_length=4096, do_sample=True,
    eos_token_id=tokenizer.eos_token_id,
    use_cache=True
)
output = tokenizer.decode(res[0], skip_special_tokens=True)
answer = re.sub(r'.*\[/INST\]\s*', '', output, flags=re.DOTALL)
```

For more detailed usage examples, refer to the demo notebook: [fingpt/FinGPT_Forecaster/demo.ipynb]().

Sources: [fingpt/FinGPT_Forecaster/README.md:28-73](), [fingpt/FinGPT_Forecaster/app.py:275-319]()

## Custom Training

To train your own version of the model:

1. Collect data using the provided utilities:
```python
from data_pipeline import main as data_pipeline_main

# Configure data collection parameters
args = {
    "index_name": "dow",  # Options: "dow", "euro", "crypto"
    "start_date": "2022-12-31",
    "end_date": "2023-12-31",
    "min_past_weeks": 1,
    "max_past_weeks": 4,
    "train_ratio": 0.6
}

# Run the data pipeline
data_pipeline_main(args)
```

2. Fine-tune the model using the LoRA approach:
```bash
deepspeed \
--include localhost:0,1 \
train_lora.py \
--run_name your_model_name \
--base_model llama2 \
--dataset your_dataset_name \
--max_length 4096 \
--batch_size 1 \
--gradient_accumulation_steps 16 \
--learning_rate 5e-5 \
--num_epochs 5 \
--warmup_ratio 0.03 \
--scheduler constant \
--evaluation_strategy steps \
--ds_config config.json
```

Sources: [fingpt/FinGPT_Forecaster/data_pipeline.py:12-67](), [fingpt/FinGPT_Forecaster/train.sh:6-21]()

## Limitations and Considerations

When using the Stock Price Prediction system, it's important to be aware of its limitations:

1. **Data Dependency**: The system relies on the quality and relevance of news articles and financial data
2. **Random Sampling**: The demo uses randomly selected news, which may introduce bias
3. **Market Complexity**: Stock markets are influenced by many factors not captured in news
4. **Model Constraints**: The model's output is limited by the capabilities of the base LLM
5. **Not Financial Advice**: The system is for demonstration purposes and should not be used as financial advice

The system's performance will vary depending on factors such as:
- The ticker symbol (works best on symbols similar to its training data)
- The timeframe selected
- The quantity and quality of available news
- Market conditions and volatility

Sources: [fingpt/FinGPT_Forecaster/README.md:25-26](), [fingpt/FinGPT_Forecaster/README.md:111-111](), [fingpt/FinGPT_Forecaster/app.py:310-317]()

---

# Page: Data Pipeline and Training

# Data Pipeline and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb](fingpt/FinGPT_Forecaster/AAAI-Good-Data/Testing.ipynb)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/Training.ipynb](fingpt/FinGPT_Forecaster/AAAI-Good-Data/Training.ipynb)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json](fingpt/FinGPT_Forecaster/AAAI-Good-Data/config.json)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh](fingpt/FinGPT_Forecaster/AAAI-Good-Data/train.sh)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py](fingpt/FinGPT_Forecaster/AAAI-Good-Data/train_lora.py)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py](fingpt/FinGPT_Forecaster/AAAI-Good-Data/utils.py)
- [fingpt/FinGPT_Forecaster/AAAI-Good-Data/yes.gitkeep](fingpt/FinGPT_Forecaster/AAAI-Good-Data/yes.gitkeep)
- [fingpt/FinGPT_Forecaster/data.py](fingpt/FinGPT_Forecaster/data.py)
- [fingpt/FinGPT_Forecaster/data_infererence_fetch.py](fingpt/FinGPT_Forecaster/data_infererence_fetch.py)
- [fingpt/FinGPT_Forecaster/data_pipeline.py](fingpt/FinGPT_Forecaster/data_pipeline.py)
- [fingpt/FinGPT_Forecaster/demo.ipynb](fingpt/FinGPT_Forecaster/demo.ipynb)
- [fingpt/FinGPT_Forecaster/indices.py](fingpt/FinGPT_Forecaster/indices.py)
- [fingpt/FinGPT_Forecaster/prompt.py](fingpt/FinGPT_Forecaster/prompt.py)
- [fingpt/FinGPT_Forecaster/train_lora.py](fingpt/FinGPT_Forecaster/train_lora.py)
- [fingpt/FinGPT_Forecaster/utils.py](fingpt/FinGPT_Forecaster/utils.py)

</details>



This document explains the data pipeline and training process for the FinGPT Forecaster system. The data pipeline is responsible for collecting, processing, and structuring financial data for training language models to predict stock prices. The training process involves fine-tuning large language models using Low-Rank Adaptation (LoRA) on the processed data.

For information on how to use the trained models for stock price prediction, see [Stock Price Prediction](#4.1).

## Data Pipeline Architecture

The FinGPT Forecaster's data pipeline is a multi-stage process that transforms raw financial data into structured datasets suitable for training language models. The pipeline handles data for various financial indices including DOW-30, EURO-STOXX-50, and cryptocurrencies.

```mermaid
flowchart TD
    subgraph "Data Acquisition"
        A1["fetch_all_data()"] --> |"Historical Stock Prices"| A2["get_returns()"]
        A1 --> |"Company News"| A3["get_news()"]
        A1 --> |"Financial Metrics"| A4["get_basics()"]
    end
    
    subgraph "Data Processing"
        B1["prepare_data_for_symbol()"] --> B2["bin_mapping()"]
        B2 --> B3["get_all_prompts()"]
    end
    
    subgraph "GPT-4 Analysis"
        C1["query_gpt4()"] --> C2["append_to_csv()"]
    end
    
    subgraph "Dataset Creation"
        D1["create_dataset()"] --> D2["gpt4_to_llama()"]
        D2 --> D3["Dataset.from_dict()"]
    end
    
    A1 --> B1
    B3 --> C1
    C2 --> D1
    D3 --> E["Training Data"]
```

Sources: [fingpt/FinGPT_Forecaster/data_pipeline.py](), [fingpt/FinGPT_Forecaster/data.py](), [fingpt/FinGPT_Forecaster/prompt.py](), [fingpt/FinGPT_Forecaster/data_infererence_fetch.py]()

### Data Acquisition

The data acquisition phase involves collecting three types of financial data:

1. **Historical Stock Prices**: Retrieved using Yahoo Finance API (`yfinance`) with weekly sampling
2. **Company News**: Collected from Finnhub API for each time period
3. **Basic Financial Metrics**: Quarterly financial data from Finnhub API

```python
# Examples of data sources and retrieval
stock_data = yf.download(stock_symbol, start=start_date, end=end_date)  # Historical prices
weekly_news = finnhub_client.company_news(symbol, _from=start_date, to=end_date)  # News
basic_financials = finnhub_client.company_basic_financials(symbol, 'all')  # Financials
```

The collected data is processed into a structured format with the following key fields:

| Field | Description |
|-------|-------------|
| Start Date | Beginning of the time period |
| End Date | End of the time period |
| Start Price | Stock price at the beginning |
| End Price | Stock price at the end |
| Weekly Returns | Percentage change in price |
| Bin Label | Categorized return (e.g., "U2" for "Up 2%") |
| News | JSON array of relevant news articles |
| Basics | JSON object of financial metrics |

Sources: [fingpt/FinGPT_Forecaster/data.py:36-115](), [fingpt/FinGPT_Forecaster/data_infererence_fetch.py:26-81]()

### Data Processing

The data processing stage transforms raw financial data into structured formats and generates prompts for GPT-4 analysis. A key component is the `bin_mapping()` function, which categorizes percentage returns into discrete bins:

```python
# Example of bin mapping function
def bin_mapping(ret):
    up_down = 'U' if ret >= 0 else 'D'
    integer = math.ceil(abs(100 * ret))
    return up_down + (str(integer) if integer <= 5 else '5+')
```

This produces labels like:
- **U2**: Up by 1-2%
- **D3**: Down by 2-3%
- **U5+**: Up by more than 5%

These labels are used in the prompt generation process, which creates context-rich prompts containing:
1. Company/cryptocurrency introduction
2. Historical price movements
3. Relevant news from previous weeks
4. Basic financial metrics

Sources: [fingpt/FinGPT_Forecaster/data.py:28-34](), [fingpt/FinGPT_Forecaster/prompt.py:14-164]()

### GPT-4 Analysis

This stage involves querying OpenAI's GPT-4 model to generate expert financial analysis for each prompt. The expert analysis serves as ground truth for training the FinGPT models.

```mermaid
flowchart LR
    A["Financial Data & Prompt"] --> B["OpenAI API"]
    B --> C["GPT-4 Model"]
    C --> D["Expert Analysis"]
    D --> E["CSV Storage"]
    
    subgraph "Analysis Structure"
        E1["Positive Developments"]
        E2["Potential Concerns"]
        E3["Prediction & Analysis"]
    end
    
    D --> E1
    D --> E2
    D --> E3
```

The GPT-4 analysis follows a specific structure:
1. **Positive Developments**: List of bullish factors for the stock/crypto
2. **Potential Concerns**: List of bearish factors
3. **Prediction & Analysis**: Price movement prediction with supporting analysis

This structured approach creates a high-quality labeled dataset for training.

Sources: [fingpt/FinGPT_Forecaster/data.py:137-192]()

### Dataset Creation

The final stage of the pipeline transforms the collected data and GPT-4 analysis into a format suitable for training language models. This involves:

1. Reformatting GPT-4 responses into a structured prompt-response format
2. Creating instruction-tuning prompts with system context
3. Splitting data into training and testing sets

The resulting dataset follows the Hugging Face `datasets` format with the following structure:

```
Dataset({
    features: ['prompt', 'answer', 'period', 'label', 'symbol'],
    num_rows: XXX
})
```

Each entry contains:
- `prompt`: The instruction prompt with market context
- `answer`: GPT-4's structured analysis and prediction
- `period`: Time period for the prediction
- `label`: The price movement bin label
- `symbol`: The stock/crypto symbol

Sources: [fingpt/FinGPT_Forecaster/data.py:210-293]()

## Training Process

The FinGPT Forecaster uses Parameter-Efficient Fine-Tuning (PEFT) with Low-Rank Adaptation (LoRA) to customize large language models for stock price prediction.

```mermaid
flowchart TD
    A["Base LLM\n(Llama-2-7b-chat-hf)"] --> B["LoRA Adapter"]
    B --> C["PEFT Model"]
    
    D["Training Dataset"] --> E["DataCollatorForSeq2Seq"]
    E --> F["Trainer"]
    
    C --> F
    F --> G["Evaluation"]
    G --> |"Feedback"| F
    F --> H["Finetuned Model"]
```

Sources: [fingpt/FinGPT_Forecaster/train_lora.py]()

### Model Architecture

The training process uses a base language model (typically Llama-2-7b-chat-hf) with a LoRA adapter for efficient fine-tuning. The LoRA configuration targets specific modules in the base model:

```python
# LoRA configuration for different model architectures
lora_module_dict = {
    'chatglm2': ['query_key_value'],
    'llama2': [
        'q_proj', 'k_proj', 'v_proj',
        'o_proj', 'gate_proj', 'up_proj', 'down_proj',
    ],
}
```

Key LoRA parameters:
- **Rank (r)**: 8
- **Alpha**: 16
- **Dropout**: 0.1
- **Target modules**: Model-specific projection layers

Sources: [fingpt/FinGPT_Forecaster/utils.py:9-16](), [fingpt/FinGPT_Forecaster/train_lora.py:157-166]()

### Training Process

The training process uses the Hugging Face `Trainer` API with the following components:

1. **Tokenization**: Converting prompts and answers to token IDs with handling for long sequences
2. **Data Collation**: Padding and batching using `DataCollatorForSeq2Seq`
3. **Gradient Checkpointing**: Enabled for memory efficiency
4. **DeepSpeed Integration**: Optional for distributed training

Training hyperparameters:
- **Learning rate**: 1e-4 (default)
- **Batch size**: 4 per device (default)
- **Gradient accumulation steps**: 8 (default)
- **Warmup ratio**: 0.05 (default)
- **Training epochs**: 8 (default)

Sources: [fingpt/FinGPT_Forecaster/train_lora.py:82-196]()

### Evaluation Metrics

During training, a custom `GenerationEvalCallback` evaluates the model periodically on a subset of the test data. The evaluation metrics include:

1. **Binary Accuracy**: Correctness of up/down prediction
2. **Mean Squared Error**: Error in percentage prediction
3. **ROUGE Scores**: Similarity of generated analysis to ground truth
   - Positive developments
   - Potential concerns
   - Summary analysis

The callback logs these metrics to Weights & Biases for tracking.

```python
# Key evaluation metrics
metrics = {
    "valid_count": len(answers_dict['prediction']),
    "bin_acc": bin_acc,  # Binary accuracy
    "mse": mse,  # Mean squared error
    "pros_rouge_scores": pros_rouge_scores,  # ROUGE scores for positive developments
    "cons_rouge_scores": cons_rouge_scores,  # ROUGE scores for potential concerns
    "anal_rouge_scores": anal_rouge_scores,  # ROUGE scores for analysis
}
```

Sources: [fingpt/FinGPT_Forecaster/utils.py:125-173](), [fingpt/FinGPT_Forecaster/train_lora.py:34-79]()

## Data Pipeline Workflow

This section outlines the complete workflow from raw data to trained model.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A1["Data Sources\nYahoo Finance & Finnhub"] --> A2["prepare_data_for_symbol()"]
        A2 --> A3["CSV Storage"]
    end
    
    subgraph "Prompt Generation"
        B1["get_all_prompts()"] --> B2["Sample Historical Data"]
        B2 --> B3["Format Prompts"]
    end
    
    subgraph "GPT-4 Analysis"
        C1["query_gpt4()"] --> C2["OpenAI API"]
        C2 --> C3["GPT-4 Expert Analysis"]
    end
    
    subgraph "Dataset Creation"
        D1["create_dataset()"] --> D2["Train/Test Split"]
        D2 --> D3["Hugging Face Dataset"]
    end
    
    subgraph "Model Training"
        E1["train_lora.py"] --> E2["Base Model + LoRA"]
        E2 --> E3["Training Loop"]
        E3 --> E4["Evaluation Callback"]
        E4 --> |"Feedback"| E3
        E3 --> E5["Finetuned Model"]
    end
    
    A3 --> B1
    B3 --> C1
    C3 --> D1
    D3 --> E1
```

Sources: [fingpt/FinGPT_Forecaster/data_pipeline.py](), [fingpt/FinGPT_Forecaster/train_lora.py]()

## Usage Example

The following example demonstrates how to run the full data pipeline and training process:

1. **Data Collection and Processing**:
```bash
python data_pipeline.py --index_name=dow --start_date=2022-12-31 --end_date=2023-12-31 --min_past_weeks=1 --max_past_weeks=4 --train_ratio=0.6
```

2. **Model Training**:
```bash
python train_lora.py --run_name=my_forecaster --base_model=llama2 --dataset=fingpt-forecaster-dow-30-20221231-20231231-1-4-06 --batch_size=4 --learning_rate=1e-4 --num_epochs=8
```

3. **Model Inference** (in Python):
```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

# Load base model
base_model = AutoModelForCausalLM.from_pretrained('meta-llama/Llama-2-7b-chat-hf', trust_remote_code=True)
# Load LoRA adapter
model = PeftModel.from_pretrained(base_model, 'finetuned_models/my_forecaster_YYYYMMDDHHMM')
tokenizer = AutoTokenizer.from_pretrained('meta-llama/Llama-2-7b-chat-hf')

# Generate prediction
inputs = tokenizer(prompt, return_tensors='pt')
outputs = model.generate(**inputs, max_length=4096)
prediction = tokenizer.decode(outputs[0], skip_special_tokens=True)
```

Sources: [fingpt/FinGPT_Forecaster/demo.ipynb](), [fingpt/FinGPT_Forecaster/data_pipeline.py:12-67](), [fingpt/FinGPT_Forecaster/train_lora.py:198-222]()

## Data Sources and Limitations

The FinGPT Forecaster's data pipeline relies on external APIs that may have limitations:

1. **Finnhub API**: Used for company news and financial metrics
   - Rate limits apply (typically 60 requests per minute)
   - Coverage may vary by company and region

2. **Yahoo Finance API**: Used for historical stock prices
   - No official rate limits, but excessive requests may be blocked
   - Limited financial metrics compared to paid services

3. **OpenAI API (GPT-4)**: Used for generating expert analysis
   - Usage costs apply
   - Rate limits based on subscription tier

The pipeline includes retry logic and rate limiting to manage these constraints.

Sources: [fingpt/FinGPT_Forecaster/data.py:7-21](), [fingpt/FinGPT_Forecaster/data.py:175-191]()

---

# Page: Chinese Market Forecasting

# Chinese Market Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py](fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py)
- [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Formulate_training_data.ipynb](fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Formulate_training_data.ipynb)
- [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Inference_datapipe.py](fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Inference_datapipe.py)
- [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/requirement.txt](fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/requirement.txt)
- [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/train_lora.py](fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/train_lora.py)
- [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/utils.py](fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/utils.py)

</details>



## Purpose and Scope

This page documents the Chinese Market Forecasting component of FinGPT, a specialized version of the FinGPT Forecaster designed specifically for Chinese A-share markets. This system leverages financial news, historical price data, and fundamental financial information to generate stock price predictions on a weekly basis. It is tailored to handle Chinese financial market data and text, with customized data pipelines for retrieving and processing A-share stock information.

For information about the general stock price prediction system, see [FinGPT Forecaster Overview](#4) and [Stock Price Prediction](#4.1).

## System Architecture

The Chinese Market Forecaster follows a multi-stage pipeline architecture that transforms raw market data into actionable predictions through several processing steps.

```mermaid
flowchart TD
    subgraph "Data Acquisition"
        direction LR
        StockPrice["Stock Price Data (akshare)"]
        News["Financial News"]
        Basics["Basic Financial Data"]
    end

    subgraph "Data Processing"
        direction LR
        ReturnCalc["Weekly Return Calculation"]
        NewsMatching["News-Return Matching"]
        BasicsMatching["Financial Basics Matching"]
    end

    subgraph "Prompt Generation"
        direction LR
        CompanyPrompt["Company Profile"]
        HistoryContext["Historical Context"]
        CurrentWeekInfo["Current Week Information"]
        PromptTemplate["Prompt Template Assembly"]
    end

    subgraph "Model & Inference"
        direction LR
        FineTunedLLM["Fine-tuned LLaMA-2/ChatGLM2"]
        StructuredOutput["Structured Prediction"]
    end

    StockPrice --> ReturnCalc
    News --> NewsMatching
    Basics --> BasicsMatching
    
    ReturnCalc --> NewsMatching
    NewsMatching & BasicsMatching --> HistoryContext & CurrentWeekInfo
    
    HistoryContext & CurrentWeekInfo & CompanyPrompt --> PromptTemplate
    PromptTemplate --> FineTunedLLM
    FineTunedLLM --> StructuredOutput
```

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py:1-144](), [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Inference_datapipe.py:1-214]()

## Data Acquisition and Processing

The Chinese Market Forecaster relies on several key data sources to generate accurate predictions:

### Stock Price Data

The system retrieves historical A-share stock data using the `akshare` library, specifically using `ak.stock_zh_a_hist()` to access daily price histories. This data is then processed to calculate weekly returns and identify price trends.

```mermaid
flowchart TD
    A["get_return() Function"] --> B["Retrieve Stock Data via akshare"]
    B --> C["Convert to DateTime Format"]
    C --> D["Resample to Weekly Data"]
    D --> E["Calculate Weekly Returns"]
    E --> F["Transform Returns to Simplified Format"]
    
    style A stroke-width:2px
```

The stock return calculation performs the following steps:
1. Retrieves daily stock prices with price adjustments ("qfq" for forward adjustment)
2. Resamples the daily data to weekly data using forward fill
3. Calculates percentage changes between weeks
4. Maps returns to simplified categorical labels (e.g., "涨1" for "up 0-1%")

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py:21-57]()

### Financial News

The system collects financial news related to the target stock using:
- Historical news from saved datasets (for model training)
- Real-time news retrieval through APIs (for online inference)

The news data pipeline filters out duplicate news and selects relevant articles within the target time period. For inference, news is collected from Eastmoney (a major Chinese financial data provider) using the `stock_news_em()` function.

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py:112-136](), [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Inference_datapipe.py:24-100]()

### Basic Financial Data

The system incorporates fundamental financial metrics to enrich the forecasting context:

```python
key_financials = ['报告期', '净利润同比增长率', '营业总收入同比增长率', '流动比率', '速动比率', '资产负债率']
```

These metrics are retrieved using `ak.stock_financial_abstract_ths()` and matched to the appropriate time periods. The system ensures that only the most recent financial report data (prior to the prediction period) is included.

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py:68-104]()

## Prompt Engineering

The Chinese Market Forecaster utilizes a carefully designed prompt structure to elicit accurate predictions from the language model.

### Prompt Components

```mermaid
classDiagram
    class "Prompt Structure" {
        CompanyProfile
        HistoricalWeeklyData [1-2 weeks]
        CurrentFinancialBasics
        PredictionInstruction
    }
    
    class "CompanyProfile" {
        StockName
        Industry
        IPODate
        MarketCap
        TotalShares
        BusinessDescription
    }
    
    class "WeeklyData" {
        DateRange
        StartPrice
        EndPrice
        ReturnRate
        RelevantNews [3-5 items]
    }
    
    class "FinancialBasics" {
        ReportingPeriod
        NetProfitGrowthRate
        RevenueGrowthRate
        CurrentRatio
        QuickRatio
        DebtToAssetRatio
    }
    
    class "PredictionInstruction" {
        TargetDateRange
        FormatRequirements
    }
    
    "Prompt Structure" *-- "CompanyProfile"
    "Prompt Structure" *-- "WeeklyData"
    "Prompt Structure" *-- "FinancialBasics"
    "Prompt Structure" *-- "PredictionInstruction"
```

The system prompt instructs the model to act as an experienced stock market analyst and provide a structured analysis:

```
你是一名经验丰富的股票市场分析师。你的任务是根据公司在过去几周内的相关新闻和季度财务状况，列出公司的积极发展和潜在担忧，然后结合你对整体金融经济市场的判断，对公司未来一周的股价变化提供预测和分析。
```

The expected output format is specified as:
```
[积极发展]：
1. ...

[潜在担忧]：
1. ...

[预测和分析]：
预测涨跌幅：...
总结分析：...
```

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py:150-153](), [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py:275-342]()

### Historical Context and Sampling

The system incorporates historical data from previous weeks to provide context for predictions:
- Configurable number of past weeks (default: 1-2 weeks)
- Random sampling of news when there are too many articles (limits to 3-5 per week)
- Ensures chronological ordering of information

The `get_all_prompts_new()` function manages this context window and assembles the complete prompt structure.

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Ashare_data.py:263-342]()

## Training Data Generation and Model Fine-tuning

### Training Data Creation

The Chinese Market Forecaster uses a semi-supervised approach to create training data:

```mermaid
flowchart TD
    A["Raw Market Data (50+ Chinese Stocks)"] --> B["Create Structured Prompts"]
    B --> C["Generate Expert Responses with GPT-4"]
    C --> D["Format into Instruction-Tuning Pairs"]
    D --> E["Create Hugging Face Dataset"]
    E --> F["Split into Train/Test Sets"]
    
    style C stroke-width:2px
    style D stroke-width:2px
```

The process involves:
1. Collecting data for multiple stocks (e.g., Shanghai 50 Index constituents)
2. Generating prompt-answer pairs using GPT-4 as a teacher model
3. Formatting the data for instruction tuning with specific LLM templates
4. Creating a searchable dataset with additional metadata (stock symbol, period, label)

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Formulate_training_data.ipynb:1-352]()

### Model Fine-tuning

The system employs LoRA (Low-Rank Adaptation) to efficiently fine-tune large language models:

```mermaid
flowchart LR
    A["Base Models"] --> B["Llama-2-7b-chat-hf/ChatGLM2-6b"]
    B --> C["LoRA Fine-tuning"]
    C --> D["Chinese Market Specialized Model"]
    
    subgraph "LoRA Configuration"
        L1["r=8"]
        L2["alpha=16"]
        L3["dropout=0.1"]
        L4["target_modules=q_proj,k_proj,v_proj,etc."]
    end
    
    L1 & L2 & L3 & L4 --> C
```

The training script (`train_lora.py`) handles:
1. Loading the base model (Llama-2 or ChatGLM2)
2. Configuring LoRA parameters for efficient fine-tuning
3. Setting up training arguments (batch size, learning rate, etc.)
4. Implementing evaluation during training with structured metrics
5. Saving the fine-tuned model

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/train_lora.py:1-211](), [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/utils.py:9-16]()

## Inference Pipeline

The inference pipeline enables forecasting for current market conditions:

```mermaid
flowchart TD
    A["Input Stock Symbol (e.g., '600519')"] --> B["get_all_prompts_online()"]
    B --> C["Retrieve Current Price Data"]
    B --> D["Collect Recent News"]
    B --> E["Fetch Company Profile & Financials"]
    C & D & E --> F["Assemble Structured Prompt"]
    F --> G["Feed to Fine-tuned LLM"]
    G --> H["Parse Structured Output"]
    
    style B stroke-width:2px
    style F stroke-width:2px
```

Key components of the inference pipeline:
1. `get_curday()` and `n_weeks_before()`: Determine the current time period
2. `stock_news_em()`: Retrieves real-time news from Eastmoney
3. `get_all_prompts_online()`: Assembles the complete prompt with current data
4. Output parsing to extract the structured prediction

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Inference_datapipe.py:1-218]()

## Output Format and Evaluation

### Structured Output

The Chinese Market Forecaster generates structured predictions with several components:

| Section | Description | Example |
|---------|-------------|---------|
| 积极发展 (Positive Developments) | 2-4 positive factors affecting the stock | "1. 公司新产品发布会获得积极反响..." |
| 潜在担忧 (Potential Concerns) | 2-4 risk factors or negative developments | "1. 行业竞争加剧..." |
| 预测和分析 (Prediction and Analysis) | Price movement prediction and supporting analysis | "预测涨跌幅：上涨1-2%<br>总结分析：基于公司财务状况..." |

The system can predict both the direction (上涨/下跌/持平 - up/down/neutral) and magnitude (percentage ranges) of price movements.

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/utils.py:76-109]()

### Evaluation Metrics

The system evaluates predictions using multiple metrics:

```python
# Key evaluation metrics
binary_accuracy = accuracy_score(gts_dict['prediction_binary'], answers_dict['prediction_binary'])
mean_squared_error = mean_squared_error(gts_dict['prediction'], answers_dict['prediction'])
rouge_scores = calc_rouge_score(gts_dict['analysis'], answers_dict['analysis'])
```

Metrics include:
1. Binary accuracy (correct prediction of up/down/neutral)
2. Mean squared error (for prediction magnitude)
3. ROUGE scores (for analysis quality compared to reference answers)

The `GenerationEvalCallback` class in the training script periodically evaluates these metrics during training.

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/utils.py:111-161](), [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/train_lora.py:37-82]()

## Usage Guide

### Required Dependencies

The Chinese Market Forecaster requires the following key dependencies:

```
torch==2.2.1
transformers==4.38.2
peft==0.10.0
accelerate==0.29.3
bitsandbytes==0.43.1
pandas
akshare
```

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/requirement.txt:1-8]()

### Running the Forecaster

To use the Chinese Market Forecaster for a specific stock:

1. Set up the required dependencies
2. Use `get_all_prompts_online()` to generate a forecast prompt:
   ```python
   from Inference_datapipe import get_all_prompts_online
   
   # Generate forecast for Kweichow Moutai (600519)
   info, prompt = get_all_prompts_online(symbol="600519")
   ```
3. Feed the prompt to the fine-tuned model
4. Parse the structured output using `parse_answer()` from utils.py

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Inference_datapipe.py:173-214](), [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/Inference_datapipe.py:216-218]()

## Integration with FinGPT Ecosystem

The Chinese Market Forecaster integrates with the broader FinGPT ecosystem:

```mermaid
flowchart TD
    subgraph "FinGPT Forecaster"
        F1["Base Forecaster"]
        F2["Chinese Market Forecasting"]
    end
    
    subgraph "Data Sources"
        D1["US Market Data"]
        D2["Chinese A-share Data"]
    end
    
    subgraph "Models"
        M1["Llama-2 with LoRA"]
        M2["ChatGLM2 with LoRA"]
    end
    
    D1 --> F1
    D2 --> F2
    M1 --> F1 & F2
    M2 --> F2
    
    F1 & F2 --> A["FinGPT Application Layer"]
```

The Chinese Market Forecaster shares the same architectural patterns as other FinGPT components but is specialized for Chinese markets with:
1. Chinese language prompts and outputs
2. Integration with Chinese financial data sources
3. Support for Chinese LLMs like ChatGLM2
4. Custom data processing for A-share market characteristics

Sources: [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/utils.py:9-16](), [fingpt/FinGPT_Forecaster/FinGPT-Forecaster-Chinese/utils.py:47-54]()

---

# Page: Financial Report Analysis

# Financial Report Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_FinancialReportAnalysis/README.md](fingpt/FinGPT_FinancialReportAnalysis/README.md)
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb](fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py](fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py](fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py](fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py](fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py)
- [fingpt/readme.md](fingpt/readme.md)

</details>



This document provides a technical overview of the Financial Report Analysis system within the FinGPT ecosystem. This component enables detailed analysis of financial reports (specifically 10-K annual reports) using advanced language models to generate comprehensive insights into a company's financial health and performance. For information about general sentiment analysis capabilities, see [FinGPT Sentiment Analysis](#3).

## Overview

The Financial Report Analysis module provides tools for analyzing financial reports using language models. It extracts information from annual reports (10-K) and generates comprehensive analysis in PDF format, offering insights into a company's financial health and performance over the fiscal year.

The system supports both OpenAI's models (like GPT-4) and locally deployed Large Language Models (LLMs) through Ollama. It features a Retrieval Augmented Generation (RAG) system called RAPTOR for enhanced question-answering and summarization capabilities.

```mermaid
graph TD
    subgraph "User Interaction"
        User["User"]
        Reports["Financial Reports"]
        PDFOutput["PDF Analysis Report"]
    end

    subgraph "FinGPT Financial Report Analysis"
        ReportAnalysis["ReportAnalysis Class"]
        RAGSystem["RAPTOR RAG System"]
        EarningsCalls["Earnings Call Processor"]
        ReportProcessing["Report Processing Pipeline"]
    end

    subgraph "External Systems"
        SEC["SEC API"]
        YF["YFinance API"]
        FMP["Financial Modeling Prep API"]
        LLM["Language Models<br/>(OpenAI GPT/Local LLMs)"]
    end

    User --> ReportAnalysis
    Reports --> ReportProcessing
    ReportAnalysis --> RAGSystem
    ReportAnalysis --> ReportProcessing
    RAGSystem --> LLM
    ReportProcessing --> EarningsCalls
    ReportProcessing --> SEC
    ReportProcessing --> YF
    ReportProcessing --> FMP
    ReportAnalysis --> PDFOutput
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/README.md:1-15]()

## Core Components

### ReportAnalysis Class

The `ReportAnalysis` class is the central component of the system. It manages the entire process from data retrieval to report generation.

Key responsibilities:
- Initialize analysis for a specific ticker symbol
- Retrieve stock information and financial reports
- Coordinate the use of RAG for processing reports
- Generate the final analysis report

```mermaid
classDiagram
    class ReportAnalysis {
        +string ticker_symbol
        +object stock
        +dict info
        +string project_dir
        +string cache_dir
        +object extractor
        +string report_address
        +string system_prompt
        +__init__(ticker_symbol)
        +get_target_price()
        +get_stock_performance()
        +get_sec_report_address()
        +extract_report()
        +generate_report()
    }
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:362-410]()

### RAPTOR RAG System

The RAPTOR (Retrieval Augmented Processing and Text Optimization for Reports) system provides advanced RAG capabilities through the `Raptor` class. It enhances the analysis process by:

1. Chunking large financial documents
2. Embedding text chunks
3. Clustering similar information
4. Generating targeted summaries
5. Providing context-aware responses to specific queries

```mermaid
flowchart TD
    subgraph "RAPTOR RAG Pipeline"
        direction LR
        Doc["Financial Document"]
        Split["Text Splitter"]
        Embed["Embedding Generation"]
        Cluster["Clustering Algorithm"]
        Summary["Text Summarization"]
        Query["Query Answering"]
    end
    
    Doc --> Split
    Split --> Embed
    Embed --> Cluster
    Cluster --> Summary
    Doc & Summary --> Query
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-388]()

## Technical Implementation

### Embedding and Clustering Process

The RAPTOR system uses a sophisticated embedding and clustering approach:

1. **Text Splitting**: Large documents are split into manageable chunks using `RecursiveCharacterTextSplitter`
2. **Embedding**: Text chunks are converted to vector embeddings using either OpenAI embeddings or sentence transformers
3. **Global Clustering**: UMAP dimensionality reduction followed by Gaussian Mixture Model clustering
4. **Local Clustering**: Further refinement within global clusters
5. **Hierarchical Summarization**: Summaries generated at multiple levels

```mermaid
flowchart TB
    subgraph "Embedding and Clustering Pipeline"
        InputText["Input Text"]
        TextSplitter["RecursiveCharacterTextSplitter"]
        Embeddings["Vector Embeddings"]
        GlobalDimReduction["UMAP Global Dimensionality Reduction"]
        GlobalClustering["GMM Global Clustering"]
        LocalDimReduction["UMAP Local Dimensionality Reduction"]
        LocalClustering["GMM Local Clustering"]
        HierarchicalSummaries["Hierarchical Summaries"]
    end
    
    InputText --> TextSplitter
    TextSplitter --> Embeddings
    Embeddings --> GlobalDimReduction
    GlobalDimReduction --> GlobalClustering
    GlobalClustering --> LocalDimReduction
    LocalDimReduction --> LocalClustering
    LocalClustering --> HierarchicalSummaries
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:20-180]()

### Data Sources and Retrieval

The system integrates with multiple data sources to obtain comprehensive financial information:

| Data Source | API/Provider | Purpose |
|-------------|-------------|---------|
| SEC Reports | sec-api.io | Retrieve 10-K annual reports |
| Stock Data | YFinance | Historical price data and company info |
| Target Prices | Financial Modeling Prep | Analyst price targets |
| Earnings Calls | discountingcashflows.com | Transcript data |

The `get_earnings_transcript` function retrieves and processes earnings call transcripts:

```mermaid
sequenceDiagram
    participant Client as "ReportAnalysis"
    participant Util as "get_earnings_transcript()"
    participant API as "discountingcashflows.com API"
    
    Client->>Util: Call with quarter, ticker, year
    Util->>API: HTTP GET request
    API-->>Util: JSON response
    Util->>Util: correct_date()
    Util-->>Client: Processed transcript
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py:40-58]() [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:210-233]()

## Workflow and Output

### Report Generation Process

The overall workflow for generating a financial report analysis:

```mermaid
flowchart LR
    Init["Initialize ReportAnalysis with ticker"]
    GetData["Retrieve Financial Data"]
    GetReport["Extract 10-K Report"]
    ProcessReport["Process with RAPTOR"]
    AnalyzeData["Analyze Financial Metrics"]
    GeneratePDF["Generate PDF Report"]
    
    Init --> GetData
    GetData --> GetReport
    GetReport --> ProcessReport
    ProcessReport --> AnalyzeData
    AnalyzeData --> GeneratePDF
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/README.md:27-48]() [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:362-410]()

### Model Integration

The system supports both OpenAI models and locally deployed models via Ollama:

```mermaid
flowchart TD
    subgraph "Model Selection"
        Config["User Configuration"]
        OpenAICheck{"Use OpenAI?"}
        OpenAIClient["OpenAI Client"]
        OllamaClient["Ollama Client"]
    end
    
    Config --> OpenAICheck
    OpenAICheck -->|Yes| OpenAIClient
    OpenAICheck -->|No| OllamaClient
    
    OpenAIClient --> RAG["RAPTOR RAG System"]
    OllamaClient --> RAG
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:282-296]()

## System Requirements and Setup

To use the Financial Report Analysis system, you need:

- Python 3.11 or later
- Jupyter Notebook
- SEC API key (obtained from sec-api.io)
- (Optional) Financial Modeling Prep API key
- (Optional) Ollama for local LLM deployment

For local LLM usage, Ollama must be installed and running with desired models loaded. The system can also use OpenAI's API with a valid API key.

Key Python dependencies include:
- reportlab (for PDF generation)
- yfinance (for stock data)
- sec_api (for SEC filings)
- langchain and related components (for RAG implementation)
- sentence-transformers (for embeddings)

Sources: [fingpt/FinGPT_FinancialReportAnalysis/README.md:16-25]() [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:1-198]()

## Integration with FinGPT Ecosystem

The Financial Report Analysis system operates within the FinGPT five-layer architecture:

```mermaid
flowchart TD
    subgraph "FinGPT Layers"
        DSLayer["Data Source Layer"]
        DELayer["Data Engineering Layer"]
        LLMLayer["LLMs Layer"]
        TaskLayer["Task Layer"]
        AppLayer["Application Layer"]
    end
    
    subgraph "Financial Report Analysis"
        DataSources["SEC, YFinance, FMP"]
        TextProcessing["Report Processing"]
        RAGSystem["RAPTOR RAG"]
        ReportAnalysis["Report Analysis Tasks"]
        PDFOutput["PDF Report Generation"]
    end
    
    DSLayer <--> DataSources
    DELayer <--> TextProcessing
    LLMLayer <--> RAGSystem
    TaskLayer <--> ReportAnalysis
    AppLayer <--> PDFOutput
```

Sources: [fingpt/readme.md:1-14]() [fingpt/FinGPT_FinancialReportAnalysis/README.md:1-14]()

## Usage Example

To use the system, users need to:

1. Set up their API keys (SEC API, OpenAI, etc.)
2. Initialize the `ReportAnalysis` class with a ticker symbol
3. Run the analysis process
4. Generate and view the resulting PDF report

The typical initialization code looks like:

```python
ticker_symbol = "TSLA"
report_analysis = ReportAnalysis(ticker_symbol)
# Configure APIs and models
report_analysis.generate_report()
```

The system is designed to be flexible, allowing users to customize their analysis by choosing different LLMs and focusing on specific aspects of financial reports.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:252-297]() [fingpt/FinGPT_FinancialReportAnalysis/README.md:37-48]()

---

# Page: RAPTOR RAG System

# RAPTOR RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_FinancialReportAnalysis/README.md](fingpt/FinGPT_FinancialReportAnalysis/README.md)
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb](fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py](fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py](fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py](fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py](fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md](fingpt/FinGPT_RAG/multisource_retrieval/README.md)
- [fingpt/FinGPT_RAG/multisource_retrieval/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv](fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv)
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py](fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py)
- [fingpt/FinGPT_RAG/requirements.txt](fingpt/FinGPT_RAG/requirements.txt)
- [fingpt/readme.md](fingpt/readme.md)

</details>



## Purpose and Scope

This document describes the RAPTOR (Recursive Adaptive Processing and Topical Organizational Retrieval) system, a specialized Retrieval Augmented Generation (RAG) implementation designed for financial report analysis within the FinGPT ecosystem. RAPTOR enhances the capabilities of large language models by providing advanced context retrieval, hierarchical clustering, and multi-level summarization specifically tailored for financial document processing. For information about other RAG implementations in FinGPT, see [FinGPT RAG](#6).

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py](), [fingpt/FinGPT_FinancialReportAnalysis/README.md]()

## System Overview

RAPTOR extends traditional RAG approaches by implementing recursive clustering and summarization techniques. Unlike standard RAG systems that rely on simple similarity search, RAPTOR creates hierarchical representations of document content, enabling more nuanced understanding of complex financial reports.

### RAPTOR Architecture

```mermaid
flowchart TB
    subgraph "Input Processing"
        fin_docs["Financial Documents"] --> text_splitter["Text Splitter"]
        text_splitter --> chunks["Document Chunks"]
    end

    subgraph "RAPTOR Core System"
        chunks --> embedding["Embedding Generation"]
        embedding --> global_cluster["Global Clustering"]
        global_cluster --> local_cluster["Local Clustering"]
        local_cluster --> summarization["Multi-level Summarization"]
        summarization --> knowledge_base["Enhanced Knowledge Base"]
    end

    subgraph "Query Processing"
        query["User Query"] --> query_embed["Query Embedding"]
        query_embed --> retrieval["Context Retrieval"]
        knowledge_base --> retrieval
        retrieval --> llm_prompt["LLM Prompt Construction"]
        llm_prompt --> response["Generated Response"]
    end

    classDef default font-size:14px;
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-181](), [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:220-225]()

## Core Components

### Raptor Class

The `Raptor` class forms the foundation of the RAPTOR system, encapsulating the embedding, clustering, and summarization functionality.

```mermaid
classDiagram
    class Raptor {
        +model: LLM
        +embd: EmbeddingModel
        +global_cluster_embeddings()
        +local_cluster_embeddings()
        +get_optimal_clusters()
        +GMM_cluster()
        +perform_clustering()
        +embed()
        +embed_cluster_texts()
        +fmt_txt()
        +embed_cluster_summarize_texts()
        +recursive_embed_cluster_summarize()
        +text_spliter()
    }
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-389]()

### Embedding System

RAPTOR supports multiple embedding approaches:

1. OpenAI embeddings for high-quality but API-dependent vector generation
2. Local Sentence Transformer embeddings (like "all-MiniLM-L6-v2") for self-contained deployments

The embedding system converts text chunks into vector representations that capture semantic meaning, enabling effective clustering and retrieval.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:279-281](), [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:186-201]()

### Hierarchical Clustering Engine

A key differentiator of RAPTOR is its hierarchical clustering approach that combines global and local perspectives:

```mermaid
flowchart TD
    subgraph "Hierarchical Clustering Process"
        direction TB
        embeddings["Text Embeddings"] --> dim_reduction["Dimensionality Reduction (UMAP)"]
        dim_reduction --> reduced_emb["Reduced Embeddings"]
        reduced_emb --> gmm["Gaussian Mixture Model"]
        gmm --> global_clusters["Global Clusters"]
        
        global_clusters --> |"For each cluster"| local_dim_red["Local Dimensionality Reduction"]
        local_dim_red --> local_gmm["Local GMM Clustering"]
        local_gmm --> local_clusters["Local Clusters"]
    end
```

The clustering process involves:

1. **Global Clustering**:
   - Dimensionality reduction using UMAP
   - Clustering using Gaussian Mixture Models (GMM)
   - Automatic determination of optimal cluster count using Bayesian Information Criterion (BIC)

2. **Local Clustering**:
   - Further dimensionality reduction within each global cluster
   - Secondary GMM clustering to identify subclusters
   - Assignment of documents to potentially multiple clusters

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:20-180]()

### Multi-level Summarization

RAPTOR implements a recursive summarization strategy:

1. First-level summarization of document clusters
2. Second-level summarization of first-level summaries
3. Continuation up to a configurable depth (default: 3 levels)

This creates a hierarchical representation of the document content, capturing both granular details and high-level concepts.

```mermaid
flowchart TD
    subgraph "Recursive Summarization"
        direction TB
        orig_texts["Original Text Chunks"] --> level1["Level 1 Clustering"]
        level1 --> sum1["Level 1 Summaries"]
        sum1 --> level2["Level 2 Clustering"]
        level2 --> sum2["Level 2 Summaries"]
        sum2 --> level3["Level 3 Clustering"]
        level3 --> sum3["Level 3 Summaries"]
        
        kb["Knowledge Base"] --> |"Contains"| orig_texts
        kb --> |"Contains"| sum1
        kb --> |"Contains"| sum2
        kb --> |"Contains"| sum3
    end
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:242-348]()

## Implementation Details

### Text Processing Pipeline

RAPTOR's text processing follows these steps:

1. **Document Chunking**: The `text_spliter` method divides large documents into manageable chunks using a RecursiveCharacterTextSplitter with tiktoken encoding.

2. **Embedding Generation**: The `embed` method converts text chunks into vector representations using the configured embedding model.

3. **Clustering**: The `perform_clustering` method performs global and local clustering using dimensionality reduction and GMM.

4. **Summarization**: The `recursive_embed_cluster_summarize` method generates summaries at multiple levels.

5. **Knowledge Base Construction**: All text chunks and summaries are combined to create a comprehensive knowledge base for retrieval.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:352-388]()

### Clustering Algorithm Details

The clustering process uses several advanced techniques:

| Step | Method | Purpose |
|------|--------|---------|
| Dimensionality Reduction | UMAP | Reduces high-dimensional embeddings to a manageable space (default: 10 dimensions) |
| Optimal Cluster Count | BIC with GMM | Automatically determines the optimal number of clusters for each level |
| Cluster Assignment | Probability Threshold | Assigns documents to clusters based on probability threshold (default: 0.1) |
| Local Refinement | Local UMAP + GMM | Further refines clusters at a local level for more granular grouping |

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:67-108]()

### Key Methods in Raptor Class

```python
# Global clustering using UMAP
def global_cluster_embeddings(self, embeddings, dim, n_neighbors=None, metric="cosine")

# Local clustering within a global cluster
def local_cluster_embeddings(self, embeddings, dim, num_neighbors=10, metric="cosine")

# Find optimal cluster count using BIC
def get_optimal_clusters(self, embeddings, max_clusters=50, random_state=224)

# Perform GMM clustering with probability threshold
def GMM_cluster(self, embeddings, threshold, random_state=0)

# Combine global and local clustering
def perform_clustering(self, embeddings, dim, threshold)

# Recursively process documents with embeddings, clustering, and summarization
def recursive_embed_cluster_summarize(self, texts, level=1, n_levels=3)
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:20-350]()

## Integration with Financial Report Analysis

RAPTOR is integrated into the Financial Report Analysis system to process 10-K reports and other financial documents. The integration workflow is as follows:

```mermaid
flowchart LR
    subgraph "Report Analysis Pipeline"
        direction LR
        sec_api["SEC API"] --> report["10-K Report"]
        report --> rag_helper["RAPTOR RAG Helper"]
        rag_helper --> llm["LLM (GPT-4/Local LLM)"]
        llm --> analysis["Financial Analysis"]
        analysis --> pdf["PDF Report Generation"]
    end
```

The `ReportAnalysis` class in the Financial Report Analysis system leverages RAPTOR through the following steps:

1. Obtain financial reports through SEC API
2. Process reports using RAPTOR's text splitting and recursive summarization
3. Use the enhanced context for LLM queries about financial performance
4. Generate comprehensive analysis reports based on the augmented information

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:360-407]()

## Usage Example

The following code snippet demonstrates how RAPTOR is initialized and used in the FinGPT Financial Report Analysis system:

```python
# Initialize embeddings (local or OpenAI)
embd = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
# Alternative: embd = OpenAIEmbeddings()

# Initialize LLM (OpenAI or local)
model = ChatOpenAI(temperature=0, model="gpt-4-turbo-preview")
# Alternative: model = ollama model

# Create RAPTOR instance
rag_helper = Raptor(model, embd)

# Process financial report text
processed_text = rag_helper.text_spliter(report_text, chunk_size_tok=2000, level=1, n_levels=3)

# Use processed text for enhanced LLM queries
response = model.generate_prompt(context=processed_text, query="Analyze the company's financial health")
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:279-284](), [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:352-388]()

## Comparison with Traditional RAG

RAPTOR enhances traditional RAG in several key ways:

| Feature | Traditional RAG | RAPTOR RAG |
|---------|----------------|------------|
| Text Processing | Simple chunking | Recursive, hierarchical processing |
| Clustering | None or basic | Multi-level hierarchical (global + local) |
| Summarization | None or single-level | Recursive, multi-level |
| Context Selection | Similarity-based only | Cluster-aware + similarity-based |
| Document Understanding | Flat representation | Hierarchical representation |
| Knowledge Integration | Direct chunks only | Original chunks + multiple summary levels |

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-389](), [fingpt/FinGPT_FinancialReportAnalysis/README.md:5-14]()

## System Requirements and Dependencies

RAPTOR relies on several key libraries:

1. **Core Dependencies**:
   - langchain and langchain_community for LLM interaction
   - numpy and pandas for data processing
   - umap-learn for dimensionality reduction
   - scikit-learn for Gaussian Mixture Models
   - sentence-transformers or OpenAI for embeddings

2. **Optional Dependencies**:
   - tiktoken for token counting
   - chromadb for vector storage (when used for persistent storage)

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:1-199](), [fingpt/FinGPT_RAG/requirements.txt]()

## Summary

The RAPTOR RAG system represents a significant advancement in financial document processing by extending traditional RAG approaches with hierarchical clustering and multi-level summarization. By creating a more structured representation of document content, RAPTOR enables more effective retrieval and deeper contextual understanding for financial analysis tasks.

---

# Page: Report Processing Pipeline

# Report Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_FinancialReportAnalysis/README.md](fingpt/FinGPT_FinancialReportAnalysis/README.md)
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb](fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py](fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py](fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py](fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py](fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py)
- [fingpt/readme.md](fingpt/readme.md)

</details>



The Report Processing Pipeline is a core component of the FinGPT Financial Report Analysis system. It provides a structured workflow for processing financial reports (primarily 10-K annual reports), analyzing their content using Large Language Models (LLMs), and generating comprehensive analytical reports in PDF format. This document details the architecture, components, and data flow of the pipeline.

For information about the RAPTOR RAG system that powers part of this pipeline, see [RAPTOR RAG System](#5.1).

Sources: [fingpt/FinGPT_FinancialReportAnalysis/README.md:1-52]()

## System Overview

The Report Processing Pipeline transforms raw financial reports into structured analytical documents through a series of processing stages. It combines data retrieval, text processing, embedding, clustering, and language model-based analysis to extract meaningful insights from complex financial documents.

The pipeline is designed to:
1. Retrieve financial reports from regulatory sources
2. Process and segment the text into manageable chunks
3. Employ clustering techniques to identify thematically related content
4. Use Retrieval Augmented Generation (RAG) to enhance context for analysis
5. Generate comprehensive analysis reports based on the processed data

## Architecture and Data Flow

The following diagram illustrates the architecture and data flow of the Report Processing Pipeline:

```mermaid
flowchart TD
    subgraph "Input Data"
        tickerSymbol["Ticker Symbol"]
        secAPI["SEC API"]
    end

    subgraph "Report Processing Pipeline"
        ReportAnalysis["ReportAnalysis Class"]
        ReportRetrieval["Report Retrieval"]
        TextProcessing["Text Processing"]
        RAGSystem["RAPTOR RAG System"]
        ModelAnalysis["LLM Analysis"]
        PDFGeneration["PDF Generation"]
    end

    subgraph "Models"
        OpenAIModels["OpenAI Models (GPT-4)"]
        LocalModels["Local LLMs (Ollama)"]
    end

    subgraph "Output"
        AnalysisReport["Analysis Report (PDF)"]
    end

    tickerSymbol --> ReportAnalysis
    secAPI --> ReportRetrieval
    ReportAnalysis --> ReportRetrieval
    ReportRetrieval --> TextProcessing
    TextProcessing --> RAGSystem
    RAGSystem --> ModelAnalysis
    OpenAIModels --> ModelAnalysis
    LocalModels --> ModelAnalysis
    ModelAnalysis --> PDFGeneration
    PDFGeneration --> AnalysisReport
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:360-410](), [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-23]()

## Key Components

### ReportAnalysis Class

The `ReportAnalysis` class serves as the main controller for the pipeline. It orchestrates the entire workflow from fetching financial data to generating the final report. It's initialized with a company ticker symbol and manages:
- Stock information retrieval
- Report address acquisition
- API connections and authentication
- Project directory management
- Prompting system for the language model

```mermaid
classDiagram
    class ReportAnalysis {
        +ticker_symbol: str
        +stock: yf.Ticker
        +info: dict
        +project_dir: str
        +cache_dir: str
        +extractor: ExtractorApi
        +report_address: str
        +system_prompt: str
        +get_sec_report_address()
        +get_target_price()
        +get_stock_performance()
        +process_financial_report()
        +generate_analysis_report()
    }
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:360-386]()

### Report Retrieval

The pipeline begins with retrieving the 10-K annual report from the Securities and Exchange Commission (SEC). This is handled through:

1. The `ExtractorApi` from the `sec_api` package
2. The `get_sec_report_address()` method which locates the appropriate report URL
3. A caching mechanism to avoid redundant downloads for the same company

Reports are retrieved in text format, which allows for easier processing and analysis by the natural language processing components.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:372]()

### Text Processing with RAPTOR

The RAPTOR (Retrieval Augmented Processing and Topical Organization for Reports) system is responsible for processing the raw text of financial reports. It employs several advanced techniques:

```mermaid
flowchart LR
    subgraph "RAPTOR Processing Flow"
        direction TB
        RawText["Raw Text"]
        TextSplitting["text_spliter()"]
        Embedding["embed()"]
        Clustering["perform_clustering()"]
        Summarization["embed_cluster_summarize_texts()"]
        RecursiveProcessing["recursive_embed_cluster_summarize()"]
        ProcessedText["Processed Text with Summaries"]
    end

    RawText --> TextSplitting
    TextSplitting --> Embedding
    Embedding --> Clustering
    Clustering --> Summarization
    Summarization --> RecursiveProcessing
    RecursiveProcessing --> ProcessedText
```

The key operations in this process include:

1. **Text Splitting**: Breaking down large reports into manageable chunks using `RecursiveCharacterTextSplitter` from LangChain
2. **Embedding Generation**: Converting text chunks into numerical vectors using sentence transformers
3. **Dimensionality Reduction**: Using UMAP to reduce the dimensions of embeddings for better clustering
4. **Clustering**: Employing Gaussian Mixture Models to identify semantically related text chunks
5. **Summarization**: Generating summaries for each cluster of related text
6. **Recursive Processing**: Applying the embedding-clustering-summarization process recursively at multiple levels of granularity

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-388](), [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:283-284]()

### Analysis Generation

After text processing, the pipeline uses large language models (LLMs) to perform the actual analysis. It supports:

1. OpenAI GPT models (primarily GPT-4)
2. Local models via Ollama (such as Qwen:1.8b)

The LLM is provided with:
- Processed and summarized text from the report
- Additional financial metrics like stock performance, PE ratio, EPS
- A carefully crafted system prompt that instructs the model to act as an expert financial analyst

The model generates structured analysis based on this information, following financial analysis best practices.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:268-296]()

### PDF Report Generation

The final step in the pipeline is generating a professionally formatted PDF report. This includes:
- Formatting the LLM's analysis into sections and subsections
- Adding visual elements like stock price charts and performance comparisons
- Including metadata about the company
- Applying consistent formatting using the ReportLab library

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:12]()

## Implementation Details

### Embedding and Clustering Algorithm

The text processing employs a sophisticated embedding and clustering approach implemented in the `Raptor` class. This class integrates several machine learning techniques:

```mermaid
flowchart TD
    subgraph "Embedding and Clustering Pipeline"
        direction LR
        TextChunks["Text Chunks"]
        Embeddings["Embeddings"]
        GlobalDimReduction["global_cluster_embeddings()"]
        GMM["GMM_cluster()"]
        GlobalClusters["Global Clusters"]
        LocalDimReduction["local_cluster_embeddings()"]
        LocalClusters["Local Clusters"]
        AllLocalClusters["All Local Clusters"]
    end

    TextChunks --> Embeddings
    Embeddings --> GlobalDimReduction
    GlobalDimReduction --> GMM
    GMM --> GlobalClusters
    GlobalClusters --> LocalDimReduction
    LocalDimReduction --> LocalClusters
    LocalClusters --> AllLocalClusters
```

The algorithm works in two levels:
1. **Global Clustering**:
   - Reduces dimensions of all embeddings using UMAP
   - Determines optimal cluster count using Bayesian Information Criterion
   - Assigns each text chunk to one or more global clusters based on probability thresholds

2. **Local Clustering**:
   - For each global cluster, performs further dimensionality reduction
   - Applies GMM clustering within each global cluster
   - Creates fine-grained associations between related text segments

This hierarchical approach allows the system to identify both broad themes and detailed relationships within the financial report.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:20-180]()

### Recursive Summarization

The pipeline employs a recursive summarization technique that builds an increasingly abstract representation of the report:

```mermaid
flowchart TD
    subgraph "Recursive Summarization"
        direction TB
        L1["Level 1: Text Chunks"]
        L1S["Level 1: Cluster Summaries"]
        L2["Level 2: Summaries as Input"]
        L2S["Level 2: Higher-Level Summaries"]
        L3["Level 3: Further Abstraction"]
        L3S["Level 3: Document-Level Summaries"]
        AllTexts["All Processed Texts"]
    end

    L1 --> L1S
    L1S --> L2
    L2 --> L2S
    L2S --> L3
    L3 --> L3S
    L1 --> AllTexts
    L1S --> AllTexts
    L2S --> AllTexts
    L3S --> AllTexts
```

The `recursive_embed_cluster_summarize` method processes the text through multiple levels:
1. At each level, it embeds, clusters, and summarizes the input texts
2. The summaries from one level become the input for the next level
3. The process continues until a maximum level is reached or only one cluster remains
4. All texts from all levels are collected to provide a comprehensive context for the final analysis

This multi-level approach ensures that both detailed information and high-level insights are captured for the analysis.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:314-350](), [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:352-388]()

### Additional Financial Data Integration

Beyond the textual analysis of reports, the pipeline integrates additional financial data to enrich the analysis:

| Data Type | Source | Purpose |
|-----------|--------|---------|
| Stock Price History | Yahoo Finance | Track historical performance |
| Target Price | Financial Modeling Prep API | Compare current price to targets |
| Comparative Performance | S&P 500 data | Benchmark against market |
| Earnings Call Transcripts | External API | Supplement report with management insights |
| PE Ratio, EPS | Calculated metrics | Provide valuation context |

This additional data provides important context for the language model to generate a more comprehensive and insightful analysis.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:392-409](), [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py:40-58]()

## Earnings Call Integration

The pipeline can also incorporate earnings call transcripts to supplement the report analysis. This functionality is implemented in the `earning_calls.py` utility:

```mermaid
flowchart LR
    subgraph "Earnings Call Processing"
        QuarterInput["Quarter (e.g., Q4)"]
        TickerInput["Ticker Symbol"]
        YearInput["Year"]
        APICall["get_earnings_transcript()"]
        DateCorrection["correct_date()"]
        SpeakerExtraction["extract_speakers()"]
        TranscriptOutput["Processed Transcript"]
    end

    QuarterInput --> APICall
    TickerInput --> APICall
    YearInput --> APICall
    APICall --> DateCorrection
    APICall --> SpeakerExtraction
    DateCorrection --> TranscriptOutput
    SpeakerExtraction --> TranscriptOutput
```

The earnings call processing includes:
1. Retrieving the transcript from an external API
2. Correcting any date inconsistencies
3. Extracting a list of speakers (executives, analysts)
4. Formatting the transcript for integration with the report analysis

This additional context from earnings calls helps the system understand management's perspective and forward-looking statements that complement the retrospective nature of annual reports.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py:1-69](), [fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py:1-2]()

## Configuration and Customization

The Report Processing Pipeline offers several configuration options:

1. **Model Selection**: Toggle between OpenAI's GPT-4 and local models via Ollama
2. **Embedding Options**: Choose between OpenAI embeddings or open-source alternatives (SentenceTransformer)
3. **Clustering Parameters**: Adjust dimensions, thresholds, and neighbor counts
4. **Recursion Depth**: Control the levels of recursive summarization
5. **API Keys**: Configure access to SEC API, Financial Modeling Prep, and OpenAI

These configuration options allow users to adapt the pipeline to their specific needs, balancing performance, cost, and level of detail in the analysis.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:268-296](), [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:112-130]()

## Conclusion

The Report Processing Pipeline exemplifies the power of combining traditional financial analysis with advanced NLP techniques and large language models. By processing unstructured financial reports through sophisticated embedding, clustering, and summarization steps, it enables the extraction of meaningful insights that would be time-consuming for human analysts to derive manually. The final output is a comprehensive, well-structured analysis that can inform investment decisions and financial strategy.

---

# Page: FinGPT RAG

# FinGPT RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_FinancialReportAnalysis/README.md](fingpt/FinGPT_FinancialReportAnalysis/README.md)
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb](fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py](fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py](fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py](fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py](fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md](fingpt/FinGPT_RAG/multisource_retrieval/README.md)
- [fingpt/FinGPT_RAG/multisource_retrieval/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv](fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv)
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py](fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py)
- [fingpt/FinGPT_RAG/requirements.txt](fingpt/FinGPT_RAG/requirements.txt)
- [fingpt/readme.md](fingpt/readme.md)

</details>



FinGPT RAG is a Retrieval Augmented Generation system designed to enhance financial language models by providing external knowledge context from diverse financial sources. This system serves as a critical component bridging the LLMs Layer and Task Layer within the FinGPT ecosystem, enabling more accurate and contextually-rich financial analysis.

For information about financial report analysis using RAG, see [FinGPT Financial Report Analysis](#5).

## Overview

FinGPT RAG improves the capabilities of language models by retrieving relevant financial information from multiple sources and using this information to augment model responses. The system addresses a fundamental limitation of traditional language models: their inability to access recent or specialized financial information not included in their training data.

```mermaid
flowchart TD
    subgraph "FinGPT RAG System"
        direction LR
        
        subgraph "Retrieval Components"
            MR["Multisource Retrieval"]
            NC["News Context Enhancement"]
        end
        
        subgraph "Processing Components"
            Raptor["RAPTOR System"]
            Clustering["Embedding Clustering"]
            Summarization["Hierarchical Summarization"]
        end
        
        subgraph "Integration Components"
            LangchainInt["Langchain Integration"]
            EmbeddingInt["Embedding Models"]
            LLMInt["LLM Interface"]
        end
        
        MR --> Raptor
        NC --> Raptor
        Raptor --> Clustering
        Clustering --> Summarization
        Raptor --> LangchainInt
        EmbeddingInt --> Raptor
        LangchainInt --> LLMInt
    end
    
    FIN["Financial Data"] --> MR
    NEWS["News Sources"] --> NC
    LLMInt --> OUTPUT["Enhanced LLM Responses"]
    
```

Sources: 
- [fingpt/readme.md:7-7]()
- [fingpt/FinGPT_FinancialReportAnalysis/README.md:11-11]()
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:1-47]()

## Architecture and Components

FinGPT RAG consists of two primary components:

1. **RAPTOR System** - A sophisticated RAG implementation that handles embedding, clustering, and hierarchical summarization of financial text
2. **Multisource Retrieval** - A component for collecting financial information from various news sources and financial reports

### RAPTOR System

RAPTOR (Retrieval Augmented Processing and Text Organization for Reporting) is the core RAG implementation used in FinGPT. It processes financial text through clustering and summarization techniques to provide relevant context to language models.

```mermaid
flowchart TD
    subgraph "RAPTOR System"
        direction TB
        
        Input["Input Text"] --> TextSplitter["text_spliter()"]
        TextSplitter --> EmbedCluster["embed_cluster_texts()"]
        
        subgraph "Clustering Pipeline"
            EmbedCluster --> GlobalClustering["global_cluster_embeddings()"]
            GlobalClustering --> GMMCluster["GMM_cluster()"]
            GMMCluster --> LocalClustering["local_cluster_embeddings()"]
        end
        
        subgraph "Summarization Pipeline"
            EmbedCluster --> EmbedSummarize["embed_cluster_summarize_texts()"]
            EmbedSummarize --> RecursiveSummarize["recursive_embed_cluster_summarize()"]
        end
        
        RecursiveSummarize --> EnhancedText["Enhanced Context"]
        EnhancedText --> LLMPrompt["LLM Prompt Augmentation"]
    end
```

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-389]()
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:283-286]()

The RAPTOR system works by:

1. **Text Splitting**: Dividing long financial texts into manageable chunks
2. **Embedding Generation**: Converting text chunks to vector embeddings
3. **Clustering**: Grouping related information using dimensionality reduction and Gaussian Mixture Models
4. **Hierarchical Summarization**: Creating multi-level summaries of clustered content
5. **Context Integration**: Combining original text with summaries to enhance LLM prompts

#### Key Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `text_spliter()` | Splits text and processes through recursive embedding, clustering, and summarization | [utils/rag.py:352-388]() |
| `recursive_embed_cluster_summarize()` | Performs hierarchical processing of text at multiple levels | [utils/rag.py:314-350]() |
| `embed_cluster_summarize_texts()` | Embeds, clusters, and summarizes text collections | [utils/rag.py:242-311]() |
| `perform_clustering()` | Orchestrates the overall clustering process | [utils/rag.py:111-180]() |
| `global_cluster_embeddings()` | Performs global dimensionality reduction | [utils/rag.py:20-44]() |
| `local_cluster_embeddings()` | Performs local dimensionality reduction within clusters | [utils/rag.py:47-64]() |

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-389]()

### Multisource Retrieval

The Multisource Retrieval component is responsible for gathering financial information from various sources, including news websites, financial reports, and social media. This component enhances the context available to language models by providing recent and relevant financial information.

```mermaid
flowchart TD
    subgraph "Multisource Retrieval System"
        direction TB
        
        Query["Financial Query/Topic"] --> GoogleScraper["scrape_google()"]
        Query --> NewsSources["News Source Selection"]
        
        NewsSources --> YahooScraper["scrape_yahoo_finance_article_page()"]
        NewsSources --> CNBCScraper["scrape_cnbc_article_page()"]
        NewsSources --> ReutersScraper["scrape_reuters()"]
        NewsSources --> BloombergScraper["scrape_bloomberg_article_page()"]
        NewsSources --> SeekingAlphaScraper["scrape_seeking_alpha_article_page()"]
        NewsSources --> MarketScreenerScraper["scrape_market_screener_article_page()"]
        
        YahooScraper --> ContextExtraction["similarity_score()"]
        CNBCScraper --> ContextExtraction
        ReutersScraper --> ContextExtraction
        BloombergScraper --> ContextExtraction
        SeekingAlphaScraper --> ContextExtraction
        MarketScreenerScraper --> ContextExtraction
        
        ContextExtraction --> ContextEnhancement["Contextualized Financial Information"]
    end
```

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-571]()
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:21-35]()

The Multisource Retrieval system works by:

1. **Source Selection**: Determining which financial news sources to query
2. **Web Scraping**: Extracting financial information from various websites
3. **Relevance Assessment**: Using similarity scoring to identify relevant information
4. **Context Enhancement**: Adding retrieved information to financial statements

#### Supported News Sources

| News Source | Scraper Function | Implementation |
|-------------|------------------|----------------|
| Yahoo Finance | `scrape_yahoo_finance_article_page()` | [news_scraper.py:110-111]() |
| CNBC | `scrape_cnbc_article_page()` | [news_scraper.py:122-123]() |
| Reuters | `scrape_reuters()` | [news_scraper.py:183-234]() |
| Bloomberg | `scrape_bloomberg_article_page()` | [news_scraper.py:149-181]() |
| Seeking Alpha | `scrape_seeking_alpha_article_page()` | [news_scraper.py:395-427]() |
| Market Screener | `scrape_market_screener_article_page()` | [news_scraper.py:100-102]() |

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:64-427]()

## Integration with FinGPT Ecosystem

FinGPT RAG serves as a bridge between the data sources and language models in the FinGPT framework, enhancing various financial analysis tasks.

```mermaid
flowchart TB
    subgraph "FinGPT Ecosystem Integration"
        direction TB
        
        subgraph "Data Source Layer"
            FinNews["Financial News"]
            FinReports["Financial Reports"]
            EarningsCalls["Earnings Calls"]
            MarketData["Market Data"]
        end
        
        subgraph "FinGPT RAG Layer"
            MSR["Multisource Retrieval"]
            RAPTOR["RAPTOR System"]
            
            MSR --> RAPTOR
        end
        
        subgraph "LLMs Layer"
            LLama["LLama Models"]
            FinGPT["FinGPT Models"]
        end
        
        subgraph "Task Layer"
            SentAnalysis["Sentiment Analysis"]
            ReportAnalysis["Report Analysis"]
            Forecasting["Forecasting"]
            QA["Question Answering"]
        end
        
        FinNews --> MSR
        FinReports --> MSR
        EarningsCalls --> MSR
        
        RAPTOR --> LLama
        RAPTOR --> FinGPT
        
        LLama --> SentAnalysis
        LLama --> ReportAnalysis
        FinGPT --> Forecasting
        FinGPT --> QA
    end
```

Sources:
- [fingpt/readme.md:1-17]()
- [fingpt/FinGPT_FinancialReportAnalysis/README.md:1-53]()
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:1-47]()

## Implementation Details

### Embedding and Clustering

The RAPTOR system uses multiple embedding and clustering techniques to process financial text effectively:

1. **Dimensionality Reduction**: UMAP (Uniform Manifold Approximation and Projection) is used for both global and local dimensionality reduction of embeddings.

2. **Cluster Optimization**: Gaussian Mixture Models with Bayesian Information Criterion are used to determine the optimal number of clusters.

3. **Hierarchical Processing**: Text is processed at multiple levels, with each level building on the summaries from previous levels.

```python
def perform_clustering(
    self,
    embeddings: np.ndarray,
    dim: int,
    threshold: float,
) -> List[np.ndarray]:
    # Global dimensionality reduction
    reduced_embeddings_global = self.global_cluster_embeddings(embeddings, dim)
    # Global clustering
    global_clusters, n_global_clusters = self.GMM_cluster(
        reduced_embeddings_global, threshold
    )
    
    # Local clustering within each global cluster...
```

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:111-180]()

### Langchain Integration

FinGPT RAG integrates with the Langchain framework to connect with language models and create prompt templates:

```python
template = """Here is a sub-set of LangChain Expression Langauge doc. 
        
LangChain Expression Langauge provides a way to compose chain in LangChain.
        
Give a detailed summary of the documentation provided.
        
Documentation:
{context}
"""
prompt = ChatPromptTemplate.from_template(template)
chain = prompt | self.model | StrOutputParser()
```

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:283-293]()
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:221-230]()

### Similarity Assessment for Relevance

The Multisource Retrieval component uses a similarity scoring function to determine if retrieved content is relevant to the original query:

```python
def similarity_score(a, b):
    words_a = a.split()
    words_b = b.split()
    matching_words = 0

    for word_a in words_a:
        for word_b in words_b:
            if word_a in word_b or word_b in word_a:
                matching_words += 1
                break

    similarity = matching_words / min(len(words_a), len(words_b))
    return similarity
```

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-62]()

## Use Cases and Applications

### Financial Report Analysis

FinGPT RAG is used in the Financial Report Analysis project to provide enhanced context for analyzing financial reports like annual reports (10-K). The RAPTOR system processes these reports to enable more accurate and insightful analysis.

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/README.md:5-11]()
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:283-286]()

### Sentiment Analysis Enhancement

FinGPT RAG improves sentiment analysis of financial statements by providing additional context. Experiments show that RAG-enhanced sentiment classification achieves higher accuracy (81.3%) compared to non-RAG approaches (78.8%).

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:37-40]()

### News Context Enhancement

The Multisource Retrieval component enriches financial statements with relevant context from financial news sources, providing a more comprehensive view for analysis.

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:29-35]()

## Performance and Benchmarks

Experiments comparing RAG-enhanced sentiment classification with non-RAG approaches show an improvement in accuracy:

| Approach | Accuracy |
|----------|----------|
| Non-RAG | 78.77% |
| RAG-enhanced | 81.31% |

This demonstrates the value of providing additional context through the RAG system for financial analysis tasks.

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:37-40]()

## Conclusion

FinGPT RAG is a key component of the FinGPT ecosystem that enhances language models with external financial knowledge. By integrating sophisticated retrieval, clustering, and summarization techniques, it enables more accurate and contextually rich financial analysis across various tasks. The system's modular design allows it to be used with different language models and applied to different financial analysis scenarios.

---

# Page: Multisource Retrieval

# Multisource Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_RAG/multisource_retrieval/README.md](fingpt/FinGPT_RAG/multisource_retrieval/README.md)
- [fingpt/FinGPT_RAG/multisource_retrieval/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv](fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv)
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py](fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py)
- [fingpt/FinGPT_RAG/requirements.txt](fingpt/FinGPT_RAG/requirements.txt)

</details>



## Purpose and Scope

This document details the Multisource Retrieval system within FinGPT's Retrieval Augmented Generation (RAG) framework. The system retrieves financial information from multiple news and financial sources to enhance financial statements with relevant context, improving downstream tasks like sentiment analysis. For information about the overall RAG architecture, see [FinGPT RAG](#6.0), and for news context enhancement specifically, see [News Context Enhancement](#6.2).

## System Overview

Multisource Retrieval addresses the challenge of limited context in financial statements by dynamically retrieving relevant information from diverse sources such as Reuters, Bloomberg, Yahoo Finance, CNBC, and other financial news outlets. This contextual enrichment provides language models with additional information necessary for more accurate financial analysis.

The system demonstrated an improvement in sentiment classification accuracy from 78.8% (non-RAG) to 81.3% (RAG-based) when tested with external LLMs, showing the value of contextual information in financial analysis.

```mermaid
flowchart TD
    subgraph "Multisource Retrieval System"
        direction LR
        financialStatement["Financial Statement Input"] --> splitSentence["split_sentence()"]
        splitSentence --> hasLink{"Has Link?"}
        
        hasLink -->|Yes| scrapingByUrl["scraping_by_url()"]
        hasLink -->|No| scrapeGoogle["scrape_google()"]
        
        scrapingByUrl --> relevancyCheck{"Similarity > 0.8?"}
        scrapeGoogle --> relevancyCheck
        
        relevancyCheck -->|Yes| enrichedStatement["Contextualized Statement"]
        relevancyCheck -->|No| originalStatement["Original Statement"]
    end
```

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:626-636](), [fingpt/FinGPT_RAG/multisource_retrieval/README.md:28-36]()

## Architecture and Components

The Multisource Retrieval system consists of a pipeline that processes financial statements, retrieves context from various sources, and enriches the original statements with this additional information.

```mermaid
flowchart TD
    subgraph "Input Processing"
        inputStatement["Financial Statement"] --> sentenceSplitter["split_sentence()"]
        sentenceSplitter --> tickerExtractor["Extract Ticker"]
        sentenceSplitter --> statementExtractor["Extract Statement"]
        sentenceSplitter --> linkExtractor["Extract Link"]
    end
    
    subgraph "Source Selection"
        linkExtractor --> hasLink{"Has Link?"}
        hasLink -->|Yes| directScrape["Direct URL Scraping"]
        hasLink -->|No| googleSearch["Google Search Scraping"]
        
        directScrape --> sourceDetermine["Determine Source Type"]
        googleSearch --> retrieveLinks["Retrieve Source Links"]
        
        sourceDetermine --> scrapeReuters["scrape_reuters()"]
        sourceDetermine --> scrapeBloomberg["scrape_bloomberg_article_page()"]
        sourceDetermine --> scrapeSeeking["scrape_seeking_alpha_article_page()"]
        sourceDetermine --> scrapeMarket["scrape_market_screener.scrape_market_screen_article_page()"]
        sourceDetermine --> scrapeYahoo["scrape_yahoo.scrape_yahoo_finance_article_page()"]
        sourceDetermine --> scrapeCNBC["scrape_cnbc_article_page()"]
        sourceDetermine --> scrapeOthers["Other Source Scrapers"]
    end
    
    subgraph "Content Processing"
        scrapeReuters --> contentExtraction["Content Extraction"]
        scrapeBloomberg --> contentExtraction
        scrapeSeeking --> contentExtraction
        scrapeMarket --> contentExtraction
        scrapeYahoo --> contentExtraction
        scrapeCNBC --> contentExtraction
        scrapeOthers --> contentExtraction
        retrieveLinks --> contentExtraction
        
        contentExtraction --> similarityScoring["similarity_score()"]
        similarityScoring --> relevancyCheck{"Similarity > Threshold?"}
        
        relevancyCheck -->|Yes| contextAddition["Add Context to Statement"]
        relevancyCheck -->|No| originalReturn["Return Original Statement"]
    end
    
    subgraph "Output Generation"
        contextAddition --> enrichedStatement["Enriched Financial Statement"]
        originalReturn --> originalStatement["Original Statement"]
    end
```

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-127](), [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:626-672]()

## Key Components

### Sentence Processing

The system begins by processing the input financial statement to extract relevant components:

```mermaid
flowchart LR
    subgraph "split_sentence()"
        input["Input Statement"] --> regexProcessing["Regex Pattern Matching"]
        regexProcessing --> extractTicker["Extract Ticker Symbol"]
        regexProcessing --> extractStatement["Extract Statement Text"]
        regexProcessing --> extractURL["Extract URL if Present"]
        
        extractTicker --> outputComponents["Returned Components"]
        extractStatement --> outputComponents
        extractURL --> outputComponents
    end
```

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:626-627]()

### Source Scrapers

The system implements multiple specialized scrapers for different financial news sources. Each scraper is designed to handle the specific structure and format of its target website.

| Source | Scraper Function | Notes |
|--------|------------------|-------|
| Reuters | `scrape_reuters()` | Handles Reuters' article structure and pagination |
| Bloomberg | `scrape_bloomberg_article_page()` | Extracts content from Bloomberg's premium articles |
| Seeking Alpha | `scrape_seeking_alpha_article_page()` | Handles different article formats and authentication |
| MarketScreener | `scrape_market_screen_article_page()` | Processes financial statements from MarketScreener |
| Yahoo Finance | `scrape_yahoo_finance_article_page()` | Retrieves financial news from Yahoo Finance |
| CNBC | `scrape_cnbc_article_page()` | Extracts news and key points from CNBC articles |
| Business Wire | `scrape_business_wire_article_page()` | Handles press releases on Business Wire |
| Google | `scrape_google()` | Generic search for sources not directly linked |

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:131-293](), [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:347-394](), [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:395-430](), [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:435-460]()

### Similarity Scoring

The system uses a text similarity algorithm to determine the relevance of retrieved content to the original financial statement:

```mermaid
flowchart LR
    subgraph "similarity_score()"
        textA["Text A (Original)"] --> tokenizeA["Split into Words"]
        textB["Text B (Retrieved)"] --> tokenizeB["Split into Words"]
        
        tokenizeA --> wordMatching["Word Matching Logic"]
        tokenizeB --> wordMatching
        
        wordMatching --> calculateSimilarity["Calculate Similarity Score"]
        calculateSimilarity --> thresholdCheck["Compare to Threshold"]
        thresholdCheck --> result["Return Relevance Decision"]
    end
```

The similarity scoring function ([fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-62]()) works by:
1. Splitting both texts into words
2. Counting matching words between texts
3. Normalizing the score based on the length of the shorter text
4. Comparing the score against a threshold (typically 0.8)

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-62]()

## Workflow Process

The overall workflow combines these components into a comprehensive retrieval pipeline:

```mermaid
sequenceDiagram
    participant User
    participant UI as GUI Interface
    participant Processor as NewsScraperProcessor
    participant Scrapers as Source Scrapers
    participant DB as CSV Storage
    
    User->>UI: Select CSV file with financial statements
    UI->>Processor: Load file & start processing
    
    loop For each statement
        Processor->>Processor: Split sentence (extract ticker, text, URL)
        
        alt Has URL
            Processor->>Scrapers: Call scraping_by_url(link, statement)
            Scrapers->>Scrapers: Determine source type
            Scrapers->>Scrapers: Apply appropriate scraper
        else No URL
            Processor->>Scrapers: Call scrape_google(statement)
            Scrapers->>Scrapers: Search & retrieve sources
        end
        
        Scrapers->>Processor: Return URL and contextualized text
        
        alt URL not found
            Processor->>Scrapers: Try alternative sources
        end
        
        Processor->>DB: Update row with link and context
    end
    
    Processor->>DB: Save enriched statements
    DB->>UI: Processing complete
    UI->>User: Show completion message
```

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:591-657]()

## Configuration and Setup

The system requires several dependencies and configurations to function properly:

1. Environmental setup in `.env` file for API keys (particularly for Twitter API access)
2. Python dependencies listed in `requirements.txt`
3. WebDriver setup for browser automation (Chrome driver)

Key dependencies include:
- BeautifulSoup for HTML parsing
- Requests for HTTP requests
- Selenium for dynamic website scraping
- Pandas for data manipulation
- Tweepy for Twitter API integration

Sources: [fingpt/FinGPT_RAG/requirements.txt:1-154](), [fingpt/FinGPT_RAG/multisource_retrieval/README.md:10-13]()

## Usage

The system is typically used as part of a data preparation pipeline for financial sentiment analysis:

1. Load a CSV file containing financial statements
2. Process each statement to retrieve relevant context
3. Save the enriched statements to a new CSV file
4. Use the contextualized statements for downstream tasks like sentiment classification

The primary entry point is the `select_column_and_classify()` function, which presents a GUI for file selection and processing configuration.

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:591-657](), [fingpt/FinGPT_RAG/multisource_retrieval/README.md:21-36]()

## Performance and Experimental Results

Experiments comparing non-RAG versus RAG-based sentiment classification showed a significant improvement in accuracy:

| Approach | Accuracy |
|----------|----------|
| Non-RAG (Base) | 78.77% |
| RAG (Multisource Retrieval) | 81.31% |

This represents a 2.54 percentage point improvement in sentiment classification accuracy, demonstrating the value of contextual enrichment for financial statements.

The evaluation was performed using external LLMs to classify both the original and contextualized statements, with results verified through accuracy measurement scripts.

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/README.md:37-46]()

## Limitations and Future Work

While the current implementation shows promising results, there are several limitations and areas for improvement:

1. Dependency on website structures - Changes to source websites may break scrapers
2. Rate limiting and access restrictions on financial news sites
3. Limited support for paywalled content
4. Potential for improved similarity scoring algorithms

Future work could focus on:
- Expanding the range of supported sources
- Implementing more robust parsing mechanisms
- Incorporating semantic similarity measures
- Integrating with paid API services for more reliable access to financial news

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:31-32]()

---

# Page: News Context Enhancement

# News Context Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_Forecaster/README.md](fingpt/FinGPT_Forecaster/README.md)
- [fingpt/FinGPT_Forecaster/app.py](fingpt/FinGPT_Forecaster/app.py)
- [fingpt/FinGPT_Forecaster/config.json](fingpt/FinGPT_Forecaster/config.json)
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb](fingpt/FinGPT_Forecaster/prepare_data.ipynb)
- [fingpt/FinGPT_Forecaster/requirements.txt](fingpt/FinGPT_Forecaster/requirements.txt)
- [fingpt/FinGPT_Forecaster/train.sh](fingpt/FinGPT_Forecaster/train.sh)
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md](fingpt/FinGPT_RAG/multisource_retrieval/README.md)
- [fingpt/FinGPT_RAG/multisource_retrieval/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv](fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv)
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py](fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py)
- [fingpt/FinGPT_RAG/requirements.txt](fingpt/FinGPT_RAG/requirements.txt)

</details>



## Purpose and Scope

The News Context Enhancement component is a critical part of FinGPT's Retrieval Augmented Generation (RAG) system. It retrieves relevant financial news for a given company or market event and integrates this contextual information with financial statements or queries. This enrichment process provides language models with more comprehensive, timely information to improve the quality and accuracy of financial analysis, sentiment classification, and forecasting.

For information about the broader RAG framework, see [FinGPT RAG](#6.0), and for multisource retrieval techniques, see [Multisource Retrieval](#6.1).

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/README.md:20-36]()

## Integration with FinGPT Ecosystem

The News Context Enhancement subsystem plays a pivotal role in FinGPT's layered architecture, bridging the Data Source layer with the LLMs layer through enhanced context provision.

### Position in FinGPT Architecture

```mermaid
flowchart TD
    subgraph "FinGPT Ecosystem"
        DataSource["Data Source Layer"]
        DataEngineering["Data Engineering Layer"]
        LLMs["LLMs Layer"]
        TaskLayer["Task Layer"]
        Applications["Application Layer"]
        
        DataSource --> DataEngineering
        DataEngineering --> LLMs
        LLMs --> TaskLayer
        TaskLayer --> Applications
    end
    
    subgraph "News Context Enhancement"
        NewsRetrieval["News Retrieval"]
        ContextProcessing["Context Processing"]
        ContextIntegration["Context Integration"]
        
        NewsRetrieval --> ContextProcessing
        ContextProcessing --> ContextIntegration
    end
    
    DataSource --> NewsRetrieval
    ContextIntegration --> LLMs
    
    subgraph "Applications Leveraging Context"
        SentimentAnalysis["FinGPT Sentiment Analysis"]
        Forecaster["FinGPT Forecaster"]
        
        LLMs --> SentimentAnalysis
        LLMs --> Forecaster
    end
```

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/README.md:9-47](), [fingpt/FinGPT_Forecaster/README.md:3-6]()

### Usage in Forecasting and Sentiment Analysis

News context enhancement significantly improves two key applications:

1. **Sentiment Analysis**: Contextualized financial statements offer more accurate sentiment classification
2. **Stock Forecasting**: Comprehensive news context enables better prediction of stock price movements

Performance comparisons show that RAG-based sentiment classification achieves higher accuracy (81.3%) compared to non-RAG methods (78.8%).

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/README.md:37-46]()

## System Architecture

The News Context Enhancement system comprises multiple components that work together to retrieve, process, and integrate financial news.

### Component Architecture

```mermaid
flowchart TD
    subgraph "Input Layer"
        FinancialStatements["Financial Statements"]
        QueryTerms["Query Terms"]
        CompanySymbols["Company Symbols"]
    end
    
    subgraph "News Scraper System"
        NewsScraperController["news_scraper.py Controller"]
        
        subgraph "Source Scrapers"
            YahooScraper["scrape_yahoo"]
            ReutersScraper["scrape_reuters"]
            CNBCScraper["scrape_cnbc"]
            MarketScreenerScraper["scrape_market_screener"]
            BloombergScraper["scrape_bloomberg_article_page"]
            SeekingAlphaScraper["scrape_seeking_alpha_article_page"]
            GoogleScraper["scrape_google"]
        end
        
        subgraph "Utility Functions"
            SimilarityScore["similarity_score"]
            URLEncoder["url_encode_string"]
            RequestsGet["requests_get"]
        end
        
        NewsScraperController --> SimilarityScore
        NewsScraperController --> SourceScrapers
        SourceScrapers --> RequestsGet
        SourceScrapers --> URLEncoder
    end
    
    subgraph "Context Integration"
        ContextBuilder["Context Builder"]
        ContextualizedStatement["contextualized_sentence"]
    end
    
    FinancialStatements --> NewsScraperController
    QueryTerms --> NewsScraperController
    CompanySymbols --> NewsScraperController
    
    NewsScraperController --> ContextBuilder
    ContextBuilder --> ContextualizedStatement
```

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:15-571](), [fingpt/FinGPT_RAG/multisource_retrieval/README.md:30-35]()

### News Source Integration

The system integrates with multiple financial news sources to retrieve relevant information:

| News Source | Scraper Function | Content Retrieved |
|-------------|------------------|-------------------|
| Yahoo Finance | `scrape_yahoo_finance_article_page` | Articles, headlines, summaries |
| Reuters | `scrape_reuters` | News articles, paragraphs |
| Bloomberg | `scrape_bloomberg_article_page` | Headlines, bullet points, article body |
| CNBC | `scrape_cnbc_article_page` | Headlines, key points |
| Seeking Alpha | `scrape_seeking_alpha_article_page` | Articles, analysis |
| MarketWatch | `scrape_market_watch_article_page` | Headlines, article content |
| BusinessWire | `scrape_business_wire_article_page` | Press releases |
| Google | `scrape_google` | Search results linking to news |

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:64-127](), [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py:11-69]()

## Context Retrieval Process

The news context enhancement process follows a defined workflow to retrieve and integrate relevant news with financial statements.

### Context Retrieval Workflow

```mermaid
sequenceDiagram
    participant FC as "FinGPT Component"
    participant NS as "News Scraper"
    participant SS as "Source Scrapers"
    participant CI as "Context Integrator"
    
    FC->>NS: Request context for statement/query
    NS->>SS: Search for relevant news
    loop For each news source
        SS->>SS: Extract content
        SS->>SS: Calculate similarity to query
        SS->>SS: Filter by relevance threshold
    end
    SS->>NS: Return relevant news content
    NS->>CI: Pass original statement and news context
    CI->>CI: Format combined context
    CI->>FC: Return contextualized statement
```

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-128](), [fingpt/FinGPT_RAG/multisource_retrieval/README.md:30-35]()

### Similarity Scoring

The system uses a similarity scoring function to determine relevance between news content and the query:

```python
def similarity_score(a, b):
    words_a = a.split()
    words_b = b.split()
    matching_words = 0

    for word_a in words_a:
        for word_b in words_b:
            if word_a in word_b or word_b in word_a:
                matching_words += 1
                break

    similarity = matching_words / min(len(words_a), len(words_b))
    return similarity
```

Only news articles with similarity scores above 0.8 are considered relevant and used for context enhancement.

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-62]()

## Implementation in Forecaster

The FinGPT Forecaster heavily leverages news context enhancement to improve stock price movement predictions.

### Forecaster News Integration

```mermaid
flowchart TD
    subgraph "News Context Gathering"
        get_news["get_news function"]
        finnhub_client["finnhub_client.company_news"]
        NewsList["News List Generation"]
        
        get_news --> finnhub_client
        finnhub_client --> NewsList
    end
    
    subgraph "Context Processing"
        get_prompt_by_row["get_prompt_by_row function"]
        sample_news["sample_news function"]
        PromptBuilder["Prompt Builder"]
        
        get_prompt_by_row --> sample_news
        sample_news --> PromptBuilder
    end
    
    subgraph "LLM Input Preparation"
        construct_prompt["construct_prompt function"]
        get_all_prompts_online["get_all_prompts_online function"]
        SystemPrompt["System Prompt Creation"]
        
        construct_prompt --> get_all_prompts_online
        get_all_prompts_online --> SystemPrompt
    end
    
    NewsList --> get_prompt_by_row
    PromptBuilder --> get_all_prompts_online
    SystemPrompt --> predict["predict function"]
    
    predict --> model["FinGPT Forecaster Model"]
```

Sources: [fingpt/FinGPT_Forecaster/app.py:97-126](), [fingpt/FinGPT_Forecaster/app.py:138-268]()

### Forecaster Prompt Construction

The Forecaster combines several types of information for its context-enhanced prompts:

1. **Company Profile**: Basic company information retrieved from Finnhub
2. **Historical Price Data**: Price movements over specified time frames
3. **News Context**: Relevant news articles from the period being analyzed
4. **Basic Financials**: Optional financial metrics for the company

These elements are formatted into a structured prompt:

```
[Company Introduction]:
{company profile information}

From {startDate} to {endDate}, {name}'s stock price {increase/decrease} from {startPrice} to {endPrice}. Company news during this period are listed below:

[Headline]: ...
[Summary]: ...

[Headline]: ...
[Summary]: ...

Some recent basic financials of {name}, reported at {date}, are presented below:

[Basic Financials]:
{attr1}: {value1}
{attr2}: {value2}
...
```

This contextualized prompt significantly enhances the model's ability to analyze company performance and predict future price movements.

Sources: [fingpt/FinGPT_Forecaster/README.md:80-106](), [fingpt/FinGPT_Forecaster/app.py:130-135](), [fingpt/FinGPT_Forecaster/app.py:195-226]()

## Data Preparation for News Context

The data preparation process follows a systematic approach to gather, filter, and integrate news context.

### News Retrieval Process

For each company and time period:

1. **Historical Price Data**: Retrieved using yfinance to establish time frames
2. **News Collection**: Gathered from Finnhub API, covering specific date ranges
3. **News Processing**: Formatted into consistent structure with date, headline, and summary
4. **Context Integration**: Added to the financial data for use in prompt construction

Sources: [fingpt/FinGPT_Forecaster/prepare_data.ipynb:59-161](), [fingpt/FinGPT_Forecaster/app.py:70-121]()

### News Formatting Example

The system formats news articles in a structured format to ensure consistent integration:

```json
[
  {
    "date": "20230125083000",
    "headline": "Apple Reports Record Q1 Earnings",
    "summary": "Apple Inc. today announced financial results for its fiscal 2023 first quarter with record revenue of $123.9 billion, up 11 percent year over year."
  },
  {
    "date": "20230126091500",
    "headline": "Apple's Services Growth Impresses Analysts",
    "summary": "The tech giant's services segment showed strong growth, contributing significantly to the company's record revenue in Q1 2023."
  }
]
```

This structured format allows for easy filtering, sampling, and integration into prompts.

Sources: [fingpt/FinGPT_Forecaster/app.py:109-117](), [fingpt/FinGPT_Forecaster/prepare_data.ipynb:99-109]()

## Performance Enhancement

Experimental results show that news context enhancement significantly improves model performance.

### Impact on Sentiment Analysis

Comparing RAG vs. non-RAG sentiment classification:

| Approach | Accuracy |
|----------|----------|
| Without News Context (non-RAG) | 78.77% |
| With News Context (RAG) | 81.31% |
| Improvement | +2.54% |

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/README.md:37-46]()

### Optimizations

Several optimizations improve the efficiency and reliability of news context enhancement:

1. **Rate Limiting**: API calls include time delays to respect rate limits
   ```python
   time.sleep(1)  # control qpm
   ```

2. **Similarity Thresholds**: Only highly relevant news (similarity > 0.8) are included
   ```python
   if similarity > 0.8:
       print("Relevant")
       return url, subject + ". With full context: " + context
   ```

3. **News Sampling**: Random sampling of news articles prevents overwhelming the model
   ```python
   def sample_news(news, k=5):
       return [news[i] for i in sorted(random.sample(range(len(news)), k))]
   ```

4. **Error Handling**: Robust error handling ensures system reliability even when news sources fail

Sources: [fingpt/FinGPT_Forecaster/app.py:105](), [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:213-226](), [fingpt/FinGPT_Forecaster/app.py:161-165]()

## Technical Considerations

### Dependencies

The news context enhancement system relies on several key packages:

| Package | Purpose |
|---------|---------|
| `finnhub-python` | API client for retrieving financial news |
| `yfinance` | Retrieving historical stock data |
| `beautifulsoup4` | Parsing HTML from news sources |
| `requests` | Making HTTP requests to news sites |
| `pandas` | Data manipulation and storage |

Sources: [fingpt/FinGPT_RAG/requirements.txt:1-154](), [fingpt/FinGPT_Forecaster/requirements.txt:1-7]()

### Error Handling

The system implements comprehensive error handling to maintain reliability:

1. **Source Fallbacks**: If one news source fails, the system tries alternatives
2. **Empty Results Handling**: Provides default responses when no relevant news is found
3. **API Error Management**: Graceful handling of rate limits and API failures
4. **Exception Catching**: All scraper functions are wrapped in try-except blocks

Sources: [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:143-145](), [fingpt/FinGPT_Forecaster/app.py:107-108]()

## Conclusion

The News Context Enhancement component significantly improves FinGPT's capabilities by enriching financial statements and queries with relevant news context. This contextual information provides language models with more comprehensive, up-to-date information, resulting in more accurate financial analysis, sentiment classification, and forecasting.

The integration with multiple news sources ensures broad coverage of financial events, while the similarity scoring and filtering mechanisms ensure that only the most relevant context is included. The structured formatting and prompt construction techniques ensure that the enhanced context is presented to the language model in an effective manner.

As demonstrated by the improved performance metrics in both sentiment analysis and forecasting applications, news context enhancement is a critical component of the FinGPT ecosystem.

---

# Page: FinGPT Benchmark

# FinGPT Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fingpt/FinGPT_Benchmark/__init__.py](fingpt/FinGPT_Benchmark/__init__.py)
- [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py](fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fineval.py](fingpt/FinGPT_Benchmark/benchmarks/fineval.py)
- [fingpt/FinGPT_Benchmark/benchmarks/finred.py](fingpt/FinGPT_Benchmark/benchmarks/finred.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](fingpt/FinGPT_Benchmark/benchmarks/fiqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](fingpt/FinGPT_Benchmark/benchmarks/fpb.py)
- [fingpt/FinGPT_Benchmark/benchmarks/headline.py](fingpt/FinGPT_Benchmark/benchmarks/headline.py)
- [fingpt/FinGPT_Benchmark/benchmarks/ner.py](fingpt/FinGPT_Benchmark/benchmarks/ner.py)
- [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py](fingpt/FinGPT_Benchmark/benchmarks/nwgi.py)
- [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](fingpt/FinGPT_Benchmark/benchmarks/tfns.py)
- [fingpt/FinGPT_Benchmark/data/__init__.py](fingpt/FinGPT_Benchmark/data/__init__.py)
- [fingpt/FinGPT_Benchmark/data/download.py](fingpt/FinGPT_Benchmark/data/download.py)

</details>



## Purpose and Scope

The FinGPT Benchmark is a comprehensive evaluation framework designed to assess the performance of language models on financial natural language processing (NLP) tasks. It provides standardized datasets, evaluation methodologies, and metrics specifically tailored for financial text understanding. This benchmark serves as the foundation for comparing different models' capabilities in financial contexts and guides the development of more effective financial language models.

For information about specific model implementations that are evaluated using this benchmark, see [Models and Fine-tuning](#2).

Sources: [fingpt/FinGPT_Benchmark/__init__.py](), [fingpt/FinGPT_Benchmark/data/download.py]()

## Benchmark Architecture

The FinGPT Benchmark is organized around a collection of specialized financial datasets and task-specific evaluation modules. The system is designed to be modular, allowing for the evaluation of models across different financial NLP tasks.

```mermaid
flowchart TD
    subgraph "Benchmark System"
        direction TB
        Datasets["Dataset Collection"] --> EvalModules["Evaluation Modules"]
        EvalModules --> Metrics["Performance Metrics"]
    end
    
    subgraph "Dataset Collection"
        direction LR
        SentData["Sentiment Datasets"]
        NERData["Named Entity Recognition"]
        REData["Relation Extraction"]
        QAData["QA Datasets"]
        EvalData["FinEval Dataset"]
    end
    
    subgraph "Evaluation Modules"
        direction LR
        SentEval["Sentiment Evaluators"]
        NEReval["NER Evaluator"]
        REeval["RE Evaluator"]
        QAeval["QA Evaluator"]
        HLeval["Headline Evaluator"]
        FinEval["FinEval Evaluator"]
    end
    
    SentData --> SentEval
    NERData --> NEReval
    REData --> REeval
    QAData --> QAeval
    SentData --> HLeval
    EvalData --> FinEval
    
    subgraph "Performance Metrics"
        direction LR
        Accuracy["Accuracy"]
        F1["F1 Score (Macro/Micro/Weighted)"]
        ClassReport["Classification Report"]
    end
    
    SentEval & HLeval & FinEval --> Accuracy & F1
    NEReval & REeval --> ClassReport
    QAeval --> Accuracy
```

Sources: [fingpt/FinGPT_Benchmark/__init__.py](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py]()

## Benchmark Datasets

The FinGPT Benchmark utilizes a diverse collection of financial datasets, each targeting specific aspects of financial language understanding. These datasets are automatically downloaded and prepared through the benchmark's data management system.

### Dataset Overview

| Dataset Name | Task Type | Description |
|--------------|-----------|-------------|
| fiqa-2018 | Sentiment Analysis | Financial news and social media posts with sentiment scores |
| financial_phrasebank | Sentiment Analysis | Financial news sentences with sentiment labels (negative/neutral/positive) |
| twitter-financial-news-sentiment | Sentiment Analysis | Financial tweets with sentiment classifications |
| news_with_gpt_instructions | Sentiment Analysis | News articles with detailed sentiment annotations |
| fingpt-finred | Named Entity Recognition & Relation Extraction | Financial text with entity and relation annotations |
| fingpt-ner | Named Entity Recognition | Financial texts with entity type annotations |
| fingpt-fiqa_qa | Question Answering | Financial question and answer pairs |
| fingpt-convfinqa | Conversational QA | Multi-turn financial conversations with answers |
| fingpt-headline | Headline Analysis | Financial headlines with categorization |
| fingpt-fineval | Model Evaluation | Comprehensive financial knowledge evaluation dataset |

```mermaid
graph LR
    subgraph "download_datasets Function"
        DatasetDownload["download_datasets()"] --> DataLoad["Load from HuggingFace"]
        DataLoad --> DiskSave["Save to Local Disk"]
    end
    
    subgraph "Dataset Source Formats"
        HFDatasets["HuggingFace Datasets"]
        LocalDisk["Local Disk Storage"]
    end
    
    subgraph "Benchmark Modules"
        FiqaEval["test_fiqa()"]
        FPBEval["test_fpb()"]
        NEReval["test_ner()"]
        REeval["test_re()"]
        HeadlineEval["test_headline()"]
        FinEvalTest["test_fineval()"]
    end
    
    HFDatasets --> DataLoad
    DiskSave --> LocalDisk
    LocalDisk --> FiqaEval & FPBEval & NEReval & REeval & HeadlineEval & FinEvalTest
```

Sources: [fingpt/FinGPT_Benchmark/data/download.py:5-22](), [fingpt/FinGPT_Benchmark/data/download.py:25-41]()

## Evaluation Process

The benchmark implements a standardized evaluation process across different financial NLP tasks. The core evaluation flow follows a consistent pattern while adapting to the specific requirements of each task.

```mermaid
sequenceDiagram
    participant Model as "Language Model"
    participant Benchmark as "Benchmark Module"
    participant Dataset as "Financial Dataset"
    participant Metrics as "Evaluation Metrics"
    
    Benchmark->>Dataset: Load dataset from disk
    Benchmark->>Dataset: Preprocess & format examples
    loop For each batch of examples
        Benchmark->>Model: Send formatted prompts
        Model->>Benchmark: Generate responses
        Benchmark->>Benchmark: Extract predictions from responses
    end
    Benchmark->>Benchmark: Convert predictions to standard format
    Benchmark->>Metrics: Calculate performance metrics
    Metrics->>Benchmark: Return accuracy, F1 scores, etc.
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:59-110](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:53-104](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:54-94]()

## Task-Specific Benchmarks

The FinGPT Benchmark includes specialized evaluation modules for different financial NLP tasks. Each module implements task-specific data processing, prediction extraction, and evaluation metrics.

### Financial Sentiment Analysis

The sentiment analysis benchmarks evaluate models' ability to determine sentiment in financial texts, including news articles, social media posts, and financial statements.

```mermaid
flowchart LR
    subgraph "Sentiment Benchmark Modules"
        FIQA["test_fiqa()"]
        FPB["test_fpb()"]
        TFNS["test_tfns()"]
        NWGI["test_nwgi()"]
    end
    
    subgraph "Sentiment Dataset Sources"
        fiqa["fiqa-2018"]
        phrasebank["financial_phrasebank"]
        twitter["twitter-financial-news-sentiment"]
        news["news_with_gpt_instructions"]
    end
    
    subgraph "Metric Calculations"
        Acc["Accuracy"]
        F1macro["F1 Macro"]
        F1micro["F1 Micro"]
        F1weighted["F1 Weighted"]
    end
    
    fiqa --> FIQA
    phrasebank --> FPB
    twitter --> TFNS
    news --> NWGI
    
    FIQA & FPB & TFNS & NWGI --> Acc & F1macro & F1micro & F1weighted
```

The sentiment analysis benchmarks use a consistent approach for evaluation:
1. Load the dataset and format examples with instructions like "What is the sentiment of this news?"
2. Process the text through the model and extract predicted sentiment labels
3. Convert both predictions and ground truth to standard format (positive/negative/neutral)
4. Calculate performance metrics including accuracy and F1 scores

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](), [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](), [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py]()

### Named Entity Recognition (NER)

The NER benchmark evaluates models' ability to identify and classify named entities in financial texts, such as persons, organizations, and locations.

```mermaid
graph TD
    subgraph "NER Evaluation Pipeline"
        dataset["Load NER Dataset"] --> 
        formatting["Format with Instructions"] -->
        generation["Generate Predictions"] -->
        extraction["Extract Entity Predictions"] -->
        conversion["Convert to Token-level Labels"] -->
        evaluation["Calculate Classification Metrics"]
    end
    
    subgraph "Entity Types"
        PER["Person (PER)"]
        ORG["Organization (ORG)"]
        LOC["Location (LOC)"]
    end
    
    extraction --> PER & ORG & LOC
```

The NER benchmark:
1. Uses a specialized format for instruction prompts that ask models to identify entities
2. Converts free-text outputs back to token-level entity labels (B-PER, I-PER, etc.)
3. Evaluates using the seqeval classification report metrics

Sources: [fingpt/FinGPT_Benchmark/benchmarks/ner.py]()

### Relation Extraction (RE)

The relation extraction benchmark evaluates models' ability to identify semantic relationships between entities in financial texts.

```mermaid
graph LR
    subgraph "Relation Extraction Evaluation"
        dataset["Load FinRED-RE Dataset"] -->
        format["Format with Instructions"] -->
        predict["Generate Predictions"] -->
        extract["Extract Relation Triples"] -->
        evaluate["Calculate Precision/Recall/F1"]
    end
    
    subgraph "Financial Relations"
        direction TB
        R1["product_or_material_produced"]
        R2["manufacturer"]
        R3["distributed_by"]
        R4["owned_by"]
        R5["headquarters_location"]
        R6["Plus 23 other relations..."]
    end
    
    extract --> R1 & R2 & R3 & R4 & R5 & R6
```

The relation extraction benchmark:
1. Processes texts to identify relationship triples (relation, entity1, entity2)
2. Supports 29 different financial relation types
3. Calculates precision, recall, and F1 score for relation extraction

Sources: [fingpt/FinGPT_Benchmark/benchmarks/finred.py:16-49](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:104-149]()

### Financial Evaluation (FinEval)

The FinEval benchmark provides a comprehensive evaluation of financial knowledge and reasoning abilities through multiple-choice questions.

```mermaid
flowchart TD
    subgraph "FinEval Process"
        dataset["Load FinEval Dataset"] -->
        format["Format with Instructions"] -->
        predict["Generate Predictions"] -->
        extract["Extract Multiple-Choice Answers"] -->
        evaluate["Calculate Accuracy"]
    end
    
    subgraph "Answer Extraction"
        text["Model Output Text"] -->
        regex["Apply Regex Pattern"] -->
        match["Match A/B/C/D"] -->
        conversion["Convert to Numeric Index"]
    end
    
    extract --> text
```

The FinEval benchmark:
1. Uses multiple-choice format to evaluate financial knowledge
2. Extracts predicted answers using regular expressions
3. Calculates overall accuracy across different financial topics

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fineval.py]()

## Usage

The FinGPT Benchmark is designed to be used by researchers and developers to evaluate the performance of financial language models. The benchmark can be accessed through the FinGPT library.

### Dataset Download

Before running benchmarks, the required datasets need to be downloaded:

```python
# Download all benchmark datasets
from fingpt.FinGPT_Benchmark import download_datasets
download_datasets()

# Force redownload of all datasets
download_datasets(no_cache=True)
```

The datasets are downloaded from HuggingFace and saved to the local filesystem in the data directory of the FinGPT_Benchmark module.

Sources: [fingpt/FinGPT_Benchmark/data/download.py:25-41](), [fingpt/FinGPT_Benchmark/__init__.py]()

### Running Benchmarks

Each benchmark can be run separately to evaluate a model on a specific task:

```python
# Example of running sentiment analysis benchmark
from fingpt.FinGPT_Benchmark.benchmarks.fiqa import test_fiqa

# Assuming args, model, and tokenizer are already defined
results = test_fiqa(args, model, tokenizer)
```

Benchmarks return pandas DataFrames containing the evaluation results, including predictions and performance metrics.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:59-110](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:53-104]()

## Metrics and Evaluation Standards

The FinGPT Benchmark uses several metrics to evaluate model performance, depending on the specific task:

| Task | Primary Metrics | Additional Metrics |
|------|----------------|-------------------|
| Sentiment Analysis | Accuracy, F1 Weighted | F1 Macro, F1 Micro |
| Named Entity Recognition | Classification Report | Precision, Recall, F1 per entity type |
| Relation Extraction | Precision, Recall, F1 Score | Entity-based and relation-based evaluation |
| Financial Evaluation | Accuracy | - |
| Headline Analysis | Accuracy, Binary F1 | Multi-class classification report |

These metrics provide a comprehensive assessment of a model's capabilities across different financial NLP tasks, with an emphasis on practical performance in financial contexts.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:103-108](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:92](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:94-101](), [fingpt/FinGPT_Benchmark/benchmarks/headline.py:73-82]()

## Practical Considerations

When using the FinGPT Benchmark, it's important to note several practical considerations:

1. **GPU Memory Usage**: Benchmark modules include `torch.cuda.empty_cache()` calls to manage GPU memory during evaluation.
2. **Long Text Handling**: Maximum sequence lengths can be adjusted in the args parameter to handle longer financial texts.
3. **Output Format**: Benchmark modules extract model predictions from generated text, typically following an "Answer: " pattern.
4. **Multiple Templates**: Some benchmarks support multiple prompt templates for robust evaluation (using multi-template testing).

The benchmark is designed to be compatible with any language model that follows the Hugging Face Transformers API, making it suitable for evaluating a wide range of financial language models.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:96](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:113-175]()

---

# Page: Benchmark Datasets

# Benchmark Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fingpt/FinGPT_Benchmark/__init__.py](fingpt/FinGPT_Benchmark/__init__.py)
- [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py](fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fineval.py](fingpt/FinGPT_Benchmark/benchmarks/fineval.py)
- [fingpt/FinGPT_Benchmark/benchmarks/finred.py](fingpt/FinGPT_Benchmark/benchmarks/finred.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](fingpt/FinGPT_Benchmark/benchmarks/fiqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](fingpt/FinGPT_Benchmark/benchmarks/fpb.py)
- [fingpt/FinGPT_Benchmark/benchmarks/headline.py](fingpt/FinGPT_Benchmark/benchmarks/headline.py)
- [fingpt/FinGPT_Benchmark/benchmarks/ner.py](fingpt/FinGPT_Benchmark/benchmarks/ner.py)
- [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py](fingpt/FinGPT_Benchmark/benchmarks/nwgi.py)
- [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](fingpt/FinGPT_Benchmark/benchmarks/tfns.py)
- [fingpt/FinGPT_Benchmark/data/__init__.py](fingpt/FinGPT_Benchmark/data/__init__.py)
- [fingpt/FinGPT_Benchmark/data/download.py](fingpt/FinGPT_Benchmark/data/download.py)

</details>



This document provides a comprehensive overview of the benchmark datasets used in the FinGPT framework for evaluating financial language models. These datasets cover various financial NLP tasks including sentiment analysis, named entity recognition, relation extraction, and financial understanding. For information about the evaluation methodology used with these datasets, see [Evaluation Framework](#7.2).

## 1. Benchmark Dataset Overview

FinGPT utilizes a diverse collection of financial domain-specific datasets to evaluate language model performance on tasks relevant to financial analysis. These benchmarks serve several critical purposes:

1. Providing standardized evaluation for financial language models
2. Enabling fair comparison between different model architectures
3. Measuring performance across specialized financial NLP tasks
4. Supporting domain adaptation research in finance

The datasets are categorized by task type and organized within the framework's data management system.

```mermaid
graph TD
    subgraph "FinGPT Benchmark Dataset Ecosystem"
        DataDownloader["Dataset Downloader"]
        
        subgraph "Sentiment Analysis"
            FPB["Financial PhraseBank"]
            FiQA["FiQA-2018"]
            TFNS["Twitter Financial News Sentiment"]
            NWGI["News with GPT Instructions"]
        end
        
        subgraph "Named Entity Recognition"
            NER["FinGPT NER"]
            NER_CLS["FinGPT NER Classification"]
        end
        
        subgraph "Relation Extraction"
            FINRED["FinGPT FinRED"]
            FINRED_RE["FinGPT FinRED-RE"]
        end
        
        subgraph "Financial QA"
            FIQA_QA["FinGPT FiQA-QA"]
            CONVFINQA["FinGPT ConvFinQA"]
        end
        
        subgraph "Financial Evaluation"
            FINEVAL["FinGPT FinEval"]
            HEADLINE["FinGPT Headline"]
            HEADLINE_CLS["FinGPT Headline Classification"]
            SENTIMENT_CLS["FinGPT Sentiment Classification"]
        end
        
        DataDownloader --> FPB & FiQA & TFNS & NWGI & NER & NER_CLS & FINRED & FINRED_RE & FIQA_QA & CONVFINQA & FINEVAL & HEADLINE & HEADLINE_CLS & SENTIMENT_CLS
    end
```

Sources: [fingpt/FinGPT_Benchmark/data/download.py:5-23](), [fingpt/FinGPT_Benchmark/__init__.py:1-3]()

## 2. Dataset Collection and Management

The FinGPT benchmark system uses a centralized dataset management approach. Datasets are loaded from the Hugging Face Datasets hub and then saved to disk for efficient access during benchmarking runs.

### 2.1 Dataset Downloader

The dataset downloader is a utility function that automatically downloads all the required benchmark datasets. It ensures that all datasets are consistently available for evaluation.

```mermaid
sequenceDiagram
    participant User
    participant Downloader as "download_datasets()"
    participant HF as "HuggingFace Datasets"
    participant Disk as "Local Disk Storage"
    
    User->>Downloader: Call download_datasets()
    loop For each dataset
        Downloader->>Disk: Check if dataset exists
        alt Dataset not found or no_cache=True
            Downloader->>HF: Request dataset
            HF-->>Downloader: Return dataset
            Downloader->>Disk: Save dataset to disk
        else Dataset exists
            Downloader->>User: Skip (dataset already available)
        end
    end
    Downloader-->>User: All datasets downloaded
```

Sources: [fingpt/FinGPT_Benchmark/data/download.py:25-35]()

### 2.2 Dataset File Structure

The benchmark datasets are stored in a standardized file structure within the repository:

```
fingpt/FinGPT_Benchmark/
├── data/
│   ├── fiqa-2018/
│   ├── fingpt-finred/
│   ├── twitter-financial-news-sentiment/
│   ├── news_with_gpt_instructions/
│   ├── financial_phrasebank-sentences_50agree/
│   ├── fingpt-fiqa_qa/
│   ├── fingpt-headline-cls/
│   ├── fingpt-convfinqa/
│   ├── fingpt-finred-cls/
│   ├── fingpt-ner/
│   ├── fingpt-headline-instruct/
│   ├── fingpt-finred-re/
│   ├── fingpt-ner-cls/
│   ├── fingpt-fineval/
│   ├── fingpt-sentiment-cls/
│   └── download.py
└── benchmarks/
    ├── fiqa.py
    ├── fpb.py
    ├── tfns.py
    ├── nwgi.py
    ├── finred.py
    ├── ner.py
    ├── headline.py
    ├── convfinqa.py
    ├── fineval.py
    └── sentiment_templates.txt
```

Sources: [fingpt/FinGPT_Benchmark/data/download.py:5-23](), [.gitignore:140-142]()

## 3. Key Benchmark Datasets

### 3.1 Sentiment Analysis Datasets

Sentiment analysis is a critical task in financial NLP, involving the identification of positive, negative, or neutral sentiments in financial texts. The following datasets are used for this task:

#### 3.1.1 Financial PhraseBank

This dataset contains financial news sentences labeled with sentiment information agreed upon by 50% or more of annotators.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | financial_phrasebank, sentences_50agree |
| Labels | Negative, Neutral, Positive |
| Task Type | News sentiment classification |
| Metrics | Accuracy, F1 (macro, micro, weighted) |
| Implementation | fpb.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:14-18](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:53-104]()

#### 3.1.2 FiQA-2018

FiQA dataset contains financial texts from both news and tweets with sentiment scores.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | pauri32/fiqa-2018 |
| Labels | Negative, Neutral, Positive (derived from sentiment scores) |
| Task Type | Financial news and tweet sentiment analysis |
| Metrics | Accuracy, F1 (macro, micro, weighted) |
| Implementation | fiqa.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:34-37](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:59-110]()

#### 3.1.3 Twitter Financial News Sentiment

This dataset specifically focuses on sentiment analysis of financial tweets.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | zeroshot/twitter-financial-news-sentiment |
| Labels | Negative, Neutral, Positive |
| Task Type | Tweet sentiment classification |
| Metrics | Accuracy, F1 (macro, micro, weighted) |
| Implementation | tfns.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/tfns.py:11-15](), [fingpt/FinGPT_Benchmark/benchmarks/tfns.py:33-81]()

#### 3.1.4 News with GPT Instructions

A dataset of financial news with sentiment annotations that includes instruction formatting for model evaluation.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | oliverwang15/news_with_gpt_instructions |
| Labels | Negative, Neutral, Positive (simplified from fine-grained) |
| Task Type | News sentiment classification with instructions |
| Metrics | Accuracy, F1 (macro, micro, weighted) |
| Implementation | nwgi.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py:11-19](), [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py:37-86]()

### 3.2 Named Entity Recognition Datasets

Named Entity Recognition (NER) involves identifying and classifying entities in text, such as organizations, persons, or locations.

#### 3.2.1 FinGPT NER

A financial domain-specific NER dataset for identifying entities in financial texts.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | FinGPT/fingpt-ner |
| Entity Types | Person (PER), Organization (ORG), Location (LOC) |
| Task Type | Financial entity recognition |
| Metrics | Classification report (precision, recall, F1) |
| Implementation | ner.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/ner.py:15-20](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:54-94]()

### 3.3 Relation Extraction Datasets

Relation extraction focuses on identifying relationships between entities in financial texts.

#### 3.3.1 FinGPT FinRED-RE

This dataset is used to evaluate models' ability to extract relationships between financial entities.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | FinGPT/fingpt-finred-re |
| Relation Types | 29 financial relation types including ownership, employment, etc. |
| Task Type | Financial relation extraction |
| Metrics | Precision, Recall, F1 |
| Implementation | finred.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/finred.py:16-47](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:104-149]()

### 3.4 Financial Evaluation Datasets

These datasets evaluate model performance on comprehensive financial tasks.

#### 3.4.1 FinGPT FinEval

FinEval tests general financial knowledge and understanding.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | FinGPT/fingpt-fineval |
| Format | Multiple-choice questions (A, B, C, D options) |
| Task Type | Financial knowledge evaluation |
| Metrics | Accuracy |
| Implementation | fineval.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fineval.py:16-24](), [fingpt/FinGPT_Benchmark/benchmarks/fineval.py:35-71]()

#### 3.4.2 FinGPT Headline

This dataset evaluates the model's understanding of financial headlines and their implications.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | FinGPT/fingpt-headline-instruct |
| Format | Binary yes/no questions about headlines |
| Task Types | Price movement, event timing, asset comparison |
| Metrics | Binary accuracy, F1, multi-class classification report |
| Implementation | headline.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/headline.py:16-26](), [fingpt/FinGPT_Benchmark/benchmarks/headline.py:35-83]()

### 3.5 Financial QA Datasets

Question answering datasets measure the model's ability to understand and answer financial questions.

#### 3.5.1 FinGPT ConvFinQA

A conversational financial QA dataset that tests numerical reasoning and financial understanding.

| Dataset Characteristics | Details |
|------------------------|---------|
| Source | FinGPT/fingpt-convfinqa |
| Format | Numerical questions and answers |
| Task Type | Financial numerical reasoning |
| Metrics | Accuracy |
| Implementation | convfinqa.py |

Sources: [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py:15-25](), [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py:36-74]()

## 4. Dataset Processing Workflow

The benchmarking system follows a standardized workflow to process and evaluate models using these datasets:

```mermaid
flowchart TD
    subgraph "Dataset Processing Pipeline"
        Load["Load Dataset"] --> Format["Format Examples"]
        Format --> Tokenize["Tokenize Inputs"]
        Tokenize --> Generate["Generate Model Outputs"]
        Generate --> Extract["Extract Predictions"]
        Extract --> Evaluate["Calculate Metrics"]
    end

    subgraph "Processing Functions"
        Format_Example["format_example()"] --> Map_Output["map_output()"]
        Map_Output --> Change_Target["change_target()"]
        Change_Target --> Vote_Output["vote_output()"]
    end

    Format --> Format_Example
    Extract --> Map_Output
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:19-25](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:24-30]()

### 4.1 Common Processing Functions

The benchmark datasets use several common processing functions:

1. **format_example()**: Structures the input data with instruction formatting for model inference
2. **change_target()**: Normalizes model outputs to standardized label formats
3. **map_output()**: Maps model outputs to evaluation-ready formats
4. **vote_output()**: Used for ensemble methods to combine multiple prediction templates

These functions ensure consistent processing across different dataset types and benchmark tasks.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:19-56](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:24-51]()

## 5. Dataset Templates for Prompting

The benchmark system uses template-based prompting to evaluate models consistently across different tasks. These templates are stored in the `sentiment_templates.txt` file and loaded by benchmark modules.

Examples of prompt templates used:

1. Direct sentiment classification prompts
   - "What is the sentiment of this {type}? Please choose an answer from {negative/neutral/positive}."
   
2. Multi-label classification prompts
   - "Is this headline about price movements? Answer yes or no."
   
3. Entity extraction prompts
   - "Identify all entities in the following text and classify them as person, organization, or location."
   
4. Relation extraction prompts
   - "Extract all relations between entities in the following text."

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:15-16](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:20-21]()

## 6. Relationship to Other Framework Components

The benchmark datasets operate as part of the larger FinGPT framework, particularly in the evaluation of fine-tuned models. Their relationship to other components can be visualized as follows:

```mermaid
graph TD
    subgraph "FinGPT Framework Components"
        DataSources["Data Sources"] --> DataEngineering["Data Engineering"]
        DataEngineering --> Models["LLM Models"]
        Models --> Tasks["Task Layer"]
        Tasks --> Applications["Applications"]
        
        subgraph "Benchmark System"
            BenchDatasets["Benchmark Datasets"]
            EvalFramework["Evaluation Framework"]
            Metrics["Performance Metrics"]
            BenchDatasets --> EvalFramework
            EvalFramework --> Metrics
        end
        
        Models --> EvalFramework
        Metrics --> Models
    end
```

The benchmark datasets serve as the foundation for the evaluation framework, which measures model performance and provides feedback for further model improvements.

Sources: [fingpt/FinGPT_Benchmark/__init__.py:1-3]()

## 7. Adding New Benchmark Datasets

To extend the benchmark system with new datasets, follow these steps:

1. Add the dataset source to the `DATASETS` list in [fingpt/FinGPT_Benchmark/data/download.py]()
2. Create a benchmark implementation file in the [fingpt/FinGPT_Benchmark/benchmarks/]() directory
3. Implement the necessary processing and evaluation functions
4. Update the benchmark runner to include the new dataset

This modular approach allows for easy extension of the benchmark system as new financial datasets become available.

Sources: [fingpt/FinGPT_Benchmark/data/download.py:5-23]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py](fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fineval.py](fingpt/FinGPT_Benchmark/benchmarks/fineval.py)
- [fingpt/FinGPT_Benchmark/benchmarks/finred.py](fingpt/FinGPT_Benchmark/benchmarks/finred.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](fingpt/FinGPT_Benchmark/benchmarks/fiqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](fingpt/FinGPT_Benchmark/benchmarks/fpb.py)
- [fingpt/FinGPT_Benchmark/benchmarks/headline.py](fingpt/FinGPT_Benchmark/benchmarks/headline.py)
- [fingpt/FinGPT_Benchmark/benchmarks/ner.py](fingpt/FinGPT_Benchmark/benchmarks/ner.py)
- [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py](fingpt/FinGPT_Benchmark/benchmarks/nwgi.py)
- [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](fingpt/FinGPT_Benchmark/benchmarks/tfns.py)

</details>



The FinGPT Evaluation Framework provides a systematic and comprehensive approach for assessing the performance of financial language models across various financial NLP tasks. This framework enables benchmarking of different models, tracking performance improvements, and facilitating the development of specialized financial language models through standardized evaluation protocols.

For information about the specific benchmark datasets used in evaluations, see [Benchmark Datasets](#7.1).

## Overview of the Evaluation Framework

FinGPT's evaluation framework is designed to test language models on a range of financial NLP tasks to assess their capabilities in understanding and generating financial text. The framework follows a consistent structure across different tasks, making it easy to add new benchmarks or compare results across models.

```mermaid
flowchart TD
    subgraph "Evaluation Framework Process"
        DataLoader["Dataset Loading"]
        Preprocessing["Data Preprocessing"]
        ModelInference["Model Inference"]
        MetricCalculation["Metric Calculation"]
        ResultReporting["Result Reporting"]
        
        DataLoader --> Preprocessing
        Preprocessing --> ModelInference
        ModelInference --> MetricCalculation
        MetricCalculation --> ResultReporting
    end
    
    subgraph "Benchmark Tasks"
        SentimentAnalysis["Sentiment Analysis"]
        RelationExtraction["Relation Extraction"]
        NER["Named Entity Recognition"]
        HeadlineClassification["Headline Classification"]
        FinancialEvaluation["Financial Evaluation"]
        ConversationalQA["Conversational QA"]
    end
    
    Preprocessing --> SentimentAnalysis & RelationExtraction & NER & HeadlineClassification & FinancialEvaluation & ConversationalQA
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py](), [fingpt/FinGPT_Benchmark/benchmarks/headline.py](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py](), [fingpt/FinGPT_Benchmark/benchmarks/fineval.py]()

## Evaluation Tasks and Metrics

The evaluation framework includes multiple specialized tasks for financial NLP, each with its own datasets, preprocessing methods, and evaluation metrics:

```mermaid
graph TD
    subgraph "FinGPT Evaluation Tasks"
        direction LR
        
        subgraph "Sentiment Analysis"
            FPB["Financial PhraseBank"]
            FIQA["FiQA-SA"]
            TFNS["Twitter Financial News"]
            NWGI["News with GPT Instructions"]
        end
        
        subgraph "Information Extraction"
            FINRED["Financial Relation Extraction"]
            NER["Financial Named Entity Recognition"]
        end
        
        subgraph "Classification"
            Headline["Financial Headline Analysis"]
        end
        
        subgraph "Domain Knowledge"
            FINEVAL["Financial Evaluation"]
            ConvFinQA["Conversational Financial QA"]
        end
    end
    
    Metrics["Evaluation Metrics"] --> FPB & FIQA & TFNS & NWGI & FINRED & NER & Headline & FINEVAL & ConvFinQA
    
    subgraph "Metrics Types"
        Classification["Classification Metrics: Accuracy, F1 (macro, micro, weighted)"]
        Extraction["Extraction Metrics: Precision, Recall, F1"]
        Domain["Domain-specific Metrics"]
    end
    
    Metrics --> Classification & Extraction & Domain
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](), [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](), [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py](), [fingpt/FinGPT_Benchmark/benchmarks/headline.py](), [fingpt/FinGPT_Benchmark/benchmarks/fineval.py](), [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py]()

### Sentiment Analysis Tasks

Sentiment analysis evaluates a model's ability to determine the sentiment (positive, negative, or neutral) of financial texts. The framework includes multiple sentiment analysis benchmarks:

| Dataset | Description | Metrics | Implementation |
|---------|-------------|---------|----------------|
| Financial PhraseBank | Financial news categorized by sentiment | Accuracy, F1 (macro, micro, weighted) | `test_fpb()` in [fpb.py]() |
| FiQA-SA | Financial sentiment analysis from news and tweets | Accuracy, F1 (macro, micro, weighted) | `test_fiqa()` in [fiqa.py]() |
| Twitter Financial News | Sentiment analysis of financial tweets | Accuracy, F1 (macro, micro, weighted) | `test_tfns()` in [tfns.py]() |
| News with GPT Instructions | Financial news labeled with fine-grained sentiment | Accuracy, F1 (macro, micro, weighted) | `test_nwgi()` in [nwgi.py]() |

For sentiment analysis tasks, the framework uses both standard evaluation approaches and multi-template voting to improve robustness:

```mermaid
flowchart TD
    Text["Financial Text"] --> Templates["Multiple Prompt Templates"]
    Templates --> Model["Language Model"]
    Model --> Predictions["Multiple Predictions"]
    Predictions --> VotingSystem["Voting/Aggregation"]
    VotingSystem --> FinalPrediction["Final Sentiment Prediction"]
    
    subgraph "Sentiment Categories"
        Positive["Positive"]
        Negative["Negative"]
        Neutral["Neutral"]
    end
    
    FinalPrediction --> Positive & Negative & Neutral
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:40-52](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:46-57]()

### Relation Extraction

The Financial Relation Extraction task evaluates a model's ability to identify relationships between entities in financial texts:

```mermaid
flowchart LR
    subgraph "Relation Extraction Process"
        Input["Financial Text"] --> EntityIdentification["Entity Identification"]
        EntityIdentification --> RelationClassification["Relation Classification"]
        RelationClassification --> RelationTriples["Relation Triples (relation, word1, word2)"]
    end
    
    subgraph "Financial Relations"
        OwnershipRelation["owned_by / owner_of"]
        LeadershipRelation["chief_executive_officer / chairperson"]
        OrganizationalRelation["parent_organization / subsidiary"]
        ProductRelation["product_or_material_produced"]
        LocationRelation["headquarters_location"]
    end
    
    RelationTriples --> OwnershipRelation & LeadershipRelation & OrganizationalRelation & ProductRelation & LocationRelation
```

The framework evaluates relation extraction using precision, recall, and F1 score metrics, calculated both for the complete relation triple and for the relation type alone.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/finred.py:16-48](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:93-102]()

### Named Entity Recognition

The Named Entity Recognition task evaluates a model's ability to identify and classify entities in financial texts:

```mermaid
flowchart LR
    subgraph "NER Process"
        Input["Financial Text"] --> Tokenization["Tokenization"]
        Tokenization --> EntityIdentification["Entity Identification"]
        EntityIdentification --> EntityClassification["Entity Classification"]
    end
    
    subgraph "Financial Entities"
        PersonEntity["Person (PER)"]
        OrganizationEntity["Organization (ORG)"]
        LocationEntity["Location (LOC)"]
    end
    
    EntityClassification --> PersonEntity & OrganizationEntity & LocationEntity
```

The framework uses the seqeval library to evaluate NER performance with precision, recall, and F1 score for each entity type and the overall model.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/ner.py:14-21](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:92]()

### Headline Classification

The Financial Headline Classification task evaluates a model's ability to classify financial news headlines:

```mermaid
flowchart LR
    subgraph "Headline Classification Process"
        Input["Financial Headline"] --> BinaryClassification["Binary Classification (Yes/No)"]
        BinaryClassification --> MulticlassMap["Map to Multi-class Categories"]
    end
    
    subgraph "Classification Categories"
        PriceMovement["Price Movement (Up/Down/Stable)"]
        TimeReference["Temporal Reference (Past/Future)"]
        EventType["Event Type (Price/Asset)"]
    end
    
    MulticlassMap --> PriceMovement & TimeReference & EventType
```

The framework evaluates headline classification using both binary accuracy/F1 and multi-class classification reports.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/headline.py:16-26](), [fingpt/FinGPT_Benchmark/benchmarks/headline.py:79-82]()

### Financial Evaluation and QA

For domain knowledge assessment, the framework includes financial evaluation tasks and conversational financial QA:

```mermaid
flowchart TD
    subgraph "Financial Domain Knowledge Evaluation"
        MCQ["Multiple-Choice Questions (FinEval)"]
        ConvQA["Conversational Financial QA"]
    end
    
    MCQ --> MCQParsing["Answer Parsing (A/B/C/D)"]
    MCQParsing --> AccuracyCalculation["Accuracy Calculation"]
    
    ConvQA --> NumericParsing["Numeric Answer Parsing"]
    NumericParsing --> AccuracyCalc["Accuracy Calculation"]
```

For these tasks, the framework evaluates performance using accuracy metrics, with specialized parsing to extract structured answers from model responses.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fineval.py:16-24](), [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py:15-24]()

## Evaluation Process Implementation

The framework implements a consistent evaluation process across all tasks, with task-specific adaptations. The following diagram illustrates the code architecture and data flow:

```mermaid
classDiagram
    class Benchmarker {
        +test_fpb()
        +test_fiqa()
        +test_tfns()
        +test_nwgi()
        +test_headline()
        +test_finred()
        +test_ner()
        +test_fineval()
        +test_convfinqa()
    }
    
    class DataLoader {
        +load_dataset()
        +load_from_disk()
    }
    
    class Preprocessor {
        +format_example()
        +add_instructions()
        +test_mapping()
    }
    
    class ModelRunner {
        +tokenizer()
        +generate()
        +decode()
    }
    
    class MetricsCalculator {
        +accuracy_score()
        +f1_score()
        +classification_report()
    }
    
    Benchmarker --> DataLoader
    Benchmarker --> Preprocessor
    Benchmarker --> ModelRunner
    Benchmarker --> MetricsCalculator
```

Each benchmark task follows these implementation steps:

1. **Dataset Loading**: Load the appropriate dataset using Hugging Face's `load_dataset` or `load_from_disk`
2. **Data Preprocessing**: Format examples with instructions and inputs
3. **Model Inference**: Tokenize inputs, run model inference, and decode outputs
4. **Output Parsing**: Extract structured answers from model responses
5. **Metric Calculation**: Compute task-specific evaluation metrics
6. **Result Reporting**: Output and store evaluation results

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:53-104](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:59-110](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:104-149]()

## Multi-template Testing

The framework incorporates a multi-template testing approach to improve robustness of evaluations, particularly for sentiment analysis tasks:

```mermaid
flowchart TD
    Input["Input Text"] --> Template1["Template 1: What is the sentiment of this {type}?"]
    Input --> Template2["Template 2: How would you describe the sentiment of this {type}?"]
    Input --> Template3["Template 3: Please analyze the sentiment of this {type}."]
    Input --> TemplateN["Template N: ..."]
    
    Template1 & Template2 & Template3 & TemplateN --> Model["Language Model"]
    
    Model --> Output1["Prediction 1"]
    Model --> Output2["Prediction 2"]
    Model --> Output3["Prediction 3"]
    Model --> OutputN["Prediction N"]
    
    Output1 & Output2 & Output3 & OutputN --> VotingMechanism["Voting Mechanism"]
    
    VotingMechanism --> FinalPrediction["Final Prediction"]
```

The multi-template testing approach loads templates from a file (`sentiment_templates.txt`) and runs the model on each template variation. This provides more robust evaluations by reducing sensitivity to prompt phrasing.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:20-21](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:15-16](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:107-167](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:113-175]()

## Performance Metrics and Benchmarking

The evaluation framework calculates the following metrics for comprehensive model assessment:

| Task Type | Primary Metrics | Additional Metrics |
|-----------|----------------|-------------------|
| Sentiment Analysis | Weighted F1 | Accuracy, Macro F1, Micro F1 |
| Relation Extraction | Precision, Recall, F1 | Entity-only metrics, Relation-only metrics |
| Named Entity Recognition | Entity-level F1 | Per-entity type metrics |
| Headline Classification | Binary F1 | Multi-class classification report |
| Financial Evaluation | Accuracy | - |
| Conversational QA | Accuracy | - |

This comprehensive set of metrics allows for detailed performance analysis and comparison across models.

The framework has been used to benchmark various open-source LLMs including:

| Model | FPB | FiQA-SA | TFNS | NWGI |
|-------|-----|---------|------|------|
| Llama2 | 0.863 | 0.871 | 0.896 | 0.649 |
| Falcon | 0.846 | 0.840 | 0.893 | 0.636 |
| MPT | 0.872 | 0.863 | 0.907 | 0.640 |
| Bloom | 0.810 | 0.771 | 0.840 | 0.573 |
| ChatGLM2 | 0.850 | 0.864 | 0.859 | 0.619 |
| Qwen | 0.854 | 0.867 | 0.883 | 0.638 |
| InternLM | 0.709 | 0.679 | 0.729 | 0.498 |

Sources: [README.md:212-217]()

## Using the Evaluation Framework

To use the evaluation framework, you'll need to:

1. Set up the required datasets in the appropriate directory structure
2. Import the benchmark functions for the tasks you want to evaluate
3. Create an instance of your model and tokenizer
4. Run the evaluation functions with appropriate parameters
5. Analyze the returned results dataframe

The framework outputs both detailed per-example results and aggregated metrics for each task.

## Extending the Framework

The evaluation framework is designed to be extensible for new tasks, datasets, and models. Common patterns are abstracted into utility functions to facilitate adding new benchmark tasks:

1. Task-specific data loading and preprocessing
2. Standardized input formatting and instruction templating
3. Output parsing to extract structured answers
4. Metric calculation and reporting

By following these patterns, new benchmark tasks can be added consistently while maintaining compatibility with the existing framework.

## Conclusion

The FinGPT Evaluation Framework provides a comprehensive system for assessing financial language models across diverse tasks relevant to financial NLP. By standardizing the evaluation process and metrics, it enables fair comparison between models and tracking of performance improvements. The framework's extensibility allows it to grow with the evolving needs of financial NLP research and applications.

---

# Page: Developer's Guide

# Developer's Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide provides detailed technical information for developers who want to understand, modify, or contribute to the FinGPT codebase. It covers repository structure, development workflow, component architecture, and extension guidelines. 

For information about using FinGPT as an end user, see [Installation and Setup](#1.3). For specific components, refer to [FinGPT Sentiment Analysis](#3), [FinGPT Forecaster](#4), [Financial Report Analysis](#5), [FinGPT RAG](#6), or [FinGPT Benchmark](#7).

## Repository Structure

### Directory Organization

```mermaid
graph TD
    Root["Root Directory"] --> Setup["setup.py: Package configuration"]
    Root --> Requirements["requirements.txt: Primary dependencies"]
    Root --> License["LICENSE: MIT License"]
    Root --> Readme["README.md: Documentation"]
    Root --> Fingpt["fingpt/: Main code directory"]
    
    Fingpt --> SentimentDir["FinGPT_Sentiment_Analysis_v3/: Models and training"]
    Fingpt --> ForecasterDir["FinGPT_Forecaster/: Prediction system"]
    Fingpt --> RAGDir["FinGPT_RAG/: Retrieval augmentation"]
    Fingpt --> BenchmarkDir["FinGPT_Benchmark/: Evaluation framework"]
    Fingpt --> ReportsDir["FinancialReportAnalysis/: RAPTOR system"]
```

Sources: [README.md:75-102](), [setup.py:11-38]()

The repository follows a modular structure where each major functionality is contained in its own directory. The root directory contains configuration files, while the `fingpt/` directory holds all component implementations.

### Key Configuration Files

| File | Purpose |
|------|---------|
| `setup.py` | Python package configuration with metadata and dependencies |
| `requirements.txt` | Core dependencies (numpy, pandas, etc.) |
| `LICENSE` | MIT license governing usage and distribution |
| `README.md` | Project documentation and usage examples |

Sources: [setup.py:11-38](), [requirements.txt:1-10](), [LICENSE:1-21]()

## Development Environment Setup

### Prerequisites

- Python 3.6 or higher (3.8 recommended)
- Git version control
- CUDA-compatible GPU for training (not strictly required but highly recommended)
- For component-specific requirements, check the respective component directories

Sources: [setup.py:30-37](), [README.md:8]()

### Installation for Development

1. Clone the repository:
```bash
git clone https://github.com/AI4Finance-Foundation/FinGPT.git
cd FinGPT
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install in development mode:
```bash
pip install -e .
```

This installs FinGPT in editable mode, allowing code changes without reinstallation.

4. Install component-specific dependencies:
```bash
# For sentiment analysis
pip install transformers accelerate bitsandbytes datasets
# For forecaster
pip install torch pandas yfinance
```

Sources: [setup.py:11-37](), [requirements.txt:1-10]()

## Code Architecture

### FinGPT Layer Architecture

```mermaid
graph TD
    subgraph "FinGPT Framework Layers"
        DataSourceLayer["DataSourceLayer: Real-time collection"] --> 
        DataEngLayer["DataEngineering: Preprocessing"] -->
        LLMsLayer["LLMs: LoRA fine-tuning"] -->
        TaskLayer["Task: Benchmarking"] -->
        AppLayer["Application: User interfaces"]
    end
    
    subgraph "Code to Layer Mapping"
        DataCollectors["News API, Yahoo Finance"] -.-> DataSourceLayer
        Preprocessors["Tokenizers, Vectorizers"] -.-> DataEngLayer
        ModelAdapters["model_adapters.py"] -.-> LLMsLayer
        BenchmarkModule["benchmark.py"] -.-> TaskLayer
        UIComponents["gradio interfaces"] -.-> AppLayer
    end
```

Sources: [README.md:164-169](), [README.md:171-175]()

The five-layer architecture separates concerns from data acquisition to end-user applications, allowing modular development and optimization of each layer independently.

### Model Training Pipeline

```mermaid
flowchart TD
    subgraph "FinGPT Training Pipeline"
        DataCollection["data_collection.py: Raw data"] --> 
        Preprocessing["preprocessing.py: Clean text"] --> 
        Tokenization["tokenizer.py: Convert to tokens"] -->
        Instruction["instruction_template.py: Format prompts"] -->
        LoRATraining["train_lora.py: Fine-tuning"] -->
        Evaluation["evaluation.py: Performance metrics"] -->
        ModelExport["export_model.py: Save adapter weights"]
    end
    
    subgraph "Supporting Components"
        Config["config.py: Hyperparameters"] -.-> LoRATraining
        BaseModel["base_model_loader.py: Load foundation model"] -.-> LoRATraining
        PEFTLib["PEFT library functions"] -.-> LoRATraining
    end
```

Sources: [README.md:150-152](), [README.md:100-101]()

This pipeline represents the typical workflow for fine-tuning models in FinGPT. The Low-Rank Adaptation (LoRA) technique is central to the repository's approach as it enables efficient fine-tuning with minimal hardware requirements.

## Component Implementation Details

### FinGPT Sentiment Analysis (v3)

```mermaid
graph TD
    subgraph "SentimentAnalysis_Components"
        DataModule["data_module.py: Dataset handling"] -->
        ModelTraining["training_8bit/train_Llama2_13B.py: Main training script"]
        ModelTraining -->
        ModelInference["inference.py: Prediction logic"] -->
        BenchmarkEval["benchmark/benchmarks.py: Evaluation"]
        
        Tokenizer["tokenization_utils.py"] -.-> DataModule
        Config["training_config.py"] -.-> ModelTraining
        Quantization["quantization.py: 8-bit or 4-bit"] -.-> ModelTraining
    end
```

Sources: [README.md:75-102](), [README.md:87-91]()

The sentiment analysis component implements fine-tuned models for financial sentiment classification. It supports different model variants with performance optimizations:

- FinGPT v3.3: Llama2-13B base, optimized for RTX 3090 (8-bit precision)
- FinGPT v3.2: Llama2-7B base
- FinGPT v3.1: ChatGLM2-6B base

For 8-bit training, the system uses `bitsandbytes` library with LoRA adapters to make training possible on consumer GPUs.

Sources: [README.md:87-97]()

### FinGPT Forecaster

```mermaid
graph TD
    subgraph "Forecaster_Architecture"
        InputHandler["ticker_input.py: Symbol processing"] -->
        NewsRetriever["news_retriever.py: Historical news"] -->
        DataFormatter["data_formatter.py: Context preparation"] -->
        LLMPredictor["prediction_engine.py: LLM interface"] -->
        OutputFormatter["output_formatter.py: Result processing"]
    end
    
    subgraph "Data_Sources"
        YFinance["YFinance API"] -.-> NewsRetriever
        FinancialsAPI["Financials API"] -.-> DataFormatter
    end
    
    subgraph "Model_Components"
        Llama2Adapter["llama2_adapter.py"] -.-> LLMPredictor
        PromptTemplate["prompt_templates.py"] -.-> LLMPredictor
        LoRAWeights["fingpt-forecaster_dow30_llama2-7b_lora"] -.-> LLMPredictor
    end
```

Sources: [README.md:51-68](), [README.md:31-32]()

The Forecaster component predicts stock price movements by analyzing financial news and market data. It takes ticker symbols, date ranges, and configuration parameters as input and provides predictions with supporting analysis as output.

Key features include:
- Historical news retrieval for specified time periods
- Optional inclusion of financial fundamentals
- Structured prediction output with reasoning
- Support for Dow 30 companies with specialized model

Sources: [README.md:52-68]()

### FinGPT RAG System

```mermaid
graph TD
    subgraph "RAG_Implementation"
        Query["query_processor.py: Parse input"] -->
        Retriever["document_retriever.py: Find relevant docs"] -->
        ContextBuilder["context_builder.py: Prepare context"] -->
        Generator["llm_generator.py: Generate response"] -->
        ResponseProcessor["response_processor.py: Format output"]
    end
    
    subgraph "Knowledge_Base"
        Embeddings["embeddings_store.py"] -.-> Retriever
        VectorDB["vector_database.py"] -.-> Retriever
        DocumentStore["document_store.py"] -.-> Retriever
    end
    
    subgraph "LLM_Integration"
        ModelLoader["model_loader.py"] -.-> Generator
        PromptManager["prompt_manager.py"] -.-> Generator
    end
```

Sources: [README.md:177-181]()

The RAG system enhances LLM responses by retrieving relevant financial information before generation. This approach improves factual accuracy and up-to-date information in model outputs.

The implementation leverages vector databases for efficient similarity search of financial documents, news articles, and other reference materials.

### Benchmark Framework

```mermaid
graph TD
    subgraph "Benchmark_System"
        DataLoader["dataset_loader.py: Load financial datasets"] -->
        TaskFormatter["task_formatter.py: Format instructions"] -->
        ModelRunner["model_runner.py: Run inference"] -->
        MetricsCalculator["metrics_calculator.py: Compute scores"] -->
        ResultsAggregator["results_aggregator.py: Compile results"]
    end
    
    subgraph "Datasets"
        FPB["Financial Phrasebank"] -.-> DataLoader
        FiQA["FiQA-SA"] -.-> DataLoader
        TFNS["Twitter Financial News Sentiment"] -.-> DataLoader
        NWGI["News with GPT Instructions"] -.-> DataLoader
    end
    
    subgraph "Model_Registry"
        ModelRegistry["model_registry.py: Available models"] -.-> ModelRunner
        Llama2["llama2_adapter.py"] -.-> ModelRegistry
        Falcon["falcon_adapter.py"] -.-> ModelRegistry
        MPT["mpt_adapter.py"] -.-> ModelRegistry
        Bloom["bloom_adapter.py"] -.-> ModelRegistry
        ChatGLM2["chatglm2_adapter.py"] -.-> ModelRegistry
        Qwen["qwen_adapter.py"] -.-> ModelRegistry
    end
```

Sources: [README.md:109-138](), [README.md:211-217]()

The benchmark framework evaluates financial LLMs across multiple tasks and datasets. It standardizes the evaluation process with consistent metrics and allows fair comparison between models.

Key features:
- Support for multiple financial tasks (sentiment, relation extraction, etc.)
- Standardized instruction templates for each task
- Performance metrics calculation (F1, accuracy)
- Comparison of different base models and fine-tuning methods

Sources: [README.md:111-118](), [README.md:211-217]()

## Contributing to FinGPT

### Contribution Workflow

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a feature branch from `master`
4. Make changes following coding standards
5. Add tests for new functionality
6. Commit with descriptive messages
7. Push to your fork
8. Submit a pull request to the main repository

Sources: [README.md:219-221]()

### Code Style Guidelines

- Follow PEP 8 style guidelines for Python code
- Use meaningful variable and function names
- Add docstrings to all functions, classes, and modules
- Keep functions focused on a single responsibility
- Use type hints where appropriate

### Documentation Requirements

For new components or significant changes:
1. Update the component README with usage examples
2. Add docstrings to all public functions and classes
3. If adding a new model, include benchmark results
4. For major features, add a tutorial notebook

## Extending FinGPT

### Adding a New Base Model

To integrate a new base LLM into FinGPT:

1. Create an adapter class for the model that implements the standard interface
2. Add model configuration parameters
3. Implement LoRA fine-tuning support
4. Add the model to the benchmark framework
5. Document performance and resource requirements

Example adapter structure:
```python
class NewModelAdapter:
    def __init__(self, model_name, config):
        # Initialize model
        
    def prepare_for_training(self):
        # Setup for LoRA training
        
    def forward(self, inputs):
        # Model inference
        
    def save_adapter(self, path):
        # Save LoRA weights
```

Sources: [README.md:198-209](), [README.md:211-217]()

### Creating a New Task

To add a new financial NLP task:

1. Define the task specification and instruction templates
2. Prepare training and evaluation datasets
3. Implement evaluation metrics
4. Create fine-tuning script for the task
5. Add the task to the benchmark framework

Example instruction template structure:
```python
task_templates = {
    "new_task": {
        "instruction": "Perform financial task X on the following text: {input}",
        "input_formatter": lambda x: x["text"],
        "output_formatter": lambda x: process_output(x),
        "metrics": ["accuracy", "f1"]
    }
}
```

Sources: [README.md:121-137]()

### Implementing a Custom Application

To build a custom application using FinGPT components:

1. Select the appropriate FinGPT component(s)
2. Load the required model(s) and adapters
3. Implement the application-specific logic
4. Create an interface (API, web UI, etc.)
5. Document the application and its requirements

```python
# Example application structure
from fingpt.sentiment import SentimentAnalyzer
from fingpt.rag import RAGEnhancer

class FinancialAssistant:
    def __init__(self, sentiment_model, rag_config):
        self.sentiment_analyzer = SentimentAnalyzer(sentiment_model)
        self.rag_enhancer = RAGEnhancer(rag_config)
        
    def process_query(self, query):
        # Application logic
```

Sources: [README.md:51-68]()

## Testing and Optimization

### Benchmarking Models

All models should be evaluated using the FinGPT benchmark framework. The standard benchmark process includes:

1. Run the model on all standard datasets:
   - Financial Phrasebank (FPB)
   - FiQA Sentiment Analysis
   - Twitter Financial News Sentiment (TFNS)
   - News with GPT Instructions (NWGI)

2. Calculate and report performance metrics:
   - Weighted F1 score
   - Accuracy
   - Execution time
   - Resource usage

Sources: [README.md:85-97]()

### Resource Optimization

For efficient deployment on limited hardware:

1. Use 8-bit quantization for inference:
   ```python
   from bitsandbytes.nn import Linear8bitLt
   # Replace linear layers with 8-bit versions
   ```

2. Use LoRA adapters instead of full fine-tuning:
   ```python
   from peft import get_peft_model, LoraConfig
   config = LoraConfig(r=16, lora_alpha=32, target_modules=["q_proj", "v_proj"])
   model = get_peft_model(base_model, config)
   ```

3. Implement gradient checkpointing for training:
   ```python
   model.gradient_checkpointing_enable()
   ```

4. Use Flash Attention if available:
   ```python
   # Enable in model config
   config.use_flash_attention = True
   ```

Sources: [README.md:90-93]()

## Troubleshooting Common Issues

### Memory Errors During Training

If encountering CUDA out of memory errors:

1. Reduce batch size in training configuration
2. Implement gradient accumulation:
   ```python
   # In training loop
   loss = loss / gradient_accumulation_steps
   loss.backward()
   if (step + 1) % gradient_accumulation_steps == 0:
       optimizer.step()
       optimizer.zero_grad()
   ```
3. Use mixed precision training:
   ```python
   from torch.cuda.amp import autocast, GradScaler
   scaler = GradScaler()
   with autocast():
       outputs = model(inputs)
   ```
4. Try QLoRA (4-bit quantization with LoRA):
   ```python
   from peft import prepare_model_for_kbit_training
   model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
   ```

Sources: [README.md:90-91](), [README.md:92-93]()

### Model Performance Issues

If the model shows poor performance:

1. Check the instruction templates for consistency
2. Verify dataset quality and preprocessing
3. Adjust LoRA parameters (rank, alpha, dropout)
4. Try a different base model
5. Monitor training loss curves for signs of overfitting
6. Increase training data size or quality

## Conclusion

This developer's guide provides the technical foundation for understanding and extending the FinGPT codebase. By following the outlined architecture and best practices, developers can contribute effectively to the project or create custom applications using FinGPT components.

For implementation-specific details of each component, refer to the respective wiki pages and README files in the component directories.

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py](fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fineval.py](fingpt/FinGPT_Benchmark/benchmarks/fineval.py)
- [fingpt/FinGPT_Benchmark/benchmarks/finred.py](fingpt/FinGPT_Benchmark/benchmarks/finred.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](fingpt/FinGPT_Benchmark/benchmarks/fiqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](fingpt/FinGPT_Benchmark/benchmarks/fpb.py)
- [fingpt/FinGPT_Benchmark/benchmarks/headline.py](fingpt/FinGPT_Benchmark/benchmarks/headline.py)
- [fingpt/FinGPT_Benchmark/benchmarks/ner.py](fingpt/FinGPT_Benchmark/benchmarks/ner.py)
- [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py](fingpt/FinGPT_Benchmark/benchmarks/nwgi.py)
- [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](fingpt/FinGPT_Benchmark/benchmarks/tfns.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of the FinGPT repository structure, explaining how the codebase is organized and how different components relate to each other. For information about the high-level architecture and design philosophy, see [Architecture](#1.1). For details on specific components, refer to their respective documentation pages.

## Repository Overview

FinGPT is organized as a Python package with a modular structure that aligns with its five-layer framework (Data Source, Data Engineering, LLMs, Task, and Application layers). This organization facilitates collaboration, maintenance, and extension of the project.

### High-Level Directory Structure

```mermaid
graph TD
    RepoRoot["FinGPT Repository"] --> README["README.md"]
    RepoRoot --> Setup["setup.py"]
    RepoRoot --> License["LICENSE"]
    RepoRoot --> Requirements["requirements.txt"]
    RepoRoot --> GitIgnore[".gitignore"]
    RepoRoot --> FingptPkg["fingpt/"]
    
    FingptPkg --> SentimentAnalysis["FinGPT_Sentiment_Analysis_v3/"]
    FingptPkg --> Forecaster["FinGPT_Forecaster/"]
    FingptPkg --> RAG["FinGPT_RAG/"]
    FingptPkg --> Benchmark["FinGPT_Benchmark/"]
    FingptPkg --> ReportAnalysis["FinancialReportAnalysis/"]
```

Sources: [README.md:5-383](). [setup.py:1-38]()

## Top-Level Files

The repository root contains several key files:

| File | Description |
|------|-------------|
| `README.md` | Main documentation file with project overview, features, and usage instructions |
| `setup.py` | Package configuration for installation via pip |
| `LICENSE` | MIT License file that governs the use and distribution of the code |
| `requirements.txt` | Lists core project dependencies |
| `.gitignore` | Specifies files to be excluded from version control |

Sources: [README.md:5-383](). [setup.py:1-38](). [LICENSE:1-22](). [requirements.txt:1-11](). [.gitignore:1-142]()

## Core Package Structure

The main functionality is contained within the `fingpt` directory, which is organized into several major components:

### Framework to Code Mapping

The following diagram illustrates how FinGPT's five-layer framework maps to specific code components:

```mermaid
graph TD
    subgraph "Five-Layer Framework"
        DataSource["Data Source Layer"]
        DataEngineering["Data Engineering Layer"]
        LLMs["LLMs Layer"]
        TaskLayer["Task Layer"]
        ApplicationLayer["Application Layer"]
    end
    
    subgraph "Code Components"
        FinNLP["FinNLP Data Sources"]
        DataProcessors["Data Processing Modules"]
        ModelAdapters["Model Fine-tuning"]
        BenchmarkModules["Benchmark Modules"]
        Applications["Application Implementations"]
    end
    
    DataSource --> FinNLP
    DataEngineering --> DataProcessors
    LLMs --> ModelAdapters
    TaskLayer --> BenchmarkModules
    ApplicationLayer --> Applications
    
    FinNLP -.-> ExternalRepo["AI4Finance-Foundation/FinNLP"]
    DataProcessors -.-> ProcessingCode["Component-specific data processors"]
    ModelAdapters -.-> ModelCode["Fine-tuning code in component directories"]
    BenchmarkModules -.-> BenchmarkDir["fingpt/FinGPT_Benchmark/"]
    Applications -.-> AppComponents["FinGPT_Forecaster/, FinGPT_RAG/, etc."]
```

Sources: [README.md:164-187]()

### Main Components

1. **FinGPT_Sentiment_Analysis_v3**: Implementation of financial sentiment analysis models
2. **FinGPT_Forecaster**: Stock price prediction system that combines market news with historical data
3. **FinGPT_RAG**: Retrieval Augmented Generation system for enhancing LLM responses with financial knowledge
4. **FinGPT_Benchmark**: Comprehensive benchmarking framework for evaluating financial language models
5. **FinancialReportAnalysis**: RAPTOR system for analyzing financial reports and generating insights

Sources: [README.md:31-104](), [README.md:177-187]()

## Benchmark Component Structure

The Benchmark component (`fingpt/FinGPT_Benchmark/`) provides standardized evaluation for financial language models across various tasks.

### Benchmark Directory Structure

```mermaid
graph TD
    BenchmarkRoot["fingpt/FinGPT_Benchmark/"] --> BenchmarkData["data/"]
    BenchmarkRoot --> BenchmarkScripts["benchmarks/"]
    BenchmarkRoot --> Utils["utils.py"]
    
    BenchmarkScripts --> SentimentScripts["Sentiment Analysis Scripts"]
    BenchmarkScripts --> ExtractionScripts["Information Extraction Scripts"]
    BenchmarkScripts --> OtherTasks["Other Task Scripts"]
    
    SentimentScripts --> FPB["fpb.py"]
    SentimentScripts --> FiQA["fiqa.py"]
    SentimentScripts --> TFNS["tfns.py"]
    SentimentScripts --> NWGI["nwgi.py"]
    
    ExtractionScripts --> NER["ner.py"]
    ExtractionScripts --> FinRed["finred.py"]
    
    OtherTasks --> FinEval["fineval.py"]
    OtherTasks --> Headline["headline.py"]
    OtherTasks --> ConvFinQA["convfinqa.py"]
    
    BenchmarkData --> DataFPB["financial_phrasebank-sentences_50agree/"]
    BenchmarkData --> DataFiQA["fiqa-2018/"]
    BenchmarkData --> DataTFNS["twitter-financial-news-sentiment/"]
    BenchmarkData --> DataNWGI["news_with_gpt_instructions/"]
    BenchmarkData --> DataOther["Other datasets..."]
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:1-168](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:1-176](), [fingpt/FinGPT_Benchmark/benchmarks/tfns.py:1-83](), [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py:1-87](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:1-94](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:1-150](), [fingpt/FinGPT_Benchmark/benchmarks/fineval.py:1-72](), [fingpt/FinGPT_Benchmark/benchmarks/headline.py:1-84](), [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py:1-75]()

### Benchmark Tasks

The Benchmark component includes evaluation scripts for various financial NLP tasks:

#### 1. Sentiment Analysis
- `fpb.py`: Financial Phrasebank sentiment classification (3-class)
- `fiqa.py`: FiQA Sentiment Analysis for financial news and tweets
- `tfns.py`: Twitter Financial News Sentiment analysis
- `nwgi.py`: News with GPT Instructions sentiment classification

Each sentiment analysis script follows a similar structure:
- Loading dataset using `load_from_disk` or `load_dataset`
- Preprocessing text and labels
- Using a format template for prompts
- Evaluating model outputs with metrics like accuracy and F1 score

#### 2. Information Extraction
- `ner.py`: Named Entity Recognition for financial entities (person, organization, location)
- `finred.py`: Financial Relation Extraction for 29 relation types including ownership, management, and business relationships

#### 3. Other Financial Tasks
- `headline.py`: Financial Headlines Classification to identify price movement information
- `fineval.py`: Chinese Financial Multiple-Choice Questions
- `convfinqa.py`: Conversational Financial Question Answering

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:1-168](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:1-176](), [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py:1-87](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:1-94](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:1-150](), [README.md:110-149]()

## Common Data Flow Patterns

The following diagram illustrates how data typically flows through different components in the FinGPT codebase:

```mermaid
flowchart LR
    subgraph "Data Loading"
        LoadData["load_from_disk()"]
        LoadDataHF["load_dataset()"]
    end
    
    subgraph "Data Processing"
        Preprocess["Data Preprocessing"]
        FormatPrompt["Format Prompt Templates"]
        Tokenize["Tokenization"]
    end
    
    subgraph "Model Inference"
        Generate["model.generate()"]
        Decode["tokenizer.decode()"]
        PostProcess["Process Output Text"]
    end
    
    subgraph "Evaluation"
        MetricsCalc["Calculate Metrics"]
        AccuracyF1["Accuracy & F1 Score"]
        Report["Classification Report"]
    end
    
    LoadData --> Preprocess
    LoadDataHF --> Preprocess
    Preprocess --> FormatPrompt
    FormatPrompt --> Tokenize
    Tokenize --> Generate
    Generate --> Decode
    Decode --> PostProcess
    PostProcess --> MetricsCalc
    MetricsCalc --> AccuracyF1
    MetricsCalc --> Report
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:53-104](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:59-110](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:54-94]()

## Package Installation and Configuration

FinGPT is designed to be installable as a Python package with well-defined dependencies.

### Setup Configuration

The `setup.py` file configures the package for installation via pip:

```python
# Key configuration in setup.py
setup(
    name="FinGPT",
    version="0.0.1",
    author="Bruce Yang",
    url="https://github.com/AI4Finance-Foundation/FinGPT",
    license="MIT",
    packages=find_packages(),
    install_requires=REQUIRES,
    python_requires=">=3.6",
)
```

Core dependencies in `requirements.txt` include:
- Data handling: numpy, pandas
- Packaging: setuptools, wheel
- Financial data: tushare

Sources: [setup.py:1-38](), [requirements.txt:1-11]()

## Development Configuration

### Version Control

The `.gitignore` file specifies files and directories to exclude from version control:

- Python compilation artifacts (`__pycache__/`, `*.py[cod]`)
- Distribution and packaging directories (`build/`, `dist/`, `*.egg-info/`)
- Testing artifacts (`.coverage`, `htmlcov/`)
- Environment directories (`env/`, `venv/`)
- Component-specific files:
  - Job scripts (`fingpt/FinGPT_sentiment/instruct-FinGPT/run.sh`)
  - Checkpoints (`fingpt/FinGPT_sentiment/instruct-FinGPT/checkpoints`)
  - Benchmark data (`fingpt/FinGPT_Benchmark/data/*/**`)

Sources: [.gitignore:1-142]()

### Licensing

FinGPT is released under the MIT License, which permits use, modification, and distribution with proper attribution.

Sources: [LICENSE:1-22](), [README.md:379-384]()

## Conclusion

The FinGPT repository follows a modular structure that aligns with its five-layer framework. Each component is designed to be relatively independent but integrates within the overall ecosystem. The Benchmark component provides a standardized evaluation framework for financial language models, with scripts for various tasks and datasets for comprehensive assessment.

For more detailed information about specific components, refer to their respective wiki pages.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document outlines the guidelines for contributing to the FinGPT project. It provides information on how to contribute code, documentation, and other resources to help improve the FinGPT ecosystem. It covers the contribution workflow, code standards, pull request procedures, and development best practices.

For information about the repository structure, see [Repository Structure](#8.1).

Sources: [README.md:1-383]()

## Project Overview

FinGPT is an open-source project focused on developing financial large language models. The project follows a five-layer framework comprising Data Source, Data Engineering, LLMs, Task, and Application layers. Before contributing, it's essential to understand how your contribution fits into this architecture.

```mermaid
flowchart TD
    subgraph "FinGPT Contribution Areas"
        DS["Data Source Layer"] --> DE["Data Engineering Layer"]
        DE --> LLM["LLMs Layer"]
        LLM --> TL["Task Layer"]
        TL --> AL["Application Layer"]
    end

    subgraph "Key Components"
        SA["FinGPT Sentiment Analysis"] -.-> TL
        FC["FinGPT Forecaster"] -.-> AL
        RAG["FinGPT RAG"] -.-> LLM & TL
        BM["FinGPT Benchmark"] -.-> TL
        FRA["Financial Report Analysis"] -.-> AL
    end
```

Sources: [README.md:164-169](), [README.md:172-175]()

## Getting Started

### Prerequisites

Before contributing to FinGPT, ensure you have the following installed:

- Python 3.6 or higher
- Git
- Required dependencies

### Setting Up Your Development Environment

1. **Fork the Repository**: Start by forking the [FinGPT repository](https://github.com/AI4Finance-Foundation/FinGPT) to your GitHub account.

2. **Clone Your Fork**:
   ```bash
   git clone https://github.com/YOUR-USERNAME/FinGPT.git
   cd FinGPT
   ```

3. **Install Dependencies**:
   ```bash
   pip install -e .
   ```

This will install all required dependencies listed in the requirements.txt file.

Sources: [setup.py:1-38](), [requirements.txt:1-10]()

## Contribution Workflow

```mermaid
flowchart LR
    subgraph "Contribution Process"
        direction LR
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Make Changes"]
        C --> D["Run Tests"]
        D --> E["Submit PR"]
        E --> F["Address Reviews"]
        F --> G["Merge"]
    end
```

### 1. Identify an Issue

- Check the [GitHub issues page](https://github.com/AI4Finance-Foundation/FinGPT/issues) for existing issues.
- If you have a new idea, create a new issue first to discuss it with maintainers.

### 2. Create a Branch

Create a new branch for your contributions. Use a descriptive name related to the issue you're addressing:

```bash
git checkout -b feature/your-feature-name
```

For bug fixes:
```bash
git checkout -b fix/bug-description
```

### 3. Make Changes

Implement your changes following the coding standards described below.

### 4. Test Your Changes

Ensure your changes don't break existing functionality. Add appropriate tests for new features.

### 5. Submit a Pull Request

When you're ready to submit your changes:

```bash
git push origin your-branch-name
```

Then create a pull request through the GitHub interface.

Sources: [README.md:219-222]()

## Code Standards and Guidelines

### Coding Style

FinGPT follows standard Python coding conventions:

- Follow PEP 8 style guidelines
- Use 4 spaces for indentation (not tabs)
- Use meaningful variable and function names
- Keep lines to a maximum of 100 characters

### Documentation Standards

- Add docstrings to all functions, classes, and methods
- Use descriptive comments for complex code sections
- Update README files when adding new features
- Include examples where applicable

### Directory Structure Guidelines

When adding new components, follow the existing directory structure:

```mermaid
flowchart TD
    subgraph "FinGPT Repository Structure"
        Root["FinGPT Root"] --> Fingpt["fingpt/"]
        Root --> Docs["docs/"]
        Root --> Setup["setup.py"]
        Root --> Readme["README.md"]
        Root --> Requirements["requirements.txt"]
        
        Fingpt --> SentimentAnalysis["FinGPT_Sentiment_Analysis_v3/"]
        Fingpt --> Forecaster["FinGPT_Forecaster/"]
        Fingpt --> RAG["FinGPT_RAG/"]
        Fingpt --> Benchmark["FinGPT_Benchmark/"]
        Fingpt --> ReportAnalysis["FinancialReportAnalysis/"]
    end
```

When adding new modules, follow the established patterns in the repository.

Sources: [README.md:31-37](), [README.md:75-101](), [README.md:177-194]()

## Pull Request Process

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant M as "Maintainer"
    participant R as "Repository"
    
    C->>C: Create Branch
    C->>C: Implement Changes
    C->>C: Run Tests
    C->>R: Submit Pull Request
    R->>M: Notification
    M->>R: Review PR
    
    alt Requires Changes
        M->>C: Request Changes
        C->>C: Make Revisions
        C->>R: Update PR
        R->>M: Review Updates
    else Approved
        M->>R: Approve PR
        M->>R: Merge Changes
    end
```

### Pull Request Requirements

1. **Title and Description**: 
   - Use a clear, descriptive title
   - Reference the issue number in the description
   - Explain what changes were made and why

2. **Code Quality**:
   - PR must pass all automated tests
   - Code must follow the project's style guidelines
   - No unrelated changes in the same PR

3. **Documentation**:
   - Include appropriate documentation updates
   - Add any necessary comments to the code

### Review Process

1. Maintainers will review your PR for:
   - Code quality and correctness
   - Test coverage
   - Documentation completeness
   - Adherence to project guidelines

2. You may be asked to make changes before your PR is accepted.

3. Once approved, a maintainer will merge your contribution.

Sources: [README.md:219-222]()

## Model and Data Contributions

When contributing new models or datasets:

### Model Contributions

- Ensure reproducibility by providing training scripts
- Include model evaluation results
- Document any dependencies or specific requirements
- Follow the naming conventions used in existing models

### Dataset Contributions

- Provide clear documentation about the dataset source
- Include preprocessing scripts if applicable
- Ensure data handling complies with relevant regulations
- Document any licensing restrictions

```mermaid
flowchart TD
    subgraph "Model Contribution Process"
        M1["Implement Model"] --> M2["Create Training Scripts"]
        M2 --> M3["Evaluate on Benchmarks"]
        M3 --> M4["Document Performance"]
        M4 --> M5["Submit PR"]
    end
    
    subgraph "Dataset Contribution Process"
        D1["Gather Data"] --> D2["Create Processing Scripts"]
        D2 --> D3["Document Sources & License"]
        D3 --> D4["Submit PR"]
    end
```

Sources: [README.md:110-148]()

## Communication Guidelines

### Issue Discussions

- Be respectful and professional in all communications
- Provide detailed information when reporting bugs
- Use labels appropriately to categorize issues

### Community Interaction

- Help others when you can
- Be open to feedback and suggestions
- Acknowledge others' contributions

## License Information

FinGPT is released under the MIT License. By contributing to FinGPT, you agree that your contributions will be licensed under the same license.

Key points of the MIT License:
- You can use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software
- You must include the copyright notice and permission notice in all copies
- The software is provided "as is" without warranty

Note: The project includes a disclaimer that nothing in the repository constitutes financial advice, and the code is shared for academic purposes only.

Sources: [LICENSE:1-22](), [README.md:379-384]()

## Reporting Security Issues

For security issues, please do not open a public GitHub issue. Instead, contact the maintainers directly through private channels.

## Additional Resources

- [FinGPT GitHub Repository](https://github.com/AI4Finance-Foundation/FinGPT)
- [Hugging Face Models](https://huggingface.co/FinGPT)
- [FinGPT Discord Community](https://discord.gg/trsr8SXpW5)

Sources: [README.md:24-26]()
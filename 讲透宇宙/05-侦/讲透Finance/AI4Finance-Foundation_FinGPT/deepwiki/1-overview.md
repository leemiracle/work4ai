<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinGPT · page 1 Overview · fetched 2026-11-12 -->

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


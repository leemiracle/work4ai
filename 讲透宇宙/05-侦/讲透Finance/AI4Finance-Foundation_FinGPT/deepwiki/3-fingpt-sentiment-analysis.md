<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinGPT · page 3 FinGPT Sentiment Analysis · fetched 2026-11-12 -->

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


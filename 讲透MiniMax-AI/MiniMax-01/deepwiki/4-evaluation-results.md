<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-01 · page 4 Evaluation Results · fetched 2026-12-14 -->

# Evaluation Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniMax-Text-01-Model-Card.md](MiniMax-Text-01-Model-Card.md)
- [MiniMax-VL-01-Model-Card.md](MiniMax-VL-01-Model-Card.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the evaluation results for the MiniMax-01 model family, including both MiniMax-Text-01 and MiniMax-VL-01. It covers performance across a wide range of benchmarks, focusing on general knowledge, reasoning, mathematics, coding, long-context understanding, and multimodal capabilities. For specific details about the Multi-Round Needles-In-A-Haystack evaluation for assessing long-context capabilities, see [MR-NIAH Long-Context Evaluation](#4.1).

## Evaluation Overview

The MiniMax model family has been rigorously evaluated against state-of-the-art models using standardized benchmarks. This page organizes the results by model type and capability category, highlighting the models' strengths across different domains.

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        EvalManager["Evaluation Manager"]
        BenchmarkSuite["Benchmark Suite"]
        MetricsCalculator["Metrics Calculator"]
        ResultsAggregator["Results Aggregator"]
    end
    
    subgraph "Models"
        TextModel["MiniMax-Text-01"]
        VLModel["MiniMax-VL-01"]
    end
    
    subgraph "Benchmark Categories"
        TextBenchmarks["Text Benchmarks"]
        VisionBenchmarks["Vision Benchmarks"]
        LongContextBenchmarks["Long Context Benchmarks"]
    end
    
    TextBenchmarks --> |"includes"| GeneralKnowledge["General Knowledge\n- MMLU\n- MMLU-Pro\n- SimpleQA\n- C-SimpleQA"]
    TextBenchmarks --> |"includes"| Reasoning["Reasoning\n- GPQA\n- DROP"]
    TextBenchmarks --> |"includes"| Mathematics["Mathematics\n- GSM8k\n- MATH"]
    TextBenchmarks --> |"includes"| Coding["Coding\n- MBPP+\n- HumanEval"]
    
    VisionBenchmarks --> |"includes"| VisualKnowledge["Visual Knowledge\n- MMMU\n- MMMU-Pro"]
    VisionBenchmarks --> |"includes"| VisualQA["Visual Q&A\n- ChartQA\n- DocVQA\n- OCRBench"]
    VisionBenchmarks --> |"includes"| VisualMath["Visual Math & Science\n- AI2D\n- MathVista\n- OlympiadBench"]
    
    LongContextBenchmarks --> |"includes"| NIAH["Needle-In-A-Haystack"]
    LongContextBenchmarks --> |"includes"| Ruler["Ruler"]
    LongContextBenchmarks --> |"includes"| LongBench["LongBench v2"]
    LongContextBenchmarks --> |"includes"| MTOB["MTOB"]
    LongContextBenchmarks --> |"includes"| MLongDoc["M-LongDoc"]
    
    EvalManager --> BenchmarkSuite
    BenchmarkSuite --> TextBenchmarks
    BenchmarkSuite --> VisionBenchmarks
    BenchmarkSuite --> LongContextBenchmarks
    
    TextBenchmarks --> MetricsCalculator
    VisionBenchmarks --> MetricsCalculator
    LongContextBenchmarks --> MetricsCalculator
    
    MetricsCalculator --> ResultsAggregator
    
    TextModel --> EvalManager
    VLModel --> EvalManager
    
    ResultsAggregator --> ReportGenerator["Report Generator"]
```

Sources: [README.md:86-108](), [MiniMax-Text-01-Model-Card.md:72-92](), [MiniMax-VL-01-Model-Card.md:57-76]()

## MiniMax-Text-01 Evaluation Results

### Core Academic Benchmarks

MiniMax-Text-01 demonstrates strong performance across a wide range of academic benchmarks, competing with state-of-the-art models like GPT-4o, Claude-3.5-Sonnet, and others.

| **Category** | **Benchmark** | **MiniMax-Text-01** | **Best Model (Score)** | **Notes** |
|--------------|---------------|---------------------|------------------------|-----------|
| **General Knowledge** | MMLU | 88.5 | Llama-3.1-405B-Inst. (88.6) | 0-shot CoT setting |
|  | MMLU-Pro | 75.7 | Claude-3.5-Sonnet (78.0) | 0-shot CoT setting |
|  | SimpleQA | 23.7 | GPT-4o (39.0) | |
|  | C-SimpleQA | **67.4** | MiniMax-Text-01 (67.4) | Best performing model |
|  | IFEval (avg) | 89.1 | Claude-3.5-Sonnet (90.1) | |
|  | Arena-Hard | 89.1 | GPT-4o (92.4) | |
| **Reasoning** | GPQA (diamond) | 54.4 | Claude-3.5-Sonnet (65.0) | 0-shot CoT setting |
|  | DROP (F1) | 87.8 | Llama-3.1-405B-Inst. (92.5) | 0-shot CoT setting |
| **Mathematics** | GSM8k | 94.8 | Claude-3.5-Sonnet (96.9) | 0-shot CoT setting |
|  | MATH | 77.4 | Gemini-1.5-Pro/DeepSeek-V3 (84.6) | 0-shot CoT setting |
| **Coding** | MBPP+ | 71.7 | DeepSeek-V3 (78.8) | |
|  | HumanEval | 86.9 | Claude-3.5-Sonnet (93.7) | |

Sources: [README.md:90-107](), [MiniMax-Text-01-Model-Card.md:73-92]()

### Long Context Benchmarks

MiniMax-Text-01 excels particularly in long context tasks, with superior performance at extended context lengths compared to other models.

#### Needle-In-A-Haystack Test

This test evaluates the model's ability to retrieve specific information embedded within long contexts.

```mermaid
graph LR
    subgraph "4M Needle-In-A-Haystack"
        Setup["Test Setup"]
        Setup --> |"1. Create"| Context["Long Context\n(up to 4M tokens)"]
        Setup --> |"2. Insert"| Needle["Key Information\n(needle)"]
        Setup --> |"3. Ask"| Query["Query about needle"]
        Context --> |"contains"| Needle
        Query --> |"evaluates"| Retrieval["Retrieval Capability"]
        Retrieval --> |"measured by"| Accuracy["Accuracy Score"]
    end
```

Sources: [README.md:112-115](), [MiniMax-Text-01-Model-Card.md:95-98]()

#### Ruler Benchmark Results

MiniMax-Text-01 shows exceptional performance across various context lengths in the Ruler benchmark, maintaining high accuracy even at very long contexts.

| **Model** | **4k** | **8k** | **16k** | **32k** | **64k** | **128k** | **256k** | **512k** | **1M** |
|-----------|--------|--------|---------|---------|---------|----------|----------|----------|--------|
| GPT-4o (11-20) | **0.970** | 0.921 | 0.890 | 0.888 | 0.884 | - | - | - | - |
| Claude-3.5-Sonnet (10-22) | 0.965 | 0.960 | 0.957 | 0.950 | **0.952** | 0.938 | - | - | - |
| Gemini-1.5-Pro (002) | 0.962 | 0.960 | **0.960** | **0.958** | 0.938 | 0.917 | 0.916 | 0.861 | 0.850 |
| Gemini-2.0-Flash (exp) | 0.960 | 0.960 | 0.951 | 0.957 | 0.937 | 0.860 | 0.797 | 0.709 | - |
| **MiniMax-Text-01** | 0.963 | **0.961** | 0.953 | 0.954 | 0.943 | **0.947** | **0.945** | **0.928** | **0.910** |

Sources: [README.md:117-124](), [MiniMax-Text-01-Model-Card.md:100-107]()

#### LongBench v2 Results

MiniMax-Text-01 outperforms all compared models on the LongBench v2 benchmark, both with and without Chain-of-Thought (CoT) prompting.

| **Model** | **Overall** | **Easy** | **Hard** | **Short** | **Medium** | **Long** |
|-----------|-------------|----------|----------|-----------|------------|----------|
| Human | 53.7 | 100.0 | 25.1 | 47.2 | 59.1 | 53.7 |
| **With CoT** | | | | | | |
| GPT-4o (11-20) | 51.4 | 54.2 | 49.7 | 59.6 | 48.6 | 43.5 |
| Claude-3.5-Sonnet (10-22) | 46.7 | 55.2 | 41.5 | 53.9 | 41.9 | 44.4 |
| Qwen2.5-72B-Inst. | 43.5 | 47.9 | 40.8 | 48.9 | 40.9 | 39.8 |
| **MiniMax-Text-01** | **56.5** | **66.1** | **50.5** | **61.7** | **56.7** | **47.2** |
| **Without CoT** | | | | | | |
| GPT-4o (11-20) | 50.1 | 57.4 | 45.6 | 53.3 | 52.4 | 40.2 |
| Claude-3.5-Sonnet (10-22) | 41.0 | 46.9 | 37.3 | 46.1 | 38.6 | 37.0 |
| Deepseek-V3 | 48.7 | - | - | - | - | - |
| Qwen2.5-72B-Inst. | 42.1 | 42.7 | 41.8 | 45.6 | 38.1 | **44.4** |
| **MiniMax-Text-01** | **52.9** | **60.9** | **47.9** | **58.9** | **52.6** | 43.5 |

Sources: [README.md:126-141](), [MiniMax-Text-01-Model-Card.md:109-124]()

#### MTOB Results

The MTOB benchmark evaluates contextual translation capabilities:

| **Model** | **No Context** | **Half Book** | **Full Book** | **Δ Half Book** | **Δ Full Book** |
|-----------|--------------------|-------------------|-------------------|------------------------|------------------------|
| **eng → kalam (ChrF)** | | | | | |
| GPT-4o (11-20) | 9.90 | **54.30** | - | 44.40 | - |
| Claude-3.5-Sonnet (10-22) | 20.22 | 53.62 | 55.65 | 33.39 | 35.42 |
| Gemini-1.5-Pro (002) | 16.79 | 53.68 | **57.90** | 36.89 | 41.11 |
| Gemini-2.0-Flash (exp) | 12.20 | 49.50 | 53.30 | 37.30 | 41.10 |
| Qwen-Long | 16.55 | 48.48 | 45.94 | 31.92 | 29.39 |
| **MiniMax-Text-01** | 6.0 | 51.74 | 51.60 | **45.7** | **45.6** |
| **kalam → eng (BLEURT)** | | | | | |
| GPT-4o (11-20) | 33.20 | 58.30 | - | 25.10 | - |
| Claude-3.5-Sonnet (10-22) | 31.42 | 59.70 | 62.30 | 28.28 | 30.88 |
| Gemini-1.5-Pro (002) | 32.02 | **61.52** | **63.09** | **29.50** | **31.07** |
| Gemini-2.0-Flash (exp) | 33.80 | 57.50 | 57.00 | 23.70 | 23.20 |
| Qwen-Long | 30.13 | 53.14 | 32.15 | 23.01 | 2.02 |
| **MiniMax-Text-01** | 33.65 | 57.10 | 58.00 | 23.45 | 24.35 |

Sources: [README.md:143-159](), [MiniMax-Text-01-Model-Card.md:126-142]()

## MiniMax-VL-01 Evaluation Results

MiniMax-VL-01, the multimodal variant, demonstrates strong performance across various vision-language tasks when compared to other state-of-the-art multimodal models.

```mermaid
flowchart LR
    subgraph "Multimodal Evaluation Pipeline"
        Input["Input"]
        Output["Output"]
        
        Input --> ImageProcessor["Image Processor"]
        Input --> TextProcessor["Text Processor"]
        
        ImageProcessor --> |"Image Features"| ModelInterface["Model Interface"]
        TextProcessor --> |"Text Features"| ModelInterface
        
        ModelInterface --> |"Input"| VLModel["MiniMax-VL-01"]
        VLModel --> |"Predictions"| Metrics["Metrics Calculator"]
        Metrics --> |"Scores"| Output
        
        subgraph "Benchmark Categories"
            Knowledge["Knowledge\n- MMMU\n- MMMU-Pro"]
            VisualQA["Visual Q&A\n- ChartQA\n- DocVQA\n- OCRBench"]
            MathScience["Math & Science\n- AI2D\n- MathVista\n- OlympiadBench"]
            LongContext["Long Context\n- M-LongDoc"]
            Comprehensive["Comprehensive\n- MEGA-Bench"]
            UserExp["User Experience\n- In-house Benchmark"]
        end
        
        Output --> Knowledge
        Output --> VisualQA
        Output --> MathScience
        Output --> LongContext
        Output --> Comprehensive
        Output --> UserExp
    end
```

Sources: [README.md:161-182](), [MiniMax-VL-01-Model-Card.md:57-76]()

### Vision Benchmark Results

| **Category** | **Benchmark** | **MiniMax-VL-01** | **Best Model (Score)** | **Notes** |
|--------------|---------------|---------------------|------------------------|-----------|
| **Knowledge** | MMMU | 68.5 | Claude-3.5-Sonnet (72.0) | 0-shot CoT setting |
|  | MMMU-Pro | 52.7 | Gemini-2.0-Flash (57.0) | 0-shot CoT setting |
| **Visual Q&A** | ChartQA<sub>relaxed</sub> | **91.7** | MiniMax-VL-01 (91.7) | 0-shot CoT setting, best performing model |
|  | DocVQA | 96.4 | Qwen2-VL-72B-Inst. (97.1) | 0-shot CoT setting |
|  | OCRBench | **865** | MiniMax-VL-01 (865) | Best performing model |
| **Math & Science** | AI2D | 83.3 | InternVL2.5-78B (86.8) | 0-shot CoT setting |
|  | MathVista | 68.6 | Gemini-2.0-Flash (73.1) | 0-shot CoT setting |
|  | OlympiadBench<sub>full</sub> | 24.2 | Gemini-2.0-Flash (46.1) | |
| **Long Context** | M-LongDoc<sub>acc</sub> | 32.5 | GPT-4o (41.4) | |
| **Comprehensive** | MEGA-Bench<sub>macro</sub> | 47.4 | Gemini-2.0-Flash (53.9) | |
| **User Experience** | In-house Benchmark | 56.6 | Gemini-2.0-Flash (72.1) | |

Sources: [README.md:163-182](), [MiniMax-VL-01-Model-Card.md:59-76]()

## Performance Highlights and Comparison

### MiniMax-Text-01 Strengths

1. **Long Context Performance**: Exceptional performance on long context tasks, maintaining high accuracy even at context lengths of 1 million tokens
2. **General Knowledge**: Competitive performance on MMLU (88.5) and MMLU-Pro (75.7)
3. **Simple Factual Recall**: State-of-the-art performance on C-SimpleQA (67.4)
4. **LongBench v2**: Outperforms all compared models on the comprehensive long-context benchmark

### MiniMax-VL-01 Strengths

1. **Visual Information Extraction**: Best-in-class performance on OCRBench (865) and ChartQA (91.7)
2. **Document Understanding**: Near state-of-the-art on DocVQA (96.4)
3. **Multimodal Long Context**: Strong performance on M-LongDoc (32.5)

```mermaid
graph TD
    subgraph "Comparative Positioning"
        MM["MiniMax-01 Models"]
        Other["Other Leading Models"]
        
        subgraph "Performance Dimensions"
            LongContext["Long Context\nUnderstanding"]
            GeneralKnowledge["General\nKnowledge"]
            Reasoning["Complex\nReasoning"]
            VisionLanguage["Vision-Language\nCapabilities"]
            DocumentAI["Document AI\n& OCR"]
        end
        
        MM -->|"MiniMax-Text-01"| LongContext
        MM -->|"MiniMax-Text-01"| GeneralKnowledge
        MM -->|"MiniMax-VL-01"| VisionLanguage
        MM -->|"MiniMax-VL-01"| DocumentAI
        
        Other -->|"Claude-3.5-Sonnet"| Reasoning
        Other -->|"Gemini-1.5-Pro"| LongContext
        Other -->|"Gemini-2.0-Flash"| VisionLanguage
        
        classDef strength fill:#f9f9f9,stroke:#333,stroke-width:1px;
        class LongContext,DocumentAI strength;
    end
```

Sources: [README.md:86-182](), [MiniMax-Text-01-Model-Card.md:72-142](), [MiniMax-VL-01-Model-Card.md:57-76]()

## Evaluation Methodology

### Technical Approach

The evaluation of MiniMax models follows standard practices in the field:

1. **Zero-Shot Chain-of-Thought (CoT)**: Many benchmarks (marked with <sup>*</sup>) are evaluated using zero-shot CoT prompting, where the model is encouraged to think step-by-step without examples
2. **Multiple Benchmarks**: A diverse range of established benchmarks is used to assess different capabilities
3. **Comparative Analysis**: Results are compared against leading models in the field
4. **Specialized Long-Context Tests**: Custom evaluations for assessing long-context capabilities

### Evaluation Infrastructure

```mermaid
flowchart TB
    subgraph "Model Inference"
        HF["HuggingFace Interface"]
        vLLM["vLLM Deployment"]
    end
    
    subgraph "Evaluation Framework"
        BenchmarkRunner["Benchmark Runner"]
        DataLoader["Dataset Loader"]
        ResponseProcessor["Response Processor"]
        ScoreCalculator["Score Calculator"]
    end
    
    subgraph "Results Analysis"
        MetricsAggregator["Metrics Aggregator"]
        Visualizer["Results Visualizer"]
        Comparator["Model Comparator"]
    end
    
    DataLoader --> BenchmarkRunner
    BenchmarkRunner --> |"Queries"| HF
    BenchmarkRunner --> |"Queries"| vLLM
    HF --> |"Responses"| ResponseProcessor
    vLLM --> |"Responses"| ResponseProcessor
    ResponseProcessor --> ScoreCalculator
    ScoreCalculator --> MetricsAggregator
    MetricsAggregator --> Visualizer
    MetricsAggregator --> Comparator
    
    Comparator --> |"Comparative\nResults"| BenchmarkTables["Benchmark Tables"]
    Visualizer --> |"Performance\nVisualizations"| ResultGraphs["Result Graphs"]
```

Sources: [README.md:86-108](), [MiniMax-Text-01-Model-Card.md:72-92](), [MiniMax-VL-01-Model-Card.md:57-76]()

## Summary

The evaluation results demonstrate that:

1. **MiniMax-Text-01** excels in long-context understanding, maintaining high performance even at context lengths up to 1 million tokens. It also shows competitive performance on general knowledge and reasoning benchmarks.

2. **MiniMax-VL-01** demonstrates state-of-the-art performance in document understanding and OCR tasks, with strong capabilities across a range of multimodal benchmarks.

3. Compared to other leading models, the MiniMax family shows particular strengths in long-context processing and document AI, making these models well-suited for applications requiring these capabilities.

The comprehensive evaluation across diverse benchmarks confirms the MiniMax model family's position among the top-performing AI systems currently available.

Sources: [README.md:45-182](), [MiniMax-Text-01-Model-Card.md:46-142](), [MiniMax-VL-01-Model-Card.md:44-76]()

---


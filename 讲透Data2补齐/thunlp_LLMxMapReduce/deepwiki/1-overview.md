<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



## Purpose and Scope

This document provides an overview of the LLMxMapReduce framework, a divide-and-conquer system designed to enhance large language models (LLMs) in processing extremely long input sequences and generating long-form content. The framework draws inspiration from the classic MapReduce algorithm used in big data processing, adapting it for LLM-driven distributed computing systems.

LLMxMapReduce addresses the fundamental challenge of long-to-long generation: effectively integrating and analyzing relevant information from extensive inputs to produce coherent, informative long-form articles. The framework has evolved through three major versions, each introducing distinct capabilities for different use cases.

For detailed information about specific system components, see [Core Components](#5), [Pipeline System](#5.2), and [Multi-Agent System](#2.2). For installation and configuration details, see [Installation and Setup](#3).

## Framework Versions

The LLMxMapReduce framework has evolved through three distinct versions, each addressing different aspects of long-sequence processing. **Version 2 is the most mature and well-documented implementation** in this codebase.

### Version Comparison

```mermaid
graph TB
    subgraph V1["LLMxMapReduce-V1"]
        V1Core["Structured Information Protocol<br/>+ In-Context Confidence Calibration"]
        V1Dir["LLMxMapReduce_V1/"]
        V1Result["MiniCPM3-4B outperforms<br/>70B-scale models"]
    end
    
    subgraph V2["LLMxMapReduce-V2 (Primary)"]
        V2Core["Entropy-Driven Convolutional<br/>Test-Time Scaling"]
        V2Dir["LLMxMapReduce_V2/"]
        V2Components["EntirePipeline<br/>EncodePipeline<br/>HiddenPipeline<br/>DecodePipeline"]
        V2App["SurveyGO Production System<br/>surveygo.modelbest.cn"]
        V2Bench["SurveyEval Benchmark"]
    end
    
    subgraph V3["LLMxMapReduce-V3"]
        V3Core["Interactive Multi-Agent System"]
        V3Dir["LLMxMapReduce_V3/"]
        V3Arch["MCP Server Architecture:<br/>- outline_init_server<br/>- summary_construction_server<br/>- outline_optimization_server"]
        V3Feature["Human-in-the-Loop Interaction"]
    end
    
    V1Dir --> V1Core
    V1Core --> V1Result
    
    V2Dir --> V2Core
    V2Core --> V2Components
    V2Components --> V2App
    V2Components --> V2Bench
    
    V3Dir --> V3Core
    V3Core --> V3Arch
    V3Arch --> V3Feature
    
    V1 -.->|evolves| V2
    V2 -.->|extends| V3
```

**Sources**: [README.md:13-18](), [README.md:16-18]()

### Version Details

| Version | Key Innovation | Directory | Status | Primary Use Case |
|---------|---------------|-----------|--------|------------------|
| **V1** | Structured information protocol with in-context confidence calibration | `LLMxMapReduce_V1/` | Research prototype | Long-context evaluation benchmarks |
| **V2** | Entropy-driven convolutional test-time scaling with stacked processing layers | `LLMxMapReduce_V2/` | **Production** | Academic survey generation (SurveyGO) |
| **V3** | MCP server-based multi-agent system with high-level planning agent | `LLMxMapReduce_V3/` | Research prototype | Interactive research workflows |

**V2** is the focus of this documentation and includes comprehensive implementation of the pipeline system, evaluation framework, and production deployment capabilities.

**Sources**: [README.md:30](), [README_zh.md:28]()

## Core V2 Architecture

LLMxMapReduce-V2 is the primary implementation, featuring an eight-stage pipeline that transforms raw research materials into comprehensive academic surveys. The architecture implements three core processing phases through the `EntirePipeline` class.

### High-Level System Components

```mermaid
graph TB
    subgraph Entry["Entry Points"]
        PipelineStartSh["pipeline_start.sh"]
        StartPipelinePy["start_pipeline.py<br/>EntirePipeline"]
        ModelConfigJson["model_config.json"]
    end
    
    subgraph Acquisition["Data Acquisition (Optional)"]
        LLMSearch["LLM_search.py<br/>query_expand()<br/>llm_check()"]
        AsyncCrawler["async_crawl.py<br/>AsyncCrawler<br/>refine_page()<br/>similarity_score()"]
    end
    
    subgraph CorePipeline["Core Pipeline Classes"]
        EncodePipeline["EncodePipeline<br/>src/pipe/encode_pipeline.py"]
        HiddenPipeline["HiddenPipeline<br/>src/pipe/hidden_pipeline.py"]
        DecodePipeline["DecodePipeline<br/>src/pipe/decode_pipeline.py"]
    end
    
    subgraph ProcessingModules["Processing Modules (src/neurons/)"]
        GroupModule["GroupModule<br/>GroupNeuron"]
        SkeletonModules["InitOutlineNeuron<br/>ConcatOutlineNeuron<br/>ModifyOutlineNeuron<br/>ConvolutionNeuron<br/>EntropyEvaluationNeuron"]
        DigestModules["SingleDigestNeuron<br/>DigestBasedSuggestionNeuron<br/>FreeSuggestionNeuron"]
        OrchestraModule["OrchestraModule<br/>OrchestraNeuron<br/>SummaryNeuron"]
        PostProcessing["PolishNeuron<br/>FigureNeuron"]
    end
    
    subgraph API["LLM API Layer"]
        RequestWrapper["RequestWrapper<br/>src/request/request_wrapper.py"]
        OpenAIRequest["OpenAIRequest<br/>src/request/openai.py"]
        GoogleRequest["GoogleRequest<br/>src/request/google.py"]
    end
    
    subgraph PromptSystem["Prompt System"]
        PromptManager["PromptManager (Singleton)<br/>src/prompts/base.py"]
        PromptsEN["prompts_en.py"]
        PromptsZH["prompts_zh.py"]
    end
    
    PipelineStartSh --> StartPipelinePy
    StartPipelinePy --> LLMSearch
    LLMSearch --> AsyncCrawler
    AsyncCrawler --> EncodePipeline
    
    StartPipelinePy --> EncodePipeline
    EncodePipeline --> HiddenPipeline
    HiddenPipeline --> DecodePipeline
    
    HiddenPipeline --> GroupModule
    HiddenPipeline --> SkeletonModules
    HiddenPipeline --> DigestModules
    DecodePipeline --> OrchestraModule
    DecodePipeline --> PostProcessing
    
    GroupModule --> RequestWrapper
    SkeletonModules --> RequestWrapper
    DigestModules --> RequestWrapper
    OrchestraModule --> RequestWrapper
    PostProcessing --> RequestWrapper
    
    RequestWrapper --> OpenAIRequest
    RequestWrapper --> GoogleRequest
    
    ModelConfigJson --> RequestWrapper
    PromptManager --> PromptsEN
    PromptManager --> PromptsZH
    PromptManager --> ProcessingModules
```

**Sources**: [README.md:69-74](), [README.md:65-67]()

### Three-Stage Pipeline Architecture

The `EntirePipeline` class orchestrates three sequential processing stages, each implemented as a distinct pipeline class:

| Stage | Class | Location | Primary Functions |
|-------|-------|----------|-------------------|
| **Encode** | `EncodePipeline` | `src/pipe/encode_pipeline.py` | Load JSONL data, unpack papers, extract abstracts and full text |
| **Hidden** | `HiddenPipeline` | `src/pipe/hidden_pipeline.py` | Group papers, generate outlines, create digests, iterative refinement |
| **Decode** | `DecodePipeline` | `src/pipe/decode_pipeline.py` | Generate content sections, assemble hierarchy, polish citations, create figures |

The **Hidden Pipeline** implements the core innovation: entropy-driven convolutional test-time scaling through iterative outline refinement cycles. The **Decode Pipeline** performs bottom-up hierarchical content generation, starting from leaf sections and building parent summaries.

**Sources**: [README.md:17](), [README.md:22-23]()
</old_str>
<new_str>
## Core V2 Architecture

LLMxMapReduce-V2 is the primary implementation, featuring an eight-stage pipeline that transforms raw research materials into comprehensive academic surveys. The architecture implements three core processing phases through the `EntirePipeline` class.

### High-Level System Components

```mermaid
graph TB
    subgraph Entry["Entry Points"]
        PipelineStartSh["pipeline_start.sh"]
        StartPipelinePy["start_pipeline.py<br/>EntirePipeline"]
        ModelConfigJson["model_config.json"]
    end
    
    subgraph Acquisition["Data Acquisition (Optional)"]
        LLMSearch["LLM_search.py<br/>query_expand()<br/>llm_check()"]
        AsyncCrawler["async_crawl.py<br/>AsyncCrawler<br/>refine_page()<br/>similarity_score()"]
    end
    
    subgraph CorePipeline["Core Pipeline Classes"]
        EncodePipeline["EncodePipeline<br/>src/pipe/encode_pipeline.py"]
        HiddenPipeline["HiddenPipeline<br/>src/pipe/hidden_pipeline.py"]
        DecodePipeline["DecodePipeline<br/>src/pipe/decode_pipeline.py"]
    end
    
    subgraph ProcessingModules["Processing Modules (src/neurons/)"]
        GroupModule["GroupModule<br/>GroupNeuron"]
        SkeletonModules["InitOutlineNeuron<br/>ConcatOutlineNeuron<br/>ModifyOutlineNeuron<br/>ConvolutionNeuron<br/>EntropyEvaluationNeuron"]
        DigestModules["SingleDigestNeuron<br/>DigestBasedSuggestionNeuron<br/>FreeSuggestionNeuron"]
        OrchestraModule["OrchestraModule<br/>OrchestraNeuron<br/>SummaryNeuron"]
        PostProcessing["PolishNeuron<br/>FigureNeuron"]
    end
    
    subgraph API["LLM API Layer"]
        RequestWrapper["RequestWrapper<br/>src/request/request_wrapper.py"]
        OpenAIRequest["OpenAIRequest<br/>src/request/openai.py"]
        GoogleRequest["GoogleRequest<br/>src/request/google.py"]
    end
    
    subgraph PromptSystem["Prompt System"]
        PromptManager["PromptManager (Singleton)<br/>src/prompts/base.py"]
        PromptsEN["prompts_en.py"]
        PromptsZH["prompts_zh.py"]
    end
    
    PipelineStartSh --> StartPipelinePy
    StartPipelinePy --> LLMSearch
    LLMSearch --> AsyncCrawler
    AsyncCrawler --> EncodePipeline
    
    StartPipelinePy --> EncodePipeline
    EncodePipeline --> HiddenPipeline
    HiddenPipeline --> DecodePipeline
    
    HiddenPipeline --> GroupModule
    HiddenPipeline --> SkeletonModules
    HiddenPipeline --> DigestModules
    DecodePipeline --> OrchestraModule
    DecodePipeline --> PostProcessing
    
    GroupModule --> RequestWrapper
    SkeletonModules --> RequestWrapper
    DigestModules --> RequestWrapper
    OrchestraModule --> RequestWrapper
    PostProcessing --> RequestWrapper
    
    RequestWrapper --> OpenAIRequest
    RequestWrapper --> GoogleRequest
    
    ModelConfigJson --> RequestWrapper
    PromptManager --> PromptsEN
    PromptManager --> PromptsZH
    PromptManager --> ProcessingModules
```

**Sources**: [README.md:69-74](), [README.md:65-67]()

### Three-Stage Pipeline Architecture

The `EntirePipeline` class in [src/start_pipeline.py]() orchestrates three sequential processing stages, each implemented as a distinct pipeline class:

| Stage | Class | Location | Primary Functions |
|-------|-------|----------|-------------------|
| **Encode** | `EncodePipeline` | `src/pipe/encode_pipeline.py` | Load JSONL data, unpack papers, extract abstracts and full text |
| **Hidden** | `HiddenPipeline` | `src/pipe/hidden_pipeline.py` | Group papers, generate outlines, create digests, iterative refinement |
| **Decode** | `DecodePipeline` | `src/pipe/decode_pipeline.py` | Generate content sections, assemble hierarchy, polish citations, create figures |

The **Hidden Pipeline** implements the core innovation: entropy-driven convolutional test-time scaling through iterative outline refinement cycles. The **Decode Pipeline** performs bottom-up hierarchical content generation, starting from leaf sections and building parent summaries.

**Sources**: [README.md:17](), [README.md:22-23]()

## Key Applications and Integrations

The framework has been successfully integrated into several production systems and research applications:

| Application | Version | Description | Status |
|-------------|---------|-------------|--------|
| **SurveyGO** | V2 | Online academic survey writing system | Production at `surveygo.modelbest.cn` |
| **MiniCPM3-4B** | V1 | Enhanced long-context performance for 4B parameter model | Outperforms 70B-scale models |
| **SurveyEval** | V2 | Benchmark dataset for evaluating survey generation | Available on HuggingFace |

### Performance Metrics

The framework demonstrates significant improvements across multiple evaluation dimensions:

| Method | Struct. | Fait. | Rele. | Lang. | Crit. | Num. | Dens. | Prec. | Recall |
|--------|---------|-------|-------|-------|-------|------|-------|-------|--------|
| LLMxMapReduce-V2 | **95.00** | **97.22** | **100.00** | **94.34** | **71.99** | **474.90** | **52.23** | **95.50** | **95.80** |

**Sources**: [README.md:7](), [README.md:16](), [README.md:112-117]()

## Technical Foundation

### Convolutional Test-Time Scaling

LLMxMapReduce-V2 implements an entropy-driven convolutional approach inspired by CNN architectures. The `HiddenPipeline` class applies iterative refinement cycles to progressively integrate local information (individual paper insights) into global representations (comprehensive survey outlines). 

The refinement process uses specialized neurons:
- `ConvolutionNeuron`: Integrates digest-based suggestions into the outline
- `EntropyEvaluationNeuron`: Scores outline quality to guide iteration termination
- `ModifyOutlineNeuron`: Applies free-style suggestions for outline improvement

This mechanism enables processing of extremely long input sequences (hundreds of research papers) that exceed typical LLM context windows.

**Sources**: [README.md:22-23]()

### Multi-Provider LLM Support

The `RequestWrapper` class in [src/request/request_wrapper.py]() provides a unified abstraction layer supporting multiple LLM providers:

```mermaid
graph LR
    ProcessingModules["Processing Modules"] --> RequestWrapper["RequestWrapper"]
    RequestWrapper --> OpenAIRequest["OpenAIRequest<br/>src/request/openai.py<br/>Retry: 100 attempts"]
    RequestWrapper --> GoogleRequest["GoogleRequest<br/>src/request/google.py<br/>Retry: 10 attempts"]
    
    OpenAIRequest --> OpenAIAPI["OpenAI API<br/>GPT models"]
    OpenAIRequest --> CompatibleAPI["Compatible APIs<br/>vLLM, etc."]
    GoogleRequest --> GeminiAPI["Google GenAI<br/>Gemini models"]
    
    ModelConfig["model_config.json"] --> RequestWrapper
```

Supported providers:
- **OpenAI API**: GPT model family with exponential backoff retry logic
- **Google Generative AI**: Gemini Flash models (recommended)
- **OpenAI-Compatible APIs**: vLLM and similar frameworks via custom `OPENAI_API_BASE`

Provider selection is configured in `model_config.json` via the `infer_type` field for each processing stage.

**Sources**: [README.md:65](), [README.md:9]()

### Multi-Language Prompt System

The `PromptManager` singleton in [src/prompts/base.py]() dynamically loads language-specific prompt modules based on the `PROMPT_LANGUAGE` environment variable:

- **English** (`prompts_en.py`): Default, 20+ specialized prompts
- **Chinese** (`prompts_zh.py`): Localized versions of all prompts
- **Extensible**: Add `prompts_XX.py` for additional languages

The system uses a `PromptsProtocol` type contract to ensure all language implementations provide the complete prompt set across six categories: Group, Outline (6 prompts), Digest (3 prompts), Orchestra (4 prompts), Search (4 prompts), and Crawl (2 prompts).

**Sources**: [README.md:57-60](), [README_zh.md:56-59]()

## System Requirements and Recommendations

The framework is designed for production use with specific operational requirements:

- **Recommended LLM**: Gemini Flash models for optimal performance and cost-effectiveness
- **API Consumption**: High token usage requiring substantial API quotas
- **Concurrency**: Supports high concurrent request volumes
- **Deployment**: Cloud-based deployment recommended over local inference

**Sources**: [README.md:63](), [README.md:107]()

For detailed setup instructions, see [Installation and Setup](#3). For usage examples and configuration options, see [Usage Guide](#4).

---


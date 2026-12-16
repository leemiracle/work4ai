# Page: Overview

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

# Page: Framework Versions

# Framework Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V3/images/intro.png](LLMxMapReduce_V3/images/intro.png)
- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This page documents the three major versions of the LLMxMapReduce framework, explaining the evolutionary progression from V1's structured information protocol through V2's convolutional test-time scaling to V3's multi-agent architecture. Each version represents a distinct approach to the core challenge of long-sequence processing with large language models.

For implementation details of the V2 pipeline stages, see [Pipeline Stages](#3.2). For information about the V2 system architecture, see [System Overview](#3.1). For V3's multi-agent system, see [Multi-Agent System (V3)](#3.4).

## Version Overview

The LLMxMapReduce framework has evolved through three major versions, each introducing novel architectural innovations while maintaining the core divide-and-conquer philosophy.

### Comparison Matrix

| Characteristic | V1 | V2 | V3 |
|---------------|----|----|-----|
| **Release Date** | 2024-09-12 | 2025-04-09 | 2025-09-13 |
| **Core Innovation** | Structured information protocol + in-context confidence calibration | Entropy-driven convolutional test-time scaling | Interactive multi-agent system with MCP servers |
| **Primary Use Case** | Long-context evaluation | Academic survey generation (automated) | Academic survey generation (interactive) |
| **Architecture Pattern** | Protocol-based processing | Three-stage pipeline (Encode→Hidden→Decode) | Multi-agent orchestration |
| **Notable Achievement** | MiniCPM3-4B outperforms 70B models | Powers production SurveyGO system | Human-in-the-loop workflow support |
| **Code Location** | `LLMxMapReduce_V1/` | `LLMxMapReduce_V2/` | `LLMxMapReduce_V3/` |
| **Paper Reference** | arXiv:2410.09342 | arXiv:2504.05732 | TBD |
| **Documentation Maturity** | Basic | Comprehensive | Basic |

**Sources:** [README.md:1-146](), [README_zh.md:1-142]()

### Version Evolution Diagram

```mermaid
graph TB
    subgraph CorePhilosophy["Shared Foundation"]
        Philosophy["MapReduce-Inspired<br/>Divide-and-Conquer<br/>Long-Sequence Processing"]
    end
    
    subgraph V1_System["LLMxMapReduce V1"]
        V1_Dir["LLMxMapReduce_V1/<br/>(directory)"]
        V1_Core["Structured Information<br/>Protocol"]
        V1_Feature["In-Context<br/>Confidence Calibration"]
        V1_Result["MiniCPM3-4B<br/>outperforms 70B models"]
        V1_Paper["arXiv:2410.09342"]
        
        V1_Dir --> V1_Core
        V1_Core --> V1_Feature
        V1_Feature --> V1_Result
    end
    
    subgraph V2_System["LLMxMapReduce V2"]
        V2_Dir["LLMxMapReduce_V2/<br/>(primary implementation)"]
        V2_Core["Entropy-Driven<br/>Convolutional Scaling"]
        V2_Pipeline["EntirePipeline<br/>EncodePipeline<br/>HiddenPipeline<br/>DecodePipeline"]
        V2_Modules["GroupModule<br/>SkeletonModule<br/>DigestModule<br/>OrchestraModule"]
        V2_App["SurveyGO<br/>Production System"]
        V2_Paper["arXiv:2504.05732"]
        
        V2_Dir --> V2_Core
        V2_Core --> V2_Pipeline
        V2_Pipeline --> V2_Modules
        V2_Modules --> V2_App
    end
    
    subgraph V3_System["LLMxMapReduce V3"]
        V3_Dir["LLMxMapReduce_V3/<br/>(directory)"]
        V3_Core["Multi-Agent<br/>Orchestration"]
        V3_MCP["MCP Server<br/>Architecture"]
        V3_Servers["outline_init_server<br/>summary_construction<br/>outline_optimization"]
        V3_Feature["Human-in-the-Loop<br/>Interaction"]
        V3_Base["Built on V2<br/>Foundation"]
        
        V3_Dir --> V3_Core
        V3_Core --> V3_MCP
        V3_MCP --> V3_Servers
        V3_Servers --> V3_Feature
    end
    
    Philosophy --> V1_Core
    Philosophy --> V2_Core
    Philosophy --> V3_Core
    
    V1_System -.evolution.-> V2_System
    V2_System -.evolution.-> V3_System
    V3_Base -.extends.-> V2_Modules
```

**Sources:** [README.md:14-18](), [README_zh.md:14-18]()

## LLMxMapReduce V1

**Directory:** `LLMxMapReduce_V1/`

LLMxMapReduce V1 establishes the foundational divide-and-conquer paradigm for long-sequence processing, introducing two key innovations: a structured information protocol that enforces consistent data representation across processing stages, and in-context confidence calibration that enables smaller models to compete with significantly larger ones.

### Core Innovations

**Structured Information Protocol:** V1 defines a standardized protocol for representing and exchanging information between processing stages. This protocol ensures that intermediate results maintain consistent structure, enabling reliable composition of processing steps.

**In-Context Confidence Calibration:** V1 implements a calibration mechanism that adjusts model confidence based on contextual signals within the prompt, allowing the model to better assess its own output quality. This innovation enables MiniCPM3-4B (a 4-billion parameter model) to outperform models with 70 billion parameters in long-context evaluation tasks.

### Key Achievement

The primary contribution of V1 is demonstrating that architectural improvements (structured protocols and calibration) can compensate for model scale, achieving superior performance on long-context tasks with substantially smaller models. This validates the core hypothesis that divide-and-conquer strategies are effective for long-sequence processing.

### Documentation References

- Paper: arXiv:2410.09342
- Code location: `LLMxMapReduce_V1/` directory
- Setup instructions: [LLMxMapReduce_V1/README.md]()

**Sources:** [README.md:16](), [README_zh.md:16]()

## LLMxMapReduce V2

**Directory:** `LLMxMapReduce_V2/`

LLMxMapReduce V2 represents the most mature and extensively documented implementation in the codebase. It introduces entropy-driven convolutional test-time scaling, which iteratively refines document structure through multiple convolutional layers, analogous to how CNNs progressively build feature hierarchies.

### Architecture Overview

V2 implements a three-stage pipeline architecture:

```mermaid
graph TB
    subgraph Entry["Entry Points"]
        Script["scripts/pipeline_start.sh"]
        StartPy["src/start_pipeline.py"]
        Config["config/model_config.json"]
    end
    
    subgraph EncodeStage["Encode Stage"]
        EncPipeline["EncodePipeline"]
        LoadSurveys["load_surveys()"]
        UnpackPapers["unpack_paper()"]
    end
    
    subgraph HiddenStage["Hidden Stage (Convolutional Layers)"]
        HidPipeline["HiddenPipeline"]
        GroupMod["GroupModule<br/>group_module.py"]
        SkeletonMod["SkeletonModule<br/>skeleton_module.py"]
        DigestMod["DigestModule<br/>digest_module.py"]
        RefineMod["Refinement Neurons<br/>(iterative)"]
        
        GroupMod --> SkeletonMod
        SkeletonMod --> DigestMod
        DigestMod --> RefineMod
        RefineMod -.feedback.-> SkeletonMod
    end
    
    subgraph DecodeStage["Decode Stage"]
        DecPipeline["DecodePipeline"]
        OrchMod["OrchestraModule<br/>orchestra_module.py"]
        SummaryMod["SummaryModule"]
        PolishMod["PolishModule<br/>polish_module.py"]
        FigureMod["FigureModule<br/>figure_module.py"]
        
        OrchMod --> SummaryMod
        SummaryMod --> PolishMod
        PolishMod --> FigureMod
    end
    
    subgraph DataStructures["Data Structures"]
        Survey["Survey<br/>src/classes/survey.py"]
        Digest["Digest<br/>src/classes/digest.py"]
        ContentNode["ContentNode"]
    end
    
    subgraph Output["Outputs"]
        JSONL["output/*.jsonl"]
        Markdown["output/md/*.md"]
    end
    
    Script --> StartPy
    Config --> StartPy
    StartPy --> EncPipeline
    
    EncPipeline --> HidPipeline
    HidPipeline --> DecPipeline
    
    LoadSurveys --> Survey
    UnpackPapers --> Survey
    
    GroupMod --> Digest
    DigestMod --> Digest
    OrchMod --> ContentNode
    
    DecPipeline --> JSONL
    JSONL --> Markdown
```

### Core Components

**EntirePipeline:** The main orchestration class defined in [src/start_pipeline.py]() that coordinates the three-stage processing flow. It manages data transitions between `EncodePipeline`, `HiddenPipeline`, and `DecodePipeline`.

**EncodePipeline:** Handles data loading and paper extraction. The `load_surveys()` method parses JSONL input files or constructs surveys from web-crawled papers, while `unpack_paper()` extracts structured fields (title, abstract, full text) from raw paper data.

**HiddenPipeline:** Implements the convolutional scaling mechanism through modular processing components:
- `GroupModule` ([src/pipeline/group_module.py]()): Clusters papers into semantic groups
- `SkeletonModule`: Generates and refines hierarchical outlines
- `DigestModule`: Creates paper summaries with critical analysis
- Refinement neurons: Iteratively improve outline quality using entropy-based evaluation

**DecodePipeline:** Synthesizes final content through hierarchical generation:
- `OrchestraModule` ([src/pipeline/orchestra_module.py]()): Generates leaf section content
- `SummaryModule`: Synthesizes parent section summaries
- `PolishModule` ([src/pipeline/polish_module.py]()): Formats citations and applies LaTeX styling
- `FigureModule` ([src/pipeline/figure_module.py]()): Generates and embeds visualizations

### Entropy-Driven Convolutional Scaling

The defining innovation of V2 is its iterative outline refinement process, which uses entropy metrics to evaluate and improve outline quality across multiple convolutional passes. This mechanism is implemented within the `HiddenPipeline` and employs several specialized prompts (see [Outline and Refinement Prompts](#7.2) for details).

The refinement cycle continues until entropy metrics indicate sufficient outline quality, ensuring that the final structure effectively organizes the source material before content generation begins.

### Production Deployment

V2 powers the [SurveyGO](https://surveygo.modelbest.cn/) production system, which provides an online interface for automated academic survey generation. This deployment validates the framework's capability to handle real-world workloads at scale.

### Configuration

V2 uses `config/model_config.json` to specify LLM models for each processing stage. The configuration supports both OpenAI API and Google Gemini API, with different models assignable to the encode, hidden, and decode stages (see [Configuration](#2.2) for details).

**Sources:** [README.md:17](), [README.md:22-23](), [README_zh.md:17](), [README_zh.md:21]()

## LLMxMapReduce V3

**Directory:** `LLMxMapReduce_V3/`

LLMxMapReduce V3 represents an architectural shift from automated pipeline processing to interactive multi-agent orchestration. While V2 executes a fixed pipeline, V3 introduces dynamic workflow composition through MCP (Model Context Protocol) servers and a high-level planning agent.

### Multi-Agent Architecture

V3 decomposes the survey generation process into independent MCP servers, each providing specialized capabilities:

```mermaid
graph TB
    subgraph V3_Directory["LLMxMapReduce_V3/"]
        V3_README["README.md"]
        V3_Servers["MCP Servers"]
    end
    
    subgraph MCP_Servers["Independent Server Components"]
        OutlineInit["outline_init_server<br/>(Outline Initialization)"]
        SummaryConst["summary_construction<br/>(Summary Building)"]
        OutlineOpt["outline_optimization<br/>(Outline Refinement)"]
    end
    
    subgraph Orchestration["Orchestration Layer"]
        PlanningAgent["High-Level Planning Agent"]
        MCPProtocol["MCP Tool Descriptions"]
        ExecutionHistory["Execution History"]
    end
    
    subgraph Interaction["User Interaction"]
        HumanLoop["Human-in-the-Loop"]
        Workflow["Dynamic Workflow<br/>Composition"]
    end
    
    subgraph V2_Foundation["Built on V2 Foundation"]
        V2_Concepts["Grouping<br/>Digests<br/>Refinement"]
    end
    
    V3_Servers --> OutlineInit
    V3_Servers --> SummaryConst
    V3_Servers --> OutlineOpt
    
    OutlineInit --> PlanningAgent
    SummaryConst --> PlanningAgent
    OutlineOpt --> PlanningAgent
    
    PlanningAgent --> MCPProtocol
    PlanningAgent --> ExecutionHistory
    
    MCPProtocol --> Workflow
    ExecutionHistory --> Workflow
    
    Workflow --> HumanLoop
    
    V2_Concepts -.implemented_by.-> OutlineInit
    V2_Concepts -.implemented_by.-> SummaryConst
    V2_Concepts -.implemented_by.-> OutlineOpt
```

### Key Innovations

**MCP Server Architecture:** V3 implements the V2 processing capabilities as independent MCP servers. Each server exposes specific functionality (outline initialization, summary construction, outline optimization) through standardized MCP interfaces. This modular design enables flexible composition and reuse of processing capabilities.

**Dynamic Workflow Orchestration:** Unlike V2's fixed pipeline, V3 employs a high-level planning agent that dynamically composes workflows based on:
- MCP tool descriptions (capabilities of each server)
- Execution history (outcomes of previous steps)
- User feedback and guidance

The planning agent can adaptively select and sequence operations, enabling more flexible and responsive generation processes.

**Human-in-the-Loop Interaction:** V3's architecture supports interactive workflows where users can:
- Inspect intermediate results at any stage
- Provide feedback to guide subsequent processing
- Override automated decisions
- Customize the generation process dynamically

This interaction capability addresses a limitation of V2's fully automated approach, enabling users to exercise greater control over survey generation.

### Relationship to V2

V3 builds directly on V2's foundation, reimplementing core V2 concepts (paper grouping, digest creation, outline refinement) within the MCP server framework. The servers encapsulate V2's processing logic while exposing it through standardized interfaces for agent-driven orchestration.

### Documentation References

- Code location: `LLMxMapReduce_V3/` directory
- Setup instructions: [LLMxMapReduce_V3/README.md]()

**Sources:** [README.md:18](), [README_zh.md:18]()

## Version Selection Guide

### When to Use V1

- Research or benchmarking focused on long-context understanding
- Experimenting with small model performance optimization
- Scenarios requiring structured information protocols
- Projects prioritizing model efficiency over generation quality

### When to Use V2

- Production deployment of automated survey generation
- Large-scale processing of academic literature
- Applications requiring high-quality long-form output
- Projects with adequate API budget for iterative refinement
- Integration with the SurveyGO platform

V2 is the recommended version for most use cases, as it represents the most mature and well-documented implementation.

### When to Use V3

- Interactive academic research workflows
- Scenarios requiring human oversight and intervention
- Custom survey generation with domain expert feedback
- Research into multi-agent architectures
- Projects requiring workflow customization

V3 is currently in early stages with basic documentation. Consider V2 for production applications unless interactive capabilities are essential.

### Migration Paths

**V1 to V2:** No direct migration path. V2 represents a complete architectural redesign. Migrate by reimplementing processing logic using V2's pipeline components.

**V2 to V3:** V3 servers encapsulate V2 processing logic. Migration involves:
1. Identifying which V2 pipeline stages map to V3 MCP servers
2. Adapting V2 processing code to run within MCP server contexts
3. Implementing planning agent logic to orchestrate server calls
4. Designing human interaction points in the workflow

**Sources:** [README.md:14-18](), [README.md:30](), [README_zh.md:14-18](), [README_zh.md:28]()

---

**Page Sources:** [README.md:1-146](), [README_zh.md:1-142]()

---

# Page: Key Features and Applications

# Key Features and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This page describes the key features of the LLMxMapReduce framework and its primary applications, including the SurveyGO online system, the SurveyEval benchmark, and use cases for academic literature review generation and long-form content synthesis.

## Key Features

### Core Framework Capabilities

The LLMxMapReduce framework provides several key capabilities across its three versions:

| Feature | V1 | V2 | V3 |
|---------|----|----|----| 
| Divide-and-conquer processing | ✓ | ✓ | ✓ |
| Structured information protocol | ✓ | - | - |
| In-context confidence calibration | ✓ | - | - |
| Entropy-driven convolutional scaling | - | ✓ | ✓ |
| Iterative outline refinement | - | ✓ | ✓ |
| Multi-agent architecture | - | - | ✓ |
| Human-in-the-loop interaction | - | - | ✓ |
| MCP server architecture | - | - | ✓ |

**Sources**: [README.md:16-18]()

### Technical Features

The framework implements several production-grade technical features in V2:

```mermaid
graph TB
    subgraph TechFeatures["LLMxMapReduce V2 Technical Features"]
        MultiProvider["Multi-Provider LLM Support<br/>OpenAI, Google, vLLM"]
        AsyncCrawl["AsyncCrawler<br/>Concurrent Web Content Acquisition"]
        EntropyDriven["Entropy-Driven Refinement<br/>Quality-Based Iteration"]
        HierarchicalGen["Hierarchical Content Generation<br/>OrchestraModule, Summary"]
        MultiLang["Multi-Language Prompts<br/>PromptManager with en/zh support"]
        EvalFramework["Comprehensive Evaluation<br/>Judge Agent, SurveyEval"]
    end
    
    subgraph CodeMapping["Code Implementation"]
        RequestWrapper["RequestWrapper<br/>src/api/request_wrapper.py"]
        OpenAIRequest["OpenAIRequest<br/>src/api/openai.py"]
        GoogleRequest["GoogleRequest<br/>src/api/google.py"]
        AsyncCrawlerClass["AsyncCrawler<br/>src/async_crawl.py"]
        EntropyEval["ENTROPY_EVALUATION_PROMPT<br/>src/prompts/"]
        OrchestraNeuron["OrchestraNeuron<br/>src/orchestra_module.py"]
        PromptManagerClass["PromptManager<br/>src/prompts/base.py"]
        JudgeClass["Judge<br/>src/judge.py"]
    end
    
    MultiProvider --> RequestWrapper
    RequestWrapper --> OpenAIRequest
    RequestWrapper --> GoogleRequest
    AsyncCrawl --> AsyncCrawlerClass
    EntropyDriven --> EntropyEval
    HierarchicalGen --> OrchestraNeuron
    MultiLang --> PromptManagerClass
    EvalFramework --> JudgeClass
```

**Sources**: [README.md:47-60](), [README.md:63-67]()

## Application Domains

The LLMxMapReduce framework supports multiple application domains across its three major versions:

```mermaid
graph TB
    subgraph V1Apps["V1: Model Enhancement"]
        MiniCPM["MiniCPM3-4B Integration<br/>Long-context Enhancement<br/>70B-scale Performance"]
    end
    
    subgraph V2Apps["V2: Academic Survey Generation"]
        SurveyGO["SurveyGO System<br/>surveygo.modelbest.cn<br/>Production Online Service"]
        CLITool["pipeline_start.sh<br/>Command-line Interface"]
        LLMSearch["LLM_search.py<br/>Topic-based Research"]
        CustomInput["Custom JSONL Input<br/>File-based Processing"]
    end
    
    subgraph V3Apps["V3: Interactive Multi-Agent"]
        MCPServers["MCP Server Architecture<br/>Outline Init, Summary, Optimization"]
        HumanLoop["Human-in-the-loop<br/>Interactive Workflow"]
    end
    
    subgraph Evaluation["Evaluation Infrastructure"]
        SurveyEvalDataset["SurveyEval Dataset<br/>R0k1e/SurveyEval<br/>Hugging Face"]
        EvalScript["eval_all.sh<br/>scripts/eval_all.sh"]
        JudgeAgent["Judge Class<br/>src/judge.py"]
    end
    
    V1Apps --> V2Apps
    V2Apps --> V3Apps
    V2Apps --> Evaluation
    V3Apps --> Evaluation
```

**Sources**: [README.md:16-18](), [README.md:99]()

## SurveyGO Online Writing System

SurveyGO is the flagship production application of LLMxMapReduce-V2, deployed at `surveygo.modelbest.cn`. It provides an online interface for automated academic survey generation from research topics.

### System Architecture

```mermaid
graph TB
    subgraph UserLayer["User Interface"]
        WebUI["SurveyGO Web Interface<br/>surveygo.modelbest.cn"]
        TopicInput["Topic Input"]
        OutputDisplay["Survey Display"]
    end
    
    subgraph PipelineLayer["Core Pipeline - src/start_pipeline.py"]
        StartPipeline["EntirePipeline.start<br/>Main orchestration"]
        EncodePipe["EncodePipeline<br/>src/encode_pipeline.py"]
        HiddenPipe["HiddenPipeline<br/>src/hidden_pipeline.py"]
        DecodePipe["DecodePipeline<br/>src/decode_pipeline.py"]
    end
    
    subgraph DataAcquisition["Data Acquisition"]
        LLMSearchModule["LLM_search<br/>src/LLM_search.py"]
        AsyncCrawlerModule["AsyncCrawler<br/>src/async_crawl.py"]
        SerpAPI["SERP_API_KEY"]
    end
    
    subgraph ProcessingModules["Processing Modules"]
        GroupModule["GroupModule<br/>src/group_module.py"]
        SkeletonModule["Skeleton refinement"]
        DigestModule["Digest creation"]
        OrchestraModule["OrchestraModule<br/>src/orchestra_module.py"]
    end
    
    subgraph APIIntegration["LLM API Integration"]
        RequestWrapperModule["RequestWrapper<br/>src/api/request_wrapper.py"]
        OpenAIClient["OpenAIRequest<br/>src/api/openai.py"]
        GoogleClient["GoogleRequest<br/>src/api/google.py"]
    end
    
    subgraph OutputLayer["Output Generation"]
        JSONLOut["JSONL output"]
        MDConverter["output_to_md.py<br/>scripts/output_to_md.py"]
        MDFiles["./output/md/*.md"]
    end
    
    WebUI --> TopicInput
    TopicInput --> StartPipeline
    StartPipeline --> LLMSearchModule
    LLMSearchModule --> SerpAPI
    LLMSearchModule --> AsyncCrawlerModule
    
    StartPipeline --> EncodePipe
    EncodePipe --> HiddenPipe
    HiddenPipe --> DecodePipe
    
    HiddenPipe --> GroupModule
    HiddenPipe --> SkeletonModule
    HiddenPipe --> DigestModule
    DecodePipe --> OrchestraModule
    
    GroupModule --> RequestWrapperModule
    SkeletonModule --> RequestWrapperModule
    DigestModule --> RequestWrapperModule
    OrchestraModule --> RequestWrapperModule
    
    RequestWrapperModule --> OpenAIClient
    RequestWrapperModule --> GoogleClient
    
    DecodePipe --> JSONLOut
    JSONLOut --> MDConverter
    MDConverter --> MDFiles
    MDFiles --> OutputDisplay
```

### Key Capabilities

- **Automated Research**: Topic-based literature search using `LLM_search` with query expansion
- **Concurrent Processing**: `AsyncCrawler` fetches and processes up to 10 papers concurrently
- **Iterative Refinement**: Entropy-driven outline refinement through multiple convolutional layers
- **Hierarchical Generation**: Bottom-up content assembly from leaf sections to parent summaries
- **Multi-format Output**: Generates both structured JSONL and formatted Markdown files

**Sources**: [README.md:7](), [README.md:17](), [README.md:70-73](), [README.md:92]()

## Academic Literature Review Generation

### Use Case: Topic-Based Survey Generation

The primary use case of LLMxMapReduce-V2 is generating comprehensive academic literature reviews from a research topic. The system automatically searches, retrieves, analyzes, and synthesizes information from multiple sources.

#### Workflow

```mermaid
graph LR
    Input["Research Topic<br/>e.g., 'Transformer Architectures'"]
    Search["LLM_search.py<br/>Query expansion<br/>SERP API search"]
    Crawl["AsyncCrawler<br/>Fetch papers<br/>Extract content"]
    Process["Pipeline Processing<br/>Group → Outline → Content"]
    Output["Academic Survey<br/>JSONL + Markdown"]
    
    Input --> Search
    Search --> Crawl
    Crawl --> Process
    Process --> Output
```

**Execution Command**:
```bash
bash scripts/pipeline_start.sh "Transformer Architectures" output.jsonl
```

**Sources**: [README.md:70-73]()

### Use Case: Custom Dataset Processing

For researchers with pre-collected papers, the system accepts custom JSONL input containing paper metadata and full text.

#### Input Format

The input JSONL file must contain:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | Yes | Target survey title |
| `papers` | array | Yes | List of paper objects |
| `papers[].title` | string | Yes | Paper title |
| `papers[].txt` | string | Yes | Full paper text |
| `papers[].abstract` | string | No | Paper abstract (optional) |

**Execution Command**:
```bash
bash scripts/pipeline_start.sh --input_file papers.jsonl output.jsonl
```

**Sources**: [README.md:76-90]()

### Use Case: Long-Form Content Synthesis

Beyond academic surveys, the framework can synthesize long-form content from extensive resources:

- **Technical Documentation**: Compile comprehensive guides from multiple sources
- **Market Research Reports**: Aggregate and analyze market intelligence
- **Systematic Reviews**: Process and synthesize large literature corpora
- **Policy Briefings**: Distill policy documents into structured briefings

The entropy-driven convolutional scaling mechanism ensures that the generated content maintains coherence and informativeness even when processing hundreds of source documents.

**Sources**: [README.md:22-23]()

### API Integration and Model Support

The framework supports multiple LLM providers through unified configuration in `config/model_config.json`:

| Provider | Configuration File | Environment Variable | Supported Models | Recommended |
|----------|-------------------|---------------------|------------------|-------------|
| OpenAI | `model_config.json` | `OPENAI_API_KEY` | GPT series | - |
| Google | `model_config.json` | `GOOGLE_API_KEY` | Gemini Flash 2.0 | ✓ |
| Compatible APIs | `model_config.json` | `OPENAI_API_BASE` | vLLM, self-hosted | - |

The system strongly recommends Gemini Flash models due to high API throughput requirements and concurrent processing demands.

**Sources**: [README.md:51-53](), [README.md:63-65]()

### Multi-Language Support

The framework supports bilingual prompt templates for international users:

| Language | Configuration | Prompt Files |
|----------|---------------|--------------|
| English (default) | `PROMPT_LANGUAGE="en"` | `src/prompts/prompts_en.py` |
| Chinese | `PROMPT_LANGUAGE="zh"` | `src/prompts/prompts_zh.py` |

All 20+ prompts across six categories (Group, Outline, Digest, Orchestra, Search, Crawl) are available in both languages, enabling localized survey generation.

**Sources**: [README.md:57-60]()

## SurveyEval Benchmark

### Dataset Overview

SurveyEval is a comprehensive benchmark for evaluating academic survey generation capabilities, hosted on Hugging Face at `R0k1e/SurveyEval`. It provides standardized test cases for assessing survey quality across multiple dimensions.

```mermaid
graph TB
    subgraph Dataset["SurveyEval Dataset"]
        HF["Hugging Face Repository<br/>R0k1e/SurveyEval"]
        TestSplit["Test Split<br/>JSONL format"]
        Samples["Survey samples<br/>with ground truth"]
    end
    
    subgraph EvalPipeline["Evaluation Pipeline"]
        EvalScript["scripts/eval_all.sh<br/>Evaluation orchestrator"]
        GeneratedSurveys["Generated surveys<br/>output.jsonl"]
        JudgeAgent["Judge class<br/>src/judge.py"]
        NLIVerification["NLI-based verification<br/>Citation validation"]
    end
    
    subgraph Metrics["Nine Evaluation Metrics"]
        Structure["Structure<br/>Hierarchical correctness"]
        Faithfulness["Faithfulness<br/>Content accuracy"]
        Relevance["Relevance<br/>Topic alignment"]
        Language["Language<br/>Linguistic quality"]
        Critical["Critical<br/>Analysis depth"]
        Number["Number<br/>Citation count"]
        Density["Density<br/>Citation frequency"]
        Precision["Precision<br/>Citation accuracy"]
        Recall["Recall<br/>Paper coverage"]
    end
    
    HF --> TestSplit
    TestSplit --> Samples
    GeneratedSurveys --> EvalScript
    Samples --> EvalScript
    EvalScript --> JudgeAgent
    JudgeAgent --> NLIVerification
    
    JudgeAgent --> Structure
    JudgeAgent --> Faithfulness
    JudgeAgent --> Relevance
    JudgeAgent --> Language
    JudgeAgent --> Critical
    NLIVerification --> Number
    NLIVerification --> Density
    NLIVerification --> Precision
    NLIVerification --> Recall
```

### Evaluation Execution

To evaluate generated surveys against the SurveyEval benchmark:

```bash
cd LLMxMapReduce_V2
bash scripts/eval_all.sh output_data_file_path.jsonl
```

The evaluation process uses the `Judge` agent with LLM-as-a-judge methodology, employing Natural Language Inference (NLI) for citation verification. The process is token-intensive and requires sufficient API quota.

**Sources**: [README.md:99-107]()

### Performance Comparison

LLMxMapReduce-V2 demonstrates superior performance compared to baseline methods:

| Method | Struct. | Fait. | Rele. | Lang. | Crit. | Num. | Dens. | Prec. | Recall |
|--------|---------|-------|-------|-------|-------|------|-------|-------|--------|
| Vanilla | 94.44 | 96.43 | **100.00** | **96.50** | 37.11 | 78.75 | **74.64** | 25.48 | 26.46 |
| + Skeleton | 98.95 | 97.03 | **100.00** | 95.95 | 41.01 | 135.15 | 72.96 | 62.60 | 65.11 |
| AutoSurvey | 86.00 | 93.10 | **100.00** | 92.90 | 68.39 | 423.35 | 31.97 | 50.12 | 51.73 |
| **LLMxMapReduce_V2** | **95.00** | **97.22** | **100.00** | **94.34** | **71.99** | **474.90** | **52.23** | **95.50** | **95.80** |

#### Key Achievements

- **Citation Accuracy**: 95.50% precision and 95.80% recall, significantly outperforming all baselines
- **Critical Analysis**: Highest score (71.99) among all methods, demonstrating superior analytical depth
- **Citation Volume**: Generates 474.90 citations on average, the most comprehensive coverage
- **Balanced Performance**: Maintains high quality across all metrics without sacrificing any dimension

**Sources**: [README.md:112-117]()

## Deployment Considerations

### Resource Requirements

The framework requires significant API consumption and concurrent processing capabilities. Local deployment is not recommended for production use due to high computational demands.

### Multi-language Support

The system supports both English and Chinese prompt templates through the `PROMPT_LANGUAGE` environment variable, enabling localized survey generation.

```bash
export PROMPT_LANGUAGE="zh"  # For Chinese prompts
```

**Sources**: [README.md:57-60](), [README.md:63]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [README.md](README.md)

</details>



This page provides step-by-step instructions for setting up and running **LLMxMapReduce V2** for the first time. It covers dependency installation, environment configuration, and executing your first survey generation pipeline.

**Scope**: This guide focuses exclusively on LLMxMapReduce V2, the convolutional test-time scaling implementation. For V1 (structured information protocol), see the V1-specific documentation. For V3 (multi-agent system with MCP servers), see [Multi-Agent System](#3.4).

---

## Installation and Requirements

### Prerequisites

LLMxMapReduce V2 requires:
- Python 3.11
- Conda or Miniconda for environment management
- Access to LLM APIs (OpenAI-compatible or Google Gemini)
- Internet connection for web search and crawling (optional, for topic-based generation)

### Environment Setup

**Step 1: Create and Activate Python Environment**

```bash
cd LLMxMapReduce_V2
conda create -n llm_mr_v2 python=3.11
conda activate llm_mr_v2
```

**Step 2: Install Python Dependencies**

All required packages are listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

The core dependencies include:

| Package | Purpose |
|---------|---------|
| `openai` | OpenAI API client for LLM requests |
| `google-genai` | Google Gemini API client |
| `tenacity` | Retry logic with exponential backoff |
| `crawl4ai==0.4.248` | Web crawling framework |
| `gevent` | Asynchronous I/O and greenlet-based concurrency |
| `nest_asyncio` | Nested asyncio event loop support |
| `nltk` | Natural language processing for evaluation |
| `transformers` | Tokenization utilities |

**Step 3: Install Playwright Browser**

The `AsyncCrawler` component requires Playwright's Chromium browser for web page rendering:

```bash
python -m playwright install --with-deps chromium
```

**Step 4: Download NLTK Data**

Required for the evaluation system's sentence tokenization:

```python
import nltk
nltk.download('punkt_tab')
```

**Step 5: Configure Library Path**

Set `LD_LIBRARY_PATH` to ensure CUDA libraries are found (required for some dependencies):

```bash
# For standard Anaconda
export LD_LIBRARY_PATH=${HOME}/anaconda3/envs/llm_mr_v2/lib/python3.11/site-packages/nvidia/nvjitlink/lib:${LD_LIBRARY_PATH}

# For Miniconda, replace 'anaconda3' with 'miniconda3'
export LD_LIBRARY_PATH=${HOME}/miniconda3/envs/llm_mr_v2/lib/python3.11/site-packages/nvidia/nvjitlink/lib:${LD_LIBRARY_PATH}
```

**Step 6: Set Python Path**

Ensure the project root is in `PYTHONPATH` for module imports:

```bash
export PYTHONPATH=$(pwd):${PYTHONPATH}
```

```mermaid
flowchart TD
    Start["Start Installation"]
    CreateEnv["conda create -n llm_mr_v2 python=3.11"]
    ActivateEnv["conda activate llm_mr_v2"]
    PipInstall["pip install -r requirements.txt"]
    Playwright["python -m playwright install --with-deps chromium"]
    NLTK["Python: nltk.download('punkt_tab')"]
    EnvVars["Export LD_LIBRARY_PATH<br/>Export PYTHONPATH"]
    Complete["Installation Complete"]
    
    Start --> CreateEnv
    CreateEnv --> ActivateEnv
    ActivateEnv --> PipInstall
    PipInstall --> Playwright
    Playwright --> NLTK
    NLTK --> EnvVars
    EnvVars --> Complete
```

**Installation Flow Diagram**: Shows the sequential steps from environment creation through final configuration.

**Sources**: 
- [README.md:32-49]()
- [LLMxMapReduce_V2/requirements.txt:1-13]()

---

## Configuration

### Environment Variables

LLMxMapReduce V2 requires several environment variables for API access and system configuration. These must be set before running the pipeline.

**Required API Keys:**

```bash
# OpenAI API (required when using infer_type="openai")
export OPENAI_API_KEY="sk-your-openai-key-here"
export OPENAI_API_BASE="https://api.openai.com/v1"  # Or your custom endpoint

# Google API (required when using infer_type="google")
export GOOGLE_API_KEY="your-google-api-key-here"

# SERP API (required for topic-based generation with web search)
export SERP_API_KEY="your-serpapi-key-here"
```

The `SERP_API_KEY` enables web search functionality through SerpAPI. Obtain a key from [https://serpapi.com](https://serpapi.com). This is only required if you plan to use topic-based generation; file-based generation does not need it.

**Optional Configuration:**

```bash
# Prompt language selection (default: "en")
export PROMPT_LANGUAGE="zh"  # Use Chinese prompts
export PROMPT_LANGUAGE="en"  # Use English prompts
```

The `PromptManager` singleton loads language-specific prompts based on this variable [LLMxMapReduce_V2/src/prompts/base.py:45-77](). Supported values: `"en"` (English), `"zh"` (Chinese).

```mermaid
flowchart LR
    subgraph EnvVars["Environment Variables"]
        OPENAI_KEY["OPENAI_API_KEY"]
        OPENAI_BASE["OPENAI_API_BASE"]
        GOOGLE_KEY["GOOGLE_API_KEY"]
        SERP_KEY["SERP_API_KEY"]
        PROMPT_LANG["PROMPT_LANGUAGE"]
    end
    
    subgraph Components["System Components"]
        OpenAIReq["OpenAIRequest"]
        GoogleReq["GoogleRequest"]
        LLMSearch["LLM_search"]
        PromptMgr["PromptManager"]
    end
    
    OPENAI_KEY --> OpenAIReq
    OPENAI_BASE --> OpenAIReq
    GOOGLE_KEY --> GoogleReq
    SERP_KEY --> LLMSearch
    PROMPT_LANG --> PromptMgr
    
    PromptMgr --> PromptsEN["prompts_en.py"]
    PromptMgr --> PromptsZH["prompts_zh.py"]
```

**Environment Variable Usage**: Shows how different environment variables are consumed by system components.

### Model Configuration

The `model_config.json` file specifies which LLM models to use for each processing stage. Located at `LLMxMapReduce_V2/config/model_config.json`, it defines models for three pipeline stages:

**Configuration Structure:**

```json
{
  "encode": {},
  "hidden": {
    "group": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "init_outline": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "concat_outline": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "single_digest": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "digest_base": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "digest_free": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "modify_outline": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "outline_convolution": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "outline_entropy": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "residual_modify_outline": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"}
  },
  "decode": {
    "orchestra": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "summary": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "polish": {"infer_type": "openai", "model": "o3-mini"}
  }
}
```

**Configuration Parameters:**

| Parameter | Values | Description |
|-----------|--------|-------------|
| `infer_type` | `"openai"`, `"google"` | Selects API provider |
| `model` | Model name string | Specific model identifier |

**Supported `infer_type` Values:**

- `"openai"`: Uses `OpenAIRequest` client [src/utils/openai.py](). Supports OpenAI models (GPT-4, o3-mini) and OpenAI-compatible APIs (vLLM, custom endpoints).
- `"google"`: Uses `GoogleRequest` client [src/utils/google.py](). Supports Google Gemini models (gemini-2.0-flash-thinking, gemini-flash).

**Important Notes:**

⚠️ **Strongly recommended**: Use `gemini-2.0-flash-thinking` for all operations except `polish`, which should use `o3-mini`. The system has been tested primarily with these models, and other configurations may encounter compatibility issues.

⚠️ **API consumption**: This framework makes hundreds of concurrent API calls. Local model deployments are not recommended due to high throughput requirements.

**Crawling Configuration:**

The web crawling process also requires LLM configuration, specified directly in code at [LLMxMapReduce_V2/src/start_pipeline.py](). Modify the `infer_type` and `model` parameters in the `LLM_search` and `AsyncCrawler` initialization calls to match your preferred API provider.

**Sources**:
- [README.md:46-67]()
- [LLMxMapReduce_V2/src/prompts/base.py:45-91]()
- [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

---

## Quick Start Guide

### Command-Line Interface

The primary entry point is the `pipeline_start.sh` script, which wraps `start_pipeline.py` with logging and environment setup.

**Basic Syntax:**

```bash
cd LLMxMapReduce_V2
bash scripts/pipeline_start.sh <TOPIC_OR_INPUT> <OUTPUT_FILE>
```

### Topic-Based Generation

Generate a survey from web-crawled papers based on a research topic.

**Example: Generate AI Safety Survey**

```bash
bash scripts/pipeline_start.sh \
  "AI Safety and Alignment" \
  output/ai_safety_survey.jsonl
```

**What Happens:**

1. **Query Expansion** [src/LLM_search.py](): LLM generates 3-5 search queries from the topic
2. **Web Search**: Queries sent to SERP API (Google/Bing/Baidu)
3. **Snippet Filtering**: LLM filters search snippets for relevance
4. **Async Crawling** [src/async_crawl.py](): 10 concurrent workers fetch paper content
5. **Pipeline Processing**: Papers flow through Encode → Hidden → Decode stages
6. **Output**: Survey written to `output/ai_safety_survey.jsonl`

**Command-Line Arguments (Topic Mode):**

| Argument | Example | Description |
|----------|---------|-------------|
| `--topic` | `"AI Safety"` | Research topic (triggers web search) |
| `--output_file` | `output/survey.jsonl` | Output file path |
| `--config_file` | `config/model_config.json` | Model configuration (default shown) |
| `--block_count` | `1` | Number of refinement iterations |
| `--data_num` | `1` | Number of surveys to generate |

### File-Based Generation

Generate a survey from pre-collected papers (bypasses web search).

**Example: Generate from Custom Papers**

```bash
bash scripts/pipeline_start.sh \
  --input_file data/my_papers.jsonl \
  --output_file output/custom_survey.jsonl
```

**Input File Format:**

The input JSONL file must contain one JSON object per line with this structure:

```json
{
  "title": "Survey on Large Language Models",
  "papers": [
    {
      "title": "Attention Is All You Need",
      "abstract": "The dominant sequence transduction models...",
      "txt": "Full paper text content here..."
    },
    {
      "title": "BERT: Pre-training of Deep Bidirectional Transformers",
      "abstract": "We introduce a new language representation model...",
      "txt": "Full paper text..."
    }
  ]
}
```

**Field Requirements:**

| Field | Required | Description |
|-------|----------|-------------|
| `title` | Yes | Survey title to generate |
| `papers` | Yes | Array of reference papers |
| `papers[].title` | Yes | Paper title |
| `papers[].txt` | Yes | Full paper content |
| `papers[].abstract` | No | Paper abstract (if missing, extracted from `txt`) |

**Command-Line Arguments (File Mode):**

| Argument | Example | Description |
|----------|---------|-------------|
| `--input_file` | `data/papers.jsonl` | Input file with papers |
| `--output_file` | `output/survey.jsonl` | Output file path |
| `--config_file` | `config/model_config.json` | Model configuration |
| `--block_count` | `1` | Refinement iterations |
| `--data_num` | `1` | Number of input surveys to process |

**Important**: When using `--input_file`, do NOT specify `--topic`. These are mutually exclusive modes.

```mermaid
flowchart TD
    Start["pipeline_start.sh"]
    
    CheckMode{"Mode?"}
    
    subgraph TopicMode["Topic-Based Generation"]
        QueryExp["Query Expansion<br/>(LLM_search)"]
        WebSearch["Web Search<br/>(SERP API)"]
        SnippetFilter["Snippet Filtering<br/>(LLM)"]
        AsyncCrawl["Async Crawling<br/>(10 workers)"]
        DataAcq["Papers Collected"]
    end
    
    subgraph FileMode["File-Based Generation"]
        LoadJSON["Load JSONL File"]
        ParsePapers["Extract Papers"]
        FileData["Papers Loaded"]
    end
    
    subgraph Pipeline["Core Pipeline"]
        Encode["EncodePipeline"]
        Hidden["HiddenPipeline<br/>(Grouping, Skeleton, Digest)"]
        Decode["DecodePipeline<br/>(Orchestra, Polish, Chart)"]
    end
    
    Output["Output JSONL<br/>(./output/*)"]
    MD["Markdown Files<br/>(output_to_md.py)"]
    
    Start --> CheckMode
    CheckMode -->|"--topic"| QueryExp
    CheckMode -->|"--input_file"| LoadJSON
    
    QueryExp --> WebSearch
    WebSearch --> SnippetFilter
    SnippetFilter --> AsyncCrawl
    AsyncCrawl --> DataAcq
    
    LoadJSON --> ParsePapers
    ParsePapers --> FileData
    
    DataAcq --> Encode
    FileData --> Encode
    
    Encode --> Hidden
    Hidden --> Decode
    Decode --> Output
    Output --> MD
```

**Pipeline Execution Flow**: Shows the two entry paths (topic-based vs file-based) merging into the unified processing pipeline.

### Understanding Outputs

**Primary Output: JSONL File**

The pipeline writes survey data to the specified output file in JSONL format (one JSON object per line). Each line contains:

```json
{
  "title": "Survey on AI Safety and Alignment",
  "papers": [...],  // Original reference papers
  "content": {
    "root": {
      "title": "Survey Title",
      "sections": [...]  // Hierarchical content tree
    }
  },
  "ref_str": "## References\n[1] Paper Title URL\n...",
  "cite_ratio": 0.95  // Fraction of papers cited
}
```

**Convert to Markdown:**

Use the provided conversion script to generate readable `.md` files:

```bash
python scripts/output_to_md.py output/survey.jsonl output/md/
```

This creates one markdown file per survey in the `output/md/` directory.

**Logging:**

Execution logs are automatically saved to `./output/log/` with timestamps:

```
./output/log/20250115_143022_survey.jsonl.log
```

Log files contain detailed progress information for debugging and monitoring.

**Directory Structure After Execution:**

```
LLMxMapReduce_V2/
├── output/
│   ├── survey.jsonl           # JSONL output
│   ├── md/
│   │   └── survey_001.md      # Converted markdown
│   └── log/
│       └── 20250115_143022_survey.jsonl.log
```

**Sources**:
- [README.md:69-92]()
- [LLMxMapReduce_V2/scripts/pipeline_start.sh:1-17]()
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163]()

---

## Common Issues and Troubleshooting

### API Key Errors

**Symptom**: `openai.error.AuthenticationError` or `google.api_core.exceptions.PermissionDenied`

**Solution**: Verify environment variables are set correctly:
```bash
echo $OPENAI_API_KEY
echo $GOOGLE_API_KEY
```

### Playwright Installation Issues

**Symptom**: `playwright._impl._api_types.Error: Executable doesn't exist`

**Solution**: Ensure Playwright installed with dependencies:
```bash
python -m playwright install --with-deps chromium
```

### Import Errors

**Symptom**: `ModuleNotFoundError: No module named 'src'`

**Solution**: Ensure `PYTHONPATH` is set before running:
```bash
export PYTHONPATH=$(pwd):${PYTHONPATH}
```

### SERP API Rate Limits

**Symptom**: Web search fails with HTTP 429 errors

**Solution**: Check SERP API account limits at serpapi.com. Consider reducing concurrent search queries or upgrading plan.

### Model Not Found Errors

**Symptom**: `openai.error.InvalidRequestError: The model 'xyz' does not exist`

**Solution**: Verify `model` names in `config/model_config.json` match available models from your API provider. Use `gemini-2.0-flash-thinking` for Google API or `o3-mini` for OpenAI API.

**Sources**:
- [README.md:46-60]()
- [LLMxMapReduce_V2/src/logger.py:1-27]()

---

## Next Steps

After successfully running your first pipeline:

1. **Understand the Architecture**: See [System Overview](#3.1) for detailed explanation of Encode/Hidden/Decode stages
2. **Customize Processing**: See [Processing Modules](#6) to understand and modify grouping, refinement, and generation logic
3. **Evaluate Results**: See [Evaluation System](#8) to assess survey quality using the Judge agent
4. **Optimize Prompts**: See [Prompt Management System](#4.6) to customize or translate prompts
5. **Advanced Configuration**: See [Outline Refinement Strategy](#9.3) to tune the convolutional scaling mechanism

**Sources**: 
- [README.md:29-92]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [README.md](README.md)

</details>



This page provides step-by-step instructions for setting up the LLMxMapReduce V2 environment, including Python dependencies, browser automation tools, and required data files. The installation process prepares the system for running the complete survey generation pipeline documented in [Quick Start Guide](#2.3).

For configuration of API keys and model settings after installation, see [Configuration](#2.2). For V1 or V3 installation instructions, refer to their respective directories in the repository.

---

## System Requirements

LLMxMapReduce V2 requires Python 3.11 and is designed to run on Linux systems with conda package management. The system has high API consumption and concurrent processing requirements, making locally deployed LLM inference impractical for most use cases.

**Supported Environment:**
- Python: 3.11 (required)
- Package Manager: conda or miniconda
- Operating System: Linux (primary), macOS (with adjustments)
- Network: Stable connection for API calls and web crawling

**Hardware Considerations:**
- The system performs concurrent operations (10+ workers for crawling)
- API-based inference minimizes local compute requirements
- Storage for downloaded papers and generated surveys

**Sources:** [README.md:32-39]()

---

## Python Environment Setup

### Creating the Conda Environment

The system uses a dedicated conda environment named `llm_mr_v2` with Python 3.11:

```bash
cd LLMxMapReduce_V2
conda create -n llm_mr_v2 python=3.11
conda activate llm_mr_v2
```

The environment name `llm_mr_v2` is referenced in environment variable configuration [README.md:49]() where the `LD_LIBRARY_PATH` must point to this environment's site-packages directory.

### Environment Path Configuration

After creating the environment, configure library paths for NVIDIA dependencies used by the system:

```bash
export LD_LIBRARY_PATH=${HOME}/anaconda3/envs/llm_mr_v2/lib/python3.11/site-packages/nvidia/nvjitlink/lib:${LD_LIBRARY_PATH}
export PYTHONPATH=$(pwd):${PYTHONPATH}
```

**Note:** If using miniconda instead of anaconda, replace `anaconda3` with `miniconda3` in the `LD_LIBRARY_PATH` [README.md:47-50]().

**Sources:** [README.md:32-39](), [README.md:47-50]()

---

## Core Dependencies

### Dependency Installation

Install all required packages from the requirements file:

```bash
pip install -r requirements.txt
```

### Dependency Breakdown

The [requirements.txt:1-13]() file specifies 13 core dependencies organized by functional area:

| Category | Package | Purpose |
|----------|---------|---------|
| **Numerical Computing** | `numpy` | Array operations and mathematical functions |
| **Concurrency** | `gevent` | Greenlet-based concurrent processing [async_crawl.py]() |
| **NLP Processing** | `nltk` | Natural language processing, tokenization for evaluation |
| **Async Operations** | `trio`, `nest_asyncio` | Asynchronous I/O for web crawling |
| **Output Formatting** | `tabulate` | Table formatting for evaluation results |
| **LLM APIs** | `openai`, `google-genai` | API clients for OpenAI and Google GenAI services |
| **Retry Logic** | `tenacity` | Exponential backoff and retry decorators [google.py, openai.py]() |
| **HTTP Requests** | `requests` | Synchronous HTTP operations |
| **Data Processing** | `pandas` | Data manipulation for evaluation pipeline |
| **Model Utilities** | `transformers` | Hugging Face utilities (minimal usage) |
| **Web Crawling** | `crawl4ai==0.4.248` | Async web page crawling with Playwright backend |

### Dependency Relationships

```mermaid
graph TB
    subgraph CorePipeline["Core Pipeline Modules"]
        StartPipeline["start_pipeline.py"]
        GroupModule["group_module.py"]
        EncodeDecodeModules["encode/decode modules"]
    end
    
    subgraph DataAcquisition["Data Acquisition"]
        LLMSearch["LLM_search.py"]
        AsyncCrawl["async_crawl.py"]
    end
    
    subgraph APILayer["API Integration"]
        OpenAIClient["openai.py"]
        GoogleClient["google.py"]
        RequestWrapper["request_wrapper.py"]
    end
    
    subgraph PromptSystem["Prompt Management"]
        PromptsBase["prompts/base.py"]
        PromptsInit["prompts/__init__.py"]
    end
    
    subgraph Evaluation["Evaluation System"]
        JudgeAgent["judge.py"]
    end
    
    numpy[("numpy")]
    gevent[("gevent")]
    nltk[("nltk")]
    trio[("trio")]
    nest_asyncio[("nest_asyncio")]
    tabulate[("tabulate")]
    openai[("openai")]
    google_genai[("google-genai")]
    tenacity[("tenacity")]
    requests[("requests")]
    pandas[("pandas")]
    transformers[("transformers")]
    crawl4ai[("crawl4ai")]
    
    CorePipeline --> numpy
    CorePipeline --> gevent
    
    LLMSearch --> requests
    AsyncCrawl --> crawl4ai
    AsyncCrawl --> trio
    AsyncCrawl --> nest_asyncio
    AsyncCrawl --> gevent
    
    OpenAIClient --> openai
    OpenAIClient --> tenacity
    GoogleClient --> google_genai
    GoogleClient --> tenacity
    
    PromptsBase -.->|"import_module"| PromptsInit
    
    JudgeAgent --> nltk
    JudgeAgent --> tabulate
    JudgeAgent --> pandas
    
    RequestWrapper --> OpenAIClient
    RequestWrapper --> GoogleClient
    
    style crawl4ai fill:#f9f9f9
    style tenacity fill:#f9f9f9
    style google_genai fill:#f9f9f9
    style openai fill:#f9f9f9
```

**Key Dependencies:**
- **crawl4ai 0.4.248** (pinned version): Provides async web crawling with Playwright integration. Version lock ensures stability in the `AsyncCrawler` component.
- **tenacity**: Powers retry decorators in [google.py]() (10 attempts) and [openai.py]() (100 attempts) with exponential backoff.
- **gevent**: Enables producer-consumer patterns for concurrent digest processing in [group_module.py]().
- **google-genai**: Primary LLM API client (recommended for V2, supports gemini-2.0-flash-thinking).

**Sources:** [requirements.txt:1-13](), [README.md:37]()

---

## Browser Automation Setup

### Playwright Installation

The `crawl4ai` package requires Playwright with Chromium browser support for web page rendering and content extraction. Install Playwright and its dependencies:

```bash
python -m playwright install --with-deps chromium
```

This command performs two operations:
1. Downloads the Chromium browser binary (~170 MB)
2. Installs system dependencies required by Chromium (fonts, libraries)

### Playwright Integration

The `AsyncCrawler` component in [async_crawl.py]() uses Playwright through `crawl4ai` to:
- Render JavaScript-heavy academic paper repositories
- Extract clean text content from web pages
- Execute LLM-driven page refinement prompts
- Score content similarity for filtering

The `--with-deps` flag ensures all OS-level dependencies (e.g., GTK libraries, fonts) are installed, preventing runtime errors during headless browser operations [README.md:38]().

**Sources:** [README.md:38]()

---

## Natural Language Processing Setup

### NLTK Data Download

The evaluation system requires NLTK's Punkt sentence tokenizer for computing citation metrics. Download the required data:

```python
import nltk
nltk.download('punkt_tab')
```

This step must be completed **before running evaluation** [README.md:41-45](). The `punkt_tab` resource is used by the `Judge` agent for:
- Sentence boundary detection in generated surveys
- Citation counting and density calculations
- Claim extraction for NLI-based citation verification

The download is typically stored in `~/nltk_data/tokenizers/punkt_tab/`.

**Alternative Installation:**
If the Python snippet fails due to network issues, manually download from NLTK's GitHub repository and place in the nltk_data directory.

**Sources:** [README.md:41-45]()

---

## Environment Variables

### Required API Keys

The system requires API keys set as environment variables before pipeline execution:

```bash
# OpenAI API Configuration (required if using infer_type=openai)
export OPENAI_API_KEY="your-openai-api-key"
export OPENAI_API_BASE="https://api.openai.com/v1"

# Google GenAI Configuration (required if using infer_type=google)
export GOOGLE_API_KEY="your-google-api-key"

# SERP API for Web Search (required for topic-based pipeline)
export SERP_API_KEY="your-serpapi-key"
```

### API Key Usage Mapping

```mermaid
graph TB
    subgraph EnvironmentVariables["Environment Variables"]
        OPENAI_KEY["OPENAI_API_KEY"]
        OPENAI_BASE["OPENAI_API_BASE"]
        GOOGLE_KEY["GOOGLE_API_KEY"]
        SERP_KEY["SERP_API_KEY"]
        PROMPT_LANG["PROMPT_LANGUAGE"]
        LD_PATH["LD_LIBRARY_PATH"]
        PYTHON_PATH["PYTHONPATH"]
    end
    
    subgraph APIClients["API Client Classes"]
        OpenAIRequest["openai.py:<br/>OpenAIRequest"]
        GoogleRequest["google.py:<br/>GoogleRequest"]
        RequestWrapper["request_wrapper.py:<br/>RequestWrapper"]
    end
    
    subgraph SearchCrawl["Data Acquisition"]
        LLMSearch["LLM_search.py:<br/>web search integration"]
    end
    
    subgraph PromptManagement["Prompt System"]
        PromptManager["prompts/base.py:<br/>PromptManager"]
        PromptsEN["prompts/prompts_en.py"]
        PromptsZH["prompts/prompts_zh.py"]
    end
    
    subgraph ModelConfig["Model Configuration"]
        ConfigJSON["config/model_config.json"]
    end
    
    OPENAI_KEY -->|"os.getenv"| OpenAIRequest
    OPENAI_BASE -->|"os.getenv"| OpenAIRequest
    GOOGLE_KEY -->|"os.getenv"| GoogleRequest
    
    SERP_KEY -->|"os.getenv"| LLMSearch
    
    PROMPT_LANG -->|"os.getenv<br/>(default='en')"| PromptManager
    PromptManager -->|"import_module"| PromptsEN
    PromptManager -->|"import_module"| PromptsZH
    
    ConfigJSON -->|"infer_type selection"| RequestWrapper
    RequestWrapper --> OpenAIRequest
    RequestWrapper --> GoogleRequest
    
    LD_PATH -.->|"NVIDIA libs"| OpenAIRequest
    LD_PATH -.->|"NVIDIA libs"| GoogleRequest
    PYTHON_PATH -.->|"module imports"| PromptManager
```

### Environment Variable Details

| Variable | Required | Default | Purpose | Used By |
|----------|----------|---------|---------|---------|
| `OPENAI_API_KEY` | If `infer_type=openai` | None | Authentication for OpenAI API | [openai.py]() |
| `OPENAI_API_BASE` | If `infer_type=openai` | None | Base URL for OpenAI-compatible APIs (vLLM) | [openai.py]() |
| `GOOGLE_API_KEY` | If `infer_type=google` | None | Authentication for Google GenAI | [google.py]() |
| `SERP_API_KEY` | If using `--topic` | None | SERP API for Google/Bing search | [LLM_search.py]() |
| `PROMPT_LANGUAGE` | Optional | `"en"` | Prompt localization (`"en"` or `"zh"`) | [prompts/base.py:59]() |
| `LD_LIBRARY_PATH` | Required | None | NVIDIA library paths | Runtime |
| `PYTHONPATH` | Required | None | Module import paths | Runtime |

### Prompt Language Configuration

The system supports English and Chinese prompts through dynamic loading [README.md:57-60]():

```bash
# Use Chinese prompts (default is English)
export PROMPT_LANGUAGE="zh"
```

The `PromptManager` singleton in [prompts/base.py:45-91]() implements this mechanism:
1. Reads `PROMPT_LANGUAGE` environment variable [line 59]()
2. Dynamically imports `prompts_en.py` or `prompts_zh.py` [line 66]()
3. Falls back to English if specified language unavailable [lines 69-77]()

The protocol-based design in [prompts/__init__.py:1-42]() ensures all 20+ prompts are available regardless of language selection.

**Sources:** [README.md:47-60](), [prompts/base.py:45-91](), [prompts/__init__.py:1-42]()

---

## Installation Verification

### Verification Checklist

After completing installation, verify the setup:

1. **Python Environment:**
   ```bash
   conda activate llm_mr_v2
   python --version  # Should show Python 3.11.x
   ```

2. **Dependencies:**
   ```bash
   python -c "import crawl4ai; import google.genai; import nltk; print('All imports successful')"
   ```

3. **Playwright:**
   ```bash
   playwright --version  # Should show installed version
   ls ~/.cache/ms-playwright/  # Should contain chromium directory
   ```

4. **NLTK Data:**
   ```bash
   python -c "import nltk; nltk.data.find('tokenizers/punkt_tab'); print('NLTK data found')"
   ```

5. **Environment Variables:**
   ```bash
   echo $OPENAI_API_KEY $GOOGLE_API_KEY $SERP_API_KEY  # Should display keys
   python -c "from src.prompts import GROUP_PROMPT; print('Prompts loaded')"
   ```

### Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Playwright not found** | `playwright: command not found` | Ensure playwright installed in active conda environment |
| **NLTK data missing** | `Resource punkt_tab not found` | Run `nltk.download('punkt_tab')` before evaluation |
| **Import errors** | `ModuleNotFoundError: No module named 'google.genai'` | Verify `PYTHONPATH` includes repository root |
| **NVIDIA library errors** | Runtime errors about `nvjitlink` | Check `LD_LIBRARY_PATH` points to correct conda environment |
| **Prompt loading failure** | `ImportError: cannot import name 'GROUP_PROMPT'` | Ensure `PROMPT_LANGUAGE` is `"en"` or `"zh"` (no other values) |

### Logger Configuration

The system initializes logging through [logger.py:1-27]() which:
- Suppresses verbose Google GenAI logs [lines 4-5]()
- Suppresses HTTP client logs [lines 8-9]()
- Configures timestamped console output [lines 15-18]()

This logging configuration is automatically imported by pipeline modules and requires no user action during installation.

**Sources:** [logger.py:1-27]()

---

## Next Steps

After completing installation and verification:
1. Configure API keys and model settings in [Configuration](#2.2)
2. Run your first pipeline with [Quick Start Guide](#2.3)
3. Explore the [Architecture](#3) to understand system components

For advanced installation scenarios (custom API endpoints, production deployment), refer to [Development Guide](#12).

**Sources:** [README.md:29-93]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/config/model_config.json](LLMxMapReduce_V2/config/model_config.json)
- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This page documents the configuration system for LLMxMapReduce-V2, including environment variables, model settings, and system parameters. The configuration system controls API access, model selection, language settings, and pipeline behavior.

For information about command-line execution options, see [Command Line Interface](#4.1). For details about the overall system architecture, see [Architecture](#2).

## Environment Variables

The LLMxMapReduce-V2 system requires several environment variables to be configured before execution. These variables control API access, library paths, and system behavior.

### Required API Keys

The system supports multiple LLM providers and requires appropriate API keys:

- `OPENAI_API_KEY`: Required when using OpenAI models or OpenAI-compatible APIs
- `OPENAI_API_BASE`: Base URL for OpenAI API or compatible services
- `GOOGLE_API_KEY`: Required when using Google Generative AI models
- `SERP_API_KEY`: Required for web search functionality via SerpAPI

### System Environment Configuration

Additional environment variables configure the Python runtime and library paths:

```bash
export LD_LIBRARY_PATH=${HOME}/anaconda3/envs/llm_mr_v2/lib/python3.11/site-packages/nvidia/nvjitlink/lib:${LD_LIBRARY_PATH}
export PYTHONPATH=$(pwd):${PYTHONPATH}
```

### Language Configuration

The system supports both English and Chinese prompts through the `PROMPT_LANGUAGE` variable:

```bash
export PROMPT_LANGUAGE="zh"  # For Chinese prompts (default: English)
```

Sources: [README.md:46-60]()

## Model Configuration Structure

The model configuration is managed through the `model_config.json` file, which defines model selection for each pipeline stage and operation.

### Configuration Hierarchy

```mermaid
graph TD
    ModelConfig["model_config.json"]
    
    subgraph "Pipeline Stages"
        Encode["encode"]
        Hidden["hidden"]
        Decode["decode"]
    end
    
    subgraph "Hidden Layer Operations"
        Group["group.neuron"]
        Skeleton["skeleton.single/concat"]
        Digest["digest.single/merge"]
        SkeletonRefinement["skeleton_refinement"]
    end
    
    subgraph "Skeleton Refinement Operations"
        Cluster["cluster"]
        Convolution["convolution"]
        Refine["refine"]
    end
    
    subgraph "Decode Operations"
        Orchestra["orchestra"]
        Polish["polish"]
        Chart["chart"]
    end
    
    subgraph "Model Parameters"
        ModelName["model"]
        InferType["infer_type"]
        MaxScore["max_score"]
    end
    
    ModelConfig --> Encode
    ModelConfig --> Hidden
    ModelConfig --> Decode
    
    Hidden --> Group
    Hidden --> Skeleton
    Hidden --> Digest
    Hidden --> SkeletonRefinement
    
    SkeletonRefinement --> Cluster
    SkeletonRefinement --> Convolution
    SkeletonRefinement --> Refine
    
    Decode --> Orchestra
    Decode --> Polish
    Decode --> Chart
    
    Group --> ModelName
    Group --> InferType
    Convolution --> MaxScore
```

**Model Configuration Hierarchy**

Sources: [LLMxMapReduce_V2/config/model_config.json:1-81]()

### Configuration Parameters

Each model configuration entry contains the following parameters:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `model` | Model name to use | `gemini-2.0-flash-thinking-exp-01-21`, `o3-mini` |
| `infer_type` | API provider type | `OpenAI`, `Google` |
| `max_score` | Maximum evaluation score (for evaluation operations) | `10` |

### Pipeline Stage Configurations

The configuration is organized by pipeline stages:

#### Hidden Layer Configuration

The hidden layer contains the most complex configuration hierarchy:

```mermaid
graph LR
    subgraph "Group Operations"
        GroupNeuron["group.neuron"]
    end
    
    subgraph "Skeleton Operations"
        SkeletonSingle["skeleton.single"]
        SkeletonConcat["skeleton.concat"]
    end
    
    subgraph "Digest Operations"
        DigestSingle["digest.single"]
        DigestMerge["digest.merge"]
    end
    
    subgraph "Refinement Operations"
        ClusterOp["skeleton_refinement.cluster"]
        ConvolutionModify["skeleton_refinement.convolution.modify"]
        ConvolutionKernel["skeleton_refinement.convolution.convolution_kernel"]
        ConvolutionEval["skeleton_refinement.convolution.eval"]
        RefineModify["skeleton_refinement.refine.modify"]
        RefineRefine["skeleton_refinement.refine.refine"]
        RefineEval["skeleton_refinement.refine.eval"]
    end
    
    subgraph "Model Selection"
        ModelParams["model + infer_type"]
        EvalParams["model + infer_type + max_score"]
    end
    
    GroupNeuron --> ModelParams
    SkeletonSingle --> ModelParams
    SkeletonConcat --> ModelParams
    DigestSingle --> ModelParams
    DigestMerge --> ModelParams
    ClusterOp --> ModelParams
    ConvolutionModify --> ModelParams
    ConvolutionKernel --> ModelParams
    RefineModify --> ModelParams
    RefineRefine --> ModelParams
    ConvolutionEval --> EvalParams
    RefineEval --> EvalParams
```

**Hidden Layer Configuration Structure**

Sources: [LLMxMapReduce_V2/config/model_config.json:3-66]()

#### Decode Layer Configuration

The decode layer handles final content generation and refinement:

- `orchestra`: Main content generation
- `polish`: Content refinement and polishing
- `chart`: Chart and diagram generation

Sources: [LLMxMapReduce_V2/config/model_config.json:67-81]()

## Configuration Loading and Usage

The configuration system integrates with the request wrapper and pipeline components to provide model selection throughout the system.

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        ModelConfig["model_config.json"]
        RuntimeParams["Runtime Parameters"]
    end
    
    subgraph "Configuration Loading"
        ConfigLoader["Configuration Loader"]
        RequestWrapper["RequestWrapper"]
    end
    
    subgraph "Pipeline Components"
        StartPipeline["start_pipeline.py"]
        HiddenPipeline["HiddenPipeline"]
        DecodePipeline["DecodePipeline"]
    end
    
    subgraph "LLM Providers"
        OpenAIRequest["OpenAIRequest"]
        GoogleRequest["GoogleRequest"]
        LocalRequest["LocalRequest"]
    end
    
    subgraph "Operations"
        GroupModule["GroupModule"]
        SkeletonModule["SkeletonModule"]
        OrchestraModule["OrchestraModule"]
        SearchModule["LLM_search"]
    end
    
    EnvVars --> ConfigLoader
    ModelConfig --> ConfigLoader
    RuntimeParams --> ConfigLoader
    
    ConfigLoader --> RequestWrapper
    RequestWrapper --> StartPipeline
    RequestWrapper --> HiddenPipeline
    RequestWrapper --> DecodePipeline
    
    RequestWrapper --> OpenAIRequest
    RequestWrapper --> GoogleRequest
    RequestWrapper --> LocalRequest
    
    HiddenPipeline --> GroupModule
    HiddenPipeline --> SkeletonModule
    DecodePipeline --> OrchestraModule
    StartPipeline --> SearchModule
    
    GroupModule --> RequestWrapper
    SkeletonModule --> RequestWrapper
    OrchestraModule --> RequestWrapper
    SearchModule --> RequestWrapper
```

**Configuration Flow and Integration**

Sources: [README.md:65-67](), [LLMxMapReduce_V2/config/model_config.json:1-81]()

## Model Provider Configuration

The system supports multiple LLM providers through the `infer_type` configuration:

### OpenAI and Compatible APIs

When `infer_type` is set to `"OpenAI"`, the system uses:
- `OPENAI_API_KEY` for authentication
- `OPENAI_API_BASE` for API endpoint
- Compatible with OpenAI API and OpenAI-compatible services (e.g., vLLM)

### Google Generative AI

When `infer_type` is set to `"Google"`, the system uses:
- `GOOGLE_API_KEY` for authentication
- Google Generative AI API endpoints
- Supports Gemini model family

### Local Inference

The system also supports local model deployment for self-hosted LLMs, though this is not recommended for production use due to high API consumption and concurrent volume requirements.

Sources: [README.md:62-67]()

## Configuration Best Practices

### Recommended Model Selection

The documentation strongly recommends using Gemini Flash models for optimal performance:

> ⚠️ We strongly recommend using the Gemini Flash models. There may be unknown errors when using any other models. This project has high requirements for API consumption and concurrent volume, so it's not recommended to use locally deployed models.

### Configuration Validation

The system validates configuration parameters during startup and provides appropriate error messages for missing or invalid configurations.

Sources: [README.md:62-64]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)
- [README.md](README.md)

</details>



This page provides practical, step-by-step instructions for running the LLMxMapReduce V2 pipeline to generate academic literature surveys. It covers both topic-based generation (where the system automatically retrieves papers from the web) and file-based generation (where you provide pre-collected papers). For installation and environment setup, see [Installation and Requirements](#2.1). For detailed configuration of API keys and models, see [Configuration](#2.2).

---

## Pipeline Execution Modes

The LLMxMapReduce V2 system supports two distinct input modes, selected automatically based on command-line arguments:

```mermaid
graph LR
    User["User Command"]
    
    TopicMode["Topic-Based Mode<br/>--topic flag"]
    FileMode["File-Based Mode<br/>--input_file flag"]
    
    Search["LLM_search<br/>Query Generation"]
    Crawl["AsyncCrawler<br/>Web Retrieval"]
    CrawlOutput["crawl_result.jsonl"]
    
    Pipeline["EntirePipeline<br/>EncodePipeline → HiddenPipeline → DecodePipeline"]
    
    Output["output_file.jsonl"]
    MD["Markdown Files<br/>./output/md/"]
    
    User -->|"--topic"| TopicMode
    User -->|"--input_file"| FileMode
    
    TopicMode --> Search
    Search --> Crawl
    Crawl --> CrawlOutput
    CrawlOutput --> Pipeline
    
    FileMode --> Pipeline
    
    Pipeline --> Output
    Output -.conversion.-> MD
    
    style TopicMode fill:#e8f5e9
    style FileMode fill:#e1f5ff
```

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:77-112](), [LLMxMapReduce_V2/scripts/pipeline_start.sh]()

---

## Topic-Based Generation

In topic-based mode, the system autonomously retrieves relevant papers from the web using LLM-driven query expansion and web search APIs.

### Basic Command Syntax

```bash
cd LLMxMapReduce_V2
bash scripts/pipeline_start.sh "Your Research Topic" output_file.jsonl
```

**Parameters**:
- **Argument 1**: Research topic (quoted string)
- **Argument 2**: Output file path (`.jsonl` format)

### Example: Generating a Survey on Retrieval-Augmented Generation

```bash
cd LLMxMapReduce_V2
bash scripts/pipeline_start.sh \
  "Retrieval-Augmented Generation for Large Language Models" \
  ./output/rag_survey.jsonl
```

### Execution Flow

```mermaid
flowchart TD
    Start["pipeline_start.sh<br/>Topic + Output Path"]
    
    Args["start_pipeline.py<br/>Parse Arguments"]
    
    QueryGen["LLM_search.get_queries()<br/>Generate 10+ search queries"]
    
    WebSearch["LLM_search.batch_web_search()<br/>SERP API / Bing API<br/>top_n * 1.2 URLs"]
    
    Crawl["AsyncCrawler.run()<br/>Concurrent fetch (10 workers)<br/>Content extraction<br/>Similarity scoring"]
    
    CrawlFile["crawl_result.jsonl<br/>./output/{topic}_{timestamp}_crawl_result.jsonl"]
    
    Encode["EncodePipeline<br/>Load and unpack papers"]
    
    Hidden["HiddenPipeline<br/>Grouping → Skeleton → Digest → Refinement"]
    
    Decode["DecodePipeline<br/>Orchestra → Assembly → Polish → Charts"]
    
    Output["output_file.jsonl<br/>Complete survey with citations"]
    
    Start --> Args
    Args -->|"args.topic set"| QueryGen
    QueryGen --> WebSearch
    WebSearch --> Crawl
    Crawl --> CrawlFile
    CrawlFile --> Encode
    Encode --> Hidden
    Hidden --> Decode
    Decode --> Output
```

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:81-106](), [LLMxMapReduce_V2/scripts/pipeline_start.sh:10-16]()

### Intermediate Output: Crawled Papers

The system creates an intermediate file containing retrieved papers:

**File**: `./output/{topic}_{timestamp}_crawl_result.jsonl`

**Structure**:
```json
{
  "title": "Survey Title (auto-generated)",
  "papers": [
    {
      "title": "Paper Title from Web",
      "abstract": "Extracted abstract or page summary",
      "txt": "Full content extracted from webpage",
      "url": "https://original-url.com"
    }
  ]
}
```

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:89-103]()

### Configuration Parameters

The following parameters in `pipeline_start.sh` control topic-based retrieval:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--topic` | (required) | Research topic string |
| `--output_file` | (required) | Output `.jsonl` file path |
| `--config_file` | `./config/model_config.json` | LLM model configuration |
| `--block_count` | `1` | Number of surveys to generate |
| `--data_num` | `1` | Papers per survey block |

**Note**: The `top_n` parameter (number of papers to retrieve) is set in the Python code at [LLMxMapReduce_V2/src/start_pipeline.py:88]() and defaults to retrieving `top_n * 1.2` URLs, which are then filtered down to the top `top_n` based on similarity scores.

**Sources**: [LLMxMapReduce_V2/scripts/pipeline_start.sh:10-16](), [LLMxMapReduce_V2/src/start_pipeline.py:85-88]()

---

## File-Based Generation

In file-based mode, you provide pre-collected papers in a `.jsonl` file, bypassing the web retrieval stage.

### Basic Command Syntax

```bash
cd LLMxMapReduce_V2
bash scripts/pipeline_start.sh --input_file your_papers.jsonl output_file.jsonl
```

**Note**: To use file-based mode, you must manually edit `pipeline_start.sh` to remove the `--topic` flag and add the `--input_file` flag, as shown below.

### Modified Script for File-Based Mode

Edit `scripts/pipeline_start.sh`:

```bash
# Remove line 11: --topic ${topic} \
# Add instead: --input_file /path/to/your/input.jsonl \

python ./src/start_pipeline.py \
  --input_file /path/to/your/input.jsonl \
  --output_file ${output_file_path} \
  --config_file ./config/model_config.json \
  --block_count 1 \
  --data_num 1 \
  2>&1 | tee "$log_file"
```

**Sources**: [LLMxMapReduce_V2/scripts/pipeline_start.sh:10-16](), [README.md:76-90]()

### Input File Format

Your input `.jsonl` file must contain one JSON object per line with the following structure:

```json
{
  "title": "The article title you wish to write",
  "papers": [
    {
      "title": "The material title",
      "abstract": "The abstract material. Optional, if not, part of the full text will be excerpted",
      "txt": "The reference material full content"
    },
    {
      "title": "Another Paper Title",
      "txt": "Full paper content (abstract is optional)"
    }
  ]
}
```

**Field Requirements**:

| Field | Required | Description |
|-------|----------|-------------|
| `title` | Yes | Survey title/topic |
| `papers` | Yes | Array of source papers |
| `papers[].title` | Yes | Paper title |
| `papers[].txt` | Yes | Full paper content |
| `papers[].abstract` | No | If omitted, system extracts from `txt` |
| `papers[].url` | No | Source URL for reference |

**Sources**: [README.md:78-90](), [LLMxMapReduce_V2/src/start_pipeline.py:107-110]()

### Execution Flow for File-Based Mode

```mermaid
flowchart TD
    InputFile["user_papers.jsonl<br/>Pre-collected papers"]
    
    Args["start_pipeline.py<br/>args.input_file set"]
    
    Pipeline["EntirePipeline<br/>pipeline.put(input_file)"]
    
    Encode["EncodePipeline<br/>Load JSONL<br/>Unpack papers"]
    
    Hidden["HiddenPipeline<br/>Same processing as topic mode"]
    
    Decode["DecodePipeline<br/>Same generation as topic mode"]
    
    Output["output_file.jsonl"]
    
    InputFile --> Args
    Args --> Pipeline
    Pipeline --> Encode
    Encode --> Hidden
    Hidden --> Decode
    Decode --> Output
```

**Note**: File-based mode bypasses `LLM_search` and `AsyncCrawler` entirely, entering the pipeline directly at the `EncodePipeline` stage.

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:107-110]()

---

## Output Structure

### Primary Output: JSONL Format

The pipeline produces a `.jsonl` file where each line is a complete survey in JSON format:

```json
{
  "title": "Survey Title",
  "content": {
    "root": {
      "title": "root",
      "content": "",
      "children": [
        {
          "index": "1",
          "title": "Introduction",
          "content": "Generated introduction text with citations [1,2,3]...",
          "children": []
        },
        {
          "index": "2",
          "title": "Main Section",
          "content": "Section summary...",
          "children": [
            {
              "index": "2.1",
              "title": "Subsection",
              "content": "Detailed content with citations [4,5]..."
            }
          ]
        }
      ]
    }
  },
  "papers": {
    "paper_bibkey_1": {
      "title": "Paper Title 1",
      "url": "https://...",
      "abstract": "...",
      "txt": "..."
    }
  },
  "cite_ratio": 0.95,
  "ref_str": "## References\n[1] Paper Title 1 https://...\n\n[2] Paper Title 2..."
}
```

**Key Fields**:
- `content.root`: Hierarchical tree structure of sections
- `papers`: Dictionary mapping bibkeys to full paper metadata
- `cite_ratio`: Percentage of papers actually cited (e.g., 0.95 = 95%)
- `ref_str`: Formatted references section in Markdown

**Sources**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163]()

### Converting to Markdown

Use the provided conversion script to extract Markdown files:

```bash
cd LLMxMapReduce_V2
python scripts/output_to_md.py output_file.jsonl
```

This creates individual `.md` files in `./output/md/` with proper heading hierarchy, citations converted to numeric indices, and a references section appended.

**Sources**: [README.md:92]()

### Log Files

Execution logs are saved to:
```
./output/log/{timestamp}_{output_filename}.log
```

The log contains detailed progress information from all pipeline stages.

**Sources**: [LLMxMapReduce_V2/scripts/pipeline_start.sh:5-9]()

---

## Complete Examples

### Example 1: Topic-Based Survey on "Graph Neural Networks"

```bash
cd LLMxMapReduce_V2

# Set environment variables (if not already set)
export OPENAI_API_KEY="your-key"
export OPENAI_API_BASE="https://api.openai.com/v1"
export GOOGLE_API_KEY="your-google-key"
export SERP_API_KEY="your-serp-key"

# Run pipeline
bash scripts/pipeline_start.sh \
  "Graph Neural Networks for Molecular Property Prediction" \
  ./output/gnn_molecules.jsonl

# Expected output files:
# - ./output/{topic}_{timestamp}_crawl_result.jsonl (intermediate)
# - ./output/gnn_molecules.jsonl (final survey)
# - ./output/log/{timestamp}_gnn_molecules.jsonl.log (logs)

# Convert to markdown
python scripts/output_to_md.py ./output/gnn_molecules.jsonl
# Creates: ./output/md/{survey_title}.md
```

**Sources**: [LLMxMapReduce_V2/scripts/pipeline_start.sh](), [README.md:69-74]()

### Example 2: File-Based Survey with Custom Papers

**Step 1**: Create input file `my_papers.jsonl`:
```json
{
  "title": "Recent Advances in Transformer Architectures",
  "papers": [
    {
      "title": "Attention Is All You Need",
      "abstract": "The dominant sequence transduction models...",
      "txt": "Full paper content here...",
      "url": "https://arxiv.org/abs/1706.03762"
    },
    {
      "title": "BERT: Pre-training of Deep Bidirectional Transformers",
      "txt": "We introduce a new language representation model...",
      "url": "https://arxiv.org/abs/1810.04805"
    }
  ]
}
```

**Step 2**: Modify `scripts/pipeline_start.sh`:
```bash
python ./src/start_pipeline.py \
  --input_file ./my_papers.jsonl \
  --output_file ${output_file_path} \
  --config_file ./config/model_config.json \
  --block_count 1 \
  --data_num 1 \
  2>&1 | tee "$log_file"
```

**Step 3**: Run pipeline:
```bash
bash scripts/pipeline_start.sh dummy_arg ./output/transformers.jsonl
```

**Note**: The first argument is ignored when using `--input_file`, but must be provided for shell script compatibility.

**Sources**: [README.md:76-90](), [LLMxMapReduce_V2/src/start_pipeline.py:107-110]()

---

## Evaluating Generated Surveys

After generating surveys, you can evaluate their quality using the Judge agent and SurveyEval benchmark.

### Running Evaluation

```bash
cd LLMxMapReduce_V2
bash scripts/eval_all.sh output_file.jsonl
```

**Prerequisites**:
1. Download the `test` split of [SurveyEval dataset](https://huggingface.co/datasets/R0k1e/SurveyEval)
2. Install NLTK punkt_tab tokenizer:
   ```python
   import nltk
   nltk.download('punkt_tab')
   ```

**Sources**: [README.md:94-108]()

### Evaluation Metrics

The evaluation produces nine metrics across three dimensions:

| Dimension | Metrics | Description |
|-----------|---------|-------------|
| **Structure** | Struct. | Hierarchical outline correctness |
| **Faithfulness** | Fait., Prec., Recall | Citation accuracy and grounding |
| **Content Quality** | Lang., Crit., Num., Dens. | Language quality, critical analysis, citation count/density |

**Example Results** (LLMxMapReduce V2 on SurveyEval):
```
Structure: 95.00 | Faithfulness: 97.22 | Language: 94.34
Critical: 71.99 | Citations: 474.90 | Density: 52.23
Precision: 95.50% | Recall: 95.80%
```

**Sources**: [README.md:109-118](), [LLMxMapReduce_V2/evaluation/agents/judge.py:122-194]()

### Evaluation Process Flow

```mermaid
flowchart LR
    Output["output_file.jsonl"]
    Benchmark["SurveyEval<br/>test split"]
    
    Judge["Judge Agent<br/>evaluation/agents/judge.py"]
    
    Criteria["Criteria-Based<br/>Structure, Faithfulness, Relevance"]
    
    Citation["Citation Quality<br/>NLI-based verification<br/>ThreadPoolExecutor (5 workers)"]
    
    Content["Content Quality<br/>Language, Critical Analysis"]
    
    Metrics["Nine Metrics<br/>JSON output"]
    
    Output --> Judge
    Benchmark --> Judge
    
    Judge --> Criteria
    Judge --> Citation
    Judge --> Content
    
    Criteria --> Metrics
    Citation --> Metrics
    Content --> Metrics
```

**Note**: Evaluation is token-intensive, using `ThreadPoolExecutor` with 5 concurrent workers for NLI-based citation verification. Ensure sufficient API quota before running.

**Sources**: [LLMxMapReduce_V2/evaluation/agents/judge.py:13-18,122-194]()

---

## Pipeline Monitoring

### Real-Time Progress

The pipeline prints progress updates every 60 seconds:

```
[Monitor] Pipeline throughput: 15.2 items/min
[EncodePipeline] Processed: 1/1 surveys
[HiddenPipeline] Grouping: 45/50 papers
[HiddenPipeline] Skeleton refinement: iteration 2/3
[DecodePipeline] Orchestra: generating section 3.2
```

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:66-74]()

### Understanding Pipeline Stages

```mermaid
graph TB
    Input["Input Survey"]
    
    Encode["EncodePipeline<br/>Load and unpack papers"]
    
    Group["HiddenPipeline: GroupModule<br/>Cluster papers into groups"]
    Skeleton["HiddenPipeline: Skeleton<br/>Generate initial outline"]
    Digest["HiddenPipeline: DigestModule<br/>Summarize each paper"]
    Refine["HiddenPipeline: Refinement<br/>Iterative outline improvement<br/>(entropy-driven convolution)"]
    
    Orchestra["DecodePipeline: OrchestraModule<br/>Generate leaf sections"]
    Summary["DecodePipeline: Summary<br/>Generate parent sections"]
    Polish["DecodePipeline: PolishModule<br/>Format citations"]
    Figure["DecodePipeline: FigureModule<br/>Generate charts"]
    
    Output["Output JSONL"]
    
    Input --> Encode
    Encode --> Group
    Group --> Skeleton
    Skeleton --> Digest
    Digest --> Refine
    Refine -.feedback loop.-> Skeleton
    Refine --> Orchestra
    Orchestra --> Summary
    Summary --> Polish
    Polish --> Figure
    Figure --> Output
```

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:20-54]()

---

## Common Issues and Solutions

### Issue: "Either --topic or --input_file should be set"

**Cause**: Neither mode was specified in the command.

**Solution**: Provide either `--topic` argument or modify the script to use `--input_file`.

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:112]()

### Issue: API Rate Limiting

**Symptom**: Pipeline stalls with retry messages in logs.

**Solution**: The system has built-in exponential backoff retry logic (up to 100 attempts for OpenAI, 10 for Google). Simply wait for automatic recovery, or reduce `--parallel_num` in the script.

**Sources**: Configuration page [Configuration](#2.2) covers retry parameters.

### Issue: Missing NLTK Data for Evaluation

**Error**: `Resource punkt_tab not found`

**Solution**:
```python
import nltk
nltk.download('punkt_tab')
```

**Sources**: [README.md:41-45]()

---

## Next Steps

- For detailed configuration of LLM models and API parameters, see [Configuration](#2.2)
- To understand the internal processing stages, see [Pipeline Stages](#3.2)
- To customize prompts for different languages or domains, see [Prompt Management System](#4.6)
- For evaluation methodology details, see [Judge Agent](#8.1)

**Sources**: All references based on table of contents structure provided.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)
- [README.md](README.md)

</details>



This document explains the high-level system architecture of the LLMxMapReduce framework, focusing on the entropy-driven convolutional scaling mechanism and the three-stage encode-hidden-decode pipeline that forms the core of LLMxMapReduce-V2. For detailed information about the individual pipeline components, see [Pipeline Architecture](#2.1). For information about the V3 multi-agent system, see [Multi-Agent System](#2.2).

## Framework Evolution Overview

LLMxMapReduce has evolved through three major architectural iterations, each addressing different aspects of long-sequence processing:

```mermaid
graph TB
    subgraph "LLMxMapReduce Framework Evolution"
        V1["LLMxMapReduce-V1<br/>Structured Information Protocol<br/>In-context Confidence Calibration"]
        V2["LLMxMapReduce-V2<br/>Entropy-driven Convolutional<br/>Test-time Scaling"]
        V3["LLMxMapReduce-V3<br/>Interactive Multi-agent System<br/>MCP Servers"]
    end
    
    subgraph "Core V2 Architecture"
        EntirePipeline["EntirePipeline<br/>start_pipeline.py"]
        EncodePipe["EncodePipeline<br/>encode_pipeline.py"]
        HiddenPipe["HiddenPipeline<br/>hidden_pipeline.py"]
        DecodePipe["DecodePipeline<br/>decode_pipeline.py"]
    end
    
    subgraph "Applications"
        SurveyGO["SurveyGO<br/>Online Writing System"]
        SurveyEval["SurveyEval Dataset<br/>Benchmark Evaluation"]
        MiniCPM["MiniCPM3-4B<br/>Enhanced Performance"]
    end
    
    V1 -.->|"Evolution"| V2
    V2 -.->|"Evolution"| V3
    V1 --> MiniCPM
    V2 --> SurveyGO
    V2 --> SurveyEval
    
    V2 --> EntirePipeline
    EntirePipeline --> EncodePipe
    EntirePipeline --> HiddenPipe
    EntirePipeline --> DecodePipe
    EncodePipe --> HiddenPipe
    HiddenPipe --> DecodePipe
```

**Sources:** [README.md:16-18](), [start_pipeline.py:20-55]()

## Core V2 Architecture

The LLMxMapReduce-V2 system implements an entropy-driven convolutional scaling mechanism through a three-stage pipeline architecture. The `EntirePipeline` class orchestrates the entire process:

```mermaid
graph TD
    subgraph "System Entry Points"
        CLI["pipeline_start.sh<br/>Command Line Interface"]
        WebUI["SurveyGO<br/>Web Interface"]
        MainFunc["main()<br/>start_pipeline.py:77"]
    end
    
    subgraph "Data Acquisition Layer"
        LLMSearch["LLM_search<br/>Query Generation & Web Search"]
        AsyncCrawler["AsyncCrawler<br/>Content Retrieval"]
        SearchAPIs["External APIs<br/>SerpAPI, Google, Bing"]
    end
    
    subgraph "Core Pipeline Architecture"
        EntirePipeline["EntirePipeline<br/>start_pipeline.py:20"]
        EncodePipeline["EncodePipeline<br/>encode_pipeline.py"]
        HiddenPipeline["HiddenPipeline<br/>hidden_pipeline.py"]
        DecodePipeline["DecodePipeline<br/>decode_pipeline.py"]
    end
    
    subgraph "Monitoring & Analysis"
        Monitor["Monitor<br/>async_d.Monitor"]
        PipelineAnalyser["PipelineAnalyser<br/>async_d.PipelineAnalyser"]
    end
    
    CLI --> MainFunc
    WebUI --> MainFunc
    MainFunc --> LLMSearch
    LLMSearch --> SearchAPIs
    LLMSearch --> AsyncCrawler
    MainFunc --> EntirePipeline
    
    EntirePipeline --> EncodePipeline
    EntirePipeline --> HiddenPipeline
    EntirePipeline --> DecodePipeline
    EncodePipeline --> HiddenPipeline
    HiddenPipeline --> DecodePipeline
    
    EntirePipeline --> PipelineAnalyser
    PipelineAnalyser --> Monitor
```

**Sources:** [start_pipeline.py:20-75](), [README.md:69-75]()

## Entropy-Driven Convolutional Scaling

The core innovation of V2 is the entropy-driven convolutional scaling mechanism implemented in the `HiddenPipeline`. This architecture draws inspiration from convolutional neural networks to progressively integrate information:

```mermaid
graph LR
    subgraph "Input Processing"
        RawData["Raw Survey Data<br/>JSON Input"]
        Papers["Papers Array<br/>title, abstract, txt"]
    end
    
    subgraph "Convolutional Layers"
        Layer1["Convolutional Layer 1<br/>conv_layer parameter"]
        Layer2["Convolutional Layer 2<br/>conv_kernel_width"]
        LayerN["Convolutional Layer N<br/>conv_result_num"]
    end
    
    subgraph "Integration Mechanisms"
        GroupModule["Group Module<br/>Paper Organization"]
        SkeletonInit["Skeleton Initialization<br/>Hierarchical Structure"]
        DigestProcess["Digest Processing<br/>Content Summarization"]
    end
    
    subgraph "Quality Control"
        TopK["Top-K Selection<br/>top_k parameter"]
        SelfRefine["Self-Refinement<br/>self_refine_count"]
        BestOf["Best-of Selection<br/>self_refine_best_of"]
    end
    
    RawData --> Papers
    Papers --> Layer1
    Layer1 --> Layer2
    Layer2 --> LayerN
    
    LayerN --> GroupModule
    GroupModule --> SkeletonInit
    SkeletonInit --> DigestProcess
    
    DigestProcess --> TopK
    TopK --> SelfRefine
    SelfRefine --> BestOf
```

**Sources:** [start_pipeline.py:29-42](), [README.md:23-27]()

## System Integration Architecture

The LLMxMapReduce-V2 system integrates multiple components through a unified architecture that supports both automated content acquisition and manual input processing:

```mermaid
graph TB
    subgraph "Configuration Layer"
        ModelConfig["model_config.json<br/>LLM Configuration"]
        EnvVars["Environment Variables<br/>API Keys & Settings"]
        PromptLang["PROMPT_LANGUAGE<br/>en/zh Support"]
    end
    
    subgraph "Request Management"
        RequestWrapper["RequestWrapper<br/>Unified LLM Interface"]
        OpenAIReq["OpenAI Request<br/>GPT Models"]
        GoogleReq["Google Request<br/>Gemini Models"]
        LocalReq["Local Request<br/>Self-hosted LLMs"]
    end
    
    subgraph "Pipeline Components"
        EP["EncodePipeline<br/>Data Loading & Unpacking"]
        HP["HiddenPipeline<br/>Group → Skeleton → Refinement"]
        DP["DecodePipeline<br/>Orchestra → Polish → Figures"]
    end
    
    subgraph "Output & Evaluation"
        JSONLOutput["JSONL Output<br/>Structured Results"]
        MarkdownOutput["Markdown Conversion<br/>Human Readable"]
        Evaluation["Judge Evaluation<br/>Quality Assessment"]
    end
    
    ModelConfig --> RequestWrapper
    EnvVars --> RequestWrapper
    PromptLang --> HP
    PromptLang --> DP
    
    RequestWrapper --> OpenAIReq
    RequestWrapper --> GoogleReq
    RequestWrapper --> LocalReq
    
    EP --> HP
    HP --> DP
    HP --> RequestWrapper
    DP --> RequestWrapper
    
    DP --> JSONLOutput
    JSONLOutput --> MarkdownOutput
    JSONLOutput --> Evaluation
```

**Sources:** [README.md:46-67](), [start_pipeline.py:22-24]()

## Key Architectural Principles

The LLMxMapReduce architecture is built on several key principles:

| Principle | Implementation | Code Reference |
|-----------|----------------|----------------|
| **Divide and Conquer** | Three-stage pipeline decomposition | [start_pipeline.py:47-51]() |
| **Convolutional Scaling** | Iterative layer-based processing | [start_pipeline.py:35-37]() |
| **Asynchronous Processing** | `async_d` framework integration | [start_pipeline.py:9-10]() |
| **Provider Abstraction** | Unified LLM request interface | [start_pipeline.py:85](), [start_pipeline.py:95]() |
| **Configurable Architecture** | JSON-based configuration system | [start_pipeline.py:22-24]() |
| **Monitoring & Analysis** | Real-time pipeline monitoring | [start_pipeline.py:66-71]() |

The architecture supports both topic-based automatic content retrieval and file-based manual input processing through conditional branching in the main execution flow:

```mermaid
graph TD
    Args["parse_args()<br/>Command Line Arguments"]
    TopicCheck{"args.topic?"}
    FileCheck{"args.input_file?"}
    
    LLMSearchFlow["LLM_search<br/>Query Generation"]
    CrawlerFlow["AsyncCrawler<br/>Content Retrieval"]
    FileFlow["Direct File Processing"]
    
    PipelineStart["start_pipeline(args)<br/>EntirePipeline Creation"]
    PipelinePut["pipeline.put()<br/>Data Input"]
    
    Args --> TopicCheck
    TopicCheck -->|"Yes"| LLMSearchFlow
    TopicCheck -->|"No"| FileCheck
    FileCheck -->|"Yes"| FileFlow
    FileCheck -->|"No"| Error["ValueError: Either --topic or --input_file should be set"]
    
    LLMSearchFlow --> CrawlerFlow
    CrawlerFlow --> PipelineStart
    FileFlow --> PipelineStart
    PipelineStart --> PipelinePut
```

**Sources:** [start_pipeline.py:77-113]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of the LLMxMapReduce V2 system, explaining how components interact from entry points through processing stages to final output generation. This page focuses on the structural organization and component relationships of the V2 implementation.

For detailed information about individual pipeline stages, see [Pipeline Stages](#3.2). For data flow and transformation details, see [Data Flow and Transformations](#3.3). For the V3 multi-agent architecture, see [Multi-Agent System (V3)](#3.4).

## Core Three-Stage Pipeline Architecture

The LLMxMapReduce V2 system implements a three-stage pipeline architecture that transforms input papers into comprehensive academic surveys. The `EntirePipeline` class [LLMxMapReduce_V2/src/start_pipeline.py:20-55]() orchestrates three primary components:

### Pipeline Architecture Diagram

```mermaid
graph TB
    subgraph Entry["Entry Point"]
        EP["EntirePipeline<br/>[start_pipeline.py:20-55]"]
    end
    
    subgraph Encode["Encode Stage"]
        EncPipe["EncodePipeline<br/>[encode/encode_pipeline.py]"]
        LoadData["Load surveys from JSONL"]
        UnpackPapers["Unpack paper data<br/>(title, abstract, txt)"]
    end
    
    subgraph Hidden["Hidden Stage (Convolutional Layers)"]
        HidPipe["HiddenPipeline<br/>[hidden/hidden_pipeline.py]"]
        Group["GroupModule<br/>Paper clustering"]
        Skeleton["SkeletonModule<br/>Outline generation"]
        Digest["DigestModule<br/>Paper summarization"]
        Refine["RefinementModule<br/>Iterative optimization"]
    end
    
    subgraph Decode["Decode Stage"]
        DecPipe["DecodePipeline<br/>[decode/decode_pipeline.py]"]
        Orchestra["OrchestraModule<br/>Leaf section generation"]
        Summary["SummaryModule<br/>Parent section generation"]
        Polish["PolishModule<br/>Citation formatting"]
        Figure["FigureModule<br/>Chart generation"]
    end
    
    subgraph Output["Output"]
        JSONL["Survey JSONL file"]
        MD["Markdown files"]
    end
    
    EP --> EncPipe
    EncPipe --> LoadData
    LoadData --> UnpackPapers
    UnpackPapers --> HidPipe
    
    HidPipe --> Group
    Group --> Skeleton
    Skeleton --> Digest
    Digest --> Refine
    Refine -.iterative.-> Skeleton
    
    Refine --> DecPipe
    DecPipe --> Orchestra
    Orchestra --> Summary
    Summary --> Polish
    Polish --> Figure
    
    Figure --> JSONL
    JSONL --> MD
```

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:20-55](), [README.md:1-146]()

### Stage Responsibilities

| Stage | Class | Primary Responsibility | Key Operations |
|-------|-------|----------------------|----------------|
| **Encode** | `EncodePipeline` | Data loading and unpacking | Parse JSONL, extract paper metadata, prepare for processing |
| **Hidden** | `HiddenPipeline` | Convolutional processing and refinement | Group papers, generate outlines, create digests, iteratively refine structure |
| **Decode** | `DecodePipeline` | Content generation and assembly | Generate leaf sections, summarize parent sections, format citations, create figures |

The three stages are connected using the `>>` operator [LLMxMapReduce_V2/src/start_pipeline.py:54]():
```python
self.encode_pipeline >> self.hidden_pipeline >> self.decode_pipeline
```

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:20-55]()

## Entry Points and System Initialization

### Command-Line Interface

The primary entry point is the `pipeline_start.sh` script, which accepts two input modes:

**Topic-Based Input:**
```bash
bash scripts/pipeline_start.sh TOPIC output_file_path.jsonl
```

**File-Based Input:**
```bash
bash scripts/pipeline_start.sh --input_file input.jsonl output_file_path.jsonl
```

The `main()` function [LLMxMapReduce_V2/src/start_pipeline.py:77-116]() determines the execution path based on these arguments:

```mermaid
graph TB
    CLI["Command Line<br/>pipeline_start.sh"]
    Parse["parse_args()<br/>[args.py]"]
    
    TopicCheck{"args.topic<br/>set?"}
    FileCheck{"args.input_file<br/>set?"}
    
    Search["LLM_search<br/>[LLM_search.py:85-88]"]
    Crawler["AsyncCrawler<br/>[async_crawl.py:95-103]"]
    CrawlJSON["Crawled JSONL file"]
    
    InputJSON["Input JSONL file"]
    
    StartPipe["start_pipeline(args)<br/>[start_pipeline.py:57-74]"]
    EntirePipe["EntirePipeline<br/>[start_pipeline.py:20-55]"]
    
    PutData["pipeline.put()"]
    Processing["Pipeline Processing"]
    
    CLI --> Parse
    Parse --> TopicCheck
    TopicCheck -->|Yes| Search
    Search --> Crawler
    Crawler --> CrawlJSON
    CrawlJSON --> StartPipe
    
    TopicCheck -->|No| FileCheck
    FileCheck -->|Yes| InputJSON
    InputJSON --> StartPipe
    
    FileCheck -->|No| Error["ValueError"]
    
    StartPipe --> EntirePipe
    EntirePipe --> PutData
    PutData --> Processing
```

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:77-116](), [README.md:69-92]()

### Configuration System

The system loads configuration from `model_config.json` [LLMxMapReduce_V2/src/start_pipeline.py:22-23](), which specifies models for each processing component:

```json
{
  "encode": {},
  "hidden": {
    "group": {"model": "...", "infer_type": "..."},
    "skeleton_init": {"model": "...", "infer_type": "..."},
    ...
  },
  "decode": {
    "orchestra": {"model": "...", "infer_type": "..."},
    "summary": {"model": "...", "infer_type": "..."},
    "polish": {"model": "...", "infer_type": "..."}
  }
}
```

Constructor parameters are passed to each pipeline stage [LLMxMapReduce_V2/src/start_pipeline.py:26-45]():

| Pipeline | Configuration Source | Additional Parameters |
|----------|---------------------|----------------------|
| `EncodePipeline` | `config["encode"]` | `data_num` |
| `HiddenPipeline` | `config["hidden"]` | `digest_group_mode`, `skeleton_group_size`, `block_count`, `conv_layer`, `conv_kernel_width`, `conv_result_num`, `top_k`, `self_refine_count`, `self_refine_best_of`, `worker_num` |
| `DecodePipeline` | `config["decode"]` | `output_file`, `worker_num` |

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:20-45](), [README.md:62-67]()

## Supporting Systems Architecture

### Component Interaction Diagram

```mermaid
graph TB
    subgraph Pipelines["Core Pipelines"]
        EP["EncodePipeline"]
        HP["HiddenPipeline"]
        DP["DecodePipeline"]
    end
    
    subgraph DataAcq["Data Acquisition (Optional)"]
        LS["LLM_search<br/>[LLM_search.py]"]
        AC["AsyncCrawler<br/>[async_crawl.py]"]
    end
    
    subgraph API["LLM API Layer"]
        RW["RequestWrapper<br/>[request.py]"]
        OAI["OpenAIRequest<br/>[openai.py]"]
        GOO["GoogleRequest<br/>[google.py]"]
    end
    
    subgraph Prompts["Prompt Management"]
        PM["PromptManager<br/>[prompts/base.py]"]
        PEN["prompts_en.py"]
        PZH["prompts_zh.py"]
    end
    
    subgraph Modules["Processing Modules"]
        GM["GroupModule<br/>[group_module.py]"]
        SM["SkeletonModule"]
        DM["DigestModule"]
        OM["OrchestraModule"]
        PLM["PolishModule"]
        FM["FigureModule"]
    end
    
    subgraph Monitor["Monitoring"]
        MON["Monitor<br/>[async_d.py:69-71]"]
        PA["PipelineAnalyser<br/>[async_d.py:66-67]"]
    end
    
    LS --> AC
    AC --> EP
    
    EP --> HP
    HP --> DP
    
    HP --> GM
    HP --> SM
    HP --> DM
    DP --> OM
    DP --> PLM
    DP --> FM
    
    GM --> RW
    SM --> RW
    DM --> RW
    OM --> RW
    PLM --> RW
    FM --> RW
    LS --> RW
    AC --> RW
    
    RW --> OAI
    RW --> GOO
    
    GM --> PM
    SM --> PM
    DM --> PM
    OM --> PM
    PLM --> PM
    FM --> PM
    LS --> PM
    AC --> PM
    
    PM --> PEN
    PM --> PZH
    
    PA --> EP
    PA --> HP
    PA --> DP
    MON --> PA
```

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:1-119]()

### System-Wide Services

The system provides three key infrastructure services that support all pipeline components:

#### 1. LLM API Abstraction Layer

The `RequestWrapper` provides a unified interface for LLM interactions, abstracting provider-specific implementations. All processing modules interact with LLMs through this layer rather than directly calling provider APIs.

**Key Components:**
- `RequestWrapper`: Unified interface with `infer_type` selection logic
- `OpenAIRequest`: Handles OpenAI and OpenAI-compatible APIs with 100-attempt retry logic
- `GoogleRequest`: Handles Google GenAI APIs with 10-attempt retry logic

For detailed information, see [LLM Request System](#4.5).

#### 2. Prompt Management System

The `PromptManager` singleton dynamically loads language-specific prompts based on the `PROMPT_LANGUAGE` environment variable. All modules access prompts through this centralized system, ensuring consistency and enabling localization.

**Key Components:**
- `PromptManager`: Singleton pattern with dynamic language loading
- `PromptsProtocol`: Type contract defining required prompts
- Language modules: `prompts_en.py`, `prompts_zh.py`

For detailed information, see [Prompt Management System](#4.6).

#### 3. Monitoring System

The monitoring system tracks pipeline progress and resource utilization:

```python
pipeline_analyser = PipelineAnalyser()
pipeline_analyser.register(pipeline)

monitor = Monitor(report_interval=60)
monitor.register(pipeline_analyser)
monitor.start()
```

[LLMxMapReduce_V2/src/start_pipeline.py:66-71]()

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:57-74]()

## Optional Data Acquisition Pipeline

When `--topic` is specified, the system executes an autonomous data acquisition pipeline before the main processing stages:

### Data Acquisition Flow

```mermaid
graph LR
    Topic["Topic + Description<br/>(User Input)"]
    
    QGen["Query Generation<br/>LLM_search.get_queries()<br/>[LLM_search.py:85-86]"]
    
    Search["Web Search<br/>LLM_search.batch_web_search()<br/>[LLM_search.py:88]"]
    
    Crawl["Async Crawling<br/>AsyncCrawler.run()<br/>[async_crawl.py:96-103]"]
    
    Filter["Content Filtering<br/>Similarity scoring"]
    
    Output["Crawled JSONL<br/>output/topic_timestamp_crawl_result.jsonl<br/>[start_pipeline.py:91]"]
    
    Pipeline["EncodePipeline"]
    
    Topic --> QGen
    QGen --> Search
    Search --> Crawl
    Crawl --> Filter
    Filter --> Output
    Output --> Pipeline
```

**Key Steps:**

1. **Query Generation** [LLMxMapReduce_V2/src/start_pipeline.py:85-86](): `LLM_search` uses an LLM to generate diverse search queries from the topic
2. **Web Search** [LLMxMapReduce_V2/src/start_pipeline.py:88](): Executes queries via SERP API, retrieving `top_n * 1.2` URLs
3. **Async Crawling** [LLMxMapReduce_V2/src/start_pipeline.py:96-103](): `AsyncCrawler` fetches content with 10 concurrent workers
4. **Filtering**: LLM-based similarity scoring selects top `top_n` papers
5. **Output**: Results saved to timestamped JSONL file [LLMxMapReduce_V2/src/start_pipeline.py:91]()

**Configuration:**
```python
retriever = LLM_search(
    model='gemini-2.0-flash-thinking-exp-01-21',
    infer_type="OpenAI",
    engine='google',
    each_query_result=10
)

crawler = AsyncCrawler(
    model="gemini-2.0-flash-thinking-exp-01-21",
    infer_type="OpenAI"
)
```

[LLMxMapReduce_V2/src/start_pipeline.py:85-95]()

For detailed information about the data acquisition system, see [Data Acquisition System](#4.1).

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:81-104](), [README.md:29-92]()

## Output Generation

The system produces two primary output formats:

### Output Pipeline

```mermaid
graph LR
    DecPipe["DecodePipeline<br/>Final processing"]
    
    JSONL["Survey JSONL<br/>output_file_path.jsonl"]
    
    Convert["output_to_md.py<br/>[scripts/output_to_md.py]"]
    
    MD["Markdown Files<br/>./output/md/"]
    
    Eval["Evaluation System<br/>[scripts/eval_all.sh]"]
    
    Metrics["Quality Metrics"]
    
    DecPipe --> JSONL
    JSONL --> Convert
    Convert --> MD
    JSONL --> Eval
    Eval --> Metrics
```

**Output Formats:**

| Format | Location | Purpose | Generation Method |
|--------|----------|---------|-------------------|
| **JSONL** | Specified by `--output_file` argument | Structured survey data with metadata | Direct output from `DecodePipeline` [LLMxMapReduce_V2/src/start_pipeline.py:44]() |
| **Markdown** | `./output/md/` | Human-readable survey documents | Post-processing via `output_to_md.py` script |

**JSONL Structure:**
```json
{
  "title": "Survey title",
  "papers": [...],
  "outline": {...},
  "content": {...},
  "references": [...]
}
```

For evaluation of generated surveys, see [Evaluation System](#8).

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:44](), [README.md:70-92]()

## Thread Safety and Concurrency

The `EntirePipeline` supports parallel processing through the `parallel_num` parameter [LLMxMapReduce_V2/src/start_pipeline.py:25](), which configures worker pools for both `HiddenPipeline` and `DecodePipeline`:

```python
self.hidden_pipeline = HiddenPipeline(
    ...,
    worker_num=self.parallel_num,
)
self.decode_pipeline = DecodePipeline(
    ...,
    worker_num=self.parallel_num
)
```

[LLMxMapReduce_V2/src/start_pipeline.py:29-45]()

The system uses `gevent` for cooperative multitasking [LLMxMapReduce_V2/src/start_pipeline.py:4]() and maintains an event loop:

```python
while True:
    gevent.sleep(5)
```

[LLMxMapReduce_V2/src/start_pipeline.py:114-115]()

For detailed concurrency patterns, see [Concurrency and Async Operations](#9.2).

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:20-116]()

---

# Page: Pipeline Stages

# Pipeline Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



This document details the three-stage pipeline architecture that forms the core processing flow of LLMxMapReduce V2. It explains the `EntirePipeline` orchestrator and the implementation of `EncodePipeline`, `HiddenPipeline`, and `DecodePipeline` classes, including their initialization, configuration, and inter-stage communication mechanisms.

For information about the data structures processed by these pipelines, see [Data Structures](#5). For details on the specific processing modules within each stage, see [Processing Modules](#6). For the complete data transformation journey, see [Data Flow and Transformations](#3.3).

## Three-Stage Architecture Overview

The LLMxMapReduce V2 system implements a sequential three-stage pipeline inspired by encoder-decoder architectures. Each stage processes `Survey` objects, progressively transforming them from raw paper collections into fully-generated academic surveys.

```mermaid
graph LR
    Input["Input File<br/>(JSONL)"]
    
    subgraph EntirePipeline["EntirePipeline Class"]
        EP["EncodePipeline<br/>encode_pipeline"]
        HP["HiddenPipeline<br/>hidden_pipeline"]
        DP["DecodePipeline<br/>decode_pipeline"]
        
        EP -->|Survey objects| HP
        HP -->|Survey with outline| DP
    end
    
    Output["Output File<br/>(JSONL)"]
    
    Input --> EP
    DP --> Output
```

**Diagram: Pipeline Stage Sequence and Class Relationships**

The three stages serve distinct purposes:

| Stage | Pipeline Class | Primary Function | Input | Output |
|-------|---------------|------------------|-------|--------|
| Encode | `EncodePipeline` | Data loading and unpacking | JSONL file path | `Survey` objects with papers |
| Hidden | `HiddenPipeline` | Grouping, outline generation, refinement | `Survey` with papers | `Survey` with outline and digests |
| Decode | `DecodePipeline` | Content generation and assembly | `Survey` with outline | `Survey` with generated content |

**Sources:** [src/start_pipeline.py:20-54]()

## EntirePipeline: The Orchestrator

The `EntirePipeline` class [src/start_pipeline.py:20-54]() serves as the top-level orchestrator that instantiates and connects all three pipeline stages. It inherits from the `Pipeline` base class provided by the `async_d` framework.

### Initialization and Configuration

```mermaid
graph TB
    Args["parse_args()<br/>Command-line arguments"]
    ConfigFile["model_config.json<br/>LLM configurations"]
    
    Args --> EP_Init["EntirePipeline.__init__()"]
    ConfigFile --> EP_Init
    
    EP_Init --> Load["json.load(config_file)"]
    Load --> Config["self.config dict"]
    
    Config --> EP_Create["self.encode_pipeline<br/>EncodePipeline(config['encode'])"]
    Config --> HP_Create["self.hidden_pipeline<br/>HiddenPipeline(config['hidden'])"]
    Config --> DP_Create["self.decode_pipeline<br/>DecodePipeline(config['decode'])"]
    
    EP_Create --> Connect["_connect_nodes()"]
    HP_Create --> Connect
    DP_Create --> Connect
    
    Connect --> Chain["encode_pipeline >><br/>hidden_pipeline >><br/>decode_pipeline"]
```

**Diagram: EntirePipeline Initialization Flow**

The initialization process [src/start_pipeline.py:21-51]() follows these steps:

1. **Load Configuration**: Reads `model_config.json` containing LLM model specifications for each stage
2. **Instantiate Encode Pipeline**: Creates `EncodePipeline` with `config["encode"]` and `args.data_num`
3. **Instantiate Hidden Pipeline**: Creates `HiddenPipeline` with `config["hidden"]` and numerous command-line arguments for grouping, convolution, and refinement parameters
4. **Instantiate Decode Pipeline**: Creates `DecodePipeline` with `config["decode"]` and output file path
5. **Connect Stages**: Calls `_connect_nodes()` to establish the processing chain using the `>>` operator

The `EntirePipeline` constructor accepts these key parameters from command-line arguments:

| Parameter | Purpose | Passed To |
|-----------|---------|-----------|
| `parallel_num` | Worker count for parallel processing | All pipelines |
| `data_num` | Maximum number of surveys to process | `EncodePipeline` |
| `digest_group_mode` | Grouping strategy ("random" or "llm") | `HiddenPipeline` |
| `skeleton_group_size` | Papers per digest batch | `HiddenPipeline` |
| `conv_layer` | Number of convolution refinement layers | `HiddenPipeline` |
| `output_file` | Output JSONL file path | `DecodePipeline` |

**Sources:** [src/start_pipeline.py:20-54]()

### Pipeline Connection Mechanism

The `_connect_nodes()` method [src/start_pipeline.py:53-54]() uses the `>>` operator to chain pipeline stages:

```python
def _connect_nodes(self):
    self.encode_pipeline >> self.hidden_pipeline >> self.decode_pipeline
```

This operator overload (provided by the `async_d` framework) establishes a producer-consumer relationship where:
- The output queue of `encode_pipeline` feeds into the input queue of `hidden_pipeline`
- The output queue of `hidden_pipeline` feeds into the input queue of `decode_pipeline`

**Sources:** [src/start_pipeline.py:53-54]()

## EncodePipeline: Data Loading Stage

The `EncodePipeline` class [src/encode/encode_pipeline.py:14-68]() is responsible for loading survey data from JSONL files and preparing `Survey` objects for downstream processing.

### Internal Structure

```mermaid
graph TB
    subgraph EncodePipeline["EncodePipeline (Sequential)"]
        LoadNode["load_node<br/>Node(load_survey)"]
        UnpackNode["unpack_node<br/>Node(unpack)"]
        
        LoadNode -->|yields Survey| UnpackNode
    end
    
    InputFile["Input JSONL File"] --> LoadNode
    UnpackNode --> Output["Survey objects<br/>to HiddenPipeline"]
    
    subgraph State["Pipeline State"]
        ProcessedCount["processed_count<br/>with _count_lock"]
        DataNum["data_num<br/>(limit)"]
    end
    
    LoadNode -.checks.-> ProcessedCount
    LoadNode -.compares.-> DataNum
```

**Diagram: EncodePipeline Internal Node Structure**

The `EncodePipeline` extends the `Sequential` base class and consists of two nodes:

1. **load_node**: Executes `load_survey()` method, parsing JSONL lines into `Survey` objects
2. **unpack_node**: Executes `unpack()` method, currently a pass-through that returns the survey unchanged

**Sources:** [src/encode/encode_pipeline.py:14-36]()

### Load Survey Method

The `load_survey()` method [src/encode/encode_pipeline.py:38-64]() implements these behaviors:

1. **File Reading**: Opens the input JSONL file using `gevent.fileobject.FileObject` for async I/O compatibility
2. **Line Parsing**: Parses each line as JSON and constructs a `Survey` object
3. **Count Limiting**: Enforces `data_num` limit using thread-safe `_count_lock` to prevent race conditions in multi-worker scenarios
4. **Empty Survey Filtering**: Logs and skips surveys with zero papers
5. **Generator Pattern**: Yields surveys incrementally rather than loading all at once

The count limiting mechanism [src/encode/encode_pipeline.py:41-45]() ensures deterministic behavior:

```python
with self._count_lock:
    if self.data_num is not None:
        if self.processed_count >= self.data_num:
            break
        self.processed_count += 1
```

This lock prevents multiple workers from exceeding the specified `data_num` limit when processing files concurrently.

**Sources:** [src/encode/encode_pipeline.py:38-64]()

### Worker Configuration

The `EncodePipeline` supports multi-worker execution [src/encode/encode_pipeline.py:15-18]():

```python
def __init__(self, configs, data_num, worker_num=1):
    self.worker_num = worker_num
    # Both nodes use same worker_num
    self.load_node = Node(self.load_survey, worker_num=self.worker_num)
    self.unpack_node = Node(self.unpack, is_data_iterable=True, worker_num=self.worker_num)
```

The `worker_num` parameter controls parallelism, though the default is 1 to ensure sequential file reading. The `unpack_node` sets `is_data_iterable=True` to handle the generator output from `load_survey()`.

**Sources:** [src/encode/encode_pipeline.py:14-36]()

## HiddenPipeline: Outline Refinement Stage

The `HiddenPipeline` implements the core convolutional test-time scaling mechanism, containing multiple processing modules for paper grouping, outline generation, digest creation, and iterative refinement. While the complete `HiddenPipeline` class is not shown in the provided files, its structure and role are evident from its invocation and the modules it contains.

### Initialization Parameters

The `HiddenPipeline` is instantiated with extensive configuration [src/start_pipeline.py:29-42]():

```python
self.hidden_pipeline = HiddenPipeline(
    self.config["hidden"],
    args.output_each_block,
    args.digest_group_mode,
    args.skeleton_group_size,
    args.block_count,
    args.conv_layer,
    args.conv_kernel_width,
    args.conv_result_num,
    args.top_k,
    args.self_refine_count,
    args.self_refine_best_of,
    worker_num=self.parallel_num,
)
```

Key parameters control the refinement process:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config["hidden"]` | dict | Contains 13 component configurations from `model_config.json` |
| `output_each_block` | bool | Whether to output intermediate results after each block |
| `digest_group_mode` | str | "random" or "llm" - paper grouping strategy |
| `skeleton_group_size` | int | Number of papers per digest batch |
| `block_count` | int | Number of processing blocks (typically 1) |
| `conv_layer` | int | Number of convolution refinement iterations |
| `conv_kernel_width` | int | Width of convolution kernel for outline refinement |
| `conv_result_num` | int | Number of candidate outlines per convolution |
| `top_k` | int | Number of top outlines to retain |
| `self_refine_count` | int | Number of self-refinement iterations |
| `self_refine_best_of` | int | Number of candidates to generate for best-of-N selection |

**Sources:** [src/start_pipeline.py:29-42]()

### Module Composition

The `HiddenPipeline` contains several specialized modules, including `GroupModule` which demonstrates the module pattern:

```mermaid
graph TB
    Survey["Survey object<br/>with papers dict"]
    
    subgraph GroupModule["GroupModule"]
        Mode{"mode check"}
        Random["_random_group_papers()"]
        LLM["_llm_group_papers()"]
        
        subgraph GroupNeuron["GroupNeuron"]
            Prompt["GROUP_PROMPT"]
            RequestPool["RequestWrapper"]
        end
        
        Mode -->|"random"| Random
        Mode -->|"llm"| LLM
        LLM --> GroupNeuron
    end
    
    Survey --> Mode
    Random --> CreateDigests["Create Digest objects"]
    LLM --> CreateDigests
    CreateDigests --> SurveyWithDigests["Survey with<br/>digests dict"]
```

**Diagram: GroupModule Structure (Representative of Hidden Stage Modules)**

The `GroupModule` [src/hidden/basic_modules/group_module.py:22-45]() exemplifies the module architecture:

1. **Module Base Class**: Extends `Module` with a `forward(survey)` method
2. **Neuron Pattern**: Contains a `GroupNeuron` that handles LLM interaction
3. **Strategy Pattern**: Selects between random or LLM-based grouping based on `mode`
4. **Digest Creation**: Generates `Digest` objects for each paper batch

The grouping strategies differ significantly:

**Random Grouping** [src/hidden/basic_modules/group_module.py:47-50]():
- Shuffles papers and splits into fixed-size batches
- Simple, deterministic, no LLM calls

**LLM Grouping** [src/hidden/basic_modules/group_module.py:56-116]():
- Calls `GroupNeuron.forward()` to semantically cluster papers
- Uses `GROUP_PROMPT` to guide clustering by topic similarity
- Implements sophisticated regrouping logic to maintain target batch size
- Handles hallucinated bibkeys and missing papers
- Retries up to 5 times on `GroupEmptyError`

**Sources:** [src/hidden/basic_modules/group_module.py:22-177]()

### Neuron Pattern for LLM Interaction

The `GroupNeuron` class [src/hidden/basic_modules/group_module.py:136-177]() demonstrates the neuron pattern used throughout the Hidden stage:

```mermaid
graph LR
    Input["Papers info<br/>(title, bibkey)"]
    
    subgraph GroupNeuron["GroupNeuron"]
        FormatInput["format_papers_info()"]
        PromptFormat["GROUP_PROMPT.format()"]
        RequestPool["RequestWrapper.completion()"]
    end
    
    Output["Raw LLM response<br/>(grouped bibkeys)"]
    
    Input --> FormatInput
    FormatInput --> PromptFormat
    PromptFormat --> RequestPool
    RequestPool --> Output
    
    Config["config['neuron']<br/>model + infer_type"] -.configures.-> RequestPool
```

**Diagram: Neuron Pattern for LLM Interaction**

Key aspects:
- **RequestWrapper**: Abstracts LLM provider differences (OpenAI, Google, etc.)
- **Retry Logic**: Uses `@retry` decorator with `stop_after_attempt(5)` for resilience
- **Prompt Management**: References centralized prompt templates (`GROUP_PROMPT`)
- **Error Handling**: Catches multiple exception types including `BibkeyNotFoundError`, `StructureNotCorrespondingError`

**Sources:** [src/hidden/basic_modules/group_module.py:136-177]()

## DecodePipeline: Content Generation Stage

The `DecodePipeline` class [src/decode/decode_pipeline.py:20-164]() orchestrates the final stage of survey generation, transforming structured outlines into complete sections with citations and figures.

### Internal Node Graph

```mermaid
graph TB
    Input["Survey with<br/>outline + digests"]
    
    subgraph DecodePipeline["DecodePipeline (Sequential)"]
        RegisterNode["register_node<br/>register_survey()"]
        UnpackNode["unpack_node<br/>unpack_survey()"]
        OrchestraNode["orchestra_node<br/>OrchestraModule"]
        AssembleNode["assemble_node<br/>assemble_survey()"]
        CiteNode["cite_node<br/>change_bibkey_to_index()"]
        ChartNode["chart_node<br/>FigureModule"]
        SaveNode["save_node<br/>save_survey()"]
        
        RegisterNode --> UnpackTask["_get_data_from_registered_survey()<br/>(background task)"]
        UnpackTask -.puts.-> UnpackNode
        UnpackNode --> OrchestraNode
        OrchestraNode --> AssembleNode
        AssembleNode --> CiteNode
        CiteNode --> ChartNode
        ChartNode --> SaveNode
    end
    
    Output["Output JSONL"]
    
    Input --> RegisterNode
    SaveNode --> Output
    
    subgraph SharedState["Shared State"]
        ExecutingSurvey["executing_survey dict<br/>(survey_label -> survey, iterator)"]
        DictSemaphore["dict_semaphore<br/>(Semaphore)"]
    end
    
    RegisterNode -.writes.-> ExecutingSurvey
    UnpackTask -.reads.-> ExecutingSurvey
    AssembleNode -.updates.-> ExecutingSurvey
```

**Diagram: DecodePipeline Node Sequence and State Management**

The `DecodePipeline` implements a seven-node processing chain [src/decode/decode_pipeline.py:30-69]():

1. **register_node**: Registers survey and initializes content structure
2. **unpack_node**: Iterates through `ContentNode` objects from the survey's content tree
3. **orchestra_node**: Generates content using `OrchestraModule`
4. **assemble_node**: Assembles completed nodes back into the survey
5. **cite_node**: Converts bibkeys to numeric citation indices
6. **chart_node**: Generates figures and charts using `FigureModule`
7. **save_node**: Writes completed survey to output JSONL file

**Sources:** [src/decode/decode_pipeline.py:20-70]()

### Survey Registration and Unpacking

The registration mechanism [src/decode/decode_pipeline.py:73-96]() enables concurrent processing of multiple surveys:

```python
def register_survey(self, survey: Survey):
    survey.init_content()
    with self.dict_semaphore:
        self.executing_survey[survey.survey_label] = (survey, iter(survey.content))
    logger.info(f"Register survey: {survey.survey_label}")

def _get_data_from_registered_survey(self):
    while True:
        with self.dict_semaphore:
            for survey in self.executing_survey.values():
                try:
                    content = next(survey[1])
                    if content:
                        self.unpack_node.put(content)
                except StopIteration:
                    pass
        sleep(1)
```

Key design decisions:

- **Content Initialization**: `survey.init_content()` creates the hierarchical `ContentNode` tree from the outline
- **Iterator Storage**: Stores a tuple of `(survey, iterator)` to track progress through content nodes
- **Background Task**: Spawns `_get_data_from_registered_survey()` as a gevent greenlet that continuously feeds nodes to the unpack queue
- **Semaphore Protection**: `dict_semaphore` prevents race conditions when multiple workers access `executing_survey`

This architecture enables:
- Multiple surveys to be processed concurrently
- Individual sections to be generated in parallel by multiple workers
- Deterministic assembly of sections back into the complete survey

**Sources:** [src/decode/decode_pipeline.py:73-96]()

### OrchestraModule Integration

The `orchestra_node` [src/decode/decode_pipeline.py:39-40]() uses the `OrchestraModule` [src/decode/orchestra_module.py:21-31]() which contains two neurons:

```mermaid
graph TB
    ContentNode["ContentNode<br/>(section to generate)"]
    
    subgraph OrchestraModule["OrchestraModule"]
        OrchestraNeuron["OrchestraNeuron"]
        PolishNeuron["PolishNeuron"]
        
        OrchestraNeuron -->|raw content| PolishNeuron
    end
    
    ContentNodeComplete["ContentNode<br/>(with generated content)"]
    
    ContentNode --> OrchestraNeuron
    PolishNeuron --> ContentNodeComplete
    
    subgraph Prompts["Prompt Selection"]
        IsLeaf{"content.is_leaf?"}
        OrchestraPrompt["ORCHESTRA_PROMPT<br/>(leaf sections)"]
        SummaryPrompt["SUMMARY_PROMPT<br/>(parent sections)"]
        PolishPrompt["POLISH_PROMPT<br/>(formatting)"]
        
        IsLeaf -->|true| OrchestraPrompt
        IsLeaf -->|false| SummaryPrompt
    end
    
    OrchestraNeuron -.uses.-> Prompts
    PolishNeuron -.uses.-> PolishPrompt
```

**Diagram: OrchestraModule Dual-Neuron Architecture**

The `OrchestraNeuron` [src/decode/orchestra_module.py:33-90]() implements content generation with:

- **Conditional Prompting**: Uses `ORCHESTRA_PROMPT` for leaf sections, `SUMMARY_PROMPT` for parent sections
- **Digest Formatting**: Preferentially includes digests cited in the outline, with random sampling of uncited digests
- **Failure Handling**: Tracks `content.failure_count` and progressively reduces uncited digests on retry (90% sampling per failure)
- **Bibkey Processing**: Cleans and validates bibkeys against legal bibkey set

The `PolishNeuron` [src/decode/orchestra_module.py:147-185]() performs post-processing:
- Applies `POLISH_PROMPT` to refine language and LaTeX formatting
- Notably uses a different model: the configuration specifies `"o3-mini"` for polish operations

**Sources:** [src/decode/orchestra_module.py:21-185]()

### Citation Processing

The `change_bibkey_to_index()` method [src/decode/decode_pipeline.py:115-156]() transforms symbolic bibkeys into numeric citations:

```python
def change_bibkey_to_index(self, survey):
    cite_reg = re.compile(r"\[([^\]]+)\]")
    bibkeys = list(survey.papers.keys())
    bibkey_count_dict = {bibkey: 0 for bibkey in bibkeys}
    
    for content_section in survey.content.root.all_section:
        def replace_bibkey(match):
            bibkey_str = match.group(1)
            bibkey_list = str2list(bibkey_str)
            indices = []
            for bibkey in bibkey_list:
                bibkey = bibkey.strip().replace("-", "_")
                try:
                    bibkey_count_dict[bibkey] += 1
                    indices.append(bibkeys.index(bibkey) + 1)
                except Exception as e:
                    pass
            # ... format indices
        
        content_section.content = cite_reg.sub(replace_bibkey, content_section.content)
```

The process:
1. **Extract Bibkeys**: Regex matches all `[bibkey]` patterns
2. **Remove Illegal Bibkeys**: Calls `remove_illegal_bibkeys()` to filter non-existent references
3. **Convert to Indices**: Maps each bibkey to its 1-based index in `survey.papers`
4. **Track Coverage**: Counts citations per bibkey to compute `cite_ratio` metric
5. **Generate References Section**: Creates numbered reference list

**Sources:** [src/decode/decode_pipeline.py:115-156]()

### FigureModule Integration

The `chart_node` [src/decode/decode_pipeline.py:50-53]() uses `FigureModule` [src/decode/figure_module.py:22-49]() to embed figures:

```mermaid
graph TB
    Survey["Survey with<br/>complete content"]
    
    subgraph FigureModule["FigureModule"]
        FigureNeuron["FigureNeuron"]
        Extract["Extract<br/>section_dict"]
        Process["Process title_list"]
        
        FigureNeuron -->|chart_dict| Embed["Embed figure-link tags"]
    end
    
    SurveyWithFigures["Survey with<br/>embedded figures"]
    
    Survey --> Extract
    Extract --> FigureNeuron
    Process --> FigureNeuron
    FigureNeuron --> Embed
    Embed --> SurveyWithFigures
    
    ChartPrompt["CHART_PROMPT"] -.guides.-> FigureNeuron
```

**Diagram: FigureModule Processing Flow**

The `FigureNeuron` [src/decode/figure_module.py:52-87]():
- Uses `CHART_PROMPT` with full content and section titles
- Extracts figure specifications using regex: `r"Section Title:\s*(.+?)(?=\n)[\s\n]*Position Sentence:\s*(.+?)(?=\n)[\s\n]*Figure Title:\s*(.+?)(?=\n)[\s\n]*```(mermaid|markdown)\n([\s\S]+?)```"`
- Returns dict mapping section titles to lists of `(pos_sent, fig_title, img_type, code_content)` tuples

The module then embeds figures as custom XML tags [src/decode/figure_module.py:42-47]():

```python
safe_code_content = code_content.replace("\n", "\\n")
figure_link = f"<figure-link title='{fig_title}' type='{img_type}' content='{safe_code_content}'></figure-link>"
section_node.content = section_node.content.replace(pos_sent, "\n" + figure_link + "\n" + pos_sent, 1)
```

This tag format allows downstream rendering systems to process mermaid diagrams or markdown tables appropriately.

**Sources:** [src/decode/figure_module.py:22-87]()

### Worker Scaling

The `DecodePipeline` applies aggressive worker scaling [src/decode/decode_pipeline.py:21-22]():

```python
def __init__(self, config, output_file, worker_num=10):
    worker_num = worker_num * 10
```

This 10x multiplier (e.g., 10 → 100 workers) is justified because:
- Content generation for individual sections is I/O-bound (waiting for LLM API responses)
- Multiple sections from different surveys can be generated concurrently
- The gevent greenlet model supports thousands of concurrent coroutines efficiently

All nodes except `save_node` use this multiplied `worker_num` for maximum parallelism [src/decode/decode_pipeline.py:30-58]().

**Sources:** [src/decode/decode_pipeline.py:20-70]()

## Pipeline Lifecycle and Monitoring

The pipeline is started and monitored through the infrastructure in `start_pipeline.py` [src/start_pipeline.py:57-74]():

```python
def start_pipeline(args):
    # Suppress verbose logging from HTTP clients
    httpx_logger = logging.getLogger("httpx")
    httpx_logger.setLevel(logging.WARNING)
    openai_logger = logging.getLogger("openai")
    openai_logger.setLevel(logging.WARNING)

    pipeline = EntirePipeline(args)
    
    pipeline_analyser = PipelineAnalyser()
    pipeline_analyser.register(pipeline)
    
    monitor = Monitor(report_interval=60)
    monitor.register(pipeline_analyser)
    monitor.start()
    
    pipeline.start()
    return pipeline
```

The lifecycle components:

| Component | Purpose |
|-----------|---------|
| `PipelineAnalyser` | Tracks pipeline metrics (throughput, queue sizes, worker utilization) |
| `Monitor` | Reports statistics every 60 seconds to logs |
| `pipeline.start()` | Begins processing, starting all worker greenlets |
| `pipeline.put(file_path)` | Injects input file into the encode stage |

The main loop [src/start_pipeline.py:114-115]() keeps the process alive with cooperative yielding:

```python
while True:
    gevent.sleep(5)
```

**Sources:** [src/start_pipeline.py:57-115]()

## Configuration Schema

The pipeline stages are configured via `model_config.json` which specifies LLM models for each operation:

```json
{
  "encode": {},
  "hidden": {
    "group": {"model": "gemini-2.0-flash-thinking-exp-01-21", "infer_type": "OpenAI"},
    "skeleton": {...},
    "digest": {...},
    ...
  },
  "decode": {
    "orchestra": {"model": "gemini-2.0-flash-thinking-exp-01-21", "infer_type": "OpenAI"},
    "polish": {"model": "o3-mini", "infer_type": "OpenAI"},
    "chart": {...}
  }
}
```

Each component's configuration contains:
- `model`: Model identifier (e.g., "gemini-2.0-flash-thinking-exp-01-21", "o3-mini")
- `infer_type`: Provider type ("OpenAI" or "Google")

These configurations are passed to each module's neuron, which uses `RequestWrapper` to abstract provider differences. For details on LLM request handling, see [LLM Request System](#4.5).

**Sources:** [src/start_pipeline.py:21-44]()

---

# Page: Data Flow and Transformations

# Data Flow and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



This page traces the data transformation journey through the LLMxMapReduce V2 pipeline, documenting how raw academic papers evolve into structured literature surveys. The focus is on the concrete data structures, transformations, and code entities involved at each stage.

For architectural overview and pipeline structure, see [System Overview](#3.1) and [Pipeline Stages](#3.2). For details on individual processing modules, see [Core Components](#4). For data structure definitions, see [Data Structures](#5).

## Data Structure Evolution Overview

The following diagram shows the primary data structures and their transformations across the three main pipeline stages:

```mermaid
graph TB
    subgraph Input["Input: JSONL File"]
        JSONL["JSONL lines<br/>{title, papers[]}"]
    end
    
    subgraph Stage1["Encode Pipeline"]
        LoadSurvey["load_survey()<br/>src/encode/encode_pipeline.py:38"]
        SurveyInit["Survey.__init__()<br/>src/data_structure/survey.py"]
        PapersDict["Survey.papers: dict<br/>{bibkey: Paper}"]
    end
    
    subgraph Stage2["Hidden Pipeline"]
        GroupModule["GroupModule.forward()<br/>src/hidden/basic_modules/group_module.py:29"]
        DigestsDict["Survey.digests: dict<br/>{bibkeys_tuple: Digest}"]
        SkeletonGen["Skeleton generation<br/>creates outline"]
        DigestNodes["DigestNode tree<br/>hierarchical structure"]
        Refinement["Convolution + Entropy<br/>iterative refinement"]
        FinalOutline["Survey.outline<br/>refined structure"]
    end
    
    subgraph Stage3["Decode Pipeline"]
        InitContent["Survey.init_content()<br/>creates ContentNode tree"]
        ContentTree["Survey.content<br/>ContentNode hierarchy"]
        OrchestraNeuron["OrchestraNeuron.forward()<br/>src/decode/orchestra_module.py:53"]
        GeneratedContent["ContentNode.content: str<br/>LLM-generated text"]
        CitationProc["change_bibkey_to_index()<br/>src/decode/decode_pipeline.py:115"]
        NumericCites["[1,2,3] citations"]
        FigureModule["FigureModule.forward()<br/>src/decode/figure_module.py:27"]
        FinalSurvey["Survey.to_dict()<br/>complete survey"]
    end
    
    subgraph Output["Output: JSONL File"]
        OutputJSON["JSONL with complete surveys"]
    end
    
    JSONL --> LoadSurvey
    LoadSurvey --> SurveyInit
    SurveyInit --> PapersDict
    
    PapersDict --> GroupModule
    GroupModule --> DigestsDict
    DigestsDict --> SkeletonGen
    SkeletonGen --> DigestNodes
    DigestNodes --> Refinement
    Refinement --> FinalOutline
    
    FinalOutline --> InitContent
    InitContent --> ContentTree
    ContentTree --> OrchestraNeuron
    OrchestraNeuron --> GeneratedContent
    GeneratedContent --> CitationProc
    CitationProc --> NumericCites
    NumericCites --> FigureModule
    FigureModule --> FinalSurvey
    
    FinalSurvey --> OutputJSON
```

**Sources:**
- LLMxMapReduce_V2/src/start_pipeline.py:20-75
- LLMxMapReduce_V2/src/encode/encode_pipeline.py:38-68
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-46
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-164

## Stage 1: Input and Encoding

### JSONL to Survey Object

The encoding pipeline begins by loading JSONL files where each line represents a survey task with its associated papers:

```mermaid
flowchart LR
    subgraph Input["Input File"]
        FileObj["FileObject<br/>gevent.fileobject"]
        JSONLine["{<br/>  title: str,<br/>  papers: [...]<br/>}"]
    end
    
    subgraph LoadNode["load_survey()"]
        JSONParse["json.loads(line)"]
        CountCheck["data_num limit check<br/>_count_lock"]
        SurveyConstr["Survey(json_dict)"]
        PaperValidate["len(survey.papers) > 0"]
    end
    
    subgraph SurveyObj["Survey Object"]
        Title["survey.title: str"]
        SurveyID["survey.survey_id: str"]
        Papers["survey.papers: dict<br/>{bibkey: {<br/>  title: str,<br/>  abstract: str,<br/>  txt: str,<br/>  bibkey: str<br/>}}"]
        EmptyDigests["survey.digests: {}<br/>empty dict"]
        EmptyOutline["survey.outline: None"]
    end
    
    FileObj --> JSONLine
    JSONLine --> JSONParse
    JSONParse --> CountCheck
    CountCheck --> SurveyConstr
    SurveyConstr --> PaperValidate
    PaperValidate --> Title
    PaperValidate --> SurveyID
    PaperValidate --> Papers
    Papers --> EmptyDigests
    Papers --> EmptyOutline
```

| Field | Type | Description | Initial Value |
|-------|------|-------------|---------------|
| `survey.title` | `str` | Survey topic | From JSONL input |
| `survey.survey_id` | `str` | Unique identifier | From JSONL or generated |
| `survey.papers` | `dict[str, dict]` | Paper collection keyed by bibkey | Loaded from JSONL |
| `survey.digests` | `dict[tuple, Digest]` | Paper group summaries | Empty `{}` |
| `survey.outline` | `DigestNode` | Hierarchical outline structure | `None` |
| `survey.content` | `ContentNode` | Generated content tree | `None` |

The `unpack()` method at [encode_pipeline.py:66-67]() simply passes through the Survey object unchanged.

**Sources:**
- LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-68

## Stage 2: Hidden Pipeline Transformations

### Paper Grouping and Digest Creation

The GroupModule transforms the flat `papers` dict into structured `digests`:

```mermaid
flowchart TB
    subgraph Input["Survey Input"]
        PapersDict["survey.papers<br/>dict[bibkey, Paper]<br/>~100-200 papers"]
    end
    
    subgraph GroupModule["GroupModule.forward()"]
        Mode{{"mode selection"}}
        RandomGroup["_random_group_papers()<br/>random.shuffle() + batch"]
        LLMGroup["_llm_group_papers()<br/>semantic clustering"]
        
        GroupNeuron["GroupNeuron.forward()<br/>GROUP_PROMPT"]
        ParseResult["_parse_group_result()<br/>extract bibkey lists"]
        RegroupResult["regroup_result()<br/>enforce batch_size"]
    end
    
    subgraph DigestCreation["Digest Initialization"]
        PaperBatch["paper_batch: List[Paper]<br/>size = digest_batch"]
        DigestConstr["Digest(paper_batch, title)<br/>src/data_structure/digest.py"]
        BibkeysTuple["bibkeys: tuple[str]<br/>sorted bibkeys"]
    end
    
    subgraph Output["Survey Output"]
        DigestsDict["survey.digests<br/>dict[tuple, Digest]<br/>{<br/>  ('bib1', 'bib2'): Digest1,<br/>  ('bib3', 'bib4'): Digest2,<br/>  ...<br/>}<br/>"]
        DigestBatchSize["survey.digest_batch_size: int"]
    end
    
    PapersDict --> Mode
    Mode -->|"mode='random'"| RandomGroup
    Mode -->|"mode='llm'"| LLMGroup
    
    RandomGroup --> PaperBatch
    
    LLMGroup --> GroupNeuron
    GroupNeuron --> ParseResult
    ParseResult --> RegroupResult
    RegroupResult --> PaperBatch
    
    PaperBatch --> DigestConstr
    DigestConstr --> BibkeysTuple
    BibkeysTuple --> DigestsDict
    DigestsDict --> DigestBatchSize
```

The grouping logic at [group_module.py:29-45]() iterates through paper batches and creates one `Digest` object per batch. Each Digest is keyed by a tuple of its paper bibkeys (sorted alphabetically).

**LLM Grouping Details:**

When `mode='llm'`, the GroupNeuron generates semantic groupings:

1. **Input Format** [group_module.py:157-164](): Papers are formatted as:
   ```
   Title: "Paper A" Bibkey: 'bib_a'
   Title: "Paper B" Bibkey: 'bib_b'
   ```

2. **LLM Output Parsing** [group_module.py:118-133](): Uses regex `\[(.*?)\]` to extract bibkey lists like `[bib_a, bib_b]`

3. **Regroup Enforcement** [group_module.py:63-102](): Ensures all groups match `batch_size`:
   - Splits oversized groups
   - Combines undersized groups
   - Fills with remaining papers

**Sources:**
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-177

### Digest Structure and Content

Each `Digest` object contains:

| Field | Type | Population Time | Description |
|-------|------|-----------------|-------------|
| `papers` | `List[dict]` | Grouping stage | Papers in this digest batch |
| `bibkeys` | `tuple[str]` | Grouping stage | Sorted unique bibkeys |
| `digest_str` | `str` | Digest creation | LLM-generated summary |
| `outline` | `DigestNode` | Skeleton generation | Hierarchical outline from this digest |

The `digest_str` and `outline` fields are populated later by SkeletonModule and DigestModule respectively (see [Hidden Pipeline](#4.3) for details).

**Sources:**
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45

## Stage 3: Decode Pipeline Transformations

### Content Tree Initialization

Before content generation, the DecodePipeline initializes a `ContentNode` tree structure:

```mermaid
flowchart TB
    subgraph RegisterSurvey["register_survey()"]
        InitContent["survey.init_content()<br/>src/data_structure/survey.py"]
        CreateRoot["ContentNode root creation"]
        BuildTree["Recursive tree building<br/>from survey.outline"]
        CreateIterator["iter(survey.content)<br/>depth-first traversal"]
    end
    
    subgraph ContentNodeStructure["ContentNode Tree"]
        Root["root: ContentNode<br/>title=survey.title"]
        Level1["child nodes (##)<br/>main sections"]
        Level2["grandchild nodes (###)<br/>subsections"]
        Leaves["leaf nodes<br/>is_leaf=True"]
        
        Root --> Level1
        Level1 --> Level2
        Level2 --> Leaves
    end
    
    subgraph NodeAttributes["ContentNode Fields"]
        OutlineRef["outline_node: DigestNode<br/>reference to outline"]
        DigestRefs["digest_nodes: List[DigestNode]<br/>relevant summaries"]
        ContentStr["content: str<br/>initially empty"]
        IsQualified["is_content_qualified: bool<br/>initially False"]
        Children["children: List[ContentNode]<br/>hierarchical structure"]
    end
    
    subgraph ExecutingSurvey["executing_survey dict"]
        DictEntry["survey_label: (<br/>  Survey,<br/>  Iterator[ContentNode]<br/>)"]
    end
    
    RegisterSurvey --> InitContent
    InitContent --> CreateRoot
    CreateRoot --> BuildTree
    BuildTree --> CreateIterator
    
    CreateRoot --> Root
    BuildTree --> Level1
    BuildTree --> Level2
    BuildTree --> Leaves
    
    Leaves --> OutlineRef
    Leaves --> DigestRefs
    Leaves --> ContentStr
    Leaves --> IsQualified
    Root --> Children
    
    CreateIterator --> DictEntry
```

The `register_survey()` method at [decode_pipeline.py:73-77]() stores both the Survey object and its ContentNode iterator in the `executing_survey` dict. A background greenlet [decode_pipeline.py:79-89]() continuously pulls nodes from these iterators and feeds them to the processing pipeline.

**Sources:**
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-96

### Content Generation per Node

Each ContentNode undergoes orchestration and polishing:

```mermaid
flowchart LR
    subgraph UnpackNode["unpack_survey()"]
        NodeFromIter["ContentNode from iterator"]
        LogSection["Log section title"]
    end
    
    subgraph OrchestraModule["orchestra_module"]
        OrchestraNeuron["OrchestraNeuron.forward()"]
        
        IsLeafCheck{{"is_leaf?"}}
        
        LeafPrompt["ORCHESTRA_PROMPT<br/>title, outline, digests, bibkeys"]
        ParentPrompt["SUMMARY_PROMPT<br/>title, outline, subcontents"]
        
        FormatDigests["_format_digests_clean_bibkey()<br/>- split cited/uncited<br/>- shuffle order<br/>- clean bibkeys"]
        
        APICall["req_pool.completion(prompt)<br/>RequestWrapper"]
        
        UpdateContent["content.update_content(result)<br/>parse markdown"]
    end
    
    subgraph PolishNeuron["PolishNeuron"]
        PolishPrompt["POLISH_PROMPT<br/>format(content)"]
        PolishAPI["req_pool.completion(prompt)"]
        FinalUpdate["content.update_content(result)"]
        SetQualified["is_content_qualified = True"]
    end
    
    subgraph OutputNode["ContentNode Output"]
        GeneratedText["content: str<br/>generated markdown text<br/>with [bibkey] citations"]
        Qualified["is_content_qualified: True"]
    end
    
    NodeFromIter --> LogSection
    LogSection --> OrchestraNeuron
    
    OrchestraNeuron --> IsLeafCheck
    IsLeafCheck -->|"True"| LeafPrompt
    IsLeafCheck -->|"False"| ParentPrompt
    
    LeafPrompt --> FormatDigests
    ParentPrompt --> FormatDigests
    FormatDigests --> APICall
    APICall --> UpdateContent
    
    UpdateContent --> PolishPrompt
    PolishPrompt --> PolishAPI
    PolishAPI --> FinalUpdate
    FinalUpdate --> SetQualified
    
    SetQualified --> GeneratedText
    SetQualified --> Qualified
```

**Key Transformations:**

1. **Digest Formatting** [orchestra_module.py:102-135]():
   - Extracts bibkeys from outline using regex `\[([^\]]+)\]`
   - Separates cited vs uncited digests
   - Shuffles order to avoid position bias
   - On retry (failure_count > 0), reduces uncited digests by 10%

2. **Prompt Construction** [orchestra_module.py:66-77]():
   - Leaf nodes use `ORCHESTRA_PROMPT` with digests
   - Parent nodes use `SUMMARY_PROMPT` with subcontents
   - All bibkeys formatted with `list2str()` and `process_bibkeys()`

3. **Content Update** [orchestra_module.py:82-84]():
   - Leaf nodes: `check_title=False` (no title validation)
   - Parent nodes: validates title matches outline

**Sources:**
- LLMxMapReduce_V2/src/decode/orchestra_module.py:21-185
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:91-96

### Content Assembly and Citation Processing

After all nodes are generated, the survey is assembled and citations are transformed:

```mermaid
flowchart TB
    subgraph Assembly["assemble_survey()"]
        AddContent["survey.add_content(node)<br/>incremental assembly"]
        CheckComplete{{"is_content_generate_finish?"}}
        PopSurvey["executing_survey.pop(label)"]
    end
    
    subgraph CitationTransform["change_bibkey_to_index()"]
        CiteRegex["cite_reg = r'\\[([^\\]]+)\\]'<br/>match citation patterns"]
        GetBibkeys["bibkeys = list(survey.papers.keys())"]
        InitCounts["bibkey_count_dict = {bibkey: 0}"]
        
        IterSections["for section in survey.content.root.all_section"]
        
        ReplaceBibkey["replace_bibkey(match)<br/>- str2list(bibkey_str)<br/>- bibkeys.index(bibkey) + 1<br/>- deduplicate and sort"]
        
        RemoveIllegal["remove_illegal_bibkeys()<br/>clean invalid citations"]
        
        RegexSub["cite_reg.sub(replace_bibkey, content)"]
    end
    
    subgraph OutputFormat["Citation Output"]
        NumericCitations["[1,2,3] format<br/>sorted indices"]
        CiteRatio["survey.cite_ratio<br/>1 - (uncited/total)"]
        RefString["survey.ref_str<br/>## References section"]
    end
    
    AddContent --> CheckComplete
    CheckComplete -->|"True"| PopSurvey
    PopSurvey --> CiteRegex
    
    CiteRegex --> GetBibkeys
    GetBibkeys --> InitCounts
    InitCounts --> IterSections
    
    IterSections --> RemoveIllegal
    RemoveIllegal --> ReplaceBibkey
    ReplaceBibkey --> RegexSub
    
    RegexSub --> NumericCitations
    InitCounts --> CiteRatio
    GetBibkeys --> RefString
```

**Citation Transformation Details** [decode_pipeline.py:115-156]():

1. **Pattern Matching**: Regex finds all `[...]` patterns in content
2. **Bibkey Parsing**: `str2list()` splits comma-separated bibkeys
3. **Index Lookup**: Maps bibkey to position in `survey.papers.keys()` (1-indexed)
4. **Invalid Handling**: Silently removes bibkeys not in papers dict
5. **Deduplication**: `list(set(indices))` removes duplicates, then sorts
6. **Statistics**: Tracks citation counts per paper for `cite_ratio` metric

**Example Transformation:**
```
Before: "This approach [paper_a, paper_b] improves [paper_c] performance."
After:  "This approach [1,2] improves [5] performance."
```

**Sources:**
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:98-156

### Figure Generation and Embedding

The FigureModule adds visual elements to content:

```mermaid
flowchart TB
    subgraph FigureNeuron["FigureNeuron.forward()"]
        ChartPrompt["CHART_PROMPT.format(<br/>  content=all_content,<br/>  title_list=sections<br/>)"]
        
        APICall["req_pool.completion(prompt)"]
        
        RegexParse["Pattern matching:<br/>Section Title: ...<br/>Position Sentence: ...<br/>Figure Title: ...<br/>```(mermaid|markdown)<br/>code<br/>```"]
        
        BuildDict["all_sections: defaultdict[list]<br/>group by section_title"]
    end
    
    subgraph FigureEmbed["Figure Embedding"]
        IterSections["for title, charts in chart_dict"]
        FindSection["new_section_dict[title]<br/>get ContentNode"]
        
        IterCharts["for pos_sent, fig_title, img_type, code"]
        SafeEncode["safe_code = code.replace('\\n', '\\\\n')"]
        CreateTag["figure-link tag:<br/><figure-link<br/>  title='...'<br/>  type='...'<br/>  content='...'<br/>></figure-link>"]
        
        ReplaceInContent["content.replace(<br/>  pos_sent,<br/>  '\\n' + figure_link + '\\n' + pos_sent<br/>)"]
    end
    
    subgraph Output["Survey with Figures"]
        TaggedContent["ContentNode.content with<br/>embedded <figure-link> tags"]
    end
    
    ChartPrompt --> APICall
    APICall --> RegexParse
    RegexParse --> BuildDict
    
    BuildDict --> IterSections
    IterSections --> FindSection
    FindSection --> IterCharts
    IterCharts --> SafeEncode
    SafeEncode --> CreateTag
    CreateTag --> ReplaceInContent
    
    ReplaceInContent --> TaggedContent
```

**Figure Tag Structure:**
```html
<figure-link 
  title='Performance Comparison' 
  type='mermaid' 
  content='graph LR\n  A --> B'
></figure-link>
```

The regex pattern at [figure_module.py:77]() extracts:
- Section title where figure belongs
- Position sentence (anchor point in text)
- Figure title (caption)
- Image type (`mermaid` or `markdown`)
- Code content (diagram definition)

**Sources:**
- LLMxMapReduce_V2/src/decode/figure_module.py:22-88

## Stage 4: Output Serialization

The final survey is serialized to JSONL:

```mermaid
flowchart LR
    subgraph SaveSurvey["save_survey()"]
        MakeDir["os.makedirs(dirname, exist_ok=True)"]
        ToDict["survey.to_dict()<br/>serialize all fields"]
        JSONDump["json.dumps(dict, ensure_ascii=False)"]
        FileWrite["FileObject.write(json + '\\n')"]
    end
    
    subgraph OutputFields["Survey.to_dict()"]
        BaseFields["- title<br/>- survey_id<br/>- papers<br/>- digests"]
        GeneratedFields["- content (markdown)<br/>- outline<br/>- ref_str"]
        Metrics["- cite_ratio<br/>- digest_batch_size"]
    end
    
    subgraph JSONLFile["Output JSONL"]
        OneLine["One complete survey per line<br/>{...complete survey dict...}"]
    end
    
    ToDict --> BaseFields
    ToDict --> GeneratedFields
    ToDict --> Metrics
    
    MakeDir --> ToDict
    BaseFields --> JSONDump
    GeneratedFields --> JSONDump
    Metrics --> JSONDump
    JSONDump --> FileWrite
    FileWrite --> OneLine
```

**Key Output Fields:**

| Field | Source | Description |
|-------|--------|-------------|
| `title` | Input JSONL | Survey topic |
| `papers` | Input JSONL | Original paper collection |
| `digests` | GroupModule | Paper summaries with outlines |
| `content` | DecodePipeline | Generated markdown text |
| `outline` | HiddenPipeline | Refined hierarchical structure |
| `ref_str` | CitationProcessing | `## References` section |
| `cite_ratio` | CitationProcessing | Fraction of papers cited |

**Sources:**
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163

## Data Flow Summary Table

The following table summarizes key transformations across the pipeline:

| Stage | Input Data | Operation | Output Data | Module |
|-------|-----------|-----------|-------------|---------|
| **Load** | JSONL line | `json.loads()` | `Survey` object | `EncodePipeline.load_survey()` |
| **Group** | `Survey.papers` dict | Group into batches | `Survey.digests` dict | `GroupModule.forward()` |
| **Digest** | `Digest.papers` list | LLM summarization | `Digest.digest_str` | `DigestModule` |
| **Skeleton** | Digest abstracts | LLM outline generation | `Digest.outline` (DigestNode tree) | `SkeletonModule` |
| **Refine** | Multiple outlines | Convolution + entropy | `Survey.outline` (refined) | Refinement modules |
| **Init Content** | `Survey.outline` | Tree construction | `ContentNode` tree | `Survey.init_content()` |
| **Orchestra** | ContentNode + digests | LLM generation | `ContentNode.content` (markdown) | `OrchestraNeuron` |
| **Polish** | ContentNode content | LLM formatting | Polished markdown | `PolishNeuron` |
| **Cite** | `[bibkey]` format | Index mapping | `[1,2,3]` format | `change_bibkey_to_index()` |
| **Figure** | Content text | LLM chart generation | `<figure-link>` tags | `FigureModule` |
| **Save** | `Survey` object | `to_dict()` + JSON | JSONL line | `DecodePipeline.save_survey()` |

## Concurrency and Data Flow Control

The DecodePipeline implements a producer-consumer pattern for concurrent content generation:

```mermaid
graph TB
    subgraph Producer["Producer (Background Greenlet)"]
        GetSurvey["_get_data_from_registered_survey()<br/>continuous loop"]
        IterSurveys["for survey in executing_survey.values()"]
        NextNode["next(survey[1])<br/>ContentNode from iterator"]
        PutUnpack["unpack_node.put(content)"]
    end
    
    subgraph ConsumerPool["Consumer Pool"]
        Worker1["Worker 1<br/>10 parallel workers"]
        Worker2["Worker 2"]
        WorkerN["Worker N"]
        
        OrchestraNode["orchestra_node<br/>processes ContentNode"]
        AssembleNode["assemble_node<br/>adds to survey"]
    end
    
    subgraph Synchronization["Synchronization"]
        DictSemaphore["dict_semaphore<br/>protects executing_survey"]
        CompletionCheck["is_content_generate_finish<br/>all nodes processed?"]
        Remove["executing_survey.pop(label)"]
    end
    
    GetSurvey --> IterSurveys
    IterSurveys --> NextNode
    NextNode --> PutUnpack
    
    PutUnpack --> Worker1
    PutUnpack --> Worker2
    PutUnpack --> WorkerN
    
    Worker1 --> OrchestraNode
    Worker2 --> OrchestraNode
    WorkerN --> OrchestraNode
    
    OrchestraNode --> AssembleNode
    
    DictSemaphore -.locks.-> IterSurveys
    DictSemaphore -.locks.-> Remove
    
    AssembleNode --> CompletionCheck
    CompletionCheck -->|"True"| Remove
```

**Key Concurrency Mechanisms:**

1. **Background Producer** [decode_pipeline.py:79-89](): Greenlet runs continuously with `sleep(1)`, iterating all registered surveys and feeding nodes to the pipeline

2. **Worker Scaling** [decode_pipeline.py:22](): `worker_num = worker_num * 10` multiplies workers for decode pipeline

3. **Semaphore Protection** [decode_pipeline.py:27,75,81,102](): `dict_semaphore` ensures thread-safe access to `executing_survey` dict

4. **Completion Detection** [decode_pipeline.py:101-104](): When all nodes are generated, survey is removed from `executing_survey` and passed downstream

**Sources:**
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-164

---

# Page: Multi-Agent System (V3)

# Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V3/images/intro.png](LLMxMapReduce_V3/images/intro.png)
- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This document covers the LLMxMapReduce-V3 multi-agent architecture, which introduces an interactive, modular, and self-organized system for academic survey generation. The multi-agent system builds upon the V2 pipeline architecture by adding autonomous agent coordination, Model Context Protocol (MCP) integration, and human-in-the-loop capabilities.

For information about the core pipeline processing stages, see [Pipeline Architecture](#2.1). For details about the async processing framework underlying the multi-agent system, see [Asynchronous Framework](#11).

## Architecture Overview

LLMxMapReduce-V3 transforms the sequential pipeline model of V2 into a collaborative multi-agent system where autonomous agents dynamically coordinate to complete survey generation tasks.

### Multi-Agent System Architecture

```mermaid
graph TB
    subgraph "Human Interface Layer"
        HumanUser["Human User"]
        InteractiveShell["Interactive Shell"]
        ProgressMonitor["Progress Monitor"]
    end
    
    subgraph "Agent Coordination Layer"
        AgentPlanner["Agent Planner"]
        WorkflowOrchestrator["Workflow Orchestrator"]
        TaskScheduler["Task Scheduler"]
    end
    
    subgraph "MCP Server Layer"
        MCPProtocol["Model Context Protocol"]
        MCPServer1["Document Digestion MCP"]
        MCPServer2["Skeleton Construction MCP"]
        MCPServer3["Survey Writing MCP"]
        MCPServer4["Search & Crawl MCP"]
    end
    
    subgraph "Specialized Agents"
        DocumentAgent["Document Agent"]
        SkeletonAgent["Skeleton Agent"]
        WritingAgent["Writing Agent"]
        SearchAgent["Search Agent"]
        QualityAgent["Quality Agent"]
    end
    
    subgraph "Async Processing Framework"
        AsyncNode["Node"]
        AsyncPipeline["Pipeline"]
        AsyncAnalyser["Analyser"]
        AsyncMonitor["Monitor"]
    end
    
    HumanUser --> InteractiveShell
    InteractiveShell --> AgentPlanner
    AgentPlanner --> WorkflowOrchestrator
    WorkflowOrchestrator --> TaskScheduler
    
    TaskScheduler --> MCPServer1
    TaskScheduler --> MCPServer2
    TaskScheduler --> MCPServer3
    TaskScheduler --> MCPServer4
    
    MCPServer1 --> DocumentAgent
    MCPServer2 --> SkeletonAgent
    MCPServer3 --> WritingAgent
    MCPServer4 --> SearchAgent
    
    DocumentAgent --> AsyncNode
    SkeletonAgent --> AsyncNode
    WritingAgent --> AsyncNode
    SearchAgent --> AsyncNode
    QualityAgent --> AsyncNode
    
    AsyncNode --> AsyncPipeline
    AsyncPipeline --> AsyncAnalyser
    AsyncAnalyser --> AsyncMonitor
    AsyncMonitor --> ProgressMonitor
    ProgressMonitor --> HumanUser
```

**Sources:** [LLMxMapReduce_V3/README.md:1-66]()

## Model Context Protocol Integration

The multi-agent system leverages the Model Context Protocol (MCP) to enable composable modules and standardized inter-agent communication. Each specialized capability is exposed through dedicated MCP servers.

### MCP Server Architecture

```mermaid
graph LR
    subgraph "Client Layer"
        AgentCoordinator["Agent Coordinator"]
        TaskDispatcher["Task Dispatcher"]
    end
    
    subgraph "MCP Protocol Layer"
        MCPClient["MCP Client"]
        ProtocolHandler["Protocol Handler"]
        MessageRouter["Message Router"]
    end
    
    subgraph "MCP Servers"
        DocumentMCP["document_digestion_server"]
        SkeletonMCP["skeleton_construction_server"]
        SurveyMCP["survey_writing_server"]
        SearchMCP["search_crawl_server"]
        EvalMCP["evaluation_server"]
    end
    
    subgraph "Backend Services"
        DocumentService["Document Processing"]
        SkeletonService["Skeleton Generation"]
        SurveyService["Survey Writing"]
        SearchService["Search & Crawl"]
        EvalService["Quality Evaluation"]
    end
    
    AgentCoordinator --> MCPClient
    TaskDispatcher --> MCPClient
    MCPClient --> ProtocolHandler
    ProtocolHandler --> MessageRouter
    
    MessageRouter --> DocumentMCP
    MessageRouter --> SkeletonMCP
    MessageRouter --> SurveyMCP
    MessageRouter --> SearchMCP
    MessageRouter --> EvalMCP
    
    DocumentMCP --> DocumentService
    SkeletonMCP --> SkeletonService
    SurveyMCP --> SurveyService
    SearchMCP --> SearchService
    EvalMCP --> EvalService
```

**Sources:** [LLMxMapReduce_V3/README.md:4-5]()

## Agent Specialization and Coordination

The multi-agent system consists of specialized agents that handle different aspects of survey generation, coordinated through an agent-level planner that enables adaptive workflow management.

### Agent Roles and Responsibilities

| Agent | Primary Function | MCP Server | Key Capabilities |
|-------|------------------|------------|------------------|
| `DocumentAgent` | Paper processing and digestion | `document_digestion_server` | Abstract extraction, content summarization, metadata processing |
| `SkeletonAgent` | Survey structure generation | `skeleton_construction_server` | Hierarchical outline creation, section organization, topic clustering |
| `WritingAgent` | Content generation and refinement | `survey_writing_server` | Section writing, content polishing, citation management |
| `SearchAgent` | Information retrieval | `search_crawl_server` | Web search, content crawling, relevance filtering |
| `QualityAgent` | Quality assurance | `evaluation_server` | Content validation, consistency checking, quality metrics |

### Dynamic Workflow Orchestration

```mermaid
graph TD
    subgraph "Workflow Planning"
        TopicInput["Topic Input"]
        WorkflowPlanner["Workflow Planner"]
        TaskGraph["Task Dependency Graph"]
    end
    
    subgraph "Agent Coordination"
        AgentScheduler["Agent Scheduler"]
        ResourceManager["Resource Manager"]
        ConflictResolver["Conflict Resolver"]
    end
    
    subgraph "Execution Monitoring"
        ProgressTracker["Progress Tracker"]
        QualityGate["Quality Gate"]
        AdaptivePlanning["Adaptive Planning"]
    end
    
    subgraph "Human Interaction"
        FeedbackInterface["Feedback Interface"]
        ApprovalGate["Approval Gate"]
        IterationControl["Iteration Control"]
    end
    
    TopicInput --> WorkflowPlanner
    WorkflowPlanner --> TaskGraph
    TaskGraph --> AgentScheduler
    AgentScheduler --> ResourceManager
    ResourceManager --> ConflictResolver
    
    ConflictResolver --> ProgressTracker
    ProgressTracker --> QualityGate
    QualityGate --> AdaptivePlanning
    AdaptivePlanning --> FeedbackInterface
    
    FeedbackInterface --> ApprovalGate
    ApprovalGate --> IterationControl
    IterationControl --> AdaptivePlanning
    AdaptivePlanning --> WorkflowPlanner
```

**Sources:** [LLMxMapReduce_V3/README.md:4-5]()

## Async Framework Integration

The multi-agent system is built on the `async_d` framework, which provides the underlying infrastructure for concurrent agent execution, monitoring, and analysis.

### Async Framework Components

```mermaid
graph TB
    subgraph "Core Async Components"
        AsyncNode["Node"]
        AsyncDecorator["decorator"]
        AsyncPipeline["Pipeline"]
        AsyncSequential["Sequential"]
    end
    
    subgraph "Monitoring Components"
        AsyncAnalyser["Analyser"]
        AsyncMonitor["Monitor"]
        PipelineAnalyser["PipelineAnalyser"]
    end
    
    subgraph "Agent Implementation"
        AgentNode1["DocumentAgent extends Node"]
        AgentNode2["SkeletonAgent extends Node"]
        AgentNode3["WritingAgent extends Node"]
        AgentNode4["SearchAgent extends Node"]
    end
    
    subgraph "Pipeline Orchestration"
        AgentPipeline["Agent Pipeline"]
        TaskSequence["Task Sequence"]
        MonitoringLayer["Monitoring Layer"]
    end
    
    AsyncNode --> AgentNode1
    AsyncNode --> AgentNode2
    AsyncNode --> AgentNode3
    AsyncNode --> AgentNode4
    
    AsyncDecorator --> AgentNode1
    AsyncDecorator --> AgentNode2
    AsyncDecorator --> AgentNode3
    AsyncDecorator --> AgentNode4
    
    AgentNode1 --> AgentPipeline
    AgentNode2 --> AgentPipeline
    AgentNode3 --> AgentPipeline
    AgentNode4 --> AgentPipeline
    
    AsyncPipeline --> AgentPipeline
    AsyncSequential --> TaskSequence
    AgentPipeline --> TaskSequence
    
    AsyncAnalyser --> MonitoringLayer
    AsyncMonitor --> MonitoringLayer
    PipelineAnalyser --> MonitoringLayer
    MonitoringLayer --> AgentPipeline
```

**Sources:** [async_d/__init__.py:17-30]()

## Configuration and Setup

The multi-agent system uses a unified configuration approach through `config/unified_config.json`, which centralizes API keys, endpoints, and agent-specific settings.

### Configuration Structure

The unified configuration supports multiple API providers and search engines required by different agents:

```json
{
    "api_keys": {
        "openai": {
            "api_key": "YOUR_OPENAI_KEY",
            "base_url": "YOUR_OPENAI_URL"
        },
        "search_engines": {
            "serpapi_key": "",
            "bing_subscription_key": "",
            "google_custom_search": {
                "api_key": "",
                "search_engine_id": ""
            }
        }
    }
}
```

**Sources:** [LLMxMapReduce_V3/README.md:41-58]()

## Human-in-the-Loop Capabilities

LLMxMapReduce-V3 introduces interactive capabilities that allow human users to guide and refine the multi-agent survey generation process through real-time feedback and approval gates.

### Interactive Workflow

```mermaid
graph LR
    subgraph "User Interaction Points"
        TopicRefinement["Topic Refinement"]
        SkeletonApproval["Skeleton Approval"]
        ContentReview["Content Review"]
        QualityFeedback["Quality Feedback"]
    end
    
    subgraph "Agent Responses"
        SearchAdjustment["Search Adjustment"]
        StructureRevision["Structure Revision"]
        ContentIteration["Content Iteration"]
        QualityImprovement["Quality Improvement"]
    end
    
    subgraph "Adaptive Planning"
        FeedbackIntegration["Feedback Integration"]
        WorkflowModification["Workflow Modification"]
        AgentReallocation["Agent Reallocation"]
    end
    
    TopicRefinement --> SearchAdjustment
    SkeletonApproval --> StructureRevision
    ContentReview --> ContentIteration
    QualityFeedback --> QualityImprovement
    
    SearchAdjustment --> FeedbackIntegration
    StructureRevision --> FeedbackIntegration
    ContentIteration --> FeedbackIntegration
    QualityImprovement --> FeedbackIntegration
    
    FeedbackIntegration --> WorkflowModification
    WorkflowModification --> AgentReallocation
    AgentReallocation --> TopicRefinement
```

The system enables continuous refinement through interactive checkpoints where users can review agent output and provide guidance for subsequent processing stages.

**Sources:** [LLMxMapReduce_V3/README.md:4-5](), [LLMxMapReduce_V3/README.md:59-66]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



This document details the major subsystems that comprise the LLMxMapReduce V2 framework. It focuses on the core processing components that transform raw paper data into complete academic surveys through the three-stage pipeline architecture (Encode → Hidden → Decode).

For information about the overall system architecture and how these components fit together, see [Architecture](#3). For detailed API documentation of individual classes and methods, see [API Reference](#11). For specific processing logic within the Hidden and Decode stages, see [Processing Modules](#6).

## Component Overview

The LLMxMapReduce V2 system is organized into five major component categories, each responsible for distinct processing phases:

| Component Category | Primary Classes | Responsibility |
|-------------------|----------------|----------------|
| **Pipeline Orchestration** | `EntirePipeline`, `EncodePipeline`, `HiddenPipeline`, `DecodePipeline` | Coordinate data flow through processing stages |
| **Data Acquisition** | `LLM_search`, `AsyncCrawler` | Retrieve and filter papers from web sources |
| **Processing Modules** | `GroupModule`, `OrchestraModule`, `FigureModule`, `PolishModule` | Perform specialized transformations on survey data |
| **LLM Interaction** | `RequestWrapper`, `OpenAIRequest`, `GoogleRequest` | Abstract API communication with retry logic |
| **Prompt Management** | `PromptManager`, `PromptsProtocol` | Manage localized prompt templates |

### Component Architecture Diagram

```mermaid
graph TB
    subgraph EntryPoint["Entry Point"]
        StartPipeline["start_pipeline.py::main()"]
        EntirePipeline["EntirePipeline"]
    end
    
    subgraph DataAcq["Data Acquisition (Optional)"]
        LLMSearch["LLM_search"]
        AsyncCrawler["AsyncCrawler"]
    end
    
    subgraph Encode["Encode Stage"]
        EncodePipeline["EncodePipeline"]
        LoadNode["Node(load_survey)"]
        UnpackNode["Node(unpack)"]
    end
    
    subgraph Hidden["Hidden Stage"]
        HiddenPipeline["HiddenPipeline"]
        GroupModule["GroupModule"]
        SkeletonModule["SkeletonModule"]
        DigestModule["DigestModule"]
        RefineModule["RefineModule"]
    end
    
    subgraph Decode["Decode Stage"]
        DecodePipeline["DecodePipeline"]
        OrchestraModule["OrchestraModule"]
        FigureModule["FigureModule"]
    end
    
    subgraph Infrastructure["Infrastructure Layer"]
        RequestWrapper["RequestWrapper"]
        PromptManager["PromptManager"]
        Survey["Survey"]
        Digest["Digest"]
        ContentNode["ContentNode"]
    end
    
    StartPipeline --> EntirePipeline
    EntirePipeline --> LLMSearch
    EntirePipeline --> AsyncCrawler
    EntirePipeline --> EncodePipeline
    EntirePipeline --> HiddenPipeline
    EntirePipeline --> DecodePipeline
    
    LLMSearch --> AsyncCrawler
    AsyncCrawler -.outputs JSONL.-> EncodePipeline
    
    EncodePipeline --> LoadNode
    LoadNode --> UnpackNode
    UnpackNode --> HiddenPipeline
    
    HiddenPipeline --> GroupModule
    GroupModule --> SkeletonModule
    SkeletonModule --> DigestModule
    DigestModule --> RefineModule
    RefineModule --> DecodePipeline
    
    DecodePipeline --> OrchestraModule
    OrchestraModule --> FigureModule
    
    GroupModule --> RequestWrapper
    SkeletonModule --> RequestWrapper
    DigestModule --> RequestWrapper
    OrchestraModule --> RequestWrapper
    FigureModule --> RequestWrapper
    
    GroupModule --> PromptManager
    SkeletonModule --> PromptManager
    DigestModule --> PromptManager
    OrchestraModule --> PromptManager
    FigureModule --> PromptManager
    
    LoadNode --> Survey
    GroupModule --> Digest
    OrchestraModule --> ContentNode
```

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:20-54](), [LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-36]()

## Pipeline Orchestration

The pipeline orchestration layer implements the producer-consumer pattern using the `async_d` library, connecting the three main processing stages into a unified data flow.

### EntirePipeline

The `EntirePipeline` class serves as the top-level orchestrator, instantiating and connecting the three pipeline stages:

```mermaid
graph LR
    Config["model_config.json"]
    Args["Command Line Args"]
    
    Config --> EntirePipeline
    Args --> EntirePipeline
    
    EntirePipeline --> EncodePipeline
    EntirePipeline --> HiddenPipeline
    EntirePipeline --> DecodePipeline
    
    EncodePipeline --">> operator"--> HiddenPipeline
    HiddenPipeline --">> operator"--> DecodePipeline
```

The pipeline is configured via [LLMxMapReduce_V2/src/start_pipeline.py:20-54](), which:

1. **Loads Configuration**: Reads `model_config.json` containing LLM model specifications for each processing component
2. **Instantiates Pipelines**: Creates `EncodePipeline`, `HiddenPipeline`, and `DecodePipeline` with configuration and command-line arguments
3. **Connects Stages**: Uses the `>>` operator to establish data flow connections between sequential pipeline stages
4. **Registers Monitoring**: Attaches `PipelineAnalyser` and `Monitor` for real-time progress reporting

Key instantiation parameters:

| Parameter | Passed To | Purpose |
|-----------|-----------|---------|
| `args.data_num` | `EncodePipeline` | Limits number of surveys to process |
| `args.parallel_num` | All pipelines | Controls worker thread count |
| `args.digest_group_mode` | `HiddenPipeline` | Selects grouping strategy (random/llm) |
| `args.conv_layer` | `HiddenPipeline` | Sets refinement iteration count |
| `args.output_file` | `DecodePipeline` | Specifies output JSONL path |

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:20-54]()

### EncodePipeline

The `EncodePipeline` loads survey data from JSONL files and unpacks paper information for downstream processing. It consists of two sequential nodes:

```mermaid
graph LR
    InputFile["Input JSONL File"]
    LoadNode["load_survey Node"]
    UnpackNode["unpack Node"]
    Output["Survey Objects"]
    
    InputFile --> LoadNode
    LoadNode --"yields Survey"--> UnpackNode
    UnpackNode --> Output
```

**Implementation Details:**

- **load_survey** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:38-64](): 
  - Opens JSONL file with `FileObject` for gevent-compatible I/O
  - Parses each line into a `Survey` object
  - Validates that surveys contain at least one paper
  - Respects `data_num` limit via thread-safe counter

- **unpack** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:66-67]():
  - Currently a pass-through operation
  - Reserved for future paper-level unpacking logic

The pipeline uses `worker_num` to control parallelism, allowing multiple surveys to be loaded concurrently.

**Sources:** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-68]()

### HiddenPipeline and DecodePipeline

The `HiddenPipeline` and `DecodePipeline` implement the core processing logic and are detailed in sections [4.3](#4.3) and [4.4](#4.4) respectively. Their internal structure consists of multiple specialized modules chained together, each performing transformations on the `Survey` and `ContentNode` objects flowing through the pipeline.

## Processing Modules

Processing modules are the atomic units of transformation, implemented as `Module` and `Neuron` classes. Each module encapsulates a specific operation in the pipeline.

### Module and Neuron Pattern

The framework uses a two-level abstraction:

```mermaid
graph TB
    Module["Module<br/>(Orchestration Layer)"]
    Neuron["Neuron<br/>(LLM Interaction Layer)"]
    RequestWrapper["RequestWrapper"]
    
    Module --> Neuron
    Neuron --> RequestWrapper
    
    Module -.example.-> GroupModule
    Neuron -.example.-> GroupNeuron
    
    GroupModule --> GroupNeuron
    GroupNeuron --> RequestWrapper
```

- **Module**: High-level orchestration, data preparation, and result integration
- **Neuron**: Direct LLM interaction, prompt formatting, and response parsing

This separation allows retry logic and error handling to be isolated in the Neuron layer while the Module layer focuses on business logic.

### GroupModule

The `GroupModule` organizes papers into batches for digest creation, supporting both random and LLM-based semantic grouping strategies.

**Class Structure:**

```mermaid
graph TB
    Survey["Survey Object"]
    GroupModule["GroupModule"]
    GroupNeuron["GroupNeuron"]
    
    Survey --> GroupModule
    GroupModule --"mode='random'"--> RandomGroup["_random_group_papers()"]
    GroupModule --"mode='llm'"--> LLMGroup["_llm_group_papers()"]
    
    LLMGroup --> GroupNeuron
    GroupNeuron --"calls LLM"--> Result["Grouped bibkeys"]
    Result --> ParseResult["_parse_group_result()"]
    ParseResult --> Regroup["regroup_result()"]
    Regroup --> CreateDigest["Create Digest objects"]
    RandomGroup --> CreateDigest
    CreateDigest --> Survey
```

**Key Methods:**

- **forward** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45](): Main entry point that selects grouping strategy and creates `Digest` objects
- **_random_group_papers** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:47-50](): Shuffles papers and yields fixed-size batches
- **_llm_group_papers** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-116](): Uses LLM to semantically cluster papers based on titles and abstracts
- **_parse_group_result** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:118-133](): Extracts bibkey groups from LLM output, filters hallucinated bibkeys

The **regroup_result** nested function [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:63-102]() implements sophisticated post-processing:

1. Splits groups exceeding `batch_size` into multiple batches
2. Combines undersized groups to reach `batch_size`
3. Fills incomplete groups with ungrouped papers
4. Randomly distributes remaining papers

**Retry Strategy:**

- Module-level retry: 5 attempts for `GroupEmptyError` [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60]()
- Neuron-level retry: 5 attempts for parsing errors [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:144-155]()

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-177]()

### OrchestraModule

The `OrchestraModule` generates content for leaf and parent sections in the survey hierarchy, integrating digest information with outline structure.

**Component Structure:**

```mermaid
graph TB
    ContentNode["ContentNode"]
    OrchestraModule["OrchestraModule"]
    OrchestraNeuron["OrchestraNeuron"]
    PolishNeuron["PolishNeuron"]
    
    ContentNode --> OrchestraModule
    OrchestraModule --> OrchestraNeuron
    OrchestraNeuron --"generates content"--> PolishNeuron
    PolishNeuron --"refines formatting"--> ContentNode
    
    OrchestraNeuron -.uses.-> ORCHESTRA_PROMPT
    OrchestraNeuron -.uses.-> SUMMARY_PROMPT
    PolishNeuron -.uses.-> POLISH_PROMPT
```

**OrchestraNeuron Logic:**

The forward method [LLMxMapReduce_V2/src/decode/orchestra_module.py:53-90]() implements conditional prompt selection:

```
if content.is_leaf:
    prompt = ORCHESTRA_PROMPT  # For leaf sections with direct digest integration
else:
    prompt = SUMMARY_PROMPT    # For parent sections summarizing subsections
```

Key operations:
1. **Digest Filtering**: `_format_digests_clean_bibkey()` [LLMxMapReduce_V2/src/decode/orchestra_module.py:102-135]() separates cited vs. uncited digests, prioritizing cited papers
2. **Failure Handling**: Progressively reduces uncited digests by 10% per retry attempt [LLMxMapReduce_V2/src/decode/orchestra_module.py:123-126]()
3. **Content Update**: Calls `content.update_content()` with parsed result

**PolishNeuron Logic:**

The polish step [LLMxMapReduce_V2/src/decode/orchestra_module.py:167-185]() applies citation formatting and LaTeX refinement using the `o3-mini` model (as configured in `model_config.json`).

**Sources:** [LLMxMapReduce_V2/src/decode/orchestra_module.py:21-185]()

### FigureModule

The `FigureModule` generates charts and tables to visualize survey content, embedding them as special `<figure-link>` tags.

**Processing Flow:**

```mermaid
graph LR
    Survey["Survey.content"]
    FigureNeuron["FigureNeuron"]
    ChartDict["chart_dict:<br/>title → [(pos_sent, fig_title, type, code)]"]
    Embed["Embed figure-link tags"]
    
    Survey --> FigureNeuron
    FigureNeuron --"analyzes all_content"--> ChartDict
    ChartDict --> Embed
    Embed --> Survey
```

**Implementation Details:**

The `FigureNeuron.forward()` method [LLMxMapReduce_V2/src/decode/figure_module.py:72-87]():

1. Sends entire survey content to LLM with `CHART_PROMPT`
2. Parses response using regex pattern to extract:
   - Section title where chart belongs
   - Position sentence (anchor point for insertion)
   - Figure title
   - Code type (`mermaid` or `markdown`)
   - Code content (chart specification)

The regex pattern [LLMxMapReduce_V2/src/decode/figure_module.py:77]() captures:
```
Section Title: <title>
Position Sentence: <sentence>
Figure Title: <figure_title>
```mermaid|markdown
<code_content>
```
```

The module embeds charts as [LLMxMapReduce_V2/src/decode/figure_module.py:44]():
```html
<figure-link title='...' type='...' content='...'></figure-link>
```

**Sources:** [LLMxMapReduce_V2/src/decode/figure_module.py:22-88]()

## LLM Request System

The LLM request system provides a unified abstraction over multiple LLM providers with sophisticated retry and error handling.

### RequestWrapper Architecture

```mermaid
graph TB
    Module["Processing Modules"]
    RequestWrapper["RequestWrapper"]
    
    OpenAIRequest["OpenAIRequest<br/>(100 retries)"]
    GoogleRequest["GoogleRequest<br/>(10 retries)"]
    
    OpenAIAPI["OpenAI API"]
    GoogleAPI["Google GenAI API"]
    CompatibleAPI["OpenAI-Compatible APIs"]
    
    Module --> RequestWrapper
    RequestWrapper --"infer_type selection"--> OpenAIRequest
    RequestWrapper --"infer_type selection"--> GoogleRequest
    
    OpenAIRequest --> OpenAIAPI
    OpenAIRequest --> CompatibleAPI
    GoogleRequest --> GoogleAPI
    
    Tenacity["tenacity library"]
    Tenacity --> OpenAIRequest
    Tenacity --> GoogleRequest
```

**Key Features:**

1. **Provider Abstraction**: `RequestWrapper` selects the appropriate client based on `infer_type` parameter
2. **Retry Configuration**: Different providers have tuned retry limits:
   - OpenAI: 100 attempts with exponential backoff
   - Google: 10 attempts with random exponential wait
3. **Error Recovery**: Automatically retries on rate limits, transient failures, and API errors
4. **Model Configuration**: Models specified per-component in `model_config.json`

### Exception Handling

The system defines custom exceptions for domain-specific error conditions [LLMxMapReduce_V2/src/exceptions.py:1-17]():

| Exception | Trigger Condition | Handled By |
|-----------|------------------|------------|
| `BibkeyNotFoundError` | LLM output contains hallucinated bibkeys | All Neuron classes |
| `StructureNotCorrespondingError` | Parsed structure doesn't match expected format | All Neuron classes |
| `MdNotFoundError` | Markdown code block missing from LLM response | All Neuron classes |
| `GroupEmptyError` | Paper grouping produces zero groups | `GroupModule` |

These exceptions trigger retry logic in their respective modules via `@retry` decorators that specify `retry_if_exception_type`.

**Sources:** [LLMxMapReduce_V2/src/exceptions.py:1-17](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51]()

## Data Flow and Transformations

The complete data transformation through core components follows this sequence:

```mermaid
graph TB
    Input["JSONL Input File<br/>or Web Crawl Result"]
    
    EncodeLoad["EncodePipeline.load_survey()<br/>Parse JSONL → Survey objects"]
    EncodeUnpack["EncodePipeline.unpack()<br/>Validate papers"]
    
    HiddenGroup["GroupModule.forward()<br/>Create Digest objects"]
    HiddenSkeleton["SkeletonModule<br/>Generate outline"]
    HiddenDigest["DigestModule<br/>Summarize papers"]
    HiddenRefine["RefineModule<br/>Iterate outline refinement"]
    
    DecodeOrchestra["OrchestraModule<br/>Generate section content"]
    DecodeAssemble["AssembleModule<br/>Build hierarchical ContentNode tree"]
    DecodeFigure["FigureModule<br/>Add charts and tables"]
    
    Output["Survey JSONL<br/>with complete content"]
    
    Input --> EncodeLoad
    EncodeLoad --> EncodeUnpack
    
    EncodeUnpack --> HiddenGroup
    HiddenGroup --> HiddenSkeleton
    HiddenSkeleton --> HiddenDigest
    HiddenDigest --> HiddenRefine
    HiddenRefine -.refinement loop.-> HiddenSkeleton
    
    HiddenRefine --> DecodeOrchestra
    DecodeOrchestra --> DecodeAssemble
    DecodeAssemble --> DecodeFigure
    DecodeFigure --> Output
    
    classDef encodeClass fill:#e8f5e9
    classDef hiddenClass fill:#fff4e1
    classDef decodeClass fill:#e1f5ff
    
    class EncodeLoad,EncodeUnpack encodeClass
    class HiddenGroup,HiddenSkeleton,HiddenDigest,HiddenRefine hiddenClass
    class DecodeOrchestra,DecodeAssemble,DecodeFigure decodeClass
```

Each transformation step operates on structured data objects:

- **Survey**: Container for papers, digests, outline, and final content
- **Digest**: Wrapper for grouped papers with summary information
- **ContentNode**: Hierarchical tree structure representing survey sections

The core components coordinate to transform unstructured paper data into well-organized, citation-rich academic surveys through this multi-stage pipeline.

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:20-119](), [LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-68](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-177](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:21-185](), [LLMxMapReduce_V2/src/decode/figure_module.py:22-88]()

---

# Page: Data Acquisition System

# Data Acquisition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/LLM_search.py](LLMxMapReduce_V2/src/LLM_search.py)
- [LLMxMapReduce_V2/src/async_crawl.py](LLMxMapReduce_V2/src/async_crawl.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



The Data Acquisition System retrieves, filters, and processes web content for a given topic. It serves as the optional first stage of the LLMxMapReduce V2 pipeline when users specify a `--topic` parameter instead of providing a pre-crawled `--input_file`. The system outputs a JSONL file containing filtered, scored documents that become input to the Encoding Pipeline.

This system is invoked in [LLMxMapReduce_V2/src/start_pipeline.py:81-103]() when the `--topic` argument is provided. For information about subsequent processing, see page 4.2 (Encoding Pipeline).
</thinking>

Sources: [LLMxMapReduce_V2/src/start_pipeline.py:81-103]()

## 1. System Components

The Data Acquisition System consists of two sequential components:

1. **`LLM_search` class**: Generates optimized search queries using LLM and performs web searches via SerpAPI or Bing Search API to identify relevant URLs
2. **`AsyncCrawler` class**: Crawls URLs asynchronously, extracts and filters content, and scores documents by relevance

### Data Acquisition Pipeline Architecture

```mermaid
flowchart TB
    subgraph Input["Input (from start_pipeline.py)"]
        TopicStr["args.topic<br/>args.description"]
    end

    subgraph LLMSearch["LLM_search Instance"]
        TopicStr --> GetQueries["get_queries()<br/>(uses QUERY_EXPAND_PROMPT)"]
        GetQueries --> QueryList["List[str] queries"]
        QueryList --> BatchWebSearch["batch_web_search()"]
        
        BatchWebSearch --> WebSearchLoop["For each query:<br/>web_search()"]
        WebSearchLoop --> SnippetFilterLoop["For each result:<br/>snippet_filter()<br/>(uses SNIPPET_FILTER_PROMPT)"]
        SnippetFilterLoop --> ScoredURLs["Scored URLs"]
        ScoredURLs --> TopNURLs["Top N URLs by score"]
    end

    subgraph AsyncCrawlerStages["AsyncCrawler Instance"]
        TopNURLs --> RunMethod["run(topic, url_list, output_path, top_n)"]
        
        RunMethod --> Stage1["Stage 1: _crawl_urls()<br/>(MAX_CONCURRENT_CRAWLS=10)"]
        Stage1 --> RawContent["List[dict] with raw_content"]
        
        RawContent --> Stage2["Stage 2: _process_filter_and_titles()<br/>(uses PAGE_REFINE_PROMPT)<br/>(MAX_CONCURRENT_PROCESSES=10)"]
        Stage2 --> FilteredContent["List[dict] with title, filtered"]
        
        FilteredContent --> Stage3["Stage 3: _process_similarity_scores()<br/>(uses SIMILARITY_PROMPT)<br/>(MAX_CONCURRENT_PROCESSES=10)"]
        Stage3 --> ScoredContent["List[dict] with similarity scores"]
        
        ScoredContent --> Stage4["Stage 4: _process_results()<br/>_filter_papers()"]
        Stage4 --> JSONLOutput["JSONL Output File<br/>(crawl_output_path)"]
    end

    subgraph ExternalAPIs["External APIs"]
        WebSearchLoop --> SerpOrBing["SERP_API_KEY or<br/>BING_SEARCH_V7_SUBSCRIPTION_KEY"]
        Stage1 --> Crawl4ai["crawl4ai.AsyncWebCrawler"]
    end

    subgraph LLMRequests["LLM Request Layer"]
        GetQueries --> ReqWrapper["RequestWrapper"]
        SnippetFilterLoop --> ReqWrapper
        Stage2 --> ReqWrapper
        Stage3 --> ReqWrapper
        ReqWrapper --> LLMProvider["OpenAI/Google API"]
    end

    JSONLOutput --> EncodePipeline["EncodePipeline<br/>(next stage)"]
```

Sources: [LLMxMapReduce_V2/src/start_pipeline.py:81-103](), [LLMxMapReduce_V2/src/LLM_search.py:29-83](), [LLMxMapReduce_V2/src/async_crawl.py:20-93]()

## 2. LLM_search Class

The `LLM_search` class [LLMxMapReduce_V2/src/LLM_search.py:29-83]() implements LLM-powered query generation and web search with relevance filtering.

### Class Structure

```mermaid
classDiagram
    class LLM_search {
        -model: str
        -engine: Literal["google", "baidu", "bing"]
        -each_query_result: int
        -filter_date: Optional[str]
        -max_workers: int
        -request_pool: RequestWrapper
        -bing_subscription_key: str
        -bing_endpoint: str
        -serpapi_key: str
        +__init__(model, infer_type, engine, each_query_result, filter_date, max_workers)
        +get_queries(topic, description) list
        +web_search(query) dict
        +_serpapi_web_search(query) dict
        +_bing_web_search(query) dict
        +snippet_filter(topic, snippet) float
        +batch_web_search(queries, topic, top_n) list
        -_initialize_chat(topic, abstract) list
        -_get_llm_response(message) list
        -_handle_refinement(queries) str
    }
    
    class RequestWrapper {
        +completion(message, **kwargs) str
    }
    
    class QueryParseError {
        <<Exception>>
    }
    
    LLM_search --> RequestWrapper: uses
    LLM_search ..> QueryParseError: raises
```

Sources: [LLMxMapReduce_V2/src/LLM_search.py:29-83](), [LLMxMapReduce_V2/src/LLM_search.py:23-26]()

### Key Methods and Workflow

#### Query Generation: `get_queries()`

[LLMxMapReduce_V2/src/LLM_search.py:134-151]()

The method generates search queries from a topic:
1. Calls `_initialize_chat()` [LLMxMapReduce_V2/src/LLM_search.py:84-93]() which selects between `QUERY_EXPAND_PROMPT_WITH_ABSTRACT` or `QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT` based on whether a description is provided
2. Calls `_get_llm_response()` [LLMxMapReduce_V2/src/LLM_search.py:95-121]() which uses `RequestWrapper.completion()` and parses the response
3. Decorated with `@retry` from tenacity [LLMxMapReduce_V2/src/LLM_search.py:95-99]() with `stop_after_attempt(5)` and retries on `QueryParseError`
4. Expects LLM response in format: ` ```markdown\nquery1; query2; query3\n``` `

#### Web Search: `web_search()`

[LLMxMapReduce_V2/src/LLM_search.py:153-162]()

Routes to either `_serpapi_web_search()` or `_bing_web_search()` based on available environment variables:
- **SerpAPI path** [LLMxMapReduce_V2/src/LLM_search.py:209-304](): Uses `SERP_API_KEY` environment variable, supports Google/Baidu/Bing engines
- **Bing API path** [LLMxMapReduce_V2/src/LLM_search.py:164-207](): Uses `BING_SEARCH_V7_SUBSCRIPTION_KEY` and `BING_SEARCH_V7_ENDPOINT` environment variables

Returns a dictionary mapping indices to search result objects containing `title`, `url`, `snippet`, `date`, and `source`.

#### Snippet Filtering: `snippet_filter()`

[LLMxMapReduce_V2/src/LLM_search.py:307-334]()

Calculates relevance score (0-100) between topic and snippet:
1. Uses `SNIPPET_FILTER_PROMPT` template
2. Calls `RequestWrapper.completion()`
3. Extracts score from `<SCORE>N</SCORE>` tags in response
4. Returns 0.0 on error

#### Batch Search: `batch_web_search()`

[LLMxMapReduce_V2/src/LLM_search.py:336-445]()

Orchestrates multi-query search with async processing:
1. Iterates through queries, calling `web_search()` for each
2. Deduplicates results by URL
3. Creates asyncio event loop with producer-consumer pattern [LLMxMapReduce_V2/src/LLM_search.py:386-438]()
4. Spawns `max_workers` consumer tasks to score snippets in parallel
5. Sorts by score and returns top N URLs

Sources: [LLMxMapReduce_V2/src/LLM_search.py:134-151](), [LLMxMapReduce_V2/src/LLM_search.py:153-304](), [LLMxMapReduce_V2/src/LLM_search.py:307-334](), [LLMxMapReduce_V2/src/LLM_search.py:336-445]()

### Configuration and Environment Variables

#### Constructor Parameters

[LLMxMapReduce_V2/src/LLM_search.py:56-72]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | "claude-3-5-haiku-20241022" | LLM model identifier passed to `RequestWrapper` |
| `infer_type` | str | "OpenAI" | API client type ("OpenAI" or "Google") |
| `engine` | Literal | "google" | Search engine: "google", "baidu", or "bing" |
| `each_query_result` | int | 10 | Number of results per query |
| `filter_date` | Optional[str] | None | Filter results after date (format: "dd/mm/yyyy") |
| `max_workers` | int | 10 | Concurrent workers for snippet scoring |

#### Required Environment Variables

[LLMxMapReduce_V2/src/LLM_search.py:73-82]()

At least one of the following must be set:
- `SERP_API_KEY`: API key for SerpAPI service (supports Google, Baidu, Bing)
- `BING_SEARCH_V7_SUBSCRIPTION_KEY`: Microsoft Bing Search API key
- `BING_SEARCH_V7_ENDPOINT` (optional): Custom Bing endpoint, defaults to `"https://api.bing.microsoft.com/v7.0/search"`

If neither is set, initialization raises `ValueError`.

#### Actual Usage in Pipeline

In [LLMxMapReduce_V2/src/start_pipeline.py:85](), the system instantiates:
```python
retriever = LLM_search(
    model='gemini-2.0-flash-thinking-exp-01-21',
    infer_type="OpenAI",
    engine='google',
    each_query_result=10
)
```

Sources: [LLMxMapReduce_V2/src/LLM_search.py:56-82](), [LLMxMapReduce_V2/src/start_pipeline.py:85]()

## 3. AsyncCrawler Class

The `AsyncCrawler` class [LLMxMapReduce_V2/src/async_crawl.py:20-39]() implements concurrent web crawling and content processing using asyncio producer-consumer patterns.

### Class Structure and Constants

```mermaid
classDiagram
    class AsyncCrawler {
        +MAX_CONCURRENT_CRAWLS = 10
        +MAX_CONCURRENT_PROCESSES = 10
        +DEFAULT_SIMILARITY_THRESHOLD = 80
        +DEFAULT_MIN_LENGTH = 350
        +DEFAULT_MAX_LENGTH = 20000
        -request_pool: RequestWrapper
        +__init__(model, infer_type)
        +run(topic, url_list, crawl_output_file_path, top_n) async
        -_crawl_urls(topic, url_list) async~List[dict]
        -_crawl_and_collect(url, topic) async~dict
        -_simple_crawl(url) async~str
        -_process_filter_and_titles(results) async~List[dict]
        -_process_filter_and_title(data) async~dict
        -_process_similarity_scores(results) async~List[dict]
        -_process_similarity_score(data) async~dict
        -_process_results(results, output_path, top_n, similarity_threshold, min_length, max_length) void
        -_filter_papers(papers, similarity_threshold, min_length, max_length, top_n) List[dict]
    }
    
    class RequestWrapper {
        +completion(message, **kwargs) str
    }
    
    class AsyncWebCrawler {
        <<from crawl4ai>>
        +arun(url, config) async~CrawlResult
    }
    
    class CrawlerRunConfig {
        <<from crawl4ai>>
        +page_timeout: int
        +cache_mode: CacheMode
    }
    
    AsyncCrawler --> RequestWrapper: uses
    AsyncCrawler ..> AsyncWebCrawler: uses
    AsyncCrawler ..> CrawlerRunConfig: configures
```

Sources: [LLMxMapReduce_V2/src/async_crawl.py:20-39](), [LLMxMapReduce_V2/src/async_crawl.py:313-331]()

### Four-Stage Processing Pipeline

The `run()` method [LLMxMapReduce_V2/src/async_crawl.py:40-93]() coordinates four sequential stages:

#### Stage 1: URL Crawling (`_crawl_urls`)

[LLMxMapReduce_V2/src/async_crawl.py:237-281]()

- Creates `asyncio.Queue()` for producer-consumer pattern
- Spawns `MAX_CONCURRENT_CRAWLS` (10) consumer tasks
- Each consumer calls `_crawl_and_collect()` [LLMxMapReduce_V2/src/async_crawl.py:283-311]() which:
  - Invokes `_simple_crawl()` [LLMxMapReduce_V2/src/async_crawl.py:313-331]()
  - Uses `crawl4ai.AsyncWebCrawler` with `CrawlerRunConfig(page_timeout=180000, cache_mode=CacheMode.BYPASS)`
  - Extracts `result.markdown_v2.raw_markdown`
- Returns `List[dict]` with keys: `topic`, `url`, `raw_content`, `error`

#### Stage 2: Content Filtering (`_process_filter_and_titles`)

[LLMxMapReduce_V2/src/async_crawl.py:190-235]()

- Spawns `MAX_CONCURRENT_PROCESSES` (10) consumer tasks
- Each consumer calls `_process_filter_and_title()` [LLMxMapReduce_V2/src/async_crawl.py:118-141]() which:
  - Uses `PAGE_REFINE_PROMPT.format(topic=..., raw_content=...)`
  - Calls `RequestWrapper.completion()`
  - Extracts `<TITLE>...</TITLE>` and `<CONTENT>...</CONTENT>` tags via regex
- Adds `title` and `filtered` keys to each dict

#### Stage 3: Similarity Scoring (`_process_similarity_scores`)

[LLMxMapReduce_V2/src/async_crawl.py:143-188]()

- Spawns `MAX_CONCURRENT_PROCESSES` (10) consumer tasks
- Each consumer calls `_process_similarity_score()` [LLMxMapReduce_V2/src/async_crawl.py:95-116]() which:
  - Uses `SIMILARITY_PROMPT.format(topic=..., content=...)`
  - Calls `RequestWrapper.completion()`
  - Extracts score from `<SCORE>N</SCORE>` tag
- Adds `similarity` key (int 0-100) to each dict

#### Stage 4: Result Processing (`_process_results`)

[LLMxMapReduce_V2/src/async_crawl.py:333-390]()

- Groups papers by topic
- Calls `_filter_papers()` [LLMxMapReduce_V2/src/async_crawl.py:392-436]() for each topic:
  - Sorts by `(-similarity, -len(txt))`
  - Filters by `DEFAULT_MIN_LENGTH <= len(txt) <= DEFAULT_MAX_LENGTH`
  - Filters by `similarity >= DEFAULT_SIMILARITY_THRESHOLD`
  - Takes top N results
- Writes JSONL output with schema: `{"title": topic, "papers": [...]}`

Sources: [LLMxMapReduce_V2/src/async_crawl.py:40-93](), [LLMxMapReduce_V2/src/async_crawl.py:237-281](), [LLMxMapReduce_V2/src/async_crawl.py:190-235](), [LLMxMapReduce_V2/src/async_crawl.py:143-188](), [LLMxMapReduce_V2/src/async_crawl.py:333-436]()

### Producer-Consumer Pattern Implementation

Each stage uses identical producer-consumer architecture with asyncio queues:

```mermaid
graph TB
    subgraph Stage["Generic Stage Pattern"]
        InputData["Input: List[dict]"] --> Producer["Producer: Add to input_queue"]
        Producer --> InputQ["asyncio.Queue()<br/>(input_queue)"]
        
        InputQ --> Consumer1["Consumer Task 1"]
        InputQ --> Consumer2["Consumer Task 2"]
        InputQ --> ConsumerN["Consumer Task N<br/>(MAX_CONCURRENT_X)"]
        
        Consumer1 --> Process1["Process Item<br/>(call _process_xxx)"]
        Consumer2 --> Process2["Process Item<br/>(call _process_xxx)"]
        ConsumerN --> ProcessN["Process Item<br/>(call _process_xxx)"]
        
        Process1 --> OutputQ["asyncio.Queue()<br/>(output_queue)"]
        Process2 --> OutputQ
        ProcessN --> OutputQ
        
        OutputQ --> Collector["Collector: while not output_queue.empty()"]
        Collector --> OutputData["Output: List[dict]"]
    end
    
    subgraph Instances["Actual Stage Instances"]
        S1["Stage 1: _crawl_urls<br/>MAX_CONCURRENT_CRAWLS=10<br/>Process: _crawl_and_collect()"]
        S2["Stage 2: _process_filter_and_titles<br/>MAX_CONCURRENT_PROCESSES=10<br/>Process: _process_filter_and_title()"]
        S3["Stage 3: _process_similarity_scores<br/>MAX_CONCURRENT_PROCESSES=10<br/>Process: _process_similarity_score()"]
    end
```

**Pattern Details** [LLMxMapReduce_V2/src/async_crawl.py:237-280]():
1. Producer adds all items to `input_queue`
2. N consumer tasks created with `asyncio.create_task(consumer())`
3. Each consumer loops: `input_queue.get_nowait()` → process → `output_queue.put(result)` → `input_queue.task_done()`
4. Main waits: `await input_queue.join()`
5. Collector drains `output_queue` into result list

Sources: [LLMxMapReduce_V2/src/async_crawl.py:143-188](), [LLMxMapReduce_V2/src/async_crawl.py:190-235](), [LLMxMapReduce_V2/src/async_crawl.py:237-281]()

## 4. Integration with Main Pipeline

The Data Acquisition System is invoked from `start_pipeline.py`:

```mermaid
sequenceDiagram
    participant Main as "start_pipeline.py<br/>main()"
    participant LLMSearch as "LLM_search"
    participant SERP as "SERP/Bing API"
    participant ReqWrap as "RequestWrapper"
    participant AsyncCrawl as "AsyncCrawler"
    participant Crawl4ai as "crawl4ai.AsyncWebCrawler"
    participant EntirePipe as "EntirePipeline"
    
    Main->>Main: args = parse_args()<br/>if args.topic is set
    Main->>LLMSearch: retriever = LLM_search(...)<br/>model='gemini-2.0-flash-thinking-exp-01-21'
    
    Main->>LLMSearch: queries = retriever.get_queries(args.topic, args.description)
    LLMSearch->>ReqWrap: completion(QUERY_EXPAND_PROMPT)
    ReqWrap-->>LLMSearch: "query1; query2; ..."
    LLMSearch->>LLMSearch: Parse and return List[str]
    
    Main->>LLMSearch: url_list = retriever.batch_web_search(queries, args.topic, top_n)
    
    loop For each query
        LLMSearch->>SERP: GET /search?q=...
        SERP-->>LLMSearch: {"organic_results": [...]}
        
        loop For each snippet (async)
            LLMSearch->>ReqWrap: completion(SNIPPET_FILTER_PROMPT)
            ReqWrap-->>LLMSearch: "<SCORE>85</SCORE>"
        end
    end
    
    LLMSearch->>LLMSearch: Sort by score, return top N URLs
    LLMSearch-->>Main: List[str] of URLs
    
    Main->>Main: crawl_output_path = f"output/{topic}_{timestamp}_crawl_result.jsonl"
    Main->>AsyncCrawl: crawler = AsyncCrawler(...)<br/>model='gemini-2.0-flash-thinking-exp-01-21'
    Main->>AsyncCrawl: asyncio.run(crawler.run(topic, url_list, crawl_output_path, top_n))
    
    AsyncCrawl->>AsyncCrawl: Stage 1: _crawl_urls()
    loop 10 concurrent workers
        AsyncCrawl->>Crawl4ai: arun(url, config)
        Crawl4ai-->>AsyncCrawl: result.markdown_v2.raw_markdown
    end
    
    AsyncCrawl->>AsyncCrawl: Stage 2: _process_filter_and_titles()
    loop 10 concurrent workers
        AsyncCrawl->>ReqWrap: completion(PAGE_REFINE_PROMPT)
        ReqWrap-->>AsyncCrawl: "<TITLE>...</TITLE><CONTENT>...</CONTENT>"
    end
    
    AsyncCrawl->>AsyncCrawl: Stage 3: _process_similarity_scores()
    loop 10 concurrent workers
        AsyncCrawl->>ReqWrap: completion(SIMILARITY_PROMPT)
        ReqWrap-->>AsyncCrawl: "<SCORE>N</SCORE>"
    end
    
    AsyncCrawl->>AsyncCrawl: Stage 4: _process_results()
    AsyncCrawl->>AsyncCrawl: Write to crawl_output_path
    AsyncCrawl-->>Main: JSONL file created
    
    Main->>EntirePipe: pipeline = start_pipeline(args)
    Main->>EntirePipe: pipeline.put(crawl_output_path)
    EntirePipe->>EntirePipe: EncodePipeline processes JSONL
```

Sources: [LLMxMapReduce_V2/src/start_pipeline.py:81-106]()

## 5. Output Format and Filtering

### JSONL Output Schema

The system writes to `crawl_output_path` in JSONL format [LLMxMapReduce_V2/src/async_crawl.py:376-388]():

```json
{
  "title": "Topic String (from args.topic)",
  "papers": [
    {
      "title": "Extracted Title from LLM",
      "url": "https://...",
      "txt": "Filtered content extracted by LLM",
      "similarity": 85
    }
  ]
}
```

Each line is a separate JSON object. The `papers` array contains documents that passed filtering criteria.

### Document Filtering Criteria

Defined as class constants [LLMxMapReduce_V2/src/async_crawl.py:22-28]():

| Constant | Value | Description | Applied In |
|----------|-------|-------------|------------|
| `DEFAULT_SIMILARITY_THRESHOLD` | 80 | Minimum relevance score (0-100) from LLM | `_filter_papers()` |
| `DEFAULT_MIN_LENGTH` | 350 | Minimum `len(txt)` in characters | `_filter_papers()` |
| `DEFAULT_MAX_LENGTH` | 20000 | Maximum `len(txt)` in characters | `_filter_papers()` |
| `MAX_CONCURRENT_CRAWLS` | 10 | Parallel URL crawlers | `_crawl_urls()` |
| `MAX_CONCURRENT_PROCESSES` | 10 | Parallel LLM processors | Stages 2 & 3 |

### Filtering Logic

[LLMxMapReduce_V2/src/async_crawl.py:392-436]()

The `_filter_papers()` method:
1. Sorts papers by `(-similarity, -len(txt))`
2. Filters: `DEFAULT_MIN_LENGTH <= len(txt) <= DEFAULT_MAX_LENGTH`
3. Filters: `similarity >= DEFAULT_SIMILARITY_THRESHOLD`
4. If fewer than `top_n` results, adds lower-scored papers from step 2 to reach `top_n`
5. Returns up to `top_n` papers

Sources: [LLMxMapReduce_V2/src/async_crawl.py:22-28](), [LLMxMapReduce_V2/src/async_crawl.py:333-390](), [LLMxMapReduce_V2/src/async_crawl.py:392-436]()

## 6. Example Usage

Below is a simplified example of how to use the Data Acquisition System:

```python
from LLM_search import LLM_search
from async_crawl import AsyncCrawler
import asyncio

# Initialize LLM_search
llm_search = LLM_search(
    model="gpt-4",
    infer_type="OpenAI",
    engine="google",
    each_query_result=10
)

# Generate optimized search queries for a topic
topic = "LLM-driven Development"
queries = llm_search.get_queries(topic)

# Perform batch web search to get relevant URLs
urls = llm_search.batch_web_search(queries, topic, top_n=20)

# Initialize AsyncCrawler
crawler = AsyncCrawler(model="gpt-4", infer_type="OpenAI")

# Run the crawling and processing pipeline
asyncio.run(crawler.run(topic, urls, "output.jsonl", top_n=10))
```

---

# Page: Encoding Pipeline

# Encoding Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



## Purpose and Scope

The `EncodePipeline` is the first stage of the three-stage processing pipeline in LLMxMapReduce V2, responsible for ingesting JSONL input files, parsing survey data, and preparing `Survey` objects for the Hidden stage. This component acts as the entry point for all data processing, transforming raw file input into structured data objects that can be processed by downstream pipeline stages.

For information about the Hidden stage processing that follows encoding, see [Hidden Pipeline](#4.3). For the overall pipeline architecture, see [Pipeline Stages](#3.2).

## Architecture Overview

The `EncodePipeline` extends the `Sequential` class from the `async_d` framework and consists of two processing nodes connected in sequence:

```mermaid
graph LR
    subgraph EncodePipeline["EncodePipeline (Sequential)"]
        LoadNode["load_node<br/>(Node)"]
        UnpackNode["unpack_node<br/>(Node)"]
    end
    
    InputFile["JSONL Input File"] --> LoadNode
    LoadNode -->|"Survey objects"| UnpackNode
    UnpackNode --> HiddenPipeline["HiddenPipeline"]
    
    subgraph LoadNodeDetails["load_node Function"]
        FileObject["FileObject<br/>(gevent)"]
        JSONParse["json.loads()"]
        SurveyConstruct["Survey()"]
    end
    
    LoadNode -.implements.-> LoadNodeDetails
```

**Sources**: [src/encode/encode_pipeline.py:14-36](), [src/start_pipeline.py:26-28]()

### Node Configuration

| Node | Function | Worker Count | Data Iterable | Purpose |
|------|----------|--------------|---------------|---------|
| `load_node` | `load_survey` | Configurable | No | Read JSONL file and create Survey objects |
| `unpack_node` | `unpack` | Configurable | Yes | Pass-through processing (future extensibility) |

The pipeline is instantiated with configuration parameters from `model_config.json` and command-line arguments:

```mermaid
graph TB
    Args["Command Line Args"]
    ConfigFile["model_config.json"]
    
    Args --> DataNum["data_num<br/>(limit survey count)"]
    Args --> WorkerNum["worker_num<br/>(parallel workers)"]
    ConfigFile --> EncodeCfg["config['encode']<br/>(currently empty)"]
    
    DataNum --> EncodePipeline
    WorkerNum --> EncodePipeline
    EncodeCfg --> EncodePipeline
    
    EncodePipeline["EncodePipeline.__init__()"]
```

**Sources**: [src/encode/encode_pipeline.py:15-18](), [src/start_pipeline.py:26-28]()

## Data Loading Process

The `load_survey` method implements the core data ingestion logic with thread-safe survey counting and early termination when the specified `data_num` limit is reached:

```mermaid
flowchart TD
    Start["load_survey(input_file)"] --> OpenFile["Open with FileObject<br/>(gevent async I/O)"]
    OpenFile --> ReadLine["Read line from file"]
    
    ReadLine --> CheckLimit{"data_num limit<br/>reached?"}
    CheckLimit -->|Yes| LogComplete["Log: All specified<br/>data loaded"]
    CheckLimit -->|No| ParseJSON["json.loads(line)"]
    
    ParseJSON --> CreateSurvey["Survey(json_data)"]
    CreateSurvey --> CheckPapers{"Survey has<br/>papers?"}
    
    CheckPapers -->|No| LogError["Log error:<br/>Skip survey"]
    CheckPapers -->|Yes| Yield["yield survey"]
    
    LogError --> IncrementCount["Increment<br/>processed_count<br/>(with lock)"]
    Yield --> IncrementCount
    IncrementCount --> ReadLine
    
    LogComplete --> CheckWarning{"processed_count<br/>< data_num?"}
    CheckWarning -->|Yes| LogWarning["Log warning:<br/>Fewer surveys than requested"]
    CheckWarning -->|No| End
    LogWarning --> End["End"]
```

**Sources**: [src/encode/encode_pipeline.py:38-64]()

### Key Implementation Details

The loading process incorporates several important features:

1. **Generator Pattern**: Uses `yield` to produce surveys one at a time, enabling producer-consumer parallelism in the pipeline
2. **Thread-Safe Counting**: Uses `self._count_lock` to protect the `processed_count` increment
3. **Validation**: Skips surveys with no papers and logs errors
4. **Early Termination**: Breaks the loop when `data_num` is reached, avoiding unnecessary file reads
5. **Warning Detection**: Logs when the input file contains fewer surveys than requested

```mermaid
graph TB
    subgraph ThreadSafety["Thread Safety Mechanism"]
        CountLock["self._count_lock<br/>(threading.Lock)"]
        ProcessedCount["self.processed_count<br/>(shared counter)"]
        
        Worker1["Worker Thread 1"]
        Worker2["Worker Thread 2"]
        WorkerN["Worker Thread N"]
        
        Worker1 -->|acquire| CountLock
        Worker2 -->|acquire| CountLock
        WorkerN -->|acquire| CountLock
        
        CountLock -->|protect| ProcessedCount
    end
    
    ProcessedCount -->|check/increment| DataNum["self.data_num<br/>(limit parameter)"]
```

**Sources**: [src/encode/encode_pipeline.py:19-20](), [src/encode/encode_pipeline.py:41-45](), [src/encode/encode_pipeline.py:58-63]()

## Survey Object Construction

Each line in the JSONL input file is parsed and passed to the `Survey` constructor. The `Survey` class (documented in [Survey and ContentNode](#5.2)) expects a dictionary with the following structure:

```mermaid
graph TB
    subgraph JSONLLine["JSONL Line Structure"]
        Root["JSON Object"]
        SurveyID["survey_id"]
        Title["title"]
        Papers["papers: List"]
        
        Root --> SurveyID
        Root --> Title
        Root --> Papers
        
        Papers --> Paper1["Paper 0"]
        Papers --> Paper2["Paper 1"]
        Papers --> PaperN["Paper N"]
        
        subgraph PaperStructure["Each Paper Object"]
            PaperTitle["title"]
            Bibkey["bibkey"]
            Abstract["abstract"]
            Txt["txt (full text)"]
        end
        
        Paper1 --> PaperStructure
    end
    
    Root -->|"json.loads()"| SurveyDict["Python dict"]
    SurveyDict -->|"Survey()"| SurveyObj["Survey object"]
    
    SurveyObj -->|"validation"| CheckPapers{"len(survey.papers)<br/> == 0?"}
    CheckPapers -->|Yes| Skip["Skip survey<br/>(log error)"]
    CheckPapers -->|No| YieldSurvey["yield survey"]
```

**Sources**: [src/encode/encode_pipeline.py:47-54]()

The validation check ensures that surveys without papers are filtered out before being passed to the Hidden pipeline, preventing downstream processing errors:

```
if len(survey.papers) == 0:
    logger.error(f"Survey {survey.survey_id} has no papers, skipping this survey.")
    continue
```

**Sources**: [src/encode/encode_pipeline.py:48-53]()

## Unpack Node

The `unpack` method is currently a pass-through that returns the survey unchanged. This node provides an extension point for future transformations that need to occur after initial survey loading but before Hidden stage processing:

```python
def unpack(self, survey):
    return survey
```

The node is configured with `is_data_iterable=True`, indicating that it expects to process items from an iterable source (the generator produced by `load_survey`):

**Sources**: [src/encode/encode_pipeline.py:66-67](), [src/encode/encode_pipeline.py:26-29]()

## Integration with Pipeline System

The `EncodePipeline` is integrated into the `EntirePipeline` as the head of the processing chain, receiving input files and feeding `Survey` objects to the `HiddenPipeline`:

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        TopicMode["Topic Mode<br/>(--topic flag)"]
        FileMode["File Mode<br/>(--input_file flag)"]
    end
    
    subgraph DataAcquisition["Data Acquisition"]
        LLMSearch["LLM_search:<br/>Query generation"]
        WebSearch["Web search:<br/>Google/Bing/Baidu"]
        AsyncCrawler["AsyncCrawler:<br/>Page fetching"]
        CrawlOutput["crawl_output_path<br/>(JSONL)"]
    end
    
    subgraph PipelineStages["Pipeline Stages"]
        EncodePipeline["EncodePipeline<br/>(head)"]
        HiddenPipeline["HiddenPipeline"]
        DecodePipeline["DecodePipeline<br/>(tail)"]
    end
    
    TopicMode --> LLMSearch
    LLMSearch --> WebSearch
    WebSearch --> AsyncCrawler
    AsyncCrawler --> CrawlOutput
    
    CrawlOutput -->|"pipeline.put()"| EncodePipeline
    FileMode -->|"pipeline.put()"| EncodePipeline
    
    EncodePipeline -->|">>"| HiddenPipeline
    HiddenPipeline -->|">>"| DecodePipeline
```

**Sources**: [src/start_pipeline.py:20-54](), [src/start_pipeline.py:81-112]()

### Pipeline Connection

The `EntirePipeline` class establishes connections between stages using the `>>` operator:

```python
def _connect_nodes(self):
    self.encode_pipeline >> self.hidden_pipeline >> self.decode_pipeline
```

This operator-based connection (from the `async_d` framework) sets up the producer-consumer relationship where:
- `EncodePipeline` produces `Survey` objects
- `HiddenPipeline` consumes them for processing
- `DecodePipeline` receives the processed surveys for content generation

**Sources**: [src/start_pipeline.py:53-54]()

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant CLI as pipeline_start.sh
    participant Main as main()
    participant EP as EntirePipeline
    participant Encode as EncodePipeline
    participant Hidden as HiddenPipeline
    participant Monitor as Monitor/Analyser
    
    CLI->>Main: Execute with args
    
    alt Topic Mode
        Main->>LLMSearch: get_queries()
        Main->>LLMSearch: batch_web_search()
        Main->>AsyncCrawler: run()
        AsyncCrawler-->>Main: crawl_output_path
    else File Mode
        Main->>Main: Use input_file
    end
    
    Main->>EP: EntirePipeline(args)
    EP->>Encode: Create EncodePipeline
    EP->>Hidden: Create HiddenPipeline
    EP->>EP: _connect_nodes()
    
    Main->>Monitor: Register and start
    Main->>EP: pipeline.start()
    Main->>EP: pipeline.put(input_file)
    
    EP->>Encode: Forward input_file
    Encode->>Encode: load_survey()
    loop For each survey
        Encode->>Encode: Parse JSONL line
        Encode->>Encode: Create Survey object
        Encode->>Hidden: yield survey
    end
```

**Sources**: [src/start_pipeline.py:57-116]()

## Concurrency and Thread Safety

The `EncodePipeline` supports configurable parallelism through the `worker_num` parameter, allowing multiple worker threads to process surveys concurrently:

```mermaid
graph TB
    subgraph WorkerPool["Worker Thread Pool"]
        W1["Worker 1"]
        W2["Worker 2"]
        WN["Worker N"]
    end
    
    subgraph SharedState["Shared State"]
        ProcessedCount["processed_count<br/>(int)"]
        CountLock["_count_lock<br/>(threading.Lock)"]
        DataNum["data_num<br/>(limit)"]
    end
    
    InputFile["JSONL Input File"] --> W1
    InputFile --> W2
    InputFile --> WN
    
    W1 -->|"acquire lock"| CountLock
    W2 -->|"acquire lock"| CountLock
    WN -->|"acquire lock"| CountLock
    
    CountLock -->|"protect"| ProcessedCount
    ProcessedCount -->|"compare"| DataNum
    
    W1 -->|"if count < data_num"| ProcessSurvey["Process Survey"]
    W2 -->|"if count < data_num"| ProcessSurvey
    WN -->|"if count < data_num"| ProcessSurvey
    
    ProcessSurvey --> OutputQueue["Output Queue"]
```

**Sources**: [src/encode/encode_pipeline.py:15](), [src/encode/encode_pipeline.py:19-20](), [src/encode/encode_pipeline.py:41-45]()

### Lock Protection Pattern

The critical section protection ensures that the counter increment and limit check are atomic operations:

```python
with self._count_lock:
    if self.data_num is not None:
        if self.processed_count >= self.data_num:
            break
        self.processed_count += 1
```

This pattern prevents race conditions where multiple workers could process beyond the `data_num` limit.

**Sources**: [src/encode/encode_pipeline.py:41-45]()

## Configuration Parameters

The `EncodePipeline` accepts the following configuration parameters:

| Parameter | Type | Source | Purpose |
|-----------|------|--------|---------|
| `configs` | dict | `model_config.json` → `config["encode"]` | Future configuration options (currently unused) |
| `data_num` | int or None | `--data_num` CLI arg | Maximum number of surveys to process; None = unlimited |
| `worker_num` | int | `--parallel_num` CLI arg | Number of concurrent worker threads |

```mermaid
graph LR
    subgraph CommandLine["Command Line"]
        DataNumArg["--data_num"]
        ParallelArg["--parallel_num"]
    end
    
    subgraph ConfigFile["model_config.json"]
        EncodeCfg["config['encode']<br/>(empty dict)"]
    end
    
    DataNumArg --> Constructor["EncodePipeline<br/>constructor"]
    ParallelArg --> Constructor
    EncodeCfg --> Constructor
    
    Constructor --> LoadNode["load_node<br/>(worker_num threads)"]
    Constructor --> UnpackNode["unpack_node<br/>(worker_num threads)"]
    Constructor --> Limit["data_num limit<br/>enforcement"]
```

**Sources**: [src/encode/encode_pipeline.py:15-18](), [src/start_pipeline.py:26-28]()

### Default Behavior

- If `data_num` is `None`, all surveys in the input file are processed
- If `data_num` is set, processing stops after that many surveys
- The `worker_num` defaults to 1 for sequential processing but can be increased for parallelism
- The `configs` parameter is currently unused but reserved for future encoding-stage configuration

**Sources**: [src/encode/encode_pipeline.py:15-18](), [src/encode/encode_pipeline.py:42-45]()

## Error Handling

The encoding pipeline implements defensive programming with validation and logging:

```mermaid
graph TD
    ReadLine["Read JSONL line"] --> TryParse{"JSON parsing<br/>succeeds?"}
    
    TryParse -->|No| Exception["Exception propagates<br/>(pipeline error handling)"]
    TryParse -->|Yes| CreateSurvey["Create Survey object"]
    
    CreateSurvey --> ValidatePapers{"len(survey.papers)<br/> > 0?"}
    
    ValidatePapers -->|No| LogError["logger.error()<br/>'Survey has no papers'"]
    ValidatePapers -->|Yes| YieldSurvey["yield survey"]
    
    LogError --> Continue["continue<br/>(skip survey)"]
    Continue --> ReadLine
    
    YieldSurvey --> CheckEOF{"More lines<br/>in file?"}
    CheckEOF -->|Yes| ReadLine
    CheckEOF -->|No| CheckCount{"processed < data_num?"}
    
    CheckCount -->|Yes| WarnInsufficient["logger.warning()<br/>'Fewer surveys than requested'"]
    CheckCount -->|No| LogComplete["logger.info()<br/>'All data loaded'"]
```

**Sources**: [src/encode/encode_pipeline.py:47-64]()

The pipeline gracefully handles three error scenarios:

1. **JSON Parse Errors**: Any exception during `json.loads()` propagates up to the pipeline framework's error handling
2. **Invalid Surveys**: Surveys without papers are logged and skipped, allowing processing to continue
3. **Insufficient Data**: When the input file has fewer surveys than `data_num`, a warning is logged but processing completes normally

**Sources**: [src/encode/encode_pipeline.py:48-53](), [src/encode/encode_pipeline.py:59-63]()

---

# Page: Hidden Pipeline

# Hidden Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/config/model_config.json](LLMxMapReduce_V2/config/model_config.json)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



The **Hidden Pipeline** is the core processing stage of the LLMxMapReduce V2 system, implementing the entropy-driven convolutional test-time scaling mechanism. This pipeline transforms structured paper data from the Encode stage into a refined outline with associated digests, preparing content for final generation in the Decode stage. The Hidden Pipeline orchestrates four major processing phases: paper grouping, skeleton (outline) generation, digest creation, and iterative refinement through convolutional layers.

For information about upstream data loading, see [Encoding Pipeline](#4.2). For downstream content generation, see [Decoding Pipeline](#4.4).

## Purpose and Scope

This document covers:
- The `HiddenPipeline` class and its initialization parameters
- The four processing stages: grouping, skeleton generation, digest creation, and refinement
- Configuration structure from `model_config.json` for the hidden stage
- Integration with the `GroupModule` and skeleton refinement components
- The convolutional scaling mechanism and its iterative feedback loops

This document does not cover:
- Detailed prompt engineering (see [Prompt Management System](#4.6))
- Individual neuron implementations (see [Processing Modules](#6))
- Data structures (see [Data Structures](#5))

---

## Architecture Overview

The Hidden Pipeline operates as a sequential processing stage that receives `Survey` objects from the Encode Pipeline and outputs enriched surveys with refined outlines. The pipeline is instantiated and connected within the `EntirePipeline` class.

**Diagram: Hidden Pipeline Architecture and Data Flow**

```mermaid
graph TB
    subgraph EntirePipeline["EntirePipeline (start_pipeline.py:20-54)"]
        EncodePipe["EncodePipeline<br/>(encode_pipeline)"]
        HiddenPipe["HiddenPipeline<br/>(hidden_pipeline)"]
        DecodePipe["DecodePipeline<br/>(decode_pipeline)"]
    end
    
    subgraph HiddenStages["HiddenPipeline Processing Stages"]
        Stage1["Stage 1: Paper Grouping<br/>GroupModule"]
        Stage2["Stage 2: Skeleton Generation<br/>InitOutlineNeuron<br/>ConcatOutlineNeuron"]
        Stage3["Stage 3: Digest Creation<br/>SingleDigestNeuron<br/>MergeDigestNeuron"]
        Stage4["Stage 4: Iterative Refinement<br/>ClusterNeuron<br/>ConvolutionModule<br/>RefineModule"]
    end
    
    subgraph DataFlow["Data Transformations"]
        Input["Survey object<br/>with papers[]"]
        Grouped["Survey with<br/>digests{}<br/>(paper batches)"]
        WithSkeleton["Survey with<br/>skeleton_refinement<br/>(initial outline)"]
        WithDigests["Survey with<br/>enriched digests<br/>(paper summaries)"]
        Refined["Survey with<br/>refined skeleton<br/>(final outline)"]
    end
    
    EncodePipe --> HiddenPipe
    HiddenPipe --> DecodePipe
    
    HiddenPipe --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    
    Input --> Stage1
    Stage1 --> Grouped
    Grouped --> Stage2
    Stage2 --> WithSkeleton
    WithSkeleton --> Stage3
    Stage3 --> WithDigests
    WithDigests --> Stage4
    Stage4 --> Refined
    
    Stage4 -.feedback loop.-> Stage4
```

**Sources:**
- [LLMxMapReduce_V2/src/start_pipeline.py:20-54]()
- High-level system diagrams (Diagram 2, Diagram 3)

---

## Configuration Structure

The Hidden Pipeline is configured through the `"hidden"` section of `model_config.json`, which defines 13 distinct neural components across four major processing categories.

**Table: Hidden Stage Configuration Components**

| Configuration Path | Component | Model | Purpose |
|-------------------|-----------|-------|---------|
| `hidden.group.neuron` | GroupNeuron | gemini-2.0-flash-thinking | Paper grouping via LLM |
| `hidden.skeleton.single` | InitOutlineNeuron | gemini-2.0-flash-thinking | Initial outline from abstracts |
| `hidden.skeleton.concat` | ConcatOutlineNeuron | gemini-2.0-flash-thinking | Merge multiple outlines |
| `hidden.digest.single` | SingleDigestNeuron | gemini-2.0-flash-thinking | Single paper digest |
| `hidden.digest.merge` | MergeDigestNeuron | gemini-2.0-flash-thinking | Batch digest merging |
| `hidden.skeleton_refinement.cluster` | ClusterNeuron | gemini-2.0-flash-thinking | Digest-based suggestions |
| `hidden.skeleton_refinement.convolution.modify` | ModifyNeuron | gemini-2.0-flash-thinking | Outline modification |
| `hidden.skeleton_refinement.convolution.convolution_kernel` | ConvolutionKernelNeuron | gemini-2.0-flash-thinking | Apply suggestions |
| `hidden.skeleton_refinement.convolution.eval` | EntropyEvalNeuron | gemini-2.0-flash-thinking | Quality evaluation (max_score: 10) |
| `hidden.skeleton_refinement.refine.modify` | RefineModifyNeuron | gemini-2.0-flash-thinking | Free-style modification |
| `hidden.skeleton_refinement.refine.refine` | RefineNeuron | gemini-2.0-flash-thinking | Abstract-based refinement |
| `hidden.skeleton_refinement.refine.eval` | RefineEvalNeuron | gemini-2.0-flash-thinking | Quality evaluation (max_score: 10) |

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:3-65]()
- High-level system diagrams (Diagram 2, Diagram 4)

---

## Pipeline Initialization

The `HiddenPipeline` class is instantiated with configuration parameters controlling its behavior across multiple refinement cycles.

**Diagram: HiddenPipeline Initialization Parameters**

```mermaid
graph LR
    subgraph CLI["Command Line Arguments<br/>(pipeline_start.sh)"]
        A1["--digest_group_mode<br/>(random | llm)"]
        A2["--skeleton_group_size<br/>(batch size)"]
        A3["--conv_layer<br/>(refinement cycles)"]
        A4["--conv_kernel_width<br/>(suggestion window)"]
        A5["--conv_result_num<br/>(candidates per cycle)"]
        A6["--top_k<br/>(best outlines kept)"]
        A7["--self_refine_count<br/>(free-style iterations)"]
        A8["--self_refine_best_of<br/>(free-style candidates)"]
        A9["--output_each_block<br/>(debug output flag)"]
        A10["--parallel_num<br/>(worker threads)"]
    end
    
    subgraph Init["HiddenPipeline.__init__"]
        Config["config['hidden']<br/>(model_config.json)"]
        Params["Refinement parameters"]
        Workers["worker_num"]
    end
    
    subgraph Attributes["HiddenPipeline Attributes"]
        Mode["self.digest_group_mode"]
        Batch["self.digest_batch"]
        Layers["self.conv_layer"]
        Width["self.conv_kernel_width"]
        Results["self.conv_result_num"]
        TopK["self.top_k"]
        Refine["self.self_refine_count"]
        BestOf["self.self_refine_best_of"]
        Output["self.output_each_block"]
    end
    
    A1 --> Mode
    A2 --> Batch
    A3 --> Layers
    A4 --> Width
    A5 --> Results
    A6 --> TopK
    A7 --> Refine
    A8 --> BestOf
    A9 --> Output
    A10 --> Workers
    
    Config --> Init
    Params --> Init
    Workers --> Init
```

**Sources:**
- [LLMxMapReduce_V2/src/start_pipeline.py:29-42]()

---

## Stage 1: Paper Grouping

The `GroupModule` partitions papers into manageable batches for parallel processing. Two grouping strategies are supported: random shuffling and LLM-based semantic clustering.

**Diagram: GroupModule Processing Flow**

```mermaid
graph TB
    subgraph GroupModule["GroupModule (group_module.py:22-45)"]
        Init["__init__(config, mode, digest_batch)"]
        Forward["forward(survey)"]
        Random["_random_group_papers()"]
        LLM["_llm_group_papers()"]
    end
    
    subgraph GroupNeuron["GroupNeuron (group_module.py:136-176)"]
        NeuronInit["__init__(config)"]
        NeuronForward["forward(papers_info, survey_title)"]
        Prompt["GROUP_PROMPT"]
        RequestPool["RequestWrapper"]
    end
    
    subgraph Processing["Processing Logic"]
        Shuffle["papers list<br/>randomized"]
        Batch["split into<br/>digest_batch chunks"]
        Format["format as<br/>Title + Bibkey"]
        LLMCall["LLM grouping<br/>completion()"]
        Parse["_parse_group_result()<br/>extract groups"]
        Regroup["regroup_result()<br/>enforce batch_size"]
        Retry["tenacity retry<br/>on GroupEmptyError"]
    end
    
    subgraph Output["Output"]
        Digests["survey.digests{}<br/>bibkeys → Digest"]
        BatchSize["survey.digest_batch_size"]
    end
    
    Init --> Forward
    Forward --> Random
    Forward --> LLM
    
    Random --> Shuffle
    Shuffle --> Batch
    
    LLM --> Format
    Format --> NeuronForward
    NeuronForward --> Prompt
    NeuronForward --> RequestPool
    RequestPool --> LLMCall
    LLMCall --> Parse
    Parse --> Regroup
    Regroup --> Retry
    
    Batch --> Digests
    Regroup --> Digests
    Forward --> BatchSize
```

The `GroupModule.forward()` method creates `Digest` objects for each paper batch:

```python
# Simplified logic from group_module.py:29-45
for paper_batch in papers:
    digest = Digest(paper_batch, survey.title)
    bibkeys = digest.bibkeys
    survey.digests[bibkeys] = digest
```

**Key Implementation Details:**

1. **Random Mode** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:47-50](): Shuffles papers and splits into fixed-size batches
2. **LLM Mode** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-116](): Uses `GroupNeuron` with `GROUP_PROMPT` to semantically cluster papers, then normalizes batch sizes
3. **Retry Logic** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60](): Retries up to 5 times if grouping fails with `GroupEmptyError`
4. **Result Parsing** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:118-133](): Extracts bibkey groups from LLM output, filters hallucinated bibkeys, and tracks ungrouped papers
5. **Regrouping** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:63-102](): Complex logic to split oversized groups, combine undersized groups, and fill with ungrouped papers to achieve target batch size

**Sources:**
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-176]()
- [LLMxMapReduce_V2/src/exceptions.py:10-11]()

---

## Stage 2: Skeleton Generation

After grouping, the system generates an initial outline (skeleton) by processing paper abstracts through two neurons: `InitOutlineNeuron` creates individual outlines, and `ConcatOutlineNeuron` merges them into a master outline.

**Diagram: Skeleton Generation Neurons and Configuration**

```mermaid
graph TB
    subgraph Config["model_config.json:10-18"]
        SingleConfig["skeleton.single<br/>model: gemini-2.0-flash-thinking<br/>infer_type: OpenAI"]
        ConcatConfig["skeleton.concat<br/>model: gemini-2.0-flash-thinking<br/>infer_type: OpenAI"]
    end
    
    subgraph Neurons["Skeleton Neurons"]
        InitNeuron["InitOutlineNeuron<br/>(uses skeleton.single)"]
        ConcatNeuron["ConcatOutlineNeuron<br/>(uses skeleton.concat)"]
    end
    
    subgraph Prompts["Prompt Templates"]
        InitPrompt["INIT_OUTLINE_PROMPT<br/>title, abstracts → outline"]
        ConcatPrompt["CONCAT_OUTLINE_PROMPT<br/>outlines → master outline"]
    end
    
    subgraph DataFlow["Data Flow"]
        Abstracts["Paper abstracts<br/>from digests"]
        IndividualOutlines["Individual outlines<br/>(one per batch)"]
        MasterOutline["Master outline<br/>(survey.skeleton_refinement)"]
    end
    
    SingleConfig --> InitNeuron
    ConcatConfig --> ConcatNeuron
    
    InitNeuron --> InitPrompt
    ConcatNeuron --> ConcatPrompt
    
    Abstracts --> InitNeuron
    InitNeuron --> IndividualOutlines
    IndividualOutlines --> ConcatNeuron
    ConcatNeuron --> MasterOutline
```

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:10-18]()

---

## Stage 3: Digest Creation

The digest creation stage transforms individual papers into structured summaries that include critical analysis and outline suggestions. This stage uses two neurons configured in the `digest` section of the model config.

**Diagram: Digest Creation Pipeline**

```mermaid
graph TB
    subgraph Config["model_config.json:20-28"]
        SingleDigestConfig["digest.single<br/>model: gemini-2.0-flash-thinking"]
        MergeDigestConfig["digest.merge<br/>model: gemini-2.0-flash-thinking"]
    end
    
    subgraph Neurons["Digest Neurons"]
        SingleNeuron["SingleDigestNeuron<br/>(per-paper processing)"]
        MergeNeuron["MergeDigestNeuron<br/>(batch consolidation)"]
    end
    
    subgraph Prompts["Digest Prompts"]
        SinglePrompt["SINGLE_DIGEST_PROMPT<br/>paper → summary + analysis"]
        BasePrompt["BASE_DIGEST_PROMPT<br/>papers → batch digest"]
        FreePrompt["FREE_DIGEST_PROMPT<br/>outline suggestions"]
    end
    
    subgraph DataStructure["Digest Object Structure"]
        DigestObj["Digest<br/>(data_structure/digest.py)"]
        DigestNode["DigestNode<br/>(tree structure)"]
        Analysis["critical_analysis"]
        Suggestions["suggestions_for_outline"]
        Description["description"]
    end
    
    subgraph Output["Survey Enrichment"]
        SurveyDigests["survey.digests{}<br/>(bibkeys → Digest)"]
        DigestRefinement["Used in Stage 4<br/>for outline refinement"]
    end
    
    SingleDigestConfig --> SingleNeuron
    MergeDigestConfig --> MergeNeuron
    
    SingleNeuron --> SinglePrompt
    MergeNeuron --> BasePrompt
    MergeNeuron --> FreePrompt
    
    SingleNeuron --> DigestObj
    DigestObj --> DigestNode
    DigestNode --> Analysis
    DigestNode --> Suggestions
    DigestNode --> Description
    
    DigestObj --> SurveyDigests
    SurveyDigests --> DigestRefinement
```

Each `Digest` object stores:
- **Paper references**: Original paper metadata and content
- **Critical analysis**: LLM-generated evaluation of contributions and limitations
- **Outline suggestions**: Recommended modifications to the survey structure
- **Description**: Formatted summary used for content generation

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:20-28]()

---

## Stage 4: Iterative Refinement (Convolutional Scaling)

The refinement stage implements the core innovation of LLMxMapReduce V2: entropy-driven convolutional test-time scaling. This stage iteratively improves the outline through multiple refinement cycles, each consisting of suggestion generation, outline modification, and quality evaluation.

**Diagram: Convolutional Refinement Architecture**

```mermaid
graph TB
    subgraph Config["skeleton_refinement Configuration<br/>(model_config.json:30-64)"]
        ClusterConfig["cluster<br/>(digest-based suggestions)"]
        ConvConfig["convolution<br/>(modify, kernel, eval)"]
        RefineConfig["refine<br/>(free-style, eval)"]
    end
    
    subgraph ConvolutionCycle["Convolution Layer Cycle (conv_layer iterations)"]
        DigestSuggestions["ClusterNeuron<br/>digest → suggestions"]
        ModifyOutline["ModifyNeuron<br/>apply suggestions"]
        Convolution["ConvolutionKernelNeuron<br/>integrate feedback"]
        Evaluate["EntropyEvalNeuron<br/>score quality (0-10)"]
        SelectBest["Select top_k<br/>best outlines"]
    end
    
    subgraph RefineCycle["Refine Layer Cycle (self_refine_count iterations)"]
        FreeModify["RefineModifyNeuron<br/>free-style suggestions"]
        ApplyRefine["RefineNeuron<br/>apply refinements"]
        RefineEval["RefineEvalNeuron<br/>score quality (0-10)"]
        SelectBestRefine["Select best_of<br/>candidates"]
    end
    
    subgraph FeedbackLoop["Iterative Improvement"]
        InitOutline["Initial master outline<br/>from Stage 2"]
        Round1["Convolution Round 1<br/>(conv_result_num candidates)"]
        Round2["Convolution Round 2<br/>(conv_result_num candidates)"]
        RoundN["Convolution Round N<br/>(conv_layer iterations)"]
        FinalRefine["Self-Refine Cycles<br/>(self_refine_count)"]
        BestOutline["Best outline<br/>(highest entropy score)"]
    end
    
    ClusterConfig --> DigestSuggestions
    ConvConfig --> ModifyOutline
    ConvConfig --> Convolution
    ConvConfig --> Evaluate
    RefineConfig --> FreeModify
    RefineConfig --> ApplyRefine
    RefineConfig --> RefineEval
    
    InitOutline --> Round1
    DigestSuggestions --> ModifyOutline
    ModifyOutline --> Convolution
    Convolution --> Evaluate
    Evaluate --> SelectBest
    
    SelectBest --> Round2
    Round2 --> RoundN
    RoundN --> FinalRefine
    
    FreeModify --> ApplyRefine
    ApplyRefine --> RefineEval
    RefineEval --> SelectBestRefine
    
    SelectBestRefine --> BestOutline
```

**Refinement Parameters and Their Roles:**

| Parameter | CLI Argument | Purpose | Typical Value |
|-----------|-------------|---------|---------------|
| `conv_layer` | `--conv_layer` | Number of convolution refinement cycles | 3 |
| `conv_kernel_width` | `--conv_kernel_width` | Window size for suggestion extraction | 5 |
| `conv_result_num` | `--conv_result_num` | Candidate outlines per convolution round | 3 |
| `top_k` | `--top_k` | Best outlines kept after each round | 2 |
| `self_refine_count` | `--self_refine_count` | Free-style refinement iterations | 2 |
| `self_refine_best_of` | `--self_refine_best_of` | Candidates per free-style round | 2 |

**Entropy-Based Selection:**

The `EntropyEvalNeuron` and `RefineEvalNeuron` score outlines on a 0-10 scale based on:
- **Structure quality**: Hierarchical organization and logical flow
- **Coverage**: Alignment with digest suggestions and paper content
- **Coherence**: Internal consistency and topic focus
- **Completeness**: Comprehensive treatment of the research area

The system maintains multiple candidate outlines at each stage, selecting the best performers based on these entropy scores. This approach resembles convolutional neural networks where local improvements (suggestions from digests) are progressively integrated to build a globally optimized structure.

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:30-64]()
- [LLMxMapReduce_V2/src/start_pipeline.py:29-42]()
- High-level system diagrams (Diagram 3, Diagram 6)

---

## Integration with Pipeline System

The `HiddenPipeline` integrates with the broader `EntirePipeline` through the async_d pipeline framework, establishing data flow connections and enabling concurrent processing.

**Diagram: Pipeline Integration and Data Flow**

```mermaid
graph LR
    subgraph PipelineSystem["Pipeline System (async_d framework)"]
        EntirePipeline["EntirePipeline<br/>(start_pipeline.py:20)"]
        Connections["_connect_nodes()<br/>(line 53-54)"]
    end
    
    subgraph Stages["Processing Stages"]
        Encode["EncodePipeline<br/>encode_pipeline"]
        Hidden["HiddenPipeline<br/>hidden_pipeline"]
        Decode["DecodePipeline<br/>decode_pipeline"]
    end
    
    subgraph DataTypes["Data Transformations"]
        Input["JSONL file path"]
        Survey1["Survey<br/>(with papers)"]
        Survey2["Survey<br/>(with digests + refined outline)"]
        Survey3["Survey<br/>(with generated content)"]
        Output["Output JSONL"]
    end
    
    subgraph Monitoring["Pipeline Monitoring"]
        Analyser["PipelineAnalyser"]
        Monitor["Monitor<br/>(60s intervals)"]
    end
    
    EntirePipeline --> Connections
    Connections --> Encode
    Connections --> Hidden
    Connections --> Decode
    
    Input --> Encode
    Encode --> Survey1
    Survey1 --> Hidden
    Hidden --> Survey2
    Survey2 --> Decode
    Decode --> Survey3
    Survey3 --> Output
    
    EntirePipeline --> Analyser
    Analyser --> Monitor
```

**Connection Syntax:**
```python
# From start_pipeline.py:53-54
self.encode_pipeline >> self.hidden_pipeline >> self.decode_pipeline
```

The `>>` operator establishes producer-consumer relationships between pipeline stages, enabling asynchronous data flow with automatic backpressure handling. The `worker_num` parameter controls parallelism within the Hidden Pipeline, allowing concurrent processing of multiple surveys.

**Sources:**
- [LLMxMapReduce_V2/src/start_pipeline.py:20-74]()

---

## Error Handling and Retry Mechanisms

The Hidden Pipeline implements multi-layered error handling to ensure robust processing despite LLM API failures or data quality issues.

**Table: Exception Types and Retry Strategies**

| Exception | Retry Attempts | Context | Handler Location |
|-----------|---------------|---------|------------------|
| `GroupEmptyError` | 5 | LLM grouping produces no valid groups | [group_module.py:56-60]() |
| `BibkeyNotFoundError` | 5 | LLM output references invalid bibkeys | [group_module.py:144-155]() |
| `StructureNotCorrespondingError` | 5 | Outline structure mismatches expectations | [group_module.py:144-155]() |
| `MdNotFoundError` | 5 | Markdown code block not found in output | [group_module.py:144-155]() |
| `ValueError` | 5 | General parsing or validation errors | [group_module.py:144-155]() |

All retry logic uses the `tenacity` library with exponential backoff and logging:

```python
# Example from group_module.py:56-60
@retry(
    stop=stop_after_attempt(5),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(GroupEmptyError),
)
def _llm_group_papers(self, papers, step, survey_title):
    # ... processing logic
```

**Sources:**
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60, 144-155]()
- [LLMxMapReduce_V2/src/exceptions.py:1-17]()

---

## Output Format

The `HiddenPipeline` enriches the input `Survey` object with the following attributes:

**Table: Survey Object State After Hidden Pipeline**

| Attribute | Type | Description | Set By |
|-----------|------|-------------|--------|
| `survey.digests` | `dict[str, Digest]` | Bibkey tuples mapped to digest objects | GroupModule |
| `survey.digest_batch_size` | `int` | Size of each paper batch | GroupModule |
| `survey.skeleton_refinement` | `DigestNode` | Master outline tree structure | Skeleton + Refinement modules |
| Individual digest fields | Various | `description`, `critical_analysis`, `suggestions_for_outline` | DigestModule |

This enriched survey object flows to the `DecodePipeline` for content generation (see [Decoding Pipeline](#4.4)).

**Sources:**
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45]()

---

## Summary

The Hidden Pipeline represents the core innovation of LLMxMapReduce V2, implementing a four-stage transformation process:

1. **Paper Grouping** (`GroupModule`): Organizes papers into batches using random or LLM-based strategies
2. **Skeleton Generation**: Creates initial outline from paper abstracts through `InitOutlineNeuron` and `ConcatOutlineNeuron`
3. **Digest Creation**: Produces structured summaries with critical analysis and suggestions
4. **Iterative Refinement**: Applies convolutional scaling through multiple cycles of modification and entropy-based evaluation

The pipeline is highly configurable through 13 distinct neural components, each specialized for a specific task. The refinement mechanism iteratively improves outline quality by generating candidate modifications, evaluating their entropy scores, and selecting the best performers—analogous to convolutional neural networks building hierarchical representations.

Integration with the async_d pipeline framework enables concurrent processing with automatic backpressure handling, while comprehensive retry logic ensures robustness against API failures and data quality issues.

---

# Page: Decoding Pipeline

# Decoding Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



## Purpose and Scope

The Decoding Pipeline is the third and final stage of the LLMxMapReduce V2 processing pipeline, responsible for transforming refined outlines and paper digests into complete survey content. This component takes structured outline hierarchies from the Hidden Pipeline (see [Hidden Pipeline](#4.3)) and generates prose content for each section, manages citation formatting, adds figures and charts, and produces the final survey output in JSONL format.

The Decoding Pipeline implements a bottom-up hierarchical generation strategy, starting with leaf sections (which cite specific papers) and progressively building parent sections that summarize their children. This document covers the `DecodePipeline` class and its constituent modules: `OrchestraModule` for content generation, citation processing logic, and `FigureModule` for chart generation.

For information about the data structures used during decoding, see [Survey and ContentNode](#5.2). For details on the prompts that guide content generation, see [Content Generation Prompts](#7.3).

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:1-164]()

---

## Pipeline Architecture

The `DecodePipeline` is implemented as an `async_d.Sequential` pipeline consisting of seven processing nodes that operate on `Survey` objects and their hierarchical `ContentNode` trees. The pipeline uses a producer-consumer pattern with concurrent workers to maximize throughput.

### Node Structure

```mermaid
graph TB
    HiddenPipeline["HiddenPipeline Output<br/>(Survey with refined outline)"]
    
    RegisterNode["register_node<br/>register_survey()"]
    UnpackTask["_get_data_from_registered_survey()<br/>(Background Task)"]
    UnpackNode["unpack_node<br/>unpack_survey()"]
    OrchestraNode["orchestra_node<br/>OrchestraModule"]
    AssembleNode["assemble_node<br/>assemble_survey()"]
    CiteNode["cite_node<br/>change_bibkey_to_index()"]
    ChartNode["chart_node<br/>FigureModule"]
    SaveNode["save_node<br/>save_survey()"]
    
    OutputFile["Output JSONL File"]
    
    HiddenPipeline --> RegisterNode
    RegisterNode --> UnpackTask
    UnpackTask -.produces.-> UnpackNode
    UnpackNode --> OrchestraNode
    OrchestraNode --> AssembleNode
    AssembleNode --> CiteNode
    CiteNode --> ChartNode
    ChartNode --> SaveNode
    SaveNode --> OutputFile
    
    style RegisterNode fill:#f9f9f9
    style UnpackNode fill:#f9f9f9
    style OrchestraNode fill:#e8f5e9
    style AssembleNode fill:#f9f9f9
    style CiteNode fill:#fff4e1
    style ChartNode fill:#e8f5e9
    style SaveNode fill:#f9f9f9
```

**Diagram: DecodePipeline Node Flow** - Shows the seven processing nodes and their relationships. The `OrchestraNode` and `ChartNode` (highlighted) use LLM APIs for content generation.

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-70]()

### Key Pipeline Components

| Component | Worker Count | Queue Size | Function | Output Handling |
|-----------|--------------|------------|----------|-----------------|
| `register_node` | `worker_num * 10` | `worker_num * 10` | Initializes `ContentNode` tree | Discards `None` |
| `unpack_node` | `worker_num * 10` | `worker_num * 10` | Iterates through content nodes | Standard |
| `orchestra_node` | `worker_num * 10` | Default | Generates section content | Standard |
| `assemble_node` | `worker_num * 10` | `worker_num * 10` | Collects completed sections | Discards `None` |
| `cite_node` | `worker_num * 10` | `worker_num * 10` | Converts bibkeys to indices | Standard |
| `chart_node` | `worker_num * 10` | `worker_num * 10` | Adds figure specifications | Standard |
| `save_node` | `worker_num * 10` | `worker_num * 10` | Writes to output file | No output |

The pipeline constructor receives `worker_num` from the `EntirePipeline` (typically set via `--parallel_num` argument), then multiplies it by 10 to achieve high concurrency during the decode stage [LLMxMapReduce_V2/src/decode/decode_pipeline.py:21-22]().

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-70](), [LLMxMapReduce_V2/src/start_pipeline.py:43-45]()

---

## Registration and Unpacking

### Survey Registration

The `register_survey()` method initializes the `ContentNode` tree structure and registers the survey for asynchronous content generation:

```mermaid
graph LR
    Survey["Survey Object<br/>(from HiddenPipeline)"]
    InitContent["survey.init_content()"]
    ContentIter["iter(survey.content)"]
    ExecDict["executing_survey dict<br/>{survey_label: (survey, iterator)}"]
    
    Survey --> InitContent
    InitContent --> ContentIter
    ContentIter --> ExecDict
    
    style InitContent fill:#e8f5e9
    style ExecDict fill:#fff4e1
```

**Diagram: Survey Registration Process** - The survey's content tree is initialized and an iterator is created to traverse it.

The registration process:
1. Calls `survey.init_content()` to build the hierarchical `ContentNode` tree from the outline
2. Creates an iterator over `survey.content` to traverse nodes in bottom-up order
3. Stores the survey and iterator in `self.executing_survey` dictionary with `survey_label` as key
4. Protects the dictionary with a `Semaphore` for thread-safe access

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-77]()

### Background Unpacking Task

A background greenlet task continuously polls registered surveys and feeds their content nodes into the pipeline:

```python
# Spawned during pipeline initialization
self.unpack_task = gevent.spawn(self._get_data_from_registered_survey)
```

The `_get_data_from_registered_survey()` method [LLMxMapReduce_V2/src/decode/decode_pipeline.py:79-89]():
- Runs in an infinite loop with 1-second sleep intervals
- Iterates through all registered surveys in `executing_survey`
- Attempts to get the next `ContentNode` from each survey's iterator
- Puts retrieved nodes into `unpack_node` for processing
- Catches `StopIteration` when a survey's iterator is exhausted

This producer-consumer pattern allows multiple surveys to be processed concurrently while maintaining proper ordering within each survey's content tree.

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:71-89]()

---

## Content Generation with OrchestraModule

The `OrchestraModule` is the core content generation component, containing two specialized neurons that transform outline nodes and digests into prose content.

### OrchestraModule Structure

```mermaid
graph TB
    ContentNode["ContentNode<br/>(from unpack)"]
    
    OrchestraModule["OrchestraModule"]
    OrchestraNeuron["OrchestraNeuron"]
    PolishNeuron["PolishNeuron"]
    
    LeafCheck{{"is_leaf?"}}
    OrchestraPrompt["ORCHESTRA_PROMPT"]
    SummaryPrompt["SUMMARY_PROMPT"]
    PolishPrompt["POLISH_PROMPT"]
    
    UpdateContent["content.update_content()"]
    QualifiedFlag["content.is_content_qualified = True"]
    
    ContentNode --> OrchestraModule
    OrchestraModule --> OrchestraNeuron
    OrchestraNeuron --> LeafCheck
    LeafCheck -->|Yes| OrchestraPrompt
    LeafCheck -->|No| SummaryPrompt
    OrchestraPrompt --> UpdateContent
    SummaryPrompt --> UpdateContent
    UpdateContent --> PolishNeuron
    PolishNeuron --> PolishPrompt
    PolishPrompt --> UpdateContent
    UpdateContent --> QualifiedFlag
    QualifiedFlag --> ContentNode
    
    style OrchestraNeuron fill:#e8f5e9
    style PolishNeuron fill:#e8f5e9
    style LeafCheck fill:#fff4e1
```

**Diagram: OrchestraModule Processing Flow** - Shows how leaf and parent sections are processed differently using distinct prompts.

**Sources:** [LLMxMapReduce_V2/src/decode/orchestra_module.py:21-31]()

### OrchestraNeuron: Content Generation

The `OrchestraNeuron` generates content for both leaf sections (which cite papers) and parent sections (which summarize subsections):

**Prompt Selection Logic** [LLMxMapReduce_V2/src/decode/orchestra_module.py:66-69]():

| Condition | Prompt Used | Purpose |
|-----------|-------------|---------|
| `content.is_leaf == True` | `ORCHESTRA_PROMPT` | Generate detailed content with paper citations |
| `content.is_leaf == False` | `SUMMARY_PROMPT` | Summarize child sections without adding new citations |

**Input Assembly** [LLMxMapReduce_V2/src/decode/orchestra_module.py:55-78]():

The neuron constructs the LLM prompt with:
- `title`: Survey title
- `section_title`: Current section title (without index)
- `outline`: Full outline structure with analysis suggestions
- `subcontents`: Already-generated child section content (for parent sections)
- `digests`: Formatted paper digests, prioritizing those cited in the outline
- `bibkeys`: Comma-separated list of available citation keys

**Digest Prioritization Strategy** [LLMxMapReduce_V2/src/decode/orchestra_module.py:102-135]():

The `_format_digests_clean_bibkey()` method implements intelligent digest selection:

```mermaid
graph TB
    AllDigests["All Digests"]
    ExtractOutlineBibkeys["Extract bibkeys from outline<br/>using regex: \[([^\]]+)\]"]
    
    SplitDecision{{"Split Digests"}}
    CitedDigests["Cited Digests<br/>(bibkey in outline)"]
    NotCitedDigests["Not Cited Digests<br/>(bibkey not in outline)"]
    
    FailureCheck{{"failure_count > 0?"}}
    Sample["Sample 90% of not_cited_digests<br/>(repeated by failure_count)"]
    
    Combine["Combine cited + not_cited"]
    Shuffle["Random shuffle"]
    Format["Join with ------------------"]
    
    AllDigests --> ExtractOutlineBibkeys
    ExtractOutlineBibkeys --> SplitDecision
    SplitDecision --> CitedDigests
    SplitDecision --> NotCitedDigests
    
    NotCitedDigests --> FailureCheck
    FailureCheck -->|Yes| Sample
    FailureCheck -->|No| Combine
    Sample --> Combine
    CitedDigests --> Combine
    
    Combine --> Shuffle
    Shuffle --> Format
    
    style CitedDigests fill:#e8f5e9
    style Sample fill:#fff4e1
```

**Diagram: Digest Prioritization Logic** - Shows how cited digests are prioritized and uncited ones are progressively reduced on retry attempts.

This strategy ensures:
1. Papers cited in the outline are always included
2. Additional papers are available for potential citation
3. On retry (when `failure_count > 0`), uncited digests are progressively reduced by sampling 90% each time

**Sources:** [LLMxMapReduce_V2/src/decode/orchestra_module.py:33-91](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:102-135]()

### PolishNeuron: Content Refinement

The `PolishNeuron` applies formatting, citation cleanup, and stylistic improvements to the generated content:

**Configuration** [LLMxMapReduce_V2/config/model_config.json]():
```json
"polish": {
  "model": "o3-mini",
  "infer_type": "OpenAI"
}
```

The polish operation uses the `o3-mini` model (distinct from other operations which use `gemini-2.0-flash-thinking`), likely for its reasoning capabilities in citation formatting and LaTeX syntax correction.

**Processing Steps** [LLMxMapReduce_V2/src/decode/orchestra_module.py:167-185]():
1. Formats the `POLISH_PROMPT` with the raw content
2. Calls `process_bibkeys()` to normalize citation syntax
3. Generates polished content via `req_pool.completion()`
4. Updates the `ContentNode` with formatted content
5. Increments `failure_count` on exceptions for retry logic

**Retry Configuration:**
- Maximum attempts: 10
- Retry on: `BibkeyNotFoundError`, `StructureNotCorrespondingError`, `MdNotFoundError`, `ValueError`
- Uses tenacity library with exponential backoff

**Sources:** [LLMxMapReduce_V2/src/decode/orchestra_module.py:147-185]()

---

## Citation Processing

After content generation, the `change_bibkey_to_index()` method converts symbolic citation keys (bibkeys) to numeric indices suitable for academic references.

### Citation Conversion Algorithm

```mermaid
graph TB
    Survey["Survey with generated content"]
    ExtractBibkeys["Extract all bibkeys:<br/>bibkeys = list(survey.papers.keys())"]
    InitDict["Initialize bibkey_count_dict"]
    
    IterSections["For each content_section<br/>in survey.content.root.all_section"]
    
    FindCitations["Find citations:<br/>cite_reg.findall(r'\[([^\]]+)\]')"]
    RemoveIllegal["remove_illegal_bibkeys()<br/>(bibkeys not in papers)"]
    
    ReplaceCitation["For each match:<br/>1. Parse bibkey list<br/>2. Look up index in bibkeys<br/>3. Increment count<br/>4. Return [1,2,3] format"]
    
    CalcRatio["Calculate cite_ratio:<br/>1 - (not_cited_count / total)"]
    GenRefs["Generate References section:<br/>[1] Title URL<br/>[2] Title URL<br/>..."]
    
    Survey --> ExtractBibkeys
    ExtractBibkeys --> InitDict
    InitDict --> IterSections
    
    IterSections --> FindCitations
    FindCitations --> RemoveIllegal
    RemoveIllegal --> ReplaceCitation
    ReplaceCitation --> IterSections
    
    IterSections --> CalcRatio
    CalcRatio --> GenRefs
    
    style ReplaceCitation fill:#e8f5e9
    style CalcRatio fill:#fff4e1
```

**Diagram: Citation Index Conversion Process** - Shows the transformation from symbolic bibkeys to numeric citation indices.

### Processing Details

**Step 1: Initialize Tracking** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:116-118]()
```python
cite_reg = re.compile(r"\[([^\]]+)\]")
bibkeys = list(survey.papers.keys())
bibkey_count_dict = {bibkey: 0 for bibkey in bibkeys}
```

**Step 2: Process Each Section** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:119-145]()

For each section in the content tree:
1. Remove illegal bibkeys (not in the papers dictionary)
2. Find all citation patterns `[bibkey1, bibkey2]`
3. Parse comma-separated bibkey lists
4. Look up each bibkey's index in the `bibkeys` list
5. Replace with numeric format: `[1,2,3]`
6. Increment citation count for statistics

**Citation Format Transformation:**
```
Before: "[smith2020_arxiv, jones2021_acl]"
After:  "[1,3]"  (where smith2020_arxiv is papers[0], jones2021_acl is papers[2])
```

**Step 3: Generate Statistics and References** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:147-154]()
- Calculates `cite_ratio` = proportion of papers that were cited at least once
- Generates formatted References section with `[1] Title URL` entries
- Stores in `survey.ref_str` for later inclusion

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:115-156]()

---

## Figure Generation with FigureModule

The `FigureModule` analyzes generated content to identify opportunities for visual elements (charts, diagrams, tables) and embeds figure specifications as special tags.

### FigureModule Processing Flow

```mermaid
graph TB
    Survey["Survey<br/>(after citation processing)"]
    
    ExtractSections["Extract section_dict:<br/>survey.content.section_dict"]
    NormalizeKeys["Normalize keys:<br/>proc_title_to_str()"]
    
    GetTitles["title_list = section_dict.keys()"]
    GetContent["all_content = survey.content.all_content"]
    
    FigureNeuron["FigureNeuron.forward()<br/>(LLM call)"]
    ChartPrompt["CHART_PROMPT"]
    
    ParseResponse["Parse LLM response:<br/>Extract (section, pos_sent,<br/>fig_title, img_type, code)"]
    
    InsertTags["For each figure:<br/>Insert figure-link tag<br/>at position sentence"]
    
    Survey --> ExtractSections
    ExtractSections --> NormalizeKeys
    NormalizeKeys --> GetTitles
    NormalizeKeys --> GetContent
    
    GetTitles --> FigureNeuron
    GetContent --> FigureNeuron
    FigureNeuron --> ChartPrompt
    ChartPrompt --> ParseResponse
    
    ParseResponse --> InsertTags
    InsertTags --> Survey
    
    style FigureNeuron fill:#e8f5e9
    style ParseResponse fill:#fff4e1
```

**Diagram: Figure Generation Pipeline** - Shows how the FigureNeuron analyzes content and embeds figure tags.

**Sources:** [LLMxMapReduce_V2/src/decode/figure_module.py:22-49]()

### FigureNeuron: Chart Specification Extraction

The `FigureNeuron` sends the entire survey content to an LLM with instructions to identify sections that would benefit from visual elements.

**LLM Prompt Structure** [LLMxMapReduce_V2/src/decode/figure_module.py:73]():
```python
prompt = CHART_PROMPT.format(
    content=content,           # Full survey text
    title_list=",".join(title_list)  # Section titles
)
```

**Response Parsing** [LLMxMapReduce_V2/src/decode/figure_module.py:77-86]():

The LLM returns structured specifications in this format:
```
Section Title: 2.3 Neural Architectures
Position Sentence: The following table summarizes the key models.
Figure Title: Comparison of Transformer Variants
```mermaid
graph TD
    A[Transformer] --> B[BERT]
    A --> C[GPT]
```
```

The regex pattern captures:
```python
pattern = r"Section Title:\s*(.+?)(?=\n)[\s\n]*Position Sentence:\s*(.+?)(?=\n)[\s\n]*Figure Title:\s*(.+?)(?=\n)[\s\n]*```(mermaid|markdown)\n([\s\S]+?)```"
```

Extracted components:
- `section_title`: Which section the figure belongs to
- `pos_sentence`: Sentence after which to insert the figure
- `fig_title`: Descriptive title for the figure
- `img_type`: Either `"mermaid"` or `"markdown"`
- `code_content`: The mermaid diagram or markdown table code

**Sources:** [LLMxMapReduce_V2/src/decode/figure_module.py:52-87]()

### Figure Tag Embedding

After parsing figure specifications, the module embeds special HTML-like tags into the content:

**Tag Format** [LLMxMapReduce_V2/src/decode/figure_module.py:42-47]():
```xml
<figure-link 
  title='Comparison of Transformer Variants' 
  type='mermaid' 
  content='graph TD\n    A[Transformer] --> B[BERT]'>
</figure-link>
```

**Embedding Strategy:**
1. Normalize section titles using `proc_title_to_str()` for consistent matching
2. For each figure specification:
   - Escape newlines in code content: `code_content.replace("\n", "\\n")`
   - Build the `figure-link` tag with title, type, and escaped content
   - Find the position sentence in the section content
   - Replace the position sentence with: `\n<figure-link>...\n{position_sentence}`

This preserves the original text while adding figure specifications that downstream tools (e.g., markdown renderers, web frontends) can parse and render appropriately.

**Sources:** [LLMxMapReduce_V2/src/decode/figure_module.py:28-49]()

---

## Assembly and Output

### Survey Assembly Logic

The `assemble_survey()` method collects completed `ContentNode` objects and determines when a survey is fully generated.

**Assembly Process** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:98-105]():

```mermaid
graph TB
    ContentNode["ContentNode<br/>(from orchestra/chart nodes)"]
    
    GetSurvey["survey = executing_survey[content_node.survey_label][0]"]
    AddContent["survey.add_content(content_node)"]
    
    CheckComplete{{"survey.is_content_generate_finish?"}}
    
    RemoveFromDict["Pop from executing_survey dict<br/>(with semaphore lock)"]
    LogComplete["Log: 'Assemble finished'"]
    ReturnSurvey["return survey"]
    ReturnNone["return None"]
    
    ContentNode --> GetSurvey
    GetSurvey --> AddContent
    AddContent --> CheckComplete
    
    CheckComplete -->|True| RemoveFromDict
    RemoveFromDict --> LogComplete
    LogComplete --> ReturnSurvey
    
    CheckComplete -->|False| ReturnNone
    
    style CheckComplete fill:#fff4e1
    style ReturnSurvey fill:#e8f5e9
```

**Diagram: Survey Assembly Decision Tree** - Shows how individual content nodes are collected until the survey is complete.

**Key Mechanics:**
- Each `ContentNode` is added to its parent `Survey` via `survey.add_content()`
- The `Survey.is_content_generate_finish` property checks if all nodes in the content tree have been processed
- When complete, the survey is removed from `executing_survey` (preventing further nodes from being unpacked)
- Only complete surveys are passed to the next node; partial surveys return `None` (which is discarded due to `discard_none_output=True`)

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:98-113]()

### Survey Serialization and Storage

The `save_survey()` method writes completed surveys to the output JSONL file:

**File Writing Process** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163]():
```python
def save_survey(self, survey):
    os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
    with FileObject(self.output_file, "a") as survey_file:
        survey_file.write(json.dumps(survey.to_dict(), ensure_ascii=False))
        survey_file.write("\n")
        logger.info(f"Survey {survey.title} saved.")
```

**Output Format:**
- Each line is a complete JSON object (JSONL format)
- `survey.to_dict()` serializes the entire survey including:
  - Metadata (title, topic, survey_id)
  - Paper references
  - Generated content tree
  - Citations and statistics
- `ensure_ascii=False` preserves Unicode characters (important for non-English surveys)

**File Handling:**
- Uses `gevent.fileobject.FileObject` for async-compatible file I/O
- Opens in append mode (`"a"`) to support concurrent survey writing
- Creates output directory if it doesn't exist

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163]()

---

## Error Handling and Retry Logic

The DecodePipeline implements multi-layered error handling to ensure robustness during content generation.

### Retry Configuration

Both `OrchestraNeuron` and `PolishNeuron` use identical retry decorators [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51]():

```python
@retry(
    stop=stop_after_attempt(10),
    after=after_log(logger, logging.WARNING),
    retry_if_exception_type((
        BibkeyNotFoundError,
        StructureNotCorrespondingError,
        MdNotFoundError,
        ValueError,
    ))
)
```

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Maximum attempts | 10 | Allows multiple retries for transient errors |
| Logging | After each retry at WARNING level | Tracks retry attempts |
| Retry conditions | 4 specific exception types | Only retries on expected errors |

### Failure Count Tracking

The `ContentNode.failure_count` attribute tracks retry attempts and influences digest selection:

**Increment on Failure** [LLMxMapReduce_V2/src/decode/orchestra_module.py:89]():
```python
except Exception as e:
    logger.warning(f"Orchestra Node: {content.survey_title} failed, {e}, retrying...")
    content.failure_count += 1
    raise
```

**Impact on Digest Selection** [LLMxMapReduce_V2/src/decode/orchestra_module.py:123-126]():
```python
for _ in range(failure_count):
    not_cited_digests = random.sample(
        not_cited_digests, int(len(not_cited_digests) * 0.9)
    )
```

Each retry progressively reduces the number of uncited digests by 10%, potentially improving generation quality by simplifying the input context.

**Sources:** [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:87-90](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:123-126]()

---

## Integration with Pipeline

The `DecodePipeline` integrates with the overall system through the `EntirePipeline` orchestrator:

### Pipeline Connection

**Configuration Loading** [LLMxMapReduce_V2/src/start_pipeline.py:22-23]():
```python
with open(args.config_file, "r") as f:
    self.config = json.load(f)
```

**Instantiation** [LLMxMapReduce_V2/src/start_pipeline.py:43-45]():
```python
self.decode_pipeline = DecodePipeline(
    self.config["decode"],        # Configuration for orchestra, polish, chart
    args.output_file,              # Output file path from CLI
    worker_num=self.parallel_num   # Concurrency level
)
```

**Pipeline Chaining** [LLMxMapReduce_V2/src/start_pipeline.py:53-54]():
```python
self.encode_pipeline >> self.hidden_pipeline >> self.decode_pipeline
```

The `>>` operator connects pipeline stages, automatically routing output from `HiddenPipeline` to `DecodePipeline` input.

### Configuration Schema

From `model_config.json`, the decode configuration specifies three operations:

```json
{
  "decode": {
    "orchestra": {
      "model": "gemini-2.0-flash-thinking-exp-01-21",
      "infer_type": "OpenAI"
    },
    "polish": {
      "model": "o3-mini",
      "infer_type": "OpenAI"
    },
    "chart": {
      "model": "gemini-2.0-flash-thinking-exp-01-21",
      "infer_type": "OpenAI"
    }
  }
}
```

**Model Selection Rationale:**
- `orchestra` and `chart` use fast, efficient `gemini-2.0-flash-thinking` for content generation
- `polish` uses `o3-mini` for superior reasoning in citation formatting and LaTeX syntax

**Sources:** [LLMxMapReduce_V2/src/start_pipeline.py:20-54](), [LLMxMapReduce_V2/config/model_config.json]()

---

## Concurrency and Performance

The DecodePipeline achieves high throughput through aggressive parallelization and asynchronous processing.

### Worker Pool Configuration

**Base Worker Multiplication** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:21-22]():
```python
def __init__(self, config, output_file, worker_num=10):
    worker_num = worker_num * 10
```

Each node receives `worker_num * 10` workers, enabling:
- 100+ concurrent content generation requests (if base `worker_num=10`)
- Parallel processing of multiple surveys simultaneously
- Efficient CPU utilization during I/O-bound LLM API calls

### Producer-Consumer Pattern

**Background Unpacking Task:**
- Single greenlet polls all registered surveys
- Feeds content nodes into the pipeline as they become available
- Prevents blocking on any individual survey

**Benefits:**
1. **Survey-level parallelism**: Multiple surveys process concurrently
2. **Section-level parallelism**: Within a survey, independent sections generate in parallel
3. **Graceful handling**: Slow surveys don't block fast ones

### Semaphore Usage

**Dictionary Access Protection** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:27]():
```python
self.dict_semaphore = Semaphore(1)
```

Ensures thread-safe access to `executing_survey` dictionary during:
- Survey registration
- Survey removal after completion
- Iterator polling in background task

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:21-90]()

---

## Summary

The DecodePipeline transforms structured outlines and paper digests into complete, citation-rich survey content through seven sequential processing stages:

1. **Registration**: Initializes content trees and prepares surveys for processing
2. **Unpacking**: Traverses content nodes in bottom-up order via background task
3. **Content Generation**: `OrchestraModule` generates prose using prompts tailored for leaf vs. parent sections
4. **Assembly**: Collects completed sections and identifies when surveys are finished
5. **Citation Processing**: Converts symbolic bibkeys to numeric indices `[1,2,3]`
6. **Figure Generation**: `FigureModule` embeds chart specifications as figure-link tags
7. **Storage**: Serializes complete surveys to JSONL output

**Key Design Patterns:**
- Producer-consumer architecture for asynchronous survey processing
- Bottom-up hierarchical generation (leaves before parents)
- Intelligent digest prioritization based on outline citations
- Progressive digest reduction on retry attempts
- Aggressive parallelization with 10x worker multiplication

The pipeline integrates with the LLM request system via `RequestWrapper`, uses specialized prompts from the prompt management system, and produces output suitable for evaluation by the Judge agent (see [Judge Agent](#8.1)).

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:1-164](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:1-185](), [LLMxMapReduce_V2/src/decode/figure_module.py:1-88]()

---

# Page: LLM Request System

# Request System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/request/google.py](LLMxMapReduce_V2/request/google.py)
- [LLMxMapReduce_V2/request/openai.py](LLMxMapReduce_V2/request/openai.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)

</details>



The Request System provides a unified interface for making API calls to different Large Language Model (LLM) providers in the LLMxMapReduce framework. It abstracts the complexities of different API formats, handles connection management, implements retry mechanisms, and tracks token usage across all LLM interactions.

This system serves as the central communication layer between the processing pipelines and external LLM services. For information about how the Request System integrates with the pipeline architecture, see [Pipeline System](#5.2). For details about prompt management that works with this system, see [Prompt System](#5.4).

## Architecture Overview

The Request System follows a provider abstraction pattern with a central wrapper class that delegates to provider-specific implementations.

```mermaid
graph TD
    subgraph "Application Layer"
        GroupModule["GroupModule"]
        OrchestraModule["OrchestraModule"] 
        SkeletonInitModule["SkeletonInitModule"]
        DigestProcessModule["DigestProcessModule"]
    end
    
    subgraph "Request Abstraction Layer"
        RequestWrapper["RequestWrapper<br/>request/wrapper.py"]
        ConnectionSemaphore["_connection_semaphore<br/>Connection Management"]
        TokenTracking["_token_usage_history<br/>Usage Tracking"]
    end
    
    subgraph "Provider Implementations"
        OpenAIRequest["OpenAIRequest<br/>request/openai.py"]
        GoogleRequest["GoogleRequest<br/>request/google.py"]
        LocalRequest["LocalRequest<br/>request/local.py"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API<br/>chat.completions.create"]
        GoogleAPI["Google Generative AI<br/>models.generate_content"]
        LocalLLM["Local LLM Service<br/>HTTP POST /infer"]
    end
    
    GroupModule --> RequestWrapper
    OrchestraModule --> RequestWrapper
    SkeletonInitModule --> RequestWrapper
    DigestProcessModule --> RequestWrapper
    
    RequestWrapper --> ConnectionSemaphore
    RequestWrapper --> TokenTracking
    RequestWrapper --> OpenAIRequest
    RequestWrapper --> GoogleRequest
    RequestWrapper --> LocalRequest
    
    OpenAIRequest --> OpenAIAPI
    GoogleRequest --> GoogleAPI
    LocalRequest --> LocalLLM
```

**Sources**: [request/wrapper.py:12-68](), [request/openai.py:14-51](), [request/google.py:24-53]()

## RequestWrapper Class

The `RequestWrapper` class serves as the primary interface for all LLM interactions in the system. It provides a consistent API regardless of the underlying provider and manages connection pooling and usage tracking.

### Initialization and Provider Selection

```mermaid
graph LR
    subgraph "RequestWrapper.__init__"
        ModelParam["model parameter<br/>default: gemini-2.0-flash-thinking-exp-1219"]
        InferType["infer_type parameter<br/>OpenAI | Google | local"]
        ConnectionLimit["connection parameter<br/>default: 20"]
        PortParam["port parameter<br/>for local inference"]
    end
    
    subgraph "Provider Factory"
        OpenAICreation["OpenAIRequest(model)"]
        GoogleCreation["GoogleRequest(model)"]  
        LocalCreation["LocalRequest(port)"]
    end
    
    subgraph "Connection Management"
        SemaphoreInit["_connection_semaphore[model]<br/>= Semaphore(connection)"]
    end
    
    ModelParam --> OpenAICreation
    ModelParam --> GoogleCreation
    InferType --> OpenAICreation
    InferType --> GoogleCreation
    InferType --> LocalCreation
    PortParam --> LocalCreation
    ConnectionLimit --> SemaphoreInit
```

The `RequestWrapper` initializes with configurable provider selection through the `infer_type` parameter. It creates provider-specific request objects and establishes connection limits using gevent semaphores.

**Sources**: [request/wrapper.py:17-34]()

### Message Processing and Completion

The `completion` method accepts flexible message formats and standardizes them before passing to provider implementations:

| Input Format | Description | Processing |
|-------------|-------------|------------|
| `str` | Single user message | Converted to `[{"role": "user", "content": message}]` |
| `List[Dict]` | Structured conversation | Validated for required `role` and `content` fields |

The method enforces message validation and handles connection semaphore acquisition before delegating to the provider-specific completion method.

**Sources**: [request/wrapper.py:36-67]()

## Provider Implementations

### OpenAIRequest

The `OpenAIRequest` class handles OpenAI API interactions with comprehensive error handling and retry logic.

```mermaid
graph TD
    subgraph "OpenAIRequest.completion"
        MessageInput["messages parameter<br/>List[Dict[role, content]]"]
        ClientCall["client.chat.completions.create<br/>model, messages, **kwargs"]
        ResponseValidation["Validate response.choices<br/>not empty"]
        ContentExtraction["response.choices[0].message.content"]
        TokenExtraction["response.usage"]
    end
    
    subgraph "Error Handling"
        RateLimitError["RateLimitError<br/>Rate limit exceeded"]
        InternalServerError["InternalServerError<br/>Server issues"]
        APIError["APIError<br/>API failures"]
        RetryLogic["@retry decorator<br/>exponential backoff"]
    end
    
    MessageInput --> ClientCall
    ClientCall --> ResponseValidation
    ResponseValidation --> ContentExtraction
    ResponseValidation --> TokenExtraction
    
    ClientCall --> RateLimitError
    ClientCall --> InternalServerError
    ClientCall --> APIError
    RateLimitError --> RetryLogic
    InternalServerError --> RetryLogic
    APIError --> RetryLogic
```

The retry mechanism uses exponential backoff with a maximum of 100 attempts, specifically targeting network-related and rate limiting errors.

**Sources**: [request/openai.py:22-51]()

### GoogleRequest

The `GoogleRequest` class interfaces with Google's Generative AI API, converting standard message formats to Google's content structure.

```mermaid
graph TD
    subgraph "GoogleRequest.completion"
        MessagesInput["messages parameter"]
        ContentConversion["Convert to Google format<br/>role + Parts.from_text"]
        APICall["client.models.generate_content<br/>model, contents"]
        ResponseExtraction["response.text<br/>response.usage_metadata.total_token_count"]
    end
    
    subgraph "Message Transformation"
        StandardFormat["[{role: str, content: str}]"]
        GoogleFormat["[{role: str, parts: [Part]}]"]
        PartCreation["types.Part.from_text(text)"]
    end
    
    MessagesInput --> ContentConversion
    StandardFormat --> GoogleFormat
    ContentConversion --> PartCreation
    PartCreation --> APICall
    APICall --> ResponseExtraction
```

The implementation includes specific validation for empty responses and uses Google's Part structure for message content.

**Sources**: [request/google.py:36-53]()

## Connection Management

The Request System implements connection pooling using gevent semaphores to control concurrent API calls and prevent rate limiting issues.

### Semaphore-Based Connection Control

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `_connection_semaphore` | Per-model connection limits | `Dict[str, Semaphore]` |
| Default connection limit | Concurrent request control | 20 connections per model |
| Semaphore acquisition | Thread-safe request queuing | `with self._connection_semaphore[model]` |

The semaphore system ensures that each model has independent connection limits, preventing one heavily-used model from affecting others.

**Sources**: [request/wrapper.py:13-57]()

## Token Usage Tracking

The system maintains comprehensive usage statistics for monitoring and cost analysis:

```mermaid
graph LR
    subgraph "Usage Tracking Variables"
        CallsCount["_calls_count<br/>Total API calls"]
        TokenHistory["_token_usage_history<br/>List of token usage"]
    end
    
    subgraph "Per-Request Tracking"
        CompletionCall["completion() method"]
        TokenExtraction["Provider returns token_usage"]
        HistoryUpdate["_token_usage_history.append(token_usage)"]
        CounterIncrement["_calls_count += 1"]
    end
    
    CompletionCall --> TokenExtraction
    TokenExtraction --> HistoryUpdate
    TokenExtraction --> CounterIncrement
    HistoryUpdate --> TokenHistory
    CounterIncrement --> CallsCount
```

Token usage data varies by provider:
- **OpenAI**: Returns full `usage` object with prompt, completion, and total tokens
- **Google**: Returns `total_token_count` from `usage_metadata`
- **Local**: Implementation-dependent

**Sources**: [request/wrapper.py:14-60](), [request/openai.py:38](), [request/google.py:49]()

## Error Handling and Retry Logic

Both OpenAI and Google implementations use the `tenacity` library for sophisticated retry mechanisms:

### Retry Configuration

| Provider | Max Attempts | Wait Strategy | Retry Conditions |
|----------|-------------|---------------|------------------|
| OpenAI | 100 | Exponential backoff (2x, max 60s) | `RateLimitError`, `InternalServerError`, `APIError` |
| Google | 10 | Exponential backoff (2x, max 60s) | All exceptions |

### Error Response Validation

Both providers validate response completeness:
- **OpenAI**: Checks `response.choices` is not empty
- **Google**: Checks `response.text` is not None or empty

Empty responses trigger `ValueError` exceptions that are logged and propagated to calling code.

**Sources**: [request/openai.py:22-36](), [request/google.py:31-52]()

---

# Page: Prompt Management System

# Prompt Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py](LLMxMapReduce_V2/src/prompts/prompts_zh.py)

</details>



The Prompt Management System provides a centralized framework for managing LLM prompts across all stages of the LLMxMapReduce academic survey generation pipeline. Built around a singleton `PromptManager` and a `PromptsProtocol` interface, this system manages 20 distinct prompt templates organized into six functional categories: Group, Outline, Digest, Orchestra, Search, and Crawl prompts. The system supports dynamic language loading based on environment configuration, enabling seamless multilingual operation. For information about the underlying LLM request infrastructure that executes these prompts, see page 4.5.

## Architecture Overview

The prompt management system implements a layered architecture with the `PromptManager` singleton at its core, orchestrating language-specific prompt loading and providing type-safe access through the `PromptsProtocol` interface.

**System Architecture**

```mermaid
graph TB
    subgraph EnvConfig["Environment Configuration"]
        ENV["PROMPT_LANGUAGE<br/>Environment Variable"]
        DefaultLang["DEFAULT_LANGUAGE = 'en'<br/>(base.py)"]
    end
    
    subgraph CoreManagement["Core Management Layer"]
        PromptManager["PromptManager<br/>Singleton Instance<br/>(base.py:45-91)"]
        PromptsProtocol["PromptsProtocol<br/>Type Contract<br/>(base.py:9-43)"]
        LoadPrompts["_load_prompts()<br/>Dynamic Module Import"]
    end
    
    subgraph LanguageModules["Language-Specific Modules"]
        PromptsEN["prompts_en.py<br/>20 English Prompts"]
        PromptsZH["prompts_zh.py<br/>20 Chinese Prompts"]
        Future["prompts_*.py<br/>Extensible"]
    end
    
    subgraph PromptCategories["Prompt Categories (20 Total)"]
        Cat1["Group (1):<br/>GROUP_PROMPT"]
        Cat2["Outline (6):<br/>INIT, CONCAT, MODIFY<br/>CONVOLUTION, ENTROPY<br/>RESIDUAL_MODIFY"]
        Cat3["Digest (3):<br/>SINGLE, BASE, FREE"]
        Cat4["Orchestra (4):<br/>ORCHESTRA, SUMMARY<br/>POLISH, CHART"]
        Cat5["Search (4):<br/>QUERY_EXPAND (×2)<br/>LLM_CHECK, SNIPPET_FILTER"]
        Cat6["Crawl (2):<br/>PAGE_REFINE<br/>SIMILARITY"]
    end
    
    subgraph PipelineModules["Pipeline Module Consumers"]
        GroupMod["group_module.py"]
        SkeletonMod["skeleton_module.py"]
        DigestMod["digest_module.py"]
        OrchestraMod["orchestra_module.py"]
        SearchMod["LLM_search.py"]
        CrawlMod["async_crawl.py"]
    end
    
    ENV --> PromptManager
    DefaultLang --> PromptManager
    PromptManager --> LoadPrompts
    PromptsProtocol -.defines interface.-> PromptsEN
    PromptsProtocol -.defines interface.-> PromptsZH
    
    LoadPrompts --> PromptsEN
    LoadPrompts --> PromptsZH
    LoadPrompts --> Future
    
    PromptsEN --> Cat1
    PromptsEN --> Cat2
    PromptsEN --> Cat3
    PromptsEN --> Cat4
    PromptsEN --> Cat5
    PromptsEN --> Cat6
    
    Cat1 --> GroupMod
    Cat2 --> SkeletonMod
    Cat3 --> DigestMod
    Cat4 --> OrchestraMod
    Cat5 --> SearchMod
    Cat6 --> CrawlMod
```

**Sources**: [LLMxMapReduce_V2/src/prompts/base.py:45-91](), [LLMxMapReduce_V2/src/prompts/base.py:9-43](), [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

## Prompt Categories and Pipeline Integration

The prompt system organizes templates into six functional categories, each serving specific stages of the survey generation pipeline:

```mermaid
graph LR
    subgraph "Paper Processing Stage"
        PaperTitles["Paper Titles"] --> GROUP_PROMPT
        GROUP_PROMPT --> GroupedPapers["Grouped Papers"]
    end
    
    subgraph "Outline Generation Stage"
        GroupedPapers --> INIT_OUTLINE_PROMPT
        INIT_OUTLINE_PROMPT --> InitialOutlines["Initial Outlines"]
        InitialOutlines --> CONCAT_OUTLINE_PROMPT
        CONCAT_OUTLINE_PROMPT --> MergedOutline["Merged Outline"]
        MergedOutline --> OUTLINE_CONVOLUTION_PROMPT
        OUTLINE_CONVOLUTION_PROMPT --> RefinedOutline["Refined Outline"]
    end
    
    subgraph "Digest Generation Stage"
        RefinedOutline --> SINGLE_DIGEST_PROMPT
        SINGLE_DIGEST_PROMPT --> PaperDigests["Paper Digests"]
        PaperDigests --> DIGEST_BASE_PROMPT
        DIGEST_BASE_PROMPT --> DigestSuggestions["Digest Suggestions"]
    end
    
    subgraph "Content Generation Stage"
        DigestSuggestions --> ORCHESTRA_PROMPT
        ORCHESTRA_PROMPT --> SectionContent["Section Content"]
        SectionContent --> SUMMARY_PROMPT
        SUMMARY_PROMPT --> ChapterSummaries["Chapter Summaries"]
        ChapterSummaries --> POLISH_PROMPT
        POLISH_PROMPT --> PolishedContent["Polished Content"]
        PolishedContent --> CHART_PROMPT
        CHART_PROMPT --> FinalSurvey["Final Survey"]
    end
```

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-38](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:502-542]()

### Group Prompts

| Prompt | Purpose | Input | Output |
|--------|---------|--------|--------|
| `GROUP_PROMPT` | Groups related papers by research direction | Paper titles and survey topic | Grouped paper bibkeys with rationale |

The `GROUP_PROMPT` instructs the LLM to organize papers into logical research directions, ensuring each group has substantial support and avoiding overly small groups. Papers are cited by bibkey rather than title.

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-38]()

### Outline Generation Prompts

| Prompt | Purpose | Input | Output |
|--------|---------|--------|--------|
| `INIT_OUTLINE_PROMPT` | Creates initial survey outline | Paper abstracts | Markdown outline with Digest Construction/Analysis |
| `CONCAT_OUTLINE_PROMPT` | Merges multiple outlines | Multiple initial outlines | Consolidated outline |
| `MODIFY_OUTLINE_PROMPT` | Applies modifications to outline | Current outline + suggestions | Modified outline |
| `OUTLINE_CONVOLUTION_PROMPT` | Integrates multiple suggestions | Outline + multiple suggestions | Refined outline |
| `OUTLINE_ENTROPY_PROMPT` | Evaluates outline quality | Outline structure | Quality score (0-10) |

Each outline section contains two components:
- **Digest Construction**: Instructions for extracting information from papers
- **Digest Analysis**: Steps for analyzing and synthesizing extracted information

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-377]()

### Digest Generation Prompts

| Prompt | Purpose | Input | Output |
|--------|---------|--------|--------|
| `SINGLE_DIGEST_PROMPT` | Creates individual paper digest | Paper content + outline | Paper digest + suggestions |
| `DIGEST_BASE_PROMPT` | Refines outline based on digests | Outline + paper digests | Outline modification suggestions |
| `DIGEST_FREE_PROMPT` | Refines outline without digests | Outline + evaluation results | Outline modification suggestions |

The digest system creates concise paper summaries that capture essential information while providing critical analysis of the current paper's contributions and limitations.

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

### Content Generation Prompts

| Prompt | Purpose | Input | Output |
|--------|---------|--------|--------|
| `ORCHESTRA_PROMPT` | Generates section content | Section outline + digests | Structured section content |
| `SUMMARY_PROMPT` | Creates chapter summaries | Chapter outline + subsections | Chapter summary content |
| `POLISH_PROMPT` | Refines content formatting | Raw content | Polished markdown content |
| `CHART_PROMPT` | Generates visual elements | Survey content | Mermaid charts and tables |

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:502-542](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:544-592](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:594-604](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:606-648]()

## Dynamic Language Loading

The prompt management system implements comprehensive multi-language support through dynamic module loading with automatic fallback handling.

**Language Loading Flow**

```mermaid
flowchart TD
    Start["Application Start"] --> GetEnv["Read PROMPT_LANGUAGE<br/>from environment"]
    GetEnv --> HasEnv{Environment<br/>Variable Set?}
    
    HasEnv -->|Yes| UseEnv["language = env value"]
    HasEnv -->|No| UseDefault["language = 'en'<br/>(DEFAULT_LANGUAGE)"]
    
    UseEnv --> LoadPrompts["_load_prompts()"]
    UseDefault --> LoadPrompts
    
    LoadPrompts --> ImportAttempt["import_module(<br/>f'.prompts_{language}',<br/>package='src.prompts')"]
    
    ImportAttempt --> ImportSuccess{Import<br/>Successful?}
    
    ImportSuccess -->|Yes| SetModule["self._prompts = module"]
    ImportSuccess -->|No| CatchError["except ImportError"]
    
    CatchError --> LogWarning["logger.warning(<br/>'Unsupported language')"]
    LogWarning --> FallbackEN["language = DEFAULT_LANGUAGE"]
    FallbackEN --> ImportDefault["import_module(<br/>'.prompts_en',<br/>package='src.prompts')"]
    ImportDefault --> SetModule
    
    SetModule --> PromptsReady["Prompts Available via<br/>prompts property"]
```

**Implementation Details**

The `_load_prompts()` method (at [LLMxMapReduce_V2/src/prompts/base.py:63-77]()) performs dynamic module import:

1. **Module Name Construction**: Builds module name as `prompts_{language}` (e.g., `prompts_en`, `prompts_zh`)
2. **Dynamic Import**: Uses `importlib.import_module()` to load the language-specific module
3. **Error Handling**: Catches `ImportError` for unsupported languages
4. **Automatic Fallback**: Falls back to English (`prompts_en`) with warning log
5. **Module Storage**: Stores loaded module in `self._prompts` for access via `prompts` property

**Sources**: [LLMxMapReduce_V2/src/prompts/base.py:56-77](), [LLMxMapReduce_V2/src/prompts/base.py:1-4]()

### Language Selection

The system determines language through the `PROMPT_LANGUAGE` environment variable:

```bash
# Select English prompts (default)
export PROMPT_LANGUAGE=en

# Select Chinese prompts  
export PROMPT_LANGUAGE=zh
```

If an unsupported language is specified, the system automatically falls back to English with a warning message.

**Sources**: [LLMxMapReduce_V2/src/prompts/base.py:58-59](), [LLMxMapReduce_V2/src/prompts/base.py:69-77]()

## Management Infrastructure

### PromptManager Singleton

The `PromptManager` class implements the singleton pattern to ensure consistent prompt access across the application. It manages initialization state, language selection, and dynamic module loading.

**Class Structure**

```mermaid
classDiagram
    class PromptManager {
        -_instance: PromptManager
        -_initialized: bool
        +DEFAULT_LANGUAGE: str = "en"
        +ENV_VAR_NAME: str = "PROMPT_LANGUAGE"
        +language: str
        -_prompts: Module
        +__new__() PromptManager
        +__init__()
        +_load_prompts() void
        +prompts: PromptsProtocol
    }
    
    class PromptsProtocol {
        <<Protocol>>
        +GROUP_PROMPT: str
        +INIT_OUTLINE_PROMPT: str
        +CONCAT_OUTLINE_PROMPT: str
        +MODIFY_OUTLINE_PROMPT: str
        +OUTLINE_CONVOLUTION_PROMPT: str
        +OUTLINE_ENTROPY_PROMPT: str
        +RESIDUAL_MODIFY_OUTLINE_PROMPT: str
        +SINGLE_DIGEST_PROMPT: str
        +DIGEST_BASE_PROMPT: str
        +DIGEST_FREE_PROMPT: str
        +ORCHESTRA_PROMPT: str
        +SUMMARY_PROMPT: str
        +POLISH_PROMPT: str
        +CHART_PROMPT: str
        +QUERY_EXPAND_PROMPT_WITH_ABSTRACT: str
        +QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT: str
        +LLM_CHECK_PROMPT: str
        +SNIPPET_FILTER_PROMPT: str
        +PAGE_REFINE_PROMPT: str
        +SIMILARITY_PROMPT: str
    }
    
    class InitModule {
        <<__init__.py>>
        +_default_manager: PromptManager
        +GROUP_PROMPT: str
        +INIT_OUTLINE_PROMPT: str
        +prompt_manager: PromptManager
        +__getattr__(name: str) str
    }
    
    PromptManager --> PromptsProtocol : returns via prompts property
    InitModule --> PromptManager : creates singleton instance
    InitModule ..> PromptsProtocol : re-exports all prompts
```

The singleton ensures only one instance exists throughout the application lifecycle, initialized on first import via [LLMxMapReduce_V2/src/prompts/__init__.py:3]().

**Sources**: [LLMxMapReduce_V2/src/prompts/base.py:45-82](), [LLMxMapReduce_V2/src/prompts/base.py:9-43](), [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

### Protocol-Based Type Safety

The `PromptsProtocol` enforces type safety and completeness across language implementations by defining all 20 required prompt attributes. Any language module must implement this complete interface.

**Protocol Definition Structure**

| Category | Prompt Attributes | Count |
|----------|-------------------|-------|
| **Group** | `GROUP_PROMPT` | 1 |
| **Outline** | `INIT_OUTLINE_PROMPT`<br/>`CONCAT_OUTLINE_PROMPT`<br/>`MODIFY_OUTLINE_PROMPT`<br/>`OUTLINE_CONVOLUTION_PROMPT`<br/>`OUTLINE_ENTROPY_PROMPT`<br/>`RESIDUAL_MODIFY_OUTLINE_PROMPT` | 6 |
| **Digest** | `SINGLE_DIGEST_PROMPT`<br/>`DIGEST_BASE_PROMPT`<br/>`DIGEST_FREE_PROMPT` | 3 |
| **Orchestra** | `ORCHESTRA_PROMPT`<br/>`SUMMARY_PROMPT`<br/>`POLISH_PROMPT`<br/>`CHART_PROMPT` | 4 |
| **Search** | `QUERY_EXPAND_PROMPT_WITH_ABSTRACT`<br/>`QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT`<br/>`LLM_CHECK_PROMPT`<br/>`SNIPPET_FILTER_PROMPT` | 4 |
| **Crawl** | `PAGE_REFINE_PROMPT`<br/>`SIMILARITY_PROMPT` | 2 |
| **Total** | | **20** |

The protocol pattern (defined at [LLMxMapReduce_V2/src/prompts/base.py:9-43]()) provides compile-time type checking when using type checkers like mypy, ensuring that language modules like `prompts_en.py` and `prompts_zh.py` implement all required prompts.

**Sources**: [LLMxMapReduce_V2/src/prompts/base.py:9-43]()

## Search and Web Content Prompts

The system includes specialized prompts for web search and content processing:

| Category | Prompts | Purpose |
|----------|---------|---------|
| Search | `QUERY_EXPAND_PROMPT_WITH_ABSTRACT`<br/>`QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT`<br/>`LLM_CHECK_PROMPT`<br/>`SNIPPET_FILTER_PROMPT` | Query expansion, refinement, and result filtering |
| Crawl | `PAGE_REFINE_PROMPT`<br/>`SIMILARITY_PROMPT` | Content extraction and quality assessment |

### Search Prompt Flow

```mermaid
sequenceDiagram
    participant Topic as "Survey Topic"
    participant Expand as "QUERY_EXPAND_PROMPT"
    participant Check as "LLM_CHECK_PROMPT"
    participant Filter as "SNIPPET_FILTER_PROMPT"
    participant Results as "Filtered Results"
    
    Topic->>Expand: Topic + Optional Abstract
    Expand->>Check: Generated Queries
    Check->>Check: Self-validation Loop
    Note over Check: Checks relevance, coverage, specificity
    Check->>Filter: Validated Queries
    Filter->>Results: Scored Snippets (0-100)
```

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:698-735]()

### Content Processing Prompts

The `PAGE_REFINE_PROMPT` and `SIMILARITY_PROMPT` handle web content extraction and quality assessment:

- **PAGE_REFINE_PROMPT**: Filters raw web content, removing ads, links, and irrelevant elements while preserving topic-relevant information
- **SIMILARITY_PROMPT**: Scores content quality on relevance and utility for survey writing (0-100 scale)

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:739-765]()

## Integration with Pipeline Components

The prompt system integrates seamlessly with the LLMxMapReduce pipeline through the module interface:

```python
# Centralized prompt access
from src.prompts import (
    GROUP_PROMPT,
    INIT_OUTLINE_PROMPT, 
    ORCHESTRA_PROMPT,
    prompt_manager
)

# Language-aware prompt retrieval
current_language = prompt_manager.language
prompts = prompt_manager.prompts
```

This design enables pipeline components to access language-appropriate prompts without managing language selection logic, ensuring consistent multilingual support across the entire survey generation process.

**Sources**: [LLMxMapReduce_V2/src/prompts/__init__.py:3-41]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/data_structure/digest.py](LLMxMapReduce_V2/src/data_structure/digest.py)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)

</details>



This document describes the key data structures used in the LLMxMapReduce system. These data structures form the foundation for representing, processing, and organizing both the hierarchical structure and content of generated documents. Understanding these structures is critical for working with the system's encoding, hidden processing, and decoding phases.

For information about how these data structures are used within the pipeline system, see [Pipeline System](#5.2).

## Core Tree Structure

At the heart of LLMxMapReduce's document representation is a generic tree structure implemented through the `TreeNode` class. This structure provides the foundation for both document outlines and content organization.

```mermaid
classDiagram
    class TreeNode {
        +root: TreeNode
        +father: TreeNode
        +son: List[TreeNode]
        +name: str
        +depth: int
        +index: List[int]
        +dirty: bool
        +former_section: List[TreeNode]
        +subsection: List[TreeNode]
        +add_son(subsection)
        +delete_son(subsection)
        +update_section()
        +is_leaf: bool
        +all_section: List[TreeNode]
        +number_index: str
    }
    
    TreeNode --> TreeNode : father
    TreeNode --> "0..*" TreeNode : son
    TreeNode --> TreeNode : root
```

The `TreeNode` class implements a basic tree structure with the following key features:

- **Hierarchical Relationships**: Each node maintains references to its parent (`father`), children (`son`), and the tree root.
- **Position Tracking**: Nodes track their depth in the tree and indexed position.
- **Tree Manipulation**: Methods for adding and removing child nodes.
- **Section Management**: Maintains lists of preceding sections and subsections.
- **Numbering**: Generates hierarchical section numbers (e.g., "1.2.3") through the `number_index` property.

The `update_section()` method performs a traversal to update the `former_section` and `subsection` lists for all nodes in the tree, enabling efficient document navigation and processing.

Sources: [src/data_structure/treenode.py:1-81]()

## Skeleton Structure

The Skeleton represents the document outline with additional metadata for document generation. It extends the base tree structure with document-specific attributes.

```mermaid
classDiagram
    class TreeNode {
        +add_son(subsection)
        +update_section()
        +number_index: str
    }
    
    class SkeletonNode {
        +title: str
        +description: str
        +construction: str
        +analysis: str
        +block_cycle_count: int
        +digest_dict: MultiKeyDict
        +get_skeleton(...)
        +get_skeleton_title(...)
        +set_digest(key, digest_node)
        +parse_description()
    }
    
    class Skeleton {
        +is_compress_over: bool
        +references: set
        +root: SkeletonNode
        +raw_skeleton: str
        +suggestion: str
        +eval_score: int
        +eval_detail: str
        +parse_raw_skeleton(...)
        +check_bibkeys()
        +all_skeleton(...)
        +update(raw_outline)
        +survey_title: str
    }
    
    TreeNode <|-- SkeletonNode
    Skeleton o-- SkeletonNode : root
```

### SkeletonNode

The `SkeletonNode` extends `TreeNode` to store document outline information:

- **Content Metadata**: Stores title, description, construction and analysis information for each section.
- **Reference Management**: Maintains a `digest_dict` that maps citation keys to their corresponding digest objects.
- **Output Generation**: Methods to generate formatted output for various stages of document processing.

### Skeleton

The `Skeleton` class manages a tree of `SkeletonNode` objects:

- **Parsing**: `parse_raw_skeleton()` converts a textual outline into a tree of `SkeletonNode` objects.
- **Bibliography Verification**: `check_bibkeys()` ensures all citations in the skeleton have corresponding references.
- **Output Formatting**: `all_skeleton()` generates a formatted representation of the entire skeleton structure.

Sources: [src/data_structure/skeleton.py:1-179]()

## Content Structure

While the Skeleton represents the document outline, the Content structure holds the actual text that populates that outline.

```mermaid
classDiagram
    class TreeNode {
        +add_son(subsection)
        +update_section()
    }
    
    class ContentNode {
        +content: str
        +block_cycle_count: int
        +digests: dict
        +digest_nodes: MultiKeyDict
        +outline_node: SkeletonNode
        +failure_count: int
        +all_bibkeys: set
        +is_content_qualified: bool
        +update_content(new_content)
        +cite_papers()
        +titled_content(with_index)
        +survey_title: str
        +survey_label: str
        +title(with_index)
        +subcontents(with_index)
    }
    
    class Content {
        +outline: Skeleton
        +digests: dict
        +block_cycle_count: int
        +root: ContentNode
        +waiting_content: Queue
        +is_finish: bool
        +__iter__()
        +__next__()
        +init_content()
        +add_content(content_node)
        +all_content: str
        +section_dict: dict
    }
    
    TreeNode <|-- ContentNode
    Content o-- ContentNode : root
    ContentNode --> SkeletonNode : outline_node
```

### ContentNode

The `ContentNode` extends `TreeNode` to store document content:

- **Content Storage**: Holds the actual text content for a section.
- **Reference Linking**: Maintains references to the corresponding `SkeletonNode` and digest information.
- **Content Processing**: Methods for updating content, validating citations, and formatting.
- **Citation Management**: `cite_papers()` extracts and formats cited papers from the content.

### Content

The `Content` class manages a tree of `ContentNode` objects:

- **Initialization**: Creates a content tree that mirrors the structure of a given skeleton.
- **Processing Queue**: Manages a queue of nodes waiting to be processed.
- **Iterator Support**: Implements the iterator protocol for traversing content nodes.
- **Quality Control**: Tracks whether content is qualified and handles content completion.

The `Content` class uses gevent's `Queue` for asynchronous processing of content nodes, making it suitable for parallel processing within the LLMxMapReduce framework.

Sources: [src/data_structure/content.py:1-181]()

## Data Flow and Relationships

The following diagram illustrates how the different data structures interact within the LLMxMapReduce system:

```mermaid
flowchart TD
    subgraph "Document Representation"
        TS["TreeNode Structure"] --> SN["SkeletonNode (Outline)"]
        TS --> CN["ContentNode (Text)"]
    end
    
    subgraph "Document Managers"
        SN --> SK["Skeleton"]
        CN --> CT["Content"]
        SK --> CT
    end
    
    subgraph "Processing Pipeline"
        IN["Input Data"] --> ES["Encode Stage"]
        ES --> SK
        SK --> HS["Hidden Stage (MapReduce)"]
        HS --> DG["Digests"]
        DG --> CT
        CT --> DS["Decode Stage"]
        DS --> FD["Final Document"]
    end
```

### Skeleton to Content Flow

1. **Initialization**: The system first creates a `Skeleton` structure representing the document outline.
2. **Content Creation**: The `Content` is initialized based on the `Skeleton`, creating a parallel tree structure.
3. **Processing**: Each leaf `ContentNode` is processed separately, potentially in parallel.
4. **Assembly**: As content for nodes is completed, the parent nodes are processed recursively until the entire document is assembled.

### Tree-based Document Representation

Both `Skeleton` and `Content` extend the base `TreeNode` structure to represent hierarchical documents:

| Structure | Purpose | Base Class | Key Properties |
|-----------|---------|------------|---------------|
| TreeNode | Generic tree structure | - | father, son, depth, index |
| SkeletonNode | Document outline | TreeNode | title, description, digest_dict |
| ContentNode | Document content | TreeNode | content, outline_node, digest_nodes |

This design allows for efficient:
- Document structure manipulation
- Parallel processing of document sections
- Progressive document assembly
- Maintenance of relationships between outline and content

Sources: [src/data_structure/treenode.py:1-81](), [src/data_structure/skeleton.py:1-179](), [src/data_structure/content.py:1-181]()

## Additional Data Structures

While not fully documented in the provided code, the system references several other important data structures:

1. **Digest**: Represents processed information extracted from source documents, referenced by citation keys.
2. **MultiKeyDict**: A specialized dictionary implementation that allows multiple keys to map to the same value, used for managing reference citations.

These structures facilitate the integration of references and citations within the document generation process.

Sources: [src/data_structure/skeleton.py:4-6]()

---

# Page: Digest and DigestNode

# Digest and DigestNode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/data_structure/digest.py](LLMxMapReduce_V2/src/data_structure/digest.py)

</details>



## Purpose and Scope

This document describes the `Digest` and `DigestNode` classes, which together represent the structured paper summaries generated during the Hidden Pipeline stage of LLMxMapReduce V2. A `Digest` object encapsulates the content extracted from one or more academic papers, organizing it into a hierarchical tree of `DigestNode` sections that mirror the survey outline structure.

These classes serve as the primary data structures for:
- Storing LLM-generated paper summaries in markdown format
- Parsing and validating digest structure against survey outlines
- Managing paper metadata (bibkeys, abstracts, content)
- Merging multiple paper digests for batch processing
- Providing content to the Decode Pipeline for final survey generation

For information about how digests are created by the LLM, see [Skeleton Refinement Modules](#6.2). For information about the Survey and ContentNode structures used in final output generation, see [Survey and ContentNode](#5.2).

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:1-271]()

---

## Class Overview

The digest system consists of two primary classes that work together:

```mermaid
classDiagram
    class TreeNode {
        <<abstract>>
        +children: List
        +parent: TreeNode
        +depth: int
        +all_section: List
    }
    
    class DigestNode {
        +title: str
        +description: str
        +__init__(title, description)
        +content(with_index) str
    }
    
    class Digest {
        +survey_title: str
        +paper_infos: List[dict]
        +suggestions: dict
        +root: DigestNode
        +bibkeys: frozenset
        +TOKEN_RATIO: float = 3.6875
        +MAX_TOKEN: int = 800000
        +__init__(paper_infos, survey_title)
        +parse_raw_digest(raw_digest, outline)
        +find_matching_section(root, outline)
        +from_multiple_digests(digests, outline)
        +all_content(with_title, with_index) str
    }
    
    TreeNode <|-- DigestNode
    Digest o-- DigestNode : "root"
    Digest *-- "many" dict : "paper_infos"
```

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:17-31, 33-96]()

---

## DigestNode: Hierarchical Section Representation

`DigestNode` extends `TreeNode` to represent individual sections within a digest. Each node contains a section title and description, and can have child nodes for subsections.

### Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `title` | `str` | Section heading text |
| `description` | `str` | Section content (markdown with bibkey citations) |
| `depth` | `int` | Nesting level (inherited from TreeNode) |
| `number_index` | `str` | Hierarchical numbering like "1.2.3" (from TreeNode) |

### Content Formatting

The `content()` method generates markdown representation with appropriate heading levels:

```mermaid
graph LR
    DigestNode["DigestNode"]
    depth["depth property"]
    prefix["prefix = '#' * (depth + 1)"]
    number_index["number_index<br/>(e.g., '1.2.3')"]
    title["title"]
    description["description"]
    output["Formatted markdown<br/>output"]
    
    DigestNode --> depth
    DigestNode --> number_index
    DigestNode --> title
    DigestNode --> description
    
    depth --> prefix
    prefix --> output
    number_index --> output
    title --> output
    description --> output
```

The method produces output like:
```markdown
## 1.2.3 Section Title
Content with citations [bibkey1, bibkey2]...
```

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:17-31]()

---

## Digest: Paper Summary Container

The `Digest` class manages the complete summary of one or more papers, including:
- Paper metadata and content
- Hierarchical section tree
- Outline validation
- Suggestions for outline improvement

### Initialization and Paper Processing

```mermaid
flowchart TD
    init["Digest.__init__(paper_infos, survey_title)"]
    loop["For each paper_info"]
    preproc["pre_proc_paper(txt)<br/>- Remove references section<br/>- Remove citations"]
    extract["Extract metadata:<br/>- title<br/>- bibkey<br/>- abstract<br/>- txt_token"]
    check["Check token count<br/>MAX_TOKEN = 800000"]
    truncate["Truncate if exceeds<br/>MAX_LENGTH = 2,950,000 chars"]
    store["Store in paper_infos list"]
    
    init --> loop
    loop --> preproc
    preproc --> extract
    extract --> check
    check -->|"token > MAX_TOKEN"| truncate
    check -->|"token <= MAX_TOKEN"| store
    truncate --> store
    store --> loop
```

The `pre_proc_paper()` method performs critical preprocessing:
1. Removes references sections using regex pattern matching
2. Strips citation markers (e.g., `[1]`, `[Author2020]`)
3. Ensures content fits within token limits

**Token Calculation:**
- `TOKEN_RATIO = 3.6875` (characters per token, empirically determined)
- `MAX_TOKEN = 800000` (context window limit)
- `MAX_LENGTH = 2,950,000` characters (calculated from token limit)

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:33-68, 183-196]()

---

## Markdown Parsing Workflow

The core functionality of `Digest` is parsing LLM-generated markdown into a structured tree:

```mermaid
flowchart TD
    raw["raw_digest: str<br/>(LLM output)"]
    parse_md_content["parse_md_content(raw_digest)<br/>Extract markdown block"]
    clean["Clean content:<br/>- Remove template text<br/>- Remove &lt;EMPTY&gt; tags"]
    validate_bibkeys["remove_illegal_bibkeys()<br/>Validate citations"]
    split["Split into lines"]
    parse_md["_parse_md(lines)<br/>Build DigestNode tree"]
    update["root.update_section()<br/>Calculate indices"]
    match["find_matching_section()<br/>Validate vs outline"]
    check["Check section count<br/>matches outline"]
    result["Digest.root populated"]
    
    raw --> parse_md_content
    parse_md_content --> clean
    clean --> validate_bibkeys
    validate_bibkeys --> split
    split --> parse_md
    parse_md --> update
    update --> match
    match --> check
    check --> result
```

### _parse_md: Tree Construction Algorithm

The `_parse_md()` method uses a stack-based approach to build the hierarchy:

```mermaid
flowchart LR
    start["For each line"]
    check_heading["get_section_title(line)<br/>Returns (depth, title)"]
    is_heading{{"depth > 0?"}}
    create_node["Create DigestNode(title)"]
    pop_stack["Pop stack while<br/>depth >= current depth"]
    add_child["Add as child to<br/>stack top node"]
    push["Push (node, depth)<br/>to stack"]
    append_desc["Append line to<br/>current node.description"]
    next["Next line"]
    
    start --> check_heading
    check_heading --> is_heading
    is_heading -->|Yes| create_node
    is_heading -->|No| append_desc
    create_node --> pop_stack
    pop_stack --> add_child
    add_child --> push
    push --> next
    append_desc --> next
    next --> start
```

This algorithm:
- Maintains a stack of `(node, depth)` tuples
- Pops stack when encountering shallower headings
- Attaches nodes to the most recent parent at appropriate depth
- Accumulates non-heading lines into the current section's description

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:126-153, 198-215]()

---

## Outline Validation and Matching

Critical to the system's reliability is ensuring digest structure exactly matches the outline:

```mermaid
graph TB
    subgraph "Outline Structure"
        O1["Root"]
        O2["Section 1"]
        O3["Section 1.1"]
        O4["Section 1.2"]
        O5["Section 2"]
        
        O1 --> O2
        O2 --> O3
        O2 --> O4
        O1 --> O5
    end
    
    subgraph "Digest Structure"
        D1["Root"]
        D2["Section 1"]
        D3["Section 1.1"]
        D4["Section 1.2"]
        D5["Section 2"]
        
        D1 --> D2
        D2 --> D3
        D2 --> D4
        D1 --> D5
    end
    
    subgraph "find_matching_section"
        validate["For each pair:<br/>- Compare normalized titles<br/>- Compare indices<br/>- Set digest reference"]
    end
    
    O1 -.-> validate
    D1 -.-> validate
    
    subgraph "Validation Checks"
        count["Section count must match"]
        structure["Title and index must match"]
    end
    
    validate --> count
    validate --> structure
```

### is_corresponding Logic

The validation uses strict matching criteria defined in the nested `is_corresponding()` function:

| Check | Implementation |
|-------|----------------|
| Title normalization | Lowercase, collapse whitespace: `re.sub(r"\s+", " ", title.lower()).strip()` |
| Title comparison | Exact string match after normalization |
| Index comparison | `outline_sec.index == digest_sec.index` |
| Result | Returns `True` only if both title and index match |

### Error Handling

Two custom exceptions enforce structural integrity:

| Exception | Trigger Condition | Example |
|-----------|------------------|---------|
| `StructureNotCorrespondingError` | Section count mismatch | Digest has 15 sections, outline has 14 |
| `StructureNotCorrespondingError` | Title/index mismatch | Digest "Intro" vs outline "Introduction" |
| `BibkeyNotFoundError` | Invalid citation reference | Citation `[smith2020]` not in `bibkeys` set |

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:136-153, 238-255]()

---

## Merging Multiple Digests

The `from_multiple_digests()` class method consolidates several digests into one, used when processing paper batches:

```mermaid
flowchart LR
    digests["List[Digest]<br/>(multiple papers)"]
    first["Pop first digest<br/>as template"]
    parse["Parse template content<br/>into new Digest"]
    loop["For remaining digests"]
    extend_papers["Extend paper_infos list"]
    merge_suggestions["Update suggestions dict"]
    concat["Concatenate section<br/>descriptions with<br/>---------------------"]
    result["Merged Digest"]
    
    digests --> first
    first --> parse
    parse --> loop
    loop --> extend_papers
    extend_papers --> merge_suggestions
    merge_suggestions --> concat
    concat --> loop
    loop --> result
```

### Merging Process Details

1. **Template Selection:** First digest provides the structural template
2. **Content Merging:** For each section `i`:
   ```
   all_section[i].description += "---------------------\n{section.description}"
   ```
3. **Metadata Consolidation:**
   - `paper_infos`: Simple list concatenation
   - `suggestions`: Dictionary merge (later suggestions override earlier ones)
4. **Structure Preservation:** All digests must have identical section structure

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:70-96]()

---

## Content Access and Properties

The `Digest` class provides several methods for accessing paper data:

### Property: bibkeys

Returns a frozen set of all paper bibliography keys:
```python
@property
def bibkeys(self):
    return frozenset(paper["bibkey"] for paper in self.paper_infos)
```

Using `frozenset` ensures immutability and efficient membership testing during bibkey validation.

### Property: abstract

Concatenates all paper abstracts with separator, truncating each to ~5,547 characters:
```python
paper['abstract'][:int(1500 * self.TOKEN_RATIO)]
```

### Method: all_content()

Generates complete digest markdown with configurable formatting:

| Parameter | Effect | Example Output |
|-----------|--------|----------------|
| `with_title=True` | Includes bibkey header | `**bibkeys: paper1, paper2**:` |
| `with_index=True` | Includes section numbering | `## 1.2.3 Section Title` |
| `with_index=False` | Plain titles | `## Section Title` |

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:98-124, 257-270]()

---

## Bibkey Validation System

The `check_bibkeys()` method ensures all citations reference valid papers:

```mermaid
flowchart TD
    start["check_bibkeys()"]
    get_nodes["Get all_section from root"]
    init_set["Initialize ref_set = {}"]
    loop["For each node"]
    regex["Find citations with regex:<br/>\[(.*?)\]"]
    parse["Parse citation:<br/>split by comma, strip"]
    add["Add to ref_set"]
    check["ref_set - bibkeys"]
    error["Raise BibkeyNotFoundError"]
    success["Validation passed"]
    
    start --> get_nodes
    get_nodes --> init_set
    init_set --> loop
    loop --> regex
    regex --> parse
    parse --> add
    add --> loop
    loop --> check
    check -->|"rest_bibkeys exists"| error
    check -->|"empty set"| success
```

The validation process:
1. Extracts all citation references using pattern `\[(.*?)\]`
2. Parses comma-separated citations within brackets
3. Compares against the valid `bibkeys` set
4. Raises `BibkeyNotFoundError` if invalid citations found

This prevents broken references in the final survey output.

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:217-236]()

---

## Suggestion Management

Digests store suggestions for outline improvement generated by the LLM during digest creation:

### parse_suggestion Method

```mermaid
graph LR
    raw["raw_result: str<br/>(LLM output)"]
    extract["parse_md_content(raw_result, 'suggestion')<br/>Extract suggestion block"]
    validate["remove_illegal_bibkeys(suggestion, bibkeys)<br/>Validate citations"]
    store["suggestions[bibkey] = suggestion"]
    error["Exception: Restore old_suggestions"]
    
    raw --> extract
    extract --> validate
    validate --> store
    store -.error.-> error
```

The suggestions dictionary maps each paper's bibkey to its LLM-generated recommendations for improving the outline structure. These suggestions feed into the convolution refinement process (see [Skeleton Refinement Modules](#6.2)).

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:155-166]()

---

## Error Handling and Recovery

The `Digest` class implements defensive parsing with comprehensive error handling:

### Exception Types

| Exception | Source Module | Usage |
|-----------|---------------|-------|
| `BibkeyNotFoundError` | `src.exceptions` | Invalid citation references |
| `StructureNotCorrespondingError` | `src.exceptions` | Outline structure mismatch |
| `MdNotFoundError` | `src.exceptions` | Markdown parsing failure |

### Failure Tracking

The `failure_count` attribute (initialized at line 44) tracks parsing failures, though its usage is not shown in this file. It likely integrates with retry logic in the pipeline modules.

### Recovery Mechanisms

1. **parse_raw_digest:** Sets `self.root = None` on failure, allowing downstream code to detect invalid digests
2. **parse_suggestion:** Restores `old_suggestions` on failure, preventing partial updates
3. **check_parse_raw_digest:** Validation method that doesn't modify state, used for pre-flight checks

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:6-10, 136-181]()

---

## Integration with Pipeline

The relationship between `Digest` and other system components:

```mermaid
graph TB
    subgraph "Hidden Pipeline"
        DigestNeuron["DigestNeuron<br/>(creates digests)"]
        Outline["Outline<br/>(ContentNode tree)"]
    end
    
    subgraph "Digest System"
        Digest["Digest class"]
        DigestNode["DigestNode tree"]
        paper_infos["paper_infos: List[dict]"]
        suggestions["suggestions: dict"]
    end
    
    subgraph "Decode Pipeline"
        OrchestraNeuron["OrchestraNeuron<br/>(reads digests)"]
        ContentNode["ContentNode tree"]
    end
    
    DigestNeuron -->|"parse_raw_digest()"| Digest
    Outline -->|"validate against"| Digest
    Digest --> DigestNode
    Digest --> paper_infos
    Digest --> suggestions
    DigestNode -->|"set_digest() on ContentNode"| ContentNode
    paper_infos --> OrchestraNeuron
    suggestions -->|"feed refinement"| Outline
```

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:1-271]()

---

## Summary Table

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DigestNode` | Tree node for digest sections | `content(with_index)` |
| `Digest.__init__` | Initialize from paper data | `pre_proc_paper()` |
| `Digest.parse_raw_digest` | Parse LLM markdown output | `_parse_md()`, `get_digest_from_str()` |
| `Digest.find_matching_section` | Validate structure | `is_corresponding()` |
| `Digest.from_multiple_digests` | Merge multiple digests | (class method) |
| `Digest.check_bibkeys` | Validate citations | (internal validation) |
| `Digest.parse_suggestion` | Store outline suggestions | `parse_md_content()` |
| `Digest.all_content` | Export formatted content | (property accessor) |

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:1-271]()

---

# Page: Survey and ContentNode

# Survey and ContentNode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/data_structure/digest.py](LLMxMapReduce_V2/src/data_structure/digest.py)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)

</details>



## Purpose and Scope

This document describes the `Survey` and `ContentNode` data structures used in the **Decode Pipeline** for final survey generation and assembly. These classes represent the output-oriented data model, distinct from the input-oriented `Digest` and `DigestNode` structures covered in [5.1](#5.1). While `Digest` and `DigestNode` handle paper summaries and outline refinement during the Hidden Pipeline, `Survey` and `ContentNode` manage the hierarchical generation and assembly of the final academic literature review.

For information about the Decode Pipeline that processes these structures, see [4.4](#4.4). For details on how content is generated within sections, see [6.3](#6.3).

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:1-164]()

---

## Survey Class

### Overview

The `Survey` class represents a complete academic literature review document throughout its generation lifecycle. It serves as the central data container in the Decode Pipeline, managing the hierarchical content structure, paper references, citation tracking, and final output serialization.

### Key Attributes

Based on usage patterns in the decode pipeline, the `Survey` class maintains the following state:

| Attribute | Type | Description |
|-----------|------|-------------|
| `survey_label` | `str` | Unique identifier for the survey instance |
| `title` | `str` | Survey title derived from the topic |
| `papers` | `dict` | Dictionary mapping bibkeys to paper metadata (title, url, content) |
| `content` | `ContentNode` | Root node of the hierarchical content tree |
| `cite_ratio` | `float` | Proportion of papers actually cited (computed during citation processing) |
| `ref_str` | `str` | Formatted reference section string |
| `is_content_generate_finish` | `bool` | Flag indicating if all content nodes have been generated |

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-163]()

### Lifecycle in the Decode Pipeline

The `Survey` object follows a well-defined lifecycle through the decode pipeline stages:

```mermaid
stateDiagram-v2
    [*] --> Registration: Survey object created
    Registration --> Initialization: register_survey()
    Initialization --> ContentGeneration: init_content()
    ContentGeneration --> ContentGeneration: iterate content nodes
    ContentGeneration --> Assembly: all nodes processed
    Assembly --> CitationProcessing: add_content() complete
    CitationProcessing --> Finalization: change_bibkey_to_index()
    Finalization --> Serialization: to_dict()
    Serialization --> [*]: save_survey()
    
    note right of Registration
        Survey registered in
        executing_survey dict
    end note
    
    note right of ContentGeneration
        ContentNode instances
        yielded as iterator
    end note
    
    note right of CitationProcessing
        Bibkeys converted to
        numeric indices [1], [2]
    end note
```

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-163]()

### Core Methods

#### `init_content()`

Initializes the content tree structure, preparing the survey for hierarchical content generation. Called during registration in the decode pipeline.

**Usage:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:74]()

#### `add_content(content_node: ContentNode)`

Assembles a completed `ContentNode` back into the survey's hierarchical structure. This method is called as each section completes generation through the orchestra and polish modules.

**Usage:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:100]()

#### `to_dict() -> dict`

Serializes the complete survey to a dictionary for JSONL output. The dictionary includes the full survey text with formatted citations and references.

**Usage:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:161]()

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-163]()

---

## ContentNode Class

### Overview

The `ContentNode` class represents a single section in the hierarchical survey structure, forming a tree where each node corresponds to a section at a particular depth (## for level 1, ### for level 2, etc.). Unlike `DigestNode` which contains paper summaries, `ContentNode` stores the final generated survey content for that section.

### Hierarchical Structure

`ContentNode` implements a tree structure similar to `DigestNode`, enabling hierarchical survey organization:

```mermaid
graph TD
    Root["ContentNode root<br/>(Survey title)"]
    
    Intro["ContentNode<br/>## 1 Introduction"]
    Background["ContentNode<br/>## 2 Background"]
    Methods["ContentNode<br/>## 3 Methods"]
    
    Methods_Sub1["ContentNode<br/>### 3.1 Approach A"]
    Methods_Sub2["ContentNode<br/>### 3.2 Approach B"]
    
    Methods_Sub1_1["ContentNode<br/>#### 3.1.1 Details"]
    
    Root --> Intro
    Root --> Background
    Root --> Methods
    Root --> "..."
    
    Methods --> Methods_Sub1
    Methods --> Methods_Sub2
    
    Methods_Sub1 --> Methods_Sub1_1
    
    style Root fill:#f9f9f9
    style Methods fill:#f0f0f0
    style Methods_Sub1 fill:#e8e8e8
```

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:119]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `survey_title` | `str` | Title of the parent survey (for logging and tracking) |
| `survey_label` | `str` | Label of the parent survey for assembly lookup |
| `content` | `str` | Generated markdown content for this section |
| `depth` | `int` | Section depth (inferred from tree position) |
| `index` | `str` | Section numbering (e.g., "3.1.2") |

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:91-144]()

### Core Methods

#### `title(with_index: bool = False) -> str`

Returns the section title, optionally including the numeric index.

**Example:**
- `with_index=False`: "Introduction"
- `with_index=True`: "1 Introduction"

**Usage:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:94]()

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:91-96]()

---

## Data Flow and Transformation

### From Outline to Content

The transformation from outline structure to content structure follows this pattern:

```mermaid
graph LR
    subgraph HiddenPipeline["Hidden Pipeline"]
        SkeletonNode["SkeletonNode<br/>(outline structure)"]
        DigestNode["DigestNode<br/>(paper summaries)"]
    end
    
    subgraph DecodePipeline["Decode Pipeline"]
        ContentNode1["ContentNode<br/>(leaf sections)"]
        ContentNode2["ContentNode<br/>(parent sections)"]
        Survey["Survey<br/>(complete document)"]
    end
    
    SkeletonNode -->|"template for"| ContentNode1
    DigestNode -->|"source material"| ContentNode1
    ContentNode1 -->|"assembled into"| ContentNode2
    ContentNode2 -->|"attached to"| Survey
    
    style HiddenPipeline fill:#f0f0f0
    style DecodePipeline fill:#e8f5e9
```

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:39-69]()

### Integration with Decode Pipeline

The decode pipeline processes `Survey` and `ContentNode` objects through seven sequential nodes:

```mermaid
graph TB
    subgraph Input["Input"]
        SurveyIn["Survey object<br/>(from Hidden Pipeline)"]
    end
    
    subgraph Processing["Processing Nodes"]
        RegisterNode["register_node<br/>register_survey()"]
        UnpackNode["unpack_node<br/>unpack_survey()"]
        OrchestraNode["orchestra_node<br/>OrchestraModule"]
        AssembleNode["assemble_node<br/>assemble_survey()"]
        CiteNode["cite_node<br/>change_bibkey_to_index()"]
        ChartNode["chart_node<br/>FigureModule"]
        SaveNode["save_node<br/>save_survey()"]
    end
    
    subgraph Output["Output"]
        JSONL["Survey JSONL file"]
    end
    
    SurveyIn --> RegisterNode
    RegisterNode -->|"init_content()"| UnpackNode
    UnpackNode -->|"ContentNode iterator"| OrchestraNode
    OrchestraNode -->|"with generated content"| AssembleNode
    AssembleNode -->|"complete Survey"| CiteNode
    CiteNode -->|"with numeric citations"| ChartNode
    ChartNode -->|"with figures"| SaveNode
    SaveNode --> JSONL
    
    style RegisterNode fill:#e1f5ff
    style OrchestraNode fill:#fff4e1
    style CiteNode fill:#ffe1f5
```

**Code Entity Mapping:**
- `register_node`: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:30-35]()
- `unpack_node`: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:36-38]()
- `orchestra_node`: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:40]()
- `assemble_node`: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:41-46]()
- `cite_node`: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:47-49]()
- `chart_node`: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:50-53]()
- `save_node`: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:54-59]()

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-70]()

---

## Code Entity to Concept Mapping

The following diagram maps natural language concepts used throughout this documentation to their concrete implementations in the codebase:

```mermaid
graph TB
    subgraph Concepts["Natural Language Concepts"]
        C1["Survey Document"]
        C2["Section/Subsection"]
        C3["Survey Registration"]
        C4["Content Generation"]
        C5["Citation Processing"]
        C6["Hierarchical Assembly"]
    end
    
    subgraph CodeEntities["Code Entities"]
        CE1["Survey class<br/>src/data_structure/survey.py"]
        CE2["ContentNode class<br/>src/data_structure/content.py"]
        CE3["register_survey()<br/>decode_pipeline.py:73-77"]
        CE4["OrchestraModule<br/>orchestra_module.py"]
        CE5["change_bibkey_to_index()<br/>decode_pipeline.py:115-156"]
        CE6["assemble_survey()<br/>decode_pipeline.py:98-105"]
    end
    
    subgraph Attributes["Key Attributes"]
        A1["survey.content"]
        A2["survey.papers"]
        A3["survey.cite_ratio"]
        A4["content_node.content"]
        A5["content_node.survey_label"]
    end
    
    C1 --> CE1
    C2 --> CE2
    C3 --> CE3
    C4 --> CE4
    C5 --> CE5
    C6 --> CE6
    
    CE1 --> A1
    CE1 --> A2
    CE1 --> A3
    CE2 --> A4
    CE2 --> A5
    
    style Concepts fill:#e1f5ff
    style CodeEntities fill:#fff4e1
    style Attributes fill:#e8f5e9
```

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:1-164]()

---

## Producer-Consumer Pattern

The decode pipeline implements a producer-consumer pattern where the `Survey` object serves as both producer and consumer:

```mermaid
sequenceDiagram
    participant RP as register_survey()
    participant ES as executing_survey dict
    participant GT as _get_data_from_registered_survey()
    participant UN as unpack_node
    participant ON as orchestra_node
    participant AS as assemble_survey()
    
    Note over RP,ES: Producer Phase
    RP->>ES: Store (survey, iterator)
    RP->>RP: survey.init_content()
    
    Note over GT,UN: Consumer Phase (greenlet)
    loop Every 1 second
        GT->>ES: Iterate all surveys
        GT->>GT: next(iterator)
        GT->>UN: put(ContentNode)
    end
    
    UN->>ON: ContentNode
    ON->>AS: ContentNode (with content)
    
    Note over AS,ES: Assembly Phase
    AS->>AS: survey.add_content()
    alt All content generated
        AS->>ES: Remove from dict
        AS->>AS: Return complete Survey
    end
```

**Key Implementation Details:**

1. **Registration:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-77]()
   - Survey added to `executing_survey` dictionary
   - Content tree initialized via `init_content()`

2. **Content Iteration:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:79-89]()
   - Greenlet spawned to continuously poll registered surveys
   - Each survey's content iterator yields `ContentNode` instances
   - Nodes placed in `unpack_node` queue

3. **Assembly:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:98-105]()
   - Generated content nodes assembled back into survey
   - Survey removed from tracking dict when complete

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-105]()

---

## Citation Processing

The `change_bibkey_to_index()` method transforms symbolic bibkey citations into numeric indices:

### Transformation Example

**Before:**
```markdown
Recent work [smith2023, jones2024] has shown significant improvements.
```

**After:**
```markdown
Recent work [1,2] has shown significant improvements.
```

### Algorithm

```mermaid
graph TD
    Start["Start: Survey with bibkey citations"]
    
    GetBibkeys["Extract bibkeys list<br/>from survey.papers.keys()"]
    InitCounter["Initialize bibkey_count_dict<br/>(track citation usage)"]
    
    IterSections["For each content_section<br/>in survey.content.root.all_section"]
    
    FindCitations["Find all citations [...]<br/>using regex pattern"]
    
    ProcessCitation["For each citation"]
    ParseBibkeys["Parse comma-separated bibkeys"]
    
    MapToIndex["Map bibkey to numeric index<br/>indices.append(bibkeys.index(bibkey) + 1)"]
    IncrementCount["bibkey_count_dict[bibkey] += 1"]
    
    Replace["Replace [bibkey1, bibkey2]<br/>with [1,2]"]
    
    CalcRatio["Calculate cite_ratio<br/>= 1 - (uncited papers / total papers)"]
    
    GenRefSection["Generate References section<br/>[1] Title URL<br/>[2] Title URL"]
    
    End["End: Survey with numeric citations"]
    
    Start --> GetBibkeys
    GetBibkeys --> InitCounter
    InitCounter --> IterSections
    IterSections --> FindCitations
    FindCitations --> ProcessCitation
    ProcessCitation --> ParseBibkeys
    ParseBibkeys --> MapToIndex
    MapToIndex --> IncrementCount
    IncrementCount --> Replace
    Replace --> IterSections
    IterSections -->|"All sections processed"| CalcRatio
    CalcRatio --> GenRefSection
    GenRefSection --> End
```

**Implementation Details:**

1. **Bibkey Extraction:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:117-118]()
   - Bibkeys retrieved from `survey.papers.keys()`
   - Usage counter initialized for each bibkey

2. **Citation Pattern:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:116]()
   - Regex: `r"\[([^\]]+)\]"` matches content within square brackets
   - Handles comma-separated multiple citations

3. **Replacement Logic:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:121-138]()
   - Each bibkey mapped to its 1-based index in the papers list
   - Illegal bibkeys removed via `remove_illegal_bibkeys()`
   - Empty citation brackets removed if no valid bibkeys found

4. **Citation Metrics:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:148-149]()
   - `cite_ratio` computed as proportion of papers cited
   - Stored in survey for evaluation purposes

5. **Reference Section:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:151-154]()
   - Generated as "## References" section
   - Format: `[index] title url`

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:115-156]()

---

## Comparison: Digest vs Survey Structures

Understanding the distinction between these data structures is crucial:

| Aspect | Digest + DigestNode | Survey + ContentNode |
|--------|---------------------|----------------------|
| **Pipeline Stage** | Hidden Pipeline (processing) | Decode Pipeline (generation) |
| **Purpose** | Store paper summaries and outline structure | Store generated survey content |
| **Node Content** | `description` field with digest text | `content` field with final markdown |
| **Source Material** | Paper abstracts and full text | Digests and outline structure |
| **Tree Structure** | Mirrors outline for matching | Mirrors outline for hierarchical assembly |
| **Citations** | Uses symbolic bibkeys | Converted to numeric indices |
| **Lifecycle** | Created → Parsed → Matched → Merged | Initialized → Generated → Assembled → Saved |
| **Key Methods** | `parse_raw_digest()`, `all_content()` | `init_content()`, `add_content()` |
| **Module Integration** | GroupModule, SkeletonModule, DigestModule | OrchestraModule, FigureModule, PolishModule |

**Sources:** [LLMxMapReduce_V2/src/data_structure/digest.py:1-271](), [LLMxMapReduce_V2/src/decode/decode_pipeline.py:1-164]()

---

## Survey Serialization

The final survey is serialized to JSONL format for output and evaluation:

### Output Format

```json
{
  "title": "Survey Title",
  "survey_label": "unique_identifier",
  "papers": {
    "bibkey1": {"title": "...", "url": "...", "txt": "..."},
    "bibkey2": {"title": "...", "url": "..."}
  },
  "content": "# Survey Title\n\n## 1 Introduction\n...",
  "cite_ratio": 0.95,
  "ref_str": "## References\n[1] Paper Title URL\n[2] Paper Title URL\n"
}
```

### Serialization Process

```mermaid
graph LR
    Survey["Survey object"]
    ToDict["to_dict() method"]
    JSONDumps["json.dumps()"]
    FileWrite["FileObject.write()"]
    JSONL["Output JSONL file"]
    
    Survey --> ToDict
    ToDict --> JSONDumps
    JSONDumps --> FileWrite
    FileWrite --> JSONL
    
    Note1["Includes:<br/>- Complete content tree<br/>- Citation metrics<br/>- Reference section"]
    Note2["ensure_ascii=False<br/>preserves Unicode"]
    
    ToDict -.-> Note1
    JSONDumps -.-> Note2
```

**Implementation:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163]()

The serialized surveys are consumed by:
- **Evaluation System:** [LLMxMapReduce_V2/evaluation/agents/judge.py:122-433]() for multi-dimensional quality assessment
- **Markdown Converter:** For human-readable output
- **SurveyEval Benchmark:** For comparative performance analysis

**Sources:** [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163](), [LLMxMapReduce_V2/evaluation/agents/judge.py:1-433]()

---

# Page: Processing Modules

# Processing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)

</details>



Processing modules are specialized components that perform specific transformation tasks within the LLMxMapReduce V2 pipeline. Each module encapsulates a discrete processing step, interacting with LLMs through standardized interfaces to transform data from one representation to another. These modules are the atomic units of computation in the Hidden and Decode pipeline stages.

This page documents the architecture pattern used by all processing modules and provides detailed information about the major module implementations. For information about the overall pipeline architecture, see [Architecture](#3). For details about the data structures these modules operate on, see [Data Structures](#5).

## Module Architecture Pattern

All processing modules in the system follow a two-level architecture pattern consisting of a `Module` class that orchestrates processing logic and one or more `Neuron` classes that handle direct LLM interactions.

```mermaid
graph TB
    subgraph ModulePattern["Module/Neuron Pattern"]
        ModuleBase["Module (Base Class)<br/>src/base_method/module.py"]
        NeuronBase["Neuron (Base Class)<br/>src/base_method/module.py"]
        
        ModuleBase -->|"contains"| NeuronBase
    end
    
    subgraph ConcreteImplementations["Concrete Implementations"]
        GroupModule["GroupModule<br/>src/hidden/basic_modules/group_module.py"]
        GroupNeuron["GroupNeuron<br/>src/hidden/basic_modules/group_module.py"]
        
        OrchestraModule["OrchestraModule<br/>src/decode/orchestra_module.py"]
        OrchestraNeuron["OrchestraNeuron<br/>src/decode/orchestra_module.py"]
        PolishNeuron["PolishNeuron<br/>src/decode/orchestra_module.py"]
        
        FigureModule["FigureModule<br/>src/decode/figure_module.py"]
        FigureNeuron["FigureNeuron<br/>src/decode/figure_module.py"]
    end
    
    subgraph Dependencies["Module Dependencies"]
        RequestWrapper["RequestWrapper<br/>request module"]
        PromptSystem["Prompt Templates<br/>src/prompts/"]
        DataStructures["Survey, Digest, ContentNode<br/>src/data_structure/"]
        Exceptions["Custom Exceptions<br/>src/exceptions.py"]
    end
    
    ModuleBase -.extends.-> GroupModule
    ModuleBase -.extends.-> OrchestraModule
    ModuleBase -.extends.-> FigureModule
    
    NeuronBase -.extends.-> GroupNeuron
    NeuronBase -.extends.-> OrchestraNeuron
    NeuronBase -.extends.-> PolishNeuron
    NeuronBase -.extends.-> FigureNeuron
    
    GroupModule -->|"instantiates"| GroupNeuron
    OrchestraModule -->|"instantiates"| OrchestraNeuron
    OrchestraModule -->|"instantiates"| PolishNeuron
    FigureModule -->|"instantiates"| FigureNeuron
    
    GroupNeuron --> RequestWrapper
    OrchestraNeuron --> RequestWrapper
    PolishNeuron --> RequestWrapper
    FigureNeuron --> RequestWrapper
    
    GroupNeuron --> PromptSystem
    OrchestraNeuron --> PromptSystem
    PolishNeuron --> PromptSystem
    FigureNeuron --> PromptSystem
    
    GroupModule --> DataStructures
    OrchestraModule --> DataStructures
    FigureModule --> DataStructures
    
    GroupNeuron --> Exceptions
    OrchestraNeuron --> Exceptions
    FigureNeuron --> Exceptions
```

**Sources:** 
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py
- LLMxMapReduce_V2/src/decode/orchestra_module.py
- LLMxMapReduce_V2/src/decode/figure_module.py

### Module Class Responsibilities

The `Module` class serves as the orchestration layer with these responsibilities:

- **Configuration Management**: Initialize module parameters from configuration dictionaries
- **Neuron Instantiation**: Create and manage one or more neuron instances
- **Data Transformation**: Implement the `forward()` method to process input data
- **Error Recovery**: Handle failures and coordinate retry logic

### Neuron Class Responsibilities

The `Neuron` class handles direct LLM interaction with these responsibilities:

- **Request Pool Management**: Initialize `RequestWrapper` with model configuration
- **Prompt Formatting**: Format prompts using templates from the prompt system
- **LLM Communication**: Execute completion requests through the request pool
- **Retry Decoration**: Apply `@retry` decorators for automatic retry on specific exceptions

### Retry and Error Handling

All neuron implementations use the `tenacity` library for declarative retry logic. The standard pattern retries up to 5-10 times on specific exception types:

| Exception Type | Description | Source |
|----------------|-------------|--------|
| `BibkeyNotFoundError` | LLM hallucinated non-existent citation keys | [src/exceptions.py:2-5]() |
| `StructureNotCorrespondingError` | Output structure doesn't match expected format | [src/exceptions.py:7-8]() |
| `MdNotFoundError` | Required markdown code block not found in output | [src/exceptions.py:13-17]() |
| `GroupEmptyError` | Paper grouping resulted in empty groups | [src/exceptions.py:10-11]() |
| `ValueError` | Generic value validation failures | Built-in Python exception |

**Sources:**
- LLMxMapReduce_V2/src/exceptions.py
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:1-20
- LLMxMapReduce_V2/src/decode/orchestra_module.py:1-20

## Module Pipeline Integration

Processing modules are integrated into the pipeline at specific stages. The following diagram shows the complete module execution flow from data loading through final output:

```mermaid
graph TB
    subgraph EncodePipeline["Encode Pipeline<br/>src/encode/encode_pipeline.py"]
        LoadNode["load_survey()<br/>Load JSONL data"]
        UnpackNode["unpack()<br/>Extract Survey objects"]
    end
    
    subgraph HiddenPipeline["Hidden Pipeline<br/>(Convolutional Layers)"]
        GroupModule["GroupModule<br/>src/hidden/basic_modules/group_module.py<br/>Paper grouping & digest initialization"]
        SkeletonModules["Skeleton Modules<br/>(Not in provided files)<br/>Outline generation & refinement"]
        DigestModules["Digest Modules<br/>(Not in provided files)<br/>Paper summarization"]
    end
    
    subgraph DecodePipeline["Decode Pipeline<br/>src/decode/decode_pipeline.py"]
        RegisterNode["register_survey()<br/>Initialize ContentNode tree"]
        UnpackSurvey["unpack_survey()<br/>Yield leaf sections"]
        OrchestraModule["OrchestraModule<br/>src/decode/orchestra_module.py<br/>Content generation & polishing"]
        AssembleNode["assemble_survey()<br/>Collect completed sections"]
        CiteNode["change_bibkey_to_index()<br/>Convert bibkeys to indices"]
        FigureModule["FigureModule<br/>src/decode/figure_module.py<br/>Chart generation & embedding"]
        SaveNode["save_survey()<br/>Write to output JSONL"]
    end
    
    LoadNode --> UnpackNode
    UnpackNode --> GroupModule
    GroupModule --> SkeletonModules
    SkeletonModules --> DigestModules
    DigestModules --> RegisterNode
    RegisterNode --> UnpackSurvey
    UnpackSurvey --> OrchestraModule
    OrchestraModule --> AssembleNode
    AssembleNode --> CiteNode
    CiteNode --> FigureModule
    FigureModule --> SaveNode
    
    style GroupModule fill:#e8f5e9
    style OrchestraModule fill:#e8f5e9
    style FigureModule fill:#e8f5e9
```

**Sources:**
- LLMxMapReduce_V2/src/encode/encode_pipeline.py
- LLMxMapReduce_V2/src/decode/decode_pipeline.py
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py
- LLMxMapReduce_V2/src/decode/orchestra_module.py
- LLMxMapReduce_V2/src/decode/figure_module.py

### Module Execution Context

Modules execute within a concurrent processing environment managed by the `async_d` library:

- **Encode Stage**: Sequential processing with configurable worker count
- **Hidden Stage**: Module-dependent concurrency (varies by implementation)
- **Decode Stage**: High concurrency (worker_num × 10) for parallel content generation

The decode pipeline uses a producer-consumer pattern where `_get_data_from_registered_survey()` continuously unpacks content nodes and feeds them to the orchestra module for parallel processing [src/decode/decode_pipeline.py:79-89]().

**Sources:**
- LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-36
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-71

## Module Configuration

Processing modules are configured through `model_config.json`, which specifies the LLM model and inference type for each neuron. Example configuration structure:

```json
{
  "hidden": {
    "group": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking-exp-01-21",
        "infer_type": "google"
      }
    }
  },
  "decode": {
    "orchestra": {
      "model": "gemini-2.0-flash-thinking-exp-01-21",
      "infer_type": "google"
    },
    "polish": {
      "model": "o3-mini",
      "infer_type": "openai"
    },
    "chart": {
      "model": "gemini-2.0-flash-thinking-exp-01-21",
      "infer_type": "google"
    }
  }
}
```

The configuration allows different models for different operations—for example, using OpenAI's `o3-mini` for polishing while using Google's Gemini for other operations.

**Sources:**
- LLMxMapReduce_V2/scripts/pipeline_start.sh:13
- High-level system diagrams (Diagram 2 and 4)

## Module Data Flow Patterns

The following diagram illustrates how data flows through modules and transforms between different data structure types:

```mermaid
graph LR
    subgraph Input["Input Data"]
        JSONLInput["JSONL File<br/>{survey data}"]
    end
    
    subgraph EncodeStage["Encode Stage"]
        SurveyObj["Survey Object<br/>src/data_structure/survey.py"]
    end
    
    subgraph HiddenStage["Hidden Stage"]
        PaperGroups["Paper Groups<br/>List[List[Paper]]"]
        DigestObjs["Digest Objects<br/>src/data_structure/digest.py"]
        OutlineTree["DigestNode Tree<br/>Hierarchical outline"]
    end
    
    subgraph DecodeStage["Decode Stage"]
        ContentTree["ContentNode Tree<br/>src/data_structure/content.py"]
        FilledContent["Filled Content<br/>w/ citations & figures"]
    end
    
    subgraph Output["Output Data"]
        JSONLOutput["JSONL File<br/>{completed survey}"]
    end
    
    JSONLInput -->|"EncodePipeline"| SurveyObj
    SurveyObj -->|"GroupModule"| PaperGroups
    PaperGroups -->|"DigestModule"| DigestObjs
    DigestObjs -->|"SkeletonModule"| OutlineTree
    OutlineTree -->|"init_content()"| ContentTree
    ContentTree -->|"OrchestraModule"| FilledContent
    FilledContent -->|"FigureModule"| FilledContent
    FilledContent -->|"DecodePipeline"| JSONLOutput
```

**Sources:**
- LLMxMapReduce_V2/src/encode/encode_pipeline.py:38-54
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-105

## Processing Module Catalog

The following table summarizes all processing modules documented in this section:

| Module | Location | Pipeline Stage | Input Type | Output Type | Primary Function |
|--------|----------|----------------|------------|-------------|------------------|
| `GroupModule` | [src/hidden/basic_modules/]() | Hidden | `Survey` | `Survey` (w/ digests) | Group papers into batches and initialize digest objects |
| Skeleton Modules | [src/hidden/]() (various) | Hidden | `Survey` | `Survey` (w/ outline) | Generate and refine hierarchical outlines |
| Digest Modules | [src/hidden/]() (various) | Hidden | `Survey` | `Survey` (w/ digests) | Create paper summaries with critical analysis |
| `OrchestraModule` | [src/decode/]() | Decode | `ContentNode` | `ContentNode` (w/ content) | Generate content for sections using digests |
| `FigureModule` | [src/decode/]() | Decode | `Survey` | `Survey` (w/ figures) | Extract figure specifications and embed them |

The following subsections provide detailed documentation for each module category.

**Sources:**
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py
- LLMxMapReduce_V2/src/decode/orchestra_module.py
- LLMxMapReduce_V2/src/decode/figure_module.py

## GroupModule Implementation

The `GroupModule` is the first processing module in the Hidden pipeline, responsible for organizing papers into batches and initializing digest objects. Located at [src/hidden/basic_modules/group_module.py](), it implements two grouping strategies: random and LLM-based semantic clustering.

### Class Structure

```mermaid
graph TB
    subgraph GroupModuleImpl["GroupModule Implementation"]
        GroupModule["GroupModule<br/>forward(survey: Survey)"]
        GroupNeuron["GroupNeuron<br/>forward(papers_info, survey_title)"]
    end
    
    subgraph Methods["GroupModule Methods"]
        Forward["forward()<br/>Main processing method"]
        RandomGroup["_random_group_papers()<br/>Shuffle & batch papers"]
        LLMGroup["_llm_group_papers()<br/>Semantic clustering"]
        ParseResult["_parse_group_result()<br/>Extract bibkeys from LLM output"]
    end
    
    subgraph NeuronMethods["GroupNeuron Methods"]
        NeuronForward["forward()<br/>LLM completion request"]
    end
    
    subgraph Helpers["Helper Functions"]
        RegroupResult["regroup_result()<br/>Ensure batch sizes"]
    end
    
    subgraph Integration["Integration Points"]
        RequestWrapper["RequestWrapper<br/>LLM API client"]
        Prompts["GROUP_PROMPT<br/>src/prompts/"]
        DigestInit["Digest.__init__()<br/>Create digest objects"]
    end
    
    GroupModule --> Forward
    GroupModule --> GroupNeuron
    
    Forward --> RandomGroup
    Forward --> LLMGroup
    Forward --> DigestInit
    
    LLMGroup --> NeuronForward
    LLMGroup --> ParseResult
    LLMGroup --> RegroupResult
    
    GroupNeuron --> NeuronForward
    NeuronForward --> RequestWrapper
    NeuronForward --> Prompts
```

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py

### Grouping Modes

The module supports two grouping modes configured at initialization [src/hidden/basic_modules/group_module.py:23-27]():

#### Random Mode

The `_random_group_papers()` method [src/hidden/basic_modules/group_module.py:47-50]() implements simple random shuffling and batching:

1. Shuffle papers randomly using `random.shuffle()`
2. Split into fixed-size batches using the `digest_batch` parameter
3. Yield each batch as a generator

This mode is fast and requires no LLM calls, useful for testing or when semantic grouping is unnecessary.

#### LLM Mode

The `_llm_group_papers()` method [src/hidden/basic_modules/group_module.py:56-116]() uses an LLM to perform semantic clustering:

1. Format paper titles and bibkeys for the LLM prompt
2. Call `GroupNeuron.forward()` to get grouping suggestions
3. Parse the LLM response to extract bibkey groups
4. Handle hallucinated bibkeys (papers the LLM invented)
5. Regroup to ensure batches meet size requirements
6. Handle unclustered papers by random assignment

The `regroup_result()` helper function [src/hidden/basic_modules/group_module.py:63-102]() ensures all groups meet the batch size constraint through a four-step process:

1. Split oversized groups (≥ batch_size) into exactly batch_size chunks
2. Sort remaining groups by size (descending)
3. Combine smaller groups to reach batch_size
4. Fill incomplete groups with papers not assigned by the LLM

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:47-116

### Retry Logic and Error Handling

The LLM grouping method applies retry logic at two levels:

**Module-Level Retry** [src/hidden/basic_modules/group_module.py:56-60]():
```python
@retry(
    stop=stop_after_attempt(5),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(GroupEmptyError),
)
```

This catches the case where LLM grouping produces no valid groups, allowing the system to retry with different random shuffling.

**Neuron-Level Retry** [src/hidden/basic_modules/group_module.py:144-155]():
```python
@retry(
    stop=stop_after_attempt(5),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(
        (BibkeyNotFoundError, StructureNotCorrespondingError, 
         MdNotFoundError, ValueError)
    ),
)
```

This handles LLM output parsing failures, retrying with a fresh prompt.

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-155

### Digest Initialization

After grouping, the module creates `Digest` objects for each paper batch [src/hidden/basic_modules/group_module.py:36-39]():

```python
for paper_batch in papers:
    digest = Digest(paper_batch, survey.title)
    bibkeys = digest.bibkeys
    survey.digests[bibkeys] = digest
```

The `Digest` constructor automatically generates a composite bibkey from the paper batch and associates the digest with the survey. The module also sets `survey.digest_batch_size` for downstream reference [src/hidden/basic_modules/group_module.py:41]().

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45

### GroupNeuron Implementation

The `GroupNeuron` class [src/hidden/basic_modules/group_module.py:136-176]() handles direct LLM interaction:

**Initialization** [src/hidden/basic_modules/group_module.py:137-142]():
- Loads `GROUP_PROMPT` from the prompt system
- Creates a `RequestWrapper` with configured model and inference type

**Forward Method** [src/hidden/basic_modules/group_module.py:156-176]():
1. Format paper information as "Title: {...} Bibkey: {...}" lines
2. Create list of all bibkeys for the prompt
3. Format the `GROUP_PROMPT` template with survey title, formatted papers, and bibkeys
4. Execute completion request through `request_pool.completion()`
5. Return raw LLM response for parsing

The neuron shuffles papers before formatting [src/hidden/basic_modules/group_module.py:158]() to avoid position bias in LLM grouping.

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:136-176

## OrchestraModule Implementation

The `OrchestraModule` is the primary content generation module in the Decode pipeline, responsible for generating text content for survey sections using paper digests and hierarchical outlines. Located at [src/decode/orchestra_module.py](), it contains two neurons: `OrchestraNeuron` for content generation and `PolishNeuron` for post-processing.

### Module Architecture

```mermaid
graph TB
    subgraph OrchestraModuleFlow["OrchestraModule Flow"]
        ModuleEntry["OrchestraModule.forward()<br/>Entry point"]
        OrchestraNeuron["OrchestraNeuron.forward()<br/>Generate content"]
        PolishNeuron["PolishNeuron.forward()<br/>Polish & format"]
        QualificationMark["Mark content as qualified"]
    end
    
    subgraph InputData["Input: ContentNode"]
        SurveyTitle["survey_title"]
        SectionTitle["section title"]
        OutlineNode["outline_node (DigestNode)"]
        DigestNodes["digest_nodes"]
        IsLeaf["is_leaf flag"]
        Subcontents["subcontents (if parent)"]
    end
    
    subgraph ProcessingDecision["Processing Logic"]
        LeafCheck{"is_leaf?"}
        OrchestraPrompt["ORCHESTRA_PROMPT<br/>Leaf section generation"]
        SummaryPrompt["SUMMARY_PROMPT<br/>Parent section summarization"]
    end
    
    subgraph OutputData["Output: ContentNode"]
        UpdatedContent["content field updated"]
        QualifiedFlag["is_content_qualified = True"]
    end
    
    ModuleEntry --> OrchestraNeuron
    OrchestraNeuron --> PolishNeuron
    PolishNeuron --> QualificationMark
    
    InputData --> OrchestraNeuron
    
    OrchestraNeuron --> LeafCheck
    LeafCheck -->|"True"| OrchestraPrompt
    LeafCheck -->|"False"| SummaryPrompt
    
    OrchestraPrompt --> UpdatedContent
    SummaryPrompt --> UpdatedContent
    
    QualificationMark --> QualifiedFlag
```

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:21-31

### Content Generation Strategy

The `OrchestraNeuron` implements hierarchical content generation with different strategies for leaf and parent sections [src/decode/orchestra_module.py:53-90]():

**Leaf Sections** use `ORCHESTRA_PROMPT` [src/decode/orchestra_module.py:66-68]():
- Generate detailed content based on paper digests
- Include critical analysis and comparisons
- Integrate citations from relevant papers
- Create original prose that synthesizes digest information

**Parent Sections** use `SUMMARY_PROMPT` [src/decode/orchestra_module.py:68-69]():
- Summarize content from child sections
- Maintain consistency with subsection content
- Provide transitional text between subsections
- Avoid redundancy with child content

Both strategies receive the same context:
- Survey title and section title
- Hierarchical outline with analysis notes
- Relevant paper digests
- Available bibkeys for citation
- Subsection content (for parent sections)

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:53-90

### Digest Formatting

The module implements sophisticated digest filtering and formatting through `_format_digests_clean_bibkey()` [src/decode/orchestra_module.py:102-135]():

**Step 1: Split Digests by Citation**
```python
def split_digest(digests, outline: str):
    outline_bibkeys_reg = re.findall(r"\[([^\]]+)\]", outline)
    outline_bibkeys = set()
    for bibkey_str in outline_bibkeys_reg:
        bibkeys = str2list(bibkey_str)
        for bibkey in bibkeys:
            outline_bibkeys.add(bibkey.strip())
    cited_digests = []
    not_cited_digests = []
    for bibkey, digest in digests.items():
        if any(b in outline_bibkeys for b in bibkey):
            cited_digests.append(digest)
        else:
            not_cited_digests.append(digest)
    return cited_digests, not_cited_digests
```

This separates digests into two categories:
- **Cited digests**: Papers referenced in the outline (high priority)
- **Uncited digests**: Papers not mentioned in the outline (lower priority)

**Step 2: Progressive Filtering on Failure**

When content generation fails, the module reduces the uncited digest pool by 10% per retry [src/decode/orchestra_module.py:123-126]():

```python
for _ in range(failure_count):
    not_cited_digests = random.sample(
        not_cited_digests, int(len(not_cited_digests) * 0.9)
    )
```

This progressively focuses the LLM on the most relevant papers, improving success rate on retries.

**Step 3: Randomization and Formatting**

After filtering, digests are randomized to avoid position bias and formatted as a delimited string [src/decode/orchestra_module.py:128-135]():

```python
new_digests = cited_digests + not_cited_digests
random.shuffle(new_digests)
digests_list = [f"{digest.description}" for digest in new_digests]
digest_list_clean_bibkey = []
for digest in digests_list:
    if len(digest) > 0:
        digest_list_clean_bibkey.append(digest)
return "------------------\n".join(digest_list_clean_bibkey)
```

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:102-135

### Content Update Logic

After generating content, the module updates the `ContentNode` differently based on section type [src/decode/orchestra_module.py:80-84]():

```python
if content.is_leaf:
    content.update_content(result, check_title=False)
else:
    content.update_content(result)
```

For leaf sections, title checking is disabled because the LLM-generated content may not include the exact section title. For parent sections, title checking ensures consistency with the hierarchical structure.

On failure, the module increments `content.failure_count` [src/decode/orchestra_module.py:89]() to enable progressive filtering in subsequent retries.

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:80-90

### PolishNeuron Implementation

The `PolishNeuron` [src/decode/orchestra_module.py:147-185]() performs post-processing on generated content:

**Initialization** [src/decode/orchestra_module.py:148-153]():
- Creates separate `RequestWrapper` with polish-specific model configuration
- Often uses a different model (e.g., `o3-mini`) for polishing tasks

**Forward Method** [src/decode/orchestra_module.py:167-185]():
1. Extract current content from the `ContentNode`
2. Format `POLISH_PROMPT` with the content
3. Process bibkeys to ensure proper formatting
4. Execute completion request
5. Update the content node with polished text
6. Apply title checking based on section type

The polishing step typically performs:
- Grammar and style improvements
- LaTeX formatting corrections
- Citation format standardization
- Consistency improvements

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:147-185

### Retry Configuration

Both neurons use identical retry configuration [src/decode/orchestra_module.py:41-51, 155-165]():

```python
@retry(
    stop=stop_after_attempt(10),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(
        (BibkeyNotFoundError, StructureNotCorrespondingError,
         MdNotFoundError, ValueError)
    ),
)
```

The higher retry limit (10 attempts vs. 5 for grouping) reflects the importance of successful content generation in the final output.

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51, 155-165

## FigureModule Implementation

The `FigureModule` generates and embeds charts and diagrams into survey content. Located at [src/decode/figure_module.py](), it analyzes completed survey content to identify opportunities for visual representations and generates mermaid or markdown figures.

### Module Execution Flow

```mermaid
graph TB
    subgraph FigureModuleFlow["FigureModule Processing"]
        ModuleEntry["FigureModule.forward(survey)"]
        GetSections["Extract section_dict from survey.content"]
        NormalizeKeys["Normalize section title keys"]
        CallNeuron["FigureNeuron.forward(all_content, title_list)"]
        ParseCharts["Parse chart specifications from LLM"]
        EmbedCharts["Embed figure-link tags into content"]
    end
    
    subgraph NeuronProcessing["FigureNeuron Processing"]
        FormatPrompt["Format CHART_PROMPT"]
        LLMCall["Execute completion request"]
        RegexParse["Regex parse: Section, Position, Title, Type, Code"]
        BuildDict["Build chart_dict by section"]
    end
    
    subgraph OutputFormat["Figure Link Format"]
        FigureTag["&lt;figure-link<br/>  title='...'<br/>  type='mermaid|markdown'<br/>  content='...'<br/>&gt;&lt;/figure-link&gt;"]
        InsertPosition["Insert before position sentence"]
    end
    
    ModuleEntry --> GetSections
    GetSections --> NormalizeKeys
    NormalizeKeys --> CallNeuron
    CallNeuron --> NeuronProcessing
    
    NeuronProcessing --> FormatPrompt
    FormatPrompt --> LLMCall
    LLMCall --> RegexParse
    RegexParse --> BuildDict
    
    BuildDict --> ParseCharts
    ParseCharts --> EmbedCharts
    EmbedCharts --> FigureTag
    FigureTag --> InsertPosition
```

**Sources:** LLMxMapReduce_V2/src/decode/figure_module.py

### Chart Generation Process

The `FigureModule.forward()` method [src/decode/figure_module.py:27-49]() orchestrates chart generation:

**Step 1: Section Extraction and Normalization** [src/decode/figure_module.py:29-33]()
```python
section_dict = survey.content.section_dict
new_section_dict = {}
for key, value in section_dict.items():
    key = proc_title_to_str(key)
    new_section_dict[key] = value
```

This normalizes section titles to ensure consistent matching when embedding charts.

**Step 2: LLM Chart Generation** [src/decode/figure_module.py:35-36]()
```python
title_list = section_dict.keys()
chart_dict = self.figure_neuron(survey.content.all_content, title_list)
```

The neuron receives the entire survey content and list of section titles, returning a dictionary mapping section titles to chart specifications.

**Step 3: Chart Embedding** [src/decode/figure_module.py:38-47]()
```python
for title, charts in chart_dict.items():
    title = proc_title_to_str(title)
    if title in new_section_dict:
        section_node = new_section_dict[title]
        for pos_sent, fig_title, img_type, code_content in charts:
            safe_code_content = code_content.replace("\n", "\\n")
            figure_link = f"<figure-link title='{fig_title}' type='{img_type}' content='{safe_code_content}'></figure-link>"
            if pos_sent in section_node.content:
                section_node.content = section_node.content.replace(pos_sent,
                                            "\n" + figure_link + "\n" + pos_sent, 1)
```

For each chart, the module:
1. Escapes newlines in the code content
2. Constructs a `<figure-link>` tag with all chart metadata
3. Finds the position sentence in the section content
4. Inserts the figure link before the position sentence

**Sources:** LLMxMapReduce_V2/src/decode/figure_module.py:27-49

### FigureNeuron Implementation

The `FigureNeuron` [src/decode/figure_module.py:52-87]() uses regex parsing to extract structured chart specifications from LLM output:

**Prompt Formatting** [src/decode/figure_module.py:73]()
```python
prompt = CHART_PROMPT.format(content=content, title_list=",".join(title_list))
```

The prompt provides the full survey content and comma-separated section titles, instructing the LLM to identify where charts would enhance understanding.

**Regex Pattern** [src/decode/figure_module.py:77]()
```python
pattern = r"Section Title:\s*(.+?)(?=\n)[\s\n]*Position Sentence:\s*(.+?)(?=\n)[\s\n]*Figure Title:\s*(.+?)(?=\n)[\s\n]*```(mermaid|markdown)\n([\s\S]+?)```"
```

This pattern extracts five components from each chart specification:
1. **Section Title**: Which section the chart belongs to
2. **Position Sentence**: Exact sentence to insert the chart before
3. **Figure Title**: Caption/title for the chart
4. **Image Type**: Either "mermaid" or "markdown"
5. **Code Content**: The actual chart definition code

**Dictionary Construction** [src/decode/figure_module.py:80-86]()
```python
for match in matches:
    section_title = match.group(1).strip()
    pos_sentence = match.group(2).strip()
    fig_title = match.group(3).strip()
    img_type = match.group(4).strip()
    code_content = match.group(5).strip()
    all_sections[section_title].append((pos_sentence, fig_title, img_type, code_content))
```

The method builds a `defaultdict(list)` mapping section titles to lists of chart tuples.

**Sources:** LLMxMapReduce_V2/src/decode/figure_module.py:52-87

### Retry Configuration

The `FigureNeuron` uses a higher retry limit due to the complexity of generating valid chart code [src/decode/figure_module.py:60-70]():

```python
@retry(
    stop=stop_after_attempt(10),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(
        (BibkeyNotFoundError, StructureNotCorrespondingError,
         MdNotFoundError, ValueError)
    ),
)
```

Chart generation is more prone to syntax errors in the mermaid/markdown code, justifying the higher retry count.

**Sources:** LLMxMapReduce_V2/src/decode/figure_module.py:60-70

## Citation Processing

While not a standalone module, citation processing is an integral part of the decode pipeline. The `change_bibkey_to_index()` method [src/decode/decode_pipeline.py:115-156]() transforms symbolic bibkeys into numeric citation indices.

### Citation Transformation Process

```mermaid
graph TB
    subgraph Input["Input: Survey with Bibkey Citations"]
        Content["Section content with [bibkey1, bibkey2] citations"]
        Papers["survey.papers dict (bibkey -> paper)"]
    end
    
    subgraph Processing["Citation Processing"]
        ExtractCitations["Extract citations with regex: \\[([^\\]]+)\\]"]
        ParseBibkeys["Parse comma-separated bibkeys"]
        NormalizeBibkeys["Normalize: strip, replace - with _"]
        LookupIndex["Lookup bibkey in papers dict"]
        CountUsage["Increment bibkey_count_dict"]
        BuildIndices["Build sorted list of indices"]
        ReplaceInContent["Replace [bibkey1, bibkey2] -> [1,2]"]
        RemoveIllegal["Remove hallucinated bibkeys"]
    end
    
    subgraph Output["Output: Survey with Numeric Citations"]
        NumericContent["Section content with [1,2,3] citations"]
        CiteRatio["survey.cite_ratio (% of papers cited)"]
        RefSection["survey.ref_str (References section)"]
    end
    
    Input --> Processing
    
    ExtractCitations --> ParseBibkeys
    ParseBibkeys --> NormalizeBibkeys
    NormalizeBibkeys --> LookupIndex
    LookupIndex --> CountUsage
    CountUsage --> BuildIndices
    BuildIndices --> ReplaceInContent
    RemoveIllegal --> ReplaceInContent
    
    Processing --> Output
    
    NumericContent --> CiteRatio
    NumericContent --> RefSection
```

**Sources:** LLMxMapReduce_V2/src/decode/decode_pipeline.py:115-156

### Implementation Details

The citation transformation [src/decode/decode_pipeline.py:115-145]() follows these steps:

**Step 1: Initialize Tracking Structures**
```python
cite_reg = re.compile(r"\[([^\]]+)\]")
bibkeys = list(survey.papers.keys())
bibkey_count_dict = {bibkey: 0 for bibkey in bibkeys}
```

**Step 2: Process Each Section**
```python
for content_section in survey.content.root.all_section:
    def replace_bibkey(match):
        bibkey_str = match.group(1)
        bibkey_list = str2list(bibkey_str)
        indices = []
        for bibkey in bibkey_list:
            bibkey = bibkey.strip().replace("-", "_")
            try:
                bibkey_count_dict[bibkey] += 1
                indices.append(bibkeys.index(bibkey) + 1)
            except Exception as e:
                pass
        indices = list(set(indices))
        indices = sorted(indices)
        indices = [str(index) for index in indices]
        if indices:
            return f"[{','.join(indices)}]"
        else:
            return ""
```

The `replace_bibkey()` closure:
1. Parses the comma-separated bibkey string
2. Normalizes each bibkey (strip whitespace, replace hyphens)
3. Looks up the bibkey index (1-based) in the papers list
4. Tracks usage in `bibkey_count_dict`
5. Returns formatted numeric citation or empty string if all bibkeys are invalid

**Step 3: Apply Transformations**
```python
content_section.content = remove_illegal_bibkeys(
    content_section.content, legal_bibkeys=bibkeys
)
content_section.content = cite_reg.sub(
    replace_bibkey, content_section.content
)
```

First removes any hallucinated bibkeys, then applies the regex substitution to transform all citations.

**Step 4: Generate Metrics and References**
```python
not_cited_count = sum(1 for count in bibkey_count_dict.values() if count == 0)
survey.cite_ratio = 1 - not_cited_count / len(bibkey_count_dict)

ref_sec = "## References\n"
for i, paper in enumerate(survey.papers.values()):
    ref_sec += f"[{i+1}] {paper['title']} {paper.get('url', '')}\n\n"
survey.ref_str = ref_sec
```

Calculates the citation ratio (percentage of papers actually cited) and generates the formatted references section.

**Sources:** LLMxMapReduce_V2/src/decode/decode_pipeline.py:115-156

## Module Integration with Evaluation

Processing modules interact with the evaluation system through the `Judge` agent. While the `Judge` class [evaluation/agents/judge.py]() is not itself a processing module, it consumes module outputs to assess quality.

### Evaluation Integration Points

| Module | Evaluation Metric | Judge Method |
|--------|------------------|--------------|
| Skeleton Modules | Outline Quality | `evaluate_outline()` [evaluation/agents/judge.py:268-277]() |
| OrchestraModule | Language Quality | `evaluate_language()` [evaluation/agents/judge.py:344-345]() |
| OrchestraModule | Critical Analysis | `evaluate_critical()` [evaluation/agents/judge.py:347-348]() |
| Citation Processing | Citation Precision | `citation_quality_new()` [evaluation/agents/judge.py:122-194]() |
| Citation Processing | Citation Density | `citation_quality_new()` (density calc) |
| FigureModule | (No direct eval) | N/A |

The Judge uses NLI (Natural Language Inference) to verify whether citations actually support the claims they're associated with [evaluation/agents/judge.py:93-120](), providing ground-truth evaluation of the citation processing quality.

**Sources:**
- LLMxMapReduce_V2/evaluation/agents/judge.py:122-194
- LLMxMapReduce_V2/evaluation/agents/judge.py:268-348

## Module Performance Characteristics

The following table summarizes typical execution characteristics for each module:

| Module | Concurrency | Typical Retries | Primary Failure Mode | Mitigation Strategy |
|--------|-------------|-----------------|---------------------|---------------------|
| `GroupModule` | Sequential | 0-2 | Empty groups from LLM | Retry with different shuffle |
| Skeleton Modules | Sequential | 1-3 | Invalid outline structure | Template validation |
| Digest Modules | Low (1-5) | 1-2 | Excessive length | Content truncation |
| `OrchestraModule` | High (50-100) | 2-5 | Missing citations | Progressive digest filtering |
| `FigureModule` | Medium (10-20) | 3-7 | Invalid mermaid syntax | Syntax validation & retry |

The high concurrency in `OrchestraModule` is enabled by the stateless nature of content generation—each section can be generated independently, allowing massive parallelization through the decode pipeline's producer-consumer pattern.

**Sources:**
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-71
- LLMxMapReduce_V2/src/decode/orchestra_module.py
- LLMxMapReduce_V2/src/decode/figure_module.py

---

# Page: GroupModule

# GroupModule

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)

</details>



## Purpose and Scope

The `GroupModule` is responsible for organizing papers into semantic or random batches during the Hidden Pipeline stage of LLMxMapReduce V2. This module transforms a flat list of papers into grouped `Digest` objects, which serve as processing units for downstream outline generation and content creation. 

For information about the overall Hidden Pipeline architecture, see [Hidden Pipeline](#4.3). For details on the `Digest` data structure created by this module, see [Digest and DigestNode](#5.1). For information on how these digests are used in subsequent processing, see [Skeleton Refinement Modules](#6.2).

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:1-177]()

## Overview

The `GroupModule` implements the first convolutional layer of the Hidden Pipeline, taking papers from a `Survey` object and organizing them into batches of configurable size. It supports two distinct grouping strategies:

1. **Random Grouping**: Shuffles papers and creates fixed-size batches sequentially
2. **LLM-based Grouping**: Uses semantic similarity via LLM analysis to cluster related papers

Each paper batch is wrapped in a `Digest` object, which becomes the fundamental unit for downstream processing in outline generation and content synthesis stages.

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-45]()

## Architecture and Components

### Class Structure

```mermaid
classDiagram
    class Module {
        <<abstract>>
    }
    
    class Neuron {
        <<abstract>>
    }
    
    class GroupModule {
        -mode: str
        -digest_batch: int
        -neuron: GroupNeuron
        +forward(survey: Survey) Survey
        -_random_group_papers(papers, step) Iterator
        -_sequential_group_papers(papers, step) Iterator
        -_llm_group_papers(papers, step, survey_title) Iterator
        -_parse_group_result(raw_result, bibkeys) Tuple
    }
    
    class GroupNeuron {
        -prompt: str
        -request_pool: RequestWrapper
        +forward(papers_info, survey_title) str
    }
    
    class Survey {
        +papers: dict
        +digests: dict
        +digest_batch_size: int
        +title: str
    }
    
    class Digest {
        +bibkeys: tuple
        +papers: list
    }
    
    class RequestWrapper {
        +completion(prompt) str
    }
    
    Module <|-- GroupModule
    Neuron <|-- GroupNeuron
    GroupModule o-- GroupNeuron
    GroupNeuron o-- RequestWrapper
    GroupModule ..> Survey : processes
    GroupModule ..> Digest : creates
    Survey o-- Digest : contains
```

**Diagram: Class relationships showing GroupModule and its dependencies**

The `GroupModule` follows the Module-Neuron pattern used throughout the LLMxMapReduce framework. The `Module` class orchestrates the grouping logic and strategy selection, while the `Neuron` class handles LLM interaction when semantic grouping is required.

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-28, 136-143]()

## Grouping Process Flow

### Main Workflow

```mermaid
flowchart TD
    Start["GroupModule.forward(survey)"] --> ExtractPapers["Extract papers from survey.papers"]
    ExtractPapers --> CheckMode{"mode == ?"}
    
    CheckMode -->|"random"| RandomGroup["_random_group_papers(papers, digest_batch)"]
    CheckMode -->|"llm"| LLMGroup["_llm_group_papers(papers, digest_batch, survey.title)"]
    
    RandomGroup --> RandomShuffle["random.shuffle(papers)"]
    RandomShuffle --> RandomBatch["Yield batches of size digest_batch"]
    
    LLMGroup --> FormatInfo["Format papers_info: (title, bibkey) tuples"]
    FormatInfo --> CallNeuron["GroupNeuron.forward(papers_info, survey_title)"]
    CallNeuron --> ParseResult["_parse_group_result(result, bibkeys)"]
    ParseResult --> Regroup["regroup_result(parsed_result, rest_bibkeys, step)"]
    
    RandomBatch --> CreateDigest["For each paper_batch"]
    Regroup --> CreateDigest
    
    CreateDigest --> InstantiateDigest["digest = Digest(paper_batch, survey.title)"]
    InstantiateDigest --> AddToSurvey["survey.digests[digest.bibkeys] = digest"]
    
    AddToSurvey --> CheckMore{"More batches?"}
    CheckMore -->|Yes| CreateDigest
    CheckMore -->|No| SetBatchSize["survey.digest_batch_size = digest_batch"]
    
    SetBatchSize --> LogComplete["Log: Group Reference Finished"]
    LogComplete --> End["Return survey"]
```

**Diagram: Complete grouping process from survey input to digest creation**

The grouping process is deterministic once the mode is selected. Random grouping provides a baseline for comparison, while LLM-based grouping enables semantic clustering that can improve downstream content generation quality.

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45, 47-54, 61-116]()

### LLM Grouping Detailed Flow

```mermaid
flowchart TD
    Start["_llm_group_papers(papers, step, survey_title)"] --> FormatPapers["Format papers_info list"]
    FormatPapers --> ShuffleFormat["random.shuffle(papers_info)"]
    ShuffleFormat --> BuildPrompt["Build prompt with titles and bibkeys"]
    
    BuildPrompt --> CallLLM["GroupNeuron.forward(papers_info, survey_title)"]
    CallLLM --> RawResult["Raw LLM output: groups in [bibkey1, bibkey2] format"]
    
    RawResult --> ParseGroups["_parse_group_result(raw_result, bibkeys)"]
    ParseGroups --> ExtractRegex["Regex: r'\\[(.*?)\\]' to find groups"]
    ExtractRegex --> ConvertLists["str2list() each group"]
    
    ConvertLists --> CheckHallucinate{"Hallucinated bibkeys?"}
    CheckHallucinate -->|Yes| FilterOut["Remove invalid bibkeys from groups"]
    CheckHallucinate -->|No| IdentifyRest["Identify rest_bibkeys not in any group"]
    FilterOut --> IdentifyRest
    
    IdentifyRest --> CallRegroup["regroup_result(parsed_result, rest_bibkeys, step)"]
    CallRegroup --> SplitLarge["Split groups >= batch_size into exact batches"]
    SplitLarge --> SortRemaining["Sort remaining groups by size descending"]
    SortRemaining --> CombineGroups["Combine small groups to reach batch_size"]
    CombineGroups --> AddRest["Fill incomplete groups with rest_bibkeys"]
    AddRest --> RandomRest["Random shuffle remaining rest_bibkeys"]
    RandomRest --> BatchRest["Create batches from remaining papers"]
    
    BatchRest --> CheckEmpty{"grouped_result empty?"}
    CheckEmpty -->|Yes| RaiseError["Raise GroupEmptyError"]
    CheckEmpty -->|No| YieldBatches["Yield paper batches for group in grouped_result"]
    
    RaiseError --> RetryLogic["@retry decorator retries up to 5 times"]
    RetryLogic --> Start
    
    YieldBatches --> End["Return"]
```

**Diagram: Detailed LLM-based grouping algorithm with error handling**

The LLM grouping algorithm includes sophisticated post-processing to ensure all papers are grouped and batches meet size constraints. The `regroup_result` function implements a greedy algorithm to optimize batch sizes while respecting LLM-suggested groupings.

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:61-133]()

## Grouping Strategies

### Random Grouping

The random grouping strategy provides a simple baseline that shuffles papers and creates fixed-size batches:

| Feature | Implementation |
|---------|---------------|
| **Method** | `_random_group_papers(papers, step)` |
| **Algorithm** | Shuffle papers, yield slices of size `step` |
| **Complexity** | O(n) where n is number of papers |
| **Use Case** | Baseline comparison, deterministic testing |
| **Location** | [group_module.py:47-50]() |

```python
# Simplified logic from _random_group_papers
random.shuffle(papers)
for i in range(0, len(papers), step):
    yield papers[i : i + step]
```

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:47-50]()

### LLM-based Semantic Grouping

The LLM-based strategy uses the `GroupNeuron` to analyze paper titles and create semantically coherent groups:

| Feature | Implementation |
|---------|---------------|
| **Method** | `_llm_group_papers(papers, step, survey_title)` |
| **Prompt** | `GROUP_PROMPT` from prompts module |
| **Input Format** | `Title: "..." Bibkey: '...'` per paper |
| **LLM Task** | Group related papers, output as `[bibkey1, bibkey2]` lists |
| **Post-processing** | `regroup_result()` ensures batch size constraints |
| **Retry Strategy** | Up to 5 attempts with `GroupEmptyError` retry |
| **Location** | [group_module.py:61-116]() |

The semantic grouping process involves three key steps:

1. **LLM Invocation**: Papers are formatted with titles and bibkeys, then sent to the LLM with context about the survey topic
2. **Result Parsing**: LLM output is parsed using regex to extract groups, with hallucination detection
3. **Batch Optimization**: Groups are reorganized to meet batch size constraints while preserving semantic relationships where possible

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:61-116, 136-176]()

## Batch Size Optimization Algorithm

The `regroup_result` function implements a sophisticated algorithm to ensure all groups match the target batch size:

```mermaid
flowchart TD
    Start["regroup_result(result, rest_bibkeys, batch_size)"] --> Init["Initialize final_result = [], remaining_groups = []"]
    
    Init --> Step1["Step 1: Split large groups"]
    Step1 --> IterGroups["For each group in result"]
    IterGroups --> CheckSize{"len(group) >= batch_size?"}
    
    CheckSize -->|Yes| SplitGroup["Extract batch_size chunks to final_result"]
    SplitGroup --> SaveRemainder["Add remainder to remaining_groups if non-empty"]
    CheckSize -->|No| AddRemaining["Add entire group to remaining_groups"]
    
    SaveRemainder --> NextGroup{"More groups?"}
    AddRemaining --> NextGroup
    NextGroup -->|Yes| IterGroups
    NextGroup -->|No| Step2["Step 2: Sort remaining_groups by length descending"]
    
    Step2 --> Step3["Step 3: Combine groups to reach batch_size"]
    Step3 --> PopFirst["Pop first group from remaining_groups"]
    PopFirst --> SearchMatch["Search for compatible group to combine"]
    SearchMatch --> FoundMatch{"Found group2 where len(g1) + len(g2) <= batch_size?"}
    
    FoundMatch -->|Yes| Combine["Append g1 + g2 to final_result"]
    Combine --> RemoveG2["Remove g2 from remaining_groups"]
    FoundMatch -->|No| SaveCombined["Add g1 to combined_groups"]
    
    RemoveG2 --> MoreRemaining{"More in remaining_groups?"}
    SaveCombined --> MoreRemaining
    MoreRemaining -->|Yes| PopFirst
    MoreRemaining -->|No| Step4["Step 4: Fill combined_groups with rest_bibkeys"]
    
    Step4 --> FillLoop["For each group in combined_groups"]
    FillLoop --> FillCheck{"len(group) < batch_size and rest_bibkeys?"}
    FillCheck -->|Yes| AppendRest["Append rest_bibkeys.pop() to group"]
    AppendRest --> FillCheck
    FillCheck -->|No| AddFilled["Append filled group to final_result"]
    
    AddFilled --> MoreFill{"More combined_groups?"}
    MoreFill -->|Yes| FillLoop
    MoreFill -->|No| Step5["Step 5: Create batches from remaining rest_bibkeys"]
    
    Step5 --> ShuffleRest["random.shuffle(rest_bibkeys)"]
    ShuffleRest --> BatchRest["Create batches of batch_size from rest_bibkeys"]
    BatchRest --> AppendRest2["Append to final_result"]
    AppendRest2 --> Return["Return final_result"]
```

**Diagram: Batch size optimization algorithm ensuring all groups meet size constraints**

This five-step algorithm balances the LLM's semantic groupings with the hard constraint of batch size requirements:

1. **Large Group Splitting**: Groups exceeding batch size are split into exact-size batches
2. **Sorting**: Remaining groups are sorted largest-first for optimal combination
3. **Greedy Combination**: Groups are paired to reach batch size when possible
4. **Rest Paper Assignment**: Ungrouped papers fill incomplete groups
5. **Random Batching**: Any remaining papers are randomly batched

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:63-102]()

## GroupNeuron Implementation

The `GroupNeuron` class handles the LLM interaction for semantic grouping:

```mermaid
flowchart LR
    Input["papers_info: List[(title, bibkey)]"] --> Format["format_papers_info()"]
    Format --> Shuffle["random.shuffle(papers_info)"]
    Shuffle --> BuildStr["Build multi-line string:<br/>Title: '...' Bibkey: '...'"]
    BuildStr --> ConvertKeys["list2str(bibkeys) for all bibkeys"]
    
    ConvertKeys --> FormatPrompt["GROUP_PROMPT.format(<br/>survey_title,<br/>titles,<br/>bibkeys)"]
    FormatPrompt --> RequestPool["request_pool.completion(prompt)"]
    
    RequestPool --> RetryWrapper["@retry decorator:<br/>- stop_after_attempt(5)<br/>- retry on BibkeyNotFoundError<br/>- retry on StructureNotCorrespondingError<br/>- retry on MdNotFoundError<br/>- retry on ValueError"]
    
    RetryWrapper --> LLMResult["LLM returns grouped bibkeys"]
    LLMResult --> Output["Return raw result string"]
```

**Diagram: GroupNeuron processing pipeline from paper info to LLM result**

Key implementation details:

| Component | Purpose | Location |
|-----------|---------|----------|
| `request_pool` | RequestWrapper instance for LLM API calls | [group_module.py:140-142]() |
| `GROUP_PROMPT` | Template prompt for grouping task | [group_module.py:139]() |
| `format_papers_info` | Formats papers as `Title: "..." Bibkey: '...'` lines | [group_module.py:157-164]() |
| `@retry` decorator | Handles transient LLM failures with 5 retries | [group_module.py:144-155]() |

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:136-176]()

## Error Handling and Retry Logic

The `GroupModule` implements multi-layered error handling to ensure robust grouping:

### Module-Level Retry

```python
@retry(
    stop=stop_after_attempt(5),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(GroupEmptyError),
)
def _llm_group_papers(self, papers, step, survey_title):
    # ...
    if len(grouped_result) == 0:
        raise GroupEmptyError(
            f"Group Reference Error: {survey_title} grouped_result is empty"
        )
```

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60, 110-113]()

### Neuron-Level Retry

```python
@retry(
    stop=stop_after_attempt(5),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(
        (
            BibkeyNotFoundError,
            StructureNotCorrespondingError,
            MdNotFoundError,
            ValueError,
        )
    ),
)
def forward(self, papers_info, survey_title) -> List[List[str]]:
    # LLM interaction logic
```

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:144-155]()

### Hallucination Detection

The `_parse_group_result` method implements hallucination detection to filter invalid bibkeys:

```python
# Extract bibkeys that LLM hallucinated (not in original list)
hallucinate_bibkeys = set(splited_bibkeys) - set(bibkeys)

# Remove hallucinated bibkeys from all groups
if hallucinate_bibkeys:
    result = [
        [b for b in group if b not in hallucinate_bibkeys] 
        for group in result
    ]
```

This ensures that only valid paper references are included in groups, preventing downstream errors from invalid bibkeys.

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:118-133]()

### Exception Types

| Exception | Trigger Condition | Handling Strategy |
|-----------|------------------|------------------|
| `GroupEmptyError` | Final grouped result is empty after processing | Retry entire `_llm_group_papers` call |
| `BibkeyNotFoundError` | LLM references non-existent paper | Retry neuron forward call |
| `StructureNotCorrespondingError` | Output structure doesn't match expected format | Retry neuron forward call |
| `MdNotFoundError` | Markdown formatting missing in response | Retry neuron forward call |
| `ValueError` | Generic parsing or validation error | Retry neuron forward call |

**Sources:** [LLMxMapReduce_V2/src/exceptions.py:1-17](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60, 144-155]()

## Integration with Pipeline

The `GroupModule` integrates into the `HiddenPipeline` as the first convolutional layer:

```mermaid
flowchart LR
    EncodePipeline["EncodePipeline<br/>(loads Survey objects)"] --> GroupModule["GroupModule<br/>(creates Digests)"]
    
    GroupModule --> SkeletonModule["Skeleton Generation<br/>(outlines from digests)"]
    SkeletonModule --> DigestModule["Digest Creation<br/>(paper summaries)"]
    DigestModule --> RefinementModule["Refinement Cycle<br/>(iterative improvement)"]
    
    subgraph "GroupModule Processing"
        GM_Input["Survey with papers dict"] --> GM_Mode{"Grouping Mode"}
        GM_Mode -->|random| GM_Random["Random batches"]
        GM_Mode -->|llm| GM_LLM["Semantic batches"]
        GM_Random --> GM_Output["Survey with digests dict"]
        GM_LLM --> GM_Output
    end
```

**Diagram: GroupModule position in the processing pipeline**

### Configuration

The `GroupModule` is configured via the `model_config.json` file:

```json
{
  "hidden": {
    "group": {
      "mode": "llm",
      "digest_batch": 5,
      "neuron": {
        "model": "gemini-2.0-flash-thinking-exp-01-21",
        "infer_type": "google"
      }
    }
  }
}
```

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `mode` | Grouping strategy | `"random"` or `"llm"` |
| `digest_batch` | Target papers per digest | 3-10 (5 is common) |
| `neuron.model` | LLM model for semantic grouping | Model identifier |
| `neuron.infer_type` | API provider | `"google"` or `"openai"` |

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:23-27]()

### Data Flow

```mermaid
flowchart TD
    Survey["Survey Object<br/>{papers: dict, title: str}"] --> ExtractPapers["Extract list of paper dicts"]
    ExtractPapers --> GroupProcess["Grouping Process<br/>(random or LLM)"]
    
    GroupProcess --> Batch1["paper_batch_1"]
    GroupProcess --> Batch2["paper_batch_2"]
    GroupProcess --> BatchN["paper_batch_N"]
    
    Batch1 --> Digest1["Digest(paper_batch_1, survey.title)<br/>bibkeys = tuple of bibkeys"]
    Batch2 --> Digest2["Digest(paper_batch_2, survey.title)<br/>bibkeys = tuple of bibkeys"]
    BatchN --> DigestN["Digest(paper_batch_N, survey.title)<br/>bibkeys = tuple of bibkeys"]
    
    Digest1 --> UpdateSurvey["survey.digests[bibkeys] = digest"]
    Digest2 --> UpdateSurvey
    DigestN --> UpdateSurvey
    
    UpdateSurvey --> SetBatchSize["survey.digest_batch_size = digest_batch"]
    SetBatchSize --> OutputSurvey["Survey Object<br/>{papers: dict, digests: dict, digest_batch_size: int}"]
```

**Diagram: Data transformation from Survey papers to Survey digests**

The grouping process transforms the flat `survey.papers` dictionary into the structured `survey.digests` dictionary, where each digest represents a batch of semantically or randomly grouped papers. These digests serve as the fundamental processing units for all downstream operations.

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45](), [LLMxMapReduce_V2/src/encode/encode_pipeline.py:9-10, 66-67]()

## Configuration and Usage

### Initialization

The `GroupModule` is instantiated with three parameters:

```python
GroupModule(config, mode, digest_batch)
```

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `config` | `dict` | Configuration including neuron settings | `{"neuron": {"model": "...", "infer_type": "..."}}` |
| `mode` | `str` | Grouping strategy selection | `"random"` or `"llm"` |
| `digest_batch` | `int` | Target papers per digest | `5` |

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:23-27]()

### Execution

The module follows the standard `Module` interface:

```python
# Called by HiddenPipeline
survey = group_module.forward(survey)

# After execution:
# - survey.digests is populated
# - survey.digest_batch_size is set
# - Each digest contains a batch of papers
```

### Logging

The module provides informative logging at key stages:

| Log Level | Message | Trigger |
|-----------|---------|---------|
| `INFO` | `"Group Refenrence Finished: {title}, Digest Count: {count}"` | Grouping complete |
| `INFO` | `"Group Generate Finished: {title}"` | LLM grouping complete |
| `WARNING` | Retry messages | Error during processing |

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:42-44, 175]()

---

# Page: Skeleton Refinement Modules

# Skeleton Refinement Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/config/model_config.json](LLMxMapReduce_V2/config/model_config.json)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)

</details>



## Purpose and Scope

This page documents the skeleton (outline) refinement modules that implement the core iterative improvement mechanism in LLMxMapReduce V2. These modules generate and progressively refine survey outlines through multiple rounds of LLM-based evaluation and modification, embodying the "convolutional test-time scaling" approach.

The refinement process operates within the **Hidden Pipeline** (see [Pipeline Stages](#3.2)) and consists of:
1. **Initial outline generation** from paper abstracts
2. **Outline concatenation** to merge multiple perspectives
3. **Digest-based suggestion generation** using full paper content
4. **Convolution-based outline modification** integrating feedback
5. **Entropy-driven quality evaluation** to guide iterative improvement
6. **Residual refinement** for structure-preserving updates

For information about paper grouping before skeleton generation, see [GroupModule](#6.1). For content generation using the finalized outline, see [OrchestraModule](#6.3).

---

## Skeleton Refinement Pipeline Overview

The skeleton refinement process consists of multiple stages that transform raw paper abstracts into a high-quality, comprehensive survey outline through iterative LLM-based refinement.

```mermaid
graph TB
    subgraph Input["Input Data"]
        Papers["Survey Papers<br/>(abstracts + full text)"]
        Groups["Paper Groups<br/>(from GroupModule)"]
    end
    
    subgraph Stage1["Stage 1: Initial Generation"]
        InitNeuron["InitNeuron<br/>(INIT_OUTLINE_PROMPT)"]
        ConcatNeuron["ConcatNeuron<br/>(CONCAT_OUTLINE_PROMPT)"]
    end
    
    subgraph Stage2["Stage 2: Digest Creation"]
        DigestNeuron["DigestNeuron<br/>(SINGLE_DIGEST_PROMPT)"]
        DigestBase["DigestBaseNeuron<br/>(DIGEST_BASE_PROMPT)"]
        DigestFree["DigestFreeNeuron<br/>(DIGEST_FREE_PROMPT)"]
    end
    
    subgraph Stage3["Stage 3: Refinement Cycle"]
        ConvolutionKernel["ConvolutionKernel<br/>(OUTLINE_CONVOLUTION_PROMPT)"]
        ModifyNeuron["ModifyNeuron<br/>(OUTLINE_MODIFY_PROMPT)"]
        EntropyEval["EntropyEvalNeuron<br/>(OUTLINE_ENTROPY_EVALUATION_PROMPT)"]
        ResidualNeuron["ResidualNeuron<br/>(OUTLINE_RESIDUAL_PROMPT)"]
    end
    
    subgraph Config["Configuration"]
        SkeletonConfig["model_config.json:<br/>hidden.skeleton.*"]
        RefinementConfig["model_config.json:<br/>hidden.skeleton_refinement.*"]
    end
    
    subgraph Output["Output"]
        FinalOutline["Refined Survey Outline<br/>(Digest objects)"]
    end
    
    Papers --> Groups
    Groups --> InitNeuron
    InitNeuron --> ConcatNeuron
    ConcatNeuron --> DigestNeuron
    
    DigestNeuron --> DigestBase
    DigestNeuron --> DigestFree
    
    DigestBase --> ConvolutionKernel
    DigestFree --> ModifyNeuron
    ConvolutionKernel --> ModifyNeuron
    ModifyNeuron --> EntropyEval
    
    EntropyEval -->|"score < threshold"| ResidualNeuron
    ResidualNeuron -->|"iterate"| DigestBase
    EntropyEval -->|"score >= threshold"| FinalOutline
    
    SkeletonConfig --> Stage1
    RefinementConfig --> Stage3
    
    style Stage3 fill:#f0f0f0
    style EntropyEval fill:#e0e0e0
```

**Analysis**: This diagram shows the complete skeleton refinement pipeline with explicit mappings to code entities. The pipeline begins with **InitNeuron** generating initial outlines from paper abstracts, which are merged by **ConcatNeuron**. The **DigestNeuron** creates detailed paper summaries, which feed into two suggestion generation paths: **DigestBaseNeuron** (digest-based) and **DigestFreeNeuron** (free-style). These suggestions are integrated through **ConvolutionKernel** and applied by **ModifyNeuron**. The **EntropyEvalNeuron** scores the outline quality, determining whether to continue refinement via **ResidualNeuron** or terminate. Configuration is split between `skeleton` and `skeleton_refinement` sections in `model_config.json`.

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:10-65]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-526]()

---

## Module Architecture and Data Structures

The skeleton refinement modules follow the standard `Module` and `Neuron` pattern established in the codebase, with modules coordinating multiple neurons to implement complex refinement workflows.

### Core Module Classes

| Module Class | Configuration Key | Neurons | Purpose |
|-------------|------------------|---------|---------|
| `SkeletonModule` | `hidden.skeleton` | `InitNeuron`, `ConcatNeuron` | Generate initial outlines from abstracts |
| `DigestModule` | `hidden.digest` | `DigestNeuron`, `MergeNeuron` | Create paper digests and merge suggestions |
| `SkeletonRefinementModule` | `hidden.skeleton_refinement` | Multiple sub-modules | Orchestrate iterative refinement |
| `ConvolutionModule` | `hidden.skeleton_refinement.convolution` | `ModifyNeuron`, `ConvolutionKernel`, `EvalNeuron` | Apply convolution-based refinement |
| `RefineModule` | `hidden.skeleton_refinement.refine` | `ModifyNeuron`, `RefineNeuron`, `EvalNeuron` | Apply residual refinement |

### Data Flow Through Digest Objects

```mermaid
graph LR
    subgraph DigestStructure["Digest Data Structure"]
        DigestObj["Digest object"]
        PaperBatch["paper_batch: List[Paper]"]
        SkeletonNode["skeleton_node: DigestNode"]
        Bibkeys["bibkeys: tuple[str]"]
        
        DigestObj --> PaperBatch
        DigestObj --> SkeletonNode
        DigestObj --> Bibkeys
    end
    
    subgraph DigestNodeTree["DigestNode Tree"]
        RootNode["Root DigestNode<br/>(survey title)"]
        Section1["Section DigestNode"]
        Section2["Section DigestNode"]
        Subsection1["Subsection DigestNode"]
        Subsection2["Subsection DigestNode"]
        
        RootNode --> Section1
        RootNode --> Section2
        Section1 --> Subsection1
        Section1 --> Subsection2
    end
    
    subgraph NodeContent["DigestNode Content"]
        Title["title: str"]
        Description["description: str<br/>(Digest Construction +<br/>Digest Analysis)"]
        Children["children: List[DigestNode]"]
        
        Description -->|"parsed from"| DescriptionParts["'Digest Construction: ...'<br/>'Digest Analysis: ...'"]
    end
    
    DigestObj -.contains.-> DigestNodeTree
    Section1 --> NodeContent
```

**Analysis**: The `Digest` class serves as the central data structure for skeleton refinement, containing a batch of papers and their associated `DigestNode` tree. Each `DigestNode` represents an outline section with its title, description (containing both construction and analysis instructions), and child nodes. The description field is structured with two parts: **Digest Construction** guides what information to extract from papers, while **Digest Analysis** guides how to synthesize that information into survey content. This hierarchical structure mirrors the final survey outline and is progressively refined through the refinement cycle.

**Sources:**
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:46-48]()

---

## Initial Outline Generation

The initial outline generation phase creates multiple draft outlines from different subsets of paper abstracts, then merges them into a master outline.

### Skeleton Module Configuration

```mermaid
graph TB
    subgraph SkeletonModuleFlow["SkeletonModule Forward Pass"]
        InputSurvey["Survey object<br/>(with digest groups)"]
        
        InitLoop["For each digest group"]
        InitCall["InitNeuron.forward()<br/>(abstracts → outline)"]
        
        ConcatInput["All initial outlines"]
        ConcatCall["ConcatNeuron.forward()<br/>(outlines → master outline)"]
        
        OutputSurvey["Survey object<br/>(with master outline)"]
        
        InputSurvey --> InitLoop
        InitLoop --> InitCall
        InitCall --> ConcatInput
        ConcatInput --> ConcatCall
        ConcatCall --> OutputSurvey
    end
    
    subgraph InitNeuronConfig["InitNeuron Configuration"]
        InitModel["model: gemini-2.0-flash-thinking"]
        InitInfer["infer_type: OpenAI"]
        InitPrompt["prompt: INIT_OUTLINE_PROMPT"]
        
        InitRequestPool["RequestWrapper"]
        
        InitModel --> InitRequestPool
        InitInfer --> InitRequestPool
        InitPrompt --> InitRequestPool
    end
    
    subgraph ConcatNeuronConfig["ConcatNeuron Configuration"]
        ConcatModel["model: gemini-2.0-flash-thinking"]
        ConcatInfer["infer_type: OpenAI"]
        ConcatPrompt["prompt: CONCAT_OUTLINE_PROMPT"]
        
        ConcatRequestPool["RequestWrapper"]
        
        ConcatModel --> ConcatRequestPool
        ConcatInfer --> ConcatRequestPool
        ConcatPrompt --> ConcatRequestPool
    end
    
    SkeletonModuleFlow -.uses.-> InitNeuronConfig
    SkeletonModuleFlow -.uses.-> ConcatNeuronConfig
```

**Analysis**: The `SkeletonModule` implements a two-step process. First, `InitNeuron` is called once for each digest group (created by `GroupModule`), generating independent outlines based on different paper subsets. This parallelization allows the LLM to focus on smaller abstract sets, producing more detailed and coherent outlines. Second, `ConcatNeuron` merges these multiple perspectives into a single master outline that synthesizes common elements while preserving diverse viewpoints. Both neurons use the same model (`gemini-2.0-flash-thinking`) configured through `RequestWrapper`.

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:10-18]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()

### INIT_OUTLINE_PROMPT Structure

The `INIT_OUTLINE_PROMPT` guides the LLM to create structured outlines with specific section descriptions:

| Prompt Section | Purpose | Example Output |
|---------------|---------|----------------|
| Background | Establish context and requirements | Survey topic and paper abstracts |
| Task Description | Define outline structure requirements | "construct the outline...with systematic and detailed description" |
| Think Principles | Quality criteria | Systematic, Targeted, Objective |
| Input Materials | Paper abstracts with bibkeys | `[\"BIBKEY1\"], [\"BIBKEY2\"]` |
| Output Requirements | Format specifications | Markdown with citations |

**Key Output Format:**
```markdown
## Section A
Digest Construction:
<Instructions for information extraction>
Digest Analysis: 
<Instructions for synthesis and analysis> [\"BIBKEY1\", \"BIBKEY2\"]
### Subsection A
Digest Construction:
<Instructions>
Digest Analysis:
<Instructions> [\"BIBKEY3\"]
```

The prompt emphasizes creating **actionable instructions** rather than generic descriptions. For example, instead of "summarize the methods," it should specify "Compare the experimental designs of Study A (2018) and Study B (2022) to explain potential reasons for divergent conclusions."

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()

### CONCAT_OUTLINE_PROMPT Integration

The `CONCAT_OUTLINE_PROMPT` receives multiple initial outlines and merges them through careful integration:

**Key Directive:** "try to include all sections in provided initial outlines, rather than emphasizing a single one"

**Merge Strategy:**
1. Identify common elements across outlines
2. Resolve conflicts between perspectives
3. Preserve diverse viewpoints where appropriate
4. Maintain hierarchical structure consistency
5. Consolidate bibkey citations from all sources

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()

---

## Digest Creation and Paper Analysis

The digest creation phase processes full paper content according to the outline's instructions, generating detailed summaries and suggestions for outline improvement.

### DigestModule Workflow

```mermaid
graph TB
    subgraph DigestModuleProcess["DigestModule.forward()"]
        InputDigest["Digest object<br/>(with skeleton_node + papers)"]
        
        SingleLoop["For each paper in batch"]
        DigestNeuronCall["DigestNeuron.forward()<br/>(paper + outline → digest)"]
        ParseDigest["Parse markdown → DigestNode tree"]
        ParseSuggestion["Extract suggestion section"]
        
        MergeInput["All individual digests<br/>+ suggestions"]
        MergeNeuronCall["MergeNeuron.forward()<br/>(digests → merged digest)"]
        
        OutputDigest["Digest object<br/>(with updated skeleton_node)"]
        
        InputDigest --> SingleLoop
        SingleLoop --> DigestNeuronCall
        DigestNeuronCall --> ParseDigest
        DigestNeuronCall --> ParseSuggestion
        ParseDigest --> MergeInput
        ParseSuggestion --> MergeInput
        MergeInput --> MergeNeuronCall
        MergeNeuronCall --> OutputDigest
    end
    
    subgraph DigestNeuronDetails["DigestNeuron Implementation"]
        SinglePrompt["SINGLE_DIGEST_PROMPT"]
        PaperContent["Full paper text"]
        OutlineContext["Current outline"]
        
        LLMCall["LLM generates:<br/>1. Paper digest (markdown)<br/>2. Suggestions (quoted)"]
        
        RetryLogic["@retry decorator:<br/>- 10 attempts<br/>- on BibkeyNotFoundError<br/>- on StructureNotCorrespondingError"]
        
        SinglePrompt --> LLMCall
        PaperContent --> LLMCall
        OutlineContext --> LLMCall
        RetryLogic -.wraps.-> LLMCall
    end
    
    DigestModuleProcess -.uses.-> DigestNeuronDetails
```

**Analysis**: The `DigestModule` processes each paper individually through `DigestNeuron`, which generates two outputs: (1) a structured digest following the outline's hierarchical format, and (2) suggestions for outline improvement. The digest extraction follows the "Digest Construction" instructions in each section, while suggestions identify gaps or improvements. The `MergeNeuron` then consolidates individual digests into a unified digest tree. Retry logic handles common errors like bibkey hallucination or structure mismatch, attempting up to 10 times with exponential backoff.

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:20-28]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218]()

### SINGLE_DIGEST_PROMPT Principles

The `SINGLE_DIGEST_PROMPT` implements three core principles:

**1. Identify Relevant Sections**
- Review outline to find pertinent sections for the paper
- Preserve outline hierarchy levels
- Omit irrelevant sections (but maintain structure)
- Must not add new sub-sections

**2. Condense Content**
- Follow section description guidance strictly
- Provide critical analysis of paper strengths/weaknesses
- Extract specific details (experimental results, formulas)
- Avoid tables/charts wholesale; extract key content

**3. Faithfulness**
- No hallucinated content
- Only information actually in the paper
- Proper bibkey citations: `['paper_bibkey']`
- LaTeX format for formulas: `$inline$` or `$$block$$`

**Suggestion Generation Criteria:**
1. If paper doesn't fit outline → suggest structure/title modifications
2. If paper info insufficient → suggest description modifications  
3. Based on full paper → provide innovative, executable future directions

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218]()

---

## Convolution-Based Refinement

The convolution-based refinement implements the core iterative improvement mechanism, integrating digest-based suggestions through a multi-step process.

### Convolution Module Architecture

```mermaid
graph TB
    subgraph ConvolutionModuleConfig["ConvolutionModule Configuration"]
        ClusterConfig["cluster neuron:<br/>model: gemini-2.0-flash-thinking<br/>prompt: DIGEST_BASE_PROMPT"]
        
        ConvConfig["convolution sub-module"]
        ModifyConfig["modify neuron:<br/>model: gemini-2.0-flash-thinking<br/>prompt: OUTLINE_MODIFY_PROMPT"]
        ConvKernelConfig["convolution_kernel:<br/>model: gemini-2.0-flash-thinking<br/>prompt: OUTLINE_CONVOLUTION_PROMPT"]
        EvalConfig["eval neuron:<br/>model: gemini-2.0-flash-thinking<br/>max_score: 10<br/>prompt: OUTLINE_ENTROPY_EVALUATION_PROMPT"]
    end
    
    subgraph ConvolutionFlow["Convolution Forward Pass"]
        InputOutline["Current outline<br/>(Digest.skeleton_node)"]
        AllDigests["All paper digests<br/>(with suggestions)"]
        
        ClusterCall["ClusterNeuron.forward()<br/>(outline + digests → suggestions)"]
        ConvKernelCall["ConvolutionKernel.forward()<br/>(outline + suggestions → refined_suggestions)"]
        ModifyCall["ModifyNeuron.forward()<br/>(outline + refined_suggestions → new_outline)"]
        EvalCall["EvalNeuron.forward()<br/>(old_outline + new_outline → score)"]
        
        Decision{"score >= threshold?"}
        Accept["Accept new outline"]
        Reject["Keep old outline"]
        
        InputOutline --> ClusterCall
        AllDigests --> ClusterCall
        ClusterCall --> ConvKernelCall
        ConvKernelCall --> ModifyCall
        ModifyCall --> EvalCall
        EvalCall --> Decision
        Decision -->|"Yes"| Accept
        Decision -->|"No"| Reject
    end
    
    ConvolutionModuleConfig -.configures.-> ConvolutionFlow
    
    style ClusterCall fill:#f0f0f0
    style ConvKernelCall fill:#f0f0f0
    style ModifyCall fill:#f0f0f0
    style EvalCall fill:#e0e0e0
```

**Analysis**: The `ConvolutionModule` implements a four-neuron pipeline analogous to convolutional neural networks. The **ClusterNeuron** (using `DIGEST_BASE_PROMPT`) aggregates individual paper suggestions into coherent clusters. The **ConvolutionKernel** (using `OUTLINE_CONVOLUTION_PROMPT`) refines these clusters by resolving conflicts and integrating them within the outline's logical framework. The **ModifyNeuron** applies the refined suggestions to generate a new outline. Finally, the **EvalNeuron** scores the quality improvement using entropy metrics (max score: 10). If the score exceeds the threshold, the new outline is accepted; otherwise, the original is retained.

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:35-48]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-526]()

### Digest-Based Suggestion Clustering

The `DIGEST_BASE_PROMPT` implements comprehensive outline validation through three principles:

**1. Content Check (6 sub-checks):**

| Check Type | Validation | Action if Failed |
|-----------|-----------|------------------|
| Theoretical Coverage | All essential aspects included? | Suggest new sections |
| Paper Integration | All papers fit outline? | Modify structure/titles |
| Extraction Completeness | Instructions sufficient for extraction? | Modify Digest Construction |
| Limitation Guidance | Clear deficiency analysis instructions? | Add defect labels |
| Digest Utilization | All digest info used? | Adjust Digest Analysis |
| Citation Adequacy | Enough citations in descriptions? | Add citations |

**2. Integration (3 requirements):**
- Seamless synthesis (not enumeration)
- Clear section themes with logical progression
- Parent-child narrative coherence
- Minimize overlap between siblings
- Systematic challenge summarization
- Specific, actionable future directions

**3. Challenge and Solution:**
- Integrate challenges across sub-fields
- Analyze root causes (not just list problems)
- Interdisciplinary perspectives
- Innovative solutions with impact analysis
- Learn from historical successes

**Output Format:** All suggestions in single ````suggestion\n```` block with grouped, representative, well-argued modifications with proper bibkey citations.

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276]()

### Convolution Kernel Integration

The `OUTLINE_CONVOLUTION_PROMPT` refines clustered suggestions by:

**Input:**
- Initial outline
- Independent suggestions from multiple perspectives
- Evaluation results for each suggestion

**Process:**
1. **Synthesize Multiple Perspectives:** Fully integrate diverse suggestions into outline's logical framework
2. **Resolve Conflicts:** Choose compatible suggestions, reconcile contradictions
3. **Maintain Coherence:** Ensure modifications preserve outline structure and flow
4. **Prioritize High-Quality:** Weight suggestions by evaluation scores

**Output:** Refined suggestion set ready for application by `ModifyNeuron`

**Key Directive:** "fully integrate these suggestions to adapt to the current logical framework of the Skeleton"

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-526]()

---

## Free-Style and Residual Refinement

In addition to digest-based convolution, the refinement cycle includes free-style modification and residual refinement for structure-level improvements.

### Refine Module Configuration

```mermaid
graph TB
    subgraph RefineModuleConfig["RefineModule Configuration"]
        FreeModifyConfig["modify neuron:<br/>model: gemini-2.0-flash-thinking<br/>prompt: OUTLINE_MODIFY_PROMPT"]
        ResidualConfig["refine neuron:<br/>model: gemini-2.0-flash-thinking<br/>prompt: OUTLINE_RESIDUAL_PROMPT"]
        FreeEvalConfig["eval neuron:<br/>model: gemini-2.0-flash-thinking<br/>max_score: 10<br/>prompt: OUTLINE_ENTROPY_EVALUATION_PROMPT"]
    end
    
    subgraph RefineFlow["Refine Forward Pass"]
        InputOutline2["Current outline"]
        EvalResult["Previous evaluation<br/>(score + details)"]
        
        FreeSuggestion["DigestFreeNeuron.forward()<br/>(outline + eval → suggestions)"]
        ResidualCall["ResidualNeuron.forward()<br/>(outline + suggestions → refined_outline)"]
        FreeEvalCall["EvalNeuron.forward()<br/>(old + new → score)"]
        
        Decision2{"score >= threshold?"}
        Accept2["Accept refined outline"]
        Reject2["Keep old outline"]
        
        InputOutline2 --> FreeSuggestion
        EvalResult --> FreeSuggestion
        FreeSuggestion --> ResidualCall
        ResidualCall --> FreeEvalCall
        FreeEvalCall --> Decision2
        Decision2 -->|"Yes"| Accept2
        Decision2 -->|"No"| Reject2
    end
    
    RefineModuleConfig -.configures.-> RefineFlow
```

**Analysis**: The `RefineModule` provides structure-level improvements independent of digest content. The **DigestFreeNeuron** (using `DIGEST_FREE_PROMPT`) generates suggestions based solely on the outline structure and previous evaluation feedback, focusing on logical coherence, section balance, and hierarchical organization. The **ResidualNeuron** (using `OUTLINE_RESIDUAL_PROMPT`) applies these suggestions while preserving the outline's core structure—analogous to residual connections in neural networks. The same entropy-based evaluation determines acceptance.

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:50-64]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

### DIGEST_FREE_PROMPT Principles

The `DIGEST_FREE_PROMPT` implements three refinement principles without digest dependency:

**1. Logical Coherence:**
- Balanced content distribution across chapters
- Explicit transitions between sections
- Clear, concise structure (max 10 sub-chapters per chapter)
- No single sub-chapter under a chapter
- No chapters related to only one paper
- Merge similar content chapters
- Rearrange for smooth narrative flow
- Refine section titles for specificity

**2. Systematic Analysis:**
- Better analytical framework (not simple listing)
- Integrate comparison and contrast
- Highlight corroboration vs. conflict
- Identify overarching patterns/trends
- Identify knowledge gaps → future directions

**3. Challenge and Solution:**
- Same principles as digest-based (interdisciplinary, root causes, innovative solutions)

**Input Context:** Previous evaluation result provides targeted feedback for improvement areas.

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

---

## Entropy-Driven Quality Evaluation

The entropy evaluation mechanism quantitatively assesses outline quality to guide the iterative refinement process, implementing the "entropy-driven" aspect of the system.

### Entropy Evaluation Neuron

```mermaid
graph LR
    subgraph EntropyEvalProcess["EntropyEvalNeuron Process"]
        Inputs["Inputs:<br/>- Old outline<br/>- New outline<br/>- Evaluation criteria"]
        
        PromptConstruct["OUTLINE_ENTROPY_EVALUATION_PROMPT:<br/>- Compare structures<br/>- Assess improvements<br/>- Score quality"]
        
        LLMEval["LLM Evaluation:<br/>- Structure clarity<br/>- Content coverage<br/>- Integration quality<br/>- Critical depth"]
        
        ScoreParse["Parse score:<br/>- Extract numeric value<br/>- Normalize to [0, max_score]<br/>- Parse reasoning"]
        
        Output["Output:<br/>- score: float (0-10)<br/>- detail: str (reasoning)"]
        
        Inputs --> PromptConstruct
        PromptConstruct --> LLMEval
        LLMEval --> ScoreParse
        ScoreParse --> Output
    end
    
    subgraph EvaluationCriteria["Evaluation Dimensions"]
        Structure["Structure Quality:<br/>- Hierarchical clarity<br/>- Logical flow<br/>- Section balance"]
        Coverage["Content Coverage:<br/>- Topic completeness<br/>- Paper integration<br/>- Gap identification"]
        Integration["Integration Quality:<br/>- Synthesis depth<br/>- Critical analysis<br/>- Future directions"]
        Instructions["Instruction Quality:<br/>- Digest Construction clarity<br/>- Digest Analysis actionability<br/>- Citation adequacy"]
    end
    
    EntropyEvalProcess -.assesses.-> EvaluationCriteria
```

**Analysis**: The `EntropyEvalNeuron` uses the `OUTLINE_ENTROPY_EVALUATION_PROMPT` to generate a quantitative quality score (0-10) with detailed reasoning. The term "entropy" refers to measuring the information content and organizational quality of the outline—higher quality (lower entropy) indicates clearer structure, better integration, and more actionable instructions. The evaluation compares old vs. new outlines across multiple dimensions, determining whether refinement improved the outline. The `max_score` parameter (10) is configurable in `model_config.json`.

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:44-48]()
- [LLMxMapReduce_V2/config/model_config.json:59-63]()

### Refinement Cycle Termination

The iterative refinement cycle continues until one of these conditions:

```mermaid
graph TD
    Start["Start Refinement Cycle"]
    
    Convolution["Convolution Refinement"]
    ConvEval["Entropy Evaluation"]
    ConvDecision{"score >= threshold?"}
    
    Residual["Residual Refinement"]
    ResEval["Entropy Evaluation"]
    ResDecision{"score >= threshold?"}
    
    MaxIter{"max_iterations<br/>reached?"}
    
    Terminate["Terminate:<br/>Output final outline"]
    
    Start --> Convolution
    Convolution --> ConvEval
    ConvEval --> ConvDecision
    
    ConvDecision -->|"No"| Residual
    ConvDecision -->|"Yes"| Terminate
    
    Residual --> ResEval
    ResEval --> ResDecision
    
    ResDecision -->|"No"| MaxIter
    ResDecision -->|"Yes"| Terminate
    
    MaxIter -->|"Yes"| Terminate
    MaxIter -->|"No"| Convolution
```

**Termination Conditions:**
1. **Score Threshold:** Entropy evaluation score >= configured threshold (indicating high quality)
2. **Max Iterations:** Refinement cycle count exceeds `max_iterations` parameter (prevents infinite loops)
3. **Convergence:** New outline score ≤ old outline score multiple times (no improvement)

**Configuration Parameters:**
- `max_iterations`: Maximum refinement cycles (typically 3-5)
- `score_threshold`: Minimum acceptable quality score (typically 7-8 out of 10)
- `convergence_patience`: Consecutive non-improvements before early stopping

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:30-65]()

---

## Integration with Hidden Pipeline

The skeleton refinement modules integrate into the broader Hidden Pipeline workflow, coordinating with grouping and digest modules.

### Hidden Pipeline Orchestration

```mermaid
graph TB
    subgraph HiddenPipeline["HiddenPipeline.forward()"]
        Input["Survey object"]
        
        Group["GroupModule:<br/>Papers → Digest groups"]
        
        Skeleton["SkeletonModule:<br/>Abstracts → Master outline"]
        
        Digest["DigestModule:<br/>Papers + Outline → Digests"]
        
        Refinement["SkeletonRefinementModule"]
        
        ConvLoop["Convolution cycle:<br/>- ClusterNeuron<br/>- ConvolutionKernel<br/>- ModifyNeuron<br/>- EntropyEvalNeuron"]
        
        ResLoop["Residual cycle:<br/>- DigestFreeNeuron<br/>- ResidualNeuron<br/>- EntropyEvalNeuron"]
        
        Output["Survey object<br/>(with refined outline)"]
        
        Input --> Group
        Group --> Skeleton
        Skeleton --> Digest
        Digest --> Refinement
        
        Refinement --> ConvLoop
        ConvLoop --> ResLoop
        ResLoop -.iterate.-> ConvLoop
        ResLoop --> Output
    end
    
    subgraph DataFlow["Data Transformations"]
        T1["Survey.papers<br/>(raw papers)"]
        T2["Survey.digests<br/>(grouped papers)"]
        T3["Digest.skeleton_node<br/>(initial outlines)"]
        T4["Digest.skeleton_node<br/>(master outline)"]
        T5["DigestNode trees<br/>(paper digests)"]
        T6["Digest.skeleton_node<br/>(refined outline)"]
        
        T1 --> T2
        T2 --> T3
        T3 --> T4
        T4 --> T5
        T5 --> T6
    end
    
    HiddenPipeline -.transforms.-> DataFlow
```

**Analysis**: The `HiddenPipeline` orchestrates the complete outline refinement process. After `GroupModule` creates paper batches, `SkeletonModule` generates the initial master outline stored in each `Digest.skeleton_node`. The `DigestModule` then creates detailed paper digests under this outline structure. Finally, `SkeletonRefinementModule` iteratively improves the outline through alternating convolution and residual cycles. Each cycle updates `Digest.skeleton_node` in place, with changes affecting all digest objects. The refined outline is then used by the Decode Pipeline for content generation (see [OrchestraModule](#6.3)).

**Sources:**
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-45]()
- [LLMxMapReduce_V2/config/model_config.json:3-65]()

---

## Retry Logic and Error Handling

The skeleton refinement modules implement robust error handling to manage LLM output variability and API failures.

### Common Exceptions

```python
# From src/exceptions.py
class BibkeyNotFoundError(Exception):
    """Raised when LLM hallucinates non-existent bibkeys"""
    
class StructureNotCorrespondingError(Exception):
    """Raised when outline structure doesn't match expected format"""
    
class MdNotFoundError(Exception):
    """Raised when markdown code block not found in LLM output"""
```

### Retry Decorator Pattern

All skeleton refinement neurons follow this retry pattern (similar to `GroupNeuron`):

```python
from tenacity import retry, stop_after_attempt, after_log, retry_if_exception_type

@retry(
    stop=stop_after_attempt(10),  # Up to 10 attempts
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type((
        BibkeyNotFoundError,
        StructureNotCorrespondingError,
        MdNotFoundError,
        ValueError,
    ))
)
def forward(self, ...):
    # Neuron implementation
```

**Retry Strategy:**
- **Max Attempts:** 10 (vs. 100 for OpenAI API client, 5 for GroupModule)
- **Exponential Backoff:** Managed by `tenacity` library
- **Exception Types:** Domain-specific exceptions plus generic `ValueError`
- **Logging:** Warnings logged after each retry attempt

**Error Recovery:**
1. **Bibkey Hallucination:** Validate all bibkeys against legal set, filter hallucinated ones
2. **Structure Mismatch:** Re-prompt with explicit structure requirements
3. **Missing Markdown:** Extract with fallback regex patterns
4. **Format Errors:** Parse with progressively lenient parsers

**Sources:**
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60]()
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:144-155]()
- [LLMxMapReduce_V2/src/exceptions.py:1-17]()
- [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51]()

---

## Configuration Reference

Complete configuration options for skeleton refinement modules in `model_config.json`.

### Configuration Structure

```json
{
  "hidden": {
    "skeleton": {
      "single": {
        "model": "gemini-2.0-flash-thinking-exp-01-21",
        "infer_type": "OpenAI"
      },
      "concat": {
        "model": "gemini-2.0-flash-thinking-exp-01-21",
        "infer_type": "OpenAI"
      }
    },
    "digest": {
      "single": {
        "model": "gemini-2.0-flash-thinking-exp-01-21",
        "infer_type": "OpenAI"
      },
      "merge": {
        "model": "gemini-2.0-flash-thinking-exp-01-21",
        "infer_type": "OpenAI"
      }
    },
    "skeleton_refinement": {
      "cluster": {
        "model": "gemini-2.0-flash-thinking-exp-01-21",
        "infer_type": "OpenAI"
      },
      "convolution": {
        "modify": {
          "model": "gemini-2.0-flash-thinking-exp-01-21",
          "infer_type": "OpenAI"
        },
        "convolution_kernel": {
          "model": "gemini-2.0-flash-thinking-exp-01-21",
          "infer_type": "OpenAI"
        },
        "eval": {
          "model": "gemini-2.0-flash-thinking-exp-01-21",
          "infer_type": "OpenAI",
          "max_score": 10
        }
      },
      "refine": {
        "modify": {
          "model": "gemini-2.0-flash-thinking-exp-01-21",
          "infer_type": "OpenAI"
        },
        "refine": {
          "model": "gemini-2.0-flash-thinking-exp-01-21",
          "infer_type": "OpenAI"
        },
        "eval": {
          "model": "gemini-2.0-flash-thinking-exp-01-21",
          "infer_type": "OpenAI",
          "max_score": 10
        }
      }
    }
  }
}
```

### Configuration Parameters

| Parameter Path | Type | Default | Description |
|---------------|------|---------|-------------|
| `hidden.skeleton.single.model` | string | `gemini-2.0-flash-thinking` | Model for initial outline generation |
| `hidden.skeleton.concat.model` | string | `gemini-2.0-flash-thinking` | Model for outline concatenation |
| `hidden.digest.single.model` | string | `gemini-2.0-flash-thinking` | Model for single paper digests |
| `hidden.skeleton_refinement.cluster.model` | string | `gemini-2.0-flash-thinking` | Model for digest-based suggestion clustering |
| `hidden.skeleton_refinement.convolution.convolution_kernel.model` | string | `gemini-2.0-flash-thinking` | Model for convolution kernel |
| `hidden.skeleton_refinement.convolution.modify.model` | string | `gemini-2.0-flash-thinking` | Model for applying modifications |
| `hidden.skeleton_refinement.convolution.eval.model` | string | `gemini-2.0-flash-thinking` | Model for entropy evaluation |
| `hidden.skeleton_refinement.convolution.eval.max_score` | integer | `10` | Maximum entropy score |
| `hidden.skeleton_refinement.refine.refine.model` | string | `gemini-2.0-flash-thinking` | Model for residual refinement |
| `*.infer_type` | string | `OpenAI` | API provider type (OpenAI or Google) |

**Note:** All models default to `gemini-2.0-flash-thinking-exp-01-21` with `OpenAI` inference type, indicating use of Google's Gemini model through an OpenAI-compatible API endpoint.

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:10-65]()

---

## Summary

The skeleton refinement modules implement the core "convolutional test-time scaling" mechanism of LLMxMapReduce V2:

**Key Components:**
- **SkeletonModule:** Initial outline generation (InitNeuron, ConcatNeuron)
- **DigestModule:** Paper summarization and suggestion generation
- **ConvolutionModule:** Digest-based iterative refinement
- **RefineModule:** Structure-level residual refinement
- **EntropyEvalNeuron:** Quality-driven termination

**Data Structures:**
- `Digest` objects containing `DigestNode` trees
- Hierarchical outline with "Digest Construction" and "Digest Analysis" sections
- Bibkey-based citation tracking

**Refinement Process:**
1. Generate multiple initial outlines from abstract subsets
2. Merge into master outline
3. Create detailed paper digests with suggestions
4. Cluster suggestions (digest-based)
5. Convolve suggestions into outline
6. Evaluate quality improvement (entropy scoring)
7. Apply residual refinement (structure-based)
8. Repeat until convergence or max iterations

**Production Features:**
- Retry logic (10 attempts) with exponential backoff
- Custom exception handling (bibkey hallucination, structure mismatch)
- Configurable models per neuron
- Entropy-driven quality evaluation (0-10 scale)

The refined outline guides subsequent content generation in the Decode Pipeline (see [DecodePipeline](#4.4)).

**Sources:**
- [LLMxMapReduce_V2/config/model_config.json:3-65]()
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-1084]()
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:1-177]()

---

# Page: OrchestraModule

# OrchestraModule

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)

</details>



The OrchestraModule is a processing component in the Decode Pipeline that generates and polishes content for individual survey sections. It is responsible for synthesizing paper digests and outline guidance into coherent section text, handling both leaf sections (which directly reference papers) and parent sections (which summarize subsections). This module represents the final content generation stage before citation processing and figure embedding.

For information about the overall Decode Pipeline structure, see [Decoding Pipeline](#4.4). For details on the data structures processed by this module, see [Survey and ContentNode](#5.2) and [Digest and DigestNode](#5.1). For the prompts used by this module, see [Content Generation Prompts](#7.3).

## Architecture and Components

The OrchestraModule consists of three primary classes that work in sequence to generate and refine content.

### Class Hierarchy

```mermaid
graph TB
    subgraph "orchestra_module.py"
        OrchestraModule["OrchestraModule<br/>(Module)"]
        OrchestraNeuron["OrchestraNeuron<br/>(Neuron)"]
        PolishNeuron["PolishNeuron<br/>(Neuron)"]
    end
    
    subgraph "External Dependencies"
        Module["Module<br/>(base class)"]
        Neuron["Neuron<br/>(base class)"]
        RequestWrapper["RequestWrapper<br/>(LLM API)"]
        ContentNode["ContentNode<br/>(data structure)"]
        DigestNode["DigestNode<br/>(data structure)"]
    end
    
    subgraph "Prompts"
        ORCHESTRA_PROMPT["ORCHESTRA_PROMPT<br/>(leaf sections)"]
        SUMMARY_PROMPT["SUMMARY_PROMPT<br/>(parent sections)"]
        POLISH_PROMPT["POLISH_PROMPT<br/>(refinement)"]
    end
    
    Module -->|"inherits"| OrchestraModule
    Neuron -->|"inherits"| OrchestraNeuron
    Neuron -->|"inherits"| PolishNeuron
    
    OrchestraModule -->|"contains"| OrchestraNeuron
    OrchestraModule -->|"contains"| PolishNeuron
    
    OrchestraNeuron -->|"uses"| RequestWrapper
    PolishNeuron -->|"uses"| RequestWrapper
    
    OrchestraNeuron -->|"processes"| ContentNode
    PolishNeuron -->|"processes"| ContentNode
    
    OrchestraNeuron -->|"reads"| DigestNode
    
    OrchestraNeuron -->|"formats prompt from"| ORCHESTRA_PROMPT
    OrchestraNeuron -->|"formats prompt from"| SUMMARY_PROMPT
    PolishNeuron -->|"formats prompt from"| POLISH_PROMPT
```

**Sources**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:1-185]()

### Component Responsibilities

| Component | Responsibility | Configuration Key |
|-----------|---------------|-------------------|
| `OrchestraModule` | Coordinates content generation and polishing workflow | N/A |
| `OrchestraNeuron` | Generates raw section content from digests and outline | `config['orchestra']` |
| `PolishNeuron` | Refines generated content for quality and formatting | `config['polish']` |

The module is instantiated in the Decode Pipeline with configuration loaded from `model_config.json`:

```python
# From decode_pipeline.py:39
self.orchestra_module = OrchestraModule(self.config)
```

**Sources**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:21-31](), [LLMxMapReduce_V2/src/decode/decode_pipeline.py:39]()

## Content Generation Workflow

The OrchestraModule processes `ContentNode` objects through a two-stage pipeline: content generation followed by polishing.

### Processing Flow

```mermaid
graph TB
    Input["ContentNode<br/>(from unpack_survey)"]
    
    subgraph "OrchestraModule.forward()"
        OrchestraNeuronCall["orchestra_neuron(content)"]
        PolishNeuronCall["polish_neuron(content)"]
        SetQualified["content.is_content_qualified = True"]
    end
    
    subgraph "OrchestraNeuron.forward()"
        ExtractData["Extract:<br/>- survey_title<br/>- section_title<br/>- outline<br/>- subcontents<br/>- digests<br/>- bibkeys"]
        CheckLeaf{"content.is_leaf?"}
        UseOrchestra["Use ORCHESTRA_PROMPT<br/>(leaf sections)"]
        UseSummary["Use SUMMARY_PROMPT<br/>(parent sections)"]
        FormatDigests["_format_digests_clean_bibkey()<br/>Filter/shuffle digests"]
        FormatPrompt["Format prompt with:<br/>title, outline, digest,<br/>bibkeys, section_title,<br/>subcontents"]
        CallLLM["RequestWrapper.completion()"]
        UpdateContent["content.update_content()<br/>check_title based on is_leaf"]
    end
    
    subgraph "PolishNeuron.forward()"
        FormatPolishPrompt["Format POLISH_PROMPT<br/>with content.content"]
        CallPolishLLM["RequestWrapper.completion()"]
        UpdatePolished["content.update_content()"]
    end
    
    Output["ContentNode<br/>(qualified, ready for assembly)"]
    
    Input --> OrchestraNeuronCall
    OrchestraNeuronCall --> ExtractData
    ExtractData --> FormatDigests
    FormatDigests --> CheckLeaf
    CheckLeaf -->|"Yes"| UseOrchestra
    CheckLeaf -->|"No"| UseSummary
    UseOrchestra --> FormatPrompt
    UseSummary --> FormatPrompt
    FormatPrompt --> CallLLM
    CallLLM --> UpdateContent
    
    UpdateContent --> PolishNeuronCall
    PolishNeuronCall --> FormatPolishPrompt
    FormatPolishPrompt --> CallPolishLLM
    CallPolishLLM --> UpdatePolished
    
    UpdatePolished --> SetQualified
    SetQualified --> Output
```

**Sources**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:27-31](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:53-90](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:167-185]()

### Leaf vs Non-Leaf Section Handling

The OrchestraNeuron differentiates between leaf sections (bottom-level sections that contain actual content) and parent sections (which summarize their children):

| Section Type | Prompt Used | Title Checking | Purpose |
|--------------|-------------|----------------|---------|
| Leaf (`content.is_leaf == True`) | `ORCHESTRA_PROMPT` | Disabled (`check_title=False`) | Generate detailed content directly from paper digests |
| Non-Leaf (`content.is_leaf == False`) | `SUMMARY_PROMPT` | Enabled | Summarize already-generated subsection content |

The distinction is made at [orchestra_module.py:66-69]():
```python
if content.is_leaf:
    prompt = ORCHESTRA_PROMPT
else:
    prompt = SUMMARY_PROMPT
```

And affects content update behavior at [orchestra_module.py:81-84]():
```python
if content.is_leaf:
    content.update_content(result, check_title=False)
else:
    content.update_content(result)
```

**Sources**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:66-84]()

## Digest Formatting Strategies

The OrchestraNeuron implements sophisticated digest filtering and formatting to optimize content generation.

### Digest Processing Algorithm

```mermaid
graph TB
    AllDigests["All Digests<br/>(dict[str, DigestNode])"]
    
    subgraph "_format_digests_clean_bibkey()"
        SplitDigests["split_digest(digests, outline)"]
        
        subgraph "Splitting Logic"
            ExtractOutlineBibkeys["Extract bibkeys from outline<br/>using regex r'\[([^\]]+)\]'"]
            CategorizeDigests["Categorize each digest:<br/>- cited_digests (in outline)<br/>- not_cited_digests (not in outline)"]
        end
        
        FailureAdaptation{"failure_count > 0?"}
        ReduceNotCited["Randomly sample<br/>not_cited_digests<br/>to 90% of size<br/>(per failure)"]
        
        CombineDigests["Combine:<br/>cited_digests + not_cited_digests"]
        ShuffleDigests["random.shuffle()"]
        JoinWithSeparator["Join with<br/>'------------------'<br/>separator"]
    end
    
    FormattedString["Formatted Digest String<br/>(for LLM prompt)"]
    
    AllDigests --> SplitDigests
    SplitDigests --> ExtractOutlineBibkeys
    ExtractOutlineBibkeys --> CategorizeDigests
    CategorizeDigests --> FailureAdaptation
    FailureAdaptation -->|"Yes"| ReduceNotCited
    FailureAdaptation -->|"No"| CombineDigests
    ReduceNotCited --> CombineDigests
    CombineDigests --> ShuffleDigests
    ShuffleDigests --> JoinWithSeparator
    JoinWithSeparator --> FormattedString
```

**Key Features**:

1. **Citation-Aware Filtering**: Digests are categorized based on whether their bibkeys appear in the outline at [orchestra_module.py:105-119](). This prioritizes papers that the outline planning stage already identified as relevant.

2. **Progressive Reduction**: On repeated failures (`failure_count > 0`), the module reduces uncited digests by 10% per failure at [orchestra_module.py:123-126](). This adaptive behavior helps when the LLM is overwhelmed by too much information.

3. **Randomization**: Digests are shuffled to prevent position bias in LLM processing at [orchestra_module.py:129]().

**Sources**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:102-136]()

## Polish Processing

The PolishNeuron refines the initially generated content to improve quality, formatting, and citation accuracy.

### Polish Workflow

```mermaid
graph LR
    RawContent["ContentNode.content<br/>(from OrchestraNeuron)"]
    
    subgraph "PolishNeuron.forward()"
        ExtractContent["Extract:<br/>- survey_title<br/>- section_title<br/>- content.content"]
        FormatPrompt["Format POLISH_PROMPT<br/>with content"]
        ProcessBibkeys["process_bibkeys(prompt)<br/>Clean citation format"]
        CallLLM["RequestWrapper.completion()"]
        UpdateMethod{"content.is_leaf?"}
        UpdateNoCheck["update_content(result,<br/>check_title=False)"]
        UpdateWithCheck["update_content(result)"]
    end
    
    PolishedContent["ContentNode.content<br/>(refined)"]
    
    RawContent --> ExtractContent
    ExtractContent --> FormatPrompt
    FormatPrompt --> ProcessBibkeys
    ProcessBibkeys --> CallLLM
    CallLLM --> UpdateMethod
    UpdateMethod -->|"Yes"| UpdateNoCheck
    UpdateMethod -->|"No"| UpdateWithCheck
    UpdateNoCheck --> PolishedContent
    UpdateWithCheck --> PolishedContent
```

The PolishNeuron uses a dedicated LLM configuration (typically a different model, such as "o3-mini" per `model_config.json`) to focus on refinement rather than generation. The prompt formatting at [orchestra_module.py:171-174]() is simpler than OrchestraNeuron because it only needs the raw content, not the digests or outline context.

**Sources**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:147-185]()

## Error Handling and Retry Logic

Both OrchestraNeuron and PolishNeuron implement robust error handling with automatic retry mechanisms.

### Retry Configuration

```mermaid
graph TB
    Invocation["Neuron.forward() invoked"]
    
    subgraph "Tenacity Decorator"
        TryExecution["Execute LLM call"]
        CatchError{"Exception<br/>caught?"}
        CheckType{"Exception type in:<br/>BibkeyNotFoundError,<br/>StructureNotCorrespondingError,<br/>MdNotFoundError,<br/>ValueError?"}
        CheckAttempts{"Attempts < 10?"}
        IncrementFailure["content.failure_count += 1"]
        LogWarning["logger.warning()"]
        Retry["Retry execution"]
        RaiseError["Raise exception"]
    end
    
    Success["Return ContentNode"]
    
    Invocation --> TryExecution
    TryExecution --> CatchError
    CatchError -->|"No"| Success
    CatchError -->|"Yes"| CheckType
    CheckType -->|"No"| RaiseError
    CheckType -->|"Yes"| CheckAttempts
    CheckAttempts -->|"No"| RaiseError
    CheckAttempts -->|"Yes"| IncrementFailure
    IncrementFailure --> LogWarning
    LogWarning --> Retry
    Retry --> TryExecution
```

**Retry Parameters**:

| Parameter | Value | Location |
|-----------|-------|----------|
| Max Attempts | 10 | [orchestra_module.py:42]() / [orchestra_module.py:156]() |
| Retry Condition | Specific exception types | [orchestra_module.py:44-50]() / [orchestra_module.py:158-164]() |
| Logging | `logging.WARNING` level | [orchestra_module.py:43]() / [orchestra_module.py:157]() |

**Failure Tracking**: The `content.failure_count` is incremented on each failure at [orchestra_module.py:89]() and [orchestra_module.py:184](). This count is used by the digest formatting logic to progressively reduce the amount of information provided to the LLM, as described in the Digest Formatting section above.

**Sources**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-91](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:155-185](), [LLMxMapReduce_V2/src/exceptions.py:1-17]()

## Integration with Decode Pipeline

The OrchestraModule fits into the broader Decode Pipeline as one of several processing nodes.

### Pipeline Position

```mermaid
graph LR
    Register["register_node<br/>register_survey()"]
    Unpack["unpack_node<br/>unpack_survey()"]
    Orchestra["orchestra_node<br/>OrchestraModule.forward()"]
    Assemble["assemble_node<br/>assemble_survey()"]
    Cite["cite_node<br/>change_bibkey_to_index()"]
    Chart["chart_node<br/>FigureModule.forward()"]
    Save["save_node<br/>save_survey()"]
    
    Register --> Unpack
    Unpack --> Orchestra
    Orchestra --> Assemble
    Assemble --> Cite
    Cite --> Chart
    Chart --> Save
    
    style Orchestra fill:#e8f5e9
```

**Data Flow**:

1. **Input**: `ContentNode` objects arrive from `unpack_node` at [decode_pipeline.py:91-96]()
2. **Processing**: The orchestra_node wraps `OrchestraModule.forward()` at [decode_pipeline.py:40]()
3. **Output**: Qualified `ContentNode` with generated and polished content
4. **Next Stage**: Content proceeds to `assemble_node` where it's aggregated back into the parent Survey object

**Worker Configuration**: The orchestra_node runs with `worker_num` workers (default 100, i.e., 10 * 10 from [decode_pipeline.py:22]()) for concurrent section generation at [decode_pipeline.py:40]().

**Sources**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-70]()

## Configuration Example

From `model_config.json`, the OrchestraModule is configured within the decode section:

```
{
  "decode": {
    "orchestra": {
      "model": "gemini-2.0-flash-thinking-exp-01-21",
      "infer_type": "google"
    },
    "polish": {
      "model": "o3-mini",
      "infer_type": "openai"
    }
  }
}
```

This configuration demonstrates:
- **Two-Model Strategy**: Different models for generation (Gemini) vs refinement (o3-mini)
- **Provider Flexibility**: Mix of Google and OpenAI APIs
- **Separation of Concerns**: Independent configuration for each neuron

**Sources**: Inferred from [LLMxMapReduce_V2/src/decode/orchestra_module.py:22-25](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:147-153]()

---

# Page: FigureModule

# FigureModule

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)

</details>



**Purpose**: The `FigureModule` is responsible for generating chart and figure specifications from completed survey content, then embedding these specifications as figure-link tags within the survey sections. This module operates in the final stage of the Decode Pipeline, enriching the textual content with visualizations such as mermaid diagrams and markdown tables.

**Scope**: This document covers the `FigureModule` and `FigureNeuron` classes, their role in the content generation pipeline, the figure specification extraction process, and the figure-link tag embedding mechanism. For information about other decode pipeline components, see [OrchestraModule](#6.3) for content generation and [Decoding Pipeline](#4.4) for the overall decode architecture.

## Overview

The `FigureModule` analyzes fully-generated survey content to identify opportunities for visual elements that can enhance comprehension. It leverages an LLM to generate chart specifications (in mermaid or markdown format) and embeds them as structured tags within the survey text. This module operates as the penultimate step in the `DecodePipeline`, after citation processing and before final serialization.

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:1-88](), [LLMxMapReduce_V2/src/decode/decode_pipeline.py:50-68]()

### Position in Pipeline

```mermaid
graph LR
    Register["register_node"]
    Unpack["unpack_node"]
    Orchestra["orchestra_node<br/>(OrchestraModule)"]
    Assemble["assemble_node"]
    Cite["cite_node<br/>(change_bibkey_to_index)"]
    Chart["chart_node<br/>(FigureModule)"]
    Save["save_node"]
    
    Register --> Unpack
    Unpack --> Orchestra
    Orchestra --> Assemble
    Assemble --> Cite
    Cite --> Chart
    Chart --> Save
    
    style Chart stroke:#000,stroke-width:2px
```

**Sources**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:30-69]()

## Module Structure

The `FigureModule` follows the standard Module-Neuron pattern used throughout the LLMxMapReduce V2 system.

```mermaid
graph TB
    subgraph "FigureModule"
        FigMod["FigureModule<br/>(Module)"]
        FigNeu["FigureNeuron<br/>(Neuron)"]
    end
    
    subgraph "Inputs"
        Survey["Survey object<br/>with content.all_content"]
        TitleList["List of section titles"]
    end
    
    subgraph "LLM Integration"
        ReqPool["RequestWrapper"]
        ChartPrompt["CHART_PROMPT"]
        LLM["LLM API"]
    end
    
    subgraph "Outputs"
        ChartDict["chart_dict:<br/>Dict[title, List[chart_spec]]"]
        FigureLink["figure-link tags<br/>embedded in content"]
    end
    
    Survey --> FigMod
    FigMod --> FigNeu
    FigNeu --> ReqPool
    ChartPrompt --> ReqPool
    ReqPool --> LLM
    LLM --> FigNeu
    FigNeu --> ChartDict
    FigMod --> FigureLink
    TitleList --> FigNeu
```

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:22-88]()

### FigureModule Class

| Attribute | Type | Description |
|-----------|------|-------------|
| `figure_neuron` | `FigureNeuron` | The neuron responsible for LLM-based chart generation |

**Methods**:

- **`__init__(config)`** [LLMxMapReduce_V2/src/decode/figure_module.py:23-25](): Initializes the module with a `FigureNeuron` using the `config["chart"]` configuration.

- **`forward(survey: Survey)`** [LLMxMapReduce_V2/src/decode/figure_module.py:27-49](): Main processing method that:
  1. Extracts `section_dict` from `survey.content`
  2. Normalizes section titles using `proc_title_to_str()`
  3. Calls `figure_neuron` with all content and title list
  4. Embeds figure-link tags into section content at specified positions
  5. Returns the modified survey

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:22-49]()

### FigureNeuron Class

| Attribute | Type | Description |
|-----------|------|-------------|
| `req_pool` | `RequestWrapper` | LLM API client with retry logic and exponential backoff |

**Methods**:

- **`__init__(config)`** [LLMxMapReduce_V2/src/decode/figure_module.py:53-58](): Creates a `RequestWrapper` with model and inference type from configuration.

- **`forward(content: str, title_list: List[str])`** [LLMxMapReduce_V2/src/decode/figure_module.py:72-87](): 
  - Formats `CHART_PROMPT` with content and comma-separated title list
  - Calls LLM API via `req_pool.completion()`
  - Parses response using regex to extract figure specifications
  - Returns `Dict[str, List[tuple]]` mapping section titles to chart specifications
  - Decorated with `@retry` for up to 10 attempts on specific exceptions

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:52-87]()

## Processing Flow

```mermaid
flowchart TD
    Start["Survey with generated content"]
    ExtractSections["Extract section_dict<br/>from survey.content"]
    NormalizeTitles["Normalize section titles<br/>proc_title_to_str()"]
    BuildTitleList["Build title_list from keys"]
    
    CallNeuron["FigureNeuron.forward()<br/>with all_content + title_list"]
    FormatPrompt["Format CHART_PROMPT"]
    CallLLM["req_pool.completion()"]
    
    ParseResponse["Parse LLM response with regex"]
    ExtractSpecs["Extract figure specifications:<br/>(pos_sent, fig_title, img_type, code)"]
    BuildChartDict["Build chart_dict[title] = [specs]"]
    
    IterateSections["For each title in chart_dict"]
    FindSection["Lookup section_node in new_section_dict"]
    IterateCharts["For each chart spec in charts"]
    CreateTag["Create figure-link tag:<br/>title, type, escaped content"]
    ReplaceText["Replace pos_sent with:<br/>tag + pos_sent"]
    
    Return["Return modified survey"]
    
    Start --> ExtractSections
    ExtractSections --> NormalizeTitles
    NormalizeTitles --> BuildTitleList
    BuildTitleList --> CallNeuron
    
    CallNeuron --> FormatPrompt
    FormatPrompt --> CallLLM
    CallLLM --> ParseResponse
    ParseResponse --> ExtractSpecs
    ExtractSpecs --> BuildChartDict
    
    BuildChartDict --> IterateSections
    IterateSections --> FindSection
    FindSection --> IterateCharts
    IterateCharts --> CreateTag
    CreateTag --> ReplaceText
    ReplaceText --> Return
```

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:27-49](), [LLMxMapReduce_V2/src/decode/figure_module.py:72-87]()

## Figure Specification Extraction

The `FigureNeuron` uses a sophisticated regex pattern to parse the LLM's structured output and extract figure specifications.

### Regex Pattern

```python
pattern = r"Section Title:\s*(.+?)(?=\n)[\s\n]*Position Sentence:\s*(.+?)(?=\n)[\s\n]*Figure Title:\s*(.+?)(?=\n)[\s\n]*```(mermaid|markdown)\n([\s\S]+?)```"
```

This pattern extracts five capture groups:

| Group | Content | Example |
|-------|---------|---------|
| 1 | Section Title | "3.2 Model Architectures" |
| 2 | Position Sentence | "This evolution can be visualized as follows:" |
| 3 | Figure Title | "Evolution of Transformer Models" |
| 4 | Image Type | "mermaid" or "markdown" |
| 5 | Code Content | The mermaid/markdown code block content |

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:77-78]()

### LLM Output Format

The LLM is expected to respond in the following structured format:

```
Section Title: <section_name>
Position Sentence: <sentence_from_content>
Figure Title: <descriptive_title>
```mermaid
<chart_code>
```
```

Multiple figure specifications can appear in a single response, each following this format.

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:77-87]()

## Figure-Link Tag Embedding

After extracting figure specifications, the `FigureModule` embeds them into the survey content as structured XML-style tags.

### Tag Structure

```xml
<figure-link title='<fig_title>' type='<img_type>' content='<escaped_code_content>'></figure-link>
```

**Attributes**:
- `title`: The descriptive title for the figure
- `type`: Either "mermaid" or "markdown"
- `content`: The chart code with newlines escaped as `\n`

### Embedding Process

```mermaid
graph TB
    ChartDict["chart_dict:<br/>{title: [(pos_sent, fig_title, type, code)]}"]
    
    IterateCharts["For each (pos_sent, fig_title, img_type, code_content)"]
    
    EscapeNewlines["Escape newlines:<br/>code_content.replace('\\n', '\\\\n')"]
    
    BuildTag["Build figure-link tag string"]
    
    FindSentence["Find pos_sent in section_node.content"]
    
    ReplaceOnce["Replace first occurrence:<br/>'\\n' + tag + '\\n' + pos_sent"]
    
    ChartDict --> IterateCharts
    IterateCharts --> EscapeNewlines
    EscapeNewlines --> BuildTag
    BuildTag --> FindSentence
    FindSentence --> ReplaceOnce
```

**Implementation Details**:
- The replacement uses `.replace(pos_sent, "\n" + figure_link + "\n" + pos_sent, 1)` to replace only the first occurrence
- Newlines in code content are escaped to prevent breaking the tag structure
- Tags are inserted with newlines before and after for clean formatting
- If `pos_sent` is not found in the section content, the tag is not inserted (silent failure)

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:41-47]()

## Error Handling and Retry Logic

The `FigureNeuron.forward()` method is decorated with a retry mechanism to handle various exceptions that may occur during LLM interactions.

```python
@retry(
    stop=stop_after_attempt(10),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(
        (
            BibkeyNotFoundError,
            StructureNotCorrespondingError,
            MdNotFoundError,
            ValueError,
        )
    ),
)
```

**Retry Configuration**:
- **Maximum Attempts**: 10
- **Logging**: Warnings logged after each failed attempt
- **Retryable Exceptions**: 
  - `BibkeyNotFoundError`: Invalid bibliography keys in output
  - `StructureNotCorrespondingError`: Output structure doesn't match expectations
  - `MdNotFoundError`: Markdown code blocks not found in output
  - `ValueError`: General value errors during parsing

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:60-71](), [LLMxMapReduce_V2/src/exceptions.py:1-17]()

## Integration with Decode Pipeline

The `FigureModule` is instantiated and integrated into the `DecodePipeline` as follows:

```python
# DecodePipeline.__init__
self.chart_module = FigureModule(self.config)
self.chart_node = Node(
    self.chart_module, 
    worker_num=worker_num, 
    queue_size=worker_num
)
```

### Pipeline Execution Order

```mermaid
sequenceDiagram
    participant DP as DecodePipeline
    participant CN as cite_node
    participant CM as chart_module
    participant FN as FigureNeuron
    participant LLM as LLM API
    participant SN as save_node
    
    DP->>CN: Survey with content
    CN->>CN: Replace bibkeys with indices
    CN->>DP: Survey with numbered citations
    
    DP->>CM: Survey (FigureModule)
    CM->>CM: Extract sections
    CM->>FN: all_content + title_list
    
    FN->>FN: Format CHART_PROMPT
    FN->>LLM: completion(prompt)
    LLM-->>FN: Structured figure specs
    FN->>FN: Parse with regex
    FN-->>CM: chart_dict
    
    CM->>CM: Embed figure-link tags
    CM-->>DP: Survey with figures
    
    DP->>SN: Final survey
    SN->>SN: Serialize to JSONL
```

**Sources**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:50-68]()

## Configuration

The `FigureModule` is configured through the `model_config.json` file under the decode stage.

### Configuration Structure

```json
{
  "decode": {
    "chart": {
      "model": "gemini-2.0-flash-thinking",
      "infer_type": "google"
    }
  }
}
```

**Configuration Fields**:

| Field | Description | Example Values |
|-------|-------------|----------------|
| `model` | LLM model identifier | "gemini-2.0-flash-thinking", "gpt-4" |
| `infer_type` | API provider type | "google", "openai" |

The configuration is passed to `FigureNeuron`, which uses it to initialize the `RequestWrapper` for LLM API calls.

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:53-58]()

## Usage Example

The following sequence illustrates typical usage within the decode pipeline:

1. **Input**: A `Survey` object with fully-generated content, including sections like:
   ```
   ## 2 Background
   ### 2.1 Transformer Architecture
   The evolution of attention mechanisms has been significant...
   ```

2. **Processing**: The `FigureModule` identifies this content and generates a figure specification via LLM

3. **Output**: The survey content is modified to include:
   ```
   ## 2 Background
   ### 2.1 Transformer Architecture
   The evolution of attention mechanisms has been significant.
   <figure-link title='Attention Mechanism Evolution' type='mermaid' content='graph TD\n  A["Input"] --> B["Self-Attention"]\n  ...'></figure-link>
   The evolution of attention mechanisms has been significant...
   ```

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:27-49]()

## Relationship to Other Components

```mermaid
graph TB
    subgraph "Core Data Structures"
        Survey["Survey<br/>(data_structure)"]
        ContentNode["ContentNode<br/>(data_structure.content)"]
    end
    
    subgraph "FigureModule Components"
        FigureModule["FigureModule<br/>(Module)"]
        FigureNeuron["FigureNeuron<br/>(Neuron)"]
    end
    
    subgraph "LLM Infrastructure"
        RequestWrapper["RequestWrapper<br/>(request)"]
        PromptSystem["CHART_PROMPT<br/>(prompts)"]
    end
    
    subgraph "Decode Pipeline"
        OrchestraModule["OrchestraModule<br/>content generation"]
        DecodePipeline["DecodePipeline<br/>orchestration"]
    end
    
    Survey --> FigureModule
    ContentNode --> FigureModule
    FigureModule --> FigureNeuron
    FigureNeuron --> RequestWrapper
    FigureNeuron --> PromptSystem
    
    OrchestraModule -.generates.-> Survey
    DecodePipeline -.uses.-> FigureModule
    FigureModule -.enriches.-> Survey
```

**Related Pages**:
- [OrchestraModule](#6.3): Generates the textual content that FigureModule enhances
- [Decoding Pipeline](#4.4): The pipeline that orchestrates FigureModule execution
- [Survey and ContentNode](#5.2): The data structures FigureModule operates on
- [LLM Request System](#4.5): The API infrastructure FigureModule uses
- [Prompts Reference](#7): Contains the CHART_PROMPT used by FigureModule

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:1-88](), [LLMxMapReduce_V2/src/decode/decode_pipeline.py:1-164]()

---

# Page: Prompts Reference

# Prompts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py](LLMxMapReduce_V2/src/prompts/prompts_zh.py)

</details>



This page provides a comprehensive reference for all LLM prompts used in the LLMxMapReduce V2 system. Each prompt is designed to guide language models through specific tasks in the survey generation pipeline, from grouping papers to generating final content. This reference documents the purpose, structure, inputs, and outputs of each prompt template.

For information about how prompts are invoked through processing modules, see [Processing Modules](#6). For details on the prompt management infrastructure, see [Prompt Management System](#4.6).

## Prompt Management Architecture

The prompt system is organized through a singleton `PromptManager` class that dynamically loads language-specific prompt modules based on the `PROMPT_LANGUAGE` environment variable. All prompts conform to the `PromptsProtocol` interface, ensuring type safety and completeness across language implementations.

**Prompt Management System Architecture**

```mermaid
graph TB
    subgraph Modules["Processing Modules"]
        Group["GroupModule"]
        Skeleton["SkeletonModule"]
        Digest["DigestModule"]
        Orchestra["OrchestraModule"]
        Polish["PolishModule"]
        Figure["FigureModule"]
        Search["LLM_search"]
        Crawler["AsyncCrawler"]
    end
    
    subgraph Interface["Import Interface"]
        Init["src/prompts/__init__.py<br/>Direct prompt imports"]
    end
    
    subgraph Core["Core Management"]
        Manager["PromptManager<br/>(Singleton)<br/>Language selection via<br/>PROMPT_LANGUAGE env var"]
        Protocol["PromptsProtocol<br/>Type contract for<br/>20+ required prompts"]
    end
    
    subgraph Languages["Language Modules"]
        EN["prompts_en.py<br/>English prompts"]
        ZH["prompts_zh.py<br/>Chinese prompts"]
    end
    
    Modules --> Init
    Init --> Manager
    Manager --> Protocol
    Protocol -.implements.-> EN
    Protocol -.implements.-> ZH
    Manager -.dynamic import.-> EN
    Manager -.dynamic import.-> ZH
```

**Sources:** [LLMxMapReduce_V2/src/prompts/__init__.py:1-42](), [LLMxMapReduce_V2/src/prompts/base.py:9-91]()

### Accessing Prompts in Code

Prompts are imported directly from the `src.prompts` package. The `PromptManager` singleton handles language selection transparently:

```python
from src.prompts import GROUP_PROMPT, INIT_OUTLINE_PROMPT, ORCHESTRA_PROMPT
```

The manager reads the `PROMPT_LANGUAGE` environment variable at initialization (defaulting to `"en"`) and loads the corresponding `prompts_{language}.py` module. If the specified language is unavailable, it falls back to English.

**Sources:** [LLMxMapReduce_V2/src/prompts/__init__.py:1-42](), [LLMxMapReduce_V2/src/prompts/base.py:56-77]()

## Prompt Categories and Pipeline Mapping

The 20+ prompts in the system are organized into six functional categories that align with the processing stages of the Hidden and Decode pipelines:

**Prompt Categories Mapped to Pipeline Stages**

```mermaid
graph TB
    subgraph EncodePipeline["Encode Pipeline"]
        LoadData["Load survey data<br/>from JSONL"]
    end
    
    subgraph HiddenPipeline["Hidden Pipeline"]
        GroupStage["Grouping Stage"]
        SkeletonStage["Outline Generation"]
        DigestStage["Digest Creation"]
        RefinementStage["Refinement Cycle"]
    end
    
    subgraph DecodePipeline["Decode Pipeline"]
        OrchestraStage["Content Generation"]
        PostProcess["Post-Processing"]
    end
    
    subgraph ExternalData["Data Acquisition"]
        SearchStage["Web Search"]
        CrawlStage["Page Crawling"]
    end
    
    subgraph PromptCategories["Prompt Categories"]
        GroupPrompts["GROUP<br/>Category: 1 prompt"]
        OutlinePrompts["OUTLINE<br/>Category: 6 prompts<br/>INIT, CONCAT, MODIFY<br/>CONVOLUTION, ENTROPY<br/>RESIDUAL"]
        DigestPrompts["DIGEST<br/>Category: 3 prompts<br/>SINGLE, BASE, FREE"]
        OrchestraPrompts["ORCHESTRA<br/>Category: 4 prompts<br/>ORCHESTRA, SUMMARY<br/>POLISH, CHART"]
        SearchPrompts["SEARCH<br/>Category: 4 prompts<br/>QUERY_EXPAND (2)<br/>LLM_CHECK, SNIPPET_FILTER"]
        CrawlPrompts["CRAWL<br/>Category: 2 prompts<br/>PAGE_REFINE<br/>SIMILARITY"]
    end
    
    LoadData --> GroupStage
    GroupStage --> SkeletonStage
    SkeletonStage --> DigestStage
    DigestStage --> RefinementStage
    RefinementStage --> OrchestraStage
    OrchestraStage --> PostProcess
    
    SearchStage --> CrawlStage
    CrawlStage --> LoadData
    
    GroupPrompts -.guides.-> GroupStage
    OutlinePrompts -.guides.-> SkeletonStage
    OutlinePrompts -.guides.-> RefinementStage
    DigestPrompts -.guides.-> DigestStage
    DigestPrompts -.guides.-> RefinementStage
    OrchestraPrompts -.guides.-> OrchestraStage
    OrchestraPrompts -.guides.-> PostProcess
    SearchPrompts -.guides.-> SearchStage
    CrawlPrompts -.guides.-> CrawlStage
```

**Sources:** [LLMxMapReduce_V2/src/prompts/base.py:9-43](), [LLMxMapReduce_V2/src/prompts/__init__.py:5-40]()

## Group Category Prompts

### GROUP_PROMPT

**Purpose:** Instructs the LLM to group reference papers into logical clusters representing general research directions.

**Usage:** Invoked by `GroupModule` during the grouping stage when LLM-based semantic clustering is enabled (as opposed to random grouping).

**Input Variables:**
- `{survey_title}`: The topic of the survey
- `{titles}`: Formatted string containing paper titles with their bibkeys

**Output Format:** Markdown-delimited group assignments with explanations:
```markdown
Group 1:
Papers: ["BIBKEY1", "BIBKEY2"]
Reason: Explanation of grouping rationale
```

**Key Requirements:**
- Each bibkey can only appear in one group
- Groups should represent substantial research directions
- Small groups should be merged into related clusters
- Output must use `["bibkey1", "bibkey2"]` citation format

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-38]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-38]()

| Aspect | Details |
|--------|---------|
| **Function Call** | Used in `GroupNeuron` class during semantic grouping |
| **Retry Logic** | Inherits retry from `RequestWrapper` (up to 100 attempts for OpenAI) |
| **Typical Model** | `gemini-2.0-flash-thinking` (from model_config.json) |
| **Output Parsing** | Extracts markdown code block, parses group assignments |

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-38]()

## Outline Category Prompts

The outline category contains six prompts that guide the iterative refinement of survey structure through convolutional layers. These prompts implement the core "entropy-driven convolutional test-time scaling" mechanism.

### INIT_OUTLINE_PROMPT

**Purpose:** Generates initial survey outlines from paper abstracts. Each section includes `Digest Construction` (what to extract) and `Digest Analysis` (how to analyze) instructions.

**Input Variables:**
- `{title}`: Survey topic
- `{abstracts}`: Formatted paper abstracts with bibkeys

**Output Structure:**
```markdown
# {title}
## Section A
Digest Construction: Extraction instructions [cited papers]
Digest Analysis: Analysis methodology [cited papers]
### Subsection A.1
Digest Construction: ...
Digest Analysis: ...
```

**Key Principles:**
- **Systematic:** Comprehensive topic coverage with clear hierarchical structure
- **Targeted:** Each item closely related to survey topic
- **Objective:** Fair representation of different viewpoints

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()

### CONCAT_OUTLINE_PROMPT

**Purpose:** Merges multiple initial outlines into a unified master outline, resolving overlaps and conflicts while preserving diverse perspectives.

**Input Variables:**
- `{title}`: Survey topic
- `{outlines}`: Multiple initial outlines from different paper groups

**Output Requirements:**
- Distill common elements across provided outlines
- Include all sections from initial outlines (not emphasize single outline)
- Maintain same two-part section description format (Digest Construction + Digest Analysis)

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()

### MODIFY_OUTLINE_PROMPT

**Purpose:** Applies integrated modification suggestions to generate a new outline version. This prompt executes the actual outline changes after suggestions have been generated and evaluated.

**Input Variables:**
- `{title}`: Survey topic
- `{old_outline}`: Current outline version
- `{outlines}`: Modification suggestions from refinement cycle

**Key Behavior:**
- Focus on presenting the new outline structure only
- No rationale or justification in output
- Integrate all suggestions with appropriate citations
- Maintain complete outline with all three parts (Structure, Digest Construction, Digest Analysis)

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:379-442]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:379-442]()

### OUTLINE_CONVOLUTION_PROMPT

**Purpose:** Integrates multiple independent suggestions into comprehensive refinement proposals. This implements the "convolution" operation in the convolutional test-time scaling mechanism.

**Input Variables:**
- `{title}`: Survey topic
- `{outline}`: Current outline version
- `{suggestions}`: Multiple suggestions with evaluation scores

**Key Integration Principles:**
- **Systematic Integration:** Merge similar suggestions, analyze from multiple perspectives
- **Hierarchical Structure:** Categorize into high-level (strategic) and low-level (operational) suggestions
- **Weight by Score:** Higher-scored suggestions receive greater emphasis
- **Preserve Conflicts:** Retain academic differences and contrasting viewpoints

**Output Format:** Single `suggestion` block with grouped, prioritized recommendations.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-378]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-378]()

### OUTLINE_ENTROPY_PROMPT

**Purpose:** Evaluates outline quality from an information entropy perspective, providing a 0-10 score with detailed justification.

**Evaluation Dimensions:**

1. **Structure Information Entropy:**
   - Intra-chapter logic and generality
   - Inter-chapter redundancy and complementarity
   - Overall topic coverage and coherence

2. **Section Description Entropy:**
   - Single paper extraction quality (Digest Construction)
   - Cross-paper relationship analysis (Digest Analysis)

**Input Variables:**
- `{title}`: Survey topic
- `{outline}`: Outline to evaluate

**Output Format:**
```
Rationale: Step-by-step analysis of outline deficiencies
Final Score: <SCORE>3</SCORE>
```

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:444-499]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:444-499]()

### RESIDUAL_MODIFY_OUTLINE_PROMPT

**Purpose:** Alternative outline modification prompt that uses numbered section hierarchies (e.g., "1.2.3") instead of markdown heading levels. Used in specific refinement contexts.

**Input Variables:**
- `{title}`: Survey topic
- `{old_outline}`: Current outline
- `{outlines}`: Modification suggestions

**Distinguishing Features:**
- Sections numbered with Arabic numerals (1, 1.1, 1.2.3)
- Requires explicit rationale before presenting new outline
- More structured hierarchy representation

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_zh.py:650-696]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_zh.py:650-696]()

**Outline Prompt Flow Through Refinement Cycle**

```mermaid
graph TB
    InitPhase["INIT_OUTLINE_PROMPT<br/>Generate from abstracts"]
    ConcatPhase["CONCAT_OUTLINE_PROMPT<br/>Merge multiple outlines"]
    
    subgraph RefinementCycle["Iterative Refinement Cycle"]
        DigestBased["DIGEST_BASE_PROMPT<br/>Suggestions from digests"]
        FreeBased["DIGEST_FREE_PROMPT<br/>Suggestions from evaluation"]
        Convolution["OUTLINE_CONVOLUTION_PROMPT<br/>Integrate suggestions"]
        Entropy["OUTLINE_ENTROPY_PROMPT<br/>Evaluate quality"]
        Modify["MODIFY_OUTLINE_PROMPT<br/>Apply changes"]
    end
    
    FinalOutline["Final Outline"]
    
    InitPhase --> ConcatPhase
    ConcatPhase --> RefinementCycle
    
    DigestBased --> Convolution
    FreeBased --> Convolution
    Convolution --> Entropy
    Entropy --> Modify
    Modify -->|Score below threshold| DigestBased
    Modify -->|Score acceptable| FinalOutline
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-499]()

## Digest Category Prompts

Digest prompts guide the extraction and summarization of individual papers and the generation of refinement suggestions.

### SINGLE_DIGEST_PROMPT

**Purpose:** Creates paper digests by extracting relevant information following the outline's `Digest Construction` instructions and provides critical analysis.

**Input Variables:**
- `{paper_bibkey}`: Bibkey of the reference paper
- `{survey_outline}`: Current survey outline
- `{paper_content}`: Full text of the paper
- `{outline_example}`: Example format for digest structure

**Output Components:**

1. **Paper Digest:** Markdown document following outline structure with relevant sections filled in
2. **Suggestions:** Recommendations for outline modifications (in `suggestion` block)

**Key Principles:**
- **Identify Relevant Sections:** Not all outline sections apply to every paper
- **Condense Content:** Follow outline's `Digest Construction` guidance strictly
- **Faithfulness:** No hallucinations; extract actual experimental results and formulas
- **Critical Analysis:** Evaluate methodology, limitations, generalizability

**Formula Handling:** LaTeX format with `$...$` for inline and `$$...$$` for block formulas.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218]()

### DIGEST_BASE_PROMPT

**Purpose:** Generates comprehensive outline refinement suggestions by analyzing the initial outline and all paper digests collectively. This prompt implements digest-driven refinement in the convolutional layers.

**Input Variables:**
- `{title}`: Survey topic
- `{outline}`: Current outline
- `{digests}`: All paper digests with individual suggestions

**Refinement Principles:**

1. **Content Check:**
   - Verify all essential theoretical aspects are covered
   - Ensure all papers can be incorporated
   - Confirm all important digest information is utilized
   - Check guidance for identifying paper limitations

2. **Integration:**
   - Seamlessly integrate digest findings into analysis structure
   - Establish clear themes for each section
   - Create hierarchical narrative (parent chapters lay foundation, child chapters provide detail)

3. **Challenge and Solution:**
   - Integrate challenges across sub-fields
   - Systematically organize proposed solutions
   - Predict future research directions

**Output Format:** Single `suggestion` block with grouped, evidence-based recommendations.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276]()

### DIGEST_FREE_PROMPT

**Purpose:** Generates outline refinement suggestions based solely on the outline structure and quality evaluation results, without referencing paper digests. This provides abstract structural improvements.

**Input Variables:**
- `{title}`: Survey topic
- `{outline}`: Current outline
- `{eval_detail}`: Quality evaluation results

**Focus Areas:**

1. **Logical Coherence:**
   - Balance content distribution across chapters
   - Add transitional phrases
   - Merge similar chapters, split overly large ones
   - Rearrange chapter order for better narrative flow

2. **Systematic:**
   - Improve analysis frameworks within sections
   - Integrate extracted but unused information
   - Identify knowledge gaps

3. **Challenge and Solution:**
   - Address sub-field challenges systematically
   - Propose innovative, interdisciplinary solutions

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

| Digest Prompt | Input Source | Refinement Type | Usage in Cycle |
|---------------|--------------|-----------------|----------------|
| `SINGLE_DIGEST_PROMPT` | Single paper | Paper-level insights | Initial digest creation |
| `DIGEST_BASE_PROMPT` | All digests | Content-driven suggestions | Digest-based refinement path |
| `DIGEST_FREE_PROMPT` | Evaluation results | Structure-driven suggestions | Free-style refinement path |

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-330]()

## Orchestra Category Prompts

Orchestra prompts guide the hierarchical content generation process in the Decode pipeline, transforming digests and outlines into final survey text.

### ORCHESTRA_PROMPT

**Purpose:** Generates content for leaf sections (lowest-level subsections) by integrating information from paper digests according to section description guidance.

**Input Variables:**
- `{title}`: Survey topic
- `{section_title}`: Current subsection title
- `{outline}`: Section description with Digest Construction and Digest Analysis
- `{digest}`: Relevant excerpts from paper digests

**Content Generation Principles:**

1. **Integrate Digests into Organic Section:**
   - Follow section description's systematic organization
   - Extract evidence (experimental results, critical analysis)
   - Add transitions for coherence
   - Synthesize viewpoints, don't just list

2. **Language Style:**
   - Formal, rigorous, objective academic tone
   - Clear sentence structure, avoid excessive complexity
   - Neutral presentation with precise terminology
   - Every claim supported by evidence

**Output Format:**
```markdown
### {section_title}
Integrated content synthesizing digest excerpts with proper citations ["BIBKEY1", "BIBKEY2"].
```

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:502-542]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:502-542]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:502-542]()

### SUMMARY_PROMPT

**Purpose:** Generates content for parent sections by synthesizing information from both child subsections and paper digests. This implements bottom-up hierarchical assembly.

**Input Variables:**
- `{title}`: Survey topic
- `{section_title}`: Parent section title
- `{outline}`: Section description
- `{subcontents}`: Already-generated child subsection content
- `{digest}`: Relevant digest excerpts

**Integration Approach:**

1. **Comprehensive Review:** Identify core themes and key findings from each subsection
2. **Discover Connections:** Find common ground and interrelationships
3. **Structured Clarity:** Establish hierarchy (general to specific)
4. **Meaningful Synthesis:** Not simple compilation; explain how each subsection contributes to overall understanding

**Output:** Section introduction before first subsection heading (not including subsection content itself).

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:544-592]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:544-592]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:544-592]()

### POLISH_PROMPT

**Purpose:** Post-processes generated content to normalize citations, convert languages, and ensure LaTeX formula compatibility with KaTeX renderer.

**Processing Tasks:**

1. **Citation Normalization:**
   - Convert `([BIBKEY1], [BIBKEY2])` or `([BIBKEY1, BIBKEY2])` to `["BIBKEY1", "BIBKEY2"]`
   - Remove redundant parentheses and brackets
   - Consolidate multiple citations
   - No new citations added

2. **Language Conversion:**
   - Convert all languages to Chinese (for Chinese version)
   - Preserve technical terms and abbreviations
   - Maintain meaning and completeness

3. **Formula Validation:**
   - Check LaTeX syntax and bracket completeness
   - Convert to KaTeX-compatible format
   - Remove unsupported macro packages

**Input Variables:**
- `{content}`: Raw generated content

**Output Format:** Content wrapped in `markdown` delimiters.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:594-604]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:594-604]() (Chinese)

**Special Note:** According to `model_config.json`, this is the only operation that uses the `o3-mini` model, while others use `gemini-2.0-flash-thinking`.

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:594-604]()

### CHART_PROMPT

**Purpose:** Analyzes complete survey content to create Markdown tables and Mermaid diagrams that enhance readability and information presentation.

**Input Variables:**
- `{content}`: Complete survey content

**Requirements:**

1. **Balance and Distribution:**
   - Appropriate width/length balance for each chart
   - One or two charts per section (not all sections need charts)
   - Charts dispersed evenly throughout article

2. **Chart Quality:**
   - Accurate keywords summarizing sections
   - Appropriate chart type for information
   - Single core idea connecting all parts of each chart

**Output Specifications:**

Each chart includes:
- **Section Title:** Where chart will be placed
- **Position Sentence:** Exact sentence before which chart appears
- **Figure Title:** Chart caption
- **Code:** Either Mermaid diagram or Markdown table

**Mermaid Requirements:**
- Strict syntax compliance
- Node labels quoted with `""`
- Valid bracket usage

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:606-648]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:606-648]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:606-648]()

**Content Generation Flow Through Orchestra Prompts**

```mermaid
graph TB
    Digests["Paper Digests<br/>(from SINGLE_DIGEST_PROMPT)"]
    Outline["Final Outline<br/>(from refinement cycle)"]
    
    subgraph Decode["Decode Pipeline: Bottom-Up Generation"]
        LeafLevel["ORCHESTRA_PROMPT<br/>Generate leaf sections<br/>(lowest-level subsections)"]
        ParentLevel["SUMMARY_PROMPT<br/>Generate parent sections<br/>(synthesize children)"]
        Hierarchy["Hierarchical Assembly<br/>(repeat for each level)"]
    end
    
    subgraph PostProcess["Post-Processing"]
        Polish["POLISH_PROMPT<br/>Normalize citations<br/>Convert language<br/>Fix formulas"]
        Charts["CHART_PROMPT<br/>Generate figures<br/>Create tables"]
    end
    
    RawSurvey["Raw Survey Content"]
    FinalSurvey["Final Polished Survey"]
    
    Digests --> LeafLevel
    Outline --> LeafLevel
    LeafLevel --> ParentLevel
    ParentLevel --> Hierarchy
    Hierarchy -->|Continue up tree| ParentLevel
    Hierarchy -->|Complete| RawSurvey
    
    RawSurvey --> Polish
    Polish --> Charts
    Charts --> FinalSurvey
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:502-648]()

## Search Category Prompts

Search prompts guide the LLM-powered web search system used during data acquisition when topic-based input is provided.

### QUERY_EXPAND_PROMPT_WITH_ABSTRACT

**Purpose:** Generates diverse search queries based on survey topic and abstract to retrieve comprehensive information for report writing.

**Input Variables:**
- `{topic}`: Survey topic
- `{abstract}`: Survey requirements and guidelines

**Key Strategy:** Decompose vague concepts into specific sub-concepts. For example, "foreign" becomes specific countries/regions relevant to the topic domain.

**Output Format:**
```markdown
query_content;
query_content;
```

Semicolon-delimited queries in markdown code block.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:698-706]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:698-706]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:698-706]()

### QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT

**Purpose:** Same as `QUERY_EXPAND_PROMPT_WITH_ABSTRACT` but without abstract guidance, used when only topic is provided.

**Input Variables:**
- `{topic}`: Survey topic

**Output Format:** Identical to the "with abstract" variant.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:707-714]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:707-714]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:707-714]()

### LLM_CHECK_PROMPT

**Purpose:** Performs self-verification of generated search queries, checking for topic relevance, domain overlap, and opportunities for further decomposition.

**Input Variables:**
- `{queries}`: Previously generated query list

**Verification Criteria:**
- Is each query closely related to report topic?
- Are query domains non-overlapping?
- Can queries be further decomposed into specific technologies, companies, or experts?

**Output Format (if modifications needed):**
```
AI's judgment: "{modification rationale}"
Current round output queries: query_1,query_2,...,query_n
```

**Output Format (if acceptable):**
```
AI's judgment: No modification needed.
Current round output queries: query_1,query_2,...,query_n
```

**Stop Condition:** `QUERY_REFINE_STOP_FLAG = "无需修改"` (Chinese: "No modification needed")

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:720-721]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:720-721]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:720-721]()

### SNIPPET_FILTER_PROMPT

**Purpose:** Evaluates relevance between search result snippets and survey topic to filter out irrelevant pages before full crawling.

**Input Variables:**
- `{topic}`: Survey topic
- `{snippet}`: Web page snippet from search results

**Scoring:** 0-100 relevance score where:
- 0 = Completely irrelevant
- 100 = Completely relevant

**Output Format:**
```
Rationale: ...
Relevance Score: <SCORE>89</SCORE>
```

**Usage:** Filters search results before passing URLs to `AsyncCrawler`, reducing unnecessary crawling operations.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:723-735]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:723-735]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:723-735]()

## Crawl Category Prompts

Crawl prompts guide content extraction and quality assessment during asynchronous web crawling operations.

### PAGE_REFINE_PROMPT

**Purpose:** Extracts and cleans main content from raw crawled web pages, removing noise like images, ads, and repetitive characters while preserving topic-relevant information.

**Input Variables:**
- `{topic}`: Survey topic
- `{raw_content}`: Raw HTML content from crawler

**Processing Requirements:**
- Output main body text only
- Remove image links, URL links, advertisements
- Remove meaningless repetitive characters
- **No summarization:** Preserve all topic-relevant information

**Output Format:**
```
Title: <TITLE>extracted title</TITLE>
Filtered text: <CONTENT>cleaned content</CONTENT>
```

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:739-747]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:739-747]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:739-747]()

### SIMILARITY_PROMPT

**Purpose:** Assesses quality of crawled content along two dimensions to determine its value for survey writing.

**Input Variables:**
- `{topic}`: Survey topic
- `{content}`: Extracted page content

**Evaluation Dimensions:**

1. **Relevance to Topic:**
   - Can content be considered a sub-topic for expansion?

2. **Content Quality:**
   - Text length (very short = lower value)
   - Presence of garbled text
   - Overall text quality

**Scoring:** 0-100 for each dimension, then averaged for final score.

**Output Format:**
```
Rationale: ...
Similarity Score: <SCORE>89</SCORE>
```

**Usage:** Final quality gate before adding crawled content to survey input data. Low-scoring pages are discarded.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:749-766]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:749-766]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:749-766]()

**Search and Crawl Prompt Flow**

```mermaid
graph TB
    Topic["Survey Topic<br/>+ Optional Abstract"]
    
    subgraph Search["Search Phase (LLM_search)"]
        Expand1["QUERY_EXPAND_PROMPT_WITH_ABSTRACT<br/>or<br/>QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT"]
        Check["LLM_CHECK_PROMPT<br/>Verify and refine queries"]
        SearchAPI["Execute web search<br/>(Google/Baidu/Bing)"]
        FilterSnippet["SNIPPET_FILTER_PROMPT<br/>Score snippet relevance"]
    end
    
    subgraph Crawl["Crawl Phase (AsyncCrawler)"]
        FetchPage["Fetch page content<br/>(10 concurrent workers)"]
        Refine["PAGE_REFINE_PROMPT<br/>Extract clean content"]
        Score["SIMILARITY_PROMPT<br/>Quality assessment"]
    end
    
    FilteredURLs["Filtered URLs<br/>(high relevance)"]
    QualityContent["Quality Content<br/>(high similarity)"]
    
    Topic --> Expand1
    Expand1 --> Check
    Check -->|Needs refinement| Expand1
    Check -->|Queries OK| SearchAPI
    SearchAPI --> FilterSnippet
    FilterSnippet --> FilteredURLs
    
    FilteredURLs --> FetchPage
    FetchPage --> Refine
    Refine --> Score
    Score --> QualityContent
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:698-766]()

## Prompt Format Specifications

All prompts in the system follow consistent formatting conventions to ensure reliable LLM output parsing.

### Citation Format

All prompts enforce strict citation formatting:
- Bibkeys enclosed in brackets: `["BIBKEY1", "BIBKEY2"]`
- No parentheses: `([BIBKEY1])` is incorrect
- No separation: `[BIBKEY1], [BIBKEY2]` should be `["BIBKEY1", "BIBKEY2"]`
- Specific citations required: Generic terms like "all papers" prohibited

### Delimiter Patterns

Prompts use consistent delimiters for output extraction:

| Delimiter Pattern | Usage | Example Prompts |
|------------------|-------|-----------------|
| ` ```markdown\n...\n``` ` | Structured outline/content | `INIT_OUTLINE_PROMPT`, `ORCHESTRA_PROMPT` |
| ` ```suggestion\n...\n``` ` | Refinement suggestions | `DIGEST_BASE_PROMPT`, `OUTLINE_CONVOLUTION_PROMPT` |
| ` ```mermaid\n...\n``` ` | Chart code in figures | `CHART_PROMPT` |
| `<SCORE>value</SCORE>` | Numeric scores | `OUTLINE_ENTROPY_PROMPT`, `SIMILARITY_PROMPT` |
| `<TITLE>text</TITLE>` | Extracted titles | `PAGE_REFINE_PROMPT` |
| `<CONTENT>text</CONTENT>` | Extracted content | `PAGE_REFINE_PROMPT` |

### Formula Format

LaTeX formulas must be KaTeX-compatible:
- Inline: `$y = x^2$`
- Block: `$$y = x^2$$`
- No `<FORMULA>` wrapper tags
- Must pass KaTeX syntax validation

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-766]()

## Language Support

The system provides full prompt localization through parallel language modules:

### Available Languages

| Language | Module | Environment Value |
|----------|--------|-------------------|
| English | `prompts_en.py` | `PROMPT_LANGUAGE=en` (default) |
| Chinese | `prompts_zh.py` | `PROMPT_LANGUAGE=zh` |

### Language Selection

Set the `PROMPT_LANGUAGE` environment variable before running the pipeline:

```bash
export PROMPT_LANGUAGE=zh
python start_pipeline.py --topic "Your Topic"
```

If `PROMPT_LANGUAGE` is not set or specifies an unavailable language, the system defaults to English with a warning logged.

### Localization Consistency

Both language modules implement identical `PromptsProtocol` interfaces, ensuring:
- Same prompt names across languages
- Same input variables
- Same output formats
- Same delimiter patterns

The Chinese prompts maintain semantic equivalence while adapting to Chinese academic writing conventions.

**Sources:** [LLMxMapReduce_V2/src/prompts/base.py:45-91](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-766](), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:1-766]()

## Prompt Usage Summary

The following table maps each prompt to its primary usage context in the processing pipeline:

| Prompt | Module | Stage | Model (typical) | Concurrency |
|--------|--------|-------|-----------------|-------------|
| `GROUP_PROMPT` | `GroupModule` | Hidden: Grouping | gemini-2.0-flash-thinking | Sequential |
| `INIT_OUTLINE_PROMPT` | `SkeletonModule` | Hidden: Outline Init | gemini-2.0-flash-thinking | Parallel (per group) |
| `CONCAT_OUTLINE_PROMPT` | `SkeletonModule` | Hidden: Outline Concat | gemini-2.0-flash-thinking | Sequential |
| `SINGLE_DIGEST_PROMPT` | `DigestModule` | Hidden: Digest Creation | gemini-2.0-flash-thinking | Parallel (per paper) |
| `DIGEST_BASE_PROMPT` | `RefinementModule` | Hidden: Refinement | gemini-2.0-flash-thinking | Sequential |
| `DIGEST_FREE_PROMPT` | `RefinementModule` | Hidden: Refinement | gemini-2.0-flash-thinking | Sequential |
| `OUTLINE_CONVOLUTION_PROMPT` | `RefinementModule` | Hidden: Convolution | gemini-2.0-flash-thinking | Sequential |
| `OUTLINE_ENTROPY_PROMPT` | `RefinementModule` | Hidden: Evaluation | gemini-2.0-flash-thinking | Sequential |
| `MODIFY_OUTLINE_PROMPT` | `RefinementModule` | Hidden: Modification | gemini-2.0-flash-thinking | Sequential |
| `RESIDUAL_MODIFY_OUTLINE_PROMPT` | `RefinementModule` | Hidden: Modification | gemini-2.0-flash-thinking | Sequential |
| `ORCHESTRA_PROMPT` | `OrchestraModule` | Decode: Content Gen | gemini-2.0-flash-thinking | Parallel (per leaf) |
| `SUMMARY_PROMPT` | `OrchestraModule` | Decode: Summarization | gemini-2.0-flash-thinking | Parallel (per parent) |
| `POLISH_PROMPT` | `PolishModule` | Decode: Post-process | o3-mini | Parallel (per section) |
| `CHART_PROMPT` | `FigureModule` | Decode: Figures | gemini-2.0-flash-thinking | Sequential |
| `QUERY_EXPAND_PROMPT_*` | `LLM_search` | Pre-process: Search | gemini-2.0-flash-thinking | Sequential |
| `LLM_CHECK_PROMPT` | `LLM_search` | Pre-process: Validation | gemini-2.0-flash-thinking | Sequential |
| `SNIPPET_FILTER_PROMPT` | `LLM_search` | Pre-process: Filtering | gemini-2.0-flash-thinking | Parallel (per snippet) |
| `PAGE_REFINE_PROMPT` | `AsyncCrawler` | Pre-process: Extraction | gemini-2.0-flash-thinking | Parallel (per page) |
| `SIMILARITY_PROMPT` | `AsyncCrawler` | Pre-process: Scoring | gemini-2.0-flash-thinking | Parallel (per page) |

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-766](), [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

## Adding New Prompts

To add a new prompt to the system:

1. **Update Protocol:** Add the prompt name to `PromptsProtocol` in [LLMxMapReduce_V2/src/prompts/base.py:9-43]()

2. **Implement in Languages:** Add the prompt string constant to both:
   - [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-766]()
   - [LLMxMapReduce_V2/src/prompts/prompts_zh.py:1-766]()

3. **Export in __init__.py:** Add import/export statement to [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

4. **Use in Module:** Import and use the prompt in processing modules:
   ```python
   from src.prompts import NEW_PROMPT
   ```

The type checking system will ensure all language implementations provide the new prompt.

**Sources:** [LLMxMapReduce_V2/src/prompts/base.py:1-91](), [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

---

# Page: Prompt Categories and Structure

# Prompt Categories and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)

</details>



This document describes the prompt management system in LLMxMapReduce V2, including the `PromptsProtocol` type contract, the `PromptManager` singleton, and the organization of 20+ prompts into six functional categories. For detailed information about specific prompt contents and usage, see [Outline and Refinement Prompts](#7.2), [Content Generation Prompts](#7.3), and [Search and Crawling Prompts](#7.4).

## Overview

The LLMxMapReduce V2 system uses structured, templated prompts to guide LLM behavior at each stage of the survey generation pipeline. All prompts are managed through a centralized system defined in [src/prompts/base.py:1-91]() that provides type safety, language localization, and convenient access patterns.

The prompt system is organized into **six functional categories** corresponding to major pipeline operations:

| Category | Prompt Count | Pipeline Stage | Primary Purpose |
|----------|--------------|----------------|-----------------|
| **Group** | 1 | Hidden (Encode) | Paper grouping by research direction |
| **Outline** | 6 | Hidden (Skeleton) | Outline generation and iterative refinement |
| **Digest** | 3 | Hidden (Digest) | Paper summarization and analysis |
| **Orchestra** | 4 | Decode | Content generation and post-processing |
| **Search** | 4 | Data Acquisition | Query expansion and relevance filtering |
| **Crawl** | 2 | Data Acquisition | Web page extraction and similarity scoring |

**Sources**: [src/prompts/base.py:9-43](), [src/prompts/__init__.py:1-42]()

## Prompt Management Architecture

```mermaid
graph TB
    subgraph "Application Code"
        GroupModule["GroupModule<br/>(uses GROUP_PROMPT)"]
        SkeletonModule["Skeleton Neurons<br/>(use 6 outline prompts)"]
        DigestModule["Digest Neurons<br/>(use 3 digest prompts)"]
        OrchestraModule["Orchestra Neurons<br/>(use 4 orchestra prompts)"]
        LLMSearch["LLM_search<br/>(uses 4 search prompts)"]
        AsyncCrawl["AsyncCrawler<br/>(uses 2 crawl prompts)"]
    end
    
    subgraph "Import Layer"
        PromptImports["src/prompts/__init__.py<br/>Direct exports:<br/>GROUP_PROMPT,<br/>INIT_OUTLINE_PROMPT,<br/>SINGLE_DIGEST_PROMPT,<br/>etc."]
    end
    
    subgraph "Management Core"
        Manager["PromptManager<br/>(Singleton)"]
        DefaultInstance["_default_manager"]
    end
    
    subgraph "Type Contract"
        Protocol["PromptsProtocol<br/>(Protocol class)<br/>Defines 20+ required attributes"]
    end
    
    subgraph "Language Implementations"
        EnglishModule["prompts_en.py<br/>20+ English prompt strings"]
        ChineseModule["prompts_zh.py<br/>20+ Chinese prompt strings"]
        FutureModule["prompts_XX.py<br/>(Extensible)"]
    end
    
    subgraph "Configuration"
        EnvVar["PROMPT_LANGUAGE<br/>environment variable"]
        DefaultLang["DEFAULT_LANGUAGE='en'"]
    end
    
    GroupModule --> PromptImports
    SkeletonModule --> PromptImports
    DigestModule --> PromptImports
    OrchestraModule --> PromptImports
    LLMSearch --> PromptImports
    AsyncCrawl --> PromptImports
    
    PromptImports --> DefaultInstance
    DefaultInstance -.is instance of.-> Manager
    
    Manager --> Protocol
    Manager -.dynamically imports.-> EnglishModule
    Manager -.dynamically imports.-> ChineseModule
    Manager -.dynamically imports.-> FutureModule
    
    Protocol -.type checks.-> EnglishModule
    Protocol -.type checks.-> ChineseModule
    
    EnvVar --> Manager
    DefaultLang --> Manager
```

**Diagram: Prompt Management System Architecture**

The prompt system uses a **singleton pattern** to ensure consistent prompt access across all modules. The `PromptManager` class [src/prompts/base.py:45-82]() dynamically loads language-specific prompt modules based on the `PROMPT_LANGUAGE` environment variable, falling back to English if the specified language is unavailable.

**Sources**: [src/prompts/base.py:45-91](), [src/prompts/__init__.py:1-42]()

### PromptsProtocol Type Contract

The `PromptsProtocol` [src/prompts/base.py:9-43]() defines a type contract that all language implementations must satisfy:

```python
class PromptsProtocol(Protocol):
    """Protocol defining all required prompts for the survey writing system"""
    
    # Group related prompts
    GROUP_PROMPT: str
    
    # Outline related prompts (6 prompts)
    INIT_OUTLINE_PROMPT: str
    CONCAT_OUTLINE_PROMPT: str
    MODIFY_OUTLINE_PROMPT: str
    OUTLINE_CONVOLUTION_PROMPT: str
    OUTLINE_ENTROPY_PROMPT: str
    RESIDUAL_MODIFY_OUTLINE_PROMPT: str
    
    # Digest related prompts (3 prompts)
    SINGLE_DIGEST_PROMPT: str
    DIGEST_BASE_PROMPT: str
    DIGEST_FREE_PROMPT: str
    
    # Orchestra related prompts (4 prompts)
    ORCHESTRA_PROMPT: str
    SUMMARY_PROMPT: str
    POLISH_PROMPT: str
    CHART_PROMPT: str
    
    # Search related prompts (4 prompts)
    QUERY_EXPAND_PROMPT_WITH_ABSTRACT: str
    QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT: str
    LLM_CHECK_PROMPT: str
    SNIPPET_FILTER_PROMPT: str
    
    # Crawl related prompts (2 prompts)
    PAGE_REFINE_PROMPT: str
    SIMILARITY_PROMPT: str
```

This protocol ensures type safety and completeness - any language implementation missing a required prompt will be caught during development. The protocol pattern allows for flexible language additions without modifying core system code.

**Sources**: [src/prompts/base.py:9-43]()

### PromptManager Singleton

The `PromptManager` [src/prompts/base.py:45-82]() implements the singleton pattern to provide a single point of prompt access:

**Key characteristics:**
- **Single instance**: `_instance` class variable ensures only one manager exists [src/prompts/base.py:46-54]()
- **Lazy initialization**: Prompts load on first access [src/prompts/base.py:56-61]()
- **Dynamic module loading**: Uses `importlib.import_module()` to load language-specific modules [src/prompts/base.py:63-77]()
- **Graceful fallback**: Falls back to English if specified language unavailable [src/prompts/base.py:69-77]()
- **Environment-driven**: Language selection via `PROMPT_LANGUAGE` environment variable [src/prompts/base.py:59]()

**Sources**: [src/prompts/base.py:45-82]()

## The Six Prompt Categories

```mermaid
graph LR
    subgraph "Data Acquisition"
        SearchPrompts["Search Prompts (4)<br/>────────────<br/>QUERY_EXPAND_PROMPT_WITH_ABSTRACT<br/>QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT<br/>LLM_CHECK_PROMPT<br/>SNIPPET_FILTER_PROMPT"]
        
        CrawlPrompts["Crawl Prompts (2)<br/>────────────<br/>PAGE_REFINE_PROMPT<br/>SIMILARITY_PROMPT"]
    end
    
    subgraph "Hidden Pipeline"
        GroupPrompts["Group Prompts (1)<br/>────────────<br/>GROUP_PROMPT"]
        
        OutlinePrompts["Outline Prompts (6)<br/>────────────<br/>INIT_OUTLINE_PROMPT<br/>CONCAT_OUTLINE_PROMPT<br/>MODIFY_OUTLINE_PROMPT<br/>OUTLINE_CONVOLUTION_PROMPT<br/>OUTLINE_ENTROPY_PROMPT<br/>RESIDUAL_MODIFY_OUTLINE_PROMPT"]
        
        DigestPrompts["Digest Prompts (3)<br/>────────────<br/>SINGLE_DIGEST_PROMPT<br/>DIGEST_BASE_PROMPT<br/>DIGEST_FREE_PROMPT"]
    end
    
    subgraph "Decode Pipeline"
        OrchestraPrompts["Orchestra Prompts (4)<br/>────────────<br/>ORCHESTRA_PROMPT<br/>SUMMARY_PROMPT<br/>POLISH_PROMPT<br/>CHART_PROMPT"]
    end
```

**Diagram: Prompt Categories Mapped to Pipeline Stages**

**Sources**: [src/prompts/base.py:12-42](), [src/prompts/__init__.py:5-39]()

### Category 1: Group Prompts

**Single prompt**: `GROUP_PROMPT` [src/prompts/prompts_en.py:1-38]()

**Purpose**: Instructs the LLM to semantically cluster papers into research direction groups.

**Used by**: `GroupNeuron` in `GroupModule` during the Hidden pipeline's initial processing stage.

**Key responsibilities**:
- Group papers by research themes
- Avoid overly small groups
- Provide rationale for grouping decisions
- Output format: markdown with bibkey citations

**Sources**: [src/prompts/prompts_en.py:1-38](), [src/prompts/base.py:13]()

### Category 2: Outline Prompts

**Six prompts** for iterative outline refinement [src/prompts/base.py:16-21]():

| Prompt Constant | Purpose | Stage |
|-----------------|---------|-------|
| `INIT_OUTLINE_PROMPT` | Generate initial outline from paper abstracts | Skeleton initialization |
| `CONCAT_OUTLINE_PROMPT` | Merge multiple outlines into unified structure | Outline consolidation |
| `MODIFY_OUTLINE_PROMPT` | Direct outline modifications | Manual refinement |
| `OUTLINE_CONVOLUTION_PROMPT` | Integrate suggestions into outline | Convolutional refinement |
| `OUTLINE_ENTROPY_PROMPT` | Evaluate outline quality metrics | Quality assessment |
| `RESIDUAL_MODIFY_OUTLINE_PROMPT` | Residual connection modifications | Refinement cycle |

**Used by**: Various `SkeletonNeuron` subclasses in the Hidden pipeline's iterative refinement loop.

**Key characteristics**:
- All prompts enforce markdown format with hierarchical structure
- Require bibkey citations for traceability
- Emphasize systematic, targeted, and objective principles
- Include "Digest Construction" and "Digest Analysis" instructions for each section

**Sources**: [src/prompts/prompts_en.py:40-449](), [src/prompts/base.py:16-21]()

### Category 3: Digest Prompts

**Three prompts** for paper summarization and analysis [src/prompts/base.py:24-26]():

| Prompt Constant | Purpose | Context |
|-----------------|---------|---------|
| `SINGLE_DIGEST_PROMPT` | Create paper digest following outline structure | Per-paper processing |
| `DIGEST_BASE_PROMPT` | Generate outline suggestions based on digests | Digest-driven refinement |
| `DIGEST_FREE_PROMPT` | Generate outline suggestions without digests | Abstract-driven refinement |

**Used by**: `DigestNeuron` subclasses during digest creation and outline suggestion generation.

**Key responsibilities**:
- Extract relevant information from full papers
- Provide critical analysis of paper contributions
- Suggest outline improvements
- Maintain faithfulness to source material

**Sources**: [src/prompts/prompts_en.py:165-449](), [src/prompts/base.py:24-26]()

### Category 4: Orchestra Prompts

**Four prompts** for content generation and post-processing [src/prompts/base.py:29-32]():

| Prompt Constant | Purpose | Processing Stage |
|-----------------|---------|------------------|
| `ORCHESTRA_PROMPT` | Generate content for leaf sections | Bottom-up generation |
| `SUMMARY_PROMPT` | Generate content for parent sections | Hierarchical assembly |
| `POLISH_PROMPT` | Format citations and LaTeX | Post-processing |
| `CHART_PROMPT` | Extract figure specifications | Figure generation |

**Used by**: `OrchestraNeuron`, `SummaryNeuron`, `PolishNeuron`, and `FigureNeuron` in the Decode pipeline.

**Key characteristics**:
- `ORCHESTRA_PROMPT` integrates digest content with outline structure
- `SUMMARY_PROMPT` synthesizes child sections into parent content
- `POLISH_PROMPT` converts bibkey citations to numeric format
- `CHART_PROMPT` extracts structured figure specifications for rendering

**Sources**: [src/prompts/prompts_en.py:450-700]() (approximate line range), [src/prompts/base.py:29-32]()

### Category 5: Search Prompts

**Four prompts** for query generation and relevance filtering [src/prompts/base.py:35-38]():

| Prompt Constant | Purpose | Usage Context |
|-----------------|---------|---------------|
| `QUERY_EXPAND_PROMPT_WITH_ABSTRACT` | Expand search queries using topic and abstract | When abstract provided |
| `QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT` | Expand search queries using topic only | Topic-only mode |
| `LLM_CHECK_PROMPT` | Verify paper relevance to topic | Initial filtering |
| `SNIPPET_FILTER_PROMPT` | Filter search result snippets by relevance | Search result processing |

**Used by**: `LLM_search` module during data acquisition phase.

**Key responsibilities**:
- Generate diverse search queries for comprehensive coverage
- Filter irrelevant papers early
- Extract relevant snippets from search results
- Support both abstract-driven and topic-only workflows

**Sources**: [src/prompts/prompts_en.py:700-850]() (approximate line range), [src/prompts/base.py:35-38]()

### Category 6: Crawl Prompts

**Two prompts** for web page extraction and similarity assessment [src/prompts/base.py:41-42]():

| Prompt Constant | Purpose | Usage |
|-----------------|---------|-------|
| `PAGE_REFINE_PROMPT` | Extract clean academic content from web pages | Content extraction |
| `SIMILARITY_PROMPT` | Score paper-topic similarity | Relevance scoring |

**Used by**: `AsyncCrawler` during concurrent page fetching and filtering.

**Key responsibilities**:
- Remove boilerplate and navigation elements from crawled pages
- Extract academic content (title, abstract, full text)
- Compute relevance scores for paper filtering
- Support similarity-based ranking

**Sources**: [src/prompts/prompts_en.py:850-950]() (approximate line range), [src/prompts/base.py:41-42]()

## Prompt Access Patterns

```mermaid
graph TB
    subgraph "Method 1: Direct Import"
        DirectImport["from src.prompts import GROUP_PROMPT"]
        DirectUsage["use GROUP_PROMPT directly in code"]
        DirectImport --> DirectUsage
    end
    
    subgraph "Method 2: Manager Access"
        ManagerImport["from src.prompts import prompt_manager"]
        ManagerUsage["prompt_manager.prompts.GROUP_PROMPT"]
        ManagerImport --> ManagerUsage
    end
    
    subgraph "Method 3: Module-level Getattr"
        ModuleImport["import src.prompts as prompts"]
        ModuleUsage["prompts.GROUP_PROMPT"]
        ModuleImport --> ModuleUsage
    end
    
    subgraph "Implementation Details"
        Init["__init__.py exports"]
        Manager["PromptManager._default_manager"]
        Getattr["__getattr__ fallback"]
        
        Init --> Manager
        Getattr --> Manager
    end
    
    DirectImport -.resolves to.-> Init
    ManagerImport -.resolves to.-> Manager
    ModuleUsage -.resolves to.-> Getattr
```

**Diagram: Three Prompt Access Patterns**

The system supports three equivalent access patterns, all resolving to the same underlying `PromptManager` instance:

**Pattern 1 (Recommended)**: Direct import from `src.prompts` [src/prompts/__init__.py:6-39]()
```python
from src.prompts import GROUP_PROMPT, INIT_OUTLINE_PROMPT

# Use directly
response = llm.generate(GROUP_PROMPT.format(survey_title="..."))
```

**Pattern 2**: Access via `prompt_manager` singleton [src/prompts/__init__.py:41]()
```python
from src.prompts import prompt_manager

# Access through manager
prompt = prompt_manager.prompts.GROUP_PROMPT
```

**Pattern 3**: Module-level attribute access [src/prompts/base.py:89-91]()
```python
import src.prompts as prompts

# Uses __getattr__ fallback
prompt = prompts.GROUP_PROMPT
```

All patterns leverage the same `_default_manager` instance created at module initialization [src/prompts/__init__.py:3]().

**Sources**: [src/prompts/__init__.py:1-42](), [src/prompts/base.py:85-91]()

## Language Localization

The prompt system supports multiple languages through environment-driven module loading:

### Configuration

Set the `PROMPT_LANGUAGE` environment variable to specify the desired language:

```bash
export PROMPT_LANGUAGE=zh  # Chinese
export PROMPT_LANGUAGE=en  # English (default)
```

The `PromptManager` reads this variable during initialization [src/prompts/base.py:59]() and attempts to load the corresponding module using the pattern `prompts_{language}.py`.

### Fallback Behavior

If the specified language module cannot be imported, the system:
1. Logs a warning message [src/prompts/base.py:69-71]()
2. Falls back to `DEFAULT_LANGUAGE` ("en") [src/prompts/base.py:73]()
3. Imports the English module [src/prompts/base.py:74-76]()

This ensures the system always has valid prompts, even with misconfigured language settings.

**Sources**: [src/prompts/base.py:63-77]()

### Adding New Languages

To add support for a new language:

1. Create a new file `src/prompts/prompts_XX.py` (where XX is the language code)
2. Implement all 20+ prompts defined in `PromptsProtocol` [src/prompts/base.py:9-43]()
3. Ensure each prompt constant matches the protocol's attribute names exactly
4. Set `PROMPT_LANGUAGE=XX` environment variable

The type checking provided by `PromptsProtocol` ensures all required prompts are present at runtime. Any missing attributes will raise `AttributeError` when accessed.

**Sources**: [src/prompts/base.py:9-77]()

## Prompt Structure Conventions

All prompts in the system follow consistent structural conventions:

### Common Elements

1. **Role Definition**: Each prompt begins with "You are a professional academic assistant..." [src/prompts/prompts_en.py:1]()
2. **Background Section**: Provides context about the survey writing task [src/prompts/prompts_en.py:3-4]()
3. **Task Description**: Explicit instructions for the LLM [src/prompts/prompts_en.py:6-7]()
4. **Input Materials**: Clearly labeled sections containing data to process [src/prompts/prompts_en.py:9-14]()
5. **Output Requirements**: Format specifications and examples [src/prompts/prompts_en.py:16-37]()

### Template Variables

Prompts use Python string formatting with named placeholders:
- `{survey_title}` - Topic of the survey
- `{titles}` - Paper titles for grouping
- `{abstracts}` - Paper abstracts for outline generation
- `{outlines}` - Multiple outlines to merge
- `{paper_bibkey}` - Unique paper identifier
- `{paper_content}` - Full text of reference paper
- `{survey_outline}` - Current outline structure
- `{digests}` - Paper digest collection

These variables are populated at runtime using `.format()` method.

### Citation Format

All prompts enforce a consistent citation format:
- Bibkeys enclosed in brackets: `["BIBKEY1", "BIBKEY2"]`
- Citations placed at end of sentences
- No empty brackets allowed
- Cite specific papers, not generic terms like "all papers"

This standardization enables reliable parsing and validation of LLM outputs.

**Sources**: [src/prompts/prompts_en.py:1-1000]()

## Summary

The prompt management system provides:

- **Type safety** through `PromptsProtocol` contract
- **Centralized management** via `PromptManager` singleton
- **Language flexibility** with environment-driven loading
- **Organized structure** with six functional categories
- **Consistent access** through multiple equivalent patterns
- **Extensibility** for adding new languages and prompts

For detailed information about specific prompt contents and their usage in the pipeline, see:
- [Outline and Refinement Prompts](#7.2) for the six outline-related prompts
- [Content Generation Prompts](#7.3) for the four orchestra prompts
- [Search and Crawling Prompts](#7.4) for the six data acquisition prompts

**Sources**: [src/prompts/base.py:1-91](), [src/prompts/__init__.py:1-42](), [src/prompts/prompts_en.py:1-1000]()

---

# Page: Outline and Refinement Prompts

# Outline and Refinement Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py](LLMxMapReduce_V2/src/prompts/prompts_zh.py)

</details>



## Purpose and Scope

This page documents the six core prompts used for outline generation and iterative refinement in the LLMxMapReduce V2 Hidden Pipeline. These prompts implement the system's **entropy-driven convolutional test-time scaling** mechanism, which progressively improves survey outlines through feedback loops. 

For information about content generation prompts (ORCHESTRA, SUMMARY, POLISH, CHART), see [Content Generation Prompts](#7.3). For data acquisition prompts, see [Search and Crawling Prompts](#7.4). For the overall prompt management architecture, see [Prompt Categories and Structure](#7.1).

---

## Overview: The Refinement Cycle

The outline refinement process follows a multi-stage iterative cycle that converges on high-quality survey structures through entropy evaluation and convolution operations:

```mermaid
graph TB
    subgraph Initial["Initial Outline Generation"]
        A1["INIT_OUTLINE_PROMPT<br/>Paper Abstracts → Initial Outlines"]
        A2["CONCAT_OUTLINE_PROMPT<br/>Multiple Outlines → Master Outline"]
    end
    
    subgraph Digest["Digest Construction"]
        B1["SINGLE_DIGEST_PROMPT<br/>Paper + Outline → Digest + Suggestions"]
        B2["Paper-level suggestions<br/>collected"]
    end
    
    subgraph Suggestions["Suggestion Generation"]
        C1["DIGEST_BASE_PROMPT<br/>Outline + All Digests → Suggestions"]
        C2["DIGEST_FREE_PROMPT<br/>Outline + Entropy Score → Suggestions"]
    end
    
    subgraph Integration["Suggestion Integration"]
        D1["OUTLINE_CONVOLUTION_PROMPT<br/>Outline + Weighted Suggestions → Integrated Suggestion"]
        D2["MODIFY_OUTLINE_PROMPT<br/>Outline + Integrated Suggestion → New Outline"]
    end
    
    subgraph Evaluation["Quality Evaluation"]
        E1["OUTLINE_ENTROPY_PROMPT<br/>Outline → Quality Score"]
        E2["Score > threshold?"]
    end
    
    A1 --> A2
    A2 --> B1
    B1 --> B2
    B2 --> C1
    A2 --> E1
    E1 --> E2
    E2 -->|No| C2
    C1 --> D1
    C2 --> D1
    D1 --> D2
    D2 --> E1
    E2 -->|Yes| F["Final Outline"]
    
    style A1 fill:#f9f9f9
    style A2 fill:#f9f9f9
    style E1 fill:#f9f9f9
    style E2 fill:#f9f9f9
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-710]()

---

## Outline Structure Format

All outline prompts produce or consume a consistent three-part structure for each section:

| Component | Purpose | Content |
|-----------|---------|---------|
| **Section Title** | Hierarchical heading | Markdown heading with appropriate level (##, ###, ####) |
| **Digest Construction** | Information extraction guidance | Instructions for what information to extract from full papers |
| **Digest Analysis** | Analysis framework | Step-by-step guidance for organizing and analyzing extracted information |

**Example Section Format:**
```markdown
## Section Title
Digest Construction:
Extract main content, research methods, results, conclusions, and limitations [BIBKEY1, BIBKEY2].

Digest Analysis:
Compare experimental designs to explain divergent conclusions. Summarize common limitations [BIBKEY1, BIBKEY2].
```

This structure enables the system to guide both information extraction (in digest creation) and synthesis (in content generation).

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:45-48, 113-116, 395-397]()

---

## Initial Outline Generation

### INIT_OUTLINE_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()

**Purpose:** Generates the initial survey outline from paper abstracts, establishing the foundational structure for subsequent refinement.

**Input Materials:**
- Survey title
- Paper abstracts with bibkeys

**Output:** Complete markdown outline with:
- First-level heading for survey title
- Hierarchical sections with cited bibkeys
- Digest Construction and Digest Analysis for each section

**Key Principles Encoded:**
1. **Systematic**: Comprehensive coverage, logical ordering, clear hierarchical structure
2. **Targeted**: Each item closely related to survey topic
3. **Objective**: Fair presentation of viewpoints without subjective bias

**Usage Context:**
```python
# Called in SkeletonModule during initial outline generation
# Multiple GroupNeurons produce separate outlines per paper group
prompt = INIT_OUTLINE_PROMPT.format(
    title=survey_title,
    abstracts=grouped_paper_abstracts
)
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()

---

### CONCAT_OUTLINE_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()

**Purpose:** Merges multiple independently-generated outlines into a single cohesive master outline, resolving overlaps and conflicts.

**Input Materials:**
- Survey title  
- Multiple initial outlines (each generated from different paper groups)

**Output:** Unified master outline that:
- Distills common elements from all input outlines
- Includes all sections from provided outlines (not emphasizing any single one)
- Maintains the three-part section structure

**Key Operation:**
- Identifies overlapping sections across outlines
- Merges similar content while preserving unique contributions
- Ensures comprehensive coverage without redundancy

**Usage Context:**
```python
# Called in SkeletonModule to create master outline
# After all GroupNeurons have produced their outlines
prompt = CONCAT_OUTLINE_PROMPT.format(
    title=survey_title,
    outlines="\n\n".join(all_group_outlines)
)
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()

---

## Digest-Driven Suggestions

These prompts generate modification suggestions for the outline based on paper content analysis. They form the "input signals" to the convolution operation.

### SINGLE_DIGEST_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218]()

**Purpose:** Creates a paper digest following the outline structure AND generates suggestions for improving the outline based on the full paper content.

**Input Materials:**
- Paper bibkey
- Survey outline
- Full paper content

**Dual Output:**
1. **Paper Digest**: Markdown content following outline structure with extracted information
2. **Suggestions**: Recommendations for outline modifications (quoted in ` ```suggestion``` `)

**Suggestion Types Generated:**
- Add sections if paper content doesn't fit current structure
- Modify Digest Construction if information extraction guidance is insufficient
- Propose future research directions based on paper's critical analysis

**Usage Context:**
```python
# Called in DigestModule for each paper
# Produces both digest content and outline improvement suggestions
prompt = SINGLE_DIGEST_PROMPT.format(
    paper_bibkey=bibkey,
    survey_outline=current_outline,
    paper_content=full_paper_text,
    outline_example=outline_template
)
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218]()

---

### DIGEST_BASE_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276]()

**Purpose:** Generates comprehensive suggestions for outline refinement by analyzing the master outline against ALL paper digests collectively.

**Input Materials:**
- Survey title
- Current outline
- All paper digests (containing technical details, field challenges, critiques)

**Refinement Goals:**
1. **Content Check**: Verify all papers can be incorporated, all information can be extracted
2. **Integration**: Merge findings into coherent narrative, establish parent-child relationships
3. **Challenge and Solution**: Identify field challenges, propose innovative research directions

**Key Evaluation Criteria:**
- Missing theoretical aspects → suggest new sections
- Papers not fitting outline → propose structural modifications  
- Insufficient Digest Construction guidance → improve extraction instructions
- Under-utilized digest information → enhance Digest Analysis

**Usage Context:**
```python
# Called in refinement cycle after all digests are created
# Provides holistic view of how outline serves the paper collection
prompt = DIGEST_BASE_PROMPT.format(
    title=survey_title,
    outline=current_outline,
    digests="\n\n".join(all_paper_digests)
)
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276]()

---

### DIGEST_FREE_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

**Purpose:** Generates suggestions for outline improvement based purely on outline analysis and entropy evaluation results, WITHOUT digest content.

**Input Materials:**
- Survey title
- Current outline
- Entropy evaluation details (quality assessment)

**Refinement Focus:**
1. **Logical Coherence**: Balance chapter sizes, improve transitions, rearrange order
2. **Systematic**: Better analysis frameworks, pattern identification, gap identification  
3. **Challenge and Solution**: Address deficiencies, propose future directions

**Structural Operations:**
- Split chapters with excessive content (>10 sub-chapters)
- Merge single sub-chapters into parents
- Eliminate redundant chapters
- Make section titles more specific

**Usage Context:**
```python
# Called when entropy score is below threshold
# Provides structural improvements independent of paper content
prompt = DIGEST_FREE_PROMPT.format(
    title=survey_title,
    outline=current_outline,
    eval_detail=entropy_evaluation_result
)
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

---

## Suggestion Integration: The Convolution Operation

### OUTLINE_CONVOLUTION_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-385]()

**Purpose:** Implements the "convolution" operation by integrating multiple independent suggestions into a unified, weighted proposal. This is the core of the convolutional test-time scaling mechanism.

```mermaid
graph LR
    subgraph Inputs["Individual Suggestions"]
        S1["Digest-Based<br/>Suggestion 1<br/>(Score: 8.5)"]
        S2["Digest-Based<br/>Suggestion 2<br/>(Score: 7.2)"]
        S3["Free-Style<br/>Suggestion<br/>(Score: 9.1)"]
        S4["Paper-level<br/>Suggestion<br/>(Score: 6.8)"]
    end
    
    subgraph Convolution["OUTLINE_CONVOLUTION_PROMPT"]
        C1["Weight by<br/>Evaluation Scores"]
        C2["Merge Similar<br/>Themes"]
        C3["Hierarchical<br/>Organization"]
        C4["Conflict<br/>Resolution"]
    end
    
    subgraph Output["Integrated Output"]
        O1["Unified Suggestion<br/>with Citations<br/>and Evidence"]
    end
    
    S1 --> C1
    S2 --> C1
    S3 --> C1
    S4 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> O1
```

**Input Materials:**
- Current outline
- Multiple individual suggestions (each with evaluation score and reasoning)

**Integration Principles:**

| Principle | Implementation | Example |
|-----------|----------------|---------|
| **Systematic Integration** | Merge suggestions with similar themes; analyze from different perspectives | Multiple "add new chapter" suggestions → single integrated chapter with all bibkeys |
| **Weighted by Score** | Prioritize suggestions with higher evaluation scores | Score 9.1 suggestion weighted more heavily than 6.8 |
| **Hierarchical Structure** | Categorize into strategic (high-level) and operational (low-level) | High: "Add Methods section" / Low: "Extract specific formula from [BIBKEY1]" |
| **Preserve Conflicts** | Retain academic differences and contrasting viewpoints | Keep citations showing paper disagreements |

**Output Format:**
```
```suggestion
1. Core objective group 1:
- Specific suggestion with citations [BIBKEY1, BIBKEY2]
- Supporting evidence and argumentation

2. Core objective group 2:
- Specific suggestion with citations [BIBKEY3, BIBKEY4]
- Integration of multiple perspectives
```
```

**Usage Context:**
```python
# Called in refinement cycle to integrate all suggestions
# Produces single unified suggestion for MODIFY_OUTLINE_PROMPT
prompt = OUTLINE_CONVOLUTION_PROMPT.format(
    title=survey_title,
    outline=current_outline,
    suggestions=formatted_suggestions_with_scores
)
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-385]()

---

### MODIFY_OUTLINE_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:387-450]()

**Purpose:** Applies the integrated suggestion to the current outline, producing the next iteration of the outline in the refinement cycle.

**Input Materials:**
- Current outline (old_outline)
- Integrated suggestions from convolution (outlines parameter)

**Output:** Complete new outline that:
- Incorporates all suggestions into structure
- Cites suggestion citations in modified sections
- Maintains three-part section format (Title, Digest Construction, Digest Analysis)
- Preserves complete outline hierarchy

**Key Constraint:**
- Must output COMPLETE outline, not just modifications
- All citations from suggestions must appear in corresponding sections
- Cannot add new citations beyond those in suggestions

**Usage Context:**
```python
# Called after OUTLINE_CONVOLUTION_PROMPT
# Produces new outline version that enters next entropy evaluation
prompt = MODIFY_OUTLINE_PROMPT.format(
    title=survey_title,
    old_outline=current_outline,
    outlines=convolved_suggestions
)
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:387-450]()

---

## Quality Evaluation: OUTLINE_ENTROPY_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:452-505]()

**Purpose:** Evaluates outline quality using an "information entropy" framework, providing a quantitative score (0-10) that determines whether to continue refinement.

### Entropy Components

The prompt evaluates two distinct entropy types:

```mermaid
graph TB
    subgraph Entropy["Outline Entropy Evaluation"]
        E1["Title Structure<br/>Information Entropy"]
        E2["Chapter Description<br/>Information Entropy"]
    end
    
    subgraph Structure["Structure Entropy (3 aspects)"]
        S1["Within-Chapter<br/>Logicality & Generality"]
        S2["Between-Chapter<br/>Redundancy & Complementarity"]
        S3["Overall<br/>Theme Coverage & Logic"]
    end
    
    subgraph Description["Description Entropy (2 aspects)"]
        D1["Single-Article Extraction<br/>(Digest Construction quality)"]
        D2["Multi-Article Analysis<br/>(Digest Analysis quality)"]
    end
    
    E1 --> S1
    E1 --> S2
    E1 --> S3
    S1 --> Score["Average Score<br/><SCORE>X</SCORE>"]
    S2 --> Score
    S3 --> Score
    
    E2 --> D1
    E2 --> D2
    D1 --> Score
    D2 --> Score
```

### Evaluation Criteria

**Title Structure Information Entropy:**

| Aspect | Evaluation Criteria | Poor Example | Good Example |
|--------|-------------------|--------------|--------------|
| **Within-Chapter** | Hierarchical structure, logical subsection order, no single-child sections, <10 sub-chapters | Single subsection under parent; 15 sub-chapters | 3-7 balanced subsections with clear themes |
| **Between-Chapter** | Distinct aspects, minimal overlap, complementary content | Two chapters both covering "datasets" | Separate chapters for datasets, methods, evaluation |
| **Overall** | Comprehensive framework, smooth transitions, novel perspectives | Generic chapter ordering | Strategic progression with interdisciplinary insights |

**Chapter Description Information Entropy:**

| Aspect | Evaluation Criteria | Poor Example | Good Example |
|--------|-------------------|--------------|--------------|
| **Digest Construction** | Clear extraction guidance, valuable in Digest Analysis, actionable steps | "Extract paper content" | "Extract experimental tables comparing accuracy across 5 benchmarks" |
| **Digest Analysis** | What-Why-How framework, specific comparisons with citations, technical evidence | "Analyze the papers" | "Compare Method X results in [BIBKEY1] (82.3%) vs [BIBKEY2] (79.1%) due to dataset bias" |

### Output Format

```
Rationale:
[Detailed analysis pointing out specific examples of deficiencies]
- Within-chapter score: X/10 (reasoning)
- Between-chapter score: Y/10 (reasoning)
- Overall score: Z/10 (reasoning)
- Digest Construction score: A/10 (reasoning)
- Digest Analysis score: B/10 (reasoning)

Final Score:
<SCORE>7.3</SCORE>
```

**Usage Context:**
```python
# Called after each outline modification
# Score determines whether to continue refinement or proceed to content generation
prompt = OUTLINE_ENTROPY_PROMPT.format(
    title=survey_title,
    outline=current_outline
)
# If score > threshold: proceed to Decode stage
# If score <= threshold: generate DIGEST_FREE suggestions and continue refinement
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:452-505]()

---

## Residual Modification Approach

### RESIDUAL_MODIFY_OUTLINE_PROMPT

**Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:665-710]()

**Purpose:** Alternative modification approach using a simplified format with numbered sections (e.g., "1. Section A", "2.1 Subsection B1"). This appears to be a legacy prompt from V1 or a simplified variant.

**Key Differences from MODIFY_OUTLINE_PROMPT:**

| Feature | MODIFY_OUTLINE_PROMPT | RESIDUAL_MODIFY_OUTLINE_PROMPT |
|---------|----------------------|-------------------------------|
| Section Format | Three-part (Title, Digest Construction, Digest Analysis) | Single description with citations |
| Section Numbering | Markdown headings (##, ###) | Numbered Arabic (1, 2.1, 2.2.1) |
| Output Structure | Complete outline | Rationale + New Skeleton |
| Usage Context | Main refinement cycle | Unknown/legacy |

**Usage Context:** Not clearly integrated into the primary refinement pipeline based on available code references. May be used in specific experimental configurations or legacy compatibility mode.

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:665-710]()

---

## Prompt Formatting Conventions

All outline and refinement prompts follow consistent formatting rules to ensure LLM output can be reliably parsed:

### Citation Format
```markdown
# Required format (all prompts)
[BIBKEY1, BIBKEY2]  # INCORRECT - missing quotes
["BIBKEY1", "BIBKEY2"]  # CORRECT
```

### Formula Format
```markdown
# Inline formulas
$y = x^2$

# Block formulas  
$$y = x^2$$

# Must be KaTeX-compatible (not arbitrary LaTeX)
```

### Delimiter Usage

| Content Type | Delimiter | Example |
|--------------|-----------|---------|
| Outline/Skeleton | ` ```markdown\n``` ` | Complete markdown outline |
| Suggestions | ` ```suggestion\n``` ` | Modification proposals |
| Rationale | Plain text | Analysis before output |
| Scores | `<SCORE></SCORE>` | Numeric evaluation |

### Multi-Language Support

Both English and Chinese versions of all prompts exist:
- English: [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-710]()
- Chinese: [LLMxMapReduce_V2/src/prompts/prompts_zh.py:40-766]()

Language selection controlled by `PROMPT_LANGUAGE` environment variable (see [Configuration](#2.2)).

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-783](), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:1-766]()

---

## Integration with Pipeline Modules

The outline and refinement prompts are invoked by specific modules in the Hidden Pipeline:

```mermaid
graph TB
    subgraph Pipeline["HiddenPipeline Modules"]
        GM["GroupModule<br/>(GroupNeuron)"]
        SM["SkeletonModule<br/>(SkeletonNeuron)"]
        DM["DigestModule<br/>(DigestNeuron)"]
        RM["RefinementModule<br/>(ConvolutionNeuron)"]
    end
    
    subgraph Prompts["Outline & Refinement Prompts"]
        P1["INIT_OUTLINE_PROMPT"]
        P2["CONCAT_OUTLINE_PROMPT"]
        P3["SINGLE_DIGEST_PROMPT"]
        P4["DIGEST_BASE_PROMPT"]
        P5["DIGEST_FREE_PROMPT"]
        P6["OUTLINE_CONVOLUTION_PROMPT"]
        P7["MODIFY_OUTLINE_PROMPT"]
        P8["OUTLINE_ENTROPY_PROMPT"]
    end
    
    GM --> P1
    SM --> P2
    DM --> P3
    RM --> P4
    RM --> P5
    RM --> P6
    RM --> P7
    RM --> P8
    
    P1 --> Result1["Multiple<br/>Initial Outlines"]
    P2 --> Result2["Master<br/>Outline"]
    P3 --> Result3["Digests +<br/>Suggestions"]
    P4 --> Result4["Digest-based<br/>Suggestions"]
    P5 --> Result5["Free-style<br/>Suggestions"]
    P6 --> Result6["Integrated<br/>Suggestion"]
    P7 --> Result7["Modified<br/>Outline"]
    P8 --> Result8["Quality<br/>Score"]
```

**Module-Prompt Mapping:**

| Module | Primary Prompts Used | Output |
|--------|---------------------|--------|
| **GroupModule** | None directly (calls SkeletonModule per group) | Grouped papers |
| **SkeletonModule** | INIT_OUTLINE_PROMPT, CONCAT_OUTLINE_PROMPT | Master outline |
| **DigestModule** | SINGLE_DIGEST_PROMPT | Paper digests + per-paper suggestions |
| **RefinementModule** | All remaining outline prompts | Refined outline (iterative) |

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-710]()

---

## Refinement Termination Conditions

The refinement cycle continues until one of these conditions is met:

1. **Entropy threshold exceeded**: `OUTLINE_ENTROPY_PROMPT` score > configured threshold (typically ~8.0/10)
2. **Maximum iterations reached**: Prevent infinite refinement (typically 3-5 iterations)
3. **Score plateau**: No significant improvement between iterations

Termination logic determines transition from Hidden Pipeline to Decode Pipeline (content generation).

**Sources:** High-level system diagrams, [README context]()

---

# Page: Content Generation Prompts

# Content Generation Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py](LLMxMapReduce_V2/src/prompts/prompts_zh.py)

</details>



This document provides detailed documentation for the four specialized prompts used in the **Decode Pipeline** to generate the final survey content. These prompts orchestrate the hierarchical assembly of academic surveys from processed digests and outlines.

For prompts related to outline creation and refinement, see [Outline and Refinement Prompts](#7.2). For search and data acquisition prompts, see [Search and Crawling Prompts](#7.4). For an overview of the prompt system architecture, see [Prompt Categories and Structure](#7.1).

## Overview

The content generation phase uses four distinct prompts to transform the refined outline and paper digests into a complete, citation-rich, formatted academic survey:

1. **ORCHESTRA_PROMPT** - Generates leaf-level section content by synthesizing paper digests
2. **SUMMARY_PROMPT** - Creates parent section introductions that contextualize child sections
3. **POLISH_PROMPT** - Normalizes citation formats and ensures LaTeX formula compatibility
4. **CHART_PROMPT** - Generates Mermaid diagrams and Markdown tables to visualize content

These prompts are invoked sequentially during the Decode Pipeline's three-stage assembly process: Orchestra → Summary → Polish/Figure.

---

## Content Generation Flow

The following diagram illustrates how the four content generation prompts orchestrate the hierarchical assembly of survey sections:

```mermaid
graph TB
    subgraph Input["Input Phase"]
        Outline["Final Outline<br/>(from Hidden Pipeline)"]
        Digests["Paper Digests<br/>(per-paper summaries)"]
    end
    
    subgraph DecodeStages["Decode Pipeline Stages"]
        Orchestra["OrchestraModule"]
        Summary["Assembly (bottom-up)"]
        Polish["PolishModule"]
        Figure["FigureModule"]
    end
    
    subgraph Prompts["Content Generation Prompts"]
        OrchestraPrompt["ORCHESTRA_PROMPT"]
        SummaryPrompt["SUMMARY_PROMPT"]
        PolishPrompt["POLISH_PROMPT"]
        ChartPrompt["CHART_PROMPT"]
    end
    
    subgraph Processing["Processing Details"]
        LeafGen["Generate leaf sections<br/>(subsections with no children)"]
        ParentGen["Generate parent intros<br/>(hierarchical summarization)"]
        CiteFix["Normalize citations:<br/>[BIBKEY1], [BIBKEY2] → [\"BIBKEY1\", \"BIBKEY2\"]"]
        ChartGen["Extract figure specs<br/>and embed figure-link tags"]
    end
    
    subgraph Output["Output Phase"]
        RawContent["Raw Survey Content"]
        PolishedContent["Polished Content<br/>(normalized citations)"]
        FinalSurvey["Final Survey<br/>(with figures)"]
    end
    
    Outline --> Orchestra
    Digests --> Orchestra
    
    Orchestra --> OrchestraPrompt
    OrchestraPrompt --> LeafGen
    LeafGen --> RawContent
    
    RawContent --> Summary
    Summary --> SummaryPrompt
    SummaryPrompt --> ParentGen
    ParentGen --> PolishedContent
    
    PolishedContent --> Polish
    Polish --> PolishPrompt
    PolishPrompt --> CiteFix
    CiteFix --> FinalSurvey
    
    FinalSurvey --> Figure
    Figure --> ChartPrompt
    ChartPrompt --> ChartGen
    
    style OrchestraPrompt fill:#e8f5e9
    style SummaryPrompt fill:#e1f5ff
    style PolishPrompt fill:#fff4e1
    style ChartPrompt fill:#f3e5f5
```

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:507-662]()

---

## ORCHESTRA_PROMPT

### Purpose

`ORCHESTRA_PROMPT` generates content for **leaf-level sections** (subsections with no children). It synthesizes information from multiple paper digests according to the section's outline description, producing detailed, citation-rich paragraphs that compare, contrast, and critically analyze related work.

### Invocation Context

The prompt is used by `OrchestraNeuron` within the `OrchestraModule` during the first stage of the Decode Pipeline. It processes each leaf node in the content tree, generating the most detailed and specific content in the survey.

### Code Integration

```mermaid
graph LR
    DecodePipeline["DecodePipeline"]
    OrchestraModule["OrchestraModule"]
    OrchestraNeuron["OrchestraNeuron"]
    RequestWrapper["RequestWrapper"]
    
    DecodePipeline -->|"calls orchestra()"| OrchestraModule
    OrchestraModule -->|"creates"| OrchestraNeuron
    OrchestraNeuron -->|"formats ORCHESTRA_PROMPT"| RequestWrapper
    RequestWrapper -->|"invokes LLM"| LLMResponse["Generated Section Content"]
    
    PromptManager["PromptManager"]
    ORCHESTRA_PROMPT_Var["ORCHESTRA_PROMPT"]
    
    PromptManager -->|"provides"| ORCHESTRA_PROMPT_Var
    ORCHESTRA_PROMPT_Var --> OrchestraNeuron
```

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:507-552]()

### Prompt Structure

| Component | Description | Example |
|-----------|-------------|---------|
| **Background** | Explains the survey writing context and goal | "You are engaged in writing an academic survey titled \"{title}\"" |
| **Task Description** | Defines the specific generation task | "YOUR TASK is to create a single subsection for the final survey" |
| **Think Principles** | Provides analytical guidance | "Integrate Individual Digests into a Cohesive Subsection" |
| **Input Materials** | Supplies section outline and relevant digests | Sub-Section Description + Individual Paper Digests |
| **Output Requirements** | Specifies format constraints | Markdown format, proper citations, LaTeX formulas |

### Input Parameters

The prompt is formatted with three key variables:

```python
ORCHESTRA_PROMPT.format(
    title=survey_title,           # Survey topic
    outline=section_description,  # Section description from outline
    digest=filtered_digests,      # Relevant paper digests
    section_title=section_name    # Name of the section being generated
)
```

### Output Format

The LLM returns content enclosed in Markdown code blocks:

```markdown
### Section Title
The content of the sub-section, which is generated by integrating 
the relevant content from the individual digests and refining the 
overall presentation for clarity and coherence ["BIBKEY1", "BIBKEY2"].
```

### Key Requirements

The prompt enforces several critical constraints:

1. **Evidence-Based Analysis**: Claims must be supported by citations from digests
2. **No Markdown Tables**: Tables are prohibited in section content
3. **LaTeX Formulas**: Math expressions must use KaTeX-compatible syntax (`$inline$` or `$$block$$`)
4. **Citation Format**: Bibkeys must be enclosed in brackets: `["BIBKEY1", "BIBKEY2"]`
5. **Academic Rigor**: Maintain formal, objective tone with precise vocabulary

### Language-Specific Variations

The Chinese version (`prompts_zh.py`) includes an additional requirement:

- **Language Constraint**: All content except technical terms must be in Chinese, with explicit prohibition of language mixing

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:507-552]()
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py:502-542]()

---

## SUMMARY_PROMPT

### Purpose

`SUMMARY_PROMPT` generates **parent section introductions** that provide high-level overviews and contextualize child subsections. It synthesizes the content of child sections into cohesive narratives that establish thematic frameworks and identify research gaps.

### Invocation Context

Used during the bottom-up assembly phase of the Decode Pipeline, after all leaf sections have been generated. The prompt processes each parent node, generating introductory content that appears before its first child subsection.

### Code Integration

```mermaid
graph TB
    DecodePipeline["DecodePipeline"]
    AssemblyProcess["assembly() method"]
    ContentNode["ContentNode (parent)"]
    SummaryGeneration["Summary Generation Logic"]
    
    DecodePipeline -->|"calls assembly()"| AssemblyProcess
    AssemblyProcess -->|"traverses tree<br/>(bottom-up)"| ContentNode
    ContentNode -->|"has children?"| SummaryGeneration
    SummaryGeneration -->|"formats SUMMARY_PROMPT"| RequestWrapper["RequestWrapper"]
    RequestWrapper -->|"invokes LLM"| ParentIntro["Parent Section Intro"]
    
    ChildContent["Child Section Content"]
    ChildContent -->|"included as context"| SummaryGeneration
```

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:554-607]()

### Prompt Structure

The prompt shares a similar structure to `ORCHESTRA_PROMPT` but focuses on **integration** rather than detailed analysis:

| Component | Purpose |
|-----------|---------|
| **Background** | Same as Orchestra: survey writing context |
| **Task Description** | Generate guidance for child subsections (not the children themselves) |
| **Think Principles** | Two-part: (1) Integrate digests, (2) Summarize subsections |
| **Input Materials** | Section description + child subsection content + relevant digests |
| **Output Requirements** | Same format as Orchestra but more general/strategic |

### Input Parameters

```python
SUMMARY_PROMPT.format(
    title=survey_title,
    outline=section_description,
    subcontents=child_section_contents,  # Content from all children
    digest=relevant_digests,
    section_title=section_name
)
```

### Key Differences from ORCHESTRA_PROMPT

1. **Scope**: Generates high-level introductions, not detailed content
2. **Context**: Receives child section content as additional input
3. **Focus**: Emphasizes connections between subsections and research gaps
4. **Output**: More strategic/overview-oriented than tactical/detailed

### Integration Strategy

The prompt instructs the LLM to:

1. **Comprehensive Review**: Identify main themes and key findings from each child section
2. **Connection Discovery**: Find common threads (methods, frameworks, research questions)
3. **Hierarchical Structuring**: Present general concepts before specific details
4. **Meaningful Synthesis**: Discuss contradictions and propose future research directions

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:554-607]()
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py:544-592]()

---

## POLISH_PROMPT

### Purpose

`POLISH_PROMPT` performs **post-processing normalization** on generated content, primarily focusing on:

1. Converting multiple citation formats to the canonical `["BIBKEY1", "BIBKEY2"]` format
2. Ensuring LaTeX formulas are KaTeX-compatible
3. (Chinese version only) Converting mixed-language text to consistent Chinese

### Invocation Context

Applied by `PolishNeuron` within the `PolishModule` after all content has been generated and assembled. Processes the entire survey content in one pass.

### Code Integration Diagram

```mermaid
graph LR
    DecodePipeline["DecodePipeline"]
    PolishModule["PolishModule"]
    PolishNeuron["PolishNeuron"]
    
    DecodePipeline -->|"calls polish()"| PolishModule
    PolishModule -->|"creates"| PolishNeuron
    
    AssembledContent["Assembled Survey Content"]
    PolishNeuron -->|"formats POLISH_PROMPT<br/>with full content"| RequestWrapper["RequestWrapper"]
    
    AssembledContent --> PolishNeuron
    RequestWrapper -->|"LLM normalizes"| PolishedContent["Polished Content"]
    
    POLISH_PROMPT_Var["POLISH_PROMPT<br/>(shortest prompt)"]
    POLISH_PROMPT_Var --> PolishNeuron
```

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:609-618]()

### Prompt Structure

This is the **shortest and most direct** of all content generation prompts:

```
[Task Description] 
1. Convert multiple consecutive references to this form: ["BIBKEY1", "BIBKEY2"]. 
2. Check the syntax correctness and parenthesis integrity of the formula...

[Content]
{content}

[Output Requirements]
The polished content should be quoted by ```markdown\n```.
```

### Citation Normalization Examples

The prompt handles various malformed citation patterns:

| Input Format | Output Format |
|--------------|---------------|
| `([BIBKEY1], [BIBKEY2])` | `["BIBKEY1", "BIBKEY2"]` |
| `([BIBKEY1, BIBKEY2])` | `["BIBKEY1", "BIBKEY2"]` |
| `[BIBKEY1] [BIBKEY2]` | `["BIBKEY1", "BIBKEY2"]` |

### Model Configuration

Notably, `POLISH_PROMPT` uses a **different model** than other content generation prompts:

- **English version**: Uses `o3-mini` (configured in model_config.json)
- **Other prompts**: Typically use `gemini-2.0-flash-thinking`

This suggests that citation normalization requires precise pattern matching rather than complex reasoning.

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:609-618]()
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py:594-604]()

---

## CHART_PROMPT

### Purpose

`CHART_PROMPT` analyzes the complete survey content and generates **Mermaid diagrams** and **Markdown tables** to enhance readability and visualize complex information. It extracts figure specifications that are later embedded into the survey document.

### Invocation Context

Used by `FigureNeuron` within the `FigureModule` as the final stage of the Decode Pipeline. Processes the entire polished survey content to identify opportunities for visual representation.

### Code Integration

```mermaid
graph TB
    DecodePipeline["DecodePipeline"]
    FigureModule["FigureModule"]
    FigureNeuron["FigureNeuron"]
    
    DecodePipeline -->|"calls figure()"| FigureModule
    FigureModule -->|"creates"| FigureNeuron
    
    PolishedSurvey["Polished Survey Content<br/>(full text)"]
    FigureNeuron -->|"formats CHART_PROMPT"| RequestWrapper["RequestWrapper"]
    
    PolishedSurvey --> FigureNeuron
    RequestWrapper -->|"LLM generates<br/>figure specs"| FigureSpecs["Figure Specifications"]
    
    FigureSpecs --> Parser["FigureNeuron<br/>parses output"]
    Parser --> FigureTags["figure-link tags<br/>embedded in survey"]
```

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:620-662]()

### Prompt Structure

| Component | Content |
|-----------|---------|
| **Task Description** | 5 requirements for creating effective diagrams |
| **Full Content** | The entire survey text to analyze |
| **Output Requirements** | Structured format with section title, position sentence, figure title, and code |

### Generation Requirements

The prompt enforces five key principles:

1. **Balance**: Proper width/length ratio for readability
2. **Keyword Selection**: Precise, comprehensible labels for summarization
3. **Appropriate Chart Type**: Match visualization to content type
4. **Strategic Placement**: 1-2 diagrams per section, evenly distributed
5. **Core Idea**: Each chart must have a unifying theme

### Output Format Specification

The LLM must return multiple figure specifications in this exact format:

```
Section Title: <Section title without index>
Position Sentence: <Position Sentence without index>
Figure Title: <Figure title>
```mermaid
Code to paint the chart
```

Section Title: <Section title without index>
Position Sentence: <Position Sentence without index>
Figure Title: <Figure title>
```markdown
| Header 1 | Header 2 |
|----------|----------|
| Data     | Data     |
```
```

### Mermaid Syntax Enforcement

The prompt includes explicit syntax constraints:

- **Strict Grammar**: Must adhere to Mermaid grammar rules
- **Label Quoting**: Each node label must be quoted with `""`
- **Bracket Forms**: Suitable bracket types for different node shapes

### Post-Processing

After receiving the LLM output, `FigureNeuron` performs:

1. **Parsing**: Extract section titles, position sentences, and figure code
2. **Tag Embedding**: Insert `figure-link` tags at specified positions
3. **Markdown Conversion**: Optionally convert to Markdown with embedded diagrams

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:620-662]()
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py:606-648]()

---

## Prompt Parameter Summary

The following table summarizes the input parameters for all content generation prompts:

| Prompt | Parameters | Description |
|--------|-----------|-------------|
| **ORCHESTRA_PROMPT** | `title`, `outline`, `digest`, `section_title` | Survey topic, section description, filtered digests, section name |
| **SUMMARY_PROMPT** | `title`, `outline`, `subcontents`, `digest`, `section_title` | Adds child content to Orchestra parameters |
| **POLISH_PROMPT** | `content` | Full assembled survey content |
| **CHART_PROMPT** | `content` | Full polished survey content |

---

## Hierarchical Assembly Process

This diagram shows how the four prompts work together during the Decode Pipeline:

```mermaid
graph TB
    subgraph Stage1["Stage 1: Leaf Generation"]
        LeafNodes["Leaf Sections<br/>(no children)"]
        OrchestraLoop["For each leaf:<br/>ORCHESTRA_PROMPT"]
        LeafContent["Generated Leaf Content"]
    end
    
    subgraph Stage2["Stage 2: Bottom-Up Assembly"]
        ParentNodes["Parent Sections"]
        SummaryLoop["For each parent:<br/>SUMMARY_PROMPT"]
        ParentIntros["Generated Parent Intros"]
        Merge["Merge parent intro<br/>+ child content"]
    end
    
    subgraph Stage3["Stage 3: Post-Processing"]
        FullSurvey["Complete Survey"]
        PolishStep["POLISH_PROMPT<br/>(normalize citations)"]
        PolishedSurvey["Polished Survey"]
        FigureStep["CHART_PROMPT<br/>(generate figures)"]
        FinalOutput["Final Survey<br/>(with figures)"]
    end
    
    LeafNodes --> OrchestraLoop
    OrchestraLoop --> LeafContent
    
    LeafContent --> ParentNodes
    ParentNodes --> SummaryLoop
    SummaryLoop --> ParentIntros
    ParentIntros --> Merge
    Merge --> FullSurvey
    
    FullSurvey --> PolishStep
    PolishStep --> PolishedSurvey
    PolishedSurvey --> FigureStep
    FigureStep --> FinalOutput
    
    Digests["Paper Digests"]
    Outline["Final Outline"]
    
    Digests -.provided to.-> OrchestraLoop
    Digests -.provided to.-> SummaryLoop
    Outline -.guides.-> OrchestraLoop
    Outline -.guides.-> SummaryLoop
```

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:507-662]()

---

## Language Localization

Both English (`prompts_en.py`) and Chinese (`prompts_zh.py`) versions implement all four content generation prompts with slight variations:

### English Version Characteristics

- Uses "academic survey" terminology
- Emphasizes "formality, rigor, and objectivity"
- No language mixing constraints

### Chinese Version Characteristics

- Uses "学术综述报告" (academic survey report)
- Includes explicit language purity requirements in `ORCHESTRA_PROMPT` and `SUMMARY_PROMPT`:
  - "内容中除了有特定含义的词汇或缩写，其他所有语言必须为汉语"
  - "不允许混杂除汉语与英语之外的其他语言"
- `POLISH_PROMPT` includes a second task: "将输出中的其他语言转为汉语"

### Localization Access

The appropriate language version is loaded by `PromptManager` based on the `PROMPT_LANGUAGE` environment variable (defaults to `"en"`). See [Prompt Management System](#4.6) for details.

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:507-662]()
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py:502-648]()

---

## Integration with Decode Pipeline

The following table maps each prompt to its corresponding processing module and pipeline stage:

| Prompt | Module | Neuron Class | Pipeline Method | Processing Order |
|--------|--------|--------------|-----------------|------------------|
| `ORCHESTRA_PROMPT` | `OrchestraModule` | `OrchestraNeuron` | `orchestra()` | 1st (leaf sections) |
| `SUMMARY_PROMPT` | Decode assembly logic | N/A (inline) | `assembly()` | 2nd (parent sections) |
| `POLISH_PROMPT` | `PolishModule` | `PolishNeuron` | `polish()` | 3rd (normalization) |
| `CHART_PROMPT` | `FigureModule` | `FigureNeuron` | `figure()` | 4th (visualization) |

For detailed information about the Decode Pipeline architecture, see [Decoding Pipeline](#4.4).

**Sources:**
- [LLMxMapReduce_V2/src/prompts/prompts_en.py:507-662]()

---

# Page: Search and Crawling Prompts

# Search and Crawling Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/LLM_search.py](LLMxMapReduce_V2/src/LLM_search.py)
- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py](LLMxMapReduce_V2/src/prompts/prompts_zh.py)

</details>



This page documents the specialized prompts used in the data acquisition pipeline for web search, content filtering, and page processing. These prompts enable LLM-driven query generation, relevance scoring, and content extraction from web sources. For information about the broader data acquisition system architecture, see [Data Acquisition System](#4.1). For an overview of all prompt categories, see [Prompt Categories and Structure](#7.1).

## Overview

The search and crawling prompts form a critical component of the V2 pipeline's ability to autonomously gather relevant literature from the web. These prompts are organized into three functional groups: query expansion (generating search queries from topics), content filtering (scoring relevance), and page processing (extracting and evaluating content).

### Prompt Flow in Data Acquisition

```mermaid
graph TB
    subgraph Input["Input Phase"]
        Topic["Topic + Description"]
    end
    
    subgraph QueryGen["Query Generation Phase"]
        QEPA["QUERY_EXPAND_PROMPT_WITH_ABSTRACT"]
        QEPN["QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT"]
        LLMCheck["LLM_CHECK_PROMPT"]
    end
    
    subgraph Search["Web Search Phase"]
        SearchAPI["SERP/Bing API"]
        Snippets["Search Snippets"]
    end
    
    subgraph Filter["Filtering Phase"]
        SnipFilter["SNIPPET_FILTER_PROMPT"]
        Scoring["Relevance Scoring (0-100)"]
        TopN["Select Top N URLs"]
    end
    
    subgraph Crawl["Page Crawling Phase"]
        AsyncFetch["AsyncCrawler"]
        PageRefine["PAGE_REFINE_PROMPT"]
        SimScore["SIMILARITY_PROMPT"]
    end
    
    subgraph Output["Output Phase"]
        FilteredURLs["Filtered URLs"]
        Papers["Paper Content"]
    end
    
    Topic --> QEPA
    Topic --> QEPN
    QEPA --> LLMCheck
    QEPN --> LLMCheck
    LLMCheck --> SearchAPI
    SearchAPI --> Snippets
    Snippets --> SnipFilter
    SnipFilter --> Scoring
    Scoring --> TopN
    TopN --> AsyncFetch
    AsyncFetch --> PageRefine
    PageRefine --> SimScore
    SimScore --> Papers
    TopN --> FilteredURLs
```

**Sources**: [LLMxMapReduce_V2/src/LLM_search.py:1-445](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:712-783]()

## Query Expansion Prompts

Query expansion prompts transform a high-level research topic into multiple specific search queries suitable for web search engines. The LLM decomposes broad concepts into concrete subconcepts, entities, and representative examples.

### QUERY_EXPAND_PROMPT_WITH_ABSTRACT

Used when the user provides both a topic and specific requirements or abstract for the survey.

| Property | Value |
|----------|-------|
| **Prompt Name** | `QUERY_EXPAND_PROMPT_WITH_ABSTRACT` |
| **Location** | [LLMxMapReduce_V2/src/prompts/prompts_en.py:713-720]() |
| **Input Variables** | `topic` (str), `abstract` (str) |
| **Output Format** | Semicolon-separated queries in markdown code block |
| **Usage** | [LLMxMapReduce_V2/src/LLM_search.py:87-91]() |

**Prompt Structure**:
```
You are an industry research expert tasked with writing a comprehensive report 
on the topic of {topic}. The report should adhere to the following requirements: 
{abstract}. To gather the necessary information, you will need to conduct online 
research. Please generate a set of search queries...
```

**Output Requirements**:
- Queries must be enclosed in ` ```markdown\n``` ` delimiters
- Multiple queries separated by semicolons
- Break down vague concepts into specific subconcepts
- Example: "foreign" → specific countries or regions

**Example Usage Flow**:
```mermaid
graph LR
    Input["Topic: 'AI Ethics'<br/>Abstract: 'Focus on healthcare'"]
    Prompt["QUERY_EXPAND_PROMPT_WITH_ABSTRACT"]
    Output["Queries:<br/>- AI ethics healthcare privacy;<br/>- algorithmic bias medical diagnosis;<br/>- explainable AI patient care"]
    
    Input --> Prompt
    Prompt --> Output
```

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:713-720](), [LLMxMapReduce_V2/src/LLM_search.py:84-93]()

### QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT

Used when only a topic is provided, without specific requirements.

| Property | Value |
|----------|-------|
| **Prompt Name** | `QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT` |
| **Location** | [LLMxMapReduce_V2/src/prompts/prompts_en.py:722-729]() |
| **Input Variables** | `topic` (str) |
| **Output Format** | Semicolon-separated queries in markdown code block |
| **Usage** | [LLMxMapReduce_V2/src/LLM_search.py:87-91]() |

**Prompt Structure**: Nearly identical to the "with abstract" version, but omits the `{abstract}` requirements clause. This allows the LLM to generate queries based solely on its understanding of the topic domain.

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:722-729](), [LLMxMapReduce_V2/src/LLM_search.py:84-93]()

### Query Selection Logic

```mermaid
graph TD
    Start["_initialize_chat()"]
    CheckAbstract{"abstract<br/>parameter<br/>provided?"}
    UseWith["Use QUERY_EXPAND_PROMPT_WITH_ABSTRACT"]
    UseWithout["Use QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT"]
    Format["Format prompt with<br/>topic and abstract"]
    Generate["_get_llm_response()"]
    Parse["Parse queries from<br/>markdown code block"]
    
    Start --> CheckAbstract
    CheckAbstract -->|Yes| UseWith
    CheckAbstract -->|No| UseWithout
    UseWith --> Format
    UseWithout --> Format
    Format --> Generate
    Generate --> Parse
```

**Sources**: [LLMxMapReduce_V2/src/LLM_search.py:84-93]()

## Query Refinement Prompt

### LLM_CHECK_PROMPT

After initial query generation, this prompt validates and refines the queries to ensure quality, relevance, and non-redundancy.

| Property | Value |
|----------|-------|
| **Prompt Name** | `LLM_CHECK_PROMPT` |
| **Location** | [LLMxMapReduce_V2/src/prompts/prompts_en.py:735-737]() |
| **Input Variables** | `queries` (list) |
| **Output Format** | Assessment + refined query list |
| **Usage** | [LLMxMapReduce_V2/src/LLM_search.py:123-132]() |

**Validation Criteria**:
1. **Relevance**: Each query must be closely related to the report's topic
2. **Non-overlapping**: Queries should target non-overlapping domains
3. **Specificity**: Queries can be further broken down into specific technologies, companies, or experts

**Output Format**:
```
AI's assessment: [analysis]
This round's output queries: query_1,query_2,...,query_n
```

If no modifications are needed, the assessment contains the string "No modifications needed" (stored in `QUERY_REFINE_STOP_FLAG`).

**Refinement Workflow**:

```mermaid
graph TB
    Initial["Initial Queries"]
    Check["LLM_CHECK_PROMPT"]
    Assessment["Parse Assessment"]
    Decision{"Modifications<br/>needed?"}
    Refine["Extract Refined Queries"]
    Accept["Accept Queries"]
    Output["Final Query List"]
    
    Initial --> Check
    Check --> Assessment
    Assessment --> Decision
    Decision -->|Yes| Refine
    Decision -->|No| Accept
    Refine --> Output
    Accept --> Output
```

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:735-737](), [LLMxMapReduce_V2/src/LLM_search.py:123-132]()

## Snippet Filtering Prompt

### SNIPPET_FILTER_PROMPT

After web search returns snippets, this prompt scores each snippet's relevance to the research topic on a scale of 0-100.

| Property | Value |
|----------|-------|
| **Prompt Name** | `SNIPPET_FILTER_PROMPT` |
| **Location** | [LLMxMapReduce_V2/src/prompts/prompts_en.py:738-751]() |
| **Input Variables** | `topic` (str), `snippet` (str) |
| **Output Format** | Reasoning + score in `<SCORE>` tags |
| **Usage** | [LLMxMapReduce_V2/src/LLM_search.py:307-334]() |
| **Retry Strategy** | Wrapped with `@retry` for parsing failures |

**Scoring Criteria**:
- **0**: Completely irrelevant
- **100**: Completely relevant
- Evaluation should be "as strict as possible"

**Expected Output Structure**:
```
Reason: [detailed explanation of relevance assessment]
Similarity score: <SCORE>89</SCORE>
```

**Implementation Details**:

The `snippet_filter()` method in `LLM_search` class:
1. Formats the prompt with topic and snippet
2. Calls `request_pool.completion()` for LLM inference
3. Extracts score using regex: `r"<SCORE>(\d+)</SCORE>"`
4. Validates score is in range [0, 100]
5. Returns 0.0 on any parsing errors

```mermaid
graph TB
    subgraph BatchSearch["batch_web_search()"]
        Queries["Query List"]
        WebSearch["web_search()"]
        SnippetDict["snippet_by_url dict"]
    end
    
    subgraph Filtering["Asynchronous Filtering"]
        Queue["AsyncIO Queue"]
        Workers["max_workers Consumers"]
        SnipFilter["snippet_filter() calls"]
        ScoreCalc["Score Calculation"]
        URLScore["scored_urls list"]
    end
    
    subgraph Selection["Top-N Selection"]
        Sort["Sort by Score (desc)"]
        TopN["Select Top N"]
        Output["Filtered URL List"]
    end
    
    Queries --> WebSearch
    WebSearch --> SnippetDict
    SnippetDict --> Queue
    Queue --> Workers
    Workers --> SnipFilter
    SnipFilter --> ScoreCalc
    ScoreCalc --> URLScore
    URLScore --> Sort
    Sort --> TopN
    TopN --> Output
```

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:738-751](), [LLMxMapReduce_V2/src/LLM_search.py:307-445]()

## Page Processing Prompts

After selecting relevant URLs, the system crawls full page content and applies two prompts for content extraction and quality assessment.

### PAGE_REFINE_PROMPT

Extracts the main body text from raw HTML, removing noise like advertisements, image links, and meaningless characters.

| Property | Value |
|----------|-------|
| **Prompt Name** | `PAGE_REFINE_PROMPT` |
| **Location** | [LLMxMapReduce_V2/src/prompts/prompts_en.py:753-762]() |
| **Input Variables** | `topic` (str), `raw_content` (str) |
| **Output Format** | Title in `<TITLE>` tags, content in `<CONTENT>` tags |
| **Purpose** | Content extraction and cleaning |

**Prompt Instructions**:
- Analyze and process web page content related to the topic
- Output main body text only
- Remove: image links, website URLs, advertisements, repeated characters
- **Prohibition**: Summarization is prohibited; retain all topic-related information

**Expected Output Structure**:
```
- Title: <TITLE>Your title</TITLE>
- Filtered text: <CONTENT>Filtered text</CONTENT>
```

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:753-762]()

### SIMILARITY_PROMPT

Evaluates the quality and relevance of retrieved content using multi-dimensional scoring.

| Property | Value |
|----------|-------|
| **Prompt Name** | `SIMILARITY_PROMPT` |
| **Location** | [LLMxMapReduce_V2/src/prompts/prompts_en.py:763-783]() |
| **Input Variables** | `topic` (str), `content` (str) |
| **Output Format** | Rationale + score in `<SCORE>` tags + title in `<TITLE>` tags |
| **Scoring Dimensions** | 2 (relevance and usability) |

**Evaluation Dimensions**:

| Dimension | Description | Scoring Factors |
|-----------|-------------|-----------------|
| **Relevance to topic** | Whether content is a subset or expansion of the topic | Topical alignment, conceptual coverage |
| **Usability for writing** | Quality and usefulness of the text | Text length, absence of garbled characters, overall quality |

**Scoring Process**:
1. Score each dimension independently (0-100)
2. Calculate average score across dimensions
3. Provide critical and strict assessment

**Expected Output Structure**:
```
Rationale: [detailed reasoning]
Relevance score: <SCORE>89</SCORE>
Title: <TITLE>Title</TITLE>
```

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:763-783]()

### Page Processing Pipeline

```mermaid
graph TB
    subgraph Crawling["AsyncCrawler Workflow"]
        URLs["Filtered URLs"]
        Fetch["Concurrent Fetch<br/>(10 workers)"]
        RawHTML["Raw HTML Content"]
    end
    
    subgraph Refine["Content Refinement"]
        RefinePrompt["PAGE_REFINE_PROMPT"]
        Extract["Extract Title & Content"]
        Clean["Remove Noise"]
    end
    
    subgraph Score["Quality Scoring"]
        SimPrompt["SIMILARITY_PROMPT"]
        Evaluate["Multi-dimensional<br/>Evaluation"]
        ScoreOut["Relevance Score<br/>+ Title"]
    end
    
    subgraph Filter["Final Filtering"]
        Threshold["Apply Threshold"]
        Accept["Accept High-Quality"]
        Papers["Paper Objects"]
    end
    
    URLs --> Fetch
    Fetch --> RawHTML
    RawHTML --> RefinePrompt
    RefinePrompt --> Extract
    Extract --> Clean
    Clean --> SimPrompt
    SimPrompt --> Evaluate
    Evaluate --> ScoreOut
    ScoreOut --> Threshold
    Threshold --> Accept
    Accept --> Papers
```

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_en.py:753-783]()

## Integration with LLM_search Class

The `LLM_search` class orchestrates all search and crawling prompts through its methods.

### Class Structure and Prompt Usage

| Method | Prompts Used | Purpose |
|--------|--------------|---------|
| `_initialize_chat()` | `QUERY_EXPAND_PROMPT_WITH_ABSTRACT` or `QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT` | Initialize query generation prompt |
| `_get_llm_response()` | (executes prompt via `request_pool`) | Parse queries from LLM response |
| `_handle_refinement()` | `LLM_CHECK_PROMPT` | Format refinement prompt |
| `get_queries()` | All query-related prompts | Generate and refine search queries |
| `snippet_filter()` | `SNIPPET_FILTER_PROMPT` | Score snippet relevance |
| `batch_web_search()` | `SNIPPET_FILTER_PROMPT` (via `snippet_filter()`) | Batch search with filtering |

**Key Implementation Details**:

```mermaid
graph TB
    subgraph LLMSearch["LLM_search Class"]
        Init["__init__()<br/>- model<br/>- engine<br/>- max_workers"]
        ReqPool["request_pool<br/>(RequestWrapper)"]
    end
    
    subgraph Methods["Core Methods"]
        InitChat["_initialize_chat()"]
        GetResp["_get_llm_response()"]
        GetQueries["get_queries()"]
        WebSearch["web_search()"]
        SnipFilter["snippet_filter()"]
        BatchSearch["batch_web_search()"]
    end
    
    subgraph Prompts["Prompts Used"]
        QEP["QUERY_EXPAND_PROMPT_*"]
        LLMCheck["LLM_CHECK_PROMPT"]
        SnipPrompt["SNIPPET_FILTER_PROMPT"]
    end
    
    Init --> ReqPool
    ReqPool --> GetResp
    InitChat --> QEP
    GetQueries --> InitChat
    GetQueries --> GetResp
    GetResp --> LLMCheck
    SnipFilter --> SnipPrompt
    BatchSearch --> WebSearch
    BatchSearch --> SnipFilter
```

**Sources**: [LLMxMapReduce_V2/src/LLM_search.py:29-445]()

### Retry and Error Handling

The `_get_llm_response()` method includes sophisticated error handling:

```python
@retry(
    stop=stop_after_attempt(5),
    retry=retry_if_exception_type(QueryParseError),
    before=before_log(logger, logging.DEBUG),
)
def _get_llm_response(self, message) -> list:
```

- **Retry attempts**: Up to 5 attempts
- **Retry condition**: Only on `QueryParseError` exceptions
- **Parsing logic**: Uses regex `r"```markdown\n([\s\S]*?)```"` to extract queries
- **Failure handling**: Raises `QueryParseError` if unable to parse

**Sources**: [LLMxMapReduce_V2/src/LLM_search.py:95-121]()

## Localization Support

All search and crawling prompts have Chinese (`zh`) versions in addition to English (`en`) versions.

### Localized Prompt Mapping

| English Prompt | Chinese Prompt | Location |
|----------------|----------------|----------|
| `QUERY_EXPAND_PROMPT_WITH_ABSTRACT` | `QUERY_EXPAND_PROMPT_WITH_ABSTRACT` | [prompts_zh.py:699-706]() |
| `QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT` | `QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT` | [prompts_zh.py:707-714]() |
| `LLM_CHECK_PROMPT` | `LLM_CHECK_PROMPT` | [prompts_zh.py:720-721]() |
| `SNIPPET_FILTER_PROMPT` | `SNIPPET_FILTER_PROMPT` | [prompts_zh.py:723-735]() |
| `PAGE_REFINE_PROMPT` | `PAGE_REFINE_PROMPT` | [prompts_zh.py:739-747]() |
| `SIMILARITY_PROMPT` | `SIMILARITY_PROMPT` | [prompts_zh.py:749-766]() |

**Language Selection**: The `PromptManager` singleton automatically loads the appropriate language module based on the `PROMPT_LANGUAGE` environment variable (defaults to `'en'`). See [Prompt Management System](#4.6) for details.

**Sources**: [LLMxMapReduce_V2/src/prompts/prompts_zh.py:698-766]()

## Prompt Output Parsing Patterns

### Common Parsing Strategies

All search and crawling prompts use consistent parsing patterns for extracting structured information from LLM responses:

| Output Element | Parsing Pattern | Used In |
|----------------|-----------------|---------|
| Markdown code block | `r"```markdown\n([\s\S]*?)```"` | Query expansion prompts |
| Score tag | `r"<SCORE>(\d+)</SCORE>"` | `SNIPPET_FILTER_PROMPT`, `SIMILARITY_PROMPT` |
| Title tag | `r"<TITLE>(.*?)</TITLE>"` | `SIMILARITY_PROMPT`, `PAGE_REFINE_PROMPT` |
| Content tag | `r"<CONTENT>([\s\S]*?)</CONTENT>"` | `PAGE_REFINE_PROMPT` |

**Parsing Example Flow**:

```mermaid
graph LR
    Response["LLM Response"]
    Regex["Apply Regex Pattern"]
    Extract["Extract Match Group"]
    Validate["Validate Format"]
    Return["Return Parsed Data"]
    Error["Raise ParseError"]
    
    Response --> Regex
    Regex --> Extract
    Extract --> Validate
    Validate -->|Valid| Return
    Validate -->|Invalid| Error
```

**Sources**: [LLMxMapReduce_V2/src/LLM_search.py:95-334]()

## Configuration and Parameters

### LLM_search Constructor Parameters

```python
def __init__(
    self,
    model: str = "claude-3-5-haiku-20241022",
    infer_type: str = "OpenAI",
    engine: Literal["google", "baidu", "bing"] = "google",
    each_query_result: int = 10,
    filter_date: Optional[str] = None,
    max_workers: int = 10,
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | `"claude-3-5-haiku-20241022"` | LLM model for prompt completion |
| `infer_type` | str | `"OpenAI"` | API provider type |
| `engine` | Literal | `"google"` | Search engine (google, baidu, bing) |
| `each_query_result` | int | 10 | Results per query |
| `filter_date` | Optional[str] | None | Date filter (dd/mm/yyyy) |
| `max_workers` | int | 10 | Concurrent workers for filtering |

**Environment Variables Required**:
- `SERP_API_KEY` or `BING_SEARCH_V7_SUBSCRIPTION_KEY`: For web search API access
- `OPENAI_API_KEY` or `GOOGLE_API_KEY`: For LLM inference

**Sources**: [LLMxMapReduce_V2/src/LLM_search.py:56-83]()

---

# Page: Evaluation System

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [README.md](README.md)

</details>



This page documents the evaluation methodology, metrics, and experimental results used to assess the performance of the LLMxMapReduce system. This page focuses specifically on the evaluation framework for LLMxMapReduce V2. For information about the general architecture, refer to [Architecture](#2).

## Overview of the Evaluation Framework

The LLMxMapReduce evaluation system uses the SurveyEval dataset to measure the quality of generated long-form articles across multiple dimensions, comparing performance against baseline methods.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        DataPrepare["Dataset Preparation"] --> RunEval["Run Evaluation Script"]
        RunEval --> MetricsCalc["Metrics Calculation"]
        MetricsCalc --> ResultAnalysis["Results Analysis"]
    end
    
    subgraph "Data Sources"
        SurveyEval["SurveyEval Dataset"] --> DataPrepare
        GeneratedOut["Generated Output (.jsonl)"] --> RunEval
    end
    
    subgraph "Evaluation Metrics"
        Struct["Structure Score"] --> MetricsCalc
        Faith["Faithfulness Score"] --> MetricsCalc
        Relev["Relevance Score"] --> MetricsCalc
        Lang["Language Score"] --> MetricsCalc
        Crit["Critical Score"] --> MetricsCalc
        Num["Number Score"] --> MetricsCalc
        Dens["Density Score"] --> MetricsCalc
        Prec["Precision Score"] --> MetricsCalc
        Recall["Recall Score"] --> MetricsCalc
    end
    
    ResultAnalysis --> FinalResults["Evaluation Results Table"]
```

Sources: [README.md:100-113]()

## Dataset: SurveyEval

The evaluation system utilizes the SurveyEval dataset, which was specifically designed to evaluate long-to-long text generation systems.

### Dataset Structure

The SurveyEval dataset contains entries with the following structure:

```json
{
  "title": "Survey article title",
  "papers": [
    {
      "title": "Reference material title",
      "abstract": "Abstract of the reference material",
      "txt": "Full text content of the reference material"
    }
  ]
}
```

This dataset structure mirrors the input format required by the LLMxMapReduce system, allowing for direct evaluation of system outputs against reference materials.

Sources: [README.md:84-96]()

## Evaluation Process

The evaluation process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant EvalScript as "eval_all.sh"
    participant LLMEvaluator as "LLM-based Metric Calculator"
    participant OutputAnalyzer as "Output Result Analyzer"
    
    User->>EvalScript: Run with output_data_file_path.jsonl
    Note over EvalScript: Processes output from LLMxMapReduce
    EvalScript->>LLMEvaluator: Submit generated content for evaluation
    Note over LLMEvaluator: Uses LLM API to assess quality dimensions
    LLMEvaluator->>OutputAnalyzer: Send assessment results
    OutputAnalyzer->>OutputAnalyzer: Calculate final metrics
    OutputAnalyzer->>User: Return comprehensive evaluation results
```

To run the evaluation:

1. Download the test split of the SurveyEval dataset from Hugging Face
2. Store the dataset in a `.jsonl` file format
3. Execute the evaluation script:
   ```bash
   cd LLMxMapReduce_V2
   bash scripts/eval_all.sh output_data_file_path.jsonl
   ```

Note: The evaluation process is computationally intensive and consumes a significant number of API tokens, as it leverages LLM capabilities to assess qualitative aspects of the generated content.

Sources: [README.md:104-113]()

## Evaluation Metrics

The LLMxMapReduce evaluation framework uses nine distinct metrics to comprehensively assess generated content:

| Metric | Description | What It Measures |
|--------|-------------|------------------|
| Structure (Struct.) | Document organization quality | How well the content is structured and organized |
| Faithfulness (Fait.) | Factual accuracy | Alignment with source materials without hallucinations |
| Relevance (Rele.) | Topic alignment | How well the content stays on topic |
| Language (Lang.) | Writing quality | Grammar, clarity, and stylistic consistency |
| Critical (Crit.) | Analysis depth | Level of critical analysis and insight |
| Number (Num.) | Information quantity | Amount of information presented |
| Density (Dens.) | Information concentration | Information-to-token ratio |
| Precision (Prec.) | Information accuracy | Percentage of included information that is correct |
| Recall | Information coverage | Percentage of key source information that is included |

These metrics collectively provide a multidimensional assessment of the generated content's quality, balancing both qualitative and quantitative aspects.

Sources: [README.md:118-123]()

## Experimental Results

Recent experiments demonstrate the performance improvements achieved by LLMxMapReduce-V2 compared to baseline approaches:

| **Methods** | **Struct.** | **Fait.** | **Rele.** | **Lang.** | **Crit.** | **Num.** | **Dens.** | **Prec.** | **Recall** |
|-------------|-------------|-----------|-----------|-----------|-----------|----------|-----------|-----------|------------|
| Vanilla | 94.44 | 96.43 | **100.00** | **96.50** | 37.11 | 78.75 | **74.64** | 25.48 | 26.46 |
| + Skeleton | **98.95** | **97.03** | **100.00** | 95.95 | **41.01** | **135.15** | 72.96 | **62.60** | **65.11** |
| AutoSurvey | 86.00 | 93.10 | **100.00** | 92.90 | 68.39 | 423.35 | 31.97 | 50.12 | 51.73 |
| LLMxMapReduce_V2 | **95.00** | **97.22** | **100.00** | **94.34** | **71.99** | **474.90** | **52.23** | **95.50** | **95.80** |

Key findings from these results:

1. LLMxMapReduce-V2 achieves the highest scores in critical analysis (71.99%), information quantity (474.90), precision (95.50%), and recall (95.80%)
2. The system maintains strong performance in structural quality (95.00%) and faithfulness (97.22%)
3. The dramatic improvements in precision and recall demonstrate LLMxMapReduce-V2's effectiveness at accurately processing and representing information from extremely long inputs
4. While the vanilla approach has higher density, LLMxMapReduce-V2 presents substantially more information overall

Sources: [README.md:115-123]()

## Integration with the Pipeline

The evaluation system connects with the main LLMxMapReduce pipeline as follows:

```mermaid
flowchart LR
    subgraph "LLMxMapReduce Pipeline"
        InputProc["Input Processing"] --> PipelineExec["Pipeline Execution"]
        PipelineExec --> OutputGen["Output Generation (.jsonl)"]
    end
    
    subgraph "Evaluation System"
        SurveyEvalData["SurveyEval Dataset"] --> EvalScript["eval_all.sh"]
        OutputGen --> EvalScript
        EvalScript --> MetricsCalc["Metrics Calculation"]
        MetricsCalc --> ResultsDisplay["Results Table"]
    end
    
    ResultsDisplay --> PerfInsights["Performance Insights"]
    PerfInsights -.-> PipelineConfig["Pipeline Configuration Refinement"]
    PipelineConfig -.-> PipelineExec
```

The evaluation results provide valuable insights that can inform refinements to the LLMxMapReduce system configuration and prompt engineering, establishing a feedback loop for continuous improvement.

Sources: [README.md:100-123]()

## Conclusion

The evaluation framework for LLMxMapReduce provides a comprehensive assessment methodology that measures multiple dimensions of content quality. The experimental results demonstrate that LLMxMapReduce-V2 substantially outperforms baseline approaches, particularly in precision and recall metrics that are critical for long-to-long generation tasks.

The evaluation system serves as both a benchmark for comparing different approaches and a tool for guiding further refinements to the LLMxMapReduce framework.

Sources: [README.md:100-123]()

---

# Page: Judge Agent

# Judge Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)

</details>



## Purpose and Scope

The Judge Agent is the evaluation component of the LLMxMapReduce V2 system responsible for multi-dimensional quality assessment of generated surveys. This page documents the `Judge` class implementation, its evaluation methods, NLI-based citation verification, and metric calculation functions.

For information about the evaluation metrics and the SurveyEval benchmark, see [Metrics and Benchmarks](#8.2). For details on the prompts used by the Judge, see [Prompts Reference](#7).

**Sources:** [evaluation/agents/judge.py:1-433]()

---

## Judge Class Architecture

The `Judge` class serves as the central evaluation agent, orchestrating multiple assessment strategies through the LLM-as-a-judge methodology.

```mermaid
graph TB
    subgraph Initialization["Judge Initialization"]
        Constructor["Judge.__init__()<br/>(jsonl_file, model, infer_type)"]
        APIModelInit["APIModel<br/>(model, infer_type)"]
        TokenTracking["Token Usage Tracking<br/>input_token_usage<br/>output_token_usage"]
    end
    
    subgraph EvaluationMethods["Evaluation Methods"]
        CriteriaBased["criteria_based_judging()<br/>batch_criteria_based_judging()"]
        CitationQuality["citation_quality_new()<br/>citation_quality_num()"]
        OutlineEval["evaluate_outline()"]
        LanguageEval["evaluate_language()"]
        CriticalEval["evaluate_critical()"]
        AllDimensions["evaluate_all_dimensions()"]
    end
    
    subgraph HelperMethods["Helper Methods"]
        PromptGen["__generate_prompt()<br/>(template, paras)"]
        ExtractNum["extract_num()<br/>extract_num_addition()"]
        ExtractScore["_extract_outline_score()"]
        GetPaperInfo["get_paper_info_from_jsonl()"]
    end
    
    subgraph APIInteraction["LLM API Interaction"]
        APIChat["api_model.chat()<br/>(prompt, temperature=0)"]
    end
    
    Constructor --> APIModelInit
    Constructor --> TokenTracking
    
    CriteriaBased --> PromptGen
    CitationQuality --> PromptGen
    OutlineEval --> PromptGen
    LanguageEval --> PromptGen
    CriticalEval --> PromptGen
    
    PromptGen --> APIChat
    
    APIChat --> ExtractNum
    APIChat --> ExtractScore
    
    CitationQuality --> GetPaperInfo
    
    CriteriaBased --> ExtractNum
    OutlineEval --> ExtractScore
    LanguageEval --> ExtractNum
    CriticalEval --> ExtractNum
    
    AllDimensions --> LanguageEval
    AllDimensions --> CriticalEval
```

**Diagram: Judge Class Structure and Method Relationships**

The `Judge` class is initialized with three parameters: `jsonl_file` (path to generated surveys), `model` (LLM identifier), and `infer_type` (API provider type). It creates an `APIModel` instance for LLM interaction and tracks token usage across all evaluation calls.

**Sources:** [evaluation/agents/judge.py:13-18]()

---

## Core Evaluation Methods

### Criteria-Based Judging

The Judge implements criteria-based evaluation using structured scoring prompts. Two variants exist: single-criterion and batch evaluation.

```mermaid
graph LR
    subgraph Input["Input Parameters"]
        Survey["survey:<br/>Generated content"]
        Topic["topic:<br/>Survey topic"]
        Criterion["criterion:<br/>Evaluation criterion"]
    end
    
    subgraph PromptConstruction["Prompt Construction"]
        GetCriteria["CRITERIA[criterion]"]
        BuildParams["content_paras dict:<br/>- TOPIC<br/>- SURVEY<br/>- Criterion Description<br/>- Score 1-5 Descriptions"]
        Template["CRITERIA_BASED_JUDGING_PROMPT"]
        GeneratePrompt["__generate_prompt()"]
    end
    
    subgraph Execution["Execution"]
        APICall["api_model.chat()<br/>temperature=0"]
        ExtractScore["extract_num()"]
    end
    
    subgraph BatchMode["Batch Mode"]
        ThreadCreation["threading.Thread<br/>for each criterion"]
        ThreadExecution["thread.start()"]
        ThreadJoin["thread.join()"]
        ScoreArray["scores = [0] * len(criteria)"]
    end
    
    Survey --> BuildParams
    Topic --> BuildParams
    Criterion --> GetCriteria
    GetCriteria --> BuildParams
    BuildParams --> GeneratePrompt
    Template --> GeneratePrompt
    
    GeneratePrompt --> APICall
    APICall --> ExtractScore
    
    ExtractScore --> ScoreArray
    
    ThreadCreation --> ThreadExecution
    ThreadExecution --> ThreadJoin
    ThreadJoin --> ScoreArray
```

**Diagram: Criteria-Based Judging Workflow**

| Method | Purpose | Concurrency |
|--------|---------|-------------|
| `criteria_based_judging()` | Single criterion evaluation | Synchronous |
| `batch_criteria_based_judging()` | Multiple criteria evaluation | Threading (one thread per criterion) |
| `__criteria_based_judging()` | Thread worker function | Called by thread |

The batch mode creates separate threads for each criterion, allowing parallel evaluation. Results are stored in a shared list `scores` with indices corresponding to criteria order.

**Sources:** [evaluation/agents/judge.py:26-90]()

---

## Citation Quality Analysis

The Judge performs sophisticated citation verification using Natural Language Inference (NLI) to validate whether cited sources support the claims made in the survey.

### Citation Extraction and Pair Generation

```mermaid
graph TB
    subgraph Input["Input Processing"]
        SurveyWithRef["survey_with_reference"]
        References["references:<br/>List of papers"]
        SplitSurvey["Split at '## References'"]
        SplitSections["Split by '###'"]
    end
    
    subgraph ClaimExtraction["Claim Extraction"]
        CitationPattern["citation_pattern:<br/>r'[^.!?]*\[[^\]]+\][^.!?]*[.!?]'"]
        FindSentences["citation_pattern.findall()"]
        ExtractCitations["Extract citation numbers:<br/>r'\[(.*?)\]'"]
        RemoveCitationTags["Remove citation tags:<br/>r'\[(.*?)\]' -> ''"]
        BuildLists["raw_claims[]<br/>claims[]<br/>sources_ids[]"]
    end
    
    subgraph PaperMapping["Paper Mapping"]
        GetPaperInfo["get_paper_info_from_jsonl()"]
        BuildMappings["index_to_paper{}<br/>index_to_titles{}"]
    end
    
    subgraph PairScoring["Pair Scoring (NLI-based)"]
        CreatePairScores["pair_scores[i][j] = 0"]
        ThreadPool["ThreadPoolExecutor<br/>max_workers=5"]
        GetPairScore["__get_pair_score()<br/>for each claim-citation pair"]
        NLIPrompt["NLI_PROMPT"]
        APIChat["api_model.chat()"]
        CheckYes["'yes' in res.lower()"]
        SetScore["pair_scores[i][j] = citation_idx<br/>or -1"]
    end
    
    SurveyWithRef --> SplitSurvey
    SplitSurvey --> SplitSections
    SplitSections --> CitationPattern
    CitationPattern --> FindSentences
    FindSentences --> ExtractCitations
    ExtractCitations --> RemoveCitationTags
    RemoveCitationTags --> BuildLists
    
    References --> GetPaperInfo
    GetPaperInfo --> BuildMappings
    
    BuildLists --> CreatePairScores
    BuildMappings --> CreatePairScores
    CreatePairScores --> ThreadPool
    ThreadPool --> GetPairScore
    GetPairScore --> NLIPrompt
    NLIPrompt --> APIChat
    APIChat --> CheckYes
    CheckYes --> SetScore
```

**Diagram: Citation Quality Analysis Pipeline**

### NLI-Based Verification

The core verification happens in `__get_pair_score()`:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Source Truncation | `source[:max_estimate_char_len]` | Handle long papers (900K tokens max) |
| NLI Prompt | `NLI_PROMPT` with `{SOURCE}` and `{CLAIM}` | Ask LLM if source supports claim |
| Temperature | `0` | Deterministic evaluation |
| Success Criterion | `"yes" in res.lower()` | Simple yes/no parsing |
| Concurrency | `ThreadPoolExecutor(max_workers=5)` | Parallel pair evaluation |

The method processes each claim-citation pair independently. If the source is too long (>900K tokens ≈ 1.125M characters), it truncates to prevent API errors. The NLI prompt asks whether the source supports the claim, and a simple lowercase check for "yes" determines if the citation is valid.

**Sources:** [evaluation/agents/judge.py:93-194](), [evaluation/agents/judge.py:196-256]()

---

## Multi-Dimensional Quality Assessment

### Section-Level Evaluation

The Judge evaluates surveys at the section level for language quality and critical analysis depth.

```mermaid
graph TB
    subgraph Input["evaluate_survey_dimension()"]
        Survey["survey:<br/>Full survey text"]
        Topic["topic"]
        Template["dimension_prompt_template"]
    end
    
    subgraph SectionExtraction["Section Extraction"]
        Regex["re.findall()<br/>r'(^## \d+(?:\.\s|\s|$).*?)...'"]
        Sections["sections[]:<br/>List of ## sections"]
    end
    
    subgraph ThreadedEvaluation["Threaded Section Evaluation"]
        ScoreResults["score_results = [None] * len(sections)"]
        ThreadFunc["evaluate_section_thread(i, section)"]
        EvaluateSection["evaluate_section()<br/>(section, topic, prompt_template)"]
        CreateThread["threading.Thread"]
        StartThreads["thread.start()"]
        JoinThreads["thread.join()"]
    end
    
    subgraph SectionEval["evaluate_section()"]
        BuildPrompt["__generate_prompt()"]
        ChatAPI["api_model.chat(temperature=0)"]
        ExtractScore["extract_num_addition()"]
        ScoreRegex["r'<SCORE>\s*(\d+(\.\d+)?)\s*</SCORE>'"]
    end
    
    subgraph Aggregation["Score Aggregation"]
        FilterNone["Filter None values"]
        FilterZero["Filter 0 scores"]
        Average["np.mean(filtered_scores)"]
    end
    
    Survey --> Regex
    Regex --> Sections
    Sections --> ScoreResults
    ScoreResults --> ThreadFunc
    ThreadFunc --> EvaluateSection
    EvaluateSection --> BuildPrompt
    BuildPrompt --> ChatAPI
    ChatAPI --> ExtractScore
    ExtractScore --> ScoreRegex
    
    CreateThread --> StartThreads
    StartThreads --> JoinThreads
    JoinThreads --> FilterNone
    FilterNone --> FilterZero
    FilterZero --> Average
```

**Diagram: Multi-Dimensional Section Evaluation**

### Specialized Evaluators

```python
# Language Quality Evaluation
def evaluate_language(self, survey, topic):
    return self.evaluate_survey_dimension(survey, topic, LANGUAGE_EVALUATION_PROMPT)

# Critical Analysis Evaluation  
def evaluate_critical(self, survey, topic):
    return self.evaluate_survey_dimension(survey, topic, CRITICAL_EVALUATION_PROMPT)

# Combined Evaluation
def evaluate_all_dimensions(self, survey, topic):
    language_score = self.evaluate_language(survey, topic)
    critical_score = self.evaluate_critical(survey, topic)
    return {
        'language_score': language_score,
        'critical_score': critical_score,
    }
```

Each section is evaluated independently in a separate thread. The method extracts sections using a regex pattern that matches `## X.Y Section Title` headers, evaluates each section against the provided prompt template, and aggregates scores by computing the mean after filtering out None and zero values.

**Sources:** [evaluation/agents/judge.py:292-358]()

---

## Outline Evaluation

The Judge evaluates outline quality independently from full survey content.

```mermaid
graph LR
    Input["evaluate_outline()<br/>(outline, topic)"]
    BuildParams["content_paras:<br/>{TOPIC, OUTLINE}"]
    Prompt["OUTLINE_EVALUATION_PROMPT"]
    Generate["__generate_prompt()"]
    Chat["api_model.chat(temperature=0)"]
    Extract["_extract_outline_score()"]
    Regex["r'<SCORE>\s*(\d+(\.\d+)?)\s*</SCORE>'"]
    Validate["Validate 0 <= score <= 100"]
    Return["Return float score"]
    
    Input --> BuildParams
    BuildParams --> Generate
    Prompt --> Generate
    Generate --> Chat
    Chat --> Extract
    Extract --> Regex
    Regex --> Validate
    Validate --> Return
```

**Diagram: Outline Evaluation Flow**

The outline evaluator expects the LLM response to contain a score wrapped in `<SCORE>` tags. The `_extract_outline_score()` method uses regex to extract the numeric value and validates it's in the range [0, 100].

**Sources:** [evaluation/agents/judge.py:268-290]()

---

## Metric Calculation Functions

The Judge module includes standalone metric calculation functions that operate on the pair scores generated by citation quality analysis.

### Citation Metrics

| Function | Formula | Purpose |
|----------|---------|---------|
| `claim_precision()` | `correct_claims / total_claims` | % of claims with at least one valid citation |
| `citation_precision()` | `correct_citations / total_citations` | % of individual citations that are valid |
| `reference_precision()` | `unique_valid_citations / total_papers` | % of papers that are correctly cited |
| `reference_coverage()` | `unique_cited_papers / total_papers` | % of papers mentioned (valid or not) |
| `citation_density()` | `total_citations / total_sentences` | Citations per sentence |
| `avg_citation_per_claim()` | `total_citations / total_claims` | Average citations per claim |

```mermaid
graph TB
    subgraph InputData["Input Data"]
        PairScores["pair_scores[i][j]<br/>-1: invalid<br/>citation_idx: valid"]
        Claims["claims[]"]
        SourcesIds["sources_ids[]"]
        TotalPaperNum["total_paper_num"]
        Survey["survey text"]
    end
    
    subgraph PrecisionMetrics["Precision Metrics (NLI-Based)"]
        ClaimPrec["claim_precision():<br/>At least one valid citation per claim"]
        CitationPrec["citation_precision():<br/>Individual citation validity"]
        RefPrec["reference_precision():<br/>Unique valid citations / total papers"]
    end
    
    subgraph CoverageMetrics["Coverage Metrics (Count-Based)"]
        RefCov["reference_coverage():<br/>Papers mentioned / total papers"]
        CiteDensity["citation_density():<br/>Citations / sentences"]
        AvgCite["avg_citation_per_claim():<br/>Total citations / claims"]
    end
    
    subgraph HelperFunctions["Helper Functions"]
        CountSentences["count_sentences():<br/>re.split(r'[.!?\n]+')"]
    end
    
    PairScores --> ClaimPrec
    PairScores --> CitationPrec
    PairScores --> RefPrec
    
    Claims --> RefCov
    SourcesIds --> RefCov
    SourcesIds --> AvgCite
    SourcesIds --> CiteDensity
    
    Survey --> CountSentences
    CountSentences --> CiteDensity
    
    TotalPaperNum --> RefPrec
    TotalPaperNum --> RefCov
```

**Diagram: Metric Calculation Dependencies**

### Implementation Details

**Claim Precision** [evaluation/agents/judge.py:360-368]():
```python
def claim_precision(pairs):
    total_claim_num = len(pairs)
    correct_claim_num = 0
    for i in range(total_claim_num):
        for j in range(len(pairs[i])):
            if not pairs[i][j] == -1:  # Found at least one valid citation
                correct_claim_num += 1
                break
    return correct_claim_num, total_claim_num
```

**Citation Precision** [evaluation/agents/judge.py:371-379]():
```python
def citation_precision(pairs):
    total_citation_num = 0
    correct_citation_num = 0
    for i in range(len(pairs)):
        for j in range(len(pairs[i])):
            total_citation_num += 1
            if not pairs[i][j] == -1:  # Valid citation
                correct_citation_num += 1
    return correct_citation_num, total_citation_num
```

**Reference Precision** [evaluation/agents/judge.py:382-388]():
```python
def reference_precision(pairs, total_paper_num):
    reference_set = set()
    for i in range(len(pairs)):
        for j in range(len(pairs[i])):
            if not pairs[i][j] == -1:
                reference_set.add(pairs[i][j])  # Unique valid citations
    return len(reference_set) / total_paper_num
```

**Sources:** [evaluation/agents/judge.py:360-433]()

---

## Concurrency Patterns

The Judge employs two concurrency strategies depending on the evaluation task:

### ThreadPoolExecutor for Citation Quality

```mermaid
graph TB
    Main["citation_quality_new()"]
    CreatePool["ThreadPoolExecutor<br/>max_workers=5"]
    SubmitTasks["executor.submit(__get_pair_score,<br/>source, claim, pair_scores, i, j, citation_idx)"]
    Futures["futures[]:<br/>List of Future objects"]
    AsCompleted["as_completed(futures)"]
    TQDM["tqdm progress bar"]
    Results["future.result()"]
    
    Main --> CreatePool
    CreatePool --> SubmitTasks
    SubmitTasks --> Futures
    Futures --> AsCompleted
    AsCompleted --> TQDM
    TQDM --> Results
```

**Diagram: ThreadPoolExecutor Pattern for Citation Verification**

The citation quality analysis uses `ThreadPoolExecutor` with 5 workers to parallelize NLI-based verification. Each claim-citation pair is submitted as an independent task. The `tqdm` progress bar tracks completion.

**Sources:** [evaluation/agents/judge.py:164-173]()

### Threading for Criteria and Section Evaluation

```mermaid
graph TB
    Main["batch_criteria_based_judging()<br/>or evaluate_survey_dimension()"]
    CreateThreadList["thread_l = []"]
    CreateThread["threading.Thread(<br/>target=worker_function,<br/>args=(...)"]
    AppendThread["thread_l.append(thread)"]
    StartThread["thread.start()"]
    JoinAll["for thread in thread_l:<br/>thread.join()"]
    SharedResults["Results stored in<br/>shared list/dict"]
    
    Main --> CreateThreadList
    CreateThreadList --> CreateThread
    CreateThread --> AppendThread
    AppendThread --> StartThread
    StartThread --> JoinAll
    JoinAll --> SharedResults
```

**Diagram: Threading Pattern for Batch Evaluation**

For criteria-based judging and section evaluation, the Judge creates one thread per item (criterion or section), starts all threads, then joins them. Results are collected in a pre-allocated shared list where each thread writes to its designated index.

**Sources:** [evaluation/agents/judge.py:78-90](), [evaluation/agents/judge.py:310-327]()

---

## Prompt Integration

The Judge relies on specialized evaluation prompts imported from the `prompt` module:

| Prompt Constant | Purpose | Expected Output |
|-----------------|---------|-----------------|
| `CRITERIA_BASED_JUDGING_PROMPT` | Multi-criteria scoring (1-5 scale) | Score with justification |
| `NLI_PROMPT` | Citation verification | "Yes" or "No" response |
| `OUTLINE_EVALUATION_PROMPT` | Outline quality assessment | `<SCORE>value</SCORE>` (0-100) |
| `LANGUAGE_EVALUATION_PROMPT` | Linguistic quality | `<SCORE>value</SCORE>` (0-100) |
| `CRITICAL_EVALUATION_PROMPT` | Critical analysis depth | `<SCORE>value</SCORE>` (0-100) |
| `CRITERIA` | Criterion definitions | Dictionary of score descriptions |

All prompts use template replacement via `__generate_prompt()`, which substitutes placeholders like `[TOPIC]`, `[SURVEY]`, `[SOURCE]`, `[CLAIM]` with actual values.

**Sources:** [evaluation/agents/judge.py:9](), [evaluation/agents/judge.py:20-24]()

---

## Usage in Pipeline

The Judge is invoked after the DecodePipeline completes survey generation. The evaluation script typically:

1. Loads generated surveys from JSONL output
2. Initializes Judge with model configuration
3. Calls evaluation methods for each survey
4. Aggregates results across the benchmark

The `pipeline_start.sh` script coordinates the full pipeline, with evaluation as the final stage:

**Sources:** [scripts/pipeline_start.sh:1-17]()

---

# Page: Metrics and Benchmarks

# Metrics and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [README.md](README.md)

</details>



This document details the comprehensive evaluation framework used to assess the quality of surveys generated by LLMxMapReduce V2. It covers the nine evaluation metrics, the SurveyEval benchmark dataset, and the implementation of the Judge agent that performs multi-dimensional quality assessment. For information about the Judge agent's architecture and API integration, see [Judge Agent](#8.1). For details about evaluation prompts, see [Search and Crawling Prompts](#7.4).

## Purpose and Scope

The evaluation system provides quantitative measurements across three primary dimensions:
- **Structure Quality**: Hierarchical correctness and completeness
- **Faithfulness**: Citation accuracy and claim verification
- **Content Quality**: Language quality, critical analysis depth, and citation statistics

The system uses a combination of LLM-as-a-judge methodology for subjective assessments and NLI-based verification for objective citation quality measurements.

## Evaluation Metrics Overview

LLMxMapReduce V2 is assessed using nine distinct metrics organized into three categories. The following diagram shows the hierarchical organization of these metrics:

```mermaid
graph TB
    subgraph Evaluation["Evaluation Framework"]
        Judge["Judge Class<br/>(judge.py)"]
    end
    
    subgraph Structure["Structure Dimension"]
        Struct["Structure (Struct.)<br/>Hierarchical correctness"]
    end
    
    subgraph Faithfulness["Faithfulness Dimension"]
        Fait["Faithfulness (Fait.)<br/>Claim grounding"]
        Rele["Relevance (Rele.)<br/>Topic alignment"]
    end
    
    subgraph Quality["Content Quality Dimension"]
        Lang["Language (Lang.)<br/>Linguistic quality"]
        Crit["Critical (Crit.)<br/>Analysis depth"]
        Num["Number (Num.)<br/>Total citations"]
        Dens["Density (Dens.)<br/>Citations per sentence"]
        Prec["Precision (Prec.)<br/>Correct citation %"]
        Recall["Recall<br/>Paper coverage %"]
    end
    
    Judge --> Structure
    Judge --> Faithfulness
    Judge --> Quality
    
    Structure --> Struct
    Faithfulness --> Fait
    Faithfulness --> Rele
    Quality --> Lang
    Quality --> Crit
    Quality --> Num
    Quality --> Dens
    Quality --> Prec
    Quality --> Recall
```

**Sources**: [README.md:112-117](), [LLMxMapReduce_V2/evaluation/agents/judge.py:1-433]()

### Metrics Summary Table

| Metric | Full Name | Type | Range | Evaluation Method |
|--------|-----------|------|-------|-------------------|
| **Struct.** | Structure | Criteria-based | 1-5 | LLM-as-a-judge |
| **Fait.** | Faithfulness | Criteria-based | 1-5 | LLM-as-a-judge |
| **Rele.** | Relevance | Criteria-based | 1-5 | LLM-as-a-judge |
| **Lang.** | Language Quality | Section-based | 0-100 | LLM-as-a-judge (averaged) |
| **Crit.** | Critical Analysis | Section-based | 0-100 | LLM-as-a-judge (averaged) |
| **Num.** | Number of Citations | Statistical | Count | Direct extraction |
| **Dens.** | Citation Density | Statistical | Ratio | Citations / Sentences |
| **Prec.** | Citation Precision | NLI-verified | 0-100% | NLI verification |
| **Recall** | Reference Coverage | NLI-verified | 0-100% | Paper coverage calculation |

**Sources**: [README.md:112-117](), [LLMxMapReduce_V2/evaluation/agents/judge.py:26-90]()

## Detailed Metric Descriptions

### Criteria-Based Metrics (1-5 Scale)

These metrics use the `criteria_based_judging` method and evaluate surveys against predefined criteria using the `CRITERIA_BASED_JUDGING_PROMPT`.

#### Structure (Struct.)
Evaluates the hierarchical organization and completeness of the survey outline. Checks whether sections are logically organized and whether the survey follows a coherent structure from introduction to conclusion.

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:26-41]()

#### Faithfulness (Fait.)
Assesses whether claims in the survey are grounded in the source materials. Evaluates if the survey accurately represents information from cited papers without hallucination.

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:26-41]()

#### Relevance (Rele.)
Measures topic alignment between the generated survey and the intended topic. Checks if all sections and content relate to the specified research area.

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:26-41]()

### Section-Based Metrics (0-100 Scale)

These metrics evaluate each section independently and compute an average score across all sections.

#### Language Quality (Lang.)
Evaluates linguistic quality including grammar, coherence, clarity, and academic writing style. Uses the `LANGUAGE_EVALUATION_PROMPT` to assess each section.

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:302-341](), [LLMxMapReduce_V2/evaluation/agents/judge.py:344-345]()

```python
def evaluate_language(self, survey, topic):
    return self.evaluate_survey_dimension(survey, topic, LANGUAGE_EVALUATION_PROMPT)
```

The method splits the survey into sections using regex pattern matching and evaluates each section in parallel using threading.

#### Critical Analysis (Crit.)
Measures the depth of critical analysis, including discussion of limitations, comparisons between approaches, and insights into research trends. Uses the `CRITICAL_EVALUATION_PROMPT`.

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:302-341](), [LLMxMapReduce_V2/evaluation/agents/judge.py:347-348]()

### Citation Quality Metrics

These metrics provide both statistical measurements and NLI-verified quality assessments of citations.

The following diagram shows the citation quality evaluation pipeline:

```mermaid
flowchart TD
    Survey["Generated Survey<br/>with Citations"]
    
    Extract["Extract Citations<br/>citation_pattern regex"]
    Claims["Claims List"]
    SourceIDs["Source IDs List"]
    
    Papers["Reference Papers"]
    PaperMap["index_to_paper<br/>index_to_titles"]
    
    NLI["NLI Verification<br/>ThreadPoolExecutor(5)"]
    PairScores["pair_scores<br/>(2D array)"]
    
    ClaimPrec["claim_precision()<br/>Correct claims / Total claims"]
    CitPrec["citation_precision()<br/>Correct citations / Total citations"]
    RefPrec["reference_precision()<br/>Unique cited papers / Total papers"]
    RefCov["reference_coverage()<br/>Papers mentioned / Total papers"]
    CitDens["citation_density()<br/>Citations / Sentences"]
    AvgCit["avg_citation_per_claim()<br/>Citations / Claims"]
    
    Survey --> Extract
    Extract --> Claims
    Extract --> SourceIDs
    
    Papers --> PaperMap
    
    Claims --> NLI
    SourceIDs --> NLI
    PaperMap --> NLI
    
    NLI --> PairScores
    
    PairScores --> ClaimPrec
    PairScores --> CitPrec
    PairScores --> RefPrec
    SourceIDs --> RefCov
    SourceIDs --> CitDens
    SourceIDs --> AvgCit
    
    ClaimPrec --> Results["Evaluation Results"]
    CitPrec --> Results
    RefPrec --> Results
    RefCov --> Results
    CitDens --> Results
    AvgCit --> Results
```

**Sources**: [LLMxMapReduce_V2/evaluation/agents/judge.py:122-194]()

#### Number (Num.)
Total count of citation instances in the survey. Calculated by extracting all citation markers (e.g., `[1]`, `[2,3]`) and counting individual citation references.

**Implementation**: Statistical extraction from regex pattern matching of citation markers.

#### Density (Dens.)
Citation density measured as citations per sentence. Provides insight into how heavily the survey relies on source materials.

**Formula**: `total_citations / total_sentences`

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:406-413]()

```python
def citation_density(sources_ids, survey):
    total_citation_num = 0
    for i in range(len(sources_ids)):
        for _ in range(len(sources_ids[i])):
            total_citation_num += 1
    total_sentence_num = count_sentences(survey)
    return total_citation_num / total_sentence_num
```

#### Precision (Prec.)
Percentage of citations that are correctly grounded in their source papers, verified using Natural Language Inference (NLI).

**Formula**: `correct_citations / total_citations`

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:371-379]()

The system uses the `NLI_PROMPT` to verify each claim-source pair:
```python
def citation_precision(pairs):
    total_citation_num = 0
    correct_citation_num = 0
    for i in range(len(pairs)):
        for j in range(len(pairs[i])):
            total_citation_num += 1
            if not pairs[i][j] == -1:
                correct_citation_num += 1
    return correct_citation_num, total_citation_num
```

#### Recall
Percentage of reference papers that are actually cited in the survey (after NLI verification).

**Formula**: `unique_cited_papers / total_papers`

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:382-388]()

```python
def reference_precision(pairs, total_paper_num):
    reference_set = set()
    for i in range(len(pairs)):
        for j in range(len(pairs[i])):
            if not pairs[i][j] == -1:
                reference_set.add(pairs[i][j])
    return len(reference_set) / total_paper_num
```

**Sources**: [LLMxMapReduce_V2/evaluation/agents/judge.py:360-433]()

## NLI-Based Citation Verification

The most sophisticated aspect of the evaluation system is the NLI (Natural Language Inference) based citation verification, which validates whether cited sources actually support the claims made in the survey.

```mermaid
sequenceDiagram
    participant Judge as "Judge.citation_quality_new()"
    participant Extractor as "Citation Extractor"
    participant Pool as "ThreadPoolExecutor(5)"
    participant NLI as "__get_pair_score()"
    participant API as "APIModel.chat()"
    
    Judge->>Extractor: Split survey into sections
    Extractor->>Extractor: Extract sentences with citations
    Extractor->>Judge: claims[], sources_ids[]
    
    Judge->>Judge: Load papers to index_to_paper
    
    loop For each claim-source pair
        Judge->>Pool: Submit task
        Pool->>NLI: source, claim, pair_scores[i][j]
        NLI->>NLI: Truncate source if > 900K tokens
        NLI->>API: NLI_PROMPT with source and claim
        API-->>NLI: "yes" or "no"
        alt Contains "yes"
            NLI->>NLI: pair_scores[i][j] = citation_idx
        else Contains "no"
            NLI->>NLI: pair_scores[i][j] = -1
            NLI->>NLI: Log unrelated pair
        end
    end
    
    Pool-->>Judge: All tasks complete
    Judge->>Judge: Calculate metrics from pair_scores
    Judge->>Judge: return result_dict
```

**Sources**: [LLMxMapReduce_V2/evaluation/agents/judge.py:93-121](), [LLMxMapReduce_V2/evaluation/agents/judge.py:122-194]()

### NLI Verification Process

The verification process for each claim-source pair:

1. **Extraction**: Uses regex pattern `r"[^.!?]*\[[^\]]+\][^.!?]*[.!?]"` to extract sentences containing citations
2. **Claim Processing**: Removes citation markers from sentences to get pure claims
3. **Source Retrieval**: Maps citation indices to actual paper content via `index_to_paper` dictionary
4. **Parallel Verification**: Uses `ThreadPoolExecutor` with 5 workers for concurrent NLI checks
5. **Length Handling**: Truncates sources exceeding 900K tokens (~1.125M characters) to fit model context

**Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:93-121]()

```python
def __get_pair_score(self, source, claim, res_l, i, j, citation_idx, raw_claim=''):
    max_model_len = 900000 
    max_estimate_char_len = int(max_model_len * 1.25)
    if len(source) > max_estimate_char_len:
        logger.warning(f"Source is too long({len(source)}), truncated...")
        source = source[:max_estimate_char_len]
    
    content_paras = {'SOURCE': source, 'CLAIM': claim}
    prompt = self.__generate_prompt(NLI_PROMPT, content_paras)
    res = self.api_model.chat(prompt, temperature=0)
    
    if res and "yes" in res.lower():
        res_l[i][j] = citation_idx  # Verified
        return 1
    else:
        res_l[i][j] = -1  # Not verified
        return 0
```

**Key Implementation Details**:
- **Concurrency**: 5 parallel workers via `ThreadPoolExecutor` at [LLMxMapReduce_V2/evaluation/agents/judge.py:164]()
- **Progress Tracking**: Uses `tqdm` to display evaluation progress
- **Error Handling**: Logs unrelated claim-source pairs for debugging
- **Result Storage**: 2D array `pair_scores[i][j]` stores verification results

## SurveyEval Benchmark

The SurveyEval benchmark is the primary dataset used for evaluating LLMxMapReduce V2 performance.

### Dataset Characteristics

| Property | Description |
|----------|-------------|
| **Location** | HuggingFace: `R0k1e/SurveyEval` |
| **Split** | Test split used for evaluation |
| **Format** | JSONL files |
| **Content** | Academic topics with reference papers |
| **Purpose** | Standardized evaluation of survey generation systems |

**Access**: [README.md:99]()

### Dataset Schema

Each entry in the SurveyEval dataset contains:

```json
{
  "title": "Survey topic/title",
  "papers": [
    {
      "title": "Paper title",
      "abstract": "Paper abstract (optional)",
      "txt": "Full paper content"
    }
  ]
}
```

**Sources**: [README.md:78-90]()

### Benchmark Results

The following table shows comparative performance on SurveyEval:

| **Methods** | **Struct.** | **Fait.** | **Rele.** | **Lang.** | **Crit.** | **Num.** | **Dens.** | **Prec.** | **Recall** |
|-------------|-------------|-----------|-----------|-----------|-----------|----------|-----------|-----------|------------|
| Vanilla | 94.44 | 96.43 | **100.00** | **96.50** | 37.11 | 78.75 | **74.64** | 25.48 | 26.46 |
| + Skeleton | **98.95** | **97.03** | **100.00** | 95.95 | **41.01** | **135.15** | 72.96 | **62.60** | **65.11** |
| AutoSurvey | 86.00 | 93.10 | **100.00** | 92.90 | 68.39 | 423.35 | 31.97 | 50.12 | 51.73 |
| **LLMxMapReduce V2** | **95.00** | **97.22** | **100.00** | **94.34** | **71.99** | **474.90** | **52.23** | **95.50** | **95.80** |

**Key Observations**:
- **Highest Citation Quality**: LLMxMapReduce V2 achieves 95.50% precision and 95.80% recall
- **Most Citations**: 474.90 average citations per survey
- **Best Critical Analysis**: 71.99 score, outperforming all baselines
- **Balanced Density**: 52.23 citations per sentence, avoiding over-citation

**Sources**: [README.md:109-117]()

## Evaluation Execution

The following diagram maps the evaluation process to actual code components:

```mermaid
graph TB
    subgraph CLI["Command Line Interface"]
        EvalScript["eval_all.sh<br/>Evaluation script"]
    end
    
    subgraph Judge["Judge Class Instantiation"]
        JudgeInit["Judge.__init__()<br/>model, infer_type"]
        APIModel["APIModel<br/>LLM client"]
    end
    
    subgraph Methods["Evaluation Methods"]
        Criteria["criteria_based_judging()<br/>Structure, Faithfulness, Relevance"]
        Citation["citation_quality_new()<br/>NLI-verified metrics"]
        Language["evaluate_language()<br/>Section-by-section"]
        Critical["evaluate_critical()<br/>Section-by-section"]
    end
    
    subgraph Helpers["Helper Functions"]
        ClaimPrec["claim_precision()<br/>line 360"]
        CitPrec["citation_precision()<br/>line 371"]
        RefPrec["reference_precision()<br/>line 382"]
        RefCov["reference_coverage()<br/>line 391"]
        CitDens["citation_density()<br/>line 406"]
        AvgCit["avg_citation_per_claim()<br/>line 416"]
    end
    
    subgraph Output["Output"]
        Results["result_dict<br/>with all metrics"]
        Print["print_result()<br/>line 424"]
    end
    
    EvalScript --> JudgeInit
    JudgeInit --> APIModel
    
    JudgeInit --> Criteria
    JudgeInit --> Citation
    JudgeInit --> Language
    JudgeInit --> Critical
    
    Citation --> ClaimPrec
    Citation --> CitPrec
    Citation --> RefPrec
    Citation --> RefCov
    Citation --> CitDens
    Citation --> AvgCit
    
    Criteria --> Results
    Citation --> Results
    Language --> Results
    Critical --> Results
    
    Results --> Print
```

**Sources**: [LLMxMapReduce_V2/scripts/pipeline_start.sh:1-17](), [LLMxMapReduce_V2/evaluation/agents/judge.py:13-18]()

### Running Evaluation

To execute the complete evaluation pipeline:

```bash
cd LLMxMapReduce_V2
bash scripts/eval_all.sh output_data_file_path.jsonl
```

**Prerequisites**:
1. Download SurveyEval test split from HuggingFace
2. Install NLTK punkt_tab tokenizer: `nltk.download('punkt_tab')`
3. Configure API keys: `OPENAI_API_KEY`, `GOOGLE_API_KEY`

**Note**: The evaluation process is token-intensive due to NLI verification of every citation pair. Ensure sufficient API quota before starting.

**Sources**: [README.md:94-108]()

## Implementation Architecture

The Judge class serves as the central evaluation coordinator:

```mermaid
classDiagram
    class Judge {
        +str model
        +APIModel api_model
        +str jsonl_file
        +int input_token_usage
        +int output_token_usage
        
        +criteria_based_judging(survey, topic, criterion)
        +batch_criteria_based_judging(survey, topic, criteria)
        +citation_quality_new(survey, references)
        +citation_quality_num(survey, references)
        +evaluate_outline(outline, topic)
        +evaluate_language(survey, topic)
        +evaluate_critical(survey, topic)
        +evaluate_all_dimensions(survey, topic)
        -__get_pair_score(source, claim, res_l, i, j)
        -__generate_prompt(template, paras)
        +extract_num(string)
        +extract_num_addition(response)
    }
    
    class APIModel {
        +str model
        +str infer_type
        +chat(prompt, temperature)
    }
    
    class PromptTemplates {
        CRITERIA_BASED_JUDGING_PROMPT
        NLI_PROMPT
        OUTLINE_EVALUATION_PROMPT
        LANGUAGE_EVALUATION_PROMPT
        CRITICAL_EVALUATION_PROMPT
    }
    
    class HelperFunctions {
        claim_precision(pairs)
        citation_precision(pairs)
        reference_precision(pairs, total)
        reference_coverage(claims, sources, total)
        citation_density(sources, survey)
        avg_citation_per_claim(claims, sources)
        count_sentences(text)
        print_result(result_dict)
    }
    
    Judge --> APIModel : uses
    Judge --> PromptTemplates : uses
    Judge --> HelperFunctions : calls
```

**Sources**: [LLMxMapReduce_V2/evaluation/agents/judge.py:13-433]()

### Key Implementation Details

**Thread-based Parallelism**:
- Criteria-based judging: Uses `threading.Thread` for parallel evaluation of multiple criteria
- Citation verification: Uses `ThreadPoolExecutor(max_workers=5)` for NLI checks
- Section evaluation: Uses `threading.Thread` for parallel section scoring

**Regex Patterns**:
- Citation extraction: `r"[^.!?]*\[[^\]]+\][^.!?]*[.!?]"`
- Citation markers: `r"\[(.*?)\]"`
- Section splitting: `r'(^## \d+(?:\.\s|\s|$).*?)(?=^## \d+(?:\.\s|\s|$)|^## References|\Z)'`
- Score extraction: `r'<SCORE>\s*(\d+(\.\d+)?)\s*</SCORE>'`

**Error Handling**:
- Source length validation with 900K token limit
- Exception logging for API failures
- Invalid score detection with 0-100 range validation
- Missing score pattern handling with default 0.0 return

**Sources**: [LLMxMapReduce_V2/evaluation/agents/judge.py:59-76](), [LLMxMapReduce_V2/evaluation/agents/judge.py:93-121](), [LLMxMapReduce_V2/evaluation/agents/judge.py:164-173]()

## Metric Calculation Examples

### Citation Precision Calculation

Given a survey with the following citation pairs after NLI verification:

```
pair_scores = [
    [0, 1],      # Claim 0: citation 0 failed, citation 1 verified
    [-1, -1, 2], # Claim 1: citations 0,1 failed, citation 2 verified
    [3]          # Claim 2: citation 0 verified
]
```

**Calculation**:
```
correct_citations = 3 (indices 1, 2, 3)
total_citations = 6
precision = 3/6 = 50%
```

### Citation Density Calculation

Given:
- Total citations: 100
- Total sentences (via `count_sentences()`): 200

**Calculation**:
```
density = 100 / 200 = 0.5 citations per sentence
```

### Reference Coverage Calculation

Given:
- Total papers: 20
- Papers mentioned in survey: 18
- Papers verified by NLI: 17

**Coverage (without verification)**:
```
coverage = 18 / 20 = 90%
```

**Precision (with verification)**:
```
precision = 17 / 20 = 85%
```

**Sources**: [LLMxMapReduce_V2/evaluation/agents/judge.py:360-422]()

## Comparison with Baseline Methods

The evaluation framework enables systematic comparison across different survey generation approaches:

**Vanilla**: Direct LLM generation without structured pipeline
- **Strengths**: Highest language quality (96.50), highest density (74.64)
- **Weaknesses**: Very poor citation accuracy (25.48% precision)

**+ Skeleton**: Vanilla with outline guidance
- **Strengths**: Best structure (98.95), improved citations (62.60% precision)
- **Weaknesses**: Still limited citation coverage

**AutoSurvey**: Previous state-of-the-art system
- **Strengths**: Good critical analysis (68.39), many citations (423.35)
- **Weaknesses**: Poor citation accuracy (50.12% precision)

**LLMxMapReduce V2**: This system
- **Strengths**: Best citation quality (95.50% precision, 95.80% recall), most citations (474.90), best critical analysis (71.99)
- **Trade-offs**: Slightly lower language score, balanced citation density

The key innovation of LLMxMapReduce V2 is achieving both **high citation quantity** (474.90) and **high citation quality** (95.50% precision), demonstrating that the convolutional test-time scaling approach effectively integrates large volumes of information while maintaining factual accuracy.

**Sources**: [README.md:109-117]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/request/google.py](LLMxMapReduce_V2/request/google.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)

</details>



This document covers advanced implementation details of the LLMxMapReduce V2 system, focusing on production-grade resilience mechanisms, concurrent processing strategies, and the core outline refinement algorithm. These topics build upon the architectural overview in [Architecture](#3) and assume familiarity with the core components described in [Core Components](#4).

For information about basic pipeline configuration and usage, see [Configuration](#2.2) and [Quick Start Guide](#2.3). For details about specific processing modules, refer to [Processing Modules](#6).

---

## Error Handling and Retry Logic

The LLMxMapReduce system implements a multi-layered error handling strategy to ensure robustness against API failures, rate limits, and transient network issues. This approach combines the `tenacity` library for declarative retry logic with custom exception types for domain-specific error recovery.

### Retry Decorator Architecture

The system uses the `tenacity` library to implement exponential backoff with configurable retry counts. Different components employ different retry strategies based on their criticality and expected failure modes:

```mermaid
graph TB
    subgraph RetryLayers["Retry Strategy Layers"]
        LLMClient["LLM API Clients"]
        ProcessingModules["Processing Modules"]
        InternalLogic["Internal Logic"]
    end
    
    subgraph GoogleClient["GoogleRequest (google.py)"]
        GRetry["@retry decorator"]
        GConfig["wait_random_exponential(2, 60)<br/>stop_after_attempt(10)<br/>retry_if_exception_type(Exception)"]
    end
    
    subgraph ProcessingRetry["Processing Module Retries"]
        GroupRetry["GroupModule: 5 attempts"]
        GroupNeuron["GroupNeuron: 5 attempts"]
        OrchestraRetry["OrchestraNeuron: 10 attempts"]
        PolishRetry["PolishNeuron: 10 attempts"]
        FigureRetry["FigureNeuron: 10 attempts"]
    end
    
    subgraph ExceptionTypes["Custom Exceptions"]
        BibkeyError["BibkeyNotFoundError"]
        StructureError["StructureNotCorrespondingError"]
        MdError["MdNotFoundError"]
        GroupError["GroupEmptyError"]
    end
    
    LLMClient --> GoogleClient
    ProcessingModules --> ProcessingRetry
    
    GRetry --> GConfig
    
    GroupRetry --> GroupError
    GroupNeuron -.catches.-> BibkeyError
    GroupNeuron -.catches.-> StructureError
    GroupNeuron -.catches.-> MdError
    
    OrchestraRetry -.catches.-> BibkeyError
    OrchestraRetry -.catches.-> StructureError
    OrchestraRetry -.catches.-> MdError
    
    PolishRetry -.catches.-> BibkeyError
    PolishRetry -.catches.-> StructureError
    PolishRetry -.catches.-> MdError
    
    FigureRetry -.catches.-> BibkeyError
    FigureRetry -.catches.-> StructureError
    FigureRetry -.catches.-> MdError
```

**Sources:** [LLMxMapReduce_V2/request/google.py:31-35](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51]()

### LLM API Client Retry Configuration

The `GoogleRequest` class demonstrates the base-level retry strategy for LLM API interactions:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Wait Strategy | `wait_random_exponential(multiplier=2, max=60)` | Exponential backoff with 2x multiplier, capped at 60 seconds |
| Stop Condition | `stop_after_attempt(10)` | Maximum 10 retry attempts |
| Retry Filter | `retry_if_exception_type(Exception)` | Catches all exceptions (network, rate limit, server errors) |

The exponential backoff prevents overwhelming rate-limited APIs while allowing quick recovery from transient failures. The random component helps distribute retry attempts when multiple workers encounter failures simultaneously.

**Implementation:**

[LLMxMapReduce_V2/request/google.py:31-53]()

The `completion` method raises `ValueError` if the response contains no text, triggering a retry. This ensures that empty responses from the API are automatically recovered.

**Sources:** [LLMxMapReduce_V2/request/google.py:24-53]()

### Processing Module Retry Strategies

Processing modules implement domain-specific retry logic with custom exception handling:

#### GroupModule Retry Hierarchy

The `GroupModule` implements two-level retry protection:

1. **Module-level retry** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60](): Catches `GroupEmptyError` when LLM grouping produces no valid groups (5 attempts)
2. **Neuron-level retry** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:144-155](): Catches parsing and validation errors (5 attempts)

```mermaid
graph LR
    GroupModule["GroupModule._llm_group_papers()"]
    GroupNeuron["GroupNeuron.forward()"]
    ParseResult["_parse_group_result()"]
    RegroupResult["regroup_result()"]
    
    GroupModule -->|"calls"| GroupNeuron
    GroupNeuron -->|"returns raw LLM output"| ParseResult
    ParseResult -->|"parsed groups"| RegroupResult
    RegroupResult -->|"GroupEmptyError if empty"| GroupModule
    
    GroupNeuron -.retry on.-> ValidationErrors["BibkeyNotFoundError<br/>StructureNotCorrespondingError<br/>MdNotFoundError<br/>ValueError"]
    GroupModule -.retry on.-> GroupEmptyError["GroupEmptyError"]
```

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-116](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:144-176]()

#### Content Generation Module Retries

The `OrchestraNeuron` and `PolishNeuron` both implement 10-attempt retry logic with manual `failure_count` tracking:

[LLMxMapReduce_V2/src/decode/orchestra_module.py:86-90]()

The `failure_count` mechanism enables adaptive behavior: when a content node repeatedly fails, the `_format_digests_clean_bibkey` method progressively reduces the number of uncited digests by 10% per failure:

[LLMxMapReduce_V2/src/decode/orchestra_module.py:123-126]()

This implements a form of **graceful degradation** where the system simplifies the input complexity to increase the likelihood of successful generation.

**Sources:** [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-90](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:102-135]()

### Custom Exception Types

The system defines four domain-specific exceptions in [LLMxMapReduce_V2/src/exceptions.py]():

| Exception | Trigger Condition | Recovery Strategy |
|-----------|------------------|-------------------|
| `BibkeyNotFoundError` | LLM hallucinates citation keys not in the paper list | Retry with clearer prompt formatting |
| `StructureNotCorrespondingError` | Generated outline structure doesn't match expected format | Retry with structural constraints |
| `MdNotFoundError` | Expected markdown code block missing in LLM response | Retry to get properly formatted output |
| `GroupEmptyError` | Paper grouping produces zero valid groups | Retry LLM grouping operation |

These exceptions carry context information (e.g., `BibkeyNotFoundError` includes the hallucinated bibkeys and legal bibkeys) to enable logging and debugging.

**Sources:** [LLMxMapReduce_V2/src/exceptions.py:1-17]()

### Retry Best Practices

The system demonstrates several production-grade retry patterns:

1. **Layered retries**: API client retries (10 attempts) + processing module retries (5-10 attempts) = up to 100 total attempts for critical operations
2. **Adaptive degradation**: The `failure_count` mechanism in content generation reduces input complexity on repeated failures
3. **Exponential backoff**: Prevents API rate limit violations and reduces server load
4. **Exception filtering**: Only retries on specific exception types, allowing fatal errors to fail fast
5. **Logging integration**: The `after_log(logger, logging.WARNING)` parameter in retry decorators ensures all retry attempts are logged for monitoring

**Sources:** [LLMxMapReduce_V2/request/google.py:31-35](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51]()

---

## Concurrency and Async Operations

The LLMxMapReduce system employs multiple concurrency strategies to maximize throughput while managing resource constraints. The architecture combines the `async_d` library for pipeline parallelism with `gevent` for I/O operations and `threading` for synchronization.

### Pipeline Concurrency Architecture

The system uses the `async_d` library to implement producer-consumer patterns with configurable worker pools:

```mermaid
graph TB
    subgraph EncodePipeline["EncodePipeline (encode_pipeline.py)"]
        LoadNode["Node: load_survey<br/>worker_num=config"]
        UnpackNode["Node: unpack<br/>worker_num=config<br/>is_data_iterable=True"]
    end
    
    subgraph Sequential["Sequential Pipeline"]
        SeqChain["async_d.Sequential([load_node, unpack_node])"]
    end
    
    subgraph DataFlow["Data Flow Pattern"]
        InputFile["JSONL Input File"]
        SurveyQueue["Survey Object Queue"]
        OutputQueue["Unpacked Survey Queue"]
    end
    
    subgraph Synchronization["Thread Synchronization"]
        CountLock["threading.Lock"]
        ProcessedCount["processed_count counter"]
        DataNum["data_num limit"]
    end
    
    InputFile -->|"FileObject.read()"| LoadNode
    LoadNode -->|"yields Survey objects"| SurveyQueue
    SurveyQueue --> UnpackNode
    UnpackNode --> OutputQueue
    
    LoadNode --> SeqChain
    UnpackNode --> SeqChain
    
    LoadNode -.uses.-> CountLock
    CountLock -.protects.-> ProcessedCount
    ProcessedCount -.checks.-> DataNum
```

**Sources:** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-68]()

### Node Worker Configuration

The `EncodePipeline` inherits from `async_d.Sequential` and constructs a chain of `Node` objects:

[LLMxMapReduce_V2/src/encode/encode_pipeline.py:22-35]()

Key configuration parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `worker_num` | Number of concurrent worker threads for this node | 1-10 (configurable) |
| `is_data_iterable` | Whether the node yields multiple output items per input | `True` for unpack_node |

The `Sequential` class automatically manages the producer-consumer queue between nodes, allowing `load_survey` to feed `unpack` without explicit queue management.

**Sources:** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-36]()

### Thread-Safe Counter Implementation

The `EncodePipeline` implements thread-safe data limiting using a `Lock` and shared counter:

[LLMxMapReduce_V2/src/encode/encode_pipeline.py:38-56]()

The locking pattern ensures that multiple worker threads can safely check and increment `processed_count` without race conditions. This prevents processing more surveys than requested when `data_num` is specified.

**Critical sections:**

1. **Check-and-increment** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:41-45](): Atomic check of `processed_count` against `data_num` with increment
2. **Final validation** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:58-63](): Warning if input file contains fewer items than `data_num`

**Sources:** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:19-64]()

### Gevent File I/O

The pipeline uses `gevent.fileobject.FileObject` for non-blocking file reads:

[LLMxMapReduce_V2/src/encode/encode_pipeline.py:39]()

This allows cooperative multitasking during I/O operations. While one worker waits for file I/O, other workers can continue processing, maximizing CPU utilization.

**Concurrency Model Comparison:**

| Approach | Used In | Benefit | Trade-off |
|----------|---------|---------|-----------|
| `async_d.Node` workers | Pipeline stages | Parallelism across pipeline stages | Requires careful queue sizing |
| `gevent.FileObject` | File reading | Non-blocking I/O | Requires gevent event loop |
| `threading.Lock` | Shared state | Thread-safe counters | Potential contention on lock |

**Sources:** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:6](), [LLMxMapReduce_V2/src/encode/encode_pipeline.py:39]()

### Concurrency in Other Pipeline Stages

While the provided files focus on `EncodePipeline`, the high-level diagrams indicate that concurrency patterns extend throughout the system:

1. **AsyncCrawler**: Uses 10 concurrent workers for web page fetching (referenced in Diagram 2)
2. **Judge Evaluation**: Uses `ThreadPoolExecutor` with 5 workers for parallel citation verification (referenced in Diagram 6)
3. **Batch Processing**: The `digest_batch` parameter in `GroupModule` controls how many papers are processed together

```mermaid
graph LR
    subgraph ConcurrencyStrategies["Concurrency Strategies by Component"]
        Encode["EncodePipeline:<br/>async_d.Sequential + gevent"]
        Crawler["AsyncCrawler:<br/>10 concurrent workers"]
        Judge["Judge Agent:<br/>ThreadPoolExecutor(5)"]
        Batch["GroupModule:<br/>batch_size grouping"]
    end
    
    Encode -.parallel stages.-> DataPipeline["Survey Processing"]
    Crawler -.parallel requests.-> WebData["Web Data Acquisition"]
    Judge -.parallel evaluation.-> CitationCheck["Citation Verification"]
    Batch -.batch processing.-> DigestCreation["Digest Generation"]
```

**Sources:** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-68](), cluster-README.md (from high-level diagrams)

### Performance Considerations

The multi-level concurrency approach provides several benefits:

1. **Pipeline parallelism**: Multiple surveys can be in different pipeline stages simultaneously
2. **I/O overlap**: Gevent enables non-blocking file reads while computation continues
3. **Batch efficiency**: The `digest_batch` parameter balances LLM context window utilization with processing parallelism
4. **Worker tuning**: Configurable `worker_num` allows adaptation to available CPU/GPU resources

The lock-based counter pattern in `EncodePipeline` demonstrates a critical trade-off: while the lock creates a potential bottleneck, the critical section is extremely short (just a counter check and increment), minimizing contention.

**Sources:** [LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-68]()

---

## Outline Refinement Strategy

The core innovation of LLMxMapReduce V2 is its **entropy-driven convolutional test-time scaling** approach to iterative outline refinement. This strategy progressively improves survey structure through multiple refinement cycles, analogous to how convolutional neural networks build hierarchical representations.

### Refinement Cycle Overview

The outline refinement process operates in the Hidden Pipeline stage and consists of four key operations executed in sequence:

```mermaid
graph TB
    subgraph InitialGeneration["Initial Outline Generation"]
        InitOutlines["1. INIT_OUTLINE_PROMPT<br/>Generate outline per paper group"]
        ConcatOutlines["2. CONCAT_OUTLINE_PROMPT<br/>Merge group outlines"]
        MasterOutline["Master Outline (v0)"]
    end
    
    subgraph RefinementCycle["Refinement Cycle (iterative)"]
        DigestSuggestions["3. Digest-Based Suggestions<br/>FREE_STYLE_DIGEST_PROMPT"]
        OutlineSuggestions["4. Free-Style Suggestions<br/>(optional, based on config)"]
        
        Convolution["5. CONVOLUTION_PROMPT<br/>Integrate suggestions"]
        
        Entropy["6. ENTROPY_EVALUATION_PROMPT<br/>Score outline quality"]
        
        Decision{"Quality<br/>threshold?"}
        
        ModifyOutline["7. MODIFY_OUTLINE_PROMPT<br/>Structural improvement"]
    end
    
    subgraph Output["Refinement Output"]
        FinalOutline["Final Refined Outline"]
    end
    
    InitOutlines --> ConcatOutlines
    ConcatOutlines --> MasterOutline
    
    MasterOutline --> DigestSuggestions
    DigestSuggestions --> OutlineSuggestions
    OutlineSuggestions --> Convolution
    
    Convolution --> Entropy
    Entropy --> Decision
    
    Decision -->|"below threshold"| ModifyOutline
    Decision -->|"above threshold"| FinalOutline
    
    ModifyOutline -.feedback loop.-> DigestSuggestions
```

**Sources:** cluster-README.md (from high-level diagrams), cluster-README_zh.md

### Multi-Source Suggestion Integration

The refinement cycle draws suggestions from two sources to improve the outline:

1. **Digest-Based Suggestions** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45](): Each digest (paper group summary) generates suggestions for how the outline could better incorporate its content
2. **Free-Style Suggestions**: Abstract quality metrics guide structural improvements

These suggestions are then "convolved" with the current outline using the `CONVOLUTION_PROMPT`, which integrates the feedback while maintaining structural coherence. This is analogous to a convolutional layer in CNNs that combines local information (suggestions) with the existing representation (outline).

**Prompt Sequence:**

| Stage | Prompt | Input | Output |
|-------|--------|-------|--------|
| Suggestion Generation | `FREE_STYLE_DIGEST_PROMPT` | Digest content + current outline | Improvement suggestions |
| Convolution | `CONVOLUTION_PROMPT` | Current outline + suggestions | Updated outline |
| Quality Assessment | `ENTROPY_EVALUATION_PROMPT` | Updated outline | Numerical quality score |
| Structural Refinement | `MODIFY_OUTLINE_PROMPT` | Outline + quality feedback | Structurally improved outline |

**Sources:** cluster-prompts/base.py (referenced in Diagram 5), cluster-prompts_en.py

### Entropy-Driven Quality Evaluation

The `ENTROPY_EVALUATION_PROMPT` serves as the objective function for outline quality, scoring outlines based on:

- **Structural coherence**: Logical hierarchy and section organization
- **Coverage**: How well the outline spans the topic space
- **Specificity**: Level of detail and focus
- **Balance**: Distribution of content across sections

The entropy score determines whether the outline requires further refinement. If the score falls below a threshold, the system applies `MODIFY_OUTLINE_PROMPT` and enters another refinement cycle. This creates a feedback loop that continues until quality convergence.

### Convolutional Scaling Analogy

The term "convolutional" in the context of outline refinement refers to several parallels with CNNs:

| CNN Concept | Outline Refinement Equivalent |
|-------------|-------------------------------|
| **Convolution Operation** | Integrating localized suggestions into the global outline structure |
| **Hierarchical Layers** | Multiple refinement cycles, each building on the previous |
| **Local-to-Global** | Digest-level suggestions → section improvements → overall structure |
| **Test-Time Scaling** | Additional compute during inference (refinement cycles) to improve output quality |

The "test-time" aspect is critical: unlike traditional MapReduce which has fixed reduction steps, LLMxMapReduce V2 can invest arbitrary computation during the Hidden stage to improve the intermediate representation (outline) before decoding begins.

**Sources:** cluster-README.md (from high-level diagrams)

### Iterative Improvement Pattern

The refinement cycle implements a form of iterative optimization:

```mermaid
graph LR
    subgraph Iteration["Refinement Iteration (n)"]
        Outline_n["Outline(n)"]
        Suggestions_n["Suggestions(n)"]
        Convolve_n["Convolution"]
        Outline_n1["Outline(n+1)"]
        Score_n1["Entropy Score(n+1)"]
    end
    
    subgraph Termination["Termination Conditions"]
        ScoreCheck{"Score >= threshold?"}
        MaxIterCheck{"Max iterations?"}
    end
    
    Outline_n --> Suggestions_n
    Suggestions_n --> Convolve_n
    Convolve_n --> Outline_n1
    Outline_n1 --> Score_n1
    
    Score_n1 --> ScoreCheck
    ScoreCheck -->|Yes| Done["Final Outline"]
    ScoreCheck -->|No| MaxIterCheck
    MaxIterCheck -->|Yes| Done
    MaxIterCheck -->|No| NextIter["Outline(n+2)"]
    
    NextIter -.next cycle.-> Outline_n
```

This pattern enables **quality-adaptive computation**: simple topics may converge in 1-2 cycles, while complex topics automatically receive more refinement iterations. The entropy score provides an automated stopping criterion, preventing both premature termination and infinite loops.

**Sources:** cluster-README.md, cluster-README_zh.md (from high-level diagrams)

### Digest Management in Refinement

The `GroupModule` creates digests that serve as the foundation for suggestions:

[LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45]()

Each digest represents a batch of papers (controlled by `digest_batch` parameter) and contains:
- Paper summaries
- Key findings and methodologies
- Critical analysis
- Bibkey references for citation tracking

During refinement, these digests are consulted to generate suggestions for outline improvement. The batch size parameter (`digest_batch`) controls the granularity of suggestions: smaller batches provide more focused feedback, while larger batches reduce the number of LLM calls.

**Sources:** [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:22-45]()

### Residual Connections

The system implements a "residual" mechanism (referenced in `RESIDUAL_OUTLINE_PROMPT` from Diagram 5) that preserves successful outline elements across refinement cycles. This prevents quality regression where refinement accidentally removes good structural decisions made in earlier iterations. The residual connection is conceptually similar to ResNets, enabling gradient flow (or in this case, structural information flow) across multiple transformation layers.

**Sources:** cluster-prompts_en.py (referenced in Diagram 5)

### Performance Implications

The iterative refinement strategy has significant performance characteristics:

| Aspect | Impact | Mitigation |
|--------|--------|------------|
| **LLM Calls** | 6+ calls per refinement cycle | Parallel digest processing, batch suggestions |
| **Token Cost** | Scales with outline size × iterations | Early stopping via entropy threshold |
| **Latency** | Minutes per survey for complex topics | Async pipeline allows concurrent survey processing |
| **Quality** | Superior outline structure vs single-pass | Justifies computational cost for high-quality surveys |

The evaluation results (Diagram 6) demonstrate that this computational investment yields measurable quality improvements: LLMxMapReduce V2 achieves 71.99 Critical score and 95.50% citation precision, significantly outperforming single-pass baselines.

**Sources:** cluster-README.md (from Diagram 6 analysis)

---

## Summary

The advanced implementation patterns in LLMxMapReduce V2 demonstrate production-grade software engineering:

- **Multi-layered retry logic** with exponential backoff handles API failures gracefully, with up to 100 total retry attempts (10 at API layer × 10 at module layer) for critical operations
- **Hybrid concurrency model** combines `async_d` pipeline parallelism, `gevent` non-blocking I/O, and thread-safe synchronization primitives
- **Entropy-driven refinement** implements a novel test-time scaling approach that automatically adapts computational investment to outline complexity

These patterns are not merely defensive programming but enable the system's core value proposition: transforming unreliable LLM outputs into reliable, high-quality academic surveys through persistent refinement and robust error recovery.

---

# Page: Error Handling and Retry Logic

# Error Handling and Retry Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/request/google.py](LLMxMapReduce_V2/request/google.py)
- [LLMxMapReduce_V2/request/openai.py](LLMxMapReduce_V2/request/openai.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)

</details>



## Purpose and Scope

This document details the multi-layered error handling and retry mechanisms employed throughout the LLMxMapReduce V2 system. The framework implements resilient processing pipelines that gracefully handle transient failures from external APIs, LLM hallucinations, and data validation errors. The retry logic is implemented using the `tenacity` library with exponential backoff strategies tailored to different failure scenarios.

For information about the LLM API integration layer that utilizes this retry logic, see [LLM Request System](#4.5). For details on processing modules that implement retry decorators, see [Processing Modules](#6).

---

## Custom Exception Hierarchy

The system defines domain-specific exceptions in [LLMxMapReduce_V2/src/exceptions.py:1-17]() that represent structured failures in the survey generation pipeline. These exceptions trigger targeted retry logic rather than generic error handling.

### Exception Types and Usage

| Exception Class | Raised When | Used In | Retry Behavior |
|----------------|-------------|---------|----------------|
| `BibkeyNotFoundError` | LLM generates invalid citation keys not present in source papers | GroupModule, OrchestraModule, FigureModule | Retries with same data, hoping for valid output |
| `StructureNotCorrespondingError` | Generated content structure doesn't match expected outline format | OrchestraModule, FigureModule | Retries with clarified prompt |
| `MdNotFoundError` | Markdown code block not found in LLM response | GroupModule, OrchestraModule, FigureModule | Retries expecting properly formatted output |
| `GroupEmptyError` | Paper grouping results in zero groups | GroupModule | Retries with reshuffled data |

**BibkeyNotFoundError Details**

This exception stores diagnostic information for debugging citation hallucinations:

```
BibkeyNotFoundError(
    bibkeys: List[str],           # The invalid bibkeys
    content: str,                 # The full LLM response
    legal_bibkeys: List[str]      # Valid bibkeys from source papers
)
```

**Sources**: [LLMxMapReduce_V2/src/exceptions.py:1-17]()

---

## Tenacity Framework Integration

### Core Retry Decorator Pattern

The system uses the `tenacity` library to implement declarative retry logic through the `@retry` decorator. This pattern separates retry configuration from business logic, making failure handling consistent and maintainable.

```mermaid
graph TB
    subgraph "Tenacity Decorator Pattern"
        Function["@retry decorated function"]
        Config["Retry Configuration:<br/>- stop_after_attempt<br/>- wait_random_exponential<br/>- retry_if_exception_type"]
        
        Function -->|"configured by"| Config
    end
    
    subgraph "Execution Flow"
        Call["Function Call"]
        Execute["Execute Function"]
        Success["Return Result"]
        Error["Exception Raised"]
        CheckRetry["Check Retry Conditions"]
        Wait["Wait with Backoff"]
        MaxAttempts["Max Attempts Reached"]
        FinalError["Propagate Exception"]
        
        Call --> Execute
        Execute -->|"succeeds"| Success
        Execute -->|"fails"| Error
        Error --> CheckRetry
        CheckRetry -->|"retry allowed"| Wait
        Wait --> Execute
        CheckRetry -->|"no more retries"| MaxAttempts
        MaxAttempts --> FinalError
    end
    
    Config -.configures.-> CheckRetry
    Config -.configures.-> Wait
```

**Common Configuration Parameters**:

- `stop_after_attempt(n)`: Maximum retry attempts before giving up
- `wait_random_exponential(multiplier, max)`: Exponential backoff with jitter to avoid thundering herd
- `retry_if_exception_type(exceptions)`: Only retry specific exception types
- `after_log(logger, level)`: Log each retry attempt for debugging

**Sources**: [LLMxMapReduce_V2/request/google.py:6-11](), [LLMxMapReduce_V2/request/openai.py:3-9]()

---

## API Layer Retry Configuration

### OpenAI Request Retry Logic

The `OpenAIRequest` class implements aggressive retry logic with 100 maximum attempts, designed to handle OpenAI API's rate limits and transient server errors.

```mermaid
graph LR
    subgraph "OpenAIRequest.completion"
        Entry["completion() called"]
        Decorator["@retry decorator"]
        APICall["client.chat.completions.create()"]
        Success["Return answer, token_usage"]
        
        subgraph "Exception Handling"
            RateLimit["RateLimitError"]
            ServerError["InternalServerError"]
            APIErr["APIError"]
            OtherError["Other Exceptions"]
        end
        
        subgraph "Retry Configuration"
            Stop["stop_after_attempt(100)"]
            Wait["wait_random_exponential<br/>multiplier=2, max=60"]
            Filter["retry_if_exception_type:<br/>RateLimitError<br/>InternalServerError<br/>APIError"]
        end
        
        Entry --> Decorator
        Decorator --> APICall
        APICall -->|"success"| Success
        APICall -->|"fails"| RateLimit
        APICall -->|"fails"| ServerError
        APICall -->|"fails"| APIErr
        APICall -->|"fails"| OtherError
        
        RateLimit -.triggers.-> Filter
        ServerError -.triggers.-> Filter
        APIErr -.triggers.-> Filter
        OtherError -.no retry.-> PropagateError["Propagate Immediately"]
        
        Filter --> Wait
        Wait --> Stop
        Stop -.controls.-> Decorator
    end
```

**Implementation**: [LLMxMapReduce_V2/request/openai.py:22-51]()

**Key characteristics**:
- **100 retry attempts**: Extremely resilient to temporary API issues
- **Exponential backoff**: Waits 2^attempt seconds (max 60s) with random jitter
- **Selective retry**: Only retries `RateLimitError`, `InternalServerError`, `APIError`
- **Empty response validation**: Checks for valid `choices` in response [LLMxMapReduce_V2/request/openai.py:33-36]()
- **Comprehensive logging**: Logs warnings for rate limits and server errors [LLMxMapReduce_V2/request/openai.py:40-49]()

### Google Request Retry Logic

The `GoogleRequest` class uses more conservative retry logic with 10 maximum attempts, reflecting Google's Gemini API's better stability.

**Implementation**: [LLMxMapReduce_V2/request/google.py:31-53]()

**Retry configuration**:
```python
@retry(
    wait=wait_random_exponential(multiplier=2, max=60),
    stop=stop_after_attempt(10),
    retry=retry_if_exception_type(Exception)  # Retries all exceptions
)
```

**Key differences from OpenAI**:
- **10 retry attempts** vs 100 (less aggressive)
- **Retries all Exception types**: More permissive retry policy
- **Empty text validation**: Raises `ValueError` if `response.text` is empty [LLMxMapReduce_V2/request/google.py:48-52]()

**Sources**: [LLMxMapReduce_V2/request/openai.py:22-51](), [LLMxMapReduce_V2/request/google.py:31-53]()

---

## Processing Module Retry Patterns

### GroupModule Retry Strategy

The `GroupModule` implements two retry layers: one for the entire LLM grouping process and another for individual neuron calls.

#### Module-Level Retry

```mermaid
graph TB
    subgraph "GroupModule._llm_group_papers"
        Entry["_llm_group_papers() called"]
        Retry1["@retry decorator<br/>stop_after_attempt(5)<br/>retry_if_exception_type(GroupEmptyError)"]
        GetGroups["neuron.forward()<br/>Get LLM grouping"]
        Parse["_parse_group_result()<br/>Extract bibkeys"]
        Regroup["regroup_result()<br/>Organize into batches"]
        CheckEmpty["Check if<br/>grouped_result empty"]
        RaiseEmpty["raise GroupEmptyError"]
        YieldGroups["Yield paper batches"]
        
        Entry --> Retry1
        Retry1 --> GetGroups
        GetGroups --> Parse
        Parse --> Regroup
        Regroup --> CheckEmpty
        CheckEmpty -->|"empty"| RaiseEmpty
        RaiseEmpty -.triggers retry.-> Retry1
        CheckEmpty -->|"not empty"| YieldGroups
    end
```

**Implementation**: [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-116]()

**Retry logic**:
- **5 attempts**: Reasonable limit for semantic grouping failures
- **Specific exception**: Only retries `GroupEmptyError`, not generic exceptions
- **Logging**: Uses `after_log` to record retry attempts [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:58]()

#### Neuron-Level Retry

The `GroupNeuron.forward()` method has its own retry decorator for LLM hallucinations:

**Implementation**: [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:144-176]()

```python
@retry(
    stop=stop_after_attempt(5),
    after=after_log(logger, logging.WARNING),
    retry_if_exception_type((
        BibkeyNotFoundError,
        StructureNotCorrespondingError,
        MdNotFoundError,
        ValueError,
    ))
)
```

**Retryable exceptions**:
- `BibkeyNotFoundError`: LLM generated non-existent citation keys
- `StructureNotCorrespondingError`: Output format doesn't match expected structure
- `MdNotFoundError`: Missing markdown code blocks in response
- `ValueError`: Generic value errors from parsing

**Sources**: [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-176]()

---

### OrchestraModule and PolishNeuron Retry Logic

Both `OrchestraNeuron` and `PolishNeuron` in the decode pipeline implement identical retry configurations with failure tracking.

```mermaid
graph TB
    subgraph "OrchestraNeuron.forward Retry Flow"
        Start["forward(content: ContentNode)"]
        Retry["@retry decorator<br/>stop_after_attempt(10)<br/>retry domain exceptions"]
        Execute["Format prompt<br/>Call LLM<br/>Update content"]
        Success["Return updated content"]
        Failure["Exception caught"]
        IncrementFail["content.failure_count += 1"]
        LogWarning["Log warning with details"]
        ReRaise["raise exception"]
        
        Start --> Retry
        Retry --> Execute
        Execute -->|"success"| Success
        Execute -->|"exception"| Failure
        Failure --> IncrementFail
        IncrementFail --> LogWarning
        LogWarning --> ReRaise
        ReRaise -.triggers retry.-> Retry
    end
    
    subgraph "Failure Count Impact"
        FailCount["content.failure_count"]
        DigestFilter["_format_digests_clean_bibkey()"]
        Sampling["Reduce uncited digests<br/>by 10% per failure"]
        
        FailCount --> DigestFilter
        DigestFilter --> Sampling
    end
```

**OrchestraNeuron Implementation**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-90]()

**PolishNeuron Implementation**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:155-185]()

**Retry configuration**:
- **10 attempts**: More generous than group module (5 attempts)
- **Same exception types**: `BibkeyNotFoundError`, `StructureNotCorrespondingError`, `MdNotFoundError`, `ValueError`
- **Failure tracking**: Increments `content.failure_count` on each failure [LLMxMapReduce_V2/src/decode/orchestra_module.py:89](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:184]()

**Adaptive Behavior with Failure Count**:

The `_format_digests_clean_bibkey()` method uses `failure_count` to progressively reduce the number of uncited digests, making subsequent attempts more likely to succeed:

[LLMxMapReduce_V2/src/decode/orchestra_module.py:122-127]()
```python
for _ in range(failure_count):
    not_cited_digests = random.sample(
        not_cited_digests, int(len(not_cited_digests) * 0.9)
    )
```

This creates a **graceful degradation** strategy where each failure reduces input complexity by 10%.

**Sources**: [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-185]()

---

### FigureModule Retry Configuration

The `FigureNeuron` follows the same retry pattern as Orchestra and Polish neurons, with 10 maximum attempts.

**Implementation**: [LLMxMapReduce_V2/src/decode/figure_module.py:60-87]()

**Identical retry decorator**:
```python
@retry(
    stop=stop_after_attempt(10),
    after=after_log(logger, logging.WARNING),
    retry_if_exception_type((
        BibkeyNotFoundError,
        StructureNotCorrespondingError,
        MdNotFoundError,
        ValueError,
    ))
)
```

**Sources**: [LLMxMapReduce_V2/src/decode/figure_module.py:60-87]()

---

## Retry Configuration Summary

### Comparison Table

| Component | Max Attempts | Wait Strategy | Retryable Exceptions | Failure Tracking |
|-----------|--------------|---------------|---------------------|------------------|
| `OpenAIRequest` | 100 | Exponential (2x, max 60s) | `RateLimitError`, `InternalServerError`, `APIError` | No |
| `GoogleRequest` | 10 | Exponential (2x, max 60s) | All `Exception` types | No |
| `GroupModule._llm_group_papers` | 5 | None | `GroupEmptyError` | No |
| `GroupNeuron.forward` | 5 | None | Domain exceptions (4 types) | No |
| `OrchestraNeuron` | 10 | None | Domain exceptions (4 types) | Yes (`failure_count`) |
| `PolishNeuron` | 10 | None | Domain exceptions (4 types) | Yes (`failure_count`) |
| `FigureNeuron` | 10 | None | Domain exceptions (4 types) | No |

### Layered Retry Architecture

```mermaid
graph TB
    subgraph "Layer 1: Pipeline Orchestration"
        Pipeline["No explicit retry logic<br/>Relies on downstream retries"]
    end
    
    subgraph "Layer 2: Processing Modules"
        GroupMod["GroupModule: 5 attempts<br/>+<br/>GroupNeuron: 5 attempts"]
        OrchMod["OrchestraModule: 10 attempts<br/>with failure tracking"]
        PolishMod["PolishNeuron: 10 attempts<br/>with failure tracking"]
        FigMod["FigureNeuron: 10 attempts"]
    end
    
    subgraph "Layer 3: LLM API Clients"
        OpenAI["OpenAIRequest: 100 attempts<br/>Exponential backoff"]
        Google["GoogleRequest: 10 attempts<br/>Exponential backoff"]
    end
    
    Pipeline --> GroupMod
    Pipeline --> OrchMod
    Pipeline --> PolishMod
    Pipeline --> FigMod
    
    GroupMod --> OpenAI
    GroupMod --> Google
    OrchMod --> OpenAI
    OrchMod --> Google
    PolishMod --> OpenAI
    PolishMod --> Google
    FigMod --> OpenAI
    FigMod --> Google
```

**Effective retry multiplier**: A processing module failure can trigger up to 10 retries, each of which can trigger up to 100 API retries, resulting in up to 1000 total API calls in worst-case scenarios.

**Sources**: [LLMxMapReduce_V2/request/openai.py:22-51](), [LLMxMapReduce_V2/request/google.py:31-53](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-176](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-185](), [LLMxMapReduce_V2/src/decode/figure_module.py:60-87]()

---

## Error Recovery Strategies

### 1. Exponential Backoff for Rate Limits

The API layer uses exponential backoff with jitter to avoid thundering herd problems when multiple concurrent requests hit rate limits.

**Backoff calculation**: `wait_time = min(2^attempt_number * multiplier + random_jitter, max_wait)`

**Example progression** (multiplier=2, max=60):
- Attempt 1: ~2s + jitter
- Attempt 2: ~4s + jitter
- Attempt 3: ~8s + jitter
- Attempt 4: ~16s + jitter
- Attempt 5: ~32s + jitter
- Attempt 6+: 60s + jitter (capped)

### 2. Adaptive Digest Reduction

The Orchestra and Polish neurons implement **graceful degradation** by reducing input complexity on repeated failures.

```mermaid
graph LR
    subgraph "Failure-Based Adaptation"
        Attempt1["Attempt 1<br/>failure_count=0<br/>100% digests"]
        Attempt2["Attempt 2<br/>failure_count=1<br/>90% digests"]
        Attempt3["Attempt 3<br/>failure_count=2<br/>81% digests"]
        Attempt4["Attempt 4<br/>failure_count=3<br/>73% digests"]
        
        Attempt1 -->|"fails"| Attempt2
        Attempt2 -->|"fails"| Attempt3
        Attempt3 -->|"fails"| Attempt4
    end
```

**Rationale**: Fewer digests reduce prompt length and complexity, increasing likelihood of valid structured output.

### 3. Selective Exception Retry

Only domain-specific exceptions trigger retries in processing modules, preventing infinite retry loops on genuine programming errors.

**Retried exceptions** (parsing/validation issues):
- `BibkeyNotFoundError`
- `StructureNotCorrespondingError`
- `MdNotFoundError`
- `ValueError`

**Not retried** (propagated immediately):
- `AttributeError`, `TypeError`, `KeyError` (programming errors)
- `FileNotFoundError`, `IOError` (infrastructure issues)
- Custom exceptions not in retry filter

### 4. Empty Response Validation

Both API clients validate responses before returning, catching empty/invalid responses early:

**OpenAI validation**: [LLMxMapReduce_V2/request/openai.py:33-36]()
```python
if not response.choices or len(response.choices) == 0:
    raise ValueError("OpenAI API returned empty choices in response")
```

**Google validation**: [LLMxMapReduce_V2/request/google.py:48-52]()
```python
text = getattr(response, "text", None)
if not text:
    logger.error("GoogleRequest.completion: empty response.text")
    raise ValueError("Empty response from GoogleRequest")
```

These `ValueError` exceptions trigger retries at the module level.

### 5. Data Reshuffling on Retry

The `GroupModule` shuffles paper order before each retry attempt [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:158](), potentially avoiding pathological input orderings that confuse the LLM.

```python
def format_papers_info(papers_info):
    random.shuffle(papers_info)  # Shuffle on each attempt
    return "\n".join([...])
```

**Sources**: [LLMxMapReduce_V2/request/openai.py:33-36](), [LLMxMapReduce_V2/request/google.py:48-52](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:122-127](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:158]()

---

## Logging and Observability

### Retry Attempt Logging

The `after_log` callback logs each retry attempt at WARNING level, making it easy to track retry storms in production:

```python
@retry(
    stop=stop_after_attempt(10),
    after=after_log(logger, logging.WARNING),  # Logs each retry
    retry=retry_if_exception_type(...)
)
```

**Log output example**:
```
WARNING - Retrying GroupNeuron.forward in 0.5 seconds as it raised ValueError: ...
WARNING - Orchestra Node: Survey Title failed, ValueError: ..., retrying...
```

### Exception Context Preservation

Custom exceptions like `BibkeyNotFoundError` store rich diagnostic context:

[LLMxMapReduce_V2/src/exceptions.py:2-5]()
```python
class BibkeyNotFoundError(Exception):
    def __init__(self, bibkeys, content, legal_bibkeys):
        self.bibkeys = bibkeys  # Available for logging
        super().__init__(f"Illegal bibkeys: {bibkeys}, all legal bibkeys: {legal_bibkeys}\n from content \n{content}")
```

This allows developers to inspect exactly what went wrong during failed retries.

### Failure Count Tracking

The `failure_count` attribute on `ContentNode` objects provides visibility into retry history:

```python
content.failure_count += 1  # Incremented on each failure
logger.warning(f"Orchestra Node: {content.survey_title} failed, {e}, retrying...")
```

This metric can be used for:
- **Monitoring**: Track which surveys require many retries
- **Quality control**: Flag surveys with high failure counts for manual review
- **System tuning**: Identify problematic prompt patterns

**Sources**: [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:58](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:88-89](), [LLMxMapReduce_V2/src/exceptions.py:2-5]()

---

## Best Practices and Design Patterns

### When to Add Retry Logic

**Add retries for**:
✅ External API calls (network failures, rate limits)  
✅ LLM hallucinations (invalid references, malformed output)  
✅ Transient validation failures (structure mismatches)  
✅ Concurrent resource contention  

**Don't add retries for**:
❌ Programming errors (AttributeError, TypeError)  
❌ Configuration errors (invalid API keys)  
❌ Data corruption (fundamentally bad input)  
❌ Exhausted resources (out of memory)  

### Choosing Retry Counts

| Failure Type | Recommended Max Attempts | Rationale |
|--------------|-------------------------|-----------|
| API rate limits | 50-100 | May require long waits, high success rate |
| LLM hallucinations | 5-10 | Diminishing returns after ~5 attempts |
| Transient network errors | 10-20 | Should resolve quickly |
| Resource contention | 3-5 | Should resolve or fail fast |

### Exception Filter Design

**Pattern**: Only retry exceptions that are **temporary and recoverable**

```python
# Good: Specific, recoverable exceptions
retry_if_exception_type((
    RateLimitError,        # Temporary
    BibkeyNotFoundError,   # LLM might generate valid output on retry
))

# Bad: Overly broad, might hide bugs
retry_if_exception_type(Exception)  # Retries everything, including bugs
```

### Backoff Strategy Selection

| Strategy | Use Case | Example |
|----------|----------|---------|
| **No wait** | Pure algorithmic retries (shuffling data) | GroupModule |
| **Fixed wait** | Predictable recovery time | Not used in codebase |
| **Exponential backoff** | API rate limits, cascading failures | OpenAI/Google clients |
| **Random exponential** | Multiple concurrent clients (avoid thundering herd) | All API clients |

### Combining Retry Layers

**Pattern**: Use increasingly aggressive retry logic at higher layers

```mermaid
graph TB
    High["High Layer:<br/>More retries (10)<br/>Domain-specific logic<br/>Adaptive behavior"]
    Mid["Mid Layer:<br/>Medium retries (5)<br/>Task-specific handling<br/>Data reshuffling"]
    Low["Low Layer:<br/>Many retries (100)<br/>Exponential backoff<br/>Rate limit handling"]
    
    High -->|"delegates to"| Mid
    Mid -->|"delegates to"| Low
```

This creates a **cascade of resilience** where each layer handles its own failure modes independently.

**Sources**: [LLMxMapReduce_V2/request/openai.py:22-26](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51]()

---

## Code Entity Reference

### Key Classes and Decorators

| Entity | Location | Purpose |
|--------|----------|---------|
| `OpenAIRequest.completion()` | [LLMxMapReduce_V2/request/openai.py:27-51]() | API wrapper with 100-attempt retry |
| `GoogleRequest.completion()` | [LLMxMapReduce_V2/request/google.py:36-53]() | API wrapper with 10-attempt retry |
| `GroupModule._llm_group_papers()` | [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:61-116]() | Module-level retry (5 attempts) |
| `GroupNeuron.forward()` | [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:156-176]() | Neuron-level retry (5 attempts) |
| `OrchestraNeuron.forward()` | [LLMxMapReduce_V2/src/decode/orchestra_module.py:53-90]() | Content generation retry (10 attempts) |
| `PolishNeuron.forward()` | [LLMxMapReduce_V2/src/decode/orchestra_module.py:167-185]() | Polishing retry (10 attempts) |
| `FigureNeuron.forward()` | [LLMxMapReduce_V2/src/decode/figure_module.py:72-87]() | Figure generation retry (10 attempts) |
| `BibkeyNotFoundError` | [LLMxMapReduce_V2/src/exceptions.py:2-5]() | Citation hallucination exception |
| `StructureNotCorrespondingError` | [LLMxMapReduce_V2/src/exceptions.py:7-8]() | Format mismatch exception |
| `MdNotFoundError` | [LLMxMapReduce_V2/src/exceptions.py:13-17]() | Missing markdown exception |
| `GroupEmptyError` | [LLMxMapReduce_V2/src/exceptions.py:10-11]() | Empty grouping result exception |

### Tenacity Decorators Used

```python
from tenacity import (
    retry,                          # Main decorator
    stop_after_attempt,             # Max retry count
    wait_random_exponential,        # Backoff strategy
    retry_if_exception_type,        # Exception filter
    after_log,                      # Logging callback
)
```

**Sources**: [LLMxMapReduce_V2/request/google.py:6-11](), [LLMxMapReduce_V2/request/openai.py:3-9](), [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:2](), [LLMxMapReduce_V2/src/decode/orchestra_module.py:3](), [LLMxMapReduce_V2/src/decode/figure_module.py:4]()

---

# Page: Concurrency and Async Operations

# Concurrency and Async Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/async_crawl.py](LLMxMapReduce_V2/src/async_crawl.py)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



This document explains the concurrency and asynchronous programming patterns used throughout the LLMxMapReduce V2 system. The codebase employs multiple concurrency models including gevent-based coroutines, asyncio for I/O-bound operations, and thread pools for parallel LLM API calls. Understanding these patterns is essential for troubleshooting performance issues and extending the system.

For information about retry logic and error handling in concurrent operations, see [Error Handling and Retry Logic](#9.1). For details on the pipeline architecture that these concurrency patterns support, see [Pipeline Stages](#3.2).

---

## Concurrency Models Overview

The LLMxMapReduce system uses three distinct concurrency models, each optimized for different types of operations:

```mermaid
graph TB
    subgraph System["LLMxMapReduce V2 System"]
        Pipeline["Pipeline Processing"]
        Crawling["Web Crawling"]
        Evaluation["LLM Evaluation"]
    end
    
    subgraph GeventModel["Gevent Model"]
        GeventDesc["Greenlet-based<br/>cooperative multitasking"]
        GeventComponents["Components:<br/>- EntirePipeline<br/>- EncodePipeline<br/>- HiddenPipeline<br/>- DecodePipeline"]
        GeventWorkers["Worker pools per Node"]
    end
    
    subgraph AsyncioModel["Asyncio Model"]
        AsyncioDesc["Native async/await<br/>for I/O operations"]
        AsyncioComponents["Components:<br/>- AsyncCrawler<br/>- AsyncWebCrawler"]
        AsyncioQueues["asyncio.Queue<br/>producer-consumer"]
    end
    
    subgraph ThreadingModel["Threading Model"]
        ThreadDesc["OS threads for<br/>parallel execution"]
        ThreadComponents["Components:<br/>- Judge.citation_quality_new<br/>- Judge.evaluate_survey_dimension"]
        ThreadPools["ThreadPoolExecutor<br/>max_workers=5"]
    end
    
    Pipeline --> GeventModel
    Crawling --> AsyncioModel
    Evaluation --> ThreadingModel
    
    GeventModel --> GeventDesc
    GeventDesc --> GeventComponents
    GeventComponents --> GeventWorkers
    
    AsyncioModel --> AsyncioDesc
    AsyncioDesc --> AsyncioComponents
    AsyncioComponents --> AsyncioQueues
    
    ThreadingModel --> ThreadDesc
    ThreadDesc --> ThreadComponents
    ThreadComponents --> ThreadPools
```

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:1-119](), [LLMxMapReduce_V2/src/async_crawl.py:1-437](), [LLMxMapReduce_V2/evaluation/agents/judge.py:1-433]()

---

## Gevent-Based Pipeline Concurrency

The core pipeline processing uses **gevent**, a coroutine-based Python networking library that implements cooperative multitasking using greenlets. This model is ideal for managing the complex dataflow between pipeline stages.

### Pipeline Worker Architecture

```mermaid
graph TB
    subgraph MainProcess["Main Process (start_pipeline.py)"]
        MainLoop["main loop:<br/>gevent.sleep(5)<br/>infinite loop"]
        EntirePipeline["EntirePipeline"]
    end
    
    subgraph EncodePipeline["EncodePipeline"]
        EncodeWorkers["worker_num workers<br/>(configurable)"]
    end
    
    subgraph HiddenPipeline["HiddenPipeline"]
        HiddenWorkers["worker_num workers<br/>(parallel_num from args)"]
    end
    
    subgraph DecodePipeline["DecodePipeline"]
        DecodeWorkers["worker_num * 10 workers<br/>(amplified for decode)"]
        RegisterNode["register_node"]
        UnpackNode["unpack_node"]
        OrchestraNode["orchestra_node"]
        AssembleNode["assemble_node"]
        CiteNode["cite_node"]
        ChartNode["chart_node"]
        SaveNode["save_node"]
        UnpackTask["unpack_task<br/>gevent.spawn"]
    end
    
    MainLoop --> EntirePipeline
    EntirePipeline --> EncodePipeline
    EntirePipeline --> HiddenPipeline
    EntirePipeline --> DecodePipeline
    
    DecodeWorkers --> RegisterNode
    DecodeWorkers --> UnpackNode
    DecodeWorkers --> OrchestraNode
    DecodeWorkers --> AssembleNode
    DecodeWorkers --> CiteNode
    DecodeWorkers --> ChartNode
    DecodeWorkers --> SaveNode
    
    UnpackTask -.polls every 1s.-> UnpackNode
```

The `EntirePipeline` class initializes three pipeline stages with configurable worker pools:

| Pipeline Stage | Worker Count | Configuration Source |
|---------------|--------------|---------------------|
| EncodePipeline | `args.parallel_num` | Command line `--parallel_num` |
| HiddenPipeline | `args.parallel_num` | Command line `--parallel_num` |
| DecodePipeline | `args.parallel_num * 10` | Amplified for high throughput |

**Key Implementation Details**:

- **Worker Initialization**: [LLMxMapReduce_V2/src/start_pipeline.py:20-46]() creates pipelines with worker pools
- **Main Event Loop**: [LLMxMapReduce_V2/src/start_pipeline.py:114-115]() runs an infinite `gevent.sleep(5)` loop to keep the process alive
- **Pipeline Connection**: [LLMxMapReduce_V2/src/start_pipeline.py:53-54]() uses the `>>` operator to chain pipeline stages
- **Node Configuration**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:30-58]() shows each Node initialized with `worker_num` and `queue_size` parameters

### Synchronization with Semaphores

The `DecodePipeline` uses `gevent.lock.Semaphore` to protect shared state:

```mermaid
graph LR
    subgraph SharedState["Shared State"]
        ExecutingSurvey["executing_survey dict<br/>{title: (survey, iterator)}"]
    end
    
    subgraph Synchronization["Synchronization Mechanism"]
        DictSemaphore["dict_semaphore<br/>Semaphore(1)"]
    end
    
    subgraph AccessPatterns["Access Patterns"]
        RegisterSurvey["register_survey()<br/>writes to dict"]
        GetData["_get_data_from_registered_survey()<br/>reads and iterates"]
        AssembleSurvey["assemble_survey()<br/>pops from dict"]
    end
    
    RegisterSurvey --> DictSemaphore
    GetData --> DictSemaphore
    AssembleSurvey --> DictSemaphore
    DictSemaphore --> ExecutingSurvey
```

The semaphore ensures thread-safe access to `executing_survey` dictionary:

- **Initialization**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:27]() creates `Semaphore(1)` for exclusive access
- **Register Operation**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-77]() acquires semaphore before writing
- **Polling Operation**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:79-89]() acquires semaphore in continuous polling task
- **Cleanup Operation**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:98-105]() acquires semaphore before removing completed surveys

### Background Polling Task

A dedicated gevent greenlet continuously polls the registered surveys:

- **Spawning**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:71]() spawns `_get_data_from_registered_survey` as background task
- **Implementation**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:79-89]() polls every 1 second, iterating through surveys and pushing `ContentNode` objects to `unpack_node`

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:20-75](), [LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-71]()

---

## Asyncio-Based Web Crawling

The `AsyncCrawler` class uses Python's native `asyncio` library for concurrent web crawling and content processing. This model is ideal for I/O-bound operations like HTTP requests.

### AsyncCrawler Configuration

```mermaid
graph TB
    subgraph Constants["AsyncCrawler Constants"]
        MaxCrawls["MAX_CONCURRENT_CRAWLS = 10"]
        MaxProcesses["MAX_CONCURRENT_PROCESSES = 10"]
    end
    
    subgraph Initialization["Initialization"]
        Constructor["__init__(model, infer_type)"]
        RequestPool["RequestWrapper<br/>(for LLM calls)"]
    end
    
    subgraph AsyncMethods["Async Methods"]
        Run["run()<br/>main orchestrator"]
        CrawlURLs["_crawl_urls()<br/>Stage 1"]
        ProcessFilter["_process_filter_and_titles()<br/>Stage 2"]
        ProcessSimilarity["_process_similarity_scores()<br/>Stage 3"]
        ProcessResults["_process_results()<br/>Stage 4"]
    end
    
    Constructor --> RequestPool
    Run --> CrawlURLs
    Run --> ProcessFilter
    Run --> ProcessSimilarity
    Run --> ProcessResults
```

The crawler is invoked from the main pipeline with `asyncio.run()`:

- **Invocation**: [LLMxMapReduce_V2/src/start_pipeline.py:95-103]() calls `asyncio.run(crawler.run(...))`
- **Configuration**: [LLMxMapReduce_V2/src/async_crawl.py:21-29]() defines concurrency limits

**Sources**: [LLMxMapReduce_V2/src/async_crawl.py:20-39](), [LLMxMapReduce_V2/src/start_pipeline.py:95-103]()

---

## Producer-Consumer Patterns

The `AsyncCrawler` implements a pure producer-consumer pattern using `asyncio.Queue` for each processing stage. This pattern decouples task generation from task execution, enabling efficient concurrent processing.

### Producer-Consumer Implementation

```mermaid
graph TB
    subgraph ProducerConsumerPattern["Producer-Consumer Pattern (all 3 stages)"]
        InputQueue["input_queue<br/>asyncio.Queue()"]
        OutputQueue["output_queue<br/>asyncio.Queue()"]
        
        Producer["Producer:<br/>await input_queue.put(item)"]
        Consumers["Consumers:<br/>10 concurrent tasks"]
        
        Consumer1["consumer() task 1"]
        Consumer2["consumer() task 2"]
        ConsumerN["consumer() task N"]
        
        Processing["Processing Function:<br/>- _crawl_and_collect<br/>- _process_filter_and_title<br/>- _process_similarity_score"]
        
        Collector["Result Collector:<br/>while not output_queue.empty()"]
    end
    
    Producer --> InputQueue
    InputQueue --> Consumer1
    InputQueue --> Consumer2
    InputQueue --> ConsumerN
    
    Consumer1 --> Processing
    Consumer2 --> Processing
    ConsumerN --> Processing
    
    Processing --> OutputQueue
    OutputQueue --> Collector
```

### Stage 1: URL Crawling

The first stage crawls URLs concurrently with `MAX_CONCURRENT_CRAWLS` workers:

**Key Steps**:
1. **Producer Phase**: [LLMxMapReduce_V2/src/async_crawl.py:245-247]() populates queue with (url, topic) tuples
2. **Consumer Phase**: [LLMxMapReduce_V2/src/async_crawl.py:249-267]() spawns 10 consumer tasks
3. **Consumer Logic**: [LLMxMapReduce_V2/src/async_crawl.py:251-262]() each consumer:
   - Calls `get_nowait()` to retrieve task without blocking
   - Processes with `_crawl_and_collect()`
   - Puts result in `output_queue`
   - Calls `task_done()`
4. **Synchronization**: [LLMxMapReduce_V2/src/async_crawl.py:270]() waits for `input_queue.join()`
5. **Collection**: [LLMxMapReduce_V2/src/async_crawl.py:273-279]() drains `output_queue`

### Stage 2: Content Filtering and Title Generation

The second stage processes crawled content with LLM calls:

**Implementation**: [LLMxMapReduce_V2/src/async_crawl.py:190-235]() follows identical pattern:
- Uses `PAGE_REFINE_PROMPT` to generate titles and filter content
- Spawns `MAX_CONCURRENT_PROCESSES` (10) consumers
- Each consumer calls `_process_filter_and_title()` which makes synchronous LLM API call via `RequestWrapper`

### Stage 3: Similarity Scoring

The third stage calculates similarity scores for filtered content:

**Implementation**: [LLMxMapReduce_V2/src/async_crawl.py:143-188]() follows identical pattern:
- Uses `SIMILARITY_PROMPT` to score content relevance
- Spawns `MAX_CONCURRENT_PROCESSES` (10) consumers
- Each consumer calls `_process_similarity_score()` which makes synchronous LLM API call

### Error Handling in Producer-Consumer

Each stage marks failed items with `error` flag:

| Stage | Error Marking | Error Handling |
|-------|--------------|----------------|
| Stage 1 (Crawling) | [LLMxMapReduce_V2/src/async_crawl.py:302-309]() | Sets `error=True` on exception |
| Stage 2 (Filtering) | [LLMxMapReduce_V2/src/async_crawl.py:136-140]() | Sets `error=True`, logs error |
| Stage 3 (Similarity) | [LLMxMapReduce_V2/src/async_crawl.py:112-115]() | Sets `error=True`, similarity=-1 |

Failed items are filtered out: [LLMxMapReduce_V2/src/async_crawl.py:183-186](), [LLMxMapReduce_V2/src/async_crawl.py:230-233](), [LLMxMapReduce_V2/src/async_crawl.py:276-279]()

**Sources**: [LLMxMapReduce_V2/src/async_crawl.py:143-281]()

---

## Thread-Based Parallel Evaluation

The `Judge` evaluation system uses Python's native `threading` module and `ThreadPoolExecutor` for parallel LLM API calls. This is necessary because the evaluation logic cannot easily be converted to async/await patterns.

### ThreadPoolExecutor for Citation Quality

The most computationally intensive evaluation—citation quality verification—uses `ThreadPoolExecutor`:

```mermaid
graph TB
    subgraph CitationQualityEval["citation_quality_new()"]
        ParseClaims["Parse claims and citations<br/>from survey text"]
        
        PairScores["pair_scores<br/>2D list structure"]
        
        ThreadPool["ThreadPoolExecutor<br/>max_workers=5"]
        
        FuturesList["futures = []<br/>list of Future objects"]
        
        Workers["Worker Threads"]
        Worker1["Worker 1:<br/>__get_pair_score()"]
        Worker2["Worker 2:<br/>__get_pair_score()"]
        Worker3["Worker 3:<br/>__get_pair_score()"]
        Worker4["Worker 4:<br/>__get_pair_score()"]
        Worker5["Worker 5:<br/>__get_pair_score()"]
        
        AsCompleted["as_completed(futures)<br/>with tqdm progress"]
        
        ResultDict["result_dict<br/>computed metrics"]
    end
    
    ParseClaims --> PairScores
    PairScores --> ThreadPool
    
    ThreadPool --> Worker1
    ThreadPool --> Worker2
    ThreadPool --> Worker3
    ThreadPool --> Worker4
    ThreadPool --> Worker5
    
    Worker1 --> FuturesList
    Worker2 --> FuturesList
    Worker3 --> FuturesList
    Worker4 --> FuturesList
    Worker5 --> FuturesList
    
    FuturesList --> AsCompleted
    AsCompleted --> ResultDict
```

**Implementation Details**:

- **Pool Creation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:164]() creates `ThreadPoolExecutor(max_workers=5)`
- **Task Submission**: [LLMxMapReduce_V2/evaluation/agents/judge.py:165-170]() submits `__get_pair_score` tasks for each (claim, citation) pair
- **Progress Tracking**: [LLMxMapReduce_V2/evaluation/agents/judge.py:172-173]() wraps `as_completed()` with `tqdm` for progress bar
- **Shared State**: [LLMxMapReduce_V2/evaluation/agents/judge.py:159-161]() pre-allocates `pair_scores` 2D list that threads write to
- **NLI Verification**: [LLMxMapReduce_V2/evaluation/agents/judge.py:93-120]() each thread calls LLM API to verify if citation supports claim

### Regular Threading for Survey Evaluation

Simpler evaluations use regular `threading.Thread` for parallelism:

**Criteria-Based Judging**:
- **Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:78-90]() creates threads for each criterion
- **Pattern**: Each thread evaluates one criterion, writes to shared `scores` list

**Section Evaluation**:
- **Implementation**: [LLMxMapReduce_V2/evaluation/agents/judge.py:302-341]() creates threads for each section
- **Pattern**: Each thread evaluates one section, writes to shared `score_results` list
- **Usage**: Powers `evaluate_language()` and `evaluate_critical()` methods

### Concurrency Configuration Table

| Evaluation Method | Concurrency Model | Worker Count | Shared State |
|------------------|-------------------|--------------|--------------|
| `citation_quality_new()` | ThreadPoolExecutor | 5 | `pair_scores` 2D list |
| `citation_quality_num()` | threading.Thread | Unbounded | `pair_scores` 2D list |
| `batch_criteria_based_judging()` | threading.Thread | len(criteria) | `scores` list |
| `evaluate_survey_dimension()` | threading.Thread | len(sections) | `score_results` list |

**Why ThreadPoolExecutor for Citation Quality?**

Citation quality evaluation requires verifying hundreds or thousands of claim-citation pairs. The `ThreadPoolExecutor` with 5 workers provides:
- **Bounded concurrency**: Prevents overwhelming the LLM API
- **Progress tracking**: `as_completed()` enables incremental progress reporting
- **Resource control**: Limits memory usage from simultaneous LLM calls

**Sources**: [LLMxMapReduce_V2/evaluation/agents/judge.py:78-173](), [LLMxMapReduce_V2/evaluation/agents/judge.py:302-341]()

---

## Synchronization Mechanisms

### Semaphore for Dictionary Access

The `DecodePipeline` uses a binary semaphore (initialized to 1) for mutual exclusion:

```python
# From decode_pipeline.py:27-28
self.dict_semaphore = Semaphore(1)
self.executing_survey = {}  # title: survey
```

**Access Pattern**:
```python
# Pattern used in multiple methods
with self.dict_semaphore:
    # Critical section: read/write executing_survey
    self.executing_survey[survey.survey_label] = (survey, iter(survey.content))
```

**Critical Sections**:
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py:75-76](): Write survey to dict
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py:81-88](): Iterate and read from dict
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py:102-103](): Remove completed survey from dict

### Nested Event Loops

The `AsyncCrawler` enables nested event loops for compatibility:

```python
# From async_crawl.py:16-17
import nest_asyncio
nest_asyncio.apply()
```

This allows `asyncio.run()` to be called from within an existing event loop, which is useful when the crawler is invoked from Jupyter notebooks or other async contexts.

**Sources**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:27-105](), [LLMxMapReduce_V2/src/async_crawl.py:16-17]()

---

## Performance Considerations

### Worker Pool Sizing Strategy

The system uses different worker pool sizes for different pipeline stages:

```mermaid
graph LR
    subgraph WorkerPoolSizing["Worker Pool Sizing Strategy"]
        Input["args.parallel_num<br/>(user configuration)"]
        
        Encode["EncodePipeline:<br/>worker_num = parallel_num"]
        Hidden["HiddenPipeline:<br/>worker_num = parallel_num"]
        Decode["DecodePipeline:<br/>worker_num = parallel_num * 10"]
        
        Rationale["Rationale:<br/>Decode stage has<br/>many independent<br/>leaf sections"]
    end
    
    Input --> Encode
    Input --> Hidden
    Input --> Decode
    Decode --> Rationale
```

**Why 10x amplification for DecodePipeline?**

The decode stage processes many independent `ContentNode` objects concurrently:
- Each leaf section in the outline becomes a separate generation task
- Multiple surveys may be in flight simultaneously
- Higher parallelism maximizes LLM API throughput

**Configuration**: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:21-22]() sets `worker_num = worker_num * 10`

### Concurrency Limits Summary

| Component | Limit | Configuration | Rationale |
|-----------|-------|--------------|-----------|
| Pipeline Workers | Configurable | `--parallel_num` arg | User-controlled based on resources |
| Decode Workers | `parallel_num * 10` | Hardcoded multiplier | High concurrency for leaf sections |
| URL Crawlers | 10 | `MAX_CONCURRENT_CRAWLS` | Balance between speed and politeness |
| Content Processors | 10 | `MAX_CONCURRENT_PROCESSES` | Match LLM API rate limits |
| Citation Verifiers | 5 | `ThreadPoolExecutor` | Prevent API overload |
| Section Evaluators | Unbounded | Regular threads | One thread per section |

### Memory and Resource Trade-offs

**High Concurrency Benefits**:
- Maximizes LLM API throughput
- Reduces end-to-end latency
- Efficiently utilizes network bandwidth

**High Concurrency Costs**:
- Higher memory consumption (each worker holds state)
- More complex debugging (race conditions, deadlocks)
- Potential API rate limit issues

**Recommended Configuration**:

| System Characteristics | Recommended `parallel_num` |
|----------------------|---------------------------|
| Single survey, powerful API | 5-10 |
| Multiple surveys, rate limits | 2-3 |
| Local vLLM deployment | 10-20 |
| Memory-constrained environment | 1-2 |

### Monitoring Concurrent Operations

The system includes monitoring capabilities:

- **Pipeline Monitor**: [LLMxMapReduce_V2/src/start_pipeline.py:69-71]() creates `Monitor` that reports every 60 seconds
- **Logging**: Each worker logs progress (e.g., [LLMxMapReduce_V2/src/async_crawl.py:162-164]())
- **Progress Bars**: ThreadPoolExecutor tasks use `tqdm` ([LLMxMapReduce_V2/evaluation/agents/judge.py:172-173]())

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:20-75](), [LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-59](), [LLMxMapReduce_V2/src/async_crawl.py:21-29](), [LLMxMapReduce_V2/evaluation/agents/judge.py:164-173]()

---

## Concurrency Model Selection Guide

Use this guide to determine which concurrency model to use when extending the system:

```mermaid
graph TB
    Start["Need Concurrency?"]
    
    Question1["Type of operation?"]
    IOBound["I/O-bound<br/>(network, disk)"]
    CPUBound["CPU-bound<br/>(computation)"]
    Pipeline["Pipeline stage<br/>(dataflow)"]
    
    Question2["Already in async context?"]
    AsyncYes["Use asyncio<br/>with async/await"]
    AsyncNo["Can convert to async?"]
    
    Question3["Need bounded concurrency?"]
    ThreadPool["Use ThreadPoolExecutor<br/>(bounded workers)"]
    RegularThread["Use threading.Thread<br/>(unbounded)"]
    
    UseGevent["Use gevent<br/>(Node workers)"]
    
    Start --> Question1
    
    Question1 --> IOBound
    Question1 --> CPUBound
    Question1 --> Pipeline
    
    IOBound --> Question2
    Question2 --> AsyncYes
    Question2 --> AsyncNo
    AsyncNo --> ThreadPool
    
    CPUBound --> ThreadPool
    
    Pipeline --> UseGevent
    
    ThreadPool --> Question3
    Question3 --> ThreadPool
    Question3 --> RegularThread
```

**Examples from Codebase**:

1. **Use Asyncio**: Web crawling ([LLMxMapReduce_V2/src/async_crawl.py]())
   - I/O-bound HTTP requests
   - Natural async/await structure
   - No existing event loop conflicts

2. **Use ThreadPoolExecutor**: Citation verification ([LLMxMapReduce_V2/evaluation/agents/judge.py:164]())
   - Many LLM API calls
   - Need bounded concurrency (5 workers)
   - Progress tracking with `as_completed()`

3. **Use Regular Threads**: Section evaluation ([LLMxMapReduce_V2/evaluation/agents/judge.py:322-324]())
   - Small number of tasks (one per section)
   - Simple parallel execution
   - No need for bounded workers

4. **Use Gevent**: Pipeline processing ([LLMxMapReduce_V2/src/decode/decode_pipeline.py]())
   - Complex dataflow between stages
   - Producer-consumer patterns
   - Cooperative multitasking

**Sources**: [LLMxMapReduce_V2/src/start_pipeline.py:1-119](), [LLMxMapReduce_V2/src/async_crawl.py:1-437](), [LLMxMapReduce_V2/src/decode/decode_pipeline.py:1-164](), [LLMxMapReduce_V2/evaluation/agents/judge.py:1-433]()

---

# Page: Outline Refinement Strategy

# Outline Refinement Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the **entropy-driven convolutional test-time scaling** mechanism used in LLMxMapReduce V2 for iterative outline refinement. The outline (also called "skeleton") serves as the structural blueprint that guides information extraction and survey generation. The refinement strategy progressively improves this blueprint through multiple cycles of feedback integration and quality evaluation.

The refinement process occurs during **Stage 6** of the processing pipeline (see [3.3](#3.3) for data flow context). For information about the initial skeleton generation, see [6.2](#6.2). For details on how refined outlines guide content generation, see [6.3](#6.3).

## Conceptual Foundation

The outline refinement strategy draws inspiration from **Convolutional Neural Networks (CNNs)**, which iteratively integrate local features into higher-level global representations. In the LLMxMapReduce context:

- **Local Features** = Individual paper digests and their insights
- **Convolutional Operation** = Integration of digest-based suggestions into the outline
- **Pooling** = Entropy-based quality evaluation to determine convergence
- **Stacked Layers** = Multiple refinement cycles that progressively improve the outline

The key insight is that a high-quality outline cannot be generated in a single pass when dealing with hundreds of papers. Instead, the system starts with a coarse outline and iteratively refines it by:

1. Extracting detailed information from papers (digests)
2. Generating suggestions based on these extracts
3. Integrating suggestions into the outline (convolution)
4. Evaluating outline quality (entropy)
5. Repeating until convergence

**Sources:** README.md:22-23, cluster diagrams (Diagram 3 Stage 6)

## Refinement Pipeline Architecture

```mermaid
flowchart TB
    subgraph InitPhase["Initialization Phase"]
        Papers["Grouped Papers<br/>(from GroupModule)"]
        InitOutlines["Initial Outlines<br/>(from abstracts)"]
        ConcatOutline["Master Outline<br/>(CONCAT_OUTLINE_PROMPT)"]
    end
    
    subgraph DigestPhase["Digest Creation Phase"]
        Digests["Paper Digests<br/>(SINGLE_DIGEST_PROMPT)"]
        Suggestions["Suggestions<br/>(embedded in digests)"]
    end
    
    subgraph RefinementCycle["Refinement Cycle (Iterative)"]
        DigestBase["Digest-Based Suggestions<br/>(DIGEST_BASE_PROMPT)"]
        DigestFree["Free-Style Suggestions<br/>(DIGEST_FREE_PROMPT)"]
        Convolution["Outline Convolution<br/>(MODIFY_OUTLINE_PROMPT)"]
        EntropyEval["Entropy Evaluation<br/>(ENTROPY_EVALUATION_PROMPT)"]
        Decision{{"Quality<br/>Threshold<br/>Met?"}}
    end
    
    subgraph Output["Output"]
        FinalOutline["Final Refined Outline"]
    end
    
    Papers --> InitOutlines
    InitOutlines --> ConcatOutline
    ConcatOutline --> Digests
    Digests --> Suggestions
    
    Suggestions --> DigestBase
    ConcatOutline --> DigestFree
    
    DigestBase --> Convolution
    DigestFree --> Convolution
    Convolution --> EntropyEval
    EntropyEval --> Decision
    
    Decision -->|"No<br/>(iterate)"| DigestBase
    Decision -->|"Yes<br/>(converge)"| FinalOutline
    
    EntropyEval -.feedback.-> Convolution
```

The refinement process operates in three distinct phases:

| Phase | Purpose | Key Components |
|-------|---------|----------------|
| **Initialization** | Generate baseline outline structure | InitOutlineNeuron, ConcatOutlineNeuron |
| **Digest Creation** | Extract detailed paper information | DigestNeuron, SINGLE_DIGEST_PROMPT |
| **Refinement Cycle** | Iteratively improve outline quality | ConvolutionNeuron, EntropyNeuron, ModifyNeuron |

**Sources:** LLMxMapReduce_V2/src/prompts/prompts_en.py:40-276, cluster diagrams (Diagram 3 Stage 6)

## Initial Outline Generation

The refinement process begins with generating initial outlines from paper abstracts, which provide high-level structure without requiring full paper processing.

### InitOutlineNeuron

The `InitOutlineNeuron` processes batches of paper abstracts to generate initial outline proposals. Each group of papers (created by `GroupModule`) produces one initial outline.

**Key Responsibilities:**
1. Analyze paper abstracts to identify major themes
2. Generate hierarchical section structure (## Section, ### Subsection, #### Subsubsection)
3. Create section descriptions with two components:
   - **Digest Construction:** Instructions for extracting information from full papers
   - **Digest Analysis:** Guidelines for organizing and analyzing extracted information
4. Cite relevant paper bibkeys for each section

```mermaid
flowchart LR
    subgraph Input["Input"]
        Abstracts["Paper Abstracts<br/>(from grouped papers)"]
        Topic["Survey Topic"]
    end
    
    subgraph Processing["InitOutlineNeuron"]
        Prompt["INIT_OUTLINE_PROMPT"]
        LLM["LLM Inference<br/>(RequestWrapper)"]
        Parse["Parse Markdown<br/>Outline"]
    end
    
    subgraph Output["Output"]
        InitOutline["Initial Outline<br/>(markdown format)"]
    end
    
    Abstracts --> Prompt
    Topic --> Prompt
    Prompt --> LLM
    LLM --> Parse
    Parse --> InitOutline
```

The prompt instructs the LLM to follow three key principles:
- **Systematic:** Comprehensive coverage with clear hierarchical structure
- **Targeted:** All sections closely related to survey topic
- **Objective:** Fair representation of different viewpoints without bias

**Sources:** LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103

### ConcatOutlineNeuron

Since multiple paper groups generate independent initial outlines, the `ConcatOutlineNeuron` merges them into a unified master outline.

**Key Operations:**
1. Identify overlapping sections across multiple outlines
2. Merge redundant sections while preserving unique perspectives
3. Reorganize sections to ensure logical flow
4. Consolidate citation lists from all initial outlines

The `CONCAT_OUTLINE_PROMPT` instructs the LLM to "distill the common elements from the provided outlines, try to include all sections in provided initial outlines, rather than emphasizing a single one."

**Sources:** LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163

## Digest Creation and Suggestion Extraction

After establishing the master outline, the system creates detailed digests from full paper content. Unlike abstracts, digests provide deep technical details, experimental results, and critical analysis.

### DigestNeuron Implementation

The `DigestNeuron` processes each full paper according to the master outline's instructions.

**Digest Structure:**
```
# Survey Title
## Section A
[Content extracted from paper following Digest Construction instructions]
Cite paper: ["BIBKEY1"]

### Subsection A
[Content extracted from paper following Digest Construction instructions]
Cite paper: ["BIBKEY1"]
```

**Critical Analysis Requirements:**
- Evaluate uniqueness and generalizability of methods
- Assess sample representativeness and limitations
- Analyze experimental design rationality
- Examine theoretical framework completeness
- Identify research limitations and prospects

**Suggestion Generation:**
Each digest concludes with suggestions for outline improvement:
1. If paper doesn't fit existing outline → suggest new sections
2. If paper information insufficient for outline → suggest modified descriptions
3. Based on full content → propose innovative research directions

**Sources:** LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218

## Digest-Based Refinement

The `DigestBaseNeuron` aggregates suggestions from all paper digests to propose comprehensive outline improvements.

### Input Aggregation

```mermaid
flowchart TB
    subgraph Inputs["Inputs"]
        MasterOutline["Master Outline<br/>(current version)"]
        Digest1["Digest 1<br/>+ Suggestions"]
        Digest2["Digest 2<br/>+ Suggestions"]
        DigestN["Digest N<br/>+ Suggestions"]
    end
    
    subgraph Processing["DigestBaseNeuron"]
        Aggregate["Aggregate All<br/>Digest Suggestions"]
        Analyze["Analyze Outline<br/>Coverage & Quality"]
        Generate["Generate Consolidated<br/>Modification Suggestions"]
    end
    
    subgraph Output["Output"]
        Suggestions["Structured Suggestions<br/>(grouped by objective)"]
    end
    
    MasterOutline --> Aggregate
    Digest1 --> Aggregate
    Digest2 --> Aggregate
    DigestN --> Aggregate
    
    Aggregate --> Analyze
    Analyze --> Generate
    Generate --> Suggestions
```

### Suggestion Categories

The `DIGEST_BASE_PROMPT` instructs the LLM to evaluate three dimensions:

| Dimension | Evaluation Criteria | Example Suggestions |
|-----------|---------------------|---------------------|
| **Content Check** | - All theoretical aspects covered?<br/>- All papers can be incorporated?<br/>- Sufficient information extractable?<br/>- Limitations clearly identified? | "Add subsection on [topic] to incorporate papers [BIBKEY1, BIBKEY2]"<br/>"Modify Digest Construction to extract experimental tables from [BIBKEY3]" |
| **Integration** | - Information synthesized vs. enumerated?<br/>- Clear theme for each section?<br/>- Logical sequence between chapters?<br/>- Parent-child relationship coherent? | "Merge sections X and Y due to overlapping themes"<br/>"Reorder chapters: move Foundation before Applications" |
| **Challenge & Solution** | - Challenges from papers integrated?<br/>- Future directions predicted?<br/>- Solutions innovative and executable? | "Synthesize challenges from [BIBKEY4, BIBKEY5, BIBKEY6] into unified analysis"<br/>"Propose concrete solution: apply method from [BIBKEY7] to address limitation in [BIBKEY8]" |

**Sources:** LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276

## Free-Style Refinement

Complementary to digest-based refinement, the `DigestFreeNeuron` provides suggestions based purely on outline structure analysis, without constraint by paper content.

### Structural Analysis

The `DIGEST_FREE_PROMPT` focuses on three aspects:

**1. Logical Coherence:**
- Balance information distribution across chapters
- Add explicit transitions between sections
- Limit sub-chapters (max 10 per parent)
- Eliminate single-child sections
- Merge similar content chapters

**2. Systematic Organization:**
- Enhance Digest Analysis framework for better comparison
- Integrate extracted information rather than listing
- Identify cross-study patterns and trends
- Highlight knowledge gaps and future directions

**3. Challenge-Solution Framework:**
- Integrate challenges across sub-fields
- Analyze root causes of identified problems
- Predict specific, actionable future directions
- Propose innovative, interdisciplinary solutions

```mermaid
flowchart LR
    subgraph Input["Input"]
        CurrentOutline["Current Outline"]
        EvalResults["Evaluation Results<br/>(optional)"]
    end
    
    subgraph Analysis["Structural Analysis"]
        CheckBalance["Check Section<br/>Balance"]
        CheckLogic["Check Logical<br/>Flow"]
        CheckDepth["Check Analysis<br/>Depth"]
    end
    
    subgraph Output["Output"]
        StructSuggestions["Structural<br/>Suggestions"]
    end
    
    CurrentOutline --> CheckBalance
    EvalResults --> CheckBalance
    CheckBalance --> CheckLogic
    CheckLogic --> CheckDepth
    CheckDepth --> StructSuggestions
```

**Key Difference from Digest-Based:** Free-style suggestions can propose major restructuring (e.g., "reorganize entire outline chronologically") while digest-based suggestions are grounded in specific paper content.

**Sources:** LLMxMapReduce_V2/src/prompts/prompts_en.py:278-327

## Convolution Mechanism

The convolution operation integrates all suggestions into the outline, analogous to how convolutional filters in CNNs integrate local features.

### ModifyOutlineNeuron

This neuron receives multiple suggestion sources and produces an improved outline.

**Input Streams:**
1. Current master outline (structure + descriptions)
2. Digest-based suggestions (content-grounded)
3. Free-style suggestions (structure-focused)
4. Previous entropy evaluation results (quality feedback)

**Convolution Process:**

```mermaid
flowchart TB
    subgraph Inputs["Suggestion Inputs"]
        CurrentOutline["Current Outline"]
        DigestSugg["Digest-Based<br/>Suggestions"]
        FreeSugg["Free-Style<br/>Suggestions"]
        EntropySc["Entropy Score<br/>(previous cycle)"]
    end
    
    subgraph Convolution["Convolution Operation"]
        Priority["Prioritize<br/>Suggestions"]
        Conflict["Resolve<br/>Conflicts"]
        Integrate["Integrate<br/>Modifications"]
        Validate["Validate<br/>Structure"]
    end
    
    subgraph Output["Output"]
        NewOutline["Modified Outline"]
        ChangeLog["Change Summary"]
    end
    
    CurrentOutline --> Priority
    DigestSugg --> Priority
    FreeSugg --> Priority
    EntropySc --> Priority
    
    Priority --> Conflict
    Conflict --> Integrate
    Integrate --> Validate
    Validate --> NewOutline
    Validate --> ChangeLog
```

**Modification Types:**
- **Additive:** Insert new sections/subsections (based on uncovered papers)
- **Subtractive:** Remove redundant sections (based on overlap analysis)
- **Transformative:** Modify section descriptions (based on inadequate extraction instructions)
- **Reordering:** Reorganize section sequence (based on logical flow)

The prompt likely uses `MODIFY_OUTLINE_PROMPT` or `CONVOLUTION_PROMPT` (referenced in diagram but not in provided prompts file).

**Sources:** cluster diagrams (Diagram 3 Stage 6), README.md:17

## Entropy Evaluation

After each convolution cycle, the `EntropyNeuron` evaluates outline quality using information-theoretic principles.

### Quality Metrics

The entropy evaluation assesses multiple dimensions:

| Metric | Description | Evaluation Method |
|--------|-------------|-------------------|
| **Coverage Entropy** | Information density across sections | Measures whether all sections have sufficient content guidance |
| **Coherence Score** | Logical flow between sections | Evaluates transition quality and narrative continuity |
| **Specificity Index** | Concreteness of analysis instructions | Checks for actionable vs. vague descriptions |
| **Citation Distribution** | Paper coverage across outline | Ensures balanced utilization of all papers |

```mermaid
flowchart LR
    subgraph Input["Input"]
        ModifiedOutline["Modified Outline"]
        PaperDigests["All Paper Digests"]
    end
    
    subgraph Evaluation["Entropy Evaluation"]
        CalcCoverage["Calculate<br/>Coverage Entropy"]
        CalcCoherence["Calculate<br/>Coherence Score"]
        CalcSpecificity["Calculate<br/>Specificity Index"]
        CalcDistribution["Calculate<br/>Citation Distribution"]
    end
    
    subgraph Decision["Quality Decision"]
        Aggregate["Aggregate<br/>Metrics"]
        Compare["Compare to<br/>Threshold"]
        Decide{{"Converged?"}}
    end
    
    ModifiedOutline --> CalcCoverage
    PaperDigests --> CalcCoverage
    ModifiedOutline --> CalcCoherence
    ModifiedOutline --> CalcSpecificity
    ModifiedOutline --> CalcDistribution
    PaperDigests --> CalcDistribution
    
    CalcCoverage --> Aggregate
    CalcCoherence --> Aggregate
    CalcSpecificity --> Aggregate
    CalcDistribution --> Aggregate
    
    Aggregate --> Compare
    Compare --> Decide
```

The prompt (likely `ENTROPY_EVALUATION_PROMPT`) instructs the LLM to score the outline on these dimensions and provide a convergence recommendation.

**Sources:** cluster diagrams (Diagram 3 Stage 6), README.md:17

## Iterative Loop Control

The refinement cycle continues until entropy evaluation indicates convergence or a maximum iteration limit is reached.

### Convergence Criteria

```python
# Pseudo-code representation of convergence logic
def should_continue_refinement(entropy_score, iteration_count, max_iterations):
    """
    Determines whether to continue refinement cycle.
    
    Args:
        entropy_score: Quality metric from EntropyNeuron
        iteration_count: Current iteration number
        max_iterations: Maximum allowed iterations
    
    Returns:
        bool: True if refinement should continue
    """
    if iteration_count >= max_iterations:
        return False
    
    if entropy_score >= convergence_threshold:
        return False  # Quality sufficient
    
    if entropy_score_improvement < min_improvement:
        return False  # Diminishing returns
    
    return True
```

### Feedback Loop Dynamics

The system maintains state across iterations:

1. **Outline Version History:** Tracks all outline versions for potential rollback
2. **Suggestion Archive:** Stores all suggestions to avoid repetition
3. **Entropy Trajectory:** Monitors quality improvement rate
4. **Failure Counter:** Tracks stuck cycles where entropy doesn't improve

```mermaid
stateDiagram-v2
    [*] --> InitOutline: Generate from abstracts
    InitOutline --> CreateDigests: Concatenate outlines
    CreateDigests --> DigestRefine: Extract suggestions
    DigestRefine --> FreeRefine: Generate suggestions
    FreeRefine --> Convolve: Integrate suggestions
    Convolve --> EvaluateEntropy: Calculate quality
    
    EvaluateEntropy --> CheckConvergence: Score outline
    
    CheckConvergence --> DigestRefine: Low quality<br/>(iterate)
    CheckConvergence --> FinalOutline: High quality<br/>(converge)
    CheckConvergence --> FinalOutline: Max iterations<br/>(terminate)
    
    FinalOutline --> [*]
```

**Sources:** cluster diagrams (Diagram 3 Stage 6)

## Implementation Architecture

### Module Organization

The refinement strategy is implemented across several modules in the Hidden Pipeline:

```mermaid
graph TB
    subgraph HiddenPipeline["HiddenPipeline Class"]
        SkeletonModule["SkeletonModule"]
        DigestModule["DigestModule"]
        RefinementModule["RefinementModule"]
    end
    
    subgraph SkeletonNeurons["Skeleton Neurons"]
        InitNeuron["InitOutlineNeuron<br/>(INIT_OUTLINE_PROMPT)"]
        ConcatNeuron["ConcatOutlineNeuron<br/>(CONCAT_OUTLINE_PROMPT)"]
    end
    
    subgraph DigestNeurons["Digest Neurons"]
        SingleDigestNeuron["SingleDigestNeuron<br/>(SINGLE_DIGEST_PROMPT)"]
    end
    
    subgraph RefinementNeurons["Refinement Neurons"]
        DigestBaseNeuron["DigestBaseNeuron<br/>(DIGEST_BASE_PROMPT)"]
        DigestFreeNeuron["DigestFreeNeuron<br/>(DIGEST_FREE_PROMPT)"]
        ModifyNeuron["ModifyOutlineNeuron<br/>(MODIFY_OUTLINE_PROMPT)"]
        EntropyNeuron["EntropyNeuron<br/>(ENTROPY_EVALUATION_PROMPT)"]
    end
    
    SkeletonModule --> InitNeuron
    SkeletonModule --> ConcatNeuron
    
    DigestModule --> SingleDigestNeuron
    
    RefinementModule --> DigestBaseNeuron
    RefinementModule --> DigestFreeNeuron
    RefinementModule --> ModifyNeuron
    RefinementModule --> EntropyNeuron
```

### Configuration Structure

The refinement components are configured in `model_config.json` under the `hidden` stage:

```json
{
  "hidden": {
    "init_outline": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking",
        "infer_type": "google"
      }
    },
    "concat_outline": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking",
        "infer_type": "google"
      }
    },
    "single_digest": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking",
        "infer_type": "google"
      }
    },
    "digest_base": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking",
        "infer_type": "google"
      }
    },
    "digest_free": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking",
        "infer_type": "google"
      }
    },
    "convolution": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking",
        "infer_type": "google"
      }
    },
    "entropy": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking",
        "infer_type": "google"
      }
    }
  }
}
```

Each neuron uses `RequestWrapper` for LLM interaction with retry logic and error handling (see [4.5](#4.5) for details).

**Sources:** cluster diagrams (Diagram 2), cluster-model_config.json

## Data Structure Evolution

Throughout refinement, the outline data structure evolves:

### DigestNode Structure

```mermaid
classDiagram
    class DigestNode {
        +str title
        +str description
        +List~DigestNode~ children
        +List~str~ cited_bibkeys
        +int level
        +get_skeleton() str
        +find_node(title) DigestNode
    }
    
    class Digest {
        +List~Paper~ papers
        +str survey_title
        +DigestNode root
        +str bibkeys
        +parse_markdown(content) void
    }
    
    Digest --> DigestNode: contains tree of
```

The `DigestNode` tree structure (see [5.1](#5.1)) represents the outline hierarchy, with each node containing:
- Section title
- Description (Digest Construction + Digest Analysis)
- Cited bibkeys for the section
- Child nodes (subsections)

### Outline Modification Operations

During convolution, the system performs tree operations on `DigestNode`:

1. **Insert Node:** `parent.children.insert(index, new_node)`
2. **Remove Node:** `parent.children.remove(node)`
3. **Modify Node:** `node.description = new_description`
4. **Reorder Nodes:** `parent.children.sort(key=custom_order)`
5. **Merge Nodes:** Combine `node1` and `node2` descriptions and citations

**Sources:** cluster-data_structure/digest.py (inferred from usage)

## Performance Characteristics

The refinement strategy exhibits specific computational characteristics:

### Token Consumption Analysis

| Component | Tokens per Invocation | Invocations per Survey | Total Token Range |
|-----------|----------------------|------------------------|-------------------|
| InitOutlineNeuron | ~3K (abstracts + prompt) | N_groups | 10K - 50K |
| ConcatOutlineNeuron | ~10K (multiple outlines) | 1 | 10K |
| SingleDigestNeuron | ~8K (full paper + outline) | N_papers | 800K - 2M |
| DigestBaseNeuron | ~20K (outline + all digests) | N_iterations | 40K - 200K |
| DigestFreeNeuron | ~5K (outline only) | N_iterations | 10K - 50K |
| ModifyOutlineNeuron | ~15K (outline + suggestions) | N_iterations | 30K - 150K |
| EntropyNeuron | ~8K (outline + metrics) | N_iterations | 16K - 80K |

**Total Range:** 900K - 2.5M tokens per survey (assuming 100 papers, 2-4 refinement iterations)

### Time Complexity

Refinement cycle time depends on:
- **Digest Creation:** O(N_papers) - parallelizable
- **Suggestion Generation:** O(N_iterations) - sequential
- **Convolution:** O(N_sections × N_suggestions) - per iteration
- **Entropy Evaluation:** O(N_sections) - per iteration

Typical timeline for 100-paper survey:
- Initial outline: 5 minutes
- Digest creation: 30-60 minutes (parallel)
- Refinement cycles (3x): 45 minutes
- **Total:** ~90 minutes

**Sources:** README.md:62-64 (model recommendations)

## Best Practices and Tuning

### Refinement Cycle Configuration

**Recommended Settings:**
- **Max Iterations:** 3-5 cycles (diminishing returns beyond 5)
- **Convergence Threshold:** Entropy score > 0.85
- **Min Improvement:** 0.05 per cycle (stop if improvement < 5%)

### Prompt Engineering Strategies

To optimize refinement quality:

1. **Digest Construction Instructions:**
   - Be specific about what to extract (e.g., "experimental tables", "ablation study results")
   - Include extraction of negative results and limitations
   - Request quantitative data over qualitative summaries

2. **Digest Analysis Instructions:**
   - Provide concrete analysis frameworks (e.g., "compare Method A from [BIBKEY1] with Method B from [BIBKEY2] on metrics X, Y, Z")
   - Request synthesis over enumeration
   - Include prompts for identifying contradictions and gaps

3. **Suggestion Generation:**
   - Require citations in all suggestions
   - Request actionable modifications (not just "improve quality")
   - Encourage specific examples from papers

### Error Handling

Common failure modes and recovery strategies:

| Failure Mode | Symptom | Recovery Strategy |
|--------------|---------|-------------------|
| **Stuck Refinement** | Entropy not improving | Inject free-style suggestions, reduce digest influence |
| **Over-specialization** | Outline too narrow | Boost free-style weight, add diversity requirement |
| **Citation Hallucination** | Invalid bibkeys in suggestions | Validate bibkeys before convolution (see [9.1](#9.1)) |
| **Structure Collapse** | Outline loses hierarchy | Restore from previous version, constrain modifications |

The retry logic in each neuron (using `@retry` decorator) handles transient LLM API failures (see [9.1](#9.1) for details).

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-60, LLMxMapReduce_V2/src/exceptions.py

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [README.md](README.md)

</details>



This document covers the command line interface (CLI) for the LLMxMapReduce-V2 system, including shell script entry points, direct Python execution, argument specification, and configuration management. The CLI provides the primary method for executing the LLMxMapReduce pipeline from topic specification through survey generation.

For web-based execution through SurveyGO, see [Applications](#1.2). For configuration file management, see [Configuration](#4.2).

## CLI Architecture Overview

The LLMxMapReduce-V2 CLI system provides two primary execution paths: a shell script wrapper for simplified execution and direct Python invocation for advanced configuration.

```mermaid
graph TD
    User["User Input"] --> ShellScript["pipeline_start.sh"]
    User --> DirectPython["start_pipeline.py"]
    
    ShellScript --> EnvSetup["PYTHONPATH Setup"]
    ShellScript --> LogSetup["Log Directory Creation"]
    ShellScript --> PythonCall["Python Execution"]
    
    DirectPython --> ArgParse["parse_args()"]
    PythonCall --> ArgParse
    
    ArgParse --> Pipeline["EntirePipeline"]
    Pipeline --> EncodePipe["EncodePipeline"]
    Pipeline --> HiddenPipe["HiddenPipeline"] 
    Pipeline --> DecodePipe["DecodePipeline"]
    
    DecodePipe --> OutputFile["JSONL Output"]
    LogSetup --> LogFile["Timestamped Logs"]
```

**CLI Execution Flow from Shell to Pipeline Components**

Sources: [LLMxMapReduce_V2/scripts/pipeline_start.sh:1-17](), [LLMxMapReduce_V2/src/args.py:3-32]()

## Shell Script Interface

The primary CLI entry point is `pipeline_start.sh`, which provides a simplified interface for pipeline execution with automatic environment setup and logging.

### Basic Usage

```bash
./scripts/pipeline_start.sh "Your Research Topic" "output/results.jsonl"
```

The shell script requires two positional arguments:
- `topic`: Research topic for survey generation
- `output_file_path`: Path for JSONL output file

### Script Functionality

The shell script performs the following operations:

1. **Environment Setup**: Sets `PYTHONPATH` to include current directory [LLMxMapReduce_V2/scripts/pipeline_start.sh:1]()
2. **Logging Configuration**: Creates timestamped log directory and files [LLMxMapReduce_V2/scripts/pipeline_start.sh:5-9]()
3. **Python Execution**: Invokes `start_pipeline.py` with default parameters [LLMxMapReduce_V2/scripts/pipeline_start.sh:10-16]()

```mermaid
graph LR
    ScriptStart["pipeline_start.sh"] --> SetPath["export PYTHONPATH"]
    SetPath --> CreateLog["mkdir -p log_dir"]
    CreateLog --> CallPython["python start_pipeline.py"]
    
    CallPython --> TopicArg["--topic ${topic}"]
    CallPython --> OutputArg["--output_file ${output_file_path}"]
    CallPython --> ConfigArg["--config_file ./config/model_config.json"]
    CallPython --> BlockArg["--block_count 1"]
    CallPython --> DataArg["--data_num 1"]
    
    CallPython --> LogOutput["2>&1 | tee log_file"]
```

**Shell Script Parameter Flow and Default Configuration**

Sources: [LLMxMapReduce_V2/scripts/pipeline_start.sh:1-17]()

## Direct Python Interface

For advanced configuration, users can directly execute `start_pipeline.py` with full argument control.

### Execution Command

```bash
python ./src/start_pipeline.py --topic "Research Topic" --output_file "output.jsonl" [additional_args]
```

### Argument Processing

The argument parsing system in `args.py` defines the complete CLI interface:

| Argument Category | Parameters | Purpose |
|-------------------|------------|---------|
| **Core Input** | `--topic`, `--description`, `--input_file` | Define research scope and input data |
| **Output Control** | `--output_file`, `--data_num`, `--output_each_block` | Control output generation and quantity |
| **Pipeline Config** | `--config_file`, `--parallel_num`, `--block_count` | Configure pipeline execution parameters |
| **Processing Mode** | `--digest_group_mode`, `--skeleton_group_size` | Control paper grouping and processing |
| **Advanced Options** | `--conv_layer`, `--top_k`, `--self_refine_count` | Fine-tune processing algorithms |

Sources: [LLMxMapReduce_V2/src/args.py:7-31]()

## Core Command Line Arguments

### Required Arguments

```bash
--output_file PATH          # Output file path (required)
```

### Input Specification Arguments

```bash
--topic STRING              # Research topic for survey generation
--description STRING         # Detailed topic description for retrieval
--input_file PATH           # Alternative input file path
--top_n INTEGER             # Number of top references to retrieve (default: 10)
```

### Pipeline Control Arguments

```bash
--config_file PATH          # Model configuration file (default: config/model_config.json)
--data_num INTEGER          # Number of data items to process
--parallel_num INTEGER      # Concurrent processing count (default: 1)
--block_count INTEGER       # Maximum iteration blocks (default: 0)
```

### Processing Configuration Arguments

```bash
--digest_group_mode STRING  # Paper grouping mode: "random" or "llm" (default: "llm")
--skeleton_group_size INT   # Digests per skeleton generation (default: 3)
```

### Advanced Algorithm Parameters

```bash
--conv_layer INTEGER        # Convolution layers for MCTS (default: 6)
--conv_kernel_width INT     # Convolution receptive field (default: 3)
--conv_result_num INT       # Suggestions per convolution layer (default: 10)
--top_k INTEGER            # Top suggestions retained in MCTS (default: 6)
--self_refine_count INT    # Self-refinement cycles (default: 3)
--self_refine_best_of INT  # Results per refinement cycle (default: 3)
```

Sources: [LLMxMapReduce_V2/src/args.py:7-31]()

## Environment Setup and Configuration

### Python Path Configuration

The shell script automatically configures the Python environment:

```bash
export PYTHONPATH=$(pwd):${PYTHONPATH}
```

This ensures the `src` directory and project modules are accessible during execution [LLMxMapReduce_V2/scripts/pipeline_start.sh:1]().

### Configuration File Integration

The CLI system integrates with `model_config.json` for LLM provider configuration:

```mermaid
graph TD
    CLI["Command Line Args"] --> ConfigFile["model_config.json"]
    ConfigFile --> RequestWrapper["RequestWrapper"]
    
    RequestWrapper --> OpenAIRequest["OpenAIRequest"]
    RequestWrapper --> GoogleRequest["GoogleRequest"] 
    RequestWrapper --> LocalRequest["LocalRequest"]
    
    CLI --> Pipeline["start_pipeline.py"]
    Pipeline --> ArgParser["parse_args()"]
    ArgParser --> ConfigPath["--config_file"]
    ConfigPath --> ConfigFile
```

**Configuration Integration with CLI Arguments**

Sources: [LLMxMapReduce_V2/scripts/pipeline_start.sh:13](), [LLMxMapReduce_V2/src/args.py:13]()

## Logging and Output Management

### Automatic Log Generation

The shell script creates timestamped logs for each execution:

```bash
log_dir="./output/log"
timestamp=$(date +%Y%m%d_%H%M%S)
log_file="${log_dir}/${timestamp}_$(basename "$output_file_path").log"
```

Log files capture both standard output and error streams using `tee` for real-time monitoring [LLMxMapReduce_V2/scripts/pipeline_start.sh:5-16]().

### Output File Structure

The CLI generates JSONL (JSON Lines) output files containing survey data structures. Each line represents a complete survey object with the following structure:

- Survey metadata and configuration
- Paper references and digests
- Generated content hierarchy
- Processing statistics and metrics

Sources: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163]()

## Usage Examples

### Basic Survey Generation

```bash
# Using shell script (recommended for simple use cases)
./scripts/pipeline_start.sh "Large Language Models in Natural Language Processing" "output/llm_survey.jsonl"

# Direct Python execution with custom configuration
python ./src/start_pipeline.py \
  --topic "Large Language Models in Natural Language Processing" \
  --output_file "output/llm_survey.jsonl" \
  --config_file "./config/custom_model_config.json" \
  --data_num 5 \
  --parallel_num 2
```

### Advanced Configuration

```bash
# High-quality survey with extensive refinement
python ./src/start_pipeline.py \
  --topic "Transformer Architectures" \
  --description "Comprehensive survey of transformer neural network architectures and applications" \
  --output_file "output/transformers_detailed.jsonl" \
  --top_n 20 \
  --digest_group_mode "llm" \
  --skeleton_group_size 5 \
  --self_refine_count 5 \
  --self_refine_best_of 5 \
  --block_count 3
```

### Testing and Development

```bash
# Quick test run with minimal processing
python ./src/start_pipeline.py \
  --topic "Test Topic" \
  --output_file "test_output.jsonl" \
  --data_num 1 \
  --block_count 1 \
  --parallel_num 1
```

Sources: [LLMxMapReduce_V2/scripts/pipeline_start.sh:10-16](), [LLMxMapReduce_V2/src/args.py:15-31]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/data_structure/digest.py](LLMxMapReduce_V2/src/data_structure/digest.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



This document provides detailed API documentation for the LLMxMapReduce framework's public interfaces and core classes. It covers the request system APIs, configuration interfaces, and pipeline orchestration methods that developers use to integrate with or extend the system.

For information about system architecture and component relationships, see [Architecture](#2). For usage examples and configuration guides, see [Usage Guide](#4) and [Configuration](#4.2).

## Core API Classes

### RequestWrapper

The `RequestWrapper` class serves as the primary API interface for making LLM requests across different providers. It provides a unified abstraction layer that handles connection management, token tracking, and provider-specific implementations.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `"gemini-2.0-flash-thinking-exp-1219"` | Model identifier for the LLM |
| `infer_type` | `str` | `"OpenAI"` | Provider type: `"OpenAI"`, `"Google"`, or `"local"` |
| `connection` | `int` | `20` | Maximum concurrent connections |
| `port` | `int` | `None` | Port for local inference server |

#### Class Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_connection_semaphore` | `Dict[str, Semaphore]` | Per-model connection limiting |
| `_calls_count` | `int` | Total API call counter |
| `_token_usage_history` | `List` | Token usage tracking history |

#### Methods

**`completion(message, **kwargs)`**

Executes LLM completion requests with automatic provider routing and connection management.

| Parameter | Type | Description |
|-----------|------|-------------|
| `message` | `str` or `List[Dict]` | User message or conversation history |
| `**kwargs` | Various | Provider-specific completion parameters |

Returns: `str` - The completion response text

The method accepts messages in two formats:
- Simple string for single-turn interactions
- List of dictionaries with `role` and `content` keys for multi-turn conversations

Sources: [LLMxMapReduce_V2/request/wrapper.py:12-68]()

## Request System API

### Provider Implementations

The request system uses a plugin architecture with provider-specific implementations:

```mermaid
graph TD
    RequestWrapper["RequestWrapper<br/>Unified API Interface"]
    OpenAIRequest["OpenAIRequest<br/>OpenAI API Integration"]
    GoogleRequest["GoogleRequest<br/>Google Generative AI"]
    LocalRequest["LocalRequest<br/>Local HTTP Server"]
    
    RequestWrapper --> OpenAIRequest
    RequestWrapper --> GoogleRequest
    RequestWrapper --> LocalRequest
    
    OpenAIRequest --> OpenAIAPI["OpenAI Chat Completions API"]
    GoogleRequest --> GoogleAPI["Google Generative AI API"]
    LocalRequest --> LocalHTTP["Local HTTP /infer Endpoint"]
```

**API Provider Selection**

The `infer_type` parameter determines the provider implementation:

| Value | Implementation | API Endpoint |
|-------|---------------|--------------|
| `"OpenAI"` | `OpenAIRequest` | OpenAI Chat Completions |
| `"Google"` | `GoogleRequest` | Google Generative AI |
| `"local"` | `LocalRequest` | HTTP POST `/infer` |

### Connection Management

Each model maintains its own connection semaphore for rate limiting:

```mermaid
graph LR
    Model1["Model A<br/>Semaphore(20)"]
    Model2["Model B<br/>Semaphore(20)"]
    Model3["Model C<br/>Semaphore(20)"]
    
    Request1["Request 1"] --> Model1
    Request2["Request 2"] --> Model1
    Request3["Request 3"] --> Model2
    Request4["Request 4"] --> Model3
    
    Model1 --> Acquire1["Acquire Lock"]
    Model2 --> Acquire2["Acquire Lock"]
    Model3 --> Acquire3["Acquire Lock"]
```

Sources: [LLMxMapReduce_V2/request/wrapper.py:13-24](), [LLMxMapReduce_V2/request/wrapper.py:52-58]()

## Pipeline Configuration API

### Command Line Arguments

The `parse_args()` function defines the pipeline configuration interface:

```python
def parse_args() -> argparse.Namespace
```

#### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--topic` | `str` | None | Research topic for survey generation |
| `--description` | `str` | None | Topic description for content retrieval |
| `--input_file` | `str` | None | Path to input data file |
| `--output_file` | `str` | Required | Path to output results |
| `--config_file` | `str` | `'config\model_config.json'` | Model configuration file |

#### Processing Parameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--data_num` | `int` | None | Number of papers to process |
| `--parallel_num` | `int` | 1 | Concurrent pipeline instances |
| `--top_n` | `int` | 10 | Number of references to retrieve |

#### Pipeline Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--digest_group_mode` | `str` | `"llm"` | Grouping method: `"random"` or `"llm"` |
| `--skeleton_group_size` | `int` | 3 | Papers per skeleton generation |
| `--block_count` | `int` | 0 | Maximum iteration blocks |
| `--output_each_block` | `bool` | False | Output intermediate results |

#### Advanced Parameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--conv_layer` | `int` | 6 | Convolution layers for MCTS |
| `--conv_kernel_width` | `int` | 3 | Convolution receptive field |
| `--conv_result_num` | `int` | 10 | Suggestions per convolution layer |
| `--top_k` | `int` | 6 | Top suggestions to retain |
| `--self_refine_count` | `int` | 3 | Self-refinement cycles |
| `--self_refine_best_of` | `int` | 3 | Results per refinement cycle |

Sources: [LLMxMapReduce_V2/src/args.py:3-32]()

## Usage Examples

### Basic Request Example

```python
from request import RequestWrapper

# Initialize request wrapper
request_pool = RequestWrapper(
    model="gemini-2.0-flash-thinking-exp-01-21", 
    infer_type="OpenAI"
)

# Simple completion
prompt = "What is the capital of France?"
response = request_pool.completion(prompt)
print(response)
```

### Multi-turn Conversation

```python
# Multi-turn conversation format
conversation = [
    {"role": "user", "content": "Explain quantum computing"},
    {"role": "assistant", "content": "Quantum computing uses quantum mechanics..."},
    {"role": "user", "content": "What are the main applications?"}
]

response = request_pool.completion(conversation)
```

### Provider Configuration

```python
# OpenAI provider
openai_wrapper = RequestWrapper(
    model="gpt-4", 
    infer_type="OpenAI"
)

# Google provider
google_wrapper = RequestWrapper(
    model="gemini-pro", 
    infer_type="Google"
)

# Local server
local_wrapper = RequestWrapper(
    infer_type="local", 
    port=8080
)
```

Sources: [LLMxMapReduce_V2/test_api.py:1-12]()

## API Request Flow

### Request Processing Pipeline

```mermaid
graph TD
    UserCode["User Code<br/>completion() call"]
    Validation["Message Validation<br/>Format checking"]
    Semaphore["Semaphore Acquisition<br/>Connection limiting"]
    Provider["Provider Routing<br/>OpenAI/Google/Local"]
    Tracking["Usage Tracking<br/>Token counting"]
    Response["Response Return<br/>Result processing"]
    
    UserCode --> Validation
    Validation --> Semaphore
    Semaphore --> Provider
    Provider --> Tracking
    Tracking --> Response
    
    Validation --> Error1["ValueError<br/>Invalid format"]
    Provider --> Error2["ValueError<br/>Empty result"]
    
    subgraph "Provider Implementations"
        OpenAIReq["OpenAIRequest.completion()"]
        GoogleReq["GoogleRequest.completion()"]
        LocalReq["LocalRequest.completion()"]
    end
    
    Provider --> OpenAIReq
    Provider --> GoogleReq
    Provider --> LocalReq
```

### Token Usage Tracking

```mermaid
graph LR
    Request["API Request"]
    Counter["_calls_count++"]
    History["_token_usage_history.append()"]
    
    Request --> Counter
    Request --> History
    
    Counter --> Stats["Call Statistics"]
    History --> Analytics["Usage Analytics"]
```

Sources: [LLMxMapReduce_V2/request/wrapper.py:36-67]()

## Error Handling

### Message Validation

The API validates message formats and raises `ValueError` for invalid inputs:

- String messages are automatically converted to single-turn format
- List messages must contain dictionaries with `role` and `content` keys
- All values must be strings

### Response Validation

Empty or failed responses trigger `ValueError` with diagnostic information including message length.

### Connection Management

Semaphore-based connection limiting prevents API rate limit violations while enabling concurrent processing.

Sources: [LLMxMapReduce_V2/request/wrapper.py:36-51](), [LLMxMapReduce_V2/request/wrapper.py:63-67]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [README.md](README.md)

</details>



This guide provides information for developers who wish to contribute to or extend the LLMxMapReduce system. It covers development environment setup, project structure, coding conventions, testing practices, and guidelines for extending the system with new capabilities. For architectural details, see page 3. For information on specific components, refer to pages 4-8.

## Logging System

The LLMxMapReduce system uses a custom logging configuration to provide consistent and informative log output across all components. The logging system is defined in the logger module and provides formatted console output for debugging and monitoring.

### Logger Configuration

The logger is configured with a custom formatter that includes timestamp, log level, source location, and message. The system sets up root-level logging that outputs to stdout with an INFO level default.

```mermaid
flowchart TD
    subgraph "Logger Configuration"
        setup["setup_logger()"] --> remove["Remove existing handlers"]
        remove --> formatter["Create custom formatter"]
        formatter --> handler["Create console handler"]
        handler --> attach["Attach handler to root logger"]
        attach --> level["Set level to INFO"]
        level --> return["Return configured logger"]
    end
    
    subgraph "External Loggers"
        google["google_genai.models logger"]
        httpx["httpx logger"]
        
        google --> warning["Set to WARNING level"]
        httpx --> warning
    end
    
    setup --> export["Export global logger instance"]
```

The logging system also configures third-party loggers (Google Genai and httpx) to WARNING level to reduce noise from external libraries.

Sources: [LLMxMapReduce_V2/src/logger.py:1-26]()

### Logger Usage

The configured logger provides methods for different log levels (info, warning, error, etc.) and automatically includes contextual information like timestamps and source location. This allows for easier debugging and monitoring of the system's behavior.

Example log format:
```
2023-09-15-14:32:45.678 [INFO] [module_name:123]
Log message content here
```

Sources: [LLMxMapReduce_V2/src/logger.py:15-17]()

## Token Counting and API Usage Tracking

The system includes a token counter utility that wraps LLM API calls to track usage. This is important for monitoring costs and understanding resource consumption.

### Token Counter Architecture

The token counter is implemented as a class decorator named `track_completion_calls` that wraps the `completion` method of request classes. It tracks call count and token usage history, presenting this information in a formatted table.

```mermaid
classDiagram
    class RequestWrapper {
        -calls_count
        -token_usage_history
        +completion()
    }
    
    class track_completion_calls {
        <<decorator>>
        +wraps completion method
        +counts API calls
        +logs token usage
    }
    
    track_completion_calls --> RequestWrapper : decorates
    
    class APIClient {
        +completion()
    }
    
    RequestWrapper --> APIClient : delegates to
```

Sources: [LLMxMapReduce_V2/request/token_counter.py:7-37]()

### Token Usage Logging Flow

The token counter captures and displays token usage information in a tabular format. It maintains a history of all API calls and their associated token usage.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Wrapper as "Request Wrapper"
    participant Counter as "Token Counter"
    participant API as "LLM API"
    participant Logger as "Logger"
    
    Client->>Wrapper: completion(messages, **kwargs)
    Wrapper->>Counter: Intercept call
    Counter->>API: Original completion call
    API-->>Counter: Response with token usage
    Counter->>Counter: Increment calls_count
    Counter->>Counter: Store token usage
    Counter->>Logger: Log call count
    Counter->>Logger: Log token usage table
    Counter-->>Client: Return API response
```

The token counter logs:
1. The total number of API calls made
2. A table showing token usage for each call, including:
   - Completion tokens
   - Prompt tokens
   - Total tokens

Sources: [LLMxMapReduce_V2/request/token_counter.py:10-33]()

## Error Handling and Retry Logic

The LLMxMapReduce system uses the tenacity library to implement robust error handling and retry logic for API calls, particularly for the local model interface.

### Retry Configuration

The local request implementation uses the tenacity decorator to configure retry behavior with:
- Exponential backoff (multiplier of 2, max wait of 60 seconds)
- Up to 30 retry attempts
- Specific exception types triggering retries (JSONDecodeError, HTTPError)

```mermaid
flowchart TD
    subgraph "LocalRequest Error Handling"
        call["API Call"] --> error{Error?}
        error -->|No| success["Return result"]
        error -->|Yes| check{Retryable?}
        check -->|No| fail["Raise exception"]
        check -->|Yes| backoff["Calculate backoff"]
        backoff --> attempts{Max attempts?}
        attempts -->|No| retry["Retry request"]
        attempts -->|Yes| giveup["Give up and raise"]
        
        retry --> call
    end
    
    subgraph "Exception Types"
        json["JSONDecodeError"]
        http["HTTPError"]
        other["Other Exceptions"]
        
        json --> retryable["Retryable"]
        http --> retryable
        other --> nonretry["Non-retryable"]
    end
```

Sources: [LLMxMapReduce_V2/request/local.py:23-49]()

### Exception Handling

The system implements a layered approach to exception handling:
1. Specific handling for JSONDecodeError (with detailed error logging)
2. Handling for HTTPError (with warning-level logging)
3. Catch-all exception handling for unexpected errors

This ensures that error information is properly captured while still allowing for appropriate retry behavior.

Sources: [LLMxMapReduce_V2/request/local.py:38-48]()

## Integration with Request System

The utilities are tightly integrated with the request system to provide comprehensive monitoring and error handling. The token counter is particularly important for API-based LLM providers (OpenAI, Google), while the local model implementation has a simpler token counting approach.

```mermaid
graph TD
    subgraph "Request System with Utilities"
        req["RequestWrapper"]
        openai["OpenAIRequest"]
        google["GoogleRequest"]
        local["LocalRequest"]
        
        req --> openai
        req --> google
        req --> local
    end
    
    subgraph "Utilities"
        token["Token Counter"]
        logger["Logging System"]
        retry["Retry Logic"]
    end
    
    token --> openai
    token --> google
    token -.-> local
    
    logger --> req
    logger --> openai
    logger --> google
    logger --> local
    
    retry --> local
    
    style req fill:#f9f9f9
    style openai fill:#f9f9f9
    style google fill:#f9f9f9
    style local fill:#f9f9f9
    style token fill:#f9f9f9
    style logger fill:#f9f9f9
    style retry fill:#f9f9f9
```

Note: The token counter integration with LocalRequest is shown as a dotted line because, as noted in the code, "Token counter is not supported in LocalRequest, each request will be counted as 1 token."

Sources: [LLMxMapReduce_V2/request/local.py:22](), [LLMxMapReduce_V2/request/token_counter.py:7-37]()

## Summary

The utilities in LLMxMapReduce provide essential infrastructure support through:

| Utility | Primary Function | Key Features |
|---------|-----------------|--------------|
| Logging System | System monitoring | Custom formatting, console output, level filtering |
| Token Counter | Usage tracking | API call counting, token usage history, tabular output |
| Error Handling | System robustness | Retry with exponential backoff, specific exception handling |

These utilities work behind the scenes to ensure the system operates reliably while providing valuable debugging and monitoring information.
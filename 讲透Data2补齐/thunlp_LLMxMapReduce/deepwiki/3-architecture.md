<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 3 Architecture · fetched 2026-11-22 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 4 Core Components · fetched 2026-11-22 -->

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


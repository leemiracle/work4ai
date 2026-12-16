<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WebCPM · page 2 System Architecture · fetched 2026-11-22 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_web_browsing/run_interactive.py](run_web_browsing/run_interactive.py)
- [run_web_browsing/run_pipeline.py](run_web_browsing/run_pipeline.py)

</details>



This document explains the dual-path architecture of the WebCPM system, covering both Interactive and Pipeline-based web search approaches and their core design principles. For detailed implementation of specific components, see [Core Components](#3). For usage instructions, see [Usage and Deployment](#5).

## Dual-Path Design Overview

WebCPM implements two distinct architectural approaches for Chinese Long-form Question Answering using web search capabilities. Both approaches are built on the same CPM-bee foundation model but employ different control mechanisms and execution flows.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "User Interface"
        UserQ["User Question"]
    end
    
    subgraph "Execution Paths"
        UserQ --> PathSelect{"Path Selection"}
        PathSelect -->|Interactive Mode| InteractiveFlow["run_interactive.py"]
        PathSelect -->|Pipeline Mode| PipelineFlow["run_pipeline.py"]
    end
    
    subgraph "Interactive Search System"
        InteractiveFlow --> InteractiveCtrl["platformctrl_interactive.Operator"]
        InteractiveCtrl --> ActionPred["CPMBeeGenerationWithBan"]
        ActionPred --> ActionExec["Action Execution"]
        ActionExec --> StateUpdate["WebGPT_Dataset State Update"]
    end
    
    subgraph "Pipeline Search System"
        PipelineFlow --> PipelineCtrl["platformctrl_pipeline.Operator"]
        PipelineCtrl --> Stage1["Query Generation"]
        Stage1 --> Stage2["Web Search + Page Loading"]
        Stage2 --> Stage3["Information Extraction"]
        Stage3 --> Stage4["Answer Synthesis"]
    end
    
    subgraph "Shared Model Foundation"
        ModelBase["CPMBeeTorch"]
        ConfigBase["CPMBeeConfig"]
        TokenizerBase["CPMBeeTokenizer"]
        BeamSearch["CPMBeeBeamSearch"]
    end
    
    subgraph "External Services"
        BingAPI["Bing Search API"]
        WebPages["Web Content"]
    end
    
    ActionPred --> ModelBase
    Stage1 --> BeamSearch
    Stage3 --> BeamSearch
    Stage4 --> BeamSearch
    BeamSearch --> ModelBase
    
    InteractiveCtrl --> BingAPI
    PipelineCtrl --> BingAPI
    BingAPI --> WebPages
    
    ModelBase --> ConfigBase
    ModelBase --> TokenizerBase
```

Sources: [README.md:90-96](), [run_web_browsing/run_interactive.py:16-325](), [run_web_browsing/run_pipeline.py:16-167]()

## Interactive Web Search Architecture

The Interactive approach mimics human web browsing behavior through a state-based action system. The system maintains browsing state and makes sequential decisions about web navigation actions.

### Interactive Control Flow

```mermaid
graph TD
    subgraph "Interactive Session Management"
        SessionStart["model_predict_cpmb()"] --> OpInit["platformctrl_interactive.Operator()"]
        OpInit --> StateInit["WebGPT_Dataset State Initialization"]
    end
    
    subgraph "Action Decision Loop"
        StateInit --> ActionDecision["CPMBeeGenerationWithBan.generate()"]
        ActionDecision --> ActionValidation["Action Validation & Constraints"]
        ActionValidation --> ActionMapping["action2id Mapping"]
        ActionMapping --> ActionExecution["Operation Execution"]
    end
    
    subgraph "Available Actions"
        ActionExecution --> ScrollDown["TRIGGER_SCROLL_DOWN (0)"]
        ActionExecution --> ScrollUp["TRIGGER_SCROLL_UP (1)"]
        ActionExecution --> GoBack["PAGE_GO_BACK (2)"]
        ActionExecution --> AddDigest["ADD_DIGEST (3)"]
        ActionExecution --> MergeDigest["MERGE_DIGEST (4)"]
        ActionExecution --> LoadPage1["LOAD_PAGE_DETAIL (5-7)"]
        ActionExecution --> Search["PRESS_SEARCH (9)"]
        ActionExecution --> Finish["RECORD_CLOSE (8)"]
    end
    
    subgraph "State Updates"
        ScrollDown --> StateUpdate["intermediate_file/test.json Update"]
        ScrollUp --> StateUpdate
        GoBack --> StateUpdate
        AddDigest --> AbstractGen["CPMBeeBeamSearch Abstract Generation"]
        AbstractGen --> StateUpdate
        Search --> QueryGen["CPMBeeBeamSearch Query Generation"]
        QueryGen --> StateUpdate
        LoadPage1 --> StateUpdate
        MergeDigest --> StateUpdate
    end
    
    StateUpdate --> ActionDecision
    Finish --> QAGeneration["Final Answer Generation"]
```

Sources: [run_web_browsing/run_interactive.py:40-41](), [run_web_browsing/run_interactive.py:49-285](), [run_web_browsing/run_interactive.py:287-325]()

## Pipeline Web Search Architecture

The Pipeline approach implements a streamlined 4-stage process that directly generates search queries, retrieves web content, extracts information, and synthesizes answers without interactive decision-making.

### Pipeline Execution Flow

```mermaid
graph TD
    subgraph "Pipeline Entry Point"
        PipelineStart["model_predict_cpmb()"] --> OpCreate["platformctrl_pipeline.Operator()"]
        OpCreate --> BeamSearchInit["CPMBeeBeamSearch Initialization"]
    end
    
    subgraph "Stage 1: Query Generation"
        BeamSearchInit --> QueryPrompt["Query Generation Prompt Assembly"]
        QueryPrompt --> QueryInference["beam_search.generate() for Queries"]
        QueryInference --> QuerySplit["Query String Split by '；'"]
    end
    
    subgraph "Stage 2: Web Search & Page Loading"
        QuerySplit --> SearchLoop["Query Loop Execution"]
        SearchLoop --> BingSearch["op.search(query)"]
        BingSearch --> PageSelection["Top-K Page Selection"]
        PageSelection --> PageLoad["op.load_page(page_idx)"]
        PageLoad --> ContentFilter["Page Content Filtering"]
    end
    
    subgraph "Stage 3: Information Extraction"
        ContentFilter --> ContentChunk["Content Chunking (MEMORY_OVERFLOW_LENGTH=3072)"]
        ContentChunk --> AbstractPrompt["Abstract Extraction Prompt Assembly"]
        AbstractPrompt --> AbstractInference["beam_search.generate() for Abstracts"]
        AbstractInference --> AbstractCollection["Abstract Collection & Aggregation"]
    end
    
    subgraph "Stage 4: Answer Synthesis"
        AbstractCollection --> ContextAssembly["Context Assembly from Abstracts"]
        ContextAssembly --> QAPrompt["QA Prompt Construction"]
        QAPrompt --> AnswerInference["beam_search.generate() for Final Answer"]
        AnswerInference --> RefAddition["add_ref() Reference Addition"]
    end
```

Sources: [run_web_browsing/run_pipeline.py:16-167](), [run_web_browsing/run_pipeline.py:29-30](), [run_web_browsing/run_pipeline.py:95-125]()

## Model Infrastructure Components

Both execution paths rely on the same underlying model infrastructure built around the CPM-bee architecture. The system manages large-scale model operations through specialized components.

### Model Component Architecture

```mermaid
graph TB
    subgraph "Model Loading & Configuration"
        ConfigLoad["CPMBeeConfig.from_json_file()"] --> ModelConfig["cpm-bee-10b.json"]
        TokenizerInit["CPMBeeTokenizer()"] --> TokenizerReady["Tokenizer Instance"]
        ModelInit["CPMBeeTorch(config)"] --> ModelInstance["Model Instance"]
        CheckpointLoad["torch.load(ckpt_path)"] --> StateDict["Model State Dict"]
        StateDict --> ModelReady["model.load_state_dict()"]
    end
    
    subgraph "Generation Components"
        ModelReady --> BeamSearchGen["CPMBeeBeamSearch"]
        ModelReady --> BanGeneration["CPMBeeGenerationWithBan"]
        TokenizerReady --> BeamSearchGen
        TokenizerReady --> BanGeneration
    end
    
    subgraph "Generation Parameters"
        BeamSearchGen --> BeamParams["max_length, beam_size, repetition_penalty"]
        BanGeneration --> BanParams["feasible_state, ban_* flags, label2logit"]
    end
    
    subgraph "Model Checkpoints"
        CheckpointTypes["Checkpoint Types"]
        CheckpointTypes --> BaseModel["cpm_10b_webcpm_exp.pt"]
        CheckpointTypes --> PipelineModel["cpm_10b_webcpm_pipeline_finetuned.pt"]
        CheckpointTypes --> InteractiveModel["Custom Fine-tuned Models"]
    end
```

Sources: [run_web_browsing/run_interactive.py:334-338](), [run_web_browsing/run_pipeline.py:175-180](), [README.md:79-86]()

## Web Interaction Layer

The system interfaces with external web services through specialized platform control modules that handle search operations and content extraction.

### Web Service Integration

```mermaid
graph LR
    subgraph "Platform Controllers"
        InteractivePlatform["platformctrl_interactive.Operator"]
        PipelinePlatform["platformctrl_pipeline.Operator"]
    end
    
    subgraph "Core Operations"
        InteractivePlatform --> InteractiveOps["execute(Operation.*)"]
        PipelinePlatform --> PipelineOps["search(), load_page()"]
        
        InteractiveOps --> SearchOp["SEARCH"]
        InteractiveOps --> LoadOp["LOAD_PAGE_1/2/3"]
        InteractiveOps --> NavOp["GO_BACK, START"]
        InteractiveOps --> DigestOp["ADD_DIGEST"]
        
        PipelineOps --> DirectSearch["Direct Search Execution"]
        PipelineOps --> DirectLoad["Direct Page Loading"]
    end
    
    subgraph "External Dependencies"
        SearchOp --> BingAPI["Bing Search API"]
        LoadOp --> BingAPI
        DirectSearch --> BingAPI
        DirectLoad --> WebContent["Web Content Extraction"]
        
        BingAPI --> BingKey["BING_SEARCH_KEY Environment Variable"]
        WebContent --> ContentLibs["beautifulsoup4, trafilatura"]
    end
    
    subgraph "State Management"
        InteractiveOps --> StateFiles["intermediate_file/test.json"]
        InteractiveOps --> DigestState["op.get_digests()"]
        PipelineOps --> DirectState["Direct Memory Management"]
    end
```

Sources: [run_web_browsing/run_interactive.py:17](), [run_web_browsing/run_pipeline.py:6](), [README.md:239-245]()

## Memory and Performance Management

The system implements several memory management strategies to handle large model operations and web content processing efficiently.

| Component | Memory Limit | Strategy | Implementation |
|-----------|--------------|----------|----------------|
| Content Processing | 3072 tokens | Chunking | `MEMORY_OVERFLOW_LENGTH=3072` |
| Model Context | 4096 tokens | Truncation | Dynamic context trimming |
| Abstract Collection | Variable | Aggregation | Progressive abstract building |
| Action History | Unlimited | File-based | `intermediate_file/test.json` |

**Performance Constraints:**
- Maximum 100 steps per interactive session ([run_web_browsing/run_interactive.py:52-54]())
- Maximum 3 pages per query in pipeline mode ([run_web_browsing/run_pipeline.py:62]())
- Beam size configuration for generation quality vs. speed trade-offs

Sources: [run_web_browsing/run_interactive.py:37-38](), [run_web_browsing/run_pipeline.py:29-30](), [run_web_browsing/run_pipeline.py:95-125]()

## System Integration Points

The architecture defines clear integration boundaries between different system components, enabling modular development and deployment.

### Integration Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        RunInteractive["run_interactive.py main()"]
        RunPipeline["run_pipeline.py __main__"]
    end
    
    subgraph "Configuration Layer"
        ArgParsing["argparse Configuration"]
        EnvVars["Environment Variables"]
        ModelPaths["Model Path Resolution"]
    end
    
    subgraph "Execution Context"
        TorchContext["torch.inference_mode()"]
        CudaContext["model.cuda()"]
        PathContext["PYTHONPATH Setup"]
    end
    
    subgraph "Output Interfaces"
        JSONOutput["JSON Result Serialization"]
        ConsoleOutput["Console Logging"]
        FileOutput["Prediction File Writing"]
    end
    
    RunInteractive --> ArgParsing
    RunPipeline --> ArgParsing
    ArgParsing --> EnvVars
    EnvVars --> ModelPaths
    ModelPaths --> TorchContext
    TorchContext --> CudaContext
    CudaContext --> JSONOutput
    JSONOutput --> FileOutput
```

Sources: [run_web_browsing/run_interactive.py:328-357](), [run_web_browsing/run_pipeline.py:169-189](), [README.md:242-245]()

---


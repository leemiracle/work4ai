<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 4 Data Management · fetched 2026-11-13 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/dataset/api.py](deepeval/dataset/api.py)
- [deepeval/dataset/dataset.py](deepeval/dataset/dataset.py)
- [deepeval/dataset/golden.py](deepeval/dataset/golden.py)
- [deepeval/dataset/utils.py](deepeval/dataset/utils.py)
- [deepeval/evaluate/evaluate.py](deepeval/evaluate/evaluate.py)
- [deepeval/evaluate/utils.py](deepeval/evaluate/utils.py)
- [deepeval/metrics/knowledge_retention/schema.py](deepeval/metrics/knowledge_retention/schema.py)
- [deepeval/metrics/tool_correctness/tool_correctness.py](deepeval/metrics/tool_correctness/tool_correctness.py)
- [deepeval/progress_context.py](deepeval/progress_context.py)
- [deepeval/synthesizer/chunking/context_generator.py](deepeval/synthesizer/chunking/context_generator.py)
- [deepeval/synthesizer/chunking/doc_chunker.py](deepeval/synthesizer/chunking/doc_chunker.py)
- [deepeval/synthesizer/synthesizer.py](deepeval/synthesizer/synthesizer.py)
- [deepeval/synthesizer/utils.py](deepeval/synthesizer/utils.py)
- [deepeval/test_case/__init__.py](deepeval/test_case/__init__.py)
- [deepeval/test_case/api.py](deepeval/test_case/api.py)
- [deepeval/test_case/conversational_test_case.py](deepeval/test_case/conversational_test_case.py)
- [deepeval/test_case/llm_test_case.py](deepeval/test_case/llm_test_case.py)
- [deepeval/test_run/__init__.py](deepeval/test_run/__init__.py)
- [deepeval/test_run/api.py](deepeval/test_run/api.py)
- [deepeval/test_run/cache.py](deepeval/test_run/cache.py)
- [deepeval/test_run/hyperparameters.py](deepeval/test_run/hyperparameters.py)
- [deepeval/test_run/test_run.py](deepeval/test_run/test_run.py)
- [deepeval/utils.py](deepeval/utils.py)
- [tests/test_core/test_synthesizer/test_doc_chunker.py](tests/test_core/test_synthesizer/test_doc_chunker.py)

</details>



## Purpose and Scope

Data Management in DeepEval encompasses the structures and workflows for organizing evaluation data, including golden records, test cases, datasets, and synthetic data generation. This system provides the foundation for storing expected inputs/outputs, managing evaluation datasets, and generating synthetic test data from documents or scratch.

For information about running evaluations using these datasets, see [Core Evaluation System](#2). For tracing and production monitoring, see [Tracing and Observability](#5).

---

## Core Data Structures

DeepEval's data management revolves around three primary structures: **Golden records** (expected data), **Test Cases** (runtime data), and **Evaluation Datasets** (collections of evaluation data).

```mermaid
graph TB
    subgraph "Golden Records"
        Golden["Golden<br/>(Single-turn)"]
        ConvGolden["ConversationalGolden<br/>(Multi-turn)"]
    end
    
    subgraph "Test Cases"
        LLMTestCase["LLMTestCase<br/>(Single-turn)"]
        ConvTestCase["ConversationalTestCase<br/>(Multi-turn)"]
        Turn["Turn<br/>(Individual message)"]
    end
    
    subgraph "Dataset Container"
        EvalDataset["EvaluationDataset<br/>_goldens<br/>_conversational_goldens<br/>_llm_test_cases<br/>_conversational_test_cases"]
    end
    
    subgraph "Supporting Data"
        ToolCall["ToolCall<br/>(Tool usage)"]
        MLLMImage["MLLMImage<br/>(Multimodal)"]
    end
    
    Golden -->|"converted to"| LLMTestCase
    ConvGolden -->|"converted to"| ConvTestCase
    ConvTestCase -->|"contains"| Turn
    
    Golden -.->|"stored in"| EvalDataset
    ConvGolden -.->|"stored in"| EvalDataset
    LLMTestCase -.->|"stored in"| EvalDataset
    ConvTestCase -.->|"stored in"| EvalDataset
    
    LLMTestCase -->|"can reference"| ToolCall
    LLMTestCase -->|"can reference"| MLLMImage
    Turn -->|"can reference"| ToolCall
```

**Sources:** [deepeval/dataset/dataset.py:69-108](), [deepeval/dataset/golden.py:8-132](), [deepeval/test_case/llm_test_case.py:217-235](), [deepeval/test_case/conversational_test_case.py:39-165]()

### Golden Records

Golden records represent the **expected input/output pairs** for evaluation. They serve as the ground truth data against which actual LLM outputs are compared.

#### Golden (Single-turn)

The `Golden` class stores single-turn expected data with the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `input` | `str` | The input prompt or query |
| `expected_output` | `Optional[str]` | Expected response from LLM |
| `actual_output` | `Optional[str]` | Can store actual output for reference |
| `context` | `Optional[List[str]]` | Supporting context documents |
| `retrieval_context` | `Optional[List[str]]` | Retrieved documents for RAG |
| `tools_called` | `Optional[List[ToolCall]]` | Tools used during generation |
| `expected_tools` | `Optional[List[ToolCall]]` | Expected tools to be used |
| `source_file` | `Optional[str]` | Source document path |
| `additional_metadata` | `Optional[Dict]` | Custom metadata |

**Sources:** [deepeval/dataset/golden.py:8-43]()

#### ConversationalGolden (Multi-turn)

The `ConversationalGolden` class stores multi-turn conversation data:

| Field | Type | Description |
|-------|------|-------------|
| `scenario` | `str` | Conversation scenario description |
| `turns` | `Optional[List[Turn]]` | List of conversation turns |
| `expected_outcome` | `Optional[str]` | Expected conversation outcome |
| `user_description` | `Optional[str]` | User persona description |
| `context` | `Optional[List[str]]` | Supporting context |
| `additional_metadata` | `Optional[Dict]` | Custom metadata |

**Sources:** [deepeval/dataset/golden.py:108-132]()

### Test Cases

Test cases extend golden records by including **runtime data** from actual LLM execution. They are used during evaluation to compare expected vs actual outputs. For details, see [Test Cases and Data Structures](#2.1).

#### LLMTestCase

The `LLMTestCase` class includes all fields from `Golden` plus runtime-specific data. Test cases use the same validation logic as goldens, including automatic multimodal detection via pattern matching for `[DEEPEVAL:IMAGE:*]` placeholders.

**Sources:** [deepeval/test_case/llm_test_case.py:301-407]()

#### ConversationalTestCase and Turn

Multi-turn conversations use `ConversationalTestCase` which contains a list of `Turn` objects. `Turn` objects support standard roles and tool-calling data.

```python
# Turn structure
Turn(
    role="user" | "assistant",
    content=str,
    user_id=Optional[str],
    retrieval_context=Optional[List[str]],
    tools_called=Optional[List[ToolCall]],
    metadata=Optional[Dict]
)
```

**Sources:** [deepeval/test_case/conversational_test_case.py:54-121]()

### EvaluationDataset

The `EvaluationDataset` class is the **central container** for managing collections of goldens and test cases:

```mermaid
graph LR
    subgraph "EvaluationDataset Internal Storage"
        _goldens["_goldens: List[Golden]"]
        _conv_goldens["_conversational_goldens<br/>List[ConversationalGolden]"]
        _llm_cases["_llm_test_cases<br/>List[LLMTestCase]"]
        _conv_cases["_conversational_test_cases<br/>List[ConversationalTestCase]"]
    end
    
    subgraph "Public Properties"
        goldens["goldens property<br/>(returns _goldens or _conv_goldens)"]
        test_cases["test_cases property<br/>(returns _llm_cases or _conv_cases)"]
    end
    
    _goldens -.-> goldens
    _conv_goldens -.-> goldens
    _llm_cases -.-> test_cases
    _conv_cases -.-> test_cases
    
    subgraph "Dataset State"
        _multi_turn["_multi_turn: bool<br/>(determines type)"]
        _alias["_alias: Optional[str]<br/>(dataset name)"]
        _id["_id: Optional[str]<br/>(Confident AI ID)"]
    end
```

The dataset enforces type consistency - you cannot mix single-turn and multi-turn data in the same dataset instance. For details, see [Evaluation Datasets](#4.1).

**Sources:** [deepeval/dataset/dataset.py:69-208]()

---

## Synthetic Data Generation

DeepEval provides a comprehensive synthetic data generation system through the `Synthesizer` class and `ContextGenerator` for creating evaluation datasets from documents or from scratch. For details, see [Synthetic Data Generation](#4.3).

```mermaid
graph TD
    subgraph "Input Sources"
        Docs["Documents<br/>(PDF, TXT, DOCX)"]
        RawContexts["Raw Context Strings"]
        Scratch["Generate from Scratch<br/>(no input)"]
    end
    
    subgraph "Processing Pipeline"
        DocChunker["DocumentChunker<br/>chunk_doc()"]
        ContextGen["ContextGenerator<br/>generate_contexts()"]
        Synthesizer["Synthesizer<br/>generate_goldens_*()"]
    end
    
    subgraph "Generation Steps"
        GenerateInput["_generate_inputs()<br/>Create synthetic queries"]
        QualifyInput["_rewrite_inputs()<br/>Quality filtering"]
        EvolveInput["_evolve_input()<br/>Apply evolution strategies"]
        GenerateOutput["Generate expected_output<br/>(optional)"]
    end
    
    subgraph "Evolution Strategies"
        Reasoning["Reasoning<br/>(multi-hop)"]
        MultiContext["Multi-context<br/>(combine sources)"]
        Concretizing["Concretizing<br/>(add specifics)"]
        Constrained["Constrained<br/>(add constraints)"]
        Comparative["Comparative<br/>(comparisons)"]
        Hypothetical["Hypothetical<br/>(scenarios)"]
        InBreadth["In-Breadth<br/>(broaden scope)"]
    end
    
    subgraph "Output"
        Goldens["List[Golden]<br/>or<br/>List[ConversationalGolden]"]
    end
    
    Docs --> DocChunker
    DocChunker --> ContextGen
    RawContexts --> ContextGen
    ContextGen --> Synthesizer
    Scratch --> Synthesizer
    
    Synthesizer --> GenerateInput
    GenerateInput --> QualifyInput
    QualifyInput --> EvolveInput
    EvolveInput --> GenerateOutput
    
    Reasoning -.-> EvolveInput
    MultiContext -.-> EvolveInput
    Concretizing -.-> EvolveInput
    Constrained -.-> EvolveInput
    Comparative -.-> EvolveInput
    Hypothetical -.-> EvolveInput
    InBreadth -.-> EvolveInput
    
    GenerateOutput --> Goldens
```

**Sources:** [deepeval/synthesizer/synthesizer.py:110-128](), [deepeval/synthesizer/chunking/context_generator.py:111-157]()

### Synthesizer Class

The `Synthesizer` class orchestrates the generation of goldens from various sources. It supports generating goldens from documents, contexts, or scratch. It uses `EvolutionConfig` and `FiltrationConfig` to control the complexity and quality of generated data.

**Sources:** [deepeval/synthesizer/synthesizer.py:110-151](), [deepeval/synthesizer/synthesizer.py:158-165](), [deepeval/synthesizer/synthesizer.py:358-364]()

### Context Generation Pipeline

The `ContextGenerator` class handles document processing and context extraction using a vector storage backend (ChromaDB) to manage chunks.

```mermaid
graph TD
    subgraph "Document Loading"
        LoadDocs["ContextGenerator._load_docs()<br/>_a_load_docs()"]
        DocChunker1["DocumentChunker.load_doc()"]
    end
    
    subgraph "Chunking"
        ChunkDoc["DocumentChunker.chunk_doc()<br/>chunk_size, chunk_overlap"]
        ChromaDB["ChromaDB Collection<br/>(vector storage)"]
    end
    
    subgraph "Context Construction"
        GetRandomChunks["_get_n_random_chunks_per_source_file()"]
        FilterQuality["Filter by quality threshold"]
        FindSimilar["Find similar chunks<br/>(semantic similarity)"]
        BuildContext["Build context<br/>(combine chunks)"]
    end
    
    LoadDocs --> DocChunker1
    DocChunker1 --> ChunkDoc
    ChunkDoc --> ChromaDB
    
    ChromaDB --> GetRandomChunks
    GetRandomChunks --> FilterQuality
    FilterQuality --> FindSimilar
    FindSimilar --> BuildContext
    
    BuildContext --> Contexts["List[List[str]]<br/>(contexts)"]
```

**Sources:** [deepeval/synthesizer/chunking/context_generator.py:161-209](), [deepeval/synthesizer/chunking/doc_chunker.py:73-156]()

### Evolution Strategies

Evolution strategies increase the complexity and diversity of generated inputs. The `evolution_map` and `conversational_evolution_map` control which templates are applied to evolve a simple prompt into a more complex evaluation scenario. For details, see [Synthetic Data Generation](#4.3).

**Sources:** [deepeval/synthesizer/synthesizer.py:68-104]()

---

## Dataset Operations

### Loading Data from Files

`EvaluationDataset` supports loading goldens from CSV and JSON files with extensive field mapping options. For details, see [Dataset Operations and Persistence](#4.4).

**Sources:** [deepeval/dataset/dataset.py:470-716]()

### Cloud Synchronization with Confident AI

Datasets can be synchronized with the Confident AI platform using `push()` and `pull()` methods.

```mermaid
graph LR
    subgraph "Local Dataset"
        LocalDS["EvaluationDataset<br/>goldens<br/>test_cases"]
    end
    
    subgraph "API Layer"
        PushAPI["Api.send_request()<br/>POST /dataset/{alias}"]
        PullAPI["Api.send_request()<br/>GET /dataset/{alias}"]
    end
    
    subgraph "Confident AI Cloud"
        CloudDS["Dataset Storage<br/>(with versioning)"]
        Browser["Web Dashboard<br/>(visualization)"]
    end
    
    LocalDS -->|"push(alias, finalized)"| PushAPI
    PushAPI --> CloudDS
    CloudDS -.->|"open_browser()"| Browser
    
    CloudDS -->|"pull(alias, finalized)"| PullAPI
    PullAPI --> LocalDS
```

**Sources:** [deepeval/dataset/dataset.py:717-851]()

---

## Multimodal and Tool Support

### MLLMImage and Image Registry

DeepEval supports multimodal test cases through the `MLLMImage` class and a global image registry `_MLLM_IMAGE_REGISTRY`. Images are represented in strings using the `[DEEPEVAL:IMAGE:uuid]` placeholder format. For details, see [Multimodal and Tool Support](#4.5).

**Sources:** [deepeval/test_case/llm_test_case.py:35-166]()

### ToolCall and MCP Support

The `ToolCall` class represents function/tool usage. DeepEval also provides explicit support for the Model Context Protocol (MCP) via `MCPToolCall`, `MCPResourceCall`, and `MCPPromptCall` in both single-turn and multi-turn contexts.

**Sources:** [deepeval/test_case/llm_test_case.py:23-29](), [deepeval/test_case/conversational_test_case.py:54-70]()

---

## Data Conversion and Utilities

DeepEval provides utilities to convert between goldens and test cases for both single-turn and conversational data.

- `convert_goldens_to_test_cases()` [deepeval/dataset/utils.py:40-63]()
- `convert_test_cases_to_goldens()` [deepeval/dataset/utils.py:14-37]()
- `convert_convo_goldens_to_convo_test_cases()` [deepeval/dataset/utils.py:87-108]()
- `convert_convo_test_cases_to_convo_goldens()` [deepeval/dataset/utils.py:66-84]()

**Sources:** [deepeval/dataset/utils.py:14-108]()

---


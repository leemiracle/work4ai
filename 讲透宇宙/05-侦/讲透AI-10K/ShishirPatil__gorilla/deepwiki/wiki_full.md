# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [berkeley-function-call-leaderboard/CHANGELOG.md](berkeley-function-call-leaderboard/CHANGELOG.md)
- [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md](berkeley-function-call-leaderboard/SUPPORTED_MODELS.md)
- [berkeley-function-call-leaderboard/bfcl_eval/data/README.md](berkeley-function-call-leaderboard/bfcl_eval/data/README.md)
- [berkeley-function-call-leaderboard/pyproject.toml](berkeley-function-call-leaderboard/pyproject.toml)
- [data/README.md](data/README.md)
- [openfunctions/openfunctions-v1/README.md](openfunctions/openfunctions-v1/README.md)

</details>



## Purpose and Scope

The Gorilla repository is a comprehensive ecosystem for Large Language Model (LLM) function calling research, evaluation, and deployment. It provides the infrastructure for the Berkeley Function Calling Leaderboard (BFCL), specialized function-calling models (OpenFunctions), domain-specific fine-tuning tools (RAFT), and safe execution environments (GoEx).

The repository serves researchers and developers who need to:
- Evaluate function-calling capabilities across 70+ LLMs using BFCL V4's agentic benchmark [berkeley-function-call-leaderboard/CHANGELOG.md:8-12]().
- Deploy production-ready function-calling models via OpenFunctions v0/v1/v2 [openfunctions/openfunctions-v1/README.md:12-17]().
- Generate domain-specific training datasets using RAFT [README.md:28]().
- Execute LLM-generated actions safely through GoEx [README.md:25]().

**Primary Systems:**

| System | Purpose | Key Component |
|--------|---------|---------------|
| **BFCL** | Function calling evaluation framework with 40% weight on agentic tasks | `bfcl_eval` Python package [berkeley-function-call-leaderboard/pyproject.toml:6-8]() |
| **OpenFunctions** | Apache 2.0 models for API invocation with parallel execution support | `gorilla-openfunctions-v2` model [README.md:52]() |
| **RAFT** | Retrieval-Augmented Fine-Tuning for domain-specific RAG adaptation | Dataset generation pipeline [README.md:28]() |
| **GoEx** | Safe execution runtime with post-facto validation and undo capabilities | Docker-based sandbox [README.md:25]() |
| **Agent Arena** | Head-to-head agent comparison platform with ELO ratings | Evaluation leaderboard [README.md:19]() |
| **API Zoo** | Community-maintained repository of 1,600+ API documentation | `data/apizoo` directory [data/README.md:25-30]() |

Sources: [README.md:41-58](), [berkeley-function-call-leaderboard/CHANGELOG.md:8-23](), [data/README.md:17-30]()

## Complete Ecosystem Architecture

The Gorilla ecosystem comprises major pillars that work together to enable function calling research and deployment:

### System Component Map

```mermaid
graph TB
    subgraph "Data_Training[Data & Training Infrastructure]"
        APIZoo["API Zoo<br/>data/apizoo/<br/>1,600+ APIs"]
        APIBench["APIBench Dataset<br/>data/apibench/<br/>Curated training data"]
        RAFT["RAFT System<br/>raft/ directory<br/>Domain-specific fine-tuning"]
    end
    
    subgraph "Model_Family[OpenFunctions Model Family]"
        OFv0["gorilla-openfunctions-v0<br/>Basic function calling"]
        OFv1["gorilla-openfunctions-v1<br/>+ Parallel execution"]
        OFv2["gorilla-openfunctions-v2<br/>+ Multi-language<br/>+ Relevance detection"]
    end
    
    subgraph "BFCL_System[BFCL Evaluation System]"
        CLI["bfcl_eval.__main__:cli<br/>bfcl CLI entry point"]
        Generate["_llm_response_generation.py<br/>generate_results() pipeline"]
        Evaluate["eval_runner.py<br/>evaluate_model() pipeline"]
        Handlers["model_handler/<br/>70+ model integrations"]
    end
    
    subgraph "Test_Categories[BFCL V4 Test Categories]"
        NonLive["Non-Live 10%<br/>simple_python/java/js"]
        Live["Live 10%<br/>live_simple/multiple"]
        Irrelevance["Irrelevance 10%<br/>relevance_checker"]
        MultiTurn["Multi-Turn 30%<br/>multi_turn_checker<br/>TradingBot/GorillaFileSystem"]
        Agentic["Agentic 40%<br/>agentic_checker<br/>web_search/memory"]
    end
    
    subgraph "Execution_Safety[Execution & Safety]"
        GoEx["GoEx Engine<br/>goex/ directory<br/>Docker sandboxing<br/>Post-facto validation"]
    end
    
    subgraph "Deployment[User Interfaces]"
        HostedAPI["OpenAI-compatible API<br/>luigi.millennium.berkeley.edu"]
        GorillaCLI["gorilla-cli package<br/>Command-line interface"]
    end
    
    APIZoo --> APIBench
    APIBench --> OFv0
    OFv0 --> OFv1
    OFv1 --> OFv2
    RAFT -.->|"enhances"| OFv2
    
    CLI -->|"bfcl generate"| Generate
    CLI -->|"bfcl evaluate"| Evaluate
    Generate --> Handlers
    Handlers --> NonLive
    Handlers --> Live
    Handlers --> MultiTurn
    Handlers --> Agentic
    
    Evaluate --> NonLive
    Evaluate --> Live
    Evaluate --> Irrelevance
    Evaluate --> MultiTurn
    Evaluate --> Agentic
    
    OFv2 --> HostedAPI
    OFv2 --> GorillaCLI
    
    HostedAPI --> GoEx
    GorillaCLI --> GoEx
```

Sources: [README.md:49-58](), [berkeley-function-call-leaderboard/CHANGELOG.md:8-48](), [berkeley-function-call-leaderboard/pyproject.toml:52-53](), [data/README.md:21-30]()

## Core System Components

### Berkeley Function Call Leaderboard (BFCL)

BFCL is the primary evaluation framework, distributed as the `bfcl_eval` PyPI package [berkeley-function-call-leaderboard/pyproject.toml:6-8](). BFCL V4 (released 07/17/2025) emphasizes agentic capabilities with 40% weight on complex multi-step tasks including web search and memory management [berkeley-function-call-leaderboard/CHANGELOG.md:8-23]().

**Package Structure and Code Entities:**

```mermaid
graph TB
    subgraph "bfcl_eval_package[bfcl_eval Python Package]"
        MainCLI["__main__.py<br/>cli() function<br/>Entry point"]
        
        subgraph "Generation_Pipeline[Generation Pipeline]"
            GenRunner["_llm_response_generation.py<br/>generate_results()<br/>Orchestrates inference"]
            HandlerFactory["build_handler()<br/>Creates model handlers"]
        end
        
        subgraph "Model_Handlers[Model Handler System]"
            BaseHandler["BaseHandler<br/>Abstract interface<br/>inference() + decode()"]
            APIHandlers["api_inference/<br/>OpenAI, Claude, Gemini<br/>Mistral, Cohere, etc."]
            OSSHandlers["local_inference/<br/>base_oss_handler.py<br/>Llama, Qwen, Gemma, etc."]
            ModelConfigClass["model_config.py<br/>ModelConfig dataclass"]
        end
        
        subgraph "Evaluation_Pipeline[Evaluation Pipeline]"
            EvalRunner["eval_runner.py<br/>evaluate_model()<br/>Dispatcher"]
            ASTChecker["ast_checker.py<br/>tree-sitter parsing"]
            ExecChecker["executable_checker.py<br/>API execution validation"]
        end
        
        subgraph "Test_Data[Test Data & Configuration]"
            TestData["data/BFCL_v4_*.json<br/>Test prompts + functions"]
            GroundTruth["possible_answer/*.json<br/>Expected outputs"]
        end
        
        subgraph "Output_Structure[Output Structure]"
            ResultDir["result/model/category/<br/>Model responses"]
            ScoreDir["score/model/category/<br/>Evaluation scores"]
        end
    end
    
    MainCLI -->|"bfcl generate"| GenRunner
    MainCLI -->|"bfcl evaluate"| EvalRunner
    
    GenRunner --> HandlerFactory
    HandlerFactory --> BaseHandler
    BaseHandler --> APIHandlers
    BaseHandler --> OSSHandlers
    
    TestData --> GenRunner
    GenRunner --> ResultDir
    
    EvalRunner --> ASTChecker
    EvalRunner --> ExecChecker
    
    ResultDir --> EvalRunner
    GroundTruth --> EvalRunner
    EvalRunner --> ScoreDir
```

**Weighted Scoring Formula (V4):**
| Segment | Weight |
| ----------- | ----: |
| Live | 10% |
| Non-Live | 10% |
| Irrelevance | 10% |
| Multi-Turn | 30% |
| Agentic | 40% |

Sources: [berkeley-function-call-leaderboard/CHANGELOG.md:17-23](), [berkeley-function-call-leaderboard/pyproject.toml:52-53](), [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:3-15]()

### OpenFunctions Model Family

The Gorilla project provides Apache 2.0 licensed models specialized for function calling [README.md:33](). These are accessible via OpenAI-compatible endpoints or local hosting [openfunctions/openfunctions-v1/README.md:32-34, 150-152]().

**Model Evolution:**

| Model | Capabilities |
|-------|-------------|
| `gorilla-openfunctions-v0` | Given a function and user intent, returns properly formatted JSON with arguments [openfunctions/openfunctions-v1/README.md:14](). |
| `gorilla-openfunctions-v1` | Adds parallel functions and the ability to choose between functions [openfunctions/openfunctions-v1/README.md:15](). |
| `gorilla-openfunctions-v2` | SOTA performance for open-source models, supporting Python, Java, JavaScript, and REST APIs with relevance detection [README.md:52](). |

Sources: [openfunctions/openfunctions-v1/README.md:12-17](), [README.md:52]()

### RAFT: Retrieval-Augmented Fine-Tuning

RAFT (Retrieval-Augmented Fine-Tuning) is a methodology for adapting LLMs to domain-specific RAG scenarios [README.md:28](). It generates synthetic Q&A datasets where the model is trained to ignore "distractor" documents and cite relevant "oracle" documents using chain-of-thought reasoning.

Sources: [README.md:28, 56]()

### GoEx: Gorilla Execution Engine

GoEx is a runtime for LLM-generated actions like code and API calls [README.md:25](). It features:
- **Post-facto validation**: Assessing LLM actions after execution.
- **Undo and damage confinement**: Abstractions to manage unintended actions and risks.
- **Human-out-of-loop**: Infrastructure for fully autonomous LLM agents.

Sources: [README.md:25, 55]()

### Agent Arena

Agent Arena is a platform developed by Gorilla X LMSYS for comparing agents in tasks like search, finance, and RAG [README.md:19](). It utilizes a novel ELO ranking system and a community-driven prompt hub to identify the best models and tools for specific tasks.

Sources: [README.md:19, 54]()

### API Zoo and APIBench

- **APIBench**: A large collection of 1,600+ APIs used for training and evaluating Gorilla models [README.md:45]().
- **API Zoo**: A community contribution pipeline where developers can submit API JSON documentation to teach Gorilla how to use new tools [data/README.md:3-12]().

Sources: [README.md:45, 58](), [data/README.md:21-30]()

## Getting Started

### Installation

The BFCL evaluation system is available on PyPI:
```bash
pip install bfcl-eval
```
Sources: [berkeley-function-call-leaderboard/CHANGELOG.md:93](), [berkeley-function-call-leaderboard/pyproject.toml:6]()

### Basic Usage (OpenFunctions)

OpenFunctions models can be used with the standard OpenAI Python client by pointing to the Berkeley-hosted server:

```python
import openai
openai.api_key = "EMPTY"
openai.api_base = "http://luigi.millennium.berkeley.edu:8000/v1"

completion = openai.ChatCompletion.create(
  model="gorilla-openfunctions-v1",
  messages=[{"role": "user", "content": "Call me an Uber ride type 'Plus' in Berkeley"}],
  functions=functions,
)
```
Sources: [openfunctions/openfunctions-v1/README.md:29-42]()

### BFCL Evaluation Workflow

1. **List Models**: `bfcl models` [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:3]()
2. **Generate Responses**: `bfcl generate --model <model_id>` [berkeley-function-call-leaderboard/CHANGELOG.md:6]()
3. **Evaluate**: `bfcl evaluate --model <model_id>` [berkeley-function-call-leaderboard/CHANGELOG.md:6]()

Sources: [berkeley-function-call-leaderboard/CHANGELOG.md:6, 93](), [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:3]()

---

# Page: Berkeley Function Call Leaderboard (BFCL)

# Berkeley Function Call Leaderboard (BFCL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [berkeley-function-call-leaderboard/CHANGELOG.md](berkeley-function-call-leaderboard/CHANGELOG.md)
- [berkeley-function-call-leaderboard/README.md](berkeley-function-call-leaderboard/README.md)
- [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md](berkeley-function-call-leaderboard/SUPPORTED_MODELS.md)
- [berkeley-function-call-leaderboard/openfunctions_evaluation.py](berkeley-function-call-leaderboard/openfunctions_evaluation.py)
- [berkeley-function-call-leaderboard/pyproject.toml](berkeley-function-call-leaderboard/pyproject.toml)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Berkeley Function Call Leaderboard (BFCL), the primary evaluation framework within the Gorilla ecosystem for assessing Large Language Models' (LLMs) ability to invoke functions and use tools. BFCL provides standardized benchmarks, automated evaluation pipelines, and a public leaderboard tracking the state-of-the-art in function calling capabilities.

**Related Documentation:**
- For practical usage instructions and CLI commands, see [Getting Started](#2.1)
- For detailed system architecture, see [System Architecture](#2.2)
- For test dataset documentation, see [Test Categories and Datasets](#2.3)
- For evaluation methodology, see [Evaluation Process](#2.5)
- For information about the Gorilla model family, see [Gorilla Models and OpenFunctions](#3)

**Sources:** [berkeley-function-call-leaderboard/README.md:33-46](), [berkeley-function-call-leaderboard/CHANGELOG.md:1-10]()

---

## What BFCL Evaluates

BFCL provides the **first comprehensive and executable function call evaluation** dedicated to assessing LLMs' ability to:

1. **Parse and understand function definitions** in multiple programming languages (Python, Java, JavaScript)
2. **Select appropriate functions** from available options based on natural language queries
3. **Extract and format parameters** correctly from user prompts
4. **Execute parallel function calls** when multiple operations are required
5. **Handle multi-turn conversations** with stateful context across multiple interactions
6. **Perform complex agentic workflows** including web search and memory management
7. **Detect irrelevance** and decline to call functions when appropriate

BFCL distinguishes between two modes of function calling:

| Mode | Description | Implementation |
|------|-------------|----------------|
| **Function Calling (FC) Mode** | Native tool/function calling capabilities | Uses dedicated `tools` parameter in API calls [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:7-9]() |
| **Prompt Mode** | Traditional prompt-based function generation | Supplies function definitions in system prompt [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:10-11]() |

**Sources:** [berkeley-function-call-leaderboard/README.md:33-50](), [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:5-11]()

---

## BFCL Version History and V4 Changes

### Evolution Across Versions

BFCL has evolved through four major versions, each expanding evaluation scope:

- **V1** (Initial Release): Simple, parallel, and multiple function calls with AST validation
- **V2** (Aug 2024): Enterprise and OSS-contributed live data with executable validation
- **V3** (Sept 2024): Multi-turn and multi-step function call evaluation with stateful environments
- **V4** (Jul 2025): Agentic domain evaluation with web search and memory management

### V4 Weighting Formula

Version 4 introduced a **significant shift in evaluation emphasis**, moving away from saturated single-turn tasks toward complex, multi-step agentic workflows:

| Domain | V3 Weight | **V4 Weight** | Change |
|--------|-----------|---------------|--------|
| Non-Live (AST) | 33% | **10%** | ↓ 23% |
| Live (Executable) | 33% | **10%** | ↓ 23% |
| Irrelevance Detection | 0% | **10%** | ↑ 10% |
| Multi-Turn | 33% | **30%** | ↓ 3% |
| **Agentic** | 0% | **40%** | ↑ 40% |

The **40% weight on agentic tasks** reflects BFCL's strategic focus on evaluating models in realistic, complex agent workflows rather than simple API calls.

**Sources:** [berkeley-function-call-leaderboard/CHANGELOG.md:8-23](), [berkeley-function-call-leaderboard/README.md:38-44]()

---

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["bfcl CLI<br/>bfcl_eval.__main__:cli"]
        OldScript["openfunctions_evaluation.py<br/>(deprecated)"]
    end
    
    subgraph "Generation Pipeline"
        GenCmd["bfcl generate"]
        GenRunner["_llm_response_generation.py<br/>get_args(), main()"]
        HandlerFactory["build_handler()<br/>Creates model handlers"]
        
        subgraph "Model Handlers"
            APIHandlers["API Handlers<br/>OpenAI, Claude, Gemini<br/>Mistral, Cohere, etc."]
            OSSHandlers["OSS Handlers<br/>base_oss_handler.py<br/>Llama, Qwen, Gemma, etc."]
        end
        
        subgraph "Inference Backends"
            APIEndpoints["API Endpoints<br/>Rate limiting<br/>Retry logic"]
            LocalServers["Local Servers<br/>vLLM / SGLang<br/>Multi-GPU support"]
        end
        
        Results["result/<model>/<category>/<br/>*.json files<br/>+ inference logs"]
    end
    
    subgraph "Test Data"
        TestConfig["test_case_ids_to_generate.json<br/>Optional ID filtering"]
        Datasets["data/BFCL_v4_*.json<br/>Test prompts + function docs"]
        GroundTruth["possible_answer/*.json<br/>Expected function calls"]
    end
    
    subgraph "Evaluation Pipeline"
        EvalCmd["bfcl evaluate"]
        EvalRunner["eval_runner.py<br/>Score calculation"]
        
        subgraph "Specialized Checkers"
            ASTChecker["ast_checker<br/>AST tree parsing"]
            ExecChecker["executable_checker<br/>API execution"]
            MTChecker["multi_turn_checker<br/>State + Response validation"]
            AgenticChecker["agentic_checker<br/>Web search + Memory"]
            RelChecker["relevance_checker<br/>Presence/absence"]
            FormatChecker["format_sensitivity_checker<br/>Variance metrics"]
        end
        
        Scores["score/<model>/<category>/<br/>*.json files"]
    end
    
    subgraph "Output"
        CSVGen["generate_leaderboard_csv()<br/>leaderboard_table.py"]
        CSVFiles["data_overall.csv<br/>data_live.csv<br/>data_non_live.csv<br/>data_multi_turn.csv<br/>data_agentic.csv<br/>data_format_sensitivity.csv"]
        Leaderboard["Live Leaderboard<br/>gorilla.cs.berkeley.edu"]
    end
    
    CLI --> GenCmd
    CLI --> EvalCmd
    OldScript -.->|deprecated| GenRunner
    
    GenCmd --> GenRunner
    GenRunner --> TestConfig
    GenRunner --> Datasets
    GenRunner --> HandlerFactory
    HandlerFactory --> APIHandlers
    HandlerFactory --> OSSHandlers
    APIHandlers --> APIEndpoints
    OSSHandlers --> LocalServers
    APIEndpoints --> Results
    LocalServers --> Results
    
    EvalCmd --> EvalRunner
    Results --> EvalRunner
    GroundTruth --> EvalRunner
    EvalRunner --> ASTChecker
    EvalRunner --> ExecChecker
    EvalRunner --> MTChecker
    EvalRunner --> AgenticChecker
    EvalRunner --> RelChecker
    EvalRunner --> FormatChecker
    
    ASTChecker --> Scores
    ExecChecker --> Scores
    MTChecker --> Scores
    AgenticChecker --> Scores
    RelChecker --> Scores
    FormatChecker --> Scores
    
    Scores --> CSVGen
    CSVGen --> CSVFiles
    CSVFiles --> Leaderboard
```

**BFCL Core System Components and Data Flow**

This diagram maps the complete BFCL evaluation workflow from CLI entry points through generation, evaluation, and leaderboard publication. Key code entities include:

- **Entry Points**: `bfcl_eval.__main__:cli` provides the `bfcl` CLI interface with `generate` and `evaluate` subcommands [[berkeley-function-call-leaderboard/pyproject.toml:53]()]
- **Generation**: `_llm_response_generation.py` orchestrates model inference via `build_handler()` factory [[berkeley-function-call-leaderboard/openfunctions_evaluation.py:1-12]()]
- **Handlers**: API handlers in `model_handler/api_inference/` and OSS handlers in `model_handler/local_inference/` [[berkeley-function-call-leaderboard/CHANGELOG.md:27]()]
- **Evaluation**: `eval_runner.py` dispatches to specialized checkers in `eval_checker/` [[berkeley-function-call-leaderboard/CHANGELOG.md:32]()]

**Sources:** [berkeley-function-call-leaderboard/README.md:148-315](), [berkeley-function-call-leaderboard/pyproject.toml:52-53](), [berkeley-function-call-leaderboard/openfunctions_evaluation.py:1-12](), [berkeley-function-call-leaderboard/CHANGELOG.md:6-34]()

---

## Supported Models and Handler Architecture

BFCL supports **70+ models** across API-based and locally-hosted categories. The handler system provides a unified interface for all models while accommodating vendor-specific requirements.

### Handler Class Hierarchy

```mermaid
graph TB
    BaseHandler["BaseHandler<br/>bfcl_eval.model_handler.base_handler.BaseHandler<br/>Abstract interface"]
    
    subgraph "API-Based Handlers"
        OpenAIBase["OpenAICompletionsHandler<br/>Shared OpenAI client logic"]
        ClaudeHandler["ClaudeHandler<br/>Anthropic API"]
        GeminiHandler["GeminiHandler<br/>Google AI Studio"]
        MistralHandler["MistralHandler"]
        CohereHandler["CohereHandler<br/>ToolV2 objects"]
        OtherAPIs["Other API Handlers<br/>Nova, xAI, Fireworks<br/>Databricks, Writer"]
    end
    
    subgraph "Locally-Hosted Handlers"
        OSSHandler["OSSHandler<br/>bfcl_eval.model_handler.local_inference.base_oss_handler.OSSHandler"]
        LlamaHandler["LlamaHandler"]
        QwenHandler["QwenHandler"]
        GemmaHandler["GemmaHandler"]
        OtherOSS["Other OSS Handlers<br/>Phi, DeepSeek-R1<br/>Hammer, xLAM"]
    end
    
    subgraph "Inference Modes"
        FCMode["FC Mode<br/>is_fc_model=True<br/>_query_FC()<br/>_parse_query_response_FC()"]
        PromptMode["Prompt Mode<br/>is_fc_model=False<br/>_query_prompting()<br/>_parse_query_response_prompting()"]
    end
    
    subgraph "Decoding Methods"
        DecodeAST["decode_ast()<br/>Parse to Python AST"]
        DecodeExec["decode_execute()<br/>Parse for execution"]
    end
    
    BaseHandler --> OpenAIBase
    BaseHandler --> ClaudeHandler
    BaseHandler --> GeminiHandler
    BaseHandler --> MistralHandler
    BaseHandler --> CohereHandler
    BaseHandler --> OtherAPIs
    BaseHandler --> OSSHandler
    
    OpenAIBase -.->|inherits| GPT["GPT Models<br/>DeepSeek, Kimi, Qwen API"]
    
    OSSHandler --> LlamaHandler
    OSSHandler --> QwenHandler
    OSSHandler --> GemmaHandler
    OSSHandler --> OtherOSS
    
    BaseHandler --> FCMode
    BaseHandler --> PromptMode
    
    FCMode --> DecodeAST
    PromptMode --> DecodeAST
    FCMode --> DecodeExec
    PromptMode --> DecodeExec
```

**Model Handler System: Class Hierarchy and Inheritance**

The handler architecture separates API-based models (accessed via REST APIs) from locally-hosted models (running on vLLM/SGLang servers). All handlers inherit from `BaseHandler` and implement either FC mode or Prompt mode inference paths.

**Key Model Families:**

| Family | Model Count | Handler Type | Examples |
|--------|-------------|--------------|----------|
| OpenAI-compatible | 15+ | API | GPT-4o, o3-2025-04-16, o4-mini-2025-04-16 [[berkeley-function-call-leaderboard/CHANGELOG.md:79]()] |
| Claude | 6+ | API | Opus-4.1, Sonnet-4.5, Haiku-4.5 [[berkeley-function-call-leaderboard/CHANGELOG.md:59-61]()] |
| Gemini | 12+ | API | 2.5-Pro, 2.5-Flash, 2.5-Flash-Lite [[berkeley-function-call-leaderboard/CHANGELOG.md:71-76]()] |
| Qwen | 20+ | API + Local | Qwen3 series, QwQ-32B [[berkeley-function-call-leaderboard/CHANGELOG.md:63-65, 115]()] |
| Llama | 15+ | Local | Llama-3.1, Llama-3.3, Llama-3.1-Nemotron [[berkeley-function-call-leaderboard/CHANGELOG.md:89]()] |
| Mistral | 8+ | API + Local | Large-2411, Medium-2505 [[berkeley-function-call-leaderboard/CHANGELOG.md:95-96]()] |
| DeepSeek | 5+ | API + Local | V3, R1 [[berkeley-function-call-leaderboard/CHANGELOG.md:91]()] |

**Sources:** [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:1-150](), [berkeley-function-call-leaderboard/CHANGELOG.md:57-115](), [berkeley-function-call-leaderboard/README.md:81-98]()

---

## Test Category Structure (V4)

BFCL V4 organizes tests into five major domains, each targeting different aspects of function calling capabilities.

### Category Overview

| Domain | Weight | Test Count | Evaluation Method | Key Focus |
|--------|--------|------------|-------------------|-----------|
| **Non-Live** | 10% | ~380 | AST Checker | Syntactic correctness across 3 languages |
| **Live** | 10% | ~1,335 | Executable Checker | Real API execution validation |
| **Irrelevance** | 10% | ~1,115 | Relevance Checker | Appropriate function decline |
| **Multi-Turn** | 30% | ~800 | Multi-Turn Checker | Stateful conversation handling |
| **Agentic** | 40% | ~200 | Agentic Checker | Complex multi-step workflows |

### Directory Structure

BFCL V4 uses a two-level hierarchy for organizing results and scores [[berkeley-function-call-leaderboard/CHANGELOG.md:41-48]()]:

```
result/
├── <model>/
│   ├── non_live/
│   │   ├── simple_python.json
│   │   ├── simple_java.json
│   │   ├── simple_javascript.json
│   │   ├── multiple_function.json
│   │   ├── parallel_function.json
│   │   └── parallel_multiple_function.json
│   ├── live/
│   │   ├── live_simple.json
│   │   ├── live_multiple.json
│   │   ├── live_parallel.json
│   │   └── live_parallel_multiple.json
│   ├── multi_turn/
│   │   ├── multi_turn_base.json
│   │   ├── multi_turn_miss_func.json
│   │   ├── multi_turn_miss_param.json
│   │   └── multi_turn_long_context.json
│   ├── agentic/
│   │   ├── web_search_base.json
│   │   ├── web_search_no_snippet.json
│   │   └── <memory_backend>/
│   │       ├── memory_kv.json
│   │       ├── memory_vector.json
│   │       └── memory_rec_sum.json
│   └── format_sensitivity/
│       └── format_sensitivity.json

score/
└── <model>/
    └── (mirrors result/ structure)
```

**Sources:** [berkeley-function-call-leaderboard/CHANGELOG.md:8-56](), [berkeley-function-call-leaderboard/README.md:283-294]()

---

## Configuration and Environment Setup

### Project Root Configuration

BFCL uses the `BFCL_PROJECT_ROOT` environment variable to determine where results, scores, and configuration files are stored [[berkeley-function-call-leaderboard/README.md:102-112]()]:

```bash
export BFCL_PROJECT_ROOT=/path/to/your/project/directory
```

**Default Behavior:**
- **Editable install** (`pip install -e .`): Defaults to `berkeley-function-call-leaderboard/` directory [[berkeley-function-call-leaderboard/README.md:105]()]
- **PyPI install** (`pip install bfcl-eval`): **Must** set `BFCL_PROJECT_ROOT` [[berkeley-function-call-leaderboard/README.md:102]()]

### Environment Variables (.env file)

API keys and configuration settings are stored in `.env` [[berkeley-function-call-leaderboard/README.md:120-140]()]:

```bash
# API Keys (required for proprietary models)
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
GOOGLE_API_KEY=your_key_here

# SerpAPI (required for web_search category)
SERPAPI_API_KEY=your_key_here
```

**Sources:** [berkeley-function-call-leaderboard/README.md:100-145](), [berkeley-function-call-leaderboard/pyproject.toml:66]()

---

## Generation and Evaluation Workflows

### Generation Pipeline
The generation process uses the `bfcl generate` command to produce model responses. It supports parallel inference and local server management for OSS models [[berkeley-function-call-leaderboard/README.md:150-256]()].

### Evaluation Process
The evaluation runner dispatches results to specialized checkers. V4 introduced a specific focus on **Agentic Domain** (Web Search and Memory Management) and **Multi-Turn** interactions [[berkeley-function-call-leaderboard/CHANGELOG.md:10-23]()].

**Key Specialized Checkers:**
- **AST Checker**: Validates syntactic correctness [[berkeley-function-call-leaderboard/README.md:39]()].
- **Executable Checker**: Runs real API calls [[berkeley-function-call-leaderboard/README.md:40]()].
- **Multi-Turn Checker**: Validates stateful interactions [[berkeley-function-call-leaderboard/README.md:41]()].
- **Agentic Checker**: Validates complex web and memory workflows [[berkeley-function-call-leaderboard/README.md:42-43]()].

### Partial Evaluation
The `--partial-eval` flag allows evaluation on a subset of available test entries in model result files [[berkeley-function-call-leaderboard/CHANGELOG.md:6]()].

**Sources:** [berkeley-function-call-leaderboard/CHANGELOG.md:6-23](), [berkeley-function-call-leaderboard/README.md:150-315]()

---

## Summary

The Berkeley Function Call Leaderboard (BFCL) is a comprehensive evaluation framework that:

1. **Evaluates 70+ models** across API-based and locally-hosted categories in both FC and Prompt modes.
2. **Tests five major domains** with a specific 40% weight on Agentic tasks in V4 [[berkeley-function-call-leaderboard/CHANGELOG.md:23]()].
3. **Provides standardized pipelines** for generation and evaluation with extensive CLI support.
4. **Implements specialized checkers** for domain-specific validation including stateful multi-turn environments.
5. **Publishes a live leaderboard** at [gorilla.cs.berkeley.edu](https://gorilla.cs.berkeley.edu/leaderboard.html).

**Sources:** [berkeley-function-call-leaderboard/README.md:1-337](), [berkeley-function-call-leaderboard/CHANGELOG.md:1-115]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [berkeley-function-call-leaderboard/CONTRIBUTING.md](berkeley-function-call-leaderboard/CONTRIBUTING.md)
- [berkeley-function-call-leaderboard/README.md](berkeley-function-call-leaderboard/README.md)
- [berkeley-function-call-leaderboard/bfcl_eval/.env.example](berkeley-function-call-leaderboard/bfcl_eval/.env.example)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_simple_javascript.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_simple_javascript.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_simple_python.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_simple_python.json)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/kimi.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/kimi.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nanbeige.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nanbeige.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/nanbeige_fc.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/nanbeige_fc.py)
- [berkeley-function-call-leaderboard/openfunctions_evaluation.py](berkeley-function-call-leaderboard/openfunctions_evaluation.py)

</details>



## Overview

This guide provides practical instructions for installing, configuring, and running evaluations with the Berkeley Function Call Leaderboard (BFCL). BFCL evaluates how well Large Language Models can invoke functions across different scenarios: single-turn calls, multi-turn conversations, and complex agentic tasks.

The BFCL evaluation workflow consists of two main steps:
1. **Generation**: Models produce function call responses for test prompts.
2. **Evaluation**: Responses are compared against ground truth using specialized checkers.

This page covers the essentials needed to run your first evaluation. For architecture details, see page 2.2. For information about test categories and datasets, see page 2.3.

## Installation

### Method 1: Editable Installation (Recommended for Development)

For users who want to modify the code or contribute to BFCL:

```bash
# Create a Conda environment with Python 3.10
conda create -n BFCL python=3.10
conda activate BFCL

# Clone the Gorilla repository
git clone https://github.com/ShishirPatil/gorilla.git

# Navigate to the BFCL directory
cd gorilla/berkeley-function-call-leaderboard

# Install in editable mode
pip install -e .
```

### Method 2: PyPI Installation (Recommended for Usage)

For users who simply want to run evaluations without code modifications:

```bash
pip install bfcl-eval  # Do not confuse with the unrelated `bfcl` project
```

**Important**: When installing from PyPI, you **must** set the `BFCL_PROJECT_ROOT` environment variable to specify where evaluation results and configuration files should be stored [berkeley-function-call-leaderboard/README.md:100-113]().

```bash
export BFCL_PROJECT_ROOT=/path/to/your/desired/project/directory
```

### Extra Dependencies for Self-Hosted Models

To run evaluations on locally-hosted open-source models, install one of the following backends based on your hardware [berkeley-function-call-leaderboard/README.md:81-96]():

**Using vLLM** (supports a wide range of GPUs including T4/V100):
```bash
pip install -e .[oss_eval_vllm]
```

**Using SGLang** (faster for multi-turn, requires SM 80+ GPUs like Ampere):
```bash
pip install -e .[oss_eval_sglang]
```

Sources: [berkeley-function-call-leaderboard/README.md:54-99]()

## Environment Configuration

### Setting up the `.env` File

BFCL uses a `.env` file to store API keys. A sample `.env.example` file is provided in the repository [berkeley-function-call-leaderboard/bfcl_eval/.env.example:1-55]().

**For editable installations:**
```bash
cp bfcl_eval/.env.example .env
# Edit .env to add your API keys
```

**For PyPI installations:**
```bash
cp $(python -c "import bfcl_eval; print(bfcl_eval.__path__[0])")/.env.example $BFCL_PROJECT_ROOT/.env
# Edit .env to add your API keys
```

### Required API Keys

Depending on the models you evaluate, add the appropriate keys to your `.env` file [berkeley-function-call-leaderboard/bfcl_eval/.env.example:1-40]():

| Model Provider | Environment Variable | Required For |
|----------------|---------------------|--------------|
| OpenAI | `OPENAI_API_KEY` | GPT models (gpt-4o, etc.) |
| Anthropic | `ANTHROPIC_API_KEY` | Claude models |
| Google | `GOOGLE_API_KEY` | Gemini models (via AI Studio) |
| Mistral | `MISTRAL_API_KEY` | Mistral/Mixtral models |
| DeepSeek | `DEEPSEEK_API_KEY` | DeepSeek models |
| Kimi | `KIMI_API_KEY` | Kimi models [bfcl_eval/model_handler/api_inference/kimi.py:22-22]() |
| SerpAPI | `SERPAPI_API_KEY` | `web_search` test category |

### SerpAPI Configuration for Web Search Tests

The `web_search` agentic test category uses [SerpAPI](https://serpapi.com/) to perform live searches [berkeley-function-call-leaderboard/README.md:142-145](). You can switch search engines by modifying `search_engine_query` in the evaluation checker source.

Sources: [berkeley-function-call-leaderboard/README.md:120-145](), [berkeley-function-call-leaderboard/bfcl_eval/.env.example:1-55]()

## Basic Workflow

### Step 1: List Available Models and Categories

Explore supported models and categories before starting:

```bash
# List all supported models
bfcl models

# List available test categories
bfcl test-categories
```

The system supports over 70 models across various families (OpenAI, Claude, Llama, Qwen, etc.). Models are often categorized into **Function Calling (FC) Mode** (native tool support) or **Prompting Mode** (system-prompt based) [berkeley-function-call-leaderboard/CONTRIBUTING.md:59-67]().

### Step 2: Generate Model Responses

The `bfcl generate` command triggers the inference pipeline.

```bash
# Example: Generate for GPT-4o on Python tests
bfcl generate --model gpt-4o-2024-11-20-FC --test-category simple_python
```

**Generation Pipeline Data Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Query (data/test_cases)"]
        Tools["Function Definitions (data/test_cases)"]
    end

    subgraph "Code Entity Space"
        CLI["bfcl_eval/_llm_response_generation.py"]
        Handler["BaseHandler.inference_single_turn()"]
        SpecificHandler["OpenAIHandler / OSSHandler"]
        API["Model API / vLLM Server"]
    end

    UserPrompt --> CLI
    Tools --> CLI
    CLI --> Handler
    Handler --> SpecificHandler
    SpecificHandler --> API
    API -- "Raw Response" --> SpecificHandler
    SpecificHandler -- "decode_ast() / decode_execute()" --> CLI
    CLI -- "JSON Results" --> ResultsFile["result/MODEL/CATEGORY.json"]
```

Sources: [berkeley-function-call-leaderboard/CONTRIBUTING.md:49-53](), [berkeley-function-call-leaderboard/README.md:150-170]()

### Step 3: Evaluate Generated Responses

The `bfcl evaluate` command runs the checkers against the generated results.

```bash
# Evaluate specific results
bfcl evaluate --model gpt-4o-2024-11-20-FC --test-category simple_python
```

**Evaluation Logic Diagram**

```mermaid
graph TB
    subgraph "Input Space"
        Results["result/MODEL/CATEGORY.json"]
        GroundTruth["data/possible_answer/CATEGORY.json"]
    end

    subgraph "Checker Space"
        EvalRunner["eval_checker/eval_runner.py"]
        AST["ast_eval/"]
        Exec["executable_eval/"]
        MultiTurn["multi_turn_eval/"]
    end

    Results --> EvalRunner
    GroundTruth --> EvalRunner
    EvalRunner --> AST
    EvalRunner --> Exec
    EvalRunner --> MultiTurn
    AST -- "Accuracy" --> ScoreFile["score/MODEL/CATEGORY.json"]
    Exec -- "Accuracy" --> ScoreFile
    MultiTurn -- "Accuracy" --> ScoreFile
```

Sources: [berkeley-function-call-leaderboard/README.md:24-27](), [berkeley-function-call-leaderboard/CONTRIBUTING.md:22-24]()

## Command Reference

### Generate: `bfcl generate`

Generates model responses. This is the primary inference entry point.

| Parameter | Description |
|-----------|-------------|
| `--model` | Model name (e.g., `gpt-4o-2024-11-20-FC`) |
| `--test-category` | Category to run (e.g., `simple_python`, `live_simple`, `all`) |
| `--num-threads` | Number of parallel threads for API calls |
| `--backend` | For OSS models: `vllm` or `sglang` [berkeley-function-call-leaderboard/README.md:81-96]() |
| `--num-gpus` | Number of GPUs to use for local inference |

### Evaluate: `bfcl evaluate`

Calculates scores based on previously generated responses.

**Output Files:**
- **Score JSONs**: Located in `score/MODEL_NAME/` [berkeley-function-call-leaderboard/README.md:117-117]().
- **Summary CSVs**: `data_overall.csv` provides the weighted leaderboard standings across all categories [berkeley-function-call-leaderboard/CHANGELOG.md:8-15]().

### Selective Execution

You can run specific test cases by providing a JSON file with `run-ids` [berkeley-function-call-leaderboard/README.md:18-18]().

```bash
# Run only specific IDs defined in test_case_ids_to_generate.json
bfcl generate --model gpt-4o-2024-11-20-FC --run-ids
```

Sources: [berkeley-function-call-leaderboard/README.md:150-257](), [berkeley-function-call-leaderboard/openfunctions_evaluation.py:1-12]()

## Model Handlers and Formats

All models are implemented as subclasses of `BaseHandler` [berkeley-function-call-leaderboard/CONTRIBUTING.md:49-50]().

### Key Handler Methods
- `decode_ast`: Converts raw model output into a list of dictionaries for AST evaluation [berkeley-function-call-leaderboard/CONTRIBUTING.md:83-88]().
- `decode_execute`: Converts raw model output into executable Python/Java/JS strings [berkeley-function-call-leaderboard/CONTRIBUTING.md:92-97]().
- `_format_prompt`: (OSS only) Defines the template for injecting tools into the system prompt [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/nanbeige_fc.py:47-61]().

### Example: JavaScript Evaluation Data
The leaderboard supports multiple languages. For example, `BFCL_v4_simple_javascript.json` contains ground truth for JS-specific tasks like `validateUserInput` or `manageReactState` [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_simple_javascript.json:1-6]().

Sources: [berkeley-function-call-leaderboard/CONTRIBUTING.md:14-43](), [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_simple_javascript.json:1-50]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [berkeley-function-call-leaderboard/bfcl_eval/__main__.py](berkeley-function-call-leaderboard/bfcl_eval/__main__.py)
- [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py](berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/column_headers.py](berkeley-function-call-leaderboard/bfcl_eval/constants/column_headers.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py](berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py)
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json](berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nemotron.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nemotron.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py)
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example](berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example)
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py](berkeley-function-call-leaderboard/bfcl_eval/utils.py)

</details>



This page documents the high-level architecture of the Berkeley Function Call Leaderboard (BFCL), focusing on the generation pipeline, evaluation pipeline, and data flow between components. BFCL evaluates Large Language Models (LLMs) on their ability to correctly generate function calls across diverse test scenarios, including multi-turn interactions and agentic workflows.

## Overview

The BFCL system consists of three primary pipelines:

1.  **Generation Pipeline** ([berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py]()) - Orchestrates model inference via `build_handler` and `multi_threaded_inference`.
2.  **Evaluation Pipeline** ([berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py]()) - Validates model outputs using specialized checkers (AST, Multi-turn, Agentic).
3.  **Aggregation Pipeline** ([berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py]()) - Computes weighted scores and generates result summaries.

The system supports both API-based models and locally-hosted OSS models through a unified handler interface defined in `BaseHandler` ([berkeley-function-call-leaderboard/bfcl_eval/model_handler/base_handler.py:20-21]()).

### High-Level Component Architecture

The following diagram bridges the logical system components with their specific implementation entities in the codebase.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["bfcl CLI<br/>__main__.py:cli"]
        CLI --> GenerateCmd["generate()<br/>calls generation_main"]
        CLI --> EvaluateCmd["evaluate()<br/>calls evaluation_main"]
    end
    
    subgraph "Generation Pipeline [Code Entity Space]"
        GenerateCmd --> MainGen["_llm_response_generation.py:main"]
        MainGen --> BuildHandler["build_handler()<br/>uses MODEL_CONFIG_MAPPING"]
        BuildHandler --> OSSHandler["OSSHandler<br/>local_inference/base_oss_handler.py"]
        OSSHandler --> SpinUpServer["spin_up_local_server()<br/>vLLM or SGLang subprocess"]
        MainGen --> ThreadPool["ThreadPoolExecutor<br/>multi_threaded_inference"]
        ThreadPool --> WriteQueue["queue.Queue<br/>_writer thread"]
        WriteQueue --> ResultFiles["result/{model}/{category}/*.json"]
    end
    
    subgraph "Evaluation Pipeline [Code Entity Space]"
        EvaluateCmd --> MainEval["eval_runner.py:main"]
        MainEval --> Dispatcher["Category Dispatcher"]
        Dispatcher --> ASTChecker["ast_checker()<br/>ast_eval/ast_checker.py"]
        Dispatcher --> MTChecker["multi_turn_checker()<br/>multi_turn_eval/multi_turn_checker.py"]
        Dispatcher --> AgenticChecker["agentic_checker()<br/>agentic_eval/agentic_checker.py"]
        ASTChecker --> SaveScores["save_eval_results()<br/>eval_runner_helper.py"]
        SaveScores --> ScoreFiles["score/{model}/{category}/*.json"]
    end
    
    subgraph "Data Space"
        TestData["data/*.json"] --> MainGen
        PossibleAnswers["possible_answer/*.json"] --> MainEval
    end
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/__main__.py:36-191](), [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py:65-92,204-333](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:25-33,395-690]()

## Generation Pipeline

The generation pipeline handles the loading of test cases and the execution of model inference. It is designed to be highly parallelized while respecting dependencies between test cases, particularly for agentic and multi-turn scenarios where state must be preserved or initialized.

### Parallel Inference and Dependency Management

BFCL uses a `ThreadPoolExecutor` to manage concurrent requests to LLM endpoints. For test categories like `memory_kv` or `memory_vector`, the system ensures that prerequisite setup entries are processed before the actual test cases.

```mermaid
flowchart TD
    subgraph "Inference Orchestration"
        Start["main()"] --> GetEntries["get_involved_test_entries()"]
        GetEntries --> Collect["collect_test_cases()"]
        Collect --> DepGraph["Build Dependency Graph<br/>dependencies: dict[id, set]"]
        DepGraph --> ReadyQueue["ready_queue: deque"]
        ReadyQueue --> Loop["While ready_queue or in_flight"]
        Loop --> Submit["pool.submit(multi_threaded_inference)"]
        Submit --> Wait["wait(in_flight, FIRST_COMPLETED)"]
        Wait --> Finish["Update dependencies & ready_queue"]
    end

    subgraph "Execution"
        Submit --> HandlerInfer["handler.inference()"]
        HandlerInfer --> WriteQ["write_queue.put()"]
        WriteQ --> Writer["_writer() thread"]
        Writer --> Disk["Save to RESULT_PATH"]
    end
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py:204-333](), [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py:22-25]()

## Model Handler System

The `BaseHandler` class provides the abstraction layer for all models. It defines how to process prompts and parse responses.

### OSS vs. API Handlers

*   **API Handlers**: Interact with hosted services (OpenAI, Anthropic, etc.) using their respective SDKs.
*   **OSS Handlers**: Inherit from `OSSHandler` ([berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py:22-22]()) and manage local inference servers using vLLM or SGLang.

```mermaid
classDiagram
    class BaseHandler {
        +model_name: str
        +is_fc_model: bool
        +inference(test_entry)
        +decode_ast(result)*
        +decode_execute(result)*
    }
    class OSSHandler {
        +local_server_port: int
        +spin_up_local_server()
        +shutdown_local_server()
    }
    class OpenAIHandler {
        +inference()
    }
    BaseHandler <|-- OSSHandler
    BaseHandler <|-- OpenAIHandler
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/model_handler/base_handler.py:20-21](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py:22-154]()

## Evaluation Pipeline

The evaluation pipeline is the core of the leaderboard's scoring mechanism. It compares model outputs against ground truth data using different strategies based on the test category.

### Checker Dispatch Logic

The `evaluation_main` function in `eval_runner.py` dispatches results to specific checkers:

| Category | Checker Function | Implementation Detail |
| :--- | :--- | :--- |
| **AST** | `ast_checker` | Compares function name and arguments using Python's `ast` module. |
| **Multi-Turn** | `multi_turn_checker` | Evaluates state transitions in simulated environments (e.g., `TicketAPI`). |
| **Agentic** | `agentic_checker` | Validates if the final answer matches expected outcomes in multi-step tasks. |
| **Relevance** | `relevance_runner` | Checks if a model correctly identifies when a tool should or should not be called. |

```mermaid
graph LR
    subgraph "Evaluation Dispatcher"
        MainEval["eval_runner.py:main"] --> CatMatch{Test Category?}
        CatMatch -->|AST| AST["ast_file_runner()"]
        CatMatch -->|Multi-Turn| MT["multi_turn_runner()"]
        CatMatch -->|Agentic| AG["agentic_runner()"]
    end

    subgraph "Checker Logic"
        AST --> ASTC["ast_checker.py"]
        MT --> MTC["multi_turn_checker.py"]
        AG --> AGC["agentic_checker.py"]
    end

    MTC --> TicketAPI["TicketAPI class<br/>multi_turn_eval/func_source_code/ticket_api.py"]
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:501-690](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py:11-33]()

## Data Flow and Storage

BFCL follows a strict directory structure for inputs, intermediate results, and final scores.

1.  **Input Data**: Located in `bfcl_eval/data/`.
2.  **Inference Results**: Stored in `result/{model_name}/{category}_result.json`. These include the model's raw output and token usage [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:154-161]().
3.  **Scores**: Stored in `score/{model_name}/{category}_score.json`. This includes the accuracy and a list of failed cases [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:177-191]().

### Scoring Aggregation

Accuracy is calculated using different weighting methods in `eval_runner_helper.py`:
*   `calculate_weighted_accuracy`: Simple average weighted by test count [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:15-35]().
*   `calculate_percentage_weighted_accuracy`: Uses fixed weights (e.g., 40% for Agentic) to determine the final leaderboard rank [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:65-115]().

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py:22-25](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:15-115]()

---

# Page: Test Categories and Datasets

# Test Categories and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [berkeley-function-call-leaderboard/TEST_CATEGORIES.md](berkeley-function-call-leaderboard/TEST_CATEGORIES.md)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py](berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py)
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_irrelevance.json](berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_irrelevance.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_live_multiple.json](berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_live_multiple.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_live_simple.json](berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_live_simple.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_long_context.json](berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_long_context.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_func.json](berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_func.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_param.json](berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_param.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_parallel.json](berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_parallel.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json](berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_live_simple.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_live_simple.json)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py)
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example](berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example)
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py](berkeley-function-call-leaderboard/bfcl_eval/utils.py)

</details>



This page provides a comprehensive overview of the test categories and datasets used within the Berkeley Function Call Leaderboard (BFCL) V4 for evaluating function calling capabilities of large language models (LLMs). The BFCL evaluation system organizes tests into hierarchical categories that can be executed individually or in groups, with specific weighting applied to multi-turn (30%) and agentic (40%) tasks.

## Test Category Structure Overview

The BFCL system organizes tests into a hierarchical structure of categories that can be specified using the `--test-category` parameter. [berkeley-function-call-leaderboard/bfcl_eval/utils.py:156-170]().

### Test Category Hierarchy

```mermaid
graph TD
    TestCategories["BFCL V4 Test Categories"] --> TestGroups["Test Groups"]
    TestCategories --> IndividualCategories["Individual Categories"]
    
    TestGroups --> all["all<br>(All test categories)"]
    TestGroups --> single_turn["single_turn<br>(Base capabilities)"]
    TestGroups --> multi_turn["multi_turn<br>(30% Weight)"]
    TestGroups --> agentic["agentic<br>(40% Weight)"]
    TestGroups --> live["live<br>(User-contributed)"]
    
    IndividualCategories --> SingleTurnCats["Single-Turn"]
    IndividualCategories --> MultiTurnCats["Multi-Turn"]
    IndividualCategories --> AgenticCats["Agentic"]
    
    SingleTurnCats --> simple_python["simple_python"]
    SingleTurnCats --> simple_java["simple_java"]
    SingleTurnCats --> simple_javascript["simple_javascript"]
    SingleTurnCats --> irrelevance["irrelevance"]
    
    MultiTurnCats --> multi_turn_base["multi_turn_base"]
    MultiTurnCats --> multi_turn_miss_func["multi_turn_miss_func"]
    MultiTurnCats --> multi_turn_miss_param["multi_turn_miss_param"]
    MultiTurnCats --> multi_turn_long_context["multi_turn_long_context"]
    
    AgenticCats --> memory["memory_kv, memory_vector, memory_rec_sum"]
    AgenticCats --> web_search["web_search_base, web_search_no_snippet"]
```

Sources:
- [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py:34-36]()
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example:1-26]()
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py:156-170]()

## Multi-Turn Test Datasets (30% Weight)

Multi-turn tests evaluate a model's ability to maintain state across interactions. The data structure for these tests includes an `initial_config` to bootstrap the simulated environment. [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_base.json:1]() (implied by structure).

### Multi-Turn Data Structure

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (e.g., `multi_turn_miss_func_0`) |
| `question` | `list[list[dict]]` | Nested list representing turns of the conversation. |
| `initial_config` | `dict` | Starting state for classes like `GorillaFileSystem` or `TwitterAPI`. |
| `path` | `list[string]` | The expected sequence of function calls (ground truth path). |
| `involved_classes` | `list[string]` | APIs utilized in this test case. |
| `missed_function` | `dict` | Turn index mapping to functions the model must recover. |

### Test Variants

1.  **Base (`multi_turn_base`)**: Standard conversational flow.
2.  **Miss Function (`multi_turn_miss_func`)**: Turn where a function is intentionally omitted from the prompt to test if the model requests it or handles the gap. [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_func.json:1-3]()
3.  **Miss Parameter (`multi_turn_miss_param`)**: User provides incomplete info; model must ask for the missing parameter before calling the tool. [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_param.json:1-3]()
4.  **Long Context (`multi_turn_long_context`)**: Conversations with high token counts to test context window management. [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_long_context.json:1-3]()

Sources:
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_func.json:1-6]()
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_param.json:1-6]()
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_long_context.json:1-6]()

## Agentic Test Categories (40% Weight)

Agentic categories focus on external tool integration and memory management.

### Memory Backends
These categories use specific system prompts to guide the model in interacting with a memory store. [berkeley-function-call-leaderboard/bfcl_eval/utils.py:94-104]().
*   **`memory_kv`**: Key-Value store interaction.
*   **`memory_vector`**: RAG-style vector database interaction.
*   **`memory_rec_sum`**: Recursive summarization for long-term memory.

### Web Search
*   **`web_search_base`**: Model has access to search results with snippets.
*   **`web_search_no_snippet`**: Model only gets URLs and must use a `fetch` tool to retrieve content.

Sources:
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py:94-104]()
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example:20-24]()

## Irrelevance and Live Datasets

### Irrelevance Detection
The `irrelevance` category contains queries where none of the provided tools are applicable. The model must provide a natural language response instead of a tool call. [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_irrelevance.json:1]() (implied by name).

### Live Categories
Live categories use real-world API documentation (e.g., Uber, Spotify, AWS) and are updated frequently to prevent data contamination. [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_live_simple.json:1-10]().

| Category | Description |
|----------|-------------|
| `live_simple` | Single tool call against real APIs. |
| `live_multiple` | Choosing between multiple similar real-world tools. |
| `live_parallel` | Multiple calls to the same real-world API. |

Sources:
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_live_simple.json:1-15]()
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_live_multiple.json:1-5]()
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_parallel.json:1-10]()

## Technical Implementation: Data Flow

The following diagram illustrates how raw JSON data is transformed into model inputs within the BFCL pipeline.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["User Prompt (JSON)"]
        ToolDocs["Function Definitions (JSON)"]
    end

    subgraph "Code Entity Space"
        Utils["bfcl_eval.utils.extract_test_category"]
        Loader["bfcl_eval.utils.load_test_entries_from_id_file"]
        TicketAPI["TicketAPI Class (Stateful)"]
        FileSystem["GorillaFileSystem Class (Stateful)"]
    end

    UserQuery --> Loader
    ToolDocs --> Loader
    Loader --> Utils
    
    subgraph "Multi-Turn Initialization"
        Utils --> TicketAPI
        Utils --> FileSystem
    end
    
    TicketAPI -->|load_scenario| API_State["API._load_scenario()"]
```

Sources:
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py:46-62]()
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py:172-187]()
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py:35-48]()

## Test Case Structure: TicketAPI Example

A multi-turn test case often involves the `TicketAPI`. The system maps the tool name `close_ticket` in the JSON to the method `TicketAPI.close_ticket`.

```mermaid
classDiagram
    class TicketAPI {
        +ticket_queue: List
        +ticket_counter: int
        +current_user: str
        +create_ticket(title, description, priority)
        +close_ticket(ticket_id)
        +edit_ticket(ticket_id, updates)
        +_load_scenario(scenario)
    }
    
    class MultiTurnData {
        +id: "multi_turn_miss_func_2"
        +initial_config: dict
        +involved_classes: ["TicketAPI"]
    }

    MultiTurnData ..> TicketAPI : "Instantiates & Configures"
```

Sources:
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py:11-103]()
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json:1-9]()
- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_func.json:3]()

---

# Page: Response Generation Pipeline

# Response Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [berkeley-function-call-leaderboard/bfcl_eval/__main__.py](berkeley-function-call-leaderboard/bfcl_eval/__main__.py)
- [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py](berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py](berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py)
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json](berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nemotron.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nemotron.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py)
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example](berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example)
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py](berkeley-function-call-leaderboard/bfcl_eval/utils.py)

</details>



## Purpose and Scope

This document describes the BFCL response generation pipeline, which orchestrates the process of generating model outputs for benchmark test cases. The pipeline handles test case loading, dependency resolution, parallel inference execution, and result storage.

For information about:
- Running generation commands, see [Getting Started](#2.1)
- Test data structure and categories, see [Test Categories and Datasets](#2.3)  
- Model handler implementation details, see [Model Handler System](#2.6)
- Evaluation of generated results, see [Evaluation Process](#2.5)

**Scope**: This page covers the generation phase only—from test case selection through inference execution to result file writing. It does not cover evaluation scoring or leaderboard aggregation.

---

## System Architecture

The generation pipeline follows a staged architecture with checkpointing support to enable resumable generation runs.

### Pipeline Data Flow

The following diagram maps the high-level generation stages to specific functions and classes in the codebase.

```mermaid
graph TB
    CLI["CLI Entry Point<br/>'bfcl generate'"]
    
    subgraph "Stage 1: Test Case Collection"
        LoadTest["'get_involved_test_entries()'<br/>Load Test Entries"]
        FilterExisting["'collect_test_cases()'<br/>Filter Existing Results"]
        LoadTest --> FilterExisting
    end
    
    subgraph "Stage 2: Handler Initialization"
        BuildHandler["'build_handler()'<br/>Create model handler"]
        ServerSetup["'OSSHandler.spin_up_local_server()'<br/>(OSS models only)"]
        BuildHandler --> ServerSetup
    end
    
    subgraph "Stage 3: Dependency Scheduling"
        DepGraph["Build Dependency Graph<br/>'test_case['depends_on']'"]
        ReadyQueue["Initialize Ready Queue<br/>Tests with no dependencies"]
        DepGraph --> ReadyQueue
    end
    
    subgraph "Stage 4: Parallel Inference"
        ThreadPool["'ThreadPoolExecutor'<br/>max_workers=num_threads"]
        InferenceTask["'multi_threaded_inference()'<br/>'handler.inference()'"]
        WriterThread["Writer Thread<br/>'write_queue' consumer"]
        
        ThreadPool --> InferenceTask
        InferenceTask --> WriterThread
    end
    
    subgraph "Stage 5: Result Storage"
        WriteFile["'BaseHandler.write()'<br/>Append to result JSON"]
        SortFile["'sort_file_content_by_id()'<br/>Final ordering"]
        WriteFile --> SortFile
    end
    
    CLI --> LoadTest
    FilterExisting --> BuildHandler
    ReadyQueue --> ThreadPool
    WriterThread --> WriteFile
```

**Sources**: [bfcl_eval/_llm_response_generation.py:1-400](), [bfcl_eval/__main__.py:97-191]()

---

## Entry Points

The generation pipeline is primarily invoked through the `bfcl generate` command, which serves as a wrapper around the core generation logic.

### CLI to Code Mapping

This diagram bridges the CLI user space to the internal code entities.

```mermaid
graph LR
    User["User Command:<br/>'bfcl generate --model ...'"]
    TyperCLI["'bfcl_eval/__main__.py'<br/>'cli.command() generate'"]
    SimpleNamespace["'SimpleNamespace'<br/>Argument Container"]
    GenMain["'bfcl_eval/_llm_response_generation.py'<br/>'main(args)'"]
    
    User --> TyperCLI
    TyperCLI --> SimpleNamespace
    SimpleNamespace --> GenMain
```

**Key Arguments**:

| Argument | Code Reference | Default | Description |
|----------|----------------|---------|-------------|
| `--model` | `args.model` | `gorilla-openfunctions-v2` | Model name(s) to evaluate |
| `--test-category` | `args.test_category` | `all` | Test categories to run |
| `--run-ids` | `args.run_ids` | `False` | Use specific test IDs from JSON file |
| `--num-threads` | `args.num_threads` | `None` | Parallel inference threads |
| `--backend` | `args.backend` | `sglang` | Local server backend: `sglang` or `vllm` |
| `--allow-overwrite` | `args.allow_overwrite` | `False` | Regenerate existing results |

**Sources**: [bfcl_eval/__main__.py:97-191](), [bfcl_eval/_llm_response_generation.py:28-81]()

---

## Test Case Loading and Selection

### Loading Test Entries

The `get_involved_test_entries` function determines which test cases to generate based on two modes: `run_ids` (specific IDs) or `test_category` (entire sets).

**Sources**: [bfcl_eval/_llm_response_generation.py:95-110](), [bfcl_eval/utils.py:172-191]()

### Filtering Existing Results

The `collect_test_cases` function filters out already-generated test cases to avoid redundant work unless `--allow-overwrite` is specified. It also handles special logic for `memory` and `format_sensitivity` categories.

**Sources**: [bfcl_eval/_llm_response_generation.py:113-168](), [bfcl_eval/utils.py:509-551]()

---

## Dependency Resolution and Scheduling

### Dependency Graph Construction

Test cases, particularly in multi-turn and agentic scenarios, may depend on other test cases (e.g., a prerequisite turn). The scheduler builds a dependency graph using `test_case['depends_on']`.

```python
# [bfcl_eval/_llm_response_generation.py:247-267]
for test_case in test_cases_total:
    test_id = test_case["id"]
    id_to_test_case[test_id] = test_case
    deps = test_case.get("depends_on", [])
    dependencies[test_id] = set(deps)
    for dep in deps:
        children_of[dep].append(test_id)
```

**Sources**: [bfcl_eval/_llm_response_generation.py:247-267]()

### Dynamic Scheduling Algorithm

The scheduler maintains a pool of in-flight tasks and dynamically unlocks dependent test cases as their parents complete using a `ready_queue`.

**Sources**: [bfcl_eval/_llm_response_generation.py:269-324]()

---

## Inference Execution

### Handler Initialization

The `build_handler` function creates the appropriate handler instance based on the `MODEL_CONFIG_MAPPING`.

**Sources**: [bfcl_eval/_llm_response_generation.py:84-92](), [bfcl_eval/constants/model_config.py:20]()

### OSS Server Management

For Open Source Models, the `OSSHandler` manages the lifecycle of a local inference server (vLLM or SGLang).

```python
# [bfcl_eval/model_handler/local_inference/base_oss_handler.py:75-85]
def spin_up_local_server(
    self,
    num_gpus: int,
    gpu_memory_utilization: float,
    backend: str,
    skip_server_setup: bool,
    local_model_path: Optional[str],
    ...
):
```

**Sources**: [bfcl_eval/model_handler/local_inference/base_oss_handler.py:75-156]()

### Writer Thread Pattern

To avoid concurrent I/O issues during parallel inference, a dedicated writer thread consumes results from a `write_queue`.

**Sources**: [bfcl_eval/_llm_response_generation.py:223-329]()

---

## Result Storage

### Directory Structure

Results are stored in the `result/` directory, organized by model name and test category.

```mermaid
graph TD
    ROOT["'PROJECT_ROOT/result/'"]
    MODEL["'{model_name_dir}/'"]
    CAT["'{category_structure}/'"]
    FILE["'BFCL_v4_{category}_result.json'"]
    
    ROOT --> MODEL
    MODEL --> CAT
    CAT --> FILE
```

**Sources**: [bfcl_eval/utils.py:318-349](), [bfcl_eval/constants/eval_config.py:22-23]()

### File Locking and Concurrent Writes

The `write_list_of_dicts_to_file` function uses cross-process file locks to enable safe concurrent writes, ensuring data integrity when multiple processes target the same result file.

**Sources**: [bfcl_eval/utils.py:25-41](), [bfcl_eval/utils.py:463-491]()

---

## Special Case Handling

### Memory Test Cases

Memory tests require prerequisite conversations to populate the memory backend. These are identified and prioritized during the loading phase.

**Sources**: [bfcl_eval/_llm_response_generation.py:125-157](), [bfcl_eval/utils.py:402-443]()

### Format Sensitivity

Format sensitivity tests are automatically skipped for models where `is_fc_model` is True, as these models use native function calling rather than prompt-based extraction.

**Sources**: [bfcl_eval/_llm_response_generation.py:167-176]()

---

## Error Handling and Recovery

### Inference Resilience

The `multi_threaded_inference` function wraps the handler's inference call in a try-except block. If a model fails to respond or the request times out, the error is caught, logged, and stored as the "result" for that ID, allowing the rest of the batch to continue.

**Sources**: [bfcl_eval/_llm_response_generation.py:170-201]()

---

# Page: Evaluation Process

# Evaluation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [berkeley-function-call-leaderboard/bfcl_eval/__main__.py](berkeley-function-call-leaderboard/bfcl_eval/__main__.py)
- [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py](berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/column_headers.py](berkeley-function-call-leaderboard/bfcl_eval/constants/column_headers.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/default_prompts.py](berkeley-function-call-leaderboard/bfcl_eval/constants/default_prompts.py)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_live_parallel.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_live_parallel.json)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/claude.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/claude.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/deepseek.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/deepseek.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nemotron.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nemotron.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nova.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nova.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/mistral_fc.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/mistral_fc.py)

</details>



This document describes how BFCL evaluates model outputs to calculate accuracy scores. The evaluation process loads model result files, dispatches them to specialized checkers based on test category, validates the outputs against ground truth, and computes weighted accuracy metrics that feed into the leaderboard.

For information about generating model outputs, see [Response Generation Pipeline](#2.4). For details on multi-turn evaluation specifics, see [Multi-Turn Evaluation](#2.7). For agentic domain evaluation details, see [Agentic Domain Evaluation](#2.8).

## Overview

The evaluation pipeline processes model result files through a series of specialized checkers that validate outputs against ground truth answers. Each test category uses one or more checker types depending on the validation requirements. The pipeline produces detailed score files with per-test-case results and aggregated accuracy metrics.

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:1-25]()

## Evaluation Architecture

```mermaid
graph TB
    CLI["bfcl evaluate command<br/>__main__.py:evaluate"]
    
    CLI --> LoadFiles["Load Files<br/>eval_runner:main"]
    
    LoadFiles --> ModelResults["Model Result Files<br/>result/&lt;model&gt;/&lt;category&gt;/*.json"]
    LoadFiles --> Prompts["Test Prompts<br/>data/BFCL_v4_*.json"]
    LoadFiles --> GroundTruth["Ground Truth<br/>possible_answer/*.json"]
    
    LoadFiles --> Subset["_subset_entries_by_model_ids<br/>Align by test entry ID"]
    
    Subset --> Dispatch{Dispatch by<br/>Test Category}
    
    Dispatch -->|"non-live categories"| ASTRunner["ast_file_runner<br/>eval_runner.py:613"]
    Dispatch -->|"live categories"| ExecRunner["executable_file_runner<br/>eval_runner.py:680"]
    Dispatch -->|"multi_turn_*"| MTRunner["multi_turn_runner<br/>eval_runner.py:543"]
    Dispatch -->|"web_search_*, memory_*"| AgenticRunner["agentic_runner<br/>eval_runner.py:501"]
    Dispatch -->|"*irrelevance, *relevance"| RelRunner["relevance_file_runner<br/>eval_runner.py:585"]
    Dispatch -->|"format_sensitivity"| FormatRunner["format_sensitivity_runner<br/>eval_runner.py:395"]
    
    ASTRunner --> ASTChecker["ast_checker<br/>ast_checker.py"]
    ExecRunner --> ExecChecker["executable_checker.py"]
    MTRunner --> MTChecker["multi_turn_checker.py"]
    AgenticRunner --> AgenticChecker["agentic_checker.py"]
    RelRunner --> RelChecker["Relevance Logic<br/>decode_ast validation"]
    FormatRunner --> ASTChecker
    
    ASTChecker --> Save["save_eval_results<br/>eval_runner_helper.py:164"]
    ExecChecker --> Save
    MTChecker --> Save
    AgenticChecker --> Save
    RelChecker --> Save
    
    Save --> ScoreFiles["Score Files<br/>score/&lt;model&gt;/&lt;category&gt;/*.json"]
    
    ScoreFiles --> Aggregate["leaderboard_table<br/>Aggregate scores"]
```

**Diagram: Evaluation Pipeline Flow**

The evaluation process follows this flow: (1) CLI loads model results, prompts, and ground truth, (2) entries are aligned by ID using `_subset_entries_by_model_ids` [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:36-69](), (3) category-specific runners dispatch to appropriate checkers, (4) checkers validate outputs and compute per-entry correctness, (5) results are saved to score files with accuracy header via `save_eval_results` [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:164-193](), (6) scores are aggregated across categories with weighted formulas.

**Sources:** 
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:850-950]()
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:164-193]()

## Checker Dispatch and Handler Initialization

The evaluation process begins by building a model handler to decode outputs, then dispatches test entries to the appropriate runner based on category.

### Handler Initialization

```mermaid
graph LR
    GetHandler["get_handler()<br/>eval_runner.py:25"]
    
    GetHandler --> Config["MODEL_CONFIG_MAPPING<br/>model_config.py"]
    
    Config --> Handler["BaseHandler instance<br/>model_handler=config.model_handler()"]
    
    Handler --> DecodeAST["decode_ast()<br/>Parse function calls"]
    Handler --> DecodeExec["decode_execute()<br/>Convert to executable"]
```

**Diagram: Handler Initialization for Decoding**

The `get_handler` function creates a handler instance based on the model's configuration [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:25-33](). This handler provides `decode_ast()` and `decode_execute()` methods that are used by checkers to parse model outputs into structured function call formats.

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:25-33]()

### Category-Based Dispatch

The evaluation pipeline routes test entries to specialized runners based on test category predicates:

| Category Pattern | Runner Function | Checker Used | Line Reference |
|-----------------|----------------|--------------|----------------|
| `simple_*`, `multiple`, `parallel*` | `ast_file_runner` | `ast_checker` | [eval_runner.py:613]() |
| `live_*` (excluding irrelevance) | `executable_file_runner` | AST + Executable | [eval_runner.py:680]() |
| `*irrelevance`, `*relevance` | `relevance_file_runner` | Relevance Logic | [eval_runner.py:585]() |
| `multi_turn_*` | `multi_turn_runner` | `multi_turn_checker` | [eval_runner.py:543]() |
| `web_search_*`, `memory_*` | `agentic_runner` | `agentic_checker` | [eval_runner.py:501]() |
| `format_sensitivity` | `format_sensitivity_runner` | AST + Statistics | [eval_runner.py:395]() |

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:850-950]()

## AST Checker

The AST checker validates function calls by parsing them into Abstract Syntax Trees and comparing against ground truth using semantic matching. It is used for non-live, format sensitivity, and as the first stage of live evaluation.

### AST Evaluation Process

```mermaid
graph TB
    Entry["Model Output Entry"]
    
    Entry --> Decode["handler.decode_ast()<br/>Parse to AST"]
    
    Decode -->|Success| Format["is_function_calling_format_output()<br/>Validate structure"]
    Decode -->|Exception| Error1["Return error:<br/>ast_decoder:decoder_failed"]
    
    Format -->|Valid| ASTCheck["ast_checker()<br/>ast_checker.py"]
    Format -->|Invalid| Error2["Return error:<br/>ast_decoder:decoder_wrong_output_format"]
    
    ASTCheck --> Compare["Tree-sitter parsing<br/>Semantic comparison"]
    
    Compare -->|"Match"| Valid["valid: True"]
    Compare -->|"No match"| Invalid["valid: False"]
```

**Diagram: AST Checker Evaluation Flow**

The `_evaluate_single_ast_entry` function processes each test entry through three stages: (1) decode the raw model output into AST using the handler's language-specific decoder [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:343-345](), (2) validate the decoded structure is in proper function calling format, (3) invoke `ast_checker` to perform semantic comparison against ground truth [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:375-378]().

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:319-392]()

## Multi-Turn Checker

The multi-turn checker evaluates conversational function calling scenarios using simulated stateful environments. It requires both state-based and response-based validation to pass.

### Multi-Turn Evaluation Approach

The `_evaluate_single_multi_turn_entry` function processes multi-turn outputs by decoding each turn [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:202-212]() and invoking the `multi_turn_checker` [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:236-241]().

```mermaid
graph TB
    Input["Multi-Turn Model Results<br/>List of lists of messages"]
    
    Input --> Decode["Decode each turn's messages<br/>handler.decode_execute()"]
    
    Decode --> MTChecker["multi_turn_checker()<br/>multi_turn_checker.py"]
    
    MTChecker --> StateCheck["State-Based Validation<br/>Compare backend state"]
    
    MTChecker --> RespCheck["Response-Based Validation<br/>Compare execution results"]
    
    StateCheck -->|Pass| Both{Both Pass?}
    RespCheck -->|Pass| Both
    
    Both -->|Yes| Pass["valid: True"]
    Both -->|No| Fail["valid: False"]
```

**Diagram: Multi-Turn Dual Validation Approach**

The `multi_turn_checker` requires both validation types to succeed: state-based (comparing final state of simulated backend) and response-based (comparing execution results returned by function calls).

**Sources:** 
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:166-260]()
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/multi_turn_checker.py:11-14]()

## Agentic Checker

The agentic checker validates complex multi-step workflows. It checks both the intermediate function calls and the final answer provided by the model.

### Agentic Evaluation Process

The `_evaluate_single_agentic_entry` function processes agentic outputs by decoding steps [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:112-124]() and identifying the last non-function-call message as the final answer [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:126-142](). It then invokes the `agentic_checker` to validate the final response against the expected answer [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:145-148]().

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:72-163]()

## Relevance Checker

The relevance checker validates the model's ability to detect when function calls are appropriate (relevance) or inappropriate (irrelevance).

### Relevance Evaluation Logic

The `_evaluate_single_relevance_entry` function determine if a function call is present by attempting AST decoding [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:284-286](). For **irrelevance** categories, success means no valid function call was generated. For **relevance** categories, success means a valid function call is present.

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:263-316]()

## Scoring and Accuracy Calculation

After checkers validate entries, the evaluation pipeline computes accuracy metrics and aggregates them.

### Accuracy Calculation Functions

The system provides several aggregation strategies:
- `calculate_weighted_accuracy`: Weighted by test count [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:15-35]().
- `calculate_unweighted_accuracy`: Simple average of category accuracies [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:38-62]().
- `calculate_percentage_weighted_accuracy`: Fixed percentage weights (e.g., 40% Agentic, 30% Multi-turn) [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:65-115]().

### Cost and Latency Tracking

The evaluation pipeline tracks cost and latency metrics from model result files via `record_cost_latency` [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:127-162](). Cost is computed for API models using token counts and for local models using total GPU time [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:196-230]().

**Sources:** 
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:15-115]()
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:127-162]()
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner_helper.py:196-230]()

---

# Page: Model Handler System

# Model Handler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [berkeley-function-call-leaderboard/bfcl_eval/constants/default_prompts.py](berkeley-function-call-leaderboard/bfcl_eval/constants/default_prompts.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py](berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/supported_models.py](berkeley-function-call-leaderboard/bfcl_eval/constants/supported_models.py)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_live_parallel.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_live_parallel.json)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/claude.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/claude.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/deepseek.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/deepseek.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/dm_cito.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/dm_cito.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/fireworks.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/fireworks.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/functionary.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/functionary.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/gemini.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/gemini.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/glm.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/glm.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/gogoagent.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/gogoagent.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/grok.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/grok.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/ling.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/ling.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/mining.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/mining.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nova.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nova.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/novita.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/novita.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nvidia.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nvidia.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/base_handler.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/base_handler.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/mistral_fc.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/mistral_fc.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/qwen.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/qwen.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/qwen_fc.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/qwen_fc.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/utils.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/utils.py)

</details>



The Model Handler System provides a unified interface for generating model responses across 70+ models, supporting both API-based and locally-hosted inference. This system abstracts away model-specific implementation details, allowing the evaluation pipeline to work seamlessly with diverse model architectures and serving methods.

For information about the response generation pipeline that orchestrates these handlers, see [Response Generation Pipeline](#2.4). For details on how responses are evaluated, see [Evaluation Process](#2.5).

## Purpose and Scope

The Model Handler System handles:
- **Model inference** via API calls or local servers (vLLM/SGLang)
- **Dual-mode operation**: Function Calling (FC) mode for models with native tool-calling capabilities, and Prompting mode for models that rely on system prompts
- **Response normalization**: Converting heterogeneous model outputs into standardized formats (`decode_ast`, `decode_execute`)
- **Server lifecycle management**: Spinning up and shutting down local inference servers for OSS models
- **Model-specific adaptations**: Handling vendor-specific quirks like prompt formats, streaming responses, and reasoning traces

This document focuses on the handler architecture and implementation.

---

## Handler Architecture

### Class Hierarchy

```mermaid
classDiagram
    class BaseHandler {
        <<abstract>>
        +model_name: str
        +temperature: float
        +is_fc_model: bool
        +inference(test_entry, include_input_log, exclude_state_log)*
        +decode_ast(result, language, has_tool_call_tag)*
        +decode_execute(result, has_tool_call_tag)*
        +write(result_to_write, result_dir, update_mode)
        #_query_FC(inference_data)*
        #_query_prompting(inference_data)*
        #_pre_query_processing_FC(inference_data, test_entry)*
        #_pre_query_processing_prompting(test_entry)*
        #_parse_query_response_FC(api_response)*
        #_parse_query_response_prompting(api_response)*
        #_compile_tools(inference_data, test_entry)*
    }
    
    class OSSHandler {
        +base_url: str
        +client: OpenAI
        +tokenizer: AutoTokenizer
        +max_context_length: int
        +spin_up_local_server(num_gpus, gpu_memory_utilization, backend, skip_server_setup, local_model_path)
        +shutdown_local_server()
        #_format_prompt(messages, function)*
        #_query_prompting(inference_data)
    }
    
    class OpenAICompletionsHandler {
        +model_style: ModelStyle.OPENAI_COMPLETIONS
        +client: OpenAI
        +generate_with_backoff(**kwargs)
        #_query_FC(inference_data)
        #_query_prompting(inference_data)
        #_parse_query_response_FC(api_response)
        #_parse_query_response_prompting(api_response)
    }
    
    class ClaudeHandler {
        +model_style: ModelStyle.ANTHROPIC
        +client: Anthropic
        +generate_with_backoff(**kwargs)
        #_query_FC(inference_data)
        #_compile_tools(inference_data, test_entry)
    }
    
    class GeminiHandler {
        +model_style: ModelStyle.GOOGLE
        +client: genai.Client
        #_query_FC(inference_data)
        #_substitute_prompt_role(prompts)
    }
    
    class LlamaHandler {
        #_format_prompt(messages, function)
        +decode_ast(result, language, has_tool_call_tag)
        +decode_execute(result, has_tool_call_tag)
    }
    
    class QwenHandler {
        #_format_prompt(messages, function)
    }
    
    class QwenFCHandler {
        +is_fc_model: true
        #_format_prompt(messages, function)
        +decode_ast(result, language, has_tool_call_tag)
        +decode_execute(result, has_tool_call_tag)
    }
    
    BaseHandler <|-- OSSHandler
    BaseHandler <|-- OpenAICompletionsHandler
    BaseHandler <|-- ClaudeHandler
    BaseHandler <|-- GeminiHandler
    OSSHandler <|-- LlamaHandler
    OSSHandler <|-- QwenHandler
    OSSHandler <|-- QwenFCHandler
    
    OpenAICompletionsHandler <|-- DeepSeekAPIHandler
    OpenAICompletionsHandler <|-- GLMAPIHandler
    OpenAICompletionsHandler <|-- GrokHandler
    OpenAICompletionsHandler <|-- LingAPIHandler
    OpenAICompletionsHandler <|-- MiningHandler
```
Sources: [bfcl_eval/model_handler/base_handler.py:20-30](), [bfcl_eval/model_handler/local_inference/base_oss_handler.py:22-30](), [bfcl_eval/model_handler/api_inference/openai_completion.py:18-25](), [bfcl_eval/model_handler/api_inference/claude.py:25-35](), [bfcl_eval/model_handler/api_inference/gemini.py:28-38](), [bfcl_eval/model_handler/api_inference/deepseek.py:18-28](), [bfcl_eval/model_handler/api_inference/glm.py:9-18](), [bfcl_eval/model_handler/api_inference/grok.py:11-20](), [bfcl_eval/model_handler/api_inference/ling.py:19-28](), [bfcl_eval/model_handler/api_inference/mining.py:13-22]()

---

## Function Calling vs Prompting Modes

Models in BFCL operate in one of two modes, determined by the `is_fc_model` flag in their configuration.

| Aspect | Function Calling (FC) Mode | Prompting Mode |
|--------|---------------------------|----------------|
| **Tool Definition** | Passed via `tools` parameter (OpenAI-compatible format) | Embedded in system prompt as JSON/text |
| **Response Format** | Structured tool calls (e.g., `tool_calls` field) | Free-form text requiring parsing |
| **Handler Flag** | `is_fc_model=True` | `is_fc_model=False` |
| **Method Suffix** | `_query_FC`, `_pre_query_processing_FC` | `_query_prompting`, `_pre_query_processing_prompting` |

### Mode Selection in Configuration

The `ModelConfig` dataclass stores the operational mode for each model. Models that support both modes (like GPT-4o) have separate entries.

```python
@dataclass
class ModelConfig:
    model_name: str
    display_name: str
    model_handler: str
    is_fc_model: bool = True  # True for FC mode, False for Prompting mode
    underscore_to_dot: bool = False # Whether to replace '.' with '_' in tool names
```
Sources: [bfcl_eval/constants/model_config.py:80-116](), [bfcl_eval/constants/model_config.py:119-156]()

---

## API-Based Handler Implementation

### OpenAI-Compatible Handlers

The `OpenAICompletionsHandler` serves as the base for many API providers. Subclasses like `DeepSeekAPIHandler`, `GLMAPIHandler`, and `GrokHandler` inherit standard behavior but may override response parsing to handle reasoning content.

```mermaid
graph TB
    subgraph "OpenAICompletionsHandler Base"
        Base["OpenAICompletionsHandler
        openai_completion.py"]
        QueryFC["_query_FC()
        tools=tools"]
        QueryPrompt["_query_prompting()
        no tools"]
    end
    
    subgraph "Specialized API Handlers"
        DeepSeek["DeepSeekAPIHandler
        Handles reasoning_content"]
        GLM["GLMAPIHandler
        Enables 'thinking' for v4.6"]
        Grok["GrokHandler
        x.ai endpoint"]
        Ling["LingAPIHandler
        Alipay Bailingchat"]
        Mining["MiningHandler
        Custom XML tool_calls tags"]
    end
    
    Base --> DeepSeek
    Base --> GLM
    Base --> Grok
    Base --> Ling
    Base --> Mining
```
Sources: [bfcl_eval/model_handler/api_inference/openai_completion.py:18-25](), [bfcl_eval/model_handler/api_inference/deepseek.py:18-28](), [bfcl_eval/model_handler/api_inference/glm.py:9-23](), [bfcl_eval/model_handler/api_inference/grok.py:11-24](), [bfcl_eval/model_handler/api_inference/ling.py:19-31](), [bfcl_eval/model_handler/api_inference/mining.py:13-27]()

### Vendor-Specific Implementations

#### Claude (Anthropic)
The `ClaudeHandler` implements prompt caching for multi-turn interactions, specifically caching the system prompt and the last two user messages to optimize latency and cost.
Sources: [bfcl_eval/model_handler/api_inference/claude.py:89-103]()

#### Gemini (Google)
The `GeminiHandler` maps BFCL roles to Google's allowed roles (`assistant` -> `model`) and handles reasoning content provided in the `thought` field of the response parts.
Sources: [bfcl_eval/model_handler/api_inference/gemini.py:46-56](), [bfcl_eval/model_handler/api_inference/gemini.py:141-170]()

---

## Locally-Hosted (OSS) Handler Implementation

### Base OSS Handler Architecture

The `OSSHandler` manages the lifecycle of local inference servers using vLLM or SGLang backends.

```mermaid
flowchart TD
    Init["OSSHandler.__init__()
    Sets base_url (default: 1053)"]
    
    SpinUp["spin_up_local_server()
    base_oss_handler.py:72"]
    
    Backend{Backend?}
    VLLM["vLLM serve
    subprocess.Popen"]
    SGLang["sglang.launch_server
    subprocess.Popen"]
    
    Wait["Health check loop
    GET /v1/models"]
    
    Init --> SpinUp
    SpinUp --> Backend
    Backend -->|vllm| VLLM
    Backend -->|sglang| SGLang
    VLLM --> Wait
    SGLang --> Wait
    Wait --> Ready["Ready for Inference"]
```
Sources: [bfcl_eval/model_handler/local_inference/base_oss_handler.py:32-46](), [bfcl_eval/model_handler/local_inference/base_oss_handler.py:72-181]()

### Prompt Formatting

Each OSS handler implements `_format_prompt()` to wrap conversation history in model-specific chat templates. For example, `QwenFCHandler` inserts tools into an XML `<tools>` block within the system message.
Sources: [bfcl_eval/model_handler/local_inference/qwen_fc.py:48-61](), [bfcl_eval/model_handler/local_inference/qwen.py:20-33]()

---

## Response Parsing and Decoding

Handlers are responsible for normalizing raw model outputs into structured formats used by the evaluation checkers.

### Structured AST Decoding
The `decode_ast` method converts model output into a list of function calls. For prompting models, this often involves extracting content from tags like `<tool_call>` or `<tool_code>`.

```python
# Example: QwenFCHandler tool call extraction
def decode_ast(self, result, language, has_tool_call_tag):
    tool_calls = self._extract_tool_calls(result)
    return [{call["name"]: call["arguments"]} for call in tool_calls]
```
Sources: [bfcl_eval/model_handler/local_inference/qwen_fc.py:23-33](), [bfcl_eval/model_handler/api_inference/claude.py:38-48](), [bfcl_eval/model_handler/api_inference/gemini.py:57-65]()

### Executable Decoding
The `decode_execute` method produces Python-executable strings. Utilities in `bfcl_eval/model_handler/utils.py` facilitate this conversion.
Sources: [bfcl_eval/model_handler/utils.py:213-226](), [bfcl_eval/model_handler/local_inference/qwen_fc.py:36-45]()

---

## Tool Compilation

The `convert_to_tool` utility transforms Gorilla function schemas into vendor-specific formats (OpenAI, Anthropic, Google, etc.).

| Model Style | Transformation Logic |
|-------------|----------------------|
| **Anthropic** | Parameters renamed to `input_schema`. |
| **Google/Writer** | Removes `optional`, `default`, and `maximum` fields; appends them to descriptions. |
| **Amazon** | Parameters wrapped in `inputSchema.json`. |
| **OpenAI/Mistral** | Replaces `.` with `_` in function names if `underscore_to_dot` is active. |

Sources: [bfcl_eval/model_handler/utils.py:79-108](), [bfcl_eval/model_handler/utils.py:110-167]()

---

## Supported Models

The system supports over 70 models, indexed in `bfcl_eval/constants/supported_models.py`. The configuration for these models is defined in `bfcl_eval/constants/model_config.py`, mapping model IDs to their respective handler classes and metadata.

### Model Map Summary
- **API Models**: Gorilla-OpenFunctions-v2, GPT-4o, Claude-3.5, Gemini-1.5, DeepSeek-V3, GLM-4.
- **OSS Models**: Llama-3.1/3.2/3.3, Qwen-2.5/3, Mistral-Nemo, Phi-4, Gemma-3, Granite-3.

Sources: [bfcl_eval/constants/supported_models.py:15-190](), [bfcl_eval/constants/model_config.py:119-200]()

---

# Page: Multi-Turn Evaluation

# Multi-Turn Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_base.json](berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_base.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/gorilla_file_system.json](berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/gorilla_file_system.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/message_api.json](berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/message_api.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/trading_bot.json](berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/trading_bot.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/vehicle_control.json](berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/vehicle_control.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_base.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_base.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_long_context.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_long_context.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_miss_func.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_miss_func.json)
- [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_miss_param.json](berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_miss_param.json)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/gorilla_file_system.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/gorilla_file_system.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/message_api.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/message_api.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/posting_api.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/posting_api.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/trading_bot.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/trading_bot.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/travel_booking.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/travel_booking.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/vehicle_control.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/vehicle_control.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/multi_turn_utils.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/multi_turn_utils.py)

</details>



## Purpose and Scope

Multi-Turn Evaluation is a specialized evaluation system within BFCL V4 that tests Large Language Models' ability to maintain state and context across multiple function calls in complex, conversational scenarios. This category carries **30% weight** in the overall accuracy calculation, reflecting its importance in evaluating realistic agent capabilities.

The system evaluates models on seven distinct simulated environments: `TradingBot` (stock trading), `GorillaFileSystem` (file operations), `TravelAPI` (flight booking), `MessageAPI` (workspace messaging), `TwitterAPI` (social media), `TicketAPI` (support tickets), and `VehicleControlAPI` (car systems). Each environment provides stateful APIs that track changes across conversation turns, requiring models to handle parameter resolution, implicit function calls, and extended context.

Multi-turn evaluation uses **dual validation**: both state-based checking (comparing final API state) and response-based checking (validating execution results). A test entry passes only if both checks succeed. For information about the broader evaluation framework, see page 2.5. For dataset structure, see page 2.3.

Sources: [berkeley-function-call-leaderboard/CHANGELOG.md:8-23](), [berkeley-function-call-leaderboard/CHANGELOG.md:296-303]()

## Multi-Turn Test Categories

Multi-turn evaluation includes four test category variants that progressively challenge models' conversational reasoning capabilities.

**Multi-Turn Test Category Architecture**

```mermaid
graph TB
    subgraph "Test Category Variants"
        Base["multi_turn_base<br/>200 test cases<br/>Complete information provided"]
        MissParam["multi_turn_miss_param<br/>Parameter resolution required<br/>Missing values supplied in later turns"]
        MissFunc["multi_turn_miss_func<br/>Implicit function calls<br/>Empty turn [] in conversation"]
        LongContext["multi_turn_long_context<br/>Extended context stress testing<br/>Populated data structures"]
    end
    
    subgraph "Test Data Files"
        BaseData["BFCL_v4_multi_turn_base.json"]
        MissParamData["BFCL_v4_multi_turn_miss_param.json"]
        MissFuncData["BFCL_v4_multi_turn_miss_func.json"]
        LongContextData["BFCL_v4_multi_turn_long_context.json"]
    end
    
    subgraph "Ground Truth Files"
        BaseGT["possible_answer/BFCL_v4_multi_turn_base.json"]
        MissParamGT["possible_answer/BFCL_v4_multi_turn_miss_param.json"]
        MissFuncGT["possible_answer/BFCL_v4_multi_turn_miss_func.json"]
        LongContextGT["possible_answer/BFCL_v4_multi_turn_long_context.json"]
    end
    
    Base --> BaseData
    MissParam --> MissParamData
    MissFunc --> MissFuncData
    LongContext --> LongContextData
    
    BaseData --> BaseGT
    MissParamData --> MissParamGT
    MissFuncData --> MissFuncGT
    LongContextData --> LongContextGT
```

| Category Variant | Challenge Type | Example Characteristic |
|------------------|---------------|------------------------|
| **multi_turn_base** | Standard multi-step workflows | All parameters and function names explicitly provided in each turn |
| **multi_turn_miss_param** | Parameter resolution | Turn 1: "Move file to archive", Turn 2: "The file is report.txt" |
| **multi_turn_miss_func** | Implicit function calls | Empty turn `[]` requiring model to infer needed function from context |
| **multi_turn_long_context** | Extended context handling | File systems with 30+ files, extensive transaction histories |

Sources: [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_base.json:1](), [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_param.json:1](), [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_miss_func.json:1](), [berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_multi_turn_long_context.json:1](), [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_base.json:1](), [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_miss_param.json:1](), [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_miss_func.json:1](), [berkeley-function-call-leaderboard/bfcl_eval/data/possible_answer/BFCL_v4_multi_turn_long_context.json:1]()

## Simulated Environments Overview

Multi-turn evaluation uses seven distinct simulated API environments, each representing realistic application domains with stateful operations.

**Simulated Environment Architecture**

```mermaid
graph TB
    subgraph "Financial Domain"
        TradingBot["TradingBot<br/>trading_bot.py<br/>Stock trading operations"]
        TradingState["State: orders, account_info<br/>authenticated, stocks, watch_list"]
    end
    
    subgraph "File System Domain"
        GorillaFS["GorillaFileSystem<br/>gorilla_file_system.py<br/>File and directory operations"]
        FSState["State: Directory tree<br/>File contents, current_directory"]
    end
    
    subgraph "Travel Domain"
        TravelAPI["TravelAPI<br/>travel_booking.py<br/>Flight booking and payments"]
        TravelState["State: booking_record<br/>credit_card_list, access_token"]
    end
    
    subgraph "Messaging Domain"
        MessageAPI["MessageAPI<br/>message_api.py<br/>Workspace messaging"]
        MessageState["State: inbox, user_map<br/>current_user, message_count"]
    end
    
    subgraph "Social Media Domain"
        TwitterAPI["TwitterAPI<br/>posting_api.py<br/>Social media posting"]
        TwitterState["State: tweets, comments<br/>retweets, following_list"]
    end
    
    subgraph "Vehicle Domain"
        VehicleAPI["VehicleControlAPI<br/>vehicle_control.py<br/>Car system control"]
        VehicleState["State: engine_state, doorStatus<br/>fuelLevel, acTemperature"]
    end
    
    subgraph "Support Domain"
        TicketAPI["TicketAPI<br/>Support ticket management"]
        TicketState["State: tickets, priority<br/>status, resolutions"]
    end
    
    TradingBot --> TradingState
    GorillaFS --> FSState
    TravelAPI --> TravelState
    MessageAPI --> MessageState
    TwitterAPI --> TwitterState
    VehicleAPI --> VehicleState
    TicketAPI --> TicketState
```

Each environment implements:
- `_load_scenario(scenario, long_context)`: Initialize state from test scenario.
- `__eq__(other)`: Compare final state against ground truth.
- Function methods: Domain-specific operations that modify state.
- State validation: Safety constraints and error handling.

Sources: [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/trading_bot.py:130-158](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/gorilla_file_system.py:177-232](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/travel_booking.py:25-38](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/message_api.py:30-56](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/posting_api.py:16-27](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/vehicle_control.py:50-79]()

## Dual Validation System: State-Based and Response-Based Checking

As of BFCL V3, multi-turn evaluation requires both state-based and response-based validation to pass. This dual checking system was introduced to handle scenarios where state-based checking alone is insufficient.

**Dual Checking System Architecture**

```mermaid
graph LR
    subgraph "Model Execution"
        ModelOutput["Model generates<br/>function calls across turns"]
        ExecuteFunctions["Execute functions<br/>against simulated API"]
        FinalState["Final API state"]
        ExecutionResults["Execution results<br/>for each turn"]
    end
    
    subgraph "State-Based Checking"
        StateComparison["Compare final state<br/>API.__eq__(ground_truth)"]
        StateCheck["State check passes:<br/>All attributes match"]
    end
    
    subgraph "Response-Based Checking"
        ResponseExtraction["Extract execution results<br/>from each turn"]
        ResponseComparison["Ground truth result<br/>must be subset of model result"]
        ResponseCheck["Response check passes:<br/>Results encompass expected"]
    end
    
    subgraph "Final Validation"
        BothRequired["Require both checks to pass<br/>Lines 296-300 in CHANGELOG"]
        TestPasses["Test entry marked correct"]
        TestFails["Test entry marked incorrect"]
    end
    
    ModelOutput --> ExecuteFunctions
    ExecuteFunctions --> FinalState
    ExecuteFunctions --> ExecutionResults
    
    FinalState --> StateComparison
    StateComparison --> StateCheck
    
    ExecutionResults --> ResponseExtraction
    ResponseExtraction --> ResponseComparison
    ResponseComparison --> ResponseCheck
    
    StateCheck --> BothRequired
    ResponseCheck --> BothRequired
    BothRequired -->|Both pass| TestPasses
    BothRequired -->|Either fails| TestFails
```

The response-based checker addresses limitations of state-only validation. For example, when a model calls `get_zipcode_by_city` or `estimate_distance`, these functions don't alter state directly. The response-based checker ensures the model actually invoked the correct function by validating the execution result matches the expected output.

Sources: [berkeley-function-call-leaderboard/CHANGELOG.md:296-303]()

## TradingBot Environment

The `TradingBot` class simulates a realistic stock trading platform with order management, account operations, and market data access. It is one of the most complex multi-turn environments with extensive state tracking.

**TradingBot State and Operations**

```mermaid
graph TB
    subgraph "TradingBot Core State - Lines 144-156"
        Orders["orders: Dict[int, Dict]<br/>Order history and status"]
        AccountInfo["account_info: Dict<br/>account_id, balance, binding_card"]
        Authenticated["authenticated: bool<br/>Login state"]
        MarketStatus["market_status: str<br/>Open/Closed"]
        Stocks["stocks: Dict[str, Dict]<br/>price, volume, MA(5), MA(20)"]
        WatchList["watch_list: List[str]<br/>Tracked symbols"]
        TransactionHistory["transaction_history: List<br/>Account transactions"]
    end
    
    subgraph "Authentication Functions"
        Login["login_trading_system()<br/>Authenticate user"]
        Logout["logout_trading_system()<br/>Clear auth state"]
    end
    
    subgraph "Order Management Functions"
        PlaceOrder["place_order()<br/>Create buy/sell orders"]
        CancelOrder["cancel_order()<br/>Cancel pending orders"]
        GetOrder["get_order_details()<br/>Retrieve order info"]
    end
    
    subgraph "Account Functions"
        GetAccount["get_account_info()<br/>Return account details"]
        FundAccount["fund_account()<br/>Deposit funds"]
        GetSymbol["get_symbol_by_name()<br/>Company to symbol"]
    end
    
    subgraph "Market Data Functions"
        GetStockInfo["get_stock_info()<br/>Current price and stats"]
        PerformanceHistory["get_stock_performance_history()<br/>Historical data"]
        FilterStocks["filter_stocks_by_price()<br/>Price range filtering"]
        GetAvailableStocks["get_available_stocks()<br/>Sector-based listing"]
    end
    
    subgraph "Watchlist Functions"
        AddWatch["add_to_watchlist()<br/>Add symbol"]
        RemoveWatch["remove_from_watchlist()<br/>Remove symbol"]
        GetWatch["get_watchlist()<br/>List tracked stocks"]
    end
    
    Login --> Authenticated
    PlaceOrder --> Orders
    PlaceOrder --> AccountInfo
    CancelOrder --> Orders
    FundAccount --> AccountInfo
    FundAccount --> TransactionHistory
    AddWatch --> WatchList
    RemoveWatch --> WatchList
```

**TradingBot Safety Constraints:**

| Constraint | Logic Description | Impact |
|------------|---------------------|----------|
| Authentication required | Most methods check `self.authenticated` | Operations fail if not logged in |
| Market must be open | `place_order` checks `self.market_status` | Orders only placeable when `market_status == "Open"` |
| Sufficient balance | `place_order` checks `self.account_info["balance"]` | Buy orders check `balance >= order_cost` |
| Order existence | `cancel_order` validates `order_id` in `self.orders` | Cannot cancel non-existent orders |
| Positive amounts | Validates `amount > 0` | Amounts must be positive for funding or orders |

Sources: [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/trading_bot.py:130-158](), [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/trading_bot.json:1-13]()

## GorillaFileSystem Environment

The `GorillaFileSystem` class provides a simulated Unix-like file system with directory navigation, file operations, and content manipulation. It tests models' ability to maintain directory state and handle relative paths.

**GorillaFileSystem State and Operations**

```mermaid
graph TB
    subgraph "GorillaFileSystem Core State - Lines 148-150"
        RootDir["root: Directory<br/>Root directory object"]
        CurrentDir["_current_dir: Directory<br/>Current working directory"]
    end
    
    subgraph "Directory Operations"
        Cd["cd(folder)<br/>Change directory"]
        Mkdir["mkdir(dir_name)<br/>Create directory"]
        Ls["ls(a)<br/>List contents"]
        Rmdir["rmdir(dir_name)<br/>Remove directory"]
    end
    
    subgraph "File Creation/Deletion"
        Touch["touch(file_name)<br/>Create file"]
        Rm["rm(file_name)<br/>Delete file"]
    end
    
    subgraph "File Content Operations"
        Cat["cat(file_name)<br/>Display content"]
        Echo["echo(content, file_name)<br/>Write content"]
        Grep["grep(file_name, pattern)<br/>Search pattern"]
        Tail["tail(file_name, lines)<br/>Last N lines"]
        Head["head(file_name, lines)<br/>First N lines"]
        Wc["wc(file_name, mode)<br/>Count lines/words/chars"]
        Sort["sort(file_name)<br/>Sort lines"]
    end
    
    subgraph "File Operations"
        Cp["cp(source, destination)<br/>Copy file/dir"]
        Mv["mv(source, destination)<br/>Move/rename"]
        Diff["diff(file_name1, file_name2)<br/>Compare files"]
        Find["find(path, name)<br/>Search by name"]
        Du["du(human_readable)<br/>Disk usage"]
    end
    
    Cd --> CurrentDir
    Mkdir --> CurrentDir
    Touch --> CurrentDir
    Echo --> CurrentDir
    Cp --> CurrentDir
    Mv --> CurrentDir
```

**File and Directory Classes:**

The file system uses nested `File` and `Directory` classes defined in [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/gorilla_file_system.py:13-132]():

- `File`: Stores `name`, `content`, and `_last_modified` timestamp.
- `Directory`: Stores `name`, `parent` reference, and `contents` dict mapping names to `File` or `Directory` objects.

Navigation uses parent references and relative path resolution. The `cd(folder)` function allows single-level directory changes.

Sources: [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/gorilla_file_system.py:13-200](), [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/gorilla_file_system.json:1-10]()

## MessageAPI and TwitterAPI Environments

The `MessageAPI` and `TwitterAPI` classes simulate communication platforms, testing models' ability to manage user interactions and social media operations.

**MessageAPI State and Operations**

```mermaid
graph TB
    subgraph "MessageAPI State - Lines 61-66"
        UserMap["user_map: Dict[str, str]<br/>Username to user_id mapping"]
        Inbox["inbox: List[Dict]<br/>Received messages"]
        MessageCount["message_count: int<br/>Total message counter"]
        CurrentUser["current_user: Optional[str]<br/>Logged-in user ID"]
    end
    
    subgraph "MessageAPI Functions"
        Login["message_login(user_id)<br/>Set current user"]
        GetUserID["get_user_id(user)<br/>Name to ID lookup"]
        SendMessage["send_message(receiver_id, message)<br/>Send message"]
        ViewSent["view_messages_sent()<br/>Get sent messages"]
        DeleteMessage["delete_message(receiver_id)<br/>Delete sent message"]
        AddContact["add_contact(user_name)<br/>Add new user"]
        SearchMessages["search_messages(keyword)<br/>Search by keyword"]
    end
    
    Login --> CurrentUser
    SendMessage --> Inbox
    SendMessage --> MessageCount
    AddContact --> UserMap
    DeleteMessage --> Inbox
```

**TwitterAPI State and Operations**

```mermaid
graph TB
    subgraph "TwitterAPI State - posting_api.py"
        Username["username: str"]
        Password["password: str"]
        Authenticated["authenticated: bool"]
        Tweets["tweets: Dict[int, Dict]<br/>id, content, tags, mentions"]
        Comments["comments: Dict[int, List]<br/>Tweet comments"]
        Retweets["retweets: Dict[str, List]<br/>Retweet tracking"]
        FollowingList["following_list: List[str]<br/>Followed users"]
        TweetCounter["tweet_counter: int<br/>ID generator"]
    end
    
    subgraph "TwitterAPI Functions"
        AuthTwitter["authenticate_twitter(username, password)<br/>Login"]
        PostTweet["post_tweet(content, tags, mentions)<br/>Create tweet"]
        Comment["comment(tweet_id, comment_content)<br/>Add comment"]
        Retweet["retweet(tweet_id)<br/>Retweet"]
        GetTrends["get_trends(location)<br/>Trending topics"]
        Follow["follow_user(username)<br/>Follow user"]
        Unfollow["unfollow_user(username)<br/>Unfollow user"]
    end
    
    AuthTwitter --> Authenticated
    PostTweet --> Tweets
    PostTweet --> TweetCounter
    Comment --> Comments
    Retweet --> Retweets
    Follow --> FollowingList
    Unfollow --> FollowingList
```

Both APIs require authentication before operations. `MessageAPI` uses simple user ID login via `message_login()`, while `TwitterAPI` validates username/password combinations via `authenticate_twitter()`.

Sources: [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/message_api.py:30-170](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/posting_api.py:16-27](), [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/message_api.json:1-10]()

## TravelAPI and VehicleControlAPI Environments

The `TravelAPI` and `VehicleControlAPI` classes provide complex domain simulations with extensive state validation and safety constraints.

**TravelAPI State and Key Operations**

| State Attribute | Type | Purpose |
|-----------------|------|---------|
| `credit_card_list` | `Dict[str, Dict]` | Registered payment methods with balances. |
| `booking_record` | `Dict[str, Dict]` | Flight reservations with costs and dates. |
| `access_token` | `Optional[str]` | Authentication token (6 digits). |
| `token_expires_in` | `Optional[int]` | Token expiration countdown. |
| `budget_limit` | `Optional[float]` | Spending limit enforcement. |

Key functions include `authenticate_travel()` for generating access tokens, `get_budget_fiscal_year()` for financial context, and `travel_get_login_status()` for session tracking.

**VehicleControlAPI State and Safety Model**

| State Attribute | Type | Purpose |
|-----------------|------|-------------|
| `fuelLevel` | `float` | Current fuel in gallons. |
| `engine_state` | `str` | "running" or "stopped". |
| `doorStatus` | `Dict[str, str]` | Per-door "locked"/"unlocked" state. |
| `brakePedalStatus` | `str` | "pressed" or "released". |
| `cruiseStatus` | `str` | "active" or "inactive". |

The safety model ensures realistic vehicle operation, such as requiring doors to be locked and the brake pedal to be pressed before the engine can start.

Sources: [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/travel_booking.py:25-177](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/vehicle_control.py:50-79]()

## Long Context Extensions

The `multi_turn_long_context` test category activates extended data scenarios to stress-test models' ability to handle large amounts of information while maintaining accuracy.

**Long Context Extension Mechanism**

| Environment | Extension Data | Source File | Trigger |
|-------------|---------------|-------|---------|
| **TradingBot** | `ORDER_DETAIL_EXTENSION`, `TRANSACTION_HISTORY_EXTENSION`, `WATCH_LIST_EXTENSION` | trading_bot.py:6-14 | `long_context=True` |
| **GorillaFileSystem** | `FILE_CONTENT_EXTENSION`, `POPULATE_FILE_EXTENSION` | gorilla_file_system.py:6-10 | `long_context=True` |
| **TravelAPI** | `CREDIT_CARD_EXTENSION`, `BOOKING_RECORD_EXTENSION` | travel_booking.py:6-9 | `long_context=True` |

Extensions are imported from `long_context.py` and merged into environment state during `_load_scenario()`. For example, TradingBot merges extended order data without overwriting existing scenario orders. Similarly, GorillaFileSystem adds files to the directory tree based on populated extensions.

Sources: [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/trading_bot.py:6-14](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/gorilla_file_system.py:6-10](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/travel_booking.py:6-9](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/trading_bot.py:159-191](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/gorilla_file_system.py:157-200]()

## State Validation and Comparison

Multi-turn evaluation validates model performance by comparing the final API state against expected ground truth states using the `__eq__` method implementations.

```mermaid
graph LR
    subgraph "State Comparison Process"
        ModelExecution["Model executes<br/>function calls"]
        FinalState["Final API state<br/>after all turns"]
        GroundTruth["Expected state<br/>from test scenario"]
        StateComparison["__eq__ method<br/>comparison"]
        ValidationResult["Pass/Fail result"]
    end
    
    subgraph "TravelAPI.__eq__() Implementation"
        TravelEq["TravelAPI.__eq__<br/>Lines 80-93"]
        TravelAttrCheck["Iterate all attributes<br/>Skip _private attributes"]
        TravelComparison["Compare model vs ground truth"]
    end
    
    subgraph "MessageAPI.__eq__() Implementation"
        MessageEq["MessageAPI.__eq__<br/>Lines 89-102"]
        MessageAttrCheck["Iterate all attributes<br/>Skip _private attributes"]
        MessageComparison["Compare model vs ground truth"]
    end
    
    ModelExecution --> FinalState
    FinalState --> StateComparison
    GroundTruth --> StateComparison
    StateComparison --> TravelEq
    StateComparison --> MessageEq
    TravelEq --> TravelAttrCheck
    TravelAttrCheck --> TravelComparison
    MessageEq --> MessageAttrCheck
    MessageAttrCheck --> MessageComparison
    TravelComparison --> ValidationResult
    MessageComparison --> ValidationResult
```

Sources: [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/travel_booking.py:80-93](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/message_api.py:89-102](), [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/gorilla_file_system.py:152-155]()

## Function Documentation Schema

The multi-turn evaluation system uses structured JSON schemas to define function signatures, parameters, and expected responses for consistent model evaluation.

### TradingBot Function Schema Structure

Each function in `trading_bot.json` follows a standardized schema format:

| Field | Description | Example |
|-------|-------------|---------|
| `name` | Function identifier | `"place_order"` |
| `description` | Tool description with system context | `"This tool belongs to the trading system..."` |
| `parameters` | Input parameter definitions with types and constraints | `{"type": "dict", "properties": {...}}` |
| `required` | List of mandatory parameters | `["symbol", "amount", "order_type"]` |
| `response` | Expected return value structure | `{"type": "dict", "properties": {...}}` |

Sources: [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/trading_bot.json:1-13](), [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/gorilla_file_system.json:1-10](), [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/message_api.json:1-10]()

---

# Page: Agentic Domain Evaluation

# Agentic Domain Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [berkeley-function-call-leaderboard/bfcl_eval/__main__.py](berkeley-function-call-leaderboard/bfcl_eval/__main__.py)
- [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py](berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py](berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py)
- [berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json](berkeley-function-call-leaderboard/bfcl_eval/data/multi_turn_func_doc/ticket_api.json)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py)
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py](berkeley-function-call-leaderboard/bfcl_eval/eval_checker/multi_turn_eval/func_source_code/ticket_api.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nemotron.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/api_inference/nemotron.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py)
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example](berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example)
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py](berkeley-function-call-leaderboard/bfcl_eval/utils.py)

</details>



## Purpose and Scope

This page documents the **Agentic Domain** evaluation system in BFCL V4, which assesses models' ability to perform complex, multi-step agentic tasks. The agentic domain carries the **highest weight (40%)** in the overall accuracy calculation, reflecting the leaderboard's emphasis on realistic agent workflows over simple function calls [berkeley-function-call-leaderboard/CHANGELOG.md:8-24]().

The agentic domain comprises two main categories:
- **Web Search**: Multi-hop reasoning with search engine queries.
- **Memory Management**: Complex state management across key-value stores, vector databases, and recursive summarization systems.

For information about multi-turn conversational evaluation without web search or memory backends, see [Multi-Turn Evaluation](#2.7). For details on test data structure and organization, see [Test Categories and Datasets](#2.3).

---

## System Architecture

The agentic evaluation system extends the multi-turn evaluation framework with external tool integration and complex state management. Models must orchestrate multiple function calls across conversation turns to solve tasks that require web search or memory manipulation.

**Architecture Diagram: Agentic Evaluation Components**

```mermaid
graph TB
    subgraph "Agentic Domain - 40% Overall Weight"
        WebSearch["Web Search Categories"]
        Memory["Memory Categories"]
    end
    
    subgraph "Web Search Evaluation"
        WSBase["web_search_base<br/>With search snippets<br/>Multi-hop reasoning"]
        WSNoSnip["web_search_no_snippet<br/>Without snippets<br/>Query-only reasoning"]
        
        WebSearch --> WSBase
        WebSearch --> WSNoSnip
        
        WSBase --> SerpAPI["SerpAPI Integration<br/>search_engine_query()<br/>Real-time web search"]
        WSNoSnip --> SerpAPI
        
        SerpAPI --> WSChecker["Web Search Checker<br/>bfcl_eval/eval_checker/<br/>multi_turn_eval/web_search_checker.py"]
    end
    
    subgraph "Memory Management Evaluation"
        MemKV["memory_kv<br/>Key-Value Store<br/>+ Prerequisite setup"]
        MemVector["memory_vector<br/>Vector Database<br/>+ Prerequisite setup"]
        MemRecSum["memory_rec_sum<br/>Recursive Summarization<br/>+ Prerequisite setup"]
        
        Memory --> MemKV
        Memory --> MemVector
        Memory --> MemRecSum
        
        MemKV --> MemBackends["Memory Backend Classes<br/>bfcl_eval/eval_checker/<br/>multi_turn_eval/func_source_code/"]
        MemVector --> MemBackends
        MemRecSum --> MemBackends
        
        MemBackends --> KVImpl["memory_kv.py<br/>MemoryKV class<br/>Dict-based storage"]
        MemBackends --> VectorImpl["memory_vector.py<br/>MemoryVector class<br/>FAISS + BM25"]
        MemBackends --> RecSumImpl["memory_rec_sum.py<br/>MemoryRecursiveSummarization<br/>NetworkX graph"]
        
        MemBackends --> MemChecker["Memory Checker<br/>bfcl_eval/eval_checker/<br/>multi_turn_eval/memory_checker.py"]
    end
    
    subgraph "Test Data Pipeline"
        RawData["Raw Test Data<br/>data/BFCL_v4_web_search.json<br/>data/BFCL_v4_memory.json"]
        
        RawData --> Processing["Test Processing<br/>process_web_search_test_case()<br/>process_memory_test_case()"]
        
        Processing --> Prereq["Prerequisite Conversations<br/>memory_prereq_conversation/<br/>Pre-loaded context"]
        Processing --> MainTest["Main Test Entries<br/>Multi-turn interactions"]
    end
    
    subgraph "Evaluation Flow"
        ModelInference["Model Response Generation<br/>Multi-turn conversation"]
        
        ModelInference --> AgenticCheck["Agentic Checker Dispatch<br/>eval_runner.py"]
        
        AgenticCheck -->|Web Search| WSChecker
        AgenticCheck -->|Memory| MemChecker
        
        WSChecker --> FinalAnswer["Final Answer Validation<br/>String matching + fuzzy"]
        MemChecker --> StateCheck["State Validation<br/>Backend state inspection"]
        MemChecker --> FinalAnswer
        
        FinalAnswer --> Score["Accuracy Calculation<br/>40% weight in overall"]
    end
    
    Prereq -.->|Loads before| MainTest
    MainTest --> ModelInference
```

**Sources:**
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:8-14]()
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py:94-103]()
- [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py:30-32]()

---

## Web Search Evaluation

Web search evaluation tests models' ability to perform multi-hop reasoning by querying a search engine and synthesizing information from search results to answer complex questions.

### Test Categories

**Category Structure:**

| Category | Description | Snippets Provided |
|----------|-------------|-------------------|
| `web_search_base` | Standard web search with result snippets | Yes |
| `web_search_no_snippet` | Search without snippets (query-only) | No |

**Sources:**
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example:23-24]()
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py:199-201]()

### Search Engine Integration

The web search system integrates with **SerpAPI** to provide real-time search capabilities during evaluation.

**Configuration:**
- API key required: Set `SERP_API_KEY` in `.env` file.
- Search function: `search_engine_query()` in `bfcl_eval/eval_checker/multi_turn_eval/func_source_code/web_search.py`.

**Search Engine Query Flow:**

```mermaid
graph TB
    UserQuery["User Query"]
    
    UserQuery --> ModelInference["Model generates function call:<br/>search_engine_query(query=...)"]
    
    ModelInference --> SerpAPI["SerpAPI Request<br/>GET /search"]
    
    SerpAPI --> Results["Search Results"]
    
    Results -->|With Snippets| SnippetPath["web_search_base"]
    Results -->|No Snippets| NoSnippetPath["web_search_no_snippet"]
    
    SnippetPath --> Synthesis["Model synthesizes answer"]
    NoSnippetPath --> Refinement["Model refines search query"]
    
    Synthesis --> FinalAnswer["Final Answer"]
    Refinement --> FinalAnswer
    
    FinalAnswer --> Checker["Agentic Checker<br/>agentic_checker()"]
```

**Sources:**
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:8-10]()
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:145-148]()

---

## Memory Management Evaluation

Memory management evaluation tests models' ability to maintain and manipulate persistent state across conversation turns using different memory backends.

### Memory Backend Types

BFCL V4 provides three distinct memory backend implementations, each testing different aspects of memory management:

| Backend | Implementation | Use Case | Category |
|---------|---------------|----------|----------|
| **Key-Value** | Simple dict | Basic state storage | `memory_kv` |
| **Vector** | FAISS + BM25 | Semantic retrieval | `memory_vector` |
| **Recursive Summarization** | NetworkX graph | Long-context compression | `memory_rec_sum` |

**Memory Backend Architecture:**

```mermaid
graph TB
    subgraph "Memory Categories"
        MemKVCat["memory_kv"]
        MemVecCat["memory_vector"]
        MemRecCat["memory_rec_sum"]
    end
    
    subgraph "Prerequisite System"
        PrereqConv["Prerequisite Conversations<br/>memory_prereq_conversation/"]
        
        PrereqConv --> PrereqKV["memory_kv_prereq_conversation.json"]
        PrereqConv --> PrereqVec["memory_vector_prereq_conversation.json"]
        PrereqConv --> PrereqRec["memory_rec_sum_prereq_conversation.json"]
    end
    
    subgraph "Backend Implementations"
        KVBackend["MemoryKV Class"]
        VecBackend["MemoryVector Class"]
        RecBackend["MemoryRecursiveSummarization"]
    end
    
    MemKVCat --> PrereqKV
    MemVecCat --> PrereqVec
    MemRecCat --> PrereqRec
```

**Sources:**
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py:94-103]()
- [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py:30-32]()
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example:20-22]()

### Prerequisite Conversations

Memory tests include **prerequisite conversations** that establish initial memory state before the main test begins. This simulates realistic scenarios where an agent has prior context.

**Prerequisite Loading Logic:**
The system handles memory prerequisite entries specifically during the response generation phase [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py:125-131](). Prerequisite entries are cleaned up and prepared before generation to ensure the model has the necessary state [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py:177]().

**Sources:**
- [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py:125-131]()
- [berkeley-function-call-leaderboard/bfcl_eval/_llm_response_generation.py:177]()
- [berkeley-function-call-leaderboard/bfcl_eval/utils.py:65-71]()

---

## Evaluation Pipeline

The agentic evaluation pipeline uses the `agentic_checker` to validate model responses. Unlike standard function calling, agentic evaluation focuses on whether the model eventually arrives at the correct answer after a series of steps [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:104-107]().

### Agentic Checker Flow

The evaluation process for an agentic entry follows these steps:
1. **Model Result Validation**: Ensures the model output is a list of responses [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:87-102]().
2. **Execution Decoding**: Decodes model results into executable function calls using the model handler's `decode_execute` method [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:115-117]().
3. **Last Message Extraction**: Identifies the last message in the sequence that is *not* a function call (the model's final answer to the user) [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:110-124]().
4. **Accuracy Validation**: Passes the final message and the ground truth to `agentic_checker` for validation [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:145-148]().

**Natural Language to Code Entity Space Mapping:**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuestion["'What is the capital of France?'"]
        ModelResponse["'The capital is Paris.'"]
    end

    subgraph "Code Entity Space"
        Handler["BaseHandler.decode_execute()"]
        Runner["_evaluate_single_agentic_entry()"]
        Checker["agentic_checker()"]
    end

    UserQuestion --> Runner
    Runner --> Handler
    Handler --> ModelResponse
    ModelResponse --> Checker
```

**Sources:**
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:72-163]()
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:115-117]()
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:145-148]()

---

## Scoring and Weighting

The agentic domain receives the **highest weight (40%)** in the overall accuracy calculation.

| Component | Weight |
|-----------|--------|
| Non-Live | 10% |
| Live | 10% |
| Irrelevance | 10% |
| Multi-Turn | 30% |
| **Agentic** | **40%** |

**Calculation Functions:**
Scores are aggregated per category and stored in the `score/` directory [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py:23](). The evaluation runner manages the generation of these scores by iterating through categories and calling the appropriate checkers [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:72-81]().

**Sources:**
- [berkeley-function-call-leaderboard/bfcl_eval/eval_checker/eval_runner.py:72-81]()
- [berkeley-function-call-leaderboard/bfcl_eval/constants/eval_config.py:23]()
- [berkeley-function-call-leaderboard/bfcl_eval/test_case_ids_to_generate.json.example:20-25]()

---

# Page: Contributing Models

# Contributing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [berkeley-function-call-leaderboard/CONTRIBUTING.md](berkeley-function-call-leaderboard/CONTRIBUTING.md)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py](berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/supported_models.py](berkeley-function-call-leaderboard/bfcl_eval/constants/supported_models.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/granite.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/granite.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/granite_3.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/granite_3.py)

</details>



This page provides technical guidance for adding new models to the Berkeley Function Call Leaderboard (BFCL). It covers the handler architecture, implementation requirements, configuration steps, and submission process. For general usage of BFCL commands, see [Getting Started](#2.1). For details on how the evaluation system works, see [Evaluation Process](#2.5).

## Overview

Adding a model to BFCL requires:
1. Creating a **handler class** that implements the model's inference logic.
2. Registering the model in **ModelConfig** with metadata and pricing.
3. Implementing **decode methods** to convert model outputs to standard formats.
4. Updating the supported models list in `supported_models.py`.

The system supports two inference modes:
- **Function-Calling (FC) Mode**: Models with native tool/function calling capabilities.
- **Prompting Mode**: Models that receive function definitions via system prompts and output calls as text.

Models can be integrated via **API calls** (proprietary/hosted services) or **local inference** (open-source models with vLLM/SGLang).

**Sources:** [berkeley-function-call-leaderboard/CONTRIBUTING.md:1-12](), [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py:72-77]()

## Handler Architecture

### Base Handler Hierarchy

The diagram below shows the relationship between the abstract base classes and specific implementations for both API and local models.

```mermaid
graph TB
    subgraph "Base Classes"
        BaseHandler["BaseHandler<br/>base_handler.py<br/>Abstract base for all handlers"]
        OSSHandler["OSSHandler<br/>base_oss_handler.py<br/>Extends BaseHandler for local models"]
    end
    
    subgraph "API-Based Handlers"
        OpenAIComp["OpenAICompletionsHandler<br/>openai_completion.py<br/>OpenAI-compatible API logic"]
        ClaudeHandler["ClaudeHandler<br/>claude.py<br/>Anthropic-specific implementation"]
        DeepSeekHandler["DeepSeekAPIHandler<br/>deepseek.py<br/>Extends OpenAICompletionsHandler"]
        QwenAPIHandler["QwenAPIHandler<br/>qwen.py<br/>Streaming response support"]
    end
    
    subgraph "Local Inference Handlers"
        GraniteHandler["GraniteFunctionCallingHandler<br/>granite.py<br/>Extends OSSHandler"]
        Granite3Handler["Granite3FCHandler<br/>granite_3.py<br/>Custom tool extraction"]
        FunctionGemma["FunctionGemmaHandler<br/>functiongemma.py<br/>Specialized control tokens"]
    end
    
    BaseHandler --> OpenAIComp
    BaseHandler --> ClaudeHandler
    BaseHandler --> OSSHandler
    
    OpenAIComp --> DeepSeekHandler
    OpenAIComp --> QwenAPIHandler
    
    OSSHandler --> GraniteHandler
    OSSHandler --> Granite3Handler
    OSSHandler --> FunctionGemma
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/model_handler/base_handler.py:1-49](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/base_oss_handler.py:1-10](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/granite.py:10-20](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py:43-58]()

### Handler Responsibilities

All handlers must implement methods for:

| Category | Methods | Purpose |
|----------|---------|---------|
| **Inference** | `_query_FC()` or `_query_prompting()` | Execute model API call with appropriate parameters. |
| **Pre-processing** | `_pre_query_processing_FC()` or `_pre_query_processing_prompting()` | Format test data before inference. |
| **Response Parsing** | `_parse_query_response_FC()` or `_parse_query_response_prompting()` | Extract model outputs and metadata (tokens, latency). |
| **Decoding** | `decode_ast()`, `decode_execute()` | Convert raw responses to evaluation formats. |
| **Message Management** | `add_first_turn_message_*()`, `_add_next_turn_user_message_*()` | Build multi-turn conversation history. |

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/model_handler/base_handler.py:50-100](), [berkeley-function-call-leaderboard/CONTRIBUTING.md:80-98]()

## Function-Calling vs Prompting Modes

The data flow differs significantly between native tool calling and prompt-based interaction.

```mermaid
graph LR
    subgraph "FC Mode (Native)"
        FCTest["Test Entry<br/>functions + question"]
        FCCompile["_compile_tools()<br/>Convert to JSON Schema"]
        FCQuery["_query_FC()<br/>'tools' parameter in API"]
        FCParse["_parse_query_response_FC()<br/>Extract tool_calls object"]
        FCDecode["decode_ast / decode_execute<br/>Standardized output"]
        
        FCTest --> FCCompile
        FCCompile --> FCQuery
        FCQuery --> FCParse
        FCParse --> FCDecode
    end
    
    subgraph "Prompting Mode"
        PromptTest["Test Entry<br/>functions + question"]
        PromptPreproc["_pre_query_processing_prompting()<br/>Format functions into string"]
        PromptQuery["_query_prompting()<br/>'messages' parameter only"]
        PromptParse["_parse_query_response_prompting()<br/>Extract text from content"]
        PromptDecode["decode_ast / decode_execute<br/>Parse from text strings"]
        
        PromptTest --> PromptPreproc
        PromptPreproc --> PromptQuery
        PromptQuery --> PromptParse
        PromptParse --> PromptDecode
    end
```

**Sources:** [berkeley-function-call-leaderboard/CONTRIBUTING.md:55-67](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/granite.py:23-48]()

### When to Use Each Mode

- **Function-Calling (FC) Mode** (`is_fc_model=True`): Use when the model has a native tool/function calling API (e.g., OpenAI GPT, Claude). These models typically use a dedicated `tools` section in the API request.
- **Prompting Mode** (`is_fc_model=False`): Use for models without native FC support or when evaluating the model's ability to follow function calling instructions provided in the system prompt.

**Sources:** [berkeley-function-call-leaderboard/CONTRIBUTING.md:59-63](), [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py:111-115]()

## API-Based Model Integration

### Step 1: Choose Base Handler
If your model is OpenAI-compatible, extend `OpenAICompletionsHandler`. Otherwise, extend `BaseHandler`.

### Step 2: Implement Constructor
Initialize the client with necessary credentials and base URLs.

### Step 3: Implement Decode Methods
The `decode_ast` method must convert raw responses into a structured list of dictionaries, while `decode_execute` converts them into callable function strings.

```python
# Example from Granite3FCHandler
@override
def decode_ast(self, result, language, has_tool_call_tag):
    # Expected format: [{func1:{param1:val1,...}},{func2:{param2:val2,...}}]
    if type(result) != list or any(type(item) != dict for item in result):
        raise ValueError(f"Model did not return a list of function calls: {result}")
    return result

@override
def decode_execute(self, result, has_tool_call_tag):
    if type(result) != list or any(type(item) != dict for item in result):
        raise ValueError(f"Model did not return a list of function calls: {result}")
    return convert_to_function_call(result)
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/granite_3.py:135-146](), [berkeley-function-call-leaderboard/CONTRIBUTING.md:83-97]()

## Local Model Integration

Local models require manual prompt formatting and response extraction logic.

### Implementing _format_prompt()
This method defines how the system prompt, tool definitions, and user messages are concatenated.

```python
# Example from GraniteFunctionCallingHandler
@override
def _format_prompt(self, messages, function):
    prompt_str = (
        "SYSTEM: You are a helpful assistant with access to the following function calls... "
        "\n<|function_call_library|>\n{functions_str}\n"
    )
    function = convert_to_tool(function, GORILLA_TO_OPENAPI, model_style=ModelStyle.OSSMODEL)
    functions_str = "\n".join([json.dumps(func) for func in function])
    prompt_str = prompt_str.replace("{functions_str}", functions_str)
    # ... append messages ...
    prompt_str += "ASSISTANT: "
    return prompt_str
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/granite.py:23-48]()

### Specialized Parsing (e.g., FunctionGemma)
Some models use custom control tokens that require specialized formatting logic. `FunctionGemmaHandler` implements a complex escaping and schema formatting system to match the model's training data.

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py:10-188]()

## ModelConfig Registration

Every model must be registered in `bfcl_eval/constants/model_config.py` using the `ModelConfig` dataclass.

### Configuration Fields

| Field | Description |
|-------|-------------|
| `model_name` | Identifier used in the API or Hugging Face. |
| `display_name` | Name displayed on the leaderboard. |
| `model_handler` | The handler class to use for this model. |
| `is_fc_model` | Boolean flag for FC vs Prompt mode. |
| `underscore_to_dot` | Set to `True` if the model does not support dots in function names. |

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py:81-97](), [berkeley-function-call-leaderboard/CONTRIBUTING.md:101-112]()

### Registration Example

```python
# From model_config.py
api_inference_model_map = {
    "gorilla-openfunctions-v2": ModelConfig(
        model_name="gorilla-openfunctions-v2",
        display_name="Gorilla-OpenFunctions-v2 (FC)",
        url="https://gorilla.cs.berkeley.edu/blogs/7_open_functions_v2.html",
        org="Gorilla LLM",
        license="Apache 2.0",
        model_handler=GorillaHandler,
        is_fc_model=True,
    ),
    # ...
}
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py:120-131]()

## Validation and Submission

1. **Update SUPPORTED_MODELS**: Add the model identifier string to `bfcl_eval/constants/supported_models.py`.
2. **Local Generation**: Run `bfcl generate --model <MODEL_ID>` to verify the inference pipeline.
3. **Local Evaluation**: Run `bfcl evaluate --model <MODEL_ID>` to verify the decoding logic.
4. **Pull Request**: Submit the new handler file and configuration changes.

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/constants/supported_models.py:15-190](), [berkeley-function-call-leaderboard/CONTRIBUTING.md:129-135]()

---

# Page: Gorilla Models and OpenFunctions

# Gorilla Models and OpenFunctions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [berkeley-function-call-leaderboard/bfcl_eval/data/README.md](berkeley-function-call-leaderboard/bfcl_eval/data/README.md)
- [data/README.md](data/README.md)
- [openfunctions/README.md](openfunctions/README.md)
- [openfunctions/inference_hosted.py](openfunctions/inference_hosted.py)
- [openfunctions/inference_local.py](openfunctions/inference_local.py)
- [openfunctions/openfunctions-v1/README.md](openfunctions/openfunctions-v1/README.md)
- [openfunctions/openfunctions_utils.py](openfunctions/openfunctions_utils.py)
- [openfunctions/requirements.txt](openfunctions/requirements.txt)
- [openfunctions/utils/java_parser.py](openfunctions/utils/java_parser.py)
- [openfunctions/utils/js_parser.py](openfunctions/utils/js_parser.py)

</details>



## Purpose and Scope

This document provides an overview of the Gorilla model family and the OpenFunctions system, which enable Large Language Models to formulate executable API calls from natural language instructions. The OpenFunctions models are fine-tuned LLMs specifically designed for function calling across multiple programming languages (Python, Java, JavaScript) and REST APIs.

This page covers the overall model architecture, capabilities, and evolution from v0 through v2. For detailed usage instructions and inference examples, see [Usage and Inference](#3.2). For information about model family capabilities and language support, see [OpenFunctions Model Family](#3.1). For evaluation of function calling capabilities, see [Berkeley Function Call Leaderboard (BFCL)](#2).

## Overview

OpenFunctions extends LLM chat completion to generate properly formatted, executable function calls given natural language queries and function documentation. The models are Apache 2.0 licensed and serve as open-source alternatives to proprietary function-calling APIs.

The models are hosted on Hugging Face under the `gorilla-llm` organization and available both as hosted endpoints and for local deployment. All OpenFunctions models maintain compatibility with OpenAI's function-calling API format while providing additional capabilities like relevance detection and multi-language support.

**Sources:** [README.md:41-58](), [openfunctions/README.md:1-21]()

## Model Family Evolution

The OpenFunctions family consists of three major versions, each adding significant capabilities:

```mermaid
graph LR
    subgraph "OpenFunctions v0"
        V0["gorilla-openfunctions-v0"]
        V0Caps["• Single function calling<br/>• Python support<br/>• Basic parameter handling"]
    end
    
    subgraph "OpenFunctions v1"
        V1["gorilla-openfunctions-v1"]
        V1Caps["• Parallel function execution<br/>• Multiple function selection<br/>• Python support"]
    end
    
    subgraph "OpenFunctions v2"
        V2["gorilla-openfunctions-v2"]
        V2Caps["• Multi-language support<br/>• Relevance detection<br/>• Parallel + Multiple combined<br/>• REST API support<br/>• Extended type systems"]
    end
    
    V0 --> V1
    V1 --> V2
    
    V0 -.- V0Caps
    V1 -.- V1Caps
    V2 -.- V2Caps
```

**Model Evolution and Capabilities**

| Model Version | HuggingFace ID | Key Capabilities |
|--------------|----------------|------------------|
| v0 | `gorilla-llm/gorilla-openfunctions-v0` | Single function calling with proper JSON formatting |
| v1 | `gorilla-llm/gorilla-openfunctions-v1` | + Parallel execution, multiple function selection |
| v2 | `gorilla-llm/gorilla-openfunctions-v2` | + Multi-language (Java/JS/REST), relevance detection, expanded type support |

**Sources:** [openfunctions/README.md:23-31](), [openfunctions/openfunctions-v1/README.md:11-17]()

## Core Capabilities

### Function Calling Modes

OpenFunctions v2 supports multiple execution patterns:

- **Single Function**: One function call per user query [openfunctions/README.md:28]()
- **Multiple Function**: Select the correct function from multiple options [openfunctions/README.md:13]()
- **Parallel Function**: Execute multiple calls of the same function with different parameters [openfunctions/README.md:14]()
- **Multiple & Parallel**: Combined capability to select and execute multiple different functions in parallel [openfunctions/README.md:15]()
- **Relevance Detection**: Recognize when no provided functions are relevant and respond appropriately [openfunctions/README.md:16]()

**Sources:** [openfunctions/README.md:12-20](), [openfunctions/README.md:23-29]()

### Multi-Language Support

OpenFunctions v2 natively supports four target languages with language-specific type systems:

**Python Types**
- `string`, `number`, `boolean`, `list`, `tuple`, `dict`, `Any` [openfunctions/README.md:17]()

**Java Types**
- Primitive types: `byte`, `short`, `int`, `float`, `double`, `long`, `boolean`, `char` [openfunctions/README.md:18]()
- Collections: `Array`, `ArrayList`, `Set`, `HashMap`, `Hashtable`, `Queue`, `Stack`, `Any` [openfunctions/README.md:18]()

**JavaScript Types**
- `String`, `Number`, `Bigint`, `Boolean`, `dict` (object), `Array`, `Date`, `Any` [openfunctions/README.md:19]()

**REST API**
- Native REST support [openfunctions/README.md:20]()

**Sources:** [openfunctions/README.md:17-20]()

### Parsing Infrastructure

The codebase includes language-specific parsers using tree-sitter for validation:

```mermaid
graph TB
    Input["Model Output String"]
    
    Dispatcher["parse_function_call()"]
    
    Input --> Dispatcher
    
    subgraph "Parser Cascade"
        PyParser["parse_python_function_call()"]
        JavaParser["parse_java_function_call()"]
        JSParser["parse_javascript_function_call()"]
        
        Dispatcher -->|"Try Python first"| PyParser
        PyParser -->|"On failure"| JavaParser
        JavaParser -->|"On failure"| JSParser
    end
    
    PyParser --> Output["Structured Function Call Dict"]
    JavaParser --> Output
    JSParser --> Output
    JSParser -->|"All fail"| Null["Return None"]
    
    subgraph "Tree-Sitter Components"
        PyTS["PYTHON_LANGUAGE"]
        JavaTS["JAVA_LANGUAGE"]
        JSTS["JS_LANGUAGE"]
        
        PyParser -.- PyTS
        JavaParser -.- JavaTS
        JSParser -.- JSTS
    end
```

**Parser Implementation**

The parsing cascade attempts Python first, then Java, then JavaScript, allowing the system to handle any supported language without explicit language detection:

- [openfunctions/openfunctions_utils.py:13-36]() - Main parsing dispatcher `parse_function_call`
- [openfunctions/utils/java_parser.py:10-147]() - `parse_java_function_call` using tree-sitter-java
- [openfunctions/utils/js_parser.py:10-60]() - `parse_javascript_function_call` using tree-sitter-javascript

Each parser extracts:
- Function name (including class/object qualifiers) [openfunctions/utils/java_parser.py:127-133]()
- Named parameters as key-value pairs [openfunctions/utils/java_parser.py:93-103]()
- Unnamed parameters as indexed values [openfunctions/utils/java_parser.py:104-113]()
- Complex types (arrays, objects, collections) [openfunctions/utils/java_parser.py:48-73]()

**Sources:** [openfunctions/openfunctions_utils.py:1-36](), [openfunctions/utils/java_parser.py:1-147](), [openfunctions/utils/js_parser.py:1-60]()

## Prompt Format and Response Structure

### Prompt Engineering

OpenFunctions uses a specific prompt format when running locally (hosted endpoints handle this automatically):

```mermaid
graph LR
    subgraph "Prompt Construction"
        System["System Message:<br/>AI programming assistant<br/>using Gorilla LLM"]
        FuncDocs["Function Documentation<br/>JSON-formatted"]
        UserQuery["User Query"]
        
        System --> Instruction["### Instruction: section"]
        FuncDocs --> FuncSection["<<function>> block"]
        UserQuery --> QuerySection["<<question>> block"]
        
        FuncSection --> Instruction
        QuerySection --> Instruction
        Instruction --> Response["### Response: marker"]
    end
```

The `get_prompt()` function constructs prompts as:

```python
# [openfunctions/inference_local.py:21]()
return f"{system}\n### Instruction: <<function>>{functions_string}\n<<question>>{user_query}\n### Response: "
```

When no functions are provided, the format simplifies to chat mode without the `<<function>>` block [openfunctions/inference_local.py:18-19]().

**Sources:** [openfunctions/README.md:156-173](), [openfunctions/inference_local.py:6-21]()

### Response Format

OpenFunctions v2 provides dual output formats for maximum compatibility:

```mermaid
graph TB
    ModelOutput["Model Raw Output"]
    
    Parser["format_response()"]
    
    ModelOutput --> Parser
    
    subgraph "Dual Format Output"
        StringFormat["Function Call String<br/>get_current_weather(location='Boston, MA')"]
        JSONFormat["OpenAI-Compatible JSON<br/>{name: 'get_current_weather',<br/>arguments: {location: 'Boston, MA'}}"]
    end
    
    Parser --> StringFormat
    Parser --> JSONFormat
    
    subgraph "Parsing Steps"
        Strip["strip_function_calls()<br/>Split by <<function>> delimiter"]
        ParseCall["parse_function_call()<br/>AST parsing per language"]
        
        Parser --> Strip
        Strip --> ParseCall
        ParseCall --> JSONFormat
    end
    
    StringFormat --> UserCode["User Application"]
    JSONFormat --> UserCode
```

The response structure includes:
- `content`: Human-readable function call string [openfunctions/README.md:94]()
- `function_call`: OpenAI-compatible JSON object(s) with `name` and `arguments` fields [openfunctions/README.md:95-108]()

**Sources:** [openfunctions/README.md:85-119](), [openfunctions/inference_local.py:24-52]()

## Deployment Architecture

```mermaid
graph TB
    subgraph "Deployment Options"
        direction TB
        
        Hosted["Hosted Endpoint<br/>luigi.millennium.berkeley.edu:8000/v1"]
        Local["Local Inference<br/>HuggingFace Transformers + Pipeline"]
        SelfHost["Self-Hosted Server<br/>FastAPI + uvicorn"]
    end
    
    subgraph "Client Applications"
        OpenAIClient["OpenAI Python Client<br/>openai.ChatCompletion.create()"]
        DirectInference["Direct Model Inference<br/>model.generate()"]
    end
    
    subgraph "Model Source"
        HF["HuggingFace Hub<br/>gorilla-llm/gorilla-openfunctions-v2"]
    end
    
    HF --> Hosted
    HF --> Local
    HF --> SelfHost
    
    OpenAIClient --> Hosted
    OpenAIClient --> SelfHost
    DirectInference --> Local
    
    Hosted --> API["OpenAI-Compatible API"]
    SelfHost --> API
    Local --> Pipeline["Transformers Pipeline"]
```

### Hosted Endpoint

The Berkeley-hosted endpoint provides immediate access:

- Base URL: `http://luigi.millennium.berkeley.edu:8000/v1` [openfunctions/inference_hosted.py:5]()
- Model: `gorilla-openfunctions-v2` [openfunctions/inference_hosted.py:40]()
- API Key: `"EMPTY"` [openfunctions/inference_hosted.py:4]()

**Sources:** [openfunctions/README.md:42-59](), [openfunctions/inference_hosted.py:1-52]()

### Local Inference

Local deployment uses HuggingFace Transformers:

- Model ID: `gorilla-llm/gorilla-openfunctions-v2` [openfunctions/inference_local.py:59]()
- Pipeline: `text-generation` [openfunctions/inference_local.py:67-75]()
- Device: Auto-detected CUDA/CPU [openfunctions/inference_local.py:55-56]()

**Sources:** [openfunctions/inference_local.py:54-112](), [openfunctions/requirements.txt:1-9]()

## Integration with BFCL

OpenFunctions models are evaluated on the Berkeley Function Calling Leaderboard (BFCL):

```mermaid
graph LR
    subgraph "Model Training"
        APIBench["APIBench Dataset"]
        Training["Fine-Tuning Process"]
        
        APIBench --> Training
    end
    
    Training --> OFv2["OpenFunctions v2<br/>gorilla-openfunctions-v2"]
    
    subgraph "BFCL Evaluation"
        TestData["BFCL Test Categories<br/>Non-live, Live, Multi-turn<br/>Agentic, Irrelevance"]
        Handlers["Model Handlers<br/>API + OSS Models"]
        Checkers["Evaluation Checkers<br/>AST, Executable, etc."]
        
        TestData --> Handlers
        Handlers --> Checkers
    end
    
    OFv2 --> Handlers
    External["Other Models<br/>GPT-4, Claude, etc."] --> Handlers
    
    Checkers --> Leaderboard["Public Leaderboard<br/>Ranked Performance"]
```

The leaderboard evaluates OpenFunctions against:
- **Python**: Simple, Multiple, Parallel, Parallel Multiple [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:114-122]()
- **Non-Python**: Java, JavaScript, REST, SQL [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:126-128]()
- **Agentic**: Web search and memory management (40% weight) [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:22]()

**Sources:** [README.md:52-53](), [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:6-23]()

## Relationship to Ecosystem Components

| Component | Relationship | Details |
|-----------|-------------|---------|
| **APIBench** | Training Data | Largest collection of APIs for training [README.md:45]() |
| **BFCL** | Evaluation | Live leaderboard for tool-calling evaluation [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:9]() |
| **GoEx** | Execution | Runtime for LLM-generated actions [README.md:25]() |
| **RAFT** | Enhancement | Domain-specific RAG adaptation [README.md:28]() |

**Sources:** [README.md:25-58]()

## Response Parsing Utilities

### Function Call Extraction

The `strip_function_calls()` utility extracts individual function calls from model output by splitting on the `<<function>>` delimiter (`FN_CALL_DELIMITER`) [openfunctions/openfunctions_utils.py:5-11]().

### Multi-Language Parsing

The `parse_function_call()` function attempts parsing in order:
1. `parse_python_function_call` [openfunctions/openfunctions_utils.py:20]()
2. `parse_java_function_call` [openfunctions/openfunctions_utils.py:24]()
3. `parse_javascript_function_call` [openfunctions/openfunctions_utils.py:31]()

**Sources:** [openfunctions/openfunctions_utils.py:1-36]()

## Version Compatibility

All OpenFunctions versions maintain API compatibility. Responses from all versions follow the same format, ensuring backward compatibility for applications upgrading from v0/v1 to v2 [openfunctions/README.md:23-29]().

**Sources:** [openfunctions/README.md:36-59](), [openfunctions/openfunctions-v1/README.md:20-45]()

---

# Page: OpenFunctions Model Family

# OpenFunctions Model Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [berkeley-function-call-leaderboard/bfcl_eval/data/README.md](berkeley-function-call-leaderboard/bfcl_eval/data/README.md)
- [data/README.md](data/README.md)
- [openfunctions/README.md](openfunctions/README.md)
- [openfunctions/openfunctions-v1/README.md](openfunctions/openfunctions-v1/README.md)
- [openfunctions/requirements.txt](openfunctions/requirements.txt)
- [openfunctions/utils/java_parser.py](openfunctions/utils/java_parser.py)
- [openfunctions/utils/js_parser.py](openfunctions/utils/js_parser.py)

</details>



The OpenFunctions model family is a series of Apache 2.0 licensed large language models that enable function calling capabilities through natural language instructions. The family consists of three generations (v0, v1, v2) that progressively add capabilities for formulating executable API calls from natural language queries and API context.

All models are hosted on Hugging Face under the `gorilla-llm` organization:
- `gorilla-llm/gorilla-openfunctions-v0`
- `gorilla-llm/gorilla-openfunctions-v1`
- `gorilla-llm/gorilla-openfunctions-v2`

Sources: [README.md:31-36](), [openfunctions/README.md:23-31](), [openfunctions/openfunctions-v1/README.md:1-17]()

## Model Evolution and Capabilities

The OpenFunctions family evolved through three major releases, each adding significant capabilities:

**OpenFunctions Model Evolution**

```mermaid
graph LR
    subgraph "v0: Basic Function Calling"
        v0["gorilla-openfunctions-v0<br/>Nov 2023"]
        v0Cap["• Single function execution<br/>• Proper JSON formatting<br/>• Python parameter types"]
    end
    
    subgraph "v1: Parallel Execution"
        v1["gorilla-openfunctions-v1<br/>Nov 2023"]
        v1Cap["• Parallel function calls<br/>• Multiple function selection<br/>• N calls with different params"]
    end
    
    subgraph "v2: Multi-Language & Relevance"
        v2["gorilla-openfunctions-v2<br/>Feb 2024"]
        v2Cap["• Python + Java + JavaScript + REST<br/>• Relevance detection<br/>• Complex data types<br/>• Multiple & parallel combined"]
    end
    
    v0 --> v1
    v1 --> v2
    v0 --> v0Cap
    v1 --> v1Cap
    v2 --> v2Cap
```

Sources: [README.md:30-31](), [openfunctions/README.md:23-28](), [openfunctions/openfunctions-v1/README.md:11-16]()

### Capability Comparison Matrix

| Capability | v0 | v1 | v2 |
|------------|----|----|-----|
| Single function calling | ✓ | ✓ | ✓ |
| Multiple function selection | ✗ | ✓ | ✓ |
| Parallel function execution | ✗ | ✓ | ✓ |
| Multiple & parallel combined | ✗ | ✗ | ✓ |
| Relevance detection | ✗ | ✗ | ✓ |
| Python support | ✓ | ✓ | ✓ |
| Java support | ✗ | ✗ | ✓ |
| JavaScript support | ✗ | ✗ | ✓ |
| REST API support | ✗ | ✗ | ✓ |
| Complex data types | Basic | Basic | Extended |

Sources: [openfunctions/README.md:12-21](), [openfunctions/openfunctions-v1/README.md:11-16]()

## OpenFunctions v0: Basic Function Calling

The initial release (November 2023) provides foundational function calling capabilities with proper JSON formatting.

### v0 Capabilities

- **Single function execution**: Given a function definition and user intent, generates properly formatted JSON with correct arguments [openfunctions/README.md:28]().
- **Python type support**: Basic Python parameter types including `string`, `number`, `boolean` [openfunctions/README.md:17]().
- **JSON output formatting**: Generates syntactically correct function call JSON.

### v0 Prompt Format

The v0 model uses a simple prompt structure defined in [openfunctions/openfunctions-v1/README.md:75-80]():

```
USER: <<question>> {user_query} <<function>> {functions_json}
ASSISTANT: 
```

Example usage:
```python
query = "Call me an Uber ride type 'Plus' in Berkeley at zipcode 94704 in 10 minutes"
# Expected output: uber.ride(loc="berkeley", type="plus", time=10)
```

Sources: [openfunctions/openfunctions-v1/README.md:11-66]()

## OpenFunctions v1: Parallel and Multiple Functions

Version 1 (November 2023) extends v0 with the ability to call multiple functions in parallel and select from multiple function options [openfunctions/README.md:27]().

### v1 Capabilities

- **Parallel function execution**: Call the same function N times with different parameter values in a single generation [openfunctions/README.md:14]().
- **Multiple function selection**: Choose the appropriate function from multiple provided function definitions [openfunctions/README.md:13]().
- **Combined selection and execution**: Select and invoke the correct function from multiple options.

### v1 Usage Pattern

The v1 model maintains the same prompt format as v0 but can generate multiple function calls:

```python
# Query requiring parallel calls
query = "What's the weather in Boston and San Francisco?"

# v1 can generate:
# get_current_weather(location='Boston, MA'), get_current_weather(location='San Francisco, CA')
```

Sources: [openfunctions/openfunctions-v1/README.md:1-66](), [openfunctions/README.md:27-28]()

## OpenFunctions v2: Multi-Language and Relevance Detection

Version 2 (February 2024) represents the most advanced model with multi-language support, expanded data types, and relevance detection capabilities [openfunctions/README.md:1-21]().

### v2 Capabilities

**Multi-Language Support:**
- **Python**: `string, number, boolean, list, tuple, dict, Any` [openfunctions/README.md:17]().
- **Java**: `byte, short, int, float, double, long, boolean, char, Array, ArrayList, Set, HashMap, Hashtable, Queue, Stack, Any` [openfunctions/README.md:18]().
- **JavaScript**: `String, Number, Bigint, Boolean, dict (object), Array, Date, Any` [openfunctions/README.md:19]().
- **REST**: Native REST API support [openfunctions/README.md:20]().

**Advanced Features:**
- **Multiple & parallel combined**: Both capabilities in single generation [openfunctions/README.md:15]().
- **Relevance detection**: Determines when to chat vs when to invoke functions [openfunctions/README.md:16]().
- **Enhanced data type support**: Complex nested structures and language-specific types.

### v2 Prompt Format

The v2 model uses an enhanced prompt format defined in `get_prompt` [openfunctions/README.md:157-173]():

```python
system = "You are an AI programming assistant, utilizing the Gorilla LLM model..."
if len(functions) == 0:
    return f"{system}\n### Instruction: <<question>> {user_query}\n### Response: "
functions_string = json.dumps(functions)
return f"{system}\n### Instruction: <<function>>{functions_string}\n<<question>>{user_query}\n### Response: "
```

### v2 Output Format

OpenFunctions v2 provides both string and OpenAI-compatible JSON output [openfunctions/README.md:87-115]():

**String format** (backward compatible):
```
get_current_weather(location='Boston, MA'), get_current_weather(location='San Francisco, CA')
```

**JSON format** (OpenAI compatible):
```json
{
  "message": {
    "function_call": [
      {
        "name": "get_current_weather",
        "arguments": {"location": "Boston, MA"}
      },
      {
        "name": "get_current_weather",
        "arguments": {"location": "San Francisco, CA"}
      }
    ]
  }
}
```

Sources: [openfunctions/README.md:1-119]()

## Language Support and Data Types

OpenFunctions v2 supports four languages with extensive data type coverage:

| Language | Supported Data Types | Special Features |
|----------|---------------------|------------------|
| **Python** | `string, number, boolean, list, tuple, dict, Any` | Universal fallback with `Any` type |
| **Java** | `byte, short, int, float, double, long, boolean, char, Array, ArrayList, Set, HashMap, Hashtable, Queue, Stack, Any` | Object creation expressions, collection types |
| **JavaScript** | `String, Number, Bigint, Boolean, dict (object), Array, Date, Any` | Object literals, Date handling |
| **REST** | Path parameters, query parameters, headers | Native REST support |

Sources: [openfunctions/README.md:17-20]()

## Function Call Processing Architecture

The OpenFunctions system uses a multi-stage pipeline to process natural language queries into executable function calls across multiple programming languages.

**OpenFunctions Processing Pipeline**

```mermaid
graph TB
    UserQuery["User Natural Language Query<br/>+ Function Definitions"]
    
    subgraph "Prompt Construction"
        GetPrompt["get_prompt()<br/>openfunctions/README.md:157"]
        SystemMsg["System Message:<br/>'You are an AI programming assistant...'"]
        FunctionFormat["Format: <<function>>{json}<<question>>{query}"]
    end
    
    subgraph "Model Inference"
        ModelV0["gorilla-openfunctions-v0"]
        ModelV1["gorilla-openfunctions-v1"]
        ModelV2["gorilla-openfunctions-v2"]
        Pipeline["pipeline('text-generation')<br/>transformers/AutoModelForCausalLM"]
    end
    
    subgraph "Response Processing"
        FormatResponse["format_response()<br/>openfunctions/README.md:181"]
        StripCalls["strip_function_calls()<br/>openfunctions/openfunctions_utils.py:7"]
        ParseCall["parse_function_call()<br/>openfunctions/openfunctions_utils.py:13"]
    end
    
    subgraph "Language Parser Cascade"
        PythonParser["Python Parser Logic"]
        JavaParser["parse_java_function_call<br/>utils/java_parser.py:10"]
        JSParser["parse_javascript_function_call<br/>utils/js_parser.py:10"]
    end
    
    subgraph "Tree-Sitter Infrastructure"
        TreeSitterJava["tree_sitter_java==0.21.0<br/>JAVA_LANGUAGE"]
        TreeSitterJS["tree_sitter_javascript==0.21.4<br/>JS_LANGUAGE"]
    end
    
    subgraph "Output"
        StringOut["Function Call String<br/>weather(location='Boston')"]
        JSONOut["OpenAI JSON<br/>{'name': 'weather', 'arguments': {...}}"]
    end
    
    UserQuery --> GetPrompt
    GetPrompt --> SystemMsg
    GetPrompt --> FunctionFormat
    FunctionFormat --> Pipeline
    
    Pipeline --> ModelV0
    Pipeline --> ModelV1
    Pipeline --> ModelV2
    
    ModelV2 --> FormatResponse
    FormatResponse --> StripCalls
    StripCalls --> ParseCall
    
    ParseCall --> PythonParser
    PythonParser -->|Fail| JavaParser
    JavaParser -->|Fail| JSParser
    
    JavaParser --> TreeSitterJava
    JSParser --> TreeSitterJS
    
    PythonParser --> StringOut
    JavaParser --> StringOut
    JSParser --> StringOut
    
    ParseCall --> JSONOut
```

Sources: [openfunctions/README.md:152-241](), [openfunctions/openfunctions_utils.py:1-36](), [openfunctions/requirements.txt:1-9]()

### Multi-Language Parser Architecture

The system uses a fallback cascade implemented in `parse_function_call()` [openfunctions/openfunctions_utils.py:13-36]():

1. **Python parsing** (primary): Attempts to parse as Python function call.
2. **Java parsing** (fallback 1): If Python fails, tries Java parsing with Tree-sitter [openfunctions/utils/java_parser.py:10]().
3. **JavaScript parsing** (fallback 2): If Java fails, tries JavaScript parsing [openfunctions/utils/js_parser.py:10]().
4. **Return None**: If all parsers fail, returns `None`.

Sources: [openfunctions/openfunctions_utils.py:5-36]()

### Java Parser Implementation

The Java parser in [openfunctions/utils/java_parser.py:10-147]() uses Tree-sitter to parse complex method invocations:

**Supported Java Constructs:**
- Method invocations with class prefixes: `ClassName.methodName()` [openfunctions/utils/java_parser.py:131]().
- Object creation: `new Object[]{}`, `new ArrayList<>()` [openfunctions/utils/java_parser.py:48-69]().
- Collection types: `ArrayList, Set, HashMap, Hashtable, Queue, Stack` [openfunctions/README.md:18]().
- Named and unnamed parameters [openfunctions/utils/java_parser.py:93-113]().

**Parser Structure:**
- `JAVA_LANGUAGE`: Tree-sitter language object from `tree_sitter_java` [openfunctions/utils/java_parser.py:5]().
- `parse_java_function_call()`: Main parsing function [openfunctions/utils/java_parser.py:10]().
- `traverse_node()`: Recursively extracts text from AST nodes [openfunctions/utils/java_parser.py:34]().
- `extract_arguments()`: Processes method arguments into parameter dictionary [openfunctions/utils/java_parser.py:80]().

Sources: [openfunctions/utils/java_parser.py:1-188]()

### JavaScript Parser Implementation

The JavaScript parser in [openfunctions/utils/js_parser.py:10-61]() handles JavaScript function calls and data types:

**Supported JavaScript Constructs:**
- Assignment expressions: `param=value` [openfunctions/utils/js_parser.py:21]().
- Boolean literals: `true`, `false` [openfunctions/utils/js_parser.py:34]().
- Identifiers and object references.
- Object literals and Arrays [openfunctions/README.md:19]().

**Parser Structure:**
- `JS_LANGUAGE`: Tree-sitter language object from `tree_sitter_javascript` [openfunctions/utils/js_parser.py:5]().
- `parse_javascript_function_call()`: Main parsing function [openfunctions/utils/js_parser.py:10]().
- `extract_arguments()`: Processes named and unnamed arguments [openfunctions/utils/js_parser.py:18]().

Sources: [openfunctions/utils/js_parser.py:1-88]()

## Deployment Options

OpenFunctions models support hosted API, local inference, and self-hosted servers.

### Hosted API (OpenAI-Compatible)

**Hosted API Deployment Architecture**

```mermaid
graph LR
    Client["Client Application<br/>openai.ChatCompletion.create()"]
    
    subgraph "Berkeley Hosted Service"
        Endpoint["luigi.millennium.berkeley.edu:8000/v1<br/>OpenAI-compatible endpoint"]
        V0Model["gorilla-openfunctions-v0"]
        V1Model["gorilla-openfunctions-v1"]
        V2Model["gorilla-openfunctions-v2"]
    end
    
    subgraph "Response Format"
        StringResp["choices[0].message.content<br/>Function call string"]
        JSONResp["choices[0].message.function_call<br/>OpenAI JSON format"]
    end
    
    Client -->|"model='gorilla-openfunctions-v2'"| Endpoint
    Endpoint --> V0Model
    Endpoint --> V1Model
    Endpoint --> V2Model
    
    V2Model --> StringResp
    V2Model --> JSONResp
```

The hosted endpoint at `luigi.millennium.berkeley.edu:8000/v1` serves all three model versions and handles prompt formatting in the backend [openfunctions/README.md:48]().

Sources: [openfunctions/README.md:33-59](), [openfunctions/openfunctions-v1/README.md:29-45]()

### Self-Hosted Server

The self-hosted deployment uses FastAPI with uvicorn to create an OpenAI-compatible server [openfunctions/openfunctions-v1/README.md:150-181]():

**Server Components:**
- **FastAPI app**: Provides endpoint for `ChatCompletionRequest` [openfunctions/openfunctions-v1/README.md:181]().
- **ChatCompletionRequest**: Pydantic model for request validation [openfunctions/openfunctions-v1/README.md:174]().
- **Model pipeline**: HuggingFace transformers pipeline with local model [openfunctions/openfunctions-v1/README.md:187-212]().

Sources: [openfunctions/openfunctions-v1/README.md:150-243]()

## Dependencies and Requirements

The system requires specific dependencies for model inference and multi-language parsing:

| Component | Dependency | Purpose |
|-----------|------------|---------|
| Model Inference | `torch>=2.0.0`, `transformers>=4.31.0` | Core LLM functionality |
| API Compatibility | `openai==0.28.0` | OpenAI-compatible interface |
| Language Parsing | `tree-sitter==0.21.3` | Abstract syntax tree parsing |
| Java Support | `tree-sitter-java==0.21.0` | Java function call parsing |
| JavaScript Support | `tree-sitter-javascript==0.21.4` | JavaScript function call parsing |

Sources: [openfunctions/requirements.txt:1-9]()

---

# Page: Usage and Inference

# Usage and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gorilla/requirements.txt](gorilla/requirements.txt)
- [openfunctions/README.md](openfunctions/README.md)
- [openfunctions/inference_hosted.py](openfunctions/inference_hosted.py)
- [openfunctions/inference_local.py](openfunctions/inference_local.py)
- [openfunctions/openfunctions_utils.py](openfunctions/openfunctions_utils.py)
- [openfunctions/requirements.txt](openfunctions/requirements.txt)
- [openfunctions/utils/java_parser.py](openfunctions/utils/java_parser.py)
- [openfunctions/utils/js_parser.py](openfunctions/utils/js_parser.py)

</details>



## Purpose

This document covers the practical aspects of using OpenFunctions models for inference. It explains the three primary deployment modes (hosted API, local execution, self-hosted), prompt formatting requirements, and response parsing mechanisms. For information about the OpenFunctions model family and their capabilities, see [OpenFunctions Model Family](#3.1). For evaluation and benchmarking, see [Berkeley Function Call Leaderboard (BFCL)](#2).

---

## Deployment Architecture Overview

OpenFunctions models can be deployed in three configurations, each suited for different use cases:

```mermaid
graph TB
    User["User Application"]
    
    subgraph "Deployment Mode 1: Hosted API"
        HostedEndpoint["luigi.millennium.berkeley.edu:8000/v1"]
        HostedModel["OpenFunctions v2<br/>Managed by Berkeley"]
    end
    
    subgraph "Deployment Mode 2: Local Execution"
        LocalPipeline["transformers.pipeline"]
        LocalModel["Model from HuggingFace<br/>gorilla-llm/gorilla-openfunctions-v2"]
        LocalTokenizer["AutoTokenizer"]
    end
    
    subgraph "Deployment Mode 3: Self-Hosted Server"
        FastAPIServer["FastAPI Server<br/>@app.post('/chat/completions')"]
        ServerPipeline["transformers.pipeline"]
        ServerModel["Model from HuggingFace"]
    end
    
    User -->|"openai.ChatCompletion.create"| HostedEndpoint
    User -->|"Direct inference"| LocalPipeline
    User -->|"openai.ChatCompletion.create"| FastAPIServer
    
    HostedEndpoint --> HostedModel
    LocalPipeline --> LocalModel
    LocalPipeline --> LocalTokenizer
    FastAPIServer --> ServerPipeline
    ServerPipeline --> ServerModel
```

**Sources:** [openfunctions/README.md:33-114](), [openfunctions/inference_hosted.py:4-5](), [openfunctions/inference_local.py:54-75]()

---

## Hosted API Usage

The Berkeley-hosted inference endpoint provides an OpenAI-compatible API that requires no local setup. This is the fastest way to start using OpenFunctions.

### Connection Configuration

```python
import openai

openai.api_key = "EMPTY"
openai.api_base = "http://luigi.millennium.berkeley.edu:8000/v1"
```

The hosted endpoint uses OpenAI's client library (specifically version `0.28.1`) but does not require an API key. The base URL points to the Berkeley-hosted server running OpenFunctions v2.

**Sources:** [openfunctions/README.md:38-48](), [openfunctions/inference_hosted.py:4-5]()

### Making Function Calls

The hosted API follows OpenAI's function calling interface:

```python
completion = openai.ChatCompletion.create(
    model="gorilla-openfunctions-v2",
    temperature=0.0,
    messages=[{"role": "user", "content": user_query}],
    functions=function_definitions,
    function_call="auto"
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | string | Model identifier: "gorilla-openfunctions-v0", "gorilla-openfunctions-v1", or "gorilla-openfunctions-v2" [openfunctions/README.md:24-28]() |
| `temperature` | float | Controls randomness (0.0 = deterministic) [openfunctions/README.md:52]() |
| `messages` | list[dict] | Conversation history with role and content [openfunctions/README.md:53]() |
| `functions` | list[dict] | Function definitions in OpenAI format [openfunctions/README.md:54]() |
| `function_call` | string | "auto" (default) or specific function name [openfunctions/inference_hosted.py:43]() |

**Sources:** [openfunctions/README.md:46-56](), [openfunctions/inference_hosted.py:39-44]()

### Response Structure

The hosted API returns responses with dual formats:

```python
{
  "index": 0,
  "message": {
    "role": "assistant",
    "content": "get_current_weather(location='Boston, MA'), get_current_weather(location='San Francisco, CA')",
    "function_call": [
      {
        "name": "get_current_weather",
        "arguments": {"location": "Boston, MA"}
      },
      {
        "name": "get_current_weather",
        "arguments": {"location": "San Francisco, CA"}
      }
    ]
  },
  "finish_reason": "stop"
}
```

- **`content`**: Human-readable string format with named arguments [openfunctions/README.md:94]().
- **`function_call`**: OpenAI-compatible JSON format (list for parallel calls, single dict otherwise) [openfunctions/README.md:95-108]().

**Sources:** [openfunctions/README.md:85-116](), [openfunctions/inference_hosted.py:46-49]()

---

## Local Execution

Local execution provides full control over the inference process and eliminates network latency. This approach loads the model from HuggingFace and runs inference using the `transformers` library.

### Model Loading

```python
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch

device = "cuda:0" if torch.cuda.is_available() else "cpu"
torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32

model_id = "gorilla-llm/gorilla-openfunctions-v2"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=torch_dtype, 
    low_cpu_mem_usage=True
)
model.to(device)
```

The model is loaded in `float16` precision when CUDA is available to reduce memory usage [openfunctions/inference_local.py:56](). The `low_cpu_mem_usage=True` flag enables efficient loading for large models [openfunctions/inference_local.py:61]().

**Sources:** [openfunctions/inference_local.py:54-64]()

### Pipeline Configuration

```python
pipe = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=128,
    batch_size=16,
    torch_dtype=torch_dtype,
    device=device,
)
```

The pipeline is configured with:
- **`max_new_tokens`**: Maximum length of generated function call (128 is typically sufficient) [openfunctions/inference_local.py:71]().
- **`batch_size`**: Number of sequences to process simultaneously [openfunctions/inference_local.py:72]().

**Sources:** [openfunctions/inference_local.py:66-75]()

### Prompt Formatting: get_prompt

Local execution requires manual prompt formatting using the `get_prompt` function:

```python
def get_prompt(user_query: str, functions: list = []) -> str:
    system = "You are an AI programming assistant, utilizing the Gorilla LLM model..."
    if len(functions) == 0:
        return f"{system}\n### Instruction: <<question>> {user_query}\n### Response: "
    functions_string = json.dumps(functions)
    return f"{system}\n### Instruction: <<function>>{functions_string}\n<<question>>{user_query}\n### Response: "
```

The `<<function>>` and `<<question>>` delimiters are critical for the model to correctly parse the input components [openfunctions/inference_local.py:21]().

**Sources:** [openfunctions/inference_local.py:6-21](), [openfunctions/README.md:157-173]()

### Response Parsing: format_response

The `format_response` function in `inference_local.py` extracts function calls from the model's raw output using a multi-language parsing logic.

```mermaid
graph TB
    RawOutput["Raw Model Output:<br/>...### Response: <<function>>fn1(...)<<function>>fn2(...)"]
    
    Strip["strip_function_calls:<br/>Split on '<<function>>' delimiter"]
    Parse["parse_function_call:<br/>Language-specific parsing"]
    
    subgraph "Language Parsers"
        PyParser["parse_python_function_call<br/>(from utils.python_parser)"]
        JavaParser["parse_java_function_call<br/>(from utils.java_parser)"]
        JSParser["parse_javascript_function_call<br/>(from utils.js_parser)"]
    end
    
    Output["Output:<br/>fn_call_string, function_call_dict"]
    
    RawOutput --> Strip
    Strip --> Parse
    Parse --> PyParser
    PyParser -->|Success| Output
    PyParser -->|Fail| JavaParser
    JavaParser -->|Success| Output
    JavaParser -->|Fail| JSParser
    JSParser --> Output
```

**Sources:** [openfunctions/inference_local.py:24-52](), [openfunctions/openfunctions_utils.py:1-36]()

---

## Response Parsing and Multi-Language Support

OpenFunctions outputs are parsed using `tree-sitter`-based parsers that support Python, Java, and JavaScript function calls.

### strip_function_calls

Extracts individual function call strings from the model output by splitting on the `FN_CALL_DELIMITER` (`<<function>>`).

```python
def strip_function_calls(content: str) -> list[str]:
    return [element.strip() for element in content.split(FN_CALL_DELIMITER)[2:] if element.strip()]
```

**Sources:** [openfunctions/openfunctions_utils.py:5-11]()

### parse_function_call

Attempts to parse a function call string using language-specific parsers in a cascading sequence defined in `openfunctions_utils.py`.

```python
def parse_function_call(call: str) -> dict[str, any]:
    try:
        return parse_python_function_call(call)
    except Exception:
        try:
            java_result = parse_java_function_call(call)
            # ... checks and fallback to javascript
```

**Sources:** [openfunctions/openfunctions_utils.py:13-36]()

### Language-Specific Parsers

#### Java Parser (`java_parser.py`)

Uses `tree-sitter-java` to parse Java method invocations [openfunctions/utils/java_parser.py:5-8](). It extracts:
- **Function Name**: Combines class name and method name if present (e.g., `FileSystemsTest.execute`) [openfunctions/utils/java_parser.py:127-133]().
- **Parameters**: Handles named assignments (e.g., `node=testRootNode`) and unnamed parameters [openfunctions/utils/java_parser.py:93-113]().
- **Complex Types**: Supports `array_creation_expression`, `object_creation_expression` (e.g., `new ArrayList<>`), and `set` [openfunctions/utils/java_parser.py:48-73]().

**Sources:** [openfunctions/utils/java_parser.py:10-146]()

#### JavaScript Parser (`js_parser.py`)

Uses `tree-sitter-javascript` to parse JS function calls [openfunctions/utils/js_parser.py:5-8]().
- **Named Arguments**: Extracts assignments within arguments as keys [openfunctions/utils/js_parser.py:21-32]().
- **Identifiers**: Handles standard JS identifiers and boolean values like `true` [openfunctions/utils/js_parser.py:34-42]().

**Sources:** [openfunctions/utils/js_parser.py:10-60]()

---

## Output Format Handling

OpenFunctions models produce outputs in two formats simultaneously:

### String Format
Human-readable format with explicit parameter names: `"get_current_weather(location='Boston, MA')"` [openfunctions/README.md:94]().

### OpenAI-Compatible JSON Format
Structured format matching OpenAI's `function_call` response [openfunctions/README.md:95-108]().

**Sources:** [openfunctions/README.md:87-118](), [openfunctions/inference_local.py:36-52]()

---

## Dependencies and Requirements

### Core Dependencies
```
torch>=2.0.0
transformers>=4.31.0
openai==0.28.0
```

### Tree-Sitter Dependencies
Used for robust parsing of generated function calls across languages:
```
tree-sitter==0.21.3
tree-sitter-java==0.21.0
tree-sitter-javascript==0.21.4
```

**Sources:** [openfunctions/requirements.txt:1-9](), [gorilla/requirements.txt:1-3]()

---

# Page: Gorilla Base Models and APIBench

# Gorilla Base Models and APIBench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/push-apizoo-updates.yml](.github/workflows/push-apizoo-updates.yml)
- [.github/workflows/validate-apizoo-contribution.yml](.github/workflows/validate-apizoo-contribution.yml)
- [README.md](README.md)
- [berkeley-function-call-leaderboard/bfcl_eval/data/README.md](berkeley-function-call-leaderboard/bfcl_eval/data/README.md)
- [data/README.md](data/README.md)
- [data/apizoo/KubernetesAPI.JSON](data/apizoo/KubernetesAPI.JSON)
- [data/apizoo/KubernetesPodPodTemplateAPI.json](data/apizoo/KubernetesPodPodTemplateAPI.json)
- [data/apizoo/Salesforce API in REST Format.JSON](data/apizoo/Salesforce API in REST Format.JSON)
- [gorilla/requirements.txt](gorilla/requirements.txt)
- [openfunctions/openfunctions-v1/README.md](openfunctions/openfunctions-v1/README.md)

</details>



The Gorilla project establishes a robust ecosystem for Large Language Models (LLMs) to interact with massive numbers of APIs accurately. While recent iterations like **OpenFunctions** focus on advanced function calling, the foundation of this work lies in the original Gorilla base models and the **APIBench** dataset. These components enable LLMs to translate natural language queries into syntactically and semantically correct API calls across diverse domains such as machine learning hubs and enterprise REST services [README.md:41-45]().

## Gorilla Base Models

The original Gorilla models were fine-tuned from various base architectures, including LLaMA, MPT, and Falcon, specifically for the task of API invocation [README.md:33-36](). These models utilize a retrieval-augmented fine-tuning approach to reduce hallucinations and adapt to API documentation changes at test-time [README.md:51-51]().

### Model Variants
The Gorilla family includes several specialized versions:
*   **gorilla-7b-hf-v0**: Fine-tuned on HuggingFace APIs [README.md:36-36]().
*   **gorilla-7b-th-v0**: Specialized for TorchHub models [README.md:35-35]().
*   **gorilla-7b-tf-v0**: Specialized for TensorFlow Hub models [README.md:35-35]().
*   **gorilla-openfunctions-v0/v1**: Later iterations that introduced parallel function calling and support for multiple programming languages [openfunctions/openfunctions-v1/README.md:12-15]().

### Inference and Prompting
For local execution, Gorilla models require a specific prompt format to differentiate between the user query and the available API context.

```python
def get_prompt(user_query, functions=[]):
    if len(functions) == 0:
        return f"USER: <<question>> {user_query}\nASSISTANT: "
    functions_string = json.dumps(functions)
    return f"USER: <<question>> {user_query} <<function>> {functions_string}\nASSISTANT: "
```
*Source: [openfunctions/openfunctions-v1/README.md:75-80]()*

### Inference Data Flow
The following diagram illustrates the flow from a Natural Language (NL) query to an executable API call using the `get_prompt` logic and the `transformers` pipeline.

**NL to Code Entity Mapping: Inference Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Call me an Uber ride'"]
    end

    subgraph "Code Entity Space"
        direction TB
        PromptFunc["get_prompt(user_query, functions)"]
        Pipe["transformers.pipeline('text-generation')"]
        ModelID["gorilla-llm/gorilla-openfunctions-v0"]
        Output["uber.ride(loc='...', type='...')"]
    end

    UserQuery --> PromptFunc
    PromptFunc --> Pipe
    ModelID -.-> Pipe
    Pipe --> Output
```
*Sources: [openfunctions/openfunctions-v1/README.md:89-126](), [openfunctions/openfunctions-v1/README.md:144-147]()*

---

## APIBench Dataset

**APIBench** is a comprehensive collection of over 1,600 APIs used for training and evaluating Gorilla models [README.md:45-45](). It spans three major machine learning hubs: HuggingFace, TorchHub, and TensorFlow Hub, as well as general REST APIs [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:107-113]().

### Dataset Structure
The dataset is organized into training and evaluation splits for different API domains:
*   `{api_name}_train.jsonl`: Used for fine-tuning.
*   `{api_name}_eval.jsonl`: Used for benchmarking model performance.

*Source: [data/README.md:23-24]()*

### Test Categories
The evaluation suite (BFCL V1) categorizes API calls into several types to test specific model capabilities:
| Category | Description |
| :--- | :--- |
| **Simple** | Single function call with one JSON document [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:116-116](). |
| **Multiple** | Selecting one correct function from 2-4 provided documentations [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:118-118](). |
| **Parallel** | Invoking multiple function calls simultaneously from a single query [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:120-120](). |
| **Relevance** | Detecting when none of the provided functions are applicable [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:131-131](). |

---

## API Zoo and Contribution Pipeline

The **API Zoo** is a community-driven repository of API documentations that allows developers to "teach" Gorilla new tools [data/README.md:3-3]().

### Contribution Formats
Contributors can submit APIs via two primary methods:
1.  **API JSON (Preferred)**: A structured JSON including `api_call`, `api_arguments`, and `functionality` [data/README.md:36-51]().
2.  **URL JSON**: Providing a direct link to official API documentation for automated processing [data/README.md:86-97]().

### Automated Validation Workflow
When a contributor submits a Pull Request to the `data/apizoo/` directory, a GitHub Action is triggered to validate the entry against duplicates and formatting errors.

**Code Entity Mapping: API Zoo Contribution Pipeline**
```mermaid
graph TD
    subgraph "Contributor Action"
        PR["Pull Request to 'data/apizoo/**'"]
    end

    subgraph "GitHub Actions Workflow"
        Validate["validate-apizoo-contribution.yml"]
        Update["push-apizoo-updates.yml"]
    end

    subgraph "Validation Logic"
        JQ["jq -c ."]
        CURL["curl ... /api/validate"]
        Index["apizooindex.gorilla-llm.com"]
    end

    PR --> Validate
    Validate --> JQ
    JQ --> CURL
    CURL --> Index
    Index -- "Success" --> Update
    Update -- "POST" --> Index
```
*Sources: [.github/workflows/validate-apizoo-contribution.yml:1-32](), [.github/workflows/push-apizoo-updates.yml:1-34]()*

### Example API Entry (Kubernetes)
A typical entry in the API Zoo (e.g., for Kubernetes) includes the REST endpoint and the required arguments:
*   **File**: `data/apizoo/KubernetesAPI.JSON`
*   **Entity**: `Kubernetes Read ReplicationController`
*   **Call**: `GET /api/v1/namespaces/{namespace}/replicationcontrollers/{controllerName}`
*   **Arguments**: `namespace`, `controllerName`, `pretty`

*Source: [data/apizoo/KubernetesAPI.JSON:4-11]()*

---

## Technical Implementation Details

### Dependencies
The Gorilla core evaluation and inference environment relies on several key libraries:
*   `openai` & `anthropic`: For API-based model comparisons [gorilla/requirements.txt:1-2]().
*   `tree_sitter`: For Abstract Syntax Tree (AST) based evaluation of generated code [gorilla/requirements.txt:3-3]().
*   `rank-bm25`: For retrieval-augmented components [gorilla/requirements.txt:6-6]().

### Data Loading
The evaluation dataset can be loaded into memory using standard JSON parsing or converted into a Hugging Face `Dataset` object for training pipelines [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:35-66]().

*Sources: [gorilla/requirements.txt:1-7](), [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:35-71]()*

---

# Page: RAFT Dataset Generation

# RAFT Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [raft/.gitignore](raft/.gitignore)
- [raft/README.md](raft/README.md)
- [raft/azure-ai-studio-ft/howto.md](raft/azure-ai-studio-ft/howto.md)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-01.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-01.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-02.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-02.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-03.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-03.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-04.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-04.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-05.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-05.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-06.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-06.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-07.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-07.png)
- [raft/checkpointing.py](raft/checkpointing.py)
- [raft/client_utils.py](raft/client_utils.py)
- [raft/env_config.py](raft/env_config.py)
- [raft/eval.py](raft/eval.py)
- [raft/format.py](raft/format.py)
- [raft/logconf.py](raft/logconf.py)
- [raft/raft.py](raft/raft.py)
- [raft/raft_local.py](raft/raft_local.py)
- [raft/requirements.txt](raft/requirements.txt)
- [raft/sample_data/UC_Berkeley_short.pdf](raft/sample_data/UC_Berkeley_short.pdf)
- [raft/tests/test_format.py](raft/tests/test_format.py)

</details>



RAFT (Retrieval-Augmented Fine-tuning) is a system for generating synthetic question-answer datasets to improve LLM performance on domain-specific RAG tasks. The system takes input documents, chunks them appropriately, and uses LLMs to generate synthetic question-answer pairs with distractor documents to create training data for fine-tuning models.

For detailed information on the processing pipeline, see [RAFT Pipeline and Configuration](#4.1). For information on fine-tuning and deployment, see [RAFT Fine-Tuning and Deployment](#4.2).

## System Architecture

The RAFT system follows a pipeline architecture that processes documents through chunking, question generation, answer generation, and dataset formatting stages.

### RAFT Processing Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        InputDocs["Input Documents<br/>(PDF, JSON, TXT, API)"]
        Chunker["get_chunks()<br/>raft.py:71"]
        ChunkStore["chunks: list[str]"]
    end
    
    subgraph "Generation Pipeline"
        QGenAPI["generate_chunk_instructions()<br/>raft.py:149"]
        QGenGeneral["generate_instructions_gen()<br/>raft.py:203"]
        AGen["generate_label()<br/>raft.py:293"]
        TripletGen["generate_question_cot_answer()<br/>raft.py:320"]
    end
    
    subgraph "Orchestration"
        StageGen["stage_generate()<br/>raft.py:489"]
        Checkpointing["Checkpointing<br/>checkpointing.py"]
        ThreadPool["ThreadPoolExecutor<br/>raft.py:531"]
    end
    
    subgraph "Output Processing"
        DatasetConv["DatasetConverter<br/>format.py:60"]
        OutputFormats["Output Formats<br/>(HF, completion, chat, eval)"]
    end
    
    InputDocs --> Chunker
    Chunker --> ChunkStore
    ChunkStore --> QGenAPI
    ChunkStore --> QGenGeneral
    QGenAPI --> AGen
    QGenGeneral --> AGen
    AGen --> TripletGen
    TripletGen --> StageGen
    StageGen --> Checkpointing
    StageGen --> ThreadPool
    StageGen --> DatasetConv
    DatasetConv --> OutputFormats
```

Sources: [raft/raft.py:71-114](), [raft/raft.py:489-602](), [raft/format.py:60-90]()

### Core Components and Data Flow

```mermaid
graph LR
    subgraph "Document Processing"
        get_chunks["get_chunks()"]
        SemanticChunker["SemanticChunker<br/>langchain_experimental"]
        PyPDF2["PyPDF2<br/>raft.py:129"]
    end
    
    subgraph "LLM Integration"
        ChatCompleter["ChatCompleter<br/>client_utils.py:150"]
        build_openai_client["build_openai_client()<br/>client_utils.py:16"]
        UsageStats["UsageStats<br/>client_utils.py:96"]
    end
    
    subgraph "Question Generation"
        build_qa_messages["build_qa_messages<br/>raft.py:171"]
        generate_instructions_gen["generate_instructions_gen()"]
        generate_chunk_instructions["generate_chunk_instructions()"]
    end
    
    subgraph "Dataset Creation"
        generate_question_cot_answer["generate_question_cot_answer()"]
        Dataset["HuggingFace Dataset"]
        DatasetConverter["DatasetConverter"]
    end
    
    get_chunks --> SemanticChunker
    get_chunks --> PyPDF2
    build_openai_client --> ChatCompleter
    ChatCompleter --> UsageStats
    ChatCompleter --> generate_instructions_gen
    ChatCompleter --> generate_chunk_instructions
    build_qa_messages --> generate_instructions_gen
    generate_instructions_gen --> generate_question_cot_answer
    generate_chunk_instructions --> generate_question_cot_answer
    generate_question_cot_answer --> Dataset
    Dataset --> DatasetConverter
```

Sources: [raft/raft.py:71-147](), [raft/client_utils.py:150-156](), [raft/raft.py:171-201](), [raft/format.py:42-90]()

## Document Processing

The `get_chunks()` function handles different document types (`pdf`, `json`, `txt`, `api`) with appropriate chunking strategies. For text-heavy documents, it utilizes the `SemanticChunker` from `langchain_experimental` to ensure chunks are split by semantic meaning rather than arbitrary token counts [raft/raft.py:144-145]().

For details on chunking configuration and API document schema, see [RAFT Pipeline and Configuration](#4.1).

Sources: [raft/raft.py:71-147](), [raft/raft.py:86-94]()

## Question and Answer Generation

### Generation Logic
The system generates `x` questions per chunk using a completion model (defaulting to GPT-4) [raft/raft.py:61](). It uses different prompt templates depending on the `system-prompt-key` (either `gpt` or `llama`) to optimize for the target model's instruction-following style [raft/raft.py:171-201]().

Answers are generated with a Chain-of-Thought (CoT) approach via `generate_label()`, ensuring the model provides reasoning before the final answer [raft/raft.py:293-318]().

### Triplet Construction
Each data point is a `{Q, A, D}` triplet. The system injects `distractors` (irrelevant chunks) alongside the "oracle" chunk (the chunk containing the answer) [raft/raft.py:346-375](). The probability of including the oracle chunk is controlled by the `--p` parameter [raft/raft.py:55]().

Sources: [raft/raft.py:171-201](), [raft/raft.py:293-318](), [raft/raft.py:346-375]()

## Orchestration and Performance

The process is orchestrated by `stage_generate()`, which uses a `ThreadPoolExecutor` for parallel processing across document chunks [raft/raft.py:531-532](). 

### Fault Tolerance
A checkpointing system ensures that generation can be resumed if interrupted. The `@checkpointed` decorator in `raft.py` wraps critical generation steps, saving intermediate results to disk [raft/raft.py:502-510]().

For a deep dive into the orchestration logic, see [RAFT Pipeline and Configuration](#4.1).

Sources: [raft/raft.py:489-602](), [raft/checkpointing.py:66-77]()

## Output Formatting and Fine-Tuning

### Format Conversion
The `DatasetConverter` class in `format.py` allows converting the raw HuggingFace dataset into formats suitable for specific fine-tuning tasks, such as OpenAI Chat or Completion formats [raft/format.py:60-78]().

### Fine-Tuning Workflow
Once generated, these datasets are typically used to fine-tune models like Llama-2 or Llama-3. The codebase provides guidance for executing this on Azure AI Studio, including environment variable configurations for different endpoints [raft/azure-ai-studio-ft/howto.md:1-76]().

For detailed fine-tuning steps and deployment guides, see [RAFT Fine-Tuning and Deployment](#4.2).

Sources: [raft/format.py:60-90](), [raft/azure-ai-studio-ft/howto.md:1-76]()

## Local Execution Variant

For users without access to OpenAI/Azure APIs, `raft_local.py` provides a variant that uses local HuggingFace models (e.g., `t5-small` for question generation and `roberta-base-squad2` for answer labeling) [raft/raft_local.py:87-122]().

Sources: [raft/raft_local.py:87-122]()

---

# Page: RAFT Pipeline and Configuration

# RAFT Pipeline and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [raft/.gitignore](raft/.gitignore)
- [raft/README.md](raft/README.md)
- [raft/checkpointing.py](raft/checkpointing.py)
- [raft/client_utils.py](raft/client_utils.py)
- [raft/env_config.py](raft/env_config.py)
- [raft/eval.py](raft/eval.py)
- [raft/format.py](raft/format.py)
- [raft/logconf.py](raft/logconf.py)
- [raft/raft.py](raft/raft.py)
- [raft/sample_data/UC_Berkeley.pdf](raft/sample_data/UC_Berkeley.pdf)
- [raft/sample_data/UC_Berkeley_short.pdf](raft/sample_data/UC_Berkeley_short.pdf)
- [raft/sample_data/United_States_PDF.pdf](raft/sample_data/United_States_PDF.pdf)
- [raft/sample_data/apizoo.json](raft/sample_data/apizoo.json)
- [raft/sample_data/blog.txt](raft/sample_data/blog.txt)
- [raft/tests/test_format.py](raft/tests/test_format.py)

</details>



**Retrieval-Augmented Fine-Tuning (RAFT)** is a specialized pipeline designed to adapt Large Language Models (LLMs) to domain-specific Retrieval-Augmented Generation (RAG) environments. Unlike standard fine-tuning, RAFT trains models to identify and utilize relevant "oracle" documents while ignoring "distractor" documents, effectively teaching the model how to perform in an "open-book" exam setting `[raft/README.md:1-6]()`, `[raft/sample_data/blog.txt:77-79]()`.

## 1. Pipeline Overview and Data Flow

The RAFT pipeline transforms raw documents into a structured dataset of `{question, answer, documents}` triplets. The process involves document ingestion, semantic chunking, synthetic Q&A generation via a teacher model (e.g., GPT-4), and the injection of distractors to simulate noisy retrieval environments `[raft/raft.py:73-78]()`.

### System Architecture and Code Entity Mapping

The following diagram bridges the conceptual RAFT stages with the specific classes and functions in the `raft/` directory.

**RAFT Data Flow: Natural Language to Code Entities**
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Documents (.pdf, .txt, .json, .api)"]
    end

    subgraph "Processing Logic (raft.py)"
        B["get_chunks()"]
        C["SemanticChunker (LangChain)"]
        D["generate_chunk_instructions()"]
        E["ChatCompleter (client_utils.py)"]
    end

    subgraph "Storage & Formatting"
        F["Checkpointing (checkpointing.py)"]
        G["DatasetConverter (format.py)"]
        H["Final Dataset (HF, JSONL, Parquet)"]
    end

    A --> B
    B --> C
    C --> D
    D -- "Calls Teacher LLM" --> E
    E -- "Returns Q&A + CoT" --> D
    D -- "Saves State" --> F
    F --> G
    G --> H
```
**Sources:** `[raft/raft.py:71-114]()`, `[raft/client_utils.py:150-153]()`, `[raft/format.py:60-77]()`, `[raft/checkpointing.py:27-61]()`.

---

## 2. Document Ingestion and Semantic Chunking

RAFT supports four primary document types: `pdf`, `json`, `txt`, and `api` `[raft/raft.py:35-36]()`. 

### Ingestion Methods
*   **Standard Documents:** For `pdf`, `txt`, and `json`, the system extracts raw text using `PyPDF2` or standard file I/O `[raft/raft.py:122-137]()`.
*   **API Documentation:** Documents in `api` format must follow the Gorilla API Store schema, including fields like `api_name`, `api_call`, and `functionality` `[raft/raft.py:86-95]()`.

### Semantic Chunking
Instead of fixed-length character splitting, RAFT utilizes the `SemanticChunker` from `langchain_experimental` `[raft/raft.py:17, 144-146]()`. 
1.  **Embeddings:** The system generates embeddings for the text using the model specified by `--embedding_model` (default: `text-embedding-ada-002`) `[raft/raft.py:60, 97]()`.
2.  **Splitting:** The `text_splitter` determines chunk boundaries based on semantic shifts in the text, ensuring that each chunk remains contextually coherent `[raft/raft.py:144-147]()`.

**Sources:** `[raft/raft.py:35-60]()`, `[raft/raft.py:86-97]()`, `[raft/raft.py:122-147]()`.

---

## 3. Synthetic Q&A and Distractor Injection

The core of RAFT is the generation of training triplets that force the model to distinguish between useful and useless information.

### Triplets Generation
For every chunk (the "Oracle"), the pipeline performs the following:
1.  **Q&A Generation:** The `generate_chunk_instructions` function uses a `ChatCompleter` to prompt a teacher LLM to generate $N$ questions (defined by `--questions`) based strictly on the chunk `[raft/raft.py:56, 149]()`.
2.  **Chain-of-Thought (CoT) Labeling:** The teacher model is instructed to provide a `cot_answer`, which includes reasoning and direct quotes from the oracle document `[raft/README.md:75-77]()`.
3.  **Distractor Injection:** The system randomly selects $D$ distractor chunks (defined by `--distractors`) from the rest of the dataset `[raft/raft.py:54]()`.
4.  **Oracle Inclusion ($P$):** The `--p` argument determines the probability (default 1.0) that the oracle document is actually included in the context for a given training point `[raft/raft.py:55]()`.

**Triplet Structure**
| Component | Source | Purpose |
| :--- | :--- | :--- |
| **Question** | Generated by Teacher LLM | The user query. |
| **Context** | Oracle Chunk + $D$ Distractors | Simulates a RAG retrieval result. |
| **Answer** | CoT Reasoning + Final Answer | Training target for the student model. |

**Sources:** `[raft/raft.py:54-56]()`, `[raft/README.md:73-78]()`, `[raft/sample_data/blog.txt:77-79]()`.

---

## 4. Checkpointing and Parallelization

To handle large datasets and API rate limits, RAFT implements a robust checkpointing system and multi-threaded execution.

### Parallel Execution
The pipeline uses `ThreadPoolExecutor` to process multiple document chunks concurrently. The number of threads is controlled by the `--workers` argument `[raft/raft.py:63, 105]()`.

### Checkpointing Mechanism
The `Checkpointing` class in `raft/checkpointing.py` manages intermediate states:
*   **Storage:** Each chunk's generated data is saved to disk as a HuggingFace `Dataset` in a `checkpoint-N` directory `[raft/checkpointing.py:35-37]()`.
*   **Resumption:** The `@checkpointed` decorator wraps the generation function, checking for existing checkpoints before invoking the LLM `[raft/checkpointing.py:66-77]()`.
*   **Collection:** Once all chunks are processed, `collect_checkpoints()` merges all individual datasets into a single master dataset `[raft/checkpointing.py:58-61]()`.

**Sources:** `[raft/raft.py:63, 105]()`, `[raft/checkpointing.py:27-77]()`.

---

## 5. Output Formats and Exporting

The `DatasetConverter` class handles the transformation of the raw generated triplets into formats compatible with various fine-tuning providers `[raft/format.py:60-63]()`.

### Supported Formats (`--output-format`)
*   **`hf`**: Standard HuggingFace Dataset format `[raft/format.py:91-96]()`.
*   **`completion`**: OpenAI-style prompt/completion pairs. It renames the `instruction` to the prompt column and appends a `<STOP>` token to the `cot_answer` `[raft/format.py:112-122]()`.
*   **`chat`**: Formats data into a `messages` list with `system`, `user`, and `assistant` roles `[raft/format.py:124-141]()`.
*   **`eval`**: A specialized format that extracts the final answer from the CoT reasoning for evaluation purposes `[raft/format.py:158-175]()`.

### Export Types (`--output-type`)
Datasets can be exported as `jsonl` or `parquet` files `[raft/format.py:74-77]()`.

**Format Conversion Logic**
```mermaid
graph LR
    subgraph "Raw RAFT Output"
        ID["instruction"]
        CA["cot_answer"]
    end

    subgraph "DatasetConverter (format.py)"
        FC["OpenAiChatDatasetFormatter"]
        FE["EvalDatasetFormatter"]
    end

    subgraph "Target Schema"
        Chat["{'messages': [...]}"]
        Eval["{'instruction': ..., 'answer': ...}"]
    end

    ID --> FC
    CA --> FC
    FC --> Chat
    
    ID --> FE
    CA --> FE
    FE -- "extract_final_answer()" --> Eval
```
**Sources:** `[raft/format.py:12-21]()`, `[raft/format.py:60-90]()`, `[raft/format.py:112-156]()`.

---

## 6. Configuration and Environment

RAFT supports both standard OpenAI and Azure OpenAI endpoints.

### Client Configuration
The `build_openai_client` and `build_langchain_embeddings` functions in `client_utils.py` handle authentication `[raft/client_utils.py:16-44]()`.
*   **Azure Support:** If `AZURE_OPENAI_ENDPOINT` is detected, the system switches to `AzureOpenAI` clients and handles Managed Identity or API Key authentication `[raft/client_utils.py:49-80]()`.
*   **Endpoint Overrides:** Users can specify different endpoints for completion and embedding by prefixing environment variables with `COMPLETION_` or `EMBEDDING_` `[raft/README.md:99-119]()`.

### Usage Statistics
The `UsageStats` and `ChatCompleter` classes track token consumption (`prompt_tokens`, `completion_tokens`) and request duration during the generation process `[raft/client_utils.py:96-157]()`.

**Sources:** `[raft/client_utils.py:16-80]()`, `[raft/client_utils.py:96-157]()`, `[raft/README.md:99-119]()`.

---

# Page: RAFT Fine-Tuning and Deployment

# RAFT Fine-Tuning and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/raft/Dockerfile](.devcontainer/raft/Dockerfile)
- [.devcontainer/raft/devcontainer.json](.devcontainer/raft/devcontainer.json)
- [.devcontainer/raft/post-create.sh](.devcontainer/raft/post-create.sh)
- [raft/.envrc](raft/.envrc)
- [raft/azure-ai-studio-ft/howto.md](raft/azure-ai-studio-ft/howto.md)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-01.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-01.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-02.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-02.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-03.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-03.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-04.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-04.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-05.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-05.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-06.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-06.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-07.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-07.png)
- [raft/raft_local.py](raft/raft_local.py)
- [raft/requirements.txt](raft/requirements.txt)
- [raft/tests/test_env_config.py](raft/tests/test_env_config.py)
- [raft/tests/test_set_env.py](raft/tests/test_set_env.py)

</details>



This guide details the process of fine-tuning Large Language Models (LLMs) using datasets generated via the **Retrieval-Augmented Fine-Tuning (RAFT)** pipeline. It covers environment configuration, local execution using open-source models, and a specialized workflow for deployment and fine-tuning within Azure AI Studio.

## 1. Environment Configuration

The RAFT ecosystem requires specific environment variables to manage API access for both dataset generation and subsequent model interactions. The system uses a centralized configuration reader to distinguish between completion and embedding tasks.

### Key Configuration Functions
*   `read_env_config(task_type, env_vars)`: Extracts relevant OpenAI or Azure OpenAI credentials based on the task (e.g., "COMPLETION" or "EMBEDDING") [raft/tests/test_env_config.py:18-18]().
*   `set_env(**kwargs)`: A context manager used to temporarily override environment variables during execution, ensuring clean state management [raft/tests/test_set_env.py:23-23]().

### Dependencies
The environment is typically managed via `direnv` and a virtual environment defined in `.devcontainer` [raft/.envrc:1-4](). The core requirements include `datasets`, `transformers`, and `langchain_experimental` [raft/requirements.txt:1-5]().

**Sources:** [raft/tests/test_env_config.py:6-72](), [raft/tests/test_set_env.py:6-30](), [raft/requirements.txt:1-12]().

---

## 2. Local RAFT Fine-Tuning Variant

For users operating outside of managed cloud environments, `raft_local.py` provides a mechanism to generate training triplets $\{Q, A, D\}$ (Question, Answer, Distractor) using local Hugging Face models.

### Local Execution Pipeline
The local variant utilizes `transformers` pipelines to handle both question generation and labeling (answering) on local hardware (GPU/CPU).

| Step | Component | Implementation |
| :--- | :--- | :--- |
| **Ingestion** | `get_chunks` | Supports `pdf`, `txt`, `json`, and `api` formats [raft/raft_local.py:42-85](). |
| **Q-Generation** | `generate_instructions_hf` | Uses `AutoModelForSeq2SeqLM` (default: `t5-small`) to create questions from chunks [raft/raft_local.py:87-111](). |
| **A-Generation** | `generate_label_hf` | Uses a QA pipeline (default: `deepset/roberta-base-squad2`) to generate answers [raft/raft_local.py:113-122](). |
| **Distraction** | `add_chunk_to_dataset` | Injects distractor chunks and formats the final `jsonl` triplet [raft/raft_local.py:124-180](). |

### Local Data Flow
The following diagram illustrates how raw documents are transformed into fine-tuning triplets using local code entities.

**Diagram: Local RAFT Data Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Document (.pdf, .txt)"]
        B["Text Chunks"]
        C["Generated Questions"]
    end

    subgraph "Code Entity Space (raft_local.py)"
        A --> D["get_chunks()"]
        D --> B
        B --> E["generate_instructions_hf()"]
        E --> C
        C --> F["generate_label_hf()"]
        F --> G["add_chunk_to_dataset()"]
        G --> H["Dataset (HF/JSONL)"]
    end

    subgraph "Model Entities"
        E -- "AutoModelForSeq2SeqLM" --> I["t5-small"]
        F -- "pipeline('question-answering')" --> J["roberta-base-squad2"]
    end
```
**Sources:** [raft/raft_local.py:42-180]().

---

## 3. Azure AI Studio Fine-Tuning Workflow

Azure AI Studio provides a managed infrastructure for fine-tuning models like Llama-2-7b or GPT-4o using RAFT-generated datasets.

### Prerequisites and Setup
Fine-tuning in Azure requires specific regional and subscription configurations:
*   **Location:** Must be set to `West US 3` [raft/azure-ai-studio-ft/howto.md:11-11]().
*   **Subscription:** Pay-As-You-Go (PAYG) is required; grant-based credits are generally not supported for these compute-intensive tasks [raft/azure-ai-studio-ft/howto.md:30-30]().
*   **Resource Provider:** Subscription must be registered to `Microsoft.Network` [raft/azure-ai-studio-ft/howto.md:13-13]().

### The Fine-Tuning Pipeline
The process involves uploading the `JSONL` file generated by the RAFT pipeline and mapping the schema to the model's expected inputs.

**Diagram: Azure AI Studio Fine-Tuning Integration**
```mermaid
graph LR
    subgraph "Local Preparation"
        RAFT["RAFT Pipeline"]
        JSONL["Output.jsonl"]
    end

    subgraph "Azure AI Studio Interface"
        UI_07["Fine-tuning Tab"]
        UI_08["Model Selection (Llama-2-7b)"]
        UI_12["Data Upload"]
        UI_14["Column Mapping"]
        UI_17["Job Execution"]
    end

    RAFT --> JSONL
    JSONL --> UI_12
    UI_07 --> UI_08
    UI_08 --> UI_12
    UI_12 --> UI_14
    UI_14 --> UI_17
```

### Key Steps in Azure AI Studio
1.  **Model Selection:** Choose the base model (e.g., `Llama 2 7b`) from the model catalog [raft/azure-ai-studio-ft/howto.md:44-45]().
2.  **Task Type:** Currently, the primary supported task for RAFT data is `Text Generation` [raft/azure-ai-studio-ft/howto.md:53-54]().
3.  **Data Mapping:** Users must explicitly select which JSONL columns represent the `prompt` and which represent the `completion` [raft/azure-ai-studio-ft/howto.md:62-63]().

**Sources:** [raft/azure-ai-studio-ft/howto.md:1-76]().

---

## 4. Deployment and Infrastructure

For deployment, the Gorilla ecosystem provides pre-configured environments via Docker and Devcontainers to ensure consistency across local and cloud setups.

### Container Configuration
The `.devcontainer` setup automates the installation of CUDA-enabled PyTorch and other necessary libraries [raft/requirements.txt:12-12]().

*   **Dockerfile:** Inherits from `mcr.microsoft.com/devcontainers/python:3.10` and installs `direnv` for automatic environment loading [ .devcontainer/raft/Dockerfile:1-5]().
*   **Post-Create Script:** Automates `pip install -r requirements.txt` and virtual environment activation [ .devcontainer/raft/post-create.sh:1-16]().

**Sources:** [.devcontainer/raft/Dockerfile:1-5](), [.devcontainer/raft/post-create.sh:1-16](), [raft/requirements.txt:1-12]().

---

# Page: GoEx — Gorilla Execution Engine

# GoEx — Gorilla Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goex/.env.example](goex/.env.example)
- [goex/CONTRIBUTE.md](goex/CONTRIBUTE.md)
- [goex/README.md](goex/README.md)
- [goex/__init__.py](goex/__init__.py)
- [goex/authorizations/__init__.py](goex/authorizations/__init__.py)
- [goex/authorizations/scripts/__init__.py](goex/authorizations/scripts/__init__.py)
- [goex/authorizations/scripts/authorization_utils.py](goex/authorizations/scripts/authorization_utils.py)
- [goex/authorizations/scripts/consts.py](goex/authorizations/scripts/consts.py)
- [goex/authorizations/scripts/discord_authorization.py](goex/authorizations/scripts/discord_authorization.py)
- [goex/authorizations/scripts/dropbox_authorization.py](goex/authorizations/scripts/dropbox_authorization.py)
- [goex/authorizations/scripts/github_authorization.py](goex/authorizations/scripts/github_authorization.py)
- [goex/cli.py](goex/cli.py)
- [goex/docker/docker/dockerfile](goex/docker/docker/dockerfile)
- [goex/docker/mysql_docker/dockerfile](goex/docker/mysql_docker/dockerfile)
- [goex/docker/sqllite_docker/dockerfile](goex/docker/sqllite_docker/dockerfile)
- [goex/exec_engine/container_utils/__init__.py](goex/exec_engine/container_utils/__init__.py)
- [goex/exec_engine/docker_sandbox.py](goex/exec_engine/docker_sandbox.py)
- [goex/requirements.txt](goex/requirements.txt)

</details>



GoEx is a sandboxed execution engine designed to safely execute LLM-generated code for interacting with APIs, databases, and filesystems [goex/README.md:1-5](). It bridges the gap between natural language prompts and verifiable actions by providing a secure environment that manages credentials and supports "undo" operations through reverse calls [goex/README.md:5-6]().

## Overview of Execution Capabilities

GoEx processes natural language through the `ExecutionEngine` to generate and run code in three primary domains [goex/cli.py:40-43, 145]():

| Action Type | Description | Key Components |
| :--- | :--- | :--- |
| **RESTful API** | Interaction with services like Gmail, Slack, and GitHub using OAuth2 or API keys. | `PythonAPIExecutor` [goex/cli.py:43](), `authorize_service` [goex/cli.py:132]() |
| **Database** | Execution of SQL commands against SQLite or MySQL backends. | `SQLiteManager`, `MySQLManager` [goex/cli.py:13]() |
| **Filesystem** | Local file operations, code writing, and directory management with Git-based versioning. | `initialize_fs` [goex/cli.py:147](), `Filesystem_Type` [goex/cli.py:12]() |

### From Natural Language to Sandboxed Code
The following diagram illustrates how GoEx transforms a user prompt into a secure execution within the `DockerSandbox`.

**Prompt to Execution Flow**
```mermaid
graph TD
    User["User Prompt"] -- "cli.py" --> EE["ExecutionEngine"]
    EE -- "prompt_execute()" --> Pipeline["exec_engine/pipeline.py"]
    Pipeline -- "gen_api_pair()" --> LLM["LLM (GPT-4)"]
    LLM -- "Generated Code" --> DS["DockerSandbox"]
    DS -- "create_python_sandbox()" --> Container["Docker Container (ubuntu:latest)"]
    Container -- "python_executor.py" --> Result["Execution Output"]

    subgraph "Code Entity Space"
        EE
        Pipeline
        DS
        Container
    end
```
Sources: [goex/cli.py:40-60](), [goex/exec_engine/docker_sandbox.py:31-54](), [goex/docker/docker/dockerfile:1-20]()

## CLI Usage and Configuration

The `goex` CLI tool provides the primary interface for users to set configurations and execute prompts [goex/README.md:32-35]().

*   **Execution**: `goex execute -prompt "<task>" -type <rest|db|fs>` [goex/README.md:93, 148, 209]().
*   **Authorization**: `goex -authorize <service>` triggers OAuth2 flows for supported platforms [goex/README.md:85]().
*   **Configuration**: Settings are stored in `user_config.json` and managed via `goex -set_config <key> <value>` [goex/cli.py:20, 101-121]().

For detailed internal workflows, see **[GoEx Architecture and Execution Engine](#5.1)**.

## Safety and Sandboxing

GoEx prioritizes security by ensuring that model-generated code never runs directly on the host machine.

1.  **Docker Isolation**: All code is executed within an Ubuntu-based Docker container [goex/exec_engine/docker_sandbox.py:51, 79]().
2.  **Dependency Management**: The engine dynamically extracts required libraries from generated code and installs them in the container using `extract_dependencies` [goex/exec_engine/docker_sandbox.py:108-110]().
3.  **Undo Mechanism**: For REST and Filesystem operations, GoEx attempts to generate a "backward call" to revert changes [goex/cli.py:56, 65-72](). For filesystems, it can use Git-based resets [goex/cli.py:170]().

**Sandboxing and Dependency Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["'Send a Slack message'"]
    end

    subgraph "Code Entity Space"
        Code["Generated Python Code"]
        Parser["code_parser.py:extract_dependencies"]
        Reqs["requirements.txt"]
        Image["docker_sandbox.py:create_image_from_code"]
        
        Code --> Parser
        Parser --> Reqs
        Reqs --> Image
        Image --> Container["Docker Instance"]
    end

    P --> Code
```
Sources: [goex/exec_engine/docker_sandbox.py:102-115](), [goex/exec_engine/container_utils/code_parser.py:8](), [goex/docker/docker/dockerfile:16-17]()

## Credentials and Authorization

GoEx manages sensitive tokens to ensure they are available during execution but hidden from the LLM [goex/README.md:232]().

*   **OAuth 2.0**: Uses `mkcert` for secure local redirects [goex/README.md:38-60](). Supported services include Gmail, Slack, Spotify, GitHub, and Dropbox [goex/README.md:85]().
*   **Raw API Keys**: Allows manual insertion of credentials for services not using OAuth2 [goex/cli.py:34]().
*   **Storage**: Credentials are kept in a local `credentials` folder and mounted into the Docker sandbox at runtime [goex/exec_engine/docker_sandbox.py:57-71]().

For details on managing service tokens, see **[GoEx Authorization and Credentials](#5.2)**.

Sources: [goex/README.md:1-235](), [goex/cli.py:1-172](), [goex/exec_engine/docker_sandbox.py:1-144](), [goex/docker/docker/dockerfile:1-20]().

---

# Page: GoEx Architecture and Execution Engine

# GoEx Architecture and Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goex/authorizations/__init__.py](goex/authorizations/__init__.py)
- [goex/authorizations/scripts/__init__.py](goex/authorizations/scripts/__init__.py)
- [goex/exec_engine/container_utils/__init__.py](goex/exec_engine/container_utils/__init__.py)
- [goex/exec_engine/docker_sandbox.py](goex/exec_engine/docker_sandbox.py)
- [goex/requirements.txt](goex/requirements.txt)

</details>



GoEx (Gorilla Execution Engine) is a sandboxed execution environment designed to securely run and validate LLM-generated code and API calls. It abstracts the complexities of infrastructure management, providing a unified interface for executing actions across REST APIs, databases, and filesystems while maintaining safety through Docker-based isolation.

## System Architecture and Execution Pipeline

The GoEx architecture is centered around a modular pipeline that transitions from raw LLM output to executed results. The system manages the lifecycle of execution environments, including dependency resolution, image building, and container management.

### Execution Flow Diagram

The following diagram illustrates the data flow from the `DockerSandbox` to the execution of code within a container.

**GoEx Execution Pipeline**
```mermaid
graph TD
    subgraph "Host System"
        A["LLM Generated Code"] --> B["DockerSandbox.create_image_from_code"]
        B --> C["code_parser.extract_dependencies"]
        C --> D["container_utils.get_files_hash"]
        D --> E["Docker Engine (Image Build/Fetch)"]
        E --> F["DockerSandbox.create_python_sandbox"]
    end

    subgraph "Docker Container"
        F --> G["python_executor.py"]
        G --> H["Code Execution Context"]
        H --> I["REST/SQL/FS Actions"]
    end

    subgraph "Resource Management"
        F -.-> J["credentials_utils.get_cred_paths"]
        J -.-> K["Volume Mounting (/sandbox/credentials)"]
    end

    I --> L["format_container_logs"]
    L --> M["Final Output/Debug Info"]
```
**Sources:** [goex/exec_engine/docker_sandbox.py:31-144](), [goex/exec_engine/docker_sandbox.py:54-100]()

## Docker Sandbox Manager

The `DockerSandbox` class is the primary orchestrator for the execution environment. It interfaces with the Docker SDK to manage containers and images dynamically based on the requirements of the code to be executed.

### Key Implementation Details
- **Client Initialization**: The sandbox initializes a Docker client using `docker.from_env()` or a provided configuration [goex/exec_engine/docker_sandbox.py:32-47]().
- **Dynamic Image Creation**: Through `create_image_from_code`, the system determines if a custom image is needed. It uses `extract_dependencies` to parse the LLM output and update the `requirements.txt` for the build context [goex/exec_engine/docker_sandbox.py:102-115]().
- **Image Hashing**: To optimize performance, `container_utils.get_files_hash` generates a unique identifier for the environment configuration. If an image with that hash exists locally, it is reused [goex/exec_engine/docker_sandbox.py:111-112]().
- **Sandbox Execution**: The `create_python_sandbox` method launches the container, passing the code via environment variables (`CODE`) and mounting necessary credential volumes [goex/exec_engine/docker_sandbox.py:79-90]().

**Sources:** [goex/exec_engine/docker_sandbox.py:1-144]()

## Execution Engine Components

GoEx supports different execution types by selecting specific Docker build contexts.

| Component | Path | Purpose |
| :--- | :--- | :--- |
| **Standard Executor** | `docker/docker` | Handles RESTful API calls and general Python execution [goex/exec_engine/docker_sandbox.py:14-17](). |
| **SQL Executor** | `docker/mysql_docker` | Specialized environment for MySQL/SQL execution [goex/exec_engine/docker_sandbox.py:19-22](). |
| **Python Executor** | `python_executor.py` | The entry point inside the container that performs the actual `code_execute` command [goex/exec_engine/docker_sandbox.py:81-82](). |

### Filesystem and Database Management
GoEx manages external state through volume mounting and specialized container configurations:
- **Database Manager**: When `api_type` is set to `SQL_Type`, the sandbox uses the `MYSQL_DOCKER_FOLDER_PATH` context [goex/exec_engine/docker_sandbox.py:103-104]().
- **Filesystem Manager**: Filesystem operations are facilitated by mounting host directories to `/sandbox/test_dir` inside the container, often in read-only (`ro`) mode for safety [goex/exec_engine/docker_sandbox.py:72-76]().

**Sources:** [goex/exec_engine/docker_sandbox.py:11-29](), [goex/exec_engine/docker_sandbox.py:102-107]()

## Credential and Security Architecture

Safety is maintained by isolating the execution and strictly controlling access to secrets.

### Credential Injection
The `get_cred_paths` function retrieves paths for authorized services (e.g., Gmail, Slack) from the `CREDS_FOLDER_PATH` [goex/exec_engine/docker_sandbox.py:58-62](). These are mounted into the container at `/sandbox/credentials/`, ensuring the LLM-generated code can authenticate with APIs without the credentials being baked into the image.

### Sandbox Isolation
- **Auto-removal**: Containers are typically configured with `self.auto_remove = True` to ensure the environment is cleaned up immediately after execution [goex/exec_engine/docker_sandbox.py:35]().
- **Log Formatting**: The `format_container_logs` utility captures `stdout` and `stderr` from the container, separating the functional output from debug information for the user [goex/exec_engine/docker_sandbox.py:92]().

**Sources:** [goex/exec_engine/docker_sandbox.py:54-71](), [goex/exec_engine/docker_sandbox.py:92-95]()

## Code Entity Map

The following diagram maps the logical GoEx components to their specific implementation files and classes.

**GoEx Code Entity Mapping**
```mermaid
classDiagram
    class DockerSandbox {
        +create_image_from_code(code, api_type)
        +create_python_sandbox(code, image_id, credentials)
        +delete_sandbox(container)
    }

    class container_utils {
        +get_files_hash()
        +find_local_docker_image()
        +save_image_hash()
    }

    class code_parser {
        +extract_dependencies(code, path)
    }

    class credentials_utils {
        +get_cred_paths(credentials, folder_path)
    }

    DockerSandbox ..> container_utils : uses
    DockerSandbox ..> code_parser : uses
    DockerSandbox ..> credentials_utils : uses
    
    note for DockerSandbox "Defined in goex/exec_engine/docker_sandbox.py"
    note for container_utils "Defined in goex/exec_engine/container_utils"
    note for credentials_utils "Defined in goex/exec_engine/credentials/credentials_utils.py"
```
**Sources:** [goex/exec_engine/docker_sandbox.py:31](), [goex/exec_engine/docker_sandbox.py:7-9](), [goex/exec_engine/docker_sandbox.py:58]()

---

# Page: GoEx Authorization and Credentials

# GoEx Authorization and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goex/.env.example](goex/.env.example)
- [goex/CONTRIBUTE.md](goex/CONTRIBUTE.md)
- [goex/README.md](goex/README.md)
- [goex/__init__.py](goex/__init__.py)
- [goex/authorizations/scripts/authorization_utils.py](goex/authorizations/scripts/authorization_utils.py)
- [goex/authorizations/scripts/consts.py](goex/authorizations/scripts/consts.py)
- [goex/authorizations/scripts/discord_authorization.py](goex/authorizations/scripts/discord_authorization.py)
- [goex/authorizations/scripts/dropbox_authorization.py](goex/authorizations/scripts/dropbox_authorization.py)
- [goex/authorizations/scripts/github_authorization.py](goex/authorizations/scripts/github_authorization.py)
- [goex/cli.py](goex/cli.py)
- [goex/docker/docker/dockerfile](goex/docker/docker/dockerfile)
- [goex/docker/mysql_docker/dockerfile](goex/docker/mysql_docker/dockerfile)
- [goex/docker/sqllite_docker/dockerfile](goex/docker/sqllite_docker/dockerfile)

</details>



GoEx (Gorilla Execution Engine) provides a robust framework for managing sensitive credentials required to interact with external APIs. It supports two primary authentication paradigms: **OAuth 2.0** for managed services (Gmail, Slack, Spotify, GitHub, Dropbox) and **Raw API Keys** for custom or unsupported services [goex/README.md:220-238](). The system ensures that credentials are never exposed to the LLM during prompt generation and are only injected during the execution phase within a sandboxed environment [goex/README.md:232-232]().

## Credential Management Architecture

The authorization system is divided into two layers: the **Authorization Scripts**, which handle the initial handshake and token acquisition, and the **Credential Utilities**, which manage storage and retrieval for the execution engine.

### Data Flow: OAuth2 Token Exchange

The following diagram illustrates the flow from a user command to a secured token stored locally.

**OAuth2 Authorization Sequence**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cli.py"
    participant Utils as "authorization_utils.py"
    participant Script as "service_authorization.py"
    participant LocalServer as "wsgiref.simple_server"
    participant Service as "External API (OAuth Provider)"

    User->>CLI: "goex -authorize slack"
    CLI->>Utils: authorize_service("slack")
    Utils->>Script: exec(open(script_path).read())
    Script->>LocalServer: make_server("localhost", 8000)
    Script->>Service: Redirect User to Auth URL
    User->>Service: Grant Permissions
    Service->>LocalServer: Callback with Code (HTTPS)
    LocalServer->>Script: Capture Authorization Code
    Script->>Service: Exchange Code for Token
    Service-->>Script: Access Token
    Script->>Utils: Save token.pickle
    Utils->>CLI: insert_creds(service, path)
```

**Sources:** [goex/cli.py:127-138](), [goex/authorizations/scripts/authorization_utils.py:15-25](), [goex/authorizations/scripts/github_authorization.py:26-81]()

## Authorization Scripts and SSL Setup

For services requiring secure redirects (e.g., Slack, Discord), GoEx utilizes `mkcert` to establish a local Certificate Authority. This allows the local Python `wsgiref` server to handle `https://localhost` callbacks securely [goex/README.md:38-60]().

### Key Implementation Details
- **Local SSL Server**: Scripts like `discord_authorization.py` and `github_authorization.py` wrap the local server socket with SSL contexts using `localhost.pem` and `localhost-key.pem` [goex/authorizations/scripts/discord_authorization.py:52-58](), [goex/authorizations/scripts/github_authorization.py:45-51]().
- **Token Persistence**: Once acquired, tokens are typically serialized using `pickle` and stored in service-specific subdirectories within `exec_engine/credentials/` [goex/authorizations/scripts/github_authorization.py:15-24]().
- **Service Proxies**: Some scripts use a central `AUTH_URL` (`https://goex-services.gorilla-llm.com/authorize`) to exchange codes for tokens, abstracting the client secret management [goex/authorizations/scripts/consts.py:4-4](), [goex/authorizations/scripts/github_authorization.py:80-81]().

**Sources:** [goex/authorizations/scripts/consts.py:4-7](), [goex/authorizations/scripts/discord_authorization.py:14-19](), [goex/authorizations/scripts/github_authorization.py:15-16]()

## Code Entity Mapping: Authorization Logic

This diagram maps the natural language service names to the specific Python entities and file paths responsible for their authorization.

**Authorization Entity Map**

```mermaid
graph LR
    subgraph "CLI Entry"
        CLI_CMD["goex -authorize"] -- calls --> AUTH_FUNC["authorize_service()"]
    end

    subgraph "authorizations/scripts/"
        AUTH_FUNC -- executes --> GITHUB["github_authorization.py"]
        AUTH_FUNC -- executes --> DISCORD["discord_authorization.py"]
        AUTH_FUNC -- executes --> DROPBOX["dropbox_authorization.py"]
    end

    subgraph "exec_engine/credentials/"
        GITHUB -- persists to --> GH_TOKEN["github/token.pickle"]
        DISCORD -- persists to --> DC_TOKEN["discord/token.pickle"]
        DROPBOX -- persists to --> DB_TOKEN["dropbox/token.pickle"]
    end

    subgraph "Credential Utils"
        AUTH_FUNC -- "insert_creds()" --> UTILS["credentials_utils.py"]
    end

    style GITHUB stroke-dasharray: 5 5
    style DISCORD stroke-dasharray: 5 5
    style DROPBOX stroke-dasharray: 5 5
```

**Sources:** [goex/cli.py:127-138](), [goex/authorizations/scripts/authorization_utils.py:13-25](), [goex/authorizations/scripts/github_authorization.py:15-16](), [goex/authorizations/scripts/discord_authorization.py:14-16]()

## Credential Injection and Execution

During the execution phase, the `PythonAPIExecutor` is responsible for fetching the required credentials based on the user's prompt.

1.  **Detection**: The engine scans the prompt for keywords matching authorized services [goex/cli.py:44-50]().
2.  **Preparation**: `prepare_credentials(prompt)` retrieves the stored tokens or keys [goex/cli.py:44-44]().
3.  **Sandboxing**: Credentials are passed into the Docker container where the `python_executor.py` runs the LLM-generated code [goex/cli.py:56-57](), [goex/docker/docker/dockerfile:19-19]().
4.  **Privacy**: The LLM generates the code structure, but the actual credential values are only injected at the moment of execution, preventing the model from "seeing" or leaking the tokens [goex/README.md:232-232]().

### Supported Service Types

| Service | Auth Method | Storage Path |
| :--- | :--- | :--- |
| Gmail | OAuth 2.0 | `credentials/gmail/` |
| Slack | OAuth 2.0 | `credentials/slack/` |
| Spotify | OAuth 2.0 | `credentials/spotify/` |
| GitHub | OAuth 2.0 | `credentials/github/` |
| Dropbox | OAuth 2.0 | `credentials/dropbox/` |
| Custom | Raw API Key | `CREDS_FOLDER_PATH` |

**Sources:** [goex/README.md:85-85](), [goex/cli.py:34-34](), [goex/authorizations/scripts/github_authorization.py:15-16]()

---

# Page: Agent Arena

# Agent Arena

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-arena/README.md](agent-arena/README.md)
- [agent-arena/client/.gitignore](agent-arena/client/.gitignore)
- [agent-arena/client/ThemeContext.js](agent-arena/client/ThemeContext.js)
- [agent-arena/client/package-lock.json](agent-arena/client/package-lock.json)
- [agent-arena/client/public/favicon.ico](agent-arena/client/public/favicon.ico)
- [agent-arena/client/public/light-theme.css](agent-arena/client/public/light-theme.css)
- [agent-arena/client/public/logo512.png](agent-arena/client/public/logo512.png)
- [agent-arena/client/public/manifest.json](agent-arena/client/public/manifest.json)
- [agent-arena/client/src/components/AgentDropdown.js](agent-arena/client/src/components/AgentDropdown.js)
- [agent-arena/client/src/components/CodeEditor.js](agent-arena/client/src/components/CodeEditor.js)
- [agent-arena/client/src/components/Leaderboard.js](agent-arena/client/src/components/Leaderboard.js)

</details>



**Agent Arena** is a benchmarking and evaluation platform within the Gorilla ecosystem designed for head-to-head comparisons of language model agents [agent-arena/README.md:1-4](). It provides a web-based interface where users can interact with different agents, observe their execution across various frameworks and tools, and contribute to a global leaderboard through a voting-based ELO rating system [agent-arena/README.md:3-4]().

### Platform Overview

The platform is divided into a React-based interactive frontend and an evaluation backend that processes "battle" datasets to calculate rankings [agent-arena/README.md:5-32](). 

#### Key Capabilities:
*   **Head-to-Head Comparison**: Compare two agents side-by-side on the same prompt [agent-arena/README.md:3-4]().
*   **Live Execution**: Run agent code in real-time and stream the output back to the UI [agent-arena/client/src/components/CodeEditor.js:197-229]().
*   **Multi-Domain Evaluation**: Rankings are categorized into domains such as Search Engines, Simple Math, Knowledge Bases, and Code Interpreters [agent-arena/client/src/components/Leaderboard.js:123-127]().

### System Architecture

The following diagram illustrates the relationship between the UI components and the data entities defined in the codebase.

**Agent Arena: UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Interface)"
        UI["Web Interface"]
        VOTE["User Vote"]
        LB_UI["Leaderboard View"]
    end

    subgraph "Code Entity Space (React Components)"
        App["App.js"]
        AD["AgentDropdown.js"]
        CE["CodeEditor.js"]
        LB["Leaderboard.js"]
    end

    subgraph "Backend & Data"
        API["/api/jobs/create"]
        RATINGS["agent_ratings_V0.json"]
        ELO["Agent_Arena_Elo_Rating.ipynb"]
    end

    UI --> App
    App --> AD
    App --> CE
    App --> LB
    
    CE -- "POST code & agentId" --> API
    VOTE -- "Updates" --> RATINGS
    RATINGS -- "Input to" --> ELO
    ELO -- "Calculates" --> LB_UI
```
**Sources:** [agent-arena/README.md:5-48](), [agent-arena/client/src/components/CodeEditor.js:182-195](), [agent-arena/client/src/components/AgentDropdown.js:5-16]()

### Frontend Interface
The frontend is a React application utilizing `react-bootstrap` for styling and `react-ace` for code interaction [agent-arena/client/package-lock.json:10-39](). It manages state for theme (light/dark mode) and handles complex tasks like streaming job output via `EventSource` [agent-arena/client/ThemeContext.js:7-33](), [agent-arena/client/src/components/CodeEditor.js:197-201]().

For detailed documentation on the UI components, state management, and development setup, see **[Agent Arena Frontend](#6.1)**.

### Evaluation and Leaderboard
The core of Agent Arena is its ranking system, which uses the **Bradley-Terry model** to derive ELO ratings from over 2,000 recorded agent battles [agent-arena/README.md:34-52](). The system evaluates not just the agents as a whole, but also the subcomponents:
*   **Models**: OpenAI, Anthropic, Google, Meta, etc. [agent-arena/client/src/components/Leaderboard.js:43-50]()
*   **Tools**: Google Search, Wolfram Alpha, Python REPL, etc. [agent-arena/client/src/components/Leaderboard.js:26-30]()
*   **Frameworks**: LangChain, LlamaIndex, CrewAI, etc. [agent-arena/client/src/components/Leaderboard.js:33-40]()

For details on the statistical models, dataset structure, and rating calculations, see **[Agent Arena Evaluation and ELO Ratings](#6.2)**.

### Data Flow and Rating Pipeline

The rating system bridges user interactions (votes) with mathematical models to produce the leaderboard standings.

**Rating Generation Pipeline**
```mermaid
graph LR
    subgraph "Execution & Interaction"
        Prompt["User Prompt"]
        AgentA["Agent A Output"]
        AgentB["Agent B Output"]
    end

    subgraph "Data Storage"
        V0["agent_ratings_V0.json"]
        ToolR["toolratings_V0.json"]
    end

    subgraph "Statistical Processing"
        BT["Bradley-Terry Model"]
        ELO["ELO Algorithm"]
    end

    Prompt --> AgentA
    Prompt --> AgentB
    AgentA & AgentB --> V0
    V0 --> BT
    BT --> ELO
    ToolR --> ELO
    ELO --> Leaderboard["Leaderboard Display"]
```
**Sources:** [agent-arena/README.md:34-56](), [agent-arena/client/src/components/Leaderboard.js:122-151]()

### Key Files
| File Path | Description |
|-----------|-------------|
| `agent-arena/README.md` | General overview and evaluation instructions [1-96]() |
| `agent-arena/client/src/components/` | Directory containing core UI components like `CodeEditor.js` and `Leaderboard.js` [7-79]() |
| `agent-arena/evaluation/` | Contains Jupyter notebooks and JSON datasets for ELO calculation [32-48]() |
| `agent-arena/client/ThemeContext.js` | Manages global UI theme state [1-40]() |

**Sources:** [agent-arena/README.md:1-96](), [agent-arena/client/ThemeContext.js:1-40]()

---

# Page: Agent Arena Frontend

# Agent Arena Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-arena/README.md](agent-arena/README.md)
- [agent-arena/client/.gitignore](agent-arena/client/.gitignore)
- [agent-arena/client/ThemeContext.js](agent-arena/client/ThemeContext.js)
- [agent-arena/client/package-lock.json](agent-arena/client/package-lock.json)
- [agent-arena/client/public/favicon.ico](agent-arena/client/public/favicon.ico)
- [agent-arena/client/public/light-theme.css](agent-arena/client/public/light-theme.css)
- [agent-arena/client/public/logo512.png](agent-arena/client/public/logo512.png)
- [agent-arena/client/public/manifest.json](agent-arena/client/public/manifest.json)
- [agent-arena/client/src/components/AgentDropdown.js](agent-arena/client/src/components/AgentDropdown.js)
- [agent-arena/client/src/components/CodeEditor.js](agent-arena/client/src/components/CodeEditor.js)
- [agent-arena/client/src/components/Leaderboard.js](agent-arena/client/src/components/Leaderboard.js)

</details>



The Agent Arena frontend is a **React-based** web application that provides a user interface for comparing LLM agents head-to-head and viewing their performance metrics on a global leaderboard [agent-arena/README.md:1-7](). It facilitates interactive agent evaluation by allowing users to select agents, execute generated code in real-time, and vote on outcomes [agent-arena/README.md:3-4]().

## System Architecture and Data Flow

The frontend is structured as a Single Page Application (SPA) that communicates with a backend API (hosted on Render) for job execution and data retrieval [agent-arena/client/src/components/CodeEditor.js:183-185](). It utilizes a central `ThemeContext` to manage dark and light UI modes across all components [agent-arena/client/ThemeContext.js:4-7]().

### Component Communication Diagram
This diagram illustrates how user interactions in the UI components trigger backend processes and state updates.

```mermaid
graph TD
    subgraph "React Frontend (client/src/components)"
        A["Leaderboard.js"] -- "fetch ratings" --> B["axios.get"]
        C["AgentDropdown.js"] -- "onSelect" --> D["App State"]
        E["CodeEditor.js"] -- "POST /api/jobs/create" --> F["axios.post"]
        E -- "listen" --> G["EventSource (SSE)"]
    end

    subgraph "External API (agent-arena-location.onrender.com)"
        H["/api/jobs/create"]
        I["/api/jobs/:jobId/stream"]
    end

    F --> H
    G --> I
    H -- "returns jobId" --> F
    I -- "stream output" --> G
    G -- "setOutput()" --> E
```
Sources: [agent-arena/client/src/components/CodeEditor.js:182-208](), [agent-arena/client/src/components/AgentDropdown.js:13-16](), [agent-arena/client/src/components/Leaderboard.js:1-4]()

## Core Components

### CodeEditor
The `CodeEditor` component is the primary interface for agent interaction. It uses `react-ace` for the code interface and handles the lifecycle of an execution job [agent-arena/client/src/components/CodeEditor.js:2-3]().

*   **Execution Logic**: When `handleRunCode` is called, it sends a `FormData` object containing the code and `agentId` to the backend [agent-arena/client/src/components/CodeEditor.js:154-185]().
*   **Real-time Streaming**: It utilizes `EventSource` to establish a Server-Sent Events (SSE) connection with the backend, allowing the UI to display agent output as it is generated [agent-arena/client/src/components/CodeEditor.js:197-208]().
*   **Output Processing**: ANSI escape codes from the agent's terminal output are converted to HTML using `ansi_up` for proper display in the web interface [agent-arena/client/src/components/CodeEditor.js:10-12](), [agent-arena/client/src/components/CodeEditor.js:204-207]().

### Leaderboard
The `Leaderboard` component displays ELO ratings and performance statistics for agents, tools, models, and frameworks [agent-arena/client/src/components/Leaderboard.js:153-158]().

*   **Data Parsing**: The `parseAgentData` function processes raw text ratings into structured objects categorized by domain (e.g., "Search Engines", "Code Interpreter") [agent-arena/client/src/components/Leaderboard.js:122-151]().
*   **Filtering**: It supports multi-dimensional filtering by provider (OpenAI, Anthropic, etc.), framework (LangChain, LlamaIndex), and tool category [agent-arena/client/src/components/Leaderboard.js:43-50](), [agent-arena/client/src/components/Leaderboard.js:33-40]().

### AgentDropdown
A wrapper around `react-select` that allows users to pick agents from a list [agent-arena/client/src/components/AgentDropdown.js:5-11](). It is theme-aware, adjusting its `customStyles` based on the `ThemeContext` [agent-arena/client/src/components/AgentDropdown.js:18-66]().

## Implementation Details

### Data Mapping: UI to Code Entities
This diagram maps the visual elements of the Agent Arena to their corresponding implementation classes and data structures in the codebase.

```mermaid
classDiagram
    class UI_Theme {
        <<Context>>
        ThemeContext
        toggleTheme()
    }
    class Agent_Selection {
        <<Component>>
        AgentDropdown
        handleSelect()
    }
    class Execution_Engine {
        <<Component>>
        CodeEditor
        handleRunCode()
        streamJobOutput()
    }
    class Performance_View {
        <<Component>>
        Leaderboard
        parseAgentData()
    }

    UI_Theme ..> Agent_Selection : "provides 'theme' state"
    UI_Theme ..> Execution_Engine : "provides 'theme' state"
    Agent_Selection --> Execution_Engine : "passes 'agentId'"
    Execution_Engine --> API : "POST /api/jobs/create"
    Performance_View --> Data : "consumes modelratings_V0.json"
```
Sources: [agent-arena/client/src/components/AgentDropdown.js:6-15](), [agent-arena/client/src/components/CodeEditor.js:35-38](), [agent-arena/client/src/components/Leaderboard.js:122-130](), [agent-arena/client/ThemeContext.js:4-7]()

### Theme Management
The application implements a dual-theme system (Dark/Light).
*   **Context**: `ThemeContext.js` manages the `theme` state and persists user preference in `localStorage` [agent-arena/client/ThemeContext.js:7-13]().
*   **Styling**: Themes are applied by toggling CSS classes on `document.body` and dynamically importing `dark-theme.css` or `light-theme.css` [agent-arena/client/ThemeContext.js:15-26]().
*   **Component Customization**: Components like `Leaderboard` use specific color maps (e.g., `modelColors`, `frameworkColors`) to maintain visual consistency for specific agent providers [agent-arena/client/src/components/Leaderboard.js:33-50]().

## Development Setup

The frontend is a standard React application managed via `npm`.

1.  **Installation**: Run `npm install` in the `agent-arena/client` directory [agent-arena/README.md:17-21]().
2.  **Execution**: Run `npm start` to launch the development server at `http://localhost:3000` [agent-arena/README.md:23-29]().
3.  **Dependencies**: Key libraries include `axios` for API calls, `react-bootstrap` for UI components, and `react-ace` for the code editor [agent-arena/client/package-lock.json:10-39]().

Sources: [agent-arena/README.md:9-30](), [agent-arena/client/package-lock.json:1-40]()

---

# Page: Agent Arena Evaluation and ELO Ratings

# Agent Arena Evaluation and ELO Ratings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-arena/README.md](agent-arena/README.md)
- [agent-arena/client/.gitignore](agent-arena/client/.gitignore)
- [agent-arena/client/package-lock.json](agent-arena/client/package-lock.json)

</details>



Agent Arena is a platform for evaluating language model agents through head-to-head comparisons. The evaluation system relies on human preference data, processed via the Bradley-Terry model and ELO rating systems, to rank agents based on their performance across diverse models, tools, and frameworks [agent-arena/README.md:1-4]().

## Evaluation Methodology

The Agent Arena evaluation framework uses a combination of the **Bradley-Terry model** and **combined subcomponent ratings** [agent-arena/README.md:50-53](). While the Bradley-Terry model handles the head-to-head competition between agents, the system also tracks individual ratings for the sub-elements that constitute an agent: the underlying LLM, the toolset, and the agentic framework used [agent-arena/README.md:50-53]().

### Bradley-Terry Model
The Bradley-Terry model is a statistical model used to predict the outcome of a comparison between two items. In the context of Agent Arena, it is used to calculate the probability that Agent A is "better" than Agent B based on historical battle data [agent-arena/README.md:50-53]().

### Subcomponent Ratings
Beyond the aggregate agent performance, the system calculates individual ELO ratings for:
*   **Models**: The base LLM (e.g., GPT-4, Claude 3.5).
*   **Tools**: Specific API sets or capabilities provided to the agent.
*   **Frameworks**: The orchestration layer (e.g., LangChain, AutoGPT).

These are calculated individually without the extended Bradley-Terry approach to provide granular insights into which components contribute most to agent success [agent-arena/README.md:45-48]().

## V0 Battle Dataset

The `evaluation` directory contains the V0 dataset, which consists of over 2,000 real-world agent battles [agent-arena/README.md:32-44](). This dataset serves as the ground truth for the current leaderboard.

### Dataset Structure
The battle data is stored in several JSON files, each serving a specific role in the rating pipeline:

| File Name | Description | Key Fields |
| :--- | :--- | :--- |
| `agent_ratings_V0.json` | Primary battle data for ELO calculation. | `prompt`, `left_agent`, `right_agent`, `categories`, `subcomponents` |
| `toolratings_V0.json` | Ratings for individual tools. | Tool-specific performance metrics |
| `modelratings_V0.json` | Ratings for underlying LLMs. | Model-specific performance metrics |
| `frameworkratings_V0.json` | Ratings for agent frameworks. | Framework-specific performance metrics |

Sources: [agent-arena/README.md:39-48]()

## Data Flow and Evaluation Pipeline

The evaluation process begins with raw battle logs and ends with the generation of ELO ratings displayed on the leaderboard.

### Evaluation System Architecture
The following diagram illustrates how the evaluation components interact to produce the final ratings.

**Agent Arena Evaluation Logic**
```mermaid
graph TD
    subgraph "Data_Input"
        V0_DATA["agent_ratings_V0.json"]
        SUB_DATA["Subcomponent JSONs"]
    end

    subgraph "Processing_Engine"
        NOTEBOOK["Agent_Arena_Elo_Rating.ipynb"]
        BT_MODEL["Bradley-Terry Model"]
        ELO_CALC["ELO Calculation Logic"]
    end

    subgraph "Output"
        LEADERBOARD["Leaderboard UI"]
    end

    V0_DATA --> NOTEBOOK
    SUB_DATA --> NOTEBOOK
    NOTEBOOK --> BT_MODEL
    NOTEBOOK --> ELO_CALC
    BT_MODEL --> LEADERBOARD
    ELO_CALC --> LEADERBOARD
```
Sources: [agent-arena/README.md:34-56]()

## Implementation Details

The core of the evaluation logic is implemented in the `Agent_Arena_Elo_Rating.ipynb` Jupyter notebook [agent-arena/README.md:36-37](). This notebook processes the JSON datasets to compute the standings.

### ELO Calculation Workflow
1.  **Load Battles**: The system imports `agent_ratings_V0.json` containing head-to-head results [agent-arena/README.md:44-45]().
2.  **Bradley-Terry Optimization**: The notebook runs an optimization algorithm to find the best-fit ratings that explain the observed wins/losses in the battle data [agent-arena/README.md:50-53]().
3.  **Subcomponent Isolation**: Using `toolratings_V0.json`, `modelratings_V0.json`, and `frameworkratings_V0.json`, the system isolates the performance of specific variables [agent-arena/README.md:45-48]().
4.  **Leaderboard Export**: The resulting scores are used to populate the [Agent Arena Leaderboard](https://www.agent-arena.com/leaderboard) [agent-arena/README.md:54-56]().

### Code Entity to System Mapping
The following diagram maps the logical evaluation concepts to the specific files and data structures used in the `agent-arena` repository.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        BATTLE["Agent Battle Result"]
        RATING["ELO Rating"]
        COMP["Subcomponent Analysis"]
    end

    subgraph "Code Entity Space"
        V0_JSON["agent_ratings_V0.json"]
        ELO_NB["Agent_Arena_Elo_Rating.ipynb"]
        MODEL_JSON["modelratings_V0.json"]
        TOOL_JSON["toolratings_V0.json"]
    end

    BATTLE --- V0_JSON
    RATING --- ELO_NB
    COMP --- MODEL_JSON
    COMP --- TOOL_JSON
```
Sources: [agent-arena/README.md:32-52]()

## Usage and Execution

To replicate the ratings or evaluate new agents, developers use the provided Jupyter environment:
1.  Navigate to the `evaluation` directory [agent-arena/README.md:39-40]().
2.  Ensure Jupyter is installed [agent-arena/README.md:60-61]().
3.  Execute `Agent_Arena_Elo_Rating.ipynb` to process the JSON files and generate updated ELO scores [agent-arena/README.md:62-64]().

Sources: [agent-arena/README.md:58-64]()

---

# Page: Additional Resources

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/apibench.md](.github/ISSUE_TEMPLATE/apibench.md)
- [.github/ISSUE_TEMPLATE/custom-template.md](.github/ISSUE_TEMPLATE/custom-template.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/hosted-gorilla-.md](.github/ISSUE_TEMPLATE/hosted-gorilla-.md)
- [.github/workflows/bfcl-pipy-release.yml](.github/workflows/bfcl-pipy-release.yml)
- [berkeley-function-call-leaderboard/LOG_GUIDE.md](berkeley-function-call-leaderboard/LOG_GUIDE.md)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py)

</details>



This page provides an overview of supporting documentation, utilities, and processes that complement the core BFCL evaluation framework. These resources assist with debugging, development workflows, and understanding system components.

For detailed information about logging and debugging tools, see [Logging and Debugging](#7.1). For information about release workflows and CI/CD processes, see [CI/CD and Release Process](#7.2).

## Supporting Resources Overview

The Gorilla repository includes several categories of supporting resources:

| Resource Category | Components | Primary Purpose |
|------------------|------------|----------------|
| **Logging & Debugging** | Inference logs, visualization scripts, log structure documentation | Analyze model behavior and debug evaluation results |
| **Release Automation** | GitHub Actions workflow, CalVer versioning, PyPI publishing | Automated package distribution |
| **Parsing Utilities** | Java parser, JavaScript parser | Extract function calls from multi-language code |
| **Issue Templates** | Bug reports, Feature requests, APIBench reports | Standardized communication for repository maintenance |

The following diagram shows how these resources integrate with the core BFCL system:

```mermaid
graph TB
    subgraph "Core BFCL System"
        GenPipeline["Response Generation<br/>_llm_response_generation.py"]
        EvalPipeline["Evaluation Pipeline<br/>eval_runner.py"]
        Results["result/model/category/"]
    end
    
    subgraph "Logging Infrastructure"
        InferenceLogs["Inference Logs<br/>Embedded in results"]
        LogGuide["LOG_GUIDE.md<br/>Documentation"]
        VisScript["visualize_multi_turn_ground_truth_conversation.py"]
        
        InferenceLogs --> LogRoles["Log Roles:<br/>user, assistant, tool<br/>state_info, inference_input<br/>handler_log"]
        LogRoles --> Events["Handler Events:<br/>decode_success<br/>decode_failure<br/>empty_response<br/>force_quit"]
    end
    
    subgraph "Parsing Utilities"
        JavaParser["java_parser.py<br/>parse_java_function_call"]
        JSParser["js_parser.py<br/>parse_javascript_function_call"]
        
        JavaParser --> TreeSitterJava["tree_sitter_java<br/>JAVA_LANGUAGE"]
        JSParser --> TreeSitterJS["tree_sitter_javascript<br/>JS_LANGUAGE"]
    end
    
    subgraph "Release Automation"
        GHWorkflow["bfcl-pipy-release.yml<br/>GitHub Actions"]
        CalVer["CalVer Versioning<br/>YYYY.MM.DD.SERIAL"]
        PyPI["PyPI Package<br/>Trusted Publishing"]
        
        GHWorkflow --> VersionCompute["Compute version:<br/>commits since 00:00 UTC"]
        VersionCompute --> BuildStep["Build wheel & sdist<br/>setuptools-scm"]
        BuildStep --> PyPI
    end
    
    GenPipeline --> InferenceLogs
    Results --> InferenceLogs
    InferenceLogs --> LogGuide
    LogGuide --> VisScript
    
    EvalPipeline --> JavaParser
    EvalPipeline --> JSParser
    
    GHWorkflow -.->|publishes| BFCL["bfcl PyPI package"]
```
Sources: [.github/workflows/bfcl-pipy-release.yml:1-57](), [berkeley-function-call-leaderboard/LOG_GUIDE.md:1-38](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:1-136](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:1-64]()

## Inference Log Structure

BFCL includes comprehensive logging of the inference process to facilitate debugging. Logs are structured as a list representing conversational interactions between the model, system, and user [berkeley-function-call-leaderboard/LOG_GUIDE.md:7-8]().

### Log Role Types

The inference log structure uses the following roles [berkeley-function-call-leaderboard/LOG_GUIDE.md:9-22]():

| Role | Description |
|------|-------------|
| `user` | User's input or query |
| `assistant` | Model's raw response |
| `tool` | Output of a function execution |
| `state_info` | State of the backend API system at the end of each turn |
| `inference_input` | Snapshot of fully-transformed input before model API call |
| `handler_log` | Internal logs from the inference pipeline (e.g., `decode_success`, `decode_failure`) |

For details on analyzing these logs, see [Logging and Debugging](#7.1).

Sources: [berkeley-function-call-leaderboard/LOG_GUIDE.md:1-38]()

## Multi-Language Function Call Parsing

BFCL includes specialized parsers for extracting function calls from Java and JavaScript code. These utilize `tree-sitter` to navigate the abstract syntax tree of the model's output.

### Java Parser
The `java_parser.py` implements `parse_java_function_call` which handles complex Java structures including `method_invocation`, `array_creation_expression`, and `object_creation_expression` [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:10-50](). It specifically extracts method names and maps arguments, supporting both named and unnamed parameters [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:82-106]().

### JavaScript Parser
The `js_parser.py` implements `parse_javascript_function_call` which identifies `call_expression` nodes within a JavaScript program [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:10-55](). It recursively extracts arguments from the syntax tree and strips quotation marks from string literals [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:19-46]().

```mermaid
graph LR
    subgraph "Parser Logic"
        Input["Source Code"] --> TS["tree-sitter<br/>Language Parser"]
        TS --> Root["Root Node"]
        Root --> Traverse["Recursive Traversal"]
        Traverse --> Extract["Argument Mapping"]
    end
    
    subgraph "Language Entities"
        Extract --> Java["java_parser.py:<br/>method_invocation<br/>object_creation"]
        Extract --> JS["js_parser.py:<br/>call_expression<br/>assignment_expression"]
    end
```
Sources: [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:1-136](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:1-64]()

## CI/CD and Release Process

The project uses GitHub Actions for automated releases to PyPI. The workflow `bfcl-pipy-release.yml` computes a version based on CalVer (Calendar Versioning) and the number of commits made that day [.github/workflows/bfcl-pipy-release.yml:21-41]().

Key steps in the release pipeline:
1. **Version Computation**: Uses `date -u` and `git rev-list` to generate a `YYYY.MM.DD[.SERIAL]` string [.github/workflows/bfcl-pipy-release.yml:24-38]().
2. **Build**: Uses `python -m build` to create wheels and source distributions [.github/workflows/bfcl-pipy-release.yml:43-51]().
3. **Publish**: Deploys to PyPI using Trusted Publishing via `pypa/gh-action-pypi-publish` [.github/workflows/bfcl-pipy-release.yml:53-57]().

For more details, see [CI/CD and Release Process](#7.2).

Sources: [.github/workflows/bfcl-pipy-release.yml:1-57]()

## Ground Truth Visualization

For multi-turn categories, the repository provides a utility script `visualize_multi_turn_ground_truth_conversation.py` to simulate conversations between the ground truth and the system [berkeley-function-call-leaderboard/LOG_GUIDE.md:30-34](). This is essential for debugging multi-step logic where context might otherwise be unclear.

Sources: [berkeley-function-call-leaderboard/LOG_GUIDE.md:28-38]()

---

# Page: Logging and Debugging

# Logging and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [berkeley-function-call-leaderboard/LOG_GUIDE.md](berkeley-function-call-leaderboard/LOG_GUIDE.md)
- [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py](berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py)

</details>



This document describes the logging infrastructure in BFCL, including inference logs, handler events, debugging tools, and common troubleshooting workflows. For information about the evaluation process that consumes these logs, see [Evaluation Process](#2.5). For information about contributing new models and debugging handler implementations, see [2.9. Contributing Models]().

## Purpose and Scope

BFCL generates comprehensive logs during model inference to facilitate debugging and analysis. The logging system captures:
- Model inputs and outputs at each conversation turn.
- Function execution results.
- API system state changes (for multi-turn/agentic tests).
- Handler pipeline events (decode success/failure, force quit).
- Optional detailed input snapshots for format verification.

These logs are stored alongside model responses in result JSON files and can be visualized using provided utility scripts [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:1-139]().

---

## Inference Log Structure

Inference logs are structured as a list of entries, where each entry represents a message or event in the conversation. The log contains six distinct role types:

| Role | Description | When Generated |
|------|-------------|----------------|
| `user` | Represents the user's input or query [berkeley-function-call-leaderboard/LOG_GUIDE.md:9]() | Each conversation turn with a user message |
| `assistant` | Represents the model's raw response [berkeley-function-call-leaderboard/LOG_GUIDE.md:10]() | After each model inference call |
| `tool` | Represents the output of a function execution [berkeley-function-call-leaderboard/LOG_GUIDE.md:11]() | After successful function call decode and execution |
| `state_info` | Represents the state of the backend API system at the end of each turn [berkeley-function-call-leaderboard/LOG_GUIDE.md:12]() | Multi-turn/agentic only |
| `inference_input` | Snapshot of the fully-transformed input just before it's sent to the model API [berkeley-function-call-leaderboard/LOG_GUIDE.md:13]() | Before each inference (if enabled) |
| `handler_log` | Represents internal logs from the inference pipeline indicating stages and events [berkeley-function-call-leaderboard/LOG_GUIDE.md:18]() | At key stages during inference |

### Multi-Turn State Visualization

For multi-turn categories, the system logs the state of involved class instances. The utility script `visualize_multi_turn_ground_truth_conversation.py` simulates these interactions.

```mermaid
graph TD
    subgraph "State Tracking Space (Code Entity Space)"
        A["execute_multi_turn_func_call()<br/>multi_turn_utils.py"]
        B["involved_instances<br/>(Dict of Class Instances)"]
        C["vars(class_instance)<br/>(State Extraction)"]
        D["STATELESS_CLASSES<br/>(Filter)"]
    end

    subgraph "Natural Language Space (Log Output)"
        E["role: 'state_info'"]
        F["class_name: 'GorillaFileSystem'"]
        G["content: { 'root': '/', ... }"]
    end

    A --> B
    B --> D
    D --> C
    C --> E
    E --> F
    F --> G
```

**Sources:** [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:11-14, 42-58, 114-132](), [berkeley-function-call-leaderboard/LOG_GUIDE.md:12]()

---

## Handler Events and Pipeline Stages

The `handler_log` role tracks critical events in the inference pipeline. These events indicate processing outcomes and control flow decisions.

### Handler Event Types

| Event | Description | Logged Fields |
|-------|-------------|---------------|
| **decode_success** | Successful decoding of the model's raw response [berkeley-function-call-leaderboard/LOG_GUIDE.md:19]() | `model_response_decoded` contains parsed call |
| **empty_response** | Model handler returned an empty response (e.g., no function call) [berkeley-function-call-leaderboard/LOG_GUIDE.md:20]() | Pipeline proceeds to next turn |
| **decode_failure** | Failure in decoding the raw model response [berkeley-function-call-leaderboard/LOG_GUIDE.md:21]() | `model_response_decoded` contains raw response |
| **force_quit** | Forcefully ended after 20 unsuccessful attempts within one turn [berkeley-function-call-leaderboard/LOG_GUIDE.md:22]() | No further turns processed |

### Generation and Logging Flow

```mermaid
graph LR
    subgraph "Inference Logic (Code Entity Space)"
        H1["_llm_response_generation.py"]
        H2["multi_threaded_inference()"]
        H3["handler.inference()"]
        H4["decode_success / failure"]
    end

    subgraph "Storage (Log Output)"
        L1["result_*.json"]
        L2["inference_log List"]
        L3["handler_log Entry"]
    end

    H1 --> H2
    H2 --> H3
    H3 --> H4
    H4 --> L3
    L3 --> L2
    L2 --> L1
```

**Sources:** [berkeley-function-call-leaderboard/LOG_GUIDE.md:18-23](), [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:67-112]()

---

## Debugging Multi-Turn Ground Truth

For multi-turn categories, ground truth can be difficult to interpret without context. BFCL provides a utility script to simulate the conversation between the ground truth and the system.

### Ground Truth Visualization Script
The script `visualize_multi_turn_ground_truth_conversation.py` performs the following steps:
1. Loads dataset and ground truth entries [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:19-20]().
2. Initializes the state of the backend system using `execute_multi_turn_func_call` with an empty call list [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:32-40]().
3. Iterates through each turn, logging the query, the ground truth assistant response, and the resulting tool execution [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:60-112]().
4. Captures the system state (instance variables) after each turn, excluding `STATELESS_CLASSES` [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:114-132]().
5. Writes the resulting conversation log to `berkeley-function-call-leaderboard/bfcl_eval/scripts/ground_truth_conversation` [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:134-138]().

### Usage
```bash
cd berkeley-function-call-leaderboard/bfcl_eval/scripts
python visualize_multi_turn_ground_truth_conversation.py
```

**Sources:** [berkeley-function-call-leaderboard/LOG_GUIDE.md:30-38](), [berkeley-function-call-leaderboard/bfcl_eval/scripts/visualize_multi_turn_ground_truth_conversation.py:1-139]()

---

## Logging Control Flags

Users can modify the verbosity and content of logs during the generation process using specific CLI flags.

| Flag | Description | Code Reference |
|------|-------------|----------------|
| `--include-input-log` | Enables the `inference_input` role to see the raw prompt sent to the model [berkeley-function-call-leaderboard/LOG_GUIDE.md:3, 15]() | `LOG_GUIDE.md:3` |
| `--exclude-state-log` | Prevents the inclusion of `state_info` entries in the log [berkeley-function-call-leaderboard/LOG_GUIDE.md:12]() | `LOG_GUIDE.md:12` |

**Sources:** [berkeley-function-call-leaderboard/LOG_GUIDE.md:3-17]()

---

## Single Turn Logging
For single-turn categories, the logging is more restricted. Only the `inference_input` (under the `handler_log` role) is available because there is no extended interaction with the system or multi-step tool execution [berkeley-function-call-leaderboard/LOG_GUIDE.md:24-26]().

**Sources:** [berkeley-function-call-leaderboard/LOG_GUIDE.md:24-26]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bfcl-pipy-release.yml](.github/workflows/bfcl-pipy-release.yml)
- [.github/workflows/push-apizoo-updates.yml](.github/workflows/push-apizoo-updates.yml)
- [.github/workflows/validate-apizoo-contribution.yml](.github/workflows/validate-apizoo-contribution.yml)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py)
- [openfunctions/README.md](openfunctions/README.md)
- [openfunctions/requirements.txt](openfunctions/requirements.txt)
- [openfunctions/utils/java_parser.py](openfunctions/utils/java_parser.py)
- [openfunctions/utils/js_parser.py](openfunctions/utils/js_parser.py)

</details>



This document describes the automated release workflow for publishing the Berkeley Function Call Leaderboard (BFCL) to PyPI, the API Zoo contribution validation pipeline, and the language-specific function call parsing utilities (Java/JavaScript) used for evaluation.

## Overview

The Gorilla ecosystem utilizes GitHub Actions for continuous delivery and data validation. The BFCL package follows a Calendar Versioning (CalVer) strategy for PyPI releases, triggered by merges to the `main` branch. Parallel to this, the project maintains an "API Zoo" index which uses automated workflows to validate new API documentation contributions for duplicates and errors before indexing them.

---

## PyPI Release Workflow

### Automated Release Pipeline

The release process for the `bfcl` package is defined in [.github/workflows/bfcl-pipy-release.yml:1-57]() and executes automatically on every push to the `main` branch.

```mermaid
graph TB
    Push["Push to main branch"] --> RepoCheck{"Repository check:<br/>ShishirPatil/gorilla?"}
    RepoCheck -->|"Yes"| Checkout["Checkout code<br/>fetch-depth: 0"]
    RepoCheck -->|"No"| Skip["Skip workflow"]
    
    Checkout --> CalVer["Compute CalVer version<br/>steps.ver"]
    
    subgraph "Version Calculation"
        CalVer --> GetDate["DATE = YYYY.MM.DD<br/>(UTC)"]
        GetDate --> CountCommits["Count commits since<br/>00:00 UTC today"]
        CountCommits --> Serial["SERIAL = commits - 1"]
        Serial --> VersionFormat{"SERIAL == 0?"}
        VersionFormat -->|"Yes"| SimpleVer["VERSION = DATE"]
        VersionFormat -->|"No"| SerialVer["VERSION = DATE.SERIAL"]
    end
    
    SimpleVer --> BuildStep
    SerialVer --> BuildStep
    
    subgraph "Build Process"
        BuildStep["Build wheel & sdist<br/>working-directory:<br/>berkeley-function-call-leaderboard"] --> SetEnv["Set env:<br/>SETUPTOOLS_SCM_PRETEND_VERSION"]
        SetEnv --> PipInstall["Install build tools:<br/>build, setuptools-scm[toml]>=8"]
        PipInstall --> PyBuild["python -m build"]
        PyBuild --> ListDist["ls -l dist/"]
    end
    
    ListDist --> Publish["Publish to PyPI<br/>pypa/gh-action-pypi-publish@v1<br/>packages-dir: dist/"]
    
    Publish --> PyPI["PyPI Registry<br/>bfcl package"]
    
    style CalVer fill:#f9f9f9
    style BuildStep fill:#f9f9f9
    style Publish fill:#f9f9f9
```

**Diagram: BFCL PyPI Release Workflow**

Sources: [.github/workflows/bfcl-pipy-release.yml:1-57]()

### Calendar Versioning (CalVer) Strategy

The workflow implements CalVer with automatic serial numbering to ensure unique version identifiers for multiple releases on the same day:

| Component | Format | Example | Description |
|-----------|--------|---------|-------------|
| **Date** | `YYYY.MM.DD` | `2025.06.08` | UTC date of release |
| **Serial** | `.N` | `.0`, `.1`, `.2` | Zero-indexed counter for multiple releases same day |
| **Full Version** | `YYYY.MM.DD[.N]` | `2025.06.08` or `2025.06.08.1` | Serial omitted if only one release that day |

**Version Calculation Logic** [.github/workflows/bfcl-pipy-release.yml:21-41]():
1. **Get current UTC date**: `date -u '+%Y.%m.%d'`
2. **Count commits today**: `git rev-list --count --since="YYYY-MM-DD 00:00" HEAD` [.github/workflows/bfcl-pipy-release.yml:28-29]()
3. **Calculate serial**: `SERIAL = COMMITS_TODAY - 1` [.github/workflows/bfcl-pipy-release.yml:32]()
4. **Injection**: The version is passed to `setuptools-scm` via `SETUPTOOLS_SCM_PRETEND_VERSION` [.github/workflows/bfcl-pipy-release.yml:46]().

Sources: [.github/workflows/bfcl-pipy-release.yml:21-46]()

---

## API Zoo Contribution Pipeline

The API Zoo contains datasets of API documentation used for training and evaluation. Contributions are managed via two primary workflows.

### Validation Workflow
Triggered on pull requests modifying `data/apizoo/**` [.github/workflows/validate-apizoo-contribution.yml:4-8]().
- **Duplicate Check**: Sends the data to `https://apizooindex.gorilla-llm.com/api/validate` using `curl` [.github/workflows/validate-apizoo-contribution.yml:32]().
- **PR Feedback**: If the response contains `"duplicate": true`, the workflow automatically comments on the PR using `peter-evans/create-or-update-comment` [.github/workflows/validate-apizoo-contribution.yml:45-79]().

### Update Workflow
Triggered on push to `main` for paths in `data/apizoo/**` [.github/workflows/push-apizoo-updates.yml:3-8]().
- **Indexing**: Iterates through changed files, appends the `file_url` using `jq` [.github/workflows/push-apizoo-updates.yml:31](), and POSTs to the indexer server with a `Bearer` token [.github/workflows/push-apizoo-updates.yml:34]().
- **Error Reporting**: If the HTTP status is not 200, it creates a GitHub Issue describing the failure [.github/workflows/push-apizoo-updates.yml:37-67]().

Sources: [.github/workflows/validate-apizoo-contribution.yml:1-80](), [.github/workflows/push-apizoo-updates.yml:1-68]()

---

## Function Call Parsing Utilities

The BFCL package includes `tree-sitter` based parsers for Java and JavaScript. These are critical for the AST (Abstract Syntax Tree) evaluation phase where model-generated strings must be converted into structured data for comparison.

### Java Parser
The Java parser uses `tree-sitter-java` [.berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:2-4]() to handle complex Java syntax.

**Key Capabilities**:
- **Method Invocations**: Parses `object.method(args)` and extracts both class and method names [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:109-117]().
- **Object/Array Creation**: Specifically handles `new Object[]` and `new Type(args)` structures [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:41-67]().
- **Collection Types**: Support for Java `Set` syntax `{item1, item2}` [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:68-75]().

### JavaScript Parser
The JavaScript parser uses `tree-sitter-javascript` [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:2-4]().

**Key Capabilities**:
- **Argument Extraction**: Recursively extracts named parameters from `assignment_expression` nodes [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:19-35]().
- **Type Handling**: Differentiates between `identifier`, `true` (boolean), and string literals [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:37-45]().

### Implementation Mapping

```mermaid
graph LR
    subgraph "Parser Implementation Space"
        JParser["java_parser.py"]
        JSParser["js_parser.py"]
    end

    subgraph "Code Entity Space"
        JParser --- PJC["parse_java_function_call"]
        JParser --- TN["traverse_node"]
        JSParser --- PJSC["parse_javascript_function_call"]
        JSParser --- EA["extract_arguments"]
    end

    subgraph "External Dependencies"
        PJC --> TSJ["tree-sitter-java"]
        PJSC --> TSJS["tree-sitter-javascript"]
    end
```

**Diagram: Parser Implementation Mapping**

Sources: [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/java_parser.py:1-136](), [berkeley-function-call-leaderboard/bfcl_eval/model_handler/parser/js_parser.py:1-64](), [openfunctions/requirements.txt:6-9]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [berkeley-function-call-leaderboard/CHANGELOG.md](berkeley-function-call-leaderboard/CHANGELOG.md)
- [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md](berkeley-function-call-leaderboard/SUPPORTED_MODELS.md)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py](berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py)
- [berkeley-function-call-leaderboard/bfcl_eval/constants/supported_models.py](berkeley-function-call-leaderboard/bfcl_eval/constants/supported_models.py)
- [berkeley-function-call-leaderboard/bfcl_eval/data/README.md](berkeley-function-call-leaderboard/bfcl_eval/data/README.md)
- [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py](berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py)
- [berkeley-function-call-leaderboard/pyproject.toml](berkeley-function-call-leaderboard/pyproject.toml)
- [data/README.md](data/README.md)
- [goex/README.md](goex/README.md)
- [goex/cli.py](goex/cli.py)
- [goex/docker/docker/dockerfile](goex/docker/docker/dockerfile)
- [goex/docker/mysql_docker/dockerfile](goex/docker/mysql_docker/dockerfile)
- [goex/docker/sqllite_docker/dockerfile](goex/docker/sqllite_docker/dockerfile)
- [openfunctions/openfunctions-v1/README.md](openfunctions/openfunctions-v1/README.md)
- [raft/README.md](raft/README.md)
- [raft/raft.py](raft/raft.py)
- [raft/sample_data/UC_Berkeley_short.pdf](raft/sample_data/UC_Berkeley_short.pdf)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the Gorilla ecosystem, including the Berkeley Function Calling Leaderboard (BFCL), RAFT, and GoEx.

## Core Concepts

### APIBench
The foundational dataset for the Gorilla project. It consists of a large collection of APIs (initially 1,600+) curated from HuggingFace, TorchHub, and TensorFlow Hub, used to train and evaluate the original Gorilla models [README.md:41-45]().

### API Zoo
A community-driven repository of API documentations in a standardized JSON format. It allows developers to contribute their own APIs to be used for training or evaluating Gorilla models [data/README.md:1-5]().

### AST Evaluation (Abstract Syntax Tree)
A method of evaluating model-generated function calls by parsing the output into a syntax tree and comparing it against a ground truth. This checks for structural and parameter correctness without executing the code [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:115-117]().

### Executable Evaluation
A "live" evaluation method where the generated function call is actually executed against a backend (simulated or real). This verifies if the API call is not only syntactically correct but also functionally valid in a real-world scenario [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:123-125]().

### FC Mode (Function Calling)
A model configuration where the LLM uses native tool-calling capabilities (e.g., OpenAI's `tools` parameter). The model is aware of the function schema as a structured input rather than just text in a prompt [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:7-9]().

### Prompt Mode
A configuration for models that either lack native FC support or are being tested on their ability to follow formatting instructions provided within the system prompt. In this mode, function definitions are passed as raw text [berkeley-function-call-leaderboard/SUPPORTED_MODELS.md:10-12]().

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BFCL** | Berkeley Function Calling Leaderboard. The primary evaluation framework for LLM tool-use | [pyproject.toml:8-8]() |
| **CoT Answer** | Chain-of-Thought Answer. Used in RAFT to provide step-by-step reasoning before the final answer | [raft/README.md:76-76]() |
| **Distractors** | Irrelevant documents or code snippets injected into a context to test a model's retrieval and filtering robustness | [raft/raft.py:54-54]() |
| **GoEx** | Gorilla Execution Engine. A runtime for executing LLM-generated actions like API calls or DB queries | [README.md:25-25]() |
| **Oracle Document** | The specific document or chunk that contains the actual answer to a query in a RAG setting | [raft/raft.py:55-55]() |
| **RAFT** | Retrieval-Augmented Fine-Tuning. A recipe for adapting LLMs to domain-specific RAG by training on {Q, A, D} triplets | [raft/README.md:1-3]() |

## Implementation Entities

### Model Handlers
The `ModelHandler` system is the core abstraction for interacting with different LLMs. It handles prompt formatting, API calls (or local inference), and response parsing.

*   **OSSHandler**: Base class for Open Source Models running locally via vLLM or SGLang [berkeley-function-call-leaderboard/bfcl_eval/model_handler/local_inference/functiongemma.py:5-5]().
*   **APIHandler**: Base class for models accessed via external provider APIs (e.g., `OpenAIResponsesHandler`, `ClaudeHandler`) [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py:4-33]().

### Data Flow: RAFT Dataset Generation
The following diagram illustrates how the `raft.py` script processes documents into fine-tuning datasets.

**RAFT Pipeline Diagram**
```mermaid
graph TD
    DOC["Input Document (PDF/TXT/API)"] --> CHUNK["get_chunks()"]
    CHUNK --> SEM["SemanticChunker"]
    SEM --> GEN["generate_chunk_instructions()"]
    GEN --> LLM["LLM (GPT-4/Llama)"]
    LLM --> TRIPLET["{Question, CoT_Answer, Documents}"]
    TRIPLET --> DIST["Inject Distractors"]
    DIST --> SAVE["DatasetConverter (HF/JSONL)"]

    subgraph "raft.py"
        CHUNK
        SEM
        GEN
    end
```
*Sources: [raft/raft.py:71-114](), [raft/raft.py:149-150](), [raft/README.md:73-78]()*

### System Architecture: BFCL Evaluation
This diagram shows the relationship between the `bfcl` CLI and the internal model configuration and handler systems.

**BFCL Execution Flow**
```mermaid
graph LR
    CLI["bfcl_eval.__main__:cli"] -->|--model| CFG["ModelConfig (model_config.py)"]
    CFG -->|Registry| HANDLER["ModelHandler (e.g. FunctionGemmaHandler)"]
    HANDLER -->|Inference| INF["Response Generation"]
    INF -->|Output| EVAL["Evaluation Pipeline (AST/Exec)"]
    
    subgraph "Constants"
        CFG
        SUPPORTED["SUPPORTED_MODELS list"]
    end
```
*Sources: [berkeley-function-call-leaderboard/bfcl_eval/constants/model_config.py:81-97](), [berkeley-function-call-leaderboard/bfcl_eval/constants/supported_models.py:15-190](), [pyproject.toml:53-53]()*

## Domain Concepts

### Agentic Domain
Introduced in BFCL V4, this domain focuses on complex, multi-step tasks. It includes categories like **Web Search** (multi-hop reasoning) and **Memory Management** (KV stores, vector databases) [berkeley-function-call-leaderboard/CHANGELOG.md:10-12]().

### Multi-Turn Evaluation
A stateful evaluation category where the model must maintain context across multiple interactions. It uses backends like `GorillaFileSystem` or `TravelAPI` to track state changes [berkeley-function-call-leaderboard/CHANGELOG.md:87-88]().

### Relevance Detection
A specific test category where models are provided with tools that are *not* relevant to the user's request. The model is evaluated on its ability to refrain from calling a function and instead provide a standard chat response [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:131-133]().

### Format Sensitivity
Evaluates how robust a model is to slight variations in the prompt or function definitions, ensuring that the function calling capability is not brittle [berkeley-function-call-leaderboard/CHANGELOG.md:48-48]().

*Sources: [berkeley-function-call-leaderboard/CHANGELOG.md:1-66](), [berkeley-function-call-leaderboard/bfcl_eval/data/README.md:107-133](), [openfunctions/openfunctions-v1/README.md:7-16]()*
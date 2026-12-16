<!-- source: DeepWiki mcp.deepwiki.com · repo ShishirPatil/gorilla · page 2 Berkeley Function Call Leaderboard (BFCL) · fetched 2026-11-19 -->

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


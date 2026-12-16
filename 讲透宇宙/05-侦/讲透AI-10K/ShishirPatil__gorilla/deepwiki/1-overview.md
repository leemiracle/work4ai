<!-- source: DeepWiki mcp.deepwiki.com · repo ShishirPatil/gorilla · page 1 Overview · fetched 2026-11-19 -->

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


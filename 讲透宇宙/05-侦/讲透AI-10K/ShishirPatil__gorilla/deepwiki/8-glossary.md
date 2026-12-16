<!-- source: DeepWiki mcp.deepwiki.com · repo ShishirPatil/gorilla · page 8 Glossary · fetched 2026-11-19 -->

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
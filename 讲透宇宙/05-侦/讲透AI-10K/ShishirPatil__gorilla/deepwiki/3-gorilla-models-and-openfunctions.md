<!-- source: DeepWiki mcp.deepwiki.com · repo ShishirPatil/gorilla · page 3 Gorilla Models and OpenFunctions · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 7 Advanced Applications · fetched 2026-11-19 -->

# Advanced Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/minicpm4/bitcpm4-benchmark.png](assets/minicpm4/bitcpm4-benchmark.png)
- [assets/minicpm4/minicpm4.1_speed.png](assets/minicpm4/minicpm4.1_speed.png)
- [assets/wechat.jpg](assets/wechat.jpg)
- [demo/minicpm4/MCP/README.md](demo/minicpm4/MCP/README.md)
- [demo/minicpm4/MCP/README_en.md](demo/minicpm4/MCP/README_en.md)
- [demo/minicpm4/MCP/assets/logo.png](demo/minicpm4/MCP/assets/logo.png)
- [demo/minicpm4/MCP/available_tool_example.json](demo/minicpm4/MCP/available_tool_example.json)
- [demo/minicpm4/MCP/eval_scripts.py](demo/minicpm4/MCP/eval_scripts.py)
- [demo/minicpm4/MCP/generate_example.py](demo/minicpm4/MCP/generate_example.py)
- [demo/minicpm4/MCP/requirements.txt](demo/minicpm4/MCP/requirements.txt)

</details>



This page provides an overview of specialized applications and advanced capabilities built on top of MiniCPM models. These applications demonstrate how MiniCPM models can be adapted for complex, real-world use cases including function calling, code interpretation, automated survey generation, tool integration via Model Context Protocol (MCP), and retrieval-augmented generation.

For basic model usage and inference information, see [Getting Started](#3). For fine-tuning techniques, see [Model Fine-tuning](#5).

## Application Overview

The MiniCPM model family supports several advanced applications that extend beyond standard text generation. The ecosystem spans from the reasoning-heavy MiniCPM3 series to the agent-centric MiniCPM4-MCP and specialized survey generation tools.

MiniCPM5-1B introduces **Hybrid Reasoning**, allowing users to toggle between fast assistance and deliberate reasoning via the `enable_thinking` flag [README.md:31-33]().

```mermaid
flowchart TD
    MiniCPM["MiniCPM Model Family"] --> MiniCPM3["MiniCPM3-4B Applications"]
    MiniCPM --> MiniCPM4["MiniCPM4-8B Applications"]
    MiniCPM --> MiniCPM5["MiniCPM5-1B Applications"]
    
    MiniCPM3 --> FunctionCalling["Function Calling"]
    MiniCPM3 --> CodeInterpreter["Code Interpreter"]
    MiniCPM3 --> RAG["RAG Integration"]
    
    MiniCPM4 --> SurveyGen["MiniCPM4-Survey"]
    MiniCPM4 --> MCPIntegration["MiniCPM4-MCP"]
    
    MiniCPM5 --> HybridReasoning["Hybrid Reasoning (think)"]
    MiniCPM5 --> DesktopPet["Desktop Pet Application"]
    
    subgraph "Specialized Components"
        FunctionCalling --> FC1["parse_tool_for_minicpm3"]
        FunctionCalling --> FC2["resolve_ast_call"]
        
        CodeInterpreter --> CI1["code_interpreter.py"]
        
        SurveyGen --> SG1["Plan-Retrieve-Write Framework"]
        
        MCPIntegration --> MCP1["16 MCP Servers"]
        MCPIntegration --> MCP2["generate_example.py"]
    end
```

Sources:
- [README.md:25-47]()
- [demo/minicpm4/MCP/README_en.md:22-29]()
- [demo/minicpm4/MCP/generate_example.py:71-124]()

## Function Calling

Function calling enables MiniCPM models to generate structured outputs that conform to predefined function schemas, enabling integration with external APIs and tools.

### MiniCPM4-MCP Tool Calling Architecture
MiniCPM4-MCP uses a sophisticated parsing pipeline to bridge natural language requests to code-based tool execution. It utilizes Python's Abstract Syntax Tree (AST) to ensure generated calls are syntactically valid before execution.

```mermaid
flowchart TD
    UserQuery["User Query"] --> MiniCPM4["MiniCPM4-MCP"]
    MiniCPM4 --> ToolCallFormat["<|tool_call_start|>...python code...<|tool_call_end|>"]
    ToolCallFormat --> parse_tool_for_minicpm3["parse_tool_for_minicpm3()"]
    parse_tool_for_minicpm3 --> resolve_ast_call["resolve_ast_call()"]
    resolve_ast_call --> ASTParser["ast.parse()"]
    ASTParser --> ToolExecution["Tool Execution"]
    
    subgraph "generate_example.py"
        parse_tool_for_minicpm3
        resolve_ast_call
    end
    
    subgraph "Python Standard Library"
        ASTParser
    end
```

### Implementation Details
The MiniCPM4-MCP implementation uses custom AST parsing to extract tool calls:
- `parse_tool_for_minicpm3()`: Main entry point for extracting tool calls from model output sequences [demo/minicpm4/MCP/generate_example.py:71-124]().
- `resolve_ast_call()`: Recursively resolves function names and keyword arguments from `ast.Call` nodes [demo/minicpm4/MCP/generate_example.py:9-23]().
- `resolve_ast_by_type()`: Handles diverse Python types including constants, lists, and dicts within tool arguments [demo/minicpm4/MCP/generate_example.py:25-69]().

For details, see [Function Calling](#7.1).

Sources:
- [demo/minicpm4/MCP/generate_example.py:9-124]()
- [demo/minicpm4/MCP/README_en.md:158-168]()

## Code Interpreter

The code interpreter allows MiniCPM3-4B to write and execute Python code in a sandboxed environment, enabling complex problem-solving, data analysis, and visualization tasks.

The system uses the `code_interpreter.py` entrypoint to manage the lifecycle of code generation and execution. It provides the model with the ability to verify its own logic through execution results before presenting a final answer to the user.

For details, see [Code Interpreter](#7.2).

Sources:
- [README.md:47-51]()

## Survey Generation (MiniCPM4-Survey)

MiniCPM4-Survey is a specialized application built on MiniCPM4-8B that autonomously generates academic survey papers using a Plan-Retrieve-Write framework.

Key features include:
- **ArXiv Database Integration**: Uses preprocessing scripts to index academic papers for retrieval.
- **Retriever Module**: Manages the interface with the vector index to find relevant literature.
- **Multi-step RL Training**: The model is trained using reinforcement learning with multi-aspect rewards (Structure, Content, Citations) to ensure technical depth and factual accuracy.

For details, see [Survey Generation (MiniCPM4-Survey)](#7.3).

Sources:
- [README.md:40-41]()

## Tool Use with MCP

MiniCPM4-MCP integrates the **Model Context Protocol (MCP)**, allowing the model to interact with 16 different tool servers covering office, lifestyle, and information domains [demo/minicpm4/MCP/README_en.md:22-29]().

### MCP Ecosystem Mapping
The following diagram maps the model's internal parsing logic to the external MCP server entities.

```mermaid
flowchart LR
    ModelOutput["Model Text Output"] -- "Regex/Split" --> ToolString["Python-style Call String"]
    ToolString -- "ast.parse()" --> ASTNode["ast.Call Object"]
    ASTNode -- "resolve_ast_call()" --> JSONCall["Structured JSON Tool Call"]
    
    JSONCall -- "MCP Client" --> MCPServer["MCP Server Entity"]
    
    subgraph "Supported MCP Servers"
        MCPServer --> Airbnb["mcp-server-airbnb"]
        MCPServer --> Slack["slack-server"]
        MCPServer --> Filesystem["mcp-filesystem-server"]
        MCPServer --> Calculator["mcp-server-calculator"]
    end
```

### Performance Evaluation
Performance is measured using `eval_scripts.py`, which calculates:
- **Function Accuracy**: Correctness of the predicted function name [demo/minicpm4/MCP/eval_scripts.py:91]().
- **Argument Name Accuracy**: Correctness of parameter keys [demo/minicpm4/MCP/eval_scripts.py:92]().
- **Argument Value Accuracy**: Correctness of parameter values after normalization via `normalize_value()` [demo/minicpm4/MCP/eval_scripts.py:6-14]().

For details, see [Tool Use with MCP](#7.4).

Sources:
- [demo/minicpm4/MCP/README_en.md:22-29]()
- [demo/minicpm4/MCP/eval_scripts.py:21-100]()
- [demo/minicpm4/MCP/available_tool_example.json:1-78]()

## RAG Capabilities

MiniCPM offers comprehensive Retrieval-Augmented Generation capabilities through specialized models and enhanced integration with frameworks like LangChain.

The RAG suite includes:
- **MiniCPM-Embedding**: Efficient models for generating vector representations of documents [README.md:48-49]().
- **MiniCPM-Reranker**: Models for fine-grained ranking of retrieved candidates.
- **LLMxMapReduce**: A framework designed for infinite context RAG, allowing the model to process massive datasets by mapping queries across chunks and reducing results [README.md:47]().

For details, see [RAG Capabilities](#7.5).

Sources:
- [README.md:47-49]()

---


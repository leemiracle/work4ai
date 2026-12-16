<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [src/enums.py](src/enums.py)
- [src/gen.py](src/gen.py)
- [src/gpt_langchain.py](src/gpt_langchain.py)
- [src/gradio_runner.py](src/gradio_runner.py)
- [src/prompter.py](src/prompter.py)
- [src/utils.py](src/utils.py)
- [src/version.py](src/version.py)
- [tests/test_client_calls.py](tests/test_client_calls.py)
- [tests/test_prompter.py](tests/test_prompter.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides an overview of the core architecture of h2oGPT, explaining the main components and how they interact with each other. The architecture is designed to be modular, allowing flexibility in model selection, document handling, and interface options.

For detailed information about document processing capabilities, see [Document Q&A System](#4). For agent capabilities, see [Agent System](#5). For deployment options, see [Deployment Options](#6).

## High-Level Architecture Overview

h2oGPT is structured with several abstraction layers that separate user interfaces, core engine functionality, and model access methods. This allows the system to support multiple interaction methods while maintaining consistent generation capabilities.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface"]
        Web["Gradio Web UI"]
        API["OpenAI-Compatible API"]
    end

    subgraph "Core Engine"
        Gen["gen.py<br/>Generation Logic"]
        Prompter["prompter.py<br/>Prompt Management"]
        LangchainHandler["gpt_langchain.py<br/>Document Processing"]
    end

    subgraph "Model Access Layer"
        LocalModels["Local HF Models"]
        LlamaCpp["Llama.cpp Models"]
        InferenceServers["Inference Servers"]
        ExternalAPIs["External APIs<br/>(OpenAI, Anthropic, etc.)"]
    end

    CLI --> Gen
    Web --> |"gradio_runner.py"| Gen
    API --> |"client_test.py"| Gen
    
    Gen --> LocalModels
    Gen --> LlamaCpp
    Gen --> InferenceServers
    Gen --> ExternalAPIs
    
    Gen --> Prompter
    Gen --> LangchainHandler
```

Sources: [src/gen.py:113-272](), [src/gradio_runner.py:272-442]()), [generate.py:11-16]()

## Main Entry Points

h2oGPT has three main entry points that all converge on the core generation system:

1. **Command Line Interface**: Direct Python execution via `generate.py`
2. **Gradio Web UI**: Interactive web interface managed by `gradio_runner.py`
3. **OpenAI-Compatible API**: REST API that mimics OpenAI's interface

```mermaid
flowchart TD
    subgraph "Entry Points"
        A1["generate.py<br/>CLI Entry Point"]
        A2["gradio_runner.py<br/>Web UI Entry Point"]
        A3["OpenAI-Compatible API Server"]
    end

    subgraph "Core Functions"
        B["main() in gen.py<br/>Central Configuration Function"]
        C["evaluate() in gen.py<br/>Generation Function"]
    end

    A1 -->|"H2O_Fire(main)"| B
    A2 -->|"go_gradio() ->main()"| B
    A3 -->|"API routes -> evaluate()"| C

    B -->|"Configures system"| C
```

Sources: [generate.py:11-16](), [src/gen.py:113-272](), [src/gradio_runner.py:272-442]()

## Generation System

The heart of h2oGPT is its generation system, which handles prompt construction, model interaction, and response processing.

```mermaid
flowchart TD
    A["evaluate() in gen.py"] -->|"1. Prepares input"| B["get_limited_prompt()"]
    B -->|"2. Manages context window"| C["Prompt Construction"]
    C -->|"3. Adds LangChain context"| D["LangChain Integration"]
    D -->|"4. Creates prompt"| E["Prompter.get_prompt()"]
    E -->|"5. Tokenizes input"| F["Model Inference"]
    
    F -->|"Local models"| G1["HuggingFace Models"]
    F -->|"Llama.cpp models"| G2["C++ Optimized Models"]
    F -->|"Remote models"| G3["Inference Servers/APIs"]
    
    G1 --> H["Response Processing"]
    G2 --> H
    G3 --> H
    
    H -->|"Handles streaming"| I["Final Response"]
```

Sources: [src/gen.py:94-104]()), [src/gen.py:231-272](), [src/prompter.py:287-325]()

### Key Components of Generation

1. **Input Preparation**: The system takes a user query, chat history, and optional context documents.
2. **Context Management**: Using `get_limited_prompt()`, the system ensures inputs fit within model context windows.
3. **Prompt Construction**: The `Prompter` class uses model-specific templates to format inputs.
4. **Model Inference**: Supports various model access methods (local, inference servers, APIs).
5. **Response Processing**: Handles streaming, token counting, source citation, etc.

Sources: [src/gen.py:231-272](), [src/prompter.py:287-325]()

## Model Management

h2oGPT supports multiple model access methods, configured through a modular architecture.

```mermaid
flowchart TD
    subgraph "Model Types"
        A1["Local HuggingFace Models"]
        A2["Llama.cpp Models"]
        A3["Inference Servers"]
        A4["External APIs"]
    end

    subgraph "Model Configuration"
        B1["model_lock"]
        B2["Quantization Options<br/>(4-bit, 8-bit, GPTQ, AWQ)"]
        B3["Flash Attention"]
        B4["GPU Management"]
    end

    subgraph "Model Loading"
        C["get_model() in gen.py"]
        D["get_model_retry()"]
    end

    A1 --> C
    A2 --> C
    A3 --> C
    A4 --> C
    
    B1 --> C
    B2 --> C
    B3 --> C
    B4 --> C
    
    C --> D
    D --> E["Loaded Model for Inference"]
```

Sources: [src/gen.py:594-664](), [src/model_utils.py]()

### Model Loading Process

The model loading process is handled by `get_model()` and related functions:

1. **Model Source Selection**: Based on configuration, selects local model, inference server, or API.
2. **Optimization Configuration**: Sets up quantization, GPU allocation, and other optimizations.
3. **Model Initialization**: Creates the appropriate model instance or client connection.
4. **Retry Mechanism**: Uses `get_model_retry()` to handle potential loading issues.

## Prompting System

The `Prompter` class in `prompter.py` manages prompt templates for different model types. It handles the mapping from different model families to their expected prompt formats.

```mermaid
classDiagram
    class Prompter {
        +prompt_type: str
        +prompt_dict: dict
        +jinja_template: str
        +chat_template: bool
        +generate_prompt(data_point)
        +get_response(model_output)
    }
    
    class PromptType {
        +template: -3
        +unknown: -2
        +custom: -1
        +plain: 0
        +instruct: 1
        +human_bot: 3
        +llama2: 29
        +mistral: 34
        +...
    }
    
    Prompter --> PromptType: uses
    
    class prompt_type_to_model_name {
        +mapping: dict
    }
    
    Prompter --> prompt_type_to_model_name: references
```

The prompting system supports:

- **Model-Specific Templates**: Different models require different prompt formats
- **Chat Templates**: Support for HuggingFace transformers chat templates
- **System Prompts**: Configurable system prompts for models that support them
- **Custom Prompts**: User-defined custom prompt templates

Sources: [src/prompter.py:1-116](), [src/prompter.py:287-325](), [src/enums.py:4-80]()

## Document Processing Architecture

h2oGPT features a comprehensive document processing system based on LangChain for document ingestion, storage, and retrieval.

```mermaid
flowchart TD
    subgraph "Document Input Sources"
        A1["File Upload"]
        A2["URL Content"]
        A3["Text Input"]
    end

    subgraph "Document Processing"
        B1["Document Loading<br/>Various Loaders"]
        B2["Text Splitting<br/>Chunking"]
        B3["Embedding Generation"]
    end

    subgraph "Vector Databases"
        C1["Chroma"]
        C2["FAISS"]
        C3["Weaviate"]
        C4["Qdrant"]
    end

    subgraph "Query Processing"
        D1["Question Analysis"]
        D2["Relevant Chunk Retrieval"]
        D3["Context Assembly"]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1
    
    B1 --> B2
    B2 --> B3
    B3 --> C1
    B3 --> C2
    B3 --> C3
    B3 --> C4
    
    D1 --> D2
    C1 --> D2
    C2 --> D2
    C3 --> D2
    C4 --> D2
    D2 --> D3
    D3 --> E["LLM Context"]
```

Sources: [src/gpt_langchain.py:132-258](), [src/gpt_langchain.py:312-419]()

### Document Processing Flow

1. **Document Loading**: Using various loaders to handle different file types
2. **Text Chunking**: Splitting documents into manageable pieces
3. **Embedding Generation**: Creating vector representations of text chunks
4. **Vector Database Storage**: Storing embeddings in a vector database
5. **Retrieval**: Finding relevant chunks based on query similarity
6. **Context Assembly**: Combining retrieved chunks with the user query for the LLM

### Database Management

Vector databases are managed through a set of functions that handle creation, updating, and querying:

- `get_db()`: Create or retrieve a vector database
- `add_to_db()`: Add new documents to an existing database
- `get_existing_db()`: Load a previously created database
- `del_from_db()`: Remove documents from a database

Sources: [src/gpt_langchain.py:132-258](), [src/gpt_langchain.py:312-419]()

## Web UI Architecture

The web UI is built with Gradio and managed through the `gradio_runner.py` module.

```mermaid
flowchart TD
    subgraph "Web UI Components"
        A1["Chat Interface"]
        A2["Document Upload"]
        A3["Model Selection"]
        A4["Settings"]
    end

    subgraph "Gradio Runner"
        B1["go_gradio()"]
        B2["UI Element Creation"]
        B3["Event Handlers"]
    end

    subgraph "Backend Functions"
        C1["get_response()"]
        C2["evaluate()"]
        C3["Document Processing"]
    end

    A1 --> B3
    A2 --> B3
    A3 --> B3
    A4 --> B3
    
    B1 --> B2
    B2 --> B3
    
    B3 --> C1
    C1 --> C2
    C2 --> C3
    
    C1 --> D["Stream Response to UI"]
```

Sources: [src/gradio_runner.py:272-442](), [src/gradio_runner.py:443-500]()

### Web UI Flow

1. **UI Initialization**: `go_gradio()` sets up the Gradio interface
2. **Element Creation**: Creates chat interface, document upload, and other UI elements
3. **Event Handlers**: Connects UI actions to backend functions
4. **Response Generation**: Calls backend functions like `get_response()` and `evaluate()`
5. **Streaming**: Streams responses back to the UI

## API Architecture

h2oGPT provides an OpenAI-compatible API for integration with external systems.

```mermaid
flowchart TD
    subgraph "API Routes"
        A1["/v1/chat/completions"]
        A2["/v1/completions"]
        A3["/v1/models"]
    end

    subgraph "API Server"
        B1["FastAPI Server"]
        B2["Request Conversion"]
        B3["Authentication"]
    end

    subgraph "Backend Integration"
        C1["evaluate()"]
        C2["gradio_client"]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1
    
    B1 --> B2
    B2 --> B3
    B3 --> C1
    B3 --> C2
    
    C1 --> D["Response Generation"]
    C2 --> D
    
    D --> E["API Response"]
```

Sources: [files not directly provided in the code snippets]()

## Configuration System

The configuration system in h2oGPT is extensive, supporting various parameters through a centralized `main()` function.

```mermaid
graph TD
    subgraph "Configuration Methods"
        A1["Command Line Arguments"]
        A2["Environment Variables"]
        A3["Model Lock Configuration"]
    end

    subgraph "Main Configuration"
        B["main() in gen.py"]
    end

    subgraph "Configuration Categories"
        C1["Model Parameters"]
        C2["Interface Options"]
        C3["Document Processing"]
        C4["Generation Parameters"]
    end

    A1 --> B
    A2 --> B
    A3 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    
    C1 --> D["Configured System"]
    C2 --> D
    C3 --> D
    C4 --> D
```

Sources: [src/gen.py:113-272](), [src/utils.py:55-79]()

### Configuration Process

1. **Parameter Collection**: From command line, environment variables, or defaults
2. **Model Configuration**: Sets up model parameters, quantization, etc.
3. **Interface Configuration**: Configures UI elements, API settings
4. **Document Processing Configuration**: Sets up document handling parameters
5. **Generation Configuration**: Sets generation parameters like temperature, top_p, etc.

The `H2O_Fire` function in `utils.py` processes command line arguments and environment variables, making them available to the `main()` function.

Sources: [src/utils.py:55-79](), [src/gen.py:113-272]()

## Data Flow Architecture

The following diagram illustrates the data flow through the h2oGPT system for a typical document-based query.

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio UI
    participant Gen as gen.py
    participant Prompter
    participant LangChain as LangChain Integration
    participant VectorDB as Vector Database
    participant Model as Language Model

    User->>UI: Upload document
    UI->>LangChain: Process document
    LangChain->>VectorDB: Store embeddings
    
    User->>UI: Ask question
    UI->>Gen: evaluate()
    Gen->>LangChain: get_docs_with_score()
    LangChain->>VectorDB: Search for relevant docs
    VectorDB->>LangChain: Return relevant chunks
    LangChain->>Gen: Return document context
    
    Gen->>Prompter: generate_prompt()
    Prompter->>Gen: Return formatted prompt
    Gen->>Model: Generate response
    Model->>Gen: Return tokens (streaming)
    Gen->>UI: Stream tokens to UI
    UI->>User: Display response
```

Sources: [src/gen.py:231-272](), [src/gpt_langchain.py:312-419]()

## Integration Points

h2oGPT is designed to integrate with various external systems:

1. **Model Integration**:
   - HuggingFace models (local or via inference endpoints)
   - Llama.cpp for optimized CPU/GPU inference
   - External APIs (OpenAI, Azure, Anthropic, etc.)

2. **Document Processing Integration**:
   - Multiple vector databases (Chroma, FAISS, Weaviate, Qdrant)
   - Various document loaders for different file types
   - Embedding models for document vectorization

3. **External Tool Integration**:
   - LangChain agents for external tool access
   - Code execution environments for Python code
   - Search tools, calculators, and other external systems

Sources: [src/gen.py:594-664](), [src/gpt_langchain.py:132-258]()

## Summary

The h2oGPT architecture is designed to be flexible and modular, supporting various models, document processing capabilities, and interface options. The core components - generation system, prompter, and LangChain integration - work together to provide a comprehensive LLM application framework.

Key architectural patterns include:
- Separation of interface, core logic, and model access
- Modular document processing with pluggable vector databases
- Flexible model access with support for multiple backends
- Unified configuration system with multiple input methods

This architecture allows h2oGPT to be deployed in various scenarios, from local development to production deployments, with consistent behavior across different configuration options.

---


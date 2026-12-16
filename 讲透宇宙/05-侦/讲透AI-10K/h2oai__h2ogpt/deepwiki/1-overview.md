<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blog/README.md](blog/README.md)
- [docs/README_LangChain.md](docs/README_LangChain.md)
- [finetune.py](finetune.py)
- [generate.py](generate.py)

</details>



h2oGPT is an open-source, commercially viable large language model (LLM) system focused on providing private and secure document question-answering capabilities, along with general chatbot functionality. This document provides a technical overview of the h2oGPT system architecture, its core components, and how they interact with each other. For detailed installation instructions, refer to [Installation](#1.1), and for a quick start guide on running h2oGPT, see [Quick Start Guide](#1.2).

Sources: [README.md:5-6](), [README.md:22-77]()

## System Purpose and Key Features

h2oGPT enables users to:

1. Create a private and offline database of documents (PDFs, Excel, Word, Images, etc.) for question-answering
2. Use a variety of models, from local open-source LLMs to remote inference servers
3. Interact through multiple interfaces including a web UI, CLI, and API
4. Perform complex tasks using agent capabilities with code execution
5. Deploy in various environments from local machines to cloud infrastructure

The system maintains a focus on privacy, allowing users to run everything locally without sending data to external services, while still providing an interface similar to commercial closed-source LLM systems.

Sources: [README.md:22-77](), [blog/README.md:1-21]()

## High-Level Architecture

The h2oGPT system consists of several interconnected components that handle different aspects of LLM interaction, document processing, and user interface management.

```mermaid
flowchart TD
    subgraph "Entry Points"
        CLI["Command Line Interface
        generate.py"]
        WebUI["Gradio Web UI
        gradio_runner.py"]
        API["OpenAI-Compatible API
        openai_server.py"]
    end

    subgraph "Core Engine"
        GenModule["gen.py
        LLM interaction engine"]
        PromptSystem["Prompter System
        src/prompter.py"]
    end

    subgraph "Model Layer"
        ModelLoading["Model Loading
        src/models.py"]
        InferenceServers["Inference Servers
        src/inference_servers.py"]
        ExternalAPIs["External APIs
        OpenAI, Anthropic, etc."]
    end

    subgraph "Document Processing"
        LangChainInt["LangChain Integration
        src/gpt_langchain.py"]
        VectorDBs["Vector Databases
        Chroma, FAISS, Weaviate, Qdrant"]
        DocProcessors["Document Processors
        src/make_db.py"]
    end

    subgraph "Agent System"
        AutoGenInt["AutoGen Integration
        src/h2oai_pipeline.py"]
        CodeExecution["Secure Code Execution
        src/code_execution.py"]
        ToolIntegration["Tool Integration"]
    end

    CLI --> GenModule
    WebUI --> GenModule
    API --> GenModule
    
    GenModule --> PromptSystem
    GenModule --> ModelLoading
    GenModule --> InferenceServers
    GenModule --> ExternalAPIs
    GenModule --> LangChainInt
    GenModule --> AutoGenInt
    
    LangChainInt --> VectorDBs
    LangChainInt --> DocProcessors
    
    AutoGenInt --> CodeExecution
    AutoGenInt --> ToolIntegration
```

Sources: [README.md:22-76](), [generate.py:1-21](), [finetune.py:1-679]()

## Core Components

### Input Layer

The h2oGPT system provides three main methods of interaction:

1. **Command Line Interface (CLI)**: Direct interaction through Python scripts
2. **Gradio Web UI**: A browser-based interface with chat, document upload, and settings
3. **OpenAI-Compatible API**: API endpoints that mimic OpenAI's interface for easy integration

The entry point for the CLI and core system initialization is the `generate.py` script, which calls into the `src/gen.py` module to handle most of the functionality.

Sources: [generate.py:1-21](), [README.md:32-42]()

### LLM Integration

h2oGPT supports a wide variety of language models through multiple integration methods:

```mermaid
flowchart TD
    GenModule["gen.py
    LLM interaction engine"]
    
    subgraph "Local Models"
        HF["Hugging Face Models"]
        LlamaCpp["Llama.cpp Models"]
        GPT4All["GPT4All Models"]
    end
    
    subgraph "Inference Servers"
        vLLM["vLLM Server"]
        TGI["Text Generation Inference"]
        Gradio["Remote Gradio Instances"]
    end
    
    subgraph "External APIs"
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI API"]
        Anthropic["Anthropic API"]
        MistralAI["Mistral AI"]
        Google["Google API"]
        Groq["Groq API"]
    end
    
    subgraph "Optimization Options"
        Quantization["4-bit/8-bit Quantization"]
        GPTQ["GPTQ"]
        AWQ["AWQ"]
        Exllama["Exllama Kernel"]
    end
    
    GenModule --> HF
    GenModule --> LlamaCpp
    GenModule --> GPT4All
    GenModule --> vLLM
    GenModule --> TGI
    GenModule --> Gradio
    GenModule --> OpenAI
    GenModule --> Azure
    GenModule --> Anthropic
    GenModule --> MistralAI
    GenModule --> Google
    GenModule --> Groq
    
    HF --> Quantization
    HF --> GPTQ
    HF --> AWQ
    HF --> Exllama
    LlamaCpp --> Quantization
```

Sources: [README.md:29-32](), [README.md:55-64]()

### Document Processing System

h2oGPT uses LangChain to process and query documents, creating a document database that can be used for retrieval-augmented generation.

```mermaid
flowchart TD
    User["User"] --> |"Uploads documents"| WebUI["Web UI"]
    WebUI --> |"Document(s)"| MakeDB["make_db.py"]
    MakeDB --> |"Create/update"| VectorDB["Vector Database (Chroma/FAISS/etc.)"]
    
    User --> |"Asks question"| WebUI
    WebUI --> |"Query"| GenModule["gen.py"]
    GenModule --> |"evaluate function"| LangChain["LangChain (gpt_langchain.py)"]
    LangChain --> |"get_db function"| VectorDB
    LangChain --> |"Retrieval"| DocumentContext["Relevant Document Chunks"]
    DocumentContext --> GenModule
    GenModule --> |"Context + Query"| LLM["Language Model"]
    LLM --> |"Response"| GenModule
    GenModule --> |"Streaming"| WebUI
    WebUI --> |"Answer with sources"| User
    
    subgraph "Supported Document Types"
        PDFs["PDFs"]
        Text["Text Files"]
        Office["Office Documents"]
        Images["Images"]
        Audio["Audio"]
        HTML["HTML/Web"]
    end
    
    subgraph "Document Processing Steps"
        Loading["Document Loading"]
        Splitting["Text Chunking"]
        OCR["OCR (for images)"]
        Embedding["Text Embedding"]
        Indexing["Vector Indexing"]
    end
    
    MakeDB --> Loading
    Loading --> Splitting
    Loading --> OCR
    Splitting --> Embedding
    OCR --> Embedding
    Embedding --> Indexing
    Indexing --> VectorDB
```

The document processing system handles:
- Loading various document types using specialized loaders
- Extracting text content (including OCR for images)
- Chunking text into manageable pieces
- Creating vector embeddings of text chunks
- Storing these embeddings in a vector database for fast semantic search

Sources: [docs/README_LangChain.md:1-9](), [docs/README_LangChain.md:22-126](), [README.md:23-28]()

### Agent System

h2oGPT includes an agent framework based on AutoGen that enables more complex reasoning, tool use, and code execution:

```mermaid
flowchart TD
    GenModule["gen.py"] --> |"Agent Request"| H2OConversableAgent["H2O Conversable Agent"]
    H2OConversableAgent --> AutoGenInt["AutoGen Integration"]
    
    subgraph "Agent Types"
        ChatAgent["Chat Agent"]
        CodeWriterAgent["Code Writer Agent"]
        CodeExecutorAgent["Code Executor Agent"]
        HumanProxyAgent["Human Proxy Agent"]
    end
    
    subgraph "Security Features"
        CodeSanitization["Code Sanitization"]
        ResourceLimits["Resource Limits"]
        OutputGuardrails["Output Guardrails"]
    end
    
    AutoGenInt --> ChatAgent
    AutoGenInt --> CodeWriterAgent
    AutoGenInt --> CodeExecutorAgent
    AutoGenInt --> HumanProxyAgent
    
    CodeExecutorAgent --> H2OLocalExecutor["H2O Local Code Executor"]
    H2OLocalExecutor --> CodeSanitization
    H2OLocalExecutor --> ResourceLimits
    H2OLocalExecutor --> OutputGuardrails
```

Agents can:
- Generate and execute code
- Use tools like web search
- Process and analyze data
- Create visualizations
- Chain together multiple steps to solve complex tasks

Sources: [README.md:71-72]()

## Key Workflows

### Chat Interaction Flow

When a user interacts with h2oGPT in chat mode:

1. The user input is processed by the UI layer (`gradio_runner.py`)
2. The input is passed to `gen.py` which handles the core interaction logic
3. The prompt is formatted using the prompt system (`src/prompter.py`)
4. The formatted prompt is sent to the selected LLM through the appropriate interface
5. The response is streamed back through the system to the user interface

Sources: [generate.py:11-16]()

### Document Q&A Flow

The document Q&A process follows these steps:

1. Documents are uploaded through the UI or added to a specified directory
2. `make_db.py` processes the documents:
   - Loads documents using appropriate loaders
   - Splits text into chunks
   - Creates embeddings using a specified embedding model
   - Stores embeddings in a vector database
3. When a user asks a question:
   - The question is embedded using the same embedding model
   - Similar document chunks are retrieved from the vector database
   - These chunks are added to the prompt context
   - The enhanced prompt is sent to the LLM
   - The LLM generates a response based on the document context

Sources: [docs/README_LangChain.md:176-200]()

### OpenAI-Compatible API

h2oGPT provides an OpenAI-compatible API server that allows applications built for OpenAI's API to use h2oGPT as a drop-in replacement:

```mermaid
flowchart TD
    Client["External Client
    (OpenAI SDK)"] --> |"API Request"| FastAPI["FastAPI Server
    openai_server.py"]
    
    FastAPI --> |"Process Request"| BackendModule["Backend Module"]
    BackendModule --> |"Convert Messages"| MessageConversion["Message Conversion Utils"]
    BackendModule --> |"Forward Request"| GradioClient["Gradio Client"]
    
    GradioClient --> |"API Call"| h2oGPT["h2oGPT Instance"]
    h2oGPT --> |"Response"| GradioClient
    GradioClient --> BackendModule
    BackendModule --> FastAPI
    FastAPI --> |"API Response"| Client
```

The API supports:
- Chat and text completions
- Streaming responses
- Function/tool calling
- Embedding generation
- Audio transcription and generation
- Image generation

Sources: [README.md:56-70]()

## Deployment Options

h2oGPT supports multiple deployment options:

1. **Local Installation**: Direct installation on Linux, Windows, or macOS
2. **Docker Containers**: Pre-configured Docker images for easy deployment
3. **Kubernetes**: Helm charts for scalable deployment on Kubernetes clusters

```mermaid
flowchart LR
    subgraph "Deployment Methods"
        LocalDeploy["Local Deployment"]
        DockerDeploy["Docker Deployment"]
        KubernetesDeploy["Kubernetes Deployment"]
    end
    
    subgraph "Hardware Options"
        CPU["CPU Only"]
        NVIDIA["NVIDIA GPU"]
        AppleSilicon["Apple Silicon"]
    end
    
    subgraph "Scaling Options"
        SingleServer["Single Server"]
        vLLMScaling["vLLM Inference Scaling"]
        MultiNode["Multi-Node Deployment"]
    end
    
    LocalDeploy --> CPU
    LocalDeploy --> NVIDIA
    LocalDeploy --> AppleSilicon
    
    DockerDeploy --> CPU
    DockerDeploy --> NVIDIA
    DockerDeploy --> AppleSilicon
    
    KubernetesDeploy --> vLLMScaling
    KubernetesDeploy --> MultiNode
    
    DockerDeploy --> |"Helm Chart"| KubernetesDeploy
```

The system can be configured to:
- Run on CPU-only hardware for accessibility
- Utilize GPU acceleration for improved performance
- Scale across multiple nodes for high-throughput applications

Sources: [README.md:86-94](), [blog/README.md:31-42]()

## Integration with Other Systems

h2oGPT can be integrated with other systems through:

1. The OpenAI-compatible API for direct programmatic access
2. LangChain for building applications that use h2oGPT as an LLM provider
3. Gradio client API for remote control of a running instance
4. Custom Python scripts using the underlying modules directly

Sources: [README.md:121-122]()

## Conclusion

h2oGPT provides a comprehensive, open-source alternative to commercial LLM systems with a focus on privacy, document processing capabilities, and flexible deployment options. Its modular architecture allows for easy customization and integration with existing systems, making it suitable for a wide range of applications from personal use to enterprise deployments.

Sources: [README.md:175-197](), [blog/README.md:11-19]()

---


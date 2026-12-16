# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_LINUX.md](docs/README_LINUX.md)
- [docs/README_MACOS.md](docs/README_MACOS.md)
- [docs/README_WINDOWS.md](docs/README_WINDOWS.md)
- [docs/README_quickstart.md](docs/README_quickstart.md)
- [docs/build_windows_gpu.sh](docs/build_windows_gpu.sh)
- [docs/linux_install.sh](docs/linux_install.sh)
- [docs/linux_install_full.sh](docs/linux_install_full.sh)
- [docs/windows_freezelist.txt](docs/windows_freezelist.txt)
- [docs/windows_install.bat](docs/windows_install.bat)
- [openai_server/agent_tools/mermaid_renderer.py](openai_server/agent_tools/mermaid_renderer.py)
- [reqs_optional/reqs_constraints.txt](reqs_optional/reqs_constraints.txt)
- [reqs_optional/requirements_optional_langchain.txt](reqs_optional/requirements_optional_langchain.txt)
- [reqs_optional/requirements_optional_llamacpp_gpt4all.txt](reqs_optional/requirements_optional_llamacpp_gpt4all.txt)
- [requirements.txt](requirements.txt)
- [win_run_app.py](win_run_app.py)
- [windows_installer.cfg](windows_installer.cfg)

</details>



This page provides comprehensive instructions for installing h2oGPT on various operating systems. h2oGPT is a framework for using large language models (LLMs) with document question-answering capabilities, chatbot interface, and various inference options. For information about running h2oGPT after installation, see the [Quick Start Guide](#1.2).

## Installation Overview

h2oGPT can be installed on Linux, Windows, and macOS platforms, with support for both CPU and GPU hardware. The installation process involves setting up a Python environment, cloning the repository, and installing the required dependencies.

```mermaid
flowchart TD
    Start["h2oGPT Installation Process"] --> PreReq["Setup Prerequisites"]
    PreReq --> PythonEnv["Create Python 3.10 Environment"]
    PythonEnv --> Repo["Clone h2oGPT Repository"]
    Repo --> EnvVars["Configure Environment Variables"]
    EnvVars --> CoreDeps["Install Core Dependencies"]
    CoreDeps --> OptDeps["Install Optional Dependencies"]
    OptDeps --> Verify["Verify Installation"]
```

Sources: [docs/README_LINUX.md:41-67](). [docs/README_WINDOWS.md:31-44](). [docs/README_MACOS.md:9-35]().

## Hardware Requirements

Your hardware configuration will determine which models you can run and the performance you can expect.

### CPU-only Configuration

CPU-only configuration is suitable for:
- Testing h2oGPT with smaller models
- Using API-based models (e.g., OpenAI, Azure)
- Running smaller LLaMa.cpp quantized models

### GPU Configuration

GPU configuration is recommended for:
- Running larger models efficiently
- Local inference with models of 7B parameters and above
- Document processing at scale

### Memory Requirements

Memory requirements depend on the model size:

| Model Size | Quantization | Minimum RAM/VRAM | Recommended RAM/VRAM |
|------------|--------------|------------------|----------------------|
| 7B         | 4-bit        | 8 GB             | 16 GB                |
| 7B         | 8-bit        | 16 GB            | 24 GB                |
| 13B        | 4-bit        | 16 GB            | 24 GB                |
| 13B        | 8-bit        | 24 GB            | 32 GB                |
| 70B        | 4-bit        | 48 GB            | 80 GB                |

Sources: [docs/README_LINUX.md:141-156](). [docs/README_CPU.md](). [docs/README_GPU.md]().

## Common Prerequisites

Regardless of operating system, you'll need:

1. **Python 3.10**: All platforms require Python 3.10
2. **Git**: For cloning the repository 
3. **Conda** (recommended): For environment management

For GPU support:
1. **CUDA Toolkit**: Version 11.8 or 12.1 for NVIDIA GPUs
2. **Compatible GPU Driver**: Must support your CUDA version

Sources: [docs/README_LINUX.md:41-67](). [docs/README_WINDOWS.md:8-27](). [docs/README_MACOS.md:9-16]().

## Dependency Management

h2oGPT uses a structured approach to dependency management, with separate requirements files for core and optional features.

```mermaid
flowchart TD
    CoreReqs["requirements.txt"] --> Base["Core Dependencies"]
    OptLangchain["requirements_optional_langchain.txt"] --> DocQA["Document Q&A"]
    OptLlamaCpp["requirements_optional_llamacpp_gpt4all.txt"] --> LLMBackends["LLM CPU Backends"]
    OptLangchainGPL["requirements_optional_langchain.gpllike.txt"] --> GPL["GPL Licensed Tools"]
    OptionalGPU["requirements_optional_gpu_only.txt"] --> GPUTools["GPU Acceleration"]
    Constraints["reqs_constraints.txt"] --> VersionPins["Version Constraints"]
    
    Base --> |"Required"| Torch["PyTorch"]
    Base --> |"Required"| Transformers["Transformers"]
    Base --> |"Required"| Gradio["Gradio UI"]
    Base --> |"Required"| HFHub["Hugging Face Hub"]
    
    DocQA --> |"Optional"| LangChain["LangChain"]
    DocQA --> |"Optional"| ChromaDB["ChromaDB"]
    DocQA --> |"Optional"| Unstructured["Unstructured"]
    
    LLMBackends --> |"Optional"| LlamaCPP["llama-cpp-python"]
    LLMBackends --> |"Optional"| GPT4All["GPT4All"]
    
    GPL --> |"Optional"| PyMuPDF["PyMuPDF"]
    GPL --> |"Optional"| ArXiv["ArXiv"]
    
    GPUTools --> |"Optional"| FAISS["FAISS"]
    GPUTools --> |"Optional"| FlashAttn["Flash Attention"]
```

Sources: [requirements.txt:1-110](). [reqs_optional/requirements_optional_langchain.txt:1-107](). [reqs_optional/reqs_constraints.txt:1-13]().

## Linux Installation

### Quick Installation (Ubuntu)

For a quick full installation on Ubuntu:

```bash
curl -fsSL https://h2o-release.s3.amazonaws.com/h2ogpt/linux_install_full.sh | bash
```

This script will:
1. Clone the h2oGPT repository
2. Set up a Miniconda environment
3. Install all dependencies
4. Configure CUDA for GPU support

Sources: [docs/README_LINUX.md:10-42](). [docs/linux_install_full.sh:1-77]().

### Manual Installation

1. **Set up Python environment**:
   ```bash
   wget https://repo.anaconda.com/miniconda/Miniconda3-py310_23.1.0-1-Linux-x86_64.sh
   bash ./Miniconda3-py310_23.1.0-1-Linux-x86_64.sh -b -p $HOME/miniconda3
   echo 'source $HOME/miniconda3/etc/profile.d/conda.sh' >> $HOME/.bashrc
   source $HOME/.bashrc
   conda create -n h2ogpt -y
   conda activate h2ogpt
   conda install python=3.10 -c conda-forge -y
   ```

2. **Install CUDA Toolkit** (for GPU):
   ```bash
   wget https://developer.download.nvidia.com/compute/cuda/12.1.1/local_installers/cuda_12.1.1_530.30.02_linux.run
   sudo sh cuda_12.1.1_530.30.02_linux.run
   ```

3. **Clone repository**:
   ```bash
   git clone https://github.com/h2oai/h2ogpt.git
   cd h2ogpt
   ```

4. **Configure environment variables**:
   ```bash
   # For CUDA 12.1
   export CUDA_HOME=/usr/local/cuda-12.1
   export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$CUDA_HOME/lib64:$CUDA_HOME/extras/CUPTI/lib64
   export PATH=$PATH:$CUDA_HOME/bin
   export PIP_EXTRA_INDEX_URL="https://download.pytorch.org/whl/cu121 https://huggingface.github.io/autogptq-index/whl/cu121"
   
   # For llama-cpp-python with CUDA
   export GGML_CUDA=1
   export CMAKE_ARGS="-DGGML_CUDA=on -DCMAKE_CUDA_ARCHITECTURES=all"
   export FORCE_CMAKE=1
   ```

5. **Install dependencies**:
   ```bash
   # Core dependencies
   pip install -r requirements.txt -c reqs_optional/reqs_constraints.txt
   
   # Document Q&A dependencies
   pip install -r reqs_optional/requirements_optional_langchain.txt -c reqs_optional/reqs_constraints.txt
   
   # LLM CPU dependencies
   pip install -r reqs_optional/requirements_optional_llamacpp_gpt4all.txt -c reqs_optional/reqs_constraints.txt
   
   # Optional: GPL licensed packages
   GPLOK=1 pip install -r reqs_optional/requirements_optional_langchain.gpllike.txt -c reqs_optional/reqs_constraints.txt
   ```

Sources: [docs/README_LINUX.md:43-122](). [docs/linux_install.sh:1-281]().

## Windows Installation

### Prerequisites

1. **Visual Studio 2022** with:
   - Windows 11 SDK
   - C++ Universal Windows Platform support
   - MSVC VS 2022 C++ x64/x86 build tools
   - C++ CMake tools for Windows

2. **MinGW** with:
   - minigw32-base
   - mingw32-gcc-g++

3. **Miniconda** for Python 3.10

Sources: [docs/README_WINDOWS.md:8-27]().

### Installation Steps

1. **Setup environment**:
   ```cmd
   conda create -n h2ogpt -y
   conda activate h2ogpt
   conda install python=3.10 -c conda-forge -y
   
   :: Add MinGW to path
   set path=%path%;c:\MinGW\msys\1.0\bin\
   ```

2. **GPU support** (if applicable):
   ```cmd
   conda install cudatoolkit=11.8 -c conda-forge -y
   set CUDA_HOME=%CONDA_PREFIX%
   ```

3. **Clone repository**:
   ```cmd
   conda install -c conda-forge git
   git clone https://github.com/h2oai/h2ogpt.git
   cd h2ogpt
   ```

4. **Set environment variables**:
   ```cmd
   set PIP_EXTRA_INDEX_URL=https://download.pytorch.org/whl/cu118 https://huggingface.github.io/autogptq-index/whl/cu118/
   
   :: For llama-cpp-python with CUDA
   set CMAKE_ARGS=-DGGML_CUDA=on -DCMAKE_CUDA_ARCHITECTURES=all
   set GGML_CUDA=1
   set FORCE_CMAKE=1
   ```

5. **Run installation script**:
   ```cmd
   docs\windows_install.bat
   ```

6. **Additional packages** (optional):
   - For Microsoft Word/Excel: Install LibreOffice
   - For OCR: Install Tesseract

Sources: [docs/README_WINDOWS.md:31-72](). [docs/windows_install.bat:1-110]().

## macOS Installation

### Prerequisites

- Miniconda for Python 3.10
- Rust (included in conda environment)

### Installation Steps

1. **Create conda environment**:
   ```bash
   conda create -n h2ogpt python=3.10 rust
   conda activate h2ogpt
   ```

2. **Clone repository**:
   ```bash
   git clone https://github.com/h2oai/h2ogpt.git
   cd h2ogpt
   ```

3. **Install dependencies**:
   ```bash
   # Fix any bad env
   pip uninstall -y pandoc pypandoc pypandoc-binary
   pip install --upgrade pip
   
   # Install torch
   pip install -r requirements.txt --extra-index https://download.pytorch.org/whl/cpu -c reqs_optional/reqs_constraints.txt
   
   # Install document Q&A dependencies
   pip install -r reqs_optional/requirements_optional_langchain.txt -c reqs_optional/reqs_constraints.txt
   
   # Install LLM CPU dependencies with Metal support for M1/M2
   pip uninstall -y llama-cpp-python llama-cpp-python-cuda
   export CMAKE_ARGS=-DLLAMA_METAL=on
   export FORCE_CMAKE=1
   pip install -r reqs_optional/requirements_optional_llamacpp_gpt4all.txt -c reqs_optional/reqs_constraints.txt --no-cache-dir
   ```

4. **Additional dependencies** (optional):
   ```bash
   # For document support
   brew install libmagic
   brew link libmagic
   brew install poppler
   brew install tesseract
   brew install tesseract-lang
   brew install rubberband
   brew install pygobject3 gtk4
   brew install libjpeg
   brew install libpng
   brew install wget
   ```

Sources: [docs/README_MACOS.md:8-65]().

## Installation Methods Comparison

```mermaid
graph TD
    subgraph "Installation Methods"
        Quick["Quick Installation<br>Single Script"]
        Manual["Manual Installation<br>Step by Step"]
        DockerEnv["Docker Container<br>Deployment"]
    end
    
    subgraph "Installation Types"
        CPU["CPU Only<br>Installation"]
        NVIDIAGPU["NVIDIA GPU<br>Installation"]
        AMDRocm["AMD GPU / ROCm<br>Installation"]
        AppleSilicon["Apple Silicon<br>M1/M2 Installation"]
    end
    
    Quick -->|"Linux"| quick_script["linux_install_full.sh"]
    Manual -->|"Linux"| linux_steps["Setup Miniconda + Dependencies"]
    Manual -->|"Windows"| windows_steps["VS 2022 + MinGW + Dependencies"]
    Manual -->|"macOS"| macos_steps["Miniconda + Brew + Dependencies"]
    
    DockerEnv -->|"Any OS with Docker"| docker_cmd["Docker Pull + Run"]
    
    CPU -->|"Minimal GPU requirements"| cpu_env["Set PIP_EXTRA_INDEX_URL=cpu"]
    NVIDIAGPU -->|"CUDA toolkit required"| cuda_env["Set PIP_EXTRA_INDEX_URL=cu121"]
    AMDRocm -->|"ROCm support"| rocm_env["Install ROCm + PyTorch ROCm"]
    AppleSilicon -->|"Metal acceleration"| metal_env["Set CMAKE_ARGS=-DLLAMA_METAL=on"]
```

Sources: [docs/README_LINUX.md:10-42](). [docs/README_WINDOWS.md:68-72](). [docs/README_MACOS.md:13-50]().

## Installation Components and Code Structure

The following diagram shows how the installation components map to code modules in h2oGPT:

```mermaid
graph TD
    subgraph "Installation Components"
        CoreInstall["Core Installation<br>requirements.txt"]
        DocQAInstall["Document Q&A Installation<br>langchain requirements"]
        LLMInstall["LLM Backend Installation<br>llama-cpp, gpt4all"]
        GPUInstall["GPU Optimization<br>bitsandbytes, AutoGPTQ"]
    end
    
    subgraph "Runtime Components"
        GradioRunner["gradio_runner.py<br>Web UI & API Server"]
        GenModule["gen.py<br>Model Generation"]
        LangchainUtil["langchain_util.py<br>Document Processing"]
        ModelLoading["model_loader.py<br>Model Loading"]
    end
    
    CoreInstall --> GradioRunner
    CoreInstall --> GenModule
    DocQAInstall --> LangchainUtil
    LLMInstall --> ModelLoading
    GPUInstall --> ModelLoading
```

Sources: [requirements.txt:11-45](). [reqs_optional/requirements_optional_langchain.txt:6-10]().

## Common Installation Issues and Solutions

### CUDA Setup Issues

If you encounter issues with CUDA:

1. Ensure CUDA Toolkit is properly installed
2. Verify that `CUDA_HOME` is set correctly:
   ```bash
   # Linux/macOS
   export CUDA_HOME=/usr/local/cuda-12.1
   # Windows
   set CUDA_HOME=C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1
   ```
3. Check NVIDIA driver compatibility with your CUDA version

### Dependency Conflicts

For dependency conflicts:

1. Use the constraints file to maintain version compatibility:
   ```bash
   pip install -r requirements.txt -c reqs_optional/reqs_constraints.txt
   ```

2. For specific package conflicts:
   ```bash
   # Example for flash-attention conflicts
   pip uninstall flash_attn autoawq autoawq-kernels -y
   pip install flash_attn autoawq autoawq-kernels --no-cache-dir
   ```

### SSL Certificate Issues

When connecting to Hugging Face:

1. Your organization may be blocking HF
2. Try setting environment variables:
   ```bash
   export PYTHONHTTPSVERIFY=0
   # Or use a proxy if available
   ```

Sources: [docs/README_LINUX.md:197-241](). [docs/README_WINDOWS.md:83-95]().

## Post-Installation Verification

After installation, verify your setup:

1. **Check CUDA detection** (if applicable):
   ```python
   import torch
   print(torch.cuda.is_available())  # Should print True if CUDA is available
   ```

2. **Run a simple test**:
   ```bash
   python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --score_model=None
   ```

3. Navigate to the UI in your browser:
   - http://localhost:7860 or http://127.0.0.1:7860

Sources: [docs/README_LINUX.md:134-140]().

## Custom Model Location

By default, models are stored in:
- Linux/macOS: `/home/$USER/.cache/` 
- Windows: `C:\Users\<user>\.cache\`

You can specify a custom user path for documents:
```bash
python generate.py --user_path=/path/to/documents
```

Sources: [docs/README_LINUX.md:132-133](). [docs/README_WINDOWS.md:79]().

## Next Steps

After completing the installation, you can:

1. Run the UI with a basic model to test your setup
2. Configure document storage for Q&A capabilities
3. Explore model options based on your hardware capabilities

For detailed usage instructions, see the [Quick Start Guide](#1.2) and [LLM Integration](#3).

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/README_LangChain.md](docs/README_LangChain.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [finetune.py](finetune.py)
- [generate.py](generate.py)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)

</details>



This guide provides a rapid introduction to getting started with h2oGPT, an open-source framework for working with Large Language Models (LLMs). It covers basic installation, running the system with different models, and common usage patterns. For detailed installation instructions, see [Installation](#1.1).

## Overview of h2oGPT

h2oGPT is an Apache V2 open-source project that enables you to query and summarize your documents or chat with local private LLMs. It supports various model types, interfaces, and deployment options.

```mermaid
flowchart TD
    subgraph "Quick Start Workflow"
        Install["1. Install h2oGPT"]
        Run["2. Run with your chosen model"]
        Interface["3. Access the interface"]
        Chat["4. Chat or query documents"]
    end

    Install --> Run
    Run --> Interface
    Interface --> Chat
```

Sources: [README.md:5-76](README.md:5-76)

## Installation Overview

h2oGPT can be installed on Linux, macOS, and Windows. Docker is recommended for full capabilities across all platforms.

- **Linux**: Follow the Linux install and run docs
- **macOS**: Follow the macOS install and run docs
- **Windows**: Use the Windows 10/11 installation script
- **Docker**: Recommended for cross-platform usage

Choose your installation method and follow the detailed instructions in the [Installation](#1.1) guide.

Sources: [README.md:78-93](README.md:78-93)

## Running h2oGPT

The main entry point for h2oGPT is the `generate.py` script. The basic command structure is:

```bash
python generate.py --base_model=MODEL_NAME [OPTIONS]
```

### Basic Example

To run h2oGPT with a default model in chat mode:

```bash
python generate.py --base_model=HuggingFaceH4/zephyr-7b-beta
```

This will start the Gradio web interface. Once running, access the interface at http://localhost:7860 or the public URL printed by the server.

```mermaid
flowchart TD
    User([User]) --> |"python generate.py"| GeneratePy["generate.py"]
    GeneratePy --> |"Imports"| Main["src.gen.main()"]
    Main --> |"Creates"| UI["Gradio Web UI"]
    UI --> |"Loads"| Model["Language Model"]
    Model --> |"Generates"| Response["Responses"]
    UI <--> |"Interaction"| User
```

Sources: [generate.py:1-21](generate.py:1-21), [README.md:12-19](README.md:12-19)

### Running with Different Model Types

h2oGPT supports multiple types of models:

#### Hugging Face Models

For 8-bit quantized models (saves memory):

```bash
python generate.py --base_model=HuggingFaceH4/zephyr-7b-beta --load_8bit=True
```

#### LLaMa.cpp Models

For GGUF format models:

```bash
python generate.py --base_model=llama --model_path_llama=https://huggingface.co/TheBloke/Llama-2-7b-Chat-GGUF/resolve/main/llama-2-7b-chat.Q6_K.gguf --prompt_type=llama2
```

#### GPT4All Models

```bash
python generate.py --base_model=gptj --model_path_gptj=ggml-gpt4all-j-v1.3-groovy.bin
```

Sources: [README_GPU.md:5-20](README_GPU.md:5-20), [README_CPU.md:8-24](README_CPU.md:8-24)

### Common Command-Line Options

Here are some frequently used options:

| Option | Description |
|--------|-------------|
| `--base_model` | Model to use (HF model name or "llama" for LLaMa.cpp) |
| `--load_8bit` | Load model in 8-bit mode to reduce memory usage |
| `--load_4bit` | Load model in 4-bit mode to further reduce memory usage |
| `--prompt_type` | Type of prompt for the model (e.g., "human_bot", "llama2") |
| `--max_new_tokens` | Maximum new tokens to generate in response |
| `--langchain_mode` | Mode for document handling (e.g., "UserData", "LLM") |
| `--user_path` | Path to user documents for Q&A |
| `--share` | Create a shareable link (set to False to disable) |
| `--score_model` | Which model to use for scoring responses (or None) |

Sources: [README.md:12-19](README.md:12-19), [README_GPU.md:5-20](README_GPU.md:5-20)

## Using Docker

Docker provides a controlled environment with all dependencies pre-installed. This is especially useful for GPU support.

### CPU Example

```bash
docker run -p 7860:7860 --rm --init \
  gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 \
  /workspace/generate.py --base_model=HuggingFaceH4/zephyr-7b-beta
```

### GPU Example

```bash
docker run --gpus all --runtime=nvidia --shm-size=2g \
  -p 7860:7860 --rm --init \
  gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 \
  /workspace/generate.py --base_model=HuggingFaceH4/zephyr-7b-beta
```

For more docker options, including mounting volumes for persistent storage and document access, see the [Docker Deployment](#6.1) guide.

Sources: [README_DOCKER.md:107-146](README_DOCKER.md:107-146)

## Using Inference Servers

h2oGPT can connect to external inference servers, which is useful for offloading model computation or using models you can't run locally.

### vLLM Example

First, run the vLLM server:

```bash
python -m vllm.entrypoints.openai.api_server --port=5000 --host=0.0.0.0 --model=h2oai/h2ogpt-4096-llama2-7b-chat
```

Then connect h2oGPT to it:

```bash
python generate.py --inference_server="vllm:localhost:5000" --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

### OpenAI API Example

```bash
OPENAI_API_KEY=<your-key> python generate.py --inference_server="openai_chat" --base_model=gpt-3.5-turbo
```

See [Inference Servers](#3.2) for more options and configuration details.

Sources: [README_InferenceServers.md:29-188](README_InferenceServers.md:29-188)

## Document Question-Answering

One of h2oGPT's key features is the ability to chat with your documents.

To use this feature:

1. Create a folder (e.g., `user_path`) and place your documents in it
2. Run h2oGPT with document support enabled:

```bash
python generate.py --base_model=HuggingFaceH4/zephyr-7b-beta --langchain_mode=UserData --user_path=user_path
```

3. In the web UI, you can:
   - Upload additional documents
   - Ask questions about your documents
   - Generate summaries

```mermaid
flowchart TD
    User([User]) --> |"Uploads documents"| Web["Gradio Web UI"]
    User --> |"Asks question"| Web
    Web --> |"Document"| MakeDB["make_db.py"]
    MakeDB --> |"Create/update"| VectorDB[("Vector Database")]
    Web --> |"Query"| GenModule["gen.py"]
    GenModule --> |"evaluate function"| LangChain["LangChain"]
    LangChain --> |"get_db function"| VectorDB
    LangChain --> |"Retrieval"| Context["Document Context"]
    Context --> GenModule
    GenModule --> |"With context"| LLM["Language Model"]
    LLM --> |"Response"| GenModule
    GenModule --> |"Streaming"| Web
    Web --> |"Answer with sources"| User
```

h2oGPT supports numerous document types including PDF, TXT, CSV, HTML, DOCX, PPTX, and many more.

Sources: [README.md:22-29](README.md:22-29), [README_LangChain.md:5-45](README_LangChain.md:5-45)

## OpenAI-Compatible API Server

h2oGPT can function as a drop-in replacement for OpenAI's API:

1. Run h2oGPT with the OpenAI server enabled (default):
```bash
python generate.py --base_model=HuggingFaceH4/zephyr-7b-beta --openai_server=True
```

2. Connect using the OpenAI Python client:
```python
from openai import OpenAI
client = OpenAI(base_url="http://localhost:5000/v1", api_key="EMPTY")
response = client.chat.completions.create(
    model="HuggingFaceH4/zephyr-7b-beta",
    messages=[{"role": "user", "content": "Hello, how are you?"}]
)
```

This allows you to use h2oGPT with any tool that supports the OpenAI API format.

Sources: [README.md:55-67](README.md:55-67), [README_InferenceServers.md:219-260](README_InferenceServers.md:219-260)

## Common Workflows

### Basic Chat

1. Run h2oGPT with your preferred model
2. Access the web UI
3. Type your questions in the chat box
4. Get responses from the model

### Document Analysis

1. Run h2oGPT with document support (`--langchain_mode=UserData --user_path=user_path`)
2. Upload documents via the web UI or place them in your specified user_path
3. Ask questions about your documents
4. Get responses with citations from your documents

### Running on Low-Resource Systems

For systems with limited RAM or compute power:

1. Use quantized models (4-bit or 8-bit) to reduce memory usage
2. Use smaller models (7B parameter models instead of larger ones)
3. Reduce context length with `--max_seq_len=2048` or lower
4. For CPU-only systems, use LLaMa.cpp or GPT4All models

Sources: [README.md:76-112](README.md:76-112), [README_CPU.md:41-45](README_CPU.md:41-45)

## Next Steps

- Explore [LangChain Integration](#4.1) for advanced document processing
- Try different [Local Models](#3.1) to find the best balance of performance and quality
- Set up [Inference Servers](#3.2) for more powerful models
- Experiment with [Agent System](#5) for complex reasoning tasks

Sources: [README.md:112-151](README.md:112-151)

---

# Page: Core Architecture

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

# Page: Gradio Interface

# Gradio Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_utils/css.py](gradio_utils/css.py)
- [gradio_utils/prompt_form.py](gradio_utils/prompt_form.py)
- [src/gen.py](src/gen.py)
- [src/gpt_langchain.py](src/gpt_langchain.py)
- [src/gradio_funcs.py](src/gradio_funcs.py)
- [src/gradio_runner.py](src/gradio_runner.py)
- [src/gradio_themes.py](src/gradio_themes.py)
- [src/image_utils.py](src/image_utils.py)
- [src/utils.py](src/utils.py)
- [src/version.py](src/version.py)
- [src/vision/utils_vision.py](src/vision/utils_vision.py)
- [tests/test_client_calls.py](tests/test_client_calls.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the Gradio-based web interface of h2oGPT. Gradio serves as the primary user-facing component, providing an interactive web UI for engaging with the language models and various features of h2oGPT. For information about using h2oGPT as an API or through a CLI, see [Client Interface](#2.3).

## Architecture Overview

The Gradio interface is designed as a flexible web UI that connects to h2oGPT's core language generation and document processing capabilities, while providing intuitive controls for configuration and interaction.

```mermaid
graph TD
    User(["User"]) --> |"interacts with"| GradioUI["Gradio Web UI"]
    GradioUI --> |"creates prompt via"| PromptForm["Prompt Form"]
    GradioUI --> |"displays results in"| Chatbot["Chatbot Component"]
    GradioUI --> |"uploads to"| DocUpload["Document Upload"]
    GradioUI --> |"configures via"| ModelSettings["Model Settings"]
    
    PromptForm --> |"sends to"| GradioFuncs["gradio_funcs.py"]
    DocUpload --> |"processes with"| DocProcessing["Document Processing"]
    ModelSettings --> |"updates"| ModelState["Model State"]
    
    GradioFuncs --> |"calls"| GenModule["gen.py (Generation)"]
    DocProcessing --> |"uses"| LangChain["LangChain Integration"]
    ModelState --> |"affects"| GenModule
    
    GenModule --> |"generates"| Response["Response"]
    LangChain --> |"retrieves context for"| GenModule
    Response --> |"displayed in"| Chatbot
```

Sources: [src/gradio_runner.py:260-275](), [src/gradio_funcs.py:24-60]()

## Key Components

### Chat Interface

The chat interface is the primary way users interact with h2oGPT. It consists of several key elements:

1. **Prompt Form**: A text input area for entering questions or instructions
2. **Chatbot Display**: Shows the conversation history with messages from the user and AI model
3. **Control Buttons**: Buttons for submitting prompts, clearing chat, regenerating responses, etc.

The `ask_block` function creates the input area with support for both text entry and file upload:

```mermaid
graph TD
    subgraph "ask_block Function"
        InputArea["Text Input Area"] --> |"on submit"| SubmitButton["Submit Button"]
        MicButton["Microphone Button"] --> |"for speech input"| InputArea
        AttachButton["Attachment Button"] --> |"uploads files"| FileUpload["File Processing"]
        AddButton["Ingest Button"] --> |"adds documents"| DocumentDB["Document Storage"]
        
        SubmitButton --> |"triggers"| ResponseGeneration["Response Generation"]
        ResponseGeneration --> |"updates"| ChatHistory["Chat History"]
    end
```

Sources: [src/gradio_runner.py:126-270](), [gradio_utils/prompt_form.py:136-173]()

### Multiple Model Support

The interface can display multiple chatbots simultaneously when using model_lock mode, allowing comparison of different models:

```mermaid
graph TD
    subgraph "make_chatbots Function"
        ModelLock["Model Lock"] --> |"creates multiple"| ChatbotObjects["Chatbot Objects"]
        ChatbotObjects --> |"laid out in"| GridLayout["Grid Layout"]
        GridLayout --> |"configured by"| ColumnSetting["Column Setting"]
        
        ChatbotOptions["Chatbot Options"] --> |"includes"| Markdown["Markdown Rendering"]
        ChatbotOptions --> |"includes"| Avatars["User/AI Avatars"]
        ChatbotOptions --> |"includes"| CopyButton["Copy Button"]
        
        ChatbotOptions --> ChatbotObjects
    end
```

Sources: [gradio_utils/prompt_form.py:137-212]()

### Document Processing Interface

The interface includes components for uploading and processing documents, which can be used for question answering:

```mermaid
graph TD
    subgraph "Document Processing"
        FileUpload["File Upload"] --> |"processes"| FileTypes["Multiple File Types"]
        FileUpload --> |"uses"| ProcessFiles["process_file_list"]
        
        FileTypes --> PDF["PDF"]
        FileTypes --> Text["Text"]
        FileTypes --> CSV["CSV"]
        FileTypes --> HTML["HTML"]
        FileTypes --> Images["Images"]
        FileTypes --> Videos["Videos"]
        
        ProcessFiles --> |"for videos/images"| FrameExtraction["Frame Extraction"]
        ProcessFiles --> |"creates"| VectorDB["Vector Database"]
        VectorDB --> |"used for"| RAG["Retrieval Augmented Generation"]
    end
```

Sources: [src/vision/utils_vision.py:250-306](), [src/gradio_funcs.py:86-112]()

## Implementation Details

### Interface Initialization

The `go_gradio` function in `gradio_runner.py` is the main entry point for creating and launching the Gradio interface. It handles:

1. Setting up the theme and styling
2. Creating all UI components
3. Establishing callbacks between components
4. Launching the web server

```mermaid
graph TD
    subgraph "go_gradio Function"
        Init["Initialize parameters"] --> |"sets up"| Theme["Interface theme"]
        Init --> |"loads"| ModelOptions["Model options"]
        Init --> |"loads"| LoraOptions["LORA options"]
        Init --> |"loads"| ServerOptions["Server options"]
        
        Theme --> |"creates"| Demo["Gradio Demo Block"]
        ModelOptions --> |"populates"| ModelDropdowns["Model selection dropdowns"]
        LoraOptions --> |"populates"| LoraDropdowns["LORA selection dropdowns"]
        ServerOptions --> |"populates"| ServerDropdowns["Server selection dropdowns"]
        
        Demo --> |"launches with"| WebServer["Web Server"]
    end
```

Sources: [src/gradio_runner.py:273-547]()

### Handling User Input

When a user submits input, the system processes it through several steps:

1. The input text and any uploaded files are captured
2. The prompt is processed based on the selected model and parameters
3. The input is sent to the language model for generation
4. The response is streamed back to the UI

```mermaid
flowchart TD
    subgraph "User Input Processing"
        UserInput["User submits input"] --> |"calls"| EvaluateFunc["evaluate_nochat function"]
        EvaluateFunc --> |"prepares"| InputArgs["Input arguments"]
        InputArgs --> |"passes to"| PrepBot["prep_bot function"]
        PrepBot --> |"calls"| GetResponse["get_response function"]
        GetResponse --> |"processes with"| LLM["Language Model"]
        LLM --> |"generates"| Response["Response"]
        Response --> |"updates"| ChatbotUI["Chatbot UI"]
    end
```

Sources: [src/gradio_funcs.py:24-210]()

### Styling and Customization

The interface styling is controlled through CSS defined in `gradio_utils/css.py` and theme settings:

```mermaid
graph TD
    subgraph "Interface Styling"
        CSS["CSS Definitions"] --> |"includes"| ChatStyles["Chat styles"]
        CSS --> |"includes"| ButtonStyles["Button styles"]
        CSS --> |"includes"| LayoutStyles["Layout styles"]
        
        Theme["Theme Settings"] --> |"can be"| H2OTheme["H2O Theme"]
        Theme --> |"can be"| SoftTheme["Soft Theme"]
        
        H2OTheme --> |"applies"| Colors["Custom colors"]
        SoftTheme --> |"applies"| DefaultColors["Default colors"]
        
        CSS --> |"applied to"| FinalUI["Final UI"]
        Theme --> |"applied to"| FinalUI
    end
```

Sources: [gradio_utils/css.py:1-226](), [src/gradio_themes.py:1-265]()

## Interaction Flow

The typical flow of interaction through the Gradio interface:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant GradioFuncs as "gradio_funcs.py"
    participant GenModule as "gen.py"
    participant LLM as "Language Model"
    
    User->>GradioUI: Enter prompt
    User->>GradioUI: Upload documents (optional)
    GradioUI->>GradioFuncs: Call evaluate_nochat
    GradioFuncs->>GenModule: Prepare input for model
    GenModule->>LLM: Send to language model
    
    alt Document query
        LLM->>GenModule: Request context
        GenModule->>GradioFuncs: Get documents from database
        GradioFuncs->>GenModule: Return relevant document chunks
        GenModule->>LLM: Provide context with prompt
    end
    
    LLM->>GenModule: Generate response
    GenModule->>GradioFuncs: Stream response chunks
    GradioFuncs->>GradioUI: Update UI with response
    GradioUI->>User: Display complete response
```

Sources: [src/gradio_funcs.py:237-269](), [src/gen.py:579-645]()

## Configuration Options

The Gradio interface can be extensively configured through parameters passed to the `go_gradio` function:

| Parameter Category | Description | Examples |
|-------------------|-------------|----------|
| Visual Configuration | Control the appearance and layout | `visible_models`, `render_markdown`, `h2ocolors` |
| Model Configuration | Control which models are available | `base_model`, `lora_weights`, `model_lock` |
| Document Processing | Control document handling options | `allow_upload_to_user_data`, `enable_url_upload` |
| Interface Elements | Control which UI elements are shown | `visible_submit_buttons`, `visible_chat_tab` |
| Authentication | Control access to the interface | `auth`, `auth_access`, `auth_message` |
| Behavioral Options | Control how the interface behaves | `stream_output`, `async_output`, `max_max_new_tokens` |

Sources: [src/gradio_runner.py:273-547]()

## Extensibility

The Gradio interface is designed to be extensible, with several ways to add functionality:

1. **Custom Models**: New models can be added to the interface by adding them to the model options
2. **Custom Document Types**: Support for new document types can be added through the document processing pipeline
3. **Custom Themes**: The interface appearance can be customized through CSS and theme settings
4. **Custom Tabs**: Additional tabs can be added to the interface for specialized functionality

```mermaid
graph TD
    subgraph "Extensibility Points"
        Models["Model Integration"] --> |"via"| ModelOptions["model_options parameter"]
        Models --> |"via"| ModelLock["model_lock parameter"]
        
        DocTypes["Document Types"] --> |"via"| FileTypes["file_types list"]
        DocTypes --> |"via"| ProcessFile["process_file_list function"]
        
        Appearance["UI Appearance"] --> |"via"| CSS["Custom CSS"]
        Appearance --> |"via"| Theme["Custom Theme"]
        
        Tabs["Interface Tabs"] --> |"via"| VisibleTabs["visible_*_tab parameters"]
    end
```

Sources: [src/gradio_runner.py:382-416](), [src/vision/utils_vision.py:250-306]()

## Limitations and Considerations

When working with the Gradio interface, be aware of these limitations:

1. **Browser Compatibility**: Some features may not work in all browsers
2. **Resource Usage**: The interface can be resource-intensive, especially with multiple models
3. **Concurrency**: The interface has limited support for concurrent users by default
4. **Security**: Be cautious when enabling file uploads and API access in public deployments

## Common Usage Patterns

The Gradio interface supports several common usage patterns:

1. **Simple Chat**: Conversing with a single language model
2. **Document Q&A**: Uploading documents and asking questions about them
3. **Model Comparison**: Using multiple models side-by-side with model_lock
4. **API Access**: Using the interface programmatically through its API endpoints

Sources: [src/gradio_runner.py:126-270](), [src/gradio_funcs.py:24-210]()

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_utils/css.py](gradio_utils/css.py)
- [gradio_utils/prompt_form.py](gradio_utils/prompt_form.py)
- [src/enums.py](src/enums.py)
- [src/gradio_themes.py](src/gradio_themes.py)
- [src/prompter.py](src/prompter.py)
- [tests/test_prompter.py](tests/test_prompter.py)

</details>



The h2oGPT Prompt System is responsible for formatting user inputs, context, and chat history into prompts that are correctly structured for various language models. Different LLMs require different prompt formats to function optimally, and the Prompt System manages this complexity by providing a unified interface while handling the model-specific formatting behind the scenes.

This page documents the prompt formatting system components, how they work together, and how to extend the system with new prompt types. For information about chat history management, see [Core Architecture](#2).

## Overview

The Prompt System transforms inputs (instructions, context, and chat history) into prompts that follow the specific format required by each LLM. It handles the complexity of different prompt formats across various model families (like Llama2, Vicuna, Mistral, etc.) by abstracting the prompt generation logic into a type-based system.

```mermaid
flowchart TD
    subgraph Input ["User Input & Context"]
        Instruction["Instruction/Query"]
        Context["Context (docs, history)"]
        SystemPrompt["System Prompt"]
    end

    subgraph PromptSystem ["Prompt System"]
        Prompter["Prompter Class"]
        PromptTypeSelection["Prompt Type Selection"]
        FormatLogic["Formatting Logic"]
    end

    subgraph Output ["Formatted Prompt"]
        ModelPrompt["Model-ready Prompt"]
    end

    Input --> PromptSystem
    PromptSystem --> Output
    ModelPrompt --> LLM["Language Model"]
```

Sources: [src/prompter.py:1-246](). [src/enums.py:1-80]()

## Prompt Types

Prompt types are defined as an enumeration in the codebase, with each type corresponding to a specific prompt format used by one or more model families.

```mermaid
classDiagram
    class PromptType {
        <<Enum>>
        template = -3
        unknown = -2
        custom = -1
        plain = 0
        instruct = 1
        ...
        mistral = 34
        zephyr = 35
        ...
        qwen = 68
        sealion = 69
        groq = 70
        aya = 71
        idefics2 = 72
    }
```

Sources: [src/enums.py:4-80]()

### Key Prompt Types

The most commonly used prompt types include:

| Prompt Type | Description | Used By |
|-------------|-------------|---------|
| `plain` | Simple text with no special formatting | Generic models |
| `instruct` | Basic instruction format | Instruction-tuned models |
| `human_bot` | Human/bot conversation format | H2O and some conversational models |
| `llama2` | Meta's Llama 2 chat format | Llama 2 models |
| `vicuna11` | Vicuna conversation format | Vicuna models |
| `mistral` | Mistral AI format | Mistral models |
| `openai_chat` | OpenAI chat format | OpenAI models |
| `anthropic` | Anthropic Claude format | Claude models |

Sources: [src/prompter.py:17-108](), [src/prompter.py:722-747]()

## Prompt Type to Model Mapping

The system uses an extensive mapping between model names and their appropriate prompt types defined in `prompt_type_to_model_name`. This allows the system to automatically select the correct prompt format based on the model being used.

```mermaid
flowchart LR
    ModelName["Model Name"] --> ModelLookup["Model Lookup"]
    ModelLookup --> PromptType["Prompt Type"]
    PromptType --> PromptFormat["Prompt Format"]
    PromptFormat --> FormattedPrompt["Formatted Prompt"]
```

Sources: [src/prompter.py:17-246](), [src/prompter.py:275-276]()

### Examples of Model-to-Prompt Mappings

```
noop_prompt_type: ["EleutherAI/gpt-j-6B", "meta-llama/Llama-2-7b", ...]
human_bot: ["h2oai/h2ogpt-oasst1-512-12b", ...]
llama2: ["meta-llama/Llama-2-7b-chat-hf", ...]
mistral: ["mistralai/Mistral-7B-Instruct-v0.1", ...]
openai_chat: [gpt-3.5-turbo, gpt-4, ...]
```

Sources: [src/prompter.py:17-246]()

## Prompt Generation Process

The prompt generation process involves several steps that transform user inputs into a format suitable for the target language model. Here's how it works:

```mermaid
sequenceDiagram
    participant User
    participant GenModule as "gen.py"
    participant Prompter as "Prompter"
    participant LLM as "Language Model"

    User->>GenModule: Submit query with context
    GenModule->>Prompter: Call generate_prompt()
    Prompter->>Prompter: Select prompt template based on type
    Prompter->>Prompter: Apply context, instruction, and system prompt
    Prompter->>GenModule: Return formatted prompt
    GenModule->>LLM: Send formatted prompt
    LLM->>GenModule: Generate response
    GenModule->>User: Return response
```

Sources: [src/prompter.py:287-326](), [tests/test_prompter.py:313-329]()

### Key Components in Prompt Generation

1. **Prompt Template Selection**: Different models require different prompt formats
2. **System Prompt Handling**: Some models support system prompts, which set the tone/behavior for the assistant
3. **Context Integration**: Adding context (document chunks, chat history) to the prompt
4. **Special Token Handling**: Adding model-specific tokens (e.g., `<s>`, `[INST]`, etc.)

Sources: [src/prompter.py:287-326](), [src/prompter.py:753-787]()

## Prompt Format Examples

Here are examples of different prompt formats used by the system:

### Plain Format
Simple text with no special formatting:
```
What is machine learning?
```

### Llama2 Format
```
<s>[INST] <<SYS>>
You are a helpful, respectful assistant.
<</SYS>>

What is machine learning? [/INST]
```

### Mistral Format
```
<s>[INST] What is machine learning? [/INST]
```

### Human/Bot Format
```
<human>: What is machine learning?
<bot>:
```

Sources: [tests/test_prompter.py:359-451]()

## System Prompts

System prompts are special instructions that set the behavior, tone, and capabilities of the model. The prompt system handles system prompts differently based on the model's capabilities:

1. **Embedded in Prompt**: For models like Llama 2, Vicuna, etc., the system prompt is embedded directly in the prompt format
2. **Special Message Type**: For models like OpenAI, Anthropic, the system prompt is sent as a separate "system" message
3. **Auto System Prompts**: Some models have default system prompts when set to "auto"

```mermaid
flowchart TD
    SystemPrompt["System Prompt"]
    PromptType{"Prompt Type"}
    
    SystemPrompt --> PromptType
    
    PromptType -->|"llama2, vicuna, etc."| EmbedInPrompt["Embed in Prompt"]
    PromptType -->|"openai_chat, anthropic"| SpecialMessage["Special Message Type"]
    
    EmbedInPrompt --> FormattedPrompt["Formatted Prompt"]
    SpecialMessage --> APICall["API Call"]
```

Sources: [src/prompter.py:477-478](), [src/prompter.py:698-704](), [src/prompter.py:762-773]()

## The `get_prompt` Function

The core of the prompt system is the `get_prompt` function, which takes a prompt type, a prompt dictionary, context, and other parameters, and returns a formatted prompt.

```mermaid
flowchart LR
    Inputs["Inputs:
    - prompt_type
    - prompt_dict
    - context
    - system_prompt
    - etc."] --> GetPrompt["get_prompt()"]
    
    GetPrompt --> PromptTypeSwitch{"Switch on prompt_type"}
    
    PromptTypeSwitch -->|"custom"| CustomPrompt["Use prompt_dict values"]
    PromptTypeSwitch -->|"plain"| PlainPrompt["Simple formatting"]
    PromptTypeSwitch -->|"instruct"| InstructPrompt["Instruction format"]
    PromptTypeSwitch -->|"llama2"| Llama2Prompt["Llama2 format"]
    PromptTypeSwitch -->|"etc."| OtherPrompt["Other formats"]
    
    CustomPrompt --> FormattedPrompt["Formatted Prompt"]
    PlainPrompt --> FormattedPrompt
    InstructPrompt --> FormattedPrompt
    Llama2Prompt --> FormattedPrompt
    OtherPrompt --> FormattedPrompt
```

Sources: [src/prompter.py:287-326]()

## Custom Prompt Types

The prompt system supports custom prompt formats through the `custom` prompt type. This allows users to define their own prompt structures for specialized models or use cases.

To use a custom prompt type, you define a dictionary with the following keys:

- `promptA`: Prefix added when both instruction and input are provided
- `promptB`: Prefix added when only instruction is provided
- `PreInstruct`: Text that appears before the instruction
- `PreInput`: Text that appears before the input
- `PreResponse`: Text that appears before the response
- `terminate_response`: List of strings that indicate the end of a response
- `chat_sep`: Separator between chat turns
- `chat_turn_sep`: Separator within a single chat turn
- `humanstr`: String that identifies human/user messages
- `botstr`: String that identifies bot/assistant messages

Sources: [src/prompter.py:310-321]()

## Integration with Gradio UI

The prompt system integrates with the Gradio UI to display the appropriate labels and model information.

```mermaid
flowchart TD
    ModelState["Model State"] --> GetChatbotName["get_chatbot_name()"]
    GetChatbotName --> ChatbotLabel["Chatbot Label"]
    
    BaseModel["base_model"] --> GetAvatars["get_avatars()"]
    GetAvatars --> HumanAvatar["Human Avatar"]
    GetAvatars --> BotAvatar["Bot Avatar"]
    
    ChatbotLabel --> ChatInterface["Chat Interface"]
    HumanAvatar --> ChatInterface
    BotAvatar --> ChatInterface
```

Sources: [gradio_utils/prompt_form.py:13-94]()

## Extending with New Prompt Types

To add support for a new model or prompt format:

1. Add a new entry to the `PromptType` enum in `src/enums.py`
2. Add model-to-prompt-type mappings in `prompt_type_to_model_name` in `src/prompter.py`
3. Add the prompt format implementation in the `get_prompt` function in `src/prompter.py`

Here's a simplified example of adding a new prompt type:

```python
# 1. Add to PromptType enum
class PromptType(Enum):
    # existing types...
    new_model_format = 73  # Use the next available number

# A. Add to prompt_type_to_model_name
prompt_type_to_model_name = {
    # existing mappings...
    'new_model_format': ['new-model/model-7b', 'new-model/model-13b'],
}

# B. Add case in get_prompt function
elif prompt_type in [PromptType.new_model_format.value, str(PromptType.new_model_format.value),
                     PromptType.new_model_format.name]:
    promptA = promptB = "Format preamble"
    PreInstruct = "Format prefix for instructions"
    PreInput = "Format prefix for inputs"
    PreResponse = "Format prefix for responses"
    terminate_response = ["End tokens"]
    chat_sep = "Chat separator"
    chat_turn_sep = "Chat turn separator"
    humanstr = "Human identifier"
    botstr = "Bot identifier"
```

Sources: [src/enums.py:4-80](), [src/prompter.py:17-246](), [src/prompter.py:287-326]()

## Prompter Class

The `Prompter` class encapsulates the prompt generation logic and provides a consistent interface for generating prompts regardless of the underlying model.

```mermaid
classDiagram
    class Prompter {
        +prompt_type: str
        +prompt_dict: dict
        +system_prompt: str
        +generate_prompt(data_point)
        +get_response(prompts)
    }
```

The class is initialized with:
- `prompt_type`: The type of prompt to use
- `prompt_dict`: Dictionary for custom prompt formats
- `system_prompt`: Optional system prompt to set model behavior

The main method is `generate_prompt()`, which formats the input data into a prompt suitable for the specified model.

Sources: [tests/test_prompter.py:290-316](), [tests/test_prompter.py:465-472]()

## Conclusion

The Prompt System is a critical component of h2oGPT that enables seamless interaction with a wide variety of language models by handling the intricacies of different prompt formats. By abstracting these differences into a type-based system, h2oGPT provides a unified interface for working with different models while ensuring optimal prompt formatting for each one.

Understanding the prompt system is essential for effectively using h2oGPT with different models and for extending it to support new models as they become available.

---

# Page: Client Interface

# Client Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_utils/grclient.py](gradio_utils/grclient.py)
- [src/cli.py](src/cli.py)
- [src/client_test.py](src/client_test.py)
- [src/eval.py](src/eval.py)
- [src/evaluate_params.py](src/evaluate_params.py)
- [src/gradio_funcs.py](src/gradio_funcs.py)
- [src/image_utils.py](src/image_utils.py)
- [src/vision/utils_vision.py](src/vision/utils_vision.py)
- [tests/test_eval.py](tests/test_eval.py)

</details>



This document describes the client interfaces for h2oGPT, focusing on how to programmatically interact with h2oGPT models and services. The client interface provides methods for querying language models, processing documents, and handling various input/output formats.

For information about the web-based Gradio interface, see [Gradio Interface](#2.1). For details about the OpenAI-compatible API server, see [OpenAI-Compatible API](#3.3).

## Overview of Client Interface Options

h2oGPT offers multiple ways to interact with the system programmatically:

```mermaid
flowchart TD
    subgraph "Client Interfaces"
        GC["GradioClient"]
        CC["CommonClient"]
        AC["API Clients"]
    end
    
    subgraph "API Types"
        NC["Nochat API"]
        SA["Streaming API"]
        CM["Chat Mode"]
    end
    
    subgraph "Operations"
        QO["question()/question_stream()"]
        QU["query()/query_stream()"]
        SU["summarize()/summarize_stream()"]
        EX["extract()/extract_stream()"]
        GE["query_or_summarize_or_extract()"]
    end
    
    GC --> CC
    CC --> QO
    CC --> QU
    CC --> SU
    CC --> EX
    CC --> GE
    
    AC --> NC
    AC --> SA
    AC --> CM
    
    QO --> LLM["LLM Direct Interaction"]
    QU --> Doc["Document Q&A"]
    SU --> Sum["Document Summarization"]
    EX --> Ext["Information Extraction"]
```

Sources: [gradio_utils/grclient.py:110-210]()

## The CommonClient Class

The `CommonClient` class is the primary interface for interacting with h2oGPT. It builds on top of the Gradio client framework and provides high-level methods for different LLM operations.

### Core Methods

The client offers two versions of each operation: a standard synchronous version and a streaming version:

| Method | Streaming Equivalent | Purpose |
|--------|---------------------|---------|
| `question()` | `question_stream()` | Direct LLM interaction (no documents) |
| `query()` | `query_stream()` | Search documents and ask questions about them |
| `summarize()` | `summarize_stream()` | Summarize documents with optional focus |
| `extract()` | `extract_stream()` | Extract specific information from documents |

All these methods are built on top of the more general `query_or_summarize_or_extract()` method.

Sources: [gradio_utils/grclient.py:111-209]()

### Client Operation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Client as "CommonClient"
    participant API as "h2oGPT API"
    participant LLM as "Language Model"
    participant DB as "Document Database"
    
    User->>Client: Call high-level method<br>(e.g., query())
    Client->>Client: Prepare parameters
    Client->>API: query_or_summarize_or_extract()
    
    alt Document operation
        API->>DB: Retrieve relevant documents
        DB->>API: Return document chunks
        API->>LLM: Generate with documents as context
    else Direct LLM operation
        API->>LLM: Generate response
    end
    
    LLM->>API: Return generation
    API->>Client: Return structured response
    Client->>User: Return formatted result
```

Sources: [gradio_utils/grclient.py:283-591]()

## Client Initialization and Setup

To use the client interface, you first need to create a client instance. The `GradioClient` is the base client that connects to the h2oGPT server, and the `CommonClient` extends this with additional functionality.

### Example Client Creation

```python
from gradio_utils.grclient import CommonClient, Client
# Connect to a local h2oGPT server
client = CommonClient("http://localhost:7860")
# Or connect to a remote server
# client = CommonClient("https://gpt.h2o.ai")
```

The client can be configured with optional parameters:

- `h2ogpt_key`: Access key for authentication
- `persist`: Whether to persist chat state between calls

Sources: [src/client_test.py:65-71]()

## Client Operations

### Direct LLM Querying

For simple LLM interactions without documents:

```python
# Synchronous
response = client.question("What is machine learning?")

# Streaming
for chunk in client.question_stream("Tell me a story about robots."):
    print(chunk.reply, end="", flush=True)
```

Sources: [gradio_utils/grclient.py:111-133]()

### Document Q&A

For searching documents and asking questions about them:

```python
# Synchronous
response = client.query("What does the document say about transformers?")

# Streaming
for chunk in client.query_stream("Summarize the main points about neural networks."):
    print(chunk.reply, end="", flush=True)
```

Sources: [gradio_utils/grclient.py:135-153]()

### Document Summarization

For summarizing documents with an optional focus:

```python
# Summarize with default prompts
summary = client.summarize(focus="renewable energy")

# Customize summarization prompt
custom_summary = client.summarize(
    query="Create a bullet point summary of key findings", 
    focus="climate impact"
)
```

Sources: [gradio_utils/grclient.py:155-181]()

### Information Extraction

For extracting specific information from documents:

```python
# Extract information with default extraction prompt
extracted_info = client.extract(focus="financial metrics")

# Custom extraction prompt
custom_extraction = client.extract(
    query="Extract all dates and corresponding events", 
    focus="historical timeline"
)
```

Sources: [gradio_utils/grclient.py:183-209]()

## Advanced Parameter Configuration

The client interface provides extensive configuration options through parameters passed to the underlying methods.

```mermaid
classDiagram
    class ClientParams {
        LLM Parameters
        Document Parameters
        Operation Parameters
        Output Parameters
        Vision Parameters
    }
    
    class LLMParams {
        temperature
        top_p
        top_k
        max_new_tokens
        min_new_tokens
        repetition_penalty
        seed
    }
    
    class DocumentParams {
        langchain_mode
        chunk
        chunk_size
        document_choice
        document_subset
        top_k_docs
    }
    
    class OperationParams {
        langchain_action
        pre_prompt_query
        prompt_query
        hyde_level
    }
    
    class OutputParams {
        stream_output
        response_format
    }
    
    class VisionParams {
        image_file
        video_file
        image_resolution
    }
    
    ClientParams --> LLMParams
    ClientParams --> DocumentParams
    ClientParams --> OperationParams
    ClientParams --> OutputParams
    ClientParams --> VisionParams
```

Sources: [src/evaluate_params.py:1-153](), [gradio_utils/grclient.py:283-591]()

### Common Parameters

Some of the most important parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `langchain_mode` | How to use documents ("LLM", "UserData", etc.) | "MyData" |
| `langchain_action` | Action to take (Query, Summarize, Extract) | Based on method |
| `stream_output` | Whether to stream output | False |
| `max_new_tokens` | Maximum new tokens to generate | 1024 |
| `temperature` | Temperature for generation | 0.0 (deterministic) |
| `top_k_docs` | Number of document chunks to use | 10 |

Sources: [gradio_utils/grclient.py:283-591](), [src/evaluate_params.py:19-132]()

## Return Types and Response Handling

The client methods return structured responses that include:

- `reply`: The main text response from the model
- `text_context_list`: Document chunks used for context
- `prompt_raw`: The raw prompt sent to the model
- `actual_llm`: The LLM used for generation
- `input_tokens`/`output_tokens`: Token usage statistics
- Other metadata depending on the operation

For streaming methods, each chunk returned by the generator contains these fields, with `reply` being incrementally updated.

```python
for result in client.query_stream("What is deep learning?"):
    print(f"Reply so far: {result.reply}")
    print(f"Using {result.actual_llm} model")
    print(f"Input tokens: {result.input_tokens}, Output tokens: {result.output_tokens}")
```

Sources: [gradio_utils/grclient.py:724-791]()

## Document Handling

The client interface can work with various document types:

1. **Text**: Directly passing text content
   ```python
   response = client.query("What is this text about?", text=["This is a sample document about AI."])
   ```

2. **Files**: Uploading local files
   ```python
   response = client.query("Summarize this paper", file="research_paper.pdf")
   ```

3. **URLs**: Processing web content
   ```python
   response = client.query("What is this website about?", url="https://example.com")
   ```

4. **Pre-retrieved context**: Using already retrieved text
   ```python
   response = client.query("Analyze this data", text_context_list=["Data point 1", "Data point 2"])
   ```

Sources: [gradio_utils/grclient.py:624-658]()

## Image and Vision Capabilities

For models that support vision capabilities, the client interface allows passing images and videos:

```python
# Image query
response = client.question("What's in this image?", image_file="photo.jpg")

# Multiple images
response = client.question("Compare these images", image_file=["image1.jpg", "image2.jpg"])

# Video processing
response = client.question("What happens in this video?", video_file="clip.mp4")
```

Parameters for controlling vision processing include:

- `image_resolution`: Resolution for image processing
- `image_format`: Format for image processing
- `video_frame_period`: How often to sample frames from video
- `rotate_align_resize_image`: Whether to preprocess images for better recognition

Sources: [src/vision/utils_vision.py:250-306](), [src/image_utils.py:269-282](), [gradio_utils/grclient.py:526-537]()

## Error Handling and Debugging

The client provides error handling mechanisms to capture and report issues:

```python
try:
    response = client.query("Complex question", max_time=5)  # Short timeout
except Exception as e:
    print(f"Error: {e}")
```

The client includes methods like `check_error()` to verify responses and identify problems.

Sources: [gradio_utils/grclient.py:267-281]()

## Integration Examples

### Command Line Interface Integration

The client interface can be used in a command-line application:

```python
from gradio_utils.grclient import CommonClient

client = CommonClient("http://localhost:7860")

while True:
    user_input = input("Enter your question (or 'exit' to quit): ")
    if user_input.lower() == 'exit':
        break
    
    response = client.question(user_input)
    print(f"Response: {response}")
```

Sources: [src/cli.py:195-250]()

### API Testing and Automation

The client interface is useful for testing and automation scenarios:

```python
def test_model_capabilities():
    client = CommonClient("http://localhost:7860")
    
    # Test different question types
    factual = client.question("What is the capital of France?")
    creative = client.question("Write a short poem about AI")
    
    # Test document capabilities
    with open("test_doc.txt", "w") as f:
        f.write("The sky is blue. Water is composed of hydrogen and oxygen.")
    
    doc_query = client.query("What color is the sky?", file="test_doc.txt")
    
    return {
        "factual": factual,
        "creative": creative,
        "doc_query": doc_query
    }
```

Sources: [src/client_test.py:235-249](), [tests/test_eval.py:9-258]()

## Client Interface vs. Other APIs

The client interface offers a higher-level abstraction compared to the raw API endpoints:

1. **Client Interface**: Provides structured methods for specific operations, handles parameter preparation, and offers both synchronous and streaming options
2. **OpenAI-Compatible API**: Offers compatibility with OpenAI client libraries but with less h2oGPT-specific functionality
3. **Direct HTTP**: Lowest-level access requiring manual request construction

Choose the client interface when you need a more Pythonic, object-oriented approach with h2oGPT-specific features.

Sources: [src/client_test.py:235-249](), [gradio_utils/grclient.py:110-210]()

## Common Usage Patterns

### Batch Processing

For processing multiple queries efficiently:

```python
def batch_process(questions):
    client = CommonClient("http://localhost:7860")
    results = []
    
    for q in questions:
        results.append(client.question(q))
    
    return results
```

### Combining Operations

For more complex workflows combining different operations:

```python
def analyze_document(file_path, analysis_questions):
    client = CommonClient("http://localhost:7860")
    
    # First summarize the document
    summary = client.summarize(file=file_path)
    
    # Then ask specific questions
    answers = {}
    for q in analysis_questions:
        answers[q] = client.query(q, file=file_path)
    
    # Extract specific information
    entities = client.extract(query="Extract all named entities", file=file_path)
    
    return {
        "summary": summary,
        "answers": answers,
        "entities": entities
    }
```

Sources: [src/eval.py:304-367]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [src/export_hf_checkpoint.py](src/export_hf_checkpoint.py)
- [src/gen.py](src/gen.py)
- [src/gpt4all_llm.py](src/gpt4all_llm.py)
- [src/gpt_langchain.py](src/gpt_langchain.py)
- [src/gradio_runner.py](src/gradio_runner.py)
- [src/h2oai_pipeline.py](src/h2oai_pipeline.py)
- [src/stopping.py](src/stopping.py)
- [src/utils.py](src/utils.py)
- [src/version.py](src/version.py)
- [tests/test4gpus.sh](tests/test4gpus.sh)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_client_calls.py](tests/test_client_calls.py)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)
- [tests/test_long_context.py](tests/test_long_context.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents how h2oGPT integrates with diverse language models, covering the mechanisms for loading, configuring, and utilizing local models, remote inference servers, and external API-based LLMs. For information about document processing and langchain integration, see [Document Q&A System](#4).

## Overview of LLM Integration Architecture

h2oGPT's flexible architecture enables it to work with a wide variety of LLM backends, from locally loaded models to remote inference servers and commercial APIs. This design allows users to choose the most appropriate model deployment based on their hardware capabilities, performance requirements, and privacy needs.

```mermaid
flowchart TD
    subgraph "Client Interface"
        CLI["Command Line"]
        Gradio["Gradio Web UI"]
        API["OpenAI-Compatible API"]
    end

    subgraph "Core Engine"
        GenModule["gen.py (Generation Engine)"]
        ModelUtils["model_utils.py"]
    end

    subgraph "Model Access Layer"
        LocalLLMs["Local Models"]
        InferenceServers["Inference Servers"]
        ExternalAPIs["External APIs"]
    end

    subgraph "Local Models"
        HFModels["HuggingFace Transformers"]
        LlamaCpp["llama.cpp Models (GGUF)"]
        GPT4All["GPT4All Models"]
    end

    subgraph "Inference Servers"
        TGI["Text Generation Inference"]
        vLLM["vLLM Server"]
        OtherGradio["Other Gradio Servers"]
        ollama["Ollama Server"]
    end

    subgraph "External APIs"
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI"]
        Anthropic["Anthropic Claude"]
        Google["Google Gemini"]
        Mistral["Mistral AI"]
        Others["Other API Services"]
    end

    Client Interface --> GenModule
    GenModule --> ModelUtils
    ModelUtils --> LocalLLMs
    ModelUtils --> InferenceServers 
    ModelUtils --> ExternalAPIs
```

Sources: [src/gen.py:113-663](), [src/model_utils.py](), [src/utils.py:606-642]()

## Model Types and Configuration

h2oGPT supports multiple model types, each with different capabilities, resource requirements, and integration methods.

### Local Models

Local models run directly on your hardware with various optimization options:

| Model Type | Description | Loading Options | Example |
|------------|-------------|-----------------|---------|
| HuggingFace | Models from HuggingFace Hub or local directory | 4-bit/8-bit quantization, FlashAttention | `--base_model=HuggingFaceH4/zephyr-7b-beta` |
| llama.cpp | GGUF format models | GPU layers, mlock, batch size | `--base_model=llama --model_path_llama=<path_to_gguf>` |
| GPT4All | Pre-packaged models with their runtime | Thread count control | `--base_model=gpt4all_llama` |
| AutoGPTQ | Quantized models using GPTQ format | Uses AutoGPTQ library | `--base_model=TheBloke/Llama-2-7b-Chat-GPTQ --load_gptq=model` |

The loading process applies various optimizations depending on your hardware and settings:

```mermaid
flowchart TD
    User["User Input"] --> ConfigCheck{"Check Model Config"}
    ConfigCheck -->|"HuggingFace Model"| HFRoute["Load with transformers"]
    ConfigCheck -->|"llama.cpp (GGUF)"| LLamaRoute["Load with llama.cpp"]
    ConfigCheck -->|"GPT4All"| GPT4AllRoute["Load with GPT4All"]
    
    HFRoute --> QuantCheck{"Quantization Selected?"}
    QuantCheck -->|"Yes (4-bit)"| Load4Bit["Load in 4-bit with bitsandbytes"]
    QuantCheck -->|"Yes (8-bit)"| Load8Bit["Load in 8-bit with bitsandbytes"]
    QuantCheck -->|"No"| LoadFull["Load full precision"]
    
    LLamaRoute --> LLamaConfig["Configure llama.cpp parameters"]
    LLamaConfig --> LoadLLama["Load GGUF model"]
    
    GPT4AllRoute --> GPT4AllConfig["Configure GPT4All parameters"]
    GPT4AllConfig --> LoadGPT4All["Load GPT4All model"]
    
    LoadFull --> ModelReady["Return Model, Tokenizer, and Device"]
    Load4Bit --> ModelReady
    Load8Bit --> ModelReady
    LoadLLama --> ModelReady
    LoadGPT4All --> ModelReady
```

Sources: [src/gen.py:113-663](), [src/gpt4all_llm.py:16-47](), [src/utils.py:152-164]()

### Inference Servers

h2oGPT can connect to several types of remote inference servers:

| Server Type | Description | Connection Format |
|-------------|-------------|------------------|
| Text Generation Inference | HuggingFace's serving solution | `--inference_server="http://server:port"` |
| vLLM | High-throughput serving solution | `--inference_server="vllm:http://server:port/v1"` |
| vLLM Chat | Chat interface for vLLM | `--inference_server="vllm_chat:http://server:port/v1"` |
| Ollama | Local model serving solution | `--inference_server="vllm_chat:http://localhost:11434/v1"` |
| Other Gradio | Another h2oGPT instance | `--inference_server="http://server:port"` |

### External API Services

h2oGPT integrates with commercial API services:

| API Service | Description | Connection Format |
|-------------|-------------|------------------|
| OpenAI | GPT models from OpenAI | `--inference_server="openai_chat" --base_model="gpt-3.5-turbo"` |
| OpenAI Azure | Azure-hosted OpenAI models | `--inference_server="openai_azure_chat:<deployment_name>:<url>:<api_version>:<key>"` |
| Anthropic | Claude models | `--inference_server="anthropic" --base_model="claude-2.1"` |
| Google | Gemini models | `--inference_server="google" --base_model="gemini-pro"` |
| MistralAI | Mistral models | `--inference_server="mistralai" --base_model="mistral-medium"` |
| AWS SageMaker | AWS-hosted models | `--inference_server="sagemaker_chat:<endpoint_name>"` |
| Replicate | Hosted models on Replicate | `--inference_server="replicate:<model_string>"` |
| Groq | High-speed inference | `--inference_server="groq:<api_key>"` |

Sources: [src/gen.py:578-663](), [src/utils.py:499-608]()

## Model Loading Process

The model loading process in h2oGPT is handled by the `get_model` function with various helper functions for specific model types.

```mermaid
sequenceDiagram
    participant User
    participant GenModule as "gen.py"
    participant ModelUtils as "model_utils.py"
    participant Loaders as "Specific Loaders"
    participant ModelBackend as "Model Backend"
    
    User->>GenModule: Launch with model parameters
    GenModule->>ModelUtils: get_model(base_model, ...)
    
    alt Local HuggingFace Model
        ModelUtils->>Loaders: get_hf_model(...)
        Loaders->>ModelBackend: AutoModelForCausalLM.from_pretrained(...)
    else Local llama.cpp Model
        ModelUtils->>Loaders: get_model_tokenizer_llama(...)
        Loaders->>ModelBackend: Llama(model_path, ...)
    else GPT4All Model
        ModelUtils->>Loaders: get_model_tokenizer_gpt4all(...)
        Loaders->>ModelBackend: GPT4All(model_name, ...)
    else Inference Server
        ModelUtils->>Loaders: get_client_from_inference_server(...)
        Loaders->>ModelBackend: Set up client for remote server
    end
    
    ModelBackend-->>Loaders: Return model instance
    Loaders-->>ModelUtils: Return model, tokenizer
    ModelUtils-->>GenModule: Return model, tokenizer, device
```

The loading process includes these key steps:

1. Parse and validate model configuration parameters
2. Determine the model type (HuggingFace, llama.cpp, GPT4All, external)
3. Apply appropriate loading optimizations (quantization, etc.)
4. Initialize the model and tokenizer
5. Set up generation parameters

Sources: [src/gen.py:113-663](), [src/model_utils.py](), [src/gpt4all_llm.py:16-47]()

## Inference and Generation

Once a model is loaded, h2oGPT handles text generation through a consistent interface regardless of the underlying model type. 

```mermaid
flowchart TD
    GenStartPoint["evaluate() function"]
    GenStartPoint --> PrepInput["Prepare inputs (instruction, context)"]
    PrepInput --> PromptFormat["Format prompt with Prompter"]
    PromptFormat --> GetModel["Get current model state"]
    
    GetModel --> ModelCheck{"Model Type?"}
    ModelCheck -->|"Local Model"| LocalGen["Generate with model.generate()"]
    ModelCheck -->|"Inference Server"| ServerGen["Send request to inference server"]
    ModelCheck -->|"External API"| APIGen["Make API call"]
    
    LocalGen --> ProcessOutput["Process generation output"]
    ServerGen --> ProcessOutput
    APIGen --> ProcessOutput
    
    ProcessOutput --> ApplyStop["Apply stopping criteria"]
    ApplyStop --> RemoveRefs["Remove references/citations"]
    RemoveRefs --> ReturnResponse["Return generated response"]
```

### Key Generation Parameters

h2oGPT supports a wide range of generation parameters that can be customized:

| Parameter | Description | Default |
|-----------|-------------|---------|
| temperature | Controls randomness (higher = more random) | 0.1-0.7 |
| top_p | Nucleus sampling parameter | 0.7 |
| top_k | Limits vocabulary to top K tokens | 40 |
| num_beams | Number of beams for beam search | 1 |
| max_new_tokens | Maximum number of tokens to generate | 512 |
| min_new_tokens | Minimum number of tokens to generate | None |
| repetition_penalty | Penalizes repeated tokens | 1.0-1.2 |
| early_stopping | Whether to stop early in beam search | False |
| max_time | Maximum generation time in seconds | None |

Sources: [src/gen.py:113-663](), [src/h2oai_pipeline.py:1-71]()

## Prompt Handling

h2oGPT uses a sophisticated prompt handling system to ensure that models receive properly formatted inputs based on their expected prompt structure.

```mermaid
flowchart TD
    GetPrompt["get_prompt() function"] --> PromptTypeCheck{"Prompt Type?"}
    
    PromptTypeCheck -->|"human_bot"| HumanBot["Format as human/bot dialogue"]
    PromptTypeCheck -->|"llama2"| Llama2["Format as Llama2 system/user/assistant"]
    PromptTypeCheck -->|"mistral"| Mistral["Format as Mistral's expected prompt"]
    PromptTypeCheck -->|"vicuna"| Vicuna["Format as Vicuna prompt"]
    PromptTypeCheck -->|"unknown"| ChatTemplate["Use model's chat template"]
    
    HumanBot --> FormatPrompt["Return formatted prompt"]
    Llama2 --> FormatPrompt
    Mistral --> FormatPrompt
    Vicuna --> FormatPrompt
    ChatTemplate --> FormatPrompt
```

The prompt handling system:

1. Identifies the appropriate prompt template based on the model type
2. Formats user input, system prompts, and chat history according to the template
3. Handles special cases for models with built-in chat templates
4. Manages context length constraints

Example prompt formats:

| Prompt Type | Format Structure |
|-------------|------------------|
| human_bot | "Human: {instruction}\n\nBot: " |
| llama2 | "<s>[INST] <<SYS>>\n{system_prompt}\n<</SYS>>\n\n{instruction} [/INST]" |
| vicuna | "USER: {instruction}\nASSISTANT: " |
| chatgpt | Chain of messages with roles (system, user, assistant) |

Sources: [src/prompter.py](), [src/prompter_utils.py](), [src/h2oai_pipeline.py:1-71]()

## External Service Integration

h2oGPT's integration with external services involves several components:

```mermaid
flowchart TD
    subgraph "Client Interface"
        CLI["Command Line Interface"]
        WebUI["Gradio Web UI"]
        API["OpenAI-Compatible API"]
    end

    subgraph "External Service Connectors"
        OpenAIClient["OpenAI Client"]
        AnthropicClient["Anthropic Client"]
        GoogleClient["Google Generative AI Client"]
        MistralClient["MistralAI Client"]
        GroqClient["Groq Client"]
        InferenceServerClient["Inference Server Client"]
    end

    subgraph "External Model Services"
        OpenAIAPI["OpenAI API"]
        AzureOpenAI["Azure OpenAI"]
        Claude["Anthropic Claude"]
        Gemini["Google Gemini"]
        MistralModels["Mistral AI Models"]
        GroqAPI["Groq API"]
        TGIServer["Text Generation Inference"]
        vLLMServer["vLLM Server"]
    end

    CLI --> GenModule["gen.py"]
    WebUI --> GenModule
    API --> GenModule
    
    GenModule --> ModelUtils["model_utils.py"]
    ModelUtils --> get_client["get_client_from_inference_server()"]
    
    get_client --> OpenAIClient
    get_client --> AnthropicClient
    get_client --> GoogleClient
    get_client --> MistralClient
    get_client --> GroqClient
    get_client --> InferenceServerClient
    
    OpenAIClient --> OpenAIAPI
    OpenAIClient --> AzureOpenAI
    AnthropicClient --> Claude
    GoogleClient --> Gemini
    MistralClient --> MistralModels
    GroqClient --> GroqAPI
    InferenceServerClient --> TGIServer
    InferenceServerClient --> vLLMServer
```

The integration process involves:

1. Parsing the inference server string to determine the type of external service
2. Setting up the appropriate client with authentication
3. Converting h2oGPT's generation parameters to the service's expected format
4. Handling streaming responses when applicable
5. Processing and returning the results in a consistent format

Sources: [src/gen.py:578-663](), [src/gpt_langchain.py:595-726](), [src/model_utils.py]()

## Performance Optimization

h2oGPT provides several options for optimizing LLM performance:

| Optimization | Description | Applicable Models |
|--------------|-------------|-------------------|
| 8-bit Quantization | Reduces memory by using 8-bit precision | HuggingFace models |
| 4-bit Quantization | Further reduces memory with 4-bit precision | HuggingFace models |
| GPTQ | Pre-quantized models using GPTQ method | HuggingFace models |
| AWQ | Pre-quantized models using AWQ method | HuggingFace models |
| Flash Attention 2 | Faster attention implementation | HuggingFace models |
| GPU Offloading | Offload model layers to GPU | llama.cpp models |
| n_gpu_layers | Control how many layers go to GPU | llama.cpp models |
| n_batch | Batch size for prompt processing | llama.cpp models |
| mlock | Lock model in memory to prevent swapping | llama.cpp models |

These optimizations can be configured through command-line parameters or in the Models tab of the UI.

Sources: [src/gen.py:113-663](), [src/utils.py:152-164]()

## Conclusion

h2oGPT's flexible LLM integration architecture allows it to work with a wide variety of model types and deployments, from local models optimized for your hardware to remote inference servers and commercial APIs. This flexibility makes h2oGPT adaptable to different use cases, performance requirements, and privacy needs.

By supporting numerous model formats, optimization techniques, and inference backends, h2oGPT can serve as a unified interface for interacting with the ever-expanding ecosystem of large language models.

---

# Page: Local Models

# Local Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/export_hf_checkpoint.py](src/export_hf_checkpoint.py)
- [src/gen.py](src/gen.py)
- [src/gpt4all_llm.py](src/gpt4all_llm.py)
- [src/gpt_langchain.py](src/gpt_langchain.py)
- [src/gradio_runner.py](src/gradio_runner.py)
- [src/h2oai_pipeline.py](src/h2oai_pipeline.py)
- [src/stopping.py](src/stopping.py)
- [src/utils.py](src/utils.py)
- [src/version.py](src/version.py)
- [tests/test4gpus.sh](tests/test4gpus.sh)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_client_calls.py](tests/test_client_calls.py)
- [tests/test_long_context.py](tests/test_long_context.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope
This page documents how to use locally deployed language models with h2oGPT. Local models run directly on your hardware rather than being accessed through remote inference servers or APIs. For information about remote model access, see [Inference Servers](#3.2) and [OpenAI-Compatible API](#3.3).

## Supported Local Model Types

h2oGPT supports several types of locally deployed models:

1. **Hugging Face Transformers models**: Models loaded directly from HuggingFace Hub or local directories
2. **LLaMA.cpp models**: GGUF format models loaded through LLaMA.cpp
3. **GPT4All models**: Models compatible with the GPT4All framework
4. **Various quantized formats**: GPTQ, AWQ, and other quantization methods

```mermaid
flowchart TD
    A["Local Models"] --> B["Hugging Face Models"]
    A --> C["LLaMA.cpp Models"]
    A --> D["GPT4All Models"]
    
    B --> B1["Standard HF Models"]
    B --> B2["Quantized Models"]
    
    C --> C1["GGUF Models"]
    
    D --> D1["GPTJ Models"]
    D --> D2["LLaMA Models"]
    
    B2 --> BQ1["8-bit Quantization"]
    B2 --> BQ2["4-bit Quantization"] 
    B2 --> BQ3["GPTQ Format"]
    B2 --> BQ4["AWQ Format"]
    
    C1 --> CQ1["Various Quantization Levels<br>(Q4_K_M, Q5_K_M, Q8_0, etc)"]
```

Sources: [src/gen.py:113-146](), [src/gen.py:548-600]()

## Model Loading Architecture

The model loading process is primarily handled through the `get_model()` function in `gen.py`. This function takes numerous parameters to control how models are loaded, including quantization options, optimization settings, and hardware preferences.

```mermaid
sequenceDiagram
    participant User
    participant main_function as "main() Function"
    participant get_model as "get_model()"
    participant get_model_retry as "get_model_retry()"
    participant HF as "HuggingFace Loading"
    participant LLCPP as "LLaMA.cpp Loading"
    participant GPT4All as "GPT4All Loading"
    
    User->>main_function: Run with model parameters
    main_function->>get_model: Call with model configuration
    get_model->>get_model_retry: Attempt model loading
    
    alt Hugging Face Model
        get_model_retry->>HF: Load with transformers
        HF-->>get_model_retry: Return model and tokenizer
    else LLaMA.cpp Model
        get_model_retry->>LLCPP: Load with LLaMA.cpp
        LLCPP-->>get_model_retry: Return model and tokenizer
    else GPT4All Model
        get_model_retry->>GPT4All: Load with GPT4All
        GPT4All-->>get_model_retry: Return model and tokenizer
    end
    
    get_model_retry-->>get_model: Return loaded model
    get_model-->>main_function: Return model for inference
    main_function-->>User: Provide loaded model
```

Sources: [src/gen.py:1257-1565](), [src/gpt4all_llm.py:16-273]()

## Configuration Options

### Basic Model Selection

The `base_model` parameter determines which model to load:

```bash
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

For non-HuggingFace models, use special identifiers and additional parameters:

```bash
# For LLaMA.cpp models
python generate.py --base_model=llama --model_path_llama=/path/to/model.gguf

# For GPT4All models
python generate.py --base_model=gpt4all_llama --model_name_gpt4all_llama=/path/to/model
python generate.py --base_model=gptj --model_name_gptj=/path/to/model
```

Sources: [src/gen.py:114-126](), [src/gen.py:569-580]()

### Quantization Options

Quantization reduces model precision to decrease memory usage:

| Option | Description | Parameter |
|--------|-------------|-----------|
| 8-bit quantization | Reduces precision to 8 bits | `--load_8bit=True` |
| 4-bit quantization | Reduces precision to 4 bits | `--load_4bit=True` |
| GPTQ quantization | Loads GPTQ quantized models | `--load_gptq=model` |
| AWQ quantization | Loads AWQ quantized models | `--load_awq=model` |

For 4-bit quantization, you can set the quantization mode:
```bash
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --load_4bit=True --low_bit_mode=1
```

Where `low_bit_mode` can be:
1. No quantization config 
2. Change compute precision
3. NF4 data type
4. Double quantization
5. Options 2 and 3 combined

Sources: [src/gen.py:116-120](), [src/gen.py:552-556]()

### Optimization Options

Additional parameters can optimize model loading and performance:

```bash
# Load in half precision (FP16)
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --load_half=True

# Use Flash Attention 2 for faster processing
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --use_flash_attention_2=True

# Use ExLlama kernel for LLaMA models (faster inference)
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --load_exllama=True
```

Sources: [src/gen.py:118-123](), [src/gen.py:558-562]()

### Context Length Settings

Control the maximum sequence length:

```bash
# Set maximum context window size
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --max_seq_len=8192

# Extend context with RoPE scaling
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --rope_scaling="{'type':'dynamic','factor':2}"
```

Sources: [src/gen.py:190-192](), [src/gen.py:729-732]()

### GPU Management

Control which GPU(s) to use for model loading:

```bash
# Specify GPU ID
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --gpu_id=0 --use_gpu_id=True

# Run on CPU only
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --n_gpus=0
```

For LLaMA.cpp models, control GPU layer offloading:
```bash
python generate.py --base_model=llama --model_path_llama=/path/to/model.gguf --llamacpp_dict="{'n_gpu_layers':25, 'n_batch':1024}"
```

Sources: [src/gen.py:128-130](), [src/gen.py:147-148](), [src/gpt4all_llm.py:84-97]()

## Model Optimization Matrix

The following diagram shows which optimization techniques are compatible with different model types:

```mermaid
graph TD
    subgraph "Model Types"
        HF["Hugging Face Models"]
        LC["LLaMA.cpp Models"]
        G4A["GPT4All Models"]
    end
    
    subgraph "Optimization Techniques"
        BIT8["8-bit Quantization"]
        BIT4["4-bit Quantization"]
        GPTQ["GPTQ Quantization"]
        AWQ["AWQ Quantization"]
        EXLL["ExLlama Optimization"]
        FLASH["Flash Attention 2"]
        HALF["Half Precision (FP16)"]
    end
    
    HF --> BIT8
    HF --> BIT4
    HF --> GPTQ
    HF --> AWQ
    HF --> EXLL
    HF --> FLASH
    HF --> HALF
    
    LC --> HALF
    G4A --> HALF
```

Sources: [src/gen.py:1257-1344]()

## GPU Memory Requirements

This table shows approximate GPU memory requirements for different model sizes and quantization levels:

| Model Size | Full Precision (FP32) | Half Precision (FP16) | 8-bit | 4-bit |
|------------|----------------|----------------|-------|-------|
| 7B         | ~28GB          | ~14GB          | ~7GB  | ~3.5GB |
| 13B        | ~52GB          | ~26GB          | ~13GB | ~6.5GB |
| 70B        | ~280GB         | ~140GB         | ~70GB | ~35GB  |

To run larger models on limited hardware, use these strategies:
1. **Quantization**: Use 4-bit or 8-bit quantization to reduce memory usage
2. **Layer Offloading**: For LLaMA.cpp models, use `n_gpu_layers` to control GPU memory usage
3. **Model Sharding**: Use model loading options that distribute the model across multiple GPUs

Sources: [src/gen.py:126-130](), [src/gpt4all_llm.py:84-118]()

## Examples

### Loading a Hugging Face Model

```bash
# Standard load with half precision
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --load_half=True

# 8-bit quantization
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --load_8bit=True

# 4-bit quantization with double quantization
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --load_4bit=True --low_bit_mode=4
```

### Loading a LLaMA.cpp Model

```bash
# Load a GGUF model 
python generate.py --base_model=llama --model_path_llama=/path/to/llama-2-7b-chat.Q4_K_M.gguf --llamacpp_dict="{'n_gpu_layers':32,'n_batch':512}"
```

### Loading a GPT4All Model

```bash
# Load a GPTJ model
python generate.py --base_model=gptj --model_name_gptj=/path/to/gptj_model --repetition_penalty=1.2
```

Sources: [src/gen.py:113-130](), [tests/test_cli.py:19-108]()

## Troubleshooting

### Out of Memory Errors

If you encounter CUDA out of memory errors:
1. Use a smaller model (7B instead of 13B)
2. Apply stronger quantization (4-bit instead of 8-bit)
3. Reduce context length (`max_seq_len`)
4. For LLaMA.cpp models, reduce `n_gpu_layers`

```bash
# Example: Aggressive memory optimization
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-13b-chat --load_4bit=True --low_bit_mode=3 --max_seq_len=2048
```

### Incompatible Optimization Combinations

Some optimization techniques are mutually exclusive:
- You cannot use both 8-bit and 4-bit quantization together
- ExLlama is only compatible with certain LLaMA model formats
- Flash Attention 2 requires compatible GPU architectures

### Default Location for Model Files

LLaMA.cpp models are searched for in the path specified by `llamacpp_path` (default: `./`).

```bash
# Set custom path for LLaMA.cpp models
python generate.py --base_model=llama --llamacpp_path=/path/to/models
```

Sources: [src/gen.py:147-148](), [src/gpt4all_llm.py:146-196]()

---

# Page: Inference Servers

# Inference Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)
- [tests/test_perf_benchmarks.py](tests/test_perf_benchmarks.py)

</details>



This page documents the supported inference servers and how to configure h2oGPT to use them. Inference servers allow h2oGPT to connect to external model endpoints rather than loading models directly, enabling more efficient resource utilization, higher performance, and greater scalability.

For information about running local models directly, see [Local Models](#3.1). For information about h2oGPT serving as an OpenAI-compatible API server, see [OpenAI-Compatible API](#3.3).

## Architecture Overview

Inference servers act as a bridge between h2oGPT and language models, allowing the separation of model serving and user interface concerns. This architecture enables more efficient hardware utilization and the ability to access commercial API providers.

```mermaid
flowchart TD
    subgraph "h2oGPT Client"
        UI["Gradio Web UI"]
        CLI["Command Line Interface"]
        GenModule["gen.py"]
    end

    subgraph "Inference Servers"
        vLLM["vLLM Server"]
        TGI["Text Generation Inference"]
        OtherGradio["Other Gradio Instances"]
        ExternalAPIs["Commercial APIs\n(OpenAI, Azure, Anthropic, etc.)"]
        Ollama["Ollama Server"]
    end

    UI --> GenModule
    CLI --> GenModule
    GenModule --> vLLM
    GenModule --> TGI
    GenModule --> OtherGradio
    GenModule --> ExternalAPIs
    GenModule --> Ollama
```

Sources: [docs/README_InferenceServers.md:1-443](). The overview is derived from the system architecture diagrams provided.

## Supported Inference Server Types

h2oGPT can connect to various types of inference servers, each with its own characteristics and configuration options.

```mermaid
flowchart LR
    subgraph "h2oGPT"
        GenModule["gen.py"]
    end

    subgraph "Inference Servers"
        direction TB
        
        subgraph "Self-Hosted"
            vLLM["vLLM\n(High Performance)"]
            TGI["Text Generation Inference\n(HuggingFace)"]
            Gradio["Other Gradio Instances\n(h2oGPT)"]
            Ollama["Ollama\n(Easy Setup)"]
        end
        
        subgraph "Commercial APIs"
            OpenAI["OpenAI API"]
            Azure["Azure OpenAI"]
            Anthropic["Anthropic Claude"]
            Google["Google AI"]
            MistralAI["Mistral AI"]
            Groq["Groq"]
        end
    end

    GenModule -- "vllm:<ip>:<port>" --> vLLM
    GenModule -- "vllm_chat:<url>/v1" --> vLLM
    GenModule -- "http://<url>" --> TGI
    GenModule -- "https://<url>" --> Gradio
    GenModule -- "vllm_chat:http://localhost:11434/v1/" --> Ollama
    GenModule -- "openai_chat" --> OpenAI
    GenModule -- "openai_azure_chat" --> Azure
    GenModule -- "anthropic" --> Anthropic
    GenModule -- "google" --> Google
    GenModule -- "mistralai" --> MistralAI
    GenModule -- "groq" --> Groq
```

Sources: [docs/FAQ.md:367-392](). [docs/README_InferenceServers.md:1-40]().

### Connection Format

The general format for specifying an inference server in h2oGPT is:

```
--inference_server=<server_type>:<address>[:<extra_parameters>]
```

Examples of connection strings for different server types:

| Server Type | Connection String Example | Notes |
|-------------|---------------------------|-------|
| vLLM | `vllm:192.168.1.100:5000` | Direct vLLM server |
| vLLM Chat API | `vllm_chat:https://vllm.example.com/v1` | OpenAI-compatible vLLM endpoint |
| vLLM with Auth | `vllm_chat:https://vllm.example.com:None:/path/v1:ApiKey` | vLLM with authentication |
| TGI | `http://192.168.1.100:8080` | HuggingFace Text Generation Inference |
| Gradio | `https://gradio.example.com` | Another h2oGPT instance or Gradio server |
| Ollama | `vllm_chat:http://localhost:11434/v1/` | Local Ollama server |
| OpenAI | `openai_chat` | Requires OPENAI_API_KEY environment variable |
| Azure OpenAI | `openai_azure_chat:deployment:endpoint:api_version:api_key` | Azure OpenAI deployment |
| Anthropic | `anthropic` | Requires ANTHROPIC_API_KEY environment variable |
| Google | `google` | Requires GOOGLE_API_KEY environment variable |
| MistralAI | `mistralai` | Commercial Mistral AI models |
| Groq | `groq` | Requires GROQ_API_KEY environment variable |

Sources: [docs/FAQ.md:367-392](). [docs/README_InferenceServers.md:365-378]().

## Connecting to Inference Servers

You can connect to inference servers either via command line arguments when starting h2oGPT or through the UI.

### Command Line Connection

To connect to an inference server via command line:

```bash
python generate.py --inference_server=<server_string> --base_model=<model_name>
```

For example, to connect to a vLLM server:

```bash
python generate.py --inference_server=vllm:localhost:5000 --base_model=h2oai/h2ogpt-4096-llama2-13b-chat
```

Or to connect to OpenAI:

```bash
OPENAI_API_KEY=<key> python generate.py --inference_server=openai_chat --base_model=gpt-3.5-turbo
```

Sources: [docs/README_InferenceServers.md:225-232](). [docs/README_InferenceServers.md:263-267]().

### UI Connection

You can also connect to inference servers through the h2oGPT UI:

1. Go to the Models Tab in the UI
2. Enter your base model name (e.g., `h2oai/h2ogpt-4096-llama2-7b-chat`)
3. Enter the server string (e.g., `vllm:localhost:5000`)
4. Click "Load Model" to connect

You can also use the "Load Model Names from Server" button to auto-populate model options from supported servers.

Sources: [docs/README_InferenceServers.md:18-20](). [docs/FAQ.md:396-398]().

### Model Locking

For production deployments, you can use the `--model_lock` parameter to specify multiple inference servers and their associated models. This creates a fixed set of available models:

```bash
python generate.py --model_lock="[{'inference_server':'vllm:192.168.1.100:5001', 'base_model':'h2oai/h2ogpt-4096-llama2-13b-chat'}, {'inference_server':'anthropic', 'base_model':'claude-3-opus-20240229'}]"
```

This locks the available models to only those specified in the model_lock parameter.

Sources: [docs/FAQ.md:370-392]().

## Setting Up Inference Servers

This section covers how to set up the most common inference server types.

### vLLM Server

vLLM is a high-performance inference server that supports tensor parallelism for running large models across multiple GPUs.

#### Installation

```bash
conda create -n vllm -y
conda activate vllm
conda install python=3.10 -y
sudo apt update
sudo apt install libnccl2 libnccl-dev
export CUDA_HOME=/usr/local/cuda-12.1
export PIP_EXTRA_INDEX_URL="https://download.pytorch.org/whl/cu121"
pip install vllm
```

#### Running vLLM

For running vLLM on 2 GPUs with a 13B model:

```bash
export NCCL_IGNORE_DISABLED_P2P=1
export CUDA_VISIBLE_DEVICES=0,1
python -m vllm.entrypoints.openai.api_server \
    --port=5000 \
    --host=0.0.0.0 \
    --model=h2oai/h2ogpt-4096-llama2-13b-chat \
    --tensor-parallel-size=2 \
    --seed 1234 \
    --trust-remote-code \
    --max-num-batched-tokens=8192
```

#### Docker Deployment

You can also run vLLM in Docker:

```bash
mkdir -p $HOME/.cache/huggingface/hub
mkdir -p $HOME/.cache/huggingface/modules/
mkdir -p $HOME/.triton/cache/
mkdir -p $HOME/.config/vllm
docker run -d \
    --runtime=nvidia \
    --gpus '"device=0,1"' \
    --shm-size=10.24gb \
    -p 5000:5000 \
    -e NCCL_IGNORE_DISABLED_P2P=1 \
    -e HUGGING_FACE_HUB_TOKEN=$HUGGING_FACE_HUB_TOKEN \
    -e VLLM_NO_USAGE_STATS=1 \
    -v "${HOME}"/.cache:$HOME/.cache/ \
    -v "${HOME}"/.config:$HOME/.config/ \
    -v "${HOME}"/.triton:$HOME/.triton/ \
    --network host \
    vllm/vllm-openai:latest \
    --port=5000 \
    --host=0.0.0.0 \
    --model=h2oai/h2ogpt-4096-llama2-13b-chat \
    --tensor-parallel-size=2 \
    --seed 1234 \
    --trust-remote-code \
    --max-num-batched-tokens=8192
```

Sources: [docs/README_InferenceServers.md:278-318](). [docs/README_DOCKER.md:220-254]().

### Text Generation Inference (TGI)

Text Generation Inference is Hugging Face's inference server for transformer models.

#### Docker Deployment

The recommended way to run TGI is through Docker:

```bash
docker run -d --gpus all --shm-size 1g \
    -p 6112:80 \
    -v $HOME/.cache/huggingface/hub/:/data \
    ghcr.io/huggingface/text-generation-inference:latest \
    --model-id h2oai/h2ogpt-4096-llama2-7b-chat \
    --max-input-length 4096 \
    --max-total-tokens 8192 \
    --max-stop-sequences 6
```

For multi-GPU setups:

```bash
docker run -d --gpus '"device=0,1"' --shm-size 1g \
    -p 6112:80 \
    -v $HOME/.cache/huggingface/hub/:/data \
    ghcr.io/huggingface/text-generation-inference:latest \
    --model-id h2oai/h2ogpt-4096-llama2-13b-chat \
    --max-input-length 4096 \
    --max-total-tokens 8192 \
    --max-stop-sequences 6 \
    --sharded true \
    --num-shard 2
```

Sources: [docs/README_InferenceServers.md:108-124](). [tests/test_inference_servers.py:201-239]().

### Ollama Setup

Ollama provides an easy way to run open-source models locally with an OpenAI-compatible API.

#### Installation and Usage

1. Install Ollama from [https://ollama.ai](https://ollama.ai)
2. Run the Ollama server with your chosen model:

```bash
ollama run llama2
```

3. Connect h2oGPT to Ollama:

```bash
python generate.py --base_model=llama2 --inference_server=vllm_chat:http://localhost:11434/v1/ --prompt_type=openai_chat --max_seq_len=4096
```

Sources: [docs/README_InferenceServers.md:5-27](). [docs/FAQ.md:305-363]().

## Advanced Configuration

### JSON Mode and Guided Generations

For vLLM >= 0.4.0, h2oGPT supports various guided generation modes:

- `response_format=json_object`: Best effort JSON from any model
- `response_format=json_code`: JSON via code block extraction
- `guided_json`: Specify JSON schema for structured output
- `guided_regex`, `guided_choice`, `guided_grammar`: Additional control options

Example of schema specification:

```python
guided_json = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer"},
        "skills": {
            "type": "array",
            "items": {"type": "string", "maxLength": 10},
            "minItems": 3
        }
    },
    "required": ["name", "age", "skills"]
}
```

Sources: [docs/FAQ.md:224-287]().

### Parallel and Isolated Servers

You can run multiple parallel servers for better performance and isolation:

#### Parallel OpenAI Proxy Servers

```bash
python generate.py --openai_server=True --openai_workers=2 ...
```

This launches 2 OpenAI proxy servers using FastAPI workers for better concurrency.

#### Parallel Ingestion Servers

```bash
python generate.py --function_server=True --function_server_workers=2 ...
```

This helps isolate the main UI server from resource-intensive ingestion tasks.

Sources: [docs/FAQ.md:12-28]().

## Deployment Examples

### Full Production Setup

For a production deployment similar to gpt.h2o.ai:

```bash
# Start various vLLM servers on different machines/GPUs
docker run -d \
    --runtime=nvidia \
    --gpus '"device=0,1,2,3"' \
    --shm-size=10.24gb \
    -p 5000:5000 \
    -e HUGGING_FACE_HUB_TOKEN=$HUGGING_FACE_HUB_TOKEN \
    -v "${HOME}"/.cache:/workspace/.cache/ \
    --network host \
    vllm/vllm-openai:latest \
    --port=5000 \
    --host=0.0.0.0 \
    --model=h2oai/h2ogpt-4096-llama2-70b-chat \
    --tensor-parallel-size=4 \
    --seed 1234 \
    --trust-remote-code \
    --max-num-batched-tokens=8192

# Connect h2oGPT to multiple inference servers
python generate.py --model_lock="[\
{'inference_server':'vllm:192.168.1.100:5000', 'base_model':'h2oai/h2ogpt-4096-llama2-70b-chat'},\
{'inference_server':'vllm:192.168.1.101:5002', 'base_model':'mistralai/Mixtral-8x7B-Instruct-v0.1', 'max_seq_len': 31744},\
{'inference_server':'anthropic', 'base_model':'claude-3-opus-20240229'}\
]" \
--pre_load_embedding_model=True \
--openai_server=True \
--auth_access=open \
--share=False
```

Sources: [docs/FAQ.md:408-544]().

### Docker Compose

For a streamlined deployment, you can use Docker Compose to run both h2oGPT and an inference server. See [Docker Deployment](#6.1) for detailed examples.

Sources: [docs/README_DOCKER.md:512-580]().

## Performance Considerations

### vLLM Driver Requirements

For vLLM >= 0.5.0, CUDA >= 12.4 driver is required. Otherwise, you can use an earlier version:

```bash
docker run vllm/vllm-openai:v0.4.2 ...
```

Sources: [docs/FAQ.md:3-10]().

### AWQ and Quantization

For running large models with less memory, AWQ quantization is recommended:

```bash
python -m vllm.entrypoints.openai.api_server \
    --port=5000 \
    --host=0.0.0.0 \
    --model=h2oai/h2ogpt-4096-llama2-70b-chat-4bit \
    --tensor-parallel-size=2 \
    --quantization awq \
    --max-num-batched-tokens=8192
```

For Mixtral models, use a specific repo that works well with h2oGPT:

```bash
python -m vllm.entrypoints.openai.api_server \
    --port=5000 \
    --host=0.0.0.0 \
    --model=casperhansen/mixtral-instruct-awq \
    --seed=1234 \
    --tensor-parallel-size=2 \
    --max-num-batched-tokens=8192 \
    --quantization=awq
```

Sources: [docs/FAQ.md:213-223]().

## Troubleshooting

### Common Issues

1. **CUDA Driver Version Errors**:
   ```
   nvidia-container-cli: requirement error: unsatisfied condition: cuda>=12.4
   ```
   Solution: Either update your NVIDIA driver or use an earlier version of vLLM.

2. **Memory Errors**:
   - Reduce batch size with `--max-num-batched-tokens`
   - Use quantization (AWQ or GPTQ)
   - Distribute across more GPUs with `--tensor-parallel-size`

3. **Connection Issues**:
   - Ensure ports are open (`sudo ufw allow 5000`)
   - Check that the server is fully initialized before connecting
   - Verify network connectivity between client and server

Sources: [docs/FAQ.md:3-10](). [docs/README_InferenceServers.md:332-334]().

### Testing Server Connectivity

You can test if your inference server is working properly using curl:

```bash
curl http://localhost:5000/v1/completions \
    -H "Content-Type: application/json" \
    -d '{
    "model": "h2oai/h2ogpt-4096-llama2-7b-chat",
    "prompt": "San Francisco is a",
    "max_tokens": 7,
    "temperature": 0
    }'
```

If working correctly, you should see a response with generated text.

Sources: [docs/README_InferenceServers.md:341-376](). [docs/README_DOCKER.md:343-375]().

---

# Page: OpenAI-Compatible API

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/openai.patch](docs/openai.patch)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [openai_server/backend.py](openai_server/backend.py)
- [openai_server/backend_utils.py](openai_server/backend_utils.py)
- [openai_server/server.py](openai_server/server.py)
- [openai_server/server_start.py](openai_server/server_start.py)
- [openai_server/test_conversion.py](openai_server/test_conversion.py)
- [openai_server/test_openai_server.py](openai_server/test_openai_server.py)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)

</details>



This document describes the OpenAI-compatible API provided by h2oGPT. This API allows applications to interact with h2oGPT using the same interface as OpenAI's services, making it easy to use h2oGPT as a drop-in replacement for OpenAI in existing applications.

For information about other ways to interact with h2oGPT, see the Command Line Interface and Gradio Web UI sections in the Input Layer overview [1](#1).

## Architecture Overview

The OpenAI-compatible API acts as a translation layer between standard OpenAI API requests and h2oGPT's internal processing system.

```mermaid
graph TD
    subgraph "External Clients"
        OAIClient["OpenAI API Client"]
        RESTClient["Direct REST API Calls"]
        LangChainApp["LangChain Application"]
    end

    subgraph "API Server"
        FastAPI["FastAPI Server"]
        BackendModule["Backend Module"]
        ConversionUtils["Message Conversion"]
    end

    subgraph "Backend System"
        GradioClient["Gradio Client"]
        h2oGPT["h2oGPT Instance"]
        AgentSystem["AutoGen Agent System"]
    end

    OAIClient --> |"API Requests"| FastAPI
    RESTClient --> |"REST Calls"| FastAPI
    LangChainApp --> |"LangChain API"| FastAPI
    
    FastAPI --> |"Route Request"| BackendModule
    BackendModule --> |"convert_messages_to_structure()"| ConversionUtils
    BackendModule --> |"get_client()"| GradioClient
    GradioClient --> |"submit_nochat_api()"| h2oGPT
    BackendModule --> |"For tool calls"| AgentSystem
    
    h2oGPT --> |"Response"| GradioClient
    GradioClient --> |"Output Content"| BackendModule
    BackendModule --> |"Formatted Response"| FastAPI
    FastAPI --> |"API Response"| OAIClient
    FastAPI --> |"API Response"| RESTClient
    FastAPI --> |"API Response"| LangChainApp
```

Sources: [openai_server/server.py](), [openai_server/backend.py](), [openai_server/backend_utils.py]()

## Server Implementation

The OpenAI-compatible server is implemented using FastAPI and provides endpoints that mirror the standard OpenAI API. The server handles authentication, request validation, rate limiting, and transforms requests/responses between OpenAI format and h2oGPT's internal format.

```mermaid
sequenceDiagram
    participant Client as "OpenAI Client"
    participant Server as "FastAPI Server"
    participant Backend as "Backend Processing"
    participant Gradio as "Gradio Client"
    participant H2OGPT as "h2oGPT Instance"
    
    Client->>Server: POST /v1/chat/completions
    Server->>Server: verify_api_key()
    Server->>Backend: achat_completion_action()
    Backend->>Backend: convert_messages_to_structure()
    Backend->>Gradio: get_client()
    
    alt streaming mode
        Gradio->>H2OGPT: submit_nochat_api() with stream=True
        loop For each chunk
            H2OGPT-->>Gradio: Return content chunk
            Gradio-->>Backend: Return chunk
            Backend-->>Server: Format as SSE
            Server-->>Client: Stream chunk
        end
    else non-streaming mode
        Gradio->>H2OGPT: submit_nochat_api() with stream=False
        H2OGPT-->>Gradio: Return complete response
        Gradio-->>Backend: Return response
        Backend-->>Server: Format OpenAI response
        Server-->>Client: Return JSON response
    end
```

Sources: [openai_server/server.py](), [openai_server/backend.py]()

## Available Endpoints

The server implements these OpenAI-compatible endpoints:

| Endpoint | Method | Description | Implementation |
|----------|--------|-------------|----------------|
| `/v1/chat/completions` | POST | Generate chat completion | `openai_chat_completions()` |
| `/v1/completions` | POST | Generate text completion | `openai_completions()` |
| `/v1/models` | GET | List available models | `list_models()` |
| `/v1/models/{model_id}` | GET | Get model info | `retrieve_model()` |
| `/v1/images/generations` | POST | Generate images | `create_image()` |
| `/v1/audio/transcriptions` | POST | Transcribe audio | `create_transcription()` |
| `/v1/audio/speech` | POST | Generate speech | `create_speech()` |
| `/v1/embeddings` | POST | Generate embeddings | `create_embedding()` |
| `/health` | GET | Server health check | `health()` |
| `/version` | GET | Get server version | `show_version()` |

Sources: [openai_server/server.py:386-605]()

## Message Conversion

A key aspect of the OpenAI-compatible API is the conversion between OpenAI message format and h2oGPT's internal format:

```mermaid
graph TD
    subgraph "OpenAI Message Format"
        Messages["messages: array of message objects"]
        MessageObj["message: {role, content}"]
        Roles["role: system, user, assistant, tool"]
    end

    subgraph "h2oGPT Internal Format"
        Instruction["instruction: prompt text"]
        SystemMsg["system_prompt: system guidance"]
        History["chat_conversation: previous exchanges"]
        ImageFiles["image_files: image references"]
    end

    subgraph "Conversion Process"
        ConvertFunc["convert_messages_to_structure()"]
        subgraph "Processing Steps"
            ExtractSystem["Extract system message"]
            ConcatMessages["Concatenate consecutive messages"]
            BuildHistory["Build conversation history"]
            ExtractInstruction["Get last user message as instruction"]
            ProcessImages["Extract image references"]
        end
    end

    Messages --> ConvertFunc
    ConvertFunc --> ExtractSystem
    ConvertFunc --> ConcatMessages
    ConvertFunc --> BuildHistory
    ConvertFunc --> ExtractInstruction
    ConvertFunc --> ProcessImages
    
    ExtractSystem --> SystemMsg
    BuildHistory --> History
    ExtractInstruction --> Instruction
    ProcessImages --> ImageFiles
```

Sources: [openai_server/backend_utils.py:93-187](), [openai_server/backend.py:260-270]()

## Configuration Options

The OpenAI-compatible server can be configured with these options:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `--openai_server` | Enable OpenAI server | `True` | Set to `False` to disable |
| `--openai_port` | Server port | `5000` | MacOS defaults to `5001` (AirPlay conflict) |
| `--openai_workers` | Number of worker processes | `1` | More workers = higher throughput |
| `--enforce_h2ogpt_api_key` | Require API key | `False` | |
| `--h2ogpt_api_keys` | List of valid API keys | `[]` | Can be file path or list |

Rate limits can be configured via environment variables:

| Environment Variable | Description | Default |
|---------------------|-------------|---------|
| `H2OGPT_COMPLETION_LIMITER_GLOBAL` | Global completion request rate | `"30/second"` |
| `H2OGPT_COMPLETION_LIMITER_USER` | Per-user completion request rate | `"5/second"` |
| `H2OGPT_COMPLETION_LIMITER_MODEL` | Per-model completion request rate | `"1/second"` |

Sources: [openai_server/server_start.py:23-45](), [openai_server/server.py:366-380]()

## Usage Examples

### Chat Completion

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:5000/v1",
    api_key="YOUR_API_KEY"  # Use "EMPTY" if not enforcing API keys
)

response = client.chat.completions.create(
    model="h2oai/h2ogpt-oig-oasst1-512-6_9b",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Who are you?"}
    ],
    max_tokens=100
)

print(response.choices[0].message.content)
```

### Streaming Chat Completion

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:5000/v1",
    api_key="YOUR_API_KEY"
)

response = client.chat.completions.create(
    model="h2oai/h2ogpt-4096-llama2-7b-chat",
    messages=[
        {"role": "user", "content": "Write a story about birds."}
    ],
    max_tokens=250,
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### List Models

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:5000/v1",
    api_key="YOUR_API_KEY"
)

models = client.models.list()
for model in models.data:
    print(model.id)
```

Sources: [openai_server/test_openai_server.py:134-170]()

## Advanced Features

### JSON Mode

The API supports structured JSON outputs similar to OpenAI's JSON mode:

```python
client = OpenAI(base_url="http://localhost:5000/v1", api_key="YOUR_API_KEY")

response = client.chat.completions.create(
    model="mistralai/Mixtral-8x7B-Instruct-v0.1",
    messages=[{"role": "user", "content": "List three planets with their diameters"}],
    response_format={"type": "json_object"},
    max_tokens=500
)
```

For stricter JSON schema adherence, you can provide a `guided_json` schema:

```python
guided_json = {
    "type": "object",
    "properties": {
        "planets": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "diameter_km": {"type": "number"}
                },
                "required": ["name", "diameter_km"]
            }
        }
    },
    "required": ["planets"]
}

response = client.chat.completions.create(
    model="h2oai/h2ogpt-4096-llama2-70b-chat",
    messages=[{"role": "user", "content": "List three planets with their diameters"}],
    guided_json=guided_json,
    max_tokens=500
)
```

### Tool Use

The API supports OpenAI-compatible tool calling:

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "City name"},
                    "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
                },
                "required": ["location"]
            }
        }
    }
]

response = client.chat.completions.create(
    model="h2oai/h2ogpt-gm-7b-mistral-chat-sft-dpo-rag-v1",
    messages=[{"role": "user", "content": "What's the weather in San Francisco?"}],
    tools=tools,
    tool_choice="auto",
    max_tokens=500
)
```

Sources: [openai_server/server.py:482-638]()

## Deployment

### Basic Deployment

Run the OpenAI-compatible API server alongside h2oGPT:

```bash
python generate.py --openai_server=True
```

### Parallel Workers

For higher throughput, run with multiple worker processes:

```bash
python generate.py --openai_server=True --openai_workers=4
```

This launches 4 separate server processes that can handle requests independently.

### Docker Deployment

To run the API in Docker:

```bash
docker run \
    --gpus all \
    -p 7860:7860 \
    -p 5000:5000 \
    gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 \
    /workspace/generate.py \
    --base_model=h2oai/h2ogpt-4096-llama2-7b-chat \
    --openai_server=True \
    --openai_port=5000
```

### Authentication

Enable API key authentication:

```bash
echo '["key1","key2"]' > h2ogpt_api_keys.json
python generate.py \
    --openai_server=True \
    --enforce_h2ogpt_api_key=True \
    --h2ogpt_api_keys=h2ogpt_api_keys.json
```

Sources: [docs/README_DOCKER.md:105-150](), [docs/FAQ.md:14-29]()

## Implementation Details

### Backend Processing Flow

The backend processing involves these key steps:

1. **Authentication**: Verify the provided API key against configured keys
2. **Request Parsing**: Parse the incoming request parameters
3. **Message Conversion**: Convert OpenAI messages to h2oGPT format
4. **Gradio Client**: Use the Gradio client to connect to h2oGPT
5. **Query Execution**: Submit the query to h2oGPT via Gradio's API
6. **Response Processing**: Process and format the response in OpenAI format
7. **Usage Calculation**: Calculate token usage for the request/response
8. **Response Generation**: Return the response in OpenAI-compatible format

When running in streaming mode, the backend fetches chunks from h2oGPT and converts them to Server-Sent Events (SSE) following OpenAI's streaming format.

Sources: [openai_server/backend.py:387-526](), [openai_server/server.py:430-475]()

### Client Management

The server manages Gradio clients for connecting to h2oGPT:

1. A global client pool is maintained in `gradio_client_list`
2. Clients are cached per user to avoid repeated connection overhead
3. File locks prevent race conditions when multiple processes try to access the same client
4. If a client connection fails, it's regenerated automatically

Sources: [openai_server/backend.py:145-199]()

## Frequently Asked Questions

### Why use the OpenAI-compatible API?

- **Drop-in Replacement**: Replace OpenAI with h2oGPT in existing applications
- **Familiar Interface**: Use the well-documented OpenAI client libraries
- **Ecosystem Compatibility**: Works with tools built for the OpenAI API
- **Local Control**: Run models locally with the same API interface

### Can I use this API with LangChain?

Yes, LangChain supports custom OpenAI-compatible endpoints. Configure it like this:

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model_name="h2oai/h2ogpt-4096-llama2-7b-chat",
    openai_api_base="http://localhost:5000/v1",
    openai_api_key="YOUR_API_KEY"
)
```

### Can I enforce API keys?

Yes, use `--enforce_h2ogpt_api_key=True` and provide keys via `--h2ogpt_api_keys`. The server supports both individual keys and loading keys from a JSON file.

Sources: [openai_server/server.py:274-306]()

### What port does the OpenAI server use?

The default is port 5000 on most systems, but on MacOS it defaults to 5001 because ports 5000 and 7000 are used by AirPlay.

Sources: [docs/README_InferenceServers.md:259-260]()

---

# Page: Document Q&A System

# Document Q&A System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/NGSL_1.2_stats.csv.zip](data/NGSL_1.2_stats.csv.zip)
- [docs/FINETUNE.md](docs/FINETUNE.md)
- [docs/README_LangChain.md](docs/README_LangChain.md)
- [finetune.py](finetune.py)
- [src/make_db.py](src/make_db.py)
- [tests/test_langchain_units.py](tests/test_langchain_units.py)

</details>



## Purpose and Scope

The Document Q&A System in h2oGPT enables users to ask questions about their documents and receive accurate, contextually relevant answers. This system integrates document processing, vector storage, and retrieval-augmented generation to provide a powerful, privacy-focused alternative to commercial solutions.

This document covers the technical details of how documents are processed, stored, retrieved, and used to generate answers. For information about LangChain integration specifically, see [LangChain Integration](#4.1). For details on supported document types, see [Supported Document Types](#4.2).

## System Architecture Overview

The Document Q&A System consists of several interconnected components that handle different stages of the document question-answering process:

```mermaid
flowchart TD
    subgraph "Document Ingestion"
        Upload["Document Upload"]
        DocProcess["Document Processing\n(path_to_docs)"]
        Chunking["Text Chunking\n(split_merge_docs)"]
        Embedding["Embedding Generation"]
    end

    subgraph "Vector Storage"
        VectorDB[("Vector Database\n(Chroma/FAISS/Weaviate/Qdrant)")]
        DBDir["Persistence Directory\n(get_persist_directory)"]
    end

    subgraph "Query Processing"
        UserQuery["User Query"]
        Retrieval["Context Retrieval\n(get_sources)"]
        Context["Document Context"]
        Generation["Answer Generation\n(_run_qa_db)"]
    end

    Upload --> DocProcess
    DocProcess --> Chunking
    Chunking --> Embedding
    Embedding --> VectorDB
    VectorDB <--> DBDir
    
    UserQuery --> Retrieval
    Retrieval --> VectorDB
    Retrieval --> Context
    Context --> Generation
    UserQuery --> Generation
```

Sources: 
- [src/make_db.py](src/make_db.py)
- [docs/README_LangChain.md](docs/README_LangChain.md)

## Document Ingestion Process

The document ingestion process converts raw documents into searchable vector embeddings:

```mermaid
flowchart LR
    Files["User Files\n(PDF, TXT, etc)"] --> FileToDoc["file_to_docs\n(path_to_docs)"]
    URLs["URLs"] --> URLToDoc["url_to_docs\n(path_to_docs)"]
    
    FileToDoc --> Documents["LangChain Documents"]
    URLToDoc --> Documents
    
    Documents --> Chunking["Text Chunking\n(split_merge_docs)"]
    
    Chunking --> Chunks["Document Chunks"]
    
    Chunks --> Embedding["Vector Embedding\n(create_or_update_db)"]
    
    EmbeddingModel["Embedding Model\n(HF or OpenAI)"] --> Embedding
    
    Embedding --> VectorDB[("Vector Database\n(db_type)")]
```

Sources:
- [src/make_db.py:118-396](src/make_db.py)
- [tests/test_langchain_units.py:79-176](tests/test_langchain_units.py)

### Database Creation

To create a document database, the system uses the `make_db_main` function, which handles the entire ingestion pipeline:

1. Documents are loaded from specified sources (files or URLs)
2. Text is extracted and processed using appropriate loaders
3. Text is chunked into smaller, manageable pieces
4. Embeddings are generated for each chunk
5. Embeddings are stored in the selected vector database

A database can be created via the command line or programmatically:

```bash
python src/make_db.py --user_path=user_path --collection_name=UserData
```

The function accepts numerous parameters to customize the ingestion process, including chunk size, embedding model, and database type.

Sources:
- [src/make_db.py:119-396](src/make_db.py)
- [docs/README_LangChain.md:176-195](docs/README_LangChain.md)

### Document Processing Details

The `path_to_docs` function processes documents using specialized loaders for each file type:

1. Files are identified by extension
2. Appropriate loaders are selected (e.g., PyMuPDF for PDFs)
3. Text is extracted, with special handling for media files (OCR, captions)
4. Metadata is added to each document for traceability
5. Documents are passed to chunking and embedding stages

Special handling is provided for different document types:
- PDFs can be processed using multiple methods (PyMuPDF, UnstructuredPDF, etc.)
- Image files can use OCR, DocTR, or caption generation
- Audio/video files can use transcription

Sources:
- [src/make_db.py:14-116](src/make_db.py)

## Query Processing Flow

When a user submits a question about their documents, the system follows this process:

```mermaid
flowchart TD
    Query["User Query"] --> RunQaDB["_run_qa_db()"]
    RunQaDB --> GetDB["get_db()"]
    GetDB --> VectorDB[("Vector Database")]
    RunQaDB --> GetSources["get_sources()"]
    GetSources --> VectorDB
    VectorDB --> RelevantDocs["Relevant Documents"]
    RelevantDocs --> BuildContext["Build Context"]
    BuildContext --> GenerateAnswer["LLM Answer Generation"]
    GenerateAnswer --> UserResponse["User Response"]
```

Sources:
- [tests/test_langchain_units.py:95-157](tests/test_langchain_units.py)

### Retrieval Process

The system retrieves relevant document chunks using semantic search:

1. The user query is embedded using the same embedding model used during ingestion
2. Vector similarity search finds the most relevant document chunks
3. A configurable number of chunks (top_k_docs) are retrieved
4. These chunks form the context provided to the LLM

Options for retrieval include:
- Selecting specific documents or subsets
- Filtering by metadata
- Using Hypothetical Document Embeddings (HYDE) to enhance retrieval

Sources:
- [tests/test_langchain_units.py:217-250](tests/test_langchain_units.py)

### Answer Generation

The retrieved document chunks are used to generate a contextually accurate answer:

1. Document chunks are assembled into a prompt context
2. The question and context are sent to the LLM
3. The LLM generates an answer based on the provided context
4. The system returns both the answer and the source references

The exact prompting strategy depends on the LLM and prompt template being used, with instruction-tuned models generally performing better.

Sources:
- [tests/test_langchain_units.py:63-94](tests/test_langchain_units.py)

## Supported Databases

The Document Q&A system supports multiple vector databases:

| Database | Type | Features | Best For |
|----------|------|----------|----------|
| Chroma | Persistent | Metadata filtering, Document storage | Default choice, general use |
| FAISS | In-memory | Fast similarity search | Quick prototyping, no persistence needed |
| Weaviate | Persistent | Hybrid search, Scalable | Large document collections |
| Qdrant | Persistent/In-memory | High performance, Filtering | Billion-scale vectors |

Each database can be selected via the `db_type` parameter when creating or accessing the database.

Sources:
- [docs/README_LangChain.md:373-514](docs/README_LangChain.md)

### Database Configuration

Databases are organized into "collections" (also called "langchain modes") that group related documents:

- **UserData**: Shared collection accessible to all users
- **MyData**: Personal, session-specific collection
- **Custom collections**: Can be created with specific names

Collections can be persistent (stored on disk) or temporary (in-memory only).

Sources:
- [docs/README_LangChain.md:517-597](docs/README_LangChain.md)

## Embedding Models

The system supports various embedding models to convert text into vector representations:

| Model Type | Examples | Features |
|------------|----------|----------|
| Hugging Face | BAAI/bge-large-en-v1.5, sentence-transformers/all-MiniLM-L6-v2 | Open-source, Local processing |
| OpenAI | text-embedding-ada-002 | High quality, API-based |

The embedding model significantly impacts the retrieval quality and can be chosen based on accuracy vs. speed tradeoffs.

Sources:
- [src/make_db.py:264-272](src/make_db.py)
- [docs/README_LangChain.md:364-370](docs/README_LangChain.md)

## Multi-User Support

The Document Q&A system supports both shared and personal document collections:

```mermaid
flowchart TD
    subgraph "Collection Types"
        SharedColl["Shared Collections\n(langchain_type=shared)"]
        PersonalColl["Personal Collections\n(langchain_type=personal)"]
    end
    
    subgraph "User Access"
        User1["User 1"]
        User2["User 2"]
        User3["User 3"]
    end
    
    User1 --> SharedColl
    User2 --> SharedColl
    User3 --> SharedColl
    
    User1 --> PersonalColl1["Personal Collection 1\n(user1/db_dir_Collection)"]
    User2 --> PersonalColl2["Personal Collection 2\n(user2/db_dir_Collection)"]
    User3 --> PersonalColl3["Personal Collection 3\n(user3/db_dir_Collection)"]
```

The directory structure reflects the collection type:
- Shared: `/db_dir_CollectionName/`
- Personal: `/users/username/db_dir_CollectionName/`

Sources:
- [docs/README_LangChain.md:517-597](docs/README_LangChain.md)

## Document Types

The system supports a wide range of document types through specialized loaders:

| Category | Types | Processing Method |
|----------|-------|-------------------|
| Text | TXT, MD, HTML, CSV, PDF, DOCX, PPTX, etc. | Direct text extraction |
| Images | PNG, JPG, TIFF, etc. | OCR, Captioning, DocTR |
| Audio | MP3, WAV, MP4, etc. | Speech-to-text transcription |
| Video | MP4, MPEG | Frame extraction, captioning |
| Meta | ZIP, URL lists | Recursive processing |

Sources:
- [docs/README_LangChain.md:22-127](docs/README_LangChain.md)

## Security and Privacy

The Document Q&A system is designed with privacy in mind:

1. All processing can be done locally without data leaving your environment
2. Document collections can be restricted by user
3. No data is sent to third-party services unless using external APIs (e.g., OpenAI)

For multi-user setups, personal collections ensure document privacy between users.

Sources:
- [docs/README_LangChain.md:517-597](docs/README_LangChain.md)

## Advanced Features

### Hypothetical Document Embeddings (HYDE)

HYDE enhances retrieval by:
1. Generating a hypothetical document that would answer the query
2. Embedding this hypothetical document
3. Using the embedding to find similar actual documents

This technique improves retrieval quality, especially for complex queries.

Sources:
- [README.md:25-28](README.md)

### Semantic Chunking

This feature intelligently breaks documents into semantically meaningful chunks rather than using fixed-size chunking, improving retrieval quality.

Sources:
- [README.md:28](README.md)

### Multiple Embedding Models

The system supports migrating between embedding models:

```python
_run_qa_db(query=query, use_openai_model=False, use_openai_embedding=False,
           hf_embedding_model="sentence-transformers/all-MiniLM-L6-v2",
           migrate_embedding_model=True)
```

This allows updating the embedding model without needing to reprocess all documents.

Sources:
- [tests/test_langchain_units.py:318-362](tests/test_langchain_units.py)

## Troubleshooting

### Common Issues

1. **Missing source links**: Source links require the original documents to still be present on the host system
2. **FAISS filtering limitations**: Subset by document does not function for FAISS databases
3. **Embedding distribution**: Different embedding models have different score distributions, affecting reference quality

Sources:
- [docs/README_LangChain.md:526-530](docs/README_LangChain.md)
- [docs/README_LangChain.md:364-370](docs/README_LangChain.md)

## Integration with h2oGPT

The Document Q&A system integrates with other h2oGPT components:

```mermaid
flowchart TD
    WebUI["Gradio Web UI"] --> LangChainMode["LangChain Mode Selection"]
    LangChainMode --> DocQASystem["Document Q&A System"]
    DocQASystem --> VectorDB[("Vector Database")]
    DocQASystem --> LLMSystem["LLM System"]
    
    Upload["File Upload"] --> DocQASystem
    URL["URL Input"] --> DocQASystem
    Text["Text Input"] --> DocQASystem
    
    VectorDB --> Retrieval["Document Retrieval"]
    Retrieval --> Context["Context Assembly"]
    Context --> LLMSystem
    UserQuery["User Query"] --> LLMSystem
    LLMSystem --> Response["Generated Response"]
```

Sources:
- [README.md:11-77](README.md)

This technical overview provides a comprehensive understanding of the Document Q&A system within h2oGPT, its components, and how they work together to provide an effective document question-answering capability.

---

# Page: LangChain Integration

# LangChain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/NGSL_1.2_stats.csv.zip](data/NGSL_1.2_stats.csv.zip)
- [docs/FINETUNE.md](docs/FINETUNE.md)
- [src/gen.py](src/gen.py)
- [src/gpt_langchain.py](src/gpt_langchain.py)
- [src/gradio_runner.py](src/gradio_runner.py)
- [src/make_db.py](src/make_db.py)
- [src/utils.py](src/utils.py)
- [src/version.py](src/version.py)
- [tests/test_client_calls.py](tests/test_client_calls.py)
- [tests/test_langchain_units.py](tests/test_langchain_units.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents how h2oGPT integrates with LangChain to enable document question-answering capabilities. LangChain is used to process documents, create vector embeddings, store them in databases, and retrieve relevant content for answering questions. For information about document types and loading capabilities, see [Supported Document Types](#4.2). For vector database management details, see [Vector Database Management](#4.3).

## Architecture Overview

The LangChain integration enables h2oGPT to answer questions about documents by retrieving relevant document sections and using them as context for the language model.

```mermaid
flowchart TD
    subgraph "Document Processing"
        Upload["Document Upload"]
        TextExt["Text Extraction"]
        Chunking["Document Chunking"]
        Embedding["Text Embedding"]
    end
    
    subgraph "Vector Storage"
        DB[("Vector Database\n(Chroma/FAISS/etc)")]
    end
    
    subgraph "RAG Process"
        Query["User Query"]
        Retrieval["Context Retrieval"]
        Context["Retrieved Document Context"]
        Answering["Answer Generation"]
    end

    Upload --> TextExt
    TextExt --> Chunking
    Chunking --> Embedding
    Embedding --> DB
    
    Query --> Retrieval
    DB --> Retrieval
    Retrieval --> Context
    Context --> Answering
    Query --> Answering
```

Sources: [src/gpt_langchain.py:1-100](). [src/gpt_langchain.py:131-154](). [src/gen.py:84-90]().

## Key Components

The LangChain integration consists of several key components that work together:

```mermaid
flowchart LR
    subgraph "Core LangChain Components"
        direction TB
        GetDB["get_db()"]
        AddToDB["add_to_db()"]
        RunQA["_run_qa_db()"]
        GetDocuments["get_documents()"]
    end
    
    subgraph "Vector Stores"
        Chroma["Chroma DB"]
        FAISS["FAISS"]
        Weaviate["Weaviate"]
        Qdrant["Qdrant"]
    end
    
    subgraph "Embedding Models"
        OpenAI["OpenAI Embeddings"]
        HF["HuggingFace Embeddings"]
    end
    
    subgraph "Integration Points"
        UI["Gradio UI"]
        API["API Endpoints"]
        MakeDB["make_db.py script"]
    end
    
    UI --> GetDB
    UI --> RunQA
    API --> RunQA
    MakeDB --> GetDB
    
    GetDB --> Chroma
    GetDB --> FAISS
    GetDB --> Weaviate
    GetDB --> Qdrant
    
    GetDB --> OpenAI
    GetDB --> HF
    
    AddToDB --> GetDB
    RunQA --> GetDocuments
```

Sources: [src/gpt_langchain.py:137-259](). [src/gpt_langchain.py:312-416](). [src/make_db.py:9-11](). [src/gradio_runner.py:266-307]().

## Document Processing Flow

Documents are processed through several stages before they're ready for question answering:

```mermaid
sequenceDiagram
    participant User
    participant make_db as "make_db.py"
    participant path_to_docs as "path_to_docs()"
    participant Loaders as "Document Loaders"
    participant TextSplitter as "Text Splitter"
    participant Embedder as "Embedding Model"
    participant DB as "Vector Database"
    
    User->>make_db: Invoke with document path
    make_db->>path_to_docs: Load documents
    path_to_docs->>Loaders: Use appropriate loader
    Note over Loaders: PDF, Text, HTML, etc.
    Loaders->>TextSplitter: Raw document text
    TextSplitter->>path_to_docs: Document chunks
    path_to_docs->>make_db: Return document sources
    make_db->>Embedder: Create embeddings
    Embedder->>DB: Store documents with vectors
    make_db->>User: Return DB reference
```

Sources: [src/make_db.py:118-396](). [src/gpt_langchain.py:493-575]().

## Vector Databases

h2oGPT supports multiple vector database backends for flexibility in different deployment scenarios.

### Supported Vector Stores

| DB Type | Description | Persistence | Best For |
|---------|-------------|-------------|----------|
| `chroma` | ChromaDB (version ≥ 0.4) | Disk | Production, large collections |
| `chroma_old` | ChromaDB (version < 0.4) | Disk | Legacy support |
| `faiss` | FAISS vector database | Memory | Quick testing, no persistence needed |
| `weaviate` | Weaviate vector database | Disk | Production, client-server model |
| `qdrant` | Qdrant vector database | Disk/Server | Production, scalable deployments |

### Database Management Functions

The key functions for managing the document databases include:

1. `get_db()` - Create or retrieve a vector database
2. `add_to_db()` - Add new documents to an existing database
3. `del_from_db()` - Remove documents from a database
4. `get_documents()` - Retrieve stored documents from the database
5. `create_or_update_db()` - Create a new database or update an existing one

Sources: [src/gpt_langchain.py:137-259](). [src/gpt_langchain.py:312-416](). [src/gpt_langchain.py:493-575]().

## Embedding Models

Embeddings are created using one of two approaches:

1. **OpenAI Embeddings** - Using the OpenAI API
2. **Hugging Face Embeddings** - Using local models like:
   - `BAAI/bge-large-en-v1.5` (default for GPU systems)
   - `sentence-transformers/all-MiniLM-L6-v2` (default for CPU-only systems)

The embedding models convert document text into vectors that allow for semantic search.

```mermaid
flowchart TD
    GetEmbedding["get_embedding()"]
    
    subgraph "Embedding Options"
        OpenAI["OpenAI Embeddings"]
        HF["HuggingFace Embeddings"]
        BGE["BGE Models"]
        Instructor["Instructor Models"]
    end
    
    GetEmbedding -->|use_openai_embedding=True| OpenAI
    GetEmbedding -->|use_openai_embedding=False| HF
    
    HF -->|bge model| BGE
    HF -->|instructor model| Instructor
    HF -->|other models| HF
```

Sources: [src/gpt_langchain.py:493-575](). [src/gpt_langchain.py:509-575]().

## Question Answering Process

When a user asks a question about documents, the system:

1. Converts the question into an embedding vector
2. Finds the most similar document chunks in the vector database
3. Retrieves those chunks to use as context
4. Combines the question and context into a prompt for the LLM
5. Generates an answer referencing the context

```mermaid
sequenceDiagram
    participant User
    participant Runner as "gradio_runner.py"
    participant Gen as "gen.py"
    participant LangChain as "gpt_langchain.py"
    participant DB as "Vector Database"
    participant LLM as "Language Model"
    
    User->>Runner: Ask question
    Runner->>Gen: Submit question
    Gen->>LangChain: call _run_qa_db()
    LangChain->>DB: Query similar documents
    DB->>LangChain: Return relevant chunks
    LangChain->>LLM: Generate answer with context
    LLM->>LangChain: Return answer with sources
    LangChain->>Gen: Format response
    Gen->>Runner: Stream answer to UI
    Runner->>User: Display answer + sources
```

Sources: [src/gpt_langchain.py:578-586](). [src/gen.py:84-90](). [src/gradio_runner.py:266-307]().

## Integration with h2oGPT

### UI Integration

The LangChain capabilities are exposed in the h2oGPT UI through:

1. Document upload interface
2. Document selection dropdown
3. LangChain mode selection
4. Source display with the generated answers

### API Integration

The OpenAI-compatible API exposes LangChain functionality through:

1. The `/submit_nochat_api` endpoint that accepts document references
2. The `/chat/completions` endpoint that can reference uploaded documents

### Command Line Tools

The `make_db.py` script provides a command-line interface for creating document databases:

```
python src/make_db.py --user_path=path/to/documents --collection_name=MyDocs
```

This tool allows pre-processing documents and creating databases that can later be used with the main h2oGPT application.

Sources: [src/make_db.py:118-402](). [src/gradio_runner.py:266-307]().

## Configuration Options

There are numerous configuration options that control the LangChain integration:

| Option | Description | Default |
|--------|-------------|---------|
| `langchain_mode` | Mode for document handling | Various predefined modes |
| `db_type` | Vector database type | `'chroma'` |
| `chunk` | Whether to chunk documents | `True` |
| `chunk_size` | Size of document chunks | `512` |
| `hf_embedding_model` | HuggingFace embedding model to use | Depends on available GPU |
| `use_openai_embedding` | Whether to use OpenAI embeddings | `False` |
| `top_k_docs` | Number of document chunks to retrieve | Based on available context |
| `docs_ordering_type` | How to order retrieved documents | `'default'` |
| `keep_sources_in_context` | Whether to keep source info in context | `False` |
| `answer_with_sources` | Include sources in answer | `True` |
| `append_sources_to_answer` | Append sources to the answer text | `False` |
| `hyde_level` | Hypothetical Document Embeddings level | `0` |

Sources: [src/gen.py:354-436](). [src/gpt_langchain.py:131-154]().

## Conclusion

The LangChain integration is a core component of h2oGPT's document question-answering capabilities. It provides a flexible system for processing various document types, storing them in vector databases, and retrieving relevant context to generate answers to user questions.

---

# Page: Supported Document Types

# Supported Document Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/NGSL_1.2_stats.csv.zip](data/NGSL_1.2_stats.csv.zip)
- [docs/FINETUNE.md](docs/FINETUNE.md)
- [docs/README_LangChain.md](docs/README_LangChain.md)
- [finetune.py](finetune.py)
- [src/make_db.py](src/make_db.py)
- [tests/test_langchain_units.py](tests/test_langchain_units.py)

</details>



This page documents the wide range of file formats that h2oGPT can process for retrieval augmented generation (RAG) applications. It covers what document types are supported, how they're processed, and any special behaviors to be aware of. For information about how documents are used with vector databases, see [Vector Database Management](#4.3).

## Document Processing Overview

h2oGPT's document handling capabilities are a key feature, allowing users to perform private Q&A against various document types. When documents are uploaded, they are:

1. Processed by type-specific loaders
2. Converted to text with appropriate extraction methods 
3. Chunked into manageable segments
4. Embedded using vector models
5. Stored in a vector database for retrieval

```mermaid
flowchart TD
    subgraph "Document Input"
        UploadUI["UI Upload"]
        API["API Endpoint"]
        CLIPath["CLI Path"]
    end

    subgraph "Document Processing Pipeline"
        DocLoader["path_to_docs()"]
        FileTypeDetection["File Type Detection"]
        SpecialProcessing["Special Processing\n(OCR, Captions, Transcription)"]
        Chunking["Chunking (chunk_size)"]
        Embedding["Embedding Generation"]
    end

    subgraph "Storage"
        VectorDB[(Vector Database)]
    end

    UploadUI --> DocLoader
    API --> DocLoader
    CLIPath --> DocLoader
    
    DocLoader --> FileTypeDetection
    FileTypeDetection --> SpecialProcessing
    SpecialProcessing --> Chunking
    Chunking --> Embedding
    Embedding --> VectorDB
```

Sources: [src/make_db.py:111-116](), [docs/README_LangChain.md:22-167]()

## Text-Based Documents

h2oGPT supports a variety of text-based document formats that are processed directly without requiring special conversion tools.

| Extension | Description | Notes |
|-----------|-------------|-------|
| `.txt`    | Text files (UTF-8) | Basic text processing |
| `.csv`    | CSV files | Structured data |
| `.toml`   | TOML configuration files | Configuration data |
| `.py`     | Python source code | Code analysis |
| `.rst`    | reStructuredText | Documentation format |
| `.rtf`    | Rich Text Format | Formatted text |
| `.md`     | Markdown | Documentation format |
| `.xml`    | XML files | Structured data |

Sources: [docs/README_LangChain.md:28-37]()

## Office Documents

h2oGPT can process common office document formats with the appropriate dependencies installed.

| Extension | Description | Notes |
|-----------|-------------|-------|
| `.docx`   | Word Document | Modern Word format |
| `.doc`    | Word Document (legacy) | Older Word format (optional) |
| `.xlsx`   | Excel Document | Modern Excel format |
| `.xls`    | Excel Document (legacy) | Older Excel format (optional) |
| `.pptx`   | PowerPoint Document | Modern PowerPoint format |
| `.ppt`    | PowerPoint Document (legacy) | Older PowerPoint format |
| `.odt`    | Open Document Text | Open document format |

Sources: [docs/README_LangChain.md:39-46]()

## PDF Documents

PDF processing is particularly versatile with multiple processing options:

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFProcessing["PDF Processing Options"]
    
    PDFProcessing --> PyMuPDF["PyMuPDF\n(use_pymupdf)"]
    PDFProcessing --> Unstructured["Unstructured\n(use_unstructured_pdf)"]
    PDFProcessing --> PyPDF["PyPDF\n(use_pypdf)"]
    
    PyMuPDF --> TextExtraction["Text Extraction"]
    Unstructured --> TextExtraction
    PyPDF --> TextExtraction
    
    PDF --> OCRProcessing["OCR Processing\n(if enable_pdf_ocr=True)"]
    OCRProcessing --> DocTR["DocTR\n(if enable_pdf_doctr=True)"]
    OCRProcessing --> PDFHtml["PDF as HTML\n(if try_pdf_as_html=True)"]
    
    DocTR --> TextExtraction
    PDFHtml --> TextExtraction
    
    TextExtraction --> Chunking["Chunking"]
```

Configuration options control the PDF processing behavior:
- `use_pymupdf`: Default PDF processing (recommended)
- `use_unstructured_pdf`: Alternative PDF parser 
- `use_pypdf`: Basic PDF parsing option
- `enable_pdf_ocr`: OCR for scanned documents
- `enable_pdf_doctr`: Use DocTR for better text recognition
- `try_pdf_as_html`: Process PDF as HTML

Sources: [src/make_db.py:78-85](), [docs/README_LangChain.md:28]()

## Web Formats

| Extension | Description |
|-----------|-------------|
| `.html`   | HTML File |
| `.mhtml`  | MHTML File |
| `.htm`    | HTML File |

Web content can be fetched via URL using:
- Regular HTTP fetching with `use_unstructured=True`
- Playwright browser automation with `use_playwright=True`
- Selenium for JavaScript-heavy sites with `use_selenium=True`
- Full page scraping with `use_scrapeplaywright=True` or `use_scrapehttp=True`

Sources: [docs/README_LangChain.md:36-38](), [src/make_db.py:71-76]()

## Other Document Formats

| Extension | Description |
|-----------|-------------|
| `.enex`   | EverNote export files |
| `.eml`    | Email files |
| `.epub`   | EPub electronic books |
| `.json`   | JSON files (with schema options) |

Sources: [docs/README_LangChain.md:43-46]()

## Image Formats

h2oGPT supports numerous image formats with various processing capabilities:

```mermaid
flowchart TD
    ImageFile["Image File Input"] --> ImageProcessing["Image Processing Options"]
    
    ImageProcessing --> OCR["OCR\n(enable_ocr=True)"]
    ImageProcessing --> DocTR["DocTR\n(enable_doctr=True)"]
    ImageProcessing --> Captions["Image Captions\n(enable_captions=True)"]
    ImageProcessing --> LLaVA["LLaVA Visual Understanding\n(enable_llava=True)"]
    ImageProcessing --> Pix2Struct["Pix2Struct\n(enable_pix2struct=True)"]
    
    OCR --> TextExtraction["Text Extraction"]
    DocTR --> TextExtraction
    Captions --> TextExtraction
    LLaVA --> TextExtraction
    Pix2Struct --> TextExtraction
    
    TextExtraction --> VectorDB[(Vector Database)]
```

Supported formats include:
- Common formats: `.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`
- Professional formats: `.tiff`, `.psd`, `.raw`
- And over 40 additional image formats

Image processing options:
- `enable_ocr`: Extract text with OCR
- `enable_doctr`: Use DocTR for document text recognition
- `enable_captions`: Generate image descriptions
- `enable_llava`: Use LLaVA for visual understanding
- `captions_model`: Model for image captioning (default: "microsoft/Florence-2-base")

Sources: [docs/README_LangChain.md:51-116](), [src/make_db.py:86-97]()

## Audio Formats

| Extension | Description | Processing |
|-----------|-------------|------------|
| `.mp3`    | MP3 Audio   | Transcription |
| `.mp4`    | MP4 Audio   | Transcription |
| `.mpeg`   | MPEG Audio  | Transcription |
| `.mpg`    | MPG Audio   | Transcription |
| `.ogg`    | OGG Audio   | Transcription |
| `.flac`   | FLAC Audio  | Transcription |
| `.aac`    | AAC Audio   | Transcription |
| `.au`     | AU Audio    | Transcription |

Audio processing options:
- `enable_transcriptions`: Enable audio transcription (default: `True`)
- `asr_model`: Model for transcription (default: "openai/whisper-medium")

Sources: [docs/README_LangChain.md:118-126](), [src/make_db.py:94-97]()

## Video Processing

Video files (`.mp4`) can be processed by extracting frames as images, which are then processed using the image processing capabilities. This allows for:

1. Frame extraction (controlled by `extract_frames` parameter)
2. Visual content recognition through image processing methods
3. Optional audio track transcription

Sources: [src/make_db.py:101-103]()

## Meta Document Types

h2oGPT supports special "meta" document types that can contain other documents:

| Extension | Description | Behavior |
|-----------|-------------|----------|
| `.zip`    | Zip File | Contents are extracted and processed by appropriate loaders |
| `.urls`   | URL list file | Each URL is fetched and processed as web content |

Note: When processing a zip file containing images or PDFs that require GPU models like Florence-2 or DocTR, it's recommended to upload the zip file separately to avoid CUDA initialization issues in forked subprocesses.

Sources: [docs/README_LangChain.md:130-137]()

## Document Selection

You can control which file types are processed using the `selected_file_types` parameter:

```python
# Example: Process only PDFs and HTML files
selected_file_types = ["pdf", "html", "htm"]
```

This can be specified through:
- CLI: `--selected_file_types="['pdf', 'html', 'htm']"`
- API parameter
- UI document selection

Sources: [src/make_db.py:176](), [docs/README_LangChain.md:299-314]()

## Adding New Document Types

To add support for new file types:

1. Add the extension to the allowed list in the `file_to_doc` function
2. Implement a loader for the new file type in the LangChain integration
3. Add appropriate metadata handling

```mermaid
flowchart LR
    subgraph "Adding New Document Type"
        AddExtension["Add to file_types list"]
        ImplementLoader["Implement loader in file_to_doc()"]
        AddMetadata["Add metadata with add_meta()"]
    end
    
    AddExtension --> ImplementLoader --> AddMetadata
```

Sources: [docs/README_LangChain.md:170-175]()

## Document Processing Configuration

When processing documents, multiple configuration options control the behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `chunk` | Whether to chunk documents | `True` |
| `chunk_size` | Size of document chunks | 512 |
| `enable_ocr` | Enable OCR for images | `False` |
| `enable_pdf_ocr` | Enable OCR for PDFs | `'auto'` |
| `enable_captions` | Generate image captions | `True` |
| `enable_transcriptions` | Transcribe audio | `True` |
| `captions_model` | Model for image captioning | "microsoft/Florence-2-base" |
| `asr_model` | Model for audio transcription | "openai/whisper-medium" |
| `db_type` | Vector database type | "chroma" |

These options can be configured when running `make_db.py` or in the API/UI when uploading documents.

Sources: [src/make_db.py:118-176]()

---

# Page: Vector Database Management

# Vector Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gen.py](src/gen.py)
- [src/gpt_langchain.py](src/gpt_langchain.py)
- [src/gradio_runner.py](src/gradio_runner.py)
- [src/make_db.py](src/make_db.py)
- [src/utils.py](src/utils.py)
- [src/version.py](src/version.py)
- [tests/test_client_calls.py](tests/test_client_calls.py)
- [tests/test_langchain_units.py](tests/test_langchain_units.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document explains how h2oGPT manages vector databases for document storage and retrieval. Vector databases are a key component of the Document Q&A system that enables h2oGPT to answer questions based on user-provided documents. For information about the types of documents supported, see [Supported Document Types](#4.2).

## Overview

Vector databases store document chunks as embeddings (high-dimensional vectors) that represent the semantic meaning of text. This allows h2oGPT to find relevant information by measuring the similarity between a query and stored documents. The system supports multiple vector database backends and embedding models with a unified interface.

```mermaid
flowchart TD
    subgraph "Vector Database System"
        direction LR
        DB["get_db()"] --> FAISS["FAISS DB"]
        DB --> Chroma["Chroma DB"]
        DB --> Weaviate["Weaviate DB"]
        DB --> Qdrant["Qdrant DB"]
        
        AddToDB["add_to_db()"] --> FAISS
        AddToDB --> Chroma
        AddToDB --> Weaviate
        AddToDB --> Qdrant
        
        DelFromDB["del_from_db()"] --> Chroma
        
        GetEmbed["get_embedding()"] --> OpenAI["OpenAI Embedding"]
        GetEmbed --> HF["Hugging Face Embedding"]
        GetEmbed --> H2OFake["H2OFakeEmbeddings"]
    end
```

Sources: [src/gpt_langchain.py:136-258](), [src/gpt_langchain.py:312-416](), [src/gpt_langchain.py:509-574]()

## Supported Vector Databases

h2oGPT supports four vector database backends, each with different characteristics:

| Database | Type | Persistence | Advantages | Use Cases |
|----------|------|-------------|------------|-----------|
| FAISS | In-memory | No | Fast, lightweight | Quick testing, small datasets |
| Chroma | Disk-based | Yes | Full-featured, persistent | General use, default option |
| Weaviate | Server/Embedded | Yes | Production-ready, scalable | Large datasets, production |
| Qdrant | Server/In-memory | Yes | High performance | Production use, advanced filtering |

### Database Creation and Configuration

The system provides a unified interface for creating and managing vector databases through the `get_db()` function. Each database type has specific configuration options:

```mermaid
flowchart TD
    subgraph "Database Creation Flow"
        MakeDB["make_db_main()"] --> CreateDBs["create_or_update_db()"]
        CreateDBs --> GetDB["get_db()"]
        
        GetDB --> |"db_type='faiss'"| FAISSInit["FAISS.from_documents()"]
        GetDB --> |"db_type='chroma'"| ChromaInit["Chroma.from_documents()"]
        GetDB --> |"db_type='weaviate'"| WeaviateInit["Weaviate.from_documents()"]
        GetDB --> |"db_type='qdrant'"| QdrantInit["Qdrant.from_documents()"]
        
        FAISSInit --> Embedding["get_embedding()"]
        ChromaInit --> Embedding
        WeaviateInit --> Embedding
        QdrantInit --> Embedding
    end
```

Sources: [src/gpt_langchain.py:136-258](), [src/make_db.py:119-399]()

### Chroma DB Configuration

Chroma is the default and most widely used vector database in h2oGPT. Its configuration includes:

- `persist_directory`: Directory to store the database
- `collection_name`: Name of the collection (typically matches the LangChain mode)
- `collection_metadata`: Contains threading parameters and other metadata
- `client_settings`: Configuration for the Chroma client

When creating a Chroma database, the system automatically configures batch sizes and other parameters to optimize memory usage and performance.

Sources: [src/gpt_langchain.py:192-246]()

### FAISS Configuration

FAISS is an in-memory vector database that's useful for quick tests or small datasets:

- Simple configuration with just embedding model
- No persistence options (in-memory only)
- Fast search performance

Sources: [src/gpt_langchain.py:163-165]()

### Weaviate Configuration

Weaviate can be used as either a remote server or an embedded instance:

- For remote server: Uses `WEAVIATE_URL` environment variable
- For embedded: Creates a local instance with a specified data path
- Uses capitalized collection name as index name

Sources: [src/gpt_langchain.py:166-179](), [src/gpt_langchain.py:434-450]()

### Qdrant Configuration

Qdrant can be used as either a remote server or an in-memory instance:

- Server configuration via `_get_qdrant_options()`
- In-memory option with `:memory:` location
- Collection name maps directly to Qdrant collection

Sources: [src/gpt_langchain.py:180-191](), [src/gpt_langchain.py:451-463]()

## Embedding Models

Vector databases require embedding models to convert text into vectors. h2oGPT supports multiple embedding options:

```mermaid
flowchart TD
    subgraph "Embedding Model Selection"
        GetEmbed["get_embedding()"] --> CheckOpenAI{"use_openai_embedding?"}
        
        CheckOpenAI -->|Yes| OpenAI["OpenAIEmbeddings"]
        CheckOpenAI -->|No| CheckFake{"hf_embedding_model=='fake'?"}
        
        CheckFake -->|Yes| H2OFake["H2OFakeEmbeddings"]
        CheckFake -->|No| CheckType{"hf_embedding_model type?"}
        
        CheckType -->|"Starts with 'tei:'"| TEI["H2OHuggingFaceHubEmbeddings"]
        CheckType -->|"Contains 'instructor'"| Instructor["HuggingFaceInstructEmbeddings"]
        CheckType -->|"Starts with 'BAAI/bge'"| BGE["HuggingFaceBgeEmbeddings"]
        CheckType -->|"Other"| HF["HuggingFaceEmbeddings"]
    end
```

Sources: [src/gpt_langchain.py:509-574]()

### Embedding Model Selection Logic

The system selects an embedding model based on:

1. User preferences (`use_openai_embedding` and `hf_embedding_model` parameters)
2. GPU availability (selects efficient models for CPU-only environments)
3. Database requirements (supports migration between embedding models)

Key embedding options include:

- **OpenAI Embeddings**: High-quality but requires an API key
- **Hugging Face Models**: Open source alternatives with different size/quality options
  - **BGE Models**: High-quality for multiple languages (e.g., `BAAI/bge-large-en-v1.5`)
  - **Instructor Models**: Instruction-tuned embeddings
  - **General HF Models**: Standard embedding models
- **Fake Embeddings**: For testing purposes only

Sources: [src/gpt_langchain.py:509-574](), [src/gpt_langchain.py:493-507]()

## Document Processing Flow

Documents go through several stages before being stored in a vector database:

```mermaid
flowchart TD
    subgraph "Document Processing Flow"
        Docs["User Documents"] --> PathToDocs["path_to_docs()"]
        PathToDocs --> Chunking{"Chunk documents?"}
        
        Chunking -->|Yes| ChunkDocs["Split into chunks\n(chunk_size)"]
        Chunking -->|No| NoDocs["Keep original"]
        
        ChunkDocs --> CreateDB["create_or_update_db()"]
        NoDocs --> CreateDB
        
        CreateDB --> GetDB["get_db()"]
        GetDB --> VectorDB["Vector Database"]
    end
```

Sources: [src/gpt_langchain.py:137-257](), [src/make_db.py:14-116]()

### Document Chunking

Documents are typically chunked to create smaller, more manageable pieces for the vector database:

- `chunk`: Boolean parameter to enable/disable chunking
- `chunk_size`: Character count for each chunk (default: 512)
- Algorithm: Uses recursive character text splitter with various parameters

Chunking is important for:
1. Limiting context size for retrievals
2. Improving relevance of search results
3. Handling large documents efficiently

Sources: [src/gpt_langchain.py:380-414](), [src/make_db.py:66-69]()

## Adding Documents to Vector Databases

The `add_to_db()` function adds documents to an existing vector database:

```mermaid
flowchart TD
    subgraph "Document Addition Flow"
        AddToDB["add_to_db()"] --> CheckDBType{"Which DB type?"}
        
        CheckDBType -->|"faiss"| FAISSAdd["db.add_documents()"]
        CheckDBType -->|"weaviate"| WeaviateCheck["Check for duplicates"]
        CheckDBType -->|"qdrant"| QdrantCheck["Check for duplicates"]
        CheckDBType -->|"chroma"| ChromaCheck["Check for duplicates by content hash"]
        
        WeaviateCheck --> WeaviateAdd["db.add_documents()"]
        QdrantCheck --> QdrantAdd["db.add_documents()"]
        ChromaCheck --> GetCollection["Get DB collection"]
        GetCollection --> BatchSize["Calculate max_batch_size"]
        BatchSize --> ChromaBatch["Process in batches"]
        ChromaBatch --> ChromaAdd["db.add_documents()"]
        ChromaAdd --> DBPersist["db.persist()"]
        DBPersist --> SaveEmbed["save_embed()"]
    end
```

Sources: [src/gpt_langchain.py:312-419]()

### Duplicate Document Handling

The system provides several mechanisms to avoid adding duplicate documents:

- **For Weaviate and Qdrant**: Checks source paths for identical files
- **For Chroma**: Uses content hash to identify duplicates even if paths differ
- **Add-If-Exists Flag**: Controls whether to add to an existing DB or create a new one

Sources: [src/gpt_langchain.py:353-370](), [src/gpt_langchain.py:332-343]()

### Batching for Large Document Sets

For large document collections, the system uses batching to manage memory usage:

- Automatic batch size detection based on database limits
- Default batch sizes defined by environment variables (e.g., `CHROMA_MAX_BATCH_SIZE`)
- Memory-efficient processing for very large document sets

Sources: [src/gpt_langchain.py:324-325](), [src/gpt_langchain.py:402-408]()

## Removing Documents from Databases

The `del_from_db()` function allows removing documents from a database:

- Currently implemented only for Chroma
- Accepts a list of source paths to remove
- Uses metadata filtering to identify documents for deletion

Sources: [src/gpt_langchain.py:274-310]()

## Database Persistence and Migration

h2oGPT provides tools for database persistence and migration between embedding models:

- `get_persist_directory()`: Determines the storage location based on mode and type
- `save_embed()`: Saves embedding model information with the database
- `migrate_embedding_model`: Flag to enable switching embedding models for an existing DB

Sources: [src/gpt_langchain.py:199-246](), [src/gpt_langchain.py:413-414]()

## Database Creation Utility

The `make_db.py` script provides a command-line tool for creating vector databases:

```mermaid
flowchart TD
    subgraph "Database Creation Command Flow"
        H2OFire["H2O_Fire(make_db_main)"] --> MakeDBMain["make_db_main()"]
        MakeDBMain --> Options{"Options"}
        
        Options -->|"download_all/some/one=True"| Download["Download pre-made DBs"]
        Options -->|"Create new DB"| GlobToDB["glob_to_db()"]
        
        GlobToDB --> PathToDocs["path_to_docs()"]
        PathToDocs --> DocumentSources["Document sources"]
        DocumentSources --> CreateOrUpdateDB["create_or_update_db()"]
        CreateOrUpdateDB --> ReturnDB["Return DB"]
    end
```

Sources: [src/make_db.py:119-403]()

### Command-Line Usage

The `make_db.py` script can be used to:

1. Create new vector databases from local documents
2. Download pre-made example databases
3. Configure database parameters and embedding models

Examples:
```bash
# Create a UserData DB from local documents
python src/make_db.py

# Download some example databases
python src/make_db.py --download_some=True

# Download a specific database
python src/make_db.py --download_one=db_dir_DriverlessAI_docs.zip
```

Sources: [src/make_db.py:179-253](), [src/make_db.py:402-403]()

## Integration with Document Q&A

The vector database management system integrates with the Document Q&A functionality:

```mermaid
flowchart TD
    subgraph "Document Q&A Integration"
        Query["User Query"] --> RunQADB["_run_qa_db()"]
        RunQADB --> GetDB["get_db()"]
        GetDB --> FindSimilar["db.similarity_search()"]
        FindSimilar --> RelevantDocs["Relevant Documents"]
        RelevantDocs --> LLMContext["Add to LLM Context"]
        LLMContext --> Response["Generate Response"]
    end
```

Sources: [tests/test_langchain_units.py:95-158]()

### Document Retrieval Process

The retrieval process for answering questions includes:

1. Converting the query to an embedding vector
2. Finding similar documents in the vector database
3. Selecting the most relevant documents based on similarity scores
4. Adding those documents as context for the language model

The `_run_qa_db()` function orchestrates this process, handling different database types and embedding models consistently.

Sources: [tests/test_langchain_units.py:95-158]()

## Performance Considerations

When working with vector databases in h2oGPT, consider:

1. **Database Type Selection**:
   - For small datasets or testing: Use FAISS (in-memory)
   - For general use: Chroma is the default and well-supported
   - For production: Consider Weaviate or Qdrant

2. **Embedding Model Selection**:
   - CPU-only: Use lighter models like `sentence-transformers/all-MiniLM-L6-v2`
   - With GPU: Use higher quality models like `BAAI/bge-large-en-v1.5`
   - Commercial use: Consider OpenAI embeddings for highest quality

3. **Chunking Strategy**:
   - Smaller chunks (256-512 chars): More precise retrieval but may miss context
   - Larger chunks (1024+ chars): Better context but may retrieve irrelevant information
   - Find balance based on document type and query patterns

Sources: [src/gpt_langchain.py:136-257](), [src/gpt_langchain.py:509-574](), [src/make_db.py:257-273]()

## Error Handling and Robustness

The vector database system includes several robustness features:

- File locking to prevent concurrent modification of databases
- Exception handling for database operations
- Validation of embedding models and database connections
- Automatic retry and fallback mechanisms

Sources: [src/gpt_langchain.py:386-395](), [src/gpt_langchain.py:274-310]()

## Conclusion

The Vector Database Management system in h2oGPT provides a flexible, extensible framework for storing and retrieving document embeddings. It supports multiple database backends and embedding models, with options for optimizing performance, memory usage, and quality depending on your specific needs.

For information about how this system is used in the Document Q&A flow, see [LangChain Integration](#4.1).

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openai_server/agent_prompting.py](openai_server/agent_prompting.py)
- [openai_server/agent_tools/driverless_ai_data_science.py](openai_server/agent_tools/driverless_ai_data_science.py)
- [openai_server/agent_utils.py](openai_server/agent_utils.py)
- [openai_server/autogen_2agent_backend.py](openai_server/autogen_2agent_backend.py)
- [openai_server/autogen_agents.py](openai_server/autogen_agents.py)
- [openai_server/autogen_multi_agent_backend.py](openai_server/autogen_multi_agent_backend.py)
- [openai_server/autogen_utils.py](openai_server/autogen_utils.py)
- [openai_server/openai_client.py](openai_server/openai_client.py)
- [openai_server/test_autogen_utils.py](openai_server/test_autogen_utils.py)
- [openai_server/test_backend_utils.py](openai_server/test_backend_utils.py)
- [reqs_optional/requirements_optional_agents.txt](reqs_optional/requirements_optional_agents.txt)

</details>



The Agent System is a core component of h2oGPT that provides advanced autonomous agent capabilities through integration with Microsoft's AutoGen framework. It allows h2oGPT to execute code, use specialized tools, and solve complex tasks through multi-agent collaboration. Unlike standard LLM chat interfaces, agents can perform actions such as generating and executing code, creating visualizations, searching the web, and processing data.

For information about the overall Document Q&A system, see [Document Q&A System](#4).

## Architecture Overview

The h2oGPT Agent System consists of multiple components working together to provide advanced agent capabilities. The system implements different agent configurations to address various use cases, with robust security measures to ensure safe code execution.

```mermaid
graph TD
    subgraph "Agent System Entry Points"
        OAIAPI["OpenAI-Compatible API"]
        OAIAPI --> AgentBackend["Agent Backend"]
        AgentBackend --> TwoAgent["2-Agent System"]
        AgentBackend --> MultiAgent["Multi-Agent System"]
    end

    subgraph "2-Agent System"
        TwoAgent --> CodeWriterAgent["Code Writer Agent"]
        TwoAgent --> CodeExecutorAgent["Code Executor Agent"]
        CodeWriterAgent --> |"Generate Code"| CodeExecutorAgent
        CodeExecutorAgent --> |"Execute & Return Results"| CodeWriterAgent
    end

    subgraph "Multi-Agent System"
        MultiAgent --> MainGCM["Main Group Chat Manager"]
        MainGCM --> ChatAgent["Chat Agent"]
        MainGCM --> CodeGCM["Code Group Chat Manager"]
        MainGCM --> HumanProxy["Human Proxy Agent"]
        
        CodeGCM --> CWA_Multi["Code Writer Agent"]
        CodeGCM --> CEA_Multi["Code Executor Agent"]
    end
    
    subgraph "Execution Environment"
        CodeExecutorAgent --> H2OExecutor["H2OLocalCommandLineCodeExecutor"]
        CEA_Multi --> H2OExecutor
        H2OExecutor --> CodeSanitization["Code Sanitization"]
        H2OExecutor --> OutputGuardrails["Output Guardrails"]
        H2OExecutor --> ResourceLimits["Resource Limits"]
    end
    
    subgraph "Agent Tools"
        CodeWriterAgent --> AgentTools["Agent Tools"]
        CWA_Multi --> AgentTools
        
        AgentTools --> ImageAnalysis["Ask Question About Image"] 
        AgentTools --> MermaidRenderer["Mermaid Diagram Renderer"]
        AgentTools --> ImageGeneration["Image Generation"]
        AgentTools --> WebSearch["Web Search"]
        AgentTools --> DocumentQuery["Document Q&A"]
        AgentTools --> AiderCoder["Aider Code Assistant"]
        AgentTools --> AudioTrans["Audio Transcription"]
    end
    
    H2OExecutor --> |"Execution Results"| CodeExecutorAgent
    H2OExecutor --> |"Execution Results"| CEA_Multi
```

Sources:
- [openai_server/autogen_2agent_backend.py:1-320]()
- [openai_server/autogen_multi_agent_backend.py:1-210]()
- [openai_server/agent_prompting.py:12-199]()
- [openai_server/autogen_utils.py:52-197]()

## Agent Types

h2oGPT's agent system supports two primary configurations: a two-agent system and a multi-agent system. Each configuration is designed for different use cases and complexity levels.

### Two-Agent System

The two-agent system is the default configuration, consisting of two specialized agents:

1. **Code Writer Agent**: Generates code to solve tasks based on user queries
2. **Code Executor Agent**: Executes the code safely and returns results

This configuration is ideal for most tasks requiring code generation and execution. The agents work together in a turn-based conversation, with the Code Writer generating code and the Executor running it and providing feedback.

```mermaid
sequenceDiagram
    participant User
    participant CodeWriter as "Code Writer Agent"
    participant CodeExecutor as "Code Executor Agent"
    
    User->>CodeWriter: Submit Query
    activate CodeWriter
    CodeWriter->>CodeWriter: Plan approach
    CodeWriter->>CodeExecutor: Generate code block
    deactivate CodeWriter
    
    activate CodeExecutor
    CodeExecutor->>CodeExecutor: Sanitize code
    CodeExecutor->>CodeExecutor: Execute code
    CodeExecutor->>CodeExecutor: Check output for sensitive info
    CodeExecutor->>CodeWriter: Return execution results
    deactivate CodeExecutor
    
    activate CodeWriter
    CodeWriter->>CodeWriter: Analyze results
    CodeWriter->>CodeWriter: Refine approach if needed
    CodeWriter->>User: Provide final answer
    deactivate CodeWriter
```

Sources:
- [openai_server/autogen_2agent_backend.py:177-224]()
- [openai_server/autogen_utils.py:53-68]()
- [openai_server/agent_prompting.py:13-199]()

### Multi-Agent System

The multi-agent system expands on the two-agent concept by incorporating more specialized agents in a group chat configuration:

1. **Main Group Chat Manager**: Coordinates the overall conversation and agent selection
2. **Chat Agent**: Specializes in natural language responses without code generation
3. **Code Group Chat Manager**: Manages a subgroup containing:
   - Code Writer Agent: Generates code
   - Code Executor Agent: Executes code safely
4. **Human Proxy Agent**: Represents the user in the group chat

This configuration is suitable for more complex tasks that may require a mix of coding and non-coding responses.

```mermaid
sequenceDiagram
    participant User
    participant HumanProxy as "Human Proxy Agent"
    participant MainGCM as "Main Group Chat Manager"
    participant ChatAgent as "Chat Agent"
    participant CodeGCM as "Code Group Chat Manager"
    participant CodeWriter as "Code Writer Agent"
    participant CodeExecutor as "Code Executor Agent"
    
    User->>HumanProxy: Submit Query
    HumanProxy->>MainGCM: Forward Query
    
    MainGCM->>MainGCM: Select appropriate agent
    
    alt Task requires code
        MainGCM->>CodeGCM: Forward task
        CodeGCM->>CodeWriter: Request code
        CodeWriter->>CodeExecutor: Generate code block
        CodeExecutor->>CodeWriter: Return execution results
        CodeWriter->>CodeGCM: Provide solution
        CodeGCM->>MainGCM: Return solution
    else Task is general knowledge
        MainGCM->>ChatAgent: Forward task
        ChatAgent->>MainGCM: Provide response
    end
    
    MainGCM->>HumanProxy: Return solution
    HumanProxy->>User: Final response
```

Sources:
- [openai_server/autogen_multi_agent_backend.py:76-149]()
- [openai_server/autogen_agents.py:5-209]()

## Code Execution Environment

The code execution environment is a critical component of the agent system, providing secure execution of generated code. The `H2OLocalCommandLineCodeExecutor` class extends AutoGen's `LocalCommandLineCodeExecutor` with additional security features.

### Security Features

The code execution environment includes multiple layers of security:

1. **Code Sanitization**: Prevents execution of dangerous operations such as:
   - File deletion or modification
   - System command execution
   - Network access control
   - Environment variable access
   - Package installation restrictions

2. **Output Guardrails**: Prevents sensitive information from being returned:
   - Scans for API keys and credentials
   - Checks for environment variable values
   - Filters out potentially sensitive outputs

3. **Resource Limits**:
   - Memory usage restrictions
   - Stream length limitations
   - Execution timeout controls
   - Tool usage frequency limits

```mermaid
flowchart TD
    subgraph "Code Execution Flow"
        CodeBlock["Code Block"] --> |"Submit"| Executor["H2OLocalCommandLineCodeExecutor"]
        
        Executor --> CodeSanitize["Code Sanitization"]
        CodeSanitize --> DangerCheck{"Contains\nDangerous\nOperations?"}
        
        DangerCheck -->|"Yes"| RejectCode["Reject Code"]
        DangerCheck -->|"No"| ExecSetup["Setup Execution"]
        
        ExecSetup --> FileCheck["Extract Filename"]
        FileCheck --> CreateFile["Create File"]
        CreateFile --> RunCode["Execute Code"]
        
        RunCode --> OutputCheck["Check Output"]
        OutputCheck --> SensitiveCheck{"Contains\nSensitive\nData?"}
        
        SensitiveCheck -->|"Yes"| FilterOutput["Filter/Block Output"]
        SensitiveCheck -->|"No"| ReturnResults["Return Results"]
    end

    subgraph "Security Patterns"
        RejectCode --- ShellPatterns["Shell Patterns:\n- rm, sudo, chmod\n- curl | bash\n- Command substitution"]
        RejectCode --- PythonPatterns["Python Patterns:\n- os.system, subprocess\n- eval, exec\n- __import__\n- API keys"]
    end
```

Sources:
- [openai_server/autogen_utils.py:53-643]()
- [openai_server/test_autogen_utils.py:9-461]()

## Agent Tools

The agent system provides a variety of tools that expand the capabilities of agents beyond simple code execution. These tools are made available to agents through system prompts and helper functions.

### Available Tools

1. **Image Analysis**: Allows agents to analyze and describe images
2. **Mermaid Diagram Renderer**: Helps agents create diagrams using Mermaid syntax
3. **Image Generation**: Enables creation of images from text descriptions
4. **Web Search**: Provides access to search engines and web content
5. **Document Q&A**: Lets agents query documents provided by users
6. **Audio Transcription**: Transcribes audio files to text
7. **Aider Code Assistant**: Helper for modifying existing codebases

```mermaid
flowchart LR
    subgraph "Tool Integration"
        Agent["Agent"] --> |"Uses"| ToolHelpers["Tool Helpers"]
        
        ToolHelpers --> |"Register"| AskQuestionImage["ask_question_about_image"]
        ToolHelpers --> |"Register"| MermaidRenderer["mermaid_renderer"]
        ToolHelpers --> |"Register"| ImageGen["image_generation"]
        ToolHelpers --> |"Register"| WebSearch["web_search"]
        ToolHelpers --> |"Register"| DocumentQA["ask_question_about_documents"]
        ToolHelpers --> |"Register"| AudioTrans["audio_transcription"]
        ToolHelpers --> |"Register"| AiderCoder["aider_code_generation"]
        
        AskQuestionImage --> |"API Call"| VisionAPI["Vision API"]
        ImageGen --> |"API Call"| GenAPI["Image Generation API"]
        WebSearch --> |"API Call"| SearchAPI["Search API"]
        AudioTrans --> |"API Call"| STTAPI["Speech-to-Text API"]
    end
    
    subgraph "Tool Usage Flow"
        AgentTools["Agent System Prompt"] --> |"Includes"| ToolDocumentation["Tool Documentation"]
        ToolDocumentation --> |"Instructs"| CodeWriter["Code Writer Agent"]
        CodeWriter --> |"Generate"| ToolUsageCode["Tool Usage Code"]
        ToolUsageCode --> |"Execute"| ToolExecution["Tool Execution"]
        ToolExecution --> |"Results"| AgentAnalysis["Agent Analysis"]
    end
```

Sources:
- [openai_server/agent_prompting.py:375-435]()
- [openai_server/agent_tools/driverless_ai_data_science.py:10-660]()
- [openai_server/agent_utils.py:190-408]()

### Tool Configuration and Registration

Tools are registered in the system through helper functions that generate usage instructions based on environment variables and available APIs. The tools are then made available to agents via their system prompts.

```mermaid
sequenceDiagram
    participant AP as "agent_prompting.py"
    participant E as "Environment Variables"
    participant OC as "OpenAI Client"
    participant SP as "System Prompt"
    
    AP->>E: Check for tool-specific env vars
    AP->>OC: Check for available models
    
    alt Vision API Available
        AP->>SP: Add ask_question_about_image helper
    end
    
    alt Image Gen API Available
        AP->>SP: Add image_generation helper
    end
    
    alt Audio API Available
        AP->>SP: Add audio_transcription helper
    end
    
    alt Search API Available
        AP->>SP: Add web_search helper
    end
    
    AP->>SP: Add mermaid_renderer helper
    AP->>SP: Add aider_coder helper
```

Sources:
- [openai_server/agent_prompting.py:375-435]()
- [openai_server/agent_prompting.py:543-563]()

## Agent Prompting System

The agent prompting system is responsible for creating the system messages that guide agent behavior. It's a crucial component that determines how agents interpret and respond to user queries.

### System Prompt Structure

The agent system prompt for the Code Writer Agent is highly structured and includes:

1. **General Instructions**: Basic guidance for the agent
2. **Query Understanding Instructions**: How to interpret user queries
3. **Code Generation Instructions**: Rules for generating code
4. **Task Solving Instructions**: Steps for solving problems
5. **Reasoning Instructions**: Approach for reasoning tasks
6. **Tool Documentation**: How to use available tools

```mermaid
flowchart TD
    subgraph "System Prompt Generation"
        SP["agent_system_prompt()"] --> |"Generate"| SystemMessage["System Message"]
        
        SystemMessage --> QueryUnderstanding["Query Understanding\nInstructions"]
        SystemMessage --> CodeGen["Code Generation\nInstructions"]
        SystemMessage --> TaskSolving["Task Solving\nInstructions"]
        SystemMessage --> Reasoning["Reasoning\nInstructions"]
        SystemMessage --> ToolDocs["Tool Documentation"]
        
        QueryUnderstanding --> CodeDecision["When to use code"]
        CodeGen --> CodeFormat["Code formatting rules"]
        CodeGen --> CodeAvoid["Code patterns to avoid"]
        TaskSolving --> StepByStep["Step-by-step approach"]
        Reasoning --> Verification["Solution verification"]
        ToolDocs --> ToolUsage["Tool usage examples"]
    end
    
    subgraph "Context Preparation"
        CP["get_chat_doc_context()"] --> Context["Document Context"]
        
        Context --> DocumentFiles["Document Files"]
        Context --> Images["Image Files"]
        Context --> ChatHistory["Chat History"]
        
        DocumentFiles --> FilePaths["File Paths"]
        Images --> ImgMetadata["Image Metadata"]
    end
```

Sources:
- [openai_server/agent_prompting.py:13-199]()
- [openai_server/agent_prompting.py:209-372]()

### Agent Behavior Configuration

The agent system can be configured with different accuracy levels that affect tool usage limits and agent behavior:

| Accuracy Level | Description | Tool Usage | Planning |
|---------------|-------------|------------|----------|
| Quick | Fastest results with minimal verification | Severely limited (1 per tool) | Disabled |
| Basic | Basic verification and quality checks | Limited (2-3 per tool) | Disabled |
| Standard | Balanced approach with verification | Reasonable limits (5 per tool) | Model dependent |
| Maximum | Highest quality with thorough verification | Minimal limits (10+ per tool) | Enabled |

Sources:
- [openai_server/autogen_2agent_backend.py:102-137]()

## Agent Interaction with h2oGPT

The agent system integrates with the broader h2oGPT system through the OpenAI-compatible API interface. This enables seamless usage of agents through standard API calls.

```mermaid
sequenceDiagram
    participant C as "Client"
    participant API as "OpenAI-Compatible API"
    participant BE as "Backend"
    participant AB as "Agent Backend"
    participant AS as "Agent System"
    participant FS as "File System"
    
    C->>API: POST /v1/chat/completions
    Note over API: Request with use_agent=true
    
    API->>BE: Process request
    BE->>AB: Forward to agent backend
    
    AB->>AS: Initialize agent system
    AS->>AS: Set up agents
    AS->>AS: Process query
    
    loop Agent Interaction
        AS->>AS: Generate and execute code
        AS->>FS: Save output files
    end
    
    AS->>AB: Return results and files
    AB->>BE: Process files
    
    BE->>API: Format response
    API->>C: Return response with file_ids
```

Sources:
- [openai_server/openai_client.py:451-649]()
- [openai_server/agent_utils.py:190-340]()

## Agent Execution Flow

The complete flow from user query to agent response involves multiple steps across different components:

```mermaid
flowchart TD
    subgraph "User Interaction"
        Query["User Query"] --> OAPI["OpenAI API Request"]
        OAPI --> AgentBackend["Agent Backend"]
    end
    
    subgraph "Agent Setup"
        AgentBackend --> AgentType{"Agent Type?"}
        AgentType -->|"2-Agent"| TwoAgent["run_autogen_2agent()"]
        AgentType -->|"Multi-Agent"| MultiAgent["run_autogen_multi_agent()"]
        
        TwoAgent --> ExecutorSetup["Set up Code Executor"]
        TwoAgent --> SystemPrompt["Generate System Prompt"]
        TwoAgent --> AgentInitialize["Initialize Agents"]
        
        MultiAgent --> MExecutorSetup["Set up Code Executor"]
        MultiAgent --> MSystemPrompt["Generate System Prompt"]
        MultiAgent --> MAgentInitialize["Initialize Agents"]
    end
    
    subgraph "Agent Execution"
        AgentInitialize --> InitiateChat["Initiate Chat"]
        MAgentInitialize --> MInitiateChat["Initiate Group Chat"]
        
        InitiateChat --> AgentInteraction["Agent Interaction Loop"]
        MInitiateChat --> MAgentInteraction["Multi-Agent Interaction"]
        
        AgentInteraction --> Results["Results & Files"]
        MAgentInteraction --> MResults["Results & Files"]
    end
    
    subgraph "Result Processing"
        Results --> ProcessFiles["Process Files"]
        MResults --> MProcessFiles["Process Files"]
        
        ProcessFiles --> FileIDs["Generate File IDs"]
        MProcessFiles --> MFileIDs["Generate File IDs"]
        
        FileIDs --> Response["Format Response"]
        MFileIDs --> MResponse["Format Response"]
    end
    
    Response --> UserOutput["Return to User"]
    MResponse --> UserOutput
```

Sources:
- [openai_server/autogen_2agent_backend.py:13-320]()
- [openai_server/autogen_multi_agent_backend.py:14-210]()
- [openai_server/agent_utils.py:190-340]()

## Security and Guardrails

The h2oGPT agent system implements comprehensive security measures to ensure safe code execution and prevent potential misuse.

### Code Execution Guardrails

The code execution environment uses multiple security layers:

1. **Pattern-Based Sanitization**: Blocks code containing dangerous patterns:
   - Shell commands: `rm`, `sudo`, `chmod`, piping to `bash`, etc.
   - Python functions: `os.system()`, `subprocess`, `eval()`, `exec()`, etc.
   - Network operations: Starting servers, sending emails, etc.
   - Environmental access: Environment variables, system information, etc.

2. **Resource Limits**:
   - Memory usage caps (default: 16GB)
   - Stream length restrictions (default: 4096 characters)
   - Execution timeout limits

3. **Sensitive Data Protection**:
   - Output scanning for API keys and credentials
   - Environment variable value filtering
   - Blocking of protected tokens and identifiers

```mermaid
flowchart TD
    subgraph "Security Layers"
        CodeInput["Code Input"] --> PreCheck["Pre-Execution Checks"]
        PreCheck --> ShellPatterns["Shell Pattern Detection"]
        PreCheck --> PythonPatterns["Python Pattern Detection"]
        PreCheck --> SensitiveTokens["Sensitive Token Detection"]
        
        ShellPatterns --> |"Dangerous Patterns"| Block["Block Execution"]
        PythonPatterns --> |"Dangerous Patterns"| Block
        SensitiveTokens --> |"Sensitive Data"| Block
        
        PreCheck --> |"Safe Code"| Execute["Execute Code"]
        Execute --> OutputCheck["Post-Execution Checks"]
        OutputCheck --> EnvVarCheck["Environment Variable Check"]
        OutputCheck --> APIKeyCheck["API Key Detection"]
        OutputCheck --> SensitiveOutputCheck["Sensitive Output Check"]
        
        EnvVarCheck --> |"Contains Values"| FilterOutput["Filter Output"]
        APIKeyCheck --> |"Contains Keys"| FilterOutput
        SensitiveOutputCheck --> |"Contains Sensitive Data"| FilterOutput
        
        FilterOutput --> SafeOutput["Safe Output"]
        OutputCheck --> |"Safe Output"| SafeOutput
    end
```

Sources:
- [openai_server/autogen_utils.py:120-196]()
- [openai_server/autogen_utils.py:528-642]()
- [openai_server/test_autogen_utils.py:9-461]()

### Tool Usage Controls

The agent system implements controls on tool usage frequency:

1. **Hard Limits**: Maximum number of times a tool can be used
2. **Soft Limits**: Warnings when tool usage exceeds recommended limits
3. **Accuracy Level Controls**: Different limits based on selected accuracy level

Sources:
- [openai_server/autogen_utils.py:436-526]()
- [openai_server/autogen_2agent_backend.py:102-137]()

## Integration with AutoGen Framework

The h2oGPT agent system extends the Microsoft AutoGen framework with custom components and security enhancements.

### Custom Components

The system extends several AutoGen classes:

1. **H2OCodeBlock**: Extends `CodeBlock` with execution control
2. **H2OLocalCommandLineCodeExecutor**: Extends `LocalCommandLineCodeExecutor` with enhanced security
3. **H2OConversableAgent**: Extends `ConversableAgent` with h2oGPT-specific functionality
4. **H2OGroupChatManager**: Extends AutoGen's group chat components

```mermaid
classDiagram
    class CodeBlock {
        +code: str
        +language: str
    }
    
    class LocalCommandLineCodeExecutor {
        +execute_code()
        +sanitize_command()
    }
    
    class ConversableAgent {
        +initiate_chat()
        +send()
        +receive()
    }
    
    class GroupChatManager {
        +initiate_chat()
        +group_chat()
    }
    
    class H2OCodeBlock {
        +code: str
        +language: str
        +execute: bool
    }
    
    class H2OLocalCommandLineCodeExecutor {
        +execute_code()
        +sanitize_command()
        +text_guardrail()
        +output_guardrail()
        +truncate_output()
        +update_agent_tool_usages()
    }
    
    class H2OConversableAgent {
        +initiate_chat()
        +send()
        +receive()
        +h2ogpt_extensions()
    }
    
    class H2OGroupChatManager {
        +initiate_chat()
        +group_chat()
        +h2ogpt_extensions()
    }
    
    CodeBlock <|-- H2OCodeBlock
    LocalCommandLineCodeExecutor <|-- H2OLocalCommandLineCodeExecutor
    ConversableAgent <|-- H2OConversableAgent
    GroupChatManager <|-- H2OGroupChatManager
```

Sources:
- [openai_server/autogen_utils.py:53-68]()
- [openai_server/autogen_utils.py:59-87]()
- [openai_server/autogen_agents.py:5-209]()

## Conclusion

The h2oGPT Agent System provides a flexible, secure framework for executing code and using tools to solve complex tasks. By integrating with the AutoGen framework and adding robust security measures, it enables powerful agent capabilities while maintaining safety and control.

Key strengths of the system include:

1. **Flexibility**: Support for both simple 2-agent and complex multi-agent configurations
2. **Security**: Comprehensive code sanitization and output guardrails
3. **Tool Integration**: Rich set of tools extending agent capabilities
4. **Configuration Options**: Adjustable accuracy levels and behavior settings

The agent system represents a significant enhancement to h2oGPT's capabilities, enabling complex task solving beyond standard LLM chat interfaces.

---

# Page: AutoGen Integration

# AutoGen Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openai_server/agent_prompting.py](openai_server/agent_prompting.py)
- [openai_server/agent_tools/driverless_ai_data_science.py](openai_server/agent_tools/driverless_ai_data_science.py)
- [openai_server/agent_utils.py](openai_server/agent_utils.py)
- [openai_server/autogen_2agent_backend.py](openai_server/autogen_2agent_backend.py)
- [openai_server/autogen_agents.py](openai_server/autogen_agents.py)
- [openai_server/autogen_multi_agent_backend.py](openai_server/autogen_multi_agent_backend.py)
- [openai_server/autogen_utils.py](openai_server/autogen_utils.py)
- [openai_server/openai_client.py](openai_server/openai_client.py)
- [openai_server/test_autogen_utils.py](openai_server/test_autogen_utils.py)
- [openai_server/test_backend_utils.py](openai_server/test_backend_utils.py)
- [reqs_optional/requirements_optional_agents.txt](reqs_optional/requirements_optional_agents.txt)

</details>



This page documents the integration of Microsoft's AutoGen framework within h2oGPT, providing powerful agent capabilities with secure code execution. AutoGen enables h2oGPT to perform complex reasoning tasks, generate and execute code, and use various tools while maintaining security and resource constraints. For information about the secure code execution environment itself, see [Code Execution Environment](#5.2).

## 1. Overview of AutoGen in h2oGPT

h2oGPT integrates [AutoGen](https://github.com/microsoft/autogen), an open-source framework for building LLM applications with agentic capabilities. This integration allows h2oGPT to:

- Generate and execute Python and shell code securely
- Perform complex reasoning with multiple specialized agents
- Access external tools and APIs in a controlled environment
- Support multi-turn agent conversations with feedback loops

The implementation extends AutoGen's core components with additional security features, resource limits, and specialized configurations tailored to h2oGPT's architecture.

Sources: [openai_server/autogen_utils.py:22-37](), [openai_server/autogen_2agent_backend.py:13-43]()

## 2. Architecture

The AutoGen integration in h2oGPT consists of several key components that work together to provide secure and controlled agent capabilities.

```mermaid
graph TD
    subgraph "Client Interfaces"
        API["OpenAI-Compatible API"]
        GradioUI["Gradio Web UI"]
        CLI["Command Line"]
    end

    subgraph "Core h2oGPT System"
        BackendModule["h2oGPT Backend"]
    end

    subgraph "AutoGen Integration"
        AgentConfig["Agent Configuration"]
        AgentSystemPrompt["Agent System Prompts"]
        H2OAgents["H2O Extended Agents"]
        CodeExecutor["H2O Code Executor"]
    end

    subgraph "Security & Control"
        CodeGuardrails["Code Sanitization"]
        OutputGuardrails["Output Filtering"]
        ResourceLimits["Memory & Time Limits"]
        ToolUsageLimits["Tool Usage Limits"]
    end

    subgraph "Agent Types"
        TwoAgentSystem["2-Agent System"]
        MultiAgentSystem["Multi-Agent System"]
    end

    subgraph "Agent Tools"
        WebTools["Web Search & Scraping"]
        ImageTools["Image Generation & Analysis"]
        MermaidRenderer["Mermaid Diagram Renderer"]
        AudioTranscription["Audio Transcription"]
        DataScienceTools["Data Science Tools"]
    end

    API --> BackendModule
    GradioUI --> BackendModule
    CLI --> BackendModule
    BackendModule --> AgentConfig
    
    AgentConfig --> TwoAgentSystem
    AgentConfig --> MultiAgentSystem
    AgentConfig --> AgentSystemPrompt
    
    TwoAgentSystem --> H2OAgents
    MultiAgentSystem --> H2OAgents
    
    H2OAgents --> CodeExecutor
    
    CodeExecutor --> CodeGuardrails
    CodeExecutor --> OutputGuardrails
    CodeExecutor --> ResourceLimits
    CodeExecutor --> ToolUsageLimits
    
    CodeExecutor --> AgentTools
    
    AgentTools --> WebTools
    AgentTools --> ImageTools
    AgentTools --> MermaidRenderer
    AgentTools --> AudioTranscription
    AgentTools --> DataScienceTools
```

### 2.1 Extended AutoGen Components

h2oGPT extends several key AutoGen components to add security features and integrate with the rest of the system:

1. **H2OCodeBlock**: Extends `CodeBlock` with execution controls
2. **H2OLocalCommandLineCodeExecutor**: Extends `LocalCommandLineCodeExecutor` with:
   - Enhanced code sanitization
   - Output guardrails
   - Resource limitations
   - Tool usage tracking and limits
3. **H2OConversableAgent**: Extends AutoGen's `ConversableAgent`
4. **H2OGroupChatManager**: Extends AutoGen's `GroupChatManager`

Sources: [openai_server/autogen_utils.py:53-57](), [openai_server/autogen_utils.py:59-94]()

### 2.2 Agent Configurations

h2oGPT supports two main agent configurations:

1. **2-Agent System**:
   - Code Writer Agent: Generates code to solve tasks
   - Code Executor Agent: Securely executes code and returns results
   - Simple turn-based conversation flow

2. **Multi-Agent System**:
   - Code Writer Agent: Generates code
   - Code Executor Agent: Executes code
   - Chat Agent: Handles general conversation
   - Human Proxy Agent: Simulates user interactions
   - Group Chat Manager: Orchestrates agent interactions

Sources: [openai_server/autogen_2agent_backend.py:13-79](), [openai_server/autogen_multi_agent_backend.py:14-77](), [openai_server/autogen_agents.py:5-209]()

## 3. Security Features

Security is a primary concern in the AutoGen integration, implemented through multiple layers:

```mermaid
graph TD
    subgraph "Code Security"
        CodeSanitization["Code Sanitization"] --> PatternMatching["Dangerous Pattern Detection"]
        CodeSanitization --> CommentsRemoval["Comments/Strings Removal"]
        CodeSanitization --> PathValidation["Path Traversal Prevention"]
    end

    subgraph "Resource Limits"
        MemoryLimit["Memory Usage Limit"]
        TimeLimit["Execution Timeout"]
        StreamLimit["Output Stream Length Limit"]
    end

    subgraph "Output Protection"
        OutputFiltering["Sensitive Info Filtering"]
        APIKeyDetection["API Key Detection"]
        EnvVarProtection["Environment Variable Protection"]
    end

    subgraph "Tool Usage Control"
        HardLimits["Hard Usage Limits"]
        SoftLimits["Soft Usage Limits"]
        ToolTracking["Tool Usage Tracking"]
    end

    Input["User Input/Agent Request"] --> CodeSanitization
    CodeSanitization --> Execution["Code Execution"]
    Execution --> OutputFiltering
    
    ResourceLimits --> Execution
    MemoryLimit --> ResourceLimits
    TimeLimit --> ResourceLimits
    StreamLimit --> ResourceLimits

    ToolTracking --> ToolManagement["Tool Management"]
    HardLimits --> ToolManagement
    SoftLimits --> ToolManagement
    ToolManagement --> Execution
    
    OutputFiltering --> SafeOutput["Safe Output to User"]
```

### 3.1 Code Sanitization

The system performs extensive code sanitization before execution:

- Python code is checked for dangerous operations like:
  - File deletion operations (`os.remove`, `shutil.rmtree`)
  - System or subprocess calls (`os.system`, `subprocess.run`)
  - Dangerous functions (`exec`, `eval`)
  - Network-related operations (SMTP, HTTP servers)
  - System modification (permissions, process management)

- Shell scripts are checked for:
  - File deletion commands (`rm`)
  - System commands (`sudo`, `systemctl`)
  - Network commands
  - Permission modifications (`chmod`, `chown`)
  - Sensitive data exposure

Sources: [openai_server/autogen_utils.py:119-240]()

### 3.2 Output Guardrails

Output from executed code is filtered to prevent:

- API key leakage
- Environment variable exposure
- Sensitive information disclosure

Sources: [openai_server/autogen_utils.py:528-642]()

### 3.3 Resource Limits

The execution environment enforces:

- Memory usage limits (default: 16GB)
- Execution timeouts
- Output stream length limits

Sources: [openai_server/autogen_utils.py:72-84](), [openai_server/autogen_utils.py:361-368]()

## 4. Agent Tools

The AutoGen integration provides access to various tools that agents can use to perform complex tasks:

| Tool | Description | Usage Limits | File |
|------|-------------|--------------|------|
| Web Search | Search for information online | Based on accuracy setting | ask_question_about_documents.py |
| News Search | Query news articles | Based on accuracy setting | news_query.py |
| Image Generation | Create images from text descriptions | Based on accuracy setting | image_generation.py |
| Image Analysis | Analyze and extract information from images | Hard limit (5-10 uses) | ask_question_about_image.py |
| Mermaid Renderer | Create diagrams using Mermaid syntax | Soft limit | mermaid_renderer.py |
| Audio Transcription | Convert audio to text | Soft limit | audio_transcription.py |
| Data Science | Data analysis with DAI | Soft limit | driverless_ai_data_science.py |
| Code Assistant | Multi-file code modification | Soft limit | aider_code_generation.py |

Agents can be configured with different accuracy levels that affect tool usage limits:

- **quick**: Minimal verification, hard limits of 1 per tool
- **basic**: Basic verification, hard limits of 2-3 per tool
- **standard**: Standard verification, soft limits on most tools
- **maximum**: Thorough verification, minimal tool usage restrictions

Sources: [openai_server/agent_prompting.py:13-199](), [openai_server/autogen_2agent_backend.py:106-145](), [openai_server/agent_tools/driverless_ai_data_science.py:10-660]()

## 5. System Integration

The AutoGen integration connects to h2oGPT through the OpenAI-compatible API server, allowing it to be used from various client interfaces.

```mermaid
sequenceDiagram
    participant Client as "Client (UI/API)"
    participant Server as "h2oGPT API Server"
    participant Backend as "AutoGen Backend"
    participant CodeWriter as "Code Writer Agent"
    participant CodeExecutor as "Code Executor Agent"
    participant Tools as "Agent Tools"
    
    Client->>Server: API Request with use_agent=true
    Server->>Backend: Initialize AutoGen system
    Backend->>CodeWriter: Create with system prompt
    Backend->>CodeExecutor: Create with executor config
    
    Backend->>CodeExecutor: Initiate chat with user query
    CodeExecutor->>CodeWriter: Forward query
    
    loop Until completion or max turns
        CodeWriter->>CodeWriter: Generate code
        CodeWriter->>CodeExecutor: Send code
        CodeExecutor->>CodeExecutor: Sanitize code
        CodeExecutor->>Tools: Execute code (if tool used)
        Tools->>CodeExecutor: Return tool result
        CodeExecutor->>CodeWriter: Send execution result
        CodeWriter->>CodeWriter: Analyze result & plan next step
    end
    
    Backend->>Server: Return final response with files
    Server->>Client: API Response with results
```

### 5.1 API Parameters

When using the OpenAI-compatible API, the following parameters control the AutoGen integration:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| use_agent | boolean | Enable AutoGen integration | false |
| agent_type | string | Agent configuration type ("auto", "autogen_2agent", "autogen_multi_agent") | "auto" |
| agent_accuracy | string | Accuracy level ("quick", "basic", "standard", "maximum") | "standard" |
| autogen_timeout | integer | Timeout for agent operations in seconds | 120 |
| autogen_max_turns | integer | Maximum conversation turns | 40 |
| autogen_run_code_in_docker | boolean | Run code in Docker container | false |
| agent_verbose | boolean | Enable verbose logging | false |

Sources: [openai_server/openai_client.py:506-517](), [openai_server/autogen_2agent_backend.py:52-87]()

### 5.2 Execution and File Handling

When AutoGen agents execute code that creates files:

1. Files are created in a temporary working directory
2. Image files are identified and processed
3. Files are made available for download through the API
4. For security, files are guardrailed to ensure they don't contain sensitive information

In streaming mode, the agent conversation is streamed back to the client as it happens, allowing users to see the reasoning process in real-time.

Sources: [openai_server/agent_utils.py:189-341]()

## 6. Using AutoGen Integration

### 6.1 Basic Usage

To use the AutoGen integration through the OpenAI-compatible API:

1. Set `use_agent=true` in your API request
2. Optionally configure additional parameters like `agent_accuracy` and `agent_type`
3. Send your request to the h2oGPT API endpoint
4. Receive streaming responses as the agents work on your task
5. Get the final response with any generated files

### 6.2 Example Use Cases

The AutoGen integration is particularly useful for:

- Data analysis tasks requiring code generation and execution
- Web research with information synthesis
- Multi-step reasoning problems
- File generation and transformation
- Tasks requiring multiple specialized tools

### 6.3 Customization and Extension

The system can be extended with:

- Custom agent tools
- Specialized system prompts
- Adjusted security settings
- Different agent configurations

Sources: [openai_server/agent_prompting.py:209-413](), [openai_server/autogen_utils.py:277-291]()

## 7. Limitations and Considerations

When using the AutoGen integration, be aware of:

- Code execution has resource limits and security constraints
- Internet access is controlled and may be restricted
- Tool usage is limited based on accuracy settings
- Large file operations may be constrained by memory and time limits
- Multi-agent systems require more resources than simpler configurations

The system is designed to balance capability with security, providing powerful agentic features while protecting against potential misuse.

---

# Page: Code Execution Environment

# Code Execution Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openai_server/agent_prompting.py](openai_server/agent_prompting.py)
- [openai_server/agent_utils.py](openai_server/agent_utils.py)
- [openai_server/autogen_2agent_backend.py](openai_server/autogen_2agent_backend.py)
- [openai_server/autogen_agents.py](openai_server/autogen_agents.py)
- [openai_server/autogen_multi_agent_backend.py](openai_server/autogen_multi_agent_backend.py)
- [openai_server/autogen_utils.py](openai_server/autogen_utils.py)
- [openai_server/test_autogen_utils.py](openai_server/test_autogen_utils.py)

</details>



This page documents the secure code execution environment used within h2oGPT's agent system. The environment enables agents to safely execute user-provided code while maintaining appropriate security boundaries. It builds upon the AutoGen framework's code execution capabilities and adds enhanced security measures.

For information about the overall agent system, see [Agent System](#5), and for details on AutoGen integration specifically, see [AutoGen Integration](#5.1).

## Overview

The Code Execution Environment provides a controlled way for executing code generated by AI agents. It implements:

1. Code sanitization to prevent dangerous operations
2. Output guardrails to prevent sensitive information leakage
3. Memory and resource usage limits
4. Tool usage tracking and limitations
5. Standardized code block handling

```mermaid
flowchart TD
    User["User Query"] --> AgentSystem["Agent System"]
    AgentSystem --> CodeGeneration["Code Writing Agent"]
    CodeGeneration --> CodeBlock["Generated Code Block"]
    CodeBlock --> Sanitization["Code Sanitization"]
    Sanitization --> Executor["H2OLocalCommandLineCodeExecutor"]
    Executor --> FileSystem["Local File System"]
    Executor --> StdOutput["Execution Output/Results"]
    StdOutput --> OutputGuardrail["Output Guardrail"]
    OutputGuardrail --> AgentSystem
    
    subgraph "Security Features"
        Sanitization
        OutputGuardrail
        ResourceLimits["Resource Limits"]
    end
    
    Executor --> ResourceLimits
```

Sources: [openai_server/autogen_utils.py:59-85](), [openai_server/autogen_utils.py:528-641](), [openai_server/autogen_utils.py:119-241]()

## Main Components

### H2OCodeBlock

The `H2OCodeBlock` extends AutoGen's `CodeBlock` class with an additional `execute` field that explicitly controls whether a block of code should be executed:

```mermaid
classDiagram
    class CodeBlock {
        +str language
        +str code
    }
    
    class H2OCodeBlock {
        +str language
        +str code
        +bool execute
    }
    
    CodeBlock <|-- H2OCodeBlock
```

Sources: [openai_server/autogen_utils.py:53-57]()

### H2OLocalCommandLineCodeExecutor

The `H2OLocalCommandLineCodeExecutor` is the main executor class responsible for safely executing code. It extends AutoGen's `LocalCommandLineCodeExecutor` with enhanced security features.

```mermaid
classDiagram
    class LocalCommandLineCodeExecutor {
        +timeout: int
        +work_dir: Path
        +execute_code(code_blocks): CommandLineCodeResult
    }
    
    class H2OLocalCommandLineCodeExecutor {
        +autogen_code_restrictions_level: int
        +stream_output: bool
        +agent_tools_usage_hard_limits: Dict
        +agent_tools_usage_soft_limits: Dict
        +agent_tools_usage: Dict
        +max_stream_length: int
        +max_memory_usage: int
        +turns: int
        +sanitize_command(lang, code): None
        +text_guardrail(text): str
    }
    
    LocalCommandLineCodeExecutor <|-- H2OLocalCommandLineCodeExecutor
```

Sources: [openai_server/autogen_utils.py:59-85](), [openai_server/autogen_utils.py:387-478]()

## Security Features

### Code Sanitization

The code execution environment implements strict code sanitization to prevent potentially dangerous operations. Sanitization is performed before code execution and is language-specific (Python and shell script support).

```mermaid
flowchart TD
    CodeBlock["Code Block"] --> CleanCode["Remove Comments & Strings"]
    CleanCode --> PatternMatching["Pattern Matching"]
    PatternMatching --> Decision{"Match Found?"}
    Decision -- Yes --> RaiseError["Reject and Raise Error"]
    Decision -- No --> AllowExecution["Allow Execution"]
```

Python sanitization prevents:
- File system operations: `os.remove`, `os.unlink`, `shutil.rmtree`
- Dangerous function calls: `eval`, `exec`, `__import__`
- System access: `os.system`, `subprocess` module
- Network operations: `smtplib`, `http.server`
- Environment access: sensitive environment variables

Shell sanitization prevents:
- Destructive commands: `rm`, `rm -rf`
- Privilege escalation: `sudo`, `su`
- System modification: `chmod`, `chown`
- Service control: `systemctl`, `service`
- Package management: `apt-get`, `yum`

Sources: [openai_server/autogen_utils.py:119-241](), [openai_server/test_autogen_utils.py:10-192]()

### Output Guardrails

The output guardrail system prevents leaking sensitive information in execution output:

1. Checks execution output against a list of environment variables that might contain API keys
2. Filters out sensitive information from the output
3. Raises an error if too many sensitive lines are detected

```mermaid
flowchart TD
    ExecutionOutput["Execution Output"] --> ScanEnvVars["Scan for Env Vars"]
    ScanEnvVars --> Decision{"Sensitive Info?"}
    Decision -- Few Lines --> FilterOutput["Filter Sensitive Lines"]
    Decision -- Many Lines --> RaiseError["Reject Output"]
    Decision -- None --> ReturnOutput["Return Output"]
    FilterOutput --> ReturnOutput
```

Sources: [openai_server/autogen_utils.py:528-641](), [openai_server/test_autogen_utils.py:220-387]()

### Resource Limits

The execution environment implements resource limits to prevent runaway processes:

1. Memory limits: Configurable maximum memory usage (default: 16GB)
2. Stream length limits: Maximum output length (default: 4KB)
3. Timeout: Configurable execution timeout
4. Tool usage limits: Restricts how many times specific agent tools can be used

Sources: [openai_server/autogen_utils.py:74-83](), [openai_server/autogen_utils.py:479-526]()

## Integration with Agent System

### Agent Configuration

The Code Execution Environment is primarily used within the agent system to safely execute code generated by AI agents. The key integration points are:

```mermaid
flowchart TD
    UserQuery["User Query"] --> AgentType{"Agent Type"}
    AgentType -- "2-agent" --> TwoAgentSetup["2-Agent Setup"]
    AgentType -- "multi-agent" --> MultiAgentSetup["Multi-Agent Setup"]
    
    TwoAgentSetup --> CreateExecutor["Create Code Executor"]
    MultiAgentSetup --> CreateExecutor
    CreateExecutor --> ConfigureSecurity["Configure Security"]
    ConfigureSecurity --> CodeWriterAgent["Code Writer Agent"]
    ConfigureSecurity --> CodeExecutorAgent["Code Executor Agent"]
    
    CodeWriterAgent --> GenerateCode["Generate Code"]
    GenerateCode --> CodeExecutorAgent
    CodeExecutorAgent --> ExecuteCode["Execute Code via H2OLocalCommandLineCodeExecutor"]
    ExecuteCode --> ReturnResults["Return Results to User"]
```

Sources: [openai_server/autogen_2agent_backend.py:146-167](), [openai_server/autogen_multi_agent_backend.py:85-93]()

### 2-Agent Setup

In the 2-agent setup:
1. A `code_writer_agent` generates code based on user queries
2. A `code_executor_agent` executes the code using the H2OLocalCommandLineCodeExecutor
3. The agents interact in turns until the task is completed

```mermaid
sequenceDiagram
    participant User
    participant CodeWriterAgent as "code_writer_agent"
    participant CodeExecutorAgent as "code_executor_agent"
    participant Executor as "H2OLocalCommandLineCodeExecutor"
    
    User->>CodeExecutorAgent: Initiate chat with query
    CodeExecutorAgent->>CodeWriterAgent: Forward query
    CodeWriterAgent->>CodeExecutorAgent: Generate code
    CodeExecutorAgent->>Executor: Execute code
    Executor->>CodeExecutorAgent: Return results
    CodeExecutorAgent->>CodeWriterAgent: Share results
    CodeWriterAgent->>CodeExecutorAgent: Refine solution
    
    loop Until task completed
        CodeExecutorAgent->>Executor: Execute refined code
        Executor->>CodeExecutorAgent: Return results
        CodeExecutorAgent->>CodeWriterAgent: Share results
        CodeWriterAgent->>CodeExecutorAgent: Refine solution
    end
    
    CodeExecutorAgent->>User: Return final results
```

Sources: [openai_server/autogen_2agent_backend.py:146-167](), [openai_server/autogen_2agent_backend.py:284-302]()

### Multi-Agent Setup

In the multi-agent setup:
1. A group chat manager coordinates multiple agents
2. A code group chat includes both the code writer and code executor agents
3. A human proxy agent interfaces with the user
4. Additional agents like the chat agent may be involved

```mermaid
flowchart TD
    HumanProxyAgent["human_proxy_agent"] -- "initiates chat" --> MainGroupChatManager["main_group_chat_manager"]
    MainGroupChatManager -- "routes code tasks" --> CodeGroupChatManager["code_group_chat_manager"]
    MainGroupChatManager -- "routes chat tasks" --> ChatAgent["chat_agent"]
    
    CodeGroupChatManager -- "coordinates" --> CodeWriterAgent["code_writer_agent"]
    CodeGroupChatManager -- "coordinates" --> CodeExecutorAgent["code_executor_agent"]
    
    CodeExecutorAgent --> Executor["H2OLocalCommandLineCodeExecutor"]
```

Sources: [openai_server/autogen_multi_agent_backend.py:85-93](), [openai_server/autogen_multi_agent_backend.py:114-135](), [openai_server/autogen_agents.py:103-163]()

## Code Execution Process

The code execution process follows these steps:

1. Code block identification and preparation
2. Extraction of filename from code comments
3. Sanitization of code to prevent dangerous operations
4. File creation in the designated workspace
5. Command preparation based on language
6. Execution with resource limits and stream handling
7. Output guardrail application
8. Result processing and agent notification

```mermaid
flowchart TD
    CodeBlock["Code Block"] --> ExtractFilename["Extract Filename"]
    ExtractFilename --> Sanitization["Code Sanitization"]
    Sanitization --> CreateFile["Create File in Workspace"]
    CreateFile --> PrepareCommand["Prepare Command"]
    PrepareCommand --> Execute["Execute with Limits"]
    Execute --> OutputGuard["Apply Output Guardrail"]
    OutputGuard --> ProcessResult["Process Result"]
    ProcessResult --> ReturnToAgent["Return to Agent"]
    
    subgraph "Resource Controls"
        MemoryLimit["Memory Limit"]
        TimeoutLimit["Timeout Limit"]
        StreamLimit["Stream Length Limit"]
    end
    
    Execute --> MemoryLimit
    Execute --> TimeoutLimit
    Execute --> StreamLimit
```

Sources: [openai_server/autogen_utils.py:242-270](), [openai_server/autogen_utils.py:272-385]()

## Code Block Handling

The executor identifies code blocks with specific execution markers:

1. Uses `# execution: true` comments to identify blocks that should be executed
2. Limits execution to one code block per agent turn
3. Identifies filenames using patterns like `# filename: example.py`
4. Handles both Python and shell script execution

```mermaid
flowchart TD
    Prompt["LLM Generates Response"] --> ParseCodeBlocks["Parse Code Blocks"]
    ParseCodeBlocks --> CheckMarkers["Check for Execution Markers"]
    CheckMarkers --> Decision{"Has '# execution: true'?"}
    Decision -- Yes --> DecisionMulti{"Multiple executable blocks?"}
    Decision -- No --> Skip["Skip Execution"]
    DecisionMulti -- Yes --> LimitToOne["Limit to First Block"]
    DecisionMulti -- No --> Extract["Extract Filename"]
    LimitToOne --> Extract
    Extract --> ValidFilename{"Valid Filename?"}
    ValidFilename -- Yes --> ExecuteBlock["Execute Block"]
    ValidFilename -- No --> GenericFilename["Generate Generic Filename"]
    GenericFilename --> ExecuteBlock
    ExecuteBlock --> ReturnResult["Return Result"]
    Skip --> ReturnResult
```

Sources: [openai_server/autogen_utils.py:399-443](), [openai_server/autogen_utils.py:242-270]()

## Tool Usage Tracking

The executor tracks agent tool usage and enforces limits:

1. Detects tool usage in code blocks
2. Updates usage counters for each tool
3. Enforces soft and hard limits based on agent configuration
4. Adds warnings or errors to the output when limits are approached or exceeded

```mermaid
flowchart TD
    CodeBlock["Code Block"] --> ExtractTool["Extract Agent Tool"]
    ExtractTool --> UpdateCounter["Update Usage Counter"]
    UpdateCounter --> CheckLimit{"Exceeds Limit?"}
    CheckLimit -- "Soft Limit" --> AddWarning["Add Warning Note"]
    CheckLimit -- "Hard Limit" --> AddError["Add Error Note"]
    CheckLimit -- "No Limit" --> ContinueExecution["Continue Execution"]
    AddWarning --> ContinueExecution
    AddError --> ContinueExecution
```

Sources: [openai_server/autogen_utils.py:479-526](), [openai_server/agent_utils.py:390-407]()

## Configuration Options

The Code Execution Environment is highly configurable through parameters passed when creating an executor instance:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| timeout | Maximum execution time in seconds | 60 |
| work_dir | Directory for code files | Path(".") |
| autogen_code_restrictions_level | Security level (0-2, higher is stricter) | 2 |
| stream_output | Whether to stream output during execution | True |
| agent_tools_usage_hard_limits | Hard limits for tool usage | {} |
| agent_tools_usage_soft_limits | Soft limits for tool usage | {} |
| max_stream_length | Maximum output stream length | 4096 |
| max_memory_usage | Maximum memory usage in bytes | 16GB |
| agent_system_site_packages | Whether to use system site packages | True |

The security level (`autogen_code_restrictions_level`) controls the strictness of code sanitization:
- Level 0: No sanitization
- Level 1: Basic AutoGen sanitization
- Level 2: Full h2oGPT sanitization (recommended)

Sources: [openai_server/autogen_utils.py:59-84](), [openai_server/autogen_2agent_backend.py:58-78](), [openai_server/autogen_2agent_backend.py:146-167]()

## Implementation Integration

The code execution environment is instantiated differently based on the agent configuration:

```mermaid
flowchart TD
    AgentAccuracy["Agent Accuracy Setting"] --> ToolLimits["Tool Usage Limits"]
    DockerSetting["Docker Setting"] --> ExecutorType{"Use Docker?"}
    ExecutorType -- Yes --> DockerExecutor["Docker Executor"]
    ExecutorType -- No --> LocalExecutor["Local Executor"]
    
    ToolLimits --> ExecutorConfig["Executor Configuration"]
    SitePackages["System Site Packages"] --> ExecutorConfig
    SecurityLevel["Code Restrictions Level"] --> ExecutorConfig
    
    ExecutorConfig --> DockerExecutor
    ExecutorConfig --> LocalExecutor
    
    DockerExecutor --> AgentSetup["Agent Setup"]
    LocalExecutor --> AgentSetup
```

The `agent_accuracy` parameter controls tool usage limits and affects execution behavior:
- `quick`: Minimal verification, strict tool limits (1 per tool)
- `basic`: Basic verification, moderate tool limits (2-3 per tool)
- `standard`: Normal verification, reasonable tool limits (~5 per tool)
- `maximum`: Maximum verification, minimal tool limits

Sources: [openai_server/autogen_2agent_backend.py:103-137](), [openai_server/autogen_2agent_backend.py:146-167]()

## Error Handling

The code execution environment implements robust error handling:

1. Sanitization errors are returned to the agent for correction
2. Output guardrail violations are returned as errors
3. Execution errors (timeouts, runtime errors) are captured and returned to the agent
4. Error messages are sanitized to prevent information leakage

These features ensure that even when errors occur, the system remains secure and provides meaningful feedback to the agent.

Sources: [openai_server/autogen_utils.py:459-470](), [openai_server/autogen_utils.py:370-379]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [ci/jenkinsfile](ci/jenkinsfile)
- [docker_build_script_ubuntu.sh](docker_build_script_ubuntu.sh)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [helm/h2ogpt-chart/.helmignore](helm/h2ogpt-chart/.helmignore)
- [helm/h2ogpt-chart/Chart.yaml](helm/h2ogpt-chart/Chart.yaml)
- [helm/h2ogpt-chart/templates/_helpers.tpl](helm/h2ogpt-chart/templates/_helpers.tpl)
- [helm/h2ogpt-chart/templates/config-map.yaml](helm/h2ogpt-chart/templates/config-map.yaml)
- [helm/h2ogpt-chart/templates/deployment.yaml](helm/h2ogpt-chart/templates/deployment.yaml)
- [helm/h2ogpt-chart/templates/service.yaml](helm/h2ogpt-chart/templates/service.yaml)
- [helm/h2ogpt-chart/values.yaml](helm/h2ogpt-chart/values.yaml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)
- [tests/test_manual_test.py](tests/test_manual_test.py)
- [version.txt](version.txt)

</details>



This page outlines the various ways to deploy h2oGPT, covering local installations, Docker deployments, Kubernetes configurations, and integrations with inference servers. For information about model-specific details, see [LLM Integration](#3), and for development setup, see [Installation](#1.1).

## Overview of Deployment Options

h2oGPT supports multiple deployment options to meet various requirements from personal use to production environments. Each approach offers different tradeoffs in terms of simplicity, scalability, and resource utilization.

### Deployment Methods Summary

| Deployment Method | Use Case | Complexity | Scalability | Resource Isolation |
|-------------------|----------|------------|-------------|-------------------|
| Local Python | Development, personal use | Low | Limited | None |
| Docker | Individual deployments, testing | Medium | Good | High |
| Kubernetes/Helm | Production environments | High | Excellent | High |
| Inference Server + Client | Distributed workloads | Medium | Excellent | High |

## Local Deployment

The simplest way to deploy h2oGPT is by running it directly on your local machine using Python. This method is ideal for development, testing, or personal use.

```mermaid
flowchart TD
    subgraph "Local Deployment"
        User["User"] --> |"python generate.py"| H2OGPT["h2oGPT Application"]
        H2OGPT --> |"Loads models locally"| Models["Local Models"]
        H2OGPT --> |"Serves UI"| UI["Gradio Web UI \n(http://localhost:7860)"]
        H2OGPT --> |"Optional API"| API["OpenAI-compatible API \n(http://localhost:5000)"]
    end
```

Basic local deployment command:

```bash
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

For document Q&A functionality:

```bash
python generate.py --base_model=h2oai/h2ogpt-4096-llama2-7b-chat --langchain_mode=UserData --user_path=user_path
```

Sources: [docs/README_GPU.md:1-30](), [docs/README_CPU.md:1-45]()

## Docker Deployment

Docker provides a containerized environment that ensures consistent deployment across different systems. h2oGPT offers official Docker images that include all necessary dependencies.

### Docker Architecture

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        direction LR
        User["User"] --> |"HTTP requests"| Container["Docker Container"]
        
        subgraph Container["h2oGPT Docker Container"]
            GradioServer["Gradio Server\n(port 7860)"]
            OpenAIServer["OpenAI API Server\n(port 5000)"]
            FunctionServer["Function Server\n(port 5002)"]
            AgentServer["Agent Server\n(port 5004)"]
            H2OGPT["h2oGPT Application"]
            
            H2OGPT --> GradioServer
            H2OGPT --> OpenAIServer
            H2OGPT --> FunctionServer
            H2OGPT --> AgentServer
        end
        
        Container --> |"Optional mount"| UserPath["User Documents\n(~/user_path)"]
        Container --> |"Optional mount"| HFCache["HuggingFace Cache\n(~/.cache/huggingface)"]
        Container --> |"Optional mount"| SaveDir["Save Directory\n(~/save)"]
    end
```

### Docker Setup on Linux

For Ubuntu and other Linux distributions:

1. Install Docker and NVIDIA Container Toolkit (for GPU support):
```bash
# Install Docker
sudo apt update
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -
sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu focal stable"
sudo apt install -y docker-ce
sudo usermod -aG docker $USER

# Install NVIDIA Container Toolkit
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

2. Verify the installation:
```bash
sudo docker run --rm --runtime=nvidia --gpus all ubuntu nvidia-smi
```

Sources: [docs/setup_docker_linux.sh:1-63](), [docs/README_DOCKER.md:1-39]()

### Running h2oGPT with Docker

Basic Docker run command:

```bash
mkdir -p ~/.cache/huggingface/hub/ ~/save ~/user_path
docker run \
    --gpus all \
    --runtime=nvidia \
    --shm-size=2g \
    -p 7860:7860 \
    -p 5000:5000 \
    --rm --init \
    -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub \
    -v "${HOME}"/save:/workspace/save \
    -v "${HOME}"/user_path:/workspace/user_path \
    gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 /workspace/generate.py \
    --base_model=HuggingFaceH4/zephyr-7b-beta \
    --use_safetensors=True \
    --prompt_type=zephyr \
    --save_dir='/workspace/save/' \
    --user_path=/workspace/user_path \
    --langchain_mode="LLM" \
    --langchain_modes="['UserData', 'LLM']" \
    --score_model=None
```

For offline deployment:

```bash
export TRANSFORMERS_OFFLINE=1
export HF_HUB_OFFLINE=1
docker run --gpus all \
    --runtime=nvidia \
    --shm-size=2g \
    -e TRANSFORMERS_OFFLINE=$TRANSFORMERS_OFFLINE \
    -e HF_HUB_OFFLINE=$HF_HUB_OFFLINE \
    ... (remaining options)
```

Sources: [docs/README_DOCKER.md:89-204]()

### Building Custom Docker Images

You can build a custom Docker image if you need specific configurations:

```bash
touch build_info.txt
docker build -t h2ogpt .
```

Sources: [Dockerfile:1-47](), [docker_build_script_ubuntu.sh:1-154](), [docs/README_DOCKER.md:61-88]()

## Kubernetes Deployment with Helm

For production deployments, h2oGPT provides Helm charts for Kubernetes orchestration. This approach offers scalability, high availability, and resource management.

### Kubernetes Architecture

```mermaid
flowchart TD
    subgraph "Kubernetes Deployment"
        User["User"] -->|"Access"| IngressOrService["Ingress/Service"]
        
        IngressOrService -->|"Routes to"| H2OGPTPod["h2oGPT Pod"]
        
        subgraph "h2oGPT Pod"
            H2OGPTContainer["h2oGPT Container"]
            
            subgraph "Optional Inference Containers"
                direction LR
                VLLMContainer["vLLM Container"]
                TGIContainer["TGI Container"]
                LMDeployContainer["LMDeploy Container"]
            end
            
            H2OGPTContainer --> |"Local or Internal"| VLLMContainer
            H2OGPTContainer --> |"Local or Internal"| TGIContainer
            H2OGPTContainer --> |"Local or Internal"| LMDeployContainer
        end
        
        H2OGPTPod -->|"Uses"| PVC["Persistent Volume Claim\n(models, cache)"]
        
        subgraph "External Inference"
            direction LR
            ExternalLLM["External LLM Service"]
            OpenAIAPI["OpenAI API"]
            AzureOpenAI["Azure OpenAI"]
        end
        
        H2OGPTContainer -->|"Optional"| ExternalLLM
        H2OGPTContainer -->|"Optional"| OpenAIAPI
        H2OGPTContainer -->|"Optional"| AzureOpenAI
    end
```

### Helm Chart Configuration

The h2oGPT Helm chart supports multiple deployment configurations:

1. Standalone h2oGPT
2. h2oGPT with internal inference servers (vLLM, TGI, or LMDeploy)
3. h2oGPT with external inference endpoints

Key components in the Helm chart:

- **Deployment**: Defines the h2oGPT pod and containers
- **Services**: Exposes ports for web UI, OpenAI API, function server, and agent server
- **ConfigMap**: Contains configuration for h2oGPT and inference servers
- **PersistentVolumeClaim**: For model storage and cache

Example deployment using Helm:

```bash
helm install h2ogpt ./helm/h2ogpt-chart \
  --set h2ogpt.image.tag=0.2.1 \
  --set h2ogpt.overrideConfig.base_model=HuggingFaceH4/zephyr-7b-beta \
  --set h2ogpt.overrideConfig.prompt_type=zephyr
```

### Stack Deployment Option

The Helm chart supports a "stack" deployment option that places both h2oGPT and vLLM in the same pod:

```yaml
h2ogpt:
  enabled: true
  stack:
    enabled: true
vllm:
  enabled: true
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:1-358](), [helm/h2ogpt-chart/values.yaml:1-296](), [helm/h2ogpt-chart/templates/service.yaml:1-98](), [helm/h2ogpt-chart/Chart.yaml:1-25]()

## Inference Server Integration

h2oGPT can be deployed as a client that connects to various inference servers, allowing for distributed architectures where LLM inference is handled by specialized servers.

### Inference Server Architecture

```mermaid
flowchart LR
    subgraph "Client-Server Deployment"
        direction TB
        User["User"] -->|"Interacts with"| H2OGPTClient["h2oGPT Client"]
        
        subgraph "Inference Options"
            direction TB
            VLLM["vLLM Server"]
            TGI["Text Generation Inference"]
            OpenAIEndpoint["OpenAI API"]
            AzureOpenAI["Azure OpenAI"]
            OLLaMa["oLLaMa Server"]
            GradioEndpoint["Gradio Inference Server"]
            Anthropic["Anthropic Claude API"]
            MistralAI["Mistral AI API"]
            GoogleAPI["Google API"]
        end
        
        H2OGPTClient -->|"inference_server parameter"| VLLM
        H2OGPTClient -->|"inference_server parameter"| TGI
        H2OGPTClient -->|"inference_server parameter"| OpenAIEndpoint
        H2OGPTClient -->|"inference_server parameter"| AzureOpenAI
        H2OGPTClient -->|"inference_server parameter"| OLLaMa
        H2OGPTClient -->|"inference_server parameter"| GradioEndpoint
        H2OGPTClient -->|"inference_server parameter"| Anthropic
        H2OGPTClient -->|"inference_server parameter"| MistralAI
        H2OGPTClient -->|"inference_server parameter"| GoogleAPI
    end
```

### Supported Inference Servers

| Server Type | Connection String Format | Example |
|-------------|------------------------|---------|
| vLLM | `vllm:host:port` | `vllm:127.0.0.1:5000` |
| vLLM Chat API | `vllm_chat:url` | `vllm_chat:https://vllm.h2o.ai:5000/v1` |
| Text Generation Inference | `http://host:port` | `http://127.0.0.1:8080` |
| OpenAI | `openai_chat` | `openai_chat` |
| Azure OpenAI | `openai_azure_chat:deployment:endpoint:None:apikey` | `openai_azure_chat:deployment:endpoint.openai.azure.com/:None:apikey` |
| Anthropic | `anthropic` | `anthropic` |
| Google | `google` | `google` |
| MistralAI | `mistralai` | `mistralai` |
| Groq | `groq` | `groq` |
| oLLaMa | `vllm_chat:http://localhost:11434/v1/` | `vllm_chat:http://localhost:11434/v1/` |
| Gradio | URL to Gradio server | `https://gradio.h2o.ai` |

Sources: [docs/FAQ.md:381-407](), [docs/README_InferenceServers.md:1-417]()

### Using Inference Servers

To run h2oGPT with an external inference server:

```bash
python generate.py --inference_server="vllm:localhost:5000" --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

For an example with oLLaMa:

```bash
python generate.py --base_model=mistral:v0.3 --inference_server=vllm_chat:http://localhost:11434/v1/ --prompt_type=openai_chat --max_seq_len=8094
```

For OpenAI compatible services:

```bash
python generate.py --inference_server="openai_chat" --base_model=gpt-3.5-turbo
```

Sources: [docs/README_InferenceServers.md:30-100](), [docs/FAQ.md:367-379]()

## Running an OpenAI-Compatible API Server

h2oGPT can serve as an OpenAI-compatible API server that other applications can connect to.

```mermaid
flowchart TD
    subgraph "OpenAI-Compatible Server"
        ExternalClients["External Clients\n(OpenAI API Clients)"] -->|"REST API Calls"| H2OAPIServer["h2oGPT OpenAI API Server\n(port 5000)"]
        
        H2OAPIServer -->|"Uses"| H2OGPT["h2oGPT Instance"]
        
        H2OGPT -->|"Optional"| InferenceServer["Inference Server\n(vLLM, TGI, etc)"]
        
        InferenceServer -->|"Response"| H2OGPT
        H2OGPT -->|"Response"| H2OAPIServer
        H2OAPIServer -->|"Response"| ExternalClients
    end
```

To run h2oGPT as an OpenAI-compatible server:

```bash
python generate.py --openai_server=True --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

To use multiple workers for parallel processing:

```bash
python generate.py --openai_server=True --openai_workers=2 --base_model=h2oai/h2ogpt-4096-llama2-7b-chat
```

This allows applications designed for OpenAI's API to use h2oGPT as a drop-in replacement.

Sources: [docs/FAQ.md:12-29](), [docs/README_InferenceServers.md:219-260]()

## Parallel and Isolated Deployment

h2oGPT supports running multiple isolated instances for better resource utilization and parallel processing.

### Parallel OpenAI Proxy Servers

```bash
python generate.py --openai_server=True --openai_workers=2 ...
```

### Parallel Ingestion Servers

```bash
python generate.py --function_server=True --function_server_workers=2 ...
```

Sources: [docs/FAQ.md:12-29]()

## Multi-Node Production Deployment Example

Below is a real-world example of how h2oGPT is deployed at gpt.h2o.ai:

```mermaid
flowchart TD
    subgraph "Production Deployment"
        Client["User/Client"] -->|"HTTPS"| NginxProxy["Nginx Proxy"]
        NginxProxy -->|"Forwards to"| Ngrok["Ngrok Service"]
        Ngrok -->|"Tunnels to"| H2OGPT["h2oGPT Gradio Server"]
        
        subgraph "Model Servers"
            VLLM_70B["vLLM Server\n(LLaMa-2-70B on 4xA100)"]
            VLLM_Mixtral["vLLM Server\n(Mixtral-8x7B)"]
            VLLM_Zephyr["vLLM Server\n(Zephyr-7B)"]
            VLLM_Mistral["vLLM Server\n(Mistral-7B)"]
            VLLM_CodeLLaMa["vLLM Server\n(CodeLLaMa-34B)"]
            VLLM_Capybara["vLLM Server\n(Capybara-34B)"]
            VLLM_Danube["vLLM Server\n(Danube-1.8B)"]
            VLLM_Gemma["vLLM Server\n(Gemma-7B)"]
            LLaVA["LLaVA Vision Model"]
        end
        
        H2OGPT -->|"model_lock"| VLLM_70B
        H2OGPT -->|"model_lock"| VLLM_Mixtral
        H2OGPT -->|"model_lock"| VLLM_Zephyr
        H2OGPT -->|"model_lock"| VLLM_Mistral
        H2OGPT -->|"model_lock"| VLLM_CodeLLaMa
        H2OGPT -->|"model_lock"| VLLM_Capybara
        H2OGPT -->|"model_lock"| VLLM_Danube
        H2OGPT -->|"model_lock"| VLLM_Gemma
        H2OGPT -->|"model_lock"| LLaVA
        
        subgraph "Auxiliary Services"
            direction LR
            ASTE["ASR Service"]
            TTS["TTS Service"]
            Caption["Caption Service"]
            DocTR["DocTR Service"]
            Embedding["Embedding Service"]
        end
        
        H2OGPT --> ASTE
        H2OGPT --> TTS
        H2OGPT --> Caption
        H2OGPT --> DocTR
        H2OGPT --> Embedding
    end
```

This setup includes:
- Multiple vLLM/TGI servers for different models
- Distributed GPUs across multiple machines
- Nginx proxy with Ngrok for public access
- Authentication and API key management
- Specialized services for ASR, TTS, captioning, etc.

Sources: [docs/FAQ.md:408-603]()

## Integration with Open Web UI

h2oGPT can be integrated with Open Web UI for an alternative user interface:

```bash
# Run h2oGPT with OpenAI server
python generate.py --save_dir=savegpt3internal --base_model=meta-llama/Meta-Llama-3-8B-Instruct --score_model=None --enable_tts=True --enable_stt=True --enable_image=True

# Run Open Web UI with h2oGPT as backend
docker run -d -p 3000:8080 \
-e WEBUI_NAME='h2oGPT' \
-e OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
-e OPENAI_API_KEY=$api_key \
... (additional configuration) \
--network host --name open-webui --restart always ghcr.io/open-webui/open-webui:main
```

Sources: [docs/FAQ.md:30-176]()

## Deployment Options Comparison

| Feature | Local | Docker | Kubernetes | Inference Server + Client |
|---------|-------|--------|------------|---------------------------|
| Ease of setup | High | Medium | Low | Medium |
| Resource isolation | None | High | High | High |
| Scalability | Limited | Medium | High | High |
| GPU utilization | Single system | Single system | Multiple nodes | Multiple nodes |
| Multi-model support | Limited by resources | Limited by resources | High | High |
| Production readiness | Low | Medium | High | High |
| Development speed | Fast | Medium | Slow | Medium |
| Typical use case | Development, testing | Single server deployment | Cloud deployment | Distributed model serving |

## Troubleshooting

Common deployment issues and solutions:

1. **Loading forever in UI**: Clear browser cache if you see 404 errors in the console
2. **Docker GPU access issues**: Verify NVIDIA Container Toolkit installation and proper permissions
3. **vLLM driver requirements**: vLLM >= 0.5.0 requires CUDA >= 12.4, or use `vllm/vllm-openai:v0.4.2`
4. **Out of memory errors**: Adjust batch sizes, max_tokens, or other parameters in the server configuration
5. **Connection issues**: Ensure proper network configuration, especially when running in distributed mode

Sources: [docs/FAQ.md:177-196](), [docs/README_InferenceServers.md:3-9]()

## Testing Deployments

To test your deployment:

1. **For vLLM/TGI servers**:
   ```bash
   curl http://localhost:5000/v1/completions \
       -H "Content-Type: application/json" \
       -d '{
       "model": "h2oai/h2ogpt-4096-llama2-7b-chat",
       "prompt": "San Francisco is a",
       "max_tokens": 7,
       "temperature": 0
       }'
   ```

2. **For OpenAI-compatible API**:
   ```python
   import os
   from openai import OpenAI
   base_url = 'http://localhost:5000/v1'
   client_args = dict(base_url=base_url, api_key='my_api_key')
   openai_client = OpenAI(**client_args)
   
   messages = [{'role': 'user', 'content': 'Who are you?'}]
   client_kwargs = dict(model='h2oai/h2ogpt-4096-llama2-70b-chat', max_tokens=200, stream=False, messages=messages)
   responses = openai_client.chat.completions.create(**client_kwargs)
   print(responses.choices[0].message.content)
   ```

Sources: [docs/README_InferenceServers.md:341-376](), [docs/README_InferenceServers.md:226-249](), [tests/test_inference_servers.py:1-188]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [ci/jenkinsfile](ci/jenkinsfile)
- [docker_build_script_ubuntu.sh](docker_build_script_ubuntu.sh)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)
- [tests/test_manual_test.py](tests/test_manual_test.py)
- [version.txt](version.txt)

</details>



This page covers how to deploy h2oGPT using Docker containers across various hardware configurations and deployment scenarios. Docker provides a consistent and isolated environment for running h2oGPT without having to install dependencies directly on your host system. For information about Kubernetes-based deployments, see [Kubernetes Deployment](#6.2).

## Docker Architecture Overview

```mermaid
graph TD
    subgraph "Docker Images"
        BaseImage["nvidia/cuda:12.1.1-cudnn8-devel-ubuntu20.04"]
        H2OImage["h2ogpt Docker Image"]
        VLLMImage["vLLM Server Image"]
        TGIImage["Text Generation Inference Image"]
    end
    
    subgraph "Container Components"
        PythonEnv["Python 3.10 Environment"]
        CUDALib["CUDA Libraries"]
        H2ODeps["h2oGPT Dependencies"]
        H2OCode["h2oGPT Application Code"]
    end
    
    subgraph "Runtime Configuration"
        VolumeMounts["Volume Mounts"]
        Ports["Exposed Ports"]
        GPUAccess["GPU Access"]
        EnvVars["Environment Variables"]
    end
    
    BaseImage -->|"Base for"| H2OImage
    H2OImage --> PythonEnv
    H2OImage --> CUDALib
    H2OImage --> H2ODeps
    H2OImage --> H2OCode
    
    H2OImage -->|"Configures"| VolumeMounts
    H2OImage -->|"Configures"| Ports
    H2OImage -->|"Optional"| GPUAccess
    H2OImage -->|"Configures"| EnvVars
```

Sources: [Dockerfile:1-46](), [docker_build_script_ubuntu.sh:1-154]()

## Prebuilt Docker Images

h2oGPT provides prebuilt Docker images available through Google Container Registry (GCR). These images come with all necessary dependencies pre-installed and are ready for immediate use.

```mermaid
flowchart TD
    User([User]) -->|"1. Pull image"| DockerHub["Google Container Registry (GCR)"]
    DockerHub -->|"2. Download"| Image["h2ogpt Docker image"]
    Image -->|"3. Run container"| Container["Running h2oGPT container"]
    User -->|"4. Connect to UI/API"| Container
    Container -->|"Access"| LocalFiles["Local volumes"]
    Container -->|"Optional"| GPUHardware["GPU hardware"]
```

### Getting the Docker Image

The official h2oGPT Docker images are hosted on Google Container Registry:

```bash
docker pull gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1
```

Sources: [docs/README_DOCKER.md:52-58](), [Makefile:2-6]()

## Hardware Requirements

h2oGPT supports both CPU-only and GPU-enabled deployments:

| Deployment Type | Benefits | Limitations |
|----------------|----------|-------------|
| CPU-only | Works on any system | Slower inference |
| Single GPU | Good performance for most models | Limited by single GPU memory |
| Multi-GPU | Required for large models | More complex setup |

Sources: [docs/README_DOCKER.md:7-9](), [docs/README_GPU.md:1-5]()

## Docker Setup Prerequisites

### Linux NVIDIA GPU Setup

To use h2oGPT with NVIDIA GPUs on Linux, you need to install Docker and NVIDIA Container Toolkit:

```bash
# Install Docker
sudo apt update
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -
sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu focal stable"
sudo apt install -y docker-ce
sudo usermod -aG docker $USER

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID) \
  && curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg \
  && curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
    sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
    sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit-base
sudo apt install -y nvidia-container-runtime
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker

# Test GPU access in Docker
sudo docker run --rm --runtime=nvidia --gpus all ubuntu nvidia-smi
```

Sources: [docs/setup_docker_linux.sh:1-63](), [docs/README_DOCKER.md:32-49]()

## Running h2oGPT with Docker

### Basic Usage (CPU or GPU)

This example shows how to run h2oGPT with the Zephyr 7B Beta model on GPU:

```bash
mkdir -p ~/.cache/huggingface/hub/
mkdir -p ~/save
mkdir -p ~/user_path
export GRADIO_SERVER_PORT=7860
docker run \
       --gpus all \
       --runtime=nvidia \
       --shm-size=2g \
       -p $GRADIO_SERVER_PORT:$GRADIO_SERVER_PORT \
       --rm --init \
       -v /etc/passwd:/etc/passwd:ro \
       -v /etc/group:/etc/group:ro \
       -u `id -u`:`id -g` \
       -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub \
       -v "${HOME}"/save:/workspace/save \
       -v "${HOME}"/user_path:/workspace/user_path \
       gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 /workspace/generate.py \
          --base_model=HuggingFaceH4/zephyr-7b-beta \
          --use_safetensors=True \
          --prompt_type=zephyr \
          --save_dir='/workspace/save/' \
          --use_gpu_id=False \
          --user_path=/workspace/user_path \
          --langchain_mode="LLM" \
          --langchain_modes="['UserData', 'LLM']"
```

For CPU-only deployment, simply remove the `--gpus all` and `--runtime=nvidia` flags.

Sources: [docs/README_DOCKER.md:91-146](), [docs/README_CPU.md:1-46]()

### Volume Mounts Explained

h2oGPT Docker deployments typically use several important volume mounts:

| Mount Path | Purpose |
|------------|---------|
| `~/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub` | Cache for Hugging Face models |
| `~/save:/workspace/save` | Persistent storage for model states and chat history |
| `~/user_path:/workspace/user_path` | Directory for user documents for document Q&A |
| `~/db_dir_UserData:/workspace/db_dir_UserData` | Vector database storage |
| `~/h2ogpt_auth:/workspace/h2ogpt_auth` | Authentication configuration |

Sources: [docs/README_DOCKER.md:97-127](), [tests/test_inference_servers.py:323-343]()

## Authentication and API Keys

To set up authentication with API keys:

```bash
mkdir -p ~/h2ogpt_auth
echo '["key1","key2"]' > ~/h2ogpt_auth/h2ogpt_api_keys.json
```

Then add these parameters to your Docker run command:

```bash
--auth_filename='/workspace/h2ogpt_auth/auth.db' \
--h2ogpt_api_keys='/workspace/h2ogpt_auth/h2ogpt_api_keys.json' \
--auth='/workspace/h2ogpt_auth/h2ogpt_api_keys.json' \
```

Sources: [docs/README_DOCKER.md:104-146](), [docs/FAQ.md:34]()

## Offline Deployment

For offline deployments where internet access is restricted:

```bash
export TRANSFORMERS_OFFLINE=1
export HF_HUB_OFFLINE=1
docker run --gpus all \
--runtime=nvidia \
--shm-size=2g \
-e TRANSFORMERS_OFFLINE=$TRANSFORMERS_OFFLINE \
-e HF_HUB_OFFLINE=$HF_HUB_OFFLINE \
-e HF_HOME="/workspace/.cache/huggingface/" \
-p $GRADIO_SERVER_PORT:$GRADIO_SERVER_PORT \
--rm --init \
--network host \
-v /etc/passwd:/etc/passwd:ro \
-v /etc/group:/etc/group:ro \
-u `id -u`:`id -g` \
-v "${HOME}"/.cache/huggingface/:/workspace/.cache/huggingface \
-v "${HOME}"/.cache/torch/:/workspace/.cache/torch \
-v "${HOME}"/.cache/transformers/:/workspace/.cache/transformers \
-v "${HOME}"/save:/workspace/save \
-v "${HOME}"/user_path:/workspace/user_path \
-v "${HOME}"/db_dir_UserData:/workspace/db_dir_UserData \
gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 \
/workspace/generate.py \
--base_model=mistralai/Mistral-7B-Instruct-v0.2 \
--use_safetensors=False \
--prompt_type=mistral \
--save_dir='/workspace/save/' \
--use_gpu_id=False \
--langchain_mode="LLM" \
--langchain_modes="['UserData', 'MyData', 'LLM']" \
--gradio_offline_level=2
```

Sources: [docs/README_DOCKER.md:155-204]()

## Advanced Deployment Options

### Running h2oGPT with vLLM

vLLM is a high-performance inference server. This setup involves running two Docker containers:

1. **vLLM server** - Handles model inference
2. **h2oGPT frontend** - Provides the user interface and document processing

```mermaid
flowchart LR
    subgraph "vLLM Server Container"
        VLLMServer["vLLM OpenAI-compatible API"]
        ModelWeights["LLM Model Weights"]
    end
    
    subgraph "h2oGPT Container"
        H2OGPT["h2oGPT Application"]
        Gradio["Gradio UI"]
        LangChain["LangChain Document Processing"]
    end
    
    User([User]) -->|"Interacts with"| Gradio
    Gradio -->|"Sends queries"| H2OGPT
    H2OGPT -->|"Document processing"| LangChain
    H2OGPT -->|"LLM inference request"| VLLMServer
    VLLMServer -->|"Loads"| ModelWeights
    VLLMServer -->|"Returns text generation"| H2OGPT
    H2OGPT -->|"Returns results"| Gradio
```

First, start the vLLM server:

```bash
mkdir -p $HOME/.cache/huggingface/hub
mkdir -p $HOME/.cache/huggingface/modules/
mkdir -p $HOME/.triton/cache/
mkdir -p $HOME/.config/vllm
docker run \
    --runtime=nvidia \
    --gpus '"device=0,1"' \
    --shm-size=10.24gb \
    -p 5000:5000 \
    --rm --init \
    -e NCCL_IGNORE_DISABLED_P2P=1 \
    -e HUGGING_FACE_HUB_TOKEN=$HUGGING_FACE_HUB_TOKEN \
    -e VLLM_NO_USAGE_STATS=1 \
    -e VLLM_NCCL_SO_PATH=/usr/local/lib/python3.10/dist-packages/nvidia/nccl/lib/libnccl.so.2 \
    -e DO_NOT_TRACK=1 \
    -e NUMBA_CACHE_DIR=/tmp/ \
    -v /etc/passwd:/etc/passwd:ro \
    -v /etc/group:/etc/group:ro \
    -u `id -u`:`id -g` \
    -v "${HOME}"/.cache:$HOME/.cache/ -v "${HOME}"/.config:$HOME/.config/   -v "${HOME}"/.triton:$HOME/.triton/  \
    --network host \
    vllm/vllm-openai:latest \
        --port=5000 \
        --host=0.0.0.0 \
        --model=h2oai/h2ogpt-4096-llama2-7b-chat \
        --tokenizer=hf-internal-testing/llama-tokenizer \
        --tensor-parallel-size=2 \
        --seed 1234 \
        --trust-remote-code \
        --download-dir=/workspace/.cache/huggingface/hub
```

Then run the h2oGPT container with the inference server parameter:

```bash
docker run \
    --gpus all \
    --runtime=nvidia \
    --shm-size=2g \
    -p 7860:7860 \
    --rm --init \
    -v /etc/passwd:/etc/passwd:ro \
    -v /etc/group:/etc/group:ro \
    -u `id -u`:`id -g` \
    -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub \
    -v "${HOME}"/save:/workspace/save \
    -v "${HOME}"/user_path:/workspace/user_path \
    gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 /workspace/generate.py \
        --base_model=h2oai/h2ogpt-4096-llama2-7b-chat \
        --inference_server="vllm:0.0.0.0:5000"
```

Sources: [docs/README_DOCKER.md:216-316](), [docs/README_InferenceServers.md:225-390]()

### Running h2oGPT with Text Generation Inference (TGI)

Similar to vLLM, TGI is a high-performance inference server. Run TGI first:

```bash
export MODEL=h2oai/h2ogpt-4096-llama2-7b-chat
docker run -d --gpus '"device=0"' \
       --shm-size 1g \
       --network host \
       -p 6112:80 \
       -v $HOME/.cache/huggingface/hub/:/data ghcr.io/huggingface/text-generation-inference:0.9.3 \
       --model-id $MODEL \
       --max-input-length 4096 \
       --max-total-tokens 8192 \
       --max-stop-sequences 6
```

Then run h2oGPT:

```bash
docker run \
    --gpus all \
    --runtime=nvidia \
    --shm-size=2g \
    -p 7860:7860 \
    --rm --init \
    -v /etc/passwd:/etc/passwd:ro \
    -v /etc/group:/etc/group:ro \
    -u `id -u`:`id -g` \
    -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub \
    -v "${HOME}"/save:/workspace/save \
    -v "${HOME}"/user_path:/workspace/user_path \
    gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1 /workspace/generate.py \
        --base_model=h2oai/h2ogpt-4096-llama2-7b-chat \
        --inference_server=http://localhost:6112
```

Sources: [docs/README_DOCKER.md:393-442](), [docs/README_InferenceServers.md:29-140]()

## Building a Custom Docker Image

You can build your own Docker image with customizations:

```bash
# Check out the repository
git clone https://github.com/h2oai/h2ogpt.git
cd h2ogpt

# Modify docker_build_script_ubuntu.sh if needed (e.g., for Metal on MAC)
# For Metal M1/M2 modify:
# export CMAKE_ARGS="-DLLAMA_METAL=on"

# Build the image
touch build_info.txt
docker build -t h2ogpt .
```

Then use your custom image by replacing `gcr.io/vorvan/h2oai/h2ogpt-runtime:0.2.1` with `h2ogpt:latest` in any docker run command.

Sources: [Dockerfile:1-46](), [docker_build_script_ubuntu.sh:1-154](), [docs/README_DOCKER.md:62-86](), [Makefile:54-91]()

## Troubleshooting

### vLLM Driver Requirements

vLLM >= 0.5.0 requires CUDA >= 12.4 driver. If you encounter this error:

```
nvidia-container-cli: requirement error: unsatisfied condition: cuda>=12.4, please update your driver to a newer version, or use an earlier cuda container: unknown.
```

Use an earlier vLLM version like `vllm/vllm-openai:v0.4.2`.

Sources: [docs/FAQ.md:1-10]()

### Docker Setup Issues

If Docker fails to start or access GPUs:
1. Ensure user is in the docker group: `sudo usermod -aG docker $USER`
2. Run `newgrp docker` or log out and back in
3. Check NVIDIA driver installation: `nvidia-smi`
4. Test GPU access in Docker: `docker run --rm --runtime=nvidia --gpus all ubuntu nvidia-smi`

Sources: [docs/setup_docker_linux.sh:1-63](), [docs/README_DOCKER.md:32-49]()

### Memory Issues

If running into memory issues with Docker:
1. Increase shared memory: `--shm-size=10g`
2. For llama.cpp models add: `--llamacpp_dict="{'use_mlock':False,'n_batch':256}"`
3. Reduce context length: `--max_seq_len=512`

Sources: [docs/README_DOCKER.md:216-254](), [docs/README_CPU.md:26-27]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [ci/jenkinsfile](ci/jenkinsfile)
- [docker_build_script_ubuntu.sh](docker_build_script_ubuntu.sh)
- [helm/h2ogpt-chart/.helmignore](helm/h2ogpt-chart/.helmignore)
- [helm/h2ogpt-chart/Chart.yaml](helm/h2ogpt-chart/Chart.yaml)
- [helm/h2ogpt-chart/templates/_helpers.tpl](helm/h2ogpt-chart/templates/_helpers.tpl)
- [helm/h2ogpt-chart/templates/config-map.yaml](helm/h2ogpt-chart/templates/config-map.yaml)
- [helm/h2ogpt-chart/templates/deployment.yaml](helm/h2ogpt-chart/templates/deployment.yaml)
- [helm/h2ogpt-chart/templates/service.yaml](helm/h2ogpt-chart/templates/service.yaml)
- [helm/h2ogpt-chart/values.yaml](helm/h2ogpt-chart/values.yaml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_manual_test.py](tests/test_manual_test.py)
- [version.txt](version.txt)

</details>



This page documents how to deploy h2oGPT on Kubernetes clusters using Helm charts. It covers the architecture, deployment options, configuration, and resource management for running h2oGPT in production Kubernetes environments. For Docker-based deployment, see [Docker Deployment](#6.1).

## Deployment Architecture Overview

h2oGPT's Kubernetes deployment supports multiple configurations, including standalone deployments and distributed setups with separate inference servers. The architecture uses Helm charts to create the necessary Kubernetes resources including deployments, services, persistent volume claims, and configuration maps.

```mermaid
flowchart TB
    subgraph "Kubernetes Cluster"
        subgraph "h2oGPT Pod"
            h2ogpt["h2oGPT Web UI & API"]
        end

        subgraph "Inference Server"
            inf["vLLM / TGI / LMDeploy"]
        end

        h2ogpt <--> inf

        subgraph "Storage"
            pvc1["h2oGPT PVC\n(Cache & Documents)"]
            pvc2["Inference Server PVC\n(Models)"]
        end

        h2ogpt --> pvc1
        inf --> pvc2
    end

    subgraph "External Services"
        ext_llm["External LLMs\n(OpenAI, Azure, etc.)"]
    end

    h2ogpt <-.-> ext_llm
    
    User((User)) --> h2ogpt
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:1-356](), [helm/h2ogpt-chart/values.yaml:1-60]()

## Deployment Options

h2oGPT on Kubernetes offers multiple deployment configurations to meet various requirements:

1. **Standalone h2oGPT**: Runs only the h2oGPT service without separate inference servers
2. **h2oGPT with inference server**: Deploys h2oGPT with a separate inference server pod (vLLM, TGI, or LMDeploy)
3. **Stack deployment**: Runs h2oGPT and vLLM in the same pod (enabled with `h2ogpt.stack.enabled: true`)
4. **External LLM configuration**: Uses external API-based LLMs instead of running local models

```mermaid
flowchart TD
    deploy["h2oGPT Kubernetes\nDeployment Options"]
    
    deploy --> standalone["Standalone h2oGPT\n(No separate inference)"]
    deploy --> separate["h2oGPT + Separate\nInference Server"]
    deploy --> stack["Stack Deployment\n(h2oGPT + vLLM in same pod)"]
    deploy --> external["h2oGPT with\nExternal LLMs"]
    
    separate --> vllm_sep["vLLM\nOpenAI-compatible API"]
    separate --> tgi_sep["Text Generation\nInference (TGI)"]
    separate --> lm_sep["LMDeploy"]
    
    external --> openai["OpenAI API"]
    external --> azure["Azure OpenAI"]
    external --> replicate["Replicate API"]
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:1-9](), [helm/h2ogpt-chart/values.yaml:5-49]()

## Prerequisites

Before deploying h2oGPT on Kubernetes, ensure you have:

1. A Kubernetes cluster with sufficient resources (CPU, RAM, and optionally GPU)
2. Helm 3.x installed
3. `kubectl` configured to access your cluster
4. Storage provisioner for persistent volumes (if not using ephemeral storage)
5. NVIDIA device plugin (for GPU support)

## Installation

### Basic Installation

To deploy h2oGPT with default settings:

```bash
# Add the repository (optional if using local chart)
helm repo add h2ogpt https://h2oai.github.io/h2ogpt-helm/
helm repo update

# Install with basic configuration
helm install h2ogpt h2ogpt/h2ogpt-chart
```

### Installation with Custom Values

For a customized deployment, create a `values.yaml` file with your configuration and install:

```bash
helm install h2ogpt h2ogpt/h2ogpt-chart -f your-values.yaml
```

Sources: [helm/h2ogpt-chart/Chart.yaml:1-25]()

## Deployment Configuration

The h2oGPT Helm chart provides extensive configuration options through the values file. Here are the key configuration areas:

### Main Component Configuration

| Component | Purpose | Configuration Section |
|-----------|---------|----------------------|
| h2oGPT | Web UI and API | `h2ogpt` |
| vLLM | High-performance inference server | `vllm` |
| TGI | Text Generation Inference server | `tgi` |
| LMDeploy | Alternative inference server | `lmdeploy` |

```mermaid
flowchart TB
    subgraph "h2ogpt.enabled: true"
        h2ogpt_pod["h2oGPT Pod"]
    end

    subgraph "vllm.enabled: true"
        vllm_pod["vLLM Pod"]
    end

    subgraph "tgi.enabled: true"
        tgi_pod["TGI Pod"]
    end

    subgraph "lmdeploy.enabled: true"
        lm_pod["LMDeploy Pod"]
    end

    h2ogpt_pod <--> vllm_pod
    h2ogpt_pod <--> tgi_pod
    h2ogpt_pod <--> lm_pod

    note["Note: Only one inference server\ncan be enabled at a time"]
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:1-9](), [helm/h2ogpt-chart/values.yaml:5-287]()

### Enabling Components

The main components can be enabled or disabled in your values file:

```yaml
h2ogpt:
  enabled: true  # Enable h2oGPT deployment

vllm:
  enabled: true  # Enable vLLM inference server

tgi:
  enabled: false  # Disable TGI

lmdeploy:
  enabled: false  # Disable LMDeploy
```

Note: Only one inference server (vLLM, TGI, or LMDeploy) can be enabled at a time. Enabling multiple will result in deployment failure.

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:1-9](), [helm/h2ogpt-chart/values.yaml:5-15](), [helm/h2ogpt-chart/values.yaml:138-182](), [helm/h2ogpt-chart/values.yaml:250-287]()

### Stack Deployment Configuration

To run h2oGPT and vLLM in the same pod (stack deployment):

```yaml
h2ogpt:
  enabled: true
  stack:
    enabled: true

vllm:
  enabled: true  # Must be enabled for stack deployment
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:10-14](), [helm/h2ogpt-chart/values.yaml:5-9]()

### External LLM Configuration

To use external LLMs instead of running local models:

```yaml
h2ogpt:
  externalLLM:
    enabled: true
    secret: "my-llm-credentials"  # Secret containing API keys
    
    # Enable specific external LLM provider
    openAI:
      enabled: true
    openAIAzure:
      enabled: false
    replicate:
      enabled: false
      
    # Lock to specific model
    modelLock: ["gpt-4", "gpt-3.5-turbo"]
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:264-295](), [helm/h2ogpt-chart/values.yaml:35-48]()

## Storage Configuration

Each component can be configured with persistent or ephemeral storage:

```yaml
h2ogpt:
  storage:
    size: 128Gi
    class: "standard"  # StorageClass name
    useEphemeral: false  # Set to true for ephemeral storage

vllm:
  storage:
    size: 512Gi
    class: "standard"
    useEphemeral: false
```

When `useEphemeral` is set to `true`, the pod uses ephemeral storage that doesn't persist across restarts. For production deployments, it's recommended to use persistent storage (set `useEphemeral` to `false`).

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:318-348](), [helm/h2ogpt-chart/templates/deployment.yaml:360-374](), [helm/h2ogpt-chart/values.yaml:30-33](), [helm/h2ogpt-chart/values.yaml:197-200]()

## Resource Management

Configure CPU and memory resources for each component:

```yaml
h2ogpt:
  resources:
    requests:
      cpu: 2
      memory: 8Gi
    limits:
      cpu: 4
      memory: 16Gi

vllm:
  resources:
    requests:
      cpu: 4
      memory: 16Gi
      nvidia.com/gpu: 1
    limits:
      cpu: 8
      memory: 32Gi
      nvidia.com/gpu: 1
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:238-239](), [helm/h2ogpt-chart/templates/deployment.yaml:666-667](), [helm/h2ogpt-chart/values.yaml:128-131](), [helm/h2ogpt-chart/values.yaml:240-245]()

## Node Selection and Affinity

To schedule pods on specific nodes:

```yaml
h2ogpt:
  nodeSelector:
    cloud.google.com/gke-nodepool: cpu-pool

vllm:
  nodeSelector:
    cloud.google.com/gke-nodepool: gpu-pool
```

Pod affinity can also be configured to control scheduling:

```yaml
h2ogpt:
  podAffinity:
    hostname: true  # Anti-affinity based on hostname
    zone: true      # Prefer different zones
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:46-53](), [helm/h2ogpt-chart/templates/deployment.yaml:56-81](), [helm/h2ogpt-chart/values.yaml:25-28](), [helm/h2ogpt-chart/values.yaml:190-193]()

## Service Configuration

The h2oGPT Helm chart creates multiple services to expose different ports:

```mermaid
flowchart LR
    subgraph "Kubernetes Services"
        web["h2ogpt-web Service\nPort: 80 → 7860"]
        gpt["h2ogpt Service\nPort: 8888 → 8888"]
        vllm["h2ogpt-vllm-inference\nPort: 5000 → 5000"]
    end

    web --> h2ogpt_pod["h2oGPT Pod"]
    gpt --> h2ogpt_pod
    vllm --> vllm_pod["vLLM Pod"]

    external_user["External User"] --> web
    external_api["External API Client"] --> web
    
    subgraph "Service Ports"
        direction TB
        web_ports["Web UI: 80\nOpenAI API: 5000\nFunction API: 5002\nAgents API: 5004"]
    end
```

Configure service types and ports:

```yaml
h2ogpt:
  service:
    type: NodePort  # or ClusterIP, LoadBalancer
    webPort: 80
    openaiPort: 5000
    functionPort: 5002
    agentsPort: 5004
    gptPort: 8888
```

Sources: [helm/h2ogpt-chart/templates/service.yaml:1-48](), [helm/h2ogpt-chart/values.yaml:101-107]()

## Model Configuration

Configure the models to use with vLLM or other inference servers:

```yaml
vllm:
  containerArgs:
    - "--model"
    - "h2oai/h2ogpt-4096-llama2-7b-chat"
    - "--tokenizer"
    - "hf-internal-testing/llama-tokenizer"
    - "--tensor-parallel-size"
    - "2"
    - "--seed"
    - "1234"
    - "--trust-remote-code"
```

For h2oGPT configuration, use the `overrideConfig` section:

```yaml
h2ogpt:
  overrideConfig:
    base_model: "h2oai/h2ogpt-4096-llama2-7b-chat"
    use_safetensors: True
    prompt_type: "llama2"
    # Additional configuration options...
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:105-108](), [helm/h2ogpt-chart/templates/deployment.yaml:242-263](), [helm/h2ogpt-chart/values.yaml:58-96](), [helm/h2ogpt-chart/values.yaml:204-213]()

## Environment Variables

Set additional environment variables for any component:

```yaml
h2ogpt:
  env:
    CUDA_VISIBLE_DEVICES: "0"
    OMP_NUM_THREADS: "4"

vllm:
  env:
    VLLM_NO_USAGE_STATS: "1"
    DO_NOT_TRACK: "1"
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:260-263](), [helm/h2ogpt-chart/templates/deployment.yaml:672-677](), [helm/h2ogpt-chart/values.yaml:132](), [helm/h2ogpt-chart/values.yaml:236-238]()

## Advanced Configuration

### Security Context

Configure security contexts for pods and containers:

```yaml
h2ogpt:
  podSecurityContext:
    runAsNonRoot: true
    runAsUser: 1000
    runAsGroup: 1000
    fsGroup: 1000
  
  securityContext:
    runAsNonRoot: true
    allowPrivilegeEscalation: false
    capabilities:
      drop:
        - ALL
    seccompProfile:
      type: RuntimeDefault
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:54-55](), [helm/h2ogpt-chart/templates/deployment.yaml:150-151](), [helm/h2ogpt-chart/values.yaml:113-126]()

### CA Certificates

Add custom CA certificates:

```yaml
# CA certificates for private repositories or APIs
caCertificates: |
  -----BEGIN CERTIFICATE-----
  MIIDITCCAgmgAwIBAgIUJjw/ftwZ0ZeqrCAaNdJY3JVY3CowDQYJKoZIhvcNAQEL
  ...
  -----END CERTIFICATE-----
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:309-313](), [helm/h2ogpt-chart/templates/config-map.yaml:58-69](), [helm/h2ogpt-chart/values.yaml:295]()

## Troubleshooting

Common issues and their solutions:

1. **Pod fails to start**: Check resource limits and ensure sufficient resources are available on the nodes.

2. **Multiple inference servers enabled**: Only one inference server (vLLM, TGI, or LMDeploy) can be enabled at a time. Check your values file.

3. **Storage issues**: Ensure the specified storage class exists and has sufficient capacity.

4. **Model download fails**: Check internet connectivity from the pod and consider pre-downloading models to persistent storage.

5. **Communication issues between h2oGPT and inference server**: Check services and ensure they are properly configured.

To check logs for any component:

```bash
# Get pod names
kubectl get pods

# Check h2oGPT logs
kubectl logs <h2ogpt-pod-name>

# Check inference server logs
kubectl logs <inference-server-pod-name>
```

Sources: [helm/h2ogpt-chart/templates/deployment.yaml:1-9]()

---

# Page: Model Fine-Tuning

# Model Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blog/README.md](blog/README.md)
- [data/NGSL_1.2_stats.csv.zip](data/NGSL_1.2_stats.csv.zip)
- [docs/FINETUNE.md](docs/FINETUNE.md)
- [docs/README_LangChain.md](docs/README_LangChain.md)
- [finetune.py](finetune.py)

</details>



This document explains how to fine-tune language models with h2oGPT. Fine-tuning allows you to adapt pre-trained models to specific tasks, styles, or domains using your own data. For information about deploying pre-trained models, see [Core Architecture](#2) and [LLM Integration](#3).

## What is Fine-Tuning?

Fine-tuning and pre-training serve different purposes in the LLM lifecycle:

- **Pre-training** is the initial training of a model on massive datasets (typically TBs) to learn language patterns. This requires significant computational resources (weeks/months on multiple GPUs) and primarily addresses underfitting.

- **Fine-tuning** adapts an existing pre-trained model using smaller datasets (typically MBs or GBs) to improve performance on specific tasks or align with particular interaction styles. This process is much more efficient (hours/days on fewer GPUs) but must carefully manage overfitting.

```mermaid
flowchart TD
    subgraph "Pre-Training Phase"
        direction LR
        RawData["Raw Text Data\n(TBs)"] --> PreTraining["Pre-Training\n(Weeks/Months)"] --> BaseModel["Base Language Model"]
    end
    
    subgraph "Fine-Tuning Phase"
        direction LR
        BaseModel --> FineTuning["Fine-Tuning\n(Hours/Days)"]
        CustomData["Task-Specific Data\n(MBs/GBs)"] --> FineTuning
        Hyperparams["Hyperparameters\n- LoRA settings\n- Learning rate\n- Batch size"] --> FineTuning
        FineTuning --> FineTunedModel["Fine-Tuned Model"]
    end
    
    subgraph "Deployment Phase"
        FineTunedModel --> Inference["Inference"]
        UserPrompt["User Prompt"] --> Inference
        Inference --> Response["Generated Response"]
    end
```

Sources: [docs/FINETUNE.md:6-9](), [finetune.py:30-180]()

## Fine-Tuning Dataset Format

h2oGPT requires specific formats for fine-tuning data to effectively teach the model the desired behavior.

### Input Format Requirements

The fine-tuning dataset must consist of structured examples showing input and expected output. Three common formats are:

1. **Instruction format** (for general tasks):
   ```
   Instruction: <task description>
   Input: <input text>
   Output: <target response>
   ```

2. **Chat format** (for conversational models):
   ```
   <human>: <user message>
   <bot>: <assistant response>
   ```

3. **Prompt-completion pairs** (simpler format):
   ```
   <prompt>
   <completion>
   ```

The dataset format should be consistent with how you plan to use the model after fine-tuning.

```mermaid
flowchart LR
    subgraph "Dataset Preparation"
        direction TB
        RawData["Raw Data"] --> DataCleaning["Data Cleaning"]
        DataCleaning --> Formatting["Formatting"]
        Formatting --> Dataset["Fine-Tuning Dataset"]
    end
    
    subgraph "Dataset Structure"
        direction TB
        Dataset --> Format1["Instruction Format"]
        Dataset --> Format2["Chat Format"]
        Dataset --> Format3["Prompt-Completion"]
    end
    
    subgraph "Generation Function"
        direction TB
        PromptTemplate["Prompt Template"] --> TokenizedPrompt["Tokenized Prompt"]
        Dataset --> PromptTemplate
    end
    
    PromptTemplate -- "Used during" --> FineTuning["Fine-Tuning"]
    PromptTemplate -- "Must match during" --> Inference["Inference"]
```

Sources: [docs/FINETUNE.md:12-50](), [finetune.py:579-637]()

## Creating Fine-Tuning Datasets

h2oGPT provides tools to help create high-quality instruction datasets suitable for fine-tuning.

### High-Quality Dataset Creation

To create a high-quality instruction dataset from open-source data with permissive licenses:

```bash
pytest -s create_data.py::test_download_useful_data_as_parquet
pytest -s create_data.py::test_assemble_and_detox
pytest -s create_data.py::test_chop_by_lengths
pytest -s create_data.py::test_grade
pytest -s create_data.py::test_finalize_to_json
```

This pipeline downloads, cleans, filters, and processes publicly available datasets to create instruction data suitable for fine-tuning.

Sources: [docs/FINETUNE.md:58-68]()

## Fine-Tuning System Architecture

The fine-tuning system in h2oGPT integrates multiple components to enable efficient model adaptation.

```mermaid
flowchart TD
    subgraph "Fine-Tuning Pipeline"
        LoadModel["Load Base Model"] --> PrepareModel["Prepare Model\n(PEFT/LoRA/Quantization)"]
        PrepareModel --> LoadData["Load & Process Data"]
        LoadData --> Setup["Setup Training\nHyperparameters"]
        Setup --> Train["Train Model"]
        Train --> SaveModel["Save Fine-Tuned Model"]
    end
    
    subgraph "Code Components"
        get_loaders["get_loaders()"] -- "Loads model" --> LoadModel
        get_tokenizer["get_tokenizer()"] -- "Loads tokenizer" --> LoadModel
        generatePrompt["generate_prompt()"] -- "Creates prompts" --> LoadData
        tokenize["tokenize()"] -- "Converts to tokens" --> LoadData
        LoraConfig["LoraConfig"] -- "Configures LoRA" --> PrepareModel
        TrainingArgs["TrainingArguments"] -- "Sets training params" --> Setup
        Trainer["Trainer"] -- "Manages training" --> Train
    end
    
    subgraph "Input Parameters"
        baseModel["base_model"] --> LoadModel
        dataPath["data_path"] --> LoadData
        promptType["prompt_type"] --> LoadData
        loraParams["lora_r, lora_alpha"] --> PrepareModel
        batchParams["batch_size, micro_batch_size"] --> Setup
        learningRate["learning_rate"] --> Setup
        trainEpochs["num_epochs"] --> Setup
    end
```

Sources: [finetune.py:30-180](), [finetune.py:187-217](), [finetune.py:219-238](), [finetune.py:520-574]()

## Running Fine-Tuning

To fine-tune a model with h2oGPT, install the required dependencies and run the fine-tuning script with appropriate parameters.

### Install Fine-Tuning Dependencies

```bash
pip install -r reqs_optional/requirements_optional_training.txt
```

### Fine-Tuning Command

Basic fine-tuning command using LoRA (Low-Rank Adaptation) on a single or multi-GPU system:

```bash
export NGPUS=`nvidia-smi -L | wc -l`
torchrun --nproc_per_node=$NGPUS finetune.py \
    --base_model=h2oai/h2ogpt-oasst1-512-20b \
    --data_path=h2oai/h2ogpt-oig-oasst1-instruct-cleaned-v2 \
    --output_dir=h2ogpt_lora_weights
```

### Memory Optimization Options

For GPUs with limited memory, use these options:
- `--train_4bit=True` or `--train_8bit=True`: Enable quantized training
- `--micro_batch_size=1`: Reduce per-device batch size
- `--batch_size=$NGPUS`: Set overall batch size to number of GPUs
- `--cutoff_len=256`: Reduce maximum sequence length

### Key Fine-Tuning Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `base_model` | Pre-trained model to fine-tune | `h2oai/h2ogpt-4096-llama2-7b` |
| `data_path` | Path to dataset (local or HF) | `h2oai/openassistant_oasst1_h2ogpt` |
| `prompt_type` | Format of prompts in dataset | `plain` |
| `output_dir` | Directory to save fine-tuned model | Auto-generated |
| `batch_size` | Total batch size across all GPUs | `128` |
| `micro_batch_size` | Batch size per GPU | `4` |
| `num_epochs` | Number of training epochs | `1` |
| `learning_rate` | Learning rate | `3e-4` |
| `lora_r` | LoRA rank parameter | `8` |
| `lora_alpha` | LoRA alpha parameter | `16` |
| `cutoff_len` | Maximum sequence length | `512` |

Sources: [docs/FINETUNE.md:72-96](), [finetune.py:30-105](), [finetune.py:641-675]()

## Fine-Tuning Process Flow

The fine-tuning process involves several steps from data preparation to model usage.

```mermaid
sequenceDiagram
    participant User
    participant Data as Data Preparation
    participant FT as Fine-Tuning Script
    participant HF as Hugging Face
    participant Model as LLM Model
    participant Eval as Evaluation
    
    User->>Data: Prepare instruction dataset
    Data->>FT: Submit data path
    
    User->>FT: Configure fine-tuning parameters
    FT->>HF: Request base model
    HF->>FT: Download model weights
    
    FT->>Model: Initialize model for fine-tuning
    FT->>Model: Apply LoRA configuration
    FT->>Model: Prepare for training (quantization if needed)
    
    loop For each batch in dataset
        FT->>Data: Load batch
        Data->>FT: Return formatted examples
        FT->>Model: Forward pass
        Model->>FT: Calculate loss
        FT->>Model: Backward pass & update weights
        
        alt If validation step
            FT->>Eval: Run validation
            Eval->>FT: Return metrics
        end
    end
    
    FT->>Model: Save fine-tuned weights
    User->>Model: Load for inference
```

Sources: [finetune.py:520-575](), [docs/FINETUNE.md:89-96]()

## LoRA Fine-Tuning Architecture

h2oGPT primarily uses LoRA (Low-Rank Adaptation) for efficient fine-tuning, which significantly reduces the number of trainable parameters.

```mermaid
flowchart TD
    subgraph "LoRA Architecture"
        direction TB
        Input["Input"] --> PreTrained["Pre-Trained Weight Matrix\n(Frozen)"]
        Input --> LoRADown["LoRA Down-Projection\n(Trainable)"]
        LoRADown --> LoRAUp["LoRA Up-Projection\n(Trainable)"]
        PreTrained --> Addition["+ Addition"]
        LoRAUp --> Addition
        Addition --> Output["Output"]
    end
    
    subgraph "h2oGPT Implementation"
        LoraConfig["LoraConfig\nr, alpha, target_modules"] --> get_peft_model["get_peft_model()"]
        get_peft_model --> PeftModel["PeftModel"]
        PeftModel -- "Trainable modules" --> Trainer["Trainer"]
    end
    
    subgraph "Memory Benefits"
        FullFT["Full Fine-Tuning\n(All weights)"] -- "vs" --> LoRAFT["LoRA Fine-Tuning\n(~0.1% weights)"]
        LoRAFT --> MemReduction["Memory Reduction\n>10x"]
    end
```

Sources: [finetune.py:219-267](), [docs/FINETUNE.md:6-9]()

## Using Fine-Tuned Models

After fine-tuning, you can use your model for inference with the standard h2oGPT interface.

### Starting a Chatbot with Fine-Tuned Weights

```bash
python generate.py --load_8bit=True --base_model=h2oai/h2ogpt-oasst1-512-20b --lora_weights=h2ogpt_lora_weights --prompt_type=human_bot
```

For machines with less memory, use `--load_4bit=True` instead of `--load_8bit=True`.

### Ensuring Prompt Consistency

For optimal results, use the same prompt format (`--prompt_type`) that was used during fine-tuning. This ensures the model receives inputs in the format it was trained to process.

Sources: [docs/FINETUNE.md:89-96]()

## Multi-GPU Training

h2oGPT supports distributed training across multiple GPUs using PyTorch's distributed training capabilities.

### Single Node Multi-GPU

```bash
WORLD_SIZE=4 CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node=4 finetune.py \
    --base_model='h2oai/h2ogpt-oig-oasst1-512-6_9b' \
    --data_path=data/config.json \
    --prompt_type='dai_faq' \
    --run_id=13 \
    --batch_size=16 \
    --micro_batch_size=4 \
    --num_epochs=100 \
    --val_set_size=0
```

### Multi-Node Training

For larger models, h2oGPT supports training across multiple machines:

```bash
# On first node (master)
NCCL_P2P_LEVEL=LOC WORLD_SIZE=7 CUDA_VISIBLE_DEVICES="0,1,2" torchrun --node_rank 0 \
    --nproc_per_node=3 --master_port=1234 --nnodes=3 --master_addr=10.10.10.2 \
    finetune.py --data_path=merged_data.json --micro_batch_size=1 --batch_size=7

# On second node
NCCL_P2P_LEVEL=LOC WORLD_SIZE=7 CUDA_VISIBLE_DEVICES="0,1" torchrun --node_rank 1 \
    --nproc_per_node=2 --master_port=1234 --nnodes=3 --master_addr=10.10.10.2 \
    finetune.py --data_path=merged_data.json --micro_batch_size=1 --batch_size=7

# On third node
NCCL_P2P_LEVEL=LOC WORLD_SIZE=7 CUDA_VISIBLE_DEVICES="0,1" torchrun --node_rank 2 \
    --nproc_per_node=2 --master_port=1234 --nnodes=3 --master_addr=10.10.10.2 \
    finetune.py --data_path=merged_data.json --micro_batch_size=1 --batch_size=7
```

Sources: [finetune.py:645-666]()

## Monitoring and Evaluation

h2oGPT supports monitoring training progress and evaluating model performance with various tools.

### Logging and Metrics

The fine-tuning script supports:
- TensorBoard for tracking training metrics
- Neptune for experiment tracking
- Standard console logging

Metrics can be computed during evaluation, including:
- BLEU
- ROUGE
- SACREBLEU
- METEOR

```mermaid
flowchart LR
    subgraph "Evaluation System"
        Trainer["Trainer"] --> compute_metrics["compute_metrics()"]
        compute_metrics --> Metrics["Evaluation Metrics"]
        Metrics --> TensorBoard["TensorBoard"]
        Metrics --> Neptune["Neptune"]
        Metrics --> Console["Console Output"]
    end
    
    subgraph "Metric Types"
        Metrics --> BLEU["BLEU Score"]
        Metrics --> ROUGE["ROUGE Score"]
        Metrics --> SACREBLEU["SACREBLEU Score"]
        Metrics --> METEOR["METEOR Score"]
    end
    
    subgraph "Evaluation Settings"
        eval_steps["eval_steps"] --> Trainer
        val_set_size["val_set_size"] --> Trainer
        val_metrics["val_metrics"] --> compute_metrics
    end
```

Sources: [finetune.py:433-511](), [finetune.py:293-307](), [finetune.py:520-575]()

## Best Practices for Fine-Tuning

### Data Quality

- **Data quality** matters more than quantity for fine-tuning
- **Clean and consistent formatting** is essential
- **Diverse examples** help improve generalization
- **Well-structured tasks** lead to better learning

### Hyperparameters

- Start with **smaller learning rates** (1e-4 to 5e-5) for stable training
- For LoRA, begin with **r=8, alpha=16** and adjust if needed
- Set **cutoff_len** to accommodate your typical input/output pairs
- **Batch size** should be maximized within memory constraints

### Process

- **Validate regularly** during training to catch overfitting early
- **Save checkpoints** throughout training 
- **Evaluate** the model on realistic examples similar to intended use
- **Train in stages** for complex tasks, starting with general knowledge and refining with specific examples

Sources: [docs/FINETUNE.md:6-9](), [finetune.py:30-105]()

## Troubleshooting

Common issues and solutions when fine-tuning h2oGPT models:

| Issue | Possible Causes | Solutions |
|-------|-----------------|-----------|
| Out of memory errors | Model too large, batch size too high | Use `--train_4bit=True`, reduce `--micro_batch_size`, enable `--gradient_checkpointing` |
| Poor performance | Learning rate issues, data quality problems | Try different learning rates, improve data quality, increase training time |
| Slow training | Hardware limitations, inefficient settings | Enable mixed precision with `--bf16=True` or `--fp16=True`, use `--group_by_length=True` |
| Overfitting | Too much training, small dataset | Reduce epochs, increase dataset size, add regularization with higher `--lora_dropout` |
| Model doesn't follow instructions | Prompt format mismatch | Ensure `--prompt_type` during training matches inference |
| CUDA errors | Version mismatches, driver issues | Check CUDA versions, update drivers, verify PyTorch compatibility |

Sources: [finetune.py:105-166](), [finetune.py:432-475]()

## Fine-Tuning Code Architecture

The fine-tuning system is implemented primarily in `finetune.py`, with several key components:

```mermaid
classDiagram
    class train {
        +save_code: bool
        +run_id: int
        +base_model: str
        +data_path: str
        +prompt_type: str
        +output_dir: str
        +lora_weights: str
        +batch_size: int
        +micro_batch_size: int
        +...()
        +Run fine-tuning process()
    }
    
    class generate_and_tokenize_prompt {
        +data_point: dict
        +prompt_type: str
        +train_on_inputs: bool
        +add_eos_token: bool
        +cutoff_len: int
        +tokenizer: object
        +Generate full prompt()
        +Tokenize prompt()
        +Apply labels for loss()
    }
    
    class tokenize {
        +prompt: str
        +tokenizer: object
        +cutoff_len: int
        +add_eos_token: bool
        +Convert text to tokens()
    }
    
    class compute_metrics {
        +eval_preds: object
        +Calculate evaluation metrics()
        +Return metrics dict()
    }
    
    train --> generate_and_tokenize_prompt: uses
    generate_and_tokenize_prompt --> tokenize: calls
    train --> compute_metrics: uses for evaluation
```

Sources: [finetune.py:30-575](), [finetune.py:579-637]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)
- [tests/test_perf_benchmarks.py](tests/test_perf_benchmarks.py)

</details>



This page documents how to benchmark and optimize h2oGPT performance across different deployment scenarios. It covers methodologies for measuring throughput, latency, and resource utilization, along with strategies for optimizing performance based on your hardware and use case.

For information about model fine-tuning, see [Model Fine-Tuning](#7). For troubleshooting common issues, see [Troubleshooting](#9).

## Benchmarking Framework

h2oGPT includes a built-in benchmarking framework to evaluate and compare different models, inference backends, and hardware configurations. This framework is primarily implemented in the testing suite and can be used to make data-driven decisions about deployment configurations.

```mermaid
flowchart TD
    subgraph "Benchmarking Process"
        Setup["Setup Environment"] --> ConfigBenchmark["Configure Benchmark Parameters"]
        ConfigBenchmark --> PrepareServer["Prepare Inference Server"]
        PrepareServer --> PrepareModel["Prepare Model"]
        PrepareModel --> RunTask["Run Benchmark Task"]
        RunTask --> MeasurePerf["Measure Performance Metrics"]
        MeasurePerf --> SaveResults["Save Results"]
        SaveResults --> Plot["Generate Reports"]
    end

    subgraph "Parameters"
        BackendType["Backend Type\n(transformers, TGI, vLLM)"]
        ModelSize["Model Size\n(7B, 13B, 70B)"]
        QuantBits["Quantization\n(4, 8, 16 bits)"]
        GPUCount["GPU Count\n(0, 1, 2, 4, 8)"]
    end

    subgraph "Metrics"
        Time["Time to Complete"]
        TokensPerSec["Tokens per Second"]
        MemoryUsage["Memory Usage"]
        InputSize["Input Size (bytes)"]
        OutputSize["Output Size (bytes)"]
    end

    ConfigBenchmark --> BackendType
    ConfigBenchmark --> ModelSize
    ConfigBenchmark --> QuantBits
    ConfigBenchmark --> GPUCount
    MeasurePerf --> Time
    MeasurePerf --> TokensPerSec
    MeasurePerf --> MemoryUsage
    MeasurePerf --> InputSize
    MeasurePerf --> OutputSize
```

The core benchmarking capabilities are implemented in the `test_perf_benchmarks.py` file, which provides a standardized way to test different configurations and compare their performance.

Sources: [tests/test_perf_benchmarks.py:1-275]()

### Running Benchmarks

To run performance benchmarks, use the following command:

```bash
BENCHMARK=1 pytest tests/test_perf_benchmarks.py -xvs
```

This will execute a series of tests across different configurations, measuring performance metrics for tasks like summarization and text generation.

The benchmarking system includes parameters for:

- **Backend**: transformers, text-generation-inference (TGI), vLLM
- **Base model**: Various h2oGPT models including 7B, 13B, and 70B variants
- **Task**: Summarization, generation, or both
- **Quantization**: 4-bit, 8-bit, or 16-bit precision
- **GPU count**: 0 (CPU only), 1, 2, 4, or 8 GPUs

Results are saved to a JSON file (`benchmarks/perf.json`) and can be analyzed using the `test_plot_results()` function, which generates CSV and Markdown reports.

Sources: [tests/test_perf_benchmarks.py:14-275]()

## Performance Factors

Several factors influence h2oGPT performance. Understanding these factors is crucial for optimizing your deployment.

```mermaid
flowchart TD
    subgraph "Performance Factors"
        Hardware["Hardware Configuration"]
        ModelConfig["Model Configuration"]
        ServerConfig["Server Configuration"]
        SystemConfig["System Configuration"]
    end

    Hardware --> GPU["GPU\n- Count\n- Type\n- Memory"]
    Hardware --> CPU["CPU\n- Cores\n- Speed"]
    Hardware --> Memory["System Memory"]

    ModelConfig --> ModelSize["Model Size"]
    ModelConfig --> Quantization["Quantization"]
    ModelConfig --> ContextLength["Context Length"]
    ModelConfig --> BatchSize["Batch Size"]

    ServerConfig --> InferenceServer["Inference Server Type"]
    ServerConfig --> Concurrency["Concurrency Count"]
    ServerConfig --> ShardStrategy["Sharding Strategy"]
    ServerConfig --> CacheConfig["Cache Configuration"]

    SystemConfig --> DockerSettings["Docker Settings"]
    SystemConfig --> ParallelProcessing["Parallel Processing"]
    SystemConfig --> NetworkConfig["Network Configuration"]
    
    subgraph "Code Components"
        TestPerfBenchmarks["tests/test_perf_benchmarks.py"]
        GeneratePy["generate.py"]
        GenPy["src/gen.py"]
        InferenceServers["Inference Servers"]
    end

    TestPerfBenchmarks --- Hardware
    TestPerfBenchmarks --- ModelConfig
    GeneratePy --- ServerConfig
    GenPy --- SystemConfig
    InferenceServers --- ServerConfig
```

Sources: [tests/test_perf_benchmarks.py:1-275](), [docs/README_GPU.md:1-169](), [docs/README_InferenceServers.md:1-433]()

### Hardware Considerations

Hardware is the most significant factor affecting performance. Key considerations include:

1. **GPU Memory**: Larger models require more VRAM. For example:
   - 7B models can run on consumer GPUs (≥16GB VRAM)
   - 13B models typically require ≥24GB VRAM
   - 70B models require multiple GPUs or quantization

2. **GPU Count**: Multi-GPU setups provide linear performance scaling for some operations:
   - Tensor parallelism for large model inference
   - Data parallelism for batch processing

3. **CPU Specifications**: Important for preprocessing, embedding generation, and non-GPU operations:
   - Core count affects concurrent operations
   - CPU-only deployments benefit from modern CPUs with AVX2/AVX512 support

Sources: [docs/README_GPU.md:1-169](), [docs/README_CPU.md:1-46]()

### Model Configuration

The model configuration significantly impacts performance:

1. **Model Size**: Larger models generally provide better quality but lower throughput:
   - 7B models: ~20-40 tokens/second on modern GPUs
   - 13B models: ~10-20 tokens/second
   - 70B models: ~2-5 tokens/second

2. **Quantization**: Reduces memory requirements at some cost to quality:
   - 16-bit (float16): Full precision, highest quality
   - 8-bit: ~2x memory reduction, minimal quality loss
   - 4-bit: ~4x memory reduction, noticeable quality loss

3. **Context Length**: Longer contexts consume more memory and processing time:
   - Standard contexts: 2048-4096 tokens
   - Extended contexts (with RoPE scaling): Up to 16K-32K tokens

4. **Batch Size**: Affects throughput for concurrent requests:
   - Larger batch sizes increase throughput
   - Limited by available GPU memory

Sources: [docs/README_GPU.md:9-169](), [tests/test_perf_benchmarks.py:26-44]()

### Inference Server Selection

Different inference servers offer various performance characteristics:

| Server | Strengths | Limitations | Best For |
|--------|-----------|-------------|----------|
| vLLM | Highest throughput, efficient batching | Limited model support | Production deployments with high throughput needs |
| TGI (Text Gen Inference) | Good balance, sharding support | More complex setup | Multi-GPU deployments of larger models |
| Native Transformers | Simplicity, wide model support | Lower throughput | Development, testing, smaller deployments |
| llama.cpp | CPU support, memory efficient | Lower throughput | CPU-only deployments, edge devices |

Sources: [docs/README_InferenceServers.md:7-201](), [docs/README_InferenceServers.md:217-436]()

## Benchmarking Methods

h2oGPT uses two primary benchmarking methods to evaluate performance across different configurations.

### Document Summarization Benchmark

This benchmark tests the ability to process and summarize documents efficiently:

1. A PDF document is uploaded to the system
2. The document is processed, chunked, and embedded
3. A summarization request is sent to the model
4. Performance metrics are recorded:
   - Total processing time
   - Input document size
   - Output summary size
   - Tokens per second

This benchmark evaluates the end-to-end performance of the document processing pipeline and the model's ability to generate summaries.

Sources: [tests/test_perf_benchmarks.py:148-206]()

### Text Generation Benchmark

This benchmark evaluates raw text generation performance:

1. A simple prompt is sent to the model (e.g., "Write a poem about water")
2. The model generates a response
3. Performance metrics are recorded:
   - Generation time
   - Output size
   - Tokens per second

This benchmark focuses purely on the model's generation capabilities without the overhead of document processing.

Sources: [tests/test_perf_benchmarks.py:208-225]()

## Hardware Scaling Performance

Understanding how performance scales with different hardware configurations is essential for planning deployments.

### GPU Scaling

```mermaid
graph TD
    subgraph "Inference Pipeline"
        direction LR
        Request["Client Request"] --> Preprocessing["Preprocessing\n(Tokenization)"]
        Preprocessing --> ModelInference["Model Inference"]
        ModelInference --> Postprocessing["Postprocessing\n(Detokenization)"]
        Postprocessing --> Response["Client Response"]
    end

    subgraph "GPU Utilization"
        SingleGPU["Single GPU\n- Simple\n- Limited by VRAM"]
        MultiGPU["Multi-GPU\n- Tensor Parallelism\n- Higher throughput"]
        ShardedDeployment["Sharded Deployment\n- For large models\n- Balanced load"]
    end

    ModelInference --- SingleGPU
    ModelInference --- MultiGPU
    ModelInference --- ShardedDeployment
```

Performance observations from testing:

1. **Single GPU vs. Multi-GPU**:
   - For 7B models: Single GPU is often sufficient and provides the best performance/cost ratio
   - For 13B models: 1-2 GPUs provide optimal performance
   - For 70B models: 2-8 GPUs depending on quantization level

2. **Scaling Efficiency**:
   - Near-linear scaling for inference with tensor parallelism
   - Diminishing returns beyond 4-8 GPUs due to communication overhead

Sources: [docs/README_GPU.md:37-126](), [tests/test_perf_benchmarks.py:40-44]()

### CPU vs. GPU Performance

For CPU-only deployments:

1. **llama.cpp models** provide the best CPU performance:
   - Optimized for CPU inference
   - Support for quantization (Q4_0, Q4_1, Q5_0, Q5_1, Q8_0)
   - Performance typically 1-5 tokens/second depending on model size and CPU

2. **Optimizations for CPU**:
   - Reduce `max_seq_len` to minimize memory usage
   - Use the `n_batch` parameter to control batch size
   - Consider disabling `mlock` on systems with limited RAM

Sources: [docs/README_CPU.md:1-46](), [docs/README_GPU.md:154-169]()

## Deployment Performance Optimizations

### Docker Performance

When deploying with Docker, several factors affect performance:

1. **Shared Memory Size**: Set appropriate `--shm-size` value (2-10GB recommended):
   ```bash
   docker run --gpus all --shm-size=10.24gb ...
   ```

2. **GPU Device Selection**: For multi-GPU systems, specify which GPUs to use:
   ```bash
   docker run --gpus '"device=0,1"' ...
   ```

3. **Volume Mapping for Cache**: Map cache directories to avoid redundant downloads:
   ```bash
   -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub
   ```

4. **Network Configuration**: Use `--network host` for better inter-container communication when running multiple containers.

Sources: [docs/README_DOCKER.md:85-338](), [docs/setup_docker_linux.sh:1-63]()

### Inference Server Optimization

Different inference servers have specific optimization strategies:

#### vLLM Optimization

```bash
python -m vllm.entrypoints.openai.api_server \
    --port=5000 \
    --host=0.0.0.0 \
    --model=h2oai/h2ogpt-4096-llama2-70b-chat-4bit \
    --tensor-parallel-size=2 \
    --seed 1234 \
    --trust-remote-code \
    --max-num-batched-tokens 8192 \
    --quantization awq \
    --worker-use-ray \
    --enforce-eager
```

Key parameters:
- `--tensor-parallel-size`: Number of GPUs for tensor parallelism
- `--max-num-batched-tokens`: Controls batch size for throughput
- `--quantization`: Enable quantization (awq)
- `--enforce-eager`: Avoid excess memory from CUDA graphs

Sources: [docs/README_DOCKER.md:219-299](), [docs/README_InferenceServers.md:279-351]()

#### TGI (Text Generation Inference) Optimization

```bash
docker run --gpus '"device=0,1"' \
    --shm-size 1g \
    -p 6112:80 \
    -v $HOME/.cache/huggingface/hub/:/data \
    ghcr.io/huggingface/text-generation-inference:latest \
    --model-id h2oai/h2ogpt-4096-llama2-7b-chat \
    --max-input-length 4096 \
    --max-total-tokens 8192 \
    --max-batch-prefill-tokens 2048 \
    --max-batch-total-tokens 2048 \
    --max-stop-sequences 6
```

Key parameters:
- `--max-input-length`: Maximum context length
- `--max-total-tokens`: Combined input + output tokens
- `--max-batch-prefill-tokens`: Controls token processing batch size
- `--max-batch-total-tokens`: Controls total tokens across batches

Sources: [docs/README_DOCKER.md:393-426](), [docs/README_InferenceServers.md:92-184]()

### Multi-GPU Configuration

For large models like 70B parameters, use tensor parallelism across multiple GPUs:

1. **vLLM with 2 GPUs** (AWQ quantized 70B model):
   ```bash
   python -m vllm.entrypoints.openai.api_server \
       --model=h2oai/h2ogpt-4096-llama2-70b-chat-4bit \
       --tensor-parallel-size=2 \
       --quantization awq
   ```

2. **vLLM with 4 GPUs** (AWQ quantized 70B model on A10G):
   ```bash
   python -m vllm.entrypoints.openai.api_server \
       --model=h2oai/h2ogpt-4096-llama2-70b-chat-4bit \
       --tensor-parallel-size=4 \
       --quantization awq \
       --max-num-seqs 256
   ```

3. **TGI with 4 GPUs** (LLaMA 70B model):
   ```bash
   docker run --gpus '"device=0,1,2,3"' --shm-size 1g \
       ghcr.io/huggingface/text-generation-inference:0.9.3 \
       --model-id meta-llama/Llama-2-70b-chat-hf \
       --max-input-length 4096 \
       --max-total-tokens 8192 \
       --sharded true \
       --num-shard 4
   ```

Sources: [docs/README_DOCKER.md:300-338](), [docs/README_InferenceServers.md:136-142]()

## Parallel and Distributed Inference

h2oGPT supports several strategies for parallel and distributed inference to improve throughput.

### Parallel OpenAI Proxy Servers

For increased throughput via the OpenAI-compatible API:

```bash
python generate.py --openai_server=True --openai_workers=2 ...
```

This launches 2 OpenAI proxy servers using FastAPI workers, with each running as a separate fork. This approach allows FastAPI to handle concurrency and load balancing between workers.

Sources: [docs/FAQ.md:12-21]()

### Parallel Ingestion Servers

For document processing without impacting UI responsiveness:

```bash
python generate.py --function_server=True --function_server_workers=2 ...
```

This launches separate ingestion servers for tasks like ASR, document processing, and image captioning. This keeps the main UI server isolated from resource-intensive ingestion tasks.

Sources: [docs/FAQ.md:22-28]()

### Efficient Document Summarization

For maximum summarization performance with TGI:

```bash
python generate.py --inference_server=http://localhost:6112 --base_model=h2oai/h2ogpt-4096-llama2-13b-chat --num_async=10 --top_k_docs=-1 --detect_user_path_changes_every_query=True
```

This configuration:
- Uses 10 simultaneous streams (`--num_async=10`)
- Processes all document pages/parts (`--top_k_docs=-1`)
- Checks for file changes on each query

This setup can handle summarization of a complete 30-page document in about 2 minutes using LangChain map-reduce.

Sources: [docs/README_InferenceServers.md:191-196]()

## Performance Benchmarking Results

The table below shows sample benchmark results for different model configurations:

| Model | GPUs | Bits | Hardware | Summarize Time (s) | Gen Speed (tokens/s) | Notes |
|-------|------|------|----------|-------------------|---------------------|-------|
| h2ogpt-llama2-7b-chat | 1 | 16 | A100 40GB | 45.3 | 35.6 | TGI backend |
| h2ogpt-llama2-7b-chat | 1 | 8 | A100 40GB | 52.7 | 29.8 | transformers |
| h2ogpt-llama2-7b-chat | 1 | 4 | A100 40GB | 58.1 | 25.2 | transformers |
| h2ogpt-llama2-13b-chat | 1 | 16 | A100 40GB | 78.4 | 16.9 | TGI backend |
| h2ogpt-llama2-13b-chat | 2 | 16 | A100 40GB | 42.6 | 29.7 | TGI backend |
| h2ogpt-llama2-70b-chat | 2 | 4 | A100 80GB | 185.3 | 6.2 | vLLM+AWQ |
| h2ogpt-llama2-70b-chat | 4 | 4 | A100 40GB | 120.7 | 9.4 | vLLM+AWQ |
| h2ogpt-llama2-70b-chat | 8 | 16 | A100 40GB | 95.2 | 11.8 | vLLM |

Note: These are illustrative results. Actual performance will vary based on specific hardware, software versions, and workload characteristics.

Sources: [tests/test_perf_benchmarks.py:245-275]()

## Performance Monitoring

To monitor performance during inference:

1. **GPU Utilization**: Use `nvidia-smi` to monitor GPU usage
   ```bash
   nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv -l 1
   ```

2. **Tokens per Second**: Enable verbose logging to see generation speed:
   ```bash
   python generate.py --verbose=True ...
   ```

3. **Memory Usage**: Monitor memory consumption to identify bottlenecks:
   ```bash
   nvidia-smi --query-gpu=memory.used,memory.total --format=csv
   ```

## Best Practices for Maximum Performance

Based on benchmarking results, here are recommended configurations for different scenarios:

### High-Throughput Production Deployment

```bash
# vLLM with AWQ quantization
python -m vllm.entrypoints.openai.api_server \
    --port=5000 \
    --model=h2oai/h2ogpt-4096-llama2-13b-chat-4bit \
    --tensor-parallel-size=1 \
    --quantization awq \
    --max-num-batched-tokens 16384 \
    --max-num-seqs 256

# Connect h2oGPT to the inference server
python generate.py --inference_server=vllm:localhost:5000 \
    --base_model=h2oai/h2ogpt-4096-llama2-13b-chat-4bit \
    --concurrency_count=64 \
    --num_async=10
```

### Balanced Quality and Performance

```bash
# TGI with 8-bit quantization
docker run --gpus all --shm-size 2g -p 6112:80 \
    ghcr.io/huggingface/text-generation-inference:latest \
    --model-id h2oai/h2ogpt-4096-llama2-13b-chat \
    --max-input-length 4096 \
    --max-total-tokens 8192

# Connect h2oGPT to the inference server
python generate.py --inference_server=http://localhost:6112 \
    --base_model=h2oai/h2ogpt-4096-llama2-13b-chat
```

### Memory-Constrained Environment

```bash
# llama.cpp approach for memory efficiency
python generate.py --base_model=llama \
    --model_path_llama=llama-2-7b-chat.Q4_K_M.gguf \
    --max_seq_len=2048 \
    --llamacpp_dict="{'n_gpu_layers':33, 'n_batch':512}"
```

Sources: [docs/README_GPU.md:154-169](), [docs/README_DOCKER.md:219-299](), [docs/README_InferenceServers.md:92-196]()

## Conclusion

Performance benchmarking is essential for optimizing h2oGPT deployments. The most significant performance gains come from:

1. Selecting the right inference backend (vLLM for throughput, TGI for features)
2. Appropriate quantization for your hardware (4-bit AWQ/GPTQ for memory efficiency)
3. Multi-GPU configurations for large models (tensor parallelism)
4. Optimized server parameters (batch sizes, concurrency)

By benchmarking your specific workload and hardware, you can identify the optimal configuration for your use case.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/README_LINUX.md](docs/README_LINUX.md)
- [docs/README_MACOS.md](docs/README_MACOS.md)
- [docs/README_WINDOWS.md](docs/README_WINDOWS.md)
- [docs/README_quickstart.md](docs/README_quickstart.md)
- [docs/linux_install.sh](docs/linux_install.sh)
- [docs/linux_install_full.sh](docs/linux_install_full.sh)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [openai_server/agent_tools/mermaid_renderer.py](openai_server/agent_tools/mermaid_renderer.py)
- [reqs_optional/reqs_constraints.txt](reqs_optional/reqs_constraints.txt)
- [reqs_optional/requirements_optional_langchain.txt](reqs_optional/requirements_optional_langchain.txt)
- [reqs_optional/requirements_optional_llamacpp_gpt4all.txt](reqs_optional/requirements_optional_llamacpp_gpt4all.txt)
- [requirements.txt](requirements.txt)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)

</details>



This page provides guidance for diagnosing and resolving common issues encountered when using h2oGPT. It covers installation problems, model loading issues, UI/runtime errors, and integration challenges across different operating systems and deployment methods. For questions about installing h2oGPT, see [Installation](#1.1), and for quick startup instructions, see [Quick Start Guide](#1.2).

## Common Issues Flow Chart

```mermaid
flowchart TD
    Start["Issue with h2oGPT"]
    InstallIssues["Installation Issues"]
    ModelIssues["Model Loading Issues"]
    UIIssues["UI/Runtime Issues"]
    InferenceIssues["Inference Server Issues"]
    PlatformIssues["Platform-Specific Issues"]
    IntegrationIssues["Integration Issues"]
    
    Start --> InstallIssues
    Start --> ModelIssues
    Start --> UIIssues
    Start --> InferenceIssues
    Start --> PlatformIssues
    Start --> IntegrationIssues
    
    InstallIssues --> DependencyProblems["Dependency Problems"]
    InstallIssues --> CUDAIssues["CUDA Setup Issues"]
    InstallIssues --> EnvSetupIssues["Environment Setup Issues"]
    
    ModelIssues --> QuantizationProblems["Quantization Issues"]
    ModelIssues --> ChatTemplateIssues["Chat Template Issues"]
    ModelIssues --> GPUMemoryIssues["GPU Memory Issues"]
    
    UIIssues --> LoadingForeverIssue["UI Loading Forever"]
    UIIssues --> GradioErrors["Gradio Server Errors"]
    UIIssues --> BrowserIssues["Browser Compatibility"]
    
    InferenceIssues --> ConnectionProblems["Connection Problems"]
    InferenceIssues --> vLLMIssues["vLLM Server Issues"]
    InferenceIssues --> APIKeyIssues["API Key Authentication"]
    
    PlatformIssues --> LinuxIssues["Linux-Specific Issues"]
    PlatformIssues --> WindowsIssues["Windows-Specific Issues"]
    PlatformIssues --> MacOSIssues["macOS-Specific Issues"]
    
    IntegrationIssues --> DockerProblems["Docker Issues"]
    IntegrationIssues --> OpenWebUIIssues["Open Web UI Issues"]
    IntegrationIssues --> OLLamaProblems["OLLama Integration Issues"]
```

Sources: `docs/FAQ.md`, `docs/README_LINUX.md`, `docs/README_WINDOWS.md`, `docs/README_MACOS.md`, `docs/README_DOCKER.md`, `docs/README_InferenceServers.md`

## Installation Issues

### Dependency Conflicts

Common dependency conflicts include:

1. **PyTorch Version Mismatches**: When using GPU acceleration, ensure PyTorch is installed with the correct CUDA version.

   ```bash
   # For CUDA 12.1
   export PIP_EXTRA_INDEX_URL="https://download.pytorch.org/whl/cu121 https://huggingface.github.io/autogptq-index/whl/cu121"
   # For CUDA 11.8
   export PIP_EXTRA_INDEX_URL="https://download.pytorch.org/whl/cu118 https://huggingface.github.io/autogptq-index/whl/cu118"
   ```

2. **Package Version Constraints**: h2oGPT requires specific dependency versions which are defined in `reqs_optional/reqs_constraints.txt`.

3. **Flash Attention Issues**: If you encounter undefined symbols with Flash Attention:

   ```bash
   # Fix Flash Attention related issues
   pip uninstall flash_attn autoawq autoawq-kernels -y
   pip install flash_attn autoawq autoawq-kernels --no-cache-dir
   ```

Sources: `docs/README_LINUX.md:235-241`, `requirements.txt`, `docs/linux_install.sh:241-242`, `reqs_optional/reqs_constraints.txt`

### CUDA and GPU Setup

1. **Driver Requirements**: For vLLM >= 0.5.0, CUDA 12.4+ driver is required. For older CUDA versions, use `vllm/vllm-openai:v0.4.2` Docker image instead.

2. **Undefined Symbols Errors**: If you see errors like `/home/jon/miniconda3/envs/h2ogpt/lib/python3.10/site-packages/flash_attn_2_cuda.cpython-310-x86_64-linux-gnu.so: undefined symbol: _ZN2at4_ops5zeros4call...`, ensure your `CUDA_HOME` environment variable matches the CUDA version used during installation.

   ```bash
   export CUDA_HOME=/usr/local/cuda-12.1
   pip uninstall flash_attn autoawq autoawq-kernels -y
   pip install flash_attn autoawq autoawq-kernels --no-cache-dir
   ```

3. **GPU Utilization**: For NVIDIA GPUs, check GPU utilization using `nvidia-smi`. If the GPU is not being used or shows low utilization, check model configuration parameters.

Sources: `docs/FAQ.md:3-10`, `docs/README_LINUX.md:229-241`

### Platform-Specific Installation Issues

#### Linux

1. **Old Ubuntu Issues**: For Ubuntu 18, consider upgrading packages but note this may cause system issues:

   ```bash
   apt-get clean all
   apt-get update
   apt-get -y full-upgrade
   apt-get -y dist-upgrade
   apt-get -y autoremove
   apt-get clean all
   ```

2. **GCC Version Conflicts**: NVIDIA CUDA requires GCC version 11 or earlier:

   ```bash
   MAX_GCC_VERSION=11
   sudo apt install gcc-$MAX_GCC_VERSION g++-$MAX_GCC_VERSION
   sudo update-alternatives --config gcc
   sudo update-alternatives --config g++
   ```

Sources: `docs/README_LINUX.md:197-207`, `docs/linux_install.sh:272-280`

#### Windows

1. **SSL Certificate Failure**: When connecting to Hugging Face:
   - Try: https://stackoverflow.com/a/75111104
   - Or: https://github.com/huggingface/transformers/issues/17611#issuecomment-1619582900
   - Consider using a proxy server

2. **Import Problems**: Set `PYTHONPATH` in a `.bat` file:
   ```shell
   SET PYTHONPATH=.:src:$PYTHONPATH
   python generate.py ...
   ```

Sources: `docs/README_WINDOWS.md:84-95`

#### macOS

1. **Metal Compatibility**: For Metal M1/M2, verify whether torch uses MPS:
   ```python
   import torch
   if torch.backends.mps.is_available():
       mps_device = torch.device("mps")
       x = torch.ones(1, device=mps_device)
       print(x)
   else:
       print("MPS device not found.")
   ```

2. **Link Errors**: If you see `ld: library not found for -lSystem`, set:
   ```bash
   export LDFLAGS=-L/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/lib
   ```

3. **Architecture Flags**: For Intel Macs with clang compiler issues:
   ```bash
   ARCHFLAGS="-arch x86_64" pip install -r requirements.txt -c reqs_optional/reqs_constraints.txt
   ```

4. **BFloat16 Errors**: If you see `TypeError: Trying to convert BFloat16 to the MPS backend but it does not have support for that dtype.`, update torch:
   ```bash
   pip install -U torch==2.3.1
   pip install -U torchvision==0.18.1
   ```
   Note: BFloat16 support requires macOS Sonoma (14.0) or newer.

Sources: `docs/README_MACOS.md:92-131`

## Model Loading Issues

### Model Troubleshooting Flow

```mermaid
flowchart TD
    Start["Model Loading Issue"]
    CheckModel["Check Model Type"]
    
    HFModel["Hugging Face Model"]
    LLamaModel["LLama.cpp Model"]
    GPT4AllModel["GPT4All Model"]
    QuantizedModel["Quantized Model (GPTQ/AWQ)"]
    
    HFIssue["HF Model Issues"]
    LLamaIssue["LLama.cpp Issues"]
    GPT4AllIssue["GPT4All Issues"]
    QuantizedIssue["Quantization Issues"]
    
    HFSolutions["Solutions:
    1. Check prompt_type
    2. Verify tokenizer
    3. Check for chat template"]
    
    LLamaSolutions["Solutions:
    1. Verify GGUF path
    2. Check tokenizer_base_model
    3. Verify max_seq_len
    4. Check CUDA setup for GPU"]
    
    GPT4AllSolutions["Solutions:
    1. Check model path
    2. Verify model download
    3. Check environment variables"]
    
    QuantizedSolutions["Solutions:
    1. Check for CUDA extension
    2. Verify GPU compatibility
    3. Try different quantization
    4. Check memory requirements"]
    
    Start --> CheckModel
    CheckModel --> HFModel
    CheckModel --> LLamaModel
    CheckModel --> GPT4AllModel
    CheckModel --> QuantizedModel
    
    HFModel --> HFIssue --> HFSolutions
    LLamaModel --> LLamaIssue --> LLamaSolutions
    GPT4AllModel --> GPT4AllIssue --> GPT4AllSolutions
    QuantizedModel --> QuantizedIssue --> QuantizedSolutions
```

Sources: `docs/FAQ.md:186-204`, `docs/README_CPU.md`, `docs/README_GPU.md`

### Chat Template Based Models

For newer models like LLaMa-3 that use Hugging Face chat templates:

1. **Direct HF Models**: Use without specifying a prompt type:
   ```bash
   python generate.py --base_model=meta-llama/Meta-Llama-3-8B-Instruct
   ```

2. **GGUF Models**: For accurate prompting, specify the tokenizer from HF:
   ```bash
   python generate.py --base_model=llama --model_path_llama=Meta-Llama-3-8B-Instruct.Q5_K_M.gguf --tokenizer_base_model=meta-llama/Meta-Llama-3-8B-Instruct --max_seq_len=8192
   ```

3. **Offline Mode**: For running without internet access:
   ```bash
   TRANSFORMERS_OFFLINE=1 python generate.py --base_model=llama --model_path_llama=Meta-Llama-3-8B-Instruct.Q5_K_M.gguf --tokenizer_base_model=meta-llama/Meta-Llama-3-8B-Instruct --max_seq_len=8192 --gradio_offline_level=2 --share=False --add_disk_models_to_ui=False
   ```

4. **Phi Models**: For Microsoft Phi models:
   ```bash
   python generate.py --tokenizer_base_model=microsoft/Phi-3-mini-4k-instruct --base_model=llama --llama_cpp_model=Phi-3-mini-4k-instruct-q4.gguf --max_seq_len=4096
   ```

Sources: `docs/FAQ.md:186-204`

### Quantized Model Issues

#### Mixtral AWQ Issues

Many AWQ Mixtral builds have issues (repeats with RAG or no output). One known working model is `casperhansen/mixtral-instruct-awq`. For vLLM, use:

```bash
... --port=5000 --host=0.0.0.0 --model casperhansen/mixtral-instruct-awq --seed 1234 --tensor-parallel-size=2 --max-num-batched-tokens=8192 --max-log-len=100 --trust-remote-code --worker-use-ray --enforce-eager --gpu-memory-utilization 0.98 --quantization awq
```

For 8x22b, use `mistral-community/Mixtral-8x22B-v0.1-AWQ`.

Sources: `docs/FAQ.md:215-222`

#### GPTQ/AWQ/Exllama Issues

1. **CUDA Extension Missing**: If you see `CUDA extension not installed` when loading GPTQ models, recompile the extensions.

2. **AutoGPTQ Example**:
   ```bash
   python generate.py --base_model=TheBloke/Nous-Hermes-13B-GPTQ --score_model=None --load_gptq=model --use_safetensors=True --prompt_type=instruct --langchain_mode=UserData
   ```

3. **AutoAWQ Example**:
   ```bash
   CUDA_VISIBLE_DEVICES=0 python generate.py --base_model=TheBloke/Llama-2-13B-chat-AWQ --score_model=None --load_awq=model --use_safetensors=True --prompt_type=llama2
   ```

4. **Exllama with RoPE Scaling**:
   ```bash
   python generate.py --base_model=TheBloke/Llama-2-7b-Chat-GPTQ --load_gptq="model" --use_safetensors=True --prompt_type=llama2 --save_dir='save' --load_exllama=True --revision=gptq-4bit-32g-actorder_True --rope_scaling="{'alpha_value':4}"
   ```

Sources: `docs/README_GPU.md:31-146`

## UI and Runtime Issues

### UI Loading Forever

If the UI gets stuck loading indefinitely, check the Chrome developer console. If you see errors like:

```
Failed to load resource: the server responded with a status of 404 (Not Found)
127.0.0.1/:1 Uncaught (in promise) TypeError: Failed to fetch dynamically imported module: http://127.0.0.1:7860/custom_component/c866d1d814ade494ac522de29fd71dcd/component/index.js
```

This is likely due to cache issues. Delete your Chrome cache to resolve this problem.

Sources: `docs/FAQ.md:177-184`

### JSON Mode and Guided Generations

For JSON output from models, several approaches are available:

1. **Basic JSON Mode**: Pass `response_format=json_object` at CLI or API or UI for best-effort JSON generation.

2. **Code Block JSON**: Pass `response_format=json_code` to get JSON via code block extraction and special prompting.

3. **Schema-Guided JSON**: Pass a `guided_json` schema to specify the format:
   ```python
   guided_json = {
       "type": "object",
       "properties": {
           "name": {
               "type": "string"
           },
           "age": {
               "type": "integer"
           },
           # more properties...
       },
       "required": ["name", "age"]
   }
   ```

4. **Other Guided Formats**: Can also use `guided_regex`, `guided_choice`, and `guided_grammar` for similar control.

For strict schema enforcement, you need vLLM >= 0.4.0.

Sources: `docs/FAQ.md:224-286`

## Inference Server Integration Issues

### Common Inference Server Problems

```mermaid
flowchart TD
    Start["Inference Server Issue"]
    Server["Choose Server Type"]
    
    OLLama["OLLama"]
    vLLM["vLLM Server"]
    HFTGI["HF Text Generation Inference"]
    OpenAI["OpenAI API Proxy"]
    Azure["Azure OpenAI"]
    Gradio["Gradio Server"]
    
    OLLamaIssues["OLLama Issues:
    1. System prompt not changeable
    2. Parameter control limited
    3. CUDA memory issues"]
    
    vLLMIssues["vLLM Issues:
    1. Driver requirements (CUDA 12.4+)
    2. GPU memory utilization
    3. AWQ compatibility
    4. Docker configuration"]
    
    HFTGIIssues["HF TGI Issues:
    1. Docker setup
    2. GPU compatibility
    3. Port configuration
    4. Sharding setup"]
    
    OpenAIIssues["OpenAI Issues:
    1. API key authentication
    2. Port conflicts
    3. Connection timeouts"]
    
    AzureIssues["Azure Issues:
    1. Deployment configuration
    2. Endpoint and key setup"]
    
    GradioIssues["Gradio Issues:
    1. Connection issues
    2. Prompt type mismatches
    3. Authorization"]
    
    Start --> Server
    Server --> OLLama --> OLLamaIssues
    Server --> vLLM --> vLLMIssues
    Server --> HFTGI --> HFTGIIssues
    Server --> OpenAI --> OpenAIIssues
    Server --> Azure --> AzureIssues
    Server --> Gradio --> GradioIssues
```

Sources: `docs/README_InferenceServers.md`, `docs/FAQ.md:302-364`

### OLLama Integration

When using OLLama as an inference server:

1. **Server Setup**:
   ```bash
   sudo systemctl stop ollama.service
   CUDA_VISIBLE_DEVICES=0 OLLAMA_HOST=0.0.0.0:11434 ollama serve
   ollama run mistral:v0.3
   ```

2. **h2oGPT Connection**:
   ```bash
   python generate.py --base_model=mistral:v0.3 --inference_server=vllm_chat:http://localhost:11434/v1/ --prompt_type=openai_chat --max_seq_len=8094
   ```

3. **Limitations**:
   - Cannot change system prompt at runtime
   - Parameter changes like temperature not supported
   - Check `ollama.log` for CUDA memory issues if performance is slow

Sources: `docs/FAQ.md:302-364`

### vLLM Server Issues

1. **Driver Requirements**: vLLM >= 0.5.0 requires CUDA 12.4+ drivers or use `vllm/vllm-openai:v0.4.2` for older drivers.

2. **Starting vLLM Server**:
   ```bash
   export NCCL_IGNORE_DISABLED_P2P=1
   python -m vllm.entrypoints.openai.api_server --port=5000 --host=0.0.0.0 --model h2oai/h2ogpt-4096-llama2-70b-chat --tokenizer=hf-internal-testing/llama-tokenizer --tensor-parallel-size=4 --seed 1234 --trust-remote-code --max-num-batched-tokens=8192
   ```

3. **Checking Status**: Server is ready when you see `INFO: Uvicorn running on http://0.0.0.0:5000 (Press CTRL+C to quit)`.

4. **Connecting h2oGPT**:
   ```bash
   python generate.py --base_model=h2oai/h2ogpt-4096-llama2-70b-chat --inference_server=vllm:111.111.111.111:5005
   ```

Sources: `docs/README_InferenceServers.md:252-334`, `docs/FAQ.md:3-10`

### OpenAI API Proxy Configuration

When using h2oGPT's OpenAI-compatible API server:

1. **Server Setup with API Keys**:
   ```bash
   python generate.py --score_model=None --base_model=openchat/openchat-3.5-1210 --h2ogpt_api_keys=h2ogpt_api_keys.json --auth_filename=auth.json --enforce_h2ogpt_api_key=True --enforce_h2ogpt_ui_key=True --add_disk_models_to_ui=False
   ```

2. **Client Connection**:
   ```python
   import os
   from openai import OpenAI
   base_url = 'http://<IP>:5000/v1'
   client_args = dict(base_url=base_url, api_key='<API_KEY>')
   openai_client = OpenAI(**client_args)
   
   messages = [{'role': 'user', 'content': 'Who are you?'}]
   client_kwargs = dict(model='h2oai/h2ogpt-4096-llama2-70b-chat', max_tokens=200, stream=False, messages=messages)
   client = openai_client.chat.completions
   
   responses = client.create(**client_kwargs)
   text = responses.choices[0].message.content
   print(text)
   ```

3. **API Key Management**:
   - If `--enforce_h2ogpt_api_key=True`, client must provide valid API key
   - Environment variable `H2OGPT_OPENAI_API_KEY` can be used to set the key
   - Default port on MacOS is 5001 due to AirPlay using ports 5000 and 7000

Sources: `docs/README_InferenceServers.md:221-261`, `tests/test_inference_servers.py:421-514`

## Docker Deployment Issues

### Common Docker Problems

1. **vLLM Driver Requirements**: For vLLM Docker containers, ensure proper CUDA driver version:
   ```bash
   nvidia-smi # Verify driver version supports CUDA 12.1+
   ```

2. **Docker Container Communication**:
   - For h2oGPT + vLLM, ensure network settings allow communication:
   ```bash
   --network host # Use host network mode for simplest setup
   ```

3. **GPU Visibility Issues**:
   - Use `--gpus all` or specify devices with `--gpus '"device=0,1"'`
   - For multi-GPU models, use tensor parallelism with `--tensor-parallel-size=2`

4. **Disk Space Problems**:
   - If root partition (`/`) is too small, move Docker data directory:
   ```json
   {
       "runtimes": {
           "nvidia": {
               "args": [],
               "path": "nvidia-container-runtime"
           }
       },
       "data-root": "/ephemeral/docker-data"
   }
   ```
   Then run:
   ```bash
   docker image prune -a
   sudo systemctl restart docker
   ```

Sources: `docs/README_DOCKER.md`, `docs/setup_docker_linux.sh:49-63`

### Docker Image Issues

1. **Building Custom Images**:
   - For Metal M1/M2 support of llama.cpp GGUF files, change `CMAKE_ARGS` in docker build script:
   ```bash
   export CMAKE_ARGS="-DLLAMA_METAL=on"
   ```
   - Remove `GGML_CUDA=1` for Metal compatibility

2. **Running Images**:
   - Mount necessary volumes for persistent data and model caching:
   ```bash
   -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub
   -v "${HOME}"/save:/workspace/save
   -v "${HOME}"/user_path:/workspace/user_path
   ```

3. **Network and Permission Issues**:
   - Set proper user permissions to avoid file access issues:
   ```bash
   -v /etc/passwd:/etc/passwd:ro
   -v /etc/group:/etc/group:ro
   -u `id -u`:`id -g`
   ```

Sources: `docs/README_DOCKER.md:65-145`

## Open Web UI Integration

### Open Web UI Configuration

When using Open Web UI with h2oGPT backend:

1. **h2oGPT Server Setup**:
   ```bash
   python generate.py --save_dir=savegpt3internal --base_model=meta-llama/Meta-Llama-3-8B-Instruct --score_model=None --top_k_docs=-1 --add_disk_models_to_ui=False --enable_tts=True --enable_stt=True --enable_image=True --visible_image_models=['sdxl_turbo'] --pre_load_embedding_model=True --openai_server=True
   ```

2. **Open Web UI Docker Setup**:
   ```bash
   docker run -d -p 3000:8080 -e WEBUI_NAME='h2oGPT' \
   -e DEFAULT_MODELS=meta-llama/Meta-Llama-3-8B-Instruct \
   -e OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
   -e OPENAI_API_KEY=$api_key \
   -e ENABLE_IMAGE_GENERATION=True \
   -e IMAGE_GENERATION_ENGINE='openai' \
   -e IMAGES_OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
   -e IMAGE_GENERATION_MODEL='sdxl_turbo' \
   -e IMAGES_OPENAI_API_KEY=$api_key \
   -e AUDIO_STT_ENGINE='openai' \
   -e AUDIO_STT_OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
   -e AUDIO_STT_OPENAI_API_KEY=$api_key \
   -e AUDIO_TTS_ENGINE='openai' \
   -e AUDIO_TTS_OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
   -e AUDIO_TTS_OPENAI_API_KEY=$api_key \
   -e AUDIO_TTS_OPENAI_API_VOICE='SLT (female)' \
   -e AUDIO_TTS_OPENAI_API_MODEL='microsoft/speecht5_tts' \
   --network host -v open-webui:/app/backend/data --name open-webui --restart always ghcr.io/open-webui/open-webui:main
   ```

3. **Issues with Open Web UI**:
   - Chat history is not used if any document is in chat history
   - Hyperparameters must be changed through settings → general → advanced parameters
   - `max_tokens` needs to be set to reasonable value for the model (less than 4096 for many models)
   - No per-model settings available

Sources: `docs/FAQ.md:30-176`

## Command-Line Troubleshooting Tips

### GPU Memory Troubleshooting

1. **NVIDIA-SMI**: Check GPU utilization and memory usage:
   ```bash
   nvidia-smi
   ```

2. **Reduce GPU Memory Usage**:
   - Use quantized models (4-bit or 8-bit)
   - For LLama.cpp, control offloaded layers: `--llamacpp_dict="{'n_gpu_layers':20}"`
   - Set `--max_seq_len=2048` or lower to reduce context size
   - For vLLM, adjust `--max-num-batched-tokens`

3. **Multi-GPU Setup**:
   - Use `CUDA_VISIBLE_DEVICES=0,1` to select specific GPUs
   - For LLaMa.cpp models use `CUDA_VISIBLE_DEVICES=0` as they can't choose specific GPUs otherwise
   - For tensor parallelism, specify `--tensor-parallel-size=2`

Sources: `docs/README_LINUX.md:134-140`, `docs/README_GPU.md:103-166`

### Specific Model Debugging

1. **T5 Conditional Models**:
   ```bash
   python generate.py --base_model=CohereForAI/aya-101 --load_4bit=True --add_disk_models_to_ui=False --force_seq2seq_type=True
   ```
   or
   ```bash
   python generate.py --base_model=CohereForAI/aya-101 --load_4bit=True --add_disk_models_to_ui=False --force_t5_type=True
   ```

2. **GPT4All Not Producing Output**:
   - Known issue with some GPT4All models
   - Try different model or use alternate models like LLama.cpp GGUF

3. **Low Memory Systems**:
   - For LLama.cpp on low memory systems:
   ```bash
   python generate.py --base_model=llama --model_path_llama=llama-2-7b-chat.Q6_K.gguf --llamacpp_dict="{'use_mlock':False,'n_batch':256}" --max_seq_len=512
   ```

Sources: `docs/FAQ.md:298-301`, `docs/README_CPU.md:41-42`, `docs/README_CPU.md:23-27`

## Platform-Specific Troubleshooting

### Linux Environment Issues

For dealing with environment and subprocess issues in Linux:

1. **Conda Environment Conflicts**:
   - Ensure you activate the correct environment: `conda activate h2ogpt`
   - Avoid path conflicts: `echo 'export path=$path;c:\MinGW\msys\1.0\bin\'`

2. **Subprocess Control**:
   - When running Docker containers, make sure the user permissions match:
   ```bash
   -v /etc/passwd:/etc/passwd:ro
   -v /etc/group:/etc/group:ro
   -u `id -u`:`id -g`
   ```

3. **For Mermaid Diagram Rendering Issues**:
   - Check Chrome headless shell availability:
   ```python
   def find_chrome_path():
       home_dir = os.path.expanduser("~")
       cache_dir = os.path.join(home_dir, ".cache", "puppeteer")
       try:
           cmd = f"find {shlex.quote(cache_dir)} -name chrome-headless-shell -type f | sort -V | tail -n 1"
           result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
           chrome_path = result.stdout.strip()
           return chrome_path
       except subprocess.CalledProcessError as e:
           print(f"Error finding Chrome: {e}")
           return None
   ```
   - Use no-sandbox mode if facing permission issues:
   ```python
   with open(config_file, 'wt') as f:
       f.write('{"args": ["--no-sandbox"]}')
   ```

Sources: `openai_server/agent_tools/mermaid_renderer.py:12-104`, `docs/README_LINUX.md`

### Windows Environment Issues

For Windows-specific environment troubleshooting:

1. **Setting Environment Variables**:
   - Use `set` instead of `export` for command line variables
   - For Python code, set before `main_h2ogpt()` is called: `os.environ['name'] = 'value'`

2. **Controlling Resources**:
   - Set thread count for LLaMa: `os.environ['OMP_NUM_THREADS'] = '10'`
   - Control GPU devices: `os.environ['CUDA_VISIBLE_DEVICES'] = '0'`
   - Change Gradio IP for LAN access: `os.environ['h2ogpt_server_name'] = '192.168.1.172'`

3. **Firewall Issues**:
   - Allow access through Windows Defender firewall if using `h2ogpt_server_name`

Sources: `docs/README_WINDOWS.md:97-108`

### macOS Metal Acceleration

For macOS Metal acceleration issues:

1. **Verifying Metal Support**:
   ```python
   import torch
   if torch.backends.mps.is_available():
       mps_device = torch.device("mps")
       x = torch.ones(1, device=mps_device)
       print(x)
   else:
       print("MPS device not found.")
   ```

2. **LLama.cpp Metal Support**:
   - Ensure llama-cpp-python is compiled with Metal support:
   ```bash
   export CMAKE_ARGS="-DLLAMA_METAL=on"
   export FORCE_CMAKE=1
   pip install -r reqs_optional/requirements_optional_llamacpp_gpt4all.txt -c reqs_optional/reqs_constraints.txt --no-cache-dir
   ```

3. **BFloat16 Support**:
   - Only available on macOS Sonoma (14.0) or newer
   - Update torch to fix compatibility issues:
   ```bash
   pip install -U torch==2.3.1
   pip install -U torchvision==0.18.1
   ```

Sources: `docs/README_MACOS.md:92-132`

## Advanced Troubleshooting Techniques

### Debugging System Deployment

When deploying h2oGPT at scale (like gpt.h2o.ai), advanced troubleshooting includes:

1. **Process Management**:
   ```bash
   pkill -f "$SAVE_DIR" --signal 15
   pkill -f "$SAVE_DIR" --signal 9
   ```

2. **Inference Server Configuration**:
   - For 8*A100 80GB with 4 GPUs for LLaMa2-70B:
   ```bash
   docker run -d \
       --runtime=nvidia \
       --gpus '"device=0,1,2,3"' \
       --shm-size=10.24gb \
       -p 5000:5000 \
       -e NCCL_IGNORE_DISABLED_P2P=1 \
       -e HUGGING_FACE_HUB_TOKEN=$HUGGING_FACE_HUB_TOKEN \
       --network host \
       vllm/vllm-openai:latest \
           --port=5000 \
           --host=0.0.0.0 \
           --model=h2oai/h2ogpt-4096-llama2-70b-chat \
           --tokenizer=hf-internal-testing/llama-tokenizer \
           --tensor-parallel-size=4 \
           --seed 1234 \
           --trust-remote-code \
           --max-num-batched-tokens 8192 \
           --download-dir=/workspace/.cache/huggingface/hub
   ```

3. **Ngrok Setup** for external access:
   ```bash
   ngrok http --domain=gpt.h2o.ai $GRADIO_SERVER_PORT
   ```

Sources: `docs/FAQ.md:408-601`

### API Authorization Issues

For API key authentication problems:

1. **Testing Invalid Keys**:
   ```python
   # First try without key
   ret1, ret2, ret3, ret4, ret5, ret6, ret7 = run_client_many(prompt_type=None)
   assert 'Invalid Access Key' in ret1['response']
   # Try with incorrect key
   ret1, ret2, ret3, ret4, ret5, ret6, ret7 = run_client_many(prompt_type=None, h2ogpt_key='foo')
   assert 'Invalid Access Key' in ret1['response']
   ```

2. **Secure Key Management**:
   - Store keys in a dedicated file like `h2ogpt_api_keys.json`
   - Use `--enforce_h2ogpt_api_key=True` for API access
   - Use `--enforce_h2ogpt_ui_key=True` for UI access

3. **Environment Variables**:
   - Set `H2OGPT_OPENAI_API_KEY` to override default key behavior
   - Be careful with file locations and access permissions

Sources: `tests/test_inference_servers.py:102-116`, `docs/FAQ.md:30-168`

## Quick Resolution Reference Table

| Issue | Symptom | Possible Solution |
|-------|---------|-------------------|
| Chrome Cache | UI loading forever | Delete Chrome cache |
| CUDA Drivers | vLLM failing with CUDA error | Ensure driver support for CUDA 12.4+ or use vllm:v0.4.2 |
| Package Conflicts | Undefined symbols in Flash Attention | Run `pip uninstall flash_attn autoawq autoawq-kernels -y && pip install flash_attn autoawq autoawq-kernels --no-cache-dir` |
| Mixtral AWQ | Repeats or no output | Use `casperhansen/mixtral-instruct-awq` model instead |
| GPTQ Loading | "CUDA extension not installed" | Recompile extensions |
| LLaMa.cpp GPU | Not using GPU | Check `n_gpu_layers` setting and CUDA setup |
| Low Memory | Model crashes or OOM errors | Reduce `max_seq_len`, use quantized models, reduce batch size |
| SSL Certificates | Connection failures to HF | Use proxy or update certificates |
| OLLama Integration | Can't change parameters | Use h2oGPT's OpenAI server instead |
| Metal Support | Not using M1/M2 acceleration | Verify MPS availability and compile with `-DLLAMA_METAL=on` |
| Inference Server Connection | Can't connect to server | Check port accessibility, network settings, API keys |

Sources: Combined from multiple files including `docs/FAQ.md`, `docs/README_LINUX.md`, `docs/README_WINDOWS.md`, `docs/README_MACOS.md`, `tests/test_inference_servers.py`
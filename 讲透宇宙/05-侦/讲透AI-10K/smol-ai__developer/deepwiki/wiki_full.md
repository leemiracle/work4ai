# Page: Smol Developer Overview

# Smol Developer Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [readme.md](readme.md)

</details>



This document provides an introduction to the Smol Developer system, explaining its purpose, architecture, and capabilities. Smol Developer is an AI-powered code generation tool that transforms natural language prompts into fully functional codebases.

For information about installation and setup, see [Installation and Setup](#2). For detailed usage instructions, see [Usage Modes](#3).

## What is Smol Developer?

Smol Developer is a "junior developer" agent (aka `smol dev`) that scaffolds entire codebases from product specifications provided in natural language. It's designed as a human-centric tool for coherent whole program synthesis, allowing developers to quickly bootstrap projects from high-level descriptions.

The system follows a philosophy of "engineering with prompts, rather than prompt engineering," enabling developers to iteratively refine code generation through natural language interaction.

```mermaid
graph TD
    A["Natural Language Prompt"] --> B["Smol Developer"]
    B --> C["Complete Codebase"]
    
    subgraph "Key Capabilities"
        D["Whole Program Synthesis"]
        E["Multi-file Coherence"]
        F["API Implementation"]
        G["Human-in-the-loop Refinement"]
    end
```

Sources: [readme.md:14-23]()

## Core Value Proposition

Smol Developer replaces rigid, one-shot project starters (like `create-react-app`) with a flexible system that can generate codebases for virtually any technology stack or use case. It allows developers to:

1. Scaffold an entire codebase from a natural language product specification
2. Integrate code generation capabilities into their own applications

Unlike traditional code generation tools, Smol Developer maintains coherence across multiple files and properly implements dependencies, creating working applications rather than disconnected code snippets.

Sources: [readme.md:18-25]()

## System Architecture

Smol Developer employs a three-phase architecture to transform natural language prompts into complete codebases:

```mermaid
flowchart TD
    subgraph "Smol Developer Pipeline"
        A["Natural Language Prompt"] --> B["Planning Phase"]
        B --> C["File Path Specification Phase"]
        C --> D["Code Generation Phase"]
        D --> E["Generated Codebase"]
    
        subgraph "Planning Phase"
            B --> B1["Generate shared dependencies"]
            B1 --> B2["Create shared_deps.md"]
        end
        
        subgraph "File Path Specification Phase"
            C --> C1["Determine file structure"]
            C1 --> C2["Generate list of files"]
        end
        
        subgraph "Code Generation Phase"
            D --> D1["For each file path"]
            D1 --> D2["Generate code content"]
            D2 --> D3["Write to file"]
        end
    end
```

Sources: [readme.md:86-103]()

### 1. Planning Phase

In this initial phase, Smol Developer analyzes the user's prompt and creates a coherent plan for the codebase. It identifies the shared dependencies across files, ensuring that the generated code will work together as a complete system. The output of this phase is stored in a `shared_deps.md` file.

### 2. File Path Specification Phase

Based on the plan and shared dependencies, Smol Developer determines what files need to be created. It generates a list of file paths that will form the structure of the codebase.

### 3. Code Generation Phase

For each file in the specified list, Smol Developer generates the actual code content. It ensures that each file adheres to the shared dependencies established in the planning phase, maintaining consistency across the entire codebase.

Sources: [readme.md:90-103]()

## Usage Modes

Smol Developer offers three distinct ways to use its code generation capabilities:

```mermaid
graph TD
    subgraph "Smol Developer Usage Modes"
        A["User"] --> B["Git Repo Mode"]
        A --> C["Library Mode"]
        A --> D["API Mode"]
        
        B --> B1["main.py"]
        B1 --> B2["Generated Files in Local Directory"]
        
        C --> C1["smol_dev Python Package"]
        C1 --> C2["Custom Applications"]
        
        D --> D1["Agent Protocol API"]
        D1 --> D2["Remote Clients"]
    end
```

Sources: [readme.md:27-162]()

### 1. Git Repo Mode

In this mode, users interact with Smol Developer directly through the command line, using the `main.py` script:

```
python main.py "a HTML/JS/CSS Tic Tac Toe Game"
```

This approach allows for human-in-the-loop development, where the user iteratively refines the prompt based on the generated code.

Sources: [readme.md:29-75](), [main.py:11-50]()

### 2. Library Mode

Smol Developer can be imported as a Python package (`smol_dev`) and integrated into other applications:

```python
from smol_dev.prompts import plan, specify_file_paths, generate_code_sync

prompt = "a HTML/JS/CSS Tic Tac Toe Game"
shared_deps = plan(prompt)
file_paths = specify_file_paths(prompt, shared_deps)

for file_path in file_paths:
    code = generate_code_sync(prompt, shared_deps, file_path)
    # Do something with the generated code
```

This mode enables developers to embed Smol Developer's capabilities within their own tools and workflows.

Sources: [readme.md:75-104](), [main.py:3-5]()

### 3. API Mode

Smol Developer can be run as an API server using the Agent Protocol standard, allowing remote clients to request code generation:

```
curl --request POST \
  --url http://localhost:8000/agent/tasks \
  --header 'Content-Type: application/json' \
  --data '{
	"input": "Write simple script in Python. It should write '\''Hello world!'\'' to hi.txt"
}'
```

This mode is suitable for integrating Smol Developer into larger systems or providing code generation as a service.

Sources: [readme.md:106-162]()

## Code to System Mapping

The following diagram maps the high-level system concepts to their actual code implementations:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"]
        H["Generated Codebase"]
    end
    
    subgraph "Code Entity Space"
        B["plan()"]
        C["specify_file_paths()"]
        D["generate_code_sync()"]
        E["main()"]
        F["smol_dev.prompts"]
        G["smol_dev.utils"]
    end
    
    A --> E
    E --> B
    B --> C
    C --> D
    D --> H
    
    B --> F
    C --> F
    D --> F
    E --> G
```

Sources: [main.py:3-5](), [main.py:46-50](), [readme.md:86-103]()

## Internal Workflow

This diagram details the internal workflow of Smol Developer, showing how it processes user prompts into code:

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "main.py"
    participant Plan as "plan()"
    participant FilePathSpec as "specify_file_paths()"
    participant CodeGen as "generate_code_sync()"
    participant OpenAI as "OpenAI API"
    participant Filesystem as "File System"
    
    User->>MainPy: Provide prompt
    
    MainPy->>Plan: Pass prompt
    Plan->>OpenAI: Request planning
    OpenAI-->>Plan: Return shared dependencies
    Plan-->>MainPy: Return shared dependencies
    
    MainPy->>FilePathSpec: Pass prompt and shared dependencies
    FilePathSpec->>OpenAI: Request file paths
    OpenAI-->>FilePathSpec: Return file paths
    FilePathSpec-->>MainPy: Return file paths
    
    loop For each file path
        MainPy->>CodeGen: Pass prompt, shared dependencies, file path
        CodeGen->>OpenAI: Request code generation
        OpenAI-->>CodeGen: Return generated code
        CodeGen-->>MainPy: Return generated code
        MainPy->>Filesystem: Write code to file
    end
    
    MainPy-->>User: Complete codebase
```

Sources: [readme.md:86-103](), [main.py:46-50]()

## Key Innovations

Smol Developer incorporates several innovative approaches to code generation:

| Innovation | Description | Implementation |
|------------|-------------|----------------|
| Markdown-based Prompting | Uses Markdown to mix natural language and code examples in prompts | All prompt interfaces |
| Shared Dependencies Planning | Creates a plan for shared dependencies before generating individual files | `plan()` function |
| Copy and Paste Programming | Allows pasting API examples and error messages into prompts for correction | Human-in-the-loop workflow |
| Multi-file Coherence | Ensures consistent naming and dependencies across multiple generated files | `shared_deps.md` approach |
| Low Activation Energy for APIs | Makes it easy to implement unfamiliar APIs without studying documentation | Leverages LLM knowledge |

Sources: [readme.md:202-225]()

## Limitations and Future Directions

While powerful, Smol Developer has some limitations:

1. **Generation Time**: Currently takes 2-4 minutes to generate a program with GPT-4, even with parallelization
2. **Context Window Constraints**: Could benefit from larger context windows to incorporate API documentation
3. **Environment Dependencies**: Current system doesn't handle installing its own dependencies

Future directions being explored include:

- File-specific prompt extensions
- Bootstrapping prompts from existing codebases
- Self-healing capabilities through error detection
- Alternative LLM backends
- Git integration for branch-based generation

Sources: [readme.md:229-254]()

## Relationship to Other Wiki Pages

For more detailed information about specific aspects of Smol Developer, see:

- [Core Architecture](#1.1) - Detailed explanation of the three-phase architecture
- [Installation and Setup](#2) - Instructions for installing and configuring the system
- [Usage Modes](#3) - Comprehensive documentation on the three usage modes
- [Examples](#5) - Sample applications created with Smol Developer

Sources: [readme.md:164-189]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [readme.md](readme.md)
- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



This document provides a technical overview of the core architecture of the "smol developer" system, focusing on its fundamental design and the interactions between its main components. For information about usage modes, see [Usage Modes](#3), and for detailed API references, see [API Reference](#6).

## Three-Phase Architecture

The smol developer system follows a three-phase architecture to transform natural language prompts into complete codebases:

```mermaid
flowchart TD
    UserPrompt["User Prompt"] --> PlanningPhase["Planning Phase"]
    PlanningPhase --> FilePathPhase["File Path Specification Phase"]
    FilePathPhase --> CodeGenPhase["Code Generation Phase"]
    CodeGenPhase --> GeneratedCode["Generated Codebase"]
    
    subgraph "Planning Phase"
    PlanningPhase --> SharedDeps["Generate shared dependencies"]
    SharedDeps --> SharedDepsFile["Create shared_deps.md"]
    end
    
    subgraph "File Path Specification Phase"
    FilePathPhase --> DetermineFiles["Determine file structure"]
    DetermineFiles --> GenerateList["Generate list of files"]
    end
    
    subgraph "Code Generation Phase"
    CodeGenPhase --> FileLoop["For each file path"]
    FileLoop --> GenerateContent["Generate code content"]
    GenerateContent --> WriteFile["Write to file"]
    end
```

The three phases work together in a sequential pipeline:

1. **Planning Phase**: Analyzes the user prompt and generates a plan document (shared_deps.md) that outlines the structure and dependencies of the codebase.
2. **File Path Specification Phase**: Determines what files need to be created based on the prompt and plan.
3. **Code Generation Phase**: Generates the actual code for each specified file.

Sources: [smol_dev/main.py:11-72](), [smol_dev/prompts.py:62-99](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-185]()

## Core Components and Their Interactions

The system is built around these key components:

```mermaid
classDiagram
    class plan {
        <<function>>
        prompt: str
        stream_handler: Optional[Callable]
        model: str
        Returns: str (shared dependencies)
    }
    
    class specify_file_paths {
        <<function>>
        prompt: str
        plan: str
        model: str
        Returns: List[str] (file paths)
    }
    
    class generate_code_sync {
        <<function>>
        prompt: str
        plan: str
        current_file: str
        stream_handler: Optional[Callable]
        model: str
        Returns: str (code)
    }
    
    class main {
        <<function>>
        prompt: str
        generate_folder_path: str
        debug: bool
        model: str
    }
    
    main --> plan: calls
    main --> specify_file_paths: calls
    main --> generate_code_sync: calls for each file
```

This architecture enables:

1. **Coherence across files**: By creating a shared plan first, all generated files maintain consistency
2. **Modularity**: Each phase is implemented as separate functions that can be used independently
3. **Extensibility**: The system can be extended with new models or capabilities by modifying specific components

Sources: [smol_dev/prompts.py:62-99](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-185](), [smol_dev/main.py:11-72]()

## Data Flow

The data flow through the system follows a linear progression, with each phase building upon the outputs of the previous phase:

```mermaid
sequenceDiagram
    participant User
    participant MainOrchestrator as "main() function"
    participant PlanGenerator as "plan() function"
    participant FilePathSpec as "specify_file_paths() function"
    participant CodeGenerator as "generate_code_sync() function"
    participant FileSystem as "write_file() function"
    
    User->>MainOrchestrator: prompt
    MainOrchestrator->>PlanGenerator: prompt
    PlanGenerator-->>MainOrchestrator: shared_deps (plan)
    MainOrchestrator->>FileSystem: write shared_deps.md
    
    MainOrchestrator->>FilePathSpec: prompt, shared_deps
    FilePathSpec-->>MainOrchestrator: file_paths (list)
    
    loop For each file_path
        MainOrchestrator->>CodeGenerator: prompt, shared_deps, file_path
        CodeGenerator-->>MainOrchestrator: code
        MainOrchestrator->>FileSystem: write file_path, code
    end
```

The main function in `smol_dev/main.py` orchestrates this entire process, handling the flow of data between components and managing file operations.

Sources: [smol_dev/main.py:11-72]()

## Implementation Details

### Planning Phase

The planning phase is implemented by the `plan()` function in [smol_dev/prompts.py:62-99](). This function:

1. Takes a user prompt and optional parameters (stream handler, model)
2. Sends a carefully designed system prompt to the OpenAI API
3. Streams the response and collects the generated plan
4. Returns the plan as a string, which describes the structure and shared dependencies of the codebase

The system prompt instructs the AI to create a detailed plan using GitHub Markdown syntax, including descriptions of variables, data schemas, element IDs, message names, and function names.

Example system prompt excerpt:
```
You are a top tier AI developer who is trying to write a program that will generate code for the user based on their intent.
Do not leave any todos, fully implement every feature requested.

In response to the user's prompt, write a plan using GitHub Markdown syntax. Begin with a YAML description of the new files that will be created.
In this plan, please name and briefly describe the structure of code that will be generated, including, for each file we are generating, what variables they export, data schemas, id names of every DOM elements that javascript functions will use, message names, and function names.
```

The output of this phase is written to `shared_deps.md` in the target directory.

Sources: [smol_dev/prompts.py:18-23](), [smol_dev/prompts.py:62-99](), [smol_dev/main.py:16-38]()

### File Path Specification Phase

The file path specification phase is implemented by the `specify_file_paths()` function in [smol_dev/prompts.py:35-59](). This function:

1. Takes the prompt, plan, and model as input
2. Uses OpenAI's function calling capabilities to enforce structured output
3. Returns a list of file paths that should be created

A key innovation in this phase is the use of OpenAI's Function Calling API to guarantee that the output is properly formatted JSON, making the file path list reliable.

```python
@openai_function
def file_paths(files_to_edit: List[str]) -> List[str]:
    """
    Construct a list of strings.
    """
    return files_to_edit
```

This function is passed to the OpenAI API as a function definition, ensuring structured output.

Sources: [smol_dev/prompts.py:26-32](), [smol_dev/prompts.py:35-59](), [smol_dev/main.py:40-47]()

### Code Generation Phase

The code generation phase is implemented by the `generate_code_sync()` function in [smol_dev/prompts.py:181-185](), which wraps the asynchronous `generate_code()` function [smol_dev/prompts.py:102-178](). This function:

1. Takes the prompt, plan, current file path, and optional parameters
2. Sends a request to the OpenAI API with specific instructions for generating code for that file
3. Processes the response to extract only the code (removing any markdown code fences)
4. Returns the generated code as a string

The system prompt contains explicit instructions to generate valid code for the specific file path, ensuring consistency with the overall plan.

The main function then loops through each file path, generates code for it, and writes the code to the file.

Sources: [smol_dev/prompts.py:102-185](), [smol_dev/main.py:49-70]()

## Integration with OpenAI API

The system relies heavily on the OpenAI API for all three phases:

```mermaid
graph TD
    subgraph "Smol Developer Components"
        PlanFunction["plan() function"]
        FilePathFunction["specify_file_paths() function"]
        CodeGenFunction["generate_code() function"]
    end
    
    subgraph "OpenAI API"
        ChatCompletion["ChatCompletion.create()"]
        FunctionCalling["Function Calling API"]
        StreamingAPI["Streaming API"]
    end
    
    PlanFunction -->|Uses| ChatCompletion
    PlanFunction -->|Uses| StreamingAPI
    FilePathFunction -->|Uses| ChatCompletion
    FilePathFunction -->|Uses| FunctionCalling
    CodeGenFunction -->|Uses| ChatCompletion
    CodeGenFunction -->|Uses| StreamingAPI
    
    TenacityRetry["Tenacity Retry Logic"] -->|Enhances| CodeGenFunction
```

Each phase uses different capabilities of the OpenAI API:
- Planning: Uses streaming to get the plan incrementally
- File Path Specification: Uses function calling to ensure structured output
- Code Generation: Uses streaming with retry logic for reliability

The entire system employs the `tenacity` library for retry logic to handle potential API failures gracefully.

Sources: [smol_dev/prompts.py:8-12](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-178]()

## Usage Modes Support

The core architecture is designed to support three distinct usage modes:

```mermaid
graph TD
    CoreLibrary["Core Library (smol_dev)"] -->|Used by| GitRepoMode["Git Repo Mode (main.py)"]
    CoreLibrary -->|Imported by| LibraryMode["Library Mode (External Apps)"]
    CoreLibrary -->|Exposed through| APIMode["API Mode (Agent Protocol)"]
    
    subgraph "Core Functions"
        plan["plan()"]
        specify_file_paths["specify_file_paths()"]
        generate_code_sync["generate_code_sync()"]
    end
    
    CoreLibrary --- plan
    CoreLibrary --- specify_file_paths
    CoreLibrary --- generate_code_sync
```

The architecture makes this possible by:

1. Organizing core functionality in importable modules (`smol_dev/prompts.py`)
2. Providing a simple wrapper script for direct use (`main.py`)
3. Supporting an API interface following the Agent Protocol standard (`smol_dev/api.py`)

This flexibility allows developers to use smol developer in whatever way best fits their workflow.

Sources: [smol_dev/__init__.py:1-2](), [main.py:1-50](), [readme.md:27-162]()

## Conclusion

The smol developer core architecture is built around a three-phase process that transforms natural language prompts into complete codebases. Each phase is implemented as separate functions that can be used independently or orchestrated by the main function. The system uses the OpenAI API for all three phases, with different capabilities for each phase.

The architecture is designed to be modular, extensible, and flexible, supporting three distinct usage modes. This makes it easy to integrate smol developer into various workflows and extend it with new capabilities.

Sources: [smol_dev/main.py:11-72](), [smol_dev/prompts.py:18-185](), [readme.md:14-26]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [.gitignore](.gitignore)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides technical instructions for installing and configuring the Smol Developer system, which generates entire codebases from natural language prompts. For information about using the system after installation, see [Usage Modes](#3).

## System Requirements

```mermaid
graph TD
    subgraph "Requirements"
        python["Python Environment<br/>>=3.10,<4.0.0"]
        openai["OpenAI API Key"]
        deps["Dependencies"]
    end
    
    subgraph "Dependencies"
        openai_sdk["openai ^0.27.8"]
        openai_func["openai-function-call ^0.0.5"]
        tenacity["tenacity ^8.2.2"]
        agent_proto["agent-protocol ^1.0.0"]
    end
    
    python --> deps
    deps --> openai_sdk
    deps --> openai_func
    deps --> tenacity
    deps --> agent_proto
    openai_sdk --> openai
```

- **Python**: Version 3.10 or newer (but less than 4.0.0) as specified in [pyproject.toml:11]()
- **OpenAI API Key**: Required for accessing language models
- **Dependencies**:
  - `openai`: ^0.27.8
  - `openai-function-call`: ^0.0.5
  - `tenacity`: ^8.2.2
  - `agent-protocol`: ^1.0.0

Sources: [pyproject.toml:10-15]()

## Installation Methods

### Method 1: Using Poetry (Recommended)

```mermaid
flowchart LR
    A["poetry install"] --> B["Creates Virtual Environment"]
    B --> C["Installs Dependencies"]
    C --> D["Registers Entry Points"]
    D --> E["Ready to use"]
```

1. **Install Poetry** following the official instructions.

2. **Clone the repository**:
   ```bash
   git clone https://github.com/smol-ai/developer.git
   cd developer
   ```

3. **Install dependencies**:
   ```bash
   poetry install
   ```

This command creates a virtual environment and installs all dependencies defined in [pyproject.toml:10-15]().

Sources: [pyproject.toml:17-19]()

### Method 2: Using pip

```bash
git clone https://github.com/smol-ai/developer.git
cd developer
pip install -e .
```

This installs the package in development mode, making `smol_dev` available for import and registering the console scripts.

Sources: [pyproject.toml:1-9]()

## Package Structure

After installation, the following components are available:

```mermaid
graph TD
    subgraph "Entry Points"
        main_py["main.py<br/>(Command Line)"]
        smol_dev_pkg["smol_dev<br/>(Python Package)"]
        api_script["api<br/>(API Server)"]
    end
    
    subgraph "Internal Modules"
        main_mod["smol_dev.main"]
        prompts["smol_dev.prompts"]
        utils["smol_dev.utils"]
        api_mod["smol_dev.api"]
    end
    
    main_py --> main_mod
    smol_dev_pkg --> main_mod
    api_script --> api_mod
    
    main_mod --> prompts
    main_mod --> utils
    api_mod --> prompts
```

The key components installed are:

| Component | Type | Description |
|-----------|------|-------------|
| `main.py` | Script | Command-line entry point (Git Repo Mode) |
| `smol_dev` | Package | Importable Python package (Library Mode) |
| `smol_dev.main` | Module | Core code generation functionality |
| `smol_dev.prompts` | Module | OpenAI interaction logic |
| `smol_dev.utils` | Module | Utility functions |
| `smol_dev.api` | Module | API server implementation (API Mode) |

Sources: [pyproject.toml:21-23]()

## Environment Configuration

### Setting Up the OpenAI API Key

Smol Developer requires an OpenAI API key to interact with language models. The key is used by the components in `smol_dev.prompts` to generate code.

```mermaid
flowchart LR
    A[".env file"] --> B["Environment Variables"]
    B --> C["os.getenv('OPENAI_API_KEY')"]
    C --> D["OpenAI Client"]
    D --> E["Language Model API"]
    E --> F["Code Generation"]
```

1. **Create the environment file**:
   ```bash
   cp .example.env .env
   ```

2. **Edit the `.env` file**:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```

Sources: [.example.env:1]()

## Usage Modes

Smol Developer provides three distinct ways to use the system:

### 1. Git Repo Mode (Command Line)

Run directly from the command line:

```bash
# If installed with Poetry
poetry run python main.py --prompt "Create a simple HTTP server"

# If installed with pip
python main.py --prompt "Create a simple HTTP server"
```

### 2. Library Mode (Import)

Import and use in your Python code:

```python
from smol_dev import generate_code

# Generate code from a prompt
result = generate_code("Create a simple HTTP server")
```

### 3. API Mode (Server)

Run as an API server:

```bash
# If installed with Poetry
poetry run api

# If installed with pip
python -m smol_dev.api
```

This starts an HTTP server implementing the Agent Protocol specification.

Sources: [pyproject.toml:21-23]()

## Output Directory Structure

Generated code will be placed in the `generated` directory by default. The system maintains the following structure:

```
/generated/
  └── [project_name]/
       ├── shared_deps.md
       ├── file1.extension
       ├── file2.extension
       └── ...
```

The `shared_deps.md` file contains shared dependencies and architectural decisions made during the planning phase.

Sources: [.gitignore:9-13]()

## Verification

To verify your installation is working correctly:

```bash
# Run a simple example
python main.py --prompt "Create a hello world program"

# Verify output exists
ls generated/
```

If everything is set up correctly, you should see a new directory in `generated/` containing the files for a hello world program.

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| `ImportError` for OpenAI | Verify dependencies are installed: `pip list \| grep openai` |
| OpenAI API authentication failures | Check your API key in `.env` file |
| Permission errors | Ensure the `generated` directory is writable |
| Rate limiting | Implement exponential backoff or increase delays between API calls |

For more complex issues, refer to [Troubleshooting](#8).

---

# Page: Usage Modes

# Usage Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [readme.md](readme.md)
- [smol_dev/api.py](smol_dev/api.py)

</details>



This page provides a comprehensive overview of the three different ways to use Smol Developer, a system that generates entire codebases from natural language prompts. For information about the core architecture and how the underlying components work together, see [Core Architecture](#1.1).

Smol Developer can be used in three distinct modes, each suited for different use cases and integration scenarios:

1. **Git Repo Mode** - For direct command-line usage
2. **Library Mode** - For integration into other Python applications
3. **API Mode** - For remote access via HTTP endpoints

## Overview of Usage Modes

```mermaid
flowchart TD
    User["User"]
    Core["Core Code Generation Pipeline"]
    
    subgraph "Usage Modes"
        GitRepo["Git Repo Mode\nmain.py"]
        Library["Library Mode\nsmol_dev package"]
        API["API Mode\nAgent Protocol Server"]
    end
    
    User -->|"Command-line\nprompt"| GitRepo
    User -->|"Import and call\nfunctions"| Library
    User -->|"HTTP requests"| API
    
    GitRepo --> Core
    Library --> Core
    API --> Core
    
    Core -->|"Generate files"| Output["Generated Codebase"]
```

The diagram illustrates how all three usage modes access the same underlying code generation pipeline but provide different interfaces for users.

Sources: [readme.md:18-25](readme.md:18-25), [readme.md:29-162](readme.md:29-162)

## Detailed Comparison of Usage Modes

| Feature | Git Repo Mode | Library Mode | API Mode |
|---------|--------------|--------------|----------|
| **Primary Interface** | Command-line | Python function calls | HTTP endpoints |
| **Setup Required** | Clone repository | `pip install smol_dev` | Run server and make HTTP requests |
| **Best For** | Quick prototyping | Integrating into applications | Remote/distributed usage |
| **Access to Core Functions** | Via main.py | Direct function imports | Via HTTP API |
| **Development Workflow** | Human-in-the-loop | Programmatically controlled | Async/remote usage |
| **Input Method** | CLI arguments or prompt file | Function parameters | JSON in HTTP requests |

Sources: [readme.md:29-162](readme.md:29-162)

## Mode Selection Guide

```mermaid
flowchart TD
    Start["Which Usage Mode?"] -->|"Want quick prototyping\nwith minimal setup?"| A["Git Repo Mode"]
    Start -->|"Need to integrate into\nexisting Python application?"| B["Library Mode"]
    Start -->|"Require remote access or\nwant to build microservice?"| C["API Mode"]
    
    A -->|"Basic usage"| A1["python main.py 'your prompt here'"]
    A -->|"Advanced usage"| A2["python main.py --prompt prompt.md --model=gpt-4-0613"]
    
    B -->|"Basic usage"| B1["from smol_dev.prompts import\nplan, specify_file_paths, generate_code_sync"]
    
    C -->|"Start server"| C1["poetry run api"]
    C -->|"Access API"| C2["HTTP requests to /agent/tasks endpoints"]
```

This flowchart helps decide which mode is appropriate based on your requirements.

Sources: [readme.md:29-162](readme.md:29-162)

## Git Repo Mode

In Git Repo Mode, you clone the Smol Developer repository and use it directly through the command-line interface. This is ideal for quick prototyping and exploring what Smol Developer can do.

### Setup and Basic Usage

```bash
# Clone repository
git clone https://github.com/smol-ai/developer.git
cd developer
poetry install

# Basic usage (with default GPT-4 model)
python main.py "a HTML/JS/CSS Tic Tac Toe Game"

# Using a specific model
python main.py "a HTML/JS/CSS Tic Tac Toe Game" --model=gpt-3.5-turbo-0613

# Using a prompt file
python main.py --prompt prompt.md
```

### Command-line Argument Flow

```mermaid
flowchart TD
    CLI["Command Line Interface\nmain.py"]
    ArgParser["Argument Parser"]
    MainFunc["main() function"]
    
    CLI -->|"Parse arguments"| ArgParser
    ArgParser -->|"prompt\nmodel\ngenerate_folder_path\ndebug"| MainFunc
    
    MainFunc -->|"1. Plan"| Plan["plan(prompt)"]
    MainFunc -->|"2. Specify files"| FileSpec["specify_file_paths(prompt, shared_deps)"]
    MainFunc -->|"3. Generate code"| CodeGen["generate_code_sync(prompt, shared_deps, file_path)"]
    
    Plan -->|"shared_deps"| FileSpec
    FileSpec -->|"file_paths"| CodeGen
    CodeGen -->|"Write files to"| OutputDir["generate_folder_path\n(default: 'generated')"]
```

The diagram shows how command-line arguments flow through the system in Git Repo Mode.

Sources: [main.py:1-50](main.py:1-50), [readme.md:29-73](readme.md:29-73)

## Library Mode

Library Mode allows you to import and use Smol Developer's functions in your own Python applications, giving you more programmatic control over the code generation process.

### Installation and Basic Usage

```bash
pip install smol_dev
```

```python
from smol_dev.prompts import plan, specify_file_paths, generate_code_sync

prompt = "a HTML/JS/CSS Tic Tac Toe Game"

# Step 1: Generate a plan
shared_deps = plan(prompt)

# Step 2: Specify file paths
file_paths = specify_file_paths(prompt, shared_deps)

# Step 3: Generate code for each file
for file_path in file_paths:
    code = generate_code_sync(prompt, shared_deps, file_path)
    
    # Do something with the generated code
    # e.g., write to file, display in UI, etc.
```

### Library Integration Flow

```mermaid
flowchart TD
    YourApp["Your Python Application"]
    
    subgraph "smol_dev Library Functions"
        Plan["plan(prompt)"]
        FileSpec["specify_file_paths(prompt, shared_deps)"]
        CodeGen["generate_code_sync(prompt, shared_deps, file_path)"]
        AsyncCodeGen["generate_code(prompt, shared_deps, file_path)"]
    end
    
    YourApp -->|"Import"| Plan
    YourApp -->|"Import"| FileSpec
    YourApp -->|"Import for sync usage"| CodeGen
    YourApp -->|"Import for async usage"| AsyncCodeGen
    
    Plan -->|"Returns shared_deps"| YourApp
    FileSpec -->|"Returns file_paths"| YourApp
    CodeGen -->|"Returns generated code"| YourApp
    AsyncCodeGen -->|"Returns generated code"| YourApp
    
    YourApp -->|"Process results"| CustomLogic["Your Custom Logic\n(UI, File I/O, etc.)"]
```

This diagram illustrates how you can integrate the Smol Developer library functions into your own applications.

Sources: [readme.md:75-104](readme.md:75-104)

## API Mode

API Mode runs Smol Developer as a server that implements the [Agent Protocol](https://github.com/e2b-dev/agent-protocol), allowing remote access via HTTP endpoints. This is ideal for distributed systems or when you want to expose Smol Developer functionality as a service.

### Starting the Server

```bash
poetry run api
# or
python smol_dev/api.py
```

### API Endpoints and Workflow

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Server as "Smol Developer API Server"
    participant Core as "Code Generation Core"
    
    Client->>Server: POST /agent/tasks (with prompt)
    Server->>Client: Returns task_id
    
    Client->>Server: POST /agent/tasks/{task_id}/steps
    Server->>Core: Initiate PLAN step
    Core-->>Server: Return shared_deps
    Server->>Client: Step result with shared_deps
    
    Client->>Server: POST /agent/tasks/{task_id}/steps
    Server->>Core: Initiate SPECIFY_FILE_PATHS step
    Core-->>Server: Return file_paths
    Server->>Client: Step result with file_paths
    
    loop For each file_path
        Client->>Server: POST /agent/tasks/{task_id}/steps
        Server->>Core: Initiate GENERATE_CODE step for file_path
        Core-->>Server: Return generated code
        Server->>Server: Write code to workspace
        Server->>Client: Step result with generated code
    end
```

This sequence diagram shows the interaction between a client and the Smol Developer API server.

### API Component Structure

```mermaid
flowchart TD
    API["Smol Developer API\nsmol_dev/api.py"]
    
    subgraph "API Components"
        TaskHandler["task_handler()"]
        StepHandler["step_handler()"]
        
        GenSharedDeps["_generate_shared_deps()"]
        GenFilePaths["_generate_file_paths()"]
        GenCode["_generate_code()"]
        
        StepTypes["StepTypes Enum\n- PLAN\n- SPECIFY_FILE_PATHS\n- GENERATE_CODE"]
    end
    
    API -->|"Uses"| TaskHandler
    API -->|"Uses"| StepHandler
    
    StepHandler -->|"Based on step.name"| GenSharedDeps
    StepHandler -->|"Based on step.name"| GenFilePaths
    StepHandler -->|"Based on step.name"| GenCode
    
    GenSharedDeps -->|"Uses"| CorePlan["plan()\nfrom smol_dev.prompts"]
    GenFilePaths -->|"Uses"| CoreFileSpec["specify_file_paths()\nfrom smol_dev.prompts"]
    GenCode -->|"Uses"| CoreCodeGen["generate_code()\nfrom smol_dev.prompts"]
    
    StepTypes -->|"Defines step types"| StepHandler
```

This diagram shows the component structure of the API implementation.

Sources: [smol_dev/api.py:1-93](smol_dev/api.py:1-93), [readme.md:106-162](readme.md:106-162)

## Core Process in All Modes

Regardless of which usage mode you choose, Smol Developer follows the same core three-phase process:

```mermaid
flowchart LR
    Prompt["Natural Language Prompt"]
    
    subgraph "Phase 1: Planning"
        Plan["plan()\nGenerate shared dependencies"]
    end
    
    subgraph "Phase 2: File Path Specification"
        FileSpec["specify_file_paths()\nDetermine required files"]
    end
    
    subgraph "Phase 3: Code Generation"
        CodeGen["generate_code()/generate_code_sync()\nCreate code for each file"]
    end
    
    Output["Generated Codebase"]
    
    Prompt --> Plan
    Plan -->|"shared_deps"| FileSpec
    FileSpec -->|"file_paths"| CodeGen
    CodeGen --> Output
```

The consistent three-phase architecture ensures that all usage modes provide the same capabilities, just with different interfaces.

Sources: [readme.md:18-162](readme.md:18-162)

## Integration Examples

Here's how Smol Developer integrates with external systems in each mode:

```mermaid
flowchart TD
    subgraph "External Systems"
        CLI["Command Line Interface"]
        PythonApp["Python Applications"]
        ExternalAPI["External API Clients"]
    end
    
    subgraph "Smol Developer"
        GitRepo["Git Repo Mode\nmain.py"]
        Library["Library Mode\nsmol_dev package"]
        API["API Mode\nsmol_dev/api.py"]
        
        Core["Core Functions\nsmol_dev/prompts.py"]
        
        GitRepo --> Core
        Library --> Core
        API --> Core
    end
    
    CLI -->|"Command-line arguments"| GitRepo
    PythonApp -->|"Function calls"| Library
    ExternalAPI -->|"HTTP requests"| API
    
    Core -->|"OpenAI API calls"| OpenAI["OpenAI API"]
    Core -->|"Write files"| FileSystem["File System"]
```

This diagram illustrates how Smol Developer integrates with different external systems based on the usage mode.

Sources: [readme.md:18-162](readme.md:18-162), [main.py:1-50](main.py:1-50), [smol_dev/api.py:1-93](smol_dev/api.py:1-93)

## Summary

Each usage mode has its strengths and is designed for different scenarios:

- **Git Repo Mode** is ideal for direct, hands-on experimentation with quick results.
- **Library Mode** provides the most flexibility for integrating code generation into your own applications.
- **API Mode** offers a standardized interface for remote access and integration with distributed systems.

Regardless of which mode you choose, you'll have access to the same powerful code generation capabilities. For detailed information about each mode, see the specific wiki pages: [Git Repo Mode](#3.1), [Library Mode](#3.2), and [API Mode](#3.3).

Sources: [readme.md:18-162](readme.md:18-162)

---

# Page: Git Repo Mode

# Git Repo Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [readme.md](readme.md)

</details>



This document explains how to use smol developer in "Git Repo Mode," which is the direct command-line interface for generating codebases from natural language prompts. Git Repo Mode allows you to develop applications as a human-in-the-loop, providing immediate access to the core functionality by running the repository locally.

For information about using smol developer as an importable library, see [Library Mode](#3.2). For API server usage, see [API Mode](#3.3).

## Overview

Git Repo Mode is the original and most straightforward way to use smol developer. It involves cloning the repository, installing dependencies, and running the `main.py` script with your prompt to generate code.

```mermaid
flowchart TD
    A["User"] -->|"Provides Prompt"| B["main.py"]
    B -->|"Calls"| C["smol_dev.main.main()"]
    C -->|"Phase 1"| D["Plan Generation"]
    C -->|"Phase 2"| E["File Path Specification"]
    C -->|"Phase 3"| F["Code Generation"]
    D -->|"Creates"| G["shared_deps.md"]
    E -->|"Creates"| H["List of Files"]
    F -->|"Creates"| I["Generated Codebase"]
    G -->|"Input to"| E
    G -->|"Input to"| F
    H -->|"Input to"| F
```

*Diagram: Git Repo Mode Workflow*

Sources: [readme.md:29-72](), [main.py:1-50]()

## Installation and Setup

Before using Git Repo Mode, you need to set up the repository and its dependencies:

1. Clone the repository
2. Install dependencies using Poetry
3. Set up your OpenAI API key

```bash
# Clone the repository
git clone https://github.com/smol-ai/developer.git
cd developer

# Install dependencies
poetry install

# Set up OpenAI API key
# Export your OpenAI API key as an environment variable
export OPENAI_API_KEY=your_api_key_here
```

Sources: [readme.md:31-35]()

## Basic Usage

The simplest way to use Git Repo Mode is by providing a prompt directly as a command-line argument:

```bash
python main.py "a HTML/JS/CSS Tic Tac Toe Game"
```

This will use the default model (gpt-4-0613) and generate code in the default output directory.

```mermaid
sequenceDiagram
    participant User
    participant main.py
    participant smol_dev.main
    participant OpenAI_API
    participant FileSystem
    
    User->>main.py: "python main.py 'prompt'"
    main.py->>main.py: Parse arguments
    main.py->>smol_dev.main: Call main() function
    smol_dev.main->>OpenAI_API: Request plan generation
    OpenAI_API-->>smol_dev.main: Return plan (shared_deps)
    smol_dev.main->>FileSystem: Write shared_deps.md
    smol_dev.main->>OpenAI_API: Request file path specification
    OpenAI_API-->>smol_dev.main: Return file paths
    
    loop For each file path
        smol_dev.main->>OpenAI_API: Generate code for file
        OpenAI_API-->>smol_dev.main: Return generated code
        smol_dev.main->>FileSystem: Write code to file
    end
    
    smol_dev.main-->>main.py: Complete code generation
    main.py-->>User: Done
```

*Diagram: Git Repo Mode Execution Sequence*

Sources: [main.py:11-50](), [readme.md:38-40]()

### Command Line Arguments

Git Repo Mode supports several command-line arguments:

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--prompt` | The prompt text or path to a markdown file containing the prompt | Required |
| `--model` | The OpenAI model to use | gpt-4-0613 |
| `--generate_folder_path` | The folder where generated code will be placed | "generated" |
| `--debug` | Enable debug mode for additional output | False |

Example with all arguments:

```bash
python main.py --prompt "a HTML/JS/CSS Tic Tac Toe Game" --model gpt-3.5-turbo-0613 --generate_folder_path my_game --debug True
```

Sources: [main.py:30-35](), [readme.md:38-44]()

### Using Prompt Files

For longer, more detailed prompts, you can store the prompt in a markdown file and reference it:

```bash
python main.py --prompt prompt.md
```

The system automatically detects if the prompt argument is a file path ending with `.md` and will read the prompt from that file.

This approach is recommended for complex prompts or when you want to iterate on your prompt over multiple generations.

Sources: [main.py:39-42](), [readme.md:42]()

## Workflow Architecture

Git Repo Mode follows a specific execution path through the codebase to generate the final output:

```mermaid
graph TD
    subgraph "Command Line Interface"
        A["main.py"]
    end

    subgraph "Core Functions"
        B["smol_dev.main.main()"]
        C["smol_dev.prompts.plan()"]
        D["smol_dev.prompts.specify_file_paths()"]
        E["smol_dev.prompts.generate_code_sync()"]
    end

    subgraph "Utility Functions"
        F["smol_dev.utils.generate_folder()"]
        G["smol_dev.utils.write_file()"]
    end

    subgraph "Output"
        H["shared_deps.md"]
        I["Generated Code Files"]
    end

    A -->|"Imports and calls"| B
    B -->|"Calls"| C
    B -->|"Calls"| D
    B -->|"Calls for each file"| E
    B -->|"Calls"| F
    B -->|"Calls"| G
    C -->|"Creates"| H
    D -->|"Uses"| H
    E -->|"Uses"| H
    G -->|"Writes"| I
```

*Diagram: Git Repo Mode Code Architecture*

Sources: [main.py:1-50]()

### The Code Generation Process

When using Git Repo Mode, the following process occurs:

1. **Argument Parsing**: `main.py` parses command-line arguments and reads the prompt.
2. **Planning Phase**: The system generates a plan and shared dependencies based on the prompt.
3. **File Path Specification**: The system determines what files need to be created.
4. **Code Generation**: For each file path, code is generated and written to disk.

This process leverages OpenAI's models to translate your natural language prompt into a coherent codebase.

## Human-in-the-Loop Development

Git Repo Mode is designed for an iterative development process where you:

1. Start with an initial prompt
2. Review the generated code
3. Refine your prompt based on what works and what doesn't
4. Regenerate the code with the improved prompt

This loop continues until you achieve the desired results, after which you can take over the codebase and continue development manually.

Table of Iterative Development Process:

| Step | Description | Example Action |
|------|-------------|----------------|
| 1 | Create initial prompt | Write "a HTML/JS/CSS Tic Tac Toe Game" |
| 2 | Generate code | Run `python main.py "a HTML/JS/CSS Tic Tac Toe Game"` |
| 3 | Review and test | Open the generated files and test functionality |
| 4 | Identify issues | Notice missing game restart feature |
| 5 | Refine prompt | Add "with a restart button after game ends" to prompt |
| 6 | Regenerate code | Run with updated prompt |
| 7 | Repeat until satisfied | Continue refining until the code meets requirements |

Sources: [readme.md:45-71]()

## Example Usage

Here's a complete example of using Git Repo Mode to generate a Tic Tac Toe game:

```bash
# Clone the repository
git clone https://github.com/smol-ai/developer.git
cd developer
poetry install

# Generate a Tic Tac Toe game
python main.py "a HTML/JS/CSS Tic Tac Toe Game with the following features:
- 3x3 grid
- X goes first, then O
- Detect when a player has won
- Show a message when game is over
- Add a restart button
- Use a clean, modern design with animations"
```

After running this command, you'll find the generated code in the `generated` directory (or your specified output directory).

Sources: [readme.md:38-40](), [main.py:15-25]()

## Debugging

When you encounter issues with the generated code, you can enable debug mode for more verbose output:

```bash
python main.py --prompt prompt.md --debug True
```

Additionally, a powerful debugging technique is to include error messages in your prompt. For example, if your generated code has a syntax error, you can add that error message to your prompt and regenerate the code.

Sources: [readme.md:43-44](), [readme.md:66-67]()

## Relationship to Other Modes

Git Repo Mode is one of three ways to use smol developer:

```mermaid
graph TD
    A["Smol Developer"]
    B["Git Repo Mode\n(main.py)"]
    C["Library Mode\n(import smol_dev)"]
    D["API Mode\n(Agent Protocol)"]
    
    A -->|"Direct CLI usage"| B
    A -->|"Import into Python"| C
    A -->|"HTTP API access"| D
    
    subgraph "Direct Control"
        B
    end
    
    subgraph "Programmatic Integration"
        C
    end
    
    subgraph "Remote Access"
        D
    end
```

*Diagram: Smol Developer Usage Modes*

Sources: [readme.md:27-162]()

While Git Repo Mode provides a straightforward way to use smol developer directly, Library Mode allows you to integrate its functionality into your own applications, and API Mode enables remote access through standardized endpoints.

---

# Page: Library Mode

# Library Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



This document covers the usage of Smol Developer as a Python library, allowing you to programmatically integrate code generation capabilities into your own applications. If you're looking for using Smol Dev directly from the command line, see [Git Repo Mode](#3.1), or for API-based integration, see [API Mode](#3.3).

## Overview

Library Mode provides a programmatic interface to Smol Developer's code generation pipeline, allowing you to import the package and use its functions directly in your Python code. This mode is particularly useful for:

- Integrating code generation into existing applications
- Creating custom workflows around code generation
- Building tools that leverage Smol Developer's capabilities

```mermaid
flowchart TD
    A["Your Python Application"] -->|"import smol_dev"| B["Smol Dev Library"]
    B --> C["plan()"]
    B --> D["specify_file_paths()"]
    B --> E["generate_code_sync()"]
    C --> F["OpenAI API"]
    D --> F
    E --> F
    F --> G["Generated Code"]
```

**Diagram: Library Mode Integration Flow**

Sources: [smol_dev/__init__.py:1-3](), [smol_dev/prompts.py:2-16]()

## Installation

To use Smol Developer as a library, you'll need to install the `smol_dev` package:

```bash
pip install smol_dev
```

The package requires Python 3.10 or newer and has dependencies on `openai`, `openai-function-call`, `tenacity`, and `agent-protocol`.

Sources: [pyproject.toml:1-28]()

## Core Components

The Smol Developer library exposes several core functions that correspond to the three-phase architecture described in [Core Architecture](#1.1):

```mermaid
classDiagram
    class "smol_dev" {
        +plan()
        +specify_file_paths()
        +generate_code()
        +generate_code_sync()
    }
    class "Main Interface" {
        +main()
    }
    "Main Interface" --> "smol_dev" : uses
    
    class "Planning Phase" {
        +plan(prompt, stream_handler, model, extra_messages)
    }
    class "File Path Specification Phase" {
        +specify_file_paths(prompt, plan, model)
    }
    class "Code Generation Phase" {
        +generate_code(prompt, plan, current_file, stream_handler, model)
        +generate_code_sync(prompt, plan, current_file, stream_handler, model)
    }
    "smol_dev" --> "Planning Phase" : implements
    "smol_dev" --> "File Path Specification Phase" : implements
    "smol_dev" --> "Code Generation Phase" : implements
```

**Diagram: Library Mode Core Components**

Sources: [smol_dev/__init__.py:1-3](), [smol_dev/prompts.py:62-185]()

### Planning Phase Function

The `plan()` function takes a natural language prompt and creates a high-level plan for the code generation:

```python
def plan(prompt: str, stream_handler: Optional[Callable[[bytes], None]] = None, 
         model: str='gpt-3.5-turbo-0613', extra_messages: List[Any] = []) -> str:
```

This function returns a markdown-formatted string containing the plan, which includes a description of files to be created and their structure.

Sources: [smol_dev/prompts.py:62-99]()

### File Path Specification Phase Function

The `specify_file_paths()` function determines what files need to be created:

```python
def specify_file_paths(prompt: str, plan: str, model: str = 'gpt-3.5-turbo-0613') -> List[str]:
```

This function returns a list of file paths that will be generated based on the prompt and plan.

Sources: [smol_dev/prompts.py:35-59]()

### Code Generation Phase Functions

The `generate_code()` and `generate_code_sync()` functions generate the actual code for each file:

```python
async def generate_code(prompt: str, plan: str, current_file: str, 
                       stream_handler: Optional[Callable[Any, Any]] = None,
                       model: str = 'gpt-3.5-turbo-0613') -> str:
```

```python
def generate_code_sync(prompt: str, plan: str, current_file: str,
                      stream_handler: Optional[Callable[Any, Any]] = None,
                      model: str = 'gpt-3.5-turbo-0613') -> str:
```

These functions return the generated code as a string. The `generate_code()` function is asynchronous, while `generate_code_sync()` provides a synchronous wrapper.

Sources: [smol_dev/prompts.py:102-185]()

### High-Level Interface

The library also provides a high-level `main()` function that orchestrates the entire process:

```python
def main(prompt, generate_folder_path="generated", debug=False, model: str = defaultmodel):
```

This function takes a prompt, generates a plan, specifies file paths, and generates code for each file.

Sources: [smol_dev/main.py:11-72]()

## Basic Usage

Here's a simple example of how to use Smol Developer as a library:

```python
import smol_dev

# Generate a complete application from a prompt
smol_dev.main(
    prompt="Create a simple Flask web app with a form that submits user data to a SQLite database",
    generate_folder_path="my_generated_app",
    model="gpt-4-0613"
)
```

For more fine-grained control, you can use the individual functions:

```python
import smol_dev

# Generate a plan
plan_text = smol_dev.plan(
    prompt="Create a simple Flask web app with a form that submits user data to a SQLite database",
    model="gpt-4-0613"
)

# Specify file paths
file_paths = smol_dev.specify_file_paths(
    prompt="Create a simple Flask web app with a form that submits user data to a SQLite database",
    plan=plan_text,
    model="gpt-4-0613"
)

# Generate code for each file
for file_path in file_paths:
    code = smol_dev.generate_code_sync(
        prompt="Create a simple Flask web app with a form that submits user data to a SQLite database",
        plan=plan_text,
        current_file=file_path,
        model="gpt-4-0613"
    )
    # Do something with the generated code
    print(f"Generated code for {file_path}:")
    print(code)
```

Sources: [smol_dev/main.py:11-72](), [smol_dev/prompts.py:62-185]()

## Advanced Usage

### Stream Handlers

All core functions support a `stream_handler` parameter, which allows you to process the output stream as it's generated. This is useful for displaying progress or logging:

```python
def my_stream_handler(chunk):
    # Display the chunk in the console
    print(chunk.decode('utf-8'), end='')
    
# Use the stream handler with the plan function
plan_text = smol_dev.plan(
    prompt="Create a simple Flask web app...",
    stream_handler=my_stream_handler
)
```

The stream handler receives chunks of bytes that can be processed as needed.

Sources: [smol_dev/prompts.py:62-99](), [smol_dev/main.py:21-31]()

### Custom Models

You can specify which OpenAI model to use for each function through the `model` parameter:

```python
# Use GPT-4 for planning
plan_text = smol_dev.plan(
    prompt="Create a complex React application...",
    model="gpt-4-0613"
)

# Use GPT-3.5 for simpler code generation tasks
code = smol_dev.generate_code_sync(
    prompt="Create a complex React application...",
    plan=plan_text,
    current_file="src/components/Button.jsx",
    model="gpt-3.5-turbo-0613"
)
```

Sources: [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:62-99](), [smol_dev/prompts.py:102-185]()

## Integration Patterns

### Embedding in Web Applications

You can integrate Smol Developer into web applications to provide code generation as a service:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Web App" as W
    participant "smol_dev.main()" as S
    participant "OpenAI API" as O
    
    U->>W: Submit prompt
    W->>S: Call with prompt
    S->>O: Request plan
    O-->>S: Return plan
    S->>O: Request file paths
    O-->>S: Return file paths
    loop For each file
        S->>O: Request code generation
        O-->>S: Return generated code
        S->>S: Write to file
    end
    S-->>W: Complete notification
    W-->>U: Provide download link
```

**Diagram: Web Application Integration Sequence**

Sources: [smol_dev/main.py:11-72]()

### Building Developer Tools

Smol Developer can be integrated into developer tools as a code generation engine:

```mermaid
flowchart LR
    A["IDE Plugin"] -->|"Calls"| B["smol_dev Library"]
    B -->|"plan()"| C["Planning"]
    B -->|"specify_file_paths()"| D["File Structure"]
    B -->|"generate_code_sync()"| E["Code Generation"]
    C --> F["OpenAI API"]
    D --> F
    E --> F
    F --> G["Generated Code"]
    G --> H["IDE File System"]
```

**Diagram: IDE Plugin Integration**

Sources: [smol_dev/__init__.py:1-3](), [smol_dev/prompts.py:35-185]()

## Performance Considerations

When using Smol Developer as a library, consider the following performance aspects:

| Function | Typical Response Time | Token Usage | Considerations |
|----------|------------------------|-------------|----------------|
| `plan()` | 5-30 seconds | Medium-High | More complex prompts require more tokens |
| `specify_file_paths()` | 3-10 seconds | Low-Medium | Simple function with focused output |
| `generate_code_sync()` | 10-60+ seconds per file | High | Code complexity and file size impact performance |

The library uses retry logic with exponential backoff for API calls, which helps handle transient errors:

```python
@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(6))
async def generate_code(...):
    # Function implementation
```

Sources: [smol_dev/prompts.py:102-185]()

## Conclusion

Library Mode provides a flexible way to integrate Smol Developer's code generation capabilities into your own applications. By using the exposed functions directly, you can create custom workflows that leverage the power of AI-driven code generation.

For more complex use cases or if you need to expose the functionality to external systems, consider using [API Mode](#3.3) instead.

---

# Page: API Mode

# API Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [readme.md](readme.md)
- [smol_dev/api.py](smol_dev/api.py)

</details>



This document explains how to use smol developer in API Mode, which allows you to expose the code generation capabilities as a standardized API server that can be accessed remotely. API Mode is particularly useful when you need to integrate smol developer's code generation capabilities into other systems, services, or when you want to run it as a standalone service.

For information about other usage modes, see [Git Repo Mode](#3.1) and [Library Mode](#3.2).

## 1. Overview of API Mode

API Mode in smol developer implements the [Agent Protocol](https://github.com/e2b-dev/agent-protocol) standard, providing a consistent way to interact with the code generation capabilities through HTTP requests. This enables remote clients to:

1. Submit prompts for code generation
2. Track the progress of code generation tasks
3. Retrieve the generated code files

```mermaid
flowchart TD
    subgraph "API Mode Architecture"
        A["Client"] -->|"1. POST /agent/tasks"|B["Agent Protocol API"]
        A -->|"2. POST /agent/tasks/{task_id}/steps"|B
        B -->|"Uses"|C["smol_dev Core"]
        C -->|"Plan"|D["Generate shared dependencies"]
        C -->|"Specify"|E["Generate file paths"]
        C -->|"Generate"|F["Generate code for each file"]
        B -->|"Returns"|G["Generated Files as Artifacts"]
    end
```

Sources: [readme.md:106-162](), [smol_dev/api.py:8-9]()

## 2. Setting Up the API Server

### Requirements

Before running the API server, ensure you have:
- Installed smol developer with all dependencies
- Set up the necessary environment variables (e.g., OpenAI API key)

### Starting the Server

You can start the API server using either of these commands:

```bash
poetry run api
```

Or directly with Python:

```bash
python smol_dev/api.py
```

The server will start and listen on port 8000 by default.

Sources: [readme.md:107-114]()

## 3. API Components and Flow

The API implementation follows a structured flow divided into specific steps, each handling a different phase of the code generation process.

```mermaid
sequenceDiagram
    participant Client
    participant "Agent Protocol API" as API
    participant "Task Handler" as TaskHandler
    participant "Step Handler" as StepHandler
    participant "Plan Generator" as Plan
    participant "File Path Generator" as FilePaths
    participant "Code Generator" as Code
    
    Client->>API: Create Task (POST /agent/tasks)
    API->>TaskHandler: task_handler(task)
    TaskHandler->>API: Create initial PLAN step
    
    Client->>API: Execute Step (POST /agent/tasks/{id}/steps)
    API->>StepHandler: step_handler(step)
    
    alt Step is PLAN
        StepHandler->>Plan: _generate_shared_deps(step)
        Plan-->>StepHandler: Return shared dependencies
        StepHandler->>API: Create SPECIFY_FILE_PATHS step
    else Step is SPECIFY_FILE_PATHS
        StepHandler->>FilePaths: _generate_file_paths(task, step)
        FilePaths-->>StepHandler: Return file paths
        StepHandler->>API: Create Generate Code steps for each file
    else Step is Generate Code
        StepHandler->>Code: _generate_code(task, step)
        Code-->>StepHandler: Return generated code
        StepHandler->>API: Create Artifact
    end
    
    API-->>Client: Return step results
```

Sources: [smol_dev/api.py:10-93]()

### Step Types

The API implements three primary step types that correspond to the core phases of smol developer's code generation process:

| Step Type | Function | Purpose |
|-----------|----------|---------|
| `PLAN` | `_generate_shared_deps()` | Creates a plan and shared dependencies based on the prompt |
| `SPECIFY_FILE_PATHS` | `_generate_file_paths()` | Determines which files need to be created |
| `GENERATE_CODE` | `_generate_code()` | Generates code for each specified file |

Sources: [smol_dev/api.py:11-14](), [smol_dev/api.py:17-73]()

## 4. API Endpoints and Usage

The API Mode provides endpoints following the Agent Protocol standard.

```mermaid
classDiagram
    class "API Endpoints" {
        POST /agent/tasks
        POST /agent/tasks/{task_id}/steps
        GET /agent/tasks/{task_id}
        GET /agent/tasks/{task_id}/steps/{step_id}
        GET /agent/tasks/{task_id}/artifacts/{artifact_id}
    }
    
    class "Task" {
        task_id: string
        input: string
        artifacts: Artifact[]
    }
    
    class "Step" {
        step_id: string
        task_id: string
        name: StepTypes
        output: string
        additional_properties: object
    }
    
    class "Artifact" {
        artifact_id: string
        step_id: string
        task_id: string
        file_name: string
        relative_path: string
    }
    
    "API Endpoints" --> "Task" : creates/returns
    "API Endpoints" --> "Step" : creates/returns
    "API Endpoints" --> "Artifact" : returns
```

Sources: [smol_dev/api.py:8-90](), [readme.md:117-162]()

### Creating a Task

To create a new code generation task, send a POST request to the `/agent/tasks` endpoint:

```bash
curl --request POST \
  --url http://localhost:8000/agent/tasks \
  --header 'Content-Type: application/json' \
  --data '{
	"input": "Write simple script in Python. It should write '\''Hello world!'\'' to hi.txt"
}'
```

The response will include a `task_id` that you'll need for subsequent requests:

```json
{
  "input": "Write simple script in Python. It should write 'Hello world!' to hi.txt",
  "task_id": "d2c4e543-ae08-4a97-9ac5-5f9a4459cb19",
  "artifacts": []
}
```

Sources: [readme.md:118-131]()

### Executing Steps

After creating a task, you can execute steps of the code generation process by sending a POST request to the `/agent/tasks/{task_id}/steps` endpoint:

```bash
curl --request POST \
  --url http://localhost:8000/agent/tasks/<task-id>/steps
```

Each execution will process one step of the task, following this sequence:
1. Generate shared dependencies (PLAN step)
2. Specify file paths (SPECIFY_FILE_PATHS step)
3. Generate code for each file (multiple GENERATE_CODE steps)

You'll need to execute multiple step requests to complete the entire process.

Sources: [readme.md:133-138](), [smol_dev/api.py:77-90]()

## 5. Integration with Client Libraries

You can also use client libraries to interact with the API. For example, using the Python client library from Agent Protocol:

```python
from agent_protocol_client import AgentApi, ApiClient, TaskRequestBody

async with ApiClient() as api_client:
    # Create an instance of the API class
    api_instance = AgentApi(api_client)
    task_request_body = TaskRequestBody(input=prompt)

    task = await api_instance.create_agent_task(
        task_request_body=task_request_body
    )
    task_id = task.task_id
    response = await api_instance.execute_agent_task_step(task_id=task_id)
```

Sources: [readme.md:142-161]()

## 6. Technical Implementation Details

The API implementation in smol developer is built on the Agent Protocol framework and consists of three main components:

```mermaid
flowchart TB
    subgraph "API Implementation Components"
        A["Agent.setup_agent()"] -->|"Initializes"|B["task_handler()"]
        A -->|"Initializes"|C["step_handler()"]
        
        C -->|"Handles PLAN steps"|D["_generate_shared_deps()"]
        C -->|"Handles SPECIFY_FILE_PATHS steps"|E["_generate_file_paths()"]
        C -->|"Handles code generation steps"|F["_generate_code()"]
        
        D -->|"Uses"|G["plan()"]
        E -->|"Uses"|H["specify_file_paths()"]
        F -->|"Uses"|I["generate_code()"]
        
        G -->|"From"|J["smol_dev.prompts"]
        H -->|"From"|J
        I -->|"From"|J
    end
```

Sources: [smol_dev/api.py:1-93]()

### Task and Step Handlers

The `task_handler` function initiates the code generation process by creating the first step (PLAN). When each step is executed, the `step_handler` function determines which specialized handler to call based on the step type:

```
task_handler -> Creates PLAN step
step_handler -> Routes to appropriate handler function:
  - For PLAN steps: _generate_shared_deps
  - For SPECIFY_FILE_PATHS steps: _generate_file_paths
  - For code generation steps: _generate_code
```

Sources: [smol_dev/api.py:77-93]()

### Code Generation Flow in API Context

The API mode adapts the core smol developer code generation process to a step-by-step API workflow:

1. `_generate_shared_deps`: Calls the `plan` function from smol_dev.prompts with the task input prompt. It creates a new step for file path specification and returns the generated shared dependencies.

2. `_generate_file_paths`: Calls the `specify_file_paths` function with the prompt and shared dependencies. It creates a new step for each file that needs to be generated.

3. `_generate_code`: Calls the `generate_code` function to generate code for a specific file. It writes the generated code to the workspace and creates an artifact that can be retrieved by the client.

Sources: [smol_dev/api.py:17-73]()

## 7. Conclusion

API Mode allows smol developer to be used as a standalone service or integrated into larger systems through a standardized API interface. By implementing the Agent Protocol standard, it provides a structured way to interact with the code generation capabilities through well-defined endpoints and response formats.

For many use cases, API Mode provides the most flexible integration option, allowing you to build custom applications that leverage smol developer's code generation capabilities without having to directly interact with the Python codebase.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/api.py](smol_dev/api.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



This document provides a technical deep-dive into the core components of the Smol Developer system. It describes the internal architecture, key modules, and how they interact to transform a natural language prompt into a complete codebase. For a high-level overview of the system architecture, see [Core Architecture](#1.1).

## Component Overview

Smol Developer is built on a modular architecture with clearly defined components that handle different aspects of the code generation pipeline. 

```mermaid
graph TD
    subgraph "Core Components"
        direction TB
        PM["Prompt Management<br/>(prompts.py)"] --> |uses| OAI["OpenAI API"]
        CP["Core Pipeline<br/>(main.py)"] --> |calls| PM
        CP --> |uses| UL["Utils<br/>(utils.py)"]
        
        API["API Integration<br/>(api.py)"] --> |calls| PM
        API --> |uses| UL
        API --> |implements| AP["Agent Protocol"]
        
        CLI["CLI Interface<br/>(main.py at root)"] --> |calls| CP
    end

    subgraph "Entry Points"
        E1["Command Line"] --> CLI
        E2["Python Library"] --> CP
        E3["API Server"] --> API
    end

    subgraph "Outputs"
        CP --> O1["Generated<br/>Codebase"]
        API --> O2["API<br/>Response"]
    end
```

Sources: [smol_dev/prompts.py](), [smol_dev/main.py](), [smol_dev/api.py](), [main.py]()

## Prompt Management

The Prompt Management component is responsible for interacting with the OpenAI API to generate different aspects of the codebase. It's implemented in `prompts.py` and contains the core logic for converting natural language into structured code.

### Key Functions

```mermaid
flowchart TD
    subgraph "prompts.py"
        direction TB
        plan["plan()"] -->|"Generates"| shared_deps["Shared Dependencies"]
        specify_file_paths["specify_file_paths()"] -->|"Generates"| file_paths["File Paths"]
        generate_code["generate_code()"] -->|"Generates"| code["Code Content"]
        generate_code_sync["generate_code_sync()"] -->|"Wraps"| generate_code
    end
    
    plan -->|"Input to"| specify_file_paths
    shared_deps -->|"Input to"| specify_file_paths
    shared_deps -->|"Input to"| generate_code
    file_paths -->|"Input to"| generate_code
```

Sources: [smol_dev/prompts.py:62-99](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-178](), [smol_dev/prompts.py:181-185]()

### Function Details

1. **plan(prompt, stream_handler, model)**
   - Purpose: Generate a plan for the codebase based on user prompt
   - Input: Natural language prompt
   - Output: Markdown document describing shared dependencies
   - Implementation: Uses OpenAI ChatCompletion with streaming
   - Located at: [smol_dev/prompts.py:62-99]()

2. **specify_file_paths(prompt, plan, model)**
   - Purpose: Determine which files need to be generated
   - Input: User prompt and the plan generated previously
   - Output: List of file paths to generate
   - Implementation: Uses OpenAI Function Calling
   - Located at: [smol_dev/prompts.py:35-59]()

3. **generate_code(prompt, plan, current_file, stream_handler, model)**
   - Purpose: Generate code for a specific file
   - Input: User prompt, plan, and file path
   - Output: Code content for the specified file
   - Implementation: Asynchronous function using OpenAI ChatCompletion with streaming
   - Includes retry logic using tenacity
   - Located at: [smol_dev/prompts.py:102-178]()

4. **generate_code_sync(prompt, plan, current_file, stream_handler, model)**
   - Purpose: Synchronous wrapper for generate_code
   - Located at: [smol_dev/prompts.py:181-185]()

Sources: [smol_dev/prompts.py]()

## Core Pipeline

The Core Pipeline orchestrates the three-phase approach of Smol Developer, managing the flow from planning to code generation. It's implemented in `main.py` within the `smol_dev` package.

```mermaid
sequenceDiagram
    participant "Main Function" as main
    participant "Plan" as plan
    participant "Specify File Paths" as paths
    participant "Generate Code" as code
    participant "File System" as fs
    
    main->>plan: plan(prompt)
    plan-->>main: shared_deps
    main->>fs: write_file("shared_deps.md")
    
    main->>paths: specify_file_paths(prompt, shared_deps)
    paths-->>main: file_paths
    
    loop For each file_path
        main->>code: generate_code_sync(prompt, shared_deps, file_path)
        code-->>main: code_content
        main->>fs: write_file(file_path, code_content)
    end
```

The `main` function in `smol_dev/main.py` implements this pipeline:

1. Creates output directory with `generate_folder`
2. Generates shared dependencies with `plan`
3. Determines file paths with `specify_file_paths`
4. Iterates through file paths and generates code with `generate_code_sync`
5. Writes all output to files with `write_file`

Sources: [smol_dev/main.py:11-73]()

## API Integration

The API Integration component provides an HTTP interface to the Smol Developer functionality using the Agent Protocol. This allows for remote interaction with the system.

```mermaid
graph TD
    subgraph "Agent Protocol API"
        task_handler["task_handler()"] -->|"Creates initial step"| StepTypes.PLAN
        
        step_handler["step_handler()"] -->|"Routes based on step type"| step_type{"Step Type"}
        
        step_type -->|"PLAN"| _generate_shared_deps["_generate_shared_deps()"]
        step_type -->|"SPECIFY_FILE_PATHS"| _generate_file_paths["_generate_file_paths()"]
        step_type -->|"Others"| _generate_code["_generate_code()"]
        
        _generate_shared_deps -->|"Calls"| plan["plan()"]
        _generate_file_paths -->|"Calls"| specify_file_paths["specify_file_paths()"]
        _generate_code -->|"Calls"| generate_code["generate_code()"]
    end
    
    Agent["Agent.setup_agent()"] -->|"Registers"| task_handler
    Agent -->|"Registers"| step_handler
```

Key components:

1. **StepTypes Enum** 
   - Defines the different step types in the workflow
   - Located at: [smol_dev/api.py:11-14]()

2. **Task and Step Handlers**
   - `task_handler`: Initializes tasks and creates the first step
   - `step_handler`: Routes steps to the appropriate handler based on type
   - Located at: [smol_dev/api.py:77-90]()

3. **Step-specific Functions**
   - `_generate_shared_deps`: Generates the plan/shared dependencies
   - `_generate_file_paths`: Determines file paths to generate
   - `_generate_code`: Generates code for a specific file
   - Located at: [smol_dev/api.py:17-74]()

Sources: [smol_dev/api.py]()

## CLI Interface

The CLI Interface provides command-line access to Smol Developer functionality. It's implemented in the root `main.py` file and serves as the primary entry point for users.

```mermaid
graph TD
    subgraph "CLI Interface"
        main_py["main.py"] -->|"Parses"| args["Command Line Arguments"]
        main_py -->|"Reads"| prompt_file["Prompt File (if .md)"]
        main_py -->|"Calls"| main_function["main() in smol_dev/main.py"]
    end
    
    args -->|"Provides"| prompt["--prompt"]
    args -->|"Provides"| model["--model"]
    args -->|"Provides"| output_path["--generate_folder_path"]
    args -->|"Provides"| debug["--debug"]
    
    prompt -->|"Input to"| main_function
    model -->|"Input to"| main_function
    output_path -->|"Input to"| main_function
    debug -->|"Input to"| main_function
```

Key features:

1. **Command-line Argument Parsing**
   - Uses argparse to handle command-line options
   - Supports arguments for prompt, model, output path, and debug mode
   - Located at: [main.py:30-35]()

2. **Prompt Input Flexibility**
   - Accepts prompts directly as text or from a Markdown file
   - Located at: [main.py:40-42]()

3. **Main Function Invocation**
   - Calls the main function from `smol_dev/main.py` with parsed arguments
   - Located at: [main.py:46-50]()

Sources: [main.py]()

## Component Integration

The following diagram illustrates how the different components integrate to form the complete Smol Developer system, from natural language input to generated code output:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        prompt["User Prompt"]
    end
    
    subgraph "Code Entity Space"
        subgraph "smol_dev/prompts.py"
            plan_function["plan()"]
            specify_file_paths_function["specify_file_paths()"]
            generate_code_function["generate_code()/generate_code_sync()"]
        end
        
        subgraph "smol_dev/main.py"
            main_function["main()"]
        end
        
        subgraph "smol_dev/api.py"
            task_handler_function["task_handler()"]
            step_handler_function["step_handler()"]
        end
        
        subgraph "Outputs"
            shared_deps["shared_deps.md"]
            file_list["List of Files"]
            generated_code["Generated Code Files"]
        end
    end
    
    prompt -->|"Input to"| plan_function
    prompt -->|"Input to"| specify_file_paths_function
    prompt -->|"Input to"| generate_code_function
    
    plan_function -->|"Produces"| shared_deps
    shared_deps -->|"Input to"| specify_file_paths_function
    specify_file_paths_function -->|"Produces"| file_list
    
    file_list -->|"Iterates through"| generate_code_function
    shared_deps -->|"Input to"| generate_code_function
    generate_code_function -->|"Produces"| generated_code
    
    main_function -->|"Orchestrates"| plan_function
    main_function -->|"Orchestrates"| specify_file_paths_function
    main_function -->|"Orchestrates"| generate_code_function
    
    task_handler_function -->|"Initiates"| step_handler_function
    step_handler_function -->|"Calls"| plan_function
    step_handler_function -->|"Calls"| specify_file_paths_function
    step_handler_function -->|"Calls"| generate_code_function
```

Sources: [smol_dev/prompts.py](), [smol_dev/main.py](), [smol_dev/api.py](), [main.py]()

## Data Flow Between Components

The following table summarizes the key data objects passed between components:

| Data Object | Created By | Consumed By | Purpose |
|-------------|------------|-------------|---------|
| `prompt` | User | `plan()`, `specify_file_paths()`, `generate_code()` | Initial description of desired application |
| `shared_deps` | `plan()` | `specify_file_paths()`, `generate_code()` | Describes shared dependencies, application structure, and overall plan |
| `file_paths` | `specify_file_paths()` | `main()`, `generate_code()` | List of files to be generated |
| `code` | `generate_code()` | File system | Actual code content for each file |
| `StepTypes` | API definition | `step_handler()` | Defines workflow stages in the API |

Sources: [smol_dev/prompts.py](), [smol_dev/main.py](), [smol_dev/api.py]()

## OpenAI API Integration

A critical aspect of Smol Developer is its interaction with the OpenAI API. The system leverages several OpenAI features:

1. **ChatCompletion API**
   - Used by all core functions (`plan`, `specify_file_paths`, `generate_code`)
   - Configured with specific system prompts for each phase
   - Located at: [smol_dev/prompts.py:63-83](), [smol_dev/prompts.py:36-57](), [smol_dev/prompts.py:108-157]()

2. **Function Calling**
   - Used by `specify_file_paths` to structure the output as a list of files
   - Implemented using `openai_function` decorator
   - Located at: [smol_dev/prompts.py:26-32](), [smol_dev/prompts.py:35-59]()

3. **Streaming Responses**
   - Used by `plan` and `generate_code` to process responses incrementally
   - Allows for real-time display of generation progress
   - Located at: [smol_dev/prompts.py:66](), [smol_dev/prompts.py:110]()

4. **Retry Logic**
   - Uses tenacity library to implement exponential backoff for API call retries
   - Located at: [smol_dev/prompts.py:102]()

Sources: [smol_dev/prompts.py]()

## System Prompt Design

The system's effectiveness relies heavily on well-crafted prompts. The core system prompt is defined as:

```
You are a top tier AI developer who is trying to write a program that will generate code for the user based on their intent.
Do not leave any todos, fully implement every feature requested.

When writing code, add comments to explain what you intend to do and why it aligns with the program plan and specific instructions from the original prompt.
```

This prompt is then extended with phase-specific instructions for:

1. **Planning**: Instructs the model to create a plan in GitHub Markdown with YAML descriptions of files
2. **File Path Specification**: Directs the model to return a list of files to generate
3. **Code Generation**: Provides detailed instructions on generating valid code without code fences

Sources: [smol_dev/prompts.py:18-23](), [smol_dev/prompts.py:70-74](), [smol_dev/prompts.py:114-123](), [smol_dev/prompts.py:137-153]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [prompt.md](prompt.md)
- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



## Purpose and Scope

This document details the prompt engineering techniques used in the smol-ai/developer system to translate natural language user prompts into complete codebases. It covers how prompts are constructed, formatted, and processed through the code generation pipeline stages, focusing on the technical aspects of prompt design and implementation.

For information about the overall code generation process, see [Core Architecture](#1.1).

## System Prompt Foundation

At the core of smol dev's prompt engineering is a consistent system prompt that establishes the AI's role and guides all interactions:

```
You are a top tier AI developer who is trying to write a program that will generate code for the user based on their intent.
Do not leave any todos, fully implement every feature requested.

When writing code, add comments to explain what you intend to do and why it aligns with the program plan and specific instructions from the original prompt.
```

This system prompt is used as the foundation for all subsequent prompts in the generation pipeline.

Sources: [smol_dev/prompts.py:18-23]()

## Prompt Functions Overview

The system employs three specialized prompt functions that work in sequence to transform user requirements into code:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `plan()` | Generate high-level codebase blueprint | User prompt | Markdown plan with shared dependencies |
| `specify_file_paths()` | Determine file structure | User prompt, plan | List of file paths to generate |
| `generate_code()` | Create code for each file | User prompt, plan, file path | Actual code content |

Sources: [smol_dev/prompts.py:62-99](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-178]()

## Prompt Flow Architecture

```mermaid
flowchart TD
    User["User"] --> |"Natural Language Prompt"| PlanPrompt["plan() Function"]
    
    subgraph "Prompt Processing Pipeline"
        PlanPrompt --> |"OpenAI API Call"| PlanResult["shared_deps.md"]
        PlanResult --> FilePathsPrompt["specify_file_paths() Function"]
        FilePathsPrompt --> |"OpenAI API Call"| FilePathsResult["List of File Paths"]
        
        PlanResult --> CodePrompt["generate_code() Function"]
        FilePathsResult --> |"For each file"| CodePrompt
        CodePrompt --> |"OpenAI API Call"| GeneratedCode["Generated Code"]
    end
    
    GeneratedCode --> Codebase["Complete Codebase"]
```

Sources: [smol_dev/prompts.py:62-99](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-178](), [smol_dev/main.py:11-72]()

## Planning Phase Prompt Engineering

### Structure and Components

The `plan()` function constructs a prompt with these components:

```mermaid
graph TD
    subgraph "plan() Function"
        SysMsg["System Message"] --> |"Contains"| SysPrompt["SMOL_DEV_SYSTEM_PROMPT"]
        SysMsg --> |"Contains"| PlanInstr["GitHub Markdown + YAML Instructions"]
        
        UserMsg["User Message"] --> |"Contains"| PromptPrefix["'the app prompt is:'"]
        UserMsg --> |"Contains"| UserReq["User's Requirements"]
        
        SysMsg --> OpenAICall["OpenAI API Call"]
        UserMsg --> OpenAICall
        OpenAICall --> |"Streams"| PlanOutput["Markdown Plan"]
    end
```

Sources: [smol_dev/prompts.py:62-99]()

### Implementation Details

The planning prompt includes specific instructions to:
1. Write a plan using GitHub Markdown syntax
2. Begin with a YAML description of new files
3. Describe code structure, variables, schemas, DOM elements, and function names

```python
# Key part of the planning prompt
"""
In response to the user's prompt, write a plan using GitHub Markdown syntax. Begin with a YAML description of the new files that will be created.
In this plan, please name and briefly describe the structure of code that will be generated, including, for each file we are generating, what variables they export, data schemas, id names of every DOM elements that javascript functions will use, message names, and function names.
Respond only with plans following the above schema.
"""
```

Sources: [smol_dev/prompts.py:70-75]()

## File Path Specification Prompt Engineering

### Structure and Components

The `specify_file_paths()` function uses OpenAI's function calling capability to ensure structured output:

```mermaid
graph TD
    subgraph "specify_file_paths() Function"
        SysMsg["System Message"] --> |"Contains"| SysPrompt["SMOL_DEV_SYSTEM_PROMPT"]
        SysMsg --> |"Contains"| FileInstr["File Paths Instructions"]
        
        UserMsg1["User Message 1"] --> |"Contains"| PromptPrefix["'I want a:'"]
        UserMsg1 --> |"Contains"| UserReq["User's Requirements"]
        
        UserMsg2["User Message 2"] --> |"Contains"| PlanPrefix["'The plan we have agreed on is:'"]
        UserMsg2 --> |"Contains"| PlanContent["Plan from previous step"]
        
        SysMsg --> OpenAICall["OpenAI API Call"]
        UserMsg1 --> OpenAICall
        UserMsg2 --> OpenAICall
        
        OpenAICall --> |"Uses"| FilePaths["file_paths() Function"]
        FilePaths --> |"Returns"| FileList["List of File Paths"]
    end
```

Sources: [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:26-32]()

### Implementation Details

The file path specification uses OpenAI function calling to ensure the output is a structured list:

```python
# Function definition for file paths
@openai_function
def file_paths(files_to_edit: List[str]) -> List[str]:
    """
    Construct a list of strings.
    """
    return files_to_edit

# Key part of the file paths prompt
"""
Given the prompt and the plan, return a list of strings corresponding to the new files that will be generated.
"""
```

Sources: [smol_dev/prompts.py:26-32](), [smol_dev/prompts.py:43-46]()

## Code Generation Prompt Engineering

### Structure and Components

The `generate_code()` function uses the most detailed prompt structure to produce clean, valid code:

```mermaid
graph TD
    subgraph "generate_code() Function"
        SysMsg["System Message"] --> |"Contains"| SysPrompt["SMOL_DEV_SYSTEM_PROMPT"]
        SysMsg --> |"Contains"| CodeInstr["File-specific Code Instructions"]
        
        UserMsg1["User Message 1"] --> |"Contains"| PlanPrefix["'the plan we have agreed on is:'"]
        UserMsg1 --> |"Contains"| PlanContent["Plan from first step"]
        
        UserMsg2["User Message 2"] --> |"Contains"| PromptPrefix["'the app prompt is:'"]
        UserMsg2 --> |"Contains"| UserReq["User's Requirements"]
        
        UserMsg3["User Message 3"] --> |"Contains"| FormatRules["Code Formatting Rules"]
        
        SysMsg --> OpenAICall["OpenAI API Call"]
        UserMsg1 --> OpenAICall
        UserMsg2 --> OpenAICall
        UserMsg3 --> OpenAICall
        
        OpenAICall --> |"Streams"| RawCode["Raw Code Output"]
        RawCode --> |"Regex Post-processing"| CleanCode["Clean Code for File"]
    end
```

Sources: [smol_dev/prompts.py:102-178]()

### Implementation Details

The code generation prompt includes very specific instructions to ensure proper output:

1. Generate only valid code for the specific file
2. Do not include explanations or code fences
3. Maintain consistency with other generated files
4. Follow the established plan

```python
# Key part of the code generation prompt
"""
In response to the user's prompt,
Please name and briefly describe the structure of the app we will generate, including, for each file we are generating, what variables they export, data schemas, id names of every DOM elements that javascript functions will use, message names, and function names.

We have broken up the program into per-file generation.
Now your job is to generate only the code for the file: {current_file}

only write valid code for the given filepath and file type, and return only the code.
do not add any other explanation, only return valid code for that file type.
"""
```

Sources: [smol_dev/prompts.py:112-123]()

## Natural Language to Code Mapping

The following diagram illustrates how natural language elements are transformed into code entities through the prompt engineering pipeline:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"] --> |"Describes"| Features["Feature Requirements"]
        UserPrompt --> |"Specifies"| Technologies["Tech Stack"]
        UserPrompt --> |"Hints at"| Structure["Architecture"]
    end
    
    subgraph "Prompt Engineering Pipeline"
        Features --> PlanFunction["plan()"]
        Technologies --> PlanFunction
        Structure --> PlanFunction
        
        PlanFunction --> |"Creates"| SharedDeps["shared_deps.md"]
        SharedDeps --> |"Informs"| FilePathsFunction["specify_file_paths()"]
        
        FilePathsFunction --> |"Produces"| FilePaths["List of File Paths"]
        
        SharedDeps --> |"Context for"| CodeGenFunction["generate_code()"]
        FilePaths --> |"Target for"| CodeGenFunction
    end
    
    subgraph "Code Entity Space"
        CodeGenFunction --> |"Produces"| CodeFiles["Source Files"]
        
        CodeFiles --> |"May contain"| Functions["Functions"]
        CodeFiles --> |"May declare"| Classes["Classes"]
        CodeFiles --> |"May define"| Variables["Variables"]
        CodeFiles --> |"May structure"| DataSchemas["Data Schemas"]
        CodeFiles --> |"May specify"| DOMElements["DOM Elements"]
        
        Functions --> |"Form"| Codebase["Complete Codebase"]
        Classes --> |"Form"| Codebase
        Variables --> |"Form"| Codebase
        DataSchemas --> |"Form"| Codebase
        DOMElements --> |"Form"| Codebase
    end
```

Sources: [smol_dev/prompts.py:62-99](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-178](), [smol_dev/main.py:11-72]()

## Prompt Integration with Main Workflow

The prompt functions are called sequentially in the main workflow:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant PlanFunc as "plan()"
    participant FilePathsFunc as "specify_file_paths()"
    participant CodeGenFunc as "generate_code_sync()"
    participant Files as "File System"
    
    Main->>PlanFunc: Call with user prompt
    PlanFunc-->>Main: Return shared_deps markdown
    Main->>Files: Write shared_deps.md
    
    Main->>FilePathsFunc: Call with prompt and shared_deps
    FilePathsFunc-->>Main: Return list of file paths
    
    loop For each file path
        Main->>CodeGenFunc: Call with prompt, shared_deps, file_path
        CodeGenFunc-->>Main: Return code for file
        Main->>Files: Write code to file
    end
```

Sources: [smol_dev/main.py:11-72]()

## Advanced Features of Prompt Engineering

### Retry Logic

The code generation function implements retry logic using the tenacity library to handle API failures:

```python
@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(6))
async def generate_code(prompt: str, plan: str, current_file: str, stream_handler: Optional[Callable[Any, Any]] = None,
                        model: str = 'gpt-3.5-turbo-0613') -> str:
```

Sources: [smol_dev/prompts.py:102-104]()

### Response Streaming

All prompt functions support streaming responses for real-time feedback:

```python
# Streaming implementation in plan()
collected_messages = []
for chunk in completion:
    chunk_message_dict = chunk["choices"][0]
    chunk_message = chunk_message_dict["delta"]
    if chunk_message_dict["finish_reason"] is None:
        collected_messages.append(chunk_message)
        if stream_handler:
            try:
                stream_handler(chunk_message["content"].encode("utf-8"))
            except Exception as err:
                logger.info("\nstream_handler error:", err)
                logger.info(chunk_message)
```

Sources: [smol_dev/prompts.py:85-96](), [smol_dev/prompts.py:160-171]()

### Post-Processing

The `generate_code()` function includes regex post-processing to remove any remaining code fences:

```python
pattern = r"```[\w\s]*\n([\s\S]*?)```"  # codeblocks at start of the string, less eager
code_blocks = re.findall(pattern, code_file, re.MULTILINE)
return code_blocks[0] if code_blocks else code_file
```

Sources: [smol_dev/prompts.py:176-178]()

## Model Selection

By default, smol dev uses GPT-4 for all prompts, but allows model customization:

```python
defaultmodel = "gpt-4-0613"
```

Each prompt function accepts a model parameter:
- `plan(prompt, stream_handler, model='gpt-3.5-turbo-0613')`
- `specify_file_paths(prompt, plan, model='gpt-3.5-turbo-0613')`
- `generate_code(prompt, plan, current_file, stream_handler, model='gpt-3.5-turbo-0613')`

Sources: [smol_dev/main.py:9](), [smol_dev/prompts.py:62](), [smol_dev/prompts.py:35](), [smol_dev/prompts.py:103]()

## Prompt Engineering Best Practices

Based on the implementation in smol-ai/developer, these key prompt engineering principles emerge:

1. **Consistent System Prompt**: Maintaining a consistent role and context across all phases
2. **Phase-Specific Instructions**: Tailoring instructions for each generation phase
3. **Progressive Context Building**: Each phase builds on the output of previous phases
4. **Explicit Output Formatting**: Clear instructions on expected output format
5. **Post-Processing Safety Nets**: Using regex and other techniques to ensure clean outputs
6. **Error Resilience**: Implementing retry logic for API reliability

These principles enable the generation of complex, functional codebases from natural language prompts through carefully engineered prompt sequences.

Sources: [smol_dev/prompts.py:18-23](), [smol_dev/prompts.py:62-99](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-178]()

---

# Page: Plan Generation

# Plan Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



This document covers the Plan Generation component of Smol Developer. Plan Generation is the first phase in the three-phase architecture, translating a user's natural language prompt into a structured plan document that guides subsequent code generation phases.

For information about the next phase in the pipeline, see [File Path Specification](#4.3).

## Purpose and Scope

The Plan Generation component transforms a user's natural language description of an application into a structured blueprint for code generation. This plan outlines the codebase structure, shared dependencies, and specific details about variables, schemas, and functions that will be created.

The output of Plan Generation is a Markdown document called `shared_deps.md` that serves as the foundation for the File Path Specification and Code Generation phases.

## Plan Generation Process

```mermaid
sequenceDiagram
    participant User
    participant Main["main()"]
    participant Plan["plan()"]
    participant OpenAI["OpenAI API"]
    participant File["shared_deps.md"]

    User->>Main: "Provide prompt string"
    Main->>Plan: "Call plan(prompt, stream_handler, model)"
    Plan->>OpenAI: "Create ChatCompletion request"
    OpenAI-->>Plan: "Stream response chunks"
    loop "For each chunk in completion"
        Plan->>Plan: "Collect chunk_message"
        opt "If stream_handler provided"
            Plan->>Main: "stream_handler(chunk_message content)"
        end
    end
    Plan-->>Main: "Return full_reply_content"
    Main->>File: "Write plan to file"
```

Sources: [smol_dev/prompts.py:62-99](), [smol_dev/main.py:15-36]()

## Implementation Details

The Plan Generation is implemented in the `plan()` function in `prompts.py`. This function leverages the OpenAI ChatCompletion API to generate a structured plan based on the user's input prompt.

```mermaid
classDiagram
    class PlanFunction["plan()"] {
        +String prompt
        +Callable stream_handler
        +String model
        +List extra_messages
        +String return
    }

    class OpenAIChatCompletion["OpenAI ChatCompletion"] {
        +create()
    }

    PlanFunction --> OpenAIChatCompletion: "Uses"
```

Sources: [smol_dev/prompts.py:62-99]()

### Function Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | `str` | Required | The user's natural language prompt describing the application to generate |
| `stream_handler` | `Optional[Callable[[bytes], None]]` | `None` | Optional function to handle streaming responses for real-time feedback |
| `model` | `str` | `'gpt-3.5-turbo-0613'` | The OpenAI model to use for plan generation |
| `extra_messages` | `List[Any]` | `[]` | Additional messages to include in the OpenAI request |

Sources: [smol_dev/prompts.py:62]()

### System Prompt Engineering

The plan generation relies on a carefully crafted system prompt that guides the OpenAI model to produce a structured plan document:

```
You are a top tier AI developer who is trying to write a program that will generate code for the user based on their intent.
Do not leave any todos, fully implement every feature requested.

In response to the user's prompt, write a plan using GitHub Markdown syntax. Begin with a YAML description of the new files that will be created.
In this plan, please name and briefly describe the structure of code that will be generated, including, for each file we are generating, what variables they export, data schemas, id names of every DOM elements that javascript functions will use, message names, and function names.
Respond only with plans following the above schema.
```

This system prompt instructs the AI to produce a plan that includes:

1. A YAML description of files to be created
2. A detailed structure of the code to be generated
3. Specifications for variables, schemas, DOM element IDs, and function names

Sources: [smol_dev/prompts.py:18-75]()

## Data Flow

```mermaid
flowchart LR
    UserPrompt["User Prompt"] --> PlanFunction["plan()"]
    PlanFunction --> OpenAIRequest["openai.ChatCompletion.create()"]
    OpenAIRequest --> StreamedResponse["completion (streamed)"]
    StreamedResponse --> CollectedMessages["collected_messages"]
    CollectedMessages --> FullPlan["full_reply_content"]
    FullPlan --> SharedDepsFile["shared_deps.md"]
```

Sources: [smol_dev/prompts.py:62-99](), [smol_dev/main.py:15-36]()

## Integration with the Smol Developer Pipeline

The Plan Generation phase is the first step in Smol Developer's three-phase pipeline. The generated plan serves as a foundation for the subsequent phases:

```mermaid
graph TD
    UserPrompt["User Prompt"] --> PlanFunction["plan()"]
    PlanFunction --> SharedDeps["shared_deps.md"]
    SharedDeps --> SpecifyFilePaths["specify_file_paths()"]
    SpecifyFilePaths --> FilePaths["file_paths list"]
    SharedDeps --> GenerateCode["generate_code_sync()"]
    FilePaths --> GenerateCode
    GenerateCode --> GeneratedFiles["Generated Code Files"]

    subgraph Phase1["Phase 1: Planning"]
        PlanFunction
        SharedDeps
    end

    subgraph Phase2["Phase 2: File Path Specification"]
        SpecifyFilePaths
        FilePaths
    end

    subgraph Phase3["Phase 3: Code Generation"]
        GenerateCode
        GeneratedFiles
    end
```

Sources: [smol_dev/main.py:11-72](), [smol_dev/prompts.py:35-59](), [smol_dev/prompts.py:102-178]()

The `main()` function in `main.py` orchestrates this flow:

1. It calls `plan()` to generate the shared dependencies plan from the user prompt
2. The plan is written to `shared_deps.md` in the generated folder
3. The plan is used by `specify_file_paths()` to determine what files to create
4. For each file path, `generate_code_sync()` is called to generate code, using both the user prompt and the plan

## Example Plan Output

A typical plan generated by the Plan Generation phase might look like this:

```markdown
# Todo List Application

## Files to Create
- index.html
- styles.css
- app.js

## File Details

### index.html
- Structure: HTML5 document
- DOM Elements:
  - header with title "Todo List"
  - form with id="todo-form"
  - input field with id="todo-input"
  - button with id="add-button"
  - ul element with id="todo-list"
  - button with id="clear-button"

### styles.css
- Global styles
- Class styles:
  - .container
  - .todo-item
  - .completed
  - Form and button styles

### app.js
- Variables:
  - todoForm (references #todo-form)
  - todoInput (references #todo-input)
  - todoList (references #todo-list)
  - clearButton (references #clear-button)
- Functions:
  - addTodo()
  - removeTodo()
  - toggleComplete()
  - clearAll()
  - saveTodos()
  - loadTodos()
```

## Technical Considerations

When working with or modifying the Plan Generation component, consider the following:

1. The quality of the generated plan directly impacts the quality of the final code
2. The `plan()` function uses streaming from the OpenAI API to enable real-time feedback
3. The collected stream messages are joined to form the complete plan document
4. Error handling in the stream processing is minimal - errors are only logged
5. The `tenacity` library is used in other functions in the file but not in `plan()` - consider adding retry capability if reliability is a concern

Sources: [smol_dev/prompts.py:62-99]()

## How Plan Generation Is Used

The Plan Generation output serves multiple critical functions:

1. It provides a structured blueprint for the entire codebase
2. It serves as input to the `specify_file_paths()` function to determine which files to create
3. It guides the code generation process by specifying shared dependencies across files
4. It helps maintain consistency across generated code files by establishing naming conventions for variables, functions, and DOM elements

In the `main()` function, the plan is processed before any other generation step:

```python
# plan shared_deps
shared_deps = plan(prompt, stream_handler, model=model)
write_file(f"{generate_folder_path}/shared_deps.md", shared_deps)

# specify file_paths
file_paths = specify_file_paths(prompt, shared_deps, model=model)

# loop through file_paths array and generate code for each file
for file_path in file_paths:
    # ...
    code = generate_code_sync(prompt, shared_deps, file_path, stream_handler, model=model)
    # ...
```

Sources: [smol_dev/main.py:15-70]()

## Plan Generation Call Flow

```mermaid
flowchart TD
    Main["main()"] --> Plan["plan()"]
    Plan --> OpenAI["openai.ChatCompletion.create()"]
    OpenAI --> Stream["Stream chunks"]
    Stream --> Collect["Collect messages"]
    Collect --> Return["Return full_reply_content"]
    Return --> WriteFile["write_file()"]
    WriteFile --> SharedDepsFile["shared_deps.md"]
```

Sources: [smol_dev/main.py:15-36](), [smol_dev/prompts.py:62-99]()

By generating a comprehensive plan at the beginning of the generation process, Smol Developer ensures that all the generated code follows a coherent architecture and maintains consistency across files. This approach helps produce higher quality code that better matches the user's intent expressed in the natural language prompt.

---

# Page: File Path Specification

# File Path Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



The File Path Specification phase is a critical component in the Smol Developer pipeline that bridges the initial planning phase with the code generation phase. This document explains how the system determines which files need to be created based on the user's prompt and the generated plan.

For information about how the initial plan is created, see [Plan Generation](#4.2). For details on how code is generated for each specified file, see [Code Generation](#4.4).

## 1. Purpose and Role

The File Path Specification phase serves several essential functions in the Smol Developer workflow:

1. Analyzes the generated plan to determine which files are needed
2. Creates a structured list of file paths that will constitute the codebase
3. Ensures all necessary components identified in the planning phase have corresponding files
4. Provides a clear specification for the subsequent code generation phase

```mermaid
flowchart LR
    A["User Prompt"] --> B["Planning Phase"]
    B --> C["File Path Specification"]
    C --> D["Code Generation Phase"]
    
    subgraph "File Path Specification Process"
        C1["Analyze Plan"] --> C2["Determine Required Files"]
        C2 --> C3["Generate Structured File List"]
        C3 --> C4["Return File Paths"]
    end
```

Sources: [smol_dev/main.py:42-47](), [smol_dev/prompts.py:35-59]()

## 2. Technical Implementation

File Path Specification is implemented primarily through the `specify_file_paths()` function which leverages the OpenAI API to determine which files need to be created.

### 2.1 Function Interface

The `specify_file_paths()` function accepts three parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | str | The original user prompt describing the desired application |
| plan | str | The generated plan from the Planning Phase (shared dependencies) |
| model | str | The OpenAI model to use (default: 'gpt-3.5-turbo-0613') |

Sources: [smol_dev/prompts.py:35-36]()

### 2.2 OpenAI Function Calling

The system uses OpenAI's function calling feature to ensure the output is structured as a list of file paths.

```mermaid
sequenceDiagram
    participant "Smol Developer" as S
    participant "OpenAI API" as O
    
    S->>O: Request with prompt, plan, and system instructions
    Note over O: Process request using LLM
    O->>S: Return structured list of file paths
    S->>S: Parse response with file_paths function
```

The `file_paths()` function is decorated with `@openai_function` to define a schema that the OpenAI API will use to structure its response.

Sources: [smol_dev/prompts.py:26-32](), [smol_dev/prompts.py:37-39]()

## 3. Workflow Integration

### 3.1 Input-Output Flow

```mermaid
flowchart LR
    A["Inputs"] --> B["File Path Specification"]
    B --> C["Outputs"]
    
    subgraph "Inputs"
        A1["User Prompt"]
        A2["Generated Plan (shared_deps.md)"]
    end
    
    subgraph "Outputs"
        C1["Array of File Paths"]
    end
    
    A1 --> B
    A2 --> B
    B --> C1
```

Sources: [smol_dev/main.py:43](), [smol_dev/prompts.py:58-59]()

### 3.2 Integration in the Core Pipeline

Within the main execution flow, the File Path Specification phase occurs after the planning phase and before code generation:

```mermaid
flowchart TD
    Start["Start Execution"] --> PlanPhase["Generate Shared Dependencies (Plan)"]
    PlanPhase --> FilePathPhase["Specify File Paths"]
    FilePathPhase --> CodeLoop["For Each File Path"]
    CodeLoop --> CodeGen["Generate Code"]
    CodeGen --> WriteFile["Write Code to File"]
    WriteFile --> CheckMore{"More Files?"}
    CheckMore -->|Yes| CodeLoop
    CheckMore -->|No| End["Complete Generation"]
    
    subgraph "specify_file_paths Function"
        SFP1["Call OpenAI API"]
        SFP2["Process Response"]
        SFP3["Return File Paths Array"]
        
        SFP1 --> SFP2
        SFP2 --> SFP3
    end
    
    FilePathPhase --- SFP1
```

Sources: [smol_dev/main.py:42-70]()

## 4. Implementation Details

### 4.1 System Prompt Engineering

The system prompt for file path specification instructs the AI to:

1. Act as a top-tier AI developer
2. Analyze the provided prompt and plan
3. Return only the list of file paths that need to be generated

This ensures a focused, structured output that can be directly used in subsequent steps.

Sources: [smol_dev/prompts.py:18-23](), [smol_dev/prompts.py:43-46]()

### 4.2 Function Calling Implementation

The File Path Specification phase uses OpenAI's function calling to ensure the response is structured properly:

```mermaid
flowchart LR
    A["OpenAI API Call"] --> B["Completion Object"]
    B --> C["Function Calling"]
    C --> D["file_paths Function"]
    D --> E["Structured List of Paths"]
    
    subgraph "Function Definition"
        F1["@openai_function Decorator"]
        F2["file_paths Implementation"]
        
        F1 --> F2
    end
    
    C --- F1
```

Sources: [smol_dev/prompts.py:26-32](), [smol_dev/prompts.py:37-40]()

## 5. Example Flow

Let's trace an example execution of the File Path Specification phase:

1. User provides prompt: "Create a simple Todo app with React"
2. Planning phase generates shared dependencies in `shared_deps.md`
3. File Path Specification analyzes the prompt and plan, then returns file paths:
   - `index.html`
   - `styles.css`
   - `App.js`
   - `TodoList.js`
   - `TodoItem.js`
4. Code Generation phase then creates code for each of these files

Sources: [smol_dev/main.py:43-47](), [smol_dev/main.py:50-70]()

## 6. Best Practices and Considerations

When working with or modifying the File Path Specification component:

1. **Consistency with Planning**: Ensure the file path specification aligns with the entities and architecture defined in the planning phase
2. **File Organization**: The file paths should reflect proper organization (directories, naming conventions, etc.)
3. **Complete Coverage**: All components mentioned in the plan should have corresponding files
4. **Prompt Engineering**: The system prompt for this phase may need adjustments based on specific domain requirements

Sources: [smol_dev/prompts.py:43-46](), [smol_dev/main.py:43-47]()

## 7. Technical Diagram of Implementation

```mermaid
classDiagram
    class specify_file_paths {
        +function(prompt: str, plan: str, model: str): List[str]
        -call OpenAI API
        -process response
        -return file paths
    }
    
    class file_paths {
        +function(files_to_edit: List[str]): List[str]
        -OpenAI function schema decorator
        -returns files list
    }
    
    class main_workflow {
        +function main()
        -Call plan()
        -Call specify_file_paths()
        -Loop through paths
        -Call generate_code_sync()
    }
    
    main_workflow --> specify_file_paths : calls
    specify_file_paths --> file_paths : uses for parsing
```

Sources: [smol_dev/prompts.py:26-59](), [smol_dev/main.py:11-72]()

## 8. Integration Points

The File Path Specification component interfaces with:

1. **Planning Phase**: Receives the detailed plan as input 
2. **Code Generation Phase**: Provides file paths that determine which files to generate
3. **OpenAI API**: Uses the API to intelligently determine required files

Sources: [smol_dev/main.py:42-47](), [smol_dev/main.py:50-70]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



This documentation covers the code generation phase of the Smol Developer system, which is the third and final stage in the codebase creation process. After [Planning](#4.2) and [File Path Specification](#4.3) are completed, Code Generation transforms the plan and file structure into actual functional code files.

For information about the higher-level architecture that this component fits into, see [Core Architecture](#1.1).

## Core Function and Purpose

The Code Generation component takes a user's initial prompt, a generated plan, and a list of file paths as input, then produces actual code for each specified file. It leverages OpenAI's language models to transform abstract plans into concrete, syntactically correct, and functionally appropriate code implementations.

```mermaid
graph TD
    subgraph "Code Generation Process"
        A["User Prompt + Plan + File Paths"] --> B["Generate Code for Each File"]
        B --> C["Extracted Code"]
        C --> D["Written Files"]
    end
```

Sources: [smol_dev/main.py:50-71](), [smol_dev/prompts.py:102-178]()

## Technical Implementation

The code generation functionality is primarily implemented in two functions:

1. `generate_code()`: An asynchronous function that generates code for a specific file
2. `generate_code_sync()`: A synchronous wrapper for `generate_code()`

```mermaid
flowchart LR
    A["main()"] --> B["generate_code_sync()"]
    B --> C["generate_code()"]
    C --> D["OpenAI API"]
    D --> E["Code Response"]
    E --> F["Code Extraction"]
    F --> G["Final Code"]
```

Sources: [smol_dev/prompts.py:102-185](), [smol_dev/main.py:64]()

### Function Signatures

```
@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(6))
async def generate_code(prompt: str, plan: str, current_file: str, stream_handler: Optional[Callable[Any, Any]] = None,
                        model: str = 'gpt-3.5-turbo-0613') -> str:
```

```
def generate_code_sync(prompt: str, plan: str, current_file: str,
                       stream_handler: Optional[Callable[Any, Any]] = None,
                       model: str = 'gpt-3.5-turbo-0613') -> str:
```

Sources: [smol_dev/prompts.py:102-103](), [smol_dev/prompts.py:181-183]()

## Detailed Workflow

The code generation process follows these key steps:

1. For each file path identified in the File Path Specification phase:
   - Call `generate_code_sync()` with the prompt, plan, and current file path
   - This in turn calls the asynchronous `generate_code()`
   - The code is generated via the OpenAI API
   - The response is streamed (if a stream handler is provided)
   - Code is extracted from the response
   - The generated code is written to the appropriate file path

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant GCS as "generate_code_sync()"
    participant GC as "generate_code()"
    participant API as "OpenAI API"
    participant Files as "File System"

    Main->>GCS: prompt, plan, file_path
    GCS->>GC: async call
    GC->>API: Request with system & user prompts
    API-->>GC: Stream response chunks
    GC->>GC: Collect chunks & extract code
    GC-->>GCS: Return extracted code
    GCS-->>Main: Return code
    Main->>Files: write_file(file_path, code)
```

Sources: [smol_dev/main.py:50-71](), [smol_dev/prompts.py:102-185]()

## Key Features

### Retry Mechanism

The `generate_code()` function is decorated with `@retry`, which provides automatic retrying with exponential backoff. This ensures robustness when dealing with potential API failures or rate limiting.

```
@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(6))
```

Sources: [smol_dev/prompts.py:102]()

### Streaming Support

Both `generate_code()` and the main workflow support streaming, which allows for real-time display of code generation progress. This is handled through an optional `stream_handler` callback function.

Sources: [smol_dev/prompts.py:163-171](), [smol_dev/main.py:55-63]()

### Code Extraction

The system extracts clean code from the API responses, handling potential formatting issues like code fences:

```python
pattern = r"```[\w\s]*\n([\s\S]*?)```"  # codeblocks at start of the string, less eager
code_blocks = re.findall(pattern, code_file, re.MULTILINE)
return code_blocks[0] if code_blocks else code_file
```

Sources: [smol_dev/prompts.py:176-178]()

## Prompt Engineering for Code Generation

The system prompt for code generation is carefully crafted to ensure high-quality code output:

1. It instructs the AI to generate only valid code for the given file type
2. It emphasizes consistency in filenames when referencing other files
3. It explicitly directs the AI to avoid returning code with markdown fence blocks (```code```)
4. It provides clear examples of good and bad responses

```mermaid
graph TD
    subgraph "Code Generation Prompt Components"
        A["System Prompt"] --> B["File Context"]
        A --> C["Plan Context"]
        A --> D["Output Format Instructions"]
        B["File Context: current_file"] --> E["Generate Code"]
        C["Plan Context: shared_deps"] --> E
        D["Output Format Instructions"] --> E
        E --> F["Raw LLM Response"]
        F --> G["Code Extraction"]
        G --> H["Clean Code Output"]
    end
```

Sources: [smol_dev/prompts.py:111-154]()

## Integration with Main Workflow

In the overall system, the code generation phase is executed after the plan and file paths have been determined:

```mermaid
flowchart LR
    A["User Prompt"] --> B["Plan Generation"]
    B --> C["File Path Specification"]
    C --> D["Code Generation Loop"]
    
    subgraph "Code Generation Loop"
        E["For each file path"] --> F["generate_code_sync()"]
        F --> G["Write to file"]
    end
    
    D --> H["Complete Codebase"]
```

Sources: [smol_dev/main.py:11-72]()

## Data Structures and Parameters

### Inputs
- **prompt**: The original user prompt describing the desired application
- **plan**: The generated plan including shared dependencies
- **current_file**: The specific file path being generated
- **stream_handler**: Optional callback for streaming output
- **model**: The OpenAI model to use (defaults to 'gpt-3.5-turbo-0613')

### Output
- A string containing the generated code for the current file

Sources: [smol_dev/prompts.py:102-103](), [smol_dev/prompts.py:181-183]()

## Error Handling

The code generation function includes several error handling mechanisms:

1. **Retry Logic**: Automatically retries failed API calls with exponential backoff
2. **Exception Handling**: Catches exceptions in stream handlers
3. **Fallback Parsing**: Returns the full response if code block extraction fails

Sources: [smol_dev/prompts.py:102](), [smol_dev/prompts.py:168-171](), [smol_dev/prompts.py:178]()

## Example Usage

In the standard workflow, code generation is called as follows:

```python
# For each file path
for file_path in file_paths:
    file_path = f"{generate_folder_path}/{file_path}"
    code = generate_code_sync(prompt, shared_deps, file_path, stream_handler, model=model)
    write_file(file_path, code)
```

Sources: [smol_dev/main.py:50-71]()

## Technical Considerations

1. **Async Implementation**: The core function is asynchronous for better performance
2. **Synchronous Wrapper**: For compatibility with synchronous code
3. **Model Flexibility**: Supports different OpenAI models as a parameter
4. **Content Cleaning**: Handles code fence removal for clean code output

Sources: [smol_dev/prompts.py:102-185]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1_pong_game/ai.js](examples/v1_pong_game/ai.js)
- [examples/v1_pong_game/index.html](examples/v1_pong_game/index.html)
- [examples/v1_pong_game/main.js](examples/v1_pong_game/main.js)
- [examples/v1_pong_game/shared_deps.md](examples/v1_pong_game/shared_deps.md)

</details>



This page showcases sample applications created with the smol dev system to demonstrate its capabilities in generating functional codebases from natural language prompts. These examples provide concrete illustrations of what smol dev can produce and how the generated code is structured.

## Overview of Examples

Examples in the smol-ai/developer repository serve as practical demonstrations of the system's capabilities. They bridge the gap between the conceptual understanding of what smol dev does and the concrete implementation details of the generated code.

```mermaid
flowchart TD
    subgraph "User Input"
        prompt["Natural Language Prompt"]
    end
    
    subgraph "Smol Dev System"
        planning["Planning Phase"]
        file_paths["File Path Specification"]
        code_gen["Code Generation"]
    end
    
    subgraph "Output Examples"
        pong["v1_pong_game"]
        other["Other Examples"]
    end
    
    prompt --> planning
    planning --> file_paths
    file_paths --> code_gen
    code_gen --> pong
    code_gen --> other
```

Sources: [examples/v1_pong_game/shared_deps.md:1-36]()

## Example: v1_pong_game

The v1_pong_game example is a complete browser-based implementation of the classic Pong arcade game. This example demonstrates smol dev's ability to generate a functional interactive web application with game logic, user input handling, and AI opponent behavior.

### Architecture Overview

The Pong game uses a simple but effective architecture typical of browser-based games:

```mermaid
graph TD
    subgraph "HTML Structure"
        index["index.html"]
        canvas["gameArea Canvas"]
        p_paddle["playerPaddle Div"]
        ai_paddle["aiPaddle Div"]
    end
    
    subgraph "JavaScript Logic"
        main["main.js"]
        ai["ai.js"]
    end
    
    index --> canvas
    index --> p_paddle
    index --> ai_paddle
    index --> main
    index --> ai
    main <--> ai
```

Sources: [examples/v1_pong_game/index.html:1-15](), [examples/v1_pong_game/shared_deps.md:1-9]()

### Game Entities and Relationships

The game implements several key entities that interact with each other:

```mermaid
classDiagram
    class canvas {
        width: 400
        height: 400
        ctx: 2d context
    }
    
    class playerPaddle {
        x: 0
        y: 200
        width: 10
        height: 100
        playerMove(event)
    }
    
    class aiPaddle {
        x: 390
        y: 200
        width: 10
        height: 100
        aiDecision(ball, aiPaddle)
    }
    
    class ball {
        x: 200
        y: 200
        radius: 5
        dx: 2
        dy: 2
    }
    
    class score {
        player: 0
        ai: 0
    }
    
    playerPaddle -- ball : "collides with"
    aiPaddle -- ball : "collides with"
    ball -- score : "updates"
```

Sources: [examples/v1_pong_game/main.js:1-7](), [examples/v1_pong_game/shared_deps.md:14-17]()

### Core Game Functions

The game logic is primarily implemented in `main.js` with key functions that handle different aspects of gameplay:

| Function | Purpose |
|----------|---------|
| `startGame()` | Initializes the game state, resets paddles, ball position and score |
| `playerMove(event)` | Controls the player's paddle based on mouse movement |
| `aiMove()` | Controls the AI paddle based on the ball's position |
| `checkCollision()` | Detects and handles collisions between ball and paddles/boundaries |
| `updateScore()` | Updates score when ball passes a paddle and resets game state |
| `increaseBallSpeed()` | Increases ball speed after each paddle collision for increasing difficulty |
| `updateGame()` | Main game loop that updates all game elements and renders the game |
| `drawGame()` | Renders all game elements (paddles, ball, score) on the canvas |

Sources: [examples/v1_pong_game/main.js:9-119](), [examples/v1_pong_game/shared_deps.md:18-26]()

### AI Implementation

The AI opponent's behavior is defined in `ai.js` and provides a challenging but beatable computer opponent:

```mermaid
flowchart TD
    A["aiDecision(ball, aiPaddle)"] --> B{"Ball above paddle?"}
    B -->|"Yes & Random > aiError"| C["Move paddle up"]
    B -->|No| D{"Ball below paddle?"}
    D -->|"Yes & Random > aiError"| E["Move paddle down"]
    D -->|No| F["Do nothing"]
    
    subgraph "AI Variables"
        G["aiSpeed = 2"]
        H["aiError = 0.05"]
    end
```

The AI implementation includes:
- A configurable speed parameter (`aiSpeed`) that determines how quickly the AI paddle moves
- An error rate parameter (`aiError`) that introduces randomness into the AI's decisions, making it imperfect and more human-like

Sources: [examples/v1_pong_game/ai.js:1-23](), [examples/v1_pong_game/shared_deps.md:28-34]()

### Game Execution Flow

The following diagram illustrates the execution flow of the Pong game:

```mermaid
sequenceDiagram
    participant User
    participant Canvas as "canvas (gameArea)"
    participant Player as "playerPaddle"
    participant Ball as "ball"
    participant AI as "aiPaddle"
    participant Score as "score"
    
    Note over Ball,Score: Game Initialization via startGame()
    
    loop Game Loop (updateGame)
        User->>Canvas: Mouse Movement
        Canvas->>Player: playerMove(event)
        Ball->>Ball: Update Position (x+=dx, y+=dy)
        AI->>AI: aiMove() or aiDecision()
        Ball->>Player: checkCollision()
        Ball->>AI: checkCollision()
        Ball->>Score: updateScore()
        Canvas->>Canvas: drawGame()
        Note over Canvas: requestAnimationFrame(updateGame)
    end
```

Sources: [examples/v1_pong_game/main.js:76-97](), [examples/v1_pong_game/ai.js:12-22]()

### Code Generation Insights

The `shared_deps.md` file provides insight into how smol dev analyzed and planned the application structure before generating the code. This planning document shows:

1. A breakdown of the required files (`index.html`, `style.css`, `main.js`, `ai.js`)
2. The DOM elements needed in the HTML structure
3. The variables and functions required in each JavaScript file
4. The relationships between different components

This represents the "planning phase" of smol dev's code generation process, as described in the [Core Architecture](#1.1) page.

Sources: [examples/v1_pong_game/shared_deps.md:1-36]()

## What This Example Demonstrates

The Pong game example highlights several capabilities of smol dev:

1. **Complete Application Generation**: A fully functional web application with multiple interacting components
2. **Game Physics**: Implementation of movement, collision detection, and scoring
3. **User Interaction**: Proper handling of user input through event listeners
4. **AI Logic**: Creation of a simple but effective AI opponent with configurable behavior
5. **Clean Code Structure**: Well-organized code with separation of concerns
6. **Shared Dependencies Management**: Proper planning of how different components interact

```mermaid
graph TD
    subgraph "Prompt to Code Translation"
        A["Natural Language Game Description"] -->|"Planning Phase"| B["shared_deps.md"]
        B -->|"File Path Specification"| C["Determine Required Files"]
        C -->|"Code Generation"| D["Generated Code Files"]
    end
    
    subgraph "Generated Files"
        D --> E["index.html"]
        D --> F["main.js"]
        D --> G["ai.js"]
        D --> H["style.css"]
    end
```

Sources: [examples/v1_pong_game/shared_deps.md:1-36]()

## Running the Examples

To run the v1_pong_game example:

1. Clone the smol-ai/developer repository
2. Navigate to the `examples/v1_pong_game` directory
3. Open `index.html` in a web browser

The game allows you to control the left paddle with your mouse movement, while the AI controls the right paddle. The score is displayed at the top of the game area.

Sources: [examples/v1_pong_game/index.html:1-15](), [examples/v1_pong_game/main.js:22-28]()

## Example Creation Process

When using smol dev to create an example like the Pong game, the process typically follows these steps:

1. **Prompt Creation**: Write a detailed natural language description of the desired application
2. **Prompt Processing**: The system analyzes the prompt to understand the requirements
3. **Planning**: The system creates a plan for the application structure (as seen in `shared_deps.md`)
4. **File Path Specification**: The system determines what files need to be created
5. **Code Generation**: The system generates the actual code for each file
6. **Output**: The final codebase is produced

The examples directory serves as a showcase of what can be achieved with well-crafted prompts.

Sources: [examples/v1_pong_game/shared_deps.md:1-36]()

## Conclusion

The examples in the smol-ai/developer repository demonstrate the system's ability to generate functional applications from natural language descriptions. The v1_pong_game example shows how smol dev can create a complete, interactive web application with complex behavior.

These examples serve as both demonstrations of the system's capabilities and learning resources for users who want to understand how to effectively use smol dev for their own projects.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/api.py](smol_dev/api.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



This API Reference provides comprehensive documentation for the public interfaces and components of the smol-ai/developer system. It covers the three primary modes of operation (Git Repo, Library, and API modes) and details all the functions, parameters, and return types available to users and developers.

For a high-level overview of the system architecture, see [Core Architecture](#1.1).

## Table of API Components

```mermaid
graph TD
    subgraph "Core Components"
        planner["Plan Generator<br/>plan()"]
        filespec["File Path Specifier<br/>specify_file_paths()"]
        codegen["Code Generator<br/>generate_code()"]
    end

    subgraph "Integration Interfaces"
        cli["Git Repo Mode<br/>main.py"]
        lib["Library Mode<br/>smol_dev package"]
        api["API Mode<br/>agent-protocol API"]
    end

    planner --> filespec
    filespec --> codegen
    
    cli --> planner
    lib --> planner
    api --> planner
    
    cli --> filespec
    lib --> filespec
    api --> filespec
    
    cli --> codegen
    lib --> codegen
    api --> codegen
```

Sources: [smol_dev/prompts.py](), [smol_dev/main.py](), [smol_dev/api.py]()

## Core API Components

The smol-dev system is built around three main API components:

1. **Plan Generator** - Creates a shared dependencies document from the initial prompt
2. **File Path Specifier** - Determines which files should be created
3. **Code Generator** - Generates the actual code for each specified file

### Plan Generator

```python
def plan(
    prompt: str, 
    stream_handler: Optional[Callable[[bytes], None]] = None,
    model: str = 'gpt-3.5-turbo-0613',
    extra_messages: List[Any] = []
) -> str
```

Generates a plan document based on the user's prompt.

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | `str` | The natural language description of what should be built |
| `stream_handler` | `Optional[Callable[[bytes], None]]` | Optional callback function to handle streaming output |
| `model` | `str` | OpenAI model to use (default: 'gpt-3.5-turbo-0613') |
| `extra_messages` | `List[Any]` | Additional context messages to send to the model |

**Returns**: A string containing the shared dependencies markdown document.

Sources: [smol_dev/prompts.py:62-99]()

### File Path Specifier

```python
def specify_file_paths(
    prompt: str,
    plan: str,
    model: str = 'gpt-3.5-turbo-0613'
) -> List[str]
```

Determines which files should be created based on the prompt and plan.

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | `str` | The natural language description of what should be built |
| `plan` | `str` | The plan document generated by the `plan()` function |
| `model` | `str` | OpenAI model to use (default: 'gpt-3.5-turbo-0613') |

**Returns**: A list of file paths to be generated.

Sources: [smol_dev/prompts.py:35-59]()

### Code Generator

```python
async def generate_code(
    prompt: str,
    plan: str,
    current_file: str,
    stream_handler: Optional[Callable[Any, Any]] = None,
    model: str = 'gpt-3.5-turbo-0613'
) -> str
```

Generates code for a specific file.

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | `str` | The natural language description of what should be built |
| `plan` | `str` | The plan document generated by the `plan()` function |
| `current_file` | `str` | The file path for which to generate code |
| `stream_handler` | `Optional[Callable[Any, Any]]` | Optional callback function to handle streaming output |
| `model` | `str` | OpenAI model to use (default: 'gpt-3.5-turbo-0613') |

**Returns**: A string containing the generated code for the specified file.

Sources: [smol_dev/prompts.py:102-178]()

#### Synchronous Version

```python
def generate_code_sync(
    prompt: str,
    plan: str,
    current_file: str,
    stream_handler: Optional[Callable[Any, Any]] = None,
    model: str = 'gpt-3.5-turbo-0613'
) -> str
```

Synchronous wrapper around the `generate_code()` function.

Sources: [smol_dev/prompts.py:181-185]()

## Usage Modes

### 1. Git Repo Mode (Command Line Interface)

The Git Repo mode is accessed through the `main.py` script, which provides a command-line interface for the code generation.

```python
def main(
    prompt, 
    generate_folder_path="generated", 
    debug=False, 
    model: str = "gpt-4-0613"
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | `str` | The natural language description of what should be built |
| `generate_folder_path` | `str` | The folder where generated code will be stored (default: "generated") |
| `debug` | `bool` | If True, outputs additional debug information (default: False) |
| `model` | `str` | OpenAI model to use (default: "gpt-4-0613") |

**Command Line Arguments**:

```
--prompt TEXT                 Prompt for the app to be created. [required]
--generate_folder_path TEXT   Path of the folder for generated code.
--debug BOOLEAN               Enable or disable debug mode.
```

**Example Usage**:

```bash
python main.py --prompt "Create a simple to-do list web app with HTML, CSS, and JavaScript" --generate_folder_path "my_todo_app" --debug True
```

Sources: [smol_dev/main.py:11-73](), [smol_dev/main.py:92-104]()

### 2. Library Mode

The Library mode allows you to import and use smol-dev as a Python package in your own applications.

```python
from smol_dev.prompts import plan, specify_file_paths, generate_code_sync
from smol_dev.utils import generate_folder, write_file
```

**Example Usage**:

```python
import os
from smol_dev.prompts import plan, specify_file_paths, generate_code_sync
from smol_dev.utils import generate_folder, write_file

# Initialize the project
output_dir = "my_project"
generate_folder(output_dir)

# Define the prompt
prompt = "Create a Flask web app that allows users to upload and analyze CSV files"

# Generate the plan
shared_deps = plan(prompt)
write_file(f"{output_dir}/shared_deps.md", shared_deps)

# Determine file paths
file_paths = specify_file_paths(prompt, shared_deps)

# Generate code for each file
for file_path in file_paths:
    full_path = f"{output_dir}/{file_path}"
    code = generate_code_sync(prompt, shared_deps, file_path)
    write_file(full_path, code)
```

Sources: [smol_dev/__init__.py](), [smol_dev/prompts.py]()

### 3. API Mode (Agent Protocol API)

The API mode uses the [Agent Protocol](https://github.com/AI-Engineer-Foundation/agent-protocol) to provide standardized API endpoints for interaction with smol-dev.

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Agent as "Agent Protocol"
    participant Plan as "Plan Generator"
    participant Files as "File Path Specifier"
    participant Code as "Code Generator"
    
    Client->>Agent: Create Task (with prompt)
    Agent->>Agent: Create step (Plan)
    Agent->>Plan: Generate shared dependencies
    Plan-->>Agent: Return shared_deps
    Agent->>Agent: Create step (Specify File Paths)
    Agent->>Files: Determine file paths
    Files-->>Agent: Return file_paths
    
    loop For each file path
        Agent->>Agent: Create step (Generate Code)
        Agent->>Code: Generate code for file
        Code-->>Agent: Return code
        Agent->>Agent: Write code to workspace
        Agent->>Agent: Create artifact
    end
    
    Client->>Agent: Get task results
    Agent-->>Client: Return task status and artifacts
```

To start the Agent Protocol API server:

```bash
python -m smol_dev.api
```

The API follows the [Agent Protocol specification](https://github.com/AI-Engineer-Foundation/agent-protocol) and exposes standardized endpoints for task creation and management.

Key components:

- `task_handler`: Handles new task creation
- `step_handler`: Processes individual steps within a task
- Helper functions:
  - `_generate_shared_deps`: Generates plan
  - `_generate_file_paths`: Determines file paths
  - `_generate_code`: Generates code for a specific file

Sources: [smol_dev/api.py](), [pyproject.toml:23]()

## OpenAI Integration

```mermaid
flowchart TD
    subgraph "API Functions"
        plan["plan()"]
        specify_file_paths["specify_file_paths()"]
        generate_code["generate_code()"]
    end
    
    subgraph "OpenAI API"
        chatCompletion["openai.ChatCompletion"]
        function_call["Function Calling"]
        streaming["Streaming API"]
    end
    
    plan -->|"Uses with<br/>streaming=True"| chatCompletion
    specify_file_paths -->|"Uses with<br/>function_call"| function_call
    generate_code -->|"Uses with<br/>streaming=True"| streaming
    
    function_call -->|"Part of"| chatCompletion
    streaming -->|"Part of"| chatCompletion
```

Sources: [smol_dev/prompts.py]()

### System Prompt

All OpenAI API calls use a common system prompt to maintain consistency across different code generation phases:

```
You are a top tier AI developer who is trying to write a program that will generate code for the user based on their intent.
Do not leave any todos, fully implement every feature requested.

When writing code, add comments to explain what you intend to do and why it aligns with the program plan and specific instructions from the original prompt.
```

Sources: [smol_dev/prompts.py:18-23]()

### OpenAI Function Call Integration

The file path specification uses OpenAI's function calling feature to format the response as a list of file paths.

```python
@openai_function
def file_paths(files_to_edit: List[str]) -> List[str]:
    """
    Construct a list of strings.
    """
    return files_to_edit
```

Sources: [smol_dev/prompts.py:26-32]()

### Retry Logic

The `generate_code` function includes built-in retry logic to handle potential API errors:

```python
@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(6))
async def generate_code(prompt: str, plan: str, current_file: str, stream_handler: Optional[Callable[Any, Any]] = None,
                      model: str = 'gpt-3.5-turbo-0613') -> str:
    # Function implementation
```

This uses the `tenacity` library to attempt the operation up to 6 times with exponential backoff between 1 and 60 seconds.

Sources: [smol_dev/prompts.py:102-103]()

## End-to-End Flow

```mermaid
flowchart TB
    subgraph "Input"
        prompt["Natural Language Prompt"]
    end
    
    subgraph "Phase 1: Planning"
        plan["plan()"]
        sharedDeps["shared_deps.md"]
    end
    
    subgraph "Phase 2: File Path Specification"
        specifyPaths["specify_file_paths()"]
        filePaths["List of File Paths"]
    end
    
    subgraph "Phase 3: Code Generation"
        generateCode["generate_code()"]
        codeFiles["Generated Code Files"]
    end
    
    subgraph "Output"
        finalProject["Complete Generated Project"]
    end
    
    prompt -->|"Input"| plan
    plan -->|"Creates"| sharedDeps
    
    sharedDeps -->|"Input to"| specifyPaths
    prompt -->|"Input to"| specifyPaths
    specifyPaths -->|"Produces"| filePaths
    
    filePaths -->|"For each path"| generateCode
    prompt -->|"Input to"| generateCode
    sharedDeps -->|"Input to"| generateCode
    generateCode -->|"Creates"| codeFiles
    
    codeFiles -->|"Assembled into"| finalProject
```

Sources: [smol_dev/main.py](), [smol_dev/prompts.py](), [smol_dev/api.py]()

## API Mode Internals

The Agent Protocol API mode uses a state machine approach with the following step types:

```python
class StepTypes(str, enum.Enum):
    PLAN = "plan"
    SPECIFY_FILE_PATHS = "specify_file_paths"
    GENERATE_CODE = "generate_code"
```

Each step is processed by the `step_handler` function, which delegates to the appropriate helper function based on the step type:

```python
async def step_handler(step: Step):
    task = await Agent.db.get_task(step.task_id)
    if step.name == StepTypes.PLAN:
        return await _generate_shared_deps(step)
    elif step.name == StepTypes.SPECIFY_FILE_PATHS:
        return await _generate_file_paths(task, step)
    else:
        return await _generate_code(task, step)
```

Sources: [smol_dev/api.py:11-14](), [smol_dev/api.py:83-90]()

## Utility Functions

Additional utility functions from the `utils` module are used throughout the system:

```python
# From smol_dev.utils
generate_folder(path)  # Creates a folder if it doesn't exist
write_file(path, content)  # Writes content to a file at the specified path
```

These are used for file system operations in all three modes of operation.

Sources: [smol_dev/main.py:5](), [smol_dev/api.py:6]()

## Default Models and Configuration

The default model for the Git Repo mode (main.py) is `gpt-4-0613`, while the Library and API modes default to `gpt-3.5-turbo-0613`.

This can be overridden by passing the `model` parameter to the respective functions.

Sources: [smol_dev/main.py:9](), [smol_dev/prompts.py:35](), [smol_dev/prompts.py:62](), [smol_dev/prompts.py:103]()

## Stream Handlers

Both the `plan()` and `generate_code()` functions support streaming output through a callback function:

```python
def stream_handler(chunk: bytes) -> None:
    # Process streamed chunk of text
    # chunk is a bytes object containing part of the generated content
```

This allows for real-time display or processing of the generated content as it's being produced by the OpenAI API.

Sources: [smol_dev/prompts.py:62](), [smol_dev/prompts.py:103](), [smol_dev/main.py:21-31](), [smol_dev/main.py:56-62]()

## Development Considerations

When developing with the smol-dev API, consider the following:

1. **Model Selection**: Different models have different capabilities and costs. GPT-4 produces better results but is more expensive than GPT-3.5.

2. **Rate Limiting**: The API includes retry logic, but you may still hit OpenAI's rate limits with large projects.

3. **Streaming vs. Non-streaming**: Use streaming for better user experience with real-time feedback, especially for long-running generations.

4. **Code Organization**: The generated code is only as good as the prompt and plan. Providing clear, detailed prompts leads to better results.

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive guidelines for developers who want to contribute to the smol-ai/developer project. It covers the development environment setup, codebase structure, workflow practices, and contribution process.

For information about using smol dev, see [Smol Developer Overview](#1). For API documentation, see [API Reference](#6).

## Setting Up Development Environment

### Prerequisites

- Python 3.10 or higher
- Poetry (for dependency management)
- Git

### Installation for Development

```bash
# Clone the repository
git clone https://github.com/smol-ai/developer.git
cd developer

# Install dependencies with Poetry
poetry install

# Create .env file with your OpenAI API key
echo "OPENAI_API_KEY=your_api_key_here" > .env
```

Sources:
- [pyproject.toml:10-15]()
- [.gitignore:1-2]()

### Development Environment Workflow

```mermaid
flowchart TB
    A["Clone Repository"] --> B["Install Poetry"]
    B --> C["poetry install"]
    C --> D["Configure .env File"]
    D --> E["Ready for Development"]
    
    E --> F["Make Code Changes"]
    F --> G["Run Local Tests"]
    G --> H["Commit Changes"]
    H --> I["Create Pull Request"]
```

Sources:
- [pyproject.toml:10-15]()
- [.gitignore:1-8]()

## Project Structure

The project is organized into several key components:

```mermaid
graph TD
    subgraph "Entry Points"
        MainPy["main.py (Git Repo Mode)"]
        LibMode["smol_dev Package (Library Mode)"]
        ApiMode["smol_dev/api.py (API Mode)"]
    end
    
    subgraph "Core Components"
        PromptsModule["smol_dev/prompts.py"]
        MainModule["smol_dev/main.py"]
        UtilsModule["smol_dev/utils.py"]
    end
    
    MainPy -->|Uses| MainModule
    LibMode -->|Exposes| MainModule
    ApiMode -->|Uses| PromptsModule
    
    MainModule -->|Uses| PromptsModule
    MainModule -->|Uses| UtilsModule
    PromptsModule -->|Interfaces with| OpenAI["OpenAI API"]
    PromptsModule -->|Uses| Tenacity["Retry Logic"]
```

Sources:
- [pyproject.toml:7-8]()
- [pyproject.toml:21-23]()

## Dependency Management

The project uses Poetry for dependency management. Key dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| openai | ^0.27.8 | Interface with OpenAI API |
| openai-function-call | ^0.0.5 | Helper for function calling |
| tenacity | ^8.2.2 | Retry logic for API calls |
| agent-protocol | ^1.0.0 | API mode implementation |

To add or update dependencies:
```bash
# Add a dependency
poetry add package-name

# Update dependencies
poetry update
```

Sources:
- [pyproject.toml:10-15]()
- [poetry.lock:1-1037]()

## Development Standards

### Coding Standards

1. Follow PEP 8 style guidelines
2. Use type hints where appropriate
3. Document functions and classes with docstrings
4. Keep functions focused on a single responsibility

### Git Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Test Changes"]
    D --> E["Create Pull Request"]
    E --> F["Code Review"]
    F --> G["Merge to Main"]
    
    subgraph "Contributor Repository"
    A
    B
    C
    D
    end
    
    subgraph "Main Repository"
    E
    F
    G
    end
```

1. Fork the repository
2. Create a feature branch (`feature/your-feature-name`)
3. Make your changes
4. Test thoroughly
5. Create a pull request with a clear description
6. Address feedback from code reviews

Sources:
- Standard GitHub workflow

## Building and Publishing

The project includes a Makefile with commands for building and publishing:

```bash
# Clean old builds
make clean

# Build the package
make build

# Publish to PyPI
make publish
```

Sources:
- [Makefile:1-14]()
- [pyproject.toml:1-9]()

## Core Components for Contributors

When contributing to the project, you'll likely be working with these key components:

### `smol_dev/prompts.py`

This module contains the prompt engineering logic and interfaces with the OpenAI API. Modify this file when:
- Improving prompt templates
- Enhancing LLM interactions
- Adding new capabilities related to prompt engineering

### `smol_dev/main.py`

The core implementation of the three-phase process (planning, file path specification, code generation). Modify this file when:
- Changing the core algorithm
- Adding features to the main generation pipeline
- Optimizing the generation process

### `smol_dev/api.py`

Implements the Agent Protocol API for remote interaction. Modify this file when:
- Enhancing API functionality
- Adding new endpoints
- Improving API performance or error handling

### `smol_dev/utils.py`

Contains helper functions used across the system. Modify this file when:
- Adding utility functions
- Fixing bugs in existing utilities
- Optimizing helper functions

## Contribution Workflow Diagram

```mermaid
sequenceDiagram
    participant Developer
    participant GitRepo as "GitHub Repository"
    participant CI as "CI/CD Pipeline"
    participant Package as "PyPI Package"
    
    Developer->>GitRepo: Fork Repository
    Developer->>Developer: Create Feature Branch
    Developer->>Developer: Make Changes
    Developer->>Developer: Test Locally
    Developer->>GitRepo: Create Pull Request
    GitRepo->>CI: Run Checks
    CI-->>GitRepo: Report Results
    GitRepo->>Developer: Request Changes (if needed)
    Developer->>GitRepo: Address Feedback
    GitRepo->>GitRepo: Merge PR to Main
    GitRepo->>Package: Release New Version
```

Sources:
- [pyproject.toml:1-9]()
- [Makefile:1-14]()

## Testing Contributions

While there isn't an explicit test suite in the provided files, you should:

1. Test your changes locally by running the tool with various prompts
2. Verify functionality across all three modes (Git Repo, Library, API) if your changes affect shared components
3. Check that generated output meets quality standards

## Environment Configuration

The project uses environment variables for configuration:

| Variable | Purpose |
|----------|---------|
| OPENAI_API_KEY | Authentication for OpenAI API calls |

These should be set in a `.env` file (which is ignored by git) for local development.

Sources:
- [.gitignore:1]()

## Version Control Practices

### Generated Code

Generated code is ignored by git:
```
/generated/*
!/generated/.gitkeep
```

This ensures that test outputs don't pollute the repository.

Sources:
- [.gitignore:9-13]()

## Release Process

To release a new version:

1. Update the version number in `pyproject.toml`
2. Run `make build` to create distribution packages
3. Run `make publish` to upload to PyPI

Current version: 0.0.3 (as specified in pyproject.toml)

Sources:
- [pyproject.toml:3]()
- [Makefile:3-11]()

## Getting Help

If you need assistance while contributing:

1. Check existing GitHub issues for similar problems
2. Create a new issue with a clear description of your problem
3. Provide context about your development environment and the specific component you're working on

By following these guidelines, you'll help maintain a high-quality codebase and make the contribution process smooth for everyone involved.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [readme.md](readme.md)
- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



This document provides guidance for identifying and resolving common issues encountered when using the smol developer system. It covers configuration problems, API-related errors, code generation failures, and offers solutions for each type of issue. For information about how to use smol developer, see [Smol Developer Overview](#1) and [Usage Modes](#3).

## Common Issues

### API Configuration Issues

The most frequent issues with smol developer relate to OpenAI API configuration and usage.

#### OpenAI API Key Not Set

**Symptoms:**
- Error messages with `Authentication error` or `Invalid API key`
- Code generation stops during the first API call
- Log entries showing API authentication failures

**Solutions:**
1. Ensure you have a valid OpenAI API key
2. Set it as an environment variable:
   ```bash
   export OPENAI_API_KEY=sk-your-key-here
   ```
3. Or create a `.env` file in the project root with content similar to `.example.env`

Sources: [.example.env:1-1]()

#### API Rate Limits and Timeouts

**Symptoms:**
- Errors containing `RateLimitError` or `ServiceUnavailableError`
- Code generation stopping unexpectedly
- Slow response times or timeouts

**Solutions:**
1. Wait and try again - the system includes automatic retry logic
2. Try a different model with higher rate limits or lower usage:
   ```bash
   python main.py --prompt "your prompt" --model=gpt-3.5-turbo-0613
   ```
3. Break complex projects into smaller generation tasks

Sources: [smol_dev/prompts.py:102-103](), [smol_dev/main.py:9-10]()

## Mode-Specific Troubleshooting

### Git Repo Mode Issues

#### Installation Failures

**Symptoms:**
- `ModuleNotFoundError` when running commands
- Poetry-related errors

**Solutions:**
1. Make sure Poetry is installed:
   ```bash
   pip install poetry
   ```
2. Install dependencies correctly:
   ```bash
   cd developer
   poetry install
   ```
3. Check for Python version compatibility (Poetry may have requirements)

Sources: [readme.md:32-35]()

#### Command Line Argument Errors

**Symptoms:**
- "argument --prompt is required" errors
- Issues with the debug flag or generate_folder_path

**Solutions:**
1. Ensure you're providing the required prompt argument:
   ```bash
   python main.py --prompt "your prompt"
   ```
2. Check argument formatting and syntax
3. For longer prompts, use a file:
   ```bash
   python main.py --prompt prompt.md
   ```

Sources: [readme.md:41-43](), [smol_dev/main.py:94-98]()

### Library Mode Issues

#### Import Problems

**Symptoms:**
- `ModuleNotFoundError: No module named 'smol_dev'`
- Other import errors when using the library

**Solutions:**
1. Verify the library is installed correctly:
   ```bash
   pip install smol_dev
   ```
2. Check you're importing the correct modules:
   ```python
   from smol_dev.prompts import plan, specify_file_paths, generate_code_sync
   ```

Sources: [readme.md:80-86](), [smol_dev/__init__.py:1-2]()

#### Function Usage Errors

**Symptoms:**
- TypeErrors or argument errors when calling functions
- Unexpected function behavior

**Solutions:**
1. Review the function signatures in the example code
2. Ensure the proper order of operations: first `plan()`, then `specify_file_paths()`, then `generate_code_sync()`
3. Pass consistent prompt and shared_deps values between functions

Sources: [readme.md:90-104]()

### API Mode Issues

**Symptoms:**
- Unable to connect to server
- HTTP errors when making requests

**Solutions:**
1. Verify the server is running with:
   ```bash
   poetry run api
   ```
2. Check that ports aren't already in use
3. Ensure correct request format in your API calls

Sources: [readme.md:107-114](), [readme.md:119-125]()

## Code Generation Quality Issues

### Incomplete or Incorrect Code

**Symptoms:**
- Generated code has syntax errors
- Missing files or incomplete implementation
- Inconsistencies between files

**Solutions:**
1. Enable debug mode to see verbose output:
   ```bash
   python main.py --prompt "prompt" --debug True
   ```
2. Make your prompt more specific and detailed
3. Check the `shared_deps.md` file to understand the AI's plan
4. Try a more advanced model like GPT-4:
   ```bash
   python main.py --prompt "prompt" --model=gpt-4-0613
   ```

Sources: [smol_dev/main.py:16-38](), [smol_dev/main.py:50-71]()

### Code Formatting Issues

**Symptoms:**
- Generated code contains markdown code fences (```code```)
- Unexpected formatting in the output files

**Solutions:**
The system uses a regex pattern to strip code fences, but it may occasionally fail:
1. Manually remove code fences if needed
2. Try generating the problematic file again

Sources: [smol_dev/prompts.py:176-178]()

## System Architecture and Error Flow

### Troubleshooting System Architecture

Below is a diagram showing the main components of smol developer and where errors typically occur:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"] --> B["prompt parameter in main.py"]
    end
    
    subgraph "Code Entity Space"
        B --> C["plan() in prompts.py"]
        C --> D["shared_deps variable"]
        D --> E["specify_file_paths() in prompts.py"]
        E --> F["file_paths array"]
        F --> G["generate_code_sync() loop"]
        G --> H["write_file() in utils.py"]
    end
    
    subgraph "Error Points"
        Z1["API_KEY Missing"] -.-> C & E & G
        Z2["API Rate Limiting"] -.-> C & E & G
        Z3["Code Parse Error"] -.-> G
        Z4["File System Error"] -.-> H
    end
```

Sources: [smol_dev/main.py:11-72](), [smol_dev/prompts.py:35-185]()

### Error Handling Flow

This diagram shows how errors are handled in the smol developer system:

```mermaid
flowchart TD
    A["API Call in prompts.py"] --> B{"Success?"}
    B -->|Yes| C["Process Response"]
    B -->|No| D["@retry decorator"]
    D --> E{"Attempts < 6?"}
    E -->|Yes| F["wait_random_exponential Backoff"]
    F --> A
    E -->|No| G["Final Error Raised"]
    G --> H["Logger.info() Error"]
    
    C --> I["regex pattern check"]
    I --> J{"Code Blocks Found?"}
    J -->|Yes| K["Return Extracted Code"]
    J -->|No| L["Return Raw Response"]
```

Sources: [smol_dev/prompts.py:102-103](), [smol_dev/prompts.py:176-178]()

## Error to Component Mapping

This diagram maps specific errors to the code components where they occur:

```mermaid
graph TD
    subgraph "API Errors"
        A1["AuthenticationError"] --> B1["openai.ChatCompletion.create()"]
        A2["RateLimitError"] --> B1
        A3["ServiceUnavailableError"] --> B1
    end
    
    subgraph "Processing Errors"
        C1["JSON Parse Error"] --> D1["file_paths() function"]
        C2["Regex Match Failure"] --> D2["re.findall() in prompts.py:177"]
    end
    
    subgraph "File System Errors"
        E1["FileNotFoundError"] --> F1["write_file() in utils.py"]
        E2["PermissionError"] --> F1
    end
    
    B1 --> G["plan(), specify_file_paths(), generate_code()"]
```

Sources: [smol_dev/prompts.py:33-178]()

## Advanced Troubleshooting

### Debugging with Verbose Output

For more detailed troubleshooting, enable debug mode:

```bash
python main.py --prompt "your prompt" --debug True
```

This provides:
- Character streaming information
- Full shared dependencies plan
- List of generated file paths
- Generated code for each file

Sources: [smol_dev/main.py:16-38](), [smol_dev/main.py:50-71]()

### Retry Mechanism

The system uses the tenacity library for resilient API calls:

```mermaid
flowchart LR
    A["generate_code() API Call"] --> B["@retry decorator"]
    B --> C["wait_random_exponential"]
    C --> D["min=1, max=60 seconds"]
    B --> E["stop_after_attempt(6)"]
    E --> F{"Max Retries?"}
    F -->|No| A
    F -->|Yes| G["Exception Raised"]
```

Sources: [smol_dev/prompts.py:102-103]()

### Common Error Table

| Error Type | Possible Causes | Solutions |
|------------|-----------------|-----------|
| Authentication Error | Missing/invalid API key | Set OPENAI_API_KEY correctly |
| Rate Limit Error | Too many requests | Wait, use different model, or reduce request frequency |
| Module Not Found | Installation issues | Check installation (poetry/pip) |
| File Not Found | Path issues | Check folder permissions and paths |
| JSON Parse Error | API response format issues | Try different model or simpler prompt |
| Code Generation Error | Complex prompts | Simplify prompt, try GPT-4, check shared_deps.md |

## Conclusion

Most issues with smol developer can be resolved by:
1. Ensuring proper API key configuration
2. Using debug mode to identify the specific failure point
3. Simplifying complex prompts or breaking them into smaller pieces
4. Trying different models for different use cases

If you encounter persistent issues not covered in this guide, check the source code or open an issue on the GitHub repository.
<!-- source: DeepWiki mcp.deepwiki.com · repo smol-ai/developer · page 3 Usage Modes · fetched 2026-11-19 -->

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


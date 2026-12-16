<!-- source: DeepWiki mcp.deepwiki.com · repo smol-ai/developer · page 4 Core Components · fetched 2026-11-19 -->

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


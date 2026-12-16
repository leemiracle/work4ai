<!-- source: DeepWiki mcp.deepwiki.com · repo AntonOsika/gpt-engineer · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.gitignore](.gitignore)
- [DISCLAIMER.md](DISCLAIMER.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [TERMS_OF_USE.md](TERMS_OF_USE.md)
- [citation.cff](citation.cff)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tox.ini](tox.ini)

</details>



This document provides an introduction to gpt-engineer, a platform for AI-assisted code generation. It explains the purpose, primary components, and overall architecture of the system. gpt-engineer enables users to specify software requirements in natural language and have AI generate and execute code based on those specifications. For detailed installation instructions, see [Installation Guide](#2), and for usage information, see [User Guide](#3).

## What is gpt-engineer?

gpt-engineer is an open-source platform that allows you to:

- Specify software requirements in natural language
- Have an AI automatically write and execute code based on your specifications
- Request improvements to existing codebases

The platform acts as an intermediary between users and large language models (LLMs), providing a structured workflow for generating, executing, and iterating on code projects.

Sources: [README.md:10-21](), [pyproject.toml:1-11]()

## System Architecture Overview

gpt-engineer is built around a modular architecture with several key components:

```mermaid
flowchart TD
    User[("User")]
    CLI["CLI Interface (gpte)"]
    Agent["CliAgent"]
    AI["AI Interface"]
    LLM["Language Models\n(OpenAI, Azure, Anthropic, etc.)"]
    Memory["DiskMemory"]
    Files["FilesDict"]
    Execution["DiskExecutionEnv"]
    
    User -->|"Provides prompt"| CLI
    CLI -->|"Invokes"| Agent
    Agent -->|"Uses"| AI
    Agent -->|"Manages"| Memory
    Agent -->|"Uses"| Execution
    AI -->|"Calls"| LLM
    Memory -->|"Stores"| Files
    Execution -->|"Runs"| Files
    
    subgraph "Core Components"
        Agent
        AI
        Memory
        Execution
    end
```

The system follows a clear separation of concerns with specialized components handling different aspects of the code generation and execution process. The CLI serves as the entry point, with the Agent orchestrating the workflow and delegating tasks to other components.

Sources: [README.md:21-67](), [pyproject.toml:66-71]()

## Key Components

### Command Line Interface

gpt-engineer provides a command-line interface through the `gpte` command (with aliases `ge` and `gpt-engineer`). The CLI handles user input, project configuration, and invokes the appropriate agent functionality.

```mermaid
classDiagram
    class CLI {
        gpte command
        ge command (alias)
        gpt-engineer command (alias)
    }
    
    class Mode {
        Default mode: Generate new code
        Improve mode (-i): Enhance existing code
    }
    
    CLI --> Mode
```

Sources: [pyproject.toml:66-71](), [README.md:56-66]()

### Agent System

The Agent system orchestrates the entire code generation and improvement process. The core implementation is `CliAgent`, which coordinates between the AI, memory, and execution components.

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt): FilesDict
        +improve(files_dict, prompt): FilesDict
    }
    
    class CliAgent {
        -ai: AI
        -memory: DiskMemory
        -execution_env: DiskExecutionEnv
        -code_gen_fn
        -process_code_fn
        -improve_fn
        +init(prompt): FilesDict
        +improve(files_dict, prompt): FilesDict
    }
    
    class SimpleAgent {
        -ai: AI
        -memory: BaseMemory
        -execution_env: BaseExecutionEnv
        +init(prompt): FilesDict
        +improve(files_dict, prompt): FilesDict
    }
    
    BaseAgent <|-- CliAgent
    BaseAgent <|-- SimpleAgent
```

The Agent implements two primary workflows:
1. **Generation**: Creating new code from a natural language prompt
2. **Improvement**: Enhancing existing code based on improvement instructions

Sources: [README.md:56-66]()

### AI Interface

The AI component manages communication with language models, handling API calls, token tracking, and message formatting. It supports multiple model providers including OpenAI, Azure OpenAI, Anthropic, and open-source models.

```mermaid
classDiagram
    class AI {
        +model_name: str
        +temperature: float
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name): List[Message]
        +next(messages, prompt, step_name): List[Message]
    }
    
    class TokenUsageLog {
        +log_tokens(tokens_used, step_name)
    }
    
    AI --> TokenUsageLog
```

Sources: [README.md:92-107](), [pyproject.toml:22-40]()

### File System and Memory

gpt-engineer uses an abstraction layer for file management through the `FilesDict` class and persistent storage via `DiskMemory`. This enables the system to manage generated code files, track changes, and store execution results.

```mermaid
classDiagram
    class DiskMemory {
        +path: Path
        +__getitem__(key): str
        +__setitem__(key, val): None
        +log(key, val): None
    }
    
    class FilesDict {
        +__setitem__(key, value): None
        +to_chat(): str
        +to_log(): str
    }
    
    DiskMemory --> FilesDict: Stores
```

Sources: [README.md:56-67]()

### Execution Environment

The `DiskExecutionEnv` provides a controlled environment for running generated code, capturing outputs, and handling errors. This enables the system to validate the functionality of generated code and provide feedback to the user.

```mermaid
classDiagram
    class DiskExecutionEnv {
        +upload(files): DiskExecutionEnv
        +download(): FilesDict
        +run(command, timeout): Tuple[str, str, int]
    }
    
    DiskExecutionEnv --> FilesDict: Manages
```

Sources: [README.md:56-67]()

## Workflow and Operation

gpt-engineer operates in two primary modes: code generation and code improvement.

### Code Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Tool
    participant Agent as CliAgent
    participant AI as AI Interface
    participant LLM as Language Model
    participant Disk as DiskMemory
    participant Exec as DiskExecutionEnv
    
    User->>CLI: gpte <project_dir>
    CLI->>Agent: init(prompt)
    Agent->>AI: generate code
    AI->>LLM: Send prompt
    LLM-->>AI: Return generated code
    AI-->>Agent: Return code
    
    Agent->>AI: generate entrypoint
    AI->>LLM: Request entrypoint
    LLM-->>AI: Return entrypoint
    AI-->>Agent: Return entrypoint
    
    Agent->>Disk: Store code
    Agent->>Exec: Execute code
    Exec-->>Agent: Return execution results
    Agent-->>CLI: Return files
    CLI-->>User: Display results
```

To use this workflow:
1. Create an empty folder for your project
2. Create a file called `prompt` (no extension) inside this folder with your requirements
3. Run `gpte <project_dir>` with the path to your folder

Sources: [README.md:56-61]()

### Code Improvement Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Tool
    participant Agent as CliAgent
    participant AI as AI Interface
    participant LLM as Language Model
    participant Disk as DiskMemory
    participant Exec as DiskExecutionEnv
    
    User->>CLI: gpte <project_dir> -i
    CLI->>Agent: improve(files_dict, prompt)
    Agent->>AI: improve code
    AI->>LLM: Send existing code + improvement prompt
    LLM-->>AI: Return improved code (as diffs)
    AI-->>Agent: Return improved code
    
    Agent->>Disk: Store improved code
    Agent->>Exec: Execute improved code
    Exec-->>Agent: Return execution results
    Agent-->>CLI: Return improved files
    CLI-->>User: Display results
```

To use this workflow:
1. Locate a folder with existing code
2. Create a file called `prompt` with instructions for improvements
3. Run `gpte <project_dir> -i` with the path to your folder

Sources: [README.md:62-66]()

## Advanced Features

### Customizing AI Behavior

gpt-engineer allows customizing the "identity" of the AI agent through preprompts. By overriding the default prompts in the `preprompts` folder, users can control how the AI approaches code generation tasks.

```bash
gpte <project_dir> --use-custom-preprompts
```

Sources: [README.md:92-96]()

### Vision Support

For vision-capable models, gpt-engineer can accept image inputs alongside text prompts. This is useful for adding UX or architecture diagrams as additional context.

```bash
gpte <project_dir> gpt-4-vision-preview --prompt_file prompt/text --image_directory prompt/images
```

Sources: [README.md:98-101]()

### Benchmarking

gpt-engineer includes a benchmarking system (`bench` command) for evaluating different agent implementations against standard datasets:

```mermaid
flowchart TD
    B["Benchmark System (bench)"]
    C["BenchConfig (TOML)"]
    D["Benchmarks"]
    E["APPS Benchmark"]
    F["MBPP Benchmark"]
    H["Agent Implementation"]
    I["run(agent, benchmark)"]
    J["Execute Task"]
    K["Generate Code"]
    L["Test Generated Code"]
    N["Results Collection"]
    
    B -->|"Loads"| C
    C -->|"Defines"| D
    D -->|"Includes"| E
    D -->|"Includes"| F
    B -->|"Loads"| H
    B -->|"For each benchmark"| I
    I -->|"For each task"| J
    J -->|"agent.improve"| K
    J -->|"Execute"| L
    I -->|"Collect"| N
```

Sources: [README.md:68-75](), [pyproject.toml:66-71]()

## Conclusion

gpt-engineer is a flexible platform for AI-assisted code generation, leveraging large language models to translate natural language specifications into functional code. Its modular architecture allows for extensibility and customization, while the command-line interface provides a straightforward entry point for users of all experience levels.

For more details on using gpt-engineer, refer to the [User Guide](#3) and [Technical Reference](#5) sections of this documentation.

Sources: [README.md:109-117](), [pyproject.toml:1-11]()

---


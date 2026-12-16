# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [gpt_engineer/applications/cli/__init__.py](gpt_engineer/applications/cli/__init__.py)
- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/__init__.py](gpt_engineer/core/__init__.py)
- [gpt_engineer/core/base_agent.py](gpt_engineer/core/base_agent.py)
- [gpt_engineer/core/base_execution_env.py](gpt_engineer/core/base_execution_env.py)
- [gpt_engineer/core/base_memory.py](gpt_engineer/core/base_memory.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/core/preprompts_holder.py](gpt_engineer/core/preprompts_holder.py)
- [gpt_engineer/tools/__init__.py](gpt_engineer/tools/__init__.py)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [gpt_engineer/tools/supported_languages.py](gpt_engineer/tools/supported_languages.py)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)
- [tests/core/test_file_selector_enhancements.py](tests/core/test_file_selector_enhancements.py)
- [tox.ini](tox.ini)

</details>



This document provides a comprehensive overview of the gpt-engineer architecture, explaining the main components and how they interact to facilitate AI-assisted code generation and improvement. The system architecture is designed with a modular approach, enabling flexibility, extensibility, and clear separation of concerns.

For information about the key concepts and terminology used in gpt-engineer, see [Key Concepts](#1.2). For detailed information about specific components, refer to the [Technical Reference](#5) section.

## Overview of Architectural Design

GPT-Engineer follows a clean architecture pattern with core domain entities, interface abstractions, and concrete implementations. The system is designed around a command-line interface that orchestrates interactions between various components to generate or improve code based on natural language prompts.

```mermaid
graph TD
    User(("User")) -->|"Interacts with"| CLI["CLI (gpte)"]
    CLI -->|"Uses"| CliAgent["CliAgent"]
    CliAgent -->|"Initializes/Improves"| FilesDict["FilesDict"]
    CliAgent -->|"Uses"| AI["AI"]
    CliAgent -->|"Stores in"| Memory["DiskMemory"]
    CliAgent -->|"Executes in"| ExecEnv["DiskExecutionEnv"]
    CliAgent -->|"Uses"| Preprompts["PrepromptsHolder"]
    
    AI -->|"Communicates with"| LLMProviders["LLM Providers\n(OpenAI, Azure, Anthropic, Open LLMs)"]
    
    subgraph "Core Components"
        FilesDict
        AI
        Memory
        ExecEnv
        Preprompts
    end
```

The diagram above illustrates the high-level architecture of gpt-engineer, showing how the user interacts with the CLI, which uses the `CliAgent` to coordinate interactions between core components such as `AI`, `DiskMemory`, and `DiskExecutionEnv`.

Sources: [gpt_engineer/applications/cli/main.py:280-560](), [gpt_engineer/applications/cli/cli_agent.py:36-232]()

## Core Component Relationships

The system is built around several key abstractions and their implementations, organized in a hierarchy that promotes code reuse and extension.

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt): FilesDict
        +improve(files_dict, prompt): FilesDict
    }
    
    class CliAgent {
        -ai: AI
        -memory: BaseMemory
        -execution_env: BaseExecutionEnv
        -code_gen_fn: function
        -improve_fn: function
        -process_code_fn: function
        -preprompts_holder: PrepromptsHolder
        +init(prompt): FilesDict
        +improve(files_dict, prompt): FilesDict
    }
    
    class BaseMemory {
        <<interface>>
        +__getitem__(key): str
        +__setitem__(key, val): None
        +log(key, val): None
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key): str
        +__setitem__(key, val): None
        +log(key, val): None
        +archive_logs(): None
    }
    
    class BaseExecutionEnv {
        <<abstract>>
        +run(command, timeout): Tuple[str, str, int]
        +popen(command): Popen
        +upload(files): BaseExecutionEnv
        +download(): FilesDict
    }
    
    class DiskExecutionEnv {
        +run(command, timeout): Tuple[str, str, int]
        +popen(command): Popen
        +upload(files): DiskExecutionEnv
        +download(): FilesDict
    }
    
    class AI {
        +model_name: str
        +temperature: float
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name): List[Message]
        +next(messages, prompt, step_name): List[Message]
    }
    
    class FilesDict {
        +__setitem__(key, value): None
        +to_chat(): str
        +to_log(): str
    }
    
    class PrepromptsHolder {
        +preprompts_path: Path
        +get_preprompts(): Dict[str, str]
    }
    
    BaseAgent <|-- CliAgent
    BaseMemory <|.. DiskMemory
    BaseExecutionEnv <|-- DiskExecutionEnv
    
    CliAgent --> AI
    CliAgent --> BaseMemory
    CliAgent --> BaseExecutionEnv
    CliAgent --> PrepromptsHolder
```

The class diagram above shows the relationships between key classes in the system. The `BaseAgent` abstract class defines the interface for agents, while `CliAgent` provides a concrete implementation that coordinates the code generation and improvement process.

Sources: [gpt_engineer/core/base_agent.py:16-31](), [gpt_engineer/applications/cli/cli_agent.py:36-232](), [gpt_engineer/core/base_memory.py:15](), [gpt_engineer/core/base_execution_env.py:8-42](), [gpt_engineer/core/preprompts_holder.py:7-29]()

## Workflow: Code Generation

The code generation workflow is a multi-step process that transforms a natural language prompt into executable code:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (gpte)"
    participant Agent as "CliAgent"
    participant AI
    participant Memory as "DiskMemory"
    participant Exec as "DiskExecutionEnv"
    
    User->>CLI: "gpte <project_dir>"
    CLI->>Agent: "init(prompt)"
    
    Note over Agent: Generation Phase
    Agent->>AI: "code_gen_fn(prompt, memory, preprompts_holder)"
    AI->>AI: "Generate code based on prompt"
    AI-->>Agent: "Return generated files"
    
    Note over Agent: Entrypoint Phase
    Agent->>AI: "gen_entrypoint(prompt, files_dict, memory, preprompts_holder)"
    AI->>AI: "Generate run.sh script"
    AI-->>Agent: "Return entrypoint code"
    
    Note over Agent: Execution Phase
    Agent->>Exec: "process_code_fn(ai, execution_env, files_dict)"
    Exec->>Exec: "Upload and execute code"
    Exec-->>Agent: "Return execution results"
    
    Agent-->>CLI: "Return combined files_dict"
    CLI-->>User: "Display generated code"
```

The sequence diagram illustrates the code generation workflow, showing how the user's prompt is processed by the `CliAgent` through multiple steps including code generation, entrypoint creation, and code execution.

Sources: [gpt_engineer/applications/cli/cli_agent.py:152-183](), [gpt_engineer/core/default/steps.py:121-150](), [gpt_engineer/core/default/steps.py:153-202](), [gpt_engineer/core/default/steps.py:205-268]()

## Workflow: Code Improvement

The code improvement workflow enables modifying existing code based on natural language instructions:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (gpte)"
    participant FileSelector
    participant Agent as "CliAgent"
    participant AI
    participant Memory as "DiskMemory"
    
    User->>CLI: "gpte <project_dir> -i"
    CLI->>FileSelector: "ask_for_files()"
    FileSelector-->>CLI: "Return selected files_dict"
    
    CLI->>Agent: "improve(files_dict, prompt)"
    
    Agent->>AI: "improve_fn(ai, prompt, files_dict, memory, preprompts_holder)"
    
    AI->>AI: "Parse and apply diffs to files"
    AI-->>Agent: "Return improved files"
    
    Agent-->>CLI: "Return updated files_dict"
    
    CLI->>CLI: "Show diff between original and improved code"
    CLI->>User: "Ask for confirmation to apply changes"
    User->>CLI: "Confirm changes"
    
    CLI->>CLI: "Apply changes to project files"
    CLI-->>User: "Confirm completion"
```

This sequence diagram shows the code improvement workflow, where existing code is modified based on a prompt. The `FileSelector` allows users to choose which files to improve, and the `CliAgent` uses the `improve_fn` function to generate and apply improvements.

Sources: [gpt_engineer/applications/cli/main.py:514-541](), [gpt_engineer/applications/cli/cli_agent.py:185-232](), [gpt_engineer/core/default/steps.py:271-312](), [gpt_engineer/core/default/steps.py:315-337]()

## Core Component Details

### Agent System

The agent system is the primary orchestrator in gpt-engineer, coordinating interactions between components to generate or improve code.

#### BaseAgent

`BaseAgent` is an abstract base class that defines the interface for agents with two primary methods:
- `init(prompt)`: Generates code from a prompt
- `improve(files_dict, prompt)`: Improves existing code based on a prompt

#### CliAgent

`CliAgent` is the concrete implementation used by the CLI, which:
- Manages the code generation lifecycle
- Coordinates interactions between AI, memory, and execution environment
- Configures and executes different generation strategies (standard, lite, clarified)
- Handles code improvement via diffs

Sources: [gpt_engineer/core/base_agent.py:16-31](), [gpt_engineer/applications/cli/cli_agent.py:36-232]()

### AI Interface

The AI interface manages communication with language models:

#### AI Class

The `AI` class provides a unified interface to language models with the following responsibilities:
- Managing API communication with different LLM providers
- Handling message formatting and conversation management
- Tracking token usage

```mermaid
graph TD
    AI["AI Class"] -->|"Provides methods"| Start["start(system, user, step_name)"]
    AI -->|"Provides methods"| Next["next(messages, prompt, step_name)"]
    
    Start -->|"Initializes"| Conversation["Conversation with LLM"]
    Next -->|"Continues"| Conversation
    
    AI -->|"Supports"| OpenAI["OpenAI Models"]
    AI -->|"Supports"| Azure["Azure OpenAI"]
    AI -->|"Supports"| Anthropic["Anthropic Models"]
    AI -->|"Supports"| OpenLLMs["Open-source LLMs"]
```

This diagram shows how the `AI` class provides methods to start and continue conversations with various language model providers.

Sources: [gpt_engineer/applications/cli/main.py:457-465]()

### File Processing System

The file processing system handles the creation, manipulation, and storage of code files:

#### FilesDict

`FilesDict` is a specialized dictionary class that represents a collection of files with methods for:
- Converting files to a chat-friendly format
- Converting files to a log-friendly format
- File validation

#### Chat to Files Conversion

The system includes utilities to:
- Parse code blocks from LLM outputs (`chat_to_files_dict`)
- Extract and apply diffs to existing code (`parse_diffs`, `apply_diffs`)
- Validate and correct diffs

```mermaid
graph TD
    ChatOutput["LLM Chat Output"] -->|"Processed by"| Parser["chat_to_files_dict()"]
    Parser -->|"Creates"| Files["FilesDict"]
    
    ChatOutput -->|"For improvements"| DiffParser["parse_diffs()"]
    DiffParser -->|"Creates"| Diffs["Diff Objects"]
    
    Files -->|"Original"| DiffApplier["apply_diffs()"]
    Diffs -->|"Changes"| DiffApplier
    DiffApplier -->|"Produces"| UpdatedFiles["Updated FilesDict"]
```

This diagram illustrates how the file processing system converts chat outputs from LLMs into code files, and how it processes diffs for code improvements.

Sources: [gpt_engineer/core/default/steps.py:148-150](), [gpt_engineer/core/default/steps.py:347-360]()

### Memory System

The memory system handles the persistence of code and related data:

#### BaseMemory

`BaseMemory` is an interface that defines how data is stored and retrieved, with methods:
- `__getitem__(key)`: Retrieves a value
- `__setitem__(key, val)`: Stores a value
- `log(key, val)`: Logs information

#### DiskMemory

`DiskMemory` is a concrete implementation that stores data on disk with:
- File-based storage organization
- Log archiving functionality
- Project memory management

Sources: [gpt_engineer/core/base_memory.py:15](), [gpt_engineer/applications/cli/main.py:500]()

### Execution Environment

The execution environment handles the running of generated code:

#### BaseExecutionEnv

`BaseExecutionEnv` is an abstract class defining how code is executed, with methods:
- `run(command, timeout)`: Executes a command
- `popen(command)`: Creates a process
- `upload(files)`: Uploads files to the environment
- `download()`: Downloads files from the environment

#### DiskExecutionEnv

`DiskExecutionEnv` is a concrete implementation that executes code on the local file system.

Sources: [gpt_engineer/core/base_execution_env.py:8-42](), [gpt_engineer/applications/cli/main.py:503]()

## Step Functions and Code Generation Strategies

GPT-Engineer provides multiple strategies for code generation and processing:

### Standard Code Generation

The standard code generation process uses:
- `gen_code`: Generates code from a prompt
- `gen_entrypoint`: Creates an executable entrypoint (run.sh)
- `execute_entrypoint`: Executes the generated code

### Alternative Strategies

Alternative code generation strategies include:
- `lite_gen`: Simplified generation using only the main prompt
- `clarified_gen`: Interactive clarification with the user before code generation
- `self_heal`: Automatic fixing of code that doesn't run properly

```mermaid
graph TD
    Prompt["User Prompt"] -->|"Standard"| GenCode["gen_code()"]
    Prompt -->|"Simplified"| LiteGen["lite_gen()"]
    Prompt -->|"Interactive"| ClarifiedGen["clarified_gen()"]
    
    GenCode -->|"Produces"| Code["Generated Code"]
    LiteGen -->|"Produces"| Code
    ClarifiedGen -->|"Produces"| Code
    
    Code -->|"Standard"| ExecuteEntrypoint["execute_entrypoint()"]
    Code -->|"Auto-fixing"| SelfHeal["self_heal()"]
    
    ExecuteEntrypoint -->|"Runs"| RunningCode["Executing Code"]
    SelfHeal -->|"Runs and fixes"| RunningCode
```

This diagram shows how different code generation strategies transform user prompts into code, and how different execution strategies handle the generated code.

Sources: [gpt_engineer/core/default/steps.py:121-150](), [gpt_engineer/tools/custom_steps.py:122-195](), [gpt_engineer/tools/custom_steps.py:198-233](), [gpt_engineer/tools/custom_steps.py:40-119]()

## CLI Integration and User Interaction

The CLI provides the main entry point for users to interact with gpt-engineer:

```mermaid
graph TD
    User(("User")) -->|"Invokes"| CLI["gpte CLI Command"]
    
    CLI -->|"Modes"| Modes["Command Modes"]
    Modes -->|"gpte <project_dir>"| Generate["Generate New Code"]
    Modes -->|"gpte <project_dir> -i"| Improve["Improve Existing Code"]
    
    CLI -->|"Options"| Options["Command Options"]
    Options -->|"--model"| Model["Select LLM Model"]
    Options -->|"--temperature"| Temp["Set Temperature"]
    Options -->|"--lite"| Lite["Use Lite Mode"]
    Options -->|"--clarify"| Clarify["Use Clarify Mode"]
    Options -->|"--self-heal"| SelfHeal["Use Self-Heal Mode"]
    
    Generate -->|"Creates"| Project["Project Files"]
    Improve -->|"Modifies"| Project
```

This diagram shows how users interact with the gpt-engineer CLI, which provides different modes and options for code generation and improvement.

Sources: [gpt_engineer/applications/cli/main.py:271-279](), [gpt_engineer/applications/cli/main.py:281-380]()

## Cross-Cutting Concerns

### Prompt Processing

Prompts are central to gpt-engineer's functionality:

#### Prompt Class

The `Prompt` class encapsulates user instructions with:
- Text content
- Optional image content for vision-capable models
- Entrypoint-specific instructions

#### PrepromptsHolder

The `PrepromptsHolder` manages system prompts that guide the AI:
- Roadmap instructions
- Code generation templates
- Improvement instructions
- Philosophy and coding standards

Sources: [gpt_engineer/applications/cli/main.py:496-498](), [gpt_engineer/core/preprompts_holder.py:7-29]()

### Language Model Integration

GPT-Engineer supports multiple language model providers:
- OpenAI (default)
- Azure OpenAI
- Anthropic
- Open-source LLMs

Integration is managed through a unified API interface that handles authentication, prompt formatting, and response processing.

Sources: [gpt_engineer/applications/cli/main.py:457-465]()

## System Extensions

GPT-Engineer includes several extension points for advanced functionality:

### Benchmarking System

A benchmarking system allows evaluation of different agent implementations against standard datasets like APPS, MBPP, and more.

### Supported Languages

GPT-Engineer can process code in multiple languages:

| Language    | File Extensions                         |
|-------------|----------------------------------------|
| Python      | .py                                    |
| JavaScript  | .js, .mjs                              |
| TypeScript  | .ts, .tsx                              |
| HTML        | .html, .htm                            |
| CSS         | .css                                   |
| Java        | .java                                  |
| C#          | .cs                                    |
| Ruby        | .rb, .erb                              |
| PHP         | .php, .phtml, .php3, etc.             |
| Go          | .go                                    |
| Rust        | .rs                                    |
| C++         | .cpp, .cc, .cxx, .h, .hpp, .hxx       |
| C           | .c, .h                                 |
| Markdown    | .md                                    |
| Arduino C   | .ino                                   |

Sources: [gpt_engineer/tools/supported_languages.py:8-58]()

## Conclusion

The GPT-Engineer architecture is designed with modularity and extensibility in mind, allowing for flexible code generation and improvement workflows. The system follows a clean separation of concerns with well-defined interfaces between components, making it easy to extend or replace individual parts. The architecture enables multiple code generation strategies to accommodate different user needs, from simple generation to interactive clarification and automatic self-healing.

For detailed implementation information about specific components, refer to the [Technical Reference](#5) section, particularly [CLI and Agent System](#5.1), [AI Interface](#5.2), [File Processing System](#5.3), [Execution Environment](#5.4), and [Memory and Storage](#5.5).

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/ai.py](gpt_engineer/core/ai.py)
- [gpt_engineer/core/chat_to_files.py](gpt_engineer/core/chat_to_files.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/core/diff.py](gpt_engineer/core/diff.py)
- [gpt_engineer/core/files_dict.py](gpt_engineer/core/files_dict.py)
- [gpt_engineer/core/token_usage.py](gpt_engineer/core/token_usage.py)
- [gpt_engineer/core/version_manager.py](gpt_engineer/core/version_manager.py)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)
- [tests/core/test_chat_to_files.py](tests/core/test_chat_to_files.py)
- [tox.ini](tox.ini)

</details>



This document explains the foundational concepts and terminology used throughout gpt-engineer. It provides an overview of the core components, data structures, and workflows that compose the system architecture. For implementation details, see [Technical Reference](#5), and for practical usage information, see [User Guide](#3).

## Core Components Overview

gpt-engineer is built around several key components that work together to generate and improve code based on natural language prompts.

```mermaid
flowchart TD
    subgraph "Core System Components"
        Agent["Agent System"]
        AI["AI Interface"]
        Memory["Memory System"]
        Execution["Execution Environment"]
        Files["File Processing"]
        Diff["Diff System"]
    end
    
    User["User"] -->|"provides prompt"| Agent
    Agent -->|"orchestrates"| AI
    Agent -->|"uses"| Memory
    Agent -->|"runs code in"| Execution
    AI -->|"generates"| Files
    AI -->|"produces"| Diff
    Files -->|"stored in"| Memory
    Files -->|"executed in"| Execution
    Diff -->|"modifies"| Files
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:36-232](), [gpt_engineer/core/ai.py:50-438](), [gpt_engineer/core/files_dict.py:19-115]()

### Agent System

The Agent System orchestrates the code generation and improvement process. It manages the interaction between the AI interface, memory system, and execution environment.

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class CliAgent {
        -ai: AI
        -memory: DiskMemory
        -execution_env: DiskExecutionEnv
        -code_gen_fn
        -process_code_fn
        -improve_fn
        -preprompts_holder: PrepromptsHolder
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class SimpleAgent {
        -ai: AI
        -memory: BaseMemory
        -execution_env: BaseExecutionEnv
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    BaseAgent <|-- CliAgent
    BaseAgent <|-- SimpleAgent
```

The `BaseAgent` defines the core interface for all agents, while `CliAgent` is the primary implementation used by the command-line tool. The agent's `init` method generates new code from a prompt, and the `improve` method enhances existing code.

Sources: [gpt_engineer/applications/cli/cli_agent.py:36-232]()

### AI Interface

The AI Interface manages communication with language models, handling prompts, responses, and token usage tracking.

```mermaid
classDiagram
    class AI {
        +model_name: str
        +temperature: float
        +streaming: bool
        +vision: bool
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
        +backoff_inference(messages) Message
    }
    
    class TokenUsageLog {
        +model_name: str
        +update_log(messages, answer, step_name) None
        +log() List[TokenUsage]
        +usage_cost() float
        +total_tokens() int
    }
    
    class ClipboardAI {
        -token_usage_log: TokenUsageLog
        +next(messages, prompt, step_name) List[Message]
        +multiline_input()
    }
    
    AI --> TokenUsageLog: tracks usage
    AI <|-- ClipboardAI: extends
```

The `AI` class supports different language model providers including OpenAI, Azure OpenAI, Anthropic, and open-source models. It includes robust error handling with exponential backoff for rate limits and token usage tracking.

Sources: [gpt_engineer/core/ai.py:50-438](), [gpt_engineer/core/token_usage.py:180-297]()

### Memory System

The Memory System provides persistent storage for code files, logs, and other data generated during the code generation process.

```mermaid
classDiagram
    class BaseMemory {
        <<abstract>>
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
        +archive_logs() None
    }
    
    BaseMemory <|-- DiskMemory
```

The `DiskMemory` implementation stores data on disk, organizing it into directories for code, logs, and archived logs. The `log` method is particularly important for tracking the conversation history and generation process.

Sources: [gpt_engineer/core/default/disk_memory.py](), [gpt_engineer/applications/cli/main.py:456-502]()

### Execution Environment

The Execution Environment provides a controlled environment for running the generated code, capturing output, and handling errors.

```mermaid
classDiagram
    class BaseExecutionEnv {
        <<abstract>>
        +upload(files) BaseExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
        +popen(command) subprocess.Popen
    }
    
    class DiskExecutionEnv {
        +upload(files) DiskExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
        +popen(command) subprocess.Popen
    }
    
    BaseExecutionEnv <|-- DiskExecutionEnv
```

The `DiskExecutionEnv` implementation runs code on the local filesystem with methods to upload files, download results, and execute commands. This environment is used during code generation to test the generated code and during self-healing to diagnose and fix errors.

Sources: [gpt_engineer/core/default/disk_execution_env.py](), [gpt_engineer/core/default/steps.py:205-268]()

### File Processing System

The File Processing System handles the conversion between text generated by the AI and structured file collections, as well as diff-based file modifications.

```mermaid
flowchart TD
    A["AI Generated Text"] -->|"chat_to_files_dict()"| B["FilesDict"]
    C["AI Generated Diffs"] -->|"parse_diffs()"| D["Diff Objects"]
    D -->|"validate_and_correct()"| D
    B -->|"Original Files"| E["apply_diffs()"]
    D -->|"Changes to Apply"| E
    E -->|"Updated Files"| B
```

This system includes functions to parse code blocks from AI output (`chat_to_files_dict`), extract diffs for code modifications (`parse_diffs`), and apply those diffs to existing code files (`apply_diffs`).

Sources: [gpt_engineer/core/chat_to_files.py:38-245](), [gpt_engineer/core/diff.py:44-419]()

## Core Data Structures

### FilesDict

`FilesDict` is a dictionary-like structure that represents the files in a project, with file paths as keys and file contents as values.

```mermaid
classDiagram
    class FilesDict {
        +__setitem__(key, value) None
        +to_chat() str
        +to_log() str
    }
    
    class file_to_lines_dict {
        <<function>>
        +file_to_lines_dict(file_content) dict
    }
    
    FilesDict --> file_to_lines_dict: uses
```

`FilesDict` enforces that keys are strings or Path objects and values are strings. It provides methods to format its contents for chat-based interaction (`to_chat`) and logging (`to_log`).

Sources: [gpt_engineer/core/files_dict.py:19-115]()

### Diff System

The Diff System represents and manages changes to files using a git-like diff format.

```mermaid
classDiagram
    class Diff {
        +filename_pre: str
        +filename_post: str
        +hunks: List[Hunk]
        +is_new_file() bool
        +diff_to_string() str
        +validate_and_correct(lines_dict) List[str]
    }
    
    class Hunk {
        +start_line_pre_edit: int
        +hunk_len_pre_edit: int
        +start_line_post_edit: int
        +hunk_len_post_edit: int
        +lines: List[Tuple]
        +category_counts: Dict
        +is_new_file: bool
        +validate_and_correct(lines_dict, problems) bool
    }
    
    Diff --> Hunk: contains
```

The diff system includes:
- `Diff` class: Represents changes to a single file
- `Hunk` class: Represents a contiguous block of changes
- Helper functions for validating diffs against original files
- Functions to apply diffs to existing files

Sources: [gpt_engineer/core/diff.py:44-419](), [gpt_engineer/core/chat_to_files.py:69-120]()

### Token Usage Tracking

The Token Usage Tracking system monitors and reports the usage of tokens in AI API calls.

```mermaid
classDiagram
    class TokenUsageLog {
        +model_name: str
        +update_log(messages, answer, step_name) None
        +log() List[TokenUsage]
        +format_log() str
        +is_openai_model() bool
        +total_tokens() int
        +usage_cost() float
    }
    
    class TokenUsage {
        +step_name: str
        +in_step_prompt_tokens: int
        +in_step_completion_tokens: int
        +in_step_total_tokens: int
        +total_prompt_tokens: int
        +total_completion_tokens: int
        +total_tokens: int
    }
    
    class Tokenizer {
        +model_name: str
        +num_tokens(txt) int
        +num_tokens_from_messages(messages) int
        +num_tokens_for_base64_image(image_base64, detail) int
    }
    
    TokenUsageLog --> TokenUsage: logs
    TokenUsageLog --> Tokenizer: uses
```

This system tracks token usage across different steps of the process, providing per-step statistics, cumulative token usage, and cost estimation for OpenAI models.

Sources: [gpt_engineer/core/token_usage.py:32-297](), [gpt_engineer/core/ai.py:192-247]()

## Core Workflows

### Code Generation Workflow

The Code Generation workflow transforms a natural language prompt into executable code.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Tool"
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant LLM as "Language Model"
    participant Files as "FilesDict"
    participant Memory as "DiskMemory"
    participant Exec as "DiskExecutionEnv"
    
    User->>CLI: gpte <project_dir>
    CLI->>Agent: init(prompt)
    Agent->>AI: code_gen_fn(prompt)
    Note over AI,LLM: gen_code() function
    AI->>LLM: Send prompt
    LLM-->>AI: Generate code
    AI-->>Agent: Return FilesDict
    
    Agent->>AI: gen_entrypoint()
    AI->>LLM: Send entrypoint prompt
    LLM-->>AI: Generate entrypoint script
    AI-->>Agent: Return entrypoint FilesDict
    
    Agent->>Files: Combine code and entrypoint
    Agent->>Memory: Store files
    Agent->>Exec: process_code_fn()
    Note over Agent,Exec: execute_entrypoint() function
    Exec-->>Agent: Execution results
    Agent-->>CLI: Return files
    CLI-->>User: Display results
```

The workflow proceeds through these key steps:
1. **Code Generation**: Using `gen_code` or an alternative function to generate code from the prompt
2. **Entrypoint Generation**: Creating a script to run the generated code using `gen_entrypoint`
3. **Code Execution**: Running the code with `execute_entrypoint` to test and demonstrate its functionality

Sources: [gpt_engineer/core/default/steps.py:121-268](), [gpt_engineer/applications/cli/cli_agent.py:152-183](), [gpt_engineer/applications/cli/main.py:543-546]()

### Code Improvement Workflow

The Code Improvement workflow modifies existing code based on a natural language prompt, using a diff-based approach.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Tool"
    participant FileSelector
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant LLM as "Language Model"
    participant Parse as "parse_diffs()"
    participant Apply as "apply_diffs()"
    
    User->>CLI: gpte <project_dir> -i
    CLI->>FileSelector: ask_for_files()
    FileSelector-->>CLI: files_dict_before
    CLI->>Agent: improve(files_dict, prompt)
    Agent->>AI: improve_fn()
    AI->>LLM: Send improvement prompt with code
    LLM-->>AI: Generate code improvements as diffs
    AI->>Parse: Parse diff format
    Parse-->>AI: Diff objects
    AI->>Apply: Apply diffs to files
    Apply-->>AI: Updated FilesDict
    AI-->>Agent: Return updated files
    
    Agent-->>CLI: Return files
    CLI->>User: Display changes
    User->>CLI: Confirm changes
    CLI->>User: Apply confirmed changes
```

The workflow includes these key steps:
1. **File Selection**: Choosing which files to improve using the `FileSelector`
2. **Diff Generation**: Creating diffs that describe the changes to make to the code
3. **Diff Validation**: Validating and correcting the diffs to ensure they apply cleanly
4. **Diff Application**: Applying the validated diffs to the original code
5. **User Confirmation**: Displaying the changes to the user and getting confirmation before applying

Sources: [gpt_engineer/core/default/steps.py:271-397](), [gpt_engineer/applications/cli/cli_agent.py:185-232](), [gpt_engineer/applications/cli/main.py:517-541]()

### Generation Modes

gpt-engineer supports different generation modes to accommodate various use cases:

```mermaid
flowchart TD
    A["User Prompt"] --> B{"Generation Mode"}
    B -->|"Standard"| C["gen_code()"]
    B -->|"Lite"| D["lite_gen()"]
    B -->|"Clarified"| E["clarified_gen()"]
    B -->|"Self-Healing"| F["self_heal()"]
    
    C --> G["Full code generation with\nsystem prompts"]
    D --> H["Simple code generation with\nminimal prompting"]
    E --> I["Interactive clarification\nquestions"]
    I --> J["User answers"]
    J --> G
    F --> K["Execute and\nfix errors"]
    K --> L["Automated improvement\nbased on errors"]
    L --> K
```

1. **Standard Mode**: Full code generation with system prompts using `gen_code`
2. **Lite Mode**: Simplified code generation with minimal prompting using `lite_gen`
3. **Clarified Mode**: Interactive mode with clarifying questions before generation using `clarified_gen`
4. **Self-Healing Mode**: Automated error detection and correction using `self_heal`

Sources: [gpt_engineer/tools/custom_steps.py:40-233](), [gpt_engineer/applications/cli/main.py:483-494]()

## Preprompts System

gpt-engineer uses a system of preprompts to guide the AI in generating code. These preprompts define the structure and philosophy of the code generation process.

```mermaid
flowchart TD
    A["PrepromptsHolder"] -->|"loads"| B["Preprompt Templates"]
    B -->|"roadmap"| C["AI Planning Process"]
    B -->|"generate"| D["Code Generation Guidelines"]
    B -->|"improve"| E["Code Improvement Guidelines"]
    B -->|"file_format"| F["Output File Format"]
    B -->|"philosophy"| G["Design Philosophy"]
    
    C --> H["setup_sys_prompt()"]
    D --> H
    G --> H
    F --> H
    
    E --> I["setup_sys_prompt_existing_code()"]
    G --> I
    F --> I
    
    H -->|"system message for\nnew code"| J["AI Generation"]
    I -->|"system message for\ncode improvement"| K["AI Improvement"]
```

The preprompts system consists of:
- `PrepromptsHolder`: A class that loads and manages template files
- `setup_sys_prompt`: Function that composes the system prompt for code generation
- `setup_sys_prompt_existing_code`: Function that composes the system prompt for code improvement

Preprompts can be customized by users via the `--use-custom-preprompts` flag, allowing for tailoring of the AI's behavior to specific project needs.

Sources: [gpt_engineer/core/default/steps.py:75-118](), [gpt_engineer/core/preprompts_holder.py](), [gpt_engineer/applications/cli/main.py:173-201]()

## Integration Points

### Command Line Interface

The CLI is the primary user interface for gpt-engineer, providing commands for code generation and improvement.

| Command | Description | Key Options |
|---------|-------------|-------------|
| `gpte <project_dir>` | Generate new code in the specified directory | `-m/--model`, `-t/--temperature` |
| `gpte <project_dir> -i` | Improve existing code in the specified directory | `--skip-file-selection` |
| `gpte <project_dir> -l` | Generate code in lite mode | N/A |
| `gpte <project_dir> -c` | Generate code with clarifying questions | N/A |
| `gpte <project_dir> -sh` | Generate code with self-healing | N/A |

The CLI handles loading environment variables, parsing user options, configuring the AI, and managing the execution of the selected workflow.

Sources: [gpt_engineer/applications/cli/main.py:281-561]()

### LLM Provider Support

gpt-engineer supports multiple LLM providers:

```mermaid
flowchart TD
    A["AI._create_chat_model()"] --> B{"Provider?"}
    B -->|"azure_endpoint set"| C["AzureChatOpenAI"]
    B -->|"'claude' in model_name"| D["ChatAnthropic"]
    B -->|"vision enabled"| E["ChatOpenAI with\nvision settings"]
    B -->|"default"| F["ChatOpenAI with\nstandard settings"]
```

Support includes:
- **OpenAI models** via direct API
- **Azure OpenAI** via the Azure endpoint
- **Anthropic models** (Claude)
- **Open-source models** via custom integrations

Each provider is configured with appropriate settings for temperature, streaming, and token limits.

Sources: [gpt_engineer/core/ai.py:330-379]()

### File System Integration

gpt-engineer interacts with the file system through the memory and execution environment components:

```mermaid
flowchart TD
    A["User Project Directory"] -->|"input"| B["DiskMemory"]
    A -->|"working directory"| C["DiskExecutionEnv"]
    
    B -->|"stores"| D["Generated Code"]
    B -->|"logs"| E["Logs Directory"]
    
    C -->|"executes"| F["run.sh"]
    C -->|"captures"| G["Execution Output"]
    
    D -->|"written to"| A
    E -->|"written to"| A
```

Key file system locations include:
- Project directory: Contains the prompt file and generated code
- Logs directory: Stores conversation logs, debug information, and archives
- Memory path: Used by `DiskMemory` for persistent storage

Sources: [gpt_engineer/core/default/disk_memory.py](), [gpt_engineer/core/default/disk_execution_env.py](), [gpt_engineer/core/default/paths.py]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/PULL_REQUEST_TEMPLATE/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/installation.rst](docs/installation.rst)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/applications/cli/test_learning.py](tests/applications/cli/test_learning.py)
- [tests/core/default/test_simple_agent.py](tests/core/default/test_simple_agent.py)
- [tests/mock_ai.py](tests/mock_ai.py)
- [tests/test_install.py](tests/test_install.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This guide provides detailed instructions for installing and configuring gpt-engineer across different environments. It covers installation methods, post-installation setup, and troubleshooting steps. For information about using gpt-engineer after installation, see the [User Guide](#3).

Sources: [README.md:22-65](), [docs/installation.rst:1-21]()

## System Requirements

### Python Version Compatibility

gpt-engineer actively supports Python versions 3.10 through 3.12. If you need compatibility with Python 3.8 or 3.9, you should use version 0.2.6 or earlier.

```mermaid
graph LR
    Python["Python Version"] --> A["3.8-3.9"]
    Python --> B["3.10-3.12"]
    A --> C["Use gpt-engineer ≤ 0.2.6"]
    B --> D["Use latest gpt-engineer"]
```

Sources: [README.md:36](), [pyproject.toml:21](), [.github/workflows/ci.yaml:21-22]()

### Operating System Compatibility

gpt-engineer is compatible with most operating systems:
- Linux
- macOS
- Windows (see special notes for Windows usage)

Sources: [README.md:49]()

## Installation Methods

This section details all available methods for installing gpt-engineer, with a diagram showing the complete installation process workflow.

```mermaid
flowchart TD
    Start["Start Installation"] --> Method["Choose Installation Method"]
    
    Method --> Pip["pip install (Stable)"]
    Method --> Source["Source Install (Dev)"]
    Method --> Docker["Docker Container"]
    Method --> Codespaces["GitHub Codespaces"]
    
    Pip --> |"python -m pip install gpt-engineer"| PipComplete["Installation Complete"]
    
    Source --> |"git clone"| Clone["Clone Repository"]
    Clone --> |"cd gpt-engineer"| CD["Change Directory"]
    CD --> |"poetry install"| Poetry["Install with Poetry"]
    Poetry --> |"poetry shell"| Shell["Activate Shell"]
    Shell --> SourceComplete["Installation Complete"]
    
    Docker --> DockerReadme["Follow Docker README"]
    DockerReadme --> DockerComplete["Installation Complete"]
    
    Codespaces --> |"Click Button in Repository"| CodespacesComplete["Installation Complete"]
    
    PipComplete --> Setup["API Key Setup"]
    SourceComplete --> Setup
    DockerComplete --> Setup
    CodespacesComplete --> Setup
    
    Setup --> Verify["Verify with gpte --help"]
```

Sources: [README.md:22-65](), [pyproject.toml:66-70]()

### Method 1: Installing via pip (Stable Release)

The simplest way to install the stable release is using pip:

```bash
python -m pip install gpt-engineer
```

This method installs the latest stable version from PyPI, making the `gpte`, `ge`, and `gpt-engineer` commands available in your environment.

Sources: [README.md:26-28](), [pyproject.toml:66-70]()

### Method 2: Installing from Source (Development Version)

To install the development version with the latest features:

1. Clone the repository:
```bash
git clone https://github.com/gpt-engineer-org/gpt-engineer.git
```

2. Change to the repository directory:
```bash
cd gpt-engineer
```

3. Install using Poetry:
```bash
poetry install
```

4. Activate the virtual environment:
```bash
poetry shell
```

You can also use the provided Makefile to simplify installation:

```bash
make install
```

Sources: [README.md:30-34](), [Makefile:29-34]()

### Method 3: Using Docker

For Docker-based installation:

1. Refer to Docker installation instructions in the docker/README.md file.

Sources: [README.md:52]()

### Method 4: Using GitHub Codespaces

You can also use GitHub Codespaces to run gpt-engineer directly in your browser:

1. Click on the "Open in GitHub Codespaces" button in the repository.

Sources: [README.md:53-54]()

## Post-Installation Setup

### API Key Configuration

After installing gpt-engineer, you need to set up your API key for accessing the language model services.

```mermaid
flowchart TD
    Start["API Key Setup"] --> Method["Choose Configuration Method"]
    
    Method --> EnvVar["Environment Variable"]
    Method --> EnvFile[".env File"]
    Method --> Custom["Custom Model Configuration"]
    
    EnvVar --> |"export OPENAI_API_KEY=..."| EnvVarComplete["Env Variable Set"]
    
    EnvFile --> |"Copy .env.template to .env"| CopyEnv["Create .env File"]
    CopyEnv --> |"Edit .env file"| EditEnv["Add API Keys"]
    EditEnv --> EnvFileComplete[".env File Created"]
    
    Custom --> |"Follow documentation"| CustomComplete["Custom Model Config Set"]
    
    EnvVarComplete --> Verify["Configuration Complete"]
    EnvFileComplete --> Verify
    CustomComplete --> Verify
```

Choose one of the following methods to configure your API key:

#### Option 1: Using Environment Variables

Export the API key as an environment variable:

```bash
# For OpenAI
export OPENAI_API_KEY=your_api_key_here

# For Anthropic (if using Anthropic models)
export ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

On Windows, use:

```cmd
set OPENAI_API_KEY=your_api_key_here
```

You can add this to your .bashrc, .zshrc, or equivalent shell configuration file to make it persistent.

Sources: [README.md:41-42](), [.env.template:1-6]()

#### Option 2: Creating a .env File

1. Create a copy of the `.env.template` file named `.env` in the root directory
2. Edit the `.env` file and add your API key:

```
OPENAI_API_KEY=your_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

Sources: [README.md:43-45](), [.env.template:1-6]()

#### Option 3: Using Custom Models

For local models, Azure OpenAI, or other providers, refer to the documentation.

Sources: [README.md:46-47]()

## Code Architecture and Integration

The following diagram illustrates how the installation components integrate with the gpt-engineer code architecture:

```mermaid
classDiagram
    class CLI {
        gpt-engineer
        gpte
        ge
        bench
    }
    
    class AIInterface {
        model_name: str
        temperature: float
        token_usage_log
        start()
        next()
    }
    
    class DiskMemory {
        path: Path
        __getitem__()
        __setitem__()
        log()
    }
    
    class DiskExecutionEnv {
        upload()
        download()
        run()
    }
    
    class CliAgent {
        ai: AI
        memory: DiskMemory
        execution_env: DiskExecutionEnv
        code_gen_fn
        process_code_fn
        improve_fn
        init()
        improve()
    }
    
    class LLMProviders {
        OpenAI
        Azure
        Anthropic
        Open Models
    }
    
    User --> CLI: invokes
    CLI --> CliAgent: uses
    CliAgent --> AIInterface: communicates via
    CliAgent --> DiskMemory: stores with
    CliAgent --> DiskExecutionEnv: executes in
    AIInterface --> LLMProviders: connects to
```

Sources: [pyproject.toml:21-40](), [pyproject.toml:66-70]()

## Verification of Installation

After installing and configuring gpt-engineer, you should verify that it works correctly.

### Testing Basic Functionality

Run the following command to check if gpt-engineer was installed correctly:

```bash
gpte --help
```

This should display the help information and available commands.

Sources: [tests/test_install.py:52-69](), [tests/test_install.py:72-85]()

### Creating a Simple Project

To test the full functionality:

1. Create a new directory for your test project:
```bash
mkdir -p projects/test-project
```

2. Create a prompt file:
```bash
echo "Create a simple hello world program" > projects/test-project/prompt
```

3. Run gpt-engineer:
```bash
gpte projects/test-project
```

If everything is set up correctly, gpt-engineer should generate a simple hello world program in the test-project directory.

Sources: [README.md:57-61](), [tests/test_install.py:88-107]()

## Installation Workflow and Dependencies

The following diagram shows the detailed installation workflow including dependencies and component relationships:

```mermaid
flowchart TD
    User[("User")] --> Install["Install gpt-engineer"]
    Install --> |"pip install"| Pip["pip install\ngpt-engineer"]
    Install --> |"git clone + poetry"| Dev["Development\nInstallation"]
    
    subgraph "Dependencies"
        OpenAI["openai >= 1.0"]
        Termcolor["termcolor 2.3.0"]
        Typer["typer >= 0.3.2"]
        Tiktoken["tiktoken >= 0.0.4"]
        Python["python >= 3.10, < 3.13"]
        Langchain["langchain >= 0.1.2"]
        Anthropic["langchain-anthropic >= 0.1.1"]
    end
    
    Pip --> Python
    Dev --> Python
    
    Python --> OpenAI
    Python --> Termcolor
    Python --> Typer
    Python --> Tiktoken
    Python --> Langchain
    Python --> Anthropic
    
    Pip --> Commands["CLI Commands Available:\ngpte, ge, gpt-engineer, bench"]
    Dev --> Commands
    
    Commands --> SetupAPI["Setup API Key"]
    SetupAPI --> |"Environment Variable"| EnvVar["export OPENAI_API_KEY=..."]
    SetupAPI --> |".env file"| DotEnv["Create .env file"]
    SetupAPI --> |"Custom model"| Custom["Configure custom\nLLM provider"]
    
    EnvVar --> TestRun["Test Installation:\ngpte --help"]
    DotEnv --> TestRun
    Custom --> TestRun
    
    TestRun --> FirstProject["Create First Project:\ngpte projects/example"]
    FirstProject --> |"Confirm success"| Success["Installation Complete"]
```

Sources: [pyproject.toml:21-40](), [README.md:22-65]()

## Troubleshooting

### Common Installation Issues

#### Issue: Python Version Incompatibility

Error: `gpt-engineer requires Python >=3.10,<3.13`

Solution: Install a compatible Python version (3.10, 3.11, or 3.12).

Sources: [pyproject.toml:21](), [.github/workflows/ci.yaml:21]()

#### Issue: Missing tkinter

On some Linux and macOS systems, tkinter (which is a standard library dependency) may not be included in slim Python installations.

For macOS, install tkinter using brew:
```bash
brew install python-tk
```

For Debian-based Linux systems:
```bash
sudo apt-get install python3-tk
```

Sources: [docs/installation.rst:52-67]()

#### Issue: Poetry Installation Problems

If you encounter issues with Poetry:

1. Make sure you have Poetry installed correctly:
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

2. Ensure Poetry is in your PATH.

3. Try updating Poetry:
```bash
poetry self update
```

Sources: [Makefile:29-34](), [tests/test_install.py:19-49]()

#### Issue: API Key Configuration

If gpt-engineer can't find your API key:

1. Verify that the API key is set correctly:
```bash
echo $OPENAI_API_KEY  # On Unix-like systems
echo %OPENAI_API_KEY%  # On Windows
```

2. Check that the .env file is in the correct location and formatted properly.

3. Restart your terminal or command prompt after setting environment variables.

Sources: [README.md:38-47](), [.env.template:1-6](), [tests/applications/cli/test_learning.py:41-53]()

## CI/CD Integration

The project uses GitHub Actions for continuous integration, which tests the installation on multiple Python versions:

```mermaid
flowchart TD
    PR["Pull Request/Push to main"] --> CI["GitHub Actions CI"]
    CI --> Test["Run Tests on Multiple Python Versions"]
    Test --> |"Python 3.10"| Test310["Test on Python 3.10"]
    Test --> |"Python 3.11"| Test311["Test on Python 3.11"]
    Test --> |"Python 3.12"| Test312["Test on Python 3.12"]
    
    Test310 --> |"Install dependencies"| Deps310["pip install tox poetry"]
    Test311 --> |"Install dependencies"| Deps311["pip install tox poetry"]
    Test312 --> |"Install dependencies"| Deps312["pip install tox poetry"]
    
    Deps310 --> |"Run tox"| Tox310["tox -e py310"]
    Deps311 --> |"Run tox"| Tox311["tox -e py311"]
    Deps312 --> |"Run tox"| Tox312["tox -e py312"]
    
    Tox310 --> |"Run pytest"| Results310["Test Results"]
    Tox311 --> |"Run pytest"| Results311["Test Results"]
    Tox312 --> |"Run pytest"| Results312["Test Results"]
```

Sources: [.github/workflows/ci.yaml:1-50](), [tox.ini:1-14]()

This installation guide has provided you with all the information needed to install and configure gpt-engineer for your environment. If you encounter any issues not covered here, please refer to the official documentation or file an issue on the GitHub repository.

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/collect.py](gpt_engineer/applications/cli/collect.py)
- [gpt_engineer/applications/cli/file_selector.py](gpt_engineer/applications/cli/file_selector.py)
- [gpt_engineer/applications/cli/learning.py](gpt_engineer/applications/cli/learning.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/core/git.py](gpt_engineer/core/git.py)
- [gpt_engineer/core/linting.py](gpt_engineer/core/linting.py)
- [gpt_engineer/core/prompt.py](gpt_engineer/core/prompt.py)
- [gpt_engineer/preprompts/entrypoint](gpt_engineer/preprompts/entrypoint)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [projects/example/prompt](projects/example/prompt)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)
- [tests/core/test_git.py](tests/core/test_git.py)
- [tox.ini](tox.ini)

</details>



This guide explains how to use gpt-engineer to generate and improve code through natural language prompts. It covers the basic workflow, command-line options, and advanced features. For information about installation, see [Installation Guide](#2). For technical details about the system architecture, see [System Architecture](#1.1).

## Overview

GPT Engineer is a tool that allows you to:
- Specify software requirements in natural language
- Generate complete, working code projects based on your specifications
- Improve existing codebases with AI assistance
- Work with different language models and configurations

```mermaid
flowchart LR
    subgraph User["User Workflow"]
        A["Write Prompt"] --> B["Run GPT Engineer"]
        B --> C["Review Generated Code"]
        C --> D["Execute Code"]
        D --> E["Improve Code"]
        E --> B
    end
    
    subgraph System["System Processing"]
        B1["CLI Tool"] --> B2["AI Processing"]
        B2 --> B3["Code Generation"]
        B3 --> B4["File Creation"]
        B4 --> B5["Execution Environment"]
    end
    
    B --- B1
    C --- B4
    D --- B5
    E --- B1
```

Sources: [README.md:17-21](README.md:17-21)(), [gpt_engineer/applications/cli/main.py:280-381](gpt_engineer/applications/cli/main.py:280-381)()

## Basic Usage

### Creating a New Project

To generate a new code project:

1. Create an empty folder for your project
2. Create a file called `prompt` (no extension) in this folder
3. Fill the prompt file with your requirements
4. Run the `gpte` command with your project directory:

```bash
gpte projects/my-new-project
```

The system will:
1. Process your prompt
2. Generate code files
3. Create an entrypoint script (`run.sh`)
4. Ask if you want to execute the code

```mermaid
sequenceDiagram
    participant User
    participant CLI as "gpte Command"
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant Memory as "DiskMemory"
    participant Files as "Project Files"
    
    User->>CLI: gpte projects/my-project
    CLI->>Memory: Load prompt
    CLI->>Agent: init(prompt)
    Agent->>AI: code_gen_fn(prompt)
    AI->>Agent: Return generated code
    Agent->>AI: gen_entrypoint()
    AI->>Agent: Return entrypoint script
    Agent->>Files: Write files
    Agent->>User: Ask to execute code
    User->>Agent: Confirm execution
    Agent->>Files: Execute entrypoint
    CLI->>User: Display results
```

Sources: [README.md:56-61](README.md:56-61)(), [gpt_engineer/applications/cli/main.py:445-485](gpt_engineer/applications/cli/main.py:445-485)(), [gpt_engineer/applications/cli/cli_agent.py:152-183](gpt_engineer/applications/cli/cli_agent.py:152-183)(), [gpt_engineer/core/default/steps.py:121-150](gpt_engineer/core/default/steps.py:121-150)()

### Writing Effective Prompts

Your prompt is the blueprint for code generation. Effective prompts are:
- Clear and specific about requirements
- Focused on what, not how (unless you have specific implementation preferences)
- Self-contained (include all necessary information)

Example prompt:
```
We are writing snake in python. MVC components split in separate files. Keyboard control.
```

Sources: [projects/example/prompt](projects/example/prompt)(), [README.md:57-59](README.md:57-59)()

### Executing Generated Code

After code generation, GPT Engineer will:
1. Present the generated code
2. Ask if you want to execute it
3. Run the entrypoint script if you confirm

The execution request looks like this:
```
Do you want to execute this code? (Y/n)

<entrypoint script contents>
```

You can press `Y` or Enter to execute, or `n` to skip execution.

Sources: [gpt_engineer/core/default/steps.py:205-267](gpt_engineer/core/default/steps.py:205-267)()

## Improving Existing Code

### Setting Up Improvement Mode

To improve an existing codebase:

1. Navigate to your existing project directory
2. Create a `prompt` file with instructions for improvements
3. Run GPT Engineer with the `-i` flag:

```bash
gpte projects/my-existing-project -i
```

Sources: [README.md:62-66](README.md:62-66)(), [gpt_engineer/applications/cli/main.py:292-297](gpt_engineer/applications/cli/main.py:292-297)()

### File Selection Process

When running in improvement mode, GPT Engineer will:

1. Present a file selection interface via a TOML file
2. Open this file in your default text editor
3. Allow you to select which files to include by uncommenting them
4. Use only the selected files for context

The file selection interface looks like this:

```toml
# Remove '#' to select a file or turn off linting.

# Linting with BLACK (Python) enhances code suggestions from LLMs. To disable linting, uncomment the relevant option in the linting settings.

# gpt-engineer can only read selected files. Including irrelevant files will degrade performance, cost additional tokens and potentially overflow token limit.

[linting]
# "linting" = "off"

[files]
# "main.py" = "selected"
# "utils.py" = "selected"
# "models/user.py" = "selected"
```

Uncomment the files you want to include by removing the `#` at the beginning of the line.

Sources: [gpt_engineer/applications/cli/file_selector.py:35-62](gpt_engineer/applications/cli/file_selector.py:35-62)(), [gpt_engineer/applications/cli/file_selector.py:79-121](gpt_engineer/applications/cli/file_selector.py:79-121)()

### Reviewing and Applying Changes

After analyzing your code and prompt, GPT Engineer will:

1. Generate proposed changes as diffs
2. Display these changes for your review
3. Ask for confirmation before applying them
4. Apply the changes to your codebase if confirmed

```mermaid
flowchart TD
    A["Run GPT Engineer in Improve Mode"] --> B["Select Files via TOML"]
    B --> C["AI Analyzes Code"]
    C --> D["AI Proposes Changes as Diffs"]
    D --> E["Review Diff"]
    E --> F{"Apply Changes?"}
    F -->|"Yes"| G["Changes Applied"]
    F -->|"No"| H["Keep Original Files"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

Sources: [gpt_engineer/applications/cli/main.py:514-541](gpt_engineer/applications/cli/main.py:514-541)(), [gpt_engineer/core/default/steps.py:271-312](gpt_engineer/core/default/steps.py:271-312)(), [gpt_engineer/applications/cli/cli_agent.py:185-232](gpt_engineer/applications/cli/cli_agent.py:185-232)()

## Working with Different LLM Models

### Setting Up API Keys

Before using GPT Engineer, you need to set up API keys:

1. **Environment Variables** (recommended):
   ```bash
   export OPENAI_API_KEY=your_api_key
   ```

2. **.env File**:
   Create a copy of `.env.template` named `.env` and add your API key:
   ```
   OPENAI_API_KEY=your_api_key
   ```

3. **For Anthropic Models**:
   ```bash
   export ANTHROPIC_API_KEY=your_anthropic_key
   ```

Sources: [README.md:38-47](README.md:38-47)(), [gpt_engineer/applications/cli/main.py:71-91](gpt_engineer/applications/cli/main.py:71-91)()

### Specifying Models

You can specify which model to use with the `--model` flag:

```bash
gpte projects/my-project --model gpt-4o
```

GPT Engineer supports:
- OpenAI models (default: gpt-4o)
- Azure OpenAI models
- Anthropic models (Claude)
- Open source/local models

For Azure OpenAI, use:
```bash
gpte projects/my-project --model deployment-name --azure https://your-endpoint.openai.azure.com
```

Sources: [README.md:104-107](README.md:104-107)(), [gpt_engineer/applications/cli/main.py:283-285](gpt_engineer/applications/cli/main.py:283-285)(), [gpt_engineer/applications/cli/main.py:316-323](gpt_engineer/applications/cli/main.py:316-323)()

### Vision Capabilities

For models with vision capabilities, you can include images:

```bash
gpte projects/example-vision gpt-4-vision-preview --prompt_file prompt/text --image_directory prompt/images
```

This is useful for providing UI mockups, architecture diagrams, or other visual information.

Sources: [README.md:97-101](README.md:97-101)(), [gpt_engineer/applications/cli/main.py:350-354](gpt_engineer/applications/cli/main.py:350-354)(), [gpt_engineer/core/prompt.py:1-45](gpt_engineer/core/prompt.py:1-45)()

## Advanced Features

### Generation Modes

GPT Engineer offers several specialized modes:

1. **Standard Mode**: Full generation with roadmap and planning
   ```bash
   gpte projects/my-project
   ```

2. **Lite Mode**: Simplified generation using only the main prompt
   ```bash
   gpte projects/my-project --lite
   ```

3. **Clarify Mode**: Interactive discussion about requirements before implementation
   ```bash
   gpte projects/my-project --clarify
   ```

4. **Self-Heal Mode**: Automatically fix code that fails to run
   ```bash
   gpte projects/my-project --self-heal
   ```

```mermaid
flowchart TD
    A["User Prompt"] --> B["Mode Selection"]
    
    B --> C["Standard Mode"]
    B --> D["Lite Mode"]
    B --> E["Clarify Mode"]
    B --> F["Self-Heal Mode"]
    
    C --> G["gen_code()"]
    D --> H["lite_gen()"]
    E --> I["clarified_gen()"]
    
    G --> J["gen_entrypoint()"]
    H --> J
    I --> J
    
    J --> K["execute_entrypoint()"]
    J --> L["self_heal()"]
    
    F --> L
    K --> M["Final Code"]
    L --> M
```

Sources: [gpt_engineer/applications/cli/main.py:298-315](gpt_engineer/applications/cli/main.py:298-315)(), [gpt_engineer/tools/custom_steps.py:40-233](gpt_engineer/tools/custom_steps.py:40-233)(), [gpt_engineer/core/default/steps.py:121-150](gpt_engineer/core/default/steps.py:121-150)()

### Custom Pre-prompts

You can customize the system prompts that guide the AI's behavior:

```bash
gpte projects/my-project --use-custom-preprompts
```

This copies the default prompts to a `preprompts` directory in your project, where you can edit them to customize the AI's approach.

Sources: [README.md:92-96](README.md:92-96)(), [gpt_engineer/applications/cli/main.py:323-328](gpt_engineer/applications/cli/main.py:323-328)(), [gpt_engineer/applications/cli/main.py:173-200](gpt_engineer/applications/cli/main.py:173-200)()

### Git Integration

GPT Engineer integrates with Git to:
1. Detect if your project directory is a Git repository
2. Initialize a Git repository if none exists
3. Stage uncommitted changes before applying modifications

This helps preserve your changes and track the evolution of your codebase.

Sources: [gpt_engineer/core/git.py:10-86](gpt_engineer/core/git.py:10-86)(), [gpt_engineer/applications/cli/main.py:548](gpt_engineer/applications/cli/main.py:548)()

### Linting

GPT Engineer can automatically lint Python code using Black:

1. In improvement mode, linting is enabled by default
2. You can disable linting by uncommenting the line in the TOML file:
   ```toml
   [linting]
   "linting" = "off"
   ```

Sources: [gpt_engineer/applications/cli/file_selector.py:63-64](gpt_engineer/applications/cli/file_selector.py:63-64)(), [gpt_engineer/core/linting.py:1-64](gpt_engineer/core/linting.py:1-64)()

## Command Line Reference

### Main Options

| Option | Description | Example |
|--------|-------------|---------|
| `project_path` | Path to project directory | `gpte projects/my-project` |
| `--model`, `-m` | Specify model to use | `gpte projects/my-project -m gpt-4o` |
| `--temperature`, `-t` | Control randomness (0.0-1.0) | `gpte projects/my-project -t 0.2` |
| `--improve`, `-i` | Improve existing code | `gpte projects/my-project -i` |
| `--lite`, `-l` | Use lite mode | `gpte projects/my-project -l` |
| `--clarify`, `-c` | Use clarify mode | `gpte projects/my-project -c` |
| `--self-heal`, `-sh` | Use self-heal mode | `gpte projects/my-project -sh` |
| `--azure`, `-a` | Use Azure OpenAI | `gpte projects/my-project -a https://x.openai.azure.com` |
| `--use-custom-preprompts` | Use custom prompts | `gpte projects/my-project --use-custom-preprompts` |
| `--skip-file-selection`, `-s` | Skip file selection | `gpte projects/my-project -i -s` |
| `--no_execution` | Don't execute code | `gpte projects/my-project --no_execution` |

### File and Input Options

| Option | Description | Example |
|--------|-------------|---------|
| `--prompt_file` | Path to prompt file | `gpte projects/my-project --prompt_file custom_prompt.txt` |
| `--entrypoint_prompt` | Specify entrypoint requirements | `gpte projects/my-project --entrypoint_prompt entrypoint_reqs.txt` |
| `--image_directory` | Directory with images | `gpte projects/my-project --image_directory images/` |
| `--use_cache` | Cache LLM responses | `gpte projects/my-project --use_cache` |

Sources: [gpt_engineer/applications/cli/main.py:271-380](gpt_engineer/applications/cli/main.py:271-380)()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| API Key Error | Missing or incorrect API key | Set `OPENAI_API_KEY` in your environment or .env file |
| Token Limit Exceeded | Too many files or complex prompt | Select fewer files or simplify prompt |
| File Selection Error | No files selected | Ensure at least one file is selected in TOML file |
| Execution Errors | Issues in generated code | Try self-heal mode or manually fix errors |
| Model Not Available | Incorrect model name | Check for typos or use a different model |

### Getting Help

If you encounter issues:
1. Check the debug logs in your project's `.gpteng/logs/` directory
2. Visit the GitHub repository: https://github.com/gpt-engineer-org/gpt-engineer
3. Join the Discord community: https://discord.gg/8tcDQ89Ej2

Sources: [README.md:115-117](README.md:115-117)(), [gpt_engineer/applications/cli/main.py:529-531](gpt_engineer/applications/cli/main.py:529-531)()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/default/disk_execution_env.py](gpt_engineer/core/default/disk_execution_env.py)
- [gpt_engineer/core/default/disk_memory.py](gpt_engineer/core/default/disk_memory.py)
- [gpt_engineer/core/default/file_store.py](gpt_engineer/core/default/file_store.py)
- [gpt_engineer/core/default/simple_agent.py](gpt_engineer/core/default/simple_agent.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)
- [tox.ini](tox.ini)

</details>



This document explains how to use gpt-engineer to create new software projects using natural language prompts. For information about improving existing code, see [Improving Existing Code](#3.2).

## Overview

gpt-engineer's basic workflow allows you to:
1. Specify your software requirements in natural language
2. Let AI write the code for you
3. Execute and test the generated code

The process is designed to be simple while giving you complete control over what gets built.

```mermaid
flowchart LR
    A["Create project directory"] -->|"1."| B["Create 'prompt' file with requirements"]
    B -->|"2."| C["Run 'gpte <project_dir>'"]
    C -->|"3."| D["Review generated code"]
    D -->|"4."| E["Approve execution"]
    E -->|"5."| F["Test the application"]
```

Sources: [README.md:56-66](https://github.com/AntonOsika/gpt-engineer/blob/main/README.md), [gpt_engineer/applications/cli/main.py:269-558]()

## Setup Requirements

Before using gpt-engineer, you need:

1. **An OpenAI API Key**: You can set this up in one of two ways:
   - Set as environment variable: `export OPENAI_API_KEY=[your api key]`
   - Create a `.env` file in your project with `OPENAI_API_KEY=[your api key]`

2. **A Project Directory**: Create an empty folder where your project will be generated

```bash
# Set up API key (choose one method)
export OPENAI_API_KEY=sk-...  # Option 1: Environment variable
# OR
echo "OPENAI_API_KEY=sk-..." > .env  # Option 2: .env file

# Create project directory
mkdir my-new-project
```

Sources: [README.md:38-47](https://github.com/AntonOsika/gpt-engineer/blob/main/README.md)

## Writing the Prompt

The prompt is the key input that determines what gpt-engineer will build. Create a file named `prompt` (without file extension) in your project directory:

```bash
cd my-new-project
echo "Create a simple Python web application that displays a counter and increments it when a button is clicked." > prompt
```

Tips for effective prompts:
- Be specific about the functionality you want
- Mention preferred technologies, frameworks, or patterns
- Include any constraints or requirements
- Specify the desired project structure

Sources: [README.md:58-59](https://github.com/AntonOsika/gpt-engineer/blob/main/README.md), [gpt_engineer/applications/cli/main.py:105-170]()

## Generating Code

To generate code, run the `gpte` command with the path to your project directory:

```bash
gpte my-new-project
```

This triggers the following process:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Tool"
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant LLM as "Language Model"
    participant Files as "Project Files"
    
    User->>CLI: gpte my-new-project
    CLI->>CLI: load_prompt()
    CLI->>Agent: init(prompt)
    Agent->>AI: gen_code(prompt)
    AI->>LLM: Send prompt
    LLM-->>AI: Generate code
    AI-->>Agent: Return code files
    Agent->>Files: Store generated files
    
    Agent->>AI: gen_entrypoint()
    AI->>LLM: Request entrypoint
    LLM-->>AI: Generate run.sh script
    AI-->>Agent: Return entrypoint
    Agent->>Files: Store run.sh
    
    Agent->>User: Ask permission to execute
    User-->>Agent: Approve execution
    Agent->>Files: Execute run.sh
    Files-->>User: Show execution results
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:152-183](), [gpt_engineer/core/default/steps.py:121-268]()

## Code Generation Components

When you run `gpte`, these key components work together:

```mermaid
classDiagram
    class CliAgent {
        "Orchestrates code generation"
        +init(prompt)
        +improve(files_dict, prompt)
    }
    
    class AI {
        "Handles LLM communication"
        +model_name
        +temperature
        +start()
        +next()
    }
    
    class DiskMemory {
        "Stores files and logs"
        +path
        +log()
    }
    
    class DiskExecutionEnv {
        "Executes code"
        +upload(files)
        +run(command)
    }
    
    class FilesDict {
        "Manages code files"
        +to_chat()
    }
    
    CliAgent --> AI: uses
    CliAgent --> DiskMemory: stores to
    CliAgent --> DiskExecutionEnv: executes in
    CliAgent --> FilesDict: processes
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:36-101](), [gpt_engineer/core/default/disk_execution_env.py:36-111](), [gpt_engineer/core/default/disk_memory.py:36-327]()

## Execution Flow

Once code is generated, gpt-engineer:

1. Creates a `run.sh` entrypoint script
2. Asks for your permission to execute it
3. Runs the script if you approve

The `run.sh` script typically:
- Sets up the environment (e.g., creating virtual environments)
- Installs dependencies 
- Runs the application

```bash
# Example generated run.sh
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Sources: [gpt_engineer/core/default/steps.py:205-268]()

## Command-Line Options

The basic `gpte` command supports various options:

| Option | Description |
|--------|-------------|
| `-m`, `--model` | Specify the model (default: gpt-4o) |
| `-t`, `--temperature` | Control randomness (0.1-1.0, default: 0.1) |
| `--lite`, `-l` | Use lite mode (simpler generation) |
| `--clarify`, `-c` | Discuss requirements before coding |
| `--prompt_file` | Specify a different prompt file |
| `--no_execution` | Skip code execution |
| `--verbose`, `-v` | Enable verbose logging |

Example with options:
```bash
gpte my-project -m gpt-4-turbo -t 0.2 --clarify
```

Sources: [gpt_engineer/applications/cli/main.py:271-380]()

## Advanced Generation Modes

gpt-engineer offers specialized generation modes:

### Lite Mode

Generates code with a simplified process:
```bash
gpte my-project --lite
```

This uses the `lite_gen()` function which performs a more streamlined generation with fewer steps.

### Clarify Mode

Allows you to discuss and refine the requirements before code generation:
```bash
gpte my-project --clarify
```

When you use this mode:
1. The AI asks clarifying questions about your requirements
2. You answer these questions to refine the spec
3. The AI generates code based on your clarified requirements

This is useful for complex projects where the initial requirements might be ambiguous.

Sources: [gpt_engineer/tools/custom_steps.py:122-195](), [gpt_engineer/tools/custom_steps.py:198-233]()

## Self-Healing Mode

For experimental automatic bug fixing:
```bash
gpte my-project --self-heal
```

This mode:
1. Generates code
2. Automatically tries to execute it
3. If execution fails, sends error information back to the AI
4. AI attempts to fix the code
5. Repeats until execution succeeds or max attempts reached

Sources: [gpt_engineer/tools/custom_steps.py:40-119]()

## Project Structure After Generation

After running `gpte`, your project directory will contain:

```
my-project/
├── prompt                    # Your original requirements
├── run.sh                    # Entrypoint script
├── [generated source files]  # Your application code
├── .gpte/                    # Internal gpt-engineer data
│   ├── logs/                 # Logs of interactions with AI
│   │   ├── code_gen_log.txt  # Full code generation log
│   │   ├── entrypoint_log.txt # Entrypoint generation log
│   │   └── debug_log.txt     # Debugging information
```

The `.gpte` directory contains detailed logs that can be useful for troubleshooting or understanding how the AI generated your code.

Sources: [gpt_engineer/core/default/disk_memory.py:36-327](), [gpt_engineer/core/default/paths.py]()

## Example Workflow

Here's a complete example of creating a simple web counter application:

1. Create project directory:
   ```bash
   mkdir web-counter
   cd web-counter
   ```

2. Create your prompt file:
   ```bash
   echo "Create a Flask web application with a counter that increases when a button is clicked. Use a simple HTML interface." > prompt
   ```

3. Run gpt-engineer:
   ```bash
   gpte .
   ```

4. Review the generated code and approve execution when prompted
5. Test the application by accessing the URL provided in the terminal

Sources: [README.md:56-66](https://github.com/AntonOsika/gpt-engineer/blob/main/README.md), [gpt_engineer/applications/cli/main.py:269-558]()

## Troubleshooting

If you encounter issues:

1. **API Key Problems**: Ensure your API key is correctly set and has sufficient credits
2. **Generation Failures**: Try adjusting the temperature (higher for more creative solutions)
3. **Execution Errors**: Check the logs in `.gpte/logs/` for error details
4. **Model Selection**: Different models have different capabilities - try using a more capable model with `-m gpt-4-turbo`

Sources: [gpt_engineer/applications/cli/main.py:430-557]()

## Next Steps

After successfully generating your first project, you can:

- Try improving the code with `gpte <project_dir> -i` (see [Improving Existing Code](#3.2))
- Experiment with different models (see [Working with Different LLM Models](#3.3))
- Learn about file selection for larger projects (see [File Selection and Project Structure](#3.4))

---

# Page: Improving Existing Code

# Improving Existing Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Acknowledgements.md](Acknowledgements.md)
- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/chat_to_files.py](gpt_engineer/core/chat_to_files.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/core/diff.py](gpt_engineer/core/diff.py)
- [gpt_engineer/core/files_dict.py](gpt_engineer/core/files_dict.py)
- [gpt_engineer/core/version_manager.py](gpt_engineer/core/version_manager.py)
- [gpt_engineer/preprompts/file_format_diff](gpt_engineer/preprompts/file_format_diff)
- [gpt_engineer/preprompts/improve](gpt_engineer/preprompts/improve)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)
- [tests/core/improve_function_test_cases/create_two_new_files_chat](tests/core/improve_function_test_cases/create_two_new_files_chat)
- [tests/core/improve_function_test_cases/create_two_new_files_code](tests/core/improve_function_test_cases/create_two_new_files_code)
- [tests/core/improve_function_test_cases/theo_case_chat](tests/core/improve_function_test_cases/theo_case_chat)
- [tests/core/improve_function_test_cases/theo_case_code](tests/core/improve_function_test_cases/theo_case_code)
- [tests/core/improve_function_test_cases/zbf_yml_missing_chat](tests/core/improve_function_test_cases/zbf_yml_missing_chat)
- [tests/core/improve_function_test_cases/zbf_yml_missing_code](tests/core/improve_function_test_cases/zbf_yml_missing_code)
- [tests/core/test_chat_to_files.py](tests/core/test_chat_to_files.py)
- [tests/core/test_salvage_correct_hunks.py](tests/core/test_salvage_correct_hunks.py)

</details>



This page explains how to use gpt-engineer to improve existing codebases through targeted changes. Unlike the code generation process covered in [Basic Usage](#3.1), which creates new projects from scratch, the improvement mode applies specific changes to existing files to enhance, debug, or add features to your code.

## Overview of the Improvement Process

The improvement process follows these key steps:

1. File selection: Choose which files from your codebase to improve
2. AI analysis: The LLM analyzes your code based on your improvement prompt
3. Diff generation: The system produces changes in Git diff format
4. Validation and correction: The diffs are validated against your original code
5. Review and application: You review and approve the changes before they're applied

This approach enables precise, incremental improvements to codebases while maintaining the integrity of the existing code structure.

```mermaid
flowchart TD
    subgraph "User Interaction"
        A["User runs gpte -i command"] --> B["File selection"]
        B --> C["Write improvement prompt"]
        H["Review proposed changes"] --> I{"Approve changes?"}
        I -->|Yes| J["Changes applied to files"]
        I -->|No| K["Original files preserved"]
    end
    
    subgraph "AI Processing"
        C --> D["AI analyzes code"]
        D --> E["AI generates diffs"]
    end
    
    subgraph "Diff Processing"
        E --> F["Validate and correct diffs"]
        F --> G["Apply diffs to original files"]
        G --> H
    end
```

Sources: [gpt_engineer/applications/cli/main.py:428-551](), [gpt_engineer/core/default/steps.py:341-360]()

## Using the Improvement Mode

### Command Line Usage

To improve existing code, run gpt-engineer with the `-i` or `--improve` flag:

```bash
gpte /path/to/project -i
```

This activates the improvement mode, which uses a different prompt to the LLM and an enhanced file processing system for handling code changes.

Additional optional flags for improvement mode:

| Flag | Description |
|------|-------------|
| `--skip-file-selection` or `-s` | Skip interactive file selection and use generated TOML file |
| `--diff_timeout N` | Set the diff regexp timeout (default: 3) |

Sources: [gpt_engineer/applications/cli/main.py:282-366]()

### File Selection

When you run the improvement command, gpt-engineer will ask you to select which files should be considered for improvement. You can choose files individually or use pre-defined file groups.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Tool"
    participant Selector as "FileSelector"
    participant Memory as "DiskMemory"
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant Diff as "Diff System"
    
    User->>CLI: gpte /path/to/project -i
    CLI->>Selector: ask_for_files()
    Selector->>User: Display file selection interface
    User->>Selector: Select files to improve
    Selector-->>CLI: Return files_dict_before
    
    CLI->>User: Ask for improvement prompt
    User->>CLI: Provide improvement prompt
    
    CLI->>Agent: improve(files_dict, prompt)
    Agent->>AI: improve_fn(files_dict, prompt)
    AI-->>Agent: Response with diffs
    
    Agent->>Diff: parse_diffs(response)
    Diff->>Diff: validate_and_correct(diffs)
    Diff-->>Agent: Return validated diffs
    Agent->>Diff: apply_diffs(diffs, files_dict)
    Diff-->>Agent: Return modified files_dict
    
    Agent-->>CLI: Return improved files_dict
    CLI->>User: Display proposed changes
    User->>CLI: Approve/reject changes
    CLI->>Memory: Store approved changes
```

Sources: [gpt_engineer/applications/cli/main.py:516-520](), [gpt_engineer/applications/cli/file_selector.py]()

## Technical Components

### The Diff System Architecture

The improvement mode uses a specialized diff system to represent, validate, and apply changes to your code. This system works with the unified Git diff format, which provides a precise way to specify line-level changes.

```mermaid
classDiagram
    class Diff {
        +filename_pre: str
        +filename_post: str
        +hunks: List[Hunk]
        +is_new_file() bool
        +diff_to_string() str
        +validate_and_correct(lines_dict) List[str]
    }
    
    class Hunk {
        +start_line_pre_edit: int
        +hunk_len_pre_edit: int
        +start_line_post_edit: int
        +hunk_len_post_edit: int
        +lines: List[Tuple]
        +category_counts: Dict
        +validate_and_correct(lines_dict, problems) bool
        +find_start_line(lines_dict, problems) bool
        +validate_lines(lines_dict, problems) bool
    }
    
    class FilesDict {
        +__setitem__(key, value)
        +to_chat() str
        +to_log() str
    }
    
    class parse_diffs {
        <<function>>
        +parse_diffs(diff_string, diff_timeout) Dict[str, Diff]
    }
    
    class apply_diffs {
        <<function>>
        +apply_diffs(diffs, files) FilesDict
    }
    
    class parse_diff_block {
        <<function>>
        +parse_diff_block(diff_block) Dict[str, Diff]
    }
    
    class file_to_lines_dict {
        <<function>>
        +file_to_lines_dict(file_content) Dict[int, str]
    }
    
    Diff "1" o-- "*" Hunk: contains
    parse_diffs ..> Diff: creates
    parse_diffs ..> parse_diff_block: uses
    apply_diffs ..> Diff: processes
    apply_diffs ..> FilesDict: modifies
    Diff ..> file_to_lines_dict: uses
    Hunk ..> file_to_lines_dict: uses
```

Sources: [gpt_engineer/core/diff.py:44-420](), [gpt_engineer/core/chat_to_files.py:69-120](), [gpt_engineer/core/files_dict.py:19-89]()

### Core Improvement Functions

The improvement process is driven by several key functions in the `steps.py` file:

1. `improve_fn`: Main function that orchestrates the improvement process
2. `_improve_loop`: Handles the interaction with the AI and refines the diffs if needed
3. `salvage_correct_hunks`: Processes, validates, and applies the diffs
4. `handle_improve_mode`: Top-level function that manages the overall improvement process with error handling

```mermaid
flowchart TD
    A["handle_improve_mode()"] --> B["agent.improve()"]
    B --> C["improve_fn()"]
    C --> D["_improve_loop()"]
    D --> E["ai.next() - Generate diffs"]
    E --> F["salvage_correct_hunks()"]
    F --> G["parse_diffs()"]
    G --> H["For each diff..."]
    H --> I["diff.validate_and_correct()"]
    I --> J["apply_diffs()"]
    
    D -->|If errors| K["Refine diffs"]
    K --> E
    
    subgraph "Diff Validation Process"
        I1["diff.validate_and_correct()"] --> I2["For each hunk..."]
        I2 --> I3["hunk.validate_and_correct()"]
        I3 --> I4["find_start_line()"]
        I3 --> I5["validate_lines()"]
    end
```

Sources: [gpt_engineer/core/default/steps.py:271-397]()

## The Diff Format and Process

### Diff Format

The improvement mode communicates changes using the unified Git diff format. Here's an example of the expected format:

```diff
--- example.txt
+++ example.txt
@@ -12,3 +12,4 @@
     sample text 1
     sample text 2
+    added extra line here
-    original text A
+    updated original text A with changes
```

The format consists of:
- File paths before (`---`) and after (`+++`) changes
- Hunk headers (`@@ -12,3 +12,4 @@`) indicating the starting line and length of the changes
- Context lines (unchanged, starting with space)
- Removed lines (starting with `-`)
- Added lines (starting with `+`)

The system also handles new file creation:

```diff
--- /dev/null
+++ new_file.txt
@@ -0,0 +1,3 @@
+First example line
+
+Last example line
```

Sources: [gpt_engineer/preprompts/file_format_diff:1-42]()

### Validating and Correcting Diffs

A key feature of the improvement system is its ability to validate and correct diffs that may not perfectly match the original code. This process involves:

1. Finding the correct starting point for each hunk
2. Validating that context lines match the original code
3. Correcting line numbers and adjusting hunks as needed
4. Removing invalid hunks that cannot be corrected

This robust validation ensures that changes can be applied even if the LLM's understanding of the code structure is imperfect.

```mermaid
sequenceDiagram
    participant AI
    participant Parser as "parse_diffs()"
    participant Diff as "Diff"
    participant Hunk as "Hunk"
    participant Validator as "validate_and_correct()"
    participant Applier as "apply_diffs()"
    participant Files as "FilesDict"
    
    AI->>Parser: AI response with diffs
    Parser->>Diff: Create Diff objects
    
    loop For each Diff
        Diff->>Validator: validate_and_correct()
        
        loop For each Hunk
            Validator->>Hunk: validate_and_correct()
            Hunk->>Hunk: check_start_line()
            alt Start line not found
                Hunk->>Hunk: find_start_line()
            end
            Hunk->>Hunk: validate_lines()
            
            alt Lines don't match
                Hunk->>Hunk: Add missing lines or remove false lines
            end
        end
        
        Validator->>Diff: Update hunk numbers
    end
    
    Diff->>Applier: Validated diffs
    Applier->>Files: Apply diffs to files
```

Sources: [gpt_engineer/core/diff.py:288-378](), [gpt_engineer/core/chat_to_files.py:123-161]()

## Advanced Usage

### Customizing the Diff Timeout

When parsing complex diffs, the regular expression matching might time out. You can adjust the timeout value using the `--diff_timeout` parameter:

```bash
gpte /path/to/project -i --diff_timeout 5
```

This increases the timeout from the default 3 seconds to 5 seconds, which can help with larger or more complex diffs.

Sources: [gpt_engineer/applications/cli/main.py:376-380](), [gpt_engineer/core/chat_to_files.py:123-161]()

### Linting During Improvement

The improvement process can automatically lint your code before sending it to the LLM. This ensures that the code follows standard formatting conventions, making it easier for the AI to understand and modify.

```python
# lint the code
if is_linting:
    files_dict_before = files.linting(files_dict_before)
```

Linting is controlled during the file selection process and applies language-appropriate formatters to your code.

Sources: [gpt_engineer/applications/cli/main.py:521-523]()

### Refining Diffs

If the AI generates invalid diffs, the system will attempt to refine them by sending detailed error information back to the AI and requesting corrections:

```python
retries = 0
while errors and retries < MAX_EDIT_REFINEMENT_STEPS:
    messages.append(
        HumanMessage(
            content="Some previously produced diffs were not on the requested format, or the code part was not found in the code. Details:\n"
            + "\n".join(errors)
            + "\n Only rewrite the problematic diffs, making sure that the failing ones are now on the correct format and can be found in the code. Make sure to not repeat past mistakes. \n"
        )
    )
    messages = ai.next(messages, step_name=curr_fn())
    files_dict, errors = salvage_correct_hunks(
        messages, files_dict, memory, diff_timeout
    )
    retries += 1
```

This retry mechanism improves the quality of the generated changes and handles edge cases where the initial diffs cannot be applied correctly.

Sources: [gpt_engineer/core/default/steps.py:324-337]()

## Integration with gpt-engineer

The improvement mode is deeply integrated with the rest of the gpt-engineer system:

```mermaid
classDiagram
    class CliAgent {
        -ai: AI
        -memory: DiskMemory
        -execution_env: DiskExecutionEnv
        -improve_fn
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class AI {
        +model_name: str
        +temperature: float
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    class FilesDict {
        +__setitem__(key, value)
        +to_chat() str
        +to_log() str
    }
    
    class improve_fn {
        <<function>>
        +improve_fn(ai, prompt, files_dict, memory, preprompts_holder) FilesDict
    }
    
    class salvage_correct_hunks {
        <<function>>
        +salvage_correct_hunks(messages, files_dict, memory) tuple[FilesDict, List[str]]
    }
    
    class parse_diffs {
        <<function>>
        +parse_diffs(diff_string) Dict[str, Diff]
    }
    
    class apply_diffs {
        <<function>>
        +apply_diffs(diffs, files) FilesDict
    }
    
    class Diff {
        +filename_pre: str
        +filename_post: str
        +hunks: List[Hunk]
        +validate_and_correct(lines_dict) List[str]
    }
    
    CliAgent ..> improve_fn: uses
    improve_fn ..> AI: queries
    improve_fn ..> salvage_correct_hunks: processes results
    salvage_correct_hunks ..> parse_diffs: extracts diffs
    salvage_correct_hunks ..> apply_diffs: applies changes
    parse_diffs ..> Diff: creates
    apply_diffs ..> FilesDict: modifies
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:185-232](), [gpt_engineer/core/default/steps.py:271-312]()

## Best Practices

For the most effective code improvements:

1. **Be specific in your prompt**: Clearly describe what needs to be improved, fixed, or added
2. **Select only relevant files**: Including too many files can confuse the AI and lead to less precise changes
3. **Review changes carefully**: Always review the proposed changes before applying them to ensure they match your intentions
4. **Start with small improvements**: For large codebases, focus on improving one component at a time
5. **Provide context**: Include information about the purpose of the code and what you're trying to achieve with the improvements

The improvement mode is a powerful tool for enhancing existing codebases while maintaining their structure and integrity. By using precise diffs rather than regenerating files from scratch, it enables focused, incremental improvements guided by AI.

---

# Page: Working with Different LLM Models

# Working with Different LLM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/open_models.md](docs/open_models.md)
- [gpt_engineer/core/ai.py](gpt_engineer/core/ai.py)
- [gpt_engineer/core/token_usage.py](gpt_engineer/core/token_usage.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page documents how to configure and use different language models with gpt-engineer. It covers supported model providers including OpenAI, Azure OpenAI, Anthropic, and open source models, along with configuration options and best practices. For information about file selection and project structure, see [File Selection and Project Structure](#3.4).

## Supported LLM Providers

gpt-engineer supports multiple LLM providers through a flexible architecture that abstracts the underlying API interactions.

```mermaid
graph TD
    User(("User")) -->|"Configures"| ModelConfig["Model Configuration"]
    ModelConfig -->|"Environment Variables\nor CLI Parameters"| AI["AI Interface"]
    
    AI -->|"Creates"| ModelSelection["Model Selection"]
    
    ModelSelection -->|"OpenAI Models"| OpenAI["ChatOpenAI"]
    ModelSelection -->|"Azure OpenAI"| Azure["AzureChatOpenAI"]
    ModelSelection -->|"Anthropic"| Claude["ChatAnthropic"]
    ModelSelection -->|"Open Source"| OpenSource["Local LLM\nvia Compatible API"]
    
    AI -->|"Tracks"| TokenUsage["TokenUsageLog"]
    
    OpenAI -->|"API Call"| OpenAIAPI["OpenAI API"]
    Azure -->|"API Call"| AzureAPI["Azure OpenAI API"]
    Claude -->|"API Call"| ClaudeAPI["Anthropic API"]
    OpenSource -->|"API Call"| LocalAPI["OpenAI-compatible\nLocal API"]
```

Sources: [gpt_engineer/core/ai.py:330-379]()

## Model Configuration Options

The following table shows the key model configuration options available in gpt-engineer:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `model_name` | `gpt-4-turbo` | Name of the LLM to use |
| `temperature` | `0.1` | Controls randomness (0-1) |
| `azure_endpoint` | `None` | Azure OpenAI endpoint URL |
| `streaming` | `True` | Enable streaming responses |
| `vision` | Auto-detected | Support for image inputs |

These options can be set via environment variables or CLI parameters when running gpt-engineer.

Sources: [gpt_engineer/core/ai.py:88-116]()

## Model Selection Process

gpt-engineer uses a systematic approach to determine which model implementation to use based on configuration parameters:

```mermaid
flowchart TD
    Start["Model Initialization"] --> CheckAzure{"Azure\nendpoint\nconfigured?"}
    
    CheckAzure -->|"Yes"| CreateAzure["Create AzureChatOpenAI\nwith deployment name"]
    CheckAzure -->|"No"| CheckClaude{"Is Claude\nmodel?"}
    
    CheckClaude -->|"Yes"| CreateClaude["Create ChatAnthropic\nwith max_tokens=4096"]
    CheckClaude -->|"No"| CheckVision{"Is vision\nmodel?"}
    
    CheckVision -->|"Yes"| CreateVision["Create ChatOpenAI\nwith vision settings"]
    CheckVision -->|"No"| CreateStandard["Create standard\nChatOpenAI"]
    
    CreateAzure --> FinalConfig["Configure callbacks\nand streaming"]
    CreateClaude --> FinalConfig
    CreateVision --> FinalConfig
    CreateStandard --> FinalConfig
    
    FinalConfig --> Return["Return configured\nLLM instance"]
```

Sources: [gpt_engineer/core/ai.py:330-379]()

## Using OpenAI Models

By default, gpt-engineer uses OpenAI models, with `gpt-4-turbo` as the default. To use OpenAI models, you need to:

1. Set your OpenAI API key as an environment variable:
   ```
   export OPENAI_API_KEY=your_api_key
   ```

2. Optionally specify a different model:
   ```
   gpte your_project --model gpt-3.5-turbo
   ```

Supported OpenAI models include:
- `gpt-4-turbo` (default)
- `gpt-4-vision-preview` (for vision capabilities)
- `gpt-4`
- `gpt-3.5-turbo`

The model name is passed to the `model_name` parameter in the AI class initialization.

Sources: [gpt_engineer/core/ai.py:88-96](), [gpt_engineer/core/ai.py:374-378]()

## Using Azure OpenAI

To use Azure OpenAI, you need to:

1. Set your Azure OpenAI API key:
   ```
   export OPENAI_API_KEY=your_azure_api_key
   ```

2. Run gpt-engineer with the `--azure` flag followed by your endpoint URL:
   ```
   gpte --azure https://your-resource-name.openai.azure.com your_project your_deployment_name
   ```

Note that with Azure, the `model_name` parameter becomes your deployment name.

Sources: [gpt_engineer/core/ai.py:346-356](), [docs/open_models.md:139-148]()

## Using Anthropic (Claude) Models

gpt-engineer supports Anthropic's Claude models:

1. Install the required dependency:
   ```
   pip install gpt-engineer[anthropic]
   ```
   
   or
   
   ```
   pip install langchain-anthropic
   ```

2. Set your Anthropic API key:
   ```
   export ANTHROPIC_API_KEY=your_anthropic_api_key
   ```

3. Run gpt-engineer with a Claude model:
   ```
   gpte your_project --model claude-3-opus-20240229
   ```

The AI class automatically detects Claude models by checking if the string "claude" appears in the model name.

Sources: [gpt_engineer/core/ai.py:357-364](), [pyproject.toml:35]()

## Using Open Source LLMs

gpt-engineer can work with open source models through an OpenAI-compatible API:

1. Set up an inference server with OpenAI-compatible API (e.g., llama.cpp server):
   ```
   python -m llama_cpp.server --model path_to_model.gguf --n_batch 256 --n_gpu_layers 30
   ```

2. Configure environment variables:
   ```
   export OPENAI_API_BASE="http://localhost:8000/v1"
   export OPENAI_API_KEY="sk-xxx"  # Any value will work
   export MODEL_NAME="YourModelName"
   export LOCAL_MODEL=true
   ```

3. Run gpt-engineer with the lite mode:
   ```
   gpte your_project $MODEL_NAME --lite --temperature 0.1
   ```

Recommended open source models include:
- CodeLlama 70B
- Mixtral 8x7B
- Llama 3 models

For models without direct hardware access, you can use services like Open Router:
```
export OPENAI_API_BASE="https://openrouter.ai/api/v1"
export OPENAI_API_KEY="your-open-router-key"
export MODEL_NAME="meta-llama/llama-3-8b-instruct:extended"
export LOCAL_MODEL=true
```

Sources: [docs/open_models.md:1-139]()

## Vision Model Support

gpt-engineer automatically detects vision-capable models and configures them accordingly. Vision support is automatically enabled for:

- Models with "vision-preview" in the name
- `gpt-4-turbo` models (when "preview" is not in the name)
- Claude models

When using vision models, gpt-engineer includes special token counting logic for images, as image inputs consume significantly more tokens than text.

Sources: [gpt_engineer/core/ai.py:110-114](), [gpt_engineer/core/token_usage.py:96-140]()

## Token Usage Tracking

gpt-engineer includes a sophisticated token usage tracking system that monitors consumption across different model providers:

```mermaid
classDiagram
    class AI {
        +model_name: str
        +temperature: float
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name)
        +next(messages, prompt, step_name)
    }
    
    class TokenUsageLog {
        -_cumulative_prompt_tokens: int
        -_cumulative_completion_tokens: int
        -_cumulative_total_tokens: int
        -_log: List[TokenUsage]
        +model_name: str
        +update_log(messages, answer, step_name)
        +log() List[TokenUsage]
        +format_log() str
        +usage_cost() float
    }
    
    class Tokenizer {
        +model_name: str
        -_tiktoken_tokenizer
        +num_tokens(txt) int
        +num_tokens_for_base64_image(image_base64, detail) int
        +num_tokens_from_messages(messages) int
    }
    
    class TokenUsage {
        +step_name: str
        +in_step_prompt_tokens: int
        +in_step_completion_tokens: int
        +in_step_total_tokens: int
        +total_prompt_tokens: int
        +total_completion_tokens: int
        +total_tokens: int
    }
    
    AI --> TokenUsageLog : uses
    TokenUsageLog --> Tokenizer : uses
    TokenUsageLog --> TokenUsage : creates
```

The token usage system:
- Tracks tokens consumed in each generation step
- Calculates cumulative usage across the entire session
- Estimates costs for OpenAI models
- Provides special handling for vision models (image token calculation)

Token usage logs are stored and can be accessed programmatically or viewed in the console output.

Sources: [gpt_engineer/core/token_usage.py:31-297](), [gpt_engineer/core/ai.py:116]()

## Best Practices for Model Selection

When choosing which model to use with gpt-engineer, consider these factors:

| Model Type | Strengths | Considerations |
|------------|-----------|----------------|
| GPT-4 models | Best code quality, strong reasoning | Higher cost, potentially slower |
| Claude models | Strong reasoning, high context window | Limited presence in code completion benchmarks |
| GPT-3.5 models | Fast, cost-effective | Quality may not be suitable for complex projects |
| Open source models | No cost, privacy control | Requires local compute resources, quality varies |

For most production use cases, GPT-4 models provide the best reliability and quality. For testing or simpler projects, GPT-3.5 or open source models may be sufficient.

Sources: [docs/open_models.md:58-72]()

## Troubleshooting Model Configuration

Common issues when working with different models:

1. **API Key Issues**: Ensure the correct environment variable is set for your chosen provider:
   - OpenAI/Azure: `OPENAI_API_KEY`
   - Anthropic: `ANTHROPIC_API_KEY`

2. **Model Availability**: Not all models are available in all regions or deployments. Check your provider's documentation.

3. **Token Limits**: Different models have different context length limitations. If your project is complex, consider using models with larger context windows.

4. **Local Model Performance**: When using open source models, ensure your hardware meets the model's requirements. Quantized models (e.g., Q6_K) offer a good balance between quality and performance.

Sources: [docs/open_models.md:58-72](), [gpt_engineer/core/ai.py:253-287]()

---

# Page: File Selection and Project Structure

# File Selection and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/applications/cli/collect.py](gpt_engineer/applications/cli/collect.py)
- [gpt_engineer/applications/cli/file_selector.py](gpt_engineer/applications/cli/file_selector.py)
- [gpt_engineer/applications/cli/learning.py](gpt_engineer/applications/cli/learning.py)
- [gpt_engineer/core/default/__init__.py](gpt_engineer/core/default/__init__.py)
- [gpt_engineer/core/default/paths.py](gpt_engineer/core/default/paths.py)
- [gpt_engineer/core/git.py](gpt_engineer/core/git.py)
- [gpt_engineer/core/linting.py](gpt_engineer/core/linting.py)
- [gpt_engineer/core/prompt.py](gpt_engineer/core/prompt.py)
- [gpt_engineer/preprompts/entrypoint](gpt_engineer/preprompts/entrypoint)
- [projects/example/prompt](projects/example/prompt)
- [tests/core/test_git.py](tests/core/test_git.py)

</details>



This document explains how to organize files in a gpt-engineer project and how to use the file selection functionality. File selection is a critical feature that allows users to specify which files should be considered when improving existing codebases. For information about the overall command-line interface, see [CLI and Agent System](#5.1).

## Project Structure Overview

gpt-engineer organizes projects with a specific directory structure that includes both user-created files and metadata stored in hidden directories. Understanding this structure is essential for effective use of the system.

### Diagram: Project Directory Structure

```mermaid
graph TD
    PD["Project Directory"]
    UF["User Files"]
    MD[".gpteng Metadata Directory"]
    MM["memory/ Directory"]
    FS["file_selection.toml"]
    LOG["all_output.txt, debug_log_file.txt, etc."]
    EP["run.sh Entrypoint"]
    
    PD --> UF
    PD --> MD
    MD --> MM
    MD --> FS
    MD --> LOG
    MD --> EP
    
    class PD,UF,MD,MM,FS,LOG,EP default;
```

Sources: [gpt_engineer/core/default/paths.py:43-52](), [gpt_engineer/applications/cli/file_selector.py:54-54]()

The project directory contains:

- **User Files**: Your source code, documentation, and other project files
- **.gpteng**: A metadata directory (hidden) that stores:
  - **memory/**: Runtime information and model interactions
  - **file_selection.toml**: Configuration file for selected files
  - **Log files**: Various logs including generation output, debug information
  - **run.sh**: Generated entrypoint script to run the project

## File Selection System

The file selection system allows users to specify which files should be considered by the AI when improving existing code. This is crucial because:

1. It prevents token limit overflows by excluding irrelevant files
2. It improves AI performance by focusing attention on relevant files
3. It allows for fine-grained control over what parts of a codebase get modified

### Diagram: File Selection Process

```mermaid
sequenceDiagram
    participant User
    participant FileSelector
    participant Editor
    participant TOML as file_selection.toml
    participant TreeView as DisplayablePath
    
    User->>FileSelector: Initiate improve mode with -i flag
    alt First time selection
        FileSelector->>FileSelector: Scan project directory
        FileSelector->>FileSelector: Apply filters (ignore folders, gitignore)
        FileSelector->>TOML: Create with all files commented out
        FileSelector->>Editor: Open TOML in system editor
    else Existing selection file
        FileSelector->>TOML: Read existing file
        FileSelector->>FileSelector: Update with any new files
        FileSelector->>Editor: Open TOML in system editor
    end
    User->>Editor: Un-comment files to select (remove #)
    User->>Editor: Toggle linting options if needed
    User->>Editor: Save and close
    FileSelector->>TOML: Read updated selection
    FileSelector->>TreeView: Generate tree view of selected files
    FileSelector->>User: Display tree of selected files
    FileSelector->>FileSelector: Load content of selected files
    FileSelector-->>User: Return selected files content
```

Sources: [gpt_engineer/applications/cli/file_selector.py:79-121](), [gpt_engineer/applications/cli/file_selector.py:123-211]()

## Using the File Selection Feature

When you run gpt-engineer in improve mode (`gpte <project_dir> -i`), the file selection process activates automatically. Here's how it works:

1. A `file_selection.toml` file is created in the `.gpteng` metadata directory or an existing one is used
2. This file opens in your default text editor
3. Files are initially commented out (prefixed with `#`)
4. You un-comment (remove the `#`) from files you want to include
5. You can also configure linting options in the file
6. After saving and closing, gpt-engineer displays a tree view of selected files
7. Only selected files are loaded into memory and sent to the AI model

The TOML file structure looks like this:

```
# Remove '#' to select a file or turn off linting.

# Linting with BLACK (Python) enhances code suggestions from LLMs. 
# To disable linting, uncomment the relevant option in the linting settings.

# gpt-engineer can only read selected files. 
# Including irrelevant files will degrade performance, 
# cost additional tokens and potentially overflow token limit.

[linting]
# "linting" = "off"

[files]
# "main.py" = "selected"
# "utils.py" = "selected"
# "README.md" = "selected"
```

Sources: [gpt_engineer/applications/cli/file_selector.py:54-64](), [gpt_engineer/applications/cli/file_selector.py:271-307]()

## File Filtering and Project Organization

The `FileSelector` uses several mechanisms to filter files:

### Ignored Folders and Files

By default, the following directories are ignored:
- `site-packages`
- `node_modules`
- `venv`
- `__pycache__`
- Hidden directories (starting with `.`)
- Files named 'prompt'

### Git Integration

If the project is a Git repository, the file selector respects `.gitignore` rules to filter out files that should not be tracked. This is done by:

1. Checking if the directory is a Git repository
2. If so, applying the `.gitignore` rules to filter the files list
3. This ensures that temporary files, build artifacts, and other non-essential files are not included

### Diagram: File Filtering Process

```mermaid
flowchart TD
    A["Project Files"] --> B["Filter: Ignore Hidden Folders"]
    B --> C["Filter: Ignore Special Directories\n(node_modules, __pycache__, etc.)"]
    C --> D{"Is Git Repository?"}
    D -->|Yes| E["Apply .gitignore Rules"]
    D -->|No| F["Skip Git Filtering"]
    E --> G["Final Filtered File List"]
    F --> G
    G --> H["Present to User for Selection"]
    
    class A,B,C,D,E,F,G,H default;
```

Sources: [gpt_engineer/applications/cli/file_selector.py:53-53](), [gpt_engineer/applications/cli/file_selector.py:379-416](), [gpt_engineer/core/git.py:58-68]()

## DisplayablePath and Tree Visualization

After file selection, gpt-engineer displays a tree representation of the selected files using the `DisplayablePath` class. This provides a visual confirmation of which files will be included in the improvement process.

Example output:
```
You have selected the following files:
/path/to/project
├── main.py
├── utils/
│   ├── helpers.py
│   └── config.py
└── README.md
```

The `DisplayablePath` class creates this tree-like structure by:
1. Building a representation of the file system hierarchy
2. Adding appropriate prefixes and indentation to show the structure
3. Generating a visual tree that clearly shows directories and files

Sources: [gpt_engineer/applications/cli/file_selector.py:419-540]()

## System Integration

The file selection system integrates with several other components in gpt-engineer:

### Diagram: File Selection in System Context

```mermaid
graph TD
    User((User)) --> CLI["gpte CLI Tool"]
    CLI --> FSel["FileSelector"]
    CLI --> Agent["CliAgent"]
    
    FSel --> DMem["DiskMemory"]
    FSel --> Git["Git Integration"]
    FSel --> EdInt["System Editor Integration"]
    
    FSel --> TOML["file_selection.toml"]
    FSel --> Files["FilesDict"]
    
    Files --> Agent
    Agent --> AI["AI Model Interface"]
    Agent --> Lint["Linting System"]
    
    subgraph "File Selection Process"
        FSel
        Git
        EdInt
        TOML
        Files
    end
    
    class User,CLI,Agent,AI default;
    class FSel,Git,EdInt,TOML,Files default;
    class DMem,Lint default;
```

Sources: [gpt_engineer/applications/cli/file_selector.py:35-121](), [gpt_engineer/core/git.py:10-85](), [gpt_engineer/core/linting.py:1-64]()

### Integration with Code Linting

The file selection process also allows users to toggle code linting. By default, Python files are linted using the Black formatter to ensure consistent styling, which often helps the AI provide better suggestions. Users can disable linting in the TOML configuration file.

The linting status from the file selection affects how files are processed after AI generation:

1. When linting is enabled (default), Python files are automatically formatted using Black
2. When disabled, the raw output from the AI is used without additional formatting

Sources: [gpt_engineer/core/linting.py:6-64](), [gpt_engineer/applications/cli/file_selector.py:64-64](), [gpt_engineer/applications/cli/file_selector.py:177-180]()

## Best Practices for File Selection

For optimal results when using gpt-engineer to improve existing code:

1. **Be selective**: Include only the files directly relevant to the changes you want to make
2. **Include context**: Make sure to include files that provide context (e.g., interfaces, base classes)
3. **Exclude generated code**: Skip files like build artifacts, compiled outputs, or auto-generated code
4. **Respect token limits**: Be mindful of the total size of selected files to avoid token limit issues
5. **Use Git tracking**: Initialize your project as a Git repository to leverage .gitignore-based filtering
6. **Structure your project**: Organize your code in a logical directory structure to make selection easier

## File Selection in the Improvement Workflow

When using gpt-engineer to improve existing code, the file selection process fits into the larger workflow as follows:

1. User runs `gpte <project_dir> -i` to start improvement mode
2. FileSelector prompts user to select files through the TOML configuration
3. Selected files are loaded into a FilesDict object
4. The AI model receives the selected files as context
5. AI generates improvements to the code (as diffs if appropriate)
6. Output is written back to the selected files
7. Optional linting is applied to format the code

This process ensures that the AI has the precise context needed to make targeted improvements without being overwhelmed by irrelevant code.

Sources: [gpt_engineer/applications/cli/file_selector.py:79-121]()

## Conclusion

The file selection and project structure systems in gpt-engineer provide users with fine-grained control over which files are processed by the AI. By understanding how these systems work, users can effectively organize their projects and select the right files to achieve optimal results when generating or improving code.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [DISCLAIMER.md](DISCLAIMER.md)
- [ROADMAP.md](ROADMAP.md)
- [TERMS_OF_USE.md](TERMS_OF_USE.md)
- [citation.cff](citation.cff)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides essential information for developers who want to contribute to or extend the gpt-engineer platform. It introduces the high-level architecture, development workflow, and codebase organization. For detailed information about specific subsystems, refer to the [Project Structure](#4.1), [Development Environment Setup](#4.2), and [Testing and Benchmarking](#4.3) pages.

## System Architecture Overview

The gpt-engineer platform is designed around a modular architecture that separates concerns between core components while providing a simple interface for users. The diagram below shows the main components and their relationships:

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class CliAgent {
        -ai: AI
        -memory: DiskMemory
        -execution_env: DiskExecutionEnv
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class SimpleAgent {
        -ai: AI
        -memory: BaseMemory
        -execution_env: BaseExecutionEnv
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class AI {
        +model_name: str
        +temperature: float
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
    }
    
    class DiskExecutionEnv {
        +upload(files) DiskExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
    }
    
    class FilesDict {
        +__setitem__(key, value) None
        +to_chat() str
        +to_log() str
    }
    
    BaseAgent <|-- CliAgent
    BaseAgent <|-- SimpleAgent
    CliAgent --> AI
    CliAgent --> DiskMemory
    CliAgent --> DiskExecutionEnv
    SimpleAgent --> AI
    SimpleAgent --> DiskMemory
    SimpleAgent --> DiskExecutionEnv
    AI --> TokenUsageLog
    DiskExecutionEnv --> FilesDict
```

Sources: [`pyproject.toml:16-72`]()

## Core Components

### Agents

Agents are the central orchestrators of the code generation and improvement process. The system uses an abstract `BaseAgent` class with two primary implementations:

1. `CliAgent`: The main agent used by the CLI tool. It manages the interaction between the AI, memory, and execution environment.
2. `SimpleAgent`: A simplified agent implementation for specialized use cases.

Both agent types implement two key methods:
- `init(prompt)`: Generates new code from a user prompt
- `improve(files_dict, prompt)`: Improves existing code based on feedback

### AI Interface

The `AI` class provides a unified interface to different language model providers. It handles:
- Communication with the LLM API
- Message formatting
- Token usage tracking
- Temperature settings

The system supports multiple LLM providers including OpenAI, Azure OpenAI, Anthropic, and open-source models.

### Memory and File Handling

The memory subsystem provides persistence for generated code and interaction history:

```mermaid
flowchart TD
    A["User Prompt"] -->|"Processed by"| B["Agent"]
    B -->|"Communicates with"| C["AI Interface"]
    C -->|"Generates"| D["FilesDict"]
    D -->|"Stored in"| E["DiskMemory"]
    D -->|"Executed in"| F["DiskExecutionEnv"] 
    F -->|"Execution Results"| B
    
    subgraph "File Formats"
        D --- G["Code Files"]
        D --- H["Config Files"]
        D --- I["Documentation"]
    end
    
    subgraph "Persistence Layer"
        E --- J["Project Directory"]
        E --- K["Memory Files"]
    end
```

Sources: [`pyproject.toml:20-41`]()

### Code Generation and Improvement Flow

The following diagram illustrates the workflow for generating and improving code:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Tool"
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant LLM as "Language Model"
    participant Disk as "DiskMemory"
    
    User->>CLI: gpte <project_dir>
    CLI->>Agent: init(prompt)
    Agent->>AI: gen_code(prompt)
    AI->>LLM: Send prompt
    LLM-->>AI: Generate code
    AI-->>Agent: Return code
    
    Agent->>AI: gen_entrypoint()
    AI->>LLM: Send entrypoint prompt
    LLM-->>AI: Generate entrypoint
    AI-->>Agent: Return entrypoint
    
    Agent->>Disk: Store code
    Agent-->>CLI: Return files
    CLI-->>User: Display results
    
    User->>CLI: gpte <project_dir> -i
    CLI->>Agent: improve(files_dict, prompt)
    Agent->>AI: improve_fn(files_dict, prompt)
    AI->>LLM: Send improvement prompt
    LLM-->>AI: Generate code improvements
    AI-->>Agent: Return improved code
    
    Agent->>Disk: Store improved code
    Agent-->>CLI: Return improved files
    CLI-->>User: Display results
```

Sources: [`pyproject.toml:20-41`]()

## Setting Up Your Development Environment

### Prerequisites

- Python 3.10 or later
- [Poetry](https://python-poetry.org/) for dependency management
- Git

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/gpt-engineer-org/gpt-engineer.git
   cd gpt-engineer
   ```

2. Install dependencies using Poetry:
   ```bash
   poetry install
   ```

3. Set up pre-commit hooks:
   ```bash
   poetry run pre-commit install
   ```

Sources: [`.pre-commit-config.yaml:1-28`](), [`pyproject.toml:16-72`]()

### Project Structure

The project follows a modular architecture with these key directories:

| Directory | Purpose |
|-----------|---------|
| `gpt_engineer/` | Core package containing the main functionality |
| `gpt_engineer/applications/` | Command-line and web applications |
| `gpt_engineer/core/` | Core components (agents, AI, file handling) |
| `gpt_engineer/benchmark/` | Benchmarking system for testing performance |
| `tests/` | Test suite for the project |
| `projects/` | Example projects and templates |

See the [Project Structure](#4.1) page for detailed information about each module.

## Development Workflow

### Code Style and Linting

The project enforces code quality through:

1. **Black** for code formatting
2. **Ruff** for linting
3. **Pre-commit hooks** to automate these checks

These tools are automatically run when you commit code if you've set up the pre-commit hooks.

Sources: [`.pre-commit-config.yaml:1-28`](), [`pyproject.toml:91-114`]()

### Testing

The project uses pytest for testing. Run the tests with:

```bash
poetry run pytest
```

To exclude tests that require an OpenAI API key:

```bash
poetry run pytest -m "not requires_key"
```

The [Testing and Benchmarking](#4.3) page provides detailed information about the test suite and benchmarking system.

Sources: [`pyproject.toml:115-118`]()

### Benchmarking

The benchmarking system allows for measuring the performance of different agent implementations against standardized tasks. Run benchmarks with:

```bash
poetry run bench -c <config_file> -a <agent>
```

See the [Testing and Benchmarking](#4.3) page for more detailed information.

Sources: [`pyproject.toml:70`]()

## Design Principles

When contributing to gpt-engineer, keep these core design principles in mind:

1. **Modularity**: Components should have clear boundaries and interfaces
2. **Separation of Concerns**: Keep AI interaction, file handling, and execution separate
3. **Extensibility**: Make it easy to add new features through well-defined interfaces
4. **Simplicity**: Provide a simple user experience despite complex underlying functionality
5. **Testability**: Design components to be easily tested in isolation

## Contributing

1. **Find an Issue**: Look for open issues in the GitHub repository or create a new one
2. **Fork and Clone**: Fork the repository and clone it locally
3. **Create a Branch**: Create a branch for your changes
4. **Make Changes**: Implement your changes following the code style guidelines
5. **Run Tests**: Make sure all tests pass
6. **Submit a PR**: Submit a pull request with a clear description of your changes

For detailed contribution guidelines, see the [Project README](https://github.com/gpt-engineer-org/gpt-engineer).

Sources: [`ROADMAP.md:23-31`]()

## Next Steps

- Learn about the detailed [Project Structure](#4.1)
- Set up your [Development Environment](#4.2) with advanced configurations
- Understand the [Testing and Benchmarking](#4.3) system

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [gpt_engineer/__init__.py](gpt_engineer/__init__.py)
- [gpt_engineer/applications/cli/__init__.py](gpt_engineer/applications/cli/__init__.py)
- [gpt_engineer/core/__init__.py](gpt_engineer/core/__init__.py)
- [gpt_engineer/core/default/__init__.py](gpt_engineer/core/default/__init__.py)
- [gpt_engineer/core/default/paths.py](gpt_engineer/core/default/paths.py)
- [gpt_engineer/tools/__init__.py](gpt_engineer/tools/__init__.py)
- [gpt_engineer/tools/supported_languages.py](gpt_engineer/tools/supported_languages.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/core/test_file_selector_enhancements.py](tests/core/test_file_selector_enhancements.py)

</details>



This page explains the organization of the gpt-engineer codebase and the purpose of each module. It provides a comprehensive overview of the directory structure, key components, and how they interrelate. For information about setting up a development environment, see [Development Environment Setup](#4.2).

## High-Level Directory Structure

gpt-engineer is organized into several primary packages that separate functionality into logical groupings.

```mermaid
graph TD
    Root["gpt-engineer Repository"] --> PyProj["pyproject.toml\nProject configuration"]
    Root --> GPTEng["gpt_engineer/\nMain package"]
    Root --> Tests["tests/\nTest suite"]
    Root --> Projects["projects/\nExample project directory"]
    Root --> Docs["docs/\nDocumentation"]
    
    GPTEng --> Core["core/\nCore functionality"]
    GPTEng --> Apps["applications/\nUser-facing applications"]
    GPTEng --> Tools["tools/\nUtility modules"]
    GPTEng --> Bench["benchmark/\nBenchmarking system"]
    GPTEng --> Preprompts["preprompts/\nPrompt templates"]

    Core --> Default["default/\nDefault implementations"]
    Core --> BaseComponents["base.py, ai.py, etc.\nCore abstractions"]
    
    Apps --> CLI["cli/\nCommand line interface"]
    
    Tests --> TestCore["core/\nCore tests"]
    Tests --> TestApps["applications/\nApplication tests"]
    Tests --> TestBench["benchmark/\nBenchmark tests"]
```

Sources: [pyproject.toml:1-119](), [.gitignore:1-99](), [gpt_engineer/core/__init__.py:1](), [gpt_engineer/tools/__init__.py:1](), [gpt_engineer/applications/cli/__init__.py:1]()

## Main Packages and Modules

The codebase is organized into several main packages, each with a specific role in the system.

| Package | Purpose |
|---------|---------|
| `gpt_engineer/core/` | Core system abstractions and implementations for AI interaction, file processing, and execution |
| `gpt_engineer/applications/` | User-facing applications built on the core (CLI, web interfaces) |
| `gpt_engineer/tools/` | Utilities and helper functions used throughout the codebase |
| `gpt_engineer/benchmark/` | Benchmarking system for measuring and comparing performance |
| `gpt_engineer/preprompts/` | Templates and prompts used for code generation and improvement |
| `tests/` | Test suite for ensuring code quality and functionality |

Sources: [gpt_engineer/__init__.py:1-5](), [gpt_engineer/core/__init__.py:1](), [gpt_engineer/tools/__init__.py:1](), [gpt_engineer/applications/cli/__init__.py:1]()

## Core Module Structure

The core module contains the fundamental abstractions and implementations that power gpt-engineer.

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class CliAgent {
        -ai: AI
        -memory: DiskMemory
        -execution_env: DiskExecutionEnv
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class AI {
        +model_name: str
        +temperature: float
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
    }
    
    class DiskExecutionEnv {
        +upload(files) DiskExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
    }
    
    class FilesDict {
        +__setitem__(key, value) None
        +to_chat() str
        +to_log() str
    }
    
    BaseAgent <|-- CliAgent
    CliAgent --> AI
    CliAgent --> DiskMemory
    CliAgent --> DiskExecutionEnv
    AI ..> FilesDict
    DiskExecutionEnv ..> FilesDict
```

Sources: [gpt_engineer/core/default/paths.py:1-87](), [gpt_engineer/core/default/__init__.py:1]()

### Core Default Components

The `core/default` directory contains concrete implementations of the abstract interfaces defined in the core module:

| Component | Purpose |
|-----------|---------|
| `paths.py` | Defines file system paths used throughout the application |
| `disk_memory.py` | Implements file-based storage for code and other artifacts |
| `disk_execution_env.py` | Provides an environment for executing generated code |
| `file_conversation_history.py` | Handles conversation history for AI interactions |

The paths module defines important constants:

```
META_DATA_REL_PATH = ".gpteng"
MEMORY_REL_PATH = os.path.join(META_DATA_REL_PATH, "memory")
CODE_GEN_LOG_FILE = "all_output.txt"
IMPROVE_LOG_FILE = "improve.txt"
ENTRYPOINT_FILE = "run.sh"
PREPROMPTS_PATH = Path(__file__).parent.parent.parent / "preprompts"
```

Sources: [gpt_engineer/core/default/paths.py:38-52]()

## Applications Module

The applications module houses user-facing implementations that leverage the core components.

```mermaid
graph TD
    Apps["applications/"] --> CLI["cli/\nCommand-line interface"]
    CLI --> Main["main.py\nEntry point for CLI"]
    CLI --> FileSelector["file_selector.py\nFile selection utilities"]
    CLI --> CLI_config["config.py\nCLI configuration"]
    
    Main --> Typer["Typer App\ngpte command"]
    Typer --> Init["init()\nGenerate new code"]
    Typer --> Improve["improve()\nImprove existing code"]
    Typer --> Config["config()\nManage configuration"]
    
    Init --> CliAgent["CliAgent\nOrchestrates code generation"]
    Improve --> CliAgent
```

Sources: [gpt_engineer/applications/cli/__init__.py:1](), [tests/core/test_file_selector_enhancements.py:1-60]()

### CLI Application

The Command Line Interface (CLI) is the primary way users interact with gpt-engineer. It's exposed through three command aliases: `gpt-engineer`, `gpte`, and `ge` as defined in the pyproject.toml file:

```
[tool.poetry.scripts]
gpt-engineer = 'gpt_engineer.applications.cli.main:app'
ge = 'gpt_engineer.applications.cli.main:app'
gpte = 'gpt_engineer.applications.cli.main:app'
bench = 'gpt_engineer.benchmark.__main__:app'
```

Sources: [pyproject.toml:66-71]()

## Tools Module

The tools module contains utilities used throughout the codebase.

```mermaid
graph TD
    Tools["tools/"] --> SupLang["supported_languages.py\nDefines supported programming languages"]
    Tools --> CodeProc["code_processing/\nCode parsing and manipulation"]
    Tools --> FileTools["file_tools/\nFile management utilities"]
    Tools --> Vectors["code_vector_repository\nCode embedding and retrieval"]
```

Sources: [gpt_engineer/tools/__init__.py:1](), [gpt_engineer/tools/supported_languages.py:1-59]()

### Supported Languages

The `supported_languages.py` module defines the programming languages that gpt-engineer can work with. Each language is defined with its name, file extensions, and the tree-sitter parser name used for code analysis:

```python
SUPPORTED_LANGUAGES = [
    {"name": "Python", "extensions": [".py"], "tree_sitter_name": "python"},
    {"name": "JavaScript", "extensions": [".js", ".mjs"], "tree_sitter_name": "javascript"},
    # ... more languages ...
]
```

Sources: [gpt_engineer/tools/supported_languages.py:8-58]()

## Benchmark Module

The benchmark module provides tools for evaluating and comparing the performance of gpt-engineer on various tasks.

```mermaid
flowchart TD
    Bench["benchmark/"] --> Config["benchmark_config.py\nConfiguration for benchmarks"]
    Bench --> Run["run.py\nRun benchmarks"]
    Bench --> Benchmarks["benchmarks/\nBenchmark test cases"]
    Benchmarks --> Apps["apps/\nApplication building tasks"]
    Benchmarks --> MBPP["mbpp/\nMBPP coding tasks"]
    Benchmarks --> GPTMe["gpt-me/\nGPT-ME benchmark tasks"]
    
    Run --> Agent["Agent implementation"] 
    Run --> Task["Individual benchmark task"]
    Task --> Execute["Execute task"]
    Task --> Evaluate["Evaluate results"]
    
    Execute --> GenCode["Generate code"]
    Execute --> TestCode["Run test assertions"]
```

The benchmark system is a critical part of the development workflow, allowing contributors to test changes against a standardized set of tasks. The `bench` command-line tool provides access to this functionality.

Sources: [pyproject.toml:70]()

## Dependencies and Configuration

gpt-engineer uses Poetry for dependency management and packaging, with the configuration defined in pyproject.toml.

### Core Dependencies

```mermaid
graph TD
    GPTEng["gpt-engineer"] --> OpenAI["openai\nOpenAI API client"]
    GPTEng --> Langchain["langchain\nLLM framework"]
    GPTEng --> Typer["typer\nCLI framework"]
    GPTEng --> Dataclasses["dataclasses-json\nJSON serialization"]
    GPTEng --> Tiktoken["tiktoken\nToken counting"]
    GPTEng --> DotEnv["python-dotenv\nEnvironment variables"]
    GPTEng --> Anthropic["langchain-anthropic\nAnthropic API integration"]
    
    subgraph "Development Dependencies"
        Pytest["pytest\nTesting framework"]
        Coverage["pytest-cov\nCode coverage"]
        Mypy["mypy\nType checking"]
        Ruff["ruff\nLinting"]
        PreCommit["pre-commit\nGit hooks"]
    end
```

Sources: [pyproject.toml:20-40](), [pyproject.toml:42-48]()

### Project Configuration

The pyproject.toml file defines the project's metadata, dependencies, development tools, and entry points. Key sections include:

- `[tool.poetry]`: Package metadata
- `[tool.poetry.dependencies]`: Runtime dependencies
- `[tool.poetry.group.dev.dependencies]`: Development dependencies
- `[tool.poetry.scripts]`: Command-line entry points
- `[tool.black]`, `[tool.ruff]`: Code formatting and linting configuration
- `[tool.pytest.ini_options]`: Test configuration

Sources: [pyproject.toml:1-119]()

## Code Flow and Component Interaction

This diagram illustrates how the main components interact during a typical code generation workflow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI (gpte)"
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant LLM as "Language Model"
    participant Memory as "DiskMemory"
    participant Exec as "DiskExecutionEnv"
    
    User->>CLI: gpte <project_dir>
    CLI->>Agent: init(prompt)
    Agent->>AI: gen_code(prompt)
    AI->>LLM: Send prompt
    LLM-->>AI: Generate code
    AI-->>Agent: Return FilesDict
    
    Agent->>AI: gen_entrypoint()
    AI->>LLM: Send entrypoint prompt
    LLM-->>AI: Generate entrypoint
    AI-->>Agent: Return entrypoint script
    
    Agent->>Memory: Store code
    Agent->>Exec: Execute code
    Exec-->>Agent: Return results
    Agent-->>CLI: Return files
    CLI-->>User: Display results
```

Sources: [gpt_engineer/core/default/paths.py:1-87]()

## Project File Storage Structure

When gpt-engineer runs, it creates a specific directory structure in the project folder:

```mermaid
graph TD
    Project["Project Directory"] --> Code["Generated code files"]
    Project --> Metadata[".gpteng/\nMetadata directory"]
    
    Metadata --> Memory["memory/\nConversation and code storage"]
    Memory --> AllOutput["all_output.txt\nComplete code generation log"]
    Memory --> Improve["improve.txt\nImprovement logs"]
    Memory --> Entrypoint["gen_entrypoint_chat.txt\nEntrypoint generation log"]
    
    Code --> RunScript["run.sh\nEntrypoint script"]
```

The `.gpteng` directory (defined by `META_DATA_REL_PATH` in paths.py) stores the complete record of the AI interactions and generated code. This storage structure allows for reviewing the generation process and iterating on the results.

Sources: [gpt_engineer/core/default/paths.py:43-44](), [tests/core/test_file_selector_enhancements.py:19-39]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/documentation-clarification.md](.github/ISSUE_TEMPLATE/documentation-clarification.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/pre-commit.yaml](.github/workflows/pre-commit.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [WINDOWS_README.md](WINDOWS_README.md)
- [docs/Makefile](docs/Makefile)
- [docs/introduction.md](docs/introduction.md)
- [docs/quickstart.rst](docs/quickstart.rst)
- [sweep.yaml](sweep.yaml)

</details>



This page provides technical instructions for setting up a development environment to contribute to the gpt-engineer repository. It covers repository cloning, dependency management, environment configuration, and code quality tools setup. For information about the overall project architecture, see [System Architecture](#1.1).

## Prerequisites

Before setting up the development environment, ensure you have:

- Git: For version control
- Python 3.9+: Required for running the project
- Poetry: Package and dependency management tool
- Make (optional): For running simplified commands from the Makefile

You'll also need an OpenAI API key (or other supported LLM provider keys) for testing.

Sources:
- [.github/CONTRIBUTING.md:32-39]()
- [WINDOWS_README.md:28-34]()

## Development Environment Setup Workflow

The following diagram illustrates the steps to set up a gpt-engineer development environment:

```mermaid
flowchart TD
    A["Prerequisites"] --> B["Clone Repository"]
    B --> C["Install Dependencies via Poetry"]
    C --> D["Configure Environment Variables"]
    D --> E["Install Pre-commit Hooks"]
    E --> F["Development Ready"]
    
    subgraph "First-time Setup"
        B
        C
        D
        E
    end
```

Sources:
- [.github/CONTRIBUTING.md:15-28]()
- [.github/CONTRIBUTING.md:30-48]()
- [Makefile:28-43]()

## Repository and Dependencies Setup

### 1. Clone the Repository

```bash
git clone git@github.com:AntonOsika/gpt-engineer.git
cd gpt-engineer
```

### 2. Install Dependencies

There are two methods to install dependencies:

#### Method 1: Using Poetry directly

```bash
poetry install
poetry shell
```

#### Method 2: Using the Makefile

```bash
make install
```

This will execute the `install` target which includes:
- `poetry-install`: Installs the project dependencies
- `install-pre-commit`: Sets up pre-commit hooks
- `farewell`: Displays a completion message

Sources:
- [.github/CONTRIBUTING.md:33-39]()
- [Makefile:28-43]()
- [WINDOWS_README.md:28-34]()

## Environment Variables Configuration

The project requires API keys for LLM providers. Create a `.env` file by copying the template:

```bash
cp .env.template .env
```

Edit the `.env` file to add your API keys:

| Variable | Purpose |
|----------|---------|
| `OPENAI_API_KEY` | Required for using OpenAI models |
| `ANTHROPIC_API_KEY` | Required for using Anthropic models |

Alternatively, you can set these as environment variables directly:

- Linux/Mac: `export OPENAI_API_KEY=your_api_key`
- Windows CMD: `set OPENAI_API_KEY=your_api_key`
- Windows PowerShell: `$env:OPENAI_API_KEY="your_api_key"`

Sources:
- [.env.template:1-6]()
- [WINDOWS_README.md:35-53]()

## Code Quality Tools Setup

gpt-engineer uses pre-commit hooks to enforce code style and quality standards.

### Installing Pre-commit Hooks

After setting up Poetry, install the pre-commit hooks:

```bash
pre-commit install
```

You can also use the Makefile target which does this automatically:

```bash
make install
```

### Configured Pre-commit Hooks

These hooks run automatically before each commit:

| Hook | Purpose |
|------|---------|
| `black` | Formats Python code according to project standards |
| `ruff` | Lints Python code to catch issues early |
| `check-toml` | Validates TOML configuration files |
| `check-yaml` | Validates YAML configuration files |
| `detect-private-key` | Security check to prevent committing secrets |
| `end-of-file-fixer` | Ensures files end with a newline |
| `trailing-whitespace` | Removes trailing whitespace |

Sources:
- [.github/CONTRIBUTING.md:30-48]()
- [.pre-commit-config.yaml:1-27]()

## Development Tool System Diagram

This diagram illustrates how the development tools interact within the gpt-engineer development environment:

```mermaid
graph TD
    A["DeveloperEnvironment"] --> B["VersionControl"]
    A --> C["DependencyManagement"]
    A --> D["CodeQualityTools"]
    A --> E["BuildTools"]
    
    B --> B1["Git"]
    
    C --> C1["Poetry"]
    C1 --> C11["VirtualEnvironment"]
    C1 --> C12["DependencyResolution"]
    
    D --> D1["PreCommitFramework"]
    D1 --> D11["BlackFormatter"]
    D1 --> D12["RuffLinter"]
    D1 --> D13["TOMLChecker"]
    D1 --> D14["YAMLChecker"]
    
    E --> E1["Makefile"]
    E1 --> E11["InstallTarget"]
    E1 --> E12["RunTarget"]
    
    E11 --> C1
    E11 --> D1
```

Sources:
- [.github/CONTRIBUTING.md:30-48]()
- [Makefile:1-53]()
- [.pre-commit-config.yaml:1-27]()

## Development Configuration Files

This diagram shows the relationship between key development configuration files in the repository:

```mermaid
flowchart TD
    A["RepositoryRoot"] --> B["pyproject.toml"]
    A --> C[".pre-commit-config.yaml"]
    A --> D["Makefile"]
    A --> E[".env.template"]
    A --> F[".github/CONTRIBUTING.md"]
    
    B --> G["PoetryConfiguration"]
    B --> H["ProjectMetadata"]
    B --> I["DevelopmentDependencies"]
    
    C --> J["PreCommitConfiguration"] 
    J --> K["BlackConfig"]
    J --> L["RuffConfig"]
    J --> M["OtherHooks"]
    
    D --> N["InstallTarget"]
    D --> O["RunTarget"]
    
    E --> P["EnvironmentTemplates"]
    P --> Q["OPENAI_API_KEY"]
    P --> R["ANTHROPIC_API_KEY"]
    
    F --> S["ContributionGuidelines"]
    S --> T["CodeStyleGuidelines"]
    S --> U["MergePolicy"]
```

Sources:
- [.pre-commit-config.yaml:1-27]()
- [Makefile:1-53]()
- [.env.template:1-6]()
- [.github/CONTRIBUTING.md:1-136]()

## Pre-commit Workflow in Practice

The following sequence diagram illustrates the typical workflow when using pre-commit hooks:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant PC as "PreCommit"
    participant Black as "BlackFormatter"
    participant Ruff as "RuffLinter"
    
    Dev->>Git: git add files
    Dev->>Git: git commit -m "message"
    Git->>PC: Trigger pre-commit hooks
    PC->>Black: Run black formatter
    
    alt Code formatting issues found
        Black-->>PC: Modified files
        PC-->>Git: Prevent commit
        Git-->>Dev: Show formatting changes
        Note over Dev: Add modified files
        Dev->>Git: git add .
        Dev->>Git: git commit -m "message"
    else No formatting issues
        Black-->>PC: No changes needed
    end
    
    PC->>Ruff: Run ruff linter
    
    alt Linting issues found
        Ruff-->>PC: Issues detected (some fixed)
        PC-->>Git: Prevent commit
        Git-->>Dev: Show linting changes
        Note over Dev: Add modified files
        Dev->>Git: git add .
        Dev->>Git: git commit -m "message"
    else No linting issues
        Ruff-->>PC: No issues
        PC-->>Git: Allow commit
        Git-->>Dev: Commit successful
    end
```

Sources:
- [.github/CONTRIBUTING.md:52-111]()
- [.pre-commit-config.yaml:1-27]()

## Common Development Tasks

Once your environment is set up, here are common development tasks:

### Running the Project

```bash
# Using poetry directly
poetry run gpt-engineer projects/my-project

# Using the Makefile
make run my-project
```

### Development Workflow

1. Create a branch for your changes:
   ```bash
   git checkout -b my-feature-branch
   ```

2. Make your changes to the codebase

3. Commit your changes (pre-commit hooks will run):
   ```bash
   git add .
   git commit -m "Description of your changes"
   ```

4. Push your changes and create a pull request:
   ```bash
   git push origin my-feature-branch
   ```

Sources:
- [.github/CONTRIBUTING.md:15-28]()
- [Makefile:45-48]()

## Platform-Specific Setup Notes

### Windows-Specific Setup

For Windows users, here are additional setup steps:

1. Setting API keys:
   - Command Prompt: `set OPENAI_API_KEY=your_api_key`
   - PowerShell: `$env:OPENAI_API_KEY="your_api_key"`

2. Alternatively, set system environment variables:
   1. Search for "Environment Variables" in Start Menu
   2. Open "Edit the system environment variables"
   3. Click "Environment Variables" button
   4. Add a new variable with name "OPENAI_API_KEY" and your key as value
   5. Click "OK" to save changes
   
3. If you encounter path length issues:
   ```bash
   git config --system core.longpaths true
   ```

Sources:
- [WINDOWS_README.md:35-53]()

## Troubleshooting

### Pre-commit Issues

If pre-commit hooks fail and modify your files, add these changes and try again:

```bash
git add .
git commit -m "Your commit message"
```

If pre-commit appears to skip files with messages like `(no files to check)Skipped` but fails in CI, force-run on all files:

```bash
pre-commit run --all-files
```

This is particularly important before submitting pull requests.

Sources:
- [.github/CONTRIBUTING.md:112-128]()

### Poetry Environment Issues

If you encounter issues with Poetry:

1. Ensure Poetry is correctly installed
2. Try updating Poetry: `poetry self update`
3. Clear Poetry's cache: `poetry cache clear --all pypi`
4. Recreate the virtual environment: `poetry env remove python` then `poetry install`

Sources:
- [.github/CONTRIBUTING.md:33-39]()

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/benchmark/__init__.py](gpt_engineer/benchmark/__init__.py)
- [gpt_engineer/benchmark/__main__.py](gpt_engineer/benchmark/__main__.py)
- [gpt_engineer/benchmark/bench_config.py](gpt_engineer/benchmark/bench_config.py)
- [gpt_engineer/benchmark/benchmarks/apps/load.py](gpt_engineer/benchmark/benchmarks/apps/load.py)
- [gpt_engineer/benchmark/benchmarks/gptme/load.py](gpt_engineer/benchmark/benchmarks/gptme/load.py)
- [gpt_engineer/benchmark/benchmarks/load.py](gpt_engineer/benchmark/benchmarks/load.py)
- [gpt_engineer/benchmark/benchmarks/mbpp/load.py](gpt_engineer/benchmark/benchmarks/mbpp/load.py)
- [gpt_engineer/benchmark/default_bench_config.toml](gpt_engineer/benchmark/default_bench_config.toml)
- [gpt_engineer/benchmark/run.py](gpt_engineer/benchmark/run.py)
- [gpt_engineer/benchmark/types.py](gpt_engineer/benchmark/types.py)
- [scripts/clean_benchmarks.py](scripts/clean_benchmarks.py)
- [scripts/legacy_benchmark.py](scripts/legacy_benchmark.py)
- [scripts/print_chat.py](scripts/print_chat.py)
- [scripts/test_api.py](scripts/test_api.py)
- [tests/ai_cache.json](tests/ai_cache.json)
- [tests/applications/cli/test_learning.py](tests/applications/cli/test_learning.py)
- [tests/applications/cli/test_main.py](tests/applications/cli/test_main.py)
- [tests/benchmark/test_BenchConfig.py](tests/benchmark/test_BenchConfig.py)
- [tests/core/default/test_simple_agent.py](tests/core/default/test_simple_agent.py)
- [tests/mock_ai.py](tests/mock_ai.py)
- [tests/test_install.py](tests/test_install.py)

</details>



This page documents the testing and benchmarking systems in gpt-engineer. It covers how to run tests, how to use the benchmarking tools to evaluate model performance, and how to extend the test and benchmark suites.

For information about the architecture of gpt-engineer itself, see [System Architecture](#1.1).

## Testing Framework

gpt-engineer uses pytest for unit and integration testing. The tests are organized in a directory structure that mirrors the main codebase.

### Test Organization

```mermaid
flowchart TD
    A["tests/"] --> B["applications/"]
    A --> C["core/"]
    A --> D["test_install.py"]
    A --> E["ai_cache.json"]
    A --> F["mock_ai.py"]
    
    B --> G["cli/"]
    G --> H["test_main.py"]
    G --> I["test_learning.py"]
    
    C --> J["default/"]
    J --> K["test_simple_agent.py"]
```

Sources: 
- [tests/applications/cli/test_main.py]()
- [tests/core/default/test_simple_agent.py]()
- [tests/test_install.py]()
- [tests/applications/cli/test_learning.py]()
- [tests/mock_ai.py]()

### Running Tests

To run the entire test suite:

```bash
pytest
```

To run a specific test file:

```bash
pytest tests/core/default/test_simple_agent.py
```

To run tests with verbose output:

```bash
pytest -v
```

### Test Categories

The test suite includes several categories of tests:

1. **CLI Tests**: Tests for the command-line interface functionality ([tests/applications/cli/test_main.py]())
2. **Agent Tests**: Tests for the agent components like `SimpleAgent` ([tests/core/default/test_simple_agent.py]())
3. **Installation Tests**: Tests to verify proper installation and basic functionality ([tests/test_install.py]())
4. **Learning Tests**: Tests for the learning feedback system ([tests/applications/cli/test_learning.py]())

### Mock AI for Testing

The `MockAI` class ([tests/mock_ai.py]()) provides a replacement for the AI interface during testing, allowing tests to run without actual API calls to language models. It returns predetermined responses for specific prompts.

```python
# Usage example from test_simple_agent.py
mock_ai = MockAI([AIMessage("example response")])
agent = SimpleAgent.with_default_config(temp_dir, mock_ai)
```

Sources:
- [tests/mock_ai.py]()
- [tests/core/default/test_simple_agent.py:16-24]()

## Benchmarking System

The benchmarking system in gpt-engineer provides a way to evaluate the performance of different agent implementations on standardized tasks. It's designed to measure code generation quality, correctness, and other metrics.

### Benchmark Architecture

```mermaid
classDiagram
    class BenchConfig {
        +AppsConfig apps
        +MbppConfig mbpp
        +GptmeConfig gptme
        +from_toml(config_file)
        +from_dict(config_dict)
        +to_dict()
    }
    
    class Benchmark {
        +str name
        +list[Task] tasks
        +int timeout
    }
    
    class Task {
        +str name
        +FilesDict initial_code
        +str command
        +Prompt prompt
        +Dict[str, Assertion] assertions
    }
    
    class Assertable {
        +FilesDict files
        +BaseExecutionEnv env
        +Popen process
        +str stdout
        +str stderr
    }
    
    class TaskResult {
        +str task_name
        +Dict[str, bool] assertion_results
        +float duration
        +success_rate()
        +to_dict()
    }
    
    class AppsConfig {
        +bool active
        +int test_start_index
        +int test_end_index
        +int train_start_index
        +int train_end_index
        +int examples_per_problem
    }
    
    class MbppConfig {
        +bool active
        +int test_len
        +int train_len
    }
    
    class GptmeConfig {
        +bool active
    }
    
    BenchConfig --> AppsConfig: contains
    BenchConfig --> MbppConfig: contains
    BenchConfig --> GptmeConfig: contains
    
    Task --> Assertable: creates
    Benchmark --> Task: contains
    Task --> TaskResult: produces
```

Sources:
- [gpt_engineer/benchmark/types.py]()
- [gpt_engineer/benchmark/bench_config.py]()

### Benchmark Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as Benchmark CLI
    participant Config as BenchConfig
    participant Loader as Benchmark Loader
    participant Runner as Benchmark Runner
    participant Agent as BaseAgent
    participant Env as DiskExecutionEnv
    
    User->>CLI: bench path_to_agent benchmark_config
    CLI->>Config: BenchConfig.from_toml(bench_config)
    CLI->>Loader: get_benchmark(name, config)
    Loader-->>CLI: Benchmark object
    CLI->>Agent: get_agent(path_to_agent)
    Agent-->>CLI: Agent instance
    CLI->>Runner: run(agent, benchmark)
    
    loop For each task in benchmark
        Runner->>Agent: agent.improve(task.initial_code, task.prompt)
        Agent-->>Runner: files_dict
        Runner->>Env: env.upload(files_dict)
        Runner->>Env: env.popen(task.command)
        Env-->>Runner: process, stdout, stderr
        
        loop For each assertion in task
            Runner->>Runner: assertion(Assertable)
        end
        
        Runner->>Runner: Create TaskResult
    end
    
    Runner-->>CLI: List[TaskResult]
    CLI->>CLI: print_results(results)
    CLI-->>User: Display results
```

Sources:
- [gpt_engineer/benchmark/__main__.py]()
- [gpt_engineer/benchmark/run.py]()
- [gpt_engineer/benchmark/types.py]()

### Available Benchmarks

gpt-engineer currently includes the following benchmarks:

1. **GPT-Me**: A set of small, focused tasks designed specifically for testing gpt-engineer's capabilities. For example, modifying a "Hello World" program.

2. **APPS**: A benchmark based on the APPS dataset, which contains programming problems with inputs and expected outputs.

3. **MBPP**: A set of basic programming problems based on the MBPP dataset, with test cases to verify correctness.

```mermaid
flowchart TD
    A["Benchmarks"] --> B["GPT-Me"]
    A --> C["APPS"]
    A --> D["MBPP"]
    
    B --> B1["hello: Modify Hello World"]
    B --> B2["hello-patch: Patch Hello World"]
    B --> B3["hello-ask: Add user input"]
    B --> B4["prime100: Find 100th prime"]
    B --> B5["init-git: Git repository setup"]
    
    C --> C1["Coding problems from APPS dataset"]
    
    D --> D1["Basic programming problems with test cases"]
```

Sources:
- [gpt_engineer/benchmark/benchmarks/load.py]()
- [gpt_engineer/benchmark/benchmarks/gptme/load.py]()
- [gpt_engineer/benchmark/benchmarks/apps/load.py]()
- [gpt_engineer/benchmark/benchmarks/mbpp/load.py]()

### Running Benchmarks

The benchmarking system is run using the `bench` command. The basic usage pattern is:

```bash
python -m gpt_engineer.benchmark path_to_agent [bench_config] [options]
```

Where:
- `path_to_agent` is the path to a Python file that contains a function called `default_config_agent`
- `bench_config` is the path to a TOML configuration file (defaults to `default_bench_config.toml`)

For example:

```bash
python -m gpt_engineer.benchmark your_agent_implementation.py
```

Options include:
- `--yaml-output`: Path to write results in YAML format
- `--verbose`: Print results for each individual task
- `--use-cache`: Enable caching of LLM responses to save tokens (default: true)

Sources:
- [gpt_engineer/benchmark/__main__.py:70-95]()
- [gpt_engineer/benchmark/default_bench_config.toml]()

### Benchmark Configuration

Benchmarks are configured using a TOML file. Here's an example configuration:

```toml
# default_bench_config.toml
[apps]
active = true
test_start_index = 0
test_end_index = 2
train_start_index = 0
train_end_index = 2

[mbpp]
active = true
test_len = 2
train_len = 2

[gptme]
active = true
```

This configuration activates all benchmarks with a small number of test cases for each.

Sources:
- [gpt_engineer/benchmark/default_bench_config.toml]()
- [gpt_engineer/benchmark/bench_config.py]()

### Interpreting Benchmark Results

When a benchmark run completes, it outputs statistics about the performance:

```
--- Results ---
Total time: 123.45s
Completely correct tasks: 3/5
Total correct assertions: 8/12
Average success rate: 60.0% on 5 tasks
--- Results ---
```

The key metrics are:
- **Completely correct tasks**: Number of tasks where all assertions passed
- **Total correct assertions**: Total number of individual assertions that passed
- **Average success rate**: Average percentage of assertions that passed across all tasks

Sources:
- [gpt_engineer/benchmark/run.py:89-136]()

## Benchmark Implementation Details

### Task Execution

Each benchmark task is run through the following process:

1. The agent is given the task's prompt and initial code to improve
2. The improved code is evaluated using the task's assertions
3. Results are collected and aggregated

The assertions vary by benchmark type:

- **GPT-Me**: Direct string comparison of output or file content
- **APPS**: Running the code with specific inputs and comparing outputs
- **MBPP**: Running code with test cases to check functionality

Sources:
- [gpt_engineer/benchmark/benchmarks/gptme/load.py:18-105]()
- [gpt_engineer/benchmark/benchmarks/apps/load.py:29-50]()
- [gpt_engineer/benchmark/benchmarks/mbpp/load.py:29-50]()

### Creating Custom Benchmarks

To create a new benchmark:

1. Create a new module in `gpt_engineer/benchmark/benchmarks/`
2. Define a load function that returns a `Benchmark` object
3. Add your benchmark to the `BENCHMARKS` dictionary in `benchmarks/load.py`
4. Add a configuration section in your benchmark config file

Each task should have:
- A unique name
- Initial code (if any)
- A command to run the code
- A prompt for the agent
- Assertions to validate the result

Sources:
- [gpt_engineer/benchmark/benchmarks/load.py:18-48]()
- [gpt_engineer/benchmark/types.py:54-62]()

## Integration with the CLI

The benchmarking system is separate from but complementary to the main CLI application. While the main CLI is focused on generating and improving code interactively, the benchmarking system is designed for evaluating and comparing agent implementations.

For testing individual projects without formal benchmarking, you can use the CLI's built-in execution capabilities with the `--no-execution` flag to skip execution if needed.

Sources:
- [tests/applications/cli/test_main.py:76-191]()
- [gpt_engineer/benchmark/__main__.py]()

## Legacy Benchmarking Tools

gpt-engineer also includes some legacy benchmarking scripts that are preserved for reference:

- `scripts/legacy_benchmark.py`: An older system for running benchmarks
- `scripts/clean_benchmarks.py`: A utility for cleaning up benchmark directories
- `scripts/print_chat.py`: A utility for visualizing conversation logs

These are not part of the primary benchmarking system but may be useful for specific scenarios.

Sources:
- [scripts/legacy_benchmark.py]()
- [scripts/clean_benchmarks.py]()
- [scripts/print_chat.py]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/ai.py](gpt_engineer/core/ai.py)
- [gpt_engineer/core/base_agent.py](gpt_engineer/core/base_agent.py)
- [gpt_engineer/core/base_execution_env.py](gpt_engineer/core/base_execution_env.py)
- [gpt_engineer/core/base_memory.py](gpt_engineer/core/base_memory.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/core/preprompts_holder.py](gpt_engineer/core/preprompts_holder.py)
- [gpt_engineer/core/token_usage.py](gpt_engineer/core/token_usage.py)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)

</details>



This technical reference provides detailed documentation of the core components that make up the gpt-engineer system. It covers the internal architecture, data structures, and key interfaces that enable AI-assisted code generation and improvement. For user-oriented documentation on how to use the system, see [User Guide](#3).

## 1. System Architecture Overview

The gpt-engineer system is designed around modular components that separate concerns for AI interaction, file processing, code generation, and execution. Here's an overview of the system architecture:

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class CliAgent {
        -ai: AI
        -memory: DiskMemory
        -execution_env: DiskExecutionEnv
        -code_gen_fn
        -process_code_fn
        -improve_fn
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class AI {
        +model_name: str
        +temperature: float
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    class TokenUsageLog {
        +model_name: str
        +update_log(messages, answer, step_name) None
        +total_tokens() int
        +usage_cost() float
    }
    
    class BaseMemory {
        <<interface>>
        +__getitem__(key) str
        +__setitem__(key, val) None
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
    }
    
    class BaseExecutionEnv {
        <<interface>>
        +run(command, timeout) Tuple[str, str, int]
        +upload(files) BaseExecutionEnv
        +download() FilesDict
    }
    
    class DiskExecutionEnv {
        +upload(files) DiskExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
    }
    
    class FilesDict {
        +__setitem__(key, value) None
        +to_chat() str
    }
    
    BaseAgent <|-- CliAgent
    CliAgent --> AI
    CliAgent --> DiskMemory
    CliAgent --> DiskExecutionEnv
    AI --> TokenUsageLog
    BaseMemory <|-- DiskMemory
    BaseExecutionEnv <|-- DiskExecutionEnv
    DiskExecutionEnv --> FilesDict
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:36-101](). [gpt_engineer/core/ai.py:50-117](). [gpt_engineer/core/base_memory.py:1-16](). [gpt_engineer/core/base_agent.py:17-31](). [gpt_engineer/core/base_execution_env.py:8-42]().

## 2. Core Workflow

The workflow begins with the main CLI entry point, which processes user commands and orchestrates the code generation or improvement process.

```mermaid
flowchart TD
    A["CLI Entry (gpte)"] --> B["Load Environment"]
    B --> C["Create AI Interface"]
    C --> D["Load Prompt"]
    D --> E{"Improvement Mode?"}
    
    E -->|"No (New Code)"| F["Generate Code"]
    E -->|"Yes (Improve)"| G["Select Files"]
    
    F --> H["Generate Entrypoint"]
    H --> I["Execute Code"]
    
    G --> J["Apply Improvements"]
    J --> K["Compare Changes"]
    K --> L["Apply Changes"]
    
    I --> M["Return FilesDict"]
    L --> M
```

Sources: [gpt_engineer/applications/cli/main.py:70-560](). [gpt_engineer/applications/cli/cli_agent.py:152-232]().

## 3. AI Interface

The `AI` class is responsible for managing communication with language models like GPT-4, Claude, or local models. It handles conversation creation, message formatting, token tracking, and communication with LLM providers.

### 3.1 Message Flow

```mermaid
sequenceDiagram
    participant Client as "CliAgent"
    participant AI as "AI Class"
    participant LLM as "Language Model"
    participant TokenTracker as "TokenUsageLog"
    
    Client->>AI: start(system_prompt, user_prompt, step_name)
    Note over AI: Create initial messages
    AI->>LLM: backoff_inference(messages)
    Note over AI: Handle rate limiting with backoff
    LLM-->>AI: response
    AI->>TokenTracker: update_log(messages, response, step_name)
    AI-->>Client: messages with AI response
    
    Client->>AI: next(messages, prompt, step_name)
    Note over AI: Append new prompt to messages
    AI->>LLM: backoff_inference(messages)
    LLM-->>AI: response
    AI->>TokenTracker: update_log(messages, response, step_name)
    AI-->>Client: updated messages with AI response
```

### 3.2 AI Interface Implementation

The `AI` class provides methods to interact with language models:

- `start()`: Initiates a conversation with a system prompt and user message
- `next()`: Advances a conversation with new messages
- `backoff_inference()`: Handles LLM API calls with exponential backoff for rate limiting

The system supports multiple model providers:
- OpenAI (GPT-4, GPT-3.5)
- Azure OpenAI
- Anthropic (Claude)
- Open source models

### 3.3 Token Usage Tracking

Token usage is tracked using the `TokenUsageLog` class, which:

1. Counts tokens in messages and responses
2. Maintains a running total of tokens used
3. Calculates usage costs based on current pricing
4. Handles special token counting for multimodal content (like images)

```mermaid
classDiagram
    class TokenUsage {
        +step_name: str
        +in_step_prompt_tokens: int
        +in_step_completion_tokens: int
        +in_step_total_tokens: int
        +total_prompt_tokens: int
        +total_completion_tokens: int
        +total_tokens: int
    }
    
    class TokenUsageLog {
        -model_name: str
        -_cumulative_prompt_tokens: int
        -_cumulative_completion_tokens: int
        -_cumulative_total_tokens: int
        -_log: List[TokenUsage]
        -_tokenizer: Tokenizer
        +update_log(messages, answer, step_name) None
        +log() List[TokenUsage]
        +total_tokens() int
        +usage_cost() float
    }
    
    class Tokenizer {
        -model_name: str
        -_tiktoken_tokenizer
        +num_tokens(txt) int
        +num_tokens_from_messages(messages) int
        +num_tokens_for_base64_image(image_base64, detail) int
    }
    
    TokenUsageLog --> TokenUsage
    TokenUsageLog --> Tokenizer
```

Sources: [gpt_engineer/core/ai.py:50-379](). [gpt_engineer/core/token_usage.py:31-297]().

## 4. Agent System

The agent system is responsible for orchestrating the code generation and improvement process.

### 4.1 Agent Hierarchy

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
    }
    
    class CliAgent {
        -memory: BaseMemory
        -execution_env: BaseExecutionEnv
        -ai: AI
        -code_gen_fn: CodeGenType
        -process_code_fn: CodeProcessor
        -improve_fn: ImproveType
        -preprompts_holder: PrepromptsHolder
        +init(prompt) FilesDict
        +improve(files_dict, prompt) FilesDict
        +with_default_config() CliAgent
    }
    
    BaseAgent <|-- CliAgent
```

### 4.2 Code Generation Process

The primary code generation steps handled by the agent are:

1. **Code Generation**: Transforms a natural language prompt into code files
2. **Entrypoint Generation**: Creates an executable entrypoint script for the code
3. **Code Execution**: Runs the generated code to verify functionality
4. **Improvement**: Applies improvements to existing code based on feedback

#### 4.2.1 Code Generation Functions

Several functions implement different code generation approaches:

| Function | Purpose | Mode |
|----------|---------|------|
| `gen_code` | Standard code generation | Default |
| `lite_gen` | Simplified generation with minimal prompting | Lite |
| `clarified_gen` | Interactive clarification before generation | Clarify |
| `self_heal` | Automatically fixes failed code | Self-healing |
| `improve_fn` | Applies improvements to existing code | Improve |

```mermaid
flowchart TD
    A["init(prompt)"] --> B["code_gen_fn(ai, prompt, memory, preprompts_holder)"]
    B --> C["gen_entrypoint(ai, prompt, files_dict, memory, preprompts_holder)"]
    C --> D["Combine files_dict & entrypoint"]
    D --> E["process_code_fn(ai, execution_env, files_dict, ...)"]
    E --> F["Return files_dict"]
    
    G["improve(files_dict, prompt)"] --> H["improve_fn(ai, prompt, files_dict, memory, preprompts_holder)"]
    H --> I["Return improved files_dict"]
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:36-232](). [gpt_engineer/core/default/steps.py:63-397](). [gpt_engineer/tools/custom_steps.py:40-233]().

## 5. File Processing and Storage

The file processing and storage system handles how code is stored, parsed, and modified.

### 5.1 FilesDict

`FilesDict` is the core data structure that represents the collection of code files:

```mermaid
classDiagram
    class FilesDict {
        +__init__(d)
        +__getitem__(key) str
        +__setitem__(key, value) None
        +__contains__(key) bool
        +__iter__()
        +to_chat() str
        +to_log() str
        +to_dict() dict
    }
```

### 5.2 Memory System

The memory system provides persistence for code files and logs:

```mermaid
classDiagram
    class BaseMemory {
        <<interface>>
        +__getitem__(key) str
        +__setitem__(key, val) None
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
        +archive_logs() None
    }
    
    BaseMemory <|-- DiskMemory
```

### 5.3 Diff Processing

The improvement process uses diffs to represent changes to code:

```mermaid
flowchart TD
    A["AI Response"] --> B["parse_diffs(ai_response)"]
    B --> C["validate_and_correct(diffs)"]
    C --> D["apply_diffs(diffs, files_dict)"]
    D --> E["Updated files_dict"]
```

Sources: [gpt_engineer/core/default/steps.py:315-360](). [gpt_engineer/core/base_memory.py:1-16]().

## 6. Execution Environment

The execution environment handles running generated code to test functionality.

### 6.1 Execution Interface

```mermaid
classDiagram
    class BaseExecutionEnv {
        <<interface>>
        +run(command, timeout) Tuple[str, str, int]
        +popen(command) Popen
        +upload(files) BaseExecutionEnv
        +download() FilesDict
    }
    
    class DiskExecutionEnv {
        +upload(files) DiskExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
        +popen(command) Popen
    }
    
    BaseExecutionEnv <|-- DiskExecutionEnv
```

### 6.2 Code Execution Process

```mermaid
sequenceDiagram
    participant Agent as "CliAgent"
    participant Exec as "DiskExecutionEnv"
    participant Files as "FilesDict"
    participant User as "User"
    
    Agent->>Exec: upload(files_dict)
    Agent->>User: Display entrypoint script
    User->>Agent: Approve execution
    Agent->>Exec: run("bash run.sh")
    Exec-->>Agent: stdout, stderr, returncode
    Agent->>User: Display execution results
```

Sources: [gpt_engineer/core/base_execution_env.py:8-42](). [gpt_engineer/core/default/steps.py:205-268]().

## 7. Prompt System

The prompt system manages the template prompts (preprompts) used to guide the LLM's code generation.

### 7.1 Preprompts Structure

```mermaid
classDiagram
    class PrepromptsHolder {
        +preprompts_path: Path
        +get_preprompts() Dict[str, str]
    }
    
    class Prompt {
        +text: str
        +image_urls: Optional[Dict[str, str]]
        +entrypoint_prompt: str
        +to_langchain_content() str
    }
    
    PrepromptsHolder --> DiskMemory
```

### 7.2 System Prompt Construction

The system constructs prompts for different operations:

```mermaid
flowchart TD
    A["setup_sys_prompt(preprompts)"] --> B["roadmap + generate + philosophy"]
    C["setup_sys_prompt_existing_code(preprompts)"] --> D["roadmap + improve + philosophy"]
    
    E["gen_code"] --> F["ai.start(setup_sys_prompt, prompt)"]
    G["improve_fn"] --> H["ai.next(setup_sys_prompt_existing_code, files_dict, prompt)"]
```

Sources: [gpt_engineer/core/preprompts_holder.py:7-29](). [gpt_engineer/core/default/steps.py:75-118]().

## 8. Main CLI Interface

The CLI interface is the primary entry point for users to interact with the system.

### 8.1 Command Structure

```mermaid
flowchart TD
    A["gpte command"] --> B["Parse Arguments"]
    B --> C["Configure AI"]
    C --> D{"Mode Selection"}
    
    D -->|"Default"| E["Generate New Code"]
    D -->|"-i/--improve"| F["Improve Existing Code"]
    D -->|"-l/--lite"| G["Lite Generation"]
    D -->|"-c/--clarify"| H["Clarify Requirements"]
    D -->|"-sh/--self-heal"| I["Self-Healing Mode"]
    
    E --> J["CliAgent.init()"]
    F --> K["File Selection"]
    K --> L["CliAgent.improve()"]
    G --> M["Configure lite_gen"]
    M --> J
    H --> N["Configure clarified_gen"]
    N --> J
    I --> O["Configure self_heal"]
    O --> J
```

### 8.2 CLI Parameter Summary

| Parameter | Flag | Description |
|-----------|------|-------------|
| `project_path` | (positional) | Path to the project directory |
| `model` | `-m/--model` | LLM model identifier |
| `temperature` | `-t/--temperature` | Controls randomness in LLM output |
| `improve_mode` | `-i/--improve` | Enable improvement mode |
| `lite_mode` | `-l/--lite` | Enable lite generation mode |
| `clarify_mode` | `-c/--clarify` | Enable clarification mode |
| `self_heal_mode` | `-sh/--self-heal` | Enable self-healing mode |
| `azure_endpoint` | `-a/--azure` | Azure OpenAI endpoint URL |
| `use_custom_preprompts` | `--use-custom-preprompts` | Use custom prompts |
| `prompt_file` | `--prompt_file` | Path to prompt file |
| `skip_file_selection` | `-s/--skip-file-selection` | Skip file selection in improve mode |

Sources: [gpt_engineer/applications/cli/main.py:281-425](). [gpt_engineer/applications/cli/main.py:432-557]().

## 9. Testing and Development

The system includes automated testing for core components.

### 9.1 Test Infrastructure

Tests are organized to match the component structure:

- Agent tests: Verify agent behavior and workflow
- Steps tests: Test individual steps like code generation and improvement
- CLI tests: Test command-line interface functionality

### 9.2 Mock Components

For testing, the system uses mock implementations of key components:

```mermaid
classDiagram
    class MockAI {
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    class AI {
        +model_name: str
        +temperature: float
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
    }
    
    AI <|-- MockAI
```

Sources: [tests/core/default/test_steps.py:79-334](). [tests/applications/cli/test_cli_agent.py:19-154]().

## 10. Integration Points

### 10.1 LLM Provider Integration

The system integrates with multiple LLM providers through a unified interface:

```mermaid
flowchart TD
    A["AI Interface"] --> B{"Provider Selection"}
    
    B -->|"OpenAI"| C["ChatOpenAI"]
    B -->|"Azure"| D["AzureChatOpenAI"]
    B -->|"Anthropic"| E["ChatAnthropic"]
    B -->|"Clipboard"| F["ClipboardAI"]
    
    C --> G["Language Model"]
    D --> G
    E --> G
    F --> H["Manual Copy/Paste Interface"]
```

### 10.2 File System Integration

The system integrates with the local file system through the `DiskMemory` and `DiskExecutionEnv` classes:

```mermaid
flowchart TD
    A["CLI Interface"] --> B["DiskMemory"]
    B --> C["Local File System"]
    A --> D["DiskExecutionEnv"]
    D --> E["Local Process Execution"]
    D --> C
```

Sources: [gpt_engineer/core/ai.py:330-379](). [gpt_engineer/applications/cli/main.py:456-465]().

---

# Page: CLI and Agent System

# CLI and Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/base_agent.py](gpt_engineer/core/base_agent.py)
- [gpt_engineer/core/base_execution_env.py](gpt_engineer/core/base_execution_env.py)
- [gpt_engineer/core/base_memory.py](gpt_engineer/core/base_memory.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/core/preprompts_holder.py](gpt_engineer/core/preprompts_holder.py)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)

</details>



This document covers the command-line interface and agent system of gpt-engineer, which serves as the primary entry point and orchestration layer for code generation and improvement capabilities. The CLI processes user commands and configures the agent, while the agent system coordinates the AI interactions, file processing, and code execution.

For information about how the AI interface works specifically, see [AI Interface](#5.2).
For details about file processing and storage, see [File Processing System](#5.3) and [Memory and Storage](#5.5).

## Architecture Overview

The CLI and Agent System forms the core orchestration layer of gpt-engineer, connecting user input with the AI code generation capabilities. The system follows a well-defined workflow:

```mermaid
flowchart TB
    User(["User"])
    CLI["CLI (main.py)"]
    Agent["CliAgent"]
    AI["AI Interface"]
    Memory["DiskMemory"]
    ExecEnv["DiskExecutionEnv"]
    Files["FilesDict"]
    
    User -- "gpte &lt;project_dir&gt;" --> CLI
    User -- "gpte &lt;project_dir&gt; -i" --> CLI
    
    CLI -- "Initialize" --> Agent
    CLI -- "Load prompt" --> Memory
    
    Agent -- "Generate code" --> AI
    Agent -- "Store files" --> Memory
    Agent -- "Execute code" --> ExecEnv
    
    AI -- "Return code" --> Files
    ExecEnv -- "Run code" --> Files
    
    subgraph "Core Agent System"
        Agent
        Files
    end
    
    subgraph "Infrastructure"
        Memory
        ExecEnv
    end
```

Sources: [gpt_engineer/applications/cli/main.py:502-512](), [gpt_engineer/applications/cli/cli_agent.py:36-101]()

## Command Line Interface

The command line interface is the primary entry point for users interacting with gpt-engineer. It parses command-line arguments, configures the system, and orchestrates the code generation or improvement process.

### Command Structure

The CLI tool is built using Typer and provides two main commands:
- `gpte <project_path>` - Generate new code based on a prompt
- `gpte <project_path> -i` - Improve existing code based on a prompt

### Key Parameters

| Parameter | Flag | Description |
|-----------|------|-------------|
| Project Path | (positional) | Path to the project directory |
| Model | `-m`, `--model` | LLM model to use (default: gpt-4o) |
| Temperature | `-t`, `--temperature` | Controls randomness in output (default: 0.1) |
| Improve Mode | `-i`, `--improve` | Activates code improvement mode |
| Lite Mode | `-l`, `--lite` | Run generation with simplified prompt |
| Clarify Mode | `-c`, `--clarify` | Discuss specs with AI before implementation |
| Self-heal Mode | `-sh`, `--self-heal` | Fix failing code automatically |
| Azure Endpoint | `-a`, `--azure` | Endpoint for Azure OpenAI Service |

Sources: [gpt_engineer/applications/cli/main.py:281-380]()

### CLI Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "main.py"
    participant Agent as "CliAgent"
    participant AI
    participant Memory as "DiskMemory"
    participant FileSelector
    
    User->>CLI: gpte <project_dir> [options]
    CLI->>Memory: Load/archive logs
    CLI->>CLI: Configure AI (model, temperature)
    CLI->>CLI: Load prompt
    
    alt Improve Mode
        CLI->>FileSelector: ask_for_files()
        FileSelector-->>CLI: files_dict_before
        CLI->>Agent: improve(files_dict, prompt)
        Agent-->>CLI: modified files_dict
        CLI->>User: Show changes and confirm
    else Generate Mode
        CLI->>Agent: init(prompt)
        Agent-->>CLI: files_dict
    end
    
    CLI->>Memory: Stage/push files
    CLI->>User: Report token usage/cost
```

Sources: [gpt_engineer/applications/cli/main.py:382-557]()

## Agent System

The Agent System is responsible for orchestrating the code generation and improvement process. It follows the `BaseAgent` interface and has a concrete implementation in `CliAgent`.

### BaseAgent Interface

The `BaseAgent` abstract base class defines the interface for all agents:

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +init(prompt: Prompt) FilesDict
        +improve(files_dict: FilesDict, prompt: Prompt) FilesDict
    }
    
    class CliAgent {
        -memory: BaseMemory
        -execution_env: BaseExecutionEnv
        -ai: AI
        -code_gen_fn
        -improve_fn
        -process_code_fn
        -preprompts_holder: PrepromptsHolder
        +init(prompt: Prompt) FilesDict
        +improve(files_dict: FilesDict, prompt: Prompt) FilesDict
    }
    
    BaseAgent <|-- CliAgent
```

Sources: [gpt_engineer/core/base_agent.py:16-31](), [gpt_engineer/applications/cli/cli_agent.py:36-101]()

### CliAgent Implementation

The `CliAgent` class is the primary implementation of the `BaseAgent` interface used by the CLI. It coordinates:

1. Code generation through the configured `code_gen_fn`
2. Entrypoint generation
3. Code execution through the configured `process_code_fn`
4. Code improvement through the configured `improve_fn`

#### Initialization

The agent can be created with a default configuration using the factory method `with_default_config`:

```python
agent = CliAgent.with_default_config(
    memory=memory,
    execution_env=execution_env,
    ai=ai,
    code_gen_fn=code_gen_fn,
    improve_fn=improve_fn,
    process_code_fn=execution_fn,
    preprompts_holder=preprompts_holder,
)
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:102-150](), [gpt_engineer/applications/cli/main.py:504-512]()

## Code Generation Process

The code generation process is orchestrated by the `CliAgent.init()` method, which follows these steps:

```mermaid
flowchart TB
    Start["init(prompt)"]
    GenCode["code_gen_fn(ai, prompt, memory, preprompts_holder)"]
    GenEntry["gen_entrypoint(ai, prompt, files_dict, memory, preprompts_holder)"]
    CombineDicts["Combine files_dict and entrypoint"]
    ProcessCode["process_code_fn(ai, execution_env, files_dict)"]
    End["Return files_dict"]
    
    Start --> GenCode
    GenCode --> GenEntry
    GenEntry --> CombineDicts
    CombineDicts --> ProcessCode
    ProcessCode --> End
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:152-183](), [gpt_engineer/core/default/steps.py:121-151]()

### Standard Code Generation

The standard code generation function (`gen_code`) follows these steps:

1. Set up system prompt using preprompts
2. Start AI conversation with the prompt
3. Extract code from AI response
4. Convert chat to files dictionary
5. Log the generated code

### Custom Generation Options

The CLI provides alternative code generation options:

1. **Lite Mode** (`lite_gen`): Simplified prompt with just file format instructions
2. **Clarify Mode** (`clarified_gen`): Interactive clarification with the user before code generation 
3. **Self-Heal Mode** (`self_heal`): Attempts to automatically fix failing code

Sources: [gpt_engineer/tools/custom_steps.py:40-233]()

## Code Improvement Process

The code improvement process is handled by the `CliAgent.improve()` method:

```mermaid
sequenceDiagram
    participant User
    participant Agent as "CliAgent"
    participant AI
    participant ImproveFn as "improve_fn"
    participant Steps as "salvage_correct_hunks"
    
    User->>Agent: improve(files_dict, prompt)
    Agent->>ImproveFn: improve_fn(ai, prompt, files_dict, memory, preprompts_holder)
    ImproveFn->>AI: ai.next(messages, step_name)
    AI-->>ImproveFn: AI response with diffs
    ImproveFn->>Steps: salvage_correct_hunks(messages, files_dict, memory)
    Steps->>Steps: parse_diffs(ai_response)
    Steps->>Steps: validate_and_correct(diffs)
    Steps->>Steps: apply_diffs(diffs, files_dict)
    Steps-->>ImproveFn: updated files_dict
    
    loop If errors exist
        ImproveFn->>AI: Request correction for problematic diffs
        AI-->>ImproveFn: Corrected diffs
        ImproveFn->>Steps: salvage_correct_hunks(messages, files_dict, memory)
        Steps-->>ImproveFn: updated files_dict
    end
    
    ImproveFn-->>Agent: Return improved files_dict
    Agent-->>User: Return files_dict
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:185-232](), [gpt_engineer/core/default/steps.py:271-398]()

## Code Execution

The execution phase is handled by the `execute_entrypoint` function, which:

1. Verifies that an entrypoint file exists
2. Prompts the user for permission to execute the code
3. Uploads the files to the execution environment
4. Runs the command in the entrypoint file
5. Returns the potentially modified files dictionary

```mermaid
flowchart TB
    Exec["execute_entrypoint"]
    CheckFile["Check if ENTRYPOINT_FILE exists"]
    PromptUser["Prompt user for permission"]
    Upload["Upload files to execution environment"]
    RunCommand["Run entrypoint command"]
    Return["Return files_dict"]
    
    Exec --> CheckFile
    CheckFile -->|Success| PromptUser
    CheckFile -->|Failure| Error["Raise FileNotFoundError"]
    PromptUser -->|Yes| Upload
    PromptUser -->|No| Abort["Abort execution"]
    Upload --> RunCommand
    RunCommand --> Return
    Abort --> Return
```

Sources: [gpt_engineer/core/default/steps.py:205-268]()

## Components Interaction

The CLI and Agent System interact with several key components:

### Dependencies and Dependencies Injection

```mermaid
classDiagram
    class CliAgent {
        -memory: BaseMemory
        -execution_env: BaseExecutionEnv
        -ai: AI
        -code_gen_fn
        -improve_fn
        -process_code_fn
        -preprompts_holder: PrepromptsHolder
    }
    
    class BaseMemory {
        <<interface>>
        +__getitem__(key)
        +__setitem__(key, val)
        +log(key, val)
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key)
        +__setitem__(key, val)
        +log(key, val)
    }
    
    class BaseExecutionEnv {
        <<interface>>
        +run(command, timeout)
        +popen(command)
        +upload(files)
        +download()
    }
    
    class DiskExecutionEnv {
        +run(command, timeout)
        +popen(command)
        +upload(files)
        +download()
    }
    
    class AI {
        +model_name
        +temperature
        +start(system, user, step_name)
        +next(messages, prompt, step_name)
    }
    
    class PrepromptsHolder {
        +preprompts_path
        +get_preprompts()
    }
    
    CliAgent --> BaseMemory
    CliAgent --> BaseExecutionEnv
    CliAgent --> AI
    CliAgent --> PrepromptsHolder
    
    BaseMemory <|.. DiskMemory
    BaseExecutionEnv <|.. DiskExecutionEnv
```

Sources: [gpt_engineer/applications/cli/cli_agent.py:83-101](), [gpt_engineer/core/base_memory.py:13-15](), [gpt_engineer/core/base_execution_env.py:8-42](), [gpt_engineer/core/preprompts_holder.py:7-29]()

## Configuration and Customization

The CLI and Agent System are designed for customization through several mechanisms:

### Custom Steps

The system supports custom implementations of key functions:
- `code_gen_fn`: Controls how code is generated
- `improve_fn`: Controls how code is improved
- `process_code_fn`: Controls code execution and processing

### Preprompts

The system uses a `PrepromptsHolder` to manage template prompts used in various stages of the process. These can be customized by providing a custom directory with modified templates.

```mermaid
flowchart LR
    CLI["CLI"]
    Agent["CliAgent"]
    Preprompts["PrepromptsHolder"]
    Files["File System"]
    
    CLI -- "Create with custom path" --> Preprompts
    Preprompts -- "Read files from" --> Files
    Agent -- "Use templates from" --> Preprompts
```

Sources: [gpt_engineer/applications/cli/main.py:173-200](), [gpt_engineer/core/preprompts_holder.py:7-29]()

## Error Handling and Logging

The system includes comprehensive error handling and logging:

1. Logs are archived at the start of each run
2. Each step logs its messages to dedicated log files
3. Error handling in the improvement process captures and reports issues
4. Debug mode enables Python's post-mortem debugger
5. Verbose mode enables detailed logging

Sources: [gpt_engineer/applications/cli/main.py:431-448](), [gpt_engineer/core/default/steps.py:376-397]()

## Key Files and Their Functions

| File | Description |
|------|-------------|
| `applications/cli/main.py` | CLI entry point, argument parsing, process orchestration |
| `applications/cli/cli_agent.py` | Primary agent implementation for CLI tool |
| `core/default/steps.py` | Standard steps for code generation and improvement |
| `tools/custom_steps.py` | Alternative generation and improvement strategies |
| `core/base_agent.py` | Abstract base class for agents |
| `core/base_execution_env.py` | Interface for code execution environments |
| `core/base_memory.py` | Interface for data storage components |

---

# Page: AI Interface

# AI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/core/ai.py](gpt_engineer/core/ai.py)
- [gpt_engineer/core/token_usage.py](gpt_engineer/core/token_usage.py)
- [tests/ai_cache.json](tests/ai_cache.json)
- [tests/applications/cli/test_main.py](tests/applications/cli/test_main.py)

</details>



This page documents the AI interface component of gpt-engineer, which serves as the primary intermediary between the gpt-engineer system and various large language model (LLM) providers. The AI interface manages communication with LLMs, handles message formatting, tracks token usage, and implements resilience strategies like backoff and retry logic.

For information about the Agent system that uses this interface, see [CLI and Agent System](#5.1). For details on file processing that happens after AI responses are received, see [File Processing System](#5.3).

## Architecture Overview

The AI interface sits at a critical junction in the gpt-engineer architecture, connecting the agent system with external language model providers. It abstracts away the complexities of different LLM APIs, providing a consistent interface for the rest of the system.

```mermaid
flowchart TB
    Agent[["BaseAgent"]] -->|Uses| AI["AI Interface"]
    AI -->|Communicates with| LLM["LLM Providers"]
    LLM -->|Includes| OpenAI["OpenAI"]
    LLM -->|Includes| Azure["Azure OpenAI"]
    LLM -->|Includes| Anthropic["Anthropic (Claude)"]
    LLM -->|Includes| Local["Open LLMs"]
    
    AI -->|Tracks| TokenUsage["TokenUsageLog"]
    
    Agent -->|Receives| FilesDict["FilesDict"]
    
    subgraph "AI Interface Responsibilities"
        Conversation["Conversation Management"]
        Tokens["Token Tracking"]
        Resilience["Error Handling & Retries"]
        Serialization["Message Serialization"]
    end
    
    AI --- Conversation
    AI --- Tokens
    AI --- Resilience
    AI --- Serialization
```

Sources: [gpt_engineer/core/ai.py:16-438]()

## Core Components

### AI Class

The `AI` class is the central component of the AI interface, providing methods to manage conversations with language models. It handles message formatting, token tracking, and implements resilience patterns.

```mermaid
classDiagram
    class AI {
        +model_name: str
        +temperature: float
        +azure_endpoint: str
        +streaming: bool
        +vision: bool
        +llm: BaseChatModel
        +token_usage_log: TokenUsageLog
        +start(system, user, step_name) List[Message]
        +next(messages, prompt, step_name) List[Message]
        +backoff_inference(messages) Any
        +serialize_messages(messages) str
        +deserialize_messages(jsondictstr) List[Message]
        -_create_chat_model() BaseChatModel
        -_extract_content(content) str
        -_collapse_text_messages(messages) List[Message]
    }
    
    class TokenUsageLog {
        +model_name: str
        -_cumulative_prompt_tokens: int
        -_cumulative_completion_tokens: int
        -_cumulative_total_tokens: int
        -_log: List[TokenUsage]
        -_tokenizer: Tokenizer
        +update_log(messages, answer, step_name) None
        +log() List[TokenUsage]
        +format_log() str
        +is_openai_model() bool
        +total_tokens() int
        +usage_cost() float|None
    }
    
    class Message {
        <<union>>
        AIMessage
        HumanMessage
        SystemMessage
    }
    
    AI --> TokenUsageLog : contains
    AI ..> Message : uses
```

Sources: [gpt_engineer/core/ai.py:50-379](), [gpt_engineer/core/token_usage.py:180-297]()

### Initialization Options

When initializing the `AI` class, several configuration options are available to customize its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name` | str | "gpt-4-turbo" | Name of the language model to use |
| `temperature` | float | 0.1 | Temperature setting for model output randomness |
| `azure_endpoint` | str | None | Endpoint URL for Azure-hosted models |
| `streaming` | bool | True | Whether to use streaming for model responses |
| `vision` | bool | (auto) | Whether the model supports vision capabilities |

The `vision` parameter is automatically determined based on the model name, enabling support for multimodal inputs when available.

Sources: [gpt_engineer/core/ai.py:88-116]()

## Conversation Management

The AI interface provides two primary methods for managing conversations with language models:

1. `start()` - Begins a new conversation with system and user messages
2. `next()` - Advances an existing conversation by sending the message history and a new prompt

### Conversation Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant AI as "AI Interface"
    participant LLM as "Language Model"
    participant TokenLog as "TokenUsageLog"
    
    %% Starting a conversation
    Agent->>AI: start(system, user, step_name)
    AI->>AI: Create initial messages
    AI->>AI: next(messages, step_name)
    
    %% Next message flow
    Agent->>AI: next(messages, prompt, step_name)
    Note over AI: Append prompt if provided
    AI->>AI: _collapse_text_messages()
    AI->>AI: backoff_inference()
    AI->>LLM: invoke(messages)
    LLM-->>AI: response
    AI->>TokenLog: update_log(messages, response, step_name)
    AI->>Agent: Return updated messages
```

Sources: [gpt_engineer/core/ai.py:120-251]()

### Message Collapsing

For efficiency, the AI interface includes a message collapsing mechanism that combines consecutive messages of the same type. This helps reduce token usage and keeps conversations within context limits:

```python
def _collapse_text_messages(self, messages: List[Message]):
    # Combine consecutive messages of the same type
    # Example: multiple HumanMessage objects are combined into one
```

This method is automatically applied in the `next()` method for non-vision models.

Sources: [gpt_engineer/core/ai.py:165-204]()

## LLM Provider Support

The AI interface supports multiple LLM providers through a unified interface. The appropriate provider is selected based on the model name and configuration:

```mermaid
flowchart TD
    Start["_create_chat_model()"] --> AzureCheck{"azure_endpoint\nprovided?"}
    AzureCheck -->|Yes| Azure["Create AzureChatOpenAI"]
    AzureCheck -->|No| ClaudeCheck{"'claude' in\nmodel_name?"}
    
    ClaudeCheck -->|Yes| Claude["Create ChatAnthropic"]
    ClaudeCheck -->|No| VisionCheck{"vision\nenabled?"}
    
    VisionCheck -->|Yes| OpenAIVision["Create ChatOpenAI\nwith vision settings"]
    VisionCheck -->|No| OpenAI["Create standard\nChatOpenAI"]
    
    Azure --> Return["Return BaseChatModel"]
    Claude --> Return
    OpenAIVision --> Return
    OpenAI --> Return
```

Sources: [gpt_engineer/core/ai.py:330-379]()

### Provider Configuration

Each provider has specific configuration options:

| Provider | Class | Key Configuration |
|----------|-------|-------------------|
| OpenAI | `ChatOpenAI` | model, temperature, streaming |
| Azure OpenAI | `AzureChatOpenAI` | azure_endpoint, deployment_name, api_version |
| Anthropic | `ChatAnthropic` | model, temperature, max_tokens_to_sample |
| Vision-enabled | `ChatOpenAI` | model, temperature, max_tokens |

Sources: [gpt_engineer/core/ai.py:330-379]()

## Error Handling and Resilience

The AI interface implements resilience patterns to handle common issues when communicating with LLM providers, particularly rate limiting.

### Backoff Strategy

The `backoff_inference` method uses an exponential backoff strategy to handle rate limit errors from the OpenAI API:

```python
@backoff.on_exception(backoff.expo, openai.RateLimitError, max_tries=7, max_time=45)
def backoff_inference(self, messages):
    return self.llm.invoke(messages)
```

This approach:
- Retries failed requests with exponentially increasing wait times
- Attempts up to 7 retries
- Stops retrying after 45 seconds

Sources: [gpt_engineer/core/ai.py:253-287]()

## Token Usage Tracking

The AI interface incorporates detailed token usage tracking through the `TokenUsageLog` class, which:

1. Counts tokens used in both prompts and completions
2. Tracks cumulative token usage across multiple steps
3. Estimates API usage costs for OpenAI models
4. Handles special token counting for multimodal content (images)

```mermaid
classDiagram
    class TokenUsageLog {
        +model_name: str
        -_cumulative_prompt_tokens: int
        -_cumulative_completion_tokens: int
        -_cumulative_total_tokens: int
        -_log: List[TokenUsage]
        -_tokenizer: Tokenizer
        +update_log(messages, answer, step_name) None
        +log() List[TokenUsage]
        +format_log() str
        +is_openai_model() bool
        +total_tokens() int
        +usage_cost() float|None
    }
    
    class TokenUsage {
        +step_name: str
        +in_step_prompt_tokens: int
        +in_step_completion_tokens: int
        +in_step_total_tokens: int
        +total_prompt_tokens: int
        +total_completion_tokens: int
        +total_tokens: int
    }
    
    class Tokenizer {
        +model_name: str
        -_tiktoken_tokenizer
        +num_tokens(txt) int
        +num_tokens_for_base64_image(image_base64, detail) int
        +num_tokens_from_messages(messages) int
    }
    
    TokenUsageLog --> "many" TokenUsage : creates
    TokenUsageLog --> Tokenizer : uses
```

Sources: [gpt_engineer/core/token_usage.py:31-297]()

### Image Token Counting

For vision-enabled models, the `Tokenizer` class includes special handling for image token counting, following OpenAI's guidelines for image token calculation:

```python
def num_tokens_for_base64_image(self, image_base64: str, detail: str = "high") -> int:
    # Calculate tokens based on image size and detail level
    # Uses OpenAI's scaling rules for image tokens
```

This enables accurate token usage tracking and cost estimation for multimodal conversations.

Sources: [gpt_engineer/core/token_usage.py:96-140]()

## Message Serialization

The AI interface provides static methods for serializing and deserializing message chains, which is useful for caching, logging, and debugging:

```python
@staticmethod
def serialize_messages(messages: List[Message]) -> str:
    """Serialize messages to JSON string"""
    return json.dumps(messages_to_dict(messages))

@staticmethod
def deserialize_messages(jsondictstr: str) -> List[Message]:
    """Deserialize JSON string to messages"""
    data = json.loads(jsondictstr)
    # Handle validation and conversion
    return list(messages_from_dict(prevalidated_data))
```

Sources: [gpt_engineer/core/ai.py:290-328]()

## ClipboardAI for Offline Development

For development or situations where direct API access is unavailable, the `ClipboardAI` class provides an alternative implementation that:

1. Copies prompts to the clipboard
2. Writes them to a file
3. Allows manual input of responses

This facilitates testing without API costs and enables offline development workflows.

Sources: [gpt_engineer/core/ai.py:386-437]()

## Integration with Agent System

The AI interface is typically used by agent classes to handle code generation and improvement workflows:

```mermaid
sequenceDiagram
    participant User
    participant CliAgent
    participant AI
    participant LLM
    
    User->>CliAgent: init(prompt)
    CliAgent->>AI: start(system_message, prompt, "init")
    AI->>LLM: Generate code
    LLM-->>AI: Return response
    AI-->>CliAgent: Return messages
    
    User->>CliAgent: improve(files_dict, prompt)
    CliAgent->>AI: next(messages, prompt, "improve")
    AI->>LLM: Generate improvements
    LLM-->>AI: Return response
    AI-->>CliAgent: Return messages
```

Sources: [gpt_engineer/core/ai.py:120-251](), [tests/applications/cli/test_main.py:78-177]()

## Common Usage Patterns

When working with the AI interface, there are several common patterns:

1. **Conversation Initiation**:
   ```python
   messages = ai.start(system_prompt, user_prompt, step_name="init")
   ```

2. **Conversation Continuation**:
   ```python
   messages = ai.next(messages, follow_up_prompt, step_name="clarify")
   ```

3. **Response Extraction**:
   ```python
   ai_response = messages[-1].content  # Get the last message content
   ```

4. **Token Usage Reporting**:
   ```python
   usage_log = ai.token_usage_log.format_log()
   total_cost = ai.token_usage_log.usage_cost()
   ```

These patterns form the foundation for most interactions with the AI interface throughout the codebase.

## Performance Considerations

When using the AI interface, consider these performance factors:

1. **Token Efficiency**: Message collapsing and careful prompt design are important for reducing token usage
2. **Rate Limiting**: The backoff strategy helps with rate limits, but high-volume usage may still require additional handling
3. **Streaming**: Streaming responses improve perceived performance by showing partial results while the model generates the complete response
4. **Model Selection**: Different models have different performance characteristics and token costs

By understanding these considerations, you can optimize your use of the AI interface for both cost and performance.

---

# Page: File Processing System

# File Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Acknowledgements.md](Acknowledgements.md)
- [gpt_engineer/core/chat_to_files.py](gpt_engineer/core/chat_to_files.py)
- [gpt_engineer/core/diff.py](gpt_engineer/core/diff.py)
- [gpt_engineer/core/files_dict.py](gpt_engineer/core/files_dict.py)
- [gpt_engineer/core/version_manager.py](gpt_engineer/core/version_manager.py)
- [gpt_engineer/preprompts/file_format_diff](gpt_engineer/preprompts/file_format_diff)
- [gpt_engineer/preprompts/improve](gpt_engineer/preprompts/improve)
- [tests/core/improve_function_test_cases/create_two_new_files_chat](tests/core/improve_function_test_cases/create_two_new_files_chat)
- [tests/core/improve_function_test_cases/create_two_new_files_code](tests/core/improve_function_test_cases/create_two_new_files_code)
- [tests/core/improve_function_test_cases/theo_case_chat](tests/core/improve_function_test_cases/theo_case_chat)
- [tests/core/improve_function_test_cases/theo_case_code](tests/core/improve_function_test_cases/theo_case_code)
- [tests/core/improve_function_test_cases/zbf_yml_missing_chat](tests/core/improve_function_test_cases/zbf_yml_missing_chat)
- [tests/core/improve_function_test_cases/zbf_yml_missing_code](tests/core/improve_function_test_cases/zbf_yml_missing_code)
- [tests/core/test_chat_to_files.py](tests/core/test_chat_to_files.py)
- [tests/core/test_salvage_correct_hunks.py](tests/core/test_salvage_correct_hunks.py)

</details>



## Purpose and Scope

The File Processing System in gpt-engineer handles the parsing, transformation, and management of code files during the AI-assisted code generation and improvement process. It provides infrastructure for extracting code from AI-generated content, managing file collections, applying changes through diffs, and ensuring these changes are valid and can be correctly applied to existing code.

This documentation focuses on the core components that handle file operations, particularly the file representation system (`FilesDict`) and the diff processing system (`chat_to_files`, `parse_diffs`, `apply_diffs`). For information about how files are stored on disk, see [Memory and Storage](#5.5). For details on how the execution environment runs the code in these files, see [Execution Environment](#5.4).

## System Architecture

The File Processing System consists of several interconnected components that work together to manage code files throughout the gpt-engineer workflow:

```mermaid
flowchart TD
    A["AI Generated Content"] -->|"chat_to_files_dict()"| B["FilesDict"]
    A -->|"parse_diffs()"| C["Dict[filename, Diff]"]
    
    C -->|"validate_and_correct()"| D["Validated Diffs"]
    B -->|Input to| E["apply_diffs()"]
    D -->|Input to| E
    E -->|Output| F["Updated FilesDict"]
    
    G["file_to_lines_dict()"] -->|Supports| C
    G -->|Supports| E
    
    H["Original Code Files"] -->|Input to| G
    
    B -.->|"Stored in"| I["DiskMemory"]
    F -.->|"Stored in"| I
    F -.->|"Executed in"| J["DiskExecutionEnv"]
```

Sources: [gpt_engineer/core/chat_to_files.py:1-22](), [gpt_engineer/core/files_dict.py:1-11]()

## Key Components

### FilesDict

`FilesDict` is a dictionary-based container for managing code files. It extends Python's standard dictionary to enforce type checking on keys (file paths) and values (file contents), and provides methods for formatting its contents for chat-based interaction and logging.

```mermaid
classDiagram
    class FilesDict {
        +__setitem__(key, value)
        +to_chat()
        +to_log()
    }
    FilesDict --|> dict
    
    class file_to_lines_dict {
        <<function>>
        +file_to_lines_dict(file_content) OrderedDict
    }
    
    file_to_lines_dict ..> FilesDict : supports
```

FilesDict serves as the primary data structure for holding code throughout the system, providing:

1. Type checking to ensure keys are strings or Path objects and values are strings
2. Formatting methods for displaying file contents in chat messages or logs
3. A standardized interface that other system components can rely on

The `file_to_lines_dict()` utility function converts a file's string content into a dictionary where line numbers are keys and line contents are values, which is useful for diff processing.

Sources: [gpt_engineer/core/files_dict.py:11-115]()

### Diff Processing

The diff processing components handle the parsing and application of changes to files in a way that mirrors Git's unified diff format:

```mermaid
classDiagram
    class Diff {
        +filename_pre: str
        +filename_post: str
        +hunks: List[Hunk]
        +is_new_file()
        +diff_to_string()
        +validate_and_correct(lines_dict)
    }
    
    class Hunk {
        +start_line_pre_edit: int
        +hunk_len_pre_edit: int
        +start_line_post_edit: int
        +hunk_len_post_edit: int
        +lines: List[Tuple]
        +category_counts: Dict
        +is_new_file: bool
        +add_lines(new_lines)
        +hunk_to_string()
        +validate_and_correct(lines_dict, problems)
    }
    
    class parse_diffs {
        <<function>>
        +parse_diffs(diff_string) Dict[str, Diff]
    }
    
    class parse_diff_block {
        <<function>>
        +parse_diff_block(diff_block) Dict[str, Diff]
    }
    
    class parse_hunk_header {
        <<function>>
        +parse_hunk_header(header_line) Tuple[int, int, int, int]
    }
    
    class is_similar {
        <<function>>
        +is_similar(str1, str2, similarity_threshold) bool
    }
    
    class count_ratio {
        <<function>>
        +count_ratio(str1, str2) float
    }
    
    Diff *-- Hunk
    parse_diffs ..> parse_diff_block : uses
    parse_diff_block ..> parse_hunk_header : uses
    Hunk ..> is_similar : uses for validation
    is_similar ..> count_ratio : uses
```

#### Key Constants

- `ADD`: Marks a line as being added in a diff
- `REMOVE`: Marks a line as being removed in a diff
- `RETAIN`: Marks a line as being unchanged in a diff

#### The Diff and Hunk classes

- `Diff`: Represents a complete set of changes to a file
- `Hunk`: Represents a contiguous block of changes within a file

This system enables gpt-engineer to handle code improvements by representing changes in a standard format that can be validated against the original code and applied reliably.

Sources: [gpt_engineer/core/diff.py:1-33](), [gpt_engineer/core/diff.py:34-420]()

### Chat to Files Processing

The chat processing functions convert AI-generated content into usable code files and diffs:

```mermaid
flowchart TD
    A["chat_to_files_dict(chat)"] -->|"Extract file paths \nand code blocks"| B["FilesDict"]
    C["parse_diffs(diff_string)"] -->|"Extract diff blocks"| D["Dict[filename, Diff]"]
    D -->|"validate_and_correct()"| E["Validated Diffs"]
    E -->|"apply_diffs(diffs, files)"| F["Updated FilesDict"]
```

#### Chat To Files Dict Function

The `chat_to_files_dict` function extracts code blocks from chat content, using regex to identify file paths and associated code blocks, cleaning them and organizing them into a FilesDict.

#### Diff Parsing and Application

- `parse_diffs`: Extracts diff blocks from chat content using regex, then parses each block into Diff objects
- `parse_diff_block`: Parses an individual diff block, identifying file names and hunk details
- `parse_hunk_header`: Extracts line numbers and lengths from a hunk header
- `apply_diffs`: Takes a dictionary of Diff objects and a FilesDict, and applies the changes to create an updated FilesDict

These functions enable gpt-engineer to translate between AI-generated text (in chat format) and structured code files that can be executed, stored, and modified.

Sources: [gpt_engineer/core/chat_to_files.py:37-66](), [gpt_engineer/core/chat_to_files.py:123-161](), [gpt_engineer/core/chat_to_files.py:164-218](), [gpt_engineer/core/chat_to_files.py:69-120]()

## File Processing Workflows

### Converting Chat to Files

This workflow extracts file paths and code blocks from AI-generated chat messages:

```mermaid
sequenceDiagram
    participant AI as "AI Interface"
    participant Chat as "Chat Message"
    participant Processor as "chat_to_files_dict()"
    participant Files as "FilesDict"
    
    AI->>Chat: Generate response with code blocks
    Chat->>Processor: Pass chat text
    Processor->>Processor: Parse using regex
    Note over Processor: Regex: r"(\S+)\n\s*```[^\n]*\n(.+?)```"
    Processor->>Processor: Clean file paths
    Processor->>Processor: Extract code content
    Processor->>Files: Create FilesDict with extracted files
    Files-->>AI: Return populated FilesDict
```

The chat to files process uses a regex pattern to identify file paths followed by code blocks delimited with triple backticks. It cleans the file paths to ensure they are valid and standardized, then creates a FilesDict with the extracted information.

Sources: [gpt_engineer/core/chat_to_files.py:37-66]()

### Parsing and Applying Diffs

This workflow processes chat content containing git-style diffs and applies them to existing code files:

```mermaid
sequenceDiagram
    participant Chat as "Chat Message"
    participant Parser as "parse_diffs()"
    participant Validator as "validate_and_correct()"
    participant Applier as "apply_diffs()"
    participant Original as "Original FilesDict"
    participant Updated as "Updated FilesDict"
    
    Chat->>Parser: Pass chat with diff blocks
    Parser->>Parser: Extract diff blocks with regex
    Note over Parser: Regex for diff blocks
    
    loop For each diff block
        Parser->>Parser: parse_diff_block()
        Parser->>Parser: Extract filenames & hunks
    end
    
    Parser->>Validator: Pass Diff objects
    Validator->>Validator: Validate against original files
    Validator->>Validator: Fix line numbers & hunks
    Validator-->>Parser: Return validated Diffs
    
    Parser-->>Applier: Pass validated Diffs
    Original-->>Applier: Pass original FilesDict
    
    Applier->>Applier: Process each Diff
    Note over Applier: Handle new files vs. modifications
    Applier->>Applier: Apply line changes
    
    Applier->>Updated: Create updated FilesDict
    Updated-->>Chat: Return updated files
```

This process enables the "improve" mode in gpt-engineer, allowing the AI to suggest specific changes to code through a standardized diff format similar to Git's, rather than regenerating the entire codebase.

Sources: [gpt_engineer/core/chat_to_files.py:123-161](), [gpt_engineer/core/chat_to_files.py:69-120](), [gpt_engineer/core/diff.py:339-378]()

## Validation and Correction

A critical component of the file processing system is the validation and correction of diffs to ensure they can be applied correctly:

```mermaid
flowchart TD
    A["Diff.validate_and_correct()"] -->|"For each hunk"| B["Hunk.validate_and_correct()"]
    
    B -->|"Step 1"| C["check_start_line()"]
    C -->|"If not found"| D["find_start_line()"]
    
    B -->|"Step 2"| E["validate_lines()"]
    
    E -->|"For each line"| F{Is line type \nvalid?}
    F -->|"No"| G["Handle mismatch"]
    G -->|"Option 1"| H["Add missing line"]
    G -->|"Option 2"| I["Remove invalid line"]
    G -->|"Option 3"| J["Report error"]
    
    F -->|"Yes"| K["Continue validation"]
    
    B -->|"Final step"| L["Update hunk metrics"]
```

The validation process:

1. Checks if the starting line of each hunk exists in the original file
2. If not found, attempts to find the correct starting point
3. Validates each line against the original file using string similarity functions
4. Handles mismatches by:
   - Adding missing lines from the original file
   - Removing invalid lines from the diff
   - Converting comments to ADD lines
   - Reporting errors for unresolvable issues
5. Updates the hunk metrics (line numbers and lengths)

This robust validation system allows gpt-engineer to handle imperfect diffs generated by AI models, correcting common issues while preserving the intended changes.

Sources: [gpt_engineer/core/diff.py:288-309](), [gpt_engineer/core/diff.py:122-198](), [gpt_engineer/core/diff.py:200-286]()

## String Similarity Functions

To support diff validation, the system includes functions for comparing strings for similarity:

```mermaid
flowchart TD
    A["is_similar(str1, str2, similarity_threshold)"] -->|"Uses"| B["count_ratio(str1, str2)"]
    
    B -->|"Step 1"| C["Remove spaces and convert to lowercase"]
    C -->|"Step 2"| D["Create Counter objects"]
    D -->|"Step 3"| E["Calculate intersection"]
    E -->|"Step 4"| F["Divide by longer length"]
    F -->|"Returns"| G["Similarity ratio"]
    
    A -->|"Compare ratio to threshold"| H["Return boolean similarity result"]
```

The string similarity functions:
- `is_similar`: Determines if two strings are similar based on a threshold
- `count_ratio`: Calculates the ratio of common characters to the longer string length

These functions allow the diff validation system to be robust against minor formatting differences, whitespace changes, and other non-functional variations.

Sources: [gpt_engineer/core/diff.py:381-398](), [gpt_engineer/core/diff.py:401-419]()

## Integration with Improvement Workflow

The File Processing System plays a crucial role in gpt-engineer's code improvement workflow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Tool"
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant Files as "File Processing System"
    participant Memory as "DiskMemory"
    
    User->>CLI: gpte <project_dir> -i
    CLI->>Agent: improve(files_dict, prompt)
    Agent->>Memory: Load existing code
    Memory->>Agent: Return FilesDict
    Agent->>AI: Send code with improvement prompt
    AI->>AI: Generate improvements as diffs
    AI->>Files: Parse diffs from chat
    Files->>Files: Validate and correct diffs
    Files->>Files: Apply diffs to original files
    Files->>Agent: Return updated FilesDict
    Agent->>Memory: Store improved code
    Agent->>CLI: Return improved files
    CLI->>User: Display results
```

The improvement workflow leverages several file format prompts to guide the AI in generating proper diffs:

1. The `improve` prompt instructs the AI to make changes using unified git diff syntax
2. The `file_format_diff` prompt provides detailed examples and rules for generating valid diffs

Sources: [gpt_engineer/preprompts/improve:1-15](), [gpt_engineer/preprompts/file_format_diff:1-42]()

## Common Usage Patterns

The File Processing System is typically used in the following ways:

### In Code Generation Mode

```mermaid
flowchart TD
    A["AI generates code"] -->|"chat_to_files_dict()"| B["FilesDict"]
    B -->|"Store in"| C["DiskMemory"]
    B -->|"Execute in"| D["DiskExecutionEnv"]
```

### In Code Improvement Mode

```mermaid
flowchart TD
    A["AI suggests changes"] -->|"parse_diffs()"| B["Dict of Diffs"]
    C["Original FilesDict"] -->|"apply_diffs()"| D["Updated FilesDict"]
    B -->|"apply_diffs()"| D
    D -->|"Store in"| E["DiskMemory"]
    D -->|"Execute in"| F["DiskExecutionEnv"]
```

These patterns show how the File Processing System serves as the bridge between AI-generated content and executable code files that can be managed, stored, and run within the larger gpt-engineer system.

Sources: [gpt_engineer/core/chat_to_files.py:1-22]()

## Testing and Validation

The File Processing System includes comprehensive test coverage to ensure robustness:

| Test Category | Purpose | Key Test Files |
|--------------|---------|----------------|
| Basic Parsing | Test extraction of code from chat | `test_chat_to_files.py` |
| Diff Parsing | Test parsing of diff format | `test_chat_to_files.py` |
| Diff Application | Test applying diffs to files | `test_chat_to_files.py` |
| Validation & Correction | Test fixing problematic diffs | `test_salvage_correct_hunks.py` |
| String Similarity | Test similarity functions | `test_chat_to_files.py` |

The test suite uses a variety of test cases, including complex diffs, new files, and problematic diffs that require correction, to ensure the system can handle real-world scenarios.

Sources: [tests/core/test_chat_to_files.py:1-371](), [tests/core/test_salvage_correct_hunks.py:1-119]()

---

# Page: Execution Environment

# Execution Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/core/base_agent.py](gpt_engineer/core/base_agent.py)
- [gpt_engineer/core/base_execution_env.py](gpt_engineer/core/base_execution_env.py)
- [gpt_engineer/core/base_memory.py](gpt_engineer/core/base_memory.py)
- [gpt_engineer/core/default/disk_execution_env.py](gpt_engineer/core/default/disk_execution_env.py)
- [gpt_engineer/core/default/disk_memory.py](gpt_engineer/core/default/disk_memory.py)
- [gpt_engineer/core/default/file_store.py](gpt_engineer/core/default/file_store.py)
- [gpt_engineer/core/default/simple_agent.py](gpt_engineer/core/default/simple_agent.py)
- [gpt_engineer/core/preprompts_holder.py](gpt_engineer/core/preprompts_holder.py)

</details>



The Execution Environment is a core subsystem in gpt-engineer that provides a standardized interface for running generated code. It abstracts the details of where and how code executes, offering a consistent API for uploading code, running commands, and downloading results. This allows agents to operate on code without worrying about the underlying execution infrastructure.

For information about how code files are stored and managed, see [Memory and Storage](#5.5).

## Architecture Overview

The Execution Environment system follows a clean interface-implementation pattern, allowing for multiple implementations while maintaining a consistent API.

```mermaid
classDiagram
    class "BaseExecutionEnv" {
        <<abstract>>
        +run(command, timeout) tuple
        +popen(command) Popen
        +upload(files) BaseExecutionEnv
        +download() FilesDict
    }
    
    class "DiskExecutionEnv" {
        -files: FileStore
        +run(command, timeout) tuple
        +popen(command) Popen
        +upload(files) DiskExecutionEnv
        +download() FilesDict
    }
    
    class "FileStore" {
        -working_dir: Path
        -id: str
        +push(files) FileStore
        +pull() FilesDict
        +linting(files) FilesDict
    }
    
    class "Agent" {
        -execution_env: BaseExecutionEnv
        +run_code()
    }
    
    BaseExecutionEnv <|-- DiskExecutionEnv
    DiskExecutionEnv --> FileStore : uses
    Agent --> BaseExecutionEnv : uses
```

Sources: [gpt_engineer/core/base_execution_env.py:8-42](), [gpt_engineer/core/default/disk_execution_env.py:36-111](), [gpt_engineer/core/default/file_store.py:10-62](), [gpt_engineer/core/default/simple_agent.py:27-58]()

## BaseExecutionEnv Interface

The `BaseExecutionEnv` abstract base class defines the contract that all execution environment implementations must follow. This interface provides the foundation for running code in different environments.

### Key Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `run(command, timeout)` | Executes a command and captures output | `Tuple[str, str, int]` (stdout, stderr, returncode) |
| `popen(command)` | Runs a command and returns the process | `Popen` |
| `upload(files)` | Uploads files to the execution environment | `BaseExecutionEnv` (self) |
| `download()` | Downloads files from the execution environment | `FilesDict` |

Sources: [gpt_engineer/core/base_execution_env.py:8-42]()

## File Upload and Download Flow

The diagram below illustrates how files flow through the execution environment:

```mermaid
flowchart TB
    subgraph "Agent Workflow"
        A["FilesDict"] -->|"upload(files)"| B["Execution Environment"]
        B -->|"run(command)"| C["Command Execution"]
        C -->|"Results"| D["stdout, stderr, returncode"]
        B -->|"download()"| E["Updated FilesDict"]
    end
    
    subgraph "File Storage Implementation"
        B --> F["FileStore"]
        F -->|"push(files)"| G["Disk Storage"]
        G -->|"pull()"| F
    end
```

Sources: [gpt_engineer/core/default/disk_execution_env.py:55-60](), [gpt_engineer/core/default/file_store.py:39-62]()

## DiskExecutionEnv Implementation

The `DiskExecutionEnv` class is the primary implementation of `BaseExecutionEnv` in gpt-engineer. It executes code on the local file system, capturing output and managing file storage using a `FileStore`.

### Initialization

`DiskExecutionEnv` can be initialized with an optional path for the working directory. If no path is provided, a temporary directory is created.

```python
def __init__(self, path: Union[str, Path, None] = None):
    self.files = FileStore(path)
```

Sources: [gpt_engineer/core/default/disk_execution_env.py:52-53]()

### Running Commands

The `run` method executes commands in the working directory and captures standard output, standard error, and the return code. It also handles timeouts and keyboard interruptions.

```mermaid
flowchart TD
    A["run(command, timeout)"] --> B["Create subprocess"]
    B --> C["Capture stdout/stderr in real-time"]
    C --> D{"Process completed?"}
    D -->|"No"| E{"Timeout?"}
    E -->|"No"| C
    E -->|"Yes"| F["Kill process, raise TimeoutError"]
    D -->|"Yes"| G["Return stdout, stderr, returncode"]
    
    H["Keyboard Interrupt"] -->|"Handled by"| I["Kill process gracefully"]
    I --> J["Return execution status"]
```

Sources: [gpt_engineer/core/default/disk_execution_env.py:72-111]()

### File Management

`DiskExecutionEnv` uses a `FileStore` to handle file operations:

- `upload(files)`: Writes files to the working directory
- `download()`: Reads files from the working directory and returns them as a `FilesDict`

Sources: [gpt_engineer/core/default/disk_execution_env.py:55-60](), [gpt_engineer/core/default/file_store.py:39-62]()

## Integration with Agent System

Agents in gpt-engineer, such as `SimpleAgent`, use an execution environment to run and test code as part of their workflow.

```mermaid
sequenceDiagram
    participant Agent as "Agent (SimpleAgent)"
    participant ExecEnv as "DiskExecutionEnv"
    participant FileStore as "FileStore"
    participant Disk as "File System"
    
    Agent->>ExecEnv: upload(files_dict)
    ExecEnv->>FileStore: push(files)
    FileStore->>Disk: Write files to disk
    
    Agent->>ExecEnv: run("python main.py")
    ExecEnv->>Disk: Execute command
    Disk-->>ExecEnv: Output (stdout, stderr)
    ExecEnv-->>Agent: Return results
    
    Agent->>ExecEnv: download()
    ExecEnv->>FileStore: pull()
    FileStore->>Disk: Read files from disk
    Disk-->>FileStore: File contents
    FileStore-->>ExecEnv: FilesDict
    ExecEnv-->>Agent: Return updated files
```

Sources: [gpt_engineer/core/default/simple_agent.py:27-88]()

## Usage Example

Here's a basic example of how an agent might use the execution environment to generate, test, and iterate on code:

1. Generate code and save it to a `FilesDict`
2. Upload the files to the execution environment
3. Run commands to test the code
4. Download any modified files
5. Analyze results and make improvements

This pattern is central to the workflow in gpt-engineer, enabling agents to execute and evaluate generated code.

Sources: [gpt_engineer/core/default/simple_agent.py:70-88]()

## Technical Details

### Subprocess Management

The `DiskExecutionEnv` manages subprocesses with careful consideration for:

- **Output Capturing**: Both stdout and stderr are captured in real-time
- **Timeout Handling**: Commands can be set to time out after a specified duration
- **Interruption Handling**: Keyboard interrupts are caught and handled gracefully
- **Working Directory**: Commands are executed in the context of the working directory

Sources: [gpt_engineer/core/default/disk_execution_env.py:72-111]()

### FileStore

The `FileStore` class handles the low-level file operations:

- Creates a working directory (temporary or at a specified path)
- Writes files to disk with `push`
- Reads files from disk with `pull`
- Handles file encoding issues

Sources: [gpt_engineer/core/default/file_store.py:10-62]()

## Relationship to Other Components

The Execution Environment interfaces with several other components in the gpt-engineer system:

- **Agent System**: Agents use the execution environment to run code
- **Memory System**: Both systems manage files but for different purposes (execution vs. persistence)
- **File Processing**: The `FilesDict` class is used to transfer files between systems

Sources: [gpt_engineer/core/default/simple_agent.py:27-88](), [gpt_engineer/core/default/disk_execution_env.py:36-111]()

---

# Page: Memory and Storage

# Memory and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/core/default/__init__.py](gpt_engineer/core/default/__init__.py)
- [gpt_engineer/core/default/disk_execution_env.py](gpt_engineer/core/default/disk_execution_env.py)
- [gpt_engineer/core/default/disk_memory.py](gpt_engineer/core/default/disk_memory.py)
- [gpt_engineer/core/default/file_store.py](gpt_engineer/core/default/file_store.py)
- [gpt_engineer/core/default/paths.py](gpt_engineer/core/default/paths.py)
- [gpt_engineer/core/default/simple_agent.py](gpt_engineer/core/default/simple_agent.py)

</details>



This document details the memory and storage subsystems in gpt-engineer, which are responsible for persisting code, data, and logs during the code generation and improvement processes. These systems provide file-based storage interfaces and manage the organization of project files on disk.

For information about the execution environment that uses these storage systems, see [Execution Environment](#5.4).

## Memory and Storage in the System Architecture

In the gpt-engineer architecture, memory and storage components play a central role in persisting data between operations. The primary implementations are `DiskMemory` for key-value storage and `FileStore` for managing files in the execution environment.

### Memory and Storage Component Relationship Diagram

```mermaid
graph TD
    A["Agent"] --> B["DiskMemory"]
    A --> C["DiskExecutionEnv"]
    C --> D["FileStore"]
    B --> E["File System (Key-Value Storage)"]
    D --> F["File System (Execution Files)"]
    B --> G["Logs"]
    G --> H["all_output.txt"]
    G --> I["improve.txt"]
    G --> J["debug_log_file.txt"]
```

Sources: [gpt_engineer/core/default/simple_agent.py:47-68](), [gpt_engineer/core/default/disk_execution_env.py:36-54]()

## Core Memory System: DiskMemory

The `DiskMemory` class implements a file-based key-value storage system that extends the `BaseMemory` interface. It forms the primary persistence layer for gpt-engineer.

```mermaid
classDiagram
    class BaseMemory {
        <<interface>>
        +__getitem__(key) str
        +__setitem__(key, val) None
        +log(key, val) None
    }
    
    class DiskMemory {
        +path: Path
        +__getitem__(key) str
        +__setitem__(key, val) None
        +__delitem__(key) None
        +__contains__(key) bool
        +__iter__() Iterator
        +__len__() int
        +log(key, val) None
        +archive_logs() None
        +to_dict() Dict
        +to_json() str
        +to_path_list_string(supported_code_files_only) str
    }
    
    BaseMemory <|-- DiskMemory
```

Sources: [gpt_engineer/core/default/disk_memory.py:36-63]()

### Key-Value Storage Operations

`DiskMemory` offers a dictionary-like interface where keys correspond to filenames and values to file contents:

| Operation | Method | Description |
|-----------|--------|-------------|
| Create/Update | `__setitem__(key, val)` | Creates or updates a file with the given key and content |
| Read | `__getitem__(key)` | Reads the content of a file with the given key |
| Delete | `__delitem__(key)` | Deletes a file or directory with the given key |
| Check Existence | `__contains__(key)` | Checks if a file with the given key exists |
| Iterate | `__iter__()` | Iterates over all file keys in the memory directory |
| Count | `__len__()` | Counts the number of files in the memory directory |
| Convert to Dict | `to_dict()` | Converts the file store to a dictionary |
| Convert to JSON | `to_json()` | Converts the file store to a JSON string |
| List Paths | `to_path_list_string()` | Generates a string of file paths |

Sources: [gpt_engineer/core/default/disk_memory.py:64-86](), [gpt_engineer/core/default/disk_memory.py:144-173](), [gpt_engineer/core/default/disk_memory.py:174-196](), [gpt_engineer/core/default/disk_memory.py:198-214](), [gpt_engineer/core/default/disk_memory.py:216-226](), [gpt_engineer/core/default/disk_memory.py:243-286]()

### Logging Functionality

`DiskMemory` provides logging capabilities through the `log` method which appends timestamped entries to files in a dedicated "logs" directory:

```python
memory.log("execution_results.txt", "Program executed successfully")
```

The `archive_logs` method moves current logs to a timestamped directory for historical preservation:

```python
memory.archive_logs()  # Moves logs to logs_YYYY-MM-DD-HH-MM-SS
```

Sources: [gpt_engineer/core/default/disk_memory.py:288-316](), [gpt_engineer/core/default/disk_memory.py:318-326]()

### Special Format Handling

`DiskMemory` has built-in handling for image files (PNG, JPEG), converting them to Base64-encoded strings when read:

```python
encoded_image = memory["image.png"]  # Returns "data:image/png;base64,..."
```

Sources: [gpt_engineer/core/default/disk_memory.py:81-114]()

## File Storage System: FileStore

The `FileStore` class manages file storage specifically for the execution environment. Unlike `DiskMemory` which focuses on persistence, `FileStore` emphasizes temporary workspace management.

```mermaid
classDiagram
    class FileStore {
        +working_dir: Path
        +id: str
        +push(files) FileStore
        +pull() FilesDict
        +linting(files) FilesDict
    }
    
    class FilesDict {
        +__setitem__(key, value) None
        +to_chat() str
        +to_log() str
    }
    
    FileStore ..> FilesDict: uses
```

Sources: [gpt_engineer/core/default/file_store.py:10-62]()

### Temporary Directory Management

By default, `FileStore` creates a temporary directory for storing files, ensuring isolation during execution:

```python
store = FileStore()  # Creates a temporary directory with prefix "gpt-engineer-"
```

The system generates a unique identifier extracted from the directory name:

```python
self.id = self.working_dir.name.split("-")[-1]  # Extract unique ID
```

Sources: [gpt_engineer/core/default/file_store.py:31-37]()

### File Transfer Operations

`FileStore` provides methods for transferring files between memory and the execution environment:

| Operation | Method | Description |
|-----------|--------|-------------|
| Push | `push(files)` | Writes `FilesDict` contents to the storage directory |
| Pull | `pull()` | Reads files from storage into a `FilesDict` |
| Lint | `linting(files)` | Applies code linting to files |

Sources: [gpt_engineer/core/default/file_store.py:39-62]()

## Path Management

The `paths.py` module defines standard paths used throughout gpt-engineer, ensuring consistency in file organization.

### Path Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `META_DATA_REL_PATH` | ".gpteng" | Metadata directory relative path |
| `MEMORY_REL_PATH` | ".gpteng/memory" | Memory directory relative path |
| `CODE_GEN_LOG_FILE` | "all_output.txt" | Code generation log filename |
| `IMPROVE_LOG_FILE` | "improve.txt" | Code improvement log filename |
| `DIFF_LOG_FILE` | "diff_errors.txt" | Diff errors log filename |
| `DEBUG_LOG_FILE` | "debug_log_file.txt" | Debug log filename |
| `ENTRYPOINT_FILE` | "run.sh" | Entrypoint script filename |
| `ENTRYPOINT_LOG_FILE` | "gen_entrypoint_chat.txt" | Entrypoint generation log filename |
| `PREPROMPTS_PATH` | Path to preprompts directory | Location of system prompt templates |

Sources: [gpt_engineer/core/default/paths.py:43-52]()

### Path Construction Functions

The module provides utility functions to construct full paths:

```python
def memory_path(path):
    """Returns the full path to the memory directory"""
    return os.path.join(path, MEMORY_REL_PATH)

def metadata_path(path):
    """Returns the full path to the metadata directory"""
    return os.path.join(path, META_DATA_REL_PATH)
```

Sources: [gpt_engineer/core/default/paths.py:55-86]()

## File System Organization

The standard file system organization for a gpt-engineer project follows this structure:

```mermaid
graph TD
    A["Project Directory"] --> B[".gpteng (META_DATA_REL_PATH)"]
    B --> C["memory (MEMORY_REL_PATH)"]
    B --> D["logs directory"]
    D --> E["all_output.txt (CODE_GEN_LOG_FILE)"]
    D --> F["debug_log_file.txt (DEBUG_LOG_FILE)"]
    D --> G["gen_entrypoint_chat.txt (ENTRYPOINT_LOG_FILE)"]
    D --> H["improve.txt (IMPROVE_LOG_FILE)"]
    D --> I["diff_errors.txt (DIFF_LOG_FILE)"]
    A --> J["run.sh (ENTRYPOINT_FILE)"]
    A --> K["Generated Code Files"]
```

Sources: [gpt_engineer/core/default/paths.py:43-52]()

## Integration with Execution Environment

The `DiskExecutionEnv` class uses `FileStore` for managing execution files:

```mermaid
classDiagram
    class DiskExecutionEnv {
        +files: FileStore
        +upload(files) DiskExecutionEnv
        +download() FilesDict
        +run(command, timeout) Tuple[str, str, int]
        +popen(command) subprocess.Popen
    }
    
    class FileStore {
        +working_dir: Path
        +id: str
        +push(files) FileStore
        +pull() FilesDict
    }
    
    DiskExecutionEnv --> FileStore: uses
```

The execution environment provides methods to:
- `upload(files)`: Transfer files to the execution directory
- `download()`: Retrieve files after execution
- `run(command, timeout)`: Execute a command with the uploaded files

Sources: [gpt_engineer/core/default/disk_execution_env.py:36-111]()

## Integration with Agent System

The `SimpleAgent` class demonstrates how memory is used in agent operations:

```mermaid
sequenceDiagram
    participant Agent as "SimpleAgent"
    participant Memory as "DiskMemory"
    participant Execution as "DiskExecutionEnv"
    participant FileStore as "FileStore"
    
    Agent->>Agent: with_default_config(path)
    Agent->>Memory: Create DiskMemory(memory_path(path))
    Agent->>Execution: Create DiskExecutionEnv()
    Execution->>FileStore: Create FileStore()
    
    Agent->>Memory: Store code during init()
    Agent->>Memory: Store entrypoint
    Agent->>Memory: Log generation output
    
    Agent->>Execution: Upload code for execution
    Execution->>FileStore: Store files via push()
    Execution->>Execution: Run command
    Execution->>FileStore: Retrieve files via pull()
    Execution-->>Agent: Return execution results
    
    Agent->>Memory: Store improved code during improve()
```

The agent can be initialized with default configurations using:

```python
agent = SimpleAgent.with_default_config(path)
```

This creates instances of `DiskMemory` and `DiskExecutionEnv` with appropriate paths configured.

Sources: [gpt_engineer/core/default/simple_agent.py:60-68](), [gpt_engineer/core/default/simple_agent.py:70-89]()

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt_engineer/benchmark/__init__.py](gpt_engineer/benchmark/__init__.py)
- [gpt_engineer/benchmark/__main__.py](gpt_engineer/benchmark/__main__.py)
- [gpt_engineer/benchmark/bench_config.py](gpt_engineer/benchmark/bench_config.py)
- [gpt_engineer/benchmark/benchmarks/apps/load.py](gpt_engineer/benchmark/benchmarks/apps/load.py)
- [gpt_engineer/benchmark/benchmarks/gptme/load.py](gpt_engineer/benchmark/benchmarks/gptme/load.py)
- [gpt_engineer/benchmark/benchmarks/load.py](gpt_engineer/benchmark/benchmarks/load.py)
- [gpt_engineer/benchmark/benchmarks/mbpp/load.py](gpt_engineer/benchmark/benchmarks/mbpp/load.py)
- [gpt_engineer/benchmark/default_bench_config.toml](gpt_engineer/benchmark/default_bench_config.toml)
- [gpt_engineer/benchmark/run.py](gpt_engineer/benchmark/run.py)
- [gpt_engineer/benchmark/types.py](gpt_engineer/benchmark/types.py)
- [scripts/clean_benchmarks.py](scripts/clean_benchmarks.py)
- [scripts/legacy_benchmark.py](scripts/legacy_benchmark.py)
- [scripts/print_chat.py](scripts/print_chat.py)
- [scripts/test_api.py](scripts/test_api.py)
- [tests/benchmark/test_BenchConfig.py](tests/benchmark/test_BenchConfig.py)

</details>



The Benchmarking System in gpt-engineer provides a framework for evaluating the performance of AI agents on coding tasks. It allows developers to systematically test how well different agent implementations can understand requirements and generate functional code. This system is useful for measuring improvements in agent performance, comparing different agent configurations, and identifying areas for enhancement.

## System Overview

The benchmarking system consists of a command-line interface, a configuration system, a collection of predefined benchmarks, and a framework for running tests and evaluating results.

```mermaid
flowchart TD
    A["bench Command"] -->|"Runs"| B["Benchmark System"]
    B -->|"Loads"| C["BenchConfig from TOML"]
    C -->|"Defines"| D["Active Benchmarks"]
    D -->|"Includes"| E["APPS Benchmark"]
    D -->|"Includes"| F["MBPP Benchmark"]
    D -->|"Includes"| G["GPT-Me Benchmark"]
    
    B -->|"Loads"| H["Agent Implementation"]
    
    B -->|"For each benchmark"| I["run(agent, benchmark)"]
    I -->|"For each task"| J["Execute Task"]
    J -->|"agent.improve"| K["Generate Code"]
    J -->|"Execute"| L["Test Generated Code"]
    J -->|"Evaluate"| M["Assert Conditions"]
    
    I -->|"Collect"| N["Results"]
    N -->|"Print"| O["Console Output"]
    N -->|"Export"| P["YAML Results"]
```

Sources: [gpt_engineer/benchmark/__main__.py](), [gpt_engineer/benchmark/run.py](), [gpt_engineer/benchmark/benchmarks/load.py]()

## Core Components

The benchmarking system is built around several key components that work together to evaluate agent performance.

```mermaid
classDiagram
    class BenchConfig {
        +apps: AppsConfig
        +mbpp: MbppConfig
        +gptme: GptmeConfig
        +from_toml(config_file)
        +from_dict(config_dict)
        +to_dict()
    }
    
    class Benchmark {
        +name: string
        +tasks: List[Task]
        +timeout: int
    }
    
    class Task {
        +name: string
        +initial_code: FilesDict
        +command: string
        +prompt: Prompt
        +assertions: Dict[str, Assertion]
    }
    
    class TaskResult {
        +task_name: string
        +assertion_results: Dict[str, bool]
        +duration: float
        +success_rate: float
        +to_dict()
    }
    
    class Assertable {
        +files: FilesDict
        +env: BaseExecutionEnv
        +process: Popen
        +stdout: string
        +stderr: string
    }
    
    BenchConfig --> AppsConfig
    BenchConfig --> MbppConfig
    BenchConfig --> GptmeConfig
    
    Benchmark "1" --> "*" Task
    Task --> TaskResult
```

Sources: [gpt_engineer/benchmark/types.py](), [gpt_engineer/benchmark/bench_config.py]()

### BenchConfig

The `BenchConfig` class defines which benchmarks to run and their configurations. It is typically loaded from a TOML file.

```
# Default benchmark configuration
[apps]
active = true
test_start_index = 0
test_end_index = 2
train_start_index = 0
train_end_index = 2

[mbpp]
active = true
test_len = 2
train_len = 2

[gptme]
active = true
```

Sources: [gpt_engineer/benchmark/bench_config.py:32-69](), [gpt_engineer/benchmark/default_bench_config.toml]()

### Benchmark and Task

The `Benchmark` class represents a collection of related tasks that test specific capabilities. Each `Task` defines:

- A name for the task
- Initial code (if any)
- A command to execute the code
- A prompt for the agent
- Assertions to verify the results

Sources: [gpt_engineer/benchmark/types.py:55-71]()

### Assertable and TaskResult

The `Assertable` class encapsulates the outputs of running a task, including generated files, stdout/stderr, and process information. The `TaskResult` class stores the outcomes of assertions along with task metadata and calculates success rates.

Sources: [gpt_engineer/benchmark/types.py:32-94]()

## Available Benchmarks

The system includes three built-in benchmark suites:

### 1. APPS Benchmark

Evaluates agents against Algorithm Problem Problem Solving (APPS) dataset, which contains programming competition problems with inputs and expected outputs.

```mermaid
flowchart TD
    A["load_apps()"] -->|"Loads dataset"| B["APPS Dataset"]
    B -->|"Creates"| C["Problem Objects"]
    C -->|"For each problem"| D["Create Task"]
    D -->|"With"| E["Problem prompt"]
    D -->|"With"| F["Starter code"]
    D -->|"With"| G["AppsAssertion objects"]
    G -->|"Verify outputs against"| H["Expected outputs"]
    D -->|"Add to"| I["Benchmark"]
```

Sources: [gpt_engineer/benchmark/benchmarks/apps/load.py]()

### 2. MBPP Benchmark

Based on the Mostly Basic Python Programming (MBPP) dataset, which tests the ability to solve simple Python programming tasks.

```mermaid
flowchart TD
    A["load_mbpp()"] -->|"Loads dataset"| B["MBPP Dataset"]
    B -->|"Creates"| C["Problem Objects"]
    C -->|"For each problem"| D["Create Task"]
    D -->|"With"| E["Problem prompt"]
    D -->|"With"| F["Starting code"]
    D -->|"With"| G["MbppAssertion objects"]
    G -->|"Run assertions to verify"| H["Generated solution"]
    D -->|"Add to"| I["Benchmark"]
```

Sources: [gpt_engineer/benchmark/benchmarks/mbpp/load.py]()

### 3. GPT-Me Benchmark

A custom benchmark with simple tasks designed to test basic code generation and modification capabilities.

| Task Name | Description | Assertions |
|-----------|-------------|------------|
| hello | Change a hello world program | Output, File content |
| hello-patch | Patch a hello world program | Output, File content |
| hello-ask | Modify program to ask for a name | Output |
| prime100 | Write a script to compute 100th prime | Output |
| init-git | Initialize git repo and commit a file | Git status checks |

Sources: [gpt_engineer/benchmark/benchmarks/gptme/load.py]()

## Benchmark Execution Process

The benchmark execution process follows these steps:

```mermaid
sequenceDiagram
    participant CLI as "bench CLI Command"
    participant Runner as "Benchmark Runner"
    participant Agent as "Agent Implementation"
    participant Task as "Task"
    participant Env as "Execution Environment"
    participant Assert as "Assertions"

    CLI->>Runner: main(path_to_agent, bench_config)
    Runner->>CLI: get_agent(path_to_agent)
    CLI-->>Runner: agent instance
    
    Runner->>Runner: Load BenchConfig
    
    loop for each active benchmark
        Runner->>Runner: get_benchmark(name, config)
        
        loop for each task in benchmark
            Runner->>Agent: improve(task.initial_code, task.prompt)
            Agent-->>Runner: files_dict
            
            Runner->>Env: upload(files_dict)
            
            alt if task.command exists
                Runner->>Env: popen(task.command)
                Env-->>Runner: stdout, stderr
            end
            
            Runner->>Assert: execute assertions
            Assert-->>Runner: assertion results
            
            Runner->>Runner: Create TaskResult
        end
        
        Runner->>CLI: print_results(results)
        
        alt if yaml_output specified
            Runner->>Runner: export_yaml_results()
        end
    end
```

Sources: [gpt_engineer/benchmark/run.py:26-87](), [gpt_engineer/benchmark/__main__.py:71-150]()

### Running the Benchmark

To run the benchmarking system, use the following command:

```
python -m gpt_engineer.benchmark <path_to_agent> [bench_config] [options]
```

Where:
- `<path_to_agent>` is the path to a Python file containing a `default_config_agent()` function
- `[bench_config]` is an optional path to a TOML configuration file (defaults to `default_bench_config.toml`)
- `[options]` include:
  - `--yaml-output`: Path to save detailed results as YAML
  - `--verbose`: Print results for each task as it completes
  - `--use-cache`: Enable LLM response caching to save tokens when repeating tests

Sources: [gpt_engineer/benchmark/__main__.py:63-114]()

## Results and Reporting

The benchmarking system provides detailed reporting of results:

```mermaid
flowchart TD
    A["TaskResults"] -->|"For each task"| B["Print individual results"]
    B -->|"Shows"| C["Task name"]
    B -->|"Shows"| D["Task duration"]
    B -->|"Shows"| E["✅/❌ for each assertion"]
    
    A -->|"Calculate"| F["Summary metrics"]
    F -->|"Shows"| G["Total time"]
    F -->|"Shows"| H["Number of correct tasks"]
    F -->|"Shows"| I["Total correct assertions"]
    F -->|"Shows"| J["Average success rate"]
    
    A -->|"Optional"| K["Export to YAML"]
```

Sources: [gpt_engineer/benchmark/run.py:90-150]()

The command will output results for each task, showing:
- Task name and execution time
- Pass/fail status for each assertion
- Overall success rate across all assertions
- Total execution time for the benchmark
- Number of fully correct tasks

Example output:
```
--- Results for agent.py, benchmark: gptme ---
hello (1.25s)
  ✅ correct output
  ✅ correct file

hello-patch (0.89s)
  ✅ correct output
  ✅ correct file

--- Results ---
Total time: 15.27s
Completely correct tasks: 4/5
Total correct assertions: 9/12
Average success rate: 75.0% on 5 tasks
--- Results ---
```

If a YAML output path is specified, detailed results will be saved to that file for further analysis.

Sources: [gpt_engineer/benchmark/run.py:139-150]()

## Creating Custom Benchmarks

To create a custom benchmark, you need to:

1. Create a new module in `gpt_engineer/benchmark/benchmarks/your_benchmark/`
2. Define a configuration class in `bench_config.py`
3. Create a loader function that returns a `Benchmark` object with tasks
4. Register your benchmark in `BENCHMARKS` dictionary in [gpt_engineer/benchmark/benchmarks/load.py]()

### Defining Tasks and Assertions

Tasks require an initial state, a prompt, and assertions to verify the results. Assertions are functions that take an `Assertable` object and return a boolean.

Example custom assertion:
```python
def check_output_contains(text):
    def assertion(assertable):
        return text in assertable.stdout
    return assertion

task = Task(
    name="example_task",
    initial_code=FilesDict({"main.py": "# starter code"}),
    command="python main.py",
    prompt=Prompt("Implement a function that..."),
    assertions={
        "output contains greeting": check_output_contains("Hello"),
        "file contains function": lambda a: "def greet" in a.files["main.py"]
    }
)
```

Sources: [gpt_engineer/benchmark/benchmarks/gptme/load.py:29-104](), [gpt_engineer/benchmark/benchmarks/apps/load.py:29-114]()

## Extending the Benchmarking System

The benchmarking system is designed to be extensible through:

1. Adding new benchmark suites
2. Creating custom assertion types
3. Extending the configuration system
4. Implementing custom result exporters

These extensions can be made by building on the existing types and interfaces defined in the benchmark system.

Sources: [gpt_engineer/benchmark/types.py](), [gpt_engineer/benchmark/bench_config.py]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/open_models.md](docs/open_models.md)
- [docs/terms_link.rst](docs/terms_link.rst)

</details>



## Purpose and Scope

This document describes the documentation system used in the gpt-engineer project, explaining how documentation is structured, built, and maintained. It covers the tools and technologies used, the organization of documentation files, and guidelines for contributing to documentation.

For information about implementing actual code documentation and docstrings, see [Technical Reference](#5).

## Documentation System Overview

The gpt-engineer project uses Sphinx as its documentation generator, supporting both reStructuredText (.rst) and Markdown (.md) formats. This hybrid approach provides flexibility while maintaining powerful documentation capabilities.

### Documentation Tools

```mermaid
graph TD
    Doc["Documentation System"] --> Sphinx["Sphinx Generator"]
    Sphinx --> RST["reStructuredText (.rst)"]
    Sphinx --> Markdown["Markdown via MyST Parser (.md)"]
    Sphinx --> Extensions["Sphinx Extensions"]
    Extensions --> Autodoc["autodoc: API docs from docstrings"]
    Extensions --> Napoleon["napoleon: Google/NumPy style docstrings"]
    Extensions --> ViewCode["viewcode: Links to source code"]
    Extensions --> CopyButton["sphinx_copybutton: Code copy buttons"]
    Extensions --> AutoSummary["autosummary: API summary tables"]
    Sphinx --> Theme["Read the Docs Theme"]
```

Sources: [docs/conf.py:61-69]()

### Documentation Structure

The documentation is organized into logical sections following this structure:

```mermaid
graph TD
    Root["Documentation Root (docs/)"] --> IndexRST["index.rst: Main TOC"]
    IndexRST --> GetStarted["GET STARTED section"]
    IndexRST --> UserGuides["USER GUIDES section"]
    IndexRST --> Contribute["CONTRIBUTE section"]
    IndexRST --> PackageAPI["PACKAGE API section"]
    
    GetStarted --> Intro["introduction.md"]
    GetStarted --> Install["installation.rst"]
    GetStarted --> QuickStart["quickstart.rst"]
    
    UserGuides --> Windows["windows_readme_link.rst"]
    UserGuides --> OpenModels["open_models.md"]
    UserGuides --> Tracing["tracing_debugging.md"]
    
    Contribute --> ContribLink["contributing_link.rst"]
    Contribute --> Roadmap["roadmap_link.rst"]
    Contribute --> CodeConduct["code_conduct_link.rst"]
    Contribute --> Disclaimer["disclaimer_link.rst"]
    Contribute --> DocsBuild["docs_building.md"]
    Contribute --> Terms["terms_link.rst"]
    
    PackageAPI --> APIRef["api_reference.rst"]
```

Sources: [docs/index.rst:1-41]()

## File Formats and Organization

The documentation system supports two primary file formats:

1. **reStructuredText (.rst)** - Used for structural documents with advanced features like cross-references, complex tables, and directives.
2. **Markdown (.md)** - Used for content-heavy documents where ease of writing is important.

### File Structure

The documentation files are organized in the `docs/` directory with this structure:

| File/Directory | Purpose |
|----------------|---------|
| `conf.py` | Sphinx configuration file |
| `index.rst` | Main table of contents |
| `*.rst` | reStructuredText documents |
| `*.md` | Markdown documents |
| `_build/` | Generated documentation (not in repo) |
| `_templates/` | Custom Sphinx templates |

Sources: [docs/conf.py:1-205](), [docs/index.rst:1-41]()

### Link Files

The documentation uses special "link" files to include content from external files:

```mermaid
graph LR
    LinkFile["Link File (e.g., terms_link.rst)"] --> Include["include:: directive"]
    Include --> ExternalFile["External File (e.g., TERMS_OF_USE.md)"]
    Include --> Parser["myst_parser.sphinx_"]
```

Sources: [docs/terms_link.rst:1-3]()

## Building Documentation

The documentation build process follows a typical Sphinx flow:

```mermaid
flowchart TD
    Sources["Source Files (.rst, .md)"] --> Sphinx["Sphinx Build Process"]
    PyFiles["Python Source Files"] --> Autodoc["autodoc Extension"]
    Autodoc --> Sphinx
    Config["conf.py Configuration"] --> Sphinx
    TOC["index.rst Table of Contents"] --> Sphinx
    Metadata["Project Metadata (pyproject.toml)"] --> Sphinx
    
    Sphinx --> HTML["HTML Documentation"]
    Sphinx --> PDF["PDF Documentation (optional)"]
    
    subgraph "Build Process"
    Sphinx --> ParseRST["Process RST Files"]
    Sphinx --> ParseMD["Process MD Files (via MyST)"]
    Sphinx --> GenAPI["Generate API Documentation"]
    Sphinx --> ApplyTheme["Apply Read the Docs Theme"]
    Sphinx --> CreateIndex["Create Index and Search"]
    end
```

### Building Documentation Locally

To build the documentation:

1. Install required dependencies:
   ```bash
   pip install sphinx sphinx_rtd_theme myst-parser sphinx-copybutton
   ```

2. Navigate to the docs directory:
   ```bash
   cd docs
   ```

3. Build HTML documentation:
   ```bash
   make html
   ```

4. View the documentation at `_build/html/index.html`

Sources: [docs/conf.py:97-98](), [docs/conf.py:127-128]()

## Configuration Details

The Sphinx configuration file (`conf.py`) contains important settings for the documentation system:

### Key Configuration Options

| Setting | Value | Purpose |
|---------|-------|---------|
| `extensions` | List of extensions | Enables Sphinx extensions |
| `source_suffix` | [".rst", ".md"] | Supported file formats |
| `html_theme` | "sphinx_rtd_theme" | Documentation theme |
| `autosummary_generate` | True | Auto-generate API summaries |
| `myst_enable_extensions` | ["colon_fence"] | MyST Markdown extensions |

Sources: [docs/conf.py:61-69](), [docs/conf.py:75](), [docs/conf.py:128](), [docs/conf.py:198](), [docs/conf.py:200-202]()

### API Documentation Configuration

The autodoc extension is configured with these settings:

```python
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
    "inherited-members": "BaseModel",
    "undoc-members": False,
}
```

This ensures API documentation includes class members and inheritance information.

Sources: [docs/conf.py:89-94]()

## Contributing to Documentation

When contributing to the gpt-engineer documentation, follow these guidelines:

### Documentation Standards

1. **File Format Selection**:
   - Use Markdown (.md) for user guides and content-heavy documents
   - Use reStructuredText (.rst) for structural documents and advanced features

2. **Documentation Style**:
   - Write clear, concise technical information
   - Include practical examples
   - Use proper heading hierarchy
   - Include diagrams for complex concepts

3. **Code Documentation**:
   - Document public APIs with docstrings
   - Follow Google or NumPy style for docstrings (supported by napoleon)
   - Include type hints

### Documentation Testing

Always build and test documentation locally before submitting changes to ensure:
- No build errors occur
- Links function correctly
- Content displays as expected
- Code examples work properly

## Open Model Documentation

The project includes specific documentation for using gpt-engineer with open-source LLM models, covering:

1. Setup instructions for local models
2. Model recommendations based on performance
3. Configuration examples
4. Testing procedures

This section shows how the documentation system handles specialized technical topics with a mix of explanatory text, code examples, and command-line instructions.

Sources: [docs/open_models.md:1-149]()

## Special Documentation Features

### Multi-format Support

The documentation system uses MyST parser to support Markdown within the Sphinx system:

```mermaid
flowchart LR
    MD["Markdown (.md)"] --> MyST["MyST Parser"]
    RST["reStructuredText (.rst)"] --> Sphinx["Sphinx Core"]
    MyST --> Sphinx
    Sphinx --> HTML["HTML Output"]
    Sphinx --> PDF["PDF Output"]
```

This enables writers to use either format based on their preference and needs.

Sources: [docs/conf.py:68](), [docs/conf.py:75]()

### Automatic API Documentation

The documentation system automatically extracts API documentation from Python docstrings:

```mermaid
flowchart TD
    PythonCode["Python Source Code"] --> Docstrings["Docstrings"]
    Docstrings --> Autodoc["autodoc Extension"]
    Docstrings --> Napoleon["napoleon Extension"]
    Autodoc --> APIRef["API Reference Documentation"]
    Napoleon --> APIRef
    APIRef --> HTMLDocs["HTML Documentation"]
```

This allows the API documentation to stay synchronized with the code.

Sources: [docs/conf.py:62-64](), [docs/conf.py:89-94]()

## Installation Documentation Example

The documentation includes an installation guide formatted in reStructuredText, demonstrating:

1. Installation from PyPI
2. Installation from source code
3. Troubleshooting common issues

This example shows how the documentation system handles technical procedures with code blocks and notes.

Sources: [docs/installation.rst:1-68]()
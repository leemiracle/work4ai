<!-- source: DeepWiki mcp.deepwiki.com · repo AntonOsika/gpt-engineer · page 4 Developer Guide · fetched 2026-11-13 -->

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


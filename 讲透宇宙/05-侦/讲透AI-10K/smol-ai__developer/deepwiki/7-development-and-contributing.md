<!-- source: DeepWiki mcp.deepwiki.com · repo smol-ai/developer · page 7 Development and Contributing · fetched 2026-11-19 -->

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


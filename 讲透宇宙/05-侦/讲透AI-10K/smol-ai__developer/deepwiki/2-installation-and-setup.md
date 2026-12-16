<!-- source: DeepWiki mcp.deepwiki.com · repo smol-ai/developer · page 2 Installation and Setup · fetched 2026-11-19 -->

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


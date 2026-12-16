<!-- source: DeepWiki mcp.deepwiki.com · repo AntonOsika/gpt-engineer · page 2 Installation Guide · fetched 2026-11-13 -->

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


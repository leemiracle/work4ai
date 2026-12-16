<!-- source: DeepWiki mcp.deepwiki.com · repo OS-Copilot/OS-Copilot · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general-issue-template.md](.github/ISSUE_TEMPLATE/general-issue-template.md)
- [README.md](README.md)
- [docs/release.md](docs/release.md)
- [docs/roadmap.md](docs/roadmap.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides information for developers who want to contribute to OS-Copilot. It covers the development environment setup, project structure, contribution workflow, and best practices. For user documentation, see [Overview](#1) or [Installation & Setup](#1.2).

## Setting Up Development Environment

Before you begin contributing to OS-Copilot, you'll need to set up your development environment:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/OS-Copilot/OS-Copilot.git
   ```

2. **Create a Python environment:**
   OS-Copilot requires Python 3.10.
   ```bash
   conda create -n oscopilot_env python=3.10 -y
   conda activate oscopilot_env
   ```

3. **Install in development mode:**
   ```bash
   cd OS-Copilot
   pip install -e .
   ```

4. **Configure API keys:**
   Copy the template configuration file and fill in your API keys.
   ```bash
   cp .env_template .env
   ```

5. **Install development dependencies:**
   The project uses pytest for testing.
   ```bash
   pip install pytest
   ```

Sources: [README.md:45-61](), [setup.py:1-36](), [requirements.txt:1-165]()

## Project Structure

The OS-Copilot codebase is organized into several key components:

```mermaid
graph TD
    subgraph "Project Structure"
        Root["OS-Copilot Repository"]
        OSCopilot["oscopilot/ (Main Package)"]
        Examples["examples/ (Example Scripts)"]
        Docs["docs/ (Documentation)"]
        Tests["tests/ (Test Suite)"]
        Frontend["frontend/ (Web Interface)"]
    end

    Root --> OSCopilot
    Root --> Examples
    Root --> Docs
    Root --> Tests
    Root --> Frontend

    subgraph "oscopilot Package"
        Core["core/ (Core Components)"]
        Friday["friday/ (FRIDAY Agent)"]
        Tools["tool_repository/ (Tool Repository)"]
        Envs["environments/ (Environment System)"]
        SelfLearn["self_learning/ (Self-Learning System)"]
    end

    OSCopilot --> Core
    OSCopilot --> Friday
    OSCopilot --> Tools
    OSCopilot --> Envs
    OSCopilot --> SelfLearn

    subgraph "Core Components"
        Agent["agent.py (Base Agent Class)"]
        Planner["planner.py (Task Planning)"]
        Executor["executor.py (Code Execution)"]
        Retriever["retriever.py (Tool Retrieval)"]
    end

    Core --> Agent
    Core --> Planner
    Core --> Executor
    Core --> Retriever
```

Sources: [README.md:40-43]()

## Development Workflow

The following diagram illustrates the development workflow for contributing to OS-Copilot:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Personal Fork"
    participant Origin as "OS-Copilot Repository"
    participant CI as "CI/Testing"
    participant Issues as "GitHub Issues"

    Dev->>Issues: Check roadmap & open issues
    Dev->>Origin: Fork repository
    Dev->>Fork: Clone fork locally
    Dev->>Fork: Create feature branch
    Dev->>Fork: Make changes
    Dev->>Fork: Run tests locally
    Dev->>Fork: Commit changes
    Dev->>Fork: Push to fork
    Dev->>Origin: Create Pull Request
    Origin->>CI: Run automated tests
    CI->>Origin: Report test results
    Origin->>Dev: Request changes (if needed)
    Dev->>Fork: Address feedback
    Dev->>Fork: Push updates
    Origin->>Origin: Merge PR
```

Sources: [docs/roadmap.md:1-24]()

## Contributing Guidelines

### Selecting Issues to Work On

1. Check the [roadmap](docs/roadmap.md) to see the project's current priorities.
2. Look for open issues on GitHub, especially those labeled for new contributors.
3. If you have a new idea, create a feature request issue first to discuss it.

### Coding Standards

1. Follow PEP 8 style guidelines for Python code.
2. Use meaningful variable and function names.
3. Include docstrings for all functions, classes, and modules.
4. Add comments for complex sections of code.

### Pull Request Process

1. Create a descriptive title for your PR.
2. Reference any related issues using GitHub's #issue_number syntax.
3. Provide a detailed description of changes.
4. Include screenshots or examples if applicable.
5. Ensure all tests pass before submitting.

### Testing

OS-Copilot uses pytest for testing. Always run tests before submitting a PR:

```bash
python -m pytest
```

When adding new features, include appropriate tests.

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:1-21](), [.github/ISSUE_TEMPLATE/bug_report.md:1-25](), [docs/roadmap.md:1-24]()

## Environment System Architecture

The environment system is a critical component for developers to understand:

```mermaid
graph TD
    subgraph "Environment System"
        BaseEnv["Env (Base Class)"]
        PythonEnv["PythonJupyterEnv"]
        ShellEnv["ShellEnv"]
        AppleScriptEnv["AppleScriptEnv"]
        SubprocessEnv["SubprocessEnv (Base for Shell & AppleScript)"]
    end

    BaseEnv --> PythonEnv
    BaseEnv --> SubprocessEnv
    SubprocessEnv --> ShellEnv
    SubprocessEnv --> AppleScriptEnv

    subgraph "Key Methods"
        Init["__init__(configs)"]
        Step["step(code, invoke)"]
        Reset["reset()"]
        Close["close()"]
    end

    BaseEnv --> Init
    BaseEnv --> Step
    BaseEnv --> Reset
    BaseEnv --> Close

    subgraph "Integration"
        FridayExecutor["FridayExecutor"]
        EnvState["EnvState (Execution Result)"]
    end

    FridayExecutor -->|"Uses"| BaseEnv
    BaseEnv -->|"Returns"| EnvState
```

The environment system handles code execution in different languages. When extending OS-Copilot to support new language environments, developers should subclass the `Env` base class and implement the required methods.

Sources: [docs/release.md:13-17]()

## Tool Development

Tools are a key extensibility point in OS-Copilot. Here's how the tool system is structured:

```mermaid
graph TD
    subgraph "Tool System"
        ToolManager["ToolManager"]
        FunctionTools["Function-based Tools"]
        ToolFiles["Tool Files (.py)"]
        VectorDB["Vector Database (Embeddings)"]
        Registry["generated_tools.json (Registry)"]
    end

    ToolManager -->|"Manages"| FunctionTools
    ToolManager -->|"Loads"| ToolFiles
    ToolManager -->|"Updates"| Registry
    ToolManager -->|"Stores in"| VectorDB

    subgraph "Tool Development"
        NewTool["New Tool Function"]
        Docstring["Tool Docstring (Description)"]
        Parameters["Input Parameters"]
        ReturnValue["Return Value"]
    end

    Developer -->|"Creates"| NewTool
    NewTool -->|"Contains"| Docstring
    NewTool -->|"Defines"| Parameters
    NewTool -->|"Specifies"| ReturnValue

    subgraph "Tool Registration"
        ToolScript["tool_manager.py Script"]
        AddCommand["--add Command"]
        DeleteCommand["--delete Command"]
    end

    Developer -->|"Uses"| ToolScript
    ToolScript -->|"Provides"| AddCommand
    ToolScript -->|"Provides"| DeleteCommand
    AddCommand -->|"Registers"| ToolManager
    DeleteCommand -->|"Unregisters from"| ToolManager
```

Sources: [docs/release.md:16](), [README.md:81-82]()

## Issue Reporting Guidelines

When reporting bugs or requesting features:

1. **For bugs:**
   - Provide clear reproduction steps
   - Include OS and Python version
   - Add screenshots or logs if applicable
   - Specify the OS-Copilot version

2. **For feature requests:**
   - Describe the problem the feature would solve
   - Explain your proposed solution
   - List any alternatives you've considered
   - Provide context and use cases

3. **Use the issue templates**:
   - Bug report template
   - Feature request template
   - General issue template

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-25](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21](), [.github/ISSUE_TEMPLATE/general-issue-template.md:1-11]()

## Roadmap and Future Development

The project roadmap includes the following priorities:

| Status | Feature | Details |
|--------|---------|---------|
| 🔄 | Windows Support | Adding support for Windows operating system |
| 🔄 | Multi-round Dialogue | Implementing conversation memory and context |
| 🔄 | Improved Logging | Enhanced logging system for better debugging |
| 🔄 | Unit Testing | Comprehensive test coverage |
| 🔄 | Benchmarking | New benchmark for computer agents evaluation |
| ✅ | Environment Class Redesign | More flexible control of OS |
| ✅ | Tool Format Improvement | Simplified tool definition format |
| ✅ | Open-source Model Support | Support for models beyond OpenAI |

Check the [roadmap.md](docs/roadmap.md) file for the most up-to-date information on planned features and improvements.

Sources: [docs/roadmap.md:1-24]()

## Release Process

OS-Copilot follows a semantic versioning approach. The release process includes:

1. **Version Numbering**: Format is `MAJOR.MINOR.PATCH`
   - MAJOR: Incompatible API changes
   - MINOR: New functionality in backward-compatible manner
   - PATCH: Backward-compatible bug fixes

2. **Release Notes**: Each release is documented in [release.md](docs/release.md)

3. **Contribution Recognition**: Contributors are acknowledged in the README.md

Sources: [docs/release.md:1-20](), [README.md:120-128]()

## Community and Support

Join the OS-Copilot community for support and collaboration:

- **Discord**: Join the Discord server for real-time discussions: [Discord link](https://discord.com/invite/rXS2XbgfaD)
- **Twitter**: Follow [@oscopilot](https://twitter.com/oscopilot) for updates
- **GitHub Issues**: For bug reports and feature requests

Sources: [README.md:113-119](), [README.md:144-147]()

---


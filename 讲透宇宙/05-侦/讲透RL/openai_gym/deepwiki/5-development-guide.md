<!-- source: DeepWiki mcp.deepwiki.com · repo openai/gym · page 5 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [gym/error.py](gym/error.py)
- [gym/logger.py](gym/logger.py)
- [gym/version.py](gym/version.py)
- [py.Dockerfile](py.Dockerfile)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test_requirements.txt](test_requirements.txt)

</details>



This guide provides information for developers who want to contribute to the OpenAI Gym codebase or create custom environments. It covers development setup, contribution guidelines, code quality standards, testing procedures, and common development workflows.

For details on creating custom environments, see [Creating Custom Environments](#5.1).
For testing environments, see [Testing Environments](#5.2).
For example agents that interact with Gym environments, see [Example Agents](#5.3).

## Development Setup

### Dependencies

Gym has several dependency groups depending on what you're working with:

- **Core dependencies**: Required for basic functionality
- **Environment-specific dependencies**: Required for specific environment types
- **Testing dependencies**: Required for running tests

The core dependencies are defined in [requirements.txt:1-6]():

```
numpy>=1.18.0
cloudpickle>=1.2.0
importlib_metadata>=4.8.0; python_version < '3.10'
gym_notices>=0.0.4
dataclasses==0.8; python_version == '3.6'
```

Environment-specific dependencies are organized in extras in [setup.py:15-23]():

| Environment Type | Dependencies |
|-----------------|--------------|
| `atari` | `ale-py~=0.8.0` |
| `box2d` | `box2d-py==2.3.5`, `pygame==2.1.0`, `swig==4.*` |
| `classic_control` | `pygame==2.1.0` |
| `mujoco_py` | `mujoco_py<2.2,>=2.1` |
| `mujoco` | `mujoco==2.2`, `imageio>=2.14.1` |
| `toy_text` | `pygame==2.1.0` |
| `other` | `lz4>=3.1.0`, `opencv-python>=3.0`, `matplotlib>=3.0`, `moviepy>=1.0.0` |

Sources: [setup.py:15-23](), [requirements.txt:1-15]()

### Installation for Development

To install Gym for development:

```bash
git clone https://github.com/openai/gym.git
cd gym
pip install -e .
```

For development with all dependencies:

```bash
pip install -e .[all]
```

For testing:

```bash
pip install -e .[testing]
```

Sources: [setup.py:50-90]()

## Contribution Guidelines

According to [CONTRIBUTING.md:3-14](), Gym is currently accepting:

- Bug reports (with the caveat that changing environment behavior should be minimized)
- Pull requests for bug fixes
- Documentation improvements

Notably, Gym is **NOT** accepting:

- New environments
- New features

If you wish to create a Gym environment, follow the instructions in [Creating Custom Environments](#5.1). You can add it to the list of third-party environments rather than to the core codebase.

Sources: [CONTRIBUTING.md:3-19]()

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to Gym:

```mermaid
graph TD
    DevA["Developer"] --> LocalDev["Local Development"]
    LocalDev --> GitClone["git clone openai/gym"]
    GitClone --> GitCheckout["git checkout -b feature"]
    GitCheckout --> CodeMod["Code Modifications"]
    CodeMod --> QualityChecks["Run Quality Checks"]
    QualityChecks --> PreCommit["pre-commit run --all-files"]
    PreCommit --> PyTest["pytest"]
    PyTest --> SubmitPR["Submit PR"]
    SubmitPR --> GitHubCI["GitHub CI"]
    GitHubCI --> PreCommitYML[".github/workflows/pre-commit.yml"]
    GitHubCI --> BuildYML[".github/workflows/build.yml"]
    BuildYML --> Dockerfile["py.Dockerfile"]
    Dockerfile --> DockerTests["Tests in Docker"]
    DockerTests --> PRReview["PR Review & Merge"]
```

Sources: [.github/workflows/build.yml:1-21](), [.github/workflows/pre-commit.yml:1-20](), [py.Dockerfile:1-32](), [CONTRIBUTING.md:20-46]()

## Code Quality Standards

### Pre-commit Hooks

Gym uses Git hooks to run code quality checks automatically before each commit. The hooks are defined in [.pre-commit-config.yaml:2-56]() and include formatters, linters, and type checkers.

To set up pre-commit hooks:

```bash
pip install pre-commit
pre-commit install
```

To run the hooks manually:

```bash
pre-commit run --all-files
```

The following diagram shows the code quality tools used in Gym:

```mermaid
graph TD
    PreCommit["pre-commit"] --> ToolConfig["Tool Configuration"]
    ToolConfig --> PreCommitConfig[".pre-commit-config.yaml"]
    PreCommit --> CodeFmt["Code Formatters"]
    CodeFmt --> Black["black (PEP 8)"]
    CodeFmt --> Isort["isort (import sorting)"]
    PreCommit --> CodeLint["Code Linters"]
    CodeLint --> Flake8["flake8 (syntax errors)"]
    CodeLint --> Codespell["codespell (spelling)"]
    PreCommit --> TypeCheck["Type Checking"]
    TypeCheck --> Pyright["pyright"]
    Pyright --> PyprojectToml["pyproject.toml"]
    PreCommit --> DocCheck["Documentation"]
    DocCheck --> Pydocstyle["pydocstyle (Google style)"]
```

Sources: [.pre-commit-config.yaml:3-56](), [CONTRIBUTING.md:36-42]()

### Type Checking

Gym uses `pyright` for type checking, configured in [pyproject.toml:1-40](). Type checking is part of the pre-commit process.

To add typing to more modules:

1. Update the `include` list in [pyproject.toml:3-6]()
2. Run `pyright --project=pyproject.toml` to check

Sources: [pyproject.toml:1-40](), [CONTRIBUTING.md:23-34]()

### Documentation Standards

According to [CONTRIBUTING.md:47-55](), Gym uses Google docstring style. All new functions require either:

- A short docstring (a single line explaining the purpose)
- A multiline docstring documenting each argument and return type

Example of a proper Google-style docstring:

```python
def function_with_types_in_docstring(param1, param2):
    """Example function with docstring.
    
    Args:
        param1: The first parameter.
        param2: The second parameter.
        
    Returns:
        The return value.
    """
    return param1 + param2
```

To check docstrings:

```bash
pydocstyle --source --explain --convention=google
```

Sources: [CONTRIBUTING.md:47-55](), [.pre-commit-config.yaml:29-38]()

## Testing

### Running Tests Locally

To run tests locally:

```bash
pip install -e .[testing]
pytest
```

The testing dependencies are defined in [setup.py:26-30]() and include all environment dependencies plus pytest.

### CI Pipeline

The CI pipeline is defined in [.github/workflows/build.yml:1-21]() and [.github/workflows/pre-commit.yml:1-20](). It runs:

- Pre-commit hooks on all files
- Tests on multiple Python versions (3.6, 3.7, 3.8, 3.9, 3.10) in Docker containers

Tests run in Docker containers defined in [py.Dockerfile:1-32]() to ensure consistent environments across different Python versions.

Sources: [.github/workflows/build.yml:1-21](), [.github/workflows/pre-commit.yml:1-20](), [py.Dockerfile:1-32](), [test_requirements.txt:1-9]()

## Error Handling System

Gym defines a hierarchy of custom exceptions in [gym/error.py:1-194]() for various error cases:

```mermaid
graph TD
    BaseError["Error"] --> Unreg["Unregistered"]
    Unreg --> UnregEnv["UnregisteredEnv"]
    UnregEnv --> NamespaceNotFound["NamespaceNotFound"]
    UnregEnv --> NameNotFound["NameNotFound"]
    UnregEnv --> VersionNotFound["VersionNotFound"]
    
    BaseError --> DeprecatedEnv["DeprecatedEnv"]
    BaseError --> RegError["RegistrationError"]
    BaseError --> UnseedableEnv["UnseedableEnv"]
    BaseError --> DependencyNotInstalled["DependencyNotInstalled"]
    BaseError --> UnsupportedMode["UnsupportedMode"]
    BaseError --> ResetNeeded["ResetNeeded"]
    BaseError --> ResetNotAllowed["ResetNotAllowed"]
    BaseError --> InvalidAction["InvalidAction"]
```

This error hierarchy handles various situations:
- Environment registration issues (`UnregisteredEnv`, `NamespaceNotFound`, etc.)
- API usage errors (`ResetNeeded`, `ResetNotAllowed`, `InvalidAction`)
- Dependency issues (`DependencyNotInstalled`)
- Compatibility issues (`DeprecatedEnv`)

Sources: [gym/error.py:1-194]()

## Logging System

Gym provides a logging system in [gym/logger.py:1-73]() with different levels:

```mermaid
graph TD
    LoggerModule["gym/logger.py"] --> LogLevels["Logging Levels"]
    LogLevels --> DebugLevel["DEBUG (10)"]
    LogLevels --> InfoLevel["INFO (20)"]
    LogLevels --> WarnLevel["WARN (30)"]
    LogLevels --> ErrorLevel["ERROR (40)"]
    LogLevels --> DisabledLevel["DISABLED (50)"]
    
    LoggerModule --> LogFunctions["Logging Functions"]
    LogFunctions --> DebugFunc["debug()"]
    LogFunctions --> InfoFunc["info()"]
    LogFunctions --> WarnFunc["warn()"]
    LogFunctions --> ErrorFunc["error()"]
    LogFunctions --> SetLevelFunc["set_level()"]
```

Usage example:

```python
import gym.logger as logger

# Set logging level
logger.set_level(logger.DEBUG)  # Show all messages
logger.set_level(logger.INFO)   # Show info, warn, error
logger.set_level(logger.WARN)   # Show warn, error (default)
logger.set_level(logger.ERROR)  # Show only error
logger.set_level(logger.DISABLED)  # Disable all messages

# Log messages
logger.debug("Debug message")
logger.info("Info message")
logger.warn("Warning message")
logger.error("Error message")
logger.deprecation("Deprecation warning")  # Special case for deprecation warnings
```

Sources: [gym/logger.py:1-73]()

## Version Management

The Gym version is defined in [gym/version.py:1]() as `VERSION = "0.26.2"` and follows semantic versioning (MAJOR.MINOR.PATCH).

This version is referenced in [setup.py:7-12]() during the package build process to ensure consistency.

Sources: [gym/version.py:1](), [setup.py:7-12]()

## Conclusion

This Development Guide provides the essential information needed to contribute to Gym effectively. Remember to follow the established code quality standards, run tests, and adhere to the contribution guidelines. For more specific tasks, refer to the related pages on creating and testing environments.

If you encounter any issues during development, please refer to the [Core API](#2) documentation for more details on the fundamental classes and interfaces that form the backbone of the Gym architecture.

---


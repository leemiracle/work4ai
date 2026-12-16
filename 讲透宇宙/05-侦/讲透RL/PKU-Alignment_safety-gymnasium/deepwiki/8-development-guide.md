<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safety-gymnasium · page 8 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/questions.yml](.github/ISSUE_TEMPLATE/questions.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [safety_gymnasium/bases/underlying.py](safety_gymnasium/bases/underlying.py)
- [safety_gymnasium/utils/registration.py](safety_gymnasium/utils/registration.py)

</details>



This guide provides information for contributors and developers who want to extend or modify Safety-Gymnasium. It covers the development setup, codebase organization, code quality standards, testing procedures, and contribution guidelines. For information about using Safety-Gymnasium as a user, see [Basic Usage](#1.2).

## Setting Up the Development Environment

To set up your development environment for Safety-Gymnasium, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safety-gymnasium
   cd safety-gymnasium
   ```

2. Install the package in development mode with additional dependencies:
   ```bash
   pip install -e .[docs,tests,extra]
   ```

This installation method allows you to modify the code and have the changes immediately available without reinstallation.

Sources: [CONTRIBUTING.md:22-36]()

## Development Workflow

The diagram below illustrates the typical workflow for contributing to Safety-Gymnasium:

```mermaid
flowchart TD
    A["Find issue/feature to work on"] --> B["Fork repository"]
    B --> C["Set up development environment"]
    C --> D["Create feature branch"]
    D --> E["Implement changes"]
    E --> F["Run pre-commit hooks"]
    F --> G{Tests pass?}
    G -- No --> E
    G -- Yes --> H["Create pull request"]
    H --> I["Code review"]
    I --> J{Approved?}
    J -- No --> E
    J -- Yes --> K["Merge to main branch"]
```

### Pre-commit Hooks

Safety-Gymnasium uses pre-commit hooks to enforce code quality standards. These hooks run automatically when you commit changes, ensuring that your code meets the project's standards before it's committed.

To set up pre-commit hooks:

```bash
pip install pre-commit
pre-commit install
```

You can also run the hooks manually:

```bash
pre-commit run --all-files
```

The table below outlines the key pre-commit hooks used in the project:

| Hook | Purpose | Command to Run Manually |
|------|---------|-------------------------|
| Black | Code formatting | `black .` |
| isort | Import sorting | `isort .` |
| flake8 | Code style checking | `flake8` |
| ruff | Fast Python linter | `ruff check .` |
| pylint | Static code analysis | `pylint safety_gymnasium` |
| pyupgrade | Upgrade syntax for newer Python | `pyupgrade --py38-plus` |

Sources: [.pre-commit-config.yaml:1-119]()

## Code Style and Documentation

Safety-Gymnasium follows strict code style guidelines to maintain code quality and readability:

1. **Code Style**: Uses Black with a maximum line length of 127 characters
2. **Import Sorting**: Uses isort to organize imports
3. **Type Annotations**: All functions should be properly typed

### Documentation Format

Follow this template for documenting functions:

```python
def my_function(arg1: type1, arg2: type2) -> returntype:
    """Short description of the function.

    Args:
        arg1: describe what is arg1
        arg2: describe what is arg2
    
    Returns:
        describe what is returned
    """
    ...
    return my_variable
```

To check code style and formatting:

```bash
make check-codestyle  # Check code style with black and isort
make lint             # Run flake8
make format           # Apply code formatting automatically
```

Sources: [CONTRIBUTING.md:38-57]()

## Testing Framework

Safety-Gymnasium uses pytest for testing. All new features must include tests in the `tests/` folder.

```mermaid
flowchart LR
    A["Write code"] --> B["Write tests"]
    B --> C["Run tests locally"]
    C --> D{Tests pass?}
    D -- No --> A
    D -- Yes --> E["Submit PR"]
    E --> F["CI runs tests"]
    F --> G{CI passes?}
    G -- No --> A
    G -- Yes --> H["Code review"]
```

### Running Tests

```bash
# Run all tests
make pytest

# Run type checking
make type

# Run all checks (type checking, formatting, linting)
make commit-checks
```

A good test should:
1. Test a specific functionality
2. Be independent of other tests
3. Be fast to execute
4. Be deterministic (always produce the same result)

Sources: [CONTRIBUTING.md:67-101]()

## Environment Extension Architecture

When extending Safety-Gymnasium with new environments, tasks, or agents, you'll need to understand the core architecture. Below is a diagram showing the key extension points:

```mermaid
classDiagram
    class BaseTask {
        <<abstract>>
        +calculate_reward()
        +calculate_cost()
        +specific_reset()
        +specific_step()
    }
    
    class BaseAgent {
        <<abstract>>
        +apply_action()
        +build_sensor_observation_space()
        +obs_sensor()
    }
    
    class Underlying {
        <<abstract>>
        +reset()
        +simulation_forward()
        +render()
    }
    
    class CustomTask {
        +specific_reset()
        +specific_step()
    }
    
    class CustomAgent {
        +apply_action()
        +build_sensor_observation_space()
    }
    
    BaseTask <|-- CustomTask
    BaseAgent <|-- CustomAgent
```

### Extension Points

1. **Creating a new agent**:
   - Extend the `BaseAgent` class
   - Implement `apply_action()`, `build_sensor_observation_space()`, and other required methods

2. **Creating a new task**:
   - Extend the `BaseTask` class
   - Implement `specific_reset()`, `specific_step()`, `calculate_reward()`, `calculate_cost()`

3. **Registering new environments**:
   - Use `safety_gymnasium.register()` to register your environment
   - Provide a configuration dictionary with environment parameters

Sources: [safety_gymnasium/bases/underlying.py:138-640](), [safety_gymnasium/utils/registration.py:37-41]()

## Environment Registration Process

When extending Safety-Gymnasium with new environments, you need to understand how environments are registered and created. The diagram below shows this process:

```mermaid
sequenceDiagram
    participant Developer
    participant register as safety_gymnasium.register()
    participant make as safety_gymnasium.make()
    participant EnvCreator
    participant Env

    Developer->>register: register(id="MyEnv-v0", entry_point="my_module:MyEnvClass")
    register->>register: Add to safe_registry
    
    Developer->>make: make("MyEnv-v0")
    make->>make: Look up environment spec
    make->>make: Check if in safe_registry
    make->>EnvCreator: Load env_creator from entry_point
    EnvCreator->>Env: Create environment
    make->>Env: Apply wrappers (CheckerWrapper, TimeLimit, etc.)
    Env->>Developer: Return wrapped environment
```

### Registering a Custom Environment

```python
from safety_gymnasium.utils.registration import register

register(
    id='SafetyMyCustomEnv-v0',
    entry_point='my_module:MyCustomEnv',
    max_episode_steps=1000,
)
```

Sources: [safety_gymnasium/utils/registration.py:37-248]()

## Contributing to Safety-Gymnasium

### Issues and Pull Requests

1. **For new features**:
   - First create an issue describing the feature
   - Discuss implementation details with maintainers
   - Implement after reaching agreement

2. **For bug fixes**:
   - Look for existing issues in the [issue tracker](https://github.com/PKU-Alignment/safety-gymnasium/issues)
   - Comment that you want to work on it
   - Implement and submit a PR

### PR Requirements

All PRs must:
1. Pass all CI tests
2. Include tests for new functionality
3. Follow code style guidelines
4. Update documentation and changelog if necessary
5. Be reviewed and accepted by at least one maintainer

Sources: [CONTRIBUTING.md:1-20](), [CONTRIBUTING.md:60-65](), [.github/ISSUE_TEMPLATE/bug-report.yml:1-123](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-46]()

## Changelog and Documentation

When contributing, update:
1. Changelog in `docs/misc/changelog.rst`
2. Documentation in `docs/` folder

To build the documentation:
```bash
make docs
```

To check documentation spelling:
```bash
make spelling
```

Sources: [CONTRIBUTING.md:109-116]()

## Common Issues and Troubleshooting

If you encounter issues during development:

1. Check the existing issues and discussions on GitHub
2. For questions, use the [Discussions](https://github.com/PKU-Alignment/safety-gymnasium/discussions) tab
3. For bugs, provide:
   - Safety-Gymnasium version
   - System information
   - Minimal reproducible example
   - Full traceback

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-123](), [.github/ISSUE_TEMPLATE/questions.yml:1-25]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 9 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/documentation.yml](.github/ISSUE_TEMPLATE/documentation.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [Project.md](Project.md)
- [openrl/supports/opendata/utils/opendata_utils.py](openrl/supports/opendata/utils/opendata_utils.py)
- [tests/test_env/test_mpe_env.py](tests/test_env/test_mpe_env.py)
- [tests/test_examples/test_train_cartpole.py](tests/test_examples/test_train_cartpole.py)
- [tests/test_examples/test_train_mpe.py](tests/test_examples/test_train_mpe.py)

</details>



This document provides a comprehensive guide for developers who want to contribute to the OpenRL framework and test their changes. It covers the development workflow, testing infrastructure, and how to write effective tests for OpenRL components. For specific details about the testing framework implementation, see [Testing Framework](#9.1). For information about research projects built with OpenRL, see [Research Projects](#9.2).

## Development Workflow

### Setting Up Development Environment

To start developing with OpenRL, you need to set up a proper development environment:

```bash
# Clone the repository
git clone https://github.com/OpenRL-Lab/openrl.git
cd openrl

# Install in development mode with test dependencies
pip install -e .
pip install -e ".[test]"
```

### Contribution Process

The diagram below illustrates the standard contribution workflow for OpenRL:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Setup Dev Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Make Code Changes"]
    E --> F["Write/Update Tests"]
    F --> G["Run Tests Locally"]
    G --> H{"Tests Pass?"}
    H -- "No" --> F
    H -- "Yes" --> I["Submit Pull Request"]
    I --> J["CI Pipeline Runs Tests"]
    J --> K{"CI Tests Pass?"}
    K -- "No" --> F
    K -- "Yes" --> L["Code Review"]
    L --> M{"Review Approved?"}
    M -- "No" --> E
    M -- "Yes" --> N["Merge to Main"]
```

Sources: [.github/workflows/unit_test.yml:1-43]()

### Issue Reporting

OpenRL provides structured templates for reporting issues:

1. **Bug Reports**: Use the bug report template to provide reproduction steps, error messages, and system information.
2. **Feature Requests**: Use the feature request template to describe and motivate new features.
3. **Documentation Issues**: Use the documentation template to report documentation problems.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-62](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-32](), [.github/ISSUE_TEMPLATE/documentation.yml:1-21]()

## Testing Framework

### Testing Directory Structure

OpenRL's test suite is organized hierarchically by component type:

```mermaid
flowchart TD
    A["tests/"] --> B["test_env/"]
    A --> C["test_examples/"]
    A --> D["Other Test Categories"]
    
    B --> B1["test_mpe_env.py"]
    B --> B2["Other Environment Tests"]
    
    C --> C1["test_train_cartpole.py"]
    C --> C2["test_train_mpe.py"]
    C --> C3["Other Training Tests"]
```

Sources: [tests/test_env/test_mpe_env.py:1-62](), [tests/test_examples/test_train_mpe.py:1-54](), [tests/test_examples/test_train_cartpole.py:1-59]()

### Test Execution

Tests are executed using pytest with various options:

```bash
# Run all tests
pytest tests

# Run specific test category
pytest tests/test_env/

# Run tests with specific marker
pytest tests -m unittest

# Run with coverage reporting
pytest tests --cov=openrl --cov-report=xml
```

### Continuous Integration

OpenRL uses GitHub Actions for continuous integration. The workflow is defined in the unit_test.yml file and runs automatically on pull requests.

```mermaid
flowchart TD
    A["Pull Request"] --> B["GitHub Actions Workflow"]
    B --> C["Setup Python Matrix"]
    C --> D["Python 3.8"]
    C --> E["Python 3.11"]
    
    D --> F["Install Dependencies"]
    E --> F
    
    F --> G["Run pytest"]
    G --> H["Generate Coverage Report"]
    H --> I["Upload to Codecov"]
    
    G --> J{"Tests Pass?"}
    J -- "No" --> K["PR Blocked"]
    J -- "Yes" --> L["PR Ready for Review"]
```

The CI workflow:
1. Runs on Python 3.8 and 3.11
2. Installs OpenRL with test dependencies
3. Executes tests with pytest
4. Generates and uploads coverage reports

Sources: [.github/workflows/unit_test.yml:1-43]()

## Writing Tests for OpenRL

### Test Structure and Markers

Tests in OpenRL use pytest markers for categorization. The most common marker is `@pytest.mark.unittest`:

```python
@pytest.mark.unittest
def test_mpe():
    # Test implementation
```

### Using Fixtures

Fixtures provide reusable test components and parameter configurations:

```mermaid
flowchart LR
    A["@pytest.fixture"] --> B["config"]
    B --> C["create_config_parser()"]
    C --> D["parse_args()"]
    
    E["test_function"] --> F["Takes fixture as parameter"]
    F --> B
    
    G["Configuration Parameters"] --> H["--episode_length"]
    G --> I["--use_recurrent_policy"]
    G --> J["--use_joint_action_loss"]
```

Sources: [tests/test_examples/test_train_mpe.py:15-25](), [tests/test_examples/test_train_cartpole.py:30-36]()

### Testing Environments

Environment tests typically follow this pattern:

```mermaid
flowchart TD
    A["test_mpe_env()"] --> B["make('simple_spread')"]
    B --> C["env.reset()"]
    C --> D["env.step()"]
    D --> E["Assert Environment Properties"]
    E --> F["env.close()"]
    
    G["Environment Properties"] --> H["env.agent_num"]
    G --> I["env.parallel_env_num"]
```

A typical environment test:
1. Creates an environment with `make()`
2. Resets the environment
3. Performs random actions
4. Verifies environment properties
5. Closes the environment

Sources: [tests/test_env/test_mpe_env.py:27-35]()

### Testing Agents and Training

Agent tests verify training and inference functionality:

```mermaid
flowchart TD
    A["test_train_cartpole()"] --> B["make('CartPole-v1')"]
    B --> C["Create PPONet"]
    C --> D["Create PPOAgent"]
    D --> E["agent.train()"]
    E --> F["env.reset()"]
    F --> G["agent.act()"]
    G --> H["env.step()"]
    H --> I["Calculate Reward"]
    I --> J["Assert Performance"]
```

A typical agent test:
1. Creates an environment
2. Initializes a network and agent
3. Trains for a small number of steps
4. Evaluates agent performance
5. Asserts performance meets a threshold

Sources: [tests/test_examples/test_train_cartpole.py:40-54](), [tests/test_examples/test_train_mpe.py:28-50]()

## Research Projects

OpenRL has been used in several research projects. For a detailed list, see [Research Projects](#9.2). Major projects include:

| Project | Description | Paper |
|---------|-------------|-------|
| MQE | Multi-agent Quadruped Environment for MARL | [MQE: Unleashing the Power of Interaction with Multi-agent Quadruped Environment](https://arxiv.org/abs/2403.16015) |
| LLMArena | Framework for evaluating LLM capabilities in dynamic multi-agent environments | [LLMArena: Assessing Capabilities of Large Language Models in Dynamic Multi-Agent Environments](https://arxiv.org/abs/2402.16499) |
| TiZero | RL agent for Google Research Football | [TiZero: Mastering Multi-Agent Football with Curriculum Learning and Self-Play](https://arxiv.org/abs/2302.07515) |
| DGPO | Framework for discovering multiple strategies | [DGPO: Discovering Multiple Strategies with Diversity-Guided Policy Optimization](https://arxiv.org/abs/2207.05631) |

Sources: [Project.md:1-43]()

## Best Practices for Development and Testing

1. **Write Tests First**: Consider writing tests before implementing new features to ensure they meet requirements.

2. **Keep Tests Fast**: Minimize training steps and environment interactions to keep test execution time short.

3. **Test Edge Cases**: Test error handling, boundary conditions, and invalid inputs.

4. **Use Appropriate Markers**: Use markers to categorize tests for selective execution.

5. **Maintain Test Independence**: Each test should be independent and not rely on state from other tests.

6. **Follow Test Naming Conventions**: Name tests with `test_` prefix followed by a descriptive name.

7. **Verify Main APIs**: Ensure core APIs like `make()`, `Agent.train()`, and `Agent.act()` are thoroughly tested.

8. **Use CI for Verification**: Rely on the CI pipeline to catch issues across different Python versions.

Sources: [tests/test_examples/test_train_cartpole.py:40-54](), [tests/test_env/test_mpe_env.py:27-35]()

---


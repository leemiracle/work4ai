<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 9 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/unittest/install_pettingzoo.sh](.github/unittest/install_pettingzoo.sh)
- [.github/workflows/torchrl_stable_tests.yml](.github/workflows/torchrl_stable_tests.yml)
- [benchmarl/environments/magent/common.py](benchmarl/environments/magent/common.py)
- [test/conftest.py](test/conftest.py)
- [test/test_meltingpot.py](test/test_meltingpot.py)

</details>



This document provides an overview of BenchMARL's development infrastructure, testing framework, and continuous integration setup. It covers the testing architecture, CI/CD pipelines, and development workflows for contributors.

For detailed information about the testing framework structure and fixtures, see [Testing Framework](#9.1). For specifics about continuous integration setup and dependency management, see [CI/CD and Dependencies](#9.2).

## Overview

BenchMARL employs a comprehensive testing strategy that validates algorithm implementations across multiple multi-agent environments. The testing framework is built on pytest and includes automated CI/CD pipelines that ensure code quality and compatibility across different environment dependencies.

The development infrastructure supports:
- **Environment-specific testing** for VMAS, PettingZoo, MeltingPot, SMACv2, and MAgent2
- **Algorithm validation** across all supported MARL algorithms
- **Model architecture testing** for various neural network configurations
- **Experiment lifecycle testing** including checkpointing and reloading
- **Automated dependency management** for optional environment packages

## Testing Architecture

### Test Framework Structure

```mermaid
graph TB
    subgraph "Test Configuration"
        conftest["conftest.py<br/>Pytest Fixtures"]
        exp_fixture["experiment_config<br/>ExperimentConfig Fixture"]
        model_fixtures["Model Config Fixtures<br/>mlp_sequence_config<br/>cnn_sequence_config<br/>gnn_sequence_config"]
    end
    
    subgraph "Test Categories"
        algo_tests["test_algorithm.py<br/>Algorithm Tests"]
        model_tests["test_models.py<br/>Model Tests"]
        task_tests["test_task.py<br/>Task Tests"]
        env_tests["Environment Tests<br/>test_vmas.py<br/>test_pettingzoo.py<br/>test_meltingpot.py"]
    end
    
    subgraph "Test Execution"
        pytest_runner["pytest<br/>Test Runner"]
        xvfb["xvfb-run<br/>Virtual Display"]
        coverage["Coverage Reports<br/>XML/HTML Output"]
    end
    
    conftest --> exp_fixture
    conftest --> model_fixtures
    
    exp_fixture --> algo_tests
    exp_fixture --> env_tests
    model_fixtures --> model_tests
    model_fixtures --> env_tests
    
    pytest_runner --> algo_tests
    pytest_runner --> model_tests
    pytest_runner --> task_tests
    pytest_runner --> env_tests
    
    xvfb --> pytest_runner
    pytest_runner --> coverage
```

The testing framework centers around the `conftest.py` file which provides reusable pytest fixtures. The `experiment_config` fixture creates a minimal `ExperimentConfig` with reduced iteration counts and batch sizes for fast testing, while model configuration fixtures provide various neural network architectures for testing different model types.

**Sources:** [test/conftest.py:1-193]()

### Test Execution Patterns

BenchMARL tests follow several key patterns:

| Test Pattern | Purpose | Example Usage |
|--------------|---------|---------------|
| **Parametrized Algorithm Tests** | Validate all algorithms work with specific environments | `@pytest.mark.parametrize("algo_config", algorithm_config_registry.values())` |
| **Environment-Specific Tests** | Test algorithm-environment compatibility | `test_all_algos()` methods in environment test files |
| **Model Architecture Tests** | Validate neural network configurations | Tests with different `SequenceModelConfig` combinations |
| **Experiment Lifecycle Tests** | Test checkpointing and reloading | `test_reloading_trainer()` methods |
| **Parameter Sharing Tests** | Validate shared vs independent parameters | `test_share_policy_params()` methods |

**Sources:** [test/test_meltingpot.py:38-60](), [test/test_meltingpot.py:109-129]()

## CI/CD Pipeline

### Workflow Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        push_main["Push to main"]
        pr_main["Pull Request to main"]
    end
    
    subgraph "Setup Phase"
        setup_python["Setup Python 3.11<br/>actions/setup-python@v3"]
        install_deps["Install Dependencies<br/>install_dependencies.sh"]
    end
    
    subgraph "Environment Installation"
        install_vmas["Install VMAS<br/>install_vmas.sh"]
        install_pettingzoo["Install PettingZoo<br/>install_pettingzoo.sh"]
        install_meltingpot["Install MeltingPot<br/>install_meltingpot.sh"]
    end
    
    subgraph "Test Execution"
        xvfb_run["xvfb-run Virtual Display<br/>-s '-screen 0 1024x768x24'"]
        pytest_cmd["pytest Command<br/>test_algorithm.py<br/>test_models.py<br/>test_task.py<br/>test_pettingzoo.py<br/>test_vmas.py<br/>test_meltingpot.py"]
        coverage_report["Coverage Reports<br/>JUnit XML<br/>Coverage XML/HTML"]
    end
    
    push_main --> setup_python
    pr_main --> setup_python
    
    setup_python --> install_deps
    install_deps --> install_vmas
    install_vmas --> install_pettingzoo
    install_pettingzoo --> install_meltingpot
    
    install_meltingpot --> xvfb_run
    xvfb_run --> pytest_cmd
    pytest_cmd --> coverage_report
```

The CI/CD pipeline runs on Ubuntu and executes a comprehensive test suite covering multiple environments. The workflow uses virtual displays (`xvfb-run`) to handle rendering requirements for environment visualization.

**Sources:** [.github/workflows/torchrl_stable_tests.yml:1-45]()

### Environment-Specific Testing

The CI/CD system installs and tests multiple environment dependencies:

- **PettingZoo**: Multi-agent environments with MPE and SISL support
- **VMAS**: Vectorized multi-agent simulation environments  
- **MeltingPot**: Social interaction scenarios
- **Additional dependencies**: OpenGL support and virtual display drivers

Each environment has dedicated installation scripts that handle specific version requirements and system dependencies.

**Sources:** [.github/unittest/install_pettingzoo.sh:1-5]()

## Test Organization

### Environment Test Structure

Environment-specific tests follow a consistent pattern:

1. **Algorithm Compatibility Tests**: Verify all algorithms work with representative tasks
2. **Task Coverage Tests**: Test algorithm implementations across multiple environment tasks
3. **Model Architecture Tests**: Validate different neural network configurations
4. **Experiment Persistence Tests**: Ensure checkpointing and reloading functionality
5. **Parameter Sharing Tests**: Validate both shared and independent parameter configurations

**Sources:** [test/test_meltingpot.py:25-34](), [test/test_meltingpot.py:131-152]()

### Fixture Configuration

The `conftest.py` file provides several key fixtures:

| Fixture | Purpose | Configuration |
|---------|---------|---------------|
| `experiment_config` | Base experiment configuration | 3 iterations, 100 frames per batch, CSV logging |
| `mlp_sequence_config` | Multi-layer perceptron models | Sequential MLP layers with Tanh activation |
| `cnn_sequence_config` | Convolutional neural networks | CNN followed by MLP layers |
| `gnn_sequence_config` | Graph neural networks | GNN layers with full topology |
| `rnn_sequence_config` | Recurrent neural networks | GRU/LSTM with MLP combinations |

**Sources:** [test/conftest.py:20-50](), [test/conftest.py:53-163]()

## Development Workflow

### Running Tests Locally

Tests can be executed locally using pytest with environment-specific filtering:

```bash
# Run all tests
pytest test/

# Run specific environment tests
pytest test/test_vmas.py
pytest test/test_pettingzoo.py
pytest test/test_meltingpot.py

# Run with coverage
pytest --cov=benchmarl test/
```

### Adding New Tests

When contributing new algorithms or environments:

1. **Add algorithm tests** to `test_algorithm.py`
2. **Create environment-specific test files** following the pattern in existing files
3. **Update CI/CD scripts** if new dependencies are required
4. **Ensure parametrized tests** cover all relevant algorithm-environment combinations

### Environment Conditional Testing

Tests use conditional execution based on environment availability:

```python
@pytest.mark.skipif(not _has_meltingpot, reason="Meltingpot not found")
```

This allows the test suite to run partially when optional dependencies are missing.

**Sources:** [test/test_meltingpot.py:36-37]()

---


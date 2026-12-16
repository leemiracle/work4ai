<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/gpt-neox · page 8 Development and Testing · fetched 2026-11-18 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/.cpu_ci_on_pr.yml](.github/workflows/.cpu_ci_on_pr.yml)
- [.github/workflows/coverity_scan.yml](.github/workflows/coverity_scan.yml)
- [.github/workflows/cpu_ci.yml](.github/workflows/cpu_ci.yml)
- [.github/workflows/cpu_ci_dispatch.yml](.github/workflows/cpu_ci_dispatch.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [tests/common.py](tests/common.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/cpu_tests/docker-compose.yml](tests/cpu_tests/docker-compose.yml)
- [tests/model/test_model_checkpoint.py](tests/model/test_model_checkpoint.py)
- [tests/model/test_model_generation.py](tests/model/test_model_generation.py)
- [tests/model/test_model_instantiation.py](tests/model/test_model_instantiation.py)
- [tests/model/test_model_train.py](tests/model/test_model_train.py)
- [tests/test_configs/test_train_base.yml](tests/test_configs/test_train_base.yml)
- [tests/unit/test_arguments.py](tests/unit/test_arguments.py)
- [tests/unit/test_launcher_scripts.py](tests/unit/test_launcher_scripts.py)

</details>



This page provides information for developers working on GPT-NeoX, covering the testing framework, development workflows, and evaluation procedures. For information about evaluating trained models, see [Evaluation](#8.2).

## Overview of Testing Framework

GPT-NeoX includes a comprehensive testing framework designed to ensure code quality and functionality across different configurations and environments. The testing system is built on pytest and includes specialized fixtures and utilities for distributed testing.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        PyTest["pytest"] --> |extends| DistTest["DistributedTest Class"]
        PyTest --> |extends| DistFixture["DistributedFixture Class"]
        DistTest --> ModelTests["Model Tests"]
        DistTest --> UnitTests["Unit Tests"]
        DistFixture --> SharedFixtures["Shared Test Fixtures"]
    end
    
    subgraph "Test Categories"
        ModelTests --> InstantiationTests["Instantiation Tests"]
        ModelTests --> CheckpointTests["Checkpoint Tests"]
        ModelTests --> TrainingTests["Training Tests"]
        ModelTests --> GenerationTests["Generation Tests"]
        UnitTests --> ArgumentTests["Arguments Tests"]
        UnitTests --> LauncherTests["Launcher Script Tests"]
    end
    
    subgraph "CI Integration"
        GithubActions["GitHub Actions"] --> PRWorkflow["Pull Request Workflow"]
        GithubActions --> CPUTests["CPU Tests Workflow"]
        GithubActions --> CoverityScan["Coverity Scan"]
    end
    
    PRWorkflow --> |runs| PyTest
    CPUTests --> |runs| PyTest
```

Sources: [tests/common.py:182-469](), [.github/workflows/pull_request.yml:1-61](), [.github/workflows/cpu_ci.yml:1-35](), [.github/workflows/coverity_scan.yml:1-62]()

## Distributed Testing Framework

GPT-NeoX implements a specialized distributed testing framework to test code that runs across multiple GPUs and nodes. This is essential for validating the distributed training and inference capabilities of the codebase.

### Core Testing Classes

The testing framework provides two main classes:

1. **DistributedTest**: Base class for tests that need to run in a distributed environment
2. **DistributedFixture**: Base class for pytest fixtures that need to run in a distributed environment

```mermaid
classDiagram
    class DistributedExec {
        +world_size
        +backend
        +init_distributed
        +set_dist_env
        +requires_cuda_env
        +reuse_dist_env
        +_pool_cache
        +exec_timeout
        +run() abstract
        +_launch_procs()
        +_dist_run()
        +_dist_destroy()
        +_close_pool()
    }
    
    class DistributedTest {
        +is_dist_test
        +class_tmpdir
        +run()
        +_get_current_test_func()
    }
    
    class DistributedFixture {
        +is_dist_fixture
        +_pytestfixturefunction
        +__name__
    }
    
    DistributedExec <|-- DistributedTest
    DistributedExec <|-- DistributedFixture
```

Sources: [tests/common.py:182-469](), [tests/conftest.py:66-84]()

### Key Features of the Distributed Testing Framework

- **Multi-process Testing**: Automatically spawns multiple processes to simulate distributed environments
- **Configurable World Size**: Tests can specify the number of processes to launch
- **Backend Selection**: Supports different communication backends (NCCL, MPI, Gloo)
- **Fixture Support**: Works with pytest fixtures and parametrization
- **Skip Propagation**: Allows tests to call `pytest.skip()` inside distributed environments
- **Shared Temporary Directory**: Provides a shared directory for tests to exchange data

Sources: [tests/common.py:182-469](), [tests/conftest.py:66-84]()

## Model Testing

The testing framework includes several test suites specifically designed to test different aspects of model functionality.

### Model Instantiation Tests

These tests verify that models can be instantiated with different configurations.

```mermaid
flowchart TD
    subgraph "Model Instantiation Testing"
        TestParams["Test Parameters"] --> |parametrize| InstantiationTest["test_instantiate()"]
        InstantiationTest --> ModelSetup["model_setup()"]
        ModelSetup --> |creates| Model["DeepSpeedEngine/PipelineEngine"]
        ModelSetup --> |creates| Optimizer["Optimizer"]
        ModelSetup --> |creates| LRScheduler["LR Scheduler"]
        
        OptParams["Optimizer Parameters"] --> |parametrize| OptimizerTest["test_instantiate_optimizers()"]
        OptimizerTest --> ModelSetup
    end
```

The instantiation tests verify:
- Model creation with different parallelism strategies
- Support for various attention mechanisms
- Mixed precision training options
- Different optimizer configurations

Sources: [tests/model/test_model_instantiation.py:1-129]()

### Checkpoint Tests

These tests verify that model checkpoints can be saved and loaded correctly.

```mermaid
flowchart TD
    subgraph "Checkpoint Testing"
        ModelSetup["model_setup()"] --> |creates| Model["Model"]
        ModelSetup --> |creates| Optimizer["Optimizer"]
        ModelSetup --> |creates| LRScheduler["LR Scheduler"]
        
        Model --> |save_checkpoint| Checkpoint["Checkpoint Files"]
        Checkpoint --> |load_checkpoint| ReloadedModel["Reloaded Model"]
        
        ReloadedModel --> |compare parameters| ValidationCheck["Parameter Validation"]
        ValidationCheck --> |assert equal| TestResult["Test Result"]
    end
```

The checkpoint tests verify:
- Checkpoint saving functionality
- Checkpoint loading functionality
- Parameter consistency between saved and loaded models
- Forward pass consistency with loaded models

Sources: [tests/model/test_model_checkpoint.py:1-137]()

### Training Tests

These tests verify that models can be trained and that the loss decreases over time.

```mermaid
flowchart TD
    subgraph "Training Testing"
        TestParams["Test Parameters"] --> |parametrize| TrainingTest["test_model_training_options()"]
        TrainingTest --> RunTrainTest["run_train_test()"]
        RunTrainTest --> |patch| CollectLoss["collect_loss_for_unit_test()"]
        RunTrainTest --> |calls| Train["train.main()"]
        
        Train --> |executes| TrainingLoop["Training Loop"]
        TrainingLoop --> |updates| LossValues["Loss Values"]
        
        LossValues --> |assert decreasing| TestResult["Test Result"]
    end
```

The training tests verify:
- Model training with different configurations
- Loss reduction during training
- Gradient flow through the model
- Optimizer functionality

Sources: [tests/model/test_model_train.py:1-94]()

### Generation Tests

These tests verify that models can generate text correctly.

```mermaid
flowchart TD
    subgraph "Generation Testing"
        TestParams["Test Parameters"] --> |parametrize| GenerationTest["test_train()"]
        GenerationTest --> RunGenerateTest["run_generate_test()"]
        RunGenerateTest --> |calls| GenerateSamples["generate_samples_from_prompt()"]
        
        GenerateSamples --> |produces| Output["Generated Text"]
        Output --> |validate| TestResult["Test Result"]
    end
```

The generation tests verify:
- Text generation with different sampling strategies
- Prompt handling
- Output consistency
- Generation across distributed setups

Sources: [tests/model/test_model_generation.py:1-114]()

## Unit Testing

In addition to model tests, GPT-NeoX includes unit tests for various components of the codebase.

### Arguments Tests

These tests verify that the configuration system works correctly.

```mermaid
flowchart TD
    subgraph "Arguments Testing"
        TestMainConstructor["test_main_constructor()"] --> |calls| ConsumeDeepyArgs["NeoXArgs.consume_deepy_args()"]
        ConsumeDeepyArgs --> |produces| NeoXArgs["NeoXArgs"]
        NeoXArgs --> |calls| GetDeepSpeedMainArgs["get_deepspeed_main_args()"]
        
        TestFromYmls["test_constructor_from_ymls()"] --> |calls| FromYmls["NeoXArgs.from_ymls()"]
        TestFromDict["test_constructor_from_dict()"] --> |calls| FromDict["NeoXArgs.from_dict()"]
    end
```

The arguments tests verify:
- Configuration loading from YAML files
- Configuration loading from dictionaries
- Command-line argument parsing
- Configuration validation

Sources: [tests/unit/test_arguments.py:1-50]()

### Launcher Script Tests

These tests verify that the main launcher scripts work correctly.

```mermaid
flowchart TD
    subgraph "Launcher Script Testing"
        TestPreprocessData["test_preprocess_data()"] --> |calls| PreprocessData["preprocess_data.main()"]
        TestGenerate["test_generate()"] --> |calls| Generate["generate.main()"]
        TestEvaluate["test_evaluate()"] --> |calls| Evaluate["eval.main()"]
        TestFinetune["test_finetuning()"] --> |calls| Train["train.main()"]
        TestTrainLauncher["test_train_launcher()"] --> |calls| Train
    end
```

The launcher script tests verify:
- Data preprocessing functionality
- Text generation functionality
- Model evaluation functionality
- Model fine-tuning functionality
- Training launcher functionality

Sources: [tests/unit/test_launcher_scripts.py:1-121]()

## Running Tests

### Local Test Execution

To run the tests locally, you can use the pytest command:

```bash
# Run all tests
pytest tests

# Run specific test file
pytest tests/model/test_model_instantiation.py

# Run tests with specific marker
pytest tests -m cpu
```

### Test Configuration

The test configuration is defined in `tests/conftest.py`, which sets up the pytest environment and provides hooks for distributed testing.

Key configuration aspects include:
- Environment validation (PyTorch and CUDA versions)
- Distributed test hooks
- Fixture setup

Sources: [tests/conftest.py:1-84]()

## Continuous Integration

GPT-NeoX uses GitHub Actions for continuous integration, with several workflows defined for different testing scenarios.

### Pull Request Workflow

The pull request workflow runs when a pull request is opened or updated. It performs:
- Pre-commit checks (code formatting, linting)
- Documentation updates
- Test execution

```yaml
# Key components of the pull request workflow
- name: pre-commit
  runs: pre-commit/action@v2.0.3
  
- name: update-documentation
  runs: python configs/gen_docs.py
  
- name: run-tests
  runs: pytest --forked tests
```

Sources: [.github/workflows/pull_request.yml:1-61]()

### CPU Tests Workflow

The CPU tests workflow runs tests that don't require GPU acceleration:

```yaml
# Key components of the CPU tests workflow
- name: Install Dependencies
  run: |
    sudo apt-get install libopenmpi-dev -y
    pip install torch==1.8.2 torchvision==0.9.2 torchaudio==0.8.2 --extra-index-url https://download.pytorch.org/whl/lts/1.8/cpu
    pip install -r requirements/requirements.txt
    pip install -r requirements/requirements-dev.txt
    pip install -r requirements/requirements-wandb.txt

- name: Run CPU Tests
  run: PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python pytest tests -m cpu
```

Sources: [.github/workflows/cpu_ci.yml:1-35](), [.github/workflows/cpu_ci_dispatch.yml:1-21](), [.github/workflows/.cpu_ci_on_pr.yml:1-20]()

### Coverity Scan

The Coverity Scan workflow performs static code analysis to identify potential issues:

```yaml
# Key components of the Coverity Scan workflow
- name: Coverity Scan and Upload
  run: |
    $GITHUB_WORKSPACE/coverity/bin/cov-build --dir $GITHUB_WORKSPACE/cov-int --no-command --fs-capture-search ./
    tar caf build-results.bz2 cov-int
    curl --form token=$COVERITY_TOKEN \
      --form email=$COV_USER \
      --form file=@build-results.bz2 \
      --form version="${{ inputs.build_version }}" \
      --form description="${{ inputs.build_description }}" \
      https://scan.coverity.com/builds?project=$COVERITY_PROJECT
```

Sources: [.github/workflows/coverity_scan.yml:1-62]()

## Test Utilities

The testing framework provides several utilities to simplify test development.

### Model Setup

The `model_setup` function creates a model, optimizer, and learning rate scheduler for testing:

```python
def model_setup(yaml_list=None, param_dict=None, clear_data=True):
    # Initialize model, optimizer, and learning rate scheduler
    # Return model, optimizer, lr_scheduler, args_loaded
```

Sources: [tests/common.py:476-515]()

### Parameter Generation

The `parametrize` function generates test parameters for parametrized tests:

```python
def parametrize(params_to_test: dict, max_tests: int = 50, seed: int = None, with_names=True):
    # Generate test parameters from dictionary
    # Return list of parameter dictionaries
```

Sources: [tests/common.py:574-619]()

## Development Best Practices

When developing for GPT-NeoX, consider the following best practices:

1. **Write Tests**: Add tests for new functionality to ensure it works correctly
2. **Run Tests Locally**: Run tests locally before submitting a pull request
3. **Use Distributed Testing**: Use the distributed testing framework for code that runs in a distributed environment
4. **Parametrize Tests**: Use parametrization to test multiple configurations
5. **Check CI Results**: Review CI results for your pull requests

## Test Configuration

The base test configuration is defined in `tests/test_configs/test_train_base.yml`, which provides a minimal configuration for testing:

| Parameter | Value | Description |
|-----------|-------|-------------|
| pipe_parallel_size | 0 | Pipeline parallelism size |
| model_parallel_size | 1 | Model parallelism size |
| num_layers | 2 | Number of transformer layers |
| hidden_size | 192 | Hidden size |
| num_attention_heads | 6 | Number of attention heads |
| seq_length | 1024 | Sequence length |
| train_micro_batch_size_per_gpu | 4 | Batch size per GPU |
| checkpoint_activations | true | Whether to checkpoint activations |
| fp16.enabled | true | Whether to use FP16 |

Sources: [tests/test_configs/test_train_base.yml:1-119]()

## Docker-based Testing

GPT-NeoX provides Docker-based testing capabilities, which can be useful for ensuring consistent test environments:

```yaml
# Docker Compose configuration for CPU tests
version: '3'
services:
  gpt-neox:
    image: gpt-neox
    build:
      context: .
      dockerfile: Dockerfile
    volumes:
      - ${NEOX_DATA_PATH}:/home/mchorse/data
      - ${NEOX_CHECKPOINT_PATH}:/home/mchorse/chk
      - .:/home/mchorse/gpt-neox
```

Sources: [tests/cpu_tests/docker-compose.yml:1-22]()

## Summary

The GPT-NeoX testing framework provides comprehensive tools for validating the functionality of the codebase. By using distributed testing, parametrization, and continuous integration, it ensures that the code works correctly across different configurations and environments.

When developing for GPT-NeoX, make use of these testing tools to ensure your contributions maintain the quality and reliability of the codebase.

---


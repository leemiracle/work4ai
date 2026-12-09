<!-- source: DeepWiki mcp.deepwiki.com · repo databricks/megablocks · page 7 Development and Testing · fetched 2026-11-28 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-gpu.yaml](.github/workflows/pr-gpu.yaml)
- [Dockerfile](Dockerfile)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of the development environment, testing framework, and continuous integration/continuous deployment (CI/CD) pipeline for the MegaBlocks library. It covers how to set up your development environment, run tests, and understand the automated testing workflow that ensures code quality and reliability.

For information about integrating MegaBlocks with Megatron-LM for training, see [Megatron-LM Integration](#6.1).

## Development Environment

MegaBlocks development primarily uses a Docker-based environment to ensure consistent dependencies across development setups, particularly for GPU access. The environment is configured to support the high-performance computing requirements needed for Mixture of Experts model development and testing.

### Environment Setup Diagram

```mermaid
flowchart TD
    docker["Dockerfile Base:
    nvcr.io/nvidia/pytorch:23.09-py3"] --> env["MegaBlocks Environment"]
    
    env --> deps["Dependencies:
    - stanford-stk>=0.0.6
    - triton==2.1.0
    - flash-attn"]
    
    env --> path["PYTHONPATH Setting:
    /mount/megablocks/third_party/Megatron-LM"]
    
    env --> workDir["Working Directory:
    /mount/megablocks"]
```

Sources: [Dockerfile:1-9](), [requirements.txt:1-3]()

### Setting Up Development Environment

To set up your development environment for MegaBlocks:

1. Ensure you have Docker and NVIDIA Container Toolkit installed
2. Build the Docker image:
   ```bash
   docker build -t megablocks-dev .
   ```
3. Run the container with GPU access:
   ```bash
   docker run --gpus all -it -v $(pwd):/mount/megablocks megablocks-dev
   ```

When working within the container, the code will be mounted at `/mount/megablocks` with all necessary dependencies pre-installed.

Sources: [Dockerfile:1-9]()

## Testing Framework

MegaBlocks uses pytest as its primary testing framework. Tests are organized to verify functionality at both unit and integration levels, with specific focus on GPU-dependent operations.

### Test Organization

```mermaid
flowchart TD
    subgraph "MegaBlocks Testing"
        pytest["pytest Test Suite"] --> gpu["GPU Tests (-m gpu marker)"]
        pytest --> cpu["CPU Tests"]
        
        gpu --> single["Single-GPU Tests"]
        gpu --> multi["Multi-GPU Tests"]
        
        single --> layer["Layer Tests (MoE, dMoE)"]
        single --> ops["Operation Tests (Sparse, GroupedGEMM)"]
        
        multi --> mp["Model Parallelism Tests"]
        multi --> dt["Distributed Training Tests"]
    end
```

Sources: [.github/workflows/pr-gpu.yaml:42-44]()

### Running Tests

To run the MegaBlocks test suite:

1. **Running all tests with coverage**:
   ```bash
   coverage run -m pytest tests
   ```

2. **Running only GPU tests**:
   ```bash
   coverage run -m pytest tests -m gpu
   ```

3. **Running specific test categories**:
   ```bash
   pytest tests/path/to/test_file.py
   ```

The testing system is configured to work with various GPU configurations, from single GPU to multi-GPU setups, enabling thorough testing of model parallelism features.

Sources: [.github/workflows/pr-gpu.yaml:42-44]()

## CI/CD Pipeline

MegaBlocks implements a continuous integration pipeline using GitHub Actions. The workflow automatically tests code changes on GPU infrastructure to ensure changes don't break existing functionality.

### CI Workflow Architecture

```mermaid
flowchart TD
    trigger["GitHub Actions Trigger
    (pr-gpu.yaml)"] --> workflow["pr-gpu Workflow"]
    
    workflow --> matrix["Test Matrix Strategy"]
    matrix --> job1["pytest-gpu Job: python3.11-pytorch2.6.0-gpus1"]
    matrix --> job2["pytest-gpu Job: python3.11-pytorch2.6.0-gpus2"]
    
    job1 --> action["mosaicml/ci-testing@v0.3.5 Action"]
    job2 --> action
    
    action --> testCmd["Test Command:
    coverage run -m pytest tests -m gpu"]
```

Sources: [.github/workflows/pr-gpu.yaml:1-47]()

### CI Configuration Details

The CI pipeline runs on GitHub's infrastructure with the following configurations:

| Configuration | Details |
|---------------|---------|
| Trigger Events | Push to main/release branches, PR to main/release, Manual workflow dispatch |
| Environment | Ubuntu with NVIDIA GPU access |
| Test Matrix | Python 3.11 with PyTorch 2.6.0 on 1 GPU<br>Python 3.11 with PyTorch 2.6.0 on 2 GPUs |
| Container | mosaicml/pytorch:2.6.0_cu124-python3.11-ubuntu22.04 |
| Test Command | `coverage run -m pytest tests -m gpu` |
| Timeout | 3600 seconds (1 hour) |
| Concurrency | Group by workflow and PR number/ref, cancel in progress for non-main branches |

Sources: [.github/workflows/pr-gpu.yaml:2-31](), [.github/workflows/pr-gpu.yaml:32-47]()

## Integration with Development Tools

MegaBlocks leverages several external tools to facilitate development and testing:

```mermaid
flowchart LR
    subgraph "Development & Testing Tools"
        github["GitHub Actions"] --> cicd["pr-gpu.yaml Workflow"]
        pytest["pytest"] --> testing["Test Framework"]
        coverage["Coverage.py"] --> cov["Code Coverage"]
        docker["Docker"] --> env["Environment Isolation"]
    end
    
    subgraph "External Integrations"
        mosaicml["mosaicml/ci-testing Action"] --> gpu["GPU Test Infrastructure"]
        megatron["Megatron-LM"] --> training["Model Training Integration"]
    end
    
    cicd --- testing
    testing --- cov
    cicd --- gpu
    env --- training
```

Sources: [.github/workflows/pr-gpu.yaml:33-47](), [Dockerfile:7]()

## Development Workflow

For contributing to MegaBlocks, the recommended workflow is:

1. Fork the repository and create a feature branch
2. Set up the development environment using Docker
3. Implement the feature or fix with appropriate tests
4. Ensure tests pass locally before submitting a PR
5. Submit a PR to the main branch
6. The CI pipeline will automatically run tests
7. Address any issues flagged by the CI process
8. Once approved, changes will be merged into the main branch

### Workflow Execution

```mermaid
flowchart LR
    setup["1. Setup Environment
    (Docker)"] --> develop["2. Implement Feature"]
    develop --> test["3. Run Local Tests
    (pytest -m gpu)"]
    test --> pr["4. Create Pull Request"]
    pr --> ci["5. CI Execution
    (pr-gpu.yaml)"]
    ci --> review["6. Code Review"]
    review --> merge["7. Merge to main"]
```

Sources: [.github/workflows/pr-gpu.yaml:2-14]()

## Key Test Dependencies

The MegaBlocks testing infrastructure relies on several key dependencies:

| Dependency | Purpose | Source |
|------------|---------|--------|
| pytest | Test framework | pr-gpu.yaml |
| coverage | Code coverage measurement | pr-gpu.yaml:42 |
| MosaicML CI Testing | GPU infrastructure access | pr-gpu.yaml:34 |
| PyTorch 2.6.0 | Deep learning framework | pr-gpu.yaml:24-31 |
| CUDA 12.4 | GPU computation | pr-gpu.yaml:27 |

Sources: [.github/workflows/pr-gpu.yaml:22-47]()

## Summary

The MegaBlocks development and testing infrastructure is designed to support efficient, GPU-accelerated development of Mixture of Experts models. The Docker-based development environment ensures consistency, while the pytest framework provides comprehensive testing capabilities. The GitHub Actions CI pipeline automatically verifies code changes on GPU hardware, maintaining code quality throughout the development process.

---


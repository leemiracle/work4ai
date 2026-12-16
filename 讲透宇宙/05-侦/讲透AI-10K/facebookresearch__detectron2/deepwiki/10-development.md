<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 10 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install_linux_gpu_dep/action.yml](.github/actions/install_linux_gpu_dep/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [docker/Dockerfile](docker/Dockerfile)

</details>



This page covers the development infrastructure, testing framework, and tools for contributing to Detectron2. It provides guidance on setting up development environments, running tests, and understanding the codebase's development practices.

For information about CI/CD pipelines and Docker environments, see [CI/CD and Docker](#11.1).

## Development Environment Setup

Detectron2 provides multiple ways to set up development environments, with support for both local development and containerized environments.

### Local Development Setup

The primary development setup involves building Detectron2 from source with development dependencies. The build process includes compiling custom CUDA kernels and C++ extensions that are essential for performance.

```bash
# Install with development dependencies
pip install -e .[all]

# Verify installation and collect environment info
python -m detectron2.utils.collect_env
```

### Docker Development Environment

A containerized development environment is available that includes all necessary dependencies and CUDA support. The Docker setup creates a non-root user environment suitable for development work.

**Docker Development Environment**
```mermaid
graph TD
    A["nvidia/cuda:11.1.1-cudnn8-devel-ubuntu18.04"] --> B["System Dependencies<br/>python3-opencv, git, ninja-build"]
    B --> C["User Setup<br/>appuser (non-root)"]
    C --> D["Python Environment<br/>pip, torch, torchvision"]
    D --> E["Detectron2 Build<br/>FORCE_CUDA=1"]
    E --> F["Development Ready<br/>detectron2_repo"]
```

Sources: [docker/Dockerfile:1-48]()

## Testing Infrastructure

Detectron2 employs a comprehensive testing framework that covers unit tests, integration tests, and cross-platform compatibility testing.

### Test Organization

The testing infrastructure is organized into several categories:

| Test Category | Location | Purpose |
|---------------|----------|---------|
| Layer Tests | `tests/layers/` | Test custom layers and operations |
| Data Tests | `tests/data/` | Test data loading and processing |
| Model Tests | `tests/modeling/` | Test model architectures |
| Integration Tests | `tests/` | End-to-end functionality tests |

### Test Execution Framework

The test suite uses `pytest` with parallel execution support through `pytest-xdist`. Tests are designed to work across different platforms and GPU configurations.

**Testing Pipeline Architecture**
```mermaid
graph TB
    A["Test Discovery<br/>pytest"] --> B["Platform Matrix<br/>Linux/macOS/Windows"]
    B --> C["PyTorch Version Matrix<br/>1.13.1, 2.2.2"]
    C --> D["Execution Environment"]
    
    D --> E["CPU Tests<br/>ubuntu-latest"]
    D --> F["GPU Tests<br/>4-core-ubuntu-gpu-t4"]
    D --> G["macOS Tests<br/>macos-latest"]
    D --> H["Windows Tests<br/>windows-latest"]
    
    E --> I["Test Results<br/>pytest-xdist -n 4"]
    F --> I
    G --> I
    H --> I
```

Sources: [.github/workflows/workflow.yml:10-243](), [tests/layers/test_blocks.py:16-52](), [tests/data/test_coco.py:77-140]()

### Key Test Utilities

The testing framework includes specialized utilities for testing computer vision models:

- **Dataset Testing**: Mock datasets and COCO format validation in [tests/data/test_coco.py:14-75]()
- **Layer Testing**: Custom layer validation including FP16 support in [tests/layers/test_blocks.py:25-41]()
- **Evaluation Testing**: Metric computation and API compatibility testing in [tests/data/test_coco_evaluation.py:20-125]()

## Code Quality and Linting

Detectron2 enforces code quality through automated linting and formatting tools integrated into the CI pipeline.

### Linting Tools Configuration

| Tool | Version | Purpose |
|------|---------|---------|
| `flake8` | 6.1.0 | Style guide enforcement |
| `isort` | 4.3.21 | Import sorting |
| `black` | 24.4.2 | Code formatting |

### Code Quality Pipeline

The linting process runs on every pull request and commit to ensure consistent code style:

```bash
# Import sorting check
isort -c -sp .

# Code formatting check  
black -l 100 --check .

# Style guide enforcement
flake8 .
```

Sources: [.github/workflows/workflow.yml:28-34]()

## Distributed Development Tools

Detectron2 provides robust utilities for developing and testing distributed training scenarios.

### Multi-Process Launch System

The `launch` function in `detectron2.engine.launch` provides a unified interface for starting multi-process training jobs with proper process group initialization.

**Distributed Launch Architecture**
```mermaid
graph TD
    A["launch()<br/>detectron2.engine.launch"] --> B{"World Size > 1?"}
    B -->|Yes| C["mp.start_processes<br/>_distributed_worker"]
    B -->|No| D["main_func(*args)"]
    
    C --> E["Process Initialization"]
    E --> F["dist.init_process_group<br/>NCCL/GLOO backend"]
    F --> G["comm.create_local_process_group<br/>Per-machine groups"]
    G --> H["torch.cuda.set_device<br/>GPU assignment"]
    H --> I["comm.synchronize<br/>Barrier sync"]
    I --> J["main_func(*args)"]
```

Sources: [detectron2/engine/launch.py:27-124]()

### Communication Utilities

The `detectron2.utils.comm` module provides distributed communication primitives that abstract PyTorch's distributed operations:

- **Process Group Management**: Functions like `get_world_size()`, `get_rank()`, and `get_local_rank()` in [detectron2/utils/comm.py:21-99]()
- **Data Gathering**: `all_gather()` and `gather()` for collecting data across processes in [detectron2/utils/comm.py:138-193]()
- **Synchronization**: `synchronize()` for barrier operations in [detectron2/utils/comm.py:106-124]()

### Distributed Batch Normalization

For distributed training development, Detectron2 includes `NaiveSyncBatchNorm` as a reference implementation that handles edge cases in distributed batch normalization:

```python
# Custom sync BN for development/debugging
NaiveSyncBatchNorm(channels, stats_mode="N")
```

Sources: [detectron2/layers/batch_norm.py:200-284]()

## Development Configuration

### Test Dataset Preparation

For development and testing, Detectron2 provides a script to download minimal test datasets:

```bash
# Download COCO val2017_100 (100 images subset)
./datasets/prepare_for_tests.sh
```

This creates a lightweight dataset for rapid testing and development iterations.

### Environment Variables

Key environment variables for development:

| Variable | Purpose |
|----------|---------|
| `DETECTRON2_DATASETS` | Path to test datasets |
| `FORCE_CUDA` | Force CUDA compilation in Docker |
| `TORCH_CUDA_ARCH_LIST` | CUDA architectures to build for |
| `FVCORE_CACHE` | Model cache directory |

Sources: [datasets/prepare_for_tests.sh:1-32](), [.github/workflows/workflow.yml:50-52]()

## Debugging and Development Utilities

### Environment Collection

The `detectron2.utils.collect_env` module provides comprehensive environment information for debugging:

```bash
python -m detectron2.utils.collect_env
```

This collects information about Python version, PyTorch installation, CUDA setup, and Detectron2 configuration.

### Batch Normalization Debugging

The codebase includes utilities for converting between different batch normalization types during development:

- `FrozenBatchNorm2d.convert_frozen_batchnorm()` for freezing BN layers
- `FrozenBatchNorm2d.convert_frozenbatchnorm2d_to_batchnorm2d()` for quantization compatibility

Sources: [detectron2/layers/batch_norm.py:102-166]()

This development infrastructure ensures robust, reproducible development workflows while supporting the complex requirements of computer vision model development and distributed training.

---


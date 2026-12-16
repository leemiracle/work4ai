<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 7 Testing and Benchmarking · fetched 2026-11-17 -->

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/torchbench.yml](.github/workflows/torchbench.yml)
- [pytorch_blade/benchmark/TorchBench/requirements_cuda.txt](pytorch_blade/benchmark/TorchBench/requirements_cuda.txt)
- [pytorch_blade/tests/disc/test_dynamo.py](pytorch_blade/tests/disc/test_dynamo.py)
- [pytorch_blade/torch_blade/__init__.py](pytorch_blade/torch_blade/__init__.py)
- [pytorch_blade/torch_blade/dynamo/__init__.py](pytorch_blade/torch_blade/dynamo/__init__.py)
- [pytorch_blade/torch_blade/dynamo/monkey_patch.py](pytorch_blade/torch_blade/dynamo/monkey_patch.py)
- [scripts/ci/deploy_docker.sh](scripts/ci/deploy_docker.sh)
- [scripts/ci/test_pytorch_blade.sh](scripts/ci/test_pytorch_blade.sh)

</details>



This document covers the comprehensive testing and benchmarking infrastructure for BladeDISC, including unit test frameworks, performance benchmarking systems, and continuous integration pipelines. The testing system validates both correctness and performance across multiple hardware targets and framework integrations.

For information about development tools and debugging utilities, see [Development Tools](#8). For build system configuration and environment setup, see [Build System](#6).

## Testing Infrastructure Overview

The BladeDISC testing infrastructure consists of three main components: unit testing for correctness validation, performance benchmarking through TorchBench integration, and continuous integration pipelines for automated testing across multiple configurations.

```mermaid
graph TB
    subgraph "Testing Components"
        UT["Unit Tests<br/>pytorch_blade/tests/"]
        PT["Performance Tests<br/>TorchBench Integration"]
        IT["Integration Tests<br/>End-to-End Validation"]
    end
    
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions<br/>.github/workflows/"]
        DOCKER["Docker Infrastructure<br/>Multi-arch Support"]
        MATRIX["Build Matrix<br/>Multiple Configurations"]
    end
    
    subgraph "Benchmarking System"
        TB["TorchBench Suite<br/>pytorch_blade/benchmark/"]
        PERF["Performance Metrics<br/>Speedup Validation"]
        REG["Regression Detection<br/>Automated Monitoring"]
    end
    
    subgraph "Test Execution"
        CUDA_TEST["CUDA Testing<br/>GPU Validation"]
        CPU_TEST["CPU Testing<br/>x86/AArch64"]
        CROSS_TEST["Cross-Platform<br/>Multi-backend"]
    end
    
    UT --> GHA
    PT --> TB
    IT --> GHA
    
    GHA --> DOCKER
    DOCKER --> MATRIX
    
    TB --> PERF
    PERF --> REG
    
    MATRIX --> CUDA_TEST
    MATRIX --> CPU_TEST
    MATRIX --> CROSS_TEST
```

Sources: [.github/workflows/torchbench.yml:1-58](), [scripts/ci/test_pytorch_blade.sh:1-82](), [pytorch_blade/tests/disc/test_dynamo.py:1-36]()

## Unit Testing Framework

The unit testing framework validates core functionality across different components of BladeDISC, with particular focus on MLIR transformations, Dynamo integration, and backend compatibility.

### Test Structure and Organization

Unit tests are organized in the `pytorch_blade/tests/` directory with specialized test cases for different subsystems:

| Test Category | Purpose | Key Classes |
|---------------|---------|-------------|
| DISC Tests | Core compiler functionality | `DiscTestCase` |
| Dynamo Tests | PyTorch Dynamo integration | `TestDynamoCapture` |
| Backend Tests | Hardware-specific validation | Platform-specific test suites |
| Integration Tests | End-to-end workflows | Cross-component validation |

```mermaid
graph TB
    subgraph "Test Categories"
        DISC_TEST["DISC Core Tests<br/>test_disc/"]
        DYNAMO_TEST["Dynamo Tests<br/>test_dynamo.py"]
        BACKEND_TEST["Backend Tests<br/>Platform Validation"]
        E2E_TEST["End-to-End Tests<br/>Integration Validation"]
    end
    
    subgraph "Test Infrastructure"
        BASE_CLASS["DiscTestCase<br/>Base Test Class"]
        SKIP_DECORATOR["skipTorchLT<br/>Version Compatibility"]
        UNITTEST["unittest.TestCase<br/>Standard Framework"]
    end
    
    subgraph "Test Execution"
        PYTEST["pytest Runner<br/>Test Discovery"]
        BAZEL_TEST["bazel test<br/>Build Integration"]
        CI_RUNNER["CI Test Execution<br/>Automated Validation"]
    end
    
    DISC_TEST --> BASE_CLASS
    DYNAMO_TEST --> BASE_CLASS
    BACKEND_TEST --> BASE_CLASS
    E2E_TEST --> BASE_CLASS
    
    BASE_CLASS --> UNITTEST
    SKIP_DECORATOR --> UNITTEST
    
    UNITTEST --> PYTEST
    PYTEST --> BAZEL_TEST
    BAZEL_TEST --> CI_RUNNER
```

Sources: [pytorch_blade/tests/disc/test_dynamo.py:15-36](), [pytorch_blade/tests/disc/testing_base.py]()

### Dynamo Integration Testing

The Dynamo testing validates PyTorch 2.0+ integration and backend registration functionality. The `TestDynamoCapture` class specifically tests graph capture and compilation workflows:

```python
# Example test structure from test_dynamo.py
@skipTorchLT("2.0.0")
class TestDynamoCapture(DiscTestCase):
    def test_capture(self):
        import torch._dynamo as dynamo
        import torch_blade.dynamo
        explain_out = dynamo.explain(func1, b=torch.rand([2]))
```

The test validates that the DISC backend is properly registered with PyTorch's Dynamo system and can capture computational graphs for compilation.

Sources: [pytorch_blade/tests/disc/test_dynamo.py:24-33]()

## Performance Benchmarking with TorchBench

BladeDISC integrates with TorchBench, the official PyTorch benchmarking suite, to provide comprehensive performance validation and regression detection across a wide range of deep learning models.

### TorchBench Integration Architecture

```mermaid
graph TB
    subgraph "TorchBench Infrastructure"
        TB_SUITE["TorchBench Suite<br/>Official PyTorch Benchmarks"]
        MODEL_ZOO["Model Zoo<br/>Representative Workloads"]
        METRICS["Performance Metrics<br/>Latency/Throughput"]
    end
    
    subgraph "BladeDISC Integration"
        TORCH_BENCH_RUNNER["torch_bench_gpu.sh<br/>Benchmark Executor"]
        CONFIG_SETS["Configuration Sets<br/>tiny/partial/full"]
        BLADE_BACKEND["TorchBlade Backend<br/>optimize() Integration"]
    end
    
    subgraph "Execution Modes"
        TINY_MODE["Tiny Mode<br/>Quick Validation"]
        PARTIAL_MODE["Partial Mode<br/>Daily Testing"]
        FULL_MODE["Full Mode<br/>Weekly Comprehensive"]
    end
    
    subgraph "Result Processing"
        PERF_ANALYSIS["Performance Analysis<br/>Speedup Calculation"]
        REGRESSION_CHECK["Regression Detection<br/>RELATED_DIFF_PERCENT"]
        REPORT_GEN["Report Generation<br/>CI Integration"]
    end
    
    TB_SUITE --> MODEL_ZOO
    MODEL_ZOO --> METRICS
    
    TORCH_BENCH_RUNNER --> CONFIG_SETS
    CONFIG_SETS --> BLADE_BACKEND
    BLADE_BACKEND --> TB_SUITE
    
    CONFIG_SETS --> TINY_MODE
    CONFIG_SETS --> PARTIAL_MODE
    CONFIG_SETS --> FULL_MODE
    
    METRICS --> PERF_ANALYSIS
    PERF_ANALYSIS --> REGRESSION_CHECK
    REGRESSION_CHECK --> REPORT_GEN
```

Sources: [.github/workflows/torchbench.yml:23-38](), [pytorch_blade/benchmark/TorchBench/requirements_cuda.txt:1-9]()

### Benchmark Execution Modes

The TorchBench integration supports three execution modes with different scopes and scheduling:

| Mode | Schedule | Scope | Timeout | Environment Variable |
|------|----------|-------|---------|---------------------|
| Tiny | Manual dispatch | Quick validation | Default | `tiny` |
| Partial | Daily (11:30 PM UTC+8) | Subset of models | Default | `partial` |
| Full | Weekly Friday | Complete suite | 72 hours | `full` |

The benchmark execution uses the following command pattern:
```bash
bash ./pytorch_blade/benchmark/TorchBench/torch_bench_gpu.sh cuda {mode}
```

Where `{mode}` is one of `tiny`, `partial`, or `full`.

Sources: [.github/workflows/torchbench.yml:13-57]()

### Performance Regression Detection

The benchmarking system includes automated regression detection through the `RELATED_DIFF_PERCENT` environment variable, which sets acceptable performance variation thresholds. This enables continuous monitoring of performance characteristics across code changes.

Sources: [.github/workflows/torchbench.yml:22-37]()

## Continuous Integration Pipeline

The CI/CD pipeline orchestrates automated testing across multiple configurations, platforms, and hardware targets using GitHub Actions and Docker-based infrastructure.

### CI Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        SCHEDULE["Scheduled Jobs<br/>Cron-based Execution"]
        DISPATCH["Manual Dispatch<br/>workflow_dispatch"]
        PR_EVENT["Pull Request<br/>Code Validation"]
    end
    
    subgraph "Workflow Orchestration"
        REUSABLE["Reusable Workflow<br/>.github/workflows/reusable.yml"]
        TORCHBENCH_WF["TorchBench Workflow<br/>.github/workflows/torchbench.yml"]
        TEST_WF["Test Workflow<br/>CI Validation"]
    end
    
    subgraph "Execution Environment"
        DOCKER_IMG["Docker Images<br/>bladedisc/bladedisc:*"]
        GPU_BENCH["GPU Bench Device<br/>gpu-bench"]
        BUILD_MATRIX["Build Matrix<br/>Multi-configuration"]
    end
    
    subgraph "Test Execution"
        PYTORCH_TEST["PyTorch Blade Tests<br/>test_pytorch_blade.sh"]
        BENCHMARK_EXEC["Benchmark Execution<br/>TorchBench Integration"]
        DEPLOY_CHECK["Deployment Validation<br/>Docker Push"]
    end
    
    SCHEDULE --> TORCHBENCH_WF
    DISPATCH --> TORCHBENCH_WF
    PR_EVENT --> TEST_WF
    
    TORCHBENCH_WF --> REUSABLE
    TEST_WF --> REUSABLE
    
    REUSABLE --> DOCKER_IMG
    DOCKER_IMG --> GPU_BENCH
    GPU_BENCH --> BUILD_MATRIX
    
    BUILD_MATRIX --> PYTORCH_TEST
    BUILD_MATRIX --> BENCHMARK_EXEC
    BUILD_MATRIX --> DEPLOY_CHECK
```

Sources: [.github/workflows/torchbench.yml:5-57](), [scripts/ci/test_pytorch_blade.sh:14-82]()

### Docker-based Testing Infrastructure

The testing infrastructure leverages Docker containers for reproducible and isolated test environments. Key components include:

- **Base Images**: `bladedisc/bladedisc:latest-runtime-torch-pre-cu118` for CUDA environments
- **Specialized Containers**: Built using `docker/cronjobs/Dockerfile.torch.bench`
- **Hardware Access**: `--gpus all` flag for GPU testing
- **Administrative Privileges**: `--cap-add=SYS_ADMIN` for system-level testing

Sources: [.github/workflows/torchbench.yml:18-41](), [scripts/ci/deploy_docker.sh:25-63]()

### Build and Test Pipeline

The CI test pipeline follows this sequence:

1. **Environment Setup**: Virtual environment creation and dependency installation
2. **Build Process**: Bazel-based compilation with cache management
3. **Test Execution**: Unit tests and integration validation
4. **Artifact Generation**: Wheel file creation and deployment
5. **Performance Validation**: TorchBench execution and regression checking

```mermaid
graph LR
    subgraph "Build Pipeline"
        ENV_SETUP["virtualenv Creation<br/>Dependency Installation"]
        BAZEL_BUILD["Bazel Build<br/>pytorch_blade/"]
        WHEEL_GEN["Wheel Generation<br/>dist/torch_blade*.whl"]
    end
    
    subgraph "Test Pipeline"
        UNIT_TEST["Unit Test Execution<br/>pytest/unittest"]
        INTEGRATION["Integration Testing<br/>End-to-end Validation"]
        BENCHMARK["Benchmark Execution<br/>TorchBench Integration"]
    end
    
    subgraph "Deployment"
        ARTIFACT_STORE["Artifact Storage<br/>build/ Directory"]
        DOCKER_PUSH["Docker Push<br/>Registry Deployment"]
        RESULT_REPORT["Result Reporting<br/>CI Status"]
    end
    
    ENV_SETUP --> BAZEL_BUILD
    BAZEL_BUILD --> WHEEL_GEN
    WHEEL_GEN --> UNIT_TEST
    
    UNIT_TEST --> INTEGRATION
    INTEGRATION --> BENCHMARK
    
    BENCHMARK --> ARTIFACT_STORE
    ARTIFACT_STORE --> DOCKER_PUSH
    DOCKER_PUSH --> RESULT_REPORT
```

Sources: [scripts/ci/test_pytorch_blade.sh:47-82]()

## Cross-Platform Testing Support

The testing infrastructure supports multiple architectures and configurations through conditional logic and environment-specific optimizations:

### Architecture-Specific Testing

- **x86_64**: Standard testing with full feature support
- **AArch64**: Specialized configuration with protobuf version constraints
- **CUDA Variants**: Multiple CUDA version support (cu110, cu118)
- **TensorRT Integration**: Optional TensorRT static linking support

The build script handles architecture detection and applies appropriate configurations:

```bash
arch=`uname -p`
if [[ $arch == "aarch64" ]]; then
  python -m pip install protobuf==3.20.1
fi
```

Sources: [scripts/ci/test_pytorch_blade.sh:60-66]()

### Version Compatibility Testing

The system supports testing across multiple PyTorch versions through the `TORCH_BLADE_CI_BUILD_TORCH_VERSION` environment variable, with special handling for different version ranges:

- PyTorch 1.11.x - 1.13.x: Includes torch_quant testing
- PyTorch 2.0+: Dynamo backend testing
- NGC Containers: System-site-packages integration

Sources: [scripts/ci/test_pytorch_blade.sh:51-79]()

---


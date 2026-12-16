<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/text-generation-inference · page 7 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/ci_build.yaml](.github/workflows/ci_build.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [Dockerfile](Dockerfile)
- [Dockerfile_amd](Dockerfile_amd)
- [Dockerfile_intel](Dockerfile_intel)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [integration-tests/conftest.py](integration-tests/conftest.py)
- [nix/crate-overrides.nix](nix/crate-overrides.nix)
- [nix/overlay.nix](nix/overlay.nix)
- [nix/server.nix](nix/server.nix)
- [rust-toolchain.toml](rust-toolchain.toml)
- [server/Makefile](server/Makefile)
- [server/text_generation_server/utils/kernels.py](server/text_generation_server/utils/kernels.py)

</details>



This page provides resources and guidance for developers working on Text Generation Inference (TGI). It covers the development environment setup, testing infrastructure, and CI/CD pipeline processes. For deployment information, see [Deployment](#5), and for detailed architecture, see [System Architecture](#2).

## Development Setup

### Prerequisites

To develop TGI, you'll need:

- Rust toolchain (1.85.1+)
- Python 3.11+
- CUDA toolkit (12.8+ recommended for most backends)
- CMake 3.20+
- Ninja build system
- Docker (for containerized testing)

Different hardware backends have additional requirements:

| Backend | Additional Requirements |
|---------|-------------------------|
| CUDA | NVIDIA CUDA 12.8+, cuDNN |
| ROCm | AMD ROCm 5.6+ |
| TensorRT-LLM | TensorRT 10.8+, OpenMPI |
| Neuron | AWS Inferentia SDK |
| Intel | oneDNN, IPEX |

### Repository Structure

```mermaid
flowchart TD
    subgraph "Repository Structure"
        root["Text-Generation-Inference"]
        router["router/"] 
        backends["backends/"]
        launcher["launcher/"]
        integTests["integration-tests/"]
        benchmark["benchmark/"]
        cicd[".github/workflows/"]
        dockerfile["Dockerfile*"]

        root --> router
        root --> backends
        root --> launcher
        root --> integTests
        root --> benchmark
        root --> cicd
        root --> dockerfile

        backends --> cuda["cuda/"]
        backends --> rocm["rocm/"]
        backends --> trtllm["trtllm/"]
        backends --> neuron["neuron/"]
        backends --> intel["intel/"]
    end
```

Sources: [.github/workflows/build.yaml:1-247](), [Dockerfile_trtllm:1-160]()

## Testing Framework

TGI employs a comprehensive testing strategy with multiple test types:

```mermaid
flowchart LR
    subgraph "TGI Testing Framework"
        unitTests["Unit Tests"]
        integrationTests["Integration Tests"]
        backendTests["Backend-specific Tests"]
        benchmarks["Benchmarks"]
    end

    unitTests --> rust["Rust Unit Tests\nCore components"]
    unitTests --> cpp["C++ Unit Tests\nHardware backends"]
    integrationTests --> model["Model Loading Tests"]
    integrationTests --> generation["Generation Tests"]
    integrationTests --> api["API Endpoint Tests"]
    backendTests --> cuda["CUDA Tests"]
    backendTests --> trtllm["TensorRT-LLM Tests"]
    backendTests --> neuron["Neuron Tests"]
    benchmarks --> perf["Performance Tests"]
    benchmarks --> throughput["Throughput Tests"]
```

Sources: [integration-tests/conftest.py:14-106](), [backends/trtllm/CMakeLists.txt:72-120]()

### Test Configuration

The test configuration is managed through `pytest` and custom fixtures. The main configuration is defined in `conftest.py`:

- Test markers for specific hardware (e.g., `neuron`)
- Release vs. development testing modes
- Test fixtures for model loading and inference
- Docker container management for isolated testing
- Response comparison utilities with flexible tolerance

### Running Tests Locally

To run integration tests locally:

1. Install test dependencies:
   ```bash
   make install-integration-tests
   ```

2. Run all tests:
   ```bash
   pytest -xvs integration-tests
   ```

3. Run specific hardware tests:
   ```bash
   pytest -xvs integration-tests --neuron  # For Neuron tests
   ```

4. Run tests in release mode (includes additional tests):
   ```bash
   pytest -xvs integration-tests --release
   ```

For backend-specific tests, see the corresponding backend section below.

Sources: [integration-tests/conftest.py:63-105](), [.github/workflows/build.yaml:297-307]()

### Test Fixtures and Utilities

TGI provides several pytest fixtures to simplify testing:

| Fixture | Purpose |
|---------|---------|
| `launcher` | Creates a TGI instance for testing |
| `generate_load` | Generates multiple completions in parallel |
| `generate_multi` | Tests multi-prompt batching |
| `error_log` | Captures error logs during tests |
| `response_snapshot` | Compares responses with snapshots |

The test framework includes custom response comparators that handle numerical variations in token probabilities:

- `ResponseComparator` - Standard comparison with 20% relative tolerance
- `GenerousResponseComparator` - Allows 75% relative tolerance for quantized models
- `IgnoreLogProbResponseComparator` - Ignores log probabilities completely

Sources: [integration-tests/conftest.py:107-362](), [integration-tests/conftest.py:411-423]()

## CI/CD Pipeline

The CI/CD pipeline is implemented using GitHub Actions and is defined in the `.github/workflows` directory.

```mermaid
flowchart TD
    pr["Pull Request"]
    main["Main Branch"]
    tag["Release Tag"]

    pr --> build["Build Docker Image\nbuild.yaml"]
    main --> build
    tag --> build

    build --> buildPush["Build and Push\nDocker Image"]
    buildPush --> tests["Run Integration Tests"]
    
    subgraph "Hardware-specific Paths"
        cuda["CUDA"]
        rocm["ROCm"] 
        trtllm["TensorRT-LLM"]
        neuron["Neuron"]
        intel["Intel"]
    end

    buildPush --> cuda
    buildPush --> rocm
    buildPush --> trtllm
    buildPush --> neuron
    buildPush --> intel

    cuda --> tests
    rocm --> tests
    trtllm --> trtllmTests["TensorRT-LLM C++ Tests"]
    trtllm --> tests
    neuron --> precompile["Precompile Neuron Models"]
    precompile --> tests
    intel --> tests

    tests --> publish["Publish Images\n(if main or tag)"]
```

Sources: [.github/workflows/build.yaml:21-307]()

### Build Process

The build process uses Docker with the following steps:

1. Choose the appropriate Dockerfile based on target hardware
2. Set up build environment and variables
3. Build the Docker image with caching for faster rebuilds
4. Push the image to internal registries for testing
5. If successful and on main/tag, push to public registries

For TensorRT-LLM and other complex backends, specialized build processes handle dependencies like TensorRT, OpenMPI, and hardware-specific compilers.

Sources: [.github/workflows/build.yaml:153-232](), [Dockerfile_trtllm:10-91]()

### Testing in CI

After a successful build, the CI runs integration tests against the newly built image:

1. Pull the image from the registry
2. Configure environment variables for testing
3. Run appropriate integration tests with backend-specific flags
4. For specialized hardware (Neuron, TensorRT-LLM), run additional backend-specific tests

The CI uses different hardware runners based on the backend being tested. For example, NVIDIA tests run on GPU-enabled runners, while Neuron tests run on AWS Inferentia instances.

Sources: [.github/workflows/build.yaml:276-307](), [.github/workflows/build.yaml:309-327]()

## Hardware Backend Development

TGI supports multiple hardware backends, each with specialized development and testing requirements.

### TensorRT-LLM Backend

The TensorRT-LLM backend requires a more complex build process due to its C++ components and CUDA integration:

```mermaid
flowchart TD
    src["TensorRT-LLM Source"]
    trt["TensorRT Libraries"]
    mpi["OpenMPI"]
    cuda["CUDA Toolkit"]

    src --> cmake["CMake Build"]
    trt --> cmake
    mpi --> cmake
    cuda --> cmake

    cmake --> buildBackend["Build Backend Library"]
    buildBackend --> tests["Run Backend Tests"]
    buildBackend --> ffi["Build FFI Layer"]

    ffi --> rustCrate["Rust TensorRT-LLM Crate"]
    rustCrate --> tgiBackend["TGI Backend Integration"]
```

Sources: [backends/trtllm/build.rs:87-175](), [backends/trtllm/CMakeLists.txt:1-120]()

#### Building the TensorRT-LLM Backend

The TensorRT-LLM backend uses a multi-stage build process:

1. Install required dependencies (TensorRT, OpenMPI)
2. Build the C++ components using CMake
3. Build the Rust FFI layer to connect to the backend
4. Link everything together in the final binary

The build uses optimizations like sccache for faster rebuilds in CI environments.

Sources: [backends/trtllm/build.rs:25-250](), [backends/trtllm/scripts/install_tensorrt.sh:1-114]()

#### Testing TensorRT-LLM

Tests for the TensorRT-LLM backend include:

- C++ unit tests for backend functionality
- Integration tests for model loading and inference
- End-to-end generation tests

For development, you can run the C++ tests with:

```bash
cd backends/trtllm
cargo build --features="testing"
/usr/local/tgi/bin/tgi_trtllm_backend_tests
```

Sources: [backends/trtllm/CMakeLists.txt:72-120](), [.github/workflows/build.yaml:309-327]()

### Neuron Backend

The AWS Neuron backend has a unique testing approach with pre-compilation of models:

1. Export and compile models for Neuron hardware
2. Run specialized tests that verify Neuron-specific functionality
3. Test performance and accuracy on Inferentia hardware

Sources: [.github/workflows/build.yaml:247-275](), [integration-tests/conftest.py:75-105]()

## Development Best Practices

When contributing to TGI, follow these best practices:

1. **Testing**: Add tests for new features and fix any broken tests
2. **Documentation**: Update documentation to reflect changes
3. **Compatibility**: Ensure backward compatibility or document breaking changes
4. **Performance**: Profile and optimize performance-critical code
5. **Cross-platform**: Test on all supported hardware backends when applicable

### Common Development Tasks

| Task | Command |
|------|---------|
| Build all components | `cargo build --release` |
| Run Rust tests | `cargo test` |
| Run integration tests | `pytest -xvs integration-tests` |
| Format code | `cargo fmt` |
| Lint code | `cargo clippy` |
| Build Docker image | `docker build -t text-generation-inference .` |

## Troubleshooting

Common issues during development:

1. **CUDA version mismatch**: Ensure your CUDA version matches the one specified in the Dockerfile
2. **Missing dependencies**: Install all required libraries for your target backend
3. **Test failures**: Check logs for specific errors, especially hardware-specific issues
4. **Build errors**: Verify that your build environment matches the requirements

For hardware-specific troubleshooting, refer to the backend-specific documentation and test logs.

Sources: [backends/trtllm/scripts/install_tensorrt.sh:25-36](), [integration-tests/conftest.py:107-119]()

---


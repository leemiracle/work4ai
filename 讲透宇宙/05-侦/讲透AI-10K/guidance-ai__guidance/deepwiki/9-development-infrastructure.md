<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 9 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/call_cpu_tests.yml](.github/workflows/call_cpu_tests.yml)
- [.github/workflows/call_gpu_tests.yml](.github/workflows/call_gpu_tests.yml)
- [.github/workflows/notebook_tests.yml](.github/workflows/notebook_tests.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.github/workflows/pypi_upload.yml](.github/workflows/pypi_upload.yml)
- [guidance/models/_byte_tokenizer.py](guidance/models/_byte_tokenizer.py)
- [guidance/models/_engine/_tokenizer.py](guidance/models/_engine/_tokenizer.py)
- [setup.py](setup.py)
- [tests/model_integration/test_tokenizers.py](tests/model_integration/test_tokenizers.py)
- [tests/tokenizer_common.py](tests/tokenizer_common.py)
- [tests/unit/test_ll.py](tests/unit/test_ll.py)

</details>



This page documents the development and CI/CD infrastructure for the Guidance project. It covers the development environment setup, testing framework, build pipeline, and deployment processes used to maintain and improve the codebase. For information about the architecture and components of the Guidance library itself, see [Architecture](#2).

## Development Setup

### Installation for Development

To set up the Guidance repository for local development:

```bash
# Clone the repository
git clone https://github.com/guidance-ai/guidance
cd guidance

# Install in development mode
pip install -e .

# Install with additional dependencies for testing
pip install -e .[test]
```

### Dependencies

The project organizes dependencies into purpose-specific groups:

| Dependency Group | Purpose | Installation Command |
|-----------------|---------|---------------------|
| Base | Core functionality | `pip install -e .` |
| Test | Testing infrastructure | `pip install -e .[test]` |
| Unittest | Minimal testing dependencies | `pip install -e .[unittest]` |
| LlamaCpp | LlamaCpp integration | `pip install -e .[llamacpp]` |
| Transformers | Transformers integration | `pip install -e .[transformers]` |
| Docs | Documentation building | `pip install -e .[docs]` |
| Bench | Benchmarking tools | `pip install -e .[bench]` |
| All | All dependencies | `pip install -e .[all]` |

Sources: [setup.py:25-129]()

## CI/CD Pipeline

Guidance uses GitHub Actions for continuous integration and deployment. The CI/CD system automatically tests code changes, builds packages, and publishes releases.

### CI Workflow Architecture

```mermaid
flowchart TB
    subgraph "CI Workflow Types"
        PR["Pull Request (PR) Workflow"]
        CI["CI Tests Workflow"]
        NB["Notebook Tests"]
        PyPI["PyPI Upload"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests"]
        CPUTests["CPU Tests"]
        GPUTests["GPU Tests"]
        CredTests["Credentialed Tests"]
        NotebookTests["Notebook Tests"]
    end
    
    subgraph "Test Matrix"
        OS["Operating Systems<br>Linux, Windows, macOS"]
        Python["Python Versions<br>3.9, 3.10, 3.11, 3.12"]
        Models["Model Types<br>GPT2, Llama, Phi3, etc."]
    end
    
    PR --> UnitTests
    PR --> CPUTests
    
    CI --> CredTests
    CI --> CPUTests
    CI --> GPUTests
    
    NB --> NotebookTests
    
    UnitTests --> OS
    UnitTests --> Python
    
    CPUTests --> OS
    CPUTests --> Python
    CPUTests --> Models
    
    GPUTests --> Python
    GPUTests --> Models
    
    CredTests --> Python
    NotebookTests --> Python
```

Sources: [.github/workflows/pull_request.yml:1-76](), [.github/workflows/ci_tests.yml:1-129](), [.github/workflows/notebook_tests.yml:1-80]()

### Workflow Types

The project uses several specialized GitHub Actions workflows:

1. **Pull Request Workflow** (`.github/workflows/pull_request.yml`):
   - Triggered by pull requests and push events
   - Runs unit tests on all supported platforms and Python versions
   - Runs a minimal set of model tests on CPU

2. **CI Tests Workflow** (`.github/workflows/ci_tests.yml`):
   - Runs on schedule or manual dispatch
   - Comprehensive test suite with:
     - Tests requiring API credentials
     - CPU tests with various models
     - GPU tests with various models

3. **Notebook Tests Workflow** (`.github/workflows/notebook_tests.yml`):
   - Tests Jupyter notebooks with papermill
   - Runs on schedule or manual dispatch

4. **PyPI Upload Workflow** (`.github/workflows/pypi_upload.yml`):
   - Builds and publishes packages to PyPI
   - Triggered by releases or manual dispatch

Sources: [.github/workflows/pull_request.yml:1-76](), [.github/workflows/ci_tests.yml:1-129](), [.github/workflows/notebook_tests.yml:1-80](), [.github/workflows/pypi_upload.yml:1-177]()

## Testing Framework

The testing infrastructure thoroughly tests all aspects of the library across different environments and model configurations.

### Test Organization

```mermaid
flowchart LR
    subgraph "Test Directory Structure"
        Tests["tests/"]
        Unit["tests/unit/"]
        Models["tests/model_specific/"]
        Integration["tests/model_integration/"]
        Notebooks["tests/notebooks/"]
        Need["tests/need_credentials/"]
        Utils["tests/utils.py"]
    end
    
    subgraph "Test Types"
        BasicTests["Basic Unit Tests"]
        TokenizerTests["Tokenizer Tests"]
        ModelTests["Model-Specific Tests"]
        LibraryTests["Library Function Tests"]
        NotebookExamples["Notebook Examples"]
        APITests["API Service Tests"]
    end
    
    Tests --> Unit
    Tests --> Models
    Tests --> Integration
    Tests --> Notebooks
    Tests --> Need
    Tests --> Utils
    
    Unit --> BasicTests
    Integration --> TokenizerTests
    Integration --> LibraryTests
    Models --> ModelTests
    Notebooks --> NotebookExamples
    Need --> APITests
    
    Utils --> ModelTests
    Utils --> LibraryTests
```

Sources: [tests/model_specific/test_transformers.py:1-200](), [tests/model_integration/test_tokenizers.py:1-36](), [tests/model_integration/library/test_gen.py:1-282]()

### Test Categories and Fixtures

1. **Unit Tests**: Basic functionality tests that don't require model loading
2. **Model Integration Tests**: Generic tests applied to different model backends
3. **Model-Specific Tests**: Tests targeting specific model implementations
4. **Notebook Tests**: Ensures notebook examples work correctly
5. **Credentialed Tests**: Tests requiring API access to remote services

Tests use pytest fixtures to dynamically select model backends based on environment:

```python
@pytest.fixture(scope="module")
def phi3_model(selected_model, selected_model_name):
    if selected_model_name in ["transformers_phi3_mini_4k_instruct_cpu"]:
        return selected_model
    else:
        pytest.skip("Requires Phi3 model")
```

Sources: [tests/model_specific/test_transformers.py:8-21]()

### Pytest Configuration

Pytest configuration in `pyproject.toml` defines special test markers:

```toml
[tool.pytest.ini_options]
addopts = "--strict-markers"
markers = [
    "resource_intensive: Tests which readily exceed resources such as memory",
    "asyncio: Make async tests to run"
]
```

Sources: [pyproject.toml:9-14]()

## Build and Distribution System

The project uses a comprehensive build system to create and publish packages for multiple platforms and Python versions.

### Build and Release Pipeline

```mermaid
flowchart TB
    subgraph "Release Workflow"
        Trigger["Release Trigger<br>(Tag or Manual)"]
        GenerateMatrix["Generate Build Matrix"]
        BuildWheels["Build Wheels"]
        BuildSDist["Build Source Distribution"]
        Assemble["Assemble Artifacts"]
        Test["Test Wheels"]
        Publish["Publish to PyPI"]
    end
    
    subgraph "Build Matrix"
        direction TB
        OS1["Linux x86_64"]
        OS2["Windows x86_64"]
        OS3["macOS arm64"]
        
        PY1["Python 3.9"]
        PY2["Python 3.10"]
        PY3["Python 3.11"]
        PY4["Python 3.12"]
    end
    
    Trigger --> GenerateMatrix
    GenerateMatrix --> BuildWheels
    Trigger --> BuildSDist
    
    BuildWheels --> OS1
    BuildWheels --> OS2
    BuildWheels --> OS3
    
    OS1 --> Assemble
    OS2 --> Assemble
    OS3 --> Assemble
    BuildSDist --> Assemble
    
    Assemble --> Test
    Test --> Publish
```

Sources: [.github/workflows/pypi_upload.yml:1-177]()

### Build Components

1. **Matrix Generation**: Dynamically generates a build matrix for all platform/version combinations
2. **Wheel Building**: Uses cibuildwheel to create binary wheels for each combination
3. **Source Distribution**: Creates an sdist package
4. **Testing**: Tests the built wheels on various platforms
5. **Publishing**: Uploads verified packages to PyPI

The build process handles platform-specific considerations like QEMU for cross-platform builds and specialized tooling for GPU support.

Sources: [.github/workflows/pypi_upload.yml:14-172]()

## Development Tools

### Code Quality Tools

The project uses several tools to maintain code quality:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| Black | Code formatting | Line length: 99 |
| isort | Import sorting | Matched to Black profile |
| mypy | Type checking | Configured with exceptions for external dependencies |

Sources: [pyproject.toml:16-62]()

### Performance Monitoring

The project includes a built-in performance monitoring system in the `guidance.metrics` module:

```mermaid
flowchart TB
    subgraph "Metrics System"
        Monitor["Monitor"]
        PeriodicGen["PeriodicMetricsGenerator"]
        PostExec["PostExecMetrics"]
    end
    
    subgraph "Tracked Metrics"
        CPU["CPU Usage"]
        Memory["Memory Usage"]
        GPU["GPU Usage"]
        VRAM["GPU Memory"]
        Tokens["Token Statistics"]
        Latency["Processing Latency"]
    end
    
    subgraph "Metric Collection"
        Engine["GuidanceEngineMetrics"]
        psutil["psutil Library"]
        gpustat["gpustat Library"]
    end
    
    Monitor --> CPU
    Monitor --> Memory
    Monitor --> GPU
    Monitor --> VRAM
    Monitor --> Tokens
    Monitor --> Latency
    
    PeriodicGen --> Monitor
    PostExec --> Monitor
    
    Monitor --> Engine
    Monitor --> psutil
    Monitor --> gpustat
```

This monitoring system tracks:

- System resources (CPU, memory, GPU utilization)
- Token statistics (input, output, backtracking)
- Processing performance metrics

Sources: [guidance/metrics/_metrics.py:1-296]()

## Version Control and Ignored Files

The project's `.gitignore` file excludes:

- Build artifacts (`/build`, `/dist`, `*.egg-info`)
- Cache files (`__pycache__/`, `.ipynb_checkpoints`, `*.diskcache`)
- Environment files (`.env`, `venv/`)
- IDE-specific files (`.vscode`, `.vs`, `.idea/`)
- Compiled native libraries (`*.so`, `*.pyd`)

Sources: [.gitignore:1-28]()

## Package Structure

The `setup.py` script defines the package structure and dependencies:

```python
setup(
    name="guidance",
    version=find_version("guidance", "__init__.py"),
    url="https://github.com/guidance-ai/guidance",
    author="Guidance Maintainers",
    author_email="maintainers@guidance-ai.org",
    description="A guidance language for controlling large language models.",
    packages=find_packages(exclude=["notebooks", "client", "tests", "tests.*"]),
    package_data={"guidance": ["resources/*"]},
    python_requires=">=3.9",
    install_requires=install_requires,
    extras_require={
        "all": all_requires,
        "unittest": unittest_requires,
        "llamacpp": llamacpp_requires,
        "transformers": transformers_requires,
        "test": test_requires,
        "docs": doc_requires,
        "bench": bench_requires,
        **extras_requires,
    },
)
```

Sources: [setup.py:108-130]()

## Contributing

When contributing to the Guidance project, the development infrastructure facilitates testing and quality assurance:

1. **Fork and Pull Request Model**: Contributions are made through pull requests
2. **Automated Testing**: All PRs are automatically tested via the CI pipeline
3. **Test Coverage**: New features should include appropriate tests
4. **Code Style**: Formatting is enforced by Black and isort

---


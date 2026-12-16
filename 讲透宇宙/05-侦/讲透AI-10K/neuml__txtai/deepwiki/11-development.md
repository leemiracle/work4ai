<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 11 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/minimal.yml](.github/workflows/minimal.yml)
- [Makefile](Makefile)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docs/cloud.md](docs/cloud.md)
- [docs/install.md](docs/install.md)
- [docs/pipeline/text/reranker.md](docs/pipeline/text/reranker.md)
- [src/python/txtai/api/routers/reranker.py](src/python/txtai/api/routers/reranker.py)
- [src/python/txtai/pipeline/text/reranker.py](src/python/txtai/pipeline/text/reranker.py)
- [src/python/txtai/pipeline/train/mlonnx.py](src/python/txtai/pipeline/train/mlonnx.py)
- [src/python/txtai/vectors/dense/litellm.py](src/python/txtai/vectors/dense/litellm.py)
- [test/python/testapi/testapiembeddings.py](test/python/testapi/testapiembeddings.py)
- [test/python/testapi/testapipipeline.py](test/python/testapi/testapipipeline.py)
- [test/python/testapi/testapiworkflow.py](test/python/testapi/testapiworkflow.py)
- [test/python/testapi/testcluster.py](test/python/testapi/testcluster.py)
- [test/python/testpipeline/testllm/testlitellm.py](test/python/testpipeline/testllm/testlitellm.py)

</details>



This page provides a comprehensive guide for developers contributing to or extending txtai. It covers the build system, testing framework, CI/CD workflows, optional dependency management, and development environment setup. 

For information about deploying txtai applications, see [Deployment](#10). For installation instructions for end users, see [Installation and Setup](#10.1).

---

## Build System

txtai uses a Makefile-based build system that provides targets for testing, coverage analysis, and data preparation. The build system is designed to work across Linux, macOS, and Windows environments with minimal configuration.

### Makefile Targets

The following diagram shows the primary Makefile targets and their relationships:

```mermaid
graph TB
    subgraph "Makefile_Targets"
        data["make data<br/>Download test data"]
        test["make test<br/>Run all unit tests"]
        coverage["make coverage<br/>Run tests with coverage"]
    end
    
    subgraph "Environment_Setup"
        SRC_DIR["SRC_DIR=./src/python"]
        TEST_DIR["TEST_DIR=./test/python"]
        PYTHONPATH["PYTHONPATH includes src and test"]
        TOKENIZERS["TOKENIZERS_PARALLELISM=false"]
    end
    
    subgraph "Test_Execution"
        unittest["unittest discover"]
        coveragerun["coverage run"]
        coveragecombine["coverage combine"]
    end
    
    data --> test
    data --> coverage
    
    SRC_DIR --> PYTHONPATH
    TEST_DIR --> PYTHONPATH
    PYTHONPATH --> unittest
    TOKENIZERS --> unittest
    
    test --> unittest
    coverage --> coveragerun
    coveragerun --> coveragecombine
```

**Key Targets**

| Target | Command | Purpose |
|--------|---------|---------|
| `data` | `make data` | Downloads test data from GitHub releases to `/tmp/txtai` |
| `test` | `make test` | Runs all unit tests using Python's `unittest` framework |
| `coverage` | `make coverage` | Runs tests with coverage tracking across all modules |

**Environment Variables**

The Makefile sets up the following environment for test execution:

- `SRC_DIR`: Path to source code (`./src/python`) [Makefile:5]()
- `TEST_DIR`: Path to test code (`./test/python`) [Makefile:6]()
- `PYTHONPATH`: Extended to include both source and test directories [Makefile:7]()
- `PYTHONWARNINGS`: Set to `ignore` to suppress warnings during tests [Makefile:9]()
- `TOKENIZERS_PARALLELISM`: Set to `false` to disable tokenizer threading in tests [Makefile:12]()

Sources: [Makefile:1-58]()

For more details on build targets and CI/CD workflows, see [Build System](#11.1).

---

## Testing Framework

txtai uses Python's built-in `unittest` framework with a modular test structure organized by component. The test suite includes unit tests, integration tests, and API tests with mock HTTP servers.

### Test Organization

```mermaid
graph LR
    subgraph "Test_Directory_Structure"
        testpython["test/python/"]
        
        testpython --> testagent["testagent/"]
        testpython --> testann["testann/"]
        testpython --> testapi["testapi/"]
        testpython --> testapp["testapp/"]
        testpython --> testembeddings["testembeddings/"]
        testpython --> testpipeline["testpipeline/"]
        testpython --> testworkflow["testworkflow/"]
        
        testpipeline --> testaudio["testaudio/"]
        testpipeline --> testdata["testdata/"]
        testpipeline --> testimage["testimage/"]
        testpipeline --> testllm["testllm/"]
        testpipeline --> testtext["testtext/"]
        testpipeline --> testtrain["testtrain/"]
        
        testapi --> testcluster["testcluster.py"]
        testapi --> testapiworkflow["testapiworkflow.py"]
        
        testllm --> testlitellm["testlitellm.py"]
    end
```

**Coverage Execution**

The `make coverage` target runs tests for each module separately using the `-k` filter and combines the results with `coverage combine`.

Sources: [Makefile:34-57]()

### Mock HTTP Servers

Many API and integration tests use mock HTTP servers to simulate external services without network dependencies. This pattern is used extensively in API testing and LLM integration testing.

**Mock Server Architecture**

```mermaid
graph TB
    subgraph "Test_Case"
        setUpClass["setUpClass()<br/>Create HTTPServer"]
        test["test methods"]
        tearDownClass["tearDownClass()<br/>Shutdown HTTPServer"]
    end
    
    subgraph "Mock_Server"
        httpd["HTTPServer<br/>127.0.0.1:8000-8003"]
        handler["RequestHandler<br/>BaseHTTPRequestHandler"]
        
        do_GET["do_GET()<br/>Handle GET requests"]
        do_POST["do_POST()<br/>Handle POST requests"]
    end
    
    subgraph "Thread_Management"
        thread["Thread<br/>target=serve_forever<br/>daemon=True"]
    end
    
    setUpClass --> httpd
    httpd --> handler
    handler --> do_GET
    handler --> do_POST
    
    httpd --> thread
    thread --> test
    test --> tearDownClass
```

**Example: Cluster API Testing**

The `TestCluster` class in `test/python/testapi/testcluster.py` demonstrates the mock server pattern for testing distributed embeddings. It starts two `HTTPServer` instances on ports 8002 and 8003 to simulate shards.

Sources: [test/python/testapi/testcluster.py:28-149]()

**Example: LiteLLM Testing**

`TestLiteLLM` mocks OpenAI-compatible API responses to test the `LLM` pipeline's integration with the LiteLLM backend.

Sources: [test/python/testpipeline/testllm/testlitellm.py:19-97]()

For details on test structure and coverage requirements, see [Testing Framework](#11.2).

---

## CI/CD Workflows

txtai uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline runs tests across multiple operating systems.

### Build Workflow

The `build.yml` workflow runs on every push and pull request. It executes a matrix build across `ubuntu-latest`, `macos-latest`, and `windows-latest`.

**Platform-Specific Dependencies**

The workflow installs platform-specific system libraries:

| Platform | Dependencies | Purpose |
|----------|--------------|---------|
| Linux | `libportaudio2`, `libsndfile1` | Audio pipeline support [build.yml:32]() |
| macOS | `portaudio` | Audio pipeline support [build.yml:42]() |
| Windows | `wget` | Data download support [build.yml:49]() |

**Environment Variables**

macOS builds set specific environment variables to handle platform-specific issues, such as disabling Metal Performance Shaders via `PYTORCH_MPS_DISABLE=1`.

Sources: [.github/workflows/build.yml:1-75]()

### Documentation Workflow

The `docs.yml` workflow automatically publishes documentation using MkDocs when changes are pushed to the `master` branch.

Sources: [.github/workflows/docs.yml:1-18]()

---

## Optional Dependencies

txtai uses a modular optional dependency system. Components handle missing packages via `ImportError` and provide clear installation instructions.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Setup_Extras"
        all["[all]<br/>All dependencies"]
        api["[api]<br/>FastAPI/Uvicorn"]
        ann["[ann]<br/>Additional ANN backends"]
        pipeline["[pipeline]<br/>All pipelines"]
        vectors["[vectors]<br/>Alternative vectors"]
    end
    
    subgraph "Conditional_Imports"
        try_import["try:<br/>    import library<br/>except ImportError:<br/>    AVAILABLE = False"]
        check["if not AVAILABLE:<br/>    raise ImportError()"]
    end
    
    subgraph "Code_Entities"
        LiteLLM["txtai.vectors.dense.litellm.LiteLLM"]
        MLOnnx["txtai.pipeline.train.mlonnx.MLOnnx"]
    end
    
    vectors --> LiteLLM
    pipeline --> MLOnnx
    
    LiteLLM --> try_import
    MLOnnx --> try_import
    try_import --> check
```

**Implementation Pattern**

The `MLOnnx` pipeline demonstrates the standard pattern of checking an `ONNX_MLTOOLS` flag in the `__init__` method.

Sources: [src/python/txtai/pipeline/train/mlonnx.py:7-29]()

**Example: LiteLLM Vectors**

The `LiteLLM` vector backend checks for the `litellm` package and raises an `ImportError` if it's missing, suggesting the `vectors` extra.

Sources: [src/python/txtai/vectors/dense/litellm.py:10-25]()

For the full list of optional integrations and the Resolver pattern, see [Optional Dependencies](#11.3).

---

## Docker Development

txtai provides Docker images for both CPU and GPU environments. The base image build process in `docker/base/Dockerfile` supports flexible configuration via build arguments.

**Base Image Build Arguments**

| Argument | Default | Purpose |
|----------|---------|---------|
| `BASE_IMAGE` | `python:3.10-slim` | Base Python image [Dockerfile:2]() |
| `GPU` | (empty) | If set, installs GPU PyTorch [Dockerfile:6]() |
| `COMPONENTS` | `[all]` | txtai extras to install [Dockerfile:15]() |

Sources: [docker/base/Dockerfile:1-39](), [docs/cloud.md:23-41]()

### Model Caching Strategy

The base images download models on each container start. To reduce start times, developers can create custom images that cache models during the build process.

Sources: [docs/cloud.md:14-22](), [docs/cloud.md:43-110]()

---

## Development Environment Setup

1. **Install Development Dependencies**:
   ```bash
   pip install .[all,dev]
   ```
   Sources: [.github/workflows/build.yml:55]()

2. **Download Test Data**:
   ```bash
   make data
   ```
   Sources: [Makefile:24-27]()

3. **Run Tests**:
   ```bash
   make test
   ```
   Sources: [Makefile:30-31]()

---


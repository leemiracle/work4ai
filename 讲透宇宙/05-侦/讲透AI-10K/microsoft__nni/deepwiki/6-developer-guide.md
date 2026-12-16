<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/nni · page 6 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/experiment/overview.rst](docs/source/experiment/overview.rst)
- [docs/source/feature_engineering/overview.rst](docs/source/feature_engineering/overview.rst)
- [docs/source/hpo/hpo_benchmark.rst](docs/source/hpo/hpo_benchmark.rst)
- [docs/source/release.rst](docs/source/release.rst)
- [docs/source/sharings/efficientnet.rst](docs/source/sharings/efficientnet.rst)
- [docs/source/sharings/hpo_comparison.rst](docs/source/sharings/hpo_comparison.rst)
- [docs/source/sharings/nni_colab_support.rst](docs/source/sharings/nni_colab_support.rst)
- [docs/source/sharings/op_evo_examples.rst](docs/source/sharings/op_evo_examples.rst)
- [docs/source/sharings/rocksdb_examples.rst](docs/source/sharings/rocksdb_examples.rst)
- [docs/source/sharings/squad_evolution_examples.rst](docs/source/sharings/squad_evolution_examples.rst)
- [pipelines/fast-test.yml](pipelines/fast-test.yml)
- [pipelines/full-test-compression.yml](pipelines/full-test-compression.yml)
- [pipelines/full-test-hpo.yml](pipelines/full-test-hpo.yml)
- [pipelines/full-test-nas.yml](pipelines/full-test-nas.yml)
- [pipelines/integration-test-aml.yml](pipelines/integration-test-aml.yml)
- [pipelines/integration-test-frameworkcontroller.yml](pipelines/integration-test-frameworkcontroller.yml)
- [pipelines/integration-test-hybrid.yml](pipelines/integration-test-hybrid.yml)
- [pipelines/integration-test-kubeflow.yml](pipelines/integration-test-kubeflow.yml)
- [pipelines/integration-test-local-linux.yml](pipelines/integration-test-local-linux.yml)
- [pipelines/integration-test-local-windows.yml](pipelines/integration-test-local-windows.yml)
- [pipelines/integration-test-openpai-linux.yml](pipelines/integration-test-openpai-linux.yml)
- [pipelines/integration-test-remote-l2l.yml](pipelines/integration-test-remote-l2l.yml)
- [pipelines/integration-test-remote-w2w.yml](pipelines/integration-test-remote-w2w.yml)
- [pipelines/release.yml](pipelines/release.yml)
- [pipelines/templates/stage-filter.yml](pipelines/templates/stage-filter.yml)
- [setup.py](setup.py)
- [test/vso_tools/ssl_patch.py](test/vso_tools/ssl_patch.py)

</details>



This guide provides essential information for developers who want to contribute to NNI (Neural Network Intelligence). It covers development setup, codebase structure, building and testing procedures, and contribution workflow.

## 1. Introduction and Prerequisites

This guide is meant for developers who want to contribute to the NNI codebase by fixing bugs, implementing new features, or enhancing existing functionality. If you're looking for usage documentation, please refer to [NNI Overview](#1).

### Prerequisites

- Python 3.7 or later
- Node.js and npm for TypeScript development
- Git for version control
- Basic understanding of machine learning, hyperparameter optimization, neural architecture search, or model compression (depending on which part you're working on)

## 2. System Architecture

NNI has a modular architecture consisting of several key components that work together to provide automated machine learning capabilities.

### 2.1 Overall System Architecture

```mermaid
graph TD
    User["Developer/User"] --> |uses| CLI["nnictl CLI"]
    User --> |views| WebUI["Web UI"]
    CLI --> |manages| NNIManager["NNI Manager"]
    WebUI --> |displays data from| NNIManager
    NNIManager --> |schedules| TS["Training Services"]
    TS --> |runs| Trials["Trial Jobs"]
    NNIManager <--> |communicates with| Tuner["Tuners/Assessors"]
    Tuner --> |suggests parameters| NNIManager
    Trials --> |report metrics| NNIManager
    
    subgraph "Core Components"
        NNIManager
        Tuner
        TS
    end
```

Sources: [README.md:1-144]()

This diagram shows the main components of NNI:
- **NNI Manager**: Central controller that orchestrates the entire experiment
- **Tuners/Assessors**: Generate hyperparameter suggestions and evaluate trial performance
- **Training Services**: Execute trials on various platforms (local, remote, cloud)
- **Web UI**: Visualization and control interface
- **nnictl CLI**: Command-line tool for managing experiments

### 2.2 Experiment Lifecycle

```mermaid
flowchart TD
    Start["Start Experiment"] --> Config["Parse Configuration"]
    Config --> Manager["Initialize NNI Manager"]
    Manager --> Services["Initialize Training Service"]
    Services --> Tuners["Initialize Tuner/Advisor"]
    Tuners --> Dispatcher["Start Message Dispatcher"]
    Dispatcher --> Loop["Run Experiment Loop"]
    
    Loop --> |"Generate Parameters"| Tuner["Call Tuner"]
    Tuner --> |"Return Parameters"| Loop
    Loop --> |"Submit Trial"| Service["Call Training Service"]
    Service --> |"Report Metrics"| Loop
    Loop --> |"Update Model"| Tuner
    
    Loop --> |"When Complete"| End["End Experiment"]
```

Sources: [README.md:1-144](), [docs/source/experiment/overview.rst:1-20]()

## 3. Development Environment Setup

Setting up your development environment correctly is essential for contributing to NNI.

### 3.1 Clone the Repository

```bash
git clone https://github.com/microsoft/nni.git
cd nni
```

### 3.2 Install Dependencies

```bash
# Install development dependencies
pip install -U -r dependencies/setup.txt
pip install -r dependencies/develop.txt
```

### 3.3 Install NNI in Development Mode

```bash
python setup.py develop
```

This command:
1. Builds TypeScript code (unless `--skip-ts` is specified)
2. Installs NNI in development mode, creating symlinks to source code
3. Creates a version file with a development version number

Sources: [setup.py:12-42](), [setup.py:239-263]()

## 4. Codebase Structure

Understanding the organization of the NNI codebase is crucial for effective development.

### 4.1 Python and TypeScript Components

NNI consists of both Python and TypeScript code:

```mermaid
graph TD
    subgraph "Python Code"
        nni["nni/"] --> algorithms["algorithms/"]
        algorithms --> hpo["hpo/: Hyperparameter Optimization"]
        algorithms --> nas["nas/: Neural Architecture Search"]
        algorithms --> compression["compression/: Model Compression"]
        
        nni --> runtime["runtime/: Core Experiment Runtime"]
        nni --> tools["tools/: CLI and Utilities"]
        tools --> nnictl["nnictl/: Command-line Interface"]
    end
    
    subgraph "TypeScript Code"
        ts["ts/"] --> nni_manager["nni_manager/: Experiment Manager"]
        ts --> webui["webui/: Web UI Frontend"]
        
        nni_manager --> core["core/: Core Management Logic"]
        nni_manager --> training_service["training_service/: Execution Platforms"]
        nni_manager --> rest_server["rest_server/: REST API"]
    end
```

Sources: [README.md:1-144](), [pipelines/fast-test.yml:97-115]()

### 4.2 Key Directories

| Directory | Description |
|-----------|-------------|
| `nni/algorithms/hpo/` | Hyperparameter tuning algorithms |
| `nni/algorithms/nas/` | Neural architecture search algorithms |
| `nni/algorithms/compression/` | Model compression algorithms |
| `nni/runtime/` | Core experiment runtime components |
| `nni/tools/nnictl/` | Command-line interface |
| `ts/nni_manager/` | Experiment manager (TypeScript) |
| `ts/nni_manager/training_service/` | Training service implementations |
| `ts/webui/` | Web UI frontend |
| `test/` | Test cases |

## 5. Build Process

NNI uses a custom build process that handles TypeScript compilation and Python packaging.

### 5.1 Building TypeScript Code

```bash
python setup.py build_ts
```

This command compiles TypeScript code in `ts/nni_manager/` and `ts/webui/`, placing the output in `nni_node/`.

Sources: [setup.py:212-225]()

### 5.2 Building the Python Package

```bash
python setup.py bdist_wheel
```

This builds a Python wheel package that can be installed with pip.

Sources: [setup.py:227-237]()

### 5.3 Cleaning Up

```bash
python setup.py clean [--all]
```

This removes generated files. With `--all`, it also removes the built wheel.

Sources: [setup.py:265-278]()

## 6. Testing

Thorough testing is essential for maintaining high code quality.

### 6.1 Unit Tests

#### Python Unit Tests

```bash
cd test
python -m pytest ut
```

For code coverage:
```bash
python -m pytest ut --cov-config=.coveragerc
```

Sources: [pipelines/fast-test.yml:143-150]()

#### TypeScript Unit Tests

```bash
cd ts/nni_manager
npm run test
npm run test_nnimanager
```

Sources: [pipelines/fast-test.yml:151-156]()

### 6.2 Integration Tests

```bash
cd test
python training_service/nnitest/run_tests.py --config training_service/config/pr_tests.yml
```

This runs basic integration tests that verify the end-to-end functionality.

Sources: [pipelines/fast-test.yml:171-174](), [pipelines/fast-test.yml:188-190]()

### 6.3 Continuous Integration

NNI uses Azure Pipelines for CI/CD with several pipeline configurations:

| Pipeline | Purpose | Configuration File |
|----------|---------|-------------------|
| Fast Test | Linting, unit tests | `pipelines/fast-test.yml` |
| Full HPO Test | Hyperparameter optimization | `pipelines/full-test-hpo.yml` |
| Full NAS Test | Neural architecture search | `pipelines/full-test-nas.yml` |
| Full Compression Test | Model compression | `pipelines/full-test-compression.yml` |
| Training Service Tests | Platform-specific tests | Various files in `pipelines/` |

Sources: [pipelines/fast-test.yml:1-261](), [pipelines/full-test-hpo.yml:1-58](), [pipelines/full-test-nas.yml:1-83](), [pipelines/full-test-compression.yml:1-63]()

## 7. Development Workflow

### 7.1 Creating a Feature or Bugfix

1. Create a branch for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature
   ```

2. Make your changes and write tests.

3. Run linting checks:
   ```bash
   # Python linting
   python -m pylint --rcfile pylintrc nni
   python -m flake8 nni
   python -m pyright nni
   
   # TypeScript linting
   cd ts/nni_manager
   npm run eslint
   ```

Sources: [pipelines/fast-test.yml:64-96](), [pipelines/fast-test.yml:105-109]()

### 7.2 Creating a Pull Request

1. Push your branch to your fork:
   ```bash
   git push origin feature/your-feature
   ```

2. Create a pull request on GitHub.

3. Fill out the pull request template with:
   - Description of the changes
   - Test options checked
   - Test cases and documentation
   - How to test the changes

Sources: [.github/pull_request_template.md:1-16]()

### 7.3 Code Review Process

All pull requests are reviewed by the NNI team. The review process checks:
- Code quality and style
- Test coverage
- Documentation
- Performance and compatibility

After approval and passing all tests, your PR will be merged.

Sources: [README.md:221-240]()

## 8. Release Process

NNI follows a structured release process to ensure quality.

### 8.1 Release Steps

1. Set the release version:
   ```bash
   export NNI_RELEASE=x.y.z
   ```

2. Build TypeScript code:
   ```bash
   NNI_RELEASE=x.y.z python setup.py build_ts
   ```

3. Build the wheel package:
   ```bash
   NNI_RELEASE=x.y.z python setup.py bdist_wheel
   ```

4. For official releases, the CI/CD pipeline:
   - Validates the version number
   - Builds wheels for multiple platforms
   - Uploads to PyPI
   - Builds and uploads Docker images

Sources: [pipelines/release.yml:1-142](), [setup.py:39-55]()

## 9. Troubleshooting

### 9.1 SSL Certificate Issues on Windows

```bash
python test/vso_tools/ssl_patch.py
```

This script patches SSL verification settings to fix certificate issues on Windows.

Sources: [test/vso_tools/ssl_patch.py:1-19](), [pipelines/integration-test-local-windows.yml:31-32]()

### 9.2 TypeScript Build Errors

If you encounter errors during TypeScript compilation:

1. Check Node.js and npm versions
2. Clean and rebuild:
   ```bash
   python setup.py clean
   python setup.py build_ts
   ```

3. Check for TypeScript errors in the console output

Sources: [setup.py:265-278]()

### 9.3 Test Failures

For debugging test failures:

1. Run the specific failing test with verbose output:
   ```bash
   cd test
   python -m pytest ut/path/to/test.py -v
   ```

2. Add print statements or use debugging tools
3. Check log files in `~/nni-experiments/` for experiment-related issues

## 10. Documentation

When making code changes, always update the relevant documentation:

1. In-code documentation (docstrings)
2. User guides in `docs/source/`
3. API references
4. Example code if applicable

The documentation is built with Sphinx:

```bash
cd docs
sphinx-build -W source build/html
```

Sources: [pipelines/fast-test.yml:33-44](), [docs/source/conf.py:1-426]()

## Conclusion

This guide covers the essential information needed to contribute to the NNI codebase. By following these practices, you'll be able to develop, test, and contribute new features or bug fixes to NNI effectively.

For detailed questions about specific components, please refer to the code or open an issue on GitHub.

---


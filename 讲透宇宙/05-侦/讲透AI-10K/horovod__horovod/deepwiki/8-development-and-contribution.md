<!-- source: DeepWiki mcp.deepwiki.com · repo horovod/horovod · page 8 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/gen-workflow-ci.py](.github/gen-workflow-ci.py)
- [.github/workflows/ci-results.yaml](.github/workflows/ci-results.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/upload-pypi.yml](.github/workflows/upload-pypi.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [test/single/data/expected_buildkite_gpu_heads_pipeline.yaml](test/single/data/expected_buildkite_gpu_heads_pipeline.yaml)
- [test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml](test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml)

</details>



This page provides an overview of the development and contribution process for Horovod. It covers the governance structure, contribution guidelines, development workflow, and an introduction to the CI/CD infrastructure. For detailed information on specific topics, see the child pages: [CI/CD Pipeline](#8.1), [Testing Infrastructure](#8.2), [Contributing Guide](#8.3), and [Build System Deep Dive](#8.4).

---

## Governance Structure

Horovod is a graduated project within the LF AI & Data Foundation. Development is governed by the Technical Steering Committee (TSC), which consists of voting members, non-voting members (maintainers), and a chairman.

```mermaid
graph TB
    subgraph "LF AI & Data Foundation"
        PROJECT[Horovod Project]
    end
    
    subgraph "Technical Steering Committee"
        CHAIR[Chairman<br/>Travis Addair]
        VOTING[Voting Members<br/>8 members]
        NONVOTING[Non-Voting Members<br/>Maintainers<br/>11 members]
        EMERITUS[Emeritus Members<br/>8 former members]
    end
    
    subgraph "Decision Making"
        RFC[RFC Process<br/>Major Technical Decisions]
        CONSENSUS[Consensus Attempt]
        VOTE[Vote Among Voting Members<br/>if needed]
    end
    
    subgraph "Communication"
        MEETINGS[Monthly TSC Meetings]
        MAILING[Mailing List<br/>horovod-tsc@lists.lfai.foundation]
    end
    
    PROJECT --> CHAIR
    CHAIR --> VOTING
    CHAIR --> NONVOTING
    
    RFC --> CONSENSUS
    CONSENSUS --> VOTE
    
    CHAIR --> MEETINGS
    MEETINGS --> MAILING
    
    style CHAIR fill:#f9f9f9
    style RFC fill:#f9f9f9
```

**Key Decision-Making Principles:**

| Decision Type | Process |
|---------------|---------|
| Technical Direction | RFC (Request for Comments) proposal, unanimous consensus preferred |
| Code Changes | PR review by maintainers, at least one maintainer approval required |
| TSC Membership | Consensus attempt, then voting member vote if needed |
| Major Features | RFC discussion at TSC meeting, consensus or vote |

Non-voting members have commit access and participate in all TSC activities. Emeritus members remain welcome to participate in meetings.

**Sources:** [GOVERNANCE.md:1-69]()

---

## Contributing Code

### Code Style Requirements

Horovod enforces specific code formatting standards:

| Language | Tool | Configuration |
|----------|------|---------------|
| Python | `autopep8` | Must be applied to all Python code |
| C++ | `clang-format` | Must be applied to all C++ code |

### Contribution Requirements

All contributions must meet these requirements:

1. **Code Formatting**: Apply `autopep8` for Python and `clang-format` for C++
2. **Unit Tests**: Add unit tests for any new functionality
3. **Test Execution**: Run tests in both CPU and GPU environments
4. **Code of Conduct**: Adhere to the Linux Foundation's Code of Conduct

**Sources:** [CONTRIBUTING.md:1-15]()

---

## Development Workflow

The following diagram illustrates the complete development workflow from initial contribution to merged code:

```mermaid
graph TB
    subgraph "Local Development"
        FORK[Fork Repository]
        CLONE[Clone Fork]
        BRANCH[Create Feature Branch]
        CODE[Write Code]
        FORMAT[Apply Code Formatting<br/>autopep8 + clang-format]
        UNITTESTS[Write Unit Tests]
        LOCALTEST[Run Local Tests]
    end
    
    subgraph "Pull Request"
        PUSH[Push to Fork]
        PR[Create Pull Request]
        CICHECK[CI Workflow Triggers]
    end
    
    subgraph "CI/CD Pipeline"
        INITWORKFLOW[init-workflow job<br/>Check if tests needed]
        BUILDTEST[build-and-test job<br/>9 CPU configurations<br/>5 GPU configurations]
        BUILDKITE[Buildkite GPU Tests<br/>Triggered separately]
        RESULTS[ci-results workflow<br/>Publish test results]
    end
    
    subgraph "Review Process"
        REVIEW[Code Review by Maintainers]
        FEEDBACK[Address Feedback]
        APPROVE[Maintainer Approval]
        MERGE[Merge to Master]
    end
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> CODE
    CODE --> FORMAT
    FORMAT --> UNITTESTS
    UNITTESTS --> LOCALTEST
    
    LOCALTEST --> PUSH
    PUSH --> PR
    PR --> CICHECK
    
    CICHECK --> INITWORKFLOW
    INITWORKFLOW --> BUILDTEST
    INITWORKFLOW --> BUILDKITE
    BUILDTEST --> RESULTS
    BUILDKITE --> RESULTS
    
    PR --> REVIEW
    REVIEW --> FEEDBACK
    FEEDBACK --> CODE
    REVIEW --> APPROVE
    APPROVE --> MERGE
    
    style INITWORKFLOW fill:#f9f9f9
    style BUILDTEST fill:#f9f9f9
    style APPROVE fill:#f9f9f9
```

### Setting Up Development Environment

To set up a local development environment:

1. **Fork and Clone**: Fork the repository and clone your fork
2. **Install Dependencies**: Install Python dependencies and build tools
3. **Build from Source**: Follow instructions in [Setup and Installation](#3)
4. **Run Tests**: Execute test suites locally before pushing

### CI Workflow Execution

The CI workflow is automatically triggered on:

| Event | Description | Test Scope |
|-------|-------------|------------|
| Pull Request | PR to master branch | Full test suite (CPU + GPU) |
| Push to Master | Direct commit to master | Full test suite |
| Push to Tag | Release tag (v*.*.*) | Full test suite |
| Schedule | Daily at 10am UTC | Full test suite on master |
| Workflow Dispatch | Manual trigger | Full test suite |

**Sources:** [.github/workflows/ci.yaml:1-42](), [.github/gen-workflow-ci.py:25-45]()

---

## CI/CD Pipeline Overview

The Horovod CI/CD pipeline is implemented using GitHub Actions for CPU tests and Buildkite for GPU tests. The workflow configuration is automatically generated from Buildkite pipeline definitions.

```mermaid
graph TB
    subgraph "Workflow Generation"
        BUILDKITE_PIPELINE[.buildkite/gen-pipeline.sh<br/>Buildkite Pipeline Definition]
        GEN_SCRIPT[.github/gen-workflow-ci.py<br/>Workflow Generator]
        CI_YAML[.github/workflows/ci.yaml<br/>Generated Workflow]
    end
    
    subgraph "GitHub Actions Jobs"
        EVENT_FILE[event_file<br/>Upload event metadata]
        SETUP_PY[setup-py<br/>Test setup.py installation]
        INIT[init-workflow<br/>Check if tests needed]
        BUILD_TEST[build-and-test<br/>Matrix: 9 CPU configs]
        MACOS[build-and-test-macos<br/>Matrix: 3 configs]
        BK_TRIGGER[build-and-test-gpu-trigger<br/>Trigger Buildkite]
    end
    
    subgraph "Buildkite Execution"
        BK_BUILD[Build GPU Images<br/>6 configurations]
        BK_TEST[Run GPU Tests<br/>Single, Parallel, Cluster]
        BK_EXAMPLES[Integration Examples<br/>MNIST, Elastic, Spark]
    end
    
    subgraph "Results Publishing"
        BK_DOWNLOAD[buildkite job<br/>Download artifacts]
        PUBLISH[publish-test-results<br/>Aggregate and publish]
    end
    
    BUILDKITE_PIPELINE --> GEN_SCRIPT
    GEN_SCRIPT --> CI_YAML
    
    CI_YAML --> EVENT_FILE
    CI_YAML --> SETUP_PY
    CI_YAML --> INIT
    INIT --> BUILD_TEST
    INIT --> MACOS
    INIT --> BK_TRIGGER
    
    BK_TRIGGER --> BK_BUILD
    BK_BUILD --> BK_TEST
    BK_TEST --> BK_EXAMPLES
    
    BK_EXAMPLES --> BK_DOWNLOAD
    BUILD_TEST --> PUBLISH
    BK_DOWNLOAD --> PUBLISH
    
    style GEN_SCRIPT fill:#f9f9f9
    style INIT fill:#f9f9f9
    style BUILD_TEST fill:#f9f9f9
```

### Test Matrix Generation

The CI workflow generation process involves several key steps:

1. **Parse Buildkite Pipeline**: [.github/gen-workflow-ci.py:30-48]() executes `.buildkite/gen-pipeline.sh` to obtain the full Buildkite pipeline
2. **Extract Test Configurations**: [.github/gen-workflow-ci.py:50-65]() parses Docker images and test commands from pipeline
3. **Create Test Identifiers**: [.github/gen-workflow-ci.py:105-111]() generates unique test IDs from test labels
4. **Build Test Matrix**: [.github/gen-workflow-ci.py:114-123]() organizes tests by Docker image
5. **Generate Workflow**: [.github/gen-workflow-ci.py:302-398]() creates the complete GitHub Actions workflow with retry logic

### Test Categories

Tests are organized into multiple categories:

| Category | Description | Execution Mode |
|----------|-------------|----------------|
| Single Tests | Standalone pytest tests | Single process |
| Parallel Tests | Multi-process tests using `horovodrun` | 2 processes |
| Cluster Tests | Multi-node simulation tests | SSH-based coordination |
| Integration Tests | End-to-end examples (MNIST, Elastic, Spark) | Full workflows |

For detailed information on the CI/CD pipeline structure, see [CI/CD Pipeline](#8.1). For testing infrastructure details, see [Testing Infrastructure](#8.2).

**Sources:** [.github/gen-workflow-ci.py:1-547](), [.github/workflows/ci.yaml:1-1000]()

---

## Test Execution with Retries

The CI workflow implements automatic retry logic to handle flaky tests:

```mermaid
graph LR
    subgraph "Test Execution Flow"
        BUILD[Build Docker Image<br/>build step]
        ATTEMPT1[Test Attempt 1<br/>continue-on-error: true]
        CHECK1{Attempt 1<br/>Success?}
        ATTEMPT2[Test Attempt 2<br/>continue-on-error: true]
        CHECK2{Attempt 2<br/>Success?}
        ATTEMPT3[Test Attempt 3<br/>continue-on-error: false]
        SUCCESS[Test Success]
        FAILURE[Test Failure]
    end
    
    BUILD --> ATTEMPT1
    ATTEMPT1 --> CHECK1
    CHECK1 -->|Yes| SUCCESS
    CHECK1 -->|No| ATTEMPT2
    ATTEMPT2 --> CHECK2
    CHECK2 -->|Yes| SUCCESS
    CHECK2 -->|No| ATTEMPT3
    ATTEMPT3 --> SUCCESS
    ATTEMPT3 --> FAILURE
    
    style BUILD fill:#f9f9f9
    style SUCCESS fill:#f9f9f9
```

Each test attempt:
- Creates a separate artifact directory: `artifacts/${{ matrix.image }}/{test_id}_run_{attempt}`
- Runs with a timeout (10-30 minutes depending on test type)
- Captures JUnit XML output for result reporting

**Sources:** [.github/gen-workflow-ci.py:382-391](), [.github/workflows/ci.yaml:452-585]()

---

## Docker Test Environments

Horovod uses Docker Compose for reproducible test environments. Test images are defined with specific framework versions:

**Image Naming Convention**: `test-{cpu|gpu|mixed}-{backend}-py{version}-tf{version}-keras{version}-torch{version}-mxnet{version}-pyspark{version}`

Example configurations:

| Image | Python | TensorFlow | Keras | PyTorch | MXNet | PySpark |
|-------|--------|------------|-------|---------|-------|---------|
| test-cpu-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0 | 3.8 | 2.12.0 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| test-gpu-openmpi-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0 | 3.8 | 2.12.0 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| test-cpu-mpich-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0 | 3.8 | 2.12.0 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |

Builds are executed using Docker Compose with BuildKit:

```bash
docker compose -f docker-compose.test.yml build {image}
```

Test execution uses volume mounts for artifacts:

```bash
docker compose -f docker-compose.test.yml run \
  -e GITHUB_ACTIONS --rm \
  --volume "$(pwd)/artifacts/{image}:/artifacts" \
  {image} {test_command}
```

For more details on test environments and execution, see [Testing Infrastructure](#8.2).

**Sources:** [.github/workflows/ci.yaml:184-406](), [.github/workflows/ci.yaml:444-451]()

---

## Buildkite GPU Testing

GPU tests are executed on Buildkite infrastructure due to GitHub Actions' lack of GPU support. The workflow triggers Buildkite builds and downloads results.

### Buildkite Trigger Process

```mermaid
graph TB
    subgraph "GitHub Actions"
        CI[CI Workflow<br/>build-and-test success]
        TRIGGER[build-and-test-gpu-trigger<br/>Trigger Buildkite API]
        CONFIG[Configure Build<br/>branch, commit, mode]
    end
    
    subgraph "Buildkite"
        PIPELINE[horovod/horovod Pipeline]
        MODES[Pipeline Modes<br/>GPU NON HEADS<br/>GPU HEADS<br/>GPU MINIMAL]
        BUILD[Build GPU Images]
        TEST[Execute GPU Tests]
        ARTIFACTS[Upload Artifacts]
    end
    
    subgraph "Results Collection"
        DOWNLOAD[Download Buildkite Artifacts]
        UPLOAD[Upload to GitHub Actions]
        PUBLISH[Publish Test Results]
    end
    
    CI --> TRIGGER
    TRIGGER --> CONFIG
    CONFIG --> PIPELINE
    
    PIPELINE --> MODES
    MODES --> BUILD
    BUILD --> TEST
    TEST --> ARTIFACTS
    
    ARTIFACTS --> DOWNLOAD
    DOWNLOAD --> UPLOAD
    UPLOAD --> PUBLISH
    
    style TRIGGER fill:#f9f9f9
    style BUILD fill:#f9f9f9
```

### Pipeline Modes

Buildkite executes different test configurations based on the `PIPELINE_MODE` environment variable:

| Mode | Description | GPU Images Tested |
|------|-------------|-------------------|
| GPU NON HEADS | Stable framework versions | 6 images with released versions |
| GPU HEADS | Development framework versions | 1 image with nightly builds |
| GPU MINIMAL | Minimum supported versions | 1 image with minimum versions |

### Buildkite Configuration

For fork PRs, GPU tests are triggered from the `ci-results` workflow after CPU tests pass:

1. **Create Check Status**: [.github/workflows/ci-results.yaml:83-94]() creates a pending GitHub check
2. **Trigger Build**: [.github/workflows/ci-results.yaml:96-105]() triggers Buildkite with PR metadata
3. **Download Artifacts**: [.github/workflows/ci-results.yaml:116-125]() retrieves test results
4. **Update Status**: [.github/workflows/ci-results.yaml:143-156]() updates the GitHub check with final status

For more details on GPU testing infrastructure, see [Testing Infrastructure](#8.2) and [CI/CD Pipeline](#8.1).

**Sources:** [.github/workflows/ci.yaml:517-605](), [.github/workflows/ci-results.yaml:68-246](), [test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml:1-100]()

---

## Build System Overview

Horovod uses a CMake-based build system orchestrated through `setup.py`. The build process detects installed ML frameworks and communication backends, then compiles C++ extensions accordingly.

### Build Configuration Detection

The build system automatically detects:

| Component | Detection Method | Configuration Variable |
|-----------|------------------|------------------------|
| TensorFlow | `import tensorflow` | `HOROVOD_WITH_TENSORFLOW` |
| PyTorch | `import torch` | `HOROVOD_WITH_PYTORCH` |
| MXNet | `import mxnet` | `HOROVOD_WITH_MXNET` |
| MPI | Check for MPI installation | `HOROVOD_WITH_MPI` |
| NCCL | Check for NCCL libraries | `HOROVOD_WITH_NCCL` |
| Gloo | Default enabled | `HOROVOD_WITH_GLOO` |

Build configuration can be controlled via environment variables:

```bash
# Enable specific backends
HOROVOD_WITH_TENSORFLOW=1 HOROVOD_WITH_PYTORCH=1 pip install .

# Disable specific backends
HOROVOD_WITHOUT_TENSORFLOW=1 HOROVOD_WITHOUT_MPI=1 pip install .
```

The CI workflow tests minimal builds to ensure the build system works without all dependencies:

```bash
HOROVOD_WITHOUT_TENSORFLOW=1 \
HOROVOD_WITHOUT_PYTORCH=1 \
HOROVOD_WITHOUT_MXNET=1 \
HOROVOD_WITHOUT_GLOO=1 \
HOROVOD_WITHOUT_MPI=1 \
pip install .
```

For detailed information on the build system, CMake configuration, and cross-platform compilation, see [Build System Deep Dive](#8.4).

**Sources:** [.github/workflows/ci.yaml:53-75](), [.github/gen-workflow-ci.py:400-516]()

---

## Code Review and Merge Process

### Pull Request Checklist

Before submitting a PR, ensure:

- [ ] Code is formatted with `autopep8` (Python) and `clang-format` (C++)
- [ ] Unit tests added for new functionality
- [ ] All tests pass locally (CPU and GPU if applicable)
- [ ] PR description clearly explains the change
- [ ] Related issue is linked (if applicable)
- [ ] Documentation updated (if applicable)

### Review Process

1. **Automated Checks**: CI workflow runs automatically
   - Code formatting is validated
   - Test suite executes across all configurations
   - Build succeeds on all platforms

2. **Code Review**: At least one TSC maintainer reviews the PR
   - Non-voting members (maintainers) have commit access
   - Review focuses on code quality, design, and test coverage

3. **Approval and Merge**: After approval and passing CI
   - Maintainer merges to master
   - Changes are included in next release

### CI Workflow Validation

The CI workflow includes a self-validation step:

[.github/workflows/ci.yaml:96-104]() checks that the `ci.yaml` workflow is up-to-date with the generator script. If changes are made to `.github/gen-workflow-ci.py`, contributors must regenerate the workflow:

```bash
python .github/gen-workflow-ci.py
git add .github/workflows/ci.yaml
git commit -m "Update CI workflow"
```

**Sources:** [.github/workflows/ci.yaml:96-104](), [CONTRIBUTING.md:5-10]()

---

## Release Process

Horovod releases are published to PyPI using an automated GitHub Actions workflow.

### Release Workflow

```mermaid
graph LR
    subgraph "Trigger"
        TAG[Create GitHub Release<br/>Tag: v*.*.*]
        MANUAL[Manual Workflow Dispatch]
    end
    
    subgraph "Build Process"
        CHECKOUT[Checkout with Submodules]
        SETUP[Setup Python 3.7]
        TWINE[Install Twine + Build Tools]
    end
    
    subgraph "Publishing"
        SDIST[Build Source Distribution<br/>python setup.py sdist]
        UPLOAD[Upload to PyPI<br/>python -m twine upload]
    end
    
    TAG --> CHECKOUT
    MANUAL --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> TWINE
    TWINE --> SDIST
    SDIST --> UPLOAD
    
    style TAG fill:#f9f9f9
    style UPLOAD fill:#f9f9f9
```

The release workflow is defined in [.github/workflows/upload-pypi.yml:1-37]() and:

1. Triggers on GitHub release creation with semantic version tags (`v*.*.*`)
2. Checks out code with recursive submodules
3. Builds source distribution using `setup.py sdist`
4. Uploads to PyPI using credentials from GitHub secrets

Binary wheels are not pre-built due to the large number of framework version combinations. Users install from source, and the build system compiles extensions for their specific environment.

**Sources:** [.github/workflows/upload-pypi.yml:1-37]()

---

## Code Quality and Security

### CodeQL Analysis

Horovod runs automated security analysis using GitHub CodeQL on two tracks:

**Python Analysis**: [.github/workflows/codeql-analysis.yml:34-57]()
- Installs Python dependencies
- Scans Python code for security vulnerabilities
- Runs on push, PR, and weekly schedule

**C++ Analysis**: [.github/workflows/codeql-analysis.yml:59-166]()
- Builds C++ code in Docker container
- Traces compilation for comprehensive analysis
- Captures code generated during build process

The C++ analysis workflow modifies the Docker test images to:
1. Install CodeQL distribution
2. Initialize CodeQL database
3. Trace CMake build process
4. Extract database for analysis

**Sources:** [.github/workflows/codeql-analysis.yml:1-167]()

---

## Summary

Contributing to Horovod involves:

1. **Understanding Governance**: TSC structure and decision-making process
2. **Following Guidelines**: Code formatting, testing, and submission requirements
3. **Development Workflow**: Fork, develop, test locally, submit PR
4. **CI/CD Pipeline**: Automated testing across multiple configurations
5. **Review Process**: Code review by maintainers, approval, and merge

For detailed information on specific aspects of the development process, refer to:
- [CI/CD Pipeline](#8.1) - Detailed CI/CD infrastructure
- [Testing Infrastructure](#8.2) - Test organization and execution
- [Contributing Guide](#8.3) - Detailed contribution guidelines
- [Build System Deep Dive](#8.4) - CMake configuration and compilation

**Sources:** [GOVERNANCE.md:1-69](), [CONTRIBUTING.md:1-15](), [.github/workflows/ci.yaml:1-1000](), [.github/gen-workflow-ci.py:1-547]()

---


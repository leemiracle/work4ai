<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 8 Development Infrastructure · fetched 2026-11-13 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/automatic-pr-update.yml](.github/workflows/automatic-pr-update.yml)
- [.github/workflows/ci-docs-tests.yml](.github/workflows/ci-docs-tests.yml)
- [.github/workflows/ci-github-actions.yml](.github/workflows/ci-github-actions.yml)
- [.github/workflows/ci-model-regression-on-schedule.yml](.github/workflows/ci-model-regression-on-schedule.yml)
- [.github/workflows/ci-model-regression.yml](.github/workflows/ci-model-regression.yml)
- [.github/workflows/continous-integration.yml](.github/workflows/continous-integration.yml)
- [.github/workflows/dependabot-batch-updater.yml](.github/workflows/dependabot-batch-updater.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/nightly_release.yml](.github/workflows/nightly_release.yml)
- [.github/workflows/rasa-install-cron-check.yml](.github/workflows/rasa-install-cron-check.yml)
- [.github/workflows/security-scans.yml](.github/workflows/security-scans.yml)
- [.github/workflows/spellcheck.yml](.github/workflows/spellcheck.yml)
- [CHANGELOG.mdx](CHANGELOG.mdx)
- [LICENSE.txt](LICENSE.txt)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rasa/version.py](rasa/version.py)
- [scripts/prepare_nightly_release.py](scripts/prepare_nightly_release.py)
- [scripts/release.py](scripts/release.py)

</details>



## Purpose and Scope

This document describes the development infrastructure for Rasa Open Source, including the build system, dependency management, CI/CD pipeline, testing infrastructure, release processes, and development tooling. This covers the technical systems that enable development, testing, and deployment of Rasa, but not the runtime architecture or training systems themselves.

For information about the runtime server and deployment configurations, see [Server Deployment](#7.1). For training workflows and model evaluation, see [Training and Evaluation](#5). For the CLI commands used during development, see [Command Line Interface](#8.4).

---

## Build System and Dependencies

### Poetry-Based Dependency Management

Rasa uses Poetry for package and dependency management. The project configuration is centralized in [pyproject.toml:1-345]().

**Core Configuration Files:**

```mermaid
graph LR
    pyproject["pyproject.toml<br/>Project metadata<br/>Dependencies<br/>Tool configs"]
    poetrylock["poetry.lock<br/>Locked versions<br/>Dependency graph"]
    versionpy["rasa/version.py<br/>__version__ = '3.6.21'"]
    poetryversion[".github/poetry_version.txt<br/>Poetry version constraint"]
    
    pyproject -->|generates| poetrylock
    pyproject -->|references| versionpy
    poetryversion -->|used by| CI["CI/CD workflows"]
    poetrylock -->|used by| CI
```

**Major Dependency Groups:**

| Group | Key Packages | Configuration |
|-------|-------------|---------------|
| **Core ML** | `tensorflow`, `tensorflow-text`, `tensorflow_hub`, `scikit-learn`, `scipy`, `numpy` | Platform-specific versions ([pyproject.toml:179-207]()) |
| **NLU Optional** | `spacy`, `transformers`, `sentencepiece`, `jieba` | `extras=['full']` or individual extras ([pyproject.toml:222-227]()) |
| **Web Framework** | `sanic ~21.12`, `sanic-cors`, `sanic-jwt`, `sanic-routing` | Required ([pyproject.toml:118-122]()) |
| **Persistence** | `redis >=4.5.3`, `SQLAlchemy >=1.4.0`, `pymongo >=3.8` | Required ([pyproject.toml:97-303]()) |
| **Messaging** | `confluent-kafka >=1.9.2`, `aio-pika >=6.7.1` | Required ([pyproject.toml:149-152]()) |
| **Development** | `pytest`, `black`, `ruff`, `mypy`, `bandit`, `towncrier` | Dev dependencies ([pyproject.toml:308-344]()) |

**Platform-Specific TensorFlow Variants:**

```mermaid
graph TB
    subgraph "TensorFlow Selection"
        Platform{"Platform?"}
        
        Platform -->|"Linux x86_64"| TF_Linux["tensorflow==2.12.0"]
        Platform -->|"Linux ARM64"| TF_ARM["tensorflow-cpu-aws==2.12.0"]
        Platform -->|"macOS Intel"| TF_macOS["tensorflow==2.12.0"]
        Platform -->|"macOS M1/M2"| TF_macOS_ARM["tensorflow-macos==2.12.0"]
        Platform -->|"Windows"| TF_Win["tensorflow-intel==2.12.0"]
        
        TF_macOS_ARM -.->|"optional extras=['metal']"| TF_Metal["tensorflow-metal==0.8.0<br/>GPU acceleration"]
    end
    
    subgraph "Marker Conditions"
        TF_Linux -->|"sys_platform == 'linux'"| Markers1
        TF_ARM -->|"platform_machine in ['arm64', 'aarch64']"| Markers1
        TF_macOS_ARM -->|"sys_platform == 'darwin' and platform_machine == 'arm64'"| Markers1
        TF_Win -->|"sys_platform == 'win32'"| Markers1
    end
```

The platform-specific dependencies are defined in [pyproject.toml:250-278](). Poetry automatically selects the correct variant based on environment markers.

**Installation Targets:**

```makefile
# From Makefile:65-74
install:
    poetry run python -m pip install -U pip
    poetry install

install-full: install-mitie
    poetry install -E full
```

The `install-full` target installs all optional dependencies including spacy, transformers, and jieba.

**Sources:** [pyproject.toml:1-345](), [poetry.lock:1-575](), [Makefile:65-74]()

---

### Tool Configurations

[pyproject.toml:5-88]() configures all development tools:

**Code Formatting (Black):**
```toml
[tool.black]
line-length = 88
target-version = ["py38", "py39", "py310"]
exclude = "((.eggs | .git | .pytest_cache | build | dist))"
```

**Linting (Ruff):**
```toml
[tool.ruff]
line-length = 88
select = ["D", "E", "F", "W", "RUF"]
ignore = ["D100", "D104", "D105", "RUF001", "RUF002", "RUF003", "RUF005"]

[tool.ruff.pydocstyle]
convention = "google"
```

**Type Checking (MyPy):**
```toml
[tool.mypy]
disallow_untyped_calls = true
disallow_incomplete_defs = true
disallow_untyped_defs = true
disallow_untyped_decorators = true
warn_redundant_casts = true
warn_unused_ignores = true
```

**Testing (Pytest):**
```toml
[tool.pytest.ini_options]
markers = [
    "category_cli",
    "category_core_featurizers",
    "category_policies",
    "category_nlu_featurizers",
    "category_nlu_predictors",
    "category_full_model_training",
    "category_other_unit_tests",
    "category_performance",
    "flaky"
]
timeout = 60
asyncio_mode = "auto"
```

**Sources:** [pyproject.toml:5-88](), [pyproject.toml:240-248]()

---

## CI/CD Pipeline Architecture

### GitHub Actions Workflow Structure

```mermaid
graph TB
    subgraph "Entry Points"
        Push["Push to main/tags"]
        PR["Pull Request"]
        Schedule["Scheduled (cron)"]
    end
    
    subgraph "Main CI Workflow"
        Changes["changes job<br/>.github/workflows/continous-integration.yml:45-84<br/>Detect file changes via dorny/paths-filter"]
        
        Changes --> FilterDecision{"Files changed?"}
        
        FilterDecision -->|"backend=true"| Quality["quality job<br/>- Ruff, Black linting<br/>- MyPy type checking<br/>- Docstring validation<br/>- Bandit security scan"]
        
        FilterDecision -->|"backend=true"| TestMatrix["test job<br/>Matrix:<br/>- Python 3.8, 3.9, 3.10<br/>- Ubuntu, Windows<br/>- 8 test categories<br/>Parallel execution"]
        
        FilterDecision -->|"docs=true"| DocWait["wait_for_docs_tests<br/>Waits for separate<br/>doc workflow completion"]
        
        FilterDecision -->|"backend=true"| Integration["integration_test job<br/>Docker services:<br/>redis, postgres, mongo<br/>kafka, rabbitmq"]
    end
    
    subgraph "Test Categories"
        TestMatrix --> CLI["test-cli"]
        TestMatrix --> CoreFeat["test-core-featurizers"]
        TestMatrix --> Policies["test-policies"]
        TestMatrix --> NLUFeat["test-nlu-featurizers"]
        TestMatrix --> NLUPred["test-nlu-predictors"]
        TestMatrix --> FullModel["test-full-model-training"]
        TestMatrix --> Other["test-other-unit-tests"]
        TestMatrix --> Perf["test-performance"]
    end
    
    subgraph "Coverage"
        CLI --> Coverage["Coverage Upload<br/>CodeClimate reporting"]
        CoreFeat --> Coverage
        Policies --> Coverage
        NLUFeat --> Coverage
        NLUPred --> Coverage
        FullModel --> Coverage
        Other --> Coverage
        Perf --> Coverage
    end
    
    Push --> Changes
    PR --> Changes
```

**Workflow File:** [.github/workflows/continous-integration.yml:1-1077]()

**Concurrency Control:**

[.github/workflows/continous-integration.yml:11-13]() prevents duplicate runs:
```yaml
concurrency:
  group: continous-integration-${{ github.ref }}
  cancel-in-progress: true
```

**Change Detection:**

The `changes` job uses [.github/change_filters.yml]() to determine which tests to run:
- `backend`: Triggers when `rasa/**`, `tests/**`, `pyproject.toml`, etc. are modified
- `docker`: Triggers on `docker/**` changes
- `docs`: Triggers on `docs/**` changes

**Sources:** [.github/workflows/continous-integration.yml:1-1077]()

---

### Test Infrastructure

**Test Execution Flow:**

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Setup as Setup Environment
    participant Poetry as Poetry/Cache
    participant PrepTests as Prepare Tests
    participant Pytest as pytest
    participant Coverage as Coverage
    
    GH->>Setup: actions/setup-python@...
    Setup->>Setup: Python 3.8/3.9/3.10
    
    GH->>Poetry: Read poetry version<br/>scripts/poetry-version.sh
    Poetry->>Poetry: Install Poetry via snok/install-poetry
    Poetry->>Poetry: Load cache (.venv)<br/>actions/cache@...
    
    alt Cache miss or label: clear-poetry-cache
        Poetry->>Poetry: python -m venv create .venv
        Poetry->>Poetry: poetry install-full
    end
    
    Poetry->>PrepTests: Prepare test data
    
    alt NLU tests
        PrepTests->>PrepTests: make prepare-spacy<br/>Download en_core_web_md, de_core_news_sm
        PrepTests->>PrepTests: make prepare-mitie<br/>Download MITIE model
        PrepTests->>PrepTests: make prepare-transformers<br/>Download HF models
    end
    
    PrepTests->>Pytest: make test-{category}<br/>PYTEST_MARKER="category_X and (not flaky)"
    
    Pytest->>Pytest: OMP_NUM_THREADS=1<br/>TF_CPP_MIN_LOG_LEVEL=2<br/>TRANSFORMERS_OFFLINE=1
    
    Pytest->>Pytest: pytest tests -n $(JOBS)<br/>--dist loadscope<br/>-m "$(PYTEST_MARKER)"<br/>--cov rasa
    
    Pytest->>Coverage: Store .coverage.{category}
    Coverage->>Coverage: Upload to CodeClimate
```

**Test Categories and Execution:**

| Category | Pytest Marker | Additional Setup | Make Target |
|----------|---------------|------------------|-------------|
| CLI | `category_cli and (not flaky)` | None | `test-cli` |
| Core Featurizers | `category_core_featurizers and (not flaky)` | None | `test-core-featurizers` |
| Policies | `category_policies and (not flaky)` | None | `test-policies` |
| NLU Featurizers | `category_nlu_featurizers and (not flaky)` | spacy, mitie, transformers | `test-nlu-featurizers` |
| NLU Predictors | `category_nlu_predictors and (not flaky)` | spacy, mitie | `test-nlu-predictors` |
| Full Model Training | `category_full_model_training and (not flaky)` | spacy, mitie, transformers | `test-full-model-training` |
| Other Unit Tests | `category_other_unit_tests and (not flaky)` | spacy, mitie | `test-other-unit-tests` |
| Performance | `category_performance and (not flaky)` | None | `test-performance` |
| Flaky Tests | `flaky` | spacy, mitie | `test-flaky` |

**Test Execution Configuration:**

[Makefile:141-197]() defines the test execution:
```makefile
test: clean
    OMP_NUM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2 poetry run pytest tests \
        -n $(JOBS) --dist loadscope --cov rasa \
        --ignore $(INTEGRATION_TEST_FOLDER)

test-marker: clean
    TRANSFORMERS_OFFLINE=1 OMP_NUM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2 \
        poetry run pytest tests -n $(JOBS) --dist loadscope \
        -m "$(PYTEST_MARKER)" --cov rasa \
        --ignore $(INTEGRATION_TEST_FOLDER) $(DD_ARGS)
```

Environment variables:
- `OMP_NUM_THREADS=1`: Limit OpenMP threads to avoid oversubscription
- `TF_CPP_MIN_LOG_LEVEL=2`: Suppress TensorFlow warnings
- `TRANSFORMERS_OFFLINE=1`: Use cached transformer models only
- `JOBS`: Number of parallel workers (defaults to 1, can be set via environment)
- `DD_ARGS`: Datadog tracing arguments (optional)

**Integration Testing:**

[Makefile:146-153]() runs integration tests with Docker services:
```makefile
test-integration:
    OMP_NUM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2 poetry run pytest \
        $(INTEGRATION_TEST_FOLDER) -n $(JOBS) \
        -m $(INTEGRATION_TEST_PYTEST_MARKERS) --dist loadgroup
```

Integration tests use `--dist loadgroup` to ensure tests in the same group run on the same worker (important for stateful external services).

**Sources:** [.github/workflows/continous-integration.yml:232-409](), [Makefile:141-197](), [pyproject.toml:240-248]()

---

### Model Regression Testing

**GPU-Based Regression Testing Architecture:**

```mermaid
graph TB
    subgraph "Trigger & Configuration"
        Trigger["PR with label:<br/>status:model-regression-tests<br/>OR<br/>Scheduled (weekly)"]
        Comment["PR Comment:<br/>/modeltest<br/>dataset: [...]<br/>config: [...]<br/>type: [nlu, core]"]
        
        Trigger --> ReadConfig["read_test_configuration job<br/>Parse configuration<br/>Generate matrix"]
        Comment --> ReadConfig
    end
    
    subgraph "Matrix Generation"
        ReadConfig --> DatasetRepo["Checkout dataset repo<br/>secrets.DATASET_REPOSITORY<br/>branch: main or specified"]
        DatasetRepo --> Gomplate["gomplate templating<br/>dataset_config_mapping.json<br/>→ JSON matrix"]
        Gomplate --> Matrix["Test Matrix:<br/>[{dataset, config, type, index_repetition}]"]
    end
    
    subgraph "Runner Deployment"
        Matrix --> CheckGPU{"GPU runner needed?"}
        CheckGPU -->|"Label: runner:gpu"| DeployGPU["deploy_runner_gpu job<br/>GKE cluster deployment"]
        
        DeployGPU --> TFVersion["Read TF version<br/>scripts/read_tensorflow_version.sh"]
        TFVersion --> CUDAConfig["Select CUDA/cuDNN<br/>.github/configs/tf-cuda.json"]
        CUDAConfig --> K8sDeploy["kubectl apply<br/>github-runner-$GITHUB_RUN_ID<br/>NUM_REPLICAS=min(matrix_length, 3)"]
    end
    
    subgraph "Test Execution"
        K8sDeploy --> GPUJob["model_regression_test_gpu<br/>runs-on: [self-hosted, gpu, ${{ github.run_id }}]"]
        
        GPUJob --> StartDD["Start Datadog Agent<br/>.github/scripts/start_dd_agent.sh<br/>NVML_INTERVAL_IN_SEC=1"]
        StartDD --> ValidateGPU[".github/scripts/validate_gpus.py<br/>Ensure GPUs available"]
        ValidateGPU --> Download["Download pretrained models<br/>.github/scripts/download_pretrained.py"]
        Download --> TrainTest["Train & Test:<br/>rasa train nlu/core<br/>rasa test nlu/core"]
        TrainTest --> PublishMetrics["Publish to Datadog<br/>Training/test time<br/>Performance metrics<br/>GPU utilization"]
    end
    
    subgraph "Reporting"
        PublishMetrics --> Compare["Compare vs baseline<br/>PERFORMANCE_DROP_THRESHOLD=-0.05"]
        Compare --> Report["Generate report.json<br/>Comment on PR"]
    end
```

**Configuration Format:**

Model regression tests are configured via PR comments:

```yaml
/modeltest
  dataset: [FormBot, ResponseSelector, HelpdeskBot, Hermit]
  config: ["DIET", "Sparse + BERT + DIET(seq) + ResponseSelector(t2t)"]
  type: [nlu, core]
  dataset_branch: main
```

**Matrix Generation Process:**

1. [.github/workflows/ci-model-regression.yml:46-54]() finds the comment with `body-includes: "^/modeltest"`
2. [.github/workflows/ci-model-regression.yml:96-109]() uses gomplate to transform configuration:
   ```bash
   matrix=$(gomplate \
     -d mapping=./dataset/dataset_config_mapping.json \
     -d github=https://api.github.com/repos/.../comments/... \
     -f .github/templates/model_regression_test_config_to_json.tmpl)
   ```
3. Outputs JSON array: `[{dataset, config, type, index_repetition}, ...]`

**GPU Runner Deployment:**

[.github/workflows/ci-model-regression.yml:158-240]() deploys ephemeral GPU runners:

1. Read TensorFlow version: `scripts/read_tensorflow_version.sh` parses `poetry.lock`
2. Select CUDA/cuDNN: [.github/configs/tf-cuda.json]() maps TF version → Docker image tag
3. Deploy to GKE: 
   ```yaml
   kubectl apply -f runner_deployment.yaml
   kubectl -n github-runner rollout status --timeout=15m \
       deployment/github-runner-$GITHUB_RUN_ID
   ```
4. Runners are labeled: `[self-hosted, gpu, "${{ github.run_id }}"]`

**Test Execution:**

[.github/workflows/ci-model-regression.yml:241-540]() runs tests on GPU runners:

```bash
# Environment
export LD_LIBRARY_PATH="/usr/local/cuda/extras/CUPTI/lib64:/usr/local/cuda/lib64:/usr/local/nvidia/lib:/usr/local/nvidia/lib64"

# Validate GPUs
poetry run python .github/scripts/validate_gpus.py

# Train
poetry run rasa train nlu -u "${DATASET_DIR}/${DATASET}/${TRAIN_DIR}" \
    -c "dataset/configs/${CONFIG}" --out "${DATASET_DIR}/models/${DATASET}/${CONFIG}"

# Test
poetry run rasa test nlu -u "${DATASET_DIR}/$DATASET/${TEST_DIR}" \
    -m "${DATASET_DIR}/models/$DATASET/$CONFIG" \
    --out "${{ github.workspace }}/results/$DATASET/$CONFIG"
```

**Datadog Integration:**

Tests publish metrics to Datadog:
- Training duration
- Test duration  
- Model performance (accuracy, precision, recall, F1)
- GPU utilization (via NVML every 1 second)
- Memory usage

Metrics are tagged with:
- `dataset_name`
- `config`
- `type` (nlu/core)
- `branch`
- `github_sha`
- `accelerator_type` (GPU/CPU)

**Sources:** [.github/workflows/ci-model-regression.yml:1-656](), [.github/workflows/ci-model-regression-on-schedule.yml:1-456]()

---

## Release Process

### Version Management

**Version Source of Truth:**

```mermaid
graph LR
    versionpy["rasa/version.py<br/>__version__ = '3.6.21'<br/>Single source of truth"]
    pyproject["pyproject.toml<br/>[tool.poetry]<br/>version = '3.6.21'"]
    changelog["CHANGELOG.mdx<br/>Generated by towncrier"]
    
    versionpy -->|"Written by<br/>scripts/release.py"| pyproject
    versionpy -->|"Used by<br/>rasa.__version__"| Runtime["Runtime code"]
    changelog -->|"Towncrier reads<br/>version from"| versionpy
```

[rasa/version.py:1-4]():
```python
# this file will automatically be changed,
# do not add anything but the version number here!
__version__ = "3.6.21"
```

**Semantic Versioning:**

Rasa follows [Semantic Versioning](https://semver.org/):
- **MAJOR**: Incompatible API changes or breaking changes
- **MINOR**: Backward-compatible functionality additions  
- **PATCH**: Backward-compatible bug fixes

Pre-release formats:
- Alpha: `X.Y.ZalphaW` (e.g., `3.7.0alpha1`)
- Release Candidate: `X.Y.ZrcW` (e.g., `3.7.0rc1`)

**Sources:** [rasa/version.py:1-4](), [pyproject.toml:10-23]()

---

### Release Script Workflow

```mermaid
flowchart TD
    Start["Developer runs:<br/>make release"] --> CheckDeps["Verify dependencies<br/>especially rasa-sdk version"]
    
    CheckDeps --> SelectVersion["Interactive version selection<br/>scripts/release.py<br/>- major/minor/patch<br/>- alpha/rc<br/>- explicit version"]
    
    SelectVersion --> BranchDecision{"Release type?"}
    
    BranchDecision -->|"Major/Minor"| CreateBranch["Create release branch:<br/>git checkout -b X.Y.x<br/>git push origin X.Y.x"]
    BranchDecision -->|"Patch"| CheckoutBranch["Checkout existing:<br/>git checkout X.Y.x"]
    
    CreateBranch --> UpdateSDK
    CheckoutBranch --> UpdateSDK
    
    UpdateSDK["Update pyproject.toml:<br/>rasa-sdk = '~X.Y.Z'<br/>poetry update"] --> GenerateChangelog["Generate changelog:<br/>poetry run towncrier<br/>--version X.Y.Z<br/>Collects ./changelog/*.md"]
    
    GenerateChangelog --> UpdateVersions["Update version files:<br/>- rasa/version.py<br/>- pyproject.toml"]
    
    UpdateVersions --> Commit["Git commit:<br/>'Prepare release X.Y.Z'<br/>git add rasa/version.py<br/>pyproject.toml CHANGELOG.mdx"]
    
    Commit --> CreatePR["Create PR:<br/>Against X.Y.x branch"]
    
    CreatePR --> Review["Code review"]
    Review --> Merge["Merge PR"]
    
    Merge --> Tag["Tag release:<br/>git checkout X.Y.x<br/>git pull<br/>git tag X.Y.Z -m 'next release'<br/>git push origin X.Y.Z --tags"]
    
    Tag --> GHActions["GitHub Actions triggered"]
    
    subgraph "Automated Build & Deploy"
        GHActions --> CopyKeys["Copy telemetry keys:<br/>./scripts/write_keys_file.sh<br/>RASA_TELEMETRY_WRITE_KEY<br/>RASA_EXCEPTION_WRITE_KEY"]
        CopyKeys --> BuildPython["Build Python package:<br/>poetry build"]
        BuildPython --> PublishPyPI["Publish to PyPI:<br/>GCP Artifact Registry"]
        
        GHActions --> BuildDocker["Build Docker images:<br/>docker buildx bake<br/>--platform linux/amd64,linux/arm64"]
        BuildDocker --> PublishDocker["Publish to registries:<br/>- Docker Hub<br/>- GCP Artifact Registry"]
        
        PublishPyPI --> SlackNotify["Post to Slack:<br/>#product channel"]
        PublishDocker --> SlackNotify
    end
```

**Release Script:** [scripts/release.py:1-380]()

Key functions:
- `parse_next_version()`: Parses version input (major/minor/micro/alpha/rc or explicit version)
- `generate_changelog()`: Runs towncrier to collect changelog entries from `./changelog/`
- `write_version_file()`: Updates [rasa/version.py:1-4]()
- `write_version_to_pyproject()`: Updates [pyproject.toml:10-12]()

**Towncrier Configuration:**

[pyproject.toml:29-67]() configures changelog generation:
```toml
[tool.towncrier]
package = "rasa"
filename = "CHANGELOG.mdx"
directory = "./changelog"
template = "./changelog/_template.md.jinja2"
title_format = "## [{version}] - {project_date}"
issue_format = "[#{issue}](https://github.com/rasahq/rasa/issues/{issue})"

[[tool.towncrier.type]]
directory = "removal"
name = "Deprecations and Removals"

[[tool.towncrier.type]]
directory = "feature"
name = "Features"

[[tool.towncrier.type]]
directory = "bugfix"
name = "Bugfixes"
```

Changelog entries are markdown files in subdirectories:
- `./changelog/removal/` - Deprecations and removals
- `./changelog/feature/` - New features
- `./changelog/improvement/` - Improvements
- `./changelog/bugfix/` - Bug fixes
- `./changelog/doc/` - Documentation changes
- `./changelog/misc/` - Miscellaneous internal changes

**Release Automation:**

When a tag is pushed, [.github/workflows/continous-integration.yml:1-1077]() triggers deployment jobs that:
1. Copy telemetry/exception keys via `scripts/write_keys_file.sh`
2. Build with `poetry build`
3. Publish to PyPI via GCP Artifact Registry
4. Build multi-platform Docker images
5. Publish Docker images to Docker Hub and GCP Artifact Registry
6. Post notification to Slack `#product` channel

**Sources:** [scripts/release.py:1-380](), [pyproject.toml:29-67](), [Makefile:231-232]()

---

### Nightly Builds

```mermaid
flowchart TD
    Cron["Schedule: 0 1 * * 1-5<br/>(1am weekdays)"] --> TagJob["run_script_and_tag_nightly_release"]
    
    TagJob --> GetVersion["Read version from rasa/version.py:<br/>import rasa.version<br/>__version__"]
    GetVersion --> ComposeTag["Compose nightly tag:<br/>X.Y.Z.devYYYYMMDD<br/>e.g., 3.6.21.dev20250115"]
    
    ComposeTag --> CreateTag["Create and push tag:<br/>git tag -a $TAG<br/>-m 'This is an internal development build'<br/>git push origin $TAG --tags"]
    
    CreateTag --> DeployJob["deploy job<br/>needs: run_script_and_tag_nightly_release"]
    CreateTag --> DockerJob["docker job<br/>needs: run_script_and_tag_nightly_release"]
    
    DeployJob --> ModifyPackage["scripts/prepare_nightly_release.py<br/>- name: 'rasa-nightly'<br/>- version: X.Y.Z.devYYYYMMDD<br/>- packages: [{'include': 'rasa'}]"]
    ModifyPackage --> BuildPython["poetry build"]
    BuildPython --> PublishNightly["Publish to GCP Artifact Registry:<br/>europe-west3-python.pkg.dev/rasa-releases/rasa/<br/>Package: rasa-nightly"]
    
    DockerJob --> BuildDockerNightly["docker buildx bake<br/>Multi-platform:<br/>linux/amd64, linux/arm64"]
    BuildDockerNightly --> PublishDockerDev["Publish to DEV_REGISTRY:<br/>europe-west3-docker.pkg.dev/rasa-ci-cd/rasa/<br/>Tags: X.Y.Z.devYYYYMMDD,<br/>X.Y.Z.devYYYYMMDD-full"]
```

**Nightly Schedule:** [.github/workflows/nightly_release.yml:3-6]()
```yaml
on:
  schedule:
    - cron: 0 1 * * 1-5  # 1am UTC, Monday-Friday
  workflow_dispatch:  # Also manually triggerable
```

**Tag Composition:**

[.github/workflows/nightly_release.yml:27-42]() creates nightly tags:
```bash
DATE=$(date +'%Y%m%d')
LATEST_RASA_MINOR=$(python -c "import sys; sys.path.append('rasa'); from rasa.version import __version__; print(__version__)")
GH_TAG=${LATEST_RASA_MINOR}.dev${DATE}
# Example: 3.6.21.dev20250115
```

**Package Modification:**

[scripts/prepare_nightly_release.py:34-64]() modifies package metadata:
```python
data = toml.load(pyproject_file)
data["tool"]["poetry"]["name"] = "rasa-nightly"
data["tool"]["poetry"]["version"] = str(version)  # X.Y.Z.devYYYYMMDD
data["tool"]["poetry"]["packages"] = [{"include": "rasa"}]
```

This creates a separate PyPI package `rasa-nightly` that users can install to test the latest development version:
```bash
pip install rasa-nightly
```

**Docker Images:**

Nightly Docker images are published to the dev registry:
- `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa:X.Y.Z.devYYYYMMDD`
- `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa:X.Y.Z.devYYYYMMDD-full`

**Sources:** [.github/workflows/nightly_release.yml:1-199](), [scripts/prepare_nightly_release.py:1-93]()

---

## Documentation Infrastructure

### Documentation Build Pipeline

```mermaid
graph TB
    subgraph "Source Files"
        MDX["docs/docs/**/*.mdx<br/>Markdown with JSX"]
        Static["docs/static/<br/>Images, OpenAPI specs"]
        Config["docs/docusaurus.config.js<br/>Site configuration"]
        Templates["docs/src/<br/>React components"]
    end
    
    subgraph "Pre-build Phase"
        Poetry["Install Python deps:<br/>poetry install"]
        Yarn["Install Node deps:<br/>cd docs && yarn install"]
        PreBuildScript["poetry run yarn pre-build<br/>Generate API docs<br/>Process templates"]
    end
    
    subgraph "Build Phase"
        Docusaurus["yarn build<br/>Docusaurus compiler<br/>Node.js 12.x"]
        Versioning["Version handling:<br/>Current + tagged versions"]
    end
    
    subgraph "Output"
        StaticSite["docs/build/<br/>Static HTML/CSS/JS<br/>Optimized bundles"]
        DocBranch["documentation branch<br/>Git repository"]
    end
    
    subgraph "Deployment"
        PushScript["./scripts/push_docs_to_branch.sh<br/>Force push to documentation branch"]
        Netlify["Netlify<br/>Listens to documentation branch<br/>Auto-deploys to docs.rasa.com"]
    end
    
    MDX --> PreBuildScript
    Static --> PreBuildScript
    Config --> PreBuildScript
    Templates --> PreBuildScript
    Poetry --> PreBuildScript
    Yarn --> PreBuildScript
    
    PreBuildScript --> Docusaurus
    Docusaurus --> Versioning
    Versioning --> StaticSite
    StaticSite --> PushScript
    PushScript --> DocBranch
    DocBranch --> Netlify
```

**Documentation Workflow:** [.github/workflows/documentation.yml:1-241]()

**Trigger Conditions:**

[.github/workflows/documentation.yml:60-99]() evaluates whether to build docs:

1. For tag builds:
   ```bash
   git describe --tags --match="3.6.[0-9]*" --abbrev=0 HEAD
   python scripts/evaluate_release_tag.py $TAG_NAME
   # Only builds if tag version >= latest tagged version
   ```

2. For `main` branch: Always builds

3. For pull requests: Preview only (if not from fork)

**Prebuild Phase:**

[.github/workflows/documentation.yml:101-189]() runs prebuild:
```yaml
- name: Install Dependencies
  run: make install install-docs

- name: Pre-build Docs
  run: make prepare-docs

- name: Push docs to documentation branch
  run: ./scripts/push_docs_to_branch.sh
```

[Makefile:216-217]():
```makefile
prepare-docs:
    cd docs/ && poetry run yarn pre-build
```

**Documentation Branch Push:**

[.github/workflows/documentation.yml:164-178]() pushes to the `documentation` branch:
```bash
eval "$(ssh-agent -s)"
echo "$GH_DOCS_WRITE_KEY" > $TMP_SSH_KEY_PATH
ssh-add $TMP_SSH_KEY_PATH

git config --global user.email "builds@github-ci.com"
git config --global user.name "GitHub CI"
git remote set-url --push origin "git@github.com:${{github.repository}}"

./scripts/push_docs_to_branch.sh
```

**Netlify Deployment:**

Netlify is configured to:
1. Watch the `documentation` branch
2. Automatically rebuild and deploy on any push
3. Serve at `docs.rasa.com`

**Pull Request Previews:**

[.github/workflows/documentation.yml:190-237]() creates preview deployments:
```makefile
preview-docs:
    cd docs/ && yarn build && yarn deploy-preview \
        --alias=${PULL_REQUEST_NUMBER} \
        --message="Preview for Pull Request #${PULL_REQUEST_NUMBER}"
```

**Documentation Commands:**

[Makefile:216-229]():
```makefile
prepare-docs:
    cd docs/ && poetry run yarn pre-build

docs: prepare-docs
    cd docs/ && yarn build

livedocs:
    cd docs/ && poetry run yarn start

test-docs: generate-pending-changelog docs
    poetry run pytest tests/docs/*

lint-docs: generate-pending-changelog docs
    cd docs/ && yarn mdx-lint
```

**Sources:** [.github/workflows/documentation.yml:1-241](), [Makefile:216-229]()

---

## Development Tools

### Code Quality Toolchain

```mermaid
graph TB
    subgraph "Formatting"
        Black["black<br/>Opinionated formatter<br/>Line length: 88<br/>Target: py38-py310"]
    end
    
    subgraph "Linting"
        Ruff["ruff<br/>Fast Python linter<br/>Rules: D, E, F, W, RUF<br/>Google docstring convention"]
        DocstringLint["lint_python_docstrings.sh<br/>Check docstring changes<br/>against target branch"]
    end
    
    subgraph "Type Checking"
        MyPy["mypy<br/>Static type checker<br/>Strict mode enabled<br/>disallow_untyped_defs"]
    end
    
    subgraph "Security Scanning"
        Bandit["bandit<br/>Security issue detection<br/>Python code scanner<br/>Config: pyproject.toml"]
        Trivy["trivy<br/>Secret detection<br/>Hardcoded credentials<br/>Always runs on PRs"]
    end
    
    Code["Python Source Code<br/>rasa/**/*.py<br/>tests/**/*.py"] --> Black
    Code --> Ruff
    Code --> DocstringLint
    Code --> MyPy
    Code --> Bandit
    Code --> Trivy
    
    Black --> FormattedCode["Formatted Code<br/>Auto-fix available"]
    Ruff --> LintReport["Lint Report<br/>Errors, Warnings"]
    DocstringLint --> DocReport["Docstring Report<br/>Changed files only"]
    MyPy --> TypeReport["Type Report<br/>Type errors"]
    Bandit --> SecurityReport["Security Report<br/>Severity: Medium-High"]
    Trivy --> SecretReport["Secret Report<br/>Blocks merge if found"]
```

**Formatting with Black:**

[pyproject.toml:5-8]() configures Black:
```toml
[tool.black]
line-length = 88
target-version = ["py38", "py39", "py310"]
exclude = "((.eggs | .git | .pytest_cache | build | dist))"
```

[Makefile:79-82]():
```makefile
formatter:
    poetry run black rasa tests
```

**Linting with Ruff:**

[pyproject.toml:85-88]() configures Ruff:
```toml
[tool.ruff]
line-length = 88
select = ["D", "E", "F", "W", "RUF"]
ignore = ["D100", "D104", "D105", "RUF001", "RUF002", "RUF003", "RUF005"]
```

Rule categories:
- **D**: Docstring conventions (pydocstyle)
- **E**: PEP 8 errors
- **F**: PyFlakes errors
- **W**: PEP 8 warnings
- **RUF**: Ruff-specific rules

[Makefile:84-93]():
```makefile
lint:
    poetry run ruff check rasa tests --ignore D
    poetry run black --check rasa tests
    make lint-docstrings

lint-docstrings:
    ./scripts/lint_python_docstrings.sh $(BRANCH)
```

**Type Checking with MyPy:**

[pyproject.toml:69-80]() configures MyPy:
```toml
[tool.mypy]
mypy_path = "./stubs"
ignore_missing_imports = true
show_error_codes = true
warn_redundant_casts = true
warn_unused_ignores = true
disallow_untyped_calls = true
disallow_incomplete_defs = true
disallow_untyped_defs = true
disallow_untyped_decorators = true
```

[Makefile:101-102]():
```makefile
types:
    poetry run mypy rasa
```

**Security Scanning with Bandit:**

[pyproject.toml:82-83]() configures Bandit:
```toml
[tool.bandit]
skips = ["B104", "B301"]
```

[Makefile:98-99]():
```makefile
lint-security:
    poetry run bandit -ll -ii -r --config pyproject.toml rasa/*
```

**Secret Detection with Trivy:**

[.github/workflows/security-scans.yml:27-73]() runs Trivy on every PR:
```yaml
- name: Run Trivy vulnerability scanner
  uses: aquasecurity/trivy-action@...
  with:
    format: 'table'
    scan-type: 'fs'
    exit-code: '1'
    scanners: 'secret'

- name: Alert on secret finding
  if: steps.trivy.outcome == 'failure'
  uses: slackapi/slack-github-action@...
  # Posts to SLACK_CODESECURITY_WEBHOOK
```

False positives can be suppressed in [trivy-secret.yaml]().

**Combined Static Checks:**

[Makefile:104]():
```makefile
static-checks: lint lint-security types
```

**Sources:** [pyproject.toml:5-88](), [Makefile:79-104](), [.github/workflows/security-scans.yml:1-132]()

---

### Pre-commit Hooks

Developers can optionally set up pre-commit hooks for automatic formatting:

[README.md:292-294]():
```bash
pip install pre-commit
pre-commit install
```

This installs a git hook that runs Black on every commit automatically.

**Sources:** [README.md:292-294]()

---

## Build Artifacts

### Python Package

**Package Structure:**

```mermaid
graph TB
    subgraph "Package Metadata"
        Name["name = 'rasa'<br/>(or 'rasa-nightly')"]
        Version["version = 'X.Y.Z'"]
        Authors["authors = ['Rasa Technologies GmbH']"]
        License["license = 'Apache-2.0'"]
    end
    
    subgraph "Package Contents"
        Code["rasa/**/*.py<br/>Source code"]
        CLI["rasa.__main__:main<br/>CLI entry point"]
        Includes["Additional files:<br/>- LICENSE.txt<br/>- README.md<br/>- default_config.yml<br/>- visualization.html<br/>- schemas/*<br/>- keys/"]
    end
    
    subgraph "Build Outputs"
        Wheel["dist/rasa-X.Y.Z-py3-none-any.whl<br/>Binary distribution"]
        SDist["dist/rasa-X.Y.Z.tar.gz<br/>Source distribution"]
    end
    
    subgraph "Publication"
        PyPI["PyPI<br/>pip install rasa"]
        GCPRegistry["GCP Artifact Registry<br/>europe-west3-python.pkg.dev"]
    end
    
    Name --> BuildCommand["poetry build"]
    Version --> BuildCommand
    Authors --> BuildCommand
    License --> BuildCommand
    Code --> BuildCommand
    CLI --> BuildCommand
    Includes --> BuildCommand
    
    BuildCommand --> Wheel
    BuildCommand --> SDist
    
    Wheel --> PyPI
    SDist --> PyPI
    Wheel --> GCPRegistry
    SDist --> GCPRegistry
```

**Package Configuration:**

[pyproject.toml:10-23]():
```toml
[tool.poetry]
name = "rasa"
version = "3.6.21"
description = "Open source machine learning framework to automate text- and voice-based conversations..."
authors = ["Rasa Technologies GmbH <hi@rasa.com>"]
maintainers = ["Tom Bocklisch <tom@rasa.com>"]
homepage = "https://rasa.com"
repository = "https://github.com/rasahq/rasa"
documentation = "https://rasa.com/docs"
license = "Apache-2.0"
```

**Included Files:**

[pyproject.toml:21]():
```toml
include = [
    "LICENSE.txt",
    "README.md",
    "rasa/shared/core/training_data/visualization.html",
    "rasa/cli/default_config.yml",
    "rasa/shared/importers/*",
    "rasa/utils/schemas/*",
    "rasa/keys"
]
```

**CLI Entry Point:**

[pyproject.toml:230-231]():
```toml
[tool.poetry.scripts]
rasa = "rasa.__main__:main"
```

This creates the `rasa` command that invokes [rasa/__main__.py]().

**Build Process:**

```bash
poetry build
# Creates:
# - dist/rasa-3.6.21-py3-none-any.whl
# - dist/rasa-3.6.21.tar.gz
```

**Telemetry Keys:**

For release builds, [scripts/write_keys_file.sh]() embeds telemetry keys:
```bash
./scripts/write_keys_file.sh
# Creates rasa/keys with:
# - RASA_TELEMETRY_WRITE_KEY
# - RASA_EXCEPTION_WRITE_KEY
```

**Sources:** [pyproject.toml:10-231]()

---

### Docker Images

**Docker Image Build System:**

```mermaid
graph TB
    subgraph "Base Layers"
        UbuntuBase["ubuntu:22.04<br/>System packages:<br/>python3.10, build-essential<br/>libpq-dev, etc."]
        
        UbuntuBase --> BasePoetry["rasa:base-poetry<br/>+ Poetry installation<br/>+ Poetry config"]
        
        BasePoetry --> BaseBuilder["rasa:base-builder<br/>+ Development dependencies<br/>+ Build tools"]
    end
    
    subgraph "Application Images"
        BaseBuilder --> Default["rasa:default<br/>+ rasa package installed<br/>+ Production dependencies<br/>ENTRYPOINT: rasa<br/>Platforms: linux/amd64, linux/arm64"]
        
        Default --> FullImage["rasa:default-full<br/>+ extras=[full]<br/>+ spacy models<br/>+ transformer models"]
    end
    
    subgraph "Specialized Images"
        Default --> SpacyEn["rasa:base-spacy-en<br/>+ en_core_web_md"]
        Default --> SpacyDe["rasa:base-spacy-de<br/>+ de_core_news_sm"]
        Default --> MitieEn["rasa:base-mitie-en<br/>+ MITIE English model"]
    end
    
    subgraph "Development Image"
        BaseBuilder --> LocalDev["rasa:localdev<br/>Alias for base-builder<br/>For local development"]
    end
```

**Build Configuration:**

Rasa uses Docker Buildx with custom bake files ([docker/docker-bake.hcl]()) for multi-platform builds.

[Makefile:234-243]():
```makefile
build-docker:
    export IMAGE_NAME=rasa && \
    docker buildx use default && \
    docker buildx bake --set default.platform=${PLATFORM} \
        -f docker/docker-bake.hcl base && \
    docker buildx bake --set default.platform=${PLATFORM} \
        -f docker/docker-bake.hcl base-poetry && \
    docker buildx bake --set default.platform=${PLATFORM} \
        -f docker/docker-bake.hcl base-builder && \
    docker buildx bake --set default.platform=${PLATFORM} \
        -f docker/docker-bake.hcl default && \
    docker tag rasa:base-builder rasa:localdev
```

**Multi-Platform Support:**

Since version 3.6.1 ([CHANGELOG.mdx:221]()), Docker images are built for:
- `linux/amd64` (x86_64)
- `linux/arm64` (ARM64/aarch64)

**Published Images:**

Release workflow publishes to:
1. **Docker Hub:**
   - `rasa/rasa:X.Y.Z`
   - `rasa/rasa:X.Y.Z-full`
   - `rasa/rasa:latest` (latest stable)

2. **GCP Artifact Registry:**
   - `europe-west3-docker.pkg.dev/rasa-releases/rasa:X.Y.Z`
   - `europe-west3-docker.pkg.dev/rasa-releases/rasa:X.Y.Z-full`

**Nightly Images:**

Nightly builds publish to dev registry:
- `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa:X.Y.Z.devYYYYMMDD`
- `europe-west3-docker.pkg.dev/rasa-ci-cd/rasa:X.Y.Z.devYYYYMMDD-full`

**Sources:** [Makefile:234-243](), [CHANGELOG.mdx:221]()

---

## Environment Variables

### CI/CD Secrets

**GitHub Actions Secrets:**

| Secret | Purpose | Workflow |
|--------|---------|----------|
| `PYPI_TOKEN` | PyPI publishing (deprecated, now uses GCP) | Release |
| `DOCKERHUB_PASSWORD` | Docker Hub push access | Release |
| `GH_RELEASE_NOTES_TOKEN` | GitHub API token for release notes | Release |
| `SLACK_BOT_TOKEN` | Slack notifications | Multiple |
| `SLACK_WEBHOOK_TOKEN` | Slack webhook for release announcements | Release |
| `SLACK_ALERTS_CHANNEL_ID` | Slack channel for CI alerts | Multiple |
| `RASA_OSS_TELEMETRY_WRITE_KEY` | Segment telemetry key | Release |
| `RASA_OSS_EXCEPTION_WRITE_KEY` | Sentry exception tracking | Release |
| `DATASET_REPOSITORY` | Private dataset repository | Model regression |
| `ML_TEST_SA_PAT` | Dataset repo access token | Model regression |
| `GKE_SA_RASA_CI_CD_GPU_RASA_CI_CD` | GCP service account key (GPU cluster) | Model regression |
| `GKE_GPU_CLUSTER_RASA_CI_CD` | GKE GPU cluster name | Model regression |
| `GKE_SA_RASA_CI_GPU_PROJECT_RASA_CI_CD` | GCP project for GPU cluster | Model regression |
| `DD_API_KEY` | Datadog API key for metrics | Model regression, Tests |
| `RASA_OSS_RELEASE_ACCOUNT_KEY` | GCP service account for artifact registry | Release |
| `POETRY_CACHE_VERSION` | Cache invalidation key | All workflows |
| `NETLIFY_AUTH_TOKEN` | Netlify authentication | Documentation |
| `NETLIFY_SITE_ID` | Netlify site ID | Documentation |
| `GH_DOCS_WRITE_KEY` | SSH key for documentation branch | Documentation |

**Workflow-Level Variables:**

[.github/workflows/continous-integration.yml:31-43]():
```yaml
env:
  BOTO_CONFIG: /dev/null
  IS_TAG_BUILD: ${{ startsWith(github.event.ref, 'refs/tags') }}
  DOCKERHUB_USERNAME: tmbo
  DEFAULT_PYTHON_VERSION: "3.10"
  WAIT_TIMEOUT_SECS: 3000
  WAIT_INTERVAL_SECS: 60
```

**Test Execution Variables:**

[Makefile:142-144]():
```makefile
OMP_NUM_THREADS=1           # Limit OpenMP threads for TensorFlow
TF_CPP_MIN_LOG_LEVEL=2      # Suppress TensorFlow C++ logs
TRANSFORMERS_OFFLINE=1       # Use cached transformer models only
```

**GPU Test Variables:**

[.github/workflows/ci-model-regression.yml:248]():
```yaml
env:
  LD_LIBRARY_PATH: "/usr/local/cuda/extras/CUPTI/lib64:/usr/local/cuda/lib64:/usr/local/nvidia/lib:/usr/local/nvidia/lib64"
  ACCELERATOR_TYPE: "GPU"
```

**Sources:** [.github/workflows/continous-integration.yml:31-43](), [Makefile:142-144](), [.github/workflows/ci-model-regression.yml:246-249]()

---

## Dependency Resolution

### Poetry Lock File Management

The [poetry.lock:1-575]() file ensures reproducible installations across all environments by pinning exact versions of all direct and transitive dependencies.

**Lock File Conflicts:**

When merging branches, `poetry.lock` conflicts are common. [README.md:257-272]() documents the resolution process:

```bash
# Install poetry-merge-lock tool
pip install poetry-merge-lock

# Automatically resolve conflicts
poetry-merge-lock

# Alternatively, regenerate from scratch
poetry lock --no-update
```

**Dependency Updates:**

[.github/workflows/dependabot-batch-updater.yml:1-19]() runs weekly:
```yaml
name: Check if dependencies can be updated
on:
  schedule:
    - cron: '0 5 * * 3'  # 05:00 on Wednesday

jobs:
  update_dependencies:
    uses: RasaHQ/dependabot-batch-updater@...
    with:
      package-manager: pip
      batch-size: 5
```

This creates PRs with batches of 5 dependency updates at a time.

**Sources:** [poetry.lock:1-575](), [README.md:257-272](), [.github/workflows/dependabot-batch-updater.yml:1-19]()

---

## Summary

The Rasa development infrastructure provides a comprehensive system for building, testing, and releasing the framework:

**Key Components:**

1. **Build System**: Poetry-based dependency management with platform-specific TensorFlow variants
2. **CI/CD Pipeline**: GitHub Actions workflows for quality checks, testing, model regression, and documentation
3. **Testing**: Categorized test suite with parallel execution, integration testing, and GPU-based model regression
4. **Release Automation**: Scripts for version management, changelog generation, and multi-platform publishing
5. **Documentation**: Docusaurus-based system with automated building and Netlify deployment
6. **Development Tools**: Black, Ruff, MyPy, Bandit, and Trivy for code quality and security

**Platform Support:**

- Python 3.8, 3.9, 3.10
- Linux (x86_64, ARM64), macOS (Intel, Apple Silicon), Windows
- Multi-platform Docker images (amd64, arm64)

**Automation:**

- Nightly builds for continuous testing
- Weekly dependency updates
- Automated release process with changelog generation
- GPU-based model regression testing
- Continuous documentation deployment

All infrastructure configuration is version-controlled and reproducible across development, CI, and production environments.

**Sources:** All files referenced throughout this document

---


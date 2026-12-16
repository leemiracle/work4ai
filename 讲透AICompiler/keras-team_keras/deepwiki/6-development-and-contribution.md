<!-- source: DeepWiki mcp.deepwiki.com · repo keras-team/keras · page 6 Development and Contribution · fetched 2026-11-17 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/actions.yml](.github/workflows/actions.yml)
- [.github/workflows/auto-assignment.yaml](.github/workflows/auto-assignment.yaml)
- [.github/workflows/labeler.yaml](.github/workflows/labeler.yaml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/scripts/auto-assignment.js](.github/workflows/scripts/auto-assignment.js)
- [.github/workflows/stale-issue-pr.yaml](.github/workflows/stale-issue-pr.yaml)
- [.github/workflows/tpu_tests.yml](.github/workflows/tpu_tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [shell/format.sh](shell/format.sh)

</details>



This section covers everything needed to contribute to Keras 3: setting up a development environment, managing dependencies, running tests, navigating the CI/CD pipelines, and following the contribution workflow from issue creation to merge.

Sub-pages:
- **6.1 Development Setup** — local and container-based environment setup
- **6.2 Dependency Management** — requirements file system and profiles
- **6.3 Testing and CI/CD** — GitHub Actions workflows and test execution
- **6.4 Contribution Guidelines** — the full PR submission process

For information about using Keras as an end-user, see page 1 (Overview). For details about the public API structure and generation, see page 2 (API Structure).
</thinking>
</old_str>
<new_str>
# Development and Contribution

This section covers everything needed to contribute to Keras 3: setting up a development environment, managing dependencies, running tests, navigating the CI/CD pipelines, and following the contribution workflow from issue creation to merge.

Sub-pages:
- **6.1 Development Setup** — local and container-based environment setup
- **6.2 Dependency Management** — requirements file system and profiles
- **6.3 Testing and CI/CD** — GitHub Actions workflows and test execution
- **6.4 Contribution Guidelines** — the full PR submission process

For information about using Keras as an end-user, see page 1 (Overview). For details about the public API structure and generation, see page 2 (API Structure).

---

## Development Workflow Overview

The Keras 3 contribution process follows a standard fork-and-pull-request model with automated quality checks at multiple stages.

**Contribution workflow (CONTRIBUTING.md → actions.yml)**

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["git clone https://github.com/USER/keras.git"]
    Setup["pip install -r requirements.txt\npre-commit install"]
    Issue["Open/Reference Issue"]
    Branch["git checkout -b feature-name"]
    Code["Edit files in keras/src/"]
    PreCommit["pre-commit run\n(api-gen, ruff format, ruff lint)"]
    LocalTest["pytest keras/src/path/to/test.py"]
    Commit["git commit -m 'message'"]
    Push["git push origin feature-name"]
    PR["Create Pull Request\n(target: master)"]
    CLA["cla/google check\n(sign CLA if needed)"]
    CI["actions.yml\nCI Tests Run"]
    Review["Code Review\n(reviewer feedback)"]
    Approve["PR Approved\nready to pull tag"]
    Merge["Team Merges PR"]

    Fork --> Clone
    Clone --> Setup
    Setup --> Issue
    Issue --> Branch
    Branch --> Code
    Code --> PreCommit
    PreCommit --> LocalTest
    LocalTest --> Commit
    Commit --> Push
    Push --> PR
    PR --> CLA
    CLA --> CI
    CI --> Review
    Review --> |"Changes requested"| Code
    Review --> Approve
    Approve --> Merge

    PreCommit -.-> |"Fails"| Code
    LocalTest -.-> |"Fails"| Code
    CI -.-> |"Fails"| Code
```

Sources: [CONTRIBUTING.md:1-65](), [.github/workflows/actions.yml:1-151]()

---

## Development Environment Setup

Keras 3 supports two primary setup methods: containerized development environments and local installations.

### Setup Methods Comparison

| Setup Method | Use Case | Requirements | Configuration |
|-------------|----------|--------------|---------------|
| **GitHub Codespace** | Cloud-based development | GitHub account | `.devcontainer/` configs |
| **VS Code Dev Container** | Local containerized environment | Docker, VS Code | `.devcontainer/` configs |
| **JetBrains Dev Container** | JetBrains IDE users | Docker, JetBrains IDE | `.devcontainer/` configs |
| **Local Environment** | Direct system installation | Python ≥3.11, git | Manual dependency installation |

Sources: [CONTRIBUTING.md:66-109]()

### Local Environment Setup Procedure

**Local environment setup sequence**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Pip as "pip"
    participant PreCommit as "pre-commit"
    participant Env as "KERAS_BACKEND / keras.json"

    Dev->>Pip: "git clone + cd keras"
    Dev->>Pip: "pip install -r requirements.txt"
    Note over Pip: "Installs: absl-py, numpy, rich, namex,\nh5py, optree, ml-dtypes, packaging"
    Dev->>Pip: "pip install -e ."
    Note over Pip: "Editable install — keras/api/ remapped\nvia pyproject.toml [tool.setuptools.package-dir]"
    Dev->>PreCommit: "pre-commit install"
    Note over PreCommit: "Registers hooks: api-gen, ruff format, ruff lint\nRuns on every git commit"
    Dev->>Env: "export KERAS_BACKEND=jax (or tensorflow/torch)"
    Note over Env: "Or write to ~/.keras/keras.json"
```

The minimum Python version is defined in [pyproject.toml:12]() as `requires-python = ">=3.11"`. The `[tool.setuptools.package-dir]` entry in [pyproject.toml:46-49]() remaps `keras/api/` to the package root, so editable installs (`pip install -e .`) serve the generated API layer.

Sources: [CONTRIBUTING.md:79-109](), [pyproject.toml:1-49]()

### Core Dependencies

Dependencies are specified in [pyproject.toml:27-36]():

| Dependency | Purpose |
|-----------|---------|
| `absl-py` | Command-line flags and logging |
| `numpy` | Array operations foundation |
| `rich` | Terminal formatting and progress bars |
| `namex` | API generation (introspects `keras/src/`) |
| `h5py` | HDF5 file format support (model saving) |
| `optree` | Tree structure utilities |
| `ml-dtypes` | Machine learning data types |
| `packaging` | Version string parsing |

Sources: [pyproject.toml:27-36]()

---

## Pre-commit Hooks and Code Quality

Keras 3 enforces code quality through automated pre-commit hooks that run on every `git commit`.

**Pre-commit hook pipeline**

```mermaid
graph LR
    Commit["git commit -m 'message'"]
    PreCommit["pre-commit run"]
    APIGen["api-gen hook\napi_gen.py build()"]
    Format["format hook\nshell/format.sh"]
    Lint["lint hook\n(ruff lint)"]

    TempBuild["tmp_build_dir/"]
    Namex["namex.generate_api_files()"]
    APIDir["keras/api/"]

    Ruff["Ruff\n(pyproject.toml [tool.ruff])"]

    Success["Commit succeeds"]
    Failure["Commit blocked\ngit add . then retry"]

    Commit --> PreCommit
    PreCommit --> APIGen
    PreCommit --> Format
    PreCommit --> Lint

    APIGen --> TempBuild
    TempBuild --> Namex
    Namex --> APIDir

    Format --> Ruff

    APIGen -.-> |"Pass"| Success
    Format -.-> |"Pass"| Success
    Lint -.-> |"Pass"| Success

    APIGen -.-> |"Fail"| Failure
    Format -.-> |"Fail"| Failure
    Lint -.-> |"Fail"| Failure
```

Sources: [CONTRIBUTING.md:110-137](), [shell/format.sh:1-14]()

### Installing Pre-commit Hooks

Pre-commit hooks are installed once per repository clone:

```
pre-commit install
```

After installation, three operations run automatically on each commit:

1. **Public API Generation** — Regenerates `keras/api/` from `keras/src/` via `api_gen.py`
2. **Code Formatting** — Applies Ruff formatting rules (configured in `[tool.ruff]` section of `pyproject.toml`)
3. **Code Linting** — Validates code style compliance

Sources: [CONTRIBUTING.md:112-129]()

### Manual Pre-commit Execution

To run all hooks manually without committing:

```
pre-commit run --all-files
```

The [shell/format.sh:13]() script skips API generation when running formatting in isolation:

```
SKIP=api-gen pre-commit run --all-files
```

Sources: [CONTRIBUTING.md:131-137](), [shell/format.sh:1-14]()

### Ruff Configuration

Ruff is configured in [pyproject.toml:51-75](). Key settings:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `line-length` | `80` | Maximum line length |
| `exclude` | `keras/src/namex` | Skip generated/vendored code |
| `select` | `E, F, I` | pycodestyle errors, Pyflakes, isort |
| `ignore` | `E722, E741, E731` | Allow bare `except`, ambiguous names, lambda assigns |

Per-file overrides in [pyproject.toml:67-71]():

| Pattern | Ignored Rules |
|---------|--------------|
| `**/__init__.py` | E501 (long lines), F401 (unused imports) |
| `**/random.py` | F401 (unused imports) |
| `examples/*`, `guides/*` | All isort, pycodestyle, Pyflakes rules |

Sources: [pyproject.toml:51-75](), [CONTRIBUTING.md:138]()

---

## Testing Infrastructure

Keras 3 uses `pytest` as its testing framework with coverage across all backends.

**pytest invocation patterns**

```mermaid
graph TB
    PytestCmd["pytest"]

    SingleFile["pytest keras/src/losses/losses_test.py"]
    SingleClass["pytest keras/src/losses/losses_test.py::MeanSquaredErrorTest"]
    SingleMethod["pytest keras/src/losses/losses_test.py::MeanSquaredErrorTest::test_sample_weighted"]

    AllTests["pytest keras"]
    SkipApps["SKIP_APPLICATIONS_TESTS=True pytest keras"]
    Backend["KERAS_BACKEND=jax SKIP_APPLICATIONS_TESTS=True pytest keras"]

    PytestCmd --> SingleFile
    PytestCmd --> SingleClass
    PytestCmd --> SingleMethod
    PytestCmd --> AllTests
    PytestCmd --> SkipApps
    PytestCmd --> Backend
```

Sources: [CONTRIBUTING.md:172-221]()

### Test Organization

Test files follow the `*_test.py` naming pattern and are located alongside source files:

```
keras/src/
├── losses/
│   ├── losses.py
│   └── losses_test.py
├── layers/
│   ├── core/
│   │   ├── dense.py
│   │   └── dense_test.py
├── ops/
│   ├── numpy.py
│   ├── numpy_test.py
│   ├── nn.py
│   └── nn_test.py
├── export/
│   ├── onnx.py
│   ├── onnx_test.py
│   ├── saved_model.py
│   └── saved_model_test.py
```

Sources: [CONTRIBUTING.md:172-221]()

### Pytest Configuration

Configuration in [pyproject.toml:77-92]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `filterwarnings` | `error` + ignores | Treat warnings as errors except known-safe types |
| `addopts` | `-vv` | Verbose output |
| `norecursedirs` | `build` | Skip `build/` directories |

Sources: [pyproject.toml:77-92]()

### Coverage Configuration

Coverage settings defined in [pyproject.toml:94-111](). Branch coverage is enabled. The following are excluded from coverage reports:

- Lines annotated `pragma: no cover`
- `@abstract` methods
- `raise NotImplementedError` lines
- `*/*_test.py` files
- `keras/src/legacy/*` files

Sources: [pyproject.toml:94-111]()

---

## CI/CD Pipeline Architecture

Keras 3 maintains four GitHub Actions workflows for CI and deployment.

**GitHub Actions workflow overview**

```mermaid
graph TB
    subgraph Triggers["Trigger Events"]
        Push["push: master"]
        PREvent["pull_request"]
        ReleaseEvent["release: created"]
        Schedule["schedule: 0 3 * * *"]
        ManualDispatch["workflow_dispatch"]
        Unlabeled["pull_request unlabeled\n(kokoro:force-run)"]
        BranchProtection["branch_protection_rule"]
    end

    subgraph Workflows["Workflow Files (.github/workflows/)"]
        Actions["actions.yml\n(PR/push testing)"]
        Nightly["nightly.yml\n(scheduled + PyPI)"]
        TPU["tpu_tests.yml\n(TPU hardware)"]
        Scorecard["scorecard.yml\n(OSSF security)"]
    end

    subgraph Outcomes["Outcomes"]
        CodeCov["Codecov\ncoverage reports"]
        OSSF["OSSF Scorecard\nbadge + SARIF"]
        PyPI["keras-nightly\non PyPI"]
    end

    Push --> Actions
    PREvent --> Actions
    ReleaseEvent --> Actions
    Push --> Scorecard
    BranchProtection --> Scorecard
    Schedule --> Nightly
    ManualDispatch --> Nightly
    Push --> TPU
    ReleaseEvent --> TPU
    Unlabeled --> TPU

    Actions --> CodeCov
    Nightly --> PyPI
    Scorecard --> OSSF
```

Sources: [.github/workflows/actions.yml:1-151](), [.github/workflows/nightly.yml:1-112](), [.github/workflows/tpu_tests.yml:1-49](), [.github/workflows/scorecard.yml:1-62]()

### Main CI Workflow (`actions.yml`)

The [.github/workflows/actions.yml]() workflow runs on every push and pull request to `master`.

#### Test Matrix Configuration

Defined in [.github/workflows/actions.yml:18-28]():

| Dimension | Values |
|-----------|--------|
| `python-version` | `3.11` |
| `backend` | `tensorflow`, `jax`, `torch`, `numpy`, `openvino` |
| `nnx_enabled` | `false` (default), `true` (JAX only extra job) |

The matrix generates one CI job per backend, plus an additional JAX job with `nnx_enabled: true` that installs `flax>=0.11.1` and sets `KERAS_NNX_ENABLED=true`.

Sources: [.github/workflows/actions.yml:18-28]()

#### Test Execution Flow (`actions.yml` `build` job)

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions Runner"
    participant Filter as "dorny/paths-filter"
    participant Deps as "pip"
    participant Int as "integration_tests/"
    participant Unit as "pytest keras/"
    participant Cov as "codecov/codecov-action"

    GH->>Filter: "Check keras/src/applications changes"
    GH->>Deps: "pip install -r requirements.txt"
    Note over Deps: "Conditional: pip install flax>=0.11.1\nif nnx_enabled==true"
    Deps->>Deps: "pip install -e ."

    alt "backend != numpy && !nnx_enabled"
        GH->>Int: "integration_tests/import_test.py"
        GH->>Int: "integration_tests/numerical_test.py"
    end
    alt "backend == jax && !nnx_enabled"
        GH->>Int: "integration_tests/jax_custom_fit_test.py"
    end
    alt "nnx_enabled == true"
        GH->>Int: "KERAS_NNX_ENABLED=true basic_full_flow.py"
    end
    alt "backend == tensorflow"
        GH->>Int: "tf_distribute_training_test.py"
        GH->>Int: "tf_custom_fit_test.py"
    end
    alt "backend == torch"
        GH->>Int: "torch_workflow_test.py"
        GH->>Int: "torch_custom_fit_test.py"
    end
    alt "applications changed && !nnx_enabled"
        GH->>Unit: "pytest keras/src/applications --cov"
        Unit->>Cov: "apps-coverage.xml"
    end
    alt "!nnx_enabled"
        alt "backend == openvino"
            GH->>Unit: "pytest keras ... $IGNORE_ARGS\n(from openvino/excluded_tests.txt)"
        else
            GH->>Unit: "pytest keras --ignore keras/src/applications"
        end
        Unit->>Cov: "core-coverage.xml"
    end
```

Sources: [.github/workflows/actions.yml:33-125]()

#### OpenVINO Backend Exclusions

The OpenVINO backend maintains a list of test files that are skipped during CI because those operations are not yet implemented. The exclusion list is read by the CI workflow at [.github/workflows/actions.yml:108-114]():

```
IGNORE_FILE="keras/src/backend/openvino/excluded_tests.txt"
IGNORE_ARGS=$(awk '{print "--ignore=" $0}' "$IGNORE_FILE")
pytest keras --ignore keras/src/applications $IGNORE_ARGS
```

Sources: [.github/workflows/actions.yml:108-114]()

#### Format Check Job

A separate `format` job in [.github/workflows/actions.yml:126-151]() runs independently from the test matrix. It installs dependencies and runs `pre-commit run --all-files --hook-stage manual` to verify that all formatting and linting rules pass.

Sources: [.github/workflows/actions.yml:126-151]()

### Nightly Build Workflow (`nightly.yml`)

The [.github/workflows/nightly.yml]() workflow publishes nightly builds to PyPI on a daily schedule.

#### Nightly Schedule

Defined at [.github/workflows/nightly.yml:3-6]():

- `schedule: cron: "0 3 * * *"` — runs at 3 AM UTC daily
- `workflow_dispatch` — can also be triggered manually

#### Test Matrix for Nightly

Defined in [.github/workflows/nightly.yml:14-17]():

| Job | Python Version | Backends |
|-----|---------------|----------|
| `build` | `3.11` | `tensorflow`, `jax`, `torch`, `numpy` |

Note: OpenVINO is not included in the nightly matrix.

#### PyPI Publication

The `nightly` job runs after `build` and `format` succeed (`needs: [build, format]`), as defined at [.github/workflows/nightly.yml:87-111]():

- Builds the wheel with `python pip_build.py --nightly`
- Publishes to PyPI using `pypa/gh-action-pypi-publish` with the `PYPI_NIGHTLY_API_TOKEN` secret

Sources: [.github/workflows/nightly.yml:1-112]()

### TPU Testing Workflow (`tpu_tests.yml`)

The [.github/workflows/tpu_tests.yml]() workflow runs tests on physical TPU hardware.

#### TPU Test Triggers

Defined at [.github/workflows/tpu_tests.yml:19-23]():

```
if: |
  github.event_name == 'push' ||
  github.event_name == 'release' ||
  (github.event_name == 'pull_request' && github.event.action == 'unlabeled' && github.event.label.name == 'kokoro:force-run')
```

TPU tests run on:
- Every push to `master`
- Release creation
- PRs when the `kokoro:force-run` label is **removed** (`unlabeled` action)

#### TPU Container Configuration

Defined at [.github/workflows/tpu_tests.yml:28-38]():

| Property | Value |
|----------|-------|
| `runs-on` | `linux-x86-ct6e-44-1tpu` |
| `container.image` | `python:3.11-slim` |
| `container.options` | `--privileged --network host` |

Dependencies are installed from `requirements-jax-tpu.txt` ([.github/workflows/tpu_tests.yml:39]()). The workflow verifies TPU access with:

```
python3 -c "import jax; assert jax.default_backend() == 'tpu'"
```

Sources: [.github/workflows/tpu_tests.yml:1-49]()

### Security Scanning Workflow (`scorecard.yml`)

The [.github/workflows/scorecard.yml]() workflow performs OSSF Scorecard security analysis. It triggers on:
- Pushes to `master`
- Weekly schedule (`cron: '42 8 * * 2'`)
- `branch_protection_rule` events

Results are published to the OpenSSF REST API and uploaded to GitHub's code scanning dashboard as a SARIF file ([.github/workflows/scorecard.yml:32-61]()).

Sources: [.github/workflows/scorecard.yml:1-62]()

---

## Contribution Process

Keras 3 follows a structured fork-and-pull-request contribution workflow.

### Contribution Types

Accepted contribution types ([CONTRIBUTING.md:3]()):
- Code changes and bug fixes
- Documentation improvements
- Docstring refinements
- Code examples

Open contribution items are tracked in the project's issue tracker.

Sources: [CONTRIBUTING.md:1-7]()

### Step-by-Step Contribution Flow

| Step | Action | Notes |
|------|--------|-------|
| 1 | Open or reference an issue | Skip for minor bug/doc fixes |
| 2 | Fork and clone the repository | Target: `keras-team/keras` |
| 3 | Set up dev environment | `pip install -r requirements.txt && pre-commit install` |
| 4 | Make changes in `keras/src/` | Run tests locally with `pytest` |
| 5 | Create a pull request to `master` | Include issue reference |
| 6 | Sign the CLA | `cla/google` check runs automatically |
| 7 | Address code review feedback | Multiple rounds may be needed |
| 8 | Await `ready to pull` tag | Team member performs the merge |

Sources: [CONTRIBUTING.md:10-65]()

#### CLA Requirement

The `cla/google` check runs automatically on every PR. If the Contributor License Agreement has not been signed, the check fails with instructions on how to complete it ([CONTRIBUTING.md:34-41]()).

#### Merge Process

Once a reviewer approves and the `ready to pull` tag is applied, a team member merges the PR. Contributors do not self-merge ([CONTRIBUTING.md:56-61]()).

---

## Docstring Style Guide

Docstring style is not enforced automatically and must be checked manually.

### Class Docstrings

From [CONTRIBUTING.md:146-158](), class docstrings may contain:

| Section | Required | Notes |
|---------|----------|-------|
| One-line description | Yes | |
| Detailed paragraphs | No | |
| `Examples` | No | |
| `Args` | Yes (if any) | Documents `__init__()` parameters |
| `Call arguments` | Layers only | Documents `Layer.call()` parameters |
| `Returns` | Layers only | Documents `Layer.call()` return values |
| `Raises` | No | |

Example: `MultiHeadAttention` at [keras/src/layers/attention/multi_head_attention.py:20]()

### Function Docstrings

From [CONTRIBUTING.md:160-170](), function docstrings may contain:

| Section | Required | Notes |
|---------|----------|-------|
| One-line description | Yes | |
| Detailed paragraphs | No | |
| `Examples` | No | |
| `Args` | Yes (if any) | |
| `Returns` | Yes (if any) | |
| `Raises` | No | |

Example: `text_dataset_from_directory` at [keras/src/utils/text_dataset_utils.py:27]()

Sources: [CONTRIBUTING.md:140-170]()

---

## Automated Issue Management

Keras uses GitHub Actions workflows to manage issue triage automatically.

### Auto-assignment (`auto-assignment.yaml`)

The [.github/workflows/auto-assignment.yaml]() workflow triggers on new issue creation and assigns issues to team members using a round-robin algorithm in [.github/workflows/scripts/auto-assignment.js:45-47]():

```
selection = issueNumber % noOfAssignees
assigneeForIssue = assigneesList[selection]
```

PRs have an empty assignee list and are not auto-assigned.

Sources: [.github/workflows/auto-assignment.yaml:1-21](), [.github/workflows/scripts/auto-assignment.js:26-60]()

### Stale Issue Management (`stale-issue-pr.yaml`)

The [.github/workflows/stale-issue-pr.yaml]() workflow runs daily and closes inactive issues using two policies:

| Policy | Trigger Labels | Days to Stale | Days to Close | Close Reason |
|--------|---------------|--------------|--------------|-------------|
| Awaiting Response | `stat:awaiting response from contributor` | 14 | 14 | `completed` |
| Contribution Issues | `stat:contributions welcome`, `good first issue` | 180 | 365 | `not_planned` |

Sources: [.github/workflows/stale-issue-pr.yaml:1-56]()

### Automatic Labeling (`labeler.yaml`)

The [.github/workflows/labeler.yaml]() workflow triggers on issue and PR creation/edits and applies labels based on content matching (e.g., detecting "Gemma" keyword).

Sources: [.github/workflows/labeler.yaml:1-42]()

---

## Additional Testing Notes

### Environment Variables for Test Control

| Variable | Purpose | Example |
|----------|---------|---------|
| `SKIP_APPLICATIONS_TESTS` | Skip application tests to reduce runtime | `SKIP_APPLICATIONS_TESTS=True pytest keras` |
| `KERAS_BACKEND` | Select backend for testing | `KERAS_BACKEND=jax pytest keras` |
| `KERAS_NNX_ENABLED` | Enable NNX testing (JAX) | `KERAS_NNX_ENABLED=true pytest keras` |

**Sources:** [CONTRIBUTING.md:208-221](), [.github/workflows/actions.yml:89-94]()

### Backend-Specific Test Considerations

Export tests in [keras/src/export/onnx_test.py:73-85]() and [keras/src/export/saved_model_test.py:51-65]() skip execution on certain backends or GPU configurations:

- ONNX export only supports TensorFlow, JAX, and PyTorch backends
- Some tests skip on GPU to avoid core dumps in CI
- PyTorch backend has NumPy 2.0 incompatibility issues

**Sources:** [keras/src/export/onnx_test.py:73-89](), [keras/src/export/saved_model_test.py:51-65]()

### Test Coverage Reporting

Coverage reports are uploaded to Codecov with environment-specific flags at [.github/workflows/actions.yml:116-124]():

```yaml
- name: Codecov keras
  uses: codecov/codecov-action@v5
  with:
    env_vars: PYTHON,KERAS_HOME,KERAS_NNX_ENABLED
    flags: keras,keras-${{ matrix.backend }}${{ matrix.nnx_enabled == 'true' && '-nnx' || '' }}
    files: core-coverage.xml
    token: ${{ secrets.CODECOV_TOKEN }}
    fail_ci_if_error: false
```

Separate coverage uploads for applications tests at [.github/workflows/actions.yml:70-78]().

**Sources:** [.github/workflows/actions.yml:70-78](), [.github/workflows/actions.yml:116-124]()

---


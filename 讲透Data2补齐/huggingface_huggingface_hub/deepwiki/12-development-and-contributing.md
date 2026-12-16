<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · page 12 Development and Contributing · fetched 2026-11-22 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-quality.yml](.github/workflows/python-quality.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/huggingface_hub/README.md](src/huggingface_hub/README.md)

</details>



This page provides an overview for contributors to the `huggingface_hub` library, covering environment setup, code quality, testing, and contribution guidelines. Detailed information on specific aspects is available in linked child pages.

## Purpose and Scope

This page documents the development infrastructure, contribution workflows, and release processes for the `huggingface_hub` library. It covers development environment setup, code quality tools, testing infrastructure, CI/CD workflows, and the release pipeline. For information about specific API usage or features, see the relevant component pages in this wiki.

---

## Development Environment Setup

### Repository Structure

The `huggingface_hub` repository follows a standard Python package structure:

| Directory/File | Purpose |
|----------------|---------|
| `src/huggingface_hub/` | Main library source code |
| `tests/` | Test suite using pytest |
| `utils/` | Development utilities and code generation scripts |
| `docs/` | Documentation source files |
| `.github/workflows/` | CI/CD workflow definitions |
| `setup.py` | Package configuration and dependencies |

### Local Development Setup

**Step 1: Fork and Clone**

```bash
git clone git@github.com:<your-handle>/huggingface_hub.git
cd huggingface_hub
git remote add upstream https://github.com/huggingface/huggingface_hub.git
```

**Step 2: Create Virtual Environment**

The project supports Python 3.10-3.15 [setup.py:130-134](). Use `uv` or standard virtual environments:

```bash
# Using uv (recommended)
pip install --upgrade uv
uv venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate      # Windows

# Install in editable mode with dev dependencies
uv pip install -e ".[dev]"
```

**Step 3: Verify Installation**

```bash
# Check library is importable
python -c "import huggingface_hub; print(huggingface_hub.__version__)"

# Verify CLI is available
hf --version
```

Sources: [CONTRIBUTING.md:129-144](), [setup.py:1-140](), [.github/workflows/python-tests.yml:75-80]()

---

## Package Dependencies

### Core Dependencies

The library has minimal runtime dependencies defined in `install_requires`:

```python
install_requires = [
    "click>=8.4.2,<9.0.0",
    "filelock>=3.10.0",
    "fsspec>=2023.5.0",
    "hf-xet>=1.6.0,<2.0.0",  # Platform-specific
    "httpx2>=2.0.0, <3",
    "packaging>=20.9",
    "pyyaml>=5.1",
    "tomli>=1.1.0; python_version<'3.11'",
    "tqdm>=4.42.1",
    "typing-extensions>=4.1.0",
]
```

### Development Extras

| Extra | Purpose | Key Packages |
|-------|---------|--------------|
| `testing` | Test infrastructure | `pytest>=8.4.2`, `pytest-cov`, `pytest-xdist`, `pytest-vcr`, `pytest-asyncio`, `pytest-rerunfailures>=16.2` |
| `quality` | Code quality tools | `ruff>=0.9.0`, `mypy==1.15.0`, `libcst>=1.4.0`, `ty` |
| `typing` | Type stubs | `typing-extensions>=4.8.0`, `types-PyYAML`, `types-tqdm`, `types-urllib3` |
| `oauth` | OAuth integration | `authlib>=1.8.0`, `fastapi`, `itsdangerous` |
| `torch` | PyTorch integration | `torch`, `safetensors[torch]` |
| `fastai` | FastAI integration | `fastai>=2.4`, `toml` |
| `mcp` | Model Context Protocol | `mcp>=1.9.4, <2.0.0` |
| `gradio` | Webhooks testing | `gradio>=5.0.0`, `requests` |
| `dev` | All development tools | Combines `testing`, `quality`, `typing` |

Sources: [setup.py:17-98]()

---

## Code Quality Infrastructure

### Quality Tools Overview

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Formatting & Linting"
        Ruff["ruff"]
        RuffFormat["ruff format"]
        RuffCheck["ruff check"]
    end
    
    subgraph "Type Checking"
        Mypy["mypy"]
        Ty["ty"]
    end
    
    subgraph "Custom Scripts"
        CheckInference["check_inference_input_params.py"]
        CheckImports["check_static_imports.py"]
        CheckAll["check_all_variable.py"]
        GenAsync["generate_async_inference_client.py"]
        GenCLI["generate_cli_reference.py"]
        GenTypes["generate_inference_types.py"]
        CheckTask["check_task_parameters.py"]
    end
    
    subgraph "Makefile Targets"
        MakeStyle["make style"]
        MakeQuality["make quality"]
    end
    
    Developer --> MakeStyle
    Developer --> MakeQuality
    
    MakeStyle --> RuffFormat
    MakeStyle --> RuffCheck
    MakeStyle --> CheckImports
    MakeStyle --> CheckAll
    MakeStyle --> GenAsync
    MakeStyle --> GenCLI
    
    MakeQuality --> RuffCheck
    MakeQuality --> RuffFormat
    MakeQuality --> CheckInference
    MakeQuality --> CheckImports
    MakeQuality --> CheckAll
    MakeQuality --> GenAsync
    MakeQuality --> GenCLI
    MakeQuality --> Ty
    MakeQuality --> Mypy
```

### Makefile Targets

The repository provides convenient `make` targets for code quality:

```bash
# Apply automatic formatting and fixes
make style

# Check code quality without modifications
make quality

# Check/update inference types
make inference_check
make inference_update

# Run tests
make test
```

**`make style` performs:**
- Format code with `ruff format` [Makefile:19]()
- Auto-fix linting issues with `ruff check --fix` [Makefile:20]()
- Update static imports with `--update` flag [Makefile:21]()
- Regenerate `__all__` variables [Makefile:22]()
- Regenerate `AsyncInferenceClient` [Makefile:23]()
- Update CLI reference documentation [Makefile:24]()

**`make quality` performs:**
- Check code formatting (no changes) [Makefile:9]()
- Check linting issues (no changes) [Makefile:8]()
- Validate inference input parameters [Makefile:10]()
- Verify static imports [Makefile:11]()
- Verify `__all__` variables [Makefile:12]()
- Verify async client is up-to-date [Makefile:13]()
- Verify CLI reference is up-to-date [Makefile:14]()
- Type check with `ty` [Makefile:16]()

Sources: [Makefile:1-40](), [.github/workflows/python-quality.yml:42-54]()

### Pre-commit Hooks

Optional pre-commit hooks apply style checks automatically:

```bash
pip install pre-commit
pre-commit install

# Temporarily disable for a commit
git commit -n
```

Sources: [.pre-commit-config.yaml:1-18]()

---

## Testing Infrastructure

For detailed information on the testing infrastructure, including `pytest` layout, fixtures, VCR cassettes, and CI test matrices, see [Testing Infrastructure](#12.1).

### Test Organization

```mermaid
graph LR
    subgraph "Test Categories"
        Api["api"]
        Transfer["transfer"]
        Inference["inference"]
        Xet["xet"]
        NoXet["no_xet"]
        Production["production"]
        Deprecated["deprecated"]
        GitLFS["git_lfs"]
    end
    
    subgraph "Test Execution"
        PyTest["pytest"]
        Coverage["--cov"]
        VCR["--vcr-record=none"]
        Xdist["-n 4 (parallel)"]
        Reruns["--reruns 3 --reruns-delay 2"]
    end
    
    Api --> PyTest
    Transfer --> PyTest
    Inference --> PyTest
    Xet --> PyTest
    NoXet --> PyTest
    Production --> PyTest
    Deprecated --> PyTest
    GitLFS --> PyTest
    
    PyTest --> Coverage
    PyTest --> VCR
    PyTest --> Xdist
    PyTest --> Reruns
```

### Running Tests Locally

**Run all tests:**
```bash
pytest ./tests
```

**Run specific test file:**
```bash
pytest ./tests/test_repository.py
```

**Run tests matching pattern:**
```bash
pytest ./tests -m api
pytest ./tests -k "test_inference"
```

**Run with coverage:**
```bash
pytest --cov=./huggingface_hub --cov-report=xml:coverage.xml ./tests
```

### Test Configuration

Tests use several `pytest` plugins and custom markers:

| Plugin/Marker | Purpose | Configuration |
|---------------|---------|---------------|
| `pytest-cov` | Code coverage | Reports to `coverage.xml` |
| `pytest-xdist` | Parallel execution | `-n 4` for 4 workers |
| `pytest-vcr` | HTTP mocking | `--vcr-record=none` in CI |
| `pytest-asyncio` | Async test support | For `AsyncInferenceClient` |
| `pytest-rerunfailures` | Retry flaky tests | `--reruns 3 --reruns-delay 2` |
| `pytest-env` | Environment variables | Test-specific env vars |
| `pytest-mock` | Mocking utilities | Mock external dependencies |
| `api` | Tests not depending on Xet | Default marker |
| `transfer` | Upload/download tests | Runs with/without `hf_xet` |
| `inference` | Inference client tests | |
| `xet` | Requires `hf_xet` | Implies `transfer` |
| `no_xet` | Must run without `hf_xet` | Implies `transfer` |
| `production` | Runs against production Hub | |
| `deprecated` | Expects `FutureWarning` | |
| `git_lfs` | Requires `git-lfs` | Enabled by `RUN_GIT_LFS_TESTS` env var |

Sources: [.github/workflows/python-tests.yml:120-143](), [setup.py:54-74](), [pyproject.toml:34-57]()

---

## Continuous Integration and Release Process

For a detailed overview of CI/CD workflows, GitHub Actions, release processes, and related tooling, see [CI/CD and Release Process](#12.2).

### CI/CD Workflows Overview

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PullRequest["Pull Request"]
        Tag["Tag push (v*)"]
        TagRC["Tag push (v*rc*)"]
        Schedule["Scheduled (daily)"]
    end
    
    subgraph "Test Workflows"
        PyTestUbuntu["python-tests.yml<br/>Ubuntu"]
        PyTestWin["python-tests.yml<br/>Windows"]
        PyQuality["python-quality.yml"]
    end
    
    subgraph "Automation Workflows"
        UpdateTypes["update-inference-types.yaml"]
        StyleBot["style-bot.yml"]
    end
    
    subgraph "Release Workflows"
        PyRelease["python-release.yml"]
        PyReleaseHF["python-release-hf.yml"]
        CondaRelease["release-conda.yml"]
        PreRelease["python-prerelease.yml"]
    end
    
    subgraph "Security & Quality"
        Trufflehog["trufflehog.yml"]
        CheckInstallers["check-installers.yml"]
    end
    
    PushMain --> PyTestUbuntu
    PushMain --> PyTestWin
    PushMain --> PyQuality
    PushMain --> Trufflehog
    
    PullRequest --> PyTestUbuntu
    PullRequest --> PyTestWin
    PullRequest --> PyQuality
    
    Tag --> PyRelease
    Tag --> PyReleaseHF
    Tag --> CondaRelease
    
    TagRC --> PreRelease
    
    Schedule --> UpdateTypes
```

### Python Tests Workflow

The main testing workflow runs on both Ubuntu and Windows with multiple Python versions and test categories:

**Matrix Strategy:**

| Python Version | Test Categories |
|----------------|-----------------|
| 3.10, 3.15 | "api", "transfer (hf_xet)", "transfer (no hf_xet)", "inference" |
| 3.10 | "Python 3.10, torch_1.11" |
| 3.12 | "torch_latest" |
| 3.13 | "gradio" |

**Test execution by category:**

```bash
# api | inference
eval "$PYTEST ../tests -m ${{ matrix.test_name }} -n 4"

# transfer (hf_xet)
eval "$PYTEST ../tests -m transfer -n 4"

# transfer (no hf_xet)
eval "$PYTEST ../tests -m 'transfer and not xet' -n 4"

# gradio
eval "$PYTEST ../tests/test_webhooks_server.py"

# Python 3.10, torch_1.11 | torch_latest
eval "$PYTEST ../tests/test_hub_mixin*"
eval "$PYTEST ../tests/test_serialization.py"
```

**Environment Variables:**

| Variable | Purpose | Platform |
|----------|---------|----------|
| `UV_HTTP_TIMEOUT` | Max time to install deps (600s) | Both |
| `DISABLE_SYMLINKS_IN_WINDOWS_TESTS` | Skip symlink tests | Windows |
| `GIT_CLONE_PROTECTION_ACTIVE` | Workaround for LFS issue | Windows |

Sources: [.github/workflows/python-tests.yml:1-202]()

### Quality Checks Workflow

Runs on every push and PR to verify code quality:

```mermaid
graph TB
    Start["python-quality.yml"]
    
    Setup["Setup Python 3.10<br/>Install dev dependencies"]
    
    RuffLint["ruff check tests src"]
    RuffFormat["ruff format --check tests src"]
    
    subgraph "Custom Validation Scripts"
        CheckInference["check_inference_input_params.py"]
        CheckImports["check_static_imports.py"]
        CheckAll["check_all_variable.py"]
        GenAsync["generate_async_inference_client.py"]
        GenCLI["generate_cli_reference.py"]
        GenTypes["generate_inference_types.py"]
        CheckTask["check_task_parameters.py"]
    end
    
    TyCheck["ty check src"]
    MypyInit["mypy __init__.py<br/>--follow-imports=silent"]
    MypyFull["mypy src"]
    
    Start --> Setup
    Setup --> RuffLint
    RuffLint --> RuffFormat
    RuffFormat --> CheckInference
    CheckInference --> CheckImports
    CheckImports --> CheckAll
    CheckAll --> GenAsync
    GenAsync --> GenCLI
    GenCLI --> GenTypes
    GenTypes --> CheckTask
    CheckTask --> TyCheck
    TyCheck --> MypyInit
    MypyInit --> MypyFull
```

The workflow ensures:
- Code follows `ruff` formatting standards
- No linting violations
- Inference parameters are consistent
- Static imports are properly managed
- `__all__` variables are complete
- `AsyncInferenceClient` is auto-generated correctly
- CLI reference documentation is up-to-date
- Inference types are current
- Task parameters are consistent
- Type annotations pass `ty` checking
- Type annotations pass `mypy` checking

Sources: [.github/workflows/python-quality.yml:1-57]()

---

## Documentation and Translations

For details on the documentation structure, build process, translation workflow, and generated CLI reference, see [Documentation and Translations](#12.3).

### Documentation Generation

```mermaid
graph TB
    subgraph "Documentation Source"
        DocsSource["docs/source/en/"]
        TOC["_toctree.yml"]
        MDFiles["*.md files"]
    end
    
    subgraph "Build Tools"
        DocBuilder["hf-doc-builder"]
        Watchdog["watchdog<br/>(live reload)"]
    end
    
    subgraph "Commands"
        Build["doc-builder build<br/>huggingface_hub<br/>docs/source/en/<br/>--build_dir ~/tmp/test-build"]
        Preview["doc-builder preview<br/>huggingface_hub<br/>docs/source/en/"]
    end
    
    subgraph "Output"
        MDX["MDX files"]
        LocalServer["http://localhost:5173"]
    end
    
    DocsSource --> Build
    TOC --> Build
    MDFiles --> Build
    
    DocBuilder --> Build
    DocBuilder --> Preview
    Watchdog --> Preview
    
    Build --> MDX
    Preview --> LocalServer
```

### Building Documentation Locally

**Installation:**

```bash
pip install -e .
pip install git+https://github.com/huggingface/doc-builder@main
pip install watchdog
```

**Build static documentation:**

```bash
doc-builder build huggingface_hub docs/source/en/ --build_dir ~/tmp/test-build
```

This generates MDX files in the build directory.

**Preview with live reload:**

```bash
doc-builder preview huggingface_hub docs/source/en/
```

Access at http://localhost:5173

**Note:** When adding new files, you must:
1. Create the `.md` file in `docs/source/en/`
2. Add it to `_toctree.yml`
3. Restart the preview command

### Documentation Standards

The documentation follows Google-style docstrings:

**Argument documentation:**
```python
Args:
    repo_id (`str`):
        The repository ID in the format `namespace/repo_name`.
    revision (`str`, *optional*):
        The git revision to fetch. Can be a branch, tag, or commit hash.
    token (`str`, *optional*, defaults to `None`):
        Authentication token. If `None`, uses cached token.
```

**Return documentation:**
```python
Returns:
    `List[RepoFile]`: A list of repository files with metadata.
```

**Example documentation:**
```python
Example:

```python
>>> from huggingface_hub import HfApi
>>> api = HfApi()
>>> files = api.list_repo_files("bert-base-uncased")
>>> print(files[0])
'README.md'
```
```

**Linking to code:**
- Classes: `` [`HfApi`] ``
- Methods: `` [`HfApi.create_repo`] ``
- Functions: `` [`snapshot_download`] ``
- Remove path: `` [`~utils.ModelOutput`] `` → displays as `ModelOutput`

**Images:**

Store images in [huggingface/documentation-images](https://huggingface.co/datasets/huggingface/documentation-images) dataset and reference by URL to avoid repository bloat.

Sources: [docs/README.md:1-274](), [CONTRIBUTING.md:239-243]()

---

## Migration and Deprecations

For information on migration guides between major versions, deprecation helpers, and policy, see [Migration and Deprecations](#12.4).

---

## Contributing Guidelines

### Pull Request Workflow

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone to local"]
    Branch["Create feature branch"]
    Develop["Implement changes"]
    
    Test["Run tests:<br/>pytest ./tests"]
    Style["Apply formatting:<br/>make style"]
    Quality["Check quality:<br/>make quality"]
    
    Commit["Commit changes"]
    Push["Push to fork"]
    PR["Create Pull Request"]
    
    subgraph "PR Checklist"
        Title["Descriptive PR title"]
        Description["Link to issue if applicable"]
        TestsPass["All tests pass"]
        Coverage["High test coverage"]
        NoLargeFiles["No large files added"]
    end
    
    Review["Code review"]
    Approved["PR approved"]
    Merge["Maintainer merges"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    
    Develop --> Test
    Test --> Style
    Style --> Quality
    
    Quality --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> Title
    PR --> Description
    PR --> TestsPass
    PR --> Coverage
    PR --> NoLargeFiles
    
    Title --> Review
    Description --> Review
    TestsPass --> Review
    Coverage --> Review
    NoLargeFiles --> Review
    
    Review --> Approved
    Approved --> Merge
```

### PR Checklist

Before submitting a pull request:

1. **Title:** Provide a clear, descriptive summary
2. **Issue Reference:** Mention issue number in description if applicable
3. **Work in Progress:** Prefix with `[WIP]` or mark as draft PR
4. **Tests:** All existing tests must pass
5. **New Tests:** Add tests with high coverage for new features
6. **Code Quality:** Run `make style` and `make quality`
7. **No Large Files:** Use [huggingface/documentation-images](https://huggingface.co/datasets/huggingface/documentation-images) for images/videos

### Testing Requirements

**Test Location:** [tests/](tests/)

**Framework:** `pytest` with `unittest` base classes

**Coverage Requirement:** High coverage expected - "No quality testing = no merge"

**Running Tests:**
```bash
# All tests
pytest ./tests

# Specific file
pytest ./tests/test_repository.py

# Pattern matching
pytest ./tests -k tag
```

Sources: [CONTRIBUTING.md:84-243]()

---

## Agent Development Conventions

The `huggingface_hub` project is designed to be agent-friendly. When using AI agents for development, ensure they adhere to the guidelines specified in `AGENTS.md`.

### Agent Setup and Commands

Agents should be run from the `huggingface_hub` root directory to automatically pick up `AGENTS.md` [CONTRIBUTING.md:45]().

| Command | Purpose |
|---------|---------|
| `make style` | Auto-format code, update generated files |
| `make quality` | Check formatting, linting, generated files, type-check |
| `pytest tests/test_<module>.py` | Run a specific test file |
| `pytest tests/test_<module>.py -k "test_name"` | Run a single test |
| `pytest tests/` | Run all tests (slow, many require network/auth) |

Agents must always run `make style` then `make quality` before committing [AGENTS.md:22]().

### Core Module Overview for Agents

Agents should be aware of the core module structure:

- `__init__.py`: Public API surface, static imports auto-generated by `utils/check_static_imports.py`.
- `hf_api.py`: Main `HfApi` class for most Hub operations.
- `file_download.py`: `hf_hub_download`, caching logic.
- `_snapshot_download.py`: `snapshot_download`.
- `_commit_api.py`: Low-level commit operations, LFS upload.
- `hf_file_system.py`: `HfFileSystem` (fsspec-based filesystem).
- `hub_mixin.py`: `ModelHubMixin` for ML framework integration.
- `repocard.py`: `RepoCard`, `ModelCard`, `DatasetCard`.
- `_inference_endpoints.py`: Inference endpoint CRUD.
- `_jobs_api.py`: Training jobs API.
- `_space_api.py`: Space runtime/hardware/storage types.
- `constants.py`: Environment-variable-driven constants.
- `errors.py`: Custom exception hierarchy.

Sources: [AGENTS.md:1-99]()

---

## Summary

The `huggingface_hub` development infrastructure provides:

1. **Comprehensive Testing:** Multi-platform, multi-Python-version test matrix with parallel execution
2. **Automated Quality Checks:** Linting, formatting, type checking, and custom validators
3. **Release Automation:** PyPI, Anaconda, and prerelease validation workflows
4. **Developer Tools:** Makefile targets, pre-commit hooks, and code generation scripts
5. **Documentation:** Live preview, automated generation, and Google-style docstrings
6. **Security:** Secret scanning and permission-based automation
7. **Collaboration:** Style bot, and comprehensive contribution guidelines

**Key Resources:**

- Contributing Guide: [CONTRIBUTING.md](CONTRIBUTING.md)
- Agent Guide: [AGENTS.md](AGENTS.md)
- Documentation Guide: [docs/README.md](docs/README.md)
- Code of Conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- GitHub Issues: https://github.com/huggingface/huggingface_hub/issues
- Good First Issues: https://github.com/huggingface/huggingface_hub/contribute

Sources: [CONTRIBUTING.md:1-248](), [docs/README.md:1-274](), [AGENTS.md:1-144]()

---


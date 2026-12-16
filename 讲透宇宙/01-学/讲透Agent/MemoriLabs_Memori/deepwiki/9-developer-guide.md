<!-- source: DeepWiki mcp.deepwiki.com · repo MemoriLabs/Memori · page 9 Developer Guide · fetched 2026-11-13 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [memori/memory/augmentation/_models.py](memori/memory/augmentation/_models.py)
- [memori/storage/_connection.py](memori/storage/_connection.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/providers/__init__.py](tests/integration/providers/__init__.py)
- [tests/integration/providers/test_anthropic.py](tests/integration/providers/test_anthropic.py)
- [tests/memory/augmentation/test_advanced_augmentation.py](tests/memory/augmentation/test_advanced_augmentation.py)
- [tests/memory/augmentation/test_models.py](tests/memory/augmentation/test_models.py)
- [tests/storage/test_connection.py](tests/storage/test_connection.py)

</details>



This document covers development practices for contributing to the Memori Python SDK codebase. It includes environment setup, testing infrastructure, CI/CD pipeline details, and code quality standards.

For information about using Memori in your applications, see [Getting Started](#2). For information about CLI tools and database management, see [CLI and Tools](#8).

---

## Development Environment Setup

### Prerequisites

The following tools are required for local development:

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10+ (3.12 recommended) | Runtime environment |
| [uv](https://github.com/astral-sh/uv) | Latest | Fast package installer and manager |
| Docker | Latest | Integration test services |
| Docker Compose | Latest | Multi-container orchestration |
| Make | Latest | Build automation |

**Sources:** [CONTRIBUTING.md:11-16]()

### Project Structure

```
memori/
├── memori/                 # SDK source code
│   ├── __init__.py        # Memori class, public API
│   ├── llm/               # LLM provider integrations
│   ├── memory/            # Memory system, augmentation
│   ├── storage/           # Storage adapters
│   ├── api/               # Advanced Augmentation API client
│   └── py.typed           # PEP 561 type hint marker
├── tests/                 # Test suite
│   ├── build/             # Database initialization scripts
│   ├── llm/               # LLM provider tests
│   ├── memory/            # Memory system tests
│   └── storage/           # Storage adapter tests
├── conftest.py            # Pytest fixtures
├── pyproject.toml         # Project metadata, dependencies
├── uv.lock                # Locked dependency versions
└── CHANGELOG.md           # Version history
```

**Sources:** [CONTRIBUTING.md:156-175]()

### Local Development Setup

#### Development Environment Setup Flow

```mermaid
graph TD
    START["Developer Machine"] --> UV["Install uv<br/>curl -LsSf https://astral.sh/uv/install.sh | sh"]
    UV --> CLONE["Clone Repository<br/>git clone https://github.com/MemoriLabs/python-sdk.git"]
    CLONE --> SYNC["Install Dependencies<br/>uv sync"]
    SYNC --> PRECOMMIT["Install Pre-commit Hooks<br/>uv run pre-commit install"]
    PRECOMMIT --> TEST["Run Unit Tests<br/>uv run pytest"]
    TEST --> READY["Development Ready"]
    
    READY --> FORMAT["Format Code<br/>uv run ruff format ."]
    READY --> LINT["Lint Code<br/>uv run ruff check ."]
    READY --> SECURITY["Security Scan<br/>uv run bandit -r memori -ll -ii"]
```

**Sources:** [CONTRIBUTING.md:18-36]()

#### Installation Commands

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone repository
git clone https://github.com/MemoriLabs/python-sdk.git
cd python-sdk

# Install all dependencies
uv sync

# Install pre-commit hooks for automatic formatting
uv run pre-commit install

# Verify installation with unit tests
uv run pytest
```

The `uv sync` command reads [pyproject.toml:1-100]() and [uv.lock:1-100]() to install all dependencies, including development dependencies defined in `[dependency-groups]`.

**Sources:** [CONTRIBUTING.md:20-36]()

### Docker Development Environment

#### Docker Environment Architecture

```mermaid
graph TB
    DEV["Developer"] --> MAKEFILE["Makefile Commands"]
    
    MAKEFILE --> DEVUP["make dev-up"]
    MAKEFILE --> DEVSHELL["make dev-shell"]
    MAKEFILE --> DEVDOWN["make dev-down"]
    
    subgraph "Docker Compose Services"
        PYTHON["memori-dev Container<br/>Python 3.12 + uv"]
        POSTGRES["PostgreSQL<br/>Port 5432"]
        MYSQL["MySQL<br/>Port 3306"]
        MONGO["MongoDB<br/>Port 27017"]
        MONGOEX["Mongo Express<br/>Port 8081<br/>Web UI"]
    end
    
    DEVUP --> PYTHON
    DEVUP --> POSTGRES
    DEVUP --> MYSQL
    DEVUP --> MONGO
    DEVUP --> MONGOEX
    
    DEVSHELL --> PYTHON
    
    PYTHON --> INITMAKE["Initialize Schemas<br/>make init-postgres<br/>make init-mysql<br/>make init-mongodb<br/>make init-sqlite"]
    
    PYTHON --> TESTMAKE["Run Tests<br/>make test<br/>make run-integration"]
```

**Sources:** [CONTRIBUTING.md:38-109]()

#### Docker Setup Commands

```bash
# Copy environment file template
cp .env.example .env

# Edit .env and add API keys (required for integration tests)
# OPENAI_API_KEY=sk-...
# ANTHROPIC_API_KEY=sk-ant-...
# GOOGLE_API_KEY=...

# Start all services
make dev-up

# Enter development container shell
make dev-shell

# Inside container: initialize database schemas
make init-postgres
make init-mysql
make init-mongodb
make init-sqlite

# Run unit tests
make test

# Run specific integration test
make run-integration FILE=tests/llm/clients/oss/openai/async.py

# Stop all services
make dev-down

# Clean everything (containers, volumes, cache)
make clean
```

**Sources:** [CONTRIBUTING.md:40-109]()

---

## Testing Infrastructure

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TESTS["tests/"]
        BUILD["tests/build/<br/>DB init scripts"]
        MEMORY["tests/memory/<br/>Memory system tests"]
        STORAGE["tests/storage/<br/>Storage adapter tests"]
        INTEGRATION["tests/integration/<br/>Integration tests"]
        PROVIDERS["tests/integration/providers/<br/>LLM provider tests"]
    end
    
    TESTS --> BUILD
    TESTS --> MEMORY
    TESTS --> STORAGE
    TESTS --> INTEGRATION
    INTEGRATION --> PROVIDERS
    
    subgraph "Test Execution"
        PYTEST["pytest<br/>pytest-mock<br/>pytest-asyncio"]
        CONFTEST["conftest.py<br/>Shared fixtures"]
        PRECOMMIT[".pre-commit-config.yaml<br/>pytest hook"]
    end
    
    TESTS --> CONFTEST
    CONFTEST --> PYTEST
    PRECOMMIT --> PYTEST
    
    subgraph "Unit Test Examples"
        MODELSTEST["test_models.py<br/>AugmentationPayload tests"]
        CONNTEST["test_connection.py<br/>connection_context tests"]
        AUGTEST["test_advanced_augmentation.py<br/>AdvancedAugmentation tests"]
    end
    
    MEMORY --> MODELSTEST
    MEMORY --> AUGTEST
    STORAGE --> CONNTEST
    
    subgraph "Integration Test Examples"
        OPENAITEST["test_openai.py<br/>OpenAI client tests"]
        ANTHROPICTEST["test_anthropic.py<br/>Anthropic client tests"]
        AATEST["test_aa_payload.py<br/>AA API integration"]
    end
    
    PROVIDERS --> OPENAITEST
    PROVIDERS --> ANTHROPICTEST
    INTEGRATION --> AATEST
    
    subgraph "Coverage Reports"
        HTMLCOV["htmlcov/index.html"]
        COVERAGEXML["coverage.xml"]
        CODECOV["Codecov upload"]
    end
    
    PYTEST --> HTMLCOV
    PYTEST --> COVERAGEXML
    PYTEST --> CODECOV
```

**Sources:** [CONTRIBUTING.md:112-154](), [CONTRIBUTING.md:156-175](), [tests/integration/providers/test_anthropic.py:1-577](), [tests/memory/augmentation/test_models.py:1-232](), [tests/storage/test_connection.py:1-106]()

### Unit Tests

Unit tests use `pytest-mock` for mocking external dependencies and run without network or database access. Test files follow the `test_*.py` naming convention.

**Test Organization:**

| Directory | Purpose | Example Files |
|-----------|---------|---------------|
| `tests/memory/augmentation/` | Memory system tests | `test_models.py`, `test_advanced_augmentation.py` |
| `tests/storage/` | Storage adapter tests | `test_connection.py` |
| `tests/llm/` | LLM provider unit tests | Provider-specific mocks |

**Key Test Utilities:**

- `conftest.py` - Shared fixtures (e.g., `memori_instance`, database connections)
- `pytest.mark.asyncio` - Async test marker for coroutines
- `@pytest.fixture` - Reusable test fixtures

**Running Unit Tests:**

```bash
# Local development - run all unit tests
uv run pytest

# Docker environment
make test

# Run with coverage reporting
uv run pytest --cov=memori

# Run specific test file
uv run pytest tests/memory/augmentation/test_models.py

# Run specific test function
uv run pytest tests/storage/test_connection.py::test_connection_context_success

# View HTML coverage report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

**Pre-commit Hook:** Unit tests automatically run before each commit via `.pre-commit-config.yaml`:

```yaml
- id: pytest
  name: pytest
  entry: uv run pytest --ignore=tests/benchmarks --ignore=tests/integration
  language: system
  pass_filenames: false
  always_run: true
```

**Sources:** [CONTRIBUTING.md:115-123](), [CONTRIBUTING.md:143-154](), [.pre-commit-config.yaml:27-32](), [tests/memory/augmentation/test_models.py:1-232](), [tests/storage/test_connection.py:1-106]()

### Integration Tests

Integration tests validate real LLM provider APIs and database connections. Tests are marked with `@pytest.mark.integration` and located in `tests/integration/`.

**Directory Structure:**

```
tests/integration/
├── __init__.py
├── conftest.py                    # Integration test fixtures
├── providers/                     # LLM provider tests
│   ├── __init__.py
│   ├── test_openai.py            # OpenAI integration tests
│   ├── test_anthropic.py         # Anthropic integration tests
│   ├── test_google.py            # Google Gemini integration tests
│   ├── test_xai.py               # xAI Grok integration tests
│   └── test_bedrock.py           # AWS Bedrock integration tests
└── test_aa_payload.py            # Advanced Augmentation API tests
```

**Test Class Structure Example:**

From [tests/integration/providers/test_anthropic.py:1-577]():

```python
class TestClientRegistration:
    @requires_anthropic
    @pytest.mark.integration
    def test_sync_client_registration_marks_installed(
        self, memori_instance, anthropic_api_key
    ):
        client = Anthropic(api_key=anthropic_api_key)
        memori_instance.llm.register(client)
        assert hasattr(client, "_memori_installed")

class TestSyncMessages:
    @requires_anthropic
    @pytest.mark.integration
    def test_sync_message_returns_response(self, registered_anthropic_client):
        response = registered_anthropic_client.messages.create(...)
```

**Required Environment Variables:**

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `OPENAI_API_KEY` | OpenAI API access | OpenAI tests |
| `ANTHROPIC_API_KEY` | Anthropic API access | Anthropic tests |
| `GOOGLE_API_KEY` | Google Gemini API access | Google tests |
| `XAI_API_KEY` | xAI Grok API access | xAI tests |
| `AWS_ACCESS_KEY_ID` | AWS credentials | Bedrock tests |
| `AWS_SECRET_ACCESS_KEY` | AWS credentials | Bedrock tests |
| `MEMORI_TEST_MODE` | Use staging API | Set to `"1"` |

**Database Services Required:**

- PostgreSQL (port 5432)
- MySQL (port 3306)
- MongoDB (port 27017)
- SQLite (file-based)

**Running Integration Tests:**

```bash
# Initialize database schemas first
make init-postgres
make init-mysql
make init-mongodb
make init-sqlite

# Run all integration tests (requires all API keys)
make run-integration

# Run specific provider tests
make run-integration-provider P=openai
make run-integration-provider P=anthropic
make run-integration-provider P=google

# Run specific test file directly
MEMORI_TEST_MODE=1 uv run pytest tests/integration/providers/test_anthropic.py -v -m integration

# Run specific test class
uv run pytest tests/integration/providers/test_anthropic.py::TestSyncMessages -v
```

**Integration Test Workflow:** Tests use the `requires_*` decorators (defined in `tests/integration/conftest.py`) to skip tests when API keys are not available.

**Sources:** [CONTRIBUTING.md:125-141](), [tests/integration/providers/test_anthropic.py:1-577](), [tests/integration/__init__.py:1-2](), [tests/integration/providers/__init__.py:1-2](), [Makefile:59-65](), [.github/workflows/integration.yml:1-119]()

### Test Coverage Requirements

Coverage reports are generated automatically and include:

| Report Type | Location | Purpose |
|-------------|----------|---------|
| Terminal | stdout | Quick summary |
| HTML | `htmlcov/` | Detailed line-by-line coverage |
| XML | `coverage.xml` | CI integration (Codecov) |

**Coverage Configuration:** Coverage settings are defined in [pyproject.toml:1-100]() with source paths and omit patterns.

**Sources:** [CONTRIBUTING.md:143-154]()

---

## CI/CD Pipeline

### GitHub Actions Workflow Architecture

```mermaid
graph TB
    TRIGGER["Git Push/PR/Release<br/>branches: main"] --> WORKFLOWS["GitHub Actions Workflows"]
    
    subgraph ".github/workflows/integration.yml"
        INTJOB["integration-tests Job<br/>ubuntu-latest"]
        AAUNIT["AA Payload Unit Tests<br/>test_aa_payload_unit.py"]
        AAINT["AA Integration Tests<br/>test_aa_payload.py"]
        OPENAI["OpenAI Integration<br/>test_openai.py"]
        ANTHROPIC["Anthropic Integration<br/>test_anthropic.py"]
        GOOGLE["Google Integration<br/>test_google.py"]
        XAI["xAI Integration<br/>test_xai.py"]
        BEDROCK["Bedrock Integration<br/>test_bedrock.py"]
    end
    
    subgraph ".github/workflows/publish.yml"
        PUBJOB["deploy Job<br/>ubuntu-latest"]
        BUILD1["Build memori package<br/>python -m build"]
        BUILD2["Build memorisdk package<br/>python -m build"]
        VERIFY["twine check dist/*"]
        PYPI1["Publish memori to PyPI<br/>PYPI_API_TOKEN"]
        PYPI2["Publish memorisdk to PyPI<br/>PYPI_SDK_API_TOKEN"]
    end
    
    WORKFLOWS --> INTJOB
    
    INTJOB --> AAUNIT
    AAUNIT --> AAINT
    AAINT --> OPENAI
    OPENAI --> ANTHROPIC
    ANTHROPIC --> GOOGLE
    GOOGLE --> XAI
    XAI --> BEDROCK
    
    BEDROCK --> INTSUCCESS["Integration Tests Pass"]
    
    TRIGGER --> RELEASE["on: release"]
    RELEASE --> PUBJOB
    
    PUBJOB --> BUILD1
    BUILD1 --> VERIFY
    VERIFY --> PYPI1
    PYPI1 --> BUILD2
    BUILD2 --> PYPI2
    
    INTSUCCESS -.required by.-> PUBJOB
```

**Sources:** [.github/workflows/integration.yml:1-119](), [.github/workflows/publish.yml:1-79]()

### Integration Test Workflow

The `integration.yml` workflow runs integration tests against real LLM provider APIs and validates the Advanced Augmentation API integration.

**Workflow Trigger Events:**

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  release:
    types: [published]
  workflow_dispatch:
  workflow_call:  # Called by publish.yml
```

**Environment Configuration:**

```yaml
env:
  MEMORI_TEST_MODE: "1"           # Use staging API
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
  GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY }}
  XAI_API_KEY: ${{ secrets.XAI_API_KEY }}
  AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
  AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
  AWS_REGION: us-east-1
```

**Test Execution Steps:**

1. **AA Payload Unit Tests** (no API keys needed)
   ```bash
   uv run pytest tests/memory/augmentation/test_aa_payload_unit.py -v --tb=short
   ```

2. **AA Integration Tests** (staging API)
   ```bash
   uv run pytest tests/integration/test_aa_payload.py -v -m integration --tb=short
   ```

3. **Provider-specific Integration Tests** (conditional on API keys)
   - OpenAI: `tests/integration/providers/test_openai.py`
   - Anthropic: `tests/integration/providers/test_anthropic.py`
   - Google: `tests/integration/providers/test_google.py`
   - xAI: `tests/integration/providers/test_xai.py`
   - Bedrock: `tests/integration/providers/test_bedrock.py`

**Key Features:**
- Tests are skipped on forks (no secrets available)
- Each provider test runs conditionally based on API key presence
- Summary report shows which tests were executed
- 30-minute timeout to prevent hanging tests

**Sources:** [.github/workflows/integration.yml:1-119]()

### Publish Workflow

The `publish.yml` workflow builds and publishes packages to PyPI on release events.

**Workflow Steps:**

1. **Run Integration Tests First**
   ```yaml
   integration-tests:
     uses: ./.github/workflows/integration.yml
   ```
   All integration tests must pass before deployment proceeds.

2. **Build and Publish `memori` Package**
   ```bash
   python -m build --outdir dist/memori
   twine check dist/memori/*
   # Publish to PyPI with PYPI_API_TOKEN
   ```

3. **Build and Publish `memorisdk` Package**
   ```python
   # Update pyproject.toml: config['project']['name'] = 'memorisdk'
   python -m build --outdir dist/memorisdk
   twine check dist/memorisdk/*
   # Publish to PyPI with PYPI_SDK_API_TOKEN
   ```

**Package Publishing:**

Two packages are published from the same codebase:
- `memori` - Primary package name
- `memorisdk` - Alternative package name for backward compatibility

Both packages are built from the same source with only the package name modified in `pyproject.toml`.

**Required Secrets:**

| Secret | Purpose |
|--------|---------|
| `PYPI_API_TOKEN` | Deploy `memori` package |
| `PYPI_SDK_API_TOKEN` | Deploy `memorisdk` package |
| LLM API keys | Integration test execution |

**Sources:** [.github/workflows/publish.yml:1-79]()

### CI/CD Workflow File Structure

| Workflow File | Purpose | Triggers |
|---------------|---------|----------|
| `.github/workflows/integration.yml` | Integration tests | push, PR, release, manual, workflow_call |
| `.github/workflows/publish.yml` | PyPI deployment | release, manual |

---

## Code Quality and Security

### Code Quality Tools

```mermaid
graph LR
    DEV["Developer"] --> PRECOMMIT["Pre-commit Hooks<br/>Automatic"]
    DEV --> MANUAL["Manual Commands"]
    
    subgraph "Ruff - Linting & Formatting"
        RUFFLINT["ruff check .<br/>Enforce style rules"]
        RUFFFORMAT["ruff format .<br/>Auto-format code"]
    end
    
    subgraph "Security Scanning"
        BANDIT["bandit -r memori -ll -ii<br/>Code security issues"]
        PIPAUDIT["pip-audit --require-hashes<br/>Dependency vulnerabilities"]
    end
    
    subgraph "Type Checking"
        TY["uvx ty check<br/>Static type analysis"]
    end
    
    PRECOMMIT --> RUFFLINT
    PRECOMMIT --> RUFFFORMAT
    
    MANUAL --> RUFFLINT
    MANUAL --> RUFFFORMAT
    MANUAL --> BANDIT
    MANUAL --> PIPAUDIT
    MANUAL --> TY
    
    RUFFLINT --> CONFIG["pyproject.toml<br/>[tool.ruff]<br/>Line length: 88<br/>Target: py310"]
    RUFFFORMAT --> CONFIG
```

**Sources:** [CONTRIBUTING.md:177-207](), [.github/workflows/ci.yml:10-66]()

### Ruff Configuration

Ruff is used for both linting and formatting. Configuration is defined in `pyproject.toml` under `[tool.ruff]`.

**Key Configuration Settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| Line length | 88 characters | Black-compatible formatting |
| Target version | Python 3.10+ | Use modern Python syntax |
| Select rules | E, F, W, I | Error, PEP 8, warnings, imports |
| Ignore rules | Project-specific | Documented exceptions |

**Running Ruff:**

```bash
# Format code (auto-fix)
uv run ruff format .     # or: make format

# Check linting (without fixing)
uv run ruff check .      # or: make lint

# Auto-fix linting issues
uv run ruff check --fix .

# Format check only (CI mode)
uv run ruff format --check .
```

**Integration Points:**

- **Pre-commit**: Runs `ruff-check --fix` and `ruff-format` on staged files
- **CI**: Validates with `ruff check .` and `ruff format --check .`
- **IDE**: Configure IDE to use Ruff for formatting and linting

**Common Ruff Commands:**

```bash
# Show all configuration
uv run ruff check --show-settings

# Check specific file
uv run ruff check memori/storage/_connection.py

# Format specific file
uv run ruff format memori/storage/_connection.py

# List all rules
uv run ruff linter
```

**Sources:** [CONTRIBUTING.md:179-194](), [.pre-commit-config.yaml:10-15]()

### Security Scanning

#### Bandit - Security Scanning

Bandit scans Python source code for common security issues using the `bandit` tool.

**Configuration:**

| Flag | Value | Purpose |
|------|-------|---------|
| `-r` | `memori` | Recursively scan memori directory |
| `-ll` | Low severity+ | Report low severity and above |
| `-ii` | Ignore low confidence | Skip issues with low confidence |

**Excluded Patterns:**
- `tests/` directory (development code, not production)
- `# nosec` comments (documented security exceptions)

**Common Issues Detected:**
- SQL injection vulnerabilities
- Hardcoded passwords or secrets
- Unsafe YAML loading
- Shell injection risks
- Weak cryptographic functions

**Command:**
```bash
uv run bandit -r memori -ll -ii

# Or in Docker:
make security
```

**Example Output:**
```
Run started:2024-01-01 12:00:00.000000

Test results:
>> Issue: [B108:hardcoded_tmp_directory] Probable insecure usage of temp file/directory.
   Severity: Medium   Confidence: Medium
   Location: memori/example.py:42
```

**Sources:** [CONTRIBUTING.md:191-194](), [Makefile:70-72]()

#### pip-audit - Dependency Vulnerability Scanning

`pip-audit` checks installed dependencies for known security vulnerabilities using the OSV database.

**Configuration:**

| Flag | Purpose |
|------|---------|
| `--require-hashes` | Verify package integrity with hashes |
| `--disable-pip` | Skip pip itself (system package) |
| `\|\| true` | Continue on vulnerabilities (informational) |

**Vulnerability Database:**
- PyPI Advisory Database
- OSV (Open Source Vulnerabilities)
- GitHub Security Advisories

**Command:**
```bash
uv run pip-audit --require-hashes --disable-pip || true

# Or in Docker:
make security
```

**Example Output:**
```
Found 2 vulnerabilities in 1 package
Name     Version  ID              Fix Versions
-------- -------- --------------- ------------
requests 2.28.0   PYSEC-2023-74  >=2.31.0
```

**Note:** The command uses `|| true` to prevent CI failures on advisory findings. Security vulnerabilities should be reviewed and addressed, but may not block immediate deployment if they don't affect Memori's usage.

**Sources:** [CONTRIBUTING.md:193](), [Makefile:70-72]()

### Pre-commit Hooks

Pre-commit hooks automatically run quality checks before each commit. Configuration is defined in `.pre-commit-config.yaml`.

**Hook Configuration:**

```yaml
repos:
- repo: https://github.com/pre-commit/pre-commit-hooks
  rev: v4.5.0
  hooks:
  - id: check-yaml           # Validate YAML syntax
  - id: end-of-file-fixer    # Ensure files end with newline
  - id: trailing-whitespace  # Remove trailing whitespace
  - id: debug-statements     # Check for debug statements

- repo: https://github.com/astral-sh/ruff-pre-commit
  rev: v0.14.8
  hooks:
  - id: ruff-check          # Lint with Ruff
    args: [--fix]           # Auto-fix issues
  - id: ruff-format         # Format with Ruff

- repo: local
  hooks:
  - id: pytest              # Run unit tests
    name: pytest
    entry: uv run pytest --ignore=tests/benchmarks --ignore=tests/integration
    language: system
    pass_filenames: false
    always_run: true
```

**Setup and Usage:**

```bash
# One-time installation
uv run pre-commit install

# Run manually on all files
uv run pre-commit run --all-files

# Run specific hook
uv run pre-commit run ruff-check
uv run pre-commit run pytest

# Skip hooks for a commit (use sparingly)
git commit --no-verify -m "message"
```

**Hook Execution Order:**
1. `check-yaml` - Validate YAML files
2. `end-of-file-fixer` - Fix file endings
3. `trailing-whitespace` - Clean whitespace
4. `debug-statements` - Check for debug code
5. `ruff-check` - Lint and auto-fix code
6. `ruff-format` - Format code
7. `pytest` - Run unit tests (excludes benchmarks and integration tests)

If any hook fails, the commit is aborted and issues must be fixed before retrying.

**Sources:** [CONTRIBUTING.md:196-206](), [.pre-commit-config.yaml:1-33]()

### Code Standards

| Standard | Requirement | Details |
|----------|-------------|---------|
| Style | PEP 8 | Python style guide |
| Line Length | 88 characters | Black-compatible |
| Python Version | 3.10+ syntax | Modern type hints required |
| Type Hints | Required | All public APIs must be typed |
| Comments | Minimal | Code should be self-documenting |
| Complexity | Low | KISS principle, avoid over-engineering |

**Key Principles:**
- **KISS (Keep It Simple, Stupid)** - Prefer simple solutions
- **YAGNI (You Aren't Gonna Need It)** - Don't add unused features
- **Self-documenting code** - Clear names over comments
- **Type safety** - Use Python 3.10+ type hints

**Sources:** [CONTRIBUTING.md:208-215]()

---

## Pull Request Guidelines

### PR Workflow

```mermaid
graph TD
    FORK["Fork Repository"] --> BRANCH["Create Feature Branch<br/>from main"]
    BRANCH --> DEVELOP["Write Code + Tests"]
    DEVELOP --> LOCAL["Run Local Checks<br/>pytest, ruff, bandit"]
    LOCAL --> COMMIT["Atomic Commits<br/>Clear messages"]
    COMMIT --> CHANGELOG["Update CHANGELOG.md<br/>Under 'Unreleased'"]
    CHANGELOG --> DOCS["Update Documentation<br/>if needed"]
    DOCS --> PR["Create Pull Request"]
    PR --> CI["CI Pipeline Runs<br/>lint, security, type-check, test"]
    CI --> REVIEW["Code Review"]
    REVIEW --> CHANGES["Address Feedback"]
    CHANGES --> CI
    REVIEW --> MERGE["Merge to main"]
```

**Sources:** [CONTRIBUTING.md:217-224]()

### PR Checklist

1. **Fork and Branch**
   - Fork the repository
   - Create feature branch from `main`
   - Use descriptive branch name

2. **Write Tests**
   - Add unit tests for new functionality
   - Add integration tests if needed
   - Ensure existing tests still pass

3. **Pass All Checks**
   - Tests: `uv run pytest`
   - Linting: `uv run ruff check .`
   - Formatting: `uv run ruff format .`
   - Security: `uv run bandit -r memori -ll -ii`

4. **Update Documentation**
   - Update README if adding features
   - Update docstrings for public APIs
   - Add examples if helpful

5. **Update Changelog**
   - Add entry to [CHANGELOG.md:1-100]() under "Unreleased"
   - Follow existing format and conventions

6. **Atomic Commits**
   - Keep commits focused on single changes
   - Write clear, descriptive commit messages
   - Follow conventional commit format if possible

**Sources:** [CONTRIBUTING.md:217-224]()

---

## Supported Integrations

### Integration Compatibility Matrix

| Category | Integration | Status | Notes |
|----------|-------------|--------|-------|
| **LLM Providers** | OpenAI | ✓ | sync/async, streaming |
| | Anthropic Claude | ✓ | sync/async, streaming |
| | Google Gemini | ✓ | sync/async, streaming |
| | AWS Bedrock | ✓ | Multiple models |
| | xAI Grok | ✓ | Latest API |
| **Frameworks** | LangChain | ✓ | Chains & agents |
| | Pydantic AI | ✓ | Type-safe agents |
| **Databases** | PostgreSQL | ✓ | psycopg2, psycopg3 |
| | MySQL / MariaDB | ✓ | pymysql |
| | MongoDB | ✓ | pymongo |
| | Oracle | ✓ | cx_Oracle, python-oracledb |
| | SQLite | ✓ | stdlib |
| | CockroachDB | ✓ | PostgreSQL-compatible |
| | Neon, Supabase | ✓ | PostgreSQL-compatible |
| **ORMs** | Django ORM | ✓ | Native support |
| | SQLAlchemy | ✓ | ORM layer |
| | DB-API 2.0 | ✓ | Direct driver |

**Sources:** [CONTRIBUTING.md:226-248]()

### Adding New Integrations

To add support for a new LLM provider, database, or framework:

1. **Create adapter module** in appropriate directory:
   - LLM: `memori/llm/`
   - Storage: `memori/storage/`
   - Framework: Root integration in `memori/`

2. **Implement required interface**:
   - LLM providers: Wrapper around client that intercepts calls
   - Storage: Adapter implementing storage interface
   - Framework: Hook into framework's callback system

3. **Add tests**:
   - Unit tests with mocks
   - Integration tests with real service

4. **Update documentation**:
   - Add to appropriate integration guide section
   - Include example usage
   - Update compatibility matrix

---

## Development Notes

### Package Structure

- **Docker files** (Dockerfile, docker-compose.yml, Makefile) are for development only
- **NOT included** in PyPI package distribution
- **Runtime dependencies** are minimal and self-contained
- **Development dependencies** are in `[dependency-groups]` in [pyproject.toml:1-100]()

**Sources:** [CONTRIBUTING.md:266-271]()

### Environment Variables

Development environment requires the following variables in `.env`:

```bash
# LLM API Keys (for integration tests)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...

# Memori Advanced Augmentation (optional)
MEMORI_API_KEY=...
MEMORI_ENTERPRISE=...

# Database connection strings (auto-configured in Docker)
POSTGRES_URL=postgresql://...
MYSQL_URL=mysql://...
MONGODB_URL=mongodb://...
```

Copy from `.env.example` to get started.

**Sources:** [CONTRIBUTING.md:42-45]()

### Makefile Commands

The `Makefile` provides convenient commands for Docker-based development workflows.

**Development Environment Commands:**

| Target | Command | Purpose |
|--------|---------|---------|
| `make dev-up` | `docker compose up -d --build` | Start all services (dev, postgres, mysql, mongodb) |
| `make dev-down` | `docker compose down` | Stop all services |
| `make dev-shell` | `docker compose exec dev /bin/bash` | Enter development container shell |
| `make dev-build` | `docker compose build --no-cache` | Rebuild container from scratch |
| `make dev-clean` | `docker compose down -v` | Remove containers, volumes, and images |

**Database Initialization Commands:**

| Target | Script Executed | Purpose |
|--------|----------------|---------|
| `make init-postgres` | `tests/build/postgresql.py` | Create PostgreSQL schema |
| `make init-mysql` | `tests/build/mysql.py` | Create MySQL schema |
| `make init-mongodb` | `tests/build/mongodb.py` | Create MongoDB collections |
| `make init-sqlite` | `tests/build/sqlite.py` | Create SQLite schema |
| `make init-oceanbase` | `tests/build/oceanbase.py` | Create OceanBase schema |
| `make init-oracle` | `tests/build/oracle.py` | Create Oracle schema |

**Testing Commands:**

| Target | Command | Purpose |
|--------|---------|---------|
| `make test` | `docker compose exec dev pytest` | Run unit tests in container |
| `make run-unit` | `uv run pytest tests/` (excludes integration) | Run unit tests locally |
| `make run-integration` | `MEMORI_TEST_MODE=1 uv run pytest tests/integration/` | Run all integration tests |
| `make run-integration-provider` | `uv run pytest tests/integration/providers/test_$(P).py` | Run specific provider tests |

**Code Quality Commands:**

| Target | Command | Purpose |
|--------|---------|---------|
| `make format` | `uv run ruff format .` | Format code with Ruff |
| `make lint` | `uv run ruff check .` | Check linting rules |
| `make security` | `uv run bandit`, `uv run pip-audit` | Run security scans |

**Cleanup Commands:**

| Target | Effect | Purpose |
|--------|--------|---------|
| `make clean` | Remove containers + volumes + cache | Full cleanup |
| `make dev-clean` | Remove containers + volumes + prune build cache | Complete teardown |

**Example Workflows:**

```bash
# Initial setup
make dev-up
make dev-shell
make init-postgres
make test

# Daily development
make format
make lint
make test

# Integration testing
make init-mysql
make run-integration-provider P=openai

# Cleanup
make dev-down
make clean
```

**Sources:** [CONTRIBUTING.md:78-109](), [Makefile:1-82]()

---

**Sources:** [CONTRIBUTING.md:1-272](), [.github/workflows/ci.yml:1-95]()

---


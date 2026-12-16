<!-- source: DeepWiki mcp.deepwiki.com · repo chatchat-space/Langchain-Chatchat · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/README.md](docs/contributing/README.md)
- [docs/contributing/README_dev.md](docs/contributing/README_dev.md)
- [docs/contributing/code.md](docs/contributing/code.md)
- [docs/install/README_xinference.md](docs/install/README_xinference.md)
- [docs/install/README_xinference_en.md](docs/install/README_xinference_en.md)
- [libs/chatchat-server/.env](libs/chatchat-server/.env)
- [libs/chatchat-server/chatchat/__init__.py](libs/chatchat-server/chatchat/__init__.py)
- [libs/chatchat-server/chatchat/server/knowledge_base/utils.py](libs/chatchat-server/chatchat/server/knowledge_base/utils.py)
- [libs/chatchat-server/chatchat/utils.py](libs/chatchat-server/chatchat/utils.py)
- [libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py](libs/chatchat-server/langchain_chatchat/agents/format_scratchpad/all_tools.py)
- [libs/chatchat-server/pyproject.toml](libs/chatchat-server/pyproject.toml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide for developers who want to contribute to or extend the Langchain-Chatchat codebase. It covers development environment setup, project structure, coding standards, logging practices, and contribution workflows.

For information about deploying Chatchat in production, see [Deployment](#7). For API usage and reference, see [API Reference](#9.2).

---

## Development Environment Setup

### Prerequisites

Langchain-Chatchat requires Python 3.10 or 3.11 (but not 3.9.7 or 3.12+) as specified in [libs/chatchat-server/pyproject.toml:16](). The project uses **Poetry** for dependency management instead of traditional `requirements.txt` files to avoid version conflicts and support pip-based installation.

**Sources:** [libs/chatchat-server/pyproject.toml:16](), [docs/contributing/README_dev.md:13-14]()

### Installing Poetry

If using Conda for environment management, first create and activate a new environment:

```bash
conda create -n chatchat python=3.10
conda activate chatchat
```

Then install Poetry following the [official documentation](https://python-poetry.org/docs/#installing-with-pipx). You can use either `pipx` or `pip`:

```bash
# Using pipx (recommended)
pipx install poetry

# Or using pip
pip install poetry
```

After installation, if using Conda or Pyenv, configure Poetry to use your active Python environment:

```bash
poetry config virtualenvs.prefer-active-python true
```

**Sources:** [docs/contributing/README_dev.md:16-27](), [docs/contributing/code.md:14-24]()

### Cloning and Installing Dependencies

Clone the repository and navigate to the main package directory:

```bash
git clone https://github.com/chatchat-space/Langchain-Chatchat.git
cd Langchain-Chatchat/libs/chatchat-server/
```

Install all dependencies including optional development tools:

```bash
# Install with linting and testing dependencies
poetry install --with lint,test -E xinference

# Alternative: Install in editable mode with pip
pip install -e .
```

The `poetry install` command creates a `chatchat-<version>.dist-info` folder in your `site-packages` directory with a `direct_url.json` file pointing to your development directory, enabling live code changes without reinstallation.

**Sources:** [docs/contributing/README_dev.md:29-42](), [docs/contributing/code.md:27-39]()

### Initializing Configuration

Set the `CHATCHAT_ROOT` environment variable to specify where configuration and data files will be stored:

```bash
cd Langchain-Chatchat/libs/chatchat-server/chatchat
export CHATCHAT_ROOT=/path/to/chatchat_data
```

Initialize the project configuration files and data directories:

```bash
cd libs/chatchat-server
python chatchat/cli.py init
```

This creates default YAML configuration files in your `CHATCHAT_ROOT` directory as specified in [Configuration System](#3.2).

**Sources:** [docs/contributing/README_dev.md:58-76]()

### IDE Configuration

Set your IDE's source root to the main package directory for proper imports and IntelliSense:

```
Source Root: Langchain-Chatchat/libs/chatchat-server/
```

**Sources:** [docs/contributing/README_dev.md:58-60]()

### Development Workflow Diagram

```mermaid
graph TB
    subgraph "Environment Setup"
        Clone["git clone repository"]
        Poetry["Install Poetry<br/>poetry config virtualenvs"]
        Install["poetry install --with lint,test"]
        Init["python chatchat/cli.py init"]
    end
    
    subgraph "Development Cycle"
        Code["Write Code<br/>libs/chatchat-server/"]
        Format["Code Formatting<br/>make format"]
        Test["Run Tests<br/>pytest tests/"]
        Lint["Linting<br/>ruff check"]
    end
    
    subgraph "Contribution Flow"
        Fork["Fork Repository"]
        Branch["Create Feature Branch"]
        Commit["Commit Changes"]
        PR["Submit Pull Request"]
        CI["CI Checks<br/>Formatting, Linting, Tests"]
    end
    
    Clone --> Poetry
    Poetry --> Install
    Install --> Init
    Init --> Code
    
    Code --> Format
    Format --> Lint
    Lint --> Test
    Test --> Code
    
    Fork --> Branch
    Branch --> Code
    Test --> Commit
    Commit --> PR
    PR --> CI
    
    style Code fill:#f9f9f9
    style Format fill:#f9f9f9
    style Lint fill:#f9f9f9
    style Test fill:#f9f9f9
```

**Sources:** [docs/contributing/README_dev.md:1-97](), [docs/contributing/code.md:1-63]()

---

## Project Structure

### Monorepo Layout

Langchain-Chatchat uses a monorepo structure with the main application code located in `libs/chatchat-server/`:

```
Langchain-Chatchat/
├── pyproject.toml                    # Root project metadata (no packages)
├── docs/                             # Documentation
│   ├── contributing/                 # Contribution guides
│   └── install/                      # Installation guides
├── libs/
│   └── chatchat-server/              # Main package directory
│       ├── pyproject.toml            # Package metadata and dependencies
│       ├── chatchat/                 # Main application package
│       └── langchain_chatchat/       # Extended functionality package
└── tests/                            # Test suite
```

The root [pyproject.toml:9]() specifies `package-mode = false`, indicating this is a monorepo container. The actual package configuration is in [libs/chatchat-server/pyproject.toml:1-261]().

**Sources:** [pyproject.toml:1-44](), [libs/chatchat-server/pyproject.toml:1-20]()

### Package Organization

The codebase consists of two main packages defined in [libs/chatchat-server/pyproject.toml:7-10]():

| Package | Purpose | Key Modules |
|---------|---------|-------------|
| `chatchat` | Core application (CLI, server, settings) | `cli.py`, `settings/`, `server/` |
| `langchain_chatchat` | Agent and tool framework | `agents/`, `agent_toolkits/` |

**Sources:** [libs/chatchat-server/pyproject.toml:7-10]()

### Entry Points and CLI

The CLI entry point is defined in [libs/chatchat-server/pyproject.toml:12-13]():

```toml
[tool.poetry.scripts]
chatchat = 'chatchat.cli:main'
```

This maps the `chatchat` command to the `main()` function in `chatchat/cli.py`, which provides commands:
- `chatchat init` - Initialize configuration
- `chatchat kb` - Knowledge base management
- `chatchat start` - Start servers

**Sources:** [libs/chatchat-server/pyproject.toml:12-13](), [docs/contributing/README_dev.md:72-94]()

### Core Module Structure

```mermaid
graph TB
    subgraph "chatchat Package"
        CLI["chatchat/cli.py<br/>CLI commands: init, kb, start"]
        Settings["chatchat/settings/<br/>SettingsContainer, YAML configs"]
        Utils["chatchat/utils.py<br/>build_logger, LoggerNameFilter"]
        
        subgraph "Server Module"
            API["chatchat/server/api_server/<br/>FastAPI routes"]
            WebUI["chatchat/server/webui_pages/<br/>Streamlit UI"]
            KB["chatchat/server/knowledge_base/<br/>KBService, utils.py"]
            Chat["chatchat/server/chat/<br/>chat.py, file_chat.py"]
        end
    end
    
    subgraph "langchain_chatchat Package"
        Agents["langchain_chatchat/agents/<br/>agents_registry, format_scratchpad"]
        Toolkits["langchain_chatchat/agent_toolkits/<br/>Tool implementations"]
    end
    
    CLI --> Settings
    CLI --> API
    CLI --> WebUI
    
    API --> Chat
    API --> KB
    
    Chat --> Agents
    Chat --> Toolkits
    
    KB --> Utils
    Chat --> Utils
    
    Settings -.->|Configures| API
    Settings -.->|Configures| Chat
    Settings -.->|Configures| KB
```

**Sources:** [libs/chatchat-server/pyproject.toml:7-10](), [libs/chatchat-server/chatchat/utils.py:1-135](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:1-502]()

### Dependency Management

The project dependencies are organized in several groups in [libs/chatchat-server/pyproject.toml:15-146]():

| Dependency Group | Purpose | Installation Flag |
|-----------------|---------|-------------------|
| Main dependencies | Core functionality (FastAPI, LangChain, Streamlit) | Installed by default |
| `[tool.poetry.extras]` | Optional integrations (xinference, zhipuai, ollama) | `-E xinference` |
| `[tool.poetry.group.test]` | Testing tools (pytest, pytest-asyncio) | `--with test` |
| `[tool.poetry.group.lint]` | Code quality (ruff) | `--with lint` |
| `[tool.poetry.group.dev]` | Development tools (jupyter) | `--with dev` |

Key dependencies include:
- `langchain = "0.1.17"` - LangChain framework
- `fastapi = "~0.109.2"` - API server
- `streamlit = "1.34.0"` - Web UI
- `mcp = ">=1.4.1,<1.5"` - Model Context Protocol
- `pydantic = "~2.11.1"` - Data validation

**Sources:** [libs/chatchat-server/pyproject.toml:15-146]()

### Configuration Files

The project uses multiple YAML files for configuration as referenced in [Configuration System](#3.2). The default mirror for Python packages is configured in [libs/chatchat-server/pyproject.toml:257-260]():

```toml
[[tool.poetry.source]]
name = "tsinghua"
url = "https://pypi.tuna.tsinghua.edu.cn/simple/"
priority = "primary"
```

**Sources:** [libs/chatchat-server/pyproject.toml:257-260]()

---

## Logging and Debugging

### Logger Architecture

Langchain-Chatchat uses the `loguru` library for colorized, structured logging. The logging system is implemented in [chatchat/utils.py:1-135]() with a memoized factory function `build_logger()`.

```mermaid
graph TB
    subgraph "Logger Creation"
        BuildLogger["build_logger(log_file)<br/>@cached decorator<br/>chatchat/utils.py:25-48"]
        Filter["_filter_logs(record)<br/>chatchat/utils.py:13-20"]
        LogFile["Log File Path<br/>Settings.basic_settings.LOG_PATH"]
    end
    
    subgraph "Logger Configuration"
        Loguru["loguru.logger<br/>Core logger instance"]
        Colors["opt(colors=True)<br/>Colorized output"]
        FileHandler["File Handler<br/>{log_file}.log"]
    end
    
    subgraph "Log Filtering"
        DebugFilter["Hide DEBUG if<br/>log_verbose=False"]
        TracebackFilter["Hide traceback if<br/>log_verbose=False"]
    end
    
    BuildLogger --> Filter
    BuildLogger --> Loguru
    BuildLogger --> LogFile
    
    Loguru --> Colors
    Loguru --> FileHandler
    
    Filter --> DebugFilter
    Filter --> TracebackFilter
    
    FileHandler --> LogFile
```

**Sources:** [libs/chatchat-server/chatchat/utils.py:13-48]()

### Logger Factory Function

The `build_logger()` function in [chatchat/utils.py:25-48]() creates a cached logger instance:

```python
@cached(max_size=100, algorithm=CachingAlgorithmFlag.LRU)
def build_logger(log_file: str = "chatchat"):
    """
    build a logger with colorized output and a log file
    
    user can set basic_settings.log_verbose=True to output debug logs
    use logger.exception to log errors with exceptions
    """
    loguru.logger._core.handlers[0]._filter = _filter_logs
    logger = loguru.logger.opt(colors=True)
    logger.opt = partial(loguru.logger.opt, colors=True)
    logger.warn = logger.warning
    
    if log_file:
        if not log_file.endswith(".log"):
            log_file = f"{log_file}.log"
        if not os.path.isabs(log_file):
            log_file = str((Settings.basic_settings.LOG_PATH / log_file).resolve())
        logger.add(log_file, colorize=False, filter=_filter_logs)
    
    return logger
```

The `@cached` decorator prevents duplicate handler registration when `build_logger()` is called multiple times with the same parameters.

**Sources:** [libs/chatchat-server/chatchat/utils.py:24-48]()

### Log Filtering

The `_filter_logs()` function in [chatchat/utils.py:13-20]() controls log visibility based on `Settings.basic_settings.log_verbose`:

| Condition | Action |
|-----------|--------|
| `record["level"].no <= 10` and `log_verbose=False` | Hide DEBUG logs |
| `record["level"].no == 40` and `log_verbose=False` | Remove traceback from ERROR logs |

This allows users to enable verbose logging for development/debugging without flooding production logs.

**Sources:** [libs/chatchat-server/chatchat/utils.py:13-20]()

### Using the Logger

Throughout the codebase, modules create loggers by calling `build_logger()`:

```python
from chatchat.utils import build_logger

logger = build_logger()  # Creates logger writing to chatchat.log
logger.info("<green>some message</green>")  # Colorized console output
logger.error("error occurred")  # Logged to file without color
logger.exception("error with traceback")  # Includes exception info if log_verbose=True
```

Example usage in [chatchat/server/knowledge_base/utils.py:23]():

```python
logger = build_logger()
```

**Sources:** [libs/chatchat-server/chatchat/utils.py:25-34](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:23]()

### Log File Locations

Log files are stored in the directory specified by `Settings.basic_settings.LOG_PATH`. The path resolution in [chatchat/utils.py:45]() ensures log files are created relative to this directory:

```python
log_file = str((Settings.basic_settings.LOG_PATH / log_file).resolve())
```

Common log files include:
- `chatchat.log` - General application logs
- `api.log` - API server logs
- `kb.log` - Knowledge base operation logs

**Sources:** [libs/chatchat-server/chatchat/utils.py:42-46]()

### Debugging Techniques

**1. Enable Verbose Logging**

Set `log_verbose: true` in your `basic_settings.yaml` or via CLI:

```bash
chatchat-config basic --verbose true
```

This enables DEBUG level logs and full exception tracebacks.

**2. Use Logger Methods Appropriately**

| Method | Use Case |
|--------|----------|
| `logger.debug()` | Detailed diagnostic information |
| `logger.info()` | General informational messages |
| `logger.warning()` | Warning messages for unexpected but handled situations |
| `logger.error()` | Error messages without exceptions |
| `logger.exception()` | Error messages with full stack traces |

**3. Live Development**

Since the package is installed in editable mode (`pip install -e .`), code changes take effect immediately without reinstallation. Simply restart the server:

```bash
python chatchat/cli.py start -a
```

**4. Debugging Example from Knowledge Base Utils**

The [chatchat/server/knowledge_base/utils.py:191-192]() demonstrates error logging:

```python
msg = f"为文件{file_path}查找加载器{loader_name}时出错：{e}"
logger.error(f"{e.__class__.__name__}: {msg}")
```

This pattern includes the exception class name and a descriptive message for easier debugging.

**Sources:** [libs/chatchat-server/chatchat/utils.py:13-48](), [libs/chatchat-server/chatchat/server/knowledge_base/utils.py:191-192]()

---

## Code Quality and Formatting

### Ruff Configuration

The project uses `ruff` for linting and code formatting, configured in [libs/chatchat-server/pyproject.toml:193-206]():

```toml
[tool.ruff]
exclude = [
    "tests/examples/non-utf8-encoding.py",
    "tests/integration_tests/examples/non-utf8-encoding.py",
]

[tool.ruff.lint]
select = [
    "E",     # pycodestyle
    "F",     # pyflakes
    "I",     # isort (import sorting)
    "T201",  # print statement detection
]
```

The linting rules enforce:
- **E** - PEP 8 style guidelines
- **F** - Logical errors (undefined names, unused imports)
- **I** - Import ordering (isort)
- **T201** - No `print()` statements (use logger instead)

**Sources:** [libs/chatchat-server/pyproject.toml:193-205]()

### Running Code Formatters

Format code before committing:

```bash
cd libs/chatchat-server
make format
```

To format only files changed in your current branch:

```bash
make format_diff
```

These commands run `ruff` to automatically fix import ordering, whitespace, and other style issues.

**Sources:** [docs/contributing/code.md:44-60]()

### Pre-PR Checklist

Before submitting a pull request, ensure:

1. **Code is formatted**: Run `make format`
2. **Linting passes**: Run `ruff check`
3. **Tests pass**: Run `pytest tests/`
4. **Documentation updated**: If adding features, update relevant docs
5. **Type hints added**: Follow existing patterns for type annotations

The CI system automatically runs these checks on pull requests.

**Sources:** [docs/contributing/code.md:1-63]()

---

## Contributing Guidelines

### Fork and Pull Request Workflow

1. **Fork the repository** on GitHub
2. **Clone your fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/Langchain-Chatchat.git
   ```
3. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Make changes** following coding standards
5. **Commit with descriptive messages**:
   ```bash
   git commit -m "Add feature: description of changes"
   ```
6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Submit a pull request** to the `master` branch

Do not commit directly to the master branch unless you are a project maintainer.

**Sources:** [docs/contributing/code.md:1-4](), [docs/contributing/README_dev.md:5]()

### Contribution Requirements

When contributing, follow these guidelines based on the type of change:

| Change Type | Requirements |
|-------------|--------------|
| **New Feature** | Update documentation, add usage examples |
| **Bug Fix** | Add unit test in `tests/unit_tests` or `tests/integration_tests` |
| **Dependency Change** | Update [pyproject.toml:15-146]() and run `poetry update` |
| **Documentation** | Follow existing structure and markdown style |

**Sources:** [docs/contributing/code.md:5-9]()

### Testing Requirements

Add tests for bug fixes when possible. Test files should be placed in:
- `tests/unit_tests/` - Fast, isolated unit tests
- `tests/integration_tests/` - Tests requiring external dependencies

The pytest configuration is in [libs/chatchat-server/pyproject.toml:221-239]():

```toml
[tool.pytest.ini_options]
addopts = "--strict-markers --strict-config --durations=5 --snapshot-warn-unused -svv"
markers = [
    "requires: mark tests as requiring a specific library",
    "scheduled: mark tests to run in scheduled testing",
    "compile: mark placeholder test used to compile integration tests without running them"
]
asyncio_mode = "auto"
```

Run tests with:
```bash
pytest tests/
```

**Sources:** [libs/chatchat-server/pyproject.toml:221-239](), [docs/contributing/code.md:5-10]()

### Code Review Process

1. **CI checks must pass**: GitHub Actions runs formatting, linting, and tests
2. **Maintainer review**: At least one maintainer must approve changes
3. **Address feedback**: Respond to review comments and make requested changes
4. **Merge**: Maintainers will merge approved PRs

Issues with no response for 15 days may be closed.

**Sources:** [docs/contributing/README.md:15-25]()

### Community Support

- **GitHub Issues**: Report bugs or request features using issue templates
- **GitHub Discussions**: Ask questions and discuss ideas
- **Pull Requests**: Contribute code following this guide

For questions about rules, linting, or contribution process, contact the maintainers. The project aims to make contribution accessible, and rules can be adjusted for valuable contributions.

**Sources:** [docs/contributing/README.md:1-33]()

---

## Development Reference

### Updating Dependencies

When dependencies need to be updated:

1. **Edit** [libs/chatchat-server/pyproject.toml:15-146]()
2. **Update lock file**:
   ```bash
   cd libs/chatchat-server
   poetry update
   ```
3. **Test** that the application still works
4. **Commit** both `pyproject.toml` and `poetry.lock`

**Sources:** [docs/contributing/README_dev.md:44-46]()

### Building Distribution Package

To build a wheel package for distribution:

```bash
cd libs/chatchat-server
poetry build
```

This creates distribution files in the `dist/` directory:
- `langchain_chatchat-<version>-py3-none-any.whl`
- `langchain_chatchat-<version>.tar.gz`

**Sources:** [docs/contributing/README_dev.md:48-56]()

### Version Management

The version is defined in two places:
- [libs/chatchat-server/pyproject.toml:3](): `version = "0.3.1.3"`
- [libs/chatchat-server/chatchat/__init__.py:1](): `__version__ = "0.3.1.3"`

Update both when releasing a new version.

**Sources:** [libs/chatchat-server/pyproject.toml:3](), [libs/chatchat-server/chatchat/__init__.py:1]()

### Environment Variables

The [libs/chatchat-server/.env:1]() file sets:

```
PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring
```

This disables the system keyring for Poetry, preventing interactive password prompts during CI/CD or automated setups.

**Sources:** [libs/chatchat-server/.env:1]()

---


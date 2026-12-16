<!-- source: DeepWiki mcp.deepwiki.com · repo viper-framework/viper · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [setup.py](setup.py)
- [tox.ini](tox.ini)
- [viper/common/abstracts.py](viper/common/abstracts.py)
- [viper/common/version.py](viper/common/version.py)
- [viper/core/config.py](viper/core/config.py)
- [viper/core/logger.py](viper/core/logger.py)
- [viper/core/plugins.py](viper/core/plugins.py)
- [viper/core/ui/cmd/__init__.py](viper/core/ui/cmd/__init__.py)
- [viper/core/ui/cmd/about.py](viper/core/ui/cmd/about.py)
- [viper/core/ui/cmd/help.py](viper/core/ui/cmd/help.py)
- [viper/core/ui/cmd/update-modules.py](viper/core/ui/cmd/update-modules.py)
- [viper/core/ui/main.py](viper/core/ui/main.py)

</details>



This guide provides comprehensive information for developers who want to contribute to the Viper framework or extend it with custom functionality. It covers the development environment setup, architectural patterns, plugin development, testing procedures, and contribution workflows.

For information about using Viper's existing analysis capabilities, see [Analysis Modules](#5). For details about the core architecture from a user perspective, see [Core Architecture](#3).

## Development Architecture Overview

Viper follows a modular architecture designed for extensibility. The framework distinguishes between two types of plugins: **Commands** (system operations) and **Modules** (analysis tools), both discovered automatically through filesystem scanning.

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_SETUP["Development Setup"]
        GIT_REPO["viper-framework/viper<br/>GitHub Repository"]
        LOCAL_DEV["Local Development<br/>pip install -e ."]
        VIPER_MODULES["viper-framework/viper-modules<br/>Community Modules"]
    end
    
    subgraph "Plugin Development"
        ABSTRACT_BASE["viper/common/abstracts.py<br/>Command & Module Classes"]
        CMD_DEV["Command Development<br/>viper/core/ui/cmd/"]
        MOD_DEV["Module Development<br/>~/.viper/modules/"]
        PLUGIN_LOADER["viper/core/plugins.py<br/>load_commands() & load_modules()"]
    end
    
    subgraph "Testing & CI"
        TOX_CONFIG["tox.ini<br/>Multi-Python Testing"]
        TRAVIS_CI[".travis.yml<br/>Travis CI Configuration"]
        PYTEST["pytest<br/>Test Framework"]
        PEP8["flake8<br/>Code Style"]
    end
    
    subgraph "Distribution"
        SETUP_PY["setup.py<br/>Package Configuration"]
        VERSION_PY["viper/common/version.py<br/>Version Management"]
        PYPI["PyPI Distribution<br/>viper-framework"]
    end
    
    DEV_SETUP --> GIT_REPO
    GIT_REPO --> LOCAL_DEV
    DEV_SETUP --> VIPER_MODULES
    
    LOCAL_DEV --> ABSTRACT_BASE
    ABSTRACT_BASE --> CMD_DEV
    ABSTRACT_BASE --> MOD_DEV
    CMD_DEV --> PLUGIN_LOADER
    MOD_DEV --> PLUGIN_LOADER
    
    LOCAL_DEV --> TOX_CONFIG
    TOX_CONFIG --> TRAVIS_CI
    TOX_CONFIG --> PYTEST
    TOX_CONFIG --> PEP8
    
    GIT_REPO --> SETUP_PY
    SETUP_PY --> VERSION_PY
    SETUP_PY --> PYPI
```

**Sources:** [setup.py:1-86](), [.travis.yml:1-37](), [tox.ini:1-68](), [viper/common/abstracts.py:1-113](), [viper/core/plugins.py:1-91]()

## Plugin System Architecture

Viper's extensibility is built around two distinct plugin types, each with specific responsibilities and loading mechanisms:

```mermaid
graph TD
    subgraph "Plugin Discovery Process"
        STARTUP["System Startup<br/>viper/core/ui/main.py"]
        LOAD_COMMANDS["load_commands()<br/>viper/core/plugins.py:19"]
        LOAD_MODULES["load_modules()<br/>viper/core/plugins.py:53"]
        WALK_PACKAGES["pkgutil.walk_packages()"]
    end
    
    subgraph "Built-in Commands"
        CMD_PATH["viper/core/ui/cmd/"]
        HELP_CMD["help.py<br/>Help Command"]
        UPDATE_CMD["update-modules.py<br/>UpdateModules Command"]
        ABOUT_CMD["about.py<br/>About Command"]
        OTHER_CMDS["open.py, store.py, find.py<br/>Other Built-in Commands"]
    end
    
    subgraph "External Modules"
        MOD_PATH["~/.viper/modules/<br/>cfg.paths.module_path"]
        COMMUNITY_MODS["Community Modules<br/>git clone viper-modules"]
        CUSTOM_MODS["Custom Modules<br/>User-developed"]
    end
    
    subgraph "Abstract Base Classes"
        COMMAND_CLASS["Command<br/>viper/common/abstracts.py:26"]
        MODULE_CLASS["Module<br/>viper/common/abstracts.py:46"]
        ARGPARSE_PARSER["ArgumentParser<br/>viper/common/abstracts.py:11"]
    end
    
    STARTUP --> LOAD_COMMANDS
    STARTUP --> LOAD_MODULES
    LOAD_COMMANDS --> WALK_PACKAGES
    LOAD_MODULES --> WALK_PACKAGES
    
    LOAD_COMMANDS --> CMD_PATH
    CMD_PATH --> HELP_CMD
    CMD_PATH --> UPDATE_CMD
    CMD_PATH --> ABOUT_CMD
    CMD_PATH --> OTHER_CMDS
    
    LOAD_MODULES --> MOD_PATH
    MOD_PATH --> COMMUNITY_MODS
    MOD_PATH --> CUSTOM_MODS
    
    HELP_CMD --> COMMAND_CLASS
    UPDATE_CMD --> COMMAND_CLASS
    ABOUT_CMD --> COMMAND_CLASS
    OTHER_CMDS --> COMMAND_CLASS
    
    COMMUNITY_MODS --> MODULE_CLASS
    CUSTOM_MODS --> MODULE_CLASS
    
    COMMAND_CLASS --> ARGPARSE_PARSER
    MODULE_CLASS --> ARGPARSE_PARSER
```

**Sources:** [viper/core/plugins.py:19-51](), [viper/core/plugins.py:53-87](), [viper/common/abstracts.py:26-44](), [viper/common/abstracts.py:46-78](), [viper/core/ui/cmd/help.py:1-47](), [viper/core/ui/cmd/update-modules.py:1-60]()

### Command vs Module Distinction

| Aspect | Commands | Modules |
|--------|----------|---------|
| **Location** | `viper/core/ui/cmd/` | `~/.viper/modules/` |
| **Base Class** | `Command` | `Module` |
| **Purpose** | System operations, UI functionality | Analysis tools, file processing |
| **Examples** | `help`, `open`, `store`, `find` | `lief`, `office`, `pe`, `yara` |
| **Loading** | `load_commands()` | `load_modules()` |
| **Distribution** | Built into core framework | Community repository or custom |

## Base Class Implementation

Both plugin types inherit from abstract base classes that provide common functionality:

### Command Base Class

The `Command` class provides the foundation for system operations:

```python
# Key attributes from viper/common/abstracts.py:26-44
class Command(object):
    cmd = ""                    # Command name used in CLI
    description = ""            # Help text description  
    command_line = []          # Command line arguments
    args = None                # Parsed arguments
    authors = []               # Author information
    output = []                # Output log entries
    fs_path_completion = False # Enable file path completion
```

### Module Base Class  

The `Module` class is designed for analysis tools:

```python  
# Key attributes from viper/common/abstracts.py:46-78
class Module(object):
    cmd = ''                   # Module name used in CLI
    description = ''           # Help text description
    command_line = []         # Command line arguments  
    args = None               # Parsed arguments
    authors = []              # Author information
    output = []               # Output log entries
    
    def set_commandline(self, command):  # Set command line args
    def usage(self):                     # Print usage information
    def help(self):                      # Print help information  
    def run(self):                       # Main execution method
```

**Sources:** [viper/common/abstracts.py:26-78]()

## Configuration System for Development

The configuration system provides both global settings and module-specific overrides:

```mermaid
graph LR
    subgraph "Configuration Discovery"
        CONFIG_PATHS["Config Path Priority<br/>1. ./viper.conf<br/>2. ~/.viper/viper.conf<br/>3. /etc/viper/viper.conf"]
        CONFIG_CLASS["Config Class<br/>viper/core/config.py:16"]
        SAMPLE_CONFIG["viper/data/viper.conf.sample<br/>Default Template"]
    end
    
    subgraph "Development Settings"
        MODULE_PATH["paths.module_path<br/>~/.viper/ (default)"]
        HTTP_CLIENT["http_client<br/>Proxy & TLS Settings"]
        LOGGER_CONFIG["Logging Configuration"]
    end
    
    subgraph "Runtime Configuration"
        GLOBAL_CONFIG["__config__<br/>Global Instance"]
        PARSE_HTTP["parse_http_client()<br/>Module-specific Overrides"]
        CONFIG_GET["get(section)<br/>Section Access"]
    end
    
    CONFIG_PATHS --> CONFIG_CLASS
    CONFIG_CLASS --> SAMPLE_CONFIG
    CONFIG_CLASS --> MODULE_PATH
    CONFIG_CLASS --> HTTP_CLIENT
    CONFIG_CLASS --> LOGGER_CONFIG
    
    CONFIG_CLASS --> GLOBAL_CONFIG
    GLOBAL_CONFIG --> PARSE_HTTP
    GLOBAL_CONFIG --> CONFIG_GET
```

**Sources:** [viper/core/config.py:16-189]()

## Testing Infrastructure

Viper uses a comprehensive testing setup with multiple Python versions and code quality checks:

### Tox Configuration

The testing environment supports multiple Python versions and includes style checking:

| Environment | Purpose | Python Versions |
|-------------|---------|-----------------|
| **py34-py37** | Unit tests | 3.4, 3.5, 3.6, 3.7 |
| **pep8** | Code style | All |
| **pytest** | Test runner | All |
| **flake8** | Linting | All |

### CI/CD Pipeline

```mermaid
graph TD
    subgraph "GitHub Integration"
        GITHUB_PUSH["GitHub Push/PR"]
        TRAVIS_TRIGGER["Travis CI Trigger<br/>.travis.yml"]
    end
    
    subgraph "Environment Setup"
        INSTALL_DEPS["System Dependencies<br/>gcc, libssl, ssdeep, etc."]
        INSTALL_PYTHON["Python Dependencies<br/>tox-travis, pip install -e ."]
        UPDATE_MODULES["Update Modules<br/>echo 'update-modules' | viper"]
    end
    
    subgraph "Test Execution"
        RUN_TESTS["tox<br/>Multi-Python Testing"]
        RUN_PEP8["tox -e pep8<br/>Style Checking"]
        TEST_VIPER["echo 'exit' | viper<br/>Basic Functionality"]
    end
    
    GITHUB_PUSH --> TRAVIS_TRIGGER
    TRAVIS_TRIGGER --> INSTALL_DEPS
    INSTALL_DEPS --> INSTALL_PYTHON
    INSTALL_PYTHON --> UPDATE_MODULES
    UPDATE_MODULES --> RUN_TESTS
    RUN_TESTS --> RUN_PEP8
    RUN_PEP8 --> TEST_VIPER
```

**Sources:** [.travis.yml:1-37](), [tox.ini:1-68]()

## Development Workflow

### Setting Up Development Environment

1. **Clone Repository**: `git clone https://github.com/viper-framework/viper.git`
2. **Install in Development Mode**: `pip install -e .`
3. **Update Community Modules**: `echo "update-modules" | viper`
4. **Install Testing Dependencies**: `pip install tox pytest`

### Creating Commands

Built-in commands are created in `viper/core/ui/cmd/` and must inherit from the `Command` class:

```python
# Example structure based on viper/core/ui/cmd/help.py:9-47
from viper.common.abstracts import Command

class MyCommand(Command):
    cmd = "mycmd"
    description = "Description of my command"
    
    def run(self, *args):
        # Command implementation
        self.log("info", "Command executed")
```

### Creating Modules

Analysis modules are placed in `~/.viper/modules/` and inherit from the `Module` class:

```python  
# Example structure based on viper/common/abstracts.py:46-78
from viper.common.abstracts import Module

class MyModule(Module):
    cmd = 'mymodule'
    description = 'Description of my analysis module'
    
    def __init__(self):
        super(MyModule, self).__init__()
        # Add argument parser configuration
        
    def run(self):
        super(MyModule, self).run()
        # Module analysis implementation
```

### Version Management

Version information is centralized in a single location to avoid import dependencies:

- **Version File**: [viper/common/version.py:10-11]()
- **Format**: `__version_info__ = ('2', '0-rc11')`
- **Usage**: Imported by `setup.py` and other components

**Sources:** [viper/common/version.py:1-12](), [setup.py:9](), [viper/core/ui/cmd/help.py:9-47](), [viper/core/ui/cmd/update-modules.py:15-60]()

## Package Distribution

The framework uses `setuptools` for packaging with automatic package discovery:

### Key Distribution Components

| Component | Purpose | Location |
|-----------|---------|----------|
| **Entry Points** | CLI script generation | [setup.py:49-52]() |
| **Package Discovery** | Automatic package inclusion | [setup.py:14-21]() |
| **Dependencies** | Required packages | [setup.py:57-67]() |
| **Package Data** | Non-Python files | [setup.py:23-37]() |

### Dependencies

Core dependencies include:
- `python-magic==0.4.18` - File type detection
- `requests[socks]==2.24.0` - HTTP client with SOCKS support  
- `sqlalchemy==1.3.13` - Database ORM
- `terminaltables==3.1.0` - CLI table formatting
- `pydeep==0.4` - ssdeep fuzzy hashing

**Sources:** [setup.py:40-86]()

---


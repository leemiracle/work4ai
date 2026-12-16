<!-- source: DeepWiki mcp.deepwiki.com · repo viper-framework/viper · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [setup.py](setup.py)
- [tests/core/test_config.py](tests/core/test_config.py)
- [tox.ini](tox.ini)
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



This document provides a comprehensive guide to installing, configuring, and taking your first steps with the Viper framework. It covers the essential setup procedures, initial configuration, and basic usage patterns needed to begin analyzing binary files and malware samples.

For detailed installation instructions and dependency management, see [Installation](#2.1). For comprehensive configuration options and customization, see [Configuration](#2.2).

## Installation Overview

Viper can be installed through multiple methods, with pip installation being the most straightforward approach for most users.

### Quick Installation

The simplest installation method uses pip:

```bash
pip3 install viper-framework
```

This installs the core framework with all essential dependencies defined in [setup.py:57-67]().

### Installation Flow

```mermaid
graph TD
    PIP["pip3 install viper-framework"] --> DEPS["Install Dependencies"]
    DEPS --> ENTRY["Create Console Entry Point"]
    ENTRY --> FIRST_RUN["First Run: viper"]
    
    DEPS --> PYTHON_MAGIC["python-magic==0.4.18"]
    DEPS --> REQUESTS["requests[socks]==2.24.0"]
    DEPS --> SQLALCHEMY["sqlalchemy==1.3.13"]
    DEPS --> OTHER_DEPS["terminaltables, pydeep, rarfile"]
    
    ENTRY --> MAIN_SCRIPT["viper.core.ui.main:main"]
    FIRST_RUN --> CONFIG_INIT["Config.__init__()"]
    CONFIG_INIT --> CONFIG_SEARCH["Search config paths"]
    CONFIG_SEARCH --> CREATE_SAMPLE["Create sample config"]
    CREATE_SAMPLE --> VIPER_DIR["~/.viper/viper.conf"]
```

**Installation and First Run Process**

Sources: [setup.py:49-53](), [setup.py:57-67](), [viper/core/config.py:16-51]()

## First Run Configuration

When Viper starts for the first time, it automatically handles initial configuration setup through the `Config` class.

### Configuration Discovery Process

```mermaid
graph TD
    START["viper command"] --> MAIN["main()"]
    MAIN --> CONFIG_INIT["Config.__init__()"]
    
    CONFIG_INIT --> SEARCH_PATHS["Search config_paths[]"]
    SEARCH_PATHS --> CWD["./viper.conf"]
    SEARCH_PATHS --> HOME["~/.viper/viper.conf"]  
    SEARCH_PATHS --> SYSTEM["/etc/viper/viper.conf"]
    
    CWD --> FOUND{"Config found?"}
    HOME --> FOUND
    SYSTEM --> FOUND
    
    FOUND -->|No| CREATE_LOCAL["Create ~/.viper/"]
    CREATE_LOCAL --> WRITE_SAMPLE["Write viper.conf.sample"]
    WRITE_SAMPLE --> PARSE_CONFIG["ConfigParser.read()"]
    
    FOUND -->|Yes| PARSE_CONFIG
    PARSE_CONFIG --> SET_ATTRIBUTES["setattr() for sections"]
    SET_ATTRIBUTES --> MODULE_PATH["Set default module_path"]
    MODULE_PATH --> CONSOLE["console.Console.start()"]
```

**Configuration Discovery and Initialization**

The configuration system searches for `viper.conf` in multiple locations with the following priority:
1. Current working directory: `./viper.conf`
2. User home directory: `~/.viper/viper.conf`
3. System directory: `/etc/viper/viper.conf`

If no configuration file exists, Viper creates the `~/.viper` directory and writes a default configuration from the embedded sample.

Sources: [viper/core/config.py:24-51](), [viper/core/ui/main.py:16-48]()

## Initial Setup Steps

### 1. Update Community Modules

After installation, update the community modules to access the full range of analysis capabilities:

```bash
viper
> update-modules
```

The `update-modules` command clones or updates the community module repository:

```mermaid
graph TD
    CMD["update-modules command"] --> UPDATE_CLASS["UpdateModules.run()"]
    UPDATE_CLASS --> MODULE_PATH["cfg.paths.module_path"]
    MODULE_PATH --> CHECK_EXISTS{"modules/ exists?"}
    
    CHECK_EXISTS -->|Yes| GIT_PULL["git pull"]
    CHECK_EXISTS -->|No| GIT_CLONE["git clone viper-modules.git"] 
    
    GIT_PULL --> SUBMODULE_INIT["git submodule init"]
    GIT_CLONE --> SUBMODULE_INIT
    SUBMODULE_INIT --> SUBMODULE_UPDATE["git submodule update"]
    SUBMODULE_UPDATE --> PIP_INSTALL["pip3 install -r requirements.txt"]
    PIP_INSTALL --> RESTART["Restart viper"]
```

**Module Update Process**

The `UpdateModules` command handles downloading and installing community-contributed analysis modules from the GitHub repository at `https://github.com/viper-framework/viper-modules`.

Sources: [viper/core/ui/cmd/update-modules.py:15-60]()

### 2. Verify Installation

Use the `about` command to verify your installation and view system information:

```bash
> about
```

This displays:
- Viper version and Python version
- Configuration file location  
- Active project and storage paths
- Module path and database location

Sources: [viper/core/ui/cmd/about.py:15-54]()

## Basic Usage Workflow

### Console Interface Overview

Viper's primary interface is the interactive console, which provides access to both built-in commands and analysis modules.

```mermaid
graph TD
    CONSOLE_START["Console.start()"] --> COMMAND_INPUT["User Input"]
    COMMAND_INPUT --> PARSE["Command Parsing"]
    
    PARSE --> BUILTIN{"Built-in Command?"}
    PARSE --> MODULE{"Analysis Module?"}
    
    BUILTIN -->|Yes| LOAD_COMMANDS["load_commands()"]
    MODULE -->|Yes| LOAD_MODULES["load_modules()"]
    
    LOAD_COMMANDS --> CMD_CLASSES["Command Classes"]
    LOAD_MODULES --> MODULE_CLASSES["Module Classes"]
    
    CMD_CLASSES --> HELP_CMD["Help.run()"]
    CMD_CLASSES --> OPEN_CMD["Open.run()"]
    CMD_CLASSES --> STORE_CMD["Store.run()"]
    
    MODULE_CLASSES --> LIEF_MOD["modules.lief"]
    MODULE_CLASSES --> PE_MOD["modules.pe"]
    MODULE_CLASSES --> OFFICE_MOD["modules.office"]
```

**Command and Module Loading System**

The console system dynamically loads commands from `viper.core.ui.cmd` and modules from the configured `module_path`.

Sources: [viper/core/plugins.py:19-91](), [viper/core/ui/cmd/help.py:9-47]()

### Essential Commands

| Command | Purpose | Class |
|---------|---------|-------|
| `help` | List available commands and modules | `Help` |
| `about` | Show system information | `About` |
| `update-modules` | Download community modules | `UpdateModules` |
| `open` | Load a file for analysis | `Open` |
| `projects` | Manage project workspaces | `Projects` |

### First Analysis Session

1. **Start Viper**: Run `viper` from command line
2. **Create/Open Project**: Use project isolation for different analysis tasks
3. **Open Sample**: Load a binary file using `open /path/to/file`
4. **Run Analysis**: Execute modules like `pe`, `lief`, or `yarascan`
5. **Store Results**: Save analysis results and metadata

## Configuration Essentials

The default configuration provides sensible defaults for most use cases. Key configuration sections include:

- **paths**: Storage and module locations
- **database**: Database connection settings
- **modules**: Module behavior configuration
- **http_client**: Proxy and TLS settings for external connections

The configuration uses Python's `ConfigParser` with automatic type detection for boolean and integer values.

Sources: [viper/core/config.py:52-79]()

## Next Steps

After completing the initial setup:

1. Explore the available analysis modules using `help`
2. Create dedicated projects for different analysis tasks
3. Import sample files and begin analysis
4. Customize configuration for your specific environment

For detailed command usage, see [Command Line Interface](#4.1). For information about analysis capabilities, see [Analysis Modules](#5).

---


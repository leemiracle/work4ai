<!-- source: DeepWiki mcp.deepwiki.com · repo Fadi002/de4py · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.json](config/config.json)
- [config/config.py](config/config.py)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for installing and configuring de4py, an advanced Python deobfuscator and analysis tool. For information about the tool's features and capabilities, see [Overview](#1).

## System Requirements

Before installing de4py, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Operating System | Windows (primary support) |
| Python Version | Python 3.7 or higher |
| Disk Space | Minimum 100MB for installation |
| Additional | Administrator privileges for some features like process monitoring |

```mermaid
flowchart LR
    subgraph "Pre-Installation Requirements"
        direction TB
        OS["Windows OS"] --> Python["Python 3.7+"]
        Python --> AdminRights["Admin Rights"]
        AdminRights --> Dependencies["Required Dependencies"]
    end
```

Sources: [README.md:7-10]()

## Installation Process

### Step 1: Clone the Repository

```bash
git clone https://github.com/Fadi002/de4py.git
cd de4py
```

### Step 2: Install Dependencies

De4py requires several Python packages to function properly. These dependencies are listed in the requirements.txt file and can be installed using pip:

```bash
pip install -r requirements.txt
```

The required dependencies include:

```mermaid
graph TD
    subgraph "De4py Dependencies"
        requests["requests"] --- Network["Network Communication"]
        eel["eel"] --- GUI["Web-based GUI"]
        jinja2["eel[jinja2]"] --- Templates["HTML Templates"]
        psutil["psutil"] --- Process["Process Management"]
        pyinstaller["pyinstaller"] --- Packaging["Executable Generation"]
        py2exe["py2exe"] --- WindowsPkg["Windows Packaging Alternative"]
        pycryptodome["pycryptodome"] --- Crypto["Cryptography Functions"]
        colorama["colorama"] --- ConsoleColors["Command-Line Colors"]
        xdis["xdis"] --- Disassembly["Python Bytecode Disassembly"]
        pypresence["pypresence"] --- Discord["Discord Rich Presence"]
    end
```

Sources: [requirements.txt:1-10]()

### Step 3: Verify Installation

To verify that de4py has been installed correctly, run the main script:

```bash
python main.py
```

This should launch the application in the default mode (GUI or CLI based on your configuration).

## Configuration System

De4py uses a JSON-based configuration system to manage its settings. The main configuration file is located at `config/config.json`.

### Configuration File Overview

The configuration system is managed by the `config.py` module, which provides functions to read and update the configuration:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigJSON["config.json"] --> ConfigPY["config.py"]
        ConfigPY --> Application["De4py Application"]
        
        subgraph "Config Functions"
            GetConfig["get_config()"]
            UpdateJSON["update_json(key, value)"]
        end
        
        ConfigPY --- GetConfig
        ConfigPY --- UpdateJSON
    end
```

Sources: [config/config.py:1-25]()

### Configuration Options

The following configuration options are available:

| Option | Description | Default Value |
|--------|-------------|---------------|
| `__VERSION__` | Current version of de4py | (e.g., "V1.2.9") |
| `__CHANGELOG_URL__` | URL to fetch changelog information | GitHub raw content URL |
| `__VERSION_URL__` | URL to check for updates | GitHub raw content URL |
| `__RPC__` | Enable/disable Discord Rich Presence | `true` |
| `__STEALTH_TITLE__` | Hide application title in window | `true` |
| `__LOAD_PLUGINS__` | Enable/disable plugin system | `true` |
| `__BUILD_NUM__` | Build identifier | (e.g., "20240501-1.2.9-stable-de4py") |

Sources: [config/config.json:1-9](), [config/config.py:18-25]()

### Changing Configuration Settings

You can modify the configuration in two ways:

1. **Directly edit the JSON file:**
   Open `config/config.json` with a text editor and modify the values.

2. **Using the configuration API:**
   The `update_json()` function in `config/config.py` allows you to programmatically update configuration values:

```python
from config.config import update_json

# For example, to disable Discord Rich Presence:
update_json("__RPC__", False)
```

## Initial Setup

After installation, follow these steps to get started with de4py:

### First Run

1. Launch de4py using `python main.py`
2. The application will start with either the GUI or CLI interface based on your configuration
3. For GUI mode, a web-based interface will open in your default browser
4. For CLI mode, you'll see command options in your terminal

### Plugin System Setup

De4py supports plugins for custom themes and deobfuscators. To use plugins:

1. Ensure `__LOAD_PLUGINS__` is set to `true` in your configuration
2. Place plugin files in the appropriate directories (refer to [Plugin System](#5.1) for details)
3. Restart de4py to load the plugins

```mermaid
flowchart TD
    subgraph "Plugin System Initialization"
        Config["Configuration File"] -->|"__LOAD_PLUGINS__: true"| PluginLoader["Plugin Loader"]
        PluginLoader --> ThemePlugins["Theme Plugins"]
        PluginLoader --> DeobfPlugins["Custom Deobfuscator Plugins"]
        ThemePlugins --> GUI["GUI System"]
        DeobfPlugins --> DeobfuscatorEngine["Deobfuscator Engine"]
    end
```

### Application Structure

After installation, your de4py directory will have the following structure:

```mermaid
graph TD
    subgraph "De4py Directory Structure"
        Root["de4py/"] --> Config["config/"]
        Root --> Web["web/"]
        Root --> Core["core/"]
        Root --> Deobfuscator["deobfuscator/"]
        Root --> API["api/"]
        Root --> Pyshell["pyshell/"]
        
        Config --> ConfigPY["config.py"]
        Config --> ConfigJSON["config.json"]
        
        Web --> Templates["templates/"]
        Web --> Static["static/"]
        
        Core --> CoreModules["Core functionality modules"]
        
        Deobfuscator --> DeobfEngines["Deobfuscation engines"]
        
        API --> APIModules["API interfaces"]
        
        Pyshell --> NativeInjector["NativeInjector.exe"]
        Pyshell --> DLL["pyshell.dll"]
    end
```

## Troubleshooting Common Issues

### Missing Dependencies
If you encounter errors about missing modules, ensure you've installed all dependencies:
```bash
pip install -r requirements.txt --upgrade
```

### Permission Issues
For features that require system access (like process monitoring), ensure you're running de4py with administrator privileges.

### Configuration File Not Found
If the application reports that the configuration file is missing, ensure you're running the application from the project root directory.

### GUI Not Opening
If the web-based GUI doesn't open automatically, check if your default browser is working correctly. You can also try accessing the interface manually at `http://localhost:8000`.

Sources: [README.md:1-89](), [config/config.py:1-25](), [requirements.txt:1-10](), [config/config.json:1-9]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-ida · page 10 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides comprehensive installation and setup instructions for the FLARE IDA Pro Scripts and Plugins toolkit. The guide covers deploying the complete reverse engineering toolkit into IDA Pro environments, including plugin installation, Python module configuration, and dependency management.

For information about using specific tools after installation, see the individual tool documentation pages listed in the table of contents. For an overview of all available tools, see [Overview](#1).

## Prerequisites and Dependencies

The FLARE toolkit requires specific software components and Python packages to function correctly within the IDA Pro environment.

### Required Software

| Component | Version | Purpose |
|-----------|---------|---------|
| IDA Pro | 7.0+ | Core disassembly platform |
| Python | 3.6+ | IDAPython scripting support |
| PyQt5 | 5.x | User interface components |

### External Dependencies

The toolkit integrates with several external frameworks that must be installed separately:

| Dependency | Required For | Installation Method |
|------------|--------------|-------------------|
| flare-emu | String recovery, emulation | `pip install flare-emu` |
| Vivisect | Stack string analysis | `pip install vivisect` |
| Unicorn Engine | Code emulation | `pip install unicorn-engine` |

```mermaid
graph TB
    subgraph "System Requirements"
        IDA_PRO["IDA Pro 7.0+"]
        PYTHON["Python 3.6+"]
        PYQT["PyQt5"]
    end
    
    subgraph "External Dependencies"
        FLARE_EMU["flare-emu"]
        VIVISECT["Vivisect"]
        UNICORN["Unicorn Engine"]
    end
    
    subgraph "FLARE Toolkit Components"
        PLUGINS["Plugin Files"]
        PYTHON_MODULES["Python Modules"]
        DATABASES["Hash Databases"]
        CONFIG_FILES["Configuration Files"]
    end
    
    IDA_PRO --> PLUGINS
    PYTHON --> PYTHON_MODULES
    PYQT --> PLUGINS
    
    FLARE_EMU --> PYTHON_MODULES
    VIVISECT --> PYTHON_MODULES
    UNICORN --> PYTHON_MODULES
    
    PLUGINS --> IDA_PRO
    PYTHON_MODULES --> IDA_PRO
```

Sources: [README.md:1-78]()

## Installation Directory Structure

The FLARE toolkit uses a specific directory structure that aligns with IDA Pro's plugin and Python module organization.

### Target Installation Layout

```mermaid
graph TB
    subgraph "IDA Pro Installation Directory"
        IDA_ROOT["IDA Pro Root Directory"]
        
        subgraph "plugins/"
            SHELLCODE_PLUGIN["shellcode_hashes_search_plugin.py"]
            STRUCT_PLUGIN["struct_typer_plugin.py"]
            STACK_PLUGIN["stackstrings_plugin.py"]
            CALLEE_PLUGIN["apply_callee_type_plugin.py"]
        end
        
        subgraph "python/"
            FLARE_MODULE["flare/"]
            JAYUTILS["jayutils/"]
            MYKUTILS["mykutils/"]
            SEGHELPER["seghelper/"]
        end
        
        subgraph "python/flare/"
            SHELLCODE_MOD["shellcode_hash_search.py"]
            IRONSTRINGS["ironstrings/"]
            CODE_GRAFTER["code_grafter.py"]
            STRUCT_TYPER["struct_typer.py"]
        end
    end
    
    IDA_ROOT --> plugins
    IDA_ROOT --> python
    python --> FLARE_MODULE
    FLARE_MODULE --> SHELLCODE_MOD
    FLARE_MODULE --> IRONSTRINGS
    FLARE_MODULE --> CODE_GRAFTER
```

Sources: [README.md:4-9]()

## Plugin Installation

The plugin files provide the user interface integration with IDA Pro's menu system and must be installed in the plugins directory.

### Plugin Directory Setup

Copy all plugin files from the repository's `plugins/` directory to your IDA Pro plugins folder:

**Windows:**
```
%PROGRAMFILES%\IDA\plugins\
```

**Linux/macOS:**
```
/opt/ida/plugins/
```

### Core Plugin Files

| Plugin File | Menu Location | Functionality |
|-------------|---------------|---------------|
| `shellcode_hashes_search_plugin.py` | Edit → Plugins → Shellcode Hashes | Hash-based API identification |
| `struct_typer_plugin.py` | Edit → Plugins → Struct Typer | Automated structure typing |
| `stackstrings_plugin.py` | Edit → Plugins → StackStrings | Manual string construction recovery |
| `apply_callee_type_plugin.py` | Edit → Plugins → ApplyCalleeType | Indirect call type application |

```mermaid
graph LR
    subgraph "IDA Pro Menu System"
        EDIT_MENU["Edit Menu"]
        PLUGINS_SUBMENU["Plugins Submenu"]
    end
    
    subgraph "Plugin Entry Points"
        SHELLCODE_ENTRY["shellcode_hashes_search_plugin.py"]
        STRUCT_ENTRY["struct_typer_plugin.py"]
        STACK_ENTRY["stackstrings_plugin.py"]
        CALLEE_ENTRY["apply_callee_type_plugin.py"]
    end
    
    subgraph "Core Logic Modules"
        SHELLCODE_CORE["flare.shellcode_hash_search"]
        STRUCT_CORE["flare.struct_typer"]
        STACK_CORE["flare.stackstrings"]
        CALLEE_CORE["flare.apply_callee_type"]
    end
    
    EDIT_MENU --> PLUGINS_SUBMENU
    PLUGINS_SUBMENU --> SHELLCODE_ENTRY
    PLUGINS_SUBMENU --> STRUCT_ENTRY
    PLUGINS_SUBMENU --> STACK_ENTRY
    PLUGINS_SUBMENU --> CALLEE_ENTRY
    
    SHELLCODE_ENTRY --> SHELLCODE_CORE
    STRUCT_ENTRY --> STRUCT_CORE
    STACK_ENTRY --> STACK_CORE
    CALLEE_ENTRY --> CALLEE_CORE
```

Sources: [README.md:4-6]()

## Python Module Installation

The Python modules contain the core functionality and can be installed using one of two methods.

### Method 1: Direct Copy Installation

Copy the entire `python/` directory contents to your IDA Pro Python folder:

**Windows:**
```
%PROGRAMFILES%\IDA\python\
```

**Linux/macOS:**
```
/opt/ida/python/
```

### Method 2: PYTHONPATH Configuration

Alternatively, add the repository's `python/` directory to your `PYTHONPATH` environment variable:

**Windows:**
```cmd
set PYTHONPATH=%PYTHONPATH%;C:\path\to\flare-ida\python
```

**Linux/macOS:**
```bash
export PYTHONPATH=$PYTHONPATH:/path/to/flare-ida/python
```

### Module Structure Verification

After installation, verify the module structure is accessible from IDAPython:

```python
import flare.shellcode_hash_search
import flare.struct_typer
import jayutils
import mykutils
```

Sources: [README.md:8-9]()

## Database and Configuration Setup

Several tools require additional database files and configuration to function properly.

### Shellcode Hash Databases

The shellcode hash search functionality requires pre-computed hash databases:

| Database File | Location | Purpose |
|---------------|----------|---------|
| `sc_hashes.db` | `shellcode_hashes/` | API function name hashes |
| Custom databases | User-defined | Organization-specific hashes |

### MSDN Annotation Data

The MSDN annotation system requires XML data files:

| File Type | Purpose | Location |
|-----------|---------|----------|
| `*.xml` | API documentation | Same directory as script |
| Configuration files | Annotation settings | Same directory as script |

```mermaid
graph TB
    subgraph "Configuration Files"
        HASH_DB[("sc_hashes.db")]
        MSDN_XML[("msdn_data.xml")]
        CONFIG_FILES[("*.config")]
    end
    
    subgraph "Core Modules"
        SHELLCODE_SEARCH["shellcode_hash_search.py"]
        MSDN_ANNOTATOR["annotate_IDB_MSDN.py"]
        STRUCT_TYPER["struct_typer.py"]
    end
    
    subgraph "Generated Outputs"
        IDA_COMMENTS["IDA Comments"]
        STRUCTURE_TYPES["Structure Types"]
        API_ANNOTATIONS["API Annotations"]
    end
    
    HASH_DB --> SHELLCODE_SEARCH
    MSDN_XML --> MSDN_ANNOTATOR
    CONFIG_FILES --> STRUCT_TYPER
    
    SHELLCODE_SEARCH --> API_ANNOTATIONS
    MSDN_ANNOTATOR --> IDA_COMMENTS
    STRUCT_TYPER --> STRUCTURE_TYPES
```

Sources: [README.md:13-16](), [README.md:37-48]()

## Verification and Testing

After installation, verify that all components are properly configured and accessible.

### Plugin Verification

1. Launch IDA Pro
2. Navigate to **Edit → Plugins**
3. Verify the following plugins appear in the menu:
   - Shellcode Hashes
   - Struct Typer
   - StackStrings
   - ApplyCalleeType

### Module Import Testing

Test Python module accessibility in the IDAPython console:

```python
# Test core modules
import flare.shellcode_hash_search
import flare.struct_typer
import flare.ironstrings

# Test utility modules  
import jayutils
import mykutils
import seghelper

# Test external dependencies
import vivisect
import unicorn
```

### Functionality Testing

| Tool | Test Method | Expected Result |
|------|-------------|-----------------|
| Shellcode Hashes | Load plugin, search for hashes | Hash identification dialog |
| Struct Typer | Apply to structure member | Type application success |
| StackStrings | Run on function | String recovery results |
| MSDN Annotator | Execute script | API documentation added |

```mermaid
graph TD
    subgraph "Verification Steps"
        PLUGIN_CHECK["Plugin Menu Verification"]
        IMPORT_TEST["Module Import Testing"]
        FUNC_TEST["Functionality Testing"]
    end
    
    subgraph "Success Indicators"
        MENU_ITEMS["Plugins in Edit Menu"]
        IMPORT_SUCCESS["No Import Errors"]
        TOOL_EXECUTION["Tool Execution Success"]
    end
    
    subgraph "Common Issues"
        MISSING_DEPS["Missing Dependencies"]
        PATH_ERRORS["Python Path Issues"]
        VERSION_CONFLICTS["Version Conflicts"]
    end
    
    PLUGIN_CHECK --> MENU_ITEMS
    IMPORT_TEST --> IMPORT_SUCCESS
    FUNC_TEST --> TOOL_EXECUTION
    
    PLUGIN_CHECK --> PATH_ERRORS
    IMPORT_TEST --> MISSING_DEPS
    FUNC_TEST --> VERSION_CONFLICTS
```

Sources: [README.md:39-48]()

## Troubleshooting Common Issues

### Missing Plugin Menu Items

**Cause:** Plugin files not in correct directory or Python path issues
**Solution:** Verify plugin files are in `%PROGRAMFILES%\IDA\plugins\` and Python modules are accessible

### Import Errors

**Cause:** Missing external dependencies or incorrect Python path
**Solution:** Install required packages using pip and verify PYTHONPATH configuration

### Database Access Errors

**Cause:** Missing or corrupted database files
**Solution:** Verify database files are present and regenerate if necessary using provided scripts

### Permission Issues

**Cause:** Insufficient write permissions for IDA directories
**Solution:** Run IDA Pro with administrator privileges or adjust directory permissions

Sources: [README.md:1-78]()
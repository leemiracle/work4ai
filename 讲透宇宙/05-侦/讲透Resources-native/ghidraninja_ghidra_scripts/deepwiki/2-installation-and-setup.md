<!-- source: DeepWiki mcp.deepwiki.com · repo ghidraninja/ghidra_scripts · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document covers the installation and configuration of the Ghidra Ninja scripts collection, including setup of external tool dependencies and integration with Ghidra's Script Manager. For information about specific script functionality, see [Core Scripts](#3). For development environment setup, see [Development Environment](#5.1).

## Prerequisites and System Requirements

Before installing Ghidra Ninja scripts, ensure you have the following components available:

| Component | Purpose | Required By |
|-----------|---------|-------------|
| Ghidra Software Reverse Engineering Suite | Host platform for script execution | All scripts |
| System PATH access | External tool execution | Scripts requiring CLI tools |
| Write permissions | Script directory configuration | Installation process |

**Installation Workflow**

```mermaid
flowchart TD
    START["Start Installation"] --> CLONE["Clone Repository"]
    CLONE --> GHIDRA_CONFIG["Configure Ghidra Script Manager"]
    GHIDRA_CONFIG --> ADD_PATH["Add Repository Path to Script Directories"]
    ADD_PATH --> VERIFY_CATEGORY["Verify 'Ghidra Ninja' Category Appears"]
    VERIFY_CATEGORY --> INSTALL_DEPS["Install External Tool Dependencies"]
    INSTALL_DEPS --> VERIFY_TOOLS["Verify Tools in System PATH"]
    VERIFY_TOOLS --> COMPLETE["Installation Complete"]
    
    INSTALL_DEPS --> BINWALK_INSTALL["Install binwalk"]
    INSTALL_DEPS --> YARA_INSTALL["Install yara"]
    INSTALL_DEPS --> SWIFT_INSTALL["Install swift toolchain"]
    
    BINWALK_INSTALL --> VERIFY_TOOLS
    YARA_INSTALL --> VERIFY_TOOLS
    SWIFT_INSTALL --> VERIFY_TOOLS
```

Sources: [README.md:4-6]()

## Ghidra Script Manager Configuration

The Ghidra Ninja scripts integrate with Ghidra's built-in Script Manager through directory registration. This process makes the scripts available in Ghidra's user interface under a dedicated category.

### Adding Script Directory

1. Open Ghidra Script Manager
2. Click the "Script Directories" icon in the toolbar
3. Add the checked out repository path to the script directories list
4. Scripts will appear in the "Ghidra Ninja" category

**Script Manager Integration**

```mermaid
flowchart LR
    REPO["Repository Path"] --> SCRIPT_MGR["Ghidra Script Manager"]
    SCRIPT_MGR --> SCRIPT_DIRS["Script Directories Configuration"]
    SCRIPT_DIRS --> GHIDRA_NINJA["Ghidra Ninja Category"]
    
    GHIDRA_NINJA --> BINWALK_PY["binwalk.py"]
    GHIDRA_NINJA --> YARA_PY["yara.py"]
    GHIDRA_NINJA --> SWIFT_DEMANGLER_PY["swift_demangler.py"]
    GHIDRA_NINJA --> GOLANG_RENAMER_PY["golang_renamer.py"]
    GHIDRA_NINJA --> EXPORT_GAMEBOY_ROM_PY["export_gameboy_rom.py"]
    GHIDRA_NINJA --> YARASEARCH_PY["YaraSearch.py"]
```

Sources: [README.md:4-6]()

## External Tool Dependencies

Several scripts require external command-line tools to be available in the system PATH. These dependencies enable integration with specialized analysis tools that complement Ghidra's capabilities.

### Required External Tools

| Tool | Script Dependencies | Installation Requirement |
|------|-------------------|-------------------------|
| `binwalk` | `binwalk.py` | Must be in `$PATH` |
| `yara` | `yara.py`, `YaraSearch.py` | Must be in `$PATH` |
| `swift` | `swift_demangler.py` | Must be in `$PATH` |

### Tool-Specific Requirements

**binwalk Integration**
- Required for firmware analysis functionality
- Used by `binwalk.py` for embedded file detection
- Results integrated as Ghidra bookmarks

**YARA Integration**  
- Required for cryptographic pattern detection
- Used by `yara.py` with bundled `yara-crypto.yar` rules
- Used by `YaraSearch.py` for custom pattern searches

**Swift Toolchain Integration**
- Required for Swift symbol demangling
- Used by `swift_demangler.py` for function name recovery
- Integrates demangled names as function comments and names

**External Tool Dependency Tree**

```mermaid
graph TD
    SYSTEM_PATH["System PATH Environment"] --> BINWALK_CMD["binwalk command"]
    SYSTEM_PATH --> YARA_CMD["yara command"] 
    SYSTEM_PATH --> SWIFT_CMD["swift command"]
    
    BINWALK_CMD --> BINWALK_PY["binwalk.py"]
    YARA_CMD --> YARA_PY["yara.py"]
    YARA_CMD --> YARASEARCH_PY["YaraSearch.py"]
    SWIFT_CMD --> SWIFT_DEMANGLER_PY["swift_demangler.py"]
    
    YARA_CRYPTO_YAR["yara-crypto.yar"] --> YARA_PY
    GHIDRA_NINJA_HELPERS["ghidra_ninja_helpers.py"] --> YARASEARCH_PY
    
    BINWALK_PY --> GHIDRA_BOOKMARKS["Ghidra Bookmarks"]
    YARA_PY --> GHIDRA_BOOKMARKS
    YARASEARCH_PY --> GHIDRA_BOOKMARKS
    SWIFT_DEMANGLER_PY --> GHIDRA_FUNCTIONS["Ghidra Function Names"]
    SWIFT_DEMANGLER_PY --> GHIDRA_COMMENTS["Ghidra Comments"]
```

Sources: [README.md:10](), [README.md:22](), [README.md:30]()

## Installation Verification

After completing the installation and dependency setup, verify the installation by checking the following:

### Script Availability Verification

1. Open Ghidra Script Manager
2. Confirm "Ghidra Ninja" category is visible
3. Verify expected scripts are listed in the category

### External Tool Verification

Test external tool availability by running these commands in your system terminal:

```bash
# Test binwalk availability
binwalk --help

# Test yara availability  
yara --help

# Test swift availability (if using swift_demangler.py)
swift --help
```

### Functional Testing

Run a simple test with one of the scripts:
1. Load a binary file in Ghidra
2. Execute `yara.py` from the Ghidra Ninja category
3. Verify the script executes without PATH-related errors
4. Check for expected output (bookmarks or comments depending on the script)

Sources: [README.md:4-6](), [README.md:10](), [README.md:22](), [README.md:30]()

---


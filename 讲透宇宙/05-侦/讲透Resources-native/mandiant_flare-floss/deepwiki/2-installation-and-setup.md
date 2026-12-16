<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [doc/installation.md](doc/installation.md)
- [doc/test.md](doc/test.md)
- [doc/theory.md](doc/theory.md)
- [doc/usage.md](doc/usage.md)
- [floss/version.py](floss/version.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)
- [tests/test_buf_filled_with.py](tests/test_buf_filled_with.py)
- [tests/test_memdiff.py](tests/test_memdiff.py)

</details>



This document provides detailed instructions for installing and setting up FLARE-FLOSS (FLARE Obfuscated String Solver), a tool designed to automatically extract obfuscated strings from malware binaries. For information about using FLOSS after installation, see [Command Line Interface](#8).

## Installation Methods Overview

FLARE-FLOSS can be installed in three different ways, depending on your needs:

```mermaid
flowchart TD
    User["User"] --> Decision{"Choose Installation Method"}
    
    Decision --> Method1["Method 1: Standalone Executable"]
    Decision --> Method2["Method 2: Python Package"]
    Decision --> Method3["Method 3: Source Code"]
    
    Method1 --> Download["Download prebuilt binary from GitHub releases"]
    Method2 --> PipInstall["Install via pip: 'pip install flare-floss'"]
    Method3 --> GitClone["Clone repository and install in development mode"]
    
    Download --> Ready1["Ready to use\nNo dependencies needed"]
    PipInstall --> Ready2["Ready to use\nAs Python module or CLI tool"]
    GitClone --> DevSetup["Install development dependencies\nand set up pre-commit hooks"]
    DevSetup --> Ready3["Ready for development\nand contribution"]
    
    style Method1 stroke-width:2px
    style Method2 stroke-width:2px
    style Method3 stroke-width:2px
```

Sources: [doc/installation.md:4-10](), [README.md:46-51]()

## System Requirements

Before installing FLARE-FLOSS, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Python Version | Python 3.10 or newer |
| Operating System | Windows, macOS, or Linux (standalone executables available for all platforms) |
| Disk Space | Minimal (~20MB for standalone binary, ~100MB with dependencies for dev setup) |

Sources: [pyproject.toml:34](), [doc/installation.md:35-36]()

## Method 1: Using FLOSS Standalone

The simplest way to use FLOSS is to download a prebuilt standalone executable.

### Download and Installation

1. Visit the [GitHub releases page](https://github.com/mandiant/flare-floss/releases)
2. Download the appropriate executable for your platform:
   - `floss.exe` for Windows
   - `floss` for Linux
   - `floss_macos` for macOS
3. (Optional) Place the executable in a directory that's in your system's PATH

### Platform-Specific Considerations

#### macOS

On macOS Catalina or newer, Gatekeeper will block execution of the standalone binary by default. To resolve this:

1. Try to execute the binary in terminal once (it will be blocked)
2. Go to System Preferences → Security & Privacy → General
3. Click "Allow anyway" for the FLOSS application

Sources: [doc/installation.md:12-26]()

## Method 2: Using FLOSS as a Python Library

If you want to use FLOSS as a Python library in your own scripts or integrate it into other tools, you can install it via pip.

```mermaid
flowchart LR
    Start["Python ≥ 3.10"] --> PipInstall["pip install flare-floss"]
    PipInstall --> Use["Use in Python scripts\nor via command line"]
    Use --> Script["import floss\n...\nstrings = floss.extract_strings(binary)"]
    Use --> CLI["floss malware.exe"]
    
    style Start stroke-width:2px
    style PipInstall stroke-width:2px
```

### Installation Steps

1. Ensure you have Python 3.10 or newer installed
2. Install FLOSS using pip:
   ```
   pip install flare-floss
   ```
3. Verify the installation by running:
   ```
   floss --version
   ```

### Using FLOSS in Python Scripts

Once installed, you can import and use FLOSS in your Python scripts:

```python
import floss
# Use FLOSS functionality in your scripts
```

Sources: [doc/installation.md:28-57](), [pyproject.toml:34]()

## Method 3: Installing from Source Code

If you want to contribute to FLOSS or modify its source code, you should install it from source.

```mermaid
flowchart TD
    Clone["git clone https://github.com/mandiant/flare-floss.git"] --> InstallDeps["Install dependencies:\npip install -r requirements.txt"]
    InstallDeps --> InstallEditable["Install in editable mode:\npip install -e /path/to/floss"]
    InstallEditable --> DevMode["Development mode:\npip install -e /path/to/floss[dev]"]
    DevMode --> PreCommit["Set up pre-commit hooks:\npre-commit install"]
    PreCommit --> Ready["Ready for development"]
    
    style Clone stroke-width:2px
    style InstallDeps stroke-width:2px
```

### Cloning the Repository

```
git clone https://github.com/mandiant/flare-floss.git /local/path/to/src
```

For including test files:
```
git clone --recurse-submodules https://github.com/mandiant/flare-floss.git /local/path/to/src
```

### Installing Dependencies

Install the pinned dependencies from `requirements.txt`:

```
pip install -r requirements.txt
```

### Installing in Editable Mode

Install FLOSS in editable mode, which allows you to modify the code and see changes immediately:

```
pip install -e /local/path/to/src
```

### Development Dependencies

To install all testing and development dependencies:

```
pip install -e /local/path/to/src[dev]
```

Sources: [doc/installation.md:59-102](), [pyproject.toml:121-135]()

## Development Tools and Best Practices

FLOSS uses several tools to ensure code quality:

| Tool | Purpose |
|------|---------|
| pre-commit | Automatically runs linters before committing |
| black | Code formatter |
| isort | Import sorter |
| mypy | Type checker |
| pytest | Testing framework |

### Setting Up Pre-commit Hooks

```
pre-commit install --hook-type pre-commit
pre-commit install --hook-type pre-push
```

### Running Tests

To verify your installation and ensure everything works correctly, run the tests:

```
pytest
```

Sources: [doc/installation.md:115-148](), [pyproject.toml:121-135](), [doc/test.md:5-9]()

## Building Standalone Executables

If you want to build a standalone executable from your modified source code:

1. Install pyinstaller:
   ```
   pip install pyinstaller
   ```
   
2. Build the standalone executable:
   ```
   pyinstaller .github/pyinstaller/floss.spec
   ```
   
3. The resulting executable will be located in the `./dist/` directory

Sources: [doc/installation.md:150-168](), [pyproject.toml:136-140]()

## FLOSS Dependencies

FLOSS depends on several Python packages to function properly:

```mermaid
flowchart TD
    FLOSS["flare-floss"] --> Core["Core Dependencies"]
    FLOSS --> Optional["Optional Dependencies"]
    
    Core --> Tabulate["tabulate ≥ 0.9"]
    Core --> Pydantic["pydantic ≥ 2"]
    Core --> Tqdm["tqdm ≥ 4"]
    Core --> Halo["halo ≥ 0.0.31"]
    Core --> Rich["rich ≥ 13"]
    Core --> Pefile["pefile ≥ 2022.5.30"]
    Core --> Binary2strings["binary2strings ≥ 0.1"]
    
    Core --> VivUtils["viv-utils[flirt] ≥ 0.7.9"]
    Core --> Vivisect["vivisect ≥ 1.1.1"]
    Core --> Dncil["dncil ≥ 1.0.2"]
    
    Core --> Networkx["networkx ≥ 3"]
    
    Optional --> Dev["Development Tools"]
    Dev --> Pytest["pytest == 8.3.3"]
    Dev --> Black["black == 24.10.0"]
    Dev --> Isort["isort == 5.13.2"]
    Dev --> Mypy["mypy == 1.14.0"]
    
    Optional --> Build["Build Tools"]
    Build --> Pyinstaller["pyinstaller == 6.11.1"]
    
    style FLOSS stroke-width:2px
    style Core stroke-width:2px
```

Sources: [pyproject.toml:46-105](), [requirements.txt:1-61]()

## Verifying Installation

After installation, verify that FLOSS works correctly by running:

```
floss --version
```

This should display the current version, confirming that the installation was successful. The current version of FLOSS is `3.1.1`.

For a more thorough test, try running FLOSS on a sample file:

```
floss -h
```

This should display the help information, showing that FLOSS is properly installed and functional.

Sources: [floss/version.py:16]()

## Troubleshooting Common Issues

### Python Version Issues

If you encounter an error about Python version compatibility, ensure you're using Python 3.10 or newer:

```
python --version
```

### MacOS Execution Issues

If you can't run the standalone binary on macOS due to Gatekeeper, try running:

```
xattr -d com.apple.quarantine /path/to/floss_macos
```

### Installation Permission Issues

If you encounter permission errors during installation, try using:

```
pip install --user flare-floss
```

Or on Unix-like systems:

```
sudo pip install flare-floss
```

Sources: [doc/installation.md:24-26]()

---


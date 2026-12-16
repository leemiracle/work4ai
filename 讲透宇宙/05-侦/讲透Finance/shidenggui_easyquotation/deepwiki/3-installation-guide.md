<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easyquotation · page 3 Installation Guide · fetched 2026-11-12 -->

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides comprehensive instructions for installing the `easyquotation` library, a Python package designed for retrieving stock market data from various Chinese and Hong Kong financial sources. For information about using the library after installation, please refer to the [Usage Guide](#4).

## System Requirements

Before installing `easyquotation`, ensure your system meets the following requirements:

- **Python**: Version 3.6 or higher
- **Dependencies**: The `requests` library (installed automatically during setup)

```mermaid
flowchart TD
    A["System Requirements"] --> B["Python 3.6+"]
    A --> C["requests library"]
    B --> D["easyquotation installation"]
    C --> D
```

Sources: [README.md:37-37](), [requirements.txt:1-1](), [setup.py:22-22](), [setup.py:28-28]()

## Installation Methods

There are two primary methods to install the `easyquotation` library: using pip (recommended) or from source.

### Using pip (Recommended)

The simplest way to install `easyquotation` is using pip, Python's package manager:

```
pip install easyquotation
```

This command downloads and installs the latest stable version of `easyquotation` from the Python Package Index (PyPI).

### Installing from Source

If you need the latest development version or want to contribute to the project, you can install from source:

1. Clone the repository from GitHub:
   ```
   git clone https://github.com/shidenggui/easyquotation.git
   ```

2. Navigate to the project directory:
   ```
   cd easyquotation
   ```

3. Install the package:
   ```
   python setup.py install
   ```

```mermaid
flowchart TD
    A["Installation Methods"] --> B["Using pip"]
    A --> C["From Source"]
    
    B --> D["pip install easyquotation"]
    
    C --> E["1. Clone repository"]
    E --> F["2. Navigate to directory"]
    F --> G["3. python setup.py install"]
    
    D --> H["easyquotation installed"]
    G --> H
```

Sources: [README.md:39-43](), [README.md:45-49](), [setup.py:11-31]()

## Package Structure

After installation, the `easyquotation` package structure is organized as follows:

```mermaid
flowchart TD
    A["easyquotation package"] --> B["api.py: Factory Pattern"]
    A --> C["basequotation.py: Base Class"]
    A --> D["helpers.py: Utilities"]
    A --> E["Data Source Modules"]
    A --> F["stock_codes.conf: Stock Code List"]
    
    E --> G["sina.py: Sina Finance"]
    E --> H["tencent.py: Tencent Finance"]
    E --> I["jsl.py: 集思录 (JSL)"]
    E --> J["hkquote.py: Hong Kong Quotes"]
    E --> K["daykline.py: Daily K-line"]
    E --> L["boc.py: Bank of China"]
```

Sources: [setup.py:29-30]()

## Verifying Installation

To verify that `easyquotation` has been installed correctly, you can run the following Python code:

```python
import easyquotation

# Check the version
print(easyquotation.__version__)

# Try to create a quotation instance
quotation = easyquotation.use('sina')
```

If no errors occur, the installation is successful.

## Updating Stock Codes

After installation, you might want to update the internal stock code database to ensure you have the latest stock codes:

```python
import easyquotation
easyquotation.update_stock_codes()
```

This function updates the built-in `stock_codes.conf` file with the latest stock codes from the market.

Sources: [README.md:125-128]()

## Upgrading easyquotation

To upgrade your existing installation to the latest version:

```
pip install easyquotation --upgrade
```

This command will fetch the newest version from PyPI and update your installation.

Sources: [README.md:51-55]()

## Development Environment Setup

If you're a developer planning to contribute to `easyquotation`, you can set up a development environment using Pipenv:

1. Install Pipenv if not already installed:
   ```
   pip install pipenv
   ```

2. Initialize the development environment:
   ```
   make init
   ```

3. Access the virtual environment:
   ```
   pipenv shell
   ```

The `make init` command sets up a virtual environment with all the necessary development dependencies and configures pre-commit hooks.

```mermaid
flowchart TD
    A["Development Setup"] --> B["Install pipenv"]
    B --> C["Run 'make init'"]
    C --> D["Enter virtual env with 'pipenv shell'"]
    
    C --> E["Installs dependencies"]
    C --> F["Configures pre-commit hooks"]
```

Sources: [Makefile:1-5]()

## Common Installation Issues

### Dependency Conflicts

If you encounter dependency conflicts during installation, try installing in an isolated environment:

```
python -m venv easyquotation_env
source easyquotation_env/bin/activate  # On Windows: easyquotation_env\Scripts\activate
pip install easyquotation
```

### Permission Errors

If you encounter permission errors during installation with pip, try:

```
pip install easyquotation --user
```

Or use a virtual environment as described above.

### Python Version Compatibility

Remember that `easyquotation` requires Python 3.6 or higher. If you're using an older version of Python, you'll need to upgrade before installing.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/nexfil · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed instructions for installing and setting up Nexfil, an OSINT tool for finding user profiles across hundreds of websites. For information about using Nexfil after installation, see [Command Line Interface](#3).

## System Requirements

Before installing Nexfil, ensure your system meets the following requirements:

- **Python**: Version 3.10 or higher
- **Operating System**: Cross-platform (Windows, macOS, Linux)
- **Internet Connection**: Required for both installation and operation
- **Disk Space**: Minimal (~10MB plus dependencies)

```mermaid
graph TD
    A["System Requirements"] --> B["Python ≥ 3.10"]
    A --> C["Any Operating System"]
    A --> D["Internet Connection"]
    A --> E["Minimal Disk Space"]
    
    B --> F["Ready to Install"]
    C --> F
    D --> F
    E --> F
```

Sources: [pyproject.toml:14-20]()

## Installation Methods

### Method 1: Installation via pip (Recommended)

The simplest way to install Nexfil is through pip, Python's package manager:

```bash
pip install nexfil
```

This command installs Nexfil and all required dependencies automatically.

### Method 2: Installation from Source

For the latest development version or to customize the installation:

```bash
# Clone the repository
git clone https://github.com/thewhiteh4t/nexfil.git

# Navigate to the cloned directory
cd nexfil

# Install the package
pip install .
```

```mermaid
flowchart TD
    A["Installation Methods"] --> B["Via pip"]
    A --> C["From Source"]
    
    B --> D["pip install nexfil"]
    C --> E["git clone"]
    E --> F["cd nexfil"]
    F --> G["pip install ."]
    
    D --> H["Nexfil Installed"]
    G --> H
```

Sources: [README.md:49-53](), [pyproject.toml:1-40]()

## Dependencies

Nexfil relies on several Python packages that are automatically installed during the setup process:

| Dependency | Purpose |
|------------|---------|
| aiohttp | Asynchronous HTTP requests for faster profile checking |
| tldextract | Extracts top-level domains for URL analysis |
| requests | HTTP library for making requests to websites |
| packaging | Utilities for version handling |
| undetected_chromedriver | Headless browser automation for complex websites |

```mermaid
graph TD
    A["nexfil"] --> B["aiohttp"]
    A --> C["tldextract"]
    A --> D["requests"]
    A --> E["packaging"]
    A --> F["undetected_chromedriver"]
    
    B --> G["Fast Asynchronous\nHTTP Requests"]
    C --> H["Domain Analysis"]
    D --> I["HTTP Requests"]
    E --> J["Version Management"]
    F --> K["Browser Automation"]
    
    G & H & I & J & K --> L["Complete Nexfil\nFunctionality"]
```

Sources: [pyproject.toml:22-28]()

## Verifying Installation

After installing Nexfil, verify the installation by checking the version:

```bash
nexfil -v
```

This should display the current version of Nexfil (e.g., "nexfil - Find social media profiles on the web | v1.0.5").

You can also check for updates using:

```bash
nexfil -U
```

To view the help menu and available commands:

```bash
nexfil --help
```

Sources: [README.md:57-75]()

## Installation Structure

The following diagram illustrates how Nexfil is installed and its components within your Python environment:

```mermaid
graph TD
    A["pip install nexfil"] --> B["Python Package Installation"]
    
    B --> C["Command Line Tool\nnexfil"]
    B --> D["Core Libraries"]
    
    D --> E["URL Testing Methods"]
    D --> F["URL Store Data"]
    D --> G["Output Handlers"]
    
    C --> H["User Invokes via\nTerminal"]
    H --> I["CLI Arguments\nProcessed"]
    
    I --> J["Execution Flow\nBegins"]
```

Sources: [pyproject.toml:35-36](), [README.md:57-75]()

## Troubleshooting Common Installation Issues

### Python Version Error

If you encounter an error related to Python version:

```
ERROR: Nexfil requires Python 3.10 or later
```

Update your Python installation to version 3.10 or higher.

### Dependency Installation Failures

If a dependency fails to install:

1. Try upgrading pip: `pip install --upgrade pip`
2. Install dependencies manually:
   ```bash
   pip install aiohttp tldextract requests packaging undetected_chromedriver
   ```
3. Then retry installing Nexfil.

### Chromedriver Issues

For problems with the headless browser feature:

1. Ensure Chrome or Chromium is installed on your system
2. For Linux users, you might need additional packages:
   ```bash
   sudo apt install chromium-browser
   # or
   sudo apt install google-chrome-stable
   ```

## Environment-Specific Setup

### Virtual Environment (Recommended)

It's recommended to install Nexfil in a virtual environment to avoid conflicts:

```bash
# Create virtual environment
python -m venv nexfil-env

# Activate virtual environment
# On Windows:
nexfil-env\Scripts\activate
# On macOS/Linux:
source nexfil-env/bin/activate

# Install Nexfil
pip install nexfil
```

```mermaid
flowchart TD
    A["Create Virtual Environment"] --> B["python -m venv nexfil-env"]
    B --> C["Activate Environment"]
    C --> D["Windows:\nnexfil-env\\Scripts\\activate"]
    C --> E["macOS/Linux:\nsource nexfil-env/bin/activate"]
    D & E --> F["pip install nexfil"]
    F --> G["Isolated Nexfil Installation"]
```

Sources: [pyproject.toml:7-40](), [README.md:49-53]()

## Next Steps

After successfully installing Nexfil, you can proceed to:

1. Learn how to use the command-line interface - See [Command Line Interface](#3)
2. Try the usage examples to get started - See [Usage Examples](#3.1)
3. Explore the advanced features like batch processing - See [Advanced Features](#7)

---


<!-- source: DeepWiki mcp.deepwiki.com · repo alirezamika/autoscraper · page 2 Installation · fetched 2026-11-17 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides technical instructions for installing the AutoScraper library, a lightweight web scraping system for Python. For information about how to use AutoScraper after installation, please refer to the [Usage Guide](#4).

## Prerequisites

Before installing AutoScraper, ensure your system meets the following requirements:

- Python 3.6 or higher
- pip package manager (typically included with Python)

Sources: [setup.py:28]()

## Installation Methods

AutoScraper can be installed using one of three methods:

### 1. Install from PyPI

The recommended method for most users, installing the stable release from the Python Package Index:

```bash
pip install autoscraper
```

### 2. Install from GitHub Repository

To install the latest development version directly from the source repository:

```bash
pip install git+https://github.com/alirezamika/autoscraper.git
```

### 3. Install from Source

If you have downloaded or cloned the source code:

```bash
python setup.py install
```

Sources: [README.md:13-26]()

## Installation Workflow

The following diagram illustrates the AutoScraper installation process:

```mermaid
graph TD
    A["Start Installation"] --> B["Check Python Version (>=3.6)"]
    B -->|"Version compatible"| C["Choose Installation Method"]
    C -->|"Method 1"| D["pip install autoscraper"]
    C -->|"Method 2"| E["pip install git+https://github.com/alirezamika/autoscraper.git"]
    C -->|"Method 3"| F["python setup.py install"]
    D --> G["autoscraper Installed"]
    E --> G
    F --> G
```

Sources: [README.md:13-26](), [setup.py:12-29]()

## Dependencies

AutoScraper depends on the following Python libraries, which are automatically installed when using any of the installation methods:

| Dependency | Purpose | Required Version |
|------------|---------|------------------|
| requests   | Making HTTP requests to fetch web pages | Latest |
| bs4 (BeautifulSoup) | Parsing HTML content | Latest |
| lxml | HTML parser backend for BeautifulSoup | Latest |

The diagram below illustrates how the `AutoScraper` class utilizes these dependencies in the codebase:

```mermaid
graph TD
    A["AutoScraper class"] --> B["requests.get()"]
    A --> C["bs4.BeautifulSoup"]
    A --> D["lxml parser"]
    C -->|"uses as parser"| D
    B -->|"fetches"| E["HTML content"]
    E -->|"parsed by"| C
```

Sources: [setup.py:29]()

## Verifying Installation

To verify that AutoScraper has been installed correctly, run the following Python code:

```python
from autoscraper import AutoScraper
scraper = AutoScraper()
print("AutoScraper installed successfully!")
```

If the code executes without errors, the installation was successful.

## Package Information

The current stable version of AutoScraper is 1.1.14. The package is maintained by Alireza Mika and is published under the MIT License.

| Package Attribute | Value |
|-------------------|-------|
| Name | autoscraper |
| Version | 1.1.14 |
| Author | Alireza Mika |
| License | MIT |
| Python Requirement | >=3.6 |

Sources: [setup.py:11-29]()

After installation, you can begin using AutoScraper to create web scraping models. For usage instructions, see the [Usage Guide](#4) and for understanding the core concepts behind AutoScraper, refer to [Core Concepts](#3).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arxiv-latex-cleaner · page 2 Installation · fetched 2026-11-24 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document explains how to install the arxiv-latex-cleaner tool, which cleans LaTeX code for arXiv submissions. For information about how to use the tool after installation, see [Usage Guide](#3).

## Prerequisites

Before installing arxiv-latex-cleaner, ensure you have:

- **Python 3.9 or newer** installed on your system
- Pip (Python package manager)
- For PDF compression functionality: Ghostscript (Linux and Mac only)

```mermaid
graph TD
    A["Prerequisites"] --> B["Python ≥ 3.9"]
    A --> C["Pip Package Manager"]
    A --> D["Ghostscript (Optional)"]
    D --> E["Required only for PDF compression"]
    D --> F["Linux/Mac only"]
```

Sources: [README.md:26-27]()

## Installation Methods

There are three ways to install arxiv-latex-cleaner:

### Method 1: Using pip (Recommended)

The simplest way to install arxiv-latex-cleaner is using pip:

```bash
pip install arxiv-latex-cleaner
```

This command installs the package and its dependencies automatically, and makes the `arxiv_latex_cleaner` command available in your system path.

### Method 2: Using Homebrew (macOS only)

For macOS users with [Homebrew](https://brew.sh/) installed:

```bash
brew install arxiv_latex_cleaner
```

### Method 3: Installing from source

To install directly from the source code:

1. Clone the repository:
   ```bash
   git clone https://github.com/google-research/arxiv-latex-cleaner
   cd arxiv-latex-cleaner/
   ```

2. Install using setup.py:
   ```bash
   python setup.py install
   ```

   Alternatively, you can run the tool directly without installation:
   ```bash
   python -m arxiv_latex_cleaner --help
   ```

```mermaid
flowchart LR
    A["Installation Methods"] --> B["pip install"]
    A --> C["Homebrew (macOS)"]
    A --> D["Source Installation"]
    
    B --> E["pip install arxiv-latex-cleaner"]
    C --> F["brew install arxiv_latex_cleaner"]
    
    D --> G["1. git clone repository"]
    G --> H["2. cd arxiv-latex-cleaner/"]
    H --> I["3. python setup.py install"]
    
    style A stroke-width:2px
```

Sources: [README.md:20-47](), [setup.py:33-52]()

## Dependencies

arxiv-latex-cleaner relies on the following Python packages:

| Dependency | Purpose |
|------------|---------|
| absl_py (≥0.12) | Command-line flags handling |
| pillow | Image processing functionality |
| pyyaml | YAML configuration file parsing |
| regex | Enhanced regular expression support |

These dependencies are automatically installed when using pip or the setup.py installation method.

```mermaid
graph TD
    A["arxiv_latex_cleaner"] --> B["Dependencies"]
    B --> C["absl_py ≥0.12"]
    B --> D["pillow"]
    B --> E["pyyaml"]
    B --> F["regex"]
    
    C --> C1["Command-line flags"]
    D --> D1["Image resizing"]
    E --> E1["YAML config parsing"]
    F --> F1["Pattern replacement"]
```

Sources: [requirements.txt:1-4](), [setup.py:26-31]()

## Installation Process

When you install arxiv-latex-cleaner, the installation process creates an entry point that allows you to run the tool from the command line. This entry point maps the `arxiv_latex_cleaner` command to the `__main__` function in the package.

```mermaid
flowchart TD
    A["Installation Process"] --> B["Package Installation"]
    B --> C["setup.py"]
    C --> D["entry_points configuration"]
    D --> E["arxiv_latex_cleaner command"]
    E --> F["Points to arxiv_latex_cleaner.__main__:__main__"]
    
    G["User Terminal"] --> H["$ arxiv_latex_cleaner /path/to/latex"]
    H --> F
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [setup.py:45-47]()

## Verifying Installation

To verify that arxiv-latex-cleaner was installed correctly, run:

```bash
arxiv_latex_cleaner --help
```

This should display the help message with all available command-line options. If you see this output, the installation was successful.

Alternatively, you can check if the command exists in your system:

```bash
which arxiv_latex_cleaner
```

## Package Structure

When installed, the arxiv-latex-cleaner package has the following structure:

```mermaid
graph TD
    A["arxiv_latex_cleaner/"] --> B["__init__.py"]
    A --> C["__main__.py"]
    A --> D["arxiv_latex_cleaner.py"]
    A --> E["_version.py"]
    
    C --> F["Command-line Entry Point"]
    D --> G["Core Cleaning Logic"]
    E --> H["Version Information"]
    
    I["setup.py"] --> J["Package Distribution"]
    J --> K["arxiv_latex_cleaner Command"]
    K --> C
```

Sources: [setup.py:33-53]()

## Troubleshooting

If you encounter installation issues:

1. **Python Version:** Ensure you have Python 3.9 or newer installed:
   ```bash
   python --version
   ```

2. **Permission Issues:** If you get permission errors using pip, try:
   ```bash
   pip install --user arxiv-latex-cleaner
   ```
   
3. **Dependencies:** If dependencies fail to install, try installing them separately:
   ```bash
   pip install absl-py pillow pyyaml regex
   ```

4. **Path Issues:** If the command is not found after installation, ensure your Python scripts directory is in your PATH.

For more complex issues, see [Troubleshooting](#8).

---


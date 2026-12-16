<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 2 Installation and Setup · fetched 2026-11-17 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.rst](README.rst)
- [docs/_static/logo.svg](docs/_static/logo.svg)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/faq.rst](docs/faq.rst)
- [docs/intro/install.rst](docs/intro/install.rst)
- [scrapy/__init__.py](scrapy/__init__.py)
- [scrapy/core/downloader/handlers/http.py](scrapy/core/downloader/handlers/http.py)

</details>



This page covers the requirements, installation methods, and initial configuration needed to use Scrapy. For detailed information about dependency version ranges, core libraries, and extras, see [Requirements and Dependencies](#2.1). For guidance on setting up a Scrapy project directory layout and configuration files, see [Project Structure](#2.2).

## Supported Python Versions

Scrapy requires **Python 3.10 or higher** [docs/intro/install.rst:12-13](), [README.rst:35-35](), [pyproject.toml:58-58](). It supports both the **CPython** implementation (default) and the **PyPy** implementation [docs/intro/install.rst:12-13](), [pyproject.toml:49-50](). As of recent versions, Scrapy is tested up to Python 3.15 [pyproject.toml:43-48]().

### Python Runtime and Implementation Support
```mermaid
graph LR
    Interpreter["PythonInterpreter"] --> CPython["CPython310Plus"]
    Interpreter --> PyPy["PyPy3"]
    
    CPython --> Supported["SupportedStatus"]
    PyPy --> Supported
```
Sources: [docs/intro/install.rst:9-13](), [README.rst:34-36](), [pyproject.toml:35-58]()

## Installation Methods

### Installation via pip

The standard way to install Scrapy and its dependencies from PyPI is via `pip` [docs/intro/install.rst:28-31](), [README.rst:42-46]():

```bash
pip install Scrapy
```

**Important**: It is strongly recommended to install Scrapy in a dedicated **virtual environment** (`venv`) to avoid conflicting with system packages [docs/intro/install.rst:33-34](), [docs/intro/install.rst:73-84]().

### Installation via conda

For users of **Anaconda** or **Miniconda**, you can install the package from the `conda-forge` channel, which provides up-to-date packages for Linux, Windows, and macOS [docs/intro/install.rst:20-22](), [README.rst:26-29]():

```bash
conda install -c conda-forge scrapy
```

This method is specifically recommended for **Windows users** as it avoids common compilation issues with binary dependencies [docs/intro/install.rst:153-156]().

### Installation Flow and Package Managers
```mermaid
flowchart TD
    Start["InstallScrapy"]
    HasConda{"UsingConda?"}
    Platform{"PlatformTarget?"}
    
    Start --> HasConda
    HasConda -->|Yes| CondaInstall["CondaInstallCommand"]
    HasConda -->|No| Platform
    
    Platform -->|Windows| WindowsWarning["VisualCppBuildToolsRequired"]
    Platform -->|LinuxMac| PipInstall["PipInstallCommand"]
    WindowsWarning --> PipInstall
    
    CondaInstall --> Done["InstallationComplete"]
    PipInstall --> Done
```
Sources: [docs/intro/install.rst:17-41](), [README.rst:42-48](), [docs/intro/install.rst:153-161]()

## Core Dependencies

Scrapy is an application framework that relies on several key libraries to handle networking, parsing, and security [docs/intro/install.rst:47-54](), [pyproject.toml:9-34](). For complete dependency details, see [Requirements and Dependencies](#2.1).

| Dependency | Purpose | Role in Scrapy |
|------------|---------|----------------|
| `Twisted` | Asynchronous Networking | Underlying engine for handling concurrent requests [docs/intro/install.rst:52-52](), [pyproject.toml:10-10](). |
| `lxml` | XML/HTML Parsing | Efficient underlying parsing engine [docs/intro/install.rst:49-49](), [pyproject.toml:17-17](). |
| `parsel` | Data Extraction | High-level XPath/CSS selector interface built on top of lxml [docs/intro/install.rst:50-50](), [pyproject.toml:19-19](). |
| `w3lib` | Web Helpers | Multi-purpose helper for URLs and page encodings [docs/intro/install.rst:51-51](), [pyproject.toml:26-26](). |
| `cryptography` | Security | Network-level security and SSL/TLS needs [docs/intro/install.rst:53-53](), [pyproject.toml:12-12](). |

### Core Framework Components and Libraries
```mermaid
graph TB
    Spider["scrapy.spiders.Spider"] --> Reactor["twisted.internet.reactor"]
    
    subgraph NetworkingLayer
        Twisted["twisted.internet"]
        PyOpenSSL["OpenSSL.SSL"]
        Cryptography["cryptography.hazmat"]
    end
    
    subgraph ParsingExtraction
        Lxml["lxml.etree"]
        Parsel["parsel.Selector"]
        W3Lib["w3lib.url"]
    end
    
    Spider --> Parsel
    Parsel --> Lxml
    Twisted --> PyOpenSSL
    PyOpenSSL --> Cryptography
```
Sources: [docs/intro/install.rst:47-54](), [docs/faq.rst:38-55](), [pyproject.toml:9-34]()

## Optional Extras

Scrapy provides optional feature sets that can be installed using the `[extra]` syntax [docs/intro/install.rst:97-103](), [pyproject.toml:69-82](). These include:

*   **`httpx`**: Enables `HttpxDownloadHandler` for HTTP/2 and SOCKS proxy support [docs/intro/install.rst:120-121](), [docs/faq.rst:92-93](), [pyproject.toml:72-72]().
*   **`s3`**: Adds support for Amazon S3 storage for feed exports and media pipelines [docs/intro/install.rst:130-134](), [pyproject.toml:77-77]().
*   **`images`**: Installs `Pillow` for the `ImagesPipeline` [docs/intro/install.rst:122-123](), [pyproject.toml:73-73]().
*   **`uvloop`**: Event loop for enhanced performance on non-Windows platforms [docs/intro/install.rst:137-138](), [pyproject.toml:79-81]().
*   **`ipython` / `bpython`**: Enhanced interactive shells [docs/intro/install.rst:112-126](), [pyproject.toml:70-75]().

Sources: [docs/intro/install.rst:105-141](), [pyproject.toml:69-82]()

## Platform-Specific Considerations

### Windows
If using `pip`, you must install **Microsoft Visual C++ Build Tools** with the **C++ build tools** workload and the **Windows SDK** to compile dependencies like `Twisted` and `lxml` [docs/intro/install.rst:163-181]().

### Ubuntu/Linux
To install Scrapy on Ubuntu (14.04 or above), several system-level dependencies are required for building `lxml` and `cryptography` [docs/intro/install.rst:197-200]():
```bash
sudo apt-get install python3 python3-dev python3-pip libxml2-dev libxslt1-dev zlib1g-dev libffi-dev libssl-dev
```

Sources: [docs/intro/install.rst:143-206]()

## Package Structure and Entry Points

The `scrapy` package exports core components at the top level for convenience. These are defined in `scrapy/__init__.py` [scrapy/__init__.py:9-14](). The version is dynamically loaded from the package metadata [scrapy/__init__.py:28-29](). The command-line entry point is mapped to `scrapy.cmdline:execute` [pyproject.toml:83-84]().

### Package Entry Points and Top-Level Exports
```mermaid
graph TB
    Package["scrapy"]
    
    subgraph CodeEntities
        Request["scrapy.http.Request"]
        FormRequest["scrapy.http.FormRequest"]
        Spider["scrapy.spiders.Spider"]
        Item["scrapy.item.Item"]
        Field["scrapy.item.Field"]
        Selector["scrapy.selector.Selector"]
    end
    
    subgraph MetadataAndCLI
        Version["scrapy.VERSION"]
        CLI["scrapy.cmdline:execute"]
    end
    
    Package --> Request
    Package --> FormRequest
    Package --> Spider
    Package --> Item
    Package --> Field
    Package --> Selector
    Package --> Version
    CLI --> Package
```
Sources: [scrapy/__init__.py:9-30](), [pyproject.toml:83-84]()

## Next Steps

1.  **Project Initialization**: Use the `scrapy startproject <name>` command to create the standard directory layout. For details on project structure, templates, and key files, see [Project Structure](#2.2).
2.  **Creating Spiders**: Define classes that subclass `scrapy.Spider` [scrapy/__init__.py:13-13](). 
3.  **Requirements and Dependencies**: For a full list of core and optional libraries, see [Requirements and Dependencies](#2.1).

Sources: [docs/intro/install.rst:47-54](), [scrapy/__init__.py:9-24]()

---


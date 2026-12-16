<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README](README)
- [classifiers.txt](classifiers.txt)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [ez_setup.py](ez_setup.py)
- [requirements.in](requirements.in)
- [setup.py](setup.py)

</details>



This page provides an introduction to using pyhwp for the first time. It covers the system requirements, what tools are available, and how to begin working with HWP v5 files. For detailed installation procedures, see [Installation](#2.1). For hands-on usage examples, see [Quick Start Guide](#2.2).

## Purpose and Scope

This guide helps new users understand what pyhwp provides and how to get started using it. It covers:

- System requirements and prerequisites
- Overview of available command-line tools
- The typical workflow for first-time users
- Where to find more detailed information

For architectural details about how pyhwp works internally, see [Core Library Architecture](#3). For information about developing or extending pyhwp, see [Development Guide](#7).

## What pyhwp Provides

pyhwp is a Python library and command-line toolkit for working with HWP Document Format v5 files. The package provides two primary ways to interact with HWP files:

1. **Command-line tools** for inspecting, analyzing, and converting HWP files
2. **Python library** (the `hwp5` package) for programmatic access to HWP file structures

### Command-Line Tools Overview

```mermaid
graph TB
    User["User with .hwp file"]
    
    subgraph "Analysis Tools"
        hwp5proc["hwp5proc<br/>Document inspection<br/>& analysis"]
        hwp5spec["hwp5spec<br/>Binary specification<br/>reference"]
    end
    
    subgraph "Conversion Tools"
        hwp5odt["hwp5odt<br/>Convert to<br/>OpenDocument"]
        hwp5html["hwp5html<br/>Convert to<br/>HTML/XHTML"]
        hwp5txt["hwp5txt<br/>Extract to<br/>plain text"]
    end
    
    subgraph "Viewing Tools"
        hwp5view["hwp5view<br/>Visual document<br/>viewer"]
    end
    
    User --> hwp5proc
    User --> hwp5spec
    User --> hwp5odt
    User --> hwp5html
    User --> hwp5txt
    User --> hwp5view
    
    hwp5proc --> Metadata["File metadata<br/>Stream contents<br/>Record structure"]
    hwp5odt --> ODT[".odt / .fodt files"]
    hwp5html --> HTML[".html / .xhtml files"]
    hwp5txt --> TXT[".txt files"]
    hwp5view --> Display["Visual display<br/>in GTK window"]
```

**Tool Purpose Mapping**

The package installs six main command-line tools, defined in [setup.py:181-188]():

| Tool | Purpose | Typical Use Case |
|------|---------|------------------|
| `hwp5proc` | Inspect and analyze HWP files | View file structure, extract streams, examine records |
| `hwp5odt` | Convert to OpenDocument format | Create `.odt` files for LibreOffice/OpenOffice |
| `hwp5html` | Convert to HTML | Create web-viewable documents |
| `hwp5txt` | Extract plain text | Get text content without formatting |
| `hwp5view` | View documents visually | Preview HWP files in a GUI (experimental) |
| `hwp5spec` | Display binary specifications | Reference for HWP format structures |

Sources: [setup.py:181-188](), [README:6-10]()

## System Requirements

### Python Version

pyhwp supports multiple Python implementations as specified in [README:27]() and [classifiers.txt:6-13]():

- **CPython**: 2.7, 3.5, 3.6, 3.7, 3.8
- **PyPy**: 2.0.2 or later
- **Jython**: 2.7 (with limitations on some dependencies)

### Required Dependencies

Three core dependencies are required, defined in [requirements.in:1-3]():

```mermaid
graph LR
    pyhwp["pyhwp package"]
    
    subgraph "Core Dependencies"
        crypt["cryptography >= 40.0.1<br/>Cryptographic operations<br/>Distribution document support"]
        lxml["lxml >= 4.9.2<br/>XML processing<br/>XSLT transformations"]
        olefile["olefile >= 0.43<br/>OLE compound file parsing<br/>Storage layer access"]
    end
    
    pyhwp --> crypt
    pyhwp --> lxml
    pyhwp --> olefile
    
    crypt -.Note: Not available for Jython.-> PlatformNote
    lxml -.Note: Not available for Jython.-> PlatformNote
    olefile -.Note: Not available for Jython.-> PlatformNote
```

**Dependency Purposes:**

- **cryptography**: Used for decrypting distribution documents and handling encrypted content. Note the specific minimum version (40.0.1) addresses security vulnerability CVE-2023-0286.
- **lxml**: Performs XML parsing, generation, and XSLT transformations for document conversion workflows.
- **olefile**: Provides the OLE2 compound file parser necessary to access the internal structure of HWP v5 files.

**Platform Notes**: The Jython implementation has limitations because the native dependencies (cryptography, lxml, olefile) are not available. See [requirements.in:1-3]() for the platform conditionals.

Sources: [requirements.in:1-3](), [README:27-30]()

### Optional Dependencies

Additional dependencies are needed for specific features:

- **For XSLT processing without lxml**: System installation of `xsltproc` and `xmllint` from libxml2-utils package
- **For visual document viewing**: WebKitGTK+ libraries for `hwp5view`
- **For LibreOffice integration**: unokit for UNO bridge functionality

See the [Conversion Tools](#4.2) documentation for details on XSLT processor requirements.

## Package Structure After Installation

When installed, pyhwp provides the following structure as defined in [setup.py:147-156]():

```mermaid
graph TB
    subgraph "Installed Package Structure"
        hwp5["hwp5<br/>(main package)"]
        
        binmodel["hwp5.binmodel<br/>Binary model parsing"]
        binmodel_controls["hwp5.binmodel.controls<br/>Control structures"]
        
        plat["hwp5.plat<br/>Platform abstractions"]
        plat_uno["hwp5.plat._uno<br/>UNO integration"]
        
        proc["hwp5.proc<br/>Processing commands"]
        
        storage["hwp5.storage<br/>Storage layer"]
        
        transforms["hwp5.transforms<br/>XSLT stylesheets"]
    end
    
    hwp5 --> binmodel
    binmodel --> binmodel_controls
    hwp5 --> plat
    plat --> plat_uno
    hwp5 --> proc
    hwp5 --> storage
    hwp5 --> transforms
    
    proc --> hwp5proc_cmd["hwp5proc command"]
    transforms --> conversion_cmds["hwp5odt, hwp5html,<br/>hwp5txt commands"]
```

**Package Components:**

- **hwp5**: Core library with file format handling
- **hwp5.binmodel**: Binary structure parsing and model definitions
- **hwp5.proc**: Implementation of `hwp5proc` subcommands
- **hwp5.storage**: OLE compound file storage abstraction
- **hwp5.transforms**: XSLT stylesheets for document conversion
- **hwp5.plat**: Platform-specific integrations

Sources: [setup.py:147-156]()

## Typical First-Time Workflow

```mermaid
graph TD
    Start["User has .hwp file"]
    
    Install["Install pyhwp<br/>(see Installation page)"]
    
    Verify["Verify installation:<br/>hwp5proc --version"]
    
    Inspect["Inspect file:<br/>hwp5proc version file.hwp<br/>hwp5proc header file.hwp"]
    
    Decision{"What do you<br/>want to do?"}
    
    Analyze["Analyze structure:<br/>hwp5proc ls<br/>hwp5proc records<br/>hwp5proc models"]
    
    Convert["Convert document:<br/>hwp5odt<br/>hwp5html<br/>hwp5txt"]
    
    Extract["Extract content:<br/>hwp5proc cat<br/>hwp5proc unpack"]
    
    Program["Use Python API:<br/>import hwp5<br/>(see API Reference)"]
    
    Start --> Install
    Install --> Verify
    Verify --> Inspect
    Inspect --> Decision
    
    Decision --> Analyze
    Decision --> Convert
    Decision --> Extract
    Decision --> Program
    
    Analyze --> More["See hwp5proc<br/>documentation"]
    Convert --> More2["See Converters<br/>documentation"]
    Extract --> More
    Program --> More3["See API Reference<br/>documentation"]
```

**Step-by-Step Overview:**

1. **Install**: Install pyhwp using pip into a virtual environment or user directory (see [Installation](#2.1))
2. **Verify**: Confirm the tools are available by checking version information
3. **Inspect**: Use basic `hwp5proc` commands to view file metadata
4. **Choose path**: Decide whether to analyze, convert, extract, or use the Python API

Sources: [README:15-22]()

## Getting Help

Each command-line tool provides built-in help:

```bash
# General help
hwp5proc --help

# Help for specific subcommands
hwp5proc version --help
hwp5proc records --help

# Conversion tool help
hwp5odt --help
hwp5html --help
hwp5txt --help
```

The `hwp5proc` tool has multiple subcommands (version, header, summaryinfo, ls, cat, unpack, records, models, find, xml, rawunz, diststream), each with its own help output. See [hwp5proc Documentation](#4.1) for comprehensive command reference.

Sources: [setup.py:181-188](), [docs/hwp5proc.rst:1-253]()

## Next Steps

After understanding what pyhwp provides, proceed to:

1. **[Installation](#2.1)**: Detailed instructions for installing pyhwp with pip, including virtual environment setup and troubleshooting
2. **[Quick Start Guide](#2.2)**: Hands-on examples of common tasks like viewing file information, extracting content, and converting documents

For deeper understanding:
- **[HWP File Format](#3.1)**: Learn about the internal structure of HWP v5 files
- **[Command-Line Tools](#4)**: Comprehensive reference for all command-line utilities
- **[API Reference](#8)**: Use pyhwp as a Python library in your own programs

## Installation Methods Summary

pyhwp is distributed via PyPI. Two primary installation methods are supported, as shown in [README:15-22]():

**Method 1: Virtual Environment Installation**
```bash
virtualenv pyhwp
pyhwp/bin/pip install --pre pyhwp
```

**Method 2: User Directory Installation**
```bash
pip install --user --pre pyhwp
```

The `--pre` flag is necessary because pyhwp versions are currently in pre-release status. See [Installation](#2.1) for platform-specific instructions and troubleshooting.

## Package Metadata

```mermaid
graph LR
    subgraph "Package Identity"
        name["name: pyhwp"]
        version["version: from VERSION.txt"]
        desc["description:<br/>hwp file format parser"]
    end
    
    subgraph "Author Information"
        author["author: mete0r"]
        email["email: 137794+mete0r@<br/>users.noreply.github.com"]
    end
    
    subgraph "Distribution"
        license["license: AGPLv3+"]
        url["url: github.com/<br/>mete0r/pyhwp"]
        pypi["PyPI: pypi.org/<br/>project/pyhwp"]
    end
    
    subgraph "Build Configuration"
        setup_requires["setup_requires:<br/>babel"]
        install_requires["install_requires:<br/>from requirements.in"]
        zip_safe["zip_safe: False"]
    end
    
    name -.setup_info.-> Setup
    version -.setup_info.-> Setup
    author -.setup_info.-> Setup
    license -.setup_info.-> Setup
    setup_requires -.setup_info.-> Setup
    install_requires -.setup_info.-> Setup
```

The package configuration is defined in [setup.py:119-192](), with version information read from [VERSION.txt]() at build time, and classifiers defined in [classifiers.txt:1-17]().

**Key Configuration Details:**

- **zip_safe**: Set to `False` in [setup.py:178]() because the package includes data files (XSLT stylesheets, RelaxNG schemas, translation catalogs)
- **entry_points**: Console scripts are registered in [setup.py:180-189]() to create executable commands
- **package_data**: Includes XSLT stylesheets, RelaxNG schemas, and compiled message catalogs as specified in [setup.py:162-172]()
- **build system**: Custom build command in [setup.py:90-116]() compiles message catalogs for internationalization before standard build

Sources: [setup.py:119-192](), [setup.py:90-116](), [classifiers.txt:1-17]()

## Documentation Resources

The project maintains comprehensive documentation:

- **Online Documentation**: https://pyhwp.readthedocs.io (English)
- **Korean Documentation**: https://pyhwp.readthedocs.io/ko/latest (한국/조선어)
- **PyPI Distribution**: https://pypi.org/project/pyhwp/
- **Source Repository**: https://github.com/mete0r/pyhwp
- **Issue Tracker**: https://github.com/mete0r/pyhwp/issues

Documentation is available in both English and Korean, with translation support built into the documentation system using Sphinx and Babel. See [Internationalization](#7.8) for details on the translation infrastructure.

Sources: [README:35-38](), [docs/translated/ko/LC_MESSAGES/intro.po:1-200](), [docs/translated/en/LC_MESSAGES/intro.po:1-188]()

---


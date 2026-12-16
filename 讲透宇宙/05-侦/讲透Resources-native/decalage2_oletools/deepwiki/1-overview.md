<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/oletools · page 1 Overview · fetched 2026-11-16 -->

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


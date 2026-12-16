<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/oletools · page 2 Core Analysis Tools · fetched 2026-11-16 -->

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


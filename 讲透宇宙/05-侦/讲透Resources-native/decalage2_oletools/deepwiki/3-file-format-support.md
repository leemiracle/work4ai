<!-- source: DeepWiki mcp.deepwiki.com · repo decalage2/oletools · page 3 File Format Support · fetched 2026-11-16 -->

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


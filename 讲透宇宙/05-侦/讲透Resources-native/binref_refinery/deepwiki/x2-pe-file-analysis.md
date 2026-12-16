<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · extra page PE File Analysis · fetched 2026-11-16 -->

# PE File Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/dotnet/deserialize.py](refinery/lib/dotnet/deserialize.py)
- [refinery/lib/dotnet/header.py](refinery/lib/dotnet/header.py)
- [refinery/lib/dotnet/resources.py](refinery/lib/dotnet/resources.py)
- [refinery/lib/dotnet/signatures.py](refinery/lib/dotnet/signatures.py)
- [refinery/lib/zip.py](refinery/lib/zip.py)
- [refinery/units/compression/zstd.py](refinery/units/compression/zstd.py)
- [refinery/units/formats/archive/xtiss.py](refinery/units/formats/archive/xtiss.py)
- [refinery/units/formats/archive/xtnuitka.py](refinery/units/formats/archive/xtnuitka.py)
- [refinery/units/formats/exe/__init__.py](refinery/units/formats/exe/__init__.py)
- [refinery/units/formats/exe/vaddr.py](refinery/units/formats/exe/vaddr.py)
- [refinery/units/formats/exe/vmemref.py](refinery/units/formats/exe/vmemref.py)
- [refinery/units/formats/exe/vsect.py](refinery/units/formats/exe/vsect.py)
- [refinery/units/formats/exe/vsnip.py](refinery/units/formats/exe/vsnip.py)
- [refinery/units/formats/pe/__init__.py](refinery/units/formats/pe/__init__.py)
- [refinery/units/formats/pe/dotnet/__init__.py](refinery/units/formats/pe/dotnet/__init__.py)
- [refinery/units/formats/pe/dotnet/dnarrays.py](refinery/units/formats/pe/dotnet/dnarrays.py)
- [refinery/units/formats/pe/dotnet/dnblob.py](refinery/units/formats/pe/dotnet/dnblob.py)
- [refinery/units/formats/pe/dotnet/dncode.py](refinery/units/formats/pe/dotnet/dncode.py)
- [refinery/units/formats/pe/dotnet/dnds.py](refinery/units/formats/pe/dotnet/dnds.py)
- [refinery/units/formats/pe/dotnet/dnfields.py](refinery/units/formats/pe/dotnet/dnfields.py)
- [refinery/units/formats/pe/dotnet/dnhdr.py](refinery/units/formats/pe/dotnet/dnhdr.py)
- [refinery/units/formats/pe/dotnet/dnmr.py](refinery/units/formats/pe/dotnet/dnmr.py)
- [refinery/units/formats/pe/dotnet/dnrc.py](refinery/units/formats/pe/dotnet/dnrc.py)
- [refinery/units/formats/pe/dotnet/dnsfx.py](refinery/units/formats/pe/dotnet/dnsfx.py)
- [refinery/units/formats/pe/dotnet/dnstr.py](refinery/units/formats/pe/dotnet/dnstr.py)
- [refinery/units/formats/pe/pecdb.py](refinery/units/formats/pe/pecdb.py)
- [refinery/units/formats/pe/pedebloat.py](refinery/units/formats/pe/pedebloat.py)
- [refinery/units/formats/pe/pefix.py](refinery/units/formats/pe/pefix.py)
- [refinery/units/formats/pe/pemeta.py](refinery/units/formats/pe/pemeta.py)
- [refinery/units/formats/pe/peoverlay.py](refinery/units/formats/pe/peoverlay.py)
- [refinery/units/formats/pe/perc.py](refinery/units/formats/pe/perc.py)
- [refinery/units/formats/pe/pestrip.py](refinery/units/formats/pe/pestrip.py)
- [refinery/units/formats/pkcs7.py](refinery/units/formats/pkcs7.py)
- [refinery/units/formats/pkcs7sig.py](refinery/units/formats/pkcs7sig.py)
- [refinery/units/pattern/carve_pe.py](refinery/units/pattern/carve_pe.py)
- [test/lib/test_dotnet.py](test/lib/test_dotnet.py)
- [test/units/formats/archive/test_xtiss.py](test/units/formats/archive/test_xtiss.py)
- [test/units/formats/exe/__init__.py](test/units/formats/exe/__init__.py)
- [test/units/formats/exe/test_vaddr.py](test/units/formats/exe/test_vaddr.py)
- [test/units/formats/exe/test_vsect.py](test/units/formats/exe/test_vsect.py)
- [test/units/formats/exe/test_vsnip.py](test/units/formats/exe/test_vsnip.py)
- [test/units/formats/java/test_jvdasm.py](test/units/formats/java/test_jvdasm.py)
- [test/units/formats/pe/dotnet/test_dnfields.py](test/units/formats/pe/dotnet/test_dnfields.py)
- [test/units/formats/pe/dotnet/test_dnhdr.py](test/units/formats/pe/dotnet/test_dnhdr.py)
- [test/units/formats/pe/dotnet/test_dnmr.py](test/units/formats/pe/dotnet/test_dnmr.py)
- [test/units/formats/pe/dotnet/test_dnrc.py](test/units/formats/pe/dotnet/test_dnrc.py)
- [test/units/formats/pe/dotnet/test_dnsfx.py](test/units/formats/pe/dotnet/test_dnsfx.py)
- [test/units/formats/pe/dotnet/test_dnstr.py](test/units/formats/pe/dotnet/test_dnstr.py)
- [test/units/formats/pe/test_pedebloat.py](test/units/formats/pe/test_pedebloat.py)
- [test/units/formats/pe/test_pefix.py](test/units/formats/pe/test_pefix.py)
- [test/units/formats/pe/test_pemeta.py](test/units/formats/pe/test_pemeta.py)
- [test/units/formats/pe/test_perc.py](test/units/formats/pe/test_perc.py)
- [test/units/formats/test_pkcs7.py](test/units/formats/test_pkcs7.py)
- [test/units/pattern/test_carve_pe.py](test/units/pattern/test_carve_pe.py)

</details>



This section covers the Portable Executable (PE) file analysis capabilities in refinery, focusing on metadata extraction, digital signature verification, .NET assembly analysis, and comprehensive header parsing. The primary entry point is the `pemeta` unit which provides a unified interface for extracting various types of information from PE files.

## Overview and Architecture

The PE analysis system is built around the `pemeta` unit which orchestrates multiple specialized parsers to extract comprehensive metadata from PE files. The system leverages the LIEF library for low-level PE parsing while providing custom implementations for .NET metadata and digital signature analysis.

### Core PE Analysis Architecture

```mermaid
graph TB
    subgraph "PE Analysis Entry Point"
        pemeta["pemeta Unit<br/>refinery.units.formats.pe.pemeta"]
    end
    
    subgraph "Core Parsing Components"
        lief["LIEF Library<br/>refinery.lib.lief"]
        dotnet["DotNetHeader<br/>refinery.lib.dotnet.header"]
        pkcs7["pkcs7 Unit<br/>refinery.units.formats.pkcs7"]
    end
    
    subgraph "Parsing Methods"
        header["parse_header()<br/>PE headers & characteristics"]
        version["parse_version()<br/>VERSION resource"]
        imports["parse_imports()<br/>Import table analysis"]
        exports["parse_exports()<br/>Export table analysis"]
        timestamps["parse_time_stamps()<br/>Various timestamps"]
        dotnetparse["parse_dotnet()<br/>.NET assembly info"]
        debug["parse_debug()<br/>PDB information"]
        signature["parse_signature()<br/>Digital signatures"]
    end
    
    subgraph "Output Processing"
        ppjson["ppjson<br/>JSON formatting"]
        tabular["Tabular output<br/>JSONTableUnit"]
    end
    
    pemeta --> lief
    pemeta --> dotnet
    pemeta --> pkcs7
    
    pemeta --> header
    pemeta --> version
    pemeta --> imports
    pemeta --> exports
    pemeta --> timestamps
    pemeta --> dotnetparse
    pemeta --> debug
    pemeta --> signature
    
    header --> ppjson
    version --> ppjson
    imports --> ppjson
    exports --> ppjson
    timestamps --> ppjson
    dotnetparse --> ppjson
    debug --> ppjson
    signature --> ppjson
    
    ppjson --> tabular
```

Sources: [refinery/units/formats/pe/pemeta.py:153-195](), [refinery/lib/dotnet/header.py:955-1034](), [refinery/units/formats/pkcs7.py:8-15]()

### Data Flow Through pemeta Unit

```mermaid
graph LR
    subgraph "Input Processing"
        pedata["PE File Data"]
        handles["handles()<br/>is_likely_pe"]
    end
    
    subgraph "LIEF Initialization"
        liefload["lief.load_pe_fast()"]
        nologging["NoLoggingProxy"]
    end
    
    subgraph "Conditional Parsing"
        argcheck["Argument Evaluation<br/>Param/Arg system"]
        parsers["Parser Methods"]
    end
    
    subgraph "Specialized Parsers"
        headerparser["parse_header()"]
        versionparser["parse_version()"]
        importparser["parse_imports()"]
        exportparser["parse_exports()"]
        timeparser["parse_time_stamps()"]
        dotnetparser["parse_dotnet()"]
        debugparser["parse_debug()"]
        sigparser["parse_signature()"]
    end
    
    subgraph "Output Generation"
        resultdict["Result Dictionary"]
        jsonoutput["JSON Output"]
    end
    
    pedata --> handles
    handles --> liefload
    liefload --> nologging
    nologging --> argcheck
    argcheck --> parsers
    
    parsers --> headerparser
    parsers --> versionparser
    parsers --> importparser
    parsers --> exportparser
    parsers --> timeparser
    parsers --> dotnetparser
    parsers --> debugparser
    parsers --> sigparser
    
    headerparser --> resultdict
    versionparser --> resultdict
    importparser --> resultdict
    exportparser --> resultdict
    timeparser --> resultdict
    dotnetparser --> resultdict
    debugparser --> resultdict
    sigparser --> resultdict
    
    resultdict --> jsonoutput
```

Sources: [refinery/units/formats/pe/pemeta.py:198-200](), [refinery/units/formats/pe/pemeta.py:600-671]()

## PE Header Analysis

The `parse_header()` method extracts fundamental information about the PE file structure, including machine type, subsystem, and RICH header analysis for build tool identification.

### RICH Header Analysis
The RICH header contains metadata about the tools used to compile and link the PE file. Refinery uses a `rich.json` database to map tool IDs to human-readable names.

*   **`VersionInfo`**: A dataclass storing tool PID, version, and error status [refinery/units/formats/pe/pemeta.py:65-76]().
*   **`ShortPID`**: An Enum providing shortened categories for tools (e.g., `LINKER`, `MASM`, `MSIL`) [refinery/units/formats/pe/pemeta.py:82-99]().
*   **`get_rich_info()`**: Decodes the RICH header entry into tool types and versions [refinery/units/formats/pe/pemeta.py:136-150]().

Sources: [refinery/units/formats/pe/pemeta.py:78-150](), [refinery/units/formats/pe/pemeta.py:687-713]()

## .NET Assembly Analysis

The .NET analysis capability is implemented through the `DotNetHeader` class in `refinery.lib.dotnet.header`. It provides comprehensive parsing of CLR metadata structures.

### .NET Metadata Structure

```mermaid
graph TB
    subgraph "DotNetHeader Initialization"
        pedata["PE Data Input"]
        liefpe["lief.load_pe_fast"]
        clrheader["DataDirectory.CLR_RUNTIME_HEADER"]
    end
    
    subgraph "Metadata Parsing"
        netmeta["NetMetaData<br/>refinery.lib.dotnet.header.NetMetaData"]
        streams["NetMetaDataStreams"]
        tables["NetMetaDataTables"]
        strings["Strings Stream"]
        guid["GUID Stream"]
        blob["Blob Stream"]
    end
    
    subgraph "Table Structures"
        assembly["Assembly Table"]
        module["Module Table"]
        typedef["TypeDef Table"]
        methoddef["MethodDef Table"]
        field["Field Table"]
    end
    
    pedata --> liefpe
    liefpe --> clrheader
    clrheader --> netmeta
    netmeta --> streams
    streams --> tables
    
    tables --> assembly
    tables --> module
    tables --> typedef
    tables --> methoddef
    tables --> field
```

Sources: [refinery/lib/dotnet/header.py:955-1034](), [refinery/lib/dotnet/header.py:223-255](), [refinery/lib/dotnet/header.py:313-331]()

### Field and Resource Extraction
Beyond metadata, refinery provides units for extracting data embedded within .NET structures:
*   **`dnfields`**: Extracts data from constant field variables. It uses heuristics to locate opcode sequences (`ldtoken`, `newarr`) that load static data and guesses the size based on type signatures [refinery/units/formats/pe/dotnet/dnfields.py:23-30]().
*   **`dnrc`**: Extracts .NET managed resources from the resource stream.

Sources: [refinery/units/formats/pe/dotnet/dnfields.py:48-100](), [refinery/lib/dotnet/header.py:225-227]()

## Digital Signature Analysis

Refinery processes PKCS#7 authenticode signatures to extract certificate information and timestamps.

*   **`parse_signature()`**: This method in `pemeta` uses the `pkcs7` unit to decode the digital signature data directory [refinery/units/formats/pe/pemeta.py:214-299]().
*   **`pesig`**: A standalone unit to extract the raw signature bytes from the PE security directory.
*   **`pkcs7`**: Converts the raw ASN.1 encoded signature into a JSON representation, including certificate fingerprints [refinery/units/formats/pkcs7.py:8-15]().

Sources: [refinery/units/formats/pe/pemeta.py:214-225](), [refinery/units/formats/pkcs7.py:12-15]()

## Specialized PE Analysis Units

### PE File Manipulation and Repair
*   **`pestrip`**: Removes the PE overlay [refinery/units/formats/pe/pestrip.py:6-20]().
*   **`pedebloat`**: Removes bloat (large sections of repeated bytes) from PE files, often used by malware to hinder analysis.
*   **`pefix`**: Repairs common PE header corruptions, such as invalid section alignments or sizes.

### Carving and Virtual Memory Analysis
*   **`carve-pe`**: Scans data for the `MZ` signature and attempts to parse the resulting buffer as a PE. It uses `get_pe_size()` to determine the exact end of the file [refinery/units/pattern/carve_pe.py:12-59]().
*   **`vsect`**: Extracts specific PE sections by name or index.
*   **`vaddr`**: Translates between file offsets and virtual addresses.
*   **`vsnip`**: Extracts data based on virtual memory addresses. It uses the `Executable` abstraction to map virtual addresses to physical file offsets [refinery/units/formats/exe/vsnip.py:29-60]().
*   **`vmemref`**: Scans functions for memory references and extracts the referenced data, useful for finding decrypted strings or configuration blocks [refinery/units/formats/exe/vmemref.py:15-23]().

### Resource Extraction
*   **`perc`**: Extracts PE resources (e.g., icons, bitmaps, manifests). It includes "pretty" printing logic to add missing headers back to extracted bitmaps and icons so they can be viewed by standard tools [refinery/units/formats/pe/perc.py:74-84]().

Sources: [refinery/units/formats/pe/__init__.py:16-73](), [refinery/units/pattern/carve_pe.py:35-59](), [refinery/units/formats/exe/vsnip.py:70-75](), [refinery/units/formats/pe/perc.py:156-161]()

---


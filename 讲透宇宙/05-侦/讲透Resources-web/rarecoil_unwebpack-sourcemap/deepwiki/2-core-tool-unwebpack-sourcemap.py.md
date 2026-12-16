<!-- source: DeepWiki mcp.deepwiki.com · repo rarecoil/unwebpack-sourcemap · page 2 Core Tool: unwebpack_sourcemap.py · fetched 2026-11-16 -->

# Core Tool: unwebpack_sourcemap.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unwebpack_sourcemap.py](unwebpack_sourcemap.py)

</details>



The `unwebpack_sourcemap.py` script is the primary entry point and engine of the `unwebpack-sourcemap` utility. It is designed to ingest Webpack source maps—either from a local file, a direct remote URL, or by discovering them within a live web application—and reconstruct the original uncompiled source code into a local directory structure.

## Architectural Overview

The tool is structured around two primary classes that separate the concerns of data acquisition/parsing from filesystem safety.

### System Architecture Diagram

The following diagram illustrates how the core classes interact to transform a target URI or file into a reconstructed source tree.

**Extraction Lifecycle and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / Security Researcher"]
        CLI["Command Line Interface"]
        FS["Local Filesystem"]
        Web["Remote Web Server"]
    end

    subgraph "Code Entity Space (unwebpack_sourcemap.py)"
        ArgParse["argparse.ArgumentParser"]
        SME["class SourceMapExtractor"]
        PS["class PathSanitiser"]
        
        SME_Init["__init__(options)"]
        SME_Run["run()"]
        SME_Detect["_detect_js_sourcemaps()"]
        SME_Parse["_parse_sourcemap()"]
        
        PS_SanName["sanitise_filesystem_name()"]
        PS_SanPath["sanitise_filesystem_path()"]
    end

    User -->|"Invokes with args"| ArgParse
    ArgParse -->|"Passes options dict"| SME_Init
    SME_Init -->|"Instantiates"| PS
    
    SME_Run -->|"If --detect"| SME_Detect
    SME_Detect -->|"Crawls"| Web
    
    SME_Run --> SME_Parse
    SME_Parse -->|"Reads"| FS
    SME_Parse -->|"Requests"| Web
    
    SME_Parse -->|"Validates path"| PS_SanPath
    PS_SanPath --> PS_SanName
    
    SME_Parse -->|"Writes source files"| FS
```
**Sources:** [unwebpack_sourcemap.py:25-50](), [unwebpack_sourcemap.py:65-77](), [unwebpack_sourcemap.py:104-115](), [unwebpack_sourcemap.py:151-176](), [unwebpack_sourcemap.py:246-258]()

---

## Primary Components

### 1. Command-Line Interface (CLI)
The script uses `argparse` to handle user input. It supports positional arguments for the target and output directory, along with flags to toggle local mode, discovery mode, and security overrides.

For detailed documentation on arguments and usage examples, see **[Command-Line Interface](#2.1)**.

**Sources:** [unwebpack_sourcemap.py:221-243]()

### 2. SourceMapExtractor
The `SourceMapExtractor` class [unwebpack_sourcemap.py:25-26]() manages the extraction lifecycle. It handles:
*   **Validation:** Ensuring the target is a valid URI or local path [unwebpack_sourcemap.py:79-93]().
*   **Detection:** Parsing HTML to find `<script>` tags and scanning JS files for the `sourceMappingURL` directive [unwebpack_sourcemap.py:104-148]().
*   **Extraction:** Parsing the JSON structure of a source map, specifically the `sources` and `sourcesContent` arrays [unwebpack_sourcemap.py:161-176]().

For a deep dive into the extraction logic, see **[SourceMapExtractor: Extraction Pipeline](#2.2)**.

### 3. PathSanitiser
The `PathSanitiser` class [unwebpack_sourcemap.py:246-247]() is a critical security component. Because source maps can contain arbitrary strings in the `sources` field, this class ensures that:
*   Filenames are valid for the host OS [unwebpack_sourcemap.py:260-272]().
*   Path traversal attacks (e.g., using `../`) are prevented by enforcing that all writes occur strictly within the designated output directory [unwebpack_sourcemap.py:284-292]().
*   Webpack-specific protocols like `webpack:///` are stripped and normalized [unwebpack_sourcemap.py:274-282]().

For details on security checks and path normalization, see **[PathSanitiser: Safe Path Construction](#2.3)**.

---

## Extraction Lifecycle

The following sequence diagram maps the internal method calls during a standard remote extraction.

**Internal Logic Flow**
```mermaid
sequenceDiagram
    participant CLI as "argparse / main"
    participant SME as "SourceMapExtractor"
    participant PS as "PathSanitiser"
    participant Web as "Remote Asset"

    CLI->>SME: __init__(options)
    SME->>PS: __init__(output_dir)
    CLI->>SME: run()
    
    alt Detection Mode (--detect)
        SME->>Web: GET HTML
        SME->>SME: _detect_js_sourcemaps()
        Web-->>SME: JS Files
        SME->>SME: Regex match sourceMappingURL
    end

    SME->>Web: GET .map file
    SME->>SME: _parse_sourcemap(data)
    
    loop for each source in sources
        SME->>PS: sanitise_filesystem_path(source)
        PS-->>SME: safe_local_path
        SME->>SME: Write sourcesContent to safe_local_path
    end
```
**Sources:** [unwebpack_sourcemap.py:65-77](), [unwebpack_sourcemap.py:104-111](), [unwebpack_sourcemap.py:131-133](), [unwebpack_sourcemap.py:176-179](), [unwebpack_sourcemap.py:274-282]()

---


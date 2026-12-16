<!-- source: DeepWiki mcp.deepwiki.com · repo rarecoil/unwebpack-sourcemap · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The `unwebpack-sourcemap` project is a security-focused utility designed to recover original source code (such as TypeScript, JSX, and SASS) from Webpack source maps. While source maps are essential for debugging transpiled and minified code, they often contain the full original source in the `sourcesContent` field. When these maps are inadvertently exposed in production environments, they effectively leak the entire frontend codebase.

### Core Functionality

The tool operates by parsing the JSON structure of a `.map` file, iterating through the bundled source files, and reconstructing the original directory structure on the local filesystem. It supports three primary modes of operation:
1.  **Local Extraction**: Processing a source map file already present on your disk.
2.  **Remote Extraction**: Fetching a specific source map from a URL.
3.  **Discovery Mode**: Crawling a target HTML page to automatically detect and download all linked source maps.

For a detailed guide on setting up the environment and executing these modes, see [Getting Started](#1.1).

### System Architecture

The repository is organized into a core extraction utility and a demonstration application used for testing and proof-of-concept.

**Repository Structure**
| Component | Path | Description |
| :--- | :--- | :--- |
| **Main Tool** | `unwebpack_sourcemap.py` | The Python script containing the extraction and sanitization logic. |
| **Vulnerable App** | `example-react-ts-app/` | A React/TypeScript project configured to leak source maps. |
| **Dependencies** | `requirements.txt` | Python library requirements (`BeautifulSoup4`, `requests`). |

#### Logical Data Flow

The following diagram illustrates how the `SourceMapExtractor` class interacts with remote assets and the local filesystem to perform its task.

**Extraction Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / Security Researcher"]
        Web["Target Web Server"]
        Disk["Local Filesystem"]
    end

    subgraph "Code Entity Space (unwebpack_sourcemap.py)"
        CLI["argparse.ArgumentParser"]
        Extractor["class SourceMapExtractor"]
        Sanitiser["class PathSanitiser"]
        
        CLI -- "Validates Args" --> Extractor
        Extractor -- "Fetches Assets" --> Web
        Extractor -- "Passes Paths" --> Sanitiser
        Sanitiser -- "Returns Safe Path" --> Extractor
        Extractor -- "Writes Sources" --> Disk
    end

    User -- "Provides URI/Path" --> CLI
```
Sources: [unwebpack_sourcemap.py:1-262](), [README.md:18-43]()

### Security Context

Modern web development treats JavaScript as an **intermediate representation**. Developers write in high-level languages (TypeScript, Vue) and "compile" them into browser-interpretable bundles. `unwebpack-sourcemap` demonstrates that shipping source maps is equivalent to shipping the "binary" alongside its full source code.

This tool is intended for use by security researchers and developers to audit their own deployments. For more information on the risks of source map disclosure and how to mitigate them, see [Security Context and Use Cases](#1.2).

### Code Entity Mapping

The following diagram maps the internal logic of the `unwebpack_sourcemap.py` script to the physical files and processes it interacts with during an extraction run.

**Entity Mapping: Extraction Logic**
```mermaid
graph LR
    subgraph "Remote/Input Entities"
        SM_JSON["Source Map (JSON)"]
        HTML_DOC["index.html"]
    end

    subgraph "unwebpack_sourcemap.py"
        direction TB
        RE_MAP["re.compile(r'sourceMappingURL=(.*)')"]
        BS4["BeautifulSoup (SoupStrainer)"]
        WRITE_OP["_write_source()"]
        
        subgraph "PathSanitiser"
            PS_FUNC["sanitise_filesystem_path()"]
            TRAVERSAL["check_if_path_is_under()"]
        end
    end

    subgraph "Output Entities"
        SRC_FILE["Original Source File (e.g. App.tsx)"]
    end

    HTML_DOC --> BS4
    BS4 -- "Finds <script>" --> RE_MAP
    RE_MAP --> SM_JSON
    SM_JSON -- "sourcesContent" --> WRITE_OP
    WRITE_OP --> PS_FUNC
    PS_FUNC --> TRAVERSAL
    TRAVERSAL -- "Safe Write" --> SRC_FILE
```
Sources: [unwebpack_sourcemap.py:32-60](), [unwebpack_sourcemap.py:146-175](), [unwebpack_sourcemap.py:214-240]()

### Next Steps

*   To install the tool and run your first extraction, visit [Getting Started](#1.1).
*   To understand the technical risks and remediation strategies for Webpack deployments, visit [Security Context and Use Cases](#1.2).
*   To explore the architecture of the extraction engine, visit [Core Tool: unwebpack_sourcemap.py](#2).

Sources: [README.md:1-66](), [unwebpack_sourcemap.py:1-262]()

---


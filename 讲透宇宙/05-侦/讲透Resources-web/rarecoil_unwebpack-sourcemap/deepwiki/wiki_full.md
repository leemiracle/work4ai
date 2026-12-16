# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides step-by-step instructions for installing dependencies, setting up the Python environment, and executing the `unwebpack-sourcemap` tool. The tool is designed to recover original source code (such as TypeScript, JSX, or Vue components) from Webpack source maps by parsing the `sources` and `sourcesContent` fields within the map files.

### Prerequisites

The tool is written in Python 3 and requires a few external libraries for network requests and HTML parsing.

*   **Python 3.x**: Ensure you have a modern Python 3 environment installed.
*   **Pip**: The Python package installer is required to fetch dependencies listed in `requirements.txt`.

#### Dependencies
The project relies on the following key libraries:
*   `requests`: For fetching remote assets and source maps over HTTP/HTTPS [requirements.txt:5-5]().
*   `beautifulsoup4`: Used in "Detection Mode" to parse HTML and identify `<script>` tags [requirements.txt:1-1]().

Sources: [README.md:18-20](), [requirements.txt:1-8]()

---

### Installation

1.  **Clone the Repository**:
    Download the source code from GitHub to your local machine.

2.  **Set up a Virtual Environment (Recommended)**:
    While optional, it is best practice to use a virtual environment to avoid dependency conflicts.
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Requirements**:
    Install the necessary Python packages using `pip`.
    ```bash
    pip3 install -r requirements.txt
    ```

4.  **Prepare Output Directory**:
    The tool requires a destination directory to write the recovered files.
    ```bash
    mkdir output
    ```

Sources: [README.md:20-24](), [requirements.txt:1-8]()

---

### Basic Usage Modes

The tool operates in three primary modes depending on whether you have the source map file locally or need to discover it on a remote server.

#### 1. Local Mode
Use this when you have already downloaded a `.map` file to your local filesystem. This is the least "noisy" method as it performs no network requests.
```bash
./unwebpack_sourcemap.py --local /path/to/source.map output
```
*   **Flag**: `--local` [README.md:29-29]()
*   **Data Flow**: Reads file from disk -> Parses JSON -> Writes to `output`.

#### 2. Remote Mode
Use this when you have the direct URL to a hosted `.map` file.
```bash
./unwebpack_sourcemap.py https://example.com/assets/app.js.map output
```
*   **Data Flow**: Fetches URL via `requests` -> Parses JSON -> Writes to `output`. [README.md:35-35]()

#### 3. Detection Mode
This is the most automated mode. It crawls a target HTML page, finds all `<script>` tags, fetches the JavaScript files, and looks for the `sourceMappingURL` comment to find associated maps.
```bash
./unwebpack_sourcemap.py --detect https://example.com/app/ output
```
*   **Flag**: `--detect` [README.md:41-41]()
*   **Data Flow**: Fetches HTML -> `BeautifulSoup` extracts `<script src>` -> Fetches JS -> Regex finds `.map` URIs -> Fetches Maps -> Writes to `output`.

Sources: [README.md:26-42]()

---

### Implementation Overview

The extraction process is managed by the `SourceMapExtractor` class. It coordinates between fetching data and using the `PathSanitiser` class to ensure that the paths defined within the source map do not result in path traversal vulnerabilities on the host machine.

#### Data Flow and Entity Mapping

The following diagram illustrates how the CLI input flows through the system's core classes to produce the recovered source tree.

**Extraction Lifecycle Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User CLI Command"]
        Discovery["Asset Discovery"]
        Sanitization["Path Safety"]
        Output["Recovered Source Code"]
    end

    subgraph "Code Entity Space"
        CLI["unwebpack_sourcemap.py"]
        SME["class SourceMapExtractor"]
        PS["class PathSanitiser"]
        BS4["BeautifulSoup (SoupStrainer)"]
        
        CLI --> SME
        SME -- "--detect" --> BS4
        SME -- "Validates Paths" --> PS
        PS -- "sanitise_filesystem_path" --> SME
        SME -- "Writes File" --> Output
    end

    Input --> CLI
    BS4 --> Discovery
    Discovery --> SME
```
Sources: [README.md:29-42](), [requirements.txt:1-1]()

#### Component Responsibilities

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Orchestrator** | `SourceMapExtractor` | Handles the `run()` loop, network requests via `requests`, and JSON parsing of the `sourcesContent` array. |
| **Security Guard** | `PathSanitiser` | Prevents directory traversal by cleaning `webpack:///` prefixes and validating paths via `check_if_path_is_under`. |
| **HTML Parser** | `BeautifulSoup` | Used specifically in `--detect` mode to filter for `<script>` tags using a `SoupStrainer`. |

**Detailed Extraction Flow**
```mermaid
sequenceDiagram
    participant User
    participant SME as SourceMapExtractor
    participant Net as Remote Server
    participant PS as PathSanitiser

    User->>SME: run(uri, is_detect=True)
    SME->>Net: GET (HTML Page)
    Net-->>SME: 200 OK (HTML)
    SME->>SME: Extract <script src>
    SME->>Net: GET (Javascript Bundle)
    Net-->>SME: 200 OK (JS + sourceMappingURL)
    SME->>Net: GET (Source Map JSON)
    Net-->>SME: 200 OK (Map Data)
    loop For each source in Map
        SME->>PS: sanitise_filesystem_path(source_path)
        PS-->>SME: safe_local_path
        SME->>SME: Write sourcesContent to safe_local_path
    end
```
Sources: [README.md:11-15](), [README.md:38-42]()

---

# Page: Security Context and Use Cases

# Security Context and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unwebpack_sourcemap.py](unwebpack_sourcemap.py)

</details>



The `unwebpack-sourcemap` tool is designed to highlight a common misconfiguration in modern web development: the exposure of original source code through publicly accessible JavaScript source maps. As web applications shift toward complex Single Page Application (SPA) architectures, the boundary between "client-side script" and "proprietary source code" has blurred.

## The Vulnerability: Source Maps as Information Leakage

Modern web development relies on Webpack to transpile high-level languages (TypeScript, JSX, SASS) into browser-compatible JavaScript. This process often includes minification and obfuscation to reduce bundle size and provide a marginal layer of code protection [README.md:11-13]().

However, Webpack also generates source maps to assist in debugging. These maps are JSON files that map the minified production code back to the original uncompiled source. When these maps are served in production environments, they allow anyone to reconstruct the original development environment, including comments, internal logic, and potentially sensitive hardcoded configurations [README.md:13-15]().

### Data Leaked via Source Maps
The tool specifically targets the following fields within the source map JSON:
*   **`sources`**: An array of original file paths (e.g., `webpack:///src/components/Auth/Login.tsx`) [unwebpack_sourcemap.py:176-176]().
*   **`sourcesContent`**: An array containing the full, uncompiled text of each file listed in `sources` [unwebpack_sourcemap.py:176-176]().

### Intermediate Representation Concept
The tool's security motivation is based on the concept of JavaScript as an **intermediate representation** [README.md:15-15](). Developers often treat their TypeScript or JSX as "source" and the Webpack bundle as a "binary." Shipping a source map is functionally equivalent to shipping a C++ binary along with its full source code and symbols, drastically reducing the effort required for reverse engineering and vulnerability discovery [README.md:15-16]().

## System Data Flow: Discovery to Extraction

The following diagram illustrates how the `SourceMapExtractor` [unwebpack_sourcemap.py:25-26]() transitions from an external URL to a local reconstructed file system.

### Data Extraction Lifecycle
Title: Extraction Pipeline and Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Security Researcher"]
        WebPage["Vulnerable Web Page"]
        MapFile["Source Map JSON"]
        Output["Reconstructed Source Tree"]
    end

    subgraph "Code Entity Space (unwebpack_sourcemap.py)"
        CLI["argparse logic"]
        SME["SourceMapExtractor"]
        Detect["_detect_js_sourcemaps()"]
        GetRemote["_get_remote_data()"]
        ParseSM["_parse_sourcemap()"]
        PS["PathSanitiser"]
    end

    User -->|"--detect URI"| CLI
    CLI -->|init| SME
    SME -->|calls| Detect
    Detect -->|fetches HTML| GetRemote
    GetRemote -.-> WebPage
    Detect -->|regex match| MapURL["sourceMappingURL"]
    MapURL --> ParseSM
    ParseSM -->|loads JSON| MapFile
    ParseSM -->|iterates sources| PS
    PS -->|writes files| Output
```
**Sources:** [unwebpack_sourcemap.py:25-50](), [unwebpack_sourcemap.py:65-77](), [unwebpack_sourcemap.py:104-148](), [unwebpack_sourcemap.py:151-185]()

## Use Case: Automated Discovery (--detect)

The primary use case for security auditors is the `--detect` flag [unwebpack_sourcemap.py:59-60](). Instead of manually identifying map files, the tool automates the discovery process by crawling the target's DOM.

1.  **HTML Parsing**: The tool uses `BeautifulSoup` with a `SoupStrainer` to find all `<script src="...">` tags [unwebpack_sourcemap.py:111-113]().
2.  **Asset Retrieval**: It resolves the script URIs and fetches the JavaScript bundles [unwebpack_sourcemap.py:117-128]().
3.  **Regex Identification**: It inspects the last line of each JS file for the `sourceMappingURL` directive using the regex `\\/\\/#\s*sourceMappingURL=(.*)$` [unwebpack_sourcemap.py:130-132]().
4.  **Map Acquisition**: If found, it fetches the resulting `.map` file and begins the extraction process [unwebpack_sourcemap.py:133-146]().

### Path Reconstruction and Safety
Title: Path Sanitization Logic
```mermaid
graph LR
    subgraph "Source Map Input"
        RawPath["webpack:///./src/../config/secret.ts"]
    end

    subgraph "PathSanitiser (Code Entities)"
        SFSN["sanitise_filesystem_name()"]
        SFSP["sanitise_filesystem_path()"]
        Check["check_if_path_is_under()"]
    end

    subgraph "Local Filesystem"
        FinalPath["/output/src/config/secret.ts"]
    end

    RawPath --> SFSP
    SFSP -->|strip 'webpack://'| SFSN
    SFSN -->|Unicode NFKD| Check
    Check -->|Security Guard| FinalPath
```
**Sources:** [unwebpack_sourcemap.py:179-182](), [unwebpack_sourcemap.py:218-232](), [unwebpack_sourcemap.py:265-274]()

## Recommended Mitigations

To prevent the leak of source code via maps, developers should implement one of the following strategies [README.md:44-50]():

| Strategy | Implementation | Security Benefit |
| :--- | :--- | :--- |
| **Disable in Production** | Set `devtool: false` in `webpack.config.js`. | High: No map files are generated or served. |
| **Private Map Server** | Upload maps to an internal Sentry/Bugsnag instance or a firewalled server. | High: Maps are available for debugging but inaccessible to the public. |
| **Local-Only Maps** | Generate maps but do not include them in the deployment artifact. | Medium: Prevents external leaks but requires local access for debugging. |
| **ACL/Authentication** | Configure the web server (Nginx/Apache) to return 403 for `.map` files unless the request originates from a VPN/Developer IP. | High: Granular control over access. |

**Sources:** [README.md:44-50]()

---

# Page: Core Tool: unwebpack_sourcemap.py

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

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unwebpack_sourcemap.py](unwebpack_sourcemap.py)

</details>



The command-line interface (CLI) for `unwebpack_sourcemap.py` provides a unified entry point for extracting original source code from Webpack source maps. It supports three primary operational modes: local file extraction, direct remote URL extraction, and automated discovery via HTML crawling.

### Argument Specification

The CLI is implemented using the standard Python `argparse` library [unwebpack_sourcemap.py:214-232]().

#### Positional Arguments

| Argument | Description |
| :--- | :--- |
| `uri_or_file` | The target to process. Depending on flags, this is either a local filesystem path to a `.map` file, a direct URL to a `.map` file, or a URL to an HTML page for detection [unwebpack_sourcemap.py:228-228](). |
| `output_directory` | The local directory where the reconstructed source tree will be written [unwebpack_sourcemap.py:229-229](). |

#### Optional Flags

| Flag | Description |
| :--- | :--- |
| `-l`, `--local` | Treat `uri_or_file` as a local file path rather than a URL [unwebpack_sourcemap.py:216-216](). |
| `-d`, `--detect` | Attempt to discover source maps by parsing the HTML at the provided URI, finding `<script>` tags, and following `sourceMappingURL` comments [unwebpack_sourcemap.py:218-218](). |
| `-m`, `--make-directory` | Automatically create the `output_directory` if it does not exist [unwebpack_sourcemap.py:220-220](). |
| `-k`, `--disable-ssl-verification` | Disable SSL certificate validation for remote requests. Useful for targets with self-signed certificates [unwebpack_sourcemap.py:222-222](). |
| `--dangerously-write-paths` | Disable path sanitization. **Warning:** This allows the tool to write files outside the output directory if the source map contains malicious relative paths (e.g., `../../`) [unwebpack_sourcemap.py:224-226](). |

**Sources:** [unwebpack_sourcemap.py:214-232]()

---

### Data Flow and Initialization

When the script is executed, the `argparse` namespace is converted into a dictionary and passed to the `SourceMapExtractor` constructor [unwebpack_sourcemap.py:236-238]().

#### CLI to Class Mapping
The following diagram illustrates how CLI arguments map to the internal state of the `SourceMapExtractor` class.

**CLI Argument Mapping to SourceMapExtractor**
```mermaid
graph TD
    subgraph "CLI Inputs (argparse)"
        A["uri_or_file"]
        B["output_directory"]
        C["--local"]
        D["--detect"]
        E["--make-directory"]
        F["--disable-ssl-verification"]
    end

    subgraph "SourceMapExtractor.__init__"
        A -->|_validate_target| G["_target"]
        B --> H["_output_directory"]
        C --> I["_is_local (bool)"]
        D --> J["_attempt_sourcemap_detection (bool)"]
        F --> K["disable_verify_ssl (bool)"]
    end

    subgraph "PathSanitiser"
        B --> L["base_path"]
        H --> L
    end

    I --> M["run() logic branch"]
    J --> M
```
**Sources:** [unwebpack_sourcemap.py:37-63](), [unwebpack_sourcemap.py:235-238]()

---

### Usage Modes and Examples

#### 1. Local Extraction Mode
Used when you have already downloaded a `.map` file to your local machine.

```bash
python3 unwebpack_sourcemap.py --local ./assets/app.js.map ./reconstructed_code
```
*   **Implementation:** The script calls `_validate_target` to ensure the file exists [unwebpack_sourcemap.py:82-85](), then reads the file directly into `_parse_sourcemap` [unwebpack_sourcemap.py:76-76]().

#### 2. Remote URL Mode
Used to pull a source map directly from a known URL.

```bash
python3 unwebpack_sourcemap.py https://example.com/static/js/main.chunk.js.map ./output
```
*   **Implementation:** The script performs a GET request via `_get_remote_data` [unwebpack_sourcemap.py:97-97]() and passes the resulting string to the parser [unwebpack_sourcemap.py:99-99]().

#### 3. Automated Detection Mode
The most common "offensive" or "audit" mode. It crawls a web page to find linked source maps.

```bash
python3 unwebpack_sourcemap.py --detect --make-directory https://example.com/app/ ./output
```
*   **Implementation:**
    1.  Fetches the HTML at the URI [unwebpack_sourcemap.py:107-107]().
    2.  Uses `BeautifulSoup` with a `SoupStrainer` to find all `<script src="...">` tags [unwebpack_sourcemap.py:111-113]().
    3.  Downloads each JS file and searches the last line for the `sourceMappingURL=` regex [unwebpack_sourcemap.py:130-132]().
    4.  Queues every discovered map for extraction [unwebpack_sourcemap.py:146-148]().

**Sources:** [unwebpack_sourcemap.py:65-77](), [unwebpack_sourcemap.py:104-148](), [README.md:26-42]()

---

### Internal Execution Logic

The `run()` method acts as the primary controller, branching based on the flags set during CLI initialization.

**SourceMapExtractor.run() Execution Flow**
```mermaid
flowchart TD
    START["run()"] --> IS_LOCAL{"_is_local?"}
    
    IS_LOCAL -- "True" --> PARSE_LOCAL["_parse_sourcemap(_target)"]
    
    IS_LOCAL -- "False" --> IS_DETECT{"_attempt_sourcemap_detection?"}
    
    IS_DETECT -- "True" --> DETECT["_detect_js_sourcemaps(_target)"]
    DETECT --> LOOP_MAPS{"For each map found"}
    LOOP_MAPS --> REMOTE_PARSE["_parse_remote_sourcemap(uri)"]
    
    IS_DETECT -- "False" --> REMOTE_PARSE
    
    PARSE_LOCAL --> FINISH["End Execution"]
    REMOTE_PARSE --> FINISH
```
**Sources:** [unwebpack_sourcemap.py:65-77](), [unwebpack_sourcemap.py:95-101]()

---

# Page: SourceMapExtractor: Extraction Pipeline

# SourceMapExtractor: Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unwebpack_sourcemap.py](unwebpack_sourcemap.py)

</details>



The `SourceMapExtractor` class is the core engine of the `unwebpack-sourcemap` tool. It manages the lifecycle of source map acquisition, validation, JSON parsing, and the eventual reconstruction of the original source tree on the local filesystem.

### Class Overview and Initialization

The `SourceMapExtractor` is initialized with an `options` dictionary derived from CLI arguments. During `__init__`, the class establishes the output environment and configures security parameters.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `__init__` | Validates `output_directory`, creates it if requested, and initializes the `PathSanitiser`. | [unwebpack_sourcemap.py:37-63]() |
| `_output_directory` | Absolute path where extracted source files will be written. | [unwebpack_sourcemap.py:42-42]() |
| `_path_sanitiser` | Instance of `PathSanitiser` used to prevent path traversal during extraction. | [unwebpack_sourcemap.py:49-49]() |
| `_validate_target` | Ensures the input is a valid local file path or a URI with a proper scheme. | [unwebpack_sourcemap.py:79-93]() |

**Sources:** [unwebpack_sourcemap.py:25-63](), [unwebpack_sourcemap.py:79-93]()

---

### The Extraction Lifecycle (`run`)

The `run()` method serves as the entry point for the extraction process. It branches into three primary acquisition paths based on the provided configuration:

1.  **Local Mode**: Directly parses a `.map` file located on the local disk.
2.  **Remote Mode (Direct)**: Fetches a source map from a specific URL.
3.  **Detection Mode**: Crawls a remote HTML page to discover linked JavaScript files and their associated source maps.

#### Extraction Pipeline Flow
The following diagram maps the logical flow of the `run()` method to the internal function calls:

```mermaid
graph TD
    subgraph "Natural Language Space"
        START("Start Extraction")
        LOCAL("Local File Path")
        REMOTE("Remote URL")
        DETECT("HTML Discovery")
    end

    subgraph "Code Entity Space: SourceMapExtractor"
        RUN["run()"]
        VAL["_validate_target()"]
        PARSE_S["_parse_sourcemap()"]
        PARSE_R["_parse_remote_sourcemap()"]
        DET_JS["_detect_js_sourcemaps()"]
        GET_REM["_get_remote_data()"]
    end

    START --> RUN
    RUN --> VAL
    VAL -- "self._is_local == True" --> PARSE_S
    VAL -- "self._is_local == False" --> REMOTE_DECISION{Detection Mode?}
    
    REMOTE_DECISION -- "No" --> PARSE_R
    REMOTE_DECISION -- "Yes" --> DET_JS
    
    DET_JS --> GET_REM
    PARSE_R --> GET_REM
    PARSE_R --> PARSE_S
    DET_JS -- "For each map found" --> PARSE_R
```
**Sources:** [unwebpack_sourcemap.py:65-77](), [unwebpack_sourcemap.py:95-102](), [unwebpack_sourcemap.py:104-148]()

---

### Acquisition Paths

#### 1. Local File Extraction
When the `--local` flag is used, `_validate_target` converts the input to an absolute path and verifies its existence [unwebpack_sourcemap.py:82-85](). The file is then read directly in `_parse_sourcemap` [unwebpack_sourcemap.py:153-156]().

#### 2. Direct Remote URL
If a URI is provided without the `--detect` flag, the tool attempts to download the target directly via `_get_remote_data`. It issues a warning if the URI does not end in `.map` but continues the attempt [unwebpack_sourcemap.py:91-92]().

#### 3. HTML Detection and Discovery
This mode is triggered by the `--detect` flag. The tool fetches the HTML at the target URI and parses it to find `<script src="...">` tags. It then inspects each JavaScript asset for a `sourceMappingURL` comment.

For details on the crawling and regex matching logic, see [Detection Mode: HTML Crawling and sourceMappingURL Discovery](#2.2.1).

**Sources:** [unwebpack_sourcemap.py:82-92](), [unwebpack_sourcemap.py:104-148]()

---

### JSON Parsing and Source Reconstruction

Once the source map data is acquired (either from disk or via HTTP), `_parse_sourcemap` processes the JSON content.

#### Field Extraction
The tool specifically looks for two key fields in the source map JSON:
*   `sources`: An array of original file paths (e.g., `webpack:///src/app.js`).
*   `sourcesContent`: An array of strings containing the actual source code for each file.

The tool performs a length check to ensure these arrays match [unwebpack_sourcemap.py:173-174](). It then iterates through both arrays simultaneously using `zip()` [unwebpack_sourcemap.py:176]().

#### File Write Operations
For each entry in the source map, the tool:
1.  **Sanitizes the path**: Removes `webpack:///` prefixes and handles traversal attempts [unwebpack_sourcemap.py:179]().
2.  **Writes to disk**: Creates the necessary directory structure within the `_output_directory` and writes the `sourcesContent` to the resulting file path.

```mermaid
graph LR
    subgraph "JSON Structure"
        MAP["map_object"]
        SRC["sources[]"]
        CON["sourcesContent[]"]
    end

    subgraph "Processing Logic"
        ZIP["zip(sources, sourcesContent)"]
        SANI["_get_sanitised_file_path()"]
        WRITE["File Write Operation"]
    end

    MAP --> SRC
    MAP --> CON
    SRC --> ZIP
    CON --> ZIP
    ZIP --> SANI
    SANI --> WRITE
```

**Sources:** [unwebpack_sourcemap.py:161-182]()

---

# Page: Detection Mode: HTML Crawling and sourceMappingURL Discovery

# Detection Mode: HTML Crawling and sourceMappingURL Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unwebpack_sourcemap.py](unwebpack_sourcemap.py)

</details>



Detection mode is a specialized pipeline within `unwebpack-sourcemap` triggered by the `--detect` flag. Instead of targeting a known `.map` file, the tool crawls a remote HTML page to discover JavaScript assets and identify their associated source maps via the `sourceMappingURL` directive.

## Overview of the Detection Pipeline

When the `SourceMapExtractor` is initialized with the `detect` option set to `True` [unwebpack_sourcemap.py:59-60](), the `run()` method diverts the execution flow to the discovery logic [unwebpack_sourcemap.py:68-69](). This process transforms a single target URI into a queue of discovered source map URIs which are then processed individually.

### System Flow: From HTML to Map URI

The following diagram illustrates the data flow from the initial HTTP request to the final extraction queue.

**HTML Discovery and Asset Resolution Flow**
```mermaid
graph TD
    subgraph "Phase 1: HTML Analysis"
    A["SourceMapExtractor.run()"] --> B["_detect_js_sourcemaps(uri)"]
    B --> C["_get_remote_data(uri)"]
    C --> D["BeautifulSoup (SoupStrainer: 'script')"]
    end

    subgraph "Phase 2: JS Asset Processing"
    D --> E["Iterate <script src='...'>"]
    E --> F["Resolve Relative URIs"]
    F --> G["_get_remote_data(js_uri)"]
    end

    subgraph "Phase 3: Directive Discovery"
    G --> H["Extract Last Line of JS"]
    H --> I["Regex Match: sourceMappingURL"]
    I --> J["Resolve Map URI"]
    J --> K["Queue for _parse_remote_sourcemap()"]
    end
```
**Sources:** [unwebpack_sourcemap.py:65-74](), [unwebpack_sourcemap.py:104-148]()

---

## Implementation Details

### 1. HTML Parsing with SoupStrainer
The tool uses `BeautifulSoup` with a `SoupStrainer` to minimize memory overhead. It specifically targets `<script>` tags that possess a `src` attribute [unwebpack_sourcemap.py:111-113]().

*   **Function:** `_detect_js_sourcemaps(self, uri)` [unwebpack_sourcemap.py:104]()
*   **Filter:** `SoupStrainer("script", src=True)` [unwebpack_sourcemap.py:111]()

### 2. URI Resolution Logic
For every discovered script, the tool must resolve the absolute path to the JavaScript file. This handles both absolute URLs (with schemes like `https://`) and relative paths [unwebpack_sourcemap.py:118-126]().

| Scenario | Logic | Implementation |
| :--- | :--- | :--- |
| **Absolute URI** | Uses the `src` as is. | [unwebpack_sourcemap.py:121-122]() |
| **Relative URI** | Combines the target's scheme and netloc with the script's path. | [unwebpack_sourcemap.py:124-126]() |

### 3. Regex Discovery of sourceMappingURL
Once the JavaScript asset is fetched via `_get_remote_data` [unwebpack_sourcemap.py:128](), the tool examines the **last line** of the file [unwebpack_sourcemap.py:130](). Standard Webpack builds append a comment pointing to the source map.

The extraction uses the following regular expression:
`\\/\\/#\s*sourceMappingURL=(.*)$` [unwebpack_sourcemap.py:131-132]()

### 4. Mapping Resolution
If a `sourceMappingURL` is found, it may be a relative filename (e.g., `app.js.map`) or a full URL. The tool resolves these relative to the directory containing the JavaScript file [unwebpack_sourcemap.py:140-144]().

**Sources:** [unwebpack_sourcemap.py:117-148]()

---

## Code Entity Map: Detection Subsystem

The following diagram maps the logical steps of the detection process to the specific internal methods and external library calls used in `unwebpack_sourcemap.py`.

**Code Entity Association Diagram**
```mermaid
graph LR
    subgraph "unwebpack_sourcemap.py"
        direction TB
        SME["class SourceMapExtractor"]
        DET["_detect_js_sourcemaps()"]
        GRD["_get_remote_data()"]
        PRM["_parse_remote_sourcemap()"]
        
        SME --> DET
        DET --> GRD
        DET --> PRM
    end

    subgraph "External Libraries"
        BS4["bs4.BeautifulSoup"]
        SS["bs4.SoupStrainer"]
        REQ["requests.get (via _get_remote_data)"]
        RE["re.search (regex)"]
    end

    DET -- "Uses" --> BS4
    DET -- "Filters with" --> SS
    GRD -- "Fetches HTML/JS" --> REQ
    DET -- "Identifies Map" --> RE
```
**Sources:** [unwebpack_sourcemap.py:25-32](), [unwebpack_sourcemap.py:104-148](), [unwebpack_sourcemap.py:21-22]()

## Error Handling in Detection
The detection pipeline includes several guards to ensure robustness during the crawl:
*   **HTML Parse Failures:** If `BeautifulSoup` fails to process the returned data, a `SourceMapExtractorError` is raised [unwebpack_sourcemap.py:112-115]().
*   **Missing Directives:** If a script does not contain a `sourceMappingURL` on its last line, it is silently skipped [unwebpack_sourcemap.py:133]().
*   **Network Failures:** Errors during the fetching of individual JS assets are handled by `_get_remote_data`, which returns `None` if the asset is unreachable [unwebpack_sourcemap.py:128]().

**Sources:** [unwebpack_sourcemap.py:104-148]()

---

# Page: PathSanitiser: Safe Path Construction

# PathSanitiser: Safe Path Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unwebpack_sourcemap.py](unwebpack_sourcemap.py)

</details>



The `PathSanitiser` class is a critical security component of the `unwebpack-sourcemap` tool. Its primary role is to ensure that the file paths extracted from Webpack source maps are safe to write to the local filesystem. Because source maps are often generated from untrusted remote sources, they may contain malicious path strings (e.g., `../../etc/passwd`) designed to perform path traversal attacks. `PathSanitiser` mitigates these risks by normalizing, cleaning, and validating every path before any file operation occurs.

### Role and Initialization

The `PathSanitiser` is initialized within the `SourceMapExtractor` constructor [unwebpack_sourcemap.py:49](). It takes the absolute path of the user-defined output directory as its base. This base directory acts as a "jail"; the sanitiser ensures that no extracted file can be written outside of this boundary.

```mermaid
graph TD
    subgraph "SourceMapExtractor Initialization"
        A["CLI Arguments"] --> B["SourceMapExtractor.__init__"]
        B --> C["os.path.abspath(output_directory)"]
        C --> D["PathSanitiser(base_path)"]
    end

    subgraph "PathSanitiser Logic"
        D --> E["self._base_path"]
    end
```
Sources: [unwebpack_sourcemap.py:37-50]()

---

### Core Sanitisation Methods

The class provides two main layers of protection: individual name sanitisation and full path validation.

#### 1. `sanitise_filesystem_name(name)`
This method processes individual directory or file names. It is designed to strip potentially dangerous characters and normalize Unicode to prevent filesystem-specific exploits.

*   **Unicode Normalization**: It uses `NFKD` normalization [unwebpack_sourcemap.py:196]() to decompose combined characters. This ensures that visually similar characters are treated consistently and that non-ASCII characters are handled safely.
*   **Character Filtering**: It removes any character that is not an alphanumeric, a space, a period, a hyphen, or an underscore [unwebpack_sourcemap.py:198]().
*   **Empty Name Handling**: If the sanitisation process results in an empty string, it defaults the name to `_` to prevent invalid path segments [unwebpack_sourcemap.py:202]().

#### 2. `sanitise_filesystem_path(path)`
This method handles the full relative path provided in the source map (e.g., `webpack:///./src/app.js`).

*   **Prefix Removal**: It identifies and strips common Webpack prefixes like `webpack:///` [unwebpack_sourcemap.py:214-216]().
*   **Segment Processing**: The path is split into segments. Each segment is passed through `sanitise_filesystem_name` [unwebpack_sourcemap.py:221]().
*   **Traversal Prevention**: It explicitly ignores relative path markers like `.` or `..` [unwebpack_sourcemap.py:220](). This prevents an attacker from using `../` to climb out of the output directory.

Sources: [unwebpack_sourcemap.py:193-224]()

---

### Security Guard: `check_if_path_is_under`

The final and most important line of defense is the `check_if_path_is_under` method. This function acts as a security guard that verifies the final resolved path.

| Feature | Implementation Detail |
| :--- | :--- |
| **Input** | A destination path (base + sanitised relative path). |
| **Logic** | Compares the common prefix of the base path and the destination path. |
| **Requirement** | The `os.path.commonprefix` must match the `_base_path` exactly [unwebpack_sourcemap.py:231](). |
| **Outcome** | Returns `True` if the path is safe (inside the jail), `False` otherwise. |

```mermaid
sequenceDiagram
    participant SME as SourceMapExtractor
    participant PS as PathSanitiser
    
    SME->>PS: sanitise_filesystem_path("webpack:///../etc/passwd")
    PS->>PS: Strip "webpack:///"
    PS->>PS: Split segments ["..", "etc", "passwd"]
    PS->>PS: Ignore ".." segment
    PS-->>SME: "etc/passwd"
    
    SME->>SME: Join base_path + "etc/passwd"
    SME->>PS: check_if_path_is_under(final_path)
    PS->>PS: os.path.commonprefix([base, final])
    alt is under base
        PS-->>SME: True (Safe)
    else is NOT under base
        PS-->>SME: False (Unsafe)
    end
```
Sources: [unwebpack_sourcemap.py:226-233]()

---

### Data Flow for Path Construction

When `SourceMapExtractor` iterates through the `sources` array in a source map, it follows a strict pipeline to generate a local file path.

1.  **Extraction**: The raw source string is retrieved from the `sources` array [unwebpack_sourcemap.py:176]().
2.  **Relative Sanitisation**: `_path_sanitiser.sanitise_filesystem_path` cleans the string [unwebpack_sourcemap.py:179]().
3.  **Absolute Construction**: The sanitised relative path is joined with the `_output_directory` [unwebpack_sourcemap.py:186]().
4.  **Validation**: The resulting absolute path is checked via `check_if_path_is_under` [unwebpack_sourcemap.py:187]().
5.  **Execution**: Only if validation passes are the parent directories created and the file written to disk [unwebpack_sourcemap.py:188-191]().

Sources: [unwebpack_sourcemap.py:176-191]()

---

# Page: Example Vulnerable Application (example-react-ts-app)

# Example Vulnerable Application (example-react-ts-app)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-react-ts-app/README.md](example-react-ts-app/README.md)
- [example-react-ts-app/package-lock.json](example-react-ts-app/package-lock.json)
- [example-react-ts-app/package.json](example-react-ts-app/package.json)

</details>



The `example-react-ts-app` is a bundled React and TypeScript demonstration project included in the repository to serve as a live target for the `unwebpack-sourcemap` tool. It functions as a proof-of-concept for source map leakage, showing how modern build pipelines can unintentionally expose original source code, directory structures, and comments to the public web.

The application is based on a standard starter kit featuring Webpack 4, TypeScript 3, and Babel 7 [example-react-ts-app/package.json:4-13](). It provides a realistic environment where developers might mistakenly deploy production builds with `devtool` settings that generate and link `.map` files.

### High-Level Architecture

The application is structured into three main areas: the build configuration, the React source code, and a testing suite.

| Component | Role | Key Files |
| --- | --- | --- |
| **Build System** | Orchestrates transpilation and bundling via Webpack. | `configs/webpack/`, `express.js` |
| **Source Code** | The actual React+TS logic that becomes the "leaked" target. | `src/components/`, `src/index.tsx` |
| **Testing** | Jest infrastructure to ensure app stability. | `configs/jest.json`, `src/__tests__/` |

### Code-to-System Mapping

The following diagram illustrates how the various components of the example application interact to create a "vulnerable" state that the Python tool can then exploit.

**Vulnerability Lifecycle Diagram**

```mermaid
graph TD
    subgraph "Development Space"
        A["src/index.tsx"] -- "imports" --> B["src/components/App.tsx"]
        B -- "styles" --> C["src/assets/scss/App.scss"]
    end

    subgraph "Build Space (Webpack)"
        D["configs/webpack/prod.js"] -- "uses" --> E["configs/webpack/common.js"]
        F["package.json"] -- "yarn run start-prod" --> D
    end

    subgraph "Exposed Web Space"
        G["dist/main.js"]
        H["dist/main.js.map"]
        I["express.js"] -- "serves" --> G
        I -- "serves" --> H
    end

    A & B & C --> D
    D --> G
    D --> H
    H -. "contains" .-> A
    H -. "contains" .-> B
```
**Sources:** [example-react-ts-app/package.json:25-33](), [example-react-ts-app/README.md:28-34]()

### Sub-System Overviews

#### Build System and Configuration
The application uses a modular Webpack configuration. The production build is specifically configured to emit source maps, which is the core "vulnerability" being demonstrated. When running the `start-prod` script, an Express server is spawned to serve the contents of the `dist/` directory, making the maps accessible over HTTP.

For details, see [Build System and Configuration](#3.1).

#### Application Source Code
The source code consists of a React component tree written in TypeScript (`.tsx`). It includes assets like SASS stylesheets and SVGs. When the `unwebpack-sourcemap` tool is run against this application, it recreates the exact directory structure found in `src/`, including the original TypeScript files before they were transpiled to JavaScript.

For details, see [Application Source Code](#3.2).

#### Testing Infrastructure
The project includes a full testing setup using Jest. While the tests themselves are typically not part of the production bundle, the configuration (e.g., `jest.preprocessor.js`) shows how TypeScript is handled in the project's ecosystem.

For details, see [Testing Infrastructure](#3.3).

### Execution Flow

The following diagram maps the npm scripts defined in `package.json` to the resulting system state.

**Command Flow to Vulnerability**

```mermaid
graph LR
    subgraph "User Commands"
        CMD["yarn run start-prod"]
    end

    subgraph "package.json scripts"
        BUILD["build"]
        CLEAN["clean-dist"]
        EXPRESS["node express.js"]
    end

    subgraph "Resulting State"
        PORT3000["localhost:3000"]
        MAPS["Source Maps Active"]
    end

    CMD --> BUILD
    BUILD --> CLEAN
    BUILD --> EXPRESS
    EXPRESS --> PORT3000
    PORT3000 --- MAPS
```
**Sources:** [example-react-ts-app/package.json:25-33](), [example-react-ts-app/README.md:37-47]()

### Summary of Scripts
The application provides several `yarn` (or `npm`) commands to manage its lifecycle:
* `start-dev`: Serves the app with Hot Module Replacement (HMR) at `http://localhost:8080` [example-react-ts-app/README.md:21-26]().
* `start-prod`: Builds the production assets and serves them at `http://localhost:3000`. This is the primary target for testing the extraction tool [example-react-ts-app/README.md:28-34]().
* `test`: Executes the Jest test suite [example-react-ts-app/package.json:32]().
* `lint`: Runs `tslint` to check code quality [example-react-ts-app/package.json:28]().

**Sources:** [example-react-ts-app/package.json:1-68](), [example-react-ts-app/README.md:1-53]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-react-ts-app/.babelrc](example-react-ts-app/.babelrc)
- [example-react-ts-app/configs/webpack/common.js](example-react-ts-app/configs/webpack/common.js)
- [example-react-ts-app/configs/webpack/dev.js](example-react-ts-app/configs/webpack/dev.js)
- [example-react-ts-app/configs/webpack/prod.js](example-react-ts-app/configs/webpack/prod.js)
- [example-react-ts-app/express.js](example-react-ts-app/express.js)
- [example-react-ts-app/package-lock.json](example-react-ts-app/package-lock.json)
- [example-react-ts-app/package.json](example-react-ts-app/package.json)
- [example-react-ts-app/tsconfig.json](example-react-ts-app/tsconfig.json)
- [example-react-ts-app/tslint.json](example-react-ts-app/tslint.json)

</details>



This page details the build pipeline and configuration for the `example-react-ts-app`. The application is designed to demonstrate how a standard Webpack-based build process can be configured to leak original source code through the emission of source maps in a production environment.

## Webpack Build Pipeline

The project uses a modular Webpack configuration strategy, leveraging `webpack-merge` [example-react-ts-app/package.json:64]() to combine a shared base configuration with environment-specific overrides.

### Configuration Hierarchy

1.  **Common Configuration (`common.js`)**: Defines the shared module rules for transpiling JavaScript (Babel), TypeScript (Awesome TypeScript Loader), and assets like SCSS and images [example-react-ts-app/configs/webpack/common.js:6-54]().
2.  **Development Configuration (`dev.js`)**: Inherits from common and enables Hot Module Replacement (HMR) via `react-hot-loader` and `webpack-dev-server` [example-react-ts-app/configs/webpack/dev.js:6-22]().
3.  **Production Configuration (`prod.js`)**: Inherits from common and optimizes the output for deployment, including minification and file hashing [example-react-ts-app/configs/webpack/prod.js:7-17]().

### Intentional Source Map Vulnerability

The vulnerability demonstrated by this project is explicitly configured in the production Webpack settings. While development uses `cheap-module-eval-source-map` for speed [example-react-ts-app/configs/webpack/dev.js:17](), the production config sets `devtool` to `source-map` [example-react-ts-app/configs/webpack/prod.js:15](). This instructs Webpack to generate full, separate `.map` files containing the original source code, which are then served alongside the minified bundles.

### Webpack Configuration Data Flow

The following diagram illustrates how the different configuration files interact to produce the final build artifacts.

**Build Configuration Inheritance and Output**
```mermaid
graph TD
    subgraph "Config Entities"
        C["common.js"]
        D["dev.js"]
        P["prod.js"]
    end

    subgraph "Build Processes"
        WDS["webpack-dev-server"]
        WPC["webpack -p"]
    end

    subgraph "Output Artifacts"
        MEM["Memory (HMR)"]
        DIST["/dist/js/bundle.[hash].min.js"]
        MAP["/dist/js/bundle.[hash].min.js.map"]
    end

    C -->|"merge()"| D
    C -->|"merge()"| P
    
    D --> WDS
    WDS --> MEM
    
    P --> WPC
    WPC --> DIST
    WPC --> MAP
    
    style MAP stroke-dasharray: 5 5
```
Sources: [example-react-ts-app/configs/webpack/common.js:6-54](), [example-react-ts-app/configs/webpack/dev.js:6-22](), [example-react-ts-app/configs/webpack/prod.js:7-17](), [example-react-ts-app/package.json:25-33]()

## Transpilation and Compilation Settings

The build system coordinates several transpilers to convert modern TypeScript and React code into browser-compatible ES5.

### TypeScript (`tsconfig.json`)
The TypeScript compiler (`tsc`) is configured via `tsconfig.json`. Key settings include:
*   **Target**: `es5` to ensure compatibility with older browsers [example-react-ts-app/tsconfig.json:7]().
*   **JSX**: `react` to support `.tsx` files [example-react-ts-app/tsconfig.json:8]().
*   **Source Maps**: `sourceMap: true` is enabled at the compiler level to ensure type information is preserved during the first stage of compilation [example-react-ts-app/tsconfig.json:4]().

### Babel (`.babelrc`)
Babel acts as the secondary transpilation layer, handling React-specific transforms and minification.
*   **Presets**: Uses `@babel/preset-env` and `@babel/preset-react` [example-react-ts-app/.babelrc:2-5]().
*   **Production**: Specifically uses the `minify` preset when the environment is set to production [example-react-ts-app/.babelrc:11]().

### Code Quality (`tslint.json`)
The project enforces coding standards using TSLint. Rules are defined for both standard JavaScript and TypeScript, including enforcement of semicolons, double quotes, and indentation [example-react-ts-app/tslint.json:1-101]().

**Transpilation Data Flow**
```mermaid
graph LR
    subgraph "Input"
        TSX["App.tsx"]
        SCSS["App.scss"]
    end

    subgraph "Loaders"
        ATL["awesome-typescript-loader"]
        BL["babel-loader"]
        SL["sass-loader"]
    end

    subgraph "Configuration"
        TSCONF["tsconfig.json"]
        BRC[".babelrc"]
    end

    TSX --> ATL
    TSCONF -.-> ATL
    ATL --> BL
    BRC -.-> BL
    SCSS --> SL
    
    BL -->|"Bundle"| BUNDLE["bundle.js"]
    BL -->|"Map"| SOURCEMAP["bundle.js.map"]
```
Sources: [example-react-ts-app/configs/webpack/common.js:12-41](), [example-react-ts-app/tsconfig.json:2-10](), [example-react-ts-app/.babelrc:1-17]()

## Production Server (`express.js`)

To simulate a real-world deployment, the project includes a simple Express.js server. This server is used to host the contents of the `/dist` directory after a production build.

*   **Static Hosting**: It uses `express.static` to serve all files in the `dist` directory [example-react-ts-app/express.js:6]().
*   **Port**: Listens on port `3000` [example-react-ts-app/express.js:3]().
*   **Vulnerability Exposure**: Because `webpack -p` generates `.map` files into the `/dist` folder [example-react-ts-app/configs/webpack/prod.js:10-15](), and Express serves the entire folder, the source maps become publicly accessible via `http://localhost:3000/js/bundle.[hash].min.js.map`.

Sources: [example-react-ts-app/express.js:1-11](), [example-react-ts-app/package.json:31]()

## Build Commands

The following scripts in `package.json` manage the build lifecycle:

| Command | Action | File Reference |
| :--- | :--- | :--- |
| `yarn run build` | Cleans `dist` and runs Webpack in production mode. | [package.json:26]() |
| `yarn run start-dev` | Starts the `webpack-dev-server` with HMR. | [package.json:30]() |
| `yarn run start-prod` | Builds the app and starts the Express production server. | [package.json:31]() |
| `yarn run lint` | Executes TSLint against the `src` directory. | [package.json:28]() |

Sources: [example-react-ts-app/package.json:25-33]()

---

# Page: Application Source Code

# Application Source Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-react-ts-app/src/assets/img/react_logo.svg](example-react-ts-app/src/assets/img/react_logo.svg)
- [example-react-ts-app/src/assets/scss/App.scss](example-react-ts-app/src/assets/scss/App.scss)
- [example-react-ts-app/src/components/App.tsx](example-react-ts-app/src/components/App.tsx)
- [example-react-ts-app/src/index.html.ejs](example-react-ts-app/src/index.html.ejs)
- [example-react-ts-app/src/index.tsx](example-react-ts-app/src/index.tsx)

</details>



The `example-react-ts-app` serves as a demonstration target for the `unwebpack-sourcemap` tool. It is a functional React application written in TypeScript that intentionally exposes its source code through production source maps. This page documents the specific source files that comprise the application and how they are structured to be recovered by the extraction process.

### Purpose and Scope

The application source code is designed to represent a modern frontend stack, utilizing:
*   **React** for component-based UI [example-react-ts-app/src/components/App.tsx:12-13]().
*   **TypeScript** for type-safe logic [example-react-ts-app/src/index.tsx:1-5]().
*   **SASS (SCSS)** for modular styling [example-react-ts-app/src/assets/scss/App.scss:4-12]().
*   **HMR (Hot Module Replacement)** for development efficiency [example-react-ts-app/src/index.tsx:18-29]().

When the `unwebpack-sourcemap` tool runs against this application, it reconstructs the original directory structure (e.g., `src/components/`, `src/assets/scss/`) and restores the exact contents of these files from the `sourcesContent` field of the Webpack source map.

### Entry Point and HMR Wiring

The application entry point is `index.tsx`. It handles the initial mounting of the React tree to the DOM and implements the Hot Module Replacement (HMR) interface.

#### Logic Flow: Application Mounting
1.  **DOM Target**: The script identifies the HTML element with the ID `root` [example-react-ts-app/src/index.tsx:6]().
2.  **Initial Render**: The `App` component is wrapped in an `AppContainer` (from `react-hot-loader`) and rendered into the `rootEl` [example-react-ts-app/src/index.tsx:8-13]().
3.  **HMR Interface**: The script checks for `module.hot`. If present, it listens for changes to the `App` component and re-renders the updated module without a full page reload [example-react-ts-app/src/index.tsx:18-29]().

**Application Initialization Flow**
```mermaid
graph TD
    subgraph "Browser Runtime"
        index["index.tsx"]
        root["#root (DOM Element)"]
    end

    subgraph "React Components"
        AppContainer["AppContainer (react-hot-loader)"]
        App["App Component"]
    end

    index -- "1. getElementById('root')" --> root
    index -- "2. render()" --> AppContainer
    AppContainer -- "3. contains" --> App
    index -- "4. module.hot.accept()" --> App
```
Sources: [example-react-ts-app/src/index.tsx:1-29]()

### Main Component: App.tsx

The `App.tsx` file defines the primary UI component. It is a TypeScript class component that demonstrates the integration of external libraries and styles.

*   **External Integration**: It imports a `FakeLibrary` class to demonstrate how logic from other local files is bundled and mapped [example-react-ts-app/src/components/App.tsx:3-7]().
*   **Styling**: It imports `App.scss`, which Webpack's `sass-loader` and `css-loader` process into the final bundle [example-react-ts-app/src/components/App.tsx:2]().
*   **Explanatory Content**: The component renders text explaining that although it has been minified by the `TerserPlugin`, the source maps allow for full recovery of the original build tree [example-react-ts-app/src/components/App.tsx:17-31]().

Sources: [example-react-ts-app/src/components/App.tsx:1-34]()

### Assets and Templates

The application includes non-code assets that are also referenced within the source maps.

#### SASS Styles (`App.scss`)
The stylesheet uses SASS variables (`$bg-color`, `$border-color`) and nested selectors [example-react-ts-app/src/assets/scss/App.scss:1-12](). When extracted, the original SCSS syntax is preserved because the source map points to the original source file before transpilation.

#### HTML Template (`index.html.ejs`)
The `index.html.ejs` file is a template used by `HtmlWebpackPlugin`. It contains conditional logic to load different versions of React based on the Webpack environment mode (`production` vs `development`) [example-react-ts-app/src/index.html.ejs:12-18](). It provides the critical `<div id="root"></div>` mounting point for the React application [example-react-ts-app/src/index.html.ejs:9]().

#### SVG Assets
The `react_logo.svg` is a standard XML-based vector graphic [example-react-ts-app/src/assets/img/react_logo.svg:1-7](). In a Webpack context, this asset is often handled by `file-loader` or `url-loader`.

### Mapping and Extraction Lifecycle

The following diagram illustrates how these source files are transformed during the build process and subsequently recovered by `unwebpack-sourcemap`.

**Source to Map Association**
```mermaid
graph LR
    subgraph "Original Source Space"
        TS["index.tsx"]
        SCSS["App.scss"]
        Comp["App.tsx"]
    end

    subgraph "Build Process (Webpack)"
        Bundle["main.js (Minified)"]
        Map["main.js.map (JSON)"]
    end

    subgraph "Extracted Space (Tool Output)"
        ExTS["src/index.tsx"]
        ExSCSS["src/assets/scss/App.scss"]
        ExComp["src/components/App.tsx"]
    end

    TS & SCSS & Comp --> Bundle
    TS & SCSS & Comp -- "Content stored in sourcesContent" --> Map
    Map -- "unwebpack-sourcemap extraction" --> ExTS & ExSCSS & ExComp
```

| File Path | Role | Key Code Entity |
| :--- | :--- | :--- |
| `src/index.tsx` | Entry Point | `render()`, `module.hot` |
| `src/components/App.tsx` | Main UI | `class App`, `helloStr` |
| `src/assets/scss/App.scss` | Styling | `.app`, `$bg-color` |
| `src/index.html.ejs` | Template | `<div id="root">` |

Sources: [example-react-ts-app/src/index.tsx:1-29](), [example-react-ts-app/src/components/App.tsx:1-34](), [example-react-ts-app/src/assets/scss/App.scss:1-12](), [example-react-ts-app/src/index.html.ejs:1-20]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-react-ts-app/configs/jest.json](example-react-ts-app/configs/jest.json)
- [example-react-ts-app/configs/jest.preprocessor.js](example-react-ts-app/configs/jest.preprocessor.js)
- [example-react-ts-app/tests/App.test.tsx](example-react-ts-app/tests/App.test.tsx)
- [example-react-ts-app/tests/__mocks__/fileMock.js](example-react-ts-app/tests/__mocks__/fileMock.js)
- [example-react-ts-app/tests/__mocks__/shim.js](example-react-ts-app/tests/__mocks__/shim.js)
- [example-react-ts-app/tests/__mocks__/styleMock.js](example-react-ts-app/tests/__mocks__/styleMock.js)

</details>



The `example-react-ts-app` includes a complete testing suite powered by Jest. This infrastructure is designed to validate the React components and TypeScript logic within the example application, ensuring that the target for the `unwebpack-sourcemap` tool is a functional, standard modern web application.

## Jest Configuration

The test runner is configured via `example-react-ts-app/configs/jest.json`. This file defines the environment, how files are transformed before execution, and how non-JavaScript assets are handled during the test lifecycle.

### Key Configuration Parameters
*   **Root and Source Directories**: The `rootDir` is set to the project base `[example-react-ts-app/configs/jest.json:2-2]()`, with `roots` pointing to both the `src/` and `tests/` directories `[example-react-ts-app/configs/jest.json:7-10]()`.
*   **Module Resolution**: It specifies `moduleFileExtensions` for TypeScript (`ts`, `tsx`) and JavaScript (`js`, `jsx`) `[example-react-ts-app/configs/jest.json:15-15]()`.
*   **Global Variables**: Defines `DEVELOPMENT` and `FAKE_SERVER` as `false` to simulate a production-like environment during testing `[example-react-ts-app/configs/jest.json:26-29]()`.

### Data Flow: Asset Mapping and Transformation

The configuration uses a two-pronged approach to handle the diverse file types in the React project:
1.  **Transformations**: TypeScript files are passed through a custom preprocessor.
2.  **Mocks**: Non-code assets (images, styles) are redirected to stub files to prevent Jest from attempting to parse binary or CSS data as JavaScript.

**Testing Infrastructure Component Map**

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Test Runner** | `jest` | Main execution engine using `jest.json`. |
| **Compiler** | `jest.preprocessor.js` | Transpiles `.ts` and `.tsx` using the TypeScript compiler. |
| **Asset Stub** | `fileMock.js` | Replaces images and fonts with a string stub. |
| **Style Stub** | `styleMock.js` | Replaces `.scss` and `.css` with an empty object. |
| **Environment** | `shim.js` | Polyfills browser globals like `requestAnimationFrame`. |

Sources: `[example-react-ts-app/configs/jest.json:1-30]()`, `[example-react-ts-app/configs/jest.preprocessor.js:1-22]()`

---

## TypeScript Compilation (`jest.preprocessor.js`)

Since Jest does not natively execute TypeScript, the `jest.preprocessor.js` script acts as a bridge. It leverages the `typescript` Node module to transpile code on-the-fly.

The `process` function `[example-react-ts-app/configs/jest.preprocessor.js:5-21]()` performs the following steps:
1.  **File Identification**: Checks if the file extension is `.ts` or `.tsx` `[example-react-ts-app/configs/jest.preprocessor.js:6-8]()`.
2.  **Transpilation**: If it is a TypeScript file, it calls `tsc.transpileModule` `[example-react-ts-app/configs/jest.preprocessor.js:11-17]()`.
3.  **Configuration Inheritance**: It imports and applies the project's standard `tsconfig.json` compiler options `[example-react-ts-app/configs/jest.preprocessor.js:2-14]()`.

**TypeScript Transformation Flow**
```mermaid
graph TD
    A["jest.json (transform)"] -- "Regex: ^.+\.(ts|tsx)$" --> B["jest.preprocessor.js"]
    B -- "Reads" --> C["tsconfig.json"]
    B -- "Calls" --> D["tsc.transpileModule()"]
    D -- "Returns" --> E["outputText (JavaScript)"]
    E --> F["Jest Execution Engine"]
```
Sources: `[example-react-ts-app/configs/jest.preprocessor.js:1-22]()`, `[example-react-ts-app/configs/jest.json:16-18]()`

---

## Asset Mocking and Shims

To handle browser-specific features and non-JavaScript imports (like SASS or SVGs) that appear in `App.tsx`, the infrastructure uses mocks defined in `example-react-ts-app/tests/__mocks__/`.

### Asset Stubs
The `moduleNameMapper` in `jest.json` redirects specific file extensions to these mocks:
*   **`fileMock.js`**: Matches media formats (jpg, png, svg, etc.) and returns the string `'test-file-stub'` `[example-react-ts-app/tests/__mocks__/fileMock.js:1-1]()`.
*   **`styleMock.js`**: Matches `css`, `scss`, and `less` files, returning an empty object `{}` `[example-react-ts-app/tests/__mocks__/styleMock.js:1-1]()`. This prevents errors when the React components import `App.scss`.

### Browser Shims
The `shim.js` file is loaded via `setupFiles` `[example-react-ts-app/configs/jest.json:4-6]()`. It provides a polyfill for `global.requestAnimationFrame` using `setTimeout` `[example-react-ts-app/tests/__mocks__/shim.js:1-3]()`, which is required for React's rendering engine to function in a Node.js-based test environment.

Sources: `[example-react-ts-app/configs/jest.json:11-14]()`, `[example-react-ts-app/tests/__mocks__/fileMock.js:1-1]()`, `[example-react-ts-app/tests/__mocks__/styleMock.js:1-1]()`, `[example-react-ts-app/tests/__mocks__/shim.js:1-3]()`

---

## Integration Testing (`App.test.tsx`)

The primary test for the example application is `example-react-ts-app/tests/App.test.tsx`. This is an integration test that verifies the React component tree renders correctly.

### Test Implementation
The test uses `react-dom/test-utils` to mount the `App` component into a virtual DOM:
1.  **Rendering**: `TestUtils.renderIntoDocument(<App/>)` creates an instance of the application `[example-react-ts-app/tests/App.test.tsx:8-10]()`.
2.  **DOM Access**: `ReactDOM.findDOMNode(appElement)` retrieves the underlying HTML node `[example-react-ts-app/tests/App.test.tsx:12-12]()`.
3.  **Assertion**: The test asserts that the `textContent` matches the expected "Hello World!" string combined with the component's internal state `[example-react-ts-app/tests/App.test.tsx:15-15]()`.

**Code Entity to Test Execution Diagram**
```mermaid
sequenceDiagram
    participant J as Jest Runner
    participant P as jest.preprocessor.js
    participant T as App.test.tsx
    participant C as App.tsx
    
    J->>P: Request App.test.tsx
    P->>J: Return Transpiled Test JS
    J->>P: Request App.tsx (Imported)
    P->>J: Return Transpiled App JS
    J->>T: Execute 'App is rendered'
    T->>C: TestUtils.renderIntoDocument(<App/>)
    C-->>T: DOM Node
    T->>T: expect(appNode.textContent).toEqual(...)
```
Sources: `[example-react-ts-app/tests/App.test.tsx:1-16]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example-react-ts-app/.babelrc](example-react-ts-app/.babelrc)
- [example-react-ts-app/configs/webpack/prod.js](example-react-ts-app/configs/webpack/prod.js)
- [example-react-ts-app/package-lock.json](example-react-ts-app/package-lock.json)
- [example-react-ts-app/package.json](example-react-ts-app/package.json)
- [unwebpack_sourcemap.py](unwebpack_sourcemap.py)

</details>



This page provides technical definitions for terms, classes, and concepts found within the `unwebpack-sourcemap` repository. It serves as a reference for understanding how Webpack constructs are mapped to Python extraction logic and the security measures taken to protect the host system during extraction.

## Core Python Entities

The tool is built around two primary classes that handle the lifecycle of discovery, sanitization, and extraction.

### SourceMapExtractor
The main orchestrator class responsible for fetching remote assets, parsing the JSON structure of a source map, and iterating through the embedded source files.

*   **`run()`**: The entry point for the extraction logic. It branches based on whether the target is a local file, a remote URL, or an HTML page requiring detection [unwebpack_sourcemap.py:65-77]().
*   **`_detect_js_sourcemaps(uri)`**: Implements the "Detection Mode" logic. It uses `BeautifulSoup` with a `SoupStrainer` to find `<script>` tags, fetches the JS files, and searches for the `sourceMappingURL` comment [unwebpack_sourcemap.py:104-148]().
*   **`_parse_sourcemap(target, is_str)`**: Validates the presence of `sources` and `sourcesContent` keys in the JSON data and initiates the file-writing loop [unwebpack_sourcemap.py:151-184]().

### PathSanitiser
A security-focused utility class used to transform potentially malicious or incompatible paths found within a source map into safe, local filesystem paths.

*   **`sanitise_filesystem_path(path)`**: Removes dangerous prefixes like `webpack:///`, handles Windows/Unix separator mismatches, and resolves relative directory markers (`../`) [unwebpack_sourcemap.py:217-234]().
*   **`check_if_path_is_under(path, parent)`**: A critical security check that ensures no file is written outside the designated `output_directory` by resolving absolute paths and comparing them [unwebpack_sourcemap.py:255-263]().

### Data Flow and Entity Association

The following diagram illustrates how CLI inputs are transformed into class instances and how data flows through the system's internal methods.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Space"
        ARGS["argparse.Namespace"]
    end

    subgraph "Code Entity Space (unwebpack_sourcemap.py)"
        SME["class SourceMapExtractor"]
        PS["class PathSanitiser"]
        
        SME_INIT["__init__(options)"]
        SME_RUN["run()"]
        SME_DETECT["_detect_js_sourcemaps()"]
        SME_PARSE["_parse_sourcemap()"]
        
        PS_SAN["sanitise_filesystem_path()"]
        PS_GUARD["check_if_path_is_under()"]
    end

    ARGS --> SME_INIT
    SME_INIT --> PS
    SME_RUN --> SME_DETECT
    SME_DETECT --> SME_PARSE
    SME_PARSE --> PS_SAN
    PS_SAN --> PS_GUARD
```
**Sources:** [unwebpack_sourcemap.py:25-50](), [unwebpack_sourcemap.py:65-77](), [unwebpack_sourcemap.py:204-215]()

---

## Webpack & Source Map Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **`sourceMappingURL`** | A special comment (usually `//# sourceMappingURL=...`) at the end of a generated JS bundle pointing to the map file. | [unwebpack_sourcemap.py:131-132]() |
| **`sources`** | An array of original file paths (e.g., `src/App.tsx`) stored inside the source map JSON. | [unwebpack_sourcemap.py:169-176]() |
| **`sourcesContent`** | An array of the actual source code strings corresponding to the `sources` array. | [unwebpack_sourcemap.py:169-176]() |
| **`webpack:///`** | A common pseudo-protocol prefix used by Webpack in source maps to denote files within the project root. | [unwebpack_sourcemap.py:220-221]() |
| **Intermediate Representation** | The concept that production JS is a "binary-like" output, and source maps are "leaked debug symbols" that reveal the original logic. | [README.md:15-16]() |

---

## CLI Flags & Options

The following flags are defined in the `argparse` setup and influence the behavior of the `SourceMapExtractor`.

*   **`--local`**: Informs the extractor that the `uri_or_file` argument refers to a path on the local disk rather than a network resource [unwebpack_sourcemap.py:56-57]().
*   **`--detect`**: Enables the crawler logic to scan HTML for `<script>` tags and discover source maps automatically [unwebpack_sourcemap.py:59-60]().
*   **`--make-directory`**: Forces the creation of the `output_directory` if it does not already exist [unwebpack_sourcemap.py:44-45]().
*   **`--dangerously-write-paths`**: Disables the path traversal security checks in `PathSanitiser`. This is intended for edge cases where the source map contains valid but complex paths that the sanitizer might otherwise reject.

---

## Security Concepts

### Path Traversal (Zip Slip)
A vulnerability where a malicious source map could contain filenames like `../../../../etc/passwd`. The `PathSanitiser` prevents this by validating that all resolved paths remain children of the `output_directory`.

### Extraction Lifecycle
The process of moving from a URL to a reconstructed directory tree.

**Extraction Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant CLI as CLI/User
    participant SME as SourceMapExtractor
    participant HTML as Remote HTML/JS
    participant PS as PathSanitiser
    participant FS as Local Filesystem

    CLI->>SME: run() with --detect
    SME->>HTML: Fetch HTML & find <script src>
    HTML-->>SME: Return JS asset paths
    SME->>HTML: Fetch JS & find sourceMappingURL
    HTML-->>SME: Return .map JSON
    SME->>SME: json.loads(map_data)
    loop for each source in sources
        SME->>PS: sanitise_filesystem_path(source)
        PS-->>SME: Safe local path
        SME->>FS: write(content)
    end
```
**Sources:** [unwebpack_sourcemap.py:65-77](), [unwebpack_sourcemap.py:104-148](), [unwebpack_sourcemap.py:176-184]()

---

## Example App Entities

The `example-react-ts-app` provides a concrete target for testing these definitions.

*   **`prod.js`**: The Webpack configuration that explicitly sets `devtool: 'source-map'`, triggering the "vulnerability" [example-react-ts-app/configs/webpack/prod.js:15-15]().
*   **`express.js`**: A simple server used to serve the `dist` directory, simulating a production environment where source maps are exposed.
*   **`index.tsx`**: The entry point of the React application, which will appear in the `sources` array of the generated map.

**Sources:** [example-react-ts-app/package.json:31-31](), [example-react-ts-app/configs/webpack/prod.js:7-17]()
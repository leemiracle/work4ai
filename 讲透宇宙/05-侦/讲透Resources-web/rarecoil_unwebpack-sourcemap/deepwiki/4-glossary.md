<!-- source: DeepWiki mcp.deepwiki.com · repo rarecoil/unwebpack-sourcemap · page 4 Glossary · fetched 2026-11-16 -->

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
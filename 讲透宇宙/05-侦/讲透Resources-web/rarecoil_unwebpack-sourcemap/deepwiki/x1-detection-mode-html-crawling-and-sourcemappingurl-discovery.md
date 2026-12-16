<!-- source: DeepWiki mcp.deepwiki.com · repo rarecoil/unwebpack-sourcemap · extra page Detection Mode: HTML Crawling and sourceMappingURL Discovery · fetched 2026-11-16 -->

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


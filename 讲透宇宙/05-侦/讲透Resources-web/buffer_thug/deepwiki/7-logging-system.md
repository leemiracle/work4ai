<!-- source: DeepWiki mcp.deepwiki.com · repo buffer/thug · page 7 Logging System · fetched 2026-11-16 -->

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/_static/.gitignore](docs/source/_static/.gitignore)
- [docs/source/configuration.rst](docs/source/configuration.rst)
- [docs/source/docker.rst](docs/source/docker.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro.rst](docs/source/intro.rst)
- [docs/source/jshooks.rst](docs/source/jshooks.rst)
- [docs/source/logging.rst](docs/source/logging.rst)
- [docs/source/plugins.rst](docs/source/plugins.rst)
- [docs/source/usage.rst](docs/source/usage.rst)
- [tests/Analysis/test_Honeyagent.py](tests/Analysis/test_Honeyagent.py)
- [tests/DOM/test_HTTPSession.py](tests/DOM/test_HTTPSession.py)
- [tests/DOM/test_JSInspector.py](tests/DOM/test_JSInspector.py)
- [tests/DOM/test_Location.py](tests/DOM/test_Location.py)
- [tests/DOM/test_MimeTypes.py](tests/DOM/test_MimeTypes.py)
- [tests/DOM/test_Personality.py](tests/DOM/test_Personality.py)
- [tests/DOM/test_SchemeHandler.py](tests/DOM/test_SchemeHandler.py)
- [tests/Logging/modules/__init__.py](tests/Logging/modules/__init__.py)
- [tests/Logging/modules/test_ElasticSearch.py](tests/Logging/modules/test_ElasticSearch.py)
- [tests/Logging/modules/test_JSON.py](tests/Logging/modules/test_JSON.py)
- [tests/Logging/modules/test_MongoDB.py](tests/Logging/modules/test_MongoDB.py)
- [tests/Logging/test_BaseLogging.py](tests/Logging/test_BaseLogging.py)
- [tests/Logging/test_ThugLogging.py](tests/Logging/test_ThugLogging.py)
- [tests/ThugAPI/test_ThugOpts.py](tests/ThugAPI/test_ThugOpts.py)
- [tests/ThugAPI/test_Watchdog.py](tests/ThugAPI/test_Watchdog.py)
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/DOM/Location.py](thug/DOM/Location.py)
- [thug/Logging/BaseLogging.py](thug/Logging/BaseLogging.py)
- [thug/Logging/Features.py](thug/Logging/Features.py)
- [thug/Logging/SampleLogging.py](thug/Logging/SampleLogging.py)
- [thug/Logging/ThugLogging.py](thug/Logging/ThugLogging.py)
- [thug/Logging/modules/ElasticSearch.py](thug/Logging/modules/ElasticSearch.py)
- [thug/Logging/modules/JSON.py](thug/Logging/modules/JSON.py)
- [thug/Logging/modules/Mapper.py](thug/Logging/modules/Mapper.py)
- [thug/Logging/modules/MongoDB.py](thug/Logging/modules/MongoDB.py)

</details>



This page documents the `ThugLogging` subsystem: its architecture, the data types it records, the dispatch mechanism that routes log calls to multiple backends, and the support classes that underpin it. For details on the individual backends, see [MongoDB Logging](#7.1), [ElasticSearch Logging](#7.2), and [JSON Logging](#7.3). For information on the classifiers that feed data into this subsystem, see [Content Classification](#6).

---

## Architecture Overview

`ThugLogging` acts as a central aggregator and dispatcher. It receives structured events from the core analysis engine and forwards them simultaneously to all enabled logging backends. Backends are loaded at initialization time based on `thug.conf` and the active `ThugOpts` flags.

**Logging Subsystem — Component Relationships**

```mermaid
graph TD
    TL["ThugLogging\nthug/Logging/ThugLogging.py"]
    BL["BaseLogging\nthug/Logging/BaseLogging.py"]
    SL["SampleLogging\nthug/Logging/SampleLogging.py"]
    FT["Features\nthug/Logging/Features.py"]
    LM["LoggingModules\nthug/Logging/LoggingModules.py"]
    MOD_MONGO["MongoDB\nthug/Logging/modules/MongoDB.py"]
    MOD_JSON["JSON\nthug/Logging/modules/JSON.py"]
    MOD_ES["ElasticSearch\nthug/Logging/modules/ElasticSearch.py"]
    MAP["Mapper\nthug/Logging/modules/Mapper.py"]
    EG["ExploitGraph\nthug/Logging/modules/ExploitGraph.py"]
    ANA["Analysis modules\nAWIS, Favicon, HoneyAgent, Screenshot, Shellcode, ContextAnalyzer"]

    TL -->|"inherits"| BL
    TL -->|"inherits"| SL
    TL -->|"owns"| FT
    TL -->|"reads"| LM
    LM -->|"instantiates"| MOD_MONGO
    LM -->|"instantiates"| MOD_JSON
    LM -->|"instantiates"| MOD_ES
    MOD_ES -->|"inherits"| MOD_JSON
    MOD_MONGO -->|"uses"| EG
    MOD_JSON -->|"uses"| MAP
    TL -->|"owns references to"| ANA
```

Sources: [thug/Logging/ThugLogging.py:46-76](), [thug/Logging/BaseLogging.py:29-94](), [thug/Logging/SampleLogging.py:32-176]()

---

## Class Hierarchy

```mermaid
classDiagram
    class BaseLogging {
        +baseDir
        +set_basedir(url)
        +set_absbasedir(basedir)
        +check_module(module, config)
    }
    class SampleLogging {
        +types: tuple
        +is_pe(data)
        +is_pdf(data)
        +is_elf(data)
        +is_jar(data)
        +is_swf(data)
        +is_doc(data)
        +is_rtf(data)
        +is_cab(data)
        +get_sample_type(data)
        +build_sample(data, url, sampletype)
    }
    class ThugLogging {
        +modules: dict
        +formats: set
        +url: str
        +baseDir
        +AWIS
        +Favicon
        +Features
        +HoneyAgent
        +Screenshot
        +Shellcode
        +resolve_method(name)
        +set_url(url)
        +add_behavior_warn(...)
        +add_code_snippet(...)
        +log_file(data, url, params, sampletype)
        +log_event()
        +log_connection(source, destination, method, flags)
        +log_location(url, data, flags)
        +log_exploit_event(url, module, description, cve, data, forward)
        +log_classifier(classifier, url, rule, tags, meta)
        +log_certificate(url, certificate)
        +log_redirect(response, window)
        +log_favicon(url, favicon)
        +log_screenshot(url, screenshot)
        +store_content(dirname, filename, content)
    }
    BaseLogging <|-- ThugLogging
    SampleLogging <|-- ThugLogging
```

Sources: [thug/Logging/ThugLogging.py:46-493](), [thug/Logging/BaseLogging.py:29-94](), [thug/Logging/SampleLogging.py:32-176]()

---

## ThugLogging — The Orchestrator

`ThugLogging` is instantiated once per analysis session and attached to the global `log` namespace as `log.ThugLogging`. Its responsibilities are:

1. **Loading backends** — reads `thug.conf` via `__init_config`, iterates `LoggingModules`, and instantiates each enabled module.
2. **Dispatching log calls** — `resolve_method(name)` walks all active modules and collects any method named `name`. Results are cached in `methods_cache` to avoid repeated attribute lookups.
3. **Orchestrating analysis modules** — holds references to `AWIS`, `Favicon`, `HoneyAgent`, `Screenshot`, and `Shellcode` and calls them at the right points in the analysis lifecycle.
4. **Managing flat-file storage** — `store_content(dirname, filename, content)` writes arbitrary binary content to disk when `file_logging` is enabled.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant T as "ThugLogging.__init__"
    participant B as "BaseLogging.__init__"
    participant S as "SampleLogging.__init__"
    participant IC as "__init_config"
    participant LM as "LoggingModules"
    participant MOD as "Module (MongoDB/JSON/ES)"

    T->>B: "BaseLogging.__init__(self)"
    T->>S: "SampleLogging.__init__(self)"
    T->>IC: "__init_config()"
    IC->>LM: "iterate LoggingModules.items()"
    LM-->>IC: "(name, module_class)"
    IC->>IC: "check_module(name, config)"
    IC->>MOD: "module()"
    MOD-->>IC: "module instance"
    IC-->>T: "self.modules populated"
```

Sources: [thug/Logging/ThugLogging.py:49-130]()

### Method Dispatch Pattern

Every public logging call in `ThugLogging` follows the same pattern:

```python
for m in self.resolve_method("log_connection"):
    m(source, destination, method, flags)
```

`resolve_method` looks up the method name on each active module in `self.modules`, caches the list, and returns it. This means adding or removing a backend requires no changes to `ThugLogging` itself.

Sources: [thug/Logging/ThugLogging.py:132-144]()

---

## Base Classes

### BaseLogging

`BaseLogging` manages the on-disk log directory (`baseDir`) used by the flat-file mode.

| Method | Purpose |
|---|---|
| `set_basedir(url)` | Creates `thug-logs/<md5(url)>/<timestamp>/` under `THUG_LOGBASE` env var or cwd. Also appends an entry to `thug.csv`. |
| `set_absbasedir(basedir)` | Sets `baseDir` to an explicit path, creating it if needed. |
| `check_module(module, config)` | Returns `True` if the module flag in `ThugOpts` is truthy and the `[module] enable` key in `thug.conf` is `true`. |

The `THUG_LOGBASE` environment variable overrides the base directory location. If the current working directory is not writable, a `tempfile.mkdtemp()` fallback is used.

Sources: [thug/Logging/BaseLogging.py:29-94]()

### SampleLogging

`SampleLogging` provides binary file type detection and fingerprinting. It is used by `ThugLogging.log_file` to classify downloaded content before storing it.

**Supported sample types:**

| Type | Detection method | Max size |
|---|---|---|
| `PE` | `pefile.PE()` parse attempt | 32 MB |
| `ELF` | `\x7fELF` magic bytes | 32 MB |
| `PDF` | `%PDF` within first 1 KB | 32 MB |
| `JAR` | ZIP with `.class` entries | 32 MB |
| `SWF` | `CWS` or `FWS` magic bytes | 32 MB |
| `DOC` | MIME type via libmagic | 32 MB |
| `RTF` | MIME type via libmagic | 32 MB |
| `CAB` | `MSCF` magic bytes | 32 MB |

`build_sample(data, url, sampletype)` produces a dict with: `type`, `md5`, `sha1`, `sha256`, `ssdeep`, `imphash` (PE only), `url` (if provided), and `data` (base64-encoded).

Sources: [thug/Logging/SampleLogging.py:32-176]()

---

## Logging Modules

The active set of modules is determined at startup by `LoggingModules` (defined in `thug/Logging/LoggingModules.py`) and gated by `BaseLogging.check_module`.

**Module Selection Logic**

```mermaid
flowchart TD
    A["__init_config reads thug.conf"]
    B{"check_module(name, config)"}
    C["ThugOpts.<name>_logging truthy?"]
    D["config[name][enable] == True?"]
    E["Instantiate module()"]
    F["Skip module"]

    A --> B
    B --> C
    C -->|"No"| F
    C -->|"Yes"| D
    D -->|"No"| F
    D -->|"Yes"| E
```

### Module Comparison

| Module | Class | Storage | Enabled by |
|---|---|---|---|
| `mongodb` | `MongoDB` | MongoDB collections + GridFS | `thug.conf [mongodb] enable: true` |
| `json` | `JSON` | In-memory + optional file | `--json-logging` / `ThugOpts.json_logging` |
| `elasticsearch` | `ElasticSearch` (inherits `JSON`) | ES index | `--elasticsearch-logging` / `ThugOpts.elasticsearch_logging` |

`ElasticSearch` extends `JSON` directly — it accumulates the same in-memory `data` dict and at `export()` time pushes it as a single document to the configured ES index.

Sources: [thug/Logging/modules/MongoDB.py:36-568](), [thug/Logging/modules/JSON.py:36-439](), [thug/Logging/modules/ElasticSearch.py:37-88]()

---

## Data Types Recorded

The following table maps each logical data type to the `ThugLogging` method that produces it and the storage key used in `JSON` and MongoDB.

| Data type | ThugLogging method | JSON key / MongoDB collection |
|---|---|---|
| Behavior warning | `add_behavior_warn` | `behavior` / `behaviors` |
| Code snippet | `add_code_snippet` | `code` / `codes` |
| Shellcode snippet | `add_shellcode_snippet` | `code` / `codes` |
| HTTP connection/redirect | `log_connection` | `connections` / `connections` |
| URL location (content metadata) | `log_location` | `locations` / `locations` |
| Downloaded sample | `log_file` → `__log_file` | `files` / `samples` |
| Exploit event | `log_exploit_event` | `exploits` / `exploits` |
| YARA classifier match | `log_classifier` | `classifiers` / `classifiers` |
| SSL/TLS certificate | `log_certificate` | _(MongoDB only)_ / `certificates` |
| Cookie | `log_cookies` | `cookies` / `cookies` |
| Favicon dhash | `log_favicon` | `favicons` / `favicons` |
| Page screenshot (PDF) | `log_screenshot` | `screenshots` / `screenshots` |
| OCR image result | `log_image_ocr` | `images` / `images` |
| AWIS report | _(via `set_url`)_ | `awis` / `awis` |
| HoneyAgent report | `log_honeyagent` | _(file)_ / `honeyagent` |
| Exploit graph | _(via `log_event`)_ | _(SVG file)_ / `graphs` |
| JSON full report | _(via `log_event` → `export`)_ | _(file)_ / `json` |

Sources: [thug/Logging/ThugLogging.py:165-492](), [thug/Logging/modules/JSON.py:54-94](), [thug/Logging/modules/MongoDB.py:83-101]()

### Log Flow for a Fetched URL

```mermaid
sequenceDiagram
    participant DFT as "DFT / HTTPSession"
    participant TL as "ThugLogging"
    participant BM as "Backend modules"

    DFT->>TL: "set_url(url)"
    TL->>BM: "set_url(url) [all modules]"
    DFT->>TL: "log_connection(src, dst, method)"
    TL->>BM: "log_connection(...) [all modules]"
    DFT->>TL: "log_location(url, data)"
    TL->>BM: "log_location(...) [all modules]"
    DFT->>TL: "log_file(data, url)"
    TL->>TL: "build_sample(data)"
    TL->>BM: "log_file(sample, url) [all modules]"
    DFT->>TL: "log_event()"
    TL->>BM: "export(baseDir) [all modules]"
    TL->>BM: "log_event(baseDir) [all modules]"
```

Sources: [thug/Logging/ThugLogging.py:149-241]()

---

## Features Tracking

`Features` (owned by `ThugLogging` as `self.Features`) tracks DOM API usage counts for the current URL. It is optionally enabled via `ThugOpts.features_logging` and exported into the JSON report under `data["features"]`.

**Counter categories (partial list):**

| Counter | Tracks |
|---|---|
| `eval_count` | `eval()` invocations |
| `activex_count` | ActiveX object creations |
| `iframe_count` | `<iframe>` elements processed |
| `document_write_count` | `document.write()` calls |
| `settimeout_count` / `setinterval_count` | Timer registrations |
| `external_javascript_count` | External `<script src>` loads |
| `data_uri_count` | Data URI occurrences |

Counters are incremented via dynamically generated methods: `log.ThugLogging.Features.increase_eval_count()` or `log.ThugLogging.Features.add_characters_count(n)`. The `__getattr__` method in `Features` constructs the appropriate lambda at access time.

At the end of each analysis, `ThugLogging.clear()` calls `Features.clear()` to reset the counter dict.

Sources: [thug/Logging/Features.py:24-134]()

---

## ExploitGraph

`ExploitGraph` (used by `MongoDB`) maintains a directed graph of connections observed during the analysis. Each call to `MongoDB.log_connection` appends an edge via `self.graph.add_connection(source, destination, method)`. At `log_event` time, the graph is serialized and stored in the `graphs` collection.

The `Mapper` class in `thug/Logging/modules/Mapper.py` serves an equivalent purpose for the JSON/file logging path: it builds a `pygraphviz.AGraph` from the accumulated `locations` and `connections` data and writes an SVG file (`graph.svg`) alongside the JSON report.

Sources: [thug/Logging/modules/MongoDB.py:130-134](), [thug/Logging/modules/MongoDB.py:210-227](), [thug/Logging/modules/MongoDB.py:429-441](), [thug/Logging/modules/Mapper.py:75-368]()

---

## File System Layout

When `--file-logging` (`ThugOpts.file_logging`) is enabled, `BaseLogging.set_basedir` creates a directory tree rooted at:

```
<THUG_LOGBASE>/thug-logs/<md5(url)>/<YYYYMMDDHHmmSS>/
```

Content written by `store_content` uses MIME-type-derived subdirectories (e.g. `analysis/json/analysis.json`, `analysis/screenshots/<sha256>.pdf`). A `thug.csv` index file at `thug-logs/thug.csv` maps MD5 hashes back to original URLs.

```
thug-logs/
  thug.csv
  <md5_of_url>/
    <timestamp>/
      analysis/
        json/
          analysis.json
          graph.svg
        screenshots/
          <sha256>.pdf
```

Sources: [thug/Logging/BaseLogging.py:40-94](), [thug/Logging/ThugLogging.py:454-492](), [thug/Logging/modules/JSON.py:409-431]()

---

## Configuration

Logging backends are configured in `thug.conf`. The relevant sections are:

```ini
[mongodb]
enable:     false
host:       localhost

[elasticsearch]
enable:     false
url:        http://192.168.56.101:9200
index:      thug

[json]
enable:     false
```

The `BaseLogging.check_module` method combines the `thug.conf` `enable` flag with the corresponding `ThugOpts` attribute (e.g. `ThugOpts.json_logging`). Both must be truthy for a module to load. The MongoDB host can also be overridden at runtime with `--mongodb-address` / `ThugOpts.mongodb_address`, bypassing the config file entirely.

For full configuration reference, see [Configuration](#2.2). For CLI flags that affect logging (e.g. `-F`, `-Z`, `-G`, `-D`, `-Y`, `-U`), see [Command-Line Usage](#2.3).

Sources: [thug/Logging/BaseLogging.py:34-38](), [thug/Logging/modules/MongoDB.py:46-69](), [thug/Logging/modules/ElasticSearch.py:51-68]()

---


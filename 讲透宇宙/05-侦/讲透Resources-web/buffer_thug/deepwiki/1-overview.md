<!-- source: DeepWiki mcp.deepwiki.com · repo buffer/thug · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.rst](README.rst)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/_static/.gitignore](docs/source/_static/.gitignore)
- [docs/source/api.rst](docs/source/api.rst)
- [docs/source/build.rst](docs/source/build.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/configuration.rst](docs/source/configuration.rst)
- [docs/source/docker.rst](docs/source/docker.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro.rst](docs/source/intro.rst)
- [docs/source/jshooks.rst](docs/source/jshooks.rst)
- [docs/source/logging.rst](docs/source/logging.rst)
- [docs/source/plugins.rst](docs/source/plugins.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [docs/source/usage.rst](docs/source/usage.rst)
- [pyproject.toml](pyproject.toml)
- [tests/ThugAPI/test_ThugAPI.py](tests/ThugAPI/test_ThugAPI.py)
- [tests/ThugAPI/test_abstractmethod.py](tests/ThugAPI/test_abstractmethod.py)
- [tests/functional/test_asyncprefetch.py](tests/functional/test_asyncprefetch.py)
- [thug/Analysis/awis/__init__.py](thug/Analysis/awis/__init__.py)
- [thug/Logging/modules/ExploitGraph.py](thug/Logging/modules/ExploitGraph.py)
- [thug/ThugAPI/IThugAPI.py](thug/ThugAPI/IThugAPI.py)
- [thug/ThugAPI/ThugAPI.py](thug/ThugAPI/ThugAPI.py)
- [thug/ThugAPI/ThugOpts.py](thug/ThugAPI/ThugOpts.py)
- [thug/ThugAPI/abstractmethod.py](thug/ThugAPI/abstractmethod.py)
- [thug/__init__.py](thug/__init__.py)
- [thug/thug.py](thug/thug.py)
- [tools/README.md](tools/README.md)
- [tools/distributed/requirements.txt](tools/distributed/requirements.txt)
- [utils/requirements.txt](utils/requirements.txt)

</details>



This page introduces Thug, describes its purpose, and maps its major subsystems to the source code entities that implement them. It is intended as a starting point for understanding the codebase structure before reading the detailed pages for each subsystem. For installation steps, see [Getting Started](#2). For the programmatic API, see [ThugAPI](#3).

---

## What Is Thug?

Thug is a Python **low-interaction honeyclient** that mimics the behavior of a web browser to detect and record malicious web content. Instead of driving a real browser, it implements a DOM, a JavaScript engine, and a set of browser personalities entirely in Python and executes suspicious pages in a controlled environment.

The core use case is: given a URL or a local HTML/JS file, Thug fetches the content, simulates the browser loading and rendering it (executing all scripts, following redirects, resolving embedded resources), and records every exploit attempt, downloaded sample, and behavioral indicator it observes.

Key properties:

| Property | Detail |
|---|---|
| Current version | `6.19` (see [thug/__init__.py:6]()) |
| License | GNU GPL v2 |
| Python requirement | ≥ 3.10 |
| JavaScript engine | Google V8 via `STPyV8` ([thug/__init__.py:46-51]()) |
| Platforms | Linux, macOS |
| Entry point | `thug` CLI command → `thug/thug.py:main` |

Sources: [README.rst](), [pyproject.toml:9-38](), [thug/__init__.py:1-51]()

---

## Subsystem Map

The codebase is organized into eight distinct subsystems. The diagram below maps subsystem names to the primary Python modules and directories that implement them.

**Subsystem overview and code locations**

```mermaid
graph TD
    CLI["CLI\nthug/thug.py\nThug class"] --> API["ThugAPI\nthug/ThugAPI/ThugAPI.py\nThugAPI class"]
    API --> ENGINE["Core Engine\nthug/DOM/"]
    API --> BROWSER["Browser Emulation\nthug/DOM/Personality.py\nthug/DOM/W3C/\nthug/DOM/MIMEHandler.py\nthug/DOM/ActiveX/"]
    API --> CLASSIFY["Classification\nthug/Classifier/\nBaseClassifier subclasses"]
    API --> LOGGING["Logging\nthug/Logging/ThugLogging.py"]
    API --> ANALYSIS["Analysis Modules\nthug/Analysis/"]
    API --> PLUGINS["Plugin System\nthug/Plugins/ThugPlugins.py"]
    API --> EXTEN["Extensibility\nthug/conf/hooks/\nthug/ThugAPI/ThugOpts.py"]

    ENGINE --> DFT["DFT\nthug/DOM/DFT.py"]
    ENGINE --> WIN["Window\nthug/DOM/Window.py"]
    ENGINE --> HTTP["HTTPSession\nthug/DOM/HTTPSession.py"]
    ENGINE --> JSENG["JSEngine\nthug/DOM/JSEngine.py"]

    LOGGING --> MONGO["MongoDB\nthug/Logging/modules/MongoDB.py"]
    LOGGING --> ES["ElasticSearch\nthug/Logging/modules/ElasticSearch.py"]
    LOGGING --> JSON["JSON\nthug/Logging/modules/JSON.py"]
    LOGGING --> FILE["File\nthug/Logging/modules/File.py"]
```

Sources: [thug/thug.py:33-109](), [thug/ThugAPI/ThugAPI.py:64-566](), [thug/__init__.py:1-51]()

---

## Entry Points

There are two ways to invoke Thug:

### CLI (`thug` command)

The `thug` command is defined as an entry point in [pyproject.toml:108]() pointing to `thug/thug.py:main`. The `main` function calls `parse_args()` and then instantiates the `Thug` class, which subclasses `ThugAPI` and implements the required `analyze` abstract method.

```
thug [options] <url>
```

The `Thug` class in [thug/thug.py:33-109]() maps CLI arguments directly to `ThugAPI` setter methods via `do_parse_arg`, then calls `run_local` or `run_remote`.

### Python API

External tools subclass `ThugAPI` from `thug/ThugAPI/ThugAPI.py` and implement `analyze`. The interface contract is defined in `IThugAPI` ([thug/ThugAPI/IThugAPI.py]()).

```python
from thug.ThugAPI import ThugAPI

class MyTool(ThugAPI):
    def analyze(self):
        self.set_useragent('win7ie90')
        self.log_init(url)
        self.run_remote(url)
        self.log_event()
```

Sources: [thug/thug.py:112-583](), [thug/ThugAPI/ThugAPI.py:64-566](), [docs/source/api.rst:1-54]()

---

## Major Subsystems

### 1. Core Analysis Engine

The four classes that form the analysis core, all located in `thug/DOM/`:

| Class | File | Role |
|---|---|---|
| `DFT` | `thug/DOM/DFT.py` | Traverses the parsed DOM tree; dispatches per-tag handlers for `script`, `object`, `iframe`, `form`, `anchor`, `img`, `meta`, etc. |
| `Window` | `thug/DOM/Window.py` | Acts as the JavaScript global context (`window`); runs `evalScript`, manages `setTimeout`/`setInterval`, opens new windows for iframes |
| `HTTPSession` | `thug/DOM/HTTPSession.py` | Handles all outbound HTTP/HTTPS requests; applies browser headers from `Navigator`; follows redirects; logs connections |
| `JSEngine` | `thug/DOM/JSEngine.py` | Wraps the STPyV8/V8 engine; initializes the JS context and loads utility scripts (`thug.js`, `atob.js`, `storage.js`, etc.) |

These are orchestrated in `ThugAPI.__run`, which wraps `DFT(window).run()` inside a `Watchdog` timeout ([thug/ThugAPI/ThugAPI.py:464-471]()).

See page [4](#4) for full documentation of the core engine.

### 2. Browser Emulation Layer

Thug emulates specific browser/OS combinations via JSON personality profiles loaded by the `Personality` class. The emulation layer consists of:

- **`Personality`** (`thug/DOM/Personality.py`) — loads browser profile JSONs from `thug/conf/personalities/`, exposes `userAgent`, `platform`, `browserVersion`, and browser identity checks (`isIE`, `isChrome`, etc.)
- **W3C DOM** (`thug/DOM/W3C/`) — `HTMLDocument`, `Node`, `Element`, `EventTarget`, and related classes that implement the DOM specification
- **`MIMEHandler`** (`thug/DOM/MIMEHandler.py`) — dispatches fetched content to type-specific handlers (ZIP, RAR, JNLP, JSON, image, SVG, PDF)
- **ActiveX registry** (`thug/DOM/ActiveX/`) — emulates COM/ActiveX objects identifiable by CLSID (e.g., `MSXML2.XMLHTTP`, `WScript.Shell`, `Scripting.FileSystemObject`)

See page [5](#5) for full documentation.

### 3. Content Classification

YARA-based classifiers analyze fetched content and URLs. Each classifier subclasses `BaseClassifier`:

| Classifier class | File | Classifies |
|---|---|---|
| `HTMLClassifier` | `thug/Classifier/HTMLClassifier.py` | HTML page content |
| `JSClassifier` | `thug/Classifier/JSClassifier.py` | JavaScript code |
| `VBSClassifier` | `thug/Classifier/VBSClassifier.py` | VBScript code |
| `URLClassifier` | `thug/Classifier/URLClassifier.py` | URLs before fetching |
| `SampleClassifier` | `thug/Classifier/SampleClassifier.py` | Binary samples (PE, PDF, JAR, SWF) |
| `TextClassifier` | `thug/Classifier/TextClassifier.py` | Generic text content |
| `CookieClassifier` | `thug/Classifier/CookieClassifier.py` | HTTP cookies |
| `ImageClassifier` | `thug/Classifier/ImageClassifier.py` | Image content |

All eight are instantiated in `ThugAPI.__init_classifiers` ([thug/ThugAPI/ThugAPI.py:103-122]()).

See page [6](#6) for full documentation.

### 4. Logging Subsystem

`ThugLogging` (`thug/Logging/ThugLogging.py`) is the aggregator that dispatches recorded events to all enabled backends. Backends are enabled through `ThugOpts` flags:

| Backend | Flag | Module |
|---|---|---|
| MongoDB | default (via `thug.conf`) | `thug/Logging/modules/MongoDB.py` |
| ElasticSearch | `elasticsearch_logging` | `thug/Logging/modules/ElasticSearch.py` |
| JSON | `json_logging` | `thug/Logging/modules/JSON.py` |
| Flat files | `file_logging` | `thug/Logging/modules/File.py` |

Data types logged: behaviors, connections, exploits, code snippets, samples, certificates, classifier matches, cookies, favicons, screenshots, AWIS reports, HoneyAgent reports, exploit graphs.

See page [7](#7) for full documentation.

### 5. Analysis Modules

Specialized modules invoked during or after the main analysis, located in `thug/Analysis/`:

| Module | Purpose |
|---|---|
| Shellcode (`thug/Analysis/shellcode/`) | Detects shellcode in content via `pylibemu` and optionally `speakeasy`; extracts URLs from `URLDownloadToFile` / `WinExec` calls |
| HoneyAgent (`thug/Analysis/honeyagent/`) | Submits Java applet JARs to a remote HoneyAgent sandbox for behavioral analysis |
| Screenshot (`thug/Analysis/screenshot/`) | Renders pages to PDF via `weasyprint`; optionally OCRs images via `pytesseract` |
| AWIS (`thug/Analysis/awis/`) | Queries Alexa Web Information Service for domain intelligence |
| Favicon (`thug/Analysis/favicon/`) | Computes `dhash` of page favicons for fingerprinting |
| ContextAnalyzer | Environment-specific behavioral checks |

See page [8](#8) for full documentation.

### 6. Extensibility

Three mechanisms extend Thug without modifying core code:

- **Python Plugins** (`thug/Plugins/ThugPlugins.py`) — pre/post-analysis hooks loaded from `thug/conf/plugins/` using a `PRE-<name>-<priority>` / `POST-<name>-<priority>` directory naming convention. The `IPlugin` interface requires a `run(thug, log)` method.
- **JavaScript Hooks** (`thug/conf/hooks/`) — JS files loaded into the V8 context before page execution; executed in alphabetical filename order.
- **PyHooks** — runtime callable overrides registered via `ThugAPI.register_pyhook`; used to extend `MIMEHandler` and other components without subclassing.

See page [9](#9) for full documentation.

---

## Analysis Pipeline

The following diagram shows the sequential data flow for a single URL analysis, from input to log storage.

**Single-URL analysis pipeline**

```mermaid
flowchart TD
    INPUT["URL or local file\nCLI arg or ThugAPI.run_remote/run_local"] --> INIT["ThugAPI.log_init\nThugLogging.set_basedir"]
    INIT --> PLUGINS_PRE["ThugPlugins PRE_ANALYSIS_PLUGINS\nThugPlugins class"]
    PLUGINS_PRE --> CLASSIFY_URL["URLClassifier.classify\nfilter and tag URL"]
    CLASSIFY_URL --> SESSION["HTTPSession.__init__\nbuild session with Navigator headers"]
    SESSION --> FETCH["HTTPSession.fetch\nHTTP GET"]
    FETCH --> REDIRECT{"Redirect?\n301/302/meta-refresh"}
    REDIRECT -->|"yes"| LOG_CONN["log_connection\nlog_redirect"]
    LOG_CONN --> FETCH
    REDIRECT -->|"no"| PARSE["w3c.parseString\nparse HTML to DOM"]
    PARSE --> CLASSIFY_HTML["HTMLClassifier.classify\napply YARA rules"]
    CLASSIFY_HTML --> WINDOW["Window.__init__\nset up JS global context"]
    WINDOW --> DFT_RUN["DFT.run\ntraverse DOM tree"]
    DFT_RUN --> SCRIPT["handle script tag\nWindow.evalScript via JSEngine"]
    DFT_RUN --> OBJECT["handle object/embed/applet\nActiveX or plugin emulation"]
    DFT_RUN --> ANCHOR["handle anchor/form/iframe\nHTTPSession.fetch recursively"]
    SCRIPT --> CLASSIFY_JS["JSClassifier.classify\nJSInspector interception"]
    OBJECT --> SHELLCODE["Shellcode.check_shellcodes\npylibemu / speakeasy"]
    OBJECT --> HONEYAGENT["HoneyAgent.analyze\nremote JAR sandbox"]
    DFT_RUN --> DONE["Analysis complete"]
    DONE --> PLUGINS_POST["ThugPlugins POST_ANALYSIS_PLUGINS"]
    PLUGINS_POST --> LOG_EVENT["ThugAPI.log_event\nThugLogging dispatch to backends"]
    LOG_EVENT --> MONGO["MongoDB\nThugLogging/modules/MongoDB.py"]
    LOG_EVENT --> ES["ElasticSearch\nThugLogging/modules/ElasticSearch.py"]
    LOG_EVENT --> JSONFILE["JSON file\nThugLogging/modules/JSON.py"]
    LOG_EVENT --> FILELOG["Flat files\nThugLogging/modules/File.py"]
```

Sources: [thug/ThugAPI/ThugAPI.py:464-566](), [thug/thug.py:69-109]()

---

## Configuration Path Resolution

At startup, `thug/__init__.py` resolves the configuration directory in order of decreasing precedence:

```
1. /etc/thug/              (global, highest priority)
2. <user_config_dir>/thug/ (per-user, via appdirs)
3. thug/conf/              (package default, always present)
```

The resolved path is stored in `thug.__configuration_path__` and used by all subsystems to locate personality JSON files, YARA rules, scripts, plugins, and hooks ([thug/__init__.py:10-25]()).

Sources: [thug/__init__.py:10-51](), [docs/source/configuration.rst:1-40]()

---

## Optional Dependency Groups

[pyproject.toml:72-93]() defines four optional dependency groups that gate certain features:

| Extra | Packages | Enables |
|---|---|---|
| `elasticsearch` | `elasticsearch` | ElasticSearch logging backend |
| `exploitgraph` | `pygraphviz` | `ExploitGraph` network graph generation |
| `image` | `pytesseract`, `weasyprint` | Screenshot capture and image OCR |
| `shellcode` | `speakeasy-emulator` | Windows PE shellcode emulation in `speakeasy` |

Install all of these for the full test suite with `pip install 'thug[elasticsearch,exploitgraph,image]'`.

Sources: [pyproject.toml:72-105]()

---

## Key Globals and the `log` Object

Thug uses the Python `logging` module in an unconventional way: the `log` logger object (named `"Thug"`) is also used as a **shared state carrier** throughout the codebase. Subsystem singletons are attached as attributes on `log` at initialization time:

| Attribute | Type | Set in |
|---|---|---|
| `log.ThugOpts` | `ThugOpts` | `ThugAPI.__init_core` |
| `log.ThugVulnModules` | `ThugVulnModules` | `ThugAPI.__init_core` |
| `log.JSEngine` | `JSEngine` | `ThugAPI.__init_jsengine` |
| `log.MIMEHandler` | `MIMEHandler` | `ThugAPI.__init_core` |
| `log.HTMLClassifier` | `HTMLClassifier` | `ThugAPI.__init_classifiers` |
| `log.URLClassifier` | `URLClassifier` | `ThugAPI.__init_classifiers` |
| `log.ThugLogging` | `ThugLogging` | `ThugAPI.log_init` |
| `log.HTTPSession` | `HTTPSession` | `ThugAPI.run_remote` / `run_local` |

This pattern means that any module that imports `logging.getLogger("Thug")` can access the shared session state without explicit dependency injection.

Sources: [thug/ThugAPI/ThugAPI.py:60-128](), [thug/ThugAPI/ThugAPI.py:358-361]()

---

